import io
import unittest
from contextlib import redirect_stderr, redirect_stdout

from woerterbuch.cli import main


class CliTests(unittest.TestCase):
    def test_prints_all_sections(self) -> None:
        stdout = io.StringIO()
        stderr = io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            result = main(["你好"])
        self.assertEqual(result, 0)
        output = stdout.getvalue()
        self.assertIn("nǐ hǎo", output)
        self.assertIn("Deutsche Übersetzungen:", output)
        self.assertIn("Besonderheiten der Verwendung:", output)
        self.assertIn("Chinesische Begriffe mit ähnlicher Bedeutung:", output)
        self.assertIn("Etymologie:", output)
        self.assertEqual(stderr.getvalue(), "")

    def test_unknown_word_returns_error(self) -> None:
        stdout = io.StringIO()
        stderr = io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            result = main(["unbekannt"])
        self.assertEqual(result, 1)
        self.assertEqual(stdout.getvalue(), "")
        self.assertIn("Kein Eintrag", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
