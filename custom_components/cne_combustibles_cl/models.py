"""Data models for Chile Combustibles."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class FuelOffer:
    """Normalized fuel offer."""

    fuel_key: str
    price: float
    station_code: str
    brand: str
    address: str
    latitude: float
    longitude: float
    distance_km: float
    service_type: str
    updated_at: str | None
    unit: str | None

    @property
    def maps_url(self) -> str:
        """Return a Google Maps directions URL."""
        return (
            "https://www.google.com/maps/dir/?api=1&destination="
            f"{self.latitude},{self.longitude}"
        )

    def as_attribute_dict(self) -> dict[str, Any]:
        """Return a safe representation for entity attributes."""
        return {
            "price": round(self.price),
            "brand": self.brand,
            "address": self.address,
            "distance_km": self.distance_km,
            "service_type": self.service_type,
            "last_price_update": self.updated_at,
            "station_code": self.station_code,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "google_maps_url": self.maps_url,
        }


@dataclass(frozen=True, slots=True)
class StationSummary:
    """Normalized station information."""

    station_code: str
    brand: str
    address: str
    latitude: float
    longitude: float
    distance_km: float
    prices: dict[str, Any]

    @property
    def maps_url(self) -> str:
        """Return a Google Maps directions URL."""
        return (
            "https://www.google.com/maps/dir/?api=1&destination="
            f"{self.latitude},{self.longitude}"
        )

    def as_attribute_dict(self) -> dict[str, Any]:
        """Return a safe representation for entity attributes."""
        return {
            "station_code": self.station_code,
            "brand": self.brand,
            "address": self.address,
            "distance_km": self.distance_km,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "google_maps_url": self.maps_url,
        }

    def prices_by_fuel(
        self, fuel_api_keys: dict[str, tuple[str, ...]]
    ) -> dict[str, int]:
        """Return a compact {fuel_key: price} map built from the raw API payload.

        The raw ``prices`` payload nests a dict per fuel code; flattening it keeps
        the map popup readable and the recorder payload small.
        """
        result: dict[str, int] = {}
        for fuel_key, api_keys in fuel_api_keys.items():
            for api_key in api_keys:
                entry = self.prices.get(api_key)
                if not isinstance(entry, dict):
                    continue
                try:
                    price = float(entry.get("precio"))
                except (TypeError, ValueError):
                    continue
                if price > 0:
                    result[fuel_key] = round(price)
                    break
        return result
