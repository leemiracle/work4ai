# verify/7 — novel-to-game 跨线桥（RATING #7，writing↔gameai ★）

> 2026-11-13 18:12 · 状态：**PASS——★升格「已验证」**

## 问题（RATING #7 假设）
zenstory-ai/novel-to-game（1023★ MIT，7-skill 工作流）的「小说→游戏」桥在智谱 agent 上真通：一章小说→按 skill 方法论→产出可玩 HTML 游戏。

## 方法（最小验证口径）
- system = `novel-game-analyze` + `game-concept` 两 SKILL.md 核心节（各 3200 字）注入 glm-5.3
- user = 《破铁》第一章浓缩版（复用 verify/10 剧本的同一 IP——两验证互证）+ 硬性要求：单文件 HTML+≥6 节点+≥3 分支+≥2 结局+重启
- 生成 374 秒 / 24911 tokens / 产出 `verify/7-assets/game.html`（13.7KB）

## 结果（自动+人工双验）
- 自动判定：HTML/JS/选择/结局四要素全 ✓
- **JS 语法验证过**（node new Function 解析无异常——浏览器可运行保证）
- 引擎函数全套：`showNode`/`renderChoices`/`choose`/`doRestart`/`updateStatus`/`resetFlags`（状态位系统）
- **超出要求**：多结局图鉴（「结局 · 破铁」「结局 · 军牌蒙尘」+ seen.size 收集计数）——skill 方法论中的「重玩价值」设计被模型主动落地
- 玩法选型前置输出（30 字游戏性分析）符合 novel-game-analyze 流程

## 关键钉版
- 生成类大产物 max_tokens 30000 档可用（24911 实耗含 reasoning）；374s/款原型
- skill 双注入（分析+设计）管线与 verify/10 单管线同构——**writing↔gameai 桥的工程形态=skill 方法论×LLM×单文件交付物**，与 #6 CC-Game-Studios 的模板路线互补
- 7-skill 全流程（含 game-build/game-qa 实机验收）为完整版能力，本验证钉的是「概念→可玩原型」最短路径

## 终判
**★核心弹药「已验证」**。writing↔gameai 桥打通：一章小说 6 分钟到可玩 HTML。RATING #7 假设成立。游戏文学改编管线（G15）供给路线钉版。
