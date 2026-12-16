<!-- source: DeepWiki mcp.deepwiki.com · repo open-thought/reasoning-gym · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GALLERY.md](GALLERY.md)
- [README.md](README.md)
- [examples/OpenRLHF/.gitignore](examples/OpenRLHF/.gitignore)
- [examples/OpenRLHF/custom_reward.py](examples/OpenRLHF/custom_reward.py)
- [examples/OpenRLHF/custom_reward_ppo.sh](examples/OpenRLHF/custom_reward_ppo.sh)
- [pyproject.toml](pyproject.toml)
- [reasoning_gym/__init__.py](reasoning_gym/__init__.py)
- [reasoning_gym/algorithmic/__init__.py](reasoning_gym/algorithmic/__init__.py)
- [reasoning_gym/algorithmic/string_insertion.py](reasoning_gym/algorithmic/string_insertion.py)
- [reasoning_gym/algorithmic/string_manipulation.py](reasoning_gym/algorithmic/string_manipulation.py)
- [reasoning_gym/dataset.py](reasoning_gym/dataset.py)
- [reasoning_gym/utils.py](reasoning_gym/utils.py)
- [scripts/generate_gallery.py](scripts/generate_gallery.py)
- [tests/test_dataset.py](tests/test_dataset.py)
- [tests/test_string_insertion.py](tests/test_string_insertion.py)
- [tests/test_string_manipulation.py](tests/test_string_manipulation.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



Reasoning Gym is a community-created Python library that provides procedural dataset generators and algorithmically verifiable reasoning environments for training reasoning models with reinforcement learning (RL). The framework enables the generation of virtually infinite training data with adjustable complexity across a diverse range of reasoning task domains.

This page provides a high-level overview of the Reasoning Gym system architecture, its core components, and how they interact. For detailed information about specific task domains, see [Task Domains](#1.2) or for using the built-in gallery of examples, see [Using the Gallery](#1.3).

## Purpose and Capabilities

Reasoning Gym currently provides more than 100 procedurally generated tasks spanning multiple domains, including:

- Algorithmic reasoning (string manipulation, cryptarithm, etc.)
- Arithmetic (basic operations, calendar arithmetic, decimal math, etc.)
- Game-based reasoning (Sudoku, N-Queens, Maze, etc.)
- Graph-based reasoning (relationship problems, shortest path, etc.)
- Algebra, logic, cognition, code, and more

The system is designed to generate tasks with:
- Algorithmically verifiable solutions
- Configurable difficulty levels
- Progressive curriculum learning capabilities

Sources: [README.md:6-12](), [pyproject.toml:6-12](), [reasoning_gym/__init__.py:1-3]()

## Core Architecture

The architecture of Reasoning Gym is built around three primary components: procedural datasets, configurations, and curricula. These components work together to enable flexible, programmatic generation of reasoning tasks.

```mermaid
classDiagram
    class ProceduralDataset {
        +config
        +seed
        +size
        +__getitem__(idx)
        +score_answer(answer, entry)
        +category()
    }
    
    class TaskConfig {
        +validate()
        +[task specific parameters]
    }
    
    class BaseCurriculum {
        +_define_attributes()
        +increment_attr_level(attr)
        +decrement_attr_level(attr)
        +generate_configuration(base)
    }
    
    class Factory {
        +register_dataset(name, dataset, config, curriculum)
        +create_dataset(name, **kwargs)
        +DATASETS
    }
    
    ProceduralDataset --o TaskConfig : contains
    BaseCurriculum --> TaskConfig : generates
    Factory --> ProceduralDataset : creates
    Factory --> BaseCurriculum : registers
```

### ProceduralDataset

`ProceduralDataset` is the abstract base class for all dataset implementations. It defines the common interface and behavior for procedurally generated datasets:

- **Initialization** with configuration, seed, and size parameters
- **Item generation** via `__getitem__` method that produces questions with answers
- **Answer evaluation** through the `score_answer` method that algorithmically verifies solutions
- **Iteration** support via standard Python iteration protocols

Each task-specific dataset implementation inherits from this base class and customizes the generation and evaluation logic.

Sources: [reasoning_gym/dataset.py:10-73]()

### Configuration System

Each dataset type has a corresponding configuration class (like `StringInsertionConfig`) that specifies parameters controlling task generation:

- Task-specific complexity parameters (e.g., string length, number of terms)
- Dataset parameters (size, seed)
- Validation methods to ensure parameter consistency

Configurations provide a standardized way to control the difficulty and nature of generated tasks.

Sources: [reasoning_gym/algorithmic/string_insertion.py:31-44](), [reasoning_gym/algorithmic/string_manipulation.py:30-48]()

### Curriculum Learning System

The curriculum system enables progressive difficulty adjustment through:

- **Attribute definitions** that map difficulty levels to configuration parameters
- **Level control methods** to increment or decrement difficulty
- **Configuration generation** that produces concrete configurations at specified difficulty levels

This allows training to start with simpler problems and gradually increase complexity as model performance improves.

Sources: [reasoning_gym/algorithmic/string_insertion.py:120-134](), [reasoning_gym/algorithmic/string_manipulation.py:200-222]()

### Factory Pattern

The system uses a factory pattern for consistent dataset creation:

- `register_dataset` registers dataset classes with their configs and curricula
- `create_dataset` instantiates datasets with specified parameters
- The factory maintains a registry of available datasets

This pattern simplifies dataset creation and management across the system.

Sources: [reasoning_gym/__init__.py:5-25](), [reasoning_gym/algorithmic/string_insertion.py:137]()

## Task Domains Organization

Reasoning Gym organizes tasks into domain-specific modules, with algorithmic tasks being the most extensive category.

```mermaid
graph TD
    ReasoningGym["reasoning_gym"] --> Algorithmic["algorithmic (highest importance)"]
    ReasoningGym --> Arithmetic["arithmetic"]
    ReasoningGym --> Games["games"]
    ReasoningGym --> Graphs["graphs"]
    ReasoningGym --> Algebra["algebra"]
    ReasoningGym --> Cognition["cognition"]
    ReasoningGym --> Logic["logic"]
    ReasoningGym --> Code["code"]
    ReasoningGym --> Arc["arc"]
    
    Algorithmic --> AlgoTasks["String Manipulation
    Cryptarithm
    Word Sorting
    Sentence Reordering
    Game of Life
    and ~40 more tasks"]
    
    Arithmetic --> ArithTasks["Basic Arithmetic
    Dice
    Prime Factorization
    Calendar Arithmetic
    Decimal Arithmetic"]
    
    Games --> GameTasks["Sudoku
    Mini Sudoku
    Emoji Mystery
    N-Queens
    Maze"]
    
    Graphs --> GraphTasks["Family Relationships
    Largest Island
    Shortest Path
    Course Schedule"]
```

Currently, the repository contains over 100 tasks across these domains, with most having curriculum support for progressive difficulty adjustment.

Sources: [GALLERY.md:4-108](), [reasoning_gym/algorithmic/__init__.py:1-155](), [reasoning_gym/__init__.py:5-25]()

## Dataset Generation and Usage Flow

The typical workflow when using Reasoning Gym involves dataset creation, task generation, and answer evaluation.

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Factory as "reasoning_gym.create_dataset()"
    participant Dataset as "ProceduralDataset"
    participant Config as "TaskConfig"
    participant Model as "Language Model"
    participant Evaluator as "score_answer()"
    
    App->>Factory: create_dataset('task_name', seed=42, size=10)
    Factory->>Config: instantiate with parameters
    Factory->>Dataset: instantiate with config
    Factory-->>App: return dataset instance
    
    App->>Dataset: iterate or access by index
    Dataset->>Dataset: generate task (question/answer)
    Dataset-->>App: return task dictionary
    
    App->>Model: send question to model
    Model-->>App: receive model response
    
    App->>Dataset: dataset.score_answer(response, task)
    Dataset->>Evaluator: task-specific evaluation logic
    Evaluator-->>Dataset: reward score (0.0 to 1.0)
    Dataset-->>App: return reward score
```

This workflow enables integration with training frameworks like reinforcement learning systems, allowing for automated generation of training data and evaluation of model responses.

Sources: [README.md:34-55](), [reasoning_gym/dataset.py:63-72](), [reasoning_gym/utils.py:24-39]()

## Example Usage

Here's a basic example of using Reasoning Gym to create a dataset and evaluate model answers:

```python
import reasoning_gym
data = reasoning_gym.create_dataset('leg_counting', size=10, seed=42)
for i, x in enumerate(data):
    print(f'{i}: q="{x['question']}", a="{x['answer']}"')
    print('metadata:', x['metadata'])
    # use the dataset's `score_answer` method for algorithmic verification
    assert data.score_answer(answer=x['answer'], entry=x) == 1.0
```

For integration with training frameworks, Reasoning Gym provides:

1. **Algorithmic verification** through the `score_answer` method
2. **Procedural generation** allowing for effectively unlimited unique examples
3. **Metadata** providing insight into task properties and solution details
4. **Curriculum control** for adjusting difficulty based on model performance

Sources: [README.md:34-55](), [examples/OpenRLHF/custom_reward.py:182-187]()

## Integration with Training Frameworks

Reasoning Gym is designed to integrate with reinforcement learning training frameworks, particularly OpenRLHF for reinforcement learning from human feedback.

```mermaid
flowchart TD
    ReasoningGym["Reasoning Gym"]
    OpenRLHF["OpenRLHF Framework"]
    LLM["Language Model"]
    
    subgraph Training Loop
        ReasoningGym -->|"Generate Questions"| OpenRLHF
        OpenRLHF -->|"Query"| LLM
        LLM -->|"Answer"| OpenRLHF
        ReasoningGym -->|"score_answer()"| OpenRLHF
        OpenRLHF -->|"Update Model"| LLM
    end
    
    ReasoningGym -->|"Configure\nDifficulty"| ReasoningGym
```

The system includes utilities for:

- **Answer extraction** - parsing model responses to extract final answers
- **Reward computation** - comparing model outputs with expected answers
- **Async evaluation** - evaluating model performance across multiple tasks

This integration enables systematic training and improvement of reasoning capabilities.

Sources: [examples/OpenRLHF/custom_reward.py:77-222](), [reasoning_gym/utils.py:24-39](), [reasoning_gym/utils.py:92-119]()

## Gallery System

Reasoning Gym includes a gallery system that showcases examples from all available datasets, making it easy to browse the different types of tasks:

- The gallery is available in [GALLERY.md](https://github.com/open-thought/reasoning-gym/blob/main/GALLERY.md)
- For each dataset, it shows:
  - Documentation from the dataset class
  - Default configuration parameters
  - Example questions and answers
  - Curriculum availability (✅ or ❌)

This provides a convenient way to explore the available tasks without needing to run code.

Sources: [GALLERY.md:1-3](), [scripts/generate_gallery.py:11-66]()

## Summary

Reasoning Gym provides a comprehensive framework for generating, configuring, and evaluating reasoning tasks across multiple domains. Its modular architecture, with the core `ProceduralDataset` class, task-specific implementations, and curriculum system, enables flexible task generation with controllable difficulty.

The framework is designed for integration with reinforcement learning systems, providing algorithmic verification of model responses and enabling systematic training of reasoning capabilities. With over 100 tasks across diverse domains, it offers a rich environment for developing and evaluating reasoning models.

Sources: [README.md:6-12](), [reasoning_gym/dataset.py:10-73](), [GALLERY.md:4-108]()

---

