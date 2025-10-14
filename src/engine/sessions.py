from requests import Session

from src.database.config import settings


class SessionManager:
    def __init__(self):
        self.session = Session()

    def get_session(self) -> Session:
        self.session.headers.update(
            {'PRIVATE-TOKEN': settings.PRIVATE_TOKEN}
        )
        return self.session


if __name__ == '__main__':
    sm = SessionManager()
    response = sm.get_session()
    print(
        response.get(
            f'{settings.GITLAB_URL}/api/v4/projects?per_page=1',
            verify=False
        )
    )


