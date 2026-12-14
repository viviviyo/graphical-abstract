---
name: graphical-abstract
description: 从论文或科研材料生成可编辑的图形摘要——一页三块「研究问题 → 方法 → 关键结果」，每块只放一句主张，节点文字带原文行号与引句，结果面板保留原文数字；输出可编辑 SVG（文字可改）+ PNG/PDF，并检查缺面板、无证据、数字漂移与无来源箭头。当用户要「画图形摘要」「把论文压成一页图」「graphical abstract」「问题-方法-结果一张图」时使用。
version: 2.0.0
license: MIT
---

# 图形摘要：一页讲清「问什么 → 怎么做 → 得到什么」

图形摘要不是把正文图表缩在一起，而是**用三块面板讲一条可核对的主线**：

| 面板 | 只放什么 | 证据要求 |
| --- | --- | --- |
| 问题 | 研究在问什么、为什么难 | 摘要/引言里的一句问题句 |
| 方法 | 方法主干与关键设计 | 方法节里的一句做法句 |
| 结果 | 最重要的结果与关键数字 | 结果节里带数字/效应量的一句 |

**判断一张图形摘要能不能用，看三件事**：三块面板是否齐全、每块是否只有一句主张、每个数字与箭头是否能回到原文。

## 一、平台运行契约

- 输入 `/input/case.json` 与 `task.md`；产物放 `/app/output`，`result.json` 带 `case_id` 与 `output_contract` 全字段。
- 可编辑产物要附真实渲染预览；读不到材料就 `failed`，不画空图。
- Skill 资源最多 50 个 UTF-8 文本文件、单文件 500KB、总计 2MB。

## 二、输入

```json
{
  "case_id": "ga-1",
  "workorder": "graphical_abstract",
  "output_contract": ["diagram", "nodes", "edges", "layout", "render", "validation"],
  "paper": "paper.md"
}
```

也接受结构化 `diagram`（nodes/edges 带 `group` 与 `evidence`）；没有结构化描述时，`abstract.py` 从正文抽三句：

1. **问题句**：含“问题/挑战/缺乏/尚不清楚/能否/是否/本文提出/目标”等；
2. **方法句**：优先含“采用/首先/流程/模块/实验/分析”，其次含“方法/构建/模型/框架”；
3. **结果句**：优先含数字且含“提高/降低/达到/显著/改善/减少/%/倍/分”。

抽不到某块时用首/中/末句兜底，并在 `uncertainty` 写明“请核对图面主张”。

## 三、流水线

| 模块 | 做什么 |
| --- | --- |
| `abstract.py` | 抽问题/方法/结果三句，建三面板模型，节点带行号与引句 |
| `diagram.py` | 三列布局、区室分组框、直角箭头、SVG 输出、图面自查 |
| `out_mpl.py` | PNG(300dpi)+PDF(fonttype=42)，与 SVG 共用英寸坐标 |
| `run_case.py` | 编排 + 三面板专项自查 + `result.json` |

节点标签格式：`问题：…` / `方法：…` / `结果：…`；标签是原句的压缩，不改写实体与数字。

## 四、输出

| 文件 | 内容 |
| --- | --- |
| `diagram.svg` | 主交付：矢量、文字可编辑、箭头是路径 |
| `diagram.png` | 300dpi 预览 |
| `diagram.pdf` | 内嵌 TrueType，可直接插投稿/汇报 |
| `diagram_report.md` | 人读版：面板↔原文对照、关系表、自查、导出参数 |
| `result.json` | 契约全字段 + 节点证据 + 布局 + 渲染 + 不确定性 |

## 五、专项自查

| code | 级别 | 触发条件 |
| --- | --- | --- |
| `PANEL_MISSING` | W | 缺少问题/方法/结果面板 |
| `PANEL_EVIDENCE_MISSING` | W | 面板节点没有原文引句 |
| `PANEL_TOO_LONG` | W | 面板文字视觉宽度 > 92（一句讲不完） |
| `NUMBER_DRIFT` | F | 结果面板出现原文没有的数字 |
| `RESULT_NUMBER_MISSING` | W | 原文结果有数字，结果面板没写 |
| `ARROW_WITHOUT_SOURCE` | W | 箭头没有原文依据 |
| `LABEL_NOT_IN_SOURCE` | F | 节点文字在其引用原句里查不到 |
| `EMPTY_LABEL` / `DANGLING_EDGE` / `NODE_UNPLACED` | F | 空框、悬空箭头、节点没排进版面 |

## 六、调用

```bash
python scripts/run_case.py --input tests/fixtures/abstract --out _out/ga
python -m unittest discover -s tests
```

自编夹具输出：3 个面板节点、2 条箭头、`status=ok`；结果面板保留 `1 240`、`3.2`、`95% CI` 等原文数字。

## 七、异常与降级

| 情况 | 处置 |
| --- | --- |
| 只有 PDF 且是扫描件 | `failed`，说明无可抽文字，不编内容 |
| 抽不到问题/方法/结果 | 首/中/末句兜底 + `uncertainty`，不硬编数据 |
| 缺 matplotlib | 只出 SVG（仍可编辑），PNG/PDF 未生成并写明 |
| 缺中文字体 | PNG/PDF 中文可能变方框；SVG 文字仍可改 |
| 节点文字过长 | 压成一句可讲的话；细节放到图注或正文 |
| 结果面板没有数字 | 标 `RESULT_NUMBER_MISSING`；若原文确实没有数字则保持文字结论 |

## 八、局限

- 不做论文精读结论的生成；只从给定材料抽取与组织。
- 不搬位图：没有图内小图标，面板用文字与层级色表达；需要图标时在 SVG 里自行插图。
- 三面板是默认叙事；复杂研究可拆成多张图，但一张图只讲一条主线。
- 不做领域判断：结果解释与因果强度由作者/评审负责。
