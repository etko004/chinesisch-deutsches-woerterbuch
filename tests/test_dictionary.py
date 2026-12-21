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
        self.assertIn("Interj", entry.part_of_speech)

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
        self.assertEqual(len(self.dictionary), 10899)
        for entry in self.dictionary.entries:
            self.assertIsInstance(entry.part_of_speech, tuple)
            self.assertIsInstance(entry.translations, tuple)
            self.assertIsInstance(entry.decomposition, tuple)
            self.assertIsInstance(entry.examples, tuple)
            self.assertIsNotNone(entry.hsk_level)
            self.assertGreaterEqual(len(entry.examples), 1)
            if entry.part_of_speech:
                self.assertEqual(
                    {example.part_of_speech for example in entry.examples},
                    set(entry.part_of_speech),
                )
            else:
                self.assertTrue(all(not example.part_of_speech for example in entry.examples))

    def test_generated_fields_are_recorded(self) -> None:
        entry = next(
            entry for entry in self.dictionary.entries if entry.generated_fields
        )
        self.assertIn("decomposition", entry.generated_fields)

    def test_decomposition_contains_characters(self) -> None:
        entry = self.dictionary.lookup("你好")
        self.assertEqual([part.char for part in entry.decomposition], ["你", "好"])
        self.assertTrue(all(part.meaning for part in entry.decomposition))

    def test_related_groups_are_separated_by_character(self) -> None:
        entry = self.dictionary.lookup("你好")
        groups = self.dictionary.related_groups(entry)
        self.assertEqual([char for _, char, _ in groups], ["你", "好"])
        for _, _, group in groups:
            self.assertTrue(group)
            for other in group:
                self.assertTrue(other.translations)
        single = self.dictionary.lookup("爱")
        self.assertEqual(len(self.dictionary.related_groups(single)), 1)

    def test_berlin_is_present_as_additional_entry(self) -> None:
        entry = self.dictionary.lookup("柏林")
        self.assertIsNotNone(entry)
        self.assertEqual(entry.hsk_level, "Zusatz")
        self.assertEqual(entry.translations, ("Berlin",))

    def test_empty_part_of_speech_is_allowed(self) -> None:
        entry = next(
            entry for entry in self.dictionary.entries if not entry.part_of_speech
        )
        self.assertEqual(entry.part_of_speech, ())


if __name__ == "__main__":
    unittest.main()
