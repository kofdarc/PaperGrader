"""Serve grade_app.py's page (grade_ui/) on Render, for a hosted demo at papers.mun.org.lb.

grade_app.py is built for one computer: it answers only to 127.0.0.1 and its page says so. This wrapper keeps
its batches, grading and token as they are, accepts the public host names instead (PAPERRANKER_HOSTS, behind
Render's HTTPS proxy), and rewords the page's few "this computer" lines. Uploaded files are still deleted as
soon as the batch is graded or discarded.

Environment:  PORT (set by Render), PAPERRANKER_HOSTS (comma-separated; default papers.mun.org.lb and
              paperranker.onrender.com), PAPERRANKER_ENCODER (set by render_start.py)
"""

import os
import secrets
import tempfile
from http.server import ThreadingHTTPServer
from urllib.parse import urlparse

import encoder_rank
import grade_app
from grade import DEFAULT_MODEL, load_inputs

HOSTS = {h.strip() for h in os.environ.get("PAPERRANKER_HOSTS", "papers.mun.org.lb,paperranker.onrender.com")
         .split(",") if h.strip()}
WORDING = [
    ("Runs on this computer only", "Hosted demo: papers are deleted right after ranking"),
    ("to the local grader", "to the grader"),
    ("Could not reach the local grader", "Could not reach the grader"),
    ("not available on this computer", "not available on this server"),
    ("See the server window", "Try again"),
]
STATIC = {"/": ("index.html", "text/html; charset=utf-8"),
          "/app.js": ("app.js", "text/javascript; charset=utf-8"),
          "/style.css": ("style.css", "text/css; charset=utf-8")}


def page(file):
    text = (grade_app.ROOT / "grade_ui" / file).read_text(encoding="utf-8")
    for old, new in WORDING:
        text = text.replace(old, new)
    return text.encode("utf-8")


def main():
    port = int(os.environ.get("PORT", "10000"))
    inputs = load_inputs(DEFAULT_MODEL, "artifacts/format/run.json", "")
    ranker = encoder_rank.choose()
    pages = {path: (page(file), mime) for path, (file, mime) in STATIC.items()}
    with tempfile.TemporaryDirectory(prefix="paperranker-") as root:
        base = grade_app.make_handler(grade_app.Batches(root), inputs, port, secrets.token_urlsafe(32), None,
                                      "artifacts/models", ranker=ranker)

        class Handler(base):
            def same_origin(self):
                origin = self.headers.get("Origin")
                return self.headers.get("Host") in HOSTS and (not origin or origin in {f"https://{h}" for h in HOSTS})

            def do_GET(self):
                path = urlparse(self.path).path
                if path == "/healthz":
                    return self.reply(200, {"status": "ok", "ranked_by": ranker.name})
                if path in pages and self.same_origin():
                    return self.reply(200, *pages[path])
                return super().do_GET()

        print(f"render_ui: serving {', '.join(sorted(HOSTS))} on port {port}; ranking model: {ranker.name}"
              + (f" (not the encoder: {ranker.reason})" if ranker.reason else ""), flush=True)
        ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()


if __name__ == "__main__":
    main()
