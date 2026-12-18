\# Lagerverwaltung der Abteilung Süßwaren und Snacks



Dieses Projekt ist eine grafische \*\*Produkt- und Lagerverwaltung\*\* für die Abteilung \*\*Süßwaren und Snacks\*\* eines Supermarkts. Es ist mit \*\*Python\*\* und \*\*PySide6\*\* (Qt) umgesetzt und nach dem \*\*MVC-Prinzip\*\* in Model, View und Controller aufgeteilt.



\## Projektbeschreibung



In der Lagerverwaltung werden alle Produkte der Abteilung mit \*\*ID\*\*, \*\*Name\*\*, \*\*Kategorie\*\*, \*\*Preis\*\* (in Euro) und \*\*Bestand\*\* (in Stück) verwaltet. Die Daten werden in einer \*\*SQLite-Datenbank\*\* (lager.db) gespeichert und sind nach einem Neustart wieder vorhanden.



Die Anwendung zeigt alle Produkte in einer Tabelle. Der Benutzer kann Produkte anlegen, bearbeiten und löschen, Waren ein- und auslagern und den Bestandsverlauf eines Produkts als Diagramm ansehen. Ungültige Eingaben werden verhindert, und der Bestand kann nie unter 0 fallen. Produkte mit Bestand 0 werden rot markiert.



\## Funktionen



\- Anzeige aller Produkte in einer Tabelle

\- Sortieren per Klick auf einen Spaltenkopf

\- Suche nach Name oder ID

\- Filter nach Kategorie

\- Neues Produkt anlegen

\- Produkt bearbeiten

\- Produkt löschen mit Sicherheitsfrage

\- Waren einlagern und auslagern

\- Bestand kann nie unter 0 fallen

\- Rote Markierung und Warnung bei Bestand 0

\- Diagramm mit dem Bestandsverlauf pro Produkt

\- Dauerhafte Speicherung in einer SQLite-Datenbank

\- 36 Beispielprodukte zum Ausprobieren



\## Bedienung



Nach dem Start erscheint die Seite \*\*Produkte\*\* mit der Tabelle aller Produkte. Mit den Buttons \*\*Produkte\*\* und \*\*Diagramme\*\* oben wechselt man zwischen den beiden Seiten.



In der \*\*Suchleiste\*\* ganz oben kann nach einem Produktnamen oder einer ID gesucht werden. Die Tabelle zeigt sofort nur noch passende Produkte. Groß- und Kleinschreibung ist egal.



Über das \*\*Kategorie-Menü\*\* werden nur Produkte einer Kategorie angezeigt, zum Beispiel nur Snacks. Rechts daneben zeigt der \*\*Zähler\*\*, wie viele Produkte den Bestand 0 haben.



Mit einem Klick auf einen \*\*Spaltenkopf\*\* wird die Tabelle nach dieser Spalte sortiert. Ein zweiter Klick dreht die Reihenfolge um.



Mit dem \*\*➕ Neues Produkt-Button\*\* öffnet sich ein Formular, in dem Name, Kategorie, Preis und Bestand eingegeben werden. Die ID wird automatisch vergeben. Ist eine Eingabe falsch, wird das Feld rot umrandet und darunter steht, was zu ändern ist.



Mit dem \*\*✏️ Bearbeiten-Button\*\* kann das ausgewählte Produkt im selben Formular geändert werden.



Mit dem \*\*🗑️ Löschen-Button\*\* wird das ausgewählte Produkt nach einer Sicherheitsfrage gelöscht.



Zum Ändern des Bestands wählt man ein Produkt in der Tabelle aus und gibt im Feld \*\*Menge\*\* eine Zahl ein. Mit \*\*Einlagern (+)\*\* wird die Menge zum Bestand dazugezählt, mit \*\*Auslagern (−)\*\* abgezogen. Ist die Menge größer als der Bestand, wird der Auslagern-Button gesperrt und ein Hinweis angezeigt.



Auf der Seite \*\*Diagramme\*\* wird der \*\*Bestandsverlauf\*\* eines Produkts angezeigt. Das Produkt wählt man oben im Auswahlfeld (man kann auch tippen, um zu suchen) oder durch einen Klick in der Tabelle.



\## Ausführen des Projekts



Das Projekt kann direkt in einer Entwicklungsumgebung wie \*\*PyCharm\*\* oder \*\*Visual Studio Code\*\* geöffnet werden. Dafür wird die Datei \*\*\[main.py]\*\* ausgeführt.



Benötigt wird Python \*\*\[3.11]\*\* oder neuer. Zuerst werden die Pakete aus der requirements.txt installiert:



\*\*Windows:\*\*



```

python -m venv .venv

.venv\\Scripts\\activate

pip install -r requirements.txt

python main.py

```



\*\*macOS / Linux:\*\*



```

python3 -m venv .venv

source .venv/bin/activate

pip install -r requirements.txt

python3 main.py

```



Nach dem Start öffnet sich das Fenster mit der Produkttabelle und den Buttons. Die Datenbank lager.db ist schon mit Beispieldaten gefüllt.



Die automatischen Tests werden mit diesem Befehl gestartet:



```

python -m pytest

```



\## Autoren



\[Name] – Model und Datenbank



Michael Strohmayer – View



\[Name] – Controller



