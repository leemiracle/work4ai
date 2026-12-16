<!-- source: DeepWiki mcp.deepwiki.com · repo open-thought/reasoning-gym · page 2 Algorithmic Tasks · fetched 2026-12-07 -->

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

