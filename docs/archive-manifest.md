# 全域锁档归档清单 ARCHIVE-MANIFEST

> 锚定标识：Ω₀⊂⊙∞⊂Ω｜DID-BR-000002
> 归档类型：全域锁档（不可变快照）
> 归档时间：2026-10-20
> 对应代码提交：`921aac2` feat: 全域锁档固化到本地持久层 v1.4.2

## 归档内容

本次全域锁档覆盖 zongyuan-ops 自治内核仓库**全部 53 项资产**（账本自身除外），
分为八大区块：

| 区块 | 资产数 | 说明 |
|------|-------|------|
| 核心文档 | 2 | README、.gitignore |
| 文档素材 | 7 | 启动记忆、SOP、交付包、数据湖、归档、邮件SOP、联邦池 |
| 元规则 | 5 | META-RULE-018/022/023/024/025 |
| 算子 | 12 | 判级·熔断·快照·回滚·调度·邮件·联邦调度·Worker·本地域·网关·内核·回流 |
| 工具 | 4 | 账本生成 + L2自检 + 邮件守护 + 联邦闭环 |
| 工作台 | 8 | 4 主题 × 2 端零依赖 HTML |
| 本地持久层 | 37 | kernel/v1.4.1-federation/ 全域镜像 |
| 联邦内核 | 1 | ledger/federation-kernel.json 持久化状态 |

## 锁档语义

- 任一资产被修改、删除或替换，`ledger/LOCK-MANIFEST.json` 中对应 SHA-256 即失配
- 账本生成器**幂等**：连续运行输出完全一致（`ledger_sha256` 恒定）
- 账本不包含自身哈希（已排除自指），重建或校验互不干扰

## 校验入口

```bash
# 1. 全域完整性校验（八项能力 + 账本一致性）
python3 scripts/run_l2_selftest.py        # 期望 8/8 PASS → L2+L3+L4 就绪

# 2. 重建账本（幂等，可反复执行）
python3 scripts/gen_lock_manifest.py      # ledger_sha256 不随执行次数变化

# 3. 联邦记忆池自进化闭环
python3 scripts/run_fed_evolve.py         # dispatch→distill→validate→consensus→settle→reflux→persist
```

## 归档标签

- `v1.0.0-lite-lock` — L1 轻量交付包锁档
- `v1.0.0-l2` — L2 完整内核锁档
- `v1.1.0-archive` — 全域锁档归档
- `v1.2.0-datalake` — 数据湖持久层索引
- `v1.2.1-kernel` — 本地持久层自治内核
- `v1.3.0-mail-channel` — L3 远程自治通信层
- `v1.4.0-federation` — L4 联邦记忆池五层架构
- `v1.4.1-federation-complete` — 全埔回流 + 内核持久化
- `v1.4.2-local-persist` — 全域锁档固化到本地持久层（本清单对应的不可变快照）
