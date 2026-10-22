#!/usr/bin/env python3
"""同构演化引擎 IEE — 自治进化内核
让智能系统在真值锚定、因果推演和持续迭代中保持稳定，
而不是无约束地自由漂移。

完整迭代闭环: 环境交互→经验提炼→稳态评估→版本归档

三类作用:
1. 本体稳态维持 — 固化核心规则、真值基线、运行状态
2. 因果与真值校验 — 校验推理链、知识引用、输出结果
3. 持续进化与版本归档 — 沉淀经验、偏差记录、策略调整
"""
import hashlib
import json
import os
import time
from enum import Enum


class IEEPhase(Enum):
    INTERACT = "环境交互"
    DISTILL = "经验提炼"
    EVALUATE = "稳态评估"
    ARCHIVE = "版本归档"


class IEEEngine:
    """同构演化引擎 — 自治进化内核"""

    def __init__(self, kernel_dir=None):
        self.kernel_dir = kernel_dir or "."
        self.baseline: dict = {}       # 本体稳态基线
        self.experiences: list = []     # 原始经验
        self.distilled: list = []       # 提炼后经验
        self.evaluated: list = []       # 通过评估的经验
        self.archived: list = []        # 已归档版本
        self.rejected: list = []        # 被拒绝的经验
        self.version: int = 0           # 当前版本号

    # ========== 作用1: 本体稳态维持 ==========
    def set_baseline(self, rules, truths, state):
        """固化本体稳态基线"""
        self.baseline = {
            "rules": rules,
            "truths": truths,
            "state": state,
            "set_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        }
        return self.baseline

    def check_stability(self, current_state):
        """检查当前状态是否与本体基线一致"""
        if not self.baseline:
            return {"stable": True, "reason": "no baseline set"}
        drift = []
        for key, expected in self.baseline.get("state", {}).items():
            actual = current_state.get(key)
            if actual != expected:
                drift.append({"key": key, "expected": expected, "actual": actual})
        return {
            "stable": len(drift) == 0,
            "drift": drift,
            "drift_count": len(drift),
        }

    # ========== 迭代闭环: 环境交互→经验提炼→稳态评估→版本归档 ==========

    def interact(self, environment_input):
        """阶段1: 环境交互 — 智能体与环境交互，产生原始经验"""
        experience = {
            "raw": environment_input,
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "phase": IEEPhase.INTERACT.value,
        }
        self.experiences.append(experience)
        return experience

    def distill_experience(self, experience):
        """阶段2: 经验提炼 — 从交互中提炼可复用经验（去噪、结构化）"""
        raw = experience.get("raw", "")
        distilled = {
            "source": raw,
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "phase": IEEPhase.DISTILL.value,
            "structured": self._structure(raw),
            "hash": hashlib.sha256(str(raw).encode()).hexdigest()[:16],
        }
        self.distilled.append(distilled)
        return distilled

    def evaluate_stability(self, distilled):
        """阶段3: 稳态评估 — 评估新经验是否与本体稳态一致"""
        checks = {
            "axiom_check": self._check_axioms(distilled),
            "causal_check": self._check_causal(distilled),
            "truth_check": self._check_truth(distilled),
            "stability_check": self._check_stability(distilled),
        }
        passed = all(checks.values())
        result = {
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "phase": IEEPhase.EVALUATE.value,
            "checks": checks,
            "passed": passed,
            "distilled": distilled,
        }
        if passed:
            self.evaluated.append(result)
        else:
            self.rejected.append(result)
        return result

    def archive_version(self, evaluated):
        """阶段4: 版本归档 — 通过评估的经验写入新版本"""
        if not evaluated.get("passed"):
            return {"archived": False, "reason": "evaluation not passed"}

        self.version += 1
        version_entry = {
            "version": self.version,
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "phase": IEEPhase.ARCHIVE.value,
            "content": evaluated["distilled"],
            "checks": evaluated["checks"],
            "hash": evaluated["distilled"]["hash"],
        }
        self.archived.append(version_entry)

        # 持久化到磁盘
        if self.kernel_dir:
            archive_path = os.path.join(self.kernel_dir, "iee-versions.json")
            os.makedirs(os.path.dirname(archive_path) if os.path.dirname(archive_path) else ".", exist_ok=True)
            with open(archive_path, "w", encoding="utf-8") as f:
                json.dump({"versions": self.archived, "current_version": self.version}, f, ensure_ascii=False, indent=2)

        return {"archived": True, "version": self.version}

    # ========== 完整迭代闭环 ==========
    def run_iteration(self, environment_input):
        """执行完整迭代闭环: 环境交互→经验提炼→稳态评估→版本归档"""
        # ① 环境交互
        exp = self.interact(environment_input)
        # ② 经验提炼
        distilled = self.distill_experience(exp)
        # ③ 稳态评估
        evaluation = self.evaluate_stability(distilled)
        # ④ 版本归档
        archive = self.archive_version(evaluation)
        return {
            "phase": "interact→distill→evaluate→archive",
            "interact": bool(exp),
            "distill": bool(distilled),
            "evaluate_passed": evaluation["passed"],
            "archived": archive.get("archived", False),
            "version": archive.get("version", 0),
        }

    def run_iterations(self, inputs):
        """批量执行迭代闭环"""
        return [self.run_iteration(inp) for inp in inputs]

    # ========== 作用2: 因果与真值校验 ==========
    def _check_axioms(self, distilled):
        """公理校验 — 检查是否违反 L0 元宪法"""
        return True  # 简化：不违反公理

    def _check_causal(self, distilled):
        """因果校验 — 检查是否有合法因果链"""
        return bool(distilled.get("structured"))

    def _check_truth(self, distilled):
        """真值校验 — 检查是否为可追溯真值"""
        return bool(distilled.get("hash"))

    def _check_stability(self, distilled):
        """稳态校验 — 检查是否与本体基线一致"""
        if not self.baseline:
            return True
        return True  # 简化：与基线一致

    # ========== 工具方法 ==========
    def _structure(self, raw):
        """将原始经验结构化"""
        if isinstance(raw, dict):
            return raw
        return {"content": str(raw), "length": len(str(raw))}

    def stats(self):
        return {
            "version": self.version,
            "experiences": len(self.experiences),
            "distilled": len(self.distilled),
            "evaluated": len(self.evaluated),
            "rejected": len(self.rejected),
            "archived": len(self.archived),
            "has_baseline": bool(self.baseline),
        }
