from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

DEFAULT_DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "words.json"


@dataclass(frozen=True)
class DecompositionPart:
    char: str
    meaning: str


@dataclass(frozen=True)
class Example:
    part_of_speech: str
    chinese: str
    german: str


@dataclass(frozen=True)
class Entry:
    simplified: str
    traditional: str
    pinyin: str
    part_of_speech: tuple[str, ...]
    translations: tuple[str, ...]
    decomposition: tuple[DecompositionPart, ...]
    examples: tuple[Example, ...]
    hsk_level: str | None = None
    generated_fields: tuple[str, ...] = ()


def _text(value: Any, field: str, position: int) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Eintrag {position}: '{field}' muss ein nicht leerer Text sein.")
    return value.strip()


def _text_list(value: Any, field: str, position: int) -> tuple[str, ...]:
    if not isinstance(value, list):
        raise ValueError(f"Eintrag {position}: '{field}' muss eine Liste sein.")
    return tuple(
        _text(item, f"{field}[{index}]", position)
        for index, item in enumerate(value)
    )


def _decomposition(value: Any, position: int) -> tuple[DecompositionPart, ...]:
    if not isinstance(value, list):
        raise ValueError(f"Eintrag {position}: 'decomposition' muss eine Liste sein.")
    parts = []
    for index, item in enumerate(value):
        if not isinstance(item, dict):
            raise ValueError(f"Eintrag {position}: 'decomposition[{index}]' muss ein Objekt sein.")
        meaning = item.get("meaning", "")
        if not isinstance(meaning, str):
            raise ValueError(f"Eintrag {position}: 'decomposition[{index}].meaning' muss Text sein.")
        parts.append(
            DecompositionPart(
                char=_text(item.get("char"), f"decomposition[{index}].char", position),
                meaning=meaning.strip(),
            )
        )
    return tuple(parts)


def _examples(value: Any, position: int) -> tuple[Example, ...]:
    if not isinstance(value, list):
        raise ValueError(f"Eintrag {position}: 'examples' muss eine Liste sein.")
    examples = []
    for index, item in enumerate(value):
        if not isinstance(item, dict):
            raise ValueError(f"Eintrag {position}: 'examples[{index}]' muss ein Objekt sein.")
        part_of_speech = item.get("part_of_speech", "")
        if not isinstance(part_of_speech, str):
            raise ValueError(f"Eintrag {position}: 'examples[{index}].part_of_speech' muss Text sein.")
        examples.append(
            Example(
                part_of_speech=part_of_speech.strip(),
                chinese=_text(item.get("chinese"), f"examples[{index}].chinese", position),
                german=_text(item.get("german"), f"examples[{index}].german", position),
            )
        )
    return tuple(examples)


def _parse_entry(value: Any, position: int) -> Entry:
    if not isinstance(value, dict):
        raise ValueError(f"Eintrag {position} muss ein JSON-Objekt sein.")
    hsk_level = value.get("hsk_level")
    if hsk_level is not None:
        hsk_level = _text(hsk_level, "hsk_level", position)
    generated_fields = value.get("generated_fields", [])
    if not isinstance(generated_fields, list):
        raise ValueError(f"Eintrag {position}: 'generated_fields' muss eine Liste sein.")
    return Entry(
        simplified=_text(value.get("simplified"), "simplified", position),
        traditional=_text(value.get("traditional"), "traditional", position),
        pinyin=_text(value.get("pinyin"), "pinyin", position),
        part_of_speech=_text_list(value.get("part_of_speech"), "part_of_speech", position),
        translations=_text_list(value.get("translations"), "translations", position),
        decomposition=_decomposition(value.get("decomposition"), position),
        examples=_examples(value.get("examples"), position),
        hsk_level=hsk_level,
        generated_fields=tuple(
            _text(field, f"generated_fields[{index}]", position)
            for index, field in enumerate(generated_fields)
        ),
    )


class Dictionary:
    def __init__(self, entries: tuple[Entry, ...]) -> None:
        self._entries = entries
        self._index: dict[str, Entry] = {}
        self._char_index: dict[str, list[Entry]] = {}
        simplified_keys = set()
        for entry in entries:
            if entry.simplified in simplified_keys:
                raise ValueError(f"Doppelter vereinfachter Eintrag: '{entry.simplified}'.")
            simplified_keys.add(entry.simplified)
            for key in (entry.simplified, entry.traditional, entry.pinyin):
                self._index.setdefault(key.casefold(), entry)
            for char in set(entry.simplified):
                self._char_index.setdefault(char, []).append(entry)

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

    def related_entries(self, entry: Entry) -> tuple[Entry, ...]:
        related = {}
        for char in set(entry.simplified):
            for other in self._char_index.get(char, []):
                if other.simplified != entry.simplified:
                    related[other.simplified] = other
        return tuple(
            sorted(
                related.values(),
                key=lambda item: (
                    int(item.hsk_level[0]) if item.hsk_level and item.hsk_level[0].isdigit() else 999,
                    item.simplified,
                ),
            )
        )

    def related_groups(self, entry: Entry) -> tuple[tuple[int, str, tuple[Entry, ...]], ...]:
        related = self.related_entries(entry)
        groups = []
        assigned = set()
        seen_chars = set()
        for index, char in enumerate(entry.simplified):
            if char in seen_chars:
                continue
            seen_chars.add(char)
            group = []
            for other in related:
                if other.simplified in assigned:
                    continue
                if char in other.simplified:
                    group.append(other)
                    assigned.add(other.simplified)
            if group:
                groups.append((index, char, tuple(group)))
        return tuple(groups)

    def __len__(self) -> int:
        return len(self._entries)
