# 讲透 x1xhlol/system-prompts-and-models-of-ai-tools

> **AI 工具系统提示词汇编**（docs 型仓，无代码）。社区维护者 x1xhlol 收录的 30 余家 AI 产品真实系统提示词转储：Claude Code / Cursor / Windsurf / VS Code Copilot / Codex CLI / Devin / Amp / Augment / Manus / v0 / Lovable / Emergent 等。

## 全链状态表

| 阶段 | 状态 | 产物 |
|---|---|---|
| deepwiki | —（上游仓库非代码项目，DeepWiki 无 wiki，不适用） | — |
| understand 图谱 | ✅ 2026-11-12 | 仓内 `.understand-anything/knowledge-graph.json`（137n/103e/11 层/16 步 tour，validator 0 issues，fingerprints 137 文件@39fa6cf1） |
| onboarding | ✅ 2026-11-12 | `onboarding/ONBOARDING.md`（4669 字不计空格，8 节，锚 15+ 全源码核实） |
| explain | ✅ 2026-11-12 | `explain/` 6 篇（2045-2240 字/篇不计空格，六节结构，10 处行号锚独立抽验 100% 命中） |

**图谱快照**：commit `39fa6cf1`（2026-06-10 上游快照）· 137 节点（document 84 + config 53）· 103 边（documents 22 + related 81）· 11 层（L01 门面 3 / L02 Anthropic+Z.ai 8 / L03 Cursor+Windsurf 9 / L04 VSCode+Xcode 15 / L05 五厂 IDE 12 / L06 开源 CLI 7 / L07 工程 Agent 13 / L08 前端生成 11 / L09 通用 Agent 11 / L10 垂直场景 15 / L11 上游遗留元数据 33）· 16 步 tour 恰好覆盖全部 104 份内容节点。

## 本仓要点（详见 explain）

- **骨架血统**：Z.ai Code 开篇与 Claude Code 逐字同源（`Z.ai Code/prompt.txt:3` ↔ `Anthropic/Claude Code/Prompt.txt:1`）；Cline 是 CodeBuddy Craft/Antigravity/Traycer 共同祖先；Bolt→Leap.new artifact 协议传承。
- **双模型调优**：Amp 双 YAML 共享同一 19 工具集（gpt-5.yaml:628-1934）但系统提示词按 Claude/GPT-5 两套写法整体重写。
- **六模式提炼**：工具文档内嵌 / 顺序分片链（Poke p1-p6）/ 双模型调优版 / 意图分类器前置（Kiro 三值和为 1）/ 进度叙事规范 / 角色身份锁（Canary 套话）——见 explain/05。
- **勘误区（引用前必读）**：Comet/Lovable/Emergent 三家 "Tools.json" 均非合法 JSON（三种不同坏法：Markdown 文档 / JSON 后追加 Extra data / 纯文本标题）；Augment Sonnet 版:4 畸形日期占位 1848-15-03；33 份 `.understand-anything/config.json` 为上游快照遗留占位（目录名带不带空格=真假语料判别式）——见 explain/06。

## 相关产物

- 讲透ClaudeCode-REA（Claude Code 二进制逆向，与本仓 Claude Code 2.0 转储可互证）
- 讲透宇宙/02-透/ 同层目录（Goose/MetaGPT/agentscope 等 agent 生态图谱）
