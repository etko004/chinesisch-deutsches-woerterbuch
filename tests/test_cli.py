import io
import unittest
from contextlib import redirect_stderr, redirect_stdout

from woerterbuch.cli import build_parser, format_entry, main
from woerterbuch.dictionary import Entry


class CliTests(unittest.TestCase):
    def test_prints_all_sections(self) -> None:
        stdout = io.StringIO()
        stderr = io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            result = main(["你好"])
        self.assertEqual(result, 0)
        output = stdout.getvalue()
        self.assertIn("nǐ hǎo", output)
        self.assertIn("HSK 1", output)
        self.assertIn("Wortart:", output)
        self.assertIn("Deutsche Übersetzungen:", output)
        self.assertIn("Wortzerlegung:", output)
        self.assertIn("Beispielsätze:", output)
        self.assertNotIn("Chinesische Begriffe mit ähnlicher Bedeutung:", output)
        self.assertNotIn("Etymologie:", output)
        self.assertEqual(stderr.getvalue(), "")

    def test_generated_fields_are_mentioned(self) -> None:
        stdout = io.StringIO()
        stderr = io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            result = main(["爱"])
        self.assertEqual(result, 0)
        self.assertIn("Maschinell ergänzt oder übersetzt", stdout.getvalue())
        self.assertEqual(stderr.getvalue(), "")

    def test_empty_sections_have_fallbacks(self) -> None:
        entry = Entry(
            simplified="测试",
            traditional="測試",
            pinyin="cè shì",
            part_of_speech=(),
            translations=(),
            decomposition=(),
            examples=(),
        )
        output = format_entry(entry)
        self.assertIn("Keine Wortart verfügbar.", output)
        self.assertIn("Keine deutsche Übersetzung verfügbar.", output)
        self.assertIn("Keine Zerlegung verfügbar.", output)
        self.assertIn("Keine Beispielsätze verfügbar.", output)

    def test_gui_flag_is_accepted(self) -> None:
        args = build_parser().parse_args(["--gui"])
        self.assertTrue(args.gui)
        self.assertIsNone(args.word)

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
