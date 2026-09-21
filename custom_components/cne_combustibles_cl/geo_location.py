"""Geolocation platform for Chile Combustibles.

Publishes the nearest stations inside the configured radius as map entities, so
Home Assistant can plot them natively instead of carrying long station lists
inside sensor attributes.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from homeassistant.components.geo_location import GeolocationEvent
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfLength
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, FUEL_DEFINITIONS, MANUFACTURER, MAX_STATE_LENGTH, NAME
from .coordinator import CNECombustiblesCoordinator
from .models import StationSummary

PARALLEL_UPDATES = 0

# {fuel_key: api keys}, assisted first so the attended price wins when both exist.
_FUEL_API_KEYS: dict[str, tuple[str, ...]] = {
    fuel_key: (*definition["assisted_keys"], *definition["self_service_keys"])
    for fuel_key, definition in FUEL_DEFINITIONS.items()
}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the Chile Combustibles map entities."""
    coordinator: CNECombustiblesCoordinator = entry.runtime_data
    known: set[str] = set()

    @callback
    def _forget(station_code: str) -> None:
        """Allow a station to be re-added if it comes back into range."""
        known.discard(station_code)

    @callback
    def _async_add_new_stations() -> None:
        """Add map entities for stations that entered the radius."""
        current = {
            station.station_code for station in coordinator.data.nearby_stations
        }
        new = current - known
        if not new:
            return
        known.update(new)
        async_add_entities(
            CNEStationLocation(coordinator, entry, station_code, _forget)
            for station_code in sorted(new)
        )

    _async_add_new_stations()
    entry.async_on_unload(coordinator.async_add_listener(_async_add_new_stations))


class CNEStationLocation(
    CoordinatorEntity[CNECombustiblesCoordinator], GeolocationEvent
):
    """A fuel station plotted on the Home Assistant map."""

    _attr_should_poll = False
    _attr_source = DOMAIN
    _attr_unit_of_measurement = UnitOfLength.KILOMETERS
    _attr_icon = "mdi:gas-station"

    def __init__(
        self,
        coordinator: CNECombustiblesCoordinator,
        entry: ConfigEntry,
        station_code: str,
        on_removed: Callable[[str], None],
    ) -> None:
        """Initialize the map entity."""
        super().__init__(coordinator)
        self._station_code = station_code
        self._on_removed = on_removed
        self._attr_unique_id = f"{entry.entry_id}_station_{station_code}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=NAME,
            manufacturer=MANUFACTURER,
            model="API Combustibles",
            configuration_url="https://api.cne.cl",
        )
        self._apply(self._station)

    @property
    def _station(self) -> StationSummary | None:
        """Return this entity's station from the latest coordinator data."""
        return next(
            (
                station
                for station in self.coordinator.data.nearby_stations
                if station.station_code == self._station_code
            ),
            None,
        )

    def _apply(self, station: StationSummary | None) -> None:
        """Copy the station's position into the entity attributes."""
        if station is None:
            return
        self._attr_name = f"{station.brand} · {station.address}"[:MAX_STATE_LENGTH]
        self._attr_distance = station.distance_km
        self._attr_latitude = station.latitude
        self._attr_longitude = station.longitude

    @callback
    def _handle_coordinator_update(self) -> None:
        """Refresh the position, or drop the entity if the station left range."""
        station = self._station
        if station is None:
            self._on_removed(self._station_code)
            self.hass.async_create_task(self.async_remove(force_remove=True))
            return
        self._apply(station)
        super()._handle_coordinator_update()

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the station details shown in the map popup."""
        station = self._station
        if station is None:
            return {}
        return {
            "station_code": station.station_code,
            "brand": station.brand,
            "address": station.address,
            "google_maps_url": station.maps_url,
            "prices": station.prices_by_fuel(_FUEL_API_KEYS),
        }
