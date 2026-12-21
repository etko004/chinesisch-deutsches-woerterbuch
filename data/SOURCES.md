# Datenquellen und Lizenzen

Die Datenbank `words.json` enthält 10.898 Einträge aus der HSK-3.0-Wortliste. Die Stufen 7–9 teilen sich in der offiziellen Liste ein gemeinsames Vokabularband.

## Quellen

- **HSK-3.0-Wortliste**: [bezlant/hsk-3-vocabulary](https://github.com/bezlant/hsk-3-vocabulary), basierend auf dem HSK-Prüfungsoutline von November 2025. Lizenz: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
- **HanDeDict**: [gugray/HanDeDict](https://github.com/gugray/HanDeDict) und [handedict.zydeo.net](https://handedict.zydeo.net/). Deutsche Bedeutungen, Wortartangaben und Beispiele. Lizenz: [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).
- **Wiktionary**: [en.wiktionary.org](https://en.wiktionary.org/). Extrahierte Zeichenerklärungen und Etymologien der chinesischen Zeichen. Lizenz: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/); Urheber sind die Wiktionary-Autoren.
- **Maschinelle Übersetzungen**: Google Translate. Diese Felder sind pro Eintrag in `generated_fields` gekennzeichnet.
- **Manuell gepflegte Starteinträge**: acht Einträge wurden aus der ursprünglichen Projektfassung übernommen.

## Lizenz der kompilierten Datenbank

Die kompilierte Datenbank steht unter [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/); der Lizenztext liegt in `data/LICENSE`. Die Quellmaterialien bleiben unter ihren jeweiligen Lizenzen. Bei Weiterverwendung sind die oben genannten Quellen und Urheber zu nennen.

## Qualitätshinweis

Maschinell ergänzte oder übersetzte Felder können Fehler enthalten und sollten fachlich geprüft werden. Leere Listen bei `similar` bedeuten, dass kein ausreichend sicherer ähnlich bedeutender Begriff gefunden wurde. Fünf Einträge haben keine verfügbare Etymologie und erhalten einen entsprechenden Hinweis.
