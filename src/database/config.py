from dotenv import load_dotenv
import os

load_dotenv()


class Settings:
    def __init__(self):
        self.GITLAB_URL = os.getenv("GITLAB_URL")
        self.PRIVATE_TOKEN = os.getenv("PRIVATE_TOKEN")

    def __repr__(self):
        return f"<Settings {self.__dict__}>"


settings = Settings()
