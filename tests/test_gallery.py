"""Contract checks for the Gallery's catalog and generated examples."""
import importlib
import inspect
from pathlib import Path

import eazy_data_viz as edv
from eazy_data_viz.gallery.recipes import RECIPES, select_recipes
from tools.build_gallery import make_gallery

ROOT = Path(__file__).resolve().parents[1]


def test_catalog_covers_public_chart_entry_points():
    expected = {
        name for name in edv.__all__
        if inspect.isfunction(getattr(edv, name))
        and inspect.signature(getattr(edv, name)).return_annotation in ("Chart", edv.Chart)
    }
    assert {item.key for item in RECIPES if not item.scenario} == expected
    assert len({item.key for item in RECIPES}) == len(RECIPES)
    assert [item.key for item in select_recipes("地图", "map_flow 城市")] == ["map_flow"]
    assert not select_recipes("核心指标", "map_flow")


def test_all_copyable_recipes_and_examples_are_executable():
    demos = edv.sample_df(rows=720)
    for recipe in RECIPES:
        compiled = compile(recipe.source("build"), f"gallery:{recipe.key}", "exec")
        namespace = {}
        # Static, first-party factory source; no input is evaluated.
        exec(compiled, namespace)
        expected = recipe.build(demos).to_html()
        assert namespace["figure"].to_html() == expected, recipe.key
        if not recipe.scenario:
            script = "calendar_chart" if recipe.key == "calendar" else recipe.key
            module = importlib.import_module(f"examples.charts.{script}")
            assert module.build().to_html() == expected, script


def test_checked_in_offline_gallery_matches_generator():
    html = make_gallery()
    files = [ROOT / "gallery.html", ROOT / "eazy_data_viz" / "gallery" / "gallery.html"]
    assert all(f.read_text(encoding="utf-8") == html for f in files)
    assert 'id="gallery-query"' in html
    assert "<script src=" not in html
