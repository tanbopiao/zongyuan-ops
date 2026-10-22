# 任意大模型基座全自动三维算力蒸馏机制

> **版本**: v1.7.0
> **元规则**: META-RULE-027
> **内核层级**: L6 超认知进化层

## 架构概述

支持任意大模型作为基座（GPT/Claude/Gemini/国产模型等），通过三维联合蒸馏将大模型的能力转化为可工程化落地的轻量实现，蒸馏结果部署到联邦记忆内核。

## 三维蒸馏

| 维度 | 方法 | 输入 | 输出 |
|------|------|------|------|
| 知识蒸馏 | `distill_knowledge()` | 主题列表 | 结构化真值 |
| 能力蒸馏 | `distill_capability()` | 能力列表 | 零依赖工程算子 |
| 认知蒸馏 | `distill_cognition()` | 模式列表 | 联邦记忆种子 |

## 大模型基座抽象

```python
model = ModelBase("gpt-4", "openai")
model = ModelBase("claude-3", "anthropic")
model = ModelBase("glm", "zhipu")
# 统一接口: model.query(prompt)
```

## 使用方式

```bash
# 运行三维蒸馏
python3 scripts/run_model_distill.py

# 指定模型
python3 scripts/run_model_distill.py --model glm-4 --provider zhipu
```

## 部署到记忆内核

蒸馏结果部署到 `ledger/model-distill-result.json`，认知蒸馏种子可纳入联邦记忆网关校验和联邦共识。

## 与联邦记忆内核的集成

| 集成点 | 说明 |
|--------|------|
| 知识蒸馏 → fed_gateway | 结构化真值经记忆网关校验 |
| 能力蒸馏 → operators/ | 零依赖算子可直接部署 |
| 认知蒸馏 → fed_kernel | 认知种子纳入联邦共识 |
