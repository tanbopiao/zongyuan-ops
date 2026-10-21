#!/usr/bin/env python3
"""通用技术轻量复刻 · 全自动搜索层（真实工程实现）
通过 ag search repositories 真实搜索 AtomGit 全域仓库。
"""
import json
import subprocess
import time


class TechSearcher:
    """全域仓库最新技术搜索器（真实实现）"""

    def __init__(self):
        self.results: list = []

    def search(self, query, platforms=None, limit=10):
        """通过 ag search repositories 真实搜索 AtomGit 仓库"""
        try:
            r = subprocess.run(
                ["ag", "search", "repositories", query, "--json", "-L", str(limit)],
                capture_output=True, text=True, timeout=30,
            )
            if r.returncode != 0:
                return self._fallback(query, platforms)
            items_raw = json.loads(r.stdout) if r.stdout.strip() else []
        except Exception:
            return self._fallback(query, platforms)

        items = [
            {
                "name": item.get("name", ""),
                "full_name": item.get("full_name", ""),
                "description": item.get("description", ""),
                "url": item.get("web_url", ""),
                "stars": item.get("stargazers_count", 0),
                "lang": item.get("language", "Unknown"),
                "owner": item.get("owner", {}).get("login", ""),
                "updated_at": item.get("updated_at", ""),
            }
            for item in items_raw
        ]

        result = {
            "query": query,
            "platforms": platforms or ["atomgit"],
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "items": items,
            "source": "ag search repositories (real)",
        }
        self.results.append(result)
        return result

    def _fallback(self, query, platforms):
        """ag 不可用时的降级"""
        result = {
            "query": query,
            "platforms": platforms or ["atomgit"],
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "items": [],
            "source": "fallback (ag unavailable)",
        }
        self.results.append(result)
        return result

    def stats(self):
        return {"total_searches": len(self.results), "total_items": sum(len(r["items"]) for r in self.results)}
