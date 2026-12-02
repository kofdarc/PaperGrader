# Stress test of the 10-second limit (2 December 2026)

Written by `scripts/stress_timing.py` on 2026-12-02. The constraint stated in the project proposal is under 10 seconds per paper on a CPU at the 95th percentile; its approval at project review is not recorded in the repository. The ordinary condition is already on record: on real papers (another machine, `docs/runs/2026-11-26-pooled-strategy/timing.json`), a median of 0.15 s, 0.32 s at the 95th percentile and 3.5 s at most over 819 papers of at most 949 body words. This run looks for the operating limit of the ridge path by varying one thing at a time.

**Synthetic documents.** The papers are committed sample papers whose body is grown with distinct random sentences from the sample's vocabulary. Timing depends on a document's size and file type, not on the quality of its writing, so these documents stand in for real papers for timing only; they say nothing about ranking quality. Distinct sentences are the slow case for the padding guard's pairwise sentence comparison.

**Machine.** Apple M4, 10 CPUs, 16.0 GB, macOS-27.0.1-arm64-arm-64bit, Python 3.12.15, numpy 2.5.5; ridge-only environment (no PyTorch). Commit `46f07fa0ae1b`, with uncommitted changes in the working tree. Total run time 554 s.

## Results

Seconds per paper are the deployed path (read + split + format checks + shared ridge score + shared padding guard). "Committee wait" is one end-to-end `grade.assess` call on the whole committee.

| Condition | Varied | File | Papers | Body words (median / max) | Median s/paper | p95 s/paper | Max s/paper | Committee wait (s) | Peak memory (MB) | Under 10 s at p95 |
|---|---|---|---|---|---|---|---|---|---|---|
| `length-docx-500` | length | docx | 10 | 502 / 510 | 0.016 | 0.017 | 0.017 | 0.04 | 157 | yes |
| `length-docx-1000` | length | docx | 10 | 1006 / 1015 | 0.019 | 0.021 | 0.021 | 0.07 | 158 | yes |
| `length-docx-2000` | length | docx | 10 | 2004 / 2019 | 0.025 | 0.028 | 0.029 | 0.13 | 159 | yes |
| `length-docx-5000` | length | docx | 10 | 5005 / 5016 | 0.046 | 0.055 | 0.055 | 0.36 | 162 | yes |
| `length-docx-10000` | length | docx | 10 | 10004 / 10010 | 0.097 | 0.114 | 0.114 | 0.91 | 168 | yes |
| `length-docx-20000` | length | docx | 10 | 20004 / 20020 | 0.251 | 0.283 | 0.284 | 2.47 | 181 | yes |
| `length-docx-50000` | length | docx | 10 | 50006 / 50016 | 1.170 | 1.244 | 1.245 | 11.64 | 220 | yes |
| `length-docx-100000` | length | docx | 10 | 100010 / 100020 | 4.143 | 4.298 | 4.299 | 40.55 | 281 | yes |
| `length-pdf-500` | length | pdf | 10 | 503 / 510 | 0.042 | 0.043 | 0.043 | 0.24 | 161 | yes |
| `length-pdf-1000` | length | pdf | 10 | 1006 / 1015 | 0.049 | 0.050 | 0.051 | 0.37 | 162 | yes |
| `length-pdf-2000` | length | pdf | 10 | 2006 / 2021 | 0.071 | 0.072 | 0.072 | 0.58 | 163 | yes |
| `length-pdf-5000` | length | pdf | 10 | 5008 / 5019 | 0.150 | 0.159 | 0.159 | 1.40 | 166 | yes |
| `length-pdf-10000` | length | pdf | 10 | 10011 / 10016 | 0.310 | 0.345 | 0.345 | 3.07 | 174 | yes |
| `length-pdf-20000` | length | pdf | 10 | 20022 / 20034 | 0.758 | 0.891 | 0.892 | 7.80 | 188 | yes |
| `length-pdf-50000` | length | pdf | 10 | 50051 / 50059 | 3.030 | 3.879 | 3.921 | 32.21 | 231 | yes |
| `length-pdf-100000` | length | pdf | 10 | 100096 / 100121 | 9.867 | 13.035 | 13.064 | 107.05 | 276 | **no** |
| `committee-docx-10` | committee size | docx | 10 | 553 / 884 | 0.022 | 0.022 | 0.022 | 0.04 | 157 | yes |
| `committee-docx-50` | committee size | docx | 50 | 657 / 954 | 0.007 | 0.009 | 0.009 | 0.22 | 161 | yes |
| `committee-docx-100` | committee size | docx | 100 | 657 / 958 | 0.006 | 0.007 | 0.007 | 0.45 | 166 | yes |
| `committee-docx-200` | committee size | docx | 200 | 662 / 958 | 0.005 | 0.006 | 0.007 | 0.89 | 175 | yes |
| `committee-docx-400` | committee size | docx | 400 | 652 / 961 | 0.004 | 0.006 | 0.014 | 1.80 | 194 | yes |
| `length-docx-50000-1-thread` | threads | docx | 10 | 50006 / 50016 | 1.153 | 1.230 | 1.230 | 11.53 | 218 | yes |
| `length-pdf-50000-1-thread` | threads | pdf | 10 | 50051 / 50059 | 3.008 | 3.817 | 3.819 | 32.18 | 231 | yes |
| `committee-docx-10-1-thread` | threads | docx | 10 | 553 / 884 | 0.022 | 0.022 | 0.022 | 0.04 | 157 | yes |
| `committee-docx-400-1-thread` | threads | docx | 400 | 652 / 961 | 0.004 | 0.006 | 0.014 | 1.78 | 194 | yes |

## Where the limit is

- Paper length, Word: never crossed in the tested range. Largest condition `length-docx-100000` (100020 body words at most, 10 papers): p95 4.30 s per paper, 2.3 times under the limit (5.70 s margin). Slowest p95 on this axis: `length-docx-100000`, 4.30 s. Committee wait for `length-docx-100000`: 40.5 s.
- Paper length, PDF: the limit is crossed at `length-pdf-100000` (p95 13.04 s per paper); the largest condition under it is `length-pdf-50000` (p95 3.88 s).
- Committee size (ordinary Word papers): never crossed in the tested range. Largest condition `committee-docx-400` (961 body words at most, 400 papers): p95 0.01 s per paper, 1639.3 times under the limit (9.99 s margin). Slowest p95 on this axis: `committee-docx-10`, 0.02 s. Committee wait for `committee-docx-400`: 1.8 s.
- Where the time goes at `length-docx-100000` (p95 per paper): read 0.04 s, split 0.38 s, format 0.02 s, score 0.08 s, guard 3.79 s. The largest stage is guard (the padding guard compares every pair of body sentences, so its cost grows with the square of the paper's length).
- Where the time goes at `length-pdf-100000` (p95 per paper): read 0.55 s, split 3.49 s, format 1.07 s, score 0.08 s, guard 7.85 s. The largest stage is guard (the padding guard compares every pair of body sentences, so its cost grows with the square of the paper's length).
- One thread, `length-docx-50000-1-thread`: p95 1.230 s per paper against 1.244 s with the default threads; committee wait 11.53 s against 11.64 s.
- One thread, `length-pdf-50000-1-thread`: p95 3.817 s per paper against 3.879 s with the default threads; committee wait 32.18 s against 32.21 s.
- One thread, `committee-docx-10-1-thread`: p95 0.022 s per paper against 0.022 s with the default threads; committee wait 0.04 s against 0.04 s.
- One thread, `committee-docx-400-1-thread`: p95 0.006 s per paper against 0.006 s with the default threads; committee wait 1.78 s against 1.80 s.

## The encoder (cited, not measured here)

The fine-tuned encoder (M4) could not be stress-tested on this machine: its weights and PyTorch are not here. Its recorded cost on real papers (`docs/runs/2026-11-27-finetuned-encoder/timing_with_encoder.json`, another machine, Intel64 Family 6 Model 151 Stepping 5, GenuineIntel) is 0.31 s median, 0.4678 s at the 95th percentile and 0.9809 s at most per paper for the encoder stage alone, and 0.7531 s at the 95th percentile (3.9264 s at most) for the whole path with the encoder, over 819 papers of at most 949 body words, plus 5.888 s to load the model once per run or server. How its cost grows with paper length or committee size was not measured.

## What this does not show

Synthetic documents on one machine, measured once per condition; another machine, or a busy one, will be slower or faster. Only the ridge path was timed. The HTTP layer is not included (the reliability check in this folder records request latencies through the real server). Word and PDF files were timed separately, not as pairs, and every PDF here has a clean text layer from PyMuPDF; real PDFs from other programs can be slower to read. The API refuses files over 20 MB and requests of more than 400 files, which bounds the largest input it will accept.
