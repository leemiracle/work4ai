# 讲透 unsloth（unslothai/unsloth）

LLM 高效微调库 understand 知识库。上游：Triton kernel + MoE grouped GEMM + 4bit/8bit 量化 + 打补丁式 HF 改造。

## 全链状态表

| 阶段 | 状态 | 产物 |
|---|---|---|
| 源码基线 | ✅ @4cb7229a（Grpo compile settings update #3927） | /usr-data/data2/repos/pytorch-landscape/repos/unsloth |
| 批分析 | ✅ 11/11 批（26 分片） | 700 节点 / 1505 边（12 处延迟 import 盲区全补） |
| merge | ✅ 零悬空 drop | assembled 700n/1505e 全量 |
| layers | ✅ 16 层全覆盖（700 节点零重复断言过） | 入口/registry/loader/基座/Llama/Qwen/其他架构/vision/trainer-RL/Triton 算子/MoE 引擎/reference 拷贝/tokenizer/save/tests |
| tour | ✅ 14 步 | 入口→注册表→加载→基类→子类树→死代码→MoE→引擎→三重拷贝→vision→tokenizer→RL→算子→save |
| finalize | ✅ validator 0 issues 0 warnings | knowledge-graph.json（700n/1505e/16L/14T）+ fingerprints 139 文件 |
| onboarding | ✅ 8 节 5745 字符（不计空格） 30 锚 | onboarding/ONBOARDING.md |
| explain | ✅ 6 篇（2096-2589 字符/篇，六节结构） | explain/01-06 |
| 锚终验 | ✅ 74 锚全部界内 0 坏（@4cb7229a 核实） | 本 README 记录 |

## 图谱位置

仓内 `/usr-data/data2/repos/pytorch-landscape/repos/unsloth/.understand-anything/knowledge-graph.json`
（700 节点/1505 边/16 层/14 步 tour；节点构成：477 function + 122 file + 84 class + 12 document + 4 config + 1 pipeline；边构成：contains/exports 各 561、imports 274、tested_by 61、inherits 28；fingerprints 139 文件基线支持增量更新）

## explain 索引

1. `explain/01-llama-FastLlamaModel基座.md` —— llama.py:2085 基类、九子类树、PeftModel 前向替换（:1517/:2112）
2. `explain/02-loader与registry-加载分发线.md` —— loader.py 双入口 + registry 六厂商注册（registry.py:31/:95）
3. `explain/03-moe-grouped_gemm引擎.md` —— GroupedGemm(:620) 三入口 + Qwen3MoeFusedGroupedGEMMBlock 三重拷贝现场
4. `explain/04-triton算子层.md` —— cross_entropy_loss 三段式样板 + RoPE/SwiGLU/LoRA 融合 kernel
5. `explain/05-trainer与RL线.md` —— UnslothTrainer + rl.py 模板生成类（:315/:362）+ 方法级替换表
6. `explain/06-save导出与tokenizer线.md` —— unsloth_save_model(:235) 导出矩阵 + tokenizer 双向修复链

## 源码级勘误（实证钉版）

1. **llama4.py = 纯注释死代码**（全文 16 行，:15-16 被注释的 patch_llama4 导入）；Llama4 支持未实现——但 grouped_gemm/reference/layers/llama4_moe.py（437 行）有完整 MoE 参考实现，错位遗留。
2. **Qwen3MoeFusedGroupedGEMMBlock 三重同名拷贝**：reference/layers/qwen3_moe.py:216（正本）+ reference/moe_block.py:29 + tests/moe_utils.py:360，三处都继承 qwen3_moe.py:50 基类；改名需三处同步。
3. **FastLlamaModel 实际 9 个直接子类**（mistral/gemma/gemma2/granite/cohere/falcon_h1/qwen2/qwen3 + loader.py:121 FastLanguageModel），任务书说的"8 子类"漏计了 loader 入口本身；qwen3_moe 是孙辈（:176 继承 FastQwen3Model）。
4. **save.py:2516/2520 文件中部延迟 import**（unsloth_zoo.saving_utils/llama_cpp）：全仓 12 处函数内延迟导入，静态扫描盲区已全补进图谱。
5. **pyproject exclude 不对称**：exclude 含 `kernels/moe*`——MoE 引擎不随 wheel 发布；版本号取 `unsloth.models._utils.__version__`（动态 attr）。
6. **loader.py:123 签名细节**：`use_gradient_checkpointing="unsloth"` 是字符串枚举非 bool（unsloth 自有检查点实现）；默认 `load_in_4bit=True`。
7. **rl.py 类是模板生成**（:315/:362 f-string）：UnslothGRPOConfig/UnslothGRPOTrainer 等类运行时生成，IDE/grep 找不到定义处。

## 常用入口

- 图谱导览：tour T01（import 链）→ T05（子类树）→ T08（MoE 引擎）→ T09（三重拷贝）→ T14（save 链）
- 上手文档：onboarding/ONBOARDING.md 第 8 节有配 tour 的学习路径
- 增量更新：改代码后重跑批分析→merge→finalize（fingerprints 基线 @4cb7229a）
