<!-- source: DeepWiki mcp.deepwiki.com · repo sail-sg/oat · page 1 Overview · fetched 2026-11-13 -->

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

