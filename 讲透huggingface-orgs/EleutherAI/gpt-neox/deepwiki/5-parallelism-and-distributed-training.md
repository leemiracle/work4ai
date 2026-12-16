<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/gpt-neox · page 5 Parallelism and Distributed Training · fetched 2026-11-18 -->

# Parallelism and Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [megatron/model/__init__.py](megatron/model/__init__.py)
- [megatron/model/gpt2_model.py](megatron/model/gpt2_model.py)
- [megatron/model/transformer.py](megatron/model/transformer.py)
- [megatron/model/utils.py](megatron/model/utils.py)
- [megatron/mpu/__init__.py](megatron/mpu/__init__.py)
- [megatron/mpu/initialize.py](megatron/mpu/initialize.py)
- [megatron/mpu/layers.py](megatron/mpu/layers.py)

</details>



This page provides a comprehensive overview of the distributed training systems in GPT-NeoX. It covers the different parallelism strategies implemented, how they work together, and their code implementations. For details on specific parallelism techniques, see the child pages: [Model Parallelism](#5.1), [Pipeline Parallelism](#5.2), and [DeepSpeed Integration](#5.3).

## Overview

GPT-NeoX implements multiple parallelism strategies to efficiently train large language models across GPU clusters. These strategies work in tandem to overcome the memory and computational limitations of individual GPUs while maintaining training efficiency.

```mermaid
flowchart TD
    subgraph "GPT-NeoX Parallelism System"
        direction LR
        
        subgraph "Model Parallelism"
            TP["Tensor Parallelism"] --> |"splits individual layers"| CPL["ColumnParallelLinear"]
            TP --> |"splits individual layers"| RPL["RowParallelLinear"]
        end
        
        subgraph "Pipeline Parallelism"
            PP["Pipeline Parallelism"] --> |"splits model into stages"| DS_PIPE["DeepSpeed PipelineModule"]
            PP --> |"handles microbatches"| MB["Microbatch Processing"]
        end
        
        subgraph "Data Parallelism"
            DP["Data Parallelism"] --> |"replicates model"| GS["Gradient Synchronization"]
            DP --> |"with ZeRO"| OPT["Memory Optimizations"]
        end
        
        subgraph "Sequence Parallelism"
            SP["Sequence Parallelism"] --> |"splits activations"| ACT["Activation Partitioning"]
        end
        
        MPU["Model Parallel Utility\n(MPU)"] --> |"initializes"| TP
        MPU --> |"initializes"| PP
        MPU --> |"initializes"| DP
        MPU --> |"initializes"| SP
        
        DeepSpeed --> |"implements"| PP
        DeepSpeed --> |"optimizes"| DP
        DeepSpeed --> |"provides"| ZeRO["ZeRO Optimizer"]
        DeepSpeed --> |"provides"| AC["Activation Checkpointing"]
    end
```

Sources:
- [megatron/mpu/initialize.py:53-166]()
- [megatron/model/transformer.py:382-589]()
- [megatron/model/gpt2_model.py:96-181]()

## Parallelism Strategies

GPT-NeoX implements four main forms of parallelism:

1. **Tensor Parallelism (Model Parallelism)**: Divides individual model layers across GPUs
2. **Pipeline Parallelism**: Splits the model vertically into stages, with each stage on different GPUs
3. **Data Parallelism**: Replicates the model across GPUs, each processing different data samples
4. **Sequence Parallelism**: Partitions the sequence dimension of tensors across GPUs

The table below summarizes these parallelism strategies:

| Parallelism Type | What's Distributed | Communication Pattern | Memory Savings | Primary Classes |
|------------------|-------------------|----------------------|----------------|----------------|
| Tensor Parallelism | Layer parameters | All-gather, Reduce-scatter | Parameters | `ColumnParallelLinear`, `RowParallelLinear` |
| Pipeline Parallelism | Model layers | Forward/backward passes | Parameters, Activations | `GPT2ModelPipe`, `PipelineModule` |
| Data Parallelism | Data samples | Gradient all-reduce | Activations* | DeepSpeed data parallel |
| Sequence Parallelism | Activations | All-gather, Reduce-scatter | Activations | `_pre_transformer_block`, `_post_transformer_block` |

*With ZeRO optimization, data parallelism can also reduce parameter memory.

Sources:
- [megatron/mpu/layers.py:383-794]()
- [megatron/model/gpt2_model.py:96-143]()
- [megatron/model/utils.py:414-429]()

## Process Group Management (MPU)

The Model Parallel Utility (MPU) system initializes and manages process groups for different parallelism strategies. These process groups define which GPUs communicate with each other during training.

```mermaid
flowchart TD
    subgraph "Process Group Initialization"
        init["initialize_model_parallel()"] --> model_group["Model Parallel Group\n(Tensor Parallel)"]
        init --> data_group["Data Parallel Group"]
        init --> pipe_group["Pipeline Parallel Group"]
        init --> io_group["I/O Parallel Group"]
        
        world_size["World Size\n(Total GPUs)"] --> |"divided by"| model_size["Model Parallel Size"]
        world_size --> |"divided by"| topo["3D Topology"]
        
        model_group --> MP_func["get_model_parallel_group()"]
        data_group --> DP_func["get_data_parallel_group()"]
        pipe_group --> PP_func["get_pipe_parallel_group()"]
        
        MP_func --> MP_comms["Model Parallel Communications"]
        DP_func --> DP_comms["Data Parallel Communications"]
        PP_func --> PP_comms["Pipeline Parallel Communications"]
    end
```

Sources:
- [megatron/mpu/initialize.py:53-166]()
- [megatron/mpu/initialize.py:169-212]()
- [megatron/mpu/__init__.py:15-60]()

## Tensor Parallelism

Tensor Parallelism (also called Model Parallelism in the codebase) divides individual layers of the model across multiple GPUs. This is implemented through two key classes:

1. `ColumnParallelLinear`: Splits the output dimension of linear layers
2. `RowParallelLinear`: Splits the input dimension of linear layers

### Parallel Linear Layers

```mermaid
graph TD
    subgraph "Tensor Parallelism Implementation"
        input["Input Tensor"] --> CPL["ColumnParallelLinear"]
        CPL --> |"output_parallel"| AG["All-Gather\n(if gather_output=True)"]
        AG --> output["Output Tensor"]
        
        input2["Input Tensor"] --> |"if input_is_parallel=False"| Scatter["Scatter"]
        Scatter --> RPL["RowParallelLinear"]
        RPL --> |"output_parallel"| RS["Reduce\n(if parallel_output=False)"]
        RS --> output2["Output Tensor"]
    end
```

The communication patterns used by these layers are:

- **All-Gather**: Collects outputs from all GPUs in a model parallel group (used in `ColumnParallelLinear`)
- **Reduce**: Sums outputs from all GPUs in a model parallel group (used in `RowParallelLinear`)
- **Scatter**: Distributes inputs across GPUs in a model parallel group (used in `RowParallelLinear`)

Sources:
- [megatron/mpu/layers.py:383-567]()
- [megatron/mpu/layers.py:591-794]()
- [megatron/model/utils.py:414-429]()

### Transformer Implementation

The transformer architecture makes extensive use of tensor parallelism through parallel attention and MLP layers:

```mermaid
graph TD
    subgraph "Parallel Transformer Layer"
        input["Input [s, b, h]"] --> LN1["Input LayerNorm"]
        LN1 --> SA["ParallelSelfAttention"]
        SA --> |"+ residual"| R1["Residual Connection"]
        R1 --> LN2["Post-Attention LayerNorm"]
        LN2 --> PMLP["ParallelMLP"]
        PMLP --> |"+ residual"| R2["Residual Connection"]
        R2 --> output["Output [s, b, h]"]
        
        SA --> |"contains"| QKV["Query-Key-Value\n(ColumnParallelLinear)"]
        SA --> |"contains"| PO["Projection Output\n(RowParallelLinear)"]
        
        PMLP --> |"contains"| FC1["First Projection\n(ColumnParallelLinear)"]
        PMLP --> |"contains"| FC2["Second Projection\n(RowParallelLinear)"]
    end
```

Sources:
- [megatron/model/transformer.py:322-959]()
- [megatron/model/transformer.py:90-187]()
- [megatron/model/transformer.py:962-1245]()

## Pipeline Parallelism

Pipeline parallelism divides the model vertically into stages, with each stage assigned to a different GPU. GPT-NeoX uses DeepSpeed's implementation of pipeline parallelism.

```mermaid
graph TD
    subgraph "Pipeline Parallel Implementation"
        GPT2ModelPipe["GPT2ModelPipe\n(PipelineModule)"] --> |"contains"| specs["Layer Specs"]
        
        subgraph "Layer Specifications"
            embed["Embedding Layer"]
            transf["Transformer Layers"]
            norm["Final LayerNorm"]
            lm_head["LM Head"]
        end
        
        specs --> |"builds"| embed
        specs --> |"builds"| transf
        specs --> |"builds"| norm
        specs --> |"builds"| lm_head
        
        microbatch["Microbatch Processing"] --> |"forward"| F1["Stage 1 Forward"]
        F1 --> |"forward"| F2["Stage 2 Forward"]
        F2 --> |"forward"| F3["Stage 3 Forward"]
        F3 --> |"backward"| B3["Stage 3 Backward"]
        B3 --> |"backward"| B2["Stage 2 Backward"]
        B2 --> |"backward"| B1["Stage 1 Backward"]
    end
```

The pipeline is initialized in `GPT2ModelPipe`, which inherits from DeepSpeed's `PipelineModule`. The model is divided into stages including:
1. Embedding layer
2. Transformer layers
3. Final LayerNorm
4. Language modeling head

Sources:
- [megatron/model/gpt2_model.py:96-143]()
- [megatron/model/gpt2_model.py:183-343]()

## Sequence Parallelism

Sequence Parallelism is a form of tensor parallelism that partitions the sequence dimension across GPUs to reduce memory usage of activations. It's implemented through special communication patterns in the forward and backward passes.

```mermaid
graph TD
    subgraph "Sequence Parallelism"
        input["Input Tensor [s, b, h]"] --> |"partition across sequence dimension"| part["Partitioned Input\n[s/n, b, h]"]
        part --> |"process locally"| comp["Local Computation"]
        comp --> |"gather across sequence dimension"| gather["All-Gather\n(in forward pass)"]
        gather --> |"process"| linear["Linear Layer"]
        linear --> |"partition again"| rs["Reduce-Scatter\n(in backward pass)"]
        rs --> output["Output Tensor"]
    end
```

Key components of sequence parallelism:
- Uses sequence dimension instead of batch dimension for partitioning
- Integrates with existing tensor parallel layers
- Reduces memory usage for activations, which can be a bottleneck in large models

Sources:
- [megatron/model/utils.py:374-412]()
- [megatron/mpu/layers.py:566-584]()
- [megatron/mpu/layers.py:777-794]()

## Data Parallelism and DeepSpeed Integration

GPT-NeoX uses DeepSpeed for data parallelism and various optimizations like ZeRO (Zero Redundancy Optimizer) and activation checkpointing.

```mermaid
graph TD
    subgraph "DeepSpeed Integration"
        DP["Data Parallelism"] --> |"uses"| ZeRO["ZeRO Optimizer"]
        ZeRO --> |"implements"| Sharding["Parameter Sharding"]
        ZeRO --> |"implements"| OffloadCPU["CPU Offloading"]
        ZeRO --> |"implements"| OffloadNVMe["NVMe Offloading"]
        
        Training["Training Loop"] --> |"uses"| ActCheck["Activation Checkpointing"]
        ActCheck --> |"reduces"| MemUsage["Memory Usage"]
        
        Training --> |"uses"| MixedPrec["Mixed Precision Training"]
        MixedPrec --> |"reduces"| CompTime["Computation Time"]
        
        Training --> |"uses"| GradAcc["Gradient Accumulation"]
        GradAcc --> |"increases"| EffBatch["Effective Batch Size"]
    end
```

DeepSpeed's integration provides several benefits:
- ZeRO optimizer for parameter sharding and reduced memory usage
- Activation checkpointing for trading computation for memory
- Efficient communication primitives for large-scale training
- Mixed-precision training for faster computation

Sources:
- [megatron/model/gpt2_model.py:131-143]()
- [megatron/model/transformer.py:1022-1049]()

## Coordination Between Parallelism Strategies

GPT-NeoX coordinates the different parallelism strategies to work together efficiently:

```mermaid
graph TD
    subgraph "Parallelism Coordination"
        world["World Size\n(Total GPUs)"] --> |"divided into"| TP["Tensor Parallel Size"]
        world --> |"divided into"| PP["Pipeline Parallel Size"] 
        world --> |"divided into"| DP["Data Parallel Size"]
        
        constraint["TP * PP * DP = World Size"]
        
        TP --> MPU["MPU Initialization"]
        PP --> MPU
        DP --> MPU
        
        MPU --> |"creates"| model_group["Model Parallel Group"]
        MPU --> |"creates"| pipe_group["Pipeline Parallel Group"]
        MPU --> |"creates"| data_group["Data Parallel Group"]
        
        model_group --> TL["Transformer Layers"]
        pipe_group --> GPT2["GPT2ModelPipe"]
        data_group --> DS["DeepSpeed Optimizer"]
    end
```

The initialization process ensures all parallel strategies are properly coordinated:
- Tensor parallelism splits individual layers
- Pipeline parallelism divides the model vertically
- Data parallelism replicates the model across workers
- Communication groups ensure proper gradient synchronization

Sources:
- [megatron/mpu/initialize.py:53-166]()
- [megatron/model/gpt2_model.py:131-143]()
- [megatron/model/transformer.py:356-367]()

## Communication Patterns

The different parallelism strategies use specific communication patterns to exchange data between GPUs:

| Parallelism Type | Forward Pass | Backward Pass |
|------------------|--------------|--------------|
| Tensor Parallelism (Column) | Local computation, All-gather (optional) | Local grad computation, All-reduce |
| Tensor Parallelism (Row) | Scatter, Local computation, Reduce | Local backward, All-gather gradients |
| Pipeline Parallelism | Send activations to next stage | Send gradients to previous stage |
| Data Parallelism | Local computation | All-reduce gradients |
| Sequence Parallelism | Gather, Local computation | Reduce-scatter gradients |

These communication patterns are implemented in:
- [megatron/mpu/mappings.py]() (not shown in snippets but referenced)
- [megatron/mpu/layers.py:383-794]()

## Configuration and Practical Considerations

When configuring GPT-NeoX for distributed training, there are several important considerations:

1. **Balancing Parallelism Strategies**: 
   - Tensor parallelism reduces parameter memory but increases communication
   - Pipeline parallelism reduces communication but may lead to GPU underutilization
   - Data parallelism is efficient but doesn't help with model size

2. **Memory Hierarchy Optimization**:
   - Use tensor parallelism for memory-bound layers (e.g., attention)
   - Use pipeline parallelism for compute-bound sections
   - ZeRO optimizer can further reduce memory usage

3. **Communication Overhead**:
   - Network topology between GPUs affects performance
   - NVLink connections between GPUs in the same node reduce communication bottlenecks
   - Balance parallel strategies based on your hardware configuration

Sources:
- [megatron/model/utils.py:414-429]()
- [megatron/model/gpt2_model.py:351-380]()

## Summary

GPT-NeoX's distributed training system combines multiple parallelism strategies to efficiently scale language model training to massive model sizes. The key components are:

1. **Model Parallel Utility (MPU)**: Initializes and manages process groups for communication
2. **Tensor Parallelism**: Splits layers across GPUs through `ColumnParallelLinear` and `RowParallelLinear`
3. **Pipeline Parallelism**: Divides the model into stages using DeepSpeed's `PipelineModule`
4. **Data Parallelism**: Replicates models and distributes data using DeepSpeed optimizations
5. **Sequence Parallelism**: Partitions the sequence dimension to reduce activation memory

This integrated approach allows GPT-NeoX to train models with tens or hundreds of billions of parameters on clusters of GPUs.

Sources:
- [megatron/mpu/initialize.py:53-166]()
- [megatron/mpu/layers.py:383-794]()
- [megatron/model/gpt2_model.py:96-181]()
- [megatron/model/transformer.py:322-959]()

---

