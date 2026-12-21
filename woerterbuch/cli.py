from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Sequence

from .dictionary import DEFAULT_DATA_PATH, Dictionary, Entry


def format_entry(entry: Entry) -> str:
    level = ""
    if entry.hsk_level:
        level = f" — HSK {entry.hsk_level.replace('-', '–')}"
    lines = [
        f"{entry.simplified} ({entry.pinyin}){level}",
        f"Traditionell: {entry.traditional}",
        "",
        "Wortart:",
    ]
    if entry.part_of_speech:
        lines.append("- " + ", ".join(entry.part_of_speech))
    else:
        lines.append("- Keine Wortart verfügbar.")
    lines.extend(["", "Deutsche Übersetzungen:"])
    if entry.translations:
        lines.extend(f"- {translation}" for translation in entry.translations)
    else:
        lines.append("- Keine deutsche Übersetzung verfügbar.")
    lines.extend(["", "Wortzerlegung:"])
    if entry.decomposition:
        for part in entry.decomposition:
            meaning = part.meaning or "Bedeutung nicht verfügbar"
            lines.append(f"- {part.char}: {meaning}")
    else:
        lines.append("- Keine Zerlegung verfügbar.")
    lines.extend(["", "Beispielsätze:"])
    if entry.examples:
        lines.extend(
            f"- {example.chinese} — {example.german}"
            for example in entry.examples
        )
    else:
        lines.append("- Keine Beispielsätze verfügbar.")
    if entry.generated_fields:
        labels = {
            "translations": "deutsche Übersetzungen",
            "part_of_speech": "Wortart",
            "decomposition": "Zeichenzerlegung",
            "examples": "Beispielsätze",
        }
        generated = ", ".join(
            labels.get(field, field) for field in entry.generated_fields
        )
        lines.extend([
            "",
            f"Hinweis: Maschinell ergänzt oder übersetzt: {generated}. Bitte fachlich prüfen.",
        ])
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="woerterbuch",
        description=(
            "Suche chinesische Wörter mit Pinyin, Wortart, deutscher Bedeutung und Beispielen."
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
    print(format_entry(entry))
    return 0
