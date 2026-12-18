# Changelog
Lena Ritan, 4BHWII

| Datum | Notiz | Referenz |
|---|---|---|
| 01.12.2026 | Repository gelöscht, data_conn/ data.py von letztes Jahr überarbeitet, lager.db erstellt | / |
| 4.12.2026 | ProductFactory angefangen | produkt.py |
| 7.12.2026 | KI hat mir die Fehler Datei vorgeschlagen um besser Fehlermeldungen intepetrieren/ Fehler auffangen, Tabellen Zugriff erstellt| fehler.py / produkt.py / tab_zugriff.py|
| 8.12.2026 | Model: Observer + User Story 1 ; User Story 2 begonnen keine Ahnung, Tabellen Zugriff: Def Löschen für User Story 3 | lager_model.py/ tab_zugriff.py |
| 14.12.2026 |git repository vergessen; OPENPROJECT password falsch eingegeben obwohl ichs mir aufgeschrieben hab AHHHH ; Bisherige Arbeit überarbeitet ; nochmal durchgeschaut (+ gepusht) | / |



Michael Strohmayer, 4BHWII
| Datum | Notiz | Referenz |
|---|---|---|
| 17.12.2026 | View v1 mit erfüllten User Stories ins Repo hochgeladen | ui.py / Commit 77ce957 |
| 17.12.2026 | Style in eigene Datei ausgelagert, Fenster passt sich an, "Tabelle" heißt jetzt "Produkte", Fehlermeldungen im Formular (leerer Name, Preis <= 0, negativer Bestand), Mindestbestand raus und Warnung bei Bestand 0, nur noch Verlaufsdiagramm, Kategorien auf Snacks + Süßwaren | ui.py / style.qss / Commit a22ed3f |
| 17.12.2026 | Code kommentiert damit Model und Controller die Schnittstellen der View verstehen | ui.py / Commit 9e37dab |
| 18.12.2026 | ID-Feld bei "Neues Produkt" gesperrt weil DB die ID selbst vergibt | ui.py / Commit 58836ea |
| 18.12.2026 | Pfeil-Grafik für die Dropdowns hinzugefügt (wird in style.qss geladen) | pfeil.png / Commit 0858069 |
| 18.12.2026 | Markdown-Dateien für die Doku angelegt | docs/ / Commit 8600c02 |




Timon Novak, 4BHWII
| Datum | Notiz | Referenz |
|---|---|---|
| 14.12.2026 | Controller User Stories: Produkt anlegen/bearbeiten, Bestand buchen, Suche/Filter, Auswertung, Start/Beenden + Tests ohne GUI mit einer Fake-View | controller.py / test_controller.py |
| 15.12.2026 | Erster durchgängiger Ablauf (Prototyp) mit der View: Auslagern-Model-DB-Tabelle  (main.py zum Starten) | controller.py / main.py |
| 18.12.2026 | Controller an das aktualisieertes Model angepasst: Observer vom Model (add_observer) statt selbst neu laden, Model-Methoden produkt_anlegen / produkt_bearbeiten / produkt_löschen / bestand_aendern, ProduktNichtGefundenError -> zeige_produkt_nicht_vorhanden zu fehler.py addiert | Controller_Novak/controller.py |
| 18.12.2026 | Controller an die neue View angepasst: kein Mindestbestand mehr, Suche und Kategorie über den ProduktFilter der View, Zähler und Verlaufsdiagramm nach jeder Änderung aktualisieren | Controller_Novak/controller.py |
| 18.12.2026 | main.py im Hauptordner: setzt die Pfade zu Model/View/Controller, öffnet immer Model_Ritan/lager.db, schließt die DB beim Beenden | main.py |
