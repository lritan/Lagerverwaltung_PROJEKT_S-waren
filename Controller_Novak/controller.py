#Kommunikation zwischen Model & View wird hier geklärt 

import sqlite3

from fehler import LagerError, ProduktNichtGefundenError, UngueltigeEingabeError

ALLE = "Alle"  # eintrag im kategorie-dropdown


class LagerController:

    def __init__(self, view, model_laden, tabelle=None, filter=None):
        self.view = view
        # funktion die das model erzeugt + db
        self._model_laden = model_laden
        self.model = None
        # Qt-Klassen aus der View 
        self.tabelle = tabelle
        self.filter = filter
        self.bereit = False
        self._signale_aus = False   # beim neu befüllen vom dropdown nicht filtern

#--------------------------------------------------------------------

    def starten(self):
        """Lädt die Daten über das Model, View wird erst danach befüllt"""
        if self.tabelle is None:
            from ui import ProduktFilter, ProduktTabellenModel
            self.tabelle = ProduktTabellenModel([])
            self.filter = ProduktFilter()
            self.filter.setSourceModel(self.tabelle)
        self.view.set_model(self.filter)   # erstmal leere tabelle

        try:
            self.model = self._model_laden()
            produkte = self.model.alle_produkte()
        except (LagerError, sqlite3.Error, OSError, RuntimeError) as e:
            self.bereit = False
            self.view.zeige_fehler(f"Daten konnten nicht geladen werden: {e}")
            return False

        # observer - model meldet 
        self.model.add_observer(self.model_geaendert)
        self.bereit = True
        self._kategorien_setzen(produkte)
        self.tabelle.neu_laden(produkte)
        self.view.zeige_auswahl(None)
        self._auswertung_anzeigen()
        return True

    def signale_verbinden(self):
        """Buttons und Eingabefelder der View mit dem Controller verbinden"""
        v = self.view
        v.suchleiste.textChanged.connect(lambda text: self.suchen(text))
        v.kategorie_auswahl.currentTextChanged.connect(lambda kat: self.kategorie_waehlen(kat))
        v.tabelle.selectionModel().selectionChanged.connect(lambda *_: self.auswahl_geaendert())
        v.btn_einlagern.clicked.connect(
            lambda: self.einlagern(self._ausgewaehlte_id(), v.menge_text()))
        v.btn_auslagern.clicked.connect(
            lambda: self.auslagern(self._ausgewaehlte_id(), v.menge_text()))
        v.btn_neu.clicked.connect(lambda: self.neues_produkt())
        v.btn_bearbeiten.clicked.connect(lambda: self.produkt_bearbeiten())
        v.btn_loeschen.clicked.connect(lambda: self.produkt_loeschen())

    def beenden(self):
        """Beim Schließen vom Fenster aufrufen"""
        self.bereit = False
        if self.model is None:
            return True
        try:
            
            self.model.schliessen()
        except (LagerError, sqlite3.Error) as e:
            self.view.zeige_fehler(f"Fehler beim Schließen: {e}")
            return False
        return True

    # Observer 

    def model_geaendert(self):
        """Wird vom Model nach jeder Änderung aufgerufen -> Anzeige neu laden"""
        produkte = self.model.alle_produkte()
        self._kategorien_setzen(produkte)
        self.tabelle.neu_laden(produkte)
        self._auswertung_anzeigen()

    # Produkt anlegen / bearbeiten / löschen

    def neues_produkt(self):
        """Formular öffnen, bei Fehler nochmal mit den alten Eingaben"""
        werte = None
        while True:
            eingabe = self.view.frage_neues_produkt(werte)
            if eingabe is None:   # abgebrochen
                return False
            if self.produkt_speichern(eingabe):
                return True
            werte = eingabe

    def produkt_bearbeiten(self):
        produkt = self._ausgewaehltes_produkt()
        if produkt is None:
            self.view.zeige_fehler("Bitte zuerst ein Produkt auswählen.")
            return False
        werte = None
        while True:
            eingabe = self.view.frage_produkt_bearbeiten(produkt, werte)
            if eingabe is None:
                return False
            if self.produkt_speichern(eingabe, produkt_id=produkt.id):
                return True
            werte = eingabe

    def produkt_speichern(self, eingabe, produkt_id=None):
        """eingabe = dict mit den Texten aus dem Formular. Ohne produkt_id -> neues Produkt"""
        try:
            self._pruefe_bereit()
            daten = {
                "name": self._text(eingabe.get("name")),
                "kategorie": self._text(eingabe.get("kategorie")),
                "preis": self._zahl(eingabe.get("preis"), "Preis"),
                "bestand": self._ganzzahl(eingabe.get("bestand"), "Bestand"),
            }
            # geprüft wird im model (ProductFactory)
            if produkt_id is None:
                p = self.model.produkt_anlegen(**daten)
                meldung = f"'{p.name}' wurde angelegt (ID {p.id})."
            else:
                p = self.model.produkt_bearbeiten(produkt_id, **daten)
                meldung = f"'{p.name}' wurde gespeichert."
            self._zeile_auswaehlen(p.id)
        except ProduktNichtGefundenError:
            self.view.zeige_produkt_nicht_vorhanden()
            return False
        except LagerError as e:
            self.view.zeige_fehler(str(e))
            return False
        except sqlite3.Error:
            self.view.zeige_fehler("Speichern fehlgeschlagen (Datenbankfehler).")
            return False

        self._melden(meldung)
        return True

    def produkt_loeschen(self):
        produkt = self._ausgewaehltes_produkt()
        if produkt is None:
            self.view.zeige_fehler("Bitte zuerst ein Produkt auswählen.")
            return False
        if not self.view.bestaetige_loeschen(produkt):
            return False
        try:
            self._pruefe_bereit()
            self.model.produkt_löschen(produkt.id)
        except ProduktNichtGefundenError:
            self.view.zeige_produkt_nicht_vorhanden()
            return False
        except LagerError as e:
            self.view.zeige_fehler(str(e))
            return False
        except sqlite3.Error:
            self.view.zeige_fehler("Löschen fehlgeschlagen (Datenbankfehler).")
            return False
        self._melden(f"'{produkt.name}' wurde gelöscht.")
        return True

    #Bestand buchen

    def einlagern(self, produkt_id, menge):
        return self._buchen(produkt_id, menge, +1)

    def auslagern(self, produkt_id, menge):
        return self._buchen(produkt_id, menge, -1)

    def _buchen(self, produkt_id, menge, vorzeichen):
        try:
            self._pruefe_bereit()
            if produkt_id is None or produkt_id == "":
                raise UngueltigeEingabeError("Bitte zuerst ein Produkt auswählen.")
            pid = self._ganzzahl(produkt_id, "Produkt-ID")
            menge = self._ganzzahl(menge, "Menge")
            if menge <= 0:
                raise UngueltigeEingabeError("Menge muss größer als 0 sein.")
            # (ZuWenigBestandError)
            p = self.model.bestand_aendern(pid, vorzeichen * menge)
            self._zeile_auswaehlen(pid)
        except ProduktNichtGefundenError:
            self.view.zeige_produkt_nicht_vorhanden()
            return False
        except LagerError as e:
            self.view.zeige_fehler(str(e))
            return False
        except sqlite3.Error:
            self.view.zeige_fehler("Buchung fehlgeschlagen (Datenbankfehler).")
            return False

        self.view.menge_leeren()
        art = "eingelagert" if vorzeichen > 0 else "ausgelagert"
        self._melden(f"{menge} Stk. {p.name} {art}, neuer Bestand: {p.bestand}")
        return True

    # Suche / Filter / Auswahl

    def suchen(self, suchtext=""):
        """Suchtext an den Filter der Tabelle geben (Name oder ID)"""
        self.filter.set_suchtext(suchtext or "")
        self.view.zeige_keine_treffer(True)   # view prüft selber ob die tabelle leer ist

    def kategorie_waehlen(self, kategorie):
        if self._signale_aus:
            return
        self.filter.set_kategorie(kategorie or ALLE)
        self.view.zeige_keine_treffer(True)

    def zuruecksetzen(self):
        self.suchen("")
        self.kategorie_waehlen(ALLE)

    def auswahl_geaendert(self):
        self.view.zeige_auswahl(self._ausgewaehltes_produkt())

    # Hilfsmethoden

    def _auswertung_anzeigen(self):
        # zähler (bestand 0) und diagramm rechnet die view aus der produktliste der tabelle
        self.view.zeige_zaehler()
        self.view.diagramme_aktualisieren()

    def _pruefe_bereit(self):
        if not self.bereit:
            raise LagerError("Daten sind nicht geladen. Bitte Programm neu starten.")

    def _zeile_auswaehlen(self, produkt_id):
        """Nach dem neu laden ist die Auswahl weg -> gleiches Produkt wieder markieren"""
        for zeile, p in enumerate(self.tabelle.produkte):
            if p.id == produkt_id:
                index = self.filter.mapFromSource(self.tabelle.index(zeile, 0))
                if index.isValid():
                    self.view.zeile_auswaehlen(index.row())
                    self.view.zeige_auswahl(p)
                    return True
        return False

    def _ausgewaehltes_produkt(self):
        index = self.view.ausgewaehlter_index()
        if index is None:
            return None
        zeile = self.filter.mapToSource(index).row()
        return self.tabelle.produkt_in_zeile(zeile)

    def _ausgewaehlte_id(self):
        p = self._ausgewaehltes_produkt()
        return None if p is None else p.id

    def _kategorien_setzen(self, produkte):
        # dropdown neu befüllen
        kategorien = sorted({p.kategorie for p in produkte})
        aktuell = self.filter.kategorie
        self._signale_aus = True
        try:
            self.view.set_kategorien([ALLE] + kategorien)
            if aktuell in kategorien:
                self.view.kategorie_auswahl.setCurrentText(aktuell)
            else:
                self.filter.set_kategorie(ALLE)
        finally:
            self._signale_aus = False

    def _melden(self, text):
        self.view.statusBar().showMessage(text, 5000)

    @staticmethod
    def _text(wert):
        if wert is None:
            return ""
        return str(wert).strip()

    @classmethod
    def _zahl(cls, wert, feld):
        if isinstance(wert, (int, float)) and not isinstance(wert, bool):
            return float(wert)
        text = cls._text(wert).replace(",", ".")  # 1,49 soll auch gehen
        if not text:
            raise UngueltigeEingabeError(f"{feld} darf nicht leer sein.")
        try:
            return float(text)
        except ValueError:
            raise UngueltigeEingabeError(f"{feld} muss eine Zahl sein.")

    @classmethod
    def _ganzzahl(cls, wert, feld):
        if isinstance(wert, int) and not isinstance(wert, bool):
            return wert
        text = cls._text(wert)
        if not text:
            raise UngueltigeEingabeError(f"{feld} darf nicht leer sein.")
        try:
            return int(text)
        except ValueError:
            raise UngueltigeEingabeError(f"{feld} muss eine ganze Zahl sein.")
