"""Transformation des données AI4I de Bronze vers Silver."""

import pandas as pd

# Ancien nom : nouveau nom
COLUMNS = {
    "UDI": "udi",
    "Product ID": "product_id",
    "Type": "product_type",
    "Air temperature [K]": "air_temperature_k",
    "Process temperature [K]": "process_temperature_k",
    "Rotational speed [rpm]": "rotational_speed_rpm",
    "Torque [Nm]": "torque_nm",
    "Tool wear [min]": "tool_wear_min",
    "Machine failure": "machine_failure",
    "TWF": "twf",
    "HDF": "hdf",
    "PWF": "pwf",
    "OSF": "osf",
    "RNF": "rnf",
}


def to_silver(raw: pd.DataFrame) -> pd.DataFrame:
    """Renomme les colonnes et marque les incohérences, sans rien supprimer."""
    df = raw.rename(columns=COLUMNS)

    failure = df["machine_failure"] == 1
    any_cause = df[["twf", "hdf", "pwf", "osf", "rnf"]].any(axis=1)

    df["unknown_cause"] = failure & ~any_cause
    df["rnf_without_failure"] = ~failure & (df["rnf"] == 1)
    return df