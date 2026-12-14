
import math
from dataclasses import dataclass

from fehler import UngueltigeEingabeError


@dataclass(frozen=True)
class Product:
    id: int | None  # None,solangs nicht in der db gespeichert ist - db gibt id automatisch
    name: str
    kategorie: str
    preis: float
    bestand: int


class ProductFactory:
    """Prüft Werte nur richtige Produkte werden erzeugt"""

    def create(self, name, kategorie, preis, bestand, id=None) -> Product:
        return Product(
            id=id,
            name=self._text(name, "Name"),
            kategorie=self._text(kategorie, "Kategorie"),
            preis=self._preis(preis),
            bestand=self._menge(bestand, "Bestand"),
        )

    @staticmethod
    def _text(wert, feld):
        if not isinstance(wert, str) or not wert.strip():
            raise UngueltigeEingabeError(f"{feld} darf nicht leer sein.")
        return wert.strip()

    @staticmethod
    def _preis(wert):
        # bool extra sonst wird true als 1 akzeptiert
        if (isinstance(wert, bool) or not isinstance(wert, (int, float))
                or not math.isfinite(wert) or wert <= 0):
            raise UngueltigeEingabeError("Preis muss eine Zahl größer als 0 sein.")
        return float(wert)

    @staticmethod
    def _menge(wert, feld):
        if isinstance(wert, bool) or not isinstance(wert, int) or wert < 0:
            raise UngueltigeEingabeError(f"{feld} muss eine ganze Zahl ab 0 sein.")
        return wert
