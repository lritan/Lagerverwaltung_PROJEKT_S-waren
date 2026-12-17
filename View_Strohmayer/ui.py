"""
VIEW OHNE MINDESTBESTAND - Variante von ui.py.
Es gibt nur eine Warnung: wenn der Bestand 0 ist.
 
Die View baut das Fenster und zeigt Daten an. Sie entscheidet NICHT, was
passiert, wenn man klickt - das macht der Controller. Die View bietet dem
Controller dafür "Anschlüsse" an (Methoden wie zeige_fehler, zeige_auswahl ...).
 
In dieser Datei stehen außerdem zwei Hilfsklassen, die Qt für Tabellen braucht:
  - ProduktTabellenModel: übersetzt die Produktliste in Zeilen und Spalten
    (inkl. roter Markierung bei Bestand 0)
  - ProduktFilter: filtert nach Suchtext + Kategorie und sortiert
und das Formular ProduktDialog (Produkt anlegen / bearbeiten).
"""
 
import math
from pathlib import Path

from PySide6.QtCore import Qt, QDir, QAbstractTableModel, QSortFilterProxyModel, QModelIndex
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
                               QPushButton, QLabel, QLineEdit, QStackedWidget, QTableView,
                               QHeaderView, QComboBox, QMessageBox, QDialog,
                               QDialogButtonBox, QFormLayout, QCompleter)
 
import matplotlib
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
 
 
# Aussehen (Farben, Schriften, Buttons ...) steht in style.qss im selben Ordner wie diese Datei
STYLE_DATEI = Path(__file__).parent / "style.qss"

# Farben für die Diagramme. matplotlib kann style.qss nicht lesen, deshalb stehen
# sie hier noch einmal (passend zu den Farben in style.qss).
BLAU = "#2f6fed"
ROT = "#c93c3c"
GRAU = "#cfd6e2"
SCHRIFT = "#1f2937"
SCHRIFT_GRAU = "#6b7280"
matplotlib.rcParams.update({
    "font.family": ["Segoe UI", "DejaVu Sans"],   # zweite Schrift = Ersatz, falls die erste fehlt
    "text.color": SCHRIFT,
    "axes.labelcolor": SCHRIFT_GRAU,
    "axes.edgecolor": GRAU,
    "axes.titleweight": "bold",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "xtick.color": SCHRIFT_GRAU,
    "ytick.color": SCHRIFT_GRAU,
    "legend.edgecolor": GRAU,
})

# Kategorien, die im Formular zur Auswahl stehen
KATEGORIEN = ["Snacks", "Süßwaren"]
ROT_MARKIERUNG = QColor("#fbd5d5")   # Hintergrund für Zeilen mit Bestand 0
 
 
def ist_leer(produkt):
    """True = Bestand ist 0 -> Warnung zeigen und Zeile rot markieren."""
    return produkt.bestand <= 0


# Eingaben umwandeln. None = ungültig (so stürzt bei Text statt Zahl nichts ab)
def als_ganze_zahl(text):
    try:
        return int(text)
    except ValueError:
        return None


def als_preis(text):
    try:
        preis = float(text.replace(",", "."))   # 1,99 und 1.99 sind beide erlaubt
    except ValueError:
        return None
    return preis if math.isfinite(preis) else None


def fehler_markieren(feld, falsch):
    """Roter Rahmen um ein Eingabefeld an/aus (Farbe steht in style.qss)."""
    feld.setProperty("fehler", falsch)
    feld.style().unpolish(feld)
    feld.style().polish(feld)


# Tabellen-Model (Brücke zwischen Produktliste und QTableView)
class ProduktTabellenModel(QAbstractTableModel):
    SPALTEN = ["ID", "Name", "Kategorie", "Bestand", "Preis (€)"]
 
    def __init__(self, produkte):
        super().__init__()
        self.produkte = produkte   # dieselbe Liste wie im LagerModel (keine Kopie)
 
    # Qt fragt: Wie viele Zeilen / Spalten?
    def rowCount(self, parent=QModelIndex()):
        return len(self.produkte)
 
    def columnCount(self, parent=QModelIndex()):
        return len(self.SPALTEN)
 
    # Qt fragt: Was steht in Zelle (zeile, spalte)? Und welche Farbe hat sie?
    def data(self, index, role=Qt.DisplayRole):
        produkt = self.produkte[index.row()]
        spalte = index.column()
 
        if role == Qt.DisplayRole:
            werte = [produkt.id, produkt.name, produkt.kategorie,
                     produkt.bestand,
                     getattr(produkt, "preis", None)]   # leer, falls das Model keinen Preis hat
            # Zahlen bleiben Zahlen (int) -> werden numerisch sortiert (2 vor 10)
            return werte[spalte]
 
        if role == Qt.BackgroundRole and ist_leer(produkt):
            return ROT_MARKIERUNG   # ganze Zeile rot hinterlegen
 
        if role == Qt.TextAlignmentRole and spalte in (0, 3, 4):
            return Qt.AlignRight | Qt.AlignVCenter   # Zahlen rechtsbündig
 
        return None
 
    # Qt fragt: Wie heißen die Spaltenköpfe?
    def headerData(self, abschnitt, richtung, role=Qt.DisplayRole):
        if role == Qt.DisplayRole and richtung == Qt.Horizontal:
            return self.SPALTEN[abschnitt]
        return None
 
    # ---- eigene Hilfsmethoden ----
    def produkt_in_zeile(self, zeile):
        return self.produkte[zeile]
 
    def aktualisieren(self):
        """Sagt der Tabelle: alle Zellen neu zeichnen (z. B. nach Bestandsänderung)."""
        if not self.produkte:
            return
        oben_links = self.index(0, 0)
        unten_rechts = self.index(self.rowCount() - 1, self.columnCount() - 1)
        self.dataChanged.emit(oben_links, unten_rechts)
 
    def neu_laden(self, produkte=None):
        """Nach Anlegen/Löschen aufrufen: Die Anzahl der Zeilen hat sich geändert.
        Optional kann gleich eine neue Produktliste übergeben werden."""
        self.beginResetModel()
        if produkte is not None:
            self.produkte = produkte
        self.endResetModel()
 
 
# Filter + Sortierung (Proxy liegt zwischen Tabellen-Model und Tabelle)
class ProduktFilter(QSortFilterProxyModel):
    def __init__(self):
        super().__init__()
        self.suchtext = ""
        self.kategorie = "Alle"
        self.setDynamicSortFilter(True)   # nach Bestandsänderung automatisch neu sortieren
        self.setSortCaseSensitivity(Qt.CaseInsensitive)   # "kelly" steht bei K, nicht hinter Z
 
    def set_suchtext(self, text):
        self.suchtext = text.strip().lower()   # lower() -> Groß/Klein egal
        self.invalidateFilter()
 
    def set_kategorie(self, kategorie):
        self.kategorie = kategorie
        self.invalidateFilter()
 
    def filterAcceptsRow(self, zeile, parent):
        """Wird für jede Zeile aufgerufen: True = anzeigen, False = ausblenden."""
        produkt = self.sourceModel().produkt_in_zeile(zeile)
 
        # 1) Kategorie-Filter
        if self.kategorie != "Alle" and produkt.kategorie != self.kategorie:
            return False
 
        # 2) Suche nach Name ODER ID, Teilbegriffe erlaubt, leer = alles
        if self.suchtext:
            im_namen = self.suchtext in produkt.name.lower()
            in_id = self.suchtext in str(produkt.id)
            return im_namen or in_id
 
        return True
 
# Diagramm-Bereich (matplotlib im Qt-Fenster)
class DiagrammWidget(QWidget):
    """Zeigt den Bestandsverlauf für EIN Produkt. Oben wählt man das Produkt aus
    (man kann auch tippen, um es zu suchen). Es ist immer ein Produkt ausgewählt.

    Wichtig: Dafür braucht der Controller NICHTS Neues. Die View benutzt nur, was
    sie sowieso schon bekommt:
      - set_model(...)               -> darin steckt die Produktliste der Tabelle
      - diagramme_aktualisieren(...) -> wird nach jeder Änderung aufgerufen
    Den Bestandsverlauf merkt sich die View selbst (siehe _verlauf_merken)."""

    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)

        # Bedienleiste: Produkt auswählen
        leiste = QHBoxLayout()
        leiste.addWidget(QLabel("Produkt:"))
        self.produkt_auswahl = QComboBox()
        self.produkt_auswahl.setEditable(True)   # man kann im Feld tippen und so suchen
        self.produkt_auswahl.setInsertPolicy(QComboBox.NoInsert)   # Getipptes nicht als neuen Eintrag speichern
        self.produkt_auswahl.completer().setFilterMode(Qt.MatchContains)   # "gold" findet "Haribo Goldbären"
        self.produkt_auswahl.completer().setCaseSensitivity(Qt.CaseInsensitive)
        self.produkt_auswahl.completer().setCompletionMode(QCompleter.PopupCompletion)  # Trefferliste beim Tippen
        self.produkt_auswahl.lineEdit().setPlaceholderText("Produkt suchen...")
        leiste.addWidget(self.produkt_auswahl, 1)   # 1 = nimmt den ganzen restlichen Platz
        layout.addLayout(leiste)

        # Kurze Info-Zeile über dem Diagramm (Bestand und Warnung bei 0)
        self.info = QLabel()
        self.info.setObjectName("diagramm_info")   # Name für style.qss
        self.info.setWordWrap(True)   # bei schmalem Fenster in zwei Zeilen umbrechen
        layout.addWidget(self.info)

        # Zeichenfläche
        self.figur = Figure(figsize=(9, 6), dpi=100, layout="constrained")   # passt Abstände automatisch an
        self.leinwand = FigureCanvasQTAgg(self.figur)
        layout.addWidget(self.leinwand, 1)   # 1 = nimmt den ganzen restlichen Platz

        self.produkte = []    # dieselben Produkt-Objekte wie in der Tabelle (keine Kopie)
        self.verlauf = {}     # Produkt-ID -> Liste der Bestände, z. B. {10: [5, 25, 17]}
        self.produkt = None   # gerade gewähltes Produkt
        self.db_bewegungen = None   # Lagerbewegungen aus der DB (None = noch keine bekommen)

        # Umschalten ist reine Darstellung -> darf die View selbst erledigen
        self.produkt_auswahl.currentIndexChanged.connect(self.produkt_gewechselt)
        # Getippter Suchtext ohne Treffer -> wieder den Namen des gewählten Produkts anzeigen
        self.produkt_auswahl.lineEdit().editingFinished.connect(self._suchtext_zuruecksetzen)
        self.zeichnen()

    # ===== Daten bekommen (wird vom MainWindow aufgerufen) =====

    def daten_setzen(self, produkte):
        """Wird nach jeder Änderung aufgerufen. produkte ist die Liste aus der Tabelle."""
        self.produkte = produkte
        self._verlauf_merken()
        self._produktliste_fuellen()
        self.produkt_gewechselt()   # gewähltes Produkt mit neuen Werten zeichnen

    def _verlauf_merken(self):
        """Merkt sich jeden neuen Bestand, den die View angezeigt bekommt.
        So entsteht der Bestandsverlauf, ohne dass Model oder Controller etwas ändern müssen."""
        for p in self.produkte:
            liste = self.verlauf.setdefault(p.id, [])
            if not liste or liste[-1] != p.bestand:
                liste.append(p.bestand)

    def _produktliste_fuellen(self):
        """Dropdown neu füllen. Die bisherige Auswahl bleibt, solange es das Produkt noch gibt.
        Gibt es sie nicht mehr (z. B. gelöscht), wird das erste Produkt gewählt."""
        vorher = self.produkt_auswahl.currentData()
        self.produkt_auswahl.blockSignals(True)   # beim Neu-Füllen kein "gewechselt" auslösen
        self.produkt_auswahl.clear()
        for p in sorted(self.produkte, key=lambda p: p.id):
            self.produkt_auswahl.addItem(f"{p.id} - {p.name}", p.id)
        stelle = self.produkt_auswahl.findData(vorher)
        self.produkt_auswahl.setCurrentIndex(max(stelle, 0))   # nicht gefunden -> erstes Produkt
        self.produkt_auswahl.blockSignals(False)

    def bewegungen_setzen(self, bewegungen):
        """Lagerbewegungen aus der Datenbank. Jede Bewegung ist ein Tupel:
            (produkt_id, art, menge)            z. B. (14, "Einlagern", 30)
            (produkt_id, art, menge, datum)     z. B. (14, "Auslagern", 12, "2026-12-01")
        art ist "Einlagern" oder "Auslagern", die Liste sollte nach Datum sortiert sein.
        Sobald diese Daten da sind, benutzt der Bestandsverlauf sie
        statt der Werte, die sich die View seit dem Programmstart gemerkt hat."""
        self.db_bewegungen = list(bewegungen)
        self.zeichnen()

    def _bewegungsdaten(self, p):
        """Rechnet für Produkt p aus, was das Diagramm braucht:
        werte (Bestände nacheinander), beschriftungen (x-Achse), zeitraum (Text)."""
        if self.db_bewegungen is None:
            # Keine DB-Daten -> das nehmen, was sich die View selbst gemerkt hat
            werte = self.verlauf.get(p.id, [p.bestand])
            beschriftungen = ["Start"] + [str(i) for i in range(1, len(werte))]
            zeitraum = "seit Programmstart"
        else:
            # DB-Daten: nur die Bewegungen von diesem Produkt
            meine = [b for b in self.db_bewegungen if b[0] == p.id]
            aenderungen = [b[2] if b[1] == "Einlagern" else -b[2] for b in meine]
            # Rückwärts rechnen: Bestand VOR der ersten Bewegung = heute minus alle Änderungen
            werte = [p.bestand - sum(aenderungen)]
            for a in aenderungen:
                werte.append(werte[-1] + a)
            beschriftungen = ["Anfang"] + [str(b[3]) if len(b) > 3 else str(i)
                                           for i, b in enumerate(meine, start=1)]
            zeitraum = "aus der Datenbank"
        return werte, beschriftungen, zeitraum

    def _suchtext_zuruecksetzen(self):
        self.produkt_auswahl.setEditText(self.produkt_auswahl.currentText())

    def produkt_auswaehlen(self, produkt_id):
        """Wählt ein Produkt im Dropdown aus (z. B. wenn es in der Tabelle angeklickt wurde)."""
        stelle = self.produkt_auswahl.findData(produkt_id)
        if stelle >= 0:
            self.produkt_auswahl.setCurrentIndex(stelle)

    def produkt_gewechselt(self, *_):
        produkt_id = self.produkt_auswahl.currentData()
        self.produkt = next((p for p in self.produkte if p.id == produkt_id), None)
        self.zeichnen()

    # ===== Zeichnen =====

    def zeichnen(self):
        self.figur.clear()
        self._info_zeigen()

        ax = self.figur.add_subplot(1, 1, 1)   # ein Diagramm über die ganze Fläche
        if self.produkt is None:   # noch keine Daten oder Lager leer
            ax.text(0.5, 0.5, "Keine Produkte vorhanden", ha="center", va="center", fontsize=14)
            ax.axis("off")
        else:
            self._verlauf(ax)
        self.leinwand.draw()

    def _info_zeigen(self):
        p = self.produkt
        if p is None:
            self.info.setText("")
            return
        if ist_leer(p):
            status = f"<span style='color:{ROT}'><b>⚠ Bestand ist 0 - bitte nachbestellen!</b></span>"
        else:
            status = "OK"
        self.info.setText(f"<b>{p.name}</b> ({p.kategorie}) &nbsp;|&nbsp; Bestand: <b>{p.bestand}</b>"
                          f" &nbsp;|&nbsp; {status}")

    # ---- das Diagramm für das gewählte Produkt ----
    def _verlauf(self, ax):
        p = self.produkt
        werte, beschriftungen, zeitraum = self._bewegungsdaten(p)
        schritte = list(range(len(werte)))
        ax.plot(schritte, werte, marker="o", color=BLAU)
        # Punkte mit Bestand 0 rot markieren
        rot = [(s, w) for s, w in zip(schritte, werte) if w <= 0]
        if rot:
            ax.scatter(*zip(*rot), color=ROT, zorder=3)
        ax.set_xticks(schritte, beschriftungen, fontsize=8,
                      rotation=30 if self.db_bewegungen is not None else 0)
        ax.set_ylim(0, max(werte + [1]) * 1.2)
        ax.set_title("Bestandsverlauf", fontsize=11)
        ax.set_xlabel(f"Lagerbewegungen ({zeitraum})", fontsize=9)
        ax.set_ylabel("Stück", fontsize=9)


# Formular zum Anlegen und Bearbeiten eines Produkts
class ProduktDialog(QDialog):
    """Sammelt Eingaben als Text. Beim Speichern werden sie geprüft: Ist etwas falsch,
    bleibt das Formular offen und zeigt, was zu ändern ist.
    (Das Model sollte trotzdem auch prüfen, bevor es in die DB speichert.)"""
 
    def __init__(self, titel, kategorien, werte=None, id_gesperrt=False, parent=None):
        super().__init__(parent)
        self.setWindowTitle(titel)
        werte = werte or {}
        formular = QFormLayout(self)
 
        self.id_eingabe = QLineEdit(str(werte.get("id", "")))
        self.id_eingabe.setEnabled(not id_gesperrt)   # ID eines Produkts bleibt immer gleich
        self.name_eingabe = QLineEdit(str(werte.get("name", "")))
        self.kategorie_eingabe = QComboBox()
        self.kategorie_eingabe.addItems(kategorien)
        if werte.get("kategorie") in kategorien:
            self.kategorie_eingabe.setCurrentText(werte["kategorie"])
        self.preis_eingabe = QLineEdit(str(werte.get("preis", "")))
        self.preis_eingabe.setPlaceholderText("z. B. 1.99")
        self.bestand_eingabe = QLineEdit(str(werte.get("bestand", "")))
 
        formular.addRow("ID:", self.id_eingabe)
        formular.addRow("Name:", self.name_eingabe)
        formular.addRow("Kategorie:", self.kategorie_eingabe)
        formular.addRow("Preis (€):", self.preis_eingabe)
        formular.addRow("Bestand:", self.bestand_eingabe)
 
        # Hier stehen die Fehlermeldungen (zuerst versteckt)
        self.fehlertext = QLabel()
        self.fehlertext.setObjectName("fehlertext")
        self.fehlertext.setWordWrap(True)
        self.fehlertext.hide()
        formular.addRow(self.fehlertext)

        knoepfe = QDialogButtonBox()
        knoepfe.addButton("Speichern", QDialogButtonBox.AcceptRole)
        knoepfe.addButton("Abbrechen", QDialogButtonBox.RejectRole)
        knoepfe.accepted.connect(self.accept)
        knoepfe.rejected.connect(self.reject)
        formular.addRow(knoepfe)
 
    def accept(self):
        """Wird bei "Speichern" aufgerufen. Das Formular schließt nur, wenn alles stimmt."""
        fehler = self._pruefen()   # Liste von (Feld, Meldung)
        falsche_felder = [feld for feld, _ in fehler]
        for feld in (self.id_eingabe, self.name_eingabe, self.preis_eingabe,
                     self.bestand_eingabe):
            fehler_markieren(feld, feld in falsche_felder)

        if fehler:
            self.fehlertext.setText("\n".join("• " + meldung for _, meldung in fehler))
            self.fehlertext.show()
            falsche_felder[0].setFocus()   # Cursor gleich ins erste falsche Feld
            self.adjustSize()
            return
        super().accept()

    def _pruefen(self):
        """Regeln aus den User Stories (Produkt anlegen / bearbeiten)."""
        e = self.eingaben()
        fehler = []

        if e["id"] and als_ganze_zahl(e["id"]) is None:
            fehler.append((self.id_eingabe, "Die ID muss eine ganze Zahl sein."))

        if not e["name"]:
            fehler.append((self.name_eingabe, "Bitte einen Produktnamen eingeben."))

        preis = als_preis(e["preis"])
        if not e["preis"]:
            fehler.append((self.preis_eingabe, "Bitte einen Preis eingeben."))
        elif preis is None:
            fehler.append((self.preis_eingabe, "Der Preis muss eine Zahl sein, z. B. 1.99."))
        elif preis <= 0:
            fehler.append((self.preis_eingabe, "Der Preis muss größer als 0 sein."))

        bestand = als_ganze_zahl(e["bestand"])
        if not e["bestand"]:
            fehler.append((self.bestand_eingabe, "Bitte einen Bestand eingeben."))
        elif bestand is None:
            fehler.append((self.bestand_eingabe, "Der Bestand muss eine ganze Zahl sein."))
        elif bestand < 0:
            fehler.append((self.bestand_eingabe, "Der Bestand darf nicht negativ sein."))

        return fehler

    def eingaben(self):
        """Gibt alle Eingaben als Texte zurück (der Controller wandelt sie um)."""
        return {"id": self.id_eingabe.text().strip(),
                "name": self.name_eingabe.text().strip(),
                "kategorie": self.kategorie_eingabe.currentText(),
                "preis": self.preis_eingabe.text().strip().replace(",", "."),   # 1,99 -> 1.99
                "bestand": self.bestand_eingabe.text().strip()}


# Hauptfenster
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Lagerverwaltung")
        self.resize(1100, 650)           # Startgröße
        self.setMinimumSize(760, 480)    # kleiner geht nicht, sonst wird alles abgeschnitten
 
        # Style aus style.qss laden (gilt auch für alle Dialoge dieses Fensters)
        if STYLE_DATEI.exists():
            QDir.addSearchPath("style", str(STYLE_DATEI.parent))   # damit style.qss pfeil.png findet
            self.setStyleSheet(STYLE_DATEI.read_text(encoding="utf-8"))

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
 
        # Oben: Suchleiste (Story 1) - sitzt oberhalb der Tabelle
        self.suchleiste = QLineEdit()
        self.suchleiste.setPlaceholderText("Produkt nach Name oder ID suchen...")
        self.suchleiste.setClearButtonEnabled(True)   # kleines x zum Leeren
        # Auswahl beim Suchen aufheben, sonst springt sie auf ein anderes Produkt
        self.suchleiste.textChanged.connect(self.auswahl_aufheben)
        self.suchleiste.textChanged.connect(self._hinweis_aktualisieren)
        layout.addWidget(self.suchleiste)
 
        # Menüleiste mit Knöpfen
        menü = QHBoxLayout()
        self.btn_tabelle = QPushButton("Produkte")
        self.btn_diagramme = QPushButton("Diagramme")
        for b in (self.btn_tabelle, self.btn_diagramme):
            b.setCheckable(True)        # Knopf der offenen Seite bleibt farbig
            b.setAutoExclusive(True)    # immer nur einer von beiden
            menü.addWidget(b)
        layout.addLayout(menü)
 
        # Darunter: die wechselnden Seiten
        self.seiten = QStackedWidget()
        self.seiten.addWidget(self.tabellen_seite_bauen())     # Index 0
        self.seiten.addWidget(self.diagramme_seite_bauen())    # Index 1
        layout.addWidget(self.seiten)
 
        # Knopf klicken -> Seite wechseln (reine Navigation)
        self.btn_tabelle.clicked.connect(lambda: self.seiten.setCurrentIndex(0))
        self.btn_diagramme.clicked.connect(lambda: self.seiten.setCurrentIndex(1))
 
        # Seite gewechselt -> passenden Knopf hervorheben
        self.seiten.currentChanged.connect(
            lambda i: (self.btn_tabelle, self.btn_diagramme)[i].setChecked(True))

        self.seiten.setCurrentIndex(0)   # Start auf der Tabelle
        self.btn_tabelle.setChecked(True)
 
# ---------- Seiten bauen ----------
    def tabellen_seite_bauen(self):
        seite = QWidget()
        seiten_layout = QVBoxLayout(seite)
 
        # Zeile über der Tabelle: Kategorie-Filter (Story 3) + Zähler (Story 6)
        oben = QHBoxLayout()
        oben.addWidget(QLabel("Kategorie:"))
        self.kategorie_auswahl = QComboBox()
        self.kategorie_auswahl.currentTextChanged.connect(self.auswahl_aufheben)
        oben.addWidget(self.kategorie_auswahl)
        oben.addStretch()
        self.zaehler = QLabel()
        self.zaehler.setObjectName("zaehler")
        oben.addWidget(self.zaehler)
        seiten_layout.addLayout(oben)
 
        # Tabelle (Story 2) - scrollt automatisch bei vielen Einträgen
        self.tabelle = QTableView()
        self.tabelle.setSortingEnabled(True)   # Klick auf Spaltenkopf sortiert, Pfeil zeigt Richtung
        self.tabelle.setSelectionBehavior(QTableView.SelectRows)       # ganze Zeile auswählen
        self.tabelle.setSelectionMode(QTableView.SingleSelection)      # nur ein Produkt
        self.tabelle.setEditTriggers(QTableView.NoEditTriggers)        # nicht direkt bearbeiten
        self.tabelle.verticalHeader().setVisible(False)
        seiten_layout.addWidget(self.tabelle)
 
        # Hinweis bei 0 Treffern (zuerst versteckt)
        self.hinweis = QLabel("Keine Produkte gefunden")
        self.hinweis.setAlignment(Qt.AlignCenter)
        self.hinweis.setObjectName("hinweis")
        self.hinweis.setTextFormat(Qt.PlainText)   # Suchtext genau so anzeigen, wie er getippt wurde
        self.hinweis.setWordWrap(True)
        self.hinweis.hide()
        seiten_layout.addWidget(self.hinweis)
 
        # Produkte verwalten: anlegen, bearbeiten, löschen
        verwalten = QHBoxLayout()
        self.btn_neu = QPushButton("Neues Produkt")
        self.btn_bearbeiten = QPushButton("Bearbeiten")
        self.btn_loeschen = QPushButton("Löschen")
        for b in (self.btn_neu, self.btn_bearbeiten, self.btn_loeschen):
            verwalten.addWidget(b)
        verwalten.addStretch()
        seiten_layout.addLayout(verwalten)
 
        # Bestand ändern (Story 5)
        unten = QHBoxLayout()
        self.auswahl_anzeige = QLabel()
        self.auswahl_anzeige.setWordWrap(True)      # lange Namen umbrechen statt Fenster aufdrücken
        unten.addWidget(self.auswahl_anzeige, 1)    # 1 = nimmt den freien Platz
        unten.addWidget(QLabel("Menge:"))
        self.menge_eingabe = QLineEdit()
        self.menge_eingabe.setPlaceholderText("z. B. 5")
        self.menge_eingabe.setFixedWidth(80)
        self.menge_eingabe.textChanged.connect(self._menge_pruefen)   # schon beim Tippen prüfen
        unten.addWidget(self.menge_eingabe)
        self.btn_einlagern = QPushButton("Einlagern (+)")
        self.btn_auslagern = QPushButton("Auslagern (−)")
        unten.addWidget(self.btn_einlagern)
        unten.addWidget(self.btn_auslagern)
        seiten_layout.addLayout(unten)

        # Warnung zur Menge (zuerst versteckt)
        self.menge_fehler = QLabel()
        self.menge_fehler.setObjectName("fehlertext")
        self.menge_fehler.setAlignment(Qt.AlignRight)
        self.menge_fehler.hide()
        seiten_layout.addWidget(self.menge_fehler)
 
        # Namen vergeben, damit style.qss einzelne Buttons ansprechen kann (z. B. #btn_loeschen)
        self.btn_neu.setObjectName("btn_neu")
        self.btn_loeschen.setObjectName("btn_loeschen")
        self.btn_einlagern.setObjectName("btn_einlagern")
        self.btn_auslagern.setObjectName("btn_auslagern")

        self.zeige_auswahl(None)   # am Anfang ist nichts ausgewählt -> Buttons aus
        return seite
 
    def diagramme_seite_bauen(self):
        self.diagramme = DiagrammWidget()   # Diagramme pro Produkt
        return self.diagramme
 
    # ===== Anschlüsse für den Controller =====
 
    def set_model(self, model):
        self.tabelle.setModel(model)
        self.tabellen_daten = model   # merken, damit die Diagramme die Produktliste kennen
        # Zeilen kommen dazu / fallen weg (Suche, Filter, Löschen) -> Hinweis prüfen
        model.rowsInserted.connect(self._hinweis_aktualisieren)
        model.rowsRemoved.connect(self._hinweis_aktualisieren)
        model.modelReset.connect(self._hinweis_aktualisieren)
        model.modelReset.connect(lambda: self.zeige_auswahl(None))   # Liste neu -> nichts ausgewählt
        self._hinweis_aktualisieren()
        # Klick in der Tabelle -> dieses Produkt auch in den Diagrammen auswählen
        self.tabelle.clicked.connect(
            lambda index: self.diagramme.produkt_auswaehlen(index.siblingAtColumn(0).data()))
        kopf = self.tabelle.horizontalHeader()
        kopf.setSectionResizeMode(QHeaderView.ResizeToContents)
        kopf.setSectionResizeMode(1, QHeaderView.Stretch)   # Name-Spalte darf breit werden
        self.tabelle.sortByColumn(0, Qt.AscendingOrder)       # Start: nach ID sortiert
 
    def set_kategorien(self, kategorien):
        self.kategorie_auswahl.clear()
        self.kategorie_auswahl.addItems(kategorien)
 
    def zeige_keine_treffer(self, an):
        """Darf der Controller weiter aufrufen. Die View erkennt aber selbst,
        ob die Tabelle leer ist - deshalb wird "an" nicht mehr gebraucht."""
        self._hinweis_aktualisieren()

    def _hinweis_aktualisieren(self, *_):
        """Meldung unter der Tabelle: leeres Lager oder Suche ohne Treffer."""
        model = self.tabelle.model()
        if model is None:   # gibt es erst nach set_model()
            return
        alle = model.sourceModel() if isinstance(model, QSortFilterProxyModel) else model
        suchtext = self.suchleiste.text().strip()
        if alle.rowCount() == 0:
            self.hinweis.setText("Es sind noch keine Produkte im Lager.")
        elif suchtext:
            self.hinweis.setText(f"Kein Produkt gefunden für „{suchtext}“.")
        else:
            self.hinweis.setText("Keine Produkte gefunden.")
        self.hinweis.setVisible(model.rowCount() == 0)
 
    def zeige_tabelle(self):
        self.seiten.setCurrentIndex(0)
 
    def ausgewaehlter_index(self):
        """Gibt den Index der ausgewählten Zeile zurück (oder None)."""
        zeilen = self.tabelle.selectionModel().selectedRows()
        return zeilen[0] if zeilen else None
 
    def auswahl_aufheben(self):
        auswahl = self.tabelle.selectionModel()
        if auswahl is not None:   # gibt es erst nach set_model()
            auswahl.clear()       # löscht Auswahl UND aktuelle Zeile
 
    def zeile_auswaehlen(self, zeile):
        self.tabelle.selectRow(zeile)
 
    def zeige_auswahl(self, produkt):
        """Zeigt das ausgewählte Produkt an. Ohne Produkt sind die Buttons deaktiviert."""
        self.gewaehltes_produkt = produkt
        aktiv = produkt is not None
        self.btn_bearbeiten.setEnabled(aktiv)
        self.btn_loeschen.setEnabled(aktiv)
        if aktiv:
            warnung = f" <span style='color:{ROT}'><b>⚠ Bestand ist 0!</b></span>" if ist_leer(produkt) else ""
            self.auswahl_anzeige.setText(
                f"Ausgewählt: <b>{produkt.name}</b> - Bestand: <b>{produkt.bestand}</b>{warnung}")
        else:
            self.auswahl_anzeige.setText("Bitte ein Produkt in der Tabelle auswählen")
        self._menge_pruefen()   # schaltet auch Einlagern / Auslagern an oder aus

    def _menge_pruefen(self, *_):
        """Warnt bei ungültiger Menge und sperrt dann die Buttons.
        Wichtigste Regel: Der Bestand darf nie unter 0 fallen."""
        produkt = self.gewaehltes_produkt
        text = self.menge_text().strip()
        menge = als_ganze_zahl(text)
        meldung = ""
        einlagern = auslagern = produkt is not None

        if produkt is not None and text:
            if menge is None:
                meldung = "Die Menge muss eine ganze Zahl sein."
                einlagern = auslagern = False
            elif menge <= 0:
                meldung = "Die Menge muss größer als 0 sein."
                einlagern = auslagern = False
            elif menge > produkt.bestand:
                meldung = (f"Auslagern nicht möglich: Es sind nur {produkt.bestand} Stück da, "
                           "der Bestand darf nicht unter 0 fallen.")
                auslagern = False   # Einlagern geht trotzdem

        self.btn_einlagern.setEnabled(einlagern)
        self.btn_auslagern.setEnabled(auslagern)
        self.menge_fehler.setText(meldung)
        self.menge_fehler.setVisible(bool(meldung))
        fehler_markieren(self.menge_eingabe, bool(meldung))
 
    def menge_text(self):
        return self.menge_eingabe.text()
 
    def menge_leeren(self):
        self.menge_eingabe.clear()
 
    def zeige_zaehler(self, *_):
        """Warnung oben rechts. Die View zählt selbst, wie viele Produkte Bestand 0 haben,
        eine übergebene Zahl wird deshalb nicht gebraucht."""
        anzahl = sum(1 for p in self._produkte_aus_tabelle() if ist_leer(p))
        if anzahl == 0:
            self.zaehler.setText("Alle Produkte auf Lager")
        else:
            wort = "Produkt" if anzahl == 1 else "Produkte"
            self.zaehler.setText(f"⚠ {anzahl} {wort} mit Bestand 0")
        # Merkmal "warnung" setzen: style.qss färbt den Zähler damit rot oder grün
        self.zaehler.setProperty("warnung", anzahl > 0)
        self.zaehler.style().unpolish(self.zaehler)   # Style für dieses Label neu anwenden
        self.zaehler.style().polish(self.zaehler)
 
    def zeige_uebersicht(self, *_):
        """Die Übersicht-Seite gibt es nicht mehr. Der Controller ruft diese Methode
        aber evtl. noch auf - deshalb bleibt sie stehen und macht einfach nichts."""
        pass

    def diagramme_aktualisieren(self, *_):
        # *_ heißt: Der Controller darf hier Werte mitgeben, sie werden aber nicht gebraucht
        # (das Diagramm zeigt immer nur ein einzelnes Produkt).
        self.diagramme.daten_setzen(self._produkte_aus_tabelle())
 
    def set_bewegungen(self, bewegungen):
        """NEUER ANSCHLUSS für den Controller: alle Lagerbewegungen aus der DB übergeben.
        Liste von Tupeln (produkt_id, art, menge) oder (produkt_id, art, menge, datum),
        art = "Einlagern" oder "Auslagern". Am besten nach jeder Änderung neu aufrufen."""
        self.diagramme.bewegungen_setzen(bewegungen)

    def _produkte_aus_tabelle(self):
        """Holt die Produktliste aus dem Tabellen-Model, das der Controller bei set_model übergibt.
        (Liegt ein Filter dazwischen, steckt das echte Model in sourceModel().)"""
        daten = getattr(self, "tabellen_daten", None)
        if isinstance(daten, QSortFilterProxyModel):
            daten = daten.sourceModel()
        return list(getattr(daten, "produkte", []))
 
    def zeige_fehler(self, text):
        QMessageBox.warning(self, "Fehler", text)

    def zeige_produkt_nicht_vorhanden(self):
        """Auch für den Controller: aufrufen, wenn das Produkt in der DB nicht (mehr) existiert."""
        self.zeige_fehler("Dieses Produkt ist nicht vorhanden. Vielleicht wurde es schon gelöscht.")

    def _ist_vorhanden(self, produkt):
        if produkt is None:
            return False
        return any(p.id == produkt.id for p in self._produkte_aus_tabelle())
 
    def frage_neues_produkt(self, werte=None):
        """Öffnet das leere Formular. Gibt die Texte als dict zurück, None = abgebrochen.
        Nach einem Fehler die alten Eingaben als werte übergeben, dann sind sie nicht weg."""
        return self._dialog_oeffnen("Neues Produkt", werte, id_gesperrt=False)
 
    def frage_produkt_bearbeiten(self, produkt, werte=None):
        """Öffnet das Formular mit den Daten des Produkts. None = abgebrochen.
        Gibt es das Produkt nicht, kommt eine Fehlermeldung (und ebenfalls None)."""
        if not self._ist_vorhanden(produkt):
            self.zeige_produkt_nicht_vorhanden()
            return None
        if werte is None:
            werte = {"id": produkt.id, "name": produkt.name, "kategorie": produkt.kategorie,
                     "preis": getattr(produkt, "preis", ""), "bestand": produkt.bestand}
        return self._dialog_oeffnen("Produkt bearbeiten", werte, id_gesperrt=True)
 
    def _dialog_oeffnen(self, titel, werte, id_gesperrt):
        # Feste Kategorien + alle aus dem Dropdown, aber ohne "Alle"
        kategorien = set(KATEGORIEN)
        for i in range(self.kategorie_auswahl.count()):
            kategorien.add(self.kategorie_auswahl.itemText(i))
        kategorien.discard("Alle")
        dialog = ProduktDialog(titel, sorted(kategorien), werte, id_gesperrt, self)
        if dialog.exec() == QDialog.Accepted:
            return dialog.eingaben()
        return None
 
    def bestaetige_loeschen(self, produkt):
        """Fragt nach, ob wirklich gelöscht werden soll (True = ja).
        Gibt es das Produkt nicht, kommt eine Fehlermeldung (und False)."""
        if not self._ist_vorhanden(produkt):
            self.zeige_produkt_nicht_vorhanden()
            return False
        antwort = QMessageBox.question(self, "Produkt löschen",
                                       f"„{produkt.name}“ wirklich löschen?")
        return antwort == QMessageBox.Yes
 
 