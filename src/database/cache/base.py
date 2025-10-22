from abc import ABC, abstractmethod


class ICacheRepository(ABC):
    @abstractmethod
    def check_by_key(self, key: str) -> tuple:
        pass

    @abstractmethod
    def set_data(self, key: str, data: str, date: str) -> None:
        pass

    @abstractmethod
    def search_text(self, pattern: str) -> list[tuple] | None:
        pass

    @abstractmethod
    def update_by_key(self, key: str, data: str, date: str) -> None:
        pass

    @abstractmethod
    def search_in_keys(self, pattern: str) -> list[tuple] | None:
        pass

    @abstractmethod
    def search_by_project_id(self, project_id: str | int) -> tuple | None:
        pass

    @abstractmethod
    def delete_by_key(self, key: str) -> None:
        pass


