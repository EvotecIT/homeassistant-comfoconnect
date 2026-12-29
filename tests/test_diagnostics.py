"""Exercise the public diagnostic export using cached runtime data."""

import asyncio
import json
from types import SimpleNamespace
from unittest.mock import AsyncMock

from custom_components.comfoconnect import diagnostics


def test_cached_health_is_private_and_entry_scoped(monkeypatch):
    """Report useful failure evidence without accessing private device data."""
    monkeypatch.setattr(diagnostics, "async_get_integration", AsyncMock(return_value=SimpleNamespace(version="1.2.3")))
    entry = SimpleNamespace(entry_id="selected", version=1, data={"host": "private-host"}, state=SimpleNamespace(value="loaded"))
    hass = SimpleNamespace()
    runtime = SimpleNamespace(is_available=False, connection_generation=3, active_alarms={1: {2: "private-message"}, 2: {}})
    hass.data = {diagnostics.DOMAIN: {"selected": runtime, "other": object()}}
    report = asyncio.run(diagnostics.async_get_config_entry_diagnostics(hass, entry))
    assert report["environment"]["integration_version"] == "1.2.3"
    assert report["diagnostic_schema_version"] == 1
    assert "private" not in json.dumps(report)
    assert report["health"] == {"available": False, "sessions_started": 3, "reporting_nodes": 2, "active_alarms": 1}
    hass.data[diagnostics.DOMAIN].pop("selected")
    unloaded = asyncio.run(diagnostics.async_get_config_entry_diagnostics(hass, entry))
    assert unloaded["health"] is None
