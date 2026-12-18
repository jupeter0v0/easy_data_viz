"""Native Streamlit grid adapter. No Streamlit import during HTML export."""
from math import gcd

from . import render


def placements(plan):
    """Emit cells in scan order, with explicit gaps for st.grid auto-placement."""
    starts = {(r, c): (i, h, w) for i, (r, c, h, w) in enumerate(plan["cells"])}
    occupied = {(y, x) for r, c, h, w in plan["cells"]
                 for y in range(r, r+h) for x in range(c, c+w)}
    for r in range(plan["rows"]):
        c = 0
        while c < plan["cols"]:
            if (r, c) in starts:
                i, h, w = starts[r, c]
                yield i, h, w
                c += w
            elif (r, c) in occupied:
                c += 1
            else:
                start = c
                while c < plan["cols"] and (r, c) not in occupied:
                    c += 1
                yield None, 1, c-start


def compact_rows(plan):
    """Keep ratios but avoid narrow orphan cells when st.grid wraps on phones.

    Only independent, fully occupied rows can be reduced. Gaps and row spans
    need the original shared tracks.
    """
    rows = [[] for _ in range(plan["rows"])]
    for i, (r, c, h, w) in enumerate(plan["cells"]):
        if h != 1:
            return None
        rows[r].append((c, i, w))
    result = []
    for row in rows:
        if sum(w for _, _, w in row) != plan["cols"]:
            return None
        unit = plan["cols"]
        for _, _, w in row:
            unit = gcd(unit, w)
        result.append((plan["cols"] // unit, [(i, w // unit) for _, i, w in sorted(row)]))
    return result


def prepare_cell(fragment, cell):
    """Give independently mounted charts one filter strip and one reset control."""
    board, index, first, last, linked = cell
    page = fragment["page"]
    spec = page["charts"][0]
    page["nativeCell"] = True
    spec["_nativeBoard"] = board
    spec["id"] += "-" + str(index)
    if page["selection"]:
        page["selection"]["id"] = spec["id"]
    variant = {"glass": " is-glass", "plain": " is-plain"}.get(page["cardStyle"], "")
    content = ['<div class="easy-root easy-native%s" data-easy-board="%s">' % (variant, board)]
    if first and linked:
        content.append('<div class="easy-filters" id="easy-filters" aria-live="polite" style="display:none"></div>')
    content.append(render._grid_markup([spec], None, 1))
    if last:
        content.append(render._footbar_html())
    fragment["html"] = "".join(content) + "</div>"


def render_grid(charts, layout, direction, grid, *, title, desc, key, height, **options):
    import streamlit as st
    from .streamlit_v2 import _payload_signature, render_dashboard

    plan = render._prepare_layout([c.spec for c in charts], layout, direction, grid)
    if not hasattr(st, "grid"):
        raise RuntimeError("自由布局需要 Streamlit 1.68 或更高版本")
    if plan["cols"] > 24:
        raise ValueError("Streamlit 网格最多支持 24 列")
    group = _payload_signature(charts, {"key": key, "title": title, "plan": plan})[:16]
    linked = any(c.spec.get("link") for c in charts)
    results = []
    if title:
        st.subheader(title)
    if desc:
        st.caption(desc)

    def place(index):
        subkey = None if key is None else "%s-cell-%s" % (key, index)
        result = render_dashboard([charts[index]], cols=1, key=subkey,
                                  _cell=(group, index, not results, len(results) == len(charts)-1, linked),
                                  **options)
        results.append(result)

    def native(columns):
        if not 1 <= columns <= 24:
            raise ValueError("Streamlit 网格最多支持 24 列")
        return st.grid(columns, min_column_width=min(240, max(45, 730 // columns - 16)),
                       gap=16, wrap=True, dense=False)

    def draw():
        if plan["mode"] == "span":
            bands = compact_rows(plan)
            if bands:
                for columns, row in bands:
                    container = native(columns)
                    for index, width in row:
                        with container.cell(column_span=width):
                            place(index)
                return
            container = native(plan["cols"])
            for index, rows, cols in placements(plan):
                with container.cell(column_span=cols, row_span=rows):
                    if index is None:
                        st.space(1)
                    else:
                        place(index)
        elif plan["direction"] == "v":
            offset = 0
            for count in plan["counts"]:
                if offset >= len(charts):
                    break
                container = native(count)
                for i in range(offset, min(offset+count, len(charts))):
                    with container.cell():
                        place(i)
                offset += count
        else:
            container = native(plan["cols"])
            offset = 0
            for count in plan["counts"]:
                if offset >= len(charts):
                    break
                with container.cell():
                    for i in range(offset, min(offset+count, len(charts))):
                        place(i)
                offset += count

    if height is None:
        draw()
    else:
        with st.container(height=int(height), border=False):
            draw()
    return next((r for r in results if getattr(r, "select", None)), results[0])
