# Datenquellen und Lizenzen

Die Datenbank `words.json` enthält 10.898 HSK-3.0-Einträge plus den Zusatz-Eintrag `虎鲸`. Die Stufen 7–9 teilen sich in der offiziellen Liste ein gemeinsames Vokabularband.

## Quellen

- **HSK-3.0-Wortliste**: [bezlant/hsk-3-vocabulary](https://github.com/bezlant/hsk-3-vocabulary), basierend auf dem HSK-Prüfungsoutline von November 2025. Lizenz: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
- **HanDeDict**: [gugray/HanDeDict](https://github.com/gugray/HanDeDict) und [handedict.zydeo.net](https://handedict.zydeo.net/). Deutsche Bedeutungen, Wortartangaben und Einzelzeichenbedeutungen für die Wortzerlegung. Lizenz: [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).
- **HanDeDict-Übernahme**: Alle verfügbaren Bedeutungen der aktiven Einträge aus `handedict.u8` wurden für 10.138 der 10.899 vorhandenen Wörter über vereinfachte oder traditionelle Schrift und Pinyin abgeglichen. Beispiele und erkennbare Wortart-/Fachmarks wurden entfernt; gültige bestehende Übersetzungen blieben erhalten und wurden ohne Duplikate ergänzt. Für 761 Wörter ohne sicheren HanDeDict-Treffer blieben die bisherigen Übersetzungen unverändert.
- **Maschinelle Übersetzungen**: Google Translate. Diese Felder sind pro Eintrag in `generated_fields` gekennzeichnet.
- **Manuell gepflegte Einträge**: acht Einträge wurden aus der ursprünglichen Projektfassung übernommen; `虎鲸` wurde als zusätzlicher Eintrag ergänzt. `谁` verwendet die Pinyin-Schreibweise `shéi`.

## Lizenz der kompilierten Datenbank

Die kompilierte Datenbank steht unter [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/); der Lizenztext liegt in `data/LICENSE`. Die Quellmaterialien bleiben unter ihren jeweiligen Lizenzen. Bei Weiterverwendung sind die oben genannten Quellen und Urheber zu nennen.

## Qualitätshinweis

Maschinell ergänzte oder übersetzte Felder können Fehler enthalten und sollten fachlich geprüft werden. Bei fehlender Wortart oder fehlender Einzelzeichenbedeutung wird dies in der Ausgabe kenntlich gemacht.
