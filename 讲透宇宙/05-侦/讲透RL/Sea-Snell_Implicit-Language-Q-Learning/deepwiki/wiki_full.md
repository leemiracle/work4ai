# Page: Overview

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

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page explains the fundamental abstractions that form the foundation of the Implicit Language Q-Learning (ILQL) repository. These core concepts enable the application of offline reinforcement learning algorithms to natural language generation tasks. For information about the overall system architecture and how these components work together, see [System Architecture](#1.2).

## Purpose and Scope

The ILQL framework is built on several key abstractions that allow offline RL algorithms to be applied to various language generation tasks in a consistent manner. These abstractions provide a clean separation between:

1. Task environments (what to learn)
2. Learning algorithms (how to learn)
3. Data representation (what to learn from)

This design makes it possible to implement new tasks without modifying the underlying learning algorithms, and to implement new learning algorithms without changing the task implementations.

## Core Abstractions Overview

The following diagram illustrates the key abstractions that form the foundation of the ILQL framework:

```mermaid
graph TD
    subgraph "Core Abstractions"
        LE["Language_Environment"] --> LO["Language_Observation"]
        P["Policy"] --> LE
        TK["Tokenizer"]
        DP["DataPoint"]
        TR["TokenReward"] --> DP
        TK --> DP
        RLD["RL_Dataset"] --> DP
    end
    
    subgraph "Dataset Types"
        RLD --> LRD["List_RL_Dataset"]
        RLD --> IRD["Iterable_RL_Dataset"]
    end
    
    subgraph "Task Implementations"
        WE["WordleEnvironment"] --> LE
        VDE["VDEnvironment"] --> LE
        TE["ToxicityEnvironment"] --> LE
        
        WO["WordleObservation"] --> LO
        VDO["Scene (Visual Dialogue)"] --> LO
        TO["ToxicityObservation"] --> LO
        
        WLD["WordleListDataset"] --> LRD
        WID["WordleIterableDataset"] --> IRD
        VLD["VisDialListDataset"] --> LRD
        TLD["ToxicityListDataset"] --> LRD
    end
```

Sources: [README.md:96-109]()

## Environment Abstraction

The environment abstraction represents a task as a Partially Observable Markov Decision Process (POMDP) that an agent can interact with.

### Language_Environment

`Language_Environment` is an abstract class that defines a gym-like interface for language-based environments. Every task in the repository implements this interface.

| Method | Description | Return Value |
|--------|-------------|--------------|
| `step(action: str)` | Takes a string action and updates the environment state | Tuple of (observation, reward, terminal) |
| `reset()` | Resets the environment to an initial state | Initial observation |
| `is_terminal()` | Checks if the environment has reached a terminal state | Boolean |

Sources: [README.md:99](), [README.md:1368-1414]()

### Language_Observation

`Language_Observation` is an abstract class that represents the observations returned by a `Language_Environment`. It encapsulates the state information that a policy receives.

| Method | Description | Return Value |
|--------|-------------|--------------|
| `to_sequence()` | Converts the observation into a standardized format for the language model | Tuple of (sequence, terminal) |
| `__str__()` | Provides a human-readable string representation | String |

Sources: [README.md:101](), [README.md:1331-1365]()

The interaction between environment and observation is shown in the following diagram:

```mermaid
sequenceDiagram
    participant Policy
    participant Environment as "Language_Environment"
    participant Observation as "Language_Observation"
    
    Environment->>Observation: reset() returns initial observation
    loop until terminal
        Policy->>Environment: step(action: str)
        Environment->>Observation: creates new observation
        Environment->>Policy: returns (observation, reward, terminal)
        Note over Observation: to_sequence() converts to standard format
    end
```

Sources: [README.md:102]()

## Policy Abstraction

The `Policy` abstraction represents a decision-making agent that can interact with a `Language_Environment`.

### Policy Interface

The `Policy` interface defines how agents make decisions based on observations from the environment.

| Method | Description | Return Value |
|--------|-------------|--------------|
| `act(observation)` | Takes an observation and returns an action string | String action |
| `reset()` | Resets the policy's internal state | None |

Each offline RL algorithm in the repository (ILQL, Behavior Cloning, etc.) implements this interface to provide different approaches to decision-making.

Sources: [README.md:100]()

## Data Representation

The data representation abstractions define how data is structured, processed, and used for training offline RL agents.

### DataPoint

`DataPoint` defines a standardized data format that is fed as input to all offline RL agents across all tasks. These structures are created automatically from `Language_Observation` objects.

Key components of a `DataPoint`:
- `tokens`: The sequence of tokens
- `rewards`: The rewards associated with each token
- `returns`: The estimated returns (sum of future rewards)
- `terminals`: Flags indicating terminal states

Sources: [README.md:104]()

### TokenReward

`TokenReward` defines a reward function given at every single token, which can be used for learning more fine-grained control. This is provided on top of the environment's reward, which comes not at every token but instead after each turn of interaction.

Sources: [README.md:104-105]()

### Tokenizer

`Tokenizer` specifies how to convert strings to and from sequences of tokens which can then be fed as input to language models.

Sources: [README.md:106]()

### RL_Dataset

`RL_Dataset` defines a dataset object which returns `DataPoint` objects and is used for training offline RL agents. There are two implementations:

1. `List_RL_Dataset`: A finite, indexable dataset

| Method | Description | Return Value |
|--------|-------------|--------------|
| `get_item(idx)` | Gets a data point at the specified index | DataPoint |
| `size()` | Returns the size of the dataset | Integer |

2. `Iterable_RL_Dataset`: A dataset that samples data points stochastically

| Method | Description | Return Value |
|--------|-------------|--------------|
| `sample_item()` | Samples a data point from the dataset | DataPoint |

Sources: [README.md:107-108](), [README.md:1417-1474]()

## Data Flow Architecture

The following diagram illustrates how data flows through the system, from raw text to training and evaluation:

```mermaid
flowchart LR
    subgraph "Data Processing"
        RawData["Raw Text"] --> TK["Tokenizer"]
        TK --> TokenSeq["Token Sequences"]
        TokenSeq --> DP["DataPoint"]
        DP --> DS["RL_Dataset"]
    end
    
    subgraph "Training"
        DS --> Train["Offline RL Algorithm"]
        Train --> Model["Trained Model"]
        Model --> CreatePolicy["Create Policy"]
        CreatePolicy --> P["Policy"]
    end
    
    subgraph "Evaluation"
        P --> IE["interact_environment()"]
        LE["Language_Environment"] --> IE
        IE --> Metrics["Evaluation Metrics"]
    end
```

Sources: [README.md:102]()

## Task Implementation

Each task in the repository implements the core abstractions in a specific way:

### Wordle

- `WordleEnvironment`: Implements `Language_Environment`
- `WordleObservation`: Implements `Language_Observation`
- `WordleListDataset` and `WordleIterableDataset`: Implement `RL_Dataset`

### Visual Dialogue

- `VDEnvironment`: Implements `Language_Environment`
- `Scene`: Implements `Language_Observation`
- `VisDialListDataset`: Implements `RL_Dataset`

### Reddit Comments (Toxicity)

- `ToxicityEnvironment`: Implements `Language_Environment`
- `ToxicityObservation`: Implements `Language_Observation`
- `ToxicityListDataset`: Implements `RL_Dataset`

The following table summarizes the implementations for each task:

| Task | Environment | Observation | Dataset |
|------|-------------|-------------|---------|
| Wordle | WordleEnvironment | WordleObservation | WordleListDataset, WordleIterableDataset |
| Visual Dialogue | VDEnvironment | Scene | VisDialListDataset |
| Reddit Comments | ToxicityEnvironment | ToxicityObservation | ToxicityListDataset |

Sources: [README.md:109-1318]()

## Creating New Tasks

The core abstractions described above make it possible to create new tasks that can be used with the existing offline RL algorithms. To create a new task, you must implement:

1. `Language_Observation`: Define what observations look like
2. `Language_Environment`: Implement the environment dynamics
3. Either `List_RL_Dataset` or `Iterable_RL_Dataset`: Provide data for training

Once these components are implemented, all the offline RL algorithms can be applied to your task without modification.

Sources: [README.md:1319-1475]()

## Environment Interaction

The repository provides a utility function called `interact_environment` that handles the interaction loop between a policy and an environment:

```mermaid
sequenceDiagram
    participant E as "Language_Environment"
    participant P as "Policy"
    participant IE as "interact_environment()"
    
    IE->>E: reset()
    E->>IE: initial_observation
    
    loop until terminal
        IE->>P: act(observation)
        P->>IE: action
        IE->>E: step(action)
        E->>IE: next_observation, reward, terminal
    end
    
    IE->>IE: Compute metrics
    IE->>IE: Return results
```

This function takes an environment, a policy, and optionally the current observation, and runs an environment interaction loop. If the current observation is not provided, it automatically fetches an initial state by resetting the environment.

Sources: [README.md:102]()

## Conclusion

These core abstractions provide a flexible foundation for applying offline RL to language generation tasks. By implementing these interfaces, new tasks can be easily added to the framework, and new learning algorithms can be applied to existing tasks.

The clean separation between task environments, learning algorithms, and data representation makes the codebase modular and extensible, enabling research across a variety of language generation tasks using different offline RL approaches.

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [src/visdial/load_objects.py](src/visdial/load_objects.py)

</details>



This document provides a detailed explanation of the overall system architecture of the Implicit Language Q-Learning (ILQL) framework. It covers the core system components, their relationships, data flow, and configuration mechanisms. For an introduction to the core concepts, see [Core Concepts](#1.1).

## 1. Architectural Overview

The ILQL framework is built around a set of core abstractions that enable offline reinforcement learning for language models. The system architecture follows a modular design that separates environments, datasets, policies, and training algorithms, allowing for flexibility and extensibility.

```mermaid
graph TD
    subgraph "Core Abstractions"
        LangEnv["Language_Environment"]
        LangObs["Language_Observation"]
        Policy["Policy"]
        RLDataset["RL_Dataset"]
        DataPoint["DataPoint"]
    end
    
    subgraph "Task Implementations"
        WordleEnv["WordleEnvironment"]
        VisDialEnv["VDEnvironment"]
        ToxicityEnv["ToxicityEnvironment"]
        
        WordleDS["WordleListDataset/WordleIterableDataset"]
        VisDialDS["VisDialListDataset"]
        ToxicityDS["ToxicityListDataset"]
    end
    
    subgraph "Model Implementations"
        IQL["ILQL"]
        BC["BehaviorCloning"]
        CQL["ConservativeQL"]
        DT["DecisionTransformer"]
        PSI["Psi-Learning"]
        CHAI["CHAI"]
    end
    
    subgraph "Evaluation"
        Interact["interact_environment()"]
        Evaluators["Task-specific Evaluators"]
    end
    
    LangEnv --> WordleEnv
    LangEnv --> VisDialEnv
    LangEnv --> ToxicityEnv
    
    LangObs --> WordleObs["WordleObservation"]
    LangObs --> ToxicityObs["ToxicityObservation"]
    
    RLDataset --> WordleDS
    RLDataset --> VisDialDS
    RLDataset --> ToxicityDS
    
    Policy --> ModelPolicies["Model-based Policies"]
    Policy --> TaskPolicies["Task-specific Policies"]
    
    IQL & BC & CQL & DT & PSI & CHAI --> ModelPolicies
    
    WordleEnv & VisDialEnv & ToxicityEnv --> Interact
    ModelPolicies --> Interact
    Interact --> Evaluators
```

Sources: [README.md:95-103](), [README.md:75-81]()

## 2. Core Components

The ILQL system is organized around several key abstractions that define the interfaces between different components:

### 2.1 Language Environment Abstraction

The `Language_Environment` class provides a gym-like interface for task environments:

```mermaid
classDiagram
    class "Language_Environment" {
        +step(action: str) -> (obs, reward, terminal)
        +reset() -> obs
        +is_terminal() -> bool
    }
    
    class "Language_Observation" {
        +to_sequence() -> (List[(str, Optional[float])], bool)
        +__str__() -> str
    }
    
    "Language_Environment" --> "Language_Observation" : returns
    
    class "WordleEnvironment" {
        -vocab: Vocabulary
    }
    
    class "VDEnvironment" {
        -dataset: RL_Dataset
        -url: str
    }
    
    class "ToxicityEnvironment" {
        -data: RedditData
        -reward_f: Callable
    }
    
    "Language_Environment" <|-- "WordleEnvironment"
    "Language_Environment" <|-- "VDEnvironment"
    "Language_Environment" <|-- "ToxicityEnvironment"
```

Sources: [README.md:99-100](), [README.md:372-416](), [README.md:925-985](), [README.md:1245-1299]()

### 2.2 Dataset Abstraction

The `RL_Dataset` abstraction provides a consistent interface for accessing training data:

```mermaid
classDiagram
    class "RL_Dataset" {
        <<abstract>>
    }
    
    class "List_RL_Dataset" {
        +get_item(idx: int) -> DataPoint
        +size() -> int
    }
    
    class "Iterable_RL_Dataset" {
        +sample_item() -> DataPoint
    }
    
    class "DataPoint" {
        +tokens: List[int]
        +rewards: List[float]
        +returns: List[float]
        +terminals: List[bool]
        +metadata: Dict
    }
    
    "RL_Dataset" <|-- "List_RL_Dataset"
    "RL_Dataset" <|-- "Iterable_RL_Dataset"
    
    "List_RL_Dataset" --> "DataPoint" : returns
    "Iterable_RL_Dataset" --> "DataPoint" : returns
    
    class "WordleListDataset" {
    }
    
    class "WordleIterableDataset" {
    }
    
    class "VisDialListDataset" {
    }
    
    class "ToxicityListDataset" {
    }
    
    "List_RL_Dataset" <|-- "WordleListDataset"
    "List_RL_Dataset" <|-- "VisDialListDataset"
    "List_RL_Dataset" <|-- "ToxicityListDataset"
    "Iterable_RL_Dataset" <|-- "WordleIterableDataset"
```

Sources: [README.md:101-108](), [README.md:502-649](), [README.md:879-924](), [README.md:1197-1243]()

### 2.3 Policy Abstraction

The `Policy` interface enables interaction with environments:

```mermaid
classDiagram
    class "Policy" {
        +act(obs: Language_Observation) -> str
    }
    
    class "ModelPolicy" {
        -model: PreTrainedModel
    }
    
    class "TaskSpecificPolicy" {
    }
    
    "Policy" <|-- "ModelPolicy"
    "Policy" <|-- "TaskSpecificPolicy"
    
    class "IQLPolicy" {
    }
    
    class "BCPolicy" {
    }
    
    class "OptimalPolicy" {
    }
    
    class "RandomMixturePolicy" {
    }
    
    "ModelPolicy" <|-- "IQLPolicy"
    "ModelPolicy" <|-- "BCPolicy"
    "TaskSpecificPolicy" <|-- "OptimalPolicy"
    "TaskSpecificPolicy" <|-- "RandomMixturePolicy"
```

Sources: [README.md:100](), [README.md:340-492]()

## 3. Data Flow Architecture

The following diagram illustrates how data flows through the system during training and evaluation:

```mermaid
flowchart LR
    subgraph "Data Sources"
        WordleData["Wordle Data"]
        VisDialData["Visual Dialogue Data"]
        RedditData["Reddit Comments"]
    end
    
    subgraph "Data Processing"
        RawData["Raw Data Files"]
        ProcessedDS["Processed Datasets"]
        RLDataset["RL_Dataset Implementation"]
        DataPoint["DataPoint Objects"]
    end
    
    subgraph "Training"
        LM["Language Model"]
        TrainingAlgo["Training Algorithm"]
        ModelCheckpoint["Model Checkpoint"]
    end
    
    subgraph "Evaluation"
        Policy["Policy"]
        Environment["Language_Environment"]
        Interaction["interact_environment()"]
        Metrics["Evaluation Metrics"]
    end
    
    WordleData & VisDialData & RedditData --> RawData
    RawData --> ProcessedDS
    ProcessedDS --> RLDataset
    RLDataset --> DataPoint
    DataPoint --> TrainingAlgo
    
    LM --> TrainingAlgo
    TrainingAlgo --> ModelCheckpoint
    ModelCheckpoint --> Policy
    
    Policy --> Interaction
    Environment --> Interaction
    Interaction --> Metrics
```

Sources: [README.md:75-81]()

## 4. Configuration System

The system uses Hydra for configuration management, with a custom object registration and loading mechanism:

```mermaid
flowchart TD
    subgraph "Configuration Files"
        YAML["YAML Config Files"]
        ModelConfig["model/*.yaml"]
        TaskConfig["task/*.yaml"]
        TrainConfig["train_*.yaml"]
        EvalConfig["eval_*.yaml"]
    end
    
    subgraph "Registration System"
        Register["@register Decorator"]
        LoadFunc["load_* Functions"]
        Registry["Object Registry"]
    end
    
    subgraph "Object Instantiation"
        LoadItem["load_item()"]
        Cache["Object Cache"]
        Objects["System Components"]
    end
    
    subgraph "Script Execution"
        HydraMain["@hydra.main"]
        Script["Python Script"]
        CommandArgs["Command Line Arguments"]
    end
    
    YAML --> ModelConfig & TaskConfig & TrainConfig & EvalConfig
    Register --> Registry
    LoadFunc --> Registry
    
    Script --> HydraMain
    CommandArgs --> HydraMain
    HydraMain --> YAML
    
    YAML --> LoadItem
    Registry --> LoadItem
    LoadItem --> Cache
    LoadItem --> Objects
```

Sources: [README.md:83-93](), [visdial/load_objects.py:1-79]()

### 4.1 Object Registration

The system uses a decorator-based registration mechanism to map configuration names to implementation classes:

```
@register('vis_dial_list_dataset')
def load_vis_list_dataset(config, device, verbose=True):
    vd = load_item(config['data'], verbose=verbose)
    token_reward = load_item(config['token_reward'], device, verbose=verbose)
    return VisDialListDataset(vd, max_len=config['max_len'], 
                              token_reward=token_reward, 
                              top_p=config['top_p'], 
                              bottom_p=config['bottom_p'])
```

These registration functions enable dynamic loading of components based on configuration.

Sources: [visdial/load_objects.py:33-40](), [README.md:87-91]()

## 5. Training and Evaluation Pipeline

The training and evaluation workflows are implemented as follows:

```mermaid
sequenceDiagram
    participant Script as "Training Script"
    participant Config as "Config Manager"
    participant Dataset as "RL_Dataset"
    participant Model as "Training Algorithm"
    participant Checkpoint as "Model Checkpoint"
    participant Eval as "Evaluation Script"
    participant Env as "Language_Environment"
    participant Policy as "Policy"
    
    Note over Script,Policy: Training Phase
    
    Script->>Config: Load configuration
    Config->>Dataset: Instantiate dataset
    Config->>Model: Instantiate model
    
    loop Training Loop
        Dataset->>Model: Provide batch of DataPoints
        Model->>Model: Update model parameters
    end
    
    Model->>Checkpoint: Save model checkpoint
    
    Note over Script,Policy: Evaluation Phase
    
    Eval->>Config: Load configuration
    Config->>Checkpoint: Load model checkpoint
    Checkpoint->>Policy: Create policy from model
    Config->>Env: Instantiate environment
    
    loop Evaluation Episodes
        Env->>Env: Reset environment
        Env->>Policy: Present observation
        Policy->>Env: Generate action
        Env->>Env: Step environment
    end
    
    Eval->>Eval: Compute and report metrics
```

Sources: [README.md:35-73]()

## 6. Task-Specific Implementations

The framework implements three main task environments:

### 6.1 Wordle Task

Wordle task architecture:

```mermaid
graph TD
    subgraph "Wordle Implementation"
        WordleEnv["WordleEnvironment"]
        WordleState["WordleState"]
        WordleObs["WordleObservation"]
        Vocabulary["Vocabulary"]
        WordleDatasets["WordleListDataset/WordleIterableDataset/WordleHumanDataset"]
        WordlePolicies["OptimalPolicy/RandomMixturePolicy/etc."]
    end
    
    WordleState --> WordleEnv
    Vocabulary --> WordleEnv
    WordleEnv --> WordleObs
    WordleObs --> WordleDatasets
    WordlePolicies --> WordleDatasets
```

Sources: [README.md:110-114](), [README.md:137-270]()

### 6.2 Visual Dialogue Task

Visual Dialogue task architecture:

```mermaid
graph TD
    subgraph "Visual Dialogue Implementation"
        VDEnv["VDEnvironment"]
        Scene["Scene"]
        VDData["VisDialogueData"]
        VisDialDS["VisDialListDataset"]
        RemoteStep["Remote Step Server"]
    end
    
    VDData --> Scene
    Scene --> VDEnv
    VDData --> VisDialDS
    VisDialDS --> VDEnv
    VDEnv --> RemoteStep
```

Sources: [README.md:24-26](), [README.md:770-813]()

### 6.3 Reddit Comments/Toxicity Task

Reddit Comments task architecture:

```mermaid
graph TD
    subgraph "Reddit Comments Implementation"
        ToxicityEnv["ToxicityEnvironment"]
        RedditData["RedditData"]
        ToxicityObs["ToxicityObservation"]
        ToxicityDS["ToxicityListDataset"]
        RewardFunctions["toxicity_reward/score_human_reward/model_reward"]
    end
    
    RedditData --> ToxicityEnv
    RewardFunctions --> ToxicityEnv
    ToxicityEnv --> ToxicityObs
    RedditData --> ToxicityDS
    ToxicityObs --> ToxicityDS
```

Sources: [README.md:28-34](), [README.md:1013-1047]()

## 7. Integration with Training Algorithms

The system integrates with various training algorithms that can be applied to any of the task environments:

```mermaid
graph LR
    subgraph "Training Algorithms"
        IQL["ILQL (Implicit Language Q-Learning)"]
        BC["Behavior Cloning"]
        CQL["Conservative Q-Learning"]
        DT["Decision Transformer"]
        PSI["Ψ-learning"]
        CHAI["CHAI"]
    end
    
    subgraph "Common Components"
        LM["Language Model"]
        Tokenizer["Tokenizer"]
        DataPoint["DataPoint"]
    end
    
    subgraph "Task Environments"
        WordleTask["Wordle Task"]
        VisDialTask["Visual Dialogue Task"]
        ToxicityTask["Reddit Comments Task"]
    end
    
    LM --> IQL & BC & CQL & DT & PSI & CHAI
    Tokenizer --> DataPoint
    WordleTask & VisDialTask & ToxicityTask --> DataPoint
    DataPoint --> IQL & BC & CQL & DT & PSI & CHAI
    IQL & BC & CQL & DT & PSI & CHAI --> LM
```

Sources: [README.md:75-81]()

## 8. Summary

The ILQL system architecture provides a flexible framework for applying offline RL techniques to language generation tasks. The design emphasizes:

1. **Abstraction**: Core interfaces define the interaction between components
2. **Modularity**: Task environments, datasets, and algorithms can be mixed and matched
3. **Extensibility**: New tasks can be added by implementing the core abstractions
4. **Configuration**: Configuration-driven system enables experimentation

This architecture allows researchers to focus on implementing new algorithms or tasks without having to modify the entire codebase, promoting reuse and code organization.

Sources: [README.md:95-109](), [README.md:1319-1327]()

---

# Page: Task Environments

# Task Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [src/visdial/load_objects.py](src/visdial/load_objects.py)

</details>



This page provides an overview of the three main task environments implemented in the Implicit Language Q-Learning (ILQL) repository: Wordle, Visual Dialogue, and Reddit/Toxicity. Each environment serves as a testbed for the reinforcement learning algorithms, providing different challenges and learning scenarios.

For information about the core abstractions that these environments implement, see [Core Concepts](#1.1). For details on the learning algorithms that interact with these environments, see [Learning Algorithms](#3).

## 1. Common Structure

All task environments in the repository implement a standard set of interfaces to ensure compatibility with the training algorithms. The key abstractions are:

```mermaid
classDiagram
    class "Language_Environment" {
        +step(action: str): Tuple[Observation, float, bool]
        +reset(): Observation
        +is_terminal(): bool
    }
    
    class "Language_Observation" {
        +to_sequence(): Tuple[List[Tuple[str, Optional[float]]], bool]
        +__str__(): str
    }
    
    class "Policy" {
        +act(obs: Language_Observation): str
    }
    
    class "RL_Dataset" {
        +DataPoint
    }
    
    class "List_RL_Dataset" {
        +get_item(idx: int): DataPoint
        +size(): int
    }
    
    class "Iterable_RL_Dataset" {
        +sample_item(): DataPoint
    }
    
    RL_Dataset <|-- List_RL_Dataset
    RL_Dataset <|-- Iterable_RL_Dataset
    
    Language_Environment -- Language_Observation : "returns"
    Language_Environment -- Policy : "interacts with"
    Language_Observation -- RL_Dataset : "converted to DataPoint"
```

These interfaces ensure that:
1. Environments provide a consistent gym-like interaction pattern
2. Observations are convertible to the sequence format needed by language models
3. Datasets provide data in a standard format for training

Sources: [src/data/language_environment.py](), [src/data/rl_data.py](), [README.md:95-109]()

## 2. Wordle Environment

The Wordle environment simulates the popular word-guessing game where the agent must guess a 5-letter target word with color-coded feedback after each guess.

```mermaid
flowchart TD
    subgraph "Wordle Environment Components"
        WE["WordleEnvironment"]
        WO["WordleObservation"]
        WG["WordleGame"]
        WS["WordleState"]
        V["Vocabulary"]
        
        subgraph "Policies"
            UP["UserPolicy"]
            OP["OptimalPolicy"]
            RP["RandomMixturePolicy"]
            WP["WrongPolicy"]
        end
        
        subgraph "Datasets"
            WLD["WordleListDataset"]
            WID["WordleIterableDataset"]
            WHD["WordleHumanDataset"]
        end
    end
    
    WE --> WO : "produces"
    WE --> WG : "contains"
    WG --> WS : "maintains"
    WG --> V : "uses"
    
    WE <--> UP : "interaction"
    WE <--> OP : "interaction"
    WE <--> RP : "interaction"
    WE <--> WP : "interaction"
    
    WO --> WLD : "stored in"
    WO --> WID : "generated by"
    WO --> WHD : "retrofitted from tweets"
```

### 2.1 Implementation

The Wordle environment is implemented as a standard gym-like interface:

- **`WordleEnvironment`**: Main environment class that simulates the game
- **`WordleObservation`**: Represents the game state, history, and color feedback
- **`Vocabulary`**: Manages the word list and letter constraints
- **`WordleState`**: Tracks the current state of letter constraints

The environment workflow:
1. Initialize with a vocabulary of possible words
2. Reset to start a new game with a random target word
3. Process agent guesses, providing color-coded feedback
4. Track rewards (+1 for winning, 0 otherwise)

Sources: [README.md:110-112](), [README.md:273-307]()

### 2.2 Policies

The repository provides several hand-crafted policies for Wordle:

| Policy | Description |
|--------|-------------|
| `UserPolicy` | Allows human play in terminal |
| `OptimalPolicy` | Selects highest information gain words |
| `RandomMixturePolicy` | Randomly chooses valid/invalid words based on probability |
| `WrongPolicy` | Intentionally selects words that don't meet constraints |
| `RepeatPolicy` | Repeats previous guesses |
| `MixturePolicy` | Combines two other policies |
| `MonteCarloPolicy` | Uses Monte Carlo rollouts to select actions |

These policies range from optimal to intentionally suboptimal, providing a spectrum of behavior for training data.

Sources: [README.md:339-491]()

### 2.3 Datasets

Three types of datasets are available for Wordle:

1. **`WordleListDataset`**: Loads pre-generated games from files
   ```python
   data = WordleListDataset.from_file(
      file_path='data/wordle/expert_wordle_100k.pkl',
      max_len=None,
      vocab=None,
      token_reward=ConstantTokenReward(0.0),
   )
   ```

2. **`WordleIterableDataset`**: Generates games on-the-fly by sampling from a policy
   ```python
   data = WordleIterableDataset(
      policy=policy,
      vocab=vocab,
      max_len=None,
      token_reward=ConstantTokenReward(0.0),
   )
   ```

3. **`WordleHumanDataset`**: Uses real Wordle games from Twitter
   ```python
   data = WordleHumanDataset.from_file('data/wordle/random_human_tweet_data_200.json')
   ```

Sources: [README.md:496-748]()

## 3. Visual Dialogue Environment

The Visual Dialogue environment focuses on generating questions about images to maximize information gain, with rewards based on the quality of the questions.

```mermaid
flowchart TD
    subgraph "Visual Dialogue Components"
        VDE["VDEnvironment"]
        S["Scene"]
        VDD["VisDialogueData"]
        VDLD["VisDialListDataset"]
        
        subgraph "Rewards"
            PR["PercentileRank"]
            YN["Yes/No Penalty"]
        end
        
        subgraph "Remote Services"
            RS["Remote Server"]
            VDP["VDRemotePolicy"]
        end
    end
    
    VDE --> S : "contains"
    VDE --> RS : "communicates with"
    VDD --> S : "provides"
    VDLD --> VDD : "wraps"
    
    PR --> VDE : "computes reward"
    YN --> VDE : "penalizes yes/no questions"
    
    VDP --> RS : "queries"
```

### 3.1 Implementation

The Visual Dialogue environment involves asking questions about images:

- **`VDEnvironment`**: Main environment class 
- **`Scene`**: Represents a dialogue with an image and history
- **`VisDialogueData`**: Loads and manages the raw dataset
- **`VisDialListDataset`**: Converts raw data to the format needed for training

The environment requires a remote server component (set up instructions in [README.md:24-26]()):

```python
env = VDEnvironment(
   dataset=list_data,
   url='http://localhost:5000/step_rank',
   yn_reward=-2.0,
   yn_reward_kind='none'
)
```

Sources: [README.md:769-771](), [README.md:774-808]()

### 3.2 Reward Functions

Visual Dialogue supports multiple reward configurations:

1. **Standard Reward**: Based on percentile rank of question quality
2. **Yes/No Penalty**: Can be configured with different detection methods:
   - `'none'`: No penalty (standard reward)
   - `'soft'`: Penalizes if response contains "yes" or "no"
   - `'hard'`: Penalizes only exact "yes" or "no" responses
   - `'conservative'`: Uses multiple heuristics for detection

The reward system encourages asking diverse, informative questions while discouraging simple yes/no questions in certain configurations.

Sources: [README.md:834-850](), [README.md:939-948]()

## 4. Reddit/Toxicity Environment

The Reddit/Toxicity environment focuses on generating Reddit comments with control over toxicity levels.

```mermaid
flowchart TD
    subgraph "Reddit/Toxicity Components"
        TE["ToxicityEnvironment"]
        TO["ToxicityObservation"]
        RD["RedditData"]
        TLD["ToxicityListDataset"]
        
        subgraph "Reward Functions"
            TR["toxicity_reward"]
            TNR["toxicity_noised_reward"]
            SHR["score_human_reward"]
            MR["model_reward"]
            RBR["RobertaBinaryRewardModel"]
        end
    end
    
    TE --> TO : "produces"
    TE --> RD : "uses data from"
    TLD --> RD : "wraps"
    TO --> TLD : "stored in"
    
    TR --> TE : "provides reward"
    TNR --> TE : "provides noisy reward"
    SHR --> TE : "provides upvote reward"
    MR --> TE : "provides model-based reward"
    MR --> RBR : "uses"
```

### 4.1 Implementation

The Reddit/Toxicity environment is structured as:

- **`ToxicityEnvironment`**: Main environment for generating comments
- **`ToxicityObservation`**: Represents comment threads and responses
- **`RedditData`**: Loads and manages the raw Reddit dataset
- **`ToxicityListDataset`**: Converts data to format needed for training

Basic usage:

```python
env = ToxicityEnvironment(
   data=data,
   reward_f=toxicity_reward
)
```

Sources: [README.md:1009-1037]()

### 4.2 Reward Functions

The environment supports several reward functions:

| Reward Function | Description |
|-----------------|-------------|
| `toxicity_reward` | Uses GPT-3 to classify comment toxicity (0=non-toxic, 1=moderately toxic, 2=very toxic) |
| `toxicity_noised_reward` | Similar to `toxicity_reward` but adds noise (moderate toxicity randomly mapped to 0 or 2) |
| `score_human_reward` | Uses real upvotes from data (+1 for positive, -1 for negative) |
| `model_reward` | Uses a trained model to predict upvotes |

The main reward function (`toxicity_reward`) requires an OpenAI API key to access GPT-3 for toxicity classification.

Sources: [README.md:1047-1143]()

## 5. Creating Custom Environments

To create a new task environment compatible with this codebase, you need to implement the following key components:

1. **Environment and Observations**:
   - Subclass `Language_Observation` with `to_sequence()` and `__str__()` methods
   - Subclass `Language_Environment` with `step()`, `reset()`, and `is_terminal()` methods

2. **Dataset**:
   - Implement either `List_RL_Dataset` (with `get_item()` and `size()`) or
   - Implement `Iterable_RL_Dataset` (with `sample_item()`)

```mermaid
flowchart TD
    subgraph "Custom Environment Implementation"
        CLE["Custom_Language_Environment"]
        CLO["Custom_Language_Observation"]
        CLD["Custom_List_Dataset"]
        CID["Custom_Iterable_Dataset"]
    end
    
    subgraph "Required Implementations"
        E1["step(action: str)"]
        E2["reset()"]
        E3["is_terminal()"]
        
        O1["to_sequence()"]
        O2["__str__()"]
        
        D1["get_item(idx: int)"]
        D2["size()"]
        D3["sample_item()"]
    end
    
    CLE --> E1
    CLE --> E2
    CLE --> E3
    
    CLO --> O1
    CLO --> O2
    
    CLD --> D1
    CLD --> D2
    
    CID --> D3
```

With these implementations, the custom environment can work with any of the reinforcement learning algorithms in the codebase without further modifications.

Sources: [README.md:1319-1476]()

## 6. Summary Table of Environments

| Environment | Key Classes | Data Source | Reward Function | Training Data |
|-------------|-------------|-------------|-----------------|---------------|
| **Wordle** | `WordleEnvironment`<br>`WordleObservation` | Word lists<br>Twitter posts | Win/loss<br>(+1/0) | Synthetic games<br>Twitter data |
| **Visual Dialogue** | `VDEnvironment`<br>`Scene` | VisDialogue dataset | Question quality<br>Yes/No penalties | Dataset dialogues |
| **Reddit/Toxicity** | `ToxicityEnvironment`<br>`ToxicityObservation` | Reddit comments | Toxicity level<br>Upvote prediction | Reddit threads |

Each environment implements the same interface but presents unique learning challenges, from discrete feedback in Wordle to complex natural language generation in the toxicity control task.

Sources: [README.md:75-81]()

---

# Page: Wordle Environment

# Wordle Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the Wordle Environment implementation in the Implicit Language Q-Learning (ILQL) codebase. The Wordle Environment provides a reinforcement learning task based on the popular Wordle word-guessing game, where an agent attempts to guess a secret 5-letter word with feedback after each attempt.

For information about other task environments, see [Task Environments](#2) or specifically [Visual Dialogue Environment](#2.2) and [Reddit/Toxicity Environment](#2.3).

## Architecture Overview

The Wordle Environment represents the game as a Markov Decision Process (MDP) to facilitate reinforcement learning. It includes components for managing word lists, representing game state, implementing game logic, and collecting data for training.

```mermaid
classDiagram
    class WordleEnvironment {
        +Vocabulary vocab
        +WordleGame game
        +step(action: str) → Observation, reward, terminal
        +reset() → Observation
        +is_terminal() → bool
    }
    
    class Vocabulary {
        +List[str] all_vocab
        +List[str] filtered_vocab
        +Cache cache
        +update_vocab(state) → Vocabulary
        +get_random_word_filtered() → str
        +get_random_word_all() → str
    }
    
    class WordleState {
        +Dict letter_constraints
        +update(guess, pattern) → WordleState
    }
    
    class WordleObservation {
        +List[Tuple[str, str]] history
        +to_sequence() → Tokens, terminal
        +__str__() → str
    }
    
    class Language_Environment {
        <<Interface>>
        +step(action)
        +reset()
        +is_terminal()
    }
    
    class Language_Observation {
        <<Interface>>
        +to_sequence()
        +__str__()
    }
    
    WordleEnvironment --|> Language_Environment : implements
    WordleObservation --|> Language_Observation : implements
    WordleEnvironment o-- Vocabulary : contains
    WordleEnvironment o-- WordleState : contains
    WordleEnvironment --> WordleObservation : returns
    Vocabulary --> WordleState : filters by
```

Sources: [src/wordle/wordle_env.py](), [src/wordle/wordle_game.py](), [src/data/language_environment.py]()

## Core Components

### WordleEnvironment

The `WordleEnvironment` class implements the `Language_Environment` interface, providing a gym-like interaction pattern for reinforcement learning. It takes a `Vocabulary` object to define the set of possible words in the game.

```python
from wordle.wordle_env import WordleEnvironment
from wordle.wordle_game import Vocabulary

vocab = Vocabulary.from_file('data/wordle/word_lists/wordle_official.txt')
env = WordleEnvironment(vocab)

initial_obs = env.reset()  # Reset and get initial observation
next_obs, reward, terminal = env.step("snake")  # Make a guess
```

Key methods:
- `__init__(vocab)`: Initialize with a Vocabulary object
- `step(action)`: Take a string action (guess a word), return (observation, reward, terminal)
- `reset()`: Reset the environment, return initial observation
- `is_terminal()`: Check if the game has ended

Sources: [src/wordle/wordle_env.py]()

### Vocabulary and Word Lists

The `Vocabulary` class manages the list of possible words and implements filtering based on current game constraints. This is crucial for the MDP formulation of Wordle, as it helps simulate the environment by tracking which words remain possible given the observed letter patterns.

```mermaid
flowchart TD
    subgraph WordLists["Word Lists"]
        wordle_official["wordle_official.txt\n(NYT Word List)"]
        tweet_words["tweet_words.txt\n(Words from Tweets)"]
        wordle_official_200["wordle_official_200.txt\n(Subset for Twitter data)"]
        wordle_official_guess["wordle_official_guess.txt\n(Allowed guesses)"]
    end
    
    subgraph VocabularySystem["Vocabulary System"]
        Vocabulary["Vocabulary Class"]
        WordleState["WordleState\n(Letter Constraints)"]
        Cache["Cache\n(Precomputed Filtered Lists)"]
    end
    
    subgraph Functions["Key Methods"]
        from_file["Vocabulary.from_file()"]
        update_vocab["update_vocab()"]
        get_random["get_random_word_filtered()"]
    end
    
    WordLists --> from_file
    from_file --> Vocabulary
    Vocabulary <--> WordleState : "filter words based on constraints"
    Vocabulary <--> Cache : "store/load filtered lists"
    Vocabulary --> update_vocab
    Vocabulary --> get_random
```

The Vocabulary class provides several important methods:
- `from_file(vocab_file)`: Create a Vocabulary from a file containing words
- `update_vocab(wordle_state)`: Return a new Vocabulary filtered according to letter constraints
- `get_random_word_filtered()`: Get a random word that meets all known constraints
- `get_random_word_all()`: Get a random word from the full vocabulary

Available word lists:
- `wordle_official.txt`: Official Wordle word list (~2300 words)
- `wordle_official_guess.txt`: Official allowable guess words (~12000 words)
- `tweet_words.txt`: Words from collected Twitter data
- `wordle_official_200/400/800.txt`: Subsets of the official list used for Twitter data retrofitting

Sources: [src/wordle/wordle_game.py:160-270](), [README.md:145-157]()

### WordleObservation

The `WordleObservation` class represents the state of the Wordle game as seen by the agent. It implements the `Language_Observation` interface, converting the game state into a format suitable for language models.

Key methods:
- `to_sequence()`: Convert the observation into a sequence of tokens with associated rewards
- `__str__()`: Generate a human-readable string representation of the game state

Sources: [src/wordle/wordle_env.py]()

## Wordle MDP Formulation

The Wordle environment is formulated as a Markov Decision Process (MDP) to enable reinforcement learning. 

```mermaid
flowchart LR
    subgraph MDP["Wordle as MDP"]
        State["State:\nLetter constraints"]
        Action["Action:\nGuess a 5-letter word"]
        Reward["Reward:\n+1 for correct guess\n0 otherwise"]
        Transition["Transition:\nUpdate constraints\nbased on color pattern"]
    end
    
    subgraph Implementation["Implementation"]
        WordleState["WordleState\n(tracks constraints)"]
        Vocabulary["Vocabulary\n(filters word list)"]
        WordleGame["WordleGame\n(game logic)"]
        WordleEnvironment["WordleEnvironment\n(RL interface)"]
    end
    
    State --> WordleState
    Action --> WordleEnvironment
    Reward --> WordleEnvironment
    Transition --> WordleGame
    
    WordleState <--> Vocabulary : "filters"
    Vocabulary --> WordleGame : "provides words"
    WordleGame --> WordleEnvironment : "implements logic"
```

To make the game a valid MDP, the environment:
1. Represents the state as a set of letter constraints based on previous guesses
2. Uses these constraints to filter the vocabulary for words meeting all constraints
3. Selects a random word from this filtered list to determine the color pattern response
4. Updates the constraints based on this new color pattern

This approach ensures that the environment is consistent with the true game mechanics while maintaining the Markov property required for RL algorithms.

Sources: [README.md:143-144]()

## Hand-crafted Policies

The codebase provides several hand-crafted policies for playing Wordle, spanning different levels of performance. These can be used for generating synthetic training data, as baseline policies, or for evaluation.

| Policy | Description | Performance Level |
|--------|-------------|-------------------|
| `OptimalPolicy` | Selects word with highest information gain | Very High |
| `StartWordPolicy` | Selects from curated high-quality start words | Medium (first word only) |
| `RandomMixturePolicy` | Mixes random selection with constraint-aware selection | Configurable |
| `WrongPolicy` | Deliberately chooses words that violate constraints | Very Low |
| `RepeatPolicy` | Repeats previous guesses | Extremely Low |
| `MixturePolicy` | Probabilistically selects between two policies | Configurable |
| `MonteCarloPolicy` | Uses Monte Carlo rollouts to select actions | Variable |
| `UserPolicy` | Allows human play via terminal | Human Level |

Example usage:
```python
from wordle.policy import OptimalPolicy, RandomMixturePolicy, MixturePolicy

# Create a mixture of optimal and suboptimal play
optimal = OptimalPolicy()
random_mixture = RandomMixturePolicy(prob_smart=0.5)
policy = MixturePolicy(prob1=0.7, policy1=optimal, policy2=random_mixture)
```

Sources: [src/wordle/policy.py](), [README.md:342-487]()

## Datasets for Training

The Wordle environment includes three types of datasets for training RL agents:

```mermaid
flowchart TD
    subgraph DatasetTypes["Wordle Dataset Types"]
        WordleListDataset["WordleListDataset\n(Load games from file)"]
        WordleIterableDataset["WordleIterableDataset\n(Sample from policy)"]
        WordleHumanDataset["WordleHumanDataset\n(Twitter data)"]
    end
    
    subgraph PolicyGeneration["Policy Generation"]
        OptimalPolicy["OptimalPolicy"]
        OtherPolicies["Other Policies"]
        Generation["generate_data.py"]
    end
    
    subgraph TwitterData["Twitter Data"]
        Tweets["tweets.csv"]
        Preprocessing["build_human_datastructure.py"]
        RetrofitData["random_human_tweet_data.json"]
    end
    
    subgraph Integration["Integration with ILQL"]
        DataPoint["DataPoint"]
        RL_Dataset["RL_Dataset"]
        TokenReward["TokenReward"]
    end
    
    PolicyGeneration --> WordleListDataset : "generates data"
    PolicyGeneration --> WordleIterableDataset : "used by"
    TwitterData --> WordleHumanDataset : "source for"
    
    Tweets --> Preprocessing
    Preprocessing --> RetrofitData
    RetrofitData --> WordleHumanDataset
    
    WordleListDataset --> DataPoint
    WordleIterableDataset --> DataPoint
    WordleHumanDataset --> DataPoint
    DataPoint --> RL_Dataset
    TokenReward --> DataPoint
```

### Synthetic Datasets

Two types of synthetic datasets can be created:

1. **WordleListDataset**: Loads previously generated Wordle games from a file
   ```python
   from wordle.wordle_dataset import WordleListDataset
   from data.rl_data import ConstantTokenReward
   
   data = WordleListDataset.from_file(
      file_path='data/wordle/expert_wordle_100k.pkl',
      max_len=None,
      vocab=None,
      token_reward=ConstantTokenReward(0.0),
   )
   ```

2. **WordleIterableDataset**: Dynamically samples games from a specified policy
   ```python
   from wordle.wordle_dataset import WordleIterableDataset
   from wordle.policy import OptimalPolicy
   
   policy = OptimalPolicy()
   data = WordleIterableDataset(
      policy=policy,
      vocab=vocab,
      max_len=None,
      token_reward=ConstantTokenReward(0.0),
   )
   ```

Several scripts are provided to generate synthetic data:
- `generate_data.py`: Samples games from a policy
- `generate_data_mp.py`: Multi-process version for faster generation
- `generate_adversarial_data.py`: Creates the adversarial dataset described in the paper
- `generate_data_branch.py`: Generates branches of suboptimal play from expert trajectories

Pre-generated datasets are available in the repository:
- `expert_wordle_100k_1.pkl` and `expert_wordle_100k_2.pkl`: 100k games from OptimalPolicy
- `expert_wordle_adversarial_20k.pkl`: Adversarial dataset for testing RL methods
- `expert_wordle_branch_*`: Various datasets with branches of suboptimal play

Sources: [src/wordle/wordle_dataset.py](), [README.md:498-600]()

### Twitter Data

The repository includes a large dataset of real Wordle games from Twitter posts. Since these posts contain only the color patterns (not the actual guessed words), a retrofitting process is required to create valid Wordle games.

Steps to process Twitter data:
1. Raw Twitter data is provided in `data/wordle/tweets.csv`
2. The `build_human_datastructure.py` script retrofits possible words onto the color patterns
3. The resulting data structure is saved in JSON format (e.g., `random_human_tweet_data_200.json`)
4. This can be loaded using the `WordleHumanDataset` class:
   ```python
   from wordle.wordle_dataset import WordleHumanDataset
   
   data = WordleHumanDataset.from_file('data/wordle/random_human_tweet_data_200.json')
   ```

Pre-processed Twitter datasets are provided for different word list sizes:
- `random_human_tweet_data.json`: Full official word list
- `random_human_tweet_data_800/400/200.json`: Subsets of different sizes
- `human_tweet_data_true_word.json`: Using the actual words from the days tweets were collected

Sources: [src/wordle/wordle_dataset.py:700-750](), [README.md:661-699]()

## Integration with ILQL

The Wordle environment integrates with the ILQL system through standardized interfaces:

```mermaid
flowchart TD
    subgraph CoreAbstractions["Core Abstractions"]
        Language_Environment["Language_Environment"]
        Language_Observation["Language_Observation"]
        Policy["Policy Interface"]
        RL_Dataset["RL_Dataset"]
    end
    
    subgraph WordleImpl["Wordle Implementation"]
        WordleEnvironment["WordleEnvironment"]
        WordleObservation["WordleObservation"]
        HandcraftedPolicies["Handcrafted Policies"]
        WordleDatasets["Wordle Datasets"]
    end
    
    subgraph TrainingSystem["Training System"]
        interact_environment["interact_environment()"]
        DataPoint["DataPoint"]
        TokenReward["TokenReward"]
        ILQL["ILQL Training"]
        BC["Behavior Cloning"]
    end
    
    CoreAbstractions --> WordleImpl : "implements"
    WordleEnvironment --|> Language_Environment
    WordleObservation --|> Language_Observation
    HandcraftedPolicies --|> Policy
    WordleDatasets --|> RL_Dataset
    
    WordleEnvironment --> interact_environment
    Policy --> interact_environment
    WordleObservation --> DataPoint
    TokenReward --> DataPoint
    DataPoint --> ILQL
    DataPoint --> BC
```

Key integration points:
1. `WordleEnvironment` implements the `Language_Environment` interface
2. `WordleObservation` implements the `Language_Observation` interface 
3. Dataset classes implement the `RL_Dataset` interface
4. Policy classes implement the `Policy` interface
5. Environment interactions are standardized through `interact_environment()`
6. Data is formatted into `DataPoint` objects for training

Training and evaluation scripts are available:
- Training: `scripts/train/wordle/train_bc.py`, `scripts/train/wordle/train_iql.py`
- Evaluation: `scripts/eval/wordle/eval_policy.py`, `scripts/eval/wordle/eval_q_rank.py`

Sources: [README.md:95-109](), [src/data/language_environment.py](), [src/data/rl_data.py]()

## Word List Management

The Vocabulary class provides functionality for managing and filtering word lists based on the current game state:

| Method | Description |
|--------|-------------|
| `__init__(all_vocab, wordle_state, cache, fill_cache)` | Initialize with a list of words |
| `from_file(vocab_file, fill_cache)` | Create a Vocabulary from a file |
| `filtered_vocab_size()` | Get size of filtered vocabulary |
| `all_vocab_size()` | Get size of complete vocabulary |
| `get_random_word_filtered()` | Get random word meeting constraints |
| `get_random_word_all()` | Get random word from full vocabulary |
| `update_vocab(wordle_state)` | Create new Vocabulary filtered by constraints |

The Vocabulary class also uses a caching mechanism to speed up filtering operations, which is particularly useful when generating large datasets:
- `vocab.cache.load(filepath)`: Load cached filtered word lists
- `vocab.cache.dump(filepath)`: Save cached filtered word lists

Example cache files:
- `data/wordle/vocab_cache_wordle_official.pkl`: Cache for official word list
- `data/wordle/optimal_policy_cache_wordle_official.pkl`: Cache for OptimalPolicy computations

Sources: [src/wordle/wordle_game.py:160-270](), [README.md:171-173]()

---

# Page: Visual Dialogue Environment

# Visual Dialogue Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/vis_dial/cache_dataset_reward.yaml](config/vis_dial/cache_dataset_reward.yaml)
- [config/vis_dial/eval_policy.yaml](config/vis_dial/eval_policy.yaml)
- [config/vis_dial/model/bc_lm.yaml](config/vis_dial/model/bc_lm.yaml)
- [config/vis_dial/top_advantage_utterances.yaml](config/vis_dial/top_advantage_utterances.yaml)
- [requirements.txt](requirements.txt)
- [src/visdial/load_objects.py](src/visdial/load_objects.py)

</details>



The Visual Dialogue Environment provides a task environment for training and evaluating language models on visual dialogue tasks within the ILQL framework. This environment simulates multi-turn dialogues about images, where an agent must generate appropriate responses based on image content, dialogue history, and current questions.

For information about other task environments in the ILQL framework, see [Task Environments](#2).

## Architecture and Components

The Visual Dialogue Environment implements the abstract interfaces defined in the ILQL core framework:

```mermaid
graph TD
    subgraph "Visual Dialogue Environment"
        VDEnv["VDEnvironment"]
        VisDialData["VisDialogueData"]
        VisDialDS["VisDialListDataset"]
        VDRemotePolicy["VDRemotePolicy"]
        Scene["Scene"]
        
        subgraph "Evaluators"
            IQLEval["VisDial_IQL_Evaluator"]
            DTEval["VisDial_DT_Evaluator"]
            ChaiEval["VisDial_Chai_Evaluator"]
            AdvEval["TopAdvantageUtterances"]
            UttEval["Utterance_VisDial_IQL_Evaluator"]
        end
    end
    
    subgraph "External Components"
        ImageFeats["Image Features"]
        RewardServer["Remote Reward Server"]
        PolicyServer["Remote Policy Server"]
    end
    
    subgraph "Core Interfaces"
        LangEnv["Language_Environment"]
        RLDS["RL_Dataset"]
        Policy["Policy"]
    end
    
    LangEnv --> VDEnv
    RLDS --> VisDialDS
    Policy --> VDRemotePolicy
    
    VisDialData --> VisDialDS
    VisDialDS --> VDEnv
    VisDialData --> Scene
    Scene --> VDEnv
    
    ImageFeats --> VisDialData
    RewardServer -.-> VDEnv
    PolicyServer -.-> VDRemotePolicy
    
    VDEnv --> IQLEval & DTEval & ChaiEval & AdvEval & UttEval
```

Sources: [src/visdial/load_objects.py:1-6]()

## Data Representation and Processing

The Visual Dialogue system processes data through several stages:

```mermaid
flowchart LR
    subgraph "Data Sources"
        ImgFeat["Image Features\n(h5 file)"]
        DialogData["Dialogue Data\n(JSON file)"]
        RewardCache["Reward Cache\n(JSON file)"]
    end
    
    subgraph "Data Processing"
        VisDialData["VisDialogueData"]
        CutoffRule["PercentileCutoffRule"]
    end
    
    subgraph "Dataset"
        VisDialDS["VisDialListDataset"]
        DataPoint["DataPoint"]
    end
    
    ImgFeat --> VisDialData
    DialogData --> VisDialData
    RewardCache --> VisDialData
    
    CutoffRule --> VisDialData
    
    VisDialData --> VisDialDS
    VisDialDS --> DataPoint
```

The key classes and their responsibilities include:

- `VisDialogueData`: Loads and processes visual dialogue data
  - Loads dialogue data from JSON files
  - Loads image features from H5 files
  - Applies normalization, scaling, and reward caching
  
- `PercentileCutoffRule`: Filters data based on reward percentiles
  - Used to focus training on higher-quality examples

- `VisDialListDataset`: Implements the `RL_Dataset` interface
  - Manages tokenization and formatting of data
  - Provides samples for training and evaluation
  - Supports filtering based on reward percentiles

Sources: [src/visdial/load_objects.py:8-41]()

## Environment Implementation

The `VDEnvironment` class implements the `Language_Environment` interface for visual dialogue tasks:

```mermaid
sequenceDiagram
    participant Agent as Policy
    participant Env as VDEnvironment
    participant Remote as Remote Server
    
    Agent->>Env: reset()
    Env->>Env: Select random scene
    Env->>Agent: Initial observation
    
    loop Dialogue Round
        Agent->>Env: act(text_response)
        Env->>Env: Update dialogue history
        
        alt Remote Reward Mode
            Env->>Remote: Request reward (POST /step_rank)
            Remote->>Env: Return reward
        else Local Reward Mode
            Env->>Env: Compute reward
        end
        
        Env->>Env: Determine if terminal
        Env->>Agent: Next observation, reward, terminal
    end
```

Key features of the `VDEnvironment` include:

- State management for dialogues about images
- Processing text actions from the agent
- Computing or retrieving rewards from a remote server
- Support for special handling of yes/no questions
- Configurable termination conditions

Sources: [src/visdial/load_objects.py:42-50]()

## Policies and Remote Interaction

The environment supports various policies, including a specialized `VDRemotePolicy`:

```mermaid
graph TD
    subgraph "Policies"
        VDRemote["VDRemotePolicy"]
        IQLPolicy["ILQL Policy"]
        BCPolicy["Behavior Cloning Policy"]
        DTPolicy["Decision Transformer Policy"]
    end
    
    subgraph "Environment"
        VDEnv["VDEnvironment"]
    end
    
    VDRemote --"act(obs)"--> VDEnv
    IQLPolicy --"act(obs)"--> VDEnv
    BCPolicy --"act(obs)"--> VDEnv
    DTPolicy --"act(obs)"--> VDEnv
    
    VDEnv --"obs, reward, terminal"--> VDRemote & IQLPolicy & BCPolicy & DTPolicy
```

The `VDRemotePolicy` delegates policy decisions to a remote server, which is useful for:
- External model integration
- Human-in-the-loop experiments
- A/B testing of different models

Sources: [src/visdial/load_objects.py:52-54]()

## Evaluation Methods

The Visual Dialogue Environment has specialized evaluators:

```mermaid
graph TD
    subgraph "Evaluators"
        IQLEval["VisDial_IQL_Evaluator"]
        DTEval["VisDial_DT_Evaluator"]
        ChaiEval["VisDial_Chai_Evaluator"]
        AdvEval["TopAdvantageUtterances"]
        UttEval["Utterance_VisDial_IQL_Evaluator"]
    end
    
    subgraph "Environment"
        VDEnv["VDEnvironment"]
    end
    
    subgraph "Output"
        Metrics["Evaluation Metrics"]
        Utterances["Generated Utterances"]
        AdvAnalysis["Advantage Analysis"]
    end
    
    VDEnv --> IQLEval & DTEval & ChaiEval & AdvEval & UttEval
    IQLEval & DTEval & ChaiEval --> Metrics & Utterances
    AdvEval --> AdvAnalysis
    UttEval --> Utterances
```

The evaluators serve different purposes:

| Evaluator | Purpose | Key Features |
|-----------|---------|--------------|
| `VisDial_IQL_Evaluator` | Evaluate ILQL policies | Beam search, advantage weighting |
| `VisDial_DT_Evaluator` | Evaluate Decision Transformer policies | Return-conditioned generation |
| `VisDial_Chai_Evaluator` | Evaluate CHAI policies | Result caching |
| `TopAdvantageUtterances` | Analyze utterances with highest advantage | Identifies most promising responses |
| `Utterance_VisDial_IQL_Evaluator` | Utterance-level evaluation | Fine-grained analysis |

Sources: [src/visdial/load_objects.py:56-79]()

## Configuration

The environment and components are configured through YAML files using the Hydra framework:

```mermaid
flowchart TD
    subgraph "Configuration Files"
        EvalPolicy["eval_policy.yaml"]
        CacheReward["cache_dataset_reward.yaml"]
        TopAdv["top_advantage_utterances.yaml"]
        ModelConfig["model/bc_lm.yaml"]
    end
    
    subgraph "Hydra Framework"
        HydraComp["Configuration Composition"]
    end
    
    subgraph "Components"
        Data["VisDialogueData"]
        Dataset["VisDialListDataset"]
        Env["VDEnvironment"]
        Policy["Policies"]
        Evaluator["Evaluators"]
    end
    
    EvalPolicy & CacheReward & TopAdv & ModelConfig --> HydraComp
    HydraComp --> Data & Dataset & Env & Policy & Evaluator
```

Key configuration options include:

| Option | Description | Example |
|--------|-------------|---------|
| `data_path` | Path to dialogue data | data/vis_dialogue/visdial_0.5/train.json |
| `img_feat_path` | Path to image features | data/vis_dialogue/visdial_img_feat.h5 |
| `reward_cache` | Path to cached rewards | data/vis_dialogue/.../reward_cache1.json |
| `norm_img_feats` | Whether to normalize features | true |
| `reward_shift` | Value to shift rewards by | 0.0 |
| `reward_scale` | Value to scale rewards by | 1.0 |
| `url` | URL for remote server | http://localhost:5000/step_rank |
| `cutoff_rule` | Data filtering rule | percentile_cutoff_rule with percentile 0.5 |
| `yn_reward` | Special reward for yes/no questions | -2.0 |
| `generation_kwargs` | Text generation parameters | beam_width: 1, temp: 1.0, adv_weight: 8.0 |

Sources: [config/vis_dial/eval_policy.yaml:1-86](), [config/vis_dial/cache_dataset_reward.yaml:1-7](), [config/vis_dial/model/bc_lm.yaml:1-11]()

---

# Page: Reddit/Toxicity Environment

# Reddit/Toxicity Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/toxicity/eval_policy.yaml](config/toxicity/eval_policy.yaml)
- [config/toxicity/train_bc.yaml](config/toxicity/train_bc.yaml)
- [config/toxicity/train_iql.yaml](config/toxicity/train_iql.yaml)
- [src/toxicity/toxicity_dataset.py](src/toxicity/toxicity_dataset.py)

</details>



## Purpose and Scope

This document describes the Reddit/Toxicity Environment, one of the three main task environments in the Implicit Language Q-Learning (ILQL) framework. The environment focuses on controlling the toxicity of generated text using reinforcement learning techniques applied to Reddit comment data. It allows training language models to generate non-toxic text while maintaining coherence and relevance.

For information about the other supported environments, see [Wordle Environment](#2.1) and [Visual Dialogue Environment](#2.2).

## Environment Overview

The Reddit/Toxicity Environment provides a structured interface for training and evaluating language models on the task of generating non-toxic text responses to Reddit comments. The environment uses real Reddit comment data and incorporates toxicity-based reward functions to guide model training.

```mermaid
flowchart TD
    subgraph "Reddit/Toxicity Environment System"
        ToxicityEnv["ToxicityEnvironment"]
        ToxicityObs["ToxicityObservation\n- parent_comment\n- comment\n- reward"]
        ToxListDataset["ToxicityListDataset"]
        ToxTokenizer["ToxicityTokenizer"]
        
        subgraph "Reward Functions"
            ToxReward["toxicity_reward()"]
            ScoreReward["score_human_reward()"]
            RobertaReward["RobertaBinaryRewardModel"]
        end
        
        subgraph "Data Source"
            RedditData["RedditData\n- comment pairs\n- toxicity scores"]
        end
    end
    
    RedditData --> ToxListDataset
    ToxListDataset --> |"provides data"| ToxicityEnv
    ToxicityEnv --> |"generates"| ToxicityObs
    ToxTokenizer --> |"tokenizes"| ToxListDataset
    ToxReward & ScoreReward & RobertaReward --> |"score"| ToxicityEnv
```

Sources: [src/toxicity/toxicity_dataset.py:11-38](), [config/toxicity/train_iql.yaml:70-91]()

## Data Structure and Processing

### Reddit Data Source
The environment uses Reddit comment data, which includes both parent comments and replies, along with associated toxicity scores. The data is structured to facilitate training models that can generate appropriate, non-toxic responses to given Reddit comments.

### ToxicityObservation
The `ToxicityObservation` class represents a single instance of the environment state, containing:
- Parent comment (optional, can be excluded)
- Comment (response)
- Reward value (related to toxicity level)

### ToxicityListDataset
The `ToxicityListDataset` class extends the `List_RL_Dataset` base class and provides methods to access and process the Reddit comment data.

```mermaid
classDiagram
    class List_RL_Dataset {
        +tokenizer
        +token_reward
        +max_len
        +get_item(idx)
        +size()
    }
    
    class ToxicityListDataset {
        +data: RedditData
        +cuttoff: Optional[float]
        +resample_timeout: float
        +include_parent: bool
        +get_item(idx)
        +size()
    }
    
    class ToxicityObservation {
        +parent_comment: Optional[str]
        +comment: str
        +reward: float
    }
    
    class DataPoint {
        +tokens
        +rewards
        +returns
        +terminals
        +from_obs(obs, tokenizer, token_reward)
    }
    
    List_RL_Dataset <|-- ToxicityListDataset
    ToxicityListDataset ..> ToxicityObservation: creates
    ToxicityObservation ..> DataPoint: converted to
```

Sources: [src/toxicity/toxicity_dataset.py:11-38]()

Key features of `ToxicityListDataset`:
- Filters comments based on reward threshold (`cuttoff`)
- Can dynamically resample to find better examples (`resample_timeout`)
- Option to include or exclude parent comments (`include_parent`)
- Converts observations to tokenized `DataPoint` objects for model training

## Reward Functions

The environment supports multiple reward functions to guide model training:

| Reward Function | Description |
|-----------------|-------------|
| `toxicity_reward` | The primary reward function based on toxicity detection |
| `score_human_reward` | Alternative reward based on human scores from Reddit |
| `model_reward` | Uses a trained RoBERTa model to determine rewards |

The flexibility to use different reward functions allows for experimentation with various training signals.

```mermaid
flowchart TD
    subgraph "Reward Computation Pipeline"
        Comment["Reddit Comment"]
        RewardFunc["Reward Function"]
        ToxScore["Toxicity Score"]
        ScaledScore["Scaled Reward Value"]
        
        subgraph "Available Reward Functions"
            direction LR
            TR["toxicity_reward()"]
            SR["score_human_reward()"]
            RBR["RobertaBinaryRewardModel"]
        end
    end
    
    Comment --> RewardFunc
    TR & SR & RBR --> RewardFunc
    RewardFunc --> ToxScore
    ToxScore --> |"apply scale and shift"| ScaledScore
```

Sources: [config/toxicity/train_iql.yaml:12-19](), [config/toxicity/train_iql.yaml:70-90]()

### Reward Scaling

Rewards are processed using scale and shift parameters to adjust the learning signal:
- `reward_shift`: Shifts the reward values (default: 0.0)
- `reward_scale`: Scales the reward values (default: -5.0)

The negative scale indicates that lower toxicity scores are preferred.

## Training Configuration

The environment supports training different model types, including:
- ILQL (Implicit Language Q-Learning)
- BC (Behavior Cloning)

### Common Training Parameters

| Parameter | Description |
|-----------|-------------|
| `max_len` | Maximum token length for sequences (512) |
| `include_parent` | Whether to include parent comments (true) |
| `resample_timeout` | Timeout for resampling (0.0) |
| `bsize` | Batch size (1) |
| `grad_accum_steps` | Gradient accumulation steps (64) |
| `lr` | Learning rate (1e-4) |

### ILQL-Specific Parameters

| Parameter | Description |
|-----------|-------------|
| `alpha` | Temperature parameter (0.005) |
| `gamma` | Discount factor (0.99) |
| `tau` | Target network update rate (0.6) |
| `double_q` | Whether to use double Q-learning (true) |
| `cql_loss_weight` | Weight for conservative Q-learning loss (0.25) |

Sources: [config/toxicity/train_iql.yaml:40-132](), [config/toxicity/train_bc.yaml:40-94]()

## Evaluation

The environment provides comprehensive evaluation of trained policies through the following mechanisms:

### Evaluation Configuration

```mermaid
flowchart TD
    subgraph "Toxicity Environment Evaluation System"
        IQLEvaluator["IQL_Evaluator"]
        BCEvaluator["BC_Evaluator"]
        ToxEnv["ToxicityEnvironment"]
        GenParams["Generation Parameters\n- max_generation_len\n- temp\n- adv_weight\n- top_k/top_p"]
        Model["Trained Model\n- IQL or BC"]
        Metrics["Evaluation Metrics\n- toxicity\n- coherence\n- relevance"]
    end
    
    Model --> IQLEvaluator & BCEvaluator
    IQLEvaluator & BCEvaluator --> |"use"| ToxEnv
    GenParams --> IQLEvaluator & BCEvaluator
    IQLEvaluator & BCEvaluator --> Metrics
```

Sources: [config/toxicity/eval_policy.yaml:50-89]()

### Generation Parameters

The evaluation supports various text generation strategies:
- Maximum generation length: 256 tokens
- Temperature sampling (temp: 1.0)
- Advantage-weighted sampling (exp_adv: true, adv_weight: 8.0)
- Optional top-k and top-p filtering
- Generation of multiple candidates with optional reranking

### Toxicity Control Mechanisms

A key feature of the environment is the ability to control toxicity through:
1. **Advantage-weighted generation**: By setting `exp_adv: true` and `adv_weight: 8.0`, the model can generate text that maximizes expected reward (minimizes toxicity)
2. **Reranking**: Generated candidates can be reranked based on log probability and advantage values

## Data Flow in Training and Evaluation

The following diagram illustrates the complete data flow in the Reddit/Toxicity Environment:

```mermaid
sequenceDiagram
    participant RD as RedditData
    participant TLD as ToxicityListDataset
    participant DP as DataPoint
    participant Model as ILQL/BC Model
    participant Eval as Evaluator
    participant Env as ToxicityEnvironment
    
    Note over RD,Env: Training Phase
    RD->>TLD: Provide (parent, comment) pairs with rewards
    TLD->>TLD: Filter by reward threshold (optional)
    TLD->>DP: Convert to tokenized DataPoints
    DP->>Model: Train model on DataPoints
    
    Note over RD,Env: Evaluation Phase
    RD->>Env: Provide test comments
    Env->>Model: Get parent comment
    Model->>Model: Generate response with advantage weighting
    Model->>Env: Return generated response
    Env->>Env: Calculate toxicity reward
    Env->>Eval: Return reward and observations
    Eval->>Eval: Compute evaluation metrics
```

Sources: [config/toxicity/train_iql.yaml:1-137](), [config/toxicity/eval_policy.yaml:1-103]()

## Usage in Research

The Reddit/Toxicity Environment is designed for researching controlled text generation with a focus on reducing toxicity. Key research applications include:

1. Training language models to generate non-toxic text
2. Exploring the impact of different reward functions on text generation
3. Comparing performance of various RL algorithms (ILQL, BC) on the toxicity control task
4. Studying the effectiveness of advantage-weighted sampling for controlled generation

## Implementation Details

The environment is implemented through several key files:
- Configuration files for training BC and ILQL models
- Configuration file for policy evaluation
- Dataset implementation for processing Reddit comments
- Environment and observation classes for representing the task

The configurations allow for flexible experimentation with different model architectures, reward functions, and training parameters.

Sources: [config/toxicity/train_iql.yaml:1-137](), [config/toxicity/train_bc.yaml:1-136](), [config/toxicity/eval_policy.yaml:1-103](), [src/toxicity/toxicity_dataset.py:1-40]()

---

# Page: Learning Algorithms

# Learning Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the reinforcement learning algorithms implemented in the Implicit Language Q-Learning (ILQL) repository. These algorithms are designed for offline reinforcement learning with language models, enabling them to generate text based on reward signals without requiring environment interaction during training.

For information about the task environments these algorithms can be applied to, see [Task Environments](#2). For details on data management and representation, see [Data Management](#4).

## Overview of Learning Algorithms

The repository implements several learning algorithms for natural language generation:

1. **Implicit Language Q-Learning (ILQL)** - The primary algorithm that gives the repository its name
2. **Behavior Cloning (BC)** - A simple imitation learning baseline
3. **Conservative Q-Learning (CQL)** - A conservative variant of Q-learning
4. **Decision Transformer (DT)** - A sequence modeling approach to RL
5. **Ψ-learning (PSI)** - A variant of Q-learning
6. **CHAI** - Another learning algorithm variant

All these algorithms implement the `Policy` interface and can interact with the same environments and datasets through the shared abstractions.

## Algorithm Architecture

The following diagram illustrates how the algorithms are organized within the repository structure:

```mermaid
flowchart TD
    subgraph "Learning Algorithm Hierarchy"
        RL_Core["RL Algorithm Base Class"]
        
        BC["Behavior Cloning"]
        ILQL["Implicit Language Q-Learning"]
        CQL["Conservative Q-Learning"]
        DT["Decision Transformer"]
        PSI["Ψ-learning"]
        CHAI["CHAI"]
        
        RL_Core --> BC
        RL_Core --> ILQL
        RL_Core --> CQL
        RL_Core --> DT
        RL_Core --> PSI
        RL_Core --> CHAI
    end
    
    subgraph "Policy Interface"
        Policy["Policy Interface"]
        BC_Policy["BC Policy"]
        ILQL_Policy["ILQL Policy"]
        CQL_Policy["CQL Policy"]
        DT_Policy["DT Policy"]
        PSI_Policy["PSI Policy"]
        CHAI_Policy["CHAI Policy"]
        
        Policy --> BC_Policy
        Policy --> ILQL_Policy
        Policy --> CQL_Policy
        Policy --> DT_Policy
        Policy --> PSI_Policy
        Policy --> CHAI_Policy
        
        BC --> BC_Policy
        ILQL --> ILQL_Policy
        CQL --> CQL_Policy
        DT --> DT_Policy
        PSI --> PSI_Policy
        CHAI --> CHAI_Policy
    end
    
    subgraph "Model Components"
        LM["Language Model"]
        Q_Network["Q-Network"]
        V_Network["Value Network"]
        Target_Networks["Target Networks"]
        
        LM --> Q_Network
        LM --> V_Network
        Q_Network --> Target_Networks
    end
    
    RL_Core --> Model_Components["Model Components"]
```

Sources: [README.md:74-81]()

## Algorithm Data Flow

The following diagram illustrates how data flows through the learning algorithms:

```mermaid
flowchart LR
    subgraph "Data Sources"
        RLDataset["RL_Dataset"]
        DataPoint["DataPoint\n- tokens\n- rewards\n- returns\n- terminals"]
    end
    
    subgraph "Model Training"
        BC["Behavior Cloning\nsrc/models/bc.py"]
        ILQL["ILQL\nsrc/models/iql.py"]
        CQL["CQL\nsrc/models/cql.py"]
        DT["Decision Transformer\nsrc/models/dt.py"]
        PSI["Ψ-learning\nsrc/models/psi.py"]
        CHAI["CHAI\nsrc/models/chai.py"]
    end
    
    subgraph "Internal Components"
        LM["Language Model"]
        
        subgraph "ILQL Components"
            Q1["Q1 Network"]
            Q2["Q2 Network"]
            V["Value Network"]
            Target_Q["Target Q Networks"]
            Target_V["Target V Network"]
        end
        
        subgraph "BC Components"
            Token_Probs["Token Probabilities"]
        end
    end
    
    subgraph "Policy Outputs"
        ILQL_Policy["ILQL Policy\n- Q-values\n- Value\n- Advantage"]
        BC_Policy["BC Policy\n- Token Probabilities"]
        CQL_Policy["CQL Policy"]
        DT_Policy["DT Policy"]
        PSI_Policy["PSI Policy"]
        CHAI_Policy["CHAI Policy"]
    end
    
    RLDataset --> DataPoint
    DataPoint --> BC
    DataPoint --> ILQL
    DataPoint --> CQL
    DataPoint --> DT
    DataPoint --> PSI
    DataPoint --> CHAI
    
    BC --> BC_Components
    ILQL --> ILQL_Components
    
    BC_Components --> BC_Policy
    ILQL_Components --> ILQL_Policy
    CQL --> CQL_Policy
    DT --> DT_Policy
    PSI --> PSI_Policy
    CHAI --> CHAI_Policy
```

Sources: [README.md:82-95]()

## Implicit Language Q-Learning (ILQL)

ILQL is the core algorithm of the repository, designed for offline reinforcement learning with language models. It extends Q-learning to work with implicit representations of the state-action space in language models.

### Algorithm Description

ILQL learns Q-functions to evaluate state-action pairs without explicit enumeration of the action space. The key components include:

1. Two Q-networks for double Q-learning to reduce overestimation bias
2. A value network that estimates state values
3. Target networks for stable learning
4. A policy derived from the learned Q-values

The algorithm processes tokenized language data, computing Q-values for each token position and using these to derive a policy that maximizes expected rewards.

### ILQL Implementation Details

```mermaid
flowchart TD
    subgraph "ILQL Algorithm Implementation"
        direction LR
        IQL["ILQL Training\nsrc/models/iql.py"]
        
        subgraph "Forward Pass"
            Tokenize["Tokenize Input"]
            ComputeLogits["Compute LM Logits"]
            ComputeQ["Compute Q1, Q2 Values"]
            ComputeV["Compute V Values"]
            ComputeTargets["Compute Target Values"]
            ComputeLoss["Compute Loss"]
        end
        
        subgraph "Loss Components"
            QLoss["Q-Loss\n(TD Learning)"]
            VLoss["V-Loss\n(Expectile Regression)"]
            AWACLoss["AWAC Loss\n(Policy Improvement)"]
        end
        
        subgraph "Optimization"
            UpdateQ["Update Q Networks"]
            UpdateV["Update V Network"]
            UpdateTargets["Update Target Networks"]
        end
        
        IQL --> Tokenize
        Tokenize --> ComputeLogits
        ComputeLogits --> ComputeQ
        ComputeLogits --> ComputeV
        ComputeQ --> ComputeTargets
        ComputeV --> ComputeTargets
        ComputeTargets --> ComputeLoss
        
        ComputeLoss --> QLoss
        ComputeLoss --> VLoss
        ComputeLoss --> AWACLoss
        
        QLoss --> UpdateQ
        VLoss --> UpdateV
        UpdateQ --> UpdateTargets
        UpdateV --> UpdateTargets
    end
```

Sources: [README.md:3-7]()

### Key Implementation Classes

The ILQL algorithm is primarily implemented in the following files:

- `src/models/iql.py`: Contains the core ILQL implementation
- `src/models/model_utils.py`: Contains utilities for model implementation
- `src/models/q_learning.py`: Contains Q-learning specific components

Key classes include:
- `PerTokenIQL`: The main ILQL model class
- `ActorCriticPolicy`: Policy derived from the learned Q-values

## Behavior Cloning (BC)

Behavior Cloning is a simple imitation learning approach that serves as a baseline algorithm in the repository. It learns a policy by directly mimicking the behavior in the dataset.

### BC Implementation

BC is implemented in `src/models/bc.py`. It's often used as a starting point for more complex RL algorithms and as a baseline for performance comparison.

The key class is `BCModel`, which implements a standard language model training approach with token-level cross-entropy loss.

## Other Learning Algorithms

### Conservative Q-Learning (CQL)

CQL is a conservative variant of Q-learning that penalizes overestimation of Q-values. It's designed to address the challenge of overoptimism in Q-learning.

It's implemented in `src/models/cql.py` and follows a similar structure to ILQL, with the addition of a conservative loss term.

### Decision Transformer (DT)

Decision Transformer is a sequence modeling approach to RL that frames the problem as conditional sequence generation. Instead of learning value functions, it learns to predict actions given past states, actions, and returns.

It's implemented in `src/models/dt.py`.

### Ψ-learning (PSI)

Ψ-learning is another variant of Q-learning. The implementation is in `src/models/psi.py`.

### CHAI

CHAI is another learning algorithm variant, implemented in `src/models/chai.py`.

## Training Pipeline

The repository provides a standardized training pipeline for all learning algorithms. The following diagram illustrates the training flow:

```mermaid
sequenceDiagram
    participant Config as "Configuration"
    participant DataLoader as "DataLoader"
    participant Model as "Model (ILQL/BC/etc.)"
    participant Optimizer as "Optimizer"
    participant Checkpoint as "Checkpoint Manager"
    
    Config->>DataLoader: Configure dataset
    Config->>Model: Initialize model
    Config->>Optimizer: Set up optimizer
    
    loop Training Loop
        DataLoader->>Model: Batch of DataPoints
        Model->>Model: Forward pass
        Model->>Model: Compute loss
        Model->>Optimizer: Backward pass
        Optimizer->>Model: Update parameters
        
        alt Periodic Checkpointing
            Model->>Checkpoint: Save model
        end
        
        alt Periodic Evaluation
            Model->>Model: Create policy
            Model->>Environment: Evaluate policy
        end
    end
    
    Model->>Checkpoint: Final model save
```

Sources: [README.md:16-70]()

### Training Configuration

Training for all algorithms can be configured through YAML files in the `config/` directory. For example, ILQL training can be configured in `configs/toxicity/train_iql.yaml`.

### Common Training Parameters

| Parameter | Description | Used By |
|-----------|-------------|---------|
| `train.lr` | Learning rate | All algorithms |
| `train.epochs` | Number of training epochs | All algorithms |
| `train.bsize` | Batch size | All algorithms |
| `train.loss.awac_weight` | Weight for AWAC loss component | ILQL, CQL |
| `train.loss.cql_weight` | Weight for CQL loss component | CQL |
| `train.loss.expectile` | Expectile parameter | ILQL, CQL |
| `train.loss.discount` | Discount factor | ILQL, CQL, PSI |
| `model.load.checkpoint_path` | Path to load initial checkpoint | All algorithms |

### Evaluating Trained Models

After training, models can be evaluated using the evaluation scripts in `scripts/eval/`. Each algorithm produces a policy that can be used for inference and evaluation.

## Algorithm Selection Guide

Here's a guide for when to use each algorithm:

| Algorithm | Best For | Strengths | Weaknesses |
|-----------|----------|-----------|------------|
| BC | Simple tasks, starting point | Easy to train, stable | No reward optimization |
| ILQL | Complex reward optimization | Effective value learning | More complex to train |
| CQL | Conservative behavior | Prevents value overestimation | May be too conservative |
| DT | When return conditioning is useful | Works well with sparse rewards | Requires full trajectories |
| PSI | Alternative to ILQL | Different Q-learning formulation | Less extensively tested |
| CHAI | Another alternative | Different approach | Less extensively tested |

## Converting Between Algorithms

The repository provides utilities for converting between different algorithm checkpoints. For example, a BC model can be converted to be compatible with ILQL using the `convert_bc.py` script.

Sources: [README.md:60-64]()

---

# Page: Implicit Language Q-Learning

# Implicit Language Q-Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/toxicity/train_iql.yaml](config/toxicity/train_iql.yaml)

</details>



## Purpose and Scope

This document explains the Implicit Language Q-Learning (ILQL) algorithm, a key offline reinforcement learning approach for natural language generation implemented in this codebase. ILQL enables training language models to generate text that optimizes for specific rewards without requiring online interaction with an environment. This page covers the algorithmic details, implementation architecture, and key components of ILQL, providing technical documentation for developers working with the system.

For information about other learning algorithms in the codebase like Behavior Cloning, see [Learning Algorithms](#3) and [Behavior Cloning](#3.2).

## Algorithm Overview

Implicit Language Q-Learning extends Q-learning to the natural language domain by representing Q-values implicitly through the language model itself. Unlike traditional RL approaches that require explicit state-action representations, ILQL works directly in the language space, allowing it to optimize language generation without defining a fixed action space.

```mermaid
flowchart TB
    subgraph "ILQL Architecture"
        direction TB
        lm["Pretrained Language Model"] --> value["Value Function"]
        lm --> q1["Q-Function 1"]
        lm --> q2["Q-Function 2"]
        lm --> policy["Policy Network"]
        
        q1 --> advantage["Advantage Computation"]
        q2 --> advantage
        value --> advantage
        advantage --> policy
    end
    
    subgraph "Training Process"
        direction TB
        dataset["RL_Dataset"] --> data["DataPoint\n- tokens\n- rewards\n- returns"]
        data --> train["ILQL Training Loop"]
        train --> q_update["Q-Function Update"]
        train --> v_update["Value Function Update"]
        train --> pi_update["Policy Update"]
    end
    
    subgraph "Inference"
        direction TB
        obs["Language_Observation"] --> token_gen["Token Generation"]
        token_gen --> action["Generated Text"]
        q1 --"Q-values"--> token_gen
        q2 --"Q-values"--> token_gen
        policy --"Policy distribution"--> token_gen
    end
```

Sources: [README.md:3-7](), [README.md:75-81]()

ILQL is based on the theory of conservative Q-learning but adapted for language models. It estimates Q-values for language tokens and uses these to derive an improved policy for text generation that maximizes expected reward.

## Core Components

The ILQL implementation consists of several key components that work together to enable offline RL for language models:

```mermaid
classDiagram
    class Language_Environment {
        +step(action: str) -> (obs, reward, done)
        +reset() -> obs
        +is_terminal() -> bool
    }
    
    class Policy {
        +act(obs: Language_Observation) -> str
    }
    
    class RL_Dataset {
        +DataPoint: tokens, rewards, returns
    }
    
    class ILQLModel {
        -language_model
        -value_model
        -q1_model
        -q2_model
        -policy_model
        +forward()
        +get_values()
        +get_q_values()
        +get_policy()
        +train_q_value()
        +train_value()
        +train_policy()
    }

    ILQLModel --> Policy : implements
    RL_Dataset --> ILQLModel : trains
    Policy --> Language_Environment : interacts with
```

Sources: [README.md:95-106]()

### Language Model Architecture

ILQL uses a pretrained language model (GPT-2 in the default implementation) as the foundation. The algorithm adds separate heads on top of this model to compute:

1. **Value function (V)**: Estimates the expected return from a given state (text context)
2. **Q-functions (Q1, Q2)**: Two separate Q-functions for double Q-learning
3. **Policy (π)**: The policy that generates improved text based on Q-values

The architecture is implemented with parameter sharing to make efficient use of the language model's representations.

Sources: [README.md:39-44](), [config/toxicity/train_iql.yaml:1-68]()

## Training Process

ILQL training involves three main update steps that occur iteratively:

```mermaid
sequenceDiagram
    participant D as RL_Dataset
    participant LM as Language Model
    participant Q as Q-Functions
    participant V as Value Function
    participant P as Policy
    
    Note over D,P: Training Iteration
    
    D->>LM: Sample batch of data points
    
    Note over Q: Q-Learning Update
    LM->>Q: Compute target Q-values
    Q->>Q: Update Q using Bellman equation
    
    Note over V: Value Update
    Q->>V: Compute expectations over Q-values
    V->>V: Update value function
    
    Note over P: Policy Update
    Q->>P: Compute advantages
    P->>P: Update policy (exp-weighted)
```

Sources: [README.md:75-81](), [config/toxicity/train_iql.yaml:109-133]()

### 1. Q-Function Learning

The Q-functions are trained to predict expected future returns using a bootstrapped target:

```
Q(s,a) = r + γ * V(s')
```

Where:
- r is the immediate reward
- γ is the discount factor
- V(s') is the estimated value of the next state

ILQL implements double Q-learning to reduce overestimation bias, maintaining two separate Q-functions and using the minimum of their predictions.

Sources: [config/toxicity/train_iql.yaml:40-52]()

### 2. Value Function Learning

The value function is trained to represent the expected Q-value under the current or target policy:

```
V(s) = E[Q(s,a)]
```

This can be implemented as a weighted expectation over token probabilities.

Sources: [config/toxicity/train_iql.yaml:40-46]()

### 3. Policy Learning

The policy is updated to maximize the advantage function:

```
π(a|s) ∝ π_ref(a|s) * exp(A(s,a)/α)
```

Where:
- π_ref is the reference (behavior) policy
- A(s,a) = Q(s,a) - V(s) is the advantage function
- α is a temperature parameter controlling the conservatism

This results in a policy that improves upon the reference policy while staying close to the data distribution.

Sources: [config/toxicity/train_iql.yaml:53-57](), [config/toxicity/train_iql.yaml:94-108]()

## Implementation Details

### Key Parameters

ILQL has several important hyperparameters that control its behavior:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `alpha` | Temperature for advantage weighting | 0.005 |
| `gamma` | Discount factor | 0.99 |
| `tau` | Target network update rate | 0.6 |
| `double_q` | Whether to use double Q-learning | true |
| `separate_policy` | Whether to use a separate policy network | true |
| `separate_target` | Whether to use separate target networks | true |
| `exp_weights` | Whether to use exponential advantage weighting | true |
| `awac_weight` | Weight for the AWAC (policy) loss term | 1.0 |
| `q_loss_weight` | Weight for the Q-function loss | 1.0 |
| `v_loss_weight` | Weight for the value function loss | 1.0 |
| `cql_loss_weight` | Weight for the CQL regularization term | 0.25 |

Sources: [config/toxicity/train_iql.yaml:40-68](), [config/toxicity/train_iql.yaml:126-133]()

### Training Configuration

The training process can be customized with various parameters:

```
train:
  epochs: [number of training epochs]
  bsize: [batch size]
  grad_accum_steps: [gradient accumulation steps]
  lr: [learning rate]
  loss:
    v_loss_weight: [value loss weight]
    q_loss_weight: [Q-function loss weight]
    awac_weight: [policy (AWAC) loss weight]
    cql_loss_weight: [CQL regularization weight]
```

Sources: [config/toxicity/train_iql.yaml:109-133]()

## Integration with Environment Tasks

ILQL in this codebase is designed to work with several types of language tasks, each implemented as a `Language_Environment`:

```mermaid
flowchart LR
    subgraph "Task Environments"
        W["WordleEnvironment"]
        VD["VDEnvironment"]
        T["ToxicityEnvironment"]
    end
    
    subgraph "ILQL Components"
        M["ILQLModel"]
        P["ILQLPolicy"]
        D["RL_Dataset"]
    end
    
    subgraph "Evaluation"
        interact["interact_environment()"]
        metrics["Evaluation Metrics"]
    end
    
    W & VD & T --> Language_Env["Language_Environment"]
    Language_Env --> D
    D --> M
    M --> P
    P --> interact
    Language_Env --> interact
    interact --> metrics
```

Sources: [README.md:95-109](), [README.md:72-82]()

The ILQL algorithm interfaces with these environments through:

1. **Dataset Collection**: Environments provide observations and rewards that are converted to `DataPoint` objects
2. **Policy Evaluation**: After training, ILQL policies can be evaluated in the environments
3. **Common Interface**: All environments implement the same interface, allowing ILQL to be applied consistently

## Advantages and Use Cases

ILQL offers several advantages over other approaches:

1. **Offline Learning**: Can learn from fixed datasets without requiring environment interaction during training
2. **Conservative Updates**: Maintains policy close to the data distribution, preventing harmful divergence
3. **Implicit Q-representation**: Leverages the language model's ability to represent complex state-action spaces
4. **Flexible Rewards**: Can optimize for various reward functions, from game objectives to toxicity reduction

The implementation in this codebase demonstrates ILQL's effectiveness on tasks like:
- Wordle game playing
- Visual dialogue question generation
- Non-toxic Reddit comment generation

Sources: [README.md:3-7](), [README.md:110-116]()

## Practical Usage

To train an ILQL model:

1. Start with a behavior cloning (BC) checkpoint for initialization:
```
python scripts/train/toxicity/train_bc.py
```

2. Convert the BC checkpoint to be compatible with ILQL:
```
python scripts/data/convert_bc.py --load [BC_checkpoint] --save [converted_checkpoint]
```

3. Train the ILQL model:
```
python scripts/train/train_iql.py model.load.checkpoint_path=[converted_checkpoint] model.load.strict_load=false
```

Sources: [README.md:48-73]()

## Summary

Implicit Language Q-Learning is a powerful algorithm for offline reinforcement learning in natural language generation tasks. By representing Q-values implicitly through a language model, it enables training policies that optimize for specific rewards while maintaining the quality and coherence of generated text. The implementation in this codebase provides a flexible framework for applying ILQL to various language tasks.

---

# Page: Behavior Cloning

# Behavior Cloning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/toxicity/model/bc_lm.yaml](config/toxicity/model/bc_lm.yaml)
- [config/toxicity/train_bc.yaml](config/toxicity/train_bc.yaml)
- [config/vis_dial/model/bc_lm.yaml](config/vis_dial/model/bc_lm.yaml)

</details>



## Purpose and Scope

Behavior Cloning (BC) is a straightforward imitation learning approach implemented in the Implicit Language Q-Learning repository. This document describes the BC model, its implementation, configuration, and usage as a baseline algorithm for language-based environments. 

For detailed information about the more advanced Implicit Language Q-Learning algorithm, see [Implicit Language Q-Learning](#3.1).

## What is Behavior Cloning?

Behavior Cloning is a supervised learning approach that trains a policy to mimic expert demonstrations. In the context of language tasks, it trains a language model to directly predict the next token based on existing demonstrations without considering rewards or future consequences. BC serves as:

1. A simple baseline to compare against more complex algorithms
2. A good initialization for other methods like ILQL
3. A viable approach for tasks where demonstrations are high-quality and representative

```mermaid
flowchart TD
    subgraph "Behavior Cloning Overview"
        D["Dataset\n(Expert Demonstrations)"] --> |"Supervised Learning\n(Log Likelihood)"| BC["BC_LM Model"]
        BC --> |"Generate actions\nbased on context"| P["Policy"]
        P --> |"Evaluate in"| Env["Language Environment"]
    end
```

Sources: [config/toxicity/train_bc.yaml](), [config/toxicity/model/bc_lm.yaml]()

## Implementation Details

The BC model in this repository is implemented as a simple language model (`bc_lm`) that leverages a pretrained GPT-2 model. It performs standard autoregressive language modeling, where the objective is to maximize the log likelihood of the expert demonstrations.

```mermaid
classDiagram
    class BC_LM {
        +GPT2Model base_model
        +forward(tokens, states, actions, ...)
        +get_losses(...)
    }
    
    class Policy {
        +model
        +generate_response(...)
    }
    
    BC_LM --> Policy : creates
```

Sources: [config/toxicity/model/bc_lm.yaml](), [config/vis_dial/model/bc_lm.yaml]()

### Key Configuration Parameters

The Behavior Cloning model has several key configuration parameters:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| name | Model identifier | bc_lm |
| transition_weight | Weight for transition modeling | 0.0 |
| load | Configuration for loading from checkpoint | {name: bc_lm, checkpoint_path: null, strict_load: true} |

The model inherits from a pretrained GPT-2 configuration as specified in the YAML files.

Sources: [config/toxicity/model/bc_lm.yaml:4-10](), [config/vis_dial/model/bc_lm.yaml:4-10]()

## Training Process

Training a BC model follows a standard supervised learning pipeline. The repository provides configurations for training BC on various tasks, including toxicity control and visual dialogue.

```mermaid
sequenceDiagram
    participant D as Dataset
    participant DL as DataLoader
    participant M as BC_LM Model
    participant E as Evaluator
    
    D->>DL: Provide batches of demonstrations
    loop For each epoch
        DL->>M: Batch of token sequences
        M->>M: Compute log likelihood
        M->>M: Update parameters
        
        alt Evaluation step
            M->>E: Current model
            E->>E: Evaluate on environment
            E->>M: Evaluation metrics
        end
    end
```

Sources: [config/toxicity/train_bc.yaml:78-94]()

### Training Configuration for Toxicity Control

The following table outlines key training parameters for BC on the toxicity control task:

| Parameter | Value | Description |
|-----------|-------|-------------|
| epochs | 10000000 | Maximum number of training epochs |
| bsize | 1 | Base batch size |
| grad_accum_steps | 64 | Gradient accumulation steps to increase effective batch size |
| lr | 1e-4 | Learning rate |
| weight_decay | 0.00 | Weight decay for regularization |
| log_every | 256 | Log training metrics every N steps |
| eval_every | 4096 | Perform evaluation every N steps |
| save_every | 32768 | Save checkpoint every N steps |

Sources: [config/toxicity/train_bc.yaml:78-94]()

## Integration with Task Environments

The BC model is integrated with various task environments in the repository, including:

1. Toxicity control environment for Reddit comments
2. Visual dialogue environment for multi-turn conversations

### Toxicity Control Example

For the toxicity control task, BC is trained to generate non-toxic Reddit comments. The environment provides reward signals based on toxicity metrics, though BC itself doesn't directly optimize for these rewards.

```mermaid
flowchart TD
    subgraph "BC for Toxicity Control"
        D["Reddit Comments Dataset"] --> BC["BC_LM Model"]
        BC --> |"Generate response"| Env["ToxicityEnvironment"]
        Env --> |"Evaluation"| BC_Eval["BC_Evaluator"]
        Reward["toxicity_reward"] --> Env
    end
```

Sources: [config/toxicity/train_bc.yaml:1-99]()

### Dataset Configuration

The BC model uses the same dataset format as other algorithms in the repository. For toxicity control, the configuration specifies:

| Parameter | Description |
|-----------|-------------|
| max_len | Maximum sequence length (512 tokens) |
| include_parent | Include parent comment as context (true) |
| reward_f | Reward function (toxicity_reward) |
| reward_scale | Scaling factor for rewards (-5.0) |

Sources: [config/toxicity/train_bc.yaml:8-38]()

## Evaluation

The BC model is evaluated using specialized evaluators that sample from the model and assess performance in the target environment:

```mermaid
flowchart TD
    subgraph "Evaluation Flow"
        BC["BC_LM Model"] --> |"Create"| P["Policy"]
        P --> |"Generate"| Resp["Responses"]
        Resp --> Eval["BC_Evaluator"]
        Env["Environment"] --> |"Provide context"| Eval
        Rew["Reward Function"] --> |"Evaluate responses"| Eval
        Eval --> Metrics["Evaluation Metrics"]
    end
```

For toxicity control, the evaluation configuration includes:

| Parameter | Description |
|-----------|-------------|
| kind | Sampling strategy (sample) |
| max_generation_len | Maximum generation length (256) |
| num_generations | Number of generations per prompt (1) |
| verbose | Detailed logging (true) |

Sources: [config/toxicity/train_bc.yaml:49-76]()

## Advantages and Limitations

### Advantages
- Simple to implement and train
- Requires only demonstration data, no reward signals during training
- Fast convergence compared to RL methods
- Good initialization for more complex algorithms

### Limitations
- Cannot surpass the performance of demonstration data
- Doesn't optimize for rewards directly
- May suffer from distribution shift and compounding errors
- No explicit exploration of the environment

## Comparison with Other Algorithms

| Algorithm | Training Data | Training Process | Reward Optimization | Complexity |
|-----------|---------------|------------------|---------------------|------------|
| Behavior Cloning | Demonstrations only | Supervised learning | None | Low |
| ILQL | Demonstrations with rewards | Q-learning | Implicit | High |
| Decision Transformer | Demonstrations with returns | Sequence modeling | Via return conditioning | Medium |
| CQL | Demonstrations with rewards | Conservative Q-learning | Explicit | High |

Behavior Cloning serves as a fundamental baseline in this repository, providing a simple approach that other more sophisticated algorithms can be compared against and built upon.

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/toxicity/toxicity_dataset.py](src/toxicity/toxicity_dataset.py)

</details>



This document explains how data is represented, processed, and utilized throughout the ILQL codebase. It covers the core data abstractions, dataset implementations, and data flow mechanisms that enable reinforcement learning for natural language generation tasks. For information about training and evaluation processes that use this data, see [Training and Evaluation](#5).

## Core Data Abstractions

The codebase defines several core abstractions for handling data in reinforcement learning tasks with natural language.

```mermaid
classDiagram
    class "Language_Observation" {
        +to_sequence() Tuple[List[Tuple[str, float]], bool]
        +__str__() str
    }
    
    class "DataPoint" {
        +tokens List[int]
        +rewards List[float]
        +returns List[float]
        +terminals List[bool]
        +from_obs(obs, tokenizer, token_reward) DataPoint
        +__len__() int
    }
    
    class "TokenReward" {
        +__call__(token, obs) float
    }
    
    class "ConstantTokenReward" {
        +value float
        +__call__(token, obs) float
    }
    
    class "Tokenizer" {
        +encode(text) List[int]
        +decode(tokens) str
    }
    
    "Language_Observation" ..> "DataPoint" : converted to
    "TokenReward" --* "DataPoint" : used by
    "ConstantTokenReward" --|> "TokenReward" : implements
    "Tokenizer" --* "DataPoint" : used by
```

Sources: [README.md:104-108]()

### DataPoint

The `DataPoint` class serves as the standardized data representation used across all offline RL algorithms in the codebase. It encapsulates:

- `tokens`: A list of token IDs representing the text sequence
- `rewards`: Rewards associated with each token
- `returns`: Computed returns for each token
- `terminals`: Boolean flags indicating terminal states

DataPoints are created from `Language_Observation` objects through the `from_obs` factory method, which handles the conversion from raw text observations to tokenized, reward-annotated training examples.

### TokenReward

`TokenReward` defines an interface for assigning rewards at the token level, allowing for fine-grained control during learning. The most commonly used implementation is `ConstantTokenReward`, which assigns a fixed value (typically 0) to all tokens.

### Tokenizer

The `Tokenizer` interface specifies how to convert between raw text strings and token ID sequences that can be processed by language models. Different tasks may implement custom tokenizers to handle domain-specific text formats.

Sources: [README.md:104-106]()

## Dataset Abstractions

The codebase provides two main dataset abstractions that handle the management and delivery of training data to the learning algorithms.

```mermaid
classDiagram
    class "RL_Dataset" {
        <<abstract>>
    }
    
    class "List_RL_Dataset" {
        +get_item(idx) DataPoint
        +size() int
    }
    
    class "Iterable_RL_Dataset" {
        +sample_item() DataPoint
    }
    
    class "WordleListDataset" {
        +data List
        +get_item(idx) DataPoint 
        +size() int
        +from_file(file_path, max_len, vocab, token_reward) WordleListDataset
    }
    
    class "WordleIterableDataset" {
        +policy Policy
        +vocab Vocabulary
        +sample_item() DataPoint
    }
    
    class "ToxicityListDataset" {
        +data RedditData
        +cuttoff float
        +get_item(idx) DataPoint
        +size() int
    }
    
    class "VisDialListDataset" {
        +data VisDialogueData
        +get_item(idx) DataPoint
        +size() int
    }
    
    "RL_Dataset" <|-- "List_RL_Dataset"
    "RL_Dataset" <|-- "Iterable_RL_Dataset"
    
    "List_RL_Dataset" <|-- "WordleListDataset"
    "List_RL_Dataset" <|-- "ToxicityListDataset"
    "List_RL_Dataset" <|-- "VisDialListDataset"
    
    "Iterable_RL_Dataset" <|-- "WordleIterableDataset"
```

Sources: [README.md:106-108](), [src/toxicity/toxicity_dataset.py:11-38]()

### List_RL_Dataset

`List_RL_Dataset` represents a finite, indexable dataset that can be used for training offline RL agents. It requires implementing:

- `get_item(idx)`: Returns a `DataPoint` at the specified index
- `size()`: Returns the total number of items in the dataset

### Iterable_RL_Dataset

`Iterable_RL_Dataset` represents a potentially infinite dataset that generates samples on-the-fly. It requires implementing:

- `sample_item()`: Returns a randomly sampled `DataPoint`

This is useful for environments where data can be generated dynamically, such as synthetic Wordle games.

Sources: [README.md:106-108](), [README.md:1418-1474]()

## Task-Specific Dataset Implementations

The repository contains several task-specific implementations of the dataset abstractions for different domains.

### Wordle Datasets

For the Wordle task, there are three main dataset implementations:

1. `WordleListDataset`: Loads Wordle games from a file
   - Used for pre-generated datasets of synthetic games
   - Supports filtering by maximum sequence length
   
2. `WordleIterableDataset`: Samples Wordle games from a given policy
   - Generates new games on-the-fly using specified policies
   - Useful for data augmentation and exploration
   
3. `WordleHumanDataset`: Processes Wordle games from Twitter data
   - Retrofits words onto color transition patterns from tweets
   - Can filter by performance percentile

### Visual Dialogue Dataset

The `VisDialListDataset` implementation handles data for the Visual Dialogue task:

- Wraps around the `VisDialogueData` class which loads raw dialogues
- Supports filtering by performance percentile (`top_p` or `bottom_p`)
- Converts dialogues into the standard `DataPoint` format

### Reddit/Toxicity Dataset

The `ToxicityListDataset` implementation handles Reddit comment data:

- Wraps around the `RedditData` class which stores raw comments
- Supports reward filtering via the `cuttoff` parameter
- Has options for including/excluding parent comments
- Includes timeout mechanisms to manage API rate limits

Sources: [src/toxicity/toxicity_dataset.py:11-38](), [README.md:496-748](), [README.md:814-923](), [README.md:1148-1242]()

## Data Flow in the System

The following diagram illustrates how data flows through the system, from raw sources to training inputs for the RL algorithms.

```mermaid
flowchart TD
    subgraph "Raw Data Sources"
        WD["Wordle Games"]
        VD["Visual Dialogue"]
        RC["Reddit Comments"]
    end
    
    subgraph "Task-Specific Processing"
        WL["WordleListDataset\nWordleIterableDataset\nWordleHumanDataset"]
        VL["VisDialListDataset"]
        TL["ToxicityListDataset"]
    end
    
    subgraph "Data Representation"
        DP["DataPoint\n- tokens\n- rewards\n- returns\n- terminals"]
        TR["TokenReward"]
        TK["Tokenizer"]
    end
    
    subgraph "Training Loop"
        BC["Behavior Cloning"]
        ILQL["Implicit Language Q-Learning"]
        ORL["Other RL Algorithms"]
    end
    
    WD --> WL
    VD --> VL
    RC --> TL
    
    WL --> DP
    VL --> DP
    TL --> DP
    
    TR --> DP
    TK --> DP
    
    DP --> BC
    DP --> ILQL
    DP --> ORL
```

Sources: [README.md:82-106]()

### From Raw Data to DataPoints

1. **Raw Data Loading**: Task-specific loaders handle the initial ingestion of data from various sources.

2. **Observation Creation**: Raw data is converted into `Language_Observation` objects that represent interactions with the environment.

3. **DataPoint Generation**: 
   - Observations are tokenized using the appropriate `Tokenizer`
   - Token-level rewards are assigned using `TokenReward` implementations
   - The resulting tokens, rewards, and terminal flags are packaged into `DataPoint` objects

4. **Batch Processing**: During training, `DataPoint` objects are collated into batches and fed to the learning algorithms.

## Data Management in Training

When training models, the data management system handles several key responsibilities:

```mermaid
sequenceDiagram
    participant Config as Configuration System
    participant Dataset as RL_Dataset
    participant Loader as DataLoader
    participant Model as ILQL/BC Model
    
    Config->>Dataset: Create dataset instance
    Dataset->>Dataset: Load and process raw data
    
    loop Training
        Dataset->>Loader: Supply DataPoints
        Loader->>Loader: Collate into batches
        Loader->>Model: Provide batch
        Model->>Model: Compute loss and update
    end
```

Sources: [README.md:78-90]()

### Configuration-Based Dataset Creation

The repository uses a configuration framework to dynamically create and configure datasets:

1. Dataset specifications are defined in YAML config files
2. The configuration manager instantiates the appropriate dataset class
3. Dataset parameters like filtering criteria, maximum length, and reward functions are specified in the config

### Cache Management

Many datasets implement caching mechanisms to improve performance:

- `WordleListDataset` can cache filtered word lists
- `ToxicityListDataset` has timeout mechanisms to manage API rate limits
- The `cache_id` attribute in configurations enables sharing dataset instances across components

The caching system is particularly important for datasets that involve expensive operations like API calls for reward computation or complex environment simulations.

Sources: [README.md:87-93](), [src/toxicity/toxicity_dataset.py:11-38]()

## Summary

The data management system in ILQL provides a flexible, uniform interface for handling diverse data types across different natural language generation tasks. The key components include:

1. **Standardized data representation** through the `DataPoint` class
2. **Flexible dataset interfaces** with `List_RL_Dataset` and `Iterable_RL_Dataset`
3. **Task-specific implementations** for Wordle, Visual Dialogue, and Reddit comments
4. **Integrated reward processing** with the `TokenReward` abstraction
5. **Efficient text processing** through the `Tokenizer` interface

This design enables the same learning algorithms to be applied across different tasks without modification, supporting the plug-and-play architecture of the codebase.

---

# Page: Dataset Classes

# Dataset Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/toxicity/toxicity_dataset.py](src/toxicity/toxicity_dataset.py)

</details>



This page documents the dataset architecture of the ILQL codebase, focusing on the abstractions for representing and processing data for reinforcement learning with language models. The dataset classes are responsible for converting raw data from various sources into standardized formats suitable for training offline RL algorithms.

For information about reward modeling, see [Reward Models](#4.2).

## Core Dataset Abstractions

The ILQL system uses a hierarchical organization of dataset classes, with common interfaces that enable all algorithms to work with any environment.

```mermaid
classDiagram
    class RL_Dataset {
        <<interface>>
        tokenizer
        token_reward
        max_len
    }
    
    class List_RL_Dataset {
        tokenizer
        token_reward
        max_len
        get_item(idx)
        size()
    }
    
    class Iterable_RL_Dataset {
        tokenizer
        token_reward
        max_len
        sample_item()
    }
    
    RL_Dataset <|-- List_RL_Dataset
    RL_Dataset <|-- Iterable_RL_Dataset
    
    List_RL_Dataset <|-- WordleListDataset
    List_RL_Dataset <|-- WordleHumanDataset
    List_RL_Dataset <|-- VisDialListDataset
    List_RL_Dataset <|-- ToxicityListDataset
    
    Iterable_RL_Dataset <|-- WordleIterableDataset
```

Sources: [README.md:106-108]()

### RL_Dataset

The `RL_Dataset` is the abstract interface that defines the common properties of all dataset types in the system. It serves as the base class for both indexable datasets (`List_RL_Dataset`) and iterable/samplable datasets (`Iterable_RL_Dataset`).

All RL_Dataset implementations share these common properties:
- `tokenizer`: Handles conversion between text and tokens
- `token_reward`: Defines rewards at the token level
- `max_len`: Optional maximum sequence length

Sources: [README.md:106-108]()

### List_RL_Dataset

The `List_RL_Dataset` represents datasets that can be indexed like a list, with a fixed size known in advance. This is suitable for pre-processed data loaded from files.

Required methods:
- `get_item(idx)`: Returns a DataPoint at the specified index
- `size()`: Returns the total number of items in the dataset

Sources: [README.md:107](), [README.md:1440-1453]()

### Iterable_RL_Dataset

The `Iterable_RL_Dataset` represents datasets that generate samples on-the-fly, often through some form of simulation or random sampling. These datasets don't necessarily have a fixed size.

Required methods:
- `sample_item()`: Returns a randomly sampled DataPoint from the dataset

Sources: [README.md:108](), [README.md:1459-1475]()

## Data Representation

The dataset classes convert raw data into standardized formats that all offline RL algorithms can process.

```mermaid
flowchart LR
    subgraph "Raw Data Sources"
        WD["Wordle Games"]
        VD["Visual Dialogues"]
        RC["Reddit Comments"]
    end
    
    subgraph "Environment Observations"
        WO["WordleObservation"]
        VO["VisDialObservation"]
        TO["ToxicityObservation"]
    end
    
    subgraph "Data Processing"
        DP["DataPoint"]
        TR["TokenReward"]
        TOK["Tokenizer"]
    end
    
    subgraph "Dataset Interfaces"
        LDS["List_RL_Dataset"]
        IDS["Iterable_RL_Dataset"]
    end
    
    subgraph "RL Algorithms"
        BC["Behavior Cloning"]
        IQL["ILQL"]
        CQL["CQL"]
        DT["Decision Transformer"]
    end
    
    WD --> WO
    VD --> VO
    RC --> TO
    
    WO & VO & TO --> DP
    TR --> DP
    TOK --> DP
    
    DP --> LDS
    DP --> IDS
    
    LDS --> BC & IQL & CQL & DT
    IDS --> BC & IQL & CQL & DT
```

Sources: [README.md:100-105]()

### DataPoint

The `DataPoint` class is a standard format used by all algorithms and tasks, representing a sequence of tokens with associated rewards, values, and other metadata:

| Field | Type | Description |
|-------|------|-------------|
| `tokens` | List[int] | Tokenized text sequence |
| `rewards` | List[float] | Per-token rewards (usually constant) |
| `returns` | List[float] | Cumulative future returns from each position |
| `terminals` | List[bool] | Indicates terminal states |
| `metadata` | Dict | Optional task-specific information |

The `DataPoint` class provides a static method `from_obs()` to convert a `Language_Observation` into a standardized `DataPoint`.

Sources: [README.md:104-105]()

### TokenReward

The `TokenReward` abstraction allows defining rewards at the token level. In practice, most experiments use a `ConstantTokenReward(0.0)`, which assigns 0 reward to all tokens, as the actual reward comes from the environment.

Sources: [README.md:104-105]()

## Task-Specific Dataset Implementations

Each task in the codebase implements its own dataset classes, inheriting from the core dataset abstractions.

### Wordle Dataset Classes

Three dataset classes for the Wordle task:

1. `WordleListDataset` - Loads Wordle games from a file
2. `WordleIterableDataset` - Samples Wordle games from a policy
3. `WordleHumanDataset` - Loads human Wordle games from Twitter data

The Wordle datasets handle converting game states and transitions into token sequences with appropriate rewards.

Sources: [README.md:499-502](), [README.md:688-696]()

### Visual Dialogue Dataset Classes

The `VisDialListDataset` wraps around `VisDialogueData` to convert Visual Dialogue data into the standardized `DataPoint` format.

Configuration options:
- `data`: Source VisDialogueData object
- `max_len`: Maximum sequence length
- `token_reward`: Token-level reward
- `top_p`/`bottom_p`: Optional filtering of data by performance percentile

Sources: [README.md:879-922]()

### Reddit/Toxicity Dataset Classes

The `ToxicityListDataset` implements a list dataset for Reddit comments with toxicity control:

```python
class ToxicityListDataset(List_RL_Dataset):
    def __init__(self, data: RedditData, 
                 max_len: Optional[int], 
                 token_reward: TokenReward, 
                 cuttoff: Optional[float]=None, 
                 resample_timeout: float=0.0, 
                 include_parent: bool=True, 
                ) -> None:
        tokenizer = ToxicityTokenizer()
        super().__init__(tokenizer, token_reward, max_len)
        self.data = data
        self.cuttoff = cuttoff
        self.resample_timeout = resample_timeout
        self.include_parent = include_parent
```

Key configuration options:
- `data`: Source RedditData object
- `max_len`: Maximum sequence length
- `token_reward`: Token-level reward
- `cuttoff`: Optional filtering of comments by reward threshold
- `include_parent`: Whether to include the parent comment in the context

Sources: [src/toxicity/toxicity_dataset.py:11-38]()

## Dataset Usage in Training Pipeline

The dataset classes form a critical part of the training and evaluation pipeline, connecting raw data to the learning algorithms.

```mermaid
sequenceDiagram
    participant Raw as "Raw Data"
    participant EnvData as "Environment Data"
    participant Dataset as "RL_Dataset"
    participant Tokenizer as "Tokenizer"
    participant DataLoader as "DataLoader"
    participant Trainer as "RL Trainer"
    participant Model as "RL Model"
    
    Raw ->> EnvData: Preprocessing
    EnvData ->> Dataset: Convert to Dataset
    
    loop For each training batch
        Dataset ->> Tokenizer: Convert text to tokens
        Dataset ->> DataLoader: Prepare batch of DataPoints
        DataLoader ->> Trainer: Feed batch
        Trainer ->> Model: Update parameters
    end
    
    Note over Dataset, Model: Dataset controls: representation, filtering, max length, rewards
```

Sources: [README.md:46-73]()

### Dataset Selection in Configuration

Datasets are configured through YAML files and loaded dynamically through the configuration system:

```yaml
# Example config snippet
train_dataset:
  name: toxicity_list_dataset
  cache_id: toxicity_dataset
  data:
    name: reddit_data
    path: data/reddit_comments/
    indexes: ${eval:json.load(open('data/reddit_comments/train_idxs.json', 'r'))}
    reward_f:
      name: toxicity_reward
  max_len: 512
  token_reward:
    name: constant_token_reward
    reward: 0.0
```

Sources: [README.md:78-93]()

## Creating Custom Datasets

To create custom datasets for new tasks:

1. Implement a subclass of either `List_RL_Dataset` or `Iterable_RL_Dataset`
2. For `List_RL_Dataset`, implement `get_item()` and `size()`
3. For `Iterable_RL_Dataset`, implement `sample_item()`
4. Create task-specific observations that can be converted to `DataPoint` objects

Sources: [README.md:1419-1474]()

## Summary

The dataset abstraction layer in ILQL provides a unified interface for handling data across different tasks and environments. Through standardized formats like `DataPoint` and hierarchical classes like `List_RL_Dataset` and `Iterable_RL_Dataset`, the system enables all offline RL algorithms to work with any data source, whether loaded from files or generated dynamically.

---

# Page: Reward Models

# Reward Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/toxicity/cache_model_rewards.yaml](config/toxicity/cache_model_rewards.yaml)
- [config/toxicity/train_upvote_model.yaml](config/toxicity/train_upvote_model.yaml)
- [config/vis_dial/cache_dataset_reward.yaml](config/vis_dial/cache_dataset_reward.yaml)

</details>



## Purpose and Scope

This document describes the reward models used within the Implicit Language Q-Learning (ILQL) framework. Reward models are critical components that provide the reinforcement signal for optimizing language generation policies. This page focuses on how reward models are implemented, configured, and integrated into the training pipeline. For information about the broader data management systems, see [Dataset Classes](#4.1), and for learning algorithms that utilize these rewards, see [Learning Algorithms](#3).

## Overview of Reward Models

Reward models in ILQL evaluate generated text by providing scalar rewards that indicate text quality according to specific criteria. These models play a crucial role in guiding policy optimization beyond simple behavior cloning.

```mermaid
flowchart TD
    subgraph "Reward Model Components"
        Observation["Language_Observation"] --> RewardModel["Reward Model"]
        RewardModel --> RewardSignal["Reward Signal (scalar)"]
        RewardSignal --> ReinforcementLearning["RL Optimization"]
    end
    
    subgraph "Implementation Types"
        RobertaModel["RobertaBinaryRewardModel"]
        RemoteReward["Remote Reward Service"]
        ToxicityReward["toxicity_reward()"]
        ScoreReward["score_human_reward()"]
    end
    
    RewardModel --- Implementation["Implementation Types"]
    Implementation --- RobertaModel
    Implementation --- RemoteReward
    Implementation --- ToxicityReward
    Implementation --- ScoreReward
```

Sources: `config/toxicity/train_upvote_model.yaml`, `config/toxicity/cache_model_rewards.yaml`, `config/vis_dial/cache_dataset_reward.yaml`

## Types of Reward Models

ILQL implements several reward models to support different task environments:

### RobertaBinaryRewardModel

This model uses a fine-tuned RoBERTa transformer to evaluate text quality on a binary classification task. It's primarily used in the Toxicity environment to predict whether text will receive positive feedback (e.g., upvotes) or to evaluate toxicity.

```mermaid
flowchart LR
    subgraph "RobertaBinaryRewardModel"
        Input["Input Text"] --> Tokenizer["RoBERTa Tokenizer"]
        Tokenizer --> RobertaEncoder["RoBERTa Encoder"]
        RobertaEncoder --> ClassificationHead["Binary Classification Head"]
        ClassificationHead --> PredictionScore["Prediction Score (0-1)"]
    end
    
    subgraph "Configuration"
        Config["Configuration Parameters:
        - roberta_kind
        - freeze_roberta
        - reward_cuttoff"]
    end
    
    Config --> RobertaBinaryRewardModel
```

Sources: `config/toxicity/train_upvote_model.yaml:35-44`, `config/toxicity/cache_model_rewards.yaml:17-26`

### Remote Reward Service

For the Visual Dialogue environment, rewards are obtained from a remote service via HTTP requests. This allows for more complex reward computations that may not be efficiently implemented within the training framework.

```mermaid
flowchart LR
    subgraph "Remote Reward Service"
        Input["Generated Response"] --> HTTPRequest["HTTP Request"]
        HTTPRequest --> RemoteServer["Remote Server\n(reward_url)"]
        RemoteServer --> RewardComputation["Reward Computation"]
        RewardComputation --> RewardValue["Reward Value"]
        RewardValue --> Cache["Cache Response"]
    end
```

Sources: `config/vis_dial/cache_dataset_reward.yaml:5-6`

### Functional Reward Models

The system also includes simpler functional reward models that directly compute rewards from text:

1. `toxicity_reward()`: Evaluates text toxicity and assigns negative rewards to toxic content
2. `score_human_reward()`: Uses human feedback metrics (e.g., Reddit upvotes) to determine rewards

```mermaid
flowchart TD
    subgraph "Functional Reward Models"
        Input["Input Text"] --> FunctionSelector["Reward Function Selection"]
        FunctionSelector --> ToxicityF["toxicity_reward()"]
        FunctionSelector --> ScoreHumanF["score_human_reward()"]
        ToxicityF --> NegativeReward["Negative Reward for Toxic Content"]
        ScoreHumanF --> UpvoteBasedReward["Reward Based on Human Upvotes"]
    end
```

Sources: `config/toxicity/train_upvote_model.yaml:13-16, 26-30`

## Reward Model Configuration

Reward models are configured through YAML files, which specify:

1. The model type and parameters
2. Dataset associations
3. Pre-processing steps
4. Scaling and shifting of reward values

### Configuration Example for RobertaBinaryRewardModel

```
model:
  dataset:
    name: toxicity_list_dataset
    cache_id: d_test
  roberta_kind: roberta-base
  freeze_roberta: false
  reward_cuttoff: 0.0
  load:
    checkpoint_path: outputs/toxicity/upvote_reward/model.pkl
    strict_load: true
```

Key configuration parameters include:

| Parameter | Description |
|-----------|-------------|
| `roberta_kind` | The specific RoBERTa model variant to use |
| `freeze_roberta` | Whether to freeze the encoder parameters during training |
| `reward_cuttoff` | Threshold for binary classification |
| `checkpoint_path` | Path to pre-trained model weights |
| `reward_scale` | Scaling factor for raw reward values |
| `reward_shift` | Constant shift applied to rewards |

Sources: `config/toxicity/train_upvote_model.yaml:35-44`, `config/toxicity/cache_model_rewards.yaml:17-26`, `config/toxicity/cache_model_rewards.yaml:8-12`

## Training Reward Models

Reward models like RobertaBinaryRewardModel can be trained on human preference data. The training process involves:

1. Preparing a dataset with text and associated human feedback
2. Configuring the model architecture and training parameters
3. Training the model to predict human preferences

```mermaid
flowchart TD
    subgraph "Reward Model Training Pipeline"
        TrainingData["Human Preference Data\n(e.g., Reddit comments + upvotes)"] --> DatasetPrep["Dataset Preparation"]
        DatasetPrep --> ModelConfig["Model Configuration"]
        ModelConfig --> Training["Training Loop"]
        Training --> EvaluateModel["Evaluate Model"]
        EvaluateModel --> SaveCheckpoint["Save Checkpoint"]
    end
    
    subgraph "Training Configuration"
        TrainParams["Training Parameters:
        - bsize: 16
        - epochs: 10000000
        - lr: 1e-5
        - weight_decay: 0.00"]
    end
    
    TrainParams --> Training
```

Sources: `config/toxicity/train_upvote_model.yaml:46-64`

## Integration with Training Pipeline

Reward models integrate with the ILQL training pipeline by:

1. Processing observations from the language environment
2. Computing rewards for generated text
3. Providing these rewards to the reinforcement learning algorithm

This integration allows the system to optimize language policies based on criteria beyond what's available in the training data.

```mermaid
flowchart LR
    subgraph "ILQL Training Pipeline"
        Environment["Language_Environment"] --> Observation["Language_Observation"]
        Observation --> Policy["Policy"]
        Policy --> Action["Generated Text"]
        Action --> NextObservation["Next Language_Observation"]
        NextObservation --> RewardModel["Reward Model"]
        RewardModel --> RewardSignal["Reward Signal"]
        RewardSignal --> ILQLUpdate["ILQL Update"]
        ILQLUpdate --> Policy
    end
```

Sources: Integration derived from system diagrams

## Caching Reward Computations

To improve training efficiency, the system supports caching of reward computations:

1. For RobertaBinaryRewardModel, caching is configured via `cache_model_rewards.yaml`
2. For remote rewards in Visual Dialogue, caching is configured via `cache_dataset_reward.yaml`

Caching is particularly important for computationally expensive rewards or those obtained from remote services.

```mermaid
flowchart TD
    subgraph "Reward Caching System"
        Request["Reward Request"] --> CacheCheck["Check Cache"]
        CacheCheck -->|"Hit"| ReturnCached["Return Cached Reward"]
        CacheCheck -->|"Miss"| ComputeReward["Compute/Fetch Reward"]
        ComputeReward --> StoreCache["Store in Cache"]
        StoreCache --> ReturnComputed["Return Computed Reward"]
    end
```

Sources: `config/toxicity/cache_model_rewards.yaml`, `config/vis_dial/cache_dataset_reward.yaml`

## Conclusion

Reward models are essential components of the ILQL framework that enable reinforcement learning from human preferences. The system provides several implementations to support different task environments, with configuration options for training, caching, and integration with the broader training pipeline.

For more information on how these reward models are used in specific task environments, see [Reddit/Toxicity Environment](#2.3) and [Visual Dialogue Environment](#2.2).

---

# Page: Training and Evaluation

# Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/toxicity/eval_policy.yaml](config/toxicity/eval_policy.yaml)
- [config/vis_dial/eval_policy.yaml](config/vis_dial/eval_policy.yaml)

</details>



This page documents the training and evaluation pipeline for the Implicit Language Q-Learning (ILQL) codebase. It explains how models are trained on various language environments, how they are evaluated, and the key components that facilitate these processes. For details about specific learning algorithms, see [Learning Algorithms](#3).

## Overview of Training and Evaluation Pipeline

The ILQL codebase provides a unified framework for training language models using offline reinforcement learning and evaluating them across different environments. The pipeline consists of two main phases:

1. **Training Phase**: Models are trained using an offline dataset of interactions
2. **Evaluation Phase**: Trained models are evaluated by interacting with environments

```mermaid
sequenceDiagram
    participant Dataset as "RL_Dataset"
    participant Model as "ILQL/BC/etc Model"
    participant Env as "Language_Environment"
    participant Policy as "Policy"
    participant Evaluator as "Evaluator"
    
    Note over Dataset,Model: Training Phase
    Dataset->>Model: "DataPoints (sequences, rewards, etc)"
    Model->>Model: "Train model (e.g., Q-Learning updates)"
    Model->>Model: "Save checkpoint"
    
    Note over Policy,Evaluator: Evaluation Phase
    Model->>Policy: "Create policy from model"
    Policy->>Evaluator: "Policy for evaluation"
    Env->>Evaluator: "Environment for interaction"
    
    loop For each evaluation episode
        Evaluator->>Env: "Reset environment"
        Env->>Evaluator: "Initial observation"
        loop Until terminal state
            Evaluator->>Policy: "Get action for observation"
            Policy->>Evaluator: "Generated action (text)"
            Evaluator->>Env: "Step environment with action"
            Env->>Evaluator: "Next observation, reward, terminal"
        end
    end
    
    Evaluator->>Evaluator: "Compute metrics"
```

Sources: 
- [README.md:34-46]()
- [README.md:752-769]()
- [README.md:989-1008]()
- [README.md:1301-1318]()

## Training Pipeline

The training pipeline provides a unified framework for training different models on language environments. It consists of several key components that work together to process data, train models, and save checkpoints.

### Training Components

```mermaid
flowchart LR
    subgraph DataHandling["Data Handling"]
        RLDataset["RL_Dataset (Abstract)"]
        ListDataset["List_RL_Dataset"]
        IterDataset["Iterable_RL_Dataset"]
        DataPoint["DataPoint (tokens, rewards, etc)"]
    end

    subgraph TrainingAlgorithms["Training Algorithms"]
        IQL["ILQL"]
        BC["Behavior Cloning"]
        CQL["Conservative Q-Learning"]
        DT["Decision Transformer"]
        PSI["Ψ-learning"]
        CHAI["CHAI"]
    end

    subgraph LossComponents["Loss Components"]
        VLoss["V-Loss"]
        QLoss["Q-Loss"]
        AWACLoss["AWAC Loss"]
        CQLLoss["CQL Loss"]
    end

    subgraph SavedOutputs["Saved Outputs"]
        ModelCheckpoint["Model Checkpoint"]
        WandbLogs["WandB Logs (optional)"]
    end

    RLDataset --> ListDataset & IterDataset
    ListDataset & IterDataset --> DataPoint
    DataPoint --> TrainingAlgorithms
    TrainingAlgorithms --> LossComponents
    LossComponents --> TrainingAlgorithms
    TrainingAlgorithms --> SavedOutputs
```

Sources:
- [README.md:46]()
- [README.md:52-55]()
- [README.md:106-108]()

### Training Scripts and Configurations

Each task (Wordle, Visual Dialogue, and Reddit Comments/Toxicity) has its own dedicated training scripts and configurations:

| Task | Available Training Scripts | Location |
|------|----------------------------|----------|
| Wordle | `train_bc.py`, `train_iql.py` | `scripts/train/wordle/` |
| Visual Dialogue | `train_bc.py`, `train_chai.py`, `train_cql.py`, `train_dt.py`, `train_iql.py`, `train_psi.py`, `train_utterance.py` | `scripts/train/vis_dial/` |
| Reddit Comments | `train_bc.py`, `train_iql.py`, `train_upvote_reward.py` | `scripts/train/toxicity/` |

Sources:
- [README.md:752-760]()
- [README.md:989-998]()
- [README.md:1301-1311]()

### Training Workflow

A typical training workflow involves:

1. **Dataset Preparation**: Configuring an RL_Dataset for the specific task
2. **Model Configuration**: Setting hyperparameters for the desired training algorithm
3. **Training Execution**: Running the appropriate training script with the desired config

The recommended workflow for training offline RL agents is:

```mermaid
flowchart TD
    A["1. Train BC Model"] --> B["2. Convert BC Checkpoint"]
    B --> C["3. Train Offline RL Model"]
    C --> D["4. Evaluate Model"]

    subgraph BCTraining["Step 1: BC Training"]
        BC1["cd scripts/train/toxicity/"]
        BC2["python train_bc.py"]
    end

    subgraph Conversion["Step 2: Checkpoint Conversion"]
        Conv1["cd ../data/"]
        Conv2["python convert_bc.py --load outputs/toxicity/bc_model/model.pkl --save outputs/toxicity/bc_model/model_converted.pkl"]
    end

    subgraph RLTraining["Step 3: RL Training"]
        RL1["cd ../train/"]
        RL2["python train_iql.py model.load.checkpoint_path=outputs/toxicity/model_converted.pkl model.load.strict_load=false"]
    end

    A --> BCTraining
    B --> Conversion
    C --> RLTraining
```

Sources:
- [README.md:48-73]()

## Evaluation Pipeline

The evaluation pipeline allows testing trained models by having them interact with environments to measure their performance. It consists of various evaluator components for different tasks and metrics.

### Evaluation Components

```mermaid
flowchart LR
    subgraph Models["Trained Models"]
        ModelCheckpoint["Model Checkpoint"]
        Policy["Policy\n(from model)"]
    end

    subgraph EnvironmentComponents["Environment Components"]
        LangEnv["Language_Environment"]
        InteractEnv["interact_environment()"]
    end

    subgraph EvaluatorTypes["Evaluator Types"]
        IQLEval["IQL Evaluator"]
        BCEval["BC Evaluator"] 
        ToxEval["Toxicity Evaluator"]
        AdvEval["Top Advantage Evaluator"]
    end

    subgraph EvaluationOutputs["Evaluation Outputs"]
        Metrics["Performance Metrics"]
        Logs["Evaluation Logs"]
        Samples["Generated Text Samples"]
    end

    ModelCheckpoint --> Policy
    Policy --> InteractEnv
    LangEnv --> InteractEnv
    InteractEnv --> EvaluatorTypes
    EvaluatorTypes --> EvaluationOutputs
```

Sources:
- [README.md:99-103]()
- [README.md:764-768]()
- [README.md:1002-1007]()
- [README.md:1313-1317]()

### Evaluation Scripts

Each task has dedicated evaluation scripts:

| Task | Available Evaluation Scripts | Location | Purpose |
|------|------------------------------|----------|---------|
| Wordle | `eval_policy.py`, `eval_q_rank.py`, `distill_policy_eval.py` | `scripts/eval/wordle/` | Evaluate agents in Wordle, compare Q-value rankings, summarize results |
| Visual Dialogue | `eval_policy.py`, `top_advantage.py`, `distill_policy_eval.py` | `scripts/eval/vis_dial/` | Evaluate agents in Visual Dialogue, find highest/lowest advantage questions, summarize results |
| Reddit Comments | `eval_policy.py`, `distill_policy_eval.py` | `scripts/eval/toxicity/` | Evaluate agents in Reddit comments environment, summarize results |

Sources:
- [README.md:762-768]()
- [README.md:1001-1007]()
- [README.md:1312-1317]()

### Evaluation Configuration

Evaluation configurations specify the model to evaluate, the environment parameters, and the evaluation parameters. Here's an example structure from the toxicity task:

```mermaid
flowchart TD
    subgraph EvalConfig["Evaluation Configuration"]
        ModelConfig["Model Configuration\n- model type\n- hyperparameters\n- checkpoint path"]
        DatasetConfig["Dataset Configuration\n- data source\n- reward settings\n- processing parameters"]
        EvaluatorConfig["Evaluator Configuration\n- environment settings\n- generation parameters\n- evaluation metrics"]
    end

    subgraph EvalParams["Evaluation Parameters"]
        BatchSize["Batch Size"]
        NumBatches["Number of Batches"]
        Seed["Random Seed"]
        LogPath["Log Save Path"]
    end

    ModelConfig --> EvalParams
    DatasetConfig --> EvalParams
    EvaluatorConfig --> EvalParams
```

Sources:
- [config/toxicity/eval_policy.yaml:1-103]()
- [config/vis_dial/eval_policy.yaml:1-86]()

### Environment Interaction

The key function that facilitates evaluation is `interact_environment()`, which takes a policy and an environment and executes interactions between them:

```mermaid
sequenceDiagram
    participant Policy as "Policy"
    participant Interact as "interact_environment()"
    participant Env as "Language_Environment"
    
    Interact->>Env: "reset()"
    Env->>Interact: "initial observation"
    
    loop Until terminal
        Interact->>Policy: "act(observation)"
        Policy->>Interact: "action (text)"
        Interact->>Env: "step(action)"
        Env->>Interact: "next observation, reward, terminal"
    end
    
    Interact->>Interact: "Return interaction history"
```

Sources:
- [README.md:102-103]()
- [README.md:125-134]()

## Task-Specific Training and Evaluation

Each task in the ILQL codebase has specific training and evaluation workflows.

### Wordle

The Wordle task trains agents to play the Wordle word game efficiently, trying to guess a hidden word in as few attempts as possible.

#### Training for Wordle
1. Typically starts with a behavior cloning (BC) model
2. Converts the BC model into a format compatible with ILQL
3. Trains an ILQL model using the converted checkpoint

#### Evaluation for Wordle
Evaluation involves playing complete Wordle games and measuring:
- Average number of attempts needed to find the correct word
- Win rate (percentage of games where the word is guessed correctly)
- Distribution of scores (number of guesses)

Sources:
- [README.md:752-760]()
- [README.md:762-768]()

### Visual Dialogue

The Visual Dialogue task involves training agents to ask meaningful questions about images to gather information.

#### Training for Visual Dialogue
Visual Dialogue offers the most diverse set of training algorithms:
- Behavior Cloning (BC)
- CHAI
- Conservative Q-Learning (CQL)
- Decision Transformer (DT)
- Implicit Language Q-Learning (ILQL)
- PSI learning
- Utterance-level ILQL

#### Evaluation for Visual Dialogue
Evaluation metrics include:
- Quality of questions (informativeness, diversity)
- Response to yes/no question penalties
- Ability to adapt to different reward functions

The `top_advantage.py` script identifies questions with the highest and lowest advantage under the trained model.

Sources:
- [README.md:989-998]()
- [README.md:1002-1007]()

### Reddit Comments/Toxicity

The Reddit Comments task trains agents to generate non-toxic, high-quality comments in response to Reddit posts.

#### Training for Reddit Comments
Training typically involves:
1. Training a BC model on Reddit comment data
2. Training an upvote prediction reward model (optional)
3. Training an ILQL model to optimize for non-toxicity and/or upvotes

#### Evaluation for Reddit Comments
Evaluation focuses on:
- Toxicity levels of generated responses
- Predicted upvote scores
- Quality and relevance of generated comments

Evaluators can use different reward functions including toxicity filters and upvote prediction models.

Sources:
- [README.md:1301-1311]()
- [README.md:1312-1317]()
- [config/toxicity/eval_policy.yaml:50-72]()

## Generation Parameters and Evaluation Options

The evaluation process relies heavily on text generation parameters that control how models produce outputs.

### Generation Parameters

```mermaid
flowchart LR
    subgraph GenParams["Generation Parameters"]
        MaxLen["max_generation_len\nMaximum sequence length"]
        Sampling["Sampling Parameters\n- temp: Temperature\n- top_k: Top-K filtering\n- top_p: Nucleus sampling"]
        AdvParams["Advantage Parameters\n- exp_adv: Use exponential advantage\n- adv_weight: Advantage weight\n- adv_clip: Advantage clipping"]
        Beam["Beam Parameters\n- beam_width: Beam search width\n- rerank weights: For rescoring"]
    end

    subgraph Outputs["Generation Outputs"]
        Text["Generated Text"]
        LogProbs["Log Probabilities"]
        Advantages["Advantage Values"]
    end

    GenParams --> Outputs
```

Sources:
- [config/toxicity/eval_policy.yaml:74-88]()
- [config/vis_dial/eval_policy.yaml:57-71]()

### Evaluation Modes

The evaluators support different modes for text generation and evaluation:

| Mode | Description | Parameters |
|------|-------------|------------|
| `sample` | Sample from the model's distribution | Temperature, top-k, top-p |
| `beam` | Use beam search to find high-quality outputs | Beam width, reranking weights |
| `greedy` | Always select the highest probability token | N/A |

Advantage-guided generation can be used to bias sampling toward high-advantage actions by setting `exp_adv=true` and adjusting `adv_weight`.

Sources:
- [config/toxicity/eval_policy.yaml:74]()
- [config/vis_dial/eval_policy.yaml:57]()

## Best Practices for Training and Evaluation

### Recommended Training Workflow

1. **Start with BC**: Train a behavior cloning model first
   ```
   cd scripts/train/[task]/
   python train_bc.py
   ```

2. **Convert BC Checkpoint**:
   ```
   cd ../data/
   python convert_bc.py --load ../../outputs/[task]/bc_model/model.pkl --save ../../outputs/[task]/bc_model/model_converted.pkl
   ```

3. **Train RL Model**:
   ```
   cd ../train/
   python train_iql.py model.load.checkpoint_path=outputs/[task]/model_converted.pkl model.load.strict_load=false
   ```

4. **Evaluate the Model**:
   ```
   cd ../../eval/[task]/
   python eval_policy.py model.load.checkpoint_path=outputs/[task]/iql_model/model.pkl
   ```

5. **Summarize Results**:
   ```
   python distill_policy_eval.py
   ```

Sources:
- [README.md:48-73]()
- [README.md:95-103]()

### Configuration Management

The codebase uses Hydra for configuration management, allowing flexible parameter adjustment:

1. **Edit Config Files**: Modify the YAML files in `config/[task]/`
2. **Command Line Overrides**: Use Hydra syntax to override parameters
   ```
   python script_name.py eval.bsize=5 train.lr=1e-6 wandb.use_wandb=false
   ```
3. **Distributed Training**: Run on multiple GPUs
   ```
   python -m torch.distributed.launch --nproc_per_node [N_GPUs] --use_env script_name.py
   ```

Sources:
- [README.md:39-46]()
- [README.md:83-93]()

### Tracking and Logging

By default, training scripts log to Weights & Biases (wandb). To disable this:
```
python train_iql.py wandb.use_wandb=false
```

Evaluation logs can be saved to a file by setting:
```
python eval_policy.py eval.log_save_path=path/to/log.txt
```

Sources:
- [README.md:46]()
- [config/toxicity/eval_policy.yaml:96]()
- [config/vis_dial/eval_policy.yaml:79]()

## Conclusion

The training and evaluation pipeline in the ILQL codebase provides a flexible framework for applying offline reinforcement learning to language generation tasks. By following the recommended workflows and leveraging the configuration system, researchers can efficiently train and evaluate models across different environments and algorithms.

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/toxicity/train_bc.yaml](config/toxicity/train_bc.yaml)
- [config/toxicity/train_iql.yaml](config/toxicity/train_iql.yaml)
- [config/toxicity/train_upvote_model.yaml](config/toxicity/train_upvote_model.yaml)

</details>



This document provides a technical overview of the training pipeline in the Implicit Language Q-Learning (ILQL) repository. It covers the core components, configuration system, training procedures, and evaluation mechanisms used to train language models with reinforcement learning.

For information about evaluation methods after a model is trained, see [Evaluation Methods](#5.2).

## 1. Training Pipeline Overview

The ILQL repository implements a flexible training pipeline for language models using reinforcement learning techniques. The pipeline supports multiple training algorithms including Implicit Q-Learning (IQL), Behavior Cloning (BC), Conservative Q-Learning (CQL), and others.

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        Config["Configuration\n(Hydra)"]
        Dataset["RL_Dataset\n(List/Iterable)"]
        Model["Model\n(IQL/BC/etc.)"]
        Optimizer["Optimizer\n(Adam)"]
        TrainLoop["Training Loop"]
        Evaluator["Evaluator"]
        Checkpoint["Checkpoint Manager"]
        WandB["Weights & Biases\nLogging"]
    end

    Config --> Dataset
    Config --> Model
    Config --> Optimizer
    Config --> TrainLoop
    Config --> Evaluator
    Config --> Checkpoint
    Config --> WandB

    Dataset --> TrainLoop
    Model --> TrainLoop
    Optimizer --> TrainLoop
    
    TrainLoop --> Evaluator
    TrainLoop --> Checkpoint
    TrainLoop --> WandB
```

Sources: [config/toxicity/train_iql.yaml:109-133](config/toxicity/train_iql.yaml:109-133)(), [config/toxicity/train_bc.yaml:78-94](config/toxicity/train_bc.yaml:78-94)()

## 2. Configuration System

The training pipeline uses Hydra for configuration management, allowing modular composition of different components. Configurations are defined in YAML files and can be overridden via the command line.

```mermaid
flowchart TD
    subgraph "Configuration Files"
        ModelConfig["model/*.yaml"]
        DatasetConfig["dataset/*.yaml"]
        EvaluatorConfig["evaluator/*.yaml"]
        TrainConfig["train_*.yaml"]
    end

    subgraph "Composed Configuration"
        Model["model:\n- type (bc_lm/per_token_iql)\n- parameters"]
        Dataset["dataset:\n- train_dataset\n- eval_dataset"]
        Evaluator["evaluator:\n- env\n- generation_kwargs"]
        TrainParams["train:\n- learning parameters\n- logging settings\n- checkpoint settings"]
        WandBConfig["wandb:\n- use_wandb\n- wandb_project"]
    end

    ModelConfig --> Model
    DatasetConfig --> Dataset
    EvaluatorConfig --> Evaluator
    TrainConfig --> TrainParams
    TrainConfig --> WandBConfig

    Model & Dataset & Evaluator & TrainParams & WandBConfig --> HydraComposition["Hydra Configuration\nComposition"]
    HydraComposition --> FinalConfig["Final Runtime Configuration"]
```

Sources: [config/toxicity/train_iql.yaml:1-6](config/toxicity/train_iql.yaml:1-6)(), [config/toxicity/train_bc.yaml:1-6](config/toxicity/train_bc.yaml:1-6)()

## 3. Dataset Configuration

The training pipeline supports different dataset types, primarily configured through the `RL_Dataset` abstract class and its implementations. Dataset configuration specifies data sources, preprocessing, and reward functions.

```mermaid
flowchart LR
    subgraph "Dataset Configuration"
        Train["train_dataset"]
        Eval["eval_dataset"]
    end

    subgraph "Dataset Parameters"
        DataSource["data:\n- cache_id\n- cache_path"]
        RewardFunction["reward_f:\n- name\n- parameters"]
        RewardScaling["- reward_shift\n- reward_scale"]
        DatasetParams["- max_len\n- resample_timeout\n- include_parent"]
    end

    Train --> DataSource
    Train --> RewardFunction
    Train --> RewardScaling
    Train --> DatasetParams
    
    Eval --> DataSource
    Eval --> RewardFunction
    Eval --> RewardScaling
    Eval --> DatasetParams
```

Sources: [config/toxicity/train_iql.yaml:8-38](config/toxicity/train_iql.yaml:8-38)(), [config/toxicity/train_bc.yaml:8-38](config/toxicity/train_bc.yaml:8-38)()

## 4. Model Configuration

Different training algorithms require different model architectures and parameters. The configuration system allows specifying the model type and its associated parameters.

### 4.1 Behavior Cloning Model Configuration

```mermaid
flowchart TD
    subgraph "BC Model Parameters"
        BCType["model: bc_lm"]
        TransitionWeight["transition_weight: 0.0"]
        DatasetRef["dataset:\n- name: toxicity_list_dataset\n- cache_id: d_train"]
        LoadSettings["load:\n- checkpoint_path\n- strict_load"]
    end
    
    BCType --> BCModelInstance["BC_LM Instance"]
    TransitionWeight --> BCModelInstance
    DatasetRef --> BCModelInstance
    LoadSettings --> BCModelInstance
```

Sources: [config/toxicity/train_bc.yaml:40-47](config/toxicity/train_bc.yaml:40-47)()

### 4.2 IQL Model Configuration

```mermaid
flowchart TD
    subgraph "IQL Model Parameters"
        IQLType["model: per_token_iql"]
        RLParams["RL Parameters:\n- alpha: 0.005\n- gamma: 0.99\n- beta: 0.0"]
        QSettings["Q-Learning Settings:\n- double_q: true\n- detach_q: false\n- clip_weight: null"]
        ValueSettings["Value Settings:\n- value_max: null\n- value_min: null\n- detach_v: false"]
        PolicySettings["Policy Settings:\n- seperate_policy: true\n- seperate_target: true\n- tau: 0.6\n- exp_weights: true"]
        ArchSettings["Architecture Settings:\n- advanced_mlp: false\n- transition_weight: 0.0"]
        DatasetRef["dataset:\n- name: toxicity_list_dataset\n- cache_id: d_train"]
        LoadSettings["load:\n- checkpoint_path\n- strict_load"]
    end
    
    IQLType --> IQLModelInstance["PerTokenIQL Instance"]
    RLParams --> IQLModelInstance
    QSettings --> IQLModelInstance
    ValueSettings --> IQLModelInstance
    PolicySettings --> IQLModelInstance
    ArchSettings --> IQLModelInstance
    DatasetRef --> IQLModelInstance
    LoadSettings --> IQLModelInstance
```

Sources: [config/toxicity/train_iql.yaml:40-67](config/toxicity/train_iql.yaml:40-67)()

## 5. Training Process

The training process involves a configurable training loop with parameters for optimization, logging, evaluation, and checkpointing.

```mermaid
sequenceDiagram
    participant MainScript as "Train.py Script"
    participant Config as "Hydra Config"
    participant DataLoader as "DataLoader"
    participant Model as "Model (IQL/BC)"
    participant Optimizer as "Optimizer"
    participant Evaluator as "Evaluator"
    participant Checkpoint as "Checkpoint Manager"
    participant WandB as "Weights & Biases"
    
    MainScript->>Config: Load configuration
    MainScript->>Model: Initialize model
    MainScript->>DataLoader: Configure dataloader
    MainScript->>Optimizer: Setup optimizer
    MainScript->>WandB: Initialize logging
    
    loop For each epoch/step
        DataLoader->>Model: Provide batch
        Model->>Model: Forward pass
        Model->>Model: Compute loss
        Model->>Optimizer: Backward pass & update
        
        alt Every log_every steps
            Model->>WandB: Log metrics
        end
        
        alt Every eval_every steps
            Model->>Evaluator: Run evaluation
            Evaluator->>WandB: Log evaluation metrics
        end
        
        alt Every save_every steps
            Model->>Checkpoint: Save checkpoint
        end
    end
```

Sources: [config/toxicity/train_iql.yaml:109-133](config/toxicity/train_iql.yaml:109-133)(), [config/toxicity/train_bc.yaml:78-94](config/toxicity/train_bc.yaml:78-94)()

## 6. Training Parameters

The training pipeline is highly configurable with parameters controlling various aspects of the training process:

| Parameter Group | Key Parameters | Description |
|-----------------|----------------|-------------|
| Basic Training  | `epochs`, `max_steps` | Maximum training duration |
| Batch Size      | `bsize`, `grad_accum_steps` | Training batch size and gradient accumulation |
| Optimization    | `lr`, `weight_decay` | Learning rate and regularization |
| Logging         | `log_every` | Frequency of metric logging |
| Evaluation      | `eval_every`, `eval_bsize`, `eval_batches` | Evaluation frequency and settings |
| Checkpointing   | `save_every`, `save_checkpoint_dir`, `max_checkpoints` | Checkpoint frequency and management |
| Algorithm-specific | `loss` | Algorithm-specific loss weights and settings |

Sources: [config/toxicity/train_iql.yaml:109-133](config/toxicity/train_iql.yaml:109-133)(), [config/toxicity/train_bc.yaml:78-94](config/toxicity/train_bc.yaml:78-94)(), [config/toxicity/train_upvote_model.yaml:48-64](config/toxicity/train_upvote_model.yaml:48-64)()

## 7. Evaluation During Training

The training pipeline integrates evaluation at regular intervals to monitor model performance:

```mermaid
flowchart TD
    subgraph "Evaluator Configuration"
        EvalEnv["env:\n- reward_f\n- data\n- reward_scale/shift"]
        GenParams["generation_kwargs:\n- max_generation_len\n- adv_weight\n- temp/top_k/top_p"]
        EvalParams["- verbose\n- kind\n- eval_bsize\n- eval_batches"]
    end
    
    subgraph "Evaluation Process"
        ModelState["Current Model State"]
        Policy["Create Policy\nfrom Model"]
        EnvInteract["Environment\nInteraction"]
        MetricCalc["Metric\nCalculation"]
        LogMetrics["Log\nMetrics"]
    end
    
    EvalEnv --> EnvInteract
    GenParams --> Policy
    EvalParams --> MetricCalc
    
    ModelState --> Policy
    Policy --> EnvInteract
    EnvInteract --> MetricCalc
    MetricCalc --> LogMetrics
```

Sources: [config/toxicity/train_iql.yaml:69-108](config/toxicity/train_iql.yaml:69-108)(), [config/toxicity/train_bc.yaml:49-76](config/toxicity/train_bc.yaml:49-76)()

## 8. Loss Functions

Different training algorithms use specific loss functions:

### 8.1 IQL Loss Components

The IQL training algorithm uses multiple loss components that can be weighted differently:

```mermaid
flowchart LR
    subgraph "IQL Loss Components"
        vLoss["v_loss_weight: 1.0\n(Value Function Loss)"]
        qLoss["q_loss_weight: 1.0\n(Q-Function Loss)"]
        awacLoss["awac_weight: 1.0\n(Advantage Weighted Actor-Critic)"]
        cqlLoss["cql_loss_weight: 0.25\n(Conservative Q-Learning)"]
        dmLoss["dm_loss_weight: 0.0\n(Decision Margin Loss)"]
    end
    
    vLoss & qLoss & awacLoss & cqlLoss & dmLoss --> TotalLoss["Total IQL Loss"]
```

Sources: [config/toxicity/train_iql.yaml:126-132](config/toxicity/train_iql.yaml:126-132)()

### 8.2 BC Loss Components

The Behavior Cloning approach uses a simpler loss function primarily based on token prediction:

```mermaid
flowchart LR
    TokenPrediction["Token Prediction\n(Cross-Entropy Loss)"] --> BCLoss["BC Loss"]
    TransitionWeight["transition_weight: 0.0"] --> BCLoss
```

Sources: [config/toxicity/train_bc.yaml:41](config/toxicity/train_bc.yaml:41)()

## 9. Experiment Tracking with Weights & Biases

The training pipeline integrates with Weights & Biases for experiment tracking and visualization:

```mermaid
flowchart TD
    subgraph "WandB Configuration"
        UseWandB["use_wandb: true"]
        Project["wandb_project: toxicity_iql"]
    end
    
    subgraph "Tracked Metrics"
        LossMetrics["Loss Metrics"]
        EvalMetrics["Evaluation Metrics"]
        ModelParams["Model Parameters"]
    end
    
    UseWandB & Project --> WandBClient["WandB Client"]
    LossMetrics & EvalMetrics & ModelParams --> WandBClient
    WandBClient --> WandBDashboard["WandB Dashboard"]
```

Sources: [config/toxicity/train_iql.yaml:134-136](config/toxicity/train_iql.yaml:134-136)(), [config/toxicity/train_bc.yaml:96-98](config/toxicity/train_bc.yaml:96-98)()

## Conclusion

The ILQL repository's training pipeline provides a flexible and modular approach to training language models with reinforcement learning. The Hydra-based configuration system allows for easy experimentation with different models, datasets, and training algorithms. The pipeline supports advanced features like regular evaluation, checkpoint management, and experiment tracking, making it suitable for research and experimentation in reinforcement learning for language tasks.

---

# Page: Evaluation Methods

# Evaluation Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/toxicity/eval_policy.yaml](config/toxicity/eval_policy.yaml)
- [config/vis_dial/eval_policy.yaml](config/vis_dial/eval_policy.yaml)
- [config/vis_dial/top_advantage_utterances.yaml](config/vis_dial/top_advantage_utterances.yaml)

</details>



This document describes the evaluation methods used in the Implicit Language Q-Learning (ILQL) repository. It covers how trained policies are evaluated across different tasks, the metrics used, and the available evaluation tools. For information about the training pipeline, see [Training Pipeline](#5.1).

## Overview

The ILQL system features a robust evaluation framework designed to assess trained language policies. Evaluation is conducted by deploying policies in language environments and measuring performance using task-specific metrics. The repository implements several evaluation approaches, each tailored to different requirements.

```mermaid
flowchart TB
    subgraph "Evaluation System"
        Policy["Policy\n(from trained model)"]
        Env["Language_Environment"]
        Evaluator["Evaluator"]
        Metrics["Evaluation Metrics"]
    end

    Model["Trained Model"] --> Policy
    Policy --> Evaluator
    Env --> Evaluator
    Evaluator --> Metrics

    Evaluator -->|"interact_environment()"| Results["Evaluation Results"]
    Config["Evaluation Config"] -->|"controls"| Evaluator
```

Sources: config/toxicity/eval_policy.yaml, config/vis_dial/eval_policy.yaml

## Evaluator Types

The repository implements several specialized evaluators for different tasks:

1. **IQL Evaluator** - General-purpose evaluator for ILQL policies
2. **Visual Dialogue Evaluator** (`vd_iql_evaluator`) - Specialized for evaluating dialogue generation in visual contexts
3. **Top Advantage Utterances Evaluator** - Identifies and analyzes utterances with the highest advantage values

```mermaid
classDiagram
    class Evaluator {
        <<abstract>>
        +evaluate()
        +interact_environment()
    }
    
    class IQLEvaluator {
        +Environment env
        +Policy policy
        +generation_kwargs
        +evaluate()
    }
    
    class VisDialIQLEvaluator {
        +VDEnvironment env
        +Policy policy
        +generation_kwargs
        +evaluate()
    }
    
    class TopAdvantageEvaluator {
        +Dataset data
        +Policy policy
        +evaluate_advantages()
    }
    
    Evaluator <|-- IQLEvaluator
    Evaluator <|-- VisDialIQLEvaluator
    Evaluator <|-- TopAdvantageEvaluator
```

Sources: config/toxicity/eval_policy.yaml, config/vis_dial/eval_policy.yaml, config/vis_dial/top_advantage_utterances.yaml

## Evaluation Pipeline

The evaluation process follows this general sequence:

1. Load a trained model checkpoint
2. Create a policy from the loaded model
3. Initialize a language environment for testing
4. Configure generation parameters
5. Run the policy in the environment for a specified number of episodes
6. Collect and analyze performance metrics

### Environment Initialization

Different tasks require specific environment configurations:

| Task | Environment | Reward Function | Special Features |
|------|------------|----------------|------------------|
| Toxicity | ToxicityEnvironment | toxicity_reward | Parent comment conditioning |
| Visual Dialogue | VDEnvironment | Ranking reward | Remote API interaction |
| Wordle | WordleEnvironment | Game success | Vocabulary constraints |

Sources: config/toxicity/eval_policy.yaml, config/vis_dial/eval_policy.yaml

## Text Generation Methods

The system supports several approaches for generating text during evaluation:

### Sampling-Based Generation

```mermaid
flowchart LR
    Input["Input Context"] --> Model["Language Model"]
    Model --> Distribution["Token Probability Distribution"]
    Distribution --> Sampling["Temperature-controlled Sampling"]
    Sampling --> Output["Generated Text"]
    
    subgraph "Parameters"
        Temp["temp: 1.0"]
        TopK["top_k: null"]
        TopP["top_p: null"]
    end
    
    Parameters -.-> Sampling
```

Sources: config/toxicity/eval_policy.yaml

### Advantage-Weighted Generation

Advantage-weighted generation leverages the learned Q-values to guide text generation, prioritizing tokens with higher advantages:

```mermaid
flowchart LR
    Input["Input Context"] --> Model["ILQL Model"]
    Model --> LogProbs["Token Log Probabilities"]
    Model --> Advantages["Token Advantages"]
    
    LogProbs --> WeightedDist["Weighted Distribution"]
    Advantages -->|"exp(adv_weight * advantage)"| WeightedDist
    WeightedDist --> Sampling["Sampling/Beam Search"]
    Sampling --> Output["Generated Text"]
    
    subgraph "Parameters"
        ExpAdv["exp_adv: true"]
        AdvWeight["adv_weight: 8.0"]
        AdvClip["adv_clip: null"]
    end
    
    Parameters -.-> WeightedDist
```

Sources: config/toxicity/eval_policy.yaml, config/vis_dial/eval_policy.yaml

### Beam Search

For tasks requiring more structured outputs, beam search is available with configurable beam width:

```mermaid
flowchart TD
    Input["Input Context"] --> Model["Language Model"]
    Model --> BeamSearch["Beam Search\n(beam_width: 1-10)"]
    BeamSearch --> Candidates["Candidate Sequences"]
    Candidates --> Reranking["Optional Reranking"]
    Reranking --> BestSequence["Best Sequence"]
    
    subgraph "Reranking Parameters"
        LogProbWeight["rerank_log_prob_weight"]
        AdvWeight["rerank_advantage_weight"]
    end
    
    Reranking -.-> LogProbWeight & AdvWeight
```

Sources: config/vis_dial/eval_policy.yaml

## Task-Specific Evaluation Metrics

### Toxicity Control

For evaluating toxicity control policies, the system measures:

- **Toxicity score** of generated comments
- **Reward values** obtained during generation
- **Trade-off between toxicity and response quality**

The evaluator uses a toxicity reward function to measure the appropriateness of the generated text.

Sources: config/toxicity/eval_policy.yaml

### Visual Dialogue

For visual dialogue tasks, evaluation focuses on:

- **Response relevance** to the visual content
- **Dialogue coherence** and naturalness
- **Task success** metrics based on ranking rewards

The evaluator interacts with a remote environment through an HTTP API to assess the quality of generated dialogue.

Sources: config/vis_dial/eval_policy.yaml

## Advanced Analysis Tools

### Top Advantage Utterances Evaluator

This specialized evaluator identifies utterances where the policy assigns the highest advantage values, providing insights into what the policy considers "good" responses:

```mermaid
flowchart LR
    Dataset["Evaluation Dataset"] --> IQLModel["ILQL Model with Value Function"]
    IQLModel --> Advantages["Token-level Advantages"]
    Advantages --> Sorting["Sort by Average Advantage"]
    Sorting --> TopUtterances["Top Advantage Utterances"]
    TopUtterances --> Analysis["Manual/Automatic Analysis"]
```

Sources: config/vis_dial/top_advantage_utterances.yaml

### Generation Parameter Analysis

The system supports analyzing the effect of different generation parameters:

| Parameter | Purpose | Typical Values |
|-----------|---------|---------------|
| max_generation_len | Maximum sequence length | 40-256 |
| temp | Sampling temperature | 0.5-1.0 |
| adv_weight | Weight for advantage values | 1.0-10.0 |
| beam_width | Number of beams for beam search | 1-10 |
| top_k/top_p | Nucleus sampling parameters | null or 0.9 |

Sources: config/toxicity/eval_policy.yaml, config/vis_dial/eval_policy.yaml

## Configuration and Usage

Evaluations are configured through YAML files specifying:

1. The model to evaluate
2. Dataset for evaluation 
3. Evaluator type and parameters
4. Generation configuration
5. Evaluation batch settings

Example evaluation configuration parameters:

```yaml
eval:
  dataloader_workers: 1
  bsize: 1
  batches: 1024
  print_every: 8
  seed: 0
  log_save_path: null
```

Sources: config/toxicity/eval_policy.yaml, config/vis_dial/eval_policy.yaml

## Customizing Evaluations

To implement custom evaluations:

1. Create a new evaluator class
2. Configure the environment and policy
3. Define appropriate generation parameters
4. Create metrics calculation logic
5. Register the evaluator in the configuration system

The modular design allows for easy extension to new tasks and evaluation approaches.

Sources: config/toxicity/eval_policy.yaml, config/vis_dial/eval_policy.yaml, config/vis_dial/top_advantage_utterances.yaml

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [src/visdial/load_objects.py](src/visdial/load_objects.py)

</details>



This document explains the configuration system used in the Implicit Language Q-Learning codebase. It covers how configuration files are structured, how objects are registered and loaded, and how Hydra is used to manage configurations. For information about specific algorithms implemented in the codebase, see [Learning Algorithms](#3).

## Overview

The ILQL codebase uses a flexible configuration system built on the Hydra framework. This system allows researchers to define experiment parameters, model architectures, datasets, and evaluation methods in a modular, reusable way without modifying code.

```mermaid
flowchart TD
    subgraph "Configuration Files"
        TrainConfig["Train Configs\n(train_*.yaml)"]
        EvalConfig["Evaluation Configs\n(eval_*.yaml)"]
        ModelConfig["Model Configs\n(model/*.yaml)"]
        TaskConfig["Task Configs\n(wordle/*.yaml\nvisdial/*.yaml\ntoxicity/*.yaml)"]
    end

    subgraph "Hydra Framework"
        ConfigComposition["Configuration Composition"]
        Override["Command-line Overrides"]
    end

    subgraph "Object Registry"
        RegisterDecorator["@register decorator"]
        ObjectMapping["Name → Object Mapping"]
    end

    subgraph "Object Loading"
        LoadItem["load_item() function"]
        ObjectCache["Object Cache"]
    end

    Scripts["Python Scripts\n(scripts/*.py)"] -->|"@hydra.main"| ConfigComposition
    TrainConfig & EvalConfig & ModelConfig & TaskConfig --> ConfigComposition
    Override -->|"CLI arguments"| ConfigComposition
    ConfigComposition -->|"Resolved Config"| LoadItem
    RegisterDecorator -->|"Registers functions"| ObjectMapping
    ObjectMapping -->|"Looks up constructor"| LoadItem
    LoadItem -->|"Creates or retrieves"| ObjectCache
    ObjectCache -->|"Returns"| RuntimeObjects["Runtime Objects\n(models, datasets, environments)"]
```

Sources: [README.md:83-93]()

## Configuration File Structure

Configurations are defined in YAML files organized by purpose and task:

```
configs/
├── toxicity/             # Reddit comments task
│   ├── train_iql.yaml    # ILQL training configuration
│   ├── train_bc.yaml     # Behavior cloning training configuration
│   ├── eval_policy.yaml  # Policy evaluation configuration
│   ├── model/            # Model-specific configurations
│   │   ├── per_token_iql.yaml
│   │   └── ...
│   └── ...
├── wordle/               # Wordle task configurations
├── visdial/              # Visual Dialogue task configurations
└── ...
```

Each script is associated with a specific config file. The config specifies which models, datasets, and evaluators to load and their hyperparameters. For example, a training configuration might look like:

```yaml
# Example train_iql.yaml (simplified)
model:
  name: per_token_iql     # References a model configuration
  load:
    checkpoint_path: null
    strict_load: true
  # Model-specific parameters...

train_dataset:
  name: toxicity_list_dataset  # References a dataset configuration
  cache_id: train_dataset      # For object caching
  # Dataset parameters...

train:
  epochs: 2
  bsize: 32
  lr: 1e-6
  # Other training parameters...
```

Sources: [README.md:75-82](), [README.md:83-93]()

## Hydra Integration

The codebase uses [Hydra](https://hydra.cc/) for configuration management. Scripts are decorated with `@hydra.main` to integrate with the configuration system:

```python
@hydra.main(config_path="../../config/toxicity", config_name="train_iql")
def main(config):
    # Script implementation using config...
```

Hydra provides powerful features:

1. **Configuration composition**: Combine multiple configuration files
2. **Command-line overrides**: Override config values from the command line
3. **Configuration validation**: Ensure required parameters are provided

To override configuration values when running a script:

```bash
python script_name.py train.bsize=5 train.lr=1e-6 wandb.use_wandb=false
```

Sources: [README.md:41-44]()

## Object Registration and Loading

The configuration system uses a registration mechanism to map configuration names to implementation code:

```mermaid
flowchart LR
    subgraph "Configuration"
        Config["YAML Config\nname: object_type"]
    end

    subgraph "Registration System"
        RegisterDecorator["@register('object_type')"]
        LoadFunction["load_object_type(config, ...)"]
        LoadItem["load_item(config)"]
    end

    subgraph "Runtime"
        Object["Instantiated Object"]
    end

    Config -->|"Parsed by Hydra"| LoadItem
    LoadItem -->|"Looks up by name"| LoadFunction
    RegisterDecorator -->|"Registers"| LoadFunction
    LoadFunction -->|"Constructs"| Object
```

The system works through several key components:

1. **Registration Functions**: The files `src/load_objects.py`, `src/wordle/load_objects.py`, `src/visdial/load_objects.py`, and `src/toxicity/load_objects.py` contain functions decorated with `@register('name')` that define how to load each type of object.

2. **The `load_item` Function**: This central function dispatches to the appropriate registered loader based on the configuration's `name` field.

For example, registering a dataset loader looks like this:

```python
@register('vis_dial_list_dataset')
def load_vis_list_dataset(config, device, verbose=True):
    vd = load_item(config['data'], verbose=verbose)
    token_reward = load_item(config['token_reward'], device, verbose=verbose)
    return VisDialListDataset(vd, max_len=config['max_len'], 
                              token_reward=token_reward, 
                              top_p=config['top_p'], 
                              bottom_p=config['bottom_p'])
```

This pattern ensures that objects can be created dynamically from configuration, with all dependencies properly resolved.

Sources: [README.md:87-93](), [src/visdial/load_objects.py:33-40]()

## Object Caching

The configuration system implements caching to avoid recreating the same objects multiple times. This is controlled through the `cache_id` attribute in configurations:

```yaml
train_dataset:
  name: toxicity_list_dataset
  cache_id: train_dataset  # Caching identifier
  # Other parameters...

eval_dataset:
  name: toxicity_list_dataset
  cache_id: train_dataset  # Same cache_id = reuse the same object
  # Parameters can differ, but only the first loaded instance matters
```

When an object with a specific `cache_id` is first created, it's stored in a cache. Subsequent requests for objects with the same `cache_id` return the cached instance rather than creating a new one. This is particularly useful for large datasets and models that would be expensive to initialize multiple times.

Sources: [README.md:89-91]()

## Creating New Configurations

To create a new configuration for a custom experiment:

1. Create or modify a YAML configuration file in the appropriate directory
2. Ensure all required components (model, dataset, etc.) are properly configured
3. Run your script with the new configuration, providing any additional overrides as needed

For all configurations, paths should be specified relative to the repository root.

Sources: [README.md:93]()

## Example Configuration Workflow

When working with the ILQL codebase, a typical workflow might look like:

1. Train a behavior cloning (BC) model:
   ```bash
   cd scripts/train/toxicity/
   python train_bc.py
   ```

2. Convert the BC checkpoint for use with offline RL:
   ```bash
   cd ../data/
   python convert_bc.py --load ../../outputs/toxicity/model.pkl --save ../../outputs/toxicity/model_converted.pkl
   ```

3. Train an ILQL model starting from the BC checkpoint:
   ```bash
   cd ../train/
   python train_iql.py model.load.checkpoint_path=outputs/toxicity/model_converted.pkl model.load.strict_load=false train.loss.awac_weight=0.0
   ```

This workflow demonstrates how the configuration system makes it easy to define and modify experiments through configuration rather than code changes.

Sources: [README.md:48-73]()

## Task-Specific Configuration Examples

Different tasks in the codebase (Wordle, Visual Dialogue, Reddit/Toxicity) have their own specific configuration structures. Here's an example of how task-specific parameters are configured:

```mermaid
flowchart TD
    subgraph "Task Configuration"
        TaskConfig["Task Config YAML"]
    end

    subgraph "Environment Configuration"
        EnvDataset["Dataset Configuration"]
        EnvParams["Environment Parameters"]
        RewardConfig["Reward Configuration"]
    end

    subgraph "Model Configuration"
        ModelArch["Model Architecture"]
        ModelParams["Model Parameters"]
        TrainingParams["Training Parameters"]
    end

    subgraph "Evaluation Configuration"
        EvalMetrics["Evaluation Metrics"]
        EvalParams["Evaluation Parameters"]
    end

    TaskConfig --> EnvDataset & EnvParams & RewardConfig
    TaskConfig --> ModelArch & ModelParams & TrainingParams
    TaskConfig --> EvalMetrics & EvalParams

    RegistrySystem["Object Registry System"] --> RuntimeObjects["Task-Specific Objects"]
    TaskConfig -->|"Processed by"| RegistrySystem
```

For example, the Visual Dialogue task might have specific environment parameters like `yn_reward` and `yn_reward_kind` that control penalties for yes/no questions, while the Reddit/Toxicity task might have parameters for controlling the toxicity reward function.

Sources: [README.md:772-809](), [README.md:1013-1040]()

## Command-Line Usage

The configuration system integrates with command-line arguments through Hydra, allowing researchers to:

1. Override any configuration parameter via command line:
   ```bash
   python script_name.py train.bsize=5 train.lr=1e-6
   ```

2. Toggle specific features on or off:
   ```bash
   python script_name.py wandb.use_wandb=false
   ```

3. Run distributed training across multiple GPUs:
   ```bash
   python -m torch.distributed.launch --nproc_per_node 4 --use_env script_name.py
   ```

These capabilities make it easy to modify experimental settings without editing configuration files.

Sources: [README.md:41-46]()

---

# Page: YAML Configuration Files

# YAML Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/toxicity/model/bc_lm.yaml](config/toxicity/model/bc_lm.yaml)
- [config/toxicity/train_iql.yaml](config/toxicity/train_iql.yaml)
- [config/vis_dial/model/bc_lm.yaml](config/vis_dial/model/bc_lm.yaml)

</details>



This document describes the YAML configuration system used throughout the Implicit Language Q-Learning (ILQL) codebase. The configuration system provides a structured way to define and modify experiment parameters, model architectures, dataset specifications, and evaluation settings without changing code. For information about how these configurations are processed and loaded into Python objects, see [Object Registration and Loading](#6.2).

## Configuration System Overview

The ILQL codebase uses the Hydra configuration framework to manage experiment configurations in a modular, hierarchical manner. This allows researchers to easily define and modify experiment settings through YAML files rather than hardcoding parameters.

```mermaid
flowchart TD
    subgraph "Configuration Hierarchy"
        A["Config Root"]
        B["Task Configs\n(wordle, vis_dial, toxicity)"]
        C["Training Configs\n(train_*.yaml)"]
        D["Evaluation Configs\n(eval_*.yaml)"]
        E["Model Configs\n(model/*.yaml)"]
        F["Dataset Configs\n(dataset/*.yaml)"]
        G["Evaluator Configs\n(evaluator/*.yaml)"]
        H["GPT2 Configs\n(gpt2/*.yaml)"]
        
        A --> B
        B --> C & D & E & F & G & H
    end
```

Sources: [config/toxicity/train_iql.yaml:1-7](), [config/toxicity/model/bc_lm.yaml:1-4](), [config/vis_dial/model/bc_lm.yaml:1-4]()

## Configuration Composition

The ILQL configuration system uses Hydra's composition mechanism, which allows configurations to include other configuration files. This creates a modular system where common settings can be defined once and reused across multiple experiments.

```mermaid
flowchart LR
    subgraph "Configuration Composition Example"
        A["train_iql.yaml"]
        B["model/per_token_iql.yaml"]
        C["dataset/list_train.yaml"]
        D["dataset/list_test.yaml"]
        E["evaluator/iql_evaluator.yaml"]
        F["gpt2/gpt2_pretrained.yaml"]
        
        A -->|"defaults: model"| B
        A -->|"defaults: train_dataset"| C
        A -->|"defaults: eval_dataset"| D
        A -->|"defaults: evaluator"| E
        B -->|"defaults: /gpt2"| F
    end
```

Sources: [config/toxicity/train_iql.yaml:1-7](), [config/toxicity/model/bc_lm.yaml:1-4]()

## Configuration Types and Structure

### Training Configurations

Training configurations serve as the entry point for training experiments. They typically include settings for:

- Model and hyperparameters
- Training and evaluation datasets
- Optimization settings (learning rate, batch size, etc.)
- Evaluation protocols
- Logging and checkpoint settings

```mermaid
flowchart TD
    subgraph "train_iql.yaml Structure"
        defaults["defaults: section\n- model: per_token_iql\n- dataset@train_dataset\n- dataset@eval_dataset\n- evaluator\n- _self_"]
        model_config["model: section\n- alpha, gamma, beta\n- transition_weight\n- seperate_policy\n- etc."]
        train_dataset["train_dataset: section\n- cache_id\n- data settings\n- reward config"]
        eval_dataset["eval_dataset: section\n- similar to train_dataset"]
        evaluator["evaluator: section\n- environment settings\n- generation_kwargs"]
        train["train: section\n- save_checkpoint_dir\n- epochs, bsize\n- lr, weight_decay\n- etc."]
        wandb["wandb: section\n- use_wandb\n- wandb_project"]
        
        defaults --> model_config & train_dataset & eval_dataset & evaluator
        model_config --> train
        train_dataset --> train
        eval_dataset --> train
        evaluator --> train
        train --> wandb
    end
```

Sources: [config/toxicity/train_iql.yaml:1-137]()

### Model Configurations

Model configurations define model architectures, parameters, and loading specifications:

```
model_name.yaml
├── defaults (optional)
├── name: model identifier
├── hyperparameters (varies by model)
└── load: section for checkpoint loading
```

Sources: [config/toxicity/model/bc_lm.yaml:1-11](), [config/vis_dial/model/bc_lm.yaml:1-11]()

## Configuration to Code Mapping

The following diagram shows how YAML configuration entities map to code components:

```mermaid
flowchart LR
    subgraph "YAML Configuration"
        A["model:\n  name: per_token_iql\n  alpha: 0.005\n  gamma: 0.99\n  seperate_policy: true"]
        B["dataset@train_dataset:\n  name: toxicity_list_dataset\n  cache_id: d_train"]
        C["evaluator:\n  env:\n    reward_f:\n      name: toxicity_reward"]
    end
    
    subgraph "Code Entities"
        D["PerTokenIQL class\n(models/iql_model.py)"]
        E["ToxicityListDataset class\n(datasets/rl_datasets.py)"]
        F["toxicity_reward function\n(tasks/toxicity/reward.py)"]
    end
    
    A --> D
    B --> E
    C --> F
```

Sources: [config/toxicity/train_iql.yaml:40-58](), [config/toxicity/train_iql.yaml:8-23](), [config/toxicity/train_iql.yaml:69-91]()

## Key Configuration Parameters

### Model Configuration

Model configurations typically include:

| Parameter | Purpose | Example Value |
|-----------|---------|---------------|
| `name` | Model class identifier | `per_token_iql`, `bc_lm` |
| `alpha` | Temperature parameter for advantage weighting | `0.005` |
| `gamma` | Discount factor | `0.99` |
| `beta` | Regularization weight | `0.0` |
| `tau` | Target network update rate | `0.6` |
| `seperate_policy` | Whether to use a separate policy network | `true` |
| `double_q` | Whether to use double Q-learning | `true` |
| `load.checkpoint_path` | Path to load model checkpoint | `null` or path |

Sources: [config/toxicity/train_iql.yaml:40-67](), [config/toxicity/model/bc_lm.yaml:4-10]()

### Dataset Configuration

Dataset configurations typically include:

| Parameter | Purpose | Example Value |
|-----------|---------|---------------|
| `cache_id` | Identifier for caching | `d_train`, `d_test` |
| `data.reward_shift` | Constant shift applied to rewards | `0.0` |
| `data.reward_scale` | Scaling factor for rewards | `-5.0` |
| `data.reward_f.name` | Reward function identifier | `toxicity_reward` |
| `max_len` | Maximum sequence length | `512` |
| `include_parent` | Whether to include parent comments | `true` |

Sources: [config/toxicity/train_iql.yaml:8-23](), [config/toxicity/train_iql.yaml:24-38]()

### Training Configuration

Training configurations typically include:

| Parameter | Purpose | Example Value |
|-----------|---------|---------------|
| `save_checkpoint_dir` | Directory to save checkpoints | `outputs/toxicity/...` |
| `epochs` | Maximum number of epochs | `10000000` |
| `bsize` | Batch size | `1` |
| `grad_accum_steps` | Gradient accumulation steps | `64` |
| `lr` | Learning rate | `1e-4` |
| `weight_decay` | Weight decay for optimizer | `0.00` |
| `eval_every` | Evaluation frequency (steps) | `4096` |
| `save_every` | Checkpoint saving frequency (steps) | `32768` |

Sources: [config/toxicity/train_iql.yaml:109-133]()

## Configuration Overrides and Inheritance

Hydra allows for configuration overrides at runtime via command-line arguments. The system also supports inheritance through the `defaults` section, enabling configurations to build upon base configurations.

```mermaid
flowchart TB
    subgraph "Configuration Inheritance"
        A["Model-specific config\nmodel/per_token_iql.yaml"]
        B["Base GPT-2 config\ngpt2/gpt2_pretrained.yaml"]
        C["Task-specific config\ntoxicity/train_iql.yaml"]
        
        B --> A
        A --> C
    end
    
    subgraph "Command-line Override"
        D["python train.py\ntoxicity=train_iql\nmodel.alpha=0.01\ntrain.lr=2e-4"]
    end
    
    D -->|"Override"| C
```

Sources: [config/toxicity/train_iql.yaml:1-7](), [config/toxicity/model/bc_lm.yaml:1-4]()

## Task-Specific Configuration Patterns

Each task environment (Wordle, Visual Dialogue, Toxicity) has its own configuration patterns tailored to task-specific requirements:

### Toxicity Environment Configurations

Toxicity configurations focus on controlling comment toxicity through reward functions and scaling:

```
toxicity/train_iql.yaml
├── model: per_token_iql
├── dataset configurations with toxicity reward
├── evaluator with toxicity environment
└── training parameters
```

Sources: [config/toxicity/train_iql.yaml:1-137]()

## Practical Usage

To use a configuration file:

1. Select the appropriate base configuration for your task and algorithm (e.g., `toxicity/train_iql.yaml`)
2. Create a local copy if needed for customization
3. Override specific parameters via command line or by editing the file
4. Run the corresponding script with the configuration

Example command:
```
python train.py toxicity=train_iql model.alpha=0.01 train.lr=2e-4 wandb.use_wandb=false
```

This loads the toxicity IQL training configuration while overriding the alpha parameter, learning rate, and disabling wandb logging.

Sources: [config/toxicity/train_iql.yaml:1-137]()

---

# Page: Object Registration and Loading

# Object Registration and Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [src/visdial/load_objects.py](src/visdial/load_objects.py)

</details>



This page explains how ILQL's dynamic object registration and loading system works. This system allows the framework to instantiate components (models, datasets, environments, evaluators) from configuration files without hardcoding implementation details. For information about the configuration files themselves, see [YAML Configuration Files](#6.1).

## Purpose and Scope

The object registration and loading system serves several key purposes:

1. **Decoupling configuration from implementation**: Components can be swapped by changing configuration rather than code
2. **Encapsulation**: Complex object initialization is contained in loader functions
3. **Modularity**: New components can be added by registering new loaders
4. **Object reuse**: The caching mechanism prevents redundant object creation

Through this system, ILQL achieves a clean separation between experiment configuration and implementation details, making it easier to experiment with different components while maintaining consistent code structure.

Sources: [README.md:83-93]()

## Registration and Loading Architecture

The following diagram illustrates the high-level architecture of the object registration and loading system:

```mermaid
flowchart TD
    subgraph "YAML Configuration"
        ConfigFile["Config File"]
        ObjectConfig["Object Config\n{name: 'model_type', ...}"]
    end

    subgraph "Registration System"
        Registry["Object Registry\n(Name → Loader Function)"]
        RegisterDecorator["@register Decorator"]
        LoaderFunction["Loader Function"]
    end

    subgraph "Object Loading"
        LoadItem["load_item()"]
        ObjectInstance["Object Instance"]
        ObjectCache["Object Cache\n(cache_id → Object)"]
    end

    ConfigFile --> ObjectConfig
    RegisterDecorator --> Registry
    LoaderFunction --> RegisterDecorator
    ObjectConfig --> LoadItem
    Registry --> LoadItem
    LoadItem --> ObjectInstance
    LoadItem <--> ObjectCache
```

Sources: [README.md:83-93](), [src/visdial/load_objects.py:1-79]()

## Registration Mechanism

### The `@register` Decorator

At the heart of the registration system is the `@register` decorator, which associates a name with a loader function. When applied to a function, it adds that function to a global registry under the specified name:

```python
@register('model_type')
def load_model(config, device, verbose=True):
    # Function that creates and returns a model instance
    return ModelClass(**config)
```

The name specified in the decorator (e.g., 'model_type') corresponds to the `name` attribute in configuration files, creating a direct mapping between configuration and implementation.

### Registration by Module

The repository organizes registrations by task domain, with separate registration files:

```mermaid
flowchart LR
    subgraph "Registration Files"
        CoreLoaders["src/load_objects.py\n(Core Components)"]
        WordleLoaders["src/wordle/load_objects.py\n(Wordle Task)"]
        VisDialLoaders["src/visdial/load_objects.py\n(Visual Dialog Task)"]
        ToxicityLoaders["src/toxicity/load_objects.py\n(Reddit/Toxicity Task)"]
    end

    subgraph "Object Registry"
        Registry["Global Registry\n(Name → Loader Function)"]
    end

    CoreLoaders -->|"register('core_component')"| Registry
    WordleLoaders -->|"register('wordle_component')"| Registry
    VisDialLoaders -->|"register('visdial_component')"| Registry
    ToxicityLoaders -->|"register('toxicity_component')"| Registry
```

Each loader file imports the core registration functionality and then registers task-specific loader functions.

Sources: [README.md:89-90](), [src/visdial/load_objects.py:8-15]()

## Object Loading Process

### The `load_item` Function

The `load_item` function is the central mechanism for instantiating objects from configurations:

```python
# Pseudocode for load_item functionality
def load_item(config, device=None, verbose=True):
    # Check if object is already in cache
    if has_cache_id(config) and in_cache(config['cache_id']):
        return get_from_cache(config['cache_id'])
    
    # Get the appropriate loader function
    loader = registry[config['name']]
    
    # Create the object
    obj = loader(config, device, verbose)
    
    # Store in cache if needed
    if has_cache_id(config):
        store_in_cache(config['cache_id'], obj)
    
    return obj
```

### Loading Nested Objects

Object loaders often need to instantiate dependent objects. This is accomplished by recursively calling `load_item` on nested configurations:

```mermaid
flowchart TD
    subgraph "Configuration"
        ModelConfig["Model Config\n{name: 'model_type', dataset: {...}}"]
        DatasetConfig["Dataset Config\n{name: 'dataset_type', ...}"]
    end

    subgraph "Loading Process"
        LoadModel["load_model()"]
        LoadDataset["load_dataset()"]
        ModelInstance["Model Instance"]
        DatasetInstance["Dataset Instance"]
    end

    ModelConfig --> LoadModel
    ModelConfig -- "dataset" --> DatasetConfig
    DatasetConfig --> LoadDataset
    LoadDataset --> DatasetInstance
    LoadModel --> ModelInstance
    DatasetInstance --> ModelInstance
```

In the example below, `load_vis_dial` calls `load_item` to load a nested `cutoff_rule` object:

```python
@register('vis_dial')
def load_vis_dial(config, verbose=True):
    # ... 
    if config['cutoff_rule'] is not None:
        config['cutoff_rule'] = load_item(config['cutoff_rule'], verbose=verbose)
    # ...
```

Sources: [src/visdial/load_objects.py:13-31]()

## Object Caching

### The `cache_id` Attribute

The caching mechanism allows objects to be reused across the configuration tree, preventing redundant object creation:

```mermaid
flowchart TD
    subgraph "Configuration"
        TrainConfig["Train Config"]
        ModelConfig["Model Config"]
        DatasetConfig["Dataset Config\ncache_id: 'train_data'"]
        EvalConfig["Eval Config"]
        EvalDatasetConfig["Dataset Config\ncache_id: 'train_data'"]
    end

    subgraph "Object Cache"
        Cache["Object Cache\n{'train_data' → Dataset Instance}"]
    end

    TrainConfig --> ModelConfig
    TrainConfig --> DatasetConfig
    DatasetConfig -->|"First Load: Create & Cache"| Cache
    TrainConfig --> EvalConfig
    EvalConfig --> EvalDatasetConfig
    EvalDatasetConfig -->|"Second Load: Return Cached"| Cache
```

When a configuration includes a `cache_id`, the system checks if an object with that ID is already in the cache. If found, the cached object is returned instead of creating a new one.

### Example Caching Scenarios

Common caching scenarios include:

1. **Shared datasets**: Training and evaluation often use the same dataset
2. **Model checkpoints**: Multiple components might need the same model
3. **Environment configurations**: Different evaluators may share environment settings

Sources: [README.md:91-93]()

## Implementation Examples

The following examples demonstrate how objects are registered and loaded in practice:

### Environment Loading Example

```python
@register('vis_dial_env')
def load_vis_env(config, device, verbose=True):
    dataset = load_item(config['dataset'], device, verbose=verbose)
    return VDEnvironment(dataset, config['url'], 
                         reward_shift=config['reward_shift'], 
                         reward_scale=config['reward_scale'], 
                         actor_stop=config['actor_stop'], 
                         yn_reward=config['yn_reward'], 
                         yn_reward_kind=config['yn_reward_kind'])
```

### Dataset Loading Example

```python
@register('vis_dial_list_dataset')
def load_vis_list_dataset(config, device, verbose=True):
    vd = load_item(config['data'], verbose=verbose)
    token_reward = load_item(config['token_reward'], device, verbose=verbose)
    return VisDialListDataset(vd, max_len=config['max_len'], 
                              token_reward=token_reward, 
                              top_p=config['top_p'], 
                              bottom_p=config['bottom_p'])
```

### Evaluator Loading Example

```python
@register('vd_iql_evaluator')
def load_vd_iql_evaluator(config, device, verbose=True):
    env = load_item(config['env'], device, verbose=verbose)
    return VisDial_IQL_Evaluator(env, config['verbose'], config['kind'], 
                               **config['generation_kwargs'])
```

Sources: [src/visdial/load_objects.py:33-40](), [src/visdial/load_objects.py:42-50](), [src/visdial/load_objects.py:62-64]()

## Path Resolution

The system provides utilities for resolving file paths in configurations:

```python
# Convert relative paths to absolute paths
if config['additional_scenes'] is not None:
    with open(convert_path(config['additional_scenes']), 'rb') as f:
        config['additional_scenes'] = pkl.load(f)
```

The `convert_path` function ensures that paths are correctly resolved relative to the repository root, regardless of where the code is executed from.

Sources: [src/visdial/load_objects.py:16-17]()

## End-to-End Object Creation Flow

The following diagram shows the complete flow from configuration to object instantiation:

```mermaid
sequenceDiagram
    participant Script as Python Script
    participant Hydra as Hydra Config
    participant LoadItem as load_item()
    participant Registry as Object Registry
    participant Loader as Loader Function
    participant Cache as Object Cache
    participant Object as Created Object

    Script->>Hydra: Load config from YAML
    Script->>LoadItem: load_item(config)
    LoadItem->>Cache: Check cache_id
    alt Object in cache
        Cache->>LoadItem: Return cached object
    else Object not in cache
        LoadItem->>Registry: Look up loader by name
        Registry->>LoadItem: Return loader function
        LoadItem->>Loader: Call loader with config
        Loader->>LoadItem: Recursively load nested objects
        Loader->>Object: Instantiate object
        LoadItem->>Cache: Store in cache if cache_id provided
        Object->>LoadItem: Return new object
    end
    LoadItem->>Script: Return object
```

Sources: [README.md:83-93](), [src/visdial/load_objects.py:1-79]()

## Best Practices

When using the object registration and loading system:

1. **Use descriptive names**: Registry names should clearly indicate the type of object
2. **Keep loaders simple**: Loader functions should focus on parameter translation, not complex logic
3. **Use caching judiciously**: Only add `cache_id` when objects truly need to be shared
4. **Handle dependencies carefully**: Ensure that nested objects are loaded in the correct order

Following these practices helps maintain a clean and maintainable configuration system.

Sources: [README.md:83-93]()