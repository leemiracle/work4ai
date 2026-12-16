<!-- source: DeepWiki mcp.deepwiki.com · repo WooooDyy/AgentGym-RL · page 4 Training and Inference Backends · fetched 2026-11-22 -->

# Training and Inference Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AgentGym-RL/docs/README_vllm0.7.md](AgentGym-RL/docs/README_vllm0.7.md)
- [AgentGym-RL/docs/advance/fsdp_extension.rst](AgentGym-RL/docs/advance/fsdp_extension.rst)
- [AgentGym-RL/docs/advance/megatron_extension.rst](AgentGym-RL/docs/advance/megatron_extension.rst)

</details>



This document covers the training and inference backend systems in verl, explaining the available options and how they integrate with the HybridFlow architecture. verl's modular design allows flexible mixing and matching of training backends (FSDP, Megatron-LM) with inference backends (vLLM, TGI) through configuration.

For information about configuring specific backend parameters, see [Configuration](#7). For implementation details of the PPO training loop, see [PPO Implementation](#3.3).

## Backend Architecture Overview

verl implements a multi-backend architecture that separates training computation from inference/rollout computation. This separation enables optimal resource utilization and backend-specific optimizations.

### Backend Integration Pattern

```mermaid
graph TD
    subgraph "Controller Process"
        RayPPOTrainer["RayPPOTrainer<br/>main_ppo.py"]
        ResourcePool["RayResourcePool<br/>GPU allocation"]
    end
    
    subgraph "Training Worker Group"
        TrainingBackend{"Training Backend Selection"}
        FSDPWorker["FSDPWorker<br/>fsdp_worker.py"]
        MegatronWorker["MegatronWorker<br/>megatron_worker.py"]
    end
    
    subgraph "Rollout Worker Group"  
        RolloutBackend{"Rollout Backend Selection"}
        VLLMWorker["vLLMWorker<br/>vllm_rollout_ref.py"]
        TGIWorker["TGIWorker<br/>hf_rollout_ref.py"]
    end
    
    subgraph "Model Synchronization"
        HybridEngine["3D-HybridEngine<br/>Efficient weight transfer"]
        WeightLoader["Weight Loaders<br/>Backend-specific sync"]
    end
    
    RayPPOTrainer --> ResourcePool
    ResourcePool --> TrainingBackend
    ResourcePool --> RolloutBackend
    
    TrainingBackend --> FSDPWorker
    TrainingBackend --> MegatronWorker
    
    RolloutBackend --> VLLMWorker  
    RolloutBackend --> TGIWorker
    
    FSDPWorker --> HybridEngine
    MegatronWorker --> HybridEngine
    HybridEngine --> WeightLoader
    WeightLoader --> VLLMWorker
    WeightLoader --> TGIWorker
```

Sources: [verl/trainer/ppo/ray_ppo_trainer.py:1-50](), [verl/workers/fsdp_worker.py:1-30](), [verl/workers/megatron_worker.py:1-30]()

## Training Backends

### FSDP Backend

The FSDP (Fully Sharded Data Parallel) backend uses PyTorch's native distributed training capabilities. It's designed for research environments and supports rapid prototyping.

#### Key Components

```mermaid
graph LR
    subgraph "FSDP Training Pipeline"
        FSDPWorker["FSDPWorker<br/>fsdp_worker.py"]
        FSDPTrainer["FSDPTrainer<br/>fsdp_trainer.py"] 
        HFModel["HuggingFace Models<br/>AutoModelForCausalLM"]
        FSDPWrapper["FSDP Wrapper<br/>PyTorch FSDP"]
    end
    
    subgraph "Weight Synchronization"
        DTensorLoader["dtensor_weight_loader<br/>Layer-by-layer loading"]
        HFLoader["hf_weight_loader<br/>Full state_dict loading"]
        WeightUtils["weight_utils.py<br/>Redistribution logic"]
    end
    
    FSDPWorker --> FSDPTrainer
    FSDPTrainer --> HFModel
    HFModel --> FSDPWrapper
    
    FSDPWrapper --> DTensorLoader
    FSDPWrapper --> HFLoader
    DTensorLoader --> WeightUtils
    HFLoader --> WeightUtils
```

Sources: [verl/workers/fsdp_worker.py:1-100](), [verl/trainer/fsdp_trainer.py:1-50](), [docs/advance/fsdp_extension.rst:1-95]()

The FSDP backend supports the following models through `dtensor_weight_loader`:

| Model Class | Registry Name | Memory Optimization |
|-------------|---------------|---------------------|
| `GPT2LMHeadModel` | gpt2 | Layer-by-layer loading |
| `LlamaForCausalLM` | llama | Layer-by-layer loading |
| `Qwen2ForCausalLM` | qwen2 | Layer-by-layer loading |
| `GemmaForCausalLM` | gemma | Layer-by-layer loading |
| `MistralForCausalLM` | mistral | Layer-by-layer loading |

### Megatron-LM Backend  

The Megatron-LM backend provides production-scale distributed training with 3D parallelism (data, tensor, pipeline) and advanced optimizations.

#### Key Components

```mermaid
graph TD
    subgraph "Megatron Training Pipeline"
        MegatronWorker["MegatronWorker<br/>megatron_worker.py"]
        MegatronTrainer["MegatronTrainer<br/>megatron_trainer.py"]
        ModelImpl["modeling_llama_megatron.py<br/>Custom model implementation"]
        ParallelEngine["Megatron Parallel Engine<br/>3D parallelism"]
    end
    
    subgraph "Model Registry"
        ModelRegistry["registry.py<br/>Model registration"]
        WeightLoaderRegistry["weight_loader_registry.py<br/>Checkpoint loaders"]
    end
    
    subgraph "Weight Management"
        MegatronWeightLoader["megatron_weight_loaders.py<br/>Cross-backend sync"]
        CheckpointUtils["Checkpoint utilities<br/>HF to partitioned"]
    end
    
    MegatronWorker --> MegatronTrainer
    MegatronTrainer --> ModelImpl
    ModelImpl --> ParallelEngine
    
    ModelImpl --> ModelRegistry
    ModelRegistry --> WeightLoaderRegistry
    
    ParallelEngine --> MegatronWeightLoader
    WeightLoaderRegistry --> CheckpointUtils
    CheckpointUtils --> MegatronWeightLoader
```

Sources: [verl/workers/megatron_worker.py:1-50](), [verl/models/llama/megatron/modeling_llama_megatron.py:1-30](), [docs/advance/megatron_extension.rst:1-26]()

## Inference Backends

### vLLM Backend

The vLLM backend provides high-throughput inference optimized for RL rollout generation. It supports advanced features like CUDA graphs and sleep mode.

#### vLLM Integration Features

```mermaid
graph LR
    subgraph "vLLM Rollout System"
        VLLMWorker["vLLMRolloutRef<br/>vllm_rollout_ref.py"]
        VLLMEngine["vLLMEngine<br/>Inference engine"]
        SamplingParams["SamplingParams<br/>Generation config"]
        CacheEngine["CacheEngine<br/>KV cache management"]
    end
    
    subgraph "Performance Features"
        CUDAGraphs["CUDA Graphs<br/>enforce_eager=False"]
        SleepMode["Sleep Mode<br/>free_cache_engine=False"] 
        ChunkedPrefill["Chunked Prefill<br/>Supported"]
        SequencePacking["Sequence Packing<br/>Batch optimization"]
    end
    
    subgraph "Version Support"
        VLLM06["vLLM 0.6.x<br/>Basic support"]
        VLLM07["vLLM ≥0.7<br/>Enhanced features"]
        Patches["Manual Patches<br/>For stable versions"]
    end
    
    VLLMWorker --> VLLMEngine
    VLLMEngine --> SamplingParams
    VLLMEngine --> CacheEngine
    
    VLLMEngine --> CUDAGraphs
    VLLMEngine --> SleepMode
    VLLMEngine --> ChunkedPrefill
    VLLMEngine --> SequencePacking
    
    VLLM07 --> CUDAGraphs
    VLLM07 --> SleepMode
    VLLM06 --> Patches
```

Sources: [docs/README_vllm0.7.md:1-65](), [verl/workers/rollout/vllm_rollout_ref.py:1-50]()

#### vLLM Performance Optimization

The vLLM backend supports several optimization features:

- **CUDA Graphs**: Enable with `actor_rollout_ref.rollout.enforce_eager=False`
- **Sleep Mode**: Enable with `actor_rollout_ref.rollout.free_cache_engine=False`  
- **Performance Impact**: Generation time reduced from 115s (vLLM 0.6.3) to 62s (vLLM 0.7.0 + CUDA graphs)

### TGI Backend

The TGI (Text Generation Interface) backend provides HuggingFace-native inference capabilities through the `transformers` library.

```mermaid
graph LR
    subgraph "TGI Rollout System"
        TGIWorker["HuggingFaceRolloutRef<br/>hf_rollout_ref.py"]
        HFPipeline["HF Text Generation Pipeline<br/>transformers library"]
        TokenizerManager["Tokenizer Management<br/>AutoTokenizer"]
        GenerationConfig["GenerationConfig<br/>HF generation params"]
    end
    
    subgraph "Integration Features"
        HFNative["HuggingFace Native<br/>Direct model loading"]
        ConfigCompat["Config Compatibility<br/>Standard HF parameters"]
        ModelSupport["Broad Model Support<br/>Any HF model"]
    end
    
    TGIWorker --> HFPipeline
    HFPipeline --> TokenizerManager
    HFPipeline --> GenerationConfig
    
    HFPipeline --> HFNative
    HFPipeline --> ConfigCompat
    HFPipeline --> ModelSupport
```

Sources: [verl/workers/rollout/hf_rollout_ref.py:1-50]()

## Backend Selection and Configuration

### Configuration-Based Backend Selection

Backend selection is controlled through YAML configuration files. The training and rollout backends can be independently configured.

| Configuration Key | Available Options | Purpose |
|-------------------|-------------------|---------|
| `trainer.trainer_class_path` | `FSDPTrainer`, `MegatronTrainer` | Training backend selection |
| `actor_rollout_ref.rollout.backend` | `vllm`, `hf` | Rollout backend selection |
| `model.model_type` | Model-specific names | Model architecture selection |

### Backend Compatibility Matrix

| Training Backend | Inference Backend | Status | Notes |
|------------------|-------------------|--------|-------|
| FSDP | vLLM | ✅ Supported | Recommended for research |
| FSDP | TGI | ✅ Supported | HuggingFace integration |
| Megatron-LM | vLLM | ✅ Supported | Production scale |
| Megatron-LM | TGI | ⚠️ Limited | Custom model registration required |

## Model Weight Synchronization

The `3D-HybridEngine` manages efficient weight synchronization between training and inference backends, handling the complexity of different parallelism strategies and weight formats.

### Weight Loading Mechanisms

```mermaid
graph TD
    subgraph "Weight Synchronization Flow"
        TrainingModel["Training Model<br/>(FSDP/Megatron)"]
        WeightExtractor["Weight Extraction<br/>Backend-specific"]
        WeightTransformer["Weight Transformation<br/>Format conversion"]
        InferenceModel["Inference Model<br/>(vLLM/TGI)"]
    end
    
    subgraph "FSDP Path"
        FSDPModel["FSDP Model"]
        DTensorRedist["redistribute_dtensor<br/>Layer-by-layer"]
        VLLMDTensor["dtensor_weight_loaders.py<br/>Efficient loading"]
    end
    
    subgraph "Megatron Path"  
        MegatronModel["Megatron Model"]
        PartitionedWeights["Partitioned Weights<br/>TP/PP shards"]
        MegatronLoader["megatron_weight_loaders.py<br/>Cross-partition sync"]
    end
    
    TrainingModel --> WeightExtractor
    WeightExtractor --> WeightTransformer
    WeightTransformer --> InferenceModel
    
    FSDPModel --> DTensorRedist
    DTensorRedist --> VLLMDTensor
    VLLMDTensor --> InferenceModel
    
    MegatronModel --> PartitionedWeights
    PartitionedWeights --> MegatronLoader  
    MegatronLoader --> InferenceModel
```

Sources: [verl/third_party/vllm/vllm_v_0_5_4/dtensor_weight_loaders.py:1-50](), [verl/third_party/vllm/vllm_v_0_6_3/megatron_weight_loaders.py:1-30]()

The weight synchronization system addresses several challenges:

- **Memory Efficiency**: `dtensor_weight_loader` performs layer-by-layer loading to avoid OOM
- **Parallelism Mapping**: Handles conversion between different parallelism strategies
- **Format Translation**: Converts between HuggingFace, FSDP, and Megatron weight formats
- **Runtime Synchronization**: Enables efficient weight updates during training iterations

---

