# Expected result for one synthetic committee

These files hold the expected output for one fresh task a reviewer can run without the private data:
rank the ten papers of the synthetic committee `sample/2026/nine-seas-assembly` and check the answer.

**The papers and scores are invented** (`scripts/make_sample.py`, seed 490; see
[`sample/README.md`](../../sample/README.md)). Any agreement between the tool, the baseline and the
invented scores below is a property of how the generator was written, not evidence about how well the
model ranks real papers. The study's evidence is in `docs/runs/` and is checked by
`python scripts/verify_results.py`.

## Files

| File | What it is | Written by |
|---|---|---|
| `nine-seas-assembly_ridge.csv` | The exact CSV of `python grade.py sample/2026/nine-seas-assembly --ridge --format-run no-such-file --emblem-bank no-such-file --output <file>` (line endings normalised to LF) | `python scripts/check_sample.py --write`, 2 December 2026 |
| `nine-seas-assembly_tool_baseline_reference.csv` | For the same ten papers: the tool's rank, the rank by body word count (the study's baseline B0, computed with the study's own extraction and `pooled_eval.surface_features`), the body word count, the rank of the invented score in `sample/scores.csv`, the invented score, and whether the tool raised a "Possible padding" flag | the same command |

The ridge (M1) is forced and the optional private inputs (format penalties, emblem bank) are pointed at
files that do not exist, so a machine with or without the encoder weights or those inputs gives the
same answer. `--write` was run twice; both runs gave identical files.

## Check it

```bash
python scripts/check_sample.py
```

It runs the committee through `grade.py` (as a child process) and through the API (`POST /rank` on
`api.create_app(force_ridge=True)` with FastAPI's test client), compares the command-line CSV with
`nine-seas-assembly_ridge.csv` column by column, compares the API answer on the fields it shares with the
CSV (rank, likely rank range, criterion ranks, award reading list, failed and unchecked format checks,
review notes, flags, files, words, ranked_by), recomputes the baseline and reference table, prints the
table and `MATCH`, or lists every difference and exits with status 1.

The API's `deviation` (a float in rubric points) is not in the CSV and is not compared.

## What a reviewer sees

| Paper | Tool rank | B0 rank | Invented-score rank | Padding flag |
|---|---|---|---|---|
| republic-of-northland | 1 | 1 | 1 | no |
| federation-of-tavaro | 2 | 2 | 3 | no |
| free-state-of-ombrecht | 3 | 3 | 2 | yes |
| grand-duchy-of-ashfeld | 4 | 4 | 4 | yes |
| kingdom-of-marisolde | 5 | 5 | 5 | yes |
| commonwealth-of-quenmark | 6 | 6 | 6 | yes |
| united-provinces-of-elbrenia | 7 | 7 | 7 | yes |
| united-provinces-of-valdessa | 8 | 8 | 10 | yes |
| federation-of-sundmere | 9 | 10 | 8 | yes |
| kingdom-of-brelloria | 10 | 9 | 9 | yes |

Eight of the ten papers get a "Possible padding" flag ("sentences repeat almost word for word"; one also
"many sentences are generic"). The generator builds papers from a small set of template sentences and
some papers reuse a few plain sentences, so the padding guard's repeated-sentence rule fires; on the
sample the flag reflects the generator, not padding by a delegate. The two longest papers are the ones
not flagged.
