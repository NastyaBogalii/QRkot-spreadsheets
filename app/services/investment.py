from typing import Iterable

from app.models.charity_base import CharityBase


def invest(
    target: CharityBase,
    sources: Iterable[CharityBase],
) -> list[CharityBase]:
    changed_sources: list[CharityBase] = []
    for source in sources:
        changed_sources.append(source)
        transfer = min(
            target.full_amount - target.invested_amount,
            source.full_amount - source.invested_amount,
        )
        for obj in (target, source):
            obj.invested_amount += transfer
            obj.finalize_if_complete()
        if target.fully_invested:
            break
    return changed_sources
