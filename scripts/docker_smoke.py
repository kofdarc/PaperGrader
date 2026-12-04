"""Smoke test of the Docker image: rank the synthetic committee through the container's API and compare the
answer with the committed expected result (docs/expected/nine-seas-assembly_ridge.csv).

    python scripts/docker_smoke.py --build                     # build, start, check, stop (needs Docker)
    python scripts/docker_smoke.py --url http://127.0.0.1:8000  # check a container that is already running
    python scripts/docker_smoke.py --build --encoder /path/to/unzipped/artifacts   # the M4 image

Standard library only, so it runs without the project's requirements. The default image is ridge-only, so
its answer must equal the command-line run with --ridge, column for column. With --encoder the image is
built with WITH_ENCODER=1 and the weights folder is mounted read-only: then both /health and /rank must
say M4 ranked, and every column the ridge still gives (criterion ranks, words, format checks, flags) must
equal the expected file; the overall order is M4's own and is printed. Exit status 1 on any difference.
"""
import argparse
import csv
import hashlib
import json
import subprocess
import sys
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COMMITTEE = ROOT / "sample" / "2026" / "nine-seas-assembly"
EXPECTED_CSV = ROOT / "docs" / "expected" / "nine-seas-assembly_ridge.csv"
IMAGE, CONTAINER = "paperranker-api", "paperranker-smoke"
# grade.LABELS, written out so this script needs no third-party package: CSV column -> API criterion name.
CRITERIA = {"crit1_intro_rank": "Introduction", "crit2_national_rank": "National actions",
            "crit3_international_rank": "International actions", "crit4_resolutions_rank": "Resolutions"}


def wait_for_health(url, seconds):
    deadline = time.time() + seconds
    while True:
        try:
            with urllib.request.urlopen(f"{url}/health", timeout=5) as response:
                return json.load(response)
        except (urllib.error.URLError, ConnectionError, OSError):
            if time.time() > deadline:
                raise SystemExit(f"{url}/health did not answer within {seconds} s")
            time.sleep(2)


def post_committee(url):
    """POST every .docx of the committee in the form field 'files' (multipart, built by hand)."""
    boundary = uuid.uuid4().hex
    body = b""
    for path in sorted(COMMITTEE.glob("*.docx")):
        body += (f"--{boundary}\r\nContent-Disposition: form-data; name=\"files\"; filename=\"{path.name}\"\r\n"
                 "Content-Type: application/octet-stream\r\n\r\n").encode() + path.read_bytes() + b"\r\n"
    body += f"--{boundary}--\r\n".encode()
    request = urllib.request.Request(f"{url}/rank", data=body, method="POST",
                                     headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    with urllib.request.urlopen(request, timeout=120) as response:
        return json.load(response)


ENCODER = "M4 fine-tuned encoder"
# Columns the encoder changes: the overall order and what follows from it. The criterion ranks, words,
# format checks and flags come from the ridge and the text in both images.
ORDER_COLUMNS = ("rank", "likely_best", "likely_worst", "award_reading_list")


def compare(answer, health, encoder=False):
    with open(EXPECTED_CSV, encoding="utf-8", newline="") as handle:
        expected = list(csv.DictReader(handle))
    found = []
    got = answer["ranked"]
    if sorted(p["paper"] for p in got) != sorted(r["paper"] for r in expected):
        found.append(f"papers: expected {sorted(r['paper'] for r in expected)}, got {sorted(p['paper'] for p in got)}")
    elif not encoder and [p["paper"] for p in got] != [r["paper"] for r in expected]:
        found.append(f"order: expected {[r['paper'] for r in expected]}, got {[p['paper'] for p in got]}")
    by_name = {p["paper"]: p for p in got}
    for want in expected:
        paper = by_name.get(want["paper"])
        if paper is None:
            continue
        actual = {"rank": str(paper["rank"]), "likely_best": str(paper["likely_rank_range"][0]),
                  "likely_worst": str(paper["likely_rank_range"][1]), "words": str(paper["words"]),
                  "award_reading_list": str(paper["award_reading_list"]), "flags": ";".join(paper["flags"]),
                  "failed_checks": ";".join(c["id"] for c in paper["failed_checks"]),
                  **{column: str(paper["criterion_ranks"][name]) for column, name in CRITERIA.items()}}
        found += [f"{want['paper']} {k}: expected {want[k]!r}, got {v!r}" for k, v in actual.items()
                  if want[k] != v and not (encoder and k in ORDER_COLUMNS)]
    if answer["not_graded"]:
        found.append(f"not_graded should be empty: {answer['not_graded']}")
    model = ENCODER if encoder else "M1 ridge"
    for name, value in (("ranked_by", answer["ranked_by"]), ("health ranked_by", health["ranked_by"])):
        if value != model:
            found.append(f"{name}: expected {model!r}, got {value!r} "
                         f"(fallback_reason: {answer.get('fallback_reason') or health.get('fallback_reason')})")
    local = hashlib.sha256((ROOT / "models" / "pooled_surface.json").read_bytes()).hexdigest()
    if health["model_sha256"] != local:
        found.append(f"/health model_sha256 {health['model_sha256']} differs from this checkout's file {local}")
    return found


def docker(*args, check=True):
    print("+ docker " + " ".join(args), flush=True)
    return subprocess.run(["docker", *args], cwd=ROOT, check=check)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--url", default="http://127.0.0.1:8000")
    parser.add_argument("--build", action="store_true", help="docker build and run the image first, remove it after")
    parser.add_argument("--wait", type=int, default=120, help="Seconds to wait for /health")
    parser.add_argument("--encoder", metavar="ARTIFACTS",
                        help="The unzipped weights archive's artifacts/ folder: build with WITH_ENCODER=1, mount it "
                             "read-only and require M4 to rank")
    args = parser.parse_args()
    image = f"{IMAGE}:encoder" if args.encoder else IMAGE
    try:
        if args.build:
            build = ["build", "-t", image] + (["--build-arg", "WITH_ENCODER=1"] if args.encoder else []) + ["."]
            docker(*build)
            docker("rm", "-f", CONTAINER, check=False)
            mount = ["-v", f"{Path(args.encoder).resolve()}:/app/artifacts:ro"] if args.encoder else []
            docker("run", "-d", "--name", CONTAINER, "-p", "127.0.0.1:8000:8000", *mount, image)
        health = wait_for_health(args.url, args.wait)
        print(f"/health: ranked_by={health['ranked_by']!r}, fallback_reason={health.get('fallback_reason')!r}")
        started = time.time()
        answer = post_committee(args.url)
        print(f"/rank answered in {time.time() - started:.1f} s (the encoder loads on the first request)")
        found = compare(answer, health, encoder=bool(args.encoder))
    finally:
        if args.build:
            docker("logs", CONTAINER, check=False)
            docker("rm", "-f", CONTAINER, check=False)
    for paper in answer["ranked"]:
        print(f"{paper['rank']:>3}  {paper['paper']}")
    if found:
        print("DIFFERENCES:\n" + "\n".join(f"  {line}" for line in found))
        return 1
    if args.encoder:
        print(f"MATCH: M4 ranked, and every ridge column equals {EXPECTED_CSV.relative_to(ROOT).as_posix()}")
    else:
        print(f"MATCH: the server's ranking equals {EXPECTED_CSV.relative_to(ROOT).as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
