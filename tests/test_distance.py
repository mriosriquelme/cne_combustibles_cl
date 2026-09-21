"""Basic unit tests for distance calculations and price flattening."""

from custom_components.cne_combustibles_cl.api import api_error_message
from custom_components.cne_combustibles_cl.coordinator import _haversine_km
from custom_components.cne_combustibles_cl.models import StationSummary

FUEL_API_KEYS = {"93": ("93", "A93"), "diesel": ("DI", "ADI")}


def test_same_point_is_zero() -> None:
    assert _haversine_km(-36.6, -72.1, -36.6, -72.1) == 0


def test_distance_is_reasonable() -> None:
    distance = _haversine_km(-36.606, -72.103, -36.616, -72.103)
    assert 1.0 < distance < 1.2


def test_expired_token_envelope_is_detected() -> None:
    # api.cne.cl answers HTTP 200 with this body when the token expired.
    assert (
        api_error_message({"status": "Authorization Token not found"})
        == "Authorization Token not found"
    )


def test_real_payloads_are_not_mistaken_for_errors() -> None:
    # The stations endpoint returns a list, never a flat dict of strings.
    assert api_error_message([{"codigo": "sh840102"}]) is None
    assert api_error_message({"codigo": {"anidado": "si"}}) is None
    assert api_error_message({}) is None


def _station(prices: dict) -> StationSummary:
    return StationSummary(
        station_code="sh840102",
        brand="SHELL",
        address="Ruta 5 Sur Km 408,5",
        latitude=-36.63,
        longitude=-72.18,
        distance_km=1.77,
        prices=prices,
    )


def test_prices_by_fuel_flattens_the_raw_payload() -> None:
    station = _station(
        {
            "93": {"precio": "1490.000"},
            "DI": {"precio": "1321.000"},
        }
    )
    assert station.prices_by_fuel(FUEL_API_KEYS) == {"93": 1490, "diesel": 1321}


def test_prices_by_fuel_skips_missing_and_invalid_entries() -> None:
    station = _station(
        {
            "93": {"precio": "no-es-un-numero"},
            "DI": {"precio": "0"},
        }
    )
    assert station.prices_by_fuel(FUEL_API_KEYS) == {}


def test_prices_by_fuel_falls_back_to_self_service() -> None:
    station = _station({"A93": {"precio": "1450.000"}})
    assert station.prices_by_fuel(FUEL_API_KEYS) == {"93": 1450}
