from __future__ import annotations

import json
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import Any

DEFAULT_DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "words.json"
SENTENCE_ALTERNATIVE_LIMIT = 100


def _normalize_pinyin(value: str) -> str:
    decomposed = unicodedata.normalize("NFD", value)
    normalized = []
    for char in decomposed:
        if char == "\u0308" and normalized and normalized[-1] == "u":
            normalized[-1] = "v"
            continue
        if char.isalnum() and not unicodedata.combining(char):
            normalized.append(char.casefold())
    return "".join(normalized)


def _is_chinese_character(char: str) -> bool:
    code = ord(char)
    return (
        code == 0x3007
        or 0x3400 <= code <= 0x4DBF
        or 0x4E00 <= code <= 0x9FFF
        or 0xF900 <= code <= 0xFAFF
        or 0x20000 <= code <= 0x2FA1F
    )


@dataclass(frozen=True)
class DecompositionPart:
    char: str
    meaning: str


@dataclass(frozen=True)
class Entry:
    simplified: str
    traditional: str
    pinyin: str
    part_of_speech: tuple[str, ...]
    translations: tuple[str, ...]
    decomposition: tuple[DecompositionPart, ...]
    hsk_level: str | None = None
    generated_fields: tuple[str, ...] = ()
    tocfl_level: str | None = None


@dataclass(frozen=True)
class SentenceToken:
    text: str
    entry: Entry | None
    start: int
    end: int
    is_word: bool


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


def _parse_entry(value: Any, position: int) -> Entry:
    if not isinstance(value, dict):
        raise ValueError(f"Eintrag {position} muss ein JSON-Objekt sein.")
    hsk_level = value.get("hsk_level")
    if hsk_level is not None:
        hsk_level = _text(hsk_level, "hsk_level", position)
    tocfl_level = value.get("tocfl_level")
    if tocfl_level is not None:
        tocfl_level = _text(tocfl_level, "tocfl_level", position)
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
        hsk_level=hsk_level,
        generated_fields=tuple(
            _text(field, f"generated_fields[{index}]", position)
            for index, field in enumerate(generated_fields)
        ),
        tocfl_level=tocfl_level,
    )


class Dictionary:
    def __init__(self, entries: tuple[Entry, ...]) -> None:
        self._entries = entries
        self._max_word_length = max(
            (max(len(entry.simplified), len(entry.traditional)) for entry in entries),
            default=1,
        )
        self._index: dict[str, Entry] = {}
        self._char_index: dict[str, list[Entry]] = {}
        self._traditional_char_index: dict[str, list[Entry]] = {}
        simplified_keys = set()
        for entry in entries:
            if entry.simplified in simplified_keys:
                raise ValueError(f"Doppelter vereinfachter Eintrag: '{entry.simplified}'.")
            simplified_keys.add(entry.simplified)
            for key in (entry.simplified, entry.traditional, entry.pinyin):
                self._index.setdefault(key.casefold(), entry)
            for char in set(entry.simplified):
                self._char_index.setdefault(char, []).append(entry)
            for char in set(entry.traditional):
                self._traditional_char_index.setdefault(char, []).append(entry)
        self._search_records = []
        for entry in entries:
            pinyin_forms = {_normalize_pinyin(entry.pinyin)}
            pinyin_forms.update(
                _normalize_pinyin(part)
                for part in re.split(r"[\s,;/·\-’']+", entry.pinyin)
            )
            pinyin_forms = {form for form in pinyin_forms if form}
            pinyin_forms.update(form.replace("v", "u") for form in tuple(pinyin_forms))
            self._search_records.append(
                (
                    entry,
                    entry.simplified.casefold(),
                    entry.traditional.casefold(),
                    pinyin_forms,
                )
            )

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

    def _level_entries(
        self, level: str, part_of_speech: str | None, attribute: str
    ) -> tuple[Entry, ...]:
        entries = []
        for entry in self._entries:
            value = getattr(entry, attribute)
            levels = {part.strip() for part in value.split(",")} if value else set()
            if level not in levels:
                continue
            if part_of_speech == "Ohne Angabe":
                if entry.part_of_speech:
                    continue
            elif part_of_speech not in (None, "", "Alle") and (
                part_of_speech not in entry.part_of_speech
            ):
                continue
            entries.append(entry)
        return tuple(entries)

    def hsk_entries(
        self, level: str, part_of_speech: str | None = None
    ) -> tuple[Entry, ...]:
        return self._level_entries(level, part_of_speech, "hsk_level")

    def tocfl_entries(
        self, level: str, part_of_speech: str | None = None
    ) -> tuple[Entry, ...]:
        return self._level_entries(level, part_of_speech, "tocfl_level")

    def search(self, query: str, limit: int = 10) -> tuple[Entry, ...]:
        query = query.strip()
        if not query or limit <= 0:
            return ()
        pinyin_query = _normalize_pinyin(query)
        folded_query = query.casefold()
        scored = []
        for entry, simplified, traditional, pinyin_forms in self._search_records:
            scores = []
            if folded_query in (simplified, traditional):
                scores.append(0)
            elif query in entry.simplified or query in entry.traditional:
                scores.append(2)
            if pinyin_query:
                if pinyin_query in pinyin_forms:
                    scores.append(1)
                elif any(form.startswith(pinyin_query) for form in pinyin_forms):
                    scores.append(3)
            if scores:
                scored.append((min(scores), self._level_key(entry), entry.simplified, entry))
        scored.sort(key=lambda item: item[:3])
        return tuple(item[3] for item in scored[:limit])

    def lookup_exact(self, query: str) -> Entry | None:
        return self._index.get(query.strip().casefold())

    def lookup(self, query: str) -> Entry | None:
        entry = self.lookup_exact(query)
        if entry is not None:
            return entry
        matches = self.search(query, limit=1)
        return matches[0] if matches else None

    def is_sentence(self, query: str) -> bool:
        query = query.strip()
        if not query or not any(_is_chinese_character(char) for char in query):
            return False
        if self.lookup_exact(query) is not None:
            return False
        tokens = self.segment_sentence(query)
        words = [token for token in tokens if token.is_word]
        return len(words) > 1 or any(not token.is_word for token in tokens)

    @staticmethod
    def _segmentation_rarity(entry: Entry | None) -> int:
        if entry is None:
            return 100
        levels = []
        if entry.hsk_level == "7-9":
            levels.append(9)
        elif entry.hsk_level and entry.hsk_level[0].isdigit():
            levels.append(int(entry.hsk_level[0]))
        if entry.tocfl_level:
            levels.extend(
                int(part) for part in entry.tocfl_level.split(",") if part.isdigit()
            )
        return min(levels) if levels else 10

    def _segmentation_score(
        self, path: tuple[SentenceToken, ...]
    ) -> tuple[int, int, int, int]:
        words = [token for token in path if token.is_word]
        rarities = [self._segmentation_rarity(token.entry) for token in words]
        known_characters = sum(
            len(token.text) for token in words if token.entry is not None
        )
        return (
            max(rarities, default=100),
            sum(rarities),
            len(words),
            -known_characters,
        )

    def _best_sentence_path(
        self, alternatives: tuple[tuple[SentenceToken, ...], ...]
    ) -> tuple[SentenceToken, ...]:
        if not alternatives:
            return ()
        best_path = alternatives[0]
        best_score = self._segmentation_score(best_path)
        for path in alternatives[1:]:
            score = self._segmentation_score(path)
            if score < best_score:
                best_path = path
                best_score = score
        return best_path

    def segment_sentence(self, sentence: str) -> tuple[SentenceToken, ...]:
        return self._best_sentence_path(self.segment_sentence_alternatives(sentence))

    def segment_sentence_alternatives(
        self, sentence: str, limit: int = SENTENCE_ALTERNATIVE_LIMIT
    ) -> tuple[tuple[SentenceToken, ...], ...]:
        if not sentence or limit <= 0:
            return ()
        alternatives = []
        stack = [(0, ())]
        while stack and len(alternatives) < limit:
            position, path = stack.pop()
            if position == len(sentence):
                alternatives.append(path)
                continue
            candidates = []
            if not _is_chinese_character(sentence[position]):
                end = position + 1
                while end < len(sentence) and not _is_chinese_character(sentence[end]):
                    end += 1
                candidates.append(
                    (
                        end,
                        SentenceToken(
                            sentence[position:end], None, position, end, False
                        ),
                    )
                )
            else:
                end_limit = position
                while (
                    end_limit < len(sentence)
                    and end_limit < position + self._max_word_length
                    and _is_chinese_character(sentence[end_limit])
                ):
                    end_limit += 1
                for end in range(end_limit, position, -1):
                    candidate = sentence[position:end]
                    entry = self._index.get(candidate.casefold())
                    if entry is not None and candidate in (
                        entry.simplified,
                        entry.traditional,
                    ):
                        candidates.append(
                            (
                                end,
                                SentenceToken(
                                    candidate, entry, position, end, True
                                ),
                            )
                        )
                if not candidates:
                    end = position + 1
                    candidates.append(
                        (
                            end,
                            SentenceToken(
                                sentence[position:end], None, position, end, True
                            ),
                        )
                    )
            for end, token in reversed(candidates):
                stack.append((end, path + (token,)))
        return tuple(alternatives)

    def sentence_word_candidates(self, sentence: str) -> tuple[SentenceToken, ...]:
        alternatives = self.segment_sentence_alternatives(sentence)
        if not alternatives:
            return ()
        best_path = self._best_sentence_path(alternatives)
        best_word_count = sum(token.is_word for token in best_path)
        relevant_paths = [
            path
            for path in alternatives
            if sum(token.is_word for token in path) == best_word_count
        ]
        stable_spans = None
        for path in relevant_paths:
            spans = {
                (token.start, token.end) for token in path if token.is_word
            }
            stable_spans = spans if stable_spans is None else stable_spans & spans
        stable_spans = stable_spans or set()
        candidates = {}

        def add(token: SentenceToken) -> None:
            if token.is_word:
                candidates.setdefault((token.start, token.end), token)

        for token in best_path:
            add(token)
        for path in relevant_paths:
            for token in path:
                if len(token.text) > 1 or (token.start, token.end) in stable_spans:
                    add(token)
        best_spans = {
            (token.start, token.end) for token in best_path if token.is_word
        }
        ordered = sorted(
            candidates.values(),
            key=lambda token: (
                token.start,
                0 if (token.start, token.end) in best_spans else 1,
                -len(token.text),
                token.end,
            ),
        )
        return tuple(ordered)

    @staticmethod
    def _level_key(entry: Entry) -> int:
        if entry.hsk_level and entry.hsk_level[0].isdigit():
            return int(entry.hsk_level[0])
        return 999

    def _sort_entries(self, entries, traditional: bool = False) -> tuple[Entry, ...]:
        return tuple(
            sorted(
                entries,
                key=lambda item: (
                    self._level_key(item),
                    item.traditional if traditional else item.simplified,
                ),
            )
        )

    def related_entries(
        self, entry: Entry, traditional: bool = False
    ) -> tuple[Entry, ...]:
        display = entry.simplified
        char_index = self._char_index
        related = {}
        for char in set(display):
            for other in char_index.get(char, []):
                if other.simplified != entry.simplified:
                    related[other.simplified] = other
        return self._sort_entries(related.values(), traditional)

    @staticmethod
    def _traditional_group_char(
        char: str, related_index: int | None, entry: Entry, group: tuple[Entry, ...]
    ) -> str:
        candidates = []
        for other in (entry, *group):
            if len(other.simplified) != len(other.traditional):
                continue
            if related_index is None:
                for index, simplified_char in enumerate(other.simplified):
                    if simplified_char == char:
                        candidates.append(other.traditional[index])
            elif (
                related_index < len(other.simplified)
                and other.simplified[related_index] == char
            ):
                candidates.append(other.traditional[related_index])
        if not candidates:
            return char
        counts = {}
        for candidate in candidates:
            counts[candidate] = counts.get(candidate, 0) + 1
        return max(counts, key=counts.get)

    def related_groups(
        self, entry: Entry, traditional: bool = False, hsk_only: bool = False
    ) -> tuple[tuple[str, int | None, tuple[Entry, ...]], ...]:
        related = self.related_entries(entry, traditional)
        if hsk_only:
            related = tuple(
                other
                for other in related
                if other.hsk_level and other.hsk_level[0].isdigit()
            )
        display = entry.traditional if traditional else entry.simplified
        display_by_simplified = {
            other.simplified: other.traditional if traditional else other.simplified
            for other in related
        }
        chars = list(dict.fromkeys(display))
        primary_groups = []
        fallback_groups = []
        assigned = set()
        for char in chars:
            for related_index in (0, 1):
                group = []
                for other in related:
                    other_display = display_by_simplified[other.simplified]
                    if other.simplified in assigned:
                        continue
                    if (
                        len(other_display) > related_index
                        and other_display[related_index] == char
                    ):
                        group.append(other)
                        assigned.add(other.simplified)
                if group:
                    primary_groups.append(
                        (char, related_index, self._sort_entries(group, traditional))
                    )
        for char in chars:
            group = [
                other
                for other in related
                if other.simplified not in assigned
                and char in display_by_simplified[other.simplified]
            ]
            if group:
                fallback_groups.append(
                    (char, None, self._sort_entries(group, traditional))
                )
                assigned.update(other.simplified for other in group)
        if traditional and len(assigned) < len(related):
            simplified_chars = list(dict.fromkeys(entry.simplified))
            for char in simplified_chars:
                for related_index in (0, 1):
                    group = tuple(
                        other
                        for other in related
                        if other.simplified not in assigned
                        and len(other.simplified) > related_index
                        and other.simplified[related_index] == char
                    )
                    if group:
                        display_char = self._traditional_group_char(
                            char, related_index, entry, group
                        )
                        fallback_groups.append(
                            (
                                display_char,
                                related_index,
                                self._sort_entries(group, traditional),
                            )
                        )
                        assigned.update(other.simplified for other in group)
            for char in simplified_chars:
                group = tuple(
                    other
                    for other in related
                    if other.simplified not in assigned and char in other.simplified
                )
                if group:
                    display_char = self._traditional_group_char(
                        char, None, entry, group
                    )
                    fallback_groups.append(
                        (
                            display_char,
                            None,
                            self._sort_entries(group, traditional),
                        )
                    )
                    assigned.update(other.simplified for other in group)
        return tuple(primary_groups + fallback_groups)

    def __len__(self) -> int:
        return len(self._entries)
