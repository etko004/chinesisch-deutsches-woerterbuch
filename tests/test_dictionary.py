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
        self.assertEqual(entry.hsk_level, "1")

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

    def test_duplicate_pinyin_is_allowed(self) -> None:
        entry = self.dictionary.lookup("bā")
        self.assertIsNotNone(entry)

    def test_unknown_word_returns_none(self) -> None:
        self.assertIsNone(self.dictionary.lookup("unbekannt"))

    def test_full_hsk_database_is_loaded(self) -> None:
        self.assertEqual(len(self.dictionary), 10898)
        for entry in self.dictionary.entries:
            self.assertIsInstance(entry.translations, tuple)
            self.assertIsInstance(entry.usage, tuple)
            self.assertIsInstance(entry.similar, tuple)
            self.assertTrue(entry.etymology)
            self.assertIsNotNone(entry.hsk_level)

    def test_generated_fields_are_recorded(self) -> None:
        entry = next(
            entry for entry in self.dictionary.entries if entry.generated_fields
        )
        self.assertIn("etymology", entry.generated_fields)

    def test_empty_similar_list_is_allowed(self) -> None:
        entry = next(
            entry for entry in self.dictionary.entries if not entry.similar
        )
        self.assertEqual(entry.similar, ())


if __name__ == "__main__":
    unittest.main()
