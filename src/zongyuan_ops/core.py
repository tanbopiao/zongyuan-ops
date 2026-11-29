"""算子运行时：执行与记账。"""
from __future__ import annotations
import time
from typing import Any, Callable, Dict, List

_LOG: List[Dict[str, Any]] = []


def run(name: str, fn: Callable, **kwargs: Any) -> Dict[str, Any]:
    """执行算子并记账。异常也入账。"""
    t0 = time.time()
    try:
        out = fn(**kwargs)
        entry = {"op": name, "ok": True, "result": out, "ms": round((time.time()-t0)*1000, 2)}
    except Exception as e:
        entry = {"op": name, "ok": False, "error": str(e), "ms": round((time.time()-t0)*1000, 2)}
    _LOG.append(entry)
    return entry


def log() -> List[Dict[str, Any]]:
    return list(_LOG)


DISPATCH = {"run": run, "log": log}
TOOLS_META = {
    "run": {"desc": "执行算子（带账）", "schema": {"type": "object", "properties": {"name": {"type": "string"}}, "required": ["name"]}},
    "log": {"desc": "查执行账", "schema": {"type": "object", "properties": {}}},
}
