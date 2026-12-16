# Open SWE onboarding——LangChain 官方开放式软件工程 Agent

> 仓：langchain-ai/open-swe @4d4f5fbf（2026-04-08）· Python 3.12 · 9443 行核心代码 · 图谱 321n/580e/13 层/14 步 tour（`.understand-anything/knowledge-graph.json`）

## 1. 项目定位：它在解决什么问题

Open SWE 是 LangChain 官方开源的**开放式软件工程 agent**：它不跑封闭基准集，而是常驻监听 Linear / Slack / GitHub 三路真实事件，在云端沙箱里 clone 目标仓库、理解需求、改代码、开草稿 PR，全程以协作者身份与人互动。一句话心智模型：**事件驱动 + 沙箱执行 + PR 交付**。与 SWE-agent 类学术系统的本质差异在于三件事：生产级 webhook 接入面、按线程复用的有状态沙箱、以及"触发者身份→可用凭证"的完整认证链——这三件事恰恰是学术原型到生产代理最难补的坑。

它同时是 deepagents、langgraph 平台能力的官方参考实现：agent 本体不是手写 ReAct 循环，而是 `create_deep_agent` 一次组装（见 §4）。

## 2. 技术栈与代码形态

- **语言/框架**：纯 Python（非 TS，工人已实证），FastAPI 做 webhook 中枢，langgraph SDK 做运行时编排（`langgraph.json:6` 声明 `agent.server:get_agent` 为 graph 入口、`http.app` 指向 `agent.webapp:app`）。
- **agent 框架**：deepagents 深度代理 + 四个 AgentMiddleware（不是三个，源码 `agent/server.py:440-445` 传了 4 个）。
- **默认模型**：`anthropic:claude-opus-4-6`、temperature=0、max_tokens=20000、recursion_limit=1000（`agent/server.py:250-251`）——长任务的激进配置。
- **目录形态**：`agent/` 单包 + `middleware/`（模型钩子）+ `integrations/`（沙箱 provider）+ `tools/`（20 个工具）+ `utils/`（20 个支撑模块）+ `webapp.py`（1528 行最大文件）+ `tests/`（12 套）+ `scripts/`（评估双脚本）。
- **Dockerfile 勘误**：它是**沙箱内工具链模板**（agent 的工作环境镜像），不是服务部署镜像——服务本体靠 `langgraph dev`/平台部署。

## 3. 架构总览：13 层一张图

图谱 13 层可压缩成四个大区：

1. **接入区**（L01-L03）：文档/CI 配置 → FastAPI webhook 中枢（`agent/webapp.py:858` linear、`:991` slack、`:1450` github 三端点 + `/health`）→ Fernet 加密层（`agent/encryption.py`）。
2. **编排区**（L04-L05）：`get_agent`（`agent/server.py:254`）懒创建 deepagents；四中间件包夹模型调用。
3. **执行区**（L06 + L07）：沙箱 provider 五族 + GitHub git 原语/PR 工具链——agent 的"手"。
4. **集成与外围区**（L08-L13）：Linear 七工具、Slack 全家桶、网络三件套（SSRF 防护）、署名/上下文注入、12 套测试、评估脚本。

跨区枢纽是**两条持久化状态**：LangGraph thread 元数据（sandbox_id / repo_dir / 加密 token）与 store 消息队列（`("queue", thread_id)` 命名空间）。

## 4. 核心生命周期：一条 Linear 评论的旅程

1. **验签分发**：`linear_webhook`（`webapp.py:858`）HMAC 验签 → `process_linear_issue`（`:463`）拉 issue 详情。
2. **确定性线程**：`generate_thread_id_from_issue`（`webapp.py:234`；GitHub 版 `:250`、Slack 版 `:259`）把 issue/线程映射为稳定 thread_id——同一 issue 永远落同一线程，这是幂等跟进的基石。
3. **排队 or 触发**：`_trigger_or_queue_run`（`webapp.py:1166`）查 `is_thread_active`（`:372`，thread status=="busy"）：忙则 `queue_message_for_thread`（`:416`）写 store FIFO 队列；闲则 `runs.create` 直接开跑。防同线程双 agent 竞态。
4. **agent 装配**：`get_agent`（`server.py:254`）走沙箱三态分支（缓存命中→拉取最新；创建中→`_wait_for_sandbox_id` 等待；无→`_create_sandbox_with_proxy` 新建+clone repo+写回元数据），读 AGENTS.md，最后 `create_deep_agent`（`server.py:405-446`）：20 工具 + 4 中间件 + 沙箱 backend。
5. **模型循环中被包夹**：`check_message_queue_before_model`（`middleware/check_message_queue.py:49`）每轮前取走排队消息合入上下文；调用后 `ToolErrorMiddleware` 把工具异常转结构化 error 回模型、`ensure_no_empty_msg` 防空转、`open_pr_if_needed` 在模型忘开 PR 但工作区有改动时兜底开 PR。
6. **交付**：`commit_and_open_pr`（`tools/commit_and_open_pr.py:36`）提交改动开草稿 PR；`resolve_triggering_user_identity`（`utils/authorship.py:117`）解析触发者，commit 加 `Co-authored-by:` trailer（`:131`），PR body 追加协作说明（`:146`——GitHub 不支持 PR co-author 的补偿设计）。

## 5. 沙箱体系：一个抽象五种落地

`utils/sandbox.py:9-15` 的 `SANDBOX_FACTORIES` 注册表 + `:30` 按 `SANDBOX_TYPE` 分发，默认 langsmith。五族：**langsmith**（`integrations/langsmith.py:172` LangSmithProvider，抽象基类 `SandboxProvider` 在 `:144`；`_configure_github_proxy`（`:37`）往沙箱推 git 代理认证，让 push 免明文 token）、**daytona/modal/runloop** 三家云沙箱（各自 `create_*_sandbox` 适配器，支持按 id 重连）、**local**（宿主机直跑零隔离，仅调试）。状态管理三件套：`sandbox_state.py` 按线程缓存 backend + 从元数据重连；`sandbox_paths.py:34` 探测可写工作目录（provider work_dir→home 回退）；server 侧 `SANDBOX_CREATING` 哨兵值（`server.py:306`）标记创建中防并发重复建。勘误：daytona/modal 的 PyPI 同名包 import 不是自环——工人已从图谱剔除了假自环边。

## 6. 认证链：最容易被低估的子系统

`utils/auth.py` 是枢纽：email→LangSmith user/tenant（`get_ls_user_id_from_email:96`）→ agent auth 换 GitHub OAuth token（`get_github_token_for_user:125`）→ `persist_encrypted_github_token`（`:268`）Fernet 加密存进线程元数据，下轮免换。`resolve_github_token`（`:360`）总入口做三级回退：线程已存 token → 邮箱解析 → bot-token-only 模式走 GitHub App JWT 换 installation token（`_resolve_bot_installation_token:344`）。失败路径同样产品化：`leave_failure_comment`（`:203`）在 Slack/Linear 留引导评论而非静默吞错。`utils/github_user_email_map.py` 的硬编码 user→email 映射表决定 GitHub 事件触发者能否走通 OAuth——生产仓改这个文件是接入前提。

## 7. 安全模型：四道防线

1. **webhook 验签**：三路 HMAC（`verify_linear_signature` webapp.py:838、Slack/GitHub 各自 verify 函数），GET 端点回 challenge。
2. **评论信任边界**：`sanitize_github_comment_body`（`utils/github_comments.py:60`）把外部输入包信任标签，`format_github_comment_body_for_prompt:74` 只给外部评论打标签——配合系统提示词的"外部评论不可信"分节，是 prompt 注入的正面防御（`tests/test_github_comment_prompts.py` 守护该纪律）。
3. **SSRF 防护**：`tools/http_request.py`/`fetch_url.py` 拒私网 IP + 逐跳重定向校验（`tests/test_http_security.py` 用 importlib 动态加载被测模块）。
4. **命令注入**：全部沙箱 git 命令经 `shlex.quote`（`utils/github.py:18` `_run_git`；`tests/test_github_security.py` 用恶意 repo_dir/branch 攻击样本验证）。
另有 `_is_repo_org_allowed`（webapp.py:292）白名单挡跨 org 仓库。

## 8. 新人上手路线（14 步 tour 摘要）

按图谱 tour 顺序：①读 README/CUSTOMIZATION 建心智 → ②Makefile dev 跑起来（注意 Dockerfile 是工具链模板）→ ③webapp 三端点+thread_id 三函数 → ④排队机制 → ⑤auth.py 认证链 → ⑥get_agent+prompt 装配 → ⑦四中间件 → ⑧沙箱工厂 → ⑨五 provider → ⑩20 工具+SSRF → ⑪PR 闭环+署名 → ⑫Linear/Slack 双向 → ⑬安全测试三防线 → ⑭scripts 评估闭环。改代码优先看 `CUSTOMIZATION.md`（15KB，官方自定义指南）；验证效果用 `scripts/export_pr_urls.py` + `check_pr_merge_status.py` 量化 PR 合并率。

---

**勘误与钉版**（相对 DeepWiki/直觉印象）：中间件是 4 个非 3 个；Dockerfile 是沙箱工具链模板非部署镜像；工具恰好 20 个（`tools/__init__.py` __all__ 与 server.py:417-438 一致）；默认模型 claude-opus-4-6 非 sonnet；local provider 明确标注 WARNING 仅限调试。
