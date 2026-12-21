# Chinesisch-deutsches Wörterbuch

Ein lokales Kommandozeilenprogramm für chinesische Wörter mit Pinyin, deutschen Übersetzungen, Verwendungshinweisen, ähnlichen Begriffen und Etymologie.

## Funktionen

- Vollständige HSK-3.0-Datenbank mit 10.898 Einträgen
- HSK-Stufen 1–6 sowie das gemeinsame Vokabularband 7–9
- Suche nach vereinfachter oder traditioneller chinesischer Schrift
- Suche nach Pinyin, unabhängig von Groß- und Kleinschreibung
- HSK-Stufe in der Ausgabe
- Deutsche Übersetzungen und Hinweise zur Verwendung
- Ähnliche chinesische Begriffe und Etymologie
- Maschinell ergänzte oder übersetzte Felder sind pro Eintrag gekennzeichnet
- Lokaler Betrieb ohne API-Schlüssel oder externe Dienste zur Laufzeit

## Datenbank

Die Datenbank liegt in `data/words.json`. Quellen, Lizenzen und Qualitätshinweise stehen in [data/SOURCES.md](data/SOURCES.md); der Lizenztext befindet sich in `data/LICENSE`.

Maschinell ergänzte Felder können Fehler enthalten und sollten fachlich geprüft werden. Leere Listen bei `similar` bedeuten, dass kein ausreichend sicherer ähnlich bedeutender Begriff gefunden wurde.

## Voraussetzungen

Python 3.10 oder neuer. Es werden keine zusätzlichen Python-Pakete benötigt.

## Grafische Oberfläche

Die grafische Oberfläche startet mit:

```bash
python -m woerterbuch --gui
```

Alternativ:

```bash
python -m woerterbuch.gui
```

Sie verwendet tkinter, das bei Python auf Windows normalerweise enthalten ist. Unter Linux kann das Paket `python3-tk` benötigt werden.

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
- `hsk_level`: optional, zum Beispiel `1` oder `7-9`
- `translations`: Liste deutscher Übersetzungen
- `usage`: Liste mit Verwendungshinweisen
- `similar`: Liste von Objekten mit `word`, `pinyin` und `note`
- `etymology`: Erklärung der Wortherkunft
- `generated_fields`: optional, Liste der maschinell ergänzten Felder

Listen dürfen leer sein. Vereinfachte Einträge müssen innerhalb der Datenbank eindeutig sein; Pinyin kann bei mehreren Wörtern vorkommen.

## Tests

```bash
python -m unittest discover -s tests -v
```

## Projektstruktur

- `woerterbuch/`: Python-Paket, Kommandozeilenprogramm und grafische Oberfläche
- `data/words.json`: vollständige HSK-3.0-Wörterbuchdaten
- `data/SOURCES.md`: Quellen und Qualitätshinweise
- `data/LICENSE`: Lizenztext der kompilierten Datenbank
- `tests/`: Tests für Datenbank und Kommandozeilenprogramm
