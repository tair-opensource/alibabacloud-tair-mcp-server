import fnmatch
import random
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from typing import Any, Dict, List, Literal, Optional

import numpy as np
from pydantic import Field

from tair_mcp_server.utils.server import mcp
from tair_mcp_server.utils.tair_client import TairClientManager
from tair_mcp_server.utils.scenario_profiles import (
    HotKeyProfile,
    get_hotkey_thresholds,
    thresholds_to_dict,
)
from tair_mcp_server.utils.safety_policy import (
    DEFAULT_SAFETY_POLICY,
    SafetyError,
    clamp_int,
    ensure_positive,
    policy_to_dict,
)

HOTKEY_META_ZSET = "__mcp_hotkey_access__"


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


def _hot_ratio_from_rows(rows: List[Dict[str, Any]]) -> float:
    total = sum(float(item["score"]) for item in rows) or 1.0
    return float(rows[0]["score"]) / total if rows else 0.0


@mcp.tool()
async def generate_hotkey_scenario(
    hot_key: str = Field(description="The key that should become the hotspot"),
    cold_key_count: int = Field(default=500, description="Number of cold keys"),
    hot_ratio: float = Field(
        default=0.9,
        description="Probability of hitting hot_key (0~1)",
    ),
    duration: int = Field(default=20, description="Load generation duration in seconds"),
    connections: int = Field(default=16, description="Number of concurrent workers"),
    pipeline: int = Field(default=8, description="Pipeline depth per worker loop"),
    value_size: int = Field(default=64, description="Value size in bytes"),
    safe_mode: bool = Field(default=True, description="Enable safety limits"),
) -> Dict[str, Any]:
    """Generate hot-key access traffic and persist lightweight hit metadata."""
    limits_applied: List[Dict[str, Any]] = []
    warnings: List[str] = []
    errors: List[str] = []

    try:
        ensure_positive("cold_key_count", cold_key_count)
        ensure_positive("duration", duration)
        ensure_positive("connections", connections)
        ensure_positive("pipeline", pipeline)
        ensure_positive("value_size", value_size)

        if hot_ratio <= 0 or hot_ratio >= 1:
            raise SafetyError("hot_ratio must be between 0 and 1 (exclusive)")

        if safe_mode:
            if hot_key.strip() in {"", "*"}:
                raise SafetyError("hot_key cannot be empty when safe_mode=True")
            if hot_key.startswith("__"):
                raise SafetyError("hot_key cannot use reserved internal prefix '__'")
            cold_key_count = clamp_int(
                name="cold_key_count",
                value=cold_key_count,
                max_value=DEFAULT_SAFETY_POLICY.max_key_count,
                limits_applied=limits_applied,
            )
            duration = clamp_int(
                name="duration",
                value=duration,
                max_value=DEFAULT_SAFETY_POLICY.max_duration_seconds,
                limits_applied=limits_applied,
            )
            connections = clamp_int(
                name="connections",
                value=connections,
                max_value=DEFAULT_SAFETY_POLICY.max_connections,
                limits_applied=limits_applied,
            )
            pipeline = clamp_int(
                name="pipeline",
                value=pipeline,
                max_value=DEFAULT_SAFETY_POLICY.max_pipeline,
                limits_applied=limits_applied,
            )

        r = TairClientManager.get_client()
        payload = "v" * value_size

        cold_keys = [f"{hot_key}:cold:{i}" for i in range(cold_key_count)]
        all_keys = [hot_key, *cold_keys]

        # Preload keys for a realistic read-hotspot scenario.
        pipe = r.pipeline(transaction=False)
        for key in all_keys:
            pipe.set(key, payload)
        pipe.execute()

        end_at = time.time() + duration
        total_requests = 0
        latency_ms: List[float] = []
        request_lock = threading.Lock()
        global_hits: Dict[str, int] = {}

        def worker(seed: int) -> tuple[int, Dict[str, int], List[float]]:
            rnd = random.Random(seed)
            local_hits: Dict[str, int] = {}
            local_lat: List[float] = []
            local_total = 0
            client = TairClientManager.get_client()

            while time.time() < end_at:
                p = client.pipeline(transaction=False)
                chosen_keys = []
                for _ in range(pipeline):
                    if rnd.random() < hot_ratio:
                        key = hot_key
                    else:
                        key = cold_keys[rnd.randrange(cold_key_count)]
                    chosen_keys.append(key)
                    p.get(key)

                t0 = time.perf_counter()
                p.execute()
                elapsed_ms = (time.perf_counter() - t0) * 1000.0
                local_lat.append(elapsed_ms)
                local_total += len(chosen_keys)
                for key in chosen_keys:
                    local_hits[key] = local_hits.get(key, 0) + 1

            return local_total, local_hits, local_lat

        started = time.perf_counter()
        with ThreadPoolExecutor(max_workers=connections) as pool:
            futures = [pool.submit(worker, i + 7) for i in range(connections)]
            for future in futures:
                local_total, local_hits, local_lat = future.result()
                with request_lock:
                    total_requests += local_total
                    latency_ms.extend(local_lat)
                    for key, count in local_hits.items():
                        global_hits[key] = global_hits.get(key, 0) + count

        elapsed = max(time.perf_counter() - started, 0.001)
        qps = float(total_requests) / elapsed
        p99_latency_ms = (
            float(np.percentile(np.array(latency_ms, dtype=np.float64), 99))
            if latency_ms
            else 0.0
        )

        if global_hits:
            zmap = {key: float(count) for key, count in global_hits.items()}
            r.zadd(HOTKEY_META_ZSET, zmap)
            r.expire(HOTKEY_META_ZSET, 3600)

        hot_hits = global_hits.get(hot_key, 0)
        actual_ratio = float(hot_hits) / float(total_requests or 1)

        return _result(
            summary="Generated hot key traffic scenario",
            metrics={
                "hot_key": hot_key,
                "qps": round(qps, 2),
                "p99_latency_ms": round(p99_latency_ms, 3),
                "hot_ratio_actual": round(actual_ratio, 4),
                "total_requests": total_requests,
                "metadata_key": HOTKEY_META_ZSET,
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
            summary="Failed to generate hot key scenario",
            metrics={},
            limits_applied=limits_applied,
            warnings=warnings,
            errors=[str(e)],
        )


def _scan_keys(r, match: str, max_keys: int) -> List[str]:
    cursor = 0
    keys: List[str] = []
    while True:
        cursor, batch = r.scan(cursor=cursor, match=match, count=min(1000, max_keys))
        keys.extend(batch)
        if len(keys) >= max_keys or cursor == 0:
            break
    return keys[:max_keys]


@mcp.tool()
async def scan_hotkeys(
    match: str = Field(default="*", description="Key pattern to include"),
    duration: int = Field(default=10, description="Sampling window in seconds"),
    sample_interval_ms: int = Field(default=1000, description="Sampling interval in ms"),
    top_n: int = Field(default=20, description="Return top N keys"),
    hotkey_profile: HotKeyProfile = Field(
        default="recommended",
        description="Threshold profile: recommended/strict/loose",
    ),
    safe_mode: bool = Field(default=True, description="Enable safety checks"),
) -> Dict[str, Any]:
    """Scan and rank hot keys using scenario metadata, then OBJECT FREQ fallback."""
    limits_applied: List[Dict[str, Any]] = []
    warnings: List[str] = []
    errors: List[str] = []

    try:
        ensure_positive("duration", duration)
        ensure_positive("sample_interval_ms", sample_interval_ms)
        ensure_positive("top_n", top_n)

        if safe_mode:
            if match.strip() in {"", "*"}:
                raise SafetyError("match must include a specific prefix when safe_mode=True")
            duration = clamp_int(
                name="duration",
                value=duration,
                max_value=DEFAULT_SAFETY_POLICY.max_duration_seconds,
                limits_applied=limits_applied,
            )
            sample_interval_ms = clamp_int(
                name="sample_interval_ms",
                value=sample_interval_ms,
                max_value=5000,
                min_value=100,
                limits_applied=limits_applied,
            )
            top_n = clamp_int(
                name="top_n",
                value=top_n,
                max_value=200,
                limits_applied=limits_applied,
            )

        thresholds = get_hotkey_thresholds(hotkey_profile)
        r = TairClientManager.get_client()

        # Preferred path: use in-tool generated metadata for high-confidence ranking.
        rows: List[Dict[str, Any]] = []
        try:
            raw = r.zrevrange(HOTKEY_META_ZSET, 0, -1, withscores=True)
            for key, score in raw:
                if fnmatch.fnmatch(key, match):
                    rows.append({"key": key, "score": int(score)})
        except Exception:
            rows = []

        confidence = "high" if rows else "medium"
        sample_count = 1

        if not rows:
            candidate_keys = _scan_keys(r, match, DEFAULT_SAFETY_POLICY.max_scan_limit)
            if not candidate_keys:
                return _result(
                    summary="No keys matched pattern",
                    metrics={
                        "top_hotkeys": [],
                        "window_seconds": duration,
                        "sample_count": 0,
                        "confidence": "low",
                        "thresholds": thresholds_to_dict(thresholds),
                    },
                    limits_applied=limits_applied,
                    warnings=warnings,
                    errors=errors,
                )

            snapshots: Dict[str, int] = {}
            deltas: Dict[str, int] = {key: 0 for key in candidate_keys}
            rounds = max(1, int(duration * 1000 / sample_interval_ms))
            sample_count = rounds

            for idx in range(rounds):
                for key in candidate_keys:
                    try:
                        freq = r.object("freq", key)
                        freq = int(freq) if freq is not None else 0
                    except Exception:
                        freq = 0

                    if idx > 0:
                        prev = snapshots.get(key, freq)
                        if freq > prev:
                            deltas[key] += freq - prev
                    snapshots[key] = freq

                if idx + 1 < rounds:
                    time.sleep(sample_interval_ms / 1000.0)

            if all(v == 0 for v in deltas.values()):
                warnings.append(
                    "OBJECT FREQ produced no deltas; results are based on current counter levels"
                )
                rows = [{"key": k, "score": snapshots.get(k, 0)} for k in candidate_keys]
            else:
                rows = [{"key": k, "score": v} for k, v in deltas.items()]

        rows.sort(key=lambda item: item["score"], reverse=True)
        rows = rows[:top_n]

        total_score = sum(item["score"] for item in rows) or 1
        top_hotkeys: List[Dict[str, Any]] = []
        for item in rows:
            ratio = float(item["score"]) / float(total_score)
            is_hot = item["score"] >= thresholds.min_score or ratio >= thresholds.min_ratio
            top_hotkeys.append(
                {
                    "key": item["key"],
                    "score": item["score"],
                    "ratio": round(ratio, 4),
                    "is_hot": bool(is_hot),
                }
            )

        filtered = [item for item in top_hotkeys if item["is_hot"]]
        if not filtered:
            warnings.append("No key exceeded configured hot key thresholds")

        return _result(
            summary="Scanned hot keys",
            metrics={
                "top_hotkeys": filtered,
                "window_seconds": duration,
                "sample_count": sample_count,
                "confidence": confidence,
                "thresholds": thresholds_to_dict(thresholds),
                "hot_ratio_top1": round(_hot_ratio_from_rows(rows), 4),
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
            summary="Failed to scan hot keys",
            metrics={},
            limits_applied=limits_applied,
            warnings=warnings,
            errors=[str(e)],
        )
