from pathlib import Path
from typing import ClassVar, Optional

from pydantic import EmailStr
from pydantic_settings import BaseSettings

BASE_DIR = Path(__file__).resolve().parent.parent
DB_FILENAME = 'qrkot_charity.db'
DB_PATH = BASE_DIR / DB_FILENAME


class Settings(BaseSettings):
    DATABASE_URL: str = 'sqlite+aiosqlite:///{DB_PATH}'
    secret_key: str = 'SECRET'
    token_lifetime: int = 3600
    token_url: str = 'auth/jwt/login'
    password_length: int = 3
    admin_email: Optional[EmailStr] = None
    admin_password: Optional[str] = None
    auth_backend_name: ClassVar[str] = 'jwt'
    SUPER_ONLY: ClassVar[str] = '__Только для суперюзеров:__ '
    AUTH_ONLY: ClassVar[str] = '__Только для авторизованных пользователей:__ '
    ALL_USERS: ClassVar[str] = '__Для всех пользователей:__ '
    yandex_disk_token: Optional[str] = None
    report_format: str = '%Y/%m/%d %H:%M:%S'
    yandex_disk_base_url: str = 'https://cloud-api.yandex.net/v1/disk'


settings = Settings()
