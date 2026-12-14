import sqlite3

DB_PATH = "lager.db"


class Database:
    """Eine gemeinsame Verbindung zur DB (Singleton)."""

    _instance = None

    def __new__(cls, db_path=DB_PATH):
        if cls._instance is None:
            instance = super().__new__(cls)
            instance.path = db_path
            instance.conn = sqlite3.connect(db_path)
            instance.cursor = instance.conn.cursor()
            cls._instance = instance
        elif cls._instance.path != db_path:
            raise RuntimeError(f"Es ist bereits {cls._instance.path} geöffnet.")
        return cls._instance

    def query(self, sql, params=None):
        if params:
            return self.cursor.execute(sql, params)
        return self.cursor.execute(sql)

    def commit(self):
        self.conn.commit()

    def close(self):
        self.conn.close()
        Database._instance = None  