from __future__ import annotations
import logging
from homeassistant.components.light import (
    ColorMode,
    LightEntity,
    LightEntityFeature,
    ATTR_BRIGHTNESS,
    ATTR_RGB_COLOR,
    ATTR_COLOR_TEMP_KELVIN,
    ATTR_EFFECT,
)
from homeassistant.core import HomeAssistant
from homeassistant.config_entries import ConfigEntry
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers import device_registry

# ВАЖНО: из const берем и «сырые» effect-ключи/ID, и красивые лейблы
from .const import (
    DOMAIN,
    EFFECTS_MAP,        # {"crossfade_red": 0x8B, ...}
    EFFECTS_MELK_MAP,   # {"auto_play": 0x00, ...}
    EFFECT_LABELS,      # {"crossfade_red": "🔴 Fade Red", ...}
)
from .elkbledom import BLEDOMInstance

_LOGGER = logging.getLogger(__name__)


# =========================
# Регистрация платформы
# =========================
async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
):
    instance: BLEDOMInstance = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([BLEDOMLight(instance, entry.data["name"], entry.entry_id)])


class BLEDOMLight(LightEntity):
    """ELK-BLEDOM RGB/CCT light с красивыми лейблами эффектов."""

    _attr_supported_color_modes = {ColorMode.RGB, ColorMode.COLOR_TEMP}
    _attr_color_mode = ColorMode.RGB
    _attr_min_color_temp_kelvin = 1800
    _attr_max_color_temp_kelvin = 7000
    _attr_supported_features = LightEntityFeature.EFFECT

    def __init__(self, instance: BLEDOMInstance, name: str, entry_id: str) -> None:
            self._instance = instance
            self._attr_name = name
            self._entry_id = entry_id
            self._attr_unique_id = f"{self._instance.address}_light"
            self._last_color_mode = ColorMode.RGB

            # Текущее «сырое» имя эффекта (ключ из const), по умолчанию none
            self._current_effect_key: str = "none"

            # Определяем тип устройства для фильтрации эффектов
            self._is_melk = self._instance.is_melk

            # Подготовим красивые списки/мапы для UI
            # MELK устройства: только MELK эффекты; ELK устройства: только ELK эффекты
            if self._is_melk:
                effect_keys = ["none"] + [k for k in EFFECTS_MELK_MAP.keys() if k != "none"]
            else:
                effect_keys = ["none"] + [k for k in EFFECTS_MAP.keys() if k != "none"]

            pretty = []
            for key in effect_keys:
                pretty.append(EFFECT_LABELS.get(key, key))

            self._pretty_effect_list = pretty                          # список красивых строк
            self._key2pretty = {k: EFFECT_LABELS.get(k, k) for k in effect_keys}
            # обратная мапа: красивая строка -> «сырой» ключ
            self._pretty2key = {v: k for k, v in self._key2pretty.items()}
            # мапа: ключ -> True если это MELK эффект (для роутинга)
            self._melk_effect_keys = set(EFFECTS_MELK_MAP.keys())

    # -----------------------
    # Обязательные свойства
    # -----------------------
    @property
    def is_on(self):
        return self._instance.is_on

    @property
    def brightness(self):
        return self._instance.brightness

    @property
    def rgb_color(self):
        return self._instance.rgb_color

    @property
    def color_temp_kelvin(self):
        return self._instance.color_temp_kelvin

    @property
    def color_mode(self):
        return self._last_color_mode

    # Красивый текущий эффект:
    @property
    def effect(self) -> str | None:
        return self._key2pretty.get(self._current_effect_key, "none")

    # Список эффектов для селектора — красивые лейблы:
    @property
    def effect_list(self) -> list[str] | None:
        return self._pretty_effect_list

    @property
    def device_info(self) -> DeviceInfo:
        return DeviceInfo(
            identifiers={(DOMAIN, self._instance.address)},
            name=self._attr_name,
            manufacturer="ELK-BLEDOM",
            model="RGB Controller",
            connections={(device_registry.CONNECTION_NETWORK_MAC, self._instance.address)},
        )

    # --------------------------------
    # Управление
    # --------------------------------
    async def async_turn_on(self, **kwargs):
        _LOGGER.debug("Turn ON with kwargs: %s", kwargs)

        # Если явно запрошен цвет/эффект — kwargs полностью описывают desired
        # состояние, поэтому сохранённый эффект НЕ воспроизводим. Иначе каждый
        # turn_on перезапускал анимацию поверх выбранной статики (откат к эффекту).
        explicit_mode = (
            ATTR_RGB_COLOR in kwargs
            or ATTR_COLOR_TEMP_KELVIN in kwargs
            or ATTR_EFFECT in kwargs
        )
        if not self._instance.is_on:
            await self._instance.turn_on(restore_effect=not explicit_mode)
        elif not kwargs:
            await self._instance.turn_on(restore_effect=True)

        if ATTR_BRIGHTNESS in kwargs:
            await self._instance.set_brightness(kwargs[ATTR_BRIGHTNESS])

        if ATTR_RGB_COLOR in kwargs:
            self._last_color_mode = ColorMode.RGB
            await self._instance.set_color(kwargs[ATTR_RGB_COLOR])
            self._current_effect_key = "none"

        if ATTR_COLOR_TEMP_KELVIN in kwargs:
            self._last_color_mode = ColorMode.COLOR_TEMP
            await self._instance.set_color_temp_kelvin(kwargs[ATTR_COLOR_TEMP_KELVIN])
            self._current_effect_key = "none"

        if ATTR_EFFECT in kwargs:
            # Пользователь присылает КРАСИВОЕ имя (из effect_list)
            pretty_name = kwargs[ATTR_EFFECT]
            # Конвертим в «сырой» ключ, если возможно
            effect_key = self._pretty2key.get(pretty_name, pretty_name)
            if effect_key == "none":
                # "💡 Static": для MELK 0x00 — это Auto Play (эффект!), а не выключатель,
                # поэтому статичный режим реализуем через статичный цвет.
                await self._instance.set_effect(0x00)
                self._current_effect_key = "none"
                _LOGGER.debug("Static mode: effect cleared")
            elif effect_key in EFFECTS_MAP:
                effect_id = EFFECTS_MAP[effect_key]
                await self._instance.set_effect(effect_id)
                self._current_effect_key = effect_key
                _LOGGER.debug("Applied effect: key=%s id=0x%02X", effect_key, effect_id)
            elif effect_key in EFFECTS_MELK_MAP:
                effect_id = EFFECTS_MELK_MAP[effect_key]
                await self._instance.set_effect_melk(effect_id)
                self._current_effect_key = effect_key
                _LOGGER.debug("Applied MELK effect: key=%s id=0x%02X", effect_key, effect_id)

        if not kwargs:
            # Instance turn_on() now restores effect or color automatically
            pass

        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs):
        await self._instance.turn_off()
        # оставляем запомненным последний выбранный эффект; UI сам его покажет
        self.async_write_ha_state()
