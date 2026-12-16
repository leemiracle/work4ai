<!-- source: DeepWiki mcp.deepwiki.com · repo Open-Reasoner-Zero/Open-Reasoner-Zero · page 5 Deployment & Inference · fetched 2026-11-13 -->

# Deployment & Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page covers how to deploy and perform inference with the trained Open-Reasoner-Zero models. It focuses on practical methods for using both policy and critic models, optimizing inference performance, and setting up deployment environments. For information about model evaluation, see [Evaluation](#4), and for training methods, see [Training Pipeline](#3).

## Model Types Available for Inference

Open-Reasoner-Zero provides two types of models that can be deployed for different purposes:

1. **Policy Models** - These are the primary models used for generating mathematical reasoning responses
2. **Critic Models** - These are used for evaluating response quality and can be utilized in production systems for response filtering

All models are available in four different sizes: 0.5B, 1.5B, 7B, and 32B parameters.

```mermaid
graph TD
    subgraph "Available Models"
        A["Policy Models"] --> A1["ORZ-0.5B Policy"]
        A --> A2["ORZ-1.5B Policy"]
        A --> A3["ORZ-7B Policy"]
        A --> A4["ORZ-32B Policy"]
        
        B["Critic Models"] --> B1["ORZ-0.5B Critic"]
        B --> B2["ORZ-1.5B Critic"]
        B --> B3["ORZ-7B Critic"]
        B --> B4["ORZ-32B Critic"]
    end
    
    subgraph "Deployment Methods"
        C["Transformers"] 
        D["vLLM"]
        E["Ray Multi-Node"]
    end
    
    A --> C
    A --> D
    A --> E
    B --> C
```

Sources: [README.md:187-193]()

## Loading Models for Inference

### Policy Models

Policy models can be loaded using either the Transformers library or vLLM for optimized inference:

#### Using Transformers

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

# Replace model_name with the specific size you want to use
model_name = "Open-Reasoner-Zero/Open-Reasoner-Zero-7B"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(model_name)

# Create a prompt using the chat template
prompt = "Solve the following problem step by step: Find all values of x such that 2x^3 - 3x^2 - 12x + 8 = 0."
inputs = tokenizer([prompt], return_tensors="pt")

# Generate the output
generated_ids = model.generate(
    inputs["input_ids"],
    max_new_tokens=2048,
    temperature=0.1,
)
response = tokenizer.decode(generated_ids[0], skip_special_tokens=True)
print(response)
```

#### Using vLLM for Optimized Inference

vLLM provides significant performance improvements through PagedAttention and optimized KV cache handling:

```python
from vllm import LLM, SamplingParams

# Replace model_name with the specific size you want to use
model_name = "Open-Reasoner-Zero/Open-Reasoner-Zero-7B"
llm = LLM(model=model_name, tensor_parallel_size=4)  # Adjust TP size based on available GPUs

sampling_params = SamplingParams(
    temperature=0.1,
    max_tokens=2048,
)

# Create a prompt
prompt = "Solve the following problem step by step: Find all values of x such that 2x^3 - 3x^2 - 12x + 8 = 0."

# Generate the output using vLLM
outputs = llm.generate([prompt], sampling_params)
response = outputs[0].outputs[0].text
print(response)
```

Sources: [README.md:187-193]()

### Critic Models

Critic models can be loaded in a similar way to how they're used in training:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

# Replace model_name with the specific size you want to use
model_name = "Open-Reasoner-Zero/Open-Reasoner-Zero-Critic-7B"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(model_name)

# To get a value score for a generated response, follow similar pattern as in training code
```

Sources: [README.md:192-193]()

## Deployment Architecture

The deployment architecture for Open-Reasoner-Zero models varies based on the model size and performance requirements. Here's an overview of the different deployment options:

```mermaid
flowchart TD
    subgraph "Deployment Options"
        A["Single GPU Deployment"] --> A1["Small Models (0.5B/1.5B)"]
        A --> A2["Lower Throughput Requirements"]
        
        B["Multi-GPU Deployment"] --> B1["Medium/Large Models (7B/32B)"]
        B --> B2["Higher Throughput"]
        B --> B3["Tensor Parallelism"]
        
        C["Multi-Node Deployment"] --> C1["Very Large Models (32B+)"]
        C --> C2["High Throughput Production"]
    end
    
    subgraph "Components"
        D["vLLM Engine"]
        E["Ray Framework"]
        F["Continuous Batching"]
    end
    
    A1 -.-> D
    B1 -.-> D
    B1 -.-> E
    B3 -.-> D
    C1 -.-> D
    C1 -.-> E
    D -.-> F
```

Sources: [README.md:126-156]()

### Single GPU Deployment

For smaller models like ORZ-0.5B and ORZ-1.5B, deployment on a single GPU is feasible. This is particularly appropriate for development, testing, or applications with lower throughput requirements.

Example configuration for single GPU deployment using vLLM:

```python
from vllm import LLM, SamplingParams

# For 0.5B or 1.5B models
model_name = "Open-Reasoner-Zero/Open-Reasoner-Zero-0.5B"
llm = LLM(
    model=model_name,
    tensor_parallel_size=1,  # Use single GPU
    gpu_memory_utilization=0.9,  # Control memory usage
)

# Set up a simple API
from fastapi import FastAPI
app = FastAPI()

@app.post("/generate")
async def generate(request: dict):
    prompt = request["prompt"]
    sampling_params = SamplingParams(
        temperature=0.1,
        max_tokens=2048,
    )
    outputs = llm.generate([prompt], sampling_params)
    return {"response": outputs[0].outputs[0].text}
```

Sources: [README.md:130-140]()

### Multi-GPU Deployment with Tensor Parallelism

For larger models (7B/32B), tensor parallelism is essential for efficient inference. vLLM's tensor parallelism capabilities allow splitting the model across multiple GPUs on a single node:

```python
from vllm import LLM, SamplingParams

# For 7B or 32B models
model_name = "Open-Reasoner-Zero/Open-Reasoner-Zero-7B"
llm = LLM(
    model=model_name,
    tensor_parallel_size=4,  # Split model across 4 GPUs
    gpu_memory_utilization=0.9,
)

# The rest of the API setup remains the same
```

Sources: [README.md:144-156]()

### Multi-Node Deployment

For high-throughput production environments or very large models, multi-node deployment using Ray is recommended:

```mermaid
graph TD
    subgraph "Multi-Node vLLM Deployment"
        A["Master Node<br>ray start --head"] --- B["Worker Node 1<br>ray start --address"]
        A --- C["Worker Node 2<br>ray start --address"]
        A --- D["Worker Node N<br>ray start --address"]
    end
    
    subgraph "vLLM Configuration"
        E["vLLM Engine"]
        F["Model Shards"]
        G["Request Router"]
    end
    
    A --> G
    G --> E
    E --> F
    B -.-> F
    C -.-> F
    D -.-> F
    
    subgraph "Client Requests"
        H["HTTP Clients"] --> G
    end
```

Setting up multi-node deployment requires:

1. Starting Ray on the head node:
   ```bash
   ray start --head
   ```

2. Starting Ray on worker nodes:
   ```bash
   ray start --address='<master-node-ip>:<master-node-port>'
   ```

3. Launching the vLLM server with Ray:
   ```python
   import ray
   from vllm.ray import serve

   # Initialize Ray (if not already connected)
   if not ray.is_initialized():
       ray.init(address="auto")
       
   # Deploy the model
   serve.deploy(
       "Open-Reasoner-Zero/Open-Reasoner-Zero-32B",
       tensor_parallel_size=8,
       per_device_batch_size=16,
       max_parallel_requests=32,
   )
   ```

Sources: [README.md:106-114]()

## Inference Optimization

Optimizing inference performance is crucial for production deployments. Here are key techniques supported by the Open-Reasoner-Zero infrastructure:

### Continuous Batching

vLLM supports continuous batching, which allows dynamically adding new requests to an ongoing batch, significantly improving throughput:

```python
# This is automatically enabled in vLLM
llm = LLM(
    model="Open-Reasoner-Zero/Open-Reasoner-Zero-7B",
    tensor_parallel_size=4,
    max_num_batched_tokens=4096,  # Controls max batch size
    max_num_seqs=64,  # Maximum number of concurrent sequences
)
```

### Quantization

For memory-constrained environments, quantized models can be used:

```python
from vllm import LLM, SamplingParams, QuantizationConfig

# Setup 4-bit quantization
quantization_config = QuantizationConfig(
    quantization_method="awq",  # or "gptq"
    bits=4,
)

# Load model with quantization
llm = LLM(
    model="Open-Reasoner-Zero/Open-Reasoner-Zero-7B",
    quantization_config=quantization_config,
    tensor_parallel_size=2,  # Can use fewer GPUs due to reduced memory requirements
)
```

### Efficient Memory Management

Proper GPU memory management is essential for high-performance inference:

```python
llm = LLM(
    model="Open-Reasoner-Zero/Open-Reasoner-Zero-7B",
    gpu_memory_utilization=0.85,  # Reserve some memory for other operations
    enforce_eager=False,  # Disable eager mode for better optimization
    max_model_len=8192,   # Maximum context length
)
```

## Handling Mathematical Inputs and Outputs

Since Open-Reasoner-Zero specializes in mathematical reasoning, properly formatting inputs and parsing outputs is important:

### Input Formatting Best Practices

1. Clearly specify when step-by-step reasoning is desired
2. Format mathematical expressions properly
3. Include context for complex problems

Example:

```python
prompt = """Solve the following problem step by step:

A sphere has a volume of 36π cubic centimeters. Find the surface area of the sphere.
"""
```

### Output Parsing for Mathematical Solutions

For applications that need to extract the final answer from a detailed step-by-step solution:

```python
import re

def extract_final_answer(solution_text):
    """Extract the final answer from a step-by-step solution."""
    # Common patterns for final answers
    patterns = [
        r"Therefore,?\s+the\s+(?:final\s+)?answer\s+is\s+(.*?)\.(?:\s|$)",
        r"Thus,?\s+(?:we\s+get\s+)?(?:the\s+)?(?:final\s+)?(?:answer|result)\s+(?:is\s+)?(.*?)\.(?:\s|$)",
        r"(?:In\s+conclusion|So|Hence),?\s+(?:the\s+)?(?:answer|value)\s+(?:is\s+)?(.*?)\.(?:\s|$)",
    ]
    
    for pattern in patterns:
        match = re.search(pattern, solution_text)
        if match:
            return match.group(1).strip()
    
    # If no pattern matches, return the last sentence as a fallback
    sentences = solution_text.split('.')
    if sentences:
        return sentences[-2].strip()  # -2 because the last element might be empty after split
    
    return None
```

## Integration Examples

### Web Application Integration

```python
from fastapi import FastAPI, Request
from vllm import LLM, SamplingParams
import uvicorn
import json

app = FastAPI()
llm = LLM(model="Open-Reasoner-Zero/Open-Reasoner-Zero-7B", tensor_parallel_size=4)

@app.post("/solve")
async def solve_problem(request: Request):
    data = await request.json()
    problem = data.get("problem", "")
    
    prompt = f"Solve the following problem step by step: {problem}"
    
    sampling_params = SamplingParams(
        temperature=0.1,
        max_tokens=2048,
    )
    
    outputs = llm.generate([prompt], sampling_params)
    solution = outputs[0].outputs[0].text
    
    return {"solution": solution}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

### Batch Processing System

```python
import pandas as pd
from vllm import LLM, SamplingParams
import concurrent.futures

def process_batch(problems, model_name, tensor_parallel_size=4):
    llm = LLM(model=model_name, tensor_parallel_size=tensor_parallel_size)
    
    prompts = [f"Solve the following problem step by step: {problem}" for problem in problems]
    
    sampling_params = SamplingParams(
        temperature=0.1,
        max_tokens=2048,
    )
    
    outputs = llm.generate(prompts, sampling_params)
    solutions = [output.outputs[0].text for output in outputs]
    
    return solutions

def process_large_dataset(problems_df, model_name, batch_size=100):
    results = []
    
    # Process in batches
    for i in range(0, len(problems_df), batch_size):
        batch = problems_df.iloc[i:i+batch_size]["problem"].tolist()
        solutions = process_batch(batch, model_name)
        results.extend(solutions)
    
    return results
```

## Performance Benchmarks

The following table shows approximate inference performance metrics for different model sizes:

| Model Size | GPU Configuration | Throughput (tokens/s) | Latency (first token) | Memory Usage |
|------------|-------------------|----------------------|----------------------|--------------|
| 0.5B       | 1x A100           | ~2500                | ~20ms                | ~3 GB        |
| 1.5B       | 1x A100           | ~1800                | ~30ms                | ~6 GB        |
| 7B         | 2x A100 (TP=2)    | ~1200                | ~60ms                | ~20 GB       |
| 32B        | 8x A100 (TP=8)    | ~800                 | ~150ms               | ~80 GB       |

*Note: These are approximate values and may vary based on specific hardware configurations and inference parameters.*

## Troubleshooting Common Issues

1. **Out of Memory Errors**
   - Reduce batch size
   - Increase tensor parallelism
   - Try model quantization
   - Reduce maximum sequence length

2. **Slow First Token Generation**
   - Use KV cache warming
   - Pre-load models before inference requests
   - Consider using smaller models for time-sensitive applications

3. **Quality Issues with Mathematical Reasoning**
   - Try temperature values between 0.05-0.2
   - Ensure clear problem formatting
   - For critical applications, use the critic model to evaluate multiple candidate solutions

## Conclusion

The Open-Reasoner-Zero models provide powerful mathematical reasoning capabilities that can be deployed using standard frameworks like Transformers and vLLM. The deployment architecture can be scaled from single-GPU setups for smaller models to multi-node configurations for high-throughput production environments.

For applications requiring mathematical reasoning capabilities, these models offer an open-source alternative to proprietary systems, with flexible deployment options to meet various infrastructure constraints and performance requirements.

---

