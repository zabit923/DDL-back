from datetime import datetime

from source.config.settings import Settings
from source.db.models.tournament import Tournament


def build_tournament_announcement(config: Settings, tournament: Tournament) -> str:
    starts_at = _format_datetime(tournament.starts_at)
    public_url = config.frontend.public_url.rstrip("/")
    return (
        "Новый турнир опубликован\n\n"
        f"{tournament.title}\n"
        f"Старт: {starts_at}\n"
        f"Формат: {tournament.bo_format.value if hasattr(tournament.bo_format, 'value') else tournament.bo_format}\n"
        f"Призовой фонд: {tournament.prize_pool}\n\n"
        f"{public_url}/tournaments/{tournament.slug}"
    )


def _format_datetime(value: datetime) -> str:
    return value.strftime("%d.%m.%Y %H:%M")
