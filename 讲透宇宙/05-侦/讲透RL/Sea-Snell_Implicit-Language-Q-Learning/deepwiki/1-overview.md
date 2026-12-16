<!-- source: DeepWiki mcp.deepwiki.com · repo Sea-Snell/Implicit-Language-Q-Learning · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [src/visdial/load_objects.py](src/visdial/load_objects.py)

</details>



The Implicit Language Q Learning (ILQL) repository implements offline reinforcement learning algorithms for natural language generation. This system enables training language models to generate text based on reward signals without requiring additional online interaction. It serves as the official implementation of the paper "Offline RL for Natural Language Generation with Implicit Language Q Learning."

For detailed information about specific components, see the Core Concepts [Core Concepts](#1.1) and System Architecture [System Architecture](#1.2) pages. For implementation details of specific tasks, refer to the Task Environments [Task Environments](#2) page.

## System Purpose and Scope

ILQL focuses on solving the problem of aligning language models with human preferences through offline reinforcement learning. The system:

1. Provides implementations of several offline RL algorithms for text generation
2. Offers a framework for defining language-based environments and tasks
3. Includes tools for training, evaluation, and experimentation
4. Supports three main tasks: Wordle puzzle-solving, Visual Dialogue question generation, and Reddit comment generation with toxicity control

The codebase is designed with modularity in mind, making it possible to apply the same RL algorithms across different language tasks through consistent abstractions.

Sources: [README.md:1-9](), [README.md:75-81]()

## Core Architecture

```mermaid
graph TD
    subgraph "Core Framework"
        Language_Env["Language_Environment<br>(Abstract Interface)"]
        Observation["Language_Observation<br>(Abstract Interface)"]
        Policy["Policy<br>(Abstract Interface)"]
        RL_Dataset["RL_Dataset<br>(Abstract Interface)"]
        DataPoint["DataPoint<br>(Data Structure)"]
        TokenReward["TokenReward<br>(Interface)"]
    end
    
    subgraph "RL Algorithms"
        ILQL["ILQL<br>(Implicit Lang Q-Learning)"]
        BC["Behavior Cloning"]
        CQL["Conservative Q-Learning"]
        DT["Decision Transformer"]
        PSI["PSI-learning"]
        CHAI["CHAI"]
    end
    
    subgraph "Task Implementations"
        Wordle["WordleEnvironment"]
        VisDial["VDEnvironment"]
        Toxicity["ToxicityEnvironment"]
    end
    
    subgraph "Evaluation"
        interact["interact_environment()"]
        PolicyEval["Policy Evaluators"]
    end
    
    Language_Env --> Observation
    Observation --> DataPoint
    DataPoint --> RL_Dataset
    
    Language_Env <-- Interacts --> Policy
    
    RL_Dataset --> ILQL & BC & CQL & DT & PSI & CHAI
    ILQL & BC & CQL & DT & PSI & CHAI --> Policy
    
    Wordle & VisDial & Toxicity --> Language_Env
    
    Policy --> interact
    Language_Env --> interact
    interact --> PolicyEval
```

Sources: [README.md:95-109](), [README.md:75-81]()

## Data Flow

```mermaid
flowchart LR
    subgraph "Data Collection"
        RawData["Raw Data<br>(Task-specific)"]
        TaskObservation["Task-specific<br>Language_Observation"]
    end
    
    subgraph "Data Processing"
        DataPoint["DataPoint<br>- tokens<br>- rewards<br>- returns<br>- terminals"]
        ListDataset["List_RL_Dataset"]
        IterDataset["Iterable_RL_Dataset"]
    end
    
    subgraph "Training"
        Models["RL Models<br>(ILQL, BC, etc.)"]
        Checkpoint["Model Checkpoint"]
    end
    
    subgraph "Deployment"
        Policy["Policy"]
        Environment["Language_Environment"]
        Evaluator["Evaluator"]
    end
    
    RawData --> TaskObservation
    TaskObservation --> DataPoint
    DataPoint --> ListDataset & IterDataset
    ListDataset & IterDataset --> Models
    Models --> Checkpoint
    Checkpoint --> Policy
    Policy & Environment --> Evaluator
```

Sources: [README.md:95-109]()

## Core Abstractions

The ILQL system is built around several key abstractions that enable the application of RL algorithms to language generation tasks:

| Abstraction | Purpose | Implementation |
|-------------|---------|----------------|
| `Language_Environment` | Defines a task POMDP environment with a gym-like interface | Task-specific environments inherit from this |
| `Language_Observation` | Represents text observations from the environment | Task-specific observations implement this |
| `Policy` | Interface for models that can interact with environments | Each RL algorithm has a policy implementation |
| `RL_Dataset` | Provides data for training RL agents | Both list-based and iterable versions are available |
| `DataPoint` | Standardized format for input to all RL agents | Created from `Language_Observation` |
| `TokenReward` | Defines per-token rewards for fine-grained control | Usually set to constant zero in experiments |

These abstractions allow for creating new tasks that work with the existing RL algorithms through a consistent interface.

Sources: [README.md:95-109]()

## Supported Learning Algorithms

The system implements several offline reinforcement learning algorithms for text generation:

1. **Implicit Language Q Learning (ILQL)** - The primary algorithm, which learns a Q-function implicitly in the language model space
2. **Behavior Cloning (BC)** - A simple imitation learning baseline
3. **Conservative Q-Learning (CQL)** - A variant that adds a conservative term to the Q-learning objective
4. **Decision Transformer (DT)** - A sequence modeling approach to reinforcement learning
5. **PSI-learning** - A variant of Q-learning
6. **CHAI** - An algorithm for learning from human feedback

For detailed information about these algorithms, see the Learning Algorithms [Learning Algorithms](#3) page.

Sources: [README.md:3-5](), [README.md:52-73]()

## Task Environments

The repository includes implementations for three main task environments:

### Wordle

A text-based puzzle game where the agent must guess a hidden five-letter word with limited attempts. The environment provides feedback in the form of colored hints.

### Visual Dialogue

A task where the agent must ask questions about an image to gather information, with rewards based on the quality of the questions.

### Reddit Comments

A text generation task where the agent generates Reddit comments, with rewards based on avoiding toxicity or maximizing predicted upvotes.

Each task implements the core abstractions and provides task-specific datasets and evaluation tools.

Sources: [README.md:110-318](), [README.md:769-806](), [README.md:1009-1040]()

## Configuration System

The system uses Hydra for configuration management, allowing flexible experiment setup through YAML files:

```mermaid
flowchart TD
    subgraph "Configuration System"
        YAMLConfigs["YAML Config Files<br>- model/*.yaml<br>- task/*.yaml<br>- train_*.yaml<br>- eval_*.yaml"]
        HydraFramework["Hydra Framework"]
        ObjectRegistry["Object Registry<br>(@register decorator)"]
        LoadObjects["load_objects.py"]
    end
    
    subgraph "Object Instantiation"
        LoadItem["load_item() function"]
        SystemComponents["System Components<br>- Models<br>- Datasets<br>- Environments"]
    end
    
    YAMLConfigs --> HydraFramework
    HydraFramework --> ObjectRegistry
    ObjectRegistry --> LoadObjects
    LoadObjects --> LoadItem
    LoadItem --> SystemComponents
```

This configuration system enables defining experiments declaratively and swapping components without changing code.

Sources: [README.md:83-93](), [src/visdial/load_objects.py:1-79]()

## Getting Started

To use the repository:

1. Clone the repository and install dependencies:
```
pip install -r requirements.txt
export PYTHONPATH="$PWD/src/"
```

2. Download and unzip preprocessed data and model checkpoints from the provided Google Drive link

3. For specific tasks like Visual Dialogue, follow additional setup instructions in the README

4. Run experiments using scripts in the `scripts/` directory:
```
cd scripts/train/wordle/
python train_bc.py
```

5. For further customization, modify the YAML config files in the `config/` directory

Sources: [README.md:9-46](), [requirements.txt:1-11]()

---

