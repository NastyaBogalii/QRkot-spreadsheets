from typing import List

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.db import get_async_session
from app.core.user import current_superuser, current_user
from app.crud.charity_project import charity_project_crud
from app.crud.donation import donation_crud
from app.models.user import User
from app.schemas.donation import DonationCreate, DonationDB, DonationFullInfoDB
from app.services.investment import invest

router = APIRouter(prefix='/donation', tags=['donations'])


@router.get('/',
            response_model=List[DonationFullInfoDB],
            response_model_exclude_none=True,
            dependencies=[Depends(current_superuser)],
            summary='Возвращает список пожертвований.',
            description=(
                f'{settings.SUPER_ONLY} '
                'Возвращает список пожертвований.'))
async def list_donations(
    session: AsyncSession = Depends(get_async_session),
):
    return await donation_crud.list_all(session)


@router.get(
    '/my',
    response_model=list[DonationDB],
    response_model_exclude_none=True,
    summary='Возвращает все пожертвования выполняющего запрос пользователя.',
    description=(
        f'{settings.AUTH_ONLY} '
        'Возвращает список пожертвований пользователя, выполняющего запрос.'
    ),
)
async def my_donations(
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_user),
):
    donations = await donation_crud.get_by_user_id(session, user.id)
    return donations


@router.post(
    '/',
    response_model=DonationDB,
    status_code=status.HTTP_200_OK,
    response_model_exclude_none=True,
    summary='Сделать пожертвование.',
    description=(
        f'{settings.AUTH_ONLY}' +
        'Сделать пожертвование.'
    ),
)
async def create_donation(
    donation_data: DonationCreate,
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_user),
):
    new_donation = await donation_crud.create(session, donation_data)
    new_donation.user_id = user.id
    invest(new_donation, await charity_project_crud.get_open(session))
    await session.commit()
    await session.refresh(new_donation)
    return new_donation
