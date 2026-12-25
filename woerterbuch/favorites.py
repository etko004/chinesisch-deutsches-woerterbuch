import json
from pathlib import Path

from .dictionary import Dictionary, Entry


class FavoriteStore:
    def __init__(self, dictionary: Dictionary, path: Path | None = None) -> None:
        self.dictionary = dictionary
        self.path = (
            path
            if path is not None
            else Path.home() / ".chinesisch-deutsches-woerterbuch-favoriten.json"
        )
        self._entries = self._load()

    @property
    def entries(self) -> tuple[Entry, ...]:
        return tuple(self._entries)

    def __len__(self) -> int:
        return len(self._entries)

    def contains(self, entry: Entry) -> bool:
        return any(item.simplified == entry.simplified for item in self._entries)

    def toggle(self, entry: Entry) -> bool:
        if self.contains(entry):
            updated = [
                item for item in self._entries if item.simplified != entry.simplified
            ]
            saved = False
        else:
            updated = [*self._entries, entry]
            saved = True
        self._write(updated)
        self._entries = updated
        return saved

    def _load(self) -> list[Entry]:
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return []
        except (OSError, ValueError):
            return []
        if not isinstance(data, list):
            return []
        entries = []
        seen = set()
        for value in data:
            if not isinstance(value, str):
                continue
            entry = self.dictionary.lookup_exact(value)
            if entry is None or entry.simplified in seen:
                continue
            entries.append(entry)
            seen.add(entry.simplified)
        return entries

    def _write(self, entries: list[Entry]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        data = [entry.simplified for entry in entries]
        self.path.write_text(
            json.dumps(data, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
