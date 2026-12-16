# 讲透 hermes-agent（nousresearch/hermes-agent）

> Nous Research 开源个人助理 agent：Python 核心（gateway/runtime/tools）+ 三域 TS 前端 + 终端渲染库。264,519★（A 层队头）。全链完成于 2026-11-23 凌晨（f22 轮，批分析 127 批 4.8h + 写作组）。

## 全链状态

| 环节 | 状态 | 产物 |
|---|---|---|
| deepwiki | ✅ | `deepwiki/`（讲透Data2补齐组内） |
| understand 图谱 | ✅ **8708n/15581e/16 层/16 步 tour**（历史第三大，仅次 vLLM 14454n/WeKnora 12951n） | 仓内 `.understand-anything/knowledge-graph.json` @7df3aa34，validator 0/0，fingerprints 2233 |
| 批分析 | ✅ 127/127 批（3 批/worker 批量模式 ×44 组，4 并发滚动） | 48+ 分片，AST 重扫补边千余条 |
| onboarding | ✅ 6000 字 8 节 52 锚 | `onboarding/ONBOARDING.md` |
| explain | ✅ 12 篇 61k 字符，366 file:line 锚+续写锚 | `explain/01-12` |
| 锚终验 | ✅ 413 锚真坏 0（2 例 URL 端口 regex 误报） | — |

诚实账：批 118/119 ~50 条测试批悬置边+批 117 tested_by 因目标批未产未发（核心链路无损）；merge 仅 1 条边 drop（dev-no-hmr→vite.config.ts 前缀差）。

## 核心勘误与甄别（源码实证）

1. **god-file decomposition campaign 一手证据**：agent/turn_context.py、turn_finalizer.py、cli_agent_setup_mixin.py、cli_commands_mixin.py 四处 docstring 自证为分解战役产物并引用作战计划 `~/.hermes/plans/god-file-decomposition.md`；`_ra()` 补丁契约保全机制（agent_init.py）让测试 mock `run_agent.*` 不因搬迁失效。GatewayRunner 实为三 mixin 组装体（run.py:1895，mixin 本体 authz/kanban_watchers/slash_commands）。
2. **`hermes` 根文件是 262B 启动 wrapper**：仓库无 `hermes/` 包目录，"222 条引用"全是 `hermes_*` 文件名子串噪声。
3. **实测修正批回执数字**（写手防线）：tui_gateway/server.py 9405 行非 10167；main.cjs 188 fn+54 ipcMain 通道非 121；yoga Node 98 方法非 91；web api.ts 1950 行 97 静态端点+26 模板；web i18n 16 语种非 18；run_agent.py 现为 5348 行（AGENTS.md "~12k LOC" 过期）。
4. **LobeHub 双口径**：源码注释宣称 14,500+ agents，本地快照实收 505——两口径并注；另发现第六源之外的 OpenAI 技能源快照。
5. **`_c` memo 槽是源码手写**（`import { c as _c } from 'react/compiler-runtime'`，Ansi.tsx:2/39/364）非编译产物。
6. **平台全家 28 个 BasePlatformAdapter 子类**（核心 18+plugins 10）；FeishuAdapter L1409 起 3471 行；wecom 双模式（bot/WS+加密 XML 回调）；WeComAdapter 大小写实测钉版。
7. **安全甄别**：whatsapp allowlist 空名单=拒绝所有人（#8389）；docker-compose.windows 与 linux 安全收口策略相反；API-key 路径故意不预校验（曾拦截太多用户）。
8. **model-providers 28 插件**：12 带 Profile 子类；minimax 一插件三实例（:10/20/30）；copilot_acp 是唯一不走 HTTP 传输的例外。
9. **冷启动最小化**：main.py 顶层 import 仅 42 条+函数内延迟 76 处；subcommands 36 构建器仅 4 个 import _shared（防循环依赖刻意设计）。
10. **技能生态**：170 张技能卡（75+95，"400+"含在线源）；powerpoint 技能是 Anthropic 专有许可资产（© 2025 禁分发）；rpw 论文写作 SKILL 2377 行+bst 逐代改名考古（iclr2026 bst 自名 iclr2024）。
11. **approval.py L195 注释"灵感来自 Claude Code 2.1.113"**——与讲透ClaudeCode-REA 逆向成果互为对照。

## 工程价值

A 层最高星个人助理 agent 的完整解剖：god-file 主动分解战役的活标本（docstring 级作战记录）、冷启动延迟 import 纪律、三域前端别名隔离、多源技能注册表（skills_hub）、28 平台适配层的继承网治理。
