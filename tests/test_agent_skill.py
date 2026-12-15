"""Smoke-test the Agent Skill and optional runtime AI guide without a model key."""

from contextlib import redirect_stdout
from importlib import import_module
from io import StringIO
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / ".agents" / "skills" / "eazy-data-viz"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

SUGGEST_MODULE = import_module("eazy_data_viz.suggest")


def run_python_example(markdown, output, directory):
    code = re.findall(r"```python\n(.*?)\n```", markdown.read_text(encoding="utf-8"), flags=re.S)[0]
    code = code.replace(f'"{output}"', repr(str(directory / output)))
    namespace = {}
    with redirect_stdout(StringIO()):
        exec(compile(code, str(markdown), "exec"), namespace)
    return namespace, (directory / output).read_text(encoding="utf-8")


class AgentSkillExamplesTest(unittest.TestCase):
    def test_skill_example_builds_comparison_board_without_model(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(
            SUGGEST_MODULE, "_post_json", side_effect=AssertionError("unexpected model call")
        ):
            ns, html = run_python_example(
                SKILL / "references" / "chart-patterns.md", "sales-dashboard.html", Path(folder)
            )
        comparison, prior, region = ns["board"].charts
        static = comparison.spec["compare"]["static"]
        self.assertEqual((static["cur"], static["base"]), (190, 180))
        self.assertEqual(comparison.spec["link"], "sales")
        self.assertEqual(region.spec["link"], "sales")
        self.assertEqual(prior.spec["link"], "sales")
        self.assertIn("2026 年 1 月销售额", html)
        self.assertIn("2025 年 1 月销售额", html)

    def test_runtime_guide_sends_reviewed_description_and_saves(self):
        plan = {"chart": "bar", "params": {"x": "大区", "y": "销售额", "agg": "sum"}}
        with tempfile.TemporaryDirectory() as folder, patch.object(
            SUGGEST_MODULE, "_resolve_key", return_value="not-a-real-key"
        ), patch.object(
            SUGGEST_MODULE, "_post_json", return_value=json.dumps(plan)
        ) as post, patch.object(
            SUGGEST_MODULE, "describe_dataframe", side_effect=AssertionError("unexpected profiling")
        ):
            ns, html = run_python_example(ROOT / "docs" / "AI_GUIDE.md", "suggestion.html", Path(folder))
        self.assertEqual(ns["result"].chart_type, "bar")
        self.assertIn("大区", html)
        self.assertEqual(post.call_count, 1)
        payload = post.call_args[0][1]
        prompt = payload["messages"][1]["content"]
        self.assertIn("两个可用字段：大区（类别），销售额（数值）。", prompt)


if __name__ == "__main__":
    unittest.main()
