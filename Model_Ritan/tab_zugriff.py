import sqlite3
from dataclasses import replace
from data import verbinden
from data_conn import DB_PATH
from fehler import DoppelterNameError, ProduktNichtGefundenError
from produkt import Product


class ProductRepository: # Tabellen Lese-/Schreibzugriff
    def __init__(self, db_pfad=DB_PATH):
        self._db = verbinden(db_pfad)
        self._conn = self._db.conn
        self._conn.row_factory = sqlite3.Row

    def einfuegen(self, p: Product) -> Product:
        self._name_pruefen(p)
        try:
            with self._conn:  # commit wenn funktionirtz
                cursor = self._conn.execute(
                    "INSERT INTO produkt (name, kategorie, preis, bestand)"
                    " VALUES (?,?,?,?)",
                    self._werte(p))
        except sqlite3.IntegrityError as e:
            raise DoppelterNameError(f"'{p.name}' existiert bereits.") from e
        return replace(p, id=cursor.lastrowid)

    def aktualisieren(self, p: Product) -> None:
        self._name_pruefen(p)
        try:
            with self._conn:
                cursor = self._conn.execute(
                    "UPDATE produkt SET name=?, kategorie=?, preis=?, bestand=?"
                    " WHERE id=?",
                    (*self._werte(p), p.id))
        except sqlite3.IntegrityError as e:
            raise DoppelterNameError(f"'{p.name}' existiert bereits.") from e
        if cursor.rowcount == 0:
            raise ProduktNichtGefundenError(f"Kein Produkt mit ID {p.id}.")

    def holen(self, produkt_id: int) -> Product:
        zeile = self._conn.execute(
            "SELECT * FROM produkt WHERE id=?", (produkt_id,)).fetchone()
        if zeile is None:
            raise ProduktNichtGefundenError(f"Kein Produkt mit ID {produkt_id}.")
        return Product(**dict(zeile))

    def alle(self) -> list[Product]:
        zeilen = self._conn.execute("SELECT * FROM produkt ORDER BY id").fetchall()
        return [Product(**dict(z)) for z in zeilen]

    def loeschen(self, produkt_id: int) -> None:
        with self._conn:
            cursor = self._conn.execute("DELETE FROM produkt WHERE id=?", (produkt_id,))
        if cursor.rowcount == 0:
            raise ProduktNichtGefundenError(f"Kein Produkt mit ID {produkt_id}.")

    def schliessen(self) -> None:
        self._db.close()

    def _name_pruefen(self, p):
        # NOCASE um Esel/esel als gleiches Wort anzuerkennen
        for produkt_id, name in self._conn.execute("SELECT id, name FROM produkt"):
            if produkt_id != p.id and name.casefold() == p.name.casefold():
                raise DoppelterNameError(f"'{p.name}' existiert bereits.")

    @staticmethod
    def _werte(p):
        return (p.name, p.kategorie, p.preis, p.bestand)
