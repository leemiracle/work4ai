# Page: Overview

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

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GALLERY.md](GALLERY.md)
- [examples/OpenRLHF/.gitignore](examples/OpenRLHF/.gitignore)
- [examples/OpenRLHF/custom_reward.py](examples/OpenRLHF/custom_reward.py)
- [examples/OpenRLHF/custom_reward_ppo.sh](examples/OpenRLHF/custom_reward_ppo.sh)
- [pyproject.toml](pyproject.toml)
- [reasoning_gym/__init__.py](reasoning_gym/__init__.py)
- [reasoning_gym/dataset.py](reasoning_gym/dataset.py)
- [reasoning_gym/utils.py](reasoning_gym/utils.py)
- [scripts/generate_gallery.py](scripts/generate_gallery.py)
- [tests/test_dataset.py](tests/test_dataset.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This document provides a detailed explanation of the fundamental architecture of the Reasoning Gym framework, focusing on the core components that enable procedural dataset generation and curriculum-based training for reasoning tasks. For information about specific task domains implemented in the framework, see [Task Domains](#1.2).

## Overview

The Reasoning Gym provides a framework for generating, configuring, and evaluating reasoning tasks for language models. Its core architecture follows a modular, extensible design that allows for consistent dataset generation across diverse reasoning domains while providing mechanisms for progressive difficulty adjustment.

```mermaid
classDiagram
    class ProceduralDataset {
        +config: Any
        +seed: int
        +size: int
        +category(): str
        +__getitem__(idx): dict
        +score_answer(answer, entry): float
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
        +get_score_answer_fn(name)
    }
    
    class ReseedingDataset {
        +dataset: ProceduralDataset
        +chunk_size: int
        +_create_chunk(chunk_num)
        +score_answer(answer, entry): float
    }
    
    ProceduralDataset <-- Factory : creates
    BaseCurriculum <-- Factory : registers
    ProceduralDataset <-- ReseedingDataset : wraps
    
    note for ProceduralDataset "Abstract base class for all dataset generators"
    note for Factory "Manages dataset creation and registration"
    note for BaseCurriculum "Defines difficulty progression"
    note for ReseedingDataset "Provides infinite dataset iteration"
```

Sources: [reasoning_gym/dataset.py:1-130](), [reasoning_gym/__init__.py:1-26]()

## Core Components

### ProceduralDataset

The `ProceduralDataset` class is the foundation of the Reasoning Gym architecture, serving as an abstract base class for all dataset generators. It defines a common interface for generating reasoning tasks with configurable parameters and evaluating model responses.

```mermaid
sequenceDiagram
    participant Client
    participant Factory as "Factory"
    participant Dataset as "ProceduralDataset"

    Client->>Factory: create_dataset("task_name", **kwargs)
    Factory->>Dataset: instantiate specific dataset
    Dataset->>Dataset: initialize with config, seed, size
    Factory-->>Client: return dataset instance
    
    Client->>Dataset: dataset[idx]
    Dataset->>Dataset: __getitem__(idx)
    Dataset-->>Client: return task item {question, answer, metadata}
    
    Client->>Dataset: score_answer(model_answer, entry)
    Dataset-->>Client: return reward score (0.0-1.0)
```

Sources: [reasoning_gym/dataset.py:10-73]()

Key aspects of the `ProceduralDataset` class:

1. **Initialization**: Takes a configuration object, an optional random seed, and a size parameter.
   ```python
   def __init__(self, config: Any, seed: Optional[int] = None, size: int = 500):
       # ...
   ```

2. **Task Generation**: Implements the `__getitem__` abstract method that generates a single task item.
   ```python
   @abstractmethod
   def __getitem__(self, idx: int) -> dict[str, Any]:
       # Must return dict with question, answer, metadata
   ```

3. **Answer Evaluation**: Provides a `score_answer` method to evaluate model responses.
   ```python
   def score_answer(self, answer: Optional[str], entry: dict[str, Any]) -> float:
       # Return reward between 0.0 and 1.0
   ```

4. **Iteration Support**: Implements iterator protocol methods for easy dataset traversal.

Sources: [reasoning_gym/dataset.py:10-73]()

### ReseedingDataset

The `ReseedingDataset` class is a wrapper that makes any `ProceduralDataset` infinite by creating new chunks with different seeds when reaching the end, useful for continuous training scenarios.

```python
# Example of creating an infinite dataset
base_dataset = BasicArithmeticDataset(config)
infinite_dataset = ReseedingDataset(base_dataset, chunk_size=500)

# Now infinite_dataset can be iterated indefinitely
for item in infinite_dataset:
    # Process items...
```

Sources: [reasoning_gym/dataset.py:78-130](), [tests/test_dataset.py:7-41]()

### Factory Pattern

The Reasoning Gym uses a factory pattern for dataset creation and registration, implemented through functions like `create_dataset`, `register_dataset`, and `get_score_answer_fn`.

```mermaid
flowchart TD
    subgraph Factory["Factory System"]
        Register["register_dataset(name, dataset, config, curriculum)"]
        Create["create_dataset(name, **kwargs)"]
        GetScorer["get_score_answer_fn(name)"]
    end
    
    subgraph Domains["Domain Implementations"]
        Arithmetic["arithmetic.*"]
        Algorithmic["algorithmic.*"]
        Games["games.*"]
        Graphs["graphs.*"]
        Logic["logic.*"]
        Others["other domains..."]
    end
    
    Client[Client Code]
    
    Domains -->|register| Register
    Client -->|request| Create
    Create -->|instantiate| Dataset[ProceduralDataset instance]
    Client -->|request| GetScorer
    GetScorer -->|return| ScorerFn[score_answer function]
```

Sources: [reasoning_gym/__init__.py:5-25](), [scripts/generate_gallery.py:8-9]()

This pattern provides several advantages:
- Centralized dataset creation with consistent configuration handling
- Name-based dataset lookup with unified access pattern
- Integration of datasets with their corresponding curricula
- Access to scoring functions without instantiating datasets

### Utility Functions

The framework provides utility functions that support dataset operations, particularly for answer processing and evaluation:

1. **Answer Extraction**: The `extract_answer` function extracts answers enclosed in XML-style tags.
   ```python
   # Extract answer from "<answer>42</answer>"
   answer = extract_answer(completion, tag_name="answer")
   ```

2. **Number Formatting and Evaluation**: Functions like `format_number` and `compute_decimal_reward` handle numerical answer processing.

Sources: [reasoning_gym/utils.py:24-119](), [tests/test_utils.py:1-54]()

## Curriculum Learning System

The curriculum learning system enables progressive difficulty adjustment, allowing training to start with simple tasks and gradually increase complexity.

```mermaid
classDiagram
    class BaseCurriculum {
        +_define_attributes()
        +increment_attr_level(attr): None
        +decrement_attr_level(attr): None
        +generate_configuration(base): Config
    }
    
    class AttributeDefinition {
        +name: str
        +validate(value): bool
    }
    
    class ScalarAttributeDefinition {
        +min_value: Any
        +max_value: Any
        +step: Any
    }
    
    class RangeAttributeDefinition {
        +min_range: tuple
        +max_range: tuple
    }
    
    BaseCurriculum --> AttributeDefinition : contains
    AttributeDefinition <|-- ScalarAttributeDefinition : extends
    AttributeDefinition <|-- RangeAttributeDefinition : extends
    
    note for BaseCurriculum "Base class for all curricula"
    note for AttributeDefinition "Defines difficulty attributes"
    note for ScalarAttributeDefinition "For single value attributes"
    note for RangeAttributeDefinition "For range-based attributes"
```

The curriculum system works as follows:

1. Each task type has a corresponding curriculum class that defines difficulty attributes
2. Attributes can be scalar values (like `max_digits`) or ranges (like `digit_range`)
3. The curriculum provides methods to increase or decrease difficulty levels
4. The `generate_configuration` method creates task configs with appropriate difficulty settings

The Gallery shows that most datasets (indicated with ✅) have curriculum support:

```
Legend: ✅ = Has curriculum, ❌ = No curriculum
```

Sources: [GALLERY.md:4-6]()

## Integration with Training Systems

The Reasoning Gym architecture is designed for easy integration with training frameworks, particularly reinforcement learning systems.

```mermaid
flowchart TD
    subgraph ReasoningGym["Reasoning Gym Framework"]
        Datasets["ProceduralDatasets"]
        Factory["Dataset Factory"]
        Curricula["Curriculum System"]
    end
    
    subgraph Training["Training Integration"]
        RLHF["OpenRLHF"]
        CustomReward["Custom Reward Functions"]
        RLHF --> CustomReward
    end
    
    subgraph Evaluation["Evaluation System"]
        AsyncEval["Async Model Evaluator"]
        Results["Evaluation Results"]
    end
    
    ReasoningGym -->|provides tasks| Training
    ReasoningGym -->|provides tasks| Evaluation
    Datasets -->|score_answer| CustomReward
    AsyncEval -->|evaluates| Results
```

The integration typically works through:

1. A custom dataset implementation for the training framework (e.g., `ReasoningGymDataset` in OpenRLHF)
2. Integration of the dataset's `score_answer` method with the reward computation
3. Custom experience makers that leverage the dataset's evaluation capabilities

Sources: [examples/OpenRLHF/custom_reward.py:45-96](), [examples/OpenRLHF/custom_reward_ppo.sh:1-35]()

## Domain Organization

Reasoning Gym organizes tasks into domain-specific modules, each containing multiple dataset implementations focused on specific reasoning skills.

```mermaid
graph TD
    ReasoningGym["reasoning_gym"] --> Domain1["algorithmic"]
    ReasoningGym --> Domain2["arithmetic"]
    ReasoningGym --> Domain3["games"]
    ReasoningGym --> Domain4["graphs"]
    ReasoningGym --> Domain5["algebra"]
    ReasoningGym --> Domain6["logic"]
    ReasoningGym --> Domain7["code"]
    ReasoningGym --> Domain8["arc"]
    ReasoningGym --> Domain9["other domains..."]
    
    Domain1 --> AlgoTasks["string_insertion
                          cryptarithm
                          word_sorting
                          etc."]
    
    Domain2 --> ArithTasks["basic_arithmetic
                           chain_sum
                           decimal_arithmetic
                           etc."]
    
    Domain3 --> GameTasks["sudoku
                          mini_sudoku
                          emoji_mystery
                          etc."]
    
    Domain4 --> GraphTasks["family_relationships
                           largest_island
                           shortest_path
                           etc."]
```

The framework currently supports over 100 distinct datasets across these domains, each implementing the `ProceduralDataset` interface with domain-specific logic.

Sources: [reasoning_gym/__init__.py:5](), [GALLERY.md:4-108]()

## Summary

The core architecture of Reasoning Gym is designed around:

1. **Extensibility**: The abstract base class pattern makes it easy to add new reasoning tasks.
2. **Consistency**: Common interfaces for dataset generation and answer evaluation.
3. **Configurability**: Task parameters can be adjusted to control difficulty.
4. **Progressive Learning**: Curriculum system enables difficulty progression.
5. **Training Integration**: Architecture supports integration with reinforcement learning frameworks.

This modular, extensible architecture enables systematic development and evaluation of reasoning capabilities in language models across diverse problem domains.

Sources: [reasoning_gym/dataset.py:1-130](), [reasoning_gym/__init__.py:1-26](), [pyproject.toml:1-85]()

---

# Page: Task Domains

# Task Domains

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GALLERY.md](GALLERY.md)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [reasoning_gym/__init__.py](reasoning_gym/__init__.py)
- [reasoning_gym/algebra/__init__.py](reasoning_gym/algebra/__init__.py)
- [reasoning_gym/algebra/complex_arithmetic.py](reasoning_gym/algebra/complex_arithmetic.py)
- [reasoning_gym/algebra/simple_equations.py](reasoning_gym/algebra/simple_equations.py)
- [reasoning_gym/algorithmic/__init__.py](reasoning_gym/algorithmic/__init__.py)
- [reasoning_gym/algorithmic/string_insertion.py](reasoning_gym/algorithmic/string_insertion.py)
- [reasoning_gym/algorithmic/string_manipulation.py](reasoning_gym/algorithmic/string_manipulation.py)
- [reasoning_gym/arithmetic/__init__.py](reasoning_gym/arithmetic/__init__.py)
- [reasoning_gym/arithmetic/calendar_arithmetic.py](reasoning_gym/arithmetic/calendar_arithmetic.py)
- [reasoning_gym/arithmetic/count_bits.py](reasoning_gym/arithmetic/count_bits.py)
- [reasoning_gym/arithmetic/dice.py](reasoning_gym/arithmetic/dice.py)
- [reasoning_gym/arithmetic/prime_factorization.py](reasoning_gym/arithmetic/prime_factorization.py)
- [reasoning_gym/cognition/__init__.py](reasoning_gym/cognition/__init__.py)
- [reasoning_gym/cognition/color_cube_rotation.py](reasoning_gym/cognition/color_cube_rotation.py)
- [reasoning_gym/cognition/needle_data.py](reasoning_gym/cognition/needle_data.py)
- [reasoning_gym/cognition/needle_haystack.py](reasoning_gym/cognition/needle_haystack.py)
- [reasoning_gym/cognition/number_sequences.py](reasoning_gym/cognition/number_sequences.py)
- [reasoning_gym/cognition/rectangle_count.py](reasoning_gym/cognition/rectangle_count.py)
- [reasoning_gym/games/__init__.py](reasoning_gym/games/__init__.py)
- [reasoning_gym/games/emoji_mystery.py](reasoning_gym/games/emoji_mystery.py)
- [reasoning_gym/games/mahjong.py](reasoning_gym/games/mahjong.py)
- [reasoning_gym/games/mini_sudoku.py](reasoning_gym/games/mini_sudoku.py)
- [reasoning_gym/games/n_queens.py](reasoning_gym/games/n_queens.py)
- [reasoning_gym/games/sudoku.py](reasoning_gym/games/sudoku.py)
- [reasoning_gym/graphs/__init__.py](reasoning_gym/graphs/__init__.py)
- [reasoning_gym/graphs/course_schedule.py](reasoning_gym/graphs/course_schedule.py)
- [reasoning_gym/graphs/largest_island.py](reasoning_gym/graphs/largest_island.py)
- [reasoning_gym/graphs/shortest_path.py](reasoning_gym/graphs/shortest_path.py)
- [reasoning_gym/logic/__init__.py](reasoning_gym/logic/__init__.py)
- [reasoning_gym/logic/circuit_logic.py](reasoning_gym/logic/circuit_logic.py)
- [reasoning_gym/logic/propositional_logic.py](reasoning_gym/logic/propositional_logic.py)
- [scripts/generate_gallery.py](scripts/generate_gallery.py)
- [tests/test_calendar_arithmetic.py](tests/test_calendar_arithmetic.py)
- [tests/test_circuit_logic.py](tests/test_circuit_logic.py)
- [tests/test_color_cube_rotation.py](tests/test_color_cube_rotation.py)
- [tests/test_complex_arithmetic.py](tests/test_complex_arithmetic.py)
- [tests/test_count_bits.py](tests/test_count_bits.py)
- [tests/test_course_schedule.py](tests/test_course_schedule.py)
- [tests/test_dice.py](tests/test_dice.py)
- [tests/test_emoji_mystery.py](tests/test_emoji_mystery.py)
- [tests/test_largest_island.py](tests/test_largest_island.py)
- [tests/test_mahjong_puzzle.py](tests/test_mahjong_puzzle.py)
- [tests/test_mini_sudoku.py](tests/test_mini_sudoku.py)
- [tests/test_n_queens.py](tests/test_n_queens.py)
- [tests/test_needle_haystack.py](tests/test_needle_haystack.py)
- [tests/test_number_sequences.py](tests/test_number_sequences.py)
- [tests/test_prime_factorization.py](tests/test_prime_factorization.py)
- [tests/test_propositional_logic.py](tests/test_propositional_logic.py)
- [tests/test_rectangle_count.py](tests/test_rectangle_count.py)
- [tests/test_shortest_path.py](tests/test_shortest_path.py)
- [tests/test_simple_equations.py](tests/test_simple_equations.py)
- [tests/test_string_insertion.py](tests/test_string_insertion.py)
- [tests/test_string_manipulation.py](tests/test_string_manipulation.py)
- [tests/test_sudoku.py](tests/test_sudoku.py)

</details>



## Purpose and Scope

This page provides an overview of the different reasoning task domains available in the Reasoning Gym framework. It describes how tasks are organized into thematic domains, presents the major domain categories, and explains what types of reasoning challenges each domain contains. For information about the core architecture and implementation details, see [Core Architecture](#1.1).

## Organization of Task Domains

The Reasoning Gym organizes its procedural dataset generators into domain-specific modules, each focusing on a particular type of reasoning challenge. This modular organization enables systematic training and evaluation of reasoning capabilities across diverse problem areas.

```mermaid
graph TD
    classDef domain fill:#f9f9f9,stroke:#666,stroke-width:1px;
    
    RG["Reasoning Gym"]
    RG --> ALG["Algorithmic"]
    RG --> ARI["Arithmetic"]
    RG --> GAM["Games"]
    RG --> GRA["Graphs"]
    RG --> ALB["Algebra"]
    RG --> COG["Cognition"]
    RG --> LOG["Logic"]
    RG --> ARC["ARC"]
    RG --> COD["Code"]
    RG --> GEO["Geometry"]
    
    class ALG,ARI,GAM,GRA,ALB,COG,LOG,ARC,COD,GEO domain;
    
    subgraph "Domain Importance"
        ALG
        ARI
        GAM
        GRA
    end
    
    ALG --> ALG1["String Manipulation"]
    ALG --> ALG2["Cryptarithm"]
    ALG --> ALG3["Word Sorting"]
    ALG --> ALG4["Sentence Reordering"]
    ALG --> ALG5["...and many others"]
    
    ARI --> ARI1["Basic Arithmetic"]
    ARI --> ARI2["Decimal Arithmetic"]
    ARI --> ARI3["Calendar Arithmetic"]
    ARI --> ARI4["Prime Factorization"]
    ARI --> ARI5["...and others"]
    
    GAM --> GAM1["Sudoku"]
    GAM --> GAM2["Mini Sudoku"]
    GAM --> GAM3["N-Queens"]
    GAM --> GAM4["Maze"]
    GAM --> GAM5["...and others"]
    
    GRA --> GRA1["Family Relationships"]
    GRA --> GRA2["Largest Island"]
    GRA --> GRA3["Shortest Path"]
    GRA --> GRA4["Course Schedule"]
```

Sources: [reasoning_gym/__init__.py:1-26](), [reasoning_gym/algorithmic/__init__.py:1-156](), [reasoning_gym/arithmetic/__init__.py:1-81](), [reasoning_gym/games/__init__.py:1-72](), [reasoning_gym/graphs/__init__.py:1-24]()

As shown in the diagram, each domain contains multiple specific tasks, with the four highest-importance domains (based on cluster importance scores provided in the system architecture overview) being Algorithmic, Arithmetic, Games, and Graphs.

## Task Domain to Code Mapping

The following diagram illustrates how task domains in the natural language space map to specific code entities and structures in the Reasoning Gym framework:

```mermaid
graph TD
    subgraph "Natural Language Problem Space"
        Algorithm["Algorithmic Problems"]
        Math["Mathematical Problems"]
        GamePuzzles["Games & Puzzles"]
        Relationships["Relationships & Networks"]
        AbstractReasoning["Abstract Reasoning"]
    end
    
    subgraph "Code Entity Space"
        AlgorithmicMod["algorithmic/__init__.py"]
        ArithmeticMod["arithmetic/__init__.py"]
        AlgebraMod["algebra/__init__.py"]
        GamesMod["games/__init__.py"]
        GraphsMod["graphs/__init__.py"]
        LogicMod["logic/__init__.py"]
        CognitionMod["cognition/__init__.py"]
        ARCMod["arc/__init__.py"]
    end
    
    Algorithm --> AlgorithmicMod
    Math --> ArithmeticMod
    Math --> AlgebraMod
    GamePuzzles --> GamesMod
    Relationships --> GraphsMod
    AbstractReasoning --> LogicMod
    AbstractReasoning --> CognitionMod
    AbstractReasoning --> ARCMod
    
    AlgorithmicMod --> StringManip["StringManipulationDataset"]
    AlgorithmicMod --> Crypto["CryptarithmDataset"]
    AlgorithmicMod --> WordSort["WordSortingDataset"]
    
    ArithmeticMod --> BasicMath["BasicArithmeticDataset"]
    ArithmeticMod --> CalendarMath["CalendarArithmeticDataset"]
    ArithmeticMod --> PrimeFactors["PrimeFactorizationDataset"]
    
    GamesMod --> SudokuGame["SudokuDataset"]
    GamesMod --> MiniSudoku["MiniSudokuDataset"]
    GamesMod --> NQueens["NQueensDataset"]
    
    GraphsMod --> Family["FamilyRelationshipsDataset"]
    GraphsMod --> Island["LargestIslandDataset"]
    GraphsMod --> Path["ShortestPathDataset"]
```

Sources: [reasoning_gym/__init__.py:1-26](), [reasoning_gym/algorithmic/__init__.py:1-156](), [reasoning_gym/arithmetic/__init__.py:1-81](), [reasoning_gym/games/__init__.py:1-72](), [reasoning_gym/graphs/__init__.py:1-24](), [reasoning_gym/algebra/__init__.py:1-31](), [reasoning_gym/logic/__init__.py:1-37](), [reasoning_gym/cognition/__init__.py:1-35]()

## Major Task Domains

### Algorithmic

The Algorithmic domain focuses on string manipulation, pattern recognition, and algorithmic thinking skills. It includes a diverse range of tasks involving text processing, counting, sorting, and pattern matching.

| Task Type | Examples | Description |
|-----------|----------|-------------|
| String Manipulation | String Insertion, String Synthesis | Tasks requiring modification of strings according to rules |
| Text Organization | Word Sorting, Sentence Reordering | Tasks focusing on arranging text elements |
| Cryptography | Cryptarithm, Caesar Cipher | Tasks involving encoding and decoding |
| Pattern Recognition | Palindrome Generation, String Splitting | Tasks requiring pattern identification and application |
| Matrix Operations | Rotate Matrix, Spiral Matrix | Tasks involving 2D matrix manipulation |

The Algorithmic domain is the largest collection of tasks in the Reasoning Gym, with over 50 different task types as seen in the [reasoning_gym/algorithmic/__init__.py:1-156]() file.

Sources: [reasoning_gym/algorithmic/__init__.py:1-156](), [reasoning_gym/algorithmic/string_insertion.py:1-138](), [reasoning_gym/algorithmic/string_manipulation.py:1-4]()

### Arithmetic

The Arithmetic domain focuses on numerical operations and calculations. It covers a wide range of arithmetic-related reasoning tasks from basic operations to more specialized calculations.

| Task Type | Examples | Description |
|-----------|----------|-------------|
| Basic Operations | Basic Arithmetic, Chain Sum | Tasks involving addition, subtraction, multiplication, division |
| Specialized Arithmetic | Calendar Arithmetic, Dice, Leg Counting | Tasks requiring specialized computational rules |
| Number Properties | Prime Factorization, GCD, LCM | Tasks focusing on number theory concepts |
| Number Formats | Decimal Arithmetic, Number Format | Tasks involving different number bases and formats |
| Bitwise Operations | Bitwise Arithmetic, Count Bits | Tasks involving binary operations |

Sources: [reasoning_gym/arithmetic/__init__.py:1-81](), [reasoning_gym/arithmetic/prime_factorization.py:1-7](), [reasoning_gym/arithmetic/dice.py:1-7](), [reasoning_gym/arithmetic/calendar_arithmetic.py:1-4]()

### Games

The Games domain focuses on board games, puzzles, and strategic thinking challenges. These tasks often require planning, pattern recognition, and rule application.

| Task Type | Examples | Description |
|-----------|----------|-------------|
| Grid Games | Sudoku, Mini Sudoku | Grid-based puzzles with placement constraints |
| Board Games | N-Queens, Tsumego | Strategic placement problems |
| Path Finding | Maze, Rush Hour | Navigation and path optimization problems |
| Arrangement Puzzles | Tower of Hanoi, Sokoban | Sequential movement puzzles |
| Miscellaneous | Emoji Mystery, Knight Swap | Various other game-related challenges |

The Sudoku and Mini Sudoku tasks generate grid-based puzzles of varying difficulty, as seen in [reasoning_gym/games/sudoku.py:1-284]() and [reasoning_gym/games/mini_sudoku.py:1-265]().

Sources: [reasoning_gym/games/__init__.py:1-72](), [reasoning_gym/games/sudoku.py:1-284](), [reasoning_gym/games/mini_sudoku.py:1-265](), [reasoning_gym/games/n_queens.py:1-186](), [reasoning_gym/games/emoji_mystery.py:1-6]()

### Graphs

The Graphs domain focuses on relationship networks, graph traversal, and structural reasoning. These tasks require understanding connections between entities and navigating complex networks.

| Task Type | Examples | Description |
|-----------|----------|-------------|
| Relationship Networks | Family Relationships | Tasks involving understanding kinship relations |
| Grid-Based Graphs | Largest Island, Shortest Path | Tasks using grid cells as graph nodes |
| Scheduling Problems | Course Schedule | Dependency resolution using topological sorting |
| Advanced Graphs | Quantum Lock | Specialized graph reasoning challenges |

The Family Relationships task tests the ability to understand and navigate kinship networks, while Largest Island involves finding connected components in a grid, and Shortest Path requires optimal path finding.

Sources: [reasoning_gym/graphs/__init__.py:1-24](), [reasoning_gym/graphs/largest_island.py:1-7](), [reasoning_gym/graphs/shortest_path.py:1-7](), [reasoning_gym/graphs/course_schedule.py:1-10]()

## Additional Task Domains

### Algebra

The Algebra domain focuses on algebraic reasoning, equations, and mathematical operations beyond basic arithmetic. It includes tasks that require manipulating variables, solving equations, and working with mathematical structures.

| Task Type | Examples | Description |
|-----------|----------|-------------|
| Equation Solving | Simple Equations, Polynomial Equations | Tasks involving finding variable values |
| Complex Numbers | Complex Arithmetic | Operations with complex numbers |
| Calculus | Simple Integration, Intermediate Integration | Tasks involving integration problems |
| Polynomial Operations | Polynomial Multiplication | Algebraic operations on polynomials |

The Simple Equations task, for example, generates equations with variables and requires finding the values that satisfy the equations, as seen in [reasoning_gym/algebra/simple_equations.py:1-208]().

Sources: [reasoning_gym/algebra/__init__.py:1-31](), [reasoning_gym/algebra/simple_equations.py:1-208](), [reasoning_gym/algebra/complex_arithmetic.py:1-228]()

### Cognition

The Cognition domain focuses on mental models, spatial reasoning, and pattern recognition. These tasks test cognitive abilities beyond simple algorithmic or mathematical reasoning.

| Task Type | Examples | Description |
|-----------|----------|-------------|
| Spatial Reasoning | Color Cube Rotation, Rubik's Cube | Tasks involving 3D spatial transformations |
| Pattern Recognition | Number Sequences, Modulo Grid | Tasks requiring identification of patterns |
| Visual Reasoning | Rectangle Count | Tasks involving counting and visual processing |
| Memory and Search | Needle Haystack | Tasks requiring efficient search within information |

The Color Cube Rotation task, for example, involves mentally tracking the orientation of a cube through a series of rotations, as detailed in [reasoning_gym/cognition/color_cube_rotation.py:1-234]().

Sources: [reasoning_gym/cognition/__init__.py:1-35](), [reasoning_gym/cognition/color_cube_rotation.py:1-234](), [reasoning_gym/cognition/needle_haystack.py:1-161](), [reasoning_gym/cognition/rectangle_count.py:1-6](), [reasoning_gym/cognition/number_sequences.py:1-5]()

### Logic

The Logic domain focuses on logical reasoning, inference, and deduction. These tasks require applying formal logical principles to solve problems.

| Task Type | Examples | Description |
|-----------|----------|-------------|
| Propositional Logic | Propositional Logic, Circuit Logic | Tasks involving boolean logic |
| Logic Puzzles | Knights Knaves, Zebra Puzzles | Classical logic puzzles requiring deduction |
| Syllogistic Reasoning | Syllogism | Tasks involving categorical syllogisms |
| Self-Reference | Self Reference | Puzzles involving self-referential statements |
| Social Logic | Alice in Wonderland | Tasks inspired by reasoning deficits in LLMs |

The Propositional Logic task generates logical statements and requires determining valid conclusions, as seen in [reasoning_gym/logic/propositional_logic.py:1-9]().

Sources: [reasoning_gym/logic/__init__.py:1-37](), [reasoning_gym/logic/propositional_logic.py:1-9](), [reasoning_gym/logic/circuit_logic.py:1-7]()

### ARC (Abstraction and Reasoning Corpus)

The ARC domain contains tasks inspired by the Abstraction and Reasoning Corpus, focusing on pattern recognition and rule induction from visual examples.

| Task Type | Examples | Description |
|-----------|----------|-------------|
| 1D ARC | arc_1d | One-dimensional pattern completion tasks |
| AGI ARC | arc_agi | General abstraction and reasoning tasks |
| Re-ARC | rearc | Re-implementation of ARC challenges |

These tasks involve identifying the pattern transformation rule from examples and applying it to new inputs.

Sources: [GALLERY.md:1-476]()

### Code

The Code domain focuses on programming-related reasoning tasks, such as code understanding, debugging, and generation.

| Task Type | Examples | Description |
|-----------|----------|-------------|
| Programming Languages | BF | Tasks involving the Brainfuck esolang |
| Code I/O | codeio | Tasks with program input/output pairs |
| List Functions | list_functions | Tasks involving list manipulation functions |

These tasks test programming-related reasoning capabilities.

Sources: [GALLERY.md:1-476]()

## Task Domain Distribution

```mermaid
pie
    title "Task Distribution by Domain"
    "Algorithmic" : 50
    "Arithmetic" : 16
    "Games" : 15
    "Graphs" : 5
    "Algebra" : 6
    "Cognition" : 7
    "Logic" : 7
    "ARC" : 3
    "Code" : 3
    "Others" : 10
```

Sources: [GALLERY.md:1-476](), [reasoning_gym/algorithmic/__init__.py:1-156](), [reasoning_gym/arithmetic/__init__.py:1-81](), [reasoning_gym/games/__init__.py:1-72](), [reasoning_gym/graphs/__init__.py:1-24](), [reasoning_gym/algebra/__init__.py:1-31](), [reasoning_gym/cognition/__init__.py:1-35](), [reasoning_gym/logic/__init__.py:1-37]()

## Task Implementation Pattern

Each task in Reasoning Gym follows a consistent implementation pattern:

```mermaid
classDiagram
    class TaskConfig {
        +parameters
        +seed
        +size
        +validate()
    }
    
    class TaskDataset {
        +__init__(config)
        +__getitem__(idx)
        +score_answer(answer, entry)
    }
    
    class TaskCurriculum {
        +__init__()
        +_define_attributes()
        +generate_configuration()
    }
    
    TaskConfig <-- TaskDataset : uses
    TaskConfig <-- TaskCurriculum : modifies
    TaskDataset <-- Factory : registers
    TaskCurriculum <-- Factory : registers
```

Sources: [reasoning_gym/algebra/simple_equations.py:1-208](), [reasoning_gym/cognition/color_cube_rotation.py:1-234](), [reasoning_gym/games/mini_sudoku.py:1-265](), [reasoning_gym/algorithmic/string_insertion.py:1-138]()

For each task domain, there are multiple tasks implemented following this pattern. Each task typically consists of:

1. A **Config** class that defines parameters controlling task generation
2. A **Dataset** class that implements the ProceduralDataset interface
3. A **Curriculum** class that defines progression paths for difficulty levels

This consistent structure allows for uniform interaction with all tasks in the framework, regardless of their domain.

## Summary

The Reasoning Gym provides over 100 procedural datasets organized into domain-specific modules. The major domains include:

1. **Algorithmic** - String manipulation and algorithmic thinking tasks (50+ tasks)
2. **Arithmetic** - Numerical computation and mathematical tasks (16 tasks)
3. **Games** - Board games and puzzles (15 tasks)
4. **Graphs** - Network and relationship tasks (5 tasks)

Additional domains include Algebra, Cognition, Logic, ARC, Code, and others, covering a comprehensive range of reasoning capabilities. This organization enables systematic training and evaluation of reasoning models across diverse problem domains.

Sources: [README.md:1-70](), [pyproject.toml:1-85](), [GALLERY.md:1-476]()

---

# Page: Using the Gallery

# Using the Gallery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GALLERY.md](GALLERY.md)
- [pyproject.toml](pyproject.toml)
- [reasoning_gym/__init__.py](reasoning_gym/__init__.py)
- [scripts/generate_gallery.py](scripts/generate_gallery.py)

</details>



The Reasoning Gym Dataset Gallery provides a comprehensive overview of all available datasets in the library. This document explains how to use the gallery to explore and understand the various datasets, their configurations, and example tasks they generate. This page focuses specifically on the gallery feature itself - for information about creating your own datasets, see [Custom Dataset Creation](#9.1).

## Gallery Purpose and Contents

The Dataset Gallery serves as a browsable catalog of the 100+ procedural reasoning datasets available in the Reasoning Gym. Each dataset entry includes:

1. The dataset name and brief description
2. Whether the dataset supports curriculum learning
3. Default configuration parameters
4. Three representative example tasks with questions, answers, and metadata

This standardized format makes it easy to quickly evaluate datasets for your specific training or evaluation needs.

```mermaid
flowchart TD
    subgraph "Gallery"
        Header["Gallery Header"]
        Index["Dataset Index (100+ datasets)"]
        DatasetSections["Dataset Sections"]
        
        Header --> Index
        Index --> DatasetSections
        
        subgraph "Each Dataset Section"
            Name["Dataset Name"]
            Description["Description"]
            Config["Default Configuration"]
            Examples["Example Tasks (3)"]
            
            Name --> Description
            Description --> Config
            Config --> Examples
        end
    end
```

Sources: [GALLERY.md:1-108](), [scripts/generate_gallery.py:11-66]()

## Accessing and Reading the Gallery

### Browsing the Gallery

The gallery is available in the repository as `GALLERY.md`. It starts with an alphabetical index of all available datasets, each with an indication of whether it supports curriculum learning:

- ✅ = Has curriculum 
- ❌ = No curriculum

Each dataset name in the index links to its detailed section further down in the document.

```mermaid
classDiagram
    class "Gallery Structure" {
        +Header
        +Dataset Index
        +Dataset Sections
    }
    
    class "Dataset Index" {
        +Alphabetical List
        +Curriculum Support Indicators
        +Anchor Links
    }
    
    class "Dataset Section" {
        +Name and Description
        +Default Configuration
        +Example Tasks
        +Task Metadata
    }
    
    "Gallery Structure" *-- "Dataset Index" : contains
    "Gallery Structure" *-- "Dataset Section" : contains multiple
    "Dataset Index" --> "Dataset Section" : links to
```

Sources: [GALLERY.md:4-108](), [scripts/generate_gallery.py:18-26]()

### Understanding Dataset Sections

Each dataset section in the gallery follows a consistent structure:

1. **Dataset Name and Description**: The name of the dataset with an optional description of its purpose and functionality.

2. **Default Configuration**: Shows the parameters that control the dataset's behavior, displayed in Python syntax. For example:
   ```python
   min_terms = 2
   max_terms = 6
   min_digits = 1
   max_digits = 4
   operators = ('+', '-', '*', '/')
   allow_parentheses = True
   allow_negation = True
   seed = 42
   size = 500
   ```

3. **Example Tasks**: Three representative tasks generated by the dataset, each including:
   - The question text
   - The expected answer
   - Metadata that provides insights into how the task was generated

The examples use a consistent seed (42) to ensure reproducibility when you create the dataset yourself.

Sources: [GALLERY.md:110-1006](), [scripts/generate_gallery.py:28-65]()

## Using the Gallery for Dataset Selection

### Finding Appropriate Datasets

The gallery helps you identify suitable datasets for specific reasoning capabilities you want to train or evaluate. Here's a systematic approach:

1. **Browse the index** to identify potential datasets based on their names.
2. **Read the descriptions** to understand what reasoning skills each dataset targets.
3. **Examine the configurations** to see the adjustable parameters.
4. **Review the examples** to assess task difficulty and format.

For instance, if you're looking for arithmetic reasoning datasets, you might explore `basic_arithmetic`, `decimal_arithmetic`, or `chain_sum`. Or for graph-based reasoning, you could examine `largest_island`, `shortest_path`, or `family_relationships`.

### From Gallery to Implementation

Once you've identified a dataset of interest from the gallery, you can create it in your code using the `create_dataset` function:

```python
from reasoning_gym import create_dataset

# Create with default configuration (as shown in gallery)
dataset = create_dataset("basic_arithmetic")

# Or customize the configuration
dataset = create_dataset("basic_arithmetic", 
                         min_terms=3, 
                         max_terms=5,
                         operators=['+', '-'])
```

The gallery examples use a fixed seed (42), which you can replicate to get identical examples or change for different variations.

```mermaid
sequenceDiagram
    participant "Developer" as dev
    participant "Gallery" as gallery
    participant "reasoning_gym" as rgym
    participant "Dataset" as dataset
    
    dev->>gallery: "Browse datasets"
    dev->>gallery: "Review examples"
    dev->>gallery: "Note configuration"
    dev->>rgym: "import create_dataset"
    dev->>rgym: "create_dataset(name, **params)"
    rgym->>dataset: "Instantiate dataset"
    dataset->>dev: "Return dataset object"
    dev->>dataset: "Access tasks via dataset[i]"
```

Sources: [GALLERY.md:110-1006](), [reasoning_gym/__init__.py:5-7]()

## The Gallery Generation Process

The gallery is generated by the script `scripts/generate_gallery.py`. This script:

1. Accesses all registered datasets through the `DATASETS` registry
2. Creates each dataset with a fixed seed (42)
3. Extracts documentation, default configuration, and examples
4. Formats everything as markdown
5. Writes the output to `GALLERY.md`

```mermaid
flowchart TD
    registry["Factory.DATASETS Registry"]
    script["generate_gallery.py"]
    datasets["Dataset Classes"]
    gallery["GALLERY.md"]
    
    registry -->|"Provides dataset\nregistry"| script
    datasets -->|"Instantiated with\ndefault config"| script
    script -->|"For each dataset:\n1. Get docstring\n2. Get configuration\n3. Generate examples"| gallery
```

Sources: [scripts/generate_gallery.py:1-88]()

## Practical Examples of Using the Gallery

### Exploring Dataset Complexity

The gallery provides insights into task complexity through both the configuration parameters and the examples. For instance, comparing the `basic_arithmetic` dataset:

```python
# From basic_arithmetic configuration
min_terms = 2
max_terms = 6
min_digits = 1
max_digits = 4
operators = ('+', '-', '*', '/')
```

With its examples:
```
Question: Calculate -5 * -6.
Answer: 30
```

This shows you can expect tasks ranging from simple two-term operations to more complex multi-term expressions with different operators.

### Understanding Dataset Metadata

Each example includes metadata that provides additional context about how the task was generated. This metadata can be helpful for understanding task difficulty and generation parameters:

```
Metadata: {'source_dataset': 'basic_arithmetic', 'source_index': 0, 'expression': '-5 * -6', 'num_terms': 2, 'num_digits': 1, 'difficulty': {'num_terms': (2, 6), 'num_digits': (1, 4)}}
```

This shows:
- The source dataset
- The index in the dataset
- The raw expression
- Number of terms (2)
- Number of digits (1)
- Difficulty parameters

### Curriculum Learning Support

The gallery index indicates which datasets support curriculum learning (✅) versus those that don't (❌). For datasets with curriculum support, you can progressively increase difficulty, making them suitable for training models with gradually increasing challenge levels.

Sources: [GALLERY.md:4-8](), [GALLERY.md:973-1006]()

## Gallery in the Repository Structure

The Dataset Gallery fits into the broader Reasoning Gym architecture as a showcase of available datasets. It provides a user-friendly view of the datasets registered in the factory system.

```mermaid
graph TD
    subgraph "Repository Structure"
        factory["reasoning_gym.factory"]
        datasets["Dataset Implementations"]
        gallery["GALLERY.md"]
        script["generate_gallery.py"]
        
        factory -->|"Registers"| datasets
        script -->|"Reads from"| factory
        script -->|"Instantiates"| datasets
        script -->|"Generates"| gallery
    end
    
    subgraph "User Interaction"
        user["User/Developer"]
        code["Application Code"]
        
        user -->|"Browses"| gallery
        user -->|"Writes"| code
        gallery -->|"Informs"| code
        code -->|"Uses"| factory
    end
```

Sources: [scripts/generate_gallery.py:8-9](), [reasoning_gym/__init__.py:5-7]()

## Summary

The Dataset Gallery is a valuable resource for exploring the capabilities of the Reasoning Gym. By examining the gallery:

1. You can quickly identify datasets suitable for specific reasoning skills
2. You can understand the configurable parameters for each dataset 
3. You can see representative examples to assess task difficulty and format
4. You can determine which datasets support curriculum learning

This knowledge helps you make informed decisions about which datasets to use for training, fine-tuning, or evaluating language models on various reasoning tasks.

Sources: [GALLERY.md:1-108](), [scripts/generate_gallery.py:11-66]()

---

# Page: Algorithmic Tasks

# Algorithmic Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [reasoning_gym/algorithmic/__init__.py](reasoning_gym/algorithmic/__init__.py)
- [reasoning_gym/algorithmic/string_insertion.py](reasoning_gym/algorithmic/string_insertion.py)
- [reasoning_gym/algorithmic/string_manipulation.py](reasoning_gym/algorithmic/string_manipulation.py)
- [tests/test_string_insertion.py](tests/test_string_insertion.py)
- [tests/test_string_manipulation.py](tests/test_string_manipulation.py)

</details>



## Purpose and Scope

This page provides a comprehensive overview of the Algorithmic Tasks domain within the Reasoning Gym framework. Algorithmic tasks represent the largest and most diverse category of reasoning challenges in the framework, designed to evaluate and train language models on procedural thinking, pattern recognition, and rule application capabilities.

Algorithmic tasks focus on systematic manipulation of data structures (particularly strings and matrices) according to specified rules or patterns. These tasks are especially valuable for assessing a model's ability to:

1. Follow explicit step-by-step instructions
2. Apply transformation rules consistently
3. Track state changes through sequential operations
4. Recognize and manipulate patterns

For information about other task domains, see [Task Domains](#1.2).

Sources: [reasoning_gym/algorithmic/__init__.py:1-7](), [README.md:8-12]()

## Architecture and Organization

Algorithmic tasks follow the core architecture of the Reasoning Gym framework, with each task comprising three main components:

```mermaid
classDiagram
    class "ProceduralDataset" {
        +config
        +seed
        +size
        +__getitem__(idx)
        +score_answer(answer, entry)
    }
    
    class "TaskConfig" {
        +size
        +seed
        +validate()
        +task-specific parameters
    }
    
    class "BaseCurriculum" {
        +_define_attributes()
        +increment_attr_level(attr)
        +decrement_attr_level(attr)
        +generate_configuration(base)
    }
    
    "TaskConfig" <-- "AlgorithmicTaskDataset" : configures
    "ProceduralDataset" <|-- "AlgorithmicTaskDataset"
    "BaseCurriculum" <|-- "AlgorithmicTaskCurriculum"
    "AlgorithmicTaskCurriculum" --> "TaskConfig" : generates
    
    note for "AlgorithmicTaskDataset" "Task-specific dataset implementations\n(StringInsertionDataset, CryptarithmDataset, etc.)"
    note for "TaskConfig" "Task-specific configuration classes\n(StringInsertionConfig, CryptarithmConfig, etc.)"
    note for "AlgorithmicTaskCurriculum" "Task-specific curriculum classes\n(StringInsertionCurriculum, CryptarithmCurriculum, etc.)"
```

**Algorithmic Task Components**

Each algorithmic task in the system follows this pattern:

1. **Config Class**: Defines parameters controlling task generation such as length, complexity, and variability
2. **Dataset Class**: Implements the procedural generation logic for creating questions and verifying answers
3. **Curriculum Class**: Defines difficulty progression by adjusting configuration parameters

Sources: [reasoning_gym/algorithmic/__init__.py:9-155]()

### Task Categories

The algorithmic tasks in Reasoning Gym can be categorized as follows:

```mermaid
graph TD
    AlgoTasks["Algorithmic Tasks"] --> StringManip["String Manipulation"]
    AlgoTasks --> TextProc["Text Processing"]
    AlgoTasks --> MatrixOps["Matrix Operations"]
    AlgoTasks --> PatternRecog["Pattern Recognition"]
    AlgoTasks --> Other["Other Algorithmic Tasks"]
    
    StringManip --> |"string_insertion.py"| StringIns["String Insertion"]
    StringManip --> |"string_manipulation.py"| StringManipulation["String Transformation"]
    StringManip --> |"string_splitting.py\nstring_synthesis.py"| StringOther["Other String Tasks"]
    
    TextProc --> |"word_sorting.py"| WordSort["Word Sorting"]
    TextProc --> |"sentence_reordering.py"| SentenceReorder["Sentence Reordering"]
    TextProc --> |"spell_backward.py"| SpellBackward["Spell Backward"]
    
    MatrixOps --> |"rotate_matrix.py"| RotateMatrix["Rotate Matrix"]
    MatrixOps --> |"spiral_matrix.py"| SpiralMatrix["Spiral Matrix"]
    MatrixOps --> |"binary_matrix.py"| BinaryMatrix["Binary Matrix"]
    
    PatternRecog --> |"game_of_life.py"| GameOfLife["Game of Life"]
    PatternRecog --> |"cryptarithm.py"| Cryptarithm["Cryptarithm"]
    
    Other --> |"base_conversion.py"| BaseConversion["Base Conversion"]
    Other --> |"count_primes.py"| CountPrimes["Count Primes"]
    Other --> |"jugs.py"| Jugs["Water Jugs Problem"]
```

Sources: [reasoning_gym/algorithmic/__init__.py:9-155]()

## Implementation Pattern

Most algorithmic tasks follow a similar implementation pattern:

```mermaid
sequenceDiagram
    participant User
    participant Factory as "Factory.create_dataset()"
    participant Config as "TaskConfig"
    participant Dataset as "TaskDataset"
    participant Curriculum as "TaskCurriculum"
    
    User->>Factory: create_dataset('task_name')
    Factory->>Config: initialize with defaults
    Factory->>Dataset: create(config)
    Dataset->>Dataset: initialize(config, seed, size)
    User->>Dataset: __getitem__(idx)
    Dataset->>Dataset: generate question/answer
    Dataset-->>User: {question, answer, metadata}
    User->>Dataset: score_answer(answer, entry)
    Dataset->>Dataset: verify answer correctness
    Dataset-->>User: score (0.0-1.0)
    
    User->>Curriculum: increment_attr_level('attr')
    Curriculum->>Config: adjust difficulty parameters
    User->>Factory: create_dataset('task_name', **new_config)
```

Sources: [reasoning_gym/algorithmic/string_insertion.py:47-93](), [reasoning_gym/algorithmic/string_manipulation.py:51-197]()

## Key Algorithmic Task Types

### String Manipulation Tasks

String manipulation tasks involve transforming strings according to specific rules. These tasks test the ability to parse, transform, and generate text based on explicit patterns.

#### Example: String Insertion

The String Insertion task requires inserting characters at specific positions in a string based on pattern matching rules.

```
Given a string consisting of characters A, B, C, D, and E, insert a character after each matched substring:
- Insert 'A' after 'ABCD'
- Insert 'B' after 'BCDE'
- Insert 'C' after 'CDEA'
- Insert 'D' after 'DEAB'
- Insert 'E' after 'EABC'
```

Implementation details:
- Configuration controls string length (min/max)
- Dataset generates random strings using the vocabulary A-E
- Answer verification compares exact match or accepts character lists

Sources: [reasoning_gym/algorithmic/string_insertion.py:1-137](), [tests/test_string_insertion.py:1-130]()

#### Example: String Transformation

This task involves repeatedly applying a set of transformation rules to a string until no further changes can be made or a previously seen state is encountered.

```
Transform string "abcbc" according to these rules (applied in order):
1. If string starts with 'ab', replace it with 'ca'
2. If string ends with 'bc', replace it with 'aa'
...and so on
```

Implementation details:
- Configurable string length and number of rules
- Rules are defined as lambda functions that check conditions and return transformed strings
- State tracking prevents infinite loops

Sources: [reasoning_gym/algorithmic/string_manipulation.py:1-226](), [tests/test_string_manipulation.py:1-287]()

### Text Processing Tasks

Text processing tasks involve higher-level operations on text, such as working with words and sentences.

#### Word Sorting

This task involves sorting words according to various criteria (alphabetically, by length, etc.) or transforming text.

#### Sentence Reordering

This task requires reordering sentences to form a coherent paragraph, testing both understanding of sequence and logical flow.

### Matrix Operations

Matrix operation tasks involve manipulating 2D grids of values according to specific rules.

#### Examples:
- **Rotate Matrix**: Rotate a matrix by 90, 180, or 270 degrees
- **Spiral Matrix**: Generate or traverse a matrix in spiral order
- **Binary Matrix**: Perform operations on matrices of 0s and 1s

### Pattern Recognition Tasks

Pattern recognition tasks require identifying and applying patterns across different types of data.

#### Cryptarithm

Cryptarithm puzzles replace digits with letters in arithmetic operations, requiring the solver to determine which letter represents which digit.

#### Game of Life

Based on Conway's Game of Life, this task requires simulating cellular automaton rules to predict future states of a grid.

## Curriculum and Difficulty Progression

Algorithmic tasks implement curriculum learning through adjustable difficulty parameters. Each task defines specific attributes that can be incrementally increased or decreased to modify task complexity.

```mermaid
graph TD
    subgraph "String Insertion Curriculum"
        StringInsertionCurr["StringInsertionCurriculum"]
        StringInsertionCurr --> StringLength["string_length attribute"]
        StringLength --> Levels["Levels: [10, 50, 100, 500]"]
    end
    
    subgraph "String Manipulation Curriculum"
        StringManipCurr["StringManipulationCurriculum"]
        StringManipCurr --> StringLengthSM["string_length attribute"]
        StringManipCurr --> RuleCount["num_rules attribute"]
        RuleCount --> RuleLevels["Levels: [3, 5, 10, 15, 20]"]
    end
    
    User["User/System"] --> |"increment_attr_level('string_length')"| StringInsertionCurr
    User --> |"decrement_attr_level('num_rules')"| StringManipCurr
    StringInsertionCurr --> Config["Generated Configuration"]
    StringManipCurr --> Config
    Config --> Dataset["AlgorithmicTaskDataset"]
```

Common difficulty dimensions across algorithmic tasks include:
- Input length (string length, matrix size)
- Rule complexity (number of rules, rule interactions)
- Output complexity (transformation steps required)

Sources: [reasoning_gym/algorithmic/string_insertion.py:120-135](), [reasoning_gym/algorithmic/string_manipulation.py:200-222]()

## Usage Example

Here's a simple example of using an algorithmic task:

```python
import reasoning_gym

# Create a string insertion dataset with default parameters
dataset = reasoning_gym.create_dataset('string_insertion', size=10, seed=42)

# Get a specific question
item = dataset[0]
print(f"Question: {item['question']}")
print(f"Answer: {item['answer']}")

# Score a proposed answer
score = dataset.score_answer("ABCABC", item)
print(f"Score: {score}")  # 0.0 if incorrect, 1.0 if correct

# Create a more difficult version using curriculum
dataset = reasoning_gym.create_dataset(
    'string_insertion', 
    min_string_length=50,
    max_string_length=100,
    size=10, 
    seed=42
)
```

Sources: [README.md:34-54]()

## Complete Task List

The algorithmic tasks domain includes a wide variety of tasks, each testing different reasoning capabilities:

| Task Category | Task Name | Description |
|---------------|-----------|-------------|
| String Manipulation | String Insertion | Insert characters based on substring patterns |
| String Manipulation | String Manipulation | Apply transformation rules to strings |
| String Manipulation | String Splitting | Split strings according to rules |
| String Manipulation | String Synthesis | Generate strings based on patterns |
| Text Processing | Word Sorting | Sort words based on various criteria |
| Text Processing | Sentence Reordering | Arrange sentences in logical order |
| Text Processing | Word Sequence Reversal | Reverse sequences of words |
| Text Processing | Spell Backward | Spell words in reverse |
| Matrix Operations | Rotate Matrix | Rotate a matrix clockwise/counterclockwise |
| Matrix Operations | Spiral Matrix | Generate/traverse matrices in spiral order |
| Matrix Operations | Binary Matrix | Manipulate matrices of 0s and 1s |
| Matrix Operations | Pool Matrix | Apply pooling operations to matrices |
| Pattern Recognition | Game of Life | Simulate cellular automaton rules |
| Pattern Recognition | Cryptarithm | Solve letter-to-digit mapping puzzles |
| Other | Base Conversion | Convert numbers between different bases |
| Other | Count Primes | Count prime numbers within a range |
| Other | Graph Coloring | Color graph nodes with minimal colors |

Sources: [reasoning_gym/algorithmic/__init__.py:9-155]()

For more detailed information about specific algorithmic task types, see:
- [String Manipulation Tasks](#2.1)
- [Cryptarithm Tasks](#2.2)
- [Text Processing Tasks](#2.3)

---

# Page: String Manipulation Tasks

# String Manipulation Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [reasoning_gym/algorithmic/__init__.py](reasoning_gym/algorithmic/__init__.py)
- [reasoning_gym/algorithmic/string_insertion.py](reasoning_gym/algorithmic/string_insertion.py)
- [reasoning_gym/algorithmic/string_manipulation.py](reasoning_gym/algorithmic/string_manipulation.py)
- [tests/test_string_insertion.py](tests/test_string_insertion.py)
- [tests/test_string_manipulation.py](tests/test_string_manipulation.py)

</details>



## Purpose and Scope

This document describes the string manipulation tasks within the Reasoning Gym framework. These tasks focus on algorithmic string transformations that require following specific rules or patterns. The string manipulation tasks are part of the algorithmic domain, which is the most significant component in the Reasoning Gym by importance score.

String manipulation tasks test a model's ability to:
- Apply transformation rules to strings
- Track state changes through multiple operations
- Follow specific insertion patterns
- Manipulate characters according to well-defined rules

For information on other algorithmic tasks like Cryptarithm, see [Cryptarithm Tasks](#2.2), and for text processing like word sorting and sentence reordering, see [Text Processing Tasks](#2.3).

Sources: [reasoning_gym/algorithmic/__init__.py:1-7](), [README.md:8-10]()

## String Manipulation Tasks Overview

String manipulation tasks involve applying specific operations to strings to transform them according to defined rules. The Reasoning Gym includes two main string manipulation task types:

1. **String Insertion** - Inserting characters into strings based on substring pattern matching
2. **String Manipulation** - Repeatedly applying transformation rules to strings until a final state is reached

These tasks are procedurally generated, allowing for virtually unlimited training examples with configurable difficulty levels.

```mermaid
flowchart TD
    subgraph "String Manipulation Tasks Domain"
        StringInsertionTask["StringInsertionDataset"] --> |"Inserts characters based on\nsubstring patterns"| Example1["Example: ABCDE → ABCDAE"]
        StringManipulationTask["StringManipulationDataset"] --> |"Applies rule transformations\nrepeatedly"| Example2["Example: abcbb → bbcbbc"]
    end
    
    subgraph "Curriculums"
        StringInsertionCurriculum --> |"Controls"| StringInsertionDifficulty["Difficulty Parameters:\n- string_length (10-500)"]
        StringManipulationCurriculum --> |"Controls"| StringManipulationDifficulty["Difficulty Parameters:\n- string_length (10-500)\n- num_rules (3-20)"]
    end
    
    ReasGym["ReasoningGym Framework"] --> |"contains"| StringManipulationTasks["String Manipulation Tasks"]
    StringManipulationTasks --> StringInsertionTask
    StringManipulationTasks --> StringManipulationTask
    StringInsertionTask --> |"configures"| StringInsertionCurriculum
    StringManipulationTask --> |"configures"| StringManipulationCurriculum
```

Sources: [reasoning_gym/algorithmic/string_insertion.py:1-8](), [reasoning_gym/algorithmic/string_manipulation.py:1-8]()

## String Insertion Task

The String Insertion task requires inserting characters into a string based on specific substring pattern matching rules. This task tests a model's ability to follow a sequence of pattern matching rules and perform character insertions.

### Implementation Details

The String Insertion task operates with the following key components:

```mermaid
classDiagram
    class StringInsertionConfig {
        +min_string_length: int
        +max_string_length: int
        +size: int
        +seed: Optional[int]
        +validate()
    }
    
    class StringInsertionDataset {
        +vocabulary: List[str]
        +insertion_rules: List[Tuple]
        +__getitem__(idx: int): dict
        +_get_answer(string: str): str
        +score_answer(answer: str, entry: dict): float
    }
    
    class StringInsertionCurriculum {
        +_define_attributes()
        +increment_attr_level(attr)
        +decrement_attr_level(attr)
        +generate_configuration(base): StringInsertionConfig
    }
    
    StringInsertionConfig <-- StringInsertionDataset: configures
    StringInsertionConfig <-- StringInsertionCurriculum: generates
    BaseDataset <|-- StringInsertionDataset: inherits
    BaseCurriculum <|-- StringInsertionCurriculum: inherits
```

#### Task Generation Process

1. A string of configurable length is generated using characters from the vocabulary (A, B, C, D, E)
2. The task requires following insertion rules:
   - If "ABCD" is found, insert "A" after it
   - If "BCDE" is found, insert "B" after it
   - If "CDEA" is found, insert "C" after it
   - If "DEAB" is found, insert "D" after it
   - If "EABC" is found, insert "E" after it
3. After inserting a character, the search continues from the next position (not including the newly inserted character)

#### Example

```
Input string: "ABCDE"
Matches pattern: "ABCD"
After insertion: "ABCDAE"
```

### Configuration Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| min_string_length | 5 | Minimum length of generated strings |
| max_string_length | 20 | Maximum length of generated strings |
| size | 500 | Virtual dataset size |
| seed | None | Random seed for deterministic generation |

The difficulty of String Insertion tasks can be adjusted using the curriculum system, which primarily controls the length of the strings.

Sources: [reasoning_gym/algorithmic/string_insertion.py:32-45](), [reasoning_gym/algorithmic/string_insertion.py:126-134]()

## String Manipulation Task

The String Manipulation task focuses on repeatedly applying transformation rules to a string until no further transformations can be performed or a state is repeated. This tests a model's ability to track state changes through multiple rule applications.

### Implementation Details

The String Manipulation task operates with the following components:

```mermaid
classDiagram
    class StringManipulationConfig {
        +min_string_length: int
        +max_string_length: int
        +min_num_rules: int
        +max_num_rules: int
        +size: int
        +seed: Optional[int]
        +validate()
    }
    
    class StringManipulationDataset {
        +vocabulary: List[str]
        +rules: List[Tuple]
        +__getitem__(idx: int): dict
        +_apply_rule(string: str, rules: List): Tuple
        +_get_all_transforms(string: str, rules: List): List
    }
    
    class StringManipulationCurriculum {
        +_define_attributes()
        +increment_attr_level(attr)
        +decrement_attr_level(attr)
        +generate_configuration(base): StringManipulationConfig
    }
    
    StringManipulationConfig <-- StringManipulationDataset: configures
    StringManipulationConfig <-- StringManipulationCurriculum: generates
    BaseDataset <|-- StringManipulationDataset: inherits
    BaseCurriculum <|-- StringManipulationCurriculum: inherits
```

#### Task Generation Process

1. A string of configurable length is generated using characters from the vocabulary (a, b, c)
2. A subset of transformation rules is selected from a predefined set (e.g., "If the string prefix is 'ab', replace it with 'ca'")
3. Rules are evaluated in order, and the first applicable rule is applied
4. The process repeats with the new string until no further transformations are possible, or a state is repeated
5. All intermediate states are tracked to determine the final answer

#### Example Transformation Rules:

- If the string prefix is 'ab', replace it with 'ca'
- If the string suffix is 'ac', replace it with 'cb'
- If the string contains 'abc', replace the first occurrence with 'cab'

### Configuration Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| min_string_length | 5 | Minimum length of generated strings |
| max_string_length | 20 | Maximum length of generated strings |
| min_num_rules | 3 | Minimum number of transformation rules |
| max_num_rules | 8 | Maximum number of transformation rules |
| size | 500 | Virtual dataset size |
| seed | None | Random seed for deterministic generation |

The difficulty of String Manipulation tasks can be adjusted using the curriculum system, which controls both the string length and the number of transformation rules applied.

Sources: [reasoning_gym/algorithmic/string_manipulation.py:30-48](), [reasoning_gym/algorithmic/string_manipulation.py:204-222]()

## Curriculum Learning Integration

Both string manipulation tasks integrate with the Reasoning Gym's curriculum learning system, allowing for progressive difficulty adjustment.

```mermaid
flowchart TD
    subgraph "String Insertion Curriculum"
        StringInsertionCurr["StringInsertionCurriculum"] --> |"defines"| StringLengthAttr1["RangeAttributeDefinition:\nstring_length (10-500)"]
    end
    
    subgraph "String Manipulation Curriculum"
        StringManipulationCurr["StringManipulationCurriculum"] --> |"defines"| StringLengthAttr2["RangeAttributeDefinition:\nstring_length (10-500)"]
        StringManipulationCurr --> |"defines"| NumRulesAttr["RangeAttributeDefinition:\nnum_rules (3-20)"]
    end
    
    subgraph "Curriculum Usage Flow"
        Config["Base Configuration"] --> CurriculumSystem["Curriculum System"]
        CurriculumSystem --> |"increment_attr_level(attr)"| IncreaseDifficulty["Increased Difficulty Config"]
        CurriculumSystem --> |"decrement_attr_level(attr)"| DecreaseDifficulty["Decreased Difficulty Config"]
        IncreaseDifficulty --> Dataset1["Harder Dataset"]
        DecreaseDifficulty --> Dataset2["Easier Dataset"]
    end
    
    StringInsertionCurr --- CurriculumSystem
    StringManipulationCurr --- CurriculumSystem
```

### String Insertion Curriculum

The String Insertion curriculum focuses primarily on adjusting the string length to control difficulty.

```python
# String Insertion curriculum defines a single difficulty attribute
RangeAttributeDefinition(
    name="string_length",
    levels=[10, 50, 100, 500],
    description="Length of the string",
    lower_field_name="min_string_length",
    upper_field_name="max_string_length",
    ensure_interval=True,
)
```

### String Manipulation Curriculum

The String Manipulation curriculum provides more fine-grained difficulty control by adjusting both string length and the number of transformation rules.

```python
# String Manipulation curriculum defines two difficulty attributes
RangeAttributeDefinition(
    name="string_length",
    levels=[10, 50, 100, 500],
    description="Length of the string",
    lower_field_name="min_string_length",
    upper_field_name="max_string_length",
    ensure_interval=True,
),
RangeAttributeDefinition(
    name="num_rules",
    levels=[3, 5, 10, 15, 20],
    description="Number of rules to apply",
    lower_field_name="min_num_rules",
    upper_field_name="max_num_rules",
    ensure_interval=True,
)
```

Sources: [reasoning_gym/algorithmic/string_insertion.py:120-134](), [reasoning_gym/algorithmic/string_manipulation.py:200-222]()

## Dataset Integration and Usage

String manipulation tasks are registered with the Reasoning Gym factory system, allowing them to be created using the standard factory interface.

```mermaid
sequenceDiagram
    participant User
    participant Factory as "Factory.create_dataset"
    participant Config as "StringXxxConfig"
    participant Dataset as "StringXxxDataset"
    participant Curriculum as "StringXxxCurriculum"
    
    User->>Factory: create_dataset("string_insertion", size=10, seed=42)
    Factory->>Config: Create config with specified parameters
    Factory->>Curriculum: Handle curriculum parameters if specified
    Factory->>Dataset: Create dataset with config
    Dataset-->>User: Return dataset instance
    
    User->>Dataset: dataset[0] (access item)
    activate Dataset
    Dataset->>Dataset: Generate question & answer
    Dataset-->>User: Return {"question": "...", "answer": "...", "metadata": {...}}
    deactivate Dataset
    
    User->>Dataset: score_answer(answer, entry)
    activate Dataset
    Dataset->>Dataset: Verify answer correctness
    Dataset-->>User: Return score (0.0-1.0)
    deactivate Dataset
```

### Example Usage

```python
import reasoning_gym

# Create a string insertion dataset
data = reasoning_gym.create_dataset('string_insertion', size=10, seed=42)

# Access a single item
item = data[0]
print(f"Question: {item['question']}")
print(f"Answer: {item['answer']}")

# Verify an answer
score = data.score_answer(answer="ABCDAE", entry=item)
print(f"Score: {score}")  # 1.0 if correct, 0.0 if incorrect
```

Sources: [reasoning_gym/algorithmic/string_insertion.py:137](), [reasoning_gym/algorithmic/string_manipulation.py:225](), [README.md:34-44]()

---

# Page: Cryptarithm Tasks

# Cryptarithm Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reasoning_gym/algorithmic/cryptarithm.py](reasoning_gym/algorithmic/cryptarithm.py)
- [reasoning_gym/algorithmic/palindrome_generation.py](reasoning_gym/algorithmic/palindrome_generation.py)
- [reasoning_gym/algorithmic/rotten_oranges.py](reasoning_gym/algorithmic/rotten_oranges.py)
- [reasoning_gym/arithmetic/leg_counting.py](reasoning_gym/arithmetic/leg_counting.py)
- [tests/test_cryptarithm.py](tests/test_cryptarithm.py)
- [tests/test_leg_counting.py](tests/test_leg_counting.py)
- [tests/test_palindrome.py](tests/test_palindrome.py)
- [tests/test_rotten_oranges.py](tests/test_rotten_oranges.py)

</details>



This document describes the Cryptarithm task dataset in the Reasoning Gym framework. Cryptarithm tasks are mathematical puzzles where letters represent digits in an arithmetic equation (specifically addition problems). These tasks test a language model's ability to deduce digit-to-letter mappings and solve constrained mathematical problems.

## Overview

Cryptarithms (also called alphametics) are puzzles where letters represent digits in an arithmetic operation. In the Reasoning Gym implementation, each puzzle follows this format:

```
   WORD1
 + WORD2
[+ WORD3]
---------
   RESULT
```

Each letter corresponds to exactly one digit (0-9), and each digit is used at most once. By default, leading letters cannot represent zero (a common constraint in cryptarithms), though this constraint can be configured.

```mermaid
graph TD
    subgraph "Cryptarithm Example"
        P1["SEND"] -->|"+"| P2["MORE"]
        P2 -->|"="| R["MONEY"]
        Mapping["S=9, E=5, N=6, D=7, M=1, O=0, R=8, Y=2"]
    end
    
    subgraph "Translated Values"
        N1["9567"] -->|"+"| N2["1085"]
        N2 -->|"="| NR["10652"]
    end
    
    P1 -.->|"maps to"| N1
    P2 -.->|"maps to"| N2
    R -.->|"maps to"| NR
```

Sources: [reasoning_gym/algorithmic/cryptarithm.py:1-12]()

## Implementation Architecture

The cryptarithm dataset follows the standard Reasoning Gym architecture patterns, implementing the `ProceduralDataset` interface and using a factory pattern for registration.

```mermaid
classDiagram
    class ProceduralDataset {
        +config
        +seed
        +size
        +__getitem__(idx)
        +score_answer(answer, entry)
    }
    
    class CryptarithmConfig {
        +min_words: int
        +max_words: int
        +allow_leading_zero: bool
        +seed: Optional[int]
        +size: int
        +validate()
    }
    
    class CryptarithmDataset {
        +__init__(config)
        +__getitem__(idx)
        +_create_single_puzzle(rng, idx)
        +score_answer(answer, entry)
    }
    
    class CryptarithmCurriculum {
        +__init__()
        +_define_attributes()
    }
    
    ProceduralDataset <|-- CryptarithmDataset
    CryptarithmDataset o-- CryptarithmConfig
    CryptarithmCurriculum --> CryptarithmConfig : generates
```

Sources: [reasoning_gym/algorithmic/cryptarithm.py:24-54](), [reasoning_gym/algorithmic/cryptarithm.py:248-264]()

### Key Classes

- **CryptarithmConfig** - Configuration class for dataset generation parameters
- **CryptarithmDataset** - Main dataset class that generates puzzle instances
- **CryptarithmCurriculum** - Curriculum class for progressive difficulty adjustment

Sources: [reasoning_gym/algorithmic/cryptarithm.py:24-37](), [reasoning_gym/algorithmic/cryptarithm.py:40-197](), [reasoning_gym/algorithmic/cryptarithm.py:248-264]()

## Generation Approach

The Cryptarithm dataset uses a "numbers → letters" approach to generate puzzles, which differs from more common "letters → numbers" solvers:

1. Generate random integers for each addend (typically 2-3 words)
2. Compute their sum
3. Map distinct digits to random letters
4. Format the puzzle as a cryptarithm

This approach guarantees that:
- Every puzzle has a valid solution
- There are at most 10 distinct letters (mapping to digits 0-9)
- No leading letter maps to zero (if configured)

```mermaid
flowchart TD
    A["Choose number of addends<br>(min_words to max_words)"] --> B["Generate random integers<br>for each addend"]
    B --> C["Compute sum of addends"]
    C --> D["Collect all unique digits<br>from addends and sum"]
    D --> E["Check if ≤ 10 distinct digits"]
    E -->|"No (>10 digits)"| A
    E -->|"Yes (≤10 digits)"| F["Map digits to random letters"]
    F --> G["Check if leading letters<br>map to zero"]
    G -->|"Yes (conflict)"| A
    G -->|"No (valid)"| H["Format puzzle text"]
    H --> I["Return puzzle and answer"]
```

Sources: [reasoning_gym/algorithmic/cryptarithm.py:40-159]()

## Configuration Options

Cryptarithm puzzles can be configured with the following parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| min_words | 2 | Minimum number of addends |
| max_words | 3 | Maximum number of addends |
| allow_leading_zero | False | Whether leading letters can be assigned to zero |
| seed | None | Random seed for reproducibility |
| size | 500 | Number of puzzle instances to generate |

Example config usage:
```python
dataset = create_dataset("cryptarithm", 
                         min_words=2, 
                         max_words=4,
                         allow_leading_zero=False,
                         seed=42,
                         size=100)
```

Sources: [reasoning_gym/algorithmic/cryptarithm.py:24-37](), [tests/test_cryptarithm.py:7-9]()

## Puzzle Generation Process

The puzzle generation process occurs in the `_create_single_puzzle` method, which follows these steps:

1. **Determine number of addends** - Randomly select a number between min_words and max_words
2. **Generate addend values** - For each addend, generate a random integer with 3-5 digits
3. **Compute sum** - Calculate the total of all addends
4. **Collect unique digits** - Gather all digits from the addends and sum
5. **Check constraints** - Ensure there are ≤10 distinct digits
6. **Create letter mapping** - Randomly assign letters to digits
7. **Validate leading zeros** - Ensure no leading letter maps to zero (if configured)
8. **Format puzzle** - Create the vertical addition format
9. **Generate answer** - Format the answer as a letter-to-digit mapping

If at any step a constraint is violated, the process restarts with new random values.

Sources: [reasoning_gym/algorithmic/cryptarithm.py:58-197]()

### Digit to Letter Mapping

The mapping process ensures:

1. Each digit is mapped to exactly one letter
2. No more than 10 unique letters are used in a puzzle
3. Leading letters don't map to zero (unless allow_leading_zero=True)

```mermaid
flowchart TB
    subgraph "Digit to Letter Mapping Process"
        A["Collect all digits<br>from addends and sum"] --> B["Shuffle digits"]
        B --> C["Select random letters<br>from A-Z"]
        C --> D["Create digit→letter<br>mapping"]
        D --> E["Check if any leading<br>letter maps to zero"]
        E -->|"Yes"| F["Restart generation"]
        E -->|"No"| G["Create letter→digit<br>mapping for answer"]
    end
```

Sources: [reasoning_gym/algorithmic/cryptarithm.py:84-135]()

## Answer Scoring

The dataset implements a scoring function that gives partial credit for solutions. The scoring works as follows:

| Answer Type | Score | Description |
|-------------|-------|-------------|
| Correct full mapping | 1.0 | All letter-to-digit pairs match exactly |
| Wrong number of pairs | 0.1 | The number of comma-separated pairs doesn't match expected |
| Parsing error | 0.15 | At least one pair doesn't follow the "A=1" format |
| Wrong number of unique mappings | 0.3 | Fewer unique letter mappings than required |
| Partially correct | 0.3 + (0.7 × ratio) | Score based on proportion of correct mappings |

Where "ratio" is the number of correct mappings divided by the total expected mappings.

Sources: [reasoning_gym/algorithmic/cryptarithm.py:199-245](), [tests/test_cryptarithm.py:108-169]()

## Curriculum Learning

The cryptarithm dataset supports curriculum learning, allowing for progressive difficulty adjustment. The curriculum defines a single attribute:

- **Words** - Controls the range of addends (min_words, max_words)
  - Levels: [2, 5, 10, 50]
  - Higher levels correspond to more addends, making puzzles more complex

```mermaid
graph LR
    subgraph "Cryptarithm Curriculum Progression"
        L1["Level 1:<br>2-5 words"] --> L2["Level 2:<br>2-10 words"] 
        L2 --> L3["Level 3:<br>2-50 words"]
    end
    
    subgraph "Example Puzzles"
        P1["EASY:<br>AB + CD = EFG"] -.-> L1
        P2["MEDIUM:<br>ABC + DEF + GHI = JKLM"] -.-> L2
        P3["HARD:<br>Multiple addends with<br>complex sums"] -.-> L3
    end
```

Sources: [reasoning_gym/algorithmic/cryptarithm.py:248-264](), [tests/test_cryptarithm.py:172-211]()

## Example Puzzle

Here's an example of a generated cryptarithm puzzle:

```
  BHF
+ CEA
+ GDI
-----
  JEF
```

With answer: "A=8,B=3,C=6,D=4,E=5,F=1,G=7,H=9,I=2,J=1"

When translated to numbers:
```
  391
+ 658
+ 742
-----
  1791
```

Sources: [reasoning_gym/algorithmic/cryptarithm.py:147-177]()

## Usage in the Reasoning Gym

The cryptarithm dataset is registered with the factory system under the name "cryptarithm", allowing it to be created like this:

```python
from reasoning_gym import create_dataset

dataset = create_dataset("cryptarithm", seed=42, size=100)
```

The dataset is part of the algorithmic tasks domain, which focuses on procedural, algorithmic problem solving.

Sources: [reasoning_gym/algorithmic/cryptarithm.py:267](), [tests/test_cryptarithm.py:7-9]()

---

# Page: Text Processing Tasks

# Text Processing Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reasoning_gym/algorithmic/cryptarithm.py](reasoning_gym/algorithmic/cryptarithm.py)
- [reasoning_gym/algorithmic/group_anagrams.py](reasoning_gym/algorithmic/group_anagrams.py)
- [reasoning_gym/algorithmic/letter_counting.py](reasoning_gym/algorithmic/letter_counting.py)
- [reasoning_gym/algorithmic/palindrome_generation.py](reasoning_gym/algorithmic/palindrome_generation.py)
- [reasoning_gym/algorithmic/rotten_oranges.py](reasoning_gym/algorithmic/rotten_oranges.py)
- [reasoning_gym/algorithmic/sentence_reordering.py](reasoning_gym/algorithmic/sentence_reordering.py)
- [reasoning_gym/algorithmic/spell_backward.py](reasoning_gym/algorithmic/spell_backward.py)
- [reasoning_gym/algorithmic/word_sorting.py](reasoning_gym/algorithmic/word_sorting.py)
- [reasoning_gym/arithmetic/leg_counting.py](reasoning_gym/arithmetic/leg_counting.py)
- [reasoning_gym/games/maze.py](reasoning_gym/games/maze.py)
- [tests/test_cryptarithm.py](tests/test_cryptarithm.py)
- [tests/test_group_anagrams.py](tests/test_group_anagrams.py)
- [tests/test_leg_counting.py](tests/test_leg_counting.py)
- [tests/test_letter_counting.py](tests/test_letter_counting.py)
- [tests/test_maze.py](tests/test_maze.py)
- [tests/test_palindrome.py](tests/test_palindrome.py)
- [tests/test_rotten_oranges.py](tests/test_rotten_oranges.py)
- [tests/test_sentence_reordering.py](tests/test_sentence_reordering.py)
- [tests/test_spell_backward.py](tests/test_spell_backward.py)
- [tests/test_word_sorting.py](tests/test_word_sorting.py)

</details>



This wiki page documents the various text processing tasks available in the Reasoning Gym's algorithmic domain. These tasks evaluate a language model's ability to manipulate and understand text at various levels, including operations like reordering sentences, sorting words, generating palindromes, and analyzing text patterns. For information about other algorithmic tasks such as cryptarithm puzzles, see [Cryptarithm Tasks](#2.2), or for string manipulation tasks, see [String Manipulation Tasks](#2.1).

## Overview

Text processing tasks are designed to test foundational language capabilities such as:
- Syntax and grammar understanding
- Character and word manipulation
- Pattern recognition
- Text ordering and sorting
- Character-level analysis

Each task provides a configurable dataset with adjustable difficulty parameters and a scoring mechanism to evaluate model responses. These tasks form an important component of the algorithmic reasoning domain in the Reasoning Gym framework.

```mermaid
classDiagram
    class ProceduralDataset {
        +config
        +seed
        +size
        +__getitem__(idx)
        +score_answer(answer, entry)
    }
    
    class TaskConfig {
        +validate()
    }
    
    class TextDataset {
        +words
        +sentences
        +__getitem__(idx)
        +score_answer(answer, entry)
    }
    
    TextDataset --|> ProceduralDataset
    TaskConfig --> TextDataset : configures
    
    SentenceReorderingDataset --|> TextDataset
    WordSortingDataset --|> TextDataset
    PalindromeDataset --|> TextDataset
    LetterCountingDataset --|> TextDataset
    SpellBackwardDataset --|> TextDataset
    GroupAnagramsDataset --|> TextDataset
```

Sources:
- [reasoning_gym/algorithmic/sentence_reordering.py:35-124]()
- [reasoning_gym/algorithmic/word_sorting.py:54-146]()
- [reasoning_gym/algorithmic/palindrome_generation.py:46-126]()
- [reasoning_gym/algorithmic/letter_counting.py:31-78]()
- [reasoning_gym/algorithmic/spell_backward.py:32-90]()
- [reasoning_gym/algorithmic/group_anagrams.py:50-134]()

## Task Architecture

All text processing tasks in the Reasoning Gym follow a consistent pattern with three main components:

1. **Configuration class** - Defines parameters for task generation
2. **Dataset class** - Extends `ProceduralDataset` and handles task generation
3. **Curriculum class** - Extends `BaseCurriculum` for difficulty management

These components are registered with the factory system using `register_dataset`, allowing them to be instantiated through the common `create_dataset` interface.

```mermaid
graph TD
    subgraph "Task Implementation Flow"
        Config["Configuration Class<br>(e.g., WordSortingConfig)"] --> |"configures"| Dataset["Dataset Class<br>(e.g., WordSortingDataset)"]
        Dataset --> |"extends"| ProceduralDS["ProceduralDataset"]
        Curriculum["Curriculum Class<br>(e.g., WordSortingCurriculum)"] --> |"extends"| BaseCurr["BaseCurriculum"]
        Curriculum --> |"generates"| Config
        Register["register_dataset()"] --> |"registers"| Factory["Factory"]
        Dataset --> |"registered by"| Register
        Config --> |"registered by"| Register
        Curriculum --> |"registered by"| Register
        Factory --> |"create_dataset()"| Dataset
    end
```

Sources:
- [reasoning_gym/algorithmic/sentence_reordering.py:144]()
- [reasoning_gym/algorithmic/word_sorting.py:173]()
- [reasoning_gym/algorithmic/palindrome_generation.py:146]()

## Sentence Reordering Task

The Sentence Reordering task challenges models to restore the correct order of words in a scrambled sentence, testing understanding of syntax, grammar, and semantics.

### Configuration

```python
@dataclass
class SentenceReorderingConfig:
    min_words_in_sentence: int = 3
    max_words_in_sentence: int = 20
    seed: Optional[int] = None
    size: int = 500
```

### Task Generation Process

The dataset generates tasks by:
1. Loading text from a corpus file ("in_the_year_2889.txt")
2. Extracting sentences within the desired word count range
3. Shuffling the words in each sentence
4. Generating a question that prompts the model to restore the original order

### Example Task

```
Question: Restore the correct order of words in the following sentence: the life day all busy is
Answer: all day life is busy
```

### Scoring Mechanism

- Full credit (1.0) for exact match with the expected answer
- Partial credit based on the percentage of words in the correct position

```mermaid
sequenceDiagram
    participant "User" as U
    participant "SentenceReorderingDataset" as SRD
    participant "Text Corpus" as TC
    
    U->>SRD: __init__(config)
    SRD->>TC: read_data_file("in_the_year_2889.txt")
    TC-->>SRD: raw text
    SRD->>SRD: extract sentences matching length criteria
    
    U->>SRD: __getitem__(idx)
    SRD->>SRD: select random sentence
    SRD->>SRD: _generate_sentence_dataset(sentence, seed, idx)
    SRD->>SRD: shuffle words
    SRD-->>U: {"question": "...", "answer": "...", "metadata": {...}}
    
    U->>SRD: score_answer(answer, entry)
    SRD->>SRD: compare words with expected
    SRD-->>U: score (0.0-1.0)
```

Sources:
- [reasoning_gym/algorithmic/sentence_reordering.py:16-32]()
- [reasoning_gym/algorithmic/sentence_reordering.py:35-124]()
- [tests/test_sentence_reordering.py:10-76]()

## Word Sorting Task

The Word Sorting task requires models to sort a list of words in either ascending or descending order based on ASCII/Unicode ordering.

### Configuration

```python
@dataclass
class WordSortingConfig:
    min_words: int = 3
    max_words: int = 10
    min_word_length: int = 3
    max_word_length: int = 12
    transformation: TextTransformation = TextTransformation.ORIGINAL
    seed: Optional[int] = None
    size: int = 500
```

### Text Transformations

The task supports different text transformations through the `TextTransformation` enum:
- `LOWERCASE`: Convert all words to lowercase
- `UPPERCASE`: Convert all words to uppercase
- `ORIGINAL`: Keep original case
- `RANDOMCASE`: Randomly apply uppercase/lowercase to each character

### Task Generation Process

The dataset generates tasks by:
1. Loading text from a corpus file
2. Extracting words within the desired length range
3. Randomly selecting a subset of words
4. Applying the specified text transformation
5. Generating a question that asks the model to sort the words

### Example Task

```
Question: Your task is to sort words in ascending or descending order using ASCII/Unicode ordering.

Your output should be a comma-separated list of words, e.g. word_1, word_2, word_3

Now, sort these words in ascending order (using ASCII/Unicode ordering) and return them as a comma-separated list: mountain, river, forest, lake

Answer: forest, lake, mountain, river
```

### Scoring Mechanism

- Full credit (1.0) for exact match with the expected sorted list
- Partial credit based on the percentage of words in the correct position
- Minimum credit (0.2) if all words are present but in the wrong order

```mermaid
flowchart TD
    I["Initialize WordSortingDataset"] --> L["Load text corpus"]
    L --> E["Extract words matching criteria"]
    
    G["Generate Task (__getitem__)"] --> S["Select random words"]
    S --> T["Apply text transformation"]
    T --> D["Choose sort direction (asc/desc)"]
    D --> Q["Generate question"]
    
    SC["Score Answer"] --> M{"Match exact?"}
    M -->|"Yes"| F["Return 1.0"]
    M -->|"No"| P["Calculate partial credit"]
    P --> R["Return score"]
```

Sources:
- [reasoning_gym/algorithmic/word_sorting.py:14-21]()
- [reasoning_gym/algorithmic/word_sorting.py:34-52]()
- [reasoning_gym/algorithmic/word_sorting.py:54-146]()
- [tests/test_word_sorting.py:12-196]()

## Palindrome Generation Task

The Palindrome Generation task challenges models to form a valid palindrome using all the letters provided in a scrambled order.

### Configuration

```python
@dataclass
class PalindromeConfig:
    min_length: int = 3
    max_length: int = 10
    seed: Optional[int] = None
    size: int = 50
```

### Task Generation Process

The dataset generates tasks by:
1. Generating a set of letters that can form a palindrome
2. Scrambling the order of these letters
3. Generating a question that asks the model to form a palindrome

### Example Task

```
Question: Your task is, given a list of letters, to form a valid palindrome.

A palindrome is a phrase that reads the same forwards and backwards.

If there are multiple possible answers, only respond with one of them. You must use all the letters provided.

Your output should be a single string, with no spaces or punctuation.

Now, form a valid palindrome using the following letters: r, a, c, e, c, a, r

Answer: racecar
```

### Scoring Mechanism

- Full credit (1.0) for a valid palindrome using exactly the provided letters
- Partial credit (0.05) for a valid palindrome using different letters
- Minimal credit (0.02) for a non-palindrome string

```mermaid
flowchart TD
    G["Generate Palindrome Task"] --> P["_generate_palindrome_letters()"]
    P --> S["Scramble letters"]
    S --> Q["Generate question"]
    
    E["Evaluate Answer"] --> V{"Is valid palindrome?"}
    V -->|"No"| L["Return 0.02"]
    V -->|"Yes"| C{"Uses correct letters?"}
    C -->|"No"| M["Return 0.05"]
    C -->|"Yes"| F["Return 1.0"]
```

Sources:
- [reasoning_gym/algorithmic/palindrome_generation.py:24-44]()
- [reasoning_gym/algorithmic/palindrome_generation.py:46-126]()
- [tests/test_palindrome.py:6-112]()

## Other Text Processing Tasks

### Letter Counting

The Letter Counting task requires models to count occurrences of a specific letter in a given text span.

**Configuration:**
- `min_words`: Minimum words in the text span (default: 5)
- `max_words`: Maximum words in the text span (default: 15)

**Example:**
```
Question: How many times does the letter "e" appear in the text: "The quick brown fox jumps over the lazy dog"?
Answer: 3
```

Sources:
- [reasoning_gym/algorithmic/letter_counting.py:17-28]()
- [reasoning_gym/algorithmic/letter_counting.py:31-78]()
- [tests/test_letter_counting.py:12-103]()

### Spell Backward

The Spell Backward task challenges models to spell a word backward.

**Configuration:**
- `min_word_len`: Minimum word length (default: 3)
- `max_word_len`: Maximum word length (default: 10)

**Example:**
```
Question: Spell this word backward (example: sun -> nus): elephant
Answer: tnahpele
```

Sources:
- [reasoning_gym/algorithmic/spell_backward.py:16-29]()
- [reasoning_gym/algorithmic/spell_backward.py:32-90]()
- [tests/test_spell_backward.py:8-84]()

### Group Anagrams

The Group Anagrams task asks models to group words that are anagrams of each other from a given list.

**Configuration:**
- `min_anagram_groups`: Minimum number of anagram groups (default: 2)
- `max_anagram_groups`: Maximum number of anagram groups (default: 10)
- `min_words_per_group`: Minimum words in each anagram group (default: 2)
- `max_words_per_group`: Maximum words in each anagram group (default: 5)

**Example:**
```
Question: An anagram is a word formed by rearranging the letters of a different word, using all the original letters exactly once.

Your job is to group the anagrams together. You can return the answer in any order.

The output is a list of lists of strings, where each outer list contains a group of anagrams, e.g. [["eat", "tea"], ["tan", "nat"]].

Group the following list of words into anagrams:
["eat", "tea", "tan", "ate", "nat", "bat"]

Answer: [["ate", "eat", "tea"], ["bat"], ["nat", "tan"]]
```

Sources:
- [reasoning_gym/algorithmic/group_anagrams.py:33-47]()
- [reasoning_gym/algorithmic/group_anagrams.py:50-134]()
- [tests/test_group_anagrams.py:12-154]()

## Text Processing Task Relationships

The following diagram shows the relationship between different text processing tasks and the language capabilities they evaluate:

```mermaid
graph TD
    subgraph "Text Processing Tasks"
        SR["SentenceReorderingDataset"]
        WS["WordSortingDataset"]
        PG["PalindromeDataset"]
        LC["LetterCountingDataset"]
        SB["SpellBackwardDataset"]
        GA["GroupAnagramsDataset"]
    end
    
    SR --> SS["Syntax and Semantics"]
    WS --> AO["Alphabetic Ordering"]
    PG --> SP["String Patterns"]
    LC --> CC["Character Counting"]
    SB --> SM["String Manipulation"]
    GA --> AR["Anagram Recognition"]
```

Sources:
- [reasoning_gym/algorithmic/sentence_reordering.py:35-124]()
- [reasoning_gym/algorithmic/word_sorting.py:54-146]()
- [reasoning_gym/algorithmic/palindrome_generation.py:46-126]()
- [reasoning_gym/algorithmic/letter_counting.py:31-78]()
- [reasoning_gym/algorithmic/spell_backward.py:32-90]()
- [reasoning_gym/algorithmic/group_anagrams.py:50-134]()

## Curriculum Learning for Text Processing

Text processing tasks support curriculum learning through the `BaseCurriculum` system. Each task defines specific attributes that control task difficulty:

| Task | Curriculum Attributes | Difficulty Levels |
|------|----------------------|-------------------|
| Sentence Reordering | `words_in_sentence` | [5, 20, 50, 100] |
| Word Sorting | `num_words` | [5, 10, 25, 50, 100] |
| Word Sorting | `word_length` | [3, 5, 10, 15] |
| Palindrome Generation | `length` | [10, 50, 100, 500] |
| Letter Counting | `words` | [5, 7, 9, 11, 13, 15, 17, 19] |
| Spell Backward | `word_len` | [3, 4, 5, 6, 7, 8, 9, 10] |
| Group Anagrams | `anagram_groups` | [5, 10, 50, 100] |
| Group Anagrams | `words_per_group` | [2, 5, 10] |

These attributes can be incrementally adjusted to create a learning progression:

```mermaid
flowchart LR
    subgraph "Curriculum Learning System"
        Init["Initialize Curriculum"] --> DefAttr["Define Attributes with RangeAttributeDefinition"]
        DefAttr --> GenCfg["generate_configuration()"]
        
        IncLevel["increment_attr_level()"] --> GenCfg
        DecLevel["decrement_attr_level()"] --> GenCfg
        
        GenCfg --> NewConfig["Task Config with Adjusted Difficulty"]
    end
    
    User --> IncLevel
    User --> DecLevel
    NewConfig --> NewDataset["Create Dataset with New Difficulty"]
    NewDataset --> Evaluation["Evaluate Model Performance"]
    Evaluation --> |"Adjust Difficulty"| User
```

Sources:
- [reasoning_gym/algorithmic/sentence_reordering.py:127-141]()
- [reasoning_gym/algorithmic/word_sorting.py:149-170]()
- [reasoning_gym/algorithmic/palindrome_generation.py:129-143]()
- [reasoning_gym/algorithmic/letter_counting.py:81-96]()
- [reasoning_gym/algorithmic/spell_backward.py:93-108]()
- [reasoning_gym/algorithmic/group_anagrams.py:133-155]()

## Usage and Integration

Text processing tasks can be used with the standard Reasoning Gym factory pattern:

```python
from reasoning_gym import create_dataset

# Create a word sorting dataset
dataset = create_dataset(
    "word_sorting",
    min_words=5,
    max_words=10,
    transformation="uppercase",
    seed=42,
    size=100
)

# Generate a task
task = dataset[0]
print(task["question"])  # Access the question

# Evaluate a model response
score = dataset.score_answer("forest, lake, mountain, river", task)
```

Each task returns a dictionary containing:
- `question`: The formatted prompt for the model
- `answer`: The expected answer for evaluation
- `metadata`: Additional information including source data, difficulty metrics, and task-specific parameters

```mermaid
graph TD
    subgraph "Usage in Reasoning Gym"
        Factory["create_dataset()"] --> |"instantiates"| Dataset["Text Processing Dataset"]
        
        Dataset --> |"__getitem__(idx)"| Task["Task Item"]
        Task --> |"question"| Model["Language Model"]
        Model --> |"response"| Scorer["score_answer()"]
        Scorer --> Score["Reward (0.0-1.0)"]
        
        Dataset --> |"used with"| Curriculum["Curriculum Learning"]
        Dataset --> |"used with"| Evaluation["Model Evaluation"]
        Dataset --> |"used with"| Training["Model Training"]
    end
```

Sources:
- [reasoning_gym/algorithmic/sentence_reordering.py:144]()
- [reasoning_gym/algorithmic/word_sorting.py:173]()
- [reasoning_gym/algorithmic/palindrome_generation.py:146]()
- [reasoning_gym/algorithmic/letter_counting.py:98]()
- [reasoning_gym/algorithmic/spell_backward.py:110]()
- [reasoning_gym/algorithmic/group_anagrams.py:157]()

---

# Page: Arithmetic Tasks

# Arithmetic Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reasoning_gym/arithmetic/__init__.py](reasoning_gym/arithmetic/__init__.py)
- [reasoning_gym/arithmetic/basic_arithmetic.py](reasoning_gym/arithmetic/basic_arithmetic.py)
- [reasoning_gym/arithmetic/calendar_arithmetic.py](reasoning_gym/arithmetic/calendar_arithmetic.py)
- [reasoning_gym/arithmetic/chain_sum.py](reasoning_gym/arithmetic/chain_sum.py)
- [reasoning_gym/arithmetic/dice.py](reasoning_gym/arithmetic/dice.py)
- [reasoning_gym/arithmetic/prime_factorization.py](reasoning_gym/arithmetic/prime_factorization.py)
- [reasoning_gym/arithmetic/products.py](reasoning_gym/arithmetic/products.py)
- [tests/test_basic_arithmetic.py](tests/test_basic_arithmetic.py)
- [tests/test_calendar_arithmetic.py](tests/test_calendar_arithmetic.py)
- [tests/test_chain_sum.py](tests/test_chain_sum.py)
- [tests/test_dice.py](tests/test_dice.py)
- [tests/test_prime_factorization.py](tests/test_prime_factorization.py)
- [tests/test_products.py](tests/test_products.py)
- [training/configs/intra_generalisation/algebra_qwen_3b.yaml](training/configs/intra_generalisation/algebra_qwen_3b.yaml)
- [training/configs/intra_generalisation/algorithmic_qwen_3b.yaml](training/configs/intra_generalisation/algorithmic_qwen_3b.yaml)

</details>



This page documents the arithmetic reasoning tasks available in the Reasoning Gym. Arithmetic tasks provide procedurally generated mathematical problems of varying complexity designed to test and train language models' numerical reasoning capabilities.

For information about more advanced mathematical reasoning tasks like algebraic equations, see [Algebra Tasks](#6.1).

## Overview

The Arithmetic Tasks module provides a diverse collection of mathematical reasoning challenges ranging from basic arithmetic operations to more complex tasks like probability calculations and calendar arithmetic. These tasks are designed to be:

1. **Procedurally Generated**: Create unlimited unique problems with controlled parameters
2. **Configurable**: Adjust difficulty through parameters like digit count and term count
3. **Progressive**: Support curriculum learning with incrementally increasing difficulty
4. **Evaluable**: Include scoring functions to automatically assess model answers

```mermaid
graph TD
    subgraph "Arithmetic Task Types"
        BasicArith["BasicArithmeticDataset"]
        ChainSum["ChainSumDataset"]
        Products["ProductsDataset"]
        PrimeFact["PrimeFactorizationDataset"]
        Dice["DiceDataset"]
        Calendar["CalendarArithmeticDataset"]
        Decimal["DecimalArithmeticDataset"]
        GCD["GCDDataset"]
        LCM["LCMDataset"]
        Others["Other Arithmetic Tasks"]
    end

    subgraph "Common Components"
        Config["Config Classes"]
        Dataset["ProceduralDataset Base Class"]
        Curriculum["BaseCurriculum"]
        TaskRegistry["Dataset Registration"]
    end

    Config --> |"configures"| Dataset
    Dataset --> |"generates"| Questions["Questions/Answers"]
    Curriculum --> |"adjusts difficulty"| Config
    Dataset --> |"scores answers"| Evaluation["Evaluation"]
    TaskRegistry --> |"makes available"| Factory["Factory.create_dataset()"]

    BasicArith & ChainSum & Products & PrimeFact & Dice & Calendar & Decimal & GCD & LCM & Others --> Dataset
```

Sources: [reasoning_gym/arithmetic/__init__.py:1-80]()

## Core Components

Each arithmetic task in the Reasoning Gym follows a consistent architecture with these key components:

### Configuration Classes

Each task has a dedicated configuration class that controls generation parameters such as:
- Number range (min/max digits)
- Problem complexity (number of terms)
- Operator types
- Formatting options

```mermaid
classDiagram
    class "BasicArithmeticDatasetConfig" {
        +min_terms: int
        +max_terms: int
        +min_digits: int
        +max_digits: int
        +operators: list[str]
        +allow_parentheses: bool
        +allow_negation: bool
        +format_style: str
        +validate()
    }
    
    class "ChainSumConfig" {
        +min_terms: int
        +max_terms: int
        +min_digits: int
        +max_digits: int
        +allow_negation: bool
        +validate()
    }
    
    class "PrimeFactorizationConfig" {
        +min_value: int
        +max_value: int
        +validate()
    }
    
    class "DiceConfig" {
        +num_dice: int
        +max_dice_size: int
        +validate()
    }
```

Sources: [reasoning_gym/arithmetic/basic_arithmetic.py:11-35](), [reasoning_gym/arithmetic/chain_sum.py:13-32](), [reasoning_gym/arithmetic/products.py:13-31](), [reasoning_gym/arithmetic/prime_factorization.py:14-26](), [reasoning_gym/arithmetic/dice.py:90-102]()

### Dataset Classes

Dataset classes handle the procedural generation of tasks and implement the core functionality:
- Task generation based on configuration parameters
- Answer computation
- Question formatting
- Answer scoring

All arithmetic datasets inherit from the `ProceduralDataset` base class, providing a consistent interface.

```mermaid
classDiagram
    class "ProceduralDataset" {
        +config
        +seed
        +size
        +__getitem__(idx)
        +score_answer(answer, entry)
    }
    
    class "BasicArithmeticDataset" {
        +__getitem__(idx)
        -_generate_complex_task()
        -_generate_simple_task()
        -_format_question()
    }
    
    class "ChainSumDataset" {
        +__getitem__(idx)
        -_generate_task()
        +score_answer(answer, entry)
    }
    
    class "PrimeFactorizationDataset" {
        +__getitem__(idx)
        -_prime_factors(n)
        +score_answer(answer, entry)
    }
    
    ProceduralDataset <|-- BasicArithmeticDataset
    ProceduralDataset <|-- ChainSumDataset
    ProceduralDataset <|-- PrimeFactorizationDataset
```

Sources: [reasoning_gym/arithmetic/basic_arithmetic.py:65-195](), [reasoning_gym/arithmetic/chain_sum.py:35-116](), [reasoning_gym/arithmetic/prime_factorization.py:29-97]()

### Curriculum Classes

Curriculum classes define a progression of difficulty levels by controlling configuration parameters:
- Define attributes that affect task difficulty
- Provide methods to increment/decrement difficulty levels
- Generate appropriate configurations for different difficulty levels

```mermaid
classDiagram
    class "BaseCurriculum" {
        +_define_attributes()
        +increment_attr_level(attr)
        +decrement_attr_level(attr)
        +generate_configuration(base)
    }
    
    class "BasicArithmeticCurriculum" {
        -attributes: [num_terms, num_digits]
    }
    
    class "ChainSumCurriculum" {
        -attributes: [num_terms, num_digits]
    }
    
    class "PrimeFactorizationCurriculum" {
        -attributes: [value]
    }
    
    BaseCurriculum <|-- BasicArithmeticCurriculum
    BaseCurriculum <|-- ChainSumCurriculum
    BaseCurriculum <|-- PrimeFactorizationCurriculum
```

Sources: [reasoning_gym/arithmetic/basic_arithmetic.py:247-267](), [reasoning_gym/arithmetic/chain_sum.py:124-146](), [reasoning_gym/arithmetic/prime_factorization.py:100-114]()

## Key Arithmetic Task Types

### Basic Arithmetic

Generates expressions combining addition, subtraction, multiplication, and division with configurable complexity.

**Features:**
- Supports variable number of terms and operators
- Controls digit count in operands
- Optional parentheses for more complex expressions
- Division operations are designed to produce clean, integer results
- Configurable output formatting (simple vs. natural language)

**Example:**
```
Calculate 5 * (7 + 3) - 20.
```

Sources: [reasoning_gym/arithmetic/basic_arithmetic.py:1-271](), [tests/test_basic_arithmetic.py:1-171]()

### Chain Sum

Focuses on addition and subtraction operations in a linear sequence.

**Features:**
- Simplified arithmetic with just + and - operators
- Configurable number and digit size of operands
- Useful for testing basic arithmetic capabilities

**Example:**
```
State the final answer to the following arithmetic problem: 23 + 45 - 12 =
```

Sources: [reasoning_gym/arithmetic/chain_sum.py:1-151](), [tests/test_chain_sum.py:1-157]()

### Products

Specializes in multiplication tasks with configurable operand complexity.

**Features:**
- Focused exclusively on multiplication operations
- Variable number of terms to multiply
- Configurable digit count in operands

**Example:**
```
Solve the following multiplication: 12 * 25. Give only the result as your final answer.
```

Sources: [reasoning_gym/arithmetic/products.py:1-141](), [tests/test_products.py:1-177]()

### Prime Factorization

Challenges models to decompose numbers into their prime factors.

**Features:**
- Variable range of input numbers to factorize
- Rewards partial factorization with partial credit
- Comprehensive answer scoring

**Example:**
```
Find the prime factorization of 84. Write the factors separated by × (Example: for 12 the answer would be: 2 × 2 × 3)
```

Sources: [reasoning_gym/arithmetic/prime_factorization.py:1-118](), [tests/test_prime_factorization.py:1-151]()

### Dice Probability

Tests statistical reasoning with dice probability calculations.

**Features:**
- Generates combinatorial probability problems with dice
- Requires understanding of probabilistic outcomes
- Answers expected as simplified fractions

**Example:**
```
I have these dice: 1d20, 1d17, 1d6. What are the odds of rolling 30 or higher? (Assume that all dice are rolled at once, and that '1d6' represents one roll of a 6-sided dice.) Please respond with a reduced fraction representing the probability [ex., 1/60].
```

Sources: [reasoning_gym/arithmetic/dice.py:1-182](), [tests/test_dice.py:1-55]()

### Calendar Arithmetic

Covers date-related calculations and reasoning.

**Features:**
- Multiple task types including weekday determination, leap year identification, and date intervals
- Configurable complexity via task selection and date ranges
- Natural language question templates with variations

**Task Types:**
- Weekday offset calculation
- Determining weekday of a given date
- Counting days between dates
- Counting business days
- Leap year identification
- Recurring event day calculation

**Example:**
```
If today is Wednesday, March 13, 2024, what day of the week will it be in 10 days? Answer with the weekday's name.
```

Sources: [reasoning_gym/arithmetic/calendar_arithmetic.py:1-531](), [tests/test_calendar_arithmetic.py:1-219]()

## Dataset Generation Flow

The following diagram illustrates how arithmetic tasks are typically generated and evaluated:

```mermaid
sequenceDiagram
    participant User
    participant Factory as "Dataset Factory"
    participant Config as "Task Configuration"
    participant Dataset as "Arithmetic Dataset"
    participant Model as "Language Model"
    
    User->>Factory: create_dataset("basic_arithmetic", config_params)
    Factory->>Config: create and validate config
    Factory->>Dataset: instantiate with config
    User->>Dataset: dataset[idx]
    activate Dataset
    Dataset->>Dataset: generate task with seed+idx
    Dataset-->>User: {"question": "...", "answer": "...", "metadata": {...}}
    deactivate Dataset
    
    User->>Model: present question
    Model-->>User: model_answer
    User->>Dataset: score_answer(model_answer, entry)
    Dataset-->>User: reward score (0.0-1.0)
```

Sources: [reasoning_gym/arithmetic/basic_arithmetic.py:65-157](), [reasoning_gym/arithmetic/chain_sum.py:35-81]()

## Curriculum Learning System

Arithmetic tasks support a curriculum learning system that allows for progressive difficulty adjustments:

```mermaid
flowchart TD
    subgraph "Curriculum Definition"
        CurrAttr["Define Attributes"]
        AttrLevel["Set Difficulty Levels"]
    end
    
    subgraph "Difficulty Adjustment"
        Inc["increment_attr_level()"]
        Dec["decrement_attr_level()"]
        Config["generate_configuration()"]
    end
    
    subgraph "Example: BasicArithmeticCurriculum"
        NumTerms["num_terms levels: [2,3,4,5,6]"]
        NumDigits["num_digits levels: [1,2,3,4]"]
    end
    
    CurrAttr --> NumTerms & NumDigits
    AttrLevel --> NumTerms & NumDigits
    
    User["User/System"] --> Inc
    User --> Dec
    Inc & Dec --> Config
    Config --> Dataset["Get Appropriate Dataset"]
```

Sources: [reasoning_gym/arithmetic/basic_arithmetic.py:247-267](), [tests/test_basic_arithmetic.py:103-171]()

## Using Arithmetic Tasks

Arithmetic tasks can be accessed through the Reasoning Gym factory system:

```python
from reasoning_gym.factory import create_dataset

# Using default configuration
basic_math = create_dataset("basic_arithmetic")

# With custom configuration
chain_sum = create_dataset(
    "chain_sum", 
    min_terms=2, 
    max_terms=4, 
    min_digits=1, 
    max_digits=3,
    seed=42
)

# Generate a task
task = basic_math[0]
print(task["question"])  # Question to present to the model
print(task["answer"])    # Expected answer

# Score a model's response
score = basic_math.score_answer("The answer is 42", task)
```

Common use cases include:
1. Model training with curriculum learning
2. Evaluation of numerical reasoning capabilities
3. Fine-tuning with reinforcement learning (as seen in the training config files)

Sources: [reasoning_gym/arithmetic/basic_arithmetic.py:270-271](), [reasoning_gym/arithmetic/chain_sum.py:150-151]()

## Available Arithmetic Tasks

The following table summarizes the available arithmetic tasks:

| Task Name | Description | Key Parameters | Example |
|-----------|-------------|----------------|---------|
| `basic_arithmetic` | Mixed operators with optional parentheses | `min_terms`, `max_terms`, `operators`, `allow_parentheses` | `Calculate 5 * (7 + 3) - 20.` |
| `chain_sum` | Addition and subtraction chains | `min_terms`, `max_terms`, `min_digits`, `max_digits` | `State the final answer to: 23 + 45 - 12 =` |
| `products` | Multiplication tasks | `min_terms`, `max_terms`, `min_digits`, `max_digits` | `Solve: 12 * 25.` |
| `prime_factorization` | Find prime factors of numbers | `min_value`, `max_value` | `Find the prime factorization of 84.` |
| `dice` | Dice probability calculations | `num_dice`, `max_dice_size` | `What are the odds of rolling 30 or higher with 1d20, 1d17, 1d6?` |
| `calendar_arithmetic` | Date and calendar calculations | `year`, `tasks`, `offset_upper_bound` | `If today is Wednesday, what day is 10 days later?` |
| `gcd` | Greatest common divisor | `min_value`, `max_value` | `Find the GCD of 48 and 72.` |
| `lcm` | Least common multiple | `min_value`, `max_value` | `Find the LCM of 12 and 18.` |
| `decimal_arithmetic` | Arithmetic with decimal numbers | `min_terms`, `max_terms`, `decimal_places` | `Calculate 5.25 + 3.75.` |

Sources: [reasoning_gym/arithmetic/__init__.py:1-80]()

## Extending Arithmetic Tasks

New arithmetic tasks can be created by implementing three core components:

1. **Configuration Class**: Define parameters that control task generation
2. **Dataset Class**: Implement task generation and answer scoring logic
3. **Curriculum Class**: Define attribute progression for difficulty levels

To register a new task, use the `register_dataset` function to make it available through the factory system:

```python
register_dataset(
    "my_new_task",                 # Dataset name 
    MyNewTaskDataset,              # Dataset class
    MyNewTaskConfig,               # Config class
    MyNewTaskCurriculum            # Curriculum class (optional)
)
```

Sources: [reasoning_gym/arithmetic/basic_arithmetic.py:270-271](), [reasoning_gym/arithmetic/chain_sum.py:150-151](), [reasoning_gym/arithmetic/products.py:140-141]()

## Integration with Training

Arithmetic tasks are commonly used as training data for reinforcement learning. The configuration files show examples of how these tasks are integrated into training pipelines:

```mermaid
flowchart TD
    Datasets["Arithmetic Datasets"] --> DataGen["Dataset Generation"]
    DataGen --> |"prompts/questions"| TrainData["Training Data"]
    TrainData --> |"batches"| RLTraining["RL Training Loop"]
    ModelAnswers["Model Response"] --> Scoring["Score Answer"]
    Scoring --> |"reward signals"| RLTraining
    RLTraining --> |"update"| Model["Language Model"]
    Model --> |"generates"| ModelAnswers
    
    Curriculum["Curriculum System"] --> |"adjust difficulty"| DataGen
    Metrics["Performance Metrics"] --> |"control"| Curriculum
```

Sources: [training/configs/intra_generalisation/algebra_qwen_3b.yaml:1-224](), [training/configs/intra_generalisation/algorithmic_qwen_3b.yaml:1-224]()

---

# Page: Basic Arithmetic

# Basic Arithmetic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reasoning_gym/arithmetic/basic_arithmetic.py](reasoning_gym/arithmetic/basic_arithmetic.py)
- [reasoning_gym/arithmetic/chain_sum.py](reasoning_gym/arithmetic/chain_sum.py)
- [reasoning_gym/arithmetic/products.py](reasoning_gym/arithmetic/products.py)
- [tests/test_basic_arithmetic.py](tests/test_basic_arithmetic.py)
- [tests/test_chain_sum.py](tests/test_chain_sum.py)
- [tests/test_products.py](tests/test_products.py)
- [training/configs/intra_generalisation/algebra_qwen_3b.yaml](training/configs/intra_generalisation/algebra_qwen_3b.yaml)
- [training/configs/intra_generalisation/algorithmic_qwen_3b.yaml](training/configs/intra_generalisation/algorithmic_qwen_3b.yaml)

</details>



## Purpose and Scope

This page documents the Basic Arithmetic dataset component in the Reasoning Gym framework. It provides a configurable system for generating procedural arithmetic tasks with variable difficulty, supporting all fundamental arithmetic operators (+, -, *, /), configurable term complexity, and various formatting options.

For specific arithmetic task subtypes, see:
- Addition and subtraction tasks only: [Chain Sum](#3.2)
- Multiplication-only tasks: [Other Arithmetic Tasks](#3.4)
- Date and time calculations: [Calendar Arithmetic](#3.3)

## Dataset Structure and Configuration

The Basic Arithmetic dataset is implemented in the `BasicArithmeticDataset` class, which inherits from the base `ProceduralDataset` class. It generates arithmetic expressions with configurable parameters, computes the results, and formats questions appropriately.

```mermaid
classDiagram
    class ProceduralDataset {
        +config
        +seed
        +size
        +__getitem__(idx)
        +score_answer(answer, entry)
    }
    
    class BasicArithmeticDatasetConfig {
        +min_terms: int
        +max_terms: int
        +min_digits: int
        +max_digits: int
        +operators: list[str]
        +allow_parentheses: bool
        +allow_negation: bool
        +format_style: str
        +whitespace: str
        +seed: Optional[int]
        +size: int
        +validate()
    }
    
    class BasicArithmeticDataset {
        -_generate_complex_task()
        -_generate_simple_task()
        -_format_question()
        +__getitem__(idx)
    }
    
    class BasicArithmeticCurriculum {
        +num_terms: RangeAttributeDefinition
        +num_digits: RangeAttributeDefinition
        +increment_attr_level(attr)
        +decrement_attr_level(attr)
        +generate_configuration(base)
    }
    
    ProceduralDataset <|-- BasicArithmeticDataset : "inherits"
    BasicArithmeticDatasetConfig --> BasicArithmeticDataset : "configures"
    BasicArithmeticCurriculum --> BasicArithmeticDatasetConfig : "generates"
```

Sources: [reasoning_gym/arithmetic/basic_arithmetic.py:10-37](), [reasoning_gym/arithmetic/basic_arithmetic.py:65-70](), [reasoning_gym/arithmetic/basic_arithmetic.py:247-267]()

The dataset is configured through `BasicArithmeticDatasetConfig`, which offers the following parameters:

| Parameter | Description | Default |
| --- | --- | --- |
| min_terms | Minimum number of terms in the expression | 2 |
| max_terms | Maximum number of terms in the expression | 6 |
| min_digits | Minimum number of digits in each number | 1 |
| max_digits | Maximum number of digits in each number | 4 |
| operators | List of operators to include | ["+", "-", "*", "/"] |
| allow_parentheses | Whether to include parentheses in expressions | True |
| allow_negation | Whether to allow negative numbers | True |
| format_style | Question formatting style ("simple" or "natural") | "simple" |
| whitespace | Whitespace style in expressions ("no_space", "single", "random") | "single" |
| seed | Random seed for reproducibility | None |
| size | Virtual dataset size | 500 |

Sources: [reasoning_gym/arithmetic/basic_arithmetic.py:11-26]()

## Task Generation Process

The `BasicArithmeticDataset.__getitem__` method generates tasks deterministically based on the index and seed. The generation follows this process:

```mermaid
flowchart TD
    Start["__getitem__(idx)"] --> RNG["Create deterministic RNG"]
    RNG --> TermDigits["Determine num_terms and num_digits"]
    TermDigits --> CheckParens{"allow_parentheses?"}
    
    CheckParens -->|"Yes"| ComplexTask["_generate_complex_task()"]
    CheckParens -->|"No"| SimpleTask["_generate_simple_task()"]
    
    ComplexTask --> FormatQ["_format_question()"]
    SimpleTask --> FormatQ
    
    ComplexTask --> TreeExp["Expression Tree Building"]
    TreeExp --> DivisionHandling["Handle Division for Clean Results"]
    DivisionHandling --> Evaluate["eval_floordiv()"]
    
    SimpleTask --> LinearExp["Linear Expression Building"]
    LinearExp --> SimpleEval["Direct Operation Calculation"]
    
    FormatQ --> Result["Return {question, answer, metadata}"]
```

Sources: [reasoning_gym/arithmetic/basic_arithmetic.py:71-110](), [reasoning_gym/arithmetic/basic_arithmetic.py:112-196](), [reasoning_gym/arithmetic/basic_arithmetic.py:198-234](), [reasoning_gym/arithmetic/basic_arithmetic.py:236-244]()

The dataset supports two types of task generation:

1. **Complex Tasks with Parentheses** (`_generate_complex_task`): 
   - Builds expression trees recursively
   - Handles division operations to ensure clean integer results using `find_common_divisors`
   - Can include nested parentheses and optional negation
   - Expressions are evaluated using `eval_floordiv` which performs integer division

2. **Simple Linear Tasks** (`_generate_simple_task`):
   - Generates a linear sequence of operations without parentheses
   - Ensures division operations result in integer values by choosing appropriate divisors
   - Computes the result step by step as the expression is built

The question is then formatted using `_format_question`, which can use either a simple style ("Calculate X.") or a natural language style with varied templates.

## Curriculum System for Progressive Difficulty

The `BasicArithmeticCurriculum` defines a curriculum for progressive difficulty adjustment with two attributes:

```mermaid
graph TD
    StartCurr["BasicArithmeticCurriculum"] --> Attrs["Attribute Definitions"]
    Attrs --> Terms["num_terms: [2,3,4,5,6]"]
    Attrs --> Digits["num_digits: [1,2,3,4]"]
    
    StartCurr --> Config["generate_configuration()"]
    Terms --> Config
    Digits --> Config
    
    Config --> L1["Level 0: min_terms=2, max_terms=2, min_digits=1, max_digits=1"]
    Config --> L2["Level 1: min_terms=2, max_terms=3, min_digits=1, max_digits=1"]
    Config --> L3["Level 1+2: min_terms=2, max_terms=3, min_digits=1, max_digits=2"]
    
    L1 --> Ex1["Calculate 3 + 4."]
    L2 --> Ex2["Calculate 5 + 2 - 3."]
    L3 --> Ex3["Calculate 12 + 7 - 3."]
```

Sources: [reasoning_gym/arithmetic/basic_arithmetic.py:247-267](), [tests/test_basic_arithmetic.py:103-150]()

The curriculum uses `RangeAttributeDefinition` objects to define two key attributes:

1. **num_terms**: Controls the number of terms in the expression, with levels ranging from 2 to 6
2. **num_digits**: Controls the number of digits in each number, with levels ranging from 1 to 4

This curriculum enables systematic difficulty progression from simple problems (few terms with small numbers) to complex problems (many terms with large numbers). The curriculum can be adjusted using `increment_attr_level` and `decrement_attr_level` methods.

## Relationship to Other Arithmetic Tasks

The Basic Arithmetic dataset is part of a family of arithmetic tasks in Reasoning Gym:

```mermaid
graph TD
    ArithModule["arithmetic/ Module"] --> BasicArithPy["basic_arithmetic.py"]
    ArithModule --> ChainSumPy["chain_sum.py"]
    ArithModule --> ProductsPy["products.py"]
    ArithModule --> OthersPy["Other Arithmetic Tasks"]
    
    BasicArithPy --> BasicDS["BasicArithmeticDataset"]
    ChainSumPy --> ChainDS["ChainSumDataset"]
    ProductsPy --> ProdDS["ProductsDataset"]
    
    BasicDS --> BasicOps["All operators (+,-,*,/)"]
    BasicDS --> ParenOpt["Optional parentheses"]
    BasicDS --> NegOpt["Optional negation"]
    
    ChainDS --> AddSub["Only + and - operators"]
    ProdDS --> MultOnly["Only * operator"]
    
    BasicDS --> RegBasic["Registered as 'basic_arithmetic'"]
    ChainDS --> RegChain["Registered as 'chain_sum'"]
    ProdDS --> RegProd["Registered as 'products'"]
```

Sources: [reasoning_gym/arithmetic/basic_arithmetic.py:270-271](), [reasoning_gym/arithmetic/chain_sum.py:149-150](), [reasoning_gym/arithmetic/products.py:139-140]()

Each arithmetic dataset specializes in different types of operations:
- **BasicArithmeticDataset**: Supports all operators with optional parentheses and negation
- **ChainSumDataset**: Focused on addition and subtraction operations in a linear sequence
- **ProductsDataset**: Specializes in multiplication operations

All these datasets are registered with the factory system for consistent creation and usage.

## Examples of Generated Tasks

The Basic Arithmetic dataset generates tasks with varying complexity based on configuration:

### Simple Tasks (2 terms, 1-digit):
- "Calculate 3 + 4."
- "What is 7 - 2?"
- "Compute 6 * 3."

### Medium Tasks (4 terms, 2-digit):
- "Calculate 45 + 32 - 18 + 27."
- "Solve 12 * 7 + 33 - 16."
- "Evaluate: (45 - 12) * (8 + 3)."

### Complex Tasks (6 terms, 4-digit):
- "Calculate 2584 + 1597 - 3104 * (852 / 213) + 7412."
- "What is (9431 - 5280) * 4762 / (1250 + 750)?"
- "Compute 8751 / 9 + 3692 * 5 - 1273 + 8034."

Sources: [reasoning_gym/arithmetic/basic_arithmetic.py:71-110](), [reasoning_gym/arithmetic/basic_arithmetic.py:236-244]()

## Special Handling for Division Operations

The dataset includes special handling to ensure that division operations always yield integer results. This is implemented through:

1. The `find_common_divisors` function that determines divisors for a clean division
2. The `eval_floordiv` function that replaces standard division with integer division
3. Dynamic adjustment of divisors in complex expressions to ensure clean results

Sources: [reasoning_gym/arithmetic/basic_arithmetic.py:38-62](), [reasoning_gym/arithmetic/basic_arithmetic.py:112-177]()

## Usage with Factory System

To use the Basic Arithmetic dataset, you can create it through the factory system:

```python
from reasoning_gym.factory import create_dataset

# Create dataset with default configuration
dataset = create_dataset("basic_arithmetic")

# Create dataset with custom configuration
dataset = create_dataset(
    "basic_arithmetic", 
    min_terms=2, 
    max_terms=4, 
    min_digits=1, 
    max_digits=2, 
    operators=["+", "-"]
)

# Generate a single task
task = dataset[0]
question = task["question"]  # "Calculate 3 + 5."
answer = task["answer"]      # "8"
```

The dataset can also be used with curriculum learning to progressively adjust difficulty:

```python
from reasoning_gym.factory import get_curriculum, create_dataset

# Get the curriculum
curriculum = get_curriculum("basic_arithmetic")

# Start with baseline configuration
config = curriculum.generate_configuration({"seed": 42, "size": 100})
dataset = create_dataset("basic_arithmetic", **config.__dict__)

# Increase difficulty
curriculum.increment_attr_level("num_terms")
harder_config = curriculum.generate_configuration({"seed": 42, "size": 100})
harder_dataset = create_dataset("basic_arithmetic", **harder_config.__dict__)
```

Sources: [reasoning_gym/arithmetic/basic_arithmetic.py:270-271](), [tests/test_basic_arithmetic.py:103-150]()

---

# Page: Decimal Arithmetic

# Decimal Arithmetic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reasoning_gym/algorithmic/caesar_cipher.py](reasoning_gym/algorithmic/caesar_cipher.py)
- [reasoning_gym/algorithmic/graph_color.py](reasoning_gym/algorithmic/graph_color.py)
- [reasoning_gym/arithmetic/decimal_arithmetic.py](reasoning_gym/arithmetic/decimal_arithmetic.py)
- [reasoning_gym/arithmetic/decimal_chain_sum.py](reasoning_gym/arithmetic/decimal_chain_sum.py)
- [tests/test_caesar_cipher.py](tests/test_caesar_cipher.py)
- [tests/test_decimal_arithmetic.py](tests/test_decimal_arithmetic.py)
- [tests/test_decimal_chain_sum.py](tests/test_decimal_chain_sum.py)
- [tests/test_graph_color.py](tests/test_graph_color.py)

</details>



## Purpose and Overview

This document describes the Decimal Arithmetic dataset module in the Reasoning Gym framework. The module generates arithmetic problems involving decimal numbers with configurable precision, supporting all basic arithmetic operations (+, -, *, /) with random parenthesization to test understanding of operator precedence. 

Unlike [Basic Arithmetic](#3.1) which focuses primarily on integer operations, this module specifically targets operations with decimal numbers, requiring careful handling of decimal places and rounding. For other arithmetic operations like [Calendar Arithmetic](#3.3), please see their respective documentation.

Sources: [reasoning_gym/arithmetic/decimal_arithmetic.py:1-9]()

## System Architecture

The Decimal Arithmetic module consists of three primary components that work together in the reasoning gym framework:

```mermaid
classDiagram
    class DecimalArithmeticConfig {
        +min_num_decimal_places: int
        +max_num_decimal_places: int
        +min_terms: int
        +max_terms: int
        +precision: int
        +seed: Optional[int]
        +size: int
        +validate()
    }
    
    class DecimalArithmeticDataset {
        +config: DecimalArithmeticConfig
        +__getitem__(idx): dict
        +score_answer(answer, entry): float
    }
    
    class DecimalArithmeticCurriculum {
        +decimal_places: RangeAttributeDefinition
        +precision: ScalarAttributeDefinition
        +num_terms: RangeAttributeDefinition
    }
    
    ProceduralDataset <|-- DecimalArithmeticDataset
    BaseCurriculum <|-- DecimalArithmeticCurriculum
    DecimalArithmeticConfig --> DecimalArithmeticDataset
    DecimalArithmeticCurriculum --> DecimalArithmeticConfig
    
    note for DecimalArithmeticConfig "Controls problem parameters"
    note for DecimalArithmeticDataset "Generates and scores problems"
    note for DecimalArithmeticCurriculum "Defines difficulty progression"
```

Sources: [reasoning_gym/arithmetic/decimal_arithmetic.py:13-260]()

## Configuration Parameters

The `DecimalArithmeticConfig` class defines the parameters that control problem generation:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `min_num_decimal_places` | int | 3 | Minimum number of decimal places in operands |
| `max_num_decimal_places` | int | 3 | Maximum number of decimal places in operands |
| `min_terms` | int | 2 | Minimum number of terms in the expression |
| `max_terms` | int | 6 | Maximum number of terms in the expression |
| `precision` | int | 12 | Precision for Decimal arithmetic operations |
| `seed` | Optional[int] | None | Random seed for reproducible generation |
| `size` | int | 500 | Virtual size of the dataset |

The config includes a `validate()` method that ensures the precision is properly set relative to the maximum decimal places to maintain calculation accuracy.

Sources: [reasoning_gym/arithmetic/decimal_arithmetic.py:13-29]()

## Problem Generation Process

The decimal arithmetic problems are generated through a multi-step process:

```mermaid
flowchart TD
    A["Dataset.__getitem__(idx)"] --> B["Create deterministic RNG from seed+idx"]
    B --> C["Configure Decimal precision context"]
    C --> D["Generate random number of terms"]
    D --> E["generate_arithmetic_problem()"]
    E --> F["evaluate_expression()"]
    F --> G["Return formatted problem and answer"]
    
    subgraph "Problem Generation"
        E1["Generate decimal operands with specified places"] --> E2["Choose random operators"]
        E2 --> E3["build_grouped_expression() with parentheses"]
    end
    
    subgraph "Expression Evaluation"
        F1["Parse expression with AST"] --> F2["_eval_ast() recursive evaluation"]
        F2 --> F3["Return precise Decimal result"]
    end
    
    E --> E1
    E3 --> E
    F --> F1
```

The process ensures that:
1. All numbers have specified decimal places, randomly chosen within the configured range
2. Expressions have random structure with parentheses for varied operator precedence
3. All arithmetic is performed with the specified precision to avoid floating-point errors

Sources: [reasoning_gym/arithmetic/decimal_arithmetic.py:159-203](), [reasoning_gym/arithmetic/decimal_arithmetic.py:54-104]()

## Expression Building

A key feature of this module is the recursive construction of arithmetic expressions with random parenthesis grouping. The `build_grouped_expression` function creates expressions by:

1. Recursively splitting the operands at random points
2. Inserting operators at the split points
3. Randomly adding parentheses around subexpressions (50% chance)

This creates complex expressions that test understanding of operator precedence.

Example generated expression:
```
(3.142 * 2.718) + (4.669 - 1.234)
```

Sources: [reasoning_gym/arithmetic/decimal_arithmetic.py:32-52]()

## Decimal Arithmetic Evaluation

The module uses AST parsing and the `Decimal` class for precise evaluation of expressions:

1. The expression string is parsed into an AST with `ast.parse()`
2. The AST is recursively evaluated with `_eval_ast()`, handling each type of node:
   - Binary operations (add, subtract, multiply, divide)
   - Unary operations (+/-)
   - Constants and numbers

This approach ensures that all arithmetic is performed with consistent precision and proper handling of decimal places.

Sources: [reasoning_gym/arithmetic/decimal_arithmetic.py:107-150]()

## Answer Scoring

The scoring function compares the user's answer (converted to `Decimal`) with the correct answer, allowing a small tolerance based on the precision:

```
def score_answer(self, answer: Optional[str], entry: dict[str, Any]) -> float:
    try:
        user_ans: Decimal = Decimal(answer)
        correct_ans: Decimal = Decimal(entry["answer"])
        
        # Determine tolerance based on the desired precision
        precision: int = self.config.max_num_decimal_places
        tol: Decimal = Decimal(10) ** (-precision)
        if abs(user_ans - correct_ans) <= tol:
            return 1.0
    except Exception:
        pass
    
    return 0.0
```

This scoring allows for minor rounding differences while maintaining the required level of precision.

Sources: [reasoning_gym/arithmetic/decimal_arithmetic.py:205-229]()

## Curriculum Implementation

The `DecimalArithmeticCurriculum` defines three attributes for difficulty progression:

| Attribute | Type | Levels | Description |
|-----------|------|--------|-------------|
| `decimal_places` | RangeAttributeDefinition | [3, 5, 8, 10] | Number of decimal places |
| `precision` | ScalarAttributeDefinition | [5, 7, 10, 12] | Precision of calculations |
| `num_terms` | RangeAttributeDefinition | [2, 5, 8, 10] | Number of terms in expressions |

The curriculum allows for:
- Incrementing/decrementing specific difficulty dimensions
- Generating configurations of varying difficulty
- Maintaining relationships between parameters (e.g., precision must exceed decimal places)

Sources: [reasoning_gym/arithmetic/decimal_arithmetic.py:232-262]()

## Usage Example

```python
from reasoning_gym.factory import create_dataset

# Create a dataset with default parameters
dataset = create_dataset("decimal_arithmetic", seed=42, size=100)

# Get a problem
problem = dataset[0]
print(problem["question"])

# Evaluate an answer
score = dataset.score_answer("12.345", problem)
```

For curriculum-based usage:

```python
from reasoning_gym.factory import get_curriculum, create_dataset

curriculum = get_curriculum("decimal_arithmetic")
curriculum.increment_attr_level("decimal_places")  # Increase difficulty
curriculum.increment_attr_level("num_terms")       # Increase difficulty further

config = curriculum.generate_configuration({"seed": 42, "size": 100})
dataset = create_dataset("decimal_arithmetic", **config.__dict__)
```

Sources: [tests/test_decimal_arithmetic.py:10-87]()

## Relationship to Other Arithmetic Modules

```mermaid
graph TD
    subgraph "reasoning_gym.arithmetic"
        A["Basic Arithmetic<br/>(Integer Operations)"]
        B["Decimal Arithmetic<br/>(Precise Decimal Operations)"]
        C["Decimal Chain Sum<br/>(Addition/Subtraction Chains)"]
        D["Calendar Arithmetic<br/>(Date Calculations)"]
        E["Other Arithmetic Tasks<br/>(Prime Factorization, GCD, etc.)"]
    end
    
    A --- B
    B --- C
    A --- D
    A --- E
    
    subgraph "Related Components"
        F["ProceduralDataset<br/>(Base Dataset Class)"]
        G["BaseCurriculum<br/>(Curriculum Interface)"]
        H["AST Evaluation<br/>(Expression Parsing)"]
    end
    
    F --> A
    F --> B
    F --> C
    F --> D
    F --> E
    G --> A
    G --> B
    G --> C
    G --> D
    G --> E
    H --> B
```

The Decimal Arithmetic module is one of several arithmetic modules in the reasoning_gym framework, specifically focusing on precise decimal operations with emphasis on correct handling of decimal places and operator precedence.

Sources: [reasoning_gym/arithmetic/decimal_arithmetic.py:1-263](), [reasoning_gym/arithmetic/decimal_chain_sum.py:1-204]()

---

# Page: Calendar Arithmetic

# Calendar Arithmetic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reasoning_gym/arithmetic/__init__.py](reasoning_gym/arithmetic/__init__.py)
- [reasoning_gym/arithmetic/calendar_arithmetic.py](reasoning_gym/arithmetic/calendar_arithmetic.py)
- [reasoning_gym/arithmetic/dice.py](reasoning_gym/arithmetic/dice.py)
- [reasoning_gym/arithmetic/prime_factorization.py](reasoning_gym/arithmetic/prime_factorization.py)
- [tests/test_calendar_arithmetic.py](tests/test_calendar_arithmetic.py)
- [tests/test_dice.py](tests/test_dice.py)
- [tests/test_prime_factorization.py](tests/test_prime_factorization.py)

</details>



This document provides technical documentation for the Calendar Arithmetic task system within the Reasoning Gym framework. Calendar Arithmetic generates various date and time-related reasoning problems that test a model's ability to perform calculations with dates, determine weekdays, count intervals, and recognize calendar patterns. These tasks simulate real-world temporal reasoning challenges that humans regularly solve.

## System Overview

The Calendar Arithmetic module is a procedural dataset generator that creates calendar-based reasoning problems with configurable parameters. It's part of the Arithmetic tasks domain in the Reasoning Gym.

```mermaid
classDiagram
    class ProceduralDataset {
        +config
        +seed
        +size
        +__getitem__(idx)
        +score_answer(answer, entry)
    }
    
    class CalendarArithmeticDataset {
        +DAY_QUESTION_TEMPLATES
        +COUNT_QUESTION_TEMPLATES
        +task_handlers
        +tasks
        +__getitem__(idx)
        +score_answer(answer, entry)
    }
    
    class CalendarArithmeticConfig {
        +year
        +tasks
        +offset_upper_bound
        +leap_year_range
        +seed
        +size
        +validate()
    }
    
    class CalendarTask {
        <<enum>>
        +WEEKDAY_OFFSET
        +WEEKDAY_OF_DATE
        +WEEKDAY_OF_DATE_FROM_FIRST_DATE
        +RECURRING_EVENT_CALCULATIONS
        +COUNT_DAYS
        +COUNT_BUSINESS_DAYS
        +IS_LEAP_YEAR
    }
    
    class Weekday {
        <<enum>>
        +MONDAY to SUNDAY
        +from_date(d)
        +random(rng)
        +index
    }
    
    class BaseCurriculum {
        +_define_attributes()
        +increment_attr_level(attr)
        +decrement_attr_level(attr)
        +generate_configuration(base)
    }
    
    class CalendarArithmeticCurriculum {
        +_define_attributes()
    }
    
    ProceduralDataset <|-- CalendarArithmeticDataset
    CalendarArithmeticDataset --> CalendarArithmeticConfig : "uses"
    CalendarArithmeticDataset --> CalendarTask : "implements"
    CalendarArithmeticDataset --> Weekday : "uses"
    BaseCurriculum <|-- CalendarArithmeticCurriculum
    CalendarArithmeticCurriculum --> CalendarArithmeticConfig : "configures"
```

Sources: [reasoning_gym/arithmetic/calendar_arithmetic.py:1-530](), [reasoning_gym/arithmetic/__init__.py:7]()

## Task Types

Calendar Arithmetic provides seven distinct task types that test different calendar reasoning abilities:

```mermaid
graph TD
    A["CalendarTask"] --> B1["WEEKDAY_OFFSET"]
    A --> B2["WEEKDAY_OF_DATE"]
    A --> B3["WEEKDAY_OF_DATE_FROM_FIRST_DATE"]
    A --> B4["RECURRING_EVENT_CALCULATIONS"]
    A --> B5["COUNT_DAYS"]
    A --> B6["COUNT_BUSINESS_DAYS"]
    A --> B7["IS_LEAP_YEAR"]
    
    B1 --> C1["Calculate weekday after adding/subtracting days"]
    B2 --> C2["Determine weekday for a given date"]
    B3 --> C3["Calculate weekday relative to January 1st"]
    B4 --> C4["Find date for ordinal weekday patterns"]
    B5 --> C5["Count specific weekdays between dates"]
    B6 --> C6["Count business days between dates"]
    B7 --> C7["Determine if a year is a leap year"]
```

Sources: [reasoning_gym/arithmetic/calendar_arithmetic.py:44-52]()

### Task Examples and Implementations

Each task type is implemented as a separate method in the `CalendarArithmeticDataset` class:

| Task Type | Example Question | Implementation Method |
|-----------|------------------|----------------------|
| Weekday Offset | "If today is Wednesday, March 13, 2024, what day of the week will it be in 10 days?" | `_weekday_offset()` |
| Weekday of Date | "What day of the week was January 15, 2024?" | `_weekday_of_date()` |
| Weekday from First Date | "If January 1st fell on a Monday, what day of the week will March 15 be?" | `_weekday_of_date_from_first_date()` |
| Recurring Event | "If a meeting is scheduled on the second Tuesday of May 2024, on which day does it fall?" | `_recurring_event_day()` |
| Count Days | "How many Mondays are there from March 1, 2024 to March 31, 2024?" | `_count_days()` |
| Count Business Days | "How many business days are there between March 1, 2024 and March 15, 2024?" | `_count_business_days()` |
| Is Leap Year | "Is 2024 a leap year?" | `_is_leap_year()` |

Sources: [reasoning_gym/arithmetic/calendar_arithmetic.py:115-123](), [reasoning_gym/arithmetic/calendar_arithmetic.py:144-418]()

## Dataset Generation Flow

The Calendar Arithmetic dataset procedurally generates tasks following this process:

```mermaid
flowchart TD
    A["CalendarArithmeticDataset.__getitem__(idx)"] --> B["Initialize random generator with seed+idx"]
    B --> C["Select random task from configured tasks"]
    C --> D["Call appropriate task handler method"]
    D --> E["Generate question components"]
    E --> F["Select question template"]
    F --> G["Format question with templates"]
    G --> H["Return question, answer, metadata dictionary"]
    
    subgraph "Task Handler Example: _weekday_offset"
        I["Generate random date"]
        J["Apply day offset"]
        K["Calculate target weekday"]
        L["Format with templates"]
    end
    
    D --> I
    I --> J
    J --> K
    K --> L
    L --> H
```

Sources: [reasoning_gym/arithmetic/calendar_arithmetic.py:127-141](), [reasoning_gym/arithmetic/calendar_arithmetic.py:144-180]()

## Configuration

The `CalendarArithmeticConfig` class provides several parameters to customize task generation:

```mermaid
classDiagram
    class CalendarArithmeticConfig {
        +year: int = 2022
        +tasks: Optional[list[str]] = None
        +offset_upper_bound: int = 100
        +leap_year_range: int = 200
        +seed: Optional[int] = 42
        +size: int = 500
        +validate()
    }
```

Key parameters include:
- `year`: Base year for date calculations (default: 2022)
- `tasks`: List of enabled task types (default: all tasks)
- `offset_upper_bound`: Maximum day range for offset calculations (default: 100)
- `leap_year_range`: Year range for leap year tasks (default: 200)
- `seed`: Random seed for deterministic generation (default: 42)
- `size`: Virtual dataset size (default: 500)

Sources: [reasoning_gym/arithmetic/calendar_arithmetic.py:54-86]()

## Answer Scoring

The `score_answer` method evaluates model responses with task-specific criteria:

| Task Type | Scoring Logic |
|-----------|---------------|
| Weekday Tasks | 1.0 for exact match<br>0.1 for valid weekday but incorrect<br>0.05 for case-insensitive match<br>0.0 otherwise |
| Count Tasks | Uses exponential decay based on relative error:<br>`max(0.0, math.exp(-5 * relative_error))` |
| Leap Year Tasks | 1.0 for exact match (Yes/No)<br>0.0 otherwise |

This scoring system provides precise and gradual rewards for model responses based on their accuracy.

Sources: [reasoning_gym/arithmetic/calendar_arithmetic.py:438-493]()

## Curriculum Learning

The `CalendarArithmeticCurriculum` defines progression paths to gradually increase difficulty:

```mermaid
flowchart TD
    A["CalendarArithmeticCurriculum"] --> B1["tasks attribute"]
    A --> B2["offset_upper_bound attribute"]
    
    B1 --> C1["Level 1: weekday_of_date only"]
    C1 --> C2["Level 2: + is_leap_year, weekday_offset"]
    C2 --> C3["Level 3: + count_days, count_business_days"]
    C3 --> C4["Level 4: + weekday_of_date_from_first_date, recurring_event_day"]
    
    B2 --> D1["Level 1: 30 days"]
    D1 --> D2["Level 2: 100 days"]
    D2 --> D3["Level 3: 250 days"]
    D3 --> D4["Level 4: 365 days"]
```

The curriculum allows for systematic skill development by controlling:
1. The types of tasks presented (adding more complex tasks as skill increases)
2. The complexity of those tasks (expanding date ranges for harder problems)

Sources: [reasoning_gym/arithmetic/calendar_arithmetic.py:496-527]()

## Weekday Handling

Calendar Arithmetic has special handling for weekdays through the `Weekday` enum class:

```mermaid
classDiagram
    class Weekday {
        <<enum>>
        +MONDAY
        +TUESDAY
        +WEDNESDAY
        +THURSDAY
        +FRIDAY
        +SATURDAY
        +SUNDAY
        +from_date(d: date) Weekday
        +random(rng: Random) Weekday
        +index: int
        +__str__() str
    }
```

The `Weekday` enum provides convenient methods for:
- Converting Python `date` objects to weekday enums
- Generating random weekdays
- Getting weekday indexes (0-6)
- String representation of weekdays

Sources: [reasoning_gym/arithmetic/calendar_arithmetic.py:15-41]()

## Integration with Reasoning Gym

Calendar Arithmetic is registered with the Reasoning Gym factory system:

```mermaid
flowchart LR
    A["register_dataset(DATASET_NAME, CalendarArithmeticDataset, CalendarArithmeticConfig, CalendarArithmeticCurriculum)"] --> B["Factory.DATASETS"]
    B --> C["Factory.create_dataset('calendar_arithmetic', ...)"]
    C --> D["CalendarArithmeticDataset instance"]
```

This registration allows creating Calendar Arithmetic datasets through the standard Reasoning Gym factory interface.

Sources: [reasoning_gym/arithmetic/calendar_arithmetic.py:530](), [reasoning_gym/arithmetic/__init__.py:7](), [reasoning_gym/arithmetic/__init__.py:34-36]()

## Testing

The module includes comprehensive test coverage to verify:
- Configuration validation
- Deterministic generation
- Item structure consistency
- Answer format correctness
- Scoring function accuracy
- Date consistency
- Curriculum progression

Specific test cases for calendar calculation correctness ensure the mathematical validity of generated problems and answers.

Sources: [tests/test_calendar_arithmetic.py:1-219]()

---

# Page: Other Arithmetic Tasks

# Other Arithmetic Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reasoning_gym/algorithmic/cryptarithm.py](reasoning_gym/algorithmic/cryptarithm.py)
- [reasoning_gym/algorithmic/palindrome_generation.py](reasoning_gym/algorithmic/palindrome_generation.py)
- [reasoning_gym/algorithmic/rotten_oranges.py](reasoning_gym/algorithmic/rotten_oranges.py)
- [reasoning_gym/arithmetic/__init__.py](reasoning_gym/arithmetic/__init__.py)
- [reasoning_gym/arithmetic/calendar_arithmetic.py](reasoning_gym/arithmetic/calendar_arithmetic.py)
- [reasoning_gym/arithmetic/dice.py](reasoning_gym/arithmetic/dice.py)
- [reasoning_gym/arithmetic/fraction_simplification.py](reasoning_gym/arithmetic/fraction_simplification.py)
- [reasoning_gym/arithmetic/gcd.py](reasoning_gym/arithmetic/gcd.py)
- [reasoning_gym/arithmetic/lcm.py](reasoning_gym/arithmetic/lcm.py)
- [reasoning_gym/arithmetic/leg_counting.py](reasoning_gym/arithmetic/leg_counting.py)
- [reasoning_gym/arithmetic/prime_factorization.py](reasoning_gym/arithmetic/prime_factorization.py)
- [reasoning_gym/graphs/family_relationships.py](reasoning_gym/graphs/family_relationships.py)
- [tests/test_calendar_arithmetic.py](tests/test_calendar_arithmetic.py)
- [tests/test_cryptarithm.py](tests/test_cryptarithm.py)
- [tests/test_dice.py](tests/test_dice.py)
- [tests/test_family_relationships.py](tests/test_family_relationships.py)
- [tests/test_fraction_simplification.py](tests/test_fraction_simplification.py)
- [tests/test_gcd.py](tests/test_gcd.py)
- [tests/test_lcm.py](tests/test_lcm.py)
- [tests/test_leg_counting.py](tests/test_leg_counting.py)
- [tests/test_palindrome.py](tests/test_palindrome.py)
- [tests/test_prime_factorization.py](tests/test_prime_factorization.py)
- [tests/test_rotten_oranges.py](tests/test_rotten_oranges.py)

</details>



This page documents the remaining arithmetic tasks in the Reasoning Gym not covered in [Basic Arithmetic](#3.1), [Decimal Arithmetic](#3.2), or [Calendar Arithmetic](#3.3). These include prime factorization, greatest common divisor (GCD), least common multiple (LCM), fraction simplification, leg counting, and dice-based probability problems.

## Task Overview

This diagram shows the arithmetic tasks covered in this document and their relationship to the Reasoning Gym framework:

```mermaid
classDiagram
    class ProceduralDataset {
        +config
        +seed
        +size
        +__getitem__(idx)
        +score_answer(answer, entry)
    }
    
    class BaseCurriculum {
        +_define_attributes()
        +increment_attr_level(attr)
        +decrement_attr_level(attr)
        +generate_configuration(base)
    }
    
    ProceduralDataset <|-- PrimeFactorizationDataset
    ProceduralDataset <|-- GCDDataset
    ProceduralDataset <|-- LCMDataset
    ProceduralDataset <|-- FractionSimplificationDataset
    ProceduralDataset <|-- LegCountingDataset
    ProceduralDataset <|-- DiceDataset
    
    BaseCurriculum <|-- PrimeFactorizationCurriculum
    BaseCurriculum <|-- GCDCurriculum
    BaseCurriculum <|-- LCMCurriculum
    BaseCurriculum <|-- FractionSimplificationCurriculum
    BaseCurriculum <|-- LegCountingCurriculum
    BaseCurriculum <|-- DiceCurriculum
    
    class PrimeFactorizationDataset {
        +_prime_factors(n)
        +_normalize_answer(answer)
    }
    
    class GCDDataset {
        +_generate_numbers(rng)
    }
    
    class LCMDataset {
        +_generate_numbers(rng)
    }
    
    class FractionSimplificationDataset {
        +_generate_fraction(rng)
        +_format_fraction(num, den, style)
        +_extract_fraction(answer)
    }
    
    class LegCountingDataset {
        +_generate_animals(rng)
    }
    
    class DiceDataset {
        +compute_probability(dice, target)
    }
```

Sources: [reasoning_gym/arithmetic/prime_factorization.py](), [reasoning_gym/arithmetic/gcd.py](), [reasoning_gym/arithmetic/lcm.py](), [reasoning_gym/arithmetic/fraction_simplification.py](), [reasoning_gym/arithmetic/leg_counting.py](), [reasoning_gym/arithmetic/dice.py]()

## Prime Factorization Task

The Prime Factorization task generates questions asking users to decompose a number into its prime factors. Each number is represented as a product of prime numbers, providing a foundational mathematical challenge.

### Implementation Details

```mermaid
flowchart TD
    subgraph "PrimeFactorizationDataset"
        A["__getitem__(idx)"] --> B["Generate random number"]
        B --> C["Calculate prime factors"]
        C --> D["Format answer as multiplication"]
        D --> E["Return question, answer, metadata"]
        
        F["_prime_factors(n)"] --> G["Compute prime factors algorithm"]
        H["score_answer(answer, entry)"] --> I["Normalize factors"]
        I --> J["Compare with correct answer"]
    end
    
    subgraph "PrimeFactorizationConfig"
        K["min_value: Minimum number to factorize"]
        L["max_value: Maximum number to factorize"]
        M["seed: Random seed"]
        N["size: Dataset size"]
    end
    
    subgraph "PrimeFactorizationCurriculum"
        O["value: Range attribute"] --> P["Configures difficulty level"]
    end
```

Sources: [reasoning_gym/arithmetic/prime_factorization.py]()

The task is implemented in [`PrimeFactorizationDataset`](reasoning_gym/arithmetic/prime_factorization.py:29-97), which extends `ProceduralDataset`. The class uses a standard prime factorization algorithm that tries dividing the number by sequential integers, starting with 2.

The dataset configuration allows setting the minimum and maximum values for the numbers to be factorized:

```python
@dataclass
class PrimeFactorizationConfig:
    min_value: int = 2      # Minimum number to factorize
    max_value: int = 1000   # Maximum number to factorize
    seed: Optional[int] = None
    size: int = 500         # Virtual dataset size
```

The scoring function ([reasoning_gym/arithmetic/prime_factorization.py:50-67]()) gives:
- 1.0 points for the correct factorization
- 0.5 points if the product of the factors is correct but not fully factorized
- 0.01 points for incorrect answers

### Example Question

```
Find the prime factorization of 84. Write the factors separated by × (Example: for 12 the answer would be: 2 × 2 × 3)
```

Answer: `2 × 2 × 3 × 7`

Sources: [reasoning_gym/arithmetic/prime_factorization.py](), [tests/test_prime_factorization.py]()

## Greatest Common Divisor (GCD) Task

The GCD task generates questions about finding the greatest common divisor of multiple numbers, testing understanding of number theory and divisibility.

### Implementation Details

```mermaid
flowchart TD
    subgraph "GCDDataset"
        A["__getitem__(idx)"] --> B["Generate random numbers"]
        B --> C["Calculate GCD using reduce(gcd, numbers)"]
        C --> D["Format question"]
        D --> E["Return question, answer, metadata"]
        
        F["_generate_numbers(rng)"] --> G["Try to generate numbers with GCD > 1"]
    end
    
    subgraph "GCDConfig"
        H["min_numbers: Minimum count of numbers"]
        I["max_numbers: Maximum count of numbers"]
        J["min_value: Minimum value for each number"]
        K["max_value: Maximum value for each number"]
        L["seed: Random seed"]
        M["size: Dataset size"]
    end
    
    subgraph "GCDCurriculum"
        N["num_terms: Range attribute"] --> O["Controls number complexity"]
        P["value: Range attribute"] --> Q["Controls value complexity"]
    end
```

Sources: [reasoning_gym/arithmetic/gcd.py]()

The GCD task is implemented in [`GCDDataset`](reasoning_gym/arithmetic/gcd.py:34-78), which extends `ProceduralDataset`. It uses Python's built-in `math.gcd` function combined with `functools.reduce` to calculate the GCD of multiple numbers.

The configuration allows setting:
- The range for the number of integers (min_numbers, max_numbers)
- The range for the values of each integer (min_value, max_value)

The task attempts to generate problems with GCD > 1 to make the problems more interesting, but will fall back to any valid numbers if it can't find suitable ones after three attempts.

### Example Question

```
Find the Greatest Common Divisor (GCD) of these numbers: 36, 48, 60. Give only the GCD as your final answer.
```

Answer: `12`

Sources: [reasoning_gym/arithmetic/gcd.py](), [tests/test_gcd.py]()

## Least Common Multiple (LCM) Task

The LCM task generates questions about finding the least common multiple of multiple numbers, complementing the GCD task and further exploring number theory concepts.

### Implementation Details

```mermaid
flowchart TD
    subgraph "LCMDataset"
        A["__getitem__(idx)"] --> B["Generate random numbers"]
        B --> C["Calculate LCM using reduce(lcm, numbers)"]
        C --> D["Format question"]
        D --> E["Return question, answer, metadata"]
        
        F["_generate_numbers(rng)"] --> G["Try to generate numbers with LCM < product"]
    end
    
    subgraph "LCMConfig"
        H["min_numbers: Minimum count of numbers"]
        I["max_numbers: Maximum count of numbers"]
        J["min_value: Minimum value for each number"]
        K["max_value: Maximum value for each number"]
        L["seed: Random seed"]
        M["size: Dataset size"]
    end
    
    subgraph "LCMCurriculum"
        N["numbers: Range attribute"] --> O["Controls number complexity"]
        P["value: Range attribute"] --> Q["Controls value complexity"]
    end
```

Sources: [reasoning_gym/arithmetic/lcm.py]()

The LCM task is implemented in [`LCMDataset`](reasoning_gym/arithmetic/lcm.py:34-78), which extends `ProceduralDataset`. Similar to the GCD task, it uses Python's built-in `math.lcm` function combined with `functools.reduce` to calculate the LCM of multiple numbers.

The configuration options are similar to the GCD task, allowing customization of both the number of integers and their value ranges. The implementation attempts to generate problems where the LCM is less than the product of all numbers (meaning the numbers share some common factors), making the problems more interesting.

### Example Question

```
Find the Least Common Multiple (LCM) of these numbers: 12, 18, 24
```

Answer: `72`

Sources: [reasoning_gym/arithmetic/lcm.py](), [tests/test_lcm.py]()

## Fraction Simplification Task

The Fraction Simplification task generates questions asking users to simplify fractions to their lowest terms, requiring understanding of GCD concepts.

### Implementation Details

```mermaid
flowchart TD
    subgraph "FractionSimplificationDataset"
        A["__getitem__(idx)"] --> B["Generate fraction and its simplified form"]
        B --> C["Choose formatting style"]
        C --> D["Format question and answer"]
        D --> E["Return question, answer, metadata"]
        
        F["_generate_fraction(rng)"] --> G["Generate simplified fraction"]
        G --> H["Multiply by factor to create unsimplified fraction"]
        
        I["_format_fraction(num, den, style)"] --> J["Format with plain, LaTeX inline, frac, or dfrac"]
        
        K["score_answer(answer, entry)"] --> L["Extract fraction from answer"]
        L --> M["Compare with correct simplified fraction"]
    end
    
    subgraph "FractionSimplificationConfig"
        N["min_value: Minimum value for numerator/denominator"]
        O["max_value: Maximum value for numerator/denominator"]
        P["min_factor: Minimum multiplication factor"]
        Q["max_factor: Maximum multiplication factor"]
        R["styles: Fraction formatting styles"]
        S["seed: Random seed"]
        T["size: Dataset size"]
    end
    
    subgraph "FractionSimplificationCurriculum"
        U["value: Range attribute"] --> V["Controls value complexity"]
        W["factor: Range attribute"] --> X["Controls factor complexity"]
    end
```

Sources: [reasoning_gym/arithmetic/fraction_simplification.py]()

The Fraction Simplification task is implemented in [`FractionSimplificationDataset`](reasoning_gym/arithmetic/fraction_simplification.py:42-162), which extends `ProceduralDataset`. The task works by:

1. Generating a simplified fraction with coprime numerator and denominator
2. Multiplying both by a random factor to create an unsimplified version
3. Formatting the question and answer in one of several styles (plain, LaTeX inline, LaTeX frac, or LaTeX dfrac)

The configuration allows customizing:
- Range for numerator/denominator values
- Range for multiplication factors
- Formatting styles for the fractions

The scoring function ([reasoning_gym/arithmetic/fraction_simplification.py:135-162]()) extracts the fraction from the answer using regex patterns to handle both plain and LaTeX formats, then compares with the expected answer.

### Example Question

```
Simplify the fraction $\frac{48}{64}$ to its lowest terms. Give only the simplified fraction as your final answer.
```

Answer: `$\frac{3}{4}$`

Sources: [reasoning_gym/arithmetic/fraction_simplification.py](), [tests/test_fraction_simplification.py]()

## Leg Counting Task

The Leg Counting task generates arithmetic problems dressed up as animal leg counting exercises, providing a practical context for addition and multiplication.

### Implementation Details

```mermaid
flowchart TD
    subgraph "LegCountingDataset"
        A["__getitem__(idx)"] --> B["Generate random set of animals and counts"]
        B --> C["Calculate total number of legs"]
        C --> D["Format question"]
        D --> E["Return question, answer, metadata"]
        
        F["_generate_animals(rng)"] --> G["Select random animals with random counts"]
    end
    
    subgraph "LegCountingConfig"
        H["min_animals: Minimum number of animals"]
        I["max_animals: Maximum number of animals"]
        J["min_instances: Minimum instances of each animal"]
        K["max_instances: Maximum instances of each animal"]
        L["seed: Random seed"]
        M["size: Dataset size"]
    end
    
    subgraph "ANIMALS Dictionary"
        N["snake: 0 legs"]
        O["chicken: 2 legs"]
        P["dog: 4 legs"]
        Q["ant: 6 legs"]
        R["spider: 8 legs"]
        S["crab: 10 legs"]
        T["More animals..."]
    end
    
    subgraph "LegCountingCurriculum"
        U["num_animals: Range attribute"] --> V["Controls animal diversity"]
        W["num_instances: Range attribute"] --> X["Controls instance count complexity"]
    end
```

Sources: [reasoning_gym/arithmetic/leg_counting.py]()

The Leg Counting task is implemented in [`LegCountingDataset`](reasoning_gym/arithmetic/leg_counting.py:86-135), which extends `ProceduralDataset`. The task uses a predefined dictionary of animals and their leg counts ([reasoning_gym/arithmetic/leg_counting.py:10-56]()) to generate arithmetic problems about counting the total number of legs.

The configuration allows customizing:
- The number of different animal types in each problem
- The number of instances of each animal

The task generates questions by:
1. Selecting random animals from the dictionary
2. Assigning random counts to each animal
3. Calculating the total number of legs
4. Formatting a natural language question

### Example Question

```
Your task is to count how many legs there are in total when given a list of animals.

Now, how many legs are there in total if you have 3 dogs, 2 chickens, 1 spider?
```

Answer: `18` (3 dogs × 4 legs + 2 chickens × 2 legs + 1 spider × 8 legs)

Sources: [reasoning_gym/arithmetic/leg_counting.py](), [tests/test_leg_counting.py]()

## Dice Probability Task

The Dice task generates probability calculation problems involving rolling various combinations of dice, requiring understanding of probability concepts and dynamic programming.

### Implementation Details

```mermaid
flowchart TD
    subgraph "DiceDataset"
        A["__getitem__(idx)"] --> B["Generate puzzle using specified parameters"]
        B --> C["Format question and answer"]
        C --> D["Return question, answer, metadata"]
    end
    
    subgraph "compute_probability Function"
        E["compute_probability(dice, target)"] --> F["Use dynamic programming to compute probability"]
        F --> G["Return probability as fraction and float"]
    end
    
    subgraph "generate_puzzle Function"
        H["generate_puzzle(num_dice, max_dice_size, rng)"] --> I["Generate dice configurations"]
        I --> J["Select target sum in middle range"]
        J --> K["Compute probability"]
        K --> L["Return puzzle details"]
    end
    
    subgraph "DiceConfig"
        M["num_dice: Number of dice to roll"]
        N["max_dice_size: Maximum die size"]
        O["seed: Random seed"]
        P["size: Dataset size"]
    end
    
    subgraph "DiceCurriculum"
        Q["num_dice: Scalar attribute"] --> R["Controls number of dice"]
        S["max_dice_size: Scalar attribute"] --> T["Controls maximum die size"]
    end
```

Sources: [reasoning_gym/arithmetic/dice.py]()

The Dice task is implemented in [`DiceDataset`](reasoning_gym/arithmetic/dice.py:105-157), which extends `ProceduralDataset`. The task generates probability problems involving dice rolls using a dynamic programming approach.

Key components include:
- `compute_probability` function ([reasoning_gym/arithmetic/dice.py:13-41]()) - Uses dynamic programming to calculate the probability of rolling at least a target sum with given dice
- `generate_puzzle` function ([reasoning_gym/arithmetic/dice.py:44-87]()) - Creates puzzle configuration with dice of various sizes and a target sum

The configuration allows setting:
- Number of dice to roll
- Maximum number of sides on any die

The difficulty increases with more dice and larger die sizes, as the probability calculations become more complex.

### Example Question

```
I have these dice: 1d20, 1d17, 1d6, 1d4. What are the odds of rolling 30 or higher? (Assume that all dice are rolled at once, and that '1d6' represents one roll of a 6-sided dice.) Please respond with a reduced fraction representing the probability [ex., 1/60].
```

Answer: `143/8160` (or the appropriate reduced fraction)

Sources: [reasoning_gym/arithmetic/dice.py](), [tests/test_dice.py]()

## Curriculum Integration

All the tasks covered in this document implement curriculum learning through their respective curriculum classes, allowing for progressive difficulty adjustment.

```mermaid
flowchart LR
    subgraph "Curriculum Definition"
        A["BaseCurriculum"] --> B["Task-specific curriculum classes"]
        B --> C1["PrimeFactorizationCurriculum"]
        B --> C2["GCDCurriculum"]
        B --> C3["LCMCurriculum"]
        B --> C4["FractionSimplificationCurriculum"]
        B --> C5["LegCountingCurriculum"]
        B --> C6["DiceCurriculum"]
    end
    
    subgraph "Attributes Definition"
        D["ScalarAttributeDefinition"] --> E["Discrete value attributes"]
        F["RangeAttributeDefinition"] --> G["Min/max range attributes"]
    end
    
    subgraph "Usage"
        H["increment_attr_level(attr)"] --> I["Increase difficulty"]
        J["decrement_attr_level(attr)"] --> K["Decrease difficulty"]
        L["generate_configuration(base)"] --> M["Create config with current levels"]
    end
```

Sources: [reasoning_gym/arithmetic/prime_factorization.py](), [reasoning_gym/arithmetic/gcd.py](), [reasoning_gym/arithmetic/lcm.py](), [reasoning_gym/arithmetic/fraction_simplification.py](), [reasoning_gym/arithmetic/leg_counting.py](), [reasoning_gym/arithmetic/dice.py]()

Each task defines attributes that control difficulty:

| Task | Curriculum Attributes | Description |
|------|----------------------|-------------|
| Prime Factorization | `value` | Controls the range of numbers to factorize |
| GCD | `num_terms`, `value` | Controls number of integers and their values |
| LCM | `numbers`, `value` | Controls number of integers and their values |
| Fraction Simplification | `value`, `factor` | Controls numerator/denominator range and multiplication factors |
| Leg Counting | `num_animals`, `num_instances` | Controls number of animals and instances per animal |
| Dice | `num_dice`, `max_dice_size` | Controls number of dice and maximum die size |

These attributes allow for gradual difficulty progression, making the tasks suitable for training language models using curriculum learning approaches.

Sources: [reasoning_gym/arithmetic/prime_factorization.py:100-114](), [reasoning_gym/arithmetic/gcd.py:80-102](), [reasoning_gym/arithmetic/lcm.py:81-103](), [reasoning_gym/arithmetic/fraction_simplification.py:165-187](), [reasoning_gym/arithmetic/leg_counting.py:137-158](), [reasoning_gym/arithmetic/dice.py:159-178]()

---

# Page: Game Tasks

# Game Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reasoning_gym/games/__init__.py](reasoning_gym/games/__init__.py)
- [reasoning_gym/games/emoji_mystery.py](reasoning_gym/games/emoji_mystery.py)
- [reasoning_gym/games/mini_sudoku.py](reasoning_gym/games/mini_sudoku.py)
- [reasoning_gym/games/sudoku.py](reasoning_gym/games/sudoku.py)
- [tests/test_emoji_mystery.py](tests/test_emoji_mystery.py)
- [tests/test_mini_sudoku.py](tests/test_mini_sudoku.py)
- [tests/test_sudoku.py](tests/test_sudoku.py)

</details>



## Purpose and Scope

This document details the game-based reasoning tasks implemented in the Reasoning Gym framework. Game tasks are designed to test and train spatial, logical, and strategic reasoning capabilities. They represent the third most important domain component in the Reasoning Gym architecture, after algorithmic and arithmetic tasks.

For information about other task domains, see [Task Domains](#1.2).

Sources: [reasoning_gym/games/__init__.py:1-7]()

## Overview of Game Tasks

The Reasoning Gym implements a variety of game-based reasoning tasks that follow a consistent architecture pattern. Each game task consists of:

1. A configuration class that controls puzzle generation parameters
2. A dataset class that handles procedural generation of puzzle instances
3. A curriculum class that defines difficulty progression

Together, these components provide a framework for generating, solving, and evaluating performance on game-based reasoning problems.

```mermaid
classDiagram
    class ProceduralDataset {
        +config
        +seed
        +size
        +__getitem__(idx)
        +score_answer(answer, entry)
    }
    
    class BaseCurriculum {
        +_define_attributes()
        +increment_attr_level(attr)
        +decrement_attr_level(attr)
        +generate_configuration(base)
    }
    
    class SudokuConfig {
        +min_empty: int
        +max_empty: int
        +seed: Optional[int]
        +size: int
        +validate()
    }
    
    class SudokuDataset {
        +__getitem__(idx)
        +score_answer(answer, entry)
        -_generate_solved_board(rng)
        -_create_puzzle(solved_board, num_empty, rng)
        -_count_solutions(board, limit)
    }
    
    class SudokuCurriculum {
        +_define_attributes()
    }
    
    ProceduralDataset <|-- SudokuDataset
    BaseCurriculum <|-- SudokuCurriculum
    SudokuConfig --> SudokuDataset: configures
    SudokuCurriculum --> SudokuConfig: generates
    
    note for SudokuConfig "Controls difficulty parameters"
    note for SudokuDataset "Generates puzzle instances"
    note for SudokuCurriculum "Defines difficulty progression"
```

**Game Task Architecture Diagram**

Sources: [reasoning_gym/games/sudoku.py:14-283](), [reasoning_gym/games/mini_sudoku.py:14-264]()

## Available Game Tasks

The Reasoning Gym currently implements the following game-based reasoning tasks:

| Task Name | Description | Primary Reasoning Challenge |
|-----------|-------------|---------------------------|
| Sudoku | 9×9 grid puzzle with number placement rules | Constraint satisfaction |
| Mini Sudoku | 4×4 grid version of Sudoku | Constraint satisfaction |
| Emoji Mystery | Decode a message hidden in emoji with variation selectors | Cryptography, pattern recognition |
| N-Queens | Place N queens on a chessboard without threats | Constraint satisfaction |
| Maze | Navigate through a generated maze | Path finding |
| Futoshiki | Number placement with inequality constraints | Constraint satisfaction |
| Sokoban | Box-pushing puzzle game | Planning, spatial reasoning |
| Tower of Hanoi | Classic disk movement puzzle | Sequential reasoning |
| Rush Hour | Sliding block puzzle | Planning, spatial reasoning |
| Knight Swap | Chess piece movement puzzle | Planning, spatial reasoning |
| Boxnet | Connect boxes in a network | Graph theory, spatial reasoning |
| Countdown | Number game with arithmetic operations | Arithmetic reasoning |
| Puzzle24 | Arrange numbers to sum to 24 | Arithmetic reasoning |
| Mahjong Puzzle | Tile matching puzzle | Pattern recognition |
| Tsumego | Go game life and death problems | Strategic reasoning |

Sources: [reasoning_gym/games/__init__.py:9-71]()

## Game Task Implementation Architecture

The following diagram shows how game tasks are structured and integrated into the larger Reasoning Gym framework:

```mermaid
flowchart TD
    subgraph "GamesModule["reasoning_gym/games"]
        SudokuTask["Sudoku Task"]
        MiniSudokuTask["Mini Sudoku Task"]
        EmojiMysteryTask["Emoji Mystery Task"]
        OtherGameTasks["Other Game Tasks"]
    end
    
    subgraph "SudokuTask"
        SudokuConfig["SudokuConfig
        - min_empty
        - max_empty
        - seed
        - size"]
        
        SudokuDataset["SudokuDataset
        - __getitem__()
        - score_answer()
        - _generate_solved_board()
        - _create_puzzle()"]
        
        SudokuCurriculum["SudokuCurriculum
        - _define_attributes()"]
    end
    
    subgraph "Factory["reasoning_gym/factory"]
        ProceduralDataset["ProceduralDataset"]
        RegisterDataset["register_dataset()"]
    end
    
    subgraph "Coaching["reasoning_gym/coaching"]
        BaseCurriculum["BaseCurriculum"]
        RangeAttributeDefinition["RangeAttributeDefinition"]
    end
    
    ProceduralDataset --> SudokuDataset: extends
    BaseCurriculum --> SudokuCurriculum: extends
    SudokuConfig --> SudokuDataset: configures
    SudokuCurriculum --> SudokuConfig: generates
    RegisterDataset --> SudokuTask: registers
    RangeAttributeDefinition --> SudokuCurriculum: defines difficulty
```

**Game Task Integration Diagram**

Sources: [reasoning_gym/games/sudoku.py:14-283](), [reasoning_gym/games/mini_sudoku.py:14-264](), [reasoning_gym/games/__init__.py:9-71]()

## Key Game Tasks

### Sudoku and Mini Sudoku

Sudoku puzzles are implemented in two variants:
- Standard 9×9 Sudoku (`SudokuDataset`)
- Mini 4×4 Sudoku (`MiniSudokuDataset`)

Both follow the classic Sudoku rules where each row, column, and box must contain all allowed numbers exactly once.

#### Configuration Options

Both Sudoku variants are configured primarily by the number of empty cells, which controls puzzle difficulty:

| Configuration | Sudoku | Mini Sudoku |
|---------------|--------|-------------|
| Board Size | 9×9 | 4×4 |
| Valid Numbers | 1-9 | 1-4 |
| Default min_empty | 30 | 8 |
| Default max_empty | 50 | 12 |
| Theoretical max_empty | 64 | 12 |

#### Generation Process

The puzzle generation follows these steps:

1. Generate a fully solved valid board:
   - Fill diagonal boxes (which can be populated independently)
   - Solve the rest using backtracking

2. Create the puzzle by strategically removing numbers:
   - Remove a random cell and check if the puzzle still has a unique solution
   - Continue until the desired number of empty cells is reached

```mermaid
flowchart TD
    Start["Generate Puzzle"] --> GenerateSolved["Generate Solved Board"]
    GenerateSolved --> FillDiagonal["Fill Diagonal Boxes"]
    FillDiagonal --> SolveRest["Solve Rest Using Backtracking"]
    SolveRest --> CreatePuzzle["Create Puzzle"]
    CreatePuzzle --> RemoveCell["Remove Random Cell"]
    RemoveCell --> CheckUnique{"Has Unique Solution?"}
    CheckUnique -->|"Yes"| CountEmptyCells{"Reached Target\nEmpty Cells?"}
    CheckUnique -->|"No"| UndoRemoval["Restore Cell"]
    UndoRemoval --> RemoveCell
    CountEmptyCells -->|"No"| RemoveCell
    CountEmptyCells -->|"Yes"| Finish["Return Puzzle"]
```

**Sudoku Generation Process**

Sources: [reasoning_gym/games/sudoku.py:108-187](), [reasoning_gym/games/mini_sudoku.py:93-161]()

#### Scoring

Both Sudoku implementations use a similar scoring method:

1. If the answer matches the expected solution exactly, score 1.0
2. If the answer contains the correct numbers but in a different format:
   - Calculate the proportion of correct numbers
   - Apply a 0.9 multiplier as a penalty for non-standard format
3. If the answer is longer than expected, penalize proportionally to excess length

Sources: [reasoning_gym/games/sudoku.py:228-244](), [reasoning_gym/games/mini_sudoku.py:209-244]()

### Emoji Mystery

Emoji Mystery is a cryptographic puzzle where a message is encoded within an emoji using variation selectors.

#### How It Works

1. The puzzle encodes a text sentence into an emoji using Unicode variation selectors
2. The solver must decode the hidden message using the provided hint (decoding function)

#### Encoding/Decoding Mechanism

The encoding works by:
1. Converting the sentence to UTF-8 bytes
2. Mapping each byte to a Unicode variation selector (characters in ranges 0xFE00-0xFE0F and 0xE0100-0xE01EF)
3. Appending these variation selectors to a base emoji

```mermaid
flowchart LR
    subgraph "EncodingProcess"
        Text["Original Text"] --> UTF8["Convert to UTF-8 Bytes"]
        UTF8 --> MapToSelectors["Map Bytes to\nVariation Selectors"]
        MapToSelectors --> AppendToEmoji["Append to Base Emoji"]
        AppendToEmoji --> EncodedEmoji["Encoded Emoji"]
    end
    
    subgraph "DecodingProcess"
        EncodedEmoji --> ExtractSelectors["Extract Variation Selectors"]
        ExtractSelectors --> MapToBytes["Map Selectors to Bytes"]
        MapToBytes --> BytesToUTF8["Convert Bytes to UTF-8"]
        BytesToUTF8 --> DecodedText["Decoded Text"]
    end
```

**Emoji Mystery Encoding/Decoding Process**

Sources: [reasoning_gym/games/emoji_mystery.py:208-233]()

#### Configuration and Curriculum

The Emoji Mystery task is primarily configured by sentence length:

- `min_words_in_sentence`: Minimum words in the encoded sentence (default: 3)
- `max_words_in_sentence`: Maximum words in the encoded sentence (default: 35)

The curriculum increases difficulty by progressively using longer sentences, with levels defined at 5, 10, 20, 30, 40, and 50 words.

Sources: [reasoning_gym/games/emoji_mystery.py:159-172](), [reasoning_gym/games/emoji_mystery.py:251-264]()

## Curriculum Learning for Game Tasks

All game tasks implement curriculum learning through their respective curriculum classes. These define how difficulty increases as the learner progresses.

Example curriculum attribute definitions:

- **Sudoku**: Empty cells range from 20-30 at lowest difficulty to 50-60 at highest
- **Mini Sudoku**: Empty cells range from 4-6 at lowest difficulty to 10-12 at highest
- **Emoji Mystery**: Sentence length ranges from 5-10 words at lowest difficulty to 40-50 at highest

The curriculum allows for:
- Incrementing difficulty using `increment_attr_level()`
- Decrementing difficulty using `decrement_attr_level()`
- Generating configurations at specific difficulty levels

Sources: [reasoning_gym/games/sudoku.py:266-280](), [reasoning_gym/games/mini_sudoku.py:247-261](), [reasoning_gym/games/emoji_mystery.py:251-264]()

## Creating New Game Tasks

New game tasks can be added by following the same pattern:

1. Create a configuration class with parameters controlling task generation
2. Implement a dataset class extending `ProceduralDataset`
3. Implement a curriculum class extending `BaseCurriculum`
4. Register the dataset using `register_dataset()`

For more detailed information on implementing custom datasets, see [Custom Dataset Creation](#9.1).

---

# Page: Sudoku and Mini Sudoku

# Sudoku and Mini Sudoku

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reasoning_gym/games/__init__.py](reasoning_gym/games/__init__.py)
- [reasoning_gym/games/emoji_mystery.py](reasoning_gym/games/emoji_mystery.py)
- [reasoning_gym/games/mini_sudoku.py](reasoning_gym/games/mini_sudoku.py)
- [reasoning_gym/games/sudoku.py](reasoning_gym/games/sudoku.py)
- [tests/test_emoji_mystery.py](tests/test_emoji_mystery.py)
- [tests/test_mini_sudoku.py](tests/test_mini_sudoku.py)
- [tests/test_sudoku.py](tests/test_sudoku.py)

</details>



This page documents the Sudoku and Mini Sudoku puzzle generators in the Reasoning Gym framework. These components enable the procedural generation of standard 9×9 Sudoku puzzles and smaller 4×4 Mini Sudoku puzzles with configurable difficulty levels for reasoning task training.

## Overview

Sudoku is a classic logic-based number placement puzzle. The Reasoning Gym provides implementations for two variants:

1. **Standard Sudoku (9×9)**: The traditional puzzle with a 9×9 grid divided into nine 3×3 subgrids
2. **Mini Sudoku (4×4)**: A simplified variant with a 4×4 grid divided into four 2×2 subgrids

Both implementations follow the same core architecture pattern of the Reasoning Gym framework, with separate configuration, dataset generation, and curriculum classes.

```mermaid
classDiagram
    class ProceduralDataset {
      +config
      +seed
      +size
      +__getitem__(idx)
      +score_answer(answer, entry)
    }
    
    class BaseCurriculum {
      +_define_attributes()
      +increment_attr_level(attr)
      +decrement_attr_level(attr)
      +generate_configuration(base)
    }
    
    class SudokuConfig {
      +min_empty: int
      +max_empty: int
      +seed: Optional[int]
      +size: int
      +validate()
    }
    
    class SudokuDataset {
      +__getitem__(idx)
      +_generate_solved_board(rng)
      +_create_puzzle(solved_board, num_empty, rng)
      +_solve(board)
      +score_answer(answer, entry)
    }
    
    class SudokuCurriculum {
      +_define_attributes()
    }
    
    class MiniSudokuConfig {
      +min_empty: int
      +max_empty: int
      +seed: Optional[int]
      +size: int
      +validate()
    }
    
    class MiniSudokuDataset {
      +__getitem__(idx)
      +_generate_solved_board(rng)
      +_create_puzzle(solved_board, num_empty, rng)
      +_solve(board)
      +score_answer(answer, entry)
    }
    
    class MiniSudokuCurriculum {
      +_define_attributes()
    }
    
    ProceduralDataset <|-- SudokuDataset
    ProceduralDataset <|-- MiniSudokuDataset
    
    BaseCurriculum <|-- SudokuCurriculum
    BaseCurriculum <|-- MiniSudokuCurriculum
    
    SudokuConfig --> SudokuDataset : configures
    SudokuCurriculum --> SudokuConfig : generates
    
    MiniSudokuConfig --> MiniSudokuDataset : configures
    MiniSudokuCurriculum --> MiniSudokuConfig : generates
```

Sources: [reasoning_gym/games/sudoku.py](), [reasoning_gym/games/mini_sudoku.py]()

## Sudoku Implementation

The standard Sudoku implementation generates 9×9 puzzles following classic Sudoku rules:
- Each row must contain the numbers 1-9 without repetition
- Each column must contain the numbers 1-9 without repetition
- Each 3×3 subgrid must contain the numbers 1-9 without repetition

### Configuration

The `SudokuConfig` class controls puzzle generation parameters:

```python
@dataclass
class SudokuConfig:
    min_empty: int = 30  # Minimum number of empty cells
    max_empty: int = 50  # Maximum number of empty cells
    seed: Optional[int] = None
    size: int = 500  # Virtual dataset size
```

Key constraints:
- Valid puzzles require at least 17 clues (81-64=17) for a unique solution
- Empty cells range from 0 to 64
- The configuration validates that `min_empty` and `max_empty` are within valid bounds

Sources: [reasoning_gym/games/sudoku.py:14-31]()

### Puzzle Generation Process

The Sudoku puzzle generation follows a multi-step process to ensure valid, uniquely-solvable puzzles:

```mermaid
flowchart TD
    Start("Generate Puzzle") --> GenerateBoard["Generate Solved Board"]
    GenerateBoard --> FillDiagonal["Fill Diagonal 3x3 Blocks\n(Independent of each other)"]
    FillDiagonal --> SolveRest["Solve Remaining Cells\n(Backtracking)"]
    SolveRest --> CompleteSolution["Complete Valid Solution"]
    
    CompleteSolution --> CreatePuzzle["Create Puzzle by\nRemoving Cells"]
    CreatePuzzle --> ChooseEmpty["Choose Number of Empty Cells\n(min_empty to max_empty)"]
    ChooseEmpty --> RemoveRandomCells["Try Removing Random Cells"]
    RemoveRandomCells --> CheckUniqueness{"Check Solution\nUniqueness"}
    CheckUniqueness -- "Unique" --> Continue["Continue Removing"]
    CheckUniqueness -- "Not Unique" --> Restore["Restore Cell & Try Another"]
    Continue --> CheckDone{"Reached\nTarget Empty?"}
    Restore --> CheckDone
    CheckDone -- "Yes" --> FinalPuzzle["Final Puzzle"]
    CheckDone -- "No" --> RemoveRandomCells
    
    FinalPuzzle --> FormatOutput["Format Output with\nQuestion and Answer"]
    FormatOutput --> End("Return Puzzle Item")
```

Sources: [reasoning_gym/games/sudoku.py:108-192]()

### Key Generation Methods

The `SudokuDataset` class implements several methods for puzzle generation:

1. `_generate_solved_board`: Creates a complete, valid Sudoku solution
   - Begins by filling diagonal 3×3 blocks (which can be filled independently)
   - Uses backtracking to fill the remaining cells

2. `_create_puzzle`: Derives a puzzle from a complete solution
   - Removes cells randomly while ensuring the solution remains unique
   - Uses `_count_solutions` to verify uniqueness

3. `_solve` and `_is_valid`: Helper methods for solving and validating boards

Sources: [reasoning_gym/games/sudoku.py:53-106](), [reasoning_gym/games/sudoku.py:126-186]()

### Dataset Item Format

Each generated item includes:

```python
{
    "question": "Solve this Sudoku puzzle:\n<puzzle representation>\n...",
    "answer": "<solution representation>",
    "metadata": {
        "source_dataset": "sudoku",
        "source_index": idx,
        "puzzle": puzzle,  # 2D array with 0 for empty cells
        "solution": solved_board,  # 2D array with complete solution
        "num_empty": num_empty,
        "difficulty": {
            "empty": (min_empty, max_empty),
        },
    },
}
```

Sources: [reasoning_gym/games/sudoku.py:193-226]()

### Answer Scoring

The `score_answer` method evaluates model responses with the following approach:

1. Exact match scoring (1.0): If the answer exactly matches the expected solution format
2. Partial scoring (0.0-0.9): Based on the number of correctly placed digits
3. Length penalty: Applied if the answer is longer than the expected solution

Sources: [reasoning_gym/games/sudoku.py:228-244]()

### Curriculum

The `SudokuCurriculum` defines difficulty progression through the number of empty cells:

```python
self._define_attributes(
    RangeAttributeDefinition(
        name="empty",
        levels=[20, 30, 40, 50, 60],
        description="Number of empty cells in the puzzle",
        lower_field_name="min_empty",
        upper_field_name="max_empty",
        ensure_interval=True,
    )
)
```

This creates five difficulty levels, from easier puzzles with 20-30 empty cells to more challenging ones with 50-60 empty cells.

Sources: [reasoning_gym/games/sudoku.py:266-280]()

## Mini Sudoku Implementation

The Mini Sudoku implementation generates 4×4 puzzles following similar rules to standard Sudoku, but with numbers 1-4:
- Each row must contain the numbers 1-4 without repetition
- Each column must contain the numbers 1-4 without repetition
- Each 2×2 subgrid must contain the numbers 1-4 without repetition

### Configuration

The `MiniSudokuConfig` class controls puzzle generation parameters:

```python
@dataclass
class MiniSudokuConfig:
    min_empty: int = 8  # Minimum number of empty cells
    max_empty: int = 12  # Maximum number of empty cells
    seed: Optional[int] = None
    size: int = 500  # Virtual dataset size
```

Key constraints:
- More than 12 empty cells is incompatible with a unique solution
- Empty cells range from 0 to 12
- The configuration validates that `min_empty` and `max_empty` are within valid bounds

Sources: [reasoning_gym/games/mini_sudoku.py:14-30]()

### Puzzle Generation Process

The Mini Sudoku generation follows the same algorithm as standard Sudoku, with adjustments for the smaller board size:

```mermaid
flowchart TD
    Start("Generate Mini Puzzle") --> GenerateBoard["Generate Solved Board"]
    GenerateBoard --> FillDiagonal["Fill Diagonal 2x2 Blocks\n(Independent of each other)"]
    FillDiagonal --> SolveRest["Solve Remaining Cells\n(Backtracking)"]
    SolveRest --> CompleteSolution["Complete Valid Solution"]
    
    CompleteSolution --> CreatePuzzle["Create Puzzle by\nRemoving Cells"]
    CreatePuzzle --> ChooseEmpty["Choose Number of Empty Cells\n(min_empty to max_empty)"]
    ChooseEmpty --> RemoveRandomCells["Try Removing Random Cells"]
    RemoveRandomCells --> CheckUniqueness{"Check Solution\nUniqueness"}
    CheckUniqueness -- "Unique" --> Continue["Continue Removing"]
    CheckUniqueness -- "Not Unique" --> Restore["Restore Cell & Try Another"]
    Continue --> CheckDone{"Reached\nTarget Empty?"}
    Restore --> CheckDone
    CheckDone -- "Yes" --> FinalPuzzle["Final Puzzle"]
    CheckDone -- "No" --> RemoveRandomCells
    
    FinalPuzzle --> FormatOutput["Format Output with\nQuestion and Answer"]
    FormatOutput --> End("Return Puzzle Item")
```

Sources: [reasoning_gym/games/mini_sudoku.py:93-162]()

### Dataset Item Format

Each generated item includes:

```python
{
    "question": "In 4x4 Mini Sudoku:\n- Each row must contain...\nSolve this 4x4 Mini Sudoku puzzle:\n<puzzle representation>\n...",
    "answer": "<solution representation>",
    "metadata": {
        "source_dataset": "mini_sudoku",
        "source_index": idx,
        "puzzle": puzzle,  # 2D array with 0 for empty cells
        "solution": solved_board,  # 2D array with complete solution
        "num_empty": num_empty,
        "difficulty": {
            "empty": (min_empty, max_empty),
        },
    },
}
```

The Mini Sudoku question includes more explicit instructions about the puzzle rules.

Sources: [reasoning_gym/games/mini_sudoku.py:167-207]()

### Curriculum

The `MiniSudokuCurriculum` defines difficulty progression through the number of empty cells:

```python
self._define_attributes(
    RangeAttributeDefinition(
        name="empty",
        levels=[4, 6, 8, 10, 12],
        description="Number of empty cells in the puzzle",
        lower_field_name="min_empty",
        upper_field_name="max_empty",
        ensure_interval=True,
    )
)
```

This creates five difficulty levels, from easier puzzles with 4-6 empty cells to more challenging ones with 10-12 empty cells.

Sources: [reasoning_gym/games/mini_sudoku.py:247-261]()

## Comparison of Sudoku and Mini Sudoku

The following table highlights key differences between the two Sudoku implementations:

| Feature | Standard Sudoku | Mini Sudoku |
|---------|----------------|-------------|
| Board size | 9×9 | 4×4 |
| Subgrid size | 3×3 | 2×2 |
| Valid numbers | 1-9 | 1-4 |
| Min clues for uniqueness | 17 (64 max empty) | 4 (12 max empty) |
| Default difficulty (empty cells) | 30-50 | 8-12 |
| Curriculum levels | [20, 30, 40, 50, 60] | [4, 6, 8, 10, 12] |
| Computational complexity | Higher | Lower |

Sources: [reasoning_gym/games/sudoku.py](), [reasoning_gym/games/mini_sudoku.py]()

## Integration with Reasoning Gym

Both Sudoku implementations are registered with the Reasoning Gym factory system:

```python
register_dataset(DATASET_NAME, SudokuDataset, SudokuConfig, SudokuCurriculum)
register_dataset(DATASET_NAME, MiniSudokuDataset, MiniSudokuConfig, MiniSudokuCurriculum)
```

This allows them to be instantiated through the factory interface:

```python
from reasoning_gym.factory import create_dataset

# Create a standard Sudoku dataset
sudoku_dataset = create_dataset("sudoku", min_empty=40, max_empty=50)

# Create a Mini Sudoku dataset
mini_sudoku_dataset = create_dataset("mini_sudoku", min_empty=6, max_empty=10)
```

Sources: [reasoning_gym/games/sudoku.py:283](), [reasoning_gym/games/mini_sudoku.py:264]()

## Algorithm Complexity Considerations

The generation algorithm complexity differs between the implementations:

1. **Standard Sudoku (9×9)**:
   - Higher computational demands, especially for puzzles with many empty cells
   - Solution uniqueness checking becomes more expensive with more empty cells
   - The `_get_min_possibilities_cell` optimization helps reduce the search space

2. **Mini Sudoku (4×4)**:
   - Much lower computational demands due to smaller search space
   - Faster puzzle generation at all difficulty levels
   - Simpler implementation without some of the optimizations needed for full Sudoku

Sources: [reasoning_gym/games/sudoku.py:126-150](), [reasoning_gym/games/mini_sudoku.py:70-140]()

## Example Puzzle Output

### Standard Sudoku Example

```
5 3 _ _ 7 _ _ _ _
6 _ _ 1 9 5 _ _ _
_ 9 8 _ _ _ _ 6 _
8 _ _ _ 6 _ _ _ 3
4 _ _ 8 _ 3 _ _ 1
7 _ _ _ 2 _ _ _ 6
_ 6 _ _ _ _ 2 8 _
_ _ _ 4 1 9 _ _ 5
_ _ _ _ 8 _ _ 7 9
```

### Mini Sudoku Example

```
_ _ 3 _
_ _ _ 2
_ 3 _ _
4 _ _ _
```

Sources: [reasoning_gym/games/sudoku.py:190-192](), [reasoning_gym/games/mini_sudoku.py:163-165]()

---

# Page: Other Game Tasks

# Other Game Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reasoning_gym/algorithmic/letter_counting.py](reasoning_gym/algorithmic/letter_counting.py)
- [reasoning_gym/algorithmic/word_sorting.py](reasoning_gym/algorithmic/word_sorting.py)
- [reasoning_gym/arithmetic/count_bits.py](reasoning_gym/arithmetic/count_bits.py)
- [reasoning_gym/games/__init__.py](reasoning_gym/games/__init__.py)
- [reasoning_gym/games/emoji_mystery.py](reasoning_gym/games/emoji_mystery.py)
- [reasoning_gym/games/mahjong.py](reasoning_gym/games/mahjong.py)
- [reasoning_gym/games/maze.py](reasoning_gym/games/maze.py)
- [reasoning_gym/games/mini_sudoku.py](reasoning_gym/games/mini_sudoku.py)
- [reasoning_gym/games/n_queens.py](reasoning_gym/games/n_queens.py)
- [reasoning_gym/games/sudoku.py](reasoning_gym/games/sudoku.py)
- [reasoning_gym/graphs/__init__.py](reasoning_gym/graphs/__init__.py)
- [reasoning_gym/graphs/course_schedule.py](reasoning_gym/graphs/course_schedule.py)
- [reasoning_gym/graphs/largest_island.py](reasoning_gym/graphs/largest_island.py)
- [reasoning_gym/graphs/shortest_path.py](reasoning_gym/graphs/shortest_path.py)
- [tests/test_count_bits.py](tests/test_count_bits.py)
- [tests/test_course_schedule.py](tests/test_course_schedule.py)
- [tests/test_emoji_mystery.py](tests/test_emoji_mystery.py)
- [tests/test_largest_island.py](tests/test_largest_island.py)
- [tests/test_letter_counting.py](tests/test_letter_counting.py)
- [tests/test_mahjong_puzzle.py](tests/test_mahjong_puzzle.py)
- [tests/test_maze.py](tests/test_maze.py)
- [tests/test_mini_sudoku.py](tests/test_mini_sudoku.py)
- [tests/test_n_queens.py](tests/test_n_queens.py)
- [tests/test_shortest_path.py](tests/test_shortest_path.py)
- [tests/test_sudoku.py](tests/test_sudoku.py)
- [tests/test_word_sorting.py](tests/test_word_sorting.py)

</details>



This page documents game tasks in the Reasoning Gym repository beyond Sudoku and Mini Sudoku, which are covered in [Sudoku and Mini Sudoku](#4.1). These additional game tasks include N-Queens, Maze, Emoji Mystery, and several other puzzles that exercise different reasoning capabilities.

## Game Task Architecture

All game tasks in the Reasoning Gym follow a consistent implementation pattern with three primary components:

```mermaid
classDiagram
    class ProceduralDataset {
        +config
        +seed
        +size
        +__getitem__(idx)
        +score_answer(answer, entry)
    }
    
    class BaseCurriculum {
        +_define_attributes()
        +increment_attr_level(attr)
        +decrement_attr_level(attr)
        +generate_configuration(base)
    }
    
    GameDataset --|> ProceduralDataset
    GameConfig --> GameDataset : "configures"
    GameCurriculum --|> BaseCurriculum
    GameCurriculum --> GameConfig : "generates"
    
    note for GameDataset "Game-specific dataset implementations"
    note for GameConfig "Game-specific configuration classes"
    note for GameCurriculum "Game-specific curriculum classes"
```

Sources: [reasoning_gym/games/__init__.py:1-71]()

## N-Queens

The N-Queens puzzle requires placing N queens on an N×N chess board such that no two queens attack each other (i.e., no two queens share the same row, column, or diagonal).

### Implementation

```mermaid
classDiagram
    class NQueensConfig {
        +n: int
        +min_remove: int
        +max_remove: int
        +size: int
        +seed: Optional[int]
        +validate()
    }
    
    class NQueensDataset {
        +_solutions: list
        +__getitem__(idx)
        +_get_all_solutions(n)
        +_create_puzzle(solved_board, num_removed, rng)
        +score_answer(answer, entry)
    }
    
    class NQueensCurriculum {
        +__init__()
        +_define_attributes()
    }
    
    NQueensConfig --> NQueensDataset : "configures"
    NQueensCurriculum --> NQueensConfig : "generates configurations"
```

The N-Queens implementation follows these key steps:

1. **Solution Generation**: Uses backtracking to find all valid solutions for a given board size
2. **Puzzle Creation**: Creates puzzles by removing queens from complete solutions
3. **Validation**: Ensures generated puzzles have at least one valid solution

### Configuration Options

| Parameter | Description | Default |
|-----------|-------------|---------|
| `n` | Board size (N×N) | 8 |
| `min_remove` | Minimum queens to remove | 1 |
| `max_remove` | Maximum queens to remove | 7 |
| `size` | Virtual dataset size | 500 |
| `seed` | Random seed | None |

### Curriculum

The difficulty progression is controlled by two primary attributes:

- **Board Size**: Increasing the board size from 4×4 to 12×12
- **Queens Removed**: Increasing the number of queens that need to be placed

Sources: [reasoning_gym/games/n_queens.py:1-186](), [tests/test_n_queens.py:1-174]()

## Maze

The Maze task challenges models to find the shortest path from a start point to a goal point in a randomly generated grid.

### Implementation

```mermaid
classDiagram
    class MazeConfig {
        +min_dist: int
        +max_dist: int
        +min_grid_size: int
        +max_grid_size: int
        +seed: Optional[int]
        +size: int
        +validate()
    }
    
    class MazeDataset {
        +prob_path: float
        +num_retries: int
        +__getitem__(idx)
        +_generate_random_maze(rng, size)
        +_bfs_shortest_path(grid, start_r, start_c, goal_r, goal_c)
    }
    
    class MazeCurriculum {
        +__init__()
        +_define_attributes()
    }
    
    MazeConfig --> MazeDataset : "configures"
    MazeCurriculum --> MazeConfig : "generates configurations"
```

The maze generation process:

1. **Grid Creation**: Generates a square grid with random walls and paths
2. **Start/Goal Placement**: Places start and goal markers on path cells
3. **Path Verification**: Uses BFS to verify a valid path exists with the desired distance
4. **Question Generation**: Formats the maze as a text-based grid and asks for the shortest path length

### Configuration Options

| Parameter | Description | Default |
|-----------|-------------|---------|
| `min_dist` | Minimum path distance | 5 |
| `max_dist` | Maximum path distance | 10 |
| `min_grid_size` | Minimum grid dimension | 5 |
| `max_grid_size` | Maximum grid dimension | 10 |
| `size` | Virtual dataset size | 50 |
| `seed` | Random seed | None |

### Curriculum

The difficulty progression is controlled by:

- **Distance**: Increasing the path length requirement (5 → 10 → 15 → 20)
- **Grid Size**: Increasing the maze dimensions (10×10 → 25×25 → 50×50 → 100×100)

Sources: [reasoning_gym/games/maze.py:1-222](), [tests/test_maze.py:1-153]()

## Emoji Mystery

The Emoji Mystery task tests understanding of encoding algorithms. A sentence is encoded within an emoji using Unicode variation selectors, and the model must decode it.

### Implementation

```mermaid
classDiagram
    class EmojiMysteryConfig {
        +size: int
        +seed: Optional[int]
        +min_words_in_sentence: int
        +max_words_in_sentence: int
        +validate()
    }
    
    class EmojiMysteryDataset {
        +emojis: list
        +sentences: list
        +__getitem__(idx)
        +encode(sentence, base)
        +decode(encoded_sentence)
        +variance_selector_to_byte(variation_selector)
        +byte_to_variance_selector(byte)
    }
    
    class EmojiMysteryCurriculum {
        +__init__()
        +_define_attributes()
    }
    
    EmojiMysteryConfig --> EmojiMysteryDataset : "configures"
    EmojiMysteryCurriculum --> EmojiMysteryConfig : "generates configurations"
```

The encoding/decoding process:

```mermaid
flowchart LR
    subgraph Encoding
        Sentence["Plain Text\nSentence"] --> UTF8["UTF-8 Encoding"]
        UTF8 --> Bytes["Byte Array"]
        Bytes --> VS["Variation\nSelectors"]
        BaseEmoji["Base Emoji"] --> Combined
        VS --> Combined["Encoded Message\n(Emoji + VS)"]
    end
    
    subgraph Decoding
        Combined2["Encoded Message\n(Emoji + VS)"] --> ExtractVS["Extract\nVariation Selectors"]
        ExtractVS --> VSBytes["Convert VS\nto Bytes"]
        VSBytes --> UTF8Decode["UTF-8 Decode"]
        UTF8Decode --> PlainText["Original\nSentence"]
    end
```

### Configuration Options

| Parameter | Description | Default |
|-----------|-------------|---------|
| `min_words_in_sentence` | Minimum words in the sentence | 3 |
| `max_words_in_sentence` | Maximum words in the sentence | 35 |
| `size` | Virtual dataset size | 1000 |
| `seed` | Random seed | None |

### Curriculum

The difficulty is primarily controlled by increasing the sentence length, with levels ranging from 5 to 50 words.

Sources: [reasoning_gym/games/emoji_mystery.py:1-268](), [tests/test_emoji_mystery.py:1-138]()

## Mahjong Puzzle

The Mahjong Puzzle task tests understanding of simplified Mahjong game rules. The model must determine the correct action (Peng, Chi, or Pass) based on current cards and new additions.

### Implementation

```mermaid
classDiagram
    class MahjongPuzzleConfig {
        +min_num_rounds: int
        +max_num_rounds: int
        +size: int
        +seed: Optional[int]
        +validate()
    }
    
    class MahjongPuzzleDataset {
        +vocabulary: list
        +k: int
        +__getitem__(idx)
        +_get_initial_string(rng)
        +_check_peng(cards, new_card)
        +_check_chi(cards, new_card)
        +_simulate_game(rng, cards, num_rounds)
    }
    
    class MahjongPuzzleCurriculum {
        +__init__()
        +_define_attributes()
    }
    
    MahjongPuzzleConfig --> MahjongPuzzleDataset : "configures"
    MahjongPuzzleCurriculum --> MahjongPuzzleConfig : "generates configurations"
```

The task involves:

1. Starting with 13 initial cards
2. Each round adding a new card and removing one
3. Determining if the added card creates:
   - **Peng**: Three identical cards
   - **Chi**: Three consecutive cards (e.g., ABC)
   - **Pass**: Neither Peng nor Chi possible

### Configuration Options

| Parameter | Description | Default |
|-----------|-------------|---------|
| `min_num_rounds` | Minimum number of game rounds | 10 |
| `max_num_rounds` | Maximum number of game rounds | 50 |
| `size` | Virtual dataset size | 500 |
| `seed` | Random seed | None |

### Curriculum

Difficulty increases by raising the number of rounds that need to be simulated, with levels at 10, 50, 100, and 500 rounds.

Sources: [reasoning_gym/games/mahjong.py:1-153](), [tests/test_mahjong_puzzle.py:1-119]()

## Other Game Tasks

Beyond the tasks detailed above, the Reasoning Gym includes several other game tasks, each with its own implementation of the standard Dataset-Config-Curriculum pattern:

| Task | Description |
|------|-------------|
| Boxnet | Connect boxes in a grid following specific rules |
| Countdown | Reach a target number using arithmetic operations |
| Futoshiki | Fill a grid with numbers following inequality constraints |
| Knight Swap | Exchange knight positions using valid chess knight moves |
| Puzzle24 | Solve the 24 Game using arithmetic operations |
| Rush Hour | Slide cars to create a path for one car to exit |
| Sokoban | Push boxes to designated locations in a warehouse |
| Tower of Hanoi | Move disks between pegs following size constraints |
| Tsumego | Go game life-and-death problems |

Sources: [reasoning_gym/games/__init__.py:1-71]()

## Dataset Generation and Evaluation

Game tasks follow a consistent pattern for generation and evaluation:

```mermaid
flowchart LR
    subgraph Generation
        Config["GameConfig"] --> Dataset["GameDataset"]
        Dataset --> Item["__getitem__(idx)"]
        Item --> Question["Question"]
        Item --> Answer["Oracle Answer"]
    end
    
    subgraph Evaluation
        ModelAnswer["Model Answer"] --> Scoring["score_answer()"]
        Answer --> Scoring
        Scoring --> Score["Reward Score"]
    end
```

Key implementation points across all game tasks:

1. **Deterministic Generation**: Each task uses the provided seed value plus the index to ensure deterministic but varied puzzle generation.

2. **Validation Logic**: Configuration parameters are validated to ensure they can produce valid puzzles.

3. **Scoring Functions**: Each task implements specialized scoring logic that handles partially correct answers.

4. **Curriculum Attributes**: Difficulty progression is defined through attributes that control specific aspects of the puzzle complexity.

Sources: [reasoning_gym/games/mini_sudoku.py:1-265](), [reasoning_gym/games/sudoku.py:1-284](), [reasoning_gym/games/maze.py:1-222](), [reasoning_gym/games/n_queens.py:1-186]()

---

# Page: Graph and Relationship Tasks

# Graph and Relationship Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reasoning_gym/arithmetic/count_bits.py](reasoning_gym/arithmetic/count_bits.py)
- [reasoning_gym/arithmetic/fraction_simplification.py](reasoning_gym/arithmetic/fraction_simplification.py)
- [reasoning_gym/arithmetic/gcd.py](reasoning_gym/arithmetic/gcd.py)
- [reasoning_gym/arithmetic/lcm.py](reasoning_gym/arithmetic/lcm.py)
- [reasoning_gym/games/mahjong.py](reasoning_gym/games/mahjong.py)
- [reasoning_gym/games/n_queens.py](reasoning_gym/games/n_queens.py)
- [reasoning_gym/graphs/__init__.py](reasoning_gym/graphs/__init__.py)
- [reasoning_gym/graphs/course_schedule.py](reasoning_gym/graphs/course_schedule.py)
- [reasoning_gym/graphs/family_relationships.py](reasoning_gym/graphs/family_relationships.py)
- [reasoning_gym/graphs/largest_island.py](reasoning_gym/graphs/largest_island.py)
- [reasoning_gym/graphs/shortest_path.py](reasoning_gym/graphs/shortest_path.py)
- [tests/test_count_bits.py](tests/test_count_bits.py)
- [tests/test_course_schedule.py](tests/test_course_schedule.py)
- [tests/test_family_relationships.py](tests/test_family_relationships.py)
- [tests/test_fraction_simplification.py](tests/test_fraction_simplification.py)
- [tests/test_gcd.py](tests/test_gcd.py)
- [tests/test_largest_island.py](tests/test_largest_island.py)
- [tests/test_lcm.py](tests/test_lcm.py)
- [tests/test_mahjong_puzzle.py](tests/test_mahjong_puzzle.py)
- [tests/test_n_queens.py](tests/test_n_queens.py)
- [tests/test_shortest_path.py](tests/test_shortest_path.py)

</details>



This page documents the graph and relationship tasks in Reasoning Gym, which test an AI model's ability to reason about relationships between entities and solve graph-based problems. These tasks involve fundamental graph algorithms, relational reasoning, and spatial connectivity challenges.

## Overview

The Graph and Relationship Tasks module includes several datasets that test different aspects of graph reasoning:

1. **Family Relationships** - Reasoning about relationships in family trees
2. **Largest Island** - Finding the largest connected group in a grid
3. **Shortest Path** - Finding optimal paths through a grid with obstacles
4. **Course Schedule** - Topological sorting to determine course completion feasibility

These tasks are implemented following the standard Reasoning Gym architecture with configuration classes, dataset generators, and curriculum components.

```mermaid
classDiagram
    class ProceduralDataset {
        +config
        +seed
        +size
        +__getitem__(idx)
        +score_answer(answer, entry)
    }
    
    class BaseCurriculum {
        +_define_attributes()
        +increment_attr_level(attr)
        +decrement_attr_level(attr)
        +generate_configuration(base)
    }
    
    ProceduralDataset <|-- FamilyRelationshipsDataset
    ProceduralDataset <|-- LargestIslandDataset
    ProceduralDataset <|-- ShortestPathDataset
    ProceduralDataset <|-- CourseScheduleDataset
    
    BaseCurriculum <|-- FamilyRelationshipsCurriculum
    BaseCurriculum <|-- LargestIslandCurriculum
    BaseCurriculum <|-- ShortestPathCurriculum
    BaseCurriculum <|-- CourseScheduleCurriculum
    
    FamilyRelationshipsConfig *-- FamilyRelationshipsDataset
    LargestIslandConfig *-- LargestIslandDataset
    ShortestPathConfig *-- ShortestPathDataset
    CourseScheduleConfig *-- CourseScheduleDataset
    
    FamilyRelationshipsCurriculum --> FamilyRelationshipsConfig : generates
    LargestIslandCurriculum --> LargestIslandConfig : generates
    ShortestPathCurriculum --> ShortestPathConfig : generates
    CourseScheduleCurriculum --> CourseScheduleConfig : generates
```

Sources: [reasoning_gym/graphs/\_\_init\_\_.py:1-24](), [reasoning_gym/graphs/family_relationships.py:7-393](), [reasoning_gym/graphs/largest_island.py:12-195](), [reasoning_gym/graphs/shortest_path.py:8-199](), [reasoning_gym/graphs/course_schedule.py:8-188]()

## Family Relationships Task

The Family Relationships task tests reasoning about kinship and family tree relationships. It generates a family tree with members of different genders and creates questions asking about the relationship between any two family members.

### Task Structure

```mermaid
graph TD
    subgraph "Person Class Structure"
        Person["Person"] --> Name["name: str"]
        Person --> Gender["gender: Gender"]
        Person --> ID["id: int"]
        Person --> Spouse["spouse: Optional[Person]"]
        Person --> Parents["parents: list[Person]"]
        Person --> Children["children: list[Person]"]
    end
    
    subgraph "Relationships"
        RelEnum["Relationship Enum"]
        RelEnum --> M["MOTHER/FATHER"]
        RelEnum --> C["DAUGHTER/SON"]
        RelEnum --> S["SISTER/BROTHER"]
        RelEnum --> SP["WIFE/HUSBAND"]
        RelEnum --> G["GRANDMOTHER/GRANDFATHER"]
        RelEnum --> A["AUNT/UNCLE"]
        RelEnum --> N["NIECE/NEPHEW"]
        RelEnum --> I["MOTHER_IN_LAW/FATHER_IN_LAW"]
    end
    
    subgraph "Task Generation"
        FG["_generate_family()"]
        GR["_get_relationship_question()"]
        GS["_generate_story()"]
        
        FG --> |"builds family tree"| GR
        GR --> |"selects people and relationship"| GS
        GS --> |"creates narrative"| Q["Question"]
    end
```

### Example

A typical family relationships problem looks like:

```
John is married to Mary. They have children called James and Susan. Susan is married to Robert. They have a child called Emily.

What is John to Emily?
```

The expected answer would be "grandfather".

### Configuration

The `FamilyRelationshipsConfig` class allows customizing:
- Family size range (min/max number of family members)
- Name pools for male and female members
- Random seed and dataset size

### Curriculum

The family relationships curriculum allows gradual difficulty progression by increasing family size, which directly affects the complexity of the relationships that can be generated.

Sources: [reasoning_gym/graphs/family_relationships.py:13-393](), [tests/test_family_relationships.py:1-133]()

## Largest Island Task

The Largest Island task requires finding the size of the largest connected island in a grid. This is based on a common graph theory problem where connected components need to be identified and measured.

### Task Structure

```mermaid
graph TD
    subgraph "Grid Generation"
        CG["_create_grid()"] --> |"generates"| Grid["Binary Grid (0s and 1s)"]
        Grid --> |"analyzed by"| GLI["_get_largest_island()"]
        GLI --> |"uses BFS to find"| Size["Largest Island Size"]
    end
    
    subgraph "BFS Algorithm"
        Start["Starting Cell (1)"] --> |"visit"| Queue["BFS Queue"]
        Queue --> |"explore neighbors"| Counter["Area Counter"]
        Queue --> |"add unvisited neighbors"| Queue
        Counter --> Size
    end
```

### Example

A typical largest island problem presents a grid like:

```
1 1 0 0 0
1 1 0 0 0
0 0 0 1 1
0 0 0 1 1
```

Where 1 represents land and 0 represents water. The largest island in this example has size 4 (the 2×2 island in the bottom right).

### Configuration

The `LargestIslandConfig` class allows customizing:
- Grid dimensions (rows and columns)
- Number of islands to generate
- Size range for islands

### Curriculum

The curriculum for largest island tasks progressively increases:
- Grid size (rows and columns)
- Number of islands
- Island size complexity

Sources: [reasoning_gym/graphs/largest_island.py:1-195](), [tests/test_largest_island.py:1-173]()

## Shortest Path Task

The Shortest Path task involves finding the shortest path between start and end points in a grid with obstacles, testing path finding algorithms understanding.

### Task Structure

```mermaid
graph TD
    subgraph "Grid Components"
        S["Start Point (*)"]
        E["End Point (#)"]
        O["Open Cell (O)"]
        B["Blocked Cell (X)"]
    end
    
    subgraph "Path Finding"
        BFS["BFS Algorithm"] --> |"explores"| Dirs["Four Directions (up, down, left, right)"]
        BFS --> |"builds"| Path["Path as Direction Sequence"]
        BFS --> |"detects"| Infeasible["Infeasible (No Path)"]
    end
    
    S --> |"begin from"| BFS
    E --> |"goal is"| BFS
    O --> |"allowed to traverse"| BFS
    B --> |"blocked from traversing"| BFS
```

### Example

A shortest path problem presents a grid like:

```
X X X X X
X * O O X
X O X O X
X X X O #
```

Where * is the start, # is the destination, O are open cells, and X are obstacles. The shortest path in this example would be: "right right down down right".

### Configuration

The `ShortestPathConfig` class allows customizing:
- Grid dimensions (rows and columns)
- Probability of blocked cells
- Random seed and dataset size

### Curriculum

The curriculum for shortest path tasks progressively increases grid size, making path finding more complex.

Sources: [reasoning_gym/graphs/shortest_path.py:1-199](), [tests/test_shortest_path.py:1-207]()

## Course Schedule Task

The Course Schedule task involves determining whether a student can complete all courses given prerequisite relationships. This tests understanding of directed graphs and topological sorting.

### Task Structure

```mermaid
graph TD
    subgraph "Course Prerequisite Generation"
        CG["_create_prerequisites()"] --> |"solvable=True"| DAG["Directed Acyclic Graph"]
        CG --> |"solvable=False"| CGraph["Graph with Cycle"]
    end
    
    subgraph "Topological Sort"
        TS["topological_sort()"] --> |"no cycles"| TSolv["Solvable (True)"]
        TS --> |"contains cycle"| TUnsol["Unsolvable (False)"]
    end
    
    DAG --> |"analyzed by"| TS
    CGraph --> |"analyzed by"| TS
```

### Example

A course schedule problem presents prerequisites like:

```
There are a total of 4 courses you have to take, labeled from 0 to 3.

You are given the following list of prerequisites, where prerequisites[i] = (a_i, b_i) indicates that you must first take course b_i if you want to take course a_i:
[[1, 0], [2, 1], [3, 2]]

Return True if you can finish all courses considering the prerequisites, or False otherwise.
```

In this example, the answer would be "True" because there's a valid order: 0→1→2→3.

### Configuration

The `CourseScheduleConfig` class allows customizing:
- Number of courses
- Number of prerequisites per course
- Cycle length (for unsolvable instances)
- Probability of generating a solvable schedule

### Curriculum

The curriculum for course schedule tasks progressively increases:
- Number of courses
- Number of prerequisites per course
- Cycle complexity

Sources: [reasoning_gym/graphs/course_schedule.py:1-188](), [tests/test_course_schedule.py:1-156]()

## Common Implementation Patterns

The graph and relationship tasks share several common implementation patterns:

1. **Grid Representation** - Both Largest Island and Shortest Path use 2D grids
2. **Graph Traversal** - All tasks use BFS/DFS algorithms for exploration
3. **Connectivity Analysis** - Finding connected components, paths, or cycles
4. **Progressive Difficulty** - Using curriculum to increase complexity

### Task Generation Flow

```mermaid
flowchart LR
    Config["Task Configuration"] --> Factory["Task Factory"]
    Factory --> Dataset["Graph Task Dataset"]
    
    Dataset --> |"idx"| Generator["Task Generator"]
    Generator --> |"seed+idx"| RNG["Random Number Generator"]
    RNG --> |"controls"| Problem["Problem Generation"]
    
    Problem --> Question["Question Text"]
    Problem --> Answer["Oracle Answer"]
    Problem --> Metadata["Metadata"]
    
    Question --> Item["Dataset Item"]
    Answer --> Item
    Metadata --> Item
```

Sources: [reasoning_gym/graphs/\_\_init\_\_.py:1-24](), [reasoning_gym/graphs/family_relationships.py:177-216](), [reasoning_gym/graphs/largest_island.py:128-155](), [reasoning_gym/graphs/shortest_path.py:149-173](), [reasoning_gym/graphs/course_schedule.py:116-149]()

## Using Graph Tasks

### Basic Usage

To create and use a graph task:

```python
from reasoning_gym import create_dataset

# Create a family relationships dataset
family_task = create_dataset("family_relationships", seed=42)

# Get a problem
problem = family_task[0]
print(problem["question"])

# Score an answer
score = family_task.score_answer("grandfather", problem)
```

### Custom Configuration

You can customize task parameters:

```python
from reasoning_gym import create_dataset

# Create a largest island task with custom grid size
island_task = create_dataset(
    "largest_island", 
    min_rows=15, 
    max_rows=20, 
    min_cols=15, 
    max_cols=20,
    seed=42
)
```

### Using Curriculum

To use the curriculum learning capabilities:

```python
from reasoning_gym import create_dataset

# Create a dataset with curriculum
path_task = create_dataset("shortest_path", use_curriculum=True)

# Get an easy problem
easy_problem = path_task[0]

# Increase difficulty
path_task.curriculum.increment_attr_level("rows")
path_task.curriculum.increment_attr_level("cols")

# Get a harder problem
harder_problem = path_task[1]
```

Sources: [reasoning_gym/graphs/family_relationships.py:379-393](), [reasoning_gym/graphs/largest_island.py:158-193](), [reasoning_gym/graphs/shortest_path.py:176-198](), [reasoning_gym/graphs/course_schedule.py:152-187]()

## Summary

The Graph and Relationship Tasks module provides a diverse set of reasoning challenges focused on graph theory, spatial relationships, and logical deduction. These tasks are important for developing and evaluating AI systems' ability to reason about complex relationships and structures.

Each task includes:
- A configurable dataset generator
- A curriculum for progressive difficulty
- Answer scoring capabilities
- Detailed metadata for analysis

The tasks can be used for:
- Training language models on graph reasoning
- Evaluating complex reasoning capabilities
- Curriculum learning from simple to complex graph problems

---

# Page: Family Relationships

# Family Relationships

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reasoning_gym/arithmetic/fraction_simplification.py](reasoning_gym/arithmetic/fraction_simplification.py)
- [reasoning_gym/arithmetic/gcd.py](reasoning_gym/arithmetic/gcd.py)
- [reasoning_gym/arithmetic/lcm.py](reasoning_gym/arithmetic/lcm.py)
- [reasoning_gym/graphs/family_relationships.py](reasoning_gym/graphs/family_relationships.py)
- [tests/test_family_relationships.py](tests/test_family_relationships.py)
- [tests/test_fraction_simplification.py](tests/test_fraction_simplification.py)
- [tests/test_gcd.py](tests/test_gcd.py)
- [tests/test_lcm.py](tests/test_lcm.py)

</details>



## Purpose and Scope

This document explains the Family Relationships dataset within the Reasoning Gym framework. This dataset generates family relationship reasoning tasks where a language model must determine the relationship between two members of a procedurally generated family (e.g., "Mary is John's grandmother"). The tasks test a model's ability to understand relationships in a family tree structure from textual descriptions.

Family Relationships is part of the graph-based reasoning tasks, which test a model's capability to reason about relationships and connections between entities. For information about other graph algorithm tasks like shortest path or largest island, see [Graph Algorithms](#5.2).

## System Overview

The Family Relationships task creates questions that require reasoning about family relationships by:
1. Generating a random family tree with various members and relationships
2. Creating a natural language description of the family
3. Asking about the relationship between two randomly selected family members

```mermaid
classDiagram
    class Gender {
        <<enum>>
        MALE
        FEMALE
    }
    
    class Relationship {
        <<enum>>
        MOTHER
        FATHER
        SISTER
        BROTHER
        DAUGHTER
        SON
        WIFE
        HUSBAND
        GRANDMOTHER
        GRANDFATHER
        AUNT
        UNCLE
        NIECE
        NEPHEW
        MOTHER_IN_LAW
        FATHER_IN_LAW
    }
    
    class Person {
        name: str
        gender: Gender
        id: int
        spouse: Optional[Person]
        parents: list[Person]
        children: list[Person]
        add_child(child: Person)
        add_spouse(spouse: Person)
    }
    
    class FamilyRelationshipsConfig {
        min_family_size: int
        max_family_size: int
        male_names: list[str]
        female_names: list[str]
        seed: Optional[int]
        size: int
        validate()
    }
    
    class FamilyRelationshipsDataset {
        config: FamilyRelationshipsConfig
        __getitem__(idx: int): dict
        _generate_family(rng, family_size): set[Person]
        _get_relationship_question(rng, family): tuple
        _generate_story(family): str
        score_answer(answer, entry): float
    }
    
    class FamilyRelationshipsCurriculum {
        _define_attributes()
    }
    
    Person --> Gender : has
    FamilyRelationshipsDataset --> FamilyRelationshipsConfig : uses
    FamilyRelationshipsDataset --> Person : creates
    FamilyRelationshipsDataset --> Relationship : determines
    FamilyRelationshipsCurriculum --> FamilyRelationshipsConfig : generates
```

Sources: [reasoning_gym/graphs/family_relationships.py:13-36](), [reasoning_gym/graphs/family_relationships.py:37-63](), [reasoning_gym/graphs/family_relationships.py:65-174](), [reasoning_gym/graphs/family_relationships.py:176-377](), [reasoning_gym/graphs/family_relationships.py:379-391]()

## Data Model

The task is built around a `Person` class that models family relationships. Each person has a name, gender, and relationships to other family members (spouse, parents, children).

```mermaid
graph TD
    subgraph "Family Tree Structure"
        A["Grandfather"] --- B["Father"]
        C["Grandmother"] --- B
        B --- D["Child"]
        E["Mother"] --- D
        F["Grandfather of Mother"] --- E
        G["Grandmother of Mother"] --- E
        A --- H["Uncle"]
        C --- H
        H --- I["Cousin"]
        J["Aunt by Marriage"] --- I
    end
    
    subgraph "Person Object Relations"
        P1["Person(name, gender)"] --> |"parents"| P2["Person(parent1)"]
        P1 --> |"parents"| P3["Person(parent2)"]
        P1 --> |"spouse"| P4["Person(spouse)"]
        P1 --> |"children"| P5["Person(child1)"]
        P1 --> |"children"| P6["Person(child2)"]
    end
```

Sources: [reasoning_gym/graphs/family_relationships.py:37-63](), [reasoning_gym/graphs/family_relationships.py:218-285]()

## Family Tree Generation

The system creates a family tree by first generating the oldest generation (grandparents), then creating parents, and finally adding children. It ensures proper bidirectional relationships between family members.

```mermaid
flowchart TD
    start["Generate Family Tree"] --> A["Create grandparents"]
    A --> B["Create parents linked to grandparents"]
    B --> C["Create couples (marriages)"]
    C --> D["Assign children to couples"]
    D --> E["Establish bidirectional relationships"]
    E --> F["Complete family tree"]
    
    subgraph "Relationship Establishment"
        R1["add_child(child)"] --> R2["Set parent-child bidirectional link"]
        R3["add_spouse(spouse)"] --> R4["Set spouse bidirectional link"]
    end
```

Each person in the family tree gets a unique ID, gender, and name selected from gender-appropriate name lists. The family size is determined by the configured minimum and maximum family size parameters.

Sources: [reasoning_gym/graphs/family_relationships.py:218-299]()

## Configuration Options

Family relationships tasks can be customized using the `FamilyRelationshipsConfig` class:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| min_family_size | int | 4 | Minimum number of people in the family |
| max_family_size | int | 8 | Maximum number of people in the family |
| male_names | list[str] | [List of 40+ male names] | Pool of names for male family members |
| female_names | list[str] | [List of 40+ female names] | Pool of names for female family members |
| seed | Optional[int] | None | Random seed for deterministic generation |
| size | int | 500 | Number of examples in the dataset |

The configuration validates that:
- min_family_size is at least 3
- max_family_size is not less than min_family_size
- Both name lists are non-empty

Sources: [reasoning_gym/graphs/family_relationships.py:65-173]()

## Task Generation Process

The dataset generates family relationship tasks through the following process:

```mermaid
sequenceDiagram
    participant User as "User/System"
    participant Dataset as "FamilyRelationshipsDataset"
    participant Config as "FamilyRelationshipsConfig"
    participant Family as "Family Tree Generation"
    participant Story as "Story Generator"
    participant Question as "Question Generator"
    
    User->>Dataset: __getitem__(idx)
    Dataset->>Config: Get configuration
    Dataset->>Family: _generate_family(rng, family_size)
    Family-->>Dataset: family (set of Person objects)
    Dataset->>Question: _get_relationship_question(rng, family)
    Question-->>Dataset: person1, person2, relationship
    Dataset->>Story: _generate_story(family)
    Story-->>Dataset: story text
    Dataset->>Dataset: Format question using template
    Dataset-->>User: question, answer, metadata
```

When a task is generated:

1. A random family tree is created with family_size members
2. Two family members are selected, and their relationship is determined
3. A story is generated describing all family relationships
4. A question is formulated asking about the relationship between the two selected members
5. The metadata includes details about the task, including the correct relationship

Sources: [reasoning_gym/graphs/family_relationships.py:187-216](), [reasoning_gym/graphs/family_relationships.py:301-333](), [reasoning_gym/graphs/family_relationships.py:336-364]()

## Relationship Determination

The system can identify various family relationships:

| Relationship Type | Condition |
|-------------------|-----------|
| Mother/Father | person1 is in person2's parents |
| Daughter/Son | person2 is in person1's parents |
| Wife/Husband | person1 is person2's spouse |
| Sister/Brother | person1 and person2 share the same parents |
| Grandmother/Grandfather | person1 is in the parents of person2's parents |
| Aunt/Uncle | person1's parents are person2's grandparents |
| Niece/Nephew | person2's parents are person1's grandparents |
| Mother-in-law/Father-in-law | person2 is person1's spouse's parent |

The relationship depends on the gender of the person and the structural relationship in the family tree.

Sources: [reasoning_gym/graphs/family_relationships.py:301-333]()

## Story Generation

The story generator creates a natural language description of the family relationships. It:

1. Identifies all married couples in the family
2. Describes each marriage
3. Lists the children of each couple
4. Combines these descriptions into a coherent story

Example story:
```
John is married to Mary. They have children called Peter, Susan and Michael. Michael is married to Emma. They have a child called Lisa.
```

Sources: [reasoning_gym/graphs/family_relationships.py:336-364]()

## Question Format and Answer Scoring

Questions are formatted using one of several templates:
1. "What is {person1} to {person2}? Respond only with the word that describes their relationship."
2. "How is {person1} related to {person2}? Provide the relationship in one word."
3. "What relation is {person1} to {person2}? Answer with a single word."

Answers are scored binary (1.0 for correct, 0.0 for incorrect) by comparing the model's response with the expected relationship after normalization.

Sources: [reasoning_gym/graphs/family_relationships.py:180-184](), [reasoning_gym/graphs/family_relationships.py:366-376]()

## Curriculum Learning

The Family Relationships task supports curriculum learning through the `FamilyRelationshipsCurriculum` class. The curriculum allows progressive difficulty adjustment by controlling the family size.

```mermaid
graph TD
    subgraph "FamilyRelationshipsCurriculum"
        A["Levels: 3 to 11"] --> B["Level 0: family_size = 3"]
        A --> C["Level 1: family_size = 3-4"]
        A --> D["Level 2: family_size = 3-5"]
        A --> E["..."]
        A --> F["Level 8: family_size = 3-11"]
    end
    
    subgraph "Difficulty Progression"
        Easy["Easy: Small Families<br>3-4 members"] --> Medium["Medium: Medium Families<br>5-8 members"]
        Medium --> Hard["Hard: Large Families<br>9-11 members"]
    end
```

The curriculum defines a single attribute:
- `family_size`: Controls the range of family sizes (min_family_size and max_family_size)
- Levels range from 3 to 11, with each level increasing the maximum family size

Larger families create more complex relationship networks, making the reasoning task more difficult.

Sources: [reasoning_gym/graphs/family_relationships.py:379-391](), [tests/test_family_relationships.py:93-133]()

## Usage Example

To create and use the Family Relationships dataset:

```python
from reasoning_gym import create_dataset

# Create a family relationships dataset with default settings
dataset = create_dataset("family_relationships", seed=42, size=100)

# Create a dataset with custom configuration
dataset = create_dataset(
    "family_relationships", 
    min_family_size=5, 
    max_family_size=10,
    seed=42
)

# Get a sample task
sample_task = dataset[0]
print(sample_task["question"])  # Print the question
print(sample_task["answer"])    # Print the expected answer

# Use with curriculum learning
from reasoning_gym.graphs.family_relationships import FamilyRelationshipsCurriculum

curriculum = FamilyRelationshipsCurriculum()
curriculum.increment_attr_level("family_size")  # Increase difficulty
config = curriculum.generate_configuration({"seed": 42, "size": 100})
dataset = create_dataset("family_relationships", **config.__dict__)
```

Sources: [tests/test_family_relationships.py:12-36](), [tests/test_family_relationships.py:93-133]()

## Integration with Reasoning Gym

Family Relationships is registered with the Reasoning Gym factory system, making it available through the `create_dataset` function. This integration allows the dataset to be used in conjunction with other components of the Reasoning Gym framework, such as the evaluation system.

Sources: [reasoning_gym/graphs/family_relationships.py:393-393]()

---

# Page: Graph Algorithms

# Graph Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reasoning_gym/algorithmic/caesar_cipher.py](reasoning_gym/algorithmic/caesar_cipher.py)
- [reasoning_gym/algorithmic/graph_color.py](reasoning_gym/algorithmic/graph_color.py)
- [reasoning_gym/arithmetic/count_bits.py](reasoning_gym/arithmetic/count_bits.py)
- [reasoning_gym/arithmetic/decimal_arithmetic.py](reasoning_gym/arithmetic/decimal_arithmetic.py)
- [reasoning_gym/arithmetic/decimal_chain_sum.py](reasoning_gym/arithmetic/decimal_chain_sum.py)
- [reasoning_gym/games/mahjong.py](reasoning_gym/games/mahjong.py)
- [reasoning_gym/games/n_queens.py](reasoning_gym/games/n_queens.py)
- [reasoning_gym/graphs/__init__.py](reasoning_gym/graphs/__init__.py)
- [reasoning_gym/graphs/course_schedule.py](reasoning_gym/graphs/course_schedule.py)
- [reasoning_gym/graphs/largest_island.py](reasoning_gym/graphs/largest_island.py)
- [reasoning_gym/graphs/shortest_path.py](reasoning_gym/graphs/shortest_path.py)
- [tests/test_caesar_cipher.py](tests/test_caesar_cipher.py)
- [tests/test_count_bits.py](tests/test_count_bits.py)
- [tests/test_course_schedule.py](tests/test_course_schedule.py)
- [tests/test_decimal_arithmetic.py](tests/test_decimal_arithmetic.py)
- [tests/test_decimal_chain_sum.py](tests/test_decimal_chain_sum.py)
- [tests/test_graph_color.py](tests/test_graph_color.py)
- [tests/test_largest_island.py](tests/test_largest_island.py)
- [tests/test_mahjong_puzzle.py](tests/test_mahjong_puzzle.py)
- [tests/test_n_queens.py](tests/test_n_queens.py)
- [tests/test_shortest_path.py](tests/test_shortest_path.py)

</details>



This page documents the graph algorithm tasks available in the reasoning-gym framework. Graph algorithms form a key component of computational reasoning, testing an agent's ability to solve problems involving relationships, paths, connectivity, and other graph properties. The framework includes several graph-based reasoning tasks implemented primarily in the `reasoning_gym/graphs/` package, with one exception (graph coloring) in the `reasoning_gym/algorithmic/` package.

For information about family relationship reasoning tasks specifically, see [Family Relationships](#5.1).

## Overview of Graph Algorithm Tasks

The reasoning-gym framework implements several classic graph algorithm problems:

| Task | Description | Primary Algorithm | Location |
|------|-------------|-------------------|----------|
| Largest Island | Find the largest connected area in a grid | BFS | `reasoning_gym/graphs/largest_island.py` |
| Shortest Path | Find optimal path through a grid | BFS | `reasoning_gym/graphs/shortest_path.py` |
| Course Schedule | Determine if courses can be completed given prerequisites | Topological Sort | `reasoning_gym/graphs/course_schedule.py` |
| Graph Coloring | Color vertices with no adjacent vertices sharing colors | Greedy Coloring | `reasoning_gym/algorithmic/graph_color.py` |

Each task follows the standard reasoning-gym architecture with dataset, configuration, and curriculum classes to enable progressive difficulty adjustment.

Sources: [reasoning_gym/graphs/__init__.py:1-24](), [reasoning_gym/algorithmic/graph_color.py:1-280]()

## Graph Algorithm Architecture

### Graph Task Implementations

```mermaid
classDiagram
    class ProceduralDataset {
        +config
        +seed
        +size
        +__getitem__(idx)
        +score_answer(answer, entry)
    }
    
    class BaseCurriculum {
        +_define_attributes()
        +increment_attr_level(attr)
        +decrement_attr_level(attr)
        +generate_configuration(base)
    }
    
    class LargestIslandDataset {
        +_create_grid(rng, rows, cols, num_islands)
        +_get_largest_island(grid)
        +score_answer(answer, entry)
    }
    
    class ShortestPathDataset {
        +_get_grid(rng, rows, cols)
        +_get_answer(matrix)
        +_is_valid_path(matrix, path)
        +score_answer(answer, entry)
    }
    
    class CourseScheduleDataset {
        +_can_finish(num_courses, prerequisites)
        +_create_prerequisites(rng, courses, solvable)
        +score_answer(answer, entry)
    }
    
    class GraphColorDataset {
        +_getitem__(idx)
        +score_answer(answer, entry)
    }
    
    ProceduralDataset <|-- LargestIslandDataset
    ProceduralDataset <|-- ShortestPathDataset
    ProceduralDataset <|-- CourseScheduleDataset
    ProceduralDataset <|-- GraphColorDataset
    
    BaseCurriculum <|-- LargestIslandCurriculum
    BaseCurriculum <|-- ShortestPathCurriculum
    BaseCurriculum <|-- CourseScheduleCurriculum
    BaseCurriculum <|-- GraphColorCurriculum
```

Sources: [reasoning_gym/graphs/largest_island.py:57-155](), [reasoning_gym/graphs/shortest_path.py:56-173](), [reasoning_gym/graphs/course_schedule.py:56-149](), [reasoning_gym/algorithmic/graph_color.py:172-255]()

### Graph Problem Representation

```mermaid
graph TD
    subgraph "Graph Problem Types"
        GridBased["Grid-Based Problems"]
        AdjacencyList["Adjacency List Problems"]
    end
    
    subgraph "Grid-Based Implementation"
        GridBased --> LI["LargestIslandDataset"]
        GridBased --> SP["ShortestPathDataset"]
        LI --> Matrix2D["2D Matrix of 0s and 1s"]
        SP --> CharMatrix["Character Matrix with<br>*, #, O, X symbols"]
    end
    
    subgraph "Adjacency List Implementation"
        AdjacencyList --> CS["CourseScheduleDataset"]
        AdjacencyList --> GC["GraphColorDataset"]
        CS --> DirectedGraph["Directed Graph<br>with prerequisites"]
        GC --> UndirectedGraph["Undirected Graph<br>with color constraints"]
    end
    
    subgraph "Common Algorithms"
        BFS["Breadth-First Search"]
        DFS["Depth-First Search"]
        Greedy["Greedy Algorithms"]
    end
    
    LI --> BFS
    SP --> BFS
    CS --> DFS
    GC --> Greedy
```

Sources: [reasoning_gym/graphs/largest_island.py:88-119](), [reasoning_gym/graphs/shortest_path.py:62-80](), [reasoning_gym/graphs/course_schedule.py:62-87](), [reasoning_gym/algorithmic/graph_color.py:12-32]()

## Specific Task Implementations

### Largest Island

The Largest Island task requires finding the largest connected group of 1s in a binary matrix, where connections are horizontal or vertical (4-directionally).

Key features:
- Generates a grid with random islands using a random walk algorithm
- Uses BFS to find and measure connected components
- Adjustable grid dimensions, number of islands, and island sizes
- Based on a common leetcode problem

Example grid generation:

```
0 0 0 1 1
1 0 0 1 1 
1 1 0 0 0
0 0 0 0 0
0 0 1 1 0
```

The answer to this example would be `4` (the largest island has 4 cells).

Implementation details:
- Island generation: The task uses a random walk algorithm to create naturally shaped islands
- Island detection: BFS is used to identify and measure connected components
- Scoring: Exact match with the correct island size

Sources: [reasoning_gym/graphs/largest_island.py:1-196]()

### Shortest Path

The Shortest Path task requires finding the shortest path from a start point to a destination point in a grid.

Key features:
- Grid cells are represented as:
  - `*`: Starting point
  - `#`: Destination point
  - `O`: Open cell (traversable)
  - `X`: Blocked cell (obstacle)
- Solution is a sequence of directional moves (e.g., "right right down down")
- Uses BFS to find optimal paths
- Partial credit for valid but suboptimal paths

Example grid:
```
X X X X X
X * O O X
X O X O X
X X X O #
```

Implementation details:
- BFS is used to find the shortest path, recording directional moves
- The `_is_valid_path` method validates user-submitted paths
- Scoring: 1.0 for optimal path, 0.5 for valid but suboptimal path

Sources: [reasoning_gym/graphs/shortest_path.py:1-200](), [tests/test_shortest_path.py:94-146]()

### Course Schedule

The Course Schedule task tests if a student can complete all courses given prerequisite relationships between them. It's essentially a cycle detection problem using topological sorting.

Key features:
- Vertices represent courses (0 to n-1)
- Directed edges represent prerequisites
- The task is to determine if the directed graph has a cycle
- Configurable to create both solvable and unsolvable problems

Example:
```
Prerequisites: [[1, 0], [2, 1], [3, 2]]
```
This means course 1 requires course 0, course 2 requires course 1, etc. This example is solvable (answer: True) because there's no cycle.

Implementation details:
- Uses a modified DFS approach for cycle detection
- The `_can_finish` method performs topological sorting to detect cycles
- The `_create_prerequisites` method deliberately introduces cycles for unsolvable instances
- Scoring: Exact match with boolean answer

Sources: [reasoning_gym/graphs/course_schedule.py:1-189]()

### Graph Coloring

The Graph Coloring task requires assigning colors to graph vertices such that no adjacent vertices share the same color, using a minimum number of colors.

Key features:
- Generates an undirected graph with configurable vertex count and edge probability
- Asks the user to find a valid coloring with a limited number of colors
- Uses a greedy algorithm to ensure problems are solvable
- Validates submitted solutions

Example:
```
Vertices: [0, 1, 2, 3]
Edges: [(0, 1), (1, 2), (2, 3), (3, 0)]
Possible colors: [1, 2, 3]
```

Implementation details:
- Graph generation: Random undirected graph based on edge probability
- Solution verification: Ensures adjacent vertices have different colors
- Greedy coloring algorithm to ensure solvability
- Scoring: 1.0 for valid coloring, 0.01 for parsable but invalid JSON

Sources: [reasoning_gym/algorithmic/graph_color.py:1-280](), [tests/test_graph_color.py:9-101]()

## Graph Algorithm Implementations

### BFS Implementation

Both the Largest Island and Shortest Path tasks use Breadth-First Search (BFS) to explore graphs. Here's how BFS is implemented in the Largest Island task:

```python
def bfs(r, c):
    area = 1
    visited.add((r, c))
    queue = deque([(r, c)])
    while queue:
        r, c = queue.popleft()
        for dr, dc in directions:
            new_r, new_c = r + dr, c + dc
            if (
                self._is_valid_cell(new_r, new_c, rows, cols)
                and (new_r, new_c) not in visited
                and grid[new_r][new_c] == 1
            ):
                area += 1
                visited.add((new_r, new_c))
                queue.append((new_r, new_c))
    return area
```

Sources: [reasoning_gym/graphs/largest_island.py:94-118]()

### Topological Sort Implementation

The Course Schedule task uses a modified topological sort with cycle detection:

```python
def topological_sort(idx):
    if idx in cycle:
        return False
    if idx in visited:
        return True

    cycle.add(idx)
    for nei in adj[idx]:
        if not topological_sort(nei):
            return False
    cycle.remove(idx)
    visited.add(idx)
    return True
```

Sources: [reasoning_gym/graphs/course_schedule.py:69-81]()

## Task Configuration and Curriculum

Each graph algorithm task includes:

1. A configuration class that defines parameters for task generation
2. A curriculum class that defines difficulty progression

For example, the Largest Island task has these configuration parameters:

```python
@dataclass
class LargestIslandConfig:
    min_rows: int = 5        # Minimum number of rows in the grid
    max_rows: int = 10       # Maximum number of rows in the grid
    min_cols: int = 5        # Minimum number of columns in the grid
    max_cols: int = 10       # Maximum number of columns in the grid
    min_num_islands: int = 0
    max_num_islands: int = 5 # Maximum number of islands
    min_island_size: int = 0
    max_island_size: int = 10 # Maximum size of an island
    
    size: int = 500          # Virtual dataset size
    seed: Optional[int] = None
```

And its curriculum defines attribute progression:

```python
self._define_attributes(
    RangeAttributeDefinition(
        name="rows",
        levels=[5, 25, 50, 100],
        description="Number of rows in the grid",
        lower_field_name="min_rows",
        upper_field_name="max_rows",
    ),
    # Other attributes...
)
```

Sources: [reasoning_gym/graphs/largest_island.py:29-44](), [reasoning_gym/graphs/largest_island.py:162-192]()

## Integration with the Reasoning Gym Framework

### Dataset Registration

All graph algorithm tasks are registered with the factory system for consistent creation:

```python
register_dataset(DATASET_NAME, LargestIslandDataset, LargestIslandConfig, LargestIslandCurriculum)
```

This allows them to be created using the factory pattern:

```python
dataset = factory.create_dataset("largest_island", seed=42, size=100)
```

Sources: [reasoning_gym/graphs/largest_island.py:195](), [reasoning_gym/graphs/shortest_path.py:199](), [reasoning_gym/graphs/course_schedule.py:188](), [reasoning_gym/algorithmic/graph_color.py:280]()

### Scoring Mechanisms

Each task implements a `score_answer` method that determines if the submitted solution is correct:

```mermaid
flowchart TD
    subgraph "Graph Task Evaluation"
        Question["Question Generation"]
        Answer["Model Answer"]
        Scoring["score_answer() Method"]
        Score["Numerical Score 0.0-1.0"]
    end
    
    Question --> Answer
    Answer --> Scoring
    Scoring --> Score
    
    subgraph "Scoring Strategies"
        EM["Exact Match<br>LargestIsland, CourseSchedule"]
        PC["Partial Credit<br>ShortestPath (suboptimal paths)"]
        V["Validation<br>GraphColor (constraint checking)"]
    end
    
    Scoring --> EM
    Scoring --> PC
    Scoring --> V
```

Sources: [reasoning_gym/graphs/largest_island.py:140-154](), [reasoning_gym/graphs/shortest_path.py:125-147](), [reasoning_gym/graphs/course_schedule.py:149](), [reasoning_gym/algorithmic/graph_color.py:230-255]()

## Conclusion

The graph algorithm tasks in the reasoning-gym framework provide a comprehensive set of challenges for testing and developing graph-based reasoning capabilities. These tasks cover various aspects of graph theory including:

- Connectivity (Largest Island)
- Pathfinding (Shortest Path)
- Topological ordering (Course Schedule)
- Constraint satisfaction (Graph Coloring)

Each task follows the standard reasoning-gym pattern with:
1. A dataset class that generates procedural examples
2. A configuration class that controls generation parameters
3. A curriculum class that defines difficulty progression

These tasks can be used to evaluate language models' ability to understand and solve graph-based problems, which are fundamental to many real-world applications in computer science, logistics, social network analysis, and more.

---

# Page: Other Task Domains

# Other Task Domains

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/codeio/.gitignore](notebooks/codeio/.gitignore)
- [notebooks/codeio/PreprocessCode.ipynb](notebooks/codeio/PreprocessCode.ipynb)
- [notebooks/codeio/ReformatAndFilter.ipynb](notebooks/codeio/ReformatAndFilter.ipynb)
- [reasoning_gym/algebra/__init__.py](reasoning_gym/algebra/__init__.py)
- [reasoning_gym/algebra/complex_arithmetic.py](reasoning_gym/algebra/complex_arithmetic.py)
- [reasoning_gym/algebra/simple_equations.py](reasoning_gym/algebra/simple_equations.py)
- [reasoning_gym/arc/__init__.py](reasoning_gym/arc/__init__.py)
- [reasoning_gym/arc/arc_1d.py](reasoning_gym/arc/arc_1d.py)
- [reasoning_gym/arc/arc_1d_tasks.py](reasoning_gym/arc/arc_1d_tasks.py)
- [reasoning_gym/arc/arc_agi.py](reasoning_gym/arc/arc_agi.py)
- [reasoning_gym/code/__init__.py](reasoning_gym/code/__init__.py)
- [reasoning_gym/code/codeio.py](reasoning_gym/code/codeio.py)
- [reasoning_gym/cognition/__init__.py](reasoning_gym/cognition/__init__.py)
- [reasoning_gym/cognition/color_cube_rotation.py](reasoning_gym/cognition/color_cube_rotation.py)
- [reasoning_gym/cognition/needle_data.py](reasoning_gym/cognition/needle_data.py)
- [reasoning_gym/cognition/needle_haystack.py](reasoning_gym/cognition/needle_haystack.py)
- [reasoning_gym/cognition/number_sequences.py](reasoning_gym/cognition/number_sequences.py)
- [reasoning_gym/cognition/rectangle_count.py](reasoning_gym/cognition/rectangle_count.py)
- [reasoning_gym/data/codeio.jsonl.gz](reasoning_gym/data/codeio.jsonl.gz)
- [reasoning_gym/logic/__init__.py](reasoning_gym/logic/__init__.py)
- [reasoning_gym/logic/circuit_logic.py](reasoning_gym/logic/circuit_logic.py)
- [reasoning_gym/logic/propositional_logic.py](reasoning_gym/logic/propositional_logic.py)
- [tests/test_arc_1d.py](tests/test_arc_1d.py)
- [tests/test_arc_1d_tasks.py](tests/test_arc_1d_tasks.py)
- [tests/test_arc_agi.py](tests/test_arc_agi.py)
- [tests/test_circuit_logic.py](tests/test_circuit_logic.py)
- [tests/test_codeio.py](tests/test_codeio.py)
- [tests/test_color_cube_rotation.py](tests/test_color_cube_rotation.py)
- [tests/test_complex_arithmetic.py](tests/test_complex_arithmetic.py)
- [tests/test_needle_haystack.py](tests/test_needle_haystack.py)
- [tests/test_number_sequences.py](tests/test_number_sequences.py)
- [tests/test_propositional_logic.py](tests/test_propositional_logic.py)
- [tests/test_rectangle_count.py](tests/test_rectangle_count.py)
- [tests/test_simple_equations.py](tests/test_simple_equations.py)

</details>



This page covers the additional task domains in the Reasoning Gym repository that complement the primary domains (Algorithmic, Arithmetic, Games, and Graph tasks covered in pages [2](#2), [3](#3), [4](#4), and [5](#5)). These additional domains provide a more comprehensive set of reasoning challenges that target specific cognitive skills beyond the primary task domains.

## Overview of Additional Task Domains

The Reasoning Gym includes several specialized task domains beyond the primary ones. These additional domains include:

1. **Algebra Tasks** - Mathematical reasoning tasks focused on algebraic concepts
2. **Cognition Tasks** - Tasks that test spatial reasoning, pattern recognition, and memory
3. **Logic Tasks** - Tasks focused on formal logic and inference
4. **ARC Tasks** - Tasks based on the Abstraction and Reasoning Corpus
5. **Code Tasks** - Tasks that involve code understanding and reasoning

These domains complement the primary task types by targeting specific reasoning skills, helping to create a more comprehensive evaluation framework for language models.

```mermaid
graph TD
    subgraph "Reasoning Gym Additional Task Domains"
        AlgebraDomain["Algebra Domain"]
        CognitionDomain["Cognition Domain"]
        LogicDomain["Logic Domain"]
        ARCDomain["ARC Domain"]
        CodeDomain["Code Domain"]
    end

    AlgebraDomain --> |"Algebraic reasoning"| AlgTasks["Complex arithmetic
    Simple equations
    Polynomial operations
    Integration"]

    CognitionDomain --> |"Spatial reasoning
    Pattern recognition"| CogTasks["Color cube rotation
    Number sequences
    Rectangle counting
    Needle haystack
    Rubik's cube"]

    LogicDomain --> |"Logical inference"| LogicTasks["Propositional logic
    Knights & Knaves
    Circuit logic
    Syllogisms
    Zebra puzzles"]

    ARCDomain --> |"Abstraction and 
    pattern detection"| ARCTasks["ARC 1D
    ARC AGI
    ReARC"]

    CodeDomain --> |"Code understanding"| CodeTasks["CodeIO
    BF"]

    style AlgebraDomain fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CognitionDomain fill:#f9f9f9,stroke:#333,stroke-width:2px
    style LogicDomain fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ARCDomain fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CodeDomain fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: 
- [reasoning_gym/algebra/__init__.py]()
- [reasoning_gym/cognition/__init__.py]()
- [reasoning_gym/logic/__init__.py]()
- [reasoning_gym/arc/__init__.py]()
- [reasoning_gym/code/__init__.py]()

## Task Domain Integration with Core System

All additional task domains implement the same core interfaces as the primary domains, integrating with the Reasoning Gym's curriculum system and factory pattern.

```mermaid
classDiagram
    class ProceduralDataset {
        +config
        +seed
        +size
        +__getitem__(idx)
        +score_answer(answer, entry)
    }
    
    class AlgebraDatasets {
        ComplexArithmeticDataset
        SimpleEquationsDataset
        PolynomialDatasets
        IntegrationDatasets
    }
    
    class CognitionDatasets {
        ColorCubeRotationDataset
        NumberSequenceDataset
        RectangleCountDataset
        NeedleHaystackDataset
        RubiksCubeDataset
    }
    
    class LogicDatasets {
        PropositionalLogicDataset
        CircuitLogicDataset
        KnightsKnavesDataset
        SyllogismDataset
        ZebraDataset
    }
    
    class ARCDatasets {
        Arc1DDataset
        ArcAgiDataset
        ReArcDataset
    }
    
    class CodeDatasets {
        CodeIODataset
        BFDataset
    }
    
    ProceduralDataset <|-- AlgebraDatasets
    ProceduralDataset <|-- CognitionDatasets
    ProceduralDataset <|-- LogicDatasets
    ProceduralDataset <|-- ARCDatasets
    ProceduralDataset <|-- CodeDatasets
```

Sources:
- [reasoning_gym/algebra/complex_arithmetic.py]()
- [reasoning_gym/algebra/simple_equations.py]()
- [reasoning_gym/cognition/color_cube_rotation.py]()
- [reasoning_gym/cognition/needle_haystack.py]()
- [reasoning_gym/logic/propositional_logic.py]()
- [reasoning_gym/logic/circuit_logic.py]()
- [reasoning_gym/arc/arc_agi.py]()
- [reasoning_gym/arc/arc_1d.py]()
- [reasoning_gym/code/codeio.py]()

## Algebra Tasks

The Algebra domain focuses on mathematical reasoning tasks that specifically target algebraic concepts and manipulations.

| Task Type | Description | Key Classes |
|-----------|-------------|-------------|
| Complex Arithmetic | Operations with complex numbers (addition, subtraction, multiplication, division) | `ComplexArithmeticDataset`, `ComplexArithmeticConfig`, `ComplexArithmeticCurriculum` |
| Simple Equations | Linear equation solving with a single variable | `SimpleEquationsDataset`, `SimpleEquationsConfig`, `SimpleEquationsCurriculum` |
| Polynomial Equations | More complex equations and polynomial operations | `PolynomialEquationsDataset`, `PolynomialMultiplicationDataset` |
| Integration | Calculus tasks for integration | `SimpleIntegrationDataset`, `IntermediateIntegrationDataset` |

### Complex Arithmetic

This task challenges models to perform arithmetic operations with complex numbers. The task supports addition, subtraction, multiplication, and division of complex numbers and provides a curriculum that increases the range of numbers and complexity of operations.

```python
@dataclass
class ComplexArithmeticConfig:
    min_real: int = -10
    max_real: int = 10
    min_imag: int = -10
    max_imag: int = 10
    operations: tuple[str, ...] = ("+", "-", "*", "/")
    operations_weights: list[float] = field(default_factory=lambda: [0.4, 0.4, 0.1, 0.1])
    seed: Optional[int] = None
    size: int = 500
```

The dataset generates questions like "Add the complex numbers: (3 + 2i) + (5 - 7i)" and evaluates answers using a sophisticated parsing system that can handle various formats of complex number representation.

Sources:
- [reasoning_gym/algebra/__init__.py]()
- [reasoning_gym/algebra/complex_arithmetic.py]()
- [tests/test_complex_arithmetic.py]()

### Simple Equations

This task generates simple linear equations that models must solve for a specific variable. It supports various operators including addition, subtraction, and multiplication.

```python
@dataclass
class SimpleEquationsConfig:
    min_terms: int = 2  # Minimum number of terms in expression
    max_terms: int = 4  # Maximum number of terms
    min_value: int = 1  # Minimum value for constants
    max_value: int = 100  # Maximum value for constants
    operators: tuple = ("+", "-", "*")  # Allowed operators
    operators_weights: list[float] = field(default_factory=lambda: [0.4, 0.4, 0.2])
```

The curriculum for simple equations progressively increases the complexity by adding more terms, larger numbers, and higher weights for multiplication operations.

Sources:
- [reasoning_gym/algebra/simple_equations.py]()
- [tests/test_simple_equations.py]()

## Cognition Tasks

The Cognition domain includes tasks that test spatial reasoning, pattern recognition, and attention/memory capabilities.

| Task Type | Description | Key Classes |
|-----------|-------------|-------------|
| Color Cube Rotation | 3D visualization and tracking of a colored cube as it rotates | `ColorCubeRotationDataset`, `ColorCubeRotationConfig`, `ColorCubeRotationCurriculum` |
| Number Sequences | Pattern recognition in number sequences | `NumberSequenceDataset`, `NumberSequenceConfig`, `NumberSequenceCurriculum` |
| Rectangle Count | Visual counting of rectangles in ASCII diagrams | `RectangleCountDataset`, `RectangleCountConfig`, `RectangleCountCurriculum` |
| Needle Haystack | Information retrieval from large amounts of text | `NeedleHaystackDataset`, `NeedleHaystackConfig`, `NeedleHaystackCurriculum` |
| Rubik's Cube | Tracking state changes in a Rubik's cube | `RubiksCubeDataset`, `RubiksCubeConfig`, `RubiksCubeCurriculum` |

### Color Cube Rotation

This task challenges models to visualize and track a colored cube as it rotates in three-dimensional space. Each face of the cube has a different color, and the task requires determining what color is on a specific face after a series of rotations.

```python
class ColorCubeRotationDataset(ProceduralDataset):
    """Generates color cube rotation reasoning tasks"""
    
    def __init__(self, config: ColorCubeRotationConfig):
        super().__init__(config=config, seed=config.seed, size=config.size)
```

The rotation operations are defined as methods on the `Cube` class, such as `rotate_front_to_top()`, `rotate_right_to_top()`, etc., which modify the cube's state according to standard 3D rotation rules.

Sources:
- [reasoning_gym/cognition/color_cube_rotation.py]()
- [tests/test_color_cube_rotation.py]()

### Needle Haystack

This task tests a model's ability to locate specific information within a large amount of text. The model is presented with a series of statements and must answer a question that requires finding a specific piece of information.

```python
@dataclass
class NeedleHaystackConfig:
    """Configuration for NeedleHaystack task generation"""
    min_num_statements: int = 10
    max_num_statements: int = 100
    seed: Optional[int] = None
    size: int = 500
```

The task generates a series of triplets in the form "Name Verb Subject" (e.g., "John likes apples.") and asks questions like "Who likes apples?" The model must find the specific triplet that answers the question.

Sources:
- [reasoning_gym/cognition/needle_haystack.py]()
- [tests/test_needle_haystack.py]()
- [reasoning_gym/cognition/needle_data.py]()

## Logic Tasks

The Logic domain focuses on formal logic and inference tasks that test a model's ability to reason through logical statements and reach valid conclusions.

| Task Type | Description | Key Classes |
|-----------|-------------|-------------|
| Propositional Logic | Formal logic with operators like AND, OR, NOT, IMPLIES | `PropositionalLogicDataset`, `PropositionalLogicConfig`, `PropositionalLogicCurriculum` |
| Circuit Logic | Visual logic circuits with gates | `CircuitLogicDataset`, `CircuitLogicConfig`, `CircuitLogicCurriculum` |
| Knights & Knaves | Logic puzzles where characters either always tell truth or lie | `KnightsKnavesDataset`, `KnightsKnavesConfig`, `KnightsKnavesCurriculum` |
| Syllogisms | Classical logical deduction from premises | `SyllogismDataset`, `SyllogismConfig`, `SyllogismCurriculum` |
| Zebra Puzzles | Complex constraint satisfaction puzzles | `ZebraDataset`, `ZebraConfig`, `ZebraCurriculum` |

### Propositional Logic

This task involves formal propositional logic, where models are given a set of premises using logical operators (AND, OR, NOT, IMPLIES, IFF) and must deduce a valid conclusion.

```python
class Expression:
    """Represents a logical expression that can be evaluated"""

    def __init__(self, operator: Optional[Operator], left: Any, right: Optional[Any] = None):
        self.operator = operator
        self.left = left
        self.right = right

    def evaluate(self, assignments: dict[str, bool]) -> bool:
        """Evaluate expression with given variable assignments"""
```

The task includes a robust mechanism for validating conclusions based on truth tables and can detect if a conclusion logically follows from the premises.

Sources:
- [reasoning_gym/logic/propositional_logic.py]()
- [tests/test_propositional_logic.py]()

### Circuit Logic

This task presents models with visual representations of logic circuits and asks for the output value given specific input values. It includes various logic gates like AND, OR, NOT, XOR, and tests the model's ability to trace signal propagation through a circuit.

```python
@dataclass
class CircuitLogicConfig:
    """
    Configuration for circuit logic task generation.
    """
    min_terms: int = 3
    max_terms: int = 5
    min_inputs: int = 2
    max_inputs: int = 4
    neg_prob: float = 0.3
    allow_reuse: bool = True
    size: int = 100
    seed: Optional[int] = None
```

The circuit is displayed in ASCII art, making it accessible for text-based LLMs, and includes a legend explaining the meaning of different symbols used to represent gates.

Sources:
- [reasoning_gym/logic/circuit_logic.py]()
- [tests/test_circuit_logic.py]()

## ARC Tasks

The ARC (Abstraction and Reasoning Corpus) domain is based on the tasks developed by François Chollet to test a general form of fluid intelligence in AI systems.

| Task Type | Description | Key Classes |
|-----------|-------------|-------------|
| ARC 1D | One-dimensional version of ARC tasks | `Arc1DDataset`, `Arc1DConfig`, `Arc1DCurriculum` |
| ARC AGI | Original ARC tasks with 2D grids | `ArcAgiDataset`, `ArcAgiConfig`, `ArcAgiCurriculum` |
| ReARC | Reimplementation of ARC tasks | `ReArcDataset`, `ReArcConfig`, `ReArcCurriculum` |

### ARC 1D

This is a one-dimensional version of the ARC tasks, where models are given examples of input-output pairs that follow a rule and must infer the rule to transform a new input.

```python
class Arc1DDataset(ProceduralDataset):
    """
    Generates ARC 1D tasks by randomly selecting from available task generators

    This dataset is a procedural variant of the 1D-ARC dataset which is described in the paper:
    `LLMs and the Abstraction and Reasoning Corpus:  Successes, Failures, and the Importance
    of Object-based Representations`
    """
```

The tasks include a wide variety of one-dimensional transformations like moving elements, sorting, reflecting, and pattern recognition.

Sources:
- [reasoning_gym/arc/arc_1d.py]()
- [reasoning_gym/arc/arc_1d_tasks.py]()
- [tests/test_arc_1d.py]()
- [tests/test_arc_1d_tasks.py]()

### ARC AGI

This task implements the original 2D ARC tasks, where models must determine a transformation rule from a set of input-output grid examples and apply it to a new input.

```python
class ArcAgiDataset(ProceduralDataset):
    def __init__(self, config: ArcAgiConfig):
        super().__init__(config=config, seed=config.seed, size=config.size)
        self.board_format_opts = config.board_format_opts
        self._prompt_templates = ARC_PROMPT_TEMPLATE
```

The implementation includes support for various transformations and augmentations of the original ARC tasks, including rotations, mirrors, and color permutations to increase the diversity of challenges.

Sources:
- [reasoning_gym/arc/arc_agi.py]()
- [tests/test_arc_agi.py]()

## Code Tasks

The Code domain focuses on tasks that involve code understanding and reasoning.

| Task Type | Description | Key Classes |
|-----------|-------------|-------------|
| CodeIO | Code input/output prediction | `CodeIODataset`, `CodeIOConfig`, `CodeIOCurriculum` |
| BF | Brainfuck language interpreter | `BFDataset`, `BFConfig`, `BFCurriculum` |

### CodeIO

This task challenges models to reason about code by predicting either the output from a given input or the input that would produce a given output. It's based on the DeepSeek CodeI/O approach.

```python
class CodeIODataset(ProceduralDataset):
    """
    Exercise some caution when using this dataset, as it involves executing arbitrary code snippets.
    These code snippets are transformed by an LLM from raw code files which have been curated from high-quality sources.
    However, there is still a risk that the LLM could have introduced code with bad effects.
    """
```

The task includes real code snippets transformed by an LLM with a reference solution and tests the model's ability to trace code execution and understand programming concepts.

The dataset is created through a preprocessing step where raw code files are transformed by an LLM to generate:
1. A clean reference code with a main function
2. A natural language query
3. Input/output specifications
4. An input generator

Sources:
- [reasoning_gym/code/codeio.py]()
- [tests/test_codeio.py]()
- [notebooks/codeio/PreprocessCode.ipynb]()
- [reasoning_gym/data/codeio.jsonl.gz]()

## Summary and Task Domain Comparison

The additional task domains in Reasoning Gym provide a diverse set of challenges that target specific reasoning skills beyond the primary domains. The following table summarizes the key characteristics of each domain:

| Domain | Primary Skill | Example Tasks | Evaluation Method |
|--------|---------------|---------------|------------------|
| Algebra | Mathematical reasoning | Complex arithmetic, equation solving | Exact match or similarity scoring |
| Cognition | Spatial/pattern reasoning | Cube rotation, sequence completion | Exact match |
| Logic | Logical inference | Propositional logic, circuits | Truth table verification |
| ARC | Abstract pattern recognition | Grid transformations | Exact grid match |
| Code | Code understanding | Input/output prediction | Output similarity |

These additional domains complement the primary task domains to create a comprehensive framework for evaluating language model reasoning capabilities across a wide spectrum of skills.

## Programming Interface Consistency

All task domains in Reasoning Gym follow a consistent pattern:

1. Each task has a `Config` class that defines configuration parameters
2. Each task has a `Dataset` class that implements `ProceduralDataset`
3. Each task has a `Curriculum` class for progressive difficulty adjustment
4. Each task is registered with the factory system

This consistent interface makes it easy to integrate new task types and to use them with the evaluation framework.

```mermaid
flowchart TD
    subgraph "Task Domain Implementation Pattern"
        Config["TaskConfig
        - Configuration parameters
        - validate() method"]
        
        Dataset["TaskDataset
        - __getitem__() method
        - score_answer() method"]
        
        Curriculum["TaskCurriculum
        - Difficulty attributes
        - Level progression"]
        
        Registration["register_dataset()
        - Connects all components"]
        
        Config --> Dataset
        Dataset --> Registration
        Curriculum --> Registration
    end
```

Sources:
- [reasoning_gym/algebra/complex_arithmetic.py]()
- [reasoning_gym/cognition/color_cube_rotation.py]()
- [reasoning_gym/logic/propositional_logic.py]()
- [reasoning_gym/arc/arc_agi.py]()
- [reasoning_gym/code/codeio.py]()

---

# Page: Algebra Tasks

# Algebra Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reasoning_gym/algebra/__init__.py](reasoning_gym/algebra/__init__.py)
- [reasoning_gym/algebra/complex_arithmetic.py](reasoning_gym/algebra/complex_arithmetic.py)
- [reasoning_gym/algebra/simple_equations.py](reasoning_gym/algebra/simple_equations.py)
- [tests/test_complex_arithmetic.py](tests/test_complex_arithmetic.py)
- [tests/test_simple_equations.py](tests/test_simple_equations.py)

</details>



## Purpose and Scope

This document details the algebraic reasoning tasks implemented in the Reasoning Gym framework. These tasks test a model's ability to manipulate algebraic expressions, solve equations, and perform operations with different number systems. The algebra module contains datasets for simple equations, complex number arithmetic, polynomial operations, and integration problems.

Sources: [reasoning_gym/algebra/__init__.py:1-30]()

## Architecture Overview

Algebra tasks follow the standard Reasoning Gym architecture pattern, with each task implementing three core components:

```mermaid
classDiagram
    class "ProceduralDataset" {
        +config
        +seed
        +size
        +__getitem__(idx)
        +score_answer(answer, entry)
    }
    
    class "BaseConfig" {
        +validate()
    }
    
    class "BaseCurriculum" {
        +_define_attributes()
        +increment_attr_level(attr)
        +decrement_attr_level(attr)
        +generate_configuration(base)
    }
    
    "ProceduralDataset" <|-- "AlgebraDatasets"
    "BaseConfig" <|-- "AlgebraConfigs"
    "BaseCurriculum" <|-- "AlgebraCurricula"
    
    "AlgebraDatasets" <|-- "SimpleEquationsDataset"
    "AlgebraDatasets" <|-- "ComplexArithmeticDataset"
    "AlgebraDatasets" <|-- "PolynomialEquationsDataset"
    "AlgebraDatasets" <|-- "PolynomialMultiplicationDataset"
    "AlgebraDatasets" <|-- "SimpleIntegrationDataset"
    "AlgebraDatasets" <|-- "IntermediateIntegrationDataset"
    
    "AlgebraConfigs" <|-- "SimpleEquationsConfig"
    "AlgebraConfigs" <|-- "ComplexArithmeticConfig"
    "AlgebraConfigs" <|-- "PolynomialEquationsConfig"
    "AlgebraConfigs" <|-- "PolynomialMultiplicationConfig"
    "AlgebraConfigs" <|-- "SimpleIntegrationConfig"
    "AlgebraConfigs" <|-- "IntermediateIntegrationConfig"
    
    "AlgebraCurricula" <|-- "SimpleEquationsCurriculum"
    "AlgebraCurricula" <|-- "ComplexArithmeticCurriculum"
    "AlgebraCurricula" <|-- "PolynomialEquationsCurriculum" 
    "AlgebraCurricula" <|-- "PolynomialMultiplicationCurriculum"
    "AlgebraCurricula" <|-- "SimpleIntegrationCurriculum"
```

Sources: [reasoning_gym/algebra/__init__.py:1-30](), [reasoning_gym/algebra/simple_equations.py:8-10](), [reasoning_gym/algebra/complex_arithmetic.py:7-9]()

## Task Implementation Flow

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Question["Question: Find the value of x in the equation: 3 * x = 12"]
        Answer["Answer: 4"]
    end
    
    subgraph "Code Entity Space"
        Config["TaskConfig\n(e.g., SimpleEquationsConfig)"]
        Dataset["TaskDataset\n(e.g., SimpleEquationsDataset)"]
        Generator["__getitem__(idx)"]
        ScoreFunc["score_answer(answer, entry)"]
    end
    
    Config --> |"configures"| Dataset
    Dataset --> |"contains"| Generator
    Dataset --> |"contains"| ScoreFunc
    Generator --> |"generates"| Question
    Answer --> |"evaluated by"| ScoreFunc
    
    subgraph "Curriculum System"
        Curriculum["TaskCurriculum\n(e.g., SimpleEquationsCurriculum)"]
        Attributes["ScalarAttributeDefinition\n- min_terms\n- max_terms\n- min_value\n- max_value\n- operators_weights"]
    end
    
    Curriculum --> |"defines"| Attributes
    Attributes --> |"controls"| Config
```

Sources: [reasoning_gym/algebra/simple_equations.py:38-173](), [reasoning_gym/algebra/complex_arithmetic.py:32-225]()

## Implemented Tasks

The algebra module implements several task types focusing on different algebraic reasoning capabilities:

| Task Type | Description | Main Features |
|-----------|-------------|--------------|
| Simple Equations | Linear equations with one variable | Configurable term count, values, and operators |
| Complex Arithmetic | Operations with complex numbers | Addition, subtraction, multiplication, division |
| Polynomial Equations | Solving polynomial equations | Different degrees and coefficient ranges |
| Polynomial Multiplication | Multiplying polynomial expressions | Variable coefficient count and ranges |
| Simple Integration | Basic integration problems | Configurable function complexity |
| Intermediate Integration | More advanced integration tasks | Various integration techniques |

Sources: [reasoning_gym/algebra/__init__.py:1-30]()

### Simple Equations

The `SimpleEquationsDataset` generates algebraic equations with one variable to solve, such as "Find the value of x in the equation: 3 * x = 12".

```mermaid
flowchart LR
    subgraph "SimpleEquationsDataset"
        Config["SimpleEquationsConfig\n- min_terms: 2-5\n- max_terms: 5-20\n- min_value: 1-1000\n- max_value: 100-100,000,000\n- operators: +, -, *"]
        Generator["_generate_equation()\n1. Choose variable\n2. Generate terms\n3. Replace one term with variable\n4. Create full equation"]
        Evaluator["score_answer()\nCompares numeric answers"]
    end
    
    Config --> Generator
    Generator --> |"generates"| Equation["Equation: 3 * x = 12"]
    Equation --> |"has solution"| Solution["Solution: 4"]
    Solution --> Evaluator
```

Key implementation details:
- Uses sympy's Symbol class for equation generation
- Replaces one term with a variable term (can be coefficient * variable)
- Supports addition, subtraction, and multiplication operations
- Difficulty control through term count, value ranges, and operator weights

Sources: [reasoning_gym/algebra/simple_equations.py:14-173]()

### Complex Arithmetic

The `ComplexArithmeticDataset` generates problems involving operations with complex numbers, testing understanding of complex number representation and arithmetic.

```mermaid
flowchart LR
    subgraph "ComplexArithmeticDataset"
        Config["ComplexArithmeticConfig\n- min_real/max_real\n- min_imag/max_imag\n- operations: +, -, *, /\n- operations_weights"]
        Generator["__getitem__()\n1. Choose operation\n2. Generate complex numbers\n3. Calculate result"]
        Parser["parse_string_to_complex()\nConverts answer string to complex number"]
        Scorer["score_answer()\nUses exponential distance scoring"]
    end
    
    Config --> Generator
    Generator --> |"generates"| Problem["Problem: Add the complex numbers: (3 + 2i) + (1 - 4i)"]
    Problem --> |"has solution"| Solution["Solution: 4 - 2i"]
    UserAnswer["User Answer: 4-2i"] --> Parser
    Parser --> Scorer
    Solution --> Scorer
```

Key implementation details:
- Handles all four basic operations (+, -, *, /)
- For division, ensures divisor is non-zero
- Implements robust answer parsing that handles various formats
- Uses exponential distance-based scoring for partial credit

Sources: [reasoning_gym/algebra/complex_arithmetic.py:13-227]()

## Configuration and Curriculum System

The algebra tasks use the curriculum system to control difficulty progression. Each task defines multiple difficulty attributes that can be incrementally adjusted.

### Simple Equations Curriculum

```mermaid
flowchart TD
    subgraph "SimpleEquationsCurriculum"
        MinTerms["min_terms\nLevels: [2, 3, 4, 5]"]
        MaxTerms["max_terms\nLevels: [5, 10, 15, 20]"]
        MinValue["min_value\nLevels: [1, 10, 100, 1000]"]
        MaxValue["max_value\nLevels: [100, 10000, 1000000, 100000000]"]
        OpWeights["operators_weights\nLevels: [[0.4, 0.4, 0.2], [0.35, 0.35, 0.3], [0.3, 0.3, 0.4], [0.2, 0.2, 0.6]]"]
    end
    
    Curriculum["increment_attr_level(attr)\ndecrement_attr_level(attr)"] --> MinTerms
    Curriculum --> MaxTerms
    Curriculum --> MinValue
    Curriculum --> MaxValue
    Curriculum --> OpWeights
    
    MinTerms --> Config["generate_configuration()"]
    MaxTerms --> Config
    MinValue --> Config
    MaxValue --> Config
    OpWeights --> Config
```

Sources: [reasoning_gym/algebra/simple_equations.py:132-170]()

### Complex Arithmetic Curriculum

```mermaid
flowchart TD
    subgraph "ComplexArithmeticCurriculum"
        MinReal["min_real\nLevels: [-10, -100, -10000, -100000000]"]
        MaxReal["max_real\nLevels: [10, 100, 10000, 100000000]"]
        MinImag["min_imag\nLevels: [-10, -100, -10000, -100000000]"]
        MaxImag["max_imag\nLevels: [10, 100, 10000, 100000000]"]
        OpWeights["operations_weights\nLevels: [[0.4, 0.4, 0.1, 0.1], [0.25, 0.25, 0.25, 0.25], [0.2, 0.2, 0.3, 0.3], [0.1, 0.1, 0.4, 0.4]]"]
    end
    
    Curriculum["increment_attr_level(attr)\ndecrement_attr_level(attr)"] --> MinReal
    Curriculum --> MaxReal
    Curriculum --> MinImag
    Curriculum --> MaxImag
    Curriculum --> OpWeights
    
    MinReal --> Config["generate_configuration()"]
    MaxReal --> Config
    MinImag --> Config
    MaxImag --> Config
    OpWeights --> Config
```

Sources: [reasoning_gym/algebra/complex_arithmetic.py:186-224]()

## Usage Examples

### Creating and Using Simple Equations Dataset

To create a simple equations dataset:

```python
from reasoning_gym.algebra.simple_equations import SimpleEquationsConfig, SimpleEquationsDataset

# Create configuration
config = SimpleEquationsConfig(
    min_terms=2,
    max_terms=4,
    min_value=1,
    max_value=100,
    operators=("+", "-", "*"),
    operators_weights=[0.4, 0.4, 0.2],
    seed=42,
    size=10
)

# Create dataset
dataset = SimpleEquationsDataset(config)

# Get a problem
item = dataset[0]
print(item["question"])
# Example output: "Find the value of x in the equation: 3 * x = 12"

# Check answer
correct_answer = item["answer"]  # "4"
score = dataset.score_answer(student_answer, item)
```

Sources: [reasoning_gym/algebra/simple_equations.py:38-130](), [tests/test_simple_equations.py:39-115]()

### Creating and Using Complex Arithmetic Dataset

```python
from reasoning_gym.algebra.complex_arithmetic import ComplexArithmeticConfig, ComplexArithmeticDataset

# Create configuration
config = ComplexArithmeticConfig(
    min_real=-10,
    max_real=10,
    min_imag=-10,
    max_imag=10,
    operations=("+", "-", "*", "/"),
    operations_weights=[0.4, 0.4, 0.1, 0.1],
    seed=42,
    size=10
)

# Create dataset
dataset = ComplexArithmeticDataset(config)

# Get a problem
item = dataset[0]
print(item["question"])
# Example output: "Add the complex numbers: (3 + 2i) + (1 - 4i)"

# Check answer
correct_answer = item["answer"]  # "4 - 2i"
score = dataset.score_answer(student_answer, item)
```

Sources: [reasoning_gym/algebra/complex_arithmetic.py:32-183](), [tests/test_complex_arithmetic.py:10-51]()

## Applying Curriculum Learning

To create and adjust a curriculum for progressive difficulty:

```python
from reasoning_gym.algebra.simple_equations import SimpleEquationsCurriculum

# Create curriculum
curriculum = SimpleEquationsCurriculum()

# Generate base configuration
base_params = {"seed": 42, "size": 100}
config = curriculum.generate_configuration(base_params)

# Create dataset with current difficulty
dataset = SimpleEquationsDataset(config)

# Increase difficulty of specific attributes
curriculum.increment_attr_level("min_terms")
curriculum.increment_attr_level("max_terms")

# Generate new configuration with increased difficulty
harder_config = curriculum.generate_configuration(base_params)
harder_dataset = SimpleEquationsDataset(harder_config)
```

Sources: [reasoning_gym/algebra/simple_equations.py:132-170](), [tests/test_simple_equations.py:138-208]()

---

# Page: Cognition Tasks

# Cognition Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reasoning_gym/cognition/__init__.py](reasoning_gym/cognition/__init__.py)
- [reasoning_gym/cognition/color_cube_rotation.py](reasoning_gym/cognition/color_cube_rotation.py)
- [reasoning_gym/cognition/needle_data.py](reasoning_gym/cognition/needle_data.py)
- [reasoning_gym/cognition/needle_haystack.py](reasoning_gym/cognition/needle_haystack.py)
- [reasoning_gym/cognition/number_sequences.py](reasoning_gym/cognition/number_sequences.py)
- [reasoning_gym/cognition/rectangle_count.py](reasoning_gym/cognition/rectangle_count.py)
- [tests/test_color_cube_rotation.py](tests/test_color_cube_rotation.py)
- [tests/test_needle_haystack.py](tests/test_needle_haystack.py)
- [tests/test_number_sequences.py](tests/test_number_sequences.py)
- [tests/test_rectangle_count.py](tests/test_rectangle_count.py)

</details>



This page documents the cognitive reasoning tasks implemented in the Reasoning Gym. These tasks are specifically designed to test and train various cognitive abilities such as spatial reasoning, pattern recognition, visual perception, and information processing.

## Overview

The Cognition Tasks module contains procedural datasets that generate reasoning challenges requiring different cognitive capabilities. Unlike other modules that focus on specific domains like [Arithmetic Tasks](#3) or [Graph Tasks](#5), these tasks span a variety of cognitive skills including spatial manipulation, sequence completion, visual detection, and information retrieval.

```mermaid
classDiagram
    class ProceduralDataset {
        +config
        +seed
        +size
        +__getitem__(idx)
        +score_answer(answer, entry)
    }
    
    ProceduralDataset <|-- ColorCubeRotationDataset
    ProceduralDataset <|-- NeedleHaystackDataset  
    ProceduralDataset <|-- NumberSequenceDataset
    ProceduralDataset <|-- RectangleCountDataset
    ProceduralDataset <|-- FigletFontDataset
    ProceduralDataset <|-- ModuloGridDataset
    ProceduralDataset <|-- RubiksCubeDataset
    
    class ColorCubeRotationDataset {
        +__init__(config)
        +__getitem__(idx)
        +score_answer(answer, entry)
        -_generate_cube(rng)
        -_rotate_to_top(cube, from_side)
        -_generate_story(initial_state, rotations, target_side, rng)
    }
    
    class NeedleHaystackDataset {
        +__init__(config)
        +__getitem__(idx)
        +score_answer(answer, entry)
    }
    
    class NumberSequenceDataset {
        +__init__(config)
        +__getitem__(idx)
        +score_answer(answer, entry)
    }
    
    class RectangleCountDataset {
        +__init__(config)
        +__getitem__(idx)
        +score_answer(answer, entry)
    }
```

Sources: [reasoning_gym/cognition/__init__.py:1-34](), [reasoning_gym/cognition/color_cube_rotation.py:108-214](), [reasoning_gym/cognition/needle_haystack.py:76-140](), [reasoning_gym/cognition/number_sequences.py:157-211](), [reasoning_gym/cognition/rectangle_count.py:101-159]()

## Task Implementations

The module currently includes the following cognitive tasks:

| Task Name | Description | Primary Cognitive Skill |
|-----------|-------------|-------------------------|
| Color Cube Rotation | Track colors on cube faces through rotations | Spatial reasoning |
| Needle Haystack | Find specific information in large text corpus | Information retrieval |
| Number Sequences | Identify and continue numerical patterns | Pattern recognition |
| Rectangle Count | Count rectangles in ASCII grid with overlaps | Visual-spatial processing |
| Figlet Font | (Not detailed in provided code) | Text/pattern processing |
| Modulo Grid | (Not detailed in provided code) | Mathematical reasoning |
| Rubiks Cube | (Not detailed in provided code) | Complex spatial reasoning |

Sources: [reasoning_gym/cognition/__init__.py:5-11]()

### Color Cube Rotation

The Color Cube Rotation task tests spatial reasoning by tracking the positions of colors on a cube as it undergoes a series of rotations.

```mermaid
flowchart TD
    subgraph "Code Components"
        Cube["Cube class"]
        Color["Color enum"]
        Side["Side enum"]
        Rotate["Rotation methods"]
    end
    
    subgraph "Task Generation"
        InitCube["Initial cube state"]
        Rotations["Random rotations"]
        Query["Target side query"]
        Story["Generate story"]
    end
    
    Cube --> InitCube
    Color --> InitCube
    Side --> InitCube
    Rotate --> Rotations
    
    InitCube --> Rotations
    Rotations --> Query
    InitCube --> Story
    Rotations --> Story
    Query --> Story
    
    Story --> Output["Task question text"]
    Query --> Solution["Correct color for target side"]
```

#### Implementation Details

1. **Cube Model**: A cube with 6 sides (TOP, RIGHT, FRONT, LEFT, BACK, BOTTOM), each assigned a different color
2. **Rotation Operations**: Five rotation methods track how colors move when a side is rotated to the top
3. **Task Generation**:
   - Create a cube with randomly assigned colors
   - Apply a series of rotations (1-3 by default)
   - Ask for the color of a specific side after rotations

Example task:
```
A cube has:
- a red top side
- a green right side
- a blue front side
- a yellow left side
- a white back side
- a orange bottom side

The cube is rotated so that the side which was before at the front is now at the top.
Then the cube is rotated to bring the right side to the top.

What is now the color of the bottom side of the cube?
Provide only the color as your final answer.
```

The scoring system awards 1.0 for the correct color and 0.01 for any incorrect answer.

Sources: [reasoning_gym/cognition/color_cube_rotation.py:10-91](), [reasoning_gym/cognition/color_cube_rotation.py:108-214](), [tests/test_color_cube_rotation.py:14-92]()

### Needle Haystack

The Needle Haystack task tests information retrieval by generating a large number of statements and requiring the model to find a specific piece of information.

```mermaid
flowchart TD
    subgraph "Data Sources"
        Names["NAMES array"]
        Verbs["VERBS array"]
        Subjects["SUBJECTS array"]
    end
    
    subgraph "Generation Process"
        Generator["generate_unique_triplets function"]
        Haystack["Statements text"]
        Needle["Selected needle statement"]
        Question["Question generation"]
    end
    
    Names --> Generator
    Verbs --> Generator
    Subjects --> Generator
    
    Generator --> Haystack
    Generator --> Needle
    Needle --> Question
    
    Haystack --> Task["Full task text"]
    Question --> Task
```

#### Implementation Details

1. **Data Generation**:
   - Uses predefined lists of names (2740), verbs (123), and subjects (550)
   - Generates n unique triplets (name, verb, subject) using memory-efficient indexing
   - Selects one triplet as the "needle"

2. **Task Generation**:
   - Creates a "haystack" of statements in the form "Name verb subject."
   - Adds a question asking about the needle (e.g., "Who loves cats?")
   - Response should be the name from the needle statement

3. **Scalability**:
   - Designed to handle very large statement counts (up to 500,000 tested)
   - Memory-efficient implementation avoids generating the full Cartesian product

Example task (simplified):
```
Aaran loves the color red. Aaren adores dogs. Aaron cherishes playing soccer...
[many more statements]

Who cherishes playing soccer? Reply only with a name.
```

Sources: [reasoning_gym/cognition/needle_haystack.py:29-73](), [reasoning_gym/cognition/needle_haystack.py:76-140](), [tests/test_needle_haystack.py:10-97]()

### Number Sequences

The Number Sequence task tests pattern recognition by generating sequences following mathematical patterns that must be identified to predict the next number.

```mermaid
flowchart LR
    subgraph "Pattern Components"
        Operation["Operation enum"]
        PatternRule["PatternRule class"]
        PatternGenerator["PatternGenerator class"]
    end
    
    subgraph "Task Flow"
        ComplexityChoice["Choose complexity level"]
        RuleGeneration["Generate pattern rule"]
        SequenceGeneration["Generate number sequence"]
        FinalTerm["Compute answer term"]
    end
    
    Operation --> PatternRule
    PatternRule --> PatternGenerator
    
    PatternGenerator --> ComplexityChoice
    ComplexityChoice --> RuleGeneration
    RuleGeneration --> SequenceGeneration
    SequenceGeneration --> FinalTerm
    
    SequenceGeneration --> Output["Visible sequence task"]
    FinalTerm --> Answer["Correct next number"]
```

#### Implementation Details

1. **Pattern System**:
   - `Operation` enum defines operations (ADD, MULTIPLY, SQUARE, etc.)
   - `PatternRule` class implements composable rules with parameters
   - `PatternGenerator` creates rules with configurable complexity

2. **Task Generation**:
   - Generate a pattern rule (e.g., "add 3 then double")
   - Create a sequence following the rule (e.g., 2, 5, 10, 23, 50)
   - Present all but the last term, asking for the next value

3. **Complexity Levels**:
   - Simple: Single operation (e.g., "add 2" -> 2, 4, 6, 8)
   - Complex: Multiple operations (e.g., "square then add 3" -> 1, 4, 19, 84)

Example task:
```
2, 5, 10, 23, 50, ?
```

The curriculum allows adjustment of pattern complexity, number range, and sequence length.

Sources: [reasoning_gym/cognition/number_sequences.py:12-155](), [reasoning_gym/cognition/number_sequences.py:157-211](), [tests/test_number_sequences.py:12-116]()

### Rectangle Count

The Rectangle Count task tests visual-spatial processing by presenting ASCII grids containing rectangles and asking for the total count, including overlapping figures.

```mermaid
flowchart TD
    subgraph "Implementation Components"
        DrawFunction["draw_rectangles_with_overlap function"]
        GridGeneration["ASCII grid generation"]
        OverlapHandling["Overlap detection and rendering"]
    end
    
    subgraph "Task Generation"
        TargetCount["Choose target rectangle count"]
        GenerateGrid["Generate rectangle grid"]
        FormatTask["Format as counting task"]
    end
    
    DrawFunction --> OverlapHandling
    DrawFunction --> GridGeneration
    
    TargetCount --> GenerateGrid
    GenerateGrid --> FormatTask
    
    FormatTask --> Output["Rectangle counting task"]
    GenerateGrid --> Answer["Correct rectangle count"]
```

#### Implementation Details

1. **Grid Generation**:
   - Creates an ASCII grid with configurable width and height
   - Draws rectangles with boundaries using '#' characters
   - Represents overlapping sections with '█' characters
   - Ensures no area has more than 2 overlapping rectangles

2. **Task Generation**:
   - Generates a grid with target number of rectangles (1-10 by default)
   - Presents the grid and asks user to count all distinct rectangles
   - Scoring allows partial credit for close answers

Example task:
```
Your task is to count how many rectangles are present in an ASCII grid.

Single rectangles are outlined with a '#', overlapping rectangles (max 2) are shown with '█'.

Your output should be a single number, representing the total count of rectangles.

Now, it's your turn. How many rectangles do you see in the grid below?
[ASCII grid with rectangles]
```

Sources: [reasoning_gym/cognition/rectangle_count.py:23-82](), [reasoning_gym/cognition/rectangle_count.py:101-159](), [tests/test_rectangle_count.py:10-51]()

## Curriculum System Integration

Each cognitive task integrates with the Reasoning Gym's curriculum system, enabling progressive difficulty adjustment through defined attributes.

```mermaid
classDiagram
    class BaseCurriculum {
        +_define_attributes()
        +increment_attr_level(attr)
        +decrement_attr_level(attr)
        +generate_configuration(base)
    }
    
    BaseCurriculum <|-- ColorCubeRotationCurriculum
    BaseCurriculum <|-- NeedleHaystackCurriculum
    BaseCurriculum <|-- NumberSequenceCurriculum
    BaseCurriculum <|-- RectangleCountCurriculum
    
    class ColorCubeRotationCurriculum {
        +__init__()
        "rotations" attribute with levels [1,5,10,50,100]
    }
    
    class NeedleHaystackCurriculum {
        +__init__()
        "num_statements" attribute with levels [10,100,500,1000]
    }
    
    class NumberSequenceCurriculum {
        +__init__()
        "terms" attribute with levels [4,8,12,16]
        "max_complexity" attribute with levels [2,3,4,5]
        "min_value" attribute with levels [-100,-500,-1000,-10000]
        "max_value" attribute with levels [100,500,1000,10000]
    }
    
    class RectangleCountCurriculum {
        +__init__()
        "max_rectangles" attribute with levels [5,10,15,20,25]
    }
```

Each curriculum class defines specific attributes that control task difficulty:

| Task | Primary Attribute | Difficulty Levels | Description |
|------|-------------------|-------------------|-------------|
| Color Cube Rotation | rotations | [1,5,10,50,100] | Number of rotations to perform on the cube |
| Needle Haystack | num_statements | [10,100,500,1000] | Number of statements in the haystack |
| Number Sequence | max_complexity | [2,3,4,5] | Maximum number of operations to combine |
| Rectangle Count | max_rectangles | [5,10,15,20,25] | Number of rectangles in the grid |

The curriculum system allows incremental difficulty progression through the `increment_attr_level()` and `decrement_attr_level()` methods, making these tasks suitable for progressive training regimes.

Sources: [reasoning_gym/cognition/color_cube_rotation.py:216-230](), [reasoning_gym/cognition/needle_haystack.py:142-156](), [reasoning_gym/cognition/number_sequences.py:214-245](), [reasoning_gym/cognition/rectangle_count.py:162-175]()

## Task Registration

Each cognitive task is registered with the Reasoning Gym factory system, making it accessible through the standard dataset creation interface.

Example of creating a cognitive task dataset:

```python
from reasoning_gym import create_dataset

# Create a Color Cube Rotation dataset with 100 examples
cube_dataset = create_dataset("color_cube_rotation", seed=42, size=100)

# Create a Needle Haystack dataset with 50 examples and 1000 statements each
haystack_dataset = create_dataset(
    "needle_haystack", 
    seed=42, 
    size=50, 
    min_num_statements=1000, 
    max_num_statements=1000
)

# Retrieve and use a task
task = cube_dataset[0]
question = task["question"]
correct_answer = task["answer"]
```

Each cognitive task implements a `score_answer()` method that evaluates model responses and provides appropriate reward signals for reinforcement learning.

Sources: [reasoning_gym/cognition/color_cube_rotation.py:233](), [reasoning_gym/cognition/needle_haystack.py:160](), [reasoning_gym/cognition/number_sequences.py:248](), [reasoning_gym/cognition/rectangle_count.py:177]()

---

# Page: Logic Tasks

# Logic Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reasoning_gym/logic/__init__.py](reasoning_gym/logic/__init__.py)
- [reasoning_gym/logic/circuit_logic.py](reasoning_gym/logic/circuit_logic.py)
- [reasoning_gym/logic/propositional_logic.py](reasoning_gym/logic/propositional_logic.py)
- [tests/test_circuit_logic.py](tests/test_circuit_logic.py)
- [tests/test_propositional_logic.py](tests/test_propositional_logic.py)

</details>



This page documents the logic-based reasoning tasks in the Reasoning Gym framework. Logic tasks focus on evaluating an agent's ability to reason through propositional logic, circuit logic, syllogisms, and other logic puzzles. These tasks provide a test of formal logical reasoning capabilities essential for robust AI systems.

## Overview of Logic Tasks

The Reasoning Gym provides several logic task datasets, each focusing on different aspects of logical reasoning:

```mermaid
graph TD
    Logic["Logic Tasks Module"] --> PropositionalLogic["PropositionalLogicDataset"]
    Logic --> CircuitLogic["CircuitLogicDataset"]
    Logic --> KnightsKnaves["KnightsKnavesDataset"]
    Logic --> Syllogisms["SyllogismDataset"]
    Logic --> Zebra["ZebraDataset"]
    Logic --> AliceInWonderland["AliceInWonderlandDataset"]
    Logic --> SelfReference["SelfReferenceDataset"]
    
    PropositionalLogic --- PropConfig["PropositionalLogicConfig"]
    PropositionalLogic --- PropCurriculum["PropositionalLogicCurriculum"]
    
    CircuitLogic --- CircuitConfig["CircuitLogicConfig"]
    CircuitLogic --- CircuitCurriculum["CircuitLogicCurriculum"]
    
    class PropositionalLogic,CircuitLogic primaryTasks;
    classDef primaryTasks stroke-width:3px;
```

Sources: [reasoning_gym/logic/__init__.py:4-36]()

Each logic task follows the standard Reasoning Gym pattern with three main components:
- A dataset class implementing the ProceduralDataset interface
- A configuration class to control task generation parameters
- A curriculum class to define difficulty progression

The most extensively implemented logic tasks are the Propositional Logic and Circuit Logic datasets, which we'll explore in detail.

## Propositional Logic Tasks

The Propositional Logic dataset generates logical reasoning problems where a model must infer valid conclusions from a set of logical premises.

```mermaid
flowchart LR
    subgraph "PropositionalLogicDataset Flow"
        Config["PropositionalLogicConfig
        - min/max_vars
        - min/max_statements
        - min/max_complexity"]
        -->
        PremiseGen["_generate_premises()
        Create logical premises"]
        -->
        ConclusionFind["_find_valid_conclusion()
        Find true conclusion"]
        -->
        TaskGen["Task Generation
        Format question with premises"]
        -->
        Scoring["score_answer()
        Validate conclusion"]
    end
```

Sources: [reasoning_gym/logic/propositional_logic.py:176-234](), [reasoning_gym/logic/propositional_logic.py:308-341]()

### Implementation Details

The propositional logic implementation centers around the `Expression` class, which represents a logical expression tree:

```mermaid
classDiagram
    class Expression {
        +operator: Optional[Operator]
        +left: Any
        +right: Optional[Any]
        +evaluate(assignments)
        +simplify()
        +from_string(expr)
    }
    
    class Operator {
        <<enum>>
        AND: "∧"
        OR: "∨" 
        NOT: "¬"
        IMPLIES: "→"
        IFF: "↔"
    }
    
    Expression --> Operator: uses
    Expression --> Expression: left/right can be
```

Sources: [reasoning_gym/logic/propositional_logic.py:58-66](), [reasoning_gym/logic/propositional_logic.py:108-175]()

The dataset generates logic problems through the following process:

1. Generate random variables (P, Q, R, etc.)
2. Create logical premises using these variables
3. Find a valid conclusion that follows from the premises
4. Format as a question with the premises listed

### Configuration and Curriculum

The propositional logic tasks can be configured with:

| Parameter | Description | Default |
|-----------|-------------|---------|
| min_vars / max_vars | Range of variables to use | 2 / 4 |
| min_statements / max_statements | Range of premise statements | 2 / 4 |
| min_complexity / max_complexity | Range of expression complexity | 1 / 3 |

The curriculum defines 5 difficulty levels for each attribute:

```mermaid
graph TD
    subgraph "PropositionalLogicCurriculum"
        Vars["Variables
        Levels: [2,4,6,8,10]"]
        
        Statements["Statements
        Levels: [2,4,6,8,10]"]
        
        Complexity["Complexity
        Levels: [1,2,3,4,5]"]
    end
```

Sources: [reasoning_gym/logic/propositional_logic.py:344-371]()

### Example Task and Scoring

A typical propositional logic task presents a set of premises and asks for a valid conclusion:

```
The following question is a propositional logic reasoning question.

Given:
1. (P ∨ Q) → R.
2. P ∧ ¬R.

What can we conclude from the above statements?
```

The answer is scored by:
1. Parsing the provided answer into an `Expression`
2. Checking if it's a valid conclusion from the premises using truth tables
3. Checking that it's not a trivial tautology

Sources: [reasoning_gym/logic/propositional_logic.py:308-341]()

## Circuit Logic Tasks

The Circuit Logic dataset generates digital logic circuit problems where a model must determine the output of a circuit given specific input values.

```mermaid
flowchart TD
    subgraph "CircuitLogicDataset Flow"
        Config["CircuitLogicConfig
        - min/max_terms
        - min/max_inputs
        - neg_prob"]
        -->
        TermGen["Term Generation
        Create circuit terms with gates"]
        -->
        CircuitDraw["Circuit Visualization
        Generate ASCII circuit"]
        -->
        Evaluation["Circuit Evaluation
        Calculate output for inputs"]
        -->
        TaskGen["Task Generation
        Format with circuit diagram"]
    end
```

Sources: [reasoning_gym/logic/circuit_logic.py:81-398]()

### Circuit Representation

The circuit logic tasks represent circuits visually using ASCII art diagrams, making them parseable by language models:

```mermaid
graph LR
    subgraph "Circuit Components"
        Inputs["Input Variables
        A, B, C, ..."]
        
        Gates["Logic Gates
        - AND (&)
        - NAND (↑)
        - XOR (⊕)
        - NOT (>o)"]
        
        FinalGate["Output Gate
        - OR (+)
        - NOR (↓)
        - XOR (⊕)
        - AND (&)"]
        
        Inputs --> Gates
        Gates --> FinalGate
        FinalGate --> Output["Binary Output
        0 or 1"]
    end
```

Sources: [reasoning_gym/logic/circuit_logic.py:357-377]()

### Circuit Generation and Drawing

The circuit generation process:

1. Generate terms with internal gates (AND, NAND, XOR)
2. Choose a final output gate (OR, NOR, XOR, AND)
3. Create a detailed ASCII drawing of the circuit
4. Generate random binary input values
5. Evaluate the circuit to determine the correct output

The ASCII drawing uses specially defined characters to create wires and connections:

```
VERT = "│"
HORIZ = "─"
RBRANCH = "├"
LUP = "┘"
LDOWN = "┐"
RUP = "└"
RDOWN = "┌"
```

Sources: [reasoning_gym/logic/circuit_logic.py:8-16](), [reasoning_gym/logic/circuit_logic.py:134-316]()

### Configuration and Curriculum

The circuit logic tasks can be configured with:

| Parameter | Description | Default |
|-----------|-------------|---------|
| min_terms / max_terms | Range of terms (sub-expressions) | 3 / 5 |
| min_inputs / max_inputs | Range of inputs per term | 2 / 4 |
| neg_prob | Probability of negated inputs | 0.3 |
| allow_reuse | Whether inputs can be reused | True |

The curriculum defines 5 difficulty levels for terms and inputs:

```mermaid
graph TD
    subgraph "CircuitLogicCurriculum"
        Terms["Terms
        Levels: [3,5,10,20,30]"]
        
        Inputs["Inputs
        Levels: [2,4,6,8,10]"]
    end
```

Sources: [reasoning_gym/logic/circuit_logic.py:411-433]()

### Example Task and Scoring

A circuit logic task presents an ASCII diagram of a circuit with input values and asks for the output:

```
Below is a randomly generated logic circuit.

A: ─────┐
        └─────>o───&&&──┐
B: ───────────────&&&──┘───++++── OUT

Legend for gates:
&&: AND
>o: Negate
++: OR

Given the following input assignments:
  A = 1
  B = 0

What is the final output?
```

The answer is scored by exact match with the correct output (0 or 1).

Sources: [reasoning_gym/logic/circuit_logic.py:400-408]()

## Other Logic Tasks

The logic module includes several other logic-based reasoning tasks:

1. **Knights and Knaves**: Logic puzzles where some characters always tell the truth and others always lie

2. **Syllogisms**: Classical syllogistic reasoning tasks (e.g., "All A are B, Some B are C, therefore...")

3. **Zebra Puzzles**: Logic grid puzzles requiring deduction from a set of clues

4. **Alice in Wonderland**: Logic puzzles inspired by Lewis Carroll's work

5. **Self-Reference**: Problems involving self-referential statements

These task datasets follow the same pattern as the main logic tasks, with configuration classes, dataset classes, and curriculum classes.

Sources: [reasoning_gym/logic/__init__.py:5-11]()

## Integration with Reasoning Gym

The logic tasks are registered with the Reasoning Gym factory system using the `register_dataset` function:

```mermaid
flowchart LR
    Register["register_dataset()"] --> Factory["Factory"]
    Factory -->|"create_dataset('propositional_logic')"| PropositionalLogicDataset
    Factory -->|"create_dataset('circuit_logic')"| CircuitLogicDataset
    
    PropositionalLogicConfig --> PropositionalLogicDataset
    PropositionalLogicCurriculum --> PropositionalLogicDataset
    
    CircuitLogicConfig --> CircuitLogicDataset  
    CircuitLogicCurriculum --> CircuitLogicDataset
```

Sources: [reasoning_gym/logic/propositional_logic.py:374](), [reasoning_gym/logic/circuit_logic.py:436]()

This registration allows the logic tasks to be created through the standard factory pattern used throughout the Reasoning Gym framework.

---

# Page: ARC Tasks

# ARC Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reasoning_gym/arc/__init__.py](reasoning_gym/arc/__init__.py)
- [reasoning_gym/arc/arc_1d.py](reasoning_gym/arc/arc_1d.py)
- [reasoning_gym/arc/arc_1d_tasks.py](reasoning_gym/arc/arc_1d_tasks.py)
- [reasoning_gym/arc/arc_agi.py](reasoning_gym/arc/arc_agi.py)
- [tests/test_arc_1d.py](tests/test_arc_1d.py)
- [tests/test_arc_1d_tasks.py](tests/test_arc_1d_tasks.py)
- [tests/test_arc_agi.py](tests/test_arc_agi.py)

</details>



This document covers the Abstraction and Reasoning Corpus (ARC) task implementations in the Reasoning Gym framework. ARC tasks are designed to test abstract reasoning capabilities, requiring the identification of patterns and rules from examples. The implementations here provide procedurally generated variants of ARC tasks that can be used for training and evaluating language models on visual pattern recognition skills.

## Architecture Overview

The ARC module provides three distinct implementations:

1. **Arc1D** - A one-dimensional variant of ARC tasks, operating on arrays of integers
2. **ArcAgi** - An implementation based on the original ARC dataset with augmentations
3. **ReArc** - A reimplementation of ARC tasks (not detailed in this document)

Each implementation follows the standard Reasoning Gym pattern of dataset, configuration, and curriculum classes.

```mermaid
classDiagram
    class ProceduralDataset {
        +config
        +seed
        +size
        +__getitem__(idx)
        +score_answer(answer, entry)
    }
    
    class Arc1DDataset {
        +ARC_1D_TASKS
        +task_names
    }
    
    class ArcAgiDataset {
        +board_format_opts
        +_prompt_templates
        +_tasks
    }
    
    class Arc1DConfig {
        +min_size: int
        +max_size: int
        +num_train: int
        +seed: Optional[int]
        +size: int
    }
    
    class ArcAgiConfig {
        +use_train: bool
        +use_eval: bool
        +board_format_opts
        +rotations: list[str]
        +mirrors: list[str]
        +use_color_permutation: bool
    }
    
    class BaseCurriculum {
        +_define_attributes()
        +increment_attr_level(attr)
        +decrement_attr_level(attr)
        +generate_configuration(base)
    }
    
    class Arc1DCurriculum {
        +size attribute
    }
    
    class ArcAgiCurriculum {
        +rotations_weights attribute
        +mirrors_weights attribute
    }
    
    ProceduralDataset <|-- Arc1DDataset
    ProceduralDataset <|-- ArcAgiDataset
    
    Arc1DDataset --> Arc1DConfig : uses
    ArcAgiDataset --> ArcAgiConfig : uses
    
    BaseCurriculum <|-- Arc1DCurriculum
    BaseCurriculum <|-- ArcAgiCurriculum
    
    Arc1DCurriculum --> Arc1DConfig : generates
    ArcAgiCurriculum --> ArcAgiConfig : generates
```

Sources: [reasoning_gym/arc/__init__.py:1-15](), [reasoning_gym/arc/arc_1d.py:12-138](), [reasoning_gym/arc/arc_agi.py:22-264]()

## Arc1D Dataset

Arc1D implements one-dimensional variants of ARC tasks, based on work by Ilya Sheprut. These tasks operate on arrays of integers (0-9) and test various pattern manipulation operations.

### Configuration and Generation

Arc1D tasks are configured using the `Arc1DConfig` class, which controls:

- `min_size` and `max_size`: The dimensions of the arrays (default 10-30)
- `num_train`: Number of training examples to generate (default 3)
- `seed`: For reproducibility
- `size`: Number of dataset items to generate

```mermaid
flowchart TD
    subgraph "Arc1D Task Generation"
        config["Arc1DConfig"]
        rng["Random(seed+idx)"]
        task["Select random task"]
        examples["Generate training examples"]
        test["Generate test example"]
        format["Format question and answer"]
        
        config --> rng
        rng --> task
        task --> examples
        task --> test
        examples --> format
        test --> format
    end
    
    subgraph "Example Arc1D Task"
        q["Question:
        Find the rule that maps input to output...
        
        Example 1:
        Input: 0 0 1 1 0 0...
        Output: 0 0 0 0 1 1...
        
        Input:
        0 0 1 1 0 1 0 0..."]
        
        a["Answer:
        0 0 0 0 1 1 1 0..."]
    end
    
    format --> q
    q --> a
```

Sources: [reasoning_gym/arc/arc_1d.py:12-116](), [tests/test_arc_1d.py:8-56]()

### Task Types

Arc1D includes over 80 different task types, each implementing a specific pattern transformation. These include:

| Category | Task Examples | Description |
|----------|---------------|-------------|
| Movement | `move_npix_*` | Move blocks by N pixels (with variants for direction, wrapping) |
| Gravity | `gravity_*` | Attract elements to one side of the array |
| Reflection | `reflect_*` | Mirror or reflect elements around points or axes |
| Sorting | `sort_*` | Order elements by size or other properties |
| Fill | `fill_*` | Fill spaces between elements |
| Color | `color_*`, `recolor_*` | Change colors based on rules |
| Pattern | `repeat_pattern_*` | Generate or complete patterns |

Each task function generates both the input array and the expected output after applying the transformation rule.

Sources: [reasoning_gym/arc/arc_1d_tasks.py:5-1222](), [tests/test_arc_1d_tasks.py:42-122]()

### Task Presentation

The Arc1D dataset presents tasks to models in a text format:

```
Find the common rule that maps an input grid to an output grid, given the examples below.

Example 1:
Input:  0 0 1 1 0 0 ...
Output: 0 0 0 0 1 1 ...

Example 2:
Input:  0 1 0 1 0 0 ...
Output: 0 0 0 1 0 1 ...

Below is a test input grid. Predict the corresponding output grid by applying the rule you found.
Describe how you derived the rule and your overall reasoning process in detail before you submit your answer.
Your final answer should be just the test output grid itself.

Input:
0 0 1 1 0 1 0 0 ...
```

Models must discover the underlying rule and provide the correct output sequence.

Sources: [reasoning_gym/arc/arc_1d.py:85-99]()

## ArcAgi Dataset

The ArcAgi dataset implements tasks from the original Abstraction and Reasoning Corpus, using the arckit library. Unlike Arc1D, these tasks use 2D grids of colored cells.

### Configuration and Augmentations

ArcAgi tasks can be configured with various augmentations to increase diversity:

- **Rotations**: 90°, 180°, 270° rotations of the original grids
- **Mirrors**: Horizontal, vertical, diagonal, counterdiagonal reflections
- **Color permutations**: Remapping of colors while preserving patterns
- **Example order**: Shuffling the order of examples

These augmentations make the tasks more challenging and test the model's ability to recognize patterns regardless of orientation or coloring.

```mermaid
flowchart TD
    subgraph "ArcAgi Task Generation"
        config["ArcAgiConfig"]
        select["Select random ARC task"]
        augment["Create augmentation function"]
        apply["Apply augmentations to examples"]
        format["Format grid presentation"]
        
        config --> select
        config --> augment
        select --> apply
        augment --> apply
        apply --> format
    end
    
    subgraph "Augmentation Functions"
        rot["Rotations
        - identity
        - rot90
        - rot180
        - rot270"]
        
        mirror["Mirrors
        - identity
        - hmirror
        - vmirror
        - dmirror
        - cmirror"]
        
        color["Color Permutation
        - shuffle color table"]
        
        compositeFn["Composite Augmentation Function"]
        
        rot --> compositeFn
        mirror --> compositeFn
        color --> compositeFn
    end
    
    augment --> compositeFn
```

Sources: [reasoning_gym/arc/arc_agi.py:59-155](), [tests/test_arc_agi.py:65-132]()

### Task Format and Presentation

ArcAgi tasks present 2D grids of colored cells in a formatted text representation. The dataset includes:

1. Several example input/output grid pairs
2. A test input grid
3. The expected test output grid (for evaluation)

Grid formatting options control how the 2D grids are rendered as text.

Example task presentation:
```
Example 1:
Input grid:
0 0 5 0
0 5 5 5
0 0 5 0
0 0 0 0

Output grid:
0 0 2 0
0 2 2 2
0 0 2 0
0 0 0 0

Input grid:
...
```

Sources: [reasoning_gym/arc/arc_agi.py:177-194](), [tests/test_arc_agi.py:39-63]()

## Task Scoring and Evaluation

Both Arc1D and ArcAgi implement scoring mechanisms to evaluate model responses:

### Arc1D Scoring

Arc1D scoring compares the model's answer to the expected output sequence, with:
- Exact match: 1.0 score
- Partial match (answer contained in response): >0.5 score
- Incorrect answer: 0.0 score

Sources: [tests/test_arc_1d.py:94-110]()

### ArcAgi Scoring

ArcAgi scoring parses the model's answer to extract the predicted grid:
- Exact grid match: 1.0 score
- Valid grid format but incorrect: 0.05 score
- Invalid format: 0.0 score

Sources: [reasoning_gym/arc/arc_agi.py:214-226](), [tests/test_arc_agi.py:135-153]()

## Curriculum Learning for ARC Tasks

Both Arc1D and ArcAgi implementations include curriculum learning capabilities, allowing gradual adjustment of task difficulty.

### Arc1D Curriculum

The Arc1D curriculum adjusts the `size` attribute, progressing from smaller grids (level 1: 10x10) to larger grids (level 4: 10x100):

| Level | Min Size | Max Size | Description |
|-------|----------|----------|-------------|
| 1 | 10 | 10 | Fixed small size |
| 2 | 10 | 25 | Small to medium |
| 3 | 10 | 50 | Small to large |
| 4 | 10 | 100 | Small to very large |

Sources: [reasoning_gym/arc/arc_1d.py:119-134](), [tests/test_arc_1d.py:148-186]()

### ArcAgi Curriculum

The ArcAgi curriculum adjusts two attributes:

1. **rotation_weights**: Controls the probability of different rotations
2. **mirrors_weights**: Controls the probability of different mirror transformations

Higher levels progressively decrease the probability of identity transformations (no change) and increase the probability of more complex transformations, making the tasks more challenging.

Sources: [reasoning_gym/arc/arc_agi.py:229-261](), [tests/test_arc_agi.py:203-245]()

## Integration with Reasoning Gym

Both Arc datasets are registered with the Reasoning Gym factory system, making them available for evaluation and training:

```python
register_dataset(DATASET_NAME, Arc1DDataset, Arc1DConfig, Arc1DCurriculum)
register_dataset(DATASET_NAME, ArcAgiDataset, ArcAgiConfig, ArcAgiCurriculum)
```

This allows them to be created using the factory pattern:

```python
from reasoning_gym.factory import create_dataset

# Create Arc1D dataset
arc1d_dataset = create_dataset("arc_1d", min_size=10, max_size=20, num_train=3)

# Create ArcAgi dataset
arcagi_dataset = create_dataset("arc_agi", use_train=True, use_eval=True)
```

Sources: [reasoning_gym/arc/arc_1d.py:138](), [reasoning_gym/arc/arc_agi.py:264]()

## Conclusion

The ARC tasks in Reasoning Gym provide a way to test abstract pattern recognition and reasoning capabilities in language models. With both 1D and 2D implementations, curriculum learning, and extensive configuration options, they offer a versatile set of benchmarks for evaluating and improving model performance on abstract reasoning tasks.

---

# Page: Code Tasks

# Code Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/codeio/.gitignore](notebooks/codeio/.gitignore)
- [notebooks/codeio/PreprocessCode.ipynb](notebooks/codeio/PreprocessCode.ipynb)
- [notebooks/codeio/ReformatAndFilter.ipynb](notebooks/codeio/ReformatAndFilter.ipynb)
- [reasoning_gym/code/__init__.py](reasoning_gym/code/__init__.py)
- [reasoning_gym/code/codeio.py](reasoning_gym/code/codeio.py)
- [reasoning_gym/data/codeio.jsonl.gz](reasoning_gym/data/codeio.jsonl.gz)
- [tests/test_codeio.py](tests/test_codeio.py)

</details>



This page documents the code-related reasoning tasks in Reasoning Gym, which test a model's ability to understand, interpret, and reason about code execution without requiring it to write code. Currently, the framework includes the CodeIO dataset, which presents tasks requiring models to predict either inputs or outputs for given code snippets.

## Overview

The Code Tasks module contains datasets that evaluate language models on code comprehension and execution reasoning. These tasks focus on the model's ability to understand code logic and predict execution results rather than generating new code.

```mermaid
graph TD
    subgraph "Code Tasks Module Structure"
        CodeModule["reasoning_gym/code"]
        CodeIO["CodeIO Dataset"]
        BF["BF Dataset"]
        
        CodeModule --> CodeIO
        CodeModule --> BF
    end
    
    subgraph "Task Types"
        Input2Output["Input → Output Prediction"]
        Output2Input["Output → Input Prediction"]
        
        CodeIO --> Input2Output
        CodeIO --> Output2Input
    end
```

Sources: [reasoning_gym/code/__init__.py:1-15]()

## CodeIO Dataset

The CodeIO dataset challenges language models to predict either the output of a function given specific inputs or to generate valid inputs that would produce a specified output. Each task includes a natural language description, input/output specifications, a reference code snippet, and either input data or expected output data.

```mermaid
classDiagram
    class CodeIODataset {
        +config: CodeIOConfig
        +seed: int
        +size: int
        +__getitem__(idx): dict
        +score_answer(answer, entry): float
        -_generate_io_pair(main_code, input_generator_code, rng)
        -_json_to_tree(data, label)
        -_compute_json_similarity(json1, json2)
        -_score_answer_json(answer_json, oracle_json, max_score)
    }
    
    class CodeIOConfig {
        +seed: int
        +size: int
        +input_prediction_probability: float
        +difficulty: int
        +validate()
    }
    
    class CodeIOCurriculum {
        +_define_attributes()
        +increment_attr_level(attr)
        +decrement_attr_level(attr)
        +generate_configuration(base)
    }
    
    CodeIODataset --> CodeIOConfig : "uses"
    CodeIOCurriculum --> CodeIOConfig : "configures"
```

Sources: [reasoning_gym/code/codeio.py:52-271]()

### Task Structure

Each CodeIO task is structured as a prompt that requires the model to reason about code. Tasks fall into two categories:

1. **Output Prediction**: Given input values, predict what the code will output
2. **Input Prediction**: Given expected output, predict valid input values that would produce it

The choice between these task types is controlled by the `input_prediction_probability` configuration parameter.

```mermaid
graph TD
    subgraph "CodeIO Task Structure"
        TaskDescription["Task Description"]
        InputOutputSpec["Input/Output Specification"]
        ReferenceSample["Reference Code Sample"]
        
        TaskDescription --> Prompt
        InputOutputSpec --> Prompt
        ReferenceSample --> Prompt
        
        subgraph "Task Types"
            InputData["Input Data"] --> OutputPrediction["Output Prediction Task"]
            OutputData["Output Data"] --> InputPrediction["Input Prediction Task"]
        end
        
        InputData --> Prompt
        OutputData --> Prompt
        Prompt --> Task["Final Task"]
    end
```

Sources: [reasoning_gym/code/codeio.py:13-51](), [reasoning_gym/code/codeio.py:115-145]()

### Example Prompts

The CodeIO dataset uses two prompt templates:

1. **Output Prediction Template**:
   ```
   You are given a question that requires some input and output variables as follows:
   
   {task_description}
   
   The input and output requirements are as follows:
   
   {input_output_spec}
   
   Given the following input:
   
   {input_data}
   
   Can you predict the output without writing any code? Please think and then provide the exact output in the form of a JSON object as your final answer. The keys and values of the object should strictly match the output requirement as specified.
   
   Tip: Here is a reference code snippet for this question. You can refer to this code to guide your reasoning but not copy spans of code directly.
   
   {reference_code}
   ```

2. **Input Prediction Template**:
   ```
   You are given a question that requires some input and output variables as follows:
   
   {task_description}
   
   The input and output requirements are as follows:
   
   {input_output_spec}
   
   Given the following output:
   
   {output_data}
   
   Can you predict a feasible input without writing any code? Please reason and put your final answer in the form of a JSON object, even if the there is only one input variable, with keys strictly matching the input variables' names as specified.
   
   Tip: Here is a reference code snippet for this question. You can refer to this code to guide your reasoning but not copy spans of code directly.
   
   {reference_code}
   ```

Sources: [reasoning_gym/code/codeio.py:13-51]()

## Implementation Details

### Task Generation Process

The CodeIO dataset generation follows this process:

```mermaid
flowchart TD
    subgraph "Task Generation Process"
        Config["CodeIOConfig"]
        JsonlData["JSONL Dataset\n(codeio.jsonl.gz)"]
        
        Config --> |"configures"| Dataset["CodeIODataset"]
        JsonlData --> |"loaded into"| Dataset
        
        Dataset --> |"generates"| Task["Task Item"]
        
        subgraph "Task Item Generation"
            RNG["Random Number Generator\n(seeded)"]
            JsonEntry["Random JSON Entry"]
            MainCode["Reference Code"]
            InputGenCode["Input Generator Code"]
            
            RNG --> |"selects"| JsonEntry
            JsonEntry --> |"extracts"| MainCode
            JsonEntry --> |"extracts"| InputGenCode
            
            MainCode --> |"executes"| IOPair["Input-Output Pair"]
            InputGenCode --> |"executes"| IOPair
            
            IOPair --> |"probability check"| TaskType["Task Type Decision"]
            
            TaskType --> |"input_prediction_probability"| InputPredTask["Input Prediction Task"]
            TaskType --> |"1-input_prediction_probability"| OutputPredTask["Output Prediction Task"]
        end
    end
```

Sources: [reasoning_gym/code/codeio.py:72-145]()

### Dataset Loading and Storage

The CodeIO dataset is stored in a gzipped JSONL file that contains preprocessed code samples with their associated task descriptions, input/output specifications, and input generation code. The dataset class loads these samples and uses them to create reasoning tasks.

```mermaid
flowchart LR
    subgraph "Dataset Loading"
        JsonlGz["codeio.jsonl.gz"]
        Config["CodeIOConfig"]
        
        JsonlGz --> |"load"| DatasetInit["CodeIODataset.__init__()"]
        Config --> |"configure"| DatasetInit
        
        DatasetInit --> |"filter by difficulty"| FilteredData["Filtered Data"]
        FilteredData --> |"stored in"| DatasetCache["_jsonl_data (class variable)"]
    end
    
    subgraph "Task Generation"
        DatasetCache --> |"sample from"| RandomEntry["Random JSON Entry"]
        RandomEntry --> |"extract"| Components["Task Components"]
        Components --> |"format into"| FinalTask["Final Task"]
    end
```

Sources: [reasoning_gym/code/codeio.py:72-92]()

### Execution of Code Samples

To generate input-output pairs for tasks, the dataset executes the code samples in a controlled environment:

```mermaid
flowchart TB
    subgraph "Code Execution Process"
        MainCode["Main Solution Code"]
        InputGen["Input Generator Code"]
        RNG["Random Number Generator"]
        
        MainCode --> |"combine"| FullCode["Full Code"]
        InputGen --> |"combine"| FullCode
        
        FullCode --> |"execute"| LocalVars["Local Variables"]
        RNG --> |"seed"| InputGenFunc["generate_inputs() Function"]
        
        LocalVars --> |"access"| InputGenFunc
        InputGenFunc --> |"produces"| Inputs["Input Data"]
        
        LocalVars --> |"access"| MainFunc["main_solution() Function"]
        Inputs --> |"passed to"| MainFunc
        MainFunc --> |"produces"| Outputs["Output Data"]
        
        Inputs --> |"combined with"| IOPair["Input-Output Pair"]
        Outputs --> |"combined with"| IOPair
    end
```

Sources: [reasoning_gym/code/codeio.py:93-113]()

### Answer Scoring

The scoring mechanism is particularly sophisticated, using tree edit distance to compare JSON structures:

```mermaid
flowchart TB
    subgraph "Answer Scoring Process"
        ModelAnswer["Model Answer"]
        OracleAnswer["Oracle Answer"]
        
        ModelAnswer --> |"compare"| ExactMatch{"Exact Match?"}
        OracleAnswer --> |"compare"| ExactMatch
        
        ExactMatch -->|"Yes"| PerfectScore["Perfect Score (1.0)"]
        ExactMatch -->|"No"| JsonCheck{"Contains JSON?"}
        
        JsonCheck -->|"Yes"| ParseJson["Parse JSON"]
        JsonCheck -->|"No"| ZeroScore["Low Score (0.0)"]
        
        ParseJson --> |"extract"| JsonDict["JSON Dictionary"]
        OracleAnswer --> |"parse"| OracleDict["Oracle Dictionary"]
        
        JsonDict --> |"convert"| Tree1["Tree Structure"]
        OracleDict --> |"convert"| Tree2["Tree Structure"]
        
        Tree1 --> |"calculate"| EditDistance["Tree Edit Distance"]
        Tree2 --> |"calculate"| EditDistance
        
        EditDistance --> |"convert to"| SimilarityScore["Similarity Score"]
        SimilarityScore --> |"scale by"| MaxScore["Maximum Score"]
        MaxScore --> |"produces"| FinalScore["Final Score"]
    end
```

Sources: [reasoning_gym/code/codeio.py:147-254]()

## Dataset Creation Process

The CodeIO dataset was created through a sophisticated preprocessing pipeline that transforms raw code files into standardized tasks:

```mermaid
flowchart LR
    subgraph "Dataset Creation Process"
        RawCode["Raw Python Code Files"]
        
        RawCode --> |"LLM preprocessing"| StandardFormat["Standardized Format"]
        
        StandardFormat --> |"extract"| Components["Components"]
        
        Components --> |"extract"| TaskDescription["Task Description"]
        Components --> |"extract"| IOSpec["Input/Output Specification"]
        Components --> |"extract"| CodeSample["Code Sample"]
        Components --> |"extract"| InputGenerator["Input Generator"]
        
        TaskDescription --> |"combine"| FinalFormat["Final Dataset Format"]
        IOSpec --> |"combine"| FinalFormat
        CodeSample --> |"combine"| FinalFormat
        InputGenerator --> |"combine"| FinalFormat
        
        FinalFormat --> |"filter"| FilteredData["Filtered Dataset"]
        FilteredData --> |"compress"| FinalDataset["Final JSONL.GZ Dataset"]
    end
```

Sources: [notebooks/codeio/PreprocessCode.ipynb:1-384](), [notebooks/codeio/ReformatAndFilter.ipynb:1-694]()

### Preprocessing Steps

The dataset creation involved several key steps:

1. **Raw Code Collection**: Code was collected from high-quality open-source repositories like TheAlgorithms/Python
2. **LLM Transformation**: An LLM (DeepSeek) was used to transform raw code into a standard format with:
   - A clean reference code with a main entrypoint function
   - A natural language description of the task
   - A specification of inputs and outputs
   - An input generator function
3. **Filtering**: Multiple filtering steps were applied to ensure quality:
   - Removal of code with external dependencies
   - Elimination of non-deterministic functions
   - Verification of consistent execution
   - Security review

Sources: [notebooks/codeio/PreprocessCode.ipynb:7-21](), [notebooks/codeio/ReformatAndFilter.ipynb:53-670]()

## Configuration and Curriculum

The CodeIO tasks can be configured through `CodeIOConfig` and have a curriculum for progressive difficulty adjustment through `CodeIOCurriculum`.

```mermaid
classDiagram
    class CodeIOConfig {
        +seed: int
        +size: int
        +input_prediction_probability: float
        +difficulty: int
        +validate()
    }
    
    class CodeIOCurriculum {
        +__init__()
        +_define_attributes()
    }
    
    class ScalarAttributeDefinition {
        +name: str
        +field_name: str
        +levels: list
        +description: str
    }
    
    CodeIOCurriculum --> ScalarAttributeDefinition : "defines difficulty with"
    ScalarAttributeDefinition --> CodeIOConfig : "configures"
```

The difficulty levels range from 6 to 9, allowing for progressive training on increasingly complex code reasoning tasks.

Sources: [reasoning_gym/code/codeio.py:56-69](), [reasoning_gym/code/codeio.py:257-268](), [tests/test_codeio.py:45-63]()

## Integration with Reasoning Gym

The CodeIO dataset integrates with the broader Reasoning Gym framework through the factory pattern:

```mermaid
flowchart TB
    subgraph "Reasoning Gym Integration"
        Factory["Factory"]
        
        CodeIODataset["CodeIODataset"]
        CodeIOConfig["CodeIOConfig"]
        CodeIOCurriculum["CodeIOCurriculum"]
        
        Factory --> |"register_dataset"| Registration["Dataset Registration"]
        
        CodeIODataset --> Registration
        CodeIOConfig --> Registration
        CodeIOCurriculum --> Registration
        
        Registration --> |"creates"| Dataset["Available Dataset"]
        
        Dataset --> |"used by"| Evaluation["Evaluation Framework"]
        Dataset --> |"used by"| Training["Training Systems"]
    end
```

Sources: [reasoning_gym/code/codeio.py:271-272]()

## Security Considerations

The CodeIO dataset executes code during dataset generation, which introduces security considerations. The implementation includes safeguards and warnings:

```
Exercise some caution when using this dataset, as it involves executing arbitrary code snippets.
These code snippets are transformed by an LLM from raw code files which have been curated from high-quality sources.
However, there is still a risk that the LLM could have introduced code with bad effects.
```

The preprocessing steps include multiple rounds of filtering to ensure safety, including manual review of all snippets.

Sources: [reasoning_gym/code/codeio.py:73-77]()

---

# Page: Curriculum Learning

# Curriculum Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [reasoning_gym/algebra/__init__.py](reasoning_gym/algebra/__init__.py)
- [reasoning_gym/algebra/complex_arithmetic.py](reasoning_gym/algebra/complex_arithmetic.py)
- [reasoning_gym/algebra/simple_equations.py](reasoning_gym/algebra/simple_equations.py)
- [reasoning_gym/algorithmic/__init__.py](reasoning_gym/algorithmic/__init__.py)
- [reasoning_gym/algorithmic/string_insertion.py](reasoning_gym/algorithmic/string_insertion.py)
- [reasoning_gym/algorithmic/string_manipulation.py](reasoning_gym/algorithmic/string_manipulation.py)
- [reasoning_gym/arithmetic/__init__.py](reasoning_gym/arithmetic/__init__.py)
- [reasoning_gym/arithmetic/calendar_arithmetic.py](reasoning_gym/arithmetic/calendar_arithmetic.py)
- [reasoning_gym/arithmetic/dice.py](reasoning_gym/arithmetic/dice.py)
- [reasoning_gym/arithmetic/prime_factorization.py](reasoning_gym/arithmetic/prime_factorization.py)
- [reasoning_gym/games/__init__.py](reasoning_gym/games/__init__.py)
- [reasoning_gym/games/emoji_mystery.py](reasoning_gym/games/emoji_mystery.py)
- [reasoning_gym/games/mini_sudoku.py](reasoning_gym/games/mini_sudoku.py)
- [reasoning_gym/games/sudoku.py](reasoning_gym/games/sudoku.py)
- [tests/test_calendar_arithmetic.py](tests/test_calendar_arithmetic.py)
- [tests/test_complex_arithmetic.py](tests/test_complex_arithmetic.py)
- [tests/test_dice.py](tests/test_dice.py)
- [tests/test_emoji_mystery.py](tests/test_emoji_mystery.py)
- [tests/test_mini_sudoku.py](tests/test_mini_sudoku.py)
- [tests/test_prime_factorization.py](tests/test_prime_factorization.py)
- [tests/test_simple_equations.py](tests/test_simple_equations.py)
- [tests/test_string_insertion.py](tests/test_string_insertion.py)
- [tests/test_string_manipulation.py](tests/test_string_manipulation.py)
- [tests/test_sudoku.py](tests/test_sudoku.py)

</details>



This page documents the curriculum learning system within Reasoning Gym, which enables progressive difficulty adjustment of tasks. Curriculum learning is a training methodology that structures learning from easy to hard examples, similar to how humans learn complex skills by gradually increasing difficulty. In Reasoning Gym, this is implemented through a framework that parametrically controls task difficulty.

## Core Architecture

The curriculum learning system provides a structured way to define difficulty progressions for different types of reasoning tasks. It allows for gradual increases in complexity based on a model's performance.

```mermaid
classDiagram
    class BaseCurriculum {
        +_define_attributes()
        +increment_attr_level(attr)
        +decrement_attr_level(attr)
        +generate_configuration(base)
    }
    
    class AttributeDefinition {
        +name: str
        +description: str
        +levels: List
        +current_level: int
    }
    
    class ScalarAttributeDefinition {
        +field_name: str
        +get_value()
    }
    
    class RangeAttributeDefinition {
        +lower_field_name: str
        +upper_field_name: str
        +ensure_interval: bool
        +get_value()
    }
    
    BaseCurriculum o-- AttributeDefinition : contains
    AttributeDefinition <|-- ScalarAttributeDefinition : extends
    AttributeDefinition <|-- RangeAttributeDefinition : extends
    
    class TaskCurriculum {
        +_define_attributes()
        +__init__()
    }
    
    class TaskConfig {
        +difficulty_params
        +validate()
    }
    
    TaskConfig <-- TaskCurriculum : generates
    BaseCurriculum <|-- TaskCurriculum : implements
    
    class Factory {
        +register_dataset()
        +create_dataset()
    }
    
    Factory -- TaskCurriculum : registers
```

Sources:
- reasoning_gym/algebra/simple_equations.py
- reasoning_gym/games/mini_sudoku.py
- reasoning_gym/arithmetic/dice.py

## Difficulty Control Mechanisms

The curriculum learning system uses two main types of attribute definitions to control task difficulty:

### Scalar Attributes

Scalar attributes represent individual parameters that directly affect task difficulty. They are defined with discrete levels that can be incrementally adjusted.

```mermaid
flowchart LR
    subgraph "ScalarAttributeDefinition"
        SA["ScalarAttribute"] --> Level1[Level 1: Easy]
        SA --> Level2[Level 2: Medium]
        SA --> Level3[Level 3: Hard]
        SA --> Level4[Level 4: Expert]
    end
    
    subgraph "Example: min_terms in SimpleEquations"
        MinTerms["min_terms"] --> MT1[Level 1: 2 terms]
        MinTerms --> MT2[Level 2: 3 terms]
        MinTerms --> MT3[Level 3: 4 terms]
        MinTerms --> MT4[Level 4: 5 terms]
    end
```

Sources:
- reasoning_gym/algebra/simple_equations.py:133-170
- reasoning_gym/algebra/complex_arithmetic.py:186-223
- reasoning_gym/arithmetic/dice.py:159-178

### Range Attributes

Range attributes define a pair of related parameters (typically min/max values) that form an interval. These are adjusted together to maintain a consistent range width while increasing difficulty.

```mermaid
flowchart LR
    subgraph "RangeAttributeDefinition"
        RA["RangeAttribute"] --> RL1[Level 1: [min1, max1]]
        RA --> RL2[Level 2: [min2, max2]]
        RA --> RL3[Level 3: [min3, max3]]
    end
    
    subgraph "Example: empty cells in MiniSudoku"
        Empty["empty"] --> E1[Level 1: 4-6 empty cells]
        Empty --> E2[Level 2: 4-8 empty cells]
        Empty --> E3[Level 3: 6-10 empty cells]
        Empty --> E4[Level 4: 8-12 empty cells]
    end
```

Sources:
- reasoning_gym/games/mini_sudoku.py:247-261
- reasoning_gym/games/sudoku.py:266-280
- reasoning_gym/algorithmic/string_insertion.py:120-134

## Implementation Examples

Here are examples of curriculum definitions from various task domains:

### Simple Equations Curriculum

```mermaid
flowchart TD
    SimpleEquationsCurriculum["SimpleEquationsCurriculum"] --> A1["min_terms: [2, 3, 4, 5]"]
    SimpleEquationsCurriculum --> A2["max_terms: [5, 10, 15, 20]"]
    SimpleEquationsCurriculum --> A3["min_value: [1, 10, 100, 1000]"]
    SimpleEquationsCurriculum --> A4["max_value: [100, 10000, 1000000, 100000000]"]
    SimpleEquationsCurriculum --> A5["operators_weights: [[0.4, 0.4, 0.2], [0.35, 0.35, 0.3], ...]"]
    
    A1 --> C["SimpleEquationsConfig"]
    A2 --> C
    A3 --> C
    A4 --> C
    A5 --> C
    
    C --> D["SimpleEquationsDataset"]
    
    D --> Q1["Q: Find x in 3x + 5 = 20"]
    D --> Q2["Q: Solve for y: 2y - 3 + 4y = 15"]
```

Sources:
- reasoning_gym/algebra/simple_equations.py:132-170
- tests/test_simple_equations.py:138-208

### Mini Sudoku Curriculum

```mermaid
flowchart TD
    MiniSudokuCurriculum["MiniSudokuCurriculum"] --> E["empty: [4, 6, 8, 10, 12]"]
    
    E --> MC["MiniSudokuConfig"]
    
    MC --> MSD["MiniSudokuDataset"]
    
    MSD --> P1["4x4 puzzle with X empty cells"]
```

Sources:
- reasoning_gym/games/mini_sudoku.py:247-261
- tests/test_mini_sudoku.py:125-143

## How Curriculum Learning Works

The curriculum system follows this general flow for training and difficulty adjustment:

```mermaid
sequenceDiagram
    participant User
    participant Curriculum as Curriculum
    participant Config as TaskConfig
    participant Dataset as ProceduralDataset
    participant Model as LLM/Agent
    
    User->>Curriculum: Create curriculum for task
    Curriculum->>Curriculum: Define attribute levels
    
    loop Training Process
        User->>Curriculum: generate_configuration(base_params)
        Curriculum->>Config: Create config at current difficulty
        User->>Dataset: Create dataset with config
        Dataset->>Model: Train/Evaluate
        
        alt Model succeeds
            User->>Curriculum: increment_attr_level(attribute)
        else Model struggles
            User->>Curriculum: decrement_attr_level(attribute)
        end
    end
```

Sources:
- tests/test_simple_equations.py:138-208
- tests/test_complex_arithmetic.py:142-201
- tests/test_mini_sudoku.py:125-143

## Using The Curriculum System

### Basic Usage Pattern

To use the curriculum system, follow these general steps:

1. Create a curriculum instance for the task you want to train on
2. Generate a configuration at the initial difficulty level
3. Create a dataset using that configuration
4. Train/evaluate a model on the dataset
5. Based on performance, adjust difficulty by incrementing or decrementing attribute levels
6. Repeat steps 2-5 as needed

```mermaid
flowchart TB
    A["1. Create Curriculum"]
    B["2. Generate Configuration"]
    C["3. Create Dataset"]
    D["4. Train/Evaluate Model"]
    E["5. Adjust Difficulty Levels"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E -->|Repeat| B
    
    subgraph "Example Code Flow"
        F["curriculum = TaskCurriculum()"]
        G["config = curriculum.generate_configuration(base_params)"]
        H["dataset = TaskDataset(config)"]
        I["performance = evaluate_model(model, dataset)"]
        J["if performance > threshold: curriculum.increment_attr_level('attr')"]
    end
```

Sources:
- tests/test_emoji_mystery.py:107-137
- tests/test_complex_arithmetic.py:142-201
- tests/test_string_insertion.py:111-129

### Integrating with Training Loops

The curriculum system is designed to be integrated with RL training loops, where difficulty is adjusted based on the model's performance.

```mermaid
flowchart LR
    subgraph "Training Pipeline with Curriculum"
        Init["Initialize\nCurriculum"] --> GenConfig["Generate\nConfiguration"]
        GenConfig --> CreateDS["Create\nDataset"]
        CreateDS --> Train["Train\nModel"]
        Train --> Evaluate["Evaluate\nPerformance"]
        Evaluate --> AdjustDiff["Adjust\nDifficulty"]
        AdjustDiff -->|Next iteration| GenConfig
    end
```

Sources:
- reasoning_gym/algebra/simple_equations.py:132-170
- reasoning_gym/algebra/complex_arithmetic.py:186-223
- reasoning_gym/algorithmic/string_insertion.py:120-134

## Implementing Custom Curricula

To implement a custom curriculum for a new task, you need to create a class that inherits from `BaseCurriculum` and defines the difficulty attributes appropriate for your task.

### Required Steps:

1. Create a class that inherits from `BaseCurriculum`
2. In the `__init__` method, call `super().__init__(YourCurriculum.__name__, YourConfig)`
3. Define attributes using `_define_attributes()` with appropriate `ScalarAttributeDefinition` and/or `RangeAttributeDefinition` instances
4. Register your curriculum with the factory using `register_dataset()`

### Example Template:

```python
class YourTaskCurriculum(BaseCurriculum):
    def __init__(self):
        super().__init__(YourTaskCurriculum.__name__, YourTaskConfig)
        
        # Define attributes
        self._define_attributes(
            ScalarAttributeDefinition(
                name="difficulty_param1",
                field_name="param1_in_config",
                levels=[easy_value, medium_value, hard_value, expert_value],
                description="Description of this parameter's effect on difficulty"
            ),
            RangeAttributeDefinition(
                name="range_param",
                levels=[level1_max, level2_max, level3_max],
                description="Description of this range parameter",
                lower_field_name="min_param_in_config",
                upper_field_name="max_param_in_config",
                ensure_interval=True
            ),
            # Add more attributes as needed
        )
```

Sources:
- reasoning_gym/algebra/simple_equations.py:132-170
- reasoning_gym/games/mini_sudoku.py:247-261
- reasoning_gym/arithmetic/dice.py:159-178

## Example Curriculum Implementation: Complex Arithmetic

Here's a detailed look at a complete curriculum implementation for complex arithmetic tasks:

```mermaid
classDiagram
    class ComplexArithmeticCurriculum {
        +__init__()
        +_define_attributes()
    }
    
    class BaseCurriculum {
        +_define_attributes()
        +increment_attr_level()
        +decrement_attr_level()
        +generate_configuration()
    }
    
    BaseCurriculum <|-- ComplexArithmeticCurriculum : extends
    
    ComplexArithmeticCurriculum --> "5" ScalarAttributeDefinition : defines
    
    class ScalarAttributeDefinition {
        +name: str
        +field_name: str
        +levels: List
        +description: str
    }
    
    class ComplexArithmeticConfig {
        +min_real: int
        +max_real: int
        +min_imag: int
        +max_imag: int
        +operations_weights: List[float]
    }
    
    ComplexArithmeticCurriculum ..> ComplexArithmeticConfig : generates
```

The curriculum defines five scalar attributes:
1. `min_real`: Minimum real part of complex numbers (levels: -10, -100, -10000, -100000000)
2. `max_real`: Maximum real part of complex numbers (levels: 10, 100, 10000, 100000000)
3. `min_imag`: Minimum imaginary part of complex numbers (levels: -10, -100, -10000, -100000000)
4. `max_imag`: Maximum imaginary part of complex numbers (levels: 10, 100, 10000, 100000000)
5. `operations_weights`: Distribution of operations (levels: from basic to advanced weighting)

Sources:
- reasoning_gym/algebra/complex_arithmetic.py:186-223
- tests/test_complex_arithmetic.py:142-201

## Benefits of Curriculum Learning

Curriculum learning in Reasoning Gym provides several key advantages:

1. **Progressive Difficulty**: Enables training that starts simple and gradually increases complexity
2. **Targeted Learning**: Allows focusing on specific aspects of task difficulty
3. **Flexible Adaptation**: Difficulty can be dynamically adjusted based on model performance
4. **Consistent Interface**: Provides a uniform approach to difficulty progression across diverse task types
5. **Fine-Grained Control**: Multiple difficulty parameters can be controlled independently

```mermaid
graph TD
    subgraph "Learning Progression"
        CL["Curriculum Learning"] --> PD["Progressive Difficulty"]
        CL --> TL["Targeted Learning"]
        CL --> FA["Flexible Adaptation"]
        CL --> CI["Consistent Interface"]
        CL --> FGC["Fine-Grained Control"]
    end
    
    subgraph "Training Outcomes"
        PD --> EL["Efficient Learning"]
        TL --> BS["Better Skills Transfer"]
        FA --> AM["Adaptability to Model Capabilities"]
        CI --> SC["Simplified Codebase"]
        FGC --> PP["Precise Parameter Tuning"]
    end
```

Sources:
- tests/test_simple_equations.py:138-208
- tests/test_complex_arithmetic.py:142-201
- tests/test_string_manipulation.py:264-286

## Integration with Reasoning Gym

The curriculum system is deeply integrated with the overall Reasoning Gym architecture:

```mermaid
flowchart TD
    Factory["Factory"] --> |"registers"| Curriculum["BaseCurriculum"]
    Factory --> |"creates"| Dataset["ProceduralDataset"]
    Curriculum --> |"generates"| Config["TaskConfig"]
    Config --> |"configures"| Dataset
    
    subgraph "Task Implementation"
        TConfig["TaskConfig"] --> TDataset["TaskDataset"]
        TCurriculum["TaskCurriculum"] --> TConfig
    end
    
    subgraph "Training Loop"
        TL1["Create curriculum"] --> TL2["Generate config"]
        TL2 --> TL3["Create dataset"]
        TL3 --> TL4["Train/evaluate model"]
        TL4 --> TL5["Adjust difficulty"]
        TL5 --> TL2
    end
```

Sources:
- reasoning_gym/algebra/simple_equations.py
- reasoning_gym/games/mini_sudoku.py
- reasoning_gym/arithmetic/dice.py

## Summary

The curriculum learning system in Reasoning Gym provides a robust framework for progressively adjusting task difficulty in training. By defining attributes that parameterize difficulty and providing methods to increment/decrement these attributes, it enables structured learning paths from simple to complex reasoning tasks. This approach can significantly improve training efficiency and effectiveness for language models and other AI systems.

---

# Page: Difficulty Levels

# Difficulty Levels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [reasoning_gym/algorithmic/__init__.py](reasoning_gym/algorithmic/__init__.py)
- [reasoning_gym/algorithmic/string_insertion.py](reasoning_gym/algorithmic/string_insertion.py)
- [reasoning_gym/algorithmic/string_manipulation.py](reasoning_gym/algorithmic/string_manipulation.py)
- [reasoning_gym/arithmetic/__init__.py](reasoning_gym/arithmetic/__init__.py)
- [reasoning_gym/arithmetic/calendar_arithmetic.py](reasoning_gym/arithmetic/calendar_arithmetic.py)
- [reasoning_gym/arithmetic/dice.py](reasoning_gym/arithmetic/dice.py)
- [reasoning_gym/arithmetic/prime_factorization.py](reasoning_gym/arithmetic/prime_factorization.py)
- [tests/test_calendar_arithmetic.py](tests/test_calendar_arithmetic.py)
- [tests/test_dice.py](tests/test_dice.py)
- [tests/test_prime_factorization.py](tests/test_prime_factorization.py)
- [tests/test_string_insertion.py](tests/test_string_insertion.py)
- [tests/test_string_manipulation.py](tests/test_string_manipulation.py)

</details>



This page explains how difficulty levels are defined and managed in the Reasoning Gym curriculum system. The difficulty levels provide a structured approach to control and adjust the complexity of tasks generated for training reasoning capabilities. For information about implementing specific curricula, see [Implementing Curricula](#7.2).

## Curriculum System Architecture

The Reasoning Gym implements a curriculum learning system that enables progressive difficulty adjustment across all reasoning tasks. This architecture allows training to start with simpler tasks and gradually increase complexity as models improve.

```mermaid
classDiagram
    class BaseCurriculum {
        +_define_attributes()
        +increment_attr_level(attr)
        +decrement_attr_level(attr)
        +generate_configuration(base)
        -_attribute_definitions
        -_current_levels
    }
    
    class AttributeDefinition {
        <<Abstract>>
        +name
        +levels
        +description
        +apply_level(config, level)
    }
    
    class ScalarAttributeDefinition {
        +field_name
        +apply_level(config, level)
    }
    
    class RangeAttributeDefinition {
        +lower_field_name
        +upper_field_name
        +ensure_interval
        +apply_level(config, level)
    }
    
    BaseCurriculum "1" *-- "many" AttributeDefinition : defines
    AttributeDefinition <|-- ScalarAttributeDefinition
    AttributeDefinition <|-- RangeAttributeDefinition
    
    class TaskCurriculum {
        +__init__()
        +_define_attributes()
    }
    
    BaseCurriculum <|-- TaskCurriculum : extends
    
    class TaskConfig {
        +validate()
    }
    
    TaskCurriculum --> TaskConfig : generates
```

Sources: [reasoning_gym/algorithmic/string_insertion.py:120-137](), [reasoning_gym/arithmetic/dice.py:159-179](), [reasoning_gym/arithmetic/prime_factorization.py:100-115]()

## Attribute Definition Types

Difficulty levels in Reasoning Gym are implemented through two types of attribute definitions that control different aspects of task complexity:

```mermaid
flowchart TD
    subgraph "Attribute Definition Types"
        AD["AttributeDefinition"] --> SAD["ScalarAttributeDefinition"]
        AD --> RAD["RangeAttributeDefinition"]
        
        subgraph "ScalarAttributeDefinition"
            SN["name: identifier"]
            SL["levels: list of increasing values"]
            SD["description: explanation"]
            SF["field_name: config parameter name"]
        end
        
        subgraph "RangeAttributeDefinition"
            RN["name: identifier"]
            RL["levels: list of increasing values"]
            RD["description: explanation"]
            RLF["lower_field_name: min parameter"]
            RUF["upper_field_name: max parameter"]
            REI["ensure_interval: enforce min ≤ max"]
        end
    end
    
    subgraph "Configuration Example"
        SC["ScalarAttribute Example:<br>num_dice: 4 → 6 → 8 → 10"]
        RC["RangeAttribute Example:<br>string_length: (10,50) → (10,100) → (10,500)"]
    end
    
    SAD --> SC
    RAD --> RC
```

Sources: [reasoning_gym/algorithmic/string_insertion.py:125-134](), [reasoning_gym/arithmetic/dice.py:165-177]()

### Attribute Definition Comparison

| Feature | ScalarAttributeDefinition | RangeAttributeDefinition |
|---------|--------------------------|--------------------------|
| **Purpose** | Sets a single value in config | Sets a range (min and max) in config |
| **Example Usage** | Number of dice, max dice size | String length, number ranges |
| **Configuration Impact** | Directly sets `config[field_name]` | Sets `config[lower_field_name]` and `config[upper_field_name]` |
| **Level Change Effect** | Selects next value from levels list | Adjusts upper bound while keeping lower bound fixed |
| **Common Patterns** | Used for discrete parameters that directly impact difficulty | Used for parameter ranges that define problem space size |

Sources: [reasoning_gym/arithmetic/dice.py:165-177](), [reasoning_gym/arithmetic/prime_factorization.py:106-113](), [reasoning_gym/algorithmic/string_manipulation.py:206-221]()

## Difficulty Level Examples

Different task domains implement difficulty levels appropriate to their specific challenges. Here are examples from various task domains:

### String Manipulation Tasks

```mermaid
flowchart LR
    L0["Level 0<br>max_string_length=10"] --> L1["Level 1<br>max_string_length=50"]
    L1 --> L2["Level 2<br>max_string_length=100"]
    L2 --> L3["Level 3<br>max_string_length=500"]
    
    subgraph "String Insertion Task"
        direction TB
        Easy["Easy:<br>ABCDE"] --> Medium["Medium:<br>ABCDEABCABCDEABC"]
        Medium --> Hard["Hard:<br>Very long strings with<br>multiple pattern matches"]
    end
```

Sources: [reasoning_gym/algorithmic/string_insertion.py:125-134](), [reasoning_gym/algorithmic/string_manipulation.py:206-221]()

### Arithmetic Tasks

```mermaid
flowchart LR
    subgraph "Dice Task"
        D0["Level 0<br>4 dice<br>max 20 sides"] --> D1["Level 1<br>6 dice<br>max 25 sides"]
        D1 --> D2["Level 2<br>8 dice<br>max 30 sides"]
        D2 --> D3["Level 3<br>10 dice<br>max 35 sides"]
    end
    
    subgraph "Prime Factorization"
        P0["Level 0<br>Numbers up to 1,000"] --> P1["Level 1<br>Numbers up to 5,000"]
        P1 --> P2["Level 2<br>Numbers up to 10,000"]
    end
```

Sources: [reasoning_gym/arithmetic/dice.py:165-177](), [reasoning_gym/arithmetic/prime_factorization.py:106-113]()

### Calendar Arithmetic

The calendar arithmetic task demonstrates how difficulty can be increased by adding more complex task types:

```mermaid
flowchart TD
    L0["Level 0<br>Only 'weekday_of_date'<br>30-day offset limit"] --> 
    L1["Level 1<br>+ 'is_leap_year', 'weekday_offset'<br>100-day offset limit"] -->
    L2["Level 2<br>+ 'count_days', 'count_business_days'<br>250-day offset limit"] -->
    L3["Level 3<br>+ 'weekday_of_date_from_first_date', 'recurring_event_day'<br>365-day offset limit"]
```

Sources: [reasoning_gym/arithmetic/calendar_arithmetic.py:496-527]()

## Example Difficulty Levels Across Tasks

Here's a comparison of how difficulty levels are defined across different task domains:

| Task | Attribute | Level 0 | Level 1 | Level 2 | Level 3 |
|------|-----------|---------|---------|---------|---------|
| String Insertion | string_length | 10 | 50 | 100 | 500 |
| String Manipulation | num_rules | 3-5 | 3-10 | 3-15 | 3-20 |
| Dice | num_dice | 4 | 6 | 8 | 10 |
| Dice | max_dice_size | 20 | 25 | 30 | 35 |
| Prime Factorization | value range | 10-1,000 | 10-5,000 | 10-10,000 | N/A |
| Calendar Arithmetic | tasks | Basic date lookup | +Leap years | +Counting tasks | +Advanced patterns |

Sources: [reasoning_gym/algorithmic/string_insertion.py:125-134](), [reasoning_gym/arithmetic/dice.py:165-177](), [reasoning_gym/arithmetic/prime_factorization.py:106-113](), [reasoning_gym/arithmetic/calendar_arithmetic.py:502-526]()

## Difficulty Adjustment System

The curriculum system provides a standardized mechanism to adjust difficulty levels programmatically:

```mermaid
sequenceDiagram
    participant User as "Code/Framework"
    participant Curriculum as "TaskCurriculum"
    participant Config as "TaskConfig"
    participant Dataset as "TaskDataset"
    
    User->>Curriculum: increment_attr_level("string_length")
    Curriculum->>Curriculum: Update internal level counter for attribute
    
    User->>Curriculum: generate_configuration(base_params)
    activate Curriculum
    Curriculum->>Config: Create new config instance
    Curriculum->>Curriculum: Apply each attribute's current level
    Curriculum->>User: Return configured TaskConfig
    deactivate Curriculum
    
    User->>Dataset: Create with new config
    Dataset->>User: Return dataset with adjusted difficulty
```

Sources: [tests/test_string_insertion.py:111-129](), [tests/test_prime_factorization.py:133-151](), [tests/test_dice.py:38-54]()

## Adjusting Difficulty Levels in Code

Here's how difficulty levels can be adjusted and applied in code:

```python
# Initialize curriculum
curriculum = StringInsertionCurriculum()

# Start with base parameters
base_params = {"size": 150, "seed": 42}

# Get initial configuration
base_config = curriculum.generate_configuration(base_params)
# Result: min_string_length=10, max_string_length=50

# Create initial dataset
dataset = StringInsertionDataset(base_config)

# Increase difficulty
curriculum.increment_attr_level("string_length")
harder_config = curriculum.generate_configuration(base_params)
# Result: min_string_length=10, max_string_length=100

# Create more difficult dataset
harder_dataset = StringInsertionDataset(harder_config)
```

Sources: [tests/test_string_insertion.py:111-129](), [tests/test_string_manipulation.py:264-286](), [tests/test_prime_factorization.py:133-151]()

## Using Difficulty Levels in Training Pipelines

The difficulty level system is designed to support curriculum learning in training pipelines:

```mermaid
flowchart TD
    Start["Initialize Curriculum"] --> GenData["Generate Dataset at Current Level"]
    GenData --> Train["Train Model on Current Dataset"]
    Train --> Eval["Evaluate Performance"]
    Eval --> Decision{"Performance > Threshold?"}
    Decision -- Yes --> Increment["Increment Difficulty Level"]
    Decision -- No --> Train
    Increment --> MaxCheck{"Max Level Reached?"}
    MaxCheck -- No --> GenData
    MaxCheck -- Yes --> Done["Training Complete"]
```

The recommended approach for training is:

1. Start with the lowest difficulty level for each attribute
2. Train until the model achieves satisfactory performance
3. Increment difficulty for one or more attributes
4. Continue training on the harder tasks
5. Repeat until desired performance is achieved at the highest difficulty level

Sources: [README.md:34-44]()

## Curriculum Implementation Pattern

When implementing custom task curricula, follow this standard pattern:

1. Create a class that extends `BaseCurriculum`
2. Define attributes using `_define_attributes()` with appropriate attribute definitions
3. For each attribute, define a list of levels in increasing difficulty order
4. Map attributes to configuration parameters

This enables your task to participate in the standard difficulty adjustment system.

Sources: [reasoning_gym/algorithmic/string_insertion.py:120-137](), [reasoning_gym/arithmetic/dice.py:159-179](), [reasoning_gym/arithmetic/prime_factorization.py:100-115]()

---

# Page: Implementing Curricula

# Implementing Curricula

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [reasoning_gym/algorithmic/__init__.py](reasoning_gym/algorithmic/__init__.py)
- [reasoning_gym/algorithmic/string_insertion.py](reasoning_gym/algorithmic/string_insertion.py)
- [reasoning_gym/algorithmic/string_manipulation.py](reasoning_gym/algorithmic/string_manipulation.py)
- [reasoning_gym/arithmetic/basic_arithmetic.py](reasoning_gym/arithmetic/basic_arithmetic.py)
- [reasoning_gym/arithmetic/chain_sum.py](reasoning_gym/arithmetic/chain_sum.py)
- [reasoning_gym/arithmetic/products.py](reasoning_gym/arithmetic/products.py)
- [reasoning_gym/games/__init__.py](reasoning_gym/games/__init__.py)
- [reasoning_gym/games/emoji_mystery.py](reasoning_gym/games/emoji_mystery.py)
- [reasoning_gym/games/mini_sudoku.py](reasoning_gym/games/mini_sudoku.py)
- [reasoning_gym/games/sudoku.py](reasoning_gym/games/sudoku.py)
- [tests/test_basic_arithmetic.py](tests/test_basic_arithmetic.py)
- [tests/test_chain_sum.py](tests/test_chain_sum.py)
- [tests/test_emoji_mystery.py](tests/test_emoji_mystery.py)
- [tests/test_mini_sudoku.py](tests/test_mini_sudoku.py)
- [tests/test_products.py](tests/test_products.py)
- [tests/test_string_insertion.py](tests/test_string_insertion.py)
- [tests/test_string_manipulation.py](tests/test_string_manipulation.py)
- [tests/test_sudoku.py](tests/test_sudoku.py)
- [training/configs/intra_generalisation/algebra_qwen_3b.yaml](training/configs/intra_generalisation/algebra_qwen_3b.yaml)
- [training/configs/intra_generalisation/algorithmic_qwen_3b.yaml](training/configs/intra_generalisation/algorithmic_qwen_3b.yaml)

</details>



This page explains how to implement custom curricula for different task types in the Reasoning Gym framework. Curricula allow for progressive difficulty adjustment during training, enabling models to learn from easier examples before tackling more challenging ones. For information about how difficulty levels are defined and managed in curricula, see [Difficulty Levels](#7.1).

## Core Curriculum Components

The curriculum learning system in Reasoning Gym revolves around the following core components:

```mermaid
classDiagram
    class BaseCurriculum {
        +name: str
        +config_cls: type
        -_attribute_definitions: dict
        +_define_attributes(*attr_defs)
        +increment_attr_level(attr_name)
        +decrement_attr_level(attr_name)
        +generate_configuration(base_config)
    }
    
    class AttributeDefinition {
        +name: str
        +description: str
        +levels: list
        +current_level: int
        +adjust_level(direction)
        +apply_to_config(config, context)
    }
    
    class ScalarAttributeDefinition {
        +field_name: str
        +apply_to_config(config, context)
    }
    
    class RangeAttributeDefinition {
        +lower_field_name: str
        +upper_field_name: str
        +ensure_interval: bool
        +apply_to_config(config, context)
    }
    
    AttributeDefinition <|-- ScalarAttributeDefinition
    AttributeDefinition <|-- RangeAttributeDefinition
    BaseCurriculum *-- AttributeDefinition : contains
```

Sources: [reasoning_gym/arithmetic/basic_arithmetic.py:247-267](), [reasoning_gym/arithmetic/chain_sum.py:124-146](), [reasoning_gym/games/mini_sudoku.py:247-262]()

### BaseCurriculum

`BaseCurriculum` is the foundation class for implementing curricula. It manages a collection of attribute definitions that control the difficulty of a task. Key methods include:

- `_define_attributes()`: Registers difficulty dimensions that can be adjusted
- `increment_attr_level()`: Increases the difficulty of a specific attribute
- `decrement_attr_level()`: Decreases the difficulty of a specific attribute
- `generate_configuration()`: Creates a configuration with current difficulty settings

### Attribute Definitions

There are two types of attribute definitions:

1. **ScalarAttributeDefinition**: For attributes with a single value (e.g., board size)
2. **RangeAttributeDefinition**: For attributes with minimum and maximum values (e.g., min_terms and max_terms)

## Implementing a Custom Curriculum

The process for implementing a custom curriculum involves three main steps:

1. Create a configuration class for your dataset
2. Implement a curriculum class that extends `BaseCurriculum`
3. Register the curriculum with your dataset

### Step 1: Create a Configuration Class

First, define a configuration class that specifies all parameters for your dataset:

```python
@dataclass
class MyTaskConfig:
    """Configuration for MyTask dataset generation"""
    min_complexity: int = 1
    max_complexity: int = 5
    num_examples: int = 10
    seed: Optional[int] = None
    size: int = 500  # Virtual dataset size
    
    def validate(self):
        """Validate configuration parameters"""
        assert self.min_complexity > 0, "min_complexity must be positive"
        assert self.max_complexity >= self.min_complexity, "max_complexity must be >= min_complexity"
```

### Step 2: Implement a Curriculum Class

Create a curriculum class that extends `BaseCurriculum` and defines the dimensions of difficulty:

```mermaid
flowchart TD
    subgraph "Curriculum Implementation Steps"
        A["1. Extend BaseCurriculum"] --> B["2. Initialize with config class"]
        B --> C["3. Define difficulty attributes"]
        C --> D["4. Set progression levels"]
    end
    
    subgraph "Attribute Definition Methods"
        E["ScalarAttributeDefinition"] --> F["For single value parameters"]
        G["RangeAttributeDefinition"] --> H["For min/max range parameters"]
    end
```

Sources: [reasoning_gym/games/sudoku.py:266-282](), [reasoning_gym/algorithmic/string_insertion.py:120-135]()

Example curriculum implementation:

```python
class MyTaskCurriculum(BaseCurriculum):
    def __init__(self):
        super().__init__(MyTaskCurriculum.__name__, MyTaskConfig)

        # Define difficulty attributes
        self._define_attributes(
            RangeAttributeDefinition(
                name="complexity",
                levels=[1, 3, 5, 8, 10],  # Progression of difficulty levels
                description="Task complexity level",
                lower_field_name="min_complexity",  # Config field for minimum
                upper_field_name="max_complexity",  # Config field for maximum
                ensure_interval=True,  # Ensure min <= max is maintained
            ),
            ScalarAttributeDefinition(
                name="examples",
                levels=[5, 10, 20, 30, 50],  # Progression of difficulty levels
                description="Number of examples per task",
                field_name="num_examples",  # Config field to modify
            )
        )
```

### Step 3: Register with Your Dataset

Register your curriculum with the dataset factory to make it available:

```python
register_dataset(
    "my_task",
    MyTaskDataset,
    MyTaskConfig,
    MyTaskCurriculum
)
```

## Using Attribute Definitions Effectively

There are two main types of attribute definitions you can use:

### ScalarAttributeDefinition

Use `ScalarAttributeDefinition` for single value parameters:

```python
ScalarAttributeDefinition(
    name="board_size",
    levels=[3, 4, 5, 6, 8],
    description="Size of the game board",
    field_name="board_size",
)
```

### RangeAttributeDefinition

Use `RangeAttributeDefinition` for parameters with a minimum and maximum value:

```python
RangeAttributeDefinition(
    name="num_terms",
    levels=[2, 3, 5, 8, 13],
    description="Number of terms in the expression",
    lower_field_name="min_terms",
    upper_field_name="max_terms",
    ensure_interval=True,
)
```

The `ensure_interval` parameter determines how the level is applied:
- `ensure_interval=True`: The range expands as levels increase (e.g., level 0 might be [1-2], level 1 might be [1-5])
- `ensure_interval=False`: Both min and max values change with the level (e.g., level 0 might be [1-2], level 1 might be [2-3])

Sources: [reasoning_gym/arithmetic/basic_arithmetic.py:247-267](), [reasoning_gym/arithmetic/chain_sum.py:124-146]()

## Real World Examples

Let's look at examples from the codebase to illustrate curriculum implementation:

### Example 1: Basic Arithmetic Curriculum

```mermaid
flowchart TD
    subgraph "BasicArithmeticCurriculum"
        A["num_terms attribute<br>[2, 3, 4, 5, 6]"] --> C["min_terms/max_terms<br>in config"]
        B["num_digits attribute<br>[1, 2, 3, 4]"] --> D["min_digits/max_digits<br>in config"]
    end
    
    subgraph "Task Complexity Effects"
        C --> E["Controls number of<br>operands in expressions"]
        D --> F["Controls size of<br>numbers in operations"]
    end
```

Sources: [reasoning_gym/arithmetic/basic_arithmetic.py:247-267]()

The `BasicArithmeticCurriculum` defines two difficulty dimensions:
- `num_terms`: Controls how many terms appear in arithmetic expressions
- `num_digits`: Controls how large the numbers are

As these levels increase, the arithmetic problems become more complex.

### Example 2: Mini Sudoku Curriculum

```mermaid
flowchart TD
    subgraph "MiniSudokuCurriculum"
        A["empty attribute<br>[4, 6, 8, 10, 12]"] --> B["min_empty/max_empty<br>in config"]
    end
    
    subgraph "Task Complexity Effect"
        B --> C["Controls number of<br>empty cells in puzzle"]
        C --> D["More empty cells =<br>harder puzzle"]
    end
```

Sources: [reasoning_gym/games/mini_sudoku.py:247-262]()

The `MiniSudokuCurriculum` defines a single difficulty dimension:
- `empty`: Controls how many empty cells are in the sudoku puzzle

As the level increases, more cells are empty, making the puzzle more challenging.

### Example 3: String Insertion Curriculum

```mermaid
flowchart TD
    subgraph "StringInsertionCurriculum"
        A["string_length attribute<br>[10, 50, 100, 500]"] --> B["min_string_length/<br>max_string_length<br>in config"]
    end
    
    subgraph "Task Complexity Effect"
        B --> C["Controls length of<br>strings to manipulate"]
        C --> D["Longer strings =<br>more complex patterns<br>to identify"]
    end
```

Sources: [reasoning_gym/algorithmic/string_insertion.py:120-135]()

The `StringInsertionCurriculum` defines a difficulty dimension based on string length:
- `string_length`: Controls the length of strings that need to be manipulated
- Longer strings create more complex pattern matching and manipulation exercises

## Testing a Curriculum

When implementing a curriculum, it's important to test it to ensure it behaves as expected. You can use patterns from the test files to verify your implementation:

```python
# Create the curriculum
curriculum = MyTaskCurriculum()

# Define base configuration values
base_value = {"size": 100, "seed": 42}

# Generate a configuration
base_cfg = curriculum.generate_configuration(base_value)

# Test incrementing attribute levels
curriculum.increment_attr_level("complexity")
increased_cfg = curriculum.generate_configuration(base_value)

# Verify expected changes
assert increased_cfg.min_complexity == expected_min_value
assert increased_cfg.max_complexity == expected_max_value
```

Sources: [tests/test_basic_arithmetic.py:103-149](), [tests/test_string_insertion.py:264-286]()

## Integration with Training Systems

To use curricula in training, you'll typically:

1. Create an initial curriculum for each task type
2. Generate datasets with the current difficulty level
3. Evaluate model performance on the current difficulty
4. Increase difficulty when performance exceeds a threshold

```mermaid
sequenceDiagram
    participant Trainer
    participant Curriculum
    participant Dataset
    participant Model
    
    Trainer->>Curriculum: initialize()
    loop Training Process
        Trainer->>Curriculum: generate_configuration(base_config)
        Curriculum-->>Trainer: config with current difficulty
        Trainer->>Dataset: create_dataset(config)
        Dataset-->>Trainer: task_dataset
        Trainer->>Model: train(task_dataset)
        Model-->>Trainer: performance metrics
        
        alt Performance > threshold
            Trainer->>Curriculum: increment_attr_level(attribute)
            Note over Curriculum: Difficulty increased
        else Performance < failure_threshold
            Trainer->>Curriculum: decrement_attr_level(attribute)
            Note over Curriculum: Difficulty decreased
        end
    end
```

Sources: [training/configs/intra_generalisation/algorithmic_qwen_3b.yaml:25-36](), [training/configs/intra_generalisation/algebra_qwen_3b.yaml:23-34]()

The training configuration from the examples includes curriculum settings:

```yaml
curriculum:
  enabled: True
  schedule:
    automatic: True
    update_steps: 30 # Automatically update curriculum after 30 steps
  last_k: 20  # Consider last 20 examples for performance evaluation
  success_threshold: 0.70  # Increase difficulty when accuracy > 70%
  failure_threshold: 0.10  # Decrease difficulty when accuracy < 10%
```

## Best Practices for Curriculum Implementation

1. **Start Simple**: Begin with fewer, well-defined difficulty dimensions
2. **Clear Progression**: Define logical progression steps that increase complexity gradually
3. **Validate Ranges**: Use the `validate()` method in your config to ensure parameters remain valid
4. **Test Thoroughly**: Verify that incrementing and decrementing each attribute behaves as expected
5. **Document Effects**: Clearly describe how each attribute affects task difficulty
6. **Balance Dimensions**: Consider how multiple difficulty dimensions interact with each other

By following these guidelines, you can create effective curricula that help models learn progressively more complex reasoning tasks.

Sources: [tests/test_chain_sum.py:133-157](), [tests/test_products.py:153-177](), [tests/test_string_manipulation.py:264-286]()

---

# Page: Evaluation Framework

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/README.md](eval/README.md)
- [eval/eval.py](eval/eval.py)
- [eval/eval_config.py](eval/eval_config.py)
- [eval/generate_config.py](eval/generate_config.py)
- [examples/OpenRLHF/.gitignore](examples/OpenRLHF/.gitignore)
- [examples/OpenRLHF/custom_reward.py](examples/OpenRLHF/custom_reward.py)
- [examples/OpenRLHF/custom_reward_ppo.sh](examples/OpenRLHF/custom_reward_ppo.sh)
- [reasoning_gym/dataset.py](reasoning_gym/dataset.py)
- [reasoning_gym/utils.py](reasoning_gym/utils.py)
- [tests/test_dataset.py](tests/test_dataset.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



The Evaluation Framework is a robust, asynchronous system for evaluating language model performance on reasoning tasks from the Reasoning Gym. It provides standardized methods to measure model accuracy across diverse reasoning tasks, supports concurrent API calls, and includes features for resuming evaluations and aggregating results. This document details the architecture, components, and usage of the evaluation framework.

For information about the Curriculum Learning system that controls task difficulty, see [Curriculum Learning](#7).

## Architecture Overview

The evaluation framework is designed to efficiently test language models on reasoning tasks via API-based integrations. It organizes datasets into categories, handles concurrent evaluation, and provides comprehensive scoring and result analysis.

```mermaid
flowchart TB
    subgraph "Evaluation Framework"
        direction TB
        EvalConfig["EvalConfig\nConfiguration"]
        AsyncEval["AsyncModelEvaluator\nEvaluation Controller"]
        CheckpointMgr["CheckpointManager\nResumable Evaluation"]
        Utils["Utility Functions\nAnswer Extraction & Scoring"]
        
        EvalConfig --> AsyncEval
        AsyncEval --> CheckpointMgr
        AsyncEval --> Utils
        
        subgraph "Evaluation Process"
            Dataset["ProceduralDataset"]
            OpenRouter["OpenRouter API"]
            Results["Evaluation Results"]
            Summary["Result Summary"]
            
            Dataset --> AsyncEval
            AsyncEval --> OpenRouter
            OpenRouter --> AsyncEval
            AsyncEval --> Results
            Results --> Summary
        end
    end
    
    subgraph "External Components"
        ReasoningGym["Reasoning Gym Datasets"]
        APIKey["OpenRouter API Key"]
        ModelProviders["Model Providers\n(e.g., Anthropic, OpenAI)"]
    end
    
    ReasoningGym --> Dataset
    APIKey --> OpenRouter
    ModelProviders --> OpenRouter
```

Sources: [eval/eval.py:1-925](), [eval/README.md:1-200]()

## Key Components

### AsyncModelEvaluator

The `AsyncModelEvaluator` is the central component responsible for coordinating the evaluation process. It handles API calls, processes responses, and calculates evaluation metrics.

```mermaid
classDiagram
    class AsyncModelEvaluator {
        +config: EvalConfig
        +client: AsyncOpenAI
        +semaphore: Semaphore
        +checkpoint_manager: CheckpointManager
        +get_model_response(prompt)
        +process_entry(dataset, entry, index, name)
        +evaluate_dataset(category, config)
        +evaluate_category(config)
        +evaluate_all()
        +generate_summary(results)
        +save_results(results)
    }
    
    class CheckpointManager {
        +output_dir: Path
        +completed_datasets: set
        +previous_category_results: dict
        +load_checkpoint()
        +is_dataset_completed(category, dataset)
        +mark_dataset_completed(category, dataset)
        +get_dataset_result(category, dataset)
    }
    
    AsyncModelEvaluator --> CheckpointManager: uses
```

Sources: [eval/eval.py:163-774]()

### Configuration Classes

The evaluation framework uses a hierarchical configuration system that defines how datasets and evaluation parameters are organized.

```mermaid
classDiagram
    class EvalConfig {
        +model: str
        +provider: str
        +system_prompt: str
        +output_dir: str
        +max_concurrent: int
        +categories: list[CategoryConfig]
        +get_system_prompt()
        +from_yaml(yaml_path)
        +from_json(json_path)
    }
    
    class CategoryConfig {
        +category: str
        +datasets: list[DatasetConfig]
    }
    
    class DatasetConfig {
        +dataset: str
        +size: int
        +seed: int
        +params: dict
    }
    
    EvalConfig *-- CategoryConfig: contains
    CategoryConfig *-- DatasetConfig: contains
```

Sources: [eval/eval_config.py:1-182]()

## Evaluation Workflow

The evaluation process follows a sequence of operations from configuration to result aggregation:

```mermaid
sequenceDiagram
    participant User
    participant EvalPy as "eval.py"
    participant Config as "EvalConfig"
    participant Evaluator as "AsyncModelEvaluator"
    participant Datasets as "Reasoning Gym Datasets"
    participant API as "OpenRouter API"
    participant Results as "Results Processing"
    
    User->>EvalPy: Run eval.py with config
    EvalPy->>Config: Load config (YAML/JSON)
    Config->>Evaluator: Initialize evaluator
    
    loop For each category
        loop For each dataset
            Evaluator->>Datasets: Create dataset instance
            
            loop For each example
                Evaluator->>Evaluator: Generate prompt
                Evaluator->>API: Send API request
                API-->>Evaluator: Return model response
                Evaluator->>Evaluator: Extract answer
                Evaluator->>Datasets: Score answer
                Evaluator->>Results: Record result
            end
            
            Evaluator->>Results: Calculate dataset metrics
            Evaluator->>Results: Save dataset results
        end
        Evaluator->>Results: Update partial summary
    end
    
    Evaluator->>Results: Generate final summary
    Results-->>User: Display evaluation summary
```

Sources: [eval/eval.py:383-686]()

## Configuration

The evaluation framework uses YAML or JSON configuration files to specify which datasets to evaluate, model parameters, and evaluation settings.

### Basic Configuration Structure

```yaml
model: "anthropic/claude-3.5-sonnet"
provider: "Anthropic"
output_dir: "results"
max_concurrent: 5
default_size: 50
default_seed: 45
system_prompt_id: "default"  # or "direct", "simple", etc.

categories:
  - category: "algorithmic"
    datasets:
      - dataset: "count_primes"
      - dataset: "game_of_life"
      
  - category: "arithmetic"
    datasets:
      - dataset: "chain_sum"
        size: 20
        seed: 123
        params:
          min_digits: 2
          allow_negation: true
```

You can specify system prompts using predefined IDs or custom text:

| System Prompt ID | Purpose |
|------------------|---------|
| "default" | Step-by-step reasoning with answer tags |
| "direct" | Direct answer only with answer tags |
| "simple" | Concise reasoning with answer tags |
| "DeepSeekZero" | Specialized format for DeepSeek models |
| "chain_of_draft" | Minimal draft thinking steps |

Sources: [eval/README.md:46-113](), [reasoning_gym/utils.py:7-21]()

## Running Evaluations

The evaluation script provides several command-line options for customizing evaluation runs:

```
python eval.py --config config.yaml [options]
```

Key options include:

| Option | Description |
|--------|-------------|
| `--model MODEL` | Override model specified in config |
| `--output-dir DIR` | Override output directory |
| `--category CATEGORY` | Evaluate only datasets from this category |
| `--max-concurrent NUM` | Maximum number of concurrent API calls |
| `--n NUM` | Number of completions per prompt |
| `--base-url URL` | API base URL (default: OpenRouter) |
| `--save-metadata` | Save entry metadata in results |
| `--full-results` | Save the full results file |
| `--verbose` | Print detailed model responses |
| `--resume DIR` | Resume evaluation from specified directory |

Sources: [eval/eval.py:7-25]()

### Generating Configurations

The framework includes a utility script for generating configuration files:

```
python generate_config.py --output my_config.yaml --model "anthropic/claude-3.5-sonnet" --category algorithmic
```

This generates a configuration file with all registered datasets from the specified category.

Sources: [eval/generate_config.py:1-133]()

## Result Processing and Output

The evaluation framework produces structured output directories with detailed results:

```mermaid
flowchart LR
    subgraph "Results Directory Structure"
        direction TB
        ResultsDir["results/"]
        ModelDir["model_name_timestamp/"]
        SummaryFile["summary.json"]
        ResultsFile["results.json"]
        
        subgraph CategoryDirs["Category Directories"]
            AlgoDir["algorithmic/"]
            ArithDir["arithmetic/"]
            GraphDir["graphs/"]
        end
        
        subgraph DatasetResults["Dataset Result Files"]
            AlgoFiles["dataset1.json\ndataset2.json"]
            ArithFiles["dataset3.json\ndataset4.json"]
        end
        
        ResultsDir --> ModelDir
        ModelDir --> SummaryFile
        ModelDir --> ResultsFile
        ModelDir --> CategoryDirs
        AlgoDir --> AlgoFiles
        ArithDir --> ArithFiles
    end
```

### Result Metrics

For each dataset entry, the framework calculates:

- **Best score**: Highest score among multiple completions (if `--n > 1`)
- **Mean score**: Average score across all completions
- **Success rate**: Percentage of correct answers (score = 1.0)

The summary also includes aggregate metrics across datasets and categories.

Sources: [eval/eval.py:569-586](), [eval/eval.py:688-729]()

## Resumable Evaluations

The framework includes a robust checkpointing system that allows interrupted evaluations to be resumed:

```mermaid
sequenceDiagram
    participant User
    participant Eval as "eval.py"
    participant CheckpointMgr as "CheckpointManager"
    participant FileSystem as "File System"
    
    User->>Eval: Run evaluation
    
    loop For each dataset
        Eval->>CheckpointMgr: is_dataset_completed?
        CheckpointMgr-->>Eval: check result
        
        alt Dataset not completed
            Eval->>Eval: Evaluate dataset
            Eval->>CheckpointMgr: mark_dataset_completed
            CheckpointMgr->>FileSystem: Save checkpoint
            Eval->>FileSystem: Save dataset results
        else Dataset already completed
            Eval->>CheckpointMgr: get_dataset_result
            CheckpointMgr-->>FileSystem: Load previous results
            FileSystem-->>Eval: Return loaded results
        end
    end
    
    User->>Eval: Interrupt evaluation
    
    Note over User,FileSystem: Later...
    
    User->>Eval: Resume with --resume flag
    Eval->>CheckpointMgr: load_checkpoint
    CheckpointMgr->>FileSystem: Read checkpoint file
    FileSystem-->>CheckpointMgr: Return completed datasets
    
    Note over Eval,FileSystem: Continue from where it left off
```

Sources: [eval/eval.py:46-141](), [eval/eval.py:515-539]()

## Integration with Training Frameworks

The evaluation framework can be integrated with training frameworks like OpenRLHF for reinforcement learning from model feedback.

```mermaid
flowchart LR
    subgraph "Training Workflow"
        ReasoningGym["Reasoning Gym Datasets"]
        Evaluator["Evaluation Framework"]
        OpenRLHF["OpenRLHF"]
        Optimizer["PPO Optimizer"]
        
        ReasoningGym --> |"Task Definitions"| OpenRLHF
        Evaluator --> |"Reward Function"| OpenRLHF
        OpenRLHF --> |"Experience"| Optimizer
        Optimizer --> |"Model Updates"| OpenRLHF
    end
```

The `examples/OpenRLHF` directory contains integration examples that use the Reasoning Gym dataset for fine-tuning models with reinforcement learning.

Sources: [examples/OpenRLHF/custom_reward.py:82-497](), [examples/OpenRLHF/custom_reward_ppo.sh:1-35]()

## Answer Extraction and Scoring

The framework includes utility functions for extracting and scoring model answers:

```mermaid
flowchart LR
    subgraph "Answer Processing"
        ModelResponse["Model Response"]
        ExtractAnswer["extract_answer()"]
        ScoreAnswer["score_answer()"]
        Reward["Reward Score\n(0.0 to 1.0)"]
        
        ModelResponse --> ExtractAnswer
        ExtractAnswer --> |"Extracted Answer"| ScoreAnswer
        ScoreAnswer --> Reward
    end
```

The `extract_answer` function uses regular expressions to extract answers from tagged model responses:

```python
def extract_answer(completion: str, tag_name: str = "answer", strip: bool = True) -> Optional[str]:
    regex = f"<{tag_name}>\\s?(.*?)\\s?</{tag_name}>"
    matches = list(re.finditer(regex, completion, flags=re.DOTALL))
    if not matches:
        return None
    answer = matches[-1].group(1)
    if strip:
        answer = answer.strip()
    return answer
```

Each dataset implements a `score_answer` method that measures the correctness of model answers, returning a score between 0.0 and 1.0.

Sources: [reasoning_gym/utils.py:24-38](), [reasoning_gym/dataset.py:63-72]()

## Summary

The Evaluation Framework provides a comprehensive system for evaluating language model performance on reasoning tasks. Key features include:

1. **Asynchronous evaluation**: Efficiently tests models using concurrent API calls
2. **Configurable datasets**: Supports customized dataset parameters and sampling
3. **Resumable evaluation**: Handles interruptions with checkpoint management
4. **Structured results**: Produces detailed metrics and summary statistics
5. **Integration support**: Works with training frameworks like OpenRLHF

By following the configuration and usage guidelines in this document, you can effectively evaluate and compare model performance across diverse reasoning tasks.

---

# Page: Async Model Evaluator

# Async Model Evaluator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/README.md](eval/README.md)
- [eval/eval.py](eval/eval.py)
- [eval/eval_config.py](eval/eval_config.py)
- [eval/generate_config.py](eval/generate_config.py)

</details>



## Purpose and Scope

The Async Model Evaluator is a core component of the Reasoning Gym evaluation framework designed to efficiently test language models on various reasoning tasks. This system enables concurrent evaluation of models against procedural datasets via APIs (primarily OpenRouter), with built-in support for checkpoint management, configuration, and result aggregation.

This document covers the architecture, workflow, and key components of the asynchronous evaluation system. For information about evaluation configuration and result interpretation, see [Configuration and Results](#8.2).

## System Overview

The Async Model Evaluator provides a robust framework for testing model performance on reasoning tasks through asynchronous API calls. It manages concurrent requests, handles retries and rate limiting, scores model responses, and aggregates results into useful summaries.

```mermaid
flowchart TD
    subgraph "Evaluation Framework"
        Config["EvalConfig"] --> Evaluator["AsyncModelEvaluator"]
        Evaluator --> Checkpoint["CheckpointManager"]
        Evaluator -->|"async API calls"| OpenRouter["OpenRouter API"]
        Checkpoint -->|"load/save progress"| ResultsDir["Results Directory"]
        
        Evaluator -->|"creates"| Results["Evaluation Results"]
        Results --> Summary["Result Summary"]
        Results --> DatasetResults["Dataset Results"]
    end
    
    subgraph "Reasoning Gym"
        Datasets["ProceduralDatasets"] --> DatasetFactory["Dataset Factory"]
        DatasetFactory -->|"creates"| Dataset["Dataset Instance"] 
    end
    
    Dataset -->|"provides tasks"| Evaluator
    Dataset -->|"scores answers"| Evaluator
```

**Diagram: Async Model Evaluator System Overview**

Sources: [eval/eval.py:163-773](), [eval/README.md:1-50]()

## Key Components

The evaluation system consists of several key components that work together to manage the evaluation process:

### AsyncModelEvaluator

The `AsyncModelEvaluator` class is the central component that orchestrates the entire evaluation process. It handles API communication, processes responses, manages concurrency, and aggregates results.

Key responsibilities:
- Making asynchronous API calls to language models
- Processing and scoring model responses 
- Managing evaluation workflow across categories and datasets
- Generating result summaries

Sources: [eval/eval.py:163-773]()

### CheckpointManager

The `CheckpointManager` enables resumable evaluations by tracking progress and persisting state between runs. This allows interrupted evaluations to be continued from where they left off.

Key responsibilities:
- Tracking completed datasets
- Saving and loading checkpoints
- Managing previously completed results

Sources: [eval/eval.py:46-141]()

### Configuration System

The configuration system uses a hierarchical structure to define evaluation parameters:

```mermaid
classDiagram
    class EvalConfig {
        +model: str
        +provider: Optional[str]
        +system_prompt: Optional[str]
        +max_concurrent: int
        +categories: list[CategoryConfig]
        +get_system_prompt()
    }

    class CategoryConfig {
        +category: str
        +datasets: list[DatasetConfig]
    }

    class DatasetConfig {
        +dataset: str
        +size: int
        +seed: Optional[int]
        +params: dict[str, Any]
    }

    EvalConfig --> CategoryConfig: contains
    CategoryConfig --> DatasetConfig: contains
```

**Diagram: Evaluation Configuration Classes**

Sources: [eval/eval_config.py:24-181]()

## Evaluation Workflow

The evaluation process follows a structured workflow to systematically evaluate models across multiple datasets and categories.

```mermaid
flowchart TB
    Start["Start Evaluation"] --> CreateDir["Create Output Directory"]
    CreateDir --> LoadCP["Load Checkpoint"]
    LoadCP --> ProcessCategories["Process Categories"]
    
    subgraph "Category Processing"
        ProcessCategories --> ProcessDatasets["Process Datasets"]
        ProcessDatasets --> UpdatePartial["Update Partial Summary"]
        UpdatePartial --> NextCategory["Next Category"]
        NextCategory -->|"More categories"| ProcessDatasets
    end
    
    subgraph "Dataset Processing"
        ProcessDatasets --> CheckComplete["Check if Completed"]
        CheckComplete -->|"Completed"| GetPrevious["Get Previous Results"]
        CheckComplete -->|"Not completed"| CreateDataset["Create Dataset"]
        CreateDataset --> ProcessEntries["Process Entries"]
        
        ProcessEntries --> ScoreResponses["Score Responses"]
        ScoreResponses --> AggregateScores["Aggregate Scores"]
        AggregateScores --> SaveDatasetResults["Save Dataset Results"]
        SaveDatasetResults --> MarkCompleted["Mark Dataset Completed"]
        
        GetPrevious --> NextDataset["Next Dataset"]
        MarkCompleted --> NextDataset
        NextDataset -->|"More datasets"| CheckComplete
    end
    
    NextCategory -->|"No more categories"| GenerateSummary["Generate Summary"]
    GenerateSummary --> SaveResults["Save Results"]
    SaveResults --> End["End Evaluation"]
```

**Diagram: Evaluation Workflow Process**

Sources: [eval/eval.py:646-687](), [eval/eval.py:608-644](), [eval/eval.py:515-607]()

## Entry Processing

Individual dataset entries are processed as follows:

```mermaid
sequenceDiagram
    participant Evaluator as "AsyncModelEvaluator"
    participant API as "OpenRouter API"
    participant Dataset as "ProceduralDataset"
    
    Evaluator->>Evaluator: get dataset entry
    Evaluator->>API: send prompt with retry logic
    API-->>Evaluator: model responses
    Evaluator->>Evaluator: extract answer
    Evaluator->>Dataset: score_answer()
    Dataset-->>Evaluator: answer score
    Evaluator->>Evaluator: record best and mean scores
    Evaluator->>Evaluator: save completion results
```

**Diagram: Entry Processing Sequence**

Sources: [eval/eval.py:383-514](), [eval/eval.py:344-381](), [eval/eval.py:287-343]()

## API Integration

The evaluator uses an asynchronous client to communicate with model APIs:

```mermaid
flowchart LR
    Evaluator["AsyncModelEvaluator"] -->|"AsyncOpenAI client"| OpenRouter["OpenRouter API"]
    OpenRouter --> Models["Language Models"]
    Models -->|"Claude, GPT-4, etc."| Responses["Model Responses"]
    Responses --> Evaluator
    
    subgraph "Request Parameters"
        SystemPrompt["System Prompt"]
        UserPrompt["User Prompt"]
        SamplingParams["Sampling Parameters"]
    end
    
    SystemPrompt --> Evaluator
    UserPrompt --> Evaluator
    SamplingParams --> Evaluator
```

**Diagram: API Integration Architecture**

Sources: [eval/eval.py:287-343](), [eval/eval.py:173-203]()

## Result Structure

Evaluation results are organized hierarchically:

- **Results**: Top-level container with metadata and categories
  - **Categories**: Groups datasets by category
    - **Datasets**: Individual dataset results with configuration and scores
      - **Entries**: Individual task results with questions, answers, scores

The system generates both detailed results for each dataset and aggregated summaries:

```mermaid
flowchart TD
    Results["Results"] --> Metadata["Metadata"]
    Results --> Categories["Categories List"]
    Results --> Summary["Summary"]
    
    Categories --> Category1["Category 1"]
    Categories --> Category2["Category 2"]
    
    Category1 --> Dataset1["Dataset 1"]
    Category1 --> Dataset2["Dataset 2"]
    
    Dataset1 --> Metrics["Average Scores"]
    Dataset1 --> Config["Dataset Config"]
    Dataset1 --> Entries["Entry Results"]
    
    Entries --> Entry1["Entry 1"]
    Entries --> Entry2["Entry 2"]
    
    Entry1 --> Question["Question"]
    Entry1 --> ExpectedAnswer["Expected Answer"]
    Entry1 --> ModelAnswer["Model Answer"]
    Entry1 --> Score["Score"]
```

**Diagram: Result Structure**

Sources: [eval/eval.py:688-729](), [eval/eval.py:731-772]()

## Output Directory Structure

Results are organized in a directory structure that corresponds to the evaluation hierarchy:

```
results/
└── model-name_timestamp/
    ├── summary.json             # Aggregated results summary
    ├── results.json             # Full results (if save_full_results=True)
    ├── checkpoint.json          # Checkpoint for resuming evaluation
    ├── category1/
    │   ├── dataset1.json        # Individual dataset results
    │   └── dataset2.json
    └── category2/
        ├── dataset3.json
        └── dataset4.json
```

Sources: [eval/README.md:180-197](), [eval/eval.py:242-257]()

## Usage

The Async Model Evaluator is typically used through the command-line interface provided by the `eval.py` script. It accepts configuration files in YAML or JSON format that define the evaluation parameters.

### Basic Command

```
python eval.py --config config.yaml [options]
```

### Key Options

- `--model`: Override model specified in config
- `--output-dir`: Override output directory 
- `--category`: Evaluate only datasets from this category
- `--max-concurrent`: Maximum number of concurrent API calls
- `--n`: Number of completions per prompt
- `--full-results`: Save the full detailed results
- `--resume`: Resume evaluation from a specified directory

Sources: [eval/README.md:146-177](), [eval/eval.py:1-42]()

## Configuration Format

Evaluations are configured using YAML or JSON files with the following structure:

```yaml
model: "meta-llama/llama-3.3-70b-instruct"
provider: "Hyperbolic"  # Optional provider name
output_dir: "results"
max_concurrent: 10
default_size: 20  # Default dataset size
default_seed: 42  # Default random seed
max_tokens: 32768  # Maximum generation length
temperature: 0.6   # Generation temperature
top_p: 0.95        # Top-p sampling
completions_per_prompt: 1

categories:
  - category: "algebra"
    datasets:
      - dataset: "complex_arithmetic"
        params:
          min_real: -10
          max_real: 10
          min_imag: -10
          max_imag: 10

  - category: "arithmetic"
    datasets:
      - dataset: "chain_sum"
        size: 12  # Override default size
        seed: 43  # Override default seed
        params:
          min_digits: 2
          allow_negation: true
```

Sources: [eval/README.md:48-88](), [eval/eval_config.py:44-93]()

## Code Details

### Key Classes and Methods

| Class/Method | Description |
|---|---|
| `AsyncModelEvaluator` | Main class that orchestrates evaluation |
| `AsyncModelEvaluator.evaluate_all()` | Top-level method to evaluate all categories and datasets |
| `AsyncModelEvaluator.evaluate_category()` | Evaluates all datasets in a category |
| `AsyncModelEvaluator.evaluate_dataset()` | Evaluates a single dataset |
| `AsyncModelEvaluator.process_entry()` | Processes a single dataset entry |
| `AsyncModelEvaluator.get_model_response()` | Gets responses from the model API |
| `CheckpointManager` | Manages checkpoints for resumable evaluation |
| `EvalConfig` | Configuration class for evaluations |

Sources: [eval/eval.py:163-773](), [eval/eval.py:46-141](), [eval/eval_config.py:44-93]()

## Integration with Reasoning Gym

The Async Model Evaluator integrates with the core Reasoning Gym framework by:

1. Using the dataset factory to create dataset instances
2. Leveraging dataset scoring methods to evaluate model responses
3. Supporting the curriculum system through dataset configuration
4. Working with all task domains

Sources: [eval/eval.py:561-568](), [eval/eval.py:419]()

## Advanced Features

### Resumable Evaluation

The checkpoint system enables resuming interrupted evaluations:

```mermaid
flowchart LR
    Start["Start Evaluation"] --> CheckResume{"Resume specified?"}
    CheckResume -->|"Yes"| LoadDir["Load existing directory"]
    CheckResume -->|"No"| CreateDir["Create new directory"]
    
    LoadDir --> CreateCPM["Create CheckpointManager"]
    CreateDir --> CreateCPM
    
    CreateCPM --> LoadCP["Load checkpoint file"]
    LoadCP --> CheckDataset{"Dataset completed?"}
    
    CheckDataset -->|"Yes"| LoadPrev["Load previous results"]
    CheckDataset -->|"No"| EvalDataset["Evaluate dataset"]
    
    LoadPrev --> NextDataset["Next dataset"]
    EvalDataset --> SaveCP["Save checkpoint"]
    SaveCP --> NextDataset
    
    NextDataset --> CheckMore{"More datasets?"}
    CheckMore -->|"Yes"| CheckDataset
    CheckMore -->|"No"| End["End Evaluation"]
```

**Diagram: Resumable Evaluation Flow**

Sources: [eval/eval.py:46-141](), [eval/eval.py:213-241](), [eval/README.md:164-177]()

### Concurrent API Requests

The evaluator uses asyncio to manage concurrent API calls while respecting rate limits:

```mermaid
flowchart LR
    Evaluator["AsyncModelEvaluator"] -->|"create tasks"| Tasks["Async Tasks"]
    Tasks -->|"semaphore controlled"| API["API Requests"]
    API -->|"rate limited"| OpenRouter["OpenRouter API"]
    OpenRouter --> Responses["Model Responses"]
    Responses -->|"gather results"| Evaluator
```

**Diagram: Concurrent API Request Management**

Sources: [eval/eval.py:344-381](), [eval/eval.py:202]()

## Conclusion

The Async Model Evaluator provides a powerful, flexible framework for evaluating language model performance on reasoning tasks. Its asynchronous architecture enables efficient evaluation at scale, while the checkpoint system supports robust, resumable operation. By integrating with the Reasoning Gym dataset ecosystem, it provides a comprehensive solution for measuring and comparing model capabilities across diverse reasoning domains.

---

# Page: Configuration and Results

# Configuration and Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/README.md](eval/README.md)
- [eval/eval.py](eval/eval.py)
- [eval/eval_config.py](eval/eval_config.py)
- [eval/generate_config.py](eval/generate_config.py)

</details>



This page explains how to configure the Reasoning Gym evaluation framework and interpret its results. The evaluation framework allows you to systematically test language models on a wide variety of reasoning tasks and analyze their performance. For information about the evaluation process itself, see [Async Model Evaluator](#8.1).

## Configuration System

The Reasoning Gym evaluation framework uses a configuration-based approach to specify which models to evaluate, which datasets to use, and how to run the evaluation. Configuration files can be written in YAML or JSON format.

### Configuration Structure

The configuration system is organized hierarchically with three main components:

```mermaid
classDiagram
    class EvalConfig {
        +model: str
        +provider: Optional[str]
        +system_prompt: Optional[str]
        +system_prompt_id: Optional[str]
        +output_dir: str
        +max_concurrent: int
        +default_size: int
        +default_seed: Optional[int]
        +max_tokens: Optional[int]
        +temperature: Optional[float]
        +top_p: Optional[float]
        +completions_per_prompt: int
        +categories: list[CategoryConfig]
        +get_system_prompt()
    }
    
    class CategoryConfig {
        +category: str
        +datasets: list[DatasetConfig]
    }
    
    class DatasetConfig {
        +dataset: str
        +size: int
        +seed: Optional[int]
        +params: dict[str, Any]
    }
    
    EvalConfig --> CategoryConfig : contains
    CategoryConfig --> DatasetConfig : contains
```

Sources: [eval/eval_config.py:24-181]()

### Configuration Parameters

The main configuration parameters are:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `model` | Model identifier (e.g., "meta-llama/llama-3.3-70b-instruct") | Required |
| `provider` | Provider name for routing (e.g., "Anthropic", "OpenAI") | None |
| `system_prompt` | Custom system prompt text | None |
| `system_prompt_id` | ID of predefined system prompt | None |
| `output_dir` | Directory to save evaluation results | "results" |
| `max_concurrent` | Maximum number of concurrent API calls | 10 |
| `default_size` | Default dataset size | 500 |
| `default_seed` | Default random seed | None |
| `max_tokens` | Maximum number of tokens to generate | 32768 |
| `temperature` | Sampling temperature | 0.6 |
| `top_p` | Nucleus sampling parameter | 0.95 |
| `completions_per_prompt` | Number of completions per prompt | 1 |
| `categories` | List of categories to evaluate | [] |

Sources: [eval/eval_config.py:44-64]()

### Creating Configurations

You can create configuration files manually or use the provided `generate_config.py` script:

```mermaid
flowchart TD
    Start["generate_config.py"] --> Options["Command Line Options:
    --model
    --provider
    --size
    --seed
    --category
    --include-params"]
    
    Options --> CollectDatasets["Collect datasets 
    from DATASETS registry"]
    
    CollectDatasets --> GroupByCategory["Group datasets
    by category"]
    
    GroupByCategory --> CreateConfig["Create EvalConfig structure"]
    
    CreateConfig --> WriteYAML["Write YAML configuration file"]
```

Sources: [eval/generate_config.py:39-97]()

#### Example Configuration

Here's an example configuration file:

```yaml
model: "meta-llama/llama-3.3-70b-instruct"
provider: "Hyperbolic"
output_dir: "results"
max_concurrent: 10
default_size: 20
default_seed: 42
max_tokens: 32768
temperature: 0.6
top_p: 0.95
completions_per_prompt: 1
system_prompt_id: "default"

categories:
  - category: "arithmetic"
    datasets:
      - dataset: "chain_sum"
        size: 12
        seed: 43
        params:
          min_digits: 2
          allow_negation: true
          
      - dataset: "products"
        size: 10
        params:
          min_digits: 2
          allow_negation: true
```

Sources: [eval/README.md:48-88]()

## Evaluation Results Structure

When you run an evaluation, the framework generates a structured set of result files:

```mermaid
flowchart TD
    OutputDir["Output Directory
    {model}_{timestamp}/"] --> Summary["summary.json
    (Overall metrics)"]
    
    OutputDir --> ResultsFile["results.json
    (Optional, full results)"]
    
    OutputDir --> Categories["Category Directories"]
    
    Categories --> Category1["category1/"]
    Categories --> Category2["category2/"]
    
    Category1 --> Dataset1["dataset1.json"]
    Category1 --> Dataset2["dataset2.json"]
    
    Category2 --> Dataset3["dataset3.json"]
    
    Dataset1 --> EntryResults["Per-entry results
    - question
    - expected_answer
    - best_model_answer
    - best_score
    - mean_score
    - completions"]
```

Sources: [eval/eval.py:186-197](), [eval/README.md:186-197]()

### Output Directory Structure

The results are organized into a hierarchical directory structure:

```
results/
└── model_name_20250227_162030/
    ├── summary.json
    ├── results.json
    ├── category1/
    │   └── dataset1.json
    └── category2/
        ├── dataset2.json
        └── dataset3.json
```

The output directory name is automatically generated using the model name and timestamp. If evaluating a single category, the category name is also included in the directory name.

Sources: [eval/eval.py:213-241](), [eval/README.md:186-197]()

## Result Files and Formats

### Summary File

The `summary.json` file contains aggregated metrics across all evaluated datasets:

```json
{
  "total_datasets": 3,
  "total_examples": 42,
  "dataset_best_scores": {
    "dataset1": 0.85,
    "dataset2": 0.92,
    "dataset3": 0.78
  },
  "dataset_mean_scores": {
    "dataset1": 0.81,
    "dataset2": 0.89,
    "dataset3": 0.75
  },
  "timestamp": "2023-07-01T12:34:56",
  "git_hash": "abc123def456",
  "model": "meta-llama/llama-3.3-70b-instruct",
  "provider": "Hyperbolic",
  "system_prompt": "You are a helpful assistant...",
  "max_tokens": 32768,
  "temperature": 0.6,
  "top_p": 0.95,
  "completions_per_prompt": 1,
  "duration_seconds": 1234.56
}
```

The summary includes:
- Total number of datasets and examples evaluated
- Best and mean scores for each dataset
- Configuration parameters used for the evaluation
- Execution metadata (timestamp, duration, git hash)

Sources: [eval/eval.py:688-727](), [eval/eval.py:750-768]()

### Dataset Result Files

Each dataset gets its own result file with detailed information:

```json
{
  "name": "dataset_name",
  "category": "category_name",
  "average_best_score": 0.85,
  "average_mean_score": 0.81,
  "total_examples": 20,
  "config": {
    "size": 20,
    "seed": 42,
    "param1": "value1"
  },
  "system_prompt": "You are a helpful assistant...",
  "completions_per_prompt": 1,
  "results": [
    {
      "question": "What is 2+2?",
      "expected_answer": "4",
      "best_model_answer": "4",
      "best_full_model_response": "The answer is 4.",
      "best_score": 1.0,
      "mean_score": 1.0,
      "completions": [
        {
          "model_answer": "4",
          "full_model_response": "The answer is 4.",
          "score": 1.0
        }
      ]
    },
    // More entries...
  ]
}
```

Each dataset result file contains:
- Dataset metadata (name, category)
- Aggregate scores (average best score, average mean score)
- Configuration used for this dataset
- Detailed results for each entry in the dataset

Sources: [eval/eval.py:576-586]()

## Scoring System

The evaluation framework uses a scoring system to measure model performance:

```mermaid
flowchart TD
    ModelResponse["Model Response"] --> ExtractAnswer["extract_answer()
    Extract answer from response"]
    
    ExtractAnswer --> ScoreAnswer["dataset.score_answer()
    Score extracted answer"]
    
    ScoreAnswer --> BestScore["Track Best Score
    across completions"]
    
    ScoreAnswer --> MeanScore["Calculate Mean Score
    across completions"]
    
    BestScore --> AggregateDataset["Calculate Average 
    Best Score for Dataset"]
    
    MeanScore --> AggregateDataset
    
    AggregateDataset --> AggregateSummary["Aggregate into
    Summary Metrics"]
```

Sources: [eval/eval.py:383-514]()

### Scoring Metrics

The framework tracks two main scoring metrics:

1. **Best Score**: The highest score achieved across all completions for a given question. This represents the model's peak performance.

2. **Mean Score**: The average score across all completions for a question. This represents the model's average performance.

These scores are aggregated at the dataset level to produce:

- **Average Best Score**: The average of all best scores across the dataset
- **Average Mean Score**: The average of all mean scores across the dataset

Sources: [eval/eval.py:400-473](), [eval/eval.py:571-574]()

## Configuring Multiple Completions

You can configure the framework to generate multiple completions for each prompt, which can be useful for:

1. Assessing model variance
2. Getting more reliable performance metrics
3. Using the best response among multiple attempts

To enable multiple completions, set the `completions_per_prompt` parameter in your configuration:

```yaml
model: "meta-llama/llama-3.3-70b-instruct"
completions_per_prompt: 5  # Generate 5 completions per prompt
# Other configuration parameters...
```

The framework will make separate API calls for each completion and track both the best score (highest among all completions) and the mean score (average across all completions).

Sources: [eval/eval.py:344-381](), [eval/README.md:118-129]()

## Using Evaluation Results

The evaluation results can be used to:

1. **Compare Models**: Compare performance across different models or model configurations
2. **Analyze Task Performance**: Identify strengths and weaknesses across different reasoning tasks
3. **Identify Improvement Areas**: Find specific question types where a model struggles
4. **Track Performance Over Time**: Monitor model improvements across versions

The framework provides both high-level summary metrics and detailed per-example results to support these analyses.

### Interpreting the Console Output

When an evaluation completes, a summary is printed to the console:

```
Evaluation Summary:
------------------
Model: meta-llama/llama-3.3-70b-instruct
Provider: Hyperbolic
System Prompt: You are a helpful assistant...
Max Tokens: 32768
Temperature: 0.6
Top-p: 0.95
Completions per prompt: 1
Git Hash: abc123def456
Duration: 1234.56 seconds

Dataset Scores (in configuration order):
  Dataset Name                  Best Score    Mean Score    Examples
  ------------------------------------------------------------------
  dataset1                          85.0%         81.0%         20
  dataset2                          92.0%         89.0%         12
  dataset3                          78.0%         75.0%         10

Total datasets: 3
Total examples: 42

Results saved to: results/meta-llama_llama-3.3-70b-instruct_20250227_162030/results.json
Summary saved to: results/meta-llama_llama-3.3-70b-instruct_20250227_162030/summary.json
```

This provides a quick overview of the evaluation results, with detailed dataset scores and file locations.

Sources: [eval/eval.py:774-816]()

## Advanced Configuration Options

### Command Line Overrides

The evaluation script supports overriding configuration parameters via command line arguments:

```bash
python eval.py --config config.yaml --model "anthropic/claude-3.5-sonnet" --output-dir "custom_results" --max-concurrent 5
```

This allows for quick adjustments without modifying the configuration file.

Sources: [eval/eval.py:819-884]()

### Resumable Evaluations

The framework supports resuming interrupted evaluations through a checkpoint system:

```mermaid
flowchart TD
    StartEval["Start Evaluation"] --> CheckResumeDir["Check for
    --resume directory"]
    
    CheckResumeDir -->|Resume specified| LoadCheckpoint["Load existing
    checkpoint.json"]
    
    CheckResumeDir -->|New evaluation| CreateOutputDir["Create
    new output directory"]
    
    LoadCheckpoint --> CheckCompleted["Check which datasets
    are already completed"]
    
    CheckCompleted --> ProcessRemaining["Process remaining
    datasets"]
    
    CreateOutputDir --> ProcessAll["Process all
    datasets"]
    
    ProcessRemaining --> SaveCheckpoint["Save checkpoint
    after each dataset"]
    
    ProcessAll --> SaveCheckpoint
    
    SaveCheckpoint --> FinalResults["Generate final
    results"]
```

This allows you to safely interrupt long-running evaluations and resume them later without losing progress.

Sources: [eval/eval.py:46-140](), [eval/README.md:165-178]()

## Best Practices

1. **Start Small**: Begin with a small subset of datasets to ensure your configuration works correctly.

2. **Use Appropriate Seeds**: Set consistent seeds for reproducibility.

3. **Configure Concurrency**: Adjust `max_concurrent` based on your API rate limits and system capabilities.

4. **Multiple Completions**: Use `completions_per_prompt` > 1 for more reliable performance metrics.

5. **Save Full Results**: Use the `--full-results` flag to save complete model responses for detailed analysis.

6. **Share Results**: Upload your results to the [reasoning-gym-eval](https://github.com/open-thought/reasoning-gym-eval) repository to contribute to the community's understanding of model capabilities.

Sources: [eval/README.md:6-9](), [eval/README.md:198-199]()

---

# Page: Integration and Usage

# Integration and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GALLERY.md](GALLERY.md)
- [eval/README.md](eval/README.md)
- [eval/eval.py](eval/eval.py)
- [eval/eval_config.py](eval/eval_config.py)
- [eval/generate_config.py](eval/generate_config.py)
- [examples/OpenRLHF/.gitignore](examples/OpenRLHF/.gitignore)
- [examples/OpenRLHF/custom_reward.py](examples/OpenRLHF/custom_reward.py)
- [examples/OpenRLHF/custom_reward_ppo.sh](examples/OpenRLHF/custom_reward_ppo.sh)
- [pyproject.toml](pyproject.toml)
- [reasoning_gym/__init__.py](reasoning_gym/__init__.py)
- [reasoning_gym/dataset.py](reasoning_gym/dataset.py)
- [reasoning_gym/utils.py](reasoning_gym/utils.py)
- [scripts/generate_gallery.py](scripts/generate_gallery.py)
- [tests/test_dataset.py](tests/test_dataset.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This page provides comprehensive guidance on integrating and using the Reasoning Gym framework in various applications, evaluation tools, and training setups. For detailed information about creating custom datasets, see [Custom Dataset Creation](#9.1), and for specific training integrations, see [Training Integration](#9.2).

## Basic Integration

At its core, Reasoning Gym is designed to be easily integrated into any pipeline requiring procedural reasoning tasks. Here's a high-level overview of how the integration works:

```mermaid
flowchart TD
    subgraph "Basic Integration Flow"
        Import["1. Import Reasoning Gym"]
        Create["2. Create Dataset"]
        Access["3. Access Examples"]
        Score["4. Score Answers"]
    end
    
    Import --> Create
    Create --> Access
    Access --> Score
    
    subgraph "Advanced Integration" 
        Eval["Evaluation Framework"]
        Train["Training Integration"]
        Custom["Custom Datasets"]
    end
    
    Score --> Eval
    Score --> Train
    Create --> Custom
```

### Importing the Library

The first step is to import the library:

```python
import reasoning_gym
```

You can also import specific modules for particular task domains:

```python
from reasoning_gym import arithmetic, algorithmic, games, graphs
```

Sources: [reasoning_gym/__init__.py:1-25]()

### Creating and Using Datasets

Creating a dataset is done through the factory pattern:

```python
# Basic creation with default settings
dataset = reasoning_gym.create_dataset('chain_sum')

# With configuration parameters
dataset = reasoning_gym.create_dataset('chain_sum', 
                                      size=100, 
                                      seed=42, 
                                      min_terms=3, 
                                      max_terms=5)
```

Once created, you can access examples as a regular Python iterable:

```python
# Access a specific example
example = dataset[0]

# Iterate through examples
for example in dataset:
    question = example["question"]
    answer = example["answer"]
    metadata = example["metadata"]
    
    # Process the example...
```

Sources: [reasoning_gym/__init__.py:5-25](), [reasoning_gym/dataset.py:1-73]()

### Scoring Answers

A key feature of Reasoning Gym is the ability to score model-generated answers against ground truth:

```python
# Get an example
example = dataset[0]

# Get model response (from your LLM integration)
model_answer = "..."  # Your model's answer

# Score the answer (returns a float between 0.0 and 1.0)
score = dataset.score_answer(model_answer, example)
```

Sources: [reasoning_gym/dataset.py:63-72](), [reasoning_gym/utils.py:24-120]()

### Utility Functions

The framework provides useful utility functions for handling answers:

```python
from reasoning_gym.utils import extract_answer, format_number

# Extract answer from a completion with tags
completion = "I think the answer is <answer>42</answer>"
answer = extract_answer(completion)  # Returns "42"

# Format numbers consistently
formatted = format_number(3.14159, max_decimals=2)  # Returns "3.14"
```

Sources: [reasoning_gym/utils.py:24-38](), [reasoning_gym/utils.py:41-81]()

## Component Integration Architecture

The following diagram illustrates how the key components in Reasoning Gym connect and how they can be integrated with external systems:

```mermaid
classDiagram
    class Factory {
        +DATASETS: dict
        +register_dataset(name, dataset_cls, config_cls)
        +create_dataset(name, **kwargs)
        +get_score_answer_fn(name)
    }
    
    class ProceduralDataset {
        +config
        +seed
        +size
        +__getitem__(idx)
        +score_answer(answer, entry)
    }
    
    class ReseedingDataset {
        +dataset: ProceduralDataset
        +chunk_size: int
        +_create_chunk(chunk_num)
        +__next__()
    }
    
    class AsyncModelEvaluator {
        +config: EvalConfig
        +client: AsyncOpenAI
        +get_model_response(prompt)
        +process_entry(dataset, entry, index)
        +evaluate_dataset(category, config)
    }
    
    class CustomModelIntegration {
        +dataset: ProceduralDataset
        +evaluate()
        +train()
    }
    
    Factory --> ProceduralDataset: creates
    ProceduralDataset --> ReseedingDataset: wrapped by
    ProceduralDataset --> AsyncModelEvaluator: provides tasks
    ProceduralDataset --> CustomModelIntegration: provides tasks & rewards
```

Sources: [reasoning_gym/dataset.py:10-73](), [reasoning_gym/dataset.py:78-129](), [eval/eval.py:163-513]()

## Evaluation Framework Integration

The Reasoning Gym includes a powerful asynchronous evaluation framework for testing models on reasoning tasks.

### Evaluation Flow

```mermaid
flowchart LR
    subgraph "Evaluation Setup"
        Config["1. Configure\nEvaluation"]
        Dataset["2. Select\nDatasets"]
        Model["3. Configure\nModel API"]
    end
    
    subgraph "Evaluation Process"
        Submit["4. Submit\nTasks"]
        Process["5. Process\nResponses"]
        Score["6. Score\nAnswers"]
        Aggregate["7. Aggregate\nResults"]
    end
    
    Config --> Dataset
    Dataset --> Model
    Model --> Submit
    Submit --> Process
    Process --> Score
    Score --> Aggregate
```

### Using the Evaluation Framework

The evaluation framework can be used as follows:

```python
from eval.eval_config import EvalConfig
from eval.eval import AsyncModelEvaluator

# Load configuration from YAML
config = EvalConfig.from_yaml("config.yaml")

# Initialize evaluator
evaluator = AsyncModelEvaluator(
    config=config,
    api_key="your-api-key",
    base_url="https://openrouter.ai/api/v1",
    verbose=False
)

# Run evaluation
results = await evaluator.run_evaluation()
```

The YAML configuration structure:

```yaml
model: "meta-llama/llama-3-70b-instruct"
provider: "Anthropic"  # Optional
output_dir: "results"
max_concurrent: 10
default_size: 20  # Default size for all datasets
default_seed: 42  # Default seed for all datasets
system_prompt_id: "default"  # Use predefined prompt

categories:
  - category: "arithmetic"
    datasets:
      - dataset: "chain_sum"
        size: 50
        params:
          min_terms: 3
          max_terms: 5
```

Sources: [eval/eval.py:163-388](), [eval/eval_config.py:44-181](), [eval/README.md:1-199]()

### Handling Evaluation Results

The evaluation produces a structured output with detailed metrics:

```python
# Access results
for category in results["categories"]:
    category_name = category["name"]
    
    for dataset_result in category["datasets"]:
        dataset_name = dataset_result["name"]
        avg_score = dataset_result["average_best_score"]
        print(f"{category_name}/{dataset_name}: {avg_score:.2f}")
        
        # Access individual examples if needed
        for example in dataset_result["results"]:
            question = example["question"]
            expected = example["expected_answer"]
            model_answer = example["best_model_answer"]
            score = example["best_score"]
```

Sources: [eval/eval.py:258-286](), [eval/eval.py:474-487]()

## Data Flow Architecture

This diagram illustrates the data flow when using Reasoning Gym with models and evaluation systems:

```mermaid
flowchart TD
    Factory["reasoning_gym.create_dataset()"]
    Dataset["ProceduralDataset"]
    ModelAPI["LLM API Integration"]
    Evaluator["AsyncModelEvaluator"]
    Scoring["dataset.score_answer()"]
    Results["Evaluation Results"]
    
    Factory -->|"creates"| Dataset
    Dataset -->|"questions"| ModelAPI
    ModelAPI -->|"answers"| Scoring
    Dataset -->|"tasks"| Evaluator
    Evaluator -->|"batched requests"| ModelAPI
    ModelAPI -->|"batched responses"| Evaluator
    Evaluator -->|"score requests"| Scoring
    Scoring -->|"rewards"| Evaluator
    Evaluator -->|"aggregates"| Results
```

Sources: [reasoning_gym/dataset.py:10-73](), [eval/eval.py:163-513](), [reasoning_gym/utils.py:24-120]()

## Code-to-Concept Mapping

The following diagram maps natural language concepts to the actual code entities in Reasoning Gym:

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        Tasks["Reasoning Tasks"]
        Questions["Questions"]
        Answers["Answers"]
        Rewards["Reward Signals"]
        Models["Language Models"]
    end
    
    subgraph "Code Entities"
        ProceduralDS["ProceduralDataset"]
        Factory["create_dataset()"]
        ScoreMethod["score_answer()"]
        AsyncEval["AsyncModelEvaluator"]
        Utils["extract_answer()"]
    end
    
    Tasks ---|"implemented as"| ProceduralDS
    Questions ---|"generated by"| Factory
    Answers ---|"evaluated by"| ScoreMethod
    Rewards ---|"computed by"| ScoreMethod
    Models ---|"integrated via"| AsyncEval
    Answers ---|"extracted by"| Utils
```

Sources: [reasoning_gym/dataset.py:10-73](), [reasoning_gym/__init__.py:5-25](), [eval/eval.py:163-513](), [reasoning_gym/utils.py:24-38]()

## Infinite Dataset Generation

For training scenarios requiring unlimited examples, you can use `ReseedingDataset` to create an infinite stream of examples:

```python
from reasoning_gym.dataset import ReseedingDataset

# Create base dataset
base_dataset = reasoning_gym.create_dataset('chain_sum', seed=42)

# Create infinite dataset with specified chunk size
infinite_dataset = ReseedingDataset(base_dataset, chunk_size=500)

# Use in training loop (will never run out of examples)
for i, example in enumerate(infinite_dataset):
    if i >= 10000:  # Can specify any limit
        break
        
    # Process example...
```

Sources: [reasoning_gym/dataset.py:78-129](), [tests/test_dataset.py:7-41]()

## Gallery Integration

The Reasoning Gym includes a gallery of dataset examples that can be useful for exploration and understanding:

```python
# View all available datasets with examples
from pathlib import Path
gallery_path = Path("GALLERY.md")
if gallery_path.exists():
    print(f"Gallery available at {gallery_path}")
else:
    # Generate the gallery
    from scripts.generate_gallery import generate_gallery
    gallery_content = generate_gallery()
    with open("GALLERY.md", "w") as f:
        f.write(gallery_content)
```

Sources: [scripts/generate_gallery.py:11-84](), [GALLERY.md:1-20]()

## OpenRLHF Training Integration

Reasoning Gym can be integrated with reinforcement learning frameworks like OpenRLHF:

```mermaid
flowchart TD
    Dataset["Reasoning Gym Dataset"] -->|"provides tasks"| ReasoningGymDataset["ReasoningGymDataset Wrapper"]
    ReasoningGymDataset -->|"provides examples"| ExperienceMaker["AlgorithmicRewardExperienceMaker"]
    ExperienceMaker -->|"compute rewards"| ScoreAnswer["dataset.score_answer()"]
    ExperienceMaker -->|"provides experiences"| PPOTrainer["PPOTrainer"]
    PPOTrainer -->|"trains"| Model["Language Model"]
```

The example in `examples/OpenRLHF/` demonstrates how to use Reasoning Gym for reinforcement learning with custom rewards:

```bash
# Example command to run training
./custom_reward_ppo.sh
```

Configuration parameters in the script include:
- `--prompt_data chain_sum`: The Reasoning Gym dataset to use
- `--input_key question`: The key for input prompts
- `--normalize_reward`: Normalize the rewards
- Other PPO-specific parameters

Sources: [examples/OpenRLHF/custom_reward_ppo.sh:1-35](), [examples/OpenRLHF/custom_reward.py:45-75](), [examples/OpenRLHF/custom_reward.py:82-148]()

## Conclusion

The Reasoning Gym framework provides flexible integration options for a variety of use cases:

1. **Simple Dataset Usage**: Create datasets, access examples, and score answers
2. **Evaluation Integration**: Comprehensive evaluation of models using the AsyncModelEvaluator
3. **Training Integration**: Integration with reinforcement learning frameworks using custom rewards
4. **Custom Integration**: Build custom integrations using the ProceduralDataset interface

For more details about creating custom datasets, see [Custom Dataset Creation](#9.1), and for specific training integrations, see [Training Integration](#9.2).

Sources: [reasoning_gym/__init__.py:1-25](), [reasoning_gym/dataset.py:1-130](), [eval/eval.py:1-513](), [examples/OpenRLHF/custom_reward.py:1-647]()

---

# Page: Custom Dataset Creation

# Custom Dataset Creation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/OpenRLHF/.gitignore](examples/OpenRLHF/.gitignore)
- [examples/OpenRLHF/custom_reward.py](examples/OpenRLHF/custom_reward.py)
- [examples/OpenRLHF/custom_reward_ppo.sh](examples/OpenRLHF/custom_reward_ppo.sh)
- [reasoning_gym/algorithmic/__init__.py](reasoning_gym/algorithmic/__init__.py)
- [reasoning_gym/algorithmic/string_insertion.py](reasoning_gym/algorithmic/string_insertion.py)
- [reasoning_gym/algorithmic/string_manipulation.py](reasoning_gym/algorithmic/string_manipulation.py)
- [reasoning_gym/dataset.py](reasoning_gym/dataset.py)
- [reasoning_gym/utils.py](reasoning_gym/utils.py)
- [tests/test_dataset.py](tests/test_dataset.py)
- [tests/test_string_insertion.py](tests/test_string_insertion.py)
- [tests/test_string_manipulation.py](tests/test_string_manipulation.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



## Purpose and Scope

This document provides a comprehensive guide to creating custom procedural datasets within the Reasoning Gym framework. It covers the architecture, implementation patterns, and best practices for developing new reasoning tasks that can generate virtually unlimited training examples with algorithmic verification of answers.

For information about integrating datasets with training frameworks, see [Training Integration](#9.2).

## Dataset Architecture Overview

The Reasoning Gym framework centers around procedural dataset generators that can create reasoning tasks with varying difficulty levels. Each dataset in the framework follows a consistent structure with three core components:

```mermaid
classDiagram
    class ProceduralDataset {
        +config
        +seed
        +size
        +__getitem__(idx)
        +score_answer(answer, entry)
    }
    
    class DatasetConfig {
        +validate()
        +parameters
    }
    
    class DatasetCurriculum {
        +_define_attributes()
        +increment_attr_level(attr)
        +decrement_attr_level(attr)
        +generate_configuration(base)
    }
    
    ProceduralDataset --* DatasetConfig : contains
    DatasetCurriculum --> DatasetConfig : generates
    
    class TaskDataset {
        +__getitem__(idx)
        +score_answer(answer, entry)
    }
    
    TaskDataset --|> ProceduralDataset
```

Sources: [reasoning_gym/dataset.py:10-73]()

### Key Components

1. **Config Class**: Defines parameters controlling dataset generation, including difficulty settings
2. **Dataset Class**: Implements the procedural generation logic to create items on-demand
3. **Curriculum Class**: Controls progressive difficulty adjustment for training

These components work together to provide a flexible system for generating reasoning exercises with precise control over difficulty and content.

## Implementation Process

Creating a custom dataset in the Reasoning Gym framework involves the following steps:

```mermaid
flowchart TB
    subgraph "1. Define Configuration"
        Config["Create DataConfig Class"]
        ValidateMethod["Implement validate() method"]
    end
    
    subgraph "2. Implement Dataset"
        Dataset["Create Dataset Class"]
        GetItem["Implement __getitem__(idx)"]
        ScoreAnswer["Implement score_answer()"]
    end
    
    subgraph "3. Define Curriculum"
        Curriculum["Create Curriculum Class"]
        DefAttrs["Define attributes with difficulty levels"]
    end
    
    subgraph "4. Register Dataset"
        Register["Register with factory"]
    end
    
    Config --> ValidateMethod
    ValidateMethod --> Dataset
    Dataset --> GetItem
    GetItem --> ScoreAnswer
    ScoreAnswer --> Curriculum
    Curriculum --> DefAttrs
    DefAttrs --> Register
```

Sources: [reasoning_gym/algorithmic/string_insertion.py:32-138](), [reasoning_gym/algorithmic/string_manipulation.py:30-226]()

Let's examine each step in detail.

## 1. Creating the Configuration Class

The configuration class defines all parameters that control dataset generation. It typically uses a Python dataclass for clarity and convenience.

### Structure and Best Practices

```python
@dataclass
class YourDatasetConfig:
    # Required parameters with defaults
    min_param: int = 5     # Minimum value for parameter
    max_param: int = 20    # Maximum value for parameter
    
    # Dataset size and seed
    size: int = 500        # Virtual dataset size
    seed: Optional[int] = None  # Random seed for reproducibility
    
    def validate(self):
        """Validate configuration parameters"""
        assert self.min_param >= 5, "Minimum parameter should be at least 5"
        assert self.min_param <= self.max_param, "Minimum should be less than maximum"
```

Key characteristics:
- Use meaningful parameter names with sensible defaults
- Include size and seed parameters for consistency
- Implement a `validate()` method to check parameter constraints

Sources: [reasoning_gym/algorithmic/string_insertion.py:32-45](), [reasoning_gym/algorithmic/string_manipulation.py:30-48]()

## 2. Implementing the Dataset Class

The dataset class inherits from `ProceduralDataset` and provides the core generation logic. It must implement the `__getitem__` method, which generates task items on demand.

### Basic Structure

```mermaid
classDiagram
    class ProceduralDataset {
        +config
        +seed
        +size
        +__getitem__(idx)
        +score_answer(answer, entry)
    }
    
    class YourDataset {
        -internal_functions()
        +__init__(config)
        +__getitem__(idx)
        +score_answer(answer, entry)
    }
    
    ProceduralDataset <|-- YourDataset
```

Source: [reasoning_gym/dataset.py:10-73]()

### Key Methods

1. **`__init__`**: Initialize the dataset with configuration
2. **`__getitem__`**: Generate a single dataset item based on index
3. **`score_answer`**: Verify and score user-provided answers

### Item Generation Pattern

The `__getitem__` method should:
1. Use a seeded random generator for reproducibility
2. Generate task parameters within the configuration constraints
3. Compute the correct answer
4. Return a dictionary with question, answer, and metadata

Example pattern:

```python
def __getitem__(self, idx: int) -> dict:
    """Generate a single question"""
    # Create deterministic random generator for this index
    rng = Random(self.seed + idx)
    
    # Generate parameters within config bounds
    parameter = rng.randint(self.config.min_param, self.config.max_param)
    
    # Create the problem and compute answer
    input_data = self._generate_input(parameter, rng)
    answer = self._compute_answer(input_data)
    
    # Format the question
    question = QUESTION_TEMPLATE.format(input=input_data)
    
    return {
        "question": question,
        "answer": str(answer),
        "metadata": {
            "source_dataset": "your_dataset_name",
            "source_index": idx,
            "parameters": parameter,
            "input_data": input_data,
            "solution": answer,
            "difficulty": {
                "parameter": (self.config.min_param, self.config.max_param),
            },
        },
    }
```

Sources: [reasoning_gym/algorithmic/string_insertion.py:95-117](), [reasoning_gym/algorithmic/string_manipulation.py:166-197]()

### Custom Answer Scoring

The `score_answer` method evaluates user-provided answers, often requiring domain-specific logic:

```python
def score_answer(self, answer: Optional[str], entry: dict[str, Any]) -> float:
    """Score a user's answer against the correct solution"""
    oracle_answer = entry["answer"]
    
    if answer is None or not isinstance(answer, str):
        return 0.0
        
    # Exact match
    if answer.strip() == oracle_answer:
        return 1.0
        
    # Partial scoring logic (domain-specific)
    # ...
    
    return partial_score  # Between 0.0 and 1.0
```

Sources: [reasoning_gym/algorithmic/string_insertion.py:79-93](), [reasoning_gym/utils.py:92-119]()

## 3. Defining the Curriculum

The curriculum class controls difficulty progression to support curricular learning. It inherits from `BaseCurriculum` and defines attributes that can be adjusted.

### Structure

```python
class YourDatasetCurriculum(BaseCurriculum):
    def __init__(self):
        super().__init__(YourDatasetCurriculum.__name__, YourDatasetConfig)

        # Define attributes with progression levels
        self._define_attributes(
            RangeAttributeDefinition(
                name="parameter",
                levels=[10, 50, 100, 500],
                description="Description of the parameter",
                lower_field_name="min_param",
                upper_field_name="max_param",
                ensure_interval=True,
            ),
            # Additional attributes...
        )
```

Sources: [reasoning_gym/algorithmic/string_insertion.py:120-134](), [reasoning_gym/algorithmic/string_manipulation.py:200-222]()

## 4. Registration

Finally, register your dataset with the factory to make it available through the common API:

```python
DATASET_NAME = "your_dataset_name"

register_dataset(
    DATASET_NAME, 
    YourDataset, 
    YourDatasetConfig, 
    YourDatasetCurriculum
)
```

Sources: [reasoning_gym/algorithmic/string_insertion.py:137-138](), [reasoning_gym/algorithmic/string_manipulation.py:225-226]()

## Implementation Example: String Manipulation Dataset

Let's examine a complete implementation example through the String Manipulation dataset.

```mermaid
flowchart TD
    subgraph "StringManipulationConfig"
        ConfigParams["Parameters:
        - min_string_length
        - max_string_length
        - min_num_rules
        - max_num_rules
        - size
        - seed"]
        
        Validate["validate()
        - Check parameter bounds
        - Verify relationships"]
    end
    
    subgraph "StringManipulationDataset"
        Constructor["__init__()
        - Store config
        - Define rules/vocabulary"]
        
        GetItem["__getitem__(idx)
        - Generate string
        - Select rules
        - Apply transformations
        - Format question"]
        
        Helpers["Helper Methods:
        - _apply_rule()
        - _get_all_transforms()"]
    end
    
    subgraph "StringManipulationCurriculum"
        CurriculumAttr["Attributes:
        - string_length
        - num_rules"]
        
        AttributeDefs["Attribute Definitions:
        - Progression levels
        - Field mappings"]
    end
    
    ConfigParams --> Validate
    Validate --> Constructor
    Constructor --> Helpers
    Helpers --> GetItem
    GetItem --> CurriculumAttr
    CurriculumAttr --> AttributeDefs
```

Sources: [reasoning_gym/algorithmic/string_manipulation.py:1-226]()

This example shows how a moderately complex dataset is implemented with:
1. A configuration class with multiple parameters
2. Helper methods that encapsulate specific functionality
3. A curriculum with multiple difficulty attributes

## Testing Custom Datasets

Thorough testing is essential for ensuring dataset quality and correctness. The Reasoning Gym framework includes test patterns you should follow for your own datasets.

### Test Categories

1. **Configuration validation**: Ensure constraints are properly enforced
2. **Deterministic generation**: Verify that the same seed produces the same results
3. **Item structure**: Check that generated items have the correct format
4. **Solution verification**: Ensure answer scoring works correctly
5. **Curriculum progression**: Test that difficulty levels change appropriately

Example test structure:

```python
def test_config_validation():
    """Test that invalid configs raise appropriate errors"""
    with pytest.raises(AssertionError):
        config = YourDatasetConfig(invalid_param=value)
        config.validate()

def test_deterministic_generation():
    """Test that the same seed produces the same results"""
    config = YourDatasetConfig(seed=42)
    dataset1 = YourDataset(config)
    dataset2 = YourDataset(config)
    
    for i in range(10):
        assert dataset1[i] == dataset2[i]
        
def test_answer_scoring():
    """Test answer verification logic"""
    config = YourDatasetConfig()
    dataset = YourDataset(config)
    
    entry = {"answer": "correct_answer"}
    assert dataset.score_answer("correct_answer", entry) == 1.0
    assert dataset.score_answer("wrong_answer", entry) < 1.0
```

Sources: [tests/test_string_insertion.py:12-109](), [tests/test_string_manipulation.py:12-263]()

## Using Your Custom Dataset

Once implemented and registered, you can use your custom dataset like any other:

```python
import reasoning_gym

# Create dataset instance
dataset = reasoning_gym.create_dataset('your_dataset_name', size=100, seed=42)

# Iterate through items
for item in dataset:
    question = item['question']
    answer = item['answer']
    
    # Score a user answer
    user_answer = "some answer"
    score = dataset.score_answer(user_answer, item)
```

For integration with training frameworks like OpenRLHF, you can follow the patterns shown in the examples directory.

Sources: [README.md:34-53](), [examples/OpenRLHF/custom_reward.py:333-381]()

## Advanced Features

### Infinite Dataset Generation

For training, you can use `ReseedingDataset` to wrap your dataset and make it effectively infinite by reseeding when reaching the end of the dataset:

```python
from reasoning_gym.dataset import ReseedingDataset

base_dataset = reasoning_gym.create_dataset('your_dataset_name', size=100, seed=42)
infinite_dataset = ReseedingDataset(base_dataset, chunk_size=100)

# Now you can iterate indefinitely
for i, item in enumerate(infinite_dataset):
    # Process items...
    if i >= 10000:  # Some stopping condition
        break
```

Sources: [reasoning_gym/dataset.py:78-129](), [tests/test_dataset.py:7-41]()

## Conclusion

Creating custom datasets in the Reasoning Gym framework follows a clear pattern of implementing three key components: Configuration, Dataset, and Curriculum classes. By adhering to these patterns and registering your dataset with the factory, your custom reasoning tasks can seamlessly integrate with the broader ecosystem for training and evaluating reasoning capabilities.

Remember to thoroughly test your implementation to ensure deterministic generation, proper structure, and accurate answer scoring.

---

# Page: Training Integration

# Training Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/OpenRLHF/.gitignore](examples/OpenRLHF/.gitignore)
- [examples/OpenRLHF/custom_reward.py](examples/OpenRLHF/custom_reward.py)
- [examples/OpenRLHF/custom_reward_ppo.sh](examples/OpenRLHF/custom_reward_ppo.sh)
- [reasoning_gym/dataset.py](reasoning_gym/dataset.py)
- [reasoning_gym/utils.py](reasoning_gym/utils.py)
- [tests/test_dataset.py](tests/test_dataset.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This document describes how to integrate Reasoning Gym with model training frameworks, specifically focusing on reinforcement learning workflows. It explains how to use Reasoning Gym's procedural datasets as training sources with reward calculation for fine-tuning language models on reasoning tasks.

For information about creating custom datasets, see [Custom Dataset Creation](#9.1).

## Integration Architecture

The Reasoning Gym framework provides procedural datasets that can be integrated with training frameworks such as OpenRLHF. This integration enables reinforcement learning from procedural data with automatically calculated rewards based on the correctness of model responses.

```mermaid
flowchart LR
    subgraph "Reasoning Gym"
        Datasets["ProceduralDataset"]
        ScoreMethod["score_answer()"]
        Utils["extract_answer()"]
    end
    
    subgraph "Training Framework"
        ReasoningGymDataset["ReasoningGymDataset"]
        ExperienceMaker["AlgorithmicRewardExperienceMaker"]
        Trainer["PPOTrainer"]
    end
    
    subgraph "Model"
        LLM["Language Model"]
    end
    
    Datasets --> ReasoningGymDataset
    ReasoningGymDataset --> ExperienceMaker
    ExperienceMaker --> Trainer
    Trainer --> LLM
    
    ScoreMethod --> ExperienceMaker
    Utils --> ExperienceMaker
```

Sources: [examples/OpenRLHF/custom_reward.py:45-74](), [examples/OpenRLHF/custom_reward.py:82-223]()

## OpenRLHF Integration

OpenRLHF is a framework for reinforcement learning from human feedback. The Reasoning Gym integration with OpenRLHF allows you to train language models using automatically calculated reward signals based on the correctness of model responses to reasoning tasks.

### Custom Dataset Integration

The `ReasoningGymDataset` class wraps a Reasoning Gym procedural dataset to make it compatible with OpenRLHF training:

```mermaid
classDiagram
    class ReasoningGymDataset {
        +dataset: ProceduralDataset
        +tokenizer
        +developer_prompt: Optional[str]
        +developer_role: str
        +__len__()
        +__getitem__(idx)
    }
    
    class ProceduralDataset {
        +config
        +seed
        +size
        +__getitem__(idx)
        +score_answer(answer, entry)
    }
    
    ReasoningGymDataset --> ProceduralDataset: wraps
```

Sources: [examples/OpenRLHF/custom_reward.py:45-74](), [reasoning_gym/dataset.py:10-72]()

### Custom Experience Maker

The `AlgorithmicRewardExperienceMaker` extends OpenRLHF's `NaiveExperienceMaker` to use Reasoning Gym's scoring mechanisms:

```mermaid
classDiagram
    class AlgorithmicRewardExperienceMaker {
        +dataset: ProceduralDataset
        +generate_samples(all_prompts)
        +make_experience(samples)
    }
    
    class NaiveExperienceMaker {
        +actor
        +critic
        +reward_model
        +initial_model
        +tokenizer
        +prompt_max_len
    }
    
    AlgorithmicRewardExperienceMaker --|> NaiveExperienceMaker: extends
    
    class SamplesWithMetadata {
        +sequences
        +attention_mask
        +action_mask
        +metadata: dict
    }
    
    AlgorithmicRewardExperienceMaker ..> SamplesWithMetadata: creates
```

The key enhancement is in the `make_experience` method, which uses Reasoning Gym's `score_answer` function to calculate rewards based on the correctness of model responses.

Sources: [examples/OpenRLHF/custom_reward.py:82-223]()

## Setup and Configuration

To set up training integration with OpenRLHF, follow these steps:

1. Install OpenRLHF and its dependencies
2. Set up the Reasoning Gym repository
3. Configure the training parameters
4. Run the training script

### Configuration Options

The primary configuration options include:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `pretrain` | Base model to fine-tune | `meta-llama/Llama-3.2-3B-Instruct` |
| `prompt_data` | Reasoning Gym dataset to use | `chain_sum` |
| `actor_learning_rate` | Learning rate for actor model | `5e-7` |
| `critic_learning_rate` | Learning rate for critic model | `9e-6` |
| `train_batch_size` | Global training batch size | `128` |
| `rollout_batch_size` | Batch size for generation | `1024` |
| `max_epochs` | Number of training epochs | `1` |
| `init_kl_coef` | Initial KL divergence coefficient | `0.01` |
| `normalize_reward` | Whether to normalize rewards | `True` |

Sources: [examples/OpenRLHF/custom_reward_ppo.sh:1-35](), [examples/OpenRLHF/custom_reward.py:535-736]()

## Reward Calculation Workflow

The reward calculation process follows these steps:

```mermaid
sequenceDiagram
    participant Dataset as "ProceduralDataset"
    participant Maker as "AlgorithmicRewardExperienceMaker"
    participant Model as "Language Model"
    participant Utils as "Utility Functions"
    
    Maker->>Dataset: Get dataset item with question
    Dataset-->>Maker: Return item with question and answer
    Maker->>Model: Send prompt for generation
    Model-->>Maker: Return completion
    Maker->>Utils: extract_answer(completion)
    Utils-->>Maker: Return extracted answer
    Maker->>Dataset: score_answer(extracted_answer, item)
    Dataset-->>Maker: Return reward score (0.0-1.0)
    Maker->>Model: Update model using reward signal
```

The key components in this process are:

1. **Answer Extraction**: The `extract_answer` function parses the model's completion to extract the answer between `<answer>` tags.

2. **Reward Calculation**: The dataset's `score_answer` method evaluates the extracted answer against the ground truth to calculate a reward between 0.0 and 1.0.

Sources: [examples/OpenRLHF/custom_reward.py:148-204](), [reasoning_gym/utils.py:24-38](), [reasoning_gym/dataset.py:63-72]()

## Running Training

To run training with OpenRLHF, use the provided script:

```bash
# From the Reasoning Gym repository root
cd examples/OpenRLHF
bash custom_reward_ppo.sh
```

The script configures and runs the training process with reasonable default parameters. You can modify the script to customize the training parameters.

### Example Training Configuration

The default configuration trains on chain sum problems with the following parameters:

- Base model: Llama-3.2-3B-Instruct
- Dataset: `chain_sum`
- Training batch size: 128
- Rollout batch size: 1024
- Maximum epochs: 1
- Actor learning rate: 5e-7
- Critic learning rate: 9e-6
- KL coefficient: 0.01

Sources: [examples/OpenRLHF/custom_reward_ppo.sh:1-35]()

## Custom Integration Components

The integration relies on three key custom components:

1. **ReasoningGymDataset**: Adapts Reasoning Gym datasets for training frameworks.
2. **SamplesWithMetadata**: Extends OpenRLHF's Samples class to include dataset metadata.
3. **AlgorithmicRewardExperienceMaker**: Implements custom reward calculation using the dataset's `score_answer` method.

### System Prompts and Answer Extraction

The integration includes predefined system prompts to guide the model's response format:

```python
system_prompt = """A conversation between User and Assistant. The user asks a question, and the Assistant solves it.
The assistant first thinks about the reasoning process in the mind and then provides the user with the answer. The reasoning process and answer are enclosed within  and <answer> </answer> tags, respectively, i.e., 
<answer> answer here </answer>
"""
```

The model's responses are then processed to extract the answer from between the `<answer>` tags using the `extract_answer` utility function.

Sources: [examples/OpenRLHF/custom_reward.py:328-331](), [reasoning_gym/utils.py:24-38]()

## Customizing the Integration

You can customize the integration by:

1. Using different Reasoning Gym datasets by changing the `prompt_data` parameter
2. Modifying the system prompt to change the expected response format
3. Adjusting training parameters like learning rates and batch sizes
4. Using different reward calculation methods by extending the `score_answer` function

The modular design of both Reasoning Gym and OpenRLHF makes it straightforward to adapt the integration to specific requirements.

Sources: [examples/OpenRLHF/custom_reward.py:333-334](), [examples/OpenRLHF/custom_reward_ppo.sh:3-29]()