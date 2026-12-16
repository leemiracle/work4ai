<!-- source: DeepWiki mcp.deepwiki.com · repo sail-sg/oat · page 4 Training Infrastructure · fetched 2026-11-13 -->

# Training Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oat/interface.py](oat/interface.py)
- [oat/learners/__init__.py](oat/learners/__init__.py)
- [oat/learners/offline.py](oat/learners/offline.py)
- [oat/utils/deepspeed.py](oat/utils/deepspeed.py)

</details>



## Overview

The training infrastructure in OAT provides the foundation for distributed training, data processing, and system orchestration. It enables the Actor-Learner-Oracle architecture to operate efficiently in a distributed environment through four main components:

1. **Distributed Training with DeepSpeed** - Memory optimization and distributed training via `DeepspeedStrategy`
2. **Data Pipeline and Datasets** - Data loading, tokenization, and dataset classes for different data types
3. **Feedback Collection and IPC** - Inter-process communication between actors and learners via `FeedbackCollector` and `PlasmaShmServer`
4. **Program Orchestration with Launchpad** - Topology definition and resource allocation through `get_program`

These components work together to enable online learning where actors generate responses, oracles provide feedback, and learners continuously update the policy. For the specific learning algorithms that use this infrastructure, see [Learning Algorithms](#3).

```mermaid
graph TB
    subgraph "Program Orchestration"
        GetProgram["get_program()<br/>interface.py"]
        LPProgram["lp.Program"]
    end
    
    subgraph "Resource Allocation"
        ActorGPUs["Actor GPU Assignment"]
        LearnerGPUs["Learner GPU Assignment"]
        IPCServer["PlasmaShmServer<br/>IPC Server Node"]
    end
    
    subgraph "Actor Infrastructure"
        ActorNodes["Actor Nodes<br/>vLLM Engines"]
        ActorStep["actor.step()<br/>Generate responses"]
    end
    
    subgraph "Learner Infrastructure"
        LearnerNodes["Learner Nodes<br/>DeepSpeed Engines"]
        DSStrategy["DeepspeedStrategy<br/>Training config"]
        FeedbackCol["FeedbackCollector<br/>Coordinate data"]
    end
    
    subgraph "Data Processing"
        DataClasses["Dataset Classes<br/>Tokenization"]
        Buffers["pi_buffer<br/>all_buffer"]
        DataLoader["DataLoader<br/>DistributedSampler"]
    end
    
    GetProgram --> LPProgram
    LPProgram --> ActorGPUs
    LPProgram --> LearnerGPUs
    LPProgram --> IPCServer
    
    ActorGPUs --> ActorNodes
    LearnerGPUs --> LearnerNodes
    
    ActorNodes --> ActorStep
    ActorStep --> IPCServer
    
    IPCServer --> FeedbackCol
    FeedbackCol --> Buffers
    
    LearnerNodes --> DSStrategy
    LearnerNodes --> FeedbackCol
    
    Buffers --> DataClasses
    DataClasses --> DataLoader
    DataLoader --> LearnerNodes
```

Sources: [oat/interface.py](), [oat/utils/deepspeed.py]()

## Distributed Training with DeepSpeed

OAT uses DeepSpeed as its distributed training framework through the `DeepspeedStrategy` class. This component handles memory optimization, gradient computation, optimizer configuration, and model checkpointing. The key configuration function is `get_strategy`, which creates a `DeepspeedStrategy` instance from `OATArgs`.

**Key Components in DeepspeedStrategy**

```mermaid
graph TB
    subgraph "DeepspeedStrategy Class"
        GetStrategy["get_strategy(args)<br/>Factory function"]
        DSStrategy["DeepspeedStrategy<br/>Main class"]
        SetupDist["setup_distributed()<br/>Init torch.distributed"]
    end
    
    subgraph "Model Preparation"
        Prepare["prepare()<br/>Initialize models"]
        DSInitTrain["_ds_init_train_model()<br/>Training model"]
        DSInitEval["_ds_init_eval_model()<br/>Reference model"]
    end
    
    subgraph "Training Operations"
        CreateOpt["create_optimizer()<br/>FusedAdam/CPUAdam"]
        Backward["backward(loss, model)<br/>Gradient computation"]
        OptStep["optimizer_step()<br/>Parameter update"]
        GetGradNorm["get_gradient_norm()<br/>Monitor gradients"]
    end
    
    subgraph "ZeRO Configuration"
        GetTrainCfg["get_train_ds_config()<br/>Training config"]
        GetEvalCfg["get_eval_ds_config()<br/>Eval config"]
        ZeroStages["ZeRO Stages 0/2/3"]
    end
    
    GetStrategy --> DSStrategy
    DSStrategy --> SetupDist
    DSStrategy --> Prepare
    
    Prepare --> DSInitTrain
    Prepare --> DSInitEval
    
    DSInitTrain --> GetTrainCfg
    DSInitEval --> GetEvalCfg
    GetTrainCfg --> ZeroStages
    
    DSStrategy --> CreateOpt
    DSStrategy --> Backward
    DSStrategy --> OptStep
    DSStrategy --> GetGradNorm
```

**ZeRO Optimization Stages**

| Stage | Memory Sharding | Use Case |
|-------|----------------|----------|
| 0 | None | Small models, maximum speed |
| 2 | Optimizer states + gradients | Medium models |
| 3 | Parameters + optimizer + gradients | Largest models |

The ZeRO stage is configured via `args.zero_stage` and determines the memory-performance tradeoff. Stage 3 enables training the largest models but requires more communication between ranks.

**Model Initialization Flow**

The `prepare` method accepts model-optimizer pairs and initializes them with DeepSpeed:

1. Training models: `_ds_init_train_model(model, optim, scheduler)` wraps them in a DeepSpeed engine
2. Reference models: `_ds_init_eval_model(model)` wraps them for inference only

For detailed information on ZeRO stages, CPU offloading, and checkpoint management, see [Distributed Training with DeepSpeed](#4.1).

Sources: [oat/utils/deepspeed.py:49-63](), [oat/utils/deepspeed.py:214-293](), [oat/utils/deepspeed.py:348-430]()

## Data Pipeline and Datasets

The data pipeline transforms raw prompts and feedback into batches suitable for training. It handles tokenization with chat templates, padding, and data type conversions. The system supports three primary dataset types corresponding to different training paradigms.

**Dataset Class Hierarchy**

```mermaid
graph TB
    subgraph "Base Classes"
        BaseDataset["torch.utils.data.Dataset"]
    end
    
    subgraph "Dataset Implementations"
        PromptDS["PromptDataset<br/>Prompt only"]
        PrefDS["PreferenceDataset<br/>Chosen/rejected pairs"]
        TransDS["TransitionDataset<br/>RL transitions"]
        TrajDS["TrajectoryDataset<br/>Multi-turn dialogs"]
    end
    
    subgraph "Data Types"
        PrefData["PreferenceData<br/>prompt, chosen, rejected"]
        TransData["TransitionData<br/>prompt, response, rewards"]
        TrajData["TrajectoryData<br/>Multi-turn sequences"]
    end
    
    subgraph "Collation"
        CollateFn["Collate Functions<br/>zero_pad_sequences"]
        Tokenizer["AutoTokenizer<br/>Chat template"]
    end
    
    subgraph "Buffer Management"
        PiBuffer["pi_buffer<br/>Recent samples"]
        AllBuffer["all_buffer<br/>Full dataset"]
    end
    
    BaseDataset --> PromptDS
    BaseDataset --> PrefDS
    BaseDataset --> TransDS
    BaseDataset --> TrajDS
    
    PrefDS --> PrefData
    TransDS --> TransData
    TrajDS --> TrajData
    
    Tokenizer --> PrefDS
    Tokenizer --> TransDS
    Tokenizer --> TrajDS
    
    CollateFn --> PrefDS
    CollateFn --> TransDS
    CollateFn --> TrajDS
    
    PrefData --> PiBuffer
    TransData --> PiBuffer
    TrajData --> PiBuffer
    
    PiBuffer --> AllBuffer
```

**Dataset Types and Use Cases**

| Dataset Class | Data Type | Algorithm | Purpose |
|--------------|-----------|-----------|---------|
| `PromptDataset` | Raw prompts | All | Actor input |
| `PreferenceDataset` | `PreferenceData` | DPO, IPO, SimPO | Pairwise preference learning |
| `TransitionDataset` | `TransitionData` | PPO, GRPO | Single-turn RL |
| `TrajectoryDataset` | `TrajectoryData` | Multi-turn PPO | Conversational RL |

**Data Flow in Training**

The typical data flow follows these steps:

1. Actors generate responses from `PromptDataset`
2. Oracles evaluate responses, creating `PreferenceData` or `TransitionData`
3. Data is serialized via IPC to `FeedbackCollector`
4. Data accumulates in `pi_buffer` (recent) and `all_buffer` (all samples)
5. Datasets wrap buffers for batching
6. `DataLoader` with `DistributedSampler` creates mini-batches
7. Collate functions pad sequences and create tensors

For detailed information on data types, tokenization, and custom dataset creation, see [Data Pipeline and Datasets](#4.2).

Sources: [oat/types.py](), [oat/data/__init__.py]()

## Feedback Collection and IPC

The feedback collection system coordinates data transfer between actors (generation) and learners (training). It uses two mechanisms: `FeedbackCollector` for synchronous collection and `AsyncFeedbackCollector` for asynchronous collection, both leveraging `PlasmaShmServer` for efficient inter-process communication.

**IPC Architecture**

```mermaid
graph TB
    subgraph "Launchpad Program"
        IPCNode["lp.CourierNode(PlasmaShmServer)<br/>IPC Server Node"]
    end
    
    subgraph "Actor Processes"
        Actor1["Actor 0<br/>Generate responses"]
        Actor2["Actor 1<br/>Generate responses"]
        ActorPut["put_data()<br/>Serialize to IPC"]
    end
    
    subgraph "Learner Processes"
        FeedbackCol["FeedbackCollector<br/>or AsyncFeedbackCollector"]
        CollectFb["collect_feedback()<br/>Request data"]
        LearnerGet["get_data()<br/>Deserialize from IPC"]
    end
    
    subgraph "Plasma Shared Memory"
        PlasmaStore["Plasma Object Store<br/>Shared memory buffer"]
        Handles["IPC Handles<br/>Object IDs"]
    end
    
    IPCNode --> PlasmaStore
    
    Actor1 --> ActorPut
    Actor2 --> ActorPut
    ActorPut --> Handles
    Handles --> PlasmaStore
    
    FeedbackCol --> CollectFb
    CollectFb --> LearnerGet
    LearnerGet --> Handles
    PlasmaStore --> LearnerGet
```

**FeedbackCollector vs AsyncFeedbackCollector**

| Component | Behavior | Use Case |
|-----------|----------|----------|
| `FeedbackCollector` | Synchronous blocking | Simple online learning |
| `AsyncFeedbackCollector` | Non-blocking with prefetching | High-throughput training |

**Communication Flow**

1. Learner calls `collect_feedback(prompts)` via `FeedbackCollector`
2. `FeedbackCollector` distributes prompts to actors
3. Actors generate responses and get oracle feedback
4. Actors call `ipc_server.put_data(data)` to serialize
5. `PlasmaShmServer` stores data in shared memory
6. `FeedbackCollector` calls `ipc_server.get_data()` to deserialize
7. Data is returned to learner and added to buffers

The IPC mechanism avoids expensive serialization/deserialization by using shared memory, enabling efficient data transfer between processes.

For detailed information on `PlasmaShmServer` configuration, `FeedbackCollector` usage patterns, and async collection strategies, see [Feedback Collection and IPC](#4.3).

Sources: [oat/utils/ipc.py](), [oat/learners/base.py]()

## Program Orchestration with Launchpad

The `get_program` function in `interface.py` defines the distributed program topology using Google's Launchpad framework. It allocates GPUs to actors and learners, creates process nodes, and sets up inter-process communication.

**Program Creation Flow**

```mermaid
graph TB
    subgraph "Entry Point"
        GetProgram["get_program(args, learner_cls, actor_cls)<br/>interface.py"]
    end
    
    subgraph "Program Structure"
        LPProgram["lp.Program('oat')<br/>Launchpad program"]
        IPCNode["lp.CourierNode(PlasmaShmServer)<br/>IPC server"]
        ActorNodes["lp.CourierNode(actor_cls)<br/>Actor nodes"]
        LearnerNodes["lp.PyClassNode(learner_cls)<br/>Learner nodes"]
    end
    
    subgraph "GPU Allocation"
        ParseGPUs["Parse CUDA_VISIBLE_DEVICES"]
        CollocateCheck["args.collocate?"]
        SplitGPUs["Split GPUs<br/>actors / learners"]
        SharedGPUs["Share all GPUs"]
    end
    
    subgraph "Resource Assignment"
        ActorResources["Actor GPU mapping<br/>local_multi_processing"]
        LearnerResources["Learner GPU mapping<br/>local_multi_processing"]
        VLLMConfig["vLLM configuration<br/>tensor_parallel_size"]
        DSConfig["DeepSpeed configuration<br/>master_addr, master_port"]
    end
    
    GetProgram --> LPProgram
    GetProgram --> ParseGPUs
    
    ParseGPUs --> CollocateCheck
    CollocateCheck -->|No| SplitGPUs
    CollocateCheck -->|Yes| SharedGPUs
    
    LPProgram --> IPCNode
    LPProgram --> ActorNodes
    LPProgram --> LearnerNodes
    
    SplitGPUs --> ActorResources
    SplitGPUs --> LearnerResources
    SharedGPUs --> ActorResources
    SharedGPUs --> LearnerResources
    
    ActorNodes --> ActorResources
    ActorNodes --> VLLMConfig
    LearnerNodes --> LearnerResources
    LearnerNodes --> DSConfig
```

**GPU Allocation Modes**

The `get_program` function supports two GPU allocation strategies:

| Mode | Behavior | Configuration |
|------|----------|---------------|
| Collocated (`args.collocate=True`) | Actors and learners share all GPUs | Memory efficient, slower |
| Split (`args.collocate=False`) | Actors use first half, learners use second half | Higher memory, faster |

**Node Creation Process**

1. **IPC Server**: Single `PlasmaShmServer` node with configurable shared memory size (`args.shm_size_mb`)
2. **Actor Nodes**: Multiple `lp.CourierNode` instances with vLLM engines
   - Number determined by `len(actor_gpus) // args.num_gpus_per_actor`
   - Each actor receives GPU assignments and vLLM configuration
   - Tensor parallelism controlled by `args.num_gpus_per_actor`
3. **Learner Nodes**: Multiple `lp.PyClassNode` instances with DeepSpeed engines
   - One per learner GPU
   - Distributed training coordinated via `master_addr` and `master_port`
   - Each receives its world rank and references to actors and IPC server

**Resource Environment Variables**

Each node is assigned specific environment variables:
- `CUDA_VISIBLE_DEVICES`: Restricts GPU visibility per process
- `MASTER_ADDR` and `MASTER_PORT`: PyTorch distributed coordination

For detailed information on Launchpad topology, GPU allocation strategies, and multi-node setups, see [Program Orchestration with Launchpad](#4.4).

Sources: [oat/interface.py:31-137]()

## Communication Utilities

OAT provides several communication utilities for distributed training:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `all_reduce` | Combine tensors across processes | [oat/utils/deepspeed.py:543-566]() |
| `all_gather` | Collect tensors from all processes | [oat/utils/deepspeed.py:568-584]() |
| `gather` | Collect tensors at a single process | [oat/utils/deepspeed.py:586-604]() |
| `broadcast` | Send tensor from one process to all | [oat/utils/deepspeed.py:606-623]() |

These functions handle both tensor and dictionary data types and manage CPU/GPU device placement automatically.

## Dependencies and Requirements

OAT's training infrastructure depends on several key libraries:

| Dependency | Version | Purpose |
|------------|---------|---------|
| DeepSpeed | 0.16.5 | Distributed training optimization |
| PyTorch | - | Base deep learning framework |
| VLLM | 0.8.4 | Actor model for efficient inference |
| Flash Attention | 2.7.4.post1 | Efficient attention computation |
| PEFT | - | Parameter-efficient fine-tuning |

Sources: [pyproject.toml:26-57]()

## Integration with OAT Architecture

The training infrastructure integrates with the broader OAT architecture:

```mermaid
flowchart TD
    subgraph "OAT Components"
        A["Actor"]
        L["Learner"]
        O["Oracle"]
    end

    subgraph "Training Infrastructure"
        DS["DeepspeedStrategy"]
        DP["Distributed Processing"]
        CM["Checkpoint Management"]
        OPT["Optimizers"]
    end

    L --> DS
    L --> DP
    L --> CM
    L --> OPT

    subgraph "Communication"
        IPCom["IPC Mechanisms"]
        WU["Weight Updates"]
    end

    L --> IPCom
    A --> IPCom
    L --> WU
    A --> WU

    subgraph "Resource Management"
        MEM["Memory Optimization"]
        WT["Weight Sharing"]
    end

    DS --> MEM
    DP --> WT
```

The training infrastructure primarily supports the Learner component in the Actor-Learner-Oracle architecture, providing the computational efficiency needed for model updates. It also facilitates weight updates to Actor instances and manages resource utilization across the distributed system.

Sources: [oat/utils/deepspeed.py](), [oat/utils/distributed.py]()

---

