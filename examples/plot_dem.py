"""Fetch a DEM with ausdem and plot it.

Grabs the GA SRTM 1 Second DEM for a small box around Canberra and draws it as
a shaded elevation map. Run it as-is, or pass your own bounding box:

    python examples/plot_dem.py
    python examples/plot_dem.py 149.0 -35.4 149.1 -35.3
    python examples/plot_dem.py 149.0 -35.4 149.1 -35.3 -d srtm_1s_dem_h

It writes dem.png next to wherever you run it.
"""
from __future__ import annotations

import argparse

import matplotlib.pyplot as plt

import ausdem

# A small area around Canberra: (min_lon, min_lat, max_lon, max_lat).
DEFAULT_BBOX = (149.0, -35.4, 149.1, -35.3)


def main() -> None:
    p = argparse.ArgumentParser(description="Fetch and plot an Australian DEM.")
    p.add_argument(
        "bbox",
        nargs="*",
        type=float,
        metavar="MIN_LON MIN_LAT MAX_LON MAX_LAT",
        help="Bounding box in decimal degrees (defaults to a box near Canberra).",
    )
    p.add_argument(
        "-d", "--dataset", default="srtm_1s_dem", choices=ausdem.list_datasets(),
        help="DEM product (default: srtm_1s_dem).",
    )
    p.add_argument("-o", "--output", default="dem.png", help="Output image path.")
    args = p.parse_args()

    bbox = tuple(args.bbox) if args.bbox else DEFAULT_BBOX
    if len(bbox) != 4:
        p.error("bbox needs exactly four numbers: min_lon min_lat max_lon max_lat")

    print(f"Fetching {args.dataset} for bbox {bbox} ...")
    dem = ausdem.get_dem(bbox, dataset=args.dataset)
    print(f"got a {dem.sizes['x']} x {dem.sizes['y']} grid")

    fig, ax = plt.subplots(figsize=(7, 6))
    dem.plot(ax=ax, cmap="terrain", cbar_kwargs={"label": "Elevation (m)"})
    ax.set_aspect("equal")
    ax.set_title(f"{dem.attrs.get('source', args.dataset)}")
    ax.set_xlabel("Longitude")
    ax.set_ylabel("Latitude")

    fig.savefig(args.output, dpi=150, bbox_inches="tight")
    print(f"wrote {args.output}")


if __name__ == "__main__":
    main()
