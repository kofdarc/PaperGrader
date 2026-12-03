"""Measured 2026 grading workload and cadence: headcounts and the spacing of logged grade events.

    python workload_cadence.py > workload_cadence.json

Reproduces the independent audit (cadence.py, cadence.json) from the repository root, with relative paths and
the project's own pooled_awards.usable_total. Reads the pooled table, the retained papers and the 2026 grade
export; prints one aggregate JSON object to stdout and writes nothing. No paper, delegate, chair or committee
names or IDs are printed.

Definitions, as in the audit:
- papers: 2026 delegates in the pooled table whose paper was retained (papers.jsonl);
- grade events: rows of the 2026 export for those delegates with a usable total;
- gaps: minutes between consecutive grade events by the same chair, in the same committee, on the same
  Asia/Beirut calendar day (timestamps without a zone are counted and left as written).
A gap is the spacing of logged timestamps, not reading time: it cannot separate reading from breaks, batch
entry or other work, and says nothing about time saved.
"""
import argparse
import csv
import datetime
import json
import statistics
from collections import Counter, defaultdict
from pathlib import Path
from zoneinfo import ZoneInfo

from pooled_awards import usable_total

TIMEZONE = "Asia/Beirut"
YEAR = "2026"


def retained_delegates(input_dir, year=YEAR):
    """Delegates of `year` in the pooled table whose paper is among the retained papers."""
    with open(Path(input_dir) / "papers.jsonl", encoding="utf8") as handle:
        eligible = {json.loads(line)["paper_id"] for line in handle if line.strip()}
    with open(Path(input_dir) / "table.csv", encoding="utf-8-sig", newline="") as handle:
        return {r["delegate_id"] for r in csv.DictReader(handle) if r["year"] == year and r["paper_id"] in eligible}


def grade_events(grades, delegates):
    """Export rows for those delegates with a usable total."""
    with open(grades, encoding="utf-8-sig", newline="") as handle:
        return [r for r in csv.DictReader(handle)
                if r["delegate_id"] in delegates and usable_total(r, r["committee"]) is not None]


def local_time(stamp, zone):
    """An ISO timestamp; zoned ones converted to `zone`, naive ones left as written."""
    moment = datetime.datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    return moment if moment.tzinfo is None else moment.astimezone(zone)


def gaps_in_minutes(events, zone):
    """Minutes between consecutive events of one chair, committee and local day; also the day count and naive count."""
    days, naive = defaultdict(list), 0
    for r in events:
        moment = local_time(r["timestamp"], zone)
        naive += moment.tzinfo is None
        days[r["grader_id"], r["committee"], moment.date()].append(moment)
    gaps = []
    for times in days.values():
        times = sorted(times)
        gaps.extend((b - a).total_seconds() / 60 for a, b in zip(times, times[1:]))
    return gaps, len(days), naive


def chairs_by_paper(events):
    """{delegate: set of chairs with a usable grade event}."""
    chairs = defaultdict(set)
    for r in events:
        chairs[r["delegate_id"]].add(r["grader_id"])
    return chairs


def deciles(values):
    """10th percentile, median and 90th percentile (inclusive method, as in the audit)."""
    cuts = statistics.quantiles(values, n=10, method="inclusive")
    return dict(p10=cuts[0], median=statistics.median(values), p90=cuts[-1])


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--input", default="artifacts/pooled")
    parser.add_argument("--grades", default="data/2026-db-export/grades_raw.csv")
    args = parser.parse_args()

    delegates = retained_delegates(args.input)
    events = grade_events(args.grades, delegates)
    gaps, days, naive = gaps_in_minutes(events, ZoneInfo(TIMEZONE))
    per_chair = Counter(r["grader_id"] for r in events)
    chairs_per_paper = Counter(len(s) for s in chairs_by_paper(events).values())
    report = dict(
        papers=len(delegates),
        entries=len(events),
        distinct_chairs=len(per_chair),
        distinct_paper_chair_pairs=len({(r["grader_id"], r["delegate_id"]) for r in events}),
        committee_days_by_grader=days,
        naive_timestamps=naive,
        gaps=len(gaps),
        minutes_between_logged_grade_events=deciles(gaps),
        papers_by_number_of_chairs=dict(sorted(chairs_per_paper.items()),
                                        none=len(delegates) - sum(chairs_per_paper.values())),
        grade_events_per_chair=dict(min=min(per_chair.values()), median=statistics.median(per_chair.values()),
                                    max=max(per_chair.values())),
        timezone=TIMEZONE,
        note="Spacing between consecutive recorded grade events for the same chair and committee on the same "
             "calendar date. This cannot identify active reading time, breaks, batch entry, or time saved.")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
