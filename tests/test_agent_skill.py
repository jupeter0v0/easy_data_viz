"""Smoke-test the Agent Skill without a model key."""

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import re
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / ".agents" / "skills" / "easy-data-viz"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

def run_python_example(markdown, output, directory):
    code = re.findall(r"```python\n(.*?)\n```", markdown.read_text(encoding="utf-8"), flags=re.S)[0]
    code = code.replace(f'"{output}"', repr(str(directory / output)))
    namespace = {}
    with redirect_stdout(StringIO()):
        exec(compile(code, str(markdown), "exec"), namespace)
    return namespace, (directory / output).read_text(encoding="utf-8")


class AgentSkillExamplesTest(unittest.TestCase):
    def test_skill_example_builds_comparison_board_without_model(self):
        with tempfile.TemporaryDirectory() as folder:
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

if __name__ == "__main__":
    unittest.main()
