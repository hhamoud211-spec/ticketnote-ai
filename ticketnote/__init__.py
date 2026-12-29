"""TicketNote AI: turn rough IT ticket notes into clean, redacted knowledge-base articles."""

from .agent import build_article
from .redact import redact

__all__ = ["build_article", "redact"]
__version__ = "0.1.0"
