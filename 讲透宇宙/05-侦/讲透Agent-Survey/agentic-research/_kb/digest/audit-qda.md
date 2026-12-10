---
unit: audit-qda
title: humanfia/qda 架构审计
type: audit
source: audits/qda-AUDIT.md
level: 工程
topics: [研究型 harness, judge 隔离, 信息最小化, bubblewrap 沙箱, GPU 预算墙钟折算, 论文版本差, hmz 依赖, 智谱 coding plan, 闭环量化搜索, LiveCodeBench]
related: [audit-cross-compare, audit-deepseek-harness, paper-qda-2611.23388]
---
# humanfia/qda：闭环量化搜索研究型 harness 的 D1–D14 全维审计
只读源码（HEAD dc39a02，2026-11-20；不联网不构建，2026-11-26 成稿）。给做「coding agent 闭环搜索」范式或研究 judge／agent 信息隔离与 GPU 预算调度的 agent 用；四单里唯一把论文 harness 与发布版逐条对账的审计。

## 根本价值
审计对象＝让通用 coding agent 在固定 GPU 预算内无人值守搜索 LLM 量化配方的研究型 harness（arXiv:2611.23388）。独特价值：①把「judge 与 agent 信息隔离」拆成三问三答＋两层墙逐行核验，是信息最小化的参考实现；②§2.13 的 15 条论文-源码版本差全部回锚核实，复现论文数字前必读；③§4.5 给出接智谱 coding plan 的通路与待核实项。

## 关键结论
- 定位与架构：agent 在无 GPU、无网络的沙箱里写配方与脚本，GPU 作业经白名单动词交宿主单一队列，judge 在沙箱外用隐藏参考数据打分、只回 KL 概览（L23）；三包单向依赖 qda_agent → qda_kl → qda_quant 由 CI 的 AST 检查强制、函数内 import 也查（L59）；claude／codex／dsh 三个 CLI 后端全经 hmz 驱动，没有 MCP（L66）；主干仅 2 个提交（同日 2026-11-20）、tag v0.1.0（L70）。
- 循环极简：整个搜索只有一条 goal 指令由 flow 反复重发，agent 醒来先读 notes/ 和 kl list 续跑（L94）；停止条件只有 GPU 截止是正常结束，没有「无改进即停」，预算花完为止（L95）。
- 信息隔离三问三答：held-out 数据 sandbox/strict 级读不到、默认 none 级读得到（L127）；打分细节读不到且与级别无关（L128）；账本改不了本轮裁决、none 级能改事后审计记录（L129）。
- 默认不设防是最大缺口：整套强制只在 sandbox/strict 生效而产品默认是 none（L135）；收据链默认关闭 require_build_receipt=False（L136）；污染检查跳过 .safetensors 与超过 64 MiB 的文件（L137）。
- 两层墙与凭据：agent 作业 bwrap --clearenv 不继承宿主变量、GPU 设备节点只给作业那张卡（L144）；回合跑在空根 tmpfs，理由是只读宿主根仍能 connect() 到任意路径型 unix socket（L146）；凭据在每一级都进 agent 回合（L155）。
- GPU 预算是墙钟折算不是用量计量：budget_gpu_hours × 3600 ÷ 卡数 = wall_s，没有抢占只有截止取消、卡闲置也计入预算（L165）；agent token 成本取自 hmz 价目表快照，价目表外的模型没有成本数字（L168）。
- D12 后端可换性：配置层是真的、行为层证据薄——公开的后端不变性证据只有两个模型各一轮搜索的六个均值，且 flow._recycle 读写 hmz 私有属性带版本守卫（L182）；api_route.py 不是路由器，是开跑前可达性探针，动机是曾有无 API 路由的节点把搜索跑到截止（L176）。
- 论文与发布版不是同一份 harness：论文 arXiv v1 与 2026-11-20 发布的 0.1.0 两者不是同一份指令与配置（L218）；第 1、2、3、10 条都是论文对隔离的描述变成建议、默认关闭或有扫描缺口，第 11 条 w/o-infra 消融在发布版无法原样重跑（L238）。
- 接智谱 coding plan：dsh 后端按设计就是 OpenAI 兼容的 chat completions 客户端、运行时只在 base URL 后拼 /chat/completions，形制上可指向 coding plan 的 /api/coding/paas/v4（L302）；待核实四条——stock 协议字段、工具调用与流式兼容、claude/codex 路径协议、glm 不在价目表故成本上限失效（L304）；API 连续失败超过 600 s 搜索提前收尾，限额窗口要排进计划（L305）。

## 去哪查
- L1-17 文首＋§0 写作进度
- L19-80 §1 项目画像（定位／架构／体量／成熟度）
- L82-119 §2 总述＋D1/D3/D4/D6
- L121-161 §2.5–2.6 D8 信息隔离双重点
- L163-182 §2.7–2.8 D13 GPU 预算／D12 后端可换与 hmz
- L184-214 §2.9–2.12 judge／工程卫生／可复现／弱命中维度
- L216-238 §2.13 论文-源码版本差（15 条＋2 处较轻出入）
- L240-314 §3 适合与否＋§4 可行性（含接智谱、未核实）
- L316-361 §5 改进方案 P0/P1/P2
- L363-382 附：D1–D14 横向对比速查表
- L384-389 主会话验收批注＋L391-393 主会话补注

## 何时来查
- 问「judge 与 agent 信息隔离怎么设计」→ L121-138 三问三答＋L140-161 墙与凭据
- 问「QDA 能不能接智谱 coding plan」→ L300-305 通路与待核实
- 问「论文数字能否照仓库复现」→ L216-238，配合 paper-qda-2611.23388
- 问「四单横向对比里 QDA 位置」→ L363-382 速查表，配合 audit-cross-compare

## 局限与勘误
- 审计边界（L5）：全程只读、不联网不安装不构建不跑测试；量化算法不在范围。
- §4.6 未核实与未覆盖（L307-314）：hmz 只读被 QDA 调用的路径；未裁定：hmz 是否有公开仓、sentry-sdk 是否实际外发数据、与智谱端点的协议兼容性。
- 验收批注（L384-389）：✅ 321 个去重锚零坏锚；勘误 1 处（test_docs.py 并非只覆盖一页）＋补注 3 处（D4 锚格补 prompt/__init__.py:361-367；4xx 拒启动只对未配 fallback 的运行成立；P0-1 锚区间改 none.py:101-122，none 级不等于回合零约束——回合 permission 仍按 sandbox 设置给）。
- 主会话补注（L391-393）：卡上 11 处 configs/search.yaml 锚实际落在 packages/qda-agent/configs/search.yaml（仓根无同名文件），读数不受影响；引用按实际路径写。
