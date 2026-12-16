# 07 testbot 流水线：双引擎自主测试生成与 SHA256 防作弊

## 角色定位

testbot 是 OSMO 仓最大特色：一套完整的 LLM 自主测试生成流水线，住在 `src/scripts/testbot/`（12 个 Python 模块 + 4 份 prompt 契约 + 8 个测试文件，合计约 3900 行）。它不是"调用一次大模型补测试"的玩具，而是一条带崩溃恢复、独立评审、内容指纹防作弊、PR 自动发布的工业级管线。与 CI 线（见 12 篇）的关系是：coverage workflow 产出 Codecov 报告，testbot 消费报告选目标、补测试、开 PR，形成"覆盖率数据 → 测试资产"的自动闭环。

双引擎口径（onboard 轮已纠，勿反）要分三处看：**生成引擎**是 claude-code CLI，版本钉死 `2.1.116`（`pipeline.py:15` 的 `GENERATOR_CLI_VERSION`，`pipeline.py:73` 以 `npx @anthropic-ai/claude-code@2.1.116` 拉起），模型由 `ANTHROPIC_MODEL` 环境变量注入，workflow 默认 `aws/anthropic/bedrock-claude-opus-5`（`testbot.yaml:39`）；**评审与应答引擎**是 OpenAI codex CLI（`agent_runner.py:198` 的 `@openai/codex@0.154.0`），默认模型 `azure/openai/gpt-6-astra`（`agent_runner.py:194`），端点指向 NVIDIA 自家 `https://inference-api.nvidia.com/v1`（`agent_runner.py:205`），凭据走 `NVIDIA_API_KEY`；`/testbot` 评论应答同样用 codex 后端（`respond.py:317`）。也就是说生成与审查来自两家互不共享上下文的模型供应商——这是刻意的对抗性设计。

## 内部结构

管线按 `--stage` 分三段（`pipeline.py:225`）：`generate`（生成测试）、`review`（独立评审+修复+验证）、`restore`（发布前还原校验）。核心模块分工：

- `pipeline.py`（283 行）：监督者。`generate()`（`pipeline.py:62-95`）循环拉起生成 agent，`review_and_verify()`（`pipeline.py:116-185`）循环拉起评审 agent 并跑验证；
- `agent_runner.py`（219 行）：进程级执行器。`run_agent()` 用 `subprocess.Popen(start_new_session=True)` 起进程组（`agent_runner.py:123-125`），后台线程消费 stream-json 事件流，识别 compaction 失败（`agent_runner.py:81-84` 的 `compact_result == 'failed'`）、超时、结果缺失三类中断；
- `verification.py`（230 行）：独立检查器。Bazel 测试/风格/BUILD 接线/新鲜覆盖率全查（`verification.py:145-230`）；
- `create_pr.py`（645 行）：唯一的写权限持有者，建分支、提交、开 PR、开 auto-merge；
- `guardrails.py`：测试文件白名单。`is_test_file()` 只认 `*_test.go`/`*.test.ts` 等模式且 BUILD 仅限 `/tests/` 目录（`guardrails.py:23-35`）。

生成器的工具面被白名单锁死：`ALLOWED_TOOLS` 只给 Read/Edit/Write/Glob/Grep 加上白名单化的 Bash 模式（bazel test/build/coverage/query、python、pnpm、vitest、tsc，`pipeline.py:16-21`）——它能跑测试但不能碰 git 与网络随意操作。

## 外部连接

五个方向：① GitHub Actions：`testbot.yaml` 编排 Preflight→Pick targets→Generate→Review/verify→Publish 五个 job（`README.md:11-17` 的 mermaid 图），`testbot-respond.yaml` 处理 `/testbot` 行内评论，`testbot-respond-approve.yaml` 给组织成员自动放行；② Codecov：`coverage_targets.py` 拉 API 报告做候选池；③ NVIDIA inference API：评审/应答模型的唯一出口，凭据经 `env_key` 注入而非 argv（`agent_runner.py:206`）；④ `gh` CLI：`create_pr.py` 用它开 PR 并 `gh pr merge --auto --squash`（`create_pr.py:107`）；⑤ Slack：开 PR 后按三级回退解析频道发评审请求（`README.md:164-171`）。定时器每两小时（工作日）跑一次，preflight 先查有无未批准的 testbot PR，有则跳过本轮（`README.md:122-125`）。

## 数据流

一次完整运行：Codecov 报告 + criticality 评分 + git churn → 两段式目标选择（见 12 篇）产出 `targets_meta.json` → `generate` 阶段在**空 artifacts 目录**（`pipeline.py:247-248` 强制为空）里跑生成，每轮结束 `retain_generated_tests()`（`verification.py:55-65`）把生成器偷偷改的非测试文件全部回滚——生成阶段只有测试编辑权。然后 `save_handoff()`（`pipeline.py:213-219`）把 diff 存成 `final.patch` 并记录指纹清单。`review` 阶段在**另一个干净 checkout** 上 `restore_handoff()`（`pipeline.py:196-210`）：校验 base_commit 一致、改动范围合法（`verification.py:68-73` 禁改 `src/scripts/testbot/` 自身）、`git apply` 还原后再比对指纹——内容不一致直接拒绝。评审 agent 修完 bug 后本地校验其 JSON 决策（`pipeline.py:98-113`：`ready=true` 且 `remaining_work` 为空才放行），甚至检查评审者有没有篡改原始目标元数据（`pipeline.py:151-152`）。最终 `verify()` 跑 `bazel coverage --nocache_test_results`（`verification.py:195`）、逐个新测试文件用 bazel query 验证确实接进了 test rule（`verification.py:179-192`）、源码修复时用 `difflib.SequenceMatcher` 把覆盖率映射回原始行——被替换/删除的行算未覆盖，分母保持原值（`verification.py:122-142`）。

## 设计决策

四个决策最值得品：**SHA256 内容绑定防作弊**。`fingerprint()` 对每个变更文件记录 `可执行位:sha256(content)`（`verification.py:31-40`），生成三份用途：handoff 跨 job 传输时防调包、`verified_changes.json`（`pipeline.py:174-177`）作为"这份内容通过过独立验证"的凭证、`restore` 阶段发布前再核对一次（`verification.py:76-85` 拒绝 stale approval）。连验证过程本身也防——`verify()` 结束时再算一次指纹，验证期间文件变了就报错（`verification.py:228-229`）。**崩溃恢复用全新会话而非续传**：`context()` 只传 checkpoint 路径 + 最近 4000 字符反馈（`pipeline.py:46-59`），不重放旧 transcript；预算按 attempts 共享扣减（`pipeline.py:88` 扣 turns、`pipeline.py:140` 扣秒数），认证类错误（invalid api key/401/403）标记不可恢复直接停（`agent_runner.py:33-36`）。**评审者权限大于生成器**：生成器测试-only（`retain_generated_tests` 强制），评审者可修生产 bug 但必须配回归覆盖且证明修前失败修后通过（`README.md:95-101` 的权限表）。**密钥隔离**：评审 agent 的 `shell_environment_policy.exclude` 剥掉 `NVIDIA_API_KEY`/`ANTHROPIC_API_KEY`/GitHub token（`agent_runner.py:211-213`），Bazel 写入被 bazel wrapper 圈进 `artifacts/.build-cache`（`agent_runner.py:161-181`），agent job 只有只读 GitHub 权限，全管线唯一拿到写凭据的是 create_pr 一步。

## 新人提示

预算默认值（`README.md:32-39`）：每阶段 3 次尝试、生成 400 turns/30 分钟、评审 20 分钟+验证 15 分钟、单次 attempt 上限 15 分钟、整个 runner job 75 分钟。artifacts 必须放在仓库外（`pipeline.py:234-236` 会显式拒绝），因为 agent 需要对 artifacts 有写权而仓库本身要保持干净。排查失败先看 artifacts 里的 `stream.jsonl`/`stderr.log`/`run_summary`，每次 attempt 独立目录。读 `TESTBOT_RULES.md` 与 `TESTBOT_REVIEW_PROMPT.md` 理解 prompt 契约比读代码更快上手。注意 `respond.py` 与评审共用 codex 但入口独立、有去重逻辑（bot 已回复等人工跟进的线程会跳过）。改本目录代码时要意识到 `check_change_scope` 把 `src/scripts/testbot/` 自身排除在 agent 可改范围外——流水线不能自我修改，这是安全边界也是"改完必须人工走 PR"的原因。
