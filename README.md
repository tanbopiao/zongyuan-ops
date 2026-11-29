# zongyuan-ops 算子运行时 · zongyuan-ops

> 铭文：算子入时，行必有账

## 逻辑本体

算子运行时：一切算子经运行时执行，执行必记账（算子名、参数、结果、耗时）；无账之执行视为未发生。

## 架构

```
src/zongyuan_ops/core.py   # 核心算子
mcp_server.py # MCP stdio 服务入口
tests/test_core.py
```

## 算子注册

- `ops.run.v1`
- `ops.log.v1`

## 用法

```
python3 mcp_server.py（stdio）
```
