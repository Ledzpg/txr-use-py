import json
import os
import re

from . import patch_constants

# Every chassis code known to the "Unlock all cars" patch.
CAR_CODES = list(dict.fromkeys(patch_constants.Cars))

# Optional user-editable file: {"AE86TCuRG": "Driver name", ...}
DRIVERS_PATH = os.path.join(os.path.dirname(__file__), "car_drivers.json")

# Generated from the game's rival table (Core/Rival/CDT_RivalInfo): chassis
# code -> IDs of the rival rows that reference it (e.g. "Rival_0102", "Boss_0011").
# The game's data has no readable driver names, only these IDs.
RIVALS_PATH = os.path.join(os.path.dirname(__file__), "car_rivals.json")

# A code is <base chassis>[Cu][De]<owner code>. The text after the base
# chassis is what marks a car as custom/variant; the owner code is shared by
# cars built for the same owner (e.g. VMGCuKH and GCZ32CuKH).
_VARIANT = re.compile(r"(Cu|De)[A-Z]")

KIND_ORIGINAL = "Original"
KIND_CUSTOM = "Custom"
KIND_VARIANT = "Variant"
KIND_CUSTOM_VARIANT = "Custom variant"


def split_code(code: str) -> tuple[str, bool, bool, str]:
    # -> (base chassis, has "Cu", has "De", owner code)
    match = _VARIANT.search(code)
    if not match or match.start() == 0:
        return code, False, False, ""
    base, tail = code[:match.start()], code[match.start():]
    has_cu = tail.startswith("Cu")
    if has_cu:
        tail = tail[2:]
    has_de = bool(re.match(r"De[A-Z]", tail))
    if has_de:
        tail = tail[2:]
    return base, has_cu, has_de, tail


def base_chassis(code: str) -> str:
    return split_code(code)[0]


def car_kind(code: str) -> str:
    _, has_cu, has_de, _ = split_code(code)
    if has_cu and has_de:
        return KIND_CUSTOM_VARIANT
    if has_cu:
        return KIND_CUSTOM
    if has_de:
        return KIND_VARIANT
    return KIND_ORIGINAL


def is_custom(code: str) -> bool:
    return car_kind(code) != KIND_ORIGINAL


def load_drivers() -> dict[str, str]:
    try:
        with open(DRIVERS_PATH, "r", encoding="utf-8") as file:
            data = json.load(file)
        return {str(k): str(v) for k, v in data.items() if str(v).strip()}
    except (OSError, ValueError):
        return {}


def load_rivals() -> dict[str, list[str]]:
    try:
        with open(RIVALS_PATH, "r", encoding="utf-8") as file:
            data = json.load(file)
        return {str(k): [str(r) for r in v] for k, v in data.items() if v}
    except (OSError, ValueError):
        return {}


def _rival_text(ids: list[str], shown: int = 4) -> str:
    text = ", ".join(ids[:shown])
    return text + f" (+{len(ids) - shown})" if len(ids) > shown else text


def describe(code: str, drivers: dict[str, str] | None = None,
             rivals: dict[str, list[str]] | None = None) -> dict:
    drivers = load_drivers() if drivers is None else drivers
    rivals = load_rivals() if rivals is None else rivals
    base, _, _, owner = split_code(code)
    kind = car_kind(code)
    driver = drivers.get(code, "")

    if kind == KIND_ORIGINAL:
        note = "Stock chassis"
    else:
        note = f"{kind} of {base}"
        note += f" - driver: {driver}" if driver else f" - owner code: {owner}"
    if kind == KIND_ORIGINAL and driver:
        note += f" - driver: {driver}"

    rival_ids = rivals.get(code, [])
    if rival_ids:
        note += f" - rival ID: {_rival_text(rival_ids)}"

    return {"code": code, "base": base, "kind": kind, "owner": owner,
            "driver": driver, "rivals": rival_ids, "note": note}


def sorted_codes(codes: list[str] | None = None) -> list[str]:
    # Base chassis first, each followed by its variants
    codes = CAR_CODES if codes is None else codes
    return sorted(codes, key=lambda c: (base_chassis(c), c != base_chassis(c), c))


def catalog() -> list[dict]:
    drivers = load_drivers()
    rivals = load_rivals()
    return [describe(code, drivers, rivals) for code in sorted_codes()]


def grouped_codes() -> dict[str, list[str]]:
    groups: dict[str, list[str]] = {}
    for code in sorted_codes():
        groups.setdefault(base_chassis(code), []).append(code)
    return groups
