from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.validators import (ensure_full_amount_valid,
                                ensure_project_can_be_deleted,
                                ensure_project_can_be_edited,
                                ensure_project_exists)
from app.core.config import settings
from app.core.db import get_async_session
from app.core.user import current_superuser
from app.crud.charity_project import charity_project_crud
from app.crud.donation import donation_crud
from app.schemas.charity_project import (CharityProjectCreate,
                                         CharityProjectDB,
                                         CharityProjectUpdate)
from app.services.investment import invest

router = APIRouter(prefix='/charity_project', tags=['charity_projects'])


@router.get('/',
            response_model=list[CharityProjectDB],
            response_model_exclude_none=True,
            summary='Возвращает список всех проектов.',
            description=(
                f'{settings.ALL_USERS} '
                'Возвращает список всех проектов.'))
async def list_charity_projects(
    session: AsyncSession = Depends(get_async_session),
):
    return await charity_project_crud.list_all(session)


@router.post(
    '/',
    response_model=CharityProjectDB,
    status_code=status.HTTP_200_OK,
    response_model_exclude_none=True,
    dependencies=[Depends(current_superuser)],
    summary='Создание благотворительного проекта.',
    description=(
        f'{settings.SUPER_ONLY}' +
        'Создаёт благотворительный проект.'
    ))
async def create_charity_project(
    project_data: CharityProjectCreate,
    session: AsyncSession = Depends(get_async_session),
):
    project = await charity_project_crud.create(session, project_data)
    session.add_all(invest(project, await donation_crud.get_open(session)))
    await session.commit()
    await session.refresh(project)
    return project


@router.get('/{project_id}', response_model=CharityProjectDB)
async def get_charity_project(
    project_id: int,
    session: AsyncSession = Depends(get_async_session)
):
    project = await charity_project_crud.get_by_id(session, project_id)
    ensure_project_exists(project)
    return project


@router.patch('/{project_id}',
              response_model=CharityProjectDB,
              dependencies=[Depends(current_superuser)],
              summary='Редактирование проекта.',
              description=(
                  f'{settings.SUPER_ONLY} '
                  'Закрытый проект нельзя редактировать. '
                  'Нельзя установить требуемую сумму меньше уже вложенной.'))
async def update_charity_project(
    project_id: int,
    project_data: CharityProjectUpdate,
    session: AsyncSession = Depends(get_async_session),
):
    project = await charity_project_crud.get_by_id(session, project_id)
    ensure_project_can_be_edited(project)
    update_dict = project_data.model_dump(exclude_unset=True)
    if 'full_amount' in update_dict:
        new_full = update_dict['full_amount']
        ensure_full_amount_valid(project, new_full)
        project.full_amount = new_full
        project.finalize_if_complete()
    updated = await charity_project_crud.update(session, project, update_dict)
    await session.commit()
    await session.refresh(updated)
    return updated


@router.delete('/{project_id}',
               response_model=CharityProjectDB,
               dependencies=[Depends(current_superuser)],
               summary='Удаление проекта.',
               description=(
                   f'{settings.SUPER_ONLY} '
                   'Удаляет проект. Нельзя удалить проект, '
                   'в который уже были инвестированы средства, '
                   'его можно только закрыть.'))
async def delete_charity_project(
    project_id: int,
    session: AsyncSession = Depends(get_async_session),
):
    project = await charity_project_crud.get_by_id(session, project_id)
    ensure_project_can_be_deleted(project)
    deleted = await charity_project_crud.delete(session, project)
    await session.commit()
    return deleted
