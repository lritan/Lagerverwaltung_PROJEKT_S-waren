# Retrospective

## Soll-Ist-Vergleich

### Ivana Ritan

[Text]

### Timon Novak

Geplant waren fünf Controller-User-Stories: Produkte anlegen und bearbeiten, Bestand ein- und auslagern, Suche und Kategorie-Filter, eine Bestandsauswertung und das sichere Starten und Beenden der Anwendung. Umgesetzt sind:
- Anlegen
- Bearbeiten + zusätzlich Löschen über die Dialoge der View
- Ein- und Auslagern mit Prüfung der Menge
- Suche und Kategorie-Filter: sowie Starten und Beenden mit definiertem Zustand bei einem Ladefehler. 

Dazu gibt es `main.py`, die View, Model und Controller zusammensteckt, und 38 automatische Tests mit pytest, die ohne Fenster laufen. Von den geplanten Mustern nutzt der Controller den Observer aus dem Model: Er meldet sich mit `add_observer` an und lädt nach jeder Änderung die Anzeige neu. Die ProductFactory steckt wie geplant im Model.

### Michael Strohmayer

Geplant war eine Oberfläche für alle sechs User Stories: Suche, Tabelle mit Sortierung, Kategorie-Filter, Diagramme nach Kategorien, Ein- und Auslagern und eine Warnung bei niedrigem Bestand. Umgesetzt sind Suche, Tabelle, Filter, Ein- und Auslagern sowie Anlegen, Bearbeiten und Löschen über ein Formular. Dazu kommt eine eigene Datei `style.qss` für das Aussehen.

## Wesentliche Abweichungen

### Ivana Ritan

[Text]

### Timon Novak

Die Auswertung ist nicht so umgesetzt wie geplant. Das Model hat keine eigene Auswertungsmethode, den Zähler für Produkte mit Bestand 0 und das Verlaufsdiagramm berechnet die View. 
Der Controller sagt der View nur, wann sie neu zeichnen soll. Auch die Suche läuft anders als in der User Story: Suchtext und Kategorie gehen an den `ProduktFilter` der View und nicht an das Model, weil die View für Zähler, Diagramm und den Hinweis „Kein Produkt gefunden“ immer die ganze Produktliste braucht. Der Mindestbestand ist weggefallen, weil die View nur noch bei Bestand 0 warnt. Den Controller musste ich zweimal größer umbauen: Zuerst habe ich ihn mit einem eigenen Platzhalter-Model geschrieben, weil es die eigentliche Model Dateien noch nicht gab. Die geplanten wöchentlichen Sprints haben wir nicht wirklich umgesetzt.

### Michael Strohmayer

Die Diagramme nach Kategorien wurden durch einen Bestandsverlauf für ein einzelnes Produkt ersetzt. Der Mindestbestand wurde entfernt, gewarnt wird nur noch bei Bestand 0. Die Übersicht-Seite gibt es nicht mehr. Das ID-Feld im Formular ist gesperrt, weil die Datenbank die ID selbst vergibt. Ein Teil der Arbeit an der View ist erst kurz vor der Abgabe ins Repository gekommen.

## Zusammenarbeit

### Ivana Ritan

[Text]

### Timon Novak

Das größte Problem war, dass wir die Schnittstellen zwischen Model, View und Controller nicht früh genug schriftlich festgelegt haben. Ich habe am Controller gearbeitet, bevor es Model und View im Repository gab, und musste deshalb raten, wie die Methoden heißen. Gut funktioniert hat, dass die View ihre „Anschlüsse“ für den Controller kommentiert hat, dadurch war die Anpassung am Ende schnell erledigt.

### Michael Strohmayer

Beim nächsten Projekt würde ich mehr auf die Kommunikation im Team achten und Aufgaben besser absprechen.

## Verbesserungen für das nächste Projekt

### Ivana Ritan

[Text]

### Timon Novak

Beim nächsten Projekt würde ich in der ersten Woche zusammen mit Model und View die Schnittstellen in `docs/design.md` festhalten: Methodennamen/Parameter/Rückgaben/Fehler.

### Michael Strohmayer

Beim nächsten Projekt möchte ich meine Commits früher und in kleineren Schritten machen, statt alles auf einmal hochzuladen. Außerdem möchte ich besser dokumentieren, wann ich was genau gemacht habe.

## Mein Lernen

### Ivana Ritan

[Text]

### Timon Novak

Ich war für den Controller zuständig. Gelernt habe ich vor allem, wie der Controller Model und View verbindet, ohne dass die beiden sich kennen.

 Die View bietet nur Methoden zum Anzeigen an, und der Controller verbindet die Buttons mit `clicked.connect` selbst. Schwierig war die Auswahl in der Tabelle, weil die Tabelle sortiert und gefiltert ist. Mit `mapToSource` und `mapFromSource` rechnet man zwischen der Zeile auf dem Bildschirm und der Zeile in der Produktliste um. 

Beim Programmieren habe ich KI als Unterstützung verwendet. Wichtig dabei ist es aber trotzdem sich jeden Code genau anzuschauen und zu verstehen was man da eventuell im (eigentlichen) Code übernimmt.

### Michael Strohmayer

Ich war für die Oberfläche zuständig. Am meisten gelernt habe ich, wie man in PySide6 eine Tabelle an Daten anbindet, nämlich mit einem eigenen Tabellen-Model und einem Filter für Suche, Kategorie und Sortierung, statt die Tabelle Zeile für Zeile selbst zu füllen. Außerdem habe ich gelernt, ein matplotlib-Diagramm in ein Qt-Fenster einzubauen.
