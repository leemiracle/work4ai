# 讲透 open-r1（huggingface/open-r1）

> R1 推理训练复现框架全链知识库。图谱+ONBOARDING+explain 6 篇，2026-11-18 收官。

## 状态表

| 阶段 | 状态 | 产物 |
|---|---|---|
| understand 图谱 | ✅ | 仓内 `.understand-anything/knowledge-graph.json`（184n/367e/13 层/14 步 tour，validator 0 issues/0 warnings，fingerprints 76 文件@1416fa0c） |
| ONBOARDING | ✅ | `onboarding/ONBOARDING.md`（5326 字符·不计空格口径，8 节 56 锚） |
| explain | ✅ 6 篇 | `explain/01-configs.md` · `02-grpo-rewards.md` · `03-sft-distill.md` · `04-sandbox.md` · `05-competitive-programming.md` · `06-slurm-data.md`（六节结构，行号锚全部源码核实，2000-3500 字符/篇·不计空格口径） |

## 仓库一句话

HuggingFace 对 DeepSeek-R1 的复现框架：三步计划（蒸馏→纯 RL→多阶段）落地为「配方 YAML（recipes/）+ 训练入口（src/open_r1/）+ 集群作业（slurm/）」三件可组合构件；GRPO 奖励走 math_verify + 多沙箱执行后端（E2B/Morph/Piston 自托管舰队）。

## 13 层地图

L1 工程根与 CI → L2 包基座与参数中心（configs.py）→ L3 训练入口与奖励引擎（sft/grpo/generate/rewards）→ L4 代码沙箱执行 → L5 竞赛评测子包 → L6 基准评测与上传 → L7 训练数据工程 → L8 训练·数据·评测 sbatch → L9 推理服务与沙箱路由 sbatch → L10 Piston 舰队运维 → L11 配方矩阵与并行配置（12 YAML）→ L12 文档 → L13 测试。

## 源码级勘误与怪味（写作期实证）

1. **`local` provider 无实现**：configs.py:312 的 code_provider choices 声明 `"local"`，但 code_providers.py 的 get_provider（:339-366）只实现 e2b/morph——选 local 直接 ValueError。
2. **`from git import Optional`**：compute_pass_rate.py:19 从 GitPython 侧通道导入 typing.Optional，setup.py 未声明 git 依赖，裸环境 ImportError。
3. **评测卡 GPU hack**：evaluation.py:79-83 非 30B+ 模型硬编码 num_gpus=2，注释自认 "Hack while cluster is full"。
4. **code_reward 判分粗糙**：rewards.py:552 TODO 自认内嵌 evaluate_code 只做 stdout 逐行字符串精确匹配，无正规 validator。
5. **configs.py:123 TODO**：GRPOConfig/SFTConfig 大段复制未抽 mixin，上游自知的重复债。
6. **router 模式失败语义不一致**：code_providers.py:104 路由模式失败 `append(None)`，直连模式统一回落 0.0——None 会混进奖励向量（compute_pass_rate.py:146 下游须做 torch.nan 替换兜底）。
7. **launch_filtering.sh 尾块 17200-17398**（:15）：非整 17400 收尾，反推过滤数据集实际 17399 行。

## 字数口径

本目录所有字数均为「不计空格总字符」口径（Gymnasium 轮钉版），行号锚密度高时纯汉字数会显著低于该值。
