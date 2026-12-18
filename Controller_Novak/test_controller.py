"""Tests für den Controller (ohne GUI)
starten im hauptordner mit: python -m pytest
"""

import os
import sys
import tempfile
import unittest
from pathlib import Path

ORDNER = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ORDNER / "Model_Ritan"))
sys.path.insert(0, str(ORDNER / "Controller_Novak"))

from controller import LagerController   # noqa: E402
from data import daten_einfuegen         # noqa: E402
from lager_model import LagerModel       # noqa: E402
from tab_zugriff import ProductRepository  # noqa: E402


# ---------- Ersatz für die Qt-Teile der View ----------

class FakeIndex:
    def __init__(self, zeile):
        self._zeile = zeile

    def row(self):
        return self._zeile

    def isValid(self):
        return self._zeile >= 0


class FakeTabelle:
    """wie ProduktTabellenModel, nur ohne Qt"""

    def __init__(self):
        self.produkte = []

    def neu_laden(self, produkte=None):
        if produkte is not None:
            self.produkte = produkte

    def produkt_in_zeile(self, zeile):
        return self.produkte[zeile]

    def index(self, zeile, spalte):
        return FakeIndex(zeile)


class FakeFilter:
    """wie ProduktFilter, merkt sich nur suchtext und kategorie"""

    def __init__(self):
        self.suchtext = ""
        self.kategorie = "Alle"

    def set_suchtext(self, text):
        self.suchtext = text

    def set_kategorie(self, kategorie):
        self.kategorie = kategorie

    def mapToSource(self, index):
        return index

    def mapFromSource(self, index):
        return index


class FakeStatus:
    def __init__(self):
        self.meldungen = []

    def showMessage(self, text, dauer=0):
        self.meldungen.append(text)


class FakeKombo:
    def __init__(self):
        self.aktuell = ""

    def setCurrentText(self, text):
        self.aktuell = text


class FakeView:
    """Ersatz für MainWindow, merkt sich nur was angezeigt wird"""

    def __init__(self):
        self.model = None
        self.kategorien = None
        self.kategorie_auswahl = FakeKombo()
        self.auswahl = "nicht gesetzt"
        self.ausgewaehlte_zeile = None
        self.menge = ""
        self.zaehler_aufrufe = 0
        self.diagramm_aufrufe = 0
        self.fehler = []
        self.nicht_vorhanden = 0
        self.status = FakeStatus()
        self.antworten = []      # was der dialog "zurückgibt"
        self.dialog_werte = []   # womit der dialog geöffnet wurde
        self.loeschen_ok = True

    def set_model(self, model):
        self.model = model

    def set_kategorien(self, kategorien):
        self.kategorien = kategorien

    def zeige_keine_treffer(self, an):
        pass

    def ausgewaehlter_index(self):
        if self.ausgewaehlte_zeile is None:
            return None
        return FakeIndex(self.ausgewaehlte_zeile)

    def zeile_auswaehlen(self, zeile):
        self.ausgewaehlte_zeile = zeile

    def zeige_auswahl(self, produkt):
        self.auswahl = produkt

    def menge_text(self):
        return self.menge

    def menge_leeren(self):
        self.menge = ""

    def zeige_zaehler(self, *_):
        self.zaehler_aufrufe += 1

    def diagramme_aktualisieren(self, *_):
        self.diagramm_aufrufe += 1

    def zeige_fehler(self, text):
        self.fehler.append(text)

    def zeige_produkt_nicht_vorhanden(self):
        self.nicht_vorhanden += 1

    def frage_neues_produkt(self, werte=None):
        self.dialog_werte.append(werte)
        return self.antworten.pop(0)

    def frage_produkt_bearbeiten(self, produkt, werte=None):
        self.dialog_werte.append(werte)
        return self.antworten.pop(0)

    def bestaetige_loeschen(self, produkt):
        return self.loeschen_ok

    def statusBar(self):
        return self.status


def model_im_speicher():
    """Model mit frischer DB im Arbeitsspeicher und den 36 Beispielprodukten"""
    repo = ProductRepository(":memory:")
    daten_einfuegen(repo._db)
    return LagerModel(repo=repo)


# ---------- Tests ----------

class ControllerTestBasis(unittest.TestCase):
    def setUp(self):
        self.view = FakeView()
        self.c = LagerController(self.view, model_im_speicher, FakeTabelle(), FakeFilter())
        self.assertTrue(self.c.starten())
        self.tabelle = self.c.tabelle
        self.model = self.c.model

    def tearDown(self):
        self.c.beenden()

    def namen(self):
        return [p.name for p in self.tabelle.produkte]

    def auswaehlen(self, produkt_id):
        """so als hätte man in der tabelle auf das produkt geklickt"""
        for zeile, p in enumerate(self.tabelle.produkte):
            if p.id == produkt_id:
                self.view.ausgewaehlte_zeile = zeile
                return
        self.fail(f"Produkt {produkt_id} nicht in der Tabelle")

    def eingabe(self, **abw):
        daten = {"id": "", "name": "Duplo", "kategorie": "Süßwaren",
                 "preis": "0.79", "bestand": "40"}
        daten.update(abw)
        return daten


class TestProduktErfassenBearbeiten(ControllerTestBasis):
    def test_neues_produkt_wird_angelegt_und_liste_neu_geladen(self):
        self.assertTrue(self.c.produkt_speichern(self.eingabe()))
        self.assertIn("Duplo", self.namen())   # observer hat neu geladen
        self.assertEqual(self.view.fehler, [])
        self.assertEqual(self.view.auswahl.name, "Duplo")   # neues produkt ist ausgewählt

    def test_preis_mit_komma_wird_als_float_gespeichert(self):
        self.c.produkt_speichern(self.eingabe(preis="1,49"))
        duplo = next(p for p in self.tabelle.produkte if p.name == "Duplo")
        self.assertEqual(duplo.preis, 1.49)

    def test_text_statt_zahl_ergibt_meldung_ohne_absturz(self):
        self.assertFalse(self.c.produkt_speichern(self.eingabe(preis="billig")))
        self.assertEqual(len(self.view.fehler), 1)
        self.assertIn("Preis", self.view.fehler[0])
        self.assertNotIn("Duplo", self.namen())

    def test_bestand_als_kommazahl_wird_abgelehnt(self):
        self.assertFalse(self.c.produkt_speichern(self.eingabe(bestand="3,5")))

    def test_leere_felder_werden_abgelehnt(self):
        for feld in ("name", "kategorie", "preis", "bestand"):
            with self.subTest(feld=feld):
                self.assertFalse(self.c.produkt_speichern(self.eingabe(**{feld: "  "})))

    def test_fachregeln_vom_model_greifen(self):
        self.assertFalse(self.c.produkt_speichern(self.eingabe(preis="0")))
        self.assertFalse(self.c.produkt_speichern(self.eingabe(bestand="-1")))
        self.assertEqual(len(self.view.fehler), 2)

    def test_doppelter_name_wird_gemeldet(self):
        self.assertFalse(self.c.produkt_speichern(self.eingabe(name="twix")))
        self.assertIn("existiert bereits", self.view.fehler[0])

    def test_bestehendes_produkt_bearbeiten(self):
        ok = self.c.produkt_speichern(self.eingabe(name="Mars", preis="1.09", bestand="60"),
                                      produkt_id=8)
        self.assertTrue(ok)
        self.assertEqual(self.model.produkt_holen(8).name, "Mars")
        self.assertEqual(self.model.produkt_holen(8).preis, 1.09)

    def test_nicht_vorhandenes_produkt_bearbeiten(self):
        self.assertFalse(self.c.produkt_speichern(self.eingabe(), produkt_id=999))
        self.assertEqual(self.view.nicht_vorhanden, 1)

    def test_dialog_geht_nach_fehler_mit_alten_eingaben_wieder_auf(self):
        falsch = self.eingabe(name="Twix")   # name gibt es schon
        self.view.antworten = [falsch, self.eingabe()]
        self.assertTrue(self.c.neues_produkt())
        self.assertEqual(self.view.dialog_werte, [None, falsch])
        self.assertIn("Duplo", self.namen())

    def test_dialog_abbrechen_speichert_nichts(self):
        self.view.antworten = [None]
        self.assertFalse(self.c.neues_produkt())
        self.assertNotIn("Duplo", self.namen())

    def test_bearbeiten_ueber_dialog(self):
        self.auswaehlen(8)
        self.view.antworten = [self.eingabe(name="Mars Maxi", id="8")]
        self.assertTrue(self.c.produkt_bearbeiten())
        self.assertEqual(self.model.produkt_holen(8).name, "Mars Maxi")

    def test_bearbeiten_ohne_auswahl(self):
        self.assertFalse(self.c.produkt_bearbeiten())
        self.assertIn("auswählen", self.view.fehler[0])


class TestLoeschen(ControllerTestBasis):
    def test_loeschen_mit_bestaetigung(self):
        self.auswaehlen(1)
        self.assertTrue(self.c.produkt_loeschen())
        self.assertNotIn("Haribo Goldbären", self.namen())

    def test_loeschen_abgebrochen(self):
        self.auswaehlen(1)
        self.view.loeschen_ok = False
        self.assertFalse(self.c.produkt_loeschen())
        self.assertIn("Haribo Goldbären", self.namen())

    def test_loeschen_ohne_auswahl(self):
        self.assertFalse(self.c.produkt_loeschen())


class TestBestandBuchen(ControllerTestBasis):
    # Produkt 1 = Haribo Goldbären, Bestand 40

    def test_einlagern_erhoeht_bestand(self):
        self.assertTrue(self.c.einlagern(1, "10"))
        self.assertEqual(self.model.produkt_holen(1).bestand, 50)
        self.assertEqual(self.view.auswahl.bestand, 50)   # anzeige synchronisiert
        self.assertEqual(self.view.menge, "")             # mengenfeld geleert

    def test_auslagern_verringert_bestand(self):
        self.assertTrue(self.c.auslagern(1, "15"))
        self.assertEqual(self.model.produkt_holen(1).bestand, 25)

    def test_auslagern_genau_auf_null(self):
        self.assertTrue(self.c.auslagern(1, "40"))
        self.assertEqual(self.model.produkt_holen(1).bestand, 0)

    def test_ueberbuchung_wird_abgefangen_und_bestand_bleibt(self):
        self.assertFalse(self.c.auslagern(1, "41"))
        self.assertEqual(self.model.produkt_holen(1).bestand, 40)
        self.assertIn("Zu wenig Lagerbestand", self.view.fehler[0])

    def test_null_negativ_und_text_werden_vor_der_buchung_abgelehnt(self):
        for menge in ("0", "-5", "abc", "", "2,5"):
            with self.subTest(menge=menge):
                self.assertFalse(self.c.einlagern(1, menge))
        self.assertEqual(self.model.produkt_holen(1).bestand, 40)

    def test_ohne_ausgewaehltes_produkt(self):
        self.assertFalse(self.c.einlagern(None, "5"))
        self.assertIn("auswählen", self.view.fehler[0])

    def test_unbekanntes_produkt(self):
        self.assertFalse(self.c.auslagern(999, "1"))
        self.assertEqual(self.view.nicht_vorhanden, 1)

    def test_buchung_ueber_ausgewaehlte_zeile(self):
        self.auswaehlen(5)   # Kelly Chips Classic, 18
        self.view.menge = "3"
        self.assertTrue(self.c.auslagern(self.c._ausgewaehlte_id(), self.view.menge_text()))
        self.assertEqual(self.model.produkt_holen(5).bestand, 15)


class TestSuchenFiltern(ControllerTestBasis):
    def test_suchtext_geht_an_den_filter(self):
        self.c.suchen("haribo")
        self.assertEqual(self.c.filter.suchtext, "haribo")

    def test_kategorie_geht_an_den_filter(self):
        self.c.kategorie_waehlen("Snacks")
        self.assertEqual(self.c.filter.kategorie, "Snacks")

    def test_zuruecksetzen(self):
        self.c.suchen("mars")
        self.c.kategorie_waehlen("Süßwaren")
        self.c.zuruecksetzen()
        self.assertEqual((self.c.filter.suchtext, self.c.filter.kategorie), ("", "Alle"))

    def test_dropdown_hat_alle_und_kategorien(self):
        self.assertEqual(self.view.kategorien, ["Alle", "Snacks", "Süßwaren"])

    def test_kategorie_bleibt_nach_aenderung_erhalten(self):
        self.c.kategorie_waehlen("Snacks")
        self.c.einlagern(5, "1")   # observer lädt neu und befüllt das dropdown neu
        self.assertEqual(self.c.filter.kategorie, "Snacks")
        self.assertEqual(self.view.kategorie_auswahl.aktuell, "Snacks")

    def test_auswahl_geaendert_zeigt_produkt(self):
        self.auswaehlen(3)
        self.c.auswahl_geaendert()
        self.assertEqual(self.view.auswahl.name, "Milka Alpenmilch")


class TestObserverUndAuswertung(ControllerTestBasis):
    def test_zaehler_und_diagramm_nach_jeder_aenderung(self):
        vorher = (self.view.zaehler_aufrufe, self.view.diagramm_aufrufe)
        self.c.einlagern(1, "5")
        self.c.produkt_speichern(self.eingabe())
        self.assertEqual(self.view.zaehler_aufrufe, vorher[0] + 2)
        self.assertEqual(self.view.diagramm_aufrufe, vorher[1] + 2)

    def test_fehlgeschlagene_buchung_laedt_nicht_neu(self):
        vorher = self.view.zaehler_aufrufe
        self.c.auslagern(1, "999")
        self.assertEqual(self.view.zaehler_aufrufe, vorher)

    def test_aenderung_direkt_im_model_kommt_in_der_tabelle_an(self):
        # observer: auch wenn nicht der controller ändert, wird die tabelle aktuell
        self.model.bestand_aendern(2, 5)
        m_ms = next(p for p in self.tabelle.produkte if p.id == 2)
        self.assertEqual(m_ms.bestand, 30)


class TestStartenBeenden(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.pfad = os.path.join(self.tmp.name, "test_lager.db")

    def tearDown(self):
        self.tmp.cleanup()

    def neu_starten(self, pfad=None, beispieldaten=False):
        def laden():
            repo = ProductRepository(pfad or self.pfad)
            if beispieldaten:
                daten_einfuegen(repo._db)
            return LagerModel(repo=repo)
        view = FakeView()
        return LagerController(view, laden, FakeTabelle(), FakeFilter()), view

    def test_start_befuellt_view_erst_nach_laden(self):
        c, view = self.neu_starten(beispieldaten=True)
        self.assertIsNone(view.kategorien)
        self.assertTrue(c.starten())
        self.assertEqual(len(c.tabelle.produkte), 36)
        self.assertEqual(view.kategorien, ["Alle", "Snacks", "Süßwaren"])
        self.assertIsNone(view.auswahl)   # buttons aus
        c.beenden()

    def test_daten_bleiben_nach_neustart_erhalten(self):
        # nachweis dass die daten nach neustart noch da sind
        c, _ = self.neu_starten(beispieldaten=True)
        c.starten()
        c.auslagern(1, "5")
        c.produkt_speichern({"name": "Duplo", "kategorie": "Süßwaren",
                             "preis": "0.79", "bestand": "12"})
        self.assertTrue(c.beenden())

        c2, _ = self.neu_starten()
        self.assertTrue(c2.starten())
        nach_name = {p.name: p for p in c2.tabelle.produkte}
        self.assertEqual(nach_name["Haribo Goldbären"].bestand, 35)
        self.assertEqual(nach_name["Duplo"].preis, 0.79)
        self.assertEqual(len(c2.tabelle.produkte), 37)
        c2.beenden()

    def test_leere_db(self):
        c, view = self.neu_starten()
        self.assertTrue(c.starten())
        self.assertEqual(c.tabelle.produkte, [])
        self.assertEqual(view.kategorien, ["Alle"])
        c.beenden()

    def test_ladefehler_wird_gemeldet_und_definierter_zustand(self):
        kaputt = os.path.join(self.tmp.name, "gibt_es_nicht", "x.db")
        c, view = self.neu_starten(kaputt)
        self.assertFalse(c.starten())
        self.assertFalse(c.bereit)
        self.assertEqual(c.tabelle.produkte, [])
        self.assertIn("nicht geladen", view.fehler[0])
        # danach darf nichts abstürzen
        self.assertFalse(c.einlagern(1, "5"))
        self.assertFalse(c.produkt_speichern({"name": "x", "kategorie": "Snacks",
                                              "preis": "1", "bestand": "1"}))
        self.assertTrue(c.beenden())

    def test_beenden_setzt_nicht_bereit(self):
        c, view = self.neu_starten(beispieldaten=True)
        c.starten()
        c.beenden()
        self.assertFalse(c.einlagern(1, "5"))
        self.assertIn("nicht geladen", view.fehler[-1])


if __name__ == "__main__":
    unittest.main()
