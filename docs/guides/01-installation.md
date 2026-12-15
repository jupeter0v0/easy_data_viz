# 安装与验证

从源码 checkout 安装。安装哪一组依赖，取决于图最终在哪里打开。

```bash
git clone https://github.com/jupeter0v0/eazy_data_viz.git
cd eazy_data_viz
python -m venv .venv
```

激活环境：macOS/Linux 用 `source .venv/bin/activate`；Windows PowerShell 用 `.venv\Scripts\Activate.ps1`。

| 用途 | 命令 |
| --- | --- |
| Python 脚本输出 HTML | `python -m pip install .` |
| 在 Notebook 内嵌图表 | `python -m pip install ".[notebook]"` |
| 嵌入 Streamlit | `python -m pip install ".[streamlit]"` |
| 修改本仓库源码并立即生效 | `python -m pip install -e .` |

核心声明的最低要求为 Python 3.8 和 pandas 1.3；额外依赖的版本还需要与当前 Python 匹配。全新环境可优先选 Python 3.11 或 3.12。Streamlit extra 声明 `streamlit>=1.50`；显式使用 v2 前请运行 `edv.streamlit_available()`。

```bash
python -c "import eazy_data_viz as e; print(e.__version__); print(e.sample_df(12).shape)"
```

仅浏览现成画廊不需要安装：直接在浏览器打开仓库根目录的 `gallery.html`。
