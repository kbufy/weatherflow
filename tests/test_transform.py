import math

import pytest

from weatherflow.transform import to_daily_frame


@pytest.fixture
def payload() -> dict:
    """A trimmed API answer: three days, one missing temperature."""
    return {
        "daily": {
            "time": ["2024-01-01", "2024-01-02", "2024-01-03"],
            "temperature_2m_max": [1.5, None, 3.0],
            "temperature_2m_min": [-3.0, -4.1, -1.0],
            "precipitation_sum": [0.0, 2.3, 0.4],
            "wind_speed_10m_max": [12.0, 20.1, 9.5],
            "sunshine_duration": [7200.0, 0.0, 1800.0],
        }
    }


def test_columns_are_renamed_with_units(payload: dict) -> None:
    df = to_daily_frame(payload, "Warsaw")

    assert list(df.columns) == [
        "city",
        "date",
        "temp_max_c",
        "temp_min_c",
        "precipitation_mm",
        "wind_max_kmh",
        "sunshine_h",
    ]


def test_sunshine_is_converted_to_hours(payload: dict) -> None:
    df = to_daily_frame(payload, "Warsaw")

    assert df["sunshine_h"].tolist() == [2.0, 0.0, 0.5]


def test_missing_values_stay_missing(payload: dict) -> None:
    df = to_daily_frame(payload, "Warsaw")

    assert math.isnan(df.loc[1, "temp_max_c"])


def test_lists_of_different_lengths_are_rejected(payload: dict) -> None:
    payload["daily"]["precipitation_sum"].pop()

    with pytest.raises(ValueError, match="different lengths"):
        to_daily_frame(payload, "Warsaw")
