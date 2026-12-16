---
unit: verify-07-novel-to-game
title: 验证 7：novel-to-game 跨线桥（writing↔gameai）
type: record
source: verify/7-novel-to-game.md
level: 工程
topics: [验证记录, 跨线桥, novel-to-game, writing 线, gameai 线, skill 双注入, glm-5.3, max_tokens 30000, 单文件 HTML 游戏, 多结局]
related: [verify-09-screenwriting-skills, verify-06-ccgs, card-writing, card-gameai]
---
# 验证 7：novel-to-game 跨线桥——两份 SKILL.md 注入 glm-5.3，一章小说 374 秒变可玩 HTML 游戏，判 PASS（26 行）
2026-11-13 的验证记录（L3）：把 zenstory-ai/novel-to-game 的 skill 方法论并进智谱 agent，一章小说产出单文件 HTML 游戏（L6）。对 agent 的用处：要复用「小说→可玩原型」最短路径时，直接拿注入配方、硬性要求清单与 max_tokens 档位。

## 根本价值
回答「skill 方法论能否把小说直接变成可玩游戏」。独特之处是钉出一条跨线工程形态——writing↔gameai 桥＝skill 方法论×LLM×单文件交付物（L22），且与 CC-Game-Studios 的模板路线互补（L22）。

## 关键结论
- 假设（RATING #7）：zenstory-ai/novel-to-game（1023★ MIT，7-skill 工作流）的桥在智谱 agent 上真通——一章小说→按 skill 方法论→产出可玩 HTML 游戏（L6）。
- 注入配方：system＝`novel-game-analyze` + `game-concept` 两 SKILL.md 核心节（各 3200 字），注入 glm-5.3（L9）。
- 输入与硬性要求：user＝《破铁》第一章浓缩版（复用 verify/10 剧本的同一 IP，两验证互证）＋单文件 HTML、≥6 节点、≥3 分支、≥2 结局、重启（L10）。
- 规模：生成 374 秒 / 24911 tokens，产出 `verify/7-assets/game.html`（13.7KB）（L11）。
- 自动判定 HTML/JS/选择/结局四要素全 ✓（L14）；JS 语法验证过（node new Function 解析无异常）（L15）。
- 引擎函数全套：`showNode`/`renderChoices`/`choose`/`doRestart`/`updateStatus`/`resetFlags`（状态位系统）（L16）。
- 超出要求：多结局图鉴（「结局 · 破铁」「结局 · 军牌蒙尘」＋ seen.size 收集计数）——skill 方法论中的「重玩价值」设计被模型主动落地（L17）。
- **最常来查的阈值**：生成类大产物 max_tokens 30000 档可用（24911 实耗含 reasoning）；374s/款原型（L21）。
- 终判：★核心弹药「已验证」，一章小说 6 分钟到可玩 HTML，RATING #7 假设成立，游戏文学改编管线（G15）供给路线钉版（L26）。

## 去哪查
- L1-3 文首：时间与状态（2026-11-13 18:12，PASS——★升格已验证）
- L5-7 问题（RATING #7 假设）
- L8-12 方法（最小验证口径）：L9 注入配方／L10 输入与硬性要求／L11 规模与产物路径
- L13-19 结果（自动+人工双验）：L14-15 自动判定与语法验证／L16 引擎函数／L17 多结局图鉴／L18 前置玩法分析
- L20-24 关键钉版：L21 max_tokens 档位／L22 工程形态与互补定位／L23 验证范围
- L25-26 终判

## 何时来查
- 问「想把小说章节变成一个能玩的原型，有没有已验证的做法」→ 先读本 digest，再读 L8-12、L20-24
- 问「生成一个十几 KB 的 HTML 游戏该给多少 max_tokens」→ 读 L21
- 问「novel-to-game 和 CC-Game-Studios 怎么分工」→ 读 L22，再读 verify-06-ccgs 的 L18

## 局限与勘误
- 范围是源件自标的最小验证口径（L8）：7-skill 工作流只注入了 2 个 SKILL.md（L6、L9）；7-skill 全流程（含 game-build/game-qa 实机验收）未跑，本验证钉的是「概念→可玩原型」最短路径（L23）。
- 「可玩」的证据是四要素自动判定加 JS 语法解析（L14-15）；结果标题写「自动+人工双验」（L13），但源件未逐项标明哪些是人工验的，也未记浏览器实玩。
- 源件称互证的另一验证为「verify/10」（L10、L22），该件在本库是 verify-09-screenwriting-skills（其 H1 自标 verify/10）。
- 源件未见验收 caveat。
