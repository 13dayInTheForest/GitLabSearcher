import sqlite3
import pathlib
from contextlib import contextmanager

from src.database.cache.base import ICacheRepository


@contextmanager
def _get_connect(db: str) -> sqlite3.Cursor:
    """ Connection generator """
    connection = sqlite3.connect(db)
    conn = connection.cursor()
    try:
        yield conn
        connection.commit()
    finally:
        connection.close()


class SQLiteRepository(ICacheRepository):
    def __init__(self):
        self.db = f'{
            pathlib.Path(__file__).resolve().parents[1]
        }/cache.db'
        print(self.db)
        self.__db_init()

    def __db_init(self) -> None:
        """ Check database to existing and return cursor"""
        # key = project_id + branch + file_path
        # 234$dev$test_project/folder/main.py
        conn = sqlite3.connect(self.db).cursor()
        conn.execute("""
            CREATE TABLE IF NOT EXISTS cache (
                key TEXT NOT NULL,
                data TEXT NOT NULL,
                last_update DATETIME,
                insert_date DATETIME DEFAULT (datetime('now', '+5 hours')) 
            )""")

    def check_by_key(self, key: str) -> tuple | None:
        with _get_connect(self.db) as conn:
            return conn.execute(f"""
                SELECT last_update
                FROM cache
                WHERE key = '{key}'
            """).fetchone()

    def set_data(self, key: str, data: str, date: str) -> None:
        with _get_connect(self.db) as conn:
            conn.execute(f"""
                INSERT INTO cache (key, data, last_update)
                VALUES (?, ?, ?)
            """, (key, data, date))

    def search_text(self, pattern: str) -> list[tuple] | None:
        with _get_connect(self.db) as conn:
            return conn.execute(f"""
                SELECT key, data
                FROM cache
                WHERE data LIKE '{pattern}'
            """).fetchall()

    def search_in_keys(self, pattern: str) -> list[tuple] | None:
        with _get_connect(self.db) as conn:
            return conn.execute(f"""
                SELECT key, data, last_update
                FROM cache
                WHERE key LIKE '{pattern}'
            """).fetchall()

    def update_by_key(self, key: str, data: str, date: str) -> None:
        with _get_connect(self.db) as conn:
            conn.execute("""
                UPDATE cache
                SET 
                    data = (?),
                    last_update = (?)
                WHERE key = (?)
            """, (data, date, key))

    def delete_by_key(self, key: str) -> None:
        with _get_connect(self.db) as conn:
            conn.execute("""
                DELETE FROM cache
                WHERE key = (?)
            """, (key,))


if __name__ == '__main__':
    cache = SQLiteRepository()
    cache.set_data(
        '123$dev$project_1/utils/main.py',
        'MOCK TEXT FOR EXAMPLE',
        '2025-10-15 00:22:43'
    )
    print(cache.check_by_key('123$dev$project_1/utils/main.py'))
    print(cache.search_text('MOCK_T%'))
    cache.update_by_key(
        '123$dev$project_1/utils/main.py',
        'CHANGED TEXT',
        '2025-10-17 00:00:43'
    )
    print(cache.search_text('%CHANGED%'))
    print(cache.search_in_keys('123$%'))
    cache.delete_by_key('123$dev$project_1/utils/main.py')
