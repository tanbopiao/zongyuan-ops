#!/usr/bin/env python3
"""三维算力蒸馏流水线 — 任意大模型基座全自动蒸馏 + 部署到记忆内核

用法:
    python3 scripts/run_model_distill.py                # 默认示例
    python3 scripts/run_model_distill.py --selftest     # 自检模式
"""
import argparse
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "operators"))

from model_distiller import ModelBase, ModelDistiller  # noqa: E402


def run_distill(model_name="generic-llm", provider="generic"):
    """执行三维算力蒸馏 + 部署"""
    model = ModelBase(model_name, provider)

    topics = ["联邦记忆池", "死循环熔断", "原子回滚", "哈希账本"]
    capabilities = ["check-level", "loop-break", "snapshot", "rollback"]
    patterns = ["稳态收敛", "公理校验", "共识裁决", "全域回流"]

    distiller = ModelDistiller()
    result = distiller.distill_3d(model, topics, capabilities, patterns)

    kernel_path = os.path.join(ROOT, "ledger", "model-distill-result.json")
    deploy = distiller.deploy_to_kernel(result, kernel_path)

    return {
        "model": result["model"],
        "dimensions": result["dimensions"],
        "total_distilled": result["total_distilled"],
        "deploy": deploy,
        "stats": distiller.stats(),
    }


def main():
    parser = argparse.ArgumentParser(description="三维算力蒸馏流水线")
    parser.add_argument("--selftest", action="store_true", help="自检模式")
    parser.add_argument("--model", default="generic-llm", help="大模型名称")
    parser.add_argument("--provider", default="generic", help="模型提供方")
    args = parser.parse_args()

    print("=" * 56)
    print("三维算力蒸馏机制  MODEL_DISTILL V1.0")
    print("=" * 56)

    result = run_distill(args.model, args.provider)
    print(json.dumps(result, indent=2, ensure_ascii=False))

    ok = result["total_distilled"] > 0 and result["stats"]["deployed"] > 0
    dims = result["dimensions"]
    print(f"\n结果: {'PASS' if ok else 'FAIL'} — 三维蒸馏 {'完整' if ok else '断裂'}")
    print(f"  知识: {dims['知识蒸馏']} | 能力: {dims['能力蒸馏']} | 认知: {dims['认知蒸馏']}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
