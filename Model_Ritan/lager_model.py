"""Schnittstelle des Models für den Controller."""

from produkt import Product, ProductFactory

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


    def produkt_holen(self, produkt_id: int) -> Product:
        return self._repo.holen(produkt_id)
