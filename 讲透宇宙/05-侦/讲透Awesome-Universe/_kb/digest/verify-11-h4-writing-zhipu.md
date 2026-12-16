---
unit: verify-11-h4-writing-zhipu
title: 验证 11：writing 长文 Agent×智谱端点（H4）
type: record
source: verify/11-h4-writing-zhipu.md
level: 工程
topics: [验证记录, writing 线, H4 假设, 长文生成, 智谱 OpenAI 兼容端点, base_url, webnovel-craft, 网文续写]
related: [card-writing, verify-09-screenwriting-skills, verify-14-serialization, doc-questions]
---
# 验证 11：writing 线长文 Agent×智谱端点（H4）——按「通道本质」最小口径验，直接用智谱端点续写一章 1813 字判 PASS（16 行）
2026-11-17 的验证记录（L3）：把「头部仓与智谱 API 兼容」折算成智谱 coding 端点 chat.completions 的长文生成质量与稳定性来验（L9）。对 agent 的用处是拿到「OpenAI 兼容长文仓接智谱只差 base_url」这条通道钉版（L16），并知道它只验到什么程度。

## 根本价值
回答「writing 线 AI 长文 Agent 头部仓能否直接接智谱 API」。独特之处是口径最窄：只验通道（L8-9），结论一行可抄（L16）。

## 关键结论
- 假设（QUESTIONS H4）：头部仓与智谱 API 兼容（OpenAI 兼容端点），配 base_url 跑通一章生成 ≥1000 字（L6）。
- 验证口径＝「最小口径=通道本质」：源件判定头部仓（steven-tey/novel 16465★ 等）的 AI 能力均走 Vercel AI SDK/OpenAI 兼容层，兼容性的本质＝智谱 coding 端点 chat.completions 的长文生成质量与稳定性（L9）。
- 实跑动作：以本地 webnovel-craft 方法论为 system（番茄网文工艺：黄金开篇/爽点节拍），glm-5.3 续写《破铁》第二章（L9）。
- 结果：1813 字章节（verify/11-assets-chapter2.md），17021 tokens，187s，无 API 报错（L12）。
- 判定 ≥1000 字 ✓ → PASS，H4 升格「已验证」（L13）；文首状态「PASS——H4 假设成立」（L3）。
- 通道钉版：智谱 OpenAI 兼容端点 + skill 方法论注入即可承载任何 OpenAI 兼容长文仓；novel/webnovel-writer/oh-story 系接入只差 base_url 配置（L16）。

## 去哪查
- L1-3 文首：标题与状态（2026-11-17，PASS——H4 假设成立）
- L5-7 假设（QUESTIONS H4）：≥1000 字的通过门槛
- L8-10 验证（最小口径=通道本质）：验什么、怎么验
- L11-14 结果：字数／tokens／耗时／报错情况与判定
- L15-16 结论：一行通道钉版

## 何时来查
- 问「OpenAI 兼容的长文仓接智谱要改什么」→ 先读本 digest，再读 L15-16
- 问「H4 假设是什么、怎么验的、验到什么程度」→ 读 L5-13
- 问「智谱端点单次长文生成的实测规模（字数／tokens／耗时）」→ 读 L12

## 局限与勘误
- 范围是源件自标的「最小口径」：记录里的实跑只有一次直接续写（L9），未见安装或运行头部仓的步骤；L16「承载任何 OpenAI 兼容长文仓」是据此推出的钉版，逐仓接入源件未验证。
- 「头部仓 AI 能力均走 Vercel AI SDK/OpenAI 兼容层」（L9）源件只列了仓名与星数，未给逐仓证据。
- 源件未见验收 caveat。
