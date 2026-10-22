#!/usr/bin/env python3
"""联邦记忆池 · 联邦记忆内核层
跨节点共识、冲突裁决、版本固化、资产沉淀。
"""
import hashlib
import json
import time
from collections import defaultdict


class FederationKernel:
    """联邦记忆内核 — 共识收敛与版本固化。"""

    def __init__(self):
        self.memory: dict = {}
        self.conflicts: list = []
        self.consensus_count: int = 0
        self.settled: dict = {}

    def submit(self, key, value, node):
        entry = {"key": key, "value": value, "node": node, "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
        self.memory.setdefault(key, []).append(entry)
        return entry

    def consensus(self, key, min_agreement=2):
        entries = self.memory.get(key, [])
        if len(entries) < min_agreement:
            return {"ok": False, "reason": "insufficient_quorum", "have": len(entries), "need": min_agreement}

        groups = defaultdict(list)
        for e in entries:
            h = hashlib.sha256(json.dumps(e["value"], sort_keys=True, ensure_ascii=False).encode()).hexdigest()
            groups[h].append(e)

        best = max(groups.values(), key=len)
        if len(best) >= min_agreement:
            self.consensus_count += 1
            return {"ok": True, "key": key, "value": best[0]["value"], "agreement": len(best), "nodes": [e["node"] for e in best]}

        conflict = {"key": key, "groups": {h: [e["node"] for e in g] for h, g in groups.items()}, "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
        self.conflicts.append(conflict)
        return {"ok": False, "reason": "conflict", "conflict": conflict}

    def settle(self, key):
        entries = self.memory.get(key, [])
        if not entries:
            return None
        result = {"key": key, "final_value": entries[-1]["value"], "version": len(entries), "settled_at": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
        self.settled[key] = result
        return result

    def save(self, path):
        """持久化内核状态到磁盘（JSON）。"""
        import os
        state = {
            "memory": self.memory,
            "conflicts": self.conflicts,
            "settled": self.settled,
            "consensus_count": self.consensus_count,
            "saved_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        }
        os.makedirs(os.path.dirname(path) if os.path.dirname(path) else ".", exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False, indent=2)
        return path

    def load(self, path):
        """从磁盘加载内核状态。"""
        with open(path, "r", encoding="utf-8") as f:
            state = json.load(f)
        self.memory = state.get("memory", {})
        self.conflicts = state.get("conflicts", [])
        self.settled = state.get("settled", {})
        self.consensus_count = state.get("consensus_count", 0)
        return self

    def stats(self):
        return {"total_keys": len(self.memory), "total_entries": sum(len(v) for v in self.memory.values()), "conflicts": len(self.conflicts), "consensus_count": self.consensus_count, "settled": len(self.settled)}
