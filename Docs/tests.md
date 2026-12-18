# Tests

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
