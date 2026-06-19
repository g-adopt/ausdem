# Examples

## plot_dem.py

Fetches a DEM with `ausdem` and plots it as a shaded elevation map. By default
it grabs the GA SRTM 1 Second DEM for a small box around Canberra.

```bash
python plot_dem.py                                  # default box near Canberra
python plot_dem.py 149.0 -35.4 149.1 -35.3          # your own bbox
python plot_dem.py 149.0 -35.4 149.1 -35.3 -d srtm_1s_dem_h
```

It writes `dem.png`. Needs `matplotlib` on top of the ausdem dependencies, and
a network connection to reach the Geoscience Australia WCS service.
