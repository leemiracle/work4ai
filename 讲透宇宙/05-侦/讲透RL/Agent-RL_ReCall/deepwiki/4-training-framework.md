<!-- source: DeepWiki mcp.deepwiki.com · repo Agent-RL/ReCall · page 4 Training Framework · fetched 2026-12-07 -->

# Training Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl/models/README.md](src/verl/models/README.md)
- [src/verl/models/__init__.py](src/verl/models/__init__.py)

</details>



The training framework provides the core infrastructure for reinforcement learning-based training of tool-augmented language models. This document covers the overall training architecture, model adaptation pipeline, and integration with distributed training systems. The framework is built around the VERL (Versatile Reinforcement Learning) system and integrates with Megatron for scalable distributed training.

For detailed information about the VERL framework architecture and model integration requirements, see [VERL Overview](#4.1). For specifics on distributed training strategies, see [Model Parallelization](#4.2). For checkpoint conversion and management utilities, see [Checkpoint Management](#4.3).

## Framework Architecture

The training framework combines VERL's reinforcement learning capabilities with Megatron's distributed training infrastructure to enable scalable training of large language models with tool reasoning capabilities.

### VERL-Megatron Integration Architecture

```mermaid
graph TB
    subgraph "Training Orchestration"
        PPO["PPO Training Engine"]
        ENV["RL Environment Controller"]
        EXP["Experience Collection"]
    end
    
    subgraph "Model Adaptation Layer"
        ADAPT["HF Model Adapter"]
        PACK["Packed Input Processor"]
        FLASH["Flash Attention Integration"]
    end
    
    subgraph "Distributed Training (Megatron)"
        TP["Tensor Parallel Groups"]
        DP["Data Parallel Groups (FSDP2)"]
        PP["Pipeline Parallel Groups"]
    end
    
    subgraph "External Services"
        SANDBOX["Sandbox Service"]
        RETRIEVER["Retriever Service"]
        WANDB["WandB Logging"]
    end
    
    PPO --> ENV
    ENV --> EXP
    EXP --> ADAPT
    
    ADAPT --> PACK
    PACK --> FLASH
    
    FLASH --> TP
    FLASH --> DP
    FLASH --> PP
    
    ENV --> SANDBOX
    ENV --> RETRIEVER
    PPO --> WANDB
    
    TP --> ENV
    DP --> ENV
    PP --> ENV
```

The framework orchestrates reinforcement learning training through a multi-layered architecture. The PPO training engine manages policy updates while the RL environment controller coordinates with external services for tool execution and information retrieval. The model adaptation layer transforms standard HuggingFace models for efficient distributed training with packed inputs and flash attention.

Sources: [src/verl/models/README.md:1-36]()

## Model Adaptation Pipeline

The framework includes a systematic pipeline for adapting HuggingFace transformer models to work with the distributed training infrastructure and packed input format required for efficient training.

### HuggingFace Model Adaptation Flow

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant HF as "HuggingFace Model"
    participant VERL as "verl/models/hf"
    participant ADAPT as "Model Adapter"
    participant TEST as "Test Suite"
    participant PARALLEL as "Parallelism Layer"
    
    DEV->>HF: "Copy model file"
    HF->>VERL: "model implementation"
    
    DEV->>VERL: "Modify for packed inputs"
    Note over VERL: Remove inference code<br/>Add cu_seqlens support<br/>Integrate flash attention
    
    VERL->>TEST: "Compatibility validation"
    TEST->>TEST: "Compare with HF version"
    
    VERL->>ADAPT: "Apply tensor parallelism"
    Note over ADAPT: PyTorch native TP<br/>Parameter resharding<br/>Input/output hooks
    
    ADAPT->>PARALLEL: "Apply data parallelism"
    Note over PARALLEL: FSDP2 integration<br/>Gradient synchronization
    
    ADAPT->>PARALLEL: "Apply pipeline parallelism"
    Note over PARALLEL: Model stage partitioning<br/>Inter-stage communication
```

The adaptation process follows a structured approach defined in the models directory. Models are first copied from HuggingFace and modified to support packed inputs with flash attention. The framework then applies various parallelism strategies using PyTorch native APIs.

Sources: [src/verl/models/README.md:3-35]()

## Training Components

### Model Input Format

The training framework uses a specialized input format optimized for packed sequence processing:

| Input Component | Shape | Description |
|----------------|-------|-------------|
| `input_ids` | `(total_nnz,)` | Flattened token sequences from all samples |
| `cu_seqlens` | `(total_nnz + 1,)` | Cumulative sequence lengths for packed format |
| `max_seqlen_in_batch` | `int` | Maximum sequence length in the current batch |

This format enables efficient processing of variable-length sequences with flash attention and reduces memory overhead during distributed training.

Sources: [src/verl/models/README.md:10-14]()

### Parallelism Integration

The framework implements a multi-dimensional parallelism strategy:

**Tensor Parallelism**: Uses PyTorch native distributed tensor APIs for parameter sharding across devices. The implementation follows PyTorch's distributed tensor parallel approach with explicit resharding configurations for model parameters and activations.

**Data Parallelism**: Integrates FSDP2 APIs for gradient synchronization and parameter sharding. This provides memory-efficient training by distributing model parameters across the data parallel group.

**Pipeline Parallelism**: Supports model stage partitioning for large models that cannot fit on single devices. This feature uses PyTorch 2.4+ pipeline parallel APIs.

Sources: [src/verl/models/README.md:20-34]()

## Service Integration

The training framework maintains active connections with external services throughout the training process:

```mermaid
graph LR
    subgraph "Training Loop"
        POLICY["Policy Network"]
        CRITIC["Critic Network"] 
        UPDATE["Parameter Updates"]
    end
    
    subgraph "Experience Generation"
        TOOL_EXEC["Tool Execution"]
        INFO_RET["Information Retrieval"]
        REWARD["Reward Calculation"]
    end
    
    subgraph "External APIs"
        SANDBOX_API["sandbox.py Server"]
        RETRIEVER_API["retriever_serving.py"]
    end
    
    POLICY --> TOOL_EXEC
    TOOL_EXEC --> SANDBOX_API
    SANDBOX_API --> REWARD
    
    POLICY --> INFO_RET
    INFO_RET --> RETRIEVER_API
    RETRIEVER_API --> REWARD
    
    REWARD --> CRITIC
    CRITIC --> UPDATE
    UPDATE --> POLICY
```

The training process integrates with the sandbox service for secure Python code execution and the retriever service for Wikipedia search capabilities. These interactions provide the environmental feedback necessary for reinforcement learning training.

Sources: [src/verl/models/README.md:1-36]()

## Framework Requirements

### Model Integration Requirements

To integrate a new model with the training framework, the following modifications are required:

1. **Packed Input Support**: Models must be adapted to process flattened token sequences with cumulative sequence length indicators
2. **Flash Attention**: Integration with flash attention for efficient attention computation with causal masking
3. **Inference Code Removal**: Elimination of KV cache and other inference-specific optimizations that conflict with training
4. **Parallelism Compatibility**: Implementation of tensor, data, and pipeline parallelism hooks using PyTorch native APIs

### Testing Infrastructure

The framework includes comprehensive testing requirements for model adaptations:

- Compatibility validation against original HuggingFace implementations
- Test cases in `tests/models/hf` directory structure
- Performance benchmarking for parallelized versions

Sources: [src/verl/models/README.md:16-18]()

The training framework provides a robust foundation for scaling reinforcement learning training of tool-augmented language models while maintaining compatibility with standard transformer architectures and enabling efficient distributed computation.

---

