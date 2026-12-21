# Chinesisch-deutsches Wörterbuch

Ein lokales Programm für chinesische Wörter mit Pinyin, Wortart, HSK-Level, deutschen Übersetzungen, Zeichenzerlegung und Beispielsätzen.

## Funktionen

- Vollständige HSK-3.0-Datenbank mit 10.898 Einträgen
- HSK-Stufen 1–6 sowie das gemeinsame Vokabularband 7–9
- Grafische Oberfläche und Kommandozeilenprogramm
- Suche nach vereinfachter oder traditioneller chinesischer Schrift
- Suche nach Pinyin, unabhängig von Groß- und Kleinschreibung
- Wortart und HSK-Level in der Ausgabe
- Deutsche Übersetzungen
- Wortzerlegung mit der Bedeutung der einzelnen Zeichen
- Bis zu drei Beispielsätze pro Eintrag
- Maschinell ergänzte oder übersetzte Felder sind pro Eintrag gekennzeichnet

## Datenbank

Die Datenbank liegt in `data/words.json`. Quellen und Lizenzen stehen in [data/SOURCES.md](data/SOURCES.md); der Lizenztext befindet sich in `data/LICENSE`.

Maschinell ergänzte Felder können Fehler enthalten und sollten fachlich geprüft werden. Bei fehlender Wortart oder fehlender Zeichenerklärung wird dies in der Ausgabe kenntlich gemacht.

## Voraussetzungen

Python 3.10 oder neuer. Für die grafische Oberfläche wird tkinter benötigt, das bei Python auf Windows normalerweise enthalten ist. Unter Linux kann das Paket `python3-tk` benötigt werden. Es werden keine zusätzlichen Python-Pakete benötigt.

## Grafische Oberfläche

Die grafische Oberfläche startet mit:

```bash
python -m woerterbuch --gui
```

Alternativ:

```bash
python -m woerterbuch.gui
```

## Kommandozeilenprogramm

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
- `part_of_speech`: Liste der Wortarten, zum Beispiel `V`, `N`, `Adj`, `ZEW`, `Pron`, `Part`, `Konj`, `Prep`, `Interj` oder `Chengyu`
- `translations`: Liste deutscher Übersetzungen
- `decomposition`: Liste von Objekten mit `char` und `meaning`
- `examples`: Liste von Objekten mit `chinese` und `german`, höchstens drei Einträge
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
- `tests/`: Tests für Datenbank, Kommandozeilenprogramm und GUI-Parameter
