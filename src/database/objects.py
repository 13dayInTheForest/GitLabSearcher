from dataclasses import dataclass
from datetime import datetime


@dataclass
class FileDTO:
    key: str
    last_update: str
    data: str = ''
    project_id: int = 0
    branch: str = 'dev'
    path: str = '/'
    file_name: str = ''
    format: str = ''
    absolute_path: str = 'path + file_name + format'

    def __post_init__(self):
        self.last_update: datetime = datetime.strptime(
            str(self.last_update), '%Y-%m-%d %H:%M:%S'
        )
        # Unpack data
        project_data = self.key.split('$')
        try:
            self.project_id = int(project_data[0])
            self.branch = project_data[1]
            self.absolute_path = project_data[2]
            self.path = self.absolute_path[0:self.absolute_path.rfind('/')]
            self.file_name, self.format = self.absolute_path.split('/')[-1].split('.')
        except Exception as e:
            raise Exception(f'Cache Key Error:\n{e}')





