<!-- source: DeepWiki mcp.deepwiki.com · repo open-thought/reasoning-gym · page 7 Curriculum Learning · fetched 2026-12-07 -->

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

