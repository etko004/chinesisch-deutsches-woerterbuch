# Chinesisch-deutsches Wörterbuch

Ein lokales Kommandozeilenprogramm für chinesische Wörter mit Pinyin, deutschen Übersetzungen, Verwendungshinweisen, ähnlichen Begriffen und Etymologie.

## Funktionen

- Suche nach vereinfachter oder traditioneller chinesischer Schrift
- Suche nach Pinyin, unabhängig von Groß- und Kleinschreibung
- Deutsche Übersetzungen und Hinweise zur Verwendung
- Ähnliche chinesische Begriffe und Etymologie
- Lokale JSON-Datenbank ohne API-Schlüssel oder externe Dienste

Die mitgelieferte Datenbank enthält einen kleinen Startbestand von acht Wörtern. Weitere Einträge können direkt in `data/words.json` ergänzt werden.

## Voraussetzungen

Python 3.10 oder neuer. Es werden keine zusätzlichen Python-Pakete benötigt.

## Verwendung

Vom Repository-Verzeichnis aus:

```bash
python -m woerterbuch "你好"
```

Auch traditionelle Schrift und Pinyin funktionieren:

```bash
python -m woerterbuch "謝謝"
python -m woerterbuch "Nǐ Hǎo"
```

Eine andere Wörterbuchdatei kann optional angegeben werden:

```bash
python -m woerterbuch "水" --data data/words.json
```

## Eigene Wörter hinzufügen

Öffne `data/words.json` und füge der Liste `words` ein Objekt mit diesen Feldern hinzu:

- `simplified`: vereinfachte chinesische Schrift
- `traditional`: traditionelle chinesische Schrift
- `pinyin`: Pinyin mit Tonzeichen
- `translations`: nicht leere Liste deutscher Übersetzungen
- `usage`: nicht leere Liste mit Verwendungshinweisen
- `similar`: nicht leere Liste von Objekten mit `word`, `pinyin` und `note`
- `etymology`: Erklärung der Wortherkunft

Suchbegriffe dürfen innerhalb der Datenbank nicht doppelt für verschiedene Einträge verwendet werden.

## Tests

```bash
python -m unittest discover -s tests -v
```

## Projektstruktur

- `woerterbuch/`: Python-Paket und Kommandozeilenprogramm
- `data/words.json`: erweiterbare Wörterbuchdaten
- `tests/`: Tests für Datenbank und Kommandozeilenprogramm
