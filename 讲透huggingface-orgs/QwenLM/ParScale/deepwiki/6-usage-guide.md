<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/ParScale · page 6 Usage Guide · fetched 2026-11-18 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configuration_qwen2_parscale.py](configuration_qwen2_parscale.py)
- [modeling_qwen2_parscale.py](modeling_qwen2_parscale.py)

</details>



This guide explains how to effectively use ParScale models for inference and how to select the appropriate level of parallelism (P value) for your specific requirements. ParScale introduces a third scaling paradigm for language models through parallel computation, offering significant memory and latency advantages compared to conventional parameter scaling.

For theoretical concepts behind ParScale, see [Core Concepts](#2). For details on the system architecture, see [System Architecture](#3).

## Loading ParScale Models

ParScale models are built on the Hugging Face Transformers library and can be loaded like other models. The models support various degrees of parallelism, denoted by P, ranging from 1 to 8.

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

# Load a model with P=4
model_name = "ParScale/ParScale-1.8B-P4"
model = AutoModelForCausalLM.from_pretrained(model_name, trust_remote_code=True).to("cuda")
tokenizer = AutoTokenizer.from_pretrained(model_name)
```

ParScale models are available in different configurations:

| Model Type | Available P Values | Description |
|------------|------------------|-------------|
| Base Models | P1, P2, P4, P8 | Pre-trained on 1T tokens |
| Instruct Models | P1, P2, P4, P8 | Base models fine-tuned on SmolTalk-1M |
| Qwen Continual Models | P2, P4, P8 | Frozen Qwen-2.5-3B with specialized ParScale components |

Sources: [README.md:96-141]()

## Basic Inference

### Text Completion

For basic inference, you can use the model in a standard way:

```python
# Encode input text
inputs = tokenizer.encode("Hello, how are you today?", return_tensors="pt").to("cuda")

# Generate completion
outputs = model.generate(inputs, max_new_tokens=128)[0]
print(tokenizer.decode(outputs))
```

Sources: [README.md:161-171]()

### Working with the ParScale Cache

When P > 1, ParScale uses a specialized caching mechanism called `ParscaleCache` that manages key and value states across multiple parallel streams.

```mermaid
flowchart LR
    subgraph "Inference Process"
        Input["Input Tokens"] --> Repeat["Repeat for P Streams"]
        Repeat --> ParallelProc["Parallel Processing"]
        PrefixK["prefix_k"] --> Cache["ParscaleCache"]
        PrefixV["prefix_v"] --> Cache
        ParallelProc --> Aggregate["Dynamic Aggregation"]
        Cache --> ParallelProc
        Aggregate --> Output["Output Logits"]
    end
```

The cache is automatically initialized with learned prefixes stored in model parameters:

- Each attention layer contains `prefix_k` and `prefix_v` parameters
- These are initialized as the model's ParscaleCache during the first forward pass
- During generation, the cache properly expands to handle beam search

Sources: [modeling_qwen2_parscale.py:133-164](), [modeling_qwen2_parscale.py:182-184](), [modeling_qwen2_parscale.py:616-617]()

## Selecting the Appropriate P Value

The P value represents the number of parallel streams used for processing. Higher P values provide better model quality at the cost of additional computation.

```mermaid
flowchart TD
    Start["Choose P Value"] --> Q1{"Task Type?"}
    Q1 -->|"Reasoning Tasks\n(e.g., coding, math)"| HighP["Higher P Values (4-8)"]
    Q1 -->|"General Tasks"| ModP["Moderate P Values (2-4)"]
    Q1 -->|"Resource-constrained"| LowP["Lower P Values (1-2)"]
    
    HighP --> Perf1["Better reasoning performance\nHigher resource usage"]
    ModP --> Perf2["Balanced performance\nModerate resource usage"]
    LowP --> Perf3["Lower resource utilization\nAcceptable performance"]
```

### Guidelines for P Value Selection:

1. **P=1**: Baseline model, no parallelism - standard operation similar to regular language models
2. **P=2**: Good balance for most general tasks, modest resource increase
3. **P=4**: Recommended for complex reasoning tasks, moderate resource increase
4. **P=8**: Best performance, especially for challenging tasks like coding or math, highest resource usage

The P value directly impacts memory usage and inference latency, but provides a favorable quality-to-resource trade-off compared to parameter scaling.

Sources: [README.md:37-56](), [README.md:96-120]()

## Memory and Latency Considerations

ParScale offers significant efficiency advantages over traditional parameter scaling:

- **Memory Efficiency**: Up to 22x less memory increase compared to parameter scaling for equivalent performance
- **Latency Efficiency**: Up to 6x less latency increase for the same performance improvement

```mermaid
graph LR
    subgraph "Cost Comparison"
        direction TB
        ParScaleP2["ParScale P=2"] -->|"Memory"| Mem2["2-3x less than equivalent\nparameter-scaled model"]
        ParScaleP4["ParScale P=4"] -->|"Memory"| Mem4["8-10x less than equivalent\nparameter-scaled model"]
        ParScaleP8["ParScale P=8"] -->|"Memory"| Mem8["15-22x less than equivalent\nparameter-scaled model"]
        
        ParScaleP2 -->|"Latency"| Lat2["1.5-2x less than equivalent\nparameter-scaled model"]
        ParScaleP4 -->|"Latency"| Lat4["3-4x less than equivalent\nparameter-scaled model"]
        ParScaleP8 -->|"Latency"| Lat8["5-6x less than equivalent\nparameter-scaled model"]
    end
```

To analyze costs for your specific configuration, you can use the provided cost analysis tool:

```bash
python cost_analysis.py --hidden_size 2560 --intermediate_size 13824 --P 2 --batch_size 2
```

Sources: [README.md:74-92]()

## Advanced Usage

### Dynamic ParScale with Frozen Backbone

For the Qwen-based models, you can leverage dynamic ParScale capabilities - using different P values at inference time while keeping the main model parameters frozen:

```python
# Load a model with frozen backbone
model_name = "ParScale/ParScale-Qwen-3B-P4-Python"
model = AutoModelForCausalLM.from_pretrained(model_name, trust_remote_code=True).to("cuda")

# The model has frozen Qwen-2.5-3B parameters with ParScale-specific parameters
# that can be swapped between different P values if needed
```

These models are particularly useful for specialized tasks (like Python code generation) while maintaining the general capabilities of the base model.

Sources: [README.md:123-131]()

### Configuration Parameters

When creating custom ParScale configurations, you can configure several parameters:

```python
from transformers import AutoConfig

config = AutoConfig.from_pretrained("ParScale/ParScale-1.8B-P4")

# Key ParScale parameters
print(f"P value: {config.parscale_n}")
print(f"Prefix token length: {config.parscale_n_tokens}")
print(f"Attention smoothing: {config.parscale_attn_smooth}")
```

Important configuration parameters include:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `parscale_n` | Number of parallel streams | 1 |
| `parscale_n_tokens` | Length of prefix tokens | 48 |
| `parscale_attn_smooth` | Smoothing factor for attention aggregation | 0.01 |

Sources: [configuration_qwen2_parscale.py:149-165]()

## ParScale Model Architecture

ParScale models extend the base Qwen2 architecture with parallel processing capabilities:

```mermaid
classDiagram
    class Qwen2ParScaleForCausalLM {
        +Qwen2Model model
        +forward()
        +generate()
    }
    
    class Qwen2Model {
        +parscale_n
        +aggregate_layer
        +forward()
    }
    
    class Qwen2Attention {
        +prefix_k
        +prefix_v
        +forward()
    }
    
    class ParscaleCache {
        +key_cache
        +value_cache
        +update()
        +get_seq_length()
        +reorder_cache()
    }
    
    Qwen2ParScaleForCausalLM *-- Qwen2Model
    Qwen2Model *-- "n_layers" Qwen2DecoderLayer
    Qwen2DecoderLayer *-- Qwen2Attention
    Qwen2Model -- ParscaleCache: creates when P>1
    Qwen2Attention -- ParscaleCache: provides prefixes
```

Key components:

1. **Input Transformation**: Input tokens are repeated P times for parallel processing
2. **Prefix Parameters**: Each attention layer has `prefix_k` and `prefix_v` parameters (when P > 1)
3. **ParscaleCache**: Manages the key-value states for parallel streams, including learned prefixes
4. **Aggregation Layer**: Dynamically combines outputs from P streams using learned weights

Sources: [modeling_qwen2_parscale.py:133-164](), [modeling_qwen2_parscale.py:555-561](), [modeling_qwen2_parscale.py:680-690]()

## Example Use Cases

### Reasoning-Intensive Tasks

For tasks requiring strong reasoning capabilities (math, coding, logic puzzles):

```python
model_name = "ParScale/ParScale-1.8B-P8"  # Higher P for better reasoning
model = AutoModelForCausalLM.from_pretrained(model_name, trust_remote_code=True).to("cuda")
tokenizer = AutoTokenizer.from_pretrained(model_name)

# Python coding task
prompt = "Write a Python function to find the nth Fibonacci number using dynamic programming:"
inputs = tokenizer.encode(prompt, return_tensors="pt").to("cuda")
outputs = model.generate(inputs, max_new_tokens=200, temperature=0.7)[0]
print(tokenizer.decode(outputs))
```

### Conversational AI

For dialogue tasks, use the instruct-tuned models:

```python
model_name = "ParScale/ParScale-1.8B-P4-Inst"  # Instruct model with P=4
model = AutoModelForCausalLM.from_pretrained(model_name, trust_remote_code=True).to("cuda")
tokenizer = AutoTokenizer.from_pretrained(model_name)

# Conversation example
prompt = "User: Can you explain how neural networks work in simple terms?\nAssistant:"
inputs = tokenizer.encode(prompt, return_tensors="pt").to("cuda")
outputs = model.generate(inputs, max_new_tokens=300)[0]
print(tokenizer.decode(outputs))
```

### Resource-Constrained Environments

For deployment in environments with limited computational resources:

```python
model_name = "ParScale/ParScale-1.8B-P2"  # Lower P for efficiency
model = AutoModelForCausalLM.from_pretrained(model_name, trust_remote_code=True).to("cuda")
tokenizer = AutoTokenizer.from_pretrained(model_name)

# Simple text completion
inputs = tokenizer.encode("Summarize the benefits of renewable energy:", return_tensors="pt").to("cuda")
outputs = model.generate(inputs, max_new_tokens=150)[0]
print(tokenizer.decode(outputs))
```

Sources: [README.md:96-120](), [README.md:161-171]()

## Performance Tips

1. **Batch Size**: For inference efficiency, consider batch size along with P value:
   - Smaller batch sizes work well with higher P values
   - Larger batch sizes may benefit from lower P values

2. **Mixed Precision**: Use half-precision (FP16) or bfloat16 for better efficiency:
   ```python
   model = AutoModelForCausalLM.from_pretrained(
       "ParScale/ParScale-1.8B-P4", 
       trust_remote_code=True,
       torch_dtype=torch.float16
   ).to("cuda")
   ```

3. **Model Selection**: For specific domains (like Python coding), use the specialized models:
   ```python
   model = AutoModelForCausalLM.from_pretrained(
       "ParScale/ParScale-Qwen-3B-P4-Python", 
       trust_remote_code=True
   ).to("cuda")
   ```

Sources: [README.md:123-149]()

---

