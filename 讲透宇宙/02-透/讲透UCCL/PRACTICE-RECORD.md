# 实践记录：UCCL understand 全链+真 bug 修复（2026-11-19）

## 1. 问题

UCCL 仓（多厂商 GPU 统一集合通信库，66 文件）需要走完 understand 流水线全链（批分析→图谱→onboard/explain→能力提炼），且用户三轮追加令（并发提速/能力工厂五类萃取/两新算法工具入列）在流水线中途到达，要求边跑边落闸。

## 2. 目标

①9 批批分析+merge+15 层图谱+finalize 0 issues；②onboard 8 节+explain 12 篇行号锚全源码核实；③CAPABILITY.md 五类萃取+技能候选；④全链纪律（台账/增量落盘/ionice）。

## 3. 假设

- H1：4 并发子代理安全（历史 4 并发 OK/5 并发 429）——全程未触发回落，**成立**。
- H2：tree-sitter 对 C/C++ 有系统性盲区，工人甄别条款可补齐——9 批实证盲区七类全命中（三类新形态：指针返回型/普通导出函数/extern "C" 块），**成立**。
- H3（可证伪）：explain 写手对照同构代码能发现真 bug——04 篇发现 L874 条件反转+主会话独立核实+红绿测试闭环，**成立**（证伪路径=若 874 无异于同构 L694/L823 则是工人误判，实测孤立差异坐实）。

## 4. 设计

DISPATCH-TEMPLATE 三占位符派发+跨批协调条款（防重复 ID）+每批增量落盘；merge 悬空边四义归因分类处置（前缀错位修回/真缺失补节点）；layers 用 community_layers.py 社区检测交叉校验；explain 用 graph_pagerank.py Top15 客观选篇+💎 能力标记回流。

## 5. 条件

仓 @2749cb7 干净；prepare 已在（18:03 另源生成，scan-result 与源码对账一致即采纳）；本机无 GPU（L2 测试全走 fake provider——UCCL_FAKE_DIR）；freeze 窗 14-18 时已过，全程 18:15-19:30 安全区。

## 6. 实施过程

批 1/2 并发 2 起步→提速令升 4→批 3-9 两波 4 并发零重派→merge（13 悬空=8+1 前缀错位+4 目标缺节点，全修）→NOTES 73 条收割→phase4→社区检测驱动 score_map/proto_v3 归层微调→15 层/15 步断言全绿→finalize 0/0+fingerprints 66→PageRank Top15→onboard+explain×2 组+CAPABILITY 主会话版三路并行→💎 增量合并 31 条→README/台账终态→（追加轮）874 红绿修复+ci-local ALL GREEN+commit 30cd98a→DISPATCH-TEMPLATE 固化升级。

## 7. 结果与证据

- 图谱 243n/496e/15 层/15 步，validate 0 issues 0 warnings，fingerprints 66@2749cb73（终态 @30cd98a 后源码两文件变更，增量更新待下轮）。
- onboard 6000 字 8 节 31 锚；explain 12 篇 130 锚 anchor_verify 全量 **0 真坏**（4 处 PyTorch 跨仓 gdb 栈引用判合法）。
- CAPABILITY 五类 31 条+SKILL-CANDIDATES 3 条 9/10 直列。
- **真 bug 修复**：coll_mixed.cpp:874 判据反转——修复前 `[rk0] RD r=2` 红、修复后 7 test 0 failure、ci-local ALL GREEN、commit 30cd98a。
- 全程零 1302/1308 中断；原仓 git status 仅预期 untracked。

## 8. 分析

写手甄别条款的产出上限被再次拉高：不是"纠正任务书路径"级，而是**发现维护者未见的真 bug**——机制=对照同构代码（三处 syncUser 写法二比一孤立差异）+"行号锚从源码核实禁止凭记忆"硬条款。测试盲区解释也完整：childMain4 跑了 AR/BC/AG/RS 唯独漏 RD，注释里写着 RD 却没跑——注释/代码漂移在测试里也会发生。两新工具（社区检测/PageRank）首用即各自抓住归层错误/替代拍脑袋选篇，零 token 成本兑现。

## 9. 失败与异常

- **主会话手工修悬空边后才发现 fix_edge_prefixes.py 已在库**——"新任务先查此库再写脚本"铁律违例（第三次犯），已把"先跑工具再手工"写进 DISPATCH-TEMPLATE 编排注意。
- 台账 Edit 一次错位（把批 3 行替换成阶段行）——上下文两处同格式表切换时未带足够上下文锚，当即发现修复。
- merge 的"Could not fix 13 issues"先 drop 后补模式有效但繁琐：前缀契约前置约定（已固化模板）才是根治。

## 10. 下一步

| 格 | 内容 |
|---|---|
| 立即 | 874 修复已提交（30cd98a）；DISPATCH-TEMPLATE 已升级 |
| 短期 | A 层 understand 队列下一仓（248 仓待用户裁决优先级） |
| 中期 | multivendor-gpu-comms skill 补"接管守门"节（CAPABILITY-SKILL-CANDIDATES 9/10 第 1 条） |
| 观察项 | L874 同类判据反转还有没有（全仓 `!= uccl.*Error` 模式 grep 审计一次即可闭环） |

## 附：实践质量八问

1. 目标——全链+三追加令全落闸，超预期产出真 bug 修复。
2. 设计——模板派发+算法工具校验，4 并发全绿零回落。
3. 条件——fake provider 让无 GPU 本机完成红绿闭环，条件明确。
4. 执行——按设计走；提速令/能力工厂令中途到达即时改道。
5. 测量——validate/对账/锚终验/红绿测试全外部化可复查。
6. 解释——bug 存活根因（测试漏 RD）与发现机制（同构对照）双重解释闭环。
7. 验证——874 修复经"红（实测 r=2）→绿（7/0）→全量 CI ALL GREEN→commit"四步独立可重复。
8. 迁移——盲区七类/前缀契约/同构对照法均已固化进模板与技能候选。

---

# 二轮追记（2026-11-19 21:5x-23:0x，@30cd98a 增量全链）

**背景**：一轮 explain 发现的 L874 真 bug 修复（30cd98a）→ 图谱基线过期 → 二轮全链刷新（总控跑批+driver 全链分工）。

**过程十字段精要**：
1. 目标：产物全量@新 HEAD；2. 路径：prepare 复用→9 批重跑→merge（3 悬空补建+旧图谱 56 节点资产搬回）→15 层/16 步→finalize 0/0→onboard/explain 全重写；
3. **1308 双杀零损失**：explain 双组 22:22 被五小时墙同杀——盘上 12 篇全部已落（「每写完一篇立即写盘」条款第 N 次成为决定性防线），死前留言只是字数打磨进度，产物合格直接采纳未复活；
4. **双实例并行收官**（Tai-e 协议第 6 例）：22:33 限额重置后总控线与 driver 线各自收尾——CAPABILITY 撞号 a16/e11×2 裁决（e11 总控版更全并入/a16 独有改号 a17），零覆盖损失；
5. **验证器格式盲区**：二轮写手用 `file.cpp:L123` 式锚，anchor_verify 冒号式 regex 只抓 38——自写 L 式补充验证器（裸 L 锚挂全篇提及文件多候选界内试探，SB3 轮口径）576 锚 0 真坏；「抽验器先 grep 实锚格式再写正则」钉版第 3 次实证；
6. 新勘误：mixed22.sh 口径污染（头注宣称三域三栈实为 2+2，沐曦从未参与——引用该脚本结论须按实际口径）+注释漂移家族 7 处。

**失败四义归因**（1308 双杀）：非假设错误/非设计缺陷——是**资源墙**（五小时限额），处置=查盘验收死前产物+采纳+不复活（产物已全），与 1302（瞬时限流 sleep 重试）严格区分。

**下一步**：①mixed22.sh 口径污染知会维护者（若其结论已进论文素材须复核）；②community_layers.py 加 phase4-input 格式自适应（e10）；③anchor_verify.py 加 L 式锚支持（本轮验证器未固化进 pipeline-bin——已知债）。
