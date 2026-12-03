"""Build notebooks/PaperGrader_instructor_colab.ipynb: the instructor's one-notebook check in Google Colab.

    python scripts/build_instructor_colab_notebook.py

The notebook clones the repository at a pinned commit, installs the tested versions in a separate
Python 3.12 environment, runs the public checks, unzips the two private archives from a Google Drive
folder, reruns the development part of the two-year study, rechecks M4 on the final test without
reopening it, ranks one real committee, and ends with a table of every check. Outside Colab it skips
the Drive mount, so it can be tested locally with PG_DRIVE_FOLDER, PG_REPO_URL and PG_WORKDIR.
The built notebook carries no outputs; never commit an executed copy (it would hold private results).
"""
from pathlib import Path
from textwrap import dedent

import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "notebooks" / "PaperGrader_instructor_colab.ipynb"
cells = []


def markdown(source):
    cells.append(nbf.v4.new_markdown_cell(dedent(source).strip()))


def code(source, hidden=False):
    metadata = {"cellView": "form", "jupyter": {"source_hidden": True}} if hidden else {}
    cells.append(nbf.v4.new_code_cell(dedent(source).strip(), metadata=metadata))


markdown("""
# PaperGrader · instructor check in Google Colab

This notebook lets you check PaperGrader's results without installing anything on your own machine.
Open it from GitHub in Colab, put the two private archives in a Google Drive folder (section 1), then
choose **Runtime → Run all**. It needs no GPU: the default CPU runtime is enough. A full run takes
30 to 60 minutes (13 minutes on a desktop CPU with the packages already cached), most of it the
install, copying from Drive, the embeddings and the development evaluation.

What it does, in order:

| Section | What it checks | Needs the private data |
|---|---|---|
| 1. Settings | where the archives are, which commit is checked | |
| 2. Privacy | what happens to the papers in Colab | |
| 3. Setup | clones the repository at the pinned commit, builds a Python 3.12 environment with the tested versions | |
| 4. Public checks | the headline numbers, the recorded results and the synthetic sample, from the repository alone | no |
| 5. Unzip | copies both archives from Drive, checks the encoder weights' SHA-256 | yes |
| 6. Two-year study | reruns the data join, text extraction, embeddings, EDA, the development evaluation and the ridge, and compares each with the committed records | yes |
| 7. M4 on the final test | rescores the 271 final-test papers with the tested weights and compares with the one-time record; trains nothing | yes |
| 8. One real committee | ranks one 2026 committee with the grading tool (M4) and shows the ranks, not the text | yes |
| 9. Summary | every check and whether it passed | |

Nothing here reopens the final test: `pooled_eval.py final` and `pooled_finetune.py confirm` are never run.
""")

markdown("""
## 1. Settings

Change these only if your folder or the commit differs. `DRIVE_FOLDER` must hold the two archives,
exactly as named:

```text
MyDrive/PaperGrader-instructor/
    PaperGrader-data.zip               (670 MB: papers and grades)
    PaperGrader-encoder-weights.zip    (570 MB: the tested M4 weights and tokenizer)
    DATA_ACCESS.md                     (optional: what is inside)
```

If the folder was shared with you rather than created by you, first add it to your Drive: in Google
Drive, right-click the shared folder → **Organize → Add shortcut** → **My Drive**. A shortcut in
*My Drive* appears under `/content/drive/MyDrive/` like a normal folder.

The repository is private. If cloning without a token fails, the notebook reads a GitHub token from
Colab's **Secrets** panel (the key icon on the left) under the name in `GITHUB_TOKEN_SECRET`; a
fine-grained token with read access to the repository's contents is enough. The token is never printed
or stored in the clone.
""")

code("""
import os, sys
from pathlib import Path

DRIVE_FOLDER = "/content/drive/MyDrive/PaperGrader-instructor"
REPO_URL = "https://github.com/kofdarc/PaperGrader"
COMMIT = "7ed28df9c98169d516d96fe8864385ec442ad1a7"   # main on 3 December 2026 (ID after the 4 December history rewrite)
GITHUB_TOKEN_SECRET = "GITHUB_TOKEN"                  # Colab secret name; used only if the public clone fails
COMMITTEE = "Council of the European Union"           # the 2026 committee ranked in section 8 (a final-test committee)
DELETE_COPIES_AT_END = False                          # True: section 10 deletes the unzipped papers and weights

# Local testing only (ignored in Colab unless set): PG_DRIVE_FOLDER, PG_REPO_URL, PG_WORKDIR.
try:
    import google.colab  # noqa: F401
    IN_COLAB = True
except ImportError:
    IN_COLAB = False
DRIVE_FOLDER = Path(os.environ.get("PG_DRIVE_FOLDER", DRIVE_FOLDER))
REPO_URL = os.environ.get("PG_REPO_URL", REPO_URL)
WORK = Path(os.environ.get("PG_WORKDIR", "/content" if IN_COLAB else Path.cwd() / "pg-colab-work")).resolve()
REPO = WORK / "PaperGrader"
VENV = WORK / "pg-venv"
print(f"Running in {'Google Colab' if IN_COLAB else 'a local Jupyter (Drive mount skipped)'}")
print(f"Archives from: {DRIVE_FOLDER}")
print(f"Repository:    {REPO_URL} at {COMMIT[:12]}, cloned into {REPO}")
""")

markdown("""
## 2. Privacy, in plain words

- **Where the papers go.** The grading tool itself runs on the chairs' own computer and sends nothing
  out. In Colab it is different: the archives are copied from your Drive to a Google virtual machine
  that runs under *your* Google account, and the papers are read and scored there. Only you can see
  that machine, but the processing happens on Google's computers, not on yours.
- **What the files hold.** These are the original position papers. Their text is largely anonymised,
  but many files still carry the author's name in the document properties (metadata). Each paper's
  file name holds the country and a numeric delegate ID; this notebook hides the IDs in what it shows.
- **What this notebook shows.** Counts, means, intervals, hashes and ranks. It prints no paper text.
- **Delete the copies when you are done.** Set `DELETE_COPIES_AT_END = True` (section 1) or run
  section 10, then choose **Runtime → Disconnect and delete runtime**, which erases the virtual
  machine and everything on it. Please also delete the archives from your Drive once grading is
  complete, and do not pass them on.
""")

markdown("""
## 3. Setup

The helper below runs each command as a separate process, shows its output as it comes, times it and
records the result for the summary in section 9.
""")

code("""
import base64, hashlib, json, re, shutil, subprocess, time, zipfile
from IPython.display import Markdown, display

RESULTS = []          # one row per check, shown in section 9
SECRETS = []          # strings that must never appear in printed output
NOTEBOOK_START = time.time()


def hide(text):
    \"\"\"Mask secrets and the numeric delegate IDs in paper names, e.g. 'Country (12345678)'.\"\"\"
    for secret in SECRETS:
        text = text.replace(secret, "***")
    return re.sub(r"\\((\\d{6,})\\)", "(ID hidden)", text)


def record(section, check, status, detail="", seconds=None):
    RESULTS.append(dict(section=section, check=check, status=status, detail=detail, seconds=seconds))
    print(f"\\n{status}: {check}" + (f" ({detail})" if detail else "")
          + (f" [{seconds:.0f} s]" if seconds is not None else ""))


def run(command, cwd=None, timeout=3600, quiet=False, env=None):
    \"\"\"Run a command, print its output as it comes (masked), return (exit code, output, seconds).\"\"\"
    started = time.time()
    environment = dict(os.environ, **(env or {}))
    process = subprocess.Popen([str(part) for part in command], cwd=cwd or REPO, env=environment,
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                               text=True, encoding="utf-8", errors="replace")
    lines = []
    try:
        for line in process.stdout:
            lines.append(line)
            if not quiet and not re.search(r"\\d+/\\d+ \\[[\\d:]+<", line):  # skip progress-bar lines
                print(hide(line), end="")
        code = process.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        process.kill()
        code = -1
        lines.append(f"Stopped after {timeout} s.\\n")
    return code, "".join(lines), time.time() - started


# Every project command runs in the pinned environment, on the CPU, without progress bars.
STEP_ENV = dict(PYTHONUTF8="1", PYTHONUNBUFFERED="1", PYTHONDONTWRITEBYTECODE="1", TQDM_DISABLE="1",
                HF_HUB_DISABLE_PROGRESS_BARS="1", HF_HUB_DISABLE_SYMLINKS_WARNING="1",
                TOKENIZERS_PARALLELISM="false", CUDA_VISIBLE_DEVICES="",
                MPLBACKEND="Agg")  # the notebook's inline plotting backend does not exist in pg-venv
""", hidden=True)

markdown("""
### 3a. Mount Google Drive and clone the repository at the pinned commit

Colab asks you to allow access to your Drive. Outside Colab the mount is skipped.
""")

code("""
if IN_COLAB:
    from google.colab import drive
    drive.mount("/content/drive")
WORK.mkdir(parents=True, exist_ok=True)

git_env = dict(GIT_TERMINAL_PROMPT="0")
started = time.time()
if not (REPO / ".git").exists():
    code, output, _ = run(["git", "clone", "--quiet", REPO_URL, REPO], cwd=WORK, env=git_env)
    if code != 0 and IN_COLAB:
        print("The clone without a token failed (the repository is private); reading the token from Colab Secrets.")
        from google.colab import userdata
        try:
            token = userdata.get(GITHUB_TOKEN_SECRET)
        except Exception as error:
            raise SystemExit(f"Could not read the Colab secret {GITHUB_TOKEN_SECRET!r} ({type(error).__name__}). "
                             "Add it in the Secrets panel (key icon) and allow this notebook to use it.")
        SECRETS.append(token)
        header = base64.b64encode(f"x-access-token:{token}".encode()).decode()
        SECRETS.append(header)
        # The token goes in a one-time header: it is not in the URL, the output or .git/config.
        code, output, _ = run(["git", "-c", f"http.extraHeader=Authorization: Basic {header}",
                               "clone", "--quiet", REPO_URL, REPO], cwd=WORK, env=git_env)
    if code != 0:
        raise SystemExit("Could not clone the repository. Check REPO_URL, that your GitHub account can see it, "
                         "and the token in Colab Secrets.")
code, output, _ = run(["git", "-c", "advice.detachedHead=false", "checkout", "--quiet", COMMIT], env=git_env)
if code != 0:
    raise SystemExit(f"Commit {COMMIT} is not in the clone.")
head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO, capture_output=True, text=True).stdout.strip()
dirty = subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"], cwd=REPO,
                       capture_output=True, text=True).stdout.strip()
record("3 Setup", "Repository at the pinned commit", "PASS" if head == COMMIT and not dirty else "FAIL",
       f"HEAD {head[:12]}" + (", tracked files changed" if dirty else ""), time.time() - started)
""")

markdown("""
### 3b. Python version and the pinned requirements

The project was built and tested on **Python 3.12.3** with exact versions: `requirements-api.txt` is
the complete pinned list for grading with the ridge, and the README names the tested versions of the
encoder stack (torch 2.15.0 CPU build, transformers 5.24.1, sentencepiece 0.2.3). The other
requirement files give only lower bounds, so this notebook pins the versions of the team's tested
environment for them too (pandas 3.1.1, matplotlib 3.11.2, sentence-transformers 5.7.0 and the
Hugging Face libraries).

Colab's own Python may not be 3.12 and comes with its own, newer or older, package versions. Rather
than mix the two, this cell uses [`uv`](https://docs.astral.sh/uv/) to build a **separate Python 3.12
environment** (`pg-venv`) and installs the pinned versions there. If Colab's Python is not 3.12, uv
downloads a standalone 3.12 build. Every project command below runs with that environment's Python;
the notebook itself only starts processes and reads their output. PyTorch comes from the CPU-only
index, so no CUDA libraries are downloaded. This takes about 3 to 5 minutes.
""")

code("""
print(f"This notebook's own Python: {sys.version.split()[0]}")
started = time.time()
if shutil.which("uv"):
    UV = ["uv"]
else:
    subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "uv"], check=True)
    UV = [sys.executable, "-m", "uv"]
code, _, _ = run([*UV, "venv", "--quiet", "--allow-existing", "--python", "3.12", VENV], cwd=WORK)
PY = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
if code != 0 or not PY.exists():
    raise SystemExit("Could not create the Python 3.12 environment.")
version = subprocess.run([PY, "-c", "import sys; print(sys.version.split()[0])"],
                         capture_output=True, text=True).stdout.strip()
print(f"Project environment's Python: {version}")

ENCODER_STACK = ["transformers==5.24.1", "sentencepiece==0.2.3", "sentence-transformers==5.7.0",
                 "huggingface_hub==2.4.0", "tokenizers==0.23.3", "safetensors==0.8.0",
                 # transformers needs protobuf to read the DeBERTa tokenizer's spm.model; without it the
                 # tool falls back to the ridge (README "Rank with the fine-tuned encoder (M4)", item 3).
                 "protobuf==7.36.2"]
ANALYSIS = ["pandas==3.1.1", "matplotlib==3.11.2", "httpx==0.29.0"]
# Pinned again so the resolver cannot move them while adding the packages above.
KEEP = ["numpy==2.5.5", "scipy==1.18.1", "scikit-learn==1.9.1", "joblib==1.6.0", "threadpoolctl==3.8.0"]
steps = [
    ("requirements-api.txt (complete pinned list, --no-deps)",
     ["pip", "install", "--no-deps", "-r", "requirements-api.txt"]),
    ("torch 2.15.0, CPU build",
     ["pip", "install", "--no-deps", "--index-url", "https://download.pytorch.org/whl/cpu", "torch==2.15.0"]),
    ("encoder and analysis packages",
     ["pip", "install", *ENCODER_STACK, *ANALYSIS, *KEEP]),
]
failed = []
for label, arguments in steps:
    print(f"Installing {label} ...")
    code, output, _ = run([*UV, *arguments[:2], "--python", PY, *arguments[2:]], quiet=True)
    if code != 0:
        print(output[-3000:])
        failed.append(label)
names = ["numpy", "scipy", "scikit-learn", "pymupdf", "pypdf", "fastapi", "torch", "transformers",
         "sentencepiece", "protobuf", "sentence-transformers", "pandas", "matplotlib"]
query = ("import json, importlib.metadata as m\\n"
         "def v(n):\\n    try: return m.version(n)\\n    except m.PackageNotFoundError: return None\\n"
         f"print(json.dumps({{n: v(n) for n in {names!r}}}))")
answer = subprocess.run([PY, "-c", query], capture_output=True, text=True)
installed = {n: v for n, v in json.loads(answer.stdout or "{}").items() if v}
print("Installed: " + ", ".join(f"{name} {installed.get(name, 'MISSING')}" for name in names))
missing = [name for name in names if name not in installed]
record("3 Setup", "Python 3.12 environment with the pinned versions",
       "PASS" if version.startswith("3.12") and not failed and not missing else "FAIL",
       f"Python {version}" + (f"; failed: {failed}" if failed else "") + (f"; missing: {missing}" if missing else ""),
       time.time() - started)
""")

markdown("""
## 4. Checks that need no private data

These are the three commands the README gives every reviewer. Each runs from the repository alone.

- `scripts/check_public_comparison.py`: the headline numbers in the README and decision case, recomputed
  from lower-level committed records or quoted from them (standard library only).
- `scripts/verify_results.py`: every recorded mean and 95% interval recomputed from the per-committee
  values with the function that wrote them; no model is run.
- `scripts/check_sample.py`: ranks the invented ten-paper committee through `grade.py` and through the
  API, and compares both with the expected result. It shows that the code runs, not how well it ranks.
""")

code("""
def public_check(script, success):
    code, output, seconds = run([PY, script], env=STEP_ENV)
    found = re.findall(r"\\d+ checks: \\d+ passed, \\d+ failed|\\d+ passed, \\d+ failed[^\\n.]*|^MATCH$", output, re.M)
    ok = code == 0 and success(output)
    record("4 Public checks", f"python {script}", "PASS" if ok else "FAIL",
           f"exit {code}; {found[-1] if found else 'no summary line found'}", seconds)


public_check("scripts/check_public_comparison.py",
             lambda out: re.search(r"(\\d+) checks: \\1 passed, 0 failed", out) is not None)
""")

code("""
public_check("scripts/verify_results.py", lambda out: re.search(r"\\d+ passed, 0 failed", out) is not None)
""")

code("""
public_check("scripts/check_sample.py", lambda out: out.strip().splitlines()[-1].strip().endswith("MATCH"))
""")

markdown("""
## 5. Unzip the private archives from Drive

The data archive goes into `data/` (four folders: 2026 papers by committee, the 2026 grade export,
the 2025 papers and the 2025 grades). The weights archive goes into the repository root, because its
paths already start with `artifacts/`. The tool uses the weights only if their SHA-256 is the one
recorded when M4 was scored on the final test, so the hash is checked here too.
""")

code("""
TESTED_SHA256 = "86f6184096a17063e5bed8146f00ccddce76ffe7884c45bc9b961561f0199ab6"
ARCHIVES = {"PaperGrader-data.zip": REPO / "data", "PaperGrader-encoder-weights.zip": REPO}

if not DRIVE_FOLDER.is_dir():
    raise SystemExit(f"The folder {DRIVE_FOLDER} does not exist. Create it in Google Drive (or add a shortcut to "
                     "the shared folder in My Drive) and set DRIVE_FOLDER in section 1.")
missing = [name for name in ARCHIVES if not (DRIVE_FOLDER / name).is_file()]
if missing:
    present = sorted(p.name for p in DRIVE_FOLDER.iterdir())
    raise SystemExit(f"Missing in {DRIVE_FOLDER}: {', '.join(missing)}. Present: {present or 'nothing'}. "
                     "Upload both archives with exactly these names.")

for name, target in ARCHIVES.items():
    started = time.time()
    source = DRIVE_FOLDER / name
    with zipfile.ZipFile(source) as archive:
        members = archive.namelist()
        unsafe = [m for m in members if m.startswith(("/", "\\\\")) or ".." in Path(m).parts]
        if unsafe:
            raise SystemExit(f"{name} holds unsafe paths; not unzipping it.")
        target.mkdir(parents=True, exist_ok=True)
        archive.extractall(target)
    record("5 Unzip", f"Unzip {name}", "PASS",
           f"{source.stat().st_size / 1e6:.0f} MB, {len(members)} entries -> {target.relative_to(WORK)}",
           time.time() - started)

started = time.time()
weights = REPO / "artifacts/finetune/final/model.safetensors"
digest = hashlib.sha256()
with open(weights, "rb") as handle:
    for block in iter(lambda: handle.read(1 << 20), b""):
        digest.update(block)
sha = digest.hexdigest()
print(f"model.safetensors SHA-256 {sha}")
record("5 Unzip", "Encoder weights are the tested file (SHA-256)", "PASS" if sha == TESTED_SHA256 else "FAIL",
       f"{sha[:16]}... expected {TESTED_SHA256[:16]}...", time.time() - started)
for folder in ["2026-papers-by-committee", "2026-db-export", "2025-r2-papers", "2025-grades"]:
    print(f"data/{folder}: {sum(1 for p in (REPO / 'data' / folder).rglob('*') if p.is_file())} files")
""")

markdown("""
## 6. Reproduce the two-year study (development part)

This follows README "Reproduce the two-year study" and `docs/REPRODUCE.md`, part 3. The commands that
would write into `docs/runs/` or `models/` are given an `--output` under `artifacts/colab_check/`
instead, so the fresh results sit beside the committed records and are compared with them, not
written over them.

| Step | Command | Compared with | Colab CPU time (expected) |
|---|---|---|---|
| Join grades and files, draw the final-test split | `pooled_data.py join` | the committed split | seconds |
| Extract text and sections | `pooled_data.py extract` | paper and committee counts | 3 to 8 min |
| Section embeddings (MiniLM, frozen) | `embeddings.py` | used by M2 and M3 below | 3 to 8 min |
| EDA, development part only | `pooled_eda.py` | `eda.json` | about 1 min |
| Development evaluation (B0, M1, M2, M3; 5 folds × 10 repeats) | `pooled_eval.py development` | `development_results.json`, `development_committee_scores.csv` | 5 to 15 min |
| The deployed ridge (M1), refitted on all papers | `pooled_model.py train` | `models/pooled_surface.json` | about 1 min |

**Not run, on purpose:**

- `pooled_eval.py final` and `pooled_finetune.py confirm`: the final test was opened once (26 and 28
  November 2026). Both refuse to run again because their output files exist, and this notebook does not
  call them. Section 7 rechecks M4 on the final test without them.
- Encoder training (`pooled_finetune.py train`, `evaluate`, `train-final`): needs a CUDA GPU, and GPU
  training is not bit-for-bit reproducible; the tested weights come from the archive instead.
- Grading-time measurements (`scripts/time_grading.py`), the padding stress tests and the error
  analysis: their timing depends on the machine, and they are outside the headline comparison. The run
  README lists their commands.

Small gaps are expected only where floating-point arithmetic differs between machines (the MiniLM
embeddings, hence M2 and M3). B0 and M1 use no neural network and should match to the recorded 4
decimals.
""")

code("""
RUN = REPO / "docs/runs/2026-11-26-pooled-strategy"
CHECK = REPO / "artifacts/colab_check"
POOLED = REPO / "artifacts/pooled"


def compare_numbers(fresh, recorded, path=""):
    \"\"\"Largest absolute gap between the numbers of two JSON values, and the paths that differ otherwise.\"\"\"
    if isinstance(recorded, dict) and isinstance(fresh, dict):
        gap, other = 0.0, []
        for key in sorted(set(recorded) | set(fresh)):
            if key not in fresh or key not in recorded:
                other.append(f"{path}/{key} only in one")
                continue
            g, o = compare_numbers(fresh[key], recorded[key], f"{path}/{key}")
            gap, other = max(gap, g), other + o
        return gap, other
    if isinstance(recorded, list) and isinstance(fresh, list):
        if len(recorded) != len(fresh):
            return 0.0, [f"{path} length {len(fresh)} vs {len(recorded)}"]
        gap, other = 0.0, []
        for i, (a, b) in enumerate(zip(fresh, recorded)):
            g, o = compare_numbers(a, b, f"{path}[{i}]")
            gap, other = max(gap, g), other + o
        return gap, other
    if isinstance(recorded, (int, float)) and isinstance(fresh, (int, float)) and not isinstance(recorded, bool):
        return abs(float(fresh) - float(recorded)), []
    return 0.0, ([] if fresh == recorded else [f"{path}: {fresh!r} vs {recorded!r}"])


def study_step(label, command, timeout=3600):
    code, output, seconds = run([PY, *command], env=STEP_ENV, timeout=timeout)
    if code != 0:
        record("6 Two-year study", label, "FAIL", f"exit {code}", seconds)
    return code == 0, output, seconds


ok, output, seconds = study_step("pooled_data.py join", ["pooled_data.py", "join"])
if ok:
    joined = json.loads((POOLED / "join_summary.json").read_text(encoding="utf-8"))
    committed = json.loads((RUN / "final_test_results.json").read_text(encoding="utf-8"))
    same = joined["test_committee_years"] == committed["test_committee_years"]
    record("6 Two-year study", "join: the final-test split is the recorded one", "PASS" if same else "FAIL",
           f"{len(joined['test_committee_years'])} test committee-years, seed {joined['split_seed']}", seconds)
""")

code("""
ok, output, seconds = study_step("pooled_data.py extract",
                                 ["pooled_data.py", "extract", "--workers", str(max(2, os.cpu_count() or 2))])
if ok:
    records = [json.loads(line) for line in open(POOLED / "papers.jsonl", encoding="utf-8")]
    surface = json.loads((REPO / "models/pooled_surface.json").read_text(encoding="utf-8"))
    development = json.loads((RUN / "development_results.json").read_text(encoding="utf-8"))
    final_record = json.loads((RUN / "final_test_results.json").read_text(encoding="utf-8"))
    def count(part):
        rows = [r for r in records if r["part"] == part]
        return len(rows), len({r["committee_year"] for r in rows}), len({r["family"] for r in rows})
    found = dict(all=(len(records), len({r["committee_year"] for r in records}), len({r["family"] for r in records})),
                 development=count("development"), final_test=count("final_test"))
    expected = dict(all=(surface["papers"], surface["committee_years"], surface["families"]),
                    development=(development["papers"], development["committee_years"], None),
                    final_test=(final_record["test_papers"], len(final_record["test_committee_years"]), None))
    match = all(f[:2] == e[:2] and (e[2] is None or f[2] == e[2]) for f, e in
                ((found[k], expected[k]) for k in found))
    for part in found:
        print(f"{part:12} papers, committee-years, families: found {found[part]}, recorded {expected[part]}")
    record("6 Two-year study", "extract: paper, committee-year and family counts", "PASS" if match else "FAIL",
           f"{found['all'][0]} papers = {found['development'][0]} development + {found['final_test'][0]} final test",
           seconds)
""")

code("""
ok, output, seconds = study_step("embeddings.py", ["embeddings.py", "--input", POOLED / "papers.jsonl",
                                                   "--output", POOLED / "minilm.npz",
                                                   "--threads", str(os.cpu_count() or 2)])
if ok:
    saved = re.search(r"Saved (\\d+) papers", output)
    record("6 Two-year study", "embeddings: MiniLM vectors for every paper", "PASS",
           f"{saved.group(1) if saved else '?'} papers embedded", seconds)
""")

code("""
ok, output, seconds = study_step("pooled_eda.py", ["pooled_eda.py", "--output", CHECK / "eda"])
if ok:
    fresh = json.loads((CHECK / "eda/eda.json").read_text(encoding="utf-8"))
    recorded = json.loads((RUN / "eda.json").read_text(encoding="utf-8"))
    gap, other = compare_numbers(fresh, recorded)
    print(f"Largest numeric gap {gap:.6f}; other differences: {other[:5] or 'none'}")
    record("6 Two-year study", "EDA matches eda.json", "PASS" if gap <= 0.001 and not other else "FAIL",
           f"largest gap {gap:.4g}", seconds)
""")

code("""
ok, output, seconds = study_step("pooled_eval.py development",
                                 ["pooled_eval.py", "development", "--output", CHECK / "development"])
if ok:
    fresh = json.loads((CHECK / "development/development_results.json").read_text(encoding="utf-8"))
    recorded = json.loads((RUN / "development_results.json").read_text(encoding="utf-8"))
    print(f"{'arm':34} {'recorded mean [95% interval]':>30} {'rerun':>30}  gap")
    worst = {"neural": 0.0, "plain": 0.0}
    for arm, values in recorded["spearman"].items():
        again = fresh["spearman"].get(arm, {}).get("all")
        before = values["all"]
        if again is None:
            worst["plain"] = 1.0
            print(f"{arm:34} missing in the rerun")
            continue
        gap = max(abs(again[k] - before[k]) for k in ("mean", "low", "high"))
        kind = "neural" if arm.startswith(("M2", "M3")) else "plain"
        worst[kind] = max(worst[kind], gap)
        print(f"{arm:34} {before['mean']:.4f} [{before['low']:.4f}, {before['high']:.4f}]"
              f"   {again['mean']:.4f} [{again['low']:.4f}, {again['high']:.4f}]  {gap:.4f}")
    for label, values in recorded["differences"].items():
        again = fresh["differences"].get(label, {}).get("all", {})
        before = values["all"]
        gap = max(abs(again.get(k, 9) - before[k]) for k in ("mean", "low", "high"))
        kind = "neural" if "M2" in label or "M3" in label else "plain"
        worst[kind] = max(worst[kind], gap)
        print(f"{label:34} {before['mean']:+.4f} [{before['low']:.4f}, {before['high']:.4f}]"
              f"  {again.get('mean', float('nan')):+.4f} [{again.get('low', float('nan')):.4f}, "
              f"{again.get('high', float('nan')):.4f}]  {gap:.4f}")
    record("6 Two-year study", "development: B0 and M1 arms match the record (to 0.0001)",
           "PASS" if worst["plain"] <= 0.00015 else "FAIL", f"largest gap {worst['plain']:.4f}", seconds)
    record("6 Two-year study", "development: M2 and M3 (MiniLM embeddings) within 0.01",
           "PASS" if worst["neural"] <= 0.01 else "FAIL",
           f"largest gap {worst['neural']:.4f}; float arithmetic of the embeddings differs by machine")
""")

code("""
ok, output, seconds = study_step("pooled_model.py train",
                                 ["pooled_model.py", "train", "--output", CHECK / "pooled_surface.json"])
if ok:
    fresh = json.loads((CHECK / "pooled_surface.json").read_text(encoding="utf-8"))
    recorded = json.loads((REPO / "models/pooled_surface.json").read_text(encoding="utf-8"))
    gap, other = compare_numbers(fresh, recorded)
    print(f"Largest numeric gap against models/pooled_surface.json: {gap:.3g}; other differences: {other[:5] or 'none'}")
    record("6 Two-year study", "ridge refit matches models/pooled_surface.json",
           "PASS" if gap <= 1e-6 and not other else "FAIL", f"largest gap {gap:.3g}", seconds)
""")

markdown("""
## 7. M4 on the final test, rechecked

`scripts/recheck_final_comparison.py` is the README's check for authorized reviewers. It refuses any
weight file but the tested one, rescores the 271 final-test papers on the CPU with the grading tool's
own loader, and compares every committee-year with the committed one-time record
(`docs/runs/2026-11-27-finetuned-encoder/final_test_confirmation.json`). It trains, tunes and chooses
nothing, never calls `pooled_finetune.py confirm`, and writes only a new file under
`artifacts/recheck/`. CPU and GPU arithmetic differ slightly, so two nearly tied papers can swap places;
the tolerance is 0.01 per committee-year. About 2 to 6 minutes.
""")

code("""
output_file = REPO / "artifacts/recheck" / f"final_comparison_{time.strftime('%Y%m%d-%H%M%S')}.json"
code, output, seconds = run([PY, "scripts/recheck_final_comparison.py", "--output", output_file],
                            env=STEP_ENV, timeout=3600)
record("7 M4 final test", "recheck_final_comparison.py: every committee-year within 0.01",
       "PASS" if code == 0 else "FAIL", f"exit {code}", seconds)
""")

markdown("""
## 8. Rank one real committee with the grading tool

`grade.py` is the tool a chair would run. With the tested weights present, its first line must say the
papers were ranked by **M4**, the fine-tuned encoder. The report shows ranks, criterion ranks, format
checks and flags; it prints no paper text, and the delegate IDs in the paper names are hidden here.

The committee is set in section 1 (default: the 2026 Council of the European Union, a final-test
committee). As a cross-check, the cell then compares the tool's ranks with the chairs' mean grade for
the same papers. The tool reads the files its own way, so this need not equal the study's value for this
committee-year exactly; it is shown for information, not as a pass or fail.
""")

code("""
committee = REPO / "data/2026-papers-by-committee" / COMMITTEE
if not committee.is_dir():
    raise SystemExit(f"No folder {committee}. Choose one of: "
                     f"{sorted(p.name for p in (REPO / 'data/2026-papers-by-committee').iterdir() if p.is_dir())}")
report_csv = CHECK / "committee_report.csv"
report_csv.unlink(missing_ok=True)
report_csv.parent.mkdir(parents=True, exist_ok=True)
code, output, seconds = run([PY, "grade.py", committee, "--output", report_csv], env=STEP_ENV)
first = output.strip().splitlines()[0] if output.strip() else ""
by_m4 = "by M4" in first and "tested weights" in first
record("8 One committee", f"grade.py ranks 2026 {COMMITTEE} with M4", "PASS" if code == 0 and by_m4 else "FAIL",
       f"exit {code}; first line names {'M4' if by_m4 else 'another model'}", seconds)
""")

code("""
import csv


def ranks(values):
    \"\"\"Average ranks, ties shared (as scipy.stats.rankdata).\"\"\"
    order = sorted(range(len(values)), key=lambda i: values[i])
    result = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        for k in range(i, j + 1):
            result[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return result


def spearman(x, y):
    rx, ry = ranks(x), ranks(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    cov = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    return cov / (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5


if report_csv.exists():
    rows = list(csv.DictReader(open(report_csv, encoding="utf-8")))
    ranked = [r for r in rows if r["rank"]]
    table = list(csv.DictReader(open(POOLED / "table.csv", encoding="utf-8")))
    kept = {json.loads(line)["paper_id"] for line in open(POOLED / "papers.jsonl", encoding="utf-8")}
    label = {r["delegate_id"]: float(r["label"]) for r in table
             if r["committee_year"] == f"2026|{COMMITTEE}" and r["paper_id"] in kept}
    pairs = []
    for r in ranked:
        found = re.search(r"\\((\\d{6,})\\)", r["paper"])
        if found and found.group(1) in label:
            pairs.append((-float(r["rank"]), label[found.group(1)]))
    print(f"{len(ranked)} papers ranked, {sum(1 for r in rows if not r['rank'])} not graded, "
          f"{sum(r['award_reading_list'] == 'True' for r in ranked)} on the award reading list.")
    print(f"Ranked by: {sorted({r['ranked_by'] for r in ranked})}")
    if len(pairs) >= 3:
        rho = spearman([p[0] for p in pairs], [p[1] for p in pairs])
        confirmation = json.loads((REPO / "docs/runs/2026-11-27-finetuned-encoder/final_test_confirmation.json")
                                  .read_text(encoding="utf-8"))
        study = confirmation["per_committee_year"]["M4"].get(f"2026|{COMMITTEE}")
        print(f"Spearman of the tool's ranks with the chairs' mean grade, {len(pairs)} papers in the study: {rho:.3f}"
              + (f" (study's M4 value for this committee-year: {study:.4f})" if study is not None else ""))
        record("8 One committee", "tool ranks against the chairs' mean grade (information)", "INFO",
               f"Spearman {rho:.3f} on {len(pairs)} papers" + (f"; study {study:.4f}" if study is not None else ""))
""")

markdown("""
## 9. Summary
""")

code("""
total = time.time() - NOTEBOOK_START
lines = ["| Section | Check | Result | Detail | Time |", "|---|---|---|---|---|"]
for row in RESULTS:
    seconds = "" if row["seconds"] is None else f"{row['seconds'] / 60:.1f} min" if row["seconds"] >= 90 \\
        else f"{row['seconds']:.0f} s"
    lines.append(f"| {row['section']} | {row['check']} | **{row['status']}** | {hide(row['detail']).replace('|', '/')} "
                 f"| {seconds} |")
counts = {status: sum(r["status"] == status for r in RESULTS) for status in ("PASS", "FAIL", "INFO")}
lines.append("")
lines.append(f"**{counts['PASS']} passed, {counts['FAIL']} failed, {counts['INFO']} for information**, "
             f"total time {total / 60:.0f} min. Not run on purpose: `pooled_eval.py final`, "
             "`pooled_finetune.py confirm` (one-time final test) and the GPU encoder training (section 6).")
display(Markdown("\\n".join(lines)))
""")

markdown("""
## 10. Delete the copies

When you are done, delete the unzipped papers, grades, weights and everything derived from them on
this machine. Set `DELETE_COPIES_AT_END = True` in section 1 to do it as part of **Run all**, or change
it here and run this cell. Then choose **Runtime → Disconnect and delete runtime**. The archives in
your Drive are not touched; please delete them there once grading is complete.
""")

code("""
if DELETE_COPIES_AT_END:
    for path in [REPO / "data", REPO / "artifacts"]:
        shutil.rmtree(path, ignore_errors=True)
        print(f"Deleted {path}")
else:
    print("Copies kept (DELETE_COPIES_AT_END is False). They hold the private papers: delete them when you are done.")
""")

notebook = nbf.v4.new_notebook(cells=cells)
notebook.metadata = {
    "colab": {"provenance": [], "toc_visible": True, "name": OUTPUT.name},
    "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
    "language_info": {"name": "python"},
    "accelerator": "None",
}
nbf.write(notebook, OUTPUT)
print(f"Wrote {OUTPUT.relative_to(ROOT)} ({len(cells)} cells)")
