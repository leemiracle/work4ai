# 05 · Harbor 沙箱（上）：templates/eval.py 9227 行 + collector 7087 行

> 对象：`src/skillevaluator/tier3/harbor/templates/eval.py`（容器内验证器）与 `src/skillevaluator/tier3/harbor/collector.py`（结果整合）。行号锚 2026-11 快照核实。

## 角色定位

Tier 3 双臂评测的"评"字由这两个巨文件落地。**templates/eval.py 是容器内评估核心**：adapter 把它 COPY 进每个 Harbor 任务的 tests/ 目录，agent 跑完后由 Harbor 在容器里执行——读轨迹、跑确定性检查、调 LLM 判官、产 reward.json；它是 standalone 脚本（零 skillevaluator 依赖，容器里没装本包）。**collector.py 是宿主侧整合器**：双臂跑完后收集各 agent 的 with/baseline 结果，算分数、lift、pass@k 与 Wilson 区间，写成 evals/results/ 结构。契约是 reward.json 的 metric 集合（metrics.py 定义）。

## 内部结构（带行号）

**templates/eval.py 三大块**：

①**轨迹读取与归一**（docstring `src/skillevaluator/tier3/harbor/templates/eval.py:6-19`）：优先读 ATIF `/logs/agent/trajectory.json`，fallback 是 claude-code.jsonl 与 cursor-cli stdout 的合成 ATIF。取数 API：`get_all_tool_calls`（`src/skillevaluator/tier3/harbor/templates/eval.py:399`）、`get_skill_tool_calls`（:415）、`get_bash_commands`（:444）；`build_conversation_summary`（`src/skillevaluator/tier3/harbor/templates/eval.py:490`）为判官准备压缩上下文。

②**证据工程**：`_collect_file_change_evidence`（`src/skillevaluator/tier3/harbor/templates/eval.py:638`）从工具调用提取文件变更；`build_behavior_evidence`（`src/skillevaluator/tier3/harbor/templates/eval.py:677`）装配行为证据束；`build_metric_evidence_refs`（`src/skillevaluator/tier3/harbor/templates/eval.py:995`）/`attach_metric_evidence_refs`（:1031）给每个指标挂可溯源引用（`_evidence_ref`:791 构造 source/kind/excerpt）；`build_verified_facts`（`src/skillevaluator/tier3/harbor/templates/eval.py:1137`）与 `build_metric_evidence_bundles`（:1245）打包判官输入；预算控制 `_slice_with_middle_marker`（`src/skillevaluator/tier3/harbor/templates/eval.py:1321`）截中间保两头。

③**判官与安全**：`DEFAULT_JUDGE_MODELS`（`src/skillevaluator/tier3/harbor/templates/eval.py:130`，注释明言与宿主 provider_config 同步）、`_fallback_models`（:1409）；**三判官顺序执行共享 Harbor 600s 预算、每判官墙钟 180s**（`src/skillevaluator/tier3/harbor/templates/eval.py:1928-1932`，`_JUDGE_WALL_TIME_BUDGET_SEC`+ContextVar deadline）；`_judge_error`（`src/skillevaluator/tier3/harbor/templates/eval.py:1453`）产出有界擦洗的错误结果——**不能被误当 judged zero**；`redact_secrets_in_log_line`（`src/skillevaluator/tier3/harbor/templates/eval.py:242`）擦日志。

**collector.py 四大块**：①**目录与安全**——`_find_job_dir`（`src/skillevaluator/tier3/harbor/collector.py:300`）按 `{skill}-{agent}-with/-baseline` 找 job；生成输出路径全部过 `_assert_safe_generated_output_path`（`src/skillevaluator/tier3/harbor/collector.py:221`），`_prepare_generated_outputs`（`src/skillevaluator/tier3/harbor/collector.py:545`）为每 agent 复位生成根（`_write_generated_root_json`:254）；②**失败归因**——`_agent_runtime_failure_reason`（`src/skillevaluator/tier3/harbor/collector.py:862`）串联轨迹（:729）/日志（:824）/trial 异常（:799）定位 agent 运行时失败；③**验证与压缩**——`validate_harbor_job_result`（`src/skillevaluator/tier3/harbor/collector.py:564`）验契约，`_compact_agent_result`（`src/skillevaluator/tier3/harbor/collector.py:440`）把 reward 压成可出版尺寸；④**聚合**——`collect_harbor_results`（`src/skillevaluator/tier3/harbor/collector.py:6339`）、`_wilson_score_interval`（`src/skillevaluator/tier3/harbor/collector.py:4574`）95% 区间、双臂 pass@k 对比（:4735）与连续奖励汇总（:4847）；:5193 注释钉版 mean 只覆盖标准行。

**指标契约 metrics.py**：`metric_set_for_reward`（`src/skillevaluator/tier3/harbor/metrics.py:266`）判 v2 六指标（含 security）/legacy 五/custom-only 三套；`score_policy_for_metrics`（:345）版本化计分策略；`score_definition`（:426）把"什么算过"写进结果。**同步机制**：eval.py 与宿主 eval_core 安全常量靠漂移测试锁死（`tests/tier3/test_harbor_template_secret_patterns.py:154/:177`）。

## 外部连接

- **上游**：adapter（生成任务目录，本篇下篇详解）与 runner（驱动 Harbor 进程）。
- **Harbor**：eval.py 产出 `/logs/verifier/reward.json`（Harbor 惯例路径）+ skill_evaluator_reward.json 富格式 + reward.txt 纯分数。
- **eval_core**：宿主侧 checks.py/llm_judge.py 与 eval.py 的检查/判官逻辑成对存在，secret 模式靠漂移测试逐字节同步。
- **report**：collector 产物喂 `evaluation/tier3_report.py` 与 harbor_viewer。
- **progress**：`harbor/progress.py` 的 ProgressReporter 协议把收集进度呈现给终端。

## 数据流

容器内：agent 跑完→Harbor 调 eval.py→读 entry.json+轨迹→确定性检查→判官三连（每判官 180s 墙钟）→证据引用挂接→写 reward.json+skill_evaluator_reward.json。宿主侧：runner 等 Harbor 退出→collect_harbor_results 逐 agent 找 job→验契约→压缩→双臂对齐 case→平均指标+pass@k→Wilson 区间→写 evals/results/<agent>/。

## 设计决策

1. **容器内零依赖副本**：eval.py 不 import skillevaluator——代价是与 eval_core 双源，漂移测试钉成逐字节同步（:154/:177）；"沙箱自包含"与"宿主单源"的显式折中。
2. **判官预算双闸**：Harbor 总闸 600s + 每判官 180s（:1928-1932），判官挂了产出 `_judge_error`（:1453）的 bounded 结果——**错误永远不可伪装成 0 分**。
3. **证据可溯源**：每个指标分数挂 evidence refs（:995/:1031），报告里的分数能点回轨迹步骤/工具调用/期望工件——LLM 判分不黑箱。
4. **Wilson 而非正态近似**：小样本 pass@k 区间用 Wilson score interval（:4574），避免 n 小的病态区间。
5. **失败先归因再定论**：多源归因链（:862→:824→:799→:729）把"agent 崩了"与"技能不行"分开——前者 trial 不计入能力统计。

## 新人提示

- 读 eval.py 先读 docstring（:6-19）再跳 `_judge_error`（:1453）与判官预算（:1928）——安全与预算是理解其余 9000 行的钥匙。
- 改安全常量（secret 模式/擦洗规则）必须双侧同步：eval_core/checks.py 与 templates/eval.py，改完跑 `tests/tier3/test_harbor_template_secret_patterns.py`。
- pass@k 语义看 metrics.py 的 `score_definition`（:426）——不同 metric set 的"过线"定义不同，跨 run 对比前先确认 score_policy。
- collector 的 job 名字约定是 `{skill}-{agent}-with`/`-baseline`（:300），改名会让 `_find_job_dir` 失明。
- 中间截断 `_slice_with_middle_marker`（:1321）保头尾去中间——调试判官输入时注意证据束可能被裁。
