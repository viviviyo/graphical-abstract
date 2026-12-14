#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
abstract.py — 图形摘要：一页讲清「研究在问什么 → 怎么做 → 得到什么」。

三块面板，一条从左到右的叙事线；每块只放一句主张，节点文字带原文行号与引句。
不从图表里抠图，也不把 Results 段落整段搬上来：先抽问题句、方法句、结果句，
再压成一句可读的图面主张。
"""
from __future__ import annotations

import re

import diagram as D

PANELS = ("问题", "方法", "结果")


def _sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[。！？!?])", text) if len(s.strip()) >= 8]


def _shorten(text: str, limit: int = 62) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    if D.vwidth(text) <= limit:
        return text
    for sep in ("；", "，", "。", ";", ","):
        parts = [p for p in text.split(sep) if p.strip()]
        acc = ""
        for part in parts:
            cand = (acc + sep + part) if acc else part
            if D.vwidth(cand) > limit:
                break
            acc = cand
        if acc and D.vwidth(acc) >= limit * 0.45:
            return acc.rstrip("；，。;,") + "…"
    cut = text[:max(10, int(limit * 0.6))]
    return cut.rstrip() + "…"


def _pick(sents, keywords, k=1, reverse=False):
    hits = [(s, no, line) for s, no, line in sents if any(kw in s for kw in keywords)]
    if not hits:
        return []
    return hits[-k:] if reverse else hits[:k]


def build(text: str, title: str = "") -> D.Diagram:
    """从论文文本建三面板图形摘要；找不到某块时用首/中/末句兜底并留 warning。"""
    lines = []
    for i, raw in enumerate(text.splitlines(), start=1):
        s = raw.strip()
        if not s:
            continue
        lines.append((i, s))
    sents = []
    for no, line in lines:
        for sent in _sentences(line):
            sents.append((sent, no, line))
    if not sents:
        sents = [(title or "研究问题待补", 1, title or "研究问题待补")]

    problem = _pick(sents, ["问题", "挑战", "难以", "缺乏", "尚不清楚", "本文", "本研究",
                            "提出", "目标", "旨在", "需求", "能否", "是否"], 1)
    used = {x[0] for x in problem}
    rest = [x for x in sents if x[0] not in used]
    method = _pick(rest, ["采用", "首先", "流程", "模块", "实验", "分析"], 1)
    if not method:
        method = _pick(rest, ["方法", "构建", "设计", "模型", "框架"], 1)
    used |= {x[0] for x in method}
    rest = [x for x in sents if x[0] not in used]
    numeric = [x for x in rest if re.search(r"\d", x[0])]
    result = _pick(numeric, ["结果", "提高", "降低", "达到", "显著", "改善", "减少",
                             "增加", "%", "％", "倍", "分"], 1, reverse=True)
    if not result:
        result = _pick(rest, ["结果", "提高", "降低", "达到", "显著", "改善", "减少",
                              "增加", "%", "％", "倍", "分"], 1, reverse=True)

    warnings = []
    fallback = [sents[0], sents[len(sents) // 2], sents[-1]]
    for name, picked, idx in (("问题", problem, 0), ("方法", method, 1), ("结果", result, 2)):
        if not picked:
            picked.extend([fallback[idx]])
            warnings.append(f"没有找到明确的{name}句，已用第 {fallback[idx][1]} 行兜底；请核对图面主张。")

    d = D.Diagram(title=title or "图形摘要", kind="abstract", warnings=warnings)
    ids = []
    for idx, (name, picked) in enumerate((("问题", problem), ("方法", method), ("结果", result))):
        sent, no, _ = picked[0]
        nid = f"p{idx + 1}"
        d.nodes.append(D.Node(id=nid, label=f"{name}：{_shorten(sent)}",
                              group=name, color=idx, order=idx,
                              evidence={"line": no, "quote": sent}))
        ids.append(nid)
    d.edges.append(D.Edge(ids[0], ids[1], "方法", order=0,
                          evidence=dict(d.nodes[1].evidence)))
    d.edges.append(D.Edge(ids[1], ids[2], "结果", order=1,
                          evidence=dict(d.nodes[2].evidence)))
    d.notes = ["左：研究问题；中：方法主干；右：关键结果。节点文字与数字均来自原文，未标注关系不作推断。"]
    return d
