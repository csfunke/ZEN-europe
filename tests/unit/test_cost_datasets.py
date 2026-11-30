"""Tests for agency datasets used by the technology cost database."""

from __future__ import annotations

from typing import cast

import pandas as pd
import pytest

from zen_europe.datasets.datasets.financial.luw import LUW

from .conftest import RAW_DATA_PATH

COST_PATH = RAW_DATA_PATH / "03-technology" / "cost"


def _select(costs: pd.DataFrame, technology: str, variable: str) -> pd.DataFrame:
    """Return one technology and variable indexed by scenario and year."""
    rows = costs.xs(
        (technology, "M", variable), level=("technology", "plant_size", "variable")
    )
    return cast(pd.DataFrame, rows)


@pytest.mark.skipif(
    not (COST_PATH / "luw").exists(), reason="the LUW cost data is not available"
)
def test_luw_methanation_vopex_is_converted_from_euro_per_kwh() -> None:
    """Treat the mislabeled methanation vopex as EUR/kWh."""
    vopex = _select(LUW(RAW_DATA_PATH).get_costs(), "methanation", "vopex")

    assert (vopex["unit"] == "Euro/MWh").all()
    assert (vopex["value"] == 1000 * vopex["value_src"]).all()
