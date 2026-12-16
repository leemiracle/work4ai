<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/Quest · page 8 Reference · fetched 2026-11-22 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/quest_slides.pdf](assets/quest_slides.pdf)

</details>



## Purpose and Scope

This section provides comprehensive reference documentation for the Quest framework. It serves as a technical reference for developers and researchers using or extending Quest, including:

- Supported model architectures and their configurations
- Complete configuration parameter reference
- Related research projects and their relationship to Quest
- Licensing information

For practical usage examples, see [Quick Start](#1.2) and [Usage](#4). For implementation details of specific components, see [Core Architecture](#2) and [Implementation Details](#3).

---

## Reference Organization

The reference documentation is organized into four subsections:

| Section | Title | Content |
|---------|-------|---------|
| [8.1](#8.1) | Supported Models | Model families (Llama-3.1, Mistral-v0.3, LongChat, Yarn) with context lengths and compatibility details |
| [8.2](#8.2) | Configuration Reference | Complete parameter documentation for `quest_init`, token_budget, page_size, chunk_size, and model settings |
| [8.3](#8.3) | Related Work | Projects and papers that Quest builds upon or compares against (H2O, TOVA, StreamingLLM, FlashInfer) |
| [8.4](#8.4) | License | MIT License terms and conditions |

---

## Configuration-to-Code Mapping

The following diagram illustrates how Quest's configuration parameters map to specific code entities and data structures throughout the codebase:

```mermaid
graph TB
    subgraph "Configuration Parameters"
        TokenBudget["token_budget<br/>(256-32768)"]
        PageSize["page_size<br/>(default: 16)"]
        ChunkSize["chunk_size<br/>(default: 16)"]
        ModelPath["model_path<br/>(HF model ID)"]
        MaxSeqLen["max_seq_len<br/>(context window)"]
    end
    
    subgraph "Python Layer"
        QuestInit["quest_init()"]
        QuestAttn["quest.models.QuestAttention"]
        GenerateFunc["model.generate()"]
    end
    
    subgraph "Data Structures"
        PagedKV["paged_kv_t<br/>kernels/include/paged_kv.cuh"]
        MinMaxMeta["min/max metadata<br/>per page"]
        CriticalityMap["page criticality scores"]
    end
    
    subgraph "CUDA Kernels"
        AppendDecode["AppendPagedKVCacheDecode<br/>kernels/src/append_paged_kv_kernel.cu"]
        AppendPrefill["AppendPagedKVCachePrefill<br/>kernels/src/append_paged_kv_kernel.cu"]
        RoPE["QKApplyRotaryInPlace<br/>kernels/src/rope_kernel.cu"]
    end
    
    subgraph "Evaluation Scripts"
        Passkey["scripts/passkey.sh"]
        LongBench["scripts/longbench.sh"]
        PPL["scripts/ppl_eval.sh"]
        BenchE2E["scripts/bench_efficiency_e2e.sh"]
    end
    
    TokenBudget --> QuestInit
    PageSize --> QuestInit
    ChunkSize --> QuestInit
    ModelPath --> QuestInit
    MaxSeqLen --> QuestInit
    
    QuestInit --> QuestAttn
    QuestAttn --> PagedKV
    QuestAttn --> CriticalityMap
    
    PagedKV --> AppendDecode
    PagedKV --> AppendPrefill
    PageSize --> PagedKV
    MinMaxMeta --> PagedKV
    
    TokenBudget --> CriticalityMap
    CriticalityMap --> AppendDecode
    
    QuestInit --> GenerateFunc
    GenerateFunc --> RoPE
    
    QuestInit -.->|"configured by"| Passkey
    QuestInit -.->|"configured by"| LongBench
    QuestInit -.->|"configured by"| PPL
    QuestInit -.->|"configured by"| BenchE2E
```

**Sources:** [README.md:1-156](), [kernels/include/paged_kv.cuh]() (referenced), [quest/models/QuestAttention.py]() (referenced)

---

## Model Support Architecture

The following diagram shows the supported model families and their integration points within the Quest codebase:

```mermaid
graph LR
    subgraph "Model Families"
        Llama31["Llama-3.1-8B-Instruct<br/>Llama-3.1-70B-Instruct<br/>(128K context)"]
        Mistral["Mistral-7B-Instruct-v0.3<br/>(32K context)"]
        LongChat["LongChat-7B-v1.5-32K<br/>(32K context)"]
        Yarn["Yarn-Llama-2-7B-128K<br/>(128K context)"]
    end
    
    subgraph "Model Implementation"
        LlamaModel["quest.models.llama.LlamaForCausalLM"]
        MistralModel["quest.models.mistral.MistralForCausalLM"]
        QuestAttnLlama["quest.models.llama.LlamaQuestAttention"]
        QuestAttnMistral["quest.models.mistral.MistralQuestAttention"]
    end
    
    subgraph "Base Components"
        HFTransform["transformers.LlamaForCausalLM<br/>transformers.MistralForCausalLM"]
        FlashAttn2["flash_attn.flash_attn_func"]
        QuestOps["quest.ops._kernels<br/>(PyBind extension)"]
    end
    
    subgraph "Configuration Files"
        M2P["configs/model2path.json"]
        M2L["configs/model2maxlen.json"]
        EvalConfig["evaluation scripts"]
    end
    
    Llama31 --> LlamaModel
    LongChat --> LlamaModel
    Yarn --> LlamaModel
    Mistral --> MistralModel
    
    LlamaModel --> QuestAttnLlama
    MistralModel --> QuestAttnMistral
    
    QuestAttnLlama --> FlashAttn2
    QuestAttnMistral --> FlashAttn2
    QuestAttnLlama --> QuestOps
    QuestAttnMistral --> QuestOps
    
    LlamaModel --> HFTransform
    MistralModel --> HFTransform
    
    M2P -.->|"maps model names"| LlamaModel
    M2P -.->|"maps model names"| MistralModel
    M2L -.->|"defines limits"| LlamaModel
    M2L -.->|"defines limits"| MistralModel
    
    EvalConfig -.->|"uses"| M2P
    EvalConfig -.->|"uses"| M2L
```

**Sources:** [README.md:9-10](), [README.md:58-59](), [quest/models/llama.py]() (referenced), [quest/models/mistral.py]() (referenced), [configs/]() (referenced from high-level diagrams)

---

## Related Projects and Dependencies

Quest builds upon and compares against several key projects in the long-context LLM inference ecosystem:

```mermaid
graph TB
    subgraph "Quest Components"
        QuestCore["Quest Framework<br/>query-aware sparsity"]
        QuestKernels["Quest CUDA Kernels<br/>kernels/src/"]
        QuestEval["Quest Evaluation<br/>evaluation/"]
    end
    
    subgraph "Baseline Methods"
        H2O["H2O<br/>Heavy-Hitter Oracle<br/>github.com/FMInference/H2O"]
        TOVA["TOVA<br/>Multi-State RNNs<br/>github.com/schwartz-lab-NLP/TOVA"]
        StreamingLLM["StreamingLLM<br/>Attention Sinks<br/>github.com/mit-han-lab/streaming-llm"]
    end
    
    subgraph "Infrastructure Libraries"
        FlashInfer["FlashInfer<br/>Kernel Library<br/>3rdparty/flashinfer"]
        FlashAttn["Flash Attention 2<br/>pip: flash-attn==2.6.3"]
        Raft["libraft<br/>GPU Algorithms<br/>3rdparty/raft"]
        PyBind["pybind11<br/>Python Bindings<br/>3rdparty/pybind"]
    end
    
    subgraph "Testing & Profiling"
        NVBench["NVBench<br/>CUDA Profiling<br/>3rdparty/nvbench"]
        GTest["googletest<br/>C++ Testing<br/>3rdparty/googletest"]
        PyTest["pytest<br/>Python Testing"]
    end
    
    subgraph "Evaluation Frameworks"
        LMEval["lm_eval<br/>Perplexity & Zero-shot<br/>EleutherAI/lm-evaluation-harness"]
        LongBenchData["LongBench Dataset"]
        PG19["PG-19 Dataset"]
    end
    
    QuestCore --> QuestKernels
    QuestCore --> QuestEval
    
    QuestKernels --> FlashInfer
    QuestKernels --> Raft
    QuestKernels --> PyBind
    
    QuestCore --> FlashAttn
    
    QuestKernels --> NVBench
    QuestKernels --> GTest
    QuestCore --> PyTest
    
    QuestEval --> LMEval
    QuestEval --> LongBenchData
    QuestEval --> PG19
    
    QuestEval -.->|"compares against"| H2O
    QuestEval -.->|"compares against"| TOVA
    QuestEval -.->|"compares against"| StreamingLLM
    
    QuestEval -.->|"uses FlashInfer<br/>as baseline"| FlashInfer
```

**Sources:** [README.md:145-156](), [kernels/3rdparty/]() (referenced), [quest/ops/3rdparty/]() (referenced)

---

## Evaluation Scripts Reference

Quest provides a comprehensive suite of evaluation scripts for accuracy and efficiency testing:

| Script | Purpose | Configuration | Output |
|--------|---------|---------------|--------|
| `scripts/passkey.sh` | Passkey retrieval evaluation | Token budget, depth ratio, model | Accuracy at various context depths |
| `scripts/longbench.sh` | LongBench benchmark suite | 6 tasks, 5 configurations | Accuracy scores per task |
| `scripts/ppl_eval.sh` | PG-19 perplexity evaluation | Sliding window, sequence length | Perplexity metric |
| `scripts/bench_efficiency_e2e.sh` | End-to-end efficiency | Token budget sweep | Latency, throughput |
| `scripts/bench_kernels.sh` | Kernel-level performance | Page budget, sequence length | Kernel timing |
| `scripts/example_textgen.py` | Interactive text generation | Custom prompts | Generated text |
| `scripts/example_demo.py` | TUI comparison demo | Multiple backends | Side-by-side comparison |

**Sources:** [README.md:58-126]()

---

## Kernel and Operator Reference

The following table maps high-level operations to their CUDA kernel implementations and Python bindings:

| Operation | CUDA Kernel | Python Binding | Test File | Benchmark File |
|-----------|-------------|----------------|-----------|----------------|
| Append KV (Decode) | `AppendPagedKVCacheDecode` | `quest.ops._kernels.append_paged_kv_decode` | `kernels/src/test/test_batch_decode.cu` | `kernels/src/bench/bench_batch_decode.cu` |
| Append KV (Prefill) | `AppendPagedKVCachePrefill` | `quest.ops._kernels.append_paged_kv_prefill` | `kernels/src/test/test_batch_prefill.cu` | `kernels/src/bench/bench_batch_prefill.cu` |
| RoPE (Decode) | `QKApplyRotaryInPlace` | `quest.ops._kernels.apply_rope` | `kernels/src/test/test_rope_kernel.cu` | `kernels/src/bench/bench_rope_kernel.cu` |
| RoPE (Prefill) | `QKApplyRotaryInPlace` | `quest.ops._kernels.apply_rope_prefill` | `kernels/src/test/test_rope_kernel.cu` | `kernels/src/bench/bench_rope_kernel.cu` |

**Usage Pattern:**
```python
# Python operator usage (referenced from quest.models.QuestAttention)
from quest.ops import _kernels

# Decode phase
_kernels.append_paged_kv_decode(
    k_tensor, v_tensor, paged_kv, 
    page_indices, page_budget
)

# Prefill phase
_kernels.append_paged_kv_prefill(
    k_tensor, v_tensor, paged_kv,
    sequence_lengths
)
```

**Sources:** [README.md:79-96](), [kernels/src/test/]() (referenced), [kernels/src/bench/]() (referenced), [quest/ops/csrc/]() (referenced)

---

## Citation and Paper

Quest is described in the following research paper:

**Title:** Quest: Query-Aware Sparsity for Efficient Long-Context LLM Inference

**Authors:** Jiaming Tang, Yilong Zhao, Kan Zhu, Guangxuan Xiao, Baris Kasikci, Song Han

**Year:** 2024

**ArXiv:** [2406.10774](https://arxiv.org/abs/2406.10774)

**BibTeX:**
```bibtex
@misc{tang2024quest,
      title={Quest: Query-Aware Sparsity for Efficient Long-Context LLM Inference}, 
      author={Jiaming Tang and Yilong Zhao and Kan Zhu and Guangxuan Xiao and Baris Kasikci and Song Han},
      year={2024},
      eprint={2406.10774},
      archivePrefix={arXiv},
      primaryClass={cs.CL}
}
```

**Additional Materials:**
- Paper: [https://arxiv.org/abs/2406.10774](https://arxiv.org/abs/2406.10774)
- Poster: [assets/quest_poster.pdf]()
- Slides: [assets/quest_slides.pdf]()

**Sources:** [README.md:3](), [README.md:134-143]()

---

## Quick Reference: Common Operations

### Initializing Quest

```python
from quest import quest_init

# Initialize Quest with specific token budget
model = quest_init(
    model_path="meta-llama/Meta-Llama-3.1-8B-Instruct",
    token_budget=2048,      # Controls KV cache sparsity
    page_size=16,           # Tokens per page
    chunk_size=16,          # RoPE processing chunk size
    device="cuda"
)
```

### Running Evaluations

```bash
# Passkey retrieval
bash scripts/passkey.sh

# LongBench accuracy
bash scripts/longbench.sh

# Perplexity on PG-19
bash scripts/ppl_eval.sh

# End-to-end efficiency
bash scripts/bench_efficiency_e2e.sh
```

### Building Kernels

```bash
# Build CUDA kernels
cd kernels && mkdir build && cd build
cmake .. && make -j

# Build Python operators
cd quest/ops && bash setup.sh

# Test kernel correctness
cd kernels/build && ./test_batch_decode

# Benchmark kernel performance
cd kernels/build && ./bench_batch_decode -a seqlen=4096
```

**Sources:** [README.md:19-56](), [README.md:58-73](), [README.md:76-96]()

---

## See Also

- [Supported Models](#8.1) - Complete list of supported model families and their specifications
- [Configuration Reference](#8.2) - Detailed parameter documentation and tuning guidelines
- [Related Work](#8.3) - In-depth comparison with H2O, TOVA, StreamingLLM, and other methods
- [License](#8.4) - Full MIT License text and usage terms

---

