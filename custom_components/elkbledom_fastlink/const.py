from enum import Enum

# =========================================================
# Основные константы
# =========================================================
DOMAIN = "elkbledom_fastlink"

CONF_RESET = "reset"
CONF_DELAY = "delay"

# Режимы яркости
CONF_BRIGHTNESS_MODE = "brightness_mode"
BRIGHTNESS_MODES = ["auto", "rgb", "native"]
DEFAULT_BRIGHTNESS_MODE = "auto"


# =========================================================
# Эффекты контроллера (все поддерживаемые команды)
# =========================================================
class EFFECTS(Enum):
    none = 0x00

    # --- Jump (резкие переходы) ---
    jump_red_green_blue = 0x87
    jump_red_green_blue_yellow_cyan_magenta_white = 0x88

    # --- Crossfade (плавные переходы) ---
    crossfade_red_green_blue = 0x89
    crossfade_red_green_blue_yellow_cyan_magenta_white = 0x8A
    crossfade_red = 0x8B
    crossfade_green = 0x8C
    crossfade_blue = 0x8D
    crossfade_yellow = 0x8E
    crossfade_cyan = 0x8F
    crossfade_magenta = 0x90
    crossfade_white = 0x91
    crossfade_red_green = 0x92
    crossfade_red_blue = 0x93
    crossfade_green_blue = 0x94

    # --- Blink (мигание) ---
    blink_red_green_blue_yellow_cyan_magenta_white = 0x95
    blink_red = 0x96
    blink_green = 0x97
    blink_blue = 0x98
    blink_yellow = 0x99
    blink_cyan = 0x9A
    blink_magenta = 0x9B
    blink_white = 0x9C


# =========================================================
# MELK (Magic Lantern) эффекты — формат: 7e 05 03 <id> 06 ff ff 00 ef
# =========================================================
class EFFECTS_MELK(Enum):
    none = 0x00

    # --- Basic (базовые/omni-color) ---
    auto_play = 0x00           # Auto Play — первый omni-color эффект
    magic_forward = 0x01       # Magic Forward
    magic_back = 0x02          # Magic Back
    seven_color_energy = 0xD4  # 7-Color Energy (212)
    seven_color_jump = 0xC1    # 7-Color Jump (193)
    rgb_jump = 0xC2            # R-G-B Jump (194)
    ycp_jump = 0xC3            # Y-C-P Jump (195)
    seven_color_strobe = 0xC4  # 7-Color Strobe (196)
    rgb_strobe = 0xC5          # R-G-B Strobe (197)
    ycp_strobe = 0xC6          # Y-C-P Strobe (198)
    seven_color_gradual = 0xC7 # 7-Color Gradual (199)
    ry_gradual = 0xC8          # R-Y Gradual (200)
    rp_gradual = 0xC9          # R-P Gradual (201)
    gc_gradual = 0xCA          # G-C Gradual (202)
    gy_gradual = 0xCB          # G-Y Gradual (203)
    bp_gradual = 0xCC          # B-P Gradual (204)

    # --- Curtain ---
    seven_color_close = 0x39   # 7-Color Close (57)
    seven_color_open = 0x3A    # 7-Color Open (58)
    rgb_close = 0x3B           # R-G-B Close (59)
    rgb_open = 0x3C            # R-G-B Open (60)
    ycp_close = 0x3D           # Y-C-P Close (61)
    ycp_open = 0x3E            # Y-C-P Open (62)

    # --- Trans ---
    seven_color_trans = 0x03   # 7-Color Trans (3)
    seven_color_trans_back = 0x04  # 7-Color Trans Back (4)
    rgb_trans = 0x05           # R-G-B Trans (5)
    rgb_trans_back = 0x06      # R-G-B Trans Back (6)
    ycp_trans = 0x07           # Y-C-P Trans (7)
    ycp_trans_back = 0x08      # Y-C-P Trans Back (8)

    # --- Water ---
    seven_color_water = 0x27   # 7-Color Water (39)
    seven_color_water_back = 0x28  # 7-Color Water Back (40)
    rgb_water = 0x29           # R-G-B Water (41)
    rgb_water_back = 0x2A      # R-G-B Water Back (42)
    ycp_water = 0x2B           # Y-C-P Water (43)
    ycp_water_back = 0x2C      # Y-C-P Water Back (44)

    # --- Flow ---
    wrw_flow = 0x8F            # W-R-W Flow (143)
    wrw_flow_back = 0x90       # W-R-W Flow Back (144)
    wgw_flow = 0x91            # W-G-W Flow (145)
    wgw_flow_back = 0x92       # W-G-W Flow Back (146)
    wbw_flow = 0x93            # W-B-W Flow (147)
    wbw_flow_back = 0x94       # W-B-W Flow Back (148)
    wyw_flow = 0x95            # W-Y-W Flow (149)
    wyw_flow_back = 0x96       # W-Y-W Flow Back (150)
    wcw_flow = 0x97            # W-C-W Flow (151)
    wcw_flow_back = 0x98       # W-C-W Flow Back (152)
    wpw_flow = 0x99            # W-P-W Flow (153)
    wpw_flow_back = 0x9A       # W-P-W Flow Back (154)

    # --- Tail ---
    seven_color_tail = 0x17    # 7-Color Tail (23)
    seven_color_tail_back = 0x18  # 7-Color Tail Back (24)
    red_tail = 0x19            # Red Tail (25)
    red_tail_back = 0x1A       # Red Tail Back (26)
    green_tail = 0x1B          # Green Tail (27)
    green_tail_back = 0x1C     # Green Tail Back (28)
    blue_tail = 0x1D           # Blue Tail (29)
    blue_tail_back = 0x1E      # Blue Tail Back (30)

    # --- Run ---
    red_running = 0x59         # Red Running (89)
    green_running = 0x5B       # Green Running (91)
    blue_running = 0x5D        # Blue Running (93)
    yellow_running = 0x5F      # Yellow Running (95)
    cyan_running = 0x61        # Cyan Running (97)
    purple_running = 0x63      # Purple Running (99)
    white_running = 0x65       # White Running (101)
    seven_color_running = 0x67 # 7-Color Running (103)
    rgb_running = 0x69         # R-G-B Running (105)
    ycp_running = 0x6B         # Y-C-P Running (107)

    # --- RunBack ---
    red_run_back = 0x5A        # Red Run Back (90)
    green_run_back = 0x5C      # Green Run Back (92)
    blue_run_back = 0x5E       # Blue Run Back (94)
    yellow_run_back = 0x60     # Yellow Run Back (96)
    cyan_run_back = 0x62       # Cyan Run Back (98)
    purple_run_back = 0x64     # Purple Run Back (100)
    white_run_back = 0x66      # White Run Back (102)
    seven_color_run_back = 0x68  # 7-Color Run Back (104)
    rgb_run_back = 0x6A        # R-G-B Run Back (106)
    ycp_run_back = 0x6C        # Y-C-P Run Back (108)

    # --- Scenes (opcode 0x31) ---
    sunrise = 0x01             # Sunrise (1)
    sunset = 0x02              # Sunset (2)
    birthday = 0x03            # Birthday (3)
    candlelight = 0x04         # Candlelight (4)
    fireworks = 0x05           # Fireworks (5)
    party = 0x06               # Party (6)
    datiny = 0x07              # Datiny (7)
    starry_sky = 0x08          # Starry sky (8)
    romantic = 0x09            # Romantic (9)
    disco = 0x0A               # Disco (10)
    rainbow = 0x0B             # Rainbow (11)
    movie = 0x0C               # Movie (12)
    christmas = 0x0D           # Christmas (13)
    flowing = 0x0E             # Flowing (14)
    sleeping = 0x0F            # Sleeping (15)
    ocean = 0x10               # Ocean (16)
    forest = 0x11              # Forest (17)
    reading = 0x12             # Reading (18)
    working = 0x13             # Working (19)
    dazzle = 0x14              # Dazzle (20)
    gentle = 0x15              # Gentle (21)
    wedding = 0x16             # Wedding (22)
    snow = 0x17                # Snow (23)
    fire = 0x18                # Fire (24)
    lightning = 0x19           # Lightning (25)
    valentines_day = 0x1A      # Valentine's Day (26)
    hallowmas = 0x1B           # Hallowmas (27)
    warning = 0x1C             # Warnning (28)


# =========================================================
# Списки и мапы
# =========================================================
EFFECTS_list = [e.name for e in EFFECTS]
EFFECTS_MAP = {e.name: e.value for e in EFFECTS}

EFFECTS_MELK_list = [e.name for e in EFFECTS_MELK]
EFFECTS_MELK_MAP = {e.name: e.value for e in EFFECTS_MELK}


# =========================================================
# Красивые подписи и иконки эффектов (для UI)
# =========================================================
EFFECT_PROFILES = {
    # ---------- STATIC ----------
    "none": {
        "label": "💡 Static",
        "icon": "mdi:lightbulb-on",
        "hint": "Постоянный мягкий свет",
    },

    # ---------- JUMP ----------
    "jump_red_green_blue": {
        "label": "⚡ Jump RGB",
        "icon": "mdi:led-strip-variant",
        "hint": "Резкие RGB-переходы с энергией",
    },
    "jump_red_green_blue_yellow_cyan_magenta_white": {
        "label": "🌈 Jump All",
        "icon": "mdi:led-strip",
        "hint": "Быстрое переключение всей палитры",
    },

    # ---------- FADE ----------
    "crossfade_red_green_blue": {
        "label": "🌤️ Fade RGB",
        "icon": "mdi:gradient-horizontal",
        "hint": "Плавный переход между RGB цветами",
    },
    "crossfade_red_green_blue_yellow_cyan_magenta_white": {
        "label": "🌈 Smooth Cycle",
        "icon": "mdi:infinity",
        "hint": "Мягкое перетекание всей палитры",
    },
    "crossfade_red": {"label": "🔴 Fade Red", "icon": "mdi:circle"},
    "crossfade_green": {"label": "🟢 Fade Green", "icon": "mdi:circle"},
    "crossfade_blue": {"label": "🔵 Fade Blue", "icon": "mdi:circle"},
    "crossfade_yellow": {"label": "🟡 Fade Yellow", "icon": "mdi:circle"},
    "crossfade_cyan": {"label": "💠 Fade Cyan", "icon": "mdi:circle"},
    "crossfade_magenta": {"label": "💜 Fade Magenta", "icon": "mdi:circle"},
    "crossfade_white": {"label": "🤍 Fade White", "icon": "mdi:circle-outline"},
    "crossfade_red_green": {"label": "🔴🟢 Fade R-G", "icon": "mdi:circle-multiple"},
    "crossfade_red_blue": {"label": "🔴🔵 Fade R-B", "icon": "mdi:circle-multiple"},
    "crossfade_green_blue": {"label": "🟢🔵 Fade G-B", "icon": "mdi:circle-multiple"},

    # ---------- BLINK ----------
    "blink_red_green_blue_yellow_cyan_magenta_white": {
        "label": "🎇 Blink All",
        "icon": "mdi:lightning-bolt-circle",
        "hint": "Яркое мигание всеми цветами",
    },
    "blink_red": {"label": "🔴 Blink Red", "icon": "mdi:flash"},
    "blink_green": {"label": "🟢 Blink Green", "icon": "mdi:flash"},
    "blink_blue": {"label": "🔵 Blink Blue", "icon": "mdi:flash"},
    "blink_yellow": {"label": "🟡 Blink Yellow", "icon": "mdi:flash"},
    "blink_cyan": {"label": "💠 Blink Cyan", "icon": "mdi:flash"},
    "blink_magenta": {"label": "💜 Blink Magenta", "icon": "mdi:flash"},
    "blink_white": {"label": "🤍 Blink White", "icon": "mdi:flash-outline"},
}

# =========================================================
# MELK (Magic Lantern) эффекты — красивые подписи
# =========================================================
EFFECT_PROFILES_MELK = {
    # ---------- BASIC (omni-color) ----------
    "auto_play": {
        "label": "🌈 Auto Play",
        "icon": "mdi:auto-fix",
        "hint": "Автоматическая смена всех цветов",
    },
    "magic_forward": {
        "label": "✨ Magic Forward",
        "icon": "mdi:magic-staff",
        "hint": "Волшебный переход вперёд",
    },
    "magic_back": {
        "label": "✨ Magic Back",
        "icon": "mdi:magic-staff",
        "hint": "Волшебный переход назад",
    },
    "seven_color_energy": {
        "label": "⚡ 7-Color Energy",
        "icon": "mdi:flash-circle",
        "hint": "Энергичный 7-цветный прыжок",
    },
    "seven_color_jump": {
        "label": "🌈 7-Color Jump",
        "icon": "mdi:led-strip-variant",
        "hint": "Прыжок через 7 цветов",
    },
    "rgb_jump": {
        "label": "🔴🟢🔵 RGB Jump",
        "icon": "mdi:led-strip-variant",
        "hint": "Резкий прыжок RGB",
    },
    "ycp_jump": {
        "label": "🟡💠💜 Y-C-P Jump",
        "icon": "mdi:led-strip-variant",
        "hint": "Прыжок желтый-голубой-пурпурный",
    },
    "seven_color_strobe": {
        "label": "🎇 7-Color Strobe",
        "icon": "mdi:strobe-light",
        "hint": "Стробоскоп 7 цветов",
    },
    "rgb_strobe": {
        "label": "🔴🟢🔵 RGB Strobe",
        "icon": "mdi:strobe-light",
        "hint": "Стробоскоп RGB",
    },
    "ycp_strobe": {
        "label": "🟡💠💜 Y-C-P Strobe",
        "icon": "mdi:strobe-light",
        "hint": "Стробоскоп Y-C-P",
    },
    "seven_color_gradual": {
        "label": "🌈 7-Color Gradual",
        "icon": "mdi:gradient-vertical",
        "hint": "Плавное перетекание 7 цветов",
    },
    "ry_gradual": {
        "label": "🔴🟡 R-Y Gradual",
        "icon": "mdi:gradient-vertical",
        "hint": "Плавный переход красный-желтый",
    },
    "rp_gradual": {
        "label": "🔴💜 R-P Gradual",
        "icon": "mdi:gradient-vertical",
        "hint": "Плавный переход красный-пурпурный",
    },
    "gc_gradual": {
        "label": "🟢💠 G-C Gradual",
        "icon": "mdi:gradient-vertical",
        "hint": "Плавный переход зеленый-голубой",
    },
    "gy_gradual": {
        "label": "🟢🟡 G-Y Gradual",
        "icon": "mdi:gradient-vertical",
        "hint": "Плавный переход зеленый-желтый",
    },
    "bp_gradual": {
        "label": "🔵💜 B-P Gradual",
        "icon": "mdi:gradient-vertical",
        "hint": "Плавный переход синий-пурпурный",
    },

    # ---------- CURTAIN ----------
    "seven_color_close": {
        "label": "🌈 Curtain Close",
        "icon": "mdi:curtains-closed",
        "hint": "Заслонка 7 цветов — закрыть",
    },
    "seven_color_open": {
        "label": "🌈 Curtain Open",
        "icon": "mdi:curtains",
        "hint": "Заслонка 7 цветов — открыть",
    },
    "rgb_close": {
        "label": "🔴🟢🔵 RGB Curtain Close",
        "icon": "mdi:curtains-closed",
        "hint": "RGB заслонка — закрыть",
    },
    "rgb_open": {
        "label": "🔴🟢🔵 RGB Curtain Open",
        "icon": "mdi:curtains",
        "hint": "RGB заслонка — открыть",
    },
    "ycp_close": {
        "label": "🟡💠💜 YCP Curtain Close",
        "icon": "mdi:curtains-closed",
        "hint": "YCP заслонка — закрыть",
    },
    "ycp_open": {
        "label": "🟡💠💜 YCP Curtain Open",
        "icon": "mdi:curtains",
        "hint": "YCP заслонка — открыть",
    },

    # ---------- TRANS ----------
    "seven_color_trans": {
        "label": "🌈 7-Color Trans",
        "icon": "mdi:transition",
        "hint": "Переход 7 цветов",
    },
    "seven_color_trans_back": {
        "label": "🌈 7-Color Trans Back",
        "icon": "mdi:transition",
        "hint": "Обратный переход 7 цветов",
    },
    "rgb_trans": {
        "label": "🔴🟢🔵 RGB Trans",
        "icon": "mdi:transition",
        "hint": "RGB переход",
    },
    "rgb_trans_back": {
        "label": "🔴🟢🔵 RGB Trans Back",
        "icon": "mdi:transition",
        "hint": "Обратный RGB переход",
    },
    "ycp_trans": {
        "label": "🟡💠💜 YCP Trans",
        "icon": "mdi:transition",
        "hint": "YCP переход",
    },
    "ycp_trans_back": {
        "label": "🟡💠💜 YCP Trans Back",
        "icon": "mdi:transition",
        "hint": "Обратный YCP переход",
    },

    # ---------- WATER ----------
    "seven_color_water": {
        "label": "🌊 7-Color Water",
        "icon": "mdi:water",
        "hint": "Водопад 7 цветов",
    },
    "seven_color_water_back": {
        "label": "🌊 7-Color Water Back",
        "icon": "mdi:water",
        "hint": "Обратный водопад 7 цветов",
    },
    "rgb_water": {
        "label": "🔴🟢🔵 RGB Water",
        "icon": "mdi:water",
        "hint": "RGB водопад",
    },
    "rgb_water_back": {
        "label": "🔴🟢🔵 RGB Water Back",
        "icon": "mdi:water",
        "hint": "Обратный RGB водопад",
    },
    "ycp_water": {
        "label": "🟡💠💜 YCP Water",
        "icon": "mdi:water",
        "hint": "YCP водопад",
    },
    "ycp_water_back": {
        "label": "🟡💠💜 YCP Water Back",
        "icon": "mdi:water",
        "hint": "Обратный YCP водопад",
    },

    # ---------- FLOW ----------
    "wrw_flow": {
        "label": "🔴⚪🔴 W-R-W Flow",
        "icon": "mdi:waves",
        "hint": "Белый-красный-белый поток",
    },
    "wrw_flow_back": {
        "label": "🔴⚪🔴 W-R-W Flow Back",
        "icon": "mdi:waves",
        "hint": "Обратный W-R-W поток",
    },
    "wgw_flow": {
        "label": "🟢⚪🟢 W-G-W Flow",
        "icon": "mdi:waves",
        "hint": "Белый-зеленый-белый поток",
    },
    "wgw_flow_back": {
        "label": "🟢⚪🟢 W-G-W Flow Back",
        "icon": "mdi:waves",
        "hint": "Обратный W-G-W поток",
    },
    "wbw_flow": {
        "label": "🔵⚪🔵 W-B-W Flow",
        "icon": "mdi:waves",
        "hint": "Белый-синий-белый поток",
    },
    "wbw_flow_back": {
        "label": "🔵⚪🔵 W-B-W Flow Back",
        "icon": "mdi:waves",
        "hint": "Обратный W-B-W поток",
    },
    "wyw_flow": {
        "label": "🟡⚪🟡 W-Y-W Flow",
        "icon": "mdi:waves",
        "hint": "Белый-желтый-белый поток",
    },
    "wyw_flow_back": {
        "label": "🟡⚪🟡 W-Y-W Flow Back",
        "icon": "mdi:waves",
        "hint": "Обратный W-Y-W поток",
    },
    "wcw_flow": {
        "label": "💠⚪💠 W-C-W Flow",
        "icon": "mdi:waves",
        "hint": "Белый-голубой-белый поток",
    },
    "wcw_flow_back": {
        "label": "💠⚪💠 W-C-W Flow Back",
        "icon": "mdi:waves",
        "hint": "Обратный W-C-W поток",
    },
    "wpw_flow": {
        "label": "💜⚪💜 W-P-W Flow",
        "icon": "mdi:waves",
        "hint": "Белый-пурпурный-белый поток",
    },
    "wpw_flow_back": {
        "label": "💜⚪💜 W-P-W Flow Back",
        "icon": "mdi:waves",
        "hint": "Обратный W-P-W поток",
    },

    # ---------- TAIL ----------
    "seven_color_tail": {
        "label": "🌈 7-Color Tail",
        "icon": "mdi:tail",
        "hint": "Хвост 7 цветов",
    },
    "seven_color_tail_back": {
        "label": "🌈 7-Color Tail Back",
        "icon": "mdi:tail",
        "hint": "Обратный хвост 7 цветов",
    },
    "red_tail": {
        "label": "🔴 Red Tail",
        "icon": "mdi:tail",
        "hint": "Красный хвост",
    },
    "red_tail_back": {
        "label": "🔴 Red Tail Back",
        "icon": "mdi:tail",
        "hint": "Обратный красный хвост",
    },
    "green_tail": {
        "label": "🟢 Green Tail",
        "icon": "mdi:tail",
        "hint": "Зеленый хвост",
    },
    "green_tail_back": {
        "label": "🟢 Green Tail Back",
        "icon": "mdi:tail",
        "hint": "Обратный зеленый хвост",
    },
    "blue_tail": {
        "label": "🔵 Blue Tail",
        "icon": "mdi:tail",
        "hint": "Синий хвост",
    },
    "blue_tail_back": {
        "label": "🔵 Blue Tail Back",
        "icon": "mdi:tail",
        "hint": "Обратный синий хвост",
    },

    # ---------- RUN ----------
    "red_running": {
        "label": "🔴 Red Running",
        "icon": "mdi:run-fast",
        "hint": "Бегущий красный",
    },
    "green_running": {
        "label": "🟢 Green Running",
        "icon": "mdi:run-fast",
        "hint": "Бегущий зеленый",
    },
    "blue_running": {
        "label": "🔵 Blue Running",
        "icon": "mdi:run-fast",
        "hint": "Бегущий синий",
    },
    "yellow_running": {
        "label": "🟡 Yellow Running",
        "icon": "mdi:run-fast",
        "hint": "Бегущий желтый",
    },
    "cyan_running": {
        "label": "💠 Cyan Running",
        "icon": "mdi:run-fast",
        "hint": "Бегущий голубой",
    },
    "purple_running": {
        "label": "💜 Purple Running",
        "icon": "mdi:run-fast",
        "hint": "Бегущий пурпурный",
    },
    "white_running": {
        "label": "⚪ White Running",
        "icon": "mdi:run-fast",
        "hint": "Бегущий белый",
    },
    "seven_color_running": {
        "label": "🌈 7-Color Running",
        "icon": "mdi:run-fast",
        "hint": "Бегущие 7 цветов",
    },
    "rgb_running": {
        "label": "🔴🟢🔵 RGB Running",
        "icon": "mdi:run-fast",
        "hint": "Бегущий RGB",
    },
    "ycp_running": {
        "label": "🟡💠💜 YCP Running",
        "icon": "mdi:run-fast",
        "hint": "Бегущий YCP",
    },

    # ---------- RUNBACK ----------
    "red_run_back": {
        "label": "🔴 Red Run Back",
        "icon": "mdi:run-fast",
        "hint": "Обратный бегущий красный",
    },
    "green_run_back": {
        "label": "🟢 Green Run Back",
        "icon": "mdi:run-fast",
        "hint": "Обратный бегущий зеленый",
    },
    "blue_run_back": {
        "label": "🔵 Blue Run Back",
        "icon": "mdi:run-fast",
        "hint": "Обратный бегущий синий",
    },
    "yellow_run_back": {
        "label": "🟡 Yellow Run Back",
        "icon": "mdi:run-fast",
        "hint": "Обратный бегущий желтый",
    },
    "cyan_run_back": {
        "label": "💠 Cyan Run Back",
        "icon": "mdi:run-fast",
        "hint": "Обратный бегущий голубой",
    },
    "purple_run_back": {
        "label": "💜 Purple Run Back",
        "icon": "mdi:run-fast",
        "hint": "Обратный бегущий пурпурный",
    },
    "white_run_back": {
        "label": "⚪ White Run Back",
        "icon": "mdi:run-fast",
        "hint": "Обратный бегущий белый",
    },
    "seven_color_run_back": {
        "label": "🌈 7-Color Run Back",
        "icon": "mdi:run-fast",
        "hint": "Обратные бегущие 7 цветов",
    },
    "rgb_run_back": {
        "label": "🔴🟢🔵 RGB Run Back",
        "icon": "mdi:run-fast",
        "hint": "Обратный бегущий RGB",
    },
    "ycp_run_back": {
        "label": "🟡💠💜 YCP Run Back",
        "icon": "mdi:run-fast",
        "hint": "Обратный бегущий YCP",
    },

    # ---------- SCENES (opcode 0x31) ----------
    "sunrise": {
        "label": "🌅 Sunrise",
        "icon": "mdi:weather-sunrise",
        "hint": "Восход солнца",
    },
    "sunset": {
        "label": "🌇 Sunset",
        "icon": "mdi:weather-sunset",
        "hint": "Закат солнца",
    },
    "birthday": {
        "label": "🎂 Birthday",
        "icon": "mdi:cake",
        "hint": "День рождения",
    },
    "candlelight": {
        "label": "🕯️ Candlelight",
        "icon": "mdi:candle",
        "hint": "Свечной свет",
    },
    "fireworks": {
        "label": "🎆 Fireworks",
        "icon": "mdi:firework",
        "hint": "Фейерверк",
    },
    "party": {
        "label": "🎉 Party",
        "icon": "mdi:party-popper",
        "hint": "Вечеринка",
    },
    "datiny": {
        "label": "💑 Datiny",
        "icon": "mdi:heart",
        "hint": "Романтическое свидание",
    },
    "starry_sky": {
        "label": "✨ Starry Sky",
        "icon": "mdi:star-four-points",
        "hint": "Звездное небо",
    },
    "romantic": {
        "label": "💕 Romantic",
        "icon": "mdi:heart-outline",
        "hint": "Романтика",
    },
    "disco": {
        "label": "🕺 Disco",
        "icon": "mdi:disco-ball",
        "hint": "Дискотека",
    },
    "rainbow": {
        "label": "🌈 Rainbow",
        "icon": "mdi:rainbow",
        "hint": "Радуга",
    },
    "movie": {
        "label": "🎬 Movie",
        "icon": "mdi:movie",
        "hint": "Кинотеатр",
    },
    "christmas": {
        "label": "🎄 Christmas",
        "icon": "mdi:christmas-tree",
        "hint": "Рождество",
    },
    "flowing": {
        "label": "🌊 Flowing",
        "icon": "mdi:waves",
        "hint": "Течение",
    },
    "sleeping": {
        "label": "😴 Sleeping",
        "icon": "mdi:sleep",
        "hint": "Спокойный сон",
    },
    "ocean": {
        "label": "🌊 Ocean",
        "icon": "mdi:water",
        "hint": "Океан",
    },
    "forest": {
        "label": "🌲 Forest",
        "icon": "mdi:tree",
        "hint": "Лес",
    },
    "reading": {
        "label": "📖 Reading",
        "icon": "mdi:book-open",
        "hint": "Чтение",
    },
    "working": {
        "label": "💼 Working",
        "icon": "mdi:briefcase",
        "hint": "Работа",
    },
    "dazzle": {
        "label": "✨ Dazzle",
        "icon": "mdi:star-four-points",
        "hint": "Ослепление",
    },
    "gentle": {
        "label": "🤍 Gentle",
        "icon": "mdi:leaf",
        "hint": "Нежный",
    },
    "wedding": {
        "label": "💒 Wedding",
        "icon": "mdi:ring",
        "hint": "Свадьба",
    },
    "snow": {
        "label": "❄️ Snow",
        "icon": "mdi:snowflake",
        "hint": "Снег",
    },
    "fire": {
        "label": "🔥 Fire",
        "icon": "mdi:fire",
        "hint": "Огонь",
    },
    "lightning": {
        "label": "⚡ Lightning",
        "icon": "mdi:weather-lightning",
        "hint": "Молния",
    },
    "valentines_day": {
        "label": "💘 Valentine's Day",
        "icon": "mdi:heart",
        "hint": "День Святого Валентина",
    },
    "hallowmas": {
        "label": "🎃 Hallowmas",
        "icon": "mdi:pumpkin",
        "hint": "Хэллоуин",
    },
    "warning": {
        "label": "⚠️ Warning",
        "icon": "mdi:alert",
        "hint": "Предупреждение",
    },
}


# =========================================================
# Упрощённые структуры (используются в light.py)
# =========================================================
EFFECT_LABELS = {key: data["label"] for key, data in EFFECT_PROFILES.items()}
EFFECT_LABELS.update({key: data["label"] for key, data in EFFECT_PROFILES_MELK.items()})


# =========================================================
# Дни недели (для расписаний)
# =========================================================
class WEEK_DAYS(Enum):
    monday = 0x01
    tuesday = 0x02
    wednesday = 0x04
    thursday = 0x08
    friday = 0x10
    saturday = 0x20
    sunday = 0x40
    all = 0x7F
    week_days = 0x1F
    weekend_days = 0x60
    none = 0x00


# =========================================================
# Экспорт для других модулей
# =========================================================
__all__ = [
    "DOMAIN",
    "CONF_RESET",
    "CONF_DELAY",
    "CONF_BRIGHTNESS_MODE",
    "BRIGHTNESS_MODES",
    "DEFAULT_BRIGHTNESS_MODE",
    "EFFECTS",
    "EFFECTS_MELK",
    "EFFECTS_MAP",
    "EFFECTS_MELK_MAP",
    "EFFECT_LABELS",
    "EFFECT_PROFILES",
    "EFFECT_PROFILES_MELK",
    "WEEK_DAYS",
]


# =========================================================
# Отладка (ручной запуск)
# =========================================================
if __name__ == "__main__":
    print("🌈 Available effects:", len(EFFECT_PROFILES))
    for key, data in EFFECT_PROFILES.items():
        print(f"{data['label']:25} | {data['icon']}")
