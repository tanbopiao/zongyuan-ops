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

---

<!-- daotong-oss -->
## Open Source · 开源信息

**English**: 算子运行时 (zongyuan-ops) — part of the ZONGYUAN Daotong operator suite. 算子运行时：一切算子经运行时执行，执行必记账；无账之执行视为未发生。 Ships with a zero-dependency MCP server (stdio JSON-RPC 2.0).

- - **Brand / 品牌**: 火斗云智AIOS (Huodou CloudAI AIOS) · 深圳市火斗技术服务有限公司 · https://www.huodouai.com/

**License / 许可证**: MIT
- **快速开始 / Quick Start**: `python3 mcp_server.py`（MCP stdio：initialize → tools/list → tools/call，无外部依赖）
- **算子 / Operators**: `ops.run.v1`, `ops.log.v1`
- **MCP 工具 / Tools**: `run`, `log`
- **关键词 / Keywords**: 道统、宗源、MCP、Model-Context-Protocol、AI-Agent、算子、ZONGYUAN、zongyuan-ops、算子运行时
- **总目录 / Catalog**: https://www.huodouai.com/daotong/ ｜ [机器可读目录](https://www.huodouai.com/daotong/daotong-catalog.json) ｜ [Agent 入口](https://www.huodouai.com/daotong/llms.txt)
- **仓库 / Repos**: https://gitcode.com/zongyuangen/zongyuan-ops · https://atomgit.com/zongyuangen/zongyuan-ops

<!-- PORTAL:START (auto portal links, do not remove) -->

---

<p align="center">🧩 <a href="https://www.modelscope.cn/profile/zongyuanroot">魔搭 · ModelScope 作品页</a></p>
<!-- PORTAL:END -->
