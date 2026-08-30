from sqlalchemy import select

from app.crud.base_crud import BaseCRUD
from app.models.charity_project import CharityProject


class CharityProjectCRUD(BaseCRUD[CharityProject]):
    def __init__(self) -> None:
        super().__init__(CharityProject)

    async def get_closed_fully_invested_projects(
            self, session) -> list[CharityProject]:
        return (
            await session.execute(
                select(self.model).where(
                    self.model.fully_invested.is_(True)
                )
            )
        ).scalars().all()


charity_project_crud = CharityProjectCRUD()
