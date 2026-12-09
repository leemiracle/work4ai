# explain-11 · 可视化层与前端 interpret-inline

> 覆盖图谱层 13 的 provider 部分、层 14（visual可视化层，8 文件）、层 15（前端interpret-inline，7 文件）：`provider/{__init__.py,_environment.py,_visualize.py}`、`visual/{__init__.py,_inline.py,_interactive.py,_udash.py,dashboard.py,plot.py}`、`visual/assets/{udash.css,udash.js}`、`shared/vis/{.babelrc,CONTRIBUTING.md,README.md,package.json,src/index.js,src/styles.scss,webpack.config.js}`。

## 1 角色定位

解释的「最后一公里」：把 `FeatureValueExplanation` 族对象变成用户看得见的交互图。三段接力——`visual/_interactive.py` 的 `show()` 是公共入口（选择用哪个 provider）；`provider/` 探测宿主环境并四选一（Inline/Preserve/Dash/Auto）；`visual/_inline.py` 产 HTML+JS 引用、`shared/vis/` 的 interpret-inline 包（UMD bundle）在浏览器端把 JSON 渲染成 plotly/cytoscape 图。另有一条 plotly 静态图支线（`visual/plot.py`）与一条 Dash 服务器支线（`_udash.py`/`dashboard.py`，装在 `interpret` 壳包里）。

## 2 内部结构

**公共入口 `_interactive.py`（11 个顶层函数，现读）**：`:16` `get_visualize_provider` / `:25` `set_visualize_provider`（全局 provider 注册）＋服务器六件 `:40` `set_show_addr` / `:51` `get_show_addr` / `:65` `shutdown_show_server` / `:77` `status_show_server` / `:94` `init_show_server` / `:164` `show_link` ＋核心 `:137` `show`（默认 key=-1 即 Summary 页）与 `:192` `preserve`（落盘 HTML）；`:125` `_get_integer_key` 辅助。`visual/__init__.py` 仅版权。

**provider 子包**：`provider/__init__.py` 导出五个类；现读 `provider/_visualize.py` 的类布局——`:23` `VisualizeProvider`（ABC，唯一抽象方法 `:25` `render`）、`:29` `AutoVisualizeProvider`（惰性初始化 `:38` `_lazy_initialize`，在 `:46`/`:59` 按环境把 `js_url=JS_URL` 传给 Inline 或 Dash）、`:80` `PreserveProvider`、`:157` `DashProvider`、`:216` `InlineProvider`。**注意类名是 `InlineProvider`/`DashProvider`/`PreserveProvider`**（实现全在 `_visualize.py`，不在 `visual/` 层）。`:18` 定义 `JS_URL = f"https://unpkg.com/@interpretml/interpret-inline@{__version__}/dist/interpret-inline.js"`——**notebook 默认从 unpkg CDN 按版本拉 bundle**，断网环境需自托管再传 `js_url`。

**环境探测 `_environment.py`**：现读共 **11 个 `_detect_*`**——`:16` `_detect_ipython`、`:33` `_detect_ipython_zmq`、`:55` `_detect_colab`、`:59` `_detect_binder`、`:63` `_detect_sagemaker`、`:67` `_detect_kaggle`、`:71` `_detect_azure_notebook`、`:75` `_detect_azureml`、`:87` `_detect_vscode`、`:91` `_detect_databricks`、`:109` `_detect_azure_synapse`；`:153` `class EnvironmentDetector` 的 `:171` `detect()` 汇总；`:117-121` `ENV_DETECTED` 枚举与 `:124-150` `is_cloud_env` 三态分类（cloud_env 名单 `:130-139`）。

**内联渲染 `_inline.py`**：`:47` `_build_cytoscape_json`（图/热力视图的 cytoscape 结构）、`:57` `_build_viz_figure`（plotly figure，供 Dash 与静态线复用）、`:130` `_build_javascript`（`:131` js_url 缺省回退、`:155` `<script src=...>` 注入）、`:198` `_render_databricks`、`:221` `render`——现读 render 的环境分派：`:236-237` Databricks 专路、`:238-243` Colab/AzureML/Synapse 走 `display(HTML(...))`、`:244-249` Streamlit 走 `components.html`（streamlit 分支存在但 `_environment.py` 无对应 `_detect_`，env 串由外部注入）、`:250` 起普通 Jupyter 首次注入 init_js。`viz_obj` 由 `_build_viz_obj`（`:230` 调用）构造，键名与前端 `shared/vis/src/index.js` 的 `explanations/selector` 约定对齐。

**Dash 支线**：`visual/_udash.py:31` `class UDash(dash.Dash)`（938 行）——`:82` `generate_app_mini`（单解释小面板）、`:332` `generate_app_full`（多解释仪表盘）、`:879` `generate_app`；`visual/dashboard.py:38` `class AppRunner`（起服务、管理端口）与 `:189` `class DispatcherApp`（URL 路由多仪表盘）；`visual/assets/udash.css`（638 行样式）与 `udash.js`（18 行小脚本）是 Dash 静态资产。

**plotly 静态支线 `visual/plot.py`**：`:42` `plot_performance_curve`、`:101` `plot_calibration_curve`、`:151` `plot_continuous_bar`、`:302` `plot_density`、`:409` `plot_line`、`:490` `plot_bar`、`:568` `plot_horizontal_bar`、`:705` `plot_pairwise_heatmap`、`:801` `rules_to_html`（决策列表专用）等 20+ 函数——`_build_viz_figure` 的绘图字典。

**前端 `shared/vis/`**：`package.json:2` 包名 `@interpretml/interpret-inline`、`:3` 版本 0.7.8（与 Python 同版）、`:9-14` scripts（`:12` `build-prod`＝webpack production、`:10` clean 删 `dist/interpret-inline.js`）、`:20-23` 依赖 cytoscape + plotly.js-cartesian-dist-min；`:18` repository.directory 仍写旧路径 `python/interpret-core/js`（已迁移未更）。**入口 `src/index.js` 现读**：`:6` `import Plotly from "plotly.js-cartesian-dist-min"`、`:7` `import cytoscape from "cytoscape"`、`:8` `import "./styles.scss"`——三导入即三渲染后端；`:10-26` `buildOptions(selector)` 组下拉选项（`:14` 恒插入 `value:-1` 的 Summary 项，`:17-22` 逐条目拼 `label`，`:18` 每条只取前 3 列元数据防溢出）；`:28` `renderContent(container, helpContainer, titleEl, explanations, selectedOption)` 是渲染主循环（`:29-30` 先清空两个容器再重建）。**构建配置**：`webpack.config.js:10` `entry: "./src/index.js"`、`:11-17` `output`（`:13` `filename: "interpret-inline.js"`、`:14` `library: "interpret-inline"`、`:15` `libraryTarget: "umd"`、`:16` `umdNamedDefine: true`）、`:21-23` babel-loader（exclude node_modules）、`:26-27` scss 三 loader 链（style/css/sass）；`.babelrc:2-8` 仅 `@babel/preset-env` 且 `:6` `"modules": false`——把模块形态留给 webpack，保 tree-shaking。`src/styles.scss` 样式源；`README.md:7` 明言「This package is not designed to be used standalone.」；`CONTRIBUTING.md` 讲构建 interpret-inline.js 的前置与步骤。Dash 静态资产两件也在本层管辖：`visual/assets/udash.css`（`:1-4` 版权头起的 638 行样式，Dash 按目录约定自动挂载 `assets/`）与 `visual/assets/udash.js`（`:6` 注释自述用途——修表格宽度只在 resize 时刷新的问题，全文件仅 18 行）。

## 3 外部连接

- `__init__.py:7` 把 `show/preserve/...` 从 `_interactive` 提升为顶层 API。
- `provider/_visualize.py:8` 依赖 `_environment` 的 `EnvironmentDetector`；`:7` 引 `__version__` 拼 CDN URL。
- 前端 bundle 双供给：开发/离线用 `Makefile:84` `build-javascript` 拷贝的本地文件，notebook 默认 unpkg CDN（`_visualize.py:18`）。
- `visual/plot.py` 的 figure 被 `_inline.py:57` `_build_viz_figure` 与 `_udash.py` 共用。

## 4 数据流

`show(explanation)`（`_interactive.py:137`）→ 取全局 provider（默认 `AutoVisualizeProvider`）→ `EnvironmentDetector.detect()`（`_environment.py:171`）得 env 串 → Auto 在 `:46`（普通 Jupyter → InlineProvider）或 `:59`（Dash 路线）二选一并传 `JS_URL` → `InlineProvider.render` → `visual/_inline.py:221` `render`：`_build_viz_obj`（`:230`）把 explanation 转成 `{explanations, selector}` JSON → `_build_javascript`（`:130`）生成 init+body 脚本 → 按环境选注入方式（`:236-250`）→ 浏览器加载 interpret-inline.js 后按 selector 渲染 plotly/cytoscape。Dash 路线：`AppRunner`（`dashboard.py:38`）起服务 → `UDash.generate_app_full`（`_udash.py:332`）组页面 → `DispatcherApp`（`:189`）路由。

## 5 设计决策

1. **provider 抽象 + 全局单例**：`set_visualize_provider`（`:25`）让宿主应用（如自研平台）整体替换渲染策略而不改用户代码；Auto 的惰性初始化（`_visualize.py:38`）把环境探测成本推迟到第一次 show。
2. **CDN 优先的 bundle 策略**：`JS_URL`（`:18`）按 `__version__` 钉死 unpkg 版本——发布即生效、无需随包分发 1MB+ JS；代价是断网/内网必须手动传 `js_url`。
3. **一份 JSON 契约跨三端**：`viz_obj` 键名同时被 inline JS（`src/index.js`）、Dash（`_udash.py`）、plotly figure（`plot.py`）消费——改契约要三处同步，是最脆的接缝。
4. **环境探测白名单式三态分类**：`is_cloud_env`（`:124-150`）显式列 cloud/non-cloud 名单而非启发式——新环境（如 streamlit）出现时分支散落在 `render`（`_inline.py:244`）而非探测层，属已知债。
5. **前端单文件 UMD**：webpack 输出零依赖选择的 UMD（`webpack.config.js:14-16` 的 library/libraryTarget/umdNamedDefine）——任何 notebook 的 script 标签都能加载，不做模块系统假设；`.babelrc:6` 的 `"modules": false` 把 ES 模块保留到 webpack 端做 tree-shaking，plotly+cytoscape 的体积压力全靠这一行压。
6. **下拉选项在前端重组而非后端预拼**：`src/index.js:10-26` 的 `buildOptions` 从 selector 数据现场生成 Summary＋逐条目选项（`:14` 的 `value:-1` 与 Python 侧 `_interactive.py:137` `show` 默认 `key=-1` 是同一个约定）——Python 只发数据不发 UI 结构，同一份 Explanation 可以被 inline/Dash 两种前端各自组织界面。

## 6 新人提示

- 图不显示先查三件事：`js_url` 可达性（CDN/内网）、`detected_envs` 是否命中预期分支（`_inline.py:236-250`）、`viz_obj` 契约键名。
- 离线部署：`make build-javascript` 后把 `dist/interpret-inline.js` 放到可访问处，`show(..., js_url="http://内网/interpret-inline.js")`——provider 层 `InlineProvider` 也接受同参。
- 加新图表类型：改 `visual/plot.py`（figure 工厂）＋ `src/index.js`（前端分发）＋ `_build_viz_obj` 契约，三处缺一前端就白屏。
- `package.json:18` 的旧 directory 路径别照抄——前端实际在 `shared/vis/`。
- `preserve`（`:192`）是回归测试与报告归档的利器：落盘 HTML 自包含脚本引用，可直接邮件附件。
- 前端白屏排查顺序：`shared/vis/webpack.config.js:13` 的产物名有没有被 CDN URL 命中（`provider/_visualize.py:18`）→ `src/index.js:6-8` 三导入是否在所用版本都存在 → `buildOptions`（`:10`）收到的 selector 是否为空数组。
- 改样式别去动 `dist/interpret-inline.js`——那是 `src/styles.scss` 经 `webpack.config.js:26-27` 三 loader 链的产物，改源码重跑 `npm run build-prod`（`package.json:12`）。
- Dash 表格列宽抽搐是已知小毛病，`visual/assets/udash.js:6` 的注释就是它的补丁说明——别重复造轮子。
