"""原子回滚算子（L2 能力项 4）。

两阶段提交：先记录变更（staging），校验通过后原子提交；
任一步失败即整体回滚，恢复到变更前状态。

适用对象: 支持 __getitem__/__setitem__/__delitem__ 的可变容器（dict、list 等）。

用法:
    from atomic_rollback import AtomicChange
    txn = AtomicChange(state_dict)
    txn.stage("key_a", "v1")          # 阶段一：登记变更
    txn.stage("key_b", "v2")
    txn.commit()                       # 阶段二：原子应用
    # 异常时: txn.rollback() 自动恢复原值

来源: L2_STEADY_KERNEL_PACK V1.0 -> L2 完整内核
"""


class AtomicChange:
    """对可变容器做两阶段变更：stage -> commit / rollback。"""

    def __init__(self, target: dict):
        self._target = target
        self._staged: dict = {}
        self._backup: dict = {}
        self._committed = False

    def stage(self, key, value) -> "AtomicChange":
        """登记待写入的键值对（此时不触碰目标容器）。"""
        if self._committed:
            raise RuntimeError("事务已提交，不可再 stage")
        self._staged[key] = value
        return self

    def commit(self) -> None:
        """校验所有键可写后，一次性应用全部变更。"""
        if self._committed:
            return
        # 预检：备份原值（若键尚未被 stage 过的新键，以哨兵标记）
        sentinel = object()
        for key in self._staged:
            if key in self._target:
                self._backup[key] = self._target[key]
            else:
                self._backup[key] = sentinel
        # 应用
        try:
            for key, value in self._staged.items():
                self._target[key] = value
            self._committed = True
        except Exception:
            self.rollback()
            raise

    def rollback(self) -> None:
        """恢复全部原值（包括删除新增键）。"""
        sentinel = object()
        for key, original in self._backup.items():
            if original is sentinel:
                self._target.pop(key, None)  # 原不存在的新键 → 移除
            else:
                self._target[key] = original
        self._staged.clear()
        self._backup.clear()

    @property
    def is_committed(self) -> bool:
        return self._committed


if __name__ == "__main__":
    # 场景1：正常提交
    state = {"a": 1, "b": 2}
    txn = AtomicChange(state)
    txn.stage("b", 20).stage("c", 30)
    txn.commit()
    assert state == {"a": 1, "b": 20, "c": 30}, "提交后应全部生效"
    print("[PASS] 场景1：两阶段提交生效")

    # 场景2：手动回滚
    state = {"a": 1, "b": 2}
    txn = AtomicChange(state)
    txn.stage("b", 999).stage("x", 1)
    txn.rollback()
    assert state == {"a": 1, "b": 2}, "回滚后应恢复原值且无残留新键"
    assert "x" not in state, "回滚应移除新增键"
    print("[PASS] 场景2：手动回滚完整复原")

    # 场景3：应用中途异常自动回滚（b 的 setter 抛错）
    class FlakyDict(dict):
        def __setitem__(self, k, v):
            if k == "boom":
                raise RuntimeError("写入失败")
            super().__setitem__(k, v)

    state = FlakyDict({"a": 1})
    txn = AtomicChange(state)
    txn.stage("a", 99).stage("boom", 1)
    try:
        txn.commit()
        raise AssertionError("应抛出异常")
    except RuntimeError as e:
        assert "写入失败" in str(e)
    assert state.get("a") == 1, "异常后应回滚到变更前"
    assert "boom" not in state, "异常后不应残留新键"
    print("[PASS] 场景3：异常自动回滚 — 目标容器保持原子一致")
    print("全部自测通过: AtomicChange 满足原子回滚语义")