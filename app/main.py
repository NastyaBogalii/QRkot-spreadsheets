from fastapi import FastAPI, Request
from sqlalchemy.exc import IntegrityError
from starlette.responses import JSONResponse
from starlette.status import (HTTP_400_BAD_REQUEST,
                              HTTP_500_INTERNAL_SERVER_ERROR)

from app.api.routers import main_router
from app.core.init_db import create_admin

app = FastAPI(
    title='Благотворительный фонд поддержки котиков QRKot',
    description='Сервис для поддержки котиков',
    version='0.1.0',
)


@app.exception_handler(IntegrityError)
async def integrity_error_handler(request: Request, exc: IntegrityError):
    error_text = str(exc)
    if ('charityproject.name' in error_text or
       'CharityProject.name' in error_text):
        return JSONResponse(
            status_code=HTTP_400_BAD_REQUEST,
            content={'detail': 'Проект с таким именем уже существует!'},
        )
    return JSONResponse(
        status_code=HTTP_500_INTERNAL_SERVER_ERROR,
        content={'detail': 'Произошла ошибка базы данных'},
    )


app.include_router(main_router)


@app.on_event('startup')
async def startup():
    await create_admin()
