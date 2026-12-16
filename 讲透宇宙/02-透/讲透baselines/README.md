# 讲透 baselines（openai/baselines）

openai/baselines 全链知识库：OpenAI 官方 RL 基线算法库（TF1 实现，stable-baselines3 直系祖先），DQN/PPO 两代/A2C/ACER/ACKTR/TRPO/DDPG/HER/GAIL 全算法族 + common 基础设施（vec_env 向量化环境/atari_wrappers 预处理/策略分布系统/网络构建件）。

## 全链状态

| 阶段 | 状态 | 产物 |
|---|---|---|
| 批分析 | ✅ 12/12 批（19 产物文件含分片） | 仓内 `.understand-anything/intermediate/`（已 finalize 清理） |
| merge + 悬空边修复 | ✅ 561n/1424e | 88 条类型前缀错位边规范化救回 + 6 漏符号节点补建（fmt_row/atari_arg_parser/safemean/get_learn_function/read_json/conv_to_fc，行号源码核实），死边清零 |
| layers | ✅ 16 层 | file 节点全集断言 169/169，全节点唯一入层 561/561 |
| tour | ✅ 16 步 | 131 节点引用全存在性断言 |
| finalize | ✅ 0 issues 0 warnings（内置+独立双校验） | 仓内 `.understand-anything/knowledge-graph.json` |
| fingerprints | ✅ 169 文件基线 @ea25b9e8 | 仓内 `.understand-anything/fingerprints.json` |
| onboarding | ✅ 5029 字符 8 节 38 锚（抽验 10/10） | [ONBOARDING.md](ONBOARDING.md) |
| explain | ✅ 6 篇 | [explain/](explain/) 六节结构，行号锚全源码核实 |

## 图谱规模

- 561 节点 / 1424 边 / 16 层 / 16 步 tour
- 分层：工程根(L01)→入口日志(L02)→common 四大件(L03-L07)→算法谱系四组(L08-L15)→测试矩阵(L16)
- 仓库：/usr-data/data2/repos/agent-repos/openai/baselines @ea25b9e8，169 文件

## 源码级实证勘误

1. **acer/policies.py 必炸死文件**：:3 `from baselines.common.policies import nature_cnn`——common/policies.py 无此符号（真身在 common/models.py:15），import 即 ImportError，全仓零消费者
2. **mpi_fork 同名双实现**：common/mpi_fork.py:3（bind_to_core 版）vs her/util.py:88（extra_mpi_args 版），HER 用自己的
3. **ddpg 双实现并存**：ddpg.py 主力 vs ddpg_learner.py 早期化石
4. **her/experiment/plot.py:1 DEPRECATED** 指向 common/plot_util
5. **.benchmark_pattern** 1 字节空占位遗迹

## 相关知识库

- 讲透Gymnasium / 讲透StableBaselines3 / 讲透RLBaselines3Zoo（SB3 全家桶，本仓直系后代）
- 讲透DRL-robot-navigation-IR-SIM（TD3/DDPG/PPO 工程实现对照）
