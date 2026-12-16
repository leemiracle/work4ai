# 06 · 认证与集成子系统：三级 Token 回退与渠道消息客户端

## 角色定位

open-swe 要替真人去 GitHub 推代码开 PR，"以谁的身份"绕不开：全用平台 bot token，PR 归属是 bot，用户贡献图谱丢了；用每个用户的 OAuth token，就要解决"从 Slack/Linear 的邮箱或登录名出发拿到该用户的 GitHub 凭据"。auth.py 是身份链核心，encryption.py 管 token 静态加密，slack.py/linear.py/comments.py 是两渠道的 API 客户端与上下文裁剪。

## 内部结构

**身份链**（agent/utils/auth.py:96 起）四函数接力。`get_ls_user_id_from_email` 拿邮箱查 LangSmith workspace 成员表换 ls_user_id/tenant_id——LangSmith 被当作组织身份目录。`get_github_token_for_user`（:125）先经 `get_secret_key_for_user`（:79）签 5 分钟 HS256 service JWT，再带 X-Tenant-Id/X-User-Id/X-Service-Key 头 POST host API 的 /v2/auth/authenticate（:151），返回 {"token"}（已授权）或 {"auth_url"}（需用户走 OAuth）。`resolve_github_token_from_email`（:175）串起前两步。总入口 `resolve_github_token`（:360）三级路由：①bot-token-only 模式（`is_bot_token_only_mode` :44：设了 LANGSMITH_API_KEY_PROD 但无 JWT secret/API key map）→ `_resolve_bot_installation_token`（:344）用 GitHub App token 并落盘；②source=github → 先查 thread metadata 缓存，miss 则按 GITHUB_USER_EMAIL_MAP 把登录名映射成邮箱走邮箱链；③linear/slack → user_email 直接走邮箱链。

**失败 UX**。`leave_failure_comment`（:203）按 source 分流：Linear 回评 issue、Slack 优先 ephemeral（只对触发者可见，:237）失败降级 thread reply、GitHub 源没 token 只能记日志；`save_encrypted_token_from_email`（:278）把"邮箱不在组织/需 OAuth/失败"三种文案模板化后投递。

**加密**（agent/encryption.py）。Fernet 对称加密；`_get_encryption_key`（:15）只认 TOKEN_ENCRYPTION_KEY，缺失抛 EncryptionKeyMissingError（:27-29）；encrypt_token（:34）/decrypt_token（:52）空串直通、解密失败静默返回 ""。

**Slack 客户端**（agent/utils/slack.py:75 起）。`verify_slack_signature` 实现 v0 签名协议：HMAC-SHA256(secret, "v0:ts:body")，并校验时间戳新鲜度 ±300 秒（:92）防重放。`select_slack_context_messages`（:115）做线程上下文裁剪：从"上次 @bot 的消息"或线程头开始截取，返回 "last_mention"|"thread_start" 两态（:145-147）。发帖三原语：thread_reply（:185）/ephemeral（:214）/reaction（:247）。

**Linear 客户端**（agent/utils/linear.py:26 起）。`_graphql_request` 是统一 GraphQL 网关：LINEAR_API_KEY 直接作 Authorization 头（:19-23），GraphQL errors 折叠成 {"error": ...} 而非异常（:40-41），上层函数一律返回 dict 带 success。团队→仓库路由表硬编码在 linear_team_repo_map.py:3（按 project 细分加 default 兜底）。

**评论裁剪**（agent/utils/comments.py:9）。`get_recent_comments` 按 createdAt 倒序扫，撞到 bot 前缀即停（:33-34）再反转回时间序——取上次 agent 回复之后的用户新话。

## 外部连接

上游：webapp.py 是三渠道 webhook 入口——verify_slack_signature 在 agent/webapp.py:998 消费、LINEAR_TEAM_TO_REPO 在 :104 做团队路由、get_recent_comments 在 :555 裁剪评论；server.py:271 每个 run 启动先 resolve_github_token。下游：LangSmith 两个 API 面（成员查询+host auth）、GitHub /user 与 App token 端点、Slack Web API、Linear GraphQL。横向：`persist_encrypted_github_token`（:268）把密文写进 thread metadata，正是 05 篇 github_token.py 读回的同一个键。

## 数据流

Linear 触发全链：webhook → 团队路由表定 repo → get_recent_comments 取增量评论 → resolve_github_token → user_email → LangSmith 成员表 → service JWT → /v2/auth/authenticate → 返回 auth_url 则投递"点此授权"并 raise；返回 token 则加密落 thread metadata，后续轮次直接解密复用，不再二次 OAuth。

## 设计决策

**①三级 token 回退的产品考量。** per-user OAuth（归属最干净）→ GitHub App bot token（部署门槛最低）→ thread metadata 缓存（免重复 OAuth），按配置可用性自动降档。bot-only 模式让小团队不配 LangSmith auth 也能跑通全流程，代价只是 PR 署名归 bot——身份精度变成部署期档位而非硬前提。

**②加密文档串与代码不一致（勘误）。** encryption.py:15 的 docstring 说"TOKEN_ENCRYPTION_KEY 未设时从 LANGSMITH_API_KEY 派生 SHA256"，但实现（:27-29）直接抛 EncryptionKeyMissingError——派生回退已删除，docstring 是陈旧残留，读代码别全信注释的活例。且该 key 一旦轮换，历史密文全部解不开（decrypt 静默返回 ""），轮换密钥等于作废全部缓存 token。

**③auth_url 走"评论投递"而非报错页面。** 用户未授权时系统不算失败，而是把 OAuth 链接发回 Slack 线程/Linear issue（ephemeral 优先，不污染公共频道），用户点完授权重新 @ 即可——认证被设计成对话内的一个"回合"，这是 chatops 产品化的关键。

**④GraphQL errors 折叠为返回值。** Linear 客户端不抛异常，error 全装进 dict——调用方（含 LLM 的 linear_* 工具）拿到可序列化结果，agent 能读懂错误并决定重试，而非被异常打断 turn。

## 新人提示

- 排查"agent 不推代码"先看 thread metadata 有无 github_token_encrypted，再顺 resolve_github_token 三级查配置（X_SERVICE_AUTH_JWT_SECRET/USER_ID_API_KEY_MAP/GITHUB_APP_*）。
- Slack 验签失败先查时间：±300 秒窗口（slack.py:92）对时钟漂移敏感，容器常见。
- linear_team_repo_map.py 是示例性硬编码表，自部署按自己组织改。
- select_slack_context_messages 找"上次提及"时排除了最后一条消息（up_to_current[:-1]，:140），当前触发消息不算边界。
