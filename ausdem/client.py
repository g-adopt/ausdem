"""Low-level WCS GetCoverage client for the Geoscience Australia DEM services.

The GA services are ArcGIS MapServer WCS endpoints. WCS 2.0.1 GetCoverage is
unreliable on these endpoints, but WCS 1.0.0 ``GetCoverage`` returns a clean
32-bit float GeoTIFF, so that is what we use here.
"""

from __future__ import annotations

from typing import Tuple

import requests

from .datasets import Dataset

# ArcGIS returns an HTML/XML error body (not a TIFF) when a request is invalid
# or falls entirely outside the data extent.
_TIFF_MAGIC = (b"II*\x00", b"MM\x00*")


class WCSError(RuntimeError):
    """Raised when the WCS service returns an error instead of a coverage."""


def _parse_error(content: bytes) -> str:
    """Extract a human-readable message from an ArcGIS error body."""
    text = content.decode("utf-8", errors="replace")
    # Strip tags so both the ArcGIS HTML and OGC XML errors read cleanly.
    import re

    text = re.sub(r"<[^>]+>", " ", text)
    text = " ".join(text.split())
    return text[:500] if text else "empty response"


def get_coverage(
    dataset: Dataset,
    bbox: Tuple[float, float, float, float],
    res_x: float,
    res_y: float,
    timeout: float = 120.0,
    session: requests.Session | None = None,
) -> bytes:
    """Issue a WCS 1.0.0 GetCoverage request and return GeoTIFF bytes.

    Parameters
    ----------
    dataset:
        The :class:`~ausdem.datasets.Dataset` to query.
    bbox:
        ``(min_lon, min_lat, max_lon, max_lat)`` in the dataset's request CRS.
    res_x, res_y:
        Output pixel size in CRS units (degrees).
    timeout:
        Per-request timeout in seconds.
    session:
        Optional :class:`requests.Session` for connection reuse.

    Returns
    -------
    bytes
        The raw GeoTIFF payload.
    """
    min_x, min_y, max_x, max_y = bbox
    params = {
        "service": "WCS",
        "version": "1.0.0",
        "request": "GetCoverage",
        "coverage": dataset.coverage,
        "CRS": dataset.crs,
        "RESPONSE_CRS": dataset.crs,
        "BBOX": f"{min_x},{min_y},{max_x},{max_y}",
        "RESX": repr(res_x),
        "RESY": repr(res_y),
        "FORMAT": "GeoTIFF",
    }

    http = session or requests
    resp = http.get(dataset.url, params=params, timeout=timeout)
    resp.raise_for_status()

    content = resp.content
    if not content.startswith(_TIFF_MAGIC):
        raise WCSError(
            f"{dataset.key}: service did not return a GeoTIFF. "
            f"This usually means the bounding box is outside the data extent "
            f"or too large. Service said: {_parse_error(content)}"
        )
    return content
