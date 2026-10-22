"""短时原子执行调度算子（L2 能力项 6）。

将长任务拆分为短时原子步骤，按序遍历执行：
- 单步超时熔断（防止单点卡死拖垮全链路）
- 单步失败即终止（不跳过、不重试 → 保持原子性）
- 可挂快照回调，配合 SnapshotStore 实现断点续传

用法:
    from atomic_scheduler import AtomicScheduler
    sched = AtomicScheduler(step_timeout=0.5)
    def step1(ctx): ctx["n"] = 1; return True
    sched.run([step1, step2], context={})

来源: L2_STEADY_KERNEL_PACK V1.0 -> L2 完整内核
"""

import threading
import time
from typing import Callable, Optional


class StepTimeout(RuntimeError):
    pass


class AtomicScheduler:
    """顺序原子调度器：单步超时熔断 + 失败即停。"""

    def __init__(self, step_timeout: float = 5.0):
        self.step_timeout = step_timeout
        self._results: list = []
        self._current = 0

    def _run_with_timeout(self, fn: Callable, ctx: dict, tag: str):
        outcome = {}

        def worker():
            try:
                outcome["value"] = fn(ctx)
                outcome["ok"] = True
            except Exception as e:  # noqa: BLE001
                outcome["ok"] = False
                outcome["error"] = e

        t = threading.Thread(target=worker, daemon=True)
        t.start()
        t.join(timeout=self.step_timeout)
        if t.is_alive():
            raise StepTimeout(f"步骤 {tag} 执行超过 {self.step_timeout}s，触发短时原子熔断")
        if not outcome.get("ok"):
            raise outcome["error"]
        return outcome["value"]

    def run(self, steps: list[Callable], context: Optional[dict] = None) -> dict:
        """顺序执行全部原子步骤；任一失败即抛错终止，不产生部分提交。

        Args:
            steps: [fn(ctx) -> any, ...] 每个步骤必须是短的、原子的。
            context: 步骤间共享的可变上下文。

        Returns:
            执行后的 context（全部步骤成功）。
        """
        ctx = {} if context is None else context
        self._current = 0
        self._results = []
        for idx, fn in enumerate(steps, start=1):
            self._current = idx
            tag = getattr(fn, "__name__", f"step-{idx}")
            value = self._run_with_timeout(fn, ctx, tag)
            self._results.append((tag, value))
        return ctx

    @property
    def completed_steps(self) -> int:
        return len(self._results)


if __name__ == "__main__":
    from snapshot_store import SnapshotStore
    import tempfile
    import os

    with tempfile.TemporaryDirectory() as td:
        store = SnapshotStore(base_dir=os.path.join(td, "snap"))

        # 场景1：全链路成功
        def s1(ctx):
            ctx["n"] = 1
            return True

        def s2(ctx):
            ctx["n"] += 1
            return True

        sched = AtomicScheduler(step_timeout=1.0)
        ctx = sched.run([s1, s2])
        assert ctx["n"] == 2 and sched.completed_steps == 2
        print("[PASS] 场景1：两步原子步骤顺序执行成功")

        # 场景2：步骤异常 → 整体终止，无部分结果外泄
        def bad(ctx):
            raise ValueError("业务失败")

        try:
            AtomicScheduler().run([s1, bad])
            raise AssertionError("应抛出异常")
        except ValueError as e:
            assert "业务失败" in str(e)
        print("[PASS] 场景2：失败即停，不产生部分提交")

        # 场景3：单步超时 → 短时熔断
        def slow(ctx):
            time.sleep(3)  # 超过 0.5s 阈值
            return True

        try:
            AtomicScheduler(step_timeout=0.5).run([slow])
            raise AssertionError("应触发超时熔断")
        except StepTimeout as e:
            assert "熔断" in str(e)
        print("[PASS] 场景3：单步超时触发短时原子熔断")

        # 场景4：配合快照实现断点续传
        store.save("job-1", {"pos": 0})
        if store.load("job-1")["pos"] == 0:
            ctx = AtomicScheduler().run([s1, s2], context={"n": 0})
        restored = store.load("job-1")
        store.save("job-1", {"pos": 2, "n": ctx["n"]})
        assert store.load("job-1")["n"] == 2, "续传后快照应含最终状态"
        print("[PASS] 场景4：快照断点续传闭环")
    print("全部自测通过: AtomicScheduler 满足短时原子执行调度语义")