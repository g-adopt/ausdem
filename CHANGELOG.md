# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/) and the project uses
[semantic versioning](https://semver.org/).

## [0.1.0] - 2026-06-19

First public release.

- `get_dem()` fetches a DEM for a bounding box from Geoscience Australia's WCS
  services and returns it as a georeferenced xarray DataArray.
- `save_geotiff()` writes the array to a GeoTIFF.
- Dataset registry covering the SRTM 1 Second DEM, the hydrologically enforced
  DEM-H, and the LiDAR-derived 5 m DEM.
- `ausdem` command-line tool.
