from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.charity_base import CharityBase


class CharityProject(CharityBase):
    name: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    def __repr__(self) -> str:
        base_repr = super().__repr__()
        return (
            f'{base_repr}, '
            f'{self.name=!r}, '
            f'{self.description[:66]=}')
