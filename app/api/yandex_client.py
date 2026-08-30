from fastapi import APIRouter, Depends, HTTPException, status
from httpx import HTTPError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_async_session
from app.core.exceptions import YandexDiskError
from app.core.user import current_superuser
from app.core.yandex_client import YandexDiskClient, get_yandex_client
from app.crud.charity_project import charity_project_crud
from app.services.yandex_api import create_simple_report, format_time_delta

router = APIRouter(prefix='/yandex', tags=['Yandex Disk'])


@router.post(
    '/',
    response_model=str,
    dependencies=[Depends(current_superuser)],
    summary='Создать Excel-отчёт по проектам',
    description='Формирует Excel-отчёт с проектами, загружает на Яндекс Диск '
    'и возвращает публичную ссылку.',
    tags=['Yandex Disk'],
)
async def generate_report(
    session: AsyncSession = Depends(get_async_session),
    yandex_client: YandexDiskClient = Depends(get_yandex_client),
) -> str:
    projects_orm = (
        await charity_project_crud.get_closed(session))

    projects_orm.sort(
        key=lambda p: (p.close_date - p.create_date).total_seconds(),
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
        return await create_simple_report(yandex_client, projects)
    except (YandexDiskError, HTTPError) as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f'{e}'
        ) from e
