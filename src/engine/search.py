from requests import Session

from src.database.config import settings
from src.engine.cache import CacheManager

class SearchEngine:
    def __init__(self, session: Session, cache: CacheManager):
        self.session = session
        self.cache = cache

    def __digger(
            self,
            project_id: int,
            match: str,
            __path: str = '',
            ref: str = 'dev'
    ) -> list:
        """ Searching for project files and save them into db"""
        if not match:
            raise Exception('Text field is empty!')

        files = self.session.get(
            f'{settings.GITLAB_URL}/api/v4/projects/'
            f'{project_id}/repository/tree?ref={ref}&path={__path}'
        ).json()

        if isinstance(files, dict):
            if ref != 'main':
                return self.__digger(project_id, match, __path, 'main')
            print('бляяяяя')
            return ['ОшибОчка']

        matches = []
        for file in files:
            file_name = file['name']
            file_type = file['type']

            if file_type == "tree":
                matches.extend(self.__digger(session, project_id, match, __path + f'{file_name}/', ref))
                continue

            encoded_file_path = urllib.parse.quote(__path + file_name, safe="")
            raw_file = session.get(
                f'https://gitlab.local.iti.domain/api/v4/projects/'
                f'{project_id}/repository/files/{encoded_file_path}/raw?ref={ref}'
            ).text.split('\n')

            for row in range(len(raw_file)):
                if match.lower() in raw_file[row].lower():
                    matches.append(
                        {
                            'row': row,
                            'path': __path + file_name,
                            'ref': ref,
                            'text': raw_file[row]
                        }
                    )
        return matches

