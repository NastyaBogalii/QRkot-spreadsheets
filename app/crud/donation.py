from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base_crud import BaseCRUD
from app.models.donation import Donation


class DonationCRUD(BaseCRUD[Donation]):
    def __init__(self) -> None:
        super().__init__(Donation)

    async def get_by_user_id(
        self,
        session: AsyncSession,
        user_id: int,
    ) -> list[Donation]:
        return (
            await session.execute(
                select(Donation).where(Donation.user_id == user_id)
            )).scalars().all()


donation_crud = DonationCRUD()
