from typing import Optional

import httpx
from fastapi import HTTPException, status
from httpx import HTTPStatusError

from app.core.config import settings
from app.core.exceptions import FolderAlreadyExistsError, YandexDiskError

BASE_URL = settings.yandex_disk_base_url
HEADERS_AUTHORIZATION_KEY = (
    {'Authorization': f'OAuth {settings.yandex_disk_token}'})
MIME_TYPE_XLSX = (
    'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')

RESOURCES_PATH = f'{BASE_URL}/resources'
UPLOAD_PATH = f'{RESOURCES_PATH}/upload'
PUBLISH_PATH = f'{RESOURCES_PATH}/publish'


class YandexDiskClient:
    def __init__(self) -> None:
        self._client: Optional[httpx.AsyncClient] = None

    async def __aenter__(self):
        self._client = httpx.AsyncClient(timeout=30.0)
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self._client:
            await self._client.aclose()

    async def _create_folder(self, folder: str) -> None:
        path = f'disk:/{folder}'
        try:
            resp = await self._client.put(
                RESOURCES_PATH,
                headers={HEADERS_AUTHORIZATION_KEY},
                params={'path': path},
            )
            resp.raise_for_status()
        except HTTPStatusError as e:
            if e.response.status_code == httpx.HTTPStatus.CONFLICT:
                raise FolderAlreadyExistsError from e
            raise YandexDiskError from e

    async def create_excel_file(
        self, title: str, folder: str = 'QRKot Reports'
    ) -> tuple[str, str]:
        await self._create_folder(folder)
        file_path = f'disk:/{folder}/{title}.xlsx'

        resp = await self._client.get(
            UPLOAD_PATH,
            headers={HEADERS_AUTHORIZATION_KEY},
            params={'path': file_path, 'overwrite': 'true'},
        )
        resp.raise_for_status()

        upload_url = resp.json().get('href')
        return upload_url, file_path

    async def upload_file(self, upload_url: str, content: bytes) -> None:
        resp = await self._client.put(
            upload_url,
            content=content,
            headers={'Content-Type': MIME_TYPE_XLSX},
        )
        resp.raise_for_status()

    async def publish_file(self, file_path: str) -> str:
        resp_pub = await self._client.put(
            PUBLISH_PATH,
            headers={HEADERS_AUTHORIZATION_KEY},
            params={'path': file_path},
        )
        resp_pub.raise_for_status()

        resp_info = await self._client.get(
            RESOURCES_PATH,
            headers={HEADERS_AUTHORIZATION_KEY},
            params={'path': file_path},
        )
        resp_info.raise_for_status()

        public_url = resp_info.json().get('public_url')
        return public_url


async def get_yandex_client():
    if not settings.yandex_disk_token:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail='Яндекс Диск не настроен: добавьте YANDEX_DISK_TOKEN в .env'
        )
    async with YandexDiskClient() as client:
        yield client
