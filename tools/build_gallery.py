"""Regenerate the two offline galleries and the runnable chart example scripts."""

import argparse
import json
from html import escape
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import easy_data_viz as edv  # noqa: E402
from easy_data_viz.gallery.recipes import CATEGORIES, RECIPES  # noqa: E402

GALLERY_DIR = ROOT / "easy_data_viz" / "gallery"
EXAMPLE_DIR = ROOT / "examples" / "charts"

STYLE = """
.easy-root{max-width:1460px;margin:auto}
.easy-appbar{padding:30px 24px 12px}
.easy-header-title{font-size:clamp(22px,4vw,36px);line-height:1.2;font-weight:700;white-space:normal}
.gallery-tools{position:sticky;top:0;z-index:5;display:flex;flex-wrap:wrap;gap:14px;
  align-items:end;padding:14px 18px;margin:12px 24px 2px;border:1px solid var(--pv-outline-var);
  border-radius:14px;background:var(--pv-surface-1);box-shadow:0 2px 6px rgba(0,0,0,.08)}
.gallery-intro{margin:0 24px;color:var(--pv-on-surface-var);max-width:72ch}
.gallery-tools label{display:grid;gap:4px;font-size:12px;font-weight:600}
.gallery-tools label:first-child{flex:1;min-width:min(100%,210px)}
.gallery-tools input,.gallery-tools select{font:inherit;font-size:14px;padding:8px 10px;
  border:1px solid var(--pv-outline-var);border-radius:8px;background:var(--pv-surface);
  color:var(--pv-on-surface);min-width:0}
.gallery-tools :focus-visible{outline:2px solid var(--pv-primary);outline-offset:2px}
.gallery-tools output{white-space:nowrap;margin:auto 0 8px;color:var(--pv-on-surface-var)}
.gallery-empty{padding:16px 24px;color:var(--pv-on-surface-var)}
.easy-card[hidden],.easy-section[hidden],.gallery-empty[hidden]{display:none!important}
.gallery-category{color:var(--pv-primary);font-size:15px}
@media(max-width:600px){
  .gallery-tools{margin:12px;gap:8px;position:static}
  .gallery-intro{margin:0 12px}
}
"""

CONTROLLER = """
(function () {
  'use strict';
  const entries = __ENTRIES__;
  const cards = Array.from(document.querySelectorAll('.easy-grid > .easy-card'));
  const sections = Array.from(document.querySelectorAll('.easy-grid > .easy-section'));
  const filter = document.getElementById('gallery-category');
  const search = document.getElementById('gallery-query');
  const status = document.getElementById('gallery-status');
  const empty = document.getElementById('gallery-empty');
  for (const section of sections) section.classList.add('gallery-category');

  function update() {
    const terms = search.value.trim().toLowerCase().split(/\\s+/).filter(Boolean);
    const visibleCategories = new Set();
    let results = 0;
    for (const entry of entries) {
      const match = (!filter.value || filter.value === entry.category)
        && terms.every(term => entry.search.includes(term));
      if (match) {
        ++results;
        visibleCategories.add(entry.category);
      }
      entry.cards.forEach(i => { cards[i].hidden = !match; });
    }
    for (const section of sections) section.hidden = !visibleCategories.has(section.textContent);
    status.textContent = '显示 ' + results + ' / ' + entries.length + ' 个案例';
    empty.hidden = results > 0;
    // Charts becoming visible may have been resized while their container was hidden.
    requestAnimationFrame(() => window.dispatchEvent(new Event('resize')));
  }
  search.addEventListener('input', update);
  filter.addEventListener('change', update);
  update();
})();
"""


def make_gallery():
    """Build the static page with no external assets, mutating no public API."""
    df = edv.sample_df(rows=720)
    cases = sorted(RECIPES, key=lambda recipe: CATEGORIES.index(recipe.category))
    charts, entries = [], []
    for case in cases:
        figure = case.build(df)
        group = figure.charts if isinstance(figure, edv.Dashboard) else [figure]
        first = group[0].spec
        first["code"] = case.source()
        first["subtitle"] = f"{case.key} · {case.note}"
        if len(group) > 1:
            caption = first.get("title") or first.get("label") or ""
            first["title"] = f"{case.title}｜{caption}" if caption else case.title
        else:
            first["title"] = case.title
        if case.key == "color_highlight":
            for item in group:
                item.palette(figure.palette)
        for chart in group:
            chart.spec["section"] = case.category
            # NumPy/BLAS builds can differ in the last bits of least-squares
            # coefficients. Keep the offline artifact byte-stable across builds.
            fit = chart.spec.get("fit")
            if fit:
                chart.spec["fit"] = {key: round(value, 10) for key, value in fit.items()}
        order = list(range(len(charts), len(charts) + len(group)))
        charts.extend(group)
        entries.append({
            "category": case.category,
            "search": f"{case.label} {case.category} {case.note}".casefold(),
            "cards": order,
        })
    document = edv.dashboard(
        *charts, title="easy_data_viz · 选图 Gallery", cols=2, card_style="card", hints=True,
    ).to_html(inline=True)
    options = '<option value="">全部任务</option>' + "".join(
        f'<option value="{escape(cat)}">{escape(cat)}</option>' for cat in CATEGORIES
    )
    filters = f"""
<p class="gallery-intro">先按分析任务或函数名找案例，再试交互。点卡片右上角「代码」查看并复制可运行的 Python。所有数据均为演示数据，页面可离线打开。</p>
<div class="gallery-tools" role="search" aria-label="筛选案例">
  <label for="gallery-query">搜索案例
    <input id="gallery-query" type="search" placeholder="如：同比、热力图、map_flow">
  </label>
  <label for="gallery-category">分析任务
    <select id="gallery-category">{options}</select>
  </label>
  <output id="gallery-status" role="status"></output>
</div>
<p class="gallery-empty" id="gallery-empty" hidden>没有匹配的案例。试试函数名，或清空分类和关键词。</p>
"""
    ctrl = CONTROLLER.replace("__ENTRIES__", json.dumps(entries, ensure_ascii=False).replace("<", "\\u003c"))
    return (document.replace("</head>", f"<style>{STYLE}</style>\n</head>", 1)
            .replace("</header>", "</header>\n" + filters, 1)
            .replace("\n</body>\n", f"\n<script>{ctrl}</script>\n</body>\n", 1))


def example_text(case, name):
    """Emit the same standalone recipe shown in the Gallery, saving instead of opening."""
    source = case.source("build")
    imports, body = source.split("\n\n", 1)
    # Keep multi-line calls intact rather than trying to parse their last line.
    build = "".join(f"    {line}\n" if line else "\n" for line in body.splitlines())
    return f'''"""示例：{case.title}。

{case.note}

从仓库根目录运行：python -m examples.charts.{name}
由 tools/build_gallery.py 生成，请修改 easy_data_viz/gallery/recipes.py。
"""
from pathlib import Path

{imports}


def build():
{build}    return figure


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "output" / "{name}.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    build().save(str(target))
    print(target)
'''


def outputs():
    document = make_gallery()
    yield ROOT / "gallery.html", document
    yield GALLERY_DIR / "gallery.html", document
    for case in RECIPES:
        if not case.scenario:
            name = "calendar_chart" if case.key == "calendar" else case.key
            yield EXAMPLE_DIR / f"{name}.py", example_text(case, name)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="只校验文件是否和生成器一致")
    args = parser.parse_args(argv)
    changed = []
    for path, content in outputs():
        encoded = content.encode("utf-8")
        if path.exists() and path.read_text(encoding="utf-8") == content:
            continue
        changed.append(path.relative_to(ROOT))
        if not args.check:
            path.write_bytes(encoded)
    if args.check and changed:
        print("需要重新生成：", ", ".join(map(str, changed)), file=sys.stderr)
        return 1
    print(f"Gallery：{len(RECIPES)} 个案例，{len(changed)} 个文件更新")
    return 0


if __name__ == "__main__":
    sys.exit(main())
