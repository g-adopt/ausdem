"""Command-line interface: ``ausdem`` downloads a DEM to a GeoTIFF."""

from __future__ import annotations

import argparse
import sys

from .core import get_dem, save_geotiff
from .datasets import DATASETS, DEFAULT_DATASET, list_datasets


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="ausdem",
        description="Fetch Australian DEM data from Geoscience Australia.",
    )
    p.add_argument(
        "bbox",
        nargs=4,
        type=float,
        metavar=("MIN_LON", "MIN_LAT", "MAX_LON", "MAX_LAT"),
        help="Bounding box in decimal degrees.",
    )
    p.add_argument("-o", "--output", required=True, help="Output GeoTIFF path.")
    p.add_argument(
        "-d",
        "--dataset",
        default=DEFAULT_DATASET,
        choices=list_datasets(),
        help=f"DEM product (default: {DEFAULT_DATASET}).",
    )
    p.add_argument(
        "-r",
        "--resolution",
        type=float,
        default=None,
        help="Output pixel size in degrees (default: dataset native).",
    )
    p.add_argument(
        "--list",
        action="store_true",
        help="List available datasets and exit.",
    )
    return p


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)

    if "--list" in argv:
        for key in list_datasets():
            print(f"{key:16s}  {DATASETS[key].title}")
            print(f"{'':16s}  {DATASETS[key].description}")
        return 0

    args = _build_parser().parse_args(argv)
    try:
        dem = get_dem(
            tuple(args.bbox),
            dataset=args.dataset,
            resolution=args.resolution,
        )
        save_geotiff(dem, args.output)
    except Exception as exc:  # surface a clean message, not a traceback
        print(f"error: {exc}", file=sys.stderr)
        return 1

    print(
        f"wrote {args.output}  [{args.dataset}] "
        f"shape={tuple(dem.sizes[d] for d in ('y', 'x'))}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
