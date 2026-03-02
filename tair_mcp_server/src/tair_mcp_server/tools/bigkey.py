import time
from typing import Any, Dict, List, Literal, Optional

from pydantic import Field

from tair_mcp_server.utils.server import mcp
from tair_mcp_server.utils.tair_client import TairClientManager
from tair_mcp_server.utils.scenario_profiles import (
    BigKeyProfile,
    BigKeyThresholds,
    get_bigkey_thresholds,
    thresholds_to_dict,
)
from tair_mcp_server.utils.safety_policy import (
    DEFAULT_SAFETY_POLICY,
    SafetyError,
    clamp_int,
    ensure_positive,
    policy_to_dict,
    require_safe_prefix,
)

DataType = Literal["string", "hash", "list", "set", "zset"]
RedisType = Literal["string", "hash", "list", "set", "zset"]


def _result(
    *,
    summary: str,
    metrics: Dict[str, Any],
    limits_applied: List[Dict[str, Any]],
    warnings: List[str],
    errors: List[str],
) -> Dict[str, Any]:
    return {
        "summary": summary,
        "metrics": metrics,
        "limits_applied": limits_applied,
        "warnings": warnings,
        "errors": errors,
    }


def _estimate_bytes(data_type: DataType, size_metric: int, value_size: int) -> int:
    if data_type == "string":
        return size_metric
    # Rough operational estimate including per-element metadata overhead.
    overhead = 48
    return size_metric * (value_size + overhead)


def _metric_for_type(r, key: str, key_type: str) -> tuple[str, int]:
    if key_type == "string":
        return ("string_bytes", int(r.strlen(key)))
    if key_type == "hash":
        return ("hash_fields", int(r.hlen(key)))
    if key_type == "list":
        return ("list_length", int(r.llen(key)))
    if key_type == "set":
        return ("set_members", int(r.scard(key)))
    if key_type == "zset":
        return ("zset_members", int(r.zcard(key)))
    return ("unknown", 0)


def _is_bigkey(
    thresholds: BigKeyThresholds,
    key_type: str,
    metric_name: str,
    metric_value: int,
    memory_bytes: Optional[int],
) -> bool:
    by_metric = False
    if key_type == "string" and metric_name == "string_bytes":
        by_metric = metric_value >= thresholds.string_bytes
    elif key_type == "hash" and metric_name == "hash_fields":
        by_metric = metric_value >= thresholds.hash_fields
    elif key_type == "list" and metric_name == "list_length":
        by_metric = metric_value >= thresholds.list_length
    elif key_type == "set" and metric_name == "set_members":
        by_metric = metric_value >= thresholds.set_members
    elif key_type == "zset" and metric_name == "zset_members":
        by_metric = metric_value >= thresholds.zset_members

    by_memory = memory_bytes is not None and memory_bytes >= thresholds.memory_bytes
    return bool(by_metric or by_memory)


def _safe_ttl_set(r, key: str, ttl_seconds: Optional[int]) -> None:
    if ttl_seconds is not None and ttl_seconds > 0:
        r.expire(key, ttl_seconds)


@mcp.tool()
async def generate_bigkey_scenario(
    data_type: DataType = Field(description="Target data type: string/hash/list/set/zset"),
    key_prefix: str = Field(
        default="mcp:scenario:bigkey:",
        description="Prefix used to create scenario keys",
    ),
    target_keys: int = Field(default=1, description="Number of keys to create"),
    target_size_bytes: int = Field(
        default=1024 * 1024,
        description="Approximate target size per key",
    ),
    field_or_member_count: int = Field(
        default=10000,
        description="Preferred number of fields/members for hash/list/set/zset",
    ),
    value_size: int = Field(default=128, description="Value size in bytes"),
    ttl_seconds: Optional[int] = Field(default=None, description="Optional TTL in seconds"),
    safe_mode: bool = Field(default=True, description="Enable safety limits and prefix checks"),
) -> Dict[str, Any]:
    """Generate large-key data to exercise Tair big key capabilities end-to-end."""
    limits_applied: List[Dict[str, Any]] = []
    warnings: List[str] = []
    errors: List[str] = []
    created_keys: List[str] = []

    try:
        ensure_positive("target_keys", target_keys)
        ensure_positive("target_size_bytes", target_size_bytes)
        ensure_positive("value_size", value_size)
        ensure_positive("field_or_member_count", field_or_member_count)

        if safe_mode:
            require_safe_prefix(key_prefix)
            target_keys = clamp_int(
                name="target_keys",
                value=target_keys,
                max_value=DEFAULT_SAFETY_POLICY.max_key_count,
                limits_applied=limits_applied,
            )
            target_size_bytes = clamp_int(
                name="target_size_bytes",
                value=target_size_bytes,
                max_value=16 * 1024 * 1024,
                limits_applied=limits_applied,
            )
            field_or_member_count = clamp_int(
                name="field_or_member_count",
                value=field_or_member_count,
                max_value=200000,
                limits_applied=limits_applied,
            )
            value_size = clamp_int(
                name="value_size",
                value=value_size,
                max_value=4096,
                limits_applied=limits_applied,
            )

        r = TairClientManager.get_client()
        started = time.perf_counter()
        ops = 0
        estimated_bytes_total = 0

        for i in range(target_keys):
            key = f"{key_prefix}{data_type}:{i}"
            try:
                if data_type == "string":
                    payload = "v" * target_size_bytes
                    r.set(key, payload)
                    ops += 1
                    estimated_bytes_total += len(payload)

                else:
                    element_count = max(
                        1,
                        min(field_or_member_count, target_size_bytes // max(1, value_size)),
                    )
                    batch_size = 200

                    if data_type == "hash":
                        for offset in range(0, element_count, batch_size):
                            end = min(offset + batch_size, element_count)
                            mapping = {
                                f"f:{j}": "v" * value_size
                                for j in range(offset, end)
                            }
                            r.hset(key, mapping=mapping)
                            ops += 1

                    elif data_type == "list":
                        for offset in range(0, element_count, batch_size):
                            end = min(offset + batch_size, element_count)
                            values = ["v" * value_size for _ in range(offset, end)]
                            r.rpush(key, *values)
                            ops += 1

                    elif data_type == "set":
                        for offset in range(0, element_count, batch_size):
                            end = min(offset + batch_size, element_count)
                            members = [f"m:{j}:{'v' * value_size}" for j in range(offset, end)]
                            r.sadd(key, *members)
                            ops += 1

                    elif data_type == "zset":
                        for offset in range(0, element_count, batch_size):
                            end = min(offset + batch_size, element_count)
                            mapping = {
                                f"m:{j}:{'v' * value_size}": float(j)
                                for j in range(offset, end)
                            }
                            r.zadd(key, mapping)
                            ops += 1

                    estimated_bytes_total += _estimate_bytes(
                        data_type,
                        element_count,
                        value_size,
                    )

                _safe_ttl_set(r, key, ttl_seconds)
                created_keys.append(key)
            except Exception as e:  # keep best-effort behavior per key
                errors.append(f"{key}: {str(e)}")

        duration_ms = int((time.perf_counter() - started) * 1000)
        return _result(
            summary="Generated big key scenario",
            metrics={
                "created_keys": created_keys,
                "created_count": len(created_keys),
                "estimated_bytes": estimated_bytes_total,
                "ops": ops,
                "duration_ms": duration_ms,
                "data_type": data_type,
                "safe_policy": policy_to_dict(DEFAULT_SAFETY_POLICY),
            },
            limits_applied=limits_applied,
            warnings=warnings,
            errors=errors,
        )
    except SafetyError as e:
        return _result(
            summary="Safety policy rejected request",
            metrics={},
            limits_applied=limits_applied,
            warnings=warnings,
            errors=[str(e)],
        )
    except Exception as e:
        return _result(
            summary="Failed to generate big key scenario",
            metrics={},
            limits_applied=limits_applied,
            warnings=warnings,
            errors=[str(e)],
        )


@mcp.tool()
async def scan_bigkeys(
    match: str = Field(default="*", description="SCAN pattern"),
    sample_limit: int = Field(default=2000, description="Maximum keys to scan"),
    type_filter: Optional[RedisType] = Field(
        default=None,
        description="Optional key type filter: string/hash/list/set/zset",
    ),
    bigkey_profile: BigKeyProfile = Field(
        default="recommended",
        description="Threshold profile: recommended/strict/loose",
    ),
    top_n: int = Field(default=20, description="Number of top keys to return"),
    safe_mode: bool = Field(default=True, description="Enable safety checks"),
) -> Dict[str, Any]:
    """Scan and rank large keys by type metrics and memory usage."""
    limits_applied: List[Dict[str, Any]] = []
    warnings: List[str] = []
    errors: List[str] = []

    try:
        ensure_positive("sample_limit", sample_limit)
        ensure_positive("top_n", top_n)

        if safe_mode:
            if match.strip() in {"", "*"}:
                raise SafetyError("match must include a specific prefix when safe_mode=True")
            sample_limit = clamp_int(
                name="sample_limit",
                value=sample_limit,
                max_value=DEFAULT_SAFETY_POLICY.max_scan_limit,
                limits_applied=limits_applied,
            )
            top_n = clamp_int(
                name="top_n",
                value=top_n,
                max_value=200,
                limits_applied=limits_applied,
            )

        thresholds = get_bigkey_thresholds(bigkey_profile)
        r = TairClientManager.get_client()

        cursor = 0
        scanned = 0
        candidates: List[Dict[str, Any]] = []

        while True:
            cursor, keys = r.scan(cursor=cursor, match=match, count=min(1000, sample_limit))
            for key in keys:
                scanned += 1
                if scanned > sample_limit:
                    break

                key_type = r.type(key)
                key_type = key_type.decode() if isinstance(key_type, bytes) else str(key_type)
                if key_type == "none":
                    continue
                if type_filter and key_type != type_filter:
                    continue
                if key_type not in {"string", "hash", "list", "set", "zset"}:
                    continue

                metric_name, metric_value = _metric_for_type(r, key, key_type)
                memory_bytes: Optional[int] = None
                try:
                    memory_bytes = r.memory_usage(key)
                    if memory_bytes is not None:
                        memory_bytes = int(memory_bytes)
                except Exception:
                    pass

                is_big = _is_bigkey(
                    thresholds,
                    key_type,
                    metric_name,
                    metric_value,
                    memory_bytes,
                )
                if is_big:
                    candidates.append(
                        {
                            "key": key,
                            "type": key_type,
                            "metric_name": metric_name,
                            "metric_value": metric_value,
                            "memory_bytes": memory_bytes,
                            "is_big": True,
                        }
                    )

            if scanned >= sample_limit or cursor == 0:
                break

        candidates.sort(
            key=lambda item: (
                item.get("memory_bytes") or 0,
                item.get("metric_value") or 0,
            ),
            reverse=True,
        )
        top_bigkeys = candidates[:top_n]

        if cursor != 0:
            warnings.append("Scan stopped due to sample_limit; more keys may exist")

        return _result(
            summary="Scanned big keys",
            metrics={
                "top_bigkeys": top_bigkeys,
                "scanned_keys": scanned,
                "matched_bigkeys": len(candidates),
                "thresholds": thresholds_to_dict(thresholds),
                "next_cursor": int(cursor),
                "safe_policy": policy_to_dict(DEFAULT_SAFETY_POLICY),
            },
            limits_applied=limits_applied,
            warnings=warnings,
            errors=errors,
        )
    except SafetyError as e:
        return _result(
            summary="Safety policy rejected request",
            metrics={},
            limits_applied=limits_applied,
            warnings=warnings,
            errors=[str(e)],
        )
    except Exception as e:
        return _result(
            summary="Failed to scan big keys",
            metrics={},
            limits_applied=limits_applied,
            warnings=warnings,
            errors=[str(e)],
        )
