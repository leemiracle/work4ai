<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/x-attention · page 4 Evaluation and Benchmarking · fetched 2026-11-22 -->

# Evaluation and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/run_hunyuan.sh](scripts/run_hunyuan.sh)
- [xattn/src/utils.py](xattn/src/utils.py)

</details>



This page documents the comprehensive evaluation framework used to validate XAttention's performance across multiple domains including language modeling, video understanding, video generation, and computational efficiency. The evaluation system supports both standalone XAttention testing and integrated HunyuanVideo assessment.

For specific HunyuanVideo evaluation procedures, see [HunyuanVideo Evaluation](#4.2). For detailed evaluation data and metrics, see [Evaluation Data and Metrics](#4.3). For benchmark overview, see [Benchmark Overview](#4.1).

## Evaluation Architecture

The XAttention evaluation framework consists of multiple benchmark systems, each with specific configurations and parameters designed to test different aspects of the attention mechanism.

```mermaid
graph TD
    subgraph "XAttention Core"
        XattnCore["Xattention_prefill()"]
        XattnParams["stride, threshold, block_size"]
    end
    
    subgraph "Language Model Benchmarks"
        RULER["RULER Benchmark"]
        LongBench["LongBench"]
        RulerScript["run_ruler.sh"]
        LongBenchScript["run_longbench.sh"]
    end
    
    subgraph "Video & Multimodal Benchmarks"
        VLLM["VLLM QwenVL-2-7B"]
        HunyuanVideo["HunyuanVideo VBench"]
        VLLMScript["run_vllms.sh"]
        HunyuanScript["run_hunyuan.sh"]
    end
    
    subgraph "Performance Benchmarks"
        EfficiencyTest["attention_speedup.py"]
        DemoScript["run_demo.sh"]
    end
    
    XattnCore --> RULER
    XattnCore --> LongBench
    XattnCore --> VLLM
    XattnCore --> HunyuanVideo
    XattnCore --> EfficiencyTest
    
    RULER --> RulerScript
    LongBench --> LongBenchScript
    VLLM --> VLLMScript
    HunyuanVideo --> HunyuanScript
    
    XattnParams -.-> RulerScript
    XattnParams -.-> VLLMScript
    XattnParams -.-> HunyuanScript
```

**Sources:** [README.md:98-149](), [scripts/run_hunyuan.sh:1-6]()

## Benchmark Configuration Matrix

Each benchmark uses specific parameter configurations optimized for different evaluation scenarios:

| Benchmark | Model/Domain | Stride (S) | Threshold (τ) | Block Size | Context Length | Key Parameters |
|-----------|--------------|------------|---------------|------------|----------------|----------------|
| RULER | Language Models | 8, 16 | - | 128 | Variable | Long-context evaluation |
| LongBench | Language Models | - | - | 128 | Variable | Comprehensive LLM testing |
| VLLM | QwenVL-2-7B | 16 | 0.9 | 128 | Up to 1 hour video | 1 fps frame rate |
| HunyuanVideo | Video Generation | 8 | 0.9, 0.95 | 128 | Video sequences | VBench integration |
| Efficiency | Attention Speedup | Variable | Variable | 128 | 8k-256k tokens | Performance measurement |
| Demo | Llama-3-8B-Instruct | 16 | - | 128 | Up to 4.3M tokens | Single A100 GPU |

**Sources:** [README.md:100-129](), [scripts/run_hunyuan.sh:3]()

## Evaluation Workflow

The evaluation process follows a structured workflow that ensures consistent testing across all benchmarks:

```mermaid
graph LR
    subgraph "Setup Phase"
        EnvSetup["Environment Setup"]
        ModelPrep["Model Preparation"]
        ConfigValidation["Configuration Validation"]
    end
    
    subgraph "Execution Phase"
        RulerExec["bash scripts/run_ruler.sh"]
        LongBenchExec["bash scripts/run_longbench.sh"]
        VLLMExec["bash scripts/run_vllms.sh"]
        HunyuanExec["bash scripts/run_hunyuan.sh"]
        EfficiencyExec["python eval/efficiecy/attention_speedup.py"]
    end
    
    subgraph "Core Functions"
        XattnPrefill["Xattention_prefill()"]
        UtilFunctions["create_causal_mask(), find_blocks_chunked()"]
        BlockSparseattn["block_sparse_attn_func()"]
    end
    
    subgraph "Results Collection"
        RulerResults["RULER Scores"]
        LongBenchResults["LongBench Metrics"]
        VLLMResults["Video Understanding Scores"]
        HunyuanResults["VBench Evaluation"]
        SpeedupResults["Acceleration Measurements"]
    end
    
    EnvSetup --> ModelPrep
    ModelPrep --> ConfigValidation
    ConfigValidation --> RulerExec
    ConfigValidation --> LongBenchExec
    ConfigValidation --> VLLMExec
    ConfigValidation --> HunyuanExec
    ConfigValidation --> EfficiencyExec
    
    RulerExec --> XattnPrefill
    LongBenchExec --> XattnPrefill
    VLLMExec --> XattnPrefill
    HunyuanExec --> XattnPrefill
    EfficiencyExec --> XattnPrefill
    
    XattnPrefill --> UtilFunctions
    UtilFunctions --> BlockSparseattn
    
    RulerExec --> RulerResults
    LongBenchExec --> LongBenchResults
    VLLMExec --> VLLMResults
    HunyuanExec --> HunyuanResults
    EfficiencyExec --> SpeedupResults
```

**Sources:** [README.md:98-149](), [xattn/src/utils.py:3-43](), [xattn/src/utils.py:44-192]()

## Key Evaluation Components

### Core Attention Functions

The evaluation framework relies on several core functions from the XAttention system:

- **`Xattention_prefill()`**: Main attention function used across all benchmarks
- **`create_causal_mask()`**: Generates causal attention masks for transformer models [xattn/src/utils.py:3-43]()
- **`find_blocks_chunked()`**: Selects relevant attention blocks based on threshold or count [xattn/src/utils.py:44-192]()

### Benchmark Execution Scripts

Each benchmark category has dedicated execution scripts:

- **`scripts/run_ruler.sh`**: Executes RULER benchmark with S=8,16 configurations
- **`scripts/run_longbench.sh`**: Runs comprehensive LongBench evaluation
- **`scripts/run_vllms.sh`**: Tests video understanding on QwenVL-2-7B
- **`scripts/run_hunyuan.sh`**: Evaluates HunyuanVideo with VBench integration [scripts/run_hunyuan.sh:1-6]()
- **`eval/efficiecy/attention_speedup.py`**: Measures computational performance

### Parameter Configuration

The evaluation system supports flexible parameter configuration:

| Parameter | Type | Purpose | Range |
|-----------|------|---------|--------|
| `stride` | int | Block selection stride | 8, 16 |
| `threshold` | float | Attention weight threshold | 0.9, 0.95 |
| `block_size` | int | Attention block size | 128 (default) |
| `chunk_size` | int | Processing chunk size | 2048 (default) |
| `use_triton` | bool | Enable Triton kernels | true/false |

**Sources:** [README.md:77-90](), [README.md:100-129]()

## Performance Measurement

The evaluation framework includes comprehensive performance measurement capabilities:

```mermaid
graph TD
    subgraph "Efficiency Testing"
        SpeedupTest["attention_speedup.py"]
        TokenRange["8k-256k tokens"]
        AccelMeasurement["Up to 13.5x speedup"]
    end
    
    subgraph "Attention Breakdown"
        PatternSelection["Pattern Selection Time"]
        ComputeTime["Attention Computation Time"]
        MemoryUsage["Memory Usage Analysis"]
    end
    
    subgraph "Comparative Analysis"
        XattnPerf["XAttention Performance"]
        FlashAttnPerf["FlashAttention Baseline"]
        VanillaAttnPerf["Vanilla Attention Baseline"]
    end
    
    SpeedupTest --> TokenRange
    TokenRange --> AccelMeasurement
    
    SpeedupTest --> PatternSelection
    SpeedupTest --> ComputeTime
    SpeedupTest --> MemoryUsage
    
    AccelMeasurement --> XattnPerf
    AccelMeasurement --> FlashAttnPerf
    AccelMeasurement --> VanillaAttnPerf
```

**Sources:** [README.md:131-149]()

The evaluation system demonstrates XAttention's effectiveness across multiple domains while maintaining compatibility with existing transformer architectures and providing detailed performance analytics for optimization and comparison purposes.

---

