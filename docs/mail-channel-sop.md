# 邮件通道 SOP — L3 远程自治通信层

## 概述

Agent Mail CLI（agently-cli）为 zongyuan-ops 自治内核提供远程异步通信能力，形成 L3 远程自治通信层。

- **邮箱**: `zongyuan@agent.qq.com`
- **CLI**: `agently-cli`
- **元规则**: META-RULE-024
- **算子**: `operators/mail_channel.py`

## 能力矩阵

| 能力 | 方向 | 函数 | 说明 |
|------|------|------|------|
| 远程告警 | 内核→人 | `send_alert()` | 自检失败/熔断/回滚时发邮件 |
| 远程指令 | 人→内核 | `watch_commands()` | 监听邮件 CMD: 指令执行 |
| 资产分发 | 内核→远端 | `send_snapshot()` | 附件发送快照/账本 |
| 心跳保活 | 内核→人 | `send_heartbeat()` | 定期心跳证明存活 |
| 审计留痕 | 内核→不可篡改 | `send_audit_log()` | 关键操作邮件留痕 |

## 告警级别

| 级别 | 主题前缀 | 触发场景 |
|------|----------|----------|
| CRITICAL | `[CRITICAL]` | 内核崩溃/自检全失败/数据丢失 |
| WARNING | `[WARNING]` | 单项能力失败/熔断触发/回滚执行 |
| INFO | `[INFO]` | 快照保存/账本更新/正常操作留痕 |
| HEARTBEAT | `[HEARTBEAT]` | 定期心跳保活 |
| AUDIT | `[AUDIT]` | 关键操作审计留痕 |

## 远程指令格式

邮件正文中包含 `CMD:` 前缀行即可触发指令：

```
CMD: selftest
CMD: status
CMD: heartbeat
CMD: halt
```

## 使用方式

```bash
# 自检（不发送实际邮件）
python3 scripts/run_mail_channel.py --selftest

# 发送一次心跳
python3 scripts/run_mail_channel.py --heartbeat

# 监听远程指令
python3 scripts/run_mail_channel.py --watch

# 守护模式（心跳 + 监听）
python3 scripts/run_mail_channel.py --daemon --interval 21600
```

## 安全约束

- **绝不发送**: tokens、SSH keys、passwords、secrets、credentials
- **发送前**: `_sanitize()` 自动剥离敏感字段 → `***REDACTED***`
- **速率限制**: 每日 50 封，每小时 200 请求，每分钟 10 请求
- **附件限制**: 最多 50 个，单个 20MB，总 20MB

## 配额管理

| 维度 | 限制 |
|------|------|
| 每日发送 | 50 封 |
| 每小时请求 | 200 |
| 每分钟请求 | 10 |
| 附件数量 | 50 |
| 附件总大小 | 20 MB |

## 集成点

| 触发源 | 动作 |
|--------|------|
| `operators/loop_breaker.py` 熔断 | `send_alert("WARNING", "loop breaker triggered")` |
| `operators/atomic_rollback.py` 回滚 | `send_alert("INFO", "rollback executed")` |
| `scripts/run_l2_selftest.py` 失败 | `send_alert("CRITICAL", "selftest failed")` |
| `scripts/gen_lock_manifest.py` 账本更新 | `send_audit_log("ledger_update", ...)` |

## 最大化利用场景

1. **无人值守运维**: `--daemon` 模式持续运行，心跳保活 + 远程指令响应
2. **快照分发**: `send_snapshot("kernel/KERNEL-SNAPSHOT.json")` 将内核快照邮件分发
3. **审计链**: 所有关键操作通过 `send_audit_log` 留痕，形成邮件审计链
4. **远程自检**: 发送 `CMD: selftest` 邮件，内核自动执行并回送结果
5. **熔断告警**: LoopBreaker 触发时自动发 WARNING 邮件，运维人员即时感知
