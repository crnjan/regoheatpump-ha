import asyncio
import json
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

from homeassistant import config_entries
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import CONF_URL
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.regoheatpump.config_flow import normalize_connection_url
from custom_components.regoheatpump.const import (
    CONF_REGO_TYPE,
    DEFAULT_REGO_TYPE,
    DOMAIN,
)
from custom_components.regoheatpump.rego600 import RegoError, RegoType


async def test_user_step_creates_entry(hass):
    """Test successful user step creates config entry."""
    hp = MagicMock()
    hp.verify = AsyncMock()
    hp.dispose = AsyncMock()

    with (
        patch(
            "custom_components.regoheatpump.config_flow.HeatPump.connect",
            return_value=hp,
        ) as mock_connect,
        patch(
            "custom_components.regoheatpump.async_setup_entry",
            return_value=True,
        ),
    ):
        result = await hass.config_entries.flow.async_init(
            DOMAIN,
            context={"source": config_entries.SOURCE_USER},
        )

        assert result["type"] == "form"
        assert result["step_id"] == "user"

        result = await hass.config_entries.flow.async_configure(
            result["flow_id"],
            user_input={
                CONF_URL: "socket://HOST:5000/",
                CONF_REGO_TYPE: RegoType.REGO637.value,
            },
        )

    assert result["type"] == "create_entry"
    assert result["title"] == "Rego Heat Pump (Rego 637, socket://host:5000)"
    assert result["data"] == {
        CONF_URL: "socket://host:5000",
        CONF_REGO_TYPE: RegoType.REGO637.value,
    }

    mock_connect.assert_called_once_with(
        url="socket://host:5000",
        rego_type=RegoType.REGO637,
    )
    hp.verify.assert_awaited_once_with(retry=0)
    hp.dispose.assert_awaited_once()


async def test_user_step_cannot_connect(hass):
    """Test config flow handles connection failure."""
    hp = MagicMock()
    hp.verify = AsyncMock(side_effect=OSError("timeout"))
    hp.dispose = AsyncMock()

    with patch(
        "custom_components.regoheatpump.config_flow.HeatPump.connect",
        return_value=hp,
    ) as mock_connect:
        result = await hass.config_entries.flow.async_init(
            DOMAIN,
            context={"source": config_entries.SOURCE_USER},
        )

        assert result["type"] == "form"
        assert result["step_id"] == "user"

        result = await hass.config_entries.flow.async_configure(
            result["flow_id"],
            user_input={
                CONF_URL: "socket://host:5000",
                CONF_REGO_TYPE: RegoType.REGO636.value,
            },
        )

    assert result["type"] == "form"
    assert result["step_id"] == "user"
    assert result["errors"] == {"base": "cannot_connect"}

    mock_connect.assert_called_once_with(
        url="socket://host:5000",
        rego_type=RegoType.REGO636,
    )
    hp.verify.assert_awaited_once_with(retry=0)
    hp.dispose.assert_awaited_once()


async def test_user_step_aborts_if_already_configured(hass):
    """Test duplicate normalized URL is rejected."""
    existing_entry = MockConfigEntry(
        domain=DOMAIN,
        title="Rego Heat Pump (socket://host:5000)",
        data={
            CONF_URL: "socket://host:5000",
            CONF_REGO_TYPE: RegoType.REGO637.value,
        },
    )
    existing_entry.add_to_hass(hass)

    hp = MagicMock()
    hp.verify = AsyncMock()
    hp.dispose = AsyncMock()

    with patch(
        "custom_components.regoheatpump.config_flow.HeatPump.connect",
        return_value=hp,
    ) as mock_connect:
        result = await hass.config_entries.flow.async_init(
            DOMAIN,
            context={"source": config_entries.SOURCE_USER},
        )

        result = await hass.config_entries.flow.async_configure(
            result["flow_id"],
            user_input={
                CONF_URL: "socket://HOST:5000/",
                CONF_REGO_TYPE: RegoType.REGO636.value,
            },
        )

    assert result["type"] == "abort"
    assert result["reason"] == "already_configured"

    mock_connect.assert_not_called()
    hp.verify.assert_not_called()
    hp.dispose.assert_not_called()


async def test_reconfigure_shows_form_with_existing_value(hass):
    """Test reconfigure starts with form."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Rego Heat Pump (socket://old-host:5000)",
        data={
            CONF_URL: "socket://old-host:5000",
            CONF_REGO_TYPE: RegoType.REGO636.value,
        },
    )
    entry.add_to_hass(hass)

    result = await hass.config_entries.flow.async_init(
        DOMAIN,
        context={
            "source": config_entries.SOURCE_RECONFIGURE,
            "entry_id": entry.entry_id,
        },
    )

    assert result["type"] == "form"
    assert result["step_id"] == "reconfigure"

    schema_defaults = {
        k.schema: (k.default() if callable(k.default) else k.default)
        for k in result["data_schema"].schema
        if hasattr(k, "default")
    }
    assert schema_defaults[CONF_URL] == "socket://old-host:5000"
    assert schema_defaults[CONF_REGO_TYPE] == RegoType.REGO636.value


async def test_reconfigure_updates_entry(hass):
    """Test reconfigure updates URL and rego type."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Rego Heat Pump (socket://old-host:5000)",
        data={
            CONF_URL: "socket://old-host:5000",
            CONF_REGO_TYPE: RegoType.REGO637.value,
        },
    )
    entry.add_to_hass(hass)

    hp = MagicMock()
    hp.verify = AsyncMock()
    hp.dispose = AsyncMock()

    with (
        patch(
            "custom_components.regoheatpump.config_flow.HeatPump.connect",
            return_value=hp,
        ) as mock_connect,
        patch(
            "custom_components.regoheatpump.async_setup_entry",
            return_value=True,
        ),
    ):
        result = await hass.config_entries.flow.async_init(
            DOMAIN,
            context={
                "source": config_entries.SOURCE_RECONFIGURE,
                "entry_id": entry.entry_id,
            },
        )

        assert result["type"] == "form"
        assert result["step_id"] == "reconfigure"

        result = await hass.config_entries.flow.async_configure(
            result["flow_id"],
            user_input={
                CONF_URL: "socket://NEW-HOST:5000/",
                CONF_REGO_TYPE: RegoType.REGO636.value,
            },
        )

    assert result["type"] == "abort"
    assert result["reason"] == "reconfigure_successful"

    updated_entry = hass.config_entries.async_get_entry(entry.entry_id)
    assert updated_entry is not None
    assert updated_entry.data == {
        CONF_URL: "socket://new-host:5000",
        CONF_REGO_TYPE: RegoType.REGO636.value,
    }

    mock_connect.assert_called_once_with(
        url="socket://new-host:5000",
        rego_type=RegoType.REGO636,
    )
    hp.verify.assert_awaited_once_with(retry=0)
    hp.dispose.assert_awaited_once()


async def test_reconfigure_rejects_other_existing_entry(hass):
    """Test reconfigure aborts if URL belongs to another entry."""
    entry_a = MockConfigEntry(
        domain=DOMAIN,
        title="A",
        data={
            CONF_URL: "socket://a:5000",
            CONF_REGO_TYPE: RegoType.REGO637.value,
        },
    )
    entry_a.add_to_hass(hass)

    entry_b = MockConfigEntry(
        domain=DOMAIN,
        title="B",
        data={
            CONF_URL: "socket://b:5000",
            CONF_REGO_TYPE: RegoType.REGO636.value,
        },
    )
    entry_b.add_to_hass(hass)

    hp = MagicMock()
    hp.verify = AsyncMock()
    hp.dispose = AsyncMock()

    with patch(
        "custom_components.regoheatpump.config_flow.HeatPump.connect",
        return_value=hp,
    ) as mock_connect:
        result = await hass.config_entries.flow.async_init(
            DOMAIN,
            context={
                "source": config_entries.SOURCE_RECONFIGURE,
                "entry_id": entry_a.entry_id,
            },
        )

        assert result["type"] == "form"
        assert result["step_id"] == "reconfigure"

        result = await hass.config_entries.flow.async_configure(
            result["flow_id"],
            user_input={
                CONF_URL: "socket://B:5000/",
                CONF_REGO_TYPE: RegoType.REGO637.value,
            },
        )

    assert result["type"] == "abort"
    assert result["reason"] == "already_configured"

    unchanged_entry = hass.config_entries.async_get_entry(entry_a.entry_id)
    assert unchanged_entry is not None
    assert unchanged_entry.data == {
        CONF_URL: "socket://a:5000",
        CONF_REGO_TYPE: RegoType.REGO637.value,
    }

    mock_connect.assert_not_called()
    hp.verify.assert_not_called()
    hp.dispose.assert_not_called()


async def test_user_step_unexpected_error(hass):
    """Test config flow handles unexpected exception."""
    hp = MagicMock()
    hp.verify = AsyncMock(side_effect=RuntimeError("boom"))
    hp.dispose = AsyncMock()

    with patch(
        "custom_components.regoheatpump.config_flow.HeatPump.connect",
        return_value=hp,
    ) as mock_connect:
        result = await hass.config_entries.flow.async_init(
            DOMAIN,
            context={"source": config_entries.SOURCE_USER},
        )

        result = await hass.config_entries.flow.async_configure(
            result["flow_id"],
            user_input={
                CONF_URL: "socket://host:5000",
                CONF_REGO_TYPE: DEFAULT_REGO_TYPE,
            },
        )

    assert result["type"] == "form"
    assert result["step_id"] == "user"
    assert result["errors"] == {"base": "unknown"}

    mock_connect.assert_called_once_with(
        url="socket://host:5000",
        rego_type=RegoType(DEFAULT_REGO_TYPE),
    )
    hp.dispose.assert_awaited_once()


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        ("/dev/ttyUSB0", "/dev/ttyUSB0"),
        ("  /dev/serial/by-id/usb-FTDI_AB12  ", "/dev/serial/by-id/usb-FTDI_AB12"),
        ("socket://HOST:5000/", "socket://host:5000"),
        ("SOCKET://Host:5000", "socket://host:5000"),
        (
            "esphome://HeatPump.local/?port_name=Rego&key=AbC%2BdEf%3D",
            "esphome://heatpump.local/?port_name=Rego&key=AbC%2BdEf%3D",
        ),
        (
            "esphome://HeatPump.local:6053/Rego",
            "esphome://heatpump.local:6053/Rego",
        ),
        ("rfc2217://User:Pass@HOST:4000", "rfc2217://User:Pass@host:4000"),
    ],
)
def test_normalize_connection_url(url: str, expected: str) -> None:
    """Only scheme and host are lowercased; path, query and credentials are kept."""
    assert normalize_connection_url(url) == expected


async def _run_flow(hass, source: str, url: str, rego_type: RegoType, entry=None):
    """Run a user or reconfigure flow with a mocked heat pump."""
    hp = MagicMock()
    hp.verify = AsyncMock()
    hp.dispose = AsyncMock()

    context = {"source": source}
    if entry is not None:
        context["entry_id"] = entry.entry_id

    with (
        patch(
            "custom_components.regoheatpump.config_flow.HeatPump.connect",
            return_value=hp,
        ),
        patch(
            "custom_components.regoheatpump.async_setup_entry",
            return_value=True,
        ),
    ):
        result = await hass.config_entries.flow.async_init(DOMAIN, context=context)
        return await hass.config_entries.flow.async_configure(
            result["flow_id"],
            user_input={CONF_URL: url, CONF_REGO_TYPE: rego_type.value},
        )


async def test_user_step_title_hides_encryption_key(hass):
    """The entry title never contains the ESPHome API key; the data keeps it."""
    url = "esphome://HeatPump.local/?port_name=Rego&key=AbC%2BdEf%3D"

    result = await _run_flow(hass, config_entries.SOURCE_USER, url, RegoType.REGO637)

    assert result["type"] == "create_entry"
    assert result["title"] == (
        "Rego Heat Pump (Rego 637, esphome://heatpump.local/?port_name=Rego&key=***)"
    )
    assert result["data"][CONF_URL] == (
        "esphome://heatpump.local/?port_name=Rego&key=AbC%2BdEf%3D"
    )


@pytest.mark.parametrize(
    ("old_title", "expected_title"),
    [
        # Auto-generated title from an older version, containing the key
        (
            "Rego Heat Pump (Rego 637, esphome://hp.local/?key=old)",
            "Rego Heat Pump (Rego 637, esphome://hp.local/?key=***)",
        ),
        # Current auto-generated (redacted) title
        (
            "Rego Heat Pump (Rego 637, esphome://hp.local/?key=***)",
            "Rego Heat Pump (Rego 637, esphome://hp.local/?key=***)",
        ),
        # User renamed the entry: keep their title
        ("My heat pump", "My heat pump"),
    ],
)
async def test_reconfigure_refreshes_generated_title(hass, old_title, expected_title):
    """Reconfigure replaces generated titles but keeps user-chosen ones."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        title=old_title,
        data={
            CONF_URL: "esphome://hp.local/?key=old",
            CONF_REGO_TYPE: RegoType.REGO637.value,
        },
    )
    entry.add_to_hass(hass)

    result = await _run_flow(
        hass,
        config_entries.SOURCE_RECONFIGURE,
        "esphome://hp.local/?key=new",
        RegoType.REGO637,
        entry,
    )

    assert result["reason"] == "reconfigure_successful"
    updated = hass.config_entries.async_get_entry(entry.entry_id)
    assert updated.title == expected_title
    assert updated.data[CONF_URL] == "esphome://hp.local/?key=new"


def test_flow_outcomes_have_translations():
    """Every abort reason and error the flow can end with has a message."""
    translations = json.loads(
        (
            Path(__file__).parents[1]
            / "custom_components"
            / "regoheatpump"
            / "translations"
            / "en.json"
        ).read_text()
    )["config"]

    # Written out by hand: the outcomes used in config_flow.py.
    # "reconfigure_successful" is the default reason of a finished reconfigure.
    assert set(translations["abort"]) == {
        "already_configured",
        "reconfigure_successful",
        "unload_failed",
    }
    assert set(translations["error"]) == {"cannot_connect", "unknown"}


async def _reconfigure_loaded_entry(
    hass, *, loaded: bool, verify_error=None, unload_result=True, expect_raises=None
):
    """Reconfigure an entry (optionally loaded) and record the call order.

    With expect_raises, the reconfigure call must raise it and result is None.
    Returns (result, entry, calls, setup_mock, unload_mock).
    """
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="My heat pump",
        data={
            CONF_URL: "/dev/ttyUSB0",
            CONF_REGO_TYPE: RegoType.REGO637.value,
        },
    )
    entry.add_to_hass(hass)

    calls: list[str] = []

    async def setup_entry(hass_, entry_):
        calls.append("setup")
        return True

    async def unload_entry(hass_, entry_):
        calls.append("unload")
        return unload_result

    def connect(**kwargs):
        calls.append("connect")
        hp = MagicMock()
        hp.verify = AsyncMock(side_effect=verify_error)
        hp.dispose = AsyncMock()
        return hp

    with (
        patch(
            "custom_components.regoheatpump.async_setup_entry",
            side_effect=setup_entry,
        ) as setup_mock,
        patch(
            "custom_components.regoheatpump.async_unload_entry",
            side_effect=unload_entry,
        ) as unload_mock,
        patch(
            "custom_components.regoheatpump.config_flow.HeatPump.connect",
            side_effect=connect,
        ),
    ):
        if loaded:
            assert await hass.config_entries.async_setup(entry.entry_id)
            assert entry.state is ConfigEntryState.LOADED
        calls.clear()

        result = await hass.config_entries.flow.async_init(
            DOMAIN,
            context={
                "source": config_entries.SOURCE_RECONFIGURE,
                "entry_id": entry.entry_id,
            },
        )
        configure = hass.config_entries.flow.async_configure(
            result["flow_id"],
            user_input={
                CONF_URL: "/dev/ttyUSB0",
                CONF_REGO_TYPE: RegoType.REGO636.value,
            },
        )
        if expect_raises is None:
            result = await configure
        else:
            with pytest.raises(expect_raises):
                await configure
            result = None
        await hass.async_block_till_done()

    return result, entry, calls, setup_mock, unload_mock


async def test_reconfigure_loaded_entry_unloads_before_check(hass):
    """A loaded entry is unloaded before the check, then reloaded with new data."""
    result, entry, calls, _, _ = await _reconfigure_loaded_entry(hass, loaded=True)

    assert result["type"] == "abort"
    assert result["reason"] == "reconfigure_successful"
    # Unload releases the port before the check connects; reload sets up again.
    assert calls == ["unload", "connect", "setup"]
    assert entry.data[CONF_REGO_TYPE] == RegoType.REGO636.value
    assert entry.state is ConfigEntryState.LOADED


async def test_reconfigure_loaded_entry_restored_on_cannot_connect(hass):
    """A failed check puts the unloaded entry back and keeps its data."""
    result, entry, calls, _, _ = await _reconfigure_loaded_entry(
        hass, loaded=True, verify_error=RegoError("boom")
    )

    assert result["type"] == "form"
    assert result["step_id"] == "reconfigure"
    assert result["errors"] == {"base": "cannot_connect"}
    assert calls == ["unload", "connect", "setup"]
    assert entry.state is ConfigEntryState.LOADED
    assert entry.data[CONF_REGO_TYPE] == RegoType.REGO637.value


async def test_reconfigure_loaded_entry_restored_on_unexpected_error(hass):
    """An unexpected check error also restores the unloaded entry."""
    result, entry, calls, _, _ = await _reconfigure_loaded_entry(
        hass, loaded=True, verify_error=RuntimeError("boom")
    )

    assert result["type"] == "form"
    assert result["errors"] == {"base": "unknown"}
    assert calls == ["unload", "connect", "setup"]
    assert entry.state is ConfigEntryState.LOADED
    assert entry.data[CONF_REGO_TYPE] == RegoType.REGO637.value


async def test_reconfigure_loaded_entry_restored_on_cancel(hass):
    """A cancelled check schedules the restore of the unloaded entry."""
    _, entry, calls, _, _ = await _reconfigure_loaded_entry(
        hass,
        loaded=True,
        verify_error=asyncio.CancelledError(),
        expect_raises=asyncio.CancelledError,
    )

    assert calls == ["unload", "connect", "setup"]
    assert entry.state is ConfigEntryState.LOADED
    assert entry.data[CONF_REGO_TYPE] == RegoType.REGO637.value


async def test_reconfigure_not_loaded_entry_is_left_alone(hass):
    """An entry that is not loaded is neither unloaded nor set up on failure."""
    result, entry, calls, setup_mock, unload_mock = await _reconfigure_loaded_entry(
        hass, loaded=False, verify_error=RegoError("boom")
    )

    assert result["errors"] == {"base": "cannot_connect"}
    assert calls == ["connect"]
    unload_mock.assert_not_called()
    setup_mock.assert_not_called()
    assert entry.state is ConfigEntryState.NOT_LOADED


async def test_reconfigure_aborts_when_unload_fails(hass):
    """A failed unload aborts before the check and leaves the entry alone."""
    result, entry, calls, setup_mock, _ = await _reconfigure_loaded_entry(
        hass, loaded=True, unload_result=False
    )

    assert result["type"] == "abort"
    assert result["reason"] == "unload_failed"
    # No check connection and no restore attempt.
    assert calls == ["unload"]
    setup_mock.assert_called_once()  # only the initial setup
    assert entry.data[CONF_REGO_TYPE] == RegoType.REGO637.value
