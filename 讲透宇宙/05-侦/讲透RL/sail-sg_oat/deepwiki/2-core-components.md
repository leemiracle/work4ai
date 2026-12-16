<!-- source: DeepWiki mcp.deepwiki.com · repo sail-sg/oat · page 2 Core Components · fetched 2026-11-13 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oat/actors/base.py](oat/actors/base.py)
- [oat/learners/base.py](oat/learners/base.py)
- [oat/learners/sft.py](oat/learners/sft.py)
- [oat/model.py](oat/model.py)

</details>



This document provides an overview of the four fundamental building blocks of the OAT framework: **Actors**, **Learners**, **Oracles**, and **Models**. These components work together to enable online reinforcement learning and alignment of large language models. For detailed coverage of each component, see their respective subsections: [Actors](#2.1), [Learners](#2.2), [Oracles](#2.3), and [Models](#2.4). For information about the algorithms that leverage these components, see [Learning Algorithms](#3). For infrastructure details like distributed training and data processing, see [Training Infrastructure](#4).

## Component Overview

The OAT framework is built on four core components that operate in a distributed actor-learner architecture:

| Component | Primary Role | Key Classes | Location |
|-----------|-------------|-------------|----------|
| **Actors** | Response generation and environment interaction | `ActorBase`, `PreferenceActor`, `RewardActor`, `PPOActor` | [oat/actors/]()|
| **Learners** | Policy training and weight synchronization | `LearnerBase`, `DAPLearner`, `RLLearner`, `PPOLearner`, `SFTLearner` | [oat/learners/]()|
| **Oracles** | Feedback generation and reward computation | `PairRM`, `RemoteRM`, `LLMJudge`, verifiable reward functions | [oat/oracles/]()|
| **Models** | Neural network implementations | `LLM`, `Critic` | [oat/model.py]()|

**Sources:** [oat/actors/base.py:1-282](), [oat/learners/base.py:1-834](), [oat/model.py:1-348]()

## Component Interaction Architecture

```mermaid
graph TB
    subgraph "Actor Process"
        ActorBase["ActorBase<br/>(oat/actors/base.py:36)"]
        vLLM["vLLM Engine<br/>self.llm"]
        Oracle["Oracle<br/>self.oracle"]
        
        ActorBase -->|"generate()"| vLLM
        ActorBase -->|"queries"| Oracle
    end
    
    subgraph "Learner Process"
        LearnerBase["LearnerBase<br/>(oat/learners/base.py:53)"]
        LLMModel["LLM Model<br/>self.model"]
        CriticModel["Critic Model<br/>self.critic"]
        Optimizer["Optimizer<br/>self.optimizer"]
        
        LearnerBase -->|"forward()"| LLMModel
        LearnerBase -->|"forward()"| CriticModel
        LearnerBase -->|"step()"| Optimizer
    end
    
    subgraph "Data Flow"
        FeedbackCollector["FeedbackCollector<br/>self.collector"]
        IPCClient["PlasmaShmClient<br/>self.ipc_client"]
        Buffer["Replay Buffer<br/>self.pi_buffer"]
    end
    
    subgraph "Weight Synchronization"
        ProcessGroup["Process Groups<br/>self._model_update_group"]
        Broadcast["dist.broadcast()"]
    end
    
    ActorBase -->|"step() returns<br/>PreferenceData/TransitionData"| IPCClient
    IPCClient -->|"IPC transfer"| FeedbackCollector
    FeedbackCollector -->|"collect_feedback()"| LearnerBase
    LearnerBase -->|"process_feedback_data()"| Buffer
    Buffer -->|"DataLoader"| LearnerBase
    
    LearnerBase -->|"sync_params_to_actors()"| ProcessGroup
    ProcessGroup -->|"_broadcast_to_vllm()"| Broadcast
    Broadcast -->|"update_weight()"| vLLM
    
    LearnerBase -.->|"notify_eval_start()"| ActorBase
    LearnerBase -.->|"notify_eval_done()"| ActorBase
```

**Sources:** [oat/actors/base.py:36-282](), [oat/learners/base.py:53-834](), [oat/learners/base.py:170-181](), [oat/learners/base.py:696-805]()

## Actors

**Actors** are responsible for generating responses from the language model and collecting feedback. Each actor runs in a separate process and uses the vLLM inference engine for efficient text generation. The base class `ActorBase` defines the interface for all actor implementations.

### Key Responsibilities

- **Response Generation**: Use vLLM to sample responses from the current policy
- **Oracle Queries**: Query reward models or preference models for feedback
- **Weight Updates**: Receive parameter updates from learners via IPC
- **Memory Management**: Support sleep/wake cycles for memory-efficient collocation

### Core Interface

```mermaid
classDiagram
    class ActorBase {
        +vllm.LLM llm
        +Oracle oracle
        +PlasmaShmClient ipc_client
        +SamplingParams sampling_params
        +init(actor_id, save_path)
        +generate(prompts, sampling_params)
        +step(prompts, formatted_prompts, references)*
        +generate_and_maybe_eval(prompts, formatted_prompts, references)*
        +update_weight(name, dtype, shape, cuda_ipc_handles)
        +sleep(level)
        +wake_up()
    }
    
    class PreferenceActor {
        +step() PreferenceData
    }
    
    class RewardActor {
        +step() TransitionData
    }
    
    class PPOActor {
        +step() TransitionData
    }
    
    ActorBase <|-- PreferenceActor
    ActorBase <|-- RewardActor
    ActorBase <|-- PPOActor
```

The `ActorBase.step()` method is the main entry point that generates responses and returns feedback data. Concrete implementations like `PreferenceActor` generate pairwise preference data, while `RewardActor` and `PPOActor` generate single-trajectory data with rewards.

For detailed documentation of actor types, vLLM integration, and generation strategies, see [Actors](#2.1).

**Sources:** [oat/actors/base.py:36-282](), [oat/actors/base.py:135-174](), [oat/actors/base.py:189-206](), [oat/actors/base.py:225-246]()

## Learners

**Learners** orchestrate the training process, consuming feedback data from actors and updating the policy model. The `LearnerBase` class provides the core training loop and infrastructure for distributed learning.

### Key Responsibilities

- **Data Collection**: Request prompts and collect feedback from actors via `FeedbackCollector`
- **Training Loop**: Process batches of data and perform gradient updates
- **Weight Synchronization**: Broadcast updated parameters to all actors
- **Evaluation**: Coordinate evaluation runs and metric logging
- **Checkpointing**: Save models and training state

### Core Training Flow

```mermaid
sequenceDiagram
    participant Loop as "run() Main Loop"
    participant Collector as "FeedbackCollector"
    participant Actor as "Actors"
    participant Learner as "LearnerBase"
    participant Buffer as "self.pi_buffer"
    
    Loop->>Collector: collect_feedback(prompts)
    Collector->>Actor: step(prompts, formatted_prompts)
    Actor->>Actor: generate() via vLLM
    Actor->>Actor: oracle feedback
    Actor-->>Collector: PreferenceData/TransitionData
    Collector-->>Loop: feedback_data
    
    Loop->>Learner: process_feedback_data(feedback_data)
    Learner->>Buffer: append data
    
    Loop->>Learner: learn(learning_round)
    Learner->>Learner: DataLoader from buffer
    loop Training Epochs
        Learner->>Learner: learning_step(data)
        Learner->>Learner: backward() + optimizer.step()
    end
    
    Loop->>Learner: sync_params_to_actors()
    Learner->>Actor: _broadcast_to_vllm()
```

The training loop in `LearnerBase.run()` at [oat/learners/base.py:323-427]() iterates through prompt epochs, collecting feedback and performing periodic learning updates. The `learn()` method is abstract and implemented by algorithm-specific learners.

### Learner Implementations

| Learner Class | Data Type | Algorithms | Purpose |
|---------------|-----------|------------|---------|
| `DAPLearner` | `PreferenceData` | DPO, IPO, SimPO, SLiC, BNF | Direct alignment from preferences |
| `RLLearner` | `TransitionData` | REINFORCE, GRPO, Dr.GRPO | Single-turn RL |
| `PPOLearner` | `TransitionData` | PPO | Policy gradient with value function |
| `SFTLearner` | `TrajectoryData` | SFT | Supervised fine-tuning |
| `OfflineLearner` | Any | Offline variants | Pre-loaded data training |

For detailed coverage of the training loop, weight synchronization mechanisms, and learner implementations, see [Learners](#2.2).

**Sources:** [oat/learners/base.py:53-834](), [oat/learners/base.py:323-427](), [oat/learners/base.py:429-441](), [oat/learners/base.py:696-805](), [oat/learners/sft.py:42-281]()

## Oracles

**Oracles** provide feedback signals for generated responses. They serve as the environment in the reinforcement learning framework, computing rewards or preferences that guide policy improvement.

### Oracle Types

```mermaid
graph LR
    OracleBase["Oracle Interface"]
    
    subgraph "Learned Reward Models"
        PairRM["PairRM<br/>Preference model"]
        RemoteRM["RemoteRM<br/>HTTP API"]
    end
    
    subgraph "Rule-Based"
        Verifiable["Verifiable Rewards<br/>Code execution, math"]
    end
    
    subgraph "LLM-Based"
        LLMJudge["LLM-as-Judge<br/>GPT-4, Claude"]
    end
    
    OracleBase --> PairRM
    OracleBase --> RemoteRM
    OracleBase --> Verifiable
    OracleBase --> LLMJudge
```

Oracles are instantiated in actors at [oat/actors/base.py:121-133]():

```python
oracle_cls = oracles.get_cls(args.oracle)
self.oracle = oracle_cls(
    reward_model_path=args.oracle,
    tokenizer_path=args.pretrain,
    remote_rm_url=args.remote_rm_url,
    max_workers=args.remote_rm_client_workers,
)
```

### Oracle Configuration

Oracles are configured through `OATArgs` with parameters:
- `args.oracle`: Oracle type identifier (e.g., `"pairrm"`, `"remote_rm"`)
- `args.oracle_batch_size`: Batch size for reward computation
- `args.remote_rm_url`: URL for remote reward model API
- `args.remote_rm_client_workers`: Number of concurrent workers for API calls

For detailed documentation of oracle types, remote reward models, and verifiable reward functions, see [Oracles](#2.3).

**Sources:** [oat/actors/base.py:118-134](), [oat/oracles/__init__.py]()

## Models

**Models** provide the neural network implementations for the policy and value function. The framework supports two primary model types: `LLM` for the policy and `Critic` for value estimation (used in PPO).

### LLM (Policy Model)

The `LLM` class at [oat/model.py:37-183]() wraps a causal language model for policy learning. It supports:

- **Multiple Architectures**: Uses `AutoModelForCausalLM` for broad model support
- **Flash Attention 2**: Optional fast attention implementation
- **LoRA Training**: Parameter-efficient fine-tuning via PEFT
- **Quantization**: 4-bit quantization with BitsAndBytes
- **Mixed Precision**: BF16/FP16 training support

```mermaid
classDiagram
    class LLM {
        +AutoModelForCausalLM model
        +bool use_lora
        +__init__(pretrain_or_model, use_flash_attention_2, bf16, lora_rank)
        +forward(input_ids, attention_mask, logits_to_keep) Tensor
        +generate(input_ids, attention_mask) LongTensor
        +gradient_checkpointing_enable()
    }
```

Key initialization parameters:
- `pretrain_or_model`: HuggingFace model path or model instance
- `use_flash_attention_2`: Enable FlashAttention-2
- `bf16`/`fp16`: Mixed precision settings
- `load_in_4bit`: Enable 4-bit quantization
- `lora_rank`/`lora_alpha`/`lora_dropout`: LoRA configuration
- `ds_config`: DeepSpeed configuration for ZeRO initialization

The model is initialized in learners at [oat/learners/base.py:96-108]():

```python
self.model = LLM(
    args.pretrain,
    use_flash_attention_2=args.flash_attn,
    bf16=args.bf16,
    fp16=args.fp16,
    load_in_4bit=args.load_in_4bit,
    lora_rank=args.lora_rank,
    lora_alpha=args.lora_alpha,
    lora_dropout=args.lora_dropout,
    target_modules=args.target_modules,
    ds_config=strategy.get_ds_train_config(is_wrapped=True),
)
```

### Critic (Value Model)

The `Critic` class at [oat/model.py:223-348]() implements a value function for PPO training. It extends a base model with a linear value head:

```mermaid
classDiagram
    class Critic {
        +CriticModel model
        +Linear value_head
        +__init__(pretrain_or_model, value_head_prefix, init_value_head)
        +forward(input_ids, attention_mask, return_output) Tensor
    }
    
    class CriticModel {
        +base_model
        +Linear score
        +forward(input_ids, attention_mask) values
    }
    
    Critic --> CriticModel
```

The critic uses the same base model class as the policy (e.g., LLaMA, Mistral) but replaces the language modeling head with a value head that outputs scalar values. The value head is initialized at [oat/model.py:279-295]() with small random weights.

### Model Features

Both `LLM` and `Critic` share common features:

| Feature | Implementation | Configuration |
|---------|----------------|---------------|
| **Flash Attention** | `attn_implementation="flash_attention_2"` | `args.flash_attn` |
| **LoRA** | PEFT `get_peft_model()` | `args.lora_rank > 0` |
| **Quantization** | BitsAndBytes 4-bit | `args.load_in_4bit` |
| **Gradient Checkpointing** | `gradient_checkpointing_enable()` | `args.gradient_checkpointing` |
| **ZeRO-3 Init** | `deepspeed.zero.Init()` | `ds_config["zero_optimization"]["stage"]==3` |

For detailed documentation of model initialization, LoRA support, and gradient checkpointing, see [Models](#2.4).

**Sources:** [oat/model.py:37-183](), [oat/model.py:223-348](), [oat/learners/base.py:96-116]()

## Component Communication

The four core components communicate through well-defined interfaces and data structures:

### Data Types

```mermaid
graph TB
    subgraph "Feedback Data Types"
        PrefData["PreferenceData<br/>prompt, chosen, rejected"]
        TransData["TransitionData<br/>prompt, response, rewards, logprobs"]
        TrajData["TrajectoryData<br/>multi-turn messages"]
    end
    
    subgraph "Actor Output"
        Actor["Actor.step()"]
    end
    
    subgraph "Learner Input"
        Process["process_feedback_data()"]
        Buffer["self.pi_buffer"]
        Dataset["Dataset classes"]
    end
    
    Actor -->|"PreferenceActor"| PrefData
    Actor -->|"RewardActor<br/>PPOActor"| TransData
    Actor -->|"SFT mode"| TrajData
    
    PrefData --> Process
    TransData --> Process
    TrajData --> Process
    
    Process --> Buffer
    Buffer --> Dataset
```

### Weight Update Protocol

The weight synchronization flow at [oat/learners/base.py:696-805]() implements a two-stage process:

1. **ZeRO-3 AllGather** (if enabled): Gather sharded parameters to rank 0
2. **Broadcast to Actors**: Rank 0 broadcasts to all vLLM workers

```mermaid
sequenceDiagram
    participant Learner0 as "Learner Rank 0"
    participant LearnerN as "Learner Rank N"
    participant Actor as "Actor vLLM Workers"
    
    Note over Learner0,Actor: sync_params_to_actors()
    
    alt ZeRO-3 Stage
        LearnerN->>Learner0: AllGather sharded params
    end
    
    Learner0->>Actor: dist.broadcast(param.data)
    Actor->>Actor: update_weight()
    
    Note over Learner0,Actor: Weight version++
```

For LoRA training with `lora_sync_only=True`, weights are synchronized via disk rather than IPC at [oat/learners/base.py:746-758]().

**Sources:** [oat/learners/base.py:696-805](), [oat/learners/base.py:746-758](), [oat/actors/base.py:225-230](), [oat/types.py]()

## Component Lifecycle

The initialization and execution sequence follows this pattern:

```mermaid
sequenceDiagram
    participant Program as "Launchpad Program"
    participant Actor as "ActorBase"
    participant Learner as "LearnerBase"
    participant Collector as "FeedbackCollector"
    
    Program->>Actor: Launch actor nodes
    Program->>Learner: Launch learner nodes
    
    Learner->>Learner: _init(args, actors)
    Learner->>Learner: Initialize LLM model
    Learner->>Learner: Initialize optimizer
    Learner->>Learner: Load datasets
    
    Learner->>Actor: actor.futures.init(actor_id, save_path)
    Actor->>Actor: Initialize vLLM engine
    Actor->>Actor: Initialize oracle
    Actor->>Actor: Connect to IPC server
    
    Learner->>Actor: init_process_group()
    Actor->>Actor: Setup distributed groups
    
    Learner->>Collector: Create FeedbackCollector
    
    Note over Learner: Training loop starts
    loop Each Step
        Learner->>Collector: collect_feedback()
        Collector->>Actor: step()
        Actor-->>Collector: Feedback data
        Collector-->>Learner: Aggregated data
        Learner->>Learner: learn()
        Learner->>Actor: sync_params_to_actors()
    end
```

The initialization flow ensures:
1. Learners initialize first and create the IPC server
2. Actors connect to the IPC server during their initialization
3. Process groups are established for weight synchronization
4. The training loop begins only after all components are ready

**Sources:** [oat/learners/base.py:75-303](), [oat/actors/base.py:46-134](), [oat/learners/base.py:323-427]()

---

