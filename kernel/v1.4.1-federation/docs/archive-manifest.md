# 全域锁档归档清单 ARCHIVE-MANIFEST

> 锚定标识：Ω₀⊂⊙∞⊂Ω｜DID-BR-000002
> 归档类型：全域锁档（不可变快照）
> 归档时间：2026-10-19
> 对应代码提交：`fd2a7b9` chore: 账本 v1.1 移除自指 git_hash 字段

## 归档内容

本次全域锁档覆盖 zongyuan-ops 自治内核仓库**全部 22 项资产**（账本自身除外），
分为六大区块：

| 区块 | 资产数 | 说明 |
|------|-------|------|
| 核心文档 | 2 | README、部署指引 |
| 文档素材 | 2 | 启动记忆、配套 SOP |
| 元规则 | 3 | META-RULE-018/022/023 |
| 算子 | 5 | check_kernel_level / loop_breaker / snapshot_store / atomic_rollback / atomic_scheduler |
| 工具 | 2 | gen_lock_manifest / run_l2_selftest |
| 工作台 | 8 | 4 主题 × 2 端零依赖 HTML |
| 工程配置 | 1 | .gitignore |

## 锁档语义

- 任一资产被修改、删除或替换，`ledger/LOCK-MANIFEST.json` 中对应 SHA-256 即失配
- 账本生成器**幂等**：连续运行输出完全一致（`ledger_sha256` 恒定）
- 账本不包含自身哈希（已排除自指），重建或校验互不干扰

## 校验入口

```bash
# 1. 全域完整性校验（六项能力 + 账本一致性）
python3 scripts/run_l2_selftest.py        # 期望 6/6 PASS → L2 就绪

# 2. 重建账本（幂等，可反复执行）
python3 scripts/gen_lock_manifest.py      # ledger_sha256 不随执行次数变化
```

## 归档标签

- `v1.0.0-lite-lock` — L1 轻量交付包锁档
- `v1.0.0-l2` — L2 完整内核锁档
- `v1.1.0-archive` — 全域锁档归档（本清单对应的不可变快照）