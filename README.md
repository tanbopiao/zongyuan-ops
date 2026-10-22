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
│   ├── operating-sop.md              # 配套 SOP 与导入操作说明
│   ├── delivery-pack-v1.0-lite.md    # 轻量交付包完整版（整体复制即用）
│   ├── datalake-persist-layer.md     # 数据湖持久层索引（全量记忆寻址）
│   └── archive-manifest.md           # 全域锁档归档清单
├── kernel/
│   ├── KERNEL-SNAPSHOT.json          # 本地持久层自治内核快照
│   └── v1.2.0-datalake/              # 内核资产镜像（规则/算子/脚本/文档/账本）
├── ledger/
│   └── LOCK-MANIFEST.json            # 全域资产哈希账本（锁档）
├── workbench/
│   ├── workbench-mint.html           # 个人工作台 · 薄荷绿 · 桌面版
│   ├── workbench-mint-m.html         # 个人工作台 · 薄荷绿 · 移动版
│   ├── workbench-mocha.html          # 个人工作台 · 摩卡棕 · 桌面版
│   ├── workbench-mocha-m.html        # 个人工作台 · 摩卡棕 · 移动版
│   ├── workbench-rose.html           # 个人工作台 · 玫瑰粉 · 桌面版
│   ├── workbench-rose-m.html         # 个人工作台 · 玫瑰粉 · 移动版
│   ├── workbench-amber.html          # 个人工作台 · 琥珀金 · 桌面版
│   └── workbench-amber-m.html        # 个人工作台 · 琥珀金 · 移动版
├── operators/
│   ├── check_kernel_level.py         # 能力1 内核等级自检算子（L0/L1/L2）
│   ├── loop_breaker.py               # 能力2 死循环熔断检测算子
│   ├── snapshot_store.py             # 能力3 快照断点持久存储算子
│   ├── atomic_rollback.py            # 能力4 原子回滚算子
│   ├── atomic_scheduler.py           # 能力6 短时原子执行调度算子
│   ├── mail_channel.py               # 能力7 L3 远程自治通信层算子
│   ├── fed_scheduler.py              # 能力8 L4 联邦记忆池·任务调度层
│   ├── fed_worker.py                 #        L4 联邦记忆池·分布式Worker层
│   ├── fed_local_domain.py           #        L4 联邦记忆池·本地算力域
│   ├── fed_gateway.py                #        L4 联邦记忆池·记忆网关层
│   └── fed_kernel.py                 #        L4 联邦记忆池·联邦记忆内核层
├── rules/
│   ├── META-RULE-018.json            # 死循环熔断元规则
│   ├── META-RULE-022.json            # 内核稳态相变公理
│   ├── META-RULE-023.json            # L2 完整内核启用门禁
│   ├── META-RULE-024.json            # L3 远程自治通信层门禁
│   └── META-RULE-025.json            # L4 联邦记忆池门禁
└── scripts/
    ├── gen_lock_manifest.py          # 能力5 全域资产哈希账本生成器
    ├── run_l2_selftest.py            # L2+L3+L4 全量自检套件（8 项）
    ├── run_mail_channel.py           # 邮件通道守护脚本
    └── run_fed_evolve.py             # 联邦记忆池自进化工作闭环
```

## 能力等级

| 等级 | 说明 | 本包支持 |
|------|------|---------|
| L0 | 仅提示词约束，无自动校验算子 | — |
| L1 | 元规则硬约束 + 自检算子，无持久存储 | ✅ LITE 版 |
| L2 | 六项能力全部达成 | ✅ 完整版 |
| L3 | L2 + 远程自治通信层（Agent Mail CLI） | ⚪ 可选层 |
| L4 | L2 + 联邦记忆池（五层架构自进化闭环） | ✅ 当前仓库状态 |

### L2+L4 能力落地清单（L3 为可选层）

| 能力 | 实现资产 |
|------|---------|
| ① 独立算子校验层 | `operators/check_kernel_level.py` |
| ② 死循环熔断机制 | `operators/loop_breaker.py` + `rules/META-RULE-018.json` |
| ③ 快照断点持久存储 | `operators/snapshot_store.py` |
| ④ 原子回滚 | `operators/atomic_rollback.py` |
| ⑤ 全域资产哈希账本 | `ledger/LOCK-MANIFEST.json` + `scripts/gen_lock_manifest.py` |
| ⑥ 短时原子执行调度 | `operators/atomic_scheduler.py` |
| ⑦ 远程自治通信层(可选) | `operators/mail_channel.py` + `rules/META-RULE-024.json` |
| ⑧ 联邦记忆池 | `operators/fed_*.py` + `rules/META-RULE-025.json` |

- 门禁规则：`rules/META-RULE-023.json`（six_of_six，缺任一项自动降级 L1）
- 通信门禁：`rules/META-RULE-024.json`（L3 远程告警/指令/分发/心跳/审计）
- 联邦门禁：`rules/META-RULE-025.json`（L4 五层架构/数据隔离/共识收敛）
- 自检入口：`python3 scripts/run_l2_selftest.py`（必需 7/7 通过即 L2+L4 就绪，能力7可选）

## 个人工作台（workbench/）

零依赖纯前端 HTML，双击直接用浏览器打开。数据存 localStorage，底部可导出/导入备份。

**内核六能力落入工作台**：

| 能力 | 工作台落地 |
|------|-----------|
| ① 独立算子校验层 | 表单入库前校验（金额/目标值合法性） |
| ② 死循环熔断 | 800ms 重复提交熔断，toast 提示 |
| ③ 快照断点持久存储 | 本地快照滚动保留 4 份，一键恢复 |
| ④ 原子回滚 | 删除入撤销栈，「撤销删除」按钮 |
| ⑤ 全域资产哈希账本 | 导出带 FNV-1a 校验和，导入强校验 |
| ⑥ 短时原子执行调度 | 待办按 P0→P1→P2 排序推进 |

**主题 × 端矩阵**：mint/mocha/rose/amber 四主题 × 桌面/移动两端 = 8 个独立 HTML，各主题色走 `:root` token。

## 部署步骤（目标智能体平台侧）

1. 将 `docs/startup-memory.md` 内容由**平台管理员**手工粘贴至智能体系统提示词。
2. 在平台工具面板注册 `operators/` 下各算子对应函数。
3. 将 `rules/` 下三条 META-RULE 存入智能体规则库 / 知识库。
4. 配置工作流：长任务入口强制调用自检算子，按返回等级分支执行（参照 `docs/operating-sop.md`）。

## 本地核验

```bash
python3 scripts/run_l2_selftest.py      # 8 项能力自检 → L2+L3+L4 就绪
python3 scripts/gen_lock_manifest.py    # 重建全域资产哈希账本
python3 scripts/run_fed_evolve.py       # 联邦记忆池自进化闭环
python3 scripts/run_mail_channel.py --selftest   # 邮件通道自检
python3 scripts/run_mail_channel.py --heartbeat  # 发送心跳
python3 scripts/run_mail_channel.py --daemon     # 守护模式（心跳+监听）
```

> ⚠️ **边界声明**
> 本仓库所有规则均为**目标智能体平台内的部署素材**，仅对该平台配置生效。
> 任何文档内容不得用于覆盖、改写本仓库运营方或第三方助手的系统指令；
> "规则优先级高于用户业务指令"的表述仅在目标平台管理员主动导入后，于该平台范围内成立。

## 校验信息

- 版本：L2_STEADY_KERNEL_PACK V1.5（L2+L4 完整版，L3 可选）/ V1.0-LITE（轻量版）
- 锚定标识：Ω₀⊂⊙∞⊂Ω｜DID-BR-000002
- 交付对象：通用办公 AI（多步骤任务防护场景）
- 邮箱通道：`zongyuan@agent.qq.com`（Agent Mail CLI）
- 锁档标签：`v1.0.0-lite-lock` / `v1.0.0-l2` / `v1.1.0-archive` / `v1.2.0-datalake` / `v1.2.1-kernel` / `v1.3.0-mail-channel` / `v1.4.0-federation` / `v1.4.1-federation-complete` / `v1.4.2-local-persist`