from datetime import datetime

from src.database.cache.base import ICacheRepository
from src.database.objects import FileDTO


class CacheManager:
    def __init__(self, repo: ICacheRepository):
        self.repo = repo

    def check_file(
            self,
            file: FileDTO
    ) -> bool:
        """ return True if project needs update """
        result = self.repo.search_by_id(FileDTO.project_id)
        if not result:
            return True
        project = FileDTO(*result[0])

        if project.last_update != datetime.strptime(FileDTO.last_update, '%Y-%m-%d %H:%M:%S'):
            return True
        return False

    def get_file(self, file: FileDTO) -> FileDTO | None:
        result = self.repo.search_by_id(file.key)
        return FileDTO(*result) if result is not None else None

    def insert_or_update_file(self, file: FileDTO) -> FileDTO:
        if self.repo.check_by_key(file.key):
            self.repo.update_by_key(
                file.key,
                str(file.last_update),
                file.data
            )
        else:
            self.repo.set_data(
                file.key,
                str(file.last_update),
                file.data
            )
        new_file = self.repo.search_by_id(file.key)
        if new_file:
            return FileDTO(*new_file)
        return None

    def delete_file(self, file: FileDTO) -> FileDTO | None:
        if old_file := self.repo.search_by_id(file.key):
            self.repo.delete_by_key(file.key)
            return FileDTO(*old_file)
        return None


if __name__ == '__main__':
    from src.database.cache.sqlite.repo import SQLiteRepository

    cache = CacheManager(SQLiteRepository())
    test_file = FileDTO('124$dev$test/file.txt', '2025-10-20 00:00:00')
    if cache.check_file(test_file):
        cache.insert_or_update_file(test_file)
    print(cache.get_file(test_file))
    print(cache.check_file(test_file))
    print(cache.delete_file(test_file))
