"""检查公开制图函数与 API 参考页的签名、参数表和示例。

运行 `python tools/check_docs.py` 检查结构和示例语法，添加
`--run-examples` 在临时目录中执行离线示例。签名不一致时先更新文档与示例，然后运行
`python tools/sync_doc_signatures.py` 同步签名块。
"""
from __future__ import annotations

import argparse
import ast
import inspect
from pathlib import Path
import os
import re
import sys
import tempfile

from sync_doc_signatures import current_block, signature_text


ROOT = Path(__file__).resolve().parents[1]
API_DIR = ROOT / "docs" / "api"
REQUIRED_SECTIONS = ("函数签名", "参数总览", "参数详解", "完整示例")
# 这些公共辅助入口在索引或专题指南中说明，不生成逐函数页。
DOCUMENTED_ELSEWHERE = {
    "show", "dashboard", "sample_df", "help", "gallery", "set_palette", "palettes",
    "streamlit_dashboard", "streamlit_available", "cached", "clear_cache",
    "cache_info", "use_cache", "column_table", "reset_columns", "column_spec",
    "init_llm", "llm_config", "describe_dataframe",
}
PARAM = re.compile(r"^\|\s*`(?:\*{1,2})?(\w+)`\s*\|", re.MULTILINE)
EXAMPLE = re.compile(r"^## 完整示例\s*$.*?^```python\s*\n(.*?)^```\s*$",
                     re.MULTILINE | re.DOTALL)


def api_functions():
    sys.path.insert(0, str(ROOT))
    import eazy_data_viz as edv

    for name in dict.fromkeys(edv.__all__):
        obj = getattr(edv, name, None)
        if inspect.isfunction(obj) and name not in DOCUMENTED_ELSEWHERE:
            yield name, obj


def check_page(name, func, run_examples=False):
    path = API_DIR / (name + ".md")
    if not path.is_file():
        return ["没有对应的 API 文档"]
    text = path.read_text(encoding="utf-8")
    problems = []
    for section in REQUIRED_SECTIONS:
        if not re.search(r"^## " + section + r"\s*$", text, re.MULTILINE):
            problems.append("缺少小节 " + section)
    if current_block(text) != signature_text(name, func):
        problems.append("签名与实现不符")
    table = text.partition("## 参数总览")[2].split("\n## ", 1)[0]
    documented = PARAM.findall(table)
    expected = list(inspect.signature(func).parameters)
    if documented != expected:
        problems.append("参数表需与签名逐项对应且顺序一致")
    snippet = EXAMPLE.search(text)
    if snippet is None:
        problems.append("没有 Python 示例代码")
    else:
        try:
            tree = ast.parse(snippet.group(1), filename=str(path))
        except SyntaxError as exc:
            problems.append("示例语法无效: " + str(exc))
        else:
            if run_examples and name != "suggest":
                # 所有离线示例使用本地合成数据，不能污染仓库或打开浏览器。
                cwd = os.getcwd()
                with tempfile.TemporaryDirectory(prefix="edv-docs-") as directory:
                    try:
                        os.chdir(directory)
                        exec(compile(tree, str(path), "exec"), {})
                        if not any(Path(directory).glob("*.html")):
                            problems.append("示例没有生成 HTML 文件")
                    except Exception as exc:
                        problems.append("离线示例无法执行: " + repr(exc))
                    finally:
                        os.chdir(cwd)
    return problems


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verbose", action="store_true", help="列出所有通过的页面")
    parser.add_argument("--run-examples", action="store_true", help="运行离线示例并检查 HTML 输出")
    args = parser.parse_args()
    checked = failed = 0
    for name, func in api_functions():
        checked += 1
        problems = check_page(name, func, run_examples=args.run_examples)
        if problems:
            failed += 1
            print(name + ": " + "；".join(problems))
        elif args.verbose:
            print(name + ": OK")
    print("API 参考页：%d 通过，%d 有待修订" % (checked - failed, failed))
    return bool(failed)


if __name__ == "__main__":
    sys.exit(main())
