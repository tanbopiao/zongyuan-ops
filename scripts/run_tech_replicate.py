#!/usr/bin/env python3
"""通用技术轻量复刻 · 全自动八阶段流水线
搜索→拆解→复刻→轻量化→白皮书→推送→部署→纳入联邦内核

用法:
    python3 scripts/run_tech_replicate.py                # 默认示例
    python3 scripts/run_tech_replicate.py --selftest     # 自检模式
"""
import argparse
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "operators"))

from tech_searcher import TechSearcher  # noqa: E402
from tech_disassembler import TechDisassembler  # noqa: E402
from tech_replicator import TechReplicator  # noqa: E402
from tech_lightweight import TechLightweight  # noqa: E402
from tech_pipeline import TechWhitepaper, TechPublisher, TechDeployer  # noqa: E402


def run_pipeline(query, platforms=None, kernel_dir=None):
    """执行完整八阶段流水线"""
    kernel_dir = kernel_dir or os.path.join(ROOT, "kernel")

    # ① 全自动搜索
    searcher = TechSearcher()
    search_result = searcher.search(query, platforms)

    # ② 全自动拆解
    disassembler = TechDisassembler()
    components_list = disassembler.batch_disassemble(search_result["items"])

    # ③ 全自动复刻
    replicator = TechReplicator()
    replicated_list = replicator.batch_replicate(components_list)

    # ④ 全自动轻量化
    lightweight = TechLightweight()
    lightweighted_list = [lightweight.lightweight(r) for r in replicated_list]

    # ⑤ 全自动白皮书
    whitepaper_gen = TechWhitepaper()
    papers = [whitepaper_gen.generate(lw) for lw in lightweighted_list]

    # ⑥ 全自动推送
    publisher = TechPublisher()
    publish_results = [publisher.publish(p, lw) for p, lw in zip(papers, lightweighted_list)]

    # ⑦ 全自动部署
    deployer = TechDeployer(kernel_dir=kernel_dir)
    deploy_results = [deployer.deploy(lw, p) for lw, p in zip(lightweighted_list, papers)]

    # ⑧ 纳入联邦内核（作为新 TaskType 概念性标记）
    fed_integration = {
        "task_type": "REPLICATE",
        "query": query,
        "items": len(search_result["items"]),
        "deployed": len(deploy_results),
        "timestamp": __import__("time").strftime("%Y-%m-%dT%H:%M:%S%z"),
    }

    return {
        "search": searcher.stats(),
        "disassemble": disassembler.stats(),
        "replicate": replicator.stats(),
        "lightweight": lightweight.stats(),
        "whitepaper": whitepaper_gen.stats(),
        "publish": publisher.stats(),
        "deploy": deployer.stats(),
        "fed_integration": fed_integration,
        "pipeline": "search→disassemble→replicate→lightweight→whitepaper→publish→deploy→integrate",
    }


def main():
    parser = argparse.ArgumentParser(description="通用技术轻量复刻流水线")
    parser.add_argument("--selftest", action="store_true", help="自检模式")
    parser.add_argument("--query", default="federation-memory", help="搜索关键词")
    args = parser.parse_args()

    print("=" * 56)
    print("通用技术轻量复刻全能架构  TECH_REPLICATE_PIPELINE V1.0")
    print("=" * 56)

    result = run_pipeline(args.query)
    print(json.dumps(result, indent=2, ensure_ascii=False))

    ok = all([
        result["search"]["total_items"] > 0,
        result["disassemble"]["total_disassembled"] > 0,
        result["replicate"]["total_replicated"] > 0,
        result["lightweight"]["total_lightweighted"] > 0,
        result["whitepaper"]["total_papers"] > 0,
        result["publish"]["total_published"] > 0,
        result["deploy"]["total_deployed"] > 0,
    ])
    print(f"\n结果: {'PASS' if ok else 'FAIL'} — 八阶段流水线 {'完整' if ok else '断裂'}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
