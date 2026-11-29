---
name: zongyuan-ops
description: 算子执行（zongyuan-ops）道统算子，提供 `run`、`log`。当需要执行算子并记账、查询执行账目时使用时使用。属宗源体系道统定名算子谱，支持 MCP stdio 与本地 Python 两种调用方式。
license: MIT
---

# 算子执行 · zongyuan-ops
> 铭文：算子入时，行必有账


## 何时使用

- 需要执行算子并记账、查询执行账目时使用
- 任务涉及宗源体系道统算子的调用与编排时。

## 算子清单

| 算子 | 说明 |
|---|---|
| `run` | 执行算子（带账） |
| `log` | 查执行账 |

## 调用方式

### 方式一：MCP stdio 服务（推荐）

```bash
python3 <仓库路径>/mcp_server.py
```

协议为 JSON-RPC 2.0 over stdio，流程：`initialize` → `tools/list` → `tools/call`。无外部依赖，Python 3.9+ 直接运行。

### 方式二：本地 Python 直接调用

```python
import sys; sys.path.insert(0, "<仓库路径>/src/<包名>")
from core import DISPATCH  # 或具体算子函数
```

## 示例

以 MCP 调用 `run` 为例：

```json
{"jsonrpc": "2.0", "id": 3, "method": "tools/call",
  "params": {"name": "run", "arguments": {}}}
```

## 注意

- 算子执行结果以返回值为准，不自述完成。
- 本技能属工程落地层，位阶低于元法则与纪律层；与中枢权威冲突时以中枢为准。
