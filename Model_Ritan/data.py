"""Nur einmal zum ausfrühren:  Erstellt .db und fügt anfangsdaten hinzu (mal soll ja später mehr hinzufügen)"""

if __package__: 
    from .data_conn import DB_PATH, Database
else:  # direkt starten
    from data_conn import DB_PATH, Database


SCHEMA = """
CREATE TABLE IF NOT EXISTS produkt (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    name      TEXT    NOT NULL UNIQUE COLLATE NOCASE,
    kategorie TEXT    NOT NULL,
    preis     REAL    NOT NULL,  
    bestand   INTEGER NOT NULL
);
"""

DATEN = [
    ("Haribo Goldbären", "Süßwaren", 1.49, 40),
    ("M&Ms Peanut", "Süßwaren", 2.29, 25),
    ("Milka Alpenmilch", "Süßwaren", 1.79, 30),
    ("Manner Schnitten", "Süßwaren", 1.29, 50),
    ("Kelly Chips Classic", "Snacks", 2.49, 18),
    ("Soletti Salzstangen", "Snacks", 1.19, 0),
    ("Manner Mozartkugeln", "Süßwaren", 4.99, 15),
    ("Mars Riegel", "Süßwaren", 0.99, 60),
    ("Snickers", "Süßwaren", 0.99, 72),
    ("Twix", "Süßwaren", 0.99, 55),
    ("Bounty", "Süßwaren", 0.99, 34),
    ("KitKat", "Süßwaren", 1.09, 48),
    ("Kinder Riegel", "Süßwaren", 2.99, 26),
    ("Kinder Bueno", "Süßwaren", 1.29, 44),
    ("Toblerone", "Süßwaren", 2.49, 20),
    ("Ritter Sport Nuss", "Süßwaren", 1.69, 33),
    ("Ferrero Rocher", "Süßwaren", 4.49, 12),
    ("Maoam Kaubonbons", "Süßwaren", 1.39, 27),
    ("Skittles", "Süßwaren", 1.59, 3),
    ("PEZ Nachfüllpackung", "Süßwaren", 1.19, 38),
    ("Ricola Kräuterbonbons", "Süßwaren", 2.19, 0),
    ("Pringles Original", "Snacks", 2.99, 22),
    ("Lay's Gesalzen", "Snacks", 2.29, 19),
    ("Kelly Erdnuss Snips", "Snacks", 1.99, 31),
    ("Soletti Brezel", "Snacks", 1.39, 24),
    ("Funny-frisch Chipsfrisch", "Snacks", 2.19, 17),
    ("Doritos Nacho Cheese", "Snacks", 2.49, 21),
    ("TUC Cracker", "Snacks", 1.49, 36),
    ("Ültje Erdnüsse gesalzen", "Snacks", 2.79, 14),
    ("Seeberger Studentenfutter", "Snacks", 3.49, 9),
    ("Popcorn süß", "Snacks", 1.69, 4),
    ("Kelly Popcorn salzig", "Snacks", 1.79, 16),
    ("Wasabi Erdnüsse", "Snacks", 2.39, 2),
    ("Cashewkerne geröstet", "Snacks", 3.99, 11),
    ("Reiswaffeln Paprika", "Snacks", 1.59, 0),
    ("Beef Jerky Classic", "Snacks", 3.79, 8),
]


def verbinden(db_pfad=DB_PATH):
    """Holt die Verbindung und legt die Tabelle an, falls sie fehlt."""
    db = Database(db_pfad)
    db.conn.executescript(SCHEMA)
    return db


def daten_einfuegen(db):
    """Füllt die Tabelle, falls leer"""
    if db.query("SELECT COUNT(*) FROM produkt").fetchone()[0] > 0:
        return
    with db.conn:
        db.conn.executemany(
            "INSERT INTO produkt (name, kategorie, preis, bestand) VALUES (?, ?, ?, ?)",
            DATEN)


if __name__ == "__main__":
    db = verbinden()
    daten_einfuegen(db)
    for id, name, kategorie, preis, bestand in db.query("SELECT * FROM produkt"):
        print(f"{id:>3}  {name:<28} {kategorie:<10} {preis:>6.2f} €  Bestand: {bestand}")
    db.close()