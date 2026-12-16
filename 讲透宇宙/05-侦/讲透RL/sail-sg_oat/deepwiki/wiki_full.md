# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [oat/__about__.py](oat/__about__.py)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document provides a high-level introduction to the OAT (Online Alignment Training) framework, covering its purpose, architecture, and core concepts. It explains the distributed Actor-Learner-Oracle design pattern and how components interact during online LLM alignment.

For detailed information on specific components, see: [Actors](#2.1), [Learners](#2.2), [Oracles](#2.3). For algorithm implementations, see: [PPO](#3.1), [DAP](#3.2), [SFT](#3.3). For system configuration, see: [OATArgs Reference](#5.1).

**Sources:** [README.md:1-118]()

---

## What is OAT?

OAT (Online Alignment Training) is a distributed framework for training large language models using online alignment algorithms. The framework implements a research-friendly architecture that separates response generation (Actors), model training (Learners), and feedback provision (Oracles) into distinct, optimized components.

### Key Characteristics

| Characteristic | Description | Implementation |
|----------------|-------------|----------------|
| **Online Learning** | Policy generates responses and immediately learns from feedback | Actor-Learner synchronization after each round |
| **Distributed Architecture** | Separate processes for generation and training | Launchpad program topology in `interface.py` |
| **Accelerated Inference** | Fast response generation during training | vLLM engine integration |
| **Efficient Training** | Memory-optimized distributed training | DeepSpeed ZeRO strategies |
| **Flexible Feedback** | Multiple oracle types for reward/preference signals | PairRM, Remote RM, LLM-as-Judge, Verifiable |

The framework is designed for research experimentation, enabling rapid prototyping of new algorithms while maintaining production-grade efficiency.

**Sources:** [README.md:20-38](), [pyproject.toml:6-11](), [oat/__about__.py:16]()

---

## Actor-Learner-Oracle Architecture

OAT implements a distributed Actor-Learner-Oracle architecture where each component runs in separate processes and communicates through well-defined interfaces.

### Component Architecture Diagram

```mermaid
graph TB
    subgraph "Entry Point"
        CLI["Command Line Interface<br/>fire.Fire(main)"]
        OATArgs["OATArgs<br/>Configuration Dataclass"]
    end
    
    subgraph "Orchestration"
        Interface["interface.py::get_program()<br/>Creates Launchpad Program"]
        LPProgram["lp.Program<br/>Launchpad Topology"]
    end
    
    subgraph "Actor Processes"
        ActorNode["lp.CourierNode<br/>Actor instances"]
        ActorBase["oat.actor.ActorBase"]
        vLLM["vllm.LLM<br/>Inference Engine"]
        ActorTypes["PreferenceActor<br/>RewardActor<br/>PPOActor"]
    end
    
    subgraph "Learner Processes"
        LearnerNode["lp.CourierNode<br/>Learner instances"]
        LearnerBase["oat.learner.LearnerBase"]
        DSEngine["deepspeed.DeepSpeedEngine"]
        LearnerTypes["DAPLearner<br/>RLLearner<br/>PPOLearner<br/>SFTLearner"]
    end
    
    subgraph "Oracle Component"
        Oracle["Oracle Interface"]
        OracleImpl["PairRM<br/>RemoteRM<br/>LLMJudge<br/>VerifiableReward"]
    end
    
    subgraph "Communication Layer"
        IPC["PlasmaShmServer<br/>Shared Memory IPC"]
        Collector["FeedbackCollector<br/>Data Aggregation"]
    end
    
    CLI --> OATArgs
    OATArgs --> Interface
    Interface --> LPProgram
    
    LPProgram --> ActorNode
    LPProgram --> LearnerNode
    LPProgram --> IPC
    
    ActorNode --> ActorBase
    ActorBase --> vLLM
    ActorBase --> ActorTypes
    ActorTypes --> Oracle
    Oracle --> OracleImpl
    
    LearnerNode --> LearnerBase
    LearnerBase --> DSEngine
    LearnerBase --> LearnerTypes
    
    ActorBase --> IPC
    IPC --> Collector
    Collector --> LearnerBase
    LearnerBase -->|"sync_params_to_actors()"| ActorBase
```

### Component Responsibilities

| Component | Primary Responsibility | Key Classes | Process Type |
|-----------|----------------------|-------------|--------------|
| **Actor** | Generate responses from policy, query oracles | `ActorBase`, `PreferenceActor`, `RewardActor`, `PPOActor` | Multiple processes (1 per GPU group) |
| **Learner** | Update policy via gradient descent | `LearnerBase`, `DAPLearner`, `RLLearner`, `PPOLearner`, `SFTLearner` | Multiple processes (distributed training) |
| **Oracle** | Provide feedback signals (rewards/preferences) | `PairRM`, `RemoteRM`, `LLMJudge` | Embedded in Actor or Remote Service |
| **FeedbackCollector** | Coordinate data flow between Actors and Learners | `FeedbackCollector`, `AsyncFeedbackCollector` | IPC coordination layer |

**Sources:** [README.md:24-33](), Diagram 1 from system architecture

---

## Online vs Offline Alignment

OAT supports both online and offline learning modes, with online learning being the primary focus.

### Learning Mode Comparison

```mermaid
graph LR
    subgraph "Online Learning Mode"
        OnPrompts["Prompt Dataset"]
        OnActor["Actor generates<br/>with current policy"]
        OnOracle["Oracle provides<br/>immediate feedback"]
        OnLearner["Learner updates<br/>policy parameters"]
        OnSync["sync_params_to_actors()"]
        
        OnPrompts --> OnActor
        OnActor --> OnOracle
        OnOracle --> OnLearner
        OnLearner --> OnSync
        OnSync --> OnActor
    end
    
    subgraph "Offline Learning Mode"
        OffDataset["Pre-collected Dataset<br/>responses + feedback"]
        OffLearner["OfflineLearner<br/>learns from static data"]
        OffModel["Model Checkpoint"]
        
        OffDataset --> OffLearner
        OffLearner --> OffModel
    end
```

| Aspect | Online Learning | Offline Learning |
|--------|----------------|------------------|
| **Data Source** | Generated by current policy | Pre-collected dataset |
| **Actor Usage** | Active, generates responses each round | Not used (optional for evaluation) |
| **Feedback** | Obtained during training | Pre-labeled in dataset |
| **Policy Updates** | Iterative with data from updated policy | Single pass over fixed dataset |
| **Learner Class** | `DAPLearner`, `RLLearner`, `PPOLearner`, `SFTLearner` | `OfflineLearner` (wraps other learners) |
| **Use Case** | Primary training mode for exploration, active learning | Baseline comparisons, fixed dataset experiments |

Online learning enables the policy to explore and improve based on its own generations, which is critical for algorithms like PPO and online exploration methods (SEA, APL, XPO).

**Sources:** [README.md:22-38](), Diagram 2 from system architecture

---

## Core Components Overview

### Component Interaction Map

```mermaid
graph TB
    subgraph "Configuration Layer"
        ArgsFile["oat/args.py<br/>OATArgs dataclass"]
        Validation["default_args_validation()"]
    end
    
    subgraph "Model Components"
        LLMFile["oat/model/llm.py<br/>LLM class"]
        CriticFile["oat/model/critic.py<br/>Critic class"]
        RefModel["Reference Model<br/>for KL penalty"]
    end
    
    subgraph "Actor Components"
        ActorFile["oat/actor/base.py<br/>ActorBase"]
        PrefActor["oat/actor/preference_actor.py<br/>PreferenceActor"]
        RwdActor["oat/actor/reward_actor.py<br/>RewardActor"]
        PPOAct["oat/actor/ppo_actor.py<br/>PPOActor"]
    end
    
    subgraph "Learner Components"
        LearnerFile["oat/learner/base.py<br/>LearnerBase"]
        DAPLearn["oat/learner/dap.py<br/>DAPLearner"]
        RLLearn["oat/learner/rl.py<br/>RLLearner"]
        PPOLearn["oat/learner/ppo.py<br/>PPOLearner"]
        SFTLearn["oat/learner/sft.py<br/>SFTLearner"]
    end
    
    subgraph "Algorithm Layer"
        PPOAlgo["oat/algo/ppo.py<br/>PPO implementation"]
        DAPAlgo["oat/algo/dap.py<br/>DPO/SimPO/IPO"]
    end
    
    subgraph "Data Layer"
        Datasets["oat/data/datasets.py<br/>Dataset classes"]
        DataTypes["oat/types.py<br/>PreferenceData<br/>TransitionData<br/>TrajectoryData"]
    end
    
    subgraph "Infrastructure"
        InterfaceFile["oat/interface.py<br/>get_program()"]
        Strategy["oat/learner/deepspeed.py<br/>DeepspeedStrategy"]
        FeedbackCol["oat/collector.py<br/>FeedbackCollector"]
    end
    
    ArgsFile --> Validation
    Validation --> InterfaceFile
    
    InterfaceFile --> ActorFile
    InterfaceFile --> LearnerFile
    InterfaceFile --> FeedbackCol
    
    ActorFile --> PrefActor
    ActorFile --> RwdActor
    ActorFile --> PPOAct
    
    LearnerFile --> DAPLearn
    LearnerFile --> RLLearn
    LearnerFile --> PPOLearn
    LearnerFile --> SFTLearn
    
    DAPLearn --> DAPAlgo
    PPOLearn --> PPOAlgo
    
    LearnerFile --> LLMFile
    PPOLearn --> CriticFile
    DAPLearn --> RefModel
    
    LearnerFile --> Strategy
    
    ActorFile --> Datasets
    LearnerFile --> Datasets
    Datasets --> DataTypes
    
    FeedbackCol --> ActorFile
    FeedbackCol --> LearnerFile
```

### File Structure Overview

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `oat/` | Root package | `__about__.py` (version), `args.py` (configuration), `types.py` (data types) |
| `oat/actor/` | Response generation | `base.py`, `preference_actor.py`, `reward_actor.py`, `ppo_actor.py` |
| `oat/learner/` | Policy training | `base.py`, `dap.py`, `rl.py`, `ppo.py`, `sft.py`, `offline.py`, `deepspeed.py` |
| `oat/model/` | Neural network models | `llm.py`, `critic.py` |
| `oat/algo/` | Algorithm implementations | `ppo.py`, `dap.py`, `grpo.py`, `explorer/` |
| `oat/data/` | Data loading and processing | `datasets.py`, `tokenizer.py` |
| `oat/oracles/` | Feedback providers | `pair_rm.py`, `remote.py`, `judges/`, `verifiable/` |
| `oat/utils/` | Utilities | `ipc.py`, `distributed.py`, `launcher.py` |

**Sources:** [pyproject.toml:79](), Diagram 3 from system architecture

---

## Training Workflow

### End-to-End Training Sequence

```mermaid
sequenceDiagram
    participant User
    participant Main as "main()<br/>Entry Point"
    participant Args as "OATArgs"
    participant GetProg as "get_program()"
    participant LP as "Launchpad"
    participant Actor as "ActorBase"
    participant Oracle as "Oracle"
    participant Collector as "FeedbackCollector"
    participant Learner as "LearnerBase"
    participant WandB as "WandB Logger"
    
    User->>Main: python script.py --args
    Main->>Args: Parse CLI arguments
    Args->>Args: default_args_validation()
    Args->>GetProg: validated OATArgs
    GetProg->>LP: lp.Program with nodes
    
    LP->>Actor: Launch actor processes
    LP->>Learner: Launch learner processes
    
    rect rgb(245, 245, 245)
        Note over Learner,Actor: Training Loop Begins
        
        loop Each Training Round
            Learner->>Collector: collect_feedback(prompts)
            Collector->>Actor: Request generations
            
            Actor->>Actor: generate_sequences()<br/>vLLM sampling
            Actor->>Oracle: verify/score responses
            Oracle-->>Actor: rewards or preferences
            
            Actor->>Collector: Serialize feedback via IPC
            Collector->>Learner: Aggregated feedback data
            
            Learner->>Learner: process_feedback_data()<br/>Create batches
            Learner->>Learner: learning_step()<br/>Compute loss, gradients
            Learner->>Learner: Update policy parameters
            
            Learner->>Actor: sync_params_to_actors()<br/>Broadcast weights
            
            Learner->>WandB: Log training metrics
            
            opt Evaluation Step
                Learner->>Collector: Request eval generations
                Collector->>Actor: evaluate()
                Actor->>Oracle: Score eval responses
                Actor-->>Learner: Evaluation metrics
                Learner->>WandB: Log eval metrics
            end
        end
    end
    
    Learner->>Learner: save_model()
    Learner->>WandB: Mark run complete
```

### Training Loop Breakdown

| Phase | Component | Key Methods | Purpose |
|-------|-----------|-------------|---------|
| **Initialization** | `get_program()` | `lp.Program()`, `lp.CourierNode()` | Create distributed topology |
| **Generation** | `ActorBase` | `generate_sequences()`, `step()` | Sample responses from policy |
| **Feedback** | Oracle | `verify()`, `compare()` | Compute rewards or preferences |
| **Collection** | `FeedbackCollector` | `collect_feedback()`, `collect()` | Aggregate data from actors |
| **Processing** | `LearnerBase` | `process_feedback_data()` | Prepare training batches |
| **Learning** | `LearnerBase` | `learning_step()`, `learn()` | Update policy parameters |
| **Synchronization** | `LearnerBase` | `sync_params_to_actors()` | Broadcast weights to actors |
| **Evaluation** | `ActorBase`, `LearnerBase` | `evaluate()` | Measure policy performance |
| **Logging** | `LearnerBase` | `log()` | Report metrics to WandB |
| **Checkpointing** | `LearnerBase` | `save_model()` | Save model weights |

**Sources:** [README.md:28](), Diagram 2 from system architecture

---

## Supported Algorithms

OAT implements multiple algorithm families, each with specific learner and actor implementations.

### Algorithm Taxonomy

```mermaid
graph TB
    subgraph "Direct Alignment from Preferences DAP"
        DAP["DAPLearner<br/>oat/learner/dap.py"]
        DPO["DPO<br/>Direct Preference"]
        IPO["IPO<br/>Identity PO"]
        SimPO["SimPO<br/>Reference-Free"]
        SLiC["SLiC<br/>Calibrated"]
        LRDPO["LR_DPO<br/>Length Regularized"]
        BNF["BNF<br/>Binary Noise"]
        
        DPO --> DAP
        IPO --> DAP
        SimPO --> DAP
        SLiC --> DAP
        LRDPO --> DAP
        BNF --> DAP
    end
    
    subgraph "Reinforcement Learning"
        RL["RLLearner/PPOLearner<br/>oat/learner/rl.py<br/>oat/learner/ppo.py"]
        PPO["PPO<br/>Proximal Policy"]
        GRPO["GRPO<br/>Group-Relative"]
        DrGRPO["Dr. GRPO<br/>Debiased"]
        RLVR["RLVR<br/>Verifiable Rewards"]
        
        PPO --> RL
        GRPO --> RL
        DrGRPO --> RL
        RLVR --> RL
    end
    
    subgraph "Supervised Fine-Tuning"
        SFT["SFTLearner<br/>oat/learner/sft.py"]
        SingleSFT["Single-Turn SFT"]
        MultiSFT["Multi-Turn SFT"]
        
        SingleSFT --> SFT
        MultiSFT --> SFT
    end
    
    subgraph "Exploration Algorithms"
        Explorer["ExplorerLearner<br/>oat/algo/explorer/"]
        SEA["SEA<br/>Sample-Efficient"]
        APL["APL<br/>Active Preference"]
        XPO["XPO<br/>Exploratory PO"]
        
        SEA --> Explorer
        APL --> Explorer
        XPO --> Explorer
    end
    
    subgraph "Offline Variants"
        Offline["OfflineLearner<br/>oat/learner/offline.py"]
        OfflineNote["Wraps any learner<br/>for pre-collected data"]
        
        OfflineNote --> Offline
        DAP -.-> Offline
        RL -.-> Offline
        SFT -.-> Offline
    end
```

### Algorithm-Component Mapping

| Algorithm Family | Actor Type | Learner Type | Data Type | Key File |
|-----------------|------------|--------------|-----------|----------|
| **DPO/SimPO/IPO** | `PreferenceActor` | `DAPLearner` | `PreferenceData` | [oat/learner/dap.py]() |
| **PPO/GRPO** | `PPOActor` | `PPOLearner` | `TransitionData` | [oat/learner/ppo.py]() |
| **RLVR (Math)** | `RewardActor` | `RLLearner` | `TransitionData` | [oat/learner/rl.py]() |
| **SFT** | N/A (offline) | `SFTLearner` | `TrajectoryData` | [oat/learner/sft.py]() |
| **SEA/APL/XPO** | `PreferenceActor` | `ExplorerLearner` | `PreferenceData` | [oat/algo/explorer/]() |

**Sources:** [README.md:35-38](), Diagram 3 from system architecture

---

## System Entry Points

### Command-Line Interface

The primary entry point for OAT experiments is through Python scripts that use the `fire` library to parse command-line arguments into `OATArgs`.

| Entry Point | Purpose | Example Script |
|-------------|---------|----------------|
| **Math RL** | Reinforcement learning with verifiable rewards | `oat/experiment/run_math_rl.py` |
| **Online Preference** | DPO/SimPO with online generation | User-defined scripts |
| **Multi-Turn SFT** | Supervised fine-tuning on conversations | User-defined scripts |
| **Custom Experiments** | User-defined training flows | User-defined scripts |

### Typical Script Structure

```python
# Example entry point structure (not actual code, for illustration)
import fire
from oat.args import OATArgs
from oat.interface import get_program

def main(**kwargs):
    # Parse arguments
    args = OATArgs(**kwargs)
    
    # Validate and set defaults
    args = default_args_validation(args)
    
    # Create Launchpad program
    program = get_program(args)
    
    # Launch distributed training
    program.launch()

if __name__ == "__main__":
    fire.Fire(main)
```

### Configuration Flow

```mermaid
graph LR
    Script["Python Script<br/>run_*.py"]
    Fire["fire.Fire(main)"]
    OATArgs["OATArgs<br/>Dataclass"]
    Validation["default_args_validation()"]
    GetProgram["get_program()"]
    Launch["program.launch()"]
    
    Script --> Fire
    Fire --> OATArgs
    OATArgs --> Validation
    Validation --> GetProgram
    GetProgram --> Launch
```

Users configure experiments by:
1. Setting command-line arguments (e.g., `--algo dpo --lr 1e-6`)
2. Passing arguments to `OATArgs` dataclass
3. Validation and default setting via `default_args_validation()`
4. Program topology creation via `get_program()`
5. Distributed launch via Launchpad

For detailed configuration options, see [OATArgs Reference](#5.1). For example scripts, see [Example Training Scripts](#6.1).

**Sources:** [README.md:52-58](), [pyproject.toml:24-58]()

---

## System Dependencies

OAT relies on several key external libraries for its core functionality:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `vllm` | 0.8.4 | Accelerated inference for actor generation |
| `deepspeed` | 0.16.8 | Distributed training and ZeRO optimization |
| `transformers` | 4.51.3 | Model loading and tokenization |
| `peft` | 0.15.2 | LoRA parameter-efficient fine-tuning |
| `launchpad` | latest | Distributed program orchestration |
| `wandb` | latest | Experiment tracking and logging |
| `flash-attn` | 2.7.4.post1 | Memory-efficient attention |

The framework requires Python 3.10 and is distributed via PyPI as `oat-llm` version 0.2.4.

**Sources:** [pyproject.toml:24-58](), [oat/__about__.py:16](), [README.md:40-49]()

---

# Page: Actor-Learner-Oracle Architecture

# Actor-Learner-Oracle Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [oat/collectors/asynchronous.py](oat/collectors/asynchronous.py)
- [oat/collectors/base.py](oat/collectors/base.py)
- [oat/interface.py](oat/interface.py)
- [oat/learners/__init__.py](oat/learners/__init__.py)
- [oat/learners/offline.py](oat/learners/offline.py)
- [oat/oracles/countdown.py](oat/oracles/countdown.py)
- [oat/utils/distributed.py](oat/utils/distributed.py)
- [pyproject.toml](pyproject.toml)

</details>



This document details the distributed Actor-Learner-Oracle architecture that forms the foundation of the OAT framework. This architecture enables efficient online alignment of Large Language Models through parallel execution of response generation, feedback collection, and policy learning across multiple processes and GPUs.

For installation instructions, see [Installation and Setup](#1.2). For details on specific components, see [Actors](#2.1), [Learners](#2.2), and [Oracles](#2.3). For algorithm implementations, see [Learning Algorithms](#3).

## Architecture Overview

The OAT framework implements a distributed Actor-Learner-Oracle pattern that decouples response generation, feedback evaluation, and policy learning into separate processes. This separation enables parallel execution and optimal resource utilization.

### High-Level Component Interaction

```mermaid
graph TB
    Actor[ActorBase]
    Learner[LearnerBase]
    Oracle["Oracle<br/>(RewardOracleBase/PreferenceOracleBase)"]
    IPC[PlasmaShmServer]
    
    Actor -->|"generate responses"| Oracle
    Oracle -->|"feedback"| Actor
    Actor -->|"serialize_ipc()"| IPC
    IPC -->|"deserialize_ipc()"| Learner
    Learner -->|"sync_params_to_actors()"| Actor
```

**Core Components:**

| Component | Base Class | Primary Technology | Responsibility |
|-----------|-----------|-------------------|----------------|
| Actor | `ActorBase` | vLLM | Response generation with accelerated inference |
| Learner | `LearnerBase` | DeepSpeed | Policy learning with distributed training |
| Oracle | `RewardOracleBase` / `PreferenceOracleBase` | Mosec (optional) | Feedback evaluation (rewards/preferences) |
| IPC | `PlasmaShmServer` / `PlasmaShmClient` | Plasma | Efficient inter-process data transfer |

The `get_program()` function in [oat/interface.py:31-137]() orchestrates the distributed topology by creating these components as separate Launchpad nodes with appropriate GPU allocations and communication channels.

Sources: [README.md:22-34](), [oat/interface.py:31-137]()

## Component Responsibilities

### Actor Component

The Actor component generates responses from the language model policy using vLLM for efficient inference. Different actor types implement the `ActorBase` interface for different learning paradigms.

#### Actor Class Hierarchy

```mermaid
classDiagram
    class ActorBase {
        +step(prompts, formatted_prompts, refs)
        +update_weight(name, dtype, shape, empty_cache)
        +generate(prompts, sampling_params)
        +_init_process_group()
        +oracle: OracleBase
        +llm: LLM (vLLM engine)
    }
    
    class PreferenceActor {
        +step() List~PreferenceData~
        +generate() Tuple~str, str~
        -_generate_pair()
    }
    
    class RewardActor {
        +step() List~TransitionData~
        +generate_and_maybe_eval()
    }
    
    class PPOActor {
        +step() List~TransitionData~
        +_construct_trajectories()
    }
    
    ActorBase <|-- PreferenceActor
    ActorBase <|-- RewardActor
    RewardActor <|-- PPOActor
```

**Actor Instantiation**: The `get_program()` function creates actor nodes with vLLM configuration:

```python
vllm_args = {
    "model": args.pretrain,
    "tensor_parallel_size": args.num_gpus_per_actor,
    "gpu_memory_utilization": args.vllm_gpu_ratio,
    "dtype": "bfloat16" if args.bf16 else "float16",
    "enable_prefix_caching": args.enable_prefix_caching,
    "enable_sleep_mode": args.vllm_sleep,
}
```

Each actor runs on `args.num_gpus_per_actor` GPUs (1, 2, 4, or 8) with tensor parallelism enabled.

Sources: [oat/interface.py:83-93](), [README.md:25]()

### Learner Component

The Learner component processes feedback data and performs gradient-based policy updates. It implements the training loop, manages data buffers, and coordinates distributed training via DeepSpeed.

#### Learner Class Hierarchy

```mermaid
classDiagram
    class LearnerBase {
        +run()
        +learn(steps)
        +learning_step(data)
        +process_feedback_data(data)
        +collect_feedback(prompts)
        +sync_params_to_actors()
        +strategy: DeepspeedStrategy
        +pi_buffer: List
        +all_buffer: List
    }
    
    class DAPLearner {
        +learn() Dict
        +learning_step() Tuple~loss, metrics~
        +process_feedback_data()
        -PreferenceData handling
    }
    
    class RLLearner {
        +learn() Dict
        +compute_advantages()
        -TransitionData handling
    }
    
    class PPOLearner {
        +learning_step() Tuple
        +compute_ppo_advantages()
        -critic model
    }
    
    class SFTLearner {
        +learn() Dict
        -TrajectoryData handling
    }
    
    class OfflineLearner {
        +run()
        -pre-loaded data
    }
    
    LearnerBase <|-- DAPLearner
    LearnerBase <|-- RLLearner
    LearnerBase <|-- SFTLearner
    RLLearner <|-- PPOLearner
    LearnerBase <|-- OfflineLearner
```

**Key Methods:**
- `run()`: Main training loop that orchestrates feedback collection and learning
- `collect_feedback()`: Invokes actors to generate responses via `FeedbackCollector`
- `learn(steps)`: Processes buffered data and performs gradient updates
- `sync_params_to_actors()`: Broadcasts updated weights to all actors

**Data Flow**: Learners accumulate feedback in two buffers:
- `pi_buffer`: Recent data with fixed size (`args.buffer_limit_size`)
- `all_buffer`: Complete history (max 1e9 items) for offline replay

Sources: [oat/learners/__init__.py:15-32](), [oat/learners/offline.py:24-76](), [README.md:26]()

### Oracle Component

The Oracle evaluates model outputs and provides feedback signals. Oracles implement either `RewardOracleBase` (for scalar rewards) or `PreferenceOracleBase` (for pairwise comparisons).

#### Oracle Deployment Modes

```mermaid
graph TB
    subgraph "Oracle Types"
        Verifiable["Verifiable Rewards<br/>(MathOracle, CountdownOracle)<br/>Rule-based verification"]
        Lightweight["Lightweight RM<br/>(PairRM, ArmoRM)<br/>In-process evaluation"]
        Remote["Remote RM<br/>Mosec service<br/>args.remote_rm_url"]
        LLMJudge["LLM-as-Judge<br/>OpenAI API<br/>GPT-4 ranking"]
    end
    
    Actor[Actor.step] -->|"responses, refs"| Verifiable
    Actor -->|"responses"| Lightweight
    Actor -->|"HTTP request"| Remote
    Actor -->|"API call"| LLMJudge
    
    Verifiable -->|"rewards/preferences"| Actor
    Lightweight -->|"rewards/preferences"| Actor
    Remote -->|"rewards/preferences"| Actor
    LLMJudge -->|"preferences"| Actor
```

**Oracle Selection**: Based on `args.oracle` configuration:
- **Verifiable**: `MathOracle` for math reasoning, `CountdownOracle` for arithmetic tasks
- **Lightweight**: `PairRM`, `ArmoRM` loaded in actor process (requires additional GPU memory)
- **Remote**: Larger models served via Mosec at `args.remote_rm_url` (e.g., `http://rm-service:8080`)
- **LLM-as-Judge**: OpenAI API for GPT-4 based evaluation

Actors query oracles during the `step()` method to obtain feedback before serializing data to IPC.

Sources: [README.md:29-33](), [oat/oracles/countdown.py:131-166]()

## Distributed System Architecture

### GPU Resource Allocation

The `get_program()` function allocates GPUs based on `args.collocate` and `args.gpus`:

```mermaid
graph TB
    subgraph "Split Mode (args.collocate=False)"
        GPU0[GPU 0]
        GPU1[GPU 1]
        GPU2[GPU 2]
        GPU3[GPU 3]
        
        GPU0 --> Actor0[actor_0_0]
        GPU1 --> Actor0_1[actor_0_1]
        GPU2 --> Learner0[learner_0_0]
        GPU3 --> Learner1[learner_0_1]
    end
    
    subgraph "Collocated Mode (args.collocate=True)"
        GPU0c[GPU 0]
        GPU1c[GPU 1]
        
        GPU0c --> ActorC0[actor_0_0]
        GPU0c --> LearnerC0[learner_0_0]
        GPU1c --> ActorC1[actor_0_1]
        GPU1c --> LearnerC1[learner_0_1]
    end
```

**Allocation Logic** [oat/interface.py:44-57]():
```python
if args.collocate:
    actor_gpus = learner_gpus = available_gpus
else:
    actor_gpus = available_gpus[:args.gpus // 2]
    learner_gpus = available_gpus[args.gpus // 2:]
```

- **Split mode**: Actors and learners use separate GPUs (requires even number of GPUs)
- **Collocated mode**: Actors and learners share GPUs (memory-efficient but requires vLLM sleep mode)

Collocated mode enables training on fewer GPUs by time-sharing: actors sleep while learners train, then wake up for next generation cycle.

Sources: [oat/interface.py:44-64]()

### Inter-Process Communication via Plasma

Actors and learners communicate via a shared `PlasmaShmServer` node that provides zero-copy data transfer using Apache Arrow Plasma.

#### IPC Setup

The program creates a Plasma IPC server:
```python
ipc_server = program.add_node(
    lp.CourierNode(PlasmaShmServer, size_mb=args.shm_size_mb),
    label=f"ipc_server_{args.group_rank}",
)
```

Actors and learners receive handles to this server:
- Actors: `PlasmaShmClient` for serialization
- Learners: `PlasmaShmClient` for deserialization

#### Data Transfer Flow

```mermaid
sequenceDiagram
    participant Actor as Actor.step()
    participant IPC as PlasmaShmServer
    participant Collector as FeedbackCollector
    participant Learner as Learner.collect_feedback()
    
    Learner->>Collector: collect_feedback(prompts)
    Collector->>Actor: actor.step(prompts)
    Actor->>Actor: generate responses
    Actor->>Actor: query oracle
    Actor->>IPC: serialize_ipc(PreferenceData/TransitionData)
    Actor-->>Collector: return handle
    Collector->>IPC: deserialize_ipc(handle)
    IPC-->>Collector: feedback_data
    Collector-->>Learner: return feedback_data
```

**Data Types**: Serialized objects include:
- `PreferenceData`: `(prompt, chosen_response, rejected_response, ...)` for DAP algorithms
- `TransitionData`: `(prompt, response, rewards, logprobs, ...)` for RL algorithms
- `TrajectoryData`: Multi-turn conversations for SFT

The shared memory approach avoids expensive serialization/deserialization and enables efficient transfer of large datasets between processes.

Sources: [oat/interface.py:67-70](), [oat/collectors/base.py:32-179]()

## Training Loop Execution

### Online Learning Flow

The learner's `run()` method implements the main training loop:

```mermaid
sequenceDiagram
    participant Learner as LearnerBase.run()
    participant Collector as FeedbackCollector
    participant Actor as ActorBase.step()
    participant Oracle
    participant Buffer as pi_buffer/all_buffer
    
    loop Training Steps
        Learner->>Learner: Sample prompts
        Learner->>Collector: collect_feedback(prompts)
        Collector->>Actor: step(prompts, formatted_prompts, refs)
        
        Actor->>Actor: llm.generate(prompts)
        Actor->>Oracle: get_reward() or compare()
        Oracle-->>Actor: rewards/preferences
        Actor->>Actor: create PreferenceData/TransitionData
        Actor-->>Collector: IPC handle
        
        Collector->>Collector: deserialize_ipc(handle)
        Collector-->>Learner: feedback_data
        
        Learner->>Buffer: pi_buffer.extend(feedback_data)
        Learner->>Buffer: all_buffer.extend(feedback_data)
        
        Learner->>Learner: learn(steps)
        Learner->>Learner: learning_step(batch)
        
        alt Weight Sync
            Learner->>Learner: sync_params_to_actors()
            Learner->>Actor: broadcast weights via NCCL/CUDA IPC
        end
        
        alt Evaluation
            Learner->>Actor: evaluate()
            Learner->>Learner: Log metrics to WandB
        end
    end
```

**Key Stages:**
1. **Prompt Sampling**: Learner samples from `PromptDataset`
2. **Feedback Collection**: Coordinated by `FeedbackCollector` via process groups
3. **Buffer Management**: Data accumulated in `pi_buffer` (recent) and `all_buffer` (full history)
4. **Learning**: Batched gradient updates via `learn()` → `learning_step()`
5. **Weight Sync**: Periodic broadcast to actors using `sync_params_to_actors()`
6. **Evaluation**: Online evaluation and metric logging

Sources: [README.md:27-28](), [oat/collectors/base.py:95-179]()

## Process Groups and Coordination

### Distributed Process Groups

OAT uses multiple PyTorch distributed process groups for different coordination patterns:

```mermaid
graph TB
    subgraph "Main Process Group"
        L0[learner_0_0]
        L1[learner_0_1]
        L2[learner_1_0]
        L3[learner_1_1]
    end
    
    subgraph "Model Update Group"
        A0[actor_0_0]
        A1[actor_0_1]
        L0_m[learner_0_0]
        L1_m[learner_0_1]
    end
    
    subgraph "Same Actor Groups"
        direction LR
        L0_s[learner_0_0]
        L1_s[learner_0_1]
        L0_s -.->|"coordinate<br/>actor_0_0"| L1_s
        
        L2_s[learner_1_0]
        L3_s[learner_1_1]
        L2_s -.->|"coordinate<br/>actor_0_1"| L3_s
    end
```

**Process Group Types:**

| Group | Purpose | Members | Usage |
|-------|---------|---------|-------|
| Main | Global coordination | All learners | `torch.distributed.init_process_group()` |
| Model Update | Weight broadcast | Learners + Actors | `sync_params_to_actors()` via NCCL |
| Same Actor | Actor coordination | Learners sharing actor | Only rank 0 calls `actor.step()` |

**Initialization** [oat/interface.py:113-136]():
- Main group: Initialized in `get_program()` with `master_addr` and `master_port`
- Model update group: Created via `WorkerWrap.init_process_group()` in [oat/utils/distributed.py:124-155]()
- Same actor groups: Implicitly formed by learners with same `actor_id`

The "same actor group" pattern ensures that when multiple learners share an actor (collocated mode), only the group leader invokes `actor.step()`, then scatters results to group members.

Sources: [oat/interface.py:113-136](), [oat/utils/distributed.py:123-155](), [oat/collectors/base.py:100-179]()

## Program Orchestration with Launchpad

### Topology Definition via `get_program()`

The `get_program()` function in [oat/interface.py:31-137]() defines the distributed program topology:

```mermaid
graph TB
    subgraph "Launchpad Program Nodes"
        IPC[PlasmaShmServer<br/>label: ipc_server_0<br/>CourierNode]
        
        subgraph "Actor Nodes (CourierNode)"
            A0["actor_0_0<br/>GPUs: [0]<br/>vLLM(tensor_parallel_size=1)"]
            A1["actor_0_1<br/>GPUs: [1]<br/>vLLM(tensor_parallel_size=1)"]
        end
        
        subgraph "Learner Nodes (PyClassNode)"
            L0["learner_0_0<br/>GPU: 2<br/>rank=0 (master)<br/>world_size=4"]
            L1["learner_0_1<br/>GPU: 3<br/>rank=1<br/>world_size=4"]
        end
    end
    
    IPC -.->|"ipc_client handle"| A0
    IPC -.->|"ipc_client handle"| A1
    IPC -.->|"ipc_client handle"| L0
    IPC -.->|"ipc_client handle"| L1
    
    L0 -->|"actors list"| A0
    L0 -->|"actors list"| A1
    L1 -->|"actors list"| A0
    L1 -->|"actors list"| A1
```

**Node Creation Sequence** [oat/interface.py:67-136]():

1. **IPC Server**: `lp.CourierNode(PlasmaShmServer, size_mb=args.shm_size_mb)`
2. **Actors**: For each actor in `range(num_actors)`:
   ```python
   program.add_node(
       lp.CourierNode(actor_cls, ipc_server, vllm_args, args),
       label=f"actor_{args.group_rank}_{i}"
   )
   ```
3. **Learners**: For each learner in `range(len(learner_gpus))`:
   ```python
   program.add_node(
       lp.PyClassNode(
           learner_cls, 
           learner_world_size,  # total learners across groups
           rank,                # global rank
           local_rank,          # local rank within group
           master_addr, 
           master_port,
           is_master=(rank==0),
           args,
           actors,              # list of actor handles
           ipc_server           # IPC server handle
       ),
       label=f"learner_{args.group_rank}_{i}"
   )
   ```

**Environment Variables**: Each node receives `CUDA_VISIBLE_DEVICES` via `local_resources` mapping to control GPU visibility.

Sources: [oat/interface.py:31-137]()

## Conclusion

The Actor-Learner-Oracle architecture of OAT provides a robust and efficient framework for online LLM alignment. Its distributed nature allows for optimal resource utilization, while the modular design facilitates experimentation with different algorithms and components. This architecture is key to enabling high-throughput online training of large language models, achieving up to 2.5x computational efficiency compared to other implementations.

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [oat/args.py](oat/args.py)
- [pyproject.toml](pyproject.toml)

</details>



This document provides instructions for installing the Open Alignment Toolkit (OAT) and setting up its necessary dependencies. OAT is designed with a distributed Actor-Learner-Oracle architecture that requires specific dependencies and configurations for optimal performance. For information about the overall architecture, see [Architecture](#1.1).

## Prerequisites

Before installing OAT, ensure your system meets the following requirements:

- Python 3.10 (recommended)
- CUDA-compatible GPU(s) for running inference and training
- Sufficient GPU memory (8GB minimum, 24GB+ recommended for larger models)
- Linux operating system (recommended for best performance and compatibility)

## Installation Options

OAT offers two installation methods: PyPI installation for general use and development installation for contributing to the codebase.

```mermaid
flowchart TD
    A["OAT Installation Options"]
    A --> B["PyPI Installation (Recommended)"]
    A --> C["Development Installation"]
    
    B --> D["pip install vllm==0.8.4 && pip install -U oat-llm"]
    
    C --> E["git clone git@github.com:sail-sg/oat.git"]
    E --> F["cd oat"]
    F --> G["pip install vllm==0.8.4 && pip install -e ."]
```

Sources: [README.md:40-49]()

### PyPI Installation

For most users, installing OAT via PyPI is the recommended approach:

```bash
pip install vllm==0.8.4 && pip install -U oat-llm
```

This installs OAT and its primary dependency, vLLM version 0.8.4, which is required for the Actor component.

### Development Installation

If you plan to modify OAT or contribute to its development, install it in "editable" mode:

```bash
git clone git@github.com:sail-sg/oat.git
cd oat
pip install vllm==0.8.4 && pip install -e .
```

This creates an editable installation that reflects your local code changes without requiring reinstallation.

Sources: [README.md:40-49]()

## Component Setup

OAT's distributed architecture consists of three main components that require specific setup: Actor, Learner, and Oracle. The following diagram illustrates the components and their dependencies:

```mermaid
flowchart TD
    subgraph "OAT_Setup"
        A["OAT Framework Installation"]
        
        subgraph "Component_Setup"
            B["Actor Setup (vLLM)"]
            C["Learner Setup (DeepSpeed)"]
            D["Oracle Setup (Optional)"]
        end
        
        A --> B
        A --> C
        A --> D
        
        B --> B1["Model Weights Download"]
        B --> B2["vLLM Configuration"]
        
        C --> C1["DeepSpeed Configuration"]
        C --> C2["Training Parameters"]
        
        D --> D1["Remote Oracle (Mosec)"]
        D --> D2["Local Oracle"]
    end
```

Sources: [README.md:23-26]()

### Actor Setup

The Actor component uses vLLM to efficiently sample responses from language models. vLLM is automatically installed when you install OAT, but you'll need to download the model weights you plan to use.

Popular model weights can be obtained from Hugging Face. For example:
- Llama 2: `meta-llama/Llama-2-7b-hf`
- Mistral: `mistralai/Mistral-7B-v0.1`

The model will be specified in your configuration settings when running OAT.

### Learner Setup

The Learner component uses DeepSpeed for efficient model training. DeepSpeed is automatically installed with OAT, but you may need to configure its parameters for optimal performance.

DeepSpeed configuration is typically specified in a JSON file or directly in your OAT experiment configuration. Key settings include:
- ZeRO optimization level
- Offloading parameters
- Precision settings (FP16/BF16)

### Oracle Setup

OAT supports two types of Oracle implementations:

1. **Remote Oracle**: Uses Mosec as a service for model-based feedback, supporting dynamic batching and parallelism.
2. **Local Oracle**: Lightweight reward models that run within the Actor's process.

For simple testing, the local Oracle is sufficient and requires no additional setup. For production use or larger experiments, a remote Oracle provides better performance.

## System Configuration

The following diagram illustrates how OAT components are typically deployed across GPU resources:

```mermaid
flowchart TD
    subgraph "Hardware_Configuration"
        A["System Resources"]
        
        subgraph "GPU_0"
            B["Actor (vLLM)"]
        end
        
        subgraph "GPU_1"
            C["Learner (DeepSpeed)"]
        end
        
        subgraph "Additional_GPUs"
            D["Remote Oracle (Optional)"]
        end
        
        A --> B
        A --> C
        A --> D
        
        E["Inter-Process Communication (IPC)"]
        B <--> E
        C <--> E
        D <--> E
    end
```

Sources: [README.md:23-32]()

### Minimal Setup

For testing and small-scale experiments, OAT can run on as few as two GPUs:
- One GPU for the Actor (response generation)
- One GPU for the Learner (model training)

### Production Setup

For larger experiments or production use, a recommended setup includes:
- One or more GPUs for the Actor
- Multiple GPUs for the Learner with DeepSpeed distributed training
- Additional GPUs for a remote Oracle (if using large reward models)

## Verification and Troubleshooting

After installation, verify that OAT is correctly installed by checking the version:

```bash
python -c "import oat; print(oat.__version__)"
```

Expected output should match the version in the package metadata, e.g., `0.1.0`.

Sources: [oat/__about__.py:15]()

### Common Issues

1. **CUDA errors**: Ensure you have compatible CUDA drivers installed for your GPU.
2. **Memory errors**: If you encounter out-of-memory errors, try reducing batch sizes or model size.
3. **Import errors**: Make sure all dependencies are correctly installed.

## Next Steps

Once you have successfully installed OAT and set up its components, you can:

1. Explore the learning algorithms supported by OAT (see [Learning Algorithms](#2))
2. Try out example use cases, such as improving math reasoning with PPO or online preference learning (see [README.md:52-54]())
3. Run benchmarks to compare performance with other frameworks

For detailed usage instructions, refer to the documentation links in the README:
- [Improving math reasoning with PPO](./docs/reasoning_examples.md)
- [Online preference learning with active exploration](./docs/alignment_as_cdb.md)

Sources: [README.md:52-54]()

---

# Page: Core Components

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

# Page: Actors

# Actors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oat/actors/base.py](oat/actors/base.py)
- [oat/actors/preference.py](oat/actors/preference.py)
- [oat/actors/reward.py](oat/actors/reward.py)
- [oat/algorithms/apl.py](oat/algorithms/apl.py)
- [oat/algorithms/ppo.py](oat/algorithms/ppo.py)
- [oat/algorithms/xpo.py](oat/algorithms/xpo.py)

</details>



Actors are the inference and data generation components of the OAT framework. They handle text generation using vLLM, interact with feedback oracles to obtain rewards or preferences, and serialize collected data for learners. Actors operate as distributed processes that continuously sample responses from the policy and query oracles to construct training data.

For information about learner components that consume actor-generated data, see [Learners](#2.2). For oracle types and feedback mechanisms, see [Oracles](#2.3). For the complete training workflow, see [Actor-Learner-Oracle Architecture](#1.1).

---

## ActorBase: Core Architecture

The `ActorBase` class [oat/actors/base.py:36-282]() provides the foundational interface for all actor implementations. It manages vLLM engine initialization, oracle integration, and inter-process communication.

### Initialization and Configuration

Actors are initialized with three primary components:

| Component | Purpose | Configuration Source |
|-----------|---------|---------------------|
| vLLM Engine | Text generation with tensor parallelism | `vllm_args`, `OATArgs` sampling parameters |
| Oracle | Feedback mechanism (rewards/preferences) | `args.oracle`, `args.oracle_batch_size` |
| IPC Client | Data serialization to learners | `ipc_server` handle |

The initialization sequence occurs in `ActorBase.init()` [oat/actors/base.py:46-133]():

```mermaid
graph TB
    init["init(actor_id, save_path)"]
    
    subgraph "Sampling Configuration"
        sampling["SamplingParams<br/>temperature, top_p, top_k<br/>max_tokens, n"]
        eval_sampling["eval_sampling_params<br/>eval_temperature, eval_n"]
    end
    
    subgraph "vLLM Engine Setup"
        vllm_args["vllm_args.update()<br/>- seed: time_ns<br/>- worker_extension_cls<br/>- enable_lora (optional)"]
        vllm_init["vllm.LLM(**vllm_args)<br/>Retry on network errors"]
        tokenizer["self.tokenizer =<br/>llm.get_tokenizer()"]
    end
    
    subgraph "Oracle Setup"
        oracle_cls["oracles.get_cls(args.oracle)"]
        oracle_init["oracle_cls(reward_model_path,<br/>tokenizer_path,<br/>remote_rm_url)"]
    end
    
    subgraph "IPC Setup"
        ipc["PlasmaShmClient(ipc_server)"]
    end
    
    init --> sampling
    init --> eval_sampling
    init --> vllm_args
    vllm_args --> vllm_init
    vllm_init --> tokenizer
    init --> oracle_cls
    oracle_cls --> oracle_init
    init --> ipc
    
    style init fill:#f9f9f9
    style vllm_init fill:#f9f9f9
    style oracle_init fill:#f9f9f9
```

**Sources:** [oat/actors/base.py:46-133]()

### vLLM Integration

Actors leverage vLLM for high-throughput inference with the following features:

**LoRA Support**: When `args.lora_rank > 0` and `args.lora_sync_only` is enabled, actors use `LoRARequest` objects [oat/actors/base.py:86-91]() to apply parameter-efficient adapters. The LoRA path is updated dynamically via `update_lora_path()` [oat/actors/base.py:232-233]().

**BOS Token Handling**: vLLM automatically prepends the BOS token, so actors strip it from input prompts [oat/actors/base.py:151-153]() and verify its presence in outputs [oat/actors/base.py:169-171]().

**Process Group Management**: For weight synchronization, actors initialize a distributed process group via `init_process_group()` [oat/actors/base.py:207-220]() that enables NCCL/CUDA IPC communication with learners.

**Sources:** [oat/actors/base.py:73-116](), [oat/actors/base.py:135-174]()

---

## Actor Type Taxonomy

The OAT framework provides three primary actor types, each specialized for different learning paradigms:

```mermaid
graph LR
    ActorBase["ActorBase<br/>(Abstract Base)"]
    
    subgraph "Concrete Implementations"
        RewardActor["RewardActor<br/>RL with scalar rewards"]
        PreferenceActor["PreferenceActor<br/>Preference learning"]
        PPOActor["PPOActor<br/>PPO with value functions"]
    end
    
    subgraph "Specialized Variants"
        APLActor["APLActor<br/>Active preference learning"]
        XPOActor["XPOActor<br/>Exploratory preference"]
    end
    
    ActorBase --> RewardActor
    ActorBase --> PreferenceActor
    RewardActor --> PPOActor
    PreferenceActor --> APLActor
    PreferenceActor --> XPOActor
    
    RewardActor -.generates.-> TransitionData["TransitionData<br/>prompt, responses, rewards"]
    PreferenceActor -.generates.-> PreferenceData["PreferenceData<br/>prompt, chosen, rejected"]
    PPOActor -.generates.-> TransitionDataWithLogprobs["TransitionData<br/>+ response_logprobs"]
```

**Sources:** [oat/actors/base.py:36](), [oat/actors/reward.py:26](), [oat/actors/preference.py:29](), [oat/algorithms/ppo.py:117]()

### RewardActor

`RewardActor` [oat/actors/reward.py:26-141]() is designed for reinforcement learning scenarios where the oracle provides scalar rewards. It generates `args.num_samples` responses per prompt and queries the oracle to obtain rewards for each response.

**Key Features:**
- Enables logprobs collection for RL algorithms: `self.sampling_params.logprobs = 1` [oat/actors/reward.py:36]()
- Generates multiple responses per prompt in a single forward pass
- Queries oracle via `oracle.get_reward()` returning reward arrays
- Constructs `TransitionData` objects with prompt, responses, and rewards

**Data Flow in `step()` method** [oat/actors/reward.py:89-141]():

1. Generate `n` responses per prompt via `self.generate()` [oat/actors/reward.py:100-103]()
2. Flatten candidates and prompts for batch oracle queries [oat/actors/reward.py:110-122]()
3. Reshape rewards to `(num_prompts, num_samples)` [oat/actors/reward.py:122]()
4. Create `TransitionData` with metrics and serialize via IPC [oat/actors/reward.py:130-141]()

**Sources:** [oat/actors/reward.py:26-141]()

### PreferenceActor

`PreferenceActor` [oat/actors/preference.py:29-264]() is specialized for preference-based learning (DPO, IPO, etc.) where the oracle compares pairs of responses.

**Key Features:**
- Requires `args.num_samples >= 2` for pairwise comparisons [oat/actors/preference.py:37-39]()
- Supports exploration methods via `Explorer` or `ModelBasedExplorer` [oat/actors/preference.py:43-71]()
- Optional Best-of-N evaluation for quality assessment [oat/actors/preference.py:76-90]()
- Constructs `PreferenceData` with chosen/rejected response pairs

**Exploration Integration** [oat/actors/preference.py:166-174]():

When `args.exp_method != "no"`, actors use an exploration module to select informative response pairs from `n > 2` candidates. This requires a reward model backbone loaded on the actor GPU [oat/actors/preference.py:52-64]().

**Oracle Comparison** [oat/actors/preference.py:183-198]():

The oracle returns Bradley-Terry probabilities `bt_probs` indicating the probability that the first response is preferred. Binary feedback is determined by:
- Sampling from Bernoulli distribution if `args.bt_sample` is enabled [oat/actors/preference.py:195-198]()
- Thresholding at 0.5 otherwise

**Sources:** [oat/actors/preference.py:29-264]()

### PPOActor

`PPOActor` [oat/algorithms/ppo.py:117-213]() extends `RewardActor` to provide additional data required for Proximal Policy Optimization, specifically response logprobs at the token level.

**Enhanced Data Collection** [oat/algorithms/ppo.py:119-212]():

```mermaid
graph TB
    step["step(prompts, formatted_prompts, references)"]
    
    subgraph "Generation"
        gen["generate(formatted_prompts)<br/>vLLM sampling"]
        extract["Extract for each output:<br/>- token_ids<br/>- logprobs per token<br/>- finish_reason"]
    end
    
    subgraph "Oracle Feedback"
        flatten["Flatten candidates<br/>itertools.chain.from_iterable"]
        oracle["oracle.get_reward()<br/>Batch reward queries"]
        reshape["Reshape rewards to<br/>(num_prompts, num_samples)"]
    end
    
    subgraph "TransitionData Construction"
        dense["Create dense_rewards:<br/>[0, 0, ..., final_reward]"]
        penalties["Apply penalties:<br/>- non_stop_penalty<br/>- non_stop_fixed_reward"]
        mask["Set loss_mask based on<br/>ignore_no_eos flag"]
        transition["TransitionData(<br/>prompt, prompt_ids,<br/>response, response_ids,<br/>response_logprobs,<br/>rewards, loss_mask)"]
    end
    
    step --> gen
    gen --> extract
    extract --> flatten
    flatten --> oracle
    oracle --> reshape
    reshape --> dense
    dense --> penalties
    penalties --> mask
    mask --> transition
    transition --> serialize["ipc_client.serialize_ipc()"]
```

**Response Logprobs Extraction** [oat/algorithms/ppo.py:150-155]():

For each generated response, PPOActor extracts token-level logprobs from vLLM outputs:
```python
logps = [item[token_ids[i]].logprob for i, item in enumerate(logps)]
```

These logprobs are stored in `TransitionData.response_logprobs` and later used to compute importance sampling ratios during PPO updates.

**Reward Shaping** [oat/algorithms/ppo.py:193-197]():

PPOActor supports special handling for responses that don't generate EOS tokens within the budget:
- Apply fixed reward via `args.non_stop_fixed_reward` 
- Add penalty via `args.non_stop_penalty`
- Optionally ignore these samples via `args.ignore_no_eos`

**Sources:** [oat/algorithms/ppo.py:117-213]()

---

## Generation Pipeline

The text generation pipeline is implemented in `ActorBase.generate()` [oat/actors/base.py:135-174]() and handles both text and token-based inputs:

### Generation Flow

```mermaid
sequenceDiagram
    participant Learner
    participant Actor
    participant vLLM as vLLM Engine
    participant Oracle
    
    Learner->>Actor: collect_feedback(prompts)
    
    rect rgb(250, 250, 250)
        Note over Actor: Generation Phase
        Actor->>Actor: Set generate_mode = True
        
        alt LoRA enabled
            Actor->>Actor: Create LoRARequest(lora_path)
        end
        
        alt Text input
            Actor->>Actor: Remove BOS token prefix
            Actor->>vLLM: generate(prompts, sampling_params,<br/>lora_request, use_tqdm=False)
        else Token input
            Actor->>vLLM: generate(prompt_token_ids,<br/>sampling_params, lora_request)
        end
        
        vLLM-->>Actor: List[RequestOutput]
        Actor->>Actor: Verify BOS token in output
        Actor->>Actor: Set generate_mode = False
    end
    
    rect rgb(250, 250, 250)
        Note over Actor: Oracle Query Phase
        Actor->>Oracle: get_reward() or compare()
        Oracle-->>Actor: Rewards or preferences
    end
    
    rect rgb(250, 250, 250)
        Note over Actor: Serialization Phase
        Actor->>Actor: Construct TransitionData/<br/>PreferenceData
        Actor->>Actor: ipc_client.serialize_ipc(data)
    end
    
    Actor-->>Learner: IPC handle
```

**Sources:** [oat/actors/base.py:135-174]()

### Sampling Parameters

Actors maintain two sets of sampling parameters for training and evaluation:

| Parameter | Training (`sampling_params`) | Evaluation (`eval_sampling_params`) |
|-----------|------------------------------|-------------------------------------|
| Temperature | `args.temperature` | `args.eval_temperature` |
| Top-p | `args.top_p` | `args.eval_top_p` |
| Top-k | `args.top_k` | `args.eval_top_k` |
| Max tokens | `args.generate_max_length` | `args.eval_generate_max_length` |
| n (samples) | `args.num_samples` | `args.eval_n` |

**Sources:** [oat/actors/base.py:58-71]()

---

## Oracle Integration

Actors query oracles to obtain feedback signals that guide learning. The oracle type is determined by `args.oracle` and instantiated during actor initialization [oat/actors/base.py:121-132]().

### Oracle Query Patterns

Different actor types use distinct oracle interfaces:

**RewardActor**: Queries `oracle.get_reward()` [oat/actors/reward.py:109-121]()
```python
rewards, oracle_info = self.oracle.get_reward(
    prompts,              # List of prompts (repeated for n samples)
    responses,            # Flattened list of all responses
    references,           # Reference answers (optional)
)
```
Returns numpy array of shape `(num_prompts * n,)` containing scalar rewards.

**PreferenceActor**: Queries `oracle.compare()` [oat/actors/preference.py:184-191]()
```python
bt_probs, _ = self.oracle.compare(
    prompts,
    [candidates[i][0] for i in range(len(prompts))],  # First responses
    [candidates[i][1] for i in range(len(prompts))],  # Second responses
    batch_size=self.oracle_batch_size,
    return_probs=True,
    disable_tqdm=True,
)
```
Returns Bradley-Terry probabilities indicating preference strength.

### Oracle Configuration

| Argument | Purpose | Example Values |
|----------|---------|----------------|
| `args.oracle` | Oracle type identifier | `"pairrm"`, `"remote"`, `"math"` |
| `args.oracle_batch_size` | Batch size for oracle queries | `16`, `32` |
| `args.remote_rm_url` | URL for remote reward model API | `"http://localhost:8000"` |
| `args.remote_rm_client_workers` | Concurrent workers for remote RM | `8` |

**Sources:** [oat/actors/base.py:121-133](), [oat/actors/reward.py:109-128](), [oat/actors/preference.py:183-198]()

---

## Weight Synchronization

Actors receive updated policy weights from learners throughout training to maintain on-policy behavior. This synchronization uses PyTorch distributed primitives and CUDA IPC for efficient inter-process communication.

### Synchronization Mechanism

The weight update process involves three key methods in `ActorBase`:

```mermaid
graph TB
    subgraph "Learner Side"
        learner_sync["sync_params_to_actors()"]
        get_handles["Get CUDA IPC handles<br/>for each parameter"]
    end
    
    subgraph "Communication"
        broadcast["torch.distributed.broadcast()<br/>via model_update_group"]
    end
    
    subgraph "Actor Side"
        init_pg["init_process_group()<br/>Setup distributed group"]
        update_weight["update_weight()<br/>Receive parameter updates"]
        collective_rpc["llm.collective_rpc()<br/>Update vLLM worker weights"]
    end
    
    learner_sync --> get_handles
    get_handles --> broadcast
    broadcast --> update_weight
    update_weight --> collective_rpc
    
    init_pg -.initializes.-> broadcast
```

**Process Group Initialization** [oat/actors/base.py:207-220]():

Actors call `init_process_group()` during setup to join the distributed communication group. This method uses `llm.collective_rpc()` to propagate the group initialization to all vLLM worker processes.

**Weight Update** [oat/actors/base.py:225-230]():

The `update_weight()` method receives:
- `name`: Parameter name in the model
- `dtype`: Data type encoding
- `shape`: Parameter tensor shape  
- `cuda_ipc_handles`: Shared memory handles for zero-copy transfer
- `empty_cache`: Flag to clear GPU cache after update

This method delegates to vLLM workers via collective RPC, ensuring all tensor-parallel shards are updated atomically.

**LoRA Path Update** [oat/actors/base.py:232-233]():

For LoRA training, actors update the adapter path via `update_lora_path()`. The new LoRA weights are loaded lazily on the next generation call when constructing the `LoRARequest` object [oat/actors/base.py:142-147]().

**Sources:** [oat/actors/base.py:207-233](), [oat/learners/base.py:sync_params_to_actors]()

---

## Memory Management

Actors implement sleep/wake mechanisms to optimize GPU memory usage, particularly important when actors and learners are collocated on the same GPUs.

### Sleep and Wake Operations

**Sleep** [oat/actors/base.py:238-243]():
```python
def sleep(self, level=1):
    """Offload model weights & kv cache to CPU."""
    self.llm.sleep(level=level)
```

The `level` parameter controls the aggressiveness of offloading:
- `level=1`: Offload KV cache only
- `level=2`: Offload both KV cache and model weights

**Wake Up** [oat/actors/base.py:245-246]():
```python
def wake_up(self):
    """Restore model weights & kv cache to GPU."""
    self.llm.wake_up()
```

### Evaluation Mode State Management

During evaluation, actors may temporarily cache behavior policy weights [oat/actors/base.py:257-281]():

**`notify_eval_start()`** [oat/actors/base.py:257-268]():
- Sets `self.eval_mode = True`
- Optionally resets prefix cache if enabled
- Offloads current weights to CPU

**`notify_eval_done()`** [oat/actors/base.py:270-281]():
- Restores weights from CPU cache
- Resets prefix cache if enabled
- Sets `self.eval_mode = False`

These methods enable evaluating different checkpoints without permanently overwriting the training policy.

**Sources:** [oat/actors/base.py:238-281]()

---

## Data Serialization and IPC

Actors serialize generated data and transfer it to learners via Plasma shared memory for efficient inter-process communication.

### IPC Data Flow

```mermaid
graph LR
    subgraph "Actor Process"
        data["TransitionData or<br/>PreferenceData list"]
        serialize["ipc_client.serialize_ipc(data)"]
        handle["Return DataID handle"]
    end
    
    subgraph "Plasma Shared Memory"
        plasma["PlasmaShmServer<br/>Zero-copy storage"]
    end
    
    subgraph "Learner Process"
        deserialize["ipc_client.deserialize_ipc(handle)"]
        process["Process feedback data"]
        buffer["Add to pi_buffer"]
    end
    
    data --> serialize
    serialize --> plasma
    plasma --> handle
    handle -.returned to learner.-> deserialize
    deserialize --> process
    process --> buffer
```

### Serialization Call Sites

Each actor's `step()` method concludes by serializing its generated data:

**RewardActor** [oat/actors/reward.py:140-141]():
```python
trajectory_data = [TransitionData(...) for i in range(len(prompts))]
handle = self.ipc_client.serialize_ipc(trajectory_data)
return handle
```

**PreferenceActor** [oat/actors/preference.py:262-263]():
```python
preference_data = [PreferenceData(...) for i in range(len(prompts))]
handle = self.ipc_client.serialize_ipc(preference_data)
return handle
```

**PPOActor** [oat/algorithms/ppo.py:211-212]():
```python
trajectory_data = [TransitionData(...) for i in range(len(trajectory_data))]
handle = self.ipc_client.serialize_ipc(trajectory_data)
return handle
```

The returned `handle` (of type `DataID`) is passed back to the learner, which deserializes the data and adds it to the replay buffer.

**Sources:** [oat/actors/reward.py:140-141](), [oat/actors/preference.py:262-263](), [oat/algorithms/ppo.py:211-212](), [oat/utils/ipc.py]()

---

## Advanced Actor Variants

### APLActor: Active Preference Learning

`APLActor` [oat/algorithms/apl.py:54-150]() implements active data selection based on predictive entropy and implicit reward margins:

**Generation with Entropy Filtering** [oat/algorithms/apl.py:61-84]():
1. Generate `n` responses per prompt
2. Estimate predictive entropy from cumulative logprobs
3. Select top-k prompts with highest entropy
4. Return outputs and filtered indices via IPC

**Deferred Oracle Queries** [oat/algorithms/apl.py:86-149]():

Unlike standard actors, APLActor defers oracle queries until after the learner computes implicit reward margins (see [Active Preference Learning](#3.5)). The `query_oracle()` method is called by the learner with pre-filtered candidates.

**Sources:** [oat/algorithms/apl.py:54-150]()

### XPOActor: Exploratory Preference Optimization

`XPOActor` [oat/algorithms/xpo.py:37-82]() generates one response from the current policy and one from a reference policy for exploratory comparison:

**Dual-Policy Generation** [oat/algorithms/xpo.py:54-81]():
```python
for llm in [self.llm, self.ref_llm]:
    outputs = llm.generate(prompts, sampling_params)
    # Collect responses from both policies
```

When `args.xpo_offload_actor_ref` is enabled, XPOActor caches reference weights to CPU and loads them on-demand to save memory [oat/algorithms/xpo.py:44-53]().

**Sources:** [oat/algorithms/xpo.py:37-82]()

---

## Integration with Feedback Collection

Actors are orchestrated by `FeedbackCollector` (see [Feedback Collection and IPC](#4.3)), which coordinates the generation workflow:

1. **Prompt Distribution**: Collector sends prompt batches to actors
2. **Actor Execution**: Actors call `step()` or `generate_and_maybe_eval()`
3. **Handle Return**: Actors return IPC handles to serialized data
4. **Deserialization**: Collector deserializes data for learner consumption

This decoupling enables flexible actor-learner ratios and supports both synchronous and asynchronous collection patterns.

**Sources:** [oat/utils/ipc.py](), [oat/learners/base.py:collect_feedback]()

---

# Page: Learners

# Learners

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oat/interface.py](oat/interface.py)
- [oat/learners/__init__.py](oat/learners/__init__.py)
- [oat/learners/base.py](oat/learners/base.py)
- [oat/learners/dap.py](oat/learners/dap.py)
- [oat/learners/offline.py](oat/learners/offline.py)
- [oat/learners/rl.py](oat/learners/rl.py)

</details>



Learners are the training component of the OAT framework responsible for updating LLM policies using feedback data collected from Actors. They implement the core learning algorithms (PPO, DPO, SimPO, etc.), manage distributed training with DeepSpeed, and synchronize updated weights back to Actors for online learning.

For information about response generation and feedback collection, see [Actors](#2.1). For oracle-based reward and preference models, see [Oracles](#2.3). For detailed algorithm implementations, see [Learning Algorithms](#3). For distributed training infrastructure, see [Distributed Training with DeepSpeed](#4.1).

---

## Overview

The learner subsystem consists of a base class `LearnerBase` and several algorithm-specific implementations. Learners operate as separate processes in the distributed topology, receiving serialized feedback data via IPC, performing gradient updates, and broadcasting model weights to Actor processes.

### Learner Types

| Learner Class | Algorithms Supported | Data Type | Purpose |
|---------------|---------------------|-----------|---------|
| `DAPLearner` | DPO, IPO, SimPO, SLiC, LR_DPO, BNF | `PreferenceData` | Direct alignment from pairwise preferences |
| `RLLearner` | GRPO, Dr.GRPO | `TransitionData` | Reinforcement learning with advantage estimation |
| `PPOLearner` | PPO, PPO Multi-Turn | `TransitionData` | PPO with critic-based value estimation |
| `SFTLearner` | SFT | `TrajectoryData` | Supervised fine-tuning on demonstrations |
| `OfflineLearner` | Any (offline mode) | Pre-loaded | Training on pre-collected datasets |

**Sources:** [oat/learners/__init__.py:15-32](), [oat/learners/base.py:53-54](), [oat/learners/dap.py:37-38](), [oat/learners/rl.py:38-39]()

---

## LearnerBase Architecture

The `LearnerBase` class ([oat/learners/base.py:53-834]()) provides the foundation for all learner implementations. It inherits from both `abc.ABC` for abstract method enforcement and `DistributedLauncher` for distributed execution.

```mermaid
graph TB
    subgraph "LearnerBase Core"
        LearnerBase["LearnerBase<br/>(base.py:53)"]
        
        subgraph "Initialization"
            init["_init()<br/>(base.py:75)"]
            model["self.model: LLM<br/>(base.py:97)"]
            tokenizer["self.tokenizer<br/>(base.py:120)"]
            optimizer["self.optimizer<br/>(base.py:143)"]
            scheduler["self.scheduler<br/>(base.py:160)"]
        end
        
        subgraph "Data Management"
            pi_buffer["self.pi_buffer<br/>deque(maxlen)<br/>(base.py:130)"]
            all_buffer["self.all_buffer<br/>deque(1e9)<br/>(base.py:131)"]
            prompts_dataset["self.prompts_dataset<br/>(base.py:133)"]
        end
        
        subgraph "Coordination"
            collector["self.collector<br/>FeedbackCollector<br/>(base.py:172-180)"]
            actors["self.actors<br/>List[ActorBase]<br/>(base.py:72)"]
            ipc_server["self.ipc_server<br/>PlasmaShmServer<br/>(base.py:73)"]
        end
        
        subgraph "Process Groups"
            model_update_group["self._model_update_group<br/>(base.py:261)"]
            same_actor_group["self._same_actor_group<br/>(base.py:271-301)"]
        end
    end
    
    LearnerBase --> init
    init --> model
    init --> tokenizer
    init --> optimizer
    init --> scheduler
    init --> pi_buffer
    init --> all_buffer
    init --> prompts_dataset
    init --> collector
    
    collector --> actors
    collector --> ipc_server
    
    init --> model_update_group
    init --> same_actor_group
```

**Sources:** [oat/learners/base.py:53-304]()

### Key Attributes

- **`self.model`**: The policy LLM being trained, wrapped with DeepSpeed optimizations
- **`self.tokenizer`**: Tokenizer for processing text, loaded from pretrained model
- **`self.optimizer`**: Adam optimizer with configurable betas and weight decay
- **`self.scheduler`**: Learning rate scheduler (cosine, linear, polynomial)
- **`self.pi_buffer`**: Fixed-size deque storing recent feedback data for training
- **`self.all_buffer`**: Unbounded buffer storing complete training history (optional)
- **`self.collector`**: `FeedbackCollector` or `AsyncFeedbackCollector` for actor coordination
- **`self._model_update_group`**: Process group for weight broadcasting to actors
- **`self._same_actor_group`**: Process group for coordination among ranks sharing an actor

**Sources:** [oat/learners/base.py:75-304]()

### Abstract Methods

Each learner implementation must define three core methods:

```python
@abc.abstractmethod
def process_feedback_data(self, data_list: List[Union[PreferenceData, TransitionData]]):
    """Process collected feedback data, e.g., adding it to buffer."""

@abc.abstractmethod
def learn(self, learning_round: int):
    """Agent learning given the current data in the buffer."""

@abc.abstractmethod
def learning_step(self, data):
    """Agent learning step."""
```

**Sources:** [oat/learners/base.py:429-441]()

---

## Learner Lifecycle

The learner follows a structured lifecycle from initialization through training to checkpoint saving.

```mermaid
sequenceDiagram
    participant LP as "Launchpad<br/>Program"
    participant LB as "LearnerBase.run()<br/>(base.py:323)"
    participant Init as "_init()<br/>(base.py:75)"
    participant Loop as "Training Loop<br/>(base.py:346-413)"
    participant Collector as "FeedbackCollector<br/>(base.py:360)"
    participant Actor as "Actors"
    participant Learn as "learn()<br/>(abstract)"
    participant Sync as "sync_params_to_actors()<br/>(base.py:696)"
    participant Eval as "evaluate()<br/>(base.py:607)"
    
    LP->>LB: run()
    LB->>Init: _init(args, actors)
    
    Init->>Init: Setup DeepSpeed strategy
    Init->>Init: Create save_path directory
    Init->>Actor: async init actors
    Init->>Init: Initialize model (LLM)
    Init->>Init: Load tokenizer
    Init->>Init: Prepare buffers (pi_buffer, all_buffer)
    Init->>Init: Create optimizer & scheduler
    Init->>Init: Setup collector (Sync/Async)
    Init->>Init: Initialize WandB logging
    Init->>Actor: Wait for actor init
    Init->>Init: Setup process groups
    Init-->>LB: Initialization complete
    
    LB->>Eval: Initial evaluation (if not debug)
    
    loop For each prompt epoch
        loop For each batch in prompts_dataloader
            Loop->>Collector: collect_feedback(prompts)
            Collector->>Actor: Generate responses
            Actor-->>Collector: Feedback data
            Collector-->>Loop: feedback_data, actor_info
            
            Loop->>Loop: process_feedback_data()
            
            alt Every update_interval steps
                Loop->>Loop: _pre_learning() [vllm sleep]
                Loop->>Learn: learn(round)
                Learn-->>Loop: train_info
                Loop->>Loop: _post_learning() [vllm wake]
                
                alt Every sync_params_every rounds
                    Loop->>Sync: sync_params_to_actors()
                    Sync->>Actor: Broadcast weights
                end
                
                Loop->>Eval: eval_and_log(train_info)
            end
        end
    end
    
    LB->>Eval: Final evaluation & save
    LB->>LB: Close WandB & stop
```

**Sources:** [oat/learners/base.py:323-428]()

### Initialization Process

The `_init()` method ([oat/learners/base.py:75-304]()) performs extensive setup:

1. **Strategy Setup**: Configure DeepSpeed distributed training strategy
2. **Workspace Preparation**: Create save directories for models and LoRA weights
3. **Async Actor Initialization**: Fire off actor initialization futures
4. **Model Initialization**: Create policy `LLM` with LoRA/quantization settings
5. **Tokenizer Loading**: Load tokenizer and configure chat template
6. **Data Preparation**: Initialize buffers and dataset loaders
7. **Optimizer Creation**: Setup Adam optimizer with learning rate scheduler
8. **Collector Setup**: Initialize `FeedbackCollector` or `AsyncFeedbackCollector`
9. **Logging**: Configure WandB if enabled
10. **Process Groups**: Setup distributed communication groups for weight sync

**Sources:** [oat/learners/base.py:75-304]()

---

## Learner Implementations

### DAPLearner

`DAPLearner` ([oat/learners/dap.py:37-376]()) implements Direct Alignment from Preferences algorithms including DPO, IPO, SimPO, SLiC, LR_DPO, and BNF.

```mermaid
graph TB
    subgraph "DAPLearner Components"
        DAPLearner["DAPLearner<br/>(dap.py:37)"]
        
        subgraph "Models"
            model["self.model<br/>Policy LLM"]
            ref_model["self.ref_model<br/>Reference LLM<br/>(dap.py:46-53)"]
        end
        
        subgraph "Loss Functions"
            dpo_loss["DPOLoss<br/>(dap.py:74-81)"]
            simpo_loss["SimPOLoss<br/>(dap.py:83-85)"]
            bnf_loss["BNFLoss<br/>(dap.py:87)"]
        end
        
        subgraph "Data Processing"
            process_feedback["process_feedback_data()<br/>(dap.py:94)"]
            dataset["PreferenceDataset<br/>(dap.py:91)"]
        end
        
        subgraph "Training"
            learn["learn()<br/>(dap.py:110)"]
            learning_step["learning_step()<br/>(dap.py:193)"]
            concatenated_forward["concatenated_forward()<br/>(dap.py:272)"]
            get_batch_logps["get_batch_logps()<br/>(dap.py:347)"]
        end
    end
    
    DAPLearner --> model
    DAPLearner --> ref_model
    DAPLearner --> dpo_loss
    DAPLearner --> simpo_loss
    DAPLearner --> bnf_loss
    DAPLearner --> process_feedback
    DAPLearner --> learn
    
    process_feedback --> dataset
    learn --> learning_step
    learning_step --> concatenated_forward
    learning_step --> get_batch_logps
```

**Key Features:**

- **Reference Model Handling**: Loads separate reference model for KL-regularization (except SimPO/SFT)
- **Concatenated Forward Pass**: Processes chosen and rejected responses together for efficiency ([dap.py:272-316]())
- **Loss Selection**: Automatically selects appropriate loss function based on algorithm type
- **Preference Data**: Works with `PreferenceData` containing prompt, chosen_response, rejected_response

**Algorithm-Specific Behavior:**

| Algorithm | Reference Model | Loss Function | Average Log Prob |
|-----------|----------------|---------------|------------------|
| DPO | Required | `DPOLoss` | No |
| IPO | Required | `DPOLoss` | Yes |
| SimPO | Not used | `SimPOLoss` | Yes |
| SLiC | Required | `DPOLoss` | No |
| LR_DPO | Required | `DPOLoss` | Yes |
| BNF | Required | `BNFLoss` | No |

**Sources:** [oat/learners/dap.py:37-376]()

### RLLearner

`RLLearner` ([oat/learners/rl.py:38-201]()) implements reinforcement learning algorithms (GRPO, Dr.GRPO) that use advantage-based policy gradients.

```mermaid
graph TB
    subgraph "RLLearner Components"
        RLLearner["RLLearner<br/>(rl.py:38)"]
        
        subgraph "Models"
            model["self.model<br/>Policy LLM"]
            ref_model["self.ref_model<br/>Reference LLM<br/>(rl.py:49-56)"]
            critic["self.critic<br/>Value Model<br/>(rl.py:74-86)"]
        end
        
        subgraph "Optimizers"
            optimizer["self.optimizer<br/>Policy optimizer"]
            critic_optimizer["self.critic_optimizer<br/>(rl.py:93-98)"]
            critic_scheduler["self.critic_scheduler<br/>(rl.py:103-111)"]
        end
        
        subgraph "Data Processing"
            process_feedback["process_feedback_data()<br/>(rl.py:124)"]
            dataset["TransitionDataset<br/>(rl.py:121)"]
        end
        
        subgraph "Training"
            learn["learn()<br/>(rl.py:137)"]
            learning_step["learning_step()<br/>(abstract)"]
        end
    end
    
    RLLearner --> model
    RLLearner --> ref_model
    RLLearner --> critic
    RLLearner --> optimizer
    RLLearner --> critic_optimizer
    RLLearner --> critic_scheduler
    RLLearner --> process_feedback
    RLLearner --> learn
    
    process_feedback --> dataset
    learn --> learning_step
```

**Key Features:**

- **Optional Reference Model**: Loaded only if `args.beta > 0` or `args.kl_penalty_coef > 0` for KL regularization
- **Critic Network**: Separate value model for PPO-style algorithms ([rl.py:74-117]())
- **Dual Optimization**: Separate optimizers and schedulers for policy and critic
- **Transition Data**: Works with `TransitionData` containing prompt, response, rewards, logprobs

**Sources:** [oat/learners/rl.py:38-201]()

### OfflineLearner

`OfflineLearner` ([oat/learners/offline.py:24-76]()) enables training on pre-collected datasets without online actor generation.

```mermaid
graph LR
    subgraph "OfflineLearner Flow"
        init["_init()<br/>(offline.py:26)"]
        load["Load pre-collected<br/>data to all_buffer"]
        loop["Training Loop<br/>(offline.py:40-62)"]
        fetch["Fetch from<br/>all_buffer"]
        extend["Extend pi_buffer<br/>(offline.py:48-49)"]
        learn["learn()<br/>(inherited)"]
        shuffle["Shuffle buffer<br/>(offline.py:64-66)"]
    end
    
    init --> load
    load --> loop
    loop --> fetch
    fetch --> extend
    extend --> learn
    learn --> loop
    loop --> shuffle
    shuffle --> loop
```

**Key Differences from Online Learning:**

1. **No Actor Coordination**: Skips feedback collection from actors
2. **Pre-loaded Buffer**: Data loaded into `all_buffer` during initialization
3. **Direct Sampling**: Fetches batches directly from `all_buffer` instead of calling actors
4. **Simplified Flow**: No weight synchronization or vLLM sleep/wake cycles
5. **Epoch Shuffling**: Reshuffles `all_buffer` between epochs for randomization

**Sources:** [oat/learners/offline.py:24-76]()

---

## Training Loop

The core training loop ([oat/learners/base.py:346-413]()) orchestrates feedback collection, learning, and evaluation.

### Loop Structure

```mermaid
graph TB
    subgraph "Training Loop Components"
        epoch_loop["Prompt Epoch Loop<br/>(base.py:346-411)"]
        batch_loop["Batch Loop<br/>(base.py:356-406)"]
        
        subgraph "Feedback Collection"
            collect["collector.collect_feedback()<br/>(base.py:360-362)"]
            process["process_feedback_data()<br/>(base.py:370)"]
        end
        
        subgraph "Learning Phase"
            check_interval["Check update_interval<br/>(base.py:388)"]
            pre_learning["_pre_learning()<br/>(base.py:389)"]
            learn["learn()<br/>(base.py:390)"]
            post_learning["_post_learning()<br/>(base.py:391)"]
        end
        
        subgraph "Synchronization"
            check_sync["Check sync_params_every<br/>(base.py:393-396)"]
            sync["sync_params_to_actors()<br/>(base.py:396)"]
        end
        
        subgraph "Buffer Management"
            check_clear["Check buffer_clear_every<br/>(base.py:398-401)"]
            clear["pi_buffer.clear()<br/>(base.py:401)"]
        end
        
        subgraph "Logging"
            eval_and_log["eval_and_log()<br/>(base.py:403)"]
        end
    end
    
    epoch_loop --> batch_loop
    batch_loop --> collect
    collect --> process
    process --> check_interval
    check_interval -->|Every N steps| pre_learning
    pre_learning --> learn
    learn --> post_learning
    post_learning --> check_sync
    check_sync -->|Every M rounds| sync
    sync --> check_clear
    check_clear -->|Every K rounds| clear
    clear --> eval_and_log
    eval_and_log --> batch_loop
```

**Sources:** [oat/learners/base.py:346-413]()

### Update Intervals

The learner uses several configurable intervals to control training dynamics:

| Interval | Configuration | Purpose |
|----------|---------------|---------|
| `update_interval` | `rollout_batch_size / (world_size * rollout_batch_size_per_device)` | Steps between learning rounds |
| `sync_params_every` | `args.sync_params_every` | Learning rounds between weight broadcasts |
| `buffer_clear_every` | `args.buffer_clear_every` | Learning rounds between buffer clears |
| `eval_steps` | `args.eval_steps` | Steps between evaluations |
| `save_steps` | `args.save_steps` | Steps between checkpoint saves |

**Sources:** [oat/learners/base.py:203-211](), [oat/learners/base.py:388-403]()

### vLLM Sleep/Wake Coordination

When `args.vllm_sleep` is enabled, the learner manages vLLM engine memory during training:

```python
def _pre_learning(self):
    # Let vLLM sleep before training to free GPU memory
    # (base.py:822-833)

def _post_learning(self):
    # Wake up vLLM after training
    # (base.py:807-820)
```

This optimization reduces memory contention between training and inference.

**Sources:** [oat/learners/base.py:807-834]()

---

## Weight Synchronization

Weight synchronization ([oat/learners/base.py:696-806]()) broadcasts updated model parameters from learners to actors for online learning.

```mermaid
graph TB
    subgraph "Weight Synchronization Flow"
        sync["sync_params_to_actors()<br/>(base.py:696)"]
        broadcast["_broadcast_to_vllm()<br/>(base.py:703)"]
        
        subgraph "Preparation"
            barrier["dist.barrier()<br/>(base.py:704)"]
            wait_generation["Wait for actors<br/>if async<br/>(base.py:706-711)"]
            reset_cache["Reset prefix cache<br/>(base.py:713-717)"]
        end
        
        subgraph "LoRA Sync"
            check_lora["Check lora_rank > 0<br/>(base.py:719)"]
            lora_merge["Merge adapter<br/>(base.py:725)"]
            lora_disk["Save to disk<br/>(base.py:748-758)"]
            lora_broadcast["Broadcast merged<br/>(base.py:765-795)"]
        end
        
        subgraph "Full Model Sync"
            full_broadcast["Broadcast parameters<br/>(base.py:765-795)"]
        end
        
        subgraph "ZeRO-3 Handling"
            allgather["AllGather sharded params<br/>(base.py:789-795)"]
        end
        
        subgraph "Completion"
            empty_cache["torch.cuda.empty_cache()<br/>(base.py:798)"]
            lora_unmerge["Unmerge adapter<br/>(base.py:801-803)"]
            increment["pi_beta_version += 1<br/>(base.py:699)"]
        end
    end
    
    sync --> broadcast
    broadcast --> barrier
    barrier --> wait_generation
    wait_generation --> reset_cache
    reset_cache --> check_lora
    check_lora -->|LoRA| lora_merge
    check_lora -->|Full| full_broadcast
    lora_merge --> lora_disk
    lora_merge --> lora_broadcast
    lora_broadcast --> allgather
    full_broadcast --> allgather
    allgather --> empty_cache
    empty_cache --> lora_unmerge
    lora_unmerge --> increment
```

**Sources:** [oat/learners/base.py:696-806]()

### Synchronization Strategies

#### Full Model Synchronization

For non-LoRA training ([base.py:759-795]()):

1. Iterate through all model parameters
2. For ZeRO-3: AllGather sharded parameters to rank 0
3. Rank 0 broadcasts each parameter to all actors via `_model_update_group`
4. Actors update their vLLM engines with new weights

#### LoRA Synchronization

Two modes for LoRA training:

**Disk-based (`args.lora_sync_only=True`)** ([base.py:747-758]()):
- Save LoRA weights to shared disk location
- Update actor LoRA paths via `update_lora_path()`
- Efficient for large models, avoids network transfer

**Broadcast-based (`args.lora_sync_only=False`)** ([base.py:721-745]()):
- Merge LoRA adapter into base model
- Broadcast full merged weights
- Unmerge adapter after broadcast
- Higher bandwidth but simpler coordination

**Sources:** [oat/learners/base.py:696-806]()

### Process Groups

Two specialized process groups manage coordination:

**`_model_update_group`** ([base.py:261-269]()): 
- Includes rank 0 learner and all actor ranks
- Used for weight broadcasting from learner to actors
- Created with "oat" group name

**`_same_actor_group`** ([base.py:271-301]()): 
- Groups learner ranks that share the same actor
- Used for data coordination and CPU barriers
- One group per `num_gpus_per_actor` learner ranks

**Sources:** [oat/learners/base.py:234-304]()

---

## Data Processing and Buffers

Learners maintain two buffer structures for managing training data.

### Buffer Architecture

```mermaid
graph LR
    subgraph "Data Flow Through Buffers"
        feedback["Feedback from Actors<br/>PreferenceData/TransitionData"]
        process["process_feedback_data()<br/>(abstract method)"]
        
        subgraph "pi_buffer"
            pi["deque(maxlen)<br/>Recent data<br/>(base.py:130)"]
        end
        
        subgraph "all_buffer"
            all["deque(1e9)<br/>Full history<br/>(base.py:131)"]
        end
        
        dataset["Dataset Builder<br/>PreferenceDataset/TransitionDataset"]
        dataloader["DataLoader<br/>Batching & collation"]
        learn["learn() method"]
    end
    
    feedback --> process
    process --> pi
    process --> all
    pi --> dataset
    dataset --> dataloader
    dataloader --> learn
```

**Sources:** [oat/learners/base.py:128-133](), [oat/learners/base.py:429-434]()

### Buffer Characteristics

**`pi_buffer`** ([base.py:130]()):
- Type: `deque(maxlen=args.pi_buffer_maxlen_per_device)`
- Purpose: Stores recent feedback for training
- Behavior: Automatically evicts oldest data when full
- Cleared periodically based on `args.buffer_clear_every`

**`all_buffer`** ([base.py:131]()):
- Type: `deque(maxlen=int(1e9))`
- Purpose: Stores complete training history for analysis
- Only populated when `args.dump_all_buffer=True`
- Saved to disk at end of training for debugging

**Sources:** [oat/learners/base.py:128-133](), [oat/learners/base.py:415-423]()

### process_feedback_data Implementation Examples

**DAPLearner** ([dap.py:94-109]()):
```python
def process_feedback_data(self, data_list: List[PreferenceData]):
    self.query_step += np.sum([not p.is_model_data for p in data_list])
    for pref in data_list:
        self.pi_buffer.append(pref)
        if self.args.dump_all_buffer:
            self.all_buffer.append(PreferenceData(...))
```

**RLLearner** ([rl.py:124-136]()):
```python
def process_feedback_data(self, data_list: List[TransitionData]):
    self.query_step += len(data_list)
    for trajectory in data_list:
        self.pi_buffer.append(trajectory)
        if self.args.dump_all_buffer:
            self.all_buffer.append(TransitionData(...))
```

**Sources:** [oat/learners/dap.py:94-109](), [oat/learners/rl.py:124-136]()

---

## Evaluation

The evaluation system ([oat/learners/base.py:607-694]()) generates responses with the latest policy and measures performance.

```mermaid
sequenceDiagram
    participant Loop as "Training Loop"
    participant Pre as "_pre_evaluate()<br/>(base.py:583)"
    participant Eval as "evaluate()<br/>(base.py:607)"
    participant Actor as "Actors"
    participant Post as "_post_evaluate()<br/>(base.py:597)"
    participant Log as "eval_and_log()<br/>(base.py:523)"
    
    Loop->>Log: Check eval interval
    Log->>Pre: _pre_evaluate()
    Pre->>Actor: notify_eval_start()
    Pre->>Pre: Cache behavior policy
    Pre->>Pre: Sync latest policy if lagging
    Pre-->>Log: Ready
    
    Log->>Eval: evaluate(dataloader, steps)
    
    loop For each eval batch
        Eval->>Actor: generate_and_maybe_eval()
        Actor-->>Eval: responses, scores
    end
    
    Eval->>Eval: Calculate win_rate, accuracy
    Eval->>Eval: Save results to JSON
    Eval-->>Log: eval_info dict
    
    Log->>Post: _post_evaluate()
    Post->>Actor: notify_eval_done()
    Post->>Post: Restore behavior policy
    Post-->>Log: Complete
    
    Log->>Log: Log to WandB
```

**Sources:** [oat/learners/base.py:583-694]()

### Evaluation Metrics

Evaluation returns a dictionary with the following metrics ([base.py:687-694]()):

| Metric | Key | Description |
|--------|-----|-------------|
| Win Rate | `eval/rm_win_rate` | Fraction where score > 0.5 (preference learning) |
| Average Score | `eval/score` | Mean reward/preference score |
| Accuracy | `eval/accuracy` | Fraction where score == 1 (verifiable rewards) |
| Count | `eval/eval_count` | Number of evaluation examples |
| Response Length | `eval/response_tok_len` | Average token length of responses |
| Time | `eval/elapse` | Evaluation time in seconds |

**Sources:** [oat/learners/base.py:687-694]()

### Evaluation Workflow

1. **Policy Caching** ([base.py:583-596]()): Actors cache current behavior policy before evaluation
2. **Weight Sync** ([base.py:594-595]()): If `pi_beta_lags_behind`, sync latest weights to actors
3. **Generation** ([base.py:630-651]()): Distribute evaluation prompts across actors for parallel generation
4. **Scoring** ([base.py:640-650]()): Actors query oracles and return scores
5. **Results** ([base.py:653-674]()): Save responses and metrics to JSON file
6. **Policy Restoration** ([base.py:597-605]()): Restore original behavior policy

**Sources:** [oat/learners/base.py:583-694]()

### Conditional Evaluation

The `_should_do()` method ([base.py:502-521]()) implements smart evaluation scheduling:

- Checks if current step matches `eval_steps` interval
- Ensures minimum `eval_query_interval` queries between evaluations
- Uses `_pending_eval` flag to defer evaluation if too few queries
- Prevents excessive evaluation during slow data collection

**Sources:** [oat/learners/base.py:502-521]()

---

## Monitoring and Logging

### Metrics Tracking

The `eval_and_log()` method ([base.py:523-582]()) consolidates metrics from multiple sources:

```mermaid
graph TB
    subgraph "Metrics Collection"
        train_info["train_info<br/>From learn()"]
        eval_info["eval_info<br/>From evaluate()"]
        actor_info["self.actor_info<br/>From collector"]
        misc_info["misc_info<br/>get_misc_info()"]
    end
    
    subgraph "Aggregation"
        all_reduce["strategy.all_reduce()<br/>Across ranks<br/>(base.py:565-574)"]
    end
    
    subgraph "Logging Destinations"
        wandb["WandB logging<br/>(base.py:580-581)"]
        console["Console output<br/>(base.py:578-579)"]
        sample["Random buffer sample<br/>(base.py:577-578)"]
    end
    
    train_info --> all_reduce
    eval_info --> all_reduce
    actor_info --> all_reduce
    misc_info --> all_reduce
    all_reduce --> wandb
    all_reduce --> console
    all_reduce --> sample
```

**Sources:** [oat/learners/base.py:523-582]()

### Miscellaneous Information

The `get_misc_info()` method ([base.py:482-497]()) provides system statistics:

```python
{
    "pi_beta_version": self.pi_beta_version,          # Weight version number
    "global_step": self.global_step,                  # Total gradient steps
    "policy_sgd_step": self.policy_sgd_step,         # Policy SGD steps
    "pi_buffer_len": len(self.pi_buffer),            # Current buffer size
    "prompt_dataset_len": len(self.prompts_dataset), # Total prompts
    "elapse": time.time() - self.start_time,         # Training time
    "update_interval": self.update_interval,          # Steps per learning round
    "prompt_epoch": self.prompt_epoch,               # Current epoch
    "gradient_update_elapse": self.gradient_update_elapse, # Last gradient update time
    "weight_sync_elapse": self.weight_sync_elapse,   # Last sync time
    "vllm_go_sleep_time": self.vllm_go_sleep_time,  # Sleep coordination time
    "vllm_wake_up_time": self.vllm_wake_up_time,    # Wake coordination time
    "vram_allocated": torch.cuda.memory_allocated() / 1024 / 1024, # GPU memory MB
}
```

**Sources:** [oat/learners/base.py:482-497]()

### Model Checkpointing

Model saving occurs in `eval_and_log()` ([base.py:530-550]()) at configurable intervals:

**Regular Saves** ([base.py:535-542]()):
- Saves merged model weights via `strategy.save_model()`
- Implements checkpoint rotation with `max_num` and `max_mem` limits
- Tag format: `step_{:05d}`

**Training State Saves** ([base.py:543-550]()):
- Saves DeepSpeed training state via `strategy.save_ckpt()`
- Enables exact training resumption
- Only when `args.save_ckpt=True`

**Sources:** [oat/learners/base.py:523-582]()

---

## Integration with Other Components

### Launchpad Program Creation

Learners are instantiated by `get_program()` ([oat/interface.py:31-137]()):

```python
# Learner creation (interface.py:117-136)
for i in range(0, len(learner_gpus)):
    rank = args.group_rank * len(learner_gpus) + i
    label = f"learner_{args.group_rank}_{i}"
    worker_learner = lp.PyClassNode(
        learner_cls,           # DAPLearner, RLLearner, etc.
        learner_world_size,
        rank,
        i,
        master_addr,
        master_port,
        rank == 0,
        args,
        actors,
        ipc_server,
    )
    program.add_node(worker_learner, label=label)
```

**Sources:** [oat/interface.py:31-137]()

### Feedback Collector Coordination

The learner coordinates with actors through `FeedbackCollector` ([base.py:172-180]()):

```python
if actors:
    if self.args.asynchronous:
        self.collector = AsyncFeedbackCollector(args, actors, PlasmaShmClient(self.ipc_server))
    else:
        self.collector = FeedbackCollector(args, actors, PlasmaShmClient(self.ipc_server))
```

For details on feedback collection, see [Feedback Collection and IPC](#4.3).

**Sources:** [oat/learners/base.py:172-182]()

### Dataset Pipeline

Learners use algorithm-specific dataset builders ([base.py:305-322]()):

- `PreferenceDataset`: For DAPLearner (DPO, SimPO, etc.)
- `TransitionDataset`: For RLLearner (GRPO, PPO)
- `TrajectoryDataset`: For SFTLearner (multi-turn)

For dataset implementation details, see [Data Pipeline and Datasets](#4.2).

**Sources:** [oat/learners/base.py:305-322](), [oat/learners/dap.py:91](), [oat/learners/rl.py:121]()

---

# Page: Oracles

# Oracles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [oat/actors/base.py](oat/actors/base.py)
- [oat/collectors/asynchronous.py](oat/collectors/asynchronous.py)
- [oat/collectors/base.py](oat/collectors/base.py)
- [oat/oracles/countdown.py](oat/oracles/countdown.py)
- [oat/oracles/gpt.py](oat/oracles/gpt.py)
- [oat/utils/distributed.py](oat/utils/distributed.py)
- [oat/utils/ipc.py](oat/utils/ipc.py)
- [pyproject.toml](pyproject.toml)

</details>



This document describes the Oracle component of the OAT framework, which provides feedback signals (rewards, preferences, and verifications) for generated responses. Oracles are the third pillar of the Actor-Learner-Oracle architecture and enable online evaluation and feedback collection during training.

For information about how Actors use oracles during generation, see [Actors](#2.1). For algorithm-specific oracle usage patterns, see [Learning Algorithms](#3).

---

## Overview

Oracles in OAT serve as automated evaluators that assess the quality of LLM-generated responses. They provide the feedback signals that drive learning in online alignment algorithms. The framework supports multiple oracle types ranging from lightweight rule-based verifiers to large-scale remote reward models.

**Key Responsibilities:**
- Score individual responses (reward oracle)
- Compare response pairs (preference oracle)
- Verify correctness for verifiable tasks (verification oracle)
- Enable online evaluation during training

**Sources:** [oat/actors/base.py:118-133](), [README.md:23-38]()

---

## Oracle Base Classes

The oracle system is built on two abstract base classes that define standard interfaces for different feedback types.

```mermaid
classDiagram
    class RewardOracleBase {
        <<abstract>>
        +get_reward(inputs, responses, references, batch_size) Tuple[Tensor, Metric]
    }
    
    class PreferenceOracleBase {
        <<abstract>>
        +compare(inputs, candidates_A, candidates_B, batch_size, return_probs, disable_tqdm) Tuple[List, Metric]
    }
    
    class CountdownOracle {
        +get_reward()
        +compare()
        -extract_solution()
        -validate_equation()
        -evaluate_equation()
    }
    
    class GPTJudgeOracle {
        -client: OpenAI
        -model: str
        -shuffle_order: bool
        -template: str
        +compare()
        -get_rank()
    }
    
    class RemoteRMOracle {
        -remote_rm_url: str
        -max_workers: int
        +get_reward()
    }
    
    class LocalRMOracle {
        -reward_model: Model
        -tokenizer: Tokenizer
        +get_reward()
    }
    
    RewardOracleBase <|-- CountdownOracle
    PreferenceOracleBase <|-- CountdownOracle
    PreferenceOracleBase <|-- GPTJudgeOracle
    RewardOracleBase <|-- RemoteRMOracle
    RewardOracleBase <|-- LocalRMOracle
```

### RewardOracleBase

Defines the interface for reward-based oracles that score individual responses.

**Method Signature:**
```python
get_reward(
    inputs: List[str],
    responses: List[str], 
    references: List[str],
    batch_size: int
) -> Tuple[torch.Tensor, Metric]
```

**Returns:**
- `torch.Tensor`: Reward scores for each response
- `Metric`: Dictionary of additional metrics/info

**Sources:** [oat/oracles/countdown.py:137-151]()

### PreferenceOracleBase

Defines the interface for preference-based oracles that compare response pairs.

**Method Signature:**
```python
compare(
    inputs: List[str],
    candidates_A: List[str],
    candidates_B: List[str],
    batch_size: int,
    return_probs: bool,
    disable_tqdm: bool
) -> Tuple[List[Any], Metric]
```

**Returns:**
- `List[Any]`: Boolean preferences (A wins) or probabilities if `return_probs=True`
- `Metric`: Dictionary of additional metrics/info

**Sources:** [oat/oracles/gpt.py:82-156](), [oat/oracles/countdown.py:153-165]()

---

## Oracle Types

The OAT framework provides four categories of oracles, each suited for different use cases and computational budgets.

```mermaid
graph TB
    subgraph "Oracle Types"
        Verifiable["Verifiable Oracles<br/>(Rule-Based)"]
        Local["Local RM Oracles<br/>(In-Process)"]
        Remote["Remote RM Oracles<br/>(HTTP Service)"]
        LLMJudge["LLM-as-Judge<br/>(API-Based)"]
    end
    
    subgraph "Example Implementations"
        CountdownOracle["CountdownOracle<br/>oat/oracles/countdown.py"]
        MATHOracle["MATHOracle<br/>math verification"]
        
        PairRM["PairRM<br/>lightweight pairwise RM"]
        
        RemoteRM["RemoteRM<br/>Mosec service"]
        
        GPTJudge["GPTJudgeOracle<br/>oat/oracles/gpt.py"]
    end
    
    subgraph "Characteristics"
        Fast["Fast<br/>No model loading"]
        Accurate["Deterministic<br/>Ground truth available"]
        
        MemEfficient["Memory constrained<br/>Shares actor GPU"]
        
        Scalable["Scalable<br/>Dedicated compute"]
        Powerful["High capacity<br/>Complex reasoning"]
        
        Flexible["Flexible<br/>Any comparison task"]
        Expensive["API costs<br/>Higher latency"]
    end
    
    Verifiable --> CountdownOracle
    Verifiable --> MATHOracle
    Local --> PairRM
    Remote --> RemoteRM
    LLMJudge --> GPTJudge
    
    Verifiable -.-> Fast
    Verifiable -.-> Accurate
    Local -.-> MemEfficient
    Remote -.-> Scalable
    Remote -.-> Powerful
    LLMJudge -.-> Flexible
    LLMJudge -.-> Expensive
```

### Verifiable Oracles (Rule-Based)

Verifiable oracles use deterministic rule-based evaluation for tasks with ground truth answers. They are the fastest and most accurate oracle type when applicable.

**Use Cases:**
- Math reasoning (MATH, GSM8K)
- Code execution (pass@k testing)
- Countdown number game
- Any task with programmatic verification

**Example: CountdownOracle**

The `CountdownOracle` verifies arithmetic equation solutions for the Countdown number game.

| Method | Purpose |
|--------|---------|
| `extract_solution()` | Parses equation from `<answer>` tags |
| `validate_equation()` | Ensures only available numbers are used once |
| `evaluate_equation()` | Safely evaluates arithmetic expression |
| `compute_score()` | Assigns scores: 0 (invalid), 0.1 (format), 1.0 (correct) |

**Sources:** [oat/oracles/countdown.py:27-129](), [README.md:30-31]()

### Local Reward Model Oracles

Local RMs run within the actor process, sharing GPU memory. These are suitable for lightweight models (e.g., 7B parameter reward models) when GPU memory permits.

**Advantages:**
- No network overhead
- Fast inference
- Simple deployment

**Limitations:**
- Competes for GPU memory with policy model
- Limited to smaller RM capacity

**Configuration:**
```python
args.oracle = "path/to/reward/model"  # Local path triggers local RM
```

**Sources:** [oat/actors/base.py:121-133](), [README.md:31-32]()

### Remote Reward Model Oracles

Remote RMs are served as HTTP services using Mosec, enabling large-scale reward models with dedicated compute resources.

**Architecture:**
- RM served via Mosec with dynamic batching
- Supports data parallelism and pipeline parallelism
- HTTP client in actor process with connection pooling

**Configuration:**
```python
args.remote_rm_url = "http://reward-model-service:8000"
args.remote_rm_client_workers = 4  # Client-side thread pool
```

**Advantages:**
- Scales independently of actor/learner resources
- Supports larger, more capable reward models
- Enables serving multiple experiments from one RM instance

**Sources:** [oat/actors/base.py:127-128](), [README.md:32-33]()

### LLM-as-Judge Oracles

LLM-as-judge oracles use large language models (e.g., GPT-4) as evaluators for open-ended tasks without ground truth.

**GPTJudgeOracle Implementation:**

The `GPTJudgeOracle` queries OpenAI's API to perform pairwise comparisons.

| Feature | Implementation |
|---------|----------------|
| API Client | `openai.OpenAI` with custom base URL |
| Template | `DEFAULT_PAIRWISE_SYSTEM_PROMPT` |
| Shuffling | Randomizes pair order to mitigate positional bias |
| Concurrency | `ThreadPoolExecutor` with configurable workers |
| Probability Parsing | Extracts logprobs from "0"/"1" tokens |

**Configuration:**
```bash
export OAI_KEY="your-api-key"
export OAI_URL="https://api.openai.com/v1"
```

```python
args.oracle = "gpt-4"
```

**Retry Logic:**
The oracle implements exponential backoff for API failures [oat/oracles/gpt.py:111-127]():
- Initial wait: 1 second
- Backoff multiplier: 1.3x
- Max retries: 10 (configurable)

**Sources:** [oat/oracles/gpt.py:60-181](), [README.md:33]()

---

## Oracle Integration with Actors

Oracles are instantiated and used by actors during the response generation and feedback collection process.

```mermaid
sequenceDiagram
    participant Actor as "ActorBase"
    participant OracleRegistry as "oracles.get_cls()"
    participant Oracle as "Oracle Instance"
    participant vLLM as "vLLM Engine"
    
    Note over Actor: Initialization Phase
    Actor->>OracleRegistry: get_cls(args.oracle)
    OracleRegistry-->>Actor: oracle_cls
    Actor->>Oracle: __init__(reward_model_path, remote_rm_url, ...)
    
    Note over Actor: Generation & Feedback Phase
    Actor->>vLLM: generate(prompts)
    vLLM-->>Actor: responses
    
    alt Reward Oracle (RL algorithms)
        Actor->>Oracle: get_reward(inputs, responses, references)
        Oracle-->>Actor: rewards, metrics
        Actor->>Actor: construct TransitionData
    else Preference Oracle (DAP algorithms)
        Actor->>Oracle: compare(inputs, chosen, rejected)
        Oracle-->>Actor: preferences, metrics
        Actor->>Actor: construct PreferenceData
    end
    
    Actor->>Actor: serialize via IPC
```

### Oracle Instantiation

Oracles are created during `ActorBase.init()` using a factory pattern:

```python
oracle_cls = oracles.get_cls(args.oracle)
self.oracle = oracle_cls(
    reward_model_path=args.oracle,
    tokenizer_path=args.pretrain,
    remote_rm_url=args.remote_rm_url,  # Only for remote RM
    max_workers=args.remote_rm_client_workers,  # Only for remote RM
) if oracle_cls is not None else None
```

**Oracle Selection Logic:**
The `oracles.get_cls()` function maps oracle identifiers to implementation classes:
- Verifiable task names → Verification oracle class
- Model paths/names → Local/remote RM oracle class
- "gpt-*" patterns → `GPTJudgeOracle`

**Sources:** [oat/actors/base.py:121-133]()

### Oracle Usage in Actor Step

Actors query oracles during the `step()` method to obtain feedback for generated responses. The specific usage pattern depends on the algorithm type.

**For Reward-Based Algorithms (PPO, GRPO):**
```python
rewards, info = self.oracle.get_reward(
    inputs=prompts,
    responses=generated_responses,
    references=references,
    batch_size=self.oracle_batch_size
)
```

**For Preference-Based Algorithms (DPO, SimPO):**
```python
preferences, info = self.oracle.compare(
    inputs=prompts,
    candidates_A=chosen_responses,
    candidates_B=rejected_responses,
    batch_size=self.oracle_batch_size
)
```

**Batching:**
The `oracle_batch_size` parameter controls how many samples are processed together by the oracle, enabling efficient evaluation for large RMs.

**Sources:** [oat/actors/base.py:133](), [oat/collectors/base.py:102-148]()

---

## Configuration

Oracle behavior is controlled through several `OATArgs` parameters.

| Parameter | Type | Purpose | Example |
|-----------|------|---------|---------|
| `oracle` | `str` | Oracle identifier (model path/name) | `"gpt-4"`, `"math"`, `"/path/to/rm"` |
| `oracle_batch_size` | `int` | Batch size for oracle inference | `4` |
| `remote_rm_url` | `str` | URL for remote reward model service | `"http://localhost:8000"` |
| `remote_rm_client_workers` | `int` | Client-side thread pool size | `4` |
| `online_evaluation` | `bool` | Enable online win rate evaluation | `True` |

**Example Configuration:**

For verifiable tasks:
```bash
python train.py \
    --oracle math \
    --oracle_batch_size 8
```

For remote reward model:
```bash
python train.py \
    --oracle remote \
    --remote_rm_url http://reward-service:8000 \
    --remote_rm_client_workers 8
```

For LLM-as-judge:
```bash
export OAI_KEY="sk-..."
python train.py \
    --oracle gpt-4 \
    --oracle_batch_size 4
```

**Sources:** [oat/actors/base.py:39-51](), [oat/actors/base.py:121-133]()

---

## Data Flow

The following diagram illustrates how feedback from oracles flows through the system to create training data.

```mermaid
graph LR
    subgraph "Actor Process"
        Generate["vLLM.generate()<br/>Sample responses"]
        Oracle["oracle.get_reward()<br/>or oracle.compare()"]
        Construct["Construct feedback<br/>PreferenceData or<br/>TransitionData"]
        Serialize["IPC serialize"]
    end
    
    subgraph "IPC Layer"
        PlasmaShm["PlasmaShmServer<br/>Shared memory"]
    end
    
    subgraph "Learner Process"
        Deserialize["IPC deserialize"]
        Buffer["Add to pi_buffer<br/>and all_buffer"]
        Dataset["Create dataset<br/>PreferenceDataset or<br/>TransitionDataset"]
        Train["Training loop<br/>Compute loss"]
    end
    
    Prompts["Prompts from<br/>prompt dataset"] --> Generate
    Generate --> Responses["Generated<br/>responses"]
    Responses --> Oracle
    References["Reference<br/>answers"] --> Oracle
    Oracle --> Feedback["Rewards or<br/>preferences"]
    Feedback --> Construct
    
    Construct --> Serialize
    Serialize --> PlasmaShm
    PlasmaShm --> Deserialize
    
    Deserialize --> Buffer
    Buffer --> Dataset
    Dataset --> Train
```

**Feedback Data Types:**

| Algorithm Family | Oracle Type | Feedback Data | Fields |
|-----------------|-------------|---------------|--------|
| PPO, GRPO | Reward | `TransitionData` | `prompt`, `response`, `rewards`, `logprobs` |
| DPO, SimPO, IPO | Preference | `PreferenceData` | `prompt`, `chosen_response`, `rejected_response` |

**Sources:** [oat/collectors/base.py:95-179](), [oat/types.py]()

---

## Online Evaluation

Oracles enable online evaluation during training by comparing current policy outputs against reference responses.

**Evaluation Flow:**

1. Actor generates responses for evaluation prompts
2. Oracle compares generated responses vs. references
3. Win rate is computed and logged to WandB
4. No training occurs on evaluation data

**Configuration:**
```python
args.online_evaluation = True
args.eval_n = 1  # Number of samples per prompt
args.eval_temperature = 0.0  # Greedy decoding
```

**Win Rate Computation:**
For reward oracles:
```python
win_rate = mean(reward(generated) > reward(reference))
```

For preference oracles:
```python
win_rate = mean(compare(prompt, generated, reference) == generated)
```

**Sources:** [oat/actors/base.py:50-71](), [oat/actors/base.py:176-186]()

---

## Implementation Details

### Verifiable Oracle Example

The `CountdownOracle` demonstrates a complete verifiable oracle implementation.

**Scoring Function:**
```python
def compute_score(solution_str, ground_truth, format_score=0.1, score=1.0):
    """
    Returns:
        0.0 - No equation found or invalid format
        0.1 - Valid format but wrong answer
        1.0 - Correct answer
    """
```

**Safety Considerations:**
- Uses regex whitelist for `eval()` to prevent code injection [oat/oracles/countdown.py:61-63]()
- Restricts to arithmetic operators and numbers only
- Validates equation uses available numbers exactly once

**Sources:** [oat/oracles/countdown.py:72-128]()

### GPT Judge Implementation Details

**Positional Bias Mitigation:**

The `GPTJudgeOracle` randomizes response order to avoid positional bias:

```python
if self.shuffle_order:
    flip_mask = np.random.choice([True, False], size=len(inputs))
    completions = [
        pair[::-1] if flip else pair
        for flip, pair in zip(flip_mask, completions)
    ]
```

After getting results, preferences are flipped back to original order [oat/oracles/gpt.py:96-101](), [oat/oracles/gpt.py:147-151]().

**Probability Extraction:**

Rather than parsing text responses, the oracle extracts probabilities from logprobs:

```python
def logprob_parser(completion, numerator_token, denominator_tokens):
    """
    Computes P(numerator_token | prompt) / P(any_token | prompt)
    """
```

This ensures robust probability estimates even when the model's response format varies [oat/oracles/gpt.py:159-181]().

**Concurrent Requests:**

A thread pool executor parallelizes API calls:

```python
with concurrent.futures.ThreadPoolExecutor(max_workers=self.max_workers) as executor:
    first_win_probs = list(executor.map(get_rank, inputs, completions))
```

This significantly reduces latency when evaluating large batches [oat/oracles/gpt.py:141-144]().

**Sources:** [oat/oracles/gpt.py:60-181]()

---

## Oracle Registry

The oracle registry pattern enables extensibility by mapping string identifiers to oracle classes.

**Expected Structure:**
```python
# oat/oracles/__init__.py (inferred structure)
def get_cls(oracle_identifier: str):
    """Maps oracle identifier to oracle class."""
    if oracle_identifier == "math":
        return MATHOracle
    elif oracle_identifier == "countdown":
        return CountdownOracle
    elif oracle_identifier.startswith("gpt"):
        return GPTJudgeOracle
    # ... more mappings
```

**Adding Custom Oracles:**

1. Implement `RewardOracleBase` or `PreferenceOracleBase`
2. Register in `oracles/__init__.py`
3. Use via `--oracle your_oracle_name`

**Sources:** [oat/actors/base.py:26](), [oat/actors/base.py:121]()

---

# Page: Models (LLM and Critic)

# Models (LLM and Critic)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oat/learners/sft.py](oat/learners/sft.py)
- [oat/model.py](oat/model.py)

</details>



This document describes the `LLM` and `Critic` model classes that serve as the core neural network components in the OAT framework. The `LLM` class wraps language models for policy learning, while the `Critic` class provides value estimation for reinforcement learning algorithms like PPO.

For information about how these models are used within learners, see [Learners](#2.2). For model training configuration, see [OATArgs Reference](#5.1). For LoRA-specific training details, see [LoRA Training](#7.1).

---

## LLM Class

The `LLM` class provides a unified interface for loading, configuring, and using causal language models as policy networks. It supports various optimization techniques including LoRA, quantization, and flash attention.

### Class Initialization

The `LLM` class is defined in [oat/model.py:37-183]() and wraps a `transformers.AutoModelForCausalLM` with additional functionality.

**Key Initialization Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `pretrain_or_model` | `str` or `nn.Module` | Model checkpoint path or pre-loaded model |
| `use_flash_attention_2` | `bool` | Enable Flash Attention 2 for efficient attention computation |
| `bf16` | `bool` | Use bfloat16 precision (default: True) |
| `fp16` | `bool` | Use float16 precision |
| `load_in_4bit` | `bool` | Enable 4-bit quantization with BitsAndBytes |
| `lora_rank` | `int` | LoRA rank (0 disables LoRA) |
| `lora_alpha` | `int` | LoRA scaling parameter (default: 16) |
| `lora_dropout` | `float` | LoRA dropout rate |
| `target_modules` | `List[str]` | Modules to apply LoRA to |
| `device_map` | `str` | Device placement strategy |
| `ds_config` | `dict` | DeepSpeed configuration |

Sources: [oat/model.py:37-128]()

### Model Loading and Initialization Flow

```mermaid
graph TB
    Init["LLM.__init__()"]
    CheckInput{"pretrain_or_model<br/>is string?"}
    
    subgraph "Model Loading Path"
        SetAttn["Set attn_implementation<br/>(flash_attention_2 or eager)"]
        ConfigQuant["Configure BitsAndBytesConfig<br/>if load_in_4bit=True"]
        CheckZeRO{"DeepSpeed ZeRO-3<br/>enabled?"}
        ZeROInit["deepspeed.zero.Init()<br/>context manager"]
        NoZeRO["nullcontext()"]
        LoadModel["AutoModelForCausalLM.from_pretrained()"]
        EnableGrad["model.enable_input_require_grads()"]
        CheckLoRA{"lora_rank > 0?"}
        CreateLoRA["LoraConfig creation<br/>task_type=CAUSAL_LM"]
        ApplyLoRA["get_peft_model()"]
        AdjustDtype["Adjust dtypes for 4-bit LoRA<br/>LoraLayer → bf16<br/>norm → fp32"]
    end
    
    subgraph "MoE Configuration"
        CheckMoE{"Model has<br/>output_router_logits?"}
        EnableMoE["config.output_router_logits = True"]
    end
    
    DirectAssign["self.model = pretrain_or_model"]
    DisableCache["config.use_cache = False"]
    
    Init --> CheckInput
    CheckInput -->|Yes| SetAttn
    CheckInput -->|No| DirectAssign
    
    SetAttn --> ConfigQuant
    ConfigQuant --> CheckZeRO
    CheckZeRO -->|Yes| ZeROInit
    CheckZeRO -->|No| NoZeRO
    ZeROInit --> LoadModel
    NoZeRO --> LoadModel
    
    LoadModel --> CheckLoRA
    CheckLoRA -->|Yes| EnableGrad
    CheckLoRA -->|No| CheckMoE
    EnableGrad --> CreateLoRA
    CreateLoRA --> ApplyLoRA
    ApplyLoRA --> AdjustDtype
    AdjustDtype --> CheckMoE
    
    CheckMoE -->|Yes| EnableMoE
    CheckMoE -->|No| DisableCache
    EnableMoE --> DisableCache
    DirectAssign --> DisableCache
```

**Diagram: LLM Model Initialization Flow**

Sources: [oat/model.py:56-128]()

### Key Methods

#### `forward()`

The forward pass method supports flexible output control for memory efficiency:

```python
def forward(
    self,
    input_ids: torch.LongTensor,
    attention_mask: Optional[torch.Tensor] = None,
    logits_to_keep: Union[int, torch.Tensor] = 0,
    without_logits: bool = False,
) -> torch.Tensor
```

| Parameter | Description |
|-----------|-------------|
| `input_ids` | Input token IDs of shape `(batch_size, seq_len)` |
| `attention_mask` | Attention mask indicating valid tokens |
| `logits_to_keep` | Indices of logits to compute (memory optimization) |
| `without_logits` | If True, returns hidden states without computing logits |

The method automatically constructs `position_ids` based on the attention mask [oat/model.py:149-150]().

When `without_logits=True`, the method bypasses the language model head and returns raw hidden states, which is useful for fused LM head operations [oat/model.py:152-162]().

Sources: [oat/model.py:141-169]()

#### `generate()`

Wrapper around HuggingFace's `model.generate()` for inference:

```python
@torch.no_grad()
def generate(
    self, input_ids: torch.Tensor, attention_mask: torch.Tensor, **kwargs
) -> torch.LongTensor
```

This method is used by actors during response generation but not during training.

Sources: [oat/model.py:129-139]()

#### Gradient Checkpointing

```python
def gradient_checkpointing_enable(
    self, gradient_checkpointing_kwargs={"use_reentrant": False}
)
def gradient_checkpointing_disable(self)
```

These methods control activation checkpointing for memory-efficient training. See [Memory Optimization](#7.2) for details.

Sources: [oat/model.py:171-179]()

---

## Critic Class

The `Critic` class implements a value function estimator for reinforcement learning algorithms, particularly PPO. It extends a base language model with a linear value head that predicts scalar state values.

### Architecture Overview

```mermaid
graph TB
    Input["Input:<br/>input_ids, attention_mask"]
    
    subgraph "Critic Model Architecture"
        BaseModel["Base Model<br/>(e.g., LlamaModel)"]
        HiddenStates["Last Hidden States<br/>shape: (batch, seq_len, hidden_size)"]
        ValueHead["Value Head<br/>nn.Linear(hidden_size, 1, bias=False)"]
        Values["Output Values<br/>shape: (batch, seq_len)"]
    end
    
    Input --> BaseModel
    BaseModel --> HiddenStates
    HiddenStates --> ValueHead
    ValueHead --> Values
```

**Diagram: Critic Model Architecture**

Sources: [oat/model.py:185-220](), [oat/model.py:223-347]()

### Dynamic Class Construction

The Critic uses a factory pattern to dynamically create model classes with value heads:

```mermaid
graph LR
    Config["AutoConfig.from_pretrained()"]
    GetBase["AutoModel._model_mapping<br/>Get base model class"]
    Factory["build_critic_cls()<br/>Factory function"]
    CriticCls["CriticModel class<br/>with value head"]
    Load["CriticModel.from_pretrained()"]
    
    Config --> GetBase
    GetBase --> Factory
    Factory --> CriticCls
    CriticCls --> Load
```

**Diagram: Critic Class Construction Process**

The `build_critic_cls()` factory function [oat/model.py:185-220]() creates a new class that:
1. Inherits from the base model's pretrained class (e.g., `LlamaForCausalLM.__base__`)
2. Instantiates the base model (e.g., `LlamaModel`) without the LM head
3. Adds a value head: `nn.Linear(hidden_size, 1, bias=False)`

Sources: [oat/model.py:185-220](), [oat/model.py:244-277]()

### Value Head Initialization

The value head is initialized with small random weights to stabilize early training:

```python
value_head.weight.data.normal_(mean=0.0, std=1 / (config.hidden_size + 1))
```

For ZeRO-3, initialization is wrapped in `deepspeed.zero.GatheredParameters()` to ensure proper distributed initialization [oat/model.py:285-295]().

Sources: [oat/model.py:279-295]()

### Critic Forward Pass

```python
def forward(
    self,
    input_ids: torch.LongTensor = None,
    attention_mask: Optional[torch.Tensor] = None,
    return_output=False,
) -> torch.Tensor
```

The forward pass:
1. Constructs `position_ids` from the attention mask
2. Passes inputs through the base model
3. Extracts last hidden states
4. Applies the value head to produce scalar values per token
5. Optionally returns both values and base model outputs

Sources: [oat/model.py:198-218](), [oat/model.py:333-334]()

---

## Model Features and Optimizations

### LoRA (Low-Rank Adaptation)

Both `LLM` and `Critic` support LoRA for parameter-efficient fine-tuning via the PEFT library.

**LoRA Configuration:**

```python
lora_config = LoraConfig(
    task_type=TaskType.CAUSAL_LM,
    r=lora_rank,
    lora_alpha=lora_alpha,
    target_modules=target_modules,
    lora_dropout=lora_dropout,
    bias="none",
)
model = get_peft_model(model, lora_config)
```

When LoRA is enabled (`lora_rank > 0`):
- Input gradients are enabled via `model.enable_input_require_grads()` [oat/model.py:96]()
- The model is wrapped with PEFT's `get_peft_model()` [oat/model.py:105]()
- For 4-bit training, dtypes are adjusted: LoRA layers → bfloat16, norms → float32 [oat/model.py:107-115]()

Sources: [oat/model.py:93-105](), [oat/model.py:298-319]()

### 4-bit Quantization

Models can be loaded in 4-bit precision using BitsAndBytes NF4 quantization:

```python
nf4_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_use_double_quant=True,
    bnb_4bit_compute_dtype=torch.bfloat16,
)
```

This requires `bf16=True` and is only supported with bfloat16 compute dtype [oat/model.py:62]().

Sources: [oat/model.py:61-70](), [oat/model.py:245-254]()

### Flash Attention 2

Efficient attention computation is enabled via the `use_flash_attention_2` flag:

```python
attn_implementation = "flash_attention_2" if use_flash_attention_2 else "eager"
```

This sets the attention implementation in the model config and requires the `flash-attn` package.

Sources: [oat/model.py:57-59](), [oat/model.py:259-261]()

### DeepSpeed ZeRO-3 Integration

For ZeRO-3 training, models must be initialized within a special context:

```python
if ds_config is not None and ds_config["zero_optimization"]["stage"] == 3:
    self.dschf = transformers.integrations.HfDeepSpeedConfig(ds_config)
    zero_init_context = deepspeed.zero.Init(config=ds_config)
else:
    zero_init_context = contextlib.nullcontext()

with zero_init_context:
    self.model = AutoModelForCausalLM.from_pretrained(...)
```

The `HfDeepSpeedConfig` object must be kept alive throughout training [oat/model.py:74]().

Sources: [oat/model.py:71-90]()

### MoE (Mixture of Experts) Support

For MoE models, router logits are automatically enabled for auxiliary load balancing losses:

```python
model_config = self.model.config.to_dict()
if "output_router_logits" in model_config:
    self.model.config.output_router_logits = True
```

Sources: [oat/model.py:118-121](), [oat/model.py:322-325]()

### Cache Disabling

The KV cache is disabled for training to avoid incorrect gradient computation:

```python
self.model.config.use_cache = False
```

For inference/generation, users should pass `use_cache=True` explicitly to `model.generate()`.

Sources: [oat/model.py:125]()

---

## Model Integration with Training Infrastructure

### Model Preparation with DeepSpeed

Models are wrapped with DeepSpeed engines via the `DeepspeedStrategy`:

```python
(self.model, self.optimizer, self.scheduler) = self.strategy.prepare(
    (self.model, self.optimizer, self.scheduler),
)
```

This handles distributed model sharding, gradient accumulation, and mixed precision training.

Sources: [oat/learners/sft.py:47-49]()

### Forward Pass Patterns

The framework uses two forward pass patterns for memory efficiency:

#### Standard Forward Pass
```python
model_output = model(
    input_ids,
    attention_mask=attention_mask,
    logits_to_keep=logits_to_keep,
)
logits = model_output["logits"]
```

#### Fused LM Head Forward Pass
```python
model_output = model(
    input_ids,
    attention_mask=attention_mask,
    without_logits=True,  # Skip LM head
)
hidden_states = model_output.last_hidden_state

# Manually compute logits only for required positions
fused_linear = FusedLinear(compute_entropy=False)
with deepspeed.zero.GatheredParameters([vocab_weights], fwd_module=fused_linear):
    target_logps, _ = fused_linear(hidden_states, vocab_weights, labels)
```

The fused approach computes log probabilities only for target tokens, reducing memory usage significantly. This is controlled by the `use_fused_lm_head` argument.

Sources: [oat/learners/sft.py:220-258]()

### Activation Checkpointing Context

During training, activation checkpointing can be combined with CPU offloading:

```python
from torch.autograd.graph import save_on_cpu

context = save_on_cpu() if args.activation_offloading else nullcontext()
with context:
    loss = self.model_forward(model, input_ids, attention_mask, response_token_ranges)
```

Sources: [oat/learners/sft.py:184-188]()

### Model Usage Flow in Learners

```mermaid
graph TB
    subgraph "Initialization Phase"
        CreateModel["Create LLM/Critic instance"]
        EnableGradCkpt["Enable gradient checkpointing<br/>if args.gradient_checkpointing"]
        Prepare["strategy.prepare()<br/>Wrap with DeepSpeed"]
    end
    
    subgraph "Training Loop"
        LoadBatch["Load data batch"]
        CheckFused{"use_fused_lm_head?"}
        StdForward["model(input_ids, attention_mask,<br/>logits_to_keep=indices)"]
        FusedForward["model(input_ids, attention_mask,<br/>without_logits=True)"]
        ComputeLoss["Compute loss from logits/logps"]
        Backward["strategy.backward(loss, model, optimizer)"]
        OptimizerStep["strategy.optimizer_step()"]
    end
    
    subgraph "Synchronization"
        SyncWeights["sync_params_to_actors()<br/>Broadcast updated weights"]
    end
    
    CreateModel --> EnableGradCkpt
    EnableGradCkpt --> Prepare
    Prepare --> LoadBatch
    
    LoadBatch --> CheckFused
    CheckFused -->|No| StdForward
    CheckFused -->|Yes| FusedForward
    StdForward --> ComputeLoss
    FusedForward --> ComputeLoss
    ComputeLoss --> Backward
    Backward --> OptimizerStep
    OptimizerStep --> SyncWeights
    SyncWeights --> LoadBatch
```

**Diagram: Model Usage in Training Loop**

Sources: [oat/learners/sft.py:45-194]()

---

## Utility Functions

### `log_probs_from_logits()`

Helper function to extract log probabilities for specific tokens:

```python
def log_probs_from_logits(logits: torch.Tensor, labels: torch.Tensor) -> torch.Tensor:
    log_probs = F.log_softmax(logits, dim=-1)
    log_probs_labels = log_probs.gather(dim=-1, index=labels.unsqueeze(-1))
    return log_probs_labels.squeeze(-1)
```

This is used throughout the codebase for computing action log probabilities in RL algorithms.

Sources: [oat/model.py:31-34]()

---

## Model Configuration Summary

| Feature | LLM | Critic | Notes |
|---------|-----|--------|-------|
| Base Class | `AutoModelForCausalLM` | Dynamic (via `build_critic_cls`) | Critic uses base model without LM head |
| Value Head | ❌ | ✅ | Linear layer for value estimation |
| LoRA Support | ✅ | ✅ | Via PEFT library |
| 4-bit Quantization | ✅ | ✅ | NF4 with BitsAndBytes |
| Flash Attention 2 | ✅ | ✅ | Requires `flash-attn` package |
| Gradient Checkpointing | ✅ | ✅ | Memory-efficient training |
| ZeRO-3 Compatible | ✅ | ✅ | Special initialization required |
| MoE Support | ✅ | ✅ | Auto-enables router logits |
| Generation | ✅ | ❌ | Only LLM supports generation |
| Fused LM Head | ✅ | ❌ | Memory optimization for LLM |

Sources: [oat/model.py:37-347]()

---

# Page: Learning Algorithms

# Learning Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [oat/algorithms/ppo.py](oat/algorithms/ppo.py)
- [oat/learners/dap.py](oat/learners/dap.py)
- [oat/learners/rl.py](oat/learners/rl.py)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document provides an overview of the learning algorithms supported by the OAT framework. It covers the algorithm taxonomy, learner implementations, data types, and configuration mechanisms. For detailed documentation of specific algorithm families, see:
- [Proximal Policy Optimization (PPO)](#3.1)
- [Direct Alignment from Preferences (DAP)](#3.2)
- [Supervised Fine-Tuning (SFT)](#3.3)
- [Multi-Turn Training](#3.4)
- [Exploration Algorithms](#3.5)

For information about how learners fit into the broader system architecture, see [Core Components](#2) and [Learners](#2.2).

---

## Algorithm Taxonomy

OAT organizes learning algorithms into three primary families, each designed for different feedback types and optimization objectives:

### Algorithm Family Overview

| Algorithm Family | Purpose | Feedback Type | Key Algorithms | Learner Class |
|-----------------|---------|---------------|----------------|---------------|
| **Reinforcement Learning** | Optimize policy using scalar rewards | Rewards (TransitionData) | PPO, GRPO, Dr.GRPO | `RLLearner`, `PPOLearner` |
| **Direct Alignment from Preferences** | Learn from pairwise comparisons | Preferences (PreferenceData) | DPO, IPO, SimPO, SLiC, LR_DPO, BNF | `DAPLearner` |
| **Supervised Fine-Tuning** | Supervised learning from demonstrations | Trajectories (TrajectoryData) | SFT | `SFTLearner` |

**Sources:** [oat/algorithms/ppo.py:1-782](), [oat/learners/dap.py:1-376](), [oat/learners/rl.py:1-201]()

### Detailed Algorithm Variants

```mermaid
graph TB
    subgraph RL["Reinforcement Learning Algorithms"]
        PPO["PPO<br/>(Proximal Policy Optimization)"]
        GRPO["GRPO<br/>(Group-Relative Policy Optimization)"]
        DrGRPO["Dr. GRPO<br/>(Debiased GRPO)"]
    end
    
    subgraph DAP["Direct Alignment from Preferences"]
        DPO["DPO<br/>(Direct Preference Optimization)"]
        IPO["IPO<br/>(Identity Preference Optimization)"]
        SimPO["SimPO<br/>(Reference-Free SimPO)"]
        SLiC["SLiC"]
        LRDPO["LR_DPO<br/>(Length-Regularized DPO)"]
        BNF["BNF<br/>(Binary Noise Function)"]
    end
    
    subgraph SFT_["Supervised Fine-Tuning"]
        SFT["SFT<br/>(Supervised Fine-Tuning)"]
    end
    
    PPO -->|"critic_type='ppo'"| PPOLearner["PPOLearner"]
    GRPO -->|"critic_type='grpo'"| PPOLearner
    DrGRPO -->|"critic_type='drgrpo'"| PPOLearner
    
    DPO -->|"DAPAlgo.DPO"| DAPLearner["DAPLearner"]
    IPO -->|"DAPAlgo.IPO"| DAPLearner
    SimPO -->|"DAPAlgo.SimPO"| DAPLearner
    SLiC -->|"DAPAlgo.SLiC"| DAPLearner
    LRDPO -->|"DAPAlgo.LR_DPO"| DAPLearner
    BNF -->|"DAPAlgo.BNF"| DAPLearner
    
    SFT -->|"SFTAlgo.SFT"| SFTLearner["SFTLearner"]
```

**Algorithm Taxonomy and Learner Mapping**

**Sources:** [oat/algorithms/ppo.py:51-115](), [oat/learners/dap.py:37-92]()

---

## Learner Implementation Architecture

### Class Hierarchy

All learner implementations inherit from `LearnerBase` and implement algorithm-specific logic. The hierarchy enables code reuse while allowing algorithm-specific customizations.

```mermaid
graph TB
    LearnerBase["LearnerBase<br/>(oat/learners/base.py)"]
    
    RLLearner["RLLearner<br/>(oat/learners/rl.py)<br/>Handles TransitionData"]
    DAPLearner["DAPLearner<br/>(oat/learners/dap.py)<br/>Handles PreferenceData"]
    SFTLearner["SFTLearner<br/>(oat/learners/sft.py)<br/>Handles TrajectoryData"]
    
    PPOLearner["PPOLearner<br/>(oat/algorithms/ppo.py)<br/>PPO-specific advantage computation"]
    OfflineLearner["OfflineLearner<br/>(oat/learners/offline.py)<br/>Pre-loaded dataset mixin"]
    
    OfflinePPOLearner["OfflinePPOLearner<br/>Offline PPO variant"]
    OfflineDAPLearner["OfflineDAPLearner<br/>Offline DAP variant"]
    
    LearnerBase --> RLLearner
    LearnerBase --> DAPLearner
    LearnerBase --> SFTLearner
    
    RLLearner --> PPOLearner
    
    OfflineLearner -.mixin.-> OfflinePPOLearner
    PPOLearner -.extends.-> OfflinePPOLearner
    
    OfflineLearner -.mixin.-> OfflineDAPLearner
    DAPLearner -.extends.-> OfflineDAPLearner
```

**Learner Class Hierarchy**

**Sources:** [oat/learners/rl.py:38-122](), [oat/learners/dap.py:37-92](), [oat/algorithms/ppo.py:215-225](), [oat/algorithms/ppo.py:743-782]()

### Key Learner Responsibilities

| Learner Class | Primary Responsibilities | Key Methods |
|--------------|-------------------------|-------------|
| `LearnerBase` | Model initialization, training loop orchestration, parameter synchronization | `learn()`, `sync_params_to_actors()`, `process_feedback_data()` |
| `RLLearner` | Reference model setup, critic initialization for PPO | `_init()`, `process_feedback_data()` |
| `DAPLearner` | Preference-based loss computation, concatenated forward pass | `learning_step()`, `concatenated_forward()`, `get_batch_logps()` |
| `PPOLearner` | Advantage computation (GAE/GRPO), PPO clipping, critic training | `compute_ppo_advantages()`, `compute_monte_carlo_advantages()`, `learning_step()` |

**Sources:** [oat/learners/base.py](), [oat/learners/rl.py:38-122](), [oat/learners/dap.py:37-92](), [oat/algorithms/ppo.py:215-305]()

---

## Data Types and Algorithm Compatibility

Different algorithms consume different data structures. Understanding these types is crucial for implementing custom algorithms or data pipelines.

### Data Type Specifications

```mermaid
graph LR
    subgraph DataTypes["Core Data Types"]
        TransitionData["TransitionData<br/>prompt, response<br/>response_ids, response_logprobs<br/>rewards (dense)<br/>loss_mask"]
        
        PreferenceData["PreferenceData<br/>prompt<br/>chosen_response, rejected_response<br/>loss_mask"]
        
        TrajectoryData["TrajectoryData<br/>multi-turn conversation<br/>turns with messages"]
    end
    
    subgraph Algorithms["Algorithms"]
        PPO["PPO / GRPO / Dr.GRPO"]
        DAP["DPO / IPO / SimPO<br/>SLiC / LR_DPO / BNF"]
        SFT_alg["SFT"]
    end
    
    subgraph Datasets["Dataset Classes"]
        TransitionDataset["TransitionDataset"]
        PreferenceDataset["PreferenceDataset"]
        TrajectoryDataset["TrajectoryDataset"]
    end
    
    TransitionData --> TransitionDataset
    PreferenceData --> PreferenceDataset
    TrajectoryData --> TrajectoryDataset
    
    TransitionDataset --> PPO
    PreferenceDataset --> DAP
    TrajectoryDataset --> SFT_alg
```

**Data Type to Algorithm Mapping**

**Sources:** [oat/types.py](), [oat/utils/data.py](), [oat/algorithms/ppo.py:119-213]()

### TransitionData Structure

Used by RL algorithms (PPO, GRPO, Dr.GRPO). Generated by `RewardActor` and `PPOActor`.

**Key Fields:**
- `prompt`: str - Input prompt
- `response`: str - Generated response text
- `prompt_ids`: List[int] - Tokenized prompt
- `response_ids`: List[int] - Tokenized response
- `response_logprobs`: List[float] - Log probabilities from actor sampling
- `rewards`: List[float] - Dense reward per token (typically sparse, with reward at final token)
- `loss_mask`: bool - Whether to include this sample in loss computation

**Sources:** [oat/types.py](), [oat/algorithms/ppo.py:188-209]()

### PreferenceData Structure

Used by DAP algorithms (DPO, IPO, SimPO, etc.). Generated by `PreferenceActor`.

**Key Fields:**
- `prompt`: str - Input prompt
- `chosen_response`: str - Preferred response
- `rejected_response`: str - Dispreferred response
- `same`: bool - Whether chosen and rejected are identical (edge case)
- `loss_mask`: bool - Whether to include this sample in loss computation

**Sources:** [oat/types.py](), [oat/learners/dap.py:94-108]()

---

## Algorithm Selection and Configuration

### Algorithm Enums

OAT uses typed enums to specify algorithms, enabling validation and type-safe configuration.

```mermaid
graph TB
    subgraph Enums["Algorithm Enums (oat/types.py)"]
        RLAlgo["RLAlgo<br/>- PPO"]
        DAPAlgo["DAPAlgo<br/>- DPO<br/>- IPO<br/>- SimPO<br/>- SLiC<br/>- LR_DPO<br/>- BNF"]
        SFTAlgo["SFTAlgo<br/>- SFT"]
    end
    
    subgraph Args["OATArgs Configuration"]
        AlgoField["args.algo: str<br/>'ppo', 'dpo', 'simpo', etc."]
    end
    
    subgraph Validation["Validation (oat/args.py)"]
        DefaultValidation["default_args_validation()<br/>Converts string to enum"]
    end
    
    subgraph Learners["Learner Initialization"]
        PPOInit["PPOLearner._init()<br/>assert algo in RLAlgo"]
        DAPInit["DAPLearner._init()<br/>check algo type"]
    end
    
    AlgoField --> DefaultValidation
    DefaultValidation --> RLAlgo
    DefaultValidation --> DAPAlgo
    DefaultValidation --> SFTAlgo
    
    RLAlgo --> PPOInit
    DAPAlgo --> DAPInit
    SFTAlgo --> SFTLearner["SFTLearner._init()"]
```

**Algorithm Selection Flow**

**Sources:** [oat/types.py](), [oat/args.py](), [oat/learners/rl.py:41-44](), [oat/learners/dap.py:40-92]()

### Configuration Parameters by Algorithm

#### PPO Configuration (`PPOArgs`)

Key parameters defined in [oat/algorithms/ppo.py:51-115]():

| Parameter | Default | Description |
|-----------|---------|-------------|
| `num_ppo_epochs` | 1 | Number of training epochs per learning round |
| `cliprange` | 0.2 | PPO clipping parameter for policy ratio |
| `vf_coef` | 1.0 | Value function loss coefficient |
| `cliprange_value` | 0.2 | Clipping range for value function |
| `gamma` | 1.0 | Discount factor for rewards |
| `lam` | 1.0 | Lambda parameter for GAE (Generalized Advantage Estimation) |
| `kl_penalty_coef` | 0 | KL divergence penalty coefficient |
| `tis_c` | 2.0 | Truncated importance sampling threshold |
| `whiten_rewards` | False | Whether to normalize rewards |
| `whiten_adv` | False | Whether to normalize advantages |
| `reinforce_update` | False | Use REINFORCE instead of PPO ratio |

**Sources:** [oat/algorithms/ppo.py:51-115]()

#### DAP Configuration

Key parameters for DAP algorithms:

| Parameter | Used By | Description |
|-----------|---------|-------------|
| `beta` | DPO, IPO, SimPO | Inverse temperature for preference optimization |
| `label_smoothing` | DPO, SimPO | Label smoothing for preference targets |
| `gamma_beta_ratio` | SimPO | Ratio for reward margin in SimPO |
| `len_reg_alpha` | LR_DPO | Length regularization coefficient |
| `sft_weight` | DPO, IPO | Supervised fine-tuning loss weight |
| `dpo_positive_lambda` | DPO | Weight for positive (chosen) response loss |

**Sources:** [oat/learners/dap.py:73-90]()

---

## Loss Functions and Optimization

### PPO Loss Computation

The PPO algorithm uses clipped policy gradient objectives with optional KL regularization.

**Key Components:**

1. **Policy Gradient Loss** ([oat/algorithms/ppo.py:526-542]()):
   ```
   ratio = exp(new_logps - old_logps)
   pg_loss = -advantage * min(ratio, clipped_ratio)
   ```

2. **Value Function Loss** ([oat/algorithms/ppo.py:614-621]()):
   ```
   vf_loss = max((value_pred - return)^2, (clipped_value_pred - return)^2)
   ```

3. **KL Regularization** ([oat/algorithms/ppo.py:571-583]()):
   ```
   kl_loss = beta * kl3(ref_logps, new_logps)
   ```

**Sources:** [oat/algorithms/ppo.py:360-674]()

### DAP Loss Functions

Implemented in separate loss classes:

```mermaid
graph TB
    subgraph Losses["Loss Classes (oat/learners/loss.py)"]
        DPOLoss["DPOLoss<br/>- DPO, IPO, SLiC, LR_DPO<br/>- Reference-based losses"]
        SimPOLoss["SimPOLoss<br/>- Reference-free<br/>- Length-normalized rewards"]
        BNFLoss["BNFLoss<br/>- Binary noise function<br/>- Entropy-based"]
    end
    
    subgraph Usage["Usage in DAPLearner"]
        Init["DAPLearner._init()<br/>Instantiate loss based on algo"]
        Step["learning_step()<br/>Call loss.forward()"]
    end
    
    DPOLoss --> Init
    SimPOLoss --> Init
    BNFLoss --> Init
    
    Init --> Step
```

**Loss Function Selection**

**Sources:** [oat/learners/dap.py:73-90](), [oat/learners/loss.py]()

---

## Advantage Computation Methods

PPO supports three methods for computing advantages, controlled by the `critic_type` parameter.

### Advantage Computation Comparison

| Method | `critic_type` | Value Function | Computation | Use Case |
|--------|--------------|----------------|-------------|----------|
| **GAE** | `"ppo"` | Learned critic network | Temporal difference bootstrapping | General RL with learned baseline |
| **GRPO** | `"grpo"` | Group mean | Monte Carlo with group normalization | Simple RL without critic training |
| **Dr. GRPO** | `"drgrpo"` | Group mean | Debiased group-relative | Fixed optimization bias in GRPO |

**Sources:** [oat/algorithms/ppo.py:306-358]()

### GAE Implementation

Generalized Advantage Estimation with learned critic ([oat/algorithms/ppo.py:306-342]()):

```mermaid
graph LR
    Critic["Critic Network"] -->|"V(s_t)"| Values["Value Estimates"]
    Rewards["Rewards r_t"] --> Delta["TD Error δ_t"]
    Values --> Delta
    Delta -->|"γλ accumulation"| GAE["GAE Advantages"]
    Values -->|"A_t + V_t"| Returns["Target Returns"]
```

**GAE Computation Flow**

**Sources:** [oat/algorithms/ppo.py:306-342]()

### Group-Relative Methods

Monte Carlo advantage estimation without learned critic ([oat/algorithms/ppo.py:344-358]()):

**GRPO:**
```
value = mean(group_rewards)
advantage = (reward - value) / (std(group_rewards) + eps)
```

**Dr. GRPO:**
```
value = mean(group_rewards)
advantage = reward - value  # No normalization, fixing bias
```

**Sources:** [oat/algorithms/ppo.py:344-358](), [README.md:17]()

---

## Offline Learning Support

All learner classes support offline variants for training on pre-collected datasets without online actor interaction.

### Offline Learner Pattern

```mermaid
graph TB
    OfflineLearner["OfflineLearner Mixin<br/>(oat/learners/offline.py)"]
    
    PPOLearner["PPOLearner"]
    DAPLearner["DAPLearner"]
    SFTLearner["SFTLearner"]
    
    OfflinePPO["OfflinePPOLearner<br/>Multiple inheritance"]
    OfflineDAP["OfflineDAPLearner<br/>Multiple inheritance"]
    OfflineSFT["OfflineSFTLearner<br/>Multiple inheritance"]
    
    OfflineLearner --> OfflinePPO
    PPOLearner --> OfflinePPO
    
    OfflineLearner --> OfflineDAP
    DAPLearner --> OfflineDAP
    
    OfflineLearner --> OfflineSFT
    SFTLearner --> OfflineSFT
    
    OfflinePPO --> PrepareData["prepare_data()<br/>Load from disk/HF"]
    PrepareData --> Dataset["Pre-populate all_buffer"]
```

**Offline Learner Pattern**

**Key Methods:**

- `prepare_data()`: Load dataset from disk or Hugging Face
- `load_data_from_disk_or_hf()`: Dataset loading utility
- `shard_buffer()`: Distribute data across ranks

**Sources:** [oat/algorithms/ppo.py:743-782](), [oat/learners/offline.py]()

### Offline PPO Example

[oat/algorithms/ppo.py:743-782]() demonstrates offline learning:

1. Load dataset from configured path
2. Convert to `TransitionData` format
3. Shard across distributed ranks
4. Populate `all_buffer` with pre-loaded data
5. Learning proceeds without actor sampling

**Sources:** [oat/algorithms/ppo.py:743-782]()

---

## Reference Model Handling

Many algorithms use a frozen reference model for KL regularization or preference computation.

### Reference Model Usage by Algorithm

| Algorithm | Reference Model | Purpose |
|-----------|----------------|---------|
| DPO, IPO, SLiC, LR_DPO | Required | Compute reference log probabilities for preference loss |
| SimPO | Not used | Reference-free algorithm |
| PPO (with `beta > 0`) | Optional | KL penalty for policy regularization |
| PPO (with `kl_penalty_coef > 0`) | Optional | KL-based reward shaping |
| GRPO, Dr. GRPO | Not used | Reference-free RL methods |

**Sources:** [oat/learners/dap.py:40-71](), [oat/learners/rl.py:45-70]()

### Reference Model Initialization

```mermaid
graph TB
    Config["args.ref_pretrain<br/>(model path)"]
    
    CheckAlgo{{"Algorithm requires<br/>reference?"}}
    
    LoadRef["Load LLM<br/>from ref_pretrain"]
    DisableDropout["disable_dropout()"]
    PrepareStrategy["strategy.prepare()<br/>Wrap for distributed"]
    
    NoRef["self.ref_model = None"]
    
    Config --> CheckAlgo
    CheckAlgo -->|"Yes (DPO, PPO+KL)"| LoadRef
    CheckAlgo -->|"No (SimPO, GRPO)"| NoRef
    
    LoadRef --> DisableDropout
    DisableDropout --> PrepareStrategy
```

**Reference Model Initialization Flow**

**Sources:** [oat/learners/dap.py:40-71](), [oat/learners/rl.py:45-70]()

---

## Dataset Construction

Each learner type uses a specialized dataset class to handle tokenization and collation.

### Dataset Class Mapping

| Dataset Class | Data Type | Learner | Key Processing |
|--------------|-----------|---------|----------------|
| `TransitionDataset` | `TransitionData` | `RLLearner`, `PPOLearner` | Concatenate prompt + response, create attention masks |
| `PreferenceDataset` | `PreferenceData` | `DAPLearner` | Process chosen/rejected pairs separately |
| `TrajectoryDataset` | `TrajectoryData` | `SFTLearner` | Handle multi-turn conversations |

**Sources:** [oat/utils/data.py](), [oat/algorithms/ppo.py:219](), [oat/learners/dap.py:91]()

### TransitionDataset Construction

Used in [oat/algorithms/ppo.py:230-234]():

```python
dataset = TransitionDataset(
    self.pi_buffer,          # List[TransitionData]
    self.tokenizer,          # AutoTokenizer
    self.strategy,           # DeepspeedStrategy
)
```

The dataset performs:
1. Tokenization of prompts and responses
2. Concatenation into single sequences
3. Creation of attention masks
4. Extraction of action log probabilities
5. Padding to batch maximum length

**Sources:** [oat/algorithms/ppo.py:230-249](), [oat/utils/data.py]()

---

## Training Loop Structure

### Common Training Loop Pattern

All learners follow a similar training loop structure:

```mermaid
sequenceDiagram
    participant Buffer as pi_buffer
    participant Dataset as Dataset Class
    participant Dataloader as DataLoader
    participant Learner as Learner.learn()
    participant Step as learning_step()
    
    Buffer->>Dataset: Create dataset
    Dataset->>Dataloader: Batch and collate
    
    loop For each epoch
        loop For each batch
            Dataloader->>Learner: Get batch
            Learner->>Step: Process batch
            Step->>Step: Forward pass
            Step->>Step: Compute loss
            Step->>Step: Backward pass
            Step->>Step: Optimizer step
            Step-->>Learner: Return metrics
        end
    end
    
    Learner-->>Learner: Aggregate metrics
```

**Training Loop Sequence**

**Sources:** [oat/algorithms/ppo.py:226-304](), [oat/learners/dap.py:110-191]()

### PPO-Specific Loop Characteristics

PPO loads the entire buffer and iterates multiple epochs ([oat/algorithms/ppo.py:239-276]()):

- `batch_size=len(dataset)`: Single mega-batch per epoch
- `shuffle=True` for PPO, `False` for GRPO/Dr.GRPO (maintains group structure)
- Inner loop over `num_ppo_epochs`
- Mini-batching within each epoch for gradient computation

**Sources:** [oat/algorithms/ppo.py:239-276]()

### DAP Training Loop

DAP uses standard batching with shuffling ([oat/learners/dap.py:122-170]()):

- `batch_size=train_batch_size_per_device`: Normal mini-batches
- `shuffle=True`: Random sampling
- Multiple epochs (`max_epochs`)
- Stops early if `max_sgd_steps` reached

**Sources:** [oat/learners/dap.py:122-170]()

---

## Integration with Actors

Learners interact with actors for online data collection and parameter synchronization.

### Actor-Learner Interaction

```mermaid
graph TB
    subgraph Learner["Learner Process"]
        CollectFeedback["collect_feedback()<br/>Request generations"]
        ProcessData["process_feedback_data()<br/>Store in pi_buffer"]
        Learn["learn()<br/>Train on buffer"]
        SyncParams["sync_params_to_actors()<br/>Broadcast weights"]
    end
    
    subgraph Actor["Actor Process"]
        ActorStep["actor.step()<br/>Generate responses"]
        Oracle["Query oracle<br/>Get rewards/preferences"]
        Serialize["IPC serialize<br/>Send to learner"]
    end
    
    CollectFeedback -->|"Send prompts"| ActorStep
    ActorStep --> Oracle
    Oracle --> Serialize
    Serialize -->|"IPC handle"| ProcessData
    ProcessData --> Learn
    Learn --> SyncParams
    SyncParams -->|"Weight broadcast"| Actor
```

**Actor-Learner Interaction Flow**

**Sources:** [oat/learners/base.py](), [oat/algorithms/ppo.py:119-213]()

### Actor Selection by Algorithm

| Algorithm | Actor Class | Generation Method | Oracle Type |
|-----------|-------------|-------------------|-------------|
| PPO, GRPO, Dr. GRPO | `PPOActor` | Sampling with log probabilities | `RewardOracle` (verifiable or learned) |
| DPO, IPO, SimPO, etc. | `PreferenceActor` | Generate chosen/rejected pairs | `PreferenceOracle` (pairwise ranking) |
| SFT | N/A (offline) | Pre-collected trajectories | N/A |

**Sources:** [oat/algorithms/ppo.py:117-213](), [oat/actors/]()

---

## Summary

The OAT framework provides a unified interface for diverse learning algorithms through:

1. **Typed Algorithm Enums**: `RLAlgo`, `DAPAlgo`, `SFTAlgo` for type-safe configuration
2. **Specialized Learner Classes**: `PPOLearner`, `DAPLearner`, `SFTLearner` with algorithm-specific logic
3. **Data Type Abstraction**: `TransitionData`, `PreferenceData`, `TrajectoryData` for different feedback types
4. **Configurable Components**: Loss functions, advantage computation, reference models
5. **Offline Support**: Mixin pattern for training on pre-collected datasets
6. **Distributed Training**: Integration with DeepSpeed and distributed parameter synchronization

For implementation details of specific algorithms, refer to the child pages linked at the beginning of this document.

**Sources:** [oat/algorithms/ppo.py:1-782](), [oat/learners/dap.py:1-376](), [oat/learners/rl.py:1-201](), [README.md:1-118]()

---

# Page: Proximal Policy Optimization (PPO)

# Proximal Policy Optimization (PPO)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [oat/algorithms/ppo.py](oat/algorithms/ppo.py)
- [pyproject.toml](pyproject.toml)

</details>



This page documents the PPO algorithm implementation in OAT, located in [oat/algorithms/ppo.py](). PPO is a policy gradient reinforcement learning algorithm that uses clipped surrogate objectives to constrain policy updates, preventing large destabilizing changes. The implementation supports both online RL (fresh generations from actors) and offline RL (pre-collected datasets).

**Related Pages:**
- Actor implementations: See page 2.1
- Learner base classes: See page 2.2
- Direct alignment algorithms: See page 3.2
- Multi-turn PPO: See page 3.4

## Algorithm Overview

PPO optimizes policies by maximizing a clipped surrogate objective:

```
L^CLIP(θ) = E_t[min(r_t(θ)A_t, clip(r_t(θ), 1-ε, 1+ε)A_t)]
```

where `r_t(θ) = π_θ(a_t|s_t) / π_θ_old(a_t|s_t)` is the probability ratio and `A_t` is the advantage estimate.

**Algorithm Variants:**

| Variant | critic_type | Description |
|---------|-------------|-------------|
| PPO | `"ppo"` | Standard PPO with learned value function (GAE advantages) |
| GRPO | `"grpo"` | Group Relative Policy Optimization (Monte Carlo advantages) |
| Dr. GRPO | `"drgrpo"` | Debiased GRPO with constant normalization |

### PPO Component Interaction Diagram

```mermaid
graph TB
    subgraph "Actor Process"
        PPOActor["PPOActor<br/>(oat/algorithms/ppo.py:117)"]
        vLLM["vLLM Engine"]
        sampling["sampling_params"]
    end
    
    subgraph "Oracle Process"
        Oracle["Reward Oracle"]
        get_reward["get_reward()"]
    end
    
    subgraph "Learner Process"
        PPOLearner["PPOLearner<br/>(oat/algorithms/ppo.py:215)"]
        TransitionDataset["TransitionDataset"]
        pi_buffer["pi_buffer"]
        
        subgraph "Models"
            model["Policy Model (LLM)"]
            critic["Critic Model"]
            ref_model["Reference Model"]
        end
        
        subgraph "Optimization"
            compute_advantages["compute_ppo_advantages()<br/>or<br/>compute_monte_carlo_advantages()"]
            learning_step["learning_step()"]
            backward["strategy.backward()"]
        end
    end
    
    subgraph "Data Transfer"
        IPC["Plasma IPC"]
        TransitionData["TransitionData"]
    end
    
    PPOActor --> vLLM
    PPOActor --> sampling
    vLLM -->|"responses"| PPOActor
    PPOActor -->|"prompts + responses"| get_reward
    get_reward --> Oracle
    Oracle -->|"rewards"| PPOActor
    PPOActor -->|"serialize_ipc()"| TransitionData
    TransitionData --> IPC
    IPC --> pi_buffer
    pi_buffer --> TransitionDataset
    TransitionDataset --> PPOLearner
    PPOLearner --> compute_advantages
    compute_advantages -->|"uses"| critic
    compute_advantages -->|"uses"| model
    compute_advantages -->|"uses"| ref_model
    compute_advantages --> learning_step
    learning_step --> backward
    backward -->|"update"| model
    backward -->|"update"| critic
    PPOLearner -->|"sync_params_to_actors()"| PPOActor
```

Sources: [oat/algorithms/ppo.py:117-213](), [oat/algorithms/ppo.py:215-304](), [oat/actors/reward.py:1-100](), [oat/learners/rl.py:1-200]()

## Class Architecture

### Inheritance Hierarchy

```mermaid
classDiagram
    class ActorBase {
        <<oat/actors/base.py>>
        +generate(prompts, sampling_params)
        +update_weight(state_dict)
        +step(prompts, formatted_prompts, references)
    }
    
    class RewardActor {
        <<oat/actors/reward.py>>
        +oracle: Oracle
        +step(prompts, formatted_prompts, references)
    }
    
    class PPOActor {
        <<oat/algorithms/ppo.py:117>>
        +step(prompts, formatted_prompts, references)
    }
    
    class LearnerBase {
        <<oat/learners/base.py>>
        +run()
        +learn(learning_round)
        +learning_step(data)
        +sync_params_to_actors()
    }
    
    class RLLearner {
        <<oat/learners/rl.py>>
        +model: LLM
        +critic: Critic
        +ref_model: LLM
        +process_feedback_data(handles)
        +get_batch_logps(model, input_ids, att_mask)
    }
    
    class PPOLearner {
        <<oat/algorithms/ppo.py:215>>
        +learn(learning_round)
        +learning_step(trajectory)
        +compute_ppo_advantages(rewards, input_ids, att_mask, response_masks)
        +compute_monte_carlo_advantages(rewards, response_masks)
        +get_completion_mask(attention_mask, prompt_id_lens)
        +get_batch_logps(model, input_ids, att_mask, temperature, compute_entropy)
    }
    
    class OfflineLearner {
        <<oat/learners/offline.py>>
        +prepare_data(strategy, tokenizer)
        +all_buffer: List
    }
    
    class OfflinePPOLearner {
        <<oat/algorithms/ppo.py:743>>
        +prepare_data(strategy, tokenizer)
    }
    
    ActorBase <|-- RewardActor
    RewardActor <|-- PPOActor
    LearnerBase <|-- RLLearner
    RLLearner <|-- PPOLearner
    LearnerBase <|-- OfflineLearner
    PPOLearner <|-- OfflinePPOLearner
    OfflineLearner <|-- OfflinePPOLearner
```

### Key Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `PPOActor` | [oat/algorithms/ppo.py:117-213]() | Generates responses and collects rewards |
| `PPOLearner` | [oat/algorithms/ppo.py:215-674]() | Implements PPO training algorithm |
| `OfflinePPOLearner` | [oat/algorithms/ppo.py:743-782]() | PPO training from pre-collected data |
| `PPOArgs` | [oat/algorithms/ppo.py:51-115]() | Configuration dataclass |
| `TransitionData` | [oat/types.py]() | Data structure for single-turn trajectories |
| `TransitionDataset` | [oat/utils/data.py]() | PyTorch Dataset for PPO data |

Sources: [oat/algorithms/ppo.py:51-782](), [oat/actors/base.py](), [oat/actors/reward.py](), [oat/learners/base.py](), [oat/learners/rl.py]()

## Training Loop Data Flow

### Online PPO Training Sequence

```mermaid
sequenceDiagram
    participant Learner as PPOLearner
    participant Collector as FeedbackCollector
    participant Actor as PPOActor
    participant vLLM as vLLM Engine
    participant Oracle as Reward Oracle
    participant IPC as Plasma IPC
    
    rect rgb(250, 250, 250)
        Note over Learner: Learning Round Starts
        Learner->>Collector: collect_feedback(prompts)
        Collector->>Actor: step(prompts, formatted_prompts)
        
        Actor->>vLLM: generate(formatted_prompts, sampling_params)
        vLLM-->>Actor: outputs with logprobs
        
        Note over Actor: Extract responses and logprobs<br/>[ppo.py:131-156]
        
        Actor->>Oracle: get_reward(prompts, responses, references)
        Oracle-->>Actor: rewards array
        
        Note over Actor: Apply penalties<br/>non_stop_penalty, non_stop_fixed_reward<br/>[ppo.py:193-196]
        
        Actor->>Actor: Create TransitionData objects<br/>[ppo.py:188-209]
        Actor->>IPC: serialize_ipc(trajectory_data)
        IPC-->>Collector: IPC handle
        Collector-->>Learner: List[handle]
        
        Learner->>Learner: process_feedback_data(handles)<br/>Load data from IPC
        Learner->>Learner: Create TransitionDataset<br/>[ppo.py:230-237]
        
        loop num_ppo_epochs times
            Note over Learner: PPO Inner Loop
            Learner->>Learner: Get batch from DataLoader<br/>[ppo.py:240-249]
            
            alt critic_type == "ppo"
                Learner->>Learner: compute_ppo_advantages()<br/>Uses critic network + GAE<br/>[ppo.py:306-342]
            else critic_type in ["grpo", "drgrpo"]
                Learner->>Learner: compute_monte_carlo_advantages()<br/>Group-based estimation<br/>[ppo.py:344-358]
            end
            
            loop For each mini-batch
                Learner->>Learner: learning_step(trajectory)<br/>[ppo.py:360-674]
                Note over Learner: Compute log probs from current policy<br/>[ppo.py:518-524]
                Note over Learner: Compute clipped surrogate loss<br/>[ppo.py:526-541]
                Note over Learner: Apply TIS correction if enabled<br/>[ppo.py:537-541]
                Learner->>Learner: strategy.backward(loss, model, optimizer)
                Learner->>Learner: strategy.optimizer_step()
                
                alt critic_type == "ppo"
                    Note over Learner: Update value function<br/>[ppo.py:600-633]
                end
            end
        end
        
        Learner->>Actor: sync_params_to_actors()<br/>Broadcast model weights
    end
```

Sources: [oat/algorithms/ppo.py:117-304](), [oat/algorithms/ppo.py:360-674](), [oat/learners/rl.py:1-200]()

## PPOActor Implementation

`PPOActor` inherits from `RewardActor` and implements the `step()` method for collecting RL trajectories.

### Step Method Workflow

The `step()` method at [oat/algorithms/ppo.py:119-212]() executes:

1. **Generation Phase** [lines 130-156]:
   - Calls `self.generate(formatted_prompts, self.sampling_params)`
   - Extracts `outputs[i].prompt_token_ids`, `outputs[i].outputs[k].text`, `outputs[i].outputs[k].token_ids`, and `outputs[i].outputs[k].logprobs`
   - Detects non-EOS responses: `no_eos.append(outputs[i].outputs[k].finish_reason == "length")`

2. **Reward Verification Phase** [lines 160-177]:
   - Flattens candidates across prompts and samples
   - Calls `self.oracle.get_reward(prompts, candidates, references)`
   - Reshapes rewards to `(num_prompts, num_samples)` array

3. **Trajectory Construction Phase** [lines 187-209]:
   - Creates `TransitionData` objects with fields:
     - `prompt`: Original prompt string
     - `prompt_ids`: Token IDs from vLLM
     - `response`: Generated text
     - `response_ids`: Generated token IDs
     - `response_logprobs`: Log probabilities from vLLM
     - `rewards`: Dense reward array (0 everywhere except last token)
     - `loss_mask`: Boolean indicating if trajectory should contribute to loss
   - Applies penalties:
     - `non_stop_penalty`: Additive penalty for non-EOS responses
     - `non_stop_fixed_reward`: Overrides reward if set
     - `ignore_no_eos`: Sets `loss_mask=False` for non-EOS responses

4. **IPC Serialization Phase** [line 211]:
   - `handle = self.ipc_client.serialize_ipc(trajectory_data)`
   - Returns handle for learner to retrieve data

### Configuration Impact

| Parameter | Actor Behavior |
|-----------|----------------|
| `sampling_params.n` | Number of responses per prompt |
| `sampling_params.max_tokens` | Maximum generation length |
| `sampling_params.temperature` | Sampling temperature |
| `non_stop_penalty` | Penalty added to rewards for length-terminated responses |
| `non_stop_fixed_reward` | Fixed reward override for length-terminated responses |
| `ignore_no_eos` | Excludes non-EOS responses from gradient updates |

Sources: [oat/algorithms/ppo.py:117-213]()

## PPOLearner Implementation

`PPOLearner` implements the PPO algorithm at [oat/algorithms/ppo.py:215-674](). It inherits from `RLLearner` and overrides `_init()`, `learn()`, and `learning_step()`.

### Initialization

The `_init()` method at [lines 216-224]():
- Sets `self.dataset_builder = TransitionDataset`
- Configures `self.masked_aggregator`:
  - For `drgrpo`: Uses `masked_sum` with constant normalizer `args.generate_max_length`
  - Otherwise: Uses `masked_mean`

### Learn Method

The `learn()` method at [lines 226-304]() orchestrates the training loop:

1. Creates `TransitionDataset` from `self.pi_buffer` [lines 230-237]
2. Creates `DataLoader` with batch size = full buffer [lines 240-249]
   - Shuffles only for `critic_type == "ppo"` (not for group methods)
3. Iterates for up to `args.max_sgd_steps` [lines 267-286]
4. Calls `self.learning_step(data)` on each batch
5. Increments counters and logs timing information
6. Returns training metrics dictionary

### Advantage Computation

#### GAE (Generalized Advantage Estimation)

Method: `compute_ppo_advantages()` at [lines 306-342]()

For `critic_type == "ppo"`:

```
δ_t = r_t + γ * V(s_{t+1}) - V(s_t)
A_t = δ_t + γλ * A_{t+1}
```

Implementation details:
- Forward pass through `self.critic` in mini-batches [lines 310-326]
- Masks values using attention mask [lines 316-324]
- Computes GAE backward through trajectory [lines 329-337]
- Returns `advantages`, `returns = advantages + values`, `values`
- Optionally whitens advantages if `args.whiten_adv == True` [lines 340-341]

#### Monte Carlo Advantages

Method: `compute_monte_carlo_advantages()` at [lines 344-358]()

For `critic_type in ["grpo", "drgrpo"]`:

```
# Group trajectories by prompt
values = mean(rewards across group)
advantages = rewards - values

# GRPO additionally normalizes:
advantages = advantages / (std(rewards across group) + 1e-8)
```

Implementation:
- Reshapes rewards to `(num_prompts, num_samples)` [line 348]
- Computes group mean as baseline [lines 348-349]
- For GRPO: Divides by group standard deviation [lines 351-357]

### Learning Step

Method: `learning_step()` at [lines 360-674]()

#### Data Preparation [lines 363-387]

Loads trajectory data to device:
- `input_ids`: Full sequences (prompt + response)
- `attention_mask`: Padding mask
- `final_rewards`: Terminal rewards [lines 366-370]
- `actor_logprobs`: Log probs from vLLM
- `loss_masks`: Per-trajectory loss weights
- `completion_masks`: Masks for response tokens only [line 376]
- `eos_indices`: Last non-padding token position [lines 381-387]

#### Old Policy Evaluation [lines 389-453]

1. **Actor Log Probs** [lines 391-393]: Loads log probs from vLLM into tensor
2. **Learner Model Log Probs** [lines 395-425]: Re-evaluates using current learner model
3. **Reference Model Log Probs** [lines 428-442]: Evaluates using reference model if `self.ref_model` exists
4. **KL Reward Computation** [lines 444-446]: 
   ```python
   kl_rewards = -args.kl_penalty_coef * (logps - ref_logps) * response_masks
   ```
5. **Final Reward Assignment** [line 453]: Adds terminal rewards to EOS positions

#### Advantage Computation [lines 455-462]

Calls appropriate method based on `args.critic_type`:
- PPO: `compute_ppo_advantages(rewards, input_ids, att_mask, response_masks)`
- GRPO/Dr.GRPO: `compute_monte_carlo_advantages(rewards, response_masks)[:, None]`

#### PPO Inner Loop [lines 464-639]

Iterates `args.num_ppo_epochs` times:

1. **Mini-batch Sampling** [lines 468-483]:
   - Randomly permutes batch indices
   - Selects mini-batches of size `args.train_batch_size_per_device`
   - Removes unnecessary padding [lines 485-515]

2. **Policy Forward Pass** [lines 517-524]:
   ```python
   new_logps, entropy = self.get_batch_logps(
       model=self.model,
       input_ids=mb_input_ids,
       att_mask=mb_att_mask,
       temperature=args.temperature,
       compute_entropy=True,
   )
   ```

3. **Policy Loss Computation** [lines 526-541]:
   ```python
   if args.reinforce_update:
       pg_loss_max = -mb_advantage * new_logps
   else:
       logprobs_diff = new_logps - mb_logps
       ratio = torch.exp(logprobs_diff)
       pg_losses = -mb_advantage * ratio
       pg_losses2 = -mb_advantage * torch.clamp(
           ratio, 1.0 - args.cliprange, 1.0 + args.cliprange
       )
       pg_loss_max = torch.max(pg_losses, pg_losses2)
   ```

4. **Truncated Importance Sampling (TIS)** [lines 537-541]:
   If `args.tis_c` is set:
   ```python
   tis = torch.exp(mb_logps - mb_actor_logps).clamp(max=self.args.tis_c)
   pg_loss_max *= tis
   ```
   This corrects for precision differences between vLLM (inference) and DeepSpeed (training).

5. **Policy Loss Aggregation** [lines 567-570]:
   ```python
   pg_loss = self.masked_aggregator(pg_loss_max, mb_response_masks, axis=1)
   pg_loss = (pg_loss * mb_loss_masks).mean()
   ```

6. **KL Regularization** [lines 571-583]:
   If `args.beta > 0`:
   ```python
   log_ratio = (mb_ref_logps - new_logps).clamp(-40.0, 40.0)
   kl3 = torch.expm1(log_ratio) - log_ratio  # K3 KL approximation
   reg_loss = self.masked_aggregator(kl3, mb_response_masks, axis=1)
   reg_loss = args.beta * (reg_loss * mb_loss_masks).mean()
   loss += reg_loss
   ```

7. **Policy Backward Pass** [lines 589-598]:
   ```python
   self.strategy.backward(loss, self.model, self.optimizer)
   self.strategy.optimizer_step(self.optimizer, self.model, self.scheduler)
   ```

8. **Critic Update (PPO only)** [lines 600-633]:
   For `args.critic_type == "ppo"`:
   ```python
   value_pred = self.critic(input_ids=mb_input_ids, attention_mask=mb_att_mask)[:, :-1]
   value_pred_clipped = torch.clamp(
       value_pred,
       mb_values - args.cliprange_value,
       mb_values + args.cliprange_value,
   )
   vf_losses1 = torch.square(value_pred - mb_return)
   vf_losses2 = torch.square(value_pred_clipped - mb_return)
   vf_loss_max = torch.max(vf_losses1, vf_losses2)
   vf_loss = 0.5 * self.masked_aggregator(vf_loss_max, mb_response_masks, axis=1)
   critic_loss = args.vf_coef * (vf_loss * mb_loss_masks).mean()
   
   self.strategy.backward(critic_loss, self.critic, self.critic_optimizer)
   self.strategy.optimizer_step(self.critic_optimizer, self.critic, self.critic_scheduler)
   ```

#### Return Metrics [lines 641-673]

Returns dictionary with:
- Policy gradient statistics: `pg_loss`, `pg_clipfrac`
- Value function statistics: `critic_loss`, `vf_clipfrac` (if PPO)
- Advantage statistics: `adv_mean`, `adv_min`, `adv_max`
- KL statistics: `kl3`, `kl_sample_train_v1`, `kl_sample_train_v2`
- Diagnostic counts: `zero_pg_loss_count`, `all_zero_rewards_count`, `all_one_rewards_count`

### Log Probability Computation

Method: `get_batch_logps()` at [lines 688-740]()

Two implementations based on `args.use_fused_lm_head`:

**Fused LM Head (Optimized)** [lines 696-721]:
- Forward pass without computing full logits: `model(input_ids, attention_mask=att_mask, without_logits=True)`
- Manually compute log probs using `FusedLinear`: Avoids materializing full vocab distribution
- Gathers parameters from ZeRO stage 3 if needed
- Computes entropy efficiently

**Standard (Default)** [lines 722-738]:
- Full forward pass: `logits = model(input_ids, attention_mask=att_mask)["logits"].float() / temperature`
- Apply log_softmax
- Gather target log probs using `torch.gather()`
- Optionally compute entropy using `entropy_from_logits()`

Sources: [oat/algorithms/ppo.py:215-740]()

## Configuration (PPOArgs)

`PPOArgs` is defined at [oat/algorithms/ppo.py:51-115]() and extends `OATArgs`.

### PPO-Specific Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `num_ppo_epochs` | int | 1 | Number of optimization epochs per batch of data |
| `whiten_rewards` | bool | False | Normalize rewards across batch before computing advantages |
| `kl_penalty_coef` | float | 0 | Coefficient for KL penalty in reward function |
| `non_stop_penalty` | float | 0 | Penalty added to reward for length-terminated responses |
| `non_stop_fixed_reward` | float | None | If set, overrides reward for length-terminated responses |
| `reinforce_update` | bool | False | Use vanilla REINFORCE (no clipping, no importance sampling) |
| `ignore_no_eos` | bool | False | Exclude length-terminated responses from gradient updates |
| `whiten_adv` | bool | False | Normalize advantages to zero mean and unit variance |
| `reward_scale` | float | 1.0 | Multiplicative scaling factor for rewards |
| `tis_c` | float | 2.0 | Truncated importance sampling threshold (handles precision mismatch) |
| `cliprange` | float | 0.2 | Clipping parameter ε for policy ratio |
| `vf_coef` | float | 1.0 | Coefficient for value function loss |
| `cliprange_value` | float | 0.2 | Clipping parameter for value function updates |
| `gamma` | float | 1.0 | Discount factor γ for future rewards |
| `lam` | float | 1.0 | GAE lambda parameter λ for advantage estimation |

### Inherited Parameters

From `OATArgs` (see page 5.1):
- `critic_type`: `"ppo"`, `"grpo"`, or `"drgrpo"` - determines advantage computation method
- `beta`: KL regularization coefficient for policy optimization
- `temperature`: Temperature for policy log probability computation
- `train_batch_size_per_device`: Mini-batch size for gradient updates
- `max_sgd_steps`: Maximum number of gradient steps per learning round

### Parameter Interactions

**KL Regularization:** Two mechanisms controlled by separate parameters:
- `kl_penalty_coef`: Adds KL-based pseudo-rewards during rollout (affects advantages)
- `beta`: Adds KL regularization term to policy loss during optimization

**Non-EOS Handling:** Three parameters work together:
- `non_stop_penalty`: Subtracts from reward (affects advantages and values)
- `non_stop_fixed_reward`: Overrides entire reward (if penalty alone is insufficient)
- `ignore_no_eos`: Removes from training entirely (sets `loss_mask=False`)

**Advantage Computation:** Controlled by `critic_type` (inherited):
- `"ppo"`: Uses `gamma` and `lam` for GAE with learned value function
- `"grpo"` or `"drgrpo"`: Ignores `gamma` and `lam`, uses Monte Carlo group estimation

**Precision Mismatch Correction:**
- `tis_c`: Set to 2.0 by default to handle float precision differences between vLLM (BF16/FP16) and DeepSpeed training
- Set to `None` to disable truncated importance sampling

Sources: [oat/algorithms/ppo.py:51-115](), [oat/args.py]()

## KL Regularization

PPO supports two forms of KL regularization to prevent policy drift from a reference model.

### Pseudo-Reward KL Penalty

Controlled by `args.kl_penalty_coef` at [oat/algorithms/ppo.py:61-63]().

During `learning_step()` at [lines 444-446]():
```python
kl_rewards = -args.kl_penalty_coef * (logps - ref_logps) * response_masks
rewards = kl_rewards.clone()
# Add terminal rewards at EOS positions
rewards[torch.arange(len(rewards)), eos_indices] += final_rewards.squeeze()
```

This modifies the reward function used for advantage computation:
```
r'_t = r_t - kl_penalty_coef * log(π(a_t|s_t) / π_ref(a_t|s_t))
```

The KL penalty becomes part of the environment reward, affecting both advantage estimation and value function targets.

### Direct KL Loss

Controlled by `args.beta` (inherited from `OATArgs`).

During policy optimization at [lines 571-583]():
```python
if args.beta > 0:
    mb_ref_logps = ref_logps[mini_batch_inds]
    mb_ref_logps = mb_ref_logps[:, : mb_last_valid_token_pos - 1]
    # K3 KL approximation: http://joschu.net/blog/kl-approx.html
    log_ratio = (mb_ref_logps - new_logps).clamp(-40.0, 40.0)
    kl3 = torch.expm1(log_ratio) - log_ratio  # expm1(x) = exp(x) - 1
    
    reg_loss = self.masked_aggregator(kl3, mb_response_masks, axis=1)
    reg_loss = args.beta * (reg_loss * mb_loss_masks).mean()
    loss += reg_loss
```

This adds a KL regularization term directly to the optimization objective:
```
L = L^CLIP + β * KL(π || π_ref)
```

Uses K3 approximation for numerical stability: `KL ≈ exp(log_ratio) - 1 - log_ratio`

### Reference Model Loading

Reference model initialization in `RLLearner._init()` at [oat/learners/rl.py:45-69]():

Conditions for loading reference model:
1. `args.kl_penalty_coef > 0` OR
2. `args.beta > 0`

Loading process:
```python
self.ref_model = self.strategy.naive_load_model(
    args.pretrain,
    use_flash_attention_2=args.flash_attn,
    bf16=args.bf16,
    load_in_4bit=args.load_in_4bit,
    lora_rank=0,  # Reference model never uses LoRA
    lora_alpha=0,
)
self.ref_model.eval()
```

Reference model characteristics:
- Always loaded without LoRA adapters
- Set to evaluation mode (no gradient computation)
- Uses same precision as policy model (BF16/FP16/4-bit)
- Loaded separately on each learner rank

### Parameter Guidance

| Use Case | kl_penalty_coef | beta | Behavior |
|----------|----------------|------|----------|
| No KL regularization | 0 | 0 | Reference model not loaded |
| Reward shaping only | > 0 | 0 | KL affects advantages and value targets |
| Direct optimization only | 0 | > 0 | KL added to policy loss |
| Both (conservative) | > 0 | > 0 | KL affects both rewards and policy loss |

Typical values:
- `kl_penalty_coef`: 0.001 to 0.1
- `beta`: 0.01 to 0.1

Sources: [oat/algorithms/ppo.py:61-63](), [oat/algorithms/ppo.py:428-453](), [oat/algorithms/ppo.py:571-583](), [oat/learners/rl.py:45-69]()

## Value Function (Critic)

For `args.critic_type == "ppo"`, a separate value function network estimates state values for advantage computation.

### Critic Architecture and Initialization

Critic initialization in `RLLearner._init()` at [oat/learners/rl.py:71-117]():

```python
if self.args.critic_type == "ppo":
    self.critic = self.strategy.naive_load_model(
        args.critic_pretrain,
        use_flash_attention_2=args.flash_attn,
        bf16=args.bf16,
        load_in_4bit=args.load_in_4bit,
        lora_rank=args.lora_rank,
        lora_alpha=args.lora_alpha,
    )
    # Initialize value head from random
    self.critic.configure_head(critic=True)
```

Critic model characteristics:
- Shares same base architecture as policy model
- Can use LoRA for parameter-efficient training
- Has separate value head (scalar output) initialized randomly via `configure_head(critic=True)`
- Loaded from `args.critic_pretrain` (often same as policy pretrain)

### Value Function Training

During `learning_step()` at [oat/algorithms/ppo.py:600-633]():

**Forward Pass:**
```python
value_pred = self.critic(input_ids=mb_input_ids, attention_mask=mb_att_mask)[:, :-1]
```
- Outputs: `(batch_size, seq_len)` tensor of value predictions
- Shifted by removing last position (align with token-level returns)

**Clipped Value Loss:**
```python
value_pred_clipped = torch.clamp(
    value_pred,
    mb_values - args.cliprange_value,
    mb_values + args.cliprange_value,
)
vf_losses1 = torch.square(value_pred - mb_return)
vf_losses2 = torch.square(value_pred_clipped - mb_return)
vf_loss_max = torch.max(vf_losses1, vf_losses2)

vf_loss = 0.5 * self.masked_aggregator(vf_loss_max, mb_response_masks, axis=1)
critic_loss = args.vf_coef * (vf_loss * mb_loss_masks).mean()
```

Clipping prevents large value function updates similar to policy clipping:
```
L_VF = max((V(s) - V_target)^2, (clip(V(s), V_old - ε, V_old + ε) - V_target)^2)
```

**Backward Pass:**
```python
self.strategy.backward(critic_loss, self.critic, self.critic_optimizer)
self.strategy.optimizer_step(self.critic_optimizer, self.critic, self.critic_scheduler)
```

### Value Function in GAE

Values are used in `compute_ppo_advantages()` at [oat/algorithms/ppo.py:306-342]():

**Value Prediction [lines 309-326]:**
```python
with torch.no_grad():
    for i in range(0, len(input_ids), self.args.train_batch_size_per_device):
        batch_values = self.critic(
            input_ids=input_ids[batch_inds], attention_mask=att_mask[batch_inds]
        )
        # Mask and shift values
        batch_value_masks = att_mask[batch_inds].clone()[:, 1:]
        batch_value_masks = torch.concat([
            batch_value_masks,
            torch.zeros(len(batch_value_masks), 1, device=att_mask.device),
        ], axis=1)
        batch_values = (batch_values * batch_value_masks)[:, :-1]
        all_values.append(batch_values)
values = torch.cat(all_values)
```

**GAE Computation [lines 329-337]:**
```python
advantages = torch.zeros_like(rewards)
for i in range(len(advantages)):
    action_inds = torch.where(response_masks[i])[0]
    lastgaelam = 0
    for t in reversed(action_inds):
        nextvalues = values[i, t + 1] if t < action_inds[-1] else 0.0
        delta = rewards[i, t] + self.args.gamma * nextvalues - values[i, t]
        lastgaelam = delta + self.args.gamma * self.args.lam * lastgaelam
        advantages[i, t] = lastgaelam

returns = advantages + values
```

GAE recursion:
```
δ_t = r_t + γ * V(s_{t+1}) - V(s_t)
A_t = δ_t + γλ * A_{t+1}
Return_t = A_t + V(s_t)
```

### Critic vs Reference Model

| Model | Purpose | Gradient Updates | LoRA Support |
|-------|---------|------------------|--------------|
| Critic | Value function V(s) for advantage estimation | Yes (updated during training) | Yes |
| Reference | KL regularization baseline π_ref(a\|s) | No (frozen) | No (always full model) |

### Memory Optimization

For critic in PPO:
- Forward pass is batched in mini-batches to reduce memory
- `torch.no_grad()` context during advantage computation
- Can use LoRA to reduce trainable parameters
- Can be trained with gradient checkpointing if enabled

Sources: [oat/algorithms/ppo.py:306-342](), [oat/algorithms/ppo.py:600-633](), [oat/learners/rl.py:71-117]()

## Offline PPO

`OfflinePPOLearner` at [oat/algorithms/ppo.py:743-782]() enables PPO training from pre-collected datasets without online actor-oracle interaction.

### Class Definition

```python
class OfflinePPOLearner(OfflineLearner, PPOLearner):
    def prepare_data(self, strategy, tokenizer):
        # Implementation
```

Inherits from:
- `OfflineLearner`: Provides `prepare_data()` interface and offline learning loop
- `PPOLearner`: Provides `learn()` and `learning_step()` methods

### Data Preparation

The `prepare_data()` method at [lines 744-781]():

**Load Dataset [lines 747]:**
```python
data = load_data_from_disk_or_hf(args.prompt_data)[args.train_split]
```
- Loads from Hugging Face datasets or local disk
- Uses `args.train_split` (default: "train")

**Convert to TransitionData [lines 748-757]:**
```python
all_shards = []
for item in tqdm(data, desc="loading data", disable=not strategy.is_rank_0()):
    all_shards.append(
        TransitionData(
            prompt=item[args.input_key],
            responses=[item[args.output_key]],  # Wrapped in list
            rewards=[[item[args.reward_key]]],  # Wrapped in nested list
            info={},
        )
    )
```

Expected dataset format:
- Each item contains fields specified by `args.input_key`, `args.output_key`, `args.reward_key`
- Default keys: `"prompt"`, `"response"`, `"reward"`

**Shard Across Ranks [lines 759-766]:**
```python
self.all_buffer: List[TransitionData] = shard_buffer(
    all_shards,
    dist.get_rank(),
    dist.get_world_size(),
    args.seed,
    shuffle=True,
    drop_last=True,
)
```
- Distributes data evenly across distributed ranks
- Shuffles with seed for reproducibility
- Drops incomplete batches

**Setup Evaluation Data [lines 767-781]:**
```python
self.prompts_dataset = tree.flatten(all_shards)  # For LR scheduler
self.prompts_dataloader = None

if args.eval_steps > 0:
    _, self.eval_prompts_dataset = get_datasets(
        tokenizer, strategy, eval_only=True
    )
    self.eval_prompts_dataloader = DataLoader(
        self.eval_prompts_dataset,
        batch_size=strategy.args.eval_batch_size,
        shuffle=False,
        drop_last=False,
        pin_memory=True,
    )
```

### Training Loop

Offline PPO uses `OfflineLearner.run()` loop (see page 2.2):

1. `prepare_data()` loads and shards dataset
2. Each learning round samples from `self.all_buffer`
3. Calls `PPOLearner.learn(learning_round)` which:
   - Creates `TransitionDataset` from sampled data
   - Runs PPO training loop
4. Periodic evaluation using `eval_prompts_dataloader`
5. Model checkpointing

### Usage Example

```bash
python -m oat.experiment.main \
    --algo ppo \
    --online_evaluation false \
    --prompt_data path/to/dataset \
    --input_key prompt \
    --output_key response \
    --reward_key reward \
    --train_split train \
    --num_ppo_epochs 4 \
    --critic_type ppo
```

### Differences from Online PPO

| Aspect | Online PPO | Offline PPO |
|--------|-----------|-------------|
| Data source | Actor generations + Oracle | Pre-collected dataset |
| Feedback collection | Real-time via IPC | Loaded from disk |
| Policy updates | On-policy (recent generations) | Off-policy (static dataset) |
| Buffer management | `pi_buffer` rotates | `all_buffer` fixed |
| Evaluation | Online with actor | Separate eval dataset |

Sources: [oat/algorithms/ppo.py:743-782](), [oat/learners/offline.py]()

## Integration with OAT Framework

PPO leverages several core OAT utilities:

- `TrajectoryDataset`: Prepares data for efficient batch training
- `masked_mean` and `masked_whiten`: Handle sequence padding appropriately
- IPC mechanisms: Transfer data between actors and learners

Sources: [oat/algorithms/ppo.py:211-216](), [oat/algorithms/ppo.py:222-226]()

---

# Page: Direct Alignment from Preferences (DAP)

# Direct Alignment from Preferences (DAP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [oat/learners/dap.py](oat/learners/dap.py)
- [oat/learners/loss.py](oat/learners/loss.py)
- [oat/learners/rl.py](oat/learners/rl.py)
- [oat/oracles/base.py](oat/oracles/base.py)
- [oat/rm/model.py](oat/rm/model.py)
- [oat/rm/uncertainty.py](oat/rm/uncertainty.py)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document details the Direct Alignment from Preferences (DAP) algorithm family implemented in the Open Alignment Toolkit (OAT). DAP algorithms enable language models to learn directly from human or AI feedback about which outputs are preferred over others, without requiring explicit reward modeling. This page covers the implementation of various reference-based algorithms (DPO, IPO, LR_DPO, SLiC) and reference-free algorithms (SimPO, BNF) within the OAT framework.

For information about reinforcement learning-based alignment methods, see [Proximal Policy Optimization (PPO)](#2.2).

## Algorithm Overview

DAP is a family of language model alignment algorithms that optimize policies directly from preference data. Instead of learning a separate reward model (as in RLHF), these methods directly update the policy to maximize the likelihood of producing preferred responses over rejected ones.

```mermaid
flowchart TD
    subgraph "DAP Algorithm Family"
        direction TB
        DAPAlgo["DAP Algorithms"]
        
        DAPAlgo --> RefBased["Reference-Based"]
        DAPAlgo --> RefFree["Reference-Free"]
        
        RefBased --> DPO["DPO (Direct Preference Optimization)"]
        RefBased --> IPO["IPO (Identity Preference Optimization)"]
        RefBased --> LRDPO["LR_DPO (Length-Regularized DPO)"]
        RefBased --> SLiC["SLiC (Surrogate Likelihood Contrast)"]
        RefBased --> BNF["BNF (Best of N Feedback)"]
        
        RefFree --> SimPO["SimPO (Simple Preference Optimization)"]
    end
```

Sources: [oat/learners/dap.py:15-376](), [oat/args.py:60-69](), [oat/learners/loss.py:24-192]()

## DAP Implementation in OAT

The DAP implementation in OAT is centered around the `DAPLearner` class, which inherits from `LearnerBase`. The learner processes preference data (pairs of chosen and rejected responses), computes losses using various optimization objectives, and updates the policy model.

```mermaid
classDiagram
    class LearnerBase {
        +_init()
        +run()
        +learn()
        +learning_step()
        +process_feedback_data()
    }
    
    class DAPLearner {
        +_init(args, actors)
        +process_feedback_data(data_list)
        +learn(learning_round)
        +learning_step(data)
        +concatenated_forward(model, chosen_ids, c_mask, rejected_ids, r_mask, prompt_id_lens)
        +concatenated_inputs(chosen_ids, c_mask, rejected_ids, r_mask, prompt_id_lens)
        +get_batch_logps(logits, labels, attention_mask, prompt_id_lens, average_log_prob)
    }
    
    class DPOLoss {
        +__init__(beta, label_smoothing, len_reg_alpha, dpo_positive_lambda, sft_weight, dap_algo)
        +forward(policy_chosen_logps, policy_rejected_logps, reference_chosen_logps, reference_rejected_logps, loss_masks, token_masks)
    }
    
    class SimPOLoss {
        +__init__(beta, gamma_beta_ratio, label_smoothing, loss_type)
        +forward(policy_chosen_logps, policy_rejected_logps, loss_masks)
    }
    
    class BNFLoss {
        +__init__()
        +forward(policy_logps, policy_entropy, ref_logps, token_masks, loss_masks, chosen_shape)
    }
    
    LearnerBase <|-- DAPLearner
    DAPLearner -- DPOLoss
    DAPLearner -- SimPOLoss
    DAPLearner -- BNFLoss
```

Sources: [oat/learners/dap.py:37-376](), [oat/learners/loss.py:24-192]()

## Data Flow in DAP

The DAP algorithm processes preference data through several steps, from data collection to model update:

```mermaid
sequenceDiagram
    participant Actor as Actor
    participant PreferenceDataset as PreferenceDataset
    participant DAPLearner as DAPLearner
    participant LossFunctions as Loss Functions
    participant Model as Policy Model
    participant RefModel as Reference Model

    Actor->>DAPLearner: Send preference data
    Note over Actor,DAPLearner: Pairs of chosen and rejected responses
    DAPLearner->>DAPLearner: process_feedback_data(data_list)
    DAPLearner->>PreferenceDataset: Create dataset
    PreferenceDataset->>DAPLearner: Tokenized preference pairs
    
    loop For each batch
        DAPLearner->>DAPLearner: concatenated_inputs()
        Note over DAPLearner: Concatenate chosen and rejected inputs
        DAPLearner->>Model: Forward pass
        Note over Model: Get policy logits
        
        alt Reference-based algorithms
            DAPLearner->>RefModel: Forward pass
            Note over RefModel: Get reference logits
            DAPLearner->>LossFunctions: DPOLoss or BNFLoss
            LossFunctions->>DAPLearner: Loss and rewards
        else Reference-free algorithms
            DAPLearner->>LossFunctions: SimPOLoss
            LossFunctions->>DAPLearner: Loss and rewards
        end
        
        DAPLearner->>Model: Backward pass
        DAPLearner->>Model: Update weights
    end
```

Sources: [oat/learners/dap.py:94-191](), [oat/learners/dap.py:193-264]()

## Supported Algorithms

The DAP implementation in OAT supports several preference-based optimization algorithms:

### Reference-Based Algorithms

These algorithms require a reference (usually SFT) model to compute KL-regularized objectives:

1. **DPO (Direct Preference Optimization)**: Optimizes the policy to maximize the log-probability ratio of chosen vs. rejected responses, regularized by the reference model.

2. **IPO (Identity Preference Optimization)**: A variant of DPO that uses a quadratic objective function.

3. **LR_DPO (Length-Regularized DPO)**: DPO with additional term to mitigate length bias.

4. **SLiC (Surrogate Likelihood Contrast)**: Uses a hinge loss to optimize preferences.

5. **BNF (Best of N Feedback)**: Optimizes the policy using feedback from multiple model-generated responses.

### Reference-Free Algorithms

These algorithms don't require a reference model:

1. **SimPO (Simple Preference Optimization)**: A reference-free preference optimization algorithm that uses a fixed constant in place of reference model log probabilities.

The algorithm is selected through the `algo` parameter in `OATArgs`:

```python
algo: Literal[
    "DPO",
    "IPO",
    "LR_DPO",
    "SLiC",
    "SimPO",
    "BNF",
    "SFT",
    "PPO",
] = "DPO"
```

Sources: [oat/args.py:60-69](), [oat/learners/dap.py:43-72](), [oat/learners/loss.py:24-192]()

## Loss Functions

DAP in OAT implements three main loss functions for preference optimization:

### DPOLoss

Used for DPO, IPO, LR_DPO, and SLiC algorithms. It computes losses based on log probability ratios between policy and reference models:

```python
# Different algorithms use different loss formulations
if self.dap_algo == DAPAlgo.IPO:
    losses = (logits - 1 / (2 * self.beta)) ** 2  
elif self.dap_algo == DAPAlgo.SLiC:
    losses = torch.relu(1 - self.beta * logits)
else:  # DPO and LR_DPO
    losses = (
        -F.logsigmoid(self.beta * logits) * (1 - self.label_smoothing)
        - F.logsigmoid(-self.beta * logits) * self.label_smoothing
    )
```

DPOLoss supports several extensions:
- Label smoothing (cDPO)
- Length regularization
- DPO-Positive regularization
- SFT auxiliary loss

### SimPOLoss

Used for the reference-free SimPO algorithm. It replaces reference model log probabilities with a constant factor:

```python
logits = pi_logratios - self.gamma_beta_ratio
```

### BNFLoss

Used for the BNF algorithm, optimizing the model using a "best of N" feedback approach:

```python
target_response = torch.clamp(
    policy_logps.exp() / (ref_logps.exp() + 1e-6),
    max=torch.ones_like(policy_logps),
)
```

| Loss Function | Algorithms | Reference Model Required | Key Parameters |
|---------------|------------|--------------------------|----------------|
| DPOLoss | DPO, IPO, LR_DPO, SLiC | Yes | beta, label_smoothing, len_reg_alpha, dpo_positive_lambda, sft_weight |
| SimPOLoss | SimPO | No | beta, gamma_beta_ratio, label_smoothing |
| BNFLoss | BNF | Yes | None |

Sources: [oat/learners/loss.py:24-192](), [oat/learners/dap.py:73-89]()

## Key Configuration Parameters

The DAP implementation is highly configurable through parameters in `OATArgs`:

| Parameter | Description | Default |
|-----------|-------------|---------|
| beta | KL divergence penalty coefficient | 0.1 |
| label_smoothing | Label smoothing factor for cDPO | 0.0 |
| gamma_beta_ratio | For SimPO, ratio between gamma and beta | 0.5 |
| dpo_positive_lambda | For DPO-Positive, regularization coefficient | 0.0 |
| sft_weight | Weight for auxiliary SFT loss | 0.0 |
| len_reg_alpha | Weight for length regularization | 0.0 |
| ref_pretrain | Path to reference model | Same as policy model |

The key hyperparameter across all DAP algorithms is `beta`, which controls the strength of regularization. Higher values enforce smaller divergence from the reference policy, while lower values allow more aggressive optimization.

Sources: [oat/args.py:59-85](), [oat/learners/loss.py:24-45]()

## Processing Preference Data

The DAP implementation processes preference data as follows:

1. **Data Collection**: Preference data is collected as pairs of chosen and rejected responses.
2. **Tokenization**: Inputs are tokenized and prepared for model processing.
3. **Batching**: Data is organized into batches for efficient processing.
4. **Forward Pass**: The policy and (if needed) reference models process inputs.
5. **Loss Computation**: Appropriate loss functions calculate the optimization objective.
6. **Backward Pass**: Gradients are computed and the policy is updated.

```mermaid
flowchart TD
    A["PreferenceData"] --> B["PreferenceDataset"]
    B --> C["DataLoader"]
    C --> D["DAPLearner.learning_step()"]
    
    D --> E["concatenated_inputs()"]
    E --> F["concatenated_forward()"]
    
    F --> G["Model(input_ids, attention_mask)"]
    G --> H["get_batch_logps()"]
    
    subgraph "Loss Computation"
        H --> I1["DPOLoss"] 
        H --> I2["SimPOLoss"]
        H --> I3["BNFLoss"]
    end
    
    I1 --> J["backward()"]
    I2 --> J
    I3 --> J
    
    J --> K["optimizer_step()"]
```

Sources: [oat/learners/dap.py:94-191](), [oat/learners/dap.py:193-264](), [oat/utils/data.py]()

## Integration with OAT Architecture

DAP is integrated into the OAT framework as a learner component that interacts with actors and oracles:

```mermaid
flowchart TD
    subgraph "OAT Framework"
        A["Actor"] -->|"Preference Data"| B["DAPLearner"]
        C["Oracle"] -->|"Feedback"| A
        
        B -->|"Update Weights"| A
        
        subgraph "DAPLearner"
            D["process_feedback_data()"]
            E["learn()"]
            F["learning_step()"]
            G["Loss Functions"]
            
            D --> E
            E --> F
            F --> G
        end
    end
```

In this architecture:
1. The Actor generates responses and collects feedback from Oracles
2. Preference data (chosen vs. rejected responses) is sent to the DAPLearner
3. The DAPLearner processes this data and updates the policy model
4. The updated model weights are sent back to the Actor

Sources: [oat/learners/dap.py:37-94]()

## Performance Metrics

The DAPLearner tracks several performance metrics during training:

1. **Loss**: Average loss value
2. **Reward Margin**: Average difference between chosen and rejected rewards
3. **Accuracy**: Percentage of cases where chosen responses have higher reward than rejected ones
4. **Chosen/Rejected Rewards**: Average reward values for chosen and rejected responses

These metrics help monitor the learning progress and diagnose potential issues with the alignment process.

Sources: [oat/learners/dap.py:137-184]()

## Technical Implementation Details

### Efficient Batching

The DAPLearner implements efficient batch processing by concatenating chosen and rejected inputs:

```python
def concatenated_inputs(self, chosen_ids, c_mask, rejected_ids, r_mask, prompt_id_lens):
    """Concatenate the chosen and rejected inputs into a single tensor."""
    # Code to merge inputs for efficient processing
    # ...
    return inputs_ids, att_masks, prompt_id_lens * 2
```

This approach improves computational efficiency by reducing the number of forward passes required.

### Log Probability Calculation

The log probabilities are calculated with careful masking to focus only on the generated responses (excluding prompts):

```python
def get_batch_logps(self, logits, labels, attention_mask, prompt_id_lens, average_log_prob=False):
    """Get masked sum/avg log probabilities."""
    # Calculate log probabilities with proper masking
    # ...
```

Sources: [oat/learners/dap.py:272-375]()

## Conclusion

Direct Alignment from Preferences (DAP) in OAT provides a comprehensive framework for aligning language models with human preferences without requiring explicit reward modeling. The implementation supports various algorithms with different trade-offs, making it suitable for a wide range of alignment scenarios.

For more details on exploration-based extensions to these methods, see [Exploration Algorithms](#2.3).

---

# Page: Supervised Fine-Tuning (SFT)

# Supervised Fine-Tuning (SFT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oat/learners/sft.py](oat/learners/sft.py)
- [oat/model.py](oat/model.py)

</details>



## Purpose and Scope

This page documents the Supervised Fine-Tuning (SFT) implementation in OAT, which enables training language models via supervised learning on conversational data. SFT is implemented by the `SFTLearner` class and supports both single-turn and multi-turn dialogue training using the `TrajectoryData` format.

For information about reinforcement learning algorithms, see [Proximal Policy Optimization (PPO)](#3.1). For preference-based alignment methods, see [Direct Alignment from Preferences (DAP)](#3.2). For multi-turn RL training specifically, see [Multi-Turn Training](#3.4).

---

## Overview

Supervised Fine-Tuning (SFT) trains a language model to directly imitate target responses by minimizing the negative log-likelihood of the target tokens. Unlike PPO or DAP algorithms that require rewards or preferences, SFT operates on complete conversational trajectories with ground-truth responses.

The SFT implementation in OAT:
- Supports multi-turn conversations via `TrajectoryData`
- Enables token-level masking to train only on response tokens
- Provides optional fused linear optimization for memory efficiency
- Operates in offline mode using pre-loaded chat datasets
- Integrates with the DeepSpeed distributed training infrastructure

**Sources:** [oat/learners/sft.py:1-281]()

---

## SFT in the Training Pipeline

The following diagram shows how SFT fits into the OAT training workflow:

```mermaid
graph TB
    subgraph "Configuration"
        Args["OATArgs<br/>chat_data, msg_key<br/>max_model_len"]
    end
    
    subgraph "Data Loading"
        ChatData["Chat Dataset<br/>(HuggingFace/Disk)"]
        Tokenizer["AutoTokenizer<br/>apply_chat_template"]
        TrajData["TrajectoryData<br/>messages, trajectory_ids<br/>response_token_ranges"]
    end
    
    subgraph "SFTLearner (OfflineLearner)"
        PrepareData["prepare_data()<br/>Load & shard data"]
        PiBuffer["pi_buffer<br/>List[TrajectoryData]"]
        AllBuffer["all_buffer<br/>Complete dataset"]
        Learn["learn()<br/>Training loop"]
    end
    
    subgraph "Dataset & DataLoader"
        TrajDataset["TrajectoryDataset<br/>Tokenization<br/>Response masking"]
        Collate["collate_fn<br/>zero_pad_sequences"]
        DataLoader["DataLoader<br/>batch_size<br/>shuffle=True"]
    end
    
    subgraph "Training Step"
        LearningStep["learning_step()<br/>Forward + backward"]
        ModelForward["model_forward()<br/>Compute SFT loss"]
        Loss["SFT Loss<br/>-log P(response|prompt)"]
    end
    
    subgraph "Model Components"
        LLM["LLM Model<br/>AutoModelForCausalLM"]
        Optimizer["Optimizer<br/>AdamW"]
        Scheduler["LR Scheduler"]
    end
    
    Args --> PrepareData
    ChatData --> PrepareData
    Tokenizer --> PrepareData
    PrepareData --> TrajData
    TrajData --> PiBuffer
    TrajData --> AllBuffer
    
    PiBuffer --> TrajDataset
    Tokenizer --> TrajDataset
    TrajDataset --> Collate
    Collate --> DataLoader
    
    Learn --> DataLoader
    DataLoader --> LearningStep
    LearningStep --> ModelForward
    
    ModelForward --> LLM
    ModelForward --> Loss
    Loss --> Optimizer
    Optimizer --> Scheduler
    
    style SFTLearner fill:#e1f5ff
    style TrajData fill:#ffe1e1
    style Loss fill:#e1ffe1
```

**Analysis:** The SFT pipeline begins with loading chat data from disk or HuggingFace, which is tokenized using `apply_chat_template` and converted to `TrajectoryData` objects. Unlike PPO or DAP learners, `SFTLearner` extends `OfflineLearner` and operates on pre-loaded data rather than online actor generations. Data is sharded across ranks and stored in buffers, then consumed through a `TrajectoryDataset` that handles tokenization and response masking. The training loop iterates over epochs, computing the SFT loss as negative log-probability of target responses.

**Sources:** [oat/learners/sft.py:42-106](), [oat/learners/sft.py:112-176]()

---

## SFTLearner Architecture

### Class Hierarchy

```mermaid
graph TB
    LearnerBase["LearnerBase<br/>Base training interface"]
    OfflineLearner["OfflineLearner<br/>Pre-loaded data mode"]
    SFTLearner["SFTLearner<br/>Supervised fine-tuning"]
    
    LearnerBase --> OfflineLearner
    OfflineLearner --> SFTLearner
    
    subgraph "SFTLearner Components"
        Model["self.model<br/>LLM instance"]
        RefModel["self.ref_model = None<br/>No reference needed"]
        DatasetBuilder["self.dataset_builder<br/>TrajectoryDataset"]
        Buffers["self.pi_buffer<br/>self.all_buffer"]
    end
    
    SFTLearner --> Model
    SFTLearner --> RefModel
    SFTLearner --> DatasetBuilder
    SFTLearner --> Buffers
```

**Sources:** [oat/learners/sft.py:42-52]()

### Initialization

The `SFTLearner._init` method sets up the training infrastructure:

```mermaid
sequenceDiagram
    participant Init as "_init(args, actors)"
    participant Super as "OfflineLearner._init"
    participant Strategy as "DeepspeedStrategy"
    participant Barrier as "dist.barrier()"
    
    Init->>Super: Call parent initialization
    Super-->>Init: Model, optimizer, scheduler created
    
    Init->>Strategy: prepare((model, optimizer, scheduler))
    Strategy-->>Init: Wrapped for distributed training
    
    Init->>Init: Set ref_model = None
    Init->>Init: Set dataset_builder = TrajectoryDataset
    
    Init->>Barrier: Synchronize all ranks
```

Key aspects of initialization:
- **No Reference Model:** Unlike DAP algorithms, SFT sets `self.ref_model = None` since it doesn't require KL regularization
- **TrajectoryDataset Builder:** Uses `TrajectoryDataset` class for data processing
- **DeepSpeed Integration:** Model, optimizer, and scheduler are wrapped by the strategy for distributed training

**Sources:** [oat/learners/sft.py:45-52]()

---

## Data Pipeline

### TrajectoryData Structure

The `TrajectoryData` type represents a multi-turn conversation:

| Field | Type | Description |
|-------|------|-------------|
| `trajectory_ids` | Optional | Tokenized full conversation |
| `num_turns` | Optional | Number of conversation turns |
| `response_token_ranges` | Optional | List of (start, end) indices for each response |
| `turn_weights` | Optional | Weights for each turn (currently unused) |
| `messages` | Required | Raw conversation in chat template format |

**Sources:** [oat/learners/sft.py:71-79]()

### Data Loading Process

The `prepare_data` method loads and prepares chat data:

```mermaid
graph LR
    subgraph "Data Source"
        HF["HuggingFace Dataset<br/>or Disk Path"]
        Split["args.train_split<br/>(e.g., 'train')"]
    end
    
    subgraph "Processing Loop"
        Item["Chat Item<br/>item[args.msg_key]"]
        Template["apply_chat_template<br/>Tokenization"]
        LenCheck{"len(tokens) <<br/>max_model_len?"}
        TrajData["TrajectoryData<br/>(messages only)"]
    end
    
    subgraph "Sharding"
        AllShards["all_shards<br/>(rank-specific)"]
        Shard["shard_buffer()<br/>Distribute across ranks"]
        PiBuffer["self.pi_buffer"]
        AllBuffer["self.all_buffer"]
    end
    
    HF --> Split
    Split --> Item
    Item --> Template
    Template --> LenCheck
    LenCheck -->|Yes| TrajData
    LenCheck -->|No| Drop["Drop sample<br/>drop_cnt++"]
    TrajData --> AllShards
    AllShards --> Shard
    Shard --> PiBuffer
    Shard --> AllBuffer
```

**Process Details:**
1. **Load Dataset:** Data is loaded from `args.chat_data` using `load_data_from_disk_or_hf`
2. **Tokenization:** Each conversation is tokenized using `tokenizer.apply_chat_template`
3. **Length Filtering:** Conversations exceeding `args.max_model_len` are dropped
4. **TrajectoryData Creation:** Each valid conversation becomes a `TrajectoryData` object with only the `messages` field populated
5. **Sharding:** Data is distributed across ranks using `shard_buffer` with shuffling and drop_last enabled
6. **Buffer Storage:** Sharded data populates both `pi_buffer` (for training) and `all_buffer` (for tracking)

**Sources:** [oat/learners/sft.py:54-105]()

---

## Training Loop

### Main Training Loop

The `learn` method orchestrates the training process:

```mermaid
graph TB
    subgraph "Setup"
        Buffer["self.pi_buffer<br/>Sharded TrajectoryData"]
        Dataset["TrajectoryDataset(buffer)<br/>Tokenize & prepare"]
        DataLoader["DataLoader<br/>batch_size, shuffle=True"]
    end
    
    subgraph "Epoch Loop (max_epochs)"
        EpochStart["Epoch start"]
        StepBar["tqdm progress bar"]
        Metrics["loss_mean = []<br/>learn_batch_time = []"]
    end
    
    subgraph "Batch Loop (dataloader)"
        CheckSteps{"local_sgd_steps ><br/>max_sgd_steps?"}
        LearningStep["learning_step(data)<br/>Forward + backward"]
        UpdateMetrics["Append loss<br/>Update timers"]
        GradStep{"global_step %<br/>grad_acc_step?"}
        PolicyUpdate["policy_sgd_step++<br/>local_sgd_steps++"]
    end
    
    subgraph "Finalization"
        EmptyCache["torch.cuda.empty_cache()"]
        Barrier["dist.barrier()"]
        TrainInfo["Compute train_info<br/>Return metrics"]
    end
    
    Buffer --> Dataset
    Dataset --> DataLoader
    DataLoader --> EpochStart
    EpochStart --> StepBar
    StepBar --> CheckSteps
    CheckSteps -->|No| LearningStep
    CheckSteps -->|Yes| EmptyCache
    LearningStep --> UpdateMetrics
    UpdateMetrics --> GradStep
    GradStep -->|Yes| PolicyUpdate
    GradStep -->|No| CheckSteps
    PolicyUpdate --> CheckSteps
    
    EmptyCache --> Barrier
    Barrier --> TrainInfo
```

**Key Features:**
- **Multi-Epoch Training:** Iterates up to `args.max_epochs`
- **Step Limiting:** Breaks early if `local_sgd_steps > args.max_sgd_steps`
- **Gradient Accumulation:** Updates only when `global_step % grad_acc_step == 0`
- **Progress Tracking:** Uses tqdm and time tracking for learning metrics

**Sources:** [oat/learners/sft.py:112-176]()

---

## Loss Computation

### Learning Step

The `learning_step` method performs a single optimization step:

```mermaid
graph TB
    subgraph "Input Data"
        Batch["Batch from DataLoader"]
        InputIds["input_ids<br/>Token sequences"]
        AttentionMask["attention_mask<br/>Padding mask"]
        Ranges["response_token_ranges<br/>Response boundaries"]
        Weights["turn_weights<br/>(unused)"]
    end
    
    subgraph "Forward Pass"
        Device["Move to GPU"]
        Context{"activation_offloading?"}
        SaveCPU["save_on_cpu() context"]
        NoContext["nullcontext()"]
        Forward["model_forward()<br/>Compute SFT loss"]
    end
    
    subgraph "Backward Pass"
        Backward["strategy.backward(loss)"]
        OptimizerStep["strategy.optimizer_step()"]
    end
    
    subgraph "Output"
        Infos["Return {'loss': loss.detach()}"]
    end
    
    Batch --> InputIds
    Batch --> AttentionMask
    Batch --> Ranges
    Batch --> Weights
    
    InputIds --> Device
    AttentionMask --> Device
    Device --> Context
    Context -->|Yes| SaveCPU
    Context -->|No| NoContext
    SaveCPU --> Forward
    NoContext --> Forward
    
    Forward --> Backward
    Backward --> OptimizerStep
    OptimizerStep --> Infos
```

**Sources:** [oat/learners/sft.py:178-194]()

### Model Forward and Loss Calculation

The `model_forward` method computes the SFT loss with optimized implementations:

```mermaid
graph TB
    subgraph "Input Processing"
        BatchSize{"Batch size == 1?"}
        BS1Path["BS1 Path<br/>Sparse logits"]
        BSNPath["BSN Path<br/>Full sequence"]
    end
    
    subgraph "BS1 (Optimized)"
        BuildIndices["Build logits_to_keep<br/>from response_token_ranges"]
        SliceLabels["label_indices = logits_to_keep + 1"]
        SliceMask["sliced_mask = attention_mask[:, label_indices]"]
    end
    
    subgraph "BSN (General)"
        FullLogits["logits_to_keep = 0<br/>logits_indices = [:-1]"]
        FullLabels["label_indices = [1:]"]
        MaskRanges["Mask non-response tokens<br/>using response_token_ranges"]
    end
    
    subgraph "Model Inference"
        UseFused{"use_fused_lm_head?"}
        FusedPath["Forward without logits<br/>FusedLinear.forward()"]
        StandardPath["Forward with logits<br/>model(input_ids)"]
    end
    
    subgraph "Loss Computation (Fused)"
        GatherWeights["GatheredParameters<br/>(ZeRO-3 support)"]
        FusedLinear["FusedLinear<br/>Compute target_logps"]
        SumLoss1["sum_loss = (target_logps * mask).sum(-1)"]
        Normalize1{"sft_sum_loss?"}
        Divide1["sum_loss /= mask.sum(-1)"]
        MeanLoss1["sft_loss = -sum_loss.mean()"]
    end
    
    subgraph "Loss Computation (Standard)"
        GetLogps["get_batch_logps<br/>logits, labels, mask"]
        LogSoftmax["log_softmax(-1)"]
        Gather["torch.gather<br/>target_logps"]
        Average{"average_log_prob?"}
        Normalize2["/ completion_masks.sum(-1)"]
        MeanLoss2["sft_loss = -batch_logps.mean()"]
    end
    
    BatchSize -->|True| BS1Path
    BatchSize -->|False| BSNPath
    
    BS1Path --> BuildIndices
    BuildIndices --> SliceLabels
    SliceLabels --> SliceMask
    
    BSNPath --> FullLogits
    FullLogits --> FullLabels
    FullLabels --> MaskRanges
    
    SliceMask --> UseFused
    MaskRanges --> UseFused
    
    UseFused -->|True| FusedPath
    UseFused -->|False| StandardPath
    
    FusedPath --> GatherWeights
    GatherWeights --> FusedLinear
    FusedLinear --> SumLoss1
    SumLoss1 --> Normalize1
    Normalize1 -->|False| Divide1
    Normalize1 -->|True| MeanLoss1
    Divide1 --> MeanLoss1
    
    StandardPath --> GetLogps
    GetLogps --> LogSoftmax
    LogSoftmax --> Gather
    Gather --> Average
    Average -->|True| Normalize2
    Average -->|False| MeanLoss2
    Normalize2 --> MeanLoss2
```

**Optimizations:**

1. **Batch Size 1 Path:** When processing a single example, only computes logits for response tokens using `logits_to_keep`, reducing memory and computation
2. **Fused Linear:** When `use_fused_lm_head=True`, avoids materializing full logits by computing target log-probabilities directly in the LM head
3. **ZeRO-3 Support:** Uses `GatheredParameters` to handle vocabulary weight gathering under DeepSpeed ZeRO stage 3
4. **Response Masking:** Only computes loss on response tokens, masking prompt tokens to zero

**Loss Formula:**
- Standard: `loss = -mean(log P(response | prompt))` where the mean is over examples
- With `sft_sum_loss=False`: Normalizes by response length before averaging
- With `sft_sum_loss=True`: Sums token log-probs without length normalization

**Sources:** [oat/learners/sft.py:196-281]()

---

## Key Differences from Other Learners

| Aspect | SFTLearner | DAPLearner | PPOLearner |
|--------|------------|------------|------------|
| **Base Class** | `OfflineLearner` | `OfflineLearner` | `LearnerBase` |
| **Data Type** | `TrajectoryData` | `PreferenceData` | `TransitionData` |
| **Data Source** | Pre-loaded chat data | Pre-collected preferences | Online actor generation |
| **Reference Model** | Not used (`None`) | Required for KL penalty | Optional for KL penalty |
| **Critic Model** | Not used | Not used | Required for value estimation |
| **Loss Function** | Negative log-likelihood | Preference loss (DPO/IPO/etc.) | PPO clipped loss + value loss |
| **Training Mode** | Offline only | Offline only | Online learning supported |
| **Response Processing** | Token-level masking | Pairwise chosen/rejected | Single response with rewards |

**Sources:** [oat/learners/sft.py:42-52]()

---

## Configuration Parameters

### SFT-Specific Configuration

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `chat_data` | str | Path to chat dataset (HF or disk) | Required |
| `msg_key` | str | Key for messages in dataset | `"messages"` |
| `train_split` | str | Dataset split to use | `"train"` |
| `max_model_len` | int | Maximum sequence length | Model-dependent |
| `max_train` | int | Maximum training samples | All available |
| `train_batch_size_per_device` | int | Per-device batch size | - |
| `max_epochs` | int | Number of training epochs | - |
| `max_sgd_steps` | int | Maximum SGD steps | - |
| `use_fused_lm_head` | bool | Use fused linear for efficiency | `False` |
| `sft_sum_loss` | bool | Sum token losses (no normalization) | `False` |
| `activation_offloading` | bool | Save activations on CPU | `False` |

**Sources:** [oat/learners/sft.py:54-106](), [oat/learners/sft.py:178-281]()

### Model Configuration

The `LLM` model used by `SFTLearner` supports:

| Feature | Configuration |
|---------|---------------|
| **LoRA Training** | `lora_rank`, `lora_alpha`, `lora_dropout`, `target_modules` |
| **Quantization** | `load_in_4bit=True` with BitsAndBytes NF4 |
| **Flash Attention** | `use_flash_attention_2=True` |
| **Precision** | `bf16=True` or `fp16=True` |
| **Gradient Checkpointing** | `model.gradient_checkpointing_enable()` |

**Sources:** [oat/model.py:37-183]()

---

## Example Usage

### Data Format

Chat data must be in the format expected by `apply_chat_template`:

```python
{
    "messages": [
        {"role": "user", "content": "What is 2+2?"},
        {"role": "assistant", "content": "2+2 equals 4."}
    ]
}
```

### Training Command

```bash
python -m oat.experiment.main \
    --actor_model meta-llama/Llama-2-7b-chat-hf \
    --chat_data path/to/chat_dataset \
    --msg_key messages \
    --train_split train \
    --max_model_len 2048 \
    --train_batch_size_per_device 8 \
    --max_epochs 3 \
    --learning_rate 1e-5 \
    --use_fused_lm_head \
    --bf16
```

**Sources:** [oat/learners/sft.py:54-106]()

---

## Integration with Distributed Training

### DeepSpeed Strategy

The `SFTLearner` integrates with `DeepspeedStrategy` for distributed training:

```mermaid
graph LR
    subgraph "Model Preparation"
        Model["self.model (LLM)"]
        Optimizer["self.optimizer"]
        Scheduler["self.scheduler"]
        Prepare["strategy.prepare()"]
    end
    
    subgraph "Training Operations"
        Forward["model_forward()"]
        Backward["strategy.backward()"]
        OptimizerStep["strategy.optimizer_step()"]
    end
    
    subgraph "DeepSpeed Features"
        ZeRO["ZeRO Optimization<br/>Stage 0/2/3"]
        GatherParams["GatheredParameters<br/>(ZeRO-3)"]
        GradAcc["Gradient Accumulation"]
        Mixed["Mixed Precision<br/>BF16/FP16"]
    end
    
    Model --> Prepare
    Optimizer --> Prepare
    Scheduler --> Prepare
    Prepare --> Forward
    Forward --> Backward
    Backward --> OptimizerStep
    
    Prepare --> ZeRO
    Forward --> GatherParams
    OptimizerStep --> GradAcc
    OptimizerStep --> Mixed
```

**Key Integration Points:**
- Model wrapping via `strategy.prepare()` [oat/learners/sft.py:47-49]()
- ZeRO-3 parameter gathering for fused linear [oat/learners/sft.py:234-244]()
- Gradient accumulation handling [oat/learners/sft.py:152-159]()

**Sources:** [oat/learners/sft.py:47-49](), [oat/learners/sft.py:189-190](), [oat/learners/sft.py:234-244]()

---

# Page: Multi-Turn Training

# Multi-Turn Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/multi_turn_sft.sh](examples/multi_turn_sft.sh)
- [oat/algorithms/ppo_multiturn.py](oat/algorithms/ppo_multiturn.py)
- [oat/types.py](oat/types.py)
- [oat/utils/data.py](oat/utils/data.py)
- [oat/utils/lm_head.py](oat/utils/lm_head.py)

</details>



## Purpose and Scope

This page documents the multi-turn training capabilities in OAT, which enable reinforcement learning and supervised fine-tuning on conversational data with multiple user-assistant interaction rounds. Multi-turn training differs from single-turn training by treating entire conversation turns as the fundamental action unit rather than individual tokens.

For single-turn PPO training, see [Proximal Policy Optimization (PPO)](#3.1). For multi-turn supervised fine-tuning basics, see [Supervised Fine-Tuning (SFT)](#3.3). This page focuses on the specific adaptations required for multi-turn conversational training.

## Turn-Level vs Token-Level MDP

Multi-turn training in OAT redefines the Markov Decision Process (MDP) structure from token-level to turn-level:

| Aspect | Token-Level MDP | Turn-Level MDP |
|--------|----------------|----------------|
| **State** | Token sequence up to current position | Conversation history up to current turn |
| **Action** | Next token | Complete assistant response in current turn |
| **Reward** | Per-token reward (e.g., from KL penalty) | Per-turn reward (e.g., task success, dialogue quality) |
| **Episode** | Single prompt-response pair | Multi-turn conversation trajectory |
| **Value Function** | Estimates value at each token position | Estimates value at each turn |

This reformulation is implemented in [oat/algorithms/ppo_multiturn.py:15-20](), which notes:

> "The main difference here is that the MDP is not on token-level but on turn-level, which changes the state/action spaces hence the target of critic modeling."

**Turn-Level MDP Structure Diagram**

```mermaid
graph TB
    subgraph "Episode Structure"
        S0["S₀<br/>Initial State"]
        S1["S₁<br/>After Turn 1"]
        S2["S₂<br/>After Turn 2"]
        ST["Sₜ<br/>Terminal State"]
        
        S0 -->|"a₀: full response"| S1
        S1 -->|"a₁: full response"| S2
        S2 -->|"..."| ST
    end
    
    subgraph "Turn Components"
        Turn["Turn i"]
        UserMsg["User Message<br/>obs[i]"]
        AssistMsg["Assistant Response<br/>action[i]"]
        Reward["Reward<br/>r[i]"]
        Done["Done Flag<br/>done[i]"]
        
        Turn --> UserMsg
        Turn --> AssistMsg
        Turn --> Reward
        Turn --> Done
    end
    
    subgraph "Transition Data"
        PromptIDs["prompt_ids<br/>conversation up to turn i"]
        ResponseIDs["response_ids<br/>assistant response tokens"]
        ResponseLogprobs["response_logprobs<br/>log probabilities"]
        Info["info<br/>advantages, returns, values"]
    end
    
    Turn -.->|"Transition"| PromptIDs
    AssistMsg -.-> ResponseIDs
    AssistMsg -.-> ResponseLogprobs
    Reward -.-> Info
```

**Sources**: [oat/algorithms/ppo_multiturn.py:15-20](), [oat/types.py:42-68]()

## Data Types for Multi-Turn Training

### TrajectoryData

The `TrajectoryData` class represents a complete multi-turn conversation trajectory:

```python
@dataclass
class TrajectoryData:
    trajectory_ids: List[int]              # Complete tokenized conversation
    num_turns: int                          # Number of user-assistant exchanges
    response_token_ranges: List[Tuple[int]] # Start/end indices for each response
    turn_weights: List[float] = None        # Optional per-turn weights for weighted training
    messages: List[dict] = None             # Original chat messages in role/content format
    info: Metric = None                     # Additional metadata
```

Defined in [oat/types.py:99-109]().

### Transition

For multi-turn episodes, each turn is represented as a `Transition` object:

```python
@dataclass
class Transition:
    obs: str                      # User message
    action: str                   # Assistant response
    rewards: float                # Turn-level reward
    done: bool                    # Episode termination flag
    
    prompt: str                   # Full conversation context
    prompt_ids: list              # Tokenized context
    response: str                 # Assistant response text
    response_ids: list            # Tokenized response
    response_logprobs: list       # Log probabilities for response tokens
    
    response_is_truncated: bool
    action_is_formatted: bool
    loss_mask: bool = True
    info: Metric = None           # Contains advantages, returns, values for RL
```

Defined in [oat/types.py:42-68]().

**Sources**: [oat/types.py:42-109]()

## Message Processing Pipeline

Multi-turn conversations are processed from chat message format to tokenized trajectories:

**Message Processing Flow**

```mermaid
graph LR
    subgraph "Input Format"
        Messages["messages<br/>[{role, content}, ...]"]
    end
    
    subgraph "Validation"
        Validate["validate_and_process_chat_messages"]
        Check1["Check even number<br/>of messages"]
        Check2["Check role pairing<br/>user/assistant"]
        Check3["Apply chat template"]
    end
    
    subgraph "Tokenization"
        FullRender["Render full<br/>conversation"]
        TokenizeFull["Tokenize complete<br/>conversation"]
        LocateRanges["Locate response<br/>token ranges"]
    end
    
    subgraph "Output"
        ValidOutput["Validation Result"]
        Tokens["tokens: List[int]"]
        NumTurns["num_turns: int"]
        Ranges["response_ranges<br/>List[Tuple[int, int]]"]
    end
    
    Messages --> Validate
    Validate --> Check1
    Check1 --> Check2
    Check2 --> Check3
    
    Check3 --> FullRender
    FullRender --> TokenizeFull
    TokenizeFull --> LocateRanges
    
    LocateRanges --> ValidOutput
    ValidOutput --> Tokens
    ValidOutput --> NumTurns
    ValidOutput --> Ranges
```

### validate_and_process_chat_messages

This function in [oat/utils/data.py:505-559]() validates and processes chat messages:

**Validation steps:**
1. Check that the number of messages is even (user-assistant pairs)
2. Verify role pairing: `messages[2i]` must be "user" or "tool", `messages[2i+1]` must be "assistant"
3. Apply the tokenizer's chat template to render the conversation
4. Tokenize the full rendered conversation

**Locating response ranges:**
For each turn `i`, the function:
1. Renders context up to turn `i` with `add_generation_prompt=True` to get the start index
2. Renders context including turn `i`'s response to get the end index
3. Stores `(start, end)` as the token range for that assistant response

**Returns:**
- `is_valid`: bool indicating validation success
- `num_turns`: number of user-assistant exchanges
- `response_ranges`: list of `(start_idx, end_idx)` tuples for each response
- `tokens`: complete tokenized conversation

**Sources**: [oat/utils/data.py:505-559]()

## TrajectoryDataset

The `TrajectoryDataset` class processes multi-turn data for training:

```python
class TrajectoryDataset(Dataset):
    def __init__(
        self,
        buffer: List[TrajectoryData],
        tokenizer: Callable,
        strategy: DeepspeedStrategy,
        **_,
    ):
        # Validates and processes each trajectory
        # Ensures turn_weights are properly set
        # Stores processed trajectories with token ranges
```

Defined in [oat/utils/data.py:562-644]().

### Processing Steps

**Trajectory Processing Pipeline**

```mermaid
graph TB
    subgraph "Input"
        Buffer["buffer<br/>List[TrajectoryData]"]
    end
    
    subgraph "Processing"
        Loop["For each trajectory"]
        HasMessages{"Has messages<br/>field?"}
        Validate["validate_and_process_chat_messages"]
        SetFields["Set num_turns,<br/>trajectory_ids,<br/>response_token_ranges"]
        CheckWeights{"Has turn_weights?"}
        DefaultWeights["Set default weights<br/>[1.0] * num_turns"]
    end
    
    subgraph "Storage"
        Store["Store trajectory dict"]
        InputIDs["input_ids: Tensor"]
        AttMask["attention_mask: Tensor"]
        TurnWeights["turn_weights: List[float]"]
        Ranges["response_token_ranges"]
    end
    
    Buffer --> Loop
    Loop --> HasMessages
    HasMessages -->|Yes| Validate
    Validate --> SetFields
    HasMessages -->|No| SetFields
    SetFields --> CheckWeights
    CheckWeights -->|Yes| Store
    CheckWeights -->|No| DefaultWeights
    DefaultWeights --> Store
    
    Store --> InputIDs
    Store --> AttMask
    Store --> TurnWeights
    Store --> Ranges
```

### Collation

The `collate_fn` method pads trajectories to the same length:

```python
def collate_fn(self, item_list):
    input_ids = zero_pad_sequences(
        [t["input_ids"] for t in item_list],
        side="right",
        value=self.tokenizer.pad_token_id,
    )
    attention_mask = zero_pad_sequences(
        [t["attention_mask"] for t in item_list],
        side="right",
    )
    return (input_ids, attention_mask, turn_weights, response_token_ranges)
```

Implemented in [oat/utils/data.py:617-644]().

**Sources**: [oat/utils/data.py:562-644]()

## Multi-Turn PPO Components

### Class Hierarchy

```mermaid
graph TB
    subgraph "Base Classes"
        ActorBase["ActorBase"]
        PPOActor["PPOActor"]
        LearnerBase["LearnerBase"]
        PPOLearner["PPOLearner"]
        TransitionDataset["TransitionDataset"]
        FeedbackCollector["FeedbackCollector"]
    end
    
    subgraph "Multi-Turn Extensions"
        PPOMultiTurnActor["PPOMultiTurnActor"]
        PPOMultiTurnLearner["PPOMultiTurnLearner"]
        MultiTurnTransitionDataset["MultiTurnTransitionDataset"]
        MultiTurnFeedbackCollector["MultiTurnFeedbackCollector"]
    end
    
    ActorBase --> PPOActor
    PPOActor --> PPOMultiTurnActor
    
    LearnerBase --> PPOLearner
    PPOLearner --> PPOMultiTurnLearner
    
    TransitionDataset --> MultiTurnTransitionDataset
    FeedbackCollector --> MultiTurnFeedbackCollector
    
    PPOMultiTurnLearner -.uses.-> MultiTurnTransitionDataset
    PPOMultiTurnLearner -.uses.-> MultiTurnFeedbackCollector
```

**Sources**: [oat/algorithms/ppo_multiturn.py:34](), [oat/algorithms/ppo_multiturn.py:43](), [oat/algorithms/ppo_multiturn.py:75](), [oat/algorithms/ppo_multiturn.py:132](), [oat/algorithms/ppo_multiturn.py:174]()

### PPOMultiTurnActor

The `PPOMultiTurnActor` class is designed for environment-based multi-turn interaction:

```python
class PPOMultiTurnActor(PPOActor):
    @abc.abstractmethod
    def collect_experience(
        self,
    ) -> Tuple[Sequence[Sequence[Transition]], Dict[str, Any]]:
        """Collect experience by interacting with the environment."""
    
    def step(self, prompts=None, formatted_prompts=None, references=None):
        # Ignores provided parameters - generates prompts from environment
        finished_episodes, collection_info = self.collect_experience()
        # Returns serialized episodes
```

Defined in [oat/algorithms/ppo_multiturn.py:132-172]().

**Key characteristics:**
- Abstract `collect_experience()` method must be implemented by subclasses
- Assumes an interactive environment rather than a static prompt dataset
- Returns episodes as sequences of `Transition` objects
- Computes episode-level metrics: mean episode length, return, success rate

**Sources**: [oat/algorithms/ppo_multiturn.py:132-172]()

### PPOMultiTurnLearner

The `PPOMultiTurnLearner` extends `PPOLearner` with turn-level learning:

```python
class PPOMultiTurnLearner(PPOLearner):
    def _init(self, args: PPOArgs, actors: List[ActorBase]) -> None:
        super()._init(args, actors)
        self.dataset_builder = MultiTurnTransitionDataset
        self.collector = MultiTurnFeedbackCollector(...)
        # Requires specific configuration
        assert args.train_batch_size_per_device == 1
        assert args.num_gpus_per_actor == 1
```

Defined in [oat/algorithms/ppo_multiturn.py:174-186]().

**Configuration requirements:**
- `train_batch_size_per_device` must be 1
- `num_gpus_per_actor` must be 1

These constraints simplify the implementation by processing one episode at a time.

**Sources**: [oat/algorithms/ppo_multiturn.py:174-186]()

### Turn-Level Advantage Computation

The `compute_advantages` method implements Generalized Advantage Estimation (GAE) at the turn level:

```python
def compute_advantages(
    self,
    rewards: np.ndarray,      # [T] rewards per turn
    values: np.ndarray,       # [T+1] values including bootstrap
    dones: np.ndarray,        # [T] done flags
    gamma: float,             # discount factor
    lam: float,               # GAE lambda
):
    T = len(rewards)
    advantages = np.zeros(T, dtype=np.float32)
    gae = 0.0
    
    # REINFORCE mode if no critic
    if self.critic is None:
        values = np.zeros(T + 1, dtype=np.float32)
        lam = 1.0
    
    # Backward GAE computation
    for t in reversed(range(T)):
        delta = rewards[t] + gamma * values[t + 1] * (1 - dones[t]) - values[t]
        gae = delta + gamma * lam * (1 - dones[t]) * gae
        advantages[t] = gae
    
    returns = advantages + values[:-1]
    return advantages, returns
```

Defined in [oat/algorithms/ppo_multiturn.py:187-226]().

**Algorithm:**
1. If `self.critic` is `None`, falls back to REINFORCE (values = 0, lam = 1.0)
2. Computes temporal difference: `δₜ = rₜ + γVₜ₊₁(1 - doneₜ) - Vₜ`
3. Accumulates GAE: `Aₜ = δₜ + γλ(1 - doneₜ)Aₜ₊₁`
4. Computes returns: `Gₜ = Aₜ + Vₜ`

**Sources**: [oat/algorithms/ppo_multiturn.py:187-226]()

### Processing Feedback Data

The `process_feedback_data` method converts collected episodes into training samples:

**Feedback Processing Flow**

```mermaid
graph TB
    subgraph "Input"
        Episodes["data_list<br/>Sequence[Sequence[Transition]]"]
    end
    
    subgraph "Value Estimation"
        StateIDs["Extract prompt_ids<br/>for each turn"]
        CriticForward["Forward critic<br/>on each state"]
        Values["Collect turn values"]
    end
    
    subgraph "Advantage Computation"
        ExtractRewards["Extract rewards<br/>and done flags"]
        ComputeGAE["compute_advantages<br/>GAE or REINFORCE"]
        AdvReturns["advantages, returns"]
    end
    
    subgraph "Data Augmentation"
        UpdateInfo["Update transition.info<br/>with advantages,<br/>returns, values"]
        Flatten["Flatten episodes<br/>to transitions"]
    end
    
    subgraph "Buffering"
        Subsample{"len > batch_size?"}
        SubsampleOp["Randomly subsample<br/>transitions"]
        AddBuffer["Add to pi_buffer<br/>and all_buffer"]
    end
    
    Episodes --> StateIDs
    StateIDs --> CriticForward
    CriticForward --> Values
    
    Episodes --> ExtractRewards
    Values --> ComputeGAE
    ExtractRewards --> ComputeGAE
    ComputeGAE --> AdvReturns
    
    AdvReturns --> UpdateInfo
    UpdateInfo --> Flatten
    
    Flatten --> Subsample
    Subsample -->|Yes| SubsampleOp
    Subsample -->|No| AddBuffer
    SubsampleOp --> AddBuffer
```

Implemented in [oat/algorithms/ppo_multiturn.py:228-295]().

**Processing steps:**

1. **Value estimation**: For each turn in each episode, forward the critic on the state (conversation history up to that turn) to get turn-level value estimates

2. **Advantage computation**: Call `compute_advantages()` with per-turn rewards, values, and done flags

3. **Information update**: Store advantages, returns, and values in each `Transition.info`

4. **Flattening**: Convert episode structure to a flat list of transitions

5. **Subsampling**: If the total number of transitions exceeds `rollout_batch_size_per_device`, randomly subsample to fit

6. **Buffering**: Add transitions to `pi_buffer` and optionally `all_buffer`

**Sources**: [oat/algorithms/ppo_multiturn.py:228-295]()

### MultiTurnTransitionDataset

Extends `TransitionDataset` to include advantage and return information:

```python
class MultiTurnTransitionDataset(TransitionDataset):
    def __init__(self, buffer: List[TransitionData], ...):
        super().__init__(buffer, ...)
        
        # Add computed quantities for each transition
        for i in range(len(buffer)):
            self.transitions[i]["advantages"] = buffer[i].info["advantages"]
            self.transitions[i]["returns"] = buffer[i].info["returns"]
            self.transitions[i]["values"] = buffer[i].info["values"]
    
    def collate_fn(self, item_list):
        batch = super().collate_fn(item_list)
        batch.update({
            "advantages": [t["advantages"] for t in item_list],
            "returns": [t["returns"] for t in item_list],
            "values": [t["values"] for t in item_list],
        })
        return batch
```

Defined in [oat/algorithms/ppo_multiturn.py:43-72]().

**Sources**: [oat/algorithms/ppo_multiturn.py:43-72]()

### Learning Step Modifications

The `learning_step` method in `PPOMultiTurnLearner` differs from standard PPO in how it handles the critic:

**Critic forward pass:**
```python
# For turn-level value estimation
value_pred = self.critic(
    input_ids=mb_state_ids,        # State = conversation up to turn
    attention_mask=torch.ones_like(mb_state_ids),
)[:, 0]  # Take first token's prediction as turn value
```

The critic predicts a single value for the entire turn by evaluating the state (conversation history), rather than per-token values. This is shown in [oat/algorithms/ppo_multiturn.py:555-558]().

**Sources**: [oat/algorithms/ppo_multiturn.py:297-623]()

### MultiTurnFeedbackCollector

Collects episode-based feedback:

```python
class MultiTurnFeedbackCollector(FeedbackCollector):
    def collect_feedback(self, prompts, formatted_prompts, refs, same_actor_group):
        # Invoke actor.step() to collect episodes
        handle = actor.step(prompts, formatted_prompts, refs)
        feedback_data: Sequence[Sequence[Transition]] = self.ipc_client.deserialize_ipc(handle)
        return feedback_data, metrics
    
    def get_metrics(self, actor_time, feedback_data):
        # Compute episode-level and transition-level metrics
        metric = {
            "actor/num_transitions": len(tree.flatten(feedback_data)),
            "actor/response_tok_len": mean([len(t.response_ids) for episode in feedback_data for t in episode]),
            "actor/avg_reward": mean([t.rewards for episode in feedback_data for t in episode]),
            ...
        }
```

Defined in [oat/algorithms/ppo_multiturn.py:75-129]().

**Sources**: [oat/algorithms/ppo_multiturn.py:75-129]()

## Multi-Turn Supervised Fine-Tuning

Multi-turn SFT uses the `TrajectoryDataset` to train on conversational data. The training process is handled by `SFTLearner` (see [Supervised Fine-Tuning (SFT)](#3.3)) with trajectory data.

### Example Configuration

The example script [examples/multi_turn_sft.sh]() demonstrates multi-turn SFT:

```bash
# Input format: messages field with role/content pairs
# [
#   {"role": "user", "content": "user's prompt"},
#   {"role": "assistant", "content": "llm output"},
#   ...
# ]

deepspeed --module oat.experiment.run_offline \
    --algo SFT \
    --chat_data robinsmits/ChatAlpaca-20K \
    --msg_key messages \
    --train_batch_size 128 \
    --train_batch_size_per_device 4 \
    --num_prompt_epoch 2 \
    --max_model_len 4096 \
    ...
```

**Key parameters:**
- `--algo SFT`: Use supervised fine-tuning algorithm
- `--chat_data`: Dataset containing multi-turn conversations
- `--msg_key`: Field name containing the messages list (default: "messages")
- `--max_model_len`: Maximum sequence length for multi-turn conversations

**Data format requirements:**
- Each example must have a field (specified by `msg_key`) containing a list of message dictionaries
- Each message must have `"role"` and `"content"` fields
- Roles must alternate between "user"/"tool" and "assistant"
- Must have an even number of messages (complete user-assistant pairs)

**Sources**: [examples/multi_turn_sft.sh:1-58]()

## Training Configuration

### Memory Considerations

Multi-turn training processes longer sequences than single-turn training. Key memory optimization strategies:

| Configuration | Recommendation | Reason |
|---------------|----------------|--------|
| `gradient_checkpointing` | Enable | Reduces activation memory for long sequences |
| `max_model_len` | Set based on longest conversation | Prevents OOM but affects which data can be used |
| `train_batch_size_per_device` | Keep small (1-4) | Long sequences require more memory per sample |
| `zero_stage` | Use ZeRO stage 2 or 3 | Distributes model parameters and gradients |
| `use_fused_lm_head` | Optional | Can reduce memory for very long sequences |

### Batch Size Constraints

For `PPOMultiTurnLearner`:
- `train_batch_size_per_device` must be 1
- `num_gpus_per_actor` must be 1

These constraints are enforced in [oat/algorithms/ppo_multiturn.py:183-185]().

For multi-turn SFT, these constraints do not apply and batch sizes can be configured normally.

**Sources**: [oat/algorithms/ppo_multiturn.py:183-185](), [examples/multi_turn_sft.sh:23-58]()

## Summary

Multi-turn training in OAT enables conversational RL and SFT through:

1. **Turn-level MDP formulation**: Actions are complete responses rather than individual tokens
2. **TrajectoryData and TrajectoryDataset**: Handle multi-turn conversations with proper tokenization and response range tracking
3. **PPOMultiTurnActor/Learner**: Extend base PPO components for episode-based collection and turn-level advantage computation
4. **Message validation**: Ensures chat format consistency and locates response boundaries
5. **Turn-level value estimation**: Critic predicts values for conversation states rather than token positions

This architecture enables training on complex multi-turn dialogues while maintaining the theoretical foundations of PPO and SFT algorithms.

**Sources**: [oat/algorithms/ppo_multiturn.py:1-624](), [oat/utils/data.py:505-644](), [oat/types.py:42-109](), [examples/multi_turn_sft.sh:1-58]()

---

# Page: Exploration Algorithms

# Exploration Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [oat/args.py](oat/args.py)
- [pyproject.toml](pyproject.toml)

</details>



This document covers the exploration algorithms implemented in the OAT framework, which are designed for active learning and improving sample efficiency in alignment. Exploration algorithms help select the most informative samples for obtaining feedback, reducing the amount of human feedback needed while maximizing learning effectiveness. For information about the learning algorithms that use this feedback, see [Learning Algorithms](#2).

## Overview

Exploration algorithms in OAT provide strategies for selecting which examples to query an oracle for feedback. These algorithms balance the exploration-exploitation trade-off by identifying examples where:

1. The model is uncertain about the preferred response
2. The feedback would be most informative for learning
3. The model can sometimes generate its own synthetic training data

The exploration mechanisms work alongside preference-based learning algorithms to actively select training examples rather than passively consuming randomly selected data.

```mermaid
graph TD
    subgraph "Exploration System"
        EXP["ExplorerBase"]
        E["Explorer"]
        MBE["ModelBasedExplorer"]
        
        EXP --> E
        E --> MBE
    end
    
    subgraph "Algorithms Using Exploration"
        XPO["XPO"]
        APL["APL"]
        SEA["SEA"]
    end
    
    subgraph "Key Methods"
        SELECT["select()"]
        BEST["best_of_n()"]
        COMPARE["compare()"]
    end
    
    XPO --> E
    APL --> E
    SEA --> MBE
    
    E --> SELECT
    E --> BEST
    E --> COMPARE
```

Sources: [oat/exploration.py:42-85]()

## Explorer Base Classes

The exploration system is built on a hierarchy of explorer classes that provide the foundation for specialized algorithms.

### ExplorerBase

`ExplorerBase` is an abstract base class defining the interface for all explorers:

- `best_of_n()`: Selects the best response from N candidates using a reward model
- `select()`: Selects pairs of responses for comparison (dueling bandits approach)
- `compare()`: Compares candidate responses using the reward model

### Explorer

The concrete `Explorer` class provides implementation for the base methods:

1. **Feature Extraction**: Extracts features from prompt-response pairs using a reward model backbone
2. **Dueling Selection**: Selects pairs of responses that maximize the information gain
3. **Best-of-N Selection**: Identifies the highest-scoring response according to the reward model

### ModelBasedExplorer

`ModelBasedExplorer` extends `Explorer` with the ability to synthesize its own training data:

1. After a burn-in period (`burn_in_period`), it begins to trust its own predictions
2. It can replace some oracle queries with model-generated synthetic preferences
3. It uses uncertainty estimation to determine when to trust its own predictions
4. The ratio of synthetic data is controlled by `max_model_data_ratio`

```mermaid
classDiagram
    class ExplorerBase {
        <<abstract>>
        +best_of_n(prompts, candidates) List[str]
        +select(prompts, candidates) ExplorationResults
        +compare(candidate_features) torch.Tensor
    }
    
    class Explorer {
        -reward_model: RewardModel
        -backbone: RMBackbone
        +_get_features(prompts, candidates) torch.Tensor
        +_inner_select(prompts, candidates) Tuple
    }
    
    class ModelBasedExplorer {
        -burn_in_period: int
        -max_model_data_ratio: float
        -model_data_selector: Callable
        +_random_select(candidates, rewards, ...) Tuple
    }
    
    class ExplorationResults {
        +dueling_candidates: Dict[int, List[str]]
        +candidate_features: torch.Tensor
        +init_clash: List[bool]
        +is_model_data: List[bool]
        +all_rewards: torch.Tensor
        +info: Metric
    }
    
    ExplorerBase <|-- Explorer
    Explorer <|-- ModelBasedExplorer
    Explorer ..> ExplorationResults
```

Sources: [oat/exploration.py:32-40](), [oat/exploration.py:87-266](), [oat/exploration.py:268-407]()

## APL (Active Preference Learning)

Active Preference Learning (APL) is an algorithm that uses LLMs as their own reward models to guide the selection of examples for preference feedback. APL has a more complex actor-learner interface than standard preference learning:

1. The actor generates responses and estimates entropy
2. The learner computes implicit reward margins
3. The actor queries the oracle for feedback

### APL Components

APL implements two main components:

1. **APLActor**: Extends `PreferenceActor` with methods for entropy filtering and oracle querying
2. **APLLearner**: Extends `DAPLearner` with a modified run loop for APL's unique workflow

```mermaid
sequenceDiagram
    participant APLActor
    participant APLLearner
    participant Oracle
    
    APLActor ->> APLActor: generate_and_entropy_filter(prompts)
    Note over APLActor: Generate responses and calculate entropy
    APLActor ->> APLLearner: Send outputs and entropy-filtered indices
    
    APLLearner ->> APLLearner: implicit_reward_filtering()
    Note over APLLearner: Calculate implicit rewards and select response pairs
    APLLearner ->> APLActor: Send prompts and selected candidate pairs
    
    APLActor ->> Oracle: query_oracle(prompts, candidates)
    Oracle ->> APLActor: Return preference feedback
    APLActor ->> APLLearner: Send PreferenceData
    
    APLLearner ->> APLLearner: process_preference_data()
    APLLearner ->> APLLearner: learning_step()
```

Sources: [oat/algorithms/apl.py:15-21](), [oat/algorithms/apl.py:54-149](), [oat/algorithms/apl.py:152-269]()

### APL Workflow

The APL algorithm follows this process:

1. **Response Generation**: The actor generates multiple responses for each prompt
2. **Entropy Filtering** (optional): Responses are filtered based on predictive entropy
3. **Implicit Reward Calculation**: The learner calculates reward margins between responses
4. **Pair Selection**: Selects the response pairs with the largest reward margin
5. **Oracle Querying**: The actor obtains feedback on the selected pairs
6. **Learning**: The learner updates the model based on the preference feedback

Sources: [oat/algorithms/apl.py:153-267]()

### APL Arguments

APL provides additional configuration through the `APLArgs` class:

| Argument | Description |
|----------|-------------|
| `apl_pref_certainty_only` | If True, uses only preference certainty without entropy filtering |

Sources: [oat/algorithms/apl.py:45-51]()

## Implicit Reward Mechanisms

Implicit rewards are a key component of exploration algorithms, especially in APL, where they guide the selection of informative examples.

### Implicit Reward Calculation

Implicit rewards are calculated as the difference between the policy model's log probabilities and the reference model's log probabilities:

```
implicit_rewards = logprobs_policy - logprobs_reference
```

This represents how much the current policy differs from the reference policy in its evaluation of responses.

### Filtering Methods

APL implements two types of implicit reward filtering:

1. **Response Pair Filtering** (`implicit_reward_filtering_response_only`):
   - Calculates reward margins between all pairs of responses for a prompt
   - Selects the pair with the largest absolute margin
   - Used when `apl_pref_certainty_only` is False

2. **Triplet Filtering** (`implicit_reward_filtering_triplet`):
   - Selects prompts and response pairs together based on reward margins
   - Keeps the top `num_keep` prompts with the largest margins
   - Used when `apl_pref_certainty_only` is True

```mermaid
graph TD
    subgraph "Implicit Reward Filtering"
        A["Calculate Implicit Rewards"]
        B["Calculate Reward Margins"]
        C["Select Based on Margins"]
        
        A --> B
        B --> C
        
        subgraph "Response Pairs"
            RP1["Find max margin between responses"]
            RP2["Select pair with largest margin"]
        end
        
        subgraph "Triplet Selection"
            T1["Score each prompt-responses triplet"]
            T2["Keep top K triplets"]
        end
        
        C --> RP1
        C --> T1
        RP1 --> RP2
        T1 --> T2
    end
```

Sources: [oat/algorithms/apl.py:271-333](), [oat/algorithms/apl.py:336-400]()

## Model-Based Exploration

Model-based exploration enhances sample efficiency by allowing the model to generate its own synthetic training data when it's confident in its predictions.

### Confidence-Based Selection

`ModelBasedExplorer` decides when to use synthetic data based on:

1. **Burn-in Period**: A minimum number of real feedback samples needed before using synthetic data
2. **Uncertainty Estimation**: Measures of the model's uncertainty about its predictions
3. **Selection Strategy**: Methods for selecting which examples to synthesize

### Data Synthesis Process

When synthesizing training data:

1. The explorer selects prompts and response pairs based on the selection strategy
2. It predicts which response would be preferred using the reward model
3. It replaces some percentage of oracle queries with these synthetic preferences
4. It tracks metrics about synthetic vs. oracle data to monitor quality

The maximum ratio of synthetic data is controlled by the `max_model_data_ratio` parameter.

```mermaid
flowchart TD
    START["Start Selection"]
    BURN["Check Burn-in Period"]
    
    UCT["Calculate Uncertainty"]
    SELECT["Apply Selection Strategy"]
    
    ORACLE["Send to Oracle"]
    SYNTH["Generate Synthetic Data"]
    
    MERGE["Merge Data"]
    END["Return Results"]
    
    START --> BURN
    BURN -->|"Period Completed"| UCT
    BURN -->|"Period Not Completed"| ORACLE
    
    UCT --> SELECT
    SELECT -->|"Low Uncertainty"| SYNTH
    SELECT -->|"High Uncertainty"| ORACLE
    
    ORACLE --> MERGE
    SYNTH --> MERGE
    
    MERGE --> END
```

Sources: [oat/exploration.py:268-278](), [oat/exploration.py:318-407]()

## Exploration Metrics

Both `Explorer` and `ModelBasedExplorer` track various metrics to evaluate the quality of exploration:

### Basic Explorer Metrics

| Metric | Description |
|--------|-------------|
| `agreed_best_resp_std` | Standard deviation of rewards for responses where models agree |
| `not_agreed_best_resp_std` | Standard deviation of rewards for responses where models disagree |
| `init_clash_ratio` | Ratio of examples where both selection methods pick the same response |

### Model-Based Explorer Metrics

| Metric | Description |
|--------|-------------|
| `model_chosen_rewards` | Average reward of model-chosen responses |
| `model_rejected_rewards` | Average reward of model-rejected responses |
| `model_pred_prob_mean` | Mean predicted probability of correct preference |
| `sel_pair_ep_uct_mean` | Mean epistemic uncertainty of selected pairs |
| `all_ep_uct_mean` | Overall mean epistemic uncertainty |
| `model_data_ratio` | Ratio of synthetic to oracle data |

Sources: [oat/exploration.py:217-229](), [oat/exploration.py:374-391]()

## Integration with Learning Algorithms

The exploration algorithms integrate with various learning algorithms in OAT:

```mermaid
graph TD
    subgraph "Exploration"
        E["Explorer"]
        MBE["ModelBasedExplorer"]
    end
    
    subgraph "APL Algorithm"
        APLA["APLActor"]
        APLL["APLLearner"]
    end
    
    subgraph "Learning Algorithms"
        XPO["XPOLearner"]
        DPO["DPOLearner"]
        PPO["PPOLearner"]
    end
    
    APLA -->|"Uses"| E
    XPO -->|"Uses"| E
    SEA["SEA"] -->|"Uses"| MBE
    
    E -->|"Feeds data to"| DPO
    MBE -->|"Feeds data to"| DPO
    APLL -->|"Extends"| DPO
```

Sources: [oat/algorithms/apl.py:152-269]()

## Conclusion

OAT's exploration algorithms provide a sophisticated way to select the most informative examples for alignment, significantly improving sample efficiency compared to random selection. The framework allows for various strategies, from simple reward-based selection (Explorer) to complex active learning with LLM-based rewards (APL) and model-based synthetic data generation (ModelBasedExplorer).

These exploration algorithms work hand-in-hand with the learning algorithms covered in [Direct Alignment from Preferences (DAP)](#2.1) and [Proximal Policy Optimization (PPO)](#2.2) to create a complete active learning system for LLM alignment.

---

# Page: Training Infrastructure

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

# Page: Distributed Training with DeepSpeed

# Distributed Training with DeepSpeed

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oat/collectors/asynchronous.py](oat/collectors/asynchronous.py)
- [oat/collectors/base.py](oat/collectors/base.py)
- [oat/oracles/countdown.py](oat/oracles/countdown.py)
- [oat/utils/deepspeed.py](oat/utils/deepspeed.py)
- [oat/utils/distributed.py](oat/utils/distributed.py)

</details>



OAT uses the `DeepspeedStrategy` class ([oat/utils/deepspeed.py:214-753]()) to manage distributed training across multiple GPUs. This strategy wraps DeepSpeed's distributed training capabilities, including ZeRO optimization, gradient accumulation, mixed precision training, and model checkpointing. The `DeepspeedStrategy` integrates with the Actor-Learner architecture to enable efficient weight synchronization and data collection.

For information about specific learning algorithms that use this infrastructure, see [Learning Algorithms](#3). For the overall program topology that orchestrates actors and learners, see [Program Orchestration with Launchpad](#4.4).

## DeepspeedStrategy Overview

The `DeepspeedStrategy` class provides the core distributed training infrastructure used by all learner implementations. It initializes the distributed backend via `deepspeed.init_distributed()` ([oat/utils/deepspeed.py:261]()), wraps models and optimizers with DeepSpeed engines, and handles gradient operations, checkpointing, and collective communication.

**Key Responsibilities of DeepspeedStrategy:**

| Method | Purpose | Code Reference |
|--------|---------|----------------|
| `setup_distributed()` | Initialize distributed backend, set random seeds | [oat/utils/deepspeed.py:253-265]() |
| `create_optimizer()` | Create `FusedAdam` or `DeepSpeedCPUAdam` optimizer | [oat/utils/deepspeed.py:267-274]() |
| `prepare()` | Wrap models/optimizers with DeepSpeed engines | [oat/utils/deepspeed.py:348-363]() |
| `backward()` | Compute gradients via `model.backward()` | [oat/utils/deepspeed.py:276-281]() |
| `optimizer_step()` | Update weights via `model.step()` | [oat/utils/deepspeed.py:283-293]() |
| `setup_dataloader()` | Create `DataLoader` with `DistributedSampler` | [oat/utils/deepspeed.py:310-338]() |
| `all_reduce()` | Aggregate metrics across ranks | [oat/utils/deepspeed.py:577-600]() |
| `save_model()` | Save model weights with ZeRO-aware parameter gathering | [oat/utils/deepspeed.py:468-575]() |
| `save_ckpt()` | Save DeepSpeed checkpoint with optimizer states | [oat/utils/deepspeed.py:684-729]() |

**DeepspeedStrategy Initialization**

The strategy is created via `get_strategy()` ([oat/utils/deepspeed.py:49-63]()), which configures:
- Training batch size and micro-batch size per device
- ZeRO stage (0, 2, or 3)
- Mixed precision mode (`bf16` or `fp16`)
- Gradient clipping (`max_norm`)
- Optimizer offloading settings

Sources: [oat/utils/deepspeed.py:49-63](), [oat/utils/deepspeed.py:214-246]()

## Model and Optimizer Preparation

The `prepare()` method ([oat/utils/deepspeed.py:348-363]()) wraps models and optimizers with DeepSpeed engines. It distinguishes between training and evaluation models:

**Diagram: Model Preparation Flow**

```mermaid
flowchart TD
    prepare["prepare(*models_or_model_optim_pairs)"]
    prepare --> check{"Is tuple?"}
    
    check -->|"Yes: (model, optim, scheduler)"| train["_ds_init_train_model()"]
    check -->|"No: model only"| eval["_ds_init_eval_model()"]
    
    train --> get_train_config["get_ds_train_config()"]
    get_train_config --> train_ds_config["get_train_ds_config(offload, stage, bf16, ...)"]
    train_ds_config --> init_train["deepspeed.initialize()"]
    
    eval --> get_eval_config["get_ds_eval_config()"]
    get_eval_config --> eval_ds_config["get_eval_ds_config(offload, stage, bf16, ...)"]
    eval_ds_config --> init_eval["deepspeed.initialize()"]
    
    init_train --> engine["DeepSpeed Engine"]
    init_eval --> engine
```

**Training Model Initialization** ([oat/utils/deepspeed.py:365-382]()):
1. Creates training config via `get_train_ds_config()` with ZeRO settings
2. Calls `deepspeed.initialize()` with model, optimizer, and scheduler
3. Returns wrapped engine, optimizer, and scheduler

**Evaluation Model Initialization** ([oat/utils/deepspeed.py:403-417]()):
1. Creates evaluation config via `get_eval_ds_config()` (typically ZeRO stage 0 or 3)
2. Calls `deepspeed.initialize()` with model only (no optimizer)
3. Returns wrapped engine for inference

Sources: [oat/utils/deepspeed.py:348-430]()

## ZeRO Optimization Configuration

The `get_train_ds_config()` function ([oat/utils/deepspeed.py:66-127]()) generates DeepSpeed configuration dictionaries with ZeRO optimization settings.

**ZeRO Stages and Memory Partitioning:**

| Stage | Partitioned State | Memory Reduction | Use Case |
|-------|------------------|------------------|----------|
| **0** | None | None | Single GPU or small models |
| **2** | Optimizer states + Gradients | ~2x per GPU | Default for multi-GPU |
| **3** | Optimizer + Gradients + Parameters | ~3x per GPU | Very large models |

**Key ZeRO Configuration Parameters** ([oat/utils/deepspeed.py:81-103]()):

```python
"zero_optimization": {
    "stage": stage,  # 0, 2, or 3
    "offload_param": {"device": "cpu" if offload else "none"},
    "offload_optimizer": {"device": "cpu" if adam_offload else "none"},
    "sub_group_size": "auto",
    "stage3_max_live_parameters": "auto",
    "zero_hpz_partition_size": zpg,  # ZeRO++ partition size
    "overlap_comm": overlap_comm,  # Overlap communication with computation
}
```

**Additional Training Optimizations:**

- **Gradient Accumulation Dtype** ([oat/utils/deepspeed.py:117]()): Controls precision for gradient accumulation (e.g., `"fp32"`)
- **Mixed Precision**: `bf16` or `fp16` for forward/backward passes ([oat/utils/deepspeed.py:108-113]())
- **Gradient Clipping**: Applied via `max_norm` parameter ([oat/utils/deepspeed.py:114]())
- **CPU Offloading**: Reduces GPU memory by moving parameters/optimizer states to CPU ([oat/utils/deepspeed.py:83-87]())

**ZeRO++ Features** ([oat/utils/deepspeed.py:95-97]()):
- `zero_hpz_partition_size`: Hierarchical partitioning for better scaling
- `zero_quantized_weights`: Optional weight quantization
- `zero_quantized_gradients`: Optional gradient quantization

Sources: [oat/utils/deepspeed.py:66-127](), [oat/utils/deepspeed.py:384-401]()

## Gradient Operations and Training Steps

**Backward Pass** ([oat/utils/deepspeed.py:276-281]()):

The `backward()` method computes gradients by calling `model.backward(loss)` on the DeepSpeed engine. DeepSpeed automatically handles gradient scaling for mixed precision and gradient partitioning for ZeRO stage 2/3.

**Optimizer Step** ([oat/utils/deepspeed.py:283-293]()):

The `optimizer_step()` method calls `model.step()` on the DeepSpeed engine, which:
1. Performs gradient clipping (according to `max_norm`)
2. Updates model parameters
3. Updates learning rate scheduler
4. Handles gradient accumulation across micro-batches

**Gradient Norm Computation** ([oat/utils/deepspeed.py:295-308]()):

```python
def get_gradient_norm(self, model, **_):
    grad_norm = torch.tensor(0.0)
    for p in model.module.parameters():
        grad = safe_get_full_grad(p)  # ZeRO-aware gradient gathering
        if grad is not None:
            grad_norm += grad.norm(2).cpu() ** 2
    return grad_norm.sqrt()
```

The method uses `safe_get_full_grad()` from DeepSpeed to gather gradients in a ZeRO-aware manner, especially important for stage 3 where gradients are partitioned.

**Gradient Accumulation Steps** ([oat/utils/deepspeed.py:263-265]()):

```python
self.grad_acc_step = (
    self.train_batch_size // self.train_batch_size_per_device // self.world_size
)
```

DeepSpeed automatically accumulates gradients over `grad_acc_step` micro-batches before applying weight updates.

Sources: [oat/utils/deepspeed.py:276-308](), [oat/utils/deepspeed.py:253-265]()

## Distributed Data Loading

The `setup_dataloader()` method ([oat/utils/deepspeed.py:310-338]()) creates a PyTorch `DataLoader` with `DistributedSampler` to partition data across ranks:

**Diagram: Distributed DataLoader Setup**

```mermaid
flowchart TD
    setup["setup_dataloader(replay_buffer, batch_size, ...)"]
    setup --> sampler_check{"Custom sampler?"}
    
    sampler_check -->|"No"| create_sampler["DistributedSampler(replay_buffer, num_replicas=world_size, rank=rank)"]
    sampler_check -->|"Yes"| use_custom["Use provided sampler"]
    
    create_sampler --> dataloader["DataLoader(replay_buffer, batch_size, sampler, collate_fn, ...)"]
    use_custom --> dataloader
```

**DistributedSampler Configuration** ([oat/utils/deepspeed.py:322-329]()):

```python
sampler = DistributedSampler(
    replay_buffer,
    num_replicas=dist.get_world_size(),
    rank=dist.get_rank(),
    shuffle=shuffle,
    seed=self.seed,
    drop_last=drop_last,
)
```

The sampler ensures:
- Each rank receives non-overlapping data shards
- Deterministic shuffling with the same seed across ranks
- Proper handling of incomplete batches via `drop_last`

**Usage in Learners:**
Learners call `strategy.setup_dataloader()` in their `learning_step()` methods to create data loaders for training batches. For example, in `DAPLearner` and `PPOLearner`, this is used to iterate over `pi_buffer` or `all_buffer` datasets.

Sources: [oat/utils/deepspeed.py:310-338]()

## Process Groups and Communication

DeepSpeed initializes the default process group via `deepspeed.init_distributed()` ([oat/utils/deepspeed.py:261]()), which all learner ranks join for ZeRO communication.

**Custom Process Group Initialization** ([oat/utils/distributed.py:59-120]()):

The `init_process_group()` function creates custom process groups for specialized communication patterns:

```python
def init_process_group(
    backend="nccl",
    init_method=None,
    world_size=-1,
    rank=-1,
    store=None,
    group_name=None,
):
    # Create custom process group with unique name
    # Used for model weight broadcasting to actors
    ...
    return pg
```

**Actor-Learner Weight Synchronization:**

Actors use `WorkerWrap.update_weight()` ([oat/utils/distributed.py:157-177]()) to receive broadcasted weights:

```mermaid
sequenceDiagram
    participant L as "Learner (rank 0)"
    participant G as "model_update_group"
    participant A as "Actor vLLM Worker"
    
    L->>L: "Gather weights from ZeRO shards"
    L->>G: "torch.distributed.broadcast(weight, src=0)"
    G->>A: "Broadcast weight tensor"
    A->>A: "model.load_weights([(name, weight)])"
```

The `update_weight()` method:
1. Creates an empty tensor of the correct shape and dtype
2. Broadcasts the tensor from learner rank 0
3. Loads the weight into the vLLM model via `model_runner.model.load_weights()`

**Collective Communication Operations:**

The `DeepspeedStrategy` provides collective operations used by learners:

| Operation | Method | Purpose | Code Reference |
|-----------|--------|---------|----------------|
| All-reduce | `all_reduce(data, op)` | Aggregate metrics (mean/sum/max) | [oat/utils/deepspeed.py:577-600]() |
| All-gather | `all_gather(data)` | Collect data from all ranks | [oat/utils/deepspeed.py:602-618]() |
| Gather | `gather(data)` | Collect data to rank 0 | [oat/utils/deepspeed.py:620-638]() |
| Broadcast | `broadcast(data)` | Send data from rank 0 to all | [oat/utils/deepspeed.py:640-657]() |

These operations support both tensors and nested dictionaries, automatically handling CPU/GPU transfers.

Sources: [oat/utils/deepspeed.py:253-265](), [oat/utils/deepspeed.py:577-657](), [oat/utils/distributed.py:59-177]()

## Optimizer Configuration

The `create_optimizer()` method ([oat/utils/deepspeed.py:267-274]()) creates optimizers with parameter grouping and optional CPU offloading.

**Diagram: Optimizer Creation Flow**

```mermaid
flowchart TD
    create["create_optimizer(model, weight_decay, lr, ...)"]
    create --> unwrap["Unwrap LLM wrapper if present"]
    unwrap --> grouped["get_optimizer_grouped_parameters(model, weight_decay)"]
    
    grouped --> group_decay["Group 1: Parameters with weight decay"]
    grouped --> group_no_decay["Group 2: bias, LayerNorm (no decay)"]
    
    group_decay --> check{"adam_offload?"}
    group_no_decay --> check
    
    check -->|"True"| cpu_adam["DeepSpeedCPUAdam(params, lr, ...)"]
    check -->|"False"| fused_adam["FusedAdam(params, lr, ...)"]
```

**Parameter Grouping** ([oat/utils/deepspeed.py:174-203]()):

The `get_optimizer_grouped_parameters()` function separates parameters into two groups:

1. **Weight Decay Group**: All parameters except bias and normalization layers
2. **No Decay Group**: Bias terms and layer normalization parameters (e.g., `"bias"`, `"layer_norm.weight"`, `"layernorm.weight"`, `"norm.weight"`, `"ln_f.weight"`)

This prevents regularization from being applied to bias and normalization layers, which is a standard practice in transformer training.

**Optimizer Selection:**
- **`FusedAdam`** ([oat/utils/deepspeed.py:271]()): Default optimizer, runs on GPU with fused CUDA kernels for efficiency
- **`DeepSpeedCPUAdam`** ([oat/utils/deepspeed.py:271]()): Used when `adam_offload=True`, stores optimizer states on CPU to save GPU memory

Sources: [oat/utils/deepspeed.py:174-203](), [oat/utils/deepspeed.py:267-274]()

## Model Checkpointing

OAT provides two checkpoint methods: `save_model()` for Hugging Face compatible model files and `save_ckpt()` for DeepSpeed native checkpoints.

### save_model() - Hugging Face Compatible

The `save_model()` method ([oat/utils/deepspeed.py:468-575]()) saves model weights in Hugging Face format with automatic checkpoint rotation:

**Diagram: save_model() Workflow**

```mermaid
flowchart TD
    save["save_model(model, tokenizer, output_dir, tag, max_num, max_mem)"]
    
    save --> rank0_check{"Is rank 0?"}
    rank0_check -->|"Yes"| cleanup["Check disk space and prune old checkpoints"]
    rank0_check -->|"No"| barrier1["Wait at barrier"]
    
    cleanup --> barrier1
    barrier1 --> barrier_sync["dist.barrier()"]
    
    barrier_sync --> zero_check{"ZeRO stage 3?"}
    zero_check -->|"Yes"| consolidate["model._consolidated_16bit_state_dict()"]
    zero_check -->|"No"| clone["clone_tensors_for_torch_save(model.state_dict())"]
    
    consolidate --> rank0_save{"Is rank 0?"}
    clone --> rank0_save
    
    rank0_save -->|"Yes"| peft_check{"Is PeftModel?"}
    rank0_save -->|"No"| barrier2["Wait at barrier"]
    
    peft_check -->|"Yes"| save_peft["model.save_pretrained() + save adapter_model.bin"]
    peft_check -->|"No"| save_full["model.save_pretrained(state_dict)"]
    
    save_peft --> save_config["Save config.json and tokenizer"]
    save_full --> save_config
    save_config --> barrier2
    barrier2 --> done["dist.barrier() + torch.cuda.synchronize()"]
```

**Key Features:**

1. **Automatic Rotation** ([oat/utils/deepspeed.py:485-514]()): Deletes oldest checkpoints when either `max_num` (number of checkpoints) or `max_mem` (disk space in GB) limits are exceeded

2. **ZeRO Stage 3 Handling** ([oat/utils/deepspeed.py:522-531]()): Uses `_consolidated_16bit_state_dict()` to gather partitioned parameters from all ranks

3. **LoRA Support** ([oat/utils/deepspeed.py:549-558]()): For `PeftModel`, saves only LoRA adapter weights using `get_peft_model_state_dict()`

4. **Rank Synchronization** ([oat/utils/deepspeed.py:516](), [oat/utils/deepspeed.py:574]()): Uses `dist.barrier()` to ensure all ranks complete before proceeding

### save_ckpt() - DeepSpeed Native Checkpoints

The `save_ckpt()` method ([oat/utils/deepspeed.py:684-729]()) saves full training state including optimizer and scheduler:

```python
def save_ckpt(self, model, save_dir, tag=None, max_num=3, max_mem=1000, 
              client_state={}, save_latest=True):
    # Prune old checkpoints if needed
    # Call model.save_checkpoint() with DeepSpeed engine
```

This method:
- Saves optimizer states, scheduler states, and random number generator states
- Supports resuming training from the exact same state
- Uses `client_state` dict for custom training metadata

### load_ckpt() - Load DeepSpeed Checkpoints

The `load_ckpt()` method ([oat/utils/deepspeed.py:731-752]()) loads DeepSpeed checkpoints:

```python
def load_ckpt(self, model, load_dir, tag=None, load_module_strict=True,
              load_optimizer_states=True, load_lr_scheduler_states=True):
    load_path, states = model.load_checkpoint(load_dir, tag, ...)
    return load_path, states
```

**Load Options:**
- `load_module_strict`: Whether to require exact state dict key matching
- `load_optimizer_states`: Restore optimizer states for resumed training
- `load_lr_scheduler_states`: Restore learning rate scheduler state
- `load_module_only`: Load only model weights, skip optimizer/scheduler

Sources: [oat/utils/deepspeed.py:468-575](), [oat/utils/deepspeed.py:684-752]()

## Moving Average for EMA Models

The `moving_average()` method ([oat/utils/deepspeed.py:432-452]()) updates exponential moving average (EMA) models, used for reference models in DAP algorithms:

```python
def moving_average(self, model, model_ema, beta=0.992, device="cpu"):
    self.time_steps["ema"] += 1
    if self.time_steps["ema"] % self.grad_acc_step == 0:
        # Update EMA parameters
        for param, param_ema in zip(model.parameters(), model_ema.parameters()):
            if self.stage != 3:
                param_ema.data = (1 - beta) * param.data + beta * param_ema.data
            else:
                # ZeRO stage 3: gather partitioned parameters
                with deepspeed.zero.GatheredParameters([param, param_ema]):
                    param_ema.data = (1 - beta) * param.data + beta * param_ema.data
```

**Key Points:**
- Updates every `grad_acc_step` iterations (after each true gradient step)
- For ZeRO stage 3, uses `GatheredParameters` context to temporarily gather sharded parameters
- Applies exponential moving average: `θ_ema = β * θ_ema + (1 - β) * θ`

Sources: [oat/utils/deepspeed.py:432-452]()

## Practical Usage

To use OAT's distributed training:

1. Configure OAT arguments with appropriate distributed settings:
   - `zero_stage`: ZeRO optimization level (0-3)
   - `gpus`: Total number of GPUs to use
   - `collocate`: Whether to put Actors and Learners on the same GPUs
   - `adam_offload`: Whether to offload optimizer states

2. Create a distributed program using `get_program()` function to set up the Actor-Learner topology

3. Launch the distributed training with the created program

The system automatically handles process group initialization, dataset sharding, inter-process communication, and weight synchronization.

Sources: [oat/interface.py:29-50](), [oat/utils/deepspeed.py:48-61]()

---

# Page: Data Pipeline and Datasets

# Data Pipeline and Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oat/algorithms/ppo_multiturn.py](oat/algorithms/ppo_multiturn.py)
- [oat/types.py](oat/types.py)
- [oat/utils/data.py](oat/utils/data.py)
- [oat/utils/lm_head.py](oat/utils/lm_head.py)

</details>



This page documents the data pipeline in OAT, covering data loading, tokenization, dataset classes, and data processing utilities. The pipeline transforms raw prompts and responses into batched tensors suitable for training various algorithms (PPO, DPO, SFT, etc.).

## 1. Data Types

OAT defines specialized dataclasses in [oat/types.py]() to represent different types of training data. These types correspond to different learning paradigms supported by the framework.

**Data Type Taxonomy:**

```mermaid
graph TB
    subgraph "Core Data Types (oat/types.py)"
        PrefData["PreferenceData<br/>for DAP algorithms"]
        TransData["TransitionData<br/>for single-turn RL"]
        TrajData["TrajectoryData<br/>for multi-turn RL/SFT"]
        Transition["Transition<br/>raw actor output"]
    end
    
    subgraph "Usage"
        DAPLearner["DAPLearner<br/>(DPO, IPO, SimPO)"]
        RLLearner["RLLearner/PPOLearner<br/>(PPO, GRPO)"]
        SFTLearner["SFTLearner<br/>(supervised)"]
        PPOMulti["PPOMultiTurnLearner<br/>(multi-turn PPO)"]
    end
    
    PrefData --> DAPLearner
    TransData --> RLLearner
    TrajData --> SFTLearner
    Transition --> TransData
    TransData --> PPOMulti
```

### 1.1 PreferenceData

Used by Direct Alignment from Preferences (DAP) algorithms (see page 3.2). Contains pairwise preference data:

| Field | Type | Description |
|-------|------|-------------|
| `prompt` | `str` | The input prompt |
| `chosen_response` | `str` | Preferred response |
| `rejected_response` | `str` | Less preferred response |
| `chosen_id` | `int` | Identifier for chosen response (default 0) |
| `chosen_feature` | `torch.Tensor` | Optional embedding for chosen response |
| `rejected_feature` | `torch.Tensor` | Optional embedding for rejected response |
| `loss_mask` | `bool` | Whether to include in loss computation |
| `info` | `Metric` | Additional metadata dictionary |

Sources: [oat/types.py:72-83]()

### 1.2 TransitionData

Used by single-turn RL algorithms (PPO, GRPO). Contains single-step interaction data:

| Field | Type | Description |
|-------|------|-------------|
| `prompt` | `str` | The input prompt |
| `prompt_ids` | `List[int]` | Tokenized prompt |
| `response` | `str` | Model-generated response |
| `response_ids` | `List[int]` | Tokenized response |
| `response_logprobs` | `List[float]` | Token-level log probabilities |
| `rewards` | `List[float]` | Token-level or final rewards |
| `loss_mask` | `bool` | Whether to include in loss computation |
| `info` | `Metric` | Additional metadata dictionary |

Sources: [oat/types.py:86-97]()

### 1.3 TrajectoryData

Used by multi-turn algorithms (multi-turn PPO, SFT). Contains multi-turn conversation data:

| Field | Type | Description |
|-------|------|-------------|
| `trajectory_ids` | `List[int]` | Complete tokenized conversation |
| `num_turns` | `int` | Number of conversation turns |
| `response_token_ranges` | `List[Tuple[int]]` | (start, end) indices for each response |
| `turn_weights` | `List[float]` | Optional per-turn weights for weighted learning |
| `messages` | `List[dict]` | Optional raw message dicts (role/content format) |
| `info` | `Metric` | Additional metadata dictionary |

Sources: [oat/types.py:100-109]()

### 1.4 Transition

The `Transition` dataclass represents raw output from actors before conversion to `TransitionData`:

| Field | Type | Description |
|-------|------|-------------|
| `obs` | `str` | Observation (state) |
| `action` | `str` | Action taken |
| `rewards` | `float` | Reward received |
| `done` | `bool` | Episode termination flag |
| `prompt`, `prompt_ids` | `str`, `list` | Prompt text and tokens |
| `response`, `response_ids` | `str`, `list` | Response text and tokens |
| `response_logprobs` | `list` | Token log probabilities |
| `response_is_truncated` | `bool` | Whether response was truncated |
| `loss_mask` | `bool` | Loss mask flag |
| `info` | `Metric` | Additional metadata |

Sources: [oat/types.py:42-69]()

## 2. Data Pipeline Overview

**Data Flow from Raw Sources to Training Batches:**

```mermaid
graph LR
    subgraph "Data Sources"
        HF["HuggingFace<br/>Datasets"]
        Disk["Local Disk<br/>(datasets.load_from_disk)"]
    end
    
    subgraph "Loading (oat/utils/data.py)"
        LoadFunc["load_data_from_disk_or_hf()"]
        GetDatasets["get_datasets()"]
    end
    
    subgraph "Tokenization"
        Tokenizer["AutoTokenizer<br/>(get_tokenizer)"]
        ChatTemplate["Chat Template<br/>(apply_chat_template)"]
    end
    
    subgraph "Dataset Classes"
        PromptDS["PromptDataset"]
        PrefDS["PreferenceDataset"]
        TransDS["TransitionDataset"]
        TrajDS["TrajectoryDataset"]
    end
    
    subgraph "Batching"
        Collate["collate_fn()<br/>zero_pad_sequences()"]
        Shard["shard_buffer()<br/>(distributed)"]
    end
    
    subgraph "Training"
        DataLoader["DataLoader"]
        Learner["Learner.learning_step()"]
    end
    
    HF --> LoadFunc
    Disk --> LoadFunc
    LoadFunc --> GetDatasets
    GetDatasets --> Tokenizer
    Tokenizer --> ChatTemplate
    ChatTemplate --> PromptDS
    ChatTemplate --> PrefDS
    ChatTemplate --> TransDS
    ChatTemplate --> TrajDS
    
    PromptDS --> Collate
    PrefDS --> Collate
    TransDS --> Collate
    TrajDS --> Collate
    
    Collate --> Shard
    Shard --> DataLoader
    DataLoader --> Learner
```

The pipeline progresses through: (1) loading raw data, (2) tokenization with optional chat templates, (3) dataset construction with filtering and validation, (4) collation and padding, (5) distributed sharding, and (6) consumption by learners via `DataLoader`.

Sources: [oat/utils/data.py:32-96]()

## 3. Tokenization and Data Loading

### 3.1 Tokenizer Configuration

The `get_tokenizer()` function in [oat/utils/data.py:32-45]() creates a configured `AutoTokenizer`:

```python
def get_tokenizer(pretrain, model=None, padding_side="left", use_fast=True)
```

**Key behaviors:**
- Loads tokenizer from `pretrain` path using `AutoTokenizer.from_pretrained()`
- Sets `padding_side` to "left" by default (required for generation)
- Sets `pad_token` to `eos_token` if undefined (common for LLMs)
- Does NOT resize token embeddings to maintain vLLM compatibility
- Updates model config with `pad_token_id` if model provided

**Important:** When using vLLM for inference, the tokenizer vocabulary must match exactly. The function avoids calling `resize_token_embeddings()` to prevent vocabulary mismatches.

Sources: [oat/utils/data.py:32-45]()

### 3.2 Data Loading Functions

**Loading from Disk or HuggingFace:**

The `load_data_from_disk_or_hf()` function in [oat/utils/data.py:48-55]() supports two loading modes:

| Input Format | Loading Method | Example |
|--------------|----------------|---------|
| Local path | `datasets.load_from_disk()` | `/path/to/dataset` |
| HuggingFace path | `datasets.load_dataset()` | `Anthropic/hh-rlhf` |
| HF with config | `datasets.load_dataset(path, name)` | `allenai/ultrafeedback@cleaned` |

The format `name@path` allows specifying dataset configs (e.g., `cleaned@allenai/ultrafeedback`).

**Creating Train/Eval Datasets:**

The `get_datasets()` function in [oat/utils/data.py:58-96]() orchestrates dataset creation:

```python
def get_datasets(tokenizer, strategy, eval_only=False)
    -> Tuple[PromptDataset, PromptDataset]
```

**Process:**
1. Load data using `args.prompt_data` and optional `args.eval_data`
2. Select train split (`args.train_split`) limited to `args.max_train` samples
3. Select eval split (`args.eval_split`) limited to `args.max_eval` samples
4. Create `PromptDataset` instances with:
   - Input/output keys from `args.input_key`, `args.output_key`
   - Optional chat template application via `args.apply_chat_template`
   - Reference extraction when `get_reference=True`

**Configuration parameters:**
- `args.prompt_data`: Path to prompt dataset
- `args.eval_data`: Optional separate eval dataset path
- `args.train_split`, `args.eval_split`: Dataset split names (default "train", "test")
- `args.max_train`, `args.max_eval`: Maximum number of samples to use
- `args.input_key`, `args.output_key`: Dictionary keys for prompt/response
- `args.apply_chat_template`: Whether to apply tokenizer chat template

Sources: [oat/utils/data.py:48-96]()

### 3.3 Chat Template Application

When `args.apply_chat_template=True`, prompts are formatted using the tokenizer's chat template:

**Format transformation:**
```python
# Raw prompt
"What is the capital of France?"

# After chat template (example for Llama format)
"<|begin_of_text|><|start_header_id|>user<|end_header_id|>\n\nWhat is the capital of France?<|eot_id|><|start_header_id|>assistant<|end_header_id|>\n\n"
```

The `apply_chat_template()` method converts prompts to the model's expected conversational format. The function `_preprocess_preference_data()` in [oat/utils/data.py:166-188]() shows this process for preference data:

1. Wrap prompt/response in role-based message dicts
2. Apply template to full conversation
3. Extract response by removing prompt prefix

Sources: [oat/utils/data.py:166-228]()

## 4. Dataset Classes

### 4.1 PromptDataset

**Purpose:** Store and process prompts for actor generation. Used during online data collection.

**Class definition:** [oat/utils/data.py:190-250]()

**Initialization:**
```python
PromptDataset(
    dataset,              # Raw HF dataset
    tokenizer,           # AutoTokenizer instance
    strategy,            # DeepspeedStrategy for distributed settings
    input_key,           # Key for prompt in dataset dict
    output_key=None,     # Key for reference response (optional)
    apply_chat_template=False,  # Apply tokenizer chat template
    get_reference=False  # Whether to extract reference responses
)
```

**Data structures:**
- `raw_prompts`: Original prompts from `dataset[input_key]`
- `processed_prompts`: Prompts after chat template application
- `references`: Reference responses from `dataset[output_key]` (if `get_reference=True`)

**Processing logic:**
1. Iterate through dataset with progress bar (rank 0 only)
2. For each sample:
   - Extract raw prompt from `input_key`
   - Apply chat template if enabled (adds user/assistant tags)
   - Tokenize processed prompt and check length ≤ `args.prompt_max_length`
   - Filter out prompts exceeding max length (prevents truncation issues)
   - Store raw prompt, processed prompt, and optional reference

**Returns:** `(processed_prompt, raw_prompt[, reference])` tuples

Sources: [oat/utils/data.py:190-250]()

### 4.2 PreferenceDataset

**Purpose:** Process preference pairs for DAP algorithms (DPO, IPO, SimPO, etc.).

**Class definition:** [oat/utils/data.py:252-408]()

**Initialization:**
```python
PreferenceDataset(
    buffer: List[PreferenceData],  # List of PreferenceData objects
    tokenizer: Callable,
    prompt_max_length: int,
    generate_max_length: int,
    strategy: DeepspeedStrategy
)
```

**Data structures:**
- `prompts`, `chosen_responses`, `rejected_responses`: Text strings
- `prompt_ids_lens`: Length of tokenized prompt (for loss masking)
- `loss_masks`: Whether to include sample in loss
- `chosen_ids`: Identifier for chosen response

**Processing in `__init__`:**
1. Apply chat template if `args.apply_chat_template=True`
2. For each `PreferenceData`:
   - Call `_preprocess_preference_data()` to format with chat template
   - Tokenize prompt only to compute `prompt_ids_len`
   - Mask samples where prompt length ≥ `prompt_max_length - 2`
   - Store all components

**Processing in `__getitem__`:**
1. Concatenate prompt + chosen/rejected responses
2. Add `eos_token` if not already present
3. Tokenize full sequences with max length = `prompt_max_length + generate_max_length`
4. Force `eos_token_id` at last position (prevents truncation issues)
5. Support dry run mode with fixed lengths

**Collation function:** `collate_fn()` in [oat/utils/data.py:383-407]()
- Pad sequences to max batch length using `zero_pad_sequences()`
- Padding side: "right" (for causal LM training)
- Pad value: `tokenizer.pad_token_id` for IDs, 0 for masks
- Returns: `(chosen_ids, chosen_masks, rejected_ids, rejected_masks, extras)`

Sources: [oat/utils/data.py:252-408]()

### 4.3 TransitionDataset

**Purpose:** Process single-turn RL transitions for PPO/GRPO/etc.

**Class definition:** [oat/utils/data.py:410-503]()

**Initialization:**
```python
TransitionDataset(
    buffer: List[TransitionData],
    tokenizer: Callable,
    strategy: DeepspeedStrategy
)
```

**Processing in `__init__`:**
1. Iterate through buffer with progress bar
2. For each `TransitionData`:
   - Concatenate `prompt_ids + response_ids` into `input_ids`
   - Create attention mask (all 1s)
   - Store `state_ids` (prompt only) for critic input
   - Store rewards, log probs, prompt length, loss mask

**Data structure per sample:**
```python
{
    "input_ids": torch.tensor,        # Full sequence (prompt + response)
    "attention_mask": torch.tensor,    # All 1s
    "state_ids": torch.tensor,         # Prompt only (for critic)
    "rewards": list,                   # Token-level rewards
    "loss_mask": bool,                 # Loss mask flag
    "prompt_ids_lens": int,            # Prompt length
    "action_logprobs": list            # Token log probs from actor
}
```

**Collation function:** `collate_fn()` in [oat/utils/data.py:473-502]()
- Pad `input_ids`, `attention_mask`, `state_ids` using `zero_pad_sequences()`
- Padding side: "right"
- Returns dict with padded tensors and list fields (rewards, logprobs, etc.)

Sources: [oat/utils/data.py:410-503]()

### 4.4 TrajectoryDataset

**Purpose:** Process multi-turn conversations for SFT or multi-turn RL.

**Class definition:** [oat/utils/data.py:562-644]()

**Initialization:**
```python
TrajectoryDataset(
    buffer: List[TrajectoryData],
    tokenizer: Callable,
    strategy: DeepspeedStrategy
)
```

**Processing in `__init__`:**

If `trajectory.messages` provided (list of role/content dicts):
1. Call `validate_and_process_chat_messages()` in [oat/utils/data.py:505-559]()
2. Validate alternating user/assistant roles
3. Tokenize full conversation
4. For each turn, compute response token ranges:
   - Tokenize conversation up to turn N with `add_generation_prompt=True` → start index
   - Tokenize conversation up to turn N+1 without prompt → end index
   - Store `(start, end)` tuple for each assistant response
5. Extract `trajectory_ids`, `num_turns`, `response_token_ranges`

If messages not provided:
- Assume `trajectory_ids` and `response_token_ranges` already computed
- Validate `num_turns == len(response_token_ranges)`

**Turn weights:**
- Default: `[1.0] * num_turns` (uniform weighting)
- Custom: Can specify per-turn weights for weighted SFT/RL

**Data structure per sample:**
```python
{
    "input_ids": torch.tensor,          # Full conversation tokens
    "attention_mask": torch.tensor,      # All 1s
    "turn_weights": List[float],         # Per-turn weights
    "response_token_ranges": List[Tuple[int, int]]  # (start, end) for each response
}
```

**Collation function:** `collate_fn()` in [oat/utils/data.py:617-644]()
- Pad `input_ids` and `attention_mask` to max batch length
- Keep `turn_weights` and `response_token_ranges` as lists (variable length per sample)
- Returns: `(input_ids, attention_mask, turn_weights, response_token_ranges)`

Sources: [oat/utils/data.py:505-644]()

### 4.5 MultiTurnTransitionDataset

**Purpose:** Extend `TransitionDataset` with advantage/return computations for multi-turn PPO.

**Class definition:** [oat/algorithms/ppo_multiturn.py:43-72]()

**Extension over `TransitionDataset`:**
- Inherits all functionality from `TransitionDataset`
- Adds fields to each transition: `advantages`, `returns`, `values`
- These fields come from `buffer[i].info` (computed by learner)

**Collation function:**
- Calls parent `collate_fn()` from `TransitionDataset`
- Adds `advantages`, `returns`, `values` to batch dict
- These lists contain per-turn values for multi-turn episodes

**Usage:** Only used by `PPOMultiTurnLearner` for turn-level MDP training (see page 3.4).

Sources: [oat/algorithms/ppo_multiturn.py:43-72]()

## 5. Collation and Padding Utilities

### 5.1 zero_pad_sequences

**Function signature:** [oat/utils/data.py:147-155]()

```python
def zero_pad_sequences(sequences, side: str = "left", value=0)
```

**Purpose:** Pad variable-length sequences to the same length for batching.

**Process:**
1. Find max length across all sequences: `max_len = max(seq.size(-1) for seq in sequences)`
2. For each sequence:
   - Compute padding length: `pad_len = max_len - seq.size(-1)`
   - Apply padding: left side `(pad_len, 0)` or right side `(0, pad_len)`
   - Use `torch.nn.functional.pad()` with specified value
3. Stack into single tensor: `torch.stack(padded_sequences, dim=0)`

**Parameters:**
- `side`: "left" or "right" padding
- `value`: Padding value (default 0, typically `tokenizer.pad_token_id` for input IDs)

**Usage in datasets:**
- `PreferenceDataset.collate_fn()`: Right padding for causal LM training
- `TransitionDataset.collate_fn()`: Right padding for RL transitions
- `TrajectoryDataset.collate_fn()`: Right padding for multi-turn conversations

Sources: [oat/utils/data.py:147-155]()

### 5.2 pad_to_length

**Function signature:** [oat/utils/data.py:131-144]()

```python
def pad_to_length(tensor, length, pad_value, dim=-1)
```

**Purpose:** Pad a single tensor to a specific length on a given dimension.

**Behavior:**
- If `tensor.size(dim) >= length`: Return unchanged
- Else: Concatenate with padding tensor of value `pad_value`

**Used for:** Ensuring tensors meet minimum length requirements (less common than `zero_pad_sequences`).

Sources: [oat/utils/data.py:131-144]()

### 5.3 Collate Function Pattern

All dataset classes implement `collate_fn()` methods for batching:

**Common pattern:**
```python
def collate_fn(self, item_list):
    # 1. Collect tensors from items
    input_ids = [item["input_ids"] for item in item_list]
    attention_mask = [item["attention_mask"] for item in item_list]
    
    # 2. Pad to max length in batch
    input_ids = zero_pad_sequences(input_ids, side="right", value=self.tokenizer.pad_token_id)
    attention_mask = zero_pad_sequences(attention_mask, side="right", value=0)
    
    # 3. Return batched tensors
    return input_ids, attention_mask, ...
```

**Padding side choice:**
- Training: "right" padding (causal LM masks left-to-right)
- Inference: "left" padding (generation continues from end)

Sources: [oat/utils/data.py:383-407](), [oat/utils/data.py:473-502](), [oat/utils/data.py:617-644]()

## 6. Data Sharding for Distributed Training

### 6.1 shard_buffer

**Function signature:** [oat/utils/data.py:99-128]()

```python
def shard_buffer(
    dataset,
    rank: int,
    num_replicas: int,
    seed: int,
    shuffle=True,
    drop_last=True
)
```

**Purpose:** Distribute dataset samples across multiple distributed training processes.

**Algorithm:**

1. **Compute samples per replica:**
   ```python
   if drop_last and len(dataset) % num_replicas != 0:
       num_samples = math.ceil((len(dataset) - num_replicas) / num_replicas)
   else:
       num_samples = math.ceil(len(dataset) / num_replicas)
   ```

2. **Shuffle indices deterministically:**
   ```python
   indices = list(range(len(dataset)))
   random.Random(seed).shuffle(indices)  # Deterministic shuffle
   ```

3. **Handle padding or dropping:**
   - If `drop_last=True`: Truncate to `total_size = num_samples * num_replicas`
   - If `drop_last=False`: Pad with repeated samples to ensure equal distribution

4. **Select rank-specific indices:**
   ```python
   indices = indices[rank:total_size:num_replicas]  # Every num_replicas-th element starting at rank
   ```

5. **Return shard:**
   ```python
   return [dataset[i] for i in indices]
   ```

**Example (3 ranks, 10 samples, drop_last=True):**
- Rank 0: samples [0, 3, 6]
- Rank 1: samples [1, 4, 7]
- Rank 2: samples [2, 5, 8]
- Sample 9 dropped to ensure equal distribution

**Usage:** Called by learners before creating `DataLoader` to ensure each rank processes different data.

Sources: [oat/utils/data.py:99-128]()

### 6.2 DistributedSampler Alternative

While `shard_buffer()` is custom, PyTorch's `torch.utils.data.DistributedSampler` can also be used. The custom `shard_buffer()` function provides more explicit control over:
- Deterministic shuffling with seed
- Precise drop_last behavior
- Buffer-based (list) rather than index-based sampling

Both approaches ensure each GPU processes different data during distributed training.

Sources: [oat/utils/data.py:99-128]()

## 7. Dry Run Mode

### 7.1 Purpose

Dry run mode (`args.dry_run=True`) replaces real data with fixed-length dummy data for memory profiling without I/O overhead.

### 7.2 Implementation

**In PreferenceDataset** ([oat/utils/data.py:358-373]()):
```python
if self.strategy.args.dry_run:
    ctx_len = args.dry_run_prompt_len + args.dry_run_response_len
    chosen_token["input_ids"] = torch.tensor([chosen_token["input_ids"][0][1]] * ctx_len).unsqueeze(0)
    rejected_token["input_ids"] = torch.tensor([rejected_token["input_ids"][0][1]] * ctx_len).unsqueeze(0)
    chosen_token["attention_mask"] = torch.tensor([True] * ctx_len).unsqueeze(0)
    rejected_token["attention_mask"] = torch.tensor([True] * ctx_len).unsqueeze(0)
    extra["prompt_ids_lens"] = args.dry_run_prompt_len
```

**In TransitionDataset** ([oat/utils/data.py:454-469]()):
```python
if self.strategy.args.dry_run:
    ctx_len = args.dry_run_prompt_len + args.dry_run_response_len
    transition["input_ids"] = torch.tensor([transition["input_ids"][1].item()] * ctx_len)
    transition["attention_mask"] = torch.ones(ctx_len)
    transition["state_ids"] = transition["input_ids"][:args.dry_run_prompt_len]
    transition["rewards"] = [0] * args.dry_run_response_len
    transition["loss_mask"] = True
    transition["prompt_ids_lens"] = args.dry_run_prompt_len
    transition["action_logprobs"] = None
```

**Configuration:**
- `args.dry_run_prompt_len`: Fixed prompt length (e.g., 128)
- `args.dry_run_response_len`: Fixed response length (e.g., 256)

**Benefits:**
- Test memory requirements without full data loading
- Faster iteration during infrastructure debugging
- Consistent sequence lengths for profiling

Sources: [oat/utils/data.py:358-373](), [oat/utils/data.py:454-469]()

## 5. Data Collection

```mermaid
sequenceDiagram
    participant L as "Learner"
    participant FC as "FeedbackCollector"
    participant A as "Actor"
    participant O as "Oracle"
    participant IPC as "Plasma IPC"
    
    L->>FC: Request feedback for prompts
    FC->>A: Send prompts
    A->>A: Generate responses
    A->>O: Request evaluation
    O->>A: Return feedback
    A->>IPC: Serialize data (PreferenceData/TrajectoryData)
    IPC->>FC: Deserialize data
    FC->>L: Return feedback data
    Note over L: Process data for training
```

### 5.1 FeedbackCollector

The `FeedbackCollector` class manages the collection of feedback:
- Sends prompts to actors for response generation
- Collects responses and related feedback
- Computes metrics on collected data
- Uses IPC to efficiently transfer data between processes

This component bridges the gap between actors (which generate responses) and learners (which update models).

Sources: [oat/collectors/base.py:29-105]()

### 5.2 AsyncFeedbackCollector

The `AsyncFeedbackCollector` extends `FeedbackCollector` with asynchronous processing:
- Implements non-blocking data collection
- Uses futures to handle asynchronous requests
- Improves throughput by overlapping generation and training

This is particularly useful for optimizing the training loop and maximizing GPU utilization.

Sources: [oat/collectors/asynchronous.py:27-69]()

## 6. Inter-Process Communication

Data transfer between the Actor and Learner components is handled through IPC mechanisms:

### 6.1 Plasma Shared Memory

OAT uses Apache Arrow's Plasma in-memory object store for efficient IPC:
- Serializes data structures like `PreferenceData` and `TrajectoryData`
- Stores objects in shared memory, accessible by multiple processes
- Allows zero-copy data transfer between processes, reducing overhead
- Creates handles that can be passed between processes to reference the same data

The communication flow follows this pattern:
1. Actor processes generate responses and collect feedback
2. Data is serialized and stored in Plasma shared memory
3. Object handle is passed to the Learner process
4. Learner deserializes data from shared memory
5. Data is used to update model parameters

Sources: [oat/collectors/base.py:94-105](), [oat/utils/ipc.py (referenced)]()

## 7. Data Type Preprocessing

OAT includes specialized functions for preprocessing different data types:

### 7.1 Preference Data Preprocessing

The `_preprocess_preference_data` function handles preference data:
- Applies chat templates if needed
- Formats prompts and responses correctly
- Ensures consistent data structure for preference-based learning
- Handles the extraction of chosen and rejected responses

Sources: [oat/utils/data.py:166-187]()

### 7.2 Trajectory Data Processing

Trajectory data is processed when constructing the `TrajectoryDataset`:
- Combines prompt and response IDs into a single trajectory
- Stores action IDs, rewards, and log probabilities
- Manages loss mask and prompt length information

Sources: [oat/utils/data.py:406-425]()

## Summary

The data handling system in OAT provides a comprehensive framework for processing, storing, and transferring data throughout the training pipeline. By utilizing specialized data types, efficient dataset classes, and robust IPC mechanisms, OAT facilitates the training of large language models using a variety of learning algorithms, from preference-based approaches to reinforcement learning.

---

# Page: Feedback Collection and IPC

# Feedback Collection and IPC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oat/collectors/asynchronous.py](oat/collectors/asynchronous.py)
- [oat/collectors/base.py](oat/collectors/base.py)
- [oat/oracles/countdown.py](oat/oracles/countdown.py)
- [oat/utils/distributed.py](oat/utils/distributed.py)

</details>



This document describes the feedback collection subsystem and inter-process communication (IPC) mechanisms in the OAT framework. It covers how learners request and receive feedback data from actors, the synchronization patterns used for distributed coordination, and the serialization/deserialization of data structures through shared memory.

For information about the actor generation process that produces feedback, see [Actors](#2.1). For details on how learners consume feedback data during training, see [Learners](#2.2). For the orchestration layer that sets up these components, see [Program Orchestration with Launchpad](#4.4).

## Overview

The feedback collection subsystem acts as the communication bridge between learners (training processes) and actors (generation processes) in OAT's distributed online learning pipeline. During each training iteration, learners send prompts to actors, which generate responses and obtain rewards or preferences from oracles. This feedback data must then be efficiently transferred back to learners for policy updates.

The system addresses several challenges:
- **Distributed coordination**: Multiple learner ranks must coordinate to send prompts to shared actor processes
- **Efficient data transfer**: Large volumes of generated text and tensor data must be transferred with minimal overhead
- **Synchronization**: Learners must wait for actor generation to complete before proceeding with training
- **Resource sharing**: Multiple learner ranks may share the same actor to maximize GPU utilization

**Feedback Collection Workflow**

```mermaid
sequenceDiagram
    participant L0 as "Learner Rank 0"
    participant L1 as "Learner Rank 1"
    participant FBC as "FeedbackCollector"
    participant Actor as "Actor Process"
    participant IPC as "Plasma IPC"
    participant Oracle as "Oracle"

    Note over L0,L1: "Each rank has prompts to generate"
    
    L0->>FBC: "collect_feedback(prompts_0, ...)"
    L1->>FBC: "collect_feedback(prompts_1, ...)"
    
    Note over FBC: "gather_object() to rank 0 of same_actor_group"
    
    FBC->>FBC: "Flatten all prompts to single list"
    
    FBC->>Actor: "step(all_prompts, all_formatted_prompts)"
    
    Actor->>Actor: "Generate responses via vLLM"
    Actor->>Oracle: "Get rewards/preferences"
    Oracle-->>Actor: "Feedback data"
    
    Actor->>IPC: "serialize_ipc(feedback_data)"
    IPC-->>Actor: "IPC handle"
    
    Actor-->>FBC: "Return IPC handle"
    
    FBC->>IPC: "deserialize_ipc(handle)"
    IPC-->>FBC: "List[PreferenceData | TransitionData]"
    
    FBC->>FBC: "Split feedback by rank boundaries"
    
    Note over FBC: "scatter_object_list() to distribute results"
    
    FBC-->>L0: "feedback_data_0, metrics"
    FBC-->>L1: "feedback_data_1, metrics"
```

Sources: [oat/collectors/base.py:32-180]()

## FeedbackCollector

The `FeedbackCollector` class implements the synchronous feedback collection protocol. It coordinates prompt gathering from multiple learner ranks, invokes actor generation, and distributes results back to learners.

### Class Structure

```mermaid
classDiagram
    class FeedbackCollector {
        +OATArgs args
        +List~ActorBase~ actors
        +PlasmaShmClient ipc_client
        +__init__(args, actors, ipc_client)
        +collect_feedback(prompts, formatted_prompts, refs, same_actor_group)
        +get_metrics(actor_time, feedback_data)
    }
    
    class ActorBase {
        +step(prompts, formatted_prompts, refs)
    }
    
    class PlasmaShmClient {
        +deserialize_ipc(handle)
    }
    
    class ProcessGroup {
        <<torch.distributed>>
    }
    
    FeedbackCollector --> ActorBase : "invokes"
    FeedbackCollector --> PlasmaShmClient : "uses"
    FeedbackCollector ..> ProcessGroup : "coordinates via"
```

Sources: [oat/collectors/base.py:32-39]()

### Actor Selection

Each learner rank is assigned to a specific actor based on its global rank:

```
actor_index = (rank // num_gpus_per_actor) % num_actors
```

This mapping ensures that when `collocate=True`, learner ranks sharing GPUs with an actor process use that actor for generation. When actors and learners are on separate GPUs, this distributes load across available actors.

Sources: [oat/collectors/base.py:106-109]()

### Feedback Collection Protocol

The `collect_feedback` method implements a multi-step protocol:

**Step 1: Gather prompts from all ranks in the same actor group**

Only the group leader (rank 0 within the `same_actor_group`) receives the gathered data:

```python
# Rank 0 receives list of lists, other ranks receive None
gathered_prompts = [None] * world_size if rank == 0 else None
gather_object(prompts, gathered_prompts, group=same_actor_group, group_dst=0)
```

The group leader then flattens these nested lists into a single prompt list.

Sources: [oat/collectors/base.py:112-140]()

**Step 2: Group leader invokes actor generation**

```python
if torch.distributed.get_rank(same_actor_group) == 0:
    prompts = [item for sublist in gathered_prompts for item in sublist]
    handle = actor.step(prompts, formatted_prompts, refs)
    feedback_data = self.ipc_client.deserialize_ipc(handle)
```

The actor returns an IPC handle (typically a Plasma object ID), which the collector uses to retrieve the serialized feedback data from shared memory.

Sources: [oat/collectors/base.py:141-148]()

**Step 3: Split feedback by rank boundaries**

The feedback data is split back into chunks corresponding to each learner rank's original prompt count:

```python
sample_per_prompt = len(feedback_data) // len(prompts)
rank_lengths = [len(sublist) * sample_per_prompt for sublist in gathered_prompts]
feedback_data = [feedback_data[i:j] for i, j in zip(offsets, offsets[1:])]
```

This handles cases where multiple responses are sampled per prompt (e.g., `num_samples > 1` for preference learning).

Sources: [oat/collectors/base.py:152-163]()

**Step 4: Scatter results to all ranks**

```python
scattered_feedback_data = [None]
torch.distributed.scatter_object_list(
    scattered_feedback_data, feedback_data, 
    group=same_actor_group, group_src=0
)
```

Each rank receives its own slice of the feedback data.

Sources: [oat/collectors/base.py:167-174]()

### Metrics Collection

The `get_metrics` method computes statistics about the collected feedback:

| Data Type | Metrics |
|-----------|---------|
| `PreferenceData` | `chosen_avg_str_len`, `rejected_avg_str_len`, `init_clash_ratio`, `loss_mask`, `pair_edit_dist`, `chosen_id` |
| `TransitionData` | `generate_avg_str_len`, `response_tok_len`, `avg_reward` |
| Both | `total_time`, `num_transitions`, plus any fields from `info` dict |

The `init_clash_ratio` measures how often the initial tokens of chosen and rejected responses match, which can indicate insufficient diversity in preference pairs. The `pair_edit_dist` computes Levenshtein distance between response pairs.

Sources: [oat/collectors/base.py:40-93]()

## AsyncFeedbackCollector

The `AsyncFeedbackCollector` extends `FeedbackCollector` to overlap actor generation with learner training. While learners process feedback from iteration `n`, actors can generate responses for iteration `n+1`.

### Asynchronous Execution Pattern

```mermaid
sequenceDiagram
    participant Learner
    participant AsyncFBC as "AsyncFeedbackCollector"
    participant Actor
    
    Note over Learner: "Iteration 1"
    Learner->>AsyncFBC: "collect_feedback(prompts_1)"
    AsyncFBC->>Actor: "actor.futures.step(prompts_1)"
    Note over Actor: "Generation starts (async)"
    AsyncFBC-->>Learner: "feedback_data=None, metrics={}"
    
    Note over Learner: "Training with old data..."
    
    Note over Learner: "Iteration 2"
    Learner->>AsyncFBC: "collect_feedback(prompts_2)"
    AsyncFBC->>AsyncFBC: "prev_fut.result() - wait for iteration 1"
    Note over Actor: "Generation from iteration 1 completes"
    AsyncFBC->>AsyncFBC: "deserialize_ipc(handle_1)"
    AsyncFBC->>Actor: "actor.futures.step(prompts_2)"
    Note over Actor: "Generation starts (async)"
    AsyncFBC-->>Learner: "feedback_data_1, metrics_1"
    
    Note over Learner: "Training with feedback_1..."
    
    Note over Learner: "Iteration 3"
    Learner->>AsyncFBC: "collect_feedback(prompts_3)"
    AsyncFBC->>AsyncFBC: "prev_fut.result() - wait for iteration 2"
    AsyncFBC-->>Learner: "feedback_data_2, metrics_2"
```

Sources: [oat/collectors/asynchronous.py:30-134]()

### Implementation Details

The async collector maintains a `prev_fut` attribute storing the future from the previous `actor.futures.step()` call:

```python
if self.prev_fut is not None:
    handle = self.prev_fut.result()  # Block until previous generation completes
    feedback_data = self.ipc_client.deserialize_ipc(handle)
    # ... split feedback data ...
else:
    feedback_data = None  # First iteration has no previous results

# Launch next generation asynchronously
handle_fut = actor.futures.step(prompts, formatted_prompts)
self.prev_fut = handle_fut
```

Key differences from synchronous collector:
- Returns `None` for feedback on the first iteration
- Returns feedback from iteration `n-1` when called at iteration `n`
- Uses `actor.futures.step()` instead of `actor.step()` to get a future object
- Training is always one iteration behind generation (off-policy learning)

Sources: [oat/collectors/asynchronous.py:88-114]()

## IPC Mechanism

OAT uses Apache Arrow Plasma for zero-copy shared memory data transfer between actor and learner processes. This is significantly more efficient than serializing data through sockets or files.

### Plasma Shared Memory Architecture

```mermaid
graph TB
    subgraph "Actor Process"
        ActorStep["actor.step()"]
        Serialize["PlasmaShmServer.serialize_ipc()"]
        ActorMem["Actor Memory Space"]
    end
    
    subgraph "Plasma Store"
        ObjectStore["Plasma Object Store<br/>(shared memory segment)"]
        ObjectID["Object ID: plasma.ObjectID"]
    end
    
    subgraph "Learner Process"
        Deserialize["PlasmaShmClient.deserialize_ipc()"]
        LearnerMem["Learner Memory Space"]
        FeedbackList["List[PreferenceData | TransitionData]"]
    end
    
    ActorStep --> Serialize
    Serialize --> ActorMem
    ActorMem -->|"put()"| ObjectStore
    ObjectStore -->|"returns"| ObjectID
    ObjectID -->|"passed via RPC"| Deserialize
    ObjectID -->|"get()"| ObjectStore
    ObjectStore --> LearnerMem
    LearnerMem --> FeedbackList
    
    style ObjectStore fill:#f9f9f9
    style ObjectID fill:#e1f5ff
```

Sources: [oat/collectors/base.py:29](), [oat/collectors/base.py:147]()

### IPC Data Flow

1. **Serialization (Actor side)**:
   - Actor generates `List[PreferenceData]` or `List[TransitionData]`
   - `PlasmaShmServer.serialize_ipc(feedback_data)` writes data to Plasma store
   - Returns a lightweight handle (Plasma object ID)

2. **Handle transfer**:
   - Actor returns handle through Launchpad RPC
   - Handle is a small object (just the object ID) that can be efficiently passed

3. **Deserialization (Learner side)**:
   - `PlasmaShmClient.deserialize_ipc(handle)` retrieves data from Plasma store
   - Data is accessed via shared memory without copying
   - Returns the original Python objects

The Plasma store acts as a high-performance message broker, avoiding expensive serialization through pickle or JSON, and eliminating network transfer overhead when processes are on the same node.

Sources: [oat/collectors/base.py:147]()

### Data Types Transferred

The IPC mechanism transfers two primary data types:

| Type | Fields | Used By |
|------|--------|---------|
| `PreferenceData` | `prompt`, `chosen_response`, `rejected_response`, `chosen_id`, `loss_mask`, `init_clash`, `info` | `DAPLearner`, `PreferenceActor` |
| `TransitionData` | `prompt`, `response`, `response_ids`, `rewards`, `values`, `logprobs`, `info` | `RLLearner`, `PPOLearner`, `RewardActor`, `PPOActor` |

Both types contain string fields (prompts, responses) and tensor-like data (ids, rewards, logprobs), all of which are efficiently serialized through Plasma.

Sources: [oat/types:PreferenceData](), [oat/types:TransitionData]()

## Process Group Coordination

The feedback collection system relies on PyTorch distributed process groups to coordinate communication between learner ranks.

### Process Group Hierarchy

```mermaid
graph TB
    subgraph "Main Process Group"
        AllRanks["All Learner Ranks<br/>rank 0, 1, 2, ..., N-1"]
    end
    
    subgraph "Same Actor Groups"
        SAG0["same_actor_group_0<br/>ranks sharing actor 0"]
        SAG1["same_actor_group_1<br/>ranks sharing actor 1"]
        SAG2["same_actor_group_2<br/>ranks sharing actor 2"]
    end
    
    subgraph "Model Update Group"
        UpdateGroup["model_update_group<br/>learners + actors<br/>for weight sync"]
    end
    
    AllRanks --> SAG0
    AllRanks --> SAG1
    AllRanks --> SAG2
    
    AllRanks -.-> UpdateGroup
    
    style SAG0 fill:#ffe1e1
    style SAG1 fill:#ffe1e1
    style SAG2 fill:#ffe1e1
    style UpdateGroup fill:#e1ffe1
```

Sources: [oat/utils/distributed.py:59-120]()

### Same Actor Group

The `same_actor_group` process group contains all learner ranks that share the same actor. This enables efficient coordination:

- **Leader election**: Rank 0 of the group invokes actor generation
- **Prompt gathering**: All ranks' prompts are collected to the leader via `gather_object()`
- **Result distribution**: Leader splits and distributes feedback via `scatter_object_list()`

When `collocate=True`, ranks in the same group share the same GPU as the actor, so only one should invoke generation to avoid OOM errors.

Sources: [oat/collectors/base.py:100]()

### Model Update Group

The `model_update_group` is created separately for weight synchronization between learners and actors. It spans both actor and learner processes, enabling:

- Weight broadcasting from learner master (rank 0) to all actors
- Support for both NCCL (different GPUs) and CUDA IPC (collocated GPUs)

The `WorkerWrap.init_process_group()` method initializes this group with custom parameters:

```python
self._model_update_group = init_process_group(
    backend="nccl",
    init_method=f"tcp://{master_address}:{master_port}",
    world_size=world_size,
    rank=rank + rank_offset,
    group_name=group_name,
)
```

Sources: [oat/utils/distributed.py:123-155]()

### Weight Broadcasting

The `WorkerWrap.update_weight()` method handles weight synchronization:

```python
def update_weight(self, name, dtype, shape, cuda_ipc_handles=None, empty_cache=False):
    dtype = torch_type_codec(dtype)  # Convert string to torch.dtype
    
    if cuda_ipc_handles:
        # CUDA IPC when collocated (not implemented)
        raise NotImplementedError
    else:
        # NCCL broadcast when on different devices
        weight = torch.empty(shape, dtype=dtype, device="cuda")
        torch.distributed.broadcast(weight, 0, group=self._model_update_group)
        self.model_runner.model.load_weights(weights=[(name, weight)])
```

Note: The `torch_type_codec` function converts between string representations and `torch.dtype` because PyTorch dtypes cannot be safely passed through Launchpad RPC (causes segmentation faults).

Sources: [oat/utils/distributed.py:157-178]()

## Actor Memory Management

Actors support memory management to reduce GPU memory pressure when not actively generating:

```mermaid
stateDiagram-v2
    [*] --> Active: "actor initialized"
    Active --> Offloaded: "offload_cpu()"
    Offloaded --> Active: "load_gpu()"
    
    Active: "Model on GPU<br/>Cache engine allocated"
    Offloaded: "Model weights on CPU<br/>Cache freed"
    
    note right of Active
        Generating responses
        KV cache active
    end note
    
    note right of Offloaded
        Waiting for next iteration
        GPU memory available for learner
    end note
```

Sources: [oat/utils/distributed.py:179-196]()

### Offload and Load Implementation

**Offloading to CPU**:
```python
def offload_cpu(self):
    assert self.model_config.enforce_eager, "Must use eager mode to offload!"
    for param in self.model_runner.model.parameters():
        param.meta_tensor = param.data.to("meta")  # Save shape
        param.data = torch.Tensor([])  # Free GPU memory
    
    self.cache_engine = None
    self.gpu_cache = None
    torch.cuda.empty_cache()
```

**Loading to GPU**:
```python
def load_gpu(self):
    assert self.model_config.enforce_eager, "Must use eager mode to offload!"
    for param in self.model_runner.model.parameters():
        param.data = torch.empty_like(param.meta_tensor, device="cuda")
        param.meta_tensor = None
    if self.cache_engine is None and self.gpu_cache is None:
        super()._init_cache_engine()
```

This sleep/wake mechanism is particularly useful in collocated mode where actors and learners compete for GPU memory. When the learner is training, the actor can offload its model to free memory.

Sources: [oat/utils/distributed.py:179-196]()

## Complete Data Flow Example

The following diagram illustrates a complete feedback collection cycle with 4 learner ranks and 2 actors:

```mermaid
sequenceDiagram
    participant L0 as "Learner 0"
    participant L1 as "Learner 1"
    participant L2 as "Learner 2"
    participant L3 as "Learner 3"
    participant A0 as "Actor 0"
    participant A1 as "Actor 1"
    
    Note over L0,L1: "same_actor_group_0"
    Note over L2,L3: "same_actor_group_1"
    
    rect rgb(245, 245, 245)
        Note over L0,A1: "Prompt Gathering Phase"
        L0->>L0: "gather_object(prompts_0)"
        L1->>L0: "gather_object(prompts_1)"
        L2->>L2: "gather_object(prompts_2)"
        L3->>L2: "gather_object(prompts_3)"
    end
    
    rect rgb(245, 245, 245)
        Note over L0,A1: "Generation Phase"
        L0->>A0: "step([prompts_0, prompts_1])"
        L2->>A1: "step([prompts_2, prompts_3])"
        
        A0->>A0: "Generate with vLLM"
        A1->>A1: "Generate with vLLM"
        
        A0-->>L0: "handle_0"
        A1-->>L2: "handle_1"
    end
    
    rect rgb(245, 245, 245)
        Note over L0,A1: "Deserialization Phase"
        L0->>L0: "deserialize_ipc(handle_0)"
        L0->>L0: "Split into [data_0, data_1]"
        L2->>L2: "deserialize_ipc(handle_1)"
        L2->>L2: "Split into [data_2, data_3]"
    end
    
    rect rgb(245, 245, 245)
        Note over L0,A1: "Distribution Phase"
        L0->>L0: "scatter_object_list"
        L0->>L1: "scatter_object_list"
        L2->>L2: "scatter_object_list"
        L2->>L3: "scatter_object_list"
    end
    
    Note over L0: "Process data_0"
    Note over L1: "Process data_1"
    Note over L2: "Process data_2"
    Note over L3: "Process data_3"
```

Sources: [oat/collectors/base.py:95-180]()

## Performance Considerations

### Communication Costs

| Operation | Cost | Frequency |
|-----------|------|-----------|
| `gather_object()` | O(prompts per rank) | Once per iteration |
| Actor generation | O(max_new_tokens × num_prompts) | Once per iteration |
| IPC deserialization | O(response size) | Once per iteration |
| `scatter_object_list()` | O(feedback per rank) | Once per iteration |

The dominant cost is actor generation time. The IPC deserialization is very efficient due to zero-copy shared memory access.

### Optimization Strategies

1. **Asynchronous collection**: Use `AsyncFeedbackCollector` to overlap generation with training
2. **Batch size tuning**: Larger batches amortize fixed costs but increase memory usage
3. **Actor memory management**: Offload actors to CPU when not generating (collocated mode)
4. **Prompt caching**: Actors can cache common prompt prefixes to reduce computation

### Monitoring Metrics

Key metrics logged during feedback collection:

```python
{
    "actor/total_time": 12.5,           # Total time for generation
    "actor/num_transitions": 1024,       # Number of transitions collected
    "actor/generate_avg_str_len": 156.3, # Average response length
    "actor/response_tok_len": 42.1,      # Average token count
    "actor/avg_reward": 0.73,            # Mean reward from oracle
}
```

These metrics help diagnose performance bottlenecks and quality issues in the generation pipeline.

Sources: [oat/collectors/base.py:45-93]()

---

# Page: Program Orchestration with Launchpad

# Program Orchestration with Launchpad

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oat/interface.py](oat/interface.py)
- [oat/learners/__init__.py](oat/learners/__init__.py)
- [oat/learners/offline.py](oat/learners/offline.py)

</details>



## Purpose and Scope

This document describes how OAT uses the [Launchpad](https://github.com/deepmind/launchpad) framework to orchestrate distributed training programs. It covers the `get_program` function in `oat/interface.py`, which defines the distributed topology of actors, learners, and IPC servers, as well as GPU allocation strategies and resource management.

For information about the individual components that are orchestrated (actors and learners), see [Actors](#2.1) and [Learners](#2.2). For distributed training strategies within learners, see [Distributed Training with DeepSpeed](#4.1). For communication mechanisms between components, see [Feedback Collection and IPC](#4.3).

## Overview of Launchpad Integration

Launchpad is a distributed execution framework that allows OAT to launch multiple processes across different GPUs and manage their lifecycle. The framework provides:

- **Program definition**: A declarative API to specify distributed topologies
- **Node types**: Different node types for different execution patterns (`CourierNode` for actors, `PyClassNode` for learners)
- **Resource binding**: Mapping nodes to specific GPU devices via environment variables
- **Process isolation**: Each node runs in a separate process with isolated resources

The `get_program` function [oat/interface.py:31-137]() is the entry point for defining the OAT distributed topology. It takes an `OATArgs` configuration object, a learner class, and optionally an actor class, then returns a Launchpad `Program` and resource specification.

**Sources:** [oat/interface.py:1-138]()

## Program Creation Flow

The following diagram illustrates the high-level flow of creating and configuring a Launchpad program:

```mermaid
graph TD
    Start["get_program(args, learner_cls, actor_cls)"] --> ParseGPU["Parse CUDA_VISIBLE_DEVICES<br/>[interface.py:40-43]"]
    ParseGPU --> CheckCollocate{"args.collocate?<br/>[interface.py:44]"}
    
    CheckCollocate -->|"True"| SharedGPU["actor_gpus = learner_gpus<br/>[interface.py:45]"]
    CheckCollocate -->|"False"| SplitGPU["Split GPUs 50/50<br/>[interface.py:47-55]"]
    
    SharedGPU --> ApplyOffset["Apply gpu_offset<br/>[interface.py:56-57]"]
    SplitGPU --> ApplyOffset
    
    ApplyOffset --> CreateProgram["program = lp.Program('oat')<br/>[interface.py:37]"]
    CreateProgram --> AddIPC["Add IPC Server Node<br/>lp.CourierNode(PlasmaShmServer)<br/>[interface.py:67-70]"]
    
    AddIPC --> CreateVLLMArgs["Build vllm_args dict<br/>[interface.py:83-92]"]
    CreateVLLMArgs --> LoopActors["Loop: i in range(num_actors)<br/>[interface.py:96]"]
    
    LoopActors --> AddActor["program.add_node(<br/>lp.CourierNode(actor_cls))<br/>[interface.py:102-105]"]
    AddActor --> BindActorGPU["Bind CUDA_VISIBLE_DEVICES<br/>[interface.py:107-109]"]
    BindActorGPU --> NextActor{"More actors?"}
    NextActor -->|"Yes"| LoopActors
    NextActor -->|"No"| SetupMaster["Setup master_addr/port<br/>[interface.py:113-114]"]
    
    SetupMaster --> LoopLearners["Loop: i in range(len(learner_gpus))<br/>[interface.py:117]"]
    LoopLearners --> CalcRank["Calculate global rank<br/>[interface.py:118]"]
    CalcRank --> AddLearner["program.add_node(<br/>lp.PyClassNode(learner_cls))<br/>[interface.py:120-132]"]
    AddLearner --> BindLearnerGPU["Bind CUDA_VISIBLE_DEVICES<br/>[interface.py:133-135]"]
    BindLearnerGPU --> NextLearner{"More learners?"}
    NextLearner -->|"Yes"| LoopLearners
    NextLearner -->|"No"| Return["return program, local_resources"]
    
    style Start fill:#f9f9f9
    style Return fill:#f9f9f9
    style CheckCollocate fill:#fff9e6
    style AddIPC fill:#e6f3ff
    style AddActor fill:#ffe6e6
    style AddLearner fill:#e6ffe6
```

**Sources:** [oat/interface.py:31-137]()

## GPU Allocation Strategy

GPU allocation determines how available GPUs are divided between actors (for inference) and learners (for training). The strategy is controlled by the `args.collocate` flag.

### Allocation Modes

| Mode | Configuration | Actor GPUs | Learner GPUs | Use Case |
|------|--------------|------------|--------------|----------|
| **Collocate** | `args.collocate=True` | All GPUs | All GPUs (shared) | Memory-efficient, sequential execution |
| **Split** | `args.collocate=False` | First 50% | Second 50% | Parallel execution, higher throughput |

### GPU Allocation Logic

```mermaid
graph TB
    Start["available_gpus from<br/>CUDA_VISIBLE_DEVICES<br/>[interface.py:40-43]"] --> Collocate{"args.collocate<br/>[interface.py:44]"}
    
    Collocate -->|"True"| SharedMode["actor_gpus = learner_gpus<br/>= available_gpus<br/>[interface.py:45]"]
    
    Collocate -->|"False"| CheckEven{"gpus % 2 == 0<br/>[interface.py:47]"}
    CheckEven -->|"True"| EvenSplit["actor_gpus = available_gpus[:gpus//2]<br/>learner_gpus = available_gpus[gpus//2:]<br/>[interface.py:48-49]"]
    CheckEven -->|"False"| UnevenSplit["Warning: Force collocate one GPU<br/>actor_gpus = available_gpus[:gpus//2+1]<br/>learner_gpus = available_gpus[gpus//2:]<br/>[interface.py:51-55]"]
    
    SharedMode --> ApplyOffset["Apply gpu_offset for multi-group:<br/>gpu + (group_rank * gpus) % device_count<br/>[interface.py:38, 56-57]"]
    EvenSplit --> ApplyOffset
    UnevenSplit --> ApplyOffset
    
    ApplyOffset --> CalcWorldSize["learner_world_size =<br/>len(learner_gpus) * num_groups<br/>[interface.py:59]"]
    CalcWorldSize --> SetPerGroup["args.learner_gpus_per_group =<br/>len(learner_gpus)<br/>[interface.py:60]"]
    
    SetPerGroup --> LogAlloc["Log GPU allocations<br/>[interface.py:62-64]"]
    
    style Start fill:#f9f9f9
    style Collocate fill:#fff9e6
    style SharedMode fill:#e6f3ff
    style EvenSplit fill:#e6ffe6
    style UnevenSplit fill:#ffe6cc
    style LogAlloc fill:#f9f9f9
```

The `gpu_offset` calculation [oat/interface.py:38]() enables multi-group training where multiple training groups share the same physical GPUs by using modulo arithmetic to wrap GPU indices.

**Sources:** [oat/interface.py:38-64]()

## Node Creation and Configuration

### Node Types and Purposes

OAT creates three types of nodes in the Launchpad program:

| Node Type | Class | Purpose | Count |
|-----------|-------|---------|-------|
| **IPC Server** | `lp.CourierNode(PlasmaShmServer)` | Shared memory communication | 1 per group |
| **Actors** | `lp.CourierNode(actor_cls)` | Response generation with vLLM | `len(actor_gpus) / num_gpus_per_actor` |
| **Learners** | `lp.PyClassNode(learner_cls)` | Model training with DeepSpeed | `len(learner_gpus)` |

### IPC Server Node

The IPC (Inter-Process Communication) server is created first to provide a shared memory space for data transfer between actors and learners:

```python
ipc_server = program.add_node(
    lp.CourierNode(PlasmaShmServer, size_mb=args.shm_size_mb),
    label=f"ipc_server_{args.group_rank}",
)
```

**Key parameters:**
- `size_mb`: Shared memory size in megabytes (default: 10240 MB)
- Label: Unique identifier including group rank

**Sources:** [oat/interface.py:66-70]()

### Actor Node Creation

Actors are created as `CourierNode` instances, which provide a client-server interface for remote procedure calls. The creation process involves:

1. **vLLM Configuration** [oat/interface.py:83-92](): Build a dictionary of vLLM engine parameters including:
   - `model`: Model path from `args.pretrain`
   - `tensor_parallel_size`: Number of GPUs per actor (`args.num_gpus_per_actor`)
   - `gpu_memory_utilization`: Memory fraction (`args.vllm_gpu_ratio`)
   - `dtype`: Precision (`bfloat16`, `float16`, or `float32`)
   - `enable_prefix_caching`: Prefix caching optimization
   - `enable_sleep_mode`: Memory management for collocated mode
   - `max_model_len`: Maximum sequence length

2. **GPU Assignment Validation** [oat/interface.py:72-80](): Assert that:
   - `num_gpus_per_actor` divides evenly into `len(actor_gpus)`
   - `num_gpus_per_actor` is one of: 1, 2, 4, or 8

3. **Actor Loop** [oat/interface.py:96-110](): For each actor:
   - Calculate GPU indices: `actor_gpus[i*num_gpus_per_actor : (i+1)*num_gpus_per_actor]`
   - Create `CourierNode` with `(actor_cls, ipc_server, vllm_args, args)`
   - Bind to specific GPUs via `CUDA_VISIBLE_DEVICES` environment variable
   - Log the GPU allocation

**Sources:** [oat/interface.py:72-110]()

### Learner Node Creation

Learners are created as `PyClassNode` instances, which directly instantiate Python classes in separate processes:

```mermaid
graph LR
    SetupMaster["master_addr = args.master_addr<br/>master_port = args.master_port<br/>[interface.py:113-114]"] --> LoopStart["for i in range(len(learner_gpus))"]
    
    LoopStart --> CalcRank["rank = group_rank * len(learner_gpus) + i<br/>[interface.py:118]"]
    CalcRank --> CreateNode["lp.PyClassNode(learner_cls,<br/>learner_world_size,<br/>rank, local_rank=i,<br/>master_addr, master_port,<br/>is_rank_0=(rank==0),<br/>args, actors, ipc_server)<br/>[interface.py:120-131]"]
    CreateNode --> AddNode["program.add_node(worker_learner,<br/>label=f'learner_{group_rank}_{i}')<br/>[interface.py:132]"]
    AddNode --> BindGPU["local_resources[label] =<br/>PythonProcess(env={'CUDA_VISIBLE_DEVICES': str(learner_gpus[i])})<br/>[interface.py:133-135]"]
    
    style SetupMaster fill:#f9f9f9
    style CreateNode fill:#e6ffe6
    style BindGPU fill:#fff9e6
```

**Constructor arguments for learner nodes:**
1. `learner_world_size`: Total number of learner processes across all groups
2. `rank`: Global rank in the distributed training setup
3. `local_rank`: Local rank within the current group (used as `args.local_rank`)
4. `master_addr`: Address for distributed coordination (typically `"localhost"`)
5. `master_port`: Port for distributed coordination (auto-generated if not specified)
6. `is_rank_0`: Boolean indicating if this is the master learner (rank 0)
7. `args`: Full `OATArgs` configuration object
8. `actors`: List of actor node handles for communication
9. `ipc_server`: IPC server handle for data transfer

**Sources:** [oat/interface.py:113-136]()

## Distributed Topology Diagram

The following diagram shows the actual node structure created by `get_program`:

```mermaid
graph TB
    subgraph Program["lp.Program('oat')"]
        IPC["CourierNode: PlasmaShmServer<br/>label: 'ipc_server_{group_rank}'<br/>size_mb: args.shm_size_mb"]
        
        subgraph Actors["Actor Nodes (CourierNode)"]
            A0["actor_{group_rank}_0<br/>GPUs: actor_gpus[0:num_gpus_per_actor]<br/>Args: (actor_cls, ipc_server, vllm_args, args)"]
            A1["actor_{group_rank}_1<br/>GPUs: actor_gpus[num_gpus_per_actor:2*num_gpus_per_actor]<br/>Args: (actor_cls, ipc_server, vllm_args, args)"]
            Adots["..."]
            An["actor_{group_rank}_n<br/>GPUs: actor_gpus[n*num_gpus_per_actor:]<br/>Args: (actor_cls, ipc_server, vllm_args, args)"]
        end
        
        subgraph Learners["Learner Nodes (PyClassNode)"]
            L0["learner_{group_rank}_0<br/>GPU: learner_gpus[0]<br/>rank: group_rank * len(learner_gpus)<br/>is_rank_0: True<br/>Args: (learner_cls, world_size, rank, local_rank,<br/>master_addr, master_port, is_rank_0, args, actors, ipc_server)"]
            L1["learner_{group_rank}_1<br/>GPU: learner_gpus[1]<br/>rank: group_rank * len(learner_gpus) + 1<br/>Args: (learner_cls, ...)"]
            Ldots["..."]
            Lm["learner_{group_rank}_m<br/>GPU: learner_gpus[m]<br/>rank: group_rank * len(learner_gpus) + m<br/>Args: (learner_cls, ...)"]
        end
    end
    
    A0 -.->|"uses"| IPC
    A1 -.->|"uses"| IPC
    An -.->|"uses"| IPC
    
    L0 -.->|"reads from"| IPC
    L1 -.->|"reads from"| IPC
    Lm -.->|"reads from"| IPC
    
    L0 -->|"synchronizes weights to"| A0
    L0 -->|"synchronizes weights to"| A1
    L0 -->|"synchronizes weights to"| An
    
    style IPC fill:#e6f3ff
    style A0 fill:#ffe6e6
    style A1 fill:#ffe6e6
    style An fill:#ffe6e6
    style L0 fill:#e6ffe6
    style L1 fill:#e6ffe6
    style Lm fill:#e6ffe6
```

**Sources:** [oat/interface.py:67-136]()

## Resource Assignment and Process Isolation

Each node is bound to specific GPU resources through the `local_resources` dictionary, which maps node labels to `PythonProcess` configurations with custom environment variables.

### Resource Mapping Structure

```mermaid
graph TB
    LocalResources["local_resources = {}"]
    
    subgraph ActorResources["Actor Resource Assignment"]
        ActorLabel["label = f'actor_{group_rank}_{i}'"]
        ActorGPUs["gpus = actor_gpus[i*num_gpus_per_actor:(i+1)*num_gpus_per_actor]"]
        ActorEnv["env = {'CUDA_VISIBLE_DEVICES': ','.join(str(i) for i in gpus)}"]
        ActorProc["local_resources[label] =<br/>local_multi_processing.PythonProcess(env=env)"]
    end
    
    subgraph LearnerResources["Learner Resource Assignment"]
        LearnerLabel["label = f'learner_{group_rank}_{i}'"]
        LearnerGPU["gpu = learner_gpus[i]"]
        LearnerEnv["env = {'CUDA_VISIBLE_DEVICES': str(gpu)}"]
        LearnerProc["local_resources[label] =<br/>local_multi_processing.PythonProcess(env=env)"]
    end
    
    LocalResources --> ActorLabel
    ActorLabel --> ActorGPUs
    ActorGPUs --> ActorEnv
    ActorEnv --> ActorProc
    
    LocalResources --> LearnerLabel
    LearnerLabel --> LearnerGPU
    LearnerGPU --> LearnerEnv
    LearnerEnv --> LearnerProc
    
    style LocalResources fill:#f9f9f9
    style ActorProc fill:#ffe6e6
    style LearnerProc fill:#e6ffe6
```

### Environment Variable Configuration

Each process receives a customized `CUDA_VISIBLE_DEVICES` environment variable that restricts its visibility to assigned GPUs:

**Actor processes** [oat/interface.py:107-109]():
```python
env={"CUDA_VISIBLE_DEVICES": ",".join(str(i) for i in gpus)}
```
- Multiple GPUs for tensor parallelism (e.g., `"0,1,2,3"` for 4-way tensor parallel)

**Learner processes** [oat/interface.py:133-135]():
```python
env={"CUDA_VISIBLE_DEVICES": str(learner_gpus[i])}
```
- Single GPU per process (data parallelism handled by DeepSpeed)

**Sources:** [oat/interface.py:107-109, 133-135]()

## Multi-Group Training

OAT supports multi-group training where multiple independent training groups run on the same physical GPUs. This is controlled by:

- `args.num_groups`: Number of training groups
- `args.group_rank`: Current group's rank (0 to `num_groups-1`)

The `gpu_offset` calculation [oat/interface.py:38]() ensures proper GPU assignment:
```python
gpu_offset = (args.group_rank * args.gpus) % torch.cuda.device_count()
```

This modulo operation wraps GPU indices when multiple groups share GPUs, enabling scenarios like:
- 2 groups on 8 GPUs: Group 0 uses GPUs 0-7, Group 1 also uses GPUs 0-7
- 3 groups on 8 GPUs: Group 0 uses 0-7, Group 1 uses 0-7, Group 2 uses 0-7

Each group maintains independent:
- IPC server with unique label: `f"ipc_server_{args.group_rank}"`
- Actor labels: `f"actor_{args.group_rank}_{i}"`
- Learner labels: `f"learner_{args.group_rank}_{i}"`
- Master port for distributed coordination (if not shared)

**Sources:** [oat/interface.py:38, 69, 104, 119]()

## Program Execution

The `get_program` function returns two objects:

1. **`program`**: A `lp.Program` instance containing the complete node topology
2. **`local_resources`**: A dictionary mapping node labels to `PythonProcess` specifications with GPU bindings

These are typically used in the training script as:

```python
program, local_resources = get_program(args, learner_cls, actor_cls)
lp.launch(program, lp.LaunchType.LOCAL_MULTI_PROCESSING, local_resources=local_resources)
```

The `lp.launch` call:
1. Spawns separate Python processes for each node
2. Applies environment variable configurations (GPU bindings)
3. Initializes inter-process communication channels
4. Starts execution of node logic (actor's `run()` or learner's `run()`)

For offline training, the `OfflineLearner` class [oat/learners/offline.py:24-76]() runs without actors, using pre-loaded data from `all_buffer` instead of collecting feedback online.

**Sources:** [oat/interface.py:31-137](), [oat/learners/offline.py:24-76]()

## Configuration Parameters Reference

Key `OATArgs` parameters that affect program orchestration:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `gpus` | int | Required | Total number of GPUs per group |
| `num_groups` | int | 1 | Number of independent training groups |
| `group_rank` | int | 0 | Current group rank (0 to num_groups-1) |
| `collocate` | bool | False | Whether to share GPUs between actors and learners |
| `num_gpus_per_actor` | int | 1 | Tensor parallel size for each actor (1, 2, 4, or 8) |
| `shm_size_mb` | int | 10240 | Shared memory size for IPC in MB |
| `master_addr` | str | "localhost" | Address for torch.distributed coordination |
| `master_port` | int | None | Port for torch.distributed (auto-assigned if None) |
| `vllm_gpu_ratio` | float | 0.9 | GPU memory utilization for vLLM engines |
| `vllm_sleep` | bool | False | Enable vLLM sleep mode for memory sharing |
| `enable_prefix_caching` | bool | False | Enable vLLM prefix caching |
| `max_model_len` | int | None | Maximum model sequence length |

For complete configuration details, see [OATArgs Reference](#5.1).

**Sources:** [oat/interface.py:31-137]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [oat/args.py](oat/args.py)
- [pyproject.toml](pyproject.toml)

</details>



This document provides a comprehensive explanation of the configuration system in OAT (Open Alignment Toolkit). It covers how to configure the framework for different alignment algorithms, distributed training settings, and experiment parameters.

For information about running experiments with these configurations, see [Running Experiments](#6.2).

## 1. Configuration System Overview

OAT uses a centralized configuration system through a hierarchical structure of dataclasses. The base configuration class `OATArgs` defines common parameters, while algorithm-specific configurations (like `PPOArgs`) extend it with additional parameters.

```mermaid
classDiagram
    class OATArgs {
        +Resource Settings
        +Training Configurations
        +Evaluation Configurations
        +Training Specs
        +Optimization Settings
        +Misc Settings
        +validate()
    }
    
    class PPOArgs {
        +num_ppo_epochs
        +whiten_rewards
        +kl_penalty_coef
        +non_stop_penalty
        +non_stop_fixed_reward
        +reinforce_update
        +ignore_no_eos
        +whiten_adv
        +reward_scale
        +cliprange
        +vf_coef
        +cliprange_value
        +gamma
        +lam
    }
    
    OATArgs <|-- PPOArgs
```

Diagram: OAT Configuration Class Hierarchy

Sources: [oat/args.py:25-237](), [oat/algorithms/ppo.py:49-106]()

## 2. Configuration Flow

The configuration system works as follows:

```mermaid
flowchart TD
    A["CLI Arguments / Config File"] --> B["Tyro Parser"]
    B --> C["OATArgs Instance"]
    C --> D["Arguments Validation"]
    D --> E["Algorithm-specific Config"]
    E --> F1["Actor Configuration"]
    E --> F2["Learner Configuration"]
    E --> F3["Oracle Configuration"]
    
    F1 --> G["Sampling Parameters\n(temperature, top_p, etc.)"]
    F2 --> H["Training Parameters\n(learning_rate, batch_size, etc.)"]
    F3 --> I["Evaluation Parameters"]
```

Diagram: Configuration Flow in OAT System

Sources: [oat/args.py:239-280]()

## 3. Core Configuration Categories

The `OATArgs` class organizes configuration options into several categories:

### 3.1 Resource Configurations

Controls hardware resource allocation and distributed computing setup.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `gpus` | int | 8 | Number of GPUs to use |
| `vllm_gpu_ratio` | float | 0.25 | Ratio of pre-allocated GPU memory for vLLM |
| `max_model_len` | Optional[int] | None | Maximum model sequence length |
| `collocate` | bool | False | Actor-learner collocation |
| `shm_size_mb` | int | 5000 | Size of Plasma shared memory in MB |
| `asynchronous` | bool | False | Whether to use asynchronous training |

Sources: [oat/args.py:29-47]()

### 3.2 Training Configurations

Defines models, algorithms, and core hyperparameters.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `pretrain` | str | "trl-lib/pythia-1b-deduped-tldr-sft" | Base model name |
| `ref_pretrain` | str | None | Reference model name (for DPO-style algorithms) |
| `algo` | Literal | "DPO" | Alignment algorithm (DPO, IPO, SimPO, PPO, etc.) |
| `beta` | float | 0.1 | KL penalty coefficient |
| `oracle` | str | "pairrm" | Oracle type for feedback |
| `prompt_data` | str | "lkevinzc/tldr-with-sft-reference" | Dataset for prompts |
| `temperature` | float | 0.7 | Sampling temperature |
| `top_p` | float | 1.0 | Top-p sampling parameter |
| `num_samples` | int | 2 | Number of samples per prompt |

Sources: [oat/args.py:49-147]()

### 3.3 Evaluation Configurations

Controls evaluation settings and metrics.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `online_evaluation` | bool | False | Enable online evaluation |
| `max_eval` | int | 1000 | Maximum number of evaluation examples |
| `eval_temperature` | float | 0.0 | Temperature for evaluation sampling |
| `eval_steps` | int | 20 | Frequency of evaluation |
| `eval_data` | str | "" | Evaluation dataset (defaults to training data) |

Sources: [oat/args.py:148-169]()

### 3.4 Training Specifications

Defines batch sizes, buffer sizes, and other training specifics.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `save_path` | str | "./oat-output" | Output directory |
| `train_batch_size` | int | 128 | Global training batch size |
| `train_batch_size_per_device` | int | 1 | Per-device batch size |
| `max_epochs` | int | 1 | Maximum epochs to train |
| `max_sgd_steps` | float | math.inf | Maximum number of SGD steps |
| `pi_buffer_maxlen_per_device` | int | 16 | On-policy buffer size per device |

Sources: [oat/args.py:170-192]()

### 3.5 Optimization Settings

Controls learning rates, optimizers, and related parameters.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `learning_rate` | float | 5e-7 | Learning rate |
| `critic_learning_rate` | float | 9e-6 | Critic learning rate (for RL algorithms) |
| `lr_scheduler` | Literal | "cosine_with_min_lr" | Learning rate scheduler type |
| `lr_warmup_ratio` | float | 0.03 | Learning rate warmup ratio |
| `zero_stage` | int | 2 | DeepSpeed ZeRO optimization stage |
| `adam_beta_1` | float | 0.9 | Adam optimizer beta1 |
| `adam_beta_2` | float | 0.95 | Adam optimizer beta2 |
| `l2` | float | 0.0 | L2 regularization weight |
| `max_norm` | float | 1.0 | Gradient clipping norm |

Sources: [oat/args.py:193-221]()

## 4. Algorithm-Specific Configurations

Different algorithms have specific configuration needs beyond the base settings.

### 4.1 PPO Configuration

The `PPOArgs` class extends `OATArgs` with PPO-specific settings:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `num_ppo_epochs` | int | 1 | Number of PPO training epochs |
| `kl_penalty_coef` | float | 0 | KL coefficient for pseudo rewards |
| `whiten_rewards` | bool | False | Whether to whiten rewards |
| `cliprange` | float | 0.2 | PPO clipping range parameter |
| `gamma` | float | 1.0 | Discount factor |
| `lam` | float | 1.0 | GAE lambda value |
| `vf_coef` | float | 1.0 | Value function coefficient |

Sources: [oat/algorithms/ppo.py:49-106]()

### 4.2 DAP (DPO, SimPO, etc.) Configuration

DAP algorithms use the base `OATArgs` class with specific parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `beta` | float | 0.1 | KL coefficient for reference model |
| `label_smoothing` | float | 0 | Label smoothing for preference loss |
| `gamma_beta_ratio` | float | 0.5 | Gamma/Beta ratio for SimPO |
| `dpo_positive_lambda` | float | 0 | DPO-Positive lambda parameter |
| `sft_weight` | float | 0 | Weight of SFT loss component |

Sources: [oat/learners/dap.py:37-94]()

## 5. Configuration Validation and Processing

OAT performs validation on user-provided configurations to ensure consistency and set sensible defaults:

```mermaid
flowchart TD
    A[Parse Arguments] --> B["default_args_validation()"]
    
    B --> C["Resolve algorithm type\nDAPAlgo, RLAlgo, or SFTAlgo"]
    B --> D["Set default ref_pretrain\nif not provided"]
    B --> E["Validate GPU availability"]
    B --> F["Set dependent parameters\n(eval_batch_size, max_queries, etc.)"]
    
    C --> G["Return validated OATArgs"]
    D --> G
    E --> G
    F --> G
```

Diagram: Configuration Validation Flow

Sources: [oat/args.py:243-280]()

Key validation steps include:
- Resolving algorithm names to their appropriate enum types
- Setting reference model to pretrain model if not specified
- Validating that sufficient GPU resources are available
- Setting dependent parameters based on other config values

## 6. How Configurations Are Used

### 6.1 In Actors

Actors use configuration to determine:
- Generation parameters (temperature, top_p, max_tokens)
- Sampling strategy
- Interaction with the Oracle

Example from `PPOActor`:
```
PPOActor uses args.non_stop_penalty and args.non_stop_fixed_reward 
to handle responses that don't finish with an EOS token
```

Sources: [oat/algorithms/ppo.py:109-204]()

### 6.2 In Learners

Learners use configuration to control:
- Optimization parameters (learning rate, scheduler, etc.)
- Loss function parameters (beta, cliprange, etc.)
- Training loop behavior (epochs, batch size, etc.)

From `DAPLearner`:
```
DAPLearner selects the appropriate loss function based on algorithm type
and configures it with parameters from args
```

Sources: [oat/learners/dap.py:37-94]()

### 6.3 Example Configuration Flow

```mermaid
sequenceDiagram
    participant CLI as Command Line
    participant Args as OATArgs
    participant Main as System Init
    participant Actor as Actor
    participant Learner as Learner
    participant Oracle as Oracle
    
    CLI->>Args: Parse Arguments
    Args->>Args: Validate Configuration
    Args->>Main: Pass Validated Config
    
    Main->>Actor: Initialize with Config
    Main->>Learner: Initialize with Config
    Main->>Oracle: Initialize with Config
    
    Actor->>Actor: Set Sampling Parameters
    Learner->>Learner: Configure Loss Function
    Learner->>Learner: Set Optimization Parameters
    Oracle->>Oracle: Configure Feedback Mechanism
    
    Actor->>Actor: Generate Responses
    Actor->>Oracle: Request Evaluation
    Oracle->>Learner: Send Feedback Data
    Learner->>Learner: Update Policy
    Learner->>Actor: Sync Model Weights
```

Diagram: Configuration Usage Flow in OAT

Sources: [oat/args.py:25-237](), [oat/algorithms/ppo.py:109-204](), [oat/learners/dap.py:37-94]()

## 7. Best Practices

1. **Algorithm Selection**: Choose your algorithm based on your alignment task:
   - For preference learning: DPO, SimPO, IPO
   - For reinforcement learning: PPO
   - For supervised fine-tuning: SFT

2. **Resource Allocation**: 
   - For large models, set appropriate `shm_size_mb` and consider `collocate: false`
   - When using multiple GPUs, ensure `train_batch_size_per_device` is appropriate

3. **Hyperparameter Selection**:
   - For DPO-family algorithms, tune `beta` (typically 0.1-0.5)
   - For PPO, tune `cliprange` (typically 0.1-0.2) and `kl_penalty_coef` if using KL penalty

4. **Training Stability**:
   - Use gradient clipping with `max_norm` (typically 1.0)
   - Consider lower learning rates (1e-6 to 1e-5) for more stable training

5. **Evaluation**:
   - Set `eval_steps` to regularly evaluate model performance
   - Use `eval_temperature: 0.0` for deterministic evaluation

Sources: [oat/args.py:25-237](), [oat/algorithms/ppo.py:49-106](), [oat/learners/dap.py:37-94]()

---

# Page: OATArgs Reference

# OATArgs Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oat/args.py](oat/args.py)

</details>



This page provides comprehensive documentation of the `OATArgs` configuration class, which serves as the central configuration hub for the OAT framework. `OATArgs` consolidates all runtime parameters across resource allocation, algorithm selection, model configuration, distributed training settings, and monitoring options. 

For algorithm-specific parameter recommendations and best practices, see [Algorithm-Specific Configuration](#5.2). For practical usage examples, see [Example Training Scripts](#6.1).

## Overview

The `OATArgs` dataclass is defined in [oat/args.py:26-274]() and contains over 150 configuration parameters organized into logical groups. Configuration is parsed from command-line arguments using the `tyro` library, validated through `default_args_validation()`, and then distributed to all runtime components (actors, learners, oracles, and distributed infrastructure).

```mermaid
graph TB
    CLI["Command Line Arguments<br/>Shell scripts"]
    Tyro["tyro.cli(OATArgs)<br/>get_default_args()"]
    Args["OATArgs Instance<br/>Dataclass with ~150 fields"]
    Validation["default_args_validation()<br/>Type conversion & checks"]
    
    subgraph "Configuration Categories"
        Resources["Resource Allocation<br/>gpus, collocate, vllm_gpu_ratio"]
        Training["Training Config<br/>algo, beta, learning_rate"]
        Oracle["Oracle Config<br/>oracle, oracle_type, remote_rm_url"]
        Data["Data Config<br/>prompt_data, max_train"]
        Eval["Evaluation Config<br/>online_evaluation, best_of_n_eval"]
        Infra["Infrastructure<br/>zero_stage, bf16, flash_attn"]
    end
    
    Components["Runtime Components<br/>Interface, Actors, Learners, Strategy"]
    
    CLI --> Tyro
    Tyro --> Args
    Args --> Validation
    Validation --> Resources
    Validation --> Training
    Validation --> Oracle
    Validation --> Data
    Validation --> Eval
    Validation --> Infra
    
    Resources --> Components
    Training --> Components
    Oracle --> Components
    Data --> Components
    Eval --> Components
    Infra --> Components
    
    style Args fill:#f9f9f9
    style Validation fill:#f9f9f9
```

**Sources:** [oat/args.py:1-323]()

## Configuration Entry Point

Configuration is initialized through the `get_default_args()` function, which uses `tyro.cli()` to parse command-line arguments into an `OATArgs` instance.

```python
# Usage pattern
args = get_default_args(OATArgs)
args = default_args_validation(args)
```

The `tyro` library provides automatic CLI generation from the dataclass definition, supporting:
- Type-based argument parsing (int, float, bool, Literal types)
- Default value inference
- Automatic help text generation from field comments
- Nested dataclass support

**Sources:** [oat/args.py:276-277]()

## Resource Allocation Parameters

These parameters control GPU allocation, memory management, and distributed topology.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `launch_type` | str | "local_mp" | Launchpad launch type for process spawning |
| `gpus` | int | 8 | Number of GPUs to use in this group |
| `num_gpus_per_actor` | int | 1 | Number of GPUs allocated per actor process |
| `group_rank` | int | 0 | Identifier for this worker group |
| `num_groups` | int | 1 | Total number of distributed worker groups |
| `master_addr` | str | "0.0.0.0" | Master node address for distributed training |
| `master_port` | Optional[int] | None | Master node port (auto-assigned if None) |
| `vllm_gpu_ratio` | float | 0.25 | Fraction of GPU memory pre-allocated for vLLM |
| `max_model_len` | Optional[int] | None | Maximum sequence length for vLLM (auto-detected if None) |
| `enable_prefix_caching` | bool | False | Enable vLLM prefix caching for shared prompt prefixes |
| `collocate` | bool | False | Share GPUs between actors and learners for memory efficiency |
| `vllm_sleep` | bool | False | Offload vLLM weights and discard KV cache during learning |
| `shm_size_mb` | int | 5000 | Size of Plasma shared memory for IPC (MB) |
| `asynchronous` | bool | False | Enable asynchronous training (actors/learners run independently) |
| `disable_cascade_attn` | Optional[bool] | None | Disable cascade attention optimization |

### GPU Allocation Strategy

The framework supports two GPU allocation modes:

1. **Split Mode** (`collocate=False`): Actors and learners use separate GPUs, maximizing throughput but requiring more GPU memory.
2. **Collocated Mode** (`collocate=True`): Actors and learners share GPUs, reducing memory requirements but introducing coordination overhead. Often paired with `vllm_sleep=True`.

**Sources:** [oat/args.py:29-57]()

## Training Configuration Parameters

Core training parameters including model paths, algorithm selection, and optimization settings.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `pretrain` | str | "trl-lib/pythia-1b-deduped-tldr-sft" | Model path (HuggingFace Hub or local) |
| `ref_pretrain` | str | None | Reference model path (defaults to `pretrain` if None) |
| `critic_pretrain` | str | None | Critic model path (defaults to `pretrain` if None) |
| `tokenizer` | str | "" | Tokenizer path (defaults to `pretrain` if empty) |
| `algo` | Literal | "DPO" | Algorithm: DPO, IPO, LR_DPO, SLiC, SimPO, BNF, SFT, PPO |
| `sync_params_every` | int | 1 | Actor weight sync frequency (1=online, large=offline) |
| `beta` | float | 0.1 | KL regularization coefficient for DAP algorithms |
| `label_smoothing` | float | 0.0 | cDPO label smoothing parameter |
| `gamma_beta_ratio` | float | 0.5 | SimPO gamma/beta ratio |
| `dpo_positive_lambda` | float | 0.0 | DPO-Positive coefficient |
| `sft_weight` | float | 0.0 | SFT loss coefficient when combined with DPO |
| `len_reg_alpha` | float | 0.0 | Length regularization coefficient for LR_DPO |
| `use_fused_lm_head` | bool | True | Use fused language model head for efficiency |
| `sft_sum_loss` | bool | False | Sum SFT loss over tokens instead of mean |

### Algorithm Type Conversion

The `default_args_validation()` function converts the string algorithm name into a typed enum from `oat.types`:
- `DAPAlgo`: DPO, IPO, LR_DPO, SLiC, SimPO, BNF
- `RLAlgo`: PPO
- `SFTAlgo`: SFT

**Sources:** [oat/args.py:59-94](), [oat/args.py:282-289]()

## Oracle Configuration Parameters

Parameters controlling the reward/preference oracle used for feedback generation.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `oracle` | str | "pairrm" | Oracle model name or identifier |
| `oracle_type` | Literal | "preference" | Oracle type: "preference" or "reward" |
| `oracle_batch_size` | int | 1 | Batch size for oracle inference |
| `remote_rm_url` | str | "" | URL for remote reward model server |
| `remote_rm_client_workers` | int | 4 | Number of client workers for remote RM |
| `bt_sample` | bool | False | Sample Bernoulli for binary feedback instead of thresholding |
| `preference_flip_prob` | float | 0 | Probability of flipping preference labels (for noise injection) |

**Sources:** [oat/args.py:101-109]()

## Critic Configuration Parameters

Parameters specific to PPO critic/value function training.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `critic_type` | Literal | "drgrpo" | Critic type: "ppo", "grpo", "drgrpo" |
| `critic_learning_rate` | float | 9e-6 | Learning rate for critic model |
| `critic_max_step_adjustment` | float | 1.0 | Critic training step adjustment factor |

**Sources:** [oat/args.py:111-112](), [oat/args.py:211](), [oat/args.py:231]()

## Epistemic Reward Model Parameters

Parameters for exploration algorithms using epistemic uncertainty (SEA, APL, XPO).

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `num_ensemble` | int | 20 | Number of ensemble reward models |
| `enn_max_try` | int | -1 | Maximum exploration attempts (-1 defaults to `num_ensemble`) |
| `enn_lambda` | float | 0.5 | Trade-off between exploitation and exploration |
| `learn_rm` | bool | False | Train the epistemic reward model online |
| `rm_lr` | float | 1e-3 | Reward model learning rate |
| `rm_wd` | float | 5e-5 | Reward model weight decay |
| `rm_hidden_dim` | int | 128 | Reward model hidden dimension |
| `rm_act_fn` | str | "relu" | Reward model activation function |
| `rm_sgd_steps` | int | 5 | SGD steps per RM update |
| `rm_fixed_reg` | bool | False | Use fixed regularization for RM |
| `rm_train_budget` | int | -1 | Maximum RM training budget (-1 = infinite) |
| `rm_backbone` | str | "llm-blender/PairRM-hf" | Backbone model for RM encoder |
| `learn_rm_only` | bool | False | Train only the RM without updating LLM |
| `rm_pretrain` | str | "" | Path to pre-trained reward model |
| `encoding_dim` | int | 2048 | Encoding dimension for RM |
| `exp_method` | Literal | "no" | Exploration method: no, EnnBAITS, EnnEETS, EnnUncertainty, EnnPassive |
| `exp_rnd_sample` | bool | False | Random sampling when dueling responses coincide |
| `exp_allow_second_best` | bool | False | Allow second-best action in exploration |
| `model_rollout` | bool | False | Enable SEA's Mixed Preference Learning (Dyna) |
| `max_model_data_ratio` | float | 0.3 | Maximum ratio of model-generated data |
| `burn_in_period` | int | 5 | Burn-in period before model-based rollouts |
| `pure_model_based` | bool | False | Use only model-based data |
| `model_data_strategy` | Literal | "random" | Strategy for model data selection |

**Sources:** [oat/args.py:114-150]()

## Data Configuration Parameters

Parameters controlling dataset loading and processing.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `prompt_data` | str | "lkevinzc/tldr-with-sft-reference" | Training prompt dataset path |
| `input_key` | str | "prompt" | Dataset key for input prompts |
| `output_key` | str | "output" | Dataset key for outputs |
| `train_split` | str | "train" | Dataset split for training |
| `max_train` | int | 50000 | Maximum number of training prompts |
| `max_queries` | int | -1 | Maximum oracle queries (-1 defaults to `max_train`) |
| `prompt_max_length` | int | 1024 | Maximum prompt length in tokens |
| `apply_chat_template` | bool | False | Apply tokenizer's chat template |

**Sources:** [oat/args.py:152-160](), [oat/args.py:209](), [oat/args.py:260]()

## Generation Parameters

Parameters controlling on-policy text generation by actors.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `generate_max_length` | int | 512 | Maximum generation length (tokens) |
| `temperature` | float | 1.0 | Sampling temperature |
| `top_p` | float | 1.0 | Nucleus sampling threshold |
| `top_k` | int | -1 | Top-k sampling (-1 disables) |
| `num_samples` | int | 2 | Number of responses per prompt |

**Sources:** [oat/args.py:161-166]()

## Evaluation Configuration Parameters

Parameters controlling online and offline evaluation.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `online_evaluation` | bool | False | Enable periodic online evaluation during training |
| `best_of_n_eval` | bool | False | Enable Best-of-N evaluation |
| `num_bon` | int | 1 | Number of candidates for Best-of-N |
| `bon_temperature` | float | 0.7 | Temperature for Best-of-N sampling |
| `max_eval` | int | 1000 | Maximum evaluation examples |
| `eval_split` | str | "test" | Dataset split for evaluation |
| `eval_batch_size` | int | -1 | Evaluation batch size (-1 defaults to `rollout_batch_size_per_device`) |
| `eval_generate_max_length` | int | 512 | Maximum generation length for evaluation |
| `eval_temperature` | float | 0.0 | Evaluation temperature (0.0 = greedy) |
| `eval_top_p` | float | 1.0 | Evaluation nucleus sampling threshold |
| `eval_top_k` | int | -1 | Evaluation top-k sampling |
| `eval_n` | int | 1 | Number of evaluation samples per prompt |
| `eval_steps` | int | 20 | Evaluation frequency (in training steps) |
| `eval_query_interval` | int | -1 | Query interval for evaluation (-1 disables) |
| `eval_data` | str | "" | Evaluation dataset (defaults to `prompt_data`) |
| `eval_input_key` | str | "" | Evaluation input key (defaults to `input_key`) |
| `eval_output_key` | str | "" | Evaluation output key (defaults to `output_key`) |

**Sources:** [oat/args.py:168-188]()

## Training Specification Parameters

Parameters controlling training loop behavior, batch sizes, and checkpointing.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `save_path` | str | "./oat-output" | Directory for saving checkpoints and outputs |
| `save_steps` | int | -1 | Checkpoint saving frequency (-1 disables) |
| `save_from` | int | 0 | Start saving from this step |
| `save_ckpt` | bool | False | Save full model checkpoints |
| `resume_dir` | str | "" | Directory to resume training from |
| `resume_tag` | str | None | Specific checkpoint tag to resume from |
| `max_save_num` | int | 5 | Maximum number of checkpoints to keep |
| `max_save_mem` | int | 1000 | Maximum memory for saved checkpoints (MB) |
| `logging_steps` | int | 1 | Logging frequency |
| `num_prompt_epoch` | int | 1 | Number of epochs over prompt dataset |
| `train_batch_size` | int | 128 | Global training batch size |
| `train_batch_size_per_device` | int | 1 | Training batch size per GPU |
| `rollout_batch_size` | int | 128 | Global rollout batch size |
| `rollout_batch_size_per_device` | int | 16 | Rollout batch size per GPU |
| `pi_buffer_maxlen_per_device` | int | 16 | Maximum policy buffer length per device |
| `max_epochs` | int | 1 | Maximum training epochs |
| `max_sgd_steps` | float | math.inf | Maximum SGD steps |
| `r_buffer_maxlen` | int | 50000 | Maximum replay buffer length |
| `max_step_adjustment` | float | 1.0 | Training step adjustment factor |
| `buffer_clear_every` | float | math.inf | Buffer clearing frequency |
| `dump_all_buffer` | bool | False | Dump entire replay buffer |
| `dump_replay_every` | int | -1 | Replay buffer dump frequency (-1 disables) |
| `seed` | int | 42 | Random seed |
| `rnd_seed` | bool | False | Use time-based random seed |

**Sources:** [oat/args.py:190-215](), [oat/args.py:222](), [oat/args.py:265-266]()

## Optimization Parameters

Parameters controlling gradient computation, normalization, and optimizer settings.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_norm` | float | 1.0 | Gradient clipping max norm |
| `adam_beta_1` | float | 0.9 | Adam β₁ parameter |
| `adam_beta_2` | float | 0.95 | Adam β₂ parameter |
| `l2` | float | 0.0 | L2 weight decay |
| `learning_rate` | float | 5e-7 | Policy model learning rate |
| `lr_scheduler` | Literal | "cosine_with_min_lr" | LR scheduler: cosine_with_min_lr, polynomial, constant |
| `lr_warmup_ratio` | float | 0.03 | Learning rate warmup ratio |
| `gradient_checkpointing` | bool | False | Enable gradient checkpointing for memory efficiency |
| `activation_offloading` | bool | False | Offload activations to CPU |

**Sources:** [oat/args.py:216-221](), [oat/args.py:230-235](), [oat/args.py:258]()

## DeepSpeed Configuration Parameters

Parameters controlling DeepSpeed distributed training strategy.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `zero_stage` | int | 2 | ZeRO optimization stage (0, 2, or 3) |
| `bf16` | bool | True | Enable bfloat16 mixed precision |
| `fp16` | bool | False | Enable float16 mixed precision |
| `ref_offload` | bool | False | Offload reference model to CPU |
| `zpg` | int | 1 | ZeRO process group size |
| `model_offload` | bool | False | Offload model parameters to CPU |
| `adam_offload` | bool | False | Offload Adam optimizer states to CPU |
| `flash_attn` | bool | True | Enable Flash Attention 2 |
| `grad_accum_dtype` | str | None | Gradient accumulation dtype |
| `disable_trace_cache` | bool | False | Disable PyTorch trace cache |

### Validation Constraints

The validation function enforces:
- `bf16` and `fp16` cannot both be enabled ([oat/args.py:321]())
- `use_fused_lm_head` is incompatible with `zero_stage=3` ([oat/args.py:317-320]())

**Sources:** [oat/args.py:226-241]()

## LoRA Configuration Parameters

Parameters for Low-Rank Adaptation (LoRA) training.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `load_in_4bit` | bool | False | Load model in 4-bit quantization |
| `lora_rank` | int | 0 | LoRA rank (0 disables LoRA) |
| `lora_alpha` | int | 16 | LoRA scaling parameter |
| `target_modules` | list[str] | [...] | Target modules for LoRA adaptation |
| `lora_dropout` | float | 0 | LoRA dropout probability |
| `lora_sync_only` | bool | False | Sync LoRA weights only without merging |

### Default Target Modules

By default, LoRA is applied to attention and MLP projection layers: `q_proj`, `k_proj`, `v_proj`, `o_proj`, `down_proj`, `up_proj`, `gate_proj`.

**Sources:** [oat/args.py:242-257]()

## Dry Run Parameters

Parameters for memory testing without actual training.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `dry_run` | bool | False | Enable dry run mode |
| `dry_run_prompt_len` | int | 1024 | Prompt length for dry run |
| `dry_run_response_len` | int | 1024 | Response length for dry run |

Dry run mode tests maximum context length and memory requirements without performing actual training iterations.

**Sources:** [oat/args.py:96-99]()

## Logging and Monitoring Parameters

Parameters controlling experiment tracking and logging.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `use_wb` | bool | False | Enable Weights & Biases logging |
| `wb_org` | str | None | W&B organization name |
| `wb_group` | str | None | W&B experiment group |
| `wb_project` | str | "oat-llm" | W&B project name |
| `wb_run_name` | str | "debug" | W&B run name |
| `debug` | bool | False | Enable debug mode (skips first evaluation) |
| `disable_fast_tokenizer` | bool | False | Disable fast tokenizer |
| `local_rank` | int | -1 | Local process rank (set by launcher) |

**Sources:** [oat/args.py:223-224](), [oat/args.py:262-273]()

## Validation and Default Logic

The `default_args_validation()` function performs critical validation and default value assignment.

```mermaid
graph TB
    Input["OATArgs Instance<br/>From CLI parsing"]
    
    subgraph "Algorithm Validation"
        AlgoConvert["Convert algo string to enum<br/>Try DAPAlgo, RLAlgo, SFTAlgo"]
        AlgoCheck{"Valid<br/>algorithm?"}
        AlgoError["Raise ValueError"]
    end
    
    subgraph "Model Path Defaults"
        RefCheck{"ref_pretrain<br/>is None?"}
        RefSet["ref_pretrain = pretrain"]
        CriticCheck{"critic_pretrain<br/>is None?"}
        CriticSet["critic_pretrain = pretrain"]
        SimPOCheck{"algo ==<br/>SimPO?"}
    end
    
    subgraph "GPU Validation"
        GPUAvail["torch.cuda.device_count()"]
        GPUCheck{"available >=<br/>args.gpus?"}
        GPUError["AssertionError"]
    end
    
    subgraph "Consistency Checks"
        FusedCheck{"use_fused_lm_head &&<br/>zero_stage == 3?"}
        FusedError["ValueError: incompatible"]
        PrecisionCheck{"bf16 &&<br/>fp16?"}
        PrecisionError["AssertionError: both enabled"]
        AsyncCheck{"asynchronous &&<br/>collocate?"}
        AsyncError["AssertionError: needs disable collocation"]
    end
    
    subgraph "Derived Defaults"
        EvalBatch["eval_batch_size = -1?<br/>Set to rollout_batch_size_per_device"]
        MaxQueries["max_queries <= 0?<br/>Set to max_train"]
        EnnMaxTry["enn_max_try == -1?<br/>Set to num_ensemble"]
        RMBudget["rm_train_budget == -1?<br/>Set to math.inf"]
    end
    
    Output["Validated OATArgs"]
    
    Input --> AlgoConvert
    AlgoConvert --> AlgoCheck
    AlgoCheck -->|No| AlgoError
    AlgoCheck -->|Yes| SimPOCheck
    
    SimPOCheck -->|No| RefCheck
    SimPOCheck -->|Yes| CriticCheck
    RefCheck -->|Yes| RefSet
    RefCheck -->|No| CriticCheck
    RefSet --> CriticCheck
    
    CriticCheck -->|Yes| CriticSet
    CriticCheck -->|No| GPUAvail
    CriticSet --> GPUAvail
    
    GPUAvail --> GPUCheck
    GPUCheck -->|No| GPUError
    GPUCheck -->|Yes| FusedCheck
    
    FusedCheck -->|Yes| FusedError
    FusedCheck -->|No| PrecisionCheck
    PrecisionCheck -->|Yes| PrecisionError
    PrecisionCheck -->|No| AsyncCheck
    AsyncCheck -->|Yes| AsyncError
    AsyncCheck -->|No| EvalBatch
    
    EvalBatch --> MaxQueries
    MaxQueries --> EnnMaxTry
    EnnMaxTry --> RMBudget
    RMBudget --> Output
    
    style Input fill:#f9f9f9
    style Output fill:#f9f9f9
```

### Key Validation Rules

1. **Algorithm Conversion** ([oat/args.py:282-289]()): Converts string algorithm name to typed enum (`DAPAlgo`, `RLAlgo`, or `SFTAlgo`). Raises `ValueError` if invalid.

2. **Model Path Defaults** ([oat/args.py:291-296]()): 
   - Sets `ref_pretrain = pretrain` if None (except for SimPO)
   - Sets `critic_pretrain = pretrain` if None

3. **GPU Availability** ([oat/args.py:313-316]()): Asserts that `torch.cuda.device_count() >= args.gpus`

4. **Configuration Constraints**:
   - `use_fused_lm_head` incompatible with `zero_stage=3` ([oat/args.py:317-320]())
   - Cannot enable both `bf16` and `fp16` ([oat/args.py:321]())
   - `asynchronous=True` requires `collocate=False` ([oat/args.py:311-312]())

5. **Derived Defaults** ([oat/args.py:301-310]()): Auto-sets several parameters if not explicitly specified

6. **Exploration Constraints** ([oat/args.py:297-300]()): Validates epistemic reward model configuration

**Sources:** [oat/args.py:280-322]()

## Configuration Flow Diagram

```mermaid
graph LR
    subgraph "Input"
        Scripts["Shell Scripts<br/>examples/*.sh"]
        Manual["Manual CLI<br/>python -m oat.experiment"]
    end
    
    subgraph "Parsing"
        Tyro["tyro.cli()<br/>oat/args.py:276-277"]
        OATArgs["OATArgs Dataclass<br/>~150 parameters"]
    end
    
    subgraph "Validation"
        Validate["default_args_validation()<br/>oat/args.py:280-322"]
        EnumConvert["Algorithm enum conversion"]
        Defaults["Default value assignment"]
        Checks["Constraint validation"]
    end
    
    subgraph "Distribution"
        Interface["interface.get_program()<br/>Topology creation"]
        ActorInit["ActorBase.__init__()<br/>Actor configuration"]
        LearnerInit["LearnerBase.__init__()<br/>Learner configuration"]
        StrategyInit["DeepspeedStrategy<br/>Infrastructure setup"]
    end
    
    subgraph "Runtime Usage"
        ActorRun["Actor.step()<br/>Generation parameters"]
        LearnerRun["Learner.learn()<br/>Training parameters"]
        OracleRun["Oracle queries<br/>Oracle parameters"]
        Monitor["WandB logging<br/>Monitoring parameters"]
    end
    
    Scripts --> Tyro
    Manual --> Tyro
    Tyro --> OATArgs
    OATArgs --> Validate
    
    Validate --> EnumConvert
    EnumConvert --> Defaults
    Defaults --> Checks
    Checks --> Interface
    
    Interface --> ActorInit
    Interface --> LearnerInit
    Interface --> StrategyInit
    
    ActorInit --> ActorRun
    LearnerInit --> LearnerRun
    ActorRun --> OracleRun
    LearnerRun --> Monitor
```

This diagram shows the complete flow from CLI input through validation to runtime usage across all components.

**Sources:** [oat/args.py:1-323]()

## Usage Patterns

### Basic Training Configuration
```bash
python -m oat.experiment \
    --gpus 8 \
    --algo DPO \
    --pretrain meta-llama/Llama-2-7b-hf \
    --prompt_data your/dataset \
    --learning_rate 5e-7 \
    --beta 0.1 \
    --train_batch_size 128
```

### Collocated Training with Memory Optimization
```bash
python -m oat.experiment \
    --gpus 4 \
    --collocate \
    --vllm_sleep \
    --vllm_gpu_ratio 0.3 \
    --lora_rank 64 \
    --zero_stage 3 \
    --model_offload
```

### Exploration with Epistemic Rewards
```bash
python -m oat.experiment \
    --exp_method EnnBAITS \
    --num_ensemble 20 \
    --learn_rm \
    --rm_lr 1e-3 \
    --enn_lambda 0.5
```

For complete examples with all necessary parameters, see [Example Training Scripts](#6.1).

**Sources:** [oat/args.py:1-323]()

---

# Page: Algorithm-Specific Configuration

# Algorithm-Specific Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oat/algorithms/ppo.py](oat/algorithms/ppo.py)
- [oat/args.py](oat/args.py)
- [oat/learners/dap.py](oat/learners/dap.py)
- [oat/learners/rl.py](oat/learners/rl.py)

</details>



This page documents configuration parameters specific to individual learning algorithms in the OAT framework. For general configuration parameters shared across all algorithms, see [OATArgs Reference](#5.1). For practical examples of using these configurations in training scripts, see [Example Training Scripts](#6.1).

Each algorithm in OAT (PPO, DPO, IPO, SimPO, SFT, etc.) has its own specialized hyperparameters that control learning behavior, loss computation, and optimization strategies. These parameters are organized through a configuration inheritance system where algorithm-specific argument classes extend the base `OATArgs` class.

---

## Configuration Class Hierarchy

The OAT framework uses a hierarchical configuration system where algorithm-specific parameter classes extend the base `OATArgs` class:

```mermaid
graph TB
    OATArgs["OATArgs<br/>(Base Configuration)"]
    PPOArgs["PPOArgs<br/>(PPO-specific)"]
    
    OATArgs --> PPOArgs
    
    OATArgs --> DAPLearner["DAPLearner<br/>(Uses DAPAlgo enum)"]
    OATArgs --> RLLearner["RLLearner<br/>(Uses RLAlgo enum)"]
    OATArgs --> SFTLearner["SFTLearner<br/>(Uses SFTAlgo enum)"]
    
    DAPLearner --> DPO["DPO"]
    DAPLearner --> IPO["IPO"]
    DAPLearner --> SimPO["SimPO"]
    DAPLearner --> SLiC["SLiC"]
    DAPLearner --> LR_DPO["LR_DPO"]
    DAPLearner --> BNF["BNF"]
    
    RLLearner --> PPO["PPO"]
    PPOArgs --> PPO
    
    SFTLearner --> SFT["SFT"]
```

**Sources:** [oat/args.py:25-275](), [oat/algorithms/ppo.py:52-115]()

---

## Algorithm Selection and Validation

The `algo` parameter in `OATArgs` determines which learning algorithm to use. The framework validates the algorithm selection and converts string names to typed enumerations:

**Algorithm Types:**

| Enum Class | Algorithms | Purpose |
|------------|-----------|---------|
| `DAPAlgo` | DPO, IPO, SimPO, SLiC, LR_DPO, BNF | Direct Alignment from Preferences |
| `RLAlgo` | PPO | Reinforcement Learning |
| `SFTAlgo` | SFT | Supervised Fine-Tuning |

**Validation Process:**

```mermaid
graph LR
    CLI["CLI: --algo DPO"] --> Validation["default_args_validation()"]
    Validation --> TryDAP["Try DAPAlgo.DPO"]
    Validation --> TryRL["Try RLAlgo.DPO"]
    Validation --> TrySFT["Try SFTAlgo.DPO"]
    
    TryDAP -->|"Success"| SetAlgo["args.algo = DAPAlgo.DPO"]
    TryRL -->|"Fail"| Continue["Continue"]
    TrySFT -->|"Fail"| Error["Raise ValueError"]
    
    SetAlgo --> RefModel["Set ref_pretrain if needed"]
    SetAlgo --> CriticModel["Set critic_pretrain"]
```

**Sources:** [oat/args.py:280-322]()

---

## PPO-Specific Configuration

PPO (Proximal Policy Optimization) has the most extensive set of algorithm-specific parameters, defined in the `PPOArgs` class:

### Core PPO Parameters

```mermaid
graph TB
    subgraph "Training Loop Control"
        num_ppo_epochs["num_ppo_epochs<br/>Default: 1<br/>Epochs per learning round"]
    end
    
    subgraph "Clipping & Regularization"
        cliprange["cliprange<br/>Default: 0.2<br/>Policy ratio clipping"]
        cliprange_value["cliprange_value<br/>Default: 0.2<br/>Value function clipping"]
        kl_penalty_coef["kl_penalty_coef<br/>Default: 0<br/>KL divergence penalty"]
    end
    
    subgraph "Advantage Computation"
        gamma["gamma<br/>Default: 1.0<br/>Discount factor"]
        lam["lam<br/>Default: 1.0<br/>GAE lambda"]
        whiten_adv["whiten_adv<br/>Default: False<br/>Normalize advantages"]
    end
    
    subgraph "Critic Training"
        vf_coef["vf_coef<br/>Default: 1.0<br/>Value loss coefficient"]
    end
```

### PPO Configuration Table

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `num_ppo_epochs` | `int` | 1 | Number of SGD epochs over collected data per learning round |
| `whiten_rewards` | `bool` | False | Whether to normalize rewards across batch |
| `kl_penalty_coef` | `float` | 0 | Coefficient for KL penalty in reward function (pseudo-rewards) |
| `non_stop_penalty` | `float` | 0 | Penalty for responses not containing EOS token |
| `non_stop_fixed_reward` | `Optional[float]` | None | Override reward for non-terminated responses |
| `reinforce_update` | `bool` | False | Use simple REINFORCE (no clipping) |
| `ignore_no_eos` | `bool` | False | Exclude non-terminated sequences from loss |
| `whiten_adv` | `bool` | False | Normalize advantages via whitening |
| `reward_scale` | `float` | 1.0 | Multiplicative scaling of environment rewards |
| `tis_c` | `Optional[float]` | 2.0 | Truncated importance sampling threshold for vLLM/DeepSpeed precision mismatch |
| `cliprange` | `float` | 0.2 | PPO clipping range for policy ratio |
| `vf_coef` | `float` | 1.0 | Value function loss coefficient |
| `cliprange_value` | `float` | 0.2 | Clipping range for value function |
| `gamma` | `float` | 1.0 | Discount factor for future rewards |
| `lam` | `float` | 1.0 | Lambda parameter for Generalized Advantage Estimation (GAE) |

**Sources:** [oat/algorithms/ppo.py:52-115]()

### Critic Type Configuration

The `critic_type` parameter (in base `OATArgs`) determines the advantage computation method:

```mermaid
graph TB
    critic_type{"critic_type"}
    
    critic_type -->|"ppo"| PPOCritic["Learn Critic Network<br/>GAE Advantages<br/>Token-level values"]
    critic_type -->|"grpo"| GRPO["Group-Relative Policy Optimization<br/>MC advantages<br/>Group normalization"]
    critic_type -->|"drgrpo"| DrGRPO["Dr. GRPO (Debiased)<br/>MC advantages<br/>Constant normalizer"]
    
    PPOCritic --> CreateCritic["Initialize Critic model<br/>critic_optimizer<br/>critic_scheduler"]
    GRPO --> NoModel["self.critic = None<br/>Monte Carlo returns"]
    DrGRPO --> NoModel
    
    PPOCritic --> GAE["compute_ppo_advantages()<br/>Uses gamma and lam"]
    GRPO --> MC["compute_monte_carlo_advantages()<br/>Group std normalization"]
    DrGRPO --> MC2["compute_monte_carlo_advantages()<br/>Constant normalizer"]
```

**Implementation Details:**
- **PPO**: Full online critic learning with GAE [oat/algorithms/ppo.py:306-342]()
- **GRPO**: Group-relative advantages normalized by group standard deviation [oat/algorithms/ppo.py:344-358]()
- **Dr. GRPO**: Uses `masked_sum` with constant normalizer instead of `masked_mean` [oat/algorithms/ppo.py:220-224]()

**Sources:** [oat/args.py:112](), [oat/learners/rl.py:72-119](), [oat/algorithms/ppo.py:216-224](), [oat/algorithms/ppo.py:306-358]()

### KL Regularization in PPO

When `kl_penalty_coef > 0`, PPO uses a reference model to add KL divergence penalties as pseudo-rewards:

```mermaid
sequenceDiagram
    participant Learner as PPOLearner
    participant RefModel as Reference Model
    participant Rewards as Reward Computation
    
    Learner->>RefModel: Forward pass (with torch.no_grad)
    RefModel-->>Learner: ref_logps
    
    Learner->>Learner: Compute logps from current policy
    
    Learner->>Rewards: kl_rewards = -kl_penalty_coef * (logps - ref_logps)
    Rewards->>Rewards: rewards[eos_indices] += final_rewards
    
    Note over Rewards: Combined KL penalty and task rewards
```

**Sources:** [oat/algorithms/ppo.py:428-453](), [oat/learners/rl.py:45-70]()

---

## DAP-Specific Configuration (Direct Alignment from Preferences)

Direct Alignment algorithms (DPO, IPO, SimPO, etc.) share a common set of configuration parameters defined in base `OATArgs`:

### DAP Algorithm Parameters

| Parameter | Type | Default | Used By | Description |
|-----------|------|---------|---------|-------------|
| `beta` | `float` | 0.1 | DPO, IPO, SLiC, SimPO | Inverse temperature parameter for preference model |
| `label_smoothing` | `float` | 0.0 | DPO, SimPO | cDPO label smoothing coefficient |
| `gamma_beta_ratio` | `float` | 0.5 | SimPO | Ratio of reward margin to beta |
| `dpo_positive_lambda` | `float` | 0.0 | DPO | DPO-Positive coefficient for positive data weighting |
| `sft_weight` | `float` | 0.0 | DPO | Coefficient for additional SFT loss on chosen responses |
| `len_reg_alpha` | `float` | 0.0 | LR_DPO | Length regularization coefficient |

**Sources:** [oat/args.py:83-93]()

### Algorithm-Specific Loss Functions

The DAP learner instantiates different loss functions based on the selected algorithm:

```mermaid
graph TB
    algo{"args.algo"}
    
    algo -->|"DPO, IPO, SLiC, LR_DPO"| DPOLoss["DPOLoss<br/>- beta<br/>- label_smoothing<br/>- dpo_positive_lambda<br/>- len_reg_alpha<br/>- sft_weight<br/>- dap_algo"]
    
    algo -->|"SimPO"| SimPOLoss["SimPOLoss<br/>- beta<br/>- gamma_beta_ratio<br/>- label_smoothing"]
    
    algo -->|"BNF"| BNFLoss["BNFLoss<br/>(Binary Noise)"]
    
    algo -->|"SFT"| NoLoss["No preference loss<br/>(SFT only)"]
    
    DPOLoss --> RefModel["Requires reference_model"]
    SimPOLoss --> NoRef["Reference-free"]
    BNFLoss --> RefModel
    NoLoss --> NoRef
```

**Sources:** [oat/learners/dap.py:73-89]()

### Reference Model Handling

DAP algorithms determine reference model requirements during initialization:

```mermaid
graph LR
    Init["DAPLearner._init()"] --> CheckAlgo{"algo in [SimPO, SFT]?"}
    
    CheckAlgo -->|"Yes"| NoRef["self.ref_model = None<br/>Reference-free learning"]
    CheckAlgo -->|"No"| LoadRef["Load LLM(args.ref_pretrain)<br/>Freeze model (disable_dropout)"]
    
    LoadRef --> Prepare["strategy.prepare()<br/>Wrap both models"]
    NoRef --> PrepareSingle["strategy.prepare()<br/>Wrap policy only"]
```

**Sources:** [oat/learners/dap.py:43-71]()

### DPO Variant Behaviors

Different DPO variants modify loss computation and log probability aggregation:

| Algorithm | Average Log Prob | Loss Function | Special Features |
|-----------|------------------|---------------|------------------|
| DPO | No (sum) | Standard DPO loss | Token-level log probs summed |
| IPO | Yes (average) | Modified DPO loss | Per-sequence averaged log probs |
| SimPO | Yes (average) | Reference-free loss | No reference model needed |
| SLiC | No (sum) | Calibrated loss | Standard summation |
| LR_DPO | Yes (average) | Length-regularized | Penalty on response length |
| BNF | N/A (token-level) | Binary noise feedback | Entropy computation |

**Implementation:** The `average_log_prob` flag in `get_batch_logps` determines aggregation:

```python
if average_log_prob:
    return (target_logps * completion_masks).sum(-1) / length, completion_masks
else:
    return (target_logps * completion_masks).sum(-1), completion_masks
```

**Sources:** [oat/learners/dap.py:347-375](), [oat/learners/dap.py:285-315]()

---

## SFT-Specific Configuration

Supervised Fine-Tuning has minimal algorithm-specific configuration:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `sft_sum_loss` | `bool` | False | Sum loss over tokens instead of mean |

**Loss Computation:** SFT uses standard causal language modeling loss without preference modeling. When combined with DAP algorithms via `sft_weight > 0`, an auxiliary SFT loss can be added to DPO training.

**Sources:** [oat/args.py:80]()

---

## Exploration Algorithm Configuration

For active exploration methods (SEA, APL, XPO), additional configuration controls epistemic reward models:

### Epistemic Reward Model Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `num_ensemble` | `int` | 20 | Number of reward models in ensemble |
| `enn_max_try` | `int` | -1 | Maximum exploration attempts (defaults to `num_ensemble`) |
| `enn_lambda` | `float` | 0.5 | Exploration-exploitation tradeoff coefficient |
| `learn_rm` | `bool` | False | Enable online epistemic RM learning |
| `rm_lr` | `float` | 1e-3 | Learning rate for reward model |
| `rm_wd` | `float` | 5e-5 | Weight decay for reward model |
| `rm_hidden_dim` | `int` | 128 | Hidden dimension for RM head |
| `rm_act_fn` | `str` | "relu" | Activation function for RM |
| `rm_sgd_steps` | `int` | 5 | SGD steps per RM update |
| `rm_fixed_reg` | `bool` | False | Use fixed regularization in RM |
| `rm_train_budget` | `int` | -1 | Maximum RM training queries |
| `rm_backbone` | `str` | "llm-blender/PairRM-hf" | Pretrained backbone for RM |
| `learn_rm_only` | `bool` | False | Train only RM without policy updates |
| `rm_pretrain` | `str` | "" | Path to pretrained RM checkpoint |
| `encoding_dim` | `int` | 2048 | Encoding dimension for RM |

### Exploration Methods

| Method | Description | Configuration |
|--------|-------------|---------------|
| `EnnBAITS` | Epistemic Neural Network Best Arm Identification with Thompson Sampling | Requires `num_ensemble`, `enn_max_try` |
| `EnnEETS` | Epistemic Exploitation-Exploration Thompson Sampling | Uses `enn_lambda` for tradeoff |
| `EnnUncertainty` | Pure uncertainty-based exploration | Based on ensemble disagreement |
| `EnnPassive` | Passive ensemble learning | No active selection |

### Mixed Preference Learning (Dyna)

SEA's model-based rollout configuration:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model_rollout` | `bool` | False | Enable model-based preference generation |
| `max_model_data_ratio` | `float` | 0.3 | Maximum ratio of synthetic to real data |
| `burn_in_period` | `int` | 5 | Initial rounds before model rollout |
| `pure_model_based` | `bool` | False | Use only model-generated preferences |
| `model_data_strategy` | `Literal["random"]` | "random" | Strategy for sampling model data |

**Sources:** [oat/args.py:114-150]()

---

## Configuration Validation and Defaults

The `default_args_validation` function enforces consistency and sets intelligent defaults:

```mermaid
graph TB
    Validate["default_args_validation()"] --> AlgoConvert["Convert algo string to enum"]
    
    AlgoConvert --> RefCheck{"SimPO or SFT?"}
    RefCheck -->|"Yes"| NoRef["Keep ref_pretrain = None"]
    RefCheck -->|"No"| SetRef["ref_pretrain = pretrain<br/>(if not specified)"]
    
    SetRef --> CriticCheck["critic_pretrain = pretrain<br/>(if not specified)"]
    NoRef --> CriticCheck
    
    CriticCheck --> RMCheck{"learn_rm enabled?"}
    RMCheck -->|"Yes"| AssertExplore["Assert exp_method != 'no'<br/>Assert rm_pretrain == ''"]
    RMCheck -->|"No"| Continue["Continue validation"]
    
    AssertExplore --> GPUCheck["Check GPU availability<br/>torch.cuda.device_count()"]
    Continue --> GPUCheck
    
    GPUCheck --> ZeroCheck{"use_fused_lm_head and<br/>zero_stage == 3?"}
    ZeroCheck -->|"Yes"| Error["Raise ValueError"]
    ZeroCheck -->|"No"| PrecisionCheck{"bf16 and fp16?"}
    
    PrecisionCheck -->|"Both True"| Error2["Raise ValueError"]
    PrecisionCheck -->|"OK"| Success["Return validated args"]
```

**Key Validation Rules:**
1. Algorithm name must be valid in `DAPAlgo`, `RLAlgo`, or `SFTAlgo`
2. Reference model defaults to policy model unless SimPO/SFT
3. Critic model defaults to policy model
4. Exploration requires `exp_method != "no"` and empty `rm_pretrain`
5. Fused LM head incompatible with ZeRO-3
6. Cannot enable both bf16 and fp16

**Sources:** [oat/args.py:280-322]()

---

## Algorithm-Specific Code Paths

The algorithm selection affects multiple components during runtime:

```mermaid
graph TB
    ArgsAlgo["args.algo<br/>(enum value)"]
    
    ArgsAlgo --> LearnerInit["Learner._init()"]
    
    LearnerInit --> CheckType{"Algorithm type?"}
    
    CheckType -->|"DAPAlgo"| DAPInit["DAPLearner._init()<br/>- Load ref_model (if needed)<br/>- Create DPOLoss/SimPOLoss/BNFLoss"]
    
    CheckType -->|"RLAlgo"| RLInit["RLLearner._init()<br/>- Load ref_model (if KL)<br/>- Create critic (if PPO)"]
    
    CheckType -->|"SFTAlgo"| SFTInit["SFTLearner._init()<br/>- No ref_model<br/>- No special loss"]
    
    DAPInit --> Dataset1["PreferenceDataset"]
    RLInit --> Dataset2["TransitionDataset"]
    SFTInit --> Dataset3["TrajectoryDataset"]
    
    Dataset1 --> Learn1["DAPLearner.learn()<br/>concatenated_forward()<br/>get_batch_logps()"]
    Dataset2 --> Learn2["RLLearner.learn()<br/>compute_advantages()<br/>policy gradient"]
    Dataset3 --> Learn3["SFTLearner.learn()<br/>standard LM loss"]
```

**Sources:** [oat/learners/dap.py:40-92](), [oat/learners/rl.py:41-122](), [oat/algorithms/ppo.py:215-241]()

---

## Configuration Example Patterns

### PPO with KL Regularization

```python
# In shell script or CLI
python -m oat.experiment.main \
    --algo PPO \
    --beta 0.01 \
    --kl_penalty_coef 0.05 \
    --num_ppo_epochs 2 \
    --gamma 0.99 \
    --lam 0.95 \
    --cliprange 0.2 \
    --vf_coef 1.0 \
    --critic_type ppo
```

### DPO with SFT Auxiliary Loss

```python
python -m oat.experiment.main \
    --algo DPO \
    --beta 0.1 \
    --sft_weight 0.5 \
    --label_smoothing 0.1 \
    --ref_pretrain path/to/ref/model
```

### SimPO (Reference-Free)

```python
python -m oat.experiment.main \
    --algo SimPO \
    --beta 2.0 \
    --gamma_beta_ratio 1.0 \
    # ref_pretrain not needed
```

### GRPO (Group-Relative)

```python
python -m oat.experiment.main \
    --algo PPO \
    --critic_type grpo \
    --num_samples 8 \
    --whiten_adv False \
    # No critic network trained
```

**Sources:** [oat/args.py:25-275](), [oat/algorithms/ppo.py:52-115]()

---

## Summary Table: Algorithm Configuration Matrix

| Algorithm | Key Parameters | Reference Model | Critic Model | Data Type |
|-----------|----------------|-----------------|--------------|-----------|
| **DPO** | `beta`, `label_smoothing`, `sft_weight` | Required | Not used | `PreferenceData` |
| **IPO** | `beta` (average_log_prob=True) | Required | Not used | `PreferenceData` |
| **SimPO** | `beta`, `gamma_beta_ratio` | Not used | Not used | `PreferenceData` |
| **SLiC** | `beta` | Required | Not used | `PreferenceData` |
| **LR_DPO** | `beta`, `len_reg_alpha` | Required | Not used | `PreferenceData` |
| **BNF** | None (uses entropy) | Required | Not used | `PreferenceData` |
| **PPO** | `cliprange`, `gamma`, `lam`, `num_ppo_epochs` | Optional (KL) | Optional | `TransitionData` |
| **GRPO** | `num_samples`, `whiten_adv` | Optional (KL) | Not used | `TransitionData` |
| **Dr. GRPO** | `num_samples`, `generate_max_length` | Optional (KL) | Not used | `TransitionData` |
| **SFT** | `sft_sum_loss` | Not used | Not used | `TrajectoryData` |

**Sources:** [oat/args.py:70-115](), [oat/algorithms/ppo.py:52-115](), [oat/learners/dap.py:73-89]()

---

# Page: Running Experiments

# Running Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [benchmark/pythia_oat.sh](benchmark/pythia_oat.sh)
- [k8s/README.md](k8s/README.md)
- [pyproject.toml](pyproject.toml)

</details>



This page provides a practical guide to running experiments with OAT. It covers the basic experiment launch workflow, command-line interface, deployment configurations, and common usage patterns. For detailed example scripts, see [Example Training Scripts](#6.1). For debugging techniques, see [Dry Run and Debugging](#6.2). For evaluation and monitoring, see [Evaluation and Monitoring](#6.3).

## Basic Experiment Launch

All OAT experiments are launched through the main entry point `oat.experiment.main`. The basic command structure is:

```bash
python -m oat.experiment.main \
    --gpus <num_gpus> \
    --algo <algorithm> \
    --pretrain <model_path> \
    --prompt-data <dataset_path> \
    [additional arguments...]
```

**Experiment Execution Flow**

```mermaid
sequenceDiagram
    participant CLI as "CLI Arguments"
    participant OATArgs as "OATArgs"
    participant get_program as "get_program()"
    participant Launchpad as "Launchpad"
    participant Actor as "Actor Nodes"
    participant Learner as "Learner Nodes"
    participant WandB as "WandB Logging"
    
    CLI->>OATArgs: "Parse arguments"
    OATArgs->>OATArgs: "default_args_validation()"
    OATArgs->>get_program: "Create topology"
    get_program->>Launchpad: "lp.Program()"
    
    get_program->>Actor: "Create actor nodes"
    get_program->>Learner: "Create learner nodes"
    
    Launchpad->>Actor: "Launch processes"
    Launchpad->>Learner: "Launch processes"
    
    loop "Training Loop"
        Learner->>Actor: "collect_feedback()"
        Actor->>Learner: "Return data"
        Learner->>Learner: "learn()"
        Learner->>Actor: "sync_params()"
        Learner->>WandB: "Log metrics"
    end
    
    Learner->>Learner: "save_model()"
```

Sources:
- [oat/experiment/main.py]()
- [oat/args.py]()
- [oat/experiment/interface.py]()

## Common Usage Patterns

### Quick Start: 2-GPU Online DPO

Minimal setup for testing with 2 GPUs using collocated mode:

```bash
python -m oat.experiment.main \
    --gpus 2 \
    --collocate \
    --dap-algo DPO \
    --beta 0.1 \
    --preference-oracle pairrm \
    --pretrain trl-lib/pythia-1b-deduped-tldr-sft \
    --prompt-data lkevinzc/tldr-with-sft-reference \
    --max-train 5000 \
    --use-wb
```

Sources:
- [README.md:52-59]()

### Math Reasoning with Dr.GRPO

Single-file implementation for R1-Zero-like training:

```bash
python -m oat.experiment.run_math_rl \
    --gpus 8 \
    --collocate \
    --rl-algo DRGRPO \
    --pretrain Qwen/Qwen2.5-Math-1.5B-Instruct \
    --prompt-data lighteval/MATH \
    --use-wb
```

Sources:
- [README.md:54]()
- [oat/experiment/run_math_rl.py]()

### Multi-Turn SFT

Training on conversational data:

```bash
python -m oat.experiment.main \
    --gpus 4 \
    --sft-algo SFT \
    --pretrain meta-llama/Llama-3.1-8B-Instruct \
    --prompt-data HuggingFaceH4/ultrachat_200k \
    --apply-chat-template \
    --max-train 10000
```

Sources:
- [README.md:56]()

### Offline Training Mode

For offline training on pre-collected data, set `--sync-params-every` to a large value:

```bash
python -m oat.experiment.main \
    --gpus 8 \
    --dap-algo DPO \
    --sync-params-every 999999 \
    --pretrain <model> \
    --prompt-data <dataset> \
    --max-train 50000
```

This prevents parameter synchronization between actor and learner, effectively converting online training to offline mode.

Sources:
- [README.md:28]()

## Command-Line Interface

### Core Configuration Groups

OAT uses `OATArgs` as the central configuration class. Arguments are organized into several logical groups:

| Argument Group | Key Parameters | Description |
|----------------|----------------|-------------|
| **Resources** | `--gpus`, `--collocate`, `--num-nodes` | GPU allocation and process distribution |
| **Algorithm** | `--dap-algo`, `--rl-algo`, `--sft-algo` | Algorithm selection (DPO, PPO, SFT, etc.) |
| **Model** | `--pretrain`, `--lora-rank`, `--ref-offload` | Model paths and configurations |
| **Data** | `--prompt-data`, `--input-key`, `--max-train` | Dataset configuration |
| **Training** | `--train-batch-size`, `--lr`, `--max-epochs` | Training hyperparameters |
| **Oracle** | `--preference-oracle`, `--reward-oracle` | Oracle type and configuration |
| **Infrastructure** | `--zero-stage`, `--bf16`, `--gradient-checkpointing` | DeepSpeed and optimization settings |
| **Monitoring** | `--use-wb`, `--wb-project`, `--eval-steps` | Logging and evaluation |

**Argument Validation Flow**

```mermaid
graph TB
    CLI["CLI Arguments"] --> Parser["tyro.cli(OATArgs)"]
    Parser --> Validator["default_args_validation()"]
    
    Validator --> CheckGPU["Check GPU availability"]
    Validator --> SetDefaults["Set default paths"]
    Validator --> ValidateAlgo["Validate algorithm config"]
    
    CheckGPU --> AlgoEnum["Convert to Algorithm Enum"]
    SetDefaults --> AlgoEnum
    ValidateAlgo --> AlgoEnum
    
    AlgoEnum --> DAPAlgo["DAPAlgo.DPO/SimPO/etc"]
    AlgoEnum --> RLAlgo["RLAlgo.PPO/GRPO/etc"]
    AlgoEnum --> SFTAlgo["SFTAlgo.SFT"]
    
    DAPAlgo --> Interface["interface.get_program()"]
    RLAlgo --> Interface
    SFTAlgo --> Interface
```

Sources:
- [oat/args.py]()
- [oat/types.py]()
- [oat/utils/data.py]()

### Essential Arguments

**Algorithm Selection:**
```bash
--dap-algo {DPO,SimPO,IPO,SLiC,LR_DPO,BNF}  # Direct alignment from preferences
--rl-algo {PPO,GRPO,DRGRPO}                  # Reinforcement learning
--sft-algo SFT                                # Supervised fine-tuning
```

**Resource Allocation:**
```bash
--gpus <N>                    # Total number of GPUs
--collocate                   # Run actors and learners on same GPUs
--vllm-gpu-ratio <0.0-1.0>   # GPU memory ratio for vLLM (when collocated)
```

**Model Configuration:**
```bash
--pretrain <path_or_hf_id>   # Pretrained model
--lora-rank <N>              # Enable LoRA with specified rank
--lora-alpha <N>             # LoRA scaling parameter
```

**Training Settings:**
```bash
--train-batch-size <N>               # Total batch size across all GPUs
--train-batch-size-per-device <N>    # Per-device batch size
--lr <float>                         # Learning rate
--max-train <N>                      # Maximum training samples
--max-epochs <N>                     # Maximum epochs
--sync-params-every <N>              # Parameter sync frequency (1=online, large=offline)
```

Sources:
- [oat/args.py]()
- [README.md]()

## Deployment Modes

OAT supports three deployment modes optimized for different hardware configurations and performance requirements.

**Deployment Mode Comparison**

```mermaid
graph TB
    subgraph Collocate["--collocate (Default)"]
        C_GPU["GPU 0-N"]
        C_Actor["Actor (vLLM)"]
        C_Learner["Learner (DeepSpeed)"]
        
        C_GPU --> C_Actor
        C_GPU --> C_Learner
        C_Actor -.IPC.-> C_Learner
    end
    
    subgraph Split["Split Mode (--gpus N, no --collocate)"]
        S_GPU1["GPU 0 to N/2-1"]
        S_GPU2["GPU N/2 to N-1"]
        S_Actor["Actor (vLLM)"]
        S_Learner["Learner (DeepSpeed)"]
        
        S_GPU1 --> S_Actor
        S_GPU2 --> S_Learner
        S_Actor -.IPC.-> S_Learner
    end
    
    subgraph Async["--asynchronous"]
        A_Actor["Actor (vLLM)"]
        A_Learner["Learner (DeepSpeed)"]
        A_Collector["AsyncFeedbackCollector"]
        
        A_Actor -.async IPC.-> A_Collector
        A_Collector -.async.-> A_Learner
    end
```

### Mode 1: Collocated (Memory Efficient)

Both actors and learners share the same GPUs. This mode is memory-efficient for smaller models.

```bash
python -m oat.experiment.main \
    --gpus 8 \
    --collocate \
    --vllm-gpu-ratio 0.4 \
    ...
```

**Resource Allocation:**
- vLLM uses `vllm-gpu-ratio` of GPU memory (default: 0.4)
- DeepSpeed uses remaining memory
- Useful for 1B-3B models

Sources:
- [benchmark/pythia_oat.sh:18-51]()

### Mode 2: Split (Performance Optimized)

Actors and learners run on separate GPUs for maximum performance.

```bash
python -m oat.experiment.main \
    --gpus 8 \
    ...  # No --collocate flag
```

**Resource Allocation:**
- First N/2 GPUs: Actors (vLLM)
- Last N/2 GPUs: Learners (DeepSpeed)
- Recommended for 7B+ models

Sources:
- [benchmark/pythia_oat.sh:54-86]()

### Mode 3: Asynchronous (Throughput Optimized)

Enables asynchronous data collection for higher throughput.

```bash
python -m oat.experiment.main \
    --asynchronous \
    ...
```

**Behavior:**
- Actors generate data asynchronously from learner training
- Uses `AsyncFeedbackCollector` instead of `FeedbackCollector`
- Higher throughput, slightly more off-policy

Sources:
- [oat/experiment/interface.py]()
- [oat/learners/feedback_collector.py]()

## Remote Oracle Setup

For larger reward models or distributed deployments, OAT supports remote oracle services using HTTP communication.

**Remote Oracle Architecture**

```mermaid
sequenceDiagram
    participant Actor as "Actor"
    participant RemoteRMOracle as "RemoteRMOracle"
    participant HTTPClient as "httpx.AsyncClient"
    participant MosecServer as "Mosec Server"
    participant RewardModel as "Reward Model"
    
    Actor->>RemoteRMOracle: "get_feedback()"
    RemoteRMOracle->>HTTPClient: "POST /get_feedback"
    HTTPClient->>MosecServer: "HTTP Request"
    MosecServer->>RewardModel: "Forward batch"
    RewardModel->>MosecServer: "Scores/Preferences"
    MosecServer->>HTTPClient: "JSON Response"
    HTTPClient->>RemoteRMOracle: "Parse response"
    RemoteRMOracle->>Actor: "Return feedback"
```

**Setup Steps:**

1. **Start Remote Oracle Server:**
```bash
python -m oat.oracles.remote.server \
    --remote-rm-model <model_name> \
    --cuda-devices 0,1,2,3
```

2. **Configure Experiment to Use Remote Oracle:**
```bash
python -m oat.experiment.main \
    --preference-oracle remote \
    --remote-rm-url http://0.0.0.0:8000 \
    --remote-rm-client-workers 8 \
    ...
```

**Kubernetes Deployment:**

For cluster deployments, you can create a service with a cluster IP:

```bash
kubectl create -f k8s/rm-service.yaml
# Use in experiments: --remote-rm-url http://remote-rm
```

Sources:
- [oat/oracles/remote/server.py]()
- [oat/oracles/remote/client.py]()
- [k8s/README.md]()
- [benchmark/pythia_oat.sh:23-24]()

## Oracle Configuration

OAT supports multiple oracle types for different feedback mechanisms:

### Preference Oracles (Pairwise Comparisons)

| Oracle Type | Usage | Description |
|------------|-------|-------------|
| `pairrm` | `--preference-oracle pairrm` | Lightweight PairRM model (runs on actor GPUs) |
| `remote` | `--preference-oracle remote --remote-rm-url <url>` | Remote reward model service |
| `ensemble` | `--preference-oracle ensemble` | Ensemble of multiple reward models |
| `llm_as_judge` | `--preference-oracle llm_as_judge --llm-judge-model <model>` | LLM-based pairwise ranking |

### Reward Oracles (Scalar Rewards)

| Oracle Type | Usage | Description |
|------------|-------|-------------|
| `countdown` | `--reward-oracle countdown` | Verifiable math reasoning rewards |
| `code_exec` | `--reward-oracle code_exec` | Code execution verification |
| `auto_rm` | `--reward-oracle auto --auto-rm-type <type>` | General-purpose reward model |

**Oracle Selection in Code:**

```mermaid
graph LR
    OATArgs["OATArgs"] --> PreferenceOracle["preference_oracle field"]
    OATArgs --> RewardOracle["reward_oracle field"]
    
    PreferenceOracle --> ActorInit["Actor.__init__()"]
    RewardOracle --> ActorInit
    
    ActorInit --> CreateOracle["_create_oracle()"]
    
    CreateOracle --> PairRM["PairRMOracle"]
    CreateOracle --> Remote["RemoteRMOracle"]
    CreateOracle --> LLMJudge["LLMasJudgeOracle"]
    CreateOracle --> Countdown["CountdownOracle"]
```

Sources:
- [oat/oracles/]()
- [oat/args.py]()
- [oat/actors/base.py]()

## Memory Optimization Flags

For large models, OAT provides several memory optimization options:

| Flag | Effect | When to Use |
|------|--------|-------------|
| `--gradient-checkpointing` | Trades computation for memory | Large models (>7B) |
| `--ref-offload` | Offloads reference model to CPU | When GPU memory is tight |
| `--adam-offload` | Offloads optimizer states to CPU | DeepSpeed Zero-2/3 with large models |
| `--zero-stage {0,2,3}` | DeepSpeed ZeRO optimization level | 0=disabled, 2=optimizer, 3=model+optimizer |
| `--vllm-gpu-ratio <0.0-1.0>` | GPU memory fraction for vLLM | Collocated mode only |
| `--bf16` / `--fp16` | Mixed precision training | Always recommended (see Precision RL) |

**Memory Optimization Example (7B model):**
```bash
python -m oat.experiment.main \
    --gpus 8 \
    --gradient-checkpointing \
    --ref-offload \
    --zero-stage 2 \
    --adam-offload \
    --bf16 \
    --pretrain meta-llama/Llama-2-7b-hf \
    ...
```

Sources:
- [oat/args.py]()
- [oat/utils/deepspeed.py]()
- [benchmark/pythia_oat.sh:135-163]()
- [README.md:15]()

## Performance Monitoring and Evaluation

OAT integrates with Weights & Biases for experiment tracking and visualization. Key metrics are logged during training and evaluation.

To enable W&B logging, use the following arguments:
```
--use-wb --wb-project <project_name> --wb-run-name <run_name>
```

For evaluation during training, configure the evaluation settings:
```
--eval-data <dataset> --eval-split <split> --eval-steps <frequency>
```

The system performs both online evaluation during training and final evaluation of the trained model.

## Conclusion

This page covered the key aspects of running experiments and benchmarking with OAT. By following the examples and guidelines provided, you can configure and run your own alignment experiments with different models, algorithms, and deployment strategies. For more details on specific components, refer to the related wiki pages on [Learning Algorithms](#2), [Actors](#3), [Oracles](#4), and [Training Infrastructure](#5).

---

# Page: Example Training Scripts

# Example Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [benchmark/pythia_oat.sh](benchmark/pythia_oat.sh)
- [examples/math_rl_lora.sh](examples/math_rl_lora.sh)
- [k8s/README.md](k8s/README.md)
- [oat/experiment/run_math_rl.py](oat/experiment/run_math_rl.py)
- [pyproject.toml](pyproject.toml)

</details>



This page provides detailed examples of how to use the Open Alignment Toolkit (OAT) in practical scenarios. It demonstrates concrete implementations of the Actor-Learner-Oracle architecture described in [Architecture](#1.1) for specific tasks. For information about running and configuring experiments, see [Running Experiments](#6.2).

## Mathematical Reasoning with Countdown Task

One of the showcase examples in OAT is training a language model to solve mathematical reasoning problems using the Countdown task.

### Countdown Task Overview

The Countdown task is a mathematical puzzle where:
1. You are given a set of numbers and a target number
2. You must use arithmetic operations (+, -, *, /) to reach the target
3. Each number can be used at most once
4. All intermediate calculations must yield positive numbers

For example, given numbers [2, 3, 5, 10] and target 42, a valid solution might be: `(10 - 2) * 5 + 3 = 43`.

### Implementation Architecture

The following diagram shows how the Countdown task is implemented using OAT's architecture:

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Mathematical Problem<br>e.g. 'Use numbers [2,3,5,10]<br>to reach target 42'"] -->|"Prompt"| B["PPO Actor Input"]
    end
    
    subgraph "OAT Framework Components"
        B -->|"Processes"| C["ZeroMathActor"]
        C -->|"Generates Solution"| D["LLM Output<br>e.g. '<answer>(10-2)*5+3</answer>'"]
        D -->|"Evaluated by"| E["CountdownOracle"]
        E -->|"Reward Signal"| F["PPOLearner"]
        F -->|"Model Update"| C
    end
    
    subgraph "Evaluation Pipeline"
        E -->|"Calls"| G["extract_solution()"]
        G -->|"Extracts"| H["Equation String"]
        H -->|"Validated by"| I["validate_equation()"]
        I -->|"Evaluated by"| J["evaluate_equation()"]
        J -->|"Scored by"| K["compute_score()"]
    end
```

Sources: [examples/r1_zero_math.py:22-57](), [oat/oracles/countdown.py:129-148]()

### Code Structure

The implementation consists of two main components:

```mermaid
classDiagram
    class "ActorBase" {
        +generate()
        +update_weight()
    }
    class "PPOActor" {
        +step()
    }
    class "ZeroMathActor" {
        +oracle: CountdownOracle
    }
    
    class "RewardOracleBase" {
        +get_reward()
    }
    class "PreferenceOracleBase" {
        +compare()
    }
    class "CountdownOracle" {
        +get_reward()
        +compare()
    }
    
    "ActorBase" <|-- "PPOActor"
    "PPOActor" <|-- "ZeroMathActor"
    "RewardOracleBase" <|-- "CountdownOracle"
    "PreferenceOracleBase" <|-- "CountdownOracle"
    
    "ZeroMathActor" --> "CountdownOracle" : uses
```

Sources: [examples/r1_zero_math.py:23-57](), [oat/oracles/countdown.py:129-163]()

### Implementation Details

#### 1. The ZeroMathActor

The `ZeroMathActor` class extends the `PPOActor` and initializes a `CountdownOracle` for evaluation:

```python
class ZeroMathActor(PPOActor):
    def __init__(self, ipc_server, vllm_args, args: PPOArgs) -> None:
        super().__init__(ipc_server, vllm_args, args)
        if args.oracle == "countdown":
            self.oracle = CountdownOracle()
        else:
            raise NotImplementedError
        # ... configuration for token generation ...
```

The actor is responsible for:
- Receiving mathematical problems as input
- Generating potential solutions using the language model
- Submitting solutions to the oracle for evaluation
- Processing feedback for the learner

Sources: [examples/r1_zero_math.py:23-57]()

#### 2. The CountdownOracle

The `CountdownOracle` evaluates the quality of the model's solutions:

```python
class CountdownOracle(RewardOracleBase, PreferenceOracleBase):
    """Defines the verification rules for the MATH task."""

    def get_reward(
        self,
        inputs: List[str],
        responses: List[str],
        references: List[str],
        batch_size: int = 4,
    ) -> Tuple[torch.Tensor, Metric]:
        # Compute rewards for each response
        # ...
```

The oracle uses several utility functions:
- `extract_solution()`: Extracts the mathematical equation from the model's output using regex
- `validate_equation()`: Checks if the equation uses only the available numbers, each exactly once
- `evaluate_equation()`: Safely evaluates the arithmetic expression
- `compute_score()`: Combines the above functions to calculate a final score

Sources: [oat/oracles/countdown.py:27-126](), [oat/oracles/countdown.py:129-163]()

#### 3. Putting It All Together

The complete pipeline is launched via the `run_ppo()` function:

```python
def run_ppo(args: PPOArgs):
    learner_cls = PPOLearner
    actor_cls = ZeroMathActor
    program, local_resources = get_program(args, learner_cls, actor_cls)
    lp.launch(
        program,
        launch_type=args.launch_type,
        local_resources=local_resources,
        terminal="current_terminal",
    )
```

This function:
1. Sets up the PPOLearner and ZeroMathActor
2. Configures the training program using `get_program()`
3. Launches the distributed training program using Launchpad

Sources: [examples/r1_zero_math.py:60-69]()

### Running the Example

The example can be run with:

```bash
python examples/r1_zero_math.py
```

The script sets up default arguments and customizes some settings:

```python
if __name__ == "__main__":
    args: PPOArgs = get_default_args(PPOArgs)

    # Customization:
    args.algo = "PPO"
    args.online_evaluation = True  # Use GT answer for online verification.

    args = default_args_validation(args)
    run_ppo(args)
```

Sources: [examples/r1_zero_math.py:72-80]()

## Other Potential Use Cases

The OAT framework can be applied to a wide range of tasks beyond the Countdown example. While not all of these are implemented in the current codebase, they demonstrate the flexibility of the Actor-Learner-Oracle architecture.

### Reasoning Tasks

The Actor-Learner-Oracle pattern is well-suited for tasks that require reasoning:

| Task Type | Description | Potential Oracle Implementation |
|-----------|-------------|--------------------------------|
| Logic Puzzles | Train models to solve logic puzzles | Oracle that verifies logical consistency |
| Program Synthesis | Generate code from natural language | Oracle that tests code against test cases |
| Science Q&A | Answer scientific questions | Oracle using knowledge base or expert models |

### Content Generation Tasks

The framework can be used to train models for content generation:

| Task Type | Description | Potential Oracle Implementation |
|-----------|-------------|--------------------------------|
| Summarization | Generate concise summaries | Oracle that evaluates informativeness and brevity |
| Creative Writing | Generate stories or poems | Preference oracle using human feedback |
| Dialogue | Generate contextually appropriate responses | Oracle that evaluates coherence and relevance |

### Best Practices for Implementing New Use Cases

When implementing new use cases with OAT:

1. **Define the Oracle**: The most critical component is defining how to evaluate outputs
   - For objective tasks, implement `RewardOracleBase` with a clear scoring function
   - For subjective tasks, implement `PreferenceOracleBase` with preference judgments

2. **Customize the Actor**: Extend the appropriate actor class (`RewardActor`, `PreferenceActor`, etc.)
   - Configure appropriate sampling parameters
   - Handle task-specific input/output formatting

3. **Select the Learning Algorithm**: Choose based on the task characteristics
   - For tasks with clear rewards: PPO
   - For preference-based tasks: DPO, IPO, SimPO
   - For exploration-heavy tasks: XPO, APL

4. **Design the Prompts**: Carefully craft input templates to guide the model
   - Include clear instructions
   - Provide examples if needed
   - Specify output format expectations

By following these patterns, you can adapt OAT to a wide variety of language tasks that benefit from online alignment.

---

# Page: Dry Run and Debugging

# Dry Run and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/dry_run/README.md](examples/dry_run/README.md)
- [examples/dry_run/dry_run_rl.sh](examples/dry_run/dry_run_rl.sh)
- [examples/dry_run/dry_run_sft.sh](examples/dry_run/dry_run_sft.sh)
- [k8s/hostfile.py](k8s/hostfile.py)
- [pyproject.toml](pyproject.toml)

</details>



This page describes techniques for debugging OAT experiments and testing memory requirements before running full training jobs. It covers the dry run mode for memory testing, debugging flags and logging mechanisms, and common troubleshooting scenarios. For general configuration options, see [OATArgs Reference](#5.1). For detailed memory optimization techniques, see [Memory Optimization](#7.2).

---

## Dry Run Mode

Dry run mode enables memory requirement testing without running actual training. The system replaces real data with synthetic dummy data of specified lengths, allowing you to verify that your configuration will not encounter out-of-memory (OOM) errors with your target context lengths.

### Purpose and Mechanism

The dry run mode intercepts the dataset's `__getitem__` method to return synthetic data instead of loading actual samples. This allows rapid testing of memory footprints for different sequence lengths without requiring actual data loading or processing.

**Key Parameters:**

| Parameter | Type | Purpose |
|-----------|------|---------|
| `--dry_run` | flag | Enables dry run mode |
| `--dry_run_prompt_len` | int | Input sequence length for testing |
| `--dry_run_response_len` | int | Output sequence length for testing |

Sources: [examples/dry_run/README.md:1-9]()

### Configuration Examples

The framework supports dry run testing for different training modes:

```mermaid
graph TB
    subgraph "Dry Run Entry Points"
        CLI["Command Line<br/>--dry_run flag"]
        SFTScript["examples/dry_run/dry_run_sft.sh"]
        RLScript["examples/dry_run/dry_run_rl.sh"]
    end
    
    subgraph "Dataset Layer"
        Dataset["Dataset.__getitem__()"]
        CheckFlag{"args.dry_run?"}
        RealData["Load real data<br/>tokenize"]
        DummyData["Generate synthetic<br/>tensor data"]
    end
    
    subgraph "Memory Testing"
        Actor["Actor Component<br/>vLLM memory"]
        Learner["Learner Component<br/>DeepSpeed memory"]
        Total["Total GPU Memory"]
    end
    
    subgraph "Verification"
        Success["Training step<br/>completes"]
        OOM["OOM detected"]
        Adjust["Adjust config<br/>parameters"]
    end
    
    CLI --> CheckFlag
    SFTScript --> CLI
    RLScript --> CLI
    
    CheckFlag -->|No| RealData
    CheckFlag -->|Yes| DummyData
    
    RealData --> Dataset
    DummyData --> Dataset
    
    Dataset --> Actor
    Dataset --> Learner
    
    Actor --> Total
    Learner --> Total
    
    Total --> Success
    Total --> OOM
    OOM --> Adjust
    Adjust --> CLI
```

Sources: [examples/dry_run/README.md:1-9](), [examples/dry_run/dry_run_sft.sh:1-81](), [examples/dry_run/dry_run_rl.sh:1-67]()

#### SFT Dry Run Example

For supervised fine-tuning, the dry run configuration tests the memory requirements of processing long input-output pairs:

```bash
deepspeed --module oat.experiment.run_offline \
    --gpus 8 \
    --bf16 \
    --collocate \
    --gradient-checkpointing \
    --flash-attn \
    --algo SFT \
    --pretrain Qwen/Qwen2.5-7B \
    --zero-stage 2 \
    --dry_run \
    --dry_run_prompt_len 1024 \
    --dry_run_response_len 16384 \
    --adam_offload
```

This example tests a 7B parameter model with 1024-token prompts and 16384-token responses, using gradient checkpointing and Adam optimizer offloading to reduce memory usage.

Sources: [examples/dry_run/dry_run_sft.sh:15-47]()

#### RL Dry Run Example

For reinforcement learning with math reasoning:

```bash
python -m oat.experiment.run_math_rl \
    --critic_type drgrpo \
    --gpus 8 \
    --collocate \
    --vllm_sleep \
    --vllm_gpu_ratio 0.35 \
    --gradient-checkpointing \
    --bf16 \
    --dry_run \
    --dry_run_prompt_len 1024 \
    --dry_run_response_len 16384
```

This tests RL training memory requirements with actor-learner collocation, vLLM memory management, and long reasoning chains.

Sources: [examples/dry_run/dry_run_rl.sh:17-66]()

### Memory Configuration Matrix

Different hardware configurations require different parameter settings. The following table shows tested configurations:

| GPUs | Model Size | Batch Size/Device | ZeRO Stage | Gradient Checkpointing | Offloading | Max Sequence Length |
|------|------------|-------------------|------------|------------------------|------------|---------------------|
| 8 | 7B | 1 | 2 | Yes | Adam | 17408 (1024+16384) |
| 1 | 1.5B | 4 | 2 | Yes | None | 5120 (1024+4096) |

Sources: [examples/dry_run/dry_run_sft.sh:15-80]()

---

## Debug Mode and Logging

The framework provides a `--debug` flag that enables verbose logging throughout the training pipeline.

### Debug Flag Activation

```mermaid
graph LR
    subgraph "Configuration"
        Args["OATArgs<br/>--debug flag"]
    end
    
    subgraph "Component Initialization"
        Interface["interface.py<br/>get_program()"]
        Actor["ActorBase<br/>__init__()"]
        Learner["LearnerBase<br/>__init__()"]
    end
    
    subgraph "Runtime Logging"
        ActorLog["Actor logs<br/>- Generation stats<br/>- Oracle queries<br/>- Batch timing"]
        LearnerLog["Learner logs<br/>- Loss values<br/>- Gradient norms<br/>- Weight sync"]
        IPCLog["IPC logs<br/>- Data transfer<br/>- Serialization"]
    end
    
    subgraph "Output Channels"
        Console["Console output<br/>rank-specific"]
        WandB["WandB logging<br/>debug metrics"]
    end
    
    Args --> Interface
    Interface --> Actor
    Interface --> Learner
    
    Actor --> ActorLog
    Learner --> LearnerLog
    Actor --> IPCLog
    Learner --> IPCLog
    
    ActorLog --> Console
    LearnerLog --> Console
    IPCLog --> Console
    
    ActorLog --> WandB
    LearnerLog --> WandB
```

Sources: [examples/dry_run/dry_run_rl.sh:63]()

### Logging Hierarchy

The debug flag propagates through the system hierarchy:

1. **OATArgs validation**: Sets debug flags and validates configuration
2. **Interface layer**: Creates program topology with debug-aware components
3. **Actor/Learner initialization**: Enables verbose output in component constructors
4. **Training loop**: Outputs detailed metrics during generation and learning steps

---

## Memory Testing Workflow

### Step-by-Step Process

```mermaid
flowchart TD
    Start["Start: Define target<br/>sequence length"]
    
    SetParams["Set dry run parameters<br/>--dry_run<br/>--dry_run_prompt_len<br/>--dry_run_response_len"]
    
    RunTest["Execute training command<br/>Single iteration"]
    
    Monitor["Monitor GPU memory<br/>nvidia-smi or torch profiler"]
    
    CheckOOM{"OOM<br/>Error?"}
    
    Success["Memory test passed<br/>Record peak usage"]
    
    AdjustGC["Try optimizations:<br/>--gradient-checkpointing<br/>--flash-attn"]
    
    AdjustZero["Increase ZeRO stage<br/>--zero-stage 3"]
    
    AdjustOffload["Enable offloading<br/>--adam_offload<br/>--ref_offload"]
    
    AdjustBatch["Reduce batch size<br/>--train_batch_size_per_device"]
    
    AdjustGPU["Add more GPUs<br/>or reduce model size"]
    
    Retest["Rerun test"]
    
    ProdRun["Run production training<br/>Remove --dry_run"]
    
    Start --> SetParams
    SetParams --> RunTest
    RunTest --> Monitor
    Monitor --> CheckOOM
    
    CheckOOM -->|No| Success
    CheckOOM -->|Yes| AdjustGC
    
    AdjustGC --> Retest
    AdjustZero --> Retest
    AdjustOffload --> Retest
    AdjustBatch --> Retest
    AdjustGPU --> Retest
    
    AdjustGC -.alternative.-> AdjustZero
    AdjustZero -.alternative.-> AdjustOffload
    AdjustOffload -.alternative.-> AdjustBatch
    AdjustBatch -.alternative.-> AdjustGPU
    
    Retest --> Monitor
    Success --> ProdRun
```

Sources: [examples/dry_run/README.md:1-9](), [examples/dry_run/dry_run_sft.sh:1-81](), [examples/dry_run/dry_run_rl.sh:1-67]()

### Memory Footprint Components

The total GPU memory usage consists of:

| Component | Description | Configuration Parameters |
|-----------|-------------|--------------------------|
| Model weights | Base LLM parameters | `--pretrain`, `--lora_rank` |
| Optimizer states | Adam/AdamW states | `--adam_offload`, `--zero-stage` |
| Gradients | Backward pass storage | `--gradient-checkpointing`, `--zero-stage` |
| Activations | Forward pass tensors | `--gradient-checkpointing`, `--flash-attn` |
| vLLM KV cache | Actor generation cache | `--vllm_gpu_ratio`, `--vllm_sleep` |
| Critic model | Value network (PPO only) | `--critic_type`, `--ref_offload` |

---

## Common Debugging Scenarios

### Distributed Training Issues

When running multi-GPU or multi-node training, use the hostfile generation utility for DeepSpeed:

```bash
torchrun --nproc_per_node=1 \
         --nnodes=$WORLD_SIZE \
         --node_rank=$RANK \
         --master_addr=$MASTER_ADDR \
         --master_port=$MASTER_PORT \
         hostfile.py > hostfile
```

This script discovers available GPUs across nodes and generates a DeepSpeed-compatible hostfile.

Sources: [k8s/hostfile.py:1-38]()

### IPC Communication Debugging

The Plasma IPC system transfers data between actors and learners. To debug IPC issues:

1. **Check Plasma server initialization**: Verify `PlasmaShmServer` starts successfully
2. **Monitor serialization**: Observe data size and transfer time in logs
3. **Verify process synchronization**: Check distributed barriers complete

### vLLM Actor Issues

Common vLLM-related problems:

| Issue | Symptom | Solution |
|-------|---------|----------|
| Memory fragmentation | OOM after many iterations | Enable `--vllm_sleep` to release memory |
| Slow generation | High latency | Increase `--vllm_gpu_ratio` or use `--enable_prefix_caching` |
| Tensor parallel mismatch | Init errors | Ensure `--vllm_tensor_parallel_size` matches GPU allocation |

### Training Divergence

If loss diverges or training is unstable:

1. **Check learning rate**: Reduce `--learning_rate` (typical: 1e-6 to 1e-5)
2. **Verify precision**: Try `--bf16` instead of FP16 for better stability
3. **Inspect gradients**: Enable `--debug` and monitor gradient norms
4. **Review batch size**: Ensure `--train_batch_size` is appropriate for algorithm

---

## Troubleshooting Checklist

### Pre-Training Verification

```mermaid
graph TB
    subgraph "Configuration Validation"
        V1["Verify GPU availability<br/>torch.cuda.device_count()"]
        V2["Check model path exists<br/>--pretrain"]
        V3["Validate dataset paths<br/>--prompt_data, --preference_data"]
        V4["Confirm algorithm support<br/>DAPAlgo/RLAlgo/SFTAlgo"]
    end
    
    subgraph "Resource Allocation"
        R1["Calculate GPU splits<br/>actors vs learners"]
        R2["Check collocation mode<br/>--collocate"]
        R3["Verify batch sizes<br/>per-device constraints"]
    end
    
    subgraph "Memory Estimation"
        M1["Run dry run test<br/>--dry_run"]
        M2["Profile peak memory<br/>nvidia-smi"]
        M3["Adjust if needed<br/>ZeRO/offload/checkpointing"]
    end
    
    subgraph "Launch"
        L1["Start training<br/>monitor logs"]
    end
    
    V1 --> V2
    V2 --> V3
    V3 --> V4
    V4 --> R1
    
    R1 --> R2
    R2 --> R3
    R3 --> M1
    
    M1 --> M2
    M2 --> M3
    M3 --> L1
```

Sources: [examples/dry_run/README.md:1-9](), [examples/dry_run/dry_run_sft.sh:1-81](), [examples/dry_run/dry_run_rl.sh:1-67]()

### Common Error Messages

| Error | Cause | Solution |
|-------|-------|----------|
| `RuntimeError: CUDA out of memory` | Insufficient GPU memory | Run dry run test, enable memory optimizations |
| `FileNotFoundError: [Errno 2]` | Invalid model or data path | Verify `--pretrain` and dataset paths exist |
| `ValueError: Invalid algorithm` | Unsupported algorithm name | Check algorithm enum values in validation |
| `AssertionError: LOCAL_RANK` | Incorrect torchrun setup | Verify distributed launch command |
| `Connection refused` | Plasma server not started | Check IPC initialization in interface |
| `NCCL error` | Network/GPU communication issue | Verify NCCL environment variables and network |

### Debug Command Template

A comprehensive debug command includes:

```bash
python -m oat.experiment.run_math_rl \
    --debug \                          # Enable verbose logging
    --dry_run \                        # Test memory first
    --dry_run_prompt_len 1024 \
    --dry_run_response_len 4096 \
    --gpus 2 \                         # Minimal GPU count
    --collocate \                      # Simplify topology
    --save_steps -1 \                  # Disable checkpointing
    --eval_steps -1 \                  # Disable evaluation
    --max-train 100                    # Limit iterations
```

This configuration enables debugging while minimizing complexity and runtime.

---

## Integration with Monitoring

Debug information flows to multiple monitoring systems:

```mermaid
graph LR
    subgraph "Debug Sources"
        Actor["ActorBase<br/>generation logs"]
        Learner["LearnerBase<br/>training logs"]
        Strategy["DeepspeedStrategy<br/>distributed logs"]
    end
    
    subgraph "Aggregation"
        Rank0["Rank 0 process<br/>collect metrics"]
        Collector["FeedbackCollector<br/>IPC stats"]
    end
    
    subgraph "Output Destinations"
        Console["stdout/stderr<br/>immediate feedback"]
        WandB["wandb.log()<br/>--project flag"]
        Checkpoints["Checkpoint dir<br/>--output_dir"]
    end
    
    Actor --> Rank0
    Learner --> Rank0
    Strategy --> Rank0
    
    Actor --> Collector
    Collector --> Rank0
    
    Rank0 --> Console
    Rank0 --> WandB
    Rank0 --> Checkpoints
```

The `--debug` flag increases logging verbosity across all components, while maintaining the same output structure. For production monitoring details, see [Evaluation and Monitoring](#6.3).

Sources: [examples/dry_run/dry_run_rl.sh:63]()

---

# Page: Evaluation and Monitoring

# Evaluation and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [oat/collectors/asynchronous.py](oat/collectors/asynchronous.py)
- [oat/collectors/base.py](oat/collectors/base.py)
- [oat/learners/base.py](oat/learners/base.py)
- [oat/oracles/countdown.py](oat/oracles/countdown.py)
- [oat/utils/distributed.py](oat/utils/distributed.py)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document describes the evaluation and monitoring systems in the OAT framework. It covers online evaluation during training, metrics collection and logging, Weights & Biases (WandB) integration, and model checkpointing. For information about specific configuration parameters, see [OATArgs Reference](#5.1). For evaluation of exploration algorithms, see [Exploration Algorithms](#3.5).

The OAT framework provides comprehensive monitoring capabilities that enable real-time observation of training progress without manual intervention. The system automatically evaluates the policy during training, collects detailed metrics from actors and learners, and logs everything to WandB for visualization.

---

## Evaluation System Architecture

```mermaid
graph TB
    subgraph "Evaluation Control"
        eval_and_log["eval_and_log()"]
        _should_do["_should_do(interval_steps)"]
        eval_steps["args.eval_steps"]
        eval_query_interval["args.eval_query_interval"]
    end
    
    subgraph "Evaluation Execution"
        evaluate["evaluate(dataloader, steps)"]
        _pre_evaluate["_pre_evaluate()"]
        _post_evaluate["_post_evaluate()"]
        
        subgraph "Actor Operations"
            generate_and_maybe_eval["actor.generate_and_maybe_eval()"]
            notify_eval_start["actor.notify_eval_start()"]
            notify_eval_done["actor.notify_eval_done()"]
        end
    end
    
    subgraph "Metrics Collection"
        get_misc_info["get_misc_info()"]
        actor_metrics["FeedbackCollector.get_metrics()"]
        train_info["learn() returns"]
    end
    
    subgraph "Output"
        wandb_log["wandb.log(logs_dict)"]
        save_results["eval_results/*.json"]
        save_model["strategy.save_model()"]
        save_ckpt["strategy.save_ckpt()"]
    end
    
    eval_and_log --> _should_do
    _should_do --> eval_steps
    _should_do --> eval_query_interval
    
    eval_and_log --> evaluate
    evaluate --> _pre_evaluate
    _pre_evaluate --> notify_eval_start
    
    evaluate --> generate_and_maybe_eval
    
    evaluate --> _post_evaluate
    _post_evaluate --> notify_eval_done
    
    eval_and_log --> get_misc_info
    eval_and_log --> actor_metrics
    eval_and_log --> train_info
    
    get_misc_info --> wandb_log
    actor_metrics --> wandb_log
    train_info --> wandb_log
    evaluate --> save_results
    
    eval_and_log --> save_model
    eval_and_log --> save_ckpt
```

**Sources:** [oat/learners/base.py:523-834]()

The evaluation system operates through the `eval_and_log()` method in `LearnerBase`, which orchestrates evaluation timing, metrics collection, logging, and checkpointing. The `_should_do()` helper ensures evaluations occur at appropriate intervals based on both step counts and query consumption.

---

## Online Evaluation

### Evaluation Dataset

The evaluation dataset is loaded separately from the training prompts dataset and is configured through command-line arguments:

```python
# In prepare_data() method
self.prompts_dataset, self.eval_prompts_dataset = get_datasets(tokenizer, strategy)
self.eval_prompts_dataloader = DataLoader(
    self.eval_prompts_dataset,
    batch_size=strategy.args.eval_batch_size,
    shuffle=False,
    drop_last=False,
    pin_memory=True,
)
```

**Sources:** [oat/learners/base.py:305-321]()

Key configuration parameters:
- `args.eval_data`: Path to evaluation dataset
- `args.eval_batch_size`: Batch size for evaluation
- `args.eval_input_key`: Key for input field in evaluation data
- `args.eval_output_key`: Key for output field in evaluation data

### Evaluation Process

```mermaid
sequenceDiagram
    participant Learner as "LearnerBase"
    participant Control as "_should_do()"
    participant PreEval as "_pre_evaluate()"
    participant Actors as "Actor Processes"
    participant PostEval as "_post_evaluate()"
    participant WandB as "WandB"
    
    Learner->>Control: Check if evaluation needed
    Control-->>Learner: True (based on eval_steps + eval_query_interval)
    
    Learner->>PreEval: Prepare for evaluation
    PreEval->>Actors: notify_eval_start(pi_beta_lags_behind)
    PreEval->>Actors: _broadcast_to_vllm() if needed
    
    loop For each eval batch
        Learner->>Actors: generate_and_maybe_eval(prompts, formatted_prompts, refs)
        Actors-->>Learner: responses, scores
    end
    
    Learner->>Learner: Compute win_rate, accuracy, response_len
    Learner->>Learner: Save results to eval_results/*.json
    
    Learner->>PostEval: Restore training state
    PostEval->>Actors: notify_eval_done(pi_beta_lags_behind)
    
    Learner->>WandB: Log evaluation metrics
```

**Sources:** [oat/learners/base.py:583-694]()

The evaluation process follows these steps:

1. **Pre-evaluation setup** (`_pre_evaluate()`):
   - Actors cache the current behavior policy
   - If weights have been updated since last sync (`pi_beta_lags_behind`), sync latest policy to vLLM engines
   - Ensures evaluation uses the most recent policy

2. **Response generation**:
   - Iterate through `eval_prompts_dataloader`
   - Dispatch batches to actors using `actor.futures.generate_and_maybe_eval()`
   - Collect responses and oracle scores asynchronously
   - Only rank 0 processes perform actual generation

3. **Metrics computation**:
   - `win_rate`: Proportion of responses scoring > 0.5 (for preference learning)
   - `accuracy`: Proportion of responses scoring exactly 1.0 (for verifiable rewards)
   - `scores`: Mean score across all responses
   - `response_tok_len`: Mean token length of responses

4. **Result saving**:
   - Save to `{save_path}/eval_results/{steps}.json`
   - Includes prompts, outputs, scores, formatted prompts, references, and generator name

5. **Post-evaluation cleanup** (`_post_evaluate()`):
   - Restore actors' original behavior policy if it was modified

**Sources:** [oat/learners/base.py:607-694](), [oat/learners/base.py:583-605]()

### Evaluation Timing Control

The `_should_do()` method implements sophisticated timing control to prevent excessive evaluation:

```python
def _should_do(self, interval_steps):
    if interval_steps <= 0:
        return False
    if not hasattr(self, "_pending_eval"):
        self._pending_eval = False

    do_eval = self.steps % interval_steps == 0
    if not (do_eval or self._pending_eval):
        return False
    else:
        if do_eval and not hasattr(self, "last_eval_query_step"):
            self.last_eval_query_step = self.get_current_query()
            return True
        query_step_elapse = self.get_current_query() - self.last_eval_query_step
        if query_step_elapse < self.args.eval_query_interval:
            self._pending_eval = True
            return False
        self._pending_eval = False
        self.last_eval_query_step = self.get_current_query()
        return True
```

**Sources:** [oat/learners/base.py:502-521]()

This mechanism ensures:
- Evaluations occur every `args.eval_steps` training steps
- At least `args.eval_query_interval` oracle queries have been consumed since the last evaluation
- Pending evaluations are tracked and executed when the query interval is satisfied

---

## Metrics Collection

The OAT framework collects four categories of metrics: training metrics, actor metrics, evaluation metrics, and miscellaneous system metrics.

### Training Metrics

Training metrics are returned by the `learn()` method in each learner implementation and typically include:

| Metric | Description | Learner Type |
|--------|-------------|--------------|
| `train/loss` | Policy loss | All |
| `train/policy_loss` | Policy gradient loss | PPO, RL |
| `train/value_loss` | Value function loss | PPO |
| `train/chosen_reward` | Reward for chosen responses | DAP |
| `train/rejected_reward` | Reward for rejected responses | DAP |
| `train/reward_margin` | Difference between chosen and rejected | DAP |
| `train/kl_divergence` | KL divergence from reference policy | All |
| `train/clipfrac` | Fraction of clipped policy ratios | PPO |
| `train/advantages` | Mean advantage values | PPO, RL |

**Sources:** [oat/learners/base.py:436-441](), learner-specific implementations

### Actor Metrics

Actor metrics are collected by `FeedbackCollector.get_metrics()` during feedback collection:

```mermaid
graph LR
    subgraph "Feedback Data Type Detection"
        feedback_data["feedback_data: List[Union[PreferenceData, TransitionData]]"]
        type_check["isinstance(feedback_data[0], ...)"]
    end
    
    subgraph "PreferenceData Metrics"
        pref_metrics["chosen_avg_str_len<br/>rejected_avg_str_len<br/>init_clash_ratio<br/>loss_mask<br/>pair_edit_dist<br/>chosen_id"]
    end
    
    subgraph "TransitionData Metrics"
        trans_metrics["generate_avg_str_len<br/>response_tok_len<br/>avg_reward"]
    end
    
    subgraph "Common Metrics"
        common["total_time<br/>num_transitions<br/>info aggregation"]
    end
    
    feedback_data --> type_check
    type_check -->|"PreferenceData"| pref_metrics
    type_check -->|"TransitionData"| trans_metrics
    type_check --> common
```

**Sources:** [oat/collectors/base.py:40-93]()

**PreferenceData metrics:**
- `actor/chosen_avg_str_len`: Mean string length of chosen responses
- `actor/rejected_avg_str_len`: Mean string length of rejected responses
- `actor/init_clash_ratio`: Ratio of cases where initial responses match
- `actor/loss_mask`: Mean loss mask value
- `actor/pair_edit_dist`: Mean Levenshtein edit distance between response pairs
- `actor/chosen_id`: Mean chosen response ID

**TransitionData metrics:**
- `actor/generate_avg_str_len`: Mean string length of generated responses
- `actor/response_tok_len`: Mean token length of responses
- `actor/avg_reward`: Mean maximum reward per prompt

**Common metrics:**
- `actor/total_time`: Time spent in actor operations
- `actor/num_transitions`: Number of transitions collected
- Custom metrics from `PreferenceData.info` or `TransitionData.info` dictionaries

### Evaluation Metrics

Evaluation metrics are computed by the `evaluate()` method:

| Metric | Description | Use Case |
|--------|-------------|----------|
| `eval/rm_win_rate` | Proportion of responses scoring > 0.5 | Preference learning |
| `eval/score` | Mean oracle score | General |
| `eval/accuracy` | Proportion of responses scoring 1.0 | Verifiable rewards |
| `eval/eval_count` | Number of evaluation examples | General |
| `eval/elapse` | Evaluation time in seconds | Performance monitoring |
| `eval/response_tok_len` | Mean response token length | Response analysis |

**Sources:** [oat/learners/base.py:687-694]()

### Miscellaneous System Metrics

The `get_misc_info()` method collects system-level metrics:

| Metric Category | Metrics | Description |
|----------------|---------|-------------|
| **Training Progress** | `pi_beta_version`<br/>`global_step`<br/>`policy_sgd_step`<br/>`prompt_epoch` | Version counter for weight syncs<br/>Total training steps<br/>Total SGD updates<br/>Current prompt epoch |
| **Buffer State** | `pi_buffer_len`<br/>`prompt_dataset_len` | Current buffer size<br/>Total prompts available |
| **Timing** | `elapse`<br/>`gradient_update_elapse`<br/>`weight_sync_elapse`<br/>`vllm_go_sleep_time`<br/>`vllm_wake_up_time` | Total elapsed time<br/>Last gradient update time<br/>Last weight sync time<br/>vLLM sleep transition time<br/>vLLM wake transition time |
| **Resources** | `vram_allocated`<br/>`update_interval` | GPU memory allocated (MB)<br/>Steps between updates |
| **Learning Rate** | `lr` | Current learning rate from scheduler |

**Sources:** [oat/learners/base.py:482-497](), [oat/learners/base.py:555-556]()

Additional metrics are aggregated across all processes:
- `misc/query_step`: Total oracle queries (sum across ranks)
- `misc/prompt_consumed`: Total prompts consumed (sum across ranks)

**Sources:** [oat/learners/base.py:566-574]()

---

## WandB Integration

### Initialization

Weights & Biases is initialized in the `LearnerBase._init()` method on rank 0:

```python
if strategy.args.use_wb and strategy.is_rank_0():
    import wandb

    self._wandb = wandb
    if not wandb.api.api_key:
        wandb.login(key=strategy.args.use_wb)
    wandb.init(
        entity=args.wb_org,
        project=args.wb_project,
        group=args.wb_group,
        name=exp_name,
        config=args.__dict__,
        reinit=True,
    )
```

**Sources:** [oat/learners/base.py:186-199]()

Configuration parameters:
- `args.use_wb`: WandB API key (empty string disables WandB)
- `args.wb_org`: WandB organization/entity name
- `args.wb_project`: Project name
- `args.wb_group`: Experiment group name
- `args.wb_run_name`: Run name (appended with timestamp)

The entire `OATArgs` configuration is logged to WandB as the run config, enabling full reproducibility.

### Logging Workflow

```mermaid
graph TB
    subgraph "Metrics Sources"
        train_info["train_info: Dict"]
        eval_info["eval_info: Dict"]
        actor_info["actor_info: Dict"]
        misc_info["misc_info: Dict"]
    end
    
    subgraph "Metrics Processing"
        merge["Merge all dicts"]
        all_reduce["strategy.all_reduce()"]
        sum_reduce["strategy.all_reduce(op='sum')"]
    end
    
    subgraph "Rank 0 Operations"
        print_sample["Print random buffer sample"]
        pprint["strategy.pprint(logs_dict)"]
        wandb_check["if self._wandb is not None"]
        wandb_log["self._wandb.log(logs_dict)"]
    end
    
    train_info --> merge
    eval_info --> merge
    actor_info --> merge
    misc_info --> merge
    
    merge --> all_reduce
    all_reduce --> sum_reduce
    sum_reduce --> print_sample
    print_sample --> pprint
    pprint --> wandb_check
    wandb_check -->|"Yes"| wandb_log
```

**Sources:** [oat/learners/base.py:552-581]()

The logging process:
1. Collect metrics from all sources (training, evaluation, actors, system)
2. Aggregate metrics across all distributed processes using `all_reduce()`
3. Sum query and prompt counts across ranks using `all_reduce(op="sum")`
4. On rank 0:
   - Print a random sample from `pi_buffer` for inspection
   - Pretty-print all metrics to console
   - Log to WandB if enabled

Logging frequency is controlled by `args.logging_steps` and occurs whenever:
- Evaluation metrics are available, OR
- `self.steps % args.logging_steps == 0`

### Metric Namespaces

All metrics are organized into namespaces using prefixes:

| Prefix | Content | Example |
|--------|---------|---------|
| `train/` | Training loop metrics | `train/loss`, `train/policy_loss` |
| `actor/` | Actor generation metrics | `actor/total_time`, `actor/avg_reward` |
| `eval/` | Evaluation metrics | `eval/rm_win_rate`, `eval/accuracy` |
| `misc/` | System metrics | `misc/lr`, `misc/vram_allocated` |

This organization makes it easy to create grouped visualizations in WandB.

---

## Checkpointing and Model Saving

### Save Timing Control

Model saving is controlled by the same `_should_do()` mechanism as evaluation:

```python
if (self.args.save_steps > 0 and save) or (
    self.steps > 0
    and self._should_do(self.args.save_steps)
    and self.steps >= self.args.save_from
):
    # Save model and/or checkpoint
```

**Sources:** [oat/learners/base.py:530-550]()

Configuration parameters:
- `args.save_steps`: Steps between saves
- `args.save_from`: Minimum steps before first save
- `args.max_save_num`: Maximum number of checkpoints to keep (rotation)
- `args.max_save_mem`: Maximum total checkpoint size in GB
- `args.save_ckpt`: Whether to save DeepSpeed checkpoints (in addition to model weights)

### Model Saving

The `strategy.save_model()` method saves the full model or LoRA adapters:

```python
self.strategy.save_model(
    self.model,
    self.tokenizer,
    os.path.join(self.save_path, "saved_models"),
    tag="step_{:05d}".format(self.steps),
    max_num=self.args.max_save_num,
    max_mem=self.args.max_save_mem,
)
```

**Sources:** [oat/learners/base.py:535-542]()

Saved artifacts:
- Model weights (full model or LoRA adapters)
- Tokenizer configuration and vocabulary
- Model configuration (config.json)

Models are saved to: `{save_path}/saved_models/step_{steps:05d}/`

### Checkpoint Saving

DeepSpeed checkpoints include optimizer states and are saved when `args.save_ckpt=True`:

```python
if self.args.save_ckpt:
    self.strategy.save_ckpt(
        self.model.model,
        os.path.join(self.save_path, "checkpoints"),
        tag="step_{:05d}".format(self.steps),
        max_num=self.args.max_save_num,
        max_mem=self.args.max_save_mem,
    )
```

**Sources:** [oat/learners/base.py:543-550]()

Checkpoints include:
- Model weights
- Optimizer state
- Learning rate scheduler state
- DeepSpeed-specific state (ZeRO partitions, etc.)

Checkpoints are saved to: `{save_path}/checkpoints/step_{steps:05d}/`

### Checkpoint Rotation

Both model and checkpoint saving support automatic rotation through `max_num` and `max_mem` parameters:
- `max_num`: Maximum number of saves to keep (oldest deleted first)
- `max_mem`: Maximum total size in GB (oldest deleted when exceeded)

This prevents unbounded disk usage during long training runs.

---

## Evaluation Results Storage

Evaluation results are saved as JSON files for post-training analysis:

```python
pd.DataFrame({
    self.eval_input_key: prompts,
    "output": responses,
    "scores": scores,
    f"format_{self.eval_input_key}": processed_prompts,
    "reference": references,
    "generator": self.args.wb_run_name,
}).to_json(
    os.path.join(eval_res_path, f"{steps}.json"),
    orient="records",
    indent=4,
)
```

**Sources:** [oat/learners/base.py:655-668]()

Each evaluation creates a file at: `{save_path}/eval_results/{steps}.json`

The JSON structure contains an array of objects with fields:
- Input field (e.g., `prompt`, `question`)
- `output`: Generated response
- `scores`: Oracle score for the response
- Formatted input field (e.g., `format_prompt`)
- `reference`: Ground truth or reference answer
- `generator`: Run name for tracking

This format enables easy analysis, comparison across runs, and qualitative inspection of model behavior at different training checkpoints.

---

## Complete Evaluation and Monitoring Workflow

```mermaid
sequenceDiagram
    participant Train as "Training Loop"
    participant EvalLog as "eval_and_log()"
    participant ShouldDo as "_should_do()"
    participant Eval as "evaluate()"
    participant Actor as "Actors"
    participant WandB as "WandB"
    participant Disk as "Disk Storage"
    
    Note over Train: Every step
    Train->>EvalLog: Call with train_info
    
    EvalLog->>ShouldDo: Check if eval needed (eval_steps)
    ShouldDo-->>EvalLog: True/False
    
    alt Evaluation Needed
        EvalLog->>Eval: evaluate(eval_dataloader, steps)
        
        Eval->>Actor: notify_eval_start()
        
        loop For each batch
            Eval->>Actor: generate_and_maybe_eval()
            Actor-->>Eval: responses, scores
        end
        
        Eval->>Eval: Compute metrics (win_rate, accuracy, etc.)
        Eval->>Disk: Save eval_results/{steps}.json
        
        Eval->>Actor: notify_eval_done()
        
        Eval-->>EvalLog: eval_info
    end
    
    EvalLog->>ShouldDo: Check if save needed (save_steps)
    ShouldDo-->>EvalLog: True/False
    
    alt Save Needed
        EvalLog->>Disk: strategy.save_model() → saved_models/step_X/
        
        opt save_ckpt enabled
            EvalLog->>Disk: strategy.save_ckpt() → checkpoints/step_X/
        end
    end
    
    alt Logging step (every logging_steps or eval available)
        EvalLog->>EvalLog: Collect get_misc_info()
        EvalLog->>EvalLog: Merge train_info, eval_info, actor_info, misc_info
        EvalLog->>EvalLog: all_reduce() metrics
        
        alt Rank 0
            EvalLog->>EvalLog: Print random buffer sample
            EvalLog->>EvalLog: pprint(logs_dict)
            EvalLog->>WandB: log(logs_dict)
        end
    end
```

**Sources:** [oat/learners/base.py:323-427](), [oat/learners/base.py:523-582](), [oat/learners/base.py:607-694]()

The complete workflow integrates evaluation, checkpointing, metrics collection, and logging into a unified system that provides comprehensive monitoring of the training process with minimal overhead and maximal observability.

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oat/learners/sft.py](oat/learners/sft.py)
- [oat/model.py](oat/model.py)
- [oat/utils/deepspeed.py](oat/utils/deepspeed.py)

</details>



This page covers advanced features and techniques for optimizing and extending the OAT framework. It introduces parameter-efficient training with LoRA, memory optimization strategies for handling large models, and guidelines for implementing custom actors, learners, and algorithms.

**Scope**: This page provides an overview of advanced capabilities. For basic training workflows, see [Running Experiments](#6). For configuration details, see [OATArgs Reference](#5.1). For distributed training fundamentals, see [Distributed Training with DeepSpeed](#4.1).

The three main advanced topics are:
- **[LoRA Training](#7.1)**: Parameter-efficient fine-tuning with Low-Rank Adaptation
- **[Memory Optimization](#7.2)**: Techniques for training large models within memory constraints
- **[Custom Actor and Learner Implementation](#7.3)**: Extending the framework with custom components

---

## Overview of Advanced Features

The OAT framework provides several sophisticated features for production-scale LLM alignment:

| Feature Category | Capabilities | Primary Use Case |
|-----------------|--------------|------------------|
| **Parameter Efficiency** | LoRA adapters, 4-bit quantization | Training large models (70B+) with limited GPU memory |
| **Memory Optimization** | Gradient checkpointing, CPU offloading, fused operations, ZeRO stages | Maximizing batch size and model size within hardware constraints |
| **Framework Extension** | Custom actors, learners, algorithms, loss functions | Implementing novel alignment algorithms and research ideas |
| **Distributed Strategies** | DeepSpeed ZeRO (0/2/3), process groups, IPC | Scaling to multi-node clusters |

These features are designed to be composable—you can combine LoRA with gradient checkpointing and CPU offloading to train very large models on modest hardware.

**Sources**: [oat/utils/deepspeed.py:1-764](), [oat/model.py:1-348]()

---

## Memory Optimization Stack

The framework provides multiple layers of memory optimization that can be combined:

```mermaid
graph TB
    subgraph "Configuration Layer"
        Args["OATArgs<br/>--zero_stage<br/>--gradient_checkpointing<br/>--lora_rank<br/>--model_offload<br/>--adam_offload"]
    end
    
    subgraph "Model Layer Optimizations"
        LoRA["LoRA Adapters<br/>LLM.use_lora<br/>Critic: lora_rank > 0"]
        Quant["4-bit Quantization<br/>BitsAndBytesConfig<br/>load_in_4bit=True"]
        GradCkpt["Gradient Checkpointing<br/>model.gradient_checkpointing_enable()"]
    end
    
    subgraph "Training Layer Optimizations"
        FusedHead["Fused LM Head<br/>FusedLinear<br/>use_fused_lm_head=True"]
        ActOffload["Activation Offloading<br/>save_on_cpu()<br/>activation_offloading=True"]
    end
    
    subgraph "DeepSpeed Layer"
        ZeRO["ZeRO Stages<br/>Stage 0: No partitioning<br/>Stage 2: Optimizer partitioning<br/>Stage 3: Full partitioning"]
        CPUOffload["CPU Offloading<br/>model_offload<br/>adam_offload"]
        MixedPrec["Mixed Precision<br/>bf16/fp16"]
    end
    
    subgraph "Memory Savings"
        Params["Parameter Memory<br/>~50-90% reduction"]
        Optimizer["Optimizer Memory<br/>~75% reduction"]
        Gradients["Gradient Memory<br/>~50% reduction"]
        Acts["Activation Memory<br/>~80% reduction"]
    end
    
    Args --> LoRA
    Args --> Quant
    Args --> GradCkpt
    Args --> ZeRO
    Args --> CPUOffload
    Args --> FusedHead
    Args --> ActOffload
    
    LoRA --> Params
    Quant --> Params
    ZeRO --> Params
    ZeRO --> Optimizer
    ZeRO --> Gradients
    CPUOffload --> Params
    CPUOffload --> Optimizer
    GradCkpt --> Acts
    ActOffload --> Acts
    FusedHead --> Acts
```

**Memory Optimization Stack**: This diagram shows how different optimization techniques compose to reduce memory usage across parameters, optimizer states, gradients, and activations.

**Sources**: [oat/utils/deepspeed.py:66-128](), [oat/model.py:40-126](), [oat/learners/sft.py:184-195]()

---

## LoRA Integration Points

Parameter-efficient fine-tuning with LoRA is deeply integrated throughout the framework:

```mermaid
graph LR
    subgraph "Model Initialization"
        Config["lora_rank > 0<br/>lora_alpha=16<br/>target_modules"]
        LLMInit["LLM.__init__()"]
        CriticInit["Critic.__init__()"]
        PeftModel["get_peft_model()<br/>LoraConfig"]
    end
    
    subgraph "Training Components"
        Learner["LearnerBase"]
        Strategy["DeepspeedStrategy"]
        Optimizer["FusedAdam /<br/>DeepSpeedCPUAdam"]
    end
    
    subgraph "Weight Management"
        Save["save_model()<br/>save_pretrained()<br/>adapter_model.bin"]
        Load["load_model()<br/>strict=False"]
        Sync["sync_params_to_actors()<br/>broadcast weights"]
    end
    
    subgraph "Actor Components"
        Actor["ActorBase"]
        vLLM["vLLM Engine<br/>enable_lora=True"]
        LoRAWeights["LoRA weights<br/>sync from learner"]
    end
    
    Config --> LLMInit
    Config --> CriticInit
    LLMInit --> PeftModel
    CriticInit --> PeftModel
    
    PeftModel --> Learner
    Learner --> Strategy
    Strategy --> Optimizer
    
    Learner --> Save
    Save --> Load
    Learner --> Sync
    
    Sync --> Actor
    Actor --> vLLM
    Actor --> LoRAWeights
```

**LoRA Integration Diagram**: Shows how LoRA configurations flow from model initialization through training to actor synchronization. The `PeftModel` wraps the base model, and only adapter weights are saved and synchronized.

**Key Classes**:
- `LLM`: [oat/model.py:37-183]() - Main policy model with LoRA support
- `Critic`: [oat/model.py:223-348]() - Value model with LoRA support
- `DeepspeedStrategy.save_model()`: [oat/utils/deepspeed.py:468-576]() - Handles LoRA weight saving

**Sources**: [oat/model.py:92-116](), [oat/model.py:297-319](), [oat/utils/deepspeed.py:548-558]()

---

## DeepSpeed ZeRO Configuration

The framework uses DeepSpeed ZeRO for distributed training with configurable partitioning strategies:

```mermaid
graph TB
    subgraph "ZeRO Stage Selection"
        Stage0["Stage 0<br/>No partitioning<br/>DDP-like"]
        Stage2["Stage 2<br/>Optimizer state partitioned<br/>gradient partitioned"]
        Stage3["Stage 3<br/>Full partitioning<br/>Parameters + Optimizer + Gradients"]
    end
    
    subgraph "get_train_ds_config()"
        ConfigFunc["get_train_ds_config()<br/>stage, offload, adam_offload"]
        ZeroOpt["zero_optimization dict<br/>offload_param<br/>offload_optimizer"]
        Precision["bf16/fp16<br/>gradient_clipping<br/>grad_accum_dtype"]
    end
    
    subgraph "Runtime Behavior"
        Stage0Mem["Memory: All ranks hold full copy<br/>Speed: Fastest communication"]
        Stage2Mem["Memory: ~2x reduction<br/>Speed: Good balance"]
        Stage3Mem["Memory: Up to Nx reduction<br/>Speed: More communication"]
    end
    
    subgraph "Model Operations"
        Gather["GatheredParameters<br/>For ZeRO-3 operations"]
        Forward["model.forward()<br/>Auto parameter gathering"]
        Backward["model.backward()<br/>Gradient partitioning"]
    end
    
    Stage0 --> ConfigFunc
    Stage2 --> ConfigFunc
    Stage3 --> ConfigFunc
    
    ConfigFunc --> ZeroOpt
    ConfigFunc --> Precision
    
    Stage0 --> Stage0Mem
    Stage2 --> Stage2Mem
    Stage3 --> Stage3Mem
    
    Stage3Mem --> Gather
    Gather --> Forward
    Forward --> Backward
```

**DeepSpeed ZeRO Configuration Flow**: Shows how ZeRO stages are configured and their memory-speed tradeoffs. Stage 3 requires explicit parameter gathering for certain operations.

**Configuration Functions**:
- `get_train_ds_config()`: [oat/utils/deepspeed.py:66-128]() - Training configuration
- `get_eval_ds_config()`: [oat/utils/deepspeed.py:130-172]() - Evaluation configuration
- `DeepspeedStrategy.prepare()`: [oat/utils/deepspeed.py:348-363]() - Initializes models with DeepSpeed

**Sources**: [oat/utils/deepspeed.py:66-172](), [oat/utils/deepspeed.py:214-264]()

---

## Custom Implementation Extension Points

The framework provides clear extension points for implementing custom components:

```mermaid
graph TB
    subgraph "Base Classes"
        ActorBase["ActorBase<br/>abstract methods:<br/>- step()<br/>- generate()"]
        LearnerBase["LearnerBase<br/>abstract methods:<br/>- learn()<br/>- learning_step()"]
        OfflineLearner["OfflineLearner<br/>adds prepare_data()"]
    end
    
    subgraph "Custom Actor Implementation"
        CustomActor["class CustomActor(ActorBase)"]
        ActorStep["def step(self, ...)<br/>Generate responses"]
        ActorGenerate["def generate(self, ...)<br/>Call vLLM or model"]
    end
    
    subgraph "Custom Learner Implementation"
        CustomLearner["class CustomLearner(LearnerBase)"]
        LearnMethod["def learn(self, learning_round)<br/>Main training loop"]
        LearningStep["def learning_step(self, data)<br/>Single batch update"]
        ModelForward["def model_forward(self, ...)<br/>Compute loss"]
    end
    
    subgraph "Custom Algorithm Components"
        LossFunc["Custom Loss Function<br/>DPOLoss, SimPOLoss, etc."]
        AdvCompute["Custom Advantage<br/>GAE, GRPO, etc."]
        DataType["Custom Data Type<br/>PreferenceData, etc."]
    end
    
    ActorBase --> CustomActor
    CustomActor --> ActorStep
    CustomActor --> ActorGenerate
    
    LearnerBase --> CustomLearner
    LearnerBase --> OfflineLearner
    OfflineLearner --> CustomLearner
    CustomLearner --> LearnMethod
    CustomLearner --> LearningStep
    CustomLearner --> ModelForward
    
    CustomLearner --> LossFunc
    CustomLearner --> AdvCompute
    CustomLearner --> DataType
```

**Extension Points Diagram**: Shows the inheritance hierarchy and key methods to override when implementing custom actors and learners.

**Key Base Classes**:
- `ActorBase`: Core actor interface for generation
- `LearnerBase`: Core learner interface for training
- `OfflineLearner`: [oat/learners/offline.py]() - Base class for offline learning

**Example Implementations**:
- `SFTLearner`: [oat/learners/sft.py:42-281]() - Supervised fine-tuning implementation
- `SFTLearner.learning_step()`: [oat/learners/sft.py:178-194]() - Single batch update
- `SFTLearner.model_forward()`: [oat/learners/sft.py:196-258]() - Forward pass with optional fused LM head

**Sources**: [oat/learners/sft.py:42-281]()

---

## Gradient Checkpointing and Activation Offloading

Two complementary techniques for reducing activation memory:

```mermaid
graph TB
    subgraph "Gradient Checkpointing"
        GCConfig["gradient_checkpointing=True"]
        GCEnable["model.gradient_checkpointing_enable()<br/>use_reentrant=False"]
        GCBehavior["Trade: Recompute activations<br/>during backward pass<br/>~80% activation memory reduction<br/>~30% slowdown"]
    end
    
    subgraph "Activation Offloading"
        AOConfig["activation_offloading=True"]
        AOContext["with save_on_cpu():<br/>forward pass"]
        AOBehavior["Trade: Move activations to CPU<br/>during forward pass<br/>~90% GPU activation memory reduction<br/>~40% slowdown"]
    end
    
    subgraph "Combined Usage"
        Both["Use both for maximum<br/>memory savings"]
        Tradeoff["~95% activation memory reduction<br/>~50-70% total slowdown<br/>Enables much larger batch sizes"]
    end
    
    subgraph "Implementation in SFTLearner"
        CheckContext["context = save_on_cpu()<br/>if activation_offloading<br/>else nullcontext()"]
        WithContext["with context:<br/>loss = model_forward(...)"]
    end
    
    GCConfig --> GCEnable
    GCEnable --> GCBehavior
    
    AOConfig --> AOContext
    AOContext --> AOBehavior
    
    GCBehavior --> Both
    AOBehavior --> Both
    Both --> Tradeoff
    
    AOConfig --> CheckContext
    CheckContext --> WithContext
```

**Activation Memory Management**: Shows how gradient checkpointing and activation offloading work together to dramatically reduce memory usage at the cost of some training speed.

**Implementation Details**:
- `LLM.gradient_checkpointing_enable()`: [oat/model.py:171-176]() - Enables gradient checkpointing
- `SFTLearner.learning_step()`: [oat/learners/sft.py:184-194]() - Uses `save_on_cpu()` context
- `Critic.gradient_checkpointing_enable()`: [oat/model.py:336-341]() - Critic gradient checkpointing

**Sources**: [oat/model.py:171-179](), [oat/learners/sft.py:184-194]()

---

## Fused LM Head Optimization

The fused LM head optimization reduces memory by computing cross-entropy loss without materializing full logits:

```mermaid
graph LR
    subgraph "Standard Path"
        StdHidden["Hidden States<br/>[B, L, D]"]
        StdLogits["Logits = hidden @ W^T<br/>[B, L, V]<br/>LARGE MEMORY"]
        StdLogprob["log_softmax(logits)<br/>[B, L, V]"]
        StdLoss["gather target logprobs<br/>compute loss"]
    end
    
    subgraph "Fused Path"
        FusedHidden["Hidden States<br/>[B, L, D]"]
        FusedLinear["FusedLinear<br/>hidden, W, targets"]
        FusedLogprob["Directly compute<br/>target logprobs<br/>[B, L]<br/>SMALL MEMORY"]
        FusedLoss["compute loss<br/>~10x less memory"]
    end
    
    subgraph "Configuration"
        Config["use_fused_lm_head=True"]
        ZeRO3["Requires ZeRO-3<br/>GatheredParameters<br/>for vocab weights"]
    end
    
    StdHidden --> StdLogits
    StdLogits --> StdLogprob
    StdLogprob --> StdLoss
    
    FusedHidden --> FusedLinear
    FusedLinear --> FusedLogprob
    FusedLogprob --> FusedLoss
    
    Config --> FusedLinear
    ZeRO3 --> FusedLinear
```

**Fused LM Head**: Shows how the fused implementation avoids materializing the full logits tensor by directly computing target token log probabilities.

**Implementation**:
- Usage in `SFTLearner.model_forward()`: [oat/learners/sft.py:220-249]()
- Configuration: `use_fused_lm_head=True` in `OATArgs`
- Memory savings: ~10x reduction in forward pass memory for large vocabularies (50K-150K tokens)

**Sources**: [oat/learners/sft.py:220-249]()

---

## Model Saving and Loading with LoRA

Special handling for LoRA models during checkpointing:

```mermaid
graph TB
    subgraph "Saving Process"
        SaveCall["strategy.save_model()"]
        Unwrap["_unwrap_model()<br/>Get base model"]
        CheckPeft["isinstance(model, PeftModel)?"]
        PeftSave["save_pretrained()<br/>Only adapter weights"]
        FullSave["save_pretrained()<br/>Full model weights"]
        StateDict["_consolidated_16bit_state_dict()<br/>for ZeRO-3"]
    end
    
    subgraph "Checkpoint Rotation"
        CheckNum["len(subdirs) > max_num?"]
        CheckSize["total_size > max_mem?"]
        Delete["shutil.rmtree(oldest_dir)"]
    end
    
    subgraph "LoRA-Specific"
        AdapterBin["adapter_model.bin"]
        AdapterConfig["adapter_config.json"]
        RemoveSafe["Remove adapter_model.safetensors<br/>if ZeRO-3"]
    end
    
    SaveCall --> Unwrap
    Unwrap --> CheckPeft
    CheckPeft -->|Yes| PeftSave
    CheckPeft -->|No| FullSave
    FullSave --> StateDict
    
    SaveCall --> CheckNum
    CheckNum -->|Yes| Delete
    SaveCall --> CheckSize
    CheckSize -->|Yes| Delete
    
    PeftSave --> AdapterBin
    PeftSave --> AdapterConfig
    StateDict --> RemoveSafe
```

**Model Checkpointing**: Shows the special handling for LoRA models, which only save adapter weights, and the checkpoint rotation logic that prevents disk overflow.

**Key Functions**:
- `DeepspeedStrategy.save_model()`: [oat/utils/deepspeed.py:468-576]() - Main save logic
- `DeepspeedStrategy.save_ckpt()`: [oat/utils/deepspeed.py:684-729]() - DeepSpeed checkpoint format
- `DeepspeedStrategy.load_ckpt()`: [oat/utils/deepspeed.py:731-752]() - Load checkpoint

**Configuration**:
- `max_num`: Maximum number of checkpoints to keep (default: 3)
- `max_mem`: Maximum disk space in GB (default: 1000)

**Sources**: [oat/utils/deepspeed.py:468-576](), [oat/utils/deepspeed.py:548-558]()

---

## CPU Offloading Configuration

DeepSpeed supports offloading parameters and optimizer states to CPU memory:

| Offload Type | Configuration | Memory Impact | Performance Impact |
|--------------|---------------|---------------|-------------------|
| **No Offload** | `model_offload=False`<br/>`adam_offload=False` | All on GPU | Fastest |
| **Optimizer Offload** | `model_offload=False`<br/>`adam_offload=True` | ~50% GPU memory reduction | ~10-20% slower |
| **Full Offload** | `model_offload=True`<br/>`adam_offload=True` | ~80% GPU memory reduction | ~40-60% slower |

**Offload Device Selection**: [oat/utils/deepspeed.py:80-87]()
```python
device = "cpu" if offload else "none"
zero_opt_dict = {
    "offload_param": {"device": device},
    "offload_optimizer": {
        "device": "cpu" if adam_offload else "none",
        "pin_memory": True,
    },
}
```

**Optimizer Selection**: [oat/utils/deepspeed.py:267-274]()
```python
AdamOptimizer = DeepSpeedCPUAdam if self.adam_offload else FusedAdam
```

**Use Cases**:
- **Optimizer Offload**: Training 7B-13B models on 24GB GPUs
- **Full Offload**: Training 30B+ models on 24GB GPUs with LoRA
- **No Offload**: Maximum speed when GPU memory is sufficient

**Sources**: [oat/utils/deepspeed.py:66-128](), [oat/utils/deepspeed.py:267-274]()

---

## Best Practices for Advanced Features

### Memory Optimization Strategy

Choose optimization techniques based on your model size and hardware:

```mermaid
graph TD
    Start["Model Size?"]
    Small["< 7B parameters"]
    Medium["7B - 13B parameters"]
    Large["13B - 30B parameters"]
    VeryLarge["> 30B parameters"]
    
    SmallOpt["Standard training<br/>ZeRO-2<br/>bf16"]
    MediumOpt["ZeRO-2<br/>Gradient checkpointing<br/>Optional: LoRA rank 64"]
    LargeOpt["ZeRO-3<br/>Gradient checkpointing<br/>LoRA rank 32-64<br/>Optional: CPU offload"]
    VeryLargeOpt["ZeRO-3<br/>Full CPU offload<br/>LoRA rank 16-32<br/>4-bit quantization<br/>Activation offloading"]
    
    Start --> Small
    Start --> Medium
    Start --> Large
    Start --> VeryLarge
    
    Small --> SmallOpt
    Medium --> MediumOpt
    Large --> LargeOpt
    VeryLarge --> VeryLargeOpt
```

**Memory Optimization Decision Tree**: Recommended configuration based on model size and available GPU memory.

### LoRA Configuration Guidelines

| Model Size | Recommended Rank | Target Modules | Training Time Impact |
|-----------|------------------|----------------|---------------------|
| 7B | 64-128 | `["q_proj", "v_proj", "k_proj", "o_proj"]` | ~1.2x slower |
| 13B | 32-64 | `["q_proj", "v_proj", "k_proj", "o_proj"]` | ~1.3x slower |
| 30B+ | 16-32 | `["q_proj", "v_proj"]` | ~1.4x slower |

**Alpha Setting**: Typically set `lora_alpha = lora_rank` for balanced scaling.

### Combining Optimizations

Recommended combinations for different scenarios:

**Scenario 1: Maximum Speed (GPU memory available)**
```python
zero_stage=2
gradient_checkpointing=False
lora_rank=0
model_offload=False
adam_offload=False
```

**Scenario 2: Balanced (7B-13B models, 24GB GPU)**
```python
zero_stage=2
gradient_checkpointing=True
lora_rank=64
model_offload=False
adam_offload=False
```

**Scenario 3: Maximum Memory Efficiency (30B+ models, 24GB GPU)**
```python
zero_stage=3
gradient_checkpointing=True
lora_rank=32
model_offload=True
adam_offload=True
activation_offloading=True
use_fused_lm_head=True
load_in_4bit=True
```

**Sources**: [oat/utils/deepspeed.py:49-63](), [oat/model.py:40-126]()

---

## Next Steps

For detailed information on specific advanced topics:
- **[LoRA Training](#7.1)**: Configuration, weight synchronization, and best practices
- **[Memory Optimization](#7.2)**: Deep dive into each optimization technique
- **[Custom Actor and Learner Implementation](#7.3)**: Step-by-step guide to extending the framework

For configuration reference, see [OATArgs Reference](#5.1).

For distributed training setup, see [Distributed Training with DeepSpeed](#4.1).

**Sources**: [oat/utils/deepspeed.py:1-764](), [oat/model.py:1-348](), [oat/learners/sft.py:1-281]()

---

# Page: LoRA Training

# LoRA Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [oat/learners/base.py](oat/learners/base.py)
- [oat/learners/sft.py](oat/learners/sft.py)
- [oat/model.py](oat/model.py)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document describes parameter-efficient fine-tuning with Low-Rank Adaptation (LoRA) in the OAT framework. It covers LoRA configuration, model initialization, weight synchronization between learners and actors, and LoRA-specific optimizations for memory efficiency.

For general model configuration, see [Models (LLM and Critic)](#2.4). For distributed training infrastructure, see [Distributed Training with DeepSpeed](#4.1).

---

## Overview

OAT supports LoRA training for both the policy model (`LLM`) and the value model (`Critic`) using the PEFT library. LoRA enables training large language models with significantly reduced memory footprint by introducing trainable low-rank matrices into the attention layers while freezing the base model parameters.

```mermaid
graph TB
    subgraph "LoRA Training Workflow"
        Config["OATArgs<br/>lora_rank > 0<br/>lora_alpha<br/>target_modules"]
        
        subgraph "Model Initialization"
            BaseModel["Load Base Model<br/>AutoModelForCausalLM"]
            LoraConfig["LoraConfig<br/>task_type=CAUSAL_LM<br/>r=lora_rank"]
            PeftModel["get_peft_model()<br/>Wrap with LoRA adapters"]
        end
        
        subgraph "Training"
            Forward["Forward Pass<br/>Only LoRA params<br/>require gradients"]
            Backward["Backward Pass<br/>Update LoRA matrices"]
            Checkpoint["Save LoRA Adapters<br/>strategy.save_model()"]
        end
        
        subgraph "Weight Synchronization"
            SyncMode{"lora_sync_only?"}
            MergeMode["Merge Adapter<br/>Broadcast Full Weights<br/>Unmerge Adapter"]
            DiskMode["Save LoRA to Disk<br/>Actors Load via Path"]
        end
    end
    
    Config --> BaseModel
    BaseModel --> LoraConfig
    LoraConfig --> PeftModel
    PeftModel --> Forward
    Forward --> Backward
    Backward --> Checkpoint
    Backward --> SyncMode
    SyncMode -->|"False"| MergeMode
    SyncMode -->|"True"| DiskMode
```

**Key Features:**
- **Memory Efficiency**: Train models with 2-10x less memory compared to full fine-tuning
- **Flexible Target Modules**: Configure which layers receive LoRA adapters
- **Multiple Sync Modes**: Choose between merge-and-broadcast or disk-based synchronization
- **Quantization Support**: Compatible with 4-bit quantization for extreme memory savings
- **Both Model Types**: Supports LoRA for both policy and critic models

**Sources:** [oat/model.py:37-183](), [oat/learners/base.py:696-806](), [README.md:15-16]()

---

## Configuration Parameters

LoRA training is enabled and configured through `OATArgs`. Setting `lora_rank > 0` activates LoRA mode.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `lora_rank` | int | 0 | LoRA rank dimension. Set > 0 to enable LoRA (typically 8, 16, 32, 64) |
| `lora_alpha` | int | 16 | LoRA scaling factor. Typically set to 1-2x `lora_rank` |
| `lora_dropout` | float | 0.0 | Dropout probability for LoRA layers |
| `target_modules` | List[str] | None | Modules to apply LoRA. If None, PEFT applies to default attention layers |
| `lora_sync_only` | bool | False | If True, sync LoRA weights via disk instead of merge+broadcast |

**Example Configuration:**
```python
args = OATArgs(
    lora_rank=16,           # Enable LoRA with rank 16
    lora_alpha=32,          # Alpha scaling factor
    lora_dropout=0.05,      # Small dropout for regularization
    target_modules=["q_proj", "v_proj", "k_proj", "o_proj"],  # Attention layers
    lora_sync_only=False,   # Use merge+broadcast sync
)
```

**Target Modules:**
Common choices for `target_modules` based on model architecture:
- **LLaMA/Mistral**: `["q_proj", "v_proj"]` (minimal) or `["q_proj", "v_proj", "k_proj", "o_proj"]` (recommended)
- **GPT-2**: `["c_attn", "c_proj"]`
- **All Linear Layers**: Set to `None` to let PEFT auto-detect, or explicitly list all linear layers including `["gate_proj", "up_proj", "down_proj"]` for MLP layers

**Sources:** [oat/learners/base.py:103-106](), [oat/model.py:97-105]()

---

## Model Initialization with LoRA

### LLM (Policy Model)

The `LLM` class in `oat/model.py` handles LoRA initialization using PEFT's `LoraConfig` and `get_peft_model`.

```mermaid
graph LR
    subgraph "LLM Initialization with LoRA"
        Init["LLM.__init__()"]
        LoadBase["Load Base Model<br/>from_pretrained()"]
        EnableGrad["enable_input_require_grads()"]
        CreateConfig["LoraConfig<br/>TaskType.CAUSAL_LM"]
        WrapPeft["get_peft_model()"]
        Quant4bit{"load_in_4bit?"}
        TypeCast["Cast LoRA to BF16<br/>Norms to FP32"]
        MoECheck["Check MoE Config"]
        DisableCache["Disable KV Cache"]
    end
    
    Init --> LoadBase
    LoadBase --> EnableGrad
    EnableGrad --> CreateConfig
    CreateConfig --> WrapPeft
    WrapPeft --> Quant4bit
    Quant4bit -->|"Yes"| TypeCast
    Quant4bit -->|"No"| MoECheck
    TypeCast --> MoECheck
    MoECheck --> DisableCache
```

**Implementation Details:**

[oat/model.py:92-116]() shows the LoRA initialization process:

1. **Enable Input Gradients**: Required for LoRA to work with frozen base model
   ```python
   self.model.enable_input_require_grads()
   ```

2. **Create LoRA Configuration**:
   ```python
   lora_config = LoraConfig(
       task_type=TaskType.CAUSAL_LM,
       r=lora_rank,
       lora_alpha=lora_alpha,
       target_modules=target_modules,
       lora_dropout=lora_dropout,
       bias="none",
   )
   ```

3. **Wrap Model with PEFT**:
   ```python
   self.model = get_peft_model(self.model, lora_config)
   ```

4. **4-bit Quantization Handling** [oat/model.py:107-115]():
   - Cast LoRA layers to BF16
   - Cast normalization layers to FP32 for stability
   - Cast embedding and LM head to BF16

**Sources:** [oat/model.py:92-116]()

### Critic (Value Model)

The `Critic` class supports LoRA similarly to `LLM`, with additional considerations for the value head.

[oat/model.py:297-319]() shows that the Critic's LoRA initialization mirrors the LLM's approach, but the value head itself is not adapted with LoRA—only the transformer backbone receives LoRA adapters.

**Sources:** [oat/model.py:297-319]()

---

## Weight Synchronization Strategies

During online training, the learner must periodically synchronize updated weights to actors for response generation. LoRA training supports two synchronization strategies.

```mermaid
graph TB
    subgraph "Weight Synchronization Flow"
        Trigger["sync_params_to_actors()"]
        CheckLora{"lora_rank > 0?"}
        CheckMode{"lora_sync_only?"}
        
        subgraph "Full Fine-Tuning Path"
            FullSync["Broadcast Full Model<br/>via IPC/NCCL"]
        end
        
        subgraph "LoRA Merge+Broadcast Path"
            Merge["unwrapped_model.merge_adapter()"]
            CleanDict["Clean State Dict<br/>Remove LoRA prefixes"]
            Broadcast["Broadcast Parameters<br/>via model_update_group"]
            Unmerge["unwrapped_model.unmerge_adapter()"]
        end
        
        subgraph "LoRA Disk Sync Path"
            SaveDisk["strategy.save_model()<br/>to lora_dir"]
            UpdatePath["actor.update_lora_path()"]
            ActorLoad["Actors Load LoRA<br/>from Disk"]
        end
        
        ClearCache["torch.cuda.empty_cache()"]
        IncrVersion["pi_beta_version += 1"]
    end
    
    Trigger --> CheckLora
    CheckLora -->|"No"| FullSync
    CheckLora -->|"Yes"| CheckMode
    CheckMode -->|"False"| Merge
    CheckMode -->|"True"| SaveDisk
    
    Merge --> CleanDict
    CleanDict --> Broadcast
    Broadcast --> Unmerge
    
    SaveDisk --> UpdatePath
    UpdatePath --> ActorLoad
    
    FullSync --> ClearCache
    Unmerge --> ClearCache
    ActorLoad --> ClearCache
    ClearCache --> IncrVersion
```

**Sources:** [oat/learners/base.py:696-806]()

### Strategy 1: Merge and Broadcast (Default)

When `lora_sync_only=False`, the learner merges LoRA adapters into the base model, broadcasts the full merged weights, then unmerges to restore the original state.

**Process** [oat/learners/base.py:719-745]():

1. **Merge Adapter**:
   ```python
   unwrapped_model = self.strategy._unwrap_model(self.model)
   unwrapped_model.merge_adapter()
   ```

2. **Clean State Dictionary**: Remove PEFT-specific prefixes and adapter weights
   - Remove `"base_model.model."` prefix
   - Remove `".base_layer"` suffix
   - Filter out adapter parameters (e.g., containing `"_lora"`)
   - Handle `modules_to_save` (e.g., embedding layers)

3. **Broadcast to Actors**: Iterate through cleaned state dict and broadcast each parameter to vLLM engines via the `model_update_group` process group

4. **Unmerge Adapter** [oat/learners/base.py:801-803]():
   ```python
   unwrapped_model.unmerge_adapter()
   ```

**Advantages:**
- Actors receive full merged weights, no LoRA overhead during inference
- Compatible with standard vLLM inference

**Disadvantages:**
- Higher memory usage during merge operation
- Slower synchronization due to broadcasting full weights

**Sources:** [oat/learners/base.py:719-745](), [oat/learners/base.py:801-803]()

### Strategy 2: Disk-Based LoRA Sync

When `lora_sync_only=True`, the learner saves only LoRA adapter weights to disk, and actors load them dynamically.

**Process** [oat/learners/base.py:746-758]():

1. **Save LoRA to Disk**:
   ```python
   lora_dir = os.path.join(self.save_path, "lora")
   model_id = "step_{:09d}".format(self.steps)
   self.strategy.save_model(
       self.model,
       self.tokenizer,
       lora_dir,
       tag=model_id,
       max_num=1,  # Only keep latest for sync
   )
   ```

2. **Update Actor LoRA Path**:
   ```python
   lora_path = os.path.join(lora_dir, model_id)
   _ = [actor.update_lora_path(lora_path) for actor in self.actors]
   ```

3. **Actors Load LoRA**: Actors dynamically load the new LoRA adapters from disk

**Advantages:**
- Faster synchronization (only adapter weights transferred)
- Lower memory usage (no merge operation)
- Suitable for very large models

**Disadvantages:**
- Actors need to support LoRA loading (requires vLLM LoRA support)
- Disk I/O overhead
- Additional complexity in actor implementation

**Sources:** [oat/learners/base.py:746-758]()

---

## LoRA-Specific Optimizations

### ZeRO-3 Integration

LoRA training is fully compatible with DeepSpeed ZeRO-3 optimization. During weight synchronization, the `_broadcast_to_vllm` method handles parameter gathering:

[oat/learners/base.py:788-794]() shows:
```python
with deepspeed.zero.GatheredParameters(
    [param], enabled=self.strategy.args.zero_stage == 3
):
    if self.strategy.is_group_rank_0():
        dist.broadcast(param.data, 0, group=self._model_update_group)
```

This ensures sharded parameters are gathered before broadcasting to actors.

**Sources:** [oat/learners/base.py:788-794]()

### 4-bit Quantization + LoRA

OAT supports QLoRA (Quantized LoRA) by combining 4-bit base model quantization with LoRA adapters.

**Configuration:**
```python
args = OATArgs(
    load_in_4bit=True,
    lora_rank=16,
    bf16=True,  # Required for 4-bit
)
```

**Type Casting** [oat/model.py:107-115]():
- LoRA layers: Cast to BF16 for compute
- Normalization layers: Cast to FP32 for numerical stability
- Embedding and LM head: Cast to BF16 if possible

This mixed-precision approach maintains training stability while maximizing memory savings.

**Sources:** [oat/model.py:107-115]()

### Memory Management

LoRA training reduces memory through several mechanisms:

1. **Fewer Trainable Parameters**: Only low-rank matrices are trained
   ```python
   # Example: 7B model with LoRA rank 16
   # Full fine-tuning: ~7B trainable params
   # LoRA: ~8-16M trainable params (~0.2%)
   ```

2. **Gradient Checkpointing**: Compatible with activation checkpointing
   [oat/learners/base.py:110-115]():
   ```python
   if args.gradient_checkpointing:
       self.model.gradient_checkpointing_enable(
           gradient_checkpointing_kwargs={
               "use_reentrant": args.gradient_checkpointing_use_reentrant
           }
       )
   ```

3. **CPU Offloading**: Can offload optimizer states for LoRA parameters
   [oat/learners/sft.py:184]():
   ```python
   context = save_on_cpu() if self.args.activation_offloading else nullcontext()
   ```

**Sources:** [oat/learners/base.py:110-115](), [oat/learners/sft.py:184]()

---

## Training and Checkpointing

### Saving LoRA Models

The `DeepspeedStrategy.save_model` method automatically handles LoRA model saving through PEFT's interface.

**During Training** [oat/learners/base.py:535-542]():
```python
self.strategy.save_model(
    self.model,
    self.tokenizer,
    os.path.join(self.save_path, "saved_models"),
    tag="step_{:05d}".format(self.steps),
    max_num=self.args.max_save_num,
)
```

**LoRA Directory Structure:**
```
save_path/
├── lora/                    # For lora_sync_only mode
│   └── step_000001000/
│       ├── adapter_config.json
│       └── adapter_model.bin
└── saved_models/            # Regular checkpoints
    └── step_00100/
        ├── adapter_config.json
        ├── adapter_model.bin
        └── tokenizer files...
```

**Sources:** [oat/learners/base.py:535-542](), [oat/learners/base.py:84-86]()

### Loading LoRA Models

To resume training or use a saved LoRA adapter:

**Resume Training:**
```python
args = OATArgs(
    resume_dir="path/to/saved_models/step_00100",
    resume_tag="step_00100",
    lora_rank=16,  # Must match saved model
)
```

**Merge LoRA for Deployment:**
```python
from peft import PeftModel

# Load base model
base_model = AutoModelForCausalLM.from_pretrained("base_model_path")

# Load LoRA adapter
model = PeftModel.from_pretrained(base_model, "path/to/lora/adapter")

# Merge and save
merged_model = model.merge_and_unload()
merged_model.save_pretrained("path/to/merged_model")
```

**Sources:** [oat/learners/base.py:327-333]()

---

## Best Practices and Considerations

### Choosing LoRA Rank

| Rank | Use Case | Memory Savings | Performance |
|------|----------|----------------|-------------|
| 4-8 | Minimal adaptation, style transfer | ~95% | Good for simple tasks |
| 16-32 | Standard fine-tuning | ~90% | Comparable to full FT |
| 64-128 | Complex tasks, large divergence | ~80% | Near full FT performance |

**Recommendation:** Start with rank 16. Increase if underfitting, decrease if overfitting or memory-constrained.

**Sources:** Based on empirical observations from [README.md:15-16]()

### LoRA Alpha Scaling

The effective learning rate for LoRA parameters is scaled by `lora_alpha / lora_rank`. Common patterns:

- **Conservative**: `lora_alpha = lora_rank` (scaling factor = 1)
- **Standard**: `lora_alpha = 2 * lora_rank` (scaling factor = 2)
- **Aggressive**: `lora_alpha = 4 * lora_rank` (scaling factor = 4)

**Sources:** [oat/model.py:99-100]()

### Target Module Selection

**Minimal (Fastest, Least Memory):**
```python
target_modules=["q_proj", "v_proj"]
```

**Recommended (Balanced):**
```python
target_modules=["q_proj", "v_proj", "k_proj", "o_proj"]
```

**Comprehensive (Best Performance):**
```python
target_modules=["q_proj", "v_proj", "k_proj", "o_proj", 
                "gate_proj", "up_proj", "down_proj"]
```

**Sources:** [oat/model.py:101]()

### Synchronization Mode Selection

**Use Merge+Broadcast (`lora_sync_only=False`) when:**
- Actors run standard vLLM without LoRA support
- Network bandwidth is high
- Synchronization frequency is low

**Use Disk Sync (`lora_sync_only=True`) when:**
- Model is very large (>30B parameters)
- Synchronization is frequent
- Fast disk I/O available
- Actors support LoRA loading

**Sources:** [oat/learners/base.py:719-758]()

### Debugging LoRA Training

**Check Trainable Parameters:**
```python
# After model initialization
self.model.print_trainable_parameters()
# Output: trainable params: 8,388,608 || all params: 6,738,415,616 || trainable%: 0.1244
```

**Common Issues:**
1. **No LoRA layers created**: Check `target_modules` matches model architecture
2. **Memory still high**: Verify `lora_rank > 0` and check base model isn't unfrozen
3. **Slow synchronization**: Consider `lora_sync_only=True` for large models
4. **Training instability**: Lower learning rate or increase `lora_alpha`

**Sources:** [oat/model.py:182]()

---

## Integration with Training Algorithms

LoRA is compatible with all training algorithms in OAT:

### PPO with LoRA
```python
args = OATArgs(
    algo="ppo",
    lora_rank=16,
    lora_alpha=32,
)
```
Both policy and critic can use LoRA independently.

### DPO/SimPO with LoRA
```python
args = OATArgs(
    algo="dpo",
    lora_rank=16,
)
```
Policy uses LoRA while reference model remains frozen.

### SFT with LoRA
[oat/learners/sft.py]() shows SFT fully supports LoRA training with the same configuration options.

**Sources:** [oat/learners/sft.py:42-52](), [oat/learners/base.py:96-108]()

---

## Performance Validation

According to [README.md:15-16](), OAT's LoRA-RL implementation has been validated to achieve performance comparable to full fine-tuning RL, as highlighted by John Schulman. This validation demonstrates that parameter-efficient training with LoRA does not compromise alignment quality while providing substantial memory and computational savings.

**Sources:** [README.md:15-16]()

---

# Page: Memory Optimization

# Memory Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oat/actors/base.py](oat/actors/base.py)
- [oat/algorithms/ppo_multiturn.py](oat/algorithms/ppo_multiturn.py)
- [oat/types.py](oat/types.py)
- [oat/utils/data.py](oat/utils/data.py)
- [oat/utils/deepspeed.py](oat/utils/deepspeed.py)
- [oat/utils/lm_head.py](oat/utils/lm_head.py)

</details>



## Purpose and Scope

This page documents memory optimization techniques available in the OAT framework to enable training and inference of large language models on resource-constrained hardware. These techniques span both the actor (inference) and learner (training) components of the system.

For LoRA-specific memory optimizations, see [LoRA Training](#7.1). For general distributed training infrastructure, see [Distributed Training with DeepSpeed](#4.1). For configuration of these features, see [OATArgs Reference](#5.1).

---

## Overview of Memory Optimization Techniques

The OAT framework implements multiple complementary memory optimization strategies across different system layers:

```mermaid
graph TB
    subgraph "Actor Memory Optimizations"
        vLLMSleep["vLLM Sleep/Wake Mode<br/>actors/base.py:238-246"]
        PrefixCache["Prefix Cache Reset<br/>actors/base.py:235-236"]
    end
    
    subgraph "Model Computation Optimizations"
        FusedLM["Fused LM Head<br/>utils/lm_head.py"]
        GradCheck["Gradient Checkpointing<br/>model/*.py"]
    end
    
    subgraph "DeepSpeed Optimizations"
        ZeRO["ZeRO Stages 0/2/3<br/>utils/deepspeed.py:66-128"]
        CPUOffload["CPU Offloading<br/>Model & Optimizer<br/>utils/deepspeed.py:80-87"]
        MixedPrec["Mixed Precision<br/>BF16/FP16<br/>utils/deepspeed.py:108-113"]
    end
    
    subgraph "Training Optimizations"
        GradAcc["Gradient Accumulation<br/>utils/deepspeed.py:263-265"]
        BatchOpt["Batch Size Tuning<br/>args.train_batch_size"]
    end
    
    subgraph "Data Pipeline Optimizations"
        Tokenization["Efficient Tokenization<br/>utils/data.py"]
        Padding["Zero Padding<br/>utils/data.py:147-156"]
    end
    
    subgraph "Testing & Profiling"
        DryRun["Dry Run Mode<br/>args.dry_run"]
    end
    
    vLLMSleep -->|"Enables"| Collocation["GPU Collocation<br/>args.collocate"]
    FusedLM -->|"Reduces"| MemPeak["Peak Memory Usage"]
    ZeRO -->|"Reduces"| MemPeak
    CPUOffload -->|"Reduces"| GPUMem["GPU Memory"]
    GradCheck -->|"Reduces"| MemPeak
    MixedPrec -->|"Reduces"| MemPeak
    GradAcc -->|"Reduces"| MemPeak
    DryRun -->|"Tests"| MemPeak
```

**Sources:** [oat/actors/base.py:238-282](), [oat/utils/lm_head.py:1-260](), [oat/utils/deepspeed.py:66-128]()

---

## vLLM Sleep and Wake Mode

The actor component uses vLLM for efficient inference. To enable GPU collocation between actors and learners, OAT implements a sleep/wake mechanism that offloads actor model weights and KV cache to CPU memory when not in use.

### Sleep/Wake API

The `ActorBase` class provides two methods for memory management:

| Method | Purpose | Location |
|--------|---------|----------|
| `sleep(level=1)` | Offload model weights and KV cache to CPU | [oat/actors/base.py:238-243]() |
| `wake_up()` | Reload model weights and KV cache to GPU | [oat/actors/base.py:245-246]() |

### Usage Pattern

```mermaid
sequenceDiagram
    participant Learner
    participant Actor
    participant GPU
    participant CPU
    
    Note over Learner,CPU: Training Phase Starts
    Learner->>Actor: Request sleep
    Actor->>GPU: Offload weights & KV cache
    GPU->>CPU: Transfer data
    Note over Actor: Actor inactive (minimal GPU usage)
    
    Learner->>Learner: Training updates
    
    Note over Learner,CPU: Generation Phase Starts
    Learner->>Actor: Wake up
    Actor->>CPU: Request weights & KV cache
    CPU->>GPU: Transfer data back
    Actor->>Actor: Ready for inference
    
    Learner->>Actor: Generate responses
    Actor->>Learner: Return results
```

**Sources:** [oat/actors/base.py:238-246]()

### Configuration

The sleep/wake mechanism is particularly useful when `collocate=True`:

```python
# Enable GPU collocation (actors and learners share GPUs)
args.collocate = True
```

When collocation is enabled, the system automatically manages sleep/wake cycles to minimize GPU memory conflicts between actors and learners.

**Sources:** [oat/actors/base.py:238-246](), [oat/utils/deepspeed.py:253-265]()

---

## Fused LM Head

The fused LM head is a custom PyTorch autograd function that computes token log probabilities and entropy in a memory-efficient manner by processing the vocabulary matrix in chunks rather than materializing the full logits tensor.

### Memory Savings

Traditional approach materializes full logits:
- **Memory Usage:** `batch_size × sequence_length × vocab_size × dtype_size`
- Example: `32 × 2048 × 50257 × 4 bytes ≈ 13 GB`

Fused approach processes in chunks:
- **Memory Usage:** `batch_size × chunk_size × vocab_size × dtype_size`
- Example: `32 × 512 × 50257 × 4 bytes ≈ 3.3 GB`

### Implementation

```mermaid
graph LR
    subgraph "FusedLinearFunction"
        Input["Hidden States<br/>[B, T, D]"]
        Chunk1["Chunk 1<br/>[B, chunk_size, D]"]
        Chunk2["Chunk 2<br/>[B, chunk_size, D]"]
        ChunkN["Chunk N<br/>[B, chunk_size, D]"]
        
        Compute1["Compute logits & probs<br/>_fused_linear_fwd"]
        Compute2["Compute logits & probs<br/>_fused_linear_fwd"]
        ComputeN["Compute logits & probs<br/>_fused_linear_fwd"]
        
        Output1["Log probs + Entropy<br/>Chunk 1"]
        Output2["Log probs + Entropy<br/>Chunk 2"]
        OutputN["Log probs + Entropy<br/>Chunk N"]
        
        Final["Concatenated Output<br/>[B, T]"]
    end
    
    Input --> Chunk1
    Input --> Chunk2
    Input --> ChunkN
    
    Chunk1 --> Compute1 --> Output1
    Chunk2 --> Compute2 --> Output2
    ChunkN --> ComputeN --> OutputN
    
    Output1 --> Final
    Output2 --> Final
    OutputN --> Final
```

**Sources:** [oat/utils/lm_head.py:36-98](), [oat/utils/lm_head.py:100-234]()

### Key Components

| Component | Purpose | Location |
|-----------|---------|----------|
| `FusedLinear` | PyTorch module wrapper | [oat/utils/lm_head.py:236-260]() |
| `FusedLinearFunction` | Custom autograd function | [oat/utils/lm_head.py:100-234]() |
| `_fused_linear_fwd` | Forward pass computation | [oat/utils/lm_head.py:36-58]() |
| `_fused_linear_bwd` | Backward pass computation | [oat/utils/lm_head.py:61-97]() |

### Forward Pass

The forward pass processes hidden states in chunks:

1. **Chunking:** Divide sequence length `T` into chunks of size `chunk_size` (default: 512)
2. **Computation:** For each chunk:
   - Compute logits: `logits = (hidden_states @ vocab_weights.t()) / temperature`
   - Compute probabilities: `probs = logits.softmax(dim=-1)`
   - Compute log probabilities: `log_probs = logits.log_softmax(dim=-1)`
   - Extract token log probs: `token_log_probs = log_probs.gather(-1, input_ids)`
   - Compute entropy (if requested): `entropy = logsumexp(logits) - sum(probs * logits)`
3. **Accumulation:** Concatenate results from all chunks

**Sources:** [oat/utils/lm_head.py:103-164]()

### Backward Pass

The backward pass similarly processes gradients in chunks:

1. **Chunking:** Process gradients chunk by chunk
2. **Gradient Computation:** For each chunk:
   - Compute gradient w.r.t. logits from log_probs gradient
   - Compute gradient w.r.t. logits from entropy gradient
   - Compute gradient w.r.t. hidden states: `dhidden_states = dlogits @ vocab_weights`
   - Accumulate gradient w.r.t. vocab weights: `dvocab_weights += dlogits.t() @ hidden_states`

**Sources:** [oat/utils/lm_head.py:166-233]()

### Configuration

The fused LM head is used automatically when computing log probabilities in learner components. The chunk size can be adjusted:

```python
# Default chunk size is 512
fused_linear = FusedLinear(chunk_size=512, compute_entropy=True)
```

**Sources:** [oat/utils/lm_head.py:236-260]()

---

## DeepSpeed Memory Optimizations

DeepSpeed provides several memory optimization features through ZeRO (Zero Redundancy Optimizer) and CPU offloading.

### ZeRO Optimization Stages

```mermaid
graph TB
    subgraph "Memory Partitioning Across Ranks"
        Stage0["ZeRO Stage 0<br/>No partitioning<br/>Baseline"]
        Stage2["ZeRO Stage 2<br/>Partition optimizer states<br/>+ gradients"]
        Stage3["ZeRO Stage 3<br/>Partition optimizer states<br/>+ gradients + parameters"]
    end
    
    subgraph "Memory Consumption"
        M0["Full model + optimizer<br/>on each GPU"]
        M2["Full model<br/>Partitioned optimizer + grads"]
        M3["All partitioned<br/>across GPUs"]
    end
    
    subgraph "Communication Overhead"
        C0["No extra communication"]
        C2["All-reduce gradients<br/>Broadcast optimizer states"]
        C3["All-gather parameters<br/>All-reduce gradients<br/>Broadcast optimizer states"]
    end
    
    Stage0 --> M0
    Stage2 --> M2
    Stage3 --> M3
    
    Stage0 --> C0
    Stage2 --> C2
    Stage3 --> C3
```

**Sources:** [oat/utils/deepspeed.py:66-128]()

### ZeRO Configuration

The ZeRO stage is controlled by the `zero_stage` parameter:

| Stage | Memory Savings | Use Case | Configuration |
|-------|----------------|----------|---------------|
| 0 | None | Debugging, small models | `args.zero_stage = 0` |
| 2 | ~2x | Most training scenarios | `args.zero_stage = 2` (default) |
| 3 | ~4x+ | Very large models | `args.zero_stage = 3` |

**Sources:** [oat/utils/deepspeed.py:58-63](), [oat/utils/deepspeed.py:81-98]()

### CPU Offloading

DeepSpeed can offload model parameters and optimizer states to CPU RAM:

```mermaid
graph LR
    subgraph "GPU Memory"
        Active["Active Parameters<br/>(forward/backward)"]
        Grads["Gradients"]
    end
    
    subgraph "CPU Memory"
        ModelOff["Model Parameters<br/>(when model_offload=True)"]
        OptimOff["Optimizer States<br/>(when adam_offload=True)"]
    end
    
    Active <-->|"Transfer as needed"| ModelOff
    Grads -->|"Update"| OptimOff
    OptimOff -->|"Updated params"| Active
```

**Sources:** [oat/utils/deepspeed.py:80-87]()

### Offloading Configuration

| Parameter | Purpose | Location |
|-----------|---------|----------|
| `model_offload` | Offload model parameters to CPU | [oat/utils/deepspeed.py:386]() |
| `adam_offload` | Offload optimizer states to CPU | [oat/utils/deepspeed.py:240](), [oat/utils/deepspeed.py:271]() |
| `ref_offload` | Offload reference model to CPU | [oat/utils/deepspeed.py:405]() |

Example configuration:

```python
args.zero_stage = 3
args.model_offload = True  # Offload model parameters
args.adam_offload = True   # Offload optimizer states
args.ref_offload = True    # Offload reference model (for DPO, PPO)
```

**Sources:** [oat/utils/deepspeed.py:66-128](), [oat/utils/deepspeed.py:384-430]()

### DeepSpeed Config Generation

The `get_train_ds_config` function generates the DeepSpeed configuration:

```python
def get_train_ds_config(
    offload,              # Model parameter offloading
    adam_offload=True,    # Optimizer state offloading
    stage=2,              # ZeRO stage
    bf16=True,           # BF16 mixed precision
    fp16=False,          # FP16 mixed precision
    max_norm=1.0,        # Gradient clipping
    zpg=8,               # ZeRO++ partition group size
    grad_accum_dtype=None,  # Gradient accumulation dtype
    overlap_comm=False,  # Overlap communication with computation
    use_ds_universal_ckpt=False,  # Universal checkpoint format
    deepcompile=False,   # DeepSpeed compilation
    tensor_parallel_size=1,  # Tensor parallelism
)
```

**Sources:** [oat/utils/deepspeed.py:66-128]()

### Mixed Precision Training

Mixed precision reduces memory by using lower precision data types:

| Precision | Memory Usage | Numeric Stability | Configuration |
|-----------|--------------|-------------------|---------------|
| FP32 | 1x (baseline) | Highest | Default (no flags) |
| BF16 | 0.5x | Good | `args.bf16 = True` |
| FP16 | 0.5x | Requires loss scaling | `args.fp16 = True` |

**Sources:** [oat/utils/deepspeed.py:59-60](), [oat/utils/deepspeed.py:108-113]()

### Gradient Accumulation

Gradient accumulation enables training with larger effective batch sizes while reducing per-step memory:

```python
# Gradient accumulation steps computed automatically
grad_acc_step = train_batch_size // train_batch_size_per_device // world_size
```

This allows processing `train_batch_size` total samples while only storing gradients for `train_batch_size_per_device` samples at a time.

**Sources:** [oat/utils/deepspeed.py:263-265]()

---

## Gradient Checkpointing

Gradient checkpointing (also known as activation checkpointing) trades computation for memory by not storing intermediate activations during the forward pass and recomputing them during the backward pass.

### Memory vs. Computation Tradeoff

| Mode | Forward Memory | Backward Computation | Use Case |
|------|----------------|---------------------|----------|
| Normal | Store all activations | Single pass | Memory-abundant scenarios |
| Checkpointing | Store only checkpoints | Recompute activations | Memory-constrained scenarios |

### Configuration

Gradient checkpointing is typically enabled at the model level through the underlying LLM library (e.g., Hugging Face Transformers). The exact configuration depends on the model architecture being used.

**Note:** For model-specific gradient checkpointing configuration, refer to the documentation of the underlying model library.

---

## GPU Collocation Mode

GPU collocation allows actors and learners to share the same GPUs, significantly reducing hardware requirements at the cost of increased orchestration complexity.

### Collocation Workflow

```mermaid
sequenceDiagram
    participant Scheduler as FeedbackCollector
    participant Learner
    participant Actor as Actor (vLLM)
    
    Note over Scheduler,Actor: Generation Phase
    Scheduler->>Actor: Wake up
    Actor->>Actor: Load weights to GPU
    Scheduler->>Actor: Generate responses
    Actor->>Scheduler: Return feedback data
    Scheduler->>Actor: Sleep
    Actor->>Actor: Offload weights to CPU
    
    Note over Scheduler,Actor: Training Phase
    Scheduler->>Learner: Process feedback
    Learner->>Learner: Training updates (GPU available)
    
    Note over Scheduler,Actor: Weight Sync Phase
    Learner->>Actor: Sync updated weights
    
    Note over Scheduler,Actor: Next Iteration
    Scheduler->>Actor: Wake up
```

**Sources:** [oat/actors/base.py:238-282]()

### Configuration

Enable collocation mode:

```python
args.collocate = True  # Enable GPU sharing
args.num_gpus_per_actor = 1  # Actor GPU allocation
args.learner_gpus_per_group = 4  # Learner GPU allocation
```

### Memory Considerations

When actors and learners collocate:

1. **Actor Sleep:** When learner is training, actor should be asleep (weights in CPU)
2. **Learner Training:** Full GPU memory available for training
3. **Weight Sync:** Efficient weight transfer between learner and actor
4. **Actor Wake:** Before generation, actor wakes up (weights back to GPU)

**Sources:** [oat/actors/base.py:238-246]()

---

## Data Pipeline Optimizations

The data pipeline implements several memory-efficient techniques for handling large datasets.

### Zero Padding

Zero padding with side control minimizes memory waste:

```python
def zero_pad_sequences(sequences, side: str = "left", value=0):
    """Pad sequences to max length with zeros."""
    max_len = max(seq.size(-1) for seq in sequences)
    padded_sequences = []
    for seq in sequences:
        pad_len = max_len - seq.size(-1)
        padding = (pad_len, 0) if side == "left" else (0, pad_len)
        padded_sequences.append(F.pad(seq, padding, value=value))
    return torch.stack(padded_sequences, dim=0)
```

**Sources:** [oat/utils/data.py:147-156]()

### Dataset Memory Management

| Dataset Class | Memory Optimization | Location |
|---------------|---------------------|----------|
| `PromptDataset` | Lazy tokenization, length filtering | [oat/utils/data.py:190-250]() |
| `PreferenceDataset` | Token-level padding control | [oat/utils/data.py:252-408]() |
| `TransitionDataset` | Efficient transition storage | [oat/utils/data.py:410-503]() |
| `TrajectoryDataset` | Multi-turn data compression | [oat/utils/data.py:562-645]() |

**Sources:** [oat/utils/data.py:190-645]()

---

## Dry Run Mode for Memory Testing

Dry run mode allows testing memory requirements without processing real data:

```python
args.dry_run = True
args.dry_run_prompt_len = 512
args.dry_run_response_len = 512
```

### How Dry Run Works

1. **Replace Real Data:** Substitute real token sequences with dummy data of fixed length
2. **Test Memory:** Run forward and backward passes to measure peak memory
3. **Profile:** Identify memory bottlenecks without data processing overhead

### Example Usage

```python
# Configure dry run
args.dry_run = True
args.dry_run_prompt_len = 1024  # Test with 1024 prompt tokens
args.dry_run_response_len = 512  # Test with 512 response tokens

# Run training to profile memory
# System will use dummy data of specified lengths
```

**Sources:** [oat/utils/data.py:358-374](), [oat/utils/data.py:454-470]()

---

## Memory Optimization Configuration Guide

### Recommended Configurations

| Scenario | Configuration | Expected Memory Savings |
|----------|---------------|------------------------|
| **Small Model (<7B)** | `zero_stage=2`, `bf16=True` | Baseline |
| **Medium Model (7B-13B)** | `zero_stage=2`, `bf16=True`, `adam_offload=True` | ~30% |
| **Large Model (13B-70B)** | `zero_stage=3`, `bf16=True`, `adam_offload=True`, `model_offload=True` | ~60% |
| **Very Large Model (>70B)** | `zero_stage=3`, `bf16=True`, `adam_offload=True`, `model_offload=True`, `ref_offload=True`, `collocate=True` | ~80% |

### Configuration Parameters

```mermaid
graph TB
    subgraph "Memory Configuration Parameters"
        ZeroStage["zero_stage<br/>0/2/3"]
        Precision["bf16 / fp16<br/>Mixed precision"]
        ModelOff["model_offload<br/>CPU offloading"]
        AdamOff["adam_offload<br/>Optimizer offloading"]
        RefOff["ref_offload<br/>Reference model offloading"]
        Collocate["collocate<br/>GPU sharing"]
        BatchSize["train_batch_size_per_device<br/>Per-GPU batch size"]
        GradAcc["Gradient accumulation<br/>(auto-computed)"]
    end
    
    subgraph "Memory Impact"
        GPUMem["GPU Memory Usage"]
        CPUMem["CPU Memory Usage"]
        Speed["Training Speed"]
    end
    
    ZeroStage -->|"Stage 3 reduces"| GPUMem
    Precision -->|"BF16/FP16 reduces"| GPUMem
    ModelOff -->|"Increases"| CPUMem
    ModelOff -->|"Reduces"| GPUMem
    AdamOff -->|"Increases"| CPUMem
    AdamOff -->|"Reduces"| GPUMem
    RefOff -->|"Reduces"| GPUMem
    Collocate -->|"Enables sharing"| GPUMem
    BatchSize -->|"Smaller reduces"| GPUMem
    GradAcc -->|"Reduces"| GPUMem
    
    ModelOff -->|"Slows"| Speed
    AdamOff -->|"Slows"| Speed
    ZeroStage -->|"Stage 3 slows"| Speed
```

**Sources:** [oat/utils/deepspeed.py:49-64](), [oat/utils/deepspeed.py:219-246]()

### Example: Memory-Efficient 70B Training

```python
args.zero_stage = 3
args.bf16 = True
args.model_offload = True
args.adam_offload = True
args.ref_offload = True
args.collocate = True
args.train_batch_size_per_device = 1
args.train_batch_size = 128  # Large effective batch via gradient accumulation
args.lora_rank = 16  # Use LoRA for further memory savings
```

### Monitoring Memory Usage

Key metrics to monitor during training:

1. **GPU Memory Allocated:** Track via CUDA APIs or monitoring tools
2. **GPU Memory Reserved:** Total reserved memory pool
3. **CPU Memory Usage:** When using offloading
4. **OOM (Out of Memory) Events:** Indicates configuration needs adjustment

**Sources:** [oat/utils/deepspeed.py:214-753]()

---

## Summary

Memory optimization in OAT is achieved through a combination of techniques:

1. **Actor-side:** vLLM sleep/wake mode for GPU collocation
2. **Computation:** Fused LM head for reduced peak memory during forward/backward passes
3. **Training:** DeepSpeed ZeRO stages and CPU offloading for distributed memory management
4. **Precision:** Mixed precision (BF16/FP16) for reduced memory footprint
5. **Data:** Efficient padding and dataset management
6. **Testing:** Dry run mode for memory profiling

These techniques can be combined to enable training and inference of very large models on limited hardware resources. Configuration should be tuned based on specific model size, hardware availability, and performance requirements.

**Sources:** [oat/actors/base.py:238-282](), [oat/utils/lm_head.py:1-260](), [oat/utils/deepspeed.py:1-764](), [oat/utils/data.py:1-645]()

---

# Page: Custom Actor and Learner Implementation

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oat/actors/base.py](oat/actors/base.py)
- [oat/algorithms/ppo.py](oat/algorithms/ppo.py)
- [oat/learners/base.py](oat/learners/base.py)

</details>



This guide is intended for developers who want to contribute to or extend the Open Alignment Toolkit (OAT) codebase. It covers development environment setup, coding standards, testing procedures, and provides guidance on extending various components of the system. For details on using OAT for experiments, please refer to [Experiments and Benchmarking](#6).

## Setting Up the Development Environment

To contribute to OAT, you'll need to set up your development environment properly. This section covers the necessary steps to get started with OAT development.

### Prerequisites

- Python 3.8 or higher
- Git
- Make (for using development commands)

### Getting Started

1. Clone the repository:
   ```bash
   git clone https://github.com/sail-sg/oat.git
   cd oat
   ```

2. Set up a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install development dependencies:
   ```bash
   pip install -e ".[dev]"
   ```

Sources: [Makefile:1-5]()

## Development Workflow

OAT provides a set of standardized development commands via the Makefile to ensure code quality and consistency. These commands help maintain a clean and well-documented codebase.

### Code Quality Tools

The repository uses several tools to maintain code quality:

- **Black** - Code formatting
- **isort** - Import sorting
- **pylint** - Linting
- **pydocstyle** - Documentation style checking
- **autoflake** - Removing unused imports

### Common Development Commands

```mermaid
flowchart TD
    A["Development Workflow"] --> B["make format"]
    A --> C["make lint"]
    A --> D["make check-docstyle"]
    A --> E["make test"]
    A --> F["make clean"]
    A --> G["make package"]
    
    B --> B1["Run autoflake"]
    B --> B2["Run black"]
    B --> B3["Run isort"]
    
    C --> C1["Run isort --check"]
    C --> C2["Run pylint"]
    
    D --> D1["Run pydocstyle"]
    
    E --> E1["Run pytest"]
    
    subgraph "Final Checks"
        H["make checks"]
    end
    
    H --> C
    H --> D
```

- **`make format`** - Format code using black, isort, and autoflake
- **`make lint`** - Check code style with isort and pylint
- **`make check-docstyle`** - Verify documentation style with pydocstyle
- **`make checks`** - Run all checks (lint and docstyle)
- **`make test`** - Run the test suite
- **`make clean`** - Remove build artifacts
- **`make package`** - Create distribution package
- **`make publish`** - Publish the package
- **`make addlicense`** - Add license headers to files

Sources: [Makefile:9-47]()

## Code Structure and Organization

Understanding the organization of the OAT codebase is essential for effective contributions. The code follows a modular architecture with clear separation of concerns.

### Core Components

```mermaid
classDiagram
    class "OAT Framework" {
        Actor
        Learner
        Oracle
        Config
        Utils
    }
    
    class "Actor" {
        ActorBase
        PreferenceActor
        RewardActor
        PPOActor
        XPOActor
        APLActor
    }
    
    class "Learner" {
        LearnerBase
        DAPLearner
        RLLearner
        PPOLearner
        XPOLearner
        APLLearner
    }
    
    class "Oracle" {
        OracleBase
        RemoteRMOracle
        RewardModel
    }
    
    class "Infra" {
        DeepSpeedStrategy
        vLLMEngine
        Plasma IPC
    }
    
    "OAT Framework" --> "Actor"
    "OAT Framework" --> "Learner"
    "OAT Framework" --> "Oracle"
    "OAT Framework" --> "Infra"
```

The codebase is organized as follows:

- **oat/** - Main package directory
  - **actor/** - Implementation of actors (response generators)
  - **learner/** - Implementation of learning algorithms
  - **oracle/** - Implementation of feedback mechanisms
  - **utils/** - Utility functions and common tools
  - **data/** - Data handling and preprocessing

Sources: System architecture diagrams

## Testing Framework

Testing is a critical part of the development process. OAT uses pytest for its testing framework.

### Running Tests

To run the test suite:

```bash
make test
```

This will automatically install pytest if needed and run all tests.

### Test Structure

Tests in OAT follow these conventions:

1. Tests are located in the `test/` directory
2. Test files are named with the `test_` prefix
3. Test functions are also named with the `test_` prefix
4. Tests use fixtures for common setup and teardown operations

### Example Test

Tests often follow this pattern, as seen in the remote RM oracle test:

```python
# Set up test components
remote_oracle = RemoteRMOracle(...)
# Prepare test data
prompts = [...]
candidate_1 = [...]
candidate_2 = [...]
# Execute functionality under test
scores = remote_oracle.compare(...)
# Assert expected results
```

Sources: [test/test_rm_server.py:15-40]()

## Extending OAT

OAT is designed to be easily extendable. This section provides guidance on how to extend different components of the framework.

```mermaid
flowchart TD
    subgraph "Extending OAT Components"
        A["Extension Points"]
        
        A --> B["Actors"]
        A --> C["Learners"]
        A --> D["Oracles"]
        A --> E["Algorithms"]
        
        B --> B1["Inherit from ActorBase"]
        B --> B2["Implement required methods"]
        B --> B3["Register new actor"]
        
        C --> C1["Inherit from LearnerBase"]
        C --> C2["Implement learn() method"]
        C --> C3["Implement learning_step()"]
        
        D --> D1["Inherit from OracleBase"]
        D --> D2["Implement feedback methods"]
        
        E --> E1["Add loss function"]
        E --> E2["Create algorithm class"]
        E --> E3["Register with framework"]
    end
```

### Adding a New Actor

To add a new actor:

1. Create a new class inheriting from `ActorBase` or one of its subclasses
2. Implement the required methods (`generate()`, `step()`, etc.)
3. Add appropriate configuration options

### Creating a New Learner

To create a new learner:

1. Determine whether it's preference-based (inherit from `DAPLearner`) or reward-based (inherit from `RLLearner`)
2. Implement the `learning_step()` method with your algorithm logic
3. Override `process_feedback_data()` if necessary
4. Add appropriate configuration options

### Implementing a Custom Oracle

To implement a custom oracle:

1. Inherit from `OracleBase`
2. Implement feedback methods (`evaluate()`, `compare()`, etc.)
3. Handle any external model integrations

### Developing a New Algorithm

To develop a new alignment algorithm:

1. Create appropriate loss functions
2. Implement the algorithm in a new Learner class
3. Create a matching Actor if needed
4. Add configuration options and documentation

Sources: System architecture diagrams

## Contribution Guidelines

When contributing to OAT, follow these guidelines to ensure your contributions can be integrated smoothly.

### Contribution Workflow

```mermaid
sequenceDiagram
    participant Developer
    participant Repository
    participant Maintainer
    
    Developer->>Developer: Fork repository
    Developer->>Developer: Create feature branch
    Developer->>Developer: Implement changes
    Developer->>Developer: Run make format
    Developer->>Developer: Run make checks
    Developer->>Developer: Run make test
    Developer->>Repository: Create pull request
    Repository->>Maintainer: Notify of PR
    Maintainer->>Repository: Review code
    
    alt PR Approved
        Maintainer->>Repository: Merge changes
        Repository->>Developer: Notify merge
    else Changes Requested
        Maintainer->>Repository: Request changes
        Repository->>Developer: Notify feedback
        Developer->>Developer: Address feedback
        Developer->>Repository: Update PR
    end
```

1. **Fork the Repository**: Create your own fork of the repository
2. **Create a Feature Branch**: Create a branch for your changes
3. **Make Changes**: Implement your feature or fix
4. **Follow Code Style**: Run `make format` to ensure proper formatting
5. **Run Tests**: Ensure all tests pass with `make test`
6. **Run Quality Checks**: Run `make checks` to verify linting and documentation
7. **Create a Pull Request**: Submit your changes for review
8. **Address Feedback**: Make any requested changes

### Code Standards

- Follow the Google Python Style Guide
- Use meaningful variable and function names
- Add docstrings to all public functions and classes
- Keep functions focused on a single responsibility
- Add tests for new functionality

Sources: [Makefile:9-31]()

## Documentation Standards

OAT uses Google-style docstrings. Always document:

- Function parameters and return values
- Class attributes and methods
- Module-level docstrings
- Complex algorithms

Example docstring format:

```python
def function_name(param1, param2):
    """Short description of function.
    
    Longer description explaining the function in detail.
    
    Args:
        param1: Description of first parameter.
        param2: Description of second parameter.
        
    Returns:
        Description of return value.
        
    Raises:
        ExceptionType: When and why this exception is raised.
    """
```

Documentation is checked with:

```bash
make check-docstyle
```

Sources: [Makefile:27-29]()

## Package Management

### Creating a Package

To create a distribution package:

```bash
make package
```

This will generate wheel files in the `dist/` directory.

### Publishing

To publish the package:

```bash
make publish
```

This will upload the package to PyPI.

Sources: [Makefile:38-42](), [oat/__about__.py:14-15]()

## Troubleshooting Common Issues

### Test Failures

- Ensure your environment has all dependencies installed
- Check for interference from other installed packages
- Try cleaning your environment with `make clean`

### Linting Issues

- Run `make format` to automatically fix many issues
- Address pylint warnings systematically

### Import Issues

- Check your Python path
- Ensure you've installed the package in development mode with `pip install -e .`

Sources: [Makefile:33-36]()

## Resources for Developers

- The [Architecture](#1.1) page provides details on system components
- The [Learning Algorithms](#2) page explains algorithm implementations
- The [Configuration](#7) page documents available configuration options