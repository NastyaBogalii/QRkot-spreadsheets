from sqlalchemy import ForeignKey, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.charity_base import CharityBase


class Donation(CharityBase):
    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('user.id', ondelete='CASCADE'),
        nullable=False,
        index=True,
        comment='ID пользователя, который сделал пожертвование',
    )
    comment: Mapped[str | None] = mapped_column(Text, nullable=True)

    def __repr__(self) -> str:
        base_repr = super().__repr__()
        return (
            f'{base_repr}, '
            f'{self.comment[:66]=}'
            f'{self.user_id=}')
