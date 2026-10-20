#!/usr/bin/env python3
"""联邦记忆池 · 完整自进化工作闭环
任务下发 → 分布式提炼 → 真值上报 → 内核共识收敛 → 全域能力回流

用法:
    python3 scripts/run_fed_evolve.py                # 默认示例
    python3 scripts/run_fed_evolve.py --selftest     # 自检模式
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "operators"))
from fed_scheduler import FedScheduler, TaskType  # noqa: E402
from fed_worker import FedWorker  # noqa: E402
from fed_gateway import MemoryGateway  # noqa: E402
from fed_kernel import FederationKernel  # noqa: E402
from fed_reflux import FedReflux  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run_evolution(items, node_names=None, task_type=TaskType.DISTILL):
    """执行完整自进化闭环，返回全链路统计。"""
    node_names = node_names or ["worker-alpha", "worker-beta", "worker-gamma"]

    # ① 任务调度层
    scheduler = FedScheduler()
    tasks = scheduler.batch_dispatch(items, task_type)

    # ② 分布式 Worker 层
    workers = [FedWorker(name) for name in node_names]
    for w in workers:
        scheduler.register_worker(w)
    for task in tasks:
        scheduler.assign(task)

    # ③ 本地分布式提炼（数据不出域）
    for w in workers:
        w.process()

    # ④ 记忆网关校验
    gateway = MemoryGateway()
    seeds = [t.result for t in scheduler.tasks if t.result]
    validated = gateway.batch_validate(seeds)

    # ⑤ 联邦记忆内核共识
    kernel = FederationKernel()
    for i, v in enumerate(validated):
        node = node_names[i % len(node_names)]
        kernel.submit(v["hash"], v["seed"], node)

    consensus_results = []
    for h in gateway.seen_hashes:
        r = kernel.consensus(h, min_agreement=1)
        if r.get("ok"):
            consensus_results.append(r)
            kernel.settle(h)

    # ⑥ 全域能力回流
    reflux = FedReflux()
    reflux_result = reflux.sync_all(node_names, consensus_results)

    # ⑦ 内核持久化
    kernel_path = os.path.join(ROOT, "ledger", "federation-kernel.json")
    kernel.save(kernel_path)

    return {
        "scheduler": scheduler.stats(),
        "gateway": gateway.stats(),
        "kernel": kernel.stats(),
        "consensus_results": len(consensus_results),
        "reflux": reflux.stats(),
        "persisted_to": kernel_path,
        "evolution_loop": "dispatch→distill→validate→consensus→settle→reflux→persist",
    }


def main():
    parser = argparse.ArgumentParser(description="联邦记忆池自进化闭环")
    parser.add_argument("--selftest", action="store_true", help="自检模式")
    args = parser.parse_args()

    print("=" * 56)
    print("联邦记忆池 · 自进化工作闭环  FEDERATION_MEMORY_POOL V1.0")
    print("=" * 56)

    items = [
        "联邦记忆池的核心是原始数据本地隔离",
        "知识真值需要跨节点共识才能固化",
        "免费算力可以统一调度形成合力",
        "联邦记忆池的核心是原始数据本地隔离",
        "冲突裁决采用多数表决机制",
    ]

    result = run_evolution(items)
    print(json.dumps(result, indent=2, ensure_ascii=False))

    ok = result["scheduler"]["completed"] > 0 and result["gateway"]["accepted"] > 0 and result["consensus_results"] > 0
    print(f"\n结果: {'PASS' if ok else 'FAIL'} — 自进化闭环 {'完整' if ok else '断裂'}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
