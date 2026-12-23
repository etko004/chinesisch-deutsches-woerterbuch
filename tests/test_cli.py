import io
import unittest
from contextlib import redirect_stderr, redirect_stdout

from woerterbuch.cli import build_parser, format_entry, hsk_label, main, tocfl_label
from woerterbuch.dictionary import DecompositionPart, Entry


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
        self.assertNotIn("Wortart:", output)
        self.assertIn("\nInterj\n", output)
        self.assertIn("Deutsche Übersetzungen:", output)
        self.assertIn("Wortzerlegung:", output)
        self.assertNotIn("Beispielsätze:", output)
        self.assertIn("Wörter mit gleichen Zeichen:", output)
        self.assertEqual(output.count("HSK\tWort\tPinyin\tÜbersetzung"), 1)
        self.assertRegex(output, r"(?m)^HSK [^\t]+\t")
        self.assertNotIn("Wort\tPinyin\tÜbersetzung\tHSK", output)
        self.assertNotRegex(output, r"(?m)^你$")
        self.assertNotRegex(output, r"(?m)^好$")
        self.assertNotIn("an 1. Stelle", output)
        self.assertNotIn("Zeichen 你 an", output)
        self.assertNotIn("Chinesische Begriffe mit ähnlicher Bedeutung:", output)
        self.assertNotIn("Etymologie:", output)
        self.assertEqual(stderr.getvalue(), "")

    def test_traditional_mode_changes_display_and_part_of_speech(self) -> None:
        entry = Entry(
            simplified="爱",
            traditional="愛",
            pinyin="ài",
            part_of_speech=("Adj",),
            translations=("lieben",),
            decomposition=(DecompositionPart("爱", "lieben"),),
            hsk_level="1",
        )
        output = format_entry(entry, traditional_mode=True)
        self.assertTrue(output.startswith("愛 (ài) — HSK 1\n"))
        self.assertIn("Vereinfacht: 爱\nAdj\n", output)
        self.assertNotIn("Wortzerlegung:", output)
        self.assertNotIn("- 愛: lieben", output)
        self.assertNotIn("Wortart:", output)

    def test_non_hsk_level_is_not_displayed(self) -> None:
        entry = Entry(
            simplified="测试",
            traditional="測試",
            pinyin="cè shì",
            part_of_speech=(),
            translations=(),
            decomposition=(),
            hsk_level="Zusatz",
        )
        output = format_entry(entry)
        self.assertTrue(output.startswith("测试 (cè shì)\n"))
        self.assertNotIn("Zusatz", output)
        self.assertEqual(hsk_label("Zusatz"), "")
        self.assertEqual(hsk_label(None), "")

    def test_tocfl_level_is_displayed(self) -> None:
        entry = Entry(
            simplified="测试",
            traditional="測試",
            pinyin="cè shì",
            part_of_speech=("N",),
            translations=("Test",),
            decomposition=(),
            hsk_level="1",
            tocfl_level="2,5",
        )
        output = format_entry(entry)
        self.assertIn("HSK 1 — TOCFL 2, 5", output)
        hidden_levels = format_entry(entry, show_levels=False)
        self.assertTrue(hidden_levels.startswith("测试 (cè shì)\n"))
        self.assertNotIn("HSK", hidden_levels)
        self.assertNotIn("TOCFL", hidden_levels)
        self.assertEqual(tocfl_label("3"), "TOCFL 3")
        self.assertEqual(tocfl_label(None), "")

    def test_generated_hint_is_not_shown(self) -> None:
        stdout = io.StringIO()
        stderr = io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            result = main(["爱"])
        self.assertEqual(result, 0)
        self.assertNotIn("Hinweis: Maschinell ergänzt", stdout.getvalue())
        self.assertNotIn("Wortzerlegung:", stdout.getvalue())
        self.assertEqual(stderr.getvalue(), "")

    def test_empty_sections_have_fallbacks(self) -> None:
        entry = Entry(
            simplified="测试",
            traditional="測試",
            pinyin="cè shì",
            part_of_speech=(),
            translations=(),
            decomposition=(),
        )
        output = format_entry(entry)
        self.assertIn("Keine Wortart verfügbar.", output)
        self.assertIn("Keine deutsche Übersetzung verfügbar.", output)
        self.assertIn("Keine Zerlegung verfügbar.", output)

    def test_nonexistent_word_returns_error(self) -> None:
        stdout = io.StringIO()
        stderr = io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            result = main(["xyzzynichtvorhanden2"])
        self.assertEqual(result, 1)
        self.assertEqual(stdout.getvalue(), "")
        self.assertIn("Kein Eintrag", stderr.getvalue())

    def test_gui_flag_is_accepted(self) -> None:
        args = build_parser().parse_args(["--gui"])
        self.assertTrue(args.gui)
        self.assertIsNone(args.word)

    def test_unknown_word_returns_error(self) -> None:
        stdout = io.StringIO()
        stderr = io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            result = main(["xyzzynichtvorhanden"])
        self.assertEqual(result, 1)
        self.assertEqual(stdout.getvalue(), "")
        self.assertIn("Kein Eintrag", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
