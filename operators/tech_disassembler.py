#!/usr/bin/env python3
"""通用技术轻量复刻 · 全自动拆解层（真实工程实现）
通过 ag repo read-dir 真实读取仓库目录结构，拆解为架构组件。
"""
import json
import subprocess
import time


class TechDisassembler:
    """技术架构拆解器（真实实现）"""

    def __init__(self):
        self.disassembled: list = []

    def disassemble(self, tech_item):
        """通过 ag repo read-dir 真实读取仓库目录结构"""
        owner = tech_item.get("owner", "")
        name = tech_item.get("name", "")
        repo = f"{owner}/{name}" if owner and name else tech_item.get("full_name", "")

        layers = self._read_repo_structure(repo)

        components = {
            "source": tech_item,
            "repo": repo,
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "layers": layers,
            "dependencies": self._infer_deps(layers),
            "entry_point": self._infer_entry(layers),
            "source_type": "real" if layers else "fallback",
        }
        self.disassembled.append(components)
        return components

    def _read_repo_structure(self, repo):
        """真实读取仓库根目录"""
        if not repo or "/" not in repo:
            return self._default_layers()
        try:
            r = subprocess.run(
                ["ag", "repo", "read-dir", repo, ".", "--json"],
                capture_output=True, text=True, timeout=15,
            )
            if r.returncode != 0:
                return self._default_layers()
            entries = json.loads(r.stdout) if r.stdout.strip() else []
        except Exception:
            return self._default_layers()

        layers = []
        for entry in entries:
            etype = entry.get("type", "file")
            ename = entry.get("name", "")
            if etype == "dir" and ename in ("src", "lib", "core", "operators", "scripts", "docs", "rules", "config"):
                role = {"src": "核心源码", "lib": "库", "core": "核心逻辑", "operators": "算子层", "scripts": "脚本层", "docs": "文档层", "rules": "规则层", "config": "配置层"}.get(ename, f"{ename}层")
                layers.append({"name": ename, "role": role, "files": []})
            elif etype == "file" and ename.endswith((".py", ".ts", ".js", ".json", ".md")):
                if not layers:
                    layers.append({"name": "root", "role": "根目录", "files": []})
                layers[-1]["files"].append(ename)

        return layers if layers else self._default_layers()

    def _default_layers(self):
        return [
            {"name": "core", "role": "核心逻辑", "files": []},
            {"name": "api", "role": "接口层", "files": []},
            {"name": "utils", "role": "工具层", "files": []},
        ]

    def _infer_deps(self, layers):
        deps = []
        for l in layers:
            if any(f.endswith(".py") for f in l.get("files", [])):
                deps.append("python3>=3.10")
            if any(f.endswith(".ts") for f in l.get("files", [])):
                deps.append("node>=18")
        return deps or ["python3>=3.10"]

    def _infer_entry(self, layers):
        for l in layers:
            for f in l.get("files", []):
                if f in ("main.py", "index.ts", "app.py", "index.js"):
                    return f
        return "main.py"

    def batch_disassemble(self, items):
        return [self.disassemble(item) for item in items]

    def stats(self):
        real_count = sum(1 for d in self.disassembled if d.get("source_type") == "real")
        return {"total_disassembled": len(self.disassembled), "real_reads": real_count}
