from typing import Any, Dict, List

from pydantic import Field

from tair_mcp_server.utils.server import mcp
from tair_mcp_server.utils.tair_client import TairClientManager
from tair_mcp_server.utils.safety_policy import (
    DEFAULT_SAFETY_POLICY,
    SafetyError,
    clamp_int,
    ensure_positive,
    policy_to_dict,
    require_safe_prefix,
)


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


@mcp.tool()
async def cleanup_scenario_keys(
    key_prefix: str = Field(description="Prefix of scenario keys to clean"),
    batch_size: int = Field(default=200, description="Scan batch size"),
    max_delete: int = Field(default=10000, description="Maximum keys to delete"),
    dry_run: bool = Field(default=False, description="Preview only, do not delete"),
) -> Dict[str, Any]:
    """Cleanup keys by prefix for scenario reset with dry-run support."""
    limits_applied: List[Dict[str, Any]] = []
    warnings: List[str] = []
    errors: List[str] = []

    try:
        require_safe_prefix(key_prefix)
        ensure_positive("batch_size", batch_size)
        ensure_positive("max_delete", max_delete)

        batch_size = clamp_int(
            name="batch_size",
            value=batch_size,
            max_value=1000,
            limits_applied=limits_applied,
        )
        max_delete = clamp_int(
            name="max_delete",
            value=max_delete,
            max_value=DEFAULT_SAFETY_POLICY.max_delete_count,
            limits_applied=limits_applied,
        )

        r = TairClientManager.get_client()
        match = f"{key_prefix}*"

        cursor = 0
        matched_keys: List[str] = []
        truncated = False
        visited = 0

        while True:
            cursor, keys = r.scan(cursor=cursor, match=match, count=batch_size)
            for key in keys:
                matched_keys.append(key)
                visited += 1
                if visited >= DEFAULT_SAFETY_POLICY.max_scan_limit:
                    truncated = True
                    break
            if truncated or cursor == 0:
                break

        matched_total = len(matched_keys)
        to_delete = matched_keys[:max_delete]
        deleted = 0

        if dry_run:
            warnings.append("dry_run=True, no keys were deleted")
        else:
            for key in to_delete:
                try:
                    deleted += int(r.delete(key))
                except Exception as e:
                    errors.append(f"{key}: {str(e)}")

        if truncated:
            warnings.append(
                "Scan reached safety max_scan_limit; remaining_estimate may be lower than actual"
            )

        if matched_total > max_delete:
            warnings.append("Matched keys exceed max_delete; only a subset was processed")

        remaining_estimate = max(0, matched_total - deleted)

        return _result(
            summary="Scenario key cleanup completed",
            metrics={
                "match": match,
                "matched": matched_total,
                "deleted": deleted,
                "remaining_estimate": remaining_estimate,
                "preview_keys": matched_keys[:20],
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
            summary="Failed to cleanup scenario keys",
            metrics={},
            limits_applied=limits_applied,
            warnings=warnings,
            errors=[str(e)],
        )
