from typing import Optional

from fastapi import HTTPException, status

from app.models.charity_project import CharityProject

PROJECT_NOT_FOUND = 'Проект не найден.'
CLOSED_PROJECT_CANNOT_BE_EDITED = 'Закрытый проект нельзя редактировать!'
FULL_AMOUNT_TOO_LOW = (
    'Нельзя установить значение full_amount меньше уже вложенной суммы.'
)
PROJECT_WITH_INVESTMENTS_CANNOT_BE_DELETED = (
    'В проект были внесены средства, не подлежит удалению!'
)


def ensure_project_exists(project: Optional[CharityProject]) -> None:
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=PROJECT_NOT_FOUND,
        )


def ensure_project_can_be_edited(project: CharityProject) -> None:
    ensure_project_exists(project)
    if project.fully_invested:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=CLOSED_PROJECT_CANNOT_BE_EDITED,
        )


def ensure_full_amount_valid(
    project: CharityProject,
    new_full: int,
) -> None:
    if new_full < project.invested_amount:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=FULL_AMOUNT_TOO_LOW,
        )


def ensure_project_can_be_deleted(project: CharityProject) -> None:
    ensure_project_exists(project)
    if project.invested_amount > 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=PROJECT_WITH_INVESTMENTS_CANNOT_BE_DELETED,
        )
