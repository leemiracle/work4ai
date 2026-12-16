# 06 · Harbor 沙箱（下）：adapter 6712 行 + runner 5708 行 + 安全族

> 对象：`src/skillevaluator/tier3/harbor/adapter.py`、`runner.py` 与安全族（secure_copy/secure_docker_environment/runtime_preflight 等）。行号锚 2026-11 快照核实。

## 角色定位

adapter 与 runner 是 Tier 3 实评的**准备面与执行面**：adapter 把 `evals/evals.json` 数据集物化成 Harbor 能消化的**双臂任务目录**（with-skill 装技能、baseline 只装参考技能——docstring `src/skillevaluator/tier3/harbor/adapter.py:5-13`，每任务含 instruction.md/task.toml/environment/tests 五件套）；runner 是双臂实时评估的**全编排器**（docstring `src/skillevaluator/tier3/harbor/runner.py:4` "Public Harbor runner for live agent skill evaluation"）——解析 agent 计划、构造最小宿主环境、以有界子进程驱动 Harbor、逐 attempt 合并结果。两者加上 secure_copy/secure_docker_environment/runtime_preflight 构成"评测器不伤害宿主、baseline 不污染对照"的安全族。

## 内部结构（带行号）

**adapter 四大块**：①**路径安全前哨**——`_path_is_link_or_reparse`（`src/skillevaluator/tier3/harbor/adapter.py:519`）、`_path_is_canonically_contained`（:536）、`_casefold_contained`（:491）；输出根位置合法性 `validate_results_root_location`（:743）与 `_validate_staging_output_location`（:702）；已认证生成输出祖先探测（:549/:611）。②**双臂纯净性**——`_check_baseline_skill_candidates_do_not_alias_target`（:906，baseline 里不许有被评技能的别名拷贝）、`_prevalidate_baseline_skill_candidates`（:979，多 agent 运行前一次预验）、`_check_staged_baseline_does_not_contain_target`（:1018，staged 后复查）、`_reject_baseline_pre_agent_setup`（:2269，"Keep skill-owned setup code out of the observational baseline arm"）、`_reject_native_baseline_setup`（:5256，禁 prior_trajectory/healthcheck）。③**环境生成**——四级解析（:4113 起 docstring：开发者 Dockerfile→预构建 base image（`build_eval_base_image`:1451）→scripts 依赖自动探测→默认 Dockerfile）；技能拷贝走 `copytree_secure`+`_runtime_skill_copy_ignore`（:815）；技能内链接处置 `_discover_skill_link_targets`（:1053）+`_staged_relative_link_path`（:1093）。④**任务目录出口**——`find_evals_file`（:1847）定位数据集、`stage_native_harbor_tasks`（:5889）处理原生 Harbor 任务；私有 staging 写完经 provenance 标记（`write_generated_output_marker`）再 `copytree_secure` 发布到输出目录（文件尾）。

**runner 五大块**：①**结果契约**——`_FinalResultContractError`（`src/skillevaluator/tier3/harbor/runner.py:336`）、`_validate_final_result_tree`（:345，拒非有限 JSON 常量 :340）、`_write_final_result`（:632）、`_persisted_result_projection`（:574）；②**有界子进程**——`_BoundedHarborProcessResult`（:790）、`_HarborRunTimeoutError`（:796）、诊断擦洗 `_redact_harbor_diagnostic`（:800）；③**环境与凭据**——`_harbor_launch_environment`（:1394）最小宿主环境（`is_operator_owned_or_provider_secret`:1182 与 `_backend_may_forward`:1212 白名单决定什么能传给 Harbor）、密钥递交 `_nvidia_build_key_handoff`（:1444）；④**计划解析**——`AgentRuntimePlan`（:1294）+`_harbor_bin`（:1304）；⑤**编排入口**——`run_harbor_eval`（:5660）：SafeProgressReporter 生命周期（启动 Tier3RunPlan、异常时 `_finalize_harbor_artifacts`+`fail_unfinished`、正常时 finish_result）包住 `_run_harbor_eval_impl`，保证任何退出路径都收敛工件。

**安全族**：`secure_copy.py`（2484 行）提供 copy_file_secure/copytree_secure/tree_content_fingerprint_secure（adapter 顶部 import，`adapter.py:38-44`）；`secure_docker_environment.py`（3580 行）容器环境构造；`runtime_preflight.py`（2049 行）实评前体检；环境三态 local/container/docker（`harbor/__init__.py:25-47` 三套 agent import path 表；local 模式经 LOCAL_ENV_IMPORT_PATH 把 SkillEvaluatorLocalEnvironment 插进 Harbor）；agent 名册 `{claude-code, codex, opencode}`（:50）+别名 claude→claude-code（:59）。

## 外部连接

- **上游**：`evaluation/service.py` 惰性委托；CLI `evaluate`（`src/skillevaluator/cli.py:2871`）。
- **adapter→runner→collector 流水线**：adapter 产任务目录→runner 驱动 Harbor（container/docker 模式起容器，local 模式走宿主）→collector 整合（上篇）。
- **Harbor 框架**：runner 以子进程调 `harbor` CLI（`_harbor_bin`:1304，`_harbor_supports_yes`:1424 探版本能力）；local 模式反过来以 import path 注册自定义 environment/agents。
- **provenance**：输出树 HMAC 标记与 `output_provenance.py` 联动；`validate_output_provenance_key_location`（`adapter.py:405`）。
- **进度呈现**：`harbor/progress.py` 的 ProgressReporter 协议（Rich 表/CI 纯文本/No-op 三实现+防崩 SafeProgressReporter）。

## 数据流

`skillevaluator tier3 ./skill`：①service 层解析参数→②adapter.find_evals_file（:1847）找数据集→双臂 stage：技能树安全拷贝进 `harbor-tasks/*/environment/skills/`（baseline 臂排除同名技能）、Dockerfile 按四级解析生成、eval.py+entry.json 进 tests/→③runner.run_harbor_eval（:5660）逐 agent×arm 起有界 Harbor 子进程（环境白名单、密钥按 provider 递交）→④容器内 eval.py 评分（上篇）→⑤runner 逐 attempt 合并 trial、`_write_final_result`（:632）前过契约校验→⑥collector 聚合双臂→⑦runner 的 `_finalize_harbor_artifacts` 按保留策略清理 jobs 目录，结果落 evals/results/。

## 设计决策

1. **双臂纯净性是实验效度之本**：五道防线（:906/:979/:1018/:2269/:5256）确保 baseline 绝无技能残留或技能自有 setup——否则 lift 归因失效。
2. **私有 staging 再发布**：任务目录先写私有根、provenance 标记、再 copytree_secure 到输出——生成物与用户数据的写权限边界清晰（`validate_generated_output_replacement` 只许替换认证过的输出根）。
3. **最小宿主环境**：`_harbor_launch_environment`（:1394）只传白名单变量——Harbor 子进程拿不到宿主秘密；provider 密钥经独立 handoff 通道（:1444）。
4. **有界一切**：子进程有超时类（:796）、结果树有契约校验（:345）、非有限数值直接拒（:340）——坏数据进不了报告。
5. **三态环境一套编排**：local/container/docker 的差异被 import path 表（`__init__.py:25-47`）隔离，runner 主体无分支膨胀。

## 新人提示

- 调 adapter 先跑 `tier3-validate`（`src/skillevaluator/cli.py:3253`）验 evals 目录契约，再看 staging 出的任务树——五件套齐不齐一眼可见。
- 想看 Harbor 实际执行什么：runner 在结果目录写 launch 诊断，`format_harbor_view_command`（runner.py:1429）给出复盘命令。
- 改环境变量传递逻辑必须过 `is_operator_owned_or_provider_secret`（:1182）白名单思维——新变量默认不传。
- baseline 报"alias"错误时查 reference skills 与 workspace skills 里有没有同名/同内容技能（:906 的检测就是干这个的）。
- local 模式是宿主执行（黄框警告见 `cli.py:2951`），调试方便但不是安全边界；不可信技能一律 docker。
