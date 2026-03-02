import ast
import importlib
import inspect
from pathlib import Path
from typing import Any, get_args, get_origin, Literal, Union


def discover_mcp_tools(package_name: str, tools_dir: str) -> list[tuple[str, str, Any]]:
    base = Path(tools_dir)
    discovered: list[tuple[str, str, Any]] = []

    for file in sorted(base.glob("*.py")):
        if file.name == "__init__.py":
            continue
        module_name = f"{package_name}.{file.stem}"
        module = importlib.import_module(module_name)
        tree = ast.parse(file.read_text(encoding="utf-8"))

        for node in tree.body:
            if not isinstance(node, ast.AsyncFunctionDef):
                continue
            has_mcp_tool = False
            for dec in node.decorator_list:
                if isinstance(dec, ast.Call) and isinstance(dec.func, ast.Attribute):
                    if isinstance(dec.func.value, ast.Name) and dec.func.value.id == "mcp" and dec.func.attr == "tool":
                        has_mcp_tool = True
            if has_mcp_tool:
                fn = getattr(module, node.name)
                discovered.append((module_name, node.name, fn))

    return discovered


def _unwrap_optional_or_union(annotation: Any) -> Any:
    origin = get_origin(annotation)
    if origin is Union:
        args = [a for a in get_args(annotation) if a is not type(None)]
        return args[0] if args else str
    return annotation


def sample_value_for_param(name: str, annotation: Any) -> Any:
    overrides = {
        "key": "mcp:test:key",
        "keys": ["mcp:test:key:1", "mcp:test:key:2"],
        "new_key": "mcp:test:key:new",
        "pattern": "mcp:test:*",
        "match": "mcp:test:*",
        "key_prefix": "mcp:test:",
        "hot_key": "mcp:test:hot",
        "field": "field1",
        "fields": ["field1", "field2"],
        "value": "value1",
        "values": ["v1", "v2"],
        "members": ["m1", "m2"],
        "mapping": {"field1": "value1"},
        "members_scores": {"m1": 1.0},
        "where": "BEFORE",
        "pivot": "v1",
        "vector": [0.1, 0.2, 0.3],
        "security_ips": "127.0.0.1",
        "account_password": "Abc123!@",
    }
    if name in overrides:
        return overrides[name]

    ann = _unwrap_optional_or_union(annotation)
    origin = get_origin(ann)

    if origin is Literal:
        return get_args(ann)[0]
    if ann is str:
        return f"{name}_v"
    if ann is int:
        return 1
    if ann is float:
        return 1.0
    if ann is bool:
        return True
    if ann is dict or origin is dict:
        return {"k": "v"}
    if ann is list or origin is list:
        return ["v1"]

    return f"{name}_v"


def build_kwargs(fn: Any) -> dict[str, Any]:
    kwargs: dict[str, Any] = {}
    sig = inspect.signature(fn)
    for name, param in sig.parameters.items():
        default = param.default
        if default is inspect._empty:
            kwargs[name] = sample_value_for_param(name, param.annotation)
            continue

        # FastMCP + pydantic Field(...) appears as FieldInfo default at runtime.
        if default.__class__.__name__ == "FieldInfo":
            is_required = False
            if hasattr(default, "is_required"):
                is_required = bool(default.is_required())
            if is_required:
                kwargs[name] = sample_value_for_param(name, param.annotation)
                continue

            field_default = getattr(default, "default", inspect._empty)
            if field_default is inspect._empty or field_default.__class__.__name__ == "PydanticUndefinedType":
                kwargs[name] = sample_value_for_param(name, param.annotation)
            else:
                kwargs[name] = field_default
    return kwargs


async def invoke_tool(fn: Any, **kwargs: Any) -> Any:
    return await fn(**kwargs)
