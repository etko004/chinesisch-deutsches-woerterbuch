from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Sequence

from .dictionary import DEFAULT_DATA_PATH, Dictionary, Entry


def hsk_label(level: str | None) -> str:
    if not level or level == "Zusatz":
        return ""
    return f"HSK {level.replace('-', '–')}"


def tocfl_label(level: str | None) -> str:
    if not level:
        return ""
    return f"TOCFL {level.replace(',', ', ')}"


def _traditional_part_char(entry: Entry, char: str) -> str:
    if len(entry.simplified) == len(entry.traditional):
        for index, simplified_char in enumerate(entry.simplified):
            if simplified_char == char:
                return entry.traditional[index]
    return char


def format_entry(
    entry: Entry,
    related_groups=None,
    traditional_mode: bool = False,
    show_levels: bool = True,
) -> str:
    labels = [
        label
        for label in (hsk_label(entry.hsk_level), tocfl_label(entry.tocfl_level))
        if label
    ]
    level = f" — {' — '.join(labels)}" if labels and show_levels else ""
    primary = entry.traditional if traditional_mode else entry.simplified
    secondary_label = "Vereinfacht" if traditional_mode else "Traditionell"
    secondary = entry.simplified if traditional_mode else entry.traditional
    lines = [
        f"{primary} ({entry.pinyin}){level}",
        f"{secondary_label}: {secondary}",
    ]
    if entry.part_of_speech:
        lines.append(", ".join(entry.part_of_speech))
    else:
        lines.append("Keine Wortart verfügbar.")
    lines.extend(["", "Deutsche Übersetzungen:"])
    if entry.translations:
        lines.extend(f"- {translation}" for translation in entry.translations)
    else:
        lines.append("- Keine deutsche Übersetzung verfügbar.")
    if len(entry.simplified) > 1:
        lines.extend(["", "Wortzerlegung:"])
        if entry.decomposition:
            for part in entry.decomposition:
                meaning = part.meaning or "Bedeutung nicht verfügbar"
                char = _traditional_part_char(entry, part.char) if traditional_mode else part.char
                lines.append(f"- {char}: {meaning}")
        else:
            lines.append("- Keine Zerlegung verfügbar.")
    if related_groups is not None:
        lines.extend(["", "Wörter mit gleichen Zeichen:"])
        if related_groups:
            lines.append("HSK\tWort\tPinyin\tÜbersetzung")
            for _, _, group in related_groups:
                for other in group:
                    translation = other.translations[0] if other.translations else ""
                    word = other.traditional if traditional_mode else other.simplified
                    lines.append(
                        f"{hsk_label(other.hsk_level)}\t{word}\t{other.pinyin}\t{translation}"
                    )
        else:
            lines.append("- Keine weiteren Wörter mit gleichen Zeichen.")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="woerterbuch",
        description=(
            "Suche chinesische Wörter mit Pinyin, Wortart, Übersetzungen und Wortzerlegung."
        ),
    )
    parser.add_argument(
        "word",
        nargs="?",
        help="Chinesisches Wort, traditionelles Zeichen oder Pinyin",
    )
    parser.add_argument(
        "--data",
        type=Path,
        default=DEFAULT_DATA_PATH,
        help="Pfad zur JSON-Wörterbuchdatei",
    )
    parser.add_argument(
        "--gui",
        action="store_true",
        help="Grafische Oberfläche starten",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.gui:
        from .gui import main as gui_main

        return gui_main()
    if not args.word:
        parser.error("Bitte gib ein Wort ein oder nutze --gui.")
    try:
        dictionary = Dictionary.from_file(args.data)
    except (OSError, ValueError) as error:
        print(f"Fehler: {error}", file=sys.stderr)
        return 1
    entry = dictionary.lookup(args.word)
    if entry is None:
        print(f"Kein Eintrag für '{args.word}' gefunden.", file=sys.stderr)
        print(
            f"Die Datenbank enthält {len(dictionary)} Wörter. "
            "Ergänze die JSON-Datei um weitere Einträge.",
            file=sys.stderr,
        )
        return 1
    print(format_entry(entry, dictionary.related_groups(entry)))
    return 0
