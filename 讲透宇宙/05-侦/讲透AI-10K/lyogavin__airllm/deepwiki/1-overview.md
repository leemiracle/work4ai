<!-- source: DeepWiki mcp.deepwiki.com · repo lyogavin/airllm · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [air_llm/README.md](air_llm/README.md)
- [assets/airllm_logo.png](assets/airllm_logo.png)
- [assets/airllm_logo_sm.png](assets/airllm_logo_sm.png)
- [assets/bloome.png](assets/bloome.png)
- [rlhf/README.md](rlhf/README.md)

</details>



AirLLM is a framework designed to optimize inference memory usage for large language models (LLMs), enabling models with 70B+ parameters to run on hardware with limited GPU memory (as little as 4GB VRAM) without requiring quantization, distillation, or pruning that would degrade model performance. Recently, it has extended support to run the **405B Llama3.1** model on as little as **8GB VRAM** [README.md:9]().

For specific installation instructions, see [Installation & Setup](#1.1). For details about memory management techniques, see [Key Features](#1.2).

## System Architecture

AirLLM's architecture is built around the core concept of layer-wise model sharding and optimized memory management. The system provides a unified interface through the `AutoModel` class that automatically detects model types and instantiates the appropriate implementation [README.md:46-47]().

### Code Entity Relationship
The following diagram illustrates how the natural language concept of "Memory Optimization" is implemented through specific code entities and processes.

```mermaid
graph TD
    User["User Code"] -- "AutoModel.from_pretrained()" --> AM["AutoModel Class"]
    
    subgraph "air_llm Package"
        AM -- "Detects Architecture" --> Detector["Model Type Detector"]
        Detector -- "Instantiates" --> Llama["AirLLMLlama2"]
        Detector -- "Instantiates" --> Mixtral["AirLLMMixtral"]
        Detector -- "Instantiates" --> Qwen["AirLLMQWen2"]
        
        Llama -- "Uses" --> Persister["ModelPersister"]
        Persister -- "Splits Weights" --> Shards["Layer Shards on Disk"]
    end
    
    subgraph "Inference Execution"
        Shards -- "Sequential Loading" --> GPU["GPU VRAM (Limited)"]
        GPU -- "Layer Compute" --> Prefetch["Prefetching Logic"]
        Prefetch -- "Overlap I/O" --> Shards
    end
```
Sources: [README.md:89-94](), [README.md:46-49](), [air_llm/README.md:142-143]()

## Key Features

AirLLM enables running large language models on consumer-grade hardware through several innovative techniques:

| Feature | Description |
|---------|-------------|
| **Layer Sharding** | Splits models into individual layers that are loaded into memory only when needed [README.md:87-89](). |
| **Prefetching** | Overlaps computation and I/O for improved performance (10% speed improvement) [README.md:48-49](). |
| **Model Compression** | Optional 4-bit/8-bit block-wise quantization providing up to 3x inference speed improvement [README.md:127-132](). |
| **Platform Support** | Support for macOS (via MLX), Linux, and CPU inference [README.md:36-42](). |
| **Multi-Model Support** | Supports various model architectures including Llama 3.1, ChatGLM, QWen, Baichuan, Mistral, Mixtral, and InternLM [README.md:34-52](). |

Sources: [README.md:34-54](), [air_llm/README.md:136-143]()

## Memory Optimization Approach

AirLLM's core innovation is its approach to memory management, which fundamentally changes how LLMs are loaded and executed. Instead of loading the entire model (which for a 70B model requires ~140GB VRAM in FP16), it loads layers sequentially.

```mermaid
flowchart TD
    Model["Large Model (e.g. Llama 3.1 405B)"] --> Split["layer_shards_saving_path"]
    
    subgraph "Execution Loop"
        Load["Load Layer N to GPU"] --> Compute["Compute Layer N"]
        Compute --> Unload["Unload Layer N"]
        Unload --> LoadNext["Load Layer N+1"]
    end
    
    Split --> Load
    LoadNext --> Load
    
    subgraph "Speed Optimization"
        direction LR
        Prefetch["Prefetching"] -- "Overlap" --> Compute
        Comp["Compression (4bit/8bit)"] -- "Reduce Disk I/O" --> Load
    end
```
Sources: [README.md:9-10](), [README.md:127-132](), [air_llm/README.md:142-143]()

### Compression vs. Quantization
While traditional quantization often impacts accuracy by quantizing both weights and activations, AirLLM's **Model Compression** focuses on the loading bottleneck. It quantizes weights (4-bit or 8-bit) to reduce disk I/O size while maintaining high accuracy [README.md:145-150]().

## Platform-Specific Implementation

AirLLM provides optimized implementations based on the user's platform. For example, it supports **macOS** natively using the **MLX** backend for Apple Silicon [README.md:42](), [air_llm/README.md:145-151](). Recent updates also added support for **CPU inference** [README.md:36]().

## RLHF Integration

AirLLM includes integration with Reinforcement Learning from Human Feedback (RLHF) techniques, particularly **Direct Preference Optimization (DPO)**. This system allows for low-cost RLHF training (e.g., training a 33B model on a single GPU) [rlhf/README.md:14-18]().

| Component | Description |
|-----------|-------------|
| **DPO Loss** | Direct optimization of preference likelihood without a reward model [rlhf/README.md:52-57](). |
| **Anima Models** | Models like Anima 33B-DPO, fine-tuned for better alignment and reasoning [rlhf/README.md:80-82](). |
| **Reference Model** | The SFT model used as a baseline during DPO training [rlhf/README.md:77-78](). |

Sources: [rlhf/README.md:1-18](), [rlhf/README.md:74-79]()

## Configuration Options

When initializing a model via `AutoModel.from_pretrained`, several parameters control behavior:

| Option | Description |
|--------|-------------|
| `compression` | Set to `'4bit'` or `'8bit'` for block-wise quantization [README.md:140-143](). |
| `prefetching` | Boolean to enable overlapping model loading and compute [air_llm/README.md:142](). |
| `layer_shards_saving_path` | Custom path for the decomposed layer files [README.md:157](). |
| `delete_original` | If `True`, deletes the original HF model after sharding to save disk space [air_llm/README.md:143](). |

Sources: [README.md:151-158](), [air_llm/README.md:136-144]()

---

