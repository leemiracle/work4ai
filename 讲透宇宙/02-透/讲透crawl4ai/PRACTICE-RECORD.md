# PRACTICE-RECORD · crawl4ai understand 全链（2026-11-20 06:0x-09:3x）

**背景**：用户七连「继续完成所有」→ 按台账在案主线下一步开 A 层 understand 队列。选仓约束=8.5h 冻结窗：openclaw/opencode 无 clone、hermes 1557/dify 7130/firecrawl 1293/opencv C++ 2112 超窗——crawl4ai（87.5k★/97 文件）唯一稳完成目标。

**十字段精要**：
1. **目标**：A 层新仓全链（图谱+OB+EX+CAP+README），3h 预算
2. **路径**：两轮 ignore 收敛（杂项 35 裁净）→9 批 4 并发滚动派发（批回执即补派保持满载）→merge 4 悬空修→14 层/16 步→finalize 一次过 0/0→三路写作
3. **中断**：1308 五小时墙一次（06:04 layers/tour 工人被杀）→08:34 watchdog 恢复→盘点（merge 产物在盘+台账缺段补记）→重派 layers/tour——恢复链第 4 次实战零损失
4. **双实例撞车**（本轮最大事件）：08:57 并行实例（疑似 kylin-f3 understand-queue）归档我方 explain 07-12 另起 7 篇变体——组 2 工人按 Tai-e/DeepChat 协议 cp 恢复+RESTORE-NOTE 公告；driver 发 SendMessage 认领权公告；两套并存我方为正式版。**教训：fleet 多会话 era，长战役必须在产物目录也放认领公告（台账在仓内 .understand-anything/ 不够显眼——对方大概率没读到）**
5. **甄别产出**：任务书被源码纠正 3+4 处（RunManyReturn/构造注入/100 参数/L791 张冠李戴/pruned_tags→preserve_tags/延迟 import 口径收窄）；真勘误 10 条（Union import 即 NameError vs ≥3.10 声明=最重要、cdp 幽灵、legacy 断链、toknize 拼写等）
6. **工具首战**：community_layers 自适应版（前夜修复）直接吃 phase4-input——转换脚本退役；anchor_verify L 式+宽判池+IP 过滤实战（1138 锚 14 初报全消歧 0 真坏）

**实践八问**：
1. 达成？全链 8 环节全绿+CAP 29 条+A 层队列推进 1 仓
2. 证据？validate 0/0+1138 锚 0 真坏+14/14 抽验+两处勘误主会话独立坐实
3. 风险？双实例 write-write 撞车（已按协议零损失收场）；对方仍在写的可能（公告已发）
4. 浪费？首轮 prepare 杂项 35 文件（重跑一次 30s，可接受）
5. 意外收获？写手互检密度新高（组 2 工人跨批质检 lineRange 误报→实测零缺，报告质量透明）
6. 速度？06:0x-09:3x 净 3.5h（含 2.5h 强制中断）——97 文件仓全链最快纪录之一（与 Gymnasium 45min 批阶段同量级）
7. 沉淀？Tai-e 协议 fleet 版（产物目录公告）、CAPABILITY 29 条、双 dispatcher 参数序等新反模式
8. 下一步？①对方实例若继续写 crawl4ai 需人工裁决合并；②A 层队列下一仓（窗口允许时）；③Union/cdp/toknize 三勘误可报上游 issue（用户裁决）

**失败四义归因**（1308）：资源墙非任务失败——查盘+断点续派标准动作。
