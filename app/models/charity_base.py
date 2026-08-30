from datetime import datetime, timezone

from sqlalchemy import Boolean, CheckConstraint, DateTime, Integer
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base


class CharityBase(Base):
    __abstract__ = True

    create_date: Mapped[datetime] = mapped_column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    close_date: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True,
    )
    full_amount: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )
    invested_amount: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )
    fully_invested: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )

    __table_args__ = (
        CheckConstraint(
            'full_amount > 0',
            name='ck_charity_full_amount_positive',
        ),
        CheckConstraint(
            '0 <= invested_amount <= full_amount',
            name='ck_charity_invested_bounds',
        ),
    )

    def __init__(self, **kwargs):
        if 'invested_amount' not in kwargs:
            kwargs['invested_amount'] = 0
        super().__init__(**kwargs)

    def finalize_if_complete(self) -> None:
        if self.invested_amount >= self.full_amount:
            self.fully_invested = True
            self.close_date = datetime.now(timezone.utc)

    def __repr__(self) -> str:
        base_repr = super().__repr__()
        return (
            f'{base_repr}, '
            f'{self.create_date=!r}, '
            f'{self.close_date=!r}, '
            f'{self.full_amount=}, '
            f'{self.invested_amount=}, '
            f'{self.fully_invested=}')
