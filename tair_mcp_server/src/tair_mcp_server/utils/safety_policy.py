from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class SafetyPolicy:
    max_duration_seconds: int = 60
    max_connections: int = 64
    max_pipeline: int = 32
    max_key_count: int = 2000
    max_scan_limit: int = 50000
    max_delete_count: int = 20000
    require_prefix: bool = True


DEFAULT_SAFETY_POLICY = SafetyPolicy()


class SafetyError(ValueError):
    pass


def policy_to_dict(policy: SafetyPolicy) -> dict:
    return asdict(policy)


def require_safe_prefix(prefix: str, field_name: str = "key_prefix") -> None:
    if not prefix or prefix.strip() in {"", "*"}:
        raise SafetyError(f"{field_name} is required when safe_mode=True")


def clamp_int(
    *,
    name: str,
    value: int,
    max_value: int,
    limits_applied: list,
    min_value: int = 1,
) -> int:
    if value < min_value:
        limits_applied.append({"field": name, "from": value, "to": min_value})
        return min_value
    if value > max_value:
        limits_applied.append({"field": name, "from": value, "to": max_value})
        return max_value
    return value


def ensure_positive(name: str, value: int | float) -> None:
    if value <= 0:
        raise SafetyError(f"{name} must be > 0")
