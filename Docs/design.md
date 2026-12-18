# Softwaredesign – Teil View (Michael Strohmayer)

Dieses Dokument beschreibt nur meinen Teil der Lagerverwaltung „S-Waren“, die Oberfläche (View). Sie besteht aus den Dateien ui.py, style.qss und pfeil.png und ist mit PySide6 und matplotlib umgesetzt.

## Aufgabe der View im MVC

Die View baut das Fenster und zeigt die Daten an. Sie entscheidet nicht, was fachlich passiert. Klickt der Benutzer auf einen Button, meldet die View das über die Qt-Signale ihrer Bedienelemente, und der Controller entscheidet, was gemacht wird. Die View greift nie selbst auf die Datenbank zu.

## Aufbau

Die Klasse MainWindow ist das Hauptfenster mit der Suchleiste, den Buttons „Produkte“ und „Diagramme“ zum Umschalten der Seiten, der Tabelle, den Buttons für Neu, Bearbeiten und Löschen und dem Mengenfeld zum Ein- und Auslagern.

Das ProduktTabellenModel übersetzt die Produktliste in Zeilen und Spalten für die Tabelle und färbt Zeilen mit Bestand 0 rot. Der ProduktFilter liegt zwischen Model und Tabelle und filtert nach Suchtext (Name oder ID, Groß- und Kleinschreibung egal) und nach Kategorie. Außerdem sortiert er, wenn man auf einen Spaltenkopf klickt.

Das DiagrammWidget zeigt mit matplotlib den Bestandsverlauf für ein Produkt. Das Produkt wählt man in einer Auswahlliste oder durch einen Klick in der Tabelle.

Der ProduktDialog ist das Formular zum Anlegen und Bearbeiten. Er prüft die Eingaben, bevor er sich schließt. Das ID-Feld ist gesperrt, weil die Datenbank die ID vergibt.

Die Datei style.qss legt das Aussehen fest, also Farben, Schriften, Buttons und die roten Fehlerrahmen. Die Datei pfeil.png ist der Pfeil in den Auswahllisten.

## Schnittstelle zum Controller

Der Controller hängt mit set_model das Tabellen-Model an die Tabelle und übergibt mit set_kategorien die Kategorien für den Filter. Mit zeige_auswahl zeigt die View das ausgewählte Produkt an, ohne Auswahl sind die Buttons gesperrt. Mit menge_text und menge_leeren liest und leert der Controller das Mengenfeld. Mit zeige_zaehler und diagramme_aktualisieren werden der Zähler für Bestand 0 und das Diagramm neu gezeichnet.

Mit frage_neues_produkt und frage_produkt_bearbeiten öffnet die View das Formular und gibt die Eingaben als Texte zurück, oder None bei Abbruch. Mit bestaetige_loeschen fragt sie nach, ob wirklich gelöscht werden soll. Mit zeige_fehler zeigt sie Fehlermeldungen an.

Nach jeder Änderung muss der Controller neu_laden des Tabellen-Models mit der neuen Produktliste aufrufen, damit Tabelle, Zähler und Diagramm aktuell sind. Das passt zum Observer-Muster im Model, bei dem der Controller als Beobachter angemeldet ist.

## Rückmeldungen an den Benutzer

Zeilen mit Bestand 0 sind rot, und oben steht ein Zähler wie „⚠ 3 Produkte mit Bestand 0“. Findet die Suche nichts, erscheint ein Hinweis unter der Tabelle. Im Formular werden falsche Felder rot umrandet und die Fehler darunter aufgelistet. Ist die Menge zum Auslagern größer als der Bestand, wird der Auslagern-Button gesperrt und ein Hinweis angezeigt.

## Abweichungen von der Planung

Statt Diagrammen nach Kategorien gibt es einen Bestandsverlauf pro Produkt. Der Mindestbestand wurde entfernt, gewarnt wird nur bei Bestand 0. Die Übersicht-Seite wurde entfernt.

## Einschränkungen

Weil keine Lagerbewegungen gespeichert werden, beginnt der Bestandsverlauf bei jedem Programmstart neu. Kleine Auswertungen wie das Zählen der Produkte mit Bestand 0 stehen in der View. Sauberer wäre es, wenn das Model diese Werte liefern würde.


