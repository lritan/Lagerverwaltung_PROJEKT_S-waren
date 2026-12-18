"""Automatische Tests fuer die View (ui.py).

Start im Projektordner:  python -m pytest
Die Tests laufen ohne Model, Controller und Datenbank. Die Fenster werden
unsichtbar ("offscreen") erzeugt, es geht also kein Fenster auf.
"""
import os
import sys
from dataclasses import dataclass
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")   # kein sichtbares Fenster
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))   # damit "import ui" klappt

import pytest
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QDialog

import ui


@dataclass
class Produkt:
    """Einfaches Testprodukt mit denselben Feldern wie das Product aus dem Model."""
    id: int
    name: str
    kategorie: str
    preis: float
    bestand: int


@pytest.fixture(scope="session")
def app():
    return QApplication.instance() or QApplication([])


@pytest.fixture
def produkte():
    return [Produkt(1, "Haribo Goldbären", "Süßwaren", 1.49, 40),
            Produkt(2, "Erdnussflips", "Snacks", 1.29, 0),
            Produkt(3, "Salzstangen", "Snacks", 0.99, 5),
            Produkt(4, "Chips Paprika", "Snacks", 2.19, 18),
            Produkt(10, "Toblerone", "Süßwaren", 2.99, 12)]


@pytest.fixture
def fenster(app, produkte):
    """Hauptfenster mit Tabellen-Model und Filter, so wie es der Controller verbinden wuerde."""
    w = ui.MainWindow()
    tabelle = ui.ProduktTabellenModel(produkte)
    filter_ = ui.ProduktFilter()
    filter_.setSourceModel(tabelle)
    w.set_model(filter_)
    w.set_kategorien(["Alle"] + ui.KATEGORIEN)
    yield w, tabelle, filter_
    w.close()


def namen(filter_):
    return [filter_.index(r, 1).data() for r in range(filter_.rowCount())]


# ---- Tabellen-Model ----

def test_tabelle_zeigt_alle_produkte(fenster, produkte):
    _, tabelle, _ = fenster
    assert tabelle.rowCount() == len(produkte)
    assert tabelle.columnCount() == 5
    assert tabelle.headerData(1, Qt.Horizontal) == "Name"


def test_bestand_0_wird_rot(fenster):
    _, tabelle, _ = fenster
    leer = tabelle.index(1, 0).data(Qt.BackgroundRole)      # Erdnussflips, Bestand 0
    voll = tabelle.index(0, 0).data(Qt.BackgroundRole)      # Goldbären, Bestand 40
    assert leer == ui.ROT_MARKIERUNG
    assert voll is None


def test_neu_laden_uebernimmt_neue_liste(fenster):
    _, tabelle, _ = fenster
    tabelle.neu_laden([Produkt(7, "Hanuta", "Süßwaren", 1.99, 20)])
    assert tabelle.rowCount() == 1
    assert tabelle.index(0, 1).data() == "Hanuta"


# ---- Suche, Filter, Sortierung ----

def test_suche_nach_name_gross_klein_egal(fenster):
    _, _, filter_ = fenster
    filter_.set_suchtext("GOLD")
    assert namen(filter_) == ["Haribo Goldbären"]


def test_suche_nach_id(fenster):
    _, _, filter_ = fenster
    filter_.set_suchtext("10")
    assert namen(filter_) == ["Toblerone"]


def test_suche_ohne_treffer_zeigt_hinweis(fenster):
    w, _, filter_ = fenster
    w.suchleiste.setText("xyz")
    filter_.set_suchtext("xyz")
    w._hinweis_aktualisieren()
    assert filter_.rowCount() == 0
    assert "xyz" in w.hinweis.text()


def test_kategorie_filter(fenster):
    _, _, filter_ = fenster
    filter_.set_kategorie("Snacks")
    assert namen(filter_) == ["Erdnussflips", "Salzstangen", "Chips Paprika"]
    filter_.set_kategorie("Alle")
    assert filter_.rowCount() == 5


def test_sortieren_nach_bestand_als_zahl(fenster):
    _, _, filter_ = fenster
    filter_.sort(3, Qt.AscendingOrder)
    bestaende = [filter_.index(r, 3).data() for r in range(filter_.rowCount())]
    assert bestaende == [0, 5, 12, 18, 40]   # 5 vor 12, also als Zahl sortiert


# ---- Zaehler und Auswahl ----

def test_zaehler_bestand_0(fenster):
    w, _, _ = fenster
    w.zeige_zaehler()
    assert w.zaehler.text() == "⚠ 1 Produkt mit Bestand 0"


def test_buttons_ohne_auswahl_gesperrt(fenster):
    w, _, _ = fenster
    w.zeige_auswahl(None)
    for button in (w.btn_bearbeiten, w.btn_loeschen, w.btn_einlagern, w.btn_auslagern):
        assert not button.isEnabled()


# ---- Mengenfeld (Bestand darf nie unter 0 fallen) ----

@pytest.mark.parametrize("eingabe, einlagern, auslagern", [
    ("abc", False, False),   # keine Zahl
    ("0", False, False),     # nicht groesser als 0
    ("7", True, False),      # mehr als Bestand 5 -> nur Auslagern gesperrt
    ("5", True, True),       # genau der Bestand -> beides erlaubt
])
def test_menge_pruefen(fenster, produkte, eingabe, einlagern, auslagern):
    w, _, _ = fenster
    w.zeige_auswahl(produkte[2])   # Salzstangen, Bestand 5
    w.menge_eingabe.setText(eingabe)
    assert w.btn_einlagern.isEnabled() == einlagern
    assert w.btn_auslagern.isEnabled() == auslagern


# ---- Formular ----

def neues_formular(werte):
    return ui.ProduktDialog("Neues Produkt", ui.KATEGORIEN, werte, id_gesperrt=True)


def test_formular_mit_fehlern_bleibt_offen(app):
    d = neues_formular({"name": "", "preis": "abc", "bestand": "-1"})
    d.accept()
    assert d.result() != QDialog.Accepted
    text = d.fehlertext.text()
    assert "Produktnamen" in text
    assert "Preis muss eine Zahl" in text
    assert "nicht negativ" in text
    assert d.name_eingabe.property("fehler") is True


def test_preis_0_ist_fehler(app):
    d = neues_formular({"name": "Test", "preis": "0", "bestand": "5"})
    d.accept()
    assert d.result() != QDialog.Accepted
    assert "groesser als 0" in d.fehlertext.text()


def test_formular_richtig_und_komma_wird_punkt(app):
    d = neues_formular({"name": "Test", "preis": "1,99", "bestand": "5"})
    d.accept()
    assert d.result() == QDialog.Accepted
    e = d.eingaben()
    assert e["name"] == "Test"
    assert e["preis"] == "1.99"
    assert e["bestand"] == "5"
    assert e["id"] == ""


def test_id_feld_gesperrt(app):
    d = neues_formular({})
    assert not d.id_eingabe.isEnabled()


# ---- Diagramm ----

def test_diagramm_verlauf_und_warnung(fenster, produkte):
    w, tabelle, _ = fenster
    w.diagramme_aktualisieren()
    w.diagramme.produkt_auswaehlen(10)
    produkte[4].bestand = 0          # Toblerone komplett ausgelagert
    tabelle.neu_laden()
    w.diagramme_aktualisieren()
    assert w.diagramme.verlauf[10] == [12, 0]
    assert "nachbestellen" in w.diagramme.info.text()
