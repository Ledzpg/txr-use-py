"""Read/write the per-car setup stored in the save (paint, plate, suspension,
gearing, tires, brakes).

The functions here work on one car "struct" (the dict found at
MyCars_0 -> Map[i] -> value -> Struct -> Struct) and know nothing about the GUI
or about how the JSON is loaded/saved, so they can be tested on their own.

Only values that already exist in the car are edited. Nothing is added or
removed, so the structure the game expects is never changed.
"""

PLATE_PREFIX = "ECarLicensePlateArea::"
TIRE_PREFIX = "ECarTireType::"

# Values found in the game executable
TIRE_TYPES = ("Soft", "Medium", "Hard")
PLATE_AREAS = (
    "Aichi_Ichinomniya", "Aichi_Kasugai", "Aichi_Mikawa", "Aichi_Nagoya", "Aichi_Okazaki",
    "Aichi_Owarikomaki", "Aichi_Toyoda", "Aichi_Toyohashi", "Akita_Akita", "Aomori_Aomori",
    "Aomori_Hachinohe", "Aomori_Hirosaki", "Chiba_Chiba", "Chiba_Funabashi",
    "Chiba_Ichihara", "Chiba_Ichikawa", "Chiba_Kashiwa", "Chiba_Matsudo", "Chiba_Narashino",
    "Chiba_Narita", "Chiba_Noda", "Chiba_Sodegaura", "Ehime_Ehime", "Fukui_Fukui",
    "Fukuoka_Chikuho", "Fukuoka_Fukuoka", "Fukuoka_Kitakyushu", "Fukuoka_Kurume",
    "Fukushima_Aizu", "Fukushima_Fukushima", "Fukushima_Iwaki", "Fukushima_Kooriyama",
    "Fukushima_Shirakawa", "Gifu_Gifu", "Gifu_Hida", "Gunma_Gunma", "Gunma_Maebashi",
    "Gunma_Takasaki", "Hiroshima_Fukuyama", "Hiroshima_Hiroshima", "Hokkaido_Asahikawa",
    "Hokkaido_Hakodate", "Hokkaido_Kitami", "Hokkaido_Kushiro", "Hokkaido_Muroran",
    "Hokkaido_Obihiro", "Hokkaido_Sapporo", "Hokkaido_Siretoko", "Hokkaido_Siretoko2",
    "Hokkaido_Tomakomai", "Hyogo_Himegi", "Hyogo_Kobe", "Ibaraki_Mito", "Ibaraki_Tsuchiura",
    "Ibaraki_Tsukuba", "Ishikawa_Ishikawa", "Ishikawa_Kanazawa", "Iwate_Hiraizumi",
    "Iwate_Iwate", "Iwate_Morioka", "Kagawa_Kagawa", "Kagawa_Takamatsu", "Kagoshima_Amami",
    "Kagoshima_Kagoshima", "Kanagawa_Kawasaki", "Kanagawa_Sagami", "Kanagawa_Shounan",
    "Kanagawa_Yokohama", "Kochi_Kochi", "Kumamoto_Kumamoto", "Kyoto_Kyoto", "Logo",
    "Mie_Isesima", "Mie_Mie", "Mie_Suzuka", "Mie_Yokkaichi", "Miyagi_Miyagi",
    "Miyagi_Sendai", "Miyazaki_Miyazaki", "Nagano_Matsumoto", "Nagano_Nagano",
    "Nagano_Suwa", "Nagasaki_Nagasaki", "Nagasaki_Sasebo", "Nara_Aska", "Nara_Nara",
    "Niigata_Jyouetsu", "Niigata_Nagano", "Niigata_Nagaoka", "None", "Oita_Oita",
    "Okayama_Kurashiki", "Okayama_Okayama", "Okinawa_Okinawa", "Osaka_Izumi",
    "Osaka_Naniwa", "Osaka_Osaka", "Osaka_Sakai", "PlateArea_136", "PlateArea_137",
    "PlateArea_138", "PlateArea_139", "PlateArea_140", "Saga_Saga", "Saitama_Kasukabe",
    "Saitama_Kawagoe", "Saitama_Kawaguchi", "Saitama_Koshigaya", "Saitama_Kumagaya",
    "Saitama_Omiya", "Saitama_Tokorozawa", "Shiga_Shiga", "Shimane_Izumo",
    "Shimane_Shimane", "Shizuoka_Fujisann", "Shizuoka_Hamamatsu", "Shizuoka_Izu",
    "Shizuoka_Numazu", "Shizuoka_Shizuoka", "Tochigi_Nasu", "Tochigi_Tochigi",
    "Tochigi_Utsunomiya", "Tokushima_Tokushima", "Tokyo_Adachi", "Tokyo_Hachiouji",
    "Tokyo_Itabashi", "Tokyo_Katsusika", "Tokyo_Koutou", "Tokyo_Nerima", "Tokyo_Setagaya",
    "Tokyo_Shinagawa", "Tokyo_Suginami", "Tokyo_Tama", "Tottori_Tottori", "Toyama_Toyama",
    "Wakayama_Wakayama", "Yamagata_Shonai", "Yamagata_Yamagata", "Yamaguchi_Shimonoseki",
    "Yamaguchi_Yamaguchi", "Yamanashi_Fujisan", "Yamanashi_Yamanashi",
)

# (section, ECarSetting key, label). The keys are the game's own names
# (including its "Dumper" and "Balane" spellings).
SETTING_FIELDS = [
    ("Alignment", "CamberFront", "Camber front"),
    ("Alignment", "CamberRear", "Camber rear"),
    ("Alignment", "ToeFront", "Toe front"),
    ("Alignment", "ToeRear", "Toe rear"),
    ("Suspension", "SpringFront", "Spring front"),
    ("Suspension", "SpringRear", "Spring rear"),
    ("Suspension", "DumperFront", "Damper front"),
    ("Suspension", "DumperRear", "Damper rear"),
    ("Suspension", "DumperBalanceFront", "Damper balance front"),
    ("Suspension", "DumperBalanceRear", "Damper balance rear"),
    ("Suspension", "StabilizerFront", "Stabilizer front"),
    ("Suspension", "StabilizerRear", "Stabilizer rear"),
    ("Suspension", "RideHeightFront", "Ride height front"),
    ("Suspension", "RideHeightRear", "Ride height rear"),
    ("Suspension", "Downforce", "Downforce"),
    ("Wheel offset", "OffsetFront", "Offset front"),
    ("Wheel offset", "OffsetRear", "Offset rear"),
    ("Brakes and aids", "BrakeBalaneFront", "Brake balance front"),
    ("Brakes and aids", "BrakeBalaneRear", "Brake balance rear"),
    ("Brakes and aids", "TractionControl", "Traction control"),
    ("Brakes and aids", "TCS", "TCS (0/1)"),
    ("Brakes and aids", "ABS", "ABS (0/1)"),
    ("Differential (LSD)", "LSDFrontInitialTorque", "LSD front initial torque"),
    ("Differential (LSD)", "LSDFrontRatio", "LSD front ratio"),
    ("Differential (LSD)", "LSDTypeFront", "LSD front type"),
    ("Differential (LSD)", "LSDCenterInitialTorque", "LSD center initial torque"),
    ("Differential (LSD)", "LSDCenterRatio", "LSD center ratio"),
    ("Differential (LSD)", "LSDRearInitialTorque", "LSD rear initial torque"),
    ("Differential (LSD)", "LSDRearRatio", "LSD rear ratio"),
    ("Differential (LSD)", "LSDTypeRear", "LSD rear type"),
    ("Differential (LSD)", "TorqueBalane", "Torque balance (front/rear)"),
]

TIRE_FIELDS = [
    ("Width_0", "Width"),
    ("AspectRatio_0", "Aspect ratio"),
    ("Inchi_0", "Rim (inch)"),
    ("Pulling_0", "Pulling"),
]

BRAKE_FIELDS = [
    ("RotorScale_0", "Rotor scale"),
    ("CaliperAngle_0", "Caliper angle"),
]

PLATE_NUMBERS = [
    ("PlateCategory_0", "Plate category"),
    ("PlaceNameIndex_0", "Place name index"),
    ("ClassNumber100_0", "Class number, hundreds"),
    ("ClassNumber010_0", "Class number, tens"),
    ("ClassNumber001_0", "Class number, units"),
    ("CharactorIndex_0", "Hiragana/letter index"),
    ("IndividualNumber1000_0", "Number, thousands"),
    ("IndividualNumber0100_0", "Number, hundreds"),
    ("IndividualNumber0010_0", "Number, tens"),
    ("IndividualNumber0001_0", "Number, units"),
    ("IndividualNumberHyphen_0", "Hyphen (0/1)"),
]


# ---------- colour helpers (the save stores linear RGB, the UI uses sRGB) ----------
def srgb_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def linear_to_srgb(c: float) -> float:
    c = max(0.0, min(1.0, c))
    return c * 12.92 if c <= 0.0031308 else 1.055 * (c ** (1 / 2.4)) - 0.055


def linear_to_hex(color: dict) -> str:
    r, g, b = (round(linear_to_srgb(color[k]) * 255) for k in ("r", "g", "b"))
    return f"#{r:02x}{g:02x}{b:02x}"


def hex_to_linear(text: str, alpha: float = 1.0) -> dict:
    text = text.strip().lstrip("#")
    if len(text) != 6:
        raise ValueError("Color must look like #RRGGBB")
    r, g, b = (int(text[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return {"r": srgb_to_linear(r), "g": srgb_to_linear(g),
            "b": srgb_to_linear(b), "a": alpha}


# ---------- small accessors ----------
def _enum_value(prop: dict, prefix: str) -> str:
    return prop["Enum"].replace(prefix, "", 1)


def _settings_map(car: dict) -> list[dict]:
    return car["SettingInfo_0"]["Struct"]["Struct"]["Settings_0"]["Map"]


def _transmission(car: dict) -> dict:
    return car["SettingInfo_0"]["Struct"]["Struct"]["transmission_0"]["Struct"]["Struct"]


def _paint_slot(slot: dict) -> dict:
    inner = slot["Struct"]["Struct"]
    return {
        "enabled": bool(inner["IsEnable_0"]["Bool"]),
        "color": linear_to_hex(inner["Color_0"]["Struct"]["LinearColor"]),
        "metal": float(inner["Color_Metal_0"]["Float"]),
        "matte": float(inner["Color_Mat_0"]["Float"]),
    }


def _set_float(prop: dict, value: float) -> None:
    # Leave the stored value alone when the number did not really change
    if abs(prop["Float"] - value) > 1e-6:
        prop["Float"] = value


def _write_paint_slot(slot: dict, data: dict) -> None:
    inner = slot["Struct"]["Struct"]
    inner["IsEnable_0"]["Bool"] = bool(data["enabled"])
    old = inner["Color_0"]["Struct"]["LinearColor"]
    # The UI shows 8-bit sRGB; only rewrite the colour if it was really changed
    if data["color"].lower() != linear_to_hex(old):
        inner["Color_0"]["Struct"]["LinearColor"] = hex_to_linear(data["color"], old.get("a", 1.0))
    _set_float(inner["Color_Metal_0"], float(data["metal"]))
    _set_float(inner["Color_Mat_0"], float(data["matte"]))


# ---------- read ----------
def read_setup(car: dict) -> dict:
    """Return the editable setup of one car as plain Python values."""
    settings = {}
    for entry in _settings_map(car):
        key = entry["key"]["Enum"].split("::")[-1]
        if key != "Num":
            settings[key] = entry["value"]["Int"]

    trans = _transmission(car)
    gears = {
        "count": trans["NumberOfGears_0"]["Int"],
        "final": trans["FinalGearRatio_0"]["Float"],
        "reverse": trans["ReverseGearRatio_0"]["Float"],
        "ratios": list(trans["GearRatios_0"]["Array"]["Base"]["Float"]),
    }

    paint = car["Paint_0"]["Struct"]["Struct"]
    plate = car["LicensePlate_0"]["Struct"]["Struct"]

    return {
        "settings": settings,
        "gears": gears,
        "plate": {
            "area": _enum_value(plate["Area_0"], PLATE_PREFIX),
            **{key: plate[key]["Int"] for key, _ in PLATE_NUMBERS},
        },
        "paint": {
            "genuine": bool(paint["IsGenuine_0"]["Bool"]),
            "main_index": paint["MainBodyColor_0"]["Int"],
            "sub_index": paint["SubBodyColor_0"]["Int"],
            "main": _paint_slot(paint["MainColor_0"]),
            "sub": _paint_slot(paint["SubColor_0"]),
        },
        "tires": {
            "front_type": _enum_value(car["FrontTireType_0"], TIRE_PREFIX),
            "rear_type": _enum_value(car["RearTireType_0"], TIRE_PREFIX),
            "front": {key: car["FrontTire_0"]["Struct"]["Struct"][key]["Int"] for key, _ in TIRE_FIELDS},
            "rear": {key: car["RearTire_0"]["Struct"]["Struct"][key]["Int"] for key, _ in TIRE_FIELDS},
        },
        "brakes": {
            "front": {key: car["FrontBrake_0"]["Struct"]["Struct"][key]["Int"] for key, _ in BRAKE_FIELDS},
            "rear": {key: car["RearBrake_0"]["Struct"]["Struct"][key]["Int"] for key, _ in BRAKE_FIELDS},
        },
    }


# ---------- validate + write ----------
def _int(value, label: str) -> int:
    try:
        return int(str(value).strip())
    except ValueError:
        raise ValueError(f"{label}: '{value}' is not a whole number") from None


def _float(value, label: str) -> float:
    try:
        return float(str(value).strip().replace(",", "."))
    except ValueError:
        raise ValueError(f"{label}: '{value}' is not a number") from None


def normalize_setup(setup: dict) -> dict:
    """Convert the text typed in the GUI to proper numbers.

    Raises ValueError with a readable message on the first bad value, before
    anything is written.
    """
    out = {"settings": {}, "gears": {}, "plate": {}, "paint": {}, "tires": {}, "brakes": {}}

    for key, value in setup["settings"].items():
        out["settings"][key] = _int(value, key)

    gears = setup["gears"]
    ratios = [_float(r, f"Gear {i + 1}") for i, r in enumerate(gears["ratios"])]
    final = _float(gears["final"], "Final gear")
    reverse = _float(gears["reverse"], "Reverse gear")
    if any(r <= 0 for r in ratios + [final, reverse]):
        raise ValueError("Gear ratios must be greater than 0")
    out["gears"] = {"ratios": ratios, "final": final, "reverse": reverse}

    plate = setup["plate"]
    if plate["area"] not in PLATE_AREAS:
        raise ValueError(f"Plate area '{plate['area']}' is not a game area")
    out["plate"]["area"] = plate["area"]
    for key, label in PLATE_NUMBERS:
        number = _int(plate[key], label)
        if number < 0:
            raise ValueError(f"{label} cannot be negative")
        out["plate"][key] = number

    paint = setup["paint"]
    out["paint"] = {
        "genuine": bool(paint["genuine"]),
        "main_index": _int(paint["main_index"], "Body color"),
        "sub_index": _int(paint["sub_index"], "Sub color"),
    }
    for slot in ("main", "sub"):
        data = paint[slot]
        hex_to_linear(data["color"])  # validates the text
        metal = _float(data["metal"], f"{slot} metallic")
        matte = _float(data["matte"], f"{slot} matte")
        if not (0 <= metal <= 1 and 0 <= matte <= 1):
            raise ValueError("Metallic and matte must be between 0 and 1")
        out["paint"][slot] = {"enabled": bool(data["enabled"]), "color": data["color"],
                              "metal": metal, "matte": matte}

    tires = setup["tires"]
    for side in ("front", "rear"):
        if tires[f"{side}_type"] not in TIRE_TYPES:
            raise ValueError(f"Unknown tire type '{tires[f'{side}_type']}'")
    out["tires"] = {"front_type": tires["front_type"], "rear_type": tires["rear_type"]}
    for side in ("front", "rear"):
        out["tires"][side] = {}
        for key, label in TIRE_FIELDS:
            number = _int(tires[side][key], f"{side.title()} tire {label.lower()}")
            if number < 0:
                raise ValueError(f"{side.title()} tire {label.lower()} cannot be negative")
            out["tires"][side][key] = number

    for side in ("front", "rear"):
        out["brakes"][side] = {key: _int(setup["brakes"][side][key],
                                         f"{side.title()} brake {label.lower()}")
                               for key, label in BRAKE_FIELDS}
    return out


def write_setup(car: dict, setup: dict) -> None:
    """Write a normalized setup (see normalize_setup) into the car struct."""
    for entry in _settings_map(car):
        key = entry["key"]["Enum"].split("::")[-1]
        if key in setup["settings"]:
            entry["value"]["Int"] = setup["settings"][key]

    trans = _transmission(car)
    ratios = setup["gears"]["ratios"]
    # The number of gears is not edited; only existing gears change
    if len(ratios) != trans["NumberOfGears_0"]["Int"]:
        raise ValueError("The number of gears cannot be changed")
    stored = trans["GearRatios_0"]["Array"]["Base"]["Float"]
    for i, ratio in enumerate(ratios):
        if abs(stored[i] - ratio) > 1e-6:
            stored[i] = ratio
    _set_float(trans["FinalGearRatio_0"], setup["gears"]["final"])
    _set_float(trans["ReverseGearRatio_0"], setup["gears"]["reverse"])

    plate = car["LicensePlate_0"]["Struct"]["Struct"]
    plate["Area_0"]["Enum"] = PLATE_PREFIX + setup["plate"]["area"]
    for key, _ in PLATE_NUMBERS:
        plate[key]["Int"] = setup["plate"][key]

    paint = car["Paint_0"]["Struct"]["Struct"]
    paint["IsGenuine_0"]["Bool"] = setup["paint"]["genuine"]
    paint["MainBodyColor_0"]["Int"] = setup["paint"]["main_index"]
    paint["SubBodyColor_0"]["Int"] = setup["paint"]["sub_index"]
    _write_paint_slot(paint["MainColor_0"], setup["paint"]["main"])
    _write_paint_slot(paint["SubColor_0"], setup["paint"]["sub"])

    car["FrontTireType_0"]["Enum"] = TIRE_PREFIX + setup["tires"]["front_type"]
    car["RearTireType_0"]["Enum"] = TIRE_PREFIX + setup["tires"]["rear_type"]
    for side, prop in (("front", "FrontTire_0"), ("rear", "RearTire_0")):
        for key, value in setup["tires"][side].items():
            car[prop]["Struct"]["Struct"][key]["Int"] = value

    for side, prop in (("front", "FrontBrake_0"), ("rear", "RearBrake_0")):
        for key, value in setup["brakes"][side].items():
            car[prop]["Struct"]["Struct"][key]["Int"] = value
