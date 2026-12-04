"""Serve grade_app.py's page (grade_ui/) on Render, for a hosted demo at papers.mun.org.lb.

grade_app.py is built for one computer: it answers only to 127.0.0.1 and its page says so. This wrapper keeps
its batches, grading and token as they are, accepts the public host names instead (PAPERRANKER_HOSTS, behind
Render's HTTPS proxy), and rewords the page's few "this computer" lines. Uploaded files are still deleted as
soon as the batch is graded or discarded. The port opens at once with a "starting" page; the grading page
replaces it when render_start.fetch() has downloaded the encoder (or given up, and the ridge ranks).

Environment:  PORT (set by Render), PAPERRANKER_HOSTS (comma-separated; default papers.mun.org.lb and
              paperranker.onrender.com), PAPERRANKER_ENCODER (set by render_start.py)
"""

import os
import secrets
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

import encoder_rank
import grade_app
import render_start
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


class Starting(BaseHTTPRequestHandler):
    """Every request while the encoder downloads: a short page that asks for a reload."""

    def log_message(self, *args):
        pass

    def do_GET(self):
        body = ("<!doctype html><meta charset=utf-8><meta http-equiv=refresh content=15><title>PaperRanker</title>"
                "<p style='font-family:system-ui;margin:3em'>PaperRanker is starting: the model is downloading. "
                "This page reloads by itself in 15 seconds.</p>").encode("utf-8")
        self.send_response(503)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Retry-After", "15")
        self.end_headers()
        self.wfile.write(body)

    do_POST = do_GET


def grading_handler(root, port):
    render_start.fetch()
    os.environ["PAPERRANKER_ENCODER"] = str(render_start.FOLDER)
    inputs = load_inputs(DEFAULT_MODEL, "artifacts/format/run.json", "")
    ranker = encoder_rank.choose()
    pages = {path: (page(file), mime) for path, (file, mime) in STATIC.items()}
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
    return Handler


def main():
    port = int(os.environ.get("PORT", "10000"))
    with tempfile.TemporaryDirectory(prefix="paperranker-") as root:
        server = ThreadingHTTPServer(("0.0.0.0", port), Starting)
        print(f"render_ui: port {port} open; downloading the encoder", flush=True)

        def ready():
            server.RequestHandlerClass = grading_handler(root, port)

        threading.Thread(target=ready, daemon=True).start()
        server.serve_forever()


if __name__ == "__main__":
    main()
