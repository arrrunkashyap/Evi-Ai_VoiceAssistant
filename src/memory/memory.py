from database import Database


class Memory:

    def __init__(self, database=None):
        self.database = database or Database()
        self._create_table()

    def _create_table(self):
        self.database.execute("""
            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                key TEXT UNIQUE NOT NULL,
                value TEXT NOT NULL
            )
        """)

    def remember(self, key, value):
        self.database.execute(
            """
            INSERT INTO memories (key, value)
            VALUES (?, ?)
            ON CONFLICT(key)
            DO UPDATE SET value = excluded.value
            """,
            (key, value)
        )

    def recall(self, key):
        result = self.database.fetch_one(
            "SELECT value FROM memories WHERE key = ?",
            (key,)
        )

        if result:
            return result[0]

        return None

    def forget(self, key):
        self.database.execute(
            "DELETE FROM memories WHERE key = ?",
            (key,)
        )

    def get_all(self):
        return self.database.fetch_all(
            "SELECT key, value FROM memories ORDER BY id"
        )

    def clear(self):
        self.database.execute("DELETE FROM memories")