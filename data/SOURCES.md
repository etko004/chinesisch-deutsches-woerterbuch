# Datenquellen und Lizenzen

Die Datenbank `words.json` enthält 10.898 HSK-3.0-Einträge plus einen Zusatz-Eintrag für `柏林`. Die Stufen 7–9 teilen sich in der offiziellen Liste ein gemeinsames Vokabularband.

## Quellen

- **HSK-3.0-Wortliste**: [bezlant/hsk-3-vocabulary](https://github.com/bezlant/hsk-3-vocabulary), basierend auf dem HSK-Prüfungsoutline von November 2025. Lizenz: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
- **HanDeDict**: [gugray/HanDeDict](https://github.com/gugray/HanDeDict) und [handedict.zydeo.net](https://handedict.zydeo.net/). Deutsche Bedeutungen, Wortartangaben, Beispielsätze und Einzelzeichenbedeutungen für die Wortzerlegung. Lizenz: [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).
- **Maschinelle Übersetzungen**: Google Translate. Diese Felder sind pro Eintrag in `generated_fields` gekennzeichnet.
- **Manuell gepflegte Einträge**: acht Einträge wurden aus der ursprünglichen Projektfassung übernommen; `柏林` wurde als zusätzlicher Eintrag ergänzt.

## Lizenz der kompilierten Datenbank

Die kompilierte Datenbank steht unter [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/); der Lizenztext liegt in `data/LICENSE`. Die Quellmaterialien bleiben unter ihren jeweiligen Lizenzen. Bei Weiterverwendung sind die oben genannten Quellen und Urheber zu nennen.

## Qualitätshinweis

Maschinell ergänzte oder übersetzte Felder können Fehler enthalten und sollten fachlich geprüft werden. Generische Beispielsätze mit `我学…` sind als maschinell ergänzt gekennzeichnet. Bei fehlender Wortart oder fehlender Einzelzeichenbedeutung wird dies in der Ausgabe kenntlich gemacht.
