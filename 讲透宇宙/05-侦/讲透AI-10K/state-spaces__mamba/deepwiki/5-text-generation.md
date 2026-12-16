<!-- source: DeepWiki mcp.deepwiki.com · repo state-spaces/mamba · page 5 Text Generation · fetched 2026-11-19 -->

# Text Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/benchmark_generation_mamba_simple.py](benchmarks/benchmark_generation_mamba_simple.py)
- [mamba_ssm/utils/generation.py](mamba_ssm/utils/generation.py)

</details>



This document explains the text generation system in the Mamba framework. It covers the core generation components, process flow, sampling strategies, and performance optimizations used for efficient autoregressive inference.

For information about the core model architecture, see [Core Model Architecture](#2), and for selective state space models, see [Selective State Space Operations](#3).

## Core Generation Components

The text generation system consists of several key components that manage state and execution flow:

```mermaid
flowchart TD
    subgraph "State Management"
        A["InferenceParams"] -- "tracks" --> B["seqlen_offset"]
        A -- "stores" --> C["key_value_memory_dict"]
    end

    subgraph "Execution Logic"
        D["decode() Function"] -- "calls" --> E["Model.forward() / step()"]
        D -- "manages" --> F["Generation Loop"]
    end

    subgraph "Post-Processing"
        G["Sampling Strategies"] -- "filters" --> H["Logits"]
        H -- "via" --> I["top_k / top_p / min_p"]
    end

    subgraph "Acceleration"
        J["CUDA Graph Optimizations"] -- "uses" --> K["DecodingCGCache"]
    end

    F --> E
    E --> G
    G --> D
    K --> D
```

The main components include:

1.  **InferenceParams**: A dataclass used to pass and store context during inference, including `max_seqlen`, `max_batch_size`, and the `key_value_memory_dict` which holds the recurrent states for each layer [mamba_ssm/utils/generation.py:17-27]().
2.  **decode()**: The primary entry point for autoregressive decoding, supporting greedy search and various sampling methods [mamba_ssm/utils/generation.py:120-137]().
3.  **Sampling Strategies**: Functions that modify logits in-place to implement filtering techniques like Top-K, Top-P (Nucleus), and Min-P [mamba_ssm/utils/generation.py:37-81]().
4.  **CUDA Graph Optimizations**: Infrastructure for capturing and replaying CUDA graphs to eliminate CPU launch overhead during token-by-token generation [mamba_ssm/utils/generation.py:271-285]().

Sources: [mamba_ssm/utils/generation.py:17-137](), [mamba_ssm/utils/generation.py:271-285]()

## Generation Process Workflow

Mamba models generate text autoregressively. Unlike Transformers which often require re-computing or caching large KV-tensors, Mamba updates a fixed-size recurrent state.

```mermaid
sequenceDiagram
    participant U as "User / Benchmark"
    participant G as "GenerationMixin.generate()"
    participant D as "decode() function"
    participant M as "MambaLMHeadModel"
    participant S as "sample() / Logit Filters"

    U->>G: input_ids, max_length, sampling_params
    G->>D: forward inputs
    
    rect loop [Autoregressive Loop]
        D->>M: model(input_ids, inference_params)
        M-->>D: logits
        D->>S: apply top_k/top_p/temp
        S-->>D: next_token
        D->>D: append next_token to sequence
        D->>D: increment InferenceParams.seqlen_offset
    end

    D-->>G: final sequences
    G-->>U: GenerateDecoderOnlyOutput
```

The `decode` function handles the transition from the "prefill" phase (processing the prompt) to the "token generation" phase. During the generation phase, the model typically uses a specialized `step()` method or a forward pass with `seqlen=1` to update internal states [mamba_ssm/utils/generation.py:170-210]().

Sources: [mamba_ssm/utils/generation.py:120-244](), [benchmarks/benchmark_generation_mamba_simple.py:55-81]()

## Sampling Strategies

Mamba provides several mechanisms to control the randomness and quality of the output:

| Strategy | Function / Parameter | Logic |
| :--- | :--- | :--- |
| **Greedy** | `top_k=1` | Selects `logits.argmax(dim=-1)` [mamba_ssm/utils/generation.py:88-89](). |
| **Top-K** | `modify_logits_for_top_k_filtering` | Sets logits for non-top-k values to `-inf` [mamba_ssm/utils/generation.py:45-48](). |
| **Top-P** | `modify_logits_for_top_p_filtering` | Cumulative probability thresholding (Nucleus sampling) [mamba_ssm/utils/generation.py:53-66](). |
| **Min-P** | `modify_logits_for_min_p_filtering` | Scales threshold based on the maximum logit value [mamba_ssm/utils/generation.py:37-42](). |
| **Penalty** | `modify_logit_for_repetition_penalty` | Scales logits of previously seen tokens [mamba_ssm/utils/generation.py:69-80](). |

These are orchestrated by the `sample()` function, which applies temperature scaling before multinomial sampling [mamba_ssm/utils/generation.py:83-117]().

Sources: [mamba_ssm/utils/generation.py:37-117]()

## Performance Optimizations

To achieve high throughput and low latency, Mamba employs two primary inference optimizations:

### 1. Recurrent State Updates
During inference, Mamba layers avoid full sequence convolutions. Instead, they use specialized kernels like `selective_state_update` to update the SSM state and `causal_conv1d_update` for the convolutional state. This reduces the complexity per token to $O(1)$ with respect to sequence length.

### 2. CUDA Graph Caching
For small batch sizes, the CPU overhead of launching PyTorch kernels can exceed the actual GPU execution time. Mamba uses `DecodingCGCache` to capture the entire decoding step into a CUDA Graph.
*   **Capture**: Occurs during the first few steps of decoding [mamba_ssm/utils/generation.py:330-360]().
*   **Replay**: Subsequent tokens are generated by replaying the graph with updated inputs, bypassing the Python interpreter [mamba_ssm/utils/generation.py:375-385]().

For details, see [CUDA Graph Optimization](#5.2).

Sources: [mamba_ssm/utils/generation.py:271-390](), [benchmarks/benchmark_generation_mamba_simple.py:59-59]()

## API Usage

The high-level API is provided via the `GenerationMixin` (inherited by `MambaLMHeadModel`).

```python
# Example from benchmark_generation_mamba_simple.py
out = model.generate(
    input_ids=input_ids,
    max_length=max_length,
    cg=True,                 # Enable CUDA Graph
    return_dict_in_generate=True,
    output_scores=True,
    temperature=1.0,
    top_k=1                  # Greedy decoding
)
```

The `GenerationMixin` ensures compatibility with Hugging Face's `TextStreamer` for real-time output visualization [mamba_ssm/utils/generation.py:136-154]().

For details on all parameters and return types, see [Generation API](#5.1).

Sources: [mamba_ssm/utils/generation.py:120-154](), [benchmarks/benchmark_generation_mamba_simple.py:55-68]()

---

