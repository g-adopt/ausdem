"""Tests for ausdem.

The network test is marked so it can be skipped offline:
    pytest -m "not network"
"""

import numpy as np
import pytest

import ausdem
from ausdem import core


def test_list_datasets():
    keys = ausdem.list_datasets()
    assert "srtm_1s_dem" in keys
    assert "srtm_1s_dem_h" in keys
    assert "lidar_5m" in keys


def test_unknown_dataset_hint():
    with pytest.raises(KeyError):
        ausdem.get_dataset("does_not_exist")
    # DEM-S should point the user at the download-only note.
    with pytest.raises(KeyError, match="download-only"):
        ausdem.get_dataset("srtm_1s_dem_s")


def test_bad_bbox():
    with pytest.raises(ValueError):
        ausdem.get_dem((149.1, -35.4, 149.0, -35.3))  # min_lon > max_lon


def test_pixel_guard():
    # Continental bbox at native res blows past the pixel cap before any I/O.
    with pytest.raises(ValueError, match="pixels"):
        ausdem.get_dem((113.0, -44.0, 154.0, -10.0), resolution=0.0002777)


def test_open_geotiff_masks_sentinel():
    # Build a tiny GeoTIFF in memory with a sentinel value and check masking.
    from rasterio.io import MemoryFile
    from rasterio.transform import from_origin

    data = np.array([[10.0, -3.4e38], [20.0, 30.0]], dtype="float32")
    with MemoryFile() as mem:
        with mem.open(
            driver="GTiff",
            height=2,
            width=2,
            count=1,
            dtype="float32",
            crs="EPSG:4326",
            transform=from_origin(149.0, -35.0, 0.1, 0.1),
        ) as dst:
            dst.write(data, 1)
        content = mem.read()

    da = core._open_geotiff(content, mask=True)
    assert da.name == "elevation"
    assert bool(np.isnan(da.values).any())
    assert np.nanmax(da.values) == 30.0


@pytest.mark.network
def test_get_dem_live():
    dem = ausdem.get_dem((149.0, -35.4, 149.1, -35.3))
    assert dem.dims == ("y", "x")
    assert dem.rio.crs is not None
    assert np.isfinite(dem.values).any()
    assert dem.attrs["dataset"] == "srtm_1s_dem"
