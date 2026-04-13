
from datetime import datetime
from zoneinfo import ZoneInfo

LIMA_TZ = ZoneInfo("America/Lima")

def now_lima() -> datetime:
    """Retorna hora actual Lima (UTC-5) sin tzinfo para PostgreSQL."""
    return datetime.now(LIMA_TZ).replace(tzinfo=None)