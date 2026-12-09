<!-- source: DeepWiki mcp.deepwiki.com · repo databricks/megablocks · page 6 Training and Integration · fetched 2026-11-28 -->

# Training and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exp/dmoe/dmoe_125m_8gpu.sh](exp/dmoe/dmoe_125m_8gpu.sh)
- [exp/moe/moe_125m_8gpu.sh](exp/moe/moe_125m_8gpu.sh)
- [exp/moe/moe_356m_8gpu.sh](exp/moe/moe_356m_8gpu.sh)
- [exp/moe/moe_46m_8gpu.sh](exp/moe/moe_46m_8gpu.sh)

</details>



This section provides a comprehensive overview of how to train models with MegaBlocks and how it integrates with existing frameworks. For detailed information on specific MoE layer implementations, refer to [Mixture of Experts (MoE)](#2.1) and [Dropless Mixture of Experts (dMoE)](#2.2).

## Megatron-LM Integration

MegaBlocks integrates with Megatron-LM for training large language models with Mixture of Experts architectures. This integration enables leveraging Megatron-LM's distributed training capabilities while utilizing MegaBlocks' efficient MoE and dMoE implementations.

### Integration Architecture

MegaBlocks Integration with Megatron-LM
```mermaid
flowchart TD
    subgraph "MegaBlocks Components"
        MoE["MoE Layers"]
        dMoE["dMoE Layers"]
        ExpertParallelism["Expert Parallelism"]
        LoadBalancing["Load Balancing Loss"]
    end
    
    subgraph "Megatron-LM Components"
        PretrainGPT["pretrain_gpt.py"]
        Parallelism["Distributed Training"]
        ModelArchitecture["Model Architecture"]
    end
    
    subgraph "Training Process"
        TrainingScripts["Training Scripts<br>(e.g., moe_125m_8gpu.sh)"]
        ConfigParams["Configuration Parameters"]
        Checkpointing["Model Checkpointing"]
        Evaluation["Model Evaluation"]
    end
    
    TrainingScripts -- "Invokes" --> PretrainGPT
    ConfigParams -- "Configures" --> PretrainGPT
    
    PretrainGPT -- "Initializes" --> ModelArchitecture
    ModelArchitecture -- "Includes" --> MoE
    ModelArchitecture -- "Includes" --> dMoE
    
    Parallelism -- "Utilizes" --> ExpertParallelism
    
    MoE -- "Applies" --> LoadBalancing
    dMoE -- "Applies" --> LoadBalancing
    
    PretrainGPT -- "Manages" --> Checkpointing
    PretrainGPT -- "Manages" --> Evaluation
```

Sources: [exp/dmoe/dmoe_125m_8gpu.sh:159-167](), [exp/moe/moe_125m_8gpu.sh:163-171]()

The integration works by calling Megatron-LM's `pretrain_gpt.py` script with specific configuration arguments that enable and configure MoE functionality. The training scripts provided in MegaBlocks pass the appropriate arguments to set up MoE layers, expert parallelism, and other MegaBlocks-specific features.

## Training Scripts

MegaBlocks provides training scripts for various model sizes and configurations. These scripts are located in the `exp/` directory, with separate subdirectories for standard MoE (`moe/`) and dropless MoE (`dmoe/`) models.

### Training Script Structure

Training Script Components and Flow
```mermaid
flowchart TD
    subgraph "Script Parameters"
        ExpDir["Experiment Directory"]
        TrainingSteps["Training Steps"]
        NumExperts["Number of Experts"]
        CapacityFactor["Capacity Factor (MoE only)"]
        TopK["Top-K Experts"]
        LossWeight["Load Balancing Loss Weight"]
        BatchSize["Micro Batch Size"]
    end
    
    subgraph "Configuration Categories"
        MoeArgs["MOE_ARGUMENTS"]
        DistributedArgs["DISTRIBUTED_ARGUMENTS"]
        ModelArgs["MODEL_ARGUMENTS"]
        TrainingArgs["TRAINING_ARGUMENTS"]
        DataArgs["DATA_ARGUMENTS"]
        ComputeArgs["COMPUTE_ARGUMENTS"]
        CheckpointArgs["CHECKPOINT_ARGUMENTS"]
        EvalArgs["EVALUATION_ARGUMENTS"]
    end
    
    subgraph "Execution"
        Torchrun["torchrun"]
        PretrainGPT["third_party/Megatron-LM/pretrain_gpt.py"]
        TrainingLog["train.log"]
    end
    
    ExpDir -- "Sets" --> CheckpointArgs
    TrainingSteps -- "Sets" --> TrainingArgs
    NumExperts -- "Sets" --> MoeArgs
    CapacityFactor -- "Sets" --> MoeArgs
    TopK -- "Sets" --> MoeArgs
    LossWeight -- "Sets" --> MoeArgs
    BatchSize -- "Sets" --> TrainingArgs
    
    MoeArgs -- "Passed to" --> Torchrun
    DistributedArgs -- "Passed to" --> Torchrun
    ModelArgs -- "Passed to" --> PretrainGPT
    TrainingArgs -- "Passed to" --> PretrainGPT
    DataArgs -- "Passed to" --> PretrainGPT
    ComputeArgs -- "Passed to" --> PretrainGPT
    CheckpointArgs -- "Passed to" --> PretrainGPT
    EvalArgs -- "Passed to" --> PretrainGPT
    
    Torchrun -- "Executes" --> PretrainGPT
    PretrainGPT -- "Outputs to" --> TrainingLog
```

Sources: [exp/dmoe/dmoe_125m_8gpu.sh:1-167](), [exp/moe/moe_125m_8gpu.sh:1-171]()

### Available Training Scripts

MegaBlocks provides scripts for training models of different sizes:

| Script | Model Type | Parameter Count | Description |
|--------|------------|-----------------|-------------|
| `exp/moe/moe_46m_8gpu.sh` | MoE | 46M | Small model (6 layers, hidden size 512) |
| `exp/moe/moe_125m_8gpu.sh` | MoE | 125M | Medium model (12 layers, hidden size 768) |
| `exp/moe/moe_356m_8gpu.sh` | MoE | 356M | Large model (24 layers, hidden size 1024) |
| `exp/dmoe/dmoe_125m_8gpu.sh` | dMoE | 125M | Medium model (12 layers, hidden size 768) |

Sources: [exp/moe/moe_46m_8gpu.sh:40-41](), [exp/moe/moe_125m_8gpu.sh:40-41](), [exp/moe/moe_356m_8gpu.sh:40-41](), [exp/dmoe/dmoe_125m_8gpu.sh:35-36]()

## Configuration Parameters

The training scripts configure multiple aspects of the training process through different parameter groups:

### MoE Configuration

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `--moe-num-experts` | Number of experts in the MoE layer | 64 |
| `--moe-capacity-factor` | Capacity factor for token routing (MoE only) | 1 or 16384 |
| `--moe-loss-weight` | Weight for the load balancing loss | 0.1 |
| `--moe-top-k` | Number of experts to route each token to | 1 |

Sources: [exp/moe/moe_125m_8gpu.sh:44-48](), [exp/dmoe/dmoe_125m_8gpu.sh:39-42]()

### Distributed Training Configuration

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `--nproc_per_node` | Number of processes per node | 8 |
| `--nnodes` | Number of nodes | 1 |
| `--node_rank` | Rank of this node | 0 |
| `--master_addr` | Address of the master node | localhost |
| `--master_port` | Port of the master node | 6000 |

Sources: [exp/moe/moe_125m_8gpu.sh:51-56](), [exp/dmoe/dmoe_125m_8gpu.sh:45-50]()

### Model Architecture Configuration

| Parameter | Description | Example Value (125M) |
|-----------|-------------|----------------------|
| `--num-layers` | Number of transformer layers | 12 |
| `--hidden-size` | Hidden size of the transformer | 768 |
| `--num-attention-heads` | Number of attention heads | 12 |
| `--seq-length` | Maximum sequence length | 1024 |
| `--max-position-embeddings` | Maximum position embeddings | 1024 |

Sources: [exp/moe/moe_125m_8gpu.sh:59-64](), [exp/dmoe/dmoe_125m_8gpu.sh:53-58]()

### Training Hyperparameters

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `--micro-batch-size` | Batch size per GPU | 8-64 (model dependent) |
| `--global-batch-size` | Global batch size across all GPUs | 512 |
| `--train-iters` | Number of training iterations | 20000 |
| `--lr-decay-iters` | Iterations for learning rate decay | 20000 |
| `--lr` | Initial learning rate | 0.00015-0.0006 |
| `--min-lr` | Minimum learning rate | 0.00001-0.00006 |
| `--lr-decay-style` | Learning rate decay style | cosine |
| `--lr-warmup-fraction` | Fraction of training for LR warmup | 0.01 |
| `--clip-grad` | Gradient clipping threshold | 1.0 |
| `--init-method-std` | Standard deviation for weight initialization | 0.01 |

Sources: [exp/moe/moe_125m_8gpu.sh:67-77](), [exp/dmoe/dmoe_125m_8gpu.sh:61-72]()

### Compute Configuration

| Parameter | Description | Purpose |
|-----------|-------------|---------|
| `--fp16` or `--bf16` | Use 16-bit precision | Reduces memory usage and increases speed |
| `--DDP-impl local` | Distributed data parallel implementation | Optimizes multi-GPU training |
| `--moe-expert-model-parallelism` | Enable expert model parallelism | Distributes experts across devices |
| `--no-async-tensor-model-parallel-allreduce` | Disable async tensor model parallel allreduce | Affects communication pattern |
| `--use-flash-attn` | Use flash attention implementation | Speeds up attention computation |

Sources: [exp/moe/moe_125m_8gpu.sh:148-152](), [exp/dmoe/dmoe_125m_8gpu.sh:143-148]()

### Data, Checkpoint, and Evaluation Configuration

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `--data-path` | Path to training data | List of dataset paths |
| `--vocab-file` | Path to vocabulary file | gpt2-vocab.json |
| `--merge-file` | Path to BPE merge file | gpt2-merges.txt |
| `--save-interval` | Iterations between checkpoints | 2000 |
| `--save` | Directory to save checkpoints | ./experiment_dir |
| `--eval-iters` | Iterations for evaluation | 100 |
| `--log-interval` | Iterations between logging | 100 |
| `--eval-interval` | Iterations between evaluations | 1000 |

Sources: [exp/moe/moe_125m_8gpu.sh:141-161](), [exp/dmoe/dmoe_125m_8gpu.sh:136-157]()

## Training Workflow

The training workflow in MegaBlocks follows this sequence:

Training Process Sequence
```mermaid
sequenceDiagram
    participant User
    participant TrainScript as "Training Script"
    participant Torchrun as "torchrun"
    participant MegatronLM as "Megatron-LM"
    participant MegaBlocksLayers as "MegaBlocks Layers"
    participant DataPipeline as "Data Pipeline"
    
    User->>TrainScript: Execute with parameters
    TrainScript->>TrainScript: Configure arguments
    TrainScript->>Torchrun: Launch distributed training
    Torchrun->>MegatronLM: Initialize pretrain_gpt.py
    MegatronLM->>MegatronLM: Set up distributed environment
    MegatronLM->>MegaBlocksLayers: Initialize MoE/dMoE layers
    MegatronLM->>DataPipeline: Set up data loader
    
    loop Training Loop
        MegatronLM->>DataPipeline: Get batch
        DataPipeline->>MegatronLM: Return batch
        MegatronLM->>MegaBlocksLayers: Forward pass
        MegaBlocksLayers->>MegatronLM: Return outputs
        MegatronLM->>MegatronLM: Compute loss
        MegatronLM->>MegaBlocksLayers: Backward pass
        MegatronLM->>MegatronLM: Update parameters
        
        alt Checkpoint Interval
            MegatronLM->>MegatronLM: Save checkpoint
        end
        
        alt Evaluation Interval
            MegatronLM->>MegatronLM: Evaluate model
            MegatronLM->>MegatronLM: Log metrics
        end
    end
    
    MegatronLM->>User: Complete training
```

Sources: [exp/dmoe/dmoe_125m_8gpu.sh:159-167](), [exp/moe/moe_125m_8gpu.sh:163-171]()

## Training Efficiency Considerations

When training MoE models with MegaBlocks, several factors significantly impact efficiency:

1. **Expert Parallelism**: Enabling `--moe-expert-model-parallelism` distributes experts across GPUs, critical for large-scale MoE models.

2. **Precision Options**: 
   - MoE scripts use `--fp16` (float16)
   - dMoE scripts use `--bf16` (bfloat16), which offers better numerical stability

3. **Batch Size Tuning**: Different model sizes require different micro-batch sizes:
   - 46M model: 64 tokens per GPU
   - 125M model: 32 tokens per GPU
   - 356M model: 8 tokens per GPU

4. **MoE vs. dMoE Tradeoffs**:
   - Standard MoE uses capacity factors to limit tokens per expert
   - dMoE processes all tokens without dropping, potentially improving quality

5. **Flash Attention**: The dMoE scripts use `--use-flash-attn` to accelerate attention computation, which is not used in the standard MoE scripts.

Sources: [exp/dmoe/dmoe_125m_8gpu.sh:143-148](), [exp/moe/moe_125m_8gpu.sh:148-152](), [exp/moe/moe_356m_8gpu.sh:34-37](), [exp/moe/moe_46m_8gpu.sh:34-37]()

## Benchmarking and Evaluation

During training, the scripts log evaluation metrics at regular intervals specified by `--log-interval` and `--eval-interval`. Key metrics include:

- Training and validation loss
- Learning rate progression
- Throughput (samples per second)
- Expert load balance statistics

For more detailed information on evaluation methodology and performance analysis, see [Benchmarking](#6.3).

Sources: [exp/dmoe/dmoe_125m_8gpu.sh:154-157](), [exp/moe/moe_125m_8gpu.sh:158-161]()

## Summary

MegaBlocks provides a comprehensive framework for training MoE and dMoE models by integrating with Megatron-LM. The training scripts offer flexible configuration options for model architecture, distributed training, and compute resources. By understanding the different parameters and their impact, users can effectively train and evaluate MoE models of various sizes.

For more information on specific implementation details, refer to:
- [Expert Model Parallelism](#4.1) for details on parallelism strategies
- [Memory Optimization](#4.2) for memory efficiency techniques
- [Megatron-LM Integration](#6.1) for deeper integration details

---

