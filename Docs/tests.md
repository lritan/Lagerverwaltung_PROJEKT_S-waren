# Tests


## View (Michael Strohmayer)

Start im Hauptordner:

```
python -m pytest
```

Die Tests liegen in `View_Strohmayer/test_view.py` und laufen ohne Fenster. Sie brauchen kein Model, keinen Controller und keine Datenbank, sondern verwenden eigene Testprodukte mit denselben Feldern wie das Product aus dem Model.

Geprüft wird unter anderem:

- Tabelle zeigt alle Produkte, Zeilen mit Bestand 0 sind rot
- `neu_laden` übernimmt eine neue Produktliste
- Suche nach Name (Groß/Klein egal) und nach ID, Hinweis bei keinem Treffer
- Kategorie-Filter und Sortieren nach Bestand als Zahl
- Zähler „⚠ 1 Produkt mit Bestand 0“, Buttons ohne Auswahl gesperrt
- Menge „abc“, „0“, mehr als Bestand: Buttons gesperrt, Bestand fällt nie unter 0
- Formular: leerer Name, Preis als Text oder 0, negativer Bestand: Fehler, Formular bleibt offen
- Preis mit Komma (`1,99` wird `1.99`), ID-Feld gesperrt
- Diagramm merkt sich den Verlauf und warnt bei Bestand 0

Ergebnis: 19 von 19 Tests bestanden.

### Manuelle Tests (GUI)

| Nr. | Ausgangssituation | Durchführung | Erwartet | Tatsächlich |
|---|---|---|---|---|
| V1 | Programm gestartet | „gold“ in die Suchleiste tippen | Nur Haribo Goldbären wird angezeigt | Nur Haribo Goldbären angezeigt |
| V2 | Programm gestartet | Zweimal auf Spaltenkopf „Bestand“ klicken | Erst aufsteigend, dann absteigend, als Zahl sortiert | 0, 5, 12 … 40, dann umgekehrt |
| V3 | Salzstangen mit Bestand 5 ausgewählt | Menge 7 eingeben | Auslagern-Button gesperrt, Hinweis unter dem Feld | Gesperrt, Hinweis „Es sind nur 5 Stueck da“ |
| V4 | Programm gestartet | „Neues Produkt“, Name leer, Preis „abc“, Bestand -1, Speichern | Formular bleibt offen, Felder rot, Fehler darunter | Formular offen, 3 Felder rot, 3 Fehler angezeigt |
| V5 | Toblerone mit Bestand 12 | In Tabelle anklicken, 12 auslagern, „Diagramme“ öffnen | Verlauf endet bei 0 mit rotem Punkt, Warnung „bitte nachbestellen“ | Verlauf 12 auf 0, roter Punkt, Warnung angezeigt |
| V6 | Programm gestartet | Produkt einlagern, Programm schließen und neu starten | Geänderter Bestand ist noch da | |

## Controller (Timon Novak)

### Automatische Tests

Start im Hauptordner:

```
python -m pytest
```

Die Tests liegen in `Controller_Novak/test_controller.py` und laufen ohne Fenster. Statt der echten View wird eine `FakeView` verwendet, die dieselben Methoden hat und sich nur merkt, was angezeigt werden soll. 

Jeder Test bekommt eine frische Datenbank im Arbeitsspeicher (`:memory:`) mit den 36 Beispielprodukten, die echte `lager.db` wird nicht verändert.

Geprüft wird unter anderem:

- Produkt anlegen und bearbeiten, Preis mit Komma (`1,49`)
- Text statt Zahl, leere Felder, Bestand als Kommazahl:: Meldung, kein Absturz
- Preis 0, negativer Bestand, doppelter Name - Fehlermeldung vom Model
- Formular geht nach einem Fehler mit den alten Eingaben wieder auf
- Einlagern, Auslagern, Auslagern genau auf 0
- Überbuchung (mehr auslagern als da ist) - Bestand bleibt gleich
- Menge 0, negativ, Text, Kommazahl:: vor der Buchung abgelehnt
- Löschen mit und ohne Bestätigung
- Kategorie-Auswahl bleibt nach einer Änderung erhalten
- Observer: auch eine Änderung direkt im Model kommt in der Tabelle an
- Neustart: Daten sind nach `beenden()` und erneutem `starten()` noch da
- Ladefehler: Meldung, leere Tabelle, danach stürzt keine Aktion ab

### Manuelle Tests (GUI)

| Nr. | Ausgangssituation | Durchführung | Erwartet | Tatsächlich |
|---|---|---|---|---|
| C1 | Programm gestartet, Haribo Goldbären hat Bestand 40 | Haribo auswählen, Menge 5, „Auslagern (−)“ | Bestand 35 in Tabelle und Auswahlzeile, Produkt bleibt ausgewählt, Mengenfeld leer | |
| C2 | wie C1 | Menge 999 eingeben | Auslagern-Button gesperrt, Hinweis unter dem Feld | |
| C3 | Programm gestartet | „Neues Produkt“, Name „Duplo“, Preis `0,79`, Bestand 10, Speichern | Duplo erscheint in der Tabelle und ist ausgewählt | |
| C4 | wie C3 | „Neues Produkt“, Name „Twix“ (gibt es schon) | Fehlermeldung, Formular geht mit den Eingaben wieder auf | |
| C5 | Kategorie „Snacks“ gewählt | Ein Snack einlagern | Filter bleibt auf „Snacks“ | |
| C6 | Programm gestartet | Produkt auslagern, Programm schließen und neu starten | geänderter Bestand ist noch da | |

