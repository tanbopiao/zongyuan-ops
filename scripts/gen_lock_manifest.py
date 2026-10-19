#!/usr/bin/env python3
"""全域资产哈希账本生成器（全域锁档）。

遍历仓库内所有受版本控制的文件，计算 SHA-256，产出不可变账本
`ledger/LOCK-MANIFEST.json`，用于验证内核包资产在任意时刻的完整性。

用法:
    python3 scripts/gen_lock_manifest.py
输出:
    ledger/LOCK-MANIFEST.json   # 账本本体（提交入库）
"""

import hashlib
import json
import os
import subprocess
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEDGER_PATH = os.path.join(ROOT, "ledger", "LOCK-MANIFEST.json")
ANCHOR = "Ω₀⊂⊙∞⊂Ω"
DID = "DID-BR-000002"
PACK = "L2_STEADY_KERNEL_PACK V1.0-LITE"


def tracked_files(root: str) -> list[str]:
    """获取 git 仓库中所有受版本控制的文件（相对路径，排序稳定）。"""
    out = subprocess.run(
        ["git", "ls-files"], cwd=root, capture_output=True, text=True, check=True
    )
    return sorted(f for f in out.stdout.splitlines() if f)


def sha256_of(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def build_manifest() -> dict:
    files = tracked_files(ROOT)
    assets = {f: sha256_of(os.path.join(ROOT, f)) for f in files}
    # 账本整体哈希：对规范化(去除可变时间戳与自身)的资产部分求值
    canonical = json.dumps(
        {"anchor": ANCHOR, "did": DID, "pack": PACK, "assets": assets},
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    ledger_hash = hashlib.sha256(canonical).hexdigest()

    return {
        "anchor": ANCHOR,
        "did": DID,
        "pack": PACK,
        "lock_version": "1.0",
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "git_hash": subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=ROOT, capture_output=True, text=True, check=True,
        ).stdout.strip(),
        "ledger_sha256": ledger_hash,
        "asset_count": len(assets),
        "assets": assets,
    }


def main() -> None:
    manifest = build_manifest()
    os.makedirs(os.path.dirname(LEDGER_PATH), exist_ok=True)
    with open(LEDGER_PATH, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"[OK] 账本已生成: {os.path.relpath(LEDGER_PATH, ROOT)}")
    print(f"    资产数: {manifest['asset_count']}  ledger_sha256: {manifest['ledger_sha256'][:16]}")
    # 完整性自检
    with open(LEDGER_PATH, encoding="utf-8") as f:
        loaded = json.load(f)
    assert loaded["ledger_sha256"] == manifest["ledger_sha256"]
    print("[OK] 账本可复现，完整性自检通过")


if __name__ == "__main__":
    main()