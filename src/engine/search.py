from requests import Session
import urllib.parse

from src.database.config import settings
from src.engine.cache.manager import CacheManager
from src.database.objects import FileDTO


class SearchEngine:
    def __init__(self, session: Session, cache: CacheManager):
        self.session = session
        self.cache = cache

    def __digger(
            self,
            project_id: int,
            __path: str = '',
            ref: str = 'dev'
    ) -> list:
        """ Searching for project files and save them into db"""

        files = self.session.get(
            f'{settings.GITLAB_URL}/api/v4/projects/'
            f'{project_id}/repository/tree?ref={ref}&path={__path}'
        ).json()

        # dict = Error
        if isinstance(files, dict):
            if ref != 'main':
                return self.__digger(project_id, __path, 'main')
            raise Exception('Nothing found')

        for file in files:
            if file['type'] == "tree":
                self.__digger(project_id, file['path'])
                continue

            encoded_file_path = urllib.parse.quote(file['path'], safe="")
            raw_file = self.session.get(
                f'https://gitlab.local.iti.domain/api/v4/projects/'
                f'{project_id}/repository/files/{encoded_file_path}/raw?ref={ref}'
            ).text

            last_update = self.session.get(
                f'https://gitlab.local.iti.domain/api/v4/projects/'
                f'{project_id}/repository/commits?'
                f'path={file["path"]}&per_page=1&ref_name={ref}'
            ).json()[0]['created_at']

            current_file = FileDTO(
                key=f"{project_id}${ref}${file['path']}$",
                last_update=last_update,
                data=raw_file
            )
            if self.cache.check_file(current_file):
                self.cache.insert_or_update_file(current_file)

    def __updater(self):
        """ Main function of updates """
        all_gitlab = self.session.get(
            'https://gitlab.local.iti.domain/api/v4/projects?per_page=1000&page=1'
        ).json()

        for project in all_gitlab:
            if project['namespace']['name'] != 'UCL_DE_DEV_TEAM':
                continue

            self.__digger(project['id'])

    def search(self, pattern: str, update_db: bool = False):
        if not pattern:
            raise Exception('Pattern field is empty!')

        if update_db:
            pass


