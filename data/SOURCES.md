# Datenquellen und Lizenzen

Die Datenbank `words.json` enthält 10.898 HSK-3.0-Einträge, den Zusatz-Eintrag `虎鲸`, 149.453 weitere HanDeDict-Einträge (insgesamt 160.352) sowie TOCFL-Stufenangaben für 7.186 Wörter. Die Stufen 7–9 teilen sich in der offiziellen Liste ein gemeinsames Vokabularband.

## Quellen

- **HSK-3.0-Wortliste**: [bezlant/hsk-3-vocabulary](https://github.com/bezlant/hsk-3-vocabulary), basierend auf dem HSK-Prüfungsoutline von November 2025. Lizenz: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
- **HanDeDict**: [gugray/HanDeDict](https://github.com/gugray/HanDeDict) und [handedict.zydeo.net](https://handedict.zydeo.net/). Deutsche Bedeutungen, Wortartangaben und Einzelzeichenbedeutungen für die Wortzerlegung. Lizenz: [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).
- **HanDeDict-Übernahme**: Die aktive Datei `handedict.u8` enthält 161.365 Einträge; ein defekter Datensatz mit Ersatzzeichen wurde ausgelassen. Für bereits vorhandene HSK-Einträge wurden die verfügbaren Bedeutungen über vereinfachte oder traditionelle Schrift und Pinyin abgeglichen. Zusätzlich wurden 149.453 bisher fehlende eindeutige Einträge übernommen; Homographen wurden zusammengeführt. Beispiele und erkennbare Wortart-/Fachmarkierungen wurden aus den Übersetzungen entfernt. Neue Einträge sind intern als `Zusatz` markiert, aber ohne HSK-Label angezeigt; `柏林` und `大海` sind ausdrücklich enthalten. Die manuell korrigierte Bedeutung von `观` wurde beibehalten.
- **TOCFL 2023**: [ivankra/tocfl, `tocfl-202307.csv`](https://github.com/ivankra/tocfl/blob/master/tocfl-202307.csv). Die Stufe wurde ausschließlich über exakte vereinfachte oder traditionelle Wortformen einschließlich der im Quelldatensatz enthaltenen Varianten zugeordnet, nicht über Pinyin. Mehrere Stufen bleiben als kommagetrennte Werte erhalten. Die Numerierung folgt dem Quelldatensatz: `1` = Novice 1, `2` = Novice 2, `3` = A1, `4` = A2, `5` = B1, `6` = B2, `7` = C1–C2. Von 160.352 Einträgen wurden 7.186 zugeordnet; nicht zugeordnete Einträge haben keinen TOCFL-Eintrag. Im Quell-Repository ist keine eindeutige Lizenz ausgewiesen; die TOCFL-Angaben sind daher gesondert mit Quellenangabe gekennzeichnet.
- **Maschinelle Übersetzungen**: Google Translate. Diese Felder sind pro Eintrag in `generated_fields` gekennzeichnet.
- **Manuell gepflegte Einträge**: acht Einträge wurden aus der ursprünglichen Projektfassung übernommen; `虎鲸` wurde als zusätzlicher Eintrag ergänzt. `谁` verwendet die Pinyin-Schreibweise `shéi`.

## Lizenz der kompilierten Datenbank

Die kompilierte Datenbank steht unter [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/); der Lizenztext liegt in `data/LICENSE`. Die Quellmaterialien bleiben unter ihren jeweiligen Lizenzen. Bei Weiterverwendung sind die oben genannten Quellen und Urheber zu nennen.

## Qualitätshinweis

Maschinell ergänzte oder übersetzte Felder können Fehler enthalten und sollten fachlich geprüft werden. Bei fehlender Wortart oder fehlender Einzelzeichenbedeutung wird dies in der Ausgabe kenntlich gemacht.
