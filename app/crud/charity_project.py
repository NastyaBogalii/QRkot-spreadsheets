from app.crud.base_crud import BaseCRUD
from app.models.charity_project import CharityProject


class CharityProjectCRUD(BaseCRUD[CharityProject]):
    def __init__(self) -> None:
        super().__init__(CharityProject)


charity_project_crud = CharityProjectCRUD()
