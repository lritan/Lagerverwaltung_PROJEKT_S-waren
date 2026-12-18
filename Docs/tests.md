# Tests – Teil Model




# Tests – Teil Controller




# Tests – Teil View (ui.py)
Dieser Teil beschreibt die Tests der Oberfläche. Die automatisierten Tests der Fachregeln gehören zum Model und stehen in [Name der Testdatei], gestartet werden sie mit [pytest]. Die View wurde manuell getestet, weil sich Klicks und Anzeigen in der Oberfläche schlecht automatisieren lassen.

Getestet von Michael Strohmayer am [Datum]. Die View wurde dafür mit eigenen Testdaten gestartet, ohne echtes Model. Darunter waren ein Produkt mit Bestand 0 (Erdnussflips), die Salzstangen mit Bestand 5 und Toblerone mit der ID 10. Gestartet wird die Anwendung mit [python main.py].

## Manuelle GUI-Tests

**G1 Suche:** Ausgangslage ist die volle Tabelle. Ich tippe „gold“ in die Suchleiste. Erwartet wird, dass nur Haribo Goldbären angezeigt wird, egal ob groß oder klein geschrieben. **Tatsächliches Ergebnis:** [selbst durchklicken und eintragen]

**G2 Suche ohne Treffer:** Ich tippe „xyz“ ein. Erwartet werden eine leere Tabelle und der Hinweis „Kein Produkt gefunden für „xyz“.“ **Tatsächliches Ergebnis:** [selbst durchklicken und eintragen]

**G3 Sortieren:** Ich klicke einmal und dann ein zweites Mal auf den Spaltenkopf „Bestand“. Erwartet wird, dass zuerst aufsteigend und dann absteigend sortiert wird, und zwar als Zahlen (5 vor 18). **Tatsächliches Ergebnis:** [selbst durchklicken und eintragen]

**G4 Kategorie-Filter:** Ich wähle die Kategorie „Snacks“ und danach wieder „Alle“. Erwartet wird, dass zuerst nur Snacks und danach wieder alle Produkte angezeigt werden. **Tatsächliches Ergebnis:** [selbst durchklicken und eintragen]

**G5 Warnung bei Bestand 0:** Ausgangslage ist ein Produkt mit Bestand 0. Erwartet werden eine rot hinterlegte Zeile und oben der Zähler „⚠ 1 Produkt mit Bestand 0“. **Tatsächliches Ergebnis:** [selbst durchklicken und eintragen]

**G6 Buttons ohne Auswahl:** Es ist kein Produkt ausgewählt. Erwartet wird, dass Bearbeiten, Löschen, Einlagern und Auslagern gesperrt sind. **Tatsächliches Ergebnis:** [selbst durchklicken und eintragen]

**G7 Ungültige Menge:** Die Salzstangen mit Bestand 5 sind ausgewählt. Ich tippe nacheinander „abc“, „0“ und „7“ ins Mengenfeld. Erwartet wird bei „abc“ und „0“ ein roter Hinweis und beide Buttons gesperrt. Bei „7“ soll nur Auslagern gesperrt sein, mit dem Hinweis, dass nur 5 Stück da sind. **Tatsächliches Ergebnis:** [selbst durchklicken und eintragen]

**G8 Formular mit Fehlern:** Ich klicke auf „Neues Produkt“ und gebe einen leeren Namen, den Preis „abc“ und den Bestand „-1“ ein. Erwartet wird, dass das Formular offen bleibt, die falschen Felder rot umrandet werden und die Fehler darunter stehen. **Tatsächliches Ergebnis:** [selbst durchklicken und eintragen]

**G9 Formular richtig:** Ich gebe den Namen „Test“, den Preis „1,99“ und den Bestand „5“ ein. Erwartet wird, dass sich das Formular schließt und der Preis als „1.99“ weitergegeben wird. Das ID-Feld soll gesperrt sein. **Tatsächliches Ergebnis:** [selbst durchklicken und eintragen]

**G10 Diagramm:** Ich klicke in der Tabelle auf Toblerone und wechsle zu „Diagramme“. Erwartet wird, dass Toblerone schon ausgewählt ist und der Bestand angezeigt wird. Nach dem kompletten Auslagern soll der Verlauf bei 0 enden, mit einem roten Punkt und dem Hinweis „bitte nachbestellen“. **Tatsächliches Ergebnis:** [selbst durchklicken und eintragen]

**G11 Daten nach Neustart:** Ich lagere Salzstangen ein, schließe das Programm und starte es neu. Erwartet wird, dass der neue Bestand noch da ist. **Tatsächliches Ergebnis:** [im fertigen Gesamtstand durchklicken und eintragen]

## Bekannte Einschränkungen der View

Die Prüfungen im Formular und im Mengenfeld helfen nur bei der Bedienung. Die echte Prüfung macht das Model. Der Bestandsverlauf im Diagramm beginnt bei jedem Programmstart neu, weil keine Lagerbewegungen gespeichert werden. Die Tests G1 bis G10 können mit der View allein durchgeführt werden und sollten im Gesamtstand noch einmal kurz durchgeklickt werden.


