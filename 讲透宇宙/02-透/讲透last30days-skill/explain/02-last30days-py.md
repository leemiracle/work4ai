# 02 · scripts/last30days.py — CLI 入口与宿主协议层

## 角色定位
1036 行的唯一 CLI 入口，但它的真正身份是**宿主 LLM 与引擎之间的协议层**：SKILL.md 教 Claude/Gemini/Codex 怎么组命令行，本文件负责把这些旗标翻译成 pipeline.run() 的参数，并把 Report 按宿主要求的口径吐回去。上游是宿主 shell，下游是 pipeline/store/render。

## 内部结构
四段式：①运行时护栏——`ensure_supported_python`（:21）版本门、`register_child_pid/unregister/_cleanup_children`（:51-61）子进程注册与 atexit 清理；②IO 层——`slugify`（:93）、`save_output`（:98）、`emit_output`（:129）、`emit_comparison_output`（:149）、`read_synthesis_file`（:207，把宿主写的 markdown 综合嵌进 HTML 输出）、`persist_report`（:215，落 SQLite）；③参数学——`build_parser`（:238）约 30 个旗标；④编排——`parse_competitors_plan`（:315）解析竞品计划 JSON、`subrun_kwargs_for`（:367）子运行参数投影、`resolve_competitors_args`（:427）三态解析、`_show_runtime_ui`（:500）、`_write_last_run`（:538）、`main`（:556）。

## 外部连接
`--emit` 五口径（:241：compact/json/context/md/html）分别接 render.py 的对应渲染器；`--plan`（:258）接 planner 的外部计划通道（支持 JSON 串或文件路径）；`--store`（:250）触发 persist_report→store.py；`--mock`（:246）接 fixtures 离线流；`--auto-resolve`（:272）接 resolve.py 引擎侧预研；`--x-handle/--x-related`（:251-252）与 `--subreddits/--tiktok-hashtags/--tiktok-creators/--ig-creators`（:260-263）、`--github-user/--github-repo`（:274-275）是预解析结果的定向注入面。

## 数据流
main() 主线：解析旗标 → 竞品模式则 parse_competitors_plan+fanout 并行子运行（每个子运行经 `subrun_kwargs_for` 裁参，internal_subrun 抑制 LAW 7 警告）→ 单实体则直调 pipeline.run() → 拿到 Report 后三路出口：`emit_output` 渲染到 stdout、`save_output` 按 slug 写盘（含 --save-suffix :259 定制文件名）、`persist_report` 落库；`_write_last_run`（:538）写 .last-run 状态文件供 watchlist/briefing 对账。

## 设计决策
① **--plan 双形态**（JSON 串或文件路径，:258）：宿主 LLM 小计划直接内联、大计划写 tmpfile，是 SKILL.md Step 0.75 协议的落地；② **子进程登记簿**（:51-61）：引擎会 spawn curl/yt-dlp 等子进程，atexit 统一收割防僵尸——被杀时也要干净；③ **`--emit` 默认 compact**（:241）：证据簇优先给宿主自己组织语言，人读口径（md/html）是显式 opt-in；④ Python 版本护栏（:21）宁可拒跑不可语义漂移——老版本 dataclass/typing 行为差异会静默产出错数据。

## 新人提示
看懂本文件先读 SKILL.md:887（Research Execution 节）——那边解释每个旗标"何时该用"；本文件只管"怎么解析"。竞品模式三函数是一条链：`parse_competitors_plan`（:315）解析 JSON 计划 → `resolve_competitors_args`（:427）三态裁定（显式列表/自动发现/关闭）→ `subrun_kwargs_for`（:367）为每个子实体裁剪参数（internal_subrun=True 抑制 LAW 7 警告——子运行是引擎内部行为而非宿主缺位）。排错路径：`--diagnose`（:247）环境体检 → `--mock`（:246）纯离线链路 → `--debug`（:245）HTTP 日志。改旗标名要三函数+SKILL.md 文档同步，test_cli_competitors.py 会抓协议漂移。
