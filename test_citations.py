import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from citations import paper_features, word_sentences

WNS = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
ENDNOTE = '<w:r><w:endnoteReference w:id="1"/></w:r>'
SUPER = '<w:r><w:rPr><w:vertAlign w:val="superscript"/></w:rPr><w:t>{}</w:t></w:r>'


def run(text):
    return f'<w:r><w:t xml:space="preserve">{text}</w:t></w:r>'


def docx(folder, paragraphs, name="paper.docx"):
    path = Path(folder) / name
    body = "".join(f"<w:p>{p}</w:p>" for p in paragraphs)
    with ZipFile(path, "w") as archive:
        archive.writestr("word/document.xml", f"<w:document {WNS}><w:body>{body}</w:body></w:document>")
    return path


class WordSentenceTests(unittest.TestCase):
    def test_markers_attach_to_their_sentence(self):
        with tempfile.TemporaryDirectory() as folder:
            path = docx(folder, [
                run("Nigeria passed the Money Laundering Act in 2022.") + ENDNOTE + run(" It works with the FATF."),
                run("The fund costs $1.2 million each year") + SUPER.format("2") + run(". Nothing else here."),
                run("Typed numbers follow the period.") + SUPER.format("iv") + run(" Last sentence now."),
            ])
            self.assertEqual(word_sentences(path), [
                ("Nigeria passed the Money Laundering Act in 2022.", 1), ("It works with the FATF.", 0),
                ("The fund costs $1.2 million each year2.", 1), ("Nothing else here.", 0),
                ("Typed numbers follow the period.", 1), ("Last sentence now.", 0),
            ])

    def test_plain_superscript_text_is_not_a_marker(self):
        with tempfile.TemporaryDirectory() as folder:
            path = docx(folder, [run("Emissions fell to 5 m") + SUPER.format("3") + run(" per person in total.")])
            # A superscript digit is a marker by shape alone; ordinal letters are not.
            path2 = docx(folder, [run("On the 1") + SUPER.format("st") + run(" of May the plan began.")], "other.docx")
            self.assertEqual(word_sentences(path2), [("On the 1st of May the plan began.", 0)])
            self.assertEqual(word_sentences(path)[0][1], 1)


class PaperFeatureTests(unittest.TestCase):
    def test_sections_shares_and_factual_claims(self):
        record = {"sections": {
            "introduction": "Money laundering harms every economy in the region.",
            "national": "Nigeria passed the Money Laundering Act in 2022. It works closely with its partners.",
            "international": "The [REDACTED] cooperates with the FATF on agreed global standards.",
            "resolutions": "",
        }}
        with tempfile.TemporaryDirectory() as folder:
            path = docx(folder, [
                run("Country Name: Nigeria"),
                run("Money laundering harms every economy in the region."),
                run("Nigeria passed the Money Laundering Act in 2022.") + ENDNOTE
                + run(" It works closely with its partners."),
                run("The EFCC cooperates with the FATF on agreed global standards.") + ENDNOTE,
            ])
            features = paper_features(record, path)
        self.assertEqual(features["word_file"], 1)
        self.assertEqual(features["notes_national"], 1)
        self.assertEqual(features["cited_share_national"], 0.5)
        # The redacted sentence still maps to its section by shared words.
        self.assertEqual(features["notes_international"], 1)
        self.assertEqual(features["cited_share_introduction"], 0.0)
        self.assertEqual(features["factual_cited_share"], 1.0)

    def test_missing_word_file_gives_zeros(self):
        features = paper_features({"sections": {}}, Path("does-not-exist.docx"))
        self.assertEqual(features["word_file"], 0)
        self.assertEqual(features["notes_national"], 0)


if __name__ == "__main__":
    unittest.main()
