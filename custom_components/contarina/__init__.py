"""Contarina SOL: non-official read-only Home Assistant integration."""
from __future__ import annotations
from pathlib import Path

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed, ConfigEntryNotReady
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.event import async_track_time_change, async_track_time_interval
from .alerts import async_session_expired, async_session_restored
from .api import ContarinaApi, ContarinaAuthError, ContarinaConnectionError
from .auth import ContarinaSession
from .card_resource import async_register_card, async_unregister_card
from .const import CARD_URL_PATH, CONF_NOTIFY, DOMAIN, TOKEN_REFRESH_INTERVAL
from .coordinator import ContarinaCoordinator
from .invoice_view import async_register_invoice_features
from .reconnect import async_register_views

PLATFORMS = [Platform.SENSOR, Platform.BINARY_SENSOR, Platform.CALENDAR]
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


def _async_check_notify_option(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """The notify option is removed in the next release: warn only who set it."""
    issue_id = f"notify_option_{entry.entry_id}"
    service = str(entry.options.get(CONF_NOTIFY) or "")
    if service:
        ir.async_create_issue(
            hass, DOMAIN, issue_id, is_fixable=False, severity=ir.IssueSeverity.WARNING,
            translation_key="notify_option",
            translation_placeholders={"service": f"notify.{service}", "event": "contarina_session_expired"},
        )
    else:
        ir.async_delete_issue(hass, DOMAIN, issue_id)


async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    """Once per HA run: invoice card, authenticated PDF view and download action."""
    await async_register_card(hass, CARD_URL_PATH, Path(__file__).parent / "www" / "contarina-invoice-card.js",
                              "/contarina_static/pdfjs")
    async_register_invoice_features(hass)
    return True

async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    # Before any auth check: the reauth flow's browser reconnect needs the views.
    async_register_views(hass)
    api = ContarinaApi(async_get_clientsession(hass))
    session = ContarinaSession(hass, entry, api)
    try:
        # Refresh at startup unless the token is <5 min old: full ~55 min of
        # validity from the first minute, not just "more than the margin".
        await session.keepalive()
    except ContarinaAuthError as exc:
        async_session_expired(hass, entry)
        raise ConfigEntryAuthFailed("Contarina browser login required") from exc
    except ContarinaConnectionError as exc:
        raise ConfigEntryNotReady("Contarina temporarily unavailable") from exc
    _async_check_notify_option(hass, entry)
    coordinator = ContarinaCoordinator(hass, entry, session)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    async_session_restored(hass, entry)

    async def refresh_token(_now) -> None:
        try:
            await session.keepalive()
        except ContarinaAuthError:
            async_session_expired(hass, entry)
            entry.async_start_reauth(hass)
        except ContarinaConnectionError:
            pass

    entry.async_on_unload(async_track_time_interval(hass, refresh_token, TOKEN_REFRESH_INTERVAL))

    def update_day(_now) -> None:
        coordinator.async_update_listeners()

    entry.async_on_unload(async_track_time_change(hass, update_day, hour=0, minute=0, second=1))
    # No update listener: options reload via OptionsFlowWithReload and reauth/reconfigure
    # reload via async_update_reload_and_abort (HA >= 2026.12 forbids mixing them).
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True

async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_remove_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Last Contarina account removed: drop the dashboard resource of the bundled card."""
    ir.async_delete_issue(hass, DOMAIN, f"notify_option_{entry.entry_id}")
    if not any(other.entry_id != entry.entry_id for other in hass.config_entries.async_entries(DOMAIN)):
        await async_unregister_card(hass, CARD_URL_PATH)
