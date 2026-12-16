<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/stripedhyena · page 5 Optimizations · fetched 2026-12-02 -->

# Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [configs/7b-sh-32k-v1.yml](configs/7b-sh-32k-v1.yml)
- [csrc/README.md](csrc/README.md)

</details>



This page provides an overview of optimization techniques used in the StripedHyena model architecture. It focuses on architectural design choices, performance improvements, and memory efficiency strategies that make StripedHyena competitive with state-of-the-art Transformer models while offering unique advantages in terms of scaling and inference speed.

For detailed information about custom kernels used in StripedHyena, see [Custom Kernels](#5.1). For specifics on numerical precision handling, see [Numerical Precision](#5.2).

## Optimization Architecture Overview

StripedHyena employs a hybrid architecture with several optimization-focused design choices:

```mermaid
flowchart TD
    subgraph "StripedHyena Optimization Architecture"
        A["Model Architecture"] --> B["Performance Optimizations"]
        A --> C["Memory Optimizations"]
        
        B --> D["Hybrid Design"]
        B --> E["Custom Kernels"]
        B --> F["Prefill Mechanisms"]
        
        D --> G["Rotary Attention"]
        D --> H["Hyena Filters"]
        
        E --> I["FlashAttention-v2"]
        E --> J["FusedRMSNorm"]
        E --> K["FlashFFTConv/FlashDepthwise"]
        
        F --> L["FFT-based Prefill"]
        F --> M["Recurrence-based Prefill"]
        
        C --> N["Efficient Caching"]
        C --> O["Recurrent State Tracking"]
    end
```

Sources: [README.md:13-14](), [configs/7b-sh-32k-v1.yml:39-48]()

## Core Performance Strategies

StripedHyena achieves its performance through several complementary strategies:

| Optimization Strategy | Description | Benefit |
|---|---|---|
| Hybrid Architecture | Combines rotary attention with Hyena blocks | Leverages specialization of each layer type |
| Efficient Recurrent Mode | Uses state tracking for autoregressive generation | Enables processing sequences >500k tokens on a single GPU |
| Custom Kernel Integration | Utilizes specialized CUDA kernels | Improves computational efficiency |
| Flexible Prefill Mechanisms | Offers different prefill strategies based on needs | Optimizes for either speed or memory usage |
| Targeted Computation | Hyena layers handle bulk processing, attention provides targeted recall | Better scaling than pure attention models |

The model offers significant performance advantages:
- Low latency and faster decoding than Transformers
- Higher throughput for text generation
- Approximately 3x faster training and finetuning at long context lengths (131k tokens)
- Improved scaling laws over state-of-the-art architectures

Sources: [README.md:13-19](), [configs/7b-sh-32k-v1.yml:16-17]()

## Memory Efficiency

StripedHyena achieves memory efficiency through carefully designed components:

```mermaid
flowchart TD
    subgraph "Memory Efficiency Components"
        A["Memory Optimization"] --> B["State Size Management"]
        A --> C["Split Strategy Options"]
        A --> D["Prefill Mechanisms"]
        
        B --> E["Recurrent State Tracking"]
        B --> F["state_size: 2 per channel"]
        
        C --> G["column_split_hyena: true"]
        C --> H["column_split: false"]
        
        D --> I["FFT-based Prefill"]
        D --> J["Recurrence-based Prefill"]
        
        I --> K["Lower latency"]
        J --> L["Lower memory usage"]
    end
```

Key memory optimization parameters:
- `state_size: 2` (Number of states in the recurrence per channel)
- `column_split_hyena: True` (Split strategy for channels)
- `hyena_filter_groups: 1` (Number of groups in grouped Hyena)
- `prefill_style: fft` (Default prefill mechanism)

The model supports different prefill strategies that can be selected based on the use case:
- FFT-based prefill: Default and faster option for most prompts
- Recurrence-based prefill: Uses less memory for very long prompts

Sources: [configs/7b-sh-32k-v1.yml:16-17](), [configs/7b-sh-32k-v1.yml:24-26](), [README.md:79-81]()

## Custom Kernel Integration

StripedHyena integrates various custom kernels to achieve optimal performance:

```mermaid
flowchart LR
    subgraph "Custom Kernel Configuration"
        A["StripedHyena Model"] --> B["Required Kernels"]
        A --> C["Compatible Kernels"]
        A --> D["Unreleased Kernels"]
        
        B --> E["FlashAttention-v2"]
        B --> F["FusedRMSNorm"]
        
        C --> G["FlashDepthwise"]
        C --> H["FlashFFTConv"]
        
        D --> I["LaughingHyena"]
    end
```

The configuration settings for kernel usage:
```
use_flash_attn: True      # Required
use_flash_rmsnorm: True   # Required
use_flash_depthwise: False # Compatible
use_flashfft: False       # Compatible
use_laughing_hyena: False # Unreleased
```

These kernels are critical for the model's performance, with FlashAttention-v2 and FusedRMSNorm being required for proper operation. The kernel dependencies are also frozen to specific commit hashes for reproducibility (FlashFFTConv: `b0e1fcf`).

Sources: [configs/7b-sh-32k-v1.yml:39-48](), [csrc/README.md:3-4]()

## Inference Optimizations

StripedHyena implements several inference-specific optimizations:

| Optimization | Description | Configuration |
|---|---|---|
| Cached Generation | Stores intermediate states for efficient autoregressive generation | `--cached_generation` flag |
| Prefill Styles | Different approaches for initial sequence processing | `prefill_style: fft` or `recurrence` |
| Batch Size Control | Limits maximum batch size for memory management | `max_batch_size: 1` |
| Sequence Length Control | Configurable maximum sequence length | `max_seqlen: 32768` |
| Model Parallelism | Options for model and pipeline parallelism | `model_parallel_size: 1`, `pipe_parallel_size: 1` |

The model can handle extremely long sequences, with the ability to generate beyond 500,000 tokens on a single 80GB GPU using the recurrent mode.

Sources: [README.md:16](), [configs/7b-sh-32k-v1.yml:28-36](), [README.md:73-81]()

## Architecture-Specific Optimizations

The StripedHyena architecture contains optimizations specific to its hybrid design:

```mermaid
flowchart TD
    subgraph "Architecture-Specific Optimizations"
        A["StripedHyena Model"] --> B["Attention Layers"]
        A --> C["Hyena Layers"]
        
        B --> D["Rotary Embeddings"]
        B --> E["Multi-Head Attention"]
        
        C --> F["Short Filter (FIR)"]
        C --> G["Long Filter (IIR)"]
        
        D --> H["rotary_emb_base: 500000"]
        E --> I["num_attention_heads: 32"]
        E --> J["proj_groups: 4 (GQA)"]
        
        F --> K["short_filter_length: 3"]
        F --> L["short_filter_bias: true"]
        G --> M["Recurrent State Tracking"]
    end
```

Key architectural optimizations include:
- Strategic placement of attention and Hyena layers: Attention layers at specified indices (odd indices from 1-31) and Hyena layers at other indices (even indices 0-32)
- Grouped Query Attention (GQA) with 4 groups for efficiency
- Short FIR filters (length 3) with bias for local processing
- Specialized initialization methods for MLP layers

Sources: [configs/7b-sh-32k-v1.yml:6-7](), [configs/7b-sh-32k-v1.yml:9-10](), [configs/7b-sh-32k-v1.yml:13-14](), [configs/7b-sh-32k-v1.yml:22]()

## Code-to-Optimization Mapping

The following diagram maps key optimization features to their corresponding code entities:

```mermaid
flowchart LR
    subgraph "Code-to-Optimization Mapping"
        A["configs/7b-sh-32k-v1.yml"] --> B["use_flash_attn: True"]
        A --> C["use_flash_rmsnorm: True"]
        A --> D["prefill_style: fft"]
        A --> E["state_size: 2"]
        
        F["generate.py"] --> G["--cached_generation"]
        F --> H["--prompt_file"]
        
        I["csrc/"] --> J["FlashFFTConv"]
        I --> K["FlashAttention-v2"]
        
        L["Optimization Mechanisms"] --> M["Efficient Inference"]
        L --> N["Memory Efficiency"]
        L --> O["Computational Efficiency"]
        
        B --> O
        C --> O
        D --> M
        E --> N
        G --> M
        H --> M
        J --> O
        K --> O
    end
```

Sources: [configs/7b-sh-32k-v1.yml:44-45](), [configs/7b-sh-32k-v1.yml:52](), [README.md:73-76](), [csrc/README.md:3-4]()

## Performance Benefits

The optimization techniques in StripedHyena provide several measurable performance benefits:

1. **Long Context Processing**: The ability to handle context lengths up to 500k tokens on a single 80GB GPU
2. **Training Efficiency**: 3x faster training and finetuning at 131k context length compared to Transformers
3. **Inference Speed**: Lower latency and faster decoding than comparable Transformer models
4. **Scaling Efficiency**: Improved scaling laws over state-of-the-art architectures like Transformer++

For benchmarking model correctness, the following `lm-evaluation-harness` (10-shot) scores are provided:
- arc_challenge: 0.570 (acc norm)
- hellaswag: 0.816 (acc norm)
- winogrande: 0.735 (acc)

Sources: [README.md:16-20](), [README.md:100-105]()

## Troubleshooting Optimization Issues

Some optimization-related issues may occur when using StripedHyena:

1. **Flash Attention Issues**: Can be resolved by reinstalling the latest version of `flash_attn` (ensure version >= 2.0.0)
2. **Precision Problems**: Ensure that `poles` and `residues` remain in `float32` precision for stability
3. **Memory Errors with Long Prompts**: Switch from `prefill_style: fft` to `prefill_style: recurrence` to reduce memory usage at the cost of speed

Sources: [README.md:112-116](), [README.md:79-81]()

---

