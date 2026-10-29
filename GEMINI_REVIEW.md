# Splitting the remaining papers with Gemini

The runner is `gemini_review.py`. It uses only Python's built-in libraries. For
each selected paper it sends the numbered, redacted paragraphs of the extracted
Word text to Google's Gemini API and asks where each section starts: header
(discarded), introduction, national, international, resolutions, then sources.
It does not send the PDF, human scores, grader IDs, storage paths, the private
identity key, or your notes.

Gemini returns only paragraph numbers, plus a list of paragraphs to discard,
such as page headers repeated before the bibliography. The section text is then
cut locally from the original paragraphs, so Gemini cannot rewrite, shorten or
"correct" the author's wording. Section labels such as "Introduction" or
"Works Cited" are dropped, as the local splitter does.

It skips completed human reviews, partial human reviews with notes or checks,
and papers with your saved manual corrections. Gemini's results are saved
separately; this command never changes the paper text or human approval boxes.

From the project folder, in the PowerShell window containing your key:

```powershell
.\.venv\Scripts\python.exe gemini_review.py --dry-run
.\.venv\Scripts\python.exe gemini_review.py --limit 3
```

The first command makes no requests. The second reviews a three-paper pilot.
Once that succeeds, continue with:

```powershell
.\.venv\Scripts\python.exe gemini_review.py --all --retry-paused
```

The runner resumes already saved results rather than paying for the same current
review twice. Changed text, sections, model, or split instructions
cause a new review. Human work saved during a request takes priority; that AI
response is discarded. Authentication and quota failures stop the run. Temporary
server failures receive limited retries with waits between requests. Failed papers
are recorded in `failures.jsonl` and remain pending; three consecutive failures
pause the pass so it does not keep hammering an unavailable service. With
`--retry-paused`, it waits 60 seconds and resumes unfinished requests. Quota or
authentication blocks are not retried automatically. Stop with Ctrl+C; saved results remain.

If a key set in another terminal is not visible, you can save it to the ignored
project `.env` file without displaying it. Run this only after confirming that
`$env:GEMINI_API_KEY` is available in that PowerShell window:

```powershell
if (-not $env:GEMINI_API_KEY) { throw 'Set GEMINI_API_KEY in this window first.' }
[IO.File]::WriteAllText((Join-Path (Get-Location) '.env'), 'GEMINI_API_KEY=' + $env:GEMINI_API_KEY + [Environment]::NewLine)
```

That command creates or replaces the project `.env`; use it only if that file
is not holding other settings you need. The runner also accepts `--env-file`
followed by the path to an existing key file. Never paste the real key into chat,
commit it, or put it directly in a command that will be saved in shell history.

The default model is `gemini-3.1-flash-lite`, which completed a live document request
with this account. The newer Flash models returned service-overload errors, and
Gemini 2.5 Flash was unavailable to new users.
Use `--model MODEL_NAME` if your account needs another model. Requests consume
your Gemini API quota and may be billed according to your account settings.

Each result is compared with the paper's current sections:

- `pass`: Gemini's split gives the same five sections.
- `changes_needed`: Gemini is confident and its split differs. The panel lists
  which sections differ and offers the re-cut text.
- `uncertain`: Gemini had to guess how to group extra paragraphs, or the paper
  cannot be mapped by paragraph at all (fewer than four body paragraphs, or two
  sections inside one paragraph). Unmappable papers have no text to apply.

The split is structural. It does not check privacy beyond discarding header
paragraphs, does not compare the text with the PDF, and does not judge the
paper. Repeated headers inside the bibliography alone do not count as a
difference, because sources are excluded from model input.

Results live in ignored `artifacts/dataset/gemini_reviews/`. Each paper has its
own JSON file. `reviews.csv` gives an overview and `summary.json` gives counts.
The local reviewer shows a separate **Gemini AI** panel for current results,
with filters for AI passes, suggested changes, and uncertain reviews;
restart `review_app.py` after updating its code, then refresh the browser. Editing
the paper hides the old AI result when its text or section fingerprint changes.
AI passes are labeled as AI reviews and do not become human approvals or enter
the human-approved training subset automatically.

To use a suggestion, open its Gemini panel and click **Apply Gemini text**.
This fills all five draft sections without copying and pasting. It clears the
approval boxes, keeps your notes, and does not change the saved paper until you
click **Save** or **Save & next pending**. **Undo application** restores the text
and checks from before applying, including an earlier unfinished manual draft.
The draft and undo information survive a browser reload. The button is shown
only when a re-cut set of sections is available.

Implementation references: [Generate Content API](https://ai.google.dev/api/generate-content),
[structured responses](https://ai.google.dev/gemini-api/docs/structured-output),
and [model list](https://ai.google.dev/gemini-api/docs/models).

Results from the earlier PDF-based review mode (`paper-review-v2`) are no longer
shown; a new split replaces each one and the old file moves to `history/`.

Redirect the output to a log file to keep a record of the run. `run_state.json`
says whether the runner is working, cooling down, finished, partial,
interrupted, blocked, or failed (for example, a local file error). A response
that times out is retried and then left pending, like other temporary failures.
