"""End-to-end reliability check: the real server (uvicorn api:app) and the grade.py CLI on ordinary and
difficult inputs, refusals, repeated use and operational failures, each with its expected behaviour fixed
here before the run and the observed behaviour recorded next to it.

Inputs are built in a temporary folder from the committed synthetic sample (sample/, invented papers), so
the results show how the software behaves, not how well the model ranks. The encoder path is not exercised:
its weights are not in the repository.

  python scripts/reliability_check.py [--output docs/runs/2026-12-02-reliability]

Writes reliability.json and reliability.md to the output folder and exits 1 if any case fails.
"""
import argparse
import csv
import importlib.metadata
import importlib.util
import json
import os
import platform
import re
import shutil
import signal
import socket
import statistics
import subprocess
import sys
import tempfile
import threading
import time
import unicodedata
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parent))
import synthetic_docs as docs  # noqa: E402

ROOT = docs.ROOT
BASE = docs.SAMPLE / "2026" / "nine-seas-assembly"   # the committee used for the difficult inputs
RIDGE = {"PAPERRANKER_RIDGE_ONLY": "1"}
DAMAGED_DOCX = b"PK\x03\x04 this is not a complete file"
# Generic filler, the first three sentences of FILLER in scripts/padding_test.py (that script needs pandas).
FILLER = [
    "The delegation firmly believes that this matter is of the utmost importance to the international community as a whole.",
    "It is essential that all member states work together in a spirit of cooperation and mutual respect to find lasting solutions.",
    "The delegation looks forward to constructive dialogue with fellow delegates throughout the course of the conference.",
]
PACKAGES = ["fastapi", "starlette", "pydantic", "uvicorn", "python-multipart", "httpx", "numpy", "scipy",
            "scikit-learn", "pypdf", "pymupdf"]
# Effects on the chair, in the words of the brief.
NOTHING = "Nothing to do: the ranking is complete."
BY_HAND = "Read this paper by hand."
RESUBMIT = "Ask the delegate for a resubmission."
FALLBACK = "Nothing to do; the ranking came from the fallback model (the ridge), and the answer says so."
RESEND = "Fix the upload as the message says and send it again; nothing was ranked."


# ---------- the server ----------

def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class Server:
    """uvicorn api:app as a subprocess, with its own TMPDIR so leftover uploads can be counted."""

    def __init__(self, name, work, env=None, port=None):
        self.name, self.extra = name, dict(env or {})
        self.tmp = Path(work) / f"server-tmp-{name}"
        self.tmp.mkdir(parents=True, exist_ok=True)
        self.log_path = Path(work) / f"server-{name}.log"
        self.port = port or free_port()
        self.proc = None

    @property
    def url(self):
        return f"http://127.0.0.1:{self.port}"

    def start(self, wait=60):
        env = {k: v for k, v in os.environ.items() if not k.startswith(("PAPERRANKER_", "PAPERGRADER_"))}
        env.update(self.extra, TMPDIR=str(self.tmp))
        self.log = open(self.log_path, "ab")
        self.proc = subprocess.Popen([sys.executable, "-m", "uvicorn", "api:app", "--host", "127.0.0.1", "--port",
                                      str(self.port), "--no-access-log"], cwd=ROOT, env=env, stdout=self.log,
                                     stderr=subprocess.STDOUT)
        deadline = time.time() + wait
        while time.time() < deadline:
            if self.proc.poll() is not None:
                return False
            try:
                if httpx.get(self.url + "/health", timeout=2).status_code == 200:
                    return True
            except httpx.HTTPError:
                pass
            time.sleep(0.2)
        return False

    def stop(self, sig=signal.SIGTERM):
        if self.proc and self.proc.poll() is None:
            self.proc.send_signal(sig)
            try:
                self.proc.wait(20)
            except subprocess.TimeoutExpired:
                self.proc.kill()
                self.proc.wait()
        if getattr(self, "log", None):
            self.log.close()

    def output(self):
        return self.log_path.read_text(encoding="utf-8", errors="replace")

    def rss_kb(self):
        out = subprocess.run(["ps", "-o", "rss=", "-p", str(self.proc.pid)], capture_output=True, text=True).stdout
        return int(out.strip()) if out.strip() else None

    def leftovers(self):
        return sorted(p.name for p in self.tmp.iterdir())


def uploads(paths, names=None):
    names = names or [Path(p).name for p in paths]
    return [("files", (name, Path(p).read_bytes(), "application/octet-stream")) for p, name in zip(paths, names)]


def rank(server, files, timeout=120):
    """POST /rank; returns (status, json or text, client seconds)."""
    start = time.perf_counter()
    response = httpx.post(server.url + "/rank", files=files, timeout=timeout)
    seconds = time.perf_counter() - start
    try:
        body = response.json()
    except ValueError:
        body = response.text
    return response.status_code, body, seconds


def quietly(function, *args):
    """function(*args), or (None, error text, 0) if the connection fails (a killed server)."""
    try:
        return function(*args)
    except httpx.HTTPError as error:
        return None, f"{type(error).__name__}: {error}", 0


def stable(body):
    """The answer without the field that is meant to vary (the server's own timing)."""
    return {k: v for k, v in body.items() if k != "seconds"} if isinstance(body, dict) else body


def ranks_of(body):
    return {p["paper"]: p["rank"] for p in body.get("ranked", [])} if isinstance(body, dict) else {}


def detail(body):
    return body.get("detail") if isinstance(body, dict) else str(body)[:300]


def raw_send(server, data, read=True, timeout=30):
    """Send raw bytes on a socket; returns the first response line (or None if not read)."""
    with socket.create_connection(("127.0.0.1", server.port), timeout=timeout) as s:
        s.sendall(data)
        if not read:
            return None
        received = b""
        try:
            while b"\r\n\r\n" not in received:
                chunk = s.recv(65536)
                if not chunk:
                    break
                received += chunk
            head, _, rest = received.partition(b"\r\n\r\n")
            length = re.search(rb"content-length: *(\d+)", head, re.I)
            while length and len(rest) < int(length.group(1)):
                chunk = s.recv(65536)
                if not chunk:
                    break
                rest += chunk
        except socket.timeout:
            return "timeout: " + received.decode("latin-1")[:200]
        return (received.split(b"\r\n", 1)[0].decode("latin-1"), rest.decode("utf-8", "replace")[:300])


def http_bytes(server, files):
    """A complete multipart POST /rank request as bytes, built by httpx."""
    request = httpx.Request("POST", server.url + "/rank", files=files)
    body = request.read()
    head = [f"POST /rank HTTP/1.1", f"Host: 127.0.0.1:{server.port}"]
    head += [f"{k}: {v}" for k, v in request.headers.items() if k.lower() != "host"]
    return "\r\n".join(head).encode() + b"\r\n\r\n", body


# ---------- the CLI ----------

def cli(args, env=None):
    full = {k: v for k, v in os.environ.items() if not k.startswith(("PAPERRANKER_", "PAPERGRADER_"))}
    full.update(env or {})
    result = subprocess.run([sys.executable, "grade.py", *map(str, args)], cwd=ROOT, env=full, capture_output=True,
                            text=True, timeout=300)
    return result.returncode, result.stdout, result.stderr


def cli_ranks(folder, work, extra=(), env=None):
    out = Path(work) / f"cli-{abs(hash((str(folder), extra)))}.csv"
    code, stdout, stderr = cli([folder, "--output", out, *extra], env)
    ranks = {}
    if code == 0:
        with open(out, encoding="utf-8", newline="") as stream:
            ranks = {r["paper"]: int(r["rank"]) for r in csv.DictReader(stream) if r["rank"]}
    return code, ranks, stdout, stderr


# ---------- the record ----------

class Record:
    def __init__(self):
        self.cases = []

    def add(self, id, group, sent, expected, run):
        """run() returns (observed dict, passed bool, effect str). A crash of the check itself is a failure."""
        start = time.perf_counter()
        try:
            observed, passed, effect = run()
        except Exception as error:  # the check could not complete: recorded as a failure, never skipped
            observed, passed, effect = {"check_crashed": f"{type(error).__name__}: {error}"}, False, "unknown"
        case = dict(id=id, group=group, sent=sent, expected=expected, observed=observed, passed=bool(passed),
                    effect_on_user=effect, check_seconds=round(time.perf_counter() - start, 2))
        self.cases.append(case)
        print(f"{'PASS' if passed else 'FAIL'}  {id}", flush=True)
        if not passed:
            print("      observed:", json.dumps(observed, ensure_ascii=False)[:600], flush=True)
        return case


def committee_files(folder):
    return sorted(Path(folder).glob("*.docx"))


def run_cases(work, record):
    work = Path(work)
    vocab_source = committee_files(BASE)
    server = Server("main", work, RIDGE)
    if not server.start():
        raise SystemExit("The main server did not start:\n" + server.output())
    ordinary = {}

    # ----- ordinary: every sample committee-year through /rank and through the CLI -----
    for folder in docs.committees():
        label = f"{folder.parent.name}/{folder.name}"

        def run(folder=folder, label=label):
            status, body, seconds = rank(server, uploads(committee_files(folder)))
            code, cli_rank, _, _ = cli_ranks(folder, work, ("--ridge",))
            got = ranks_of(body)
            ordinary[label] = body
            observed = dict(status=status, ranked=len(got), not_graded=body.get("not_graded"),
                            ranks=got, cli_exit=code, cli_ranks_equal=got == cli_rank,
                            ranked_by=body.get("ranked_by"), padding_check=body.get("padding_check"),
                            client_seconds=round(seconds, 3))
            ok = (status == 200 and len(got) == 10 and body["not_graded"] == []
                  and sorted(got.values()) == list(range(1, 11)) and code == 0 and got == cli_rank
                  and body["ranked_by"] == "M1 ridge")
            return observed, ok, NOTHING
        record.add(f"ordinary-{label}", "ordinary", f"the 10 Word papers of sample/{label} to /rank, and the same "
                   "folder to grade.py --ridge",
                   "200; 10 ranked; not_graded empty; ranks are a permutation of 1..10; every rank equals grade.py's "
                   "on the same folder; ranked_by 'M1 ridge'", run)
    base_label = "2026/nine-seas-assembly"
    base_ranks = ranks_of(ordinary.get(base_label, {}))
    by_rank = {r: p for p, r in base_ranks.items()}

    # ----- difficult inputs -----
    def damaged_docx():
        bad = work / "damaged" / "damaged-paper.docx"
        bad.parent.mkdir(exist_ok=True)
        bad.write_bytes(DAMAGED_DOCX)
        status, body, _ = rank(server, uploads(committee_files(BASE) + [bad]))
        got, ng = ranks_of(body), body.get("not_graded", []) if isinstance(body, dict) else []
        observed = dict(status=status, ranks=got, not_graded=ng)
        ok = (status == 200 and got == base_ranks and len(ng) == 1 and ng[0]["paper"] == "damaged-paper"
              and "damaged" in ng[0]["reason"] and "resubmit" in ng[0]["reason"])
        return observed, ok, RESUBMIT + " The other 10 are ranked as if it were absent."
    record.add("difficult-damaged-docx", "difficult", "the 10 base papers plus damaged-paper.docx (a truncated zip)",
               "200; the 10 good papers ranked exactly as without it; damaged-paper in not_graded with a reason "
               "saying the Word file is damaged and asking for a resubmission", damaged_docx)

    def damaged_word_good_pdf():
        target = by_rank.get(5)
        folder = work / "word-damaged-pdf-ok"
        folder.mkdir(exist_ok=True)
        files = [p for p in committee_files(BASE) if p.stem != target]
        (folder / f"{target}.docx").write_bytes(DAMAGED_DOCX)
        docs.write_pdf(folder / f"{target}.pdf", docs.read_paper(BASE / f"{target}.docx"))
        status, body, _ = rank(server, uploads(files + [folder / f"{target}.docx", folder / f"{target}.pdf"]))
        paper = next((p for p in body.get("ranked", []) if p["paper"] == target), None) if isinstance(body, dict) else None
        observed = dict(status=status, paper=target, rank_before=5, rank_after=paper and paper["rank"],
                        files=paper and paper["files"], review=paper and paper["review"],
                        not_graded=body.get("not_graded") if isinstance(body, dict) else None)
        ok = (status == 200 and paper is not None and len(ranks_of(body)) == 10 and paper["files"] == "pdf+word"
              and "Word file is damaged" in paper["review"][0] and "graded from the PDF file only" in paper["review"][0]
              and body["not_graded"] == [])
        return observed, ok, RESUBMIT + " The paper is ranked from its PDF meanwhile; the review line says so."
    record.add("difficult-word-damaged-pdf-fine", "difficult",
               "the base committee with one paper's .docx replaced by a truncated zip and a text PDF of the same paper "
               "added under the same name",
               "200; 10 ranked; that paper is graded from the PDF (files 'pdf+word'), its first review line says the "
               "Word file is damaged and it was graded from the PDF only; not_graded empty", damaged_word_good_pdf)

    def near_empty():
        source = committee_files(BASE)[0]
        target = docs.write_docx(source, work / "near-empty" / "near-empty-paper.docx",
                                 body=["The delegation supports the committee.", "", "", ""])
        status, body, _ = rank(server, uploads(committee_files(BASE) + [target]))
        paper = next((p for p in body.get("ranked", []) if p["paper"] == "near-empty-paper"), None) \
            if isinstance(body, dict) else None
        ng = [p for p in body.get("not_graded", []) if p["paper"] == "near-empty-paper"] if isinstance(body, dict) else []
        others = [p["paper"] for p in body.get("ranked", []) if p["paper"] != "near-empty-paper"] \
            if isinstance(body, dict) else []
        observed = dict(status=status, rank=paper and paper["rank"], of=paper and paper["of"],
                        words=paper and paper["words"], review=paper and paper["review"], flags=paper and paper["flags"],
                        not_graded=ng, others_keep_their_order=others == sorted(others, key=base_ranks.get))
        ok = status == 200 and (bool(ng) or (paper is not None and paper["rank"] == paper["of"] and paper["review"]))
        return observed, ok, BY_HAND + " It is ranked last with review lines saying its sections are empty."
    record.add("difficult-near-empty-paper", "difficult",
               "the 10 base papers plus a paper with a header and a five-word body",
               "200; the near-empty paper is either in not_graded with a reason, or ranked last with at least one "
               "review line", near_empty)

    def zero_bytes():
        empty = work / "zero" / "blank-paper.docx"
        empty.parent.mkdir(exist_ok=True)
        empty.write_bytes(b"")
        status, body, _ = rank(server, uploads(committee_files(BASE) + [empty]))
        observed = dict(status=status, detail=detail(body))
        return observed, status == 400 and "blank-paper.docx is empty" in str(detail(body)), RESEND
    record.add("difficult-zero-byte-file", "difficult", "the 10 base papers plus a 0-byte blank-paper.docx",
               "400 naming the empty file (documented refusal: the whole upload is refused)", zero_bytes)

    def duplicate():
        target = by_rank.get(3)
        copy = work / "duplicate" / f"copy-of-{target}.docx"
        copy.parent.mkdir(exist_ok=True)
        shutil.copy2(BASE / f"{target}.docx", copy)
        status, body, _ = rank(server, uploads(committee_files(BASE) + [copy]))
        rows = {p["paper"]: p for p in body.get("ranked", [])} if isinstance(body, dict) else {}
        a, b = rows.get(target), rows.get(copy.stem)
        observed = dict(status=status, ranked=len(rows), original=a and {k: a[k] for k in ("rank", "deviation", "flags")},
                        copy=b and {k: b[k] for k in ("rank", "deviation", "flags")},
                        any_flag_mentions_a_copy=any(re.search(r"cop|duplicate|identical", f, re.I)
                                                     for p in (a, b) if p for f in p["flags"] + p["review"]))
        ok = status == 200 and len(rows) == 11 and a and b and a["rank"] == b["rank"] and a["deviation"] == b["deviation"]
        return observed, ok, ("Notice the copy by hand: the two get the same rank and nothing says they are the "
                              "same file.")
    record.add("difficult-same-paper-twice", "difficult",
               "the 10 base papers plus the rank-3 paper again under the name copy-of-<name>.docx",
               "200; 11 ranked; the two copies have the same deviation and the same rank (the tool makes no "
               "duplicate check, so no flag is expected; whether one appears is recorded)", duplicate)

    def padded():
        # The paper ranked nearest to 6 that carried no flag in the ordinary run (the synthetic sample is written
        # from templates, so the guard already flags some unmodified papers).
        flags_before = {p["paper"]: p["flags"] for p in ordinary.get(base_label, {}).get("ranked", [])}
        clean = [p for p in base_ranks if not flags_before.get(p)]
        target = min(clean, key=lambda p: (abs(base_ranks[p] - 6), base_ranks[p])) if clean else by_rank.get(6)
        source = BASE / f"{target}.docx"
        paper = docs.read_paper(source)
        body = list(paper["body"])
        body[3] += " " + " ".join(FILLER * 8)
        folder = work / "padded"
        docs.write_docx(source, folder / f"{target}.docx", body=body)
        files = [p for p in committee_files(BASE) if p.stem != target] + [folder / f"{target}.docx"]
        status, response, _ = rank(server, uploads(files))
        row = next((p for p in response.get("ranked", []) if p["paper"] == target), None) \
            if isinstance(response, dict) else None
        added = len(" ".join(FILLER * 8).split())
        observed = dict(status=status, paper=target, words_added=added, rank_before=base_ranks.get(target),
                        flags_before=flags_before.get(target),
                        padding_check_ordinary=ordinary.get(base_label, {}).get("padding_check"),
                        rank_after=row and row["rank"],
                        words_after=row and row["words"], flags=row and row["flags"],
                        padding_check=response.get("padding_check") if isinstance(response, dict) else None)
        ok = status == 200 and row is not None and any(f.startswith("Possible padding") for f in row["flags"])
        return observed, ok, (BY_HAND + " The flag says the paper may be padded; its rank is not undone, so the chair "
                              "judges whether the rank is deserved.")
    record.add("difficult-padded-paper", "difficult",
               "the base committee with one paper's resolutions padded by three generic filler sentences repeated 8 "
               "times (the paper ranked nearest to 6 among those with no flag in the ordinary run)",
               "200; the padded paper carries a 'Possible padding' flag; its rank before and after is recorded "
               "(the guard flags, it does not undo a rank change)", padded)

    def small(n):
        def run():
            status, body, _ = rank(server, uploads(committee_files(BASE)[:n]))
            got = ranks_of(body)
            pc = body.get("padding_check") if isinstance(body, dict) else None
            observed = dict(status=status, ranks=got, padding_check=pc)
            ok = (status == 200 and sorted(got.values()) == list(range(1, n + 1)) and pc is not None
                  and "skipped" in pc and "at least 5" in pc)
            return observed, ok, NOTHING + " The answer says the padding check did not run."
        return run
    record.add("difficult-four-papers", "difficult", "4 of the base papers",
               "200; ranks 1..4; padding_check says it was skipped because it needs at least 5 papers", small(4))
    record.add("difficult-two-papers", "difficult", "2 of the base papers",
               "200; ranks 1 and 2; padding_check says it was skipped", small(2))

    renamed = {by_rank.get(1): "République de Côte d’Ivoire", by_rank.get(4): "São Tomé e Príncipe",
               by_rank.get(10): "Kingdom of Brelloria (final v2) copy"}

    def names():
        folder = work / "names"
        folder.mkdir(exist_ok=True)
        paths = []
        for p in committee_files(BASE):
            target = folder / (renamed.get(p.stem, p.stem) + ".docx")
            shutil.copy2(p, target)
            paths.append(target)
        status, body, _ = rank(server, uploads(paths))
        got = {unicodedata.normalize("NFC", k): v for k, v in ranks_of(body).items()}
        expected = {unicodedata.normalize("NFC", renamed.get(k, k)): v for k, v in base_ranks.items()}
        code, cli_got, _, cli_err = cli_ranks(folder, work, ("--ridge",))
        cli_got = {unicodedata.normalize("NFC", k): v for k, v in cli_got.items()}
        observed = dict(status=status, ranks=got, same_ranks_as_original_names=got == expected, cli_exit=code,
                        cli_same=cli_got == expected, cli_stderr=cli_err[-300:])
        return observed, status == 200 and got == expected and code == 0 and cli_got == expected, NOTHING
    record.add("difficult-non-ascii-and-spaced-names", "difficult",
               "the base committee with three files renamed to 'République de Côte d’Ivoire.docx', "
               "'São Tomé e Príncipe.docx' and 'Kingdom of Brelloria (final v2) copy.docx'; API and CLI",
               "200 and CLI exit 0; the names come back unchanged (compared after Unicode NFC normalisation) with the "
               "same ranks as under the original names", names)

    def image_pdf():
        (work / "scan").mkdir(exist_ok=True)
        scan = docs.write_image_only_pdf(work / "scan" / "scanned-paper.pdf")
        status, body, _ = rank(server, uploads(committee_files(BASE) + [scan]))
        paper = next((p for p in body.get("ranked", []) if p["paper"] == "scanned-paper"), None) \
            if isinstance(body, dict) else None
        ng = [p for p in body.get("not_graded", []) if p["paper"] == "scanned-paper"] if isinstance(body, dict) else []
        others = {k: v for k, v in ranks_of(body).items() if k != "scanned-paper"}
        says_no_text = re.compile(r"no (readable )?text|text layer|scan|OCR", re.I)
        observed = dict(status=status, ranked_others=len(others), scanned_rank=paper and paper["rank"],
                        scanned_words=paper and paper["words"], scanned_review=paper and paper["review"], not_graded=ng)
        ok = status == 200 and len(others) == 10 and (
            bool(ng) or (paper is not None and any(says_no_text.search(r) for r in paper["review"])))
        effect = RESUBMIT + " The message says the PDF has no text layer." if ng else \
            "The scan is ranked as an ordinary paper with 0 words; nothing tells the chair it is a scan."
        return observed, ok, effect
    record.add("difficult-pdf-without-text-layer", "difficult",
               "the 10 base papers plus scanned-paper.pdf, a PDF of shapes with no text layer",
               "200; the 10 good papers ranked; the scan is either in not_graded with a reason, or ranked with a "
               "review line saying its text could not be read (no text layer, scan or OCR)", image_pdf)

    # ----- refusals -----
    def refusal(files_fn, status_expected, text, effect=RESEND):
        def run():
            status, body, _ = rank(server, files_fn())
            observed = dict(status=status, detail=detail(body))
            return observed, status == status_expected and text in str(detail(body)), effect
        return run
    one = committee_files(BASE)[:1]
    record.add("refusal-one-paper", "refusal", "one Word paper",
               "422 with a reason asking for the whole committee",
               refusal(lambda: uploads(one), 422, "whole committee", "Send the whole committee; nothing was ranked."))
    extra = work / "extra"
    extra.mkdir(exist_ok=True)
    (extra / "notes.txt").write_text("chair notes", encoding="utf-8")
    (extra / "old-paper.doc").write_bytes(b"\xd0\xcf\x11\xe0 legacy Word file")
    record.add("refusal-txt-file", "refusal", "the 10 base papers plus notes.txt",
               "415 saying only .docx and .pdf are accepted",
               refusal(lambda: uploads(committee_files(BASE) + [extra / "notes.txt"]), 415, "Only .docx and .pdf"))
    record.add("refusal-doc-file", "refusal", "the 10 base papers plus old-paper.doc",
               "415 asking to resave it as .docx",
               refusal(lambda: uploads(committee_files(BASE) + [extra / "old-paper.doc"]), 415, "resave it as .docx"))
    big = extra / "huge-paper.pdf"
    with open(big, "wb") as out:
        out.write(b"%PDF-1.4\n" + b"0" * 21_000_000)
    record.add("refusal-file-over-20mb", "refusal", "the 10 base papers plus a 21 MB huge-paper.pdf",
               "413 saying the file is larger than 20 MB",
               refusal(lambda: uploads(committee_files(BASE) + [big]), 413, "larger than 20 MB"))

    def no_files():
        response = httpx.post(server.url + "/rank", timeout=30)
        body = response.json()
        observed = dict(status=response.status_code, detail=body.get("detail"))
        return observed, response.status_code == 422 and "files" in json.dumps(body), RESEND
    record.add("refusal-no-files", "refusal", "POST /rank with no body",
               "422 naming the missing field 'files'", no_files)
    record.add("refusal-same-name-twice", "refusal", "the 10 base papers with one of them sent a second time",
               "400 saying the file was sent twice",
               refusal(lambda: uploads(committee_files(BASE) + committee_files(BASE)[:1]), 400, "sent twice"))
    record.add("refusal-too-many-files", "refusal", "401 tiny .docx files",
               "413 saying at most 400 files are accepted",
               refusal(lambda: [("files", (f"p{i}.docx", b"x", "application/octet-stream")) for i in range(401)],
                       413, "At most 400 files"))

    def traversal():
        files = uploads(committee_files(BASE))
        name, data, kind = files[0][1]
        files[0] = ("files", ("../../escaped-paper.docx", data, kind))
        status, body, _ = rank(server, files)
        found = [str(p) for p in work.rglob("escaped-paper.docx")]
        observed = dict(status=status, ranked_names=sorted(ranks_of(body)), escaped_files_found=found)
        ok = status == 200 and "escaped-paper" in ranks_of(body) and not found
        return observed, ok, NOTHING
    record.add("refusal-path-in-file-name", "refusal",
               "the base committee with one file sent under the name '../../escaped-paper.docx'",
               "200; the folder part is dropped (ranked as 'escaped-paper'); no file is written outside the request's "
               "temporary folder (none named escaped-paper.docx anywhere under the work folder afterwards)", traversal)

    # ----- malformed requests and disconnects on the main server -----
    def raw_case(build, ok_statuses):
        def run():
            line = raw_send(server, build())
            status = int(line[0].split()[1]) if isinstance(line, tuple) and line[0].startswith("HTTP/") else None
            follow, body, _ = rank(server, uploads(committee_files(BASE)))
            observed = dict(response_line=line[0] if isinstance(line, tuple) else line,
                            body=line[1] if isinstance(line, tuple) else None,
                            next_request_status=follow, next_answer_identical=stable(body) == stable(ordinary[base_label]))
            ok = status in ok_statuses and follow == 200 and observed["next_answer_identical"]
            return observed, ok, RESEND
        return run
    host = f"Host: 127.0.0.1:{server.port}"
    record.add("failure-malformed-multipart", "failure",
               "POST /rank declared multipart/form-data with a boundary, body 'this is not multipart'",
               "a 400 or 422 with a message (not a 500); the next ordinary request is answered identically",
               raw_case(lambda: (f"POST /rank HTTP/1.1\r\n{host}\r\nContent-Type: multipart/form-data; boundary=XYZ\r\n"
                                 "Content-Length: 21\r\nConnection: close\r\n\r\nthis is not multipart").encode(),
                        {400, 422}))
    record.add("failure-multipart-without-boundary", "failure",
               "POST /rank declared multipart/form-data with no boundary",
               "a 400 or 422 (not a 500); the next ordinary request is answered identically",
               raw_case(lambda: (f"POST /rank HTTP/1.1\r\n{host}\r\nContent-Type: multipart/form-data\r\n"
                                 "Content-Length: 5\r\nConnection: close\r\n\r\nhello").encode(), {400, 422}))
    record.add("failure-json-body", "failure", "POST /rank with a JSON body {\"files\": []}",
               "422 (not a 500); the next ordinary request is answered identically",
               raw_case(lambda: (f"POST /rank HTTP/1.1\r\n{host}\r\nContent-Type: application/json\r\n"
                                 "Content-Length: 13\r\nConnection: close\r\n\r\n{\"files\": []}").encode(), {422}))
    record.add("failure-declared-300mb-plus", "failure",
               "POST /rank declaring Content-Length 400000000 and sending only a few bytes",
               "413 at once, from the size limit, without waiting for the body; the next request is answered identically",
               raw_case(lambda: (f"POST /rank HTTP/1.1\r\n{host}\r\nContent-Type: multipart/form-data; boundary=XYZ\r\n"
                                 "Content-Length: 400000000\r\nConnection: close\r\n\r\n--XYZ").encode(), {413}))

    def disconnect(partial):
        def run():
            head, body = http_bytes(server, uploads(committee_files(BASE)))
            if partial:  # declare the full size, send a third of the body, hang up
                raw_send(server, head + body[:len(body) // 3], read=False)
            else:  # send everything, hang up before the answer
                raw_send(server, head + body, read=False)
            time.sleep(2)
            follow, answer, _ = rank(server, uploads(committee_files(BASE)))
            time.sleep(0.5)
            log = server.output()
            observed = dict(next_request_status=follow,
                            next_answer_identical=stable(answer) == stable(ordinary[base_label]),
                            leftover_upload_folders=server.leftovers(), traceback_in_server_log="Traceback" in log)
            ok = follow == 200 and observed["next_answer_identical"] and not observed["leftover_upload_folders"] \
                and not observed["traceback_in_server_log"]
            return observed, ok, "Nothing: the client that hung up gets no answer; other requests are unaffected."
        return run
    record.add("failure-client-disconnects-mid-upload", "failure",
               "a raw request declaring the base committee's full size, cut off after a third of the body",
               "the server carries on: the next request is answered identically, no upload folder is left, no "
               "traceback in the server log", disconnect(True))
    record.add("failure-client-disconnects-before-answer", "failure",
               "the full base committee sent on a raw socket that is closed before the answer",
               "the server carries on: the next request is answered identically, no upload folder is left, no "
               "traceback in the server log", disconnect(False))

    def main_leftovers():
        left = server.leftovers()
        log = server.output()
        observed = dict(leftover_upload_folders=left, traceback_in_server_log="Traceback" in log,
                        error_lines_in_server_log=[l for l in log.splitlines() if " ERROR " in l][:10])
        return observed, not left and not observed["traceback_in_server_log"], NOTHING
    record.add("repeated-no-leftovers-main-server", "repeated",
               "after every case above on the main server (successes, refusals, malformed requests, disconnects)",
               "no upload folder left in the server's temporary directory and no traceback in its log", main_leftovers)
    server.stop()

    # ----- repeated use on a fresh server -----
    repeat = Server("repeat", work, RIDGE)
    repeat.start()
    rss = dict(after_start_kb=repeat.rss_kb())
    base_files = uploads(committee_files(BASE))
    latencies, answers = [], []

    def same_25():
        for i in range(25):
            status, body, seconds = rank(repeat, base_files)
            latencies.append(seconds)
            answers.append((status, stable(body)))
            if i == 0:
                rss["after_first_request_kb"] = repeat.rss_kb()
        observed = dict(requests=25, statuses=sorted({s for s, _ in answers}),
                        distinct_answers=len({json.dumps(a, sort_keys=True) for _, a in answers}),
                        identical_to_the_main_server=answers[0][1] == stable(ordinary[base_label]),
                        client_seconds_median=round(statistics.median(latencies), 3),
                        client_seconds_max=round(max(latencies), 3), client_seconds_first=round(latencies[0], 3))
        ok = observed["statuses"] == [200] and observed["distinct_answers"] == 1 and observed["identical_to_the_main_server"]
        return observed, ok, NOTHING
    record.add("repeated-same-committee-25-times", "repeated", "the base committee 25 times to one server process",
               "25 x 200 and one distinct answer (JSON compared without 'seconds'), equal to the main server's answer",
               same_25)

    def interleaved():
        mismatches, times = [], []
        for round_ in range(4):
            for folder in docs.committees():
                label = f"{folder.parent.name}/{folder.name}"
                status, body, seconds = rank(repeat, uploads(committee_files(folder)))
                times.append(seconds)
                if status != 200 or stable(body) != stable(ordinary[label]):
                    mismatches.append(f"round {round_ + 1} {label}: {status}")
        observed = dict(requests=len(times), mismatches=mismatches, client_seconds_median=round(statistics.median(times), 3),
                        client_seconds_max=round(max(times), 3))
        return observed, not mismatches, NOTHING
    record.add("repeated-six-committees-interleaved", "repeated",
               "all six committees in turn, 4 rounds (24 requests), to the same server",
               "every answer equal to that committee's ordinary answer from the main server (without 'seconds')",
               interleaved)

    def concurrent():
        results, threads = {}, []

        def send(folder, slot):
            label = f"{folder.parent.name}/{folder.name}"
            status, body, _ = rank(repeat, uploads(committee_files(folder)))
            results[(label, slot)] = status == 200 and stable(body) == stable(ordinary[label])
        for slot in range(2):
            for folder in docs.committees():
                threads.append(threading.Thread(target=send, args=(folder, slot)))
        start = time.perf_counter()
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        observed = dict(requests=len(results), identical=sum(results.values()),
                        wall_seconds=round(time.perf_counter() - start, 3))
        return observed, len(results) == 12 and all(results.values()), NOTHING
    record.add("repeated-12-concurrent-requests", "repeated",
               "12 requests at once (the six committees twice) from 12 client threads",
               "12 x 200, each equal to that committee's ordinary answer", concurrent)

    def memory_and_leftovers():
        rss["after_all_kb"] = repeat.rss_kb()
        growth = rss["after_all_kb"] - rss["after_first_request_kb"]
        observed = dict(rss, growth_after_first_request_kb=growth, leftover_upload_folders=repeat.leftovers())
        return observed, growth <= 50_000 and not observed["leftover_upload_folders"], NOTHING
    record.add("repeated-memory-and-leftovers", "repeated",
               "the repeat server after its 61 requests (resident memory by ps -o rss)",
               "resident memory grows by at most 50 MB between the first request and the last; no upload folder left",
               memory_and_leftovers)
    repeat.stop()

    # ----- operational failures -----
    def no_weights():
        default = ROOT / "artifacts" / "finetune" / "final"
        srv = Server("no-weights", work)  # no PAPERRANKER_RIDGE_ONLY, no PAPERRANKER_ENCODER
        started = srv.start()
        health = httpx.get(srv.url + "/health", timeout=10).json() if started else {}
        status, body, _ = rank(srv, uploads(committee_files(BASE))) if started else (None, {}, 0)
        srv.stop()
        observed = dict(default_weights_folder_exists=default.exists(), health_ranked_by=health.get("ranked_by"),
                        health_fallback_reason=health.get("fallback_reason"), rank_status=status,
                        rank_ranked_by=body.get("ranked_by"), rank_fallback_reason=body.get("fallback_reason"),
                        ranks_equal_ridge_only=ranks_of(body) == base_ranks)
        reason = "no encoder weights folder"
        ok = (not default.exists() and health.get("ranked_by") == "M1 ridge" and reason in str(health.get("fallback_reason"))
              and status == 200 and body.get("ranked_by") == "M1 ridge" and reason in str(body.get("fallback_reason"))
              and observed["ranks_equal_ridge_only"])
        return observed, ok, FALLBACK
    record.add("failure-encoder-weights-absent", "failure",
               "a server started without PAPERRANKER_RIDGE_ONLY on this machine, which has no encoder weights; "
               "/health then the base committee",
               "/health and /rank: ranked_by 'M1 ridge' and fallback_reason saying there is no encoder weights folder; "
               "ranks equal the ridge-only ranks", no_weights)

    fake = work / "fake-encoder"
    fake.mkdir(exist_ok=True)
    (fake / "model.safetensors").write_bytes(b"not a real safetensors file " * 1000)
    (fake / "config.json").write_text("{}", encoding="utf-8")

    def wrong_weights():
        srv = Server("wrong-weights", work, {"PAPERRANKER_ENCODER": str(fake)})
        started = srv.start()
        health = httpx.get(srv.url + "/health", timeout=10).json() if started else {}
        status, body, _ = rank(srv, uploads(committee_files(BASE))) if started else (None, {}, 0)
        srv.stop()
        code, cli_got, stdout, _ = cli_ranks(BASE, work, ("--encoder", str(fake)))
        observed = dict(torch_installed=importlib.util.find_spec("torch") is not None,
                        health_ranked_by=health.get("ranked_by"), health_fallback_reason=health.get("fallback_reason"),
                        rank_status=status, rank_fallback_reason=body.get("fallback_reason"),
                        ranks_equal_ridge_only=ranks_of(body) == base_ranks, cli_exit=code,
                        cli_first_line=stdout.splitlines()[0] if stdout else "", cli_ranks_equal_ridge_only=cli_got == base_ranks)
        ok = (health.get("ranked_by") == "M1 ridge" and bool(health.get("fallback_reason")) and status == 200
              and body.get("ranked_by") == "M1 ridge" and bool(body.get("fallback_reason"))
              and observed["ranks_equal_ridge_only"] and code == 0 and "encoder was not used because" in observed["cli_first_line"]
              and observed["cli_ranks_equal_ridge_only"])
        return observed, ok, FALLBACK
    record.add("failure-wrong-encoder-weights", "failure",
               "PAPERRANKER_ENCODER (server) and --encoder (CLI) pointing at a folder holding a dummy model.safetensors "
               "and an empty config.json",
               "the ridge ranks (ranked_by 'M1 ridge'), fallback_reason is given (which check fails first is recorded as "
               "observed), ranks equal the ridge-only ranks; the CLI's first line says why the encoder was not used",
               wrong_weights)

    def bad_model(kind):
        def run():
            path = work / f"model-{kind}.json"
            if kind == "corrupt":
                path.write_text('{"kind": "pooled_surface_ridge_within_committee", "label_mean": {', encoding="utf-8")
            srv = Server(f"model-{kind}", work, dict(RIDGE, PAPERRANKER_MODEL=str(path)))
            started = srv.start(wait=30)
            exit_code = srv.proc.poll()
            srv.stop()
            server_out = srv.output()
            code, stdout, stderr = cli([BASE, "--ridge", "--model", path])
            observed = dict(server_answered=started, server_exit_code=exit_code,
                            server_output_tail=server_out.strip().splitlines()[-3:],
                            server_output_names_the_file=str(path) in server_out,
                            server_traceback="Traceback" in server_out, cli_exit=code,
                            cli_stderr_tail=stderr.strip().splitlines()[-3:], cli_names_the_file=str(path) in stderr,
                            cli_traceback="Traceback" in stderr)
            ok = (not started and exit_code not in (None, 0) and observed["server_output_names_the_file"]
                  and not observed["server_traceback"] and code not in (0, None) and observed["cli_names_the_file"]
                  and not observed["cli_traceback"])
            return observed, ok, ("No chair is affected: the server refuses to start and the operator sees which "
                                  "model file to restore." if ok else
                                  "The operator sees a Python traceback instead of a plain message.")
        return run
    record.add("failure-ridge-model-missing", "failure",
               "PAPERRANKER_MODEL (server) and --model (CLI) pointing at a model file that does not exist",
               "the server does not start (exits non-zero, never answers) and the CLI exits non-zero; both print a "
               "plain message naming the file, with no Python traceback", bad_model("missing"))
    record.add("failure-ridge-model-corrupt", "failure",
               "PAPERRANKER_MODEL (server) and --model (CLI) pointing at a truncated JSON model file",
               "the server does not start and the CLI exits non-zero; both print a plain message naming the file, "
               "with no Python traceback", bad_model("corrupt"))

    slow = work / "slow"
    vocab = docs.vocabulary()
    for i, source in enumerate(committee_files(BASE)):
        paper = docs.read_paper(source)
        docs.write_docx(source, slow / source.name, body=docs.extend_body(paper["body"], 20_000, i, vocab))

    def in_flight(srv, result):
        """Start the slow committee in a thread; return once its upload folder exists on disk (or after 30 s)."""
        thread = threading.Thread(target=lambda: result.update(answer=quietly(rank, srv, uploads(committee_files(slow)))))
        thread.start()
        deadline = time.time() + 30
        while time.time() < deadline and not srv.leftovers():
            time.sleep(0.02)
        time.sleep(0.3)
        return thread, srv.leftovers()

    def restart():
        srv = Server("restart", work, RIDGE)
        srv.start()
        status_before, before, _ = rank(srv, uploads(committee_files(BASE)))
        # Kill the process while it is handling a request, as a crash or an out-of-memory kill would.
        result = {}
        thread, during = in_flight(srv, result)
        srv.proc.send_signal(signal.SIGKILL)
        srv.proc.wait()
        thread.join()
        left_after_kill = srv.leftovers()
        srv.log.close()
        started = srv.start()  # same port, same temporary directory
        status_after, after, _ = rank(srv, uploads(committee_files(BASE))) if started else (None, {}, 0)
        left_after_restart = srv.leftovers()
        srv.stop()
        observed = dict(status_before=status_before, upload_folder_present_when_killed=during,
                        killed_request_result=str(result.get("answer", ("",))[:2])[:200],
                        restarted_on_same_port=started, status_after=status_after,
                        identical_answer=stable(before) == stable(after), upload_folders_after_kill=left_after_kill,
                        upload_folders_after_restart_and_a_request=left_after_restart)
        ok = bool(during) and started and status_after == 200 and observed["identical_answer"] and not left_after_restart
        return observed, ok, ("Resend the committee that was being ranked when the server died; the restarted "
                              "server answers as before.")
    record.add("failure-server-killed-and-restarted", "failure",
               "SIGKILL to the server while it handles a slow request (the base committee with every paper grown to "
               "20,000 words, killed once its upload folder is on disk), then a restart on the same port and "
               "temporary directory, then the base committee",
               "the restarted server answers 200 with the same answer as before the kill; no uploaded file remains on "
               "disk after the restart (the privacy note says nothing is stored)", restart)

    def graceful():
        srv = Server("sigterm", work, RIDGE)
        srv.start()
        result = {}
        thread, during = in_flight(srv, result)
        srv.proc.send_signal(signal.SIGTERM)
        srv.proc.wait(30)
        thread.join()
        srv.log.close()
        status = result.get("answer", (None,))[0]
        answer = result.get("answer", (None, {}))[1]
        observed = dict(upload_folder_present_when_stopped=during, in_flight_status=status,
                        in_flight_ranked=len(ranks_of(answer)), server_exit_code=srv.proc.returncode,
                        upload_folders_left=srv.leftovers())
        ok = bool(during) and status == 200 and observed["in_flight_ranked"] == 10 and not observed["upload_folders_left"]
        return observed, ok, NOTHING
    record.add("failure-server-stopped-gracefully", "failure",
               "SIGTERM (a normal stop) to the server while it handles the slow request (sent once its upload folder "
               "is on disk)",
               "the request in flight is finished (200, 10 ranked) before the server stops; no upload folder left",
               graceful)

    # ----- the CLI on its own -----
    def cli_case(args, expect_code, out_texts=(), err_texts=()):
        def run():
            code, stdout, stderr = cli(args, RIDGE)
            observed = dict(exit_code=code, stdout_head=stdout.splitlines()[:1], stderr_tail=stderr.strip().splitlines()[-2:],
                            traceback="Traceback" in stderr)
            ok = (code == expect_code if expect_code == 0 else code != 0) and not observed["traceback"] \
                and all(t in stdout for t in out_texts) and all(t in stderr for t in err_texts)
            return observed, ok, None
        return run
    lone = work / "cli-one"
    docs.copy_committee(BASE, lone)
    for p in sorted(lone.glob("*.docx"))[1:]:
        p.unlink()
    case = record.add("cli-one-paper", "refusal", "grade.py on a folder holding one paper",
                      "exits non-zero with the 'whole committee' message and no traceback",
                      cli_case([lone], 1, err_texts=("whole committee",)))
    case["effect_on_user"] = "Send the whole committee; nothing was ranked."
    damaged = work / "cli-damaged"
    docs.copy_committee(BASE, damaged)
    (damaged / "damaged-paper.docx").write_bytes(DAMAGED_DOCX)
    case = record.add("cli-damaged-docx", "difficult", "grade.py on the base committee plus damaged-paper.docx",
                      "exit 0; '10 papers ranked' and a 'Not graded' section naming the damaged Word file",
                      cli_case([damaged], 0, out_texts=("10 papers ranked", "Not graded (no rank):",
                                                        "The Word file is damaged")))
    case["effect_on_user"] = RESUBMIT
    case = record.add("cli-missing-folder", "refusal", "grade.py on a folder that does not exist",
                      "exits non-zero with a message and no traceback",
                      cli_case([work / "no-such-folder"], 1))
    case["effect_on_user"] = "Check the folder path; nothing was ranked."


def environment():
    def run(args):
        try:
            return subprocess.run(args, cwd=ROOT, capture_output=True, text=True, timeout=20).stdout.strip()
        except (OSError, subprocess.TimeoutExpired):
            return None
    versions = {}
    for name in PACKAGES:
        try:
            versions[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            versions[name] = None
    changed = run(["git", "status", "--porcelain"]) or ""
    return dict(python=platform.python_version(), platform=platform.platform(), machine=platform.machine(),
                cpu=run(["sysctl", "-n", "machdep.cpu.brand_string"]) if sys.platform == "darwin" else platform.processor(),
                cpu_count=os.cpu_count(), packages=versions,
                torch_installed=importlib.util.find_spec("torch") is not None,
                git_head=run(["git", "rev-parse", "HEAD"]), working_tree_had_uncommitted_changes=bool(changed),
                uncommitted_paths=[line[3:] for line in changed.splitlines()])


NOT_SHOWN = (
    "**What this does not show.** Every paper here is synthetic (the invented sample in `sample/` and documents "
    "built from it), so the run shows how the software behaves on these inputs, not how well the model ranks real "
    "papers. It ran on one machine, once. Only the ridge (M1) path was exercised: the fine-tuned encoder's weights "
    "and PyTorch are not on this machine, so the encoder was never loaded, and the two encoder cases only show that "
    "the tool falls back to the ridge and says why. Latencies and memory are this machine's and depend on its load. "
    "The Docker image was not built or tested here.")


def observations(cases):
    """Plain-language notes read off the observed values (no number typed by hand)."""
    by_id = {c["id"]: c["observed"] for c in cases}
    notes = []
    o = by_id.get("repeated-same-committee-25-times", {})
    if "client_seconds_median" in o:
        notes.append(f"Latency through the real server for one 10-paper committee: median {o['client_seconds_median']} s, "
                     f"max {o['client_seconds_max']} s over 25 requests (the first, {o['client_seconds_first']} s, is "
                     "the slowest), measured by the client on the same machine.")
    o = by_id.get("repeated-memory-and-leftovers", {})
    if "after_all_kb" in o:
        notes.append(f"Server resident memory: {o['after_start_kb'] / 1024:.0f} MB after start, "
                     f"{o['after_first_request_kb'] / 1024:.0f} MB after the first request, {o['after_all_kb'] / 1024:.0f} MB "
                     f"after 61 requests ({o['growth_after_first_request_kb'] / 1024:.1f} MB growth after the first).")
    o = by_id.get("difficult-padded-paper", {})
    if o.get("padding_check_ordinary"):
        notes.append(f"The padding guard is not selective on the synthetic sample: on the unmodified base committee it "
                     f"reported \"{o['padding_check_ordinary']}\", and with one paper padded \"{o['padding_check']}\". "
                     f"The padded paper ({o['paper']}, {o['words_added']} filler words added) moved from rank "
                     f"{o['rank_before']} to {o['rank_after']} and was flagged; the flag does not undo the rank. The sample "
                     "is written from templates, so its sentences repeat across and within papers; this says nothing "
                     "about the guard's selectivity on real papers (docs/runs/2026-11-26-pooled-strategy/padding_guard.md).")
    o = by_id.get("difficult-same-paper-twice", {})
    if o.get("any_flag_mentions_a_copy") is False:
        notes.append("Two identical files under different names are ranked side by side with the same rank and nothing "
                     "says they are the same paper: the tool has no duplicate check, so the chair has to notice it.")
    o = by_id.get("difficult-zero-byte-file", {})
    if o.get("status") == 400:
        notes.append("One 0-byte file refuses the whole upload (400 naming the file), as documented; nothing is ranked "
                     "until the file is removed or replaced.")
    o = by_id.get("failure-wrong-encoder-weights", {})
    if o.get("health_fallback_reason"):
        notes.append(f"With a dummy encoder weight file, the first failing check reported on this machine is "
                     f"\"{o['health_fallback_reason']}\" (PyTorch is not installed here), so the hash check on the "
                     "weight file was not reached; with PyTorch installed the hash check would be the one to refuse it "
                     "(covered by test_encoder_rank, not by this run).")
    return notes


def write_markdown(path, result):
    cases = result["cases"]
    failed = [c for c in cases if not c["passed"]]
    lines = [
        "# End-to-end reliability check (2 December 2026)",
        "",
        f"Written by `scripts/reliability_check.py` on {result['date']}: the real server (`uvicorn api:app`, a "
        "subprocess on 127.0.0.1) and the `grade.py` CLI, on inputs built in a temporary folder from the committed "
        "synthetic sample. Each expected behaviour is fixed in the script before the run; the observed behaviour is "
        "what the server or CLI returned. Full detail per case, and the environment, are in `reliability.json`.",
        "",
        f"**Result: {len(cases) - len(failed)} of {len(cases)} cases passed.**"
        + (" Failed: " + ", ".join(f"`{c['id']}`" for c in failed) + "." if failed else ""),
        "",
        f"Machine: {result['environment']['cpu']}, {result['environment']['cpu_count']} CPUs, "
        f"{result['environment']['platform']}, Python {result['environment']['python']}; commit "
        f"`{(result['environment']['git_head'] or '')[:12]}` with uncommitted changes in the working tree "
        f"({'yes' if result['environment']['working_tree_had_uncommitted_changes'] else 'no'}). Run time "
        f"{result['seconds']:.0f} s.",
        "",
    ]
    if result.get("changes"):
        lines += ["## What the check found and what was changed", ""] + [f"- {c}" for c in result["changes"]] + [""]
    notes = observations(cases)
    if notes:
        lines += ["## Observations worth knowing", ""] + [f"- {n}" for n in notes] + [""]
    lines += ["## Cases", "", "| Case | Input | Expected | Observed | Pass | Effect on the user |", "|---|---|---|---|---|---|"]
    for c in cases:
        observed = json.dumps(c["observed"], ensure_ascii=False)
        if len(observed) > 400:
            observed = observed[:400] + " ... (see reliability.json)"
        cell = lambda s: str(s).replace("|", "\\|").replace("\n", " ")
        lines.append(f"| `{c['id']}` | {cell(c['sent'])} | {cell(c['expected'])} | {cell(observed)} | "
                     f"{'yes' if c['passed'] else '**no**'} | {cell(c['effect_on_user'])} |")
    lines += ["", NOT_SHOWN, ""]
    Path(path).write_text("\n".join(lines), encoding="utf-8")


# Defects this check found in its first runs on 2 December 2026, and what was changed in the code. The first
# run's record is kept as reliability_first_run_before_fixes.json; in it, the kill case passed only because
# the kill landed after the request had finished, so the case was changed to wait until the upload is on disk.
CHANGES = [
    "`difficult-pdf-without-text-layer` failed: a PDF with no text layer was ranked 11th of 11 as a 0-word paper, "
    "with review lines about sections and sources but nothing saying the file had no text. Changed: "
    "`grade.read_texts` now treats a file that opens but yields no words as unreadable, with the reason \"contains "
    "no readable text (probably a scan without a text layer)\"; a paper with no other file goes to not_graded with "
    "a request to resubmit, and a paper with a readable Word file is graded from it with a review line. "
    "Test: `test_grade.UnreadablePaperTests.test_pdf_without_a_text_layer_is_not_ranked_as_an_empty_paper`.",
    "`failure-ridge-model-missing` and `failure-ridge-model-corrupt` failed: a missing or truncated model file "
    "stopped the server and the CLI with a Python traceback, and for the truncated file the message did not name "
    "the file. Changed: `grade.load_inputs` stops with one plain line naming the file and how to restore it. Test: "
    "`test_grade.LoadInputsTests`.",
    "`failure-server-killed-and-restarted` failed: a server killed (SIGKILL) during a request left that request's "
    "uploaded papers in the temporary directory, after the restart too, against the API's privacy note. Changed: "
    "`api.py` names each upload folder after the server's process ID (`paperranker-api-<pid>-...`) and, when the "
    "service starts, deletes upload folders whose process no longer runs (POSIX only; folders of live processes "
    "and of unknown owners are kept). Test: `test_api.ApiTests.test_upload_folders_of_a_stopped_server_process_are_removed`.",
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default=str(ROOT / "docs" / "runs" / "2026-12-02-reliability"))
    args = parser.parse_args()
    start = time.perf_counter()
    record = Record()
    work = Path(tempfile.mkdtemp(prefix="paperranker-reliability-"))
    try:
        run_cases(work, record)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    result = dict(date=time.strftime("%Y-%m-%d"), command="python scripts/reliability_check.py",
                  synthetic_inputs=True, environment=environment(), seconds=round(time.perf_counter() - start, 1),
                  passed=sum(c["passed"] for c in record.cases), failed=[c["id"] for c in record.cases if not c["passed"]],
                  changes=CHANGES, cases=record.cases)
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    (output / "reliability.json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    write_markdown(output / "reliability.md", result)
    print(f"{result['passed']} of {len(record.cases)} cases passed in {result['seconds']} s; written to {output}")
    return 1 if result["failed"] else 0


if __name__ == "__main__":
    sys.exit(main())
