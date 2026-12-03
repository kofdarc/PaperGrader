"""Static checks of the Dockerfile (Docker itself is not needed): every local module and model file that
api.py needs at import or call time is copied into the image, and the pinned requirements file exists.

The trace follows imports from api.py: module-level imports, and imports inside every function or method
that reachable code can call (a name resolved to a function of the same module or to an imported one;
every method of a reachable class counts as reachable). Two modules are imported only on paths the image
cannot take; each has a reason, and the test checks that reason holds (EXCLUDED)."""

import ast
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
START = "api"

# Imported only on a path the ridge-only image cannot take. Each reason is checked in a test below.
EXCLUDED = {
    "pooled_finetune": "imported by encoder_rank.Ranker only when the encoder ranks; encoder_rank.choose returns "
                       "the ridge first when the weights folder is missing, and the image copies no artifacts/",
    "coat_of_arms": "imported by grade.emblem_reviews only when an emblem bank file is given; api.py passes "
                    "emblem_bank=None",
    "embeddings": "imported by padding_guard.SemanticEncoder only when the guard file lists the "
                  "repetition_semantic signal; models/padding_guard.json does not",
}
# Model files the code names that the image does not need, for the same kind of reason (checked below).
EXCLUDED_FILES = {
    "models/encoder_m4.json": "read by encoder_rank.choose only after the encoder weights folder is found; the "
                              "image has no weights folder, so the ridge is chosen before the file is read",
}


def is_local(name):
    return (ROOT / f"{name}.py").is_file()


def parse(module):
    return ast.parse((ROOT / f"{module}.py").read_text(encoding="utf-8"))


def imports(nodes):
    """(module, imported name or None) for every absolute import inside the given nodes."""
    found = []
    for node in nodes:
        for sub in ast.walk(node):
            if isinstance(sub, ast.Import):
                found += [(alias.name.split(".")[0], None) for alias in sub.names]
            elif isinstance(sub, ast.ImportFrom) and sub.level == 0 and sub.module:
                found += [(sub.module.split(".")[0], alias.name) for alias in sub.names]
    return found


def trace(start=START):
    """Local modules reachable from start, and why each one is: {module: (importer, function or None)}."""
    reached, functions, why = set(), set(), {start: (None, None)}
    pending = [(start, None)]  # (module, function name or None for the module's top level)
    while pending:
        module, function = pending.pop()
        if (module, function) in functions:
            continue
        functions.add((module, function))
        tree = parse(module)
        defs = {n.name: n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
        if function is None:
            reached.add(module)
            # Top-level code and every class body (methods included) run or can be called.
            # The `if __name__ == "__main__":` block does not run on import.
            body = [n for n in tree.body if not isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                    and not is_main_block(n)]
        else:
            body = [defs[function]]
        module_imports = imports([n for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom))])
        local_imports = imports(body)
        aliases = {name: target for target, name in module_imports + local_imports if name}
        modules = {target for target, name in module_imports + local_imports if name is None}
        for target, name in local_imports:
            if is_local(target) and target in EXCLUDED:
                why.setdefault(target, (module, function))
                reached.add(target)  # recorded, not followed: see EXCLUDED
            elif is_local(target):
                why.setdefault(target, (module, function))
                pending.append((target, None))
                if name and name != "*":
                    pending.append((target, name)) if name in function_names(target) else None
        for sub in (s for node in body for s in ast.walk(node)):
            if isinstance(sub, ast.Name):
                if sub.id in defs:
                    pending.append((module, sub.id))
                elif sub.id in aliases and is_local(aliases[sub.id]) and sub.id in function_names(aliases[sub.id]):
                    pending.append((aliases[sub.id], sub.id))
            elif isinstance(sub, ast.Attribute) and isinstance(sub.value, ast.Name) and sub.value.id in modules \
                    and is_local(sub.value.id) and sub.attr in function_names(sub.value.id):
                pending.append((sub.value.id, sub.attr))
    return reached, why


def is_main_block(node):
    return isinstance(node, ast.If) and isinstance(node.test, ast.Compare) \
        and isinstance(node.test.left, ast.Name) and node.test.left.id == "__name__"


def function_names(module):
    return {n.name for n in parse(module).body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}


def dockerfile_copies():
    """Every source path named by a COPY line (continuation lines joined)."""
    text = re.sub(r"\\\n", " ", (ROOT / "Dockerfile").read_text(encoding="utf-8"))
    copied = []
    for line in text.splitlines():
        parts = line.split()
        if parts and parts[0] == "COPY":
            copied += [p for p in parts[1:-1] if not p.startswith("--")]
    return copied


def model_files(modules):
    """String constants naming models/*.json in the given modules."""
    found = set()
    for module in modules:
        for node in ast.walk(parse(module)):
            if isinstance(node, ast.Constant) and isinstance(node.value, str) \
                    and re.fullmatch(r"models/[\w.-]+\.json", node.value):
                found.add(node.value)
    return found


class DockerfileTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reached, cls.why = trace()
        cls.copied = dockerfile_copies()

    def test_every_needed_local_module_is_copied(self):
        needed = sorted(m for m in self.reached if m not in EXCLUDED)
        missing = [f"{m}.py (needed by {self.why[m][0]}{'.' + self.why[m][1] if self.why[m][1] else ''})"
                   for m in needed if f"{m}.py" not in self.copied]
        self.assertFalse(missing, f"api.py needs these files, which the Dockerfile does not copy: {missing}")

    def test_every_model_file_named_by_that_code_is_copied(self):
        needed = model_files(m for m in self.reached if m not in EXCLUDED) - set(EXCLUDED_FILES)
        self.assertIn("models/pooled_surface.json", needed)
        self.assertIn("models/padding_guard.json", needed)
        for path in sorted(needed):
            self.assertTrue((ROOT / path).is_file(), path)
            self.assertIn(path, self.copied, f"{path} is named by the API's code but not copied into the image")

    def test_every_copied_file_exists(self):
        for path in self.copied:
            self.assertTrue((ROOT / path).exists(), f"COPY names {path}, which is not in the repository")

    def test_pinned_requirements_file_exists_and_is_installed(self):
        text = (ROOT / "Dockerfile").read_text(encoding="utf-8")
        match = re.search(r"pip install --no-deps -r (\S+)", text)
        self.assertIsNotNone(match)
        requirements = ROOT / match.group(1)
        self.assertTrue(requirements.is_file())
        self.assertIn(match.group(1), self.copied)
        pins = [line for line in requirements.read_text(encoding="utf-8").splitlines()
                if line.strip() and not line.startswith("#")]
        self.assertTrue(pins)
        self.assertTrue(all("==" in line for line in pins), "every requirement is pinned")

    def test_excluded_modules_are_on_paths_the_image_cannot_take(self):
        self.assertFalse([p for p in self.copied if p.startswith("artifacts")])
        import json
        import encoder_rank
        # Without a weights folder the ridge is chosen, even when the calibration file is absent too.
        ranker = encoder_rank.choose(folder=str(ROOT / "no-such-weights-folder"),
                                     spec_path=str(ROOT / "no-such-encoder_m4.json"))
        self.assertFalse(ranker.uses_encoder)
        self.assertIn("no encoder weights folder", ranker.describe()["fallback_reason"])
        self.assertIn("emblem_bank=None", (ROOT / "api.py").read_text(encoding="utf-8"))
        guard = json.loads((ROOT / "models/padding_guard.json").read_text(encoding="utf-8"))
        self.assertNotIn("repetition_semantic", guard["signals"])
        for module in EXCLUDED:
            self.assertIn(module, self.reached, f"{module} is no longer reached; drop it from EXCLUDED")


if __name__ == "__main__":
    unittest.main()
