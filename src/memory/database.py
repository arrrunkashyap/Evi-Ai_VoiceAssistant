import sqlite3
from pathlib import Path


class Database:

    def __init__(self, db_path=None):
        if db_path is None:
            db_path = Path(__file__).parent / "evi_memory.db"

        self.db_path = str(db_path)
        self.connection = sqlite3.connect(self.db_path)

    def execute(self, query, parameters=()):
        cursor = self.connection.cursor()
        cursor.execute(query, parameters)
        self.connection.commit()
        return cursor

    def fetch_one(self, query, parameters=()):
        cursor = self.connection.cursor()
        cursor.execute(query, parameters)
        return cursor.fetchone()

    def fetch_all(self, query, parameters=()):
        cursor = self.connection.cursor()
        cursor.execute(query, parameters)
        return cursor.fetchall()

    def close(self):
        self.connection.close()