class YandexDiskError(Exception):
    """Общее исключение для ошибок Яндекс Диска (не зависит от httpx)."""


class FolderAlreadyExistsError(YandexDiskError):
    """Папка уже существует — это не ошибка сервиса, а ожидаемая ситуация."""
