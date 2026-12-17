# 参与 easy_data_viz 开发

在分支修改并通过 PR 提交。请把行为变化、复现步骤和实际跑过的验证写进 PR 描述。

```bash
python -m pip install -e .
python tests/test_easy.py
python tools/check_docs.py
```

图表改动首先定位现有 Python 入口、数据准备、前端 builder 和实际渲染容器。API 校验改动应覆盖错误输入；联动和渲染改动应额外用真实浏览器验证。在无浏览器的环境中，只通过 Python 测试不能证明交互正常。

| 修改内容 | 同步内容 |
| --- | --- |
| Python 公共接口 | `docs/api/`、签名检查、可运行示例、机器目录 |
| Gallery 及图表示例 | `tools/build_gallery.py` 的源定义及两个生成的 HTML |
| AI 写图工作流 | `.agents/skills/easy-data-viz/` 与 `docs/AI_GUIDE.md` |
| 新增 JS builder | [扩展契约](docs/EXTRA_CHARTS.md)、主题、空态和浏览器测试 |

```bash
python tools/build_gallery.py
python tools/gen_ai_doc.py             # 只生成机器可读目录
python -m pip wheel . --no-deps --no-build-isolation -w dist
```

请用演示数据复现，不要把公司的订单、账号、密钥或含有这些数据的 HTML 提交到仓库。文档写用户可以实际复现的能力，不以篇幅或展示卡数量作为完整度判断。
