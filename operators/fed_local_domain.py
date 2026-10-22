#!/usr/bin/env python3
"""联邦记忆池 · 本地算力域
原始数据不出本地，私有素材不对外传输，仅输出结构化知识种子真值。
"""
import hashlib
import re

from fed_scheduler import TaskType


class LocalComputeDomain:
    """本地算力域 — 原始数据隔离执行，仅输出真值种子。"""

    def execute(self, task):
        tt = task.task_type
        if tt == TaskType.CLEAN:
            return self._clean(task.payload)
        if tt == TaskType.DISTILL:
            return self._distill(task.payload)
        if tt == TaskType.INDUCE:
            return self._induce(task.payload)
        if tt == TaskType.MERGE:
            return self._merge(task.payload)
        return None

    def _clean(self, payload):
        text = re.sub(r"\s+", " ", str(payload)).strip()
        return {"type": "cleaned", "content": text, "hash": hashlib.sha256(text.encode()).hexdigest()}

    def _distill(self, payload):
        text = str(payload)
        sep = "。" if "。" in text else ". "
        facts = [s.strip() for s in text.split(sep) if s.strip()]
        return {"type": "distilled", "facts": facts, "count": len(facts)}

    def _induce(self, payload):
        text = str(payload)
        return {"type": "induced", "structure": {"summary": text[:200], "length": len(text)}}

    def _merge(self, payload):
        if isinstance(payload, list):
            merged = " ".join(str(p) for p in payload)
            return {"type": "merged", "content": merged, "source_count": len(payload)}
        return {"type": "merged", "content": str(payload), "source_count": 1}
