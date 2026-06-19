"""ausdem: fetch Australian DEM data from Geoscience Australia WCS services.

Quick start
-----------
>>> import ausdem
>>> dem = ausdem.get_dem((149.0, -35.4, 149.1, -35.3))   # around Canberra
>>> ausdem.save_geotiff(dem, "canberra.tif")

See :func:`ausdem.list_datasets` for the available DEM products.
"""

from .client import WCSError
from .core import get_dem, save_geotiff
from .datasets import DATASETS, DEFAULT_DATASET, get_dataset, list_datasets

__version__ = "0.1.0"

__all__ = [
    "get_dem",
    "save_geotiff",
    "list_datasets",
    "get_dataset",
    "DATASETS",
    "DEFAULT_DATASET",
    "WCSError",
    "__version__",
]
