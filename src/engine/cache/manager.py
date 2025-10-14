from src.database.cache.base import ICacheRepository


class CacheManager:
    def __init__(self, repo: ICacheRepository):
        self.repo = repo

    def check_project(
            self,
            project_id: int | str,
            last_update: str,
            ref: str = 'dev'
    ) -> bool:
        """ return False if project needs update """
        project = self.repo.search_in_keys(f'{project_id}$%')
        print(project)
        return bool(project)


if __name__ == '__main__':
    from src.database.cache.sqlite.repo import SQLiteRepository

    cache = CacheManager(SQLiteRepository())
    print(cache.check_project('123', '2025-10-17 00:00:43'))
