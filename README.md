# graphical-abstract · 可编辑图形摘要

把论文压成一页「研究问题 → 方法 → 关键结果」三面板图形摘要：每块只放一句主张，节点文字带原文行号与引句，结果面板保留原文数字；输出可编辑 SVG（文字可改）+ PNG/PDF。

> 参赛作品 · 玻尔 Playground 郑大分站赛 第二期 · 图形摘要

## 快速开始

```bash
pip install -r requirements.txt
python scripts/run_case.py --input tests/fixtures/abstract --out _out/ga
python -m unittest discover -s tests
```

自编夹具输出：

- 3 个面板节点（问题/方法/结果）、2 条箭头；
- 结果面板保留 `1 240`、`3.2`、`95% CI` 等原文数字；
- `status=ok`，21 项回归测试通过。

## 目录

```
scripts/
├── run_case.py   入口：读材料 → 抽三句 → 三面板布局 → SVG/PNG/PDF → 专项自查
├── abstract.py   问题/方法/结果三句抽取，建三面板模型
├── diagram.py    三列布局、分组框、直角箭头、SVG 输出
├── out_mpl.py    PNG(300dpi)+PDF(fonttype=42)
tests/            21 项回归 + abstract 夹具
```

## 判断标准

1. **三块齐全**：问题、方法、结果各一块，缺一块就报警。
2. **一块一句**：每块只放一句可讲的话，细节放图注/正文。
3. **数字可核对**：结果面板的数字必须出现在原文引句里；`NUMBER_DRIFT` 是致命错误。
4. **箭头有来源**：箭头只画原文写明的关系；没有依据就留白。
5. **矢量可编辑**：SVG 文字是 `<text>`，PNG/PDF 用同一份英寸坐标。

## 专项自查

`PANEL_MISSING`、`PANEL_EVIDENCE_MISSING`、`PANEL_TOO_LONG`、`NUMBER_DRIFT`、
`RESULT_NUMBER_MISSING`、`ARROW_WITHOUT_SOURCE`，以及原有的空标签、悬空箭头、
节点未排入、实体改写与重叠检查。

## 限制

- 不做论文精读结论的生成；只从给定材料抽取与组织。
- 没有图内小图标；需要图标时在 SVG 里自行插图。
- 三面板是默认叙事；复杂研究可拆成多张图，但一张图只讲一条主线。
- 不做领域判断：结果解释与因果强度由作者/评审负责。

MIT
