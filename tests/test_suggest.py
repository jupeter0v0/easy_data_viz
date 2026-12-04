# -*- coding: utf-8 -*-
"""suggest 的单元测试（pytest 风格，也可直接 python 运行）。"""
from __future__ import annotations

import json
import os
import sys
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import eazy_data_viz as edv  # noqa: E402

S = sys.modules["eazy_data_viz.suggest"]
PLAN = {
    "chart": "bar",
    "params": {"x": "大区", "y": "销售额", "color": "产品", "agg": "sum", "top_n": 5},
    "title": "各大区销售额",
    "subtitle": "按产品拆分",
    "reason": "类目对比用柱状图最直观",
}


def _df():
    return edv.sample_df(rows=120)


def _fake_plan(plan):
    def _fake(*args, **kwargs):
        return json.dumps(plan, ensure_ascii=False)

    return _fake


class DescribeTest(unittest.TestCase):
    def test_description_has_columns_and_no_prompt(self):
        text = edv.describe_dataframe(_df())
        self.assertIn("字段总览", text)
        self.assertIn("大区", text)
        self.assertIn("销售额", text)
        self.assertNotIn("给 AI 的生成提示", text)
        self.assertNotIn('$["', text)

    def test_empty_dataframe(self):
        import pandas as pd

        text = edv.describe_dataframe(pd.DataFrame())
        self.assertIn("数据集", text)


class LLMConfigTest(unittest.TestCase):
    def tearDown(self):
        # 恢复默认，避免污染其他测试
        edv.init_llm("sk-test", model=edv.DEFAULT_MODEL, base_url=edv.DEFAULT_BASE_URL)

    def test_env_fallback(self):
        with mock.patch.dict(os.environ, {"DEEPSEEK_API_KEY": "sk-env"}, clear=False):
            self.assertEqual(S._resolve_key(None), "sk-env")

    def test_masked(self):
        cfg = edv.init_llm("sk-1234567890")
        self.assertEqual(cfg.masked_key(), "sk-1...7890")


class SuggestTest(unittest.TestCase):
    def setUp(self):
        edv.init_llm("sk-test")

    def test_valid_plan(self):
        with mock.patch.object(S, "_chat_completion", _fake_plan(PLAN)):
            result = edv.suggest(_df(), "对比各大区销售额", show=False)
        self.assertEqual(result.chart_type, "bar")
        self.assertEqual(result.plan["params"]["x"], "大区")
        self.assertEqual(result.plan["params"]["y"], "销售额")
        self.assertEqual(result.plan["title"], "各大区销售额")
        self.assertIn("bar = edv.bar(", result.code)
        self.assertIn('x="大区"', result.code)
        self.assertIn("bar.show()", result.code)
        # 生成的源码必须真的能跑
        ns = {"edv": edv, "df": _df()}
        src = "\n".join(
            line for line in result.code.splitlines() if not line.strip().endswith(".show()")
        )
        exec(src, ns)
        self.assertIsInstance(ns["bar"], edv.Chart)

    def test_unknown_chart_falls_back_to_bar(self):
        plan = dict(PLAN, chart="donut")
        with mock.patch.object(S, "_chat_completion", _fake_plan(plan)):
            result = edv.suggest(_df(), "对比销售额", show=False)
        self.assertEqual(result.chart_type, "bar")
        self.assertTrue(any("不在支持范围" in w for w in result.warnings))

    def test_invalid_column_is_autofilled(self):
        plan = {
            "chart": "bar",
            "params": {"x": "不存在的列", "y": "也不存在"},
            "reason": "",
        }
        with mock.patch.object(S, "_chat_completion", _fake_plan(plan)):
            result = edv.suggest(_df(), "对比销售额", show=False)
        self.assertIn(result.plan["params"]["x"], _df().columns)
        self.assertIn(result.plan["params"]["y"], _df().columns)
        self.assertTrue(result.warnings)

    def test_llm_error_propagates(self):
        with mock.patch.object(S, "_chat_completion", side_effect=edv.LLMError("boom")):
            with self.assertRaises(edv.LLMError):
                edv.suggest(_df(), "对比销售额", show=False)

    def test_empty_aspect_raises(self):
        with self.assertRaises(edv.SuggestError):
            edv.suggest(_df(), "   ", show=False)

    def test_kpi_card(self):
        plan = {
            "chart": "kpi",
            "params": {"value": "销售额", "agg": "sum", "label": "总销售额", "link": "g1"},
        }
        with mock.patch.object(S, "_chat_completion", _fake_plan(plan)):
            result = edv.suggest(_df(), "总销售额", show=False)
        self.assertEqual(result.chart_type, "kpi")
        self.assertIn("edv.kpi(", result.code)
        self.assertIn('label="总销售额"', result.code)

    def test_drill_and_link(self):
        plan = {
            "chart": "bar",
            "params": {
                "x": "大区",
                "y": "销售额",
                "drill": ["大区", "省份", "城市"],
                "link": "g1",
            },
        }
        with mock.patch.object(S, "_chat_completion", _fake_plan(plan)):
            result = edv.suggest(_df(), "大区下钻", show=False)
        self.assertEqual(result.chart_type, "bar")
        self.assertIn('drill=["大区", "省份", "城市"]', result.code)
        self.assertIn('link="g1"', result.code)

    def test_multi_chart_dashboard(self):
        plan = {
            "title": "销售总览",
            "cols": 2,
            "charts": [
                {"chart": "kpi", "params": {"value": "销售额", "agg": "sum"}},
                {"chart": "bar", "params": {"x": "大区", "y": "销售额"}},
            ],
        }
        with mock.patch.object(S, "_chat_completion", _fake_plan(plan)):
            result = edv.suggest(_df(), "看板", show=False)
        self.assertEqual(len(result.charts), 2)
        self.assertEqual(result.title, "销售总览")
        self.assertIn("edv.show(", result.code)
        self.assertIn("cols=2", result.code)

    def test_hierarchical_path_list(self):
        plan = {
            "chart": "treemap",
            "params": {"path": ["大区", "产品"], "value": "销售额"},
        }
        with mock.patch.object(S, "_chat_completion", _fake_plan(plan)):
            result = edv.suggest(_df(), "层级占比", show=False)
        self.assertEqual(result.chart_type, "treemap")
        self.assertEqual(result.plan["params"]["path"], ["大区", "产品"])

    def test_table_groupby_plain_mapping(self):
        """模型常见的 {"大区": "sum"} 写法也要能生成汇总表。"""
        plan = {
            "chart": "table",
            "params": {"groupby": {"大区": "sum"}},
        }
        with mock.patch.object(S, "_chat_completion", _fake_plan(plan)):
            result = edv.suggest(_df(), "汇总大区", show=False)
        self.assertEqual(result.chart_type, "table")
        gb = result.plan["params"]["groupby"]
        self.assertEqual(gb["columns"], ["大区"])
        self.assertEqual(gb["agg"], "sum")

    def test_table_columns_plus_groupby(self):
        plan = {
            "chart": "table",
            "params": {
                "columns": ["销售额", "利润"],
                "groupby": {"columns": ["大区", "渠道"], "agg": "mean"},
            },
        }
        with mock.patch.object(S, "_chat_completion", _fake_plan(plan)):
            result = edv.suggest(_df(), "各渠道汇总", show=False)
        params = result.plan["params"]
        self.assertNotIn("columns", params)  # 汇总表由 groupby 取代
        self.assertEqual(params["groupby"]["columns"], ["大区", "渠道"])
        self.assertEqual(params["groupby"]["agg"], "mean")
        self.assertIn("销售额", params["groupby"]["value"])

    def test_custom_data_desc_is_used(self):
        seen = {}

        def fake(messages, config, **kwargs):
            seen["prompt"] = messages[-1]["content"]
            return json.dumps(PLAN, ensure_ascii=False)

        with mock.patch.object(S, "_chat_completion", fake):
            edv.suggest(_df(), "对比", data_desc="## 自定义说明\n- 大区\n- 销售额", show=False)
        self.assertIn("自定义说明", seen["prompt"])


if __name__ == "__main__":
    unittest.main()
