import unittest

from woerterbuch.dictionary import DEFAULT_DATA_PATH, Dictionary, Entry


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
        self.assertIn("Wasser", entry.translations)

    def test_duplicate_pinyin_is_allowed(self) -> None:
        entry = self.dictionary.lookup("bā")
        self.assertIsNotNone(entry)

    def test_unknown_word_returns_none(self) -> None:
        self.assertIsNone(self.dictionary.lookup("xyzzynichtvorhanden"))

    def test_full_database_is_loaded(self) -> None:
        self.assertEqual(len(self.dictionary), 160352)
        for entry in self.dictionary.entries:
            self.assertIsInstance(entry.part_of_speech, tuple)
            self.assertIsInstance(entry.translations, tuple)
            self.assertIsInstance(entry.decomposition, tuple)
            self.assertIsNotNone(entry.hsk_level)
            self.assertIsInstance(entry.tocfl_level, (str, type(None)))

    def test_sentence_segmentation_uses_longest_known_words(self) -> None:
        dictionary = Dictionary(
            (
                Entry("我", "我", "wǒ", (), ("ich",), ()),
                Entry("爱", "愛", "ài", (), ("lieben",), ()),
                Entry("北京", "北京", "běi jīng", (), ("Peking",), ()),
                Entry(
                    "北京大学",
                    "北京大学",
                    "běi jīng dà xué",
                    (),
                    ("Peking University",),
                    (),
                ),
                Entry("谢谢", "謝謝", "xiè xie", (), ("danke",), ()),
            )
        )
        sentence = "我愛北京大学。谢谢！"
        tokens = dictionary.segment_sentence(sentence)
        self.assertEqual("".join(token.text for token in tokens), sentence)
        words = [token for token in tokens if token.is_word]
        self.assertEqual(
            [token.entry.simplified if token.entry else token.text for token in words],
            ["我", "爱", "北京大学", "谢谢"],
        )
        self.assertTrue(all(token.entry is not None for token in words))

    def test_sentence_segmentation_marks_unknown_characters(self) -> None:
        dictionary = Dictionary(
            (
                Entry("我", "我", "wǒ", (), ("ich",), ()),
                Entry("谢谢", "謝謝", "xiè xie", (), ("danke",), ()),
            )
        )
        tokens = dictionary.segment_sentence("我龘，謝謝")
        unknown = [
            token for token in tokens if token.is_word and token.entry is None
        ]
        self.assertEqual([token.text for token in unknown], ["龘"])
        self.assertEqual(tokens[0].entry.simplified, "我")
        self.assertTrue(any(not token.is_word and token.text == "，" for token in tokens))
        self.assertEqual(dictionary.segment_sentence(""), ())

    def test_sentence_segmentation_selects_likely_reading(self) -> None:
        dictionary = Dictionary(
            tuple(
                Entry(word, word, pinyin, (), (translation,), (), hsk_level=level)
                for word, pinyin, translation, level in (
                    ("他", "tā", "er", "1"),
                    ("好", "hǎo", "gut", "1"),
                    ("好奇", "hào qí", "neugierig", "5"),
                    ("奇", "qí", "sonderbar", "Zusatz"),
                    ("奇妙", "qí miào", "wunderbar", "7-9"),
                    ("妙", "miào", "wunderbar", "6"),
                    ("啊", "a", "ah", "2"),
                )
            )
        )
        sentence = "他好奇妙啊"
        alternatives = dictionary.segment_sentence_alternatives(sentence)
        word_paths = [
            [token.text for token in alternative if token.is_word]
            for alternative in alternatives
        ]
        self.assertEqual(
            word_paths,
            [
                ["他", "好奇", "妙", "啊"],
                ["他", "好", "奇妙", "啊"],
                ["他", "好", "奇", "妙", "啊"],
            ],
        )
        self.assertTrue(
            all(
                "".join(token.text for token in alternative) == sentence
                for alternative in alternatives
            )
        )
        self.assertEqual(
            len(dictionary.segment_sentence_alternatives(sentence, limit=2)), 2
        )
        likely = dictionary.segment_sentence(sentence)
        self.assertEqual(
            [token.text for token in likely if token.is_word],
            ["他", "好奇", "妙", "啊"],
        )
        candidates = dictionary.sentence_word_candidates(sentence)
        self.assertEqual(
            [token.text for token in candidates],
            ["他", "好奇", "奇妙", "妙", "啊"],
        )

    def test_sentence_detection_distinguishes_words_and_sentences(self) -> None:
        dictionary = Dictionary(
            (
                Entry("我", "我", "wǒ", (), ("ich",), ()),
                Entry("爱", "愛", "ài", (), ("lieben",), ()),
                Entry("北京", "北京", "běi jīng", (), ("Peking",), ()),
                Entry("北京大学", "北京大学", "běi jīng dà xué", (), ("Peking University",), ()),
                Entry("你好", "你好", "nǐ hǎo", (), ("Hallo",), ()),
            )
        )
        self.assertFalse(dictionary.is_sentence("北京大学"))
        self.assertFalse(dictionary.is_sentence("你好"))
        self.assertFalse(dictionary.is_sentence("nihao"))
        self.assertFalse(dictionary.is_sentence("龘"))
        self.assertTrue(dictionary.is_sentence("我爱北京"))
        self.assertTrue(dictionary.is_sentence("我愛北京。"))
        self.assertTrue(dictionary.is_sentence("hello 北京"))
        self.assertTrue(dictionary.is_sentence("龘龘"))

    def test_hsk_vocabulary_levels_are_available(self) -> None:
        levels = ("1", "2", "3", "4", "5", "6", "7-9")
        total = 0
        for level in levels:
            entries = self.dictionary.hsk_entries(level)
            self.assertTrue(entries, level)
            self.assertTrue(all(entry.hsk_level == level for entry in entries), level)
            total += len(entries)
        self.assertEqual(total, 10898)

    def test_hsk_entries_filter_by_part_of_speech(self) -> None:
        nouns = self.dictionary.hsk_entries("1", "N")
        self.assertTrue(nouns)
        self.assertTrue(all("N" in entry.part_of_speech for entry in nouns))
        without_part = self.dictionary.hsk_entries("1", "Ohne Angabe")
        self.assertTrue(all(not entry.part_of_speech for entry in without_part))

    def test_tocfl_levels_and_filters_are_available(self) -> None:
        for level in ("1", "2", "3", "4", "5", "6", "7"):
            entries = self.dictionary.tocfl_entries(level)
            self.assertTrue(entries, level)
            self.assertTrue(
                all(level in entry.tocfl_level.split(",") for entry in entries),
                level,
            )
        entry = self.dictionary.lookup("爱")
        self.assertEqual(entry.tocfl_level, "2,5")
        self.assertIn(entry, self.dictionary.tocfl_entries("2"))
        self.assertIn(entry, self.dictionary.tocfl_entries("5"))
        nouns = self.dictionary.tocfl_entries("2", "N")
        self.assertTrue(all("N" in item.part_of_speech for item in nouns))
        self.assertIsNone(self.dictionary.lookup("直前").tocfl_level)

    def test_handedict_translations_are_complete(self) -> None:
        expected = {
            "爱": {"lieben", "leicht", "Ai"},
            "水": {"Fluss", "Gewässer", "Flüssigkeit", "schwimmen"},
            "年": {"Ernte", "jährlich", "ZEW für Jahr", "Nian"},
            "虎鲸": {"Großer Schwertwal (lat. Orcinus orca)"},
        }
        for word, translations in expected.items():
            entry = self.dictionary.lookup(word)
            self.assertIsNotNone(entry)
            self.assertTrue(translations.issubset(entry.translations), word)

    def test_handedict_homophones_and_symbols(self) -> None:
        self.assertNotIn("peng!", self.dictionary.lookup("吧").translations)
        self.assertIn("☱", self.dictionary.lookup("兑").translations)

    def test_no_example_markers_in_translations(self) -> None:
        self.assertFalse(
            [
                entry.simplified
                for entry in self.dictionary.entries
                if any("Bsp" in translation for translation in entry.translations)
            ]
        )

    def test_generated_fields_are_recorded(self) -> None:
        entry = next(
            entry for entry in self.dictionary.entries if entry.generated_fields
        )
        self.assertIn("decomposition", entry.generated_fields)

    def test_decomposition_contains_characters(self) -> None:
        entry = self.dictionary.lookup("你好")
        self.assertEqual([part.char for part in entry.decomposition], ["你", "好"])
        self.assertTrue(all(part.meaning for part in entry.decomposition))

    def test_guan_decomposition_uses_viewing_meaning(self) -> None:
        parts = [
            part
            for entry in self.dictionary.entries
            for part in entry.decomposition
            if part.char == "观"
        ]
        self.assertTrue(parts)
        for part in parts:
            self.assertEqual(part.meaning, "ansehen, betrachten, beobachten")

    def test_related_groups_are_separated_by_character(self) -> None:
        entry = self.dictionary.lookup("你好")
        groups = self.dictionary.related_groups(entry)
        positions = [(char, position) for char, position, _ in groups]
        self.assertEqual(positions[0], ("你", 0))
        self.assertIn(("好", 0), positions)
        self.assertIn(("好", 1), positions)
        seen = set()
        for char, position, group in groups:
            self.assertTrue(group)
            levels = [
                int(other.hsk_level[0])
                if other.hsk_level and other.hsk_level[0].isdigit()
                else 999
                for other in group
            ]
            self.assertEqual(levels, sorted(levels))
            for other in group:
                self.assertNotIn(other.simplified, seen)
                seen.add(other.simplified)
                self.assertTrue(other.translations)
                self.assertIn(char, other.simplified)
                if position is not None:
                    self.assertEqual(other.simplified[position], char)

    def test_hsk_only_related_groups_exclude_additional_entries(self) -> None:
        entry = self.dictionary.lookup("大海")
        unfiltered = self.dictionary.related_entries(entry)
        self.assertTrue(any(other.hsk_level == "Zusatz" for other in unfiltered))
        for traditional in (False, True):
            groups = self.dictionary.related_groups(
                entry, traditional=traditional, hsk_only=True
            )
            related = [other for _, _, group in groups for other in group]
            self.assertTrue(related)
            self.assertTrue(
                all(
                    other.hsk_level and other.hsk_level[0].isdigit()
                    for other in related
                )
            )

    def test_traditional_related_groups_use_traditional_characters(self) -> None:
        entry = self.dictionary.lookup("悲惨")
        groups = self.dictionary.related_groups(entry, traditional=True)
        self.assertTrue(groups)
        for char, position, group in groups:
            for other in group:
                self.assertIn(char, other.traditional)
                if position is not None:
                    self.assertEqual(other.traditional[position], char)

    def test_traditional_related_groups_do_not_lose_entries(self) -> None:
        for word in ("后", "家", "和", "听", "时", "词", "面包"):
            entry = self.dictionary.lookup(word)
            simplified = {
                other.simplified
                for other in self.dictionary.related_entries(entry, traditional=False)
            }
            traditional = {
                other.simplified
                for other in self.dictionary.related_entries(entry, traditional=True)
            }
            self.assertEqual(simplified, traditional, word)
            grouped = {
                other.simplified
                for _, _, group in self.dictionary.related_groups(
                    entry, traditional=True
                )
                for other in group
            }
            self.assertEqual(traditional, grouped, word)

    def test_tone_free_pinyin_search_without_german_terms(self) -> None:
        self.assertEqual(self.dictionary.lookup("nihao").simplified, "你好")
        self.assertEqual(self.dictionary.lookup("ni hao").simplified, "你好")
        self.assertIsNone(self.dictionary.lookup("hallo"))
        self.assertEqual(self.dictionary.lookup("nv").simplified, "女")
        self.assertIsNone(self.dictionary.lookup("Killerwal"))
        self.assertEqual(self.dictionary.search("Wasser"), ())

    def test_tiger_whale_is_present_as_additional_entry(self) -> None:
        entry = self.dictionary.lookup("虎鲸")
        self.assertIsNotNone(entry)
        self.assertEqual(entry.traditional, "虎鯨")
        self.assertEqual(entry.hsk_level, "Zusatz")

    def test_sea_character_is_present(self) -> None:
        entry = self.dictionary.lookup("海")
        self.assertIsNotNone(entry)
        self.assertEqual(entry.pinyin, "hǎi")
        self.assertEqual(entry.hsk_level, "3")
        self.assertIn("Meer, Ozean", entry.translations)

    def test_berlin_and_sea_are_available(self) -> None:
        self.assertEqual(self.dictionary.lookup("柏林").pinyin, "bó lín")
        self.assertEqual(self.dictionary.lookup("大海").pinyin, "dà hǎi")

    def test_handedict_additional_entries_are_loaded(self) -> None:
        for word, pinyin in (("直前", "zhí qián"), ("柏林", "bó lín"), ("大海", "dà hǎi")):
            entry = self.dictionary.lookup(word)
            self.assertIsNotNone(entry, word)
            self.assertEqual(entry.pinyin, pinyin, word)
            self.assertEqual(entry.hsk_level, "Zusatz", word)
            self.assertTrue(entry.translations, word)

    def test_who_uses_requested_pinyin(self) -> None:
        entry = self.dictionary.lookup("谁")
        self.assertIsNotNone(entry)
        self.assertEqual(entry.pinyin, "shéi")
        self.assertEqual(self.dictionary.lookup("shei").simplified, "谁")

    def test_empty_part_of_speech_is_allowed(self) -> None:
        entry = next(
            entry for entry in self.dictionary.entries if not entry.part_of_speech
        )
        self.assertEqual(entry.part_of_speech, ())


if __name__ == "__main__":
    unittest.main()
