"""The pre-send check that stops placeholder emails. Offline."""
import os
import tempfile
import unittest

from pipeline import check_email as ce

GOOD = "Markets Digest. US stocks fell [1]. " + "Real digest text. " * 150 + "\nSources\n[1] Reuters: Headline"


class Problems(unittest.TestCase):
    def test_real_digest_passes(self):
        self.assertEqual(ce.problems(GOOD, "body"), [])

    def test_the_actual_27_nov_email_fails(self):
        found = ce.problems("placeholder", "body")
        self.assertTrue(any("characters" in p for p in found))
        self.assertTrue(any('"placeholder"' in p for p in found))

    def test_long_text_with_a_placeholder_still_fails(self):
        self.assertTrue(ce.problems(GOOD + " <PLACEHOLDER>", "htmlBody"))

    def test_missing_sources_or_reference_fails(self):
        self.assertTrue(ce.problems(GOOD.replace("Sources", "Links"), "body"))
        self.assertTrue(ce.problems(GOOD.replace("[1]", "(1)"), "body"))

    def test_leftover_template_marker_fails(self):
        self.assertTrue(ce.problems(GOOD + " {{TOP5}}", "htmlBody"))

    def test_exactly_2000_characters_is_too_short(self):
        text = ("Sources [1] " + "x" * 2000)[:2000]
        self.assertTrue(any("characters" in p for p in ce.problems(text, "body")))


class Main(unittest.TestCase):
    def write(self, text):
        f = tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8")
        f.write(text)
        f.close()
        self.addCleanup(os.unlink, f.name)
        return f.name

    def test_ok_only_when_both_files_pass(self):
        self.assertEqual(ce.main(["x", self.write(GOOD), self.write(GOOD)]), 0)
        self.assertEqual(ce.main(["x", self.write(GOOD), self.write("placeholder")]), 1)

    def test_missing_file_fails(self):
        self.assertEqual(ce.main(["x", "/nonexistent/email.html", self.write(GOOD)]), 1)
