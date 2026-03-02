from dataclasses import asdict, dataclass
from typing import Dict, Literal

BigKeyProfile = Literal["recommended", "strict", "loose"]
HotKeyProfile = Literal["recommended", "strict", "loose"]


@dataclass(frozen=True)
class BigKeyThresholds:
    string_bytes: int
    hash_fields: int
    list_length: int
    set_members: int
    zset_members: int
    memory_bytes: int


@dataclass(frozen=True)
class HotKeyThresholds:
    min_score: int
    min_ratio: float


BIGKEY_THRESHOLDS: Dict[BigKeyProfile, BigKeyThresholds] = {
    # Align with common Tair/Redis operational guidance and keep overridable by callers.
    "recommended": BigKeyThresholds(
        string_bytes=10 * 1024,
        hash_fields=5000,
        list_length=10000,
        set_members=5000,
        zset_members=5000,
        memory_bytes=1 * 1024 * 1024,
    ),
    "strict": BigKeyThresholds(
        string_bytes=4 * 1024,
        hash_fields=2000,
        list_length=5000,
        set_members=2000,
        zset_members=2000,
        memory_bytes=512 * 1024,
    ),
    "loose": BigKeyThresholds(
        string_bytes=32 * 1024,
        hash_fields=10000,
        list_length=20000,
        set_members=10000,
        zset_members=10000,
        memory_bytes=2 * 1024 * 1024,
    ),
}

HOTKEY_THRESHOLDS: Dict[HotKeyProfile, HotKeyThresholds] = {
    "recommended": HotKeyThresholds(min_score=100, min_ratio=0.20),
    "strict": HotKeyThresholds(min_score=50, min_ratio=0.10),
    "loose": HotKeyThresholds(min_score=200, min_ratio=0.30),
}


def get_bigkey_thresholds(profile: BigKeyProfile) -> BigKeyThresholds:
    return BIGKEY_THRESHOLDS[profile]


def get_hotkey_thresholds(profile: HotKeyProfile) -> HotKeyThresholds:
    return HOTKEY_THRESHOLDS[profile]


def thresholds_to_dict(thresholds: BigKeyThresholds | HotKeyThresholds) -> Dict[str, int | float]:
    return asdict(thresholds)
