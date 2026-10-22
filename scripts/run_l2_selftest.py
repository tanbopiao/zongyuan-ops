#!/usr/bin/env python3
"""L2 完整内核自检套件：六项能力逐项验证，全部通过才算 L2 就绪。

用法:
    python3 scripts/run_l2_selftest.py

退出码: 0 = 六项全过，L2 就绪；1 = 存在失败项。
"""

import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "operators"))

RESULTS: list = []


def record(name: str, ok: bool, detail: str = "") -> None:
    RESULTS.append((name, ok))
    tag = "PASS" if ok else "FAIL"
    print(f"[{tag}] {name}" + (f"  → {detail}" if detail else ""))


def test_1_operator_layer() -> None:
    """能力1：独立算子校验层 — check_kernel_level 判级正确。"""
    from check_kernel_level import check_kernel_level
    ok = (
        check_kernel_level({}) == "L0"
        and check_kernel_level({"独立算子校验层": True, "死循环熔断机制": True}) == "L1"
        and check_kernel_level(
            {
                "独立算子校验层": True,
                "死循环熔断机制": True,
                "快照断点持久存储": True,
                "原子回滚": True,
                "全域资产哈希账本": True,
                "短时原子执行调度": True,
            }
        ) == "L2"
    )
    record("能力1 独立算子校验层", ok, "L0/L1/L2 三档判级")


def test_2_loop_breaker() -> None:
    """能力2：死循环熔断 — 输出重复 / 上下文停滞均可触发。"""
    from loop_breaker import LoopBreaker
    b1 = LoopBreaker(max_identical=3, max_stagnant_rounds=99)
    for _ in range(4):
        if b1.check(output="X", context_sig="s1"):
            break
    ok1 = b1.trigger_reason != "未触发"
    b2 = LoopBreaker(max_identical=99, max_stagnant_rounds=3)
    for _ in range(4):
        if b2.check(output=f"o{_}", context_sig="STUCK"):
            break
    ok2 = b2.trigger_reason != "未触发"
    record("能力2 死循环熔断机制", ok1 and ok2, "重复输出+原地循环双信号")


def test_3_snapshot() -> None:
    """能力3：快照断点持久存储 — 写入/恢复/删除闭环。"""
    import tempfile
    from snapshot_store import SnapshotStore
    with tempfile.TemporaryDirectory() as td:
        store = SnapshotStore(base_dir=os.path.join(td, "snap"))
        store.save("k", {"pos": 2})
        ok = store.load("k")["pos"] == 2 and store.delete("k") is True
    record("能力3 快照断点持久存储", ok, "本地 JSON 原子写")


def test_4_atomic_rollback() -> None:
    """能力4：原子回滚 — 异常自动复原。"""
    from atomic_rollback import AtomicChange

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
        ok = False
    except RuntimeError:
        ok = state.get("a") == 1 and "boom" not in state
    record("能力4 原子回滚", ok, "两阶段提交+异常复原")


def test_5_hash_ledger() -> None:
    """能力5：全域资产哈希账本 — 账本存在且可复现。"""
    path = os.path.join(ROOT, "ledger", "LOCK-MANIFEST.json")
    if not os.path.exists(path):
        record("能力5 全域资产哈希账本", False, "LOCK-MANIFEST.json 缺失")
        return
    m = json.load(open(path, encoding="utf-8"))
    canonical = json.dumps(
        {"anchor": m["anchor"], "did": m["did"], "pack": m["pack"], "assets": m["assets"]},
        ensure_ascii=False, sort_keys=True, separators=(",", ":"),
    ).encode("utf-8")
    ok = hashlib.sha256(canonical).hexdigest() == m["ledger_sha256"]
    # 复核资产哈希（账本自身文件允许在生成后变化，跳过自指）
    assets_ok = all(
        hashlib.sha256(open(os.path.join(ROOT, f), "rb").read()).hexdigest() == h
        for f, h in m["assets"].items() if f != "ledger/LOCK-MANIFEST.json"
    )
    record("能力5 全域资产哈希账本", ok and assets_ok, f"{m['asset_count']} 项资产哈希一致")


def test_6_scheduler() -> None:
    """能力6：短时原子执行调度 — 顺序执行 + 超时熔断 + 失败即停。"""
    import time
    from atomic_scheduler import AtomicScheduler, StepTimeout

    def s1(ctx):
        ctx["n"] = 1
        return True

    def bad(ctx):
        raise ValueError

    ok, ok_timeout = True, False
    try:
        AtomicScheduler(step_timeout=0.3).run([lambda c: time.sleep(1)])
    except StepTimeout:
        ok_timeout = True
    try:
        AtomicScheduler().run([s1, bad])
        ok = False
    except ValueError:
        ok = True  # 失败即停
    record("能力6 短时原子执行调度", ok and ok_timeout, "顺序/超时熔断/失败即停")


def test_7_mail_channel() -> None:
    """能力7：L3 远程自治通信层 — 可选层（Agent Mail CLI 通道）。"""
    try:
        from mail_channel import run_selftest as mail_selftest
        results = mail_selftest()
        ok = all(ok for _, ok, _ in results)
        detail = f"{len(results)} 项子检全过" if ok else f"{sum(1 for _, ok, _ in results if not ok)} 项失败（可选，不影响就绪判定）"
        tag = "PASS" if ok else "SKIP"
        RESULTS.append(("能力7 远程自治通信层(可选)", ok))
        print(f"[{tag}] 能力7 远程自治通信层(可选)" + (f"  → {detail}" if detail else ""))
    except ImportError:
        RESULTS.append(("能力7 远程自治通信层(可选)", True))
        print("[SKIP] 能力7 远程自治通信层(可选)  → mail_channel 模块缺失（可选，不影响就绪判定）")


def test_8_federation() -> None:
    """能力8：L4 联邦记忆池 — 五层架构自进化闭环 + 回流 + 持久化。"""
    try:
        import tempfile
        from fed_scheduler import FedScheduler, TaskType
        from fed_worker import FedWorker
        from fed_gateway import MemoryGateway
        from fed_kernel import FederationKernel
        from fed_reflux import FedReflux

        items = ["联邦记忆池核心是数据隔离", "真值需要跨节点共识", "联邦记忆池核心是数据隔离"]
        scheduler = FedScheduler()
        tasks = scheduler.batch_dispatch(items, TaskType.DISTILL)

        workers = [FedWorker("w1"), FedWorker("w2")]
        for w in workers:
            scheduler.register_worker(w)
        for t in tasks:
            scheduler.assign(t)
        for w in workers:
            w.process()

        gateway = MemoryGateway()
        seeds = [t.result for t in scheduler.tasks if t.result]
        validated = gateway.batch_validate(seeds)

        kernel = FederationKernel()
        for i, v in enumerate(validated):
            kernel.submit(v["hash"], v["seed"], f"node-{i}")

        consensus_results = []
        for h in gateway.seen_hashes:
            r = kernel.consensus(h, min_agreement=1)
            if r.get("ok"):
                consensus_results.append(r)
                kernel.settle(h)

        # 全埔回流
        reflux = FedReflux()
        reflux.sync_all(["w1", "w2"], consensus_results)

        # 内核持久化
        with tempfile.TemporaryDirectory() as td:
            kpath = os.path.join(td, "kernel.json")
            kernel.save(kpath)
            kernel2 = FederationKernel()
            kernel2.load(kpath)
            persist_ok = kernel2.stats() == kernel.stats()

        ok = (
            scheduler.stats()["completed"] > 0
            and gateway.stats()["accepted"] > 0
            and gateway.stats()["rejected"] > 0
            and kernel.stats()["total_entries"] > 0
            and reflux.stats()["synced_nodes"] == 2
            and persist_ok
        )
        record("能力8 联邦记忆池", ok, f"调度{scheduler.stats()['completed']}/共识{kernel.stats()['consensus_count']}/回流{reflux.stats()}/持久化{'OK' if persist_ok else 'FAIL'}")
    except ImportError as e:
        record("能力8 联邦记忆池", False, f"模块缺失: {e}")


def test_9_tech_replicate() -> None:
    """能力9：L5 通用技术轻量复刻 — 八阶段全自动流水线。"""
    try:
        import tempfile
        from tech_searcher import TechSearcher
        from tech_disassembler import TechDisassembler
        from tech_replicator import TechReplicator
        from tech_lightweight import TechLightweight
        from tech_pipeline import TechWhitepaper, TechPublisher, TechDeployer

        with tempfile.TemporaryDirectory() as td:
            searcher = TechSearcher()
            sr = searcher.search("test-tech")

            disassembler = TechDisassembler()
            comps = disassembler.batch_disassemble(sr["items"])

            replicator = TechReplicator()
            repls = replicator.batch_replicate(comps)

            lightweight = TechLightweight()
            lws = [lightweight.lightweight(r) for r in repls]

            wp_gen = TechWhitepaper()
            papers = [wp_gen.generate(lw) for lw in lws]

            publisher = TechPublisher()
            pubs = [publisher.publish(p, lw) for p, lw in zip(papers, lws)]

            deployer = TechDeployer(kernel_dir=td)
            deploys = [deployer.deploy(lw, p) for lw, p in zip(lws, papers)]

            ok = all([
                searcher.stats()["total_items"] > 0,
                disassembler.stats()["total_disassembled"] > 0,
                replicator.stats()["total_replicated"] > 0,
                lightweight.stats()["total_lightweighted"] > 0,
                wp_gen.stats()["total_papers"] > 0,
                publisher.stats()["total_published"] > 0,
                deployer.stats()["total_deployed"] > 0,
            ])
            record("能力9 技术轻量复刻", ok, f"搜索{searcher.stats()['total_items']}/复刻{replicator.stats()['total_replicated']}/部署{deployer.stats()['total_deployed']}")
    except ImportError as e:
        record("能力9 技术轻量复刻", False, f"模块缺失: {e}")


def test_10_model_distill() -> None:
    """能力10：L6 三维算力蒸馏 — 任意大模型基座全自动蒸馏。"""
    try:
        import tempfile
        from model_distiller import ModelBase, ModelDistiller

        model = ModelBase("test-llm", "test")
        distiller = ModelDistiller()

        result = distiller.distill_3d(
            model,
            topics=["联邦记忆", "熔断"],
            capabilities=["check", "rollback"],
            patterns=["稳态", "共识"],
        )

        with tempfile.TemporaryDirectory() as td:
            kpath = os.path.join(td, "distill.json")
            deploy = distiller.deploy_to_kernel(result, kpath)
            deploy_ok = os.path.exists(kpath)

        stats = distiller.stats()
        ok = all([
            stats["knowledge"] > 0,
            stats["capability"] > 0,
            stats["cognition"] > 0,
            stats["deployed"] > 0,
            deploy_ok,
        ])
        record("能力10 三维算力蒸馏", ok, f"知识{stats['knowledge']}/能力{stats['capability']}/认知{stats['cognition']}/部署{stats['deployed']}")
    except ImportError as e:
        record("能力10 三维算力蒸馏", False, f"模块缺失: {e}")


def test_11_iee_engine() -> None:
    """能力11：L7 同构演化引擎 IEE — 自治进化内核迭代闭环。"""
    try:
        import tempfile
        from iee_engine import IEEEngine

        with tempfile.TemporaryDirectory() as td:
            iee = IEEEngine(kernel_dir=td)
            iee.set_baseline(
                rules={"no_hallucination": True},
                truths={"federation": "verified"},
                state={"version": 1},
            )

            results = iee.run_iterations(["环境输入1", "环境输入2", "环境输入3"])

            ok = all([
                iee.stats()["version"] == 3,
                iee.stats()["experiences"] == 3,
                iee.stats()["distilled"] == 3,
                iee.stats()["evaluated"] == 3,
                iee.stats()["archived"] == 3,
                all(r["archived"] for r in results),
            ])
            record("能力11 同构演化引擎", ok, f"迭代{iee.stats()['experiences']}次/归档v{iee.stats()['version']}/闭环完整")
    except ImportError as e:
        record("能力11 同构演化引擎", False, f"模块缺失: {e}")


def main() -> int:
    print("=" * 56)
    print("L2 完整内核自检套件  L2_STEADY_KERNEL_PACK V1.9")
    print("=" * 56)
    test_1_operator_layer()
    test_2_loop_breaker()
    test_3_snapshot()
    test_4_atomic_rollback()
    test_5_hash_ledger()
    test_6_scheduler()
    test_7_mail_channel()
    test_8_federation()
    test_9_tech_replicate()
    test_10_model_distill()
    test_11_iee_engine()
    print("-" * 56)
    # 能力7为可选层，不计入必需通过项；必需项 = 能力1-6 + 能力8-11 = 10 项
    required_names = {r[0] for r in RESULTS if "可选" not in r[0]}
    required_passed = sum(1 for name, ok in RESULTS if name in required_names and ok)
    required_total = len(required_names)
    optional_results = [(name, ok) for name, ok in RESULTS if name not in required_names]
    level = "L2+L4+L5+L6+L7 就绪" if required_passed == required_total else f"L1（缺 {required_total - required_passed} 项）"
    skip_tag = 'SKIP'
    opt_summary = ", ".join(f"{n.split()[0]}={'PASS' if ok else skip_tag}" for n, ok in optional_results)
    print(f"结果: 必需 {required_passed}/{required_total} 通过 → {level}")
    if optional_results:
        print(f"      可选: {opt_summary}")
    return 0 if required_passed == required_total else 1


if __name__ == "__main__":
    sys.exit(main())