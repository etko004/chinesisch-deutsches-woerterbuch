# Chinesisch-deutsches Wörterbuch

Ein lokales Programm für chinesische Wörter mit Pinyin, HSK- und TOCFL-Level, deutschen Übersetzungen, Zeichenzerlegung und Wörtern mit gleichen Zeichen.

## Funktionen

- HSK-3.0-Datenbank mit 10.898 Einträgen, dem Zusatz-Eintrag `虎鲸` und 149.453 weiteren HanDeDict-Einträgen (insgesamt 160.352)
- HSK-Stufen 1–6 sowie das gemeinsame Vokabularband 7–9
- Grafische Oberfläche und Kommandozeilenprogramm
- Option **HSK-Listen** und **TOCFL-Listen** zum tabellarischen Anzeigen und Filtern der Vokabeln
- Persistente gespeicherte Vokabeln: In den Listen eine Zeile anklicken und **s** drücken; über den Button **Gespeichert** lassen sich gespeicherte Vokabeln öffnen oder mit **s** entfernen
- Ruhige, hochwertige Oberfläche mit weißen Karten, dezentem Türkis-Akzent und klarer Typografie
- Suche nach vereinfachter oder traditioneller chinesischer Schrift
- Suche nach Pinyin mit oder ohne Tonzeichen
- Automatische Erkennung von Wort, Pinyin oder komplettem Satz direkt in der normalen Suche, mit klickbaren Worten, deutschen Übersetzungen und automatisch gewählter wahrscheinlichster Wortzerlegung
- Zurück-Pfeil links oben und **Strg+Z** oder **v** für die Navigationshistorie; **v** bleibt beim Tippen in einem Eingabefeld ein normales Zeichen. Vorwärts weiterhin über Alt+Rechts oder links wischen
- Automatische, hellblaue Vorschläge unter der Suchzeile, deren Höhe sich an die Anzahl der Treffer anpasst
- Wortart sowie HSK- und TOCFL-Level in der Ausgabe
- Chinesische Zeichen in Microsoft YaHei und drei Punkte größer, Pinyin in Times New Roman und lateinische Texte in Garamond; die Überschrift links oben verwendet Special Elite
- Deutsche Übersetzungen, einschließlich aller verfügbaren HanDeDict-Bedeutungen für sicher zugeordnete Einträge; zusätzliche HanDeDict-Wörter erhalten kein HSK-Label
- Wortzerlegung mit der Bedeutung der einzelnen Zeichen; bei Ein-Zeichen-Wörtern wird diese Sektion ausgelassen
- Rechte, klickbare Related-Tabelle nur mit HSK-Begriffen, mit HSK-Level, Pinyin und Übersetzung, kompakten Spalten, alternierenden hellblauen Zeilen und fett markiertem gemeinsamem Zeichen; HanDeDict-Zusatz Einträge werden dort ausgeblendet
- Maschinell ergänzte Felder bleiben in `generated_fields` dokumentiert, werden aber nicht angezeigt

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

Das Hauptfenster wird beim Start automatisch im Vollbildmodus geöffnet.

Die Beispielbuttons zeigen `奇妙`, `糟糕`, `海` und `虎鲸` und sind nur auf der Startseite sichtbar. Der linke Bereich zeigt den Wörterbucheintrag mit einer Scrollbar, sobald der Inhalt nach unten reicht; die rechte Seite ist beim Programmstart ausgeblendet und wird nach einer Suche mit Related-Wörtern eingeblendet. Sie enthält ausschließlich die scrollbare Related-Tabelle mit den Spalten `HSK`, `Wort`, `Pinyin` und `Übersetzung`. Die Spaltenabstände sind kompakt, jede zweite Datenzeile ist hellblau und das gemeinsame Zeichen ist fett. Ein Klick auf einen Begriff in der rechten Tabelle öffnet dessen Wörterbucheintrag. Die Tabelle zeigt nur HSK-Begriffe der Stufen 1–6 und 7–9. Beide Schriftmodi verwenden dieselbe Related-Vokabelmenge. Die Wortart steht ohne zusätzliches Label `Wortart:` direkt unter dem traditionellen Zeichen. Die HSK- und TOCFL-Level der aktuellen Vokabel erscheinen in einer eigenen Box rechts oben im linken Bereich und werden im Eintragtext nicht doppelt angezeigt. Die linke Überschrift verwendet 23 pt, der übrige linke Text 14 pt.

Die Suchzeile verwendet eine deutlich größere Schrift in einer weißen Suchkarte und akzeptiert ein Wort, Pinyin oder einen kompletten chinesischen Satz. Sie erkennt automatisch, ob eine Eingabe als Wortkarte oder als Satzansicht geöffnet wird: Ein exakter Wörterbucheintrag bleibt eine Wortkarte; mehrere erkannte Wörter, Satzzeichen oder gemischte Texte öffnen die Satzübersetzung. Die Satzansicht zeigt den Originaltext anhand der automatisch gewählten wahrscheinlichsten Wortzerlegung sowie eine Tabelle „Mögliche Worte“ mit Pinyin und deutscher Übersetzung. Bei mehrdeutigen Zerlegungen werden nur relevante Wortkandidaten angezeigt, nicht vollständige alternative Satzzerlegungen oder irrelevante Einzelzeichen. Die wahrscheinlichste Lesart berücksichtigt HSK-/TOCFL-Level als Häufigkeitsschätzung, unbekannte Wörter sowie Wortzahl und Wortlänge. Alle dargestellten Wortkandidaten sind anklickbar; ein Klick öffnet deren normale Wortkarte. Unbekannte chinesische Zeichen werden als nicht im Wörterbuch enthalten gekennzeichnet. Die Zerlegung unterstützt vereinfachte und traditionelle Schrift und verändert Satzzeichen oder unbekannte Texte nicht. Oben links steht der Pfeil **←** für Zurück; **Strg+Z**, **v** und **Alt+Links** gehen ebenfalls zurück. **v** bleibt im Eingabefeld ein normales Texteingabezeichen. Vorwärts ist weiter über **Alt+Rechts** oder einen Links-Wisch erreichbar. Unter der Suchkarte erscheinen hellblaue, etwas kleiner geschriebene Vorschläge beim Tippen als überlagerndes Dropdown, dessen Höhe sich an die Anzahl der Treffer anpasst; Vorschläge werden bei Satz-Eingaben ausgeblendet. Chinesische Schrift und tonloses Pinyin wie `nihao` werden unterstützt. Oben rechts zeigt der Button je nach Modus `简` oder `繁` an und schaltet die gesamte Anzeige um. Links neben dem Titel befindet sich das hochgeladene Orca-Icon in einer dezent gefärbten Kachel. Unter dem Titel wird nur die Eintragszahl angezeigt.

Die Sektion **Online-Wörterbücher** enthält klickbare Links zu LEO, PONS, NAVER und ZDIC. LEO und PONS verwenden ohne Suchbegriff keine Query und nach der Eingabe den URL-kodierten Suchbegriff. Auf der Startseite führen NAVER zu `https://english.dict.naver.com/english-chinese-dictionary/#/main` und ZDIC zu `https://zdic.net`. Nach dem Öffnen einer Vokabel verwenden NAVER und ZDIC deren chinesisches Wort für die jeweilige Suche; ZDIC wählt dabei `/hans/` oder `/hant/` entsprechend dem Schriftmodus.

Über die Buttons **HSK-Listen** und **TOCFL-Listen** rechts oben kannst du die Vokabellisten öffnen. HSK umfasst die Stufen 1–6 und 7–9; TOCFL verwendet die sieben Levels 1–7 (Novice 1, Novice 2, A1, A2, B1, B2 und C1–C2). Die Tabelle zeigt Wort, Pinyin, Wortart und Übersetzung mit alternierenden Zeilen und größeren Zeilenabständen; die Level-Spalte entfällt, da die Auswahl oben bereits den Level zeigt. Du kannst nach Stufe und Wortart filtern; die Listen werden in übersichtlichen Seiten mit 100 Einträgen angezeigt. Seitenpfeile, der Button **Öffnen**, Doppelklick und Return erleichtern die Navigation. **Home**, **End**, **PageUp** und **PageDown** springen innerhalb der sichtbaren Liste; die Pfeiltasten bewegen die Auswahl. Die Liste verwendet dieselbe vereinfachte oder traditionelle Anzeige wie das Hauptfenster. Nicht zugeordnete Wörter erhalten kein TOCFL-Label. In beiden Listen wählt ein Klick die Zeile aus; **s** oder **S** speichert sie beziehungsweise entfernt sie wieder. Gespeicherte Vokabeln sind über den Button **Gespeichert** erreichbar; dort öffnet Doppelklick oder Return den Eintrag, **s** entfernt ihn. Die gespeicherten Vokabeln werden lokal im Benutzerverzeichnis gespeichert und beim nächsten Programmstart wieder geladen. Gespeicherte Vokabeln sind in der HSK-Liste rosa hinterlegt. Die Ansicht „Gespeichert“ zeigt eine Tabelle mit Wort, Pinyin, Wortart und Übersetzung.

Mit **Strg +** (auch **Strg +=** oder Plus auf dem Ziffernblock) und **Strg −** (auch Minus auf dem Ziffernblock) werden die Bereiche unter der Suchzeile größer oder kleiner. Im Fenster **HSK-/TOCFL-Listen** wirken dieselben Tasten auf die Liste. Zusätzlich unterstützt die Anwendung **Strg+Mausrad** und **Strg+Button 4/5** für Trackpad-/Mausrad-Gesten. Ein horizontaler **Zwei-Finger-Wisch nach rechts** auf dem Mauspad geht in der Navigationshistorie einen Schritt zurück; nach links geht es vorwärts. Die Geste wird über die horizontalen Tk-Mausrad-/Touchpad-Events und auf X11 über die Buttons 6/7 erkannt; kurze Wiederholungen innerhalb einer Geste werden auf einen Navigationsschritt begrenzt. Kopfzeile und Suchzeile bleiben unverändert. Die Schriftarten bleiben dabei erhalten: Microsoft YaHei mit drei Punkten Zusatzgröße für chinesische Zeichen, Times New Roman für Pinyin und Garamond für lateinische Texte.

## Desktop-Shortcut unter Windows

1. Aktualisiere das Repository mit `git pull`.
2. Öffne PowerShell im Projektordner und führe aus:

   ```powershell
   .\create-desktop-shortcut.ps1
   ```

3. Auf dem Desktop wird der Shortcut **Chinesisch-deutsches Wörterbuch** mit dem Orcas-Icon aus `assets/orca.ico` erstellt. Ein Doppelklick startet die grafische Oberfläche. Der Shortcut startet bei Bedarf `pythonw.exe` und öffnet keine Python-Konsole.

Falls ein älterer Shortcut Notepad öffnet, lösche ihn und führe das Skript erneut aus.

Alternativ kannst du `start-woerterbuch.bat` manuell als Shortcut auf den Desktop ziehen.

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

Tonloses Pinyin funktioniert ebenfalls:

```bash
python -m woerterbuch "nihao"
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
- `hsk_level`: optional, zum Beispiel `1`, `7-9` oder `Zusatz`
- `tocfl_level`: optional, zum Beispiel `1` bis `7`; mehrere Level werden durch Kommas getrennt, etwa `2,5`
- `part_of_speech`: Liste der Wortarten, zum Beispiel `V`, `N`, `Adj`, `ZEW`, `Pron`, `Part`, `Konj`, `Prep`, `Interj` oder `Chengyu`
- `translations`: Liste deutscher Übersetzungen
- `decomposition`: Liste von Objekten mit `char` und `meaning`
- `generated_fields`: optional, Liste der maschinell ergänzten Felder

Listen dürfen leer sein. Vereinfachte Einträge müssen innerhalb der Datenbank eindeutig sein; Pinyin kann bei mehreren Wörtern vorkommen.

## Tests

```bash
python -m unittest discover -s tests -v
```

## Projektstruktur

- `woerterbuch/`: Python-Paket, Kommandozeilenprogramm und grafische Oberfläche
- `start-woerterbuch.bat` und `create-desktop-shortcut.ps1`: Windows-Start und Desktop-Shortcut
- `assets/orca.ico` und `assets/orca.png`: Orcas-Grafik für Desktop-Shortcut und App-Kopf; `assets/SpecialElite-Regular.ttf` mit Lizenz `assets/SpecialElite-LICENSE.txt`: Titelschrift
- `data/words.json`: vollständige HSK-3.0-Wörterbuchdaten, HanDeDict-Zusatz und TOCFL-Level
- `data/SOURCES.md`: Quellen und Qualitätshinweise
- `data/LICENSE`: Lizenztext der kompilierten Datenbank
- `tests/`: Tests für Datenbank, Kommandozeilenprogramm und GUI-Parameter
