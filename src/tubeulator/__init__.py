"""`tubeulator` is an interface to TfL open data."""

from __future__ import annotations

from collections.abc import Iterable
from typing import TYPE_CHECKING

from pydantic import BaseModel

if TYPE_CHECKING:
    from pandas import DataFrame

__all__ = [
    "fetch",
    "load_lines",
    "load_lines_by_station",
    "load_platform_services",
    "load_platforms",
    "load_platforms_with_stations_and_services",
    "load_station_points",
    "load_stations",
    "load_stations_by_line",
    "show_station_points_map",
    "to_pandas",
]

from .api import fetch
from .topology import (
    load_lines,
    load_lines_by_station,
    load_platform_services,
    load_platforms,
    load_platforms_with_stations_and_services,
    load_station_points,
    load_stations,
    load_stations_by_line,
    show_station_points_map,
)


def to_pandas(response: BaseModel | Iterable[BaseModel]) -> DataFrame:
    """Convert a TfL response model or iterable of models to a pandas DataFrame.

    Each model becomes one row. Columns use the model's field names, and
    nested models and lists stay in their cells as dictionaries and lists.
    Install pandas separately to use this helper.

    Example:
        >>> from tubeulator import fetch, to_pandas
        >>> modes = to_pandas(fetch.stop_point.meta_modes())
    """
    try:
        from pandas import DataFrame
    except ModuleNotFoundError as exc:
        if exc.name != "pandas":
            raise
        raise ImportError(
            "Install pandas with 'pip install pandas' to use to_pandas.",
        ) from exc

    models = [response] if isinstance(response, BaseModel) else response
    return DataFrame(model.model_dump() for model in models)
