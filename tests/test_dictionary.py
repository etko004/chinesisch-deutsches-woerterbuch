import unittest

from woerterbuch.dictionary import DEFAULT_DATA_PATH, Dictionary


class DictionaryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.dictionary = Dictionary.from_file(DEFAULT_DATA_PATH)

    def test_finds_simplified_chinese(self) -> None:
        entry = self.dictionary.lookup("你好")
        self.assertIsNotNone(entry)
        self.assertEqual(entry.pinyin, "nǐ hǎo")
        self.assertIn("Hallo", entry.translations)

    def test_finds_traditional_chinese(self) -> None:
        entry = self.dictionary.lookup("謝謝")
        self.assertIsNotNone(entry)
        self.assertEqual(entry.simplified, "谢谢")

    def test_finds_pinyin_case_insensitively(self) -> None:
        entry = self.dictionary.lookup("Nǐ Hǎo")
        self.assertIsNotNone(entry)
        self.assertEqual(entry.simplified, "你好")

    def test_ignores_surrounding_whitespace(self) -> None:
        entry = self.dictionary.lookup("  水  ")
        self.assertIsNotNone(entry)
        self.assertEqual(entry.translations, ("Wasser",))

    def test_unknown_word_returns_none(self) -> None:
        self.assertIsNone(self.dictionary.lookup("unbekannt"))

    def test_all_entries_are_complete(self) -> None:
        self.assertGreaterEqual(len(self.dictionary), 8)
        for entry in self.dictionary.entries:
            self.assertTrue(entry.translations)
            self.assertTrue(entry.usage)
            self.assertTrue(entry.similar)
            self.assertTrue(entry.etymology)


if __name__ == "__main__":
    unittest.main()
