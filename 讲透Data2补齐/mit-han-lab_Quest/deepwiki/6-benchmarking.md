<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/Quest · page 6 Benchmarking · fetched 2026-11-22 -->

# Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/quest_slides.pdf](assets/quest_slides.pdf)
- [scripts/bench_textgen.py](scripts/bench_textgen.py)
- [scripts/example_demo.py](scripts/example_demo.py)
- [scripts/example_textgen.py](scripts/example_textgen.py)
- [scripts/profile_textgen.py](scripts/profile_textgen.py)

</details>



Quest provides two levels of performance measurement: kernel-level benchmarking for individual CUDA operations and end-to-end benchmarking for complete inference pipelines. This page describes the tools and procedures for both levels of performance analysis.

## Overview of Benchmarking Architecture

Quest's benchmarking infrastructure operates at two distinct layers:

```mermaid
flowchart TB
    subgraph "Kernel-Level Benchmarking"
        K1["test_batch_decode"]
        K2["test_batch_prefill"]
        K3["bench_batch_decode"]
        K4["bench_batch_prefill"]
        K5["bench_rope"]
    end
    
    subgraph "End-to-End Benchmarking"
        E1["bench_textgen.py"]
        E2["profile_textgen.py"]
        E3["example_demo.py"]
    end
    
    subgraph "Test Frameworks"
        T1["GoogleTest"]
        T2["NVBench"]
        T3["PyTorch Profiler"]
    end
    
    K1 --> T1
    K2 --> T1
    K3 --> T2
    K4 --> T2
    K5 --> T2
    
    E1 --> T3
    E2 --> T3
    
    T1 --> C1["Correctness Verification"]
    T2 --> C2["Kernel Performance Metrics"]
    T3 --> C3["End-to-End Latency"]
    
    C2 --> R["Performance Reports"]
    C3 --> R
```

Sources: [README.md:76-116](), [kernels/src/test](), [kernels/src/bench](), [scripts/bench_textgen.py](), [scripts/profile_textgen.py]()

## Kernel-Level Benchmarking

Kernel-level benchmarking measures the performance of individual CUDA kernels that implement Quest's core operations. Quest uses GoogleTest for correctness verification and NVBench for performance profiling.

### Correctness Testing with GoogleTest

Before benchmarking performance, verify kernel correctness using the test executables built in `kernels/build/`:

```bash
cd kernels/build
./test_batch_decode
./test_batch_prefill
./test_rope
```

These tests validate that kernel implementations produce correct results by comparing against reference implementations.

**Test Executables**:

| Executable | Tests | Purpose |
|------------|-------|---------|
| `test_batch_decode` | `AppendPagedKVCacheDecode` | Verify decode-phase KV cache updates |
| `test_batch_prefill` | `AppendPagedKVCachePrefill` | Verify prefill-phase KV cache population |
| `test_rope` | `QKApplyRotaryInPlace` | Verify rotary position embeddings |

Sources: [README.md:81-85](), [kernels/src/test]()

### Performance Benchmarking with NVBench

NVBench provides detailed performance metrics for CUDA kernels including throughput, bandwidth utilization, and latency distributions.

#### Running Kernel Benchmarks

Execute specific kernel benchmarks with parameter sweeps:

```bash
cd kernels/build
./bench_batch_decode -a seqlen=4096 -a page_budget=[64,512]
./bench_batch_prefill -a seqlen=[1024,8192] -a num_pages=[64,256]
./bench_rope -a seqlen=[2048,16384]
```

The `-a` flag specifies parameter axes to sweep. NVBench automatically runs the kernel with all combinations of the specified parameters.

**Benchmark Executables**:

| Executable | Kernel Benchmarked | Key Parameters |
|------------|-------------------|----------------|
| `bench_batch_decode` | `AppendPagedKVCacheDecode` | `seqlen`, `page_budget`, `batch_size` |
| `bench_batch_prefill` | `AppendPagedKVCachePrefill` | `seqlen`, `num_pages`, `batch_size` |
| `bench_rope` | `QKApplyRotaryInPlace` | `seqlen`, `num_heads`, `head_dim` |

Sources: [README.md:91-96](), [kernels/src/bench]()

#### Interpreting NVBench Output

NVBench generates detailed performance reports including:

```mermaid
flowchart LR
    A["NVBench Benchmark"] --> B["Throughput<br/>(tokens/sec)"]
    A --> C["Bandwidth<br/>(GB/s)"]
    A --> D["Latency<br/>(ms)"]
    A --> E["Occupancy<br/>(%)"]
    
    B --> F["Performance Report"]
    C --> F
    D --> F
    E --> F
    
    F --> G["Console Output"]
    F --> H["CSV Export"]
```

Example output shows metrics across parameter configurations, allowing identification of optimal kernel configurations.

Sources: [README.md:97-99]()

## End-to-End Benchmarking

End-to-end benchmarking measures the performance of complete inference pipelines, including model loading, KV cache management, and text generation. These benchmarks use PyTorch-level timing and profiling.

### Synthetic Benchmarking with bench_textgen.py

`bench_textgen.py` measures prefill and decode latency using random tensor inputs:

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--model` | Model to benchmark | llama2-7b |
| `--context_len` | Length of context in tokens | 2048 |
| `--decode_len` | Number of tokens to generate | 256 |
| `--page_size` | Size of KV cache pages | 16 |
| `--token_budget` | Maximum tokens to keep in cache | 256 |
| `--iteration` | Number of benchmark iterations | 10 |

#### Benchmark Implementation Flow

```mermaid
sequenceDiagram
    participant Script as "bench_textgen.py"
    participant Model as "quest.LlamaForCausalLM"
    participant QuestCtrl as "model.quest_init()"
    
    Script->>Model: "LlamaForCausalLM.from_pretrained()"
    Script->>QuestCtrl: "quest_init(page_size, max_seq_len, token_budget)"
    
    loop iteration times
        Script->>Script: "torch.cuda.empty_cache()"
        
        Note over Script,Model: Prefill Phase
        Script->>Script: "ts = time.perf_counter()"
        Script->>Model: "model(inputs_embeds=hidden_states[context_len])"
        Script->>Script: "te = time.perf_counter()"
        Script->>Script: "prefill_latency.append(te - ts)"
        
        Note over Script,Model: Decode Phase
        loop decode_len times
            Script->>Script: "ts = time.perf_counter()"
            Script->>Model: "model(inputs_embeds=hidden_states[1])"
            Script->>Script: "te = time.perf_counter()"
            Script->>Script: "decode_latency.append(te - ts)"
        end
        
        Script->>QuestCtrl: "model.quest_clear()"
    end
    
    Script->>Script: "np.mean(prefill_latency), np.mean(decode_latency)"
```

Sources: [scripts/bench_textgen.py:39-106]()

#### Running the Benchmark

Run with default parameters:

```bash
python scripts/bench_textgen.py
```

Run with custom parameters:

```bash
python scripts/bench_textgen.py \
    --model llama2-7b \
    --context_len 4096 \
    --decode_len 128 \
    --page_size 16 \
    --token_budget 1024 \
    --iteration 5
```

**Output Format**: CSV with columns `page_size,token_budget,context_len,decode_len,avg_prefill_latency,avg_decode_latency`

Sources: [scripts/bench_textgen.py:39-106]()

### Detailed Profiling with profile_textgen.py

`profile_textgen.py` uses `torch.profiler` to collect detailed performance traces, capturing CPU and CUDA operations with timing information.

#### Profiler Configuration

```mermaid
flowchart LR
    A["torch.profiler.schedule"] --> B["wait=128"]
    A --> C["warmup=64"]
    A --> D["active=16"]
    A --> E["repeat=1"]
    
    B --> F["profile()<br/>context manager"]
    C --> F
    D --> F
    E --> F
    
    F --> G["ProfilerActivity.CPU"]
    F --> H["ProfilerActivity.CUDA"]
    
    G --> I["Chrome trace JSON"]
    H --> I
```

The schedule configuration controls when profiling starts, how many warmup iterations to skip, and how many iterations to actively profile.

Sources: [scripts/profile_textgen.py:14-19]()

#### Running the Profiler

```bash
python scripts/profile_textgen.py \
    --model llama2-7b \
    --context_len 4096 \
    --token_budget 1024 \
    --page_size 16
```

**Output**: Chrome trace file at `./result/{token_budget}-{page_size}-{context_len}-{decode_len}.json`

**Visualization**: Load the trace file in Chrome's tracing tool (`chrome://tracing/`) to analyze:
- Kernel launch times
- CUDA kernel execution duration
- CPU-GPU synchronization points
- Memory transfer operations
- Attention computation breakdown

Sources: [scripts/profile_textgen.py:96-108]()

### Comparative Benchmarking with example_demo.py

`example_demo.py` provides a side-by-side comparison of Quest against other inference methods using identical prompts and measuring per-token latency.

#### Comparison Architecture

```mermaid
flowchart TB
    subgraph "Model Configurations"
        Q["QuestSpec<br/>quest.LlamaForCausalLM<br/>token_budget=2048"]
        F["FlashSpec<br/>quest.LlamaForCausalLM<br/>token_budget=32768"]
        H["HgSpec<br/>transformers.LlamaForCausalLM<br/>full cache"]
    end
    
    subgraph "Generation Context"
        GC["GenCtx"]
        GC --> P["prompt"]
        GC --> T["tokenizer"]
        GC --> M["model"]
        GC --> L["logits_processor"]
    end
    
    Q --> GC
    F --> GC
    H --> GC
    
    GC --> E["ThreadPoolExecutor"]
    E --> D["Parallel decoding"]
    D --> R["latency_bucket per ctx"]
    R --> A["np.mean(latency_bucket)"]
```

Sources: [scripts/example_demo.py:25-183]()

#### Running Comparative Benchmarks

The demo script requires a prompt file containing long-context input:

```bash
python scripts/example_demo.py
```

**Configuration**: Edit `DemoSpec` in the script to select which methods to compare (QuestSpec, FlashSpec, HgSpec).

**Key Classes**:
- `GenCtx`: Manages generation state including `output_ids`, `logits_processor`, and timing
- `InferSpec`: Dataclass defining model configuration including `func_from_pretrained`, `token_budget`, and sampling parameters

**Timing Implementation**: [scripts/example_demo.py:154-166]() measures per-token latency during decode phase, excluding prefill.

Sources: [scripts/example_demo.py:1-333]()

## Accuracy vs. Efficiency Benchmarking

For benchmarking accuracy alongside efficiency on standardized tasks, Quest provides shell scripts that orchestrate evaluation runs:

### LongBench Evaluation

```bash
bash scripts/longbench.sh
```

Runs Quest on LongBench tasks with token budgets: 512, 1024, 2048, 4096, and baseline (full cache).

### Passkey Retrieval

```bash
bash scripts/passkey.sh
```

Tests passkey retrieval accuracy at different context lengths and token budgets.

These scripts are documented in detail in [LongBench Evaluation](#5.1) and [Passkey Retrieval](#5.2).

Sources: [README.md:58-73]()


## Benchmark Parameters Reference

### Critical Parameters

| Parameter | Scope | Default | Impact |
|-----------|-------|---------|--------|
| `token_budget` | Quest attention | 256-32768 | Controls sparsity level; lower = faster but may reduce quality |
| `page_size` | KV cache | 16 | Granularity of page-based selection |
| `context_len` | Benchmark | 2048 | Input sequence length to test |
| `decode_len` | Benchmark | 256 | Number of tokens to generate |
| `iteration` | Benchmark | 10 | Iterations for statistical averaging |
| `seqlen` | Kernel bench | Variable | Sequence length for kernel profiling |
| `page_budget` | Kernel bench | 64-512 | Number of pages for decode kernel |

Sources: [scripts/bench_textgen.py:41-47](), [scripts/profile_textgen.py:51-55]()

### Parameter Tuning Guidelines

**Token Budget Selection**:
- 256-512: Maximum speedup, suitable for simple tasks
- 1024-2048: Balanced performance/quality
- 4096-8192: High quality, moderate speedup  
- 32768+: Equivalent to full cache (FlashInfer baseline)

**Context Length Testing**:
- <2K tokens: Minimal Quest benefit
- 2K-8K tokens: Moderate speedup (1.5-2x)
- 8K-32K tokens: Significant speedup (2-3x)
- 32K+ tokens: Maximum speedup (up to 7x for attention)

**Page Size Trade-offs**:
- Smaller (8): Fine-grained selection, higher overhead
- Default (16): Balanced granularity and efficiency
- Larger (32+): Lower overhead, coarser selection

Sources: [README.md:76-116]()


## Best Practices

### 1. Control for Variables

- Run benchmarks on the same hardware
- Clear CUDA cache between runs (`torch.cuda.empty_cache()`)
- Use consistent inputs for fair comparison
- Run multiple iterations (10+ recommended)

### 2. Real-world Testing

While synthetic benchmarks are useful, also test with:
- Real prompts from your application
- Diverse context lengths
- Various types of content (code, prose, QA, etc.)

### 3. Memory Profiling

Remember to monitor both latency and memory usage:
- Use `nvidia-smi` to monitor GPU memory
- Consider the peak memory usage during prefill
- Measure memory savings with different token budgets

### 4. Results Interpretation

When interpreting benchmark results:
- Prefill latency may not change significantly with Quest (depends on implementation)
- Decode latency should show substantial improvements
- Consider both average and worst-case (p99) latency
- Account for quality impact when reducing token budget

## Conclusion

Benchmarking Quest properly allows you to find optimal settings for your specific use case, balancing performance gains with quality requirements. By using the provided benchmarking tools and following best practices, you can accurately measure Quest's impact on your inference pipeline.

For detailed performance analysis across different models and tasks, see [Performance Results](#5.3).

---

