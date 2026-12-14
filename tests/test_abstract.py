#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""图形摘要专项测试：三面板、逐面板证据、结果数字漂移、箭头来源。"""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "scripts"))

import run_case  # noqa: E402

FIX = ROOT / "tests" / "fixtures" / "abstract"


def run_with(case: dict, paper: str = ""):
    with tempfile.TemporaryDirectory() as tmp:
        indir = Path(tmp) / "in"
        outdir = Path(tmp) / "out"
        indir.mkdir()
        (indir / "case.json").write_text(json.dumps(case, ensure_ascii=False), encoding="utf-8")
        if paper:
            (indir / "paper.md").write_text(paper, encoding="utf-8")
        res = run_case.run(indir, outdir)
        svg = (outdir / "diagram.svg").read_text(encoding="utf-8") if (outdir / "diagram.svg").exists() else ""
    return res, svg


class AbstractTest(unittest.TestCase):
    def test_good_abstract_passes(self):
        case = json.loads((FIX / "case.json").read_text(encoding="utf-8"))
        res, svg = run_with(case, (FIX / "paper.md").read_text(encoding="utf-8"))
        self.assertEqual(res["status"], "ok")
        self.assertEqual(len(res["nodes"]), 3)
        groups = {n.get("group") for n in res["nodes"]}
        self.assertTrue({"问题", "方法", "结果"} <= groups)
        for node in res["nodes"]:
            self.assertTrue((node.get("evidence") or {}).get("quote"))
        self.assertEqual(len(res["edges"]), 2)
        result = [n for n in res["nodes"] if n.get("group") == "结果"][0]
        self.assertTrue(any(ch.isdigit() for ch in result["label"]))
        self.assertNotIn("PANEL_MISSING", res["validation"]["codes"])
        self.assertNotIn("NUMBER_DRIFT", res["validation"]["codes"])

    def test_missing_panel_and_number_drift(self):
        case = {
            "case_id": "ga-bad",
            "workorder": "graphical_abstract",
            "diagram": {
                "title": "坏图形摘要",
                "kind": "abstract",
                "nodes": [{"id": "a", "label": "结果：提高 9.9 分",
                           "evidence": {"line": 1, "quote": "提高 3.2 分"}},
                          {"id": "b", "label": "方法：采用队列"}],
                "edges": [[ "b", "a", "结果"]],
                "notes": ["示例"],
            },
        }
        res, _ = run_with(case)
        codes = set(res["validation"]["codes"])
        self.assertIn("PANEL_MISSING", codes)
        self.assertIn("NUMBER_DRIFT", codes)
        self.assertIn("PANEL_EVIDENCE_MISSING", codes)
        self.assertIn("ARROW_WITHOUT_SOURCE", codes)

    def test_abstract_fallback_always_has_three_panels(self):
        case = {"case_id": "ga-short", "workorder": "graphical_abstract", "paper": "paper.md"}
        res, _ = run_with(case, "# 只有一句话\n本研究分析了一个问题。")
        self.assertEqual(res["status"], "ok")
        self.assertEqual(len(res["nodes"]), 3)


if __name__ == "__main__":
    unittest.main()
