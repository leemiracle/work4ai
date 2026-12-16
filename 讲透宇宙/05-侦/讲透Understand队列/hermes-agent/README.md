# 讲透 hermes-agent（队列 driver #4 · 2026-11-20）

> nousresearch/hermes-agent @69b74c1（2026-05-28）· 264519★ · Nous Research 本地自我改进 agent 平台
> understand 全链：图谱在仓内 `.understand-anything/knowledge-graph.json`

## 状态表

| 阶段 | 状态 | 产出 |
|---|---|---|
| 裁剪 | ✅ 四轮：2692→1128→1043→786 文件（裁 tests 1314/website 699/skills+optional-skills 865/web 85/ui-tui 335 TS 前端） | `.understandignore` |
| prepare | ✅ 47 批/786 文件（Python 密批 17/批=TS 仓 40 批预算当量） | batches.json |
| 批分析 | ✅ 16 组 worker（1 次 1308 墙复活零损失） | 47 批产物 |
| merge | ✅ 4329n/7720e（1 条前缀错位手术回补——config: vs file: 第三例） | assembled-graph.json |
| layers/tour | ✅ 16 层/15 步/798 全覆盖 | layers.json/tour.json |
| finalize | ✅ 双 validator 0/0+fingerprints 786@69b74c15（**队列第二大图谱**） | knowledge-graph.json |
| onboarding | ✅ 8 节 10979 字符/51 锚（抽验 8/8） | onboarding/ONBOARDING.md |
| explain | ✅ 12 篇 62090 字符/468 锚 | explain/01-12 |
| **能力卡** | ✅ CAPABILITY 23 条（a7/b4/c3/d4/e5）+9/10 直列 6 | CAPABILITY.md+CAPABILITY-SKILL-CANDIDATES.md |

## 裁剪决策

Python 本体全保；裁界面层（ui-tui 335 TS 前端/web 85——留待增补轮）+文档域（website 699/skills+optional-skills 865 SKILL.md 形态）+tests 1314。

## 勘误清单（源码级精选）

1. **scanner Python 深盲区三级实证**：gateway/run.py 仅报 14 条实有 109 模块级依赖；某六批组仅 3 条 vs AST 78 条；mcp_tool.py 3711L 顶层项目 import=0（纯分发中枢）
2. **CWD 三分裂静默降级坑**：Bash 每调用重置 cwd 后相对导入 isfile 系统性失效（绝对路径重扫救回）
3. **文档状态标签滞后**：性能文档自称 Draft 但 dashboard/plugin_api.py L149-262 已全套实现
4. **计数口径七处修正**：run_agent 延迟 import 实 99 处（非 82）/平台适配器 19（非 15）/gateway 35+135（非 109）/RPC 70（非 87）/providers 28 目录 33 profile/cmd_* 31/install.ps1 48 函数 14 Stage
5. **allowlist 空名单=拒绝所有人**（#8389 修复语义反转）；`*` 才放行
6. image_gen/video_gen 目录实名下划线非连字符；b45 自产 id 污染（丢 /__init__.py 段）终验抓出
7. i18n docstring 列 8 语言实 SUPPORTED_LANGUAGES 16 种；feishu_comment 非 adapter 直系（评论子系统）

## 深读发现精选

- **DeepSeek V4 三连修完整拼图**：agent_runtime_helpers.py:1030/1926/1997+deepseek profile 请求侧镜像——请求管发出、helpers 管收回
- **_ra() 两行回环**（conversation_loop.py:120-127）：解循环导入+测试 patch 传播双约束
- **#16856 教训**：MCP 发现从模块级副作用改显式调用（防 120s 阻塞冻结 Discord 心跳）
- **kanban daemon 弃用留壳**（kanban.py:2196）：默认退出 2+故意不写 help 的 --force——防双 dispatcher 竞速 kanban.db
- **HallucinatedCardsError**（kanban_db.py:3058）：持久层防自己的 LLM 捏造卡片
- **yuanbao 引擎自认移植 OpenClaw pipeline**（L973-974）——与 #1 仓 openclaw 跨仓血缘！
- 402 自动降级链（auxiliary_client 5587L 文本/视觉双 fallback）/401 OAuth 四步恢复+needs_reauth 防幻觉
- kind 五分法路由（exclusive 双专属通道 last-writer-wins 动机在 plugins.py:1153-1164 注释）
