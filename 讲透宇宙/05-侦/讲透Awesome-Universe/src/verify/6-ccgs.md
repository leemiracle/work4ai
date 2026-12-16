# verify/6 — CC-Game-Studios（donchitos/claude-code-game-studios，RATING #6，gameai ★）

> 2026-11-13 19:0x · 验货口径 · 状态：**PASS（结构+工程双实锤）——「待验证」解除，★升格（结构性）**

## 问题（RATING #6 假设）
CC-Game-Studios（AI 做游戏模板）可用：跑模板→产出可打开游戏工程。

## 方法（验货口径裁定）
完整跑=49 subagents+78 skills 装进 Claude Code 会话（重度生态，且与 #7 已验管线重复）。本验证取**验货口径**：结构盘点+agent 质量+web 引擎 scaffold 真构建。

## 结果
1. **结构实锤**：`.claude/agents/` **49 个**真 agent 定义（game-designer 244 行等，创意总监/音频总监/经济设计师/无障碍专家/Godot 四专家……分工完整）；`.claude/skills/` **78 个**；engines（web/godot/unity/unreal）+genres（chipsets 美术方向）+hooks+rules+scripts 全生态
2. **Web scaffold 真构建**：`.claude/engines/web/scaffold/`（Vite+TypeScript+Vitest+Playwright+Canvas2D+Web Audio 完整工程，tests 带 .tmpl 防冲突机制——设计成熟）→ 复制到 /tmp → `npm install`+`npm run build` **成功**（vite ✓ built in 53ms）——「产出可打开游戏工程」主张成立
3. **引擎参考版本钉死**：docs/engine-reference/web/VERSION.md pin 版本——可复现性设计

## 关键钉版
- 官网口径 [donchitos/claude-code-game-studios](https://github.com/donchitos/claude-code-game-studios)（WebSearch 定位；49 agents/72 skills 的社媒说法与实盘 49/78 有出入，以实盘为准）
- 该仓与 novel-to-game 互补定位：CCGS=**工程基座**（scaffold+测试+引擎版本钉死），n2g=**改编方法论**（小说→游戏设计）；gameai 线 G13「AI 做游戏」双层供给齐
- 嵌套 clone 坑：`cd X/repos || cd X; mkdir -p repos/y` 会建成 X/repos/repos/y——mkdir 用绝对路径

## 终判
**★升格（结构性已验证）**。gameai 线 AI 游戏工厂基座可用；后续真跑「make me a game」全流程（装进 Claude Code 会话）按需排期。
