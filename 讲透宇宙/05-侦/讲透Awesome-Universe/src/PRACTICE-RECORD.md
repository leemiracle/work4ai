# PRACTICE-RECORD — awesome-universe 弹药库战役（2026-11-12 ~ 11-18）

> 工程类十字段 v1（pipeline-bin/templates）。实践类型：实验×15+制造×3+探索×2+维护若干（方法论 §2 透镜）。

## 1. 问题（想解决什么）
本机开源资产（431 四线仓+2,549 agent 集群+74k 索引宇宙）中哪些项目能满足 finance/gameai/shortdrama/writing 四线的关键需求，成熟度（三真指标）与接入成本（无 CUDA→国产卡集群+智谱单通道）如何，值得投入的优先序是什么（QUESTIONS.md 根问题）。

## 2. 目标（期望结果）
四线各得到「需求→项目→评级→验证→接入建议」的弹药目录；关键弹药最小验证通过升格「已验证」。

## 3. 假设（预计发生什么）
H1 三真初判与可用性高相关；H2 dcat1 平台文字环节可跑（生成另议）；H3 akshare 三日稳定；H4 writing 长文仓×智谱兼容；H5 CCGS 模板可复用。

## 4. 设计（什么方法）
问题先行（QUESTIONS.md 双钻）→ 三真评级（RATING.md Top 10 队列）→ 分层验证（Layer A 零 LLM/B 智谱单点/C 全链）→ 失败四义归因迭代 → 组件串联成管线（Phase 3）→ 常态化（cron）。

## 5. 条件（变量约束资源）
智谱 coding plan 单通道（429/1302/冻结窗）；本机 JM9100 无 CUDA+clash 间歇死；节点 13 沐曦 C500×4（torch 缺位→容器被 shortdrama 会话启用）；节点 13 对 HF/魔搭 CDN 不通（本机→scp 通道）；两次整机死机（IO 过载）+一次 14-18 冻结窗。

## 6. 实施过程（实际做了什么）
Phase 0/1 盘点+catalog 四线+RATING 60★（11-13）；Phase 2 十项验证+H 系补齐（11-13~17，跨两死机三恢复）；Phase 3 串联：成片 v1.0→v1.1 字幕 BGM→v1.2 双音色（11-17）、连载五章+伏笔账+QC（11-17）、finance 周报+cron（11-17/18）。全程台账落盘、断点续跑、pkill/限流/代理三类坑反复钉版。

## 7. 结果与证据（测量到什么）
**verify/1-15 共 18 项验证全绿**：TradingAgents NVDA 全链（25min，SEC 真数据）/ai-hedge-fund 7s 应答/回测三件套双引擎交叉一致/akshare 三日 3-3/SoVITS 九层修复 CPU wav 397KB/Wav2Lip h264 成片/编剧 skill 全结构/长文 1813 字/n2g HTML 游戏 JS 验证过/CCGS scaffold build 53ms/huobao 分镜 8 段全合规/连载 T1-T5 五伏笔全回收+QC PASS/周报 WEEKLY_OK。产物：成片×3 版+章节×5+周报+13 份 verify 文档+10 工具脚本。

## 8. 分析（说明什么）
四线弹药全部实证且可互操作（三地协同：智谱文本/节点13 TTS/本机视频）；「应用层无基座」的结构性发现被验证路径印证（writing/shortdrama 的正确供给=skill 资产×LLM 通道而非平台选型）；H1-H5 全成立且 H1 超额（负样本 OGA 营销壳）。

## 9. 失败与异常（哪不符预期）
模型源九连坑（repo id 想当然→镜像残缺→SSL 重置→huggingface-hub 断代→假文件缺失→torchcodec/resampy/G2PW）；三次死机各损失 /tmp（模型双份保 n13 救回）；freeze 窗拦落盘（口头 checkpoint 补齐）；pkill -f 自匹配三形态；脚本内联 $i_RC 粘连。归因全部④实验条件/③工具缺陷，无一假设不成立。

## 10. 下一步（怎么改进）
①全集量产（47 镜×多音色）需与 shortdrama 会话协同容器排期；②立绘层等 I2V 完成接入；③周报 cron 7 天上限需长跑时重挂+扩个股池；④qc 任务书加「禁止复述账本进正文」条款；⑤RATING 长尾仓按需补验。
