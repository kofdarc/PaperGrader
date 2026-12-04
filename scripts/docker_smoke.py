"""Smoke test of the Docker image: rank the synthetic committee through the container's API and compare the
answer with the committed expected result (docs/expected/nine-seas-assembly_ridge.csv).

    python scripts/docker_smoke.py --build                     # build, start, check, stop (needs Docker)
    python scripts/docker_smoke.py --url http://127.0.0.1:8000  # check a container that is already running

Standard library only, so it runs without the project's requirements. The image is ridge-only, so the
answer must equal the command-line run with --ridge. Exit status 1 on any difference.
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


def compare(answer, health):
    with open(EXPECTED_CSV, encoding="utf-8", newline="") as handle:
        expected = list(csv.DictReader(handle))
    found = []
    got = answer["ranked"]
    if [p["paper"] for p in got] != [r["paper"] for r in expected]:
        found.append(f"order: expected {[r['paper'] for r in expected]}, got {[p['paper'] for p in got]}")
    for want, paper in zip(expected, got):
        actual = {"rank": str(paper["rank"]), "likely_best": str(paper["likely_rank_range"][0]),
                  "likely_worst": str(paper["likely_rank_range"][1]), "words": str(paper["words"]),
                  "award_reading_list": str(paper["award_reading_list"]), "flags": ";".join(paper["flags"]),
                  "failed_checks": ";".join(c["id"] for c in paper["failed_checks"]),
                  **{column: str(paper["criterion_ranks"][name]) for column, name in CRITERIA.items()}}
        found += [f"{want['paper']} {k}: expected {want[k]!r}, got {v!r}" for k, v in actual.items() if want[k] != v]
    if answer["not_graded"]:
        found.append(f"not_graded should be empty: {answer['not_graded']}")
    for name, value in (("ranked_by", answer["ranked_by"]), ("health ranked_by", health["ranked_by"])):
        if value != "M1 ridge":
            found.append(f"{name}: expected 'M1 ridge', got {value!r}")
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
    args = parser.parse_args()
    try:
        if args.build:
            docker("build", "-t", IMAGE, ".")
            docker("rm", "-f", CONTAINER, check=False)
            docker("run", "-d", "--name", CONTAINER, "-p", "127.0.0.1:8000:8000", IMAGE)
        health = wait_for_health(args.url, args.wait)
        print(f"/health: ranked_by={health['ranked_by']!r}, fallback_reason={health.get('fallback_reason')!r}")
        answer = post_committee(args.url)
        found = compare(answer, health)
    finally:
        if args.build:
            docker("logs", CONTAINER, check=False)
            docker("rm", "-f", CONTAINER, check=False)
    for paper in answer["ranked"]:
        print(f"{paper['rank']:>3}  {paper['paper']}")
    if found:
        print("DIFFERENCES:\n" + "\n".join(f"  {line}" for line in found))
        return 1
    print(f"MATCH: the server's ranking equals {EXPECTED_CSV.relative_to(ROOT).as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
