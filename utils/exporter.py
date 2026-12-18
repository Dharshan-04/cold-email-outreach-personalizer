"""CSV export helpers."""

from __future__ import annotations

from io import BytesIO

import pandas as pd


def results_to_csv(results: list[dict[str, object]]) -> bytes:
    """Convert generated results into downloadable CSV bytes."""

    if not results:
        raise ValueError("There are no results to export.")
    frame = pd.DataFrame(results)
    buffer = BytesIO()
    frame.to_csv(buffer, index=False)
    return buffer.getvalue()
