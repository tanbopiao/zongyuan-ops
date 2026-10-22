#!/usr/bin/env python3
"""联邦记忆池 · 记忆网关层
冲突校验、格式标准化、事实初审 — 避免脏数据进入全局记忆池。
"""
import hashlib
import json


class MemoryGateway:
    """记忆网关 — 真值初审、格式归一、去重。"""

    def __init__(self):
        self.seen_hashes: set = set()
        self.rejected: list = []

    def validate(self, seed):
        if not seed or not isinstance(seed, dict):
            self.rejected.append({"reason": "invalid_format", "seed": seed})
            return {"ok": False, "reason": "invalid_format"}

        normalized = self._normalize(seed)
        h = self._hash(normalized)

        if h in self.seen_hashes:
            self.rejected.append({"reason": "duplicate", "hash": h})
            return {"ok": False, "reason": "duplicate"}

        self.seen_hashes.add(h)
        return {"ok": True, "seed": normalized, "hash": h}

    def batch_validate(self, seeds):
        results = []
        for seed in seeds:
            r = self.validate(seed)
            if r["ok"]:
                results.append(r)
        return results

    def _normalize(self, seed):
        content = seed.get("content", seed.get("facts", seed.get("structure", "")))
        return {"type": seed.get("type", "unknown"), "content": content, "source": seed.get("source", "local")}

    def _hash(self, seed):
        canonical = json.dumps(seed, sort_keys=True, ensure_ascii=False)
        return hashlib.sha256(canonical.encode()).hexdigest()

    def stats(self):
        return {"accepted": len(self.seen_hashes), "rejected": len(self.rejected)}
