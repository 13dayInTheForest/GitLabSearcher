from src.database.cache.base import ICacheRepository
from src.database.objects import FileDTO


class CacheManager:
    def __init__(self, repo: ICacheRepository):
        self.repo = repo

    def check_file(self, file: FileDTO) -> bool:
        """ return True if file needs update """
        result = self.repo.search_by_project_id(file.project_id)
        if not result:
            return True

        project = FileDTO(*result)
        if project.last_update != file.last_update:
            return True
        return False

    def check_project(self, project_id: int | str) -> bool:
        """ return True if project needs update """

    def get_file(self, file: FileDTO) -> FileDTO | None:
        """ Get all files info """
        result = self.repo.search_in_keys(file.project_id)
        return FileDTO(*result) if result is not None else None

    def insert_or_update_file(self, file: FileDTO) -> FileDTO:
        """ Insert or update files """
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
        new_file = self.repo.search_by_project_id(file.project_id)
        return FileDTO(*new_file)

    def delete_file(self, file: FileDTO) -> FileDTO | None:
        """ Delete files """
        if old_file := self.repo.search_by_project_id(file.project_id):
            self.repo.delete_by_key(file.key)
            return FileDTO(*old_file)
        return None


if __name__ == '__main__':
    from src.database.cache.sqlite.repo import SQLiteRepository

    repo = SQLiteRepository()
    cache = CacheManager(repo)
    test_file = FileDTO('124$dev$test/file.txt', '2025-10-20 00:10:00')

    if cache.check_file(test_file):
        cache.insert_or_update_file(test_file)
    print(cache.delete_file(test_file))

