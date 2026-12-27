"""Tests unitaires de la transformation Silver."""

import pandas as pd

from industrial_ai.processing.silver import COLUMNS, to_silver


def make_raw() -> pd.DataFrame:
    """Trois pièces : A normale, B sans cause, C avec RNF sans panne."""
    raw = pd.DataFrame(0, index=range(3), columns=list(COLUMNS))
    raw.loc[1, "Machine failure"] = 1
    raw.loc[2, "RNF"] = 1
    return raw


def test_columns_are_renamed_and_rows_kept() -> None:
    silver = to_silver(make_raw())

    assert len(silver) == 3
    assert "torque_nm" in silver.columns
    assert "Torque [Nm]" not in silver.columns


def test_inconsistent_rows_are_flagged() -> None:
    silver = to_silver(make_raw())

    assert silver["unknown_cause"].tolist() == [False, True, False]
    assert silver["rnf_without_failure"].tolist() == [False, False, True]