from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Sequence

from .dictionary import DEFAULT_DATA_PATH, Dictionary, Entry


def format_entry(entry: Entry) -> str:
    lines = [
        f"{entry.simplified} ({entry.pinyin})",
        f"Traditionell: {entry.traditional}",
        "",
        "Deutsche Übersetzungen:",
    ]
    lines.extend(f"- {translation}" for translation in entry.translations)
    lines.extend(["", "Besonderheiten der Verwendung:"])
    lines.extend(f"- {note}" for note in entry.usage)
    lines.extend(["", "Chinesische Begriffe mit ähnlicher Bedeutung:"])
    if entry.similar:
        lines.extend(
            f"- {item.word} ({item.pinyin}): {item.note}"
            for item in entry.similar
        )
    else:
        lines.append("- Keine weiteren Einträge vorhanden.")
    lines.extend(["", "Etymologie:", f"- {entry.etymology}"])
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="woerterbuch",
        description=(
            "Suche chinesische Wörter mit Pinyin, deutschen Übersetzungen und Etymologie."
        ),
    )
    parser.add_argument(
        "word",
        help="Chinesisches Wort, traditionelles Zeichen oder Pinyin",
    )
    parser.add_argument(
        "--data",
        type=Path,
        default=DEFAULT_DATA_PATH,
        help="Pfad zur JSON-Wörterbuchdatei",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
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
    print(format_entry(entry))
    return 0
