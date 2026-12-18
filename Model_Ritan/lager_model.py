# Schnittstelle für den Controller (Model)

from dataclasses import asdict, replace

from produkt import Product, ProductFactory
from fehler import UngueltigeEingabeError, ZuWenigBestandError
from tab_zugriff import ProductRepository


class LagerModel:
    FREI = {"name", "kategorie", "preis", "bestand"} 

    def __init__(self, factory: ProductFactory | None = None):
        self._factory = factory or ProductFactory()
        self._observer = []

    #Observer
    def add_observer(self, callback) -> None:
        """callback() wird nach jeder gespeicherten Änderung aufgerufen."""
        self._observer.append(callback)

    def _benachrichtigen(self) -> None:
        for callback in self._observer:
            callback()

    # User Story 1
    def produkt_anlegen(self, name, kategorie, preis, bestand) -> Product:
        neu = self._factory.create(name, kategorie, preis, bestand)
        gespeichert = self._repo.einfuegen(neu)
        self._benachrichtigen()
        return gespeichert

    
    #User Story 2
    def produkt_bearbeiten(self, produkt_id: int, **aenderungen) -> Product:
        #nur angegebene Felder werden bearbeitet
        unbekannt = set(aenderungen) - self.AENDERBAR
        if unbekannt:
            raise TypeError(f"Nicht änderbare Felder: {', '.join(sorted(unbekannt))}")
        daten = asdict(self._repo.holen(produkt_id)) | aenderungen
        geaendert = self._factory.create(**daten)  #so wie beim anlegen
        self._repo.aktualisieren(geaendert)
        self._benachrichtigen()
        return geaendert

    # User Story 3 
    def produkt_löschen(self, produkt_id: int) -> None:
        self._repo.löschen(produkt_id)
        self._benachrichtigen()

    #User Story 5
    def produkte_suchen(self, begriff) -> list[Product]:
        """Teilbegriff im Namen (Gross-/Kleinschreibung egal); eine Zahl findet auch die ID.
        Leerer Begriff liefert alle Produkte, keine Treffer eine leere Liste."""
        if begriff is None:
            begriff = ""
        if not isinstance(begriff, str):
            raise UngueltigeEingabeError("Suchbegriff muss ein Text sein.")
        begriff = begriff.strip().casefold()
        if not begriff:
            return self.alle_produkte()
        return [p for p in self._repo.alle()
                if begriff in p.name.casefold()
                or (begriff.isdigit() and int(begriff) == p.id)]    
    
    
    # User Story 6
    def alle_produkte(self) -> list[Product]:
        #alle Produkte
        return self._repo.alle()

    def produkt_holen(self, produkt_id: int) -> Product:
        return self._repo.holen(produkt_id)
