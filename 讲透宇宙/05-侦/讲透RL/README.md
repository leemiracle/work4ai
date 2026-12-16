# 讲透RL — 强化学习全集群知识组（565 仓）

> 来源：aiplus 第五线 `rl`（用户令 2026-11-13：按十层重点 147 仓清单整理 data2 已有 RL 项目 → wave2 扩量 star>100 全池）。台账：`/usr-data/data2/aiplus/rl/PROGRESS.md`；本文件=组级状态表，盘上实测生成（2026-12-07）。

> 本地仓：`/usr-data/data2/aiplus/rl/repos/<org>/<name>/`（519 真克隆 + 46 软链到既有）；知识产物：本目录 `<org>_<name>/{deepwiki|repo-docs}/`。star 为 2026-11-13 GitHub API 快照。

## 状态速览（2026-12-07 盘上实测）

| 项 | 数量 |
|---|---|
| 仓总数 | 565（克隆 519 + 既有 46） |
| DeepWiki 全量收录 | **288 仓 / 7648 页**（51.0%）：TRUE_100 236 + 对账终判 31 + 既有 16 + 结构清单空/全文切分 5 |
| repo-docs 兜底（DeepWiki 未收录） | **277 仓 / 3031 文件**（仓内 README/docs md/rst，≤300 文件/仓） |
| 无任何知识产物 | 0 |
| understand 图谱（已有） | 8 仓；半途（有 intermediate 无终图） 3 仓 |

### 分层 × 产物（A>10k★ / B>1k★ / C 100–1k★）

| 层 | 仓数 | DeepWiki | repo-docs |
|---|---|---|---|
| A >10k★ | 26 | 26 | 0 |
| B >1k★ | 135 | 132 | 3 |
| C 100–1k★ | 404 | 130 | 274 |
| 合计 | 565 | 288 | 277 |

### 十层清单 × 产物（147 重点仓 + wave2 扩量）

| 层 | 仓数 | DeepWiki | repo-docs |
|---|---|---|---|
| L1框架 | 31 | 30 | 1 |
| L2环境 | 27 | 26 | 1 |
| L3MARL | 14 | 12 | 2 |
| L4离线 | 7 | 6 | 1 |
| L5LLMRL | 24 | 24 | 0 |
| L6机器人 | 10 | 10 | 0 |
| L7博弈 | 9 | 8 | 1 |
| L8领域 | 10 | 8 | 2 |
| L9教程 | 8 | 8 | 0 |
| L10榜单 | 7 | 5 | 2 |
| wave2 扩量（star>100 语义精筛） | 418 | 151 | 267 |

## 目录约定与状态口径

- 每个 `<org>_<name>/` 二选一：`deepwiki/`（`INDEX.md` + `<N>-<slug>.md` 章页 + `wiki_full.md` 全文 + `_coverage-check.md` 对账）或 `repo-docs/`（保留仓内相对路径 + `_filelist.txt`，非空=有效）。
- **DeepWiki 状态四类**：`TRUE_100`=结构清单全命中；`对账`=dw_fetch_mcp 报 exit 1（三级页落 x- 前缀的「结构外页」假阴性），经 `dw_reconcile_dir.py` 全层级对账 missing=0；`既有`=抓取前已有非空 INDEX.md 的早轮产物（本次独立对账亦全过）；`全文`=`read_wiki_structure` 返回空清单、但 `read_wiki_contents` 全文已落盘并按 `# Page:` 切页（5 仓，非缺页）。
- **repo-docs**：DeepWiki MCP 明确回 `Repository not found` 的仓（收录决定权在 DeepWiki 后台，重探 2–4 周一轮才有意义），收割仓内自带文档兜底。
- 未收录仓不建空目录（NOT_INDEXED 空壳已清）；未收录清单见 `rl/deepwiki-batch/放弃清单.txt`。

## A 层（>10k★）26 仓速览

| slug | ★ | 层 | DeepWiki | 图谱 |
|---|---|---|---|---|
| [labmlai/annotated_deep_learning_paper_implementations](labmlai_annotated_deep_learning_paper_implementations/deepwiki/INDEX.md) | 67752 | L9教程 | 27 页 | — |
| [ray-project/ray](ray-project_ray/deepwiki/INDEX.md) | 44277 | L1框架 | 38 页（既有） | 半途 |
| [openai/gym](openai_gym/deepwiki/INDEX.md) | 37233 | L1框架 | 23 页 | — |
| [huggingface/lerobot](huggingface_lerobot/deepwiki/INDEX.md) | 28851 | L6机器人 | 76 页 | 半途 |
| [huggingface/open-r1](huggingface_open-r1/deepwiki/INDEX.md) | 26476 | L5LLMRL | 21 页 | — |
| [verl-project/verl](verl-project_verl/deepwiki/INDEX.md) | 24214 | L5LLMRL | 104 页（对账） | 半途 |
| [dennybritz/reinforcement-learning](dennybritz_reinforcement-learning/deepwiki/INDEX.md) | 22179 | L9教程 | 17 页（对账） | — |
| [huggingface/trl](huggingface_trl/deepwiki/INDEX.md) | 19729 | L5LLMRL | 57 页 | — |
| [microsoft/agent-lightning](microsoft_agent-lightning/deepwiki/INDEX.md) | 18949 | L5LLMRL | 32 页 | — |
| [microsoft/AirSim](microsoft_AirSim/deepwiki/INDEX.md) | 18610 | L2环境 | 19 页 | — |
| [MathFoundationRL/Book-Mathematical-Foundation-of-Reinforcement-Learning](MathFoundationRL_Book-Mathematical-Foundation-of-Reinforcement-Learning/deepwiki/INDEX.md) | 18502 | wave2 扩量 | 23 页（既有） | — |
| [google-deepmind/mujoco](google-deepmind_mujoco/deepwiki/INDEX.md) | 17780 | L2环境 | 59 页（既有） | — |
| [AI4Finance-Foundation/FinRL](AI4Finance-Foundation_FinRL/deepwiki/INDEX.md) | 17058 | L8领域 | 29 页 | — |
| [openai/baselines](openai_baselines/deepwiki/INDEX.md) | 16777 | L1框架 | 21 页 | 561n |
| [datawhalechina/easy-rl](datawhalechina_easy-rl/deepwiki/INDEX.md) | 14885 | L9教程 | 21 页 | — |
| [bulletphysics/bullet3](bulletphysics_bullet3/deepwiki/INDEX.md) | 14856 | L2环境 | 34 页 | — |
| [ShangtongZhang/reinforcement-learning-an-introduction](ShangtongZhang_reinforcement-learning-an-introduction/deepwiki/INDEX.md) | 14806 | wave2 扩量 | 22 页（既有） | — |
| [carla-simulator/carla](carla-simulator_carla/deepwiki/INDEX.md) | 14599 | L2环境 | 33 页 | — |
| [DLR-RM/stable-baselines3](DLR-RM_stable-baselines3/deepwiki/INDEX.md) | 14008 | L1框架 | 40 页 | 634n |
| [Farama-Foundation/Gymnasium](Farama-Foundation_Gymnasium/deepwiki/INDEX.md) | 12807 | L1框架 | 37 页（既有） | 1153n |
| [openai/spinningup](openai_spinningup/deepwiki/INDEX.md) | 12040 | L1框架 | 12 页 | 278n |
| [thu-ml/tianshou](thu-ml_tianshou/deepwiki/INDEX.md) | 11051 | L1框架 | 48 页 | — |
| [google/dopamine](google_dopamine/deepwiki/INDEX.md) | 10932 | L1框架 | 24 页 | — |
| [OpenPipe/ART](OpenPipe_ART/deepwiki/INDEX.md) | 10856 | L5LLMRL | 50 页 | — |
| [vwxyzjn/cleanrl](vwxyzjn_cleanrl/deepwiki/INDEX.md) | 10679 | L1框架 | 33 页 | 487n |
| [OpenRLHF/OpenRLHF](OpenRLHF_OpenRLHF/deepwiki/INDEX.md) | 10151 | L5LLMRL | 42 页 | 395n |

## 全量状态表（按 star 降序）

| # | slug | ★ | 层 | 产物 | 图谱 | 来源 |
|---|---|---|---|---|---|---|
| 1 | [labmlai/annotated_deep_learning_paper_implementations](labmlai_annotated_deep_learning_paper_implementations/deepwiki/INDEX.md) | 67752 | L9教程 | DW 27 页 |  | 克隆 |
| 2 | [ray-project/ray](ray-project_ray/deepwiki/INDEX.md) | 44277 | L1框架 | DW 38 页（既有） | 半途 | 既有 |
| 3 | [openai/gym](openai_gym/deepwiki/INDEX.md) | 37233 | L1框架 | DW 23 页 |  | 克隆 |
| 4 | [huggingface/lerobot](huggingface_lerobot/deepwiki/INDEX.md) | 28851 | L6机器人 | DW 76 页 | 半途 | 既有 |
| 5 | [huggingface/open-r1](huggingface_open-r1/deepwiki/INDEX.md) | 26476 | L5LLMRL | DW 21 页 |  | 既有 |
| 6 | [verl-project/verl](verl-project_verl/deepwiki/INDEX.md) | 24214 | L5LLMRL | DW 104 页（对账） | 半途 | 既有 |
| 7 | [dennybritz/reinforcement-learning](dennybritz_reinforcement-learning/deepwiki/INDEX.md) | 22179 | L9教程 | DW 17 页（对账） |  | 克隆 |
| 8 | [huggingface/trl](huggingface_trl/deepwiki/INDEX.md) | 19729 | L5LLMRL | DW 57 页 |  | 既有 |
| 9 | [microsoft/agent-lightning](microsoft_agent-lightning/deepwiki/INDEX.md) | 18949 | L5LLMRL | DW 32 页 |  | 既有 |
| 10 | [microsoft/AirSim](microsoft_AirSim/deepwiki/INDEX.md) | 18610 | L2环境 | DW 19 页 |  | 既有 |
| 11 | [MathFoundationRL/Book-Mathematical-Foundation-of-Reinforcement-Learning](MathFoundationRL_Book-Mathematical-Foundation-of-Reinforcement-Learning/deepwiki/INDEX.md) | 18502 | wave2 扩量 | DW 23 页（既有） |  | 克隆 |
| 12 | [google-deepmind/mujoco](google-deepmind_mujoco/deepwiki/INDEX.md) | 17780 | L2环境 | DW 59 页（既有） |  | 既有 |
| 13 | [AI4Finance-Foundation/FinRL](AI4Finance-Foundation_FinRL/deepwiki/INDEX.md) | 17058 | L8领域 | DW 29 页 |  | 既有 |
| 14 | [openai/baselines](openai_baselines/deepwiki/INDEX.md) | 16777 | L1框架 | DW 21 页 | 561n | 既有 |
| 15 | [datawhalechina/easy-rl](datawhalechina_easy-rl/deepwiki/INDEX.md) | 14885 | L9教程 | DW 21 页 |  | 克隆 |
| 16 | [bulletphysics/bullet3](bulletphysics_bullet3/deepwiki/INDEX.md) | 14856 | L2环境 | DW 34 页 |  | 既有 |
| 17 | [ShangtongZhang/reinforcement-learning-an-introduction](ShangtongZhang_reinforcement-learning-an-introduction/deepwiki/INDEX.md) | 14806 | wave2 扩量 | DW 22 页（既有） |  | 克隆 |
| 18 | [carla-simulator/carla](carla-simulator_carla/deepwiki/INDEX.md) | 14599 | L2环境 | DW 33 页 |  | 克隆 |
| 19 | [DLR-RM/stable-baselines3](DLR-RM_stable-baselines3/deepwiki/INDEX.md) | 14008 | L1框架 | DW 40 页 | 634n | 既有 |
| 20 | [Farama-Foundation/Gymnasium](Farama-Foundation_Gymnasium/deepwiki/INDEX.md) | 12807 | L1框架 | DW 37 页（既有） | 1153n | 既有 |
| 21 | [openai/spinningup](openai_spinningup/deepwiki/INDEX.md) | 12040 | L1框架 | DW 12 页 | 278n | 既有 |
| 22 | [thu-ml/tianshou](thu-ml_tianshou/deepwiki/INDEX.md) | 11051 | L1框架 | DW 48 页 |  | 既有 |
| 23 | [google/dopamine](google_dopamine/deepwiki/INDEX.md) | 10932 | L1框架 | DW 24 页 |  | 克隆 |
| 24 | [OpenPipe/ART](OpenPipe_ART/deepwiki/INDEX.md) | 10856 | L5LLMRL | DW 50 页 |  | 既有 |
| 25 | [vwxyzjn/cleanrl](vwxyzjn_cleanrl/deepwiki/INDEX.md) | 10679 | L1框架 | DW 33 页 | 487n | 既有 |
| 26 | [OpenRLHF/OpenRLHF](OpenRLHF_OpenRLHF/deepwiki/INDEX.md) | 10151 | L5LLMRL | DW 42 页 | 395n | 克隆 |
| 27 | [MorvanZhou/Reinforcement-learning-with-tensorflow](MorvanZhou_Reinforcement-learning-with-tensorflow/deepwiki/INDEX.md) | 9532 | wave2 扩量 | DW 26 页（既有） |  | 克隆 |
| 28 | [THUDM/slime](THUDM_slime/deepwiki/INDEX.md) | 8818 | L5LLMRL | DW 86 页 |  | 既有 |
| 29 | [isaac-sim/IsaacLab](isaac-sim_IsaacLab/deepwiki/INDEX.md) | 8638 | L2环境 | DW 64 页 |  | 克隆 |
| 30 | [NVIDIA/Isaac-GR00T](NVIDIA_Isaac-GR00T/deepwiki/INDEX.md) | 8364 | L6机器人 | DW 58 页 | 1018n | 既有 |
| 31 | [lucidrains/PaLM-rlhf-pytorch](lucidrains_PaLM-rlhf-pytorch/deepwiki/INDEX.md) | 7863 | wave2 扩量 | DW 16 页（既有） |  | 克隆 |
| 32 | [google-deepmind/lab](google-deepmind_lab/deepwiki/INDEX.md) | 7395 | L2环境 | DW 40 页 |  | 既有 |
| 33 | [yandexdataschool/Practical_RL](yandexdataschool_Practical_RL/deepwiki/INDEX.md) | 6610 | wave2 扩量 | DW 28 页 |  | 克隆 |
| 34 | [PufferAI/PufferLib](PufferAI_PufferLib/deepwiki/INDEX.md) | 6591 | L1框架 | DW 35 页（既有） |  | 克隆 |
| 35 | [rllm-org/rllm](rllm-org_rllm/deepwiki/INDEX.md) | 5917 | L5LLMRL | DW 41 页 |  | 克隆 |
| 36 | [areal-project/AReaL](areal-project_AReaL/deepwiki/INDEX.md) | 5909 | L5LLMRL | DW 44 页 |  | 既有 |
| 37 | [Gen-Verse/OpenClaw-RL](Gen-Verse_OpenClaw-RL/deepwiki/INDEX.md) | 5745 | wave2 扩量 | DW 48 页（既有） |  | 克隆 |
| 38 | [RLinf/RLinf](RLinf_RLinf/deepwiki/INDEX.md) | 5643 | L5LLMRL | DW 57 页 |  | 既有 |
| 39 | [google-deepmind/open_spiel](google-deepmind_open_spiel/deepwiki/INDEX.md) | 5590 | L7博弈 | DW 53 页 |  | 既有 |
| 40 | [keras-rl/keras-rl](keras-rl_keras-rl/deepwiki/INDEX.md) | 5547 | L1框架 | DW 19 页 |  | 克隆 |
| 41 | [hiyouga/EasyR1](hiyouga_EasyR1/deepwiki/INDEX.md) | 5214 | L5LLMRL | DW 38 页 |  | 克隆 |
| 42 | [udacity/deep-reinforcement-learning](udacity_deep-reinforcement-learning/deepwiki/INDEX.md) | 5184 | wave2 扩量 | DW 15 页（既有） |  | 克隆 |
| 43 | [huggingface/deep-rl-class](huggingface_deep-rl-class/deepwiki/INDEX.md) | 5094 | L9教程 | DW 24 页 |  | 既有 |
| 44 | [changyeyu/LLM-RL-Visualized](changyeyu_LLM-RL-Visualized/deepwiki/INDEX.md) | 5012 | wave2 扩量 | DW 18 页 |  | 克隆 |
| 45 | [cyberbotics/webots](cyberbotics_webots/deepwiki/INDEX.md) | 4769 | L2环境 | DW 29 页 |  | 克隆 |
| 46 | [andri27-ts/Reinforcement-Learning](andri27-ts_Reinforcement-Learning/deepwiki/INDEX.md) | 4750 | wave2 扩量 | DW 21 页（对账） |  | 克隆 |
| 47 | [google-deepmind/dm_control](google-deepmind_dm_control/deepwiki/INDEX.md) | 4726 | L2环境 | DW 25 页 |  | 既有 |
| 48 | [kwai/DouZero](kwai_DouZero/deepwiki/INDEX.md) | 4702 | L7博弈 | DW 13 页 |  | 克隆 |
| 49 | [sweetice/Deep-reinforcement-learning-with-pytorch](sweetice_Deep-reinforcement-learning-with-pytorch/deepwiki/INDEX.md) | 4653 | wave2 扩量 | DW 9 页 |  | 克隆 |
| 50 | [RUCAIBox/RecBole](RUCAIBox_RecBole/deepwiki/INDEX.md) | 4618 | L8领域 | DW 28 页 |  | 克隆 |
| 51 | [opendilab/awesome-RLHF](opendilab_awesome-RLHF/deepwiki/INDEX.md) | 4437 | L10榜单 | DW 14 页 |  | 既有 |
| 52 | [AI4Finance-Foundation/ElegantRL](AI4Finance-Foundation_ElegantRL/deepwiki/INDEX.md) | 4375 | L1框架 | DW 24 页 |  | 克隆 |
| 53 | [google-deepmind/mujoco_menagerie](google-deepmind_mujoco_menagerie/deepwiki/INDEX.md) | 4359 | L2环境 | DW 42 页 |  | 既有 |
| 54 | [hill-a/stable-baselines](hill-a_stable-baselines/deepwiki/INDEX.md) | 4327 | L1框架 | DW 28 页 |  | 克隆 |
| 55 | [eclipse-sumo/sumo](eclipse-sumo_sumo/deepwiki/INDEX.md) | 4277 | L2环境 | DW 14 页 |  | 克隆 |
| 56 | [google-deepmind/acme](google-deepmind_acme/deepwiki/INDEX.md) | 4085 | L1框架 | DW 30 页 |  | 既有 |
| 57 | [ikostrikov/pytorch-a2c-ppo-acktr-gail](ikostrikov_pytorch-a2c-ppo-acktr-gail/deepwiki/INDEX.md) | 3910 | wave2 扩量 | DW 25 页 |  | 克隆 |
| 58 | [simoninithomas/Deep_reinforcement_learning_Course](simoninithomas_Deep_reinforcement_learning_Course/deepwiki/INDEX.md) | 3901 | wave2 扩量 | DW 16 页（全文） |  | 克隆 |
| 59 | [rlcode/reinforcement-learning](rlcode_reinforcement-learning/deepwiki/INDEX.md) | 3678 | wave2 扩量 | DW 23 页（全文） |  | 克隆 |
| 60 | [unitreerobotics/unitree_rl_gym](unitreerobotics_unitree_rl_gym/deepwiki/INDEX.md) | 3674 | L6机器人 | DW 20 页 |  | 克隆 |
| 61 | [opendilab/DI-engine](opendilab_DI-engine/deepwiki/INDEX.md) | 3649 | L1框架 | DW 28 页 |  | 克隆 |
| 62 | [pytorch/rl](pytorch_rl/deepwiki/INDEX.md) | 3637 | L1框架 | DW 63 页 | 2267n | 既有 |
| 63 | [datamllab/rlcard](datamllab_rlcard/deepwiki/INDEX.md) | 3593 | L7博弈 | DW 27 页 |  | 克隆 |
| 64 | [openai/retro](openai_retro/deepwiki/INDEX.md) | 3581 | L7博弈 | DW 19 页 |  | 克隆 |
| 65 | [Farama-Foundation/PettingZoo](Farama-Foundation_PettingZoo/deepwiki/INDEX.md) | 3553 | L2环境 | DW 30 页（既有） |  | 克隆 |
| 66 | [mani-skill/ManiSkill](mani-skill_ManiSkill/deepwiki/INDEX.md) | 3510 | L2环境 | DW 41 页 |  | 克隆 |
| 67 | [PaddlePaddle/PARL](PaddlePaddle_PARL/deepwiki/INDEX.md) | 3455 | L1框架 | DW 29 页 |  | 克隆 |
| 68 | [mujocolab/mjlab](mujocolab_mjlab/deepwiki/INDEX.md) | 3396 | wave2 扩量 | DW 43 页（全文） |  | 克隆 |
| 69 | [Farama-Foundation/HighwayEnv](Farama-Foundation_HighwayEnv/deepwiki/INDEX.md) | 3342 | L2环境 | DW 35 页 |  | 克隆 |
| 70 | [radixark/miles](radixark_miles/deepwiki/INDEX.md) | 3305 | L5LLMRL | DW 68 页 |  | 既有 |
| 71 | [tensorforce/tensorforce](tensorforce_tensorforce/deepwiki/INDEX.md) | 3303 | L1框架 | DW 16 页 |  | 克隆 |
| 72 | [LeelaChessZero/lc0](LeelaChessZero_lc0/deepwiki/INDEX.md) | 3280 | L7博弈 | DW 36 页 |  | 克隆 |
| 73 | [google/brax](google_brax/deepwiki/INDEX.md) | 3261 | L2环境 | DW 27 页 |  | 克隆 |
| 74 | [facebookresearch/habitat-lab](facebookresearch_habitat-lab/deepwiki/INDEX.md) | 3190 | L2环境 | DW 45 页 |  | 克隆 |
| 75 | [leggedrobotics/legged_gym](leggedrobotics_legged_gym/deepwiki/INDEX.md) | 3180 | L6机器人 | DW 17 页 |  | 克隆 |
| 76 | [rll/rllab](rll_rllab/deepwiki/INDEX.md) | 3079 | L1框架 | DW 31 页（既有） |  | 克隆 |
| 77 | [tensorflow/agents](tensorflow_agents/deepwiki/INDEX.md) | 3035 | L1框架 | DW 32 页 |  | 克隆 |
| 78 | [tirthajyoti/Papers-Literature-ML-DL-RL-AI](tirthajyoti_Papers-Literature-ML-DL-RL-AI/deepwiki/INDEX.md) | 2967 | wave2 扩量 | DW 15 页（全文） |  | 克隆 |
| 79 | [rail-berkeley/rlkit](rail-berkeley_rlkit/deepwiki/INDEX.md) | 2952 | L1框架 | DW 28 页 |  | 既有 |
| 80 | [isaac-sim/IsaacGymEnvs](isaac-sim_IsaacGymEnvs/deepwiki/INDEX.md) | 2949 | L2环境 | DW 24 页 |  | 克隆 |
| 81 | [DLR-RM/rl-baselines3-zoo](DLR-RM_rl-baselines3-zoo/deepwiki/INDEX.md) | 2914 | L1框架 | DW 26 页 |  | 既有 |
| 82 | [kzl/decision-transformer](kzl_decision-transformer/deepwiki/INDEX.md) | 2845 | L4离线 | DW 12 页 |  | 克隆 |
| 83 | [ARISE-Initiative/robosuite](ARISE-Initiative_robosuite/deepwiki/INDEX.md) | 2710 | L6机器人 | DW 35 页 |  | 克隆 |
| 84 | [google-deepmind/mctx](google-deepmind_mctx/deepwiki/INDEX.md) | 2685 | L2环境 | DW 27 页 |  | 既有 |
| 85 | [opendilab/PPOxFamily](opendilab_PPOxFamily/deepwiki/INDEX.md) | 2627 | wave2 扩量 | DW 31 页（全文） |  | 克隆 |
| 86 | [Farama-Foundation/Minigrid](Farama-Foundation_Minigrid/deepwiki/INDEX.md) | 2540 | L2环境 | DW 19 页 |  | 克隆 |
| 87 | [natolambert/rlhf-book](natolambert_rlhf-book/deepwiki/INDEX.md) | 2521 | wave2 扩量 | DW 15 页 |  | 克隆 |
| 88 | [TsinghuaC3I/Awesome-RL-for-LRMs](TsinghuaC3I_Awesome-RL-for-LRMs/deepwiki/INDEX.md) | 2502 | L10榜单 | DW 18 页（对账） |  | 既有 |
| 89 | [LyWangPX/Reinforcement-Learning-2nd-Edition-by-Sutton-Exercise-Solutions](LyWangPX_Reinforcement-Learning-2nd-Edition-by-Sutton-Exercise-Solutions/deepwiki/INDEX.md) | 2444 | wave2 扩量 | DW 16 页 |  | 克隆 |
| 90 | [nikhilbarhate99/PPO-PyTorch](nikhilbarhate99_PPO-PyTorch/deepwiki/INDEX.md) | 2390 | wave2 扩量 | DW 13 页 |  | 克隆 |
| 91 | [AminHP/gym-anytrading](AminHP_gym-anytrading/deepwiki/INDEX.md) | 2389 | wave2 扩量 | DW 15 页 |  | 克隆 |
| 92 | [astooke/rlpyt](astooke_rlpyt/deepwiki/INDEX.md) | 2279 | L1框架 | DW 26 页 |  | 既有 |
| 93 | [oxwhirl/pymarl](oxwhirl_pymarl/deepwiki/INDEX.md) | 2227 | L3MARL | DW 16 页 |  | 克隆 |
| 94 | [learnsyslab/gym-pybullet-drones](learnsyslab_gym-pybullet-drones/deepwiki/INDEX.md) | 2207 | wave2 扩量 | DW 24 页 |  | 克隆 |
| 95 | [marlbenchmark/on-policy](marlbenchmark_on-policy/deepwiki/INDEX.md) | 2134 | L3MARL | DW 22 页 |  | 克隆 |
| 96 | [rlworkgroup/garage](rlworkgroup_garage/deepwiki/INDEX.md) | 2130 | L1框架 | DW 20 页 |  | 克隆 |
| 97 | [NVIDIA-NeMo/RL](NVIDIA-NeMo_RL/deepwiki/INDEX.md) | 2124 | L5LLMRL | DW 62 页（对账） |  | 克隆 |
| 98 | [sfujim/TD3](sfujim_TD3/deepwiki/INDEX.md) | 2116 | L4离线 | DW 11 页 |  | 克隆 |
| 99 | [Open-Reasoner-Zero/Open-Reasoner-Zero](Open-Reasoner-Zero_Open-Reasoner-Zero/deepwiki/INDEX.md) | 2102 | L5LLMRL | DW 21 页 |  | 克隆 |
| 100 | [FareedKhan-dev/all-rl-algorithms](FareedKhan-dev_all-rl-algorithms/repo-docs/_filelist.txt) | 1999 | wave2 扩量 | repo-docs 2 文件 |  | 克隆 |
| 101 | [Farama-Foundation/Gymnasium-Robotics](Farama-Foundation_Gymnasium-Robotics/deepwiki/INDEX.md) | 1964 | wave2 扩量 | DW 23 页 |  | 克隆 |
| 102 | [Yvictor/TradingGym](Yvictor_TradingGym/deepwiki/INDEX.md) | 1932 | wave2 扩量 | DW 20 页 |  | 克隆 |
| 103 | [PRIME-RL/PRIME](PRIME-RL_PRIME/deepwiki/INDEX.md) | 1872 | L5LLMRL | DW 20 页 |  | 克隆 |
| 104 | [stepjam/RLBench](stepjam_RLBench/deepwiki/INDEX.md) | 1838 | L6机器人 | DW 33 页 |  | 克隆 |
| 105 | [allenai/ai2thor](allenai_ai2thor/deepwiki/INDEX.md) | 1830 | L2环境 | DW 26 页 |  | 既有 |
| 106 | [HumanCompatibleAI/imitation](HumanCompatibleAI_imitation/deepwiki/INDEX.md) | 1813 | L4离线 | DW 27 页 |  | 克隆 |
| 107 | [starry-sky6688/MARL-Algorithms](starry-sky6688_MARL-Algorithms/deepwiki/INDEX.md) | 1764 | L3MARL | DW 22 页 |  | 克隆 |
| 108 | [Farama-Foundation/D4RL](Farama-Foundation_D4RL/deepwiki/INDEX.md) | 1712 | L4离线 | DW 18 页 |  | 克隆 |
| 109 | [takuseno/d3rlpy](takuseno_d3rlpy/deepwiki/INDEX.md) | 1686 | L4离线 | DW 23 页 |  | 既有 |
| 110 | [opendilab/LightZero](opendilab_LightZero/deepwiki/INDEX.md) | 1662 | wave2 扩量 | DW 31 页 |  | 克隆 |
| 111 | [openai/neural-mmo](openai_neural-mmo/deepwiki/INDEX.md) | 1658 | L7博弈 | DW 23 页 |  | 克隆 |
| 112 | [opendilab/awesome-diffusion-model-in-rl](opendilab_awesome-diffusion-model-in-rl/deepwiki/INDEX.md) | 1656 | wave2 扩量 | DW 8 页 |  | 克隆 |
| 113 | [edbeeching/godot_rl_agents](edbeeching_godot_rl_agents/deepwiki/INDEX.md) | 1636 | wave2 扩量 | DW 38 页 |  | 克隆 |
| 114 | [PKU-Alignment/safe-rlhf](PKU-Alignment_safe-rlhf/deepwiki/INDEX.md) | 1624 | wave2 扩量 | DW 19 页（对账） |  | 克隆 |
| 115 | [ARISE-Initiative/robomimic](ARISE-Initiative_robomimic/deepwiki/INDEX.md) | 1604 | L6机器人 | DW 31 页 |  | 克隆 |
| 116 | [carpedm20/deep-rl-tensorflow](carpedm20_deep-rl-tensorflow/deepwiki/INDEX.md) | 1581 | wave2 扩量 | DW 19 页 |  | 克隆 |
| 117 | [Paulescu/hands-on-rl](Paulescu_hands-on-rl/deepwiki/INDEX.md) | 1577 | wave2 扩量 | DW 20 页 |  | 克隆 |
| 118 | [open-thought/reasoning-gym](open-thought_reasoning-gym/deepwiki/INDEX.md) | 1550 | wave2 扩量 | DW 34 页 |  | 克隆 |
| 119 | [RLHFlow/RLHF-Reward-Modeling](RLHFlow_RLHF-Reward-Modeling/deepwiki/INDEX.md) | 1545 | wave2 扩量 | DW 16 页 |  | 克隆 |
| 120 | [sail-sg/envpool](sail-sg_envpool/deepwiki/INDEX.md) | 1535 | L1框架 | DW 18 页 |  | 克隆 |
| 121 | [tigerneil/awesome-deep-rl](tigerneil_awesome-deep-rl/deepwiki/INDEX.md) | 1523 | wave2 扩量 | DW 21 页 |  | 克隆 |
| 122 | [pathak22/noreward-rl](pathak22_noreward-rl/deepwiki/INDEX.md) | 1492 | wave2 扩量 | DW 24 页 |  | 克隆 |
| 123 | [Agent-RL/ReCall](Agent-RL_ReCall/deepwiki/INDEX.md) | 1446 | wave2 扩量 | DW 24 页 |  | 克隆 |
| 124 | [OpenLMLab/MOSS-RLHF](OpenLMLab_MOSS-RLHF/deepwiki/INDEX.md) | 1426 | wave2 扩量 | DW 18 页（对账） |  | 克隆 |
| 125 | [Denys88/rl_games](Denys88_rl_games/deepwiki/INDEX.md) | 1409 | wave2 扩量 | DW 23 页 |  | 克隆 |
| 126 | [opendilab/awesome-model-based-RL](opendilab_awesome-model-based-RL/deepwiki/INDEX.md) | 1407 | wave2 扩量 | DW 19 页 |  | 克隆 |
| 127 | [opendilab/DI-star](opendilab_DI-star/deepwiki/INDEX.md) | 1405 | wave2 扩量 | DW 15 页 |  | 克隆 |
| 128 | [oxwhirl/smac](oxwhirl_smac/deepwiki/INDEX.md) | 1378 | L3MARL | DW 22 页 |  | 克隆 |
| 129 | [quantumiracle/Popular-RL-Algorithms](quantumiracle_Popular-RL-Algorithms/deepwiki/INDEX.md) | 1370 | wave2 扩量 | DW 20 页 |  | 克隆 |
| 130 | [NousResearch/atropos](NousResearch_atropos/deepwiki/INDEX.md) | 1363 | L5LLMRL | DW 35 页 |  | 克隆 |
| 131 | [Replicable-MARL/MARLlib](Replicable-MARL_MARLlib/deepwiki/INDEX.md) | 1355 | L3MARL | DW 25 页 |  | 克隆 |
| 132 | [ikostrikov/pytorch-a3c](ikostrikov_pytorch-a3c/deepwiki/INDEX.md) | 1338 | wave2 扩量 | DW 14 页 |  | 克隆 |
| 133 | [keon/deep-q-learning](keon_deep-q-learning/deepwiki/INDEX.md) | 1334 | wave2 扩量 | DW 12 页（既有） |  | 克隆 |
| 134 | [NVIDIA-NeMo/Gym](NVIDIA-NeMo_Gym/deepwiki/INDEX.md) | 1330 | wave2 扩量 | DW 67 页 |  | 克隆 |
| 135 | [vietnh1009/Super-mario-bros-PPO-pytorch](vietnh1009_Super-mario-bros-PPO-pytorch/deepwiki/INDEX.md) | 1308 | wave2 扩量 | DW 16 页 |  | 克隆 |
| 136 | [sail-sg/understand-r1-zero](sail-sg_understand-r1-zero/deepwiki/INDEX.md) | 1288 | L5LLMRL | DW 16 页 |  | 克隆 |
| 137 | [Khrylx/PyTorch-RL](Khrylx_PyTorch-RL/deepwiki/INDEX.md) | 1287 | wave2 扩量 | DW 23 页 |  | 克隆 |
| 138 | [ericyangyu/PPO-for-Beginners](ericyangyu_PPO-for-Beginners/deepwiki/INDEX.md) | 1283 | wave2 扩量 | DW 17 页 |  | 克隆 |
| 139 | [metadriverse/metadrive](metadriverse_metadrive/deepwiki/INDEX.md) | 1279 | L2环境 | DW 49 页 |  | 克隆 |
| 140 | [vmayoral/basic_reinforcement_learning](vmayoral_basic_reinforcement_learning/deepwiki/INDEX.md) | 1234 | wave2 扩量 | DW 17 页 |  | 克隆 |
| 141 | [Farama-Foundation/MO-Gymnasium](Farama-Foundation_MO-Gymnasium/repo-docs/_filelist.txt) | 1233 | wave2 扩量 | repo-docs 20 文件 |  | 克隆 |
| 142 | [araffin/rl-baselines-zoo](araffin_rl-baselines-zoo/deepwiki/INDEX.md) | 1205 | wave2 扩量 | DW 18 页 |  | 克隆 |
| 143 | [chainer/chainerrl](chainer_chainerrl/deepwiki/INDEX.md) | 1203 | L1框架 | DW 21 页 |  | 既有 |
| 144 | [upb-lea/reinforcement_learning_course_materials](upb-lea_reinforcement_learning_course_materials/deepwiki/INDEX.md) | 1200 | wave2 扩量 | DW 21 页 |  | 克隆 |
| 145 | [openai/procgen](openai_procgen/deepwiki/INDEX.md) | 1198 | L2环境 | DW 19 页 |  | 既有 |
| 146 | [PKU-MARL/DexterousHands](PKU-MARL_DexterousHands/deepwiki/INDEX.md) | 1122 | wave2 扩量 | DW 20 页 |  | 克隆 |
| 147 | [vietnh1009/Super-mario-bros-A3C-pytorch](vietnh1009_Super-mario-bros-A3C-pytorch/deepwiki/INDEX.md) | 1120 | wave2 扩量 | DW 11 页 |  | 克隆 |
| 148 | [nicrusso7/rex-gym](nicrusso7_rex-gym/deepwiki/INDEX.md) | 1108 | wave2 扩量 | DW 26 页 |  | 克隆 |
| 149 | [Toni-SM/skrl](Toni-SM_skrl/deepwiki/INDEX.md) | 1104 | L1框架 | DW 22 页 |  | 既有 |
| 150 | [LucasAlegre/sumo-rl](LucasAlegre_sumo-rl/deepwiki/INDEX.md) | 1103 | L2环境 | DW 26 页 |  | 克隆 |
| 151 | [MatthewJA/Inverse-Reinforcement-Learning](MatthewJA_Inverse-Reinforcement-Learning/deepwiki/INDEX.md) | 1093 | wave2 扩量 | DW 16 页 |  | 克隆 |
| 152 | [hanjuku-kaso/awesome-offline-rl](hanjuku-kaso_awesome-offline-rl/deepwiki/INDEX.md) | 1083 | wave2 扩量 | DW 17 页 |  | 克隆 |
| 153 | [qfettes/DeepRL-Tutorials](qfettes_DeepRL-Tutorials/deepwiki/INDEX.md) | 1082 | L9教程 | DW 18 页 |  | 克隆 |
| 154 | [rl-tools/rl-tools](rl-tools_rl-tools/deepwiki/INDEX.md) | 1058 | wave2 扩量 | DW 44 页（对账） |  | 克隆 |
| 155 | [mimoralea/gdrl](mimoralea_gdrl/deepwiki/INDEX.md) | 1051 | L9教程 | DW 41 页（对账） |  | 克隆 |
| 156 | [Tencent-Hunyuan/UniRL](Tencent-Hunyuan_UniRL/deepwiki/INDEX.md) | 1045 | L5LLMRL | DW 35 页 |  | 克隆 |
| 157 | [Rafael1s/Deep-Reinforcement-Learning-Algorithms](Rafael1s_Deep-Reinforcement-Learning-Algorithms/repo-docs/_filelist.txt) | 1040 | wave2 扩量 | repo-docs 33 文件 |  | 克隆 |
| 158 | [Kismuz/btgym](Kismuz_btgym/deepwiki/INDEX.md) | 1037 | wave2 扩量 | DW 35 页（对账） |  | 克隆 |
| 159 | [silvery107/rl-mpc-locomotion](silvery107_rl-mpc-locomotion/deepwiki/INDEX.md) | 1036 | wave2 扩量 | DW 25 页 |  | 克隆 |
| 160 | [ZhiqingXiao/rl-book](ZhiqingXiao_rl-book/deepwiki/INDEX.md) | 1033 | L9教程 | DW 22 页 |  | 克隆 |
| 161 | [alex-petrenko/sample-factory](alex-petrenko_sample-factory/deepwiki/INDEX.md) | 1031 | L1框架 | DW 34 页 |  | 克隆 |
| 162 | [datamllab/awesome-game-ai](datamllab_awesome-game-ai/repo-docs/_filelist.txt) | 986 | wave2 扩量 | repo-docs 2 文件 |  | 克隆 |
| 163 | [MinerLLabs/MineRL](MinerLLabs_MineRL/repo-docs/_filelist.txt) | 982 | L2环境 | repo-docs 31 文件 |  | 克隆 |
| 164 | [google-research/batch-ppo](google-research_batch-ppo/repo-docs/_filelist.txt) | 979 | wave2 扩量 | repo-docs 2 文件 |  | 克隆 |
| 165 | [AgileRL/AgileRL](AgileRL_AgileRL/deepwiki/INDEX.md) | 968 | L1框架 | DW 43 页 |  | 既有 |
| 166 | [sadighian/crypto-rl](sadighian_crypto-rl/deepwiki/INDEX.md) | 966 | wave2 扩量 | DW 21 页 |  | 克隆 |
| 167 | [StanfordVL/GibsonEnv](StanfordVL_GibsonEnv/deepwiki/INDEX.md) | 948 | L2环境 | DW 20 页 |  | 克隆 |
| 168 | [MushroomRL/mushroom-rl](MushroomRL_mushroom-rl/repo-docs/_filelist.txt) | 947 | L1框架 | repo-docs 300 文件 |  | 既有 |
| 169 | [stanfordnmbl/osim-rl](stanfordnmbl_osim-rl/deepwiki/INDEX.md) | 947 | wave2 扩量 | DW 43 页 |  | 克隆 |
| 170 | [instadeepai/Mava](instadeepai_Mava/deepwiki/INDEX.md) | 941 | L3MARL | DW 30 页 |  | 克隆 |
| 171 | [pranz24/pytorch-soft-actor-critic](pranz24_pytorch-soft-actor-critic/deepwiki/INDEX.md) | 940 | wave2 扩量 | DW 26 页 |  | 克隆 |
| 172 | [learnsyslab/safe-control-gym](learnsyslab_safe-control-gym/deepwiki/INDEX.md) | 935 | wave2 扩量 | DW 27 页 |  | 克隆 |
| 173 | [microsoft/maro](microsoft_maro/deepwiki/INDEX.md) | 925 | L3MARL | DW 25 页 |  | 既有 |
| 174 | [opendilab/awesome-decision-transformer](opendilab_awesome-decision-transformer/repo-docs/_filelist.txt) | 921 | wave2 扩量 | repo-docs 2 文件 |  | 克隆 |
| 175 | [chrisliu298/awesome-on-policy-distillation](chrisliu298_awesome-on-policy-distillation/repo-docs/_filelist.txt) | 915 | L10榜单 | repo-docs 3 文件 |  | 克隆 |
| 176 | [ContextualAI/HALOs](ContextualAI_HALOs/deepwiki/INDEX.md) | 910 | L5LLMRL | DW 18 页 |  | 克隆 |
| 177 | [Kautenja/gym-super-mario-bros](Kautenja_gym-super-mario-bros/deepwiki/INDEX.md) | 909 | wave2 扩量 | DW 15 页 |  | 克隆 |
| 178 | [google-deepmind/meltingpot](google-deepmind_meltingpot/deepwiki/INDEX.md) | 906 | L3MARL | DW 37 页 |  | 既有 |
| 179 | [kengz/awesome-deep-rl](kengz_awesome-deep-rl/deepwiki/INDEX.md) | 901 | L10榜单 | DW 11 页 |  | 既有 |
| 180 | [instadeepai/jumanji](instadeepai_jumanji/deepwiki/INDEX.md) | 878 | L2环境 | DW 24 页（既有） |  | 克隆 |
| 181 | [bold-lab-ai/JaxMARL](bold-lab-ai_JaxMARL/repo-docs/_filelist.txt) | 876 | L3MARL | repo-docs 36 文件 |  | 克隆 |
| 182 | [google-research/rliable](google-research_rliable/deepwiki/INDEX.md) | 876 | L10榜单 | DW 15 页 |  | 克隆 |
| 183 | [dalmia/David-Silver-Reinforcement-learning](dalmia_David-Silver-Reinforcement-learning/repo-docs/_filelist.txt) | 871 | wave2 扩量 | repo-docs 7 文件 |  | 克隆 |
| 184 | [Purewhiter/mobilegym](Purewhiter_mobilegym/deepwiki/INDEX.md) | 863 | wave2 扩量 | DW 28 页 |  | 克隆 |
| 185 | [sudharsan13296/Hands-On-Reinforcement-Learning-With-Python](sudharsan13296_Hands-On-Reinforcement-Learning-With-Python/repo-docs/_filelist.txt) | 863 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 186 | [OpenRL-Lab/openrl](OpenRL-Lab_openrl/deepwiki/INDEX.md) | 851 | L1框架 | DW 30 页 |  | 既有 |
| 187 | [david-cortes/contextualbandits](david-cortes_contextualbandits/deepwiki/INDEX.md) | 842 | wave2 扩量 | DW 21 页 |  | 克隆 |
| 188 | [chauncygu/Safe-Reinforcement-Learning-Baselines](chauncygu_Safe-Reinforcement-Learning-Baselines/deepwiki/INDEX.md) | 816 | wave2 扩量 | DW 11 页 |  | 克隆 |
| 189 | [jingweiz/pytorch-rl](jingweiz_pytorch-rl/repo-docs/_filelist.txt) | 802 | wave2 扩量 | repo-docs 2 文件 |  | 克隆 |
| 190 | [omerbsezer/Reinforcement_learning_tutorial_with_demo](omerbsezer_Reinforcement_learning_tutorial_with_demo/repo-docs/_filelist.txt) | 801 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 191 | [qgallouedec/panda-gym](qgallouedec_panda-gym/deepwiki/INDEX.md) | 772 | L2环境 | DW 35 页（既有） |  | 克隆 |
| 192 | [sou350121/VLA-Handbook](sou350121_VLA-Handbook/deepwiki/INDEX.md) | 770 | L9教程 | DW 41 页 |  | 克隆 |
| 193 | [chris-chris/pysc2-examples](chris-chris_pysc2-examples/deepwiki/INDEX.md) | 756 | L7博弈 | DW 20 页 |  | 克隆 |
| 194 | [araffin/rl-tutorial-jnrr19](araffin_rl-tutorial-jnrr19/repo-docs/_filelist.txt) | 753 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 195 | [trackmania-rl/tmrl](trackmania-rl_tmrl/deepwiki/INDEX.md) | 750 | wave2 扩量 | DW 59 页 |  | 克隆 |
| 196 | [Lizhi-sjtu/MARL-code-pytorch](Lizhi-sjtu_MARL-code-pytorch/deepwiki/INDEX.md) | 746 | wave2 扩量 | DW 16 页 |  | 克隆 |
| 197 | [eleurent/rl-agents](eleurent_rl-agents/deepwiki/INDEX.md) | 731 | wave2 扩量 | DW 32 页 |  | 克隆 |
| 198 | [NVlabs/nano-rl](NVlabs_nano-rl/repo-docs/_filelist.txt) | 730 | wave2 扩量 | repo-docs 4 文件 |  | 克隆 |
| 199 | [fangvv/UAV-DDPG](fangvv_UAV-DDPG/deepwiki/INDEX.md) | 730 | wave2 扩量 | DW 13 页（对账） |  | 克隆 |
| 200 | [opendilab/awesome-exploration-rl](opendilab_awesome-exploration-rl/repo-docs/_filelist.txt) | 730 | wave2 扩量 | repo-docs 2 文件 |  | 克隆 |
| 201 | [rlresearch/dr-tulu](rlresearch_dr-tulu/deepwiki/INDEX.md) | 727 | L5LLMRL | DW 25 页（对账） |  | 克隆 |
| 202 | [Skylark0924/Rofunc](Skylark0924_Rofunc/deepwiki/INDEX.md) | 723 | L6机器人 | DW 20 页（对账） |  | 克隆 |
| 203 | [peteanderson80/Matterport3DSimulator](peteanderson80_Matterport3DSimulator/deepwiki/INDEX.md) | 719 | L2环境 | DW 22 页（既有） |  | 克隆 |
| 204 | [FilippoAiraldi/mpc-reinforcement-learning](FilippoAiraldi_mpc-reinforcement-learning/deepwiki/INDEX.md) | 717 | wave2 扩量 | DW 30 页 |  | 克隆 |
| 205 | [benedekrozemberczki/awesome-monte-carlo-tree-search-papers](benedekrozemberczki_awesome-monte-carlo-tree-search-papers/repo-docs/_filelist.txt) | 717 | L10榜单 | repo-docs 1 文件 |  | 克隆 |
| 206 | [qiwihui/reinforcement-learning-an-introduction-chinese](qiwihui_reinforcement-learning-an-introduction-chinese/repo-docs/_filelist.txt) | 701 | wave2 扩量 | repo-docs 26 文件 |  | 克隆 |
| 207 | [tkn-tub/ns3-gym](tkn-tub_ns3-gym/deepwiki/INDEX.md) | 698 | L8领域 | DW 14 页 |  | 克隆 |
| 208 | [TianhongDai/reinforcement-learning-algorithms](TianhongDai_reinforcement-learning-algorithms/repo-docs/_filelist.txt) | 697 | wave2 扩量 | repo-docs 7 文件 |  | 克隆 |
| 209 | [aleju/mario-ai](aleju_mario-ai/repo-docs/_filelist.txt) | 695 | L7博弈 | repo-docs 4 文件 |  | 克隆 |
| 210 | [PaulDanielML/MuJoCo_RL_UR5](PaulDanielML_MuJoCo_RL_UR5/deepwiki/INDEX.md) | 691 | wave2 扩量 | DW 16 页 |  | 克隆 |
| 211 | [Albert-Z-Guo/Deep-Reinforcement-Stock-Trading](Albert-Z-Guo_Deep-Reinforcement-Stock-Trading/deepwiki/INDEX.md) | 688 | L8领域 | DW 14 页（对账） |  | 克隆 |
| 212 | [facebookresearch/BenchMARL](facebookresearch_BenchMARL/deepwiki/INDEX.md) | 686 | L3MARL | DW 29 页 |  | 克隆 |
| 213 | [sail-sg/oat](sail-sg_oat/deepwiki/INDEX.md) | 676 | L5LLMRL | DW 30 页 |  | 克隆 |
| 214 | [Gen-Verse/Open-AgentRL](Gen-Verse_Open-AgentRL/deepwiki/INDEX.md) | 662 | L5LLMRL | DW 46 页 |  | 克隆 |
| 215 | [araffin/robotics-rl-srl](araffin_robotics-rl-srl/repo-docs/_filelist.txt) | 655 | wave2 扩量 | repo-docs 16 文件 |  | 克隆 |
| 216 | [JuliaReinforcementLearning/ReinforcementLearning.jl](JuliaReinforcementLearning_ReinforcementLearning.jl/deepwiki/INDEX.md) | 654 | wave2 扩量 | DW 29 页 |  | 克隆 |
| 217 | [opendilab/DI-drive](opendilab_DI-drive/repo-docs/_filelist.txt) | 639 | L8领域 | repo-docs 37 文件 |  | 克隆 |
| 218 | [koulanurag/ma-gym](koulanurag_ma-gym/repo-docs/_filelist.txt) | 637 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 219 | [ghliu/pytorch-ddpg](ghliu_pytorch-ddpg/deepwiki/INDEX.md) | 636 | wave2 扩量 | DW 14 页 |  | 克隆 |
| 220 | [vikashplus/robohive](vikashplus_robohive/deepwiki/INDEX.md) | 633 | L6机器人 | DW 31 页（对账） |  | 克隆 |
| 221 | [proroklab/VectorizedMultiAgentSimulator](proroklab_VectorizedMultiAgentSimulator/repo-docs/_filelist.txt) | 629 | L3MARL | repo-docs 15 文件 |  | 克隆 |
| 222 | [ChenRocks/fast_abs_rl](ChenRocks_fast_abs_rl/repo-docs/_filelist.txt) | 624 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 223 | [mpatacchiola/dissecting-reinforcement-learning](mpatacchiola_dissecting-reinforcement-learning/repo-docs/_filelist.txt) | 624 | wave2 扩量 | repo-docs 3 文件 |  | 克隆 |
| 224 | [jimmyyhwu/tidybot2](jimmyyhwu_tidybot2/deepwiki/INDEX.md) | 623 | L6机器人 | DW 21 页 |  | 克隆 |
| 225 | [cjy1992/gym-carla](cjy1992_gym-carla/deepwiki/INDEX.md) | 616 | wave2 扩量 | DW 13 页 |  | 克隆 |
| 226 | [pemami4911/neural-combinatorial-rl-pytorch](pemami4911_neural-combinatorial-rl-pytorch/repo-docs/_filelist.txt) | 612 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 227 | [yingchengyang/Reinforcement-Learning-Papers](yingchengyang_Reinforcement-Learning-Papers/deepwiki/INDEX.md) | 603 | wave2 扩量 | DW 16 页（对账） |  | 克隆 |
| 228 | [PKU-Alignment/safety-gymnasium](PKU-Alignment_safety-gymnasium/deepwiki/INDEX.md) | 602 | wave2 扩量 | DW 31 页 |  | 克隆 |
| 229 | [denisyarats/pytorch_sac](denisyarats_pytorch_sac/deepwiki/INDEX.md) | 602 | wave2 扩量 | DW 19 页 |  | 克隆 |
| 230 | [LHRLAB/Graph-R1](LHRLAB_Graph-R1/deepwiki/INDEX.md) | 601 | L5LLMRL | DW 20 页 |  | 克隆 |
| 231 | [miyosuda/async_deep_reinforce](miyosuda_async_deep_reinforce/repo-docs/_filelist.txt) | 588 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 232 | [wendell0218/Awesome-RL-for-Video-Generation](wendell0218_Awesome-RL-for-Video-Generation/repo-docs/_filelist.txt) | 588 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 233 | [dynamicslab/hydrogym](dynamicslab_hydrogym/deepwiki/INDEX.md) | 573 | L8领域 | DW 32 页 |  | 克隆 |
| 234 | [idreesshaikh/Autonomous-Driving-in-Carla-using-Deep-Reinforcement-Learning](idreesshaikh_Autonomous-Driving-in-Carla-using-Deep-Reinforcement-Learning/deepwiki/INDEX.md) | 567 | wave2 扩量 | DW 20 页 |  | 克隆 |
| 235 | [dgriff777/rl_a3c_pytorch](dgriff777_rl_a3c_pytorch/repo-docs/_filelist.txt) | 565 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 236 | [wassname/rl-portfolio-management](wassname_rl-portfolio-management/deepwiki/INDEX.md) | 563 | wave2 扩量 | DW 15 页 |  | 克隆 |
| 237 | [sjtu-marl/malib](sjtu-marl_malib/deepwiki/INDEX.md) | 559 | L3MARL | DW 29 页 |  | 克隆 |
| 238 | [vietnh1009/Flappy-bird-deep-Q-learning-pytorch](vietnh1009_Flappy-bird-deep-Q-learning-pytorch/repo-docs/_filelist.txt) | 559 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 239 | [EricSteinberger/PokerRL](EricSteinberger_PokerRL/deepwiki/INDEX.md) | 548 | L7博弈 | DW 12 页 |  | 克隆 |
| 240 | [germain-hug/Deep-RL-Keras](germain-hug_Deep-RL-Keras/repo-docs/_filelist.txt) | 548 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 241 | [RLHFlow/Online-RLHF](RLHFlow_Online-RLHF/deepwiki/INDEX.md) | 544 | wave2 扩量 | DW 15 页 |  | 克隆 |
| 242 | [Omegastick/pytorch-cpp-rl](Omegastick_pytorch-cpp-rl/deepwiki/INDEX.md) | 533 | wave2 扩量 | DW 24 页 |  | 克隆 |
| 243 | [vietnh1009/Tetris-deep-Q-learning-pytorch](vietnh1009_Tetris-deep-Q-learning-pytorch/deepwiki/INDEX.md) | 533 | wave2 扩量 | DW 10 页 |  | 克隆 |
| 244 | [AminHP/gym-mtsim](AminHP_gym-mtsim/repo-docs/_filelist.txt) | 528 | wave2 扩量 | repo-docs 2 文件 |  | 克隆 |
| 245 | [alibaba/gym-starcraft](alibaba_gym-starcraft/repo-docs/_filelist.txt) | 527 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 246 | [opendilab/DI-sheep](opendilab_DI-sheep/repo-docs/_filelist.txt) | 525 | wave2 扩量 | repo-docs 3 文件 |  | 克隆 |
| 247 | [Gen-Verse/dLLM-RL](Gen-Verse_dLLM-RL/deepwiki/INDEX.md) | 523 | wave2 扩量 | DW 32 页 |  | 克隆 |
| 248 | [medipixel/rl_algorithms](medipixel_rl_algorithms/repo-docs/_filelist.txt) | 519 | wave2 扩量 | repo-docs 3 文件 |  | 克隆 |
| 249 | [ucaiado/QLearning_Trading](ucaiado_QLearning_Trading/repo-docs/_filelist.txt) | 516 | wave2 扩量 | repo-docs 2 文件 |  | 克隆 |
| 250 | [sichkar-valentyn/Reinforcement_Learning_in_Python](sichkar-valentyn_Reinforcement_Learning_in_Python/repo-docs/_filelist.txt) | 515 | wave2 扩量 | repo-docs 2 文件 |  | 克隆 |
| 251 | [AndreaVidali/Deep-QLearning-Agent-for-Traffic-Signal-Control](AndreaVidali_Deep-QLearning-Agent-for-Traffic-Signal-Control/repo-docs/_filelist.txt) | 510 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 252 | [opendilab/GoBigger](opendilab_GoBigger/repo-docs/_filelist.txt) | 505 | wave2 扩量 | repo-docs 36 文件 |  | 克隆 |
| 253 | [KaiyangZhou/pytorch-vsumm-reinforce](KaiyangZhou_pytorch-vsumm-reinforce/deepwiki/INDEX.md) | 504 | wave2 扩量 | DW 15 页 |  | 克隆 |
| 254 | [opendilab/awesome-end-to-end-autonomous-driving](opendilab_awesome-end-to-end-autonomous-driving/repo-docs/_filelist.txt) | 503 | wave2 扩量 | repo-docs 2 文件 |  | 克隆 |
| 255 | [salesforce/warp-drive](salesforce_warp-drive/deepwiki/INDEX.md) | 503 | L3MARL | DW 24 页 |  | 克隆 |
| 256 | [ClementPerroud/Gym-Trading-Env](ClementPerroud_Gym-Trading-Env/deepwiki/INDEX.md) | 500 | L8领域 | DW 53 页 |  | 克隆 |
| 257 | [Grid2op/grid2op](Grid2op_grid2op/deepwiki/INDEX.md) | 492 | L8领域 | DW 26 页 |  | 克隆 |
| 258 | [dongminlee94/deep_rl](dongminlee94_deep_rl/repo-docs/_filelist.txt) | 486 | wave2 扩量 | repo-docs 2 文件 |  | 克隆 |
| 259 | [yukezhu/tensorflow-reinforce](yukezhu_tensorflow-reinforce/deepwiki/INDEX.md) | 486 | wave2 扩量 | DW 14 页 |  | 克隆 |
| 260 | [AcutronicRobotics/gym-gazebo2](AcutronicRobotics_gym-gazebo2/repo-docs/_filelist.txt) | 483 | wave2 扩量 | repo-docs 6 文件 |  | 克隆 |
| 261 | [sudharsan13296/Deep-Reinforcement-Learning-With-Python](sudharsan13296_Deep-Reinforcement-Learning-With-Python/repo-docs/_filelist.txt) | 481 | wave2 扩量 | repo-docs 17 文件 |  | 克隆 |
| 262 | [conceptofmind/LaMDA-rlhf-pytorch](conceptofmind_LaMDA-rlhf-pytorch/repo-docs/_filelist.txt) | 466 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 263 | [ugurkanates/awesome-real-world-rl](ugurkanates_awesome-real-world-rl/deepwiki/INDEX.md) | 460 | L10榜单 | DW 22 页 |  | 克隆 |
| 264 | [Joyce94/LLM-RLHF-Tuning](Joyce94_LLM-RLHF-Tuning/repo-docs/_filelist.txt) | 457 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 265 | [hubbs5/or-gym](hubbs5_or-gym/repo-docs/_filelist.txt) | 457 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 266 | [Ronchy2000/Multi-agent-RL](Ronchy2000_Multi-agent-RL/deepwiki/INDEX.md) | 456 | wave2 扩量 | DW 29 页 |  | 克隆 |
| 267 | [icoxfog417/baby-steps-of-rl-ja](icoxfog417_baby-steps-of-rl-ja/repo-docs/_filelist.txt) | 455 | wave2 扩量 | repo-docs 3 文件 |  | 克隆 |
| 268 | [zfw1226/gym-unrealcv](zfw1226_gym-unrealcv/deepwiki/INDEX.md) | 455 | wave2 扩量 | DW 18 页 |  | 克隆 |
| 269 | [navneet-nmk/pytorch-rl](navneet-nmk_pytorch-rl/repo-docs/_filelist.txt) | 453 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 270 | [Acmece/rl-collision-avoidance](Acmece_rl-collision-avoidance/repo-docs/_filelist.txt) | 452 | wave2 扩量 | repo-docs 2 文件 |  | 克隆 |
| 271 | [ikostrikov/pytorch-trpo](ikostrikov_pytorch-trpo/repo-docs/_filelist.txt) | 450 | wave2 扩量 | repo-docs 2 文件 |  | 克隆 |
| 272 | [semitable/robotic-warehouse](semitable_robotic-warehouse/deepwiki/INDEX.md) | 447 | L3MARL | DW 20 页 |  | 克隆 |
| 273 | [wil3/gymfc](wil3_gymfc/deepwiki/INDEX.md) | 442 | wave2 扩量 | DW 26 页 |  | 克隆 |
| 274 | [chi2liu/ABC-GRPO](chi2liu_ABC-GRPO/repo-docs/_filelist.txt) | 438 | wave2 扩量 | repo-docs 3 文件 |  | 克隆 |
| 275 | [evgps/a3c_trading](evgps_a3c_trading/repo-docs/_filelist.txt) | 437 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 276 | [upb-lea/gym-electric-motor](upb-lea_gym-electric-motor/deepwiki/INDEX.md) | 436 | wave2 扩量 | DW 16 页 |  | 克隆 |
| 277 | [andrewliao11/Deep-Reinforcement-Learning-Survey](andrewliao11_Deep-Reinforcement-Learning-Survey/repo-docs/_filelist.txt) | 432 | wave2 扩量 | repo-docs 20 文件 |  | 克隆 |
| 278 | [hungtuchen/pytorch-dqn](hungtuchen_pytorch-dqn/repo-docs/_filelist.txt) | 431 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 279 | [TorchTrade/torchtrade](TorchTrade_torchtrade/repo-docs/_filelist.txt) | 428 | L8领域 | repo-docs 31 文件 |  | 克隆 |
| 280 | [pochih/RL-Chatbot](pochih_RL-Chatbot/deepwiki/INDEX.md) | 422 | wave2 扩量 | DW 15 页 |  | 克隆 |
| 281 | [vojtamolda/reinforcement-learning-an-introduction](vojtamolda_reinforcement-learning-an-introduction/deepwiki/INDEX.md) | 418 | wave2 扩量 | DW 18 页 |  | 克隆 |
| 282 | [miroblog/deep_rl_trader](miroblog_deep_rl_trader/repo-docs/_filelist.txt) | 414 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 283 | [AMAP-ML/Tree-GRPO](AMAP-ML_Tree-GRPO/deepwiki/INDEX.md) | 411 | wave2 扩量 | DW 29 页（对账） |  | 克隆 |
| 284 | [XiaoRed5/Agentic-RL-Most-Detailed-Intro](XiaoRed5_Agentic-RL-Most-Detailed-Intro/repo-docs/_filelist.txt) | 411 | wave2 扩量 | repo-docs 25 文件 |  | 克隆 |
| 285 | [mpSchrader/gym-sokoban](mpSchrader_gym-sokoban/deepwiki/INDEX.md) | 411 | wave2 扩量 | DW 18 页 |  | 克隆 |
| 286 | [pythonlessons/Reinforcement_Learning](pythonlessons_Reinforcement_Learning/repo-docs/_filelist.txt) | 411 | wave2 扩量 | repo-docs 2 文件 |  | 克隆 |
| 287 | [awjuliani/Meta-RL](awjuliani_Meta-RL/repo-docs/_filelist.txt) | 409 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 288 | [PacktPublishing/Hands-On-Intelligent-Agents-with-OpenAI-Gym](PacktPublishing_Hands-On-Intelligent-Agents-with-OpenAI-Gym/repo-docs/_filelist.txt) | 400 | wave2 扩量 | repo-docs 7 文件 |  | 克隆 |
| 289 | [yihaosun1124/OfflineRL-Kit](yihaosun1124_OfflineRL-Kit/deepwiki/INDEX.md) | 393 | L4离线 | DW 28 页（对账） |  | 克隆 |
| 290 | [OpenDriveLab/RISE](OpenDriveLab_RISE/deepwiki/INDEX.md) | 391 | L8领域 | DW 28 页 |  | 克隆 |
| 291 | [inclusionAI/AReno](inclusionAI_AReno/deepwiki/INDEX.md) | 388 | L5LLMRL | DW 28 页 |  | 克隆 |
| 292 | [wwxFromTju/awesome-reinforcement-learning-lib](wwxFromTju_awesome-reinforcement-learning-lib/deepwiki/INDEX.md) | 385 | wave2 扩量 | DW 11 页 |  | 克隆 |
| 293 | [lupinjia/LeggedGym-Ex](lupinjia_LeggedGym-Ex/deepwiki/INDEX.md) | 383 | wave2 扩量 | DW 46 页（对账） |  | 克隆 |
| 294 | [opendilab/LightRFT](opendilab_LightRFT/repo-docs/_filelist.txt) | 380 | wave2 扩量 | repo-docs 126 文件 |  | 克隆 |
| 295 | [philtabor/Multi-Agent-Deep-Deterministic-Policy-Gradients](philtabor_Multi-Agent-Deep-Deterministic-Policy-Gradients/repo-docs/_filelist.txt) | 379 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 296 | [applenob/rl_learn](applenob_rl_learn/repo-docs/_filelist.txt) | 378 | wave2 扩量 | repo-docs 19 文件 |  | 克隆 |
| 297 | [avisingh599/reward-learning-rl](avisingh599_reward-learning-rl/repo-docs/_filelist.txt) | 372 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 298 | [praveen-palanisamy/macad-gym](praveen-palanisamy_macad-gym/deepwiki/INDEX.md) | 372 | wave2 扩量 | DW 62 页 |  | 克隆 |
| 299 | [Allenpandas/Reinforcement-Learning-Papers](Allenpandas_Reinforcement-Learning-Papers/repo-docs/_filelist.txt) | 369 | wave2 扩量 | repo-docs 9 文件 |  | 克隆 |
| 300 | [neardws/Game-Theoretic-Deep-Reinforcement-Learning](neardws_Game-Theoretic-Deep-Reinforcement-Learning/deepwiki/INDEX.md) | 366 | wave2 扩量 | DW 26 页（对账） |  | 克隆 |
| 301 | [opendilab/awesome-RLVR](opendilab_awesome-RLVR/repo-docs/_filelist.txt) | 364 | wave2 扩量 | repo-docs 2 文件 |  | 克隆 |
| 302 | [pat-coady/trpo](pat-coady_trpo/repo-docs/_filelist.txt) | 364 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 303 | [golsun/deep-RL-trading](golsun_deep-RL-trading/repo-docs/_filelist.txt) | 360 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 304 | [FortsAndMills/RL-Theory-book](FortsAndMills_RL-Theory-book/repo-docs/_filelist.txt) | 354 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 305 | [jaykorea/Isaac-RL-Two-wheel-Legged-Bot](jaykorea_Isaac-RL-Two-wheel-Legged-Bot/deepwiki/INDEX.md) | 354 | wave2 扩量 | DW 30 页（对账） |  | 克隆 |
| 306 | [datamllab/OpenEBFM](datamllab_OpenEBFM/repo-docs/_filelist.txt) | 351 | wave2 扩量 | repo-docs 2 文件 |  | 克隆 |
| 307 | [opendilab/DI-engine-docs](opendilab_DI-engine-docs/repo-docs/_filelist.txt) | 348 | wave2 扩量 | repo-docs 283 文件 |  | 克隆 |
| 308 | [BichengWang/RL-pricing](BichengWang_RL-pricing/repo-docs/_filelist.txt) | 341 | wave2 扩量 | repo-docs 35 文件 |  | 克隆 |
| 309 | [david-abel/simple_rl](david-abel_simple_rl/repo-docs/_filelist.txt) | 336 | wave2 扩量 | repo-docs 2 文件 |  | 克隆 |
| 310 | [nikhilbarhate99/Hierarchical-Actor-Critic-HAC-PyTorch](nikhilbarhate99_Hierarchical-Actor-Critic-HAC-PyTorch/repo-docs/_filelist.txt) | 335 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 311 | [mimoralea/applied-reinforcement-learning](mimoralea_applied-reinforcement-learning/repo-docs/_filelist.txt) | 333 | wave2 扩量 | repo-docs 14 文件 |  | 克隆 |
| 312 | [JuliaReinforcementLearning/ReinforcementLearningAnIntroduction.jl](JuliaReinforcementLearning_ReinforcementLearningAnIntroduction.jl/repo-docs/_filelist.txt) | 332 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 313 | [leggedrobotics/raisimLib](leggedrobotics_raisimLib/repo-docs/_filelist.txt) | 327 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 314 | [anita-hu/TF2-RL](anita-hu_TF2-RL/repo-docs/_filelist.txt) | 317 | wave2 扩量 | repo-docs 2 文件 |  | 克隆 |
| 315 | [Zhenye-Na/reinforcement-learning-stanford](Zhenye-Na_reinforcement-learning-stanford/repo-docs/_filelist.txt) | 316 | wave2 扩量 | repo-docs 2 文件 |  | 克隆 |
| 316 | [knowledgedefinednetworking/a-deep-rl-approach-for-sdn-routing-optimization](knowledgedefinednetworking_a-deep-rl-approach-for-sdn-routing-optimization/repo-docs/_filelist.txt) | 316 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 317 | [lilianweng/deep-reinforcement-learning-gym](lilianweng_deep-reinforcement-learning-gym/repo-docs/_filelist.txt) | 316 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 318 | [kscalelabs/ksim-gym](kscalelabs_ksim-gym/deepwiki/INDEX.md) | 313 | wave2 扩量 | DW 19 页 |  | 克隆 |
| 319 | [prosysscience/RL-Job-Shop-Scheduling](prosysscience_RL-Job-Shop-Scheduling/deepwiki/INDEX.md) | 313 | wave2 扩量 | DW 16 页 |  | 克隆 |
| 320 | [asieradzk/RL_Matrix](asieradzk_RL_Matrix/deepwiki/INDEX.md) | 312 | wave2 扩量 | DW 44 页 |  | 克隆 |
| 321 | [ikostrikov/pytorch-ddpg-naf](ikostrikov_pytorch-ddpg-naf/repo-docs/_filelist.txt) | 312 | wave2 扩量 | repo-docs 2 文件 |  | 克隆 |
| 322 | [yaof20/Flash-RL](yaof20_Flash-RL/deepwiki/INDEX.md) | 309 | wave2 扩量 | DW 18 页 |  | 克隆 |
| 323 | [PaddlePaddle/MetaGym](PaddlePaddle_MetaGym/repo-docs/_filelist.txt) | 303 | wave2 扩量 | repo-docs 10 文件 |  | 克隆 |
| 324 | [nico-bohlinger/RL-X](nico-bohlinger_RL-X/repo-docs/_filelist.txt) | 303 | wave2 扩量 | repo-docs 68 文件 |  | 克隆 |
| 325 | [bentrevett/pytorch-rl](bentrevett_pytorch-rl/repo-docs/_filelist.txt) | 300 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 326 | [pemami4911/deep-rl](pemami4911_deep-rl/repo-docs/_filelist.txt) | 299 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 327 | [hanruihua/rl_rvo_nav](hanruihua_rl_rvo_nav/deepwiki/INDEX.md) | 298 | wave2 扩量 | DW 15 页 |  | 克隆 |
| 328 | [madrugado/deep-learning-nlp-rl-papers](madrugado_deep-learning-nlp-rl-papers/repo-docs/_filelist.txt) | 297 | wave2 扩量 | repo-docs 6 文件 |  | 克隆 |
| 329 | [BY571/Soft-Actor-Critic-and-Extensions](BY571_Soft-Actor-Critic-and-Extensions/repo-docs/_filelist.txt) | 294 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 330 | [nikhilbarhate99/min-decision-transformer](nikhilbarhate99_min-decision-transformer/repo-docs/_filelist.txt) | 293 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 331 | [WangJingyao07/Awesome-GRPO](WangJingyao07_Awesome-GRPO/deepwiki/INDEX.md) | 292 | wave2 扩量 | DW 28 页 |  | 克隆 |
| 332 | [ucaiado/rl_trading](ucaiado_rl_trading/deepwiki/INDEX.md) | 290 | wave2 扩量 | DW 19 页（对账） |  | 克隆 |
| 333 | [Plankson/awesome-explainable-reinforcement-learning](Plankson_awesome-explainable-reinforcement-learning/repo-docs/_filelist.txt) | 285 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 334 | [instadeepai/flashbax](instadeepai_flashbax/repo-docs/_filelist.txt) | 281 | wave2 扩量 | repo-docs 11 文件 |  | 克隆 |
| 335 | [joelowj/Machine-Learning-and-Reinforcement-Learning-in-Finance](joelowj_Machine-Learning-and-Reinforcement-Learning-in-Finance/repo-docs/_filelist.txt) | 280 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 336 | [opendilab/DI-orchestrator](opendilab_DI-orchestrator/repo-docs/_filelist.txt) | 280 | wave2 扩量 | repo-docs 6 文件 |  | 克隆 |
| 337 | [flowersteam/Grounding_LLMs_with_online_RL](flowersteam_Grounding_LLMs_with_online_RL/repo-docs/_filelist.txt) | 277 | wave2 扩量 | repo-docs 11 文件 |  | 克隆 |
| 338 | [stevenpjg/ddpg-aigym](stevenpjg_ddpg-aigym/repo-docs/_filelist.txt) | 275 | wave2 扩量 | repo-docs 2 文件 |  | 克隆 |
| 339 | [ChanchalKumarMaji/Reinforcement-Learning-Specialization](ChanchalKumarMaji_Reinforcement-Learning-Specialization/repo-docs/_filelist.txt) | 273 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 340 | [anakin87/qwen-scheduler-grpo](anakin87_qwen-scheduler-grpo/deepwiki/INDEX.md) | 272 | wave2 扩量 | DW 15 页 |  | 克隆 |
| 341 | [rohanpsingh/mujoco-python-viewer](rohanpsingh_mujoco-python-viewer/deepwiki/INDEX.md) | 272 | wave2 扩量 | DW 17 页 |  | 克隆 |
| 342 | [qiqihezh/agentic-grpo-longhorizon](qiqihezh_agentic-grpo-longhorizon/repo-docs/_filelist.txt) | 270 | wave2 扩量 | repo-docs 135 文件 |  | 克隆 |
| 343 | [zihaosheng/VLM-RL](zihaosheng_VLM-RL/deepwiki/INDEX.md) | 270 | wave2 扩量 | DW 20 页 |  | 克隆 |
| 344 | [bitsauce/Carla-ppo](bitsauce_Carla-ppo/deepwiki/INDEX.md) | 267 | wave2 扩量 | DW 20 页 |  | 克隆 |
| 345 | [opendilab/DI-hpc](opendilab_DI-hpc/repo-docs/_filelist.txt) | 266 | wave2 扩量 | repo-docs 2 文件 |  | 克隆 |
| 346 | [chingyaoc/pytorch-REINFORCE](chingyaoc_pytorch-REINFORCE/repo-docs/_filelist.txt) | 265 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 347 | [silverwingsbot/EasyCarla-RL](silverwingsbot_EasyCarla-RL/deepwiki/INDEX.md) | 265 | wave2 扩量 | DW 19 页（对账） |  | 克隆 |
| 348 | [udacity/rl-cheatsheet](udacity_rl-cheatsheet/deepwiki/INDEX.md) | 263 | wave2 扩量 | DW 12 页（对账） |  | 克隆 |
| 349 | [Dungyichao/Electric-Vehicle-Route-Planning-on-Google-Map-Reinforcement-Learning](Dungyichao_Electric-Vehicle-Route-Planning-on-Google-Map-Reinforcement-Learning/repo-docs/_filelist.txt) | 262 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 350 | [EvolutionGym/evogym](EvolutionGym_evogym/deepwiki/INDEX.md) | 262 | wave2 扩量 | DW 25 页 |  | 克隆 |
| 351 | [KodAgge/Reinforcement-Learning-for-Market-Making](KodAgge_Reinforcement-Learning-for-Market-Making/repo-docs/_filelist.txt) | 262 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 352 | [opendilab/DI-smartcross](opendilab_DI-smartcross/deepwiki/INDEX.md) | 262 | wave2 扩量 | DW 41 页（对账） |  | 克隆 |
| 353 | [opendilab/ACE](opendilab_ACE/repo-docs/_filelist.txt) | 260 | wave2 扩量 | repo-docs 4 文件 |  | 克隆 |
| 354 | [shkrwnd/Deep-Reinforcement-Learning-for-Dynamic-Spectrum-Access](shkrwnd_Deep-Reinforcement-Learning-for-Dynamic-Spectrum-Access/repo-docs/_filelist.txt) | 257 | wave2 扩量 | repo-docs 2 文件 |  | 克隆 |
| 355 | [denisyarats/pytorch_sac_ae](denisyarats_pytorch_sac_ae/repo-docs/_filelist.txt) | 256 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 356 | [RLGym/rlgym](RLGym_rlgym/repo-docs/_filelist.txt) | 255 | wave2 扩量 | repo-docs 4 文件 |  | 克隆 |
| 357 | [robotology-legacy/gym-ignition](robotology-legacy_gym-ignition/repo-docs/_filelist.txt) | 252 | wave2 扩量 | repo-docs 42 文件 |  | 克隆 |
| 358 | [Stable-Baselines-Team/rl-colab-notebooks](Stable-Baselines-Team_rl-colab-notebooks/repo-docs/_filelist.txt) | 249 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 359 | [StavrosOrf/EV2Gym](StavrosOrf_EV2Gym/deepwiki/INDEX.md) | 247 | wave2 扩量 | DW 22 页 |  | 克隆 |
| 360 | [anakin87/llm-rl-environments-lil-course](anakin87_llm-rl-environments-lil-course/repo-docs/_filelist.txt) | 245 | wave2 扩量 | repo-docs 12 文件 |  | 克隆 |
| 361 | [navuboy/rl_ardrone](navuboy_rl_ardrone/repo-docs/_filelist.txt) | 245 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 362 | [jiachenli94/Awesome-Decision-Making-Reinforcement-Learning](jiachenli94_Awesome-Decision-Making-Reinforcement-Learning/repo-docs/_filelist.txt) | 244 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 363 | [taherfattahi/ppo-rocket-landing](taherfattahi_ppo-rocket-landing/deepwiki/INDEX.md) | 244 | wave2 扩量 | DW 16 页 |  | 克隆 |
| 364 | [ugr-sail/sinergym](ugr-sail_sinergym/deepwiki/INDEX.md) | 242 | wave2 扩量 | DW 28 页 |  | 克隆 |
| 365 | [cycraig/MP-DQN](cycraig_MP-DQN/repo-docs/_filelist.txt) | 241 | wave2 扩量 | repo-docs 2 文件 |  | 克隆 |
| 366 | [gxywy/rl-plotter](gxywy_rl-plotter/repo-docs/_filelist.txt) | 238 | wave2 扩量 | repo-docs 2 文件 |  | 克隆 |
| 367 | [m5823779/motion-planner-reinforcement-learning](m5823779_motion-planner-reinforcement-learning/repo-docs/_filelist.txt) | 238 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 368 | [rl-tools/raptor](rl-tools_raptor/deepwiki/INDEX.md) | 237 | wave2 扩量 | DW 32 页（对账） |  | 克隆 |
| 369 | [huangwl18/modular-rl](huangwl18_modular-rl/repo-docs/_filelist.txt) | 234 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 370 | [instadeepai/og-marl](instadeepai_og-marl/deepwiki/INDEX.md) | 233 | wave2 扩量 | DW 38 页 |  | 克隆 |
| 371 | [lubludrova/rl-handbook](lubludrova_rl-handbook/repo-docs/_filelist.txt) | 233 | wave2 扩量 | repo-docs 58 文件 |  | 克隆 |
| 372 | [upb-lea/openmodelica-microgrid-gym](upb-lea_openmodelica-microgrid-gym/deepwiki/INDEX.md) | 233 | wave2 扩量 | DW 31 页 |  | 克隆 |
| 373 | [proroklab/popgym](proroklab_popgym/repo-docs/_filelist.txt) | 232 | wave2 扩量 | repo-docs 6 文件 |  | 克隆 |
| 374 | [baturaysaglam/RIS-MISO-Deep-Reinforcement-Learning](baturaysaglam_RIS-MISO-Deep-Reinforcement-Learning/deepwiki/INDEX.md) | 231 | wave2 扩量 | DW 31 页 |  | 克隆 |
| 375 | [alex-petrenko/megaverse](alex-petrenko_megaverse/repo-docs/_filelist.txt) | 230 | wave2 扩量 | repo-docs 4 文件 |  | 克隆 |
| 376 | [xlang-ai/CUA-Gym](xlang-ai_CUA-Gym/deepwiki/INDEX.md) | 229 | wave2 扩量 | DW 28 页 |  | 克隆 |
| 377 | [denisyarats/dmc2gym](denisyarats_dmc2gym/repo-docs/_filelist.txt) | 228 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 378 | [hugocen/freqtrade-gym](hugocen_freqtrade-gym/repo-docs/_filelist.txt) | 228 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 379 | [opendilab/PsyDI](opendilab_PsyDI/deepwiki/INDEX.md) | 228 | wave2 扩量 | DW 23 页 |  | 克隆 |
| 380 | [opendilab/DI-treetensor](opendilab_DI-treetensor/repo-docs/_filelist.txt) | 227 | wave2 扩量 | repo-docs 21 文件 |  | 克隆 |
| 381 | [rosewang2008/gym-cooking](rosewang2008_gym-cooking/deepwiki/INDEX.md) | 227 | wave2 扩量 | DW 13 页 |  | 克隆 |
| 382 | [xxzcc/Awesome-Credit-Assignment-in-LLM-RL](xxzcc_Awesome-Credit-Assignment-in-LLM-RL/repo-docs/_filelist.txt) | 227 | wave2 扩量 | repo-docs 8 文件 |  | 克隆 |
| 383 | [libo-huang/Awesome-Causal-Reinforcement-Learning](libo-huang_Awesome-Causal-Reinforcement-Learning/repo-docs/_filelist.txt) | 225 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 384 | [sungyubkim/Deep_RL_with_pytorch](sungyubkim_Deep_RL_with_pytorch/repo-docs/_filelist.txt) | 225 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 385 | [navjindervirdee/2048-deep-reinforcement-learning](navjindervirdee_2048-deep-reinforcement-learning/repo-docs/_filelist.txt) | 224 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 386 | [opendilab/GenerativeRL](opendilab_GenerativeRL/repo-docs/_filelist.txt) | 224 | wave2 扩量 | repo-docs 25 文件 |  | 克隆 |
| 387 | [apexrl/awesome-rl-for-legged-locomotion](apexrl_awesome-rl-for-legged-locomotion/repo-docs/_filelist.txt) | 223 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 388 | [jackaduma/Vicuna-LoRA-RLHF-PyTorch](jackaduma_Vicuna-LoRA-RLHF-PyTorch/repo-docs/_filelist.txt) | 218 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 389 | [PacktPublishing/Deep-Reinforcement-Learning-with-Python](PacktPublishing_Deep-Reinforcement-Learning-with-Python/repo-docs/_filelist.txt) | 216 | wave2 扩量 | repo-docs 17 文件 |  | 克隆 |
| 390 | [rmst/ddpg](rmst_ddpg/repo-docs/_filelist.txt) | 216 | wave2 扩量 | repo-docs 2 文件 |  | 克隆 |
| 391 | [Ujwal2910/Smart-Traffic-Signals-in-India-using-Deep-Reinforcement-Learning-and-Advanced-Computer-Vision](Ujwal2910_Smart-Traffic-Signals-in-India-using-Deep-Reinforcement-Learning-and-Advanced-Computer-Vision/repo-docs/_filelist.txt) | 215 | wave2 扩量 | repo-docs 3 文件 |  | 克隆 |
| 392 | [Sea-Snell/Implicit-Language-Q-Learning](Sea-Snell_Implicit-Language-Q-Learning/deepwiki/INDEX.md) | 214 | wave2 扩量 | DW 19 页 |  | 克隆 |
| 393 | [harveybc/gym-fx](harveybc_gym-fx/repo-docs/_filelist.txt) | 214 | wave2 扩量 | repo-docs 6 文件 |  | 克隆 |
| 394 | [alibaba/identity-grpo](alibaba_identity-grpo/deepwiki/INDEX.md) | 212 | wave2 扩量 | DW 37 页 |  | 克隆 |
| 395 | [MarcoMeter/episodic-transformer-memory-ppo](MarcoMeter_episodic-transformer-memory-ppo/deepwiki/INDEX.md) | 211 | wave2 扩量 | DW 22 页（对账） |  | 克隆 |
| 396 | [polixir/OfflineRL](polixir_OfflineRL/repo-docs/_filelist.txt) | 211 | L4离线 | repo-docs 1 文件 |  | 克隆 |
| 397 | [spiral-rl/spiral](spiral-rl_spiral/deepwiki/INDEX.md) | 211 | wave2 扩量 | DW 16 页（对账） |  | 克隆 |
| 398 | [datamllab/HarborRL](datamllab_HarborRL/repo-docs/_filelist.txt) | 209 | wave2 扩量 | repo-docs 19 文件 |  | 克隆 |
| 399 | [VachanVY/Reinforcement-Learning](VachanVY_Reinforcement-Learning/repo-docs/_filelist.txt) | 208 | wave2 扩量 | repo-docs 9 文件 |  | 克隆 |
| 400 | [jgvictores/awesome-deep-reinforcement-learning](jgvictores_awesome-deep-reinforcement-learning/repo-docs/_filelist.txt) | 208 | wave2 扩量 | repo-docs 2 文件 |  | 克隆 |
| 401 | [dasGringuen/assetto_corsa_gym](dasGringuen_assetto_corsa_gym/repo-docs/_filelist.txt) | 206 | wave2 扩量 | repo-docs 20 文件 |  | 克隆 |
| 402 | [arrival-ltd/catalyst-rl-tutorial](arrival-ltd_catalyst-rl-tutorial/deepwiki/INDEX.md) | 205 | wave2 扩量 | DW 17 页 |  | 克隆 |
| 403 | [TideDra/VL-RLHF](TideDra_VL-RLHF/repo-docs/_filelist.txt) | 204 | wave2 扩量 | repo-docs 5 文件 |  | 克隆 |
| 404 | [hyunwoongko/nanoRLHF](hyunwoongko_nanoRLHF/deepwiki/INDEX.md) | 204 | wave2 扩量 | DW 28 页 |  | 克隆 |
| 405 | [inoryy/tensorflow2-deep-reinforcement-learning](inoryy_tensorflow2-deep-reinforcement-learning/repo-docs/_filelist.txt) | 204 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 406 | [amazon-science/auction-gym](amazon-science_auction-gym/deepwiki/INDEX.md) | 203 | wave2 扩量 | DW 17 页 |  | 克隆 |
| 407 | [mtrazzi/rl-book-challenge](mtrazzi_rl-book-challenge/repo-docs/_filelist.txt) | 202 | wave2 扩量 | repo-docs 13 文件 |  | 克隆 |
| 408 | [JuliaML/Reinforce.jl](JuliaML_Reinforce.jl/repo-docs/_filelist.txt) | 199 | wave2 扩量 | repo-docs 3 文件 |  | 克隆 |
| 409 | [amiralansary/rl-medical](amiralansary_rl-medical/repo-docs/_filelist.txt) | 199 | wave2 扩量 | repo-docs 5 文件 |  | 克隆 |
| 410 | [ivanbelenky/RL](ivanbelenky_RL/repo-docs/_filelist.txt) | 198 | wave2 扩量 | repo-docs 3 文件 |  | 克隆 |
| 411 | [opendilab/DI-store](opendilab_DI-store/repo-docs/_filelist.txt) | 197 | wave2 扩量 | repo-docs 2 文件 |  | 克隆 |
| 412 | [Nasdin/ReinforcementLearning-AtariGame](Nasdin_ReinforcementLearning-AtariGame/repo-docs/_filelist.txt) | 196 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 413 | [neunms/Reinforcement-learning-on-graphs-A-survey](neunms_Reinforcement-learning-on-graphs-A-survey/repo-docs/_filelist.txt) | 196 | wave2 扩量 | repo-docs 4 文件 |  | 克隆 |
| 414 | [Miraclemarvel55/ChatGLM-RLHF](Miraclemarvel55_ChatGLM-RLHF/repo-docs/_filelist.txt) | 195 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 415 | [opendilab/GoBigger-Challenge-2021](opendilab_GoBigger-Challenge-2021/repo-docs/_filelist.txt) | 195 | wave2 扩量 | repo-docs 9 文件 |  | 克隆 |
| 416 | [EnergyQuantResearch/Optimal-Energy-System-Scheduling-Combining-Mixed-Integer-Programming-and-Deep-Reinforcement-Learning](EnergyQuantResearch_Optimal-Energy-System-Scheduling-Combining-Mixed-Integer-Programming-and-Deep-Reinforcement-Learning/repo-docs/_filelist.txt) | 191 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 417 | [MehranTaghian/DQN-Trading](MehranTaghian_DQN-Trading/repo-docs/_filelist.txt) | 190 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 418 | [shivaverma/OpenAIGym](shivaverma_OpenAIGym/repo-docs/_filelist.txt) | 190 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 419 | [liuyuemaicha/Deep-Reinforcement-Learning-for-Dialogue-Generation-in-tensorflow](liuyuemaicha_Deep-Reinforcement-Learning-for-Dialogue-Generation-in-tensorflow/repo-docs/_filelist.txt) | 189 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 420 | [Kaixhin/NoisyNet-A3C](Kaixhin_NoisyNet-A3C/repo-docs/_filelist.txt) | 187 | wave2 扩量 | repo-docs 2 文件 |  | 克隆 |
| 421 | [Naton1/osrs-pvp-reinforcement-learning](Naton1_osrs-pvp-reinforcement-learning/deepwiki/INDEX.md) | 186 | wave2 扩量 | DW 11 页 |  | 克隆 |
| 422 | [ac-93/tactile_gym](ac-93_tactile_gym/deepwiki/INDEX.md) | 186 | wave2 扩量 | DW 24 页 |  | 克隆 |
| 423 | [matlab-deep-learning/reinforcement_learning_financial_trading](matlab-deep-learning_reinforcement_learning_financial_trading/repo-docs/_filelist.txt) | 185 | wave2 扩量 | repo-docs 2 文件 |  | 克隆 |
| 424 | [yjwong1999/Twin-TD3](yjwong1999_Twin-TD3/repo-docs/_filelist.txt) | 185 | wave2 扩量 | repo-docs 3 文件 |  | 克隆 |
| 425 | [kevin031060/RL_TSP_4static](kevin031060_RL_TSP_4static/repo-docs/_filelist.txt) | 184 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 426 | [opendilab/Gobigger-Explore](opendilab_Gobigger-Explore/repo-docs/_filelist.txt) | 183 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 427 | [MG2033/A2C](MG2033_A2C/repo-docs/_filelist.txt) | 182 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 428 | [zjeffer/chess-deep-rl](zjeffer_chess-deep-rl/repo-docs/_filelist.txt) | 181 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 429 | [finint/RL-Solutions](finint_RL-Solutions/repo-docs/_filelist.txt) | 179 | wave2 扩量 | repo-docs 44 文件 |  | 克隆 |
| 430 | [steveKapturowski/tensorflow-rl](steveKapturowski_tensorflow-rl/repo-docs/_filelist.txt) | 178 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 431 | [austin-starks/Deep-RL-Stocks](austin-starks_Deep-RL-Stocks/repo-docs/_filelist.txt) | 177 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 432 | [huangeddie/GymGo](huangeddie_GymGo/repo-docs/_filelist.txt) | 176 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 433 | [jimkon/Deep-Reinforcement-Learning-in-Large-Discrete-Action-Spaces](jimkon_Deep-Reinforcement-Learning-in-Large-Discrete-Action-Spaces/repo-docs/_filelist.txt) | 176 | wave2 扩量 | repo-docs 4 文件 |  | 克隆 |
| 434 | [robinhenry/gym-anm](robinhenry_gym-anm/deepwiki/INDEX.md) | 175 | wave2 扩量 | DW 19 页 |  | 克隆 |
| 435 | [CJReinforce/PURE](CJReinforce_PURE/deepwiki/INDEX.md) | 174 | wave2 扩量 | DW 33 页（对账） |  | 克隆 |
| 436 | [YuriyGuts/snake-ai-reinforcement](YuriyGuts_snake-ai-reinforcement/repo-docs/_filelist.txt) | 174 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 437 | [greydanus/baby-a3c](greydanus_baby-a3c/repo-docs/_filelist.txt) | 172 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 438 | [Huixxi/CS234-Reinforcement-Learning-Winter-2019](Huixxi_CS234-Reinforcement-Learning-Winter-2019/repo-docs/_filelist.txt) | 171 | wave2 扩量 | repo-docs 4 文件 |  | 克隆 |
| 439 | [choru-k/Reinforcement-Learning-Pytorch-Cartpole](choru-k_Reinforcement-Learning-Pytorch-Cartpole/repo-docs/_filelist.txt) | 170 | wave2 扩量 | repo-docs 7 文件 |  | 克隆 |
| 440 | [NVlabs/alpagym](NVlabs_alpagym/deepwiki/INDEX.md) | 169 | wave2 扩量 | DW 24 页（对账） |  | 克隆 |
| 441 | [0bserver07/Study-Reinforcement-Learning](0bserver07_Study-Reinforcement-Learning/repo-docs/_filelist.txt) | 168 | wave2 扩量 | repo-docs 94 文件 |  | 克隆 |
| 442 | [deepanshut041/Reinforcement-Learning](deepanshut041_Reinforcement-Learning/repo-docs/_filelist.txt) | 167 | wave2 扩量 | repo-docs 24 文件 |  | 克隆 |
| 443 | [vietnh1009/Street-fighter-A3C-ICM-pytorch](vietnh1009_Street-fighter-A3C-ICM-pytorch/deepwiki/INDEX.md) | 166 | wave2 扩量 | DW 13 页 |  | 克隆 |
| 444 | [gordicaleksa/pytorch-learn-reinforcement-learning](gordicaleksa_pytorch-learn-reinforcement-learning/repo-docs/_filelist.txt) | 165 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 445 | [Geonhee-LEE/ur-reaching-reinforcement-learning](Geonhee-LEE_ur-reaching-reinforcement-learning/repo-docs/_filelist.txt) | 162 | wave2 扩量 | repo-docs 19 文件 |  | 克隆 |
| 446 | [tongjingqi/Game-RL](tongjingqi_Game-RL/repo-docs/_filelist.txt) | 162 | wave2 扩量 | repo-docs 115 文件 |  | 克隆 |
| 447 | [MarcoMeter/recurrent-ppo-truncated-bptt](MarcoMeter_recurrent-ppo-truncated-bptt/repo-docs/_filelist.txt) | 160 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 448 | [Zhenye-Na/advanced-deep-learning-and-reinforcement-learning-deepmind](Zhenye-Na_advanced-deep-learning-and-reinforcement-learning-deepmind/repo-docs/_filelist.txt) | 160 | wave2 扩量 | repo-docs 2 文件 |  | 克隆 |
| 449 | [keon/policy-gradient](keon_policy-gradient/repo-docs/_filelist.txt) | 160 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 450 | [mdeib/berkeley-deep-RL-pytorch-solutions](mdeib_berkeley-deep-RL-pytorch-solutions/repo-docs/_filelist.txt) | 160 | wave2 扩量 | repo-docs 12 文件 |  | 克隆 |
| 451 | [FrancescoSaverioZuppichini/Reinforcement-Learning-Cheat-Sheet](FrancescoSaverioZuppichini_Reinforcement-Learning-Cheat-Sheet/repo-docs/_filelist.txt) | 158 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 452 | [diegoalejogm/Reinforcement-Learning](diegoalejogm_Reinforcement-Learning/repo-docs/_filelist.txt) | 158 | wave2 扩量 | repo-docs 5 文件 |  | 克隆 |
| 453 | [opendilab/DI-1024](opendilab_DI-1024/repo-docs/_filelist.txt) | 158 | wave2 扩量 | repo-docs 3 文件 |  | 克隆 |
| 454 | [MLEveryday/60_Days_RL_Challenge](MLEveryday_60_Days_RL_Challenge/repo-docs/_filelist.txt) | 156 | wave2 扩量 | repo-docs 2 文件 |  | 克隆 |
| 455 | [habanoz/reinforcement-learning-an-introduction](habanoz_reinforcement-learning-an-introduction/repo-docs/_filelist.txt) | 156 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 456 | [songyanho/Reinforcement-Learning-for-Self-Driving-Cars](songyanho_Reinforcement-Learning-for-Self-Driving-Cars/repo-docs/_filelist.txt) | 156 | wave2 扩量 | repo-docs 2 文件 |  | 克隆 |
| 457 | [alberto-mate/CARLA-SB3-RL-Training-Environment](alberto-mate_CARLA-SB3-RL-Training-Environment/deepwiki/INDEX.md) | 155 | wave2 扩量 | DW 25 页 |  | 克隆 |
| 458 | [yihedeng9/rlhf-summary-notes](yihedeng9_rlhf-summary-notes/deepwiki/INDEX.md) | 155 | wave2 扩量 | DW 10 页 |  | 克隆 |
| 459 | [DLR-RM/rl-trained-agents](DLR-RM_rl-trained-agents/repo-docs/_filelist.txt) | 153 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 460 | [opendilab/DI-bioseq](opendilab_DI-bioseq/repo-docs/_filelist.txt) | 153 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 461 | [yrlu/reinforcement_learning](yrlu_reinforcement_learning/deepwiki/INDEX.md) | 153 | wave2 扩量 | DW 18 页 |  | 克隆 |
| 462 | [jiseongHAN/Super-Mario-RL](jiseongHAN_Super-Mario-RL/repo-docs/_filelist.txt) | 152 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 463 | [georkara/Chargym-Charging-Station](georkara_Chargym-Charging-Station/repo-docs/_filelist.txt) | 151 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 464 | [takuseno/d4rl-pybullet](takuseno_d4rl-pybullet/repo-docs/_filelist.txt) | 151 | wave2 扩量 | repo-docs 2 文件 |  | 克隆 |
| 465 | [bayesianbandits/bayesianbandits](bayesianbandits_bayesianbandits/deepwiki/INDEX.md) | 150 | wave2 扩量 | DW 24 页 |  | 克隆 |
| 466 | [adik993/ppo-pytorch](adik993_ppo-pytorch/repo-docs/_filelist.txt) | 149 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 467 | [leggedrobotics/foothold-prediction-model](leggedrobotics_foothold-prediction-model/repo-docs/_filelist.txt) | 149 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 468 | [DamianoBrunori/MultiUAV-OpenAIGym](DamianoBrunori_MultiUAV-OpenAIGym/repo-docs/_filelist.txt) | 148 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 469 | [SimonRennotte/Data-Efficient-Reinforcement-Learning-with-Probabilistic-Model-Predictive-Control](SimonRennotte_Data-Efficient-Reinforcement-Learning-with-Probabilistic-Model-Predictive-Control/repo-docs/_filelist.txt) | 148 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 470 | [cookiespiggy/agentic-rl](cookiespiggy_agentic-rl/repo-docs/_filelist.txt) | 146 | wave2 扩量 | repo-docs 46 文件 |  | 克隆 |
| 471 | [hakuhodo-technologies/scope-rl](hakuhodo-technologies_scope-rl/repo-docs/_filelist.txt) | 145 | wave2 扩量 | repo-docs 51 文件 |  | 克隆 |
| 472 | [vietnh1009/Contra-PPO-pytorch](vietnh1009_Contra-PPO-pytorch/deepwiki/INDEX.md) | 144 | wave2 扩量 | DW 16 页 |  | 克隆 |
| 473 | [KaiyangZhou/vsumm-reinforce](KaiyangZhou_vsumm-reinforce/repo-docs/_filelist.txt) | 143 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 474 | [Luca96/carla-driving-rl-agent](Luca96_carla-driving-rl-agent/deepwiki/INDEX.md) | 143 | wave2 扩量 | DW 13 页 |  | 克隆 |
| 475 | [mit-ll/spacegym-kspdg](mit-ll_spacegym-kspdg/repo-docs/_filelist.txt) | 143 | wave2 扩量 | repo-docs 12 文件 |  | 克隆 |
| 476 | [erfanMhi/Deep-Reinforcement-Learning-CS285-Pytorch](erfanMhi_Deep-Reinforcement-Learning-CS285-Pytorch/repo-docs/_filelist.txt) | 142 | wave2 扩量 | repo-docs 6 文件 |  | 克隆 |
| 477 | [flyyufelix/VizDoom-Keras-RL](flyyufelix_VizDoom-Keras-RL/repo-docs/_filelist.txt) | 142 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 478 | [simonmeister/pysc2-rl-agents](simonmeister_pysc2-rl-agents/repo-docs/_filelist.txt) | 142 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 479 | [udacity/RL-Quadcopter](udacity_RL-Quadcopter/deepwiki/INDEX.md) | 141 | wave2 扩量 | DW 16 页 |  | 克隆 |
| 480 | [SciSharp/Gym.NET](SciSharp_Gym.NET/repo-docs/_filelist.txt) | 140 | wave2 扩量 | repo-docs 21 文件 |  | 克隆 |
| 481 | [brendanator/atari-rl](brendanator_atari-rl/repo-docs/_filelist.txt) | 139 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 482 | [jackaduma/ChatGLM-LoRA-RLHF-PyTorch](jackaduma_ChatGLM-LoRA-RLHF-PyTorch/repo-docs/_filelist.txt) | 138 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 483 | [Talendar/flappy-bird-gym](Talendar_flappy-bird-gym/repo-docs/_filelist.txt) | 136 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 484 | [nimazareian/quadruped-rl-locomotion](nimazareian_quadruped-rl-locomotion/repo-docs/_filelist.txt) | 136 | wave2 扩量 | repo-docs 2 文件 |  | 克隆 |
| 485 | [samre12/gym-cryptotrading](samre12_gym-cryptotrading/repo-docs/_filelist.txt) | 136 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 486 | [mahyaret/kuka_rl](mahyaret_kuka_rl/repo-docs/_filelist.txt) | 135 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 487 | [carla-rl-gym/carla-rl](carla-rl-gym_carla-rl/deepwiki/INDEX.md) | 134 | wave2 扩量 | DW 18 页 |  | 克隆 |
| 488 | [mit-acl/rl_collision_avoidance](mit-acl_rl_collision_avoidance/repo-docs/_filelist.txt) | 134 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 489 | [MathisWellmann/gym-rs](MathisWellmann_gym-rs/repo-docs/_filelist.txt) | 133 | wave2 扩量 | repo-docs 3 文件 |  | 克隆 |
| 490 | [chen0040/java-reinforcement-learning](chen0040_java-reinforcement-learning/repo-docs/_filelist.txt) | 132 | wave2 扩量 | repo-docs 3 文件 |  | 克隆 |
| 491 | [Phoenix-Shen/ReinforcementLearning](Phoenix-Shen_ReinforcementLearning/deepwiki/INDEX.md) | 130 | wave2 扩量 | DW 29 页 |  | 克隆 |
| 492 | [wgyhhhh/Mathematical-Foundations-of-Reinforcement-Learning-Notes](wgyhhhh_Mathematical-Foundations-of-Reinforcement-Learning-Notes/repo-docs/_filelist.txt) | 130 | wave2 扩量 | repo-docs 300 文件 |  | 克隆 |
| 493 | [AVSLab/bsk_rl](AVSLab_bsk_rl/deepwiki/INDEX.md) | 129 | wave2 扩量 | DW 63 页 |  | 克隆 |
| 494 | [EzgiKorkmaz/adversarial-reinforcement-learning](EzgiKorkmaz_adversarial-reinforcement-learning/repo-docs/_filelist.txt) | 129 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 495 | [lucidrains/x-ppo](lucidrains_x-ppo/repo-docs/_filelist.txt) | 129 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 496 | [lukovicaleksa/autonomous-driving-turtlebot-with-reinforcement-learning](lukovicaleksa_autonomous-driving-turtlebot-with-reinforcement-learning/repo-docs/_filelist.txt) | 129 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 497 | [gncs/molgym](gncs_molgym/repo-docs/_filelist.txt) | 128 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 498 | [seolhokim/Mujoco-Pytorch](seolhokim_Mujoco-Pytorch/repo-docs/_filelist.txt) | 128 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 499 | [takuseno/d4rl-atari](takuseno_d4rl-atari/repo-docs/_filelist.txt) | 128 | wave2 扩量 | repo-docs 2 文件 |  | 克隆 |
| 500 | [michaelnny/deep_rl_zoo](michaelnny_deep_rl_zoo/deepwiki/INDEX.md) | 127 | wave2 扩量 | DW 54 页（对账） |  | 克隆 |
| 501 | [Machine-Learning-Tokyo/Deep_Reinforcement_Learning](Machine-Learning-Tokyo_Deep_Reinforcement_Learning/repo-docs/_filelist.txt) | 126 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 502 | [hanlinniu/turtlebot3_ddpg_collision_avoidance](hanlinniu_turtlebot3_ddpg_collision_avoidance/repo-docs/_filelist.txt) | 126 | wave2 扩量 | repo-docs 3 文件 |  | 克隆 |
| 503 | [hugochan/RL-based-Graph2Seq-for-NQG](hugochan_RL-based-Graph2Seq-for-NQG/repo-docs/_filelist.txt) | 126 | wave2 扩量 | repo-docs 2 文件 |  | 克隆 |
| 504 | [nplan/gym-line-follower](nplan_gym-line-follower/repo-docs/_filelist.txt) | 126 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 505 | [tobiasfshr/deep-reinforcement-learning-drone-control](tobiasfshr_deep-reinforcement-learning-drone-control/repo-docs/_filelist.txt) | 126 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 506 | [BY571/DQN-Atari-Agents](BY571_DQN-Atari-Agents/repo-docs/_filelist.txt) | 122 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 507 | [PierreGe/RL-movie-recommender](PierreGe_RL-movie-recommender/repo-docs/_filelist.txt) | 122 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 508 | [diominor/Recommender_system_via_deep_RL](diominor_Recommender_system_via_deep_RL/repo-docs/_filelist.txt) | 122 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 509 | [TheoLvs/reinforcement-learning](TheoLvs_reinforcement-learning/repo-docs/_filelist.txt) | 119 | wave2 扩量 | repo-docs 11 文件 |  | 克隆 |
| 510 | [baturaysaglam/RIS-MISO-PDA-Deep-Reinforcement-Learning](baturaysaglam_RIS-MISO-PDA-Deep-Reinforcement-Learning/repo-docs/_filelist.txt) | 119 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 511 | [dbobrenko/awesome-rl](dbobrenko_awesome-rl/repo-docs/_filelist.txt) | 119 | wave2 扩量 | repo-docs 6 文件 |  | 克隆 |
| 512 | [hijkzzz/deep-reinforcement-learning-notes](hijkzzz_deep-reinforcement-learning-notes/repo-docs/_filelist.txt) | 119 | wave2 扩量 | repo-docs 116 文件 |  | 克隆 |
| 513 | [j3soon/OmniIsaacGymEnvs-UR10Reacher](j3soon_OmniIsaacGymEnvs-UR10Reacher/repo-docs/_filelist.txt) | 119 | wave2 扩量 | repo-docs 8 文件 |  | 克隆 |
| 514 | [Ceruleanacg/Reinforcement-Learning](Ceruleanacg_Reinforcement-Learning/repo-docs/_filelist.txt) | 117 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 515 | [MarcoMeter/endless-memory-gym](MarcoMeter_endless-memory-gym/repo-docs/_filelist.txt) | 117 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 516 | [jcwleo/Reinforcement_Learning](jcwleo_Reinforcement_Learning/repo-docs/_filelist.txt) | 117 | wave2 扩量 | repo-docs 2 文件 |  | 克隆 |
| 517 | [l294265421/alpaca-rlhf](l294265421_alpaca-rlhf/repo-docs/_filelist.txt) | 117 | wave2 扩量 | repo-docs 11 文件 |  | 克隆 |
| 518 | [AntoineTheb/RNN-RL](AntoineTheb_RNN-RL/repo-docs/_filelist.txt) | 116 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 519 | [MCZhi/Expert-Prior-RL](MCZhi_Expert-Prior-RL/repo-docs/_filelist.txt) | 116 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 520 | [PiperLiu/Reinforcement-Learning-practice-zh](PiperLiu_Reinforcement-Learning-practice-zh/repo-docs/_filelist.txt) | 116 | wave2 扩量 | repo-docs 9 文件 |  | 克隆 |
| 521 | [Necolizer/awesome-rl-for-agents](Necolizer_awesome-rl-for-agents/repo-docs/_filelist.txt) | 115 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 522 | [gocnn/gym](gocnn_gym/repo-docs/_filelist.txt) | 115 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 523 | [yjavaherian/deepmind-x-ucl-rl](yjavaherian_deepmind-x-ucl-rl/repo-docs/_filelist.txt) | 114 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 524 | [datvodinh/recurrent-ppo](datvodinh_recurrent-ppo/repo-docs/_filelist.txt) | 112 | wave2 扩量 | repo-docs 19 文件 |  | 克隆 |
| 525 | [mujocolab/mjlab_playground](mujocolab_mjlab_playground/repo-docs/_filelist.txt) | 112 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 526 | [onlytailei/A3C-PyTorch](onlytailei_A3C-PyTorch/repo-docs/_filelist.txt) | 112 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 527 | [opendilab/DI-adventure](opendilab_DI-adventure/repo-docs/_filelist.txt) | 112 | wave2 扩量 | repo-docs 2 文件 |  | 克隆 |
| 528 | [erikdelange/Reinforcement-Learning-Maze](erikdelange_Reinforcement-Learning-Maze/repo-docs/_filelist.txt) | 111 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 529 | [jmichaux/dqn-pytorch](jmichaux_dqn-pytorch/repo-docs/_filelist.txt) | 111 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 530 | [massquantity/Flink-Reinforcement-Learning](massquantity_Flink-Reinforcement-Learning/repo-docs/_filelist.txt) | 111 | wave2 扩量 | repo-docs 2 文件 |  | 克隆 |
| 531 | [Alfo5123/Robust-Multitask-RL](Alfo5123_Robust-Multitask-RL/repo-docs/_filelist.txt) | 110 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 532 | [SAIL-Research-Lab/Safe-MARL-in-Autonomous-Driving](SAIL-Research-Lab_Safe-MARL-in-Autonomous-Driving/repo-docs/_filelist.txt) | 110 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 533 | [bfilar/malware_rl](bfilar_malware_rl/repo-docs/_filelist.txt) | 110 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 534 | [druce/rl](druce_rl/repo-docs/_filelist.txt) | 110 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 535 | [SamuelSchmidgall/SurgicalGym](SamuelSchmidgall_SurgicalGym/repo-docs/_filelist.txt) | 109 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 536 | [chauvinSimon/Reinforcement-Learning-for-Decision-Making-in-self-driving-cars](chauvinSimon_Reinforcement-Learning-for-Decision-Making-in-self-driving-cars/repo-docs/_filelist.txt) | 109 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 537 | [amazon-science/meta-q-learning](amazon-science_meta-q-learning/repo-docs/_filelist.txt) | 108 | wave2 扩量 | repo-docs 7 文件 |  | 克隆 |
| 538 | [evgenii-nikishin/rl_with_resets](evgenii-nikishin_rl_with_resets/repo-docs/_filelist.txt) | 108 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 539 | [liruiw/GA-DDPG](liruiw_GA-DDPG/repo-docs/_filelist.txt) | 108 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 540 | [takuseno/ppo](takuseno_ppo/repo-docs/_filelist.txt) | 108 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 541 | [JuliaML/OpenAIGym.jl](JuliaML_OpenAIGym.jl/repo-docs/_filelist.txt) | 107 | wave2 扩量 | repo-docs 2 文件 |  | 克隆 |
| 542 | [bilalkabas/PPO-based-Autonomous-Navigation-for-Quadcopters](bilalkabas_PPO-based-Autonomous-Navigation-for-Quadcopters/repo-docs/_filelist.txt) | 107 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 543 | [borgwang/reinforce_py](borgwang_reinforce_py/repo-docs/_filelist.txt) | 107 | wave2 扩量 | repo-docs 10 文件 |  | 克隆 |
| 544 | [frenkowski/SCIMAI-Gym](frenkowski_SCIMAI-Gym/deepwiki/INDEX.md) | 107 | wave2 扩量 | DW 13 页 |  | 克隆 |
| 545 | [linhlpv/awesome-offline-to-online-RL-papers](linhlpv_awesome-offline-to-online-RL-papers/repo-docs/_filelist.txt) | 107 | wave2 扩量 | repo-docs 2 文件 |  | 克隆 |
| 546 | [yannbouteiller/rtgym](yannbouteiller_rtgym/repo-docs/_filelist.txt) | 107 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 547 | [Arena-Rosnav/rosnav-rl](Arena-Rosnav_rosnav-rl/repo-docs/_filelist.txt) | 106 | wave2 扩量 | repo-docs 17 文件 |  | 克隆 |
| 548 | [DeepNeuralAI/RL-DeepQLearning-Trading](DeepNeuralAI_RL-DeepQLearning-Trading/repo-docs/_filelist.txt) | 106 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 549 | [SAIL-Research-Lab/Robust-Gymnasium](SAIL-Research-Lab_Robust-Gymnasium/repo-docs/_filelist.txt) | 106 | wave2 扩量 | repo-docs 57 文件 |  | 克隆 |
| 550 | [flint-xf-fan/Byzantine-Federated-RL](flint-xf-fan_Byzantine-Federated-RL/repo-docs/_filelist.txt) | 106 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 551 | [kaymen99/Robot-arm-control-with-RL](kaymen99_Robot-arm-control-with-RL/deepwiki/INDEX.md) | 106 | wave2 扩量 | DW 14 页 |  | 克隆 |
| 552 | [kenchan0226/keyphrase-generation-rl](kenchan0226_keyphrase-generation-rl/repo-docs/_filelist.txt) | 105 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 553 | [nikhilbarhate99/TD3-PyTorch-BipedalWalker-v2](nikhilbarhate99_TD3-PyTorch-BipedalWalker-v2/repo-docs/_filelist.txt) | 105 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 554 | [takuseno/minerva](takuseno_minerva/repo-docs/_filelist.txt) | 105 | wave2 扩量 | repo-docs 10 文件 |  | 克隆 |
| 555 | [Anjum48/rl-examples](Anjum48_rl-examples/repo-docs/_filelist.txt) | 104 | wave2 扩量 | repo-docs 2 文件 |  | 克隆 |
| 556 | [elvisyjlin/lf2gym](elvisyjlin_lf2gym/repo-docs/_filelist.txt) | 104 | wave2 扩量 | repo-docs 3 文件 |  | 克隆 |
| 557 | [wurmen/Flow-Shop-Scheduling-Based-On-Reinforcement-Learning-Algorithm](wurmen_Flow-Shop-Scheduling-Based-On-Reinforcement-Learning-Algorithm/repo-docs/_filelist.txt) | 104 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 558 | [navneet-nmk/Pytorch-RL-CPP](navneet-nmk_Pytorch-RL-CPP/deepwiki/INDEX.md) | 103 | wave2 扩量 | DW 21 页 |  | 克隆 |
| 559 | [navuboy/ddpg_biped](navuboy_ddpg_biped/repo-docs/_filelist.txt) | 103 | wave2 扩量 | repo-docs 2 文件 |  | 克隆 |
| 560 | [ravi72munde/Chrome-Dino-Reinforcement-Learning](ravi72munde_Chrome-Dino-Reinforcement-Learning/repo-docs/_filelist.txt) | 103 | wave2 扩量 | repo-docs 2 文件 |  | 克隆 |
| 561 | [AI4Finance-Foundation/Deep-Reinforcement-Learning-for-Stock-Trading-DDPG-Algorithm-NIPS-2018](AI4Finance-Foundation_Deep-Reinforcement-Learning-for-Stock-Trading-DDPG-Algorithm-NIPS-2018/repo-docs/_filelist.txt) | 102 | wave2 扩量 | repo-docs 2 文件 |  | 克隆 |
| 562 | [GokulNC/Setting-Up-CARLA-Reinforcement-Learning](GokulNC_Setting-Up-CARLA-Reinforcement-Learning/deepwiki/INDEX.md) | 102 | wave2 扩量 | DW 24 页 |  | 克隆 |
| 563 | [abhisheksuran/Reinforcement_Learning](abhisheksuran_Reinforcement_Learning/repo-docs/_filelist.txt) | 102 | wave2 扩量 | repo-docs 1 文件 |  | 克隆 |
| 564 | [Lauqz/Drone-Swarm-RL-airsim-sb3](Lauqz_Drone-Swarm-RL-airsim-sb3/deepwiki/INDEX.md) | 101 | wave2 扩量 | DW 15 页 |  | 克隆 |
| 565 | [callmespring/RL-short-course](callmespring_RL-short-course/repo-docs/_filelist.txt) | 101 | wave2 扩量 | repo-docs 13 文件 |  | 克隆 |

## understand 图谱现状与待办（待用户裁决，未派工）

- **已有图谱 8 仓**：openai/baselines（561n）、DLR-RM/stable-baselines3（634n）、Farama-Foundation/Gymnasium（1153n）、openai/spinningup（278n）、vwxyzjn/cleanrl（487n）、OpenRLHF/OpenRLHF（395n）、NVIDIA/Isaac-GR00T（1018n）、pytorch/rl（2267n）。
- **半途 3 仓**（仓内有 `.understand-anything/intermediate/`、无终图；属其他线的在途/遗留批次，动手前先查对应台账）：ray-project/ray、verl-project/verl、huggingface/lerobot。
- **A 层无图谱 17 仓**（按「>10k 才 understand」口径的候选队列）：openai/gym、google/dopamine、carla-simulator/carla、labmlai/annotated_deep_learning_paper_implementations、dennybritz/reinforcement-learning、datawhalechina/easy-rl、MathFoundationRL/Book-Mathematical-Foundation-of-Reinforcement-Learning、ShangtongZhang/reinforcement-learning-an-introduction、thu-ml/tianshou、microsoft/AirSim、google-deepmind/mujoco、bulletphysics/bullet3、huggingface/open-r1、huggingface/trl、microsoft/agent-lightning、OpenPipe/ART、AI4Finance-Foundation/FinRL。
- B 层 135 仓：DeepWiki 132 + repo-docs 3（all-rl-algorithms / MO-Gymnasium / Deep-Reinforcement-Learning-Algorithms 未收录）；其中已有图谱 2（pytorch/rl 2267n、Isaac-GR00T 1018n），其余 133 无图谱——按「>1k 仅 DeepWiki」口径不进 understand 队列。
- 档位规模与耗时估算见 `rl/PROGRESS.md` 2026-12-07 节。

## 抓取坑钉版（本组实证）

1. **旧版 `dw_reconcile_dir.py` 只比文件名不比大小**——中断留下的 0 字节页（11-13 20:14 dw2 起跑约 1 分钟即断：3 个高星教程仓 61 个页文件全 0 字节、2 个状态文件为空；签名指向整机硬复位，wtmp 已轮转无法回证）会被判 `TRUE_100`。**工具已于 2026-12-07 加固**（0 字节页判 `ZERO_LEN`、非 ASCII 标题按编号回退且带 token 子集闸），旧版产物终判前仍先 `find -size 0`，命中即 `--refresh` 重抓。
2. **`read_wiki_structure` 可能返回空文本**（5 仓）：结构清单 0 页、全文却完整；按全文切页判 `全文`，勿当缺页重抓。
3. **`repodocs_one.sh` 的源路径是软链时不加尾斜杠 `find` 不下钻**（报 NO_DOCS 假象）；加尾斜杠又会使相对路径前缀剥不掉（落成绝对路径嵌套）——正解=`readlink -f` 取真路径再传。
4. 断点续跑 1.5 分钟跑完 418 行（10 并发，277 个未收录探测各约 2 秒）；冒烟先单发一仓验证通道再放全量。

## 变更记录

- 2026-11-13：建线；147 重点仓对账 + wave1/wave2 克隆 565 仓；DeepWiki 首轮 147 仓；20:13 发 dw2（418 wave2）后约 1 分钟中断（0 字节页签名，推断整机硬复位）。
- 2026-12-07：断点续跑 dw2（RL 418 行）；EXIT1 全层级对账 21 仓改判 TRUE_100；3 仓 0 字节页重抓；277 未收录仓 repo-docs 兜底；清 277 空壳目录；建本 README。
