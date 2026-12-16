# 05 · GitHub PR 子系统：沙箱内提交、身份署名与草稿 PR

## 角色定位

agent 的"手"做完事要有"嘴"交作业。github.py、commit_and_open_pr.py、authorship.py 加 github_app/github_token/github_comments 三件套，组成"改动落地 GitHub"的链路：沙箱内提交、正确身份推送、开 draft PR、协作者归属写对。这是 open-swe 与"聊天式 agent"的分水岭——产物是真实 PR，不是文本。

## 内部结构

**git 原语层**（agent/utils/github.py）。`_run_git`（:18）是所有 git 操作的咽喉：`shlex.quote(repo_dir)` 后拼 `cd ... && <command>`（:22），防路径注入。其上是原子函数：git_has_uncommitted_changes（:41）、git_has_unpushed_commits（:52，@{upstream}..HEAD 双回退）、git_checkout_branch（:68，-B → -b → 裸 checkout 三级降级）、git_config_user（:91）、git_add_all/git_commit（:104/:109，message 同样 shlex.quote）、git_push（:125）。

**PR API 层**（同文件）。create_github_pr（:139）async httpx POST /pulls，payload 恒 `draft: True`（:167）；201 成功；422 时不报错而是调 `_find_existing_pr`（:227，按 owner:head 查 open→all 两态）复用已有 PR，返回 (pr_url, pr_number, pr_existing)。get_github_default_branch（:257）查默认基分支，失败兜底 "main"。

**编排层**（agent/tools/commit_and_open_pr.py:36）。LLM 工具，前 80 行 docstring 是给模型看的规约（标题格式 fix:/feat:/chore:、[closes PROJECT-ID] 联动 Linear、body 模板）。执行序：取 thread/repo 配置 → get_sandbox_backend_sync → resolve_repo_dir → get_github_token() + resolve_triggering_user_identity（:143-144）→ 无未提交且无未推送则返回 "No changes detected"（:151）→ 目标分支 = metadata.branch_name 或 `open-swe/{thread_id}`（:157）→ bot 身份 config（:175）→ add → commit（带 co-author trailer，:183）→ 取 App token（:193）→ push（:201）→ create_github_pr（:212）。

**署名层**（agent/utils/authorship.py）。resolve_triggering_user_identity（:117）两级解析：先拿 token 查 GitHub /user API（:43），失败回退 config 里的 slack_thread/linear_issue/user_email（:81）。_github_noreply_email（:32）按 GitHub 隐私格式拼 `{id}+{login}@users.noreply.github.com`。:69-70 特判：解析结果是 bot 自己则返回 None，防自署名。

**凭据层**。github_app.py 用 App 私钥签 RS256 JWT（_generate_app_jwt :19；iat 回拨 60s 防时钟偏移，exp 仅 9 分钟，:24），换 installation token（:31）；github_token.py 从 thread metadata 读 `github_token_encrypted` 解密（:16/:33）。

**评论层**（agent/utils/github_comments.py）。verify_github_signature（:32，HMAC-SHA256，无 secret 直接拒）；get_thread_id_from_branch（:51）用 UUID 正则从分支名反解 thread；fetch_pr_comments_since_last_tag（:214）三源合并（issue 评论+inline review 评论+review 总评）按时排序，:317 单 tag 全量、多 tag 取倒数第二个 tag 之后的新评论。

## 外部连接

上游：agent/prompt.py 把 commit_and_open_pr 钉成强制收尾步骤（prompt.py:217，"即使手动 git commit 过也必须调用"，:239）；middleware/ensure_no_empty_msg.py:19 检查模型是否已调用该工具防空转；middleware/open_pr.py 兜底开 PR。下游：GitHub REST API（pulls/comments/reactions）与 GraphQL（PR review 加 eyes 反应，github_comments.py:125）。横向：经 sandbox_state 取沙箱、sandbox_paths 定位仓库、消费 06 篇 auth 链产出的加密 token。

## 数据流

正常流：LLM 调 commit_and_open_pr(title, body) → 沙箱内 status 检查 → 切 open-swe/{thread} 分支 → bot 身份 config → add+commit（消息尾附 Co-authored-by 真实用户）→ push（凭据由沙箱代理注入，命令不带 token）→ App token 开 draft PR（body 尾附协作声明）→ 返回 pr_url。续跑流（PR 评论触发）：webhook 验签 → 分支名解出 thread_id → 重连沙箱 → 只取上次 @openswe 之后的评论喂给 agent。

## 设计决策

**①命令在沙箱拼、认证在平台注入。** git 全家桶走 sandbox.execute 跑 shell 而非 GitPython/pygithub 对象 API——代码在沙箱里，git 仓库也在沙箱里，宿主侧 git 库无能为力。shlex.quote 每个插值点（repo_dir/branch/message）是"拼 shell"的必修课；push 免凭据依赖沙箱代理注入（见 04 篇 `_configure_github_proxy`），两层设计互锁。

**②Co-authored-by 补偿 GitHub 产品限制**（authorship.py:146 docstring 自白）。GitHub 支持提交的 co-author 归因（头像挂贡献图谱），但不支持 PR co-author——所以 commit 加标准 trailer，PR body 补一行 "_Opened collaboratively by X and open-swe._"（:160），双通道各取所长。trailer 与 note 都幂等去重（:141/:161），重复调用不重复追加。

**③draft PR + 422 复用。** 恒开 draft 是产品价值观：agent 产出必须过人审。422（多半是分支已有 PR）转查已有 PR 复用，"续跑修 PR"与"新开 PR"走同一条代码路径，agent 无需感知区别。

**④双 token 体系。** 用户 OAuth token 管身份归因（commit co-author 解析），App installation token 管 PR 创建等 API 写操作——App 装在哪，哪就能收 PR 回评再触发 agent，闭环成立。

## 新人提示

- commit 失败先看 output 字段而非 exit_code：git 错误信息混在 output 里（:186-189）。
- "No changes detected" 不是 bug：沙箱无改动时就这样回，prompt.py:241 要求 agent 原样上报，不得谎称已开 PR。
- 该工具是同步函数，内部多处 asyncio.run 串 async 调用（:193/:209/:212）——勿在已运行的事件循环里直接调它。
- GITHUB_USER_EMAIL_MAP（登录→邮箱映射）是硬编码兜底表，缺项会让 GitHub 触发的 run 在 auth 层失败。
