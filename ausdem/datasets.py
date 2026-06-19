"""Registry of Geoscience Australia DEM datasets exposed over WCS.

Each entry describes a Web Coverage Service (WCS) endpoint published by
Geoscience Australia together with the metadata needed to issue a
``GetCoverage`` request: the coverage identifier, the coordinate reference
system the service accepts for requests, and the native ground resolution.

The catalogue page these come from is:
https://www.ga.gov.au/scientific-topics/national-location-information/digital-elevation-data
"""

from __future__ import annotations

from dataclasses import dataclass

_BASE = "https://services.ga.gov.au/gis/services/{service}/MapServer/WCSServer"


@dataclass(frozen=True)
class Dataset:
    """Description of a single GA DEM coverage served over WCS."""

    key: str
    title: str
    service: str
    #: Coverage identifier used by the WCS 1.0.0 ``coverage`` parameter.
    coverage: str
    #: CRS the service accepts for request BBOX and output (EPSG code).
    crs: str
    #: Native pixel size in CRS units (degrees) along x and y.
    res_x: float
    res_y: float
    description: str

    @property
    def url(self) -> str:
        return _BASE.format(service=self.service)


# One arc-second is 1/3600 of a degree.
_ARCSEC = 1.0 / 3600.0

DATASETS = {
    "srtm_1s_dem": Dataset(
        key="srtm_1s_dem",
        title="SRTM-derived 1 Second DEM (bare earth)",
        service="DEM_SRTM_1Second_2024",
        coverage="1",
        crs="EPSG:4326",
        res_x=_ARCSEC,
        res_y=_ARCSEC,
        description=(
            "National ~30 m bare-earth Digital Elevation Model derived from the "
            "February 2000 Shuttle Radar Topography Mission, with vegetation "
            "offsets removed."
        ),
    ),
    "srtm_1s_dem_h": Dataset(
        key="srtm_1s_dem_h",
        title="SRTM-derived 1 Second DEM-H (hydrologically enforced)",
        service="DEM_SRTM_1Second_Hydro_Enforced_2024",
        coverage="1",
        crs="EPSG:4326",
        res_x=_ARCSEC,
        res_y=_ARCSEC,
        description=(
            "National ~30 m hydrologically enforced DEM (DEM-H): the smoothed "
            "SRTM DEM conditioned with drainage enforcement so that water flows "
            "consistently downhill. Best choice for hydrological modelling."
        ),
    ),
    "lidar_5m": Dataset(
        key="lidar_5m",
        title="LiDAR-derived 5 m DEM of Australia",
        service="DEM_LiDAR_5m_2025",
        coverage="1",
        # This service only accepts GDA94 geographic (EPSG:4283), not 4326.
        crs="EPSG:4283",
        res_x=5.5063478185957097e-05,
        res_y=5.16012325277870332e-05,
        description=(
            "5 m bare-earth DEM compiled from 200+ LiDAR surveys (2001-2015). "
            "Coverage is limited to surveyed areas: the populated coastal zone, "
            "the Murray-Darling floodplains and individual population centres. "
            "Requests outside surveyed areas return no data."
        ),
    ),
}

#: Datasets that exist in the SRTM 1 Second package but are NOT served over WCS
#: (download-only via the ELVIS portal). Kept here for discoverability.
DOWNLOAD_ONLY = {
    "srtm_1s_dem_s": (
        "SRTM-derived 1 Second DEM-S (smoothed). Not available as a WCS "
        "coverage; download from the ELVIS portal: https://elevation.fsdf.org.au/"
    ),
}

DEFAULT_DATASET = "srtm_1s_dem"


def get_dataset(key: str) -> Dataset:
    """Return the :class:`Dataset` for ``key`` or raise a helpful error."""
    try:
        return DATASETS[key]
    except KeyError:
        available = ", ".join(sorted(DATASETS))
        hint = ""
        if key in DOWNLOAD_ONLY:
            hint = f"\n'{key}' is download-only: {DOWNLOAD_ONLY[key]}"
        raise KeyError(
            f"Unknown dataset '{key}'. Available WCS datasets: {available}.{hint}"
        ) from None


def list_datasets() -> list[str]:
    """Return the keys of all datasets available over WCS."""
    return sorted(DATASETS)
