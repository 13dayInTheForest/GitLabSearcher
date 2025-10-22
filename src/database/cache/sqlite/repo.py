import sqlite3
from contextlib import contextmanager
import os

from src.database.cache.base import ICacheRepository

db_path = os.path.dirname(os.path.abspath(__file__))


class SQLiteRepository(ICacheRepository):
    def __init__(self):
        self.db = db_path + r'\cache.db'
        self.__db_init()

    @contextmanager
    def __get_connect(self) -> sqlite3.Cursor:
        """ Connection generator """
        connection = sqlite3.connect(self.db)
        conn = connection.cursor()
        try:
            yield conn
            connection.commit()
        finally:
            connection.close()

    def __db_init(self) -> None:
        """ Check database to existing and return cursor"""
        # key = project_id + branch + file_path
        # 234$dev$test_project/folder/main.py
        conn = sqlite3.connect(self.db).cursor()
        conn.execute("""
            CREATE TABLE IF NOT EXISTS cache (
                key TEXT NOT NULL,
                last_update DATETIME,
                data TEXT NOT NULL,
                insert_date DATETIME DEFAULT (datetime('now', '+5 hours')) 
            )""")

    def check_by_key(self, key: str) -> tuple | None:
        with self.__get_connect() as conn:
            result = conn.execute(f"""
                SELECT last_update
                FROM cache
                WHERE key = '{key}'
            """).fetchone()
        return result if result else None

    def set_data(self, key: str, date: str, data: str) -> None:
        with self.__get_connect() as conn:
            conn.execute(f"""
                INSERT INTO cache (key, last_update, data)
                VALUES (?, ?, ?)
            """, (key, date, data))

    def search_text(self, pattern: str) -> list[tuple] | None:
        with self.__get_connect() as conn:
            result = conn.execute(f"""
                SELECT key, last_update, data
                FROM cache
                WHERE data LIKE '{pattern}'
            """).fetchall()
        return result if result else None

    def search_in_keys(self, pattern: str) -> list[tuple] | None:
        with self.__get_connect() as conn:
            result = conn.execute(f"""
                SELECT key, last_update, data
                FROM cache
                WHERE key LIKE '{pattern}'
            """).fetchall()
        return result if result else None

    def search_by_project_id(self, project_id: str | int) -> tuple | None:
        result = self.search_in_keys(f'{project_id}$%')
        return result[0] if result is not None else None

    def update_by_key(self, key: str, date: str, data: str) -> None:
        with self.__get_connect() as conn:
            conn.execute("""
                UPDATE cache
                SET 
                    data = (?),
                    last_update = (?)
                WHERE key = (?)
            """, (data, date, key))

    def delete_by_key(self, key: str) -> None:
        with self.__get_connect() as conn:
            conn.execute("""
                DELETE FROM cache
                WHERE key = (?)
            """, (key,))


if __name__ == '__main__':
    cache = SQLiteRepository()
    cache.set_data(
        '123$dev$project_1/utils/main.py',
        '2025-10-15 00:22:43',
        'MOCK TEXT FOR EXAMPLE'
    )
    print(cache.check_by_key('123$dev$project_1/utils/main.py'))
    print(cache.search_text('MOCK_T%'))
    cache.update_by_key(
        '123$dev$project_1/utils/main.py',
        '2025-10-17 00:00:43',
        'CHANGED TEXT'
    )
    print(cache.search_text('%CHANGED%'))
    print(cache.search_by_project_id('124'))
    cache.delete_by_key('123$dev$project_1/utils/main.py')
