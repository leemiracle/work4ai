# MiniMind 同类项目全景卡（P9）

> 一句话定位：把第三方贴文「七类同类项目」的说法逐条对本机证据核实，给每个项目写出带证据等级的画像与「怎么选」决策表，并在谱系图上钉住 MiniMind 的坐标——MiniMind 本体的源码级事实以已验收的 P8 卡为准，本卡不重算。

## 0. 头部：定位、口径、图例、对照表

**口径**（本卡全部结论只对以下口径负责）：

- **证据等级图例**（全卡统一，事实后括号标注）：
  - **A 源码级**：本地仓文件，锚 `仓短名/路径:行号`（打开核实，禁止凭记忆写行号）；读代码的行为判断注明「静态判断」。
  - **B 一手文档**：官方 README 或 HF card，锚 `目录短名/repo-docs/README.md:行号`；README 自述性能数字标「B（README 自述）」不升级实测。
  - **C 二手摘要**：DeepWiki 页（2026-11-26 抓取，100% 覆盖），锚 `目录短名/deepwiki/<页名>.md`；二手快照可能滞后，关键结论尽量 A/B 交叉。
  - **D 已核实元数据**：GitHub API 2026-11-26 的 stars/许可/状态（直接引用，不再联网）。
  - **E 未核实**：贴文原话且本机无料——标 ❓，不得升级成事实。
- **贴文**：`source-minimind-article-20261126.md` L105-185 是**待核实对象不是证据**；L9-104 本体说法已由 P8 核实，不重复。
- **P8 引用**：MiniMind 本体事实一律写「P8 §x 已核实」；不与 P8 矛盾，有矛盾明写。
- **stars 时点**：全部为 D 级（GitHub API，2026-11-26）。
- **GitHub slug 现状**（照实）：`HuggingFaceTB/SmolLM2`、`microsoft/phi-4`、`huggingface/smolvlm` 已 404（前两者只剩 HF card，SmolLM2 现归 `huggingface/smollm`）；`volcengine/verl` 已 301 迁 `verl-project/verl`；`microsoft/onnxruntime-genai` 404 官方去向未查明；`QwenLM/Qwen2.5-VL` slug 现指 Qwen3-VL（DW 快照 2.5 代、README 3 代，引用分开标）；TinyLlama 与 gemma_pytorch 已归档；MiniRBT 最近 push 2025-07-15；二郎神定位不到官方仓；TinyStories 无官方仓。

**目录短名 → 仓 → 本机证据形态对照表**（DW 页数以各 `deepwiki/INDEX.md` 实测为准；「本地仓」=可做 A 级锚的源码克隆，短名见第二张表）：

| 类 | 目录短名 | 仓（slug） | stars（D） | 许可（D） | 状态（D） | 本机证据 |
|---|---|---|---|---|---|---|
| 一 | karpathy__nanoGPT | karpathy/nanoGPT | 65,102 | MIT | 活跃 | DW 36 页 + README |
| 一 | karpathy__nanochat | karpathy/nanochat | 60,905 | MIT | 活跃 | DW 53 页 + README |
| 一 | karpathy__llm.c | karpathy/llm.c | 31,556 | MIT | 活跃 | DW 20 页 + README |
| 一 | karpathy__llama2.c | karpathy/llama2.c | 20,326 | MIT | 活跃 | DW 22 页 + README |
| 一 | karpathy__micrograd | karpathy/micrograd | 19,136 | MIT | 活跃 | DW 13 页 + README |
| 一 | karpathy__makemore | karpathy/makemore | 4,597 | MIT | 活跃 | DW 13 页 + README |
| 二 | DLLXW__baby-llama2-chinese | DLLXW/baby-llama2-chinese | 2,927 | MIT | 活跃 | DW 21 页 + README |
| 二 | charent__ChatLM-mini-Chinese | charent/ChatLM-mini-Chinese | 1,738 | Apache-2.0 | 活跃 | DW 18 页 + README |
| 二 | OpenBMB__MiniCPM | OpenBMB/MiniCPM | 11,924 | Apache-2.0 | 活跃 | DW 42 页 + README |
| 二 | —（iflytek/MiniRBT） | iflytek/MiniRBT | 307 | Apache-2.0 | push 2025-07-15 | **本机无原料** |
| 二 | —（二郎神/Erlangshen） | — | — | — | GitHub 搜索为空 | **无** |
| 三 | allenai__OLMo | allenai/OLMo | 6,752 | Apache-2.0 | 活跃 | DW 28 页 + 本地仓 |
| 三 | LLM360__amber-train | LLM360/amber-train | 179 | 未核实 | — | **仅 README**（DW 未收录） |
| 三 | multimodal-art-projection__MAP-NEO | multimodal-art-projection/MAP-NEO | 991 | API 未返回 | — | DW 10 页 + README |
| 三 | EleutherAI__pythia | EleutherAI/pythia | 3,009 | Apache-2.0 | 活跃 | DW 14 页 + README |
| 三 | HuggingFaceTB__SmolLM2 | HuggingFaceTB/SmolLM2（404；现 huggingface/smollm 3,966★ Apache-2.0） | — | — | slug 404 | HF card+smollm 的 DW 24 页/README/本地仓 |
| 三 | —（TinyStories） | —（论文 arXiv:2305.07759） | — | — | 无官方仓 | **无** |
| 四 | jzhang38__TinyLlama | jzhang38/TinyLlama | 8,999 | Apache-2.0 | 已归档 | DW 19 页 + README |
| 四 | facebookresearch__MobileLLM | facebookresearch/MobileLLM | 1,472 | NOASSERTION | — | DW 15 页 + README |
| 四 | QwenLM__Qwen3 | QwenLM/Qwen3 | 27,755 | API 未返回 | — | DW 21 页 + README |
| 四 | google__gemma_pytorch | google/gemma_pytorch | 5,707 | Apache-2.0（代码仓） | 已归档 | DW 19 页 + README |
| 四 | microsoft__phi-4 | microsoft/phi-4（404） | — | — | slug 404 | **仅 HF card**（phi-4） |
| 四 | meta-llama__llama | meta-llama/llama | 59,653 | NOASSERTION（community） | — | DW 14 页 + README |
| 四 | meta-llama__llama-models | meta-llama/llama-models | 7,732 | NOASSERTION | — | DW 17 页 + README |
| 五 | NVIDIA__Megatron-LM | NVIDIA/Megatron-LM | 18,509 | NOASSERTION | — | DW 80 页 + 本地仓 |
| 五 | —（DeepSpeed） | deepspeedai/DeepSpeed | 43,365 | Apache-2.0 | 活跃 | 本地仓 + 讲透宇宙 84 页 |
| 五 | —（FSDP，pytorch 模块） | pytorch/torch/distributed/fsdp | — | 随 pytorch | — | 本地仓 |
| 五 | —（torchtitan） | pytorch/torchtitan | 5,986 | BSD-3-Clause | 活跃 | 本地仓 + 讲透宇宙 70 页 |
| 五 | huggingface__picotron | huggingface/picotron | 2,350 | Apache-2.0 | — | DW 19 页 + 本地仓 |
| 五 | —（LitGPT） | Lightning-AI/litgpt | 13,768 | Apache-2.0 | 活跃 | 本地仓 + 讲透宇宙 34 页 |
| 五 | OpenRLHF__OpenRLHF | OpenRLHF/OpenRLHF | 10,183 | Apache-2.0 | — | DW 42 页 + README |
| 五 | —（verl） | verl-project/verl | 24,362 | Apache-2.0 | 活跃 | 本地仓 + 讲透宇宙 88 页 |
| 五 | THUDM__slime | THUDM/slime | 8,877 | Apache-2.0 | — | DW 86 页 + 本地仓 |
| 五 | huggingface__trl | huggingface/trl | 19,837 | Apache-2.0 | — | DW 57 页 + 本地仓 |
| 五 | hiyouga__LLaMA-Factory | hiyouga/LlamaFactory | 76,293 | Apache-2.0 | — | DW 53 页 + README |
| 五 | —（unsloth） | unslothai/unsloth | 80,289 | Apache-2.0 | — | 本地仓 + 讲透宇宙 81 页 |
| 六 | ggml-org__llama.cpp | ggml-org/llama.cpp | 136,339 | MIT | — | DW 53 页 + 本地仓 |
| 六 | ollama__ollama | ollama/ollama | 188,191 | MIT | — | DW 61 页 + 本地仓 |
| 六 | —（vLLM） | vllm-project/vllm | 97,623 | Apache-2.0 | 活跃 | 本地仓 + 讲透宇宙 74 页 |
| 六 | —（SGLang） | sgl-project/sglang | 39,092 | Apache-2.0 | 活跃 | 本地仓 + 讲透宇宙 110 页 |
| 六 | —（MLC-LLM） | mlc-ai/mlc-llm | 23,484 | Apache-2.0 | 活跃 | 本地仓 + 讲透宇宙 28 页 |
| 六 | microsoft__onnxruntime-genai | microsoft/onnxruntime-genai（404） | — | — | slug 404 | 仅 DW 36 页 + 讲透onnxruntime 72 页 |
| 六 | pytorch__executorch | pytorch/executorch | 5,198 | NOASSERTION | — | DW 49 页 + 本地仓 |
| 六 | lmstudio-ai__lms | lmstudio-ai/lms | 5,447 | MIT | — | DW 29 页 + README |
| 七 | —（minimind-v/-o） | jingyaogong/minimind{,-v,-o} | 71,389 / 8,901 / 2,788 | Apache-2.0 | 活跃 | P8 卡 + 讲透minimind DW 53 页 |
| 七 | huggingface__nanoVLM | huggingface/nanoVLM | 5,085 | Apache-2.0 | — | DW 23 页 + 本地仓 |
| 七 | huggingface__smolvlm | huggingface/smolvlm（404） | — | — | slug 404 | **仅 HF card**（SmolVLM-256M-Instruct） |
| 七 | vikhyat__moondream | m87-labs/moondream（原 vikhyat） | 10,175 | Apache-2.0 | — | DW 24 页 + README |
| 七 | OpenBMB__MiniCPM-V | OpenBMB/MiniCPM-V | 27,204 | Apache-2.0 | — | DW 27 页 + README |
| 七 | QwenLM__Qwen2.5-VL | QwenLM/Qwen2.5-VL（slug 现指 Qwen3-VL） | 20,264 | Apache-2.0 | — | DW 33 页（2.5 代）+README（3 代） |
| 七 | —（CLIP） | openai/CLIP | — | — | — | 本地仓（无 DW） |
| 七 | —（SigLIP） | — | — | — | — | **无** |

**本地源码仓短名表**（A 级锚短名；全部只读，禁整仓递归扫描）：

| 短名 | 仓根 |
|---|---|
| OLMo | /usr-data/data2/repos/agent-repos/allenai/OLMo |
| nanoVLM | /usr-data/data2/repos/agent-repos/huggingface/nanoVLM |
| smollm | /usr-data/data2/repos/agent-repos/huggingface/smollm |
| Megatron-LM | /data/usershare/ai/Megatron-LM |
| torchtitan | /usr-data/data2/repos/torchtitan |
| picotron | /usr-data/data2/repos/agent-repos/huggingface/picotron（+picotron_tutorial） |
| litgpt | /usr-data/data2/repos/pytorch-landscape/repos/litgpt |
| slime | /usr-data/data2/repos/ai-labs/slime |
| trl | /usr-data/data2/repos/agent-repos/huggingface/trl |
| llama.cpp | /data/usershare/ai/llama.cpp |
| ollama | /data/usershare/ai/ollama |
| executorch | /usr-data/data2/repos/compiler-projects/pytorch_executorch |
| DeepSpeed | /usr-data/data2/repos/pytorch-landscape/repos/DeepSpeed |
| unsloth | /usr-data/data2/repos/pytorch-landscape/repos/unsloth |
| verl | /usr-data/data2/repos/verl |
| vllm | /usr-data/data2/repos/pytorch-landscape/repos/vllm |
| sglang | /usr-data/data2/repos/pytorch-landscape/repos/sglang |
| mlc-llm | /data/usershare/ai/mlc-llm |
| FSDP | …/pytorch-landscape/repos/pytorch/torch/distributed/fsdp/ |
| minimind 三仓 | …/agent-repos/jingyaogong/minimind{,-v,-o}（仅核对 P8 事实定点打开） |

DeepWiki 抓取日统一为 2026-11-26；讲透宇宙旧 DW 快照（DeepSpeed 84/torchtitan 70/litgpt 34/unsloth 81/verl 88/MLC-LLM 28/SGLang 110/vLLM 74/onnxruntime 72 页）为他日旧产物，交叉以 panorama 新抓为准，版本差正文标注。

## 1. 谱系总图

### 1.1 图

```mermaid
graph TB
    subgraph M["上方：多模态扩展（第五类）"]
        MMV["MiniMind-V / MiniMind-O<br/>（SigLIP2 冻结塔 + MiniMind 主干）"]
        NV["nanoVLM / SmolVLM<br/>（SigLIP + SmolLM2-135M）"]
        CPV["MiniCPM-V 4.7 / Moondream / Qwen3-VL"]
        CLIP["CLIP / SigLIP（视觉塔公共积木）"]
    end
    subgraph L["上游：极简教学型（第一类）"]
        NG["nanoGPT（pretrain 一段）"]
        NC["nanochat（全流水线单旋钮）"]
        KP["llm.c / llama2.c / micrograd / makemore"]
    end
    subgraph C["平行：中文从零训练（第二类）"]
        BL["baby-llama2-chinese / ChatLM-mini"]
        MCPM["MiniCPM（产品级权重）"]
        MM["★ MiniMind"]
    end
    subgraph O["下游：完全开放预训练（第三类）"]
        OLMo["OLMo 2 / LLM360 Amber / MAP-Neo"]
        PY["Pythia / SmolLM2"]
    end
    subgraph W["更下游：只开权重的工业小模型（第四类）"]
        TL["TinyLlama / MobileLLM / Qwen3<br/>/ Gemma / Phi-4 / Llama 3.2"]
    end
    subgraph F["左侧：训练框架（第六类）"]
        DIST["Megatron-LM / DeepSpeed / FSDP / torchtitan / picotron"]
        RLF["verl / slime / OpenRLHF / TRL / LitGPT / LLaMA-Factory / Unsloth"]
    end
    subgraph I["右侧：推理部署（第七类）"]
        GGUF["llama.cpp / Ollama"]
        SRV["vLLM / SGLang"]
        EDGE["MLC-LLM / ORT-GenAI / ExecuTorch / LM Studio"]
    end
    NG -->|"全链路扩展+中文"| MM
    NC -->|"同格竞品"| MM
    BL -->|"同类相亲"| MM
    OLMo -->|"开放四件套对照"| MM
    TL -->|"结构对齐 Qwen3 / 深窄结论 MobileLLM"| MM
    F <-.->|"MiniMind 刻意零框架"| MM
    MM -->|"GGUF 导出"| GGUF
    MM -->|"rollout_engine 引 SGLang"| SRV
    MM -->|"扩展仓"| MMV
    CLIP -.->|"视觉塔被复用"| NV
    CLIP -.->|"视觉塔被复用"| MMV
```

### 1.2 MiniMind 的坐标（全部引 P8 已核实事实）

MiniMind 一仓横跨**三类半**：**第一类**（trainer/ 零框架手写，import 面 4 件，P8 §4）——离 nanochat 最近（同为全流水线一仓），多中文语料与后训练四脚本（P8 §6）；**第二类**（核心同类，第 3 节）——比两同伴多 tokenizer 自训、RL、Agentic、多模态扩展与 26M-198M 谱系（P8 §1）；**第五类顶部**（minimind-v/-o，P8 §10）。**不在**第三/四类（数据配方与中间 ckpt 未滚动开放、非工业量产）；与第六类**刻意对立**（训练零框架），与第七类**唯一主动集成**（rollout_engine 双引擎 Torch+SGLang，P8 §5）。最远坐标 Qwen3：结构对齐对象（P8 §1），tokens 量级差约六个数量级。

### 1.3 七类总表

「开放程度」四项＝权重 / 数据 / 代码 / 训练日志，各记 开放·部分·闭；「最高证据等级」指本卡对该仓实际用到的最高级。

| 项目 | 一句话定位 | 规模（等级） | 许可（D） | 开放程度 | 与 MiniMind 的关系 | 最高证据 |
|---|---|---|---|---|---|---|
| nanoGPT | 第一个训练脚本原型 | 124M-1.5B（B） | MIT | 部分·闭·开放·部分 | pretrain 段前身 | B |
| nanochat | 单 --depth 旋钮全流水线 | ~1.5h/$48（B 自述） | MIT | 开放·部分·开放·开放 | 第一类同格竞品 | B |
| llm.c / llama2.c | 纯 C/CUDA 训练·单文件推理 | 76M（B） | MIT | 部分·闭·开放·闭 | 底层算子与「模型即文件」 | B |
| micrograd / makemore | 反传与字符级起点 | ~1000 行级（B） | MIT | 闭·闭·开放·闭 | 零起点前置课 | B |
| baby-llama2-chinese | 4×3090 中文 pretrain+SFT | 0.2B 弱（B） | MIT | 开放·部分·开放·闭 | 最直接同类（贴文❌×2） | B |
| ChatLM-mini-Chinese | 0.2B 中文对话从零 | 0.2B（B） | Apache-2.0 | 开放·部分·开放·闭 | 直接同类 | B |
| MiniCPM | 端侧口碑产品级权重 | 1B-4B 系（B） | Apache-2.0 | 开放·闭·闭·闭 | 第二类的产品端 | B |
| ★ MiniMind | 中文全链路教学型 | 26M-198M 谱系（P8） | Apache-2.0 | 开放·开放·开放·部分 | 本体（P8 §0-1） | A |
| OLMo 2 | 全四件套开放预训练 | 1B-32B，4T/5T（A） | Apache-2.0 | 开放·开放·开放·开放 | 开放程度对照上限 | A |
| LLM360 Amber | 最早全开放实践 | 7B（B） | 未核实 | 开放·开放·开放·开放 | 同上 | B |
| MAP-Neo | 中英双语全开放 | 7B，4.5T tokens（B） | MIT（DW 述） | 开放·开放·开放·开放 | 同上 | B |
| Pythia | 训练演化研究 ckpt 族 | 70M-12B×154（B） | Apache-2.0 | 开放·开放·开放·部分 | 「研究训练过程」极值 | B |
| SmolLM2 | 可复现小模型基线 | 135M/360M/1.7B，11T（B） | Apache-2.0 | 开放·开放·开放·部分 | 小模型多模态公共积木 | B |
| TinyLlama | 1.1B/3T 经典基线（归档） | 1.1B，3T（B） | Apache-2.0 | 开放·部分·开放·开放 | 中间 ckpt 反例 | B |
| MobileLLM | 「深窄优于宽浅」出处 | 125M-1.5B（B） | FAIR NC（B 原话） | 开放·闭·开放·闭 | 论文结论反哺 MiniMind | B |
| Qwen3 | 0.6B 起 dense+MoE 全家 | 0.6B-235B-A22B（B） | API 未返回 | 开放·闭·开放·闭 | MiniMind 结构对齐对象 | B |
| Gemma（gemma_pytorch） | PyTorch 实现仓（已归档） | 变体最小 1B（B） | 代码 Apache-2.0（D） | 开放·闭·开放·闭 | 贴文 270M 无据 ⚠️ | B |
| phi-4 | 合成数据高质路线 | 14B（B） | MIT（card） | 开放·部分·闭·闭 | 数据质量路线样本 | B |
| Llama 3.2 | 端侧权重+community license | 1B/3B，128K（B） | NOASSERTION | 开放·闭·闭·闭 | 「上游原料」主体错位 | B |
| Megatron-LM | 重工业并行库 | 五维并行 0.19.0（A） | NVIDIA 自定义（A） | 开放·闭·开放·闭 | 反面对照 | A |
| DeepSpeed | ZeRO 显存优化 | 系统库（A） | Apache-2.0 | 开放·闭·开放·闭 | 手写梯度累积的自动化版 | A |
| FSDP | PyTorch 内置分片 DP | 模块（A） | 随 pytorch | 开放·闭·开放·闭 | 数据并行分片变体 | A |
| torchtitan | PyTorch 原生可读并行平台 | 全家模型（A） | BSD-3-Clause | 开放·闭·开放·部分 | 「Megatron 可读版」 | A |
| picotron | 4D 并行分步教学 | 每文件<300 行（A） | Apache-2.0 | 开放·闭·开放·闭 | MiniMind 学并行的下一站 | A |
| LitGPT | 20+ 模型 pretrain-to-deploy 配方 | 配方库（A） | Apache-2.0 | 开放·部分·开放·闭 | 中间档工业教学 | A |
| verl | 字节系 RL 平台族 | 平台+6 子项目（A） | Apache-2.0 | 开放·闭·开放·部分 | Agentic RL 对照 | A |
| slime | GLM 线官方 RL 框架 | Megatron×SGLang（A） | Apache-2.0 | 开放·闭·开放·部分 | 权重同步问题的工业解 | A |
| OpenRLHF | Ray+vLLM RLHF | 框架（B） | Apache-2.0 | 开放·闭·开放·部分 | RL 对照 | B |
| TRL | HF 后训练综合库 | Trainer 家族（A） | Apache-2.0 | 开放·闭·开放·部分 | DPO/GRPO 的库化版 | A |
| LLaMA-Factory | 100+ 模型零代码微调 | 平台（B） | Apache-2.0 | 开放·闭·开放·闭 | 覆盖面极值 | B |
| Unsloth | 2x 快 70% 省显存微调 | 加速器（A） | Apache-2.0 | 开放·闭·部分·闭 | 加速器非对立竞品 | A |
| llama.cpp | GGUF 端侧事实标准 | C/C++ 推理（A） | MIT | 开放·闭·开放·闭 | GGUF 导出终点 | A |
| Ollama | 一行命令门槛最低 | 桌面服务（A） | MIT | 开放·闭·部分·闭 | 部署入口 | A |
| vLLM | PagedAttention 重调度 | 服务引擎（A） | Apache-2.0 | 开放·闭·开放·闭 | 贴文对仗前件 | A |
| SGLang | RadixAttention 多轮+结构化 | 服务引擎（A） | Apache-2.0 | 开放·闭·开放·闭 | MiniMind rollout 引擎 | A |
| MLC / ORT-GenAI / ExecuTorch | 端侧三路线 | 引擎栈（A/A/C） | 各异 | 开放·闭·开放·闭 | 端侧落地通道 | A/C |
| LM Studio（lms） | 桌面封装（本体闭源） | CLI 配套（B） | MIT | 闭·闭·部分·闭 | 图形界面入口 | B |
| MiniMind-V / -O | 视觉与 Omni 扩展 | 65M/115M 级（P8） | Apache-2.0 | 开放·开放·开放·部分 | 第五类自家代表 | A（P8） |
| nanoVLM / SmolVLM | 教学 VLM/最小商用 VLM | 222M-256M（A/B） | Apache-2.0 | 开放·开放·开放·部分 | 与 MiniMind-V 同配方 | A/B |
| Moondream / MiniCPM-V / Qwen3-VL | 端侧到 MoE 多模态 | 0.5B-35B-A3B（B） | 各异 | 开放·闭·部分·闭 | 落地权重 | B |

### 1.4 贴文未列、但本机有整份 DeepWiki 的同类（一句话点名，C 级快照）

训练框架侧贴文漏掉的量级：**NeMo**（DW 25 页 @2026-10-21）——NVIDIA 全栈工具箱（ASR/NLP/LLM/TTS/多模态），与 Megatron 同厂不同层（平台 vs 构件库）；**AReaL**（DW 44 页）——清华×蚂蚁的全异步 RL 基础设施，解耦生成与训练、面向 1000+ GPU；**TTRL**（DW 26 页）——Test-Time RL，无真值奖励，建在 verl 之上；**RLinf**（DW 52 页）——面向 Embodied/Agentic 的 RL 基础设施；**accelerate**（DW 65 页，另有本地仓 A 级）——HF 分布式抽象层「最少改动跑多卡」，正是 MiniMind 刻意绕开的最轻框架。推理侧 **LMCache**（DW 78 页，本地仓 A 级）——KV cache 存储管理层，serving 与存储间的新分层。verl 系三件：**verl-tool**（DW 51 页）训工具使用 agent；**verl-omni**（DW 35 页）扩散+全模态 RL；**uni-agent**（DW 34 页）把 ReAct/Claude Code 等 harness 桥接进 verl——正是 6.4 节生态分叉的实体。这九仓共同说明：贴文七类是 2025 年版图，2026 年增量几乎全在「异步 RL×agent×多模态」交叉带。

## 2. 第一类 极简教学型（Karpathy 系）

六仓全部出自 Karpathy 个人（D 级：owner 均为 karpathy）。共性判断先行：贴文 L111「几乎不断更新迭代」——对旗舰 nanoGPT **已不成立**：README 2025-11 起声明「nanoGPT (this repo) is now very old and deprecated but I will leave it up for posterity」并导流 nanochat（karpathy__nanoGPT/repo-docs/README.md:9，B）；迭代焦点已迁 nanochat（2026 年 1-3 月 speedrun 排行榜更新，README:14-23，B）。

### 2.1 nanoGPT——「~300 行训练循环 + ~300 行模型」的 GPT-2 复现

- **定位**：`train.py` 约 300 行训练循环 + `model.py` 约 300 行 GPT 定义，可选加载 GPT-2 官方权重（karpathy__nanoGPT/repo-docs/README.md:13，B）。
- **参数量与复现目标**：复现 GPT-2 124M on OpenWebText，8×A100 约 4 天训到 val loss ~2.85（README:13,115-121，B README 自述）；基线表覆盖 124M/350M/774M/1558M 全家族（README:149-154，B）。最小入口 shakespeare_char：A100 约 3 分钟（README:51，B）。
- **依赖面**：torch/numpy/transformers/datasets/tiktoken/wandb/tqdm 七件（README:22,25-33，B）——「极简」指代码结构不是零依赖。
- **教什么**：预训练循环本体（DDP、混合精度、torch.compile 250→135ms/iter 实测记录，README:209，B）与「复现已知开放基线」方法论（含 OWT/WebText domain gap 诚实讨论，README:156，B）。
- **不教什么**：tokenizer 训练（直接用 GPT-2 BPE，README:31，B）、对话/SFT/RL/评测。**与 MiniMind 的关系**：P8 §1 已核实 MiniMind 覆盖 tokenizer→Agentic 全链路，nanoGPT 只相当于 pretrain 一段；但它是英文生态「第一个训练脚本」原型，MiniMind trainer/ 骨架与其同构（P8 §4）。

### 2.2 nanochat——「一个 --depth 旋钮」的全流水线（本类现役旗舰）

- **流水线范围**：tokenization、pretraining、SFT、evaluation、inference 五段在 README:6 明说（B），RL 由文件结构补齐——`scripts/chat_rl.py` 与 `tok_train.py / base_train.py / chat_sft.py / chat_eval.py / chat_cli.py / infer_bench.py` 全在仓内（README:172-181，B）。贴文 L114「全塞进一个仓库」**成立**（B）。
- **「只有一个 --depth 旋钮」**：README:6 原话「one single complexity dial: `--depth`」，README:108：这个整数自动决定宽度、头数、学习率、训练时长等全部超参，按 compute-optimal 出厂（B）。对「配置爆炸」的刻意反设计——README:201「no giant configuration objects, model factories, or if-then-else monsters」（B）。
- **speedrun 时长/成本口径（重点核实）**：8×H100（README:48，B）；README:54「~1.5 hours to run」，排行榜 2026-03-14 纪录 1.65 小时（README:22-23，B）。**成本**：README:24 算术——节点 ~$24/hr、2 小时 ~$48、spot ~$15（B 自述）；「~$100」出自 speedrun.sh 注释（README:171）与 2026-02 guide 标题（README:139，B）。**判定**：贴文 L114「约 4 小时、约 100 美元」都是过时/粗口径——时长与现行 ~1.5h 不符，成本把 $48 粗化成 $100。全部 B 自述，本机无实测。
- **不教什么**：系统级并行（单节点，README:6，B）、中文语料；Agentic 深度不及 train_agent.py（execution.py 是推理侧工具沙盒，README:161，B——静态判断：推理期工具非 RL 训练环境）。**与 MiniMind 的关系**：同为单人手写全链路，nanochat 面向 $48 英文 GPT-2 级（≈MiniMind 3 元的 100 倍，均为 README 自述），MiniMind 面向 3 元中文 64M——前者赌配方最优，后者赌链路完整。

### 2.3 llm.c——把 GPT-2 训练搬到纯 C/CUDA

- **依赖面（贴文 L115 核实）**：README:3 开篇「pure C/CUDA with no need for 245MB of PyTorch」，主实现 `train_gpt2.cu`，另有 ~1,000 行 CPU 参考实现 `train_gpt2.c`（B）。**成立，带一个 nuance**：仓内附带 PyTorch 参考实现 `train_gpt2.py` 仅作单元测试数值对拍（README:98-105，B）——对照组而非运行时依赖。
- **教什么**：手写算子层（layernorm 教程、cuDNN Flash Attention 开关，README:112-120，B）、fp32/bf16 多精度、C 与 PyTorch 数值一致性验证。声称比 PyTorch Nightly 快约 7%（README:3，B 自述，未实测）。
- **不教什么**：对话、后训练；token 仍用 GPT-2 tokenizer .bin 流（README:94，B）。

### 2.4 llama2.c——「模型就是一个文件」

- **文件形态（贴文 L116 核实）**：PyTorch 训练 + **约 700 行纯 C 文件 `run.c` 推理**，零依赖、硬编码 Llama 2 架构（README:9,13，B）；checkpoint 单个 .bin（stories15M/42M，TinyStories 数据，README:31-49，B）。**成立**。
- 边界：fp32-only，>7B 不实用；13B+ 指针溢出未修（README:11,76，B 自述）。README:13 自认是 llama.cpp 的「极简化回应」（B）——直接连到第六类。
- **与 MiniMind 的关系**：P8 §9 已核实 MiniMind 权重走 GGUF 进 llama.cpp；llama2.c「单文件权重」与 MiniMind 的 pretrain_*.pth 同属「交付物即文件」美学，一为推理端教学一为训练端教学。

### 2.5 micrograd 与 makemore——零起点层

- **micrograd**：~100 行标量级 autograd 引擎 + ~50 行类 PyTorch NN 库（README:6，B）；测试需装 PyTorch 当参考（README:65，B）。README:47 指向 2026-02 的 microgpt gist——纯 Python 零依赖训 GPT-2 级 transformer（B）。贴文 L117 成立（B）。
- **makemore**：字符级自回归 LM，bigram/MLP/CNN(WaveNet)/RNN/LSTM/GRU/Transformer 七种实现对照（README:4-16，B）；默认 200K 参数，MacBook Air 可训（README:38，B）。**唯一依赖 PyTorch**（README:6，B）。
- **教什么**：最小语言模型到七种架构的演进史；**不教**：规模化、对话。

本类六仓许可全部 MIT（D）。

## 3. 第二类 中文从零训练

这一类是 MiniMind 最直接的同类（贴文 L120 的说法成立——P8 §8 已核实 MiniMind README 同伴对比正是拿这两个仓当对照组：A=minimind-3、B=minimind-3-moe、C=baby-llama2(0.2B)、D=ChatLM-mini(0.2B)，LLM 裁判排名 B 68/D 62/A 61/C 21）。

### 3.1 baby-llama2-chinese——「4×3090 极限」的中文 Llama2 复现

- **定位**：小参数量中文 Llama2 仓库，「预训练、SFT指令微调、**奖励模型以及强化学习（待做）**」（DLLXW__baby-llama2-chinese/repo-docs/README.md:6，B）——RL 至最新更新（2026-08-13）仍是待做。
- **数据与参数**：预训练语料 634 亿 tokens / 118GB，来源 Wiki 百科+C4_zh+悟道+医学（README:19,76-84，B）；模型 92M/218M 两档（README:191-196，B）；tokenizer 借 ChatGLM2-6B（词表 64793，README:70-72，B）。
- **硬件口径**：官方示例 `torchrun --nproc_per_node=4`，作者自述「4 张 3090……已经是本人预训练的极限」（README:86，B）。**贴文 L122「24G 单卡」与 README 不符**——每张 3090 确为 24GB，但全部口径是多卡；README 无总成本/时长数字。
- **贴文 L122 后半句「后续还补了 LoRA 与 LongBench 评估」：❌ 与本机证据不符**。SFT 明确选 Full Fine-tuning（README:143）、更新公告无 LoRA；评估自认「目前没有在标准测试集上验证SFT模型效果」（README:248）；DeepWiki 21 页 grep LoRA/LongBench **零命中**（C）。两级证据均无此二项。
- 「能得到流畅中文问答」也要打折：README 自带样例多个输出为空串或答非所问（README:258-289，B 自呈）。
- **反向亮点**：数据清洗代码在仓内（MinHash/SimHash 去重带耗时表，README:66,94-112，B）——**这点比 MiniMind 透明**（P8 §3：MiniMind 清洗只有 README 文字，仓内零清洗代码）。

### 3.2 ChatLM-mini-Chinese——T5 编码解码路线的 0.2B

- **0.2B 口径核实**：「模型参数只有 0.2B（算共享权重约 210M）」（charent__ChatLM-mini-Chinese/repo-docs/README.md:13,110，B），贴文 L123 ✅。
- **架构（贴文未提的关键差异）**：T5 encoder-decoder（Text-to-Text），12+12 层改为 10+10（README:104-108，B）——**不是 decoder-only**；词表 29298 仅中英（README:110，B）。
- **技术栈**：HF 框架系（transformers/accelerate/trl/peft，README:17，B），自实现 trainer；RLHF 走 DPO+peft LoRA（README:29-31，B）。
- **硬件与时长**：预训练 A5000(24GB)×2 约 8 天；SFT/DPO 在 4060 Ti 16GB 单卡，SFT 2 天、DPO 3 小时（README:113-137，B 自述）；最低 4GB 显存可预训练（README:13，B）。
- **数据透明度（本类最高）**：「开源所有数据清洗……数据集构造、数据集加载优化等流程」（README:20，B），1023 万条对话逐源列清洗前后量（README:90-100，B）——同样比 MiniMind 透明。
- baby-llama2 README:302 反向引用本仓数据清洗（B）——互认的同类。

### 3.3 MiniCPM——产品级端侧权重

- **贴文 L124「1B～4B 系列」口径含糊**：当前主线是 MiniCPM5-1B（2026-05）与 MiniCPM5-2B（2026-09），自称 2B 级开源 SOTA（OpenBMB__MiniCPM/repo-docs/README.md:26,35-36，B）；历代还有 3-4B、4-8B、2B/1B/MoE-8x2B（README:45-48,103-149，B）。历史跨度实为 1B～8B，「1B～4B」既非当前档也非全集（⚠️）。「端侧口碑很好」是外部事实不可核（❓）。
- **「产品级权重」成立且已部分数据开放**：权重全家族 HF+ModelScope 双发（BF16/GGUF/MLX/GPTQ，README:73-149，B），Apache-2.0（README:1345，B）；并放出 UltraData 家族训练数据（预训练集预览、50 万条 agent SFT、8 万+ RL 样本，README:32，B）——不再纯「只给权重」，但训练代码/日志仍不开。
- 与 MiniMind 的关系：MiniMind「过程全开、结果玩具」，MiniCPM「结果产品、过程不开（数据开预览）」——同一生态位的两极。

### 3.4 MiniRBT 与二郎神——编码器支线（本机无料）

贴文 L125：「另有一条支线是中文轻量预训练模型（如华为 MiniRBT、二郎神等 BERT 系小模型），但它们走的是编码器路线，不做对话生成」。**本机对两仓零原料**（D 级元数据：MiniRBT 307★ Apache-2.0、push 2025-07-15；二郎神定位不到官方仓）——「华为出品、BERT 系、编码器路线」的定性**无法核实 ❓**；仅架构学方向（编码器不做生成）可信。L126 的分流判断是选型建议，逻辑自洽，不作为事实条目判。

### 3.5 三列对照：baby-llama2 / ChatLM-mini / MiniMind

| 维度 | baby-llama2-chinese | ChatLM-mini-Chinese | MiniMind（P8 已核实） |
|---|---|---|---|
| 架构 | Llama2 decoder-only，12 层 1024 维（218M 档）（B README:194） | T5 encoder-decoder 10+10 层（B README:108） | decoder-only，Qwen3 风格 8 层 768（P8 §1） |
| 数据规模 | 预训练 634 亿 tokens/118G；SFT alpaca-zh 5 万+bell 100 万（B README:19,84,152-153） | 全链 1023 万条对话；清洗代码全开源（B README:20,100） | pretrain 10GB(mini 1.2G)+SFT 14GB(mini 1.6G)；清洗代码不在仓（P8 §3） |
| 参数 | 92M / 218M（B README:191-196） | 0.2B（约 210M 计共享）（B README:13） | 主线 64M；家族 26M~198M-A64M（P8 §1） |
| 硬件/成本口径 | 4×3090，无总成本时长数字（B README:86） | A5000×2 预训练 8 天+4060Ti SFT 2 天+DPO 3h，无成本折算（B README:113-137） | 单 3090、mini 全链 2.31h/3.0 元（P8 §1，README:664-667） |
| 训练阶段覆盖 | pretrain+SFT；RM/RL 待做（B README:6） | 清洗+tokenizer+pretrain+SFT+DPO（B README:11） | tokenizer→pretrain→SFT→蒸馏→LoRA→DPO/PPO/GRPO/CISPO→Agentic RL（P8 §4-7） |
| 词表 | 64793（借 ChatGLM2）（B README:72） | 29298（自训）（B README:110） | 6400（自训，BPE+ByteLevel）（P8 §3） |
| 许可 | MIT（D） | Apache-2.0（D） | Apache-2.0（P8 §0） |
| 与 MiniMind 互评 | MiniMind README 同伴对比 C 组 21 分垫底（P8 §8 引 MiniMind README:1553-1558） | 同伴对比 D 组 62 分第二（P8 §8 同） | 自评 61 分第三（LLM-as-judge 口径，P8 §8） |

一句话：**MiniMind 用最小模型（64M）换最长链路，两同伴用 0.2B 换更早年代与更短链路**；ChatLM 的清洗透明度是三者唯一全覆盖。

## 4. 第三类 完全开放预训练

「开放四件套」（权重/数据/代码/训练日志与中间 checkpoint）逐仓核实。先给一个反贴文的框架性结论：贴文 L129 说这一类「比 MiniMind 更接近工业现场」——属实，六仓里有四仓的开放面覆盖到数据+代码+checkpoint+日志全链。

### 4.1 OLMo（Ai2）——开放四件套最全的一线研究基线（A 级证据）

本机有本地仓，可给源码级锚：

- **版本现状（贴文未提）**：OLMo/README.md:25 官方 NOTICE——本仓「out of date ... no longer active」，最新迁 allenai/OLMo-core（A）。D 级 stars 6,752 指本体仓。
- **规模（贴文 L131 核实：⚠️）**：README 官方表 **1B/7B/13B/32B 四档**（OLMo/README.md:43-47，A），贴文漏 1B/32B；tokens 分档不同——**1B=4T、7B=4T、13B=5T**（README:99,103，A）。「7B 训练 5T」张冠李戴。
- **四件套核实**：权重（每档 Base/SFT/Instruct 全家桶，README:43-47，A）·数据（两阶段 OLMo-mix-1124→Dolmino-mix-1124，README:33-37，A；逐样本 provenance.csv.gz 在 configs/official-1124/，A）·代码（训练配置 yaml 全套，README:105-107，A）·**日志=逐模型 WandB 链接**（README:105，A）+**每 1000 步一个 checkpoint**（README:39-40，A）。
- **OLMES**：评测体系在 allenai/olmes 独立仓（README:194，A）——贴文 ✅。
- **配方亮点**：7B Stage 2 是三种数据顺序种子各训 50B tokens 再「soup」平均；13B 是 3×100B+1×300B 再 soup（README:123-144，A）——比参数量更有复现价值的细节。
- 与 MiniMind 的关系：MiniMind 客观评测用 lm-eval 七件套（P8 §12 D11）；OLMES 是这类基准的研究级标准化版。MiniMind「能跑完」，OLMo「能复现」。

### 4.2 LLM360 / Amber——「完全开放」的早期宣言（仅 README，B 级）

- Amber 是 LLM360 家族第一个模型，7B LLaMA 架构（总参 6.7B），英文，Apache-2.0（LLM360__amber-train/repo-docs/README.md:33-37,77，B）。
- **四件套**：权重+全部中间 checkpoint（revision 可选 ckpt_356，README:50-51，B）·数据（AmberDatasets 全处理语料 HF 开放，README:14,42）·代码（amber-train+amber-data-prep+Analysis360 三仓，README:39-42）·日志（loss/ARC/HellaSwag/MMLU 全程曲线随 README 交付，README:86-99）。DataMix 逐子集 tokens 总 1259.13B（README:62-72，B）。
- 贴文 L132 ✅（B）；「最早之一」有旁证——Pythia README 自述启发了 Amber、OLMo（EleutherAI__pythia/repo-docs/README.md:10，B），Pythia 在前。
- 本机证据形态最薄的第三类仓：无 DW、无源码仓，179★（D）。引用须全带 B 级。

### 4.3 MAP-Neo——中英双语 4.5T 的完全开放（B 级）

- 「fully open-sourced LLM：预训练数据+Matrix 数据处理管线+预训练脚本+对齐代码」；从零在 **4.5T 中英 tokens** 上训练、对标 LLaMA2 7B（multimodal-art-projection__MAP-NEO/repo-docs/README.md:4，B）。贴文 7B 与 4.5T ✅。
- 四件套：权重（Base/Instruct/SFT/intermediate/decay 五系全放，README:57-61，B）·数据·代码齐；**日志缺**——README 未给 wandb/tensorboard 链接，贴文 L133「完整训练日志」只能落到中间检查点（README:4,51，B）⚠️。
- 代码仓 MIT（README:34,68，B）——与模型许可可能分离，商用见其 License 节。本类唯一中英双语仓。

### 4.4 Pythia（EleutherAI）——给「能力演化研究」造的检查点库（B 级）

- 贴文 L134「70M～12B 共 154 个检查点，研究能力演化」✅（README:7「All models feature 154 checkpoints saved throughout training, enabling the study of learning dynamics」，B）：8 尺寸（70M～12B，README:53-64，B），154 ckpt=每 1000 步存一个（README:67，B）。
- 更狠的细节：8 尺寸**喂完全相同的数据、相同顺序**、每个约 300B tokens（README:49，B）；**预分词文件+重建 dataloader 脚本**齐放（README:67，B）——控制变量研究规模效应成为可能，是四件套之外的第五件「实验设计本身」。wandb 逐模型链接（README:78-80，B）。
- 自述：12B 的 154 检查点「超过世界其他所有 12B+ 模型发布的部分训练检查点总和」（README:10，B 自述）。
- 与 MiniMind 的关系：P8 §13 指出 MiniMind 价值在「逐行读完」；Pythia 在「逐 checkpoint 读完」——代码透明与训练过程透明互补。

### 4.5 SmolLM2——现代小模型的可复现基线（B 级，代际注意）

- 贴文 L135「135M / 360M / 1.7B 三档，公开数据配方」✅（HF-model-card-SmolLM2-1.7B.md:24，B；1.7B 训 11T tokens，FineWeb-Edu/DCLM/The Stack+自研集，card:26，B）。Apache-2.0（card:3，B）。
- 后训练也开放：SFT smoltalk、DPO UltraFeedback、微调代码 alignment-handbook（card:26-29，B）；smollm 仓含「pre-training, post-training, evaluation and local inference code」（card:31，B）。
- **代际现状（引用必看）**：`HuggingFaceTB/SmolLM2` slug 404，现归 `huggingface/smollm`（3,966★，D）；现仓主线 **SmolLM3-3B**（think/no_think、NoPE+YaRN 128k，huggingface__smollm/repo-docs/README.md:6-20，B）——「三档」是上一代口径。本地仓 smollm 可 A 级锚。
- 与 MiniMind：135M 与 64M 同量级，但 11T tokens 是 mini 1.2GB 语料的四个数量级——「小模型」差在预算不在参数。

### 4.6 TinyStories——无仓的论文线（❓）

无官方仓（D）。贴文 L136「合成超简单英文故事训小模型，证明小模型能写语法通顺长文」——本机无论文全文**无法核实 ❓**；旁证：llama2.c README:9 引 TinyStories 论文支撑「very small LLMs can have surprisingly strong performance if you make the domain narrow enough」、其 15M/42M 示例权重即训于该数据（karpathy__llama2.c/repo-docs/README.md:9,31，B）——方向可信，表述回不到原文。

**本类小结**：四件套完整度排序——OLMo（A 级四件套+WandB+provenance）＞Pythia（同数据同顺序+154 ckpt）＞Amber（B 级全四件）＞MAP-Neo（差日志链接）＞SmolLM2（配方开放但 ckpt 策略未声明）＞TinyStories（❓）。

## 5. 第四类 小参数量产模型

这一类是「拿来微调、蒸馏、落地的权重」。先判两句总括断言，再逐仓画像。

**「共同缺陷是训练过程不透明」（贴文 L150）——⚠️ 六仓里有一个明显例外**：TinyLlama 的中间 checkpoint **全程滚动发布**——「We document **all** intermediate checkpoints here」+ 逐 checkpoint（105B/503B/1T tokens…）带均分的发布表（jzhang38__TinyLlama/repo-docs/README.md:20,23,29-37，B）+ 独立 EVAL.md（README:23，B）。它横跨第三/四类。其余五仓均无数据配方与训练日志开放（B 级证据缺失本身即证据形态），对该五仓「不透明」成立。

**「Llama 这条线是上游原料」（贴文 L149）——⚠️ 方向对、主体错**：MiniMind 结构与数据参照的主线是 **Qwen3**——P8 §1 已核实 convert_model.py 直接构造 Qwen3ForCausalLM；P8 §3 已核实 tokenizer 含 20 个 Qwen 系占位、SFT 工具数据由 qwen3-4b 采样。真正从 Meta 线流入的是 **MobileLLM「深窄优于宽浅」论文结论**（P8 §1 引 README:619-641）——第四类的影响走「论文结论」与「权重生态」两条通道，后者主体是 Qwen。

### 5.1 TinyLlama——3T tokens 的 1.1B 基线（已归档）

- 贴文 L143 数字全对：**1.1B、3 万亿 tokens**，16×A100-40G、约 90 天，2023-09-01 开训（jzhang38__TinyLlama/repo-docs/README.md:9，B）；与 Llama 2 完全同构同 tokenizer（README:15，B）。「社区出品」属实——checkpoint 早期发布在 PY007 个人 HF 页（README:36，B）。Apache-2.0、**已归档**（D）——基线冻结在 2024。
- 隐藏教材：2023-12-18 两篇公告解释训练曲线变化、排期调整与 bug 修复（README:18，B）——量产项目里少见的过程透明残留。

### 5.2 MobileLLM——「深窄」结论的出处，FAIR NC 许可（重点定性）

- 规模与结论核实：贴文 L144「125M–1.5B；深度优于宽度」✅——README:5 原话四要素「SwiGLU + **deep and thin architectures** + embedding sharing + grouped-query attention」，125M/350M 较前 SoTA +2.7%/+4.3%，扩到 600M/1B/1.5B（B）；2025-11 MobileLLM-R1.5-950M 数学/代码超 DeepSeek-R1-Distill-Qwen-1.5B（README:13，B）。
- **许可定性（任务书点名项）**：README License 节原话「MobileLLM is **FAIR NC** licensed as of now.」（facebookresearch__MobileLLM/repo-docs/README.md 尾部，B）——API 的 NOASSERTION 实质 **Meta FAIR 非商用**。与 TinyLlama（Apache-2.0）、phi-4（MIT）形成本类最大许可反差：**论文开放、权重可研究、商用被挡**。
- 与 MiniMind 的关系（谱系回环）：主线 8 层/768 的折中正是引 MobileLLM 论文做的选型（P8 §1）——第四类设计结论被同款项目当教科书。

### 5.3 Qwen3——0.6B 起的 dense+MoE 全家桶

- 贴文 L145「0.6B 起」✅：dense+MoE 两形态，0.6B/1.7B/4B/8B/14B/32B + 30B-A3B/235B-A22B（QwenLM__Qwen3/repo-docs/README.md:55，B）；2025-07 起 2507 更新代（Instruct/Thinking 双变体，README:30，B）；GGUF/llama.cpp 与 vLLM 生态命令直写在 README（README:222-230，B）。
- 它是 MiniMind 生态对齐的直接对象（P8 §1：同一份权重可被 Qwen3ForCausalLM 官方类加载）——「上游原料」的正确主语。

### 5.4 Gemma（gemma_pytorch 仓）——代码仓归档、权重许可另算

- **贴文 L146「Gemma 3 270M 起」：本机证据不支持 ⚠️**。gemma_pytorch README 变体枚举 1B/2B/4B/7b/9b/12b/27b 系列（google__gemma_pytorch/repo-docs/README.md:39-49，B），**最小 1B**；DW 19 页 grep「270m」零命中（C）。270M（Gemma 3n 线）本机无料 ❓ 部分——「面向端侧」方向有 1B 档支撑。
- 仓形态：**PyTorch 实现仓**（代码 Apache-2.0，D）且**已归档**（D）；权重许可以 Google model card/terms 为准、与代码仓分离——「拿代码仓 Apache-2.0 推断权重可商用」是本类经典坑。

### 5.5 Phi-4——14B、MIT、合成数据路线（仅 HF card）

- phi-4：14B dense decoder-only（HF-model-card-phi-4.md:34，B）；**MIT**（card:2,44，B）——本类对商用最友好；数据=合成集+过滤公共网站+购得学术书籍混合，「textbook-like」合成数据是配方核心（card:33,61，B）；对齐=SFT+DPO（card:33,91，B）。
- 贴文 L147 ✅（B）；「数亿至数十亿」跨度对 14B 取上界。slug 404 只余 HF card（D）——phi 系代码生态入口收缩到 HF。

### 5.6 Llama 3.2——1B/3B 与 community license

- 贴文 L148「1B / 3B 端侧轻量」✅：Llama 3.2 = 1B、3B，128K 上下文（meta-llama__llama-models/repo-docs/README.md:30，B）。
- community license 要点：权重「licensed for both researchers and commercial entities」（meta-llama__llama/repo-docs/README.md:129，B）；获取走 Meta 官网或 HF 请求-审批通道（llama/README.md:29,39；llama-models/README.md:124，B）；许可与 AUP 双文件约束（llama/README.md:131，B）。**商用门槛条款（如 MAU 上限）在 LICENSE 文件内，本机未展开读——引用前须打开 models/llama3_2/LICENSE 核对，不凭记忆补**。NOASSERTION（D）。
- 「上游原料」判定见本节开头——Llama 实际影响弱于 Qwen 线与 MobileLLM 论文线。

## 6. 第五类 训练框架

先立总纲：贴文 L159「MiniMind 自己手写一切，这一类把工程交给框架」——**成立**，源码级支撑：P8 §4 已核实 trainer/ import 面仅 torch/transformers/datasets/swanlab 四件，无 DeepSpeed、无 accelerate、无任何并行框架；而本节 12 仓的存在意义就是把分布式、显存、rollout 工程封装掉。L166「坚持纯 PyTorch 手写，这正是它能当教材的原因」同理成立（同锚）。理解钥匙：**框架的每个功能点，都对应 MiniMind 里一段故意手写给你看的代码**。

### 6.1 分布式训练四件套：Megatron-LM / DeepSpeed / FSDP / torchtitan

贴文 L161 把四者并列为「分布式训练与张量并行」——**方向对、口径粗**：真正以张量并行为核心的是 Megatron-LM 与 torchtitan；DeepSpeed 招牌是显存分片与 offload，FSDP 是数据并行的分片变体，均非张量并行。

**Megatron-LM（NVIDIA）**——重工业端。双层：Megatron-LM 参考示例 + Megatron Core 可组合 GPU 构件库，**TP/PP/DP/EP/CP 五种并行**与 FP16/BF16/FP8/FP4（Megatron-LM/README.md:19-23，A；badge 0.19.0）——比 picotron 多专家并行 EP，MoE 时代关键维度。Megatron Bridge 做 HF↔Megatron 双向 ckpt 转换（README:22，A）。**许可口径差**：badge 标 Apache，LICENSE 实为 NVIDIA 自定义再分发条款（LICENSE:1-12，A）——正是 API 报 NOASSERTION 的原因（静态判断）。

**DeepSpeed（微软）**——招牌是 ZeRO 显存优化而非并行切分。Apache-2.0（DeepSpeed/README.md:1，A）、中英双语 README（README:18，A）；2026 年高频演进：Muon optimizer、ZeRO-3 SDMA offload（2026-05）、SuperOffload 获 ASPLOS 2026 最佳论文奖荣誉提名（README:29-35，A）。**与 MiniMind 的关系**：MiniMind 手写的梯度累积/混合精度就是 ZeRO 要自动化的那类问题（P8 §4）。

**FSDP（PyTorch 内置模块）**——唯一非独立仓：`torch/distributed/fsdp/`，**两代 API 并存**——FSDP1 类式 `FullyShardedDataParallel`（fully_sharded_data_parallel.py:118，A）与 FSDP2 函数式 `fully_shard`（`_fully_shard/__init__.py:21`，A）。做「数据并行的全分片变体」：参数/优化器状态/梯度按 rank 分片，与 TP 互补。verl、torchtitan 都把它当训练后端（verl/README.md:32，A）。

**torchtitan（PyTorch 官方）**——「PyTorch native 平台，为生成式 AI 快速实验与大规模训练而设」（torchtitan/README.md:33，A），ICLR 2025（arXiv 2410.06511，README:7-8，A）。三原则：易理解易扩展、多维并行对模型代码改动最小、极小代码库（README:37-41，A）——**「Megatron 的可读版」**，与 MiniMind 教材诉求同源但规模档不同。模型家族到 Llama 3/Qwen3/DeepSeek V3·V4/GPT-OSS/Kimi 等（README:42，A）。**RL 渗入预训练框架**：2026-08 TitanRL「hackable RL stack」，复用模型定义、跨训练与 vLLM 生成（README:21，A）——第六类边界正在溶解（与 6.4 对照）。

### 6.2 picotron：贴文「3B 四维并行」的两个半对（重点核对）

贴文 L162「极简的 3B 四维并行训练代码，介于教学与工业之间」——逐词核对（双本地仓 A 级）：

- **「四维并行」✅**：README 第一段原话「pre-training Llama-like models with **4D Parallelism** (Data, Tensor, Pipeline, Context parallel)」（picotron/README.md:2，A）。
- **「3B」❓ 无据**：两个 README 全部训练示例无 3B 档——主仓 quickstart 是 llama-1B 与 llama-7B（picotron/README.md:27,31，A）；tutorial sanity check 全用 TinyLlama_v1.1 逐维验证（picotron_tutorial/README.md:25-46，A）。3B 可能是某代 README 的记忆，本机不可证。
- **「极简」✅**：`train.py`/`model.py`/各 `*_parallel.py` 每个 **<300 行**（picotron/README.md:5，A）。
- **「介于教学与工业之间」✅**：自述「primarily for educational purposes」（对照自家生产级 nanotron，README:8，A），同时给真实性能——LLaMA-2-7B 64×H100 38% MFU、SmolLM-1.7B 8×H100 近 50%（README:7，A 自述）。
- 加分项：**step1-step8 分步教程仓**（modeling→process group→dataloader→TP→DP→PP，picotron_tutorial/ 目录枚举，A）+ YouTube 系列（picotron_tutorial/README.md:7-11，A）。**「MiniMind 学并行」的天然下一站**：单卡手写换理解→8 卡分步加维换理解，梯度连续。

### 6.3 LitGPT（Lightning-AI）：贴文最省的一条

贴文 L163「把预训练到微调的脚本打包成套」✅，README 首屏「20+ high-performance LLMs with recipes to pretrain, finetune, and deploy at scale」（litgpt/README.md:6，A）；特性：无抽象新手友好、Flash attention、FSDP、LoRA/QLoRA、fp4-8-16-32、1-1000+ GPU/TPU（README:8-11，A）。坐标：**比 MiniMind 工业一档（多模型多配方）、比 Megatron 教学一档**，YAML 配方体系是主要卖点（README:28,462，A）。

### 6.4 RL 后训练四件套：OpenRLHF / verl / slime / TRL

贴文 L164「OpenRLHF、verl、slime、TRL：RL 后训练框架，正是 MiniMind 的 Agentic RL 想对标的东西」——四仓定性全部 ✅（各自 README 首屏自证）；「想对标」的实义：P8 §6 已核实 MiniMind 有 DPO/GRPO/CISPO/Agent 四脚本 + self-play 对照（P8 §7.5），即它是这四件的「单卡手写缩微版」。

**verl（字节 Seed）**——「Volcano Engine Reinforcement Learning for LLMs」，HybridFlow（arXiv 2409.19256，EuroSys）开源版（verl/README.md:19-22，A）；卖点：hybrid-controller 下 GRPO/PPO 几行代码搭 RL dataflow、与 FSDP/Megatron/vLLM/SGLang 无缝集成、3D-HybridEngine 消训练↔生成切换的重分片开销（README:26-31，A）。**生态分叉是最大看点**：2026 年已裂出 verl-vla/verl-omni/uni-agent/vexact/verl-SpeCo/RL-Insight 六子项目（README:35-43，A）——「RL 框架」正在变平台族。

**slime（THUDM/智谱）**——对读者最切身：**slime 是 GLM-4.5 ~ GLM-5.3-Flash 全系的 RL 后训练框架**（slime/README.md:21，A）。两大核心：Megatron 训练×SGLang rollout 直连、自定义数据生成接口（README:20-24，A）；自述「small enough to understand and extend, but validated through complete training loops behind SOTA-level model releases」（README:17，A）——**正是 MiniMind 哲学在工业侧的镜像**。支持 GLM 全家+Qwen+DeepSeek V3/R1+Llama 3（README:28，A）；工程件 PD 分离（README:37）、delta weight sync（共享存储发增量字节，README:38，A）——与 P8 §5 的「磁盘+POST /update_weights_from_disk」是同一问题的两个量级解法，对照极佳。

**OpenRLHF**——自述「首个高性能生产级开源 RLHF 框架，Ray + vLLM 分布式架构」（OpenRLHF__OpenRLHF/repo-docs/README.md:31，B，「first」从宽采信）；算法覆盖 PPO/REINFORCE++/GRPO/RLOO（B）；同时推荐 NVIDIA NeMo 的 labs-molt 轻量替代（README:35，B）——交叉推荐说明赛道拥挤。本机无本地仓，仅 B/C 级。

**TRL（Hugging Face）**——「post-train foundation models 的综合库」，SFT/GRPO/DPO+KTO Trainer 家族（trl/README.md:13,29,33，A）；Accelerate 扩展多节点、PEFT 全集成（README:36-37，A）；**已把 Unsloth kernel 收编为集成项**（README:38，A）；CLI 零代码微调（README:40，A）。2026 新看点：1M 长上下文训练指南（Qwen3-8B 8 卡，README:25，A）。

### 6.5 微调双件套：LLaMA-Factory 与 Unsloth 的「二选一」（贴文最工整的一句）

贴文 L165「前者胜在覆盖面、后者胜在速度与显存优化」——**双向实锤**：

- **LLaMA-Factory 覆盖面**：「Easily fine-tune **100+** large language models with **zero-code** CLI and Web UI（LLaMA-Board）」（hiyouga__LLaMA-Factory/repo-docs/README.md:48，B）；被 Amazon/NVIDIA/Aliyun 采用（README:29，B）；Colab/云入口齐备（README:57-59，B）。「零代码」✅。
- **Unsloth 速度显存**：标语「**2x faster with 70% less VRAM**!」（unsloth/README.md:13，A 自述）；免费笔记本矩阵覆盖 GRPO/Vision/TTS/embedding（README:17-28，A 自述）。
- **但二选一是修辞**：TRL 已原生集成 Unsloth kernel（trl/README.md:38，A）——真实生态是「覆盖面平台×加速器」嵌套关系。选型问题应改写为「用谁家入口 + 是否挂 Unsloth 加速」。

### 6.6 本类小结：与 MiniMind 的对照表

| 维度 | MiniMind（P8 已核实） | 框架侧对应物 |
|---|---|---|
| 分布式 | 单卡（手写梯度累积/混合精度） | Megatron 五维并行 / DeepSpeed ZeRO / FSDP 分片 / torchtitan |
| 并行教学 | 无（刻意不做） | picotron step1-8 分步教程 |
| 全流程脚本 | pretrain→SFT→LoRA→DPO/GRPO/CISPO→Agent 单仓 | LitGPT（pretrain）/ LLaMA-Factory（微调，100+ 模型零代码） |
| RL 后训练 | 四脚本+self-play 对照（B68/D62/A61/C21） | verl（平台族）/slime（GLM 线官方）/OpenRLHF（Ray+vLLM）/TRL（HF 生态） |
| rollout 权重同步 | 磁盘 + POST /update_weights_from_disk（P8 §5） | slime delta weight sync（增量字节走共享存储） |
| 加速 | 纯 PyTorch 无优化依赖 | Unsloth kernel（被 TRL 集成） |

一句话：贴文对本类的七条断言（L159-166）**五条成立、两条半对（picotron 3B 无据；四件套「张量并行」口径粗）**，整体质量高于第二类；漏掉的最重要事实是 slime 的 GLM 出身与框架间嵌套关系。

## 7. 第六类 推理部署

总起判定：贴文 L169「这一层决定你的模型能不能进手机和电脑」——定位准确。与 MiniMind 的关系有一处反向事实要放最前面：**部署栈是 MiniMind 唯一主动引入外部引擎的地方**——P8 §5 已核实 rollout_engine.py 是 Torch+SGLang 双引擎、权重同步走磁盘+POST /update_weights_from_disk；而训练侧零框架（第 6 节）。「训练手写、推理借力」的分工是自觉的，与工业实践一致（slime 同样把 rollout 交给 SGLang——sglang/README.md:66 列出 verl/AReaL/Miles/Tunix 全在用 SGLang 做 rollout 后端，A）。

### 7.1 llama.cpp：GGUF 事实标准的实证链

贴文 L171「MiniMind 权重会转成 GGUF 交给它，是端侧部署的事实标准」——**前半句 P8 佐证**：P8 §11 已核实 MiniMind README 含 GGUF/llama.cpp 导出路径；**后半句三条独立证据**：① 自我定位「LLM inference in C/C++，最小安装与业界最佳性能」（llama.cpp/README.md:9,59，A）；② Hugging Face Inference Endpoints 已开箱支持 GGUF（README:28，A）——托管平台反向兼容是「事实标准」最强形态；③ Unsloth 提供微调模型导出 GGUF（README:250，A），微调双件套产物默认流向这里。MIT（README:5，A）；模型支持到 LLaMA 3/RWKV-7（README:84,136，A）。

### 7.2 Ollama：门槛最低的实证

贴文 L172「一条命令拉起本地对话，门槛最低」✅ 双实证：安装一行 `curl -fsSL https://ollama.com/install.sh | sh`（ollama/README.md:16，A，三平台同构 :13-29）；起模型一行 `ollama run gemma3`（README:83，A）。MIT（D）。本类 8 件里唯一不需要理解量化/格式概念就能跑的入口。

### 7.3 vLLM vs SGLang：贴文最精的一句对仗（重点核对）

贴文 L173「前者重调度、后者重多轮与结构化输出」——**逐词核实成立**：

- **vLLM 重调度** ✅：特性第二条「高效管理 attention KV 内存——**PagedAttention**」（vllm/README.md:31，A）——OS 式分页调度引入 KV cache，配合「state-of-the-art serving throughput」（README:30，A）与多解码算法（README:44，A）；SOSP 论文 arXiv 2309.06180（README:14，A）。核心贡献是**服务层调度**（KV 分页+continuous batching），不是模型结构。
- **SGLang 重多轮与结构化输出** ✅：RadixAttention 前缀缓存——radix tree 复用跨请求/跨轮次 KV，自述最高 5x 加速（sglang/README.md:52，A）；v0.4「Zero-Overhead Batch Scheduler + **Faster Structured Outputs**」（README:47，A）；Fast Runtime 同样并列两特性（README:62，A）。多轮对话=前缀复用最大受益场景，对仗成立。
- **两条 2026 增补**（贴文写作时可能未发生）：SGLang 已成 RL 基座——verl/slime/AReaL/Miles/Tunix 都以它为 rollout 引擎（sglang/README.md:66，A）；性能到 GB300 NVL72 25x（README:45，A）、TPU 后端 SGLang-Jax（README:50，A）。竞争已从吞吐扩展到 RL 基座与异构硬件。

### 7.4 端侧三件套：MLC-LLM / ONNX Runtime GenAI / ExecuTorch

贴文 L174「覆盖手机与嵌入式」——三仓分别 ✅，但实现路径完全不同，分层值得拆开：

- **MLC-LLM（编译路线）**：「Universal LLM Deployment Engine with **ML Compilation**」（mlc-llm/README.md:10，A）；平台矩阵 WebGPU+WASM/iOS/Android/各家 GPU（README:22-55 表格，A）；统一 MLCEngine 提供 OpenAI 兼容 API（README:63，A）。
- **ONNX Runtime GenAI（运行时路线）**：ONNX Runtime 之上的生成式推理层——完整生成循环+KV cache 管理+采样+多模态输入（DW 1-overview，C）；后端 CPU/CUDA/DirectML/OpenVINO/QNN/WebGPU（同页引 README:9-25，C）。**slug 照实**：`microsoft/onnxruntime-genai` 已 404（D），本机唯一证据是 DW 36 页快照（C）——引用其现状须先确认官方去向；「讲透onnxruntime」72 页是另一仓快照，勿混。
- **ExecuTorch（PyTorch 官方路线）**：「PyTorch-native AI inference **from phones and laptops to microcontrollers**」（executorch/README.md:4，A）；`torch.export`→硬件优化→多语言 API（README:17-20，A）；生产实证最硬：驱动 Instagram/WhatsApp/Messenger 端侧与 Meta Quest、Ray-Ban Meta（README:22-24，A）。
- **三者怎么分**（静态判断）：MLC=编译到各后端的通用引擎（浏览器 WebGPU 独有强项）；ORT-GenAI=微软系运行时+NPU 后端；ExecuTorch=PyTorch 图导出。三者都覆盖 iOS/Android，差异在工具链归属。

### 7.5 LM Studio：贴文对、但本机证据对象要换名

贴文 L175「LM Studio 这类桌面软件把上面几步封装成图形界面」——定性 ✅；**但本机仓 `lmstudio-ai/lms` 不是桌面本体**：README 首行「`lms` - **Command Line Tool for LM Studio**」，随 LM Studio 0.2.22+ 发行（lmstudio-ai__lms/repo-docs/README.md:15-17，B）——该仓只是 CLI/SDK 配套，图形界面本体闭源不在 GitHub（静态判断）。引用图形界面能力时本机证据只能到 B/C，勿把 lms star 数当 LM Studio 流行度。

### 7.6 本类小结

贴文对本类五条断言（L169-175）**全部成立**，是七类中判定最干净的一类；三处定性均有一手锚。增量价值两处：一是 SGLang 的 RL 基座化（与第 6 节互证——部署栈与训练框架合流为「训推一体栈」），二是端侧三件套路线分层（编译/运行时/图导出）——「覆盖手机与嵌入式」背后的选型差异比贴文呈现的大得多。

## 8. 第七类 多模态小模型

先判总括句：贴文 L156「视觉塔通常用 CLIP 或 SigLIP，理解 CLIP 是看懂它们的必要前提」——**✅ 三重直接证据**：① MiniMind-V 视觉塔=**SigLIP2 冻结**（SiglipVisionModel，P8 §10 model_vlm.py:39-59）；② nanoVLM 用 **SigLIP-B/16-224-85M**（nanoVLM/README.md:35，A）；③ SmolVLM-256M 标注 **google/siglip-base-patch16-512**（HF card frontmatter，B）。三个轻量 VLM 全落 SigLIP 一侧；CLIP 本体仓在本地（8.5），SigLIP 独立仓无料（❓ 仅作 base_model 名出现）。

### 8.1 MiniMind-V / MiniMind-O：P8 已核实的口径（含贴文半对处）

- **L152「同样标称约 3 元、2 小时可复现」——对 V ✅、对 O 半对 ⚠️**（P8 §12 账本）：minimind-v README:36 明标「3 块钱成本+2 小时」，:43 给精确口径（SFT 1 epoch 单 3090 实测、3 元=租卡成本）；minimind-o 只标「约 2 小时跑通」（:32,37），**未标 3 元**。
- 结构引 P8 §10：minimind-v 当前代 65M / 200M-A65M MoE；「从 0 训练」指 VLM 本身（Projection 随机初始化+LLM 首末层微调），LLM 主干续训、SigLIP2 另有 ~95M 冻结——65M 是可训练主干口径。minimind-o 是 Thinker–Talker 双路径 Omni，音频塔 SenseVoice-Small 冻结，附 arXiv 2605.03937；mini 数据集英文+无视觉，**跑通链路但不能复现中文语音**（README:301 诚实声明，P8 §10）。

### 8.2 nanoVLM：教学 VLM 的 Karpathy 位（本地仓 A 级）

贴文 L153「教学用从零训练 VLM，思路与 MiniMind-V 高度相似」——✅，且可比贴文更精确：

- 自述「the simplest repository for training/finetuning a small sized Vision-Language Model…in pure PyTorch」（nanoVLM/README.md:26，A），明言「Similar to Andrej Karpathy's nanoGPT…an **educational effort**」（README:28，A）——第一类谱系在多模态侧的延伸，与 MiniMind-V 同格。
- 组件行数全公开：ViT ~150 + LM ~250 + projection ~50 + VLM ~100 + train ~200，合计 ~750 行（README:26,33，A）——「行数即课程表」同款哲学。
- 配方逐件同构：SigLIP 冻结塔 + 小 LM（SmolLM2-135M）+ 投影层，单 H100 约 6 小时，222M 得 MMStar 35.3%（README:34，A 自述）——「高度相似」成立，差异在 MiniMind-V 用自家 MiniMind 当 LM 塔并覆盖中文。
- 警示：两批 breaking changes（2025-06 换 packing 管线、2025-09 加图像切分+多节点，README:14-20，A）——旧教程可能失配。

### 8.3 三件「可直接用的轻量 VLM」：SmolVLM / Moondream / MiniCPM-V（L154 细分判定）

贴文 L154「三类可直接用的轻量 VLM，适合端侧」——对前两件 ✅、对 MiniCPM-V **部分过时 ⚠️**：

- **SmolVLM-256M**（B）：自称「the smallest multimodal model in the world」（card:21 自述）；单图推理 <1GB 显存（card:27）；Idefics3 架构，LM 塔 SmolLM2-135M-Instruct、视觉塔 SigLIP-512，512×512 压到 64 visual tokens（card frontmatter+:47-49）；Apache-2.0。**slug**：huggingface/smolvlm 已 404，仅存 HF card（D）。
- **Moondream**（B）：「a tiny vision language model that kicks ass and runs anywhere」（vikhyat__moondream/repo-docs/README.md:3）；2B 主力+0.5B（面向 edge，README:17-20）；Apache-2.0（D）。
- **MiniCPM-V**（B）：「轻量端侧」定性**被自家更新推翻一半**——2026-10-12 MiniCPM-V 4.7 是 **35B-A3B MoE+1B** 双档，35B 档系首个 MoE，卖点「iPhone 17 Pro Max 3GB 内存 13+ tokens/s」「首个流畅端侧 MoE」（OpenBMB__MiniCPM-V/repo-docs/README.md News 节，B）；多 OS 多芯片、1B 档仍轻量（同上）。**选型**：要轻取 1B 档或 Moondream-0.5B，端侧跑大才看 35B-A3B。

### 8.4 Qwen2.5-VL → Qwen3-VL：slug 未变、内容换了代（L155）

贴文 L155「Qwen2.5-VL 3B：中文场景轻量多模态常用选择」——**版本口径必须拆开**：`QwenLM__Qwen2.5-VL` 目录下 README 首行已是「**Qwen3-VL**」（README:1），自称「Qwen 系迄今最强 VLM」，Dense+MoE、Instruct/Thinking 双模式（README:21），256K 可扩 1M、32 语言 OCR、Visual Agent 操作 GUI（README:17-32），arXiv 2511.21631（README:9）——B 自述。「2.5-VL 3B」来自 DW 33 页快照（2.5 代，C）。判定：贴文在快照语境成立；今天引用该 slug 须注明代际——「2.5-VL 3B」是 2025 年口径，Qwen3-VL 谱系已改写。这是「DW 与 README 版本差」最典型的一条。

### 8.5 CLIP 本体与 SigLIP：L156 的「必要前提」怎么落地

- **CLIP（openai/CLIP，本地仓 A 级）**：README 首段教科书定义——「CLIP (Contrastive Language-Image Pre-Training) is a neural network trained on a variety of (image, text) pairs」，零样本迁移、ImageNet 零标注追平 ResNet50（CLIP/README.md:4-5，A）；arXiv 2103.00020（README:3，A）；仓本体极简（hubconf.py+notebooks，A）。「必要前提」的操作含义：读 CLIP 对比预训练目标（图文对齐）→ 理解视觉塔为何可冻结复用（特征已对齐语言空间）→「冻结塔+训投影」设计自明（静态判断）。
- **SigLIP ❓**：无独立仓，仅作 base_model 名出现在三家证据链；论文细节（sigmoid 损失替换 softmax）本机无料，不展开。

### 8.6 本类小结

贴文对本类六条断言（L151-156）：L152 半对（O 无 3 元标称）、L154 部分过时（MiniCPM-V 4.7 非纯轻量）、L155 代际漂移（2.5→3）、其余 ✅。最值得记住的结构性事实是**「积木复用链」**：SmolLM2-135M 同是 nanoVLM 与 SmolVLM-256M 的 LM 塔，SigLIP 系是三个轻量 VLM 的共同视觉塔，MiniMind 用自家 MiniMind 当塔——**小模型多模态=冻结塔×小 LM×投影层**三件套，差异只在塔的来源与口径诚实度。

## 9. 贴文说法逐条核实账本（L105-185）

判定符号：✅ 成立（数字类须 B 级以上）｜⚠️ 部分成立/口径偏差｜❌ 与本机证据不符｜❓ 无料不可判。原话缩略引；L9-104 本体条目已由 P8 §12 覆盖（仅 L183 因涉同类语境收一次）。

| 行 | 贴文原话（缩略） | 判定 | 证据 | 更正说法 |
|---|---|---|---|---|
| L107 | 上游 Karpathy 极简代码、平行中文复现、下游只给权重的工业小模型 | ⚠️ | 本卡 §1 谱系图 | 谱系方向对，但漏「完全开放预训练」一层（L127 又自列），与第三类「权重数据全给」表述不自洽 |
| L111 | 这一类共性是代码极短、只求讲清原理、**几乎不断更新迭代** | ❌ | nanoGPT/README.md:9（B） | 旗舰 nanoGPT 明确不成立（README 声明 deprecated）；仅 nanochat 仍活跃，三仓是完成态 |
| L113 | nanoGPT：极简 GPT-2 约 124M、纯 PyTorch、MIT、第一个训练脚本 | ✅ | nanoGPT/README.md:13,115-121（B）；MIT（D） | 无需更正；现行已弃用指向 nanochat |
| L114 | nanochat：2025 作品、全流程一仓、只有一个 --depth 旋钮 | ✅ | nanochat/README.md:6,108（B） | 无需更正 |
| L114 | speedrun 8×H100 **约 4 小时跑完、约 100 美元** | ⚠️ | nanochat/README.md:22-24,54,139,171（B） | 现行 ~1.5 小时、~$48（spot ~$15）；「$100」是 speedrun.sh 注释与 2026-02 guide 标题旧口径；8×H100 ✅ |
| L115 | llm.c：纯 C/CUDA 训 GPT-2，不依赖 PyTorch | ✅ | llm.c/README.md:3（B） | 带注：仓内附带 PyTorch 参考实现仅作数值对照，非运行时依赖 |
| L116 | llama2.c：单文件 C 推理，「模型就是一个文件」 | ✅ | llama2.c/README.md:9,13（B） | run.c 约 700 行；fp32-only、13B+ 溢出未修是边界 |
| L117 | micrograd/makemore：反传到字符级，零起点 | ✅ | micrograd/README.md:6；makemore/README.md:4-16（B） | 无需更正 |
| L120 | 第二类都在解决「中文语料+**单卡**+全流程」 | ⚠️ | baby-llama2/README.md:86（B） | 「单卡」不符（实 4×3090）；「全流程」也不符（RL 待做） |
| L122 | baby-llama2：**24G 单卡** | ❌ | baby-llama2/README.md:86（B） | README 全部口径是 4×3090 多卡；单张 24G 是卡规格不是训练配置 |
| L122 | 后续还补了 **LoRA 与 LongBench 评估** | ❌ | README:143（Full FT）+:248（未做标准评测）全文无；DW 21 页 grep 零命中（C） | 两级证据均无：SFT 明确选 Full Fine-tuning，评估自认未上标准测试集 |
| L123 | ChatLM-mini：约 0.2B 中文对话、从零训练、常被对照 | ✅ | ChatLM/README.md:13（B）；P8 §8 | 补关键差异：T5 encoder-decoder |
| L124 | MiniCPM：1B～4B 系列、端侧口碑好 | ⚠️ | MiniCPM/README.md:26,35-48（B） | 现主线 MiniCPM5-1B/2B，历代 1B-8B；「1B~4B」非当前档非全集；「口碑」❓ |
| L125 | MiniRBT、二郎神 BERT 系支线 | ❓ | 本机零原料（D：MiniRBT 307★ push 2025-07；二郎神定位不到） | 无法核实「华为/BERT/编码器」定性；仅架构学方向可信 |
| L129 | 第三类比 MiniMind 更接近工业现场 | ✅ | §4 四件套核实 | 四仓开放面覆盖数据+代码+ckpt+日志 |
| L131 | OLMo 2：**7B 与 13B，训练 5T token** | ⚠️ | OLMo/README.md:43-47,99,103（A） | 实为 1B/7B/13B/32B 四档；1B/7B=4T、13B=5T——「7B 5T」张冠李戴；「全公开+OLMES」✅（README:39-40,105,194，A） |
| L132 | Amber：权重代码检查点日志数据全放，最早实践之一 | ✅ | amber-train/README.md:14,39-51（B） | 无需更正；Pythia 自述启发 Amber/OLMo（时序旁证） |
| L133 | MAP-Neo：7B、4.5T token 语料 | ✅ | MAP-NEO/README.md:4（B） | 数字全对 |
| L133 | 配套**完整训练日志** | ⚠️ | MAP-NEO/README.md:4,51（B） | 有 final+intermediate 五系 checkpoint；无 wandb/tensorboard 日志链接证据 |
| L134 | Pythia：70M～12B 共 154 检查点，研究能力演化 | ✅ | pythia/README.md:7,49,53-67（B） | 加分项：八尺寸同数据同顺序、预分词文件+loader 脚本齐放 |
| L135 | SmolLM2：135M/360M/1.7B 三档、公开数据配方 | ✅ | SmolLM2 card:24,26（B） | 代际注意：slug 404，现仓主线已是 SmolLM3-3B |
| L136 | TinyStories：合成故事训小模型、证明小模型能写长文 | ❓ | 无官方仓无论文（D）；旁证 llama2.c/README.md:9,31（B） | 方向可信（llama2.c 引同论文），表述回不到原文 |
| L143 | TinyLlama 1.1B、3T token 经典基线 | ✅ | TinyLlama/README.md:9,15（B） | 已归档（D），「经典」含冻结义 |
| L144 | MobileLLM 125M–1.5B、深度优于宽度 | ✅ | MobileLLM/README.md:5,13（B） | 补许可：FAIR NC 非商用（License 节原话） |
| L145 | Qwen3 0.6B 起 | ✅ | Qwen3/README.md:55（B） | dense+MoE 至 235B-A22B |
| L146 | Gemma 3 **270M 起**、面向端侧与微调 | ⚠️ | gemma_pytorch/README.md:39-49（B）；DW 19 页 grep 零命中（C） | 270M 本机无据（README 变体最小 1B）；「端侧」方向有 1B 档支撑 |
| L147 | Phi 系列：小参数量高数据质量 | ✅ | HF-card-phi-4.md:2,33,34（B） | phi-4=14B、MIT、合成数据 |
| L148 | Llama 3.2：1B/3B 端侧轻量 | ✅ | llama-models/README.md:30（B） | community license 商用双许可、需申请通道（llama/README.md:29,129，B）；MAU 门槛须读 LICENSE（未展开） |
| L149 | Llama 这条线是 MiniMind 的上游原料 | ⚠️ | P8 §1/§3（构造 Qwen3ForCausalLM；README:619-641 引 MobileLLM） | 主体错位：结构/数据主线是 Qwen3；从 Meta 流入的是 MobileLLM 论文结论 |
| L150 | 共同缺陷是训练过程不透明 | ⚠️ | TinyLlama/README.md:20,23,29-37（B） | TinyLlama 反例（中间 ckpt 全程滚动发布）；其余五仓成立 |
| L152 | MiniMind-V/O 同样标称约 3 元、2 小时 | ⚠️ | P8 §10/§12：minimind-v/README.md:36,43 ✅；minimind-o 只标 2 小时 | 对 V 成立、对 O 半对（无 3 元标称） |
| L153 | nanoVLM：教学用从零训练 VLM，思路与 MiniMind-V 高度相似 | ✅ | nanoVLM/README.md:30-38（A） | 同为「冻结 SigLIP 塔+小 LM+投影」配方；nanoVLM 用 SmolLM2-135M 当 LM 塔 |
| L154 | SmolVLM/Moondream/MiniCPM-V：可直接用的轻量 VLM | ⚠️ | SmolVLM card:21-49（B）；moondream/README.md:17-20（B）；MiniCPM-V/README.md News（B） | 前两件成立；MiniCPM-V 4.7 已是 35B-A3B MoE+1B，35B 档非「轻量」 |
| L155 | Qwen2.5-VL 3B：中文轻量多模态常用选择 | ⚠️ | QwenLM__Qwen2.5-VL/repo-docs/README.md:3-27（B，已是 Qwen3-VL） | slug 未变内容换代：README 已是 Qwen3-VL（Dense+MoE）；「2.5-VL 3B」是 DW 快照口径（C） |
| L156 | 视觉塔通常用 CLIP 或 SigLIP，理解 CLIP 是必要前提 | ✅ | 三重：P8 §10（MiniMind-V=SigLIP2 冻结）；nanoVLM/README.md:34（A）；SmolVLM card frontmatter（B） | 成立；CLIP 本体仓在本地（A 级） |
| L159 | MiniMind 手写一切 vs 这一类把工程交给框架 | ✅ | P8 §4（trainer imports 仅 4 件） | 成立且是理解本类的钥匙 |
| L161 | Megatron/DeepSpeed/FSDP/torchtitan：分布式训练**与张量并行** | ⚠️ | Megatron-LM/README.md:19-23；DeepSpeed/README.md:1,25-31；fsdp 目录；torchtitan/README.md:33（A） | 口径粗：TP 核心是 Megatron（实五维）与 torchtitan；DeepSpeed=ZeRO 显存、FSDP=数据分片 |
| L162 | picotron：极简的 **3B 四维并行**训练代码，介于教学与工业 | ⚠️ | picotron/README.md:2,8,27,31；tutorial README（A） | 「四维并行」「极简」「教学工业之间」✅；「3B」❓（示例 1B/1.1B/7B） |
| L163 | LitGPT：把预训练到微调的脚本打包成套 | ✅ | litgpt/README.md:6,8-11（A） | 20+ 模型、deploy 也在套内 |
| L164 | OpenRLHF/verl/slime/TRL：RL 后训练框架，MiniMind Agentic RL 想对标 | ✅ | verl/slime/OpenRLHF/trl 各 README（A/B） | 成立；补：slime 是 GLM 全系官方 RL 框架（A） |
| L165 | LLaMA-Factory 胜覆盖面、Unsloth 胜速度显存 | ✅ | LLaMA-Factory/README.md:48（B）；unsloth/README.md:13（A） | 双向实锤；「二选一」是修辞，TRL 已集成 Unsloth（A） |
| L166 | MiniMind 坚持纯 PyTorch 手写不引入这些依赖 | ✅ | P8 §4 | 成立 |
| L171 | llama.cpp：MiniMind 权重转 GGUF、端侧事实标准 | ✅ | P8 §11；llama.cpp/README.md:28,59,250（A） | 「事实标准」有 HF 端点开箱支持 GGUF 佐证 |
| L172 | Ollama：一条命令拉起，门槛最低 | ✅ | ollama/README.md:16,83（A） | curl 一行装 + ollama run 一行起 |
| L173 | vLLM 重调度、SGLang 重多轮与结构化输出 | ✅ | vllm/README.md:30-31,44；sglang/README.md:47,52,62（A） | PagedAttention（KV 分页）vs RadixAttention（前缀复用）+structured outputs，对仗成立 |
| L174 | MLC-LLM/ORT-GenAI/ExecuTorch：覆盖手机与嵌入式 | ✅ | mlc/executorch README（A）；DW 1-overview（C） | 三路线分层未拆：编译/运行时/图导出；ORT-GenAI slug 404 |
| L175 | LM Studio 把几步封装成图形界面 | ✅ | lms/README.md:15-17（B） | 定性对；lms 是 CLI 配套仓，桌面本体闭源 |
| L177 | 想懂训练原理：MiniMind 或 nanoGPT 起步 | ✅ | §1.2/§2 | 合理；补 nanochat 为现役选项 |
| L178 | 想复现预训练：OLMo 2、LLM360、MAP-Neo | ✅ | 本卡 §4 | OLMo 注意本体仓已迁 OLMo-core（README:25，A） |
| L179 | 想直接落地：Qwen3-0.6B、**Gemma 3 270M**、MiniCPM | ⚠️ | Qwen3 ✅；Gemma 270M 同 L146 ⚠️；MiniCPM 口径同 L124 | Gemma 270M 需自行核型号；MiniCPM 现档 5-1B/2B |
| L180 | 想练 RL 后训练：MiniMind 四脚本+verl、OpenRLHF 对照 | ✅ | P8 §6（train_dpo/grpo/cispo/agent 四脚本实存）；§8 | 成立；slime 可加（GLM 线） |
| L181 | 想落地手机：llama.cpp/GGUF+MLC-LLM 或 ExecuTorch | ✅ | 本卡 §7 | 成立 |
| L183 | MiniMind 迭代快、2026-03 移除独立思考训练脚本 | ✅ | P8 §12（A） | 已核实（train_reason.py 移除） |
| L184-185 | stars/许可/版本会变，商用前逐个核对 LICENSE；有明确用途可继续拆 | — | 非事实条目 | 免责与对话钩子，账本印证其必要性（❌/⚠️ 多为口径漂移） |

**判定分布**（本表 54 行＝51 个贴文 L 号、L114/L122/L133 各拆 2 行；L126 选型建议与 L184-185 免责不判）：**✅ 33｜⚠️ 15｜❌ 3｜❓ 2**（行级 ❓=L125、L136；另有 3 处子断言 ❓ 藏在 ⚠️ 行内：L162 的 3B、L124 的口碑、L146 的 270M）。❌ 三条集中在类共性「不断迭代」与 baby-llama2 的「24G 单卡」「LoRA/LongBench」——**错法全是对旧版 README 或传闻的记忆残留**，与 P8 对 L9-104 的判错模式同源。

## 10. 「怎么选」决策表

九个场景，全部以前文证据为据（等级随行）；贴文 L177-181 五条建议的问题已指明。通用前提：**商用前逐仓核对 LICENSE**（L184 提醒经验证必要——本图谱 MIT/Apache-2.0/FAIR NC/NVIDIA 自定义/community license 五形态并存，Megatron badge 与 LICENSE 口径不一致，§6.1）。

| 场景 | 首选与备选 | 理由（等级） | 代价与坑 |
|---|---|---|---|
| ① 读懂训练全流程的教学实现 | 首选 MiniMind（中文）；备选 nanochat（英文）、nanoGPT（只读历史） | MiniMind 全链且零框架（P8 §1/§4，A）；nanochat 全流水线单旋钮（README:6,108，B）；nanoGPT 只覆盖 pretrain（B） | nanoGPT 已 deprecated（README:9，B）——入门=读化石；nanochat 无中文语料链路 |
| ② 从零预训练一个能对话的中文小模型 | 首选 MiniMind；备选 baby-llama2-chinese（数据清洗参考）、ChatLM-mini-Chinese（T5 路线对照） | 三者正是 P8 §8 同伴对比 A/B/C/D 组（A）；baby-llama2 清洗代码在仓内、比 MiniMind 透明（README:66,94-112，B）；ChatLM 数据透明度本类最高（README:20，B） | baby-llama2：RL 待做、无标准集评估、输出自呈不稳（README:6,248，B）；ChatLM 是 encoder-decoder 非主流（B）；「单卡」说法不实（§3） |
| ③ 要完全开放的预训练做研究 | 首选 OLMo（迁 OLMo-core 前的配方全档）；备选 Pythia（演化研究）、LLM360 Amber、MAP-Neo（中英双语） | OLMo 四件套+provenance+WandB+每 1000 步 ckpt（README:33-47,99-107，A）；Pythia 同数据同顺序+154 ckpt（README:7,49，B）；Amber/MAP-Neo 全四件（B） | OLMo 本体仓停更、最新在 OLMo-core（README:25，A）；「7B 5T」口径错（实 4T，§4.1）；MAP-Neo 无日志链接（§4.3）；TinyLlama 已归档但 ckpt 全（§5.1） |
| ④ 端侧/手机部署 | 首选 llama.cpp（GGUF 线）；备选 Ollama（桌面/服务器一键）、MLC-LLM（含浏览器 WebGPU）、ExecuTorch（PyTorch 系） | llama.cpp=HF 端点开箱支持 GGUF 的事实标准（README:28,59，A）；Ollama 两行命令（README:16,83，A）；MLC 平台矩阵含 WebGPU（README:22-63，A）；ExecuTorch 有 Meta 生产实证（README:22-24，A） | 三路线不互通（编译/运行时/图导出，§7.4）；ORT-GenAI slug 404（D）先查去向；手机 MoE 看 MiniCPM-V 4.7 的 1B 档（§8.3） |
| ⑤ 多模态小模型入门 | 首选 MiniMind-V（中文）或 nanoVLM（英文）；备选 SmolVLM-256M（直接用） | 两者同配方：冻结 SigLIP 塔+小 LM+投影（P8 §10，A；nanoVLM/README.md:30-38，A）；nanoVLM ~750 行含训练循环（A）；SmolVLM-256M 单图 <1GB（card:19，B） | nanoVLM 两批 breaking changes 旧教程易失配（README:14-20，A）；「从 0 训练」口径读 P8 §10 拆解；先懂 CLIP（本地 A 级，§8.5） |
| ⑥ 生产推理服务 | 首选 vLLM（吞吐优先）或 SGLang（多轮/RL rollout 优先） | PagedAttention 分页 KV+最高吞吐（vllm/README.md:30-31，A）；RadixAttention 前缀复用+结构化输出（sglang/README.md:47,52,62，A） | 两线正在合流：SGLang 已是 verl/slime rollout 基座（README:66，A）——训推一体栈锁定；都要 GPU 服务栈，端侧不适用 |
| ⑦ RL 后训练 | 首选 verl（通用平台）或 slime（GLM/中文生态）；备选 OpenRLHF、TRL；教材级入口 MiniMind 四脚本 | verl 平台族+全集成（README:26-31,49-63，A）；slime 是 GLM-4.5~5.3 全系官方 RL 框架（README:21，A）；TRL 是 HF 生态最轻入口（README:13,40，A） | slime 要求 Megatron+SGLang 全栈（README:20-24，A）＝两套大系统；OpenRLHF 自荐迁移 labs-molt（B）赛道不稳；MiniMind 四脚本是单卡教材量级（P8 §6），生产不可直接搬 |
| ⑧ 低显存微调 | 首选 Unsloth（速度/显存）或 LLaMA-Factory（覆盖面/零代码）；组合式：TRL 入口+Unsloth kernel | Unsloth「2x faster 70% less VRAM」（README:13，A 自述）；LLaMA-Factory「100+ 模型零代码」（README:48，B）；TRL 已集成 Unsloth（trl/README.md:38，A） | 「二选一」是修辞（§6.5）：真问题「谁家入口+是否挂加速」；Unsloth 数字均自述未实测；LLaMA-Factory 双入口各有学习曲线 |
| ⑨ 看 agent/工具调用训练的极简实现 | 首选 MiniMind train_agent.py（教学）；生产量级看 verl 系 uni-agent / verl-tool | MiniMind Agentic RL 单卡可跑、self-play 对照全公开（P8 §6-8，A）；uni-agent 把 ReAct/Claude Code 等 harness 桥接进 verl（DW 1-overview，C）；verl-tool 训工具使用 agent（DW，C） | MiniMind 是「看得懂」量级（64M/单卡）非「跑得动」；uni-agent/verl-tool 仅 C 级 DW 快照，落地前克隆源仓核 A 级 |

**贴文「怎么选」五条复核**：L177/L178/L180/L181 成立（本表①③⑦④采纳）；L179 的「Gemma 3 270M」与 MiniCPM 档位需替换（270M 无据、现档 5-1B/2B，§5.4/§3.3）——直接落地的正确首选是 Qwen3-0.6B 或 MiniCPM5-1B。

## 11. 对 Agent 方法论的启示

- **「零框架手写」的适用边界（D12 框架选择）**：MiniMind 训练侧零框架（P8 §4）但推理侧主动引 SGLang（P8 §5）——框架取舍是分层决策：**要人读懂的层手写，要机器跑稳的层借力**。对照 slime 全栈 Megatron×SGLang（slime/README.md:20-24，A），分界线就是「这段代码是不是课程内容」。
- **框架即锁定，锁定看生态位（D12）**：贴文把 LLaMA-Factory/Unsloth 当二选一，实际 TRL 已集成 Unsloth kernel（trl/README.md:38，A）——「加速器」与「入口平台」是两个正交决策；同理选 SGLang 做 rollout 就半只脚进了 verl/slime 生态（sglang/README.md:66，A）。
- **极简实现的护城河是「口径诚实」（D10）**：nanoGPT 公开 deprecated 并导流 nanochat（nanoGPT/README.md:9，B）、MiniMind 拆解「从 0 训练」含义（P8 §10）、OLMo 挂 NOTICE 迁仓（OLMo/README.md:25，A）——教学型项目的生命周期管理比功能重要，废弃声明本身就是交付物。
- **数据底座开放程度决定可复现性上限（D9）**：Pythia 放出「同数据同顺序+预分词文件+loader 脚本」（pythia/README.md:49,67，B）使控制变量研究成为可能，而多数第四类仓只有权重——**可复现性=数据×顺序×代码三件同开**，缺一档只能「跑」不能「研」。
- **RL 框架正在平台化，极简实现要早选挂点（D10/D13）**：verl 一年裂出七个子项目（vla/Tinker/Omni/SpeCo/uni-agent/vexact/recipe，verl/README.md:49-63，A）、torchtitan 长出 TitanRL（torchtitan/README.md:21，A）——「自研极简循环」换理解（MiniMind 路线），「挂平台」换异步/PD 分离/delta 权重同步这些自己写不起的件（slime/README.md:37-38,87，A）。
- **权重同步是训推一体栈的隐形接口（D13）**：MiniMind 走磁盘+POST /update_weights_from_disk（P8 §5），slime 走共享存储发增量字节（slime/README.md:38，A）——同一问题两个量级的解法对照，是评估「要不要上框架」时最该问的接口问题之一。
- **许可是同类项目的第一过滤器（D14）**：本图谱横跨五种许可形态（§5/§6.1），且有 badge 与 LICENSE 不一致（Megatron-LM）、代码仓与权重许可分离（gemma_pytorch）两种陷阱——「同类项目」在许可维度根本不同类，选型表必须带许可列（§1.3 已带）。

---

## 验收记录（主会话 glm-5.4，2026-11-27）

**结论：✅ 验收通过**（就地更正 58 组后按现状收案）。工人原稿存 `projects/_archive/p9-minimind-panorama-worker-original-20261127.md`。

1. **机械锚扫**：全卡 358 锚逐一打印源码行对内容（扫描器 `/tmp/p9-accept/anch.py`）。§2 Karpathy 六仓、§3 中文三仓、§3.5 三列表格逐格、§4 开放预训练、§5 小模型、§7 部署八件、§8 多模态五件、§9 账本 L105-185 行锚——**全部命中**；错锚集中在本地仓 README（§6 训练框架/§10 决策表/§11 启示），根因＝工人用无行号 `head -N` 查看本地仓导致行号漂移 1-3 行，与 repo-docs 件全对形成对照。
2. **就地更正 58 组**（两批，每条断言出现次数后落盘）：行号漂移 45 组（torchtitan/trl/slime/OpenRLHF/verl/ollama/mlc/executorch/nanoVLM/QwenVL/LFactory/Megatron/DeepSpeed/picotron/OLMo/SmolVLM card 等）；**同错锚重复 8 处**（§6.5/§10/§11 的 trl:36×3、OLMo:21×3、LFactory:52、torchtitan:18、ollama:15——P4b「同一错锚会重复」第 N 次实证）；实质修正 4 处：L449 rollout 基座断言归属 slime→**sglang**（sglang/README.md:66 逐字列 AReaL/Miles/slime/Tunix/verl 五框架）；litgpt「YAML 配方」claim 真、锚 :18→**:28,462**；OpenRLHF「labs-molt 轻量替代」claim 真、锚 :28→**:35**；§6.6 小结计数「六条成立、一条半对」→「**五条成立、两条半对**」（与账本 L159-166=5✅+2⚠️ 对齐）。
3. **补锚核验过的关键论断**：slime PD 分离实锚 **:37**（PD Disaggregation 专节）、delta weight sync :38、fully-async 示例 :87；verl「平台族」实锚 **News :49-63**（2026/01-08 裂出 vla/Tinker/Omni/SpeCo/RL-Insight/uni-agent/vexact/recipe），「六子项目」改「七个」并列名；nanochat「one single complexity dial: `--depth`」:6 逐字＋「no giant configuration objects…monsters」:201 逐字；MiniCPM「2B-class open-source SOTA」:26 逐字。
4. **一致性**：§0 对照表 stars/许可/状态与任务书 D 级表（GitHub API 2026-11-26）逐行一致，DW 页数按卡内「以 INDEX.md 实测为准」规则覆盖任务书估值（OLMo 28/Megatron 80/slime 86/trl 57 等，主会话实测核过）；L102 讲透宇宙旧快照九组页数与任务书一致；账本 53 行 ✅33｜⚠️15｜❌3｜❓2 与 §9 L584 自述（54 行拆分口径）吻合；§10 九场景（≥9 ✓）、§11 七启示（5-8 ✓）；与 P8 无矛盾（B68/D62/A61/C21 等引用一致）。
5. **纪律扫描**：工人 agent-a929d953dc5d1b490（fable/glm-5.3）Read 21 / Bash 91 / Write 1 / Edit 49，单输出文件，零网络调用，ionice 守纪 ✓。
6. **篇幅**：去锚正文 37,719 字符（不计空格、去代码块；任务书 24,000-34,000，超上限 ~11%）——358 锚、53 行账本、九场景决策表证据密度高、无注水，按 P8/P5b 先例**按现状收案并注明**。
