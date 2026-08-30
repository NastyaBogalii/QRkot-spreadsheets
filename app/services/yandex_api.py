from datetime import timedelta
import io
from datetime import datetime
from typing import List, Dict, Any
import xlsxwriter

from app.core.config import settings
from app.core.yandex_client import YandexDiskClient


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
    now_str = datetime.now().strftime(settings.report_format)
    safe_name = (
        f'report_{now_str}'
        .replace(':', '-')
        .replace(' ', '_')
        .replace('/', '-')
    )

    upload_url, file_path = await yandex_client.create_excel_file(
        safe_name, folder='QRKot Reports'
    )

    output = io.BytesIO()
    workbook = xlsxwriter.Workbook(output)
    worksheet = workbook.add_worksheet('Projects')

    title_format = workbook.add_format({'bold': True, 'font_size': 14})
    header_format = workbook.add_format({
        'bold': True,
        'bg_color': '#2F75B5',
        'font_color': 'white',
        'border': 1,
        'align': 'center',
    })
    cell_format = workbook.add_format({'border': 1, 'align': 'center'})
    total_format = workbook.add_format({
        'bold': True,
        'bg_color': '#D9E1F2',
        'border': 1,
        'align': 'center',
    })

    worksheet.merge_range(
        'A1:C1', f'Отчёт по проектам — {now_str}', title_format)

    headers = ['Название проекта', 'Время сбора', 'Описание']
    for col, h in enumerate(headers):
        worksheet.write(1, col, h, header_format)

    start_row = 2
    for row_idx, proj in enumerate(projects):
        row = start_row + row_idx
        worksheet.write(row, 0, proj.get('name', ''), cell_format)
        worksheet.write(row, 1, proj.get('collection_time', ''), cell_format)
        worksheet.write(row, 2, proj.get('description', ''), cell_format)

    total_row = start_row + len(projects)
    worksheet.write(total_row, 0, 'Всего проектов:', total_format)
    worksheet.write(total_row, 1, len(projects), total_format)

    worksheet.set_column('A:A', 25)
    worksheet.set_column('B:B', 20)
    worksheet.set_column('C:C', 40)

    workbook.close()
    output.seek(0)

    await yandex_client.upload_file(upload_url, output.getvalue())
    public_url = await yandex_client.publish_file(file_path)

    return public_url
