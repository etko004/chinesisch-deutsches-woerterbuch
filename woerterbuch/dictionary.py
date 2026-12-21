from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

DEFAULT_DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "words.json"


@dataclass(frozen=True)
class SimilarWord:
    word: str
    pinyin: str
    note: str


@dataclass(frozen=True)
class Entry:
    simplified: str
    traditional: str
    pinyin: str
    translations: tuple[str, ...]
    usage: tuple[str, ...]
    similar: tuple[SimilarWord, ...]
    etymology: str


def _text(value: Any, field: str, position: int) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Eintrag {position}: '{field}' muss ein nicht leerer Text sein.")
    return value.strip()


def _text_list(value: Any, field: str, position: int) -> tuple[str, ...]:
    if not isinstance(value, list) or not value:
        raise ValueError(f"Eintrag {position}: '{field}' muss eine nicht leere Liste sein.")
    return tuple(
        _text(item, f"{field}[{index}]", position)
        for index, item in enumerate(value)
    )


def _similar_words(value: Any, position: int) -> tuple[SimilarWord, ...]:
    if not isinstance(value, list) or not value:
        raise ValueError(f"Eintrag {position}: 'similar' muss eine nicht leere Liste sein.")
    words = []
    for index, item in enumerate(value):
        if not isinstance(item, dict):
            raise ValueError(f"Eintrag {position}: 'similar[{index}]' muss ein Objekt sein.")
        words.append(
            SimilarWord(
                word=_text(item.get("word"), f"similar[{index}].word", position),
                pinyin=_text(item.get("pinyin"), f"similar[{index}].pinyin", position),
                note=_text(item.get("note"), f"similar[{index}].note", position),
            )
        )
    return tuple(words)


def _parse_entry(value: Any, position: int) -> Entry:
    if not isinstance(value, dict):
        raise ValueError(f"Eintrag {position} muss ein JSON-Objekt sein.")
    return Entry(
        simplified=_text(value.get("simplified"), "simplified", position),
        traditional=_text(value.get("traditional"), "traditional", position),
        pinyin=_text(value.get("pinyin"), "pinyin", position),
        translations=_text_list(value.get("translations"), "translations", position),
        usage=_text_list(value.get("usage"), "usage", position),
        similar=_similar_words(value.get("similar"), position),
        etymology=_text(value.get("etymology"), "etymology", position),
    )


class Dictionary:
    def __init__(self, entries: tuple[Entry, ...]) -> None:
        self._entries = entries
        self._index: dict[str, Entry] = {}
        for entry in entries:
            for key in (entry.simplified, entry.traditional, entry.pinyin):
                normalized = key.casefold()
                existing = self._index.get(normalized)
                if existing is not None and existing != entry:
                    raise ValueError(f"Doppelter Suchbegriff: '{key}'.")
                self._index[normalized] = entry

    @classmethod
    def from_file(cls, path: Path) -> "Dictionary":
        try:
            with path.open(encoding="utf-8") as file:
                data = json.load(file)
        except json.JSONDecodeError as error:
            raise ValueError(f"Ungültiges JSON in '{path}': {error}") from error
        if (
            not isinstance(data, dict)
            or not isinstance(data.get("words"), list)
            or not data["words"]
        ):
            raise ValueError(
                f"'{path}' muss ein Objekt mit einer nicht leeren 'words'-Liste enthalten."
            )
        entries = tuple(
            _parse_entry(item, index)
            for index, item in enumerate(data["words"], start=1)
        )
        return cls(entries)

    @property
    def entries(self) -> tuple[Entry, ...]:
        return self._entries

    def lookup(self, query: str) -> Entry | None:
        return self._index.get(query.strip().casefold())

    def __len__(self) -> int:
        return len(self._entries)
