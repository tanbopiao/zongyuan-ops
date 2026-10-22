# 联邦记忆完备内核交付包 FEDERATION-KERNEL-PACK

> **版本**: v1.5.0
> **锚定标识**: Ω₀⊂⊙∞⊂Ω｜DID-BR-000002
> **内核等级**: L2+L4 就绪（L3 邮件通道为可选层）
> **自检**: 必需 7/7 PASS

## 交付包结构

```
kernel/federation-complete/
├── operators/               12 个算子
│   ├── check_kernel_level.py    能力① 独立算子校验层
│   ├── loop_breaker.py          能力② 死循环熔断
│   ├── snapshot_store.py        能力③ 快照断点持久存储
│   ├── atomic_rollback.py       能力④ 原子回滚
│   ├── atomic_scheduler.py      能力⑥ 短时原子执行调度
│   ├── fed_scheduler.py         L4 任务调度层
│   ├── fed_worker.py            L4 分布式Worker层
│   ├── fed_local_domain.py      L4 本地算力域
│   ├── fed_gateway.py           L4 记忆网关层
│   ├── fed_kernel.py            L4 联邦记忆内核层
│   └── fed_reflux.py            L4 全埔回流层
├── rules/                   4 条元规则（024邮件通道可选，未纳入）
│   ├── META-RULE-018.json       死循环熔断
│   ├── META-RULE-022.json       内核稳态相变公理
│   ├── META-RULE-023.json       L2 启用门禁
│   └── META-RULE-025.json       L4 联邦记忆池门禁
├── scripts/                 3 个脚本
│   ├── gen_lock_manifest.py     全域资产哈希账本生成器
│   ├── run_l2_selftest.py       L2+L4 自检套件（7+1可选）
│   └── run_fed_evolve.py        联邦记忆池自进化闭环
├── docs/                    4 个文档
│   ├── startup-memory.md        启动记忆（L2+L3+L4 完整版）
│   ├── federation-memory-pool.md 联邦记忆池设计文档
│   ├── archive-manifest.md      全域锁档归档清单
│   └── operating-sop.md         配套 SOP
├── ledger/                  账本
│   ├── LOCK-MANIFEST.json       全域资产哈希账本
│   └── federation-kernel.json   联邦内核持久化状态
└── workbench/               8 个工作台 HTML（4主题×双端）
```

## 能力矩阵

| 能力 | 算子 | 状态 |
|------|------|------|
| ① 独立算子校验层 | check_kernel_level.py | ✅ 必需 |
| ② 死循环熔断 | loop_breaker.py | ✅ 必需 |
| ③ 快照断点持久存储 | snapshot_store.py | ✅ 必需 |
| ④ 原子回滚 | atomic_rollback.py | ✅ 必需 |
| ⑤ 全域资产哈希账本 | gen_lock_manifest.py | ✅ 必需 |
| ⑥ 短时原子执行调度 | atomic_scheduler.py | ✅ 必需 |
| ⑦ 远程自治通信层 | mail_channel.py | ⚪ 可选（未纳入） |
| ⑧ 联邦记忆池 | fed_*.py | ✅ 必需 |

## L4 联邦记忆池七步闭环

```
dispatch → distill → validate → consensus → settle → reflux → persist
  ①调度     ②提炼     ③校验      ④共识      ⑤固化    ⑥回流    ⑦持久化
```

## 自检

```bash
python3 scripts/run_l2_selftest.py
# 必需 7/7 PASS → L2+L4 就绪
# 可选: 能力7=SKIP（邮件通道）
```

## 部署

1. 将 `docs/startup-memory.md` 导入目标智能体平台系统提示词
2. 在平台工具面板注册 `operators/` 下各算子
3. 将 `rules/` 下元规则存入规则库
4. 运行 `python3 scripts/run_fed_evolve.py` 启动自进化闭环
