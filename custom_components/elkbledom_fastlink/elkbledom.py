import asyncio
import logging
import json
import os
from typing import Tuple, TypeVar, Callable, cast, Any
from bleak.backends.service import BleakGATTServiceCollection

# Совместимость с разными версиями bleak
try:
    from bleak.exc import BleakDBusError
except Exception:
    try:
        from bleak.exc import BleakError as BleakDBusError
    except Exception:
        class BleakDBusError(Exception):
            pass

from bleak_retry_connector import (
    BleakClientWithServiceCache,
    BleakNotFoundError,
    BLEAK_RETRY_EXCEPTIONS as BLEAK_EXCEPTIONS,
    establish_connection,
)
from homeassistant.components.bluetooth import async_ble_device_from_address
from homeassistant.exceptions import ConfigEntryNotReady
from .const import DEFAULT_BRIGHTNESS_MODE

LOGGER = logging.getLogger(__name__)

# ---------------------------------------------------------
# BLE-названия и настройки
# ---------------------------------------------------------
NAME_ARRAY = ["ELK-BLEDDM", "ELK-BLE", "LEDBLE", "MELK", "ELK-BULB2", "ELK-BULB", "ELK-LAMPL", "MELK-OG10W"]
WRITE_CHARACTERISTIC_UUIDS = ["0000fff3-0000-1000-8000-00805f9b34fb"] * 8
TURN_ON_CMD = [
    [0x7E, 0x00, 0x04, 0xF0, 0x00, 0x01, 0xFF, 0x00, 0xEF],  # ELK-BLEDDM
    [0x7E, 0x00, 0x04, 0xF0, 0x00, 0x01, 0xFF, 0x00, 0xEF],  # ELK-BLE
    [0x7E, 0x00, 0x04, 0xF0, 0x00, 0x01, 0xFF, 0x00, 0xEF],  # LEDBLE
    [0x7E, 0x04, 0x04, 0x01, 0x00, 0x01, 0xFF, 0x00, 0xEF],  # MELK (per LED_UNION protocol)
    [0x7E, 0x00, 0x04, 0xF0, 0x00, 0x01, 0xFF, 0x00, 0xEF],  # ELK-BULB2
    [0x7E, 0x00, 0x04, 0xF0, 0x00, 0x01, 0xFF, 0x00, 0xEF],  # ELK-BULB
    [0x7E, 0x00, 0x04, 0xF0, 0x00, 0x01, 0xFF, 0x00, 0xEF],  # ELK-LAMPL
    [0x7E, 0x07, 0x04, 0xFF, 0x00, 0x01, 0x02, 0x01, 0xEF],  # MELK-OG10W
]
TURN_OFF_CMD = [
    [0x7E, 0x00, 0x04, 0x00, 0x00, 0x00, 0xFF, 0x00, 0xEF],  # ELK-BLEDDM
    [0x7E, 0x00, 0x04, 0x00, 0x00, 0x00, 0xFF, 0x00, 0xEF],  # ELK-BLE
    [0x7E, 0x00, 0x04, 0x00, 0x00, 0x00, 0xFF, 0x00, 0xEF],  # LEDBLE
    [0x7E, 0x04, 0x04, 0x00, 0x00, 0x00, 0xFF, 0x00, 0xEF],  # MELK (per LED_UNION protocol)
    [0x7E, 0x00, 0x04, 0x00, 0x00, 0x00, 0xFF, 0x00, 0xEF],  # ELK-BULB2
    [0x7E, 0x00, 0x04, 0x00, 0x00, 0x00, 0xFF, 0x00, 0xEF],  # ELK-BULB
    [0x7E, 0x00, 0x04, 0x00, 0x00, 0x00, 0xFF, 0x00, 0xEF],  # ELK-LAMPL
    [0x7E, 0x07, 0x04, 0x00, 0x00, 0x00, 0x02, 0x01, 0xEF],  # MELK-OG10W
]

# Реалистичные диапазоны кельвинов для RGB-эмуляции
MIN_COLOR_TEMPS_K = [1800] * 7 + [1800]
MAX_COLOR_TEMPS_K = [7000] * 7 + [7000]

DEFAULT_ATTEMPTS = 3
BLEAK_BACKOFF_TIME = 0.25
STATE_FILE = "/config/.storage/elkbledom_fastlink_state.json"
RETRY_BACKOFF_EXCEPTIONS = (BleakDBusError,)
WrapFuncType = TypeVar("WrapFuncType", bound=Callable[..., Any])

# ---------------------------------------------------------
# Декоратор безопасных повторных попыток BLE
# ---------------------------------------------------------
def retry_bluetooth_connection_error(func: WrapFuncType) -> WrapFuncType:
    async def _async_wrap_retry(self: "BLEDOMInstance", *args, **kwargs):
        for attempt in range(DEFAULT_ATTEMPTS):
            try:
                return await func(self, *args, **kwargs)
            except BleakNotFoundError:
                raise
            except RETRY_BACKOFF_EXCEPTIONS as err:
                if attempt == DEFAULT_ATTEMPTS - 1:
                    LOGGER.error("%s: BLE retry exhausted: %s", self.name, err)
                    raise
                await asyncio.sleep(BLEAK_BACKOFF_TIME)
            except BLEAK_EXCEPTIONS as err:
                if attempt == DEFAULT_ATTEMPTS - 1:
                    LOGGER.error("%s: BLE exception: %s", self.name, err)
                    raise
                await asyncio.sleep(BLEAK_BACKOFF_TIME)
            except Exception as err:
                # Catch-all for any other BLE-related errors (timeouts, etc.)
                if attempt == DEFAULT_ATTEMPTS - 1:
                    LOGGER.error("%s: unexpected BLE error: %s", self.name, err)
                    raise
                await asyncio.sleep(BLEAK_BACKOFF_TIME)
    return cast(WrapFuncType, _async_wrap_retry)

# ---------------------------------------------------------
# Класс экземпляра устройства
# ---------------------------------------------------------
class BLEDOMInstance:
    def __init__(self, address, reset: bool, delay: int, hass) -> None:
        self.address = address
        self._reset = reset
        self._delay = delay
        self._hass = hass

        self._device = async_ble_device_from_address(hass, address)
        if not self._device:
            raise ConfigEntryNotReady(f"Bluetooth device {address} not found.")

        self._client: BleakClientWithServiceCache | None = None
        self._connect_lock = asyncio.Lock()
        self._cached_services: BleakGATTServiceCollection | None = None
        self._write_uuid = None
        self._reconnect_task: asyncio.Task | None = None  # single-flight guard
        self._stopped = False  # set True in stop() to halt reconnect loop
        self._connecting = False  # true while _ensure_connected is running
        self._write_lock = asyncio.Lock()  # serialize writes to prevent buffer overflow
        self._paired = False  # track if we've bonded with the device
        self._pair_supported = True  # становится False, если адаптер/прокси не умеет SMP

        # Начальные значения
        self._is_on = False
        self._rgb_color: Tuple[int, int, int] = (255, 255, 255)
        self._brightness: int = 255
        self._color_temp_kelvin: int = 5000

        self._effect_speed: int = 16
        self._last_effect: int | None = None
        self._last_speed_write: float = 0.0  # timestamp of last speed command
        self._speed_write_lock = asyncio.Lock()  # prevent concurrent speed writes

        self._min_color_temp_kelvin = 1800
        self._max_color_temp_kelvin = 7000

        self._brightness_mode: str = DEFAULT_BRIGHTNESS_MODE
        self._is_melk_og10w = False  # Флаг для специальной модели
        self._is_melk = False        # Общий флаг: MELK или ELK

        self._detect_model()
        asyncio.create_task(self._async_init_state())
        asyncio.create_task(self._delayed_connect())
        asyncio.create_task(self._heartbeat())

    # ---------------------------------------------------------
    # JSON-состояние (асинхронно)
    # ---------------------------------------------------------
    def _load_state_sync(self):
        try:
            os.makedirs(os.path.dirname(STATE_FILE), exist_ok=True)
            if os.path.exists(STATE_FILE):
                with open(STATE_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    return data.get(self.address, {})
        except Exception as e:
            LOGGER.warning("Failed to load state for %s: %s", self.address, e)
        return {}

    async def _async_load_state(self):
        return await self._hass.async_add_executor_job(self._load_state_sync)

    def _save_state_sync(self, payload: dict | None = None):
        try:
            os.makedirs(os.path.dirname(STATE_FILE), exist_ok=True)
            data: dict = {}
            if os.path.exists(STATE_FILE):
                try:
                    with open(STATE_FILE, "r", encoding="utf-8") as f:
                        data = json.load(f)
                except json.JSONDecodeError:
                    data = {}

            if payload is None:
                payload = {
                    "rgb": self._rgb_color,
                    "brightness": self._brightness,
                    "color_temp": self._color_temp_kelvin,
                    "brightness_mode": self._brightness_mode,
                    "last_effect": getattr(self, "_last_effect", None),
                    "effect_speed": getattr(self, "_effect_speed", 16),
                }

            data[self.address] = payload
            with open(STATE_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            LOGGER.error("Failed to save state for %s: %s", self.address, e)

    async def _async_save_state(self, payload: dict | None = None):
        await self._hass.async_add_executor_job(self._save_state_sync, payload)

    async def _async_init_state(self):
        state = await self._async_load_state()
        self._rgb_color = tuple(state.get("rgb", (255, 255, 255)))  # type: ignore[arg-type]
        self._brightness = int(state.get("brightness", 255))
        self._color_temp_kelvin = int(state.get("color_temp", 5000))
        self._brightness_mode = str(state.get("brightness_mode", DEFAULT_BRIGHTNESS_MODE))
        self._last_effect = state.get("last_effect")
        self._effect_speed = int(state.get("effect_speed", 16))

    # ---------------------------------------------------------
    # Режим яркости и переподключение
    # ---------------------------------------------------------
    async def apply_brightness_mode(self, mode: str):
        mode = (mode or DEFAULT_BRIGHTNESS_MODE).lower()
        if mode not in ("auto", "rgb", "native"):
            mode = DEFAULT_BRIGHTNESS_MODE
        if mode == self._brightness_mode:
            return
        self._brightness_mode = mode
        await self._async_save_state()
        await self.reconnect()

    async def reconnect(self):
        try:
            await self.stop()
        except Exception:
            pass
        self._stopped = False  # allow reconnect loops to run again
        await asyncio.sleep(1.0)
        await self._ensure_connected()
        LOGGER.info("%s: reconnected after mode change (%s)", self.name, self._brightness_mode)

    # ---------------------------------------------------------
    # Свойства
    # ---------------------------------------------------------
    @property
    def name(self):
        return self._device.name if self._device else self.address

    @property
    def is_on(self) -> bool:
        """Состояние включения устройства."""
        return getattr(self, "_is_on", False)

    @property
    def is_melk(self) -> bool:
        """True если это MELK устройство (Magic Lantern), False для ELK."""
        return getattr(self, "_is_melk", False)

    @property
    def brightness(self) -> int:
        return getattr(self, "_brightness", 255)

    @property
    def rgb_color(self) -> tuple[int, int, int]:
        return getattr(self, "_rgb_color", (255, 255, 255))

    @property
    def color_temp_kelvin(self) -> int:
        return getattr(self, "_color_temp_kelvin", 5000)

    # ---------------------------------------------------------
    # Подключение BLE
    # ---------------------------------------------------------
    async def _delayed_connect(self):
        await asyncio.sleep(3)
        try:
            await self._ensure_connected()
        except Exception as e:
            LOGGER.warning("%s: initial connect failed: %s — scheduling reconnect", self._device.name, e)
            self._schedule_reconnect()

    def _detect_model(self):
        for i, name in enumerate(NAME_ARRAY):
            if self._device.name and self._device.name.lower().startswith(name.lower()):
                self._turn_on_cmd = TURN_ON_CMD[i]
                self._turn_off_cmd = TURN_OFF_CMD[i]
                self._min_color_temp_kelvin = MIN_COLOR_TEMPS_K[i]
                self._max_color_temp_kelvin = MAX_COLOR_TEMPS_K[i]
                # Проверяем, является ли это моделью MELK-OG10W
                if name == "MELK-OG10W":
                    self._is_melk_og10w = True
                    LOGGER.info("%s: detected as MELK-OG10W model", self.name)
                # Общий флаг MELK для любых MELK устройств (индексы 3 и 7)
                if name in ("MELK", "MELK-OG10W"):
                    self._is_melk = True
                    LOGGER.info("%s: detected as MELK device", self.name)
                return
        self._turn_on_cmd = TURN_ON_CMD[0]
        self._turn_off_cmd = TURN_OFF_CMD[0]

    @retry_bluetooth_connection_error
    async def _ensure_connected(self):
        if self._client and self._client.is_connected:
            return
        self._connecting = True
        try:
            async with self._connect_lock:
                try:
                    client = await establish_connection(
                        BleakClientWithServiceCache,
                        self._device,
                        self._device.name,
                        self._disconnected,
                        cached_services=self._cached_services,
                    )
                    self._client = client
                    self._cached_services = client.services
                    for ch in WRITE_CHARACTERISTIC_UUIDS:
                        c = client.services.get_characteristic(ch)
                        if c:
                            self._write_uuid = c
                            break
                    LOGGER.info("%s connected", self._device.name)
                    # Attempt pairing (bonding) on first connect — reuses LTK on reconnect
                    if not self._paired and self._pair_supported:
                        try:
                            await client.pair()
                            self._paired = True
                            LOGGER.info("%s: paired (bonded), LTK stored for encrypted reconnects", self._device.name)
                        except Exception as pair_err:
                            # -95 = EOPNOTSUPP: Bluetooth-прокси (ESPHome) и часть
                            # адаптеров не поддерживают SMP-сопряжение через BlueZ.
                            # Пробуем один раз, дальше не повторяем.
                            text = f"{pair_err}".lower()
                            if "-95" in text or "eopnotsupp" in text or "notsupported" in text or "not supported" in text:
                                self._pair_supported = False
                                LOGGER.info("%s: SMP pairing unsupported by this adapter/proxy — bonding disabled", self._device.name)
                            else:
                                LOGGER.warning("%s: pairing failed (continuing unauthenticated): %s", self._device.name, pair_err)
                except Exception as e:
                    LOGGER.error("%s: connection failed: %s", self._device.name, e)
                    self._cached_services = None
                    self._write_uuid = None
                    raise  # let the reconnect loop handle retries with backoff
        finally:
            self._connecting = False

    def _disconnected(self, _client):
        LOGGER.warning("%s: disconnected", self._device.name)
        # Don't schedule reconnect if _ensure_connected is already running (it will retry)
        if not self._connecting:
            self._schedule_reconnect()

    def _schedule_reconnect(self):
        """Start a single reconnect chain if one isn't already running."""
        if self._stopped:
            return
        if self._reconnect_task and not self._reconnect_task.done():
            return  # already reconnecting — don't stack more
        self._reconnect_task = asyncio.create_task(self._reconnect_loop())

    async def _reconnect_loop(self):
        """Reconnect with exponential backoff until successful or stopped."""
        delay = 5
        while not self._stopped:
            if self._client and self._client.is_connected:
                return  # already connected
            LOGGER.info("%s: reconnect attempt (backoff %ds)", self._device.name, delay)
            await asyncio.sleep(delay)
            if self._stopped:
                return
            try:
                await self._ensure_connected()
                LOGGER.info("%s: reconnected successfully", self._device.name)
                return
            except Exception as e:
                LOGGER.error("%s: reconnect failed: %s — retrying in %ds", self._device.name, e, delay * 2)
                # Dispose the failed client to free BLE resources
                if self._client:
                    try:
                        await self._client.dispose()
                    except Exception:
                        pass
                    self._client = None
                self._cached_services = None
                self._write_uuid = None
                self._paired = False  # allow re-pairing on next successful connect
                delay = min(delay * 2, 60)  # cap at 60s

    async def _heartbeat(self):
        while not self._stopped:
            try:
                if not self._client or not self._client.is_connected:
                    LOGGER.info("%s: heartbeat detected disconnect, reconnecting", self._device.name)
                    self._schedule_reconnect()
            except Exception as e:
                LOGGER.error("%s: heartbeat error: %s", self._device.name, e)
            await asyncio.sleep(30)

    # ---------------------------------------------------------
    # BLE-команды
    # ---------------------------------------------------------
    @retry_bluetooth_connection_error
    async def _write(self, data: list[int]):
        await self._ensure_connected()
        if not self._write_uuid:
            raise RuntimeError("Write characteristic not available")
        async with self._write_lock:
            try:
                await self._client.write_gatt_char(self._write_uuid, bytearray(data), False)
                # Small delay to prevent overwhelming the device's tiny BLE buffer
                # Elk-bledom controllers drop connection if flooded with writes
                await asyncio.sleep(0.05)
            except Exception as e:
                LOGGER.warning("%s: write failed (%s), triggering reconnect", self._device.name, e)
                # Force reconnect on next operation
                if self._client:
                    try:
                        await self._client.disconnect()
                    except Exception:
                        pass
                self._client = None
                self._cached_services = None
                self._write_uuid = None
                self._paired = False  # allow re-pairing on next successful connect
                raise

    @retry_bluetooth_connection_error
    async def turn_on(self, restore_effect: bool = True):
        await self._write(self._turn_on_cmd)
        await asyncio.sleep(0.2)
        # Восстанавливаем эффект, только если он был активен И его не отменили
        # явным выбором статичного цвета (restore_effect=False).
        # Иначе каждый turn_on перезапускал анимацию поверх выбранной статики.
        last_effect = getattr(self, "_last_effect", None)
        if restore_effect and last_effect is not None:
            if self._is_melk:
                await self.set_effect_melk(last_effect)  # type: ignore[arg-type]
            else:
                await self.set_effect(last_effect)  # type: ignore[arg-type]
            # Also restore effect speed
            effect_speed = getattr(self, "_effect_speed", None)
            if effect_speed is not None:
                await self.set_effect_speed(effect_speed)
        elif restore_effect:
            await self.set_color(self._rgb_color, self._brightness)
        self._is_on = True

    @retry_bluetooth_connection_error
    async def turn_off(self):
        await self._async_save_state()
        await self._write(self._turn_off_cmd)
        self._is_on = False

    async def _write_native_brightness(self, percent: int):
        p = max(0, min(int(percent), 100))
        await self._write([0x7E, 0x04, 0x01, p, 0xFF, 0x00, 0xFF, 0x00, 0xEF])

    async def _write_melk_og10w_cold_white(self, intensity: int):
        """Спеціальна команда для холодного білого світла MELK-OG10W"""
        i = max(0, min(int(intensity), 255))
        percent = int(i * 100 / 255)
        await self._write([0x7E, 0x07, 0x05, 0x01, percent, 0xFF, 0x02, 0x01, 0xEF])

    @retry_bluetooth_connection_error
    async def set_brightness(self, value: int):
        self._brightness = max(1, min(int(value), 255))
        r, g, b = self._rgb_color
        percent = round(self._brightness * 100 / 255)
        mode = (self._brightness_mode or DEFAULT_BRIGHTNESS_MODE).lower()

        async def write_rgb_scaled():
            scale = self._brightness / 255.0
            rr, gg, bb = int(r * scale), int(g * scale), int(b * scale)
            await self._write([0x7E, 0x00, 0x05, 0x03, rr, gg, bb, 0x00, 0xEF])

        async def write_native_then_rgb():
            await self._write_native_brightness(percent)
            await asyncio.sleep(0.05)
            await self._write([0x7E, 0x00, 0x05, 0x03, r, g, b, 0x00, 0xEF])

        try:
            if mode == "rgb":
                await write_rgb_scaled()
            elif mode == "native":
                await write_native_then_rgb()
            else:
                try:
                    await write_native_then_rgb()
                    LOGGER.debug("%s: brightness auto→native success (%s%%)", self.name, percent)
                except Exception as e:
                    LOGGER.warning("%s: native failed (%s), fallback to RGB: %s", self.name, percent, e)
                    await write_rgb_scaled()
        finally:
            await self._async_save_state()

    @retry_bluetooth_connection_error
    async def set_color(self, rgb: Tuple[int, int, int], brightness: int | None = None):
        if brightness is not None:
            self._brightness = max(1, min(int(brightness), 255))
        r, g, b = (max(0, min(255, c)) for c in rgb)
        self._rgb_color = (int(r), int(g), int(b))

        scale = self._brightness / 255.0
        rr, gg, bb = int(r * scale), int(g * scale), int(b * scale)
        await self._write([0x7E, 0x00, 0x05, 0x03, rr, gg, bb, 0x00, 0xEF])

        # Статичный цвет = эффект выключен. Без этого следующий turn_on()
        # проигрывал бы сохранённый эффект поверх выбранной статики.
        self._last_effect = None
        self._is_on = True
        await self._async_save_state()

    @retry_bluetooth_connection_error
    async def set_color_temp_kelvin(self, value: int, brightness: int | None = None):
        k_min, k_max = self._min_color_temp_kelvin, self._max_color_temp_kelvin
        k = max(k_min, min(int(value), k_max))
        self._color_temp_kelvin = k

        if brightness is not None:
            self._brightness = max(1, min(int(brightness), 255))

        # Для MELK-OG10W використовуємо спеціальну команду для холодного білого
        if self._is_melk_og10w and k > 5000:  # Холодний білий
            await self._write_melk_og10w_cold_white(self._brightness)
            self._is_on = True
            await self._async_save_state()
            return

        # Для інших моделей або теплого світла - стандартна RGB-емуляція
        warm = (255, 138, 18)
        cool = (180, 220, 255)
        t = (k - k_min) / (k_max - k_min) if k_max > k_min else 1.0

        r = int(warm[0] + (cool[0] - warm[0]) * t)
        g = int(warm[1] + (cool[1] - warm[1]) * t)
        b = int(warm[2] + (cool[2] - warm[2]) * t)

        await self.set_color((r, g, b), self._brightness)

    @retry_bluetooth_connection_error
    async def set_effect(self, value: int):
        try:
            await self._ensure_connected()
            if value in (0x00, None):
                await self.set_color(self._rgb_color, self._brightness)
                self._last_effect = None
                return
            await self._write([0x7E, 0x00, 0x03, value, 0x03, 0x00, 0x00, 0x00, 0xEF])
            self._last_effect = value
            await self._async_save_state()
        except Exception as e:
            LOGGER.error("%s: set_effect error: %s", self.name, e)

    @retry_bluetooth_connection_error
    async def set_effect_melk(self, value: int):
        """MELK (Magic Lantern) effect — frame: 7e 05 03 <id> 06 ff ff 00 ef

        Note: 0x00 is a valid effect ID (auto_play) for MELK, not 'off'.
        To stop MELK effects, send a static color instead.
        """
        try:
            await self._ensure_connected()
            if value is None:
                await self.set_color(self._rgb_color, self._brightness)
                self._last_effect = None
                return
            # 0x00 is a VALID effect (auto_play) for MELK - don't treat as 'off'
            await self._write([0x7E, 0x05, 0x03, value, 0x06, 0xFF, 0xFF, 0x00, 0xEF])
            self._last_effect = value
            await self._async_save_state()
        except Exception as e:
            LOGGER.error("%s: set_effect_melk error: %s", self.name, e)

    @retry_bluetooth_connection_error
    async def set_effect_speed(self, speed: int):
        """Effect speed — frame: 7e 04 02 <speed> ff ff ff 00 ef (0..100, same for ELK and MELK)"""
        # Debounce: prevent flooding the BLE connection with rapid speed changes
        async with self._speed_write_lock:
            now = asyncio.get_event_loop().time()
            min_interval = 0.15  # 150ms minimum between speed commands
            elapsed = now - self._last_speed_write
            if elapsed < min_interval:
                await asyncio.sleep(min_interval - elapsed)
            try:
                await self._ensure_connected()
                s = max(0, min(int(speed), 100))
                self._effect_speed = s
                await self._write([0x7E, 0x04, 0x02, s, 0xFF, 0xFF, 0xFF, 0x00, 0xEF])
                self._last_speed_write = asyncio.get_event_loop().time()
                await self._async_save_state()
            except Exception as e:
                LOGGER.error("%s: set_effect_speed error: %s", self.name, e)

    async def stop(self):
        self._stopped = True
        # Cancel any in-flight reconnect loop
        if self._reconnect_task and not self._reconnect_task.done():
            self._reconnect_task.cancel()
        await self._async_save_state()
        if self._client and self._client.is_connected:
            await self._client.disconnect()
