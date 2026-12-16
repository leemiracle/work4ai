<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/MiniCPM · page 3 Getting Started · fetched 2026-11-26 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-cn.md](README-cn.md)
- [README.md](README.md)
- [assets/minicpm4/bitcpm4-benchmark.png](assets/minicpm4/bitcpm4-benchmark.png)
- [assets/minicpm4/minicpm4.1_speed.png](assets/minicpm4/minicpm4.1_speed.png)
- [assets/wechat.jpg](assets/wechat.jpg)
- [docs/InfLLM-V2-paper.pdf](docs/InfLLM-V2-paper.pdf)
- [skills/minicpm5-deploy-transformers/SKILL.md](skills/minicpm5-deploy-transformers/SKILL.md)
- [skills/minicpm5-deploy/SKILL.md](skills/minicpm5-deploy/SKILL.md)

</details>



This document provides a quick start guide for downloading, installing, and running basic inference with MiniCPM models. It covers the essential steps to get up and running with your first MiniCPM model, specifically focusing on the latest flagship, **MiniCPM5-1B**.

## Prerequisites

Before getting started, ensure your environment meets the following requirements:

### System Requirements
- **Python**: 3.10 or higher (recommended for latest `transformers` compatibility).
- **GPU**: NVIDIA GPU (CUDA 12.x or 13.x) is recommended. MiniCPM5-1B also supports CPU-only inference.
- **RAM**: Minimum 8GB RAM for the 1B model; 16GB+ recommended for 8B models.

### Basic Dependencies
Install the core libraries required for inference. For MiniCPM5-1B, it is recommended to use the latest versions of `transformers` and `torch`.

```bash
# Recommended for CUDA 13.x hosts
pip install -U "transformers>=5.6,<6" "torch>=2.11" accelerate

# Fallback for CUDA 12.x hosts
pip install -U "transformers==4.57.3" "torch==2.7.1" accelerate
```

Sources: [skills/minicpm5-deploy-transformers/SKILL.md:22-23]()

---

## Model Selection and Download

MiniCPM offers several model variants optimized for different use cases, from 0.5B to 8B parameters.

### Model Family Overview

```mermaid
graph TB
    subgraph "MiniCPM5 Series (Latest)"
        MiniCPM5_1B["MiniCPM5-1B<br/>openbmb/MiniCPM5-1B"]
        MiniCPM5_SFT["MiniCPM5-1B-SFT<br/>openbmb/MiniCPM5-1B-SFT"]
    end
    
    subgraph "MiniCPM4 & SALA Series"
        MiniCPM_SALA["MiniCPM-SALA<br/>(Million-token Context)"]
        MiniCPM4_8B["MiniCPM4.1-8B<br/>(Sparse Attention)"]
        MiniCPM4_05B["MiniCPM4-0.5B<br/>(Ultra-lightweight)"]
    end
    
    subgraph "Specialized Variants"
        BitCPM4["BitCPM4-1B<br/>(Ternary Quantization)"]
        Eagle["Eagle3<br/>(Speculative Decoding)"]
    end
    
    MiniCPM5_1B --> OnDevice["On-device Deployment"]
    MiniCPM_SALA --> LongContext["Long Context (1M+)"]
    MiniCPM4_8B --> HighPerf["High Performance Reasoning"]
    BitCPM4 --> Efficiency["Extreme Efficiency"]
```

### Quick Model Download
Models are hosted on Hugging Face and ModelScope. They are automatically cached when using the `from_pretrained` method in the code.

| Variant | Hugging Face ID | Key Feature |
| :--- | :--- | :--- |
| **MiniCPM5-1B** | `openbmb/MiniCPM5-1B` | Hybrid Reasoning (`` tags and want a faster, direct response, set `enable_thinking: false` in `chat_template_kwargs` [skills/minicpm5-deploy/SKILL.md:71-71]().
2.  **128K Context**: For long-context models, use `--max-model-len 131072` (vLLM) or `-c 131072` (llama.cpp). These models use `rope_theta=5e6` and do not require rope-scaling [skills/minicpm5-deploy/SKILL.md:78-78]().
3.  **Untied lm_head**: MiniCPM5 uses `tie_word_embeddings=false`. Tools assuming tied defaults may drop the `lm_head`, causing output collapse [skills/minicpm5-deploy/SKILL.md:79-79]().

### Sanity Check
You can verify any OpenAI-compatible server deployment with this `curl` command:

```bash
curl http://localhost:PORT/v1/chat/completions \
    -H "Content-Type: application/json" \
    -d '{
        "model": "MiniCPM5-1B",
        "messages": [{"role":"user","content":"1+1=?"}],
        "temperature": 0.7, "top_p": 0.95, "max_tokens": 64,
        "chat_template_kwargs": {"enable_thinking": false}
    }'
```

Sources: [skills/minicpm5-deploy/SKILL.md:55-71]()

## Next Steps

- **High Throughput**: See [vLLM Integration](./4.2.-vLLM-Integration) for production serving.
- **Mac Optimization**: See [MLX Integration](./4.6.-MLX-Integration) for Apple Silicon.
- **Fine-tuning**: See [LoRA Fine-tuning](./5.2.-LoRA-Fine-tuning) to adapt the model to your data.

Sources: [README.md:33-34]()

---

