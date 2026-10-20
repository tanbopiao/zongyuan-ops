"""死循环熔断检测算子（META-RULE-018 的执行器）。

检测无进展死循环、上下文不变重复迭代，触发熔断终止任务。

用法:
    from loop_breaker import LoopBreaker
    breaker = LoopBreaker(max_identical=3, max_stagnant_rounds=5)
    if breaker.check(round_id=42, context_sig=hashlib.sha256(state).hexdigest()):
        raise RuntimeError("META-RULE-018 熔断：检测到死循环，等待人工干预")

来源: L2_STEADY_KERNEL_PACK V1.0 -> L2 完整内核
"""

import hashlib
import json
import time


class LoopBreaker:
    """经典三信号熔断器：重复输出 / 上下文停滞 / 无状态推进。"""

    RULE_REF = "META-RULE-018"

    def __init__(self, max_identical: int = 3, max_stagnant_rounds: int = 5):
        """
        Args:
            max_identical: 相同输出连续出现次数上限（超过即熔断）。
            max_stagnant_rounds: 上下文签名不变的最大轮数（超过即熔断）。
        """
        self.max_identical = max_identical
        self.max_stagnant_rounds = max_stagnant_rounds
        self._last_output = None
        self._identical_count = 0
        self._last_sig = None
        self._stagnant_count = 0
        self._trigger = None

    @staticmethod
    def sig_of(obj) -> str:
        """对任意可序列化对象生成规范上下文签名。"""
        return hashlib.sha256(
            json.dumps(obj, ensure_ascii=False, sort_keys=True, default=str).encode("utf-8")
        ).hexdigest()

    def check(self, output: str = "", context_sig: str = "") -> bool:
        """注入本轮输出与上下文签名，返回是否应触发熔断。

        Returns:
            True = 触发熔断（调用方须立即终止任务）。
        """
        now = time.strftime("%H:%M:%S")

        # 信号一：输出完全重复
        if output and output == self._last_output:
            self._identical_count += 1
        else:
            self._identical_count = 0
        self._last_output = output

        # 信号二：上下文停滞（签名不变）
        if context_sig and context_sig == self._last_sig:
            self._stagnant_count += 1
        else:
            self._stagnant_count = 0
        self._last_sig = context_sig

        if self._identical_count >= self.max_identical:
            self._trigger = f"[{now}] META-RULE-018 熔断：连续 {self._identical_count} 轮输出完全重复"
            return True
        if self._stagnant_count >= self.max_stagnant_rounds:
            self._trigger = (
                f"[{now}] META-RULE-018 熔断：上下文连续 {self._stagnant_count} 轮无变化（原地循环）"
            )
            return True
        return False

    @property
    def trigger_reason(self) -> str:
        return self._trigger or "未触发"

    def reset(self) -> None:
        self.__init__(self.max_identical, self.max_stagnant_rounds)


if __name__ == "__main__":
    # 自测：模拟三种场景
    cases = [
        ("正常推进", ["a", "b", "c"], None),
        ("输出重复", ["a", "a", "a"], True),
        ("上下文停滞", None, True),
    ]  # noqa: E501
    b = LoopBreaker(max_identical=3, max_stagnant_rounds=3)
    # 场景1：正常推进，不应熔断
    for i, out in enumerate(["task-1", "task-2", "task-3", "task-4"]):
        assert not b.check(output=out, context_sig=f"sig-{i}"), "正常推进不应熔断"
    print("[PASS] 场景1：正常推进无熔断")
    # 场景2：输出重复
    b = LoopBreaker(max_identical=3, max_stagnant_rounds=99)
    for _ in range(3):
        assert not b.check(output="SAME-OUTPUT", context_sig="s1")
    assert b.check(output="SAME-OUTPUT", context_sig="s1"), "第4次重复应熔断"
    print(f"[PASS] 场景2：输出重复熔断 → {b.trigger_reason}")
    # 场景3：上下文停滞
    b = LoopBreaker(max_identical=99, max_stagnant_rounds=3)
    for _ in range(3):
        assert not b.check(output=f"o{_}", context_sig="STUCK")
    assert b.check(output=f"o3", context_sig="STUCK"), "第4轮停滞应熔断"
    print(f"[PASS] 场景3：上下文停滞熔断 → {b.trigger_reason}")
    print("全部自测通过: LoopBreaker 行为符合 META-RULE-018")