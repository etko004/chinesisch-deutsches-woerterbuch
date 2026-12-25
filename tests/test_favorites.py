import json
import tempfile
import unittest
from pathlib import Path

from woerterbuch.dictionary import Dictionary, Entry
from woerterbuch.favorites import FavoriteStore


class FavoriteStoreTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tempdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tempdir.cleanup)
        self.path = Path(self.tempdir.name) / "favorites.json"
        self.dictionary = Dictionary(
            (
                Entry("你好", "您好", "nǐ hǎo", (), ("Hallo",), ()),
                Entry("谢谢", "謝謝", "xiè xie", (), ("danke",), ()),
            )
        )
        self.store = FavoriteStore(self.dictionary, self.path)

    def test_toggle_persists_and_removes_favorites(self) -> None:
        entry = self.dictionary.lookup_exact("你好")
        self.assertTrue(self.store.toggle(entry))
        self.assertEqual(self.store.entries, (entry,))
        self.assertEqual(json.loads(self.path.read_text(encoding="utf-8")), ["你好"])

        reloaded = FavoriteStore(self.dictionary, self.path)
        self.assertEqual(reloaded.entries, (entry,))
        self.assertFalse(reloaded.toggle(entry))
        self.assertEqual(reloaded.entries, ())
        self.assertEqual(json.loads(self.path.read_text(encoding="utf-8")), [])

    def test_load_ignores_unknown_duplicate_and_invalid_values(self) -> None:
        self.path.write_text(
            json.dumps(["你好", "你好", "謝謝", "unbekannt", 42], ensure_ascii=False),
            encoding="utf-8",
        )
        store = FavoriteStore(self.dictionary, self.path)
        self.assertEqual(
            [entry.simplified for entry in store.entries], ["你好", "谢谢"]
        )

    def test_invalid_file_starts_with_empty_favorites(self) -> None:
        self.path.write_text("not json", encoding="utf-8")
        store = FavoriteStore(self.dictionary, self.path)
        self.assertEqual(store.entries, ())
        self.assertEqual(len(store), 0)


if __name__ == "__main__":
    unittest.main()
