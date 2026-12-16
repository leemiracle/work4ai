---
unit: verify-06-ccgs
title: 验证 6：CC-Game-Studios（gameai）
type: record
source: verify/6-ccgs.md
level: 工程
topics: [验证记录, gameai 线, CC-Game-Studios, claude-code-game-studios, 验货口径, agent 定义盘点, web scaffold, Vite 工程, 工程基座, 嵌套 clone 坑]
related: [verify-07-novel-to-game, card-gameai, card-rating]
---
# 验证 6：CC-Game-Studios 按验货口径验——49 个 agent 定义＋78 个 skill 盘点，web scaffold 真构建成功，判结构性 PASS（22 行）
2026-11-13 的验证记录（L3）：没有把整套生态装进 Claude Code 会话跑，而是裁定为「验货口径」——结构盘点＋agent 质量＋web 引擎 scaffold 真构建（L9）。对 agent 的用处：要选 AI 做游戏的工程基座时，知道这个仓实盘有什么、构建是否真能过，以及它只验到了结构层。

## 根本价值
回答「CC-Game-Studios（AI 做游戏模板）是否可用：跑模板→产出可打开游戏工程」（L6）。独特之处是给出了与 novel-to-game 的分工钉版——CCGS＝工程基座，n2g＝改编方法论（L18）。

## 关键结论
- 假设（RATING #6）：CC-Game-Studios 可用，跑模板→产出可打开游戏工程（L6）。
- 验货口径的理由：完整跑＝49 subagents＋78 skills 装进 Claude Code 会话，属重度生态，且与 #7 已验管线重复（L9）。
- 结构实锤：`.claude/agents/` 49 个真 agent 定义（game-designer 244 行等，含创意总监/音频总监/经济设计师/无障碍专家/Godot 四专家）；`.claude/skills/` 78 个；另有 engines（web/godot/unity/unreal）、genres、hooks、rules、scripts（L12）。
- Web scaffold 真构建：`.claude/engines/web/scaffold/` 是 Vite＋TypeScript＋Vitest＋Playwright＋Canvas2D＋Web Audio 完整工程（tests 带 .tmpl 防冲突机制）；复制到 /tmp 后 `npm install`＋`npm run build` 成功（vite ✓ built in 53ms）——「产出可打开游戏工程」主张成立（L13）。
- 引擎参考版本钉死：docs/engine-reference/web/VERSION.md pin 版本，属可复现性设计（L14）。
- 口径勘误：社媒说法 49 agents/72 skills，实盘是 49/78，以实盘为准（L17）。
- 互补定位：CCGS＝工程基座（scaffold＋测试＋引擎版本钉死），n2g＝改编方法论（小说→游戏设计）；gameai 线 G13「AI 做游戏」双层供给齐（L18）。
- 通用坑：嵌套 clone 时 `cd X/repos || cd X; mkdir -p repos/y` 会建成 X/repos/repos/y——mkdir 用绝对路径（L19）。
- 终判：★升格（结构性已验证），gameai 线 AI 游戏工厂基座可用（L22）；文首状态「PASS（结构+工程双实锤）」（L3）。

## 去哪查
- L1-3 文首：时间、口径、状态（2026-11-13 19:0x，验货口径，PASS）
- L5-7 问题（RATING #6 假设）
- L8-10 方法（验货口径裁定）：为什么不完整跑
- L11-15 结果：L12 结构盘点／L13 scaffold 构建／L14 版本钉死
- L16-20 关键钉版：L17 口径勘误／L18 与 novel-to-game 分工／L19 嵌套 clone 坑
- L21-22 终判

## 何时来查
- 问「有没有已验证的 AI 做游戏工程基座，它实盘有多少 agent 和 skill」→ 先读本 digest，再读 L12-14
- 问「CC-Game-Studios 和 novel-to-game 该选哪个」→ 读 L18，再读 verify-07-novel-to-game 的 L22
- 问「clone 到嵌套目录时路径建错了怎么回事」→ 读 L19

## 局限与勘误
- 源件自标范围是验货口径（L9）：没有把 49 subagents＋78 skills 装进会话完整跑；「make me a game」全流程列为后续按需排期（L22）。
- 升格级别是「结构性」（L3、L22），即结构盘点＋一次 scaffold 构建成功（L12-13），不代表模板端到端出游戏已验。
- 源件自带口径勘误：社媒的 49 agents/72 skills 与实盘 49/78 有出入（L17）。
- 源件未见验收 caveat。
