from fastapi import APIRouter

from app.api import charity_projects, donation, user, yandex_client

main_router = APIRouter()

for router in (
    charity_projects.router,
    donation.router,
    user.router,
    yandex_client.router,
):
    main_router.include_router(router)
