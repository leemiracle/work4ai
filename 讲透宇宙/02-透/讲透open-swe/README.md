# 讲透 open-swe（langchain-ai/open-swe）

LangChain 官方开放式软件工程 agent：监听 Linear/Slack/GitHub 三路 webhook，在云沙箱 clone 仓库、改代码、开草稿 PR。Python 3.12 · FastAPI + langgraph + deepagents · 五家沙箱 provider（langsmith 默认/daytona/modal/runloop/local）· 20 工具 + 4 中间件 · 默认模型 anthropic:claude-opus-4-6。

## 全链状态表

| 阶段 | 状态 | 产物 |
|---|---|---|
| deepwiki | —（本仓走 understand 单线） | — |
| understand 图谱 | ✅ 2026-11-13 | 仓内 `.understand-anything/knowledge-graph.json`：**321 节点 / 580 边 / 13 层 / 14 步 tour**，validator 0 issues 0 warnings，fingerprints 76 文件 @4d4f5fbf |
| onboarding | ✅ | `onboarding/ONBOARDING.md`（4919 不计空格字符，8 节，22 锚全源码核实） |
| explain | ✅ 6 篇 | `explain/01-webapp.md` ~ `06-auth-integrations.md`（每篇 2000-3500 字符六节结构） |

## 图谱 13 层速览

L01 文档 · L02 构建/CI/Dockerfile · L03 FastAPI webhook 中枢 · L04 agent 编排（server/prompt）· L05 中间件四件套 · L06 沙箱 provider 五族 · L07 GitHub 工具链 · L08 Linear 集成 · L09 Slack+认证链 · L10 网络工具+模型工厂 · L11 上下文注入+署名 · L12 测试防线 · L13 评估脚本。全 321 节点入层零重复（含 contains 子节点）。

## 勘误钉版（相对直觉印象/外部资料）

1. **Python 仓非 TS**（仓群内少见形态差异，工人实证）。
2. **中间件 4 个非 3 个**：ToolErrorMiddleware + check_message_queue_before_model + ensure_no_empty_msg + open_pr_if_needed（`agent/server.py:440-445`）。
3. **Dockerfile 是沙箱工具链模板**（agent 工作环境镜像），非服务部署镜像；服务靠 langgraph dev/平台部署。
4. **daytona/modal 假自环边已剔**：`from daytona import ...` 是 PyPI 同名包非本仓文件，图谱构建期剔除。
5. **test_http_security 用 importlib 动态加载被测模块**（stub exa_py 后重载），非常规 import。
6. 工具恰好 **20 个**（`tools/__init__.py` __all__ 与 server.py:417-438 一致）；默认模型 claude-opus-4-6、recursion_limit=1000。
7. **prompt.py 分节常量 13 个非 15 个**（批产物摘要口径 15 陈旧，L3-L196 实数 13；图谱 L04/tour T06 已修正）。
8. **encryption.py docstring 陈旧**：声称"未设 TOKEN_ENCRYPTION_KEY 时从 LANGSMITH_API_KEY SHA256 派生"，实现（:27-29）直接抛 EncryptionKeyMissingError——派生回退已被删，图谱节点 summary 已修正。
9. `_graphql_request` 在 `agent/utils/linear.py:26`（批产物摘要的 :18 是 logger 行）。

## explain 验收记录

6 篇全部不计空格字符 3489-3500（区间 2000-3500 达标）、六节结构 6/6、主会话独立抽验 21 锚 0 坏（界内+内容匹配）；两组 worker 均先读全文后写、sed 逐条回验锚（组合计 105+ 锚自验全命中）。

## 目录

```
讲透open-swe/
├── README.md            # 本文件
├── onboarding/ONBOARDING.md
└── explain/
    ├── 01-webapp.md             # FastAPI webhook 中枢（1528 行最大文件）
    ├── 02-server-prompt.md      # deepagents 编排 + 15 分节提示词
    ├── 03-middleware.md         # 模型调用前后四钩子
    ├── 04-sandbox.md            # 沙箱五族 provider 体系
    ├── 05-github-pr.md          # git 原语→草稿 PR→署名闭环
    └── 06-auth-integrations.md  # 认证链 + Slack/Linear 双向集成
```
