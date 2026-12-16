<!-- source: DeepWiki mcp.deepwiki.com · repo ForceInjection/AI-fundamentals · page 5 LLM Theory and Fundamentals · fetched 2026-11-17 -->

# LLM Theory and Fundamentals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [05_model_training_and_fine_tuning/rl_training/miles-train-rollout-alignment.md](05_model_training_and_fine_tuning/rl_training/miles-train-rollout-alignment.md)
- [06_llm_theory_and_fundamentals/README.md](06_llm_theory_and_fundamentals/README.md)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/README.md](06_llm_theory_and_fundamentals/llm_basic_concepts/README.md)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/attention_evolution_kv_cache.md](06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/attention_evolution_kv_cache.md)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/from_gpt2_to_kimi_k3_attention_evolution.md](06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/from_gpt2_to_kimi_k3_attention_evolution.md)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/scaling_laws/test_time_scaling.md](06_llm_theory_and_fundamentals/llm_basic_concepts/scaling_laws/test_time_scaling.md)
- [06_llm_theory_and_fundamentals/llm_basic_concepts/watermark/ai_watermark_attack_and_defense.md](06_llm_theory_and_fundamentals/llm_basic_concepts/watermark/ai_watermark_attack_and_defense.md)
- [09_inference_system/agent_serving/agent-workload-serving.md](09_inference_system/agent_serving/agent-workload-serving.md)
- [09_inference_system/deployment/b300-deployment-and-kv-cache.md](09_inference_system/deployment/b300-deployment-and-kv-cache.md)
- [09_inference_system/hbf-vs-hbm.md](09_inference_system/hbf-vs-hbm.md)
- [09_inference_system/kv_compression/01-post-kv-cache-era.md](09_inference_system/kv_compression/01-post-kv-cache-era.md)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)

</details>



本页面是 `06_llm_theory_and_fundamentals` 目录的父级总览页 [06_llm_theory_and_fundamentals/README.md:1-4]()。本章旨在梳理大语言模型（LLM）的底层理论与基础组件，涵盖从 Transformer 架构、注意力演进、嵌入与量化，到 Scaling Laws、推理时扩展（Test-time Scaling）以及上层工作流编排与深度研究（Deep Research）的全景知识图谱。

作为 PARENT 页面，本章提供各核心子主题的高阶概览，并链接至对应的子页面以获取深入的代码级实现与数学推导。

---

## 5.1 Attention Architecture Evolution (GPT-2 to Kimi K3)

注意力机制是现代 Transformer 的核心计算瓶颈与性能引擎。从 2019 年纯粹的 GPT-2 标准 Softmax 注意力开始，为了解决自回归解码中平方级增长的计算量与 KV Cache 带宽瓶颈，架构经历了一系列演进：多头共享（MQA/GQA）、低秩压缩（DeepSeek MLA 与 Gated MLA）、线性注意力（DeltaNet、Gated DeltaNet、KDA）以及多支路混合架构（如 Kimi K3 的 KDA + 混合注意力） [06_llm_theory_and_fundamentals/llm_basic_concepts/README.md:27-28]()。

在代码实现层面，以 `GPT2Attention` 和带有 KV Cache 缓存管理的注意力模块为基础，现代推理引擎通过算子融合和缓存优化来降低显存带宽开销 [06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/from_gpt2_to_kimi_k3_attention_evolution.md:24-152]()。

Title: "Attention Architecture Evolution to Code Entity Mapping"
```mermaid
graph TD
    A["Natural Language: Standard Attention"] --> B["Code Class: GPT2Attention"]
    C["Natural Language: KV Cache Management"] --> D["Code Function: GPT2AttentionWithCache.forward"]
    E["Natural Language: MLA Compression"] --> F["Code Config: vllm/config/model.py"]
    B --> G["PyTorch Module: nn.Linear / F.softmax"]
    D --> H["Tensor Operations: torch.cat"]
    F --> I["Model Config Handler: use_mla"]
```

For details, see [Attention Architecture Evolution (GPT-2 to Kimi K3)](#5.1).

Sources: `06_llm_theory_and_fundamentals/README.md:27-28`, `06_llm_theory_and_fundamentals/llm_basic_concepts/architecture_evolution/from_gpt2_to_kimi_k3_attention_evolution.md:24-152`

---

## 5.2 Transformer Internals, MoE and Scaling Laws

Transformer 内部结构由自注意力、FFN（如 SwiGLU）、层归一化（RMSNorm）及位置编码（从 Sinusoidal 到 RoPE 及其 NTK/YaRN 外推技术）共同构成 [06_llm_theory_and_fundamentals/llm_basic_concepts/README.md:11-13]()。在此基础上，混合专家模型（MoE）通过稀疏激活机制，在不线性放大推理计算成本的前提下扩展参数规模。

在缩放定律（Scaling Laws）方面，从 Kaplan 到 Chinchilla 以及 MoE 时代的三角博弈正在面临数据墙的挑战。前沿探索引入了推理时间 Scaling（Test-time Scaling），例如通过将推理轨迹作为条件状态前置（Trace as State），在长上下文和复杂推理任务中显著提升模型性能 [06_llm_theory_and_fundamentals/llm_basic_concepts/scaling_laws/test_time_scaling.md:17-60]()。同时，模型幻觉成因、主流 Benchmark 评估体系以及 AI 内容水印（Watermarking）技术构成了完整的模型质量与合规底座。

For details, see [Transformer Internals, MoE and Scaling Laws](#5.2).

Sources: `06_llm_theory_and_fundamentals/README.md:11-18`, `06_llm_theory_and_fundamentals/llm_basic_concepts/scaling_laws/test_time_scaling.md:17-60`

---

## 5.3 Embeddings, Quantization and Model Formats

文本嵌入（Embedding）将离散符号映射为稠密向量空间，是 RAG、聚类和语义检索的共同底座 [06_llm_theory_and_fundamentals/llm_basic_concepts/README.md:16]()。模型量化（Quantization）子 corpus 涵盖了从传统 FP16/INT8/INT4 到现代 FP8（block-wise e4m3）以及 NVFP4 的精度压缩路径，用于降低显存占用与推理延迟 [09_inference_system/deployment/b300-deployment-and-kv-cache.md:25-28]()。

在文件格式方面，GGUF、GGML 与 Safetensors 定义了权重的存储结构、元数据布局与互转规则 [06_llm_theory_and_fundamentals/llm_basic_concepts/README.md:24]()。意图检测与思维链（CoT）则为上层应用提供了基础推理意图识别能力。

Title: "Quantization Formats to Engine Config Code Mapping"
```mermaid
graph TD
    A["Natural Language: FP8 E4M3 Quantization"] --> B["CLI Flag: --kv-cache-dtype fp8_e4m3"]
    C["Natural Language: NVFP4 MXFP4 Runner"] --> D["Code Parameter: moe-runner-backend flashinfer_mxfp4"]
    E["Natural Language: Model File Formats"] --> F["File Structure: Safetensors / GGUF"]
    B --> G["Engine Server: sglang serve"]
    D --> H["Engine Loader: vLLM / SGLang Config"]
    F --> I["Storage Parser: weight_loader"]
```

For details, see [Embeddings, Quantization and Model Formats](#5.3).

Sources: `06_llm_theory_and_fundamentals/README.md:16-25`, `09_inference_system/deployment/b300-deployment-and-kv-cache.md:25-136`

---

## 5.4 Workflow Orchestration and Deep Research

当大模型从独立的 Playground 走向业务系统时，需要通过工作流编排平台与智能体应用进行落地 [06_llm_theory_and_fundamentals/README.md:3-4]()。开源编排平台（如 Dify、AnythingLLM、Ragflow、n8n）提供了不同的功能矩阵与商用许可选择，用于企业级服务集成 [06_llm_theory_and_fundamentals/README.md:39-41]()。

此外，以 Deep Research（如 Cursor DeepSearch、通义 DeepResearch、Databricks Data Agent 以及 DeepWiki）为代表的深度研究智能体，将搜索、阅读、规划与写作能力协同，实现了从简单问答到自动化复杂技术研究报告生成的架构跃升 [06_llm_theory_and_fundamentals/README.md:31-33]()。

For details, see [Workflow Orchestration and Deep Research](#5.4).

Sources: `06_llm_theory_and_fundamentals/README.md:3-4`, `39-43`, `31-33`

---

