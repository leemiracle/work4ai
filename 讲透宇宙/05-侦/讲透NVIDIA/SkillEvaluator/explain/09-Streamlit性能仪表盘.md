# 09 · Streamlit 性能仪表盘族

## 角色定位

`reporting/` 下的四个 dashboard 文件构成一个可选的本地可视化层：`dashboard.py`（89 行，启动器）、`dashboard_ui/skillevaluator_dashboard.py`（14 行，入口脚本）、`dashboard_app.py`（417 行，UI 编排）、`dashboard_data.py`（873 行，数据解析与配对）。它的职责是把多轮 Tier 3 评测的 JSON 报告与本地 run 目录并置比较：跨 skill/model/harness/features 四维过滤（`_DIMENSIONS` dashboard_app.py:31），看 with/without skill 两臂的分数与 token/时长/成本差。定位是"性能对比"而非验证报告查看——标题就叫 "Skill performance"（dashboard_app.py:313）。依赖完全可选：`dashboard` extra 只有 `streamlit>=1.61,<2`（pyproject.toml:81-84，注释说明 server.allowedHosts 需 1.61），基础命令永不 import 它。

## 内部结构（带行号）

**启动器 dashboard.py**：`_APP` 指向 dashboard_ui 下的入口（dashboard.py:21，注释强调 Streamlit 会把脚本目录放 sys.path 首位，所以目录里只放这一个唯一命名文件）。`launch_dashboard`（:24）在缺 streamlit 时抛带完整安装指引的 ClickException（:26-32）。命令行构造（:36-58）全是防御性 flag：绑定 `127.0.0.1`（:43）、`maxUploadSize=16`（:47）、`fileWatcherType=none`（:49）、XSRF 开 CORS 开（:50-51）、`gatherUsageStats=false`（:54）、NVIDIA 绿主题色 `#76b900`（:55）。环境再叠一层 `STREAMLIT_SERVER_ALLOWED_HOSTS="127.0.0.1 localhost"`（:59）。信号处理（:61-83）把 SIGTERM/SIGHUP 转发给子进程防孤儿 Streamlit；Ctrl+C 分支（:70-79）先 SIGINT 再 terminate；被信号杀死的子进程按 shell 惯例返回 `128+N`（:88-89）。

**入口脚本**：`skillevaluator_dashboard.py:12-14` 只做 `main(sys.argv[1:])`——docstring（:6-8）点明唯一命名是为了不遮蔽标准库。

**UI 层 dashboard_app.py**：常量区 `_MAX_UPLOAD_BYTES=16_000_000`（:32）、`_CACHE_ENTRIES=64`（:33）、三条件名映射 with/without/adverse（:34）、六个 usage 指标（:35）。缓存入口 `_load_path_cached`/`_parse_upload_cached`（:108/:115）带 `_input_fingerprint`（:98，dev/ino/mtime 三元组）做失效键。`main`（:310-417）流程：上传器限 JSON 且 help 文案明示 16 MB（:316-322）→ CLI 路径与上传合并，**深路径先加载**（:341-343，注释解释目录指纹抓不到内部文件原地重写，深者新、让 dedupe 保留新行）→ 相同 digest 的重复上传跳过（:358-364）→ `dedupe_rows`（:368）→ 告示区用 `st.text` 渲染（:374-377，注释：st.text 不解析 Markdown 也不解析 HTML）→ 四指标卡 Runs/Skills/Condition rows/Scored rows（:395-399）→ Performance 与 With vs without skill 双 tab（:409-413）。

**数据层 dashboard_data.py**：限额常量群——单文件 16 MiB（`_MAX_FILE_BYTES` :31）、1000 文件（:32）、20000 路径（:33）、native trials 上限 512/4096 条目（:37-38）、目录/发现两级截断提示（:39-40）。`_PAIRING_IDENTITY`（:30）在 skill/model/harness/features 之外再拼 `_report_index/_agent_key/_feature_key`，是配对的唯一键。`parse_dashboard_report`（:297）把 JSON 报告拍平成 condition rows；旧版语义修正：`_ZERO_TOKEN_COUNTERS_FIXED_IN = Version("0.5.0")`（:45）配合 `_zero_encodes_missing_tokens`（:222）把 0.5.0 前的零 token 计数解释为"缺失"而非真实为零。核心 `comparison_rows`（:488-546）：按配对键分组（:493），单臂缺失标 `missing condition`（:499-500），同臂重复标 `ambiguous duplicate conditions`（:502-504）；双臂齐全还要 `_complete` 互真、`_trial_keys`/`_dataset_digest`/`_attempt_policy` 三者相等才算 `comparable`（:507-514）；with 臂 `never_activated` 则降级 `inconclusive`——注释（:517-519）明说"从未激活技能的完整 run 无法确立 lift"。delta 计算优先采用评测器自己算的 `_score_lift`（:536-537），usage 类指标额外给百分比变化（:539-544）。`_read_json`（:549-557）读前先 stat 拒绝非普通文件与超限文件。

## 外部连接

入口是 `skillevaluator dashboard PATH…` CLI 命令（tests/reporting/test_dashboard_cli.py 守护命令面）。上游数据两种：Tier 3 JSON 报告（JSONReporter 输出）与 Harbor 本地 run 目录（`_load_native` dashboard_data.py:635 解析 trajectory，`_safe_native_path` :560 做路径逃逸检查）。用户文档 `docs/performance-dashboard.mdx`。守护测试六件：test_dashboard_app/cli/contract/data/entry/activation_regressions 外加 test_chart_dependency.py（锁图表依赖变更）。

## 数据流

CLI 路径 + 侧栏上传 → `load_dashboard_path`/`_parse_upload_cached` → `DashboardData.rows`（每行一个 run×agent×condition×feature 组合）→ dedupe → 四维过滤 + status/condition 过滤（dashboard_app.py:383-390）→ Performance tab 直接展示行（`_show_performance` :213），Comparison tab 现算 `comparison_rows` → 表格 + CSV 导出（`rows_csv` :124）。所有行级未知值保持空白并配统一 caption 解释（dashboard_app.py:400-402）。

## 设计决策

1. **可选依赖隔离**：dashboard extra 与基础包彻底解耦，缺依赖时报错给安装命令而不是 import 崩溃（dashboard.py:26-32）。
2. **回环锁定**：地址、allowed hosts 双重限 127.0.0.1（dashboard.py:43/:59），遥测关闭（:54）——评测报告可能含敏感数据，不给外发面。
3. **配对严格性**：lift 只在"同一 run 同一配置双臂齐全且 coverage/digest/policy 全等"时计算（dashboard_data.py:507-514），宁缺勿假。
4. **never_activated ≠ 0 lift**：技能从未被调用时绝对分数仍展示但 lift 判 inconclusive（:516-521），防止"没激活=没提升"的语义误导。
5. **防御性渲染**：告示走 st.text（不解析任何标记语言，dashboard_app.py:377），限额层层设卡（16MB/1000 文件/512 trials）。
6. **指纹缓存 + 深路径优先**：dev/ino/mtime 失效键（:98）与加载顺序技巧（:341-343）共同保证重叠输入不产生幽灵旧行。

## 新人提示

- 本地起仪表盘：`skillevaluator dashboard <run目录或json>`；端口被占用时换 `--port`（dashboard.py:84-87 的报错提示）。
- 想看 lift 为何是空白，读 comparison_reason 列——missing condition/ambiguous/inconclusive 三种原因各有专门文案。
- 添加新的 usage 指标要同时动 `_USAGE`（dashboard_data.py:28）、`_USAGE_METRICS`（dashboard_app.py:35）和两处 column config。
- 老报告（<0.5.0）token 全零不是真的零，是缺数据——仪表盘已按 `_ZERO_TOKEN_COUNTERS_FIXED_IN` 处理，别在数据层再"修复"一次。
- 契约测试 test_dashboard_contract.py 锁住行 schema，改字段名先跑它。
