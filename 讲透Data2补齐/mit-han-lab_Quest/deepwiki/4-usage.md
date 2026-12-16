<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/Quest · page 4 Usage · fetched 2026-11-22 -->

# Usage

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



This page provides practical guidance for using Quest in various scenarios, including basic text generation, interactive demos, and configuration management. It covers the initialization workflow, key parameters, and common usage patterns for Quest-enabled models.

For installation instructions, see [Installation](#1.1). For evaluation procedures, see [Evaluation](#5). For benchmarking and profiling tools, see [Benchmarking](#6).

## Overview

Quest extends Hugging Face Transformers models with query-aware KV cache management. The usage workflow consists of three main steps:

1. **Load a Quest-enabled model** using `quest.LlamaForCausalLM` or `quest.MistralForCausalLM`
2. **Initialize Quest** by calling `quest_init()` with configuration parameters
3. **Generate text** using standard Transformers APIs (`generate()` or manual forward passes)
4. **Clear cache** (optional) with `quest_clear()` between generation sessions

Quest maintains API compatibility with Hugging Face Transformers, allowing existing code to work with minimal modifications. The key difference is the addition of the `quest_init()` call to enable query-aware sparsity.

**Sources:** [README.md:119-127](), [scripts/example_textgen.py:1-41]()

## Basic Usage Pattern

### Model Loading and Initialization

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Quest as "quest.LlamaForCausalLM"
    participant Controller as "InferenceController"
    participant Attn as "QuestAttention"
    
    User->>Quest: "from_pretrained(model_path)"
    Quest-->>User: "model instance"
    User->>Quest: "quest_init(page_size, max_seq_len, token_budget)"
    Quest->>Controller: "create InferenceController"
    Controller->>Attn: "initialize paged KV cache"
    Attn-->>Controller: "cache structures ready"
    Controller-->>Quest: "initialization complete"
    Quest-->>User: "ready for inference"
    
    Note over User,Attn: "Model now uses query-aware sparsity"
```

**Diagram: Quest Model Initialization Flow**

The initialization process creates an `InferenceController` instance that manages the paged KV cache structures across all attention layers.

**Sources:** [scripts/example_textgen.py:21-26](), [scripts/bench_textgen.py:59-69]()

### Basic Text Generation Example

The simplest usage pattern loads a model, initializes Quest, and generates text:

```python
from transformers import AutoTokenizer
import torch
from quest import LlamaForCausalLM

# Load model and tokenizer
model_path = "/path/to/llama-model"
device = torch.device("cuda:0")
dtype = torch.float16

tokenizer = AutoTokenizer.from_pretrained(model_path)
model = LlamaForCausalLM.from_pretrained(
    model_path, 
    device_map=device, 
    torch_dtype=dtype
)

# Initialize Quest with desired parameters
model.quest_init(
    page_size=16,           # Tokens per KV cache page
    max_seq_len=8192,       # Maximum sequence length
    token_budget=1024,      # Active tokens to keep
    device=device,
    dtype=dtype
)

# Generate text using standard Transformers API
prompt = "Your long-context prompt here..."
inputs = tokenizer(prompt, return_tensors="pt").to(device)

generate_ids = model.generate(
    inputs.input_ids,
    max_length=2048,
    use_cache=True
)

output = tokenizer.batch_decode(
    generate_ids, 
    skip_special_tokens=True
)[0]
```

This pattern works for any Quest-enabled model. The `use_cache=True` argument enables KV cache reuse, which Quest manages transparently.

**Sources:** [scripts/example_textgen.py:1-41](), [README.md:119-127]()

## Quest Initialization Parameters

The `quest_init()` method configures Quest's behavior. Understanding these parameters is essential for optimizing the accuracy-efficiency trade-off.

| Parameter | Type | Description | Typical Values |
|-----------|------|-------------|----------------|
| `page_size` | `int` | Number of tokens per KV cache page | `16` (default) |
| `max_seq_len` | `int` | Maximum sequence length to support | `8192`, `32768`, `128000` |
| `token_budget` | `int` | Maximum active tokens to load per layer | `256`, `512`, `1024`, `2048`, `32768` |
| `device` | `torch.device` | Device for KV cache allocation | `torch.device("cuda:0")` |
| `dtype` | `torch.dtype` | Data type for KV cache tensors | `torch.float16`, `torch.bfloat16` |

**Sources:** [scripts/bench_textgen.py:63-69](), [scripts/profile_textgen.py:71-77]()

### Parameter Selection Guidelines

```mermaid
flowchart TD
    Start["Select Quest Parameters"]
    
    Start --> ContextLen["Determine max_seq_len"]
    ContextLen --> PageSize["Set page_size=16"]
    
    PageSize --> BudgetChoice{"Choose token_budget"}
    
    BudgetChoice -->|"Aggressive sparsity"| Budget256["token_budget=256-512<br/>Highest speedup<br/>May lose accuracy"]
    BudgetChoice -->|"Balanced"| Budget1K["token_budget=1024-2048<br/>Good speedup<br/>Minimal accuracy loss"]
    BudgetChoice -->|"Conservative"| Budget32K["token_budget=32768<br/>FlashInfer equivalent<br/>Full accuracy"]
    
    Budget256 --> Validate["Run validation task"]
    Budget1K --> Validate
    Budget32K --> Validate
    
    Validate --> AccCheck{"Acceptable<br/>accuracy?"}
    AccCheck -->|"No"| Increase["Increase token_budget"]
    AccCheck -->|"Yes"| Done["Deploy configuration"]
    
    Increase --> Validate
```

**Diagram: Token Budget Selection Strategy**

The `token_budget` parameter provides the primary accuracy-efficiency trade-off:

- **256-512 tokens**: Maximum speedup (up to 7×), suitable for tasks where approximate attention is acceptable
- **1024-2048 tokens**: Balanced configuration with 2-3× speedup and negligible accuracy loss on most tasks
- **32768 tokens**: Approaches full attention behavior, equivalent to FlashInfer baseline

The `page_size` of 16 is optimal for most scenarios based on GPU memory access patterns. The `max_seq_len` should be set to slightly exceed your longest expected input to account for generation overhead.

**Sources:** [README.md:58-68](), [scripts/bench_textgen.py:46-57]()

## Manual Forward Pass Usage

For more control over the generation process, you can perform manual forward passes rather than using `generate()`:

```python
# Prefill phase: process full input context
input_ids = tokenizer.encode(prompt, return_tensors="pt").to(device)
outputs = model(input_ids, use_cache=True)
past_key_values = outputs.past_key_values

# Decode phase: generate tokens autoregressively
output_tokens = input_ids[0].tolist()
for _ in range(max_new_tokens):
    # Single token input during decode
    next_input = torch.tensor([[output_tokens[-1]]], device=device)
    
    outputs = model(
        next_input, 
        use_cache=True, 
        past_key_values=past_key_values
    )
    
    # Update past_key_values for next iteration
    past_key_values = outputs.past_key_values
    
    # Sample next token
    logits = outputs.logits[:, -1, :]
    next_token = torch.argmax(logits, dim=-1).item()
    
    output_tokens.append(next_token)
    
    if next_token == tokenizer.eos_token_id:
        break
```

This pattern gives you full control over sampling strategies and stopping criteria. Quest automatically handles the prefill vs. decode phases based on input dimensions.

**Sources:** [scripts/example_demo.py:143-174]()

## Cache Management

### Clearing Cache Between Sessions

When processing multiple independent prompts, call `quest_clear()` to reset the KV cache:

```python
# First generation session
outputs1 = model.generate(inputs1, max_length=1024)
model.quest_clear()  # Clear cache

# Second generation session (independent)
outputs2 = model.generate(inputs2, max_length=1024)
model.quest_clear()
```

This ensures each generation starts with an empty cache. Failing to clear between sessions will cause the model to incorrectly treat new prompts as continuations.

**Sources:** [scripts/bench_textgen.py:97](), [scripts/example_demo.py:109]()

### Memory Considerations

Quest allocates KV cache memory during `quest_init()` based on `max_seq_len`:

```
Memory per layer ≈ 2 × num_kv_heads × head_dim × max_seq_len × sizeof(dtype)
```

For Llama-2-7B with `max_seq_len=32768` and `dtype=float16`:
```
Memory per layer = 2 × 32 × 128 × 32768 × 2 bytes = 512 MB
Memory for 32 layers = 16 GB
```

Adjust `max_seq_len` based on available GPU memory and expected input lengths.

**Sources:** [scripts/bench_textgen.py:53-69]()

## Comparing Quest with Baselines

```mermaid
flowchart LR
    subgraph "Quest Configurations"
        Q256["Quest<br/>token_budget=256"]
        Q1K["Quest<br/>token_budget=1024"]
        Q32K["Quest<br/>token_budget=32768"]
    end
    
    subgraph "Baselines"
        HF["HuggingFace<br/>Transformers<br/>(full cache)"]
        FI["FlashInfer<br/>equivalent"]
    end
    
    Q256 -.->|"7× faster"| HF
    Q1K -.->|"2-3× faster"| HF
    Q32K -.->|"≈ equivalent"| FI
    
    Q256 -.->|"high sparsity"| Speed["Speed Priority"]
    Q1K -.->|"balanced"| Balance["Accuracy-Speed Balance"]
    Q32K -.->|"full accuracy"| Accuracy["Accuracy Priority"]
```

**Diagram: Quest Configuration Spectrum**

Quest with `token_budget=32768` behaves similarly to FlashInfer, loading nearly all KV cache pages. This configuration provides a fair baseline for comparing Quest's query-aware selection against uniform dense attention.

**Sources:** [README.md:126-127](), [scripts/example_demo.py:252-294]()

## Usage in Different Scenarios

### Short-Context Generation (< 4K tokens)

For short contexts, Quest provides minimal benefit. Use standard Transformers or set a high token budget:

```python
model.quest_init(
    page_size=16,
    max_seq_len=4096,
    token_budget=4096,  # Load all tokens
    device=device
)
```

### Medium-Context Generation (4K-32K tokens)

This is Quest's sweet spot. Use balanced token budgets:

```python
model.quest_init(
    page_size=16,
    max_seq_len=32768,
    token_budget=1024,  # Good accuracy-speed trade-off
    device=device
)
```

### Long-Context Generation (> 32K tokens)

For very long contexts, aggressive sparsity becomes more beneficial:

```python
model.quest_init(
    page_size=16,
    max_seq_len=128000,
    token_budget=2048,  # Maintain selectivity at scale
    device=device
)
```

**Sources:** [README.md:58-68](), [scripts/bench_textgen.py:42-57]()

## Integration with Existing Code

Quest maintains backward compatibility with Hugging Face Transformers. To migrate existing code:

### Minimal Changes Required

```python
# Before (standard Transformers)
from transformers import LlamaForCausalLM
model = LlamaForCausalLM.from_pretrained(model_path, device_map=device)
outputs = model.generate(inputs, max_length=2048)

# After (Quest)
from quest import LlamaForCausalLM  # Change import
model = LlamaForCausalLM.from_pretrained(model_path, device_map=device)
model.quest_init(page_size=16, max_seq_len=8192, token_budget=1024)  # Add init
outputs = model.generate(inputs, max_length=2048)  # Same API
```

The `generate()` method and other Transformers APIs work identically. Quest operates transparently within the attention mechanism.

**Sources:** [scripts/example_textgen.py:21-30](), [README.md:119-127]()

## Advanced Usage Patterns

### Dynamic Token Budget Adjustment

While not directly supported, you can simulate dynamic budgets by recreating the controller:

```python
# Generate with low budget
model.quest_init(page_size=16, max_seq_len=8192, token_budget=256)
output1 = model.generate(inputs, max_length=1024)

# Generate with high budget
model.quest_init(page_size=16, max_seq_len=8192, token_budget=2048)
output2 = model.generate(inputs, max_length=1024)
```

Note that this reinitializes the cache, so it's only useful for independent generation sessions.

### Batch Processing

Quest currently supports batch size 1. For processing multiple prompts:

```python
prompts = ["Prompt 1", "Prompt 2", "Prompt 3"]
outputs = []

for prompt in prompts:
    inputs = tokenizer(prompt, return_tensors="pt").to(device)
    output = model.generate(inputs.input_ids, max_length=1024)
    outputs.append(output)
    model.quest_clear()  # Clear between prompts
```

**Sources:** [scripts/example_demo.py:300-312](), [scripts/bench_textgen.py:75-97]()

## Common Issues and Solutions

### Issue: CUDA Out of Memory

**Problem:** `torch.cuda.OutOfMemoryError` during `quest_init()`

**Solution:** Reduce `max_seq_len` or use a smaller model:
```python
model.quest_init(
    page_size=16,
    max_seq_len=16384,  # Reduce from 32768
    token_budget=1024,
    device=device
)
```

### Issue: Unexpected Output Quality

**Problem:** Generated text is incoherent or off-topic

**Solution:** Increase `token_budget` to capture more context:
```python
model.quest_init(
    page_size=16,
    max_seq_len=32768,
    token_budget=2048,  # Increase from 256
    device=device
)
```

### Issue: Incorrect Results After Multiple Generations

**Problem:** Second generation continues from first prompt

**Solution:** Always call `quest_clear()` between independent generations:
```python
output1 = model.generate(inputs1, max_length=1024)
model.quest_clear()  # Critical!
output2 = model.generate(inputs2, max_length=1024)
```

**Sources:** [scripts/bench_textgen.py:75-97]()

## Performance Monitoring

### Measuring Generation Speed

Track prefill and decode latencies separately:

```python
import time
import numpy as np

prefill_times = []
decode_times = []

# Prefill timing
t_start = time.perf_counter()
outputs = model(input_ids, use_cache=True)
torch.cuda.synchronize()  # Wait for GPU
t_end = time.perf_counter()
prefill_times.append(t_end - t_start)

# Decode timing (per token)
past_key_values = outputs.past_key_values
for _ in range(num_decode_tokens):
    t_start = time.perf_counter()
    outputs = model(next_input, use_cache=True, past_key_values=past_key_values)
    torch.cuda.synchronize()
    t_end = time.perf_counter()
    decode_times.append(t_end - t_start)

print(f"Avg prefill latency: {np.mean(prefill_times):.4f}s")
print(f"Avg decode latency: {np.mean(decode_times):.4f}s")
```

Always include `torch.cuda.synchronize()` to ensure accurate timing of asynchronous GPU operations.

**Sources:** [scripts/bench_textgen.py:75-103](), [scripts/example_demo.py:154-179]()

### Profiling with PyTorch Profiler

For detailed performance analysis, use `torch.profiler`:

```python
from torch.profiler import profile, ProfilerActivity

with profile(
    activities=[ProfilerActivity.CPU, ProfilerActivity.CUDA],
    record_shapes=True,
    use_cuda=True
) as prof:
    outputs = model.generate(inputs, max_length=1024)

# Export trace for visualization
prof.export_chrome_trace("quest_profile.json")
```

View the trace in `chrome://tracing` to identify bottlenecks.

**Sources:** [scripts/profile_textgen.py:96-108]()

## Next Steps

- For interactive comparison demos, see [Interactive Demo](#4.2)
- For model and dataset configuration files, see [Model Configuration](#4.3)
- For comprehensive accuracy evaluation, see [LongBench Evaluation](#5.1)
- For kernel-level and end-to-end benchmarking, see [Benchmarking](#6)

**Sources:** [README.md:1-156](), [scripts/example_textgen.py:1-41](), [scripts/bench_textgen.py:1-108](), [scripts/example_demo.py:1-333](), [scripts/profile_textgen.py:1-120]()

---

