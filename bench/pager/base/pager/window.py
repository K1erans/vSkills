"""One page of a paginated list."""
from __future__ import annotations


def page_window(total: int, page: int, per_page: int) -> dict:
    """Return the item slice and navigation flags for one 1-based page."""
    pages = total // per_page
    start = (page - 1) * per_page
    end = start + per_page
    return {
        "start": start,
        "end": end,
        "pages": pages,
        "has_prev": page > 1,
        "has_next": page < pages,
    }
