<!-- source: DeepWiki mcp.deepwiki.com · repo open-thought/reasoning-gym · page 3 Arithmetic Tasks · fetched 2026-12-07 -->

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

