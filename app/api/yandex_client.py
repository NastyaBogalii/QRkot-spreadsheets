from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_async_session
from app.core.user import current_superuser
from app.core.yandex_client import YandexDiskClient, get_yandex_client
from app.models.charity_project import CharityProject
from app.services.yandex_api import create_simple_report, format_time_delta

router = APIRouter(prefix='/yandex', tags=['Yandex Disk'])


@router.post(
    '/',
    response_model=str,
    dependencies=[Depends(current_superuser)],
    summary='Создать Excel-отчёт по проектам',
    description='Формирует Excel-отчёт с проектами, '
    'загружает на Яндекс Диск и возвращает публичную ссылку.',
    tags=['Yandex Disk'],
)
async def generate_report(
    session: AsyncSession = Depends(get_async_session),
    yandex_client: YandexDiskClient = Depends(get_yandex_client),
) -> str:
    stmt = select(CharityProject).where(
        CharityProject.fully_invested.is_(True),
        CharityProject.close_date.is_not(None),
    )
    result = await session.execute(stmt)
    projects_orm = result.scalars().all()

    if not projects_orm:
        raise HTTPException(
            status_code=404,
            detail='Нет данных для формирования отчёта (нет закрытых проектов)'
        )

    projects_orm.sort(
        key=lambda p: (p.close_date - p.create_date).total_seconds()
    )

    projects = [
        {
            'name': proj.name,
            'collection_time': format_time_delta(
                proj.close_date - proj.create_date),
            'description': proj.description or '',
        }
        for proj in projects_orm
    ]

    try:
        public_url = await create_simple_report(yandex_client, projects)
        return public_url
    except Exception:
        raise HTTPException(
            status_code=500,
            detail='Не удалось сформировать отчёт. Попробуйте позже.',
        )
