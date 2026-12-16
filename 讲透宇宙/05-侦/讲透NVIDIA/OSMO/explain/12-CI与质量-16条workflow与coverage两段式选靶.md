# 12 CI 与质量：16 条 workflow、coverage 两段式选靶与 criticality_scorer 内嵌 AST 重扫器

## 角色定位

OSMO 的质量体系由 `.github/workflows/` 下 16 条 YAML（`ls | wc -l` 实证）加上仓库根的 `codecov.yml` 与 testbot 工具箱（07 篇）构成。按职能分四组：**代码质量**（pr-checks 主门禁 + coverage 覆盖率采集）、**LLM 自动化**（testbot 三条，见 07 篇）、**部署验证**（deployment-test/helm-chart-lint/oetf-kind，见 11 篇）、**仓库卫生**（docs-deploy/draft-release-notes/label-external/pr-description-check/sync-feature-branches/sync-release-body/update-distroless-images/update-submodule）。本篇聚焦两块最有移植价值的资产：路径感知的 PR 门禁结构，以及 testbot 的 coverage 目标两段式选择——特别是其中内嵌的 AST 重扫器，它解决了一个所有仓库都会遇到的问题："不跑完整构建，怎么知道谁被谁 import"。

## 内部结构

**pr-checks.yaml 的三通道路由**：首个 job `check-paths`（`pr-checks.yaml:33`）用 dorny/paths-filter v3.0.2（`:46`）产出 ci/docs/ui 三个输出（`:51` 起 filters 块）：ci 通道匹配 workflow/BUILD/MODULE.bazel/bzl/src/run，docs 通道匹配 docs/cookbook，ui 通道匹配 src/ui——后续 job 各自按 `needs` 里拿到的输出决定是否跑。这一个结构决定了"改文档不触发 bazel、改 UI 不触发 Go 测试"的成本纪律。全量 fetch-depth: 0 保证 diff 检测准确（checkout 步注释）。

**coverage.yaml 的双栈采集**：内部 job 跑在 self-hosted runner（internal-ci），核心一步 `bazel coverage --config=ci` 带远程缓存与 Docker-in-Docker 环境变量，目标通配 `//...` 全仓（`coverage.yaml:125-133`），随后 codecov-action v5.5.3 上传（`:135-137`，`if: always() && !cancelled()` 保证失败也传）；UI job 单独用 pnpm+Node 缓存跑 vitest 覆盖（`:173` 起 pnpm/action-setup、`:183` 附近 pnpm-lock 缓存路径）。上传端 codecov.yml 当前把 project/patch 两级 status 都设为 `informational: true`（`codecov.yml:17-26`）——注释明说"初始阶段非阻塞，基线稳定后再设阈值"，即覆盖率先观察后执法的渐进策略。

**两段式选靶**（testbot 每次运行的第一步）：Stage 1 是 `criticality_scorer.py`（588 行）的纯启发式排序。三路信号：tier（路径前缀分桶，`TIER_PREFIXES` 13 条：src/lib/、src/utils/、src/runtime/pkg/=0 最关键，service/core=1，cli/runtime cmd=2，支撑服务与 operator=3，其余落到 `DEFAULT_TIER=4`，`criticality_scorer.py:61-76`）、fan_in（仓内反向 import 数）、churn（近 6 个月提交数，`CHURN_SINCE`，`:90`）。权重冻结在 dataclass：tier=1.0、fan_in=2.5、churn=0.8（`:99-111`）——fan_in 主导的理由写在 README："依赖中心性是最耐久的信号，hub 几年不变，而覆盖率和 churn 周周浮动"。合成公式是乘法：`criticality × coverage_gap`，其中 coverage_gap 又含 `log(min(uncovered,500)+1)` 的封顶对数；README 直接给出反例论证——满覆盖的 hub 得 0 分（没得测），0% 覆盖的琐碎文件 criticality 项太小也上不来，**两个信号必须同时在场**才可能高分（`testbot/README.md:196-219`）。过滤器链：复用 coverage_targets 的 IGNORE_PATTERNS，再剔 MIN_LOC<30 的小文件（`:88`、`:483`），shortlist 默认 20 条（`:533`）交给 Stage 2。Stage 2 是 `select_targets_agent.py` 的 LLM picker：只给 `Read,Glob,Grep` 三工具（`:45`，纯只读）、30 turn 上限（`:43`）、600 秒超时，要求读每个候选的源码后输出 fenced JSON `{targets:[{file_path,reason}]}`，解析靠正则 `JSON_BLOCK_RE` 且"不做任意散文的恢复"（`:48-52` 注释）；选靶理由最终会进 PR 描述供人审。

## 外部连接

**内嵌 AST 重扫器**是 Stage 1 的发动机，也是本仓"自建依赖分析"的关键件。OSMO 的 fan_in 不能靠 bazel query（选靶跑在轻量 CI job 里不做完整构建），于是 criticality_scorer 自己扫：Python 侧 `_python_imports`（`:205`）用标准库 `ast.parse`+`ast.walk`（`:226`、`:231`）把 import 收进两个集合——`direct`（可能解析到单文件的点名字）与 `package_use`（importer 当值绑定、可能访问其属性的包名），并刻意排除 `from X import Y` 里的源 X（importer 从不把 X 当值用，给 X 的再导出面记分就是噪声，`:210-227` 的 docstring 论证）；`_re_export_targets`（`:247`）再解析所有 `__init__.py` 的相对导入再导出，把 `from src.lib.data.storage import Client` 这种调用正确记到实现文件头上，`<sub>.py` 优先、回落 `<sub>/__init__.py`。Go 侧 `_go_imports`（`:360`）用行级状态机正则解析 `import ( ... )` 块与单行 import——注释直言"不需要完整 parser"。这套扫描器补齐了 fan_in 信号的原料，是"轻量 CI 环境下做依赖分析"的完整参考实现。

testbot 主 workflow 五个 job 的流水（`testbot.yaml:69/110/184/249/322`：preflight→select-targets→generate-tests→review-tests→publish）已在 07 篇详述，这里只点 CI 视角的关键：`cancel-in-progress: false`（`:66`）——testbot 运行不因新 push 被取消（生成中途取消=浪费已花的模型调用），与 pr-checks 的 `cancel-in-progress: true` 形成对照。

## 数据流

一次 scheduled 运行里覆盖率数据的三段旅程：coverage workflow 日常跑 bazel+vitest 采集 → codecov 平台聚合为 per-file 覆盖率 → testbot 选靶时 `fetch_codecov_report` 拉报告，与 AST 扫描的 fan_in、git log 的 churn、路径 tier 四路合成 shortlist → LLM picker 精选 1-3 个 → targets_meta.json 进生成管线。PR 侧的质量流：PR 开出 → pr-description-check 查描述规范、label-external 标外部贡献 → paths-filter 算三通道 → ci 通道跑 bazel 测试（pr-checks 的 ci-public/internal job），ui 通道跑 vitest+eslint，docs 通道跑文档构建 → oetf-kind 在改动涉及 e2e 时起 kind 集群跑 OETF 用例。发布侧：draft-release-notes 与 sync-release-body 维护变更日志，update-distroless-images/update-submodule 定期升基础镜像与子模块。

## 设计决策

**两段式=启发式宽度×LLM 深度**：Stage 1 用 O(文件数) 的静态信号把搜索空间从全仓压到 20，Stage 2 让模型读源码做"这个文件值不值得写单测"的语义判断（拒绝重 I/O 胶水层、SDK 委托层）——纯启发式会选出一堆不可测文件，纯 LLM 全仓扫成本爆炸。**informational 先行的覆盖率策略**：先积累数据与团队共识再上硬门，避免"覆盖率门禁第一天全 PR 红"。**正则 fenced JSON 而非自由文本解析**：picker 的输出契约钉死成 ```json 块，解析失败即失败——对 agent 输出不做花式容错，把鲁棒性放在 prompt 契约与重跑上。**扫描器内嵌而非依赖外部图**：bazel query 太重、tree-sitter 需要依赖，Python ast+Go 行级正则两个 60 行的函数就覆盖了本仓双语言主力——工具复杂度与使用场景（CI 轻量 job）匹配。

## 新人提示

加新 workflow 前先看 16 条里有没有能挂靠的——pr-checks 的 paths-filter 加一条路径比新建文件便宜得多。跑分器本地调试一条命令：`python criticality_scorer.py --token $CODECOV_TOKEN --repo-root . --shortlist-size 20 --output /tmp/shortlist.json`（模块 docstring 的 Usage，`criticality_scorer.py:26-32`），输出带 per-signal 分解，能直接看到"为什么这个文件排第一"。调权重改 `Weights` dataclass 后跑 `tests/test_criticality_scorer.py` 的回归。tier 分桶与 AGENTS.md 的目录语义注释对应（`:57-60`），新增顶层目录要同步这里的表。看 CI 为什么没跑：先查 check-paths 的 paths-filter 输出（job summary 里可见三通道布尔值）再查 job 自身。codecov.yml 的 informational 标志是团队有意的过渡态——把它改成硬阈值之前先确认基线已稳定，这正是文件头注释留给后来者的契约。
