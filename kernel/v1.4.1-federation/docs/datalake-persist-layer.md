# 数据湖持久层索引 DATALAKE-PERSIST-LAYER

> 锚定标识：Ω₀⊂⊙∞⊂Ω｜DID-BR-000002
> 记录时间：2026-10-19
> 主仓库：https://atomgit.com/zongyuangen/zongyuan-ops.git（private）
> 用途：ZONGYUAN-ROOT 自治体系多平台资产持久层的统一寻址索引

## 数据湖平台矩阵

| # | 平台 | 仓库 | 可见性 | 角色 | 资产锚点(HEAD) |
|---|------|------|--------|------|----------------|
| 1 | AtomGit | `zongyuangen/zongyuan-ops` | private | 自治内核主仓库（规则/算子/账本/工作台） | `1f82da8` |
| 2 | AtomGit | `zongyuangen/huodouai` | public | 展示仓库 + 资产镜像 + boot 种子 | `8e24027` |
| 3 | 魔搭 ModelScope | `models/zongyuanroot/zongyuan-whitepaper` | public | 白皮书 + 资产 + boot 种子 | 待锚定 |
| 4 | Gitee | zongyuanroot 共享大脑内核 | public | 内核镜像 | 待锚定 |
| 5 | 百度飞桨 AI Studio | 用户 zongyuanroot | public | 资产展示 | 待锚定 |
| 6 | 腾讯云 cnb | `cnb.cool/zongyuanroot/zongyuanroot` | public | 原生云镜像 | 待锚定 |
| 7 | GitHub | 共享仓库 | public | 全球镜像 | ⚠️ 当前网络不可达 |

> ⚠️ 无法访问或未验证的锚点标记为「待锚定」，不代表不存在。

## 资产映射拓扑

```text
zongyuan-ops (private 主仓库)
│   ① rules/     元规则 x3（018 熔断 / 022 相变 / 023 门禁）
│   ② operators/ 算子 x5（判级·熔断·快照·回滚·调度）
│   ③ scripts/   账本生成 + L2 自检套件
│   ④ ledger/    全域哈希账本（24 资产）
│   ⑤ workbench/ 工作台 8 件（4 主题 × 2 端）
│   ⑥ docs/      启动记忆·SOP·交付包·归档清单·数据湖索引
└──▸ 同步镜像至各数据湖（筛选可公开部分）
     ├─ huodouai       展示+Boot 种子 ✅ 已就位
     ├─ zongyuan-whitepaper  白皮书+资产  ⏳
     ├─ gitee 内核     内核镜像         ⏳
     ├─ 飞桨 AI Studio 资产展示         ⏳
     └─ cnb 云镜像     原生云部署       ⏳
```

## 锁档标签（固化基线）

| 标签 | 指向 | 内容 |
|------|------|------|
| `v1.0.0-lite-lock` | `5963d91` | L1 轻量交付包快照 |
| `v1.0.0-l2` | `239c002` | L2 完整内核六能力 |
| `v1.1.0-archive` | `2652cc3` | 全域锁档归档清单 |
| `v1.2.0-datalake` | 本轮 | 全量记忆 + 数据湖持久层索引 |

## 安全约定（强制执行）

1. **公开仓库红线**：huodouai / 魔搭 / gitee / 飞桨 / cnb / github 均为 public，**任何平台 token、SSH 私钥、口令一律禁止写入**。
2. **凭证保管**：所有平台凭据由 owner 在对应平台后台保管，本仓库仅记录仓库地址与资产锚点。
3. **跨平台动作**：执行镜像/同步时，凭据经环境变量临时注入，不落盘、不入库。
4. **GitHub 状态**：当前执行环境无法访问 github.com（连接超时），镜像动作待网络恢复或换通道执行。

## 每日续传（boot 种子语义）

按 META-RULE-018 熔断监控执行长链路动作；每轮提交后更新本索引的 HEAD 锚点与账本，保持主仓库与数据湖的溯源一致。