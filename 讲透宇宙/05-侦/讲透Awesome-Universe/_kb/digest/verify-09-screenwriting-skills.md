---
unit: verify-09-screenwriting-skills
title: 验证 9：编剧 skill×智谱 agent（writing）
type: record
source: verify/9-screenwriting-skills.md
level: 工程
topics: [验证记录, writing 线, 编剧 skill, screenwriting-skills, system prompt, glm-5.3, max_tokens, reasoning_content, 微短剧剧本, Fountain 标注]
related: [card-writing, verify-07-novel-to-game, verify-11-h4-writing-zhipu, card-rating]
---
# 验证 9：职业编剧 skill 直接当 system prompt 并入 glm-5.3，77 秒产出一集微短剧剧本，人工复核结构达标判 PASS（23 行）
2026-11-13 生成并当日人工复核终判的验证记录（L3）：把 screenwriting-skills 的职业编剧方法论作为 system prompt 并入智谱 glm-5.3（L6），产出《战神归来》第1集·破铁（L8）。对 agent 的用处：一是拿到「SKILL.md 零改造即 system prompt」这条供给路线，二是记住 max_tokens 必须 ≥16000 这个硬阈值。

## 根本价值
回答「编剧 skill 的方法论能不能不改一行就进模型」。独特之处：验证对象是 skill 文件本身而非某个仓（L19），且给出了可复用的参数阈值与失败诊断数字（L18）。

## 关键结论
- 假设（RATING #9）：screenwriting-skills 职业编剧方法论可作为 system prompt 并入智谱 glm-5.3，产出结构达标的微短剧剧本（W3）（L6）。
- 产物：verify/9-assets-script.md《战神归来》第1集·破铁，1069 字，77 秒生成（L8）。
- 复核方式是人工复核结构判定，口径＝微短剧工业标准（L10）；五项全 ✓——3 秒钩子（L11）、身份反转（L12）、卡点付费钩（L13）、Fountain 标注（全 4 场 INT. 内景＋每场时长秒数，L14）、方法论痕迹（L15）。
- 方法论痕迹的两处证据：「它比三千万重」＝sw-dialogue 潜台词工艺；「签了它，我女儿今晚就能进移植名单」＝sw-premise-theme 的两难前提设计（L15）。
- **最常来查的坑**：glm-5.3 的 reasoning_content 计入 max_tokens——max_tokens=4000 时 reasoning 吃空、content 空串；生成类任务须 ≥16000（L18）。诊断数字：设 512 时 completion=509，其中 reasoning 500+、content 9（L18）。
- 并入路径：skill 文件（SKILL.md）即 system prompt，零改造成立；writing 线「机制拆解样本」供给路线打通（L19）。
- 成本：77 秒/集剧本，订阅内含（L20）。
- 终判：★核心弹药「已验证」，RATING #9 假设成立，writing 线剧本层（W3）钉版（L23）；文首状态同为「PASS——★升格已验证」（L3）。

## 去哪查
- L1-3 文首：生成／复核时间与状态（2026-11-13 13:58 生成 / 18:4x 复核）
- L5-7 问题（RATING #9 假设）
- L8-16 结果：L10 复核口径，L11-15 五项结构判定逐条
- L17-21 关键钉版：L18 max_tokens 阈值／L19 零改造并入／L20 成本
- L22-23 终判：已验证＋后续两条（换 skill 产题材变体；novel-to-game 桥可复用）

## 何时来查
- 问「智谱 glm-5.3 生成类调用 content 返回空串是怎么回事、max_tokens 该设多少」→ 先读本 digest，再读 L18
- 问「有没有已验证的剧本生成管线，产出长什么样」→ 读 L8-16
- 问「SKILL.md 能不能不改就当 system prompt 用」→ 读 L19、L23

## 局限与勘误
- 复核是人工结构判定（L10），五项 ✓ 是复核者按微短剧工业标准给的对勾，非量化指标。
- 只跑了一集（L8）；L23 的「换 sw-genre-anatomy/sw-scene-craft 可产题材变体」「novel-to-game 桥可复用此管线」是后续方向，本件未验证。
- 编号口径不一：源件 H1 写「verify/10」（L1），而所在文件名为 9-screenwriting-skills.md、产物为 verify/9-assets-script.md（L8）。
- 源件未见验收 caveat。
