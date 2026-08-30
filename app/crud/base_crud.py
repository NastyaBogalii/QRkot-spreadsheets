from typing import Any, Dict, Generic, List, Optional, Type, TypeVar

from sqlalchemy import asc, select
from sqlalchemy.ext.asyncio import AsyncSession

ModelT = TypeVar('ModelT')


class BaseCRUD(Generic[ModelT]):
    def __init__(self, model: Type[ModelT]) -> None:
        self.model = model

    async def create(
        self,
        session: AsyncSession,
        data: Any,
    ) -> ModelT:
        instance = self.model(**data.model_dump())
        session.add(instance)
        return instance

    async def get_by_id(
        self,
        session: AsyncSession,
        item_id: int,
    ) -> Optional[ModelT]:
        return (
            await session.execute(
                select(self.model).where(self.model.id == item_id)
            )
        ).scalars().first()

    async def list_all(
        self,
        session: AsyncSession,
    ) -> List[ModelT]:
        return (await session.execute(select(self.model))).scalars().all()

    async def delete(
        self,
        session: AsyncSession,
        instance: ModelT,
    ) -> ModelT:
        session.delete(instance)
        return instance

    async def update(
        self,
        session: AsyncSession,
        instance: ModelT,
        update_data: Dict[str, Any],
    ) -> ModelT:
        for field, value in update_data.items():
            setattr(instance, field, value)
        return instance

    async def get_open(
        self,
        session: AsyncSession,
        order_by_column: Optional[str] = None,
    ) -> List[ModelT]:
        query = select(self.model).where(self.model.fully_invested.is_(False))

        if order_by_column is not None:
            query = query.order_by(asc(order_by_column))

        return (await session.execute(query)).scalars().all()
