"""Tests unitaires de la transformation Gold."""

import pandas as pd
import pytest

from industrial_ai.processing.gold import KEPT_COLUMNS, to_gold


def make_silver() -> pd.DataFrame:
    """Une seule pièce, avec en plus des colonnes interdites."""
    row = dict.fromkeys(KEPT_COLUMNS, 0)
    row.update(
        air_temperature_k=300.0,
        process_temperature_k=310.0,
        rotational_speed_rpm=60,
        torque_nm=10.0,
        product_id="M1",
        hdf=1,
        unknown_cause=False,
    )
    return pd.DataFrame([row])


def test_physical_features_are_computed() -> None:
    gold = to_gold(make_silver())

    assert gold.loc[0, "temperature_delta_k"] == pytest.approx(10.0)
    # 60 tr/min = 2π rad/s, donc 10 Nm x 2π = 62,83 W
    assert gold.loc[0, "power_w"] == pytest.approx(62.83, abs=0.01)


def test_forbidden_columns_are_removed() -> None:
    gold = to_gold(make_silver())

    expected = set(KEPT_COLUMNS) | {"temperature_delta_k", "power_w"}
    assert set(gold.columns) == expected