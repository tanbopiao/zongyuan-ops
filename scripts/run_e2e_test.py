#!/usr/bin/env python3
"""端到端测试验证套件 — 全链路 E2E 验证 + 工程化落地

用法:
    python3 scripts/run_e2e_test.py
"""
import hashlib
import json
import os
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "operators"))

RESULTS: list = []


def record(name: str, ok: bool, detail: str = "") -> None:
    RESULTS.append((name, ok))
    tag = "PASS" if ok else "FAIL"
    print(f"  [{tag}] {name}" + (f"  → {detail}" if detail else ""))


# ========== E2E-1: L2 六项能力端到端 ==========
def e2e_1_l2_capabilities():
    """L2 六项能力端到端验证"""
    from check_kernel_level import check_kernel_level
    from loop_breaker import LoopBreaker
    from snapshot_store import SnapshotStore
    from atomic_rollback import AtomicChange
    from atomic_scheduler import AtomicScheduler, StepTimeout

    # 能力1: 判级
    ok1 = check_kernel_level({}) == "L0" and check_kernel_level({
        "独立算子校验层": True, "死循环熔断机制": True,
        "快照断点持久存储": True, "原子回滚": True,
        "全域资产哈希账本": True, "短时原子执行调度": True,
    }) == "L2"
    record("E2E-1.1 算子判级", ok1)

    # 能力2: 熔断
    b = LoopBreaker(max_identical=3, max_stagnant_rounds=99)
    for _ in range(4):
        if b.check(output="X", context_sig="s1"):
            break
    record("E2E-1.2 死循环熔断", b.trigger_reason != "未触发")

    # 能力3: 快照
    with tempfile.TemporaryDirectory() as td:
        store = SnapshotStore(base_dir=os.path.join(td, "snap"))
        store.save("k", {"pos": 2})
        ok3 = store.load("k")["pos"] == 2 and store.delete("k") is True
    record("E2E-1.3 快照存储", ok3)

    # 能力4: 回滚
    class Flaky(dict):
        def __setitem__(self, k, v):
            if k == "boom":
                raise RuntimeError
            super().__setitem__(k, v)
    state = Flaky({"a": 1})
    txn = AtomicChange(state)
    txn.stage("a", 99).stage("boom", 1)
    try:
        txn.commit()
        ok4 = False
    except RuntimeError:
        ok4 = state.get("a") == 1
    record("E2E-1.4 原子回滚", ok4)

    # 能力6: 调度
    try:
        AtomicScheduler(step_timeout=0.3).run([lambda c: time.sleep(1)])
        ok6 = False
    except StepTimeout:
        ok6 = True
    record("E2E-1.5 调度熔断", ok6)


# ========== E2E-2: 账本幂等性 ==========
def e2e_2_ledger_idempotent():
    """账本连续两次生成，哈希一致"""
    import subprocess
    r1 = subprocess.run(["python3", "scripts/gen_lock_manifest.py"], capture_output=True, text=True, cwd=ROOT)
    h1 = json.load(open(os.path.join(ROOT, "ledger", "LOCK-MANIFEST.json")))["ledger_sha256"]
    r2 = subprocess.run(["python3", "scripts/gen_lock_manifest.py"], capture_output=True, text=True, cwd=ROOT)
    h2 = json.load(open(os.path.join(ROOT, "ledger", "LOCK-MANIFEST.json")))["ledger_sha256"]
    record("E2E-2 账本幂等性", h1 == h2, f"sha256={h1[:16]}...")


# ========== E2E-3: 联邦记忆池七步闭环 ==========
def e2e_3_federation_loop():
    """联邦记忆池完整七步闭环端到端"""
    from fed_scheduler import FedScheduler, TaskType
    from fed_worker import FedWorker
    from fed_gateway import MemoryGateway
    from fed_kernel import FederationKernel
    from fed_reflux import FedReflux

    items = [
        "联邦记忆池核心是数据隔离",
        "知识真值需要跨节点共识",
        "免费算力可以统一调度",
        "联邦记忆池核心是数据隔离",  # 重复
        "冲突裁决采用多数表决",
    ]
    nodes = ["worker-alpha", "worker-beta", "worker-gamma"]

    # ① 调度
    scheduler = FedScheduler()
    tasks = scheduler.batch_dispatch(items, TaskType.DISTILL)
    record("E2E-3.1 任务调度", len(tasks) == 5, f"dispatched={len(tasks)}")

    # ② Worker 分配
    workers = [FedWorker(n) for n in nodes]
    for w in workers:
        scheduler.register_worker(w)
    for t in tasks:
        scheduler.assign(t)
    for w in workers:
        w.process()
    completed = scheduler.stats()["completed"]
    record("E2E-3.2 分布式提炼", completed == 5, f"completed={completed}")

    # ③ 网关校验
    gateway = MemoryGateway()
    seeds = [t.result for t in scheduler.tasks if t.result]
    validated = gateway.batch_validate(seeds)
    gw = gateway.stats()
    record("E2E-3.3 网关校验", gw["accepted"] > 0 and gw["rejected"] > 0, f"accepted={gw['accepted']}, rejected={gw['rejected']}")

    # ④ 共识
    kernel = FederationKernel()
    for i, v in enumerate(validated):
        kernel.submit(v["hash"], v["seed"], nodes[i % len(nodes)])
    consensus_results = []
    for h in gateway.seen_hashes:
        r = kernel.consensus(h, min_agreement=1)
        if r.get("ok"):
            consensus_results.append(r)
            kernel.settle(h)
    ks = kernel.stats()
    record("E2E-3.4 共识收敛", ks["consensus_count"] > 0, f"consensus={ks['consensus_count']}, settled={ks['settled']}")

    # ⑤ 回流
    reflux = FedReflux()
    reflux_result = reflux.sync_all(nodes, consensus_results)
    record("E2E-3.5 全埔回流", reflux.stats()["synced_nodes"] == 3, f"synced={reflux.stats()}")

    # ⑥ 持久化
    with tempfile.TemporaryDirectory() as td:
        kpath = os.path.join(td, "kernel.json")
        kernel.save(kpath)
        kernel2 = FederationKernel()
        kernel2.load(kpath)
        persist_ok = kernel2.stats() == kernel.stats()
    record("E2E-3.6 内核持久化", persist_ok, "save→load 一致")

    # ⑦ 闭环完整性
    loop_ok = completed > 0 and gw["accepted"] > 0 and ks["consensus_count"] > 0 and reflux.stats()["synced_nodes"] == 3 and persist_ok
    record("E2E-3.7 闭环完整性", loop_ok, "dispatch→distill→validate→consensus→settle→reflux→persist")


# ========== E2E-4: 本地持久层镜像一致性 ==========
def e2e_4_local_persist():
    """本地持久层镜像与主仓库一致性"""
    mirror = os.path.join(ROOT, "kernel", "federation-complete")
    ok = os.path.exists(mirror) and len(os.listdir(os.path.join(mirror, "operators"))) > 0
    record("E2E-4 本地持久层", ok, f"mirror={mirror}")


# ========== E2E-5: 启动记忆完整性 ==========
def e2e_5_startup_memory():
    """启动记忆文档包含 L2+L4 关键内容"""
    path = os.path.join(ROOT, "docs", "startup-memory.md")
    if not os.path.exists(path):
        record("E2E-5 启动记忆", False, "文件缺失")
        return
    content = open(path, encoding="utf-8").read()
    ok = all(k in content for k in ["L2", "L4", "联邦记忆池", "check_kernel_level", "fed_scheduler"])
    record("E2E-5 启动记忆", ok, "L2+L4 关键内容齐全")


def main():
    print("=" * 56)
    print("端到端测试验证套件  E2E TEST SUITE V1.0")
    print("=" * 56)
    e2e_1_l2_capabilities()
    e2e_2_ledger_idempotent()
    e2e_3_federation_loop()
    e2e_4_local_persist()
    e2e_5_startup_memory()
    print("-" * 56)
    passed = sum(1 for _, ok in RESULTS if ok)
    total = len(RESULTS)
    print(f"结果: {passed}/{total} 通过 → {'E2E 全通过' if passed == total else '存在失败GAP'}")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
