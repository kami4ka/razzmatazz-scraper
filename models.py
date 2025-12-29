"""Data models for Razzmatazz events."""

from dataclasses import dataclass, asdict, fields
from typing import Optional
from datetime import datetime


@dataclass
class Event:
    """Represents a concert/club event at Sala Razzmatazz."""

    url: str
    title: str
    date: str  # ISO format: YYYY-MM-DD
    event_type: str  # "Conciertos" or "Club"
    venue: str  # "Sala 1", "Sala 2", "RazzClub", etc.
    room: Optional[str] = None  # "Human", "Fuego", etc.
    time: Optional[str] = None  # "20:00"
    price: Optional[str] = None  # "18€"
    price_note: Optional[str] = None  # "(gastos incluidos)" or "+ gastos"
    ticket_url: Optional[str] = None
    status: Optional[str] = None  # "Sold out", "Cancelado", ""
    image_url: Optional[str] = None
    date_scraped: str = ""  # ISO timestamp

    def __post_init__(self):
        """Set scrape timestamp if not provided."""
        if not self.date_scraped:
            self.date_scraped = datetime.now().isoformat()

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return asdict(self)

    @classmethod
    def field_names(cls) -> list:
        """Get list of field names for CSV header."""
        return [f.name for f in fields(cls)]
