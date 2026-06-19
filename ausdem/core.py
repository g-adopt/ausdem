"""High-level API: fetch a DEM as an xarray DataArray and save it as GeoTIFF."""

from __future__ import annotations

import math
from typing import Tuple

import numpy as np
import rioxarray  # noqa: F401  (registers the .rio accessor on xarray objects)
import xarray as xr

from .client import get_coverage
from .datasets import DEFAULT_DATASET, get_dataset, list_datasets  # noqa: F401

# Values at or below this magnitude are treated as the float "no data" sentinel
# that the GA services use for sea / outside-coverage pixels.
_NODATA_THRESHOLD = -1e30

# Refuse absurdly large requests by default so a typo in the bbox does not pull
# hundreds of megapixels off the service.
_MAX_PIXELS = 25_000_000


def _open_geotiff(content: bytes, mask: bool) -> xr.DataArray:
    """Decode GeoTIFF bytes into an in-memory, georeferenced DataArray."""
    from rasterio.io import MemoryFile

    with MemoryFile(content) as memfile:
        with memfile.open() as src:
            da = rioxarray.open_rasterio(src).load()

    # Collapse the singleton band dimension: a DEM is a single 2-D surface.
    if "band" in da.dims and da.sizes["band"] == 1:
        da = da.squeeze("band", drop=True)

    da = da.astype("float32")
    if mask:
        sentinel = (da <= _NODATA_THRESHOLD) | da.isnull()
        da = da.where(~sentinel)
    da.rio.write_nodata(np.nan, inplace=True)
    da.name = "elevation"
    da.attrs.setdefault("units", "m")
    return da


def get_dem(
    bbox: Tuple[float, float, float, float],
    dataset: str = DEFAULT_DATASET,
    resolution: float | Tuple[float, float] | None = None,
    mask: bool = True,
    timeout: float = 120.0,
) -> xr.DataArray:
    """Fetch a DEM for ``bbox`` and return it as an xarray DataArray.

    Parameters
    ----------
    bbox:
        ``(min_lon, min_lat, max_lon, max_lat)`` in decimal degrees.
    dataset:
        Dataset key. One of :func:`ausdem.list_datasets` (default
        ``"srtm_1s_dem"``). Use ``"srtm_1s_dem_h"`` for the hydrologically
        enforced surface or ``"lidar_5m"`` for the 5 m LiDAR DEM where covered.
    resolution:
        Output pixel size in degrees. A single float sets both axes; a
        ``(res_x, res_y)`` tuple sets them independently. Defaults to the
        dataset's native resolution.
    mask:
        If True (default), replace the service's no-data sentinel with NaN.
    timeout:
        Per-request timeout in seconds.

    Returns
    -------
    xarray.DataArray
        A georeferenced 2-D array (``y``, ``x``) with a ``.rio`` accessor.
        Save it with :func:`save_geotiff` or ``da.rio.to_raster("out.tif")``.

    Examples
    --------
    >>> import ausdem
    >>> dem = ausdem.get_dem((149.0, -35.4, 149.1, -35.3))
    >>> dem.shape
    (360, 360)
    >>> ausdem.save_geotiff(dem, "canberra.tif")
    """
    ds = get_dataset(dataset)

    min_lon, min_lat, max_lon, max_lat = bbox
    if min_lon >= max_lon or min_lat >= max_lat:
        raise ValueError(
            "bbox must be (min_lon, min_lat, max_lon, max_lat) with "
            f"min < max; got {bbox!r}"
        )

    if resolution is None:
        res_x, res_y = ds.res_x, ds.res_y
    elif isinstance(resolution, (int, float)):
        res_x = res_y = float(resolution)
    else:
        res_x, res_y = (float(v) for v in resolution)
    if res_x <= 0 or res_y <= 0:
        raise ValueError(f"resolution must be positive; got {resolution!r}")

    n_pixels = math.ceil((max_lon - min_lon) / res_x) * math.ceil(
        (max_lat - min_lat) / res_y
    )
    if n_pixels > _MAX_PIXELS:
        raise ValueError(
            f"Request would be ~{n_pixels:,} pixels (> {_MAX_PIXELS:,}). "
            "Use a smaller bbox or a coarser `resolution`."
        )

    content = get_coverage(ds, bbox, res_x, res_y, timeout=timeout)
    da = _open_geotiff(content, mask=mask)
    da.attrs["dataset"] = ds.key
    da.attrs["source"] = ds.title
    da.attrs["service_url"] = ds.url
    return da


def save_geotiff(da: xr.DataArray, path: str) -> str:
    """Write a DataArray returned by :func:`get_dem` to a GeoTIFF file.

    Returns the path written, so it can be used inline.
    """
    da.rio.to_raster(path)
    return path
