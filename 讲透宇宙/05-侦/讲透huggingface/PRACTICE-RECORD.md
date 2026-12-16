# PRACTICE-RECORD — huggingface 集群双流水线战役（2026-11-17 10:00 → 11-18 02:05）

> 工程类十字段 v1 · 产物索引：work4ai/讲透huggingface/（组 README+四仓目录）

## 1. 目标与结果
用户令：huggingface 集群（297 仓）deepwiki 流水线 + 关键仓 understand 流水线。**结果：deepwiki 297/297 三层分流（TRUE_100×136+repo-docs×156+空仓×4+1 特例）；understand 四仓全链毕业（transformers 23,976n/diffusers 5,391n/candle 3,237n/tokenizers 857n=33,461 节点/94,806 边+ONBOARDING×4+explain 48 篇 24 万字）**，全集群史上最大图谱群。

## 2. 关键决策与理由
- 恢复 understand 时并发从用户令的 8-9 收敛回钉版 4（1308 提前打穿实证）；错峰滚动+断点纪律优先于吞吐。
- diffusers 首扫 142 批发现混入 tests/docs/examples→立即补裁重扫 44 批（省 ~100 批额度）。
- explain 旧轮产物（transformers 11-11 版）按"架构稳定主题+结构齐"口径接受不重写。

## 3. 实际过程（要点时间线）
11:07 发车 deepwiki（11:20 完成）→ 11:2x understand prepare×4 → 12:50 首轮 1308 团灭 → 15:29 重置复活 → 18:46 二轮团灭 → 20:30 重置 → 21:0x 手动 unfreeze（cron 被并行会话三次回滚）→ 22:14 三轮团灭（explain 两仓死于终审）→ 01:30 重置 → 02:05 四仓毕业归档。凌晨 fleet 静默瘫痪（Enter 粘贴坑）修复至 03:17 大部队复活。

## 4. 失败与异常（四义归因）
- **1308×3 团灭**（条件与假设不一致：额度供给<并发需求）→ 断点纪律零最终损失，watchdog+重置点 kick 自动恢复。
- **fleet 静默瘫痪 11h**（测量工具不准：kick-all 日志"sented"≠执行——`tmux send-keys Enter` 被 claude TUI 解释为粘贴态换行，消息堆叠不提交）→ 根因 C-m 修复+kick-all 脚本根治；**教训：注入类操作的成功判据必须看 pane 消费而非发送回执**。
- freeze/unfreeze 三次拉锯（双会话各持口径）+unfreeze fg→C-l 间隔 0.2s 截断→1.5s 修复。
- pgrep 爆炸（procps 间歇 bug）→ ps 枚举替代。

## 5. 产出与证据
四仓 validator 全 0 issues+fingerprints 基线；抽验锚命中（tokenizers lib.rs:128 实证等）；两 explain 组死于终审由主会话补验 24/24 结构 OK；断言体系（POLLUTED 守卫/heredoc 三件套/AMBIG 消歧十一战）全程护栏。

## 6. 数据
136 TRUE_100 收录率 45.8%（大 org 合理）；AMBIG 消歧累计 ~250 条；depends_on 盲区补偿 ~700 条（TYPE_CHECKING/桶/延迟导入三大形态）；transformers 十五大派生枢纽网络。

## 7. 新钉版（可复用资产）
①tmux send-keys 对 claude TUI 用 **C-m 不用 Enter**（粘贴坑）②wait 通道通知积压致时间感漂移——date 实测为准 ③SIGSTOP→fg 恢复的 TUI 输入坏死需 Escape+C-c+resume 重启 ④短路径锚消歧（zoo 轮口径）⑤信任框/选择器注入序列 ⑥org 子集群新进线需查 inventory 防漏兜底。

## 8. 合作
双实例协同第五例（transformers 批 92-116+finalize 由 pts/3 线完成，免费交叉验证）；批分析组断点续跑零损失实录×3。

## 9. 下一步（四格不许空）
- **继续做**：四 org deepwiki 收割（进行中）+understand 第二批仓（lerobot/accelerate/hub 待用户点名）
- **待裁决**：transformers explain 是否基于新图谱重写；understand 队列扩展
- **停止做**：无
- **新发现**：a85b5696 会话自带 3:16am 定时任务（其自演化的调度，观察中）

## 10. 一句话
三天两夜的 huggingface 集群战役以 33,461 节点图谱群收官——最大的收获不是图谱，是三条钉版（C-m 注入/断点纪律/双实例协议）让下一次更快。
