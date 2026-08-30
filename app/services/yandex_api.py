import io
from datetime import datetime, timedelta
from typing import Any, Dict, List

import xlsxwriter

from app.core.config import settings
from app.core.yandex_client import YandexDiskClient

TITLE_FORMAT_PARAMS = {'bold': True, 'font_size': 14}
HEADER_FORMAT_PARAMS = {
    'bold': True,
    'bg_color': '#2F75B5',
    'font_color': 'white',
    'border': 1,
    'align': 'center',
}
CELL_FORMAT_PARAMS = {'border': 1, 'align': 'center'}
TOTAL_FORMAT_PARAMS = {
    'bold': True,
    'bg_color': '#D9E1F2',
    'border': 1,
    'align': 'center',
}

HEADERS = ['Название проекта', 'Время сбора', 'Описание']

MAX_ROWS_PER_SHEET = 1_000_000
MAX_COLS_PER_SHEET = 16_384


def format_time_delta(delta: timedelta) -> str:
    total_seconds = int(delta.total_seconds())
    days = total_seconds // 86400
    remaining = total_seconds % 86400

    hours = remaining // 3600
    minutes = (remaining % 3600) // 60

    if days > 0:
        return f'{days} дн. {hours} ч.'
    return f'{hours} ч. {minutes} мин.'


async def create_simple_report(
    yandex_client: YandexDiskClient,
    projects: List[Dict[str, Any]],
) -> str:
    if len(projects) >= MAX_ROWS_PER_SHEET:
        raise ValueError(
            (f'Количество проектов ({len(projects)}) '
             f'превышает лимит строк на листе ({MAX_ROWS_PER_SHEET})')
        )
    if len(HEADERS) >= MAX_COLS_PER_SHEET:
        raise ValueError('Количество колонок превышает лимит Яндекс Диска')

    now_str = datetime.now().strftime(settings.report_format)
    safe_name = (
        f'report_{now_str}'.replace(
            ':', '-').replace(' ', '_').replace('/', '-'))

    upload_url, file_path = await yandex_client.create_excel_file(
        safe_name,
        folder='QRKot Reports',
    )

    output = io.BytesIO()
    workbook = xlsxwriter.Workbook(output)
    worksheet = workbook.add_worksheet('Projects')

    title_format = workbook.add_format(TITLE_FORMAT_PARAMS)
    header_format = workbook.add_format(HEADER_FORMAT_PARAMS)
    cell_format = workbook.add_format(CELL_FORMAT_PARAMS)
    total_format = workbook.add_format(TOTAL_FORMAT_PARAMS)

    worksheet.merge_range(
        'A1:C1', f'Отчёт по проектам — {now_str}', title_format)

    for col, header in enumerate(HEADERS):
        worksheet.write(1, col, header, header_format)

    for row_number, proj in enumerate(projects, start=2):
        if not isinstance(proj, dict):
            raise TypeError(
                'Каждый элемент projects должен быть словарем, '
                f'получен {type(proj)}'
            )

        worksheet.write(
            row_number, 0, proj.get('name', ''), cell_format)
        worksheet.write(
            row_number, 1, proj.get('collection_time', ''), cell_format)
        worksheet.write(
            row_number, 2, proj.get('description', ''), cell_format)

    total_row = len(projects) + 2
    worksheet.write(total_row, 0, 'Всего проектов:', total_format)
    worksheet.write(total_row, 1, len(projects), total_format)

    worksheet.set_column('A:A', 25)
    worksheet.set_column('B:B', 20)
    worksheet.set_column('C:C', 40)

    workbook.close()
    output.seek(0)

    await yandex_client.upload_file(upload_url, output.getvalue())
    return await yandex_client.publish_file(file_path)
