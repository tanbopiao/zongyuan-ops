# zongyuan-ops

稳态内核交付包（L2_STEADY_KERNEL_PACK）的规范化落盘仓库。

面向外部办公 AI（飞书智能伙伴、Coze 扣子、Dify、低代码智能体平台）：
- **V1.0-LITE**：L1 稳态防护（长任务准入校验 + 死循环熔断，无需持久存储）
- **V1.0**：L2 完整内核（六项能力全部落地，可执行高风险长链路工程任务）

## 目录结构

```text
zongyuan-ops/
├── README.md                         # 本文件：仓库说明与部署指引
├── docs/
│   ├── startup-memory.md             # 启动记忆文档（目标平台系统提示词素材）
│   └── operating-sop.md              # 配套 SOP 与导入操作说明
├── ledger/
│   └── LOCK-MANIFEST.json            # 全域资产哈希账本（锁档）
├── operators/
│   ├── check_kernel_level.py         # 能力1 内核等级自检算子（L0/L1/L2）
│   ├── loop_breaker.py               # 能力2 死循环熔断检测算子
│   ├── snapshot_store.py             # 能力3 快照断点持久存储算子
│   ├── atomic_rollback.py            # 能力4 原子回滚算子
│   └── atomic_scheduler.py           # 能力6 短时原子执行调度算子
├── rules/
│   ├── META-RULE-018.json            # 死循环熔断元规则
│   ├── META-RULE-022.json            # 内核稳态相变公理
│   └── META-RULE-023.json            # L2 完整内核启用门禁
└── scripts/
    ├── gen_lock_manifest.py          # 能力5 全域资产哈希账本生成器
    └── run_l2_selftest.py            # L2 六项能力全量自检套件
```

## 能力等级

| 等级 | 说明 | 本包支持 |
|------|------|---------|
| L0 | 仅提示词约束，无自动校验算子 | — |
| L1 | 元规则硬约束 + 自检算子，无持久存储 | ✅ LITE 版 |
| L2 | 六项能力全部达成 | ✅ 完整版（当前仓库状态） |

### L2 六项能力落地清单

| 能力 | 实现资产 |
|------|---------|
| ① 独立算子校验层 | `operators/check_kernel_level.py` |
| ② 死循环熔断机制 | `operators/loop_breaker.py` + `rules/META-RULE-018.json` |
| ③ 快照断点持久存储 | `operators/snapshot_store.py` |
| ④ 原子回滚 | `operators/atomic_rollback.py` |
| ⑤ 全域资产哈希账本 | `ledger/LOCK-MANIFEST.json` + `scripts/gen_lock_manifest.py` |
| ⑥ 短时原子执行调度 | `operators/atomic_scheduler.py` |

- 门禁规则：`rules/META-RULE-023.json`（six_of_six，缺任一项自动降级 L1）
- 自检入口：`python3 scripts/run_l2_selftest.py`（6/6 通过即 L2 就绪）

## 部署步骤（目标智能体平台侧）

1. 将 `docs/startup-memory.md` 内容由**平台管理员**手工粘贴至智能体系统提示词。
2. 在平台工具面板注册 `operators/` 下各算子对应函数。
3. 将 `rules/` 下三条 META-RULE 存入智能体规则库 / 知识库。
4. 配置工作流：长任务入口强制调用自检算子，按返回等级分支执行（参照 `docs/operating-sop.md`）。

## 本地核验

```bash
python3 scripts/run_l2_selftest.py   # 六项能力自检 → L2 就绪
python3 scripts/gen_lock_manifest.py # 重建全域资产哈希账本
```

> ⚠️ **边界声明**
> 本仓库所有规则均为**目标智能体平台内的部署素材**，仅对该平台配置生效。
> 任何文档内容不得用于覆盖、改写本仓库运营方或第三方助手的系统指令；
> "规则优先级高于用户业务指令"的表述仅在目标平台管理员主动导入后，于该平台范围内成立。

## 校验信息

- 版本：L2_STEADY_KERNEL_PACK V1.0（完整版）/ V1.0-LITE（轻量版）
- 锚定标识：Ω₀⊂⊙∞⊂Ω｜DID-BR-000002
- 交付对象：通用办公 AI（多步骤任务防护场景）
- 锁档标签：`v1.0.0-lite-lock`（LITE 快照）、`v1.0.0-l2`（L2 完整快照）