import io
import json
import socket
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest import mock

import grade_app
from grade_app import Batches, make_handler

MODEL = dict(label_mean={"total": 70.0}, label_sd={"total": 11.0})


class BatchTests(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.TemporaryDirectory()
        self.batches = Batches(self.root.name)

    def tearDown(self):
        self.root.cleanup()

    def test_files_are_kept_by_name_and_removed_on_discard(self):
        batch = self.batches.create()
        self.batches.add(batch, "C:\\fakepath\\Spain.pdf", io.BytesIO(b"pdf"), 3)
        self.batches.add(batch, "grades.csv", io.BytesIO(b"a,b"), 3)
        folder = self.batches.folder(batch)
        self.assertEqual(sorted(p.name for p in (folder / "papers").iterdir()), ["Spain.pdf"])
        self.assertTrue((folder / "grades.csv").is_file())
        self.batches.discard(batch)
        self.assertFalse(folder.exists())
        with self.assertRaises(KeyError):
            self.batches.folder(batch)

    def test_rejects_other_types_duplicates_and_short_uploads(self):
        batch = self.batches.create()
        for name, body, size in [("notes.txt", b"x", 1), ("../../escape.pdf", b"x", 1)]:
            if name.endswith(".txt"):
                with self.assertRaises(ValueError):
                    self.batches.add(batch, name, io.BytesIO(body), size)
            else:
                self.batches.add(batch, name, io.BytesIO(body), size)
        self.assertTrue((self.batches.folder(batch) / "papers" / "escape.pdf").is_file())
        with self.assertRaises(ValueError):
            self.batches.add(batch, "escape.pdf", io.BytesIO(b"x"), 1)
        with self.assertRaises(ValueError):
            self.batches.add(batch, "short.pdf", io.BytesIO(b"x"), 5)
        self.assertFalse((self.batches.folder(batch) / "papers" / "short.pdf").exists())
        self.batches.add(batch, "short.pdf", io.BytesIO(b"xxxxx"), 5)
        with self.assertRaisesRegex(ValueError, "resave it as .docx"):
            self.batches.add(batch, "legacy.doc", io.BytesIO(b"x"), 1)


class ServerTests(unittest.TestCase):
    def setUp(self):
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
            self.port = probe.getsockname()[1]
        self.root = tempfile.TemporaryDirectory()
        self.batches = Batches(self.root.name)
        handler = make_handler(self.batches, (MODEL, {}, 5.0), self.port, "secret", None, "unused")
        self.server = ThreadingHTTPServer(("127.0.0.1", self.port), handler)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.root.cleanup()

    def call(self, path, body=None, headers=None):
        request = urllib.request.Request(f"http://127.0.0.1:{self.port}{path}", data=body, headers=headers or {},
                                         method="GET" if body is None else "POST")
        try:
            with urllib.request.urlopen(request) as response:
                return response.status, json.loads(response.read())
        except urllib.error.HTTPError as error:
            return error.code, json.loads(error.read())

    def test_requests_need_the_local_host_and_token(self):
        self.assertEqual(self.call("/api/settings", headers={"Host": "attacker.example"})[0], 403)
        self.assertEqual(self.call("/api/batch", b"")[0], 403)
        self.assertEqual(self.call("/api/batch", b"", {"X-Grade-Token": "secret",
                                                       "Origin": "http://attacker.example"})[0], 403)
        status, settings = self.call("/api/settings")
        self.assertEqual((status, settings["token"], settings["mean"]), (200, "secret", 70.0))
        self.assertIs(settings["scale_position"], False)

    def test_batch_is_deleted_after_grading_even_when_grading_fails(self):
        token = {"X-Grade-Token": "secret"}
        batch = self.call("/api/batch", b"", token)[1]["batch"]
        self.call(f"/api/batch/{batch}/file", b"pdf", {**token, "X-File-Name": "A.pdf"})
        folder = self.batches.folder(batch)
        with mock.patch.object(grade_app, "grade_batch", side_effect=SystemExit("Supply a whole committee.")):
            status, value = self.call(f"/api/batch/{batch}/grade", b"{}", token)
        self.assertEqual((status, value["error"]), (400, "Supply a whole committee."))
        self.assertFalse(Path(folder).exists())
        self.assertEqual(self.call(f"/api/batch/{batch}/grade", b"{}", token)[0], 400)


class UnreadableUploadTests(unittest.TestCase):
    def grade(self, **options):
        import numpy as np
        from final_model import train
        from format_rules import CHECKS
        from tests.test_final_model import fixture
        from tests.test_format_rules import BODY, compliant_body, docx, paragraph
        model = dict(train(fixture(), [0.1], 1), label_mean={"total": 70.0}, label_sd={"total": 11.0})
        inputs = (model, dict(penalties=dict(zip(CHECKS, np.full(len(CHECKS), .25)))), 5.0)
        with tempfile.TemporaryDirectory() as root:
            papers = Path(root) / "papers"
            papers.mkdir()
            for name, body in [("A", compliant_body()), ("B", paragraph(BODY * 4) * 4 + compliant_body())]:
                docx(root, body).replace(papers / f"{name}.docx")
            (papers / "C.docx").write_bytes(b"PK\x03\x04 damaged")
            return json.loads(json.dumps(grade_app.grade_batch(Path(root), {}, inputs, None, "unused", **options),
                                         default=grade_app.to_json))

    def test_a_paper_with_no_readable_file_comes_back_unranked_with_its_reason(self):
        value = self.grade()
        self.assertEqual([(r["paper"], r["rank"]) for r in value["rows"]], [("B", 1), ("A", 2), ("C", None)])
        self.assertIn("The Word file is damaged", value["rows"][-1]["not_graded"])
        # By default the placed rank is not sent at all, under any name.
        self.assertIs(value["scale_position"], False)
        for row in value["rows"]:
            self.assertFalse({"grade", "scale_position"} & set(row))

    def test_scale_position_is_sent_only_on_request_and_never_as_a_grade(self):
        value = self.grade(scale_position=True)
        self.assertIs(value["scale_position"], True)
        self.assertEqual([r["rank"] for r in value["rows"]], [1, 2, None])
        self.assertTrue(all("grade" not in r for r in value["rows"]))
        self.assertGreater(value["rows"][0]["scale_position"], 70)
        self.assertGreater(70, value["rows"][1]["scale_position"])
        self.assertIsNone(value["rows"][-1]["scale_position"])


if __name__ == "__main__":
    unittest.main()
