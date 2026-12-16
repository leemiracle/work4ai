# 讲透 ponytail（DietrichGebert/ponytail）

> 多宿主 CLI 插件：一份提示词哲学分发到 OpenCode/Gemini/Claude Code/Cursor/Copilot/pi/Grok/Kiro 八宿主。193,913★。全链完成于 2026-11-23 晨（f22 轮，17 批+写作组）。

## 双实例说明（2026-11-23 09:55 裁决）

本单元被两个 watchdog 恢复世代各完整做了一遍（世代 B 01:5x-02:07 版 286n/511e+12 篇 explain；世代 A 09:3x 版 268n/398e+6 篇 explain）——两版独立完成同 17 批，互为免费交叉验证。**现盘图谱为 268n/398e 版（时间新）、ONBOARDING 为 A 版、explain 18 篇并集全保留、README 本体为 B 版**。台账 f22-ua-progress.md 有完整裁决记录。

## 全链状态

| 环节 | 状态 | 产物 |
|---|---|---|
| deepwiki | ✅ | `deepwiki/` |
| understand 图谱 | ✅ 268n/398e/12 层/16 步 tour（B 版曾为 286n/511e/16 层，双版交叉验证） | 仓内 `.understand-anything/knowledge-graph.json` @96608e07，validator 0/0，fingerprints 137 |
| onboarding | ✅ A/B 融合版 5998 字 66 锚（写手自主执行双实例协议：B 版优质内容验证并入+失实修正+缺失补齐） | `onboarding/ONBOARDING.md` |
| explain | ✅ **18 篇并集**：B 系列 12 篇 69k 字符（01-plugin-runtime~12-governance-user）+ A 系列 6 篇 21.7k 字符（01-hooks-config~06-skills-i18n） | `explain/` |
| 锚终验 | ✅ B 版 461 锚真坏 0（126 例别名锚假阳性钉版）；A 版 196 锚 0 坏 | — |

## 核心勘误与甄别（源码实证）

1. **四 manifest 深浅悬殊**：plugin.yaml 是 Hermes 全量声明（双钩子+6 命令+6 技能，L6-21）/opencode.json 仅 3 行 $schema 空壳/gemini-extension.json 靠 contextFileName 单字段/plugin.json 占位名——同一产品在四宿主的契约面差异极大。
2. **一包多宿主落点**：`.opencode/plugins/ponytail.mjs` ESM/CJS 双栖（createRequire 桥 L24，export default 单对象服务 OpenCode V1/V2 双 API）；package.json main/exports 双出口。
3. **命令三载体矩阵**：`.opencode/command` md×6 与 `commands/` toml×6 逐字同源（仅 `$ARGUMENTS`→`{{args}}` 占位符差异）+plugin.yaml 第四声明；tests/commands.test.js 三闸自嘲 "a copied regex only tests the copy"。
4. **规则拷贝防漂移**：五份裸拷贝 md5 逐字节一致（a7bdf895）+`.cursor/.kiro` 两份带 frontmatter 剥壳归一；check-rule-copies 九目标守卫（7 拷贝+AGENTS.md+SKILL.md）。
5. **基准三臂治理**：CONTRIBUTING 钉版规则集变更须同任务同模型 ≥6 runs 否则 PR 关闭；06-17 报告 SUPERSEDED（SessionStart 钩子污染基线致 LOC 假象→06-18 修复）；OpenAI 推理模型反转（gpt-5.5 反贵 39%）；复现脚本已在上游 #1042 删除。
6. **勘误（onboard 新证）**：tour 第 5 步"自然语言模式切换（含中文/表情别名）"不成立——命令匹配仅 `/^[/@$]ponytail/` 三前缀（mode-tracker.js:54），自然语仅 'stop ponytail'/'normal mode' 两句英文（config.js:41-42）。图谱层过度概括，已按源码改写。
7. **安全设计**：subagent 用 vm.runInNewContext 100ms 超时防正则回溯炸弹（#658）；ponytail-map.js 自标 "shortcut: regex, not a parser"（L9-10）。
8. **模板坑**：.env.example 只列 ANTHROPIC_API_KEY，gemini/gpt 配置实际需要 GOOGLE/OPENAI 键；tasks.py 大量 import 是评分器夹具字符串非文件依赖。
9. **树-sitter 盲区新形态**：promptfoo 三测量器为匿名 `module.exports` 箭头函数（correctness L273-291/behavior L48-54/loc L4-15）提取器全漏，手工建节点。

## 工程价值

跨宿主插件分发的完整治理样本：单一事实源（skills 正本+AGENTS.md）→ 多载体生成 → md5 级防漂移守卫 → 三臂基准门槛 → SUPERSEDED 报告链。对"一份提示词如何工程化交付八个生态"给出了全流程答案。
