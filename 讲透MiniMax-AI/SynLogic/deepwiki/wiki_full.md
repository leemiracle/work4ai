# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/main.jpg](assets/main.jpg)
- [assets/minimax-logo.png](assets/minimax-logo.png)

</details>



## Purpose and Scope

This document provides a high-level introduction to SynLogic, a comprehensive logical reasoning data synthesis framework designed for generating diverse, verifiable reasoning data at scale. This overview covers the system's architecture, core components, and primary capabilities.

For detailed information about the base classes and interfaces, see [Core Architecture](#2). For specific task implementations and verification strategies, see [Task Verification System](#3). For practical usage and setup instructions, see [Getting Started](#5.1).

## System Description

SynLogic is a data synthesis framework that addresses the critical gap in high-quality logical reasoning training data for Large Language Models (LLMs). The framework generates unlimited training data across 35 distinct logical reasoning tasks, with controllable difficulty levels and rule-based verification suitable for both supervised learning and reinforcement learning applications.

The system is built around modular, extensible components that separate data generation, verification, and task-specific logic. All generated data follows a consistent structure defined by the `Data` class in [base/data.py](), while verification is handled through task-specific implementations of the `Verifier` interface from [base/verifier.py]().

**Sources**: [README.md:21-44]()

## High-Level System Architecture

```mermaid
graph TB
    subgraph "SynLogic Framework"
        DataSynth["SynLogic Data Synthesis Framework"]
        DataSynth --> TaskGen["Task Generation System"]
        DataSynth --> VerifSys["Verification System"] 
        DataSynth --> DataMgmt["Data Management"]
    end
    
    subgraph "Base Components"
        DataClass["base/data.py<br/>Data Class"]
        VerifierInt["base/verifier.py<br/>Verifier Interface"]
        CorpusInt["corpus/misc/base/corpus.py<br/>Corpus Interface"]
        GameInt["games/base/game.py<br/>Game Interface"]
    end
    
    subgraph "Task Implementations"
        BBHTasks["BBH Tasks<br/>Boolean, Causal, etc."]
        GPQATasks["GPQA Tasks"]
        ARCTasks["ARC-AGI Tasks"]
        ArrowMaze["Arrow Maze Games"]
        ZebraPuzzle["Zebra Puzzle Tasks"]
        BBEHTasks["BBEH Tasks"]
        OtherTasks["29 Additional Tasks"]
    end
    
    subgraph "Output Systems"
        HFDataset["HuggingFace Dataset"]
        JSONLFiles["JSONL Data Files"]
        RLRewards["Verifiable Rewards for RL"]
    end
    
    TaskGen --> DataClass
    VerifSys --> VerifierInt
    TaskGen --> CorpusInt
    TaskGen --> GameInt
    
    BBHTasks --> VerifierInt
    GPQATasks --> VerifierInt
    ARCTasks --> VerifierInt
    ArrowMaze --> GameInt
    ZebraPuzzle --> VerifierInt
    BBEHTasks --> VerifierInt
    OtherTasks --> VerifierInt
    
    TaskGen --> JSONLFiles
    VerifSys --> RLRewards
    JSONLFiles --> HFDataset
    RLRewards --> HFDataset
```

This diagram shows the three main systems within SynLogic: Task Generation, Verification, and Data Management. The framework supports 35 different logical reasoning tasks built on common base interfaces, outputting data suitable for both supervised learning and reinforcement learning applications.

**Sources**: [README.md:34-44](), system architecture diagrams

## Core Component Architecture

```mermaid
classDiagram
    class Data {
        +string question
        +string answer  
        +int difficulty
        +dict metadata
        +string gpt_response
        +to_json() dict
        +from_json_str() Data
        +from_jsonl_file() List~Data~
    }
    
    class Verifier {
        <<abstract>>
        +verify(data_Data_test_answer_str) bool
        +extract_answer(test_solution_str) str
    }
    
    class ExactMatchVerifier {
        +verify(data_Data_test_solution_str) float
        +extract_answer(test_solution_str) str
    }
    
    class Corpus {
        <<abstract>>
        +string name
        +Verifier verifier
        +generate(num_questions_int_max_attempts_int) List~Data~
        +verify(corpus_data_Data_test_solution_str) bool
        +extract_answer(test_solution_str) str
    }
    
    class Game {
        <<abstract>>
        +string name
        +Verifier verifier
        +generate(num_questions_int_max_attempts_int) List~Data~
        +verify(data_Data_test_solution_str) bool
        +extract_answer(test_solution_str) str
    }
    
    class ArrowMaze {
        +string name
        +ArrowMazeVerifier verifier
        +generate_arrow_maze() Data
        +solve_arrow_maze() string
    }
    
    class BooleanExpressions {
        +string name
        +BBHBooleanExpressionsVerifier verifier
        +generate_boolean_expression() Data
        +evaluate_expression() bool
    }
    
    Verifier <|-- ExactMatchVerifier
    Corpus --> Verifier
    Game --> Verifier
    Corpus --> Data
    Game --> Data
    Game <|-- ArrowMaze
    Corpus <|-- BooleanExpressions
```

This class diagram illustrates the inheritance hierarchy and composition relationships between the core components. The `Data` class serves as the universal container for all generated question-answer pairs, while `Verifier` implementations provide task-specific answer validation. The `Corpus` and `Game` abstract classes define the interfaces for different types of reasoning tasks.

**Sources**: [base/data.py](), [base/verifier.py](), [corpus/misc/base/corpus.py](), [games/base/game.py]()

## Key Capabilities

### Scalable Data Generation
The framework provides unlimited synthesis capabilities with controllable difficulty parameters for each of the 35 supported reasoning tasks. Generation is handled through task-specific implementations that inherit from either the `Corpus` or `Game` base classes.

### Comprehensive Task Coverage
SynLogic supports a diverse range of logical reasoning tasks including:

| Task Category | Examples | Verification Strategy |
|---------------|----------|----------------------|
| BBH Tasks | Boolean Expressions, Causal Judgement, Date Understanding | Regex-based extraction |
| Specialized Tasks | ARC-AGI, GPQA, Zebra Puzzle | JSON/LaTeX parsing |
| Interactive Games | Arrow Maze | Grid-based validation |
| Mathematical | Multistep Arithmetic | Numerical comparison |

### Verifiable Rewards for RL
All generated examples include rule-based verification through task-specific `Verifier` implementations, making the data suitable for reinforcement learning applications where verifiable rewards are essential.

### Cross-Domain Transfer
The framework demonstrates strong generalization capabilities, with training on SynLogic data showing improved performance on mathematical and coding domains beyond the original logical reasoning tasks.

**Sources**: [README.md:40-44](), system capability diagrams

## Data Distribution and Access

The framework outputs data in multiple formats optimized for different use cases:

- **JSONL Files**: Raw generated data with metadata for direct consumption
- **HuggingFace Dataset**: Formatted dataset available at `MiniMaxAI/SynLogic` for easy integration
- **Verifiable Rewards**: Rule-based verification scores for RL training pipelines

The system achieved state-of-the-art performance among open-source datasets, surpassing DeepSeek-R1-Distill-Qwen-32B by 6 points on the BBEH benchmark.

**Sources**: [README.md:14-16](), [README.md:38](), [README.md:73-76]()

## Project Structure and Licensing

SynLogic is released under the MIT License, providing broad permissions for use, modification, and distribution. The framework is designed for both research and commercial applications in logical reasoning and AI training.

**Sources**: [LICENSE:1-5](), [README.md:87-100]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [base/data.py](base/data.py)
- [base/verifier.py](base/verifier.py)
- [corpus/misc/base/corpus.py](corpus/misc/base/corpus.py)
- [games/base/game.py](games/base/game.py)

</details>



This document covers the fundamental base classes and interfaces that form the foundation of the SynLogic framework. These core components provide the structural backbone for all logical reasoning task generation, verification, and data management throughout the system.

For information about specific task implementations, see [BBH Task Verifiers](#3.1) and [Specialized Task Verifiers](#3.2). For practical usage and development workflows, see [Getting Started](#5.1).

## Foundation Class Hierarchy

The SynLogic architecture is built on four primary abstract base classes that define the core interfaces and data structures used throughout the framework.

```mermaid
classDiagram
    class Data {
        +string question
        +string answer
        +int difficulty
        +dict metadata
        +string gpt_response
        +to_json() dict
        +to_json_str() string
        +from_json_str(json_str) Data
        +from_json_dict(json_dict) Data
        +from_jsonl_file(file_path) List~Data~
    }
    
    class Verifier {
        <<abstract>>
        +verify(data: Data, test_answer: str) bool
        +extract_answer(test_solution: str) str
    }
    
    class ExactMatchVerifier {
        +verify(data: Data, test_solution: str) float
        +extract_answer(test_solution: str) str
    }
    
    class Corpus {
        <<abstract>>
        +string name
        +Verifier verifier
        +generate(num_of_questions: int, max_attempts: int) List~Data~
        +verify(corpus_data: Data, test_solution: str) bool
        +extract_answer(test_solution: str) str
    }
    
    class Game {
        <<abstract>>
        +string name
        +Verifier verifier
        +generate(num_of_questions: int, max_attempts: int) List~Data~
        +verify(data: Data, test_solution: str) bool
        +extract_answer(test_solution: str) str
    }
    
    Verifier <|-- ExactMatchVerifier
    Corpus --> Verifier : composition
    Game --> Verifier : composition
    Corpus --> Data : produces
    Game --> Data : produces
```

Sources: [base/data.py:3-51](), [base/verifier.py:4-83](), [corpus/misc/base/corpus.py:6-43](), [games/base/game.py:7-43]()

## Data Management System

The `Data` class serves as the universal container for all question-answer pairs generated by the framework. This class provides comprehensive serialization capabilities and metadata management.

| Property | Type | Description |
|----------|------|-------------|
| `question` | `str` | The generated question text |
| `answer` | `str` | The correct answer |
| `difficulty` | `int` | Difficulty level (1-10) |
| `metadata` | `dict` | Task-specific metadata |
| `gpt_response` | `str` | Model response storage |

### Serialization Methods

The `Data` class implements multiple serialization patterns to support different data pipeline requirements:

- `to_json()` - Converts instance to dictionary format [base/data.py:17-24]()
- `to_json_str()` - Produces JSON string with UTF-8 support [base/data.py:26-27]()
- `from_json_str()` - Class method for deserialization [base/data.py:29-32]()
- `from_jsonl_file()` - Batch loading from JSONL files [base/data.py:41-51]()

Sources: [base/data.py:3-51]()

## Verification Architecture

### Abstract Verifier Interface

The `Verifier` abstract base class defines the contract for all answer verification implementations in the system:

```mermaid
graph TB
    subgraph "Verification Pipeline"
        A["test_solution: str"] --> B["extract_answer(test_solution)"]
        B --> C["extracted_answer: str"]
        C --> D["verify(data, test_answer)"]
        D --> E["accuracy_score: float"]
    end
    
    subgraph "Verifier Methods"
        F["verify()"] --> G["Abstract method requiring implementation"]
        H["extract_answer()"] --> I["Abstract method requiring implementation"]
    end
    
    B --> H
    D --> F
```

Sources: [base/verifier.py:4-28]()

### ExactMatchVerifier Implementation

The `ExactMatchVerifier` provides the default verification strategy using exact string matching with structured answer extraction:

```mermaid
graph LR
    A["Raw Model Output"] --> B["_extract_solution_with_thought()"]
    B --> C["Remove <think> sections"]
    C --> D["_extract_answer()"]
    D --> E["Extract <answer> tags"]
    E --> F["Compare with ground truth"]
    F --> G["Return 1.0 or 0"]
```

The implementation uses regex patterns to extract answers from structured model outputs, specifically looking for content between `<answer>` and `</answer>` tags while filtering out reasoning sections marked with `<think>` delimiters.

Sources: [base/verifier.py:64-83](), [base/verifier.py:32-62]()

## Content Generation Interfaces

Both `Corpus` and `Game` abstract classes follow identical architectural patterns but serve different conceptual purposes in the framework.

### Corpus vs Game Pattern

```mermaid
graph TB
    subgraph "Corpus Abstract Class"
        A["corpus/misc/base/corpus.py"]
        A --> B["name: str"]
        A --> C["verifier: Verifier"]
        A --> D["generate(num_of_questions, max_attempts)"]
        A --> E["verify(corpus_data, test_solution)"]
        A --> F["extract_answer(test_solution)"]
    end
    
    subgraph "Game Abstract Class"
        G["games/base/game.py"]
        G --> H["name: str"]
        G --> I["verifier: Verifier"]
        G --> J["generate(num_of_questions, max_attempts)"]
        G --> K["verify(data, test_solution)"]
        G --> L["extract_answer(test_solution)"]
    end
    
    subgraph "Shared Patterns"
        M["Verifier composition"]
        N["Data generation contract"]
        O["Verification delegation"]
    end
    
    C --> M
    I --> M
    D --> N
    J --> N
    E --> O
    K --> O
```

### Method Signatures and Contracts

Both classes implement identical method signatures with minor parameter naming differences:

| Method | Parameters | Return Type | Purpose |
|--------|------------|-------------|---------|
| `generate()` | `num_of_questions: int`, `max_attempts: int` | `List[Data]` | Abstract method for content generation |
| `verify()` | `data: Data`, `test_solution: str` | `bool` | Delegates to verifier instance |
| `extract_answer()` | `test_solution: str` | `str` | Abstract method for answer extraction |

Sources: [corpus/misc/base/corpus.py:6-43](), [games/base/game.py:7-43]()

## Integration Patterns

### Composition-Based Verification

Both `Corpus` and `Game` classes use composition rather than inheritance for verification logic, instantiating verifier objects during initialization:

```python
# Pattern used in both Corpus and Game constructors
def __init__(self, name: str, verifier: Verifier):
    self.name = name
    self.verifier = verifier()  # Instantiate verifier class
```

This pattern enables flexible verification strategies while maintaining consistent interfaces across different task types.

### Generation and Verification Workflow

```mermaid
flowchart TD
    A["Task Generator (Corpus/Game)"] --> B["generate(num_questions, max_attempts)"]
    B --> C["List[Data] objects"]
    C --> D["verify(data, test_solution)"]
    D --> E["Verifier.verify()"]
    E --> F["Accuracy score"]
    
    G["extract_answer()"] --> H["Parsed answer string"]
    H --> E
    
    style B fill:#f9f9f9
    style E fill:#f9f9f9
```

Sources: [corpus/misc/base/corpus.py:25-34](), [games/base/game.py:26-33]()

The core architecture establishes a clean separation of concerns between data representation (`Data`), verification logic (`Verifier` hierarchy), and content generation (`Corpus`/`Game` abstractions), enabling the framework to support 35+ different logical reasoning tasks through consistent interfaces.

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [base/data.py](base/data.py)

</details>



## Purpose and Scope

This document covers the core data management infrastructure of SynLogic, specifically the `Data` class that serves as the fundamental data structure for all question-answer pairs generated by the framework. The `Data` class provides standardized serialization, deserialization, and metadata management capabilities that enable consistent data handling across all 35+ logical reasoning tasks.

For information about how the `Data` class integrates with task generation interfaces, see [Content Generation Interfaces](#2.3). For details on how verification systems use data objects, see [Verification Framework](#2.2).

## Data Class Overview

The `Data` class defined in [base/data.py:3-51]() serves as the universal container for all generated reasoning tasks in SynLogic. It provides a consistent interface for storing question-answer pairs along with associated metadata, difficulty ratings, and system responses.

### Core Data Structure

```mermaid
classDiagram
    class Data {
        +string question
        +string answer  
        +int difficulty
        +dict metadata
        +string gpt_response
        +__init__(question, answer, difficulty, metadata, **kwargs)
        +to_json() dict
        +to_json_str() string
        +from_json_str(json_str) Data
        +from_json_dict(json_dict) Data
        +from_jsonl_file(file_path) List~Data~
    }
    
    class TaskGenerators {
        ArrowMaze
        BooleanExpressions
        BBHCorpus
        GPQACorpus
        ArcAGICorpus
        ZebraPuzzleCorpus
    }
    
    class VerificationSystem {
        ExactMatchVerifier
        BBHVerifiers
        SpecializedVerifiers
    }
    
    class OutputFormats {
        JSONLFiles
        HuggingFaceDataset
        IndividualJSON
    }
    
    TaskGenerators --> Data : "creates"
    Data --> VerificationSystem : "used by"
    Data --> OutputFormats : "serialized to"
```

**Data Class Core Structure and Integration**

Sources: [base/data.py:3-51]()

### Data Fields and Properties

The `Data` class maintains five core attributes that standardize how reasoning tasks are represented throughout the system:

| Field | Type | Purpose | Required |
|-------|------|---------|----------|
| `question` | `str` | The problem statement or query | Yes |
| `answer` | `str` | The correct answer or solution | Yes |
| `difficulty` | `int` | Difficulty rating from 1 to 10 | No (default: 1) |
| `metadata` | `dict` | Task-specific additional information | No |
| `gpt_response` | `str` | Model response for evaluation | No (default: "") |

The constructor signature [base/data.py:10]() accepts keyword arguments, allowing task-specific generators to include additional fields in the metadata dictionary while maintaining compatibility with the base interface.

Sources: [base/data.py:10-15]()

## Serialization and Deserialization Infrastructure

The `Data` class provides comprehensive JSON serialization capabilities to support various output formats required by the SynLogic ecosystem.

### JSON Serialization Methods

```mermaid
flowchart TD
    subgraph "Data Object"
        A[Data Instance]
    end
    
    subgraph "Serialization Methods"
        B[to_json]
        C[to_json_str]
    end
    
    subgraph "Deserialization Methods"
        D[from_json_str]
        E[from_json_dict]
        F[from_jsonl_file]
    end
    
    subgraph "Output Formats"
        G[Python Dict]
        H[JSON String]
        I[JSONL File]
        J[HuggingFace Dataset]
    end
    
    A --> B
    A --> C
    B --> G
    C --> H
    
    H --> D
    G --> E
    I --> F
    
    D --> A
    E --> A
    F --> A
    
    G --> J
    H --> I
```

**Data Serialization and Deserialization Flow**

The serialization methods ensure consistent data format across all task types:

- **`to_json()`** [base/data.py:17-24](): Returns a Python dictionary containing all data fields
- **`to_json_str()`** [base/data.py:26-27](): Converts to JSON string with Unicode support via `ensure_ascii=False`

The deserialization methods support multiple input scenarios:

- **`from_json_str()`** [base/data.py:29-32](): Class method for creating instances from JSON strings
- **`from_json_dict()`** [base/data.py:34-39](): Class method with special handling for `gpt_response` field
- **`from_jsonl_file()`** [base/data.py:41-51](): Batch loading from JSONL files with line-by-line processing

Sources: [base/data.py:17-51]()

### JSONL File Processing

The `from_jsonl_file()` method [base/data.py:42-50]() implements robust batch processing for loading datasets:

```python
# Processing flow from base/data.py:42-50
# 1. Open file for reading
# 2. Process each line as separate JSON object  
# 3. Create Data instance with gpt_response preservation
# 4. Return list of Data objects
```

This method is critical for loading pre-generated datasets and enables efficient processing of large-scale reasoning task collections.

Sources: [base/data.py:42-51]()

## Integration with System Components

The `Data` class serves as the central data interchange format between all major SynLogic subsystems.

### Data Flow Through SynLogic Pipeline

```mermaid
graph TB
    subgraph "Generation Phase"
        A[Task_Generators] --> B[Data_Constructor]
        B --> C[Data_Instance]
    end
    
    subgraph "Verification Phase"  
        C --> D[Verifier_Systems]
        D --> E[Updated_Data_with_gpt_response]
    end
    
    subgraph "Storage Phase"
        E --> F[to_json_str]
        F --> G[JSONL_Files]
        G --> H[HuggingFace_Dataset]
    end
    
    subgraph "Retrieval Phase"
        I[from_jsonl_file] --> J[Data_List]
        G --> I
        K[from_json_str] --> L[Single_Data_Instance]
    end
    
    style C fill:#f9f9f9
    style E fill:#f9f9f9
    style J fill:#f9f9f9
    style L fill:#f9f9f9
```

**Data Object Lifecycle in SynLogic Pipeline**

The `Data` class maintains consistency across three critical phases:

1. **Generation**: Task generators create `Data` instances with `question`, `answer`, and task-specific `metadata`
2. **Verification**: Verification systems populate the `gpt_response` field during evaluation
3. **Distribution**: Serialization methods convert instances to JSONL format for dataset publication

Sources: [base/data.py:3-51]()

### Metadata Extensibility

The `metadata` field [base/data.py:14]() provides task-specific extensibility while maintaining a consistent base interface. Different task types utilize this field for specialized information:

- **Arrow Maze**: Grid dimensions, fill rates, solution paths
- **Boolean Expressions**: Expression trees, evaluation steps  
- **BBH Tasks**: Task-specific parameters and constraints
- **GPQA**: LaTeX formatting, domain categories

The constructor's `**kwargs` parameter [base/data.py:10]() allows seamless integration of additional fields that are automatically preserved during serialization and deserialization cycles.

Sources: [base/data.py:10-14]()

## Data Consistency and Validation

The `Data` class implements several design patterns that ensure data integrity across the SynLogic framework:

### Field Preservation During Serialization

The `from_json_dict()` method [base/data.py:35-39]() includes special logic to preserve the `gpt_response` field, which may be added after initial object creation during verification phases. This ensures that evaluation data is not lost during serialization round-trips.

### Unicode Support

The `to_json_str()` method [base/data.py:27]() uses `ensure_ascii=False` to properly handle Unicode characters in questions and answers, which is essential for mathematical notation, logical symbols, and international character sets used in reasoning tasks.

Sources: [base/data.py:26-27](), [base/data.py:35-39]()

---

# Page: Verification Framework

# Verification Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [base/verifier.py](base/verifier.py)

</details>



## Purpose and Scope

The Verification Framework provides the foundational interface and implementation for answer verification across all logical reasoning tasks in SynLogic. This framework defines the abstract `Verifier` class that standardizes how generated answers are validated against ground truth, and includes the `ExactMatchVerifier` implementation that serves as the base verification strategy.

For information about how specific task types implement custom verifiers, see [Task Verification System](#3). For details on the `Data` class that verifiers operate on, see [Data Management](#2.1).

## Abstract Verifier Interface

The `Verifier` abstract base class defines the core contract that all verification implementations must follow. This interface ensures consistent behavior across all 35+ reasoning tasks in the framework.

```mermaid
classDiagram
    class Verifier {
        <<abstract>>
        +verify(data: Data, test_answer: str) bool
        +extract_answer(test_solution: str) str
    }
    
    class ExactMatchVerifier {
        +verify(data: Data, test_solution: str) float
        +extract_answer(test_solution: str) str
    }
    
    class TaskSpecificVerifiers {
        BBHBooleanExpressionsVerifier
        ArcAGIVerifier
        GPQAVerifier
        ZebraPuzzleVerifier
        ...30+ more verifiers
    }
    
    Verifier <|-- ExactMatchVerifier
    Verifier <|-- TaskSpecificVerifiers
    
    note for Verifier "Abstract base class\nDefines verification contract"
    note for ExactMatchVerifier "Default implementation\nUsed by simple tasks"
    note for TaskSpecificVerifiers "Custom implementations\nFor complex reasoning tasks"
```

The `Verifier` class defines two critical abstract methods that every implementation must provide:

| Method | Purpose | Parameters | Return Type |
|--------|---------|------------|-------------|
| `verify()` | Validate test answer against ground truth | `data: Data`, `test_answer: str` | `bool` |
| `extract_answer()` | Extract answer from model solution | `test_solution: str` | `str` |

Sources: [base/verifier.py:4-28]()

## ExactMatchVerifier Implementation

The `ExactMatchVerifier` class provides the default verification strategy used by simpler reasoning tasks that require exact string matching between predicted and ground truth answers.

```mermaid
flowchart TD
    A["test_solution: str"] --> B["extract_answer()"]
    B --> C["_extract_solution_with_thought()"]
    C --> D["Split on THOUGHT_DELIMITER_END"]
    D --> E["_extract_answer()"]
    E --> F["Regex: &lt;answer&gt;(.*?)&lt;/answer&gt;"]
    F --> G["test_answer: str"]
    
    H["data.answer (ground truth)"] --> I["verify()"]
    G --> I
    I --> J["String comparison"]
    J --> K["acc_score: float (0.0 or 1.0)"]
    
    subgraph "Answer Extraction Pipeline"
        C
        D
        E
        F
    end
    
    subgraph "Verification Logic"
        I
        J
        K
    end
```

The `ExactMatchVerifier.verify()` method implements a simple but robust verification process:

1. **Answer Extraction**: Calls `extract_answer()` to parse the model's solution
2. **Ground Truth Comparison**: Compares extracted answer with `data.answer`
3. **Score Calculation**: Returns `1.0` for exact matches, `0.0` otherwise
4. **Error Handling**: Returns `False` on any parsing exceptions

Sources: [base/verifier.py:64-83]()

## Answer Extraction System

The framework includes sophisticated answer extraction capabilities that handle various solution formats and thought processes from language models.

### Thought Delimiter Processing

The system supports structured model outputs that separate reasoning from final answers using thought delimiters:

| Delimiter | Purpose | Usage |
|-----------|---------|-------|
| `` | End of reasoning section | `THOUGHT_DELIMITER_END` |
| `<answer>` | Start of final answer | Used by `_extract_answer()` |
| `</answer>` | End of final answer | Used by `_extract_answer()` |

The `_extract_solution_with_thought()` function processes solutions in this order:

1. **Thought Separation**: If `</think>` exists, extracts content after the delimiter
2. **Answer Extraction**: Applies regex pattern `<answer>(.*?)</answer>` with `re.DOTALL`
3. **Fallback Handling**: Returns empty string if no answer tags found

Sources: [base/verifier.py:32-62]()

### Regex-Based Answer Parsing

```mermaid
flowchart LR
    A["Model Output"] --> B["Check for </think>"]
    B --> C["Split on delimiter"]
    C --> D["Apply regex pattern"]
    D --> E["r'&lt;answer&gt;(.*?)&lt;/answer&gt;'"]
    E --> F["Extract match.group(1)"]
    F --> G["Strip whitespace"]
    G --> H["Return answer string"]
    
    B --> I["No delimiter found"]
    I --> D
    
    D --> J["No match found"]
    J --> K["Return empty string"]
```

The regex pattern uses `re.DOTALL` flag to handle multi-line answers and captures the content between answer tags with proper whitespace trimming.

Sources: [base/verifier.py:35-46]()

## Integration with Framework Components

The `Verifier` interface integrates seamlessly with other core framework components through composition and inheritance patterns.

```mermaid
graph TB
    subgraph "Core Data Flow"
        A["Data object"] --> B["Verifier.verify()"]
        C["Model solution"] --> B
        B --> D["Accuracy score"]
    end
    
    subgraph "Framework Integration"
        E["Corpus classes"] --> F["verifier: Verifier"]
        G["Game classes"] --> F
        F --> H["ExactMatchVerifier"]
        F --> I["Task-specific verifiers"]
    end
    
    subgraph "Verification Pipeline"
        J["test_solution"] --> K["extract_answer()"]
        K --> L["Parsed answer"]
        M["data.answer"] --> N["verify()"]
        L --> N
        N --> O["bool/float result"]
    end
    
    F --> B
    A --> M
    C --> J
```

### Composition Relationships

Both `Corpus` and `Game` abstract classes use verifiers through composition:

- **Corpus Integration**: Each corpus instance contains a `verifier` attribute
- **Game Integration**: Game instances delegate verification to their assigned verifier
- **Polymorphic Behavior**: Framework code works with `Verifier` interface, not concrete implementations

This design enables easy extensibility where new reasoning tasks can implement custom verification logic while maintaining consistent interfaces throughout the system.

Sources: [base/verifier.py:1-83]()

---

# Page: Content Generation Interfaces

# Content Generation Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [corpus/misc/base/corpus.py](corpus/misc/base/corpus.py)
- [games/base/__init__.py](games/base/__init__.py)
- [games/base/game.py](games/base/game.py)

</details>



This document covers the abstract base classes that define content generation interfaces in SynLogic: `Corpus` and `Game`. These classes establish the fundamental contracts for generating logical reasoning tasks and provide standardized verification mechanisms. For information about the specific verification implementations, see [Verification Framework](#2.2). For details about the data structures used by these interfaces, see [Data Management](#2.1).

## Purpose and Scope

The content generation interfaces define how different types of reasoning tasks are created within the SynLogic framework. The system provides two primary abstract base classes that serve as templates for implementing specific task generators:

- **Corpus**: For traditional corpus-based reasoning tasks 
- **Game**: For interactive game-based reasoning tasks

Both interfaces follow identical patterns for generation, verification, and answer extraction, ensuring consistency across all task implementations in the framework.

## Interface Architecture Overview

The content generation system follows a composition-based architecture where both `Corpus` and `Game` classes use `Verifier` instances for answer validation and produce `Data` objects as output.

**Content Generation Interface Architecture**
```mermaid
classDiagram
    class Corpus {
        +string name
        +Verifier verifier
        +__init__(name: str, verifier: Verifier)
        +generate(num_of_questions: int, max_attempts: int)* List~Data~
        +verify(corpus_data: Data, test_solution: str) bool
        +extract_answer(test_solution: str)* str
    }
    
    class Game {
        +string name  
        +Verifier verifier
        +__init__(name: str, verifier: Verifier)
        +generate(num_of_questions: int, max_attempts: int)* List~Data~
        +verify(data: Data, test_solution: str) bool
        +extract_answer(test_solution: str)* str
    }
    
    class Verifier {
        <<interface>>
        +verify(data: Data, test_answer: str) bool
    }
    
    class Data {
        +string question
        +string answer
        +dict metadata
        +to_json() dict
    }
    
    Corpus --> Verifier : "composition"
    Game --> Verifier : "composition"
    Corpus --> Data : "generates"
    Game --> Data : "generates"
    
    note for Corpus "Abstract methods marked with *"
    note for Game "Abstract methods marked with *"
```

Sources: [corpus/misc/base/corpus.py:1-43](), [games/base/game.py:1-43]()

## Corpus Interface

The `Corpus` class serves as the base for traditional reasoning task implementations. It provides a structured approach to generating question-answer pairs for corpus-based logical reasoning tasks.

### Core Implementation

| Method | Purpose | Return Type | Implementation Status |
|--------|---------|-------------|---------------------|
| `__init__(name, verifier)` | Initialize corpus with name and verifier class | None | Concrete |
| `generate(num_of_questions, max_attempts)` | Generate reasoning questions and answers | `List[Data]` | Abstract |
| `verify(corpus_data, test_solution)` | Verify test solution against expected answer | `bool` | Concrete |
| `extract_answer(test_solution)` | Extract answer from raw test solution | `str` | Abstract |

The constructor instantiates the verifier and stores the corpus name [corpus/misc/base/corpus.py:12-14]():

```python
def __init__(self, name: str, verifier: Verifier):
    self.name = name
    self.verifier = verifier()
```

### Verification Process

The `verify` method implements a two-step verification process [corpus/misc/base/corpus.py:25-34]():

1. **Answer Extraction**: Calls the abstract `extract_answer` method to parse the raw test solution
2. **Verification**: Uses the composed verifier to compare extracted answer with expected answer

```python
def verify(self, corpus_data: Data, test_solution: str):
    test_answer = self.extract_answer(test_solution)
    print(test_answer)  # Debug output
    return self.verifier.verify(corpus_data, test_answer)
```

Sources: [corpus/misc/base/corpus.py:6-43]()

## Game Interface  

The `Game` class provides the foundation for interactive game-based reasoning tasks. It follows the same interface pattern as `Corpus` but is designed for tasks that involve game mechanics or interactive elements.

### Core Implementation

| Method | Purpose | Return Type | Implementation Status |
|--------|---------|-------------|---------------------|
| `__init__(name, verifier)` | Initialize game with name and verifier class | None | Concrete |
| `generate(num_of_questions, max_attempts)` | Generate game questions and answers | `List[Data]` | Abstract |
| `verify(data, test_solution)` | Verify test solution against expected answer | `bool` | Concrete |
| `extract_answer(test_solution)` | Extract answer from raw test solution | `str` | Abstract |

### Streamlined Verification

The `Game` verification process is more streamlined than `Corpus`, directly delegating to the verifier without intermediate processing [games/base/game.py:26-33]():

```python
def verify(self, data: Data, test_solution: str):
    return self.verifier.verify(data, test_solution)
```

This design assumes that game-based tasks require less preprocessing of test solutions compared to corpus-based tasks.

Sources: [games/base/game.py:7-43]()

## Interface Comparison

Both interfaces follow nearly identical patterns with subtle but important differences:

**Interface Method Comparison**
```mermaid
sequenceDiagram
    participant Client
    participant Corpus
    participant Game  
    participant Verifier
    
    Note over Client, Verifier: Generation Phase
    Client->>Corpus: generate(num_questions, max_attempts)
    Client->>Game: generate(num_questions, max_attempts)
    
    Note over Client, Verifier: Verification Phase - Corpus
    Client->>Corpus: verify(corpus_data, test_solution)
    Corpus->>Corpus: extract_answer(test_solution)
    Note right of Corpus: Prints extracted answer
    Corpus->>Verifier: verify(corpus_data, extracted_answer)
    Verifier-->>Corpus: bool result
    Corpus-->>Client: bool result
    
    Note over Client, Verifier: Verification Phase - Game
    Client->>Game: verify(data, test_solution)  
    Game->>Verifier: verify(data, test_solution)
    Verifier-->>Game: bool result
    Game-->>Client: bool result
```

### Key Differences

| Aspect | Corpus | Game |
|--------|--------|------|
| Parameter naming | `corpus_data` | `data` |
| Verification flow | Extract answer first, then verify | Direct verification |
| Debug output | Prints extracted answer | No debug output |
| Use case | Traditional reasoning tasks | Interactive game tasks |

Sources: [corpus/misc/base/corpus.py:25-34](), [games/base/game.py:26-33]()

## Implementation Requirements

Both interfaces require concrete implementations to provide two key abstract methods:

### Generation Contract

The `generate` method must return a list of `Data` objects representing question-answer pairs [corpus/misc/base/corpus.py:17-23](), [games/base/game.py:18-24]():

```python
@abstractmethod
def generate(self, num_of_questions: int = 100, max_attempts: int = 100):
    """
    Generate questions and answers
    @param num_of_questions: int
    @return: list of Data
    """
```

### Answer Extraction Contract

The `extract_answer` method must parse raw test solutions to extract the actual answer [corpus/misc/base/corpus.py:36-43](), [games/base/game.py:36-42]():

```python
@abstractmethod  
def extract_answer(self, test_solution: str):
    """
    Extract the answer from the test solution
    @param test_solution: str
    @return: str
    """
```

## Framework Integration

The content generation interfaces integrate seamlessly with the broader SynLogic architecture through standardized composition patterns:

**Framework Integration Pattern**
```mermaid
graph TD
    subgraph "Content Generation Layer"
        CorpusImpl["Specific Corpus Implementation"]
        GameImpl["Specific Game Implementation"]
    end
    
    subgraph "Base Interfaces"
        Corpus["Corpus (Abstract)"]
        Game["Game (Abstract)"]
    end
    
    subgraph "Core Components"
        Data["Data Class"]
        Verifier["Verifier Interface"]
        ExactMatchVerifier["ExactMatchVerifier"]
        TaskSpecificVerifier["Task-Specific Verifier"]
    end
    
    CorpusImpl -.->|"implements"| Corpus
    GameImpl -.->|"implements"| Game
    
    Corpus -->|"uses"| Data
    Game -->|"uses"| Data
    Corpus -->|"composes"| Verifier
    Game -->|"composes"| Verifier
    
    ExactMatchVerifier -.->|"implements"| Verifier
    TaskSpecificVerifier -.->|"implements"| Verifier
```

This design enables:
- **Polymorphic usage**: Both `Corpus` and `Game` instances can be treated uniformly
- **Flexible verification**: Any verifier implementation can be composed with any generator
- **Consistent data output**: All generators produce standardized `Data` objects

Sources: [corpus/misc/base/corpus.py:1-43](), [games/base/game.py:1-43]()

---

# Page: Task Verification System

# Task Verification System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [base/verifier.py](base/verifier.py)
- [corpus/misc/tasks/arc_agi/scripts/arc_agi_verifier.py](corpus/misc/tasks/arc_agi/scripts/arc_agi_verifier.py)
- [corpus/misc/tasks/bbeh/scripts/bbeh_verifier.py](corpus/misc/tasks/bbeh/scripts/bbeh_verifier.py)

</details>



This document provides an overview of SynLogic's comprehensive verification system that handles answer validation across 35+ different logical reasoning tasks. The verification system ensures accuracy and consistency when evaluating model responses against ground truth answers using task-specific validation strategies.

For detailed information about base verification interfaces, see [Verification Framework](#2.2). For information about task generation, see [Content Generation Interfaces](#2.3).

## Architecture Overview

The verification system is built on a foundation of abstract interfaces with specialized implementations for different task categories. The core architecture enables extensible verification strategies while maintaining consistent interfaces across all task types.

```mermaid
classDiagram
    class Verifier {
        <<abstract>>
        +verify(data: Data, test_answer: str) bool
        +extract_answer(test_solution: str) str
    }
    
    class ExactMatchVerifier {
        +verify(data: Data, test_solution: str) float
        +extract_answer(test_solution: str) str
        +_extract_solution_with_thought(solution_str) str
        +_extract_answer(text) str
    }
    
    class ArcAGIVerifier {
        +verify(data: Data, test_solution: str) float
        +extract_answer(test_solution: str) str
        +_preprocess_answer(answer: str) str
    }
    
    class BBEHVerifier {
        +verify(data: Data, test_solution: str) float
        +extract_answer(test_solution: str) str
        +_fuzzy_match(prediction: str, reference: str) bool
        +_preprocess_answer(answer: str) str
    }
    
    class BBHTaskVerifiers {
        BBHBooleanExpressionsVerifier
        BBHCausalJudgementVerifier
        BBHDateUnderstandingVerifier
        BBHFormalFallaciesVerifier
        BBHSportsUnderstandingVerifier
        BBHWordSortingVerifier
        BBHWebOfLiesVerifier
        BBHMultistepArithmeticVerifier
    }
    
    class SpecializedVerifiers {
        GPQAVerifier
        ZebraPuzzleVerifier
        ArrowMazeVerifier
    }
    
    Verifier <|-- ExactMatchVerifier
    Verifier <|-- ArcAGIVerifier
    Verifier <|-- BBEHVerifier
    Verifier <|-- BBHTaskVerifiers
    Verifier <|-- SpecializedVerifiers
```

Sources: [base/verifier.py:4-28](), [base/verifier.py:64-83](), [corpus/misc/tasks/arc_agi/scripts/arc_agi_verifier.py:25-48](), [corpus/misc/tasks/bbeh/scripts/bbeh_verifier.py:75-96]()

## Verification Pipeline

The verification process follows a consistent pipeline across all task types, with specialized processing at each stage based on the specific requirements of the reasoning task.

```mermaid
flowchart TD
    A["Model Output Text"] --> B["extract_answer()"]
    B --> C["Answer Preprocessing"]
    C --> D["verify()"]
    D --> E["Accuracy Score (0.0-1.0)"]
    
    subgraph "Answer Extraction Methods"
        F["_extract_solution_with_thought()"]
        G["_extract_answer()"]
        H["Regex Pattern Matching"]
        I["JSON/Python Parsing"]
    end
    
    subgraph "Preprocessing Strategies"
        J["Text Normalization"]
        K["JSON Validation"]
        L["Format Conversion"]
        M["Special Character Handling"]
    end
    
    subgraph "Verification Methods"
        N["Exact String Matching"]
        O["Fuzzy String Matching"]
        P["Deep JSON Comparison"]
        Q["Numerical Comparison"]
    end
    
    B --> F
    B --> G
    B --> H
    B --> I
    
    C --> J
    C --> K
    C --> L
    C --> M
    
    D --> N
    D --> O
    D --> P
    D --> Q
    
    F --> G
    G --> J
    I --> K
```

Sources: [base/verifier.py:12-28](), [base/verifier.py:35-61](), [corpus/misc/tasks/arc_agi/scripts/arc_agi_verifier.py:7-23](), [corpus/misc/tasks/bbeh/scripts/bbeh_verifier.py:5-56]()

## Verification Strategies by Task Category

Different reasoning tasks require specialized verification approaches based on their answer formats and complexity requirements.

| Task Category | Verifier Class | Primary Strategy | Answer Format | Key Features |
|---------------|----------------|------------------|---------------|--------------|
| Basic Text Tasks | `ExactMatchVerifier` | Exact matching | Plain text | `<answer>` tag extraction, thought delimiter handling |
| BBH Tasks | `BBH*Verifier` | Regex-based | Multiple choice, short text | Pattern matching, option normalization |
| ARC-AGI | `ArcAGIVerifier` | JSON parsing | 2D arrays | JSON/Python evaluation, structure validation |
| BBEH | `BBEHVerifier` | Fuzzy matching | Various formats | Flexible matching, format tolerance |
| GPQA | `GPQAVerifier` | LaTeX extraction | Mathematical expressions | LaTeX box parsing, equation handling |
| Zebra Puzzle | `ZebraPuzzleVerifier` | Deep comparison | Complex JSON | Nested structure validation |

Sources: [base/verifier.py:64-83](), [corpus/misc/tasks/arc_agi/scripts/arc_agi_verifier.py:25-48](), [corpus/misc/tasks/bbeh/scripts/bbeh_verifier.py:75-96]()

## Answer Extraction Mechanisms

The system employs multiple answer extraction strategies to handle diverse output formats from language models.

```mermaid
flowchart LR
    A["Raw Model Output"] --> B["THOUGHT_DELIMITER_END Check"]
    B --> C["Extract Post-Thought Content"]
    C --> D["Answer Tag Extraction"]
    D --> E["Final Answer"]
    
    subgraph "Tag Processing"
        F["<answer> ... </answer>"]
        G["Pattern: r'<answer>(.*?)</answer>'"]
        H["re.DOTALL Flag"]
        I["strip() Whitespace"]
    end
    
    subgraph "Thought Delimiter Handling"
        J["THOUGHT_DELIMITER_START = ''"]
        L["Split and Extract Post-Think"]
    end
    
    subgraph "Fallback Mechanisms"
        M["Return Empty String"]
        N["Exception Handling"]
        O["Default to Full Text"]
    end
    
    D --> F
    F --> G
    G --> H
    H --> I
    
    B --> J
    B --> K
    C --> L
    
    E --> M
    E --> N
    E --> O
```

Sources: [base/verifier.py:30-62]()

## Specialized Processing Examples

### ARC-AGI JSON Processing

The `ArcAGIVerifier` handles complex 2D array structures requiring robust JSON parsing and validation.

```mermaid
flowchart TD
    A["Raw Answer Text"] --> B["Strip and Lowercase"]
    B --> C["Extract JSON Block"]
    C --> D["Remove Code Fences"]
    D --> E["JSON Parse Attempt"]
    E --> F["Fallback to eval()"]
    F --> G["Structure Validation"]
    G --> H["Return Processed Array"]
    
    subgraph "JSON Extraction"
        I["Split on '```json'"]
        J["Take Last Element"]
        K["Split on '```'"]
        L["Take First Element"]
    end
    
    subgraph "Parsing Methods"
        M["json.loads()"]
        N["eval() Fallback"]
        O["Exception Handling"]
    end
    
    C --> I
    I --> J
    J --> K
    K --> L
    
    E --> M
    F --> N
    G --> O
```

Sources: [corpus/misc/tasks/arc_agi/scripts/arc_agi_verifier.py:7-23]()

### BBEH Fuzzy Matching

The `BBEHVerifier` implements sophisticated fuzzy matching to handle various answer format variations.

```mermaid
flowchart TD
    A["Prediction & Reference"] --> B["Basic Normalization"]
    B --> C["Exact Match Check"]
    C --> D["Option Format Handling"]
    D --> E["Bracket Format Processing"]
    E --> F["Numerical Comparison"]
    F --> G["Whitespace Tolerance"]
    G --> H["Quote Handling"]
    H --> I["Final Match Result"]
    
    subgraph "Normalization Steps"
        J["strip()"]
        K["lower()"]
        L["Format Standardization"]
    end
    
    subgraph "Format Handlers"
        M["(a) vs a Matching"]
        N["[item] vs item Matching"]
        O["Float Comparison"]
        P["Space Removal"]
        Q["Quote Removal"]
    end
    
    B --> J
    J --> K
    K --> L
    
    D --> M
    E --> N
    F --> O
    G --> P
    H --> Q
```

Sources: [corpus/misc/tasks/bbeh/scripts/bbeh_verifier.py:5-56]()

## Integration with Task Generation

The verification system integrates seamlessly with the broader SynLogic framework through standardized interfaces and data structures.

```mermaid
graph TB
    subgraph "Data Flow"
        A["Corpus.generate()"] --> B["Data Objects"]
        B --> C["Verifier.verify()"]
        C --> D["Accuracy Scores"]
        D --> E["Quality Metrics"]
    end
    
    subgraph "Core Components"
        F["Data Class"]
        G["Verifier Interface"]
        H["Task-Specific Verifiers"]
    end
    
    subgraph "Verification Context"
        I["Ground Truth Answer"]
        J["Model Response"]
        K["Verification Logic"]
        L["Success/Failure Result"]
    end
    
    B --> F
    C --> G
    G --> H
    
    C --> I
    C --> J
    K --> L
    I --> K
    J --> K
```

Sources: [base/verifier.py:4-28](), [base/data.py](), [corpus/misc/tasks/arc_agi/scripts/arc_agi_verifier.py:28-41](), [corpus/misc/tasks/bbeh/scripts/bbeh_verifier.py:78-91]()

The verification system serves as a critical component ensuring data quality and enabling reliable evaluation of language model performance across diverse logical reasoning tasks. For detailed implementation specifics, see [BBH Task Verifiers](#3.1), [Specialized Task Verifiers](#3.2), and [Advanced Verification Strategies](#3.3).

---

# Page: BBH Task Verifiers

# BBH Task Verifiers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [corpus/misc/tasks/bbh/scripts/boolean_expressions_verifier.py](corpus/misc/tasks/bbh/scripts/boolean_expressions_verifier.py)
- [corpus/misc/tasks/bbh/scripts/causal_judgement_verifier.py](corpus/misc/tasks/bbh/scripts/causal_judgement_verifier.py)
- [corpus/misc/tasks/bbh/scripts/date_understanding_verifier.py](corpus/misc/tasks/bbh/scripts/date_understanding_verifier.py)
- [corpus/misc/tasks/bbh/scripts/formal_fallacies_verifier.py](corpus/misc/tasks/bbh/scripts/formal_fallacies_verifier.py)
- [corpus/misc/tasks/bbh/scripts/sports_understanding_verifier.py](corpus/misc/tasks/bbh/scripts/sports_understanding_verifier.py)
- [corpus/misc/tasks/bbh/scripts/web_of_lies_verifier.py](corpus/misc/tasks/bbh/scripts/web_of_lies_verifier.py)

</details>



This document covers the Big Bench Hard (BBH) task verification implementations within SynLogic's verification system. BBH task verifiers handle logical reasoning tasks including boolean expressions, causal judgement, date understanding, formal fallacies, sports understanding, and web of lies reasoning. For information about the broader verification framework, see [Verification Framework](#2.2). For specialized task verifiers handling complex parsing requirements, see [Specialized Task Verifiers](#3.2).

## Overview

The BBH (Big Bench Hard) task verifiers form a core subset of SynLogic's verification system, implementing answer extraction and validation for six fundamental logical reasoning task types. Each verifier inherits from the base `Verifier` class and implements specialized regex-based answer extraction patterns tailored to specific response formats.

### BBH Verifier Architecture

```mermaid
classDiagram
    class Verifier {
        <<abstract>>
        +verify(data: Data, test_solution: str) float
        +extract_answer(test_solution: str) str
    }
    
    class BBHBooleanExpressionsVerifier {
        +verify(data: Data, test_solution: str) float
        +extract_answer(test_solution: str) str
        -_extract_solution_with_thought(solution_str: str) str
        -_search_boolean(answer_str: str) str
    }
    
    class BBHCausalJudgementVerifier {
        +verify(data: Data, test_solution: str) float
        +extract_answer(test_solution: str) str
        -_search_yes_no(answer_str: str) str
    }
    
    class BBHDateUnderstandingVerifier {
        +verify(data: Data, test_solution: str) float
        +extract_answer(test_solution: str) str
        -_search_multiple_choice(answer_str: str) str
    }
    
    class BBHFormalFallaciesVerifier {
        +verify(data: Data, test_solution: str) float
        +extract_answer(test_solution: str) str
        -_search_validity(answer_str: str) str
    }
    
    class BBHSportsUnderstandingVerifier {
        +verify(data: Data, test_solution: str) float
        +extract_answer(test_solution: str) str
        -_search_plausibility(answer_str: str) str
    }
    
    class BBHWebOfLiesVerifier {
        +verify(data: Data, test_solution: str) float
        +extract_answer(test_solution: str) str
        -_search_truth_telling(answer_str: str) str
    }
    
    Verifier <|-- BBHBooleanExpressionsVerifier
    Verifier <|-- BBHCausalJudgementVerifier
    Verifier <|-- BBHDateUnderstandingVerifier
    Verifier <|-- BBHFormalFallaciesVerifier
    Verifier <|-- BBHSportsUnderstandingVerifier
    Verifier <|-- BBHWebOfLiesVerifier
```

**Sources:** [corpus/misc/tasks/bbh/scripts/boolean_expressions_verifier.py:1-83](), [corpus/misc/tasks/bbh/scripts/causal_judgement_verifier.py:1-58](), [corpus/misc/tasks/bbh/scripts/date_understanding_verifier.py:1-54](), [corpus/misc/tasks/bbh/scripts/formal_fallacies_verifier.py:1-63](), [corpus/misc/tasks/bbh/scripts/sports_understanding_verifier.py:1-75](), [corpus/misc/tasks/bbh/scripts/web_of_lies_verifier.py:1-77]()

## Common Verification Pattern

All BBH task verifiers follow a standardized verification workflow that ensures consistent answer processing and scoring across different task types.

### Verification Flow

```mermaid
flowchart TD
    A["test_solution: str"] --> B["extract_answer()"]
    B --> C["Answer Extraction Functions"]
    C --> D["_search_pattern()"]
    D --> E["Regex Pattern Matching"]
    E --> F["Extracted Answer"]
    F --> G["verify()"]
    H["data.answer"] --> G
    G --> I["String Comparison"]
    I --> J{"Match?"}
    J -->|Yes| K["return 1.0"]
    J -->|No| L["return 0"]
    
    subgraph "Pattern Types"
        M["_search_boolean()"]
        N["_search_yes_no()"]
        O["_search_multiple_choice()"]
        P["_search_validity()"]
        Q["_search_plausibility()"]
        R["_search_truth_telling()"]
    end
    
    D --> M
    D --> N
    D --> O
    D --> P
    D --> Q
    D --> R
```

**Sources:** [corpus/misc/tasks/bbh/scripts/boolean_expressions_verifier.py:66-82](), [corpus/misc/tasks/bbh/scripts/causal_judgement_verifier.py:26-42](), [corpus/misc/tasks/bbh/scripts/date_understanding_verifier.py:26-42]()

The verification process consists of two main phases:

1. **Answer Extraction**: Applies task-specific regex patterns to extract the predicted answer from model output
2. **Verification**: Compares extracted answer with ground truth using exact string matching

All verifiers return a float accuracy score: `1.0` for correct answers and `0` for incorrect answers or extraction failures.

## Task-Specific Implementations

### Boolean Expressions Verifier

The `BBHBooleanExpressionsVerifier` handles boolean logic reasoning tasks that require true/false responses.

| Feature | Implementation |
|---------|----------------|
| Answer Format | `true` or `false` (case-insensitive) |
| Extraction Strategy | Two-phase: thought delimiter processing + boolean search |
| Special Handling | Supports `<think>` delimiter for reasoning steps |

Key extraction functions:
- `_extract_solution_with_thought()` - Removes reasoning delimiters [corpus/misc/tasks/bbh/scripts/boolean_expressions_verifier.py:22-35]()
- `_search_boolean()` - Strict and flexible boolean pattern matching [corpus/misc/tasks/bbh/scripts/boolean_expressions_verifier.py:45-60]()

**Sources:** [corpus/misc/tasks/bbh/scripts/boolean_expressions_verifier.py:62-83]()

### Yes/No Response Verifiers

Three BBH verifiers handle binary yes/no responses with domain-specific contexts:

#### Causal Judgement Verifier
- **Purpose**: Validates causal reasoning responses
- **Answer Format**: `Yes` or `No`
- **Pattern**: `_search_yes_no()` with strict/flexible matching [corpus/misc/tasks/bbh/scripts/causal_judgement_verifier.py:5-20]()

#### Sports Understanding Verifier
- **Purpose**: Validates sports scenario plausibility
- **Answer Format**: `yes` or `no` (also accepts `plausible`/`not plausible`)
- **Pattern**: `_search_plausibility()` with extended keyword support [corpus/misc/tasks/bbh/scripts/sports_understanding_verifier.py:6-31]()

#### Web of Lies Verifier
- **Purpose**: Validates truth-telling analysis
- **Answer Format**: `yes` or `no` (also accepts truth-telling variations)
- **Pattern**: `_search_truth_telling()` with phrase-based matching [corpus/misc/tasks/bbh/scripts/web_of_lies_verifier.py:6-31]()

**Sources:** [corpus/misc/tasks/bbh/scripts/causal_judgement_verifier.py:22-42](), [corpus/misc/tasks/bbh/scripts/sports_understanding_verifier.py:33-58](), [corpus/misc/tasks/bbh/scripts/web_of_lies_verifier.py:33-58]()

### Multiple Choice Verifier

The `BBHDateUnderstandingVerifier` handles multiple-choice questions with letter-based answer formats.

| Feature | Implementation |
|---------|----------------|
| Answer Format | `(A)`, `(B)`, `(C)`, etc. |
| Extraction Pattern | Parenthetical letter extraction |
| Regex Pattern | `r'\(([A-Z])\)'` |

The `_search_multiple_choice()` function uses a two-tier approach:
1. Strict pattern matching after "The answer is"
2. Flexible extraction anywhere in the response

**Sources:** [corpus/misc/tasks/bbh/scripts/date_understanding_verifier.py:5-20](), [corpus/misc/tasks/bbh/scripts/date_understanding_verifier.py:22-42]()

### Validity Assessment Verifier

The `BBHFormalFallaciesVerifier` evaluates logical argument validity.

| Feature | Implementation |
|---------|----------------|
| Answer Format | `valid` or `invalid` (case-insensitive) |
| Normalization | Converts to lowercase for comparison |
| Pattern Matching | Word boundary detection for accuracy |

**Sources:** [corpus/misc/tasks/bbh/scripts/formal_fallacies_verifier.py:6-21](), [corpus/misc/tasks/bbh/scripts/formal_fallacies_verifier.py:23-48]()

## Answer Extraction Strategies

### Dual-Pattern Matching

All BBH verifiers implement a consistent dual-pattern matching strategy:

```mermaid
flowchart TD
    A["Model Response"] --> B["Strict Pattern Match"]
    B --> C{"Pattern Found?"}
    C -->|Yes| D["Extract from Context"]
    C -->|No| E["Flexible Pattern Match"]
    E --> F{"Pattern Found?"}
    F -->|Yes| G["Extract Anywhere"]
    F -->|No| H["Return Empty String"]
    D --> I["Validate Answer Format"]
    G --> I
    I --> J["Return Extracted Answer"]
```

**Sources:** [corpus/misc/tasks/bbh/scripts/boolean_expressions_verifier.py:46-60](), [corpus/misc/tasks/bbh/scripts/causal_judgement_verifier.py:6-20](), [corpus/misc/tasks/bbh/scripts/date_understanding_verifier.py:6-20]()

### Pattern Matching Table

| Verifier | Strict Pattern | Flexible Pattern | Example Match |
|----------|----------------|------------------|---------------|
| Boolean Expressions | `(?<=[the\|The] answer is )(.*)(?=.)` | `\b(true\|false)\b` | "The answer is true." |
| Causal Judgement | `(?<=[the\|The] answer is )(.*)(?=.)` | `\b(Yes\|No\|yes\|no)\b` | "The answer is Yes." |
| Date Understanding | `(?<=[the\|The] answer is )(.*)(?=.)` | `\(([A-Z])\)` | "The answer is (B)." |
| Formal Fallacies | `(?<=[the\|The] answer is )(.*)(?=.)` | `\b(valid\|invalid)\b` | "The answer is valid." |
| Sports Understanding | `(?<=[the\|The] answer is )(.*)(?=.)` | `\b(yes\|no\|plausible)\b` | "The answer is plausible." |
| Web of Lies | `(?<=[the\|The] answer is )(.*)(?=.)` | `\b(yes\|no\|tells the truth)\b` | "The answer is yes." |

The strict pattern attempts to extract answers from structured response formats, while the flexible pattern serves as a fallback for less structured outputs.

**Sources:** [corpus/misc/tasks/bbh/scripts/boolean_expressions_verifier.py:47-60](), [corpus/misc/tasks/bbh/scripts/causal_judgement_verifier.py:7-18](), [corpus/misc/tasks/bbh/scripts/date_understanding_verifier.py:7-18](), [corpus/misc/tasks/bbh/scripts/formal_fallacies_verifier.py:8-19](), [corpus/misc/tasks/bbh/scripts/sports_understanding_verifier.py:8-29](), [corpus/misc/tasks/bbh/scripts/web_of_lies_verifier.py:8-29]()

---

# Page: Specialized Task Verifiers

# Specialized Task Verifiers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [corpus/misc/tasks/arc_agi/scripts/arc_agi_verifier.py](corpus/misc/tasks/arc_agi/scripts/arc_agi_verifier.py)
- [corpus/misc/tasks/bbeh/scripts/bbeh_verifier.py](corpus/misc/tasks/bbeh/scripts/bbeh_verifier.py)
- [corpus/misc/tasks/gpqa/scripts/gpqa_verifier.py](corpus/misc/tasks/gpqa/scripts/gpqa_verifier.py)
- [corpus/misc/tasks/zebra_puzzle/scripts/zebra_puzzle_verifier.py](corpus/misc/tasks/zebra_puzzle/scripts/zebra_puzzle_verifier.py)

</details>



This section documents the verification implementations for complex reasoning tasks that require sophisticated parsing and comparison logic beyond simple pattern matching. These verifiers handle tasks with complex output formats, multi-modal data structures, and domain-specific answer extraction requirements.

For simpler pattern-based verification used in Big Bench Hard tasks, see [BBH Task Verifiers](#3.1). For the foundational verification framework and interfaces, see [Verification Framework](#2.2).

## Overview

The specialized task verifiers implement domain-specific verification strategies for four primary task categories that require advanced parsing and comparison techniques:

| Task Type | Verifier Class | Primary Challenge | Verification Strategy |
|-----------|----------------|-------------------|----------------------|
| ARC-AGI | `ArcAGIVerifier` | Grid-based visual reasoning | JSON/Python structure parsing |
| GPQA | `GPQAVerifier` | Scientific question answering | LaTeX boxed answer extraction |
| BBEH | `BBEHVerifier` | Multi-format answer handling | Fuzzy matching with preprocessing |
| Zebra Puzzle | `ZebraPuzzleVerifier` | Complex logical relationships | Deep JSON comparison |

**Specialized Verifier Architecture**

```mermaid
graph TB
    subgraph "Specialized Task Verifiers"
        A[ArcAGIVerifier] --> B["_preprocess_answer()"]
        C[GPQAVerifier] --> D["_preprocess_answer()"]
        E[BBEHVerifier] --> F["_preprocess_answer()"]
        G[ZebraPuzzleVerifier] --> H["_verifier()"]
        
        B --> I["JSON/Python parsing"]
        D --> J["LaTeX box extraction"]
        F --> K["Multi-format handling"]
        H --> L["Deep JSON comparison"]
    end
    
    subgraph "Base Framework"
        M[Verifier] --> N["verify()"]
        M --> O["extract_answer()"]
    end
    
    subgraph "Verification Strategies"
        P["Exact Structure Match"]
        Q["Fuzzy String Matching"]
        R["Pattern Extraction"]
        S["Deep Object Comparison"]
    end
    
    A --> M
    C --> M
    E --> M
    G --> M
    
    I --> P
    J --> R
    K --> Q
    L --> S
```

Sources: [corpus/misc/tasks/arc_agi/scripts/arc_agi_verifier.py:25-48](), [corpus/misc/tasks/gpqa/scripts/gpqa_verifier.py:62-83](), [corpus/misc/tasks/bbeh/scripts/bbeh_verifier.py:75-96](), [corpus/misc/tasks/zebra_puzzle/scripts/zebra_puzzle_verifier.py:100-132]()

## ARC-AGI Verifier

The `ArcAGIVerifier` handles Abstract Reasoning Corpus (ARC) tasks that require visual pattern recognition on grids. These tasks output complex nested list structures representing 2D grids with color-coded cells.

**ARC-AGI Verification Process**

```mermaid
flowchart TD
    A["Model Output"] --> B["extract_answer()"]
    B --> C["_preprocess_answer()"]
    C --> D["Split by ```json"]
    D --> E["Extract JSON content"]
    E --> F["json.loads()"]
    F --> G["Fallback to eval()"]
    G --> H["Deep equality check"]
    H --> I["Return 1.0 or 0.0"]
    
    F --> J["JSON Parse Error"]
    J --> G
    G --> K["Eval Error"]
    K --> L["Return None"]
```

The `ArcAGIVerifier` implements a multi-stage parsing approach:

1. **Content Extraction**: Splits response on ` ```json` markers and extracts the last JSON block
2. **JSON Parsing**: Attempts `json.loads()` first, falls back to `eval()` for malformed JSON
3. **Structure Comparison**: Performs exact equality comparison of nested list structures

Key implementation details in [corpus/misc/tasks/arc_agi/scripts/arc_agi_verifier.py:7-23]():

```python
def _preprocess_answer(answer: str) -> str:
    processed = answer.strip().lower()
    processed = processed.split("```json")[-1]
    processed = processed.split("```")[0].strip()
    try:
        processed = json.loads(processed)
    except:
        try:
            processed = eval(processed)
        except:
            return None
    return processed
```

Sources: [corpus/misc/tasks/arc_agi/scripts/arc_agi_verifier.py:1-62]()

## GPQA Verifier

The `GPQAVerifier` handles Graduate-level Physics, Chemistry, and Biology Questions that require extraction of answers from LaTeX-formatted mathematical expressions enclosed in `\boxed{}` commands.

**GPQA LaTeX Extraction Process**

```mermaid
flowchart TD
    A["Model Output"] --> B["extract_answer()"]
    B --> C["_preprocess_answer()"]
    C --> D["Find last \\boxed{"]
    D --> E["Extract substring from position"]
    E --> F["Apply regex pattern"]
    F --> G["\\boxed\\{([^}]*)\\}"]
    G --> H["Return match group"]
    
    D --> I["No \\boxed{ found"]
    I --> J["Return empty string"]
    F --> K["No regex match"]
    K --> J
```

The `GPQAVerifier` specializes in LaTeX answer extraction:

1. **LaTeX Detection**: Searches for the last occurrence of `\boxed{` in the response
2. **Pattern Matching**: Uses regex to extract content within the boxed command
3. **Fuzzy Comparison**: Applies flexible matching for scientific notation and formatting variations

The core extraction logic in [corpus/misc/tasks/gpqa/scripts/gpqa_verifier.py:42-60]():

```python
def _preprocess_answer(answer: str) -> str:
    processed = answer.strip().lower()
    last_box_index = processed.rfind("\\boxed{")
    
    if last_box_index == -1:
        return ""
    processed = processed[last_box_index:]
    
    box_pattern = r'\\boxed\{([^}]*)\}'
    match = re.search(box_pattern, processed)
    if match:
        return match.group(1).strip()
    return ""
```

Sources: [corpus/misc/tasks/gpqa/scripts/gpqa_verifier.py:1-102]()

## BBEH Verifier

The `BBEHVerifier` (Big Bench Enhanced Hard) implements comprehensive fuzzy matching to handle diverse answer formats including parenthetical options, numerical values, and list structures.

**BBEH Fuzzy Matching Strategy**

```mermaid
flowchart TD
    A["Prediction & Reference"] --> B["Basic string comparison"]
    B --> C["Parenthetical format (a) vs a"]
    C --> D["List format [a,b,c] handling"]
    D --> E["Numerical comparison"]
    E --> F["Whitespace normalization"]
    F --> G["Quote removal"]
    G --> H["Bracket wrapping"]
    H --> I["Question mark handling"]
    
    B --> J["Match Found"]
    C --> J
    D --> J
    E --> J
    F --> J
    G --> J
    H --> J
    I --> J
    
    I --> K["No Match"]
```

The `BBEHVerifier` implements the most comprehensive fuzzy matching logic:

1. **Format Normalization**: Handles parenthetical options `(a)` vs `a`
2. **List Processing**: Normalizes list formats and removes quotes/spaces
3. **Numerical Tolerance**: Compares floating-point values with type conversion
4. **Text Cleaning**: Removes whitespace, quotes, and punctuation variations

The fuzzy matching implementation in [corpus/misc/tasks/bbeh/scripts/bbeh_verifier.py:5-56]():

```python
def _fuzzy_match(prediction: str, reference: str) -> bool:
    prediction = prediction.strip().lower()
    reference = reference.strip().lower()
    
    # Handle option formats: (a) vs a
    if len(prediction) == 3 and prediction[0] == "(" and prediction[-1] == ")":
        if len(reference) == 1:
            return prediction[1].lower() == reference.lower()
    
    # Handle list formats
    if reference.startswith("[") and reference.endswith("]"):
        return reference[1:-1].replace(" ", "").replace("'", "").replace("\"", "") == prediction.replace(" ", "").replace("'", "").replace("\"", "")
```

Sources: [corpus/misc/tasks/bbeh/scripts/bbeh_verifier.py:1-115]()

## Zebra Puzzle Verifier

The `ZebraPuzzleVerifier` handles complex logical puzzles that require deep structural comparison of JSON objects representing relationships between entities, attributes, and constraints.

**Zebra Puzzle Deep Comparison**

```mermaid
flowchart TD
    A["User Response & Ground Truth"] --> B["_verifier()"]
    B --> C["Extract JSON from ```json blocks"]
    C --> D["Parse both as JSON objects"]
    D --> E["_deep_compare()"]
    E --> F["Type checking (optional)"]
    F --> G["Recursive structure traversal"]
    G --> H["Dictionary key comparison"]
    H --> I["List length/order comparison"]
    I --> J["Value comparison with type conversion"]
    
    D --> K["JSON Parse Error"]
    K --> L["Fallback to eval()"]
    L --> M["Eval Error"]
    M --> N["Return False"]
    
    J --> O["Deep equality result"]
```

The `ZebraPuzzleVerifier` implements the most sophisticated comparison logic:

1. **JSON Extraction**: Extracts JSON from code blocks and parses both expected and actual responses
2. **Type Safety**: Optional strict type checking for exact object structure matching
3. **Recursive Comparison**: Deep traversal of nested dictionaries and lists
4. **Value Flexibility**: Numeric type conversion for compatible value comparison

The deep comparison implementation in [corpus/misc/tasks/zebra_puzzle/scripts/zebra_puzzle_verifier.py:51-98]():

```python
def _deep_compare(a, b, type_safe):
    if type_safe and type(a) is not type(b):
        return False
    
    if isinstance(a, dict):
        if not isinstance(b, dict) or a.keys() != b.keys():
            return False
        return all(_deep_compare(a[k], b[k], type_safe) for k in a)
    
    elif isinstance(a, list):
        if not isinstance(b, list) or len(a) != len(b):
            return False
        return all(_deep_compare(x, y, type_safe) for x, y in zip(a, b))
```

Sources: [corpus/misc/tasks/zebra_puzzle/scripts/zebra_puzzle_verifier.py:1-132]()

## Verification Strategy Comparison

The specialized verifiers employ distinct strategies based on their domain requirements:

| Strategy | Implementation | Use Cases | Robustness |
|----------|----------------|-----------|------------|
| **Exact Structure Match** | `ArcAGIVerifier` | Grid-based visual patterns | High precision, low tolerance |
| **Pattern Extraction** | `GPQAVerifier` | LaTeX mathematical expressions | Medium precision, format-specific |
| **Fuzzy Matching** | `BBEHVerifier` | Multiple choice and varied formats | High tolerance, format-agnostic |
| **Deep Object Comparison** | `ZebraPuzzleVerifier` | Complex logical relationships | High precision, structure-aware |

**Verification Strategy Decision Tree**

```mermaid
flowchart TD
    A["Answer Format Analysis"] --> B["Structured Data?"]
    B --> C["Yes: Complex Objects"] --> D["ZebraPuzzleVerifier<br/>Deep JSON comparison"]
    B --> E["Yes: Simple Grids"] --> F["ArcAGIVerifier<br/>Exact structure match"]
    B --> G["No: Formatted Text"] --> H["LaTeX/Math?"]
    H --> I["Yes"] --> J["GPQAVerifier<br/>Pattern extraction"]
    H --> K["No"] --> L["Multiple Formats?"]
    L --> M["Yes"] --> N["BBEHVerifier<br/>Fuzzy matching"]
    L --> O["No"] --> P["Standard BBH<br/>Regex patterns"]
```

Each verifier balances precision with robustness based on the expected answer complexity and format variability of their respective task domains.

Sources: [corpus/misc/tasks/arc_agi/scripts/arc_agi_verifier.py](), [corpus/misc/tasks/gpqa/scripts/gpqa_verifier.py](), [corpus/misc/tasks/bbeh/scripts/bbeh_verifier.py](), [corpus/misc/tasks/zebra_puzzle/scripts/zebra_puzzle_verifier.py]()

---

# Page: Advanced Verification Strategies

# Advanced Verification Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [corpus/misc/tasks/bbh/scripts/dyck_languages_verifier.py](corpus/misc/tasks/bbh/scripts/dyck_languages_verifier.py)
- [corpus/misc/tasks/bbh/scripts/multistep_arithmetic_two_verifier.py](corpus/misc/tasks/bbh/scripts/multistep_arithmetic_two_verifier.py)
- [corpus/misc/tasks/bbh/scripts/word_sorting_verifier.py](corpus/misc/tasks/bbh/scripts/word_sorting_verifier.py)

</details>



## Purpose and Scope

This document covers the sophisticated verification approaches used in SynLogic for complex logical reasoning tasks that require advanced answer extraction, normalization, and comparison techniques. These strategies extend beyond simple string matching to handle numerical computation, pattern recognition, text processing, and robust error handling.

For basic verification concepts and the `Verifier` interface, see [Verification Framework](#2.2). For BBH task-specific implementations, see [BBH Task Verifiers](#3.1). For specialized task verifiers like ARC-AGI and GPQA, see [Specialized Task Verifiers](#3.2).

## Pattern-Based Answer Extraction

Advanced verifiers employ sophisticated regex patterns to extract answers from natural language responses while handling multiple response formats and edge cases.

### Strict vs Flexible Pattern Matching

The verification system implements a two-tier pattern matching approach that first attempts strict pattern matching, then falls back to flexible extraction:

```mermaid
flowchart TD
    A["test_solution: str"] --> B["strict_pattern"]
    B --> C{"Strict Match Found?"}
    C -->|Yes| D["extract_answer()"]
    C -->|No| E["flexible_pattern"]
    E --> F{"Flexible Match Found?"}
    F -->|Yes| D
    F -->|No| G["return raw text"]
    D --> H["normalize_answer()"]
    H --> I["final_answer: str"]
```

**Pattern-Based Extraction Implementation**

The `BBHDyckLanguagesVerifier` demonstrates strict pattern matching with fallback mechanisms:

- **Strict Pattern**: `r'(?<=[the|The] answer is )(.*)(?=.)'` - Extracts content between "The answer is" and the final period
- **Fallback Strategy**: Returns stripped raw input when pattern matching fails
- **Normalization**: Removes extra whitespace using `' '.join(test_answer.split())`

Sources: [corpus/misc/tasks/bbh/scripts/dyck_languages_verifier.py:5-13]()

### Context-Aware Word Extraction

The `BBHWordSortingVerifier` implements context-aware extraction that requires knowledge of the original word list to properly identify and extract sorted sequences:

```mermaid
graph TB
    A["original_words: List[str]"] --> B["create_word_pattern()"]
    B --> C["word_pattern = '|'.join(words)"]
    C --> D["regex.compile(word_pattern)"]
    D --> E["strict_match_extraction()"]
    E --> F{"Words Found?"}
    F -->|Yes| G["remove_duplicates()"]
    F -->|No| H["flexible_match_extraction()"]
    H --> I{"Words Found?"}
    I -->|Yes| G
    I -->|No| J["return empty string"]
    G --> K["preserve_order()"]
    K --> L["join_words()"]
```

**Word Pattern Construction**: `word_pattern = "|".join([f"\\b{w}\\b" for w in original_words])` creates word boundary-aware regex patterns.

**Duplicate Removal with Order Preservation**: Uses `collections.OrderedDict` to maintain first occurrence order while removing duplicates.

Sources: [corpus/misc/tasks/bbh/scripts/word_sorting_verifier.py:7-32]()

## Numerical Verification and Type Handling

Advanced numerical verification handles type conversion, negative numbers, and extraction from various response formats.

### Multi-Strategy Number Extraction

The `BBHMultistepArithmeticVerifier` implements robust numerical extraction with multiple fallback strategies:

```mermaid
flowchart TD
    A["answer_str: str"] --> B["strict_number_pattern"]
    B --> C["r'(?<=[the|The] answer is )([-0-9]+)(?=.)'"]
    C --> D{"Match Found?"}
    D -->|Yes| E["int(match.group(1))"]
    D -->|No| F["flexible_number_pattern"]
    F --> G["r'([-0-9]+)'"]
    G --> H{"Match Found?"}
    H -->|Yes| E
    H -->|No| I["return raw_string.strip()"]
    E --> J{"ValueError?"}
    J -->|Yes| I
    J -->|No| K["return int_value"]
```

**Type-Safe Comparison**: The verifier handles both string and integer representations of answers with explicit type checking and conversion:

- **Input Validation**: `isinstance(test_answer, str)` checks before conversion
- **Safe Conversion**: Try-catch blocks around `int()` conversions prevent crashes
- **Bidirectional Conversion**: Both `test_answer` and `ground_truth` undergo the same conversion process

Sources: [corpus/misc/tasks/bbh/scripts/multistep_arithmetic_two_verifier.py:6-26](), [corpus/misc/tasks/bbh/scripts/multistep_arithmetic_two_verifier.py:37-49]()

## Text Processing and Normalization

Advanced text processing ensures consistent comparison by handling whitespace, formatting variations, and encoding issues.

### Whitespace Normalization Strategy

All advanced verifiers implement consistent whitespace normalization:

| Normalization Step | Implementation | Purpose |
|-------------------|----------------|---------|
| Initial Strip | `answer_str.strip()` | Remove leading/trailing whitespace |
| Split-Join | `' '.join(answer.split())` | Collapse multiple spaces to single spaces |
| Final Comparison | `test_answer == ground_truth` | Exact string comparison after normalization |

### Context-Sensitive Extraction

Different task types require specialized extraction logic based on their domain requirements:

```mermaid
graph LR
    A["TaskType"] --> B["DyckLanguages"]
    A --> C["MultistepArithmetic"]
    A --> D["WordSorting"]
    
    B --> E["bracket_sequence_extraction()"]
    C --> F["numerical_extraction()"]
    D --> G["word_list_extraction()"]
    
    E --> H["regex_pattern_matching"]
    F --> I["type_conversion"]
    G --> J["duplicate_removal"]
    
    H --> K["normalize_whitespace()"]
    I --> K
    J --> K
    
    K --> L["final_verification()"]
```

Sources: [corpus/misc/tasks/bbh/scripts/dyck_languages_verifier.py:24-26](), [corpus/misc/tasks/bbh/scripts/word_sorting_verifier.py:46-48]()

## Error Handling and Fallback Mechanisms

Advanced verifiers implement comprehensive error handling to ensure system stability and provide meaningful feedback.

### Exception Handling Hierarchy

All advanced verifiers follow a consistent exception handling pattern:

```mermaid
flowchart TD
    A["verify(data, test_solution)"] --> B["try block"]
    B --> C["extract_answer()"]
    C --> D["normalize_format()"]
    D --> E["compare_answers()"]
    E --> F["return accuracy_score"]
    
    B --> G["except block"]
    G --> H["return False"]
    
    C --> I["extraction_error?"]
    I -->|Yes| J["return raw_input"]
    I -->|No| K["continue processing"]
    
    D --> L["conversion_error?"]
    L -->|Yes| M["return False"]
    L -->|No| N["continue processing"]
```

**Graceful Degradation**: When extraction fails, verifiers return the raw input rather than crashing, allowing for manual inspection of edge cases.

**Binary Fallback**: All verification methods ultimately return `False` for any unhandled exception, ensuring system stability.

Sources: [corpus/misc/tasks/bbh/scripts/dyck_languages_verifier.py:35-36](), [corpus/misc/tasks/bbh/scripts/multistep_arithmetic_two_verifier.py:57-58](), [corpus/misc/tasks/bbh/scripts/word_sorting_verifier.py:57-58]()

## Integration with Verification Pipeline

Advanced verification strategies integrate seamlessly with the base `Verifier` interface while providing task-specific sophistication.

### Verification Interface Compliance

Each advanced verifier maintains compatibility with the abstract `Verifier` interface:

```mermaid
classDiagram
    class Verifier {
        <<abstract>>
        +verify(data: Data, test_solution: str) float
        +extract_answer(test_solution: str) str
    }
    
    class BBHDyckLanguagesVerifier {
        +verify(data: Data, test_solution: str) float
        +extract_answer(test_solution: str) str
        -_search_brackets(answer_str: str) str
    }
    
    class BBHMultistepArithmeticVerifier {
        +verify(data: Data, test_solution: str) float
        +extract_answer(test_solution: str) str
        -_extract_number(answer_str: str) int|str
    }
    
    class BBHWordSortingVerifier {
        +verify(data: Data, test_solution: str) float
        +extract_answer(test_solution: str, original_words: List[str]) str
        -_extract_sorted_words(answer_str: str, original_words: List[str]) str
    }
    
    Verifier <|-- BBHDyckLanguagesVerifier
    Verifier <|-- BBHMultistepArithmeticVerifier
    Verifier <|-- BBHWordSortingVerifier
```

**Method Signature Extensions**: Some advanced verifiers extend the `extract_answer()` method with additional parameters (e.g., `original_words` in `BBHWordSortingVerifier`) while maintaining interface compatibility through method overloading.

**Score Standardization**: All verifiers return standardized accuracy scores (`1.0` for correct, `0` for incorrect, `False` for errors).

Sources: [corpus/misc/tasks/bbh/scripts/dyck_languages_verifier.py:15-40](), [corpus/misc/tasks/bbh/scripts/multistep_arithmetic_two_verifier.py:28-62](), [corpus/misc/tasks/bbh/scripts/word_sorting_verifier.py:34-62]()

---

# Page: Game Generation System

# Game Generation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [games/base/game.py](games/base/game.py)
- [games/tasks/arrow_maze/README.md](games/tasks/arrow_maze/README.md)
- [games/tasks/arrow_maze/scripts/arrow_maze.py](games/tasks/arrow_maze/scripts/arrow_maze.py)

</details>



## Purpose and Scope

The Game Generation System provides interactive puzzle generation capabilities within the SynLogic framework, specifically focusing on spatial reasoning and logic games that produce verifiable solutions. This system implements the abstract `Game` interface to create structured puzzle experiences with automated verification.

For information about the underlying content generation interfaces that games extend, see [Content Generation Interfaces](#2.3). For details about the verification mechanisms used by games, see [Task Verification System](#3).

The current implementation includes two primary game types: Arrow Maze puzzles and Boolean Expressions games, with the Arrow Maze representing the most comprehensive implementation of the game generation architecture.

Sources: [games/base/game.py:1-43](), [games/tasks/arrow_maze/README.md:1-88]()

## Game Architecture Overview

### Base Game Interface

The game generation system is built on the abstract `Game` class that defines the core interface for all interactive puzzle implementations.

```mermaid
classDiagram
    class Game {
        <<abstract>>
        +string name
        +Verifier verifier
        +__init__(name, verifier)
        +generate(num_of_questions, max_attempts)* List~Data~
        +verify(data, test_solution) bool
        +extract_answer(test_solution)* str
    }
    
    class ArrowMaze {
        +ARROWS dict
        +__init__()
        +generate(num_of_questions, max_attempts, width, height, arrow_fill_rate_min, arrow_fill_rate_max) List~Data~
        +extract_answer(test_solution) str
        +_generate_maze(n, m, num_numbers, min_numbers) Tuple
        +_is_valid_maze(maze, solution) bool
        +_count_arrow_rays(solution, i, j) int
    }
    
    class ArrowMazeVerifier {
        +verify(data, test_solution) float
        +extract_answer(test_solution) str
    }
    
    class Data {
        +string question
        +string answer
        +dict metadata
    }
    
    Game <|-- ArrowMaze
    Game --> Verifier : composition
    Game --> Data : uses
    ArrowMaze --> ArrowMazeVerifier : uses
```

**Game Interface Components**

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `name` | Game identifier | String describing the game type |
| `verifier` | Answer validation | Composed verifier instance for solution checking |
| `generate()` | Puzzle creation | Abstract method for generating game instances |
| `extract_answer()` | Solution parsing | Abstract method for parsing model responses |
| `verify()` | Solution validation | Delegates to composed verifier |

Sources: [games/base/game.py:7-43]()

### Game Generation Process

```mermaid
flowchart TD
    A["generate(num_of_questions, max_attempts, ...)"] --> B["Initialize parameters"]
    B --> C["Generate single puzzle instance"]
    C --> D["_generate_maze(n, m, num_numbers)"]
    D --> E["Place numbers in grid regions"]
    E --> F["Create arrow rays from numbers"]
    F --> G["Fill remaining cells with arrows"]
    G --> H["_is_valid_maze(maze, solution)"]
    H --> I{Valid?}
    I -->|No| J["Increment attempts"]
    J --> K{attempts < max_attempts?}
    K -->|Yes| C
    K -->|No| L["Return generated puzzles"]
    I -->|Yes| M["Create Data object with metadata"]
    M --> N["Add to results list"]
    N --> O{Need more puzzles?}
    O -->|Yes| C
    O -->|No| L
```

Sources: [games/tasks/arrow_maze/scripts/arrow_maze.py:42-128]()

## Arrow Maze Implementation

### Core Game Mechanics

The `ArrowMaze` class implements a spatial reasoning puzzle where players must fill grid cells with directional arrows that form ray sequences originating from numbered cells.

```mermaid
graph TB
    subgraph "ArrowMaze Generation Pipeline"
        A["ArrowMaze.__init__()"] --> B["Initialize ARROWS mapping"]
        B --> C["Set ArrowMazeVerifier"]
        
        D["generate()"] --> E["_generate_maze()"]
        E --> F["Place numbers in 9 grid regions"]
        F --> G["Create arrow rays from numbers"]
        G --> H["Apply arrow_fill_rate prefilling"]
        H --> I["_is_valid_maze() validation"]
        I --> J["prompt_arrow_maze() question generation"]
        J --> K["Create Data object with metadata"]
    end
    
    subgraph "Arrow Direction System"
        L["ARROWS = {"] 
        M["'↑': (-1, 0)"]
        N["'↓': (1, 0)"] 
        O["'←': (0, -1)"]
        P["'→': (0, 1)"]
        Q["'↖': (-1, -1)"]
        R["'↗': (-1, 1)"]
        S["'↘': (1, 1)"]
        T["'↙': (1, -1)"]
        U["}"]
        L --> M
        L --> N
        L --> O
        L --> P
        L --> Q
        L --> R
        L --> S
        L --> T
        L --> U
    end
    
    subgraph "Validation Components"
        V["_count_arrow_rays()"]
        W["_mark_covered_arrows()"]
        X["_is_valid_maze()"]
        V --> X
        W --> X
    end
```

**Arrow Maze Parameters**

| Parameter | Type | Range | Purpose |
|-----------|------|-------|---------|
| `width` | int | 4-12 | Grid column count |
| `height` | int | 4-12 | Grid row count |
| `arrow_fill_rate_min` | float | 0.0-1.0 | Minimum pre-filled arrow ratio |
| `arrow_fill_rate_max` | float | 0.0-1.0 | Maximum pre-filled arrow ratio |
| `num_numbers` | int | 4-width+height | Count of number cells to place |

Sources: [games/tasks/arrow_maze/scripts/arrow_maze.py:24-34](), [games/tasks/arrow_maze/scripts/arrow_maze.py:42-55]()

### Maze Generation Algorithm

The maze generation process uses a sophisticated multi-stage approach to create valid puzzles:

```mermaid
flowchart TD
    A["_generate_maze(n, m, num_numbers)"] --> B["Initialize empty maze and solution grids"]
    B --> C["Divide grid into 9 regions"]
    C --> D["Distribute numbers across regions"]
    D --> E["Place numbers with distance constraints"]
    E --> F["For each number position:"]
    F --> G["Select random arrow directions"]
    G --> H["Create ray sequences in selected directions"]
    H --> I["Update number value = total arrows covered"]
    I --> J["Fill remaining X cells with arrows"]
    J --> K["Ensure all arrows are covered by some number"]
    K --> L["Optimize: merge value-1 numbers when possible"]
    L --> M["Final validation with _is_valid_maze()"]
    M --> N{Valid?}
    N -->|No| O["Fall back to _generate_basic_maze()"]
    N -->|Yes| P["Return (maze, solution)"]
```

**Grid Region Distribution Strategy**

The algorithm divides the grid into 9 regions to ensure balanced number placement:

| Region | Bounds | Purpose |
|--------|--------|---------|
| Top-Left | (0,0) to (n/3, m/3) | Corner constraint testing |
| Top-Center | (0, m/3) to (n/3, 2m/3) | Edge ray generation |
| Top-Right | (0, 2m/3) to (n/3, m) | Corner constraint testing |
| Center-Left | (n/3, 0) to (2n/3, m/3) | Edge ray generation |
| **Center** | (n/3, m/3) to (2n/3, 2m/3) | **Higher number density** |
| Center-Right | (n/3, 2m/3) to (2n/3, m) | Edge ray generation |
| Bottom-Left | (2n/3, 0) to (n, m/3) | Corner constraint testing |
| Bottom-Center | (2n/3, m/3) to (n, 2m/3) | Edge ray generation |
| Bottom-Right | (2n/3, 2m/3) to (n, m) | Corner constraint testing |

Sources: [games/tasks/arrow_maze/scripts/arrow_maze.py:130-250](), [games/tasks/arrow_maze/scripts/arrow_maze.py:148-188]()

### Answer Extraction and Verification

The `ArrowMaze.extract_answer()` method uses sophisticated pattern matching to parse model responses:

```mermaid
flowchart TD
    A["extract_answer(test_solution)"] --> B["Try Python code block patterns"]
    B --> C["regex: ```python\\s*\\n(.*?\\[.*?\\].*?)\\n```"]
    C --> D["regex: ```\\s*\\n(.*?\\[.*?\\].*?)\\n```"]
    D --> E["regex: ```(.*?\\[.*?\\].*?)```"]
    E --> F{Found code block?}
    F -->|Yes| G["eval() Python code"]
    G --> H{Valid 2D list?}
    H -->|Yes| I["json.dumps(grid)"]
    H -->|No| J["Try direct list pattern"]
    F -->|No| J
    J --> K["regex: \\[\\s*\\[.*?\\]\\s*\\]"]
    K --> L{Found list?}
    L -->|Yes| M["eval() list content"]
    M --> N{Valid 2D list?}
    N -->|Yes| I
    N -->|No| O["Return empty string"]
    L -->|No| O
```

Sources: [games/tasks/arrow_maze/scripts/arrow_maze.py:1093-1141]()

## Integration with SynLogic Framework

### Data Object Structure

Games generate `Data` objects with comprehensive metadata for downstream processing:

```mermaid
graph LR
    subgraph "Data Object for Arrow Maze"
        A["Data"] --> B["question: prompt_arrow_maze()"]
        A --> C["answer: json.dumps(solution)"]
        A --> D["metadata: {"]
        D --> E["trace_id: uuid4()"]
        D --> F["maze: problem_grid"]
        D --> G["solution: solution_grid"]
        D --> H["height: n"]
        D --> I["width: m"]
        D --> J["arrow_fill_rate: float"]
        D --> K["}"]
    end
    
    subgraph "Verification Pipeline"
        L["ArrowMazeVerifier"] --> M["Grid size validation"]
        M --> N["Number position checking"]
        N --> O["Arrow symbol validation"]
        O --> P["Ray coverage verification"]
        P --> Q["Return accuracy score"]
    end
    
    subgraph "Output Integration"
        R["JSONL files"] --> S["HuggingFace datasets"]
        T["Verifiable rewards"] --> U["RL training data"]
    end
    
    A --> L
    A --> R
    A --> T
```

Sources: [games/tasks/arrow_maze/scripts/arrow_maze.py:105-117]()

### Command Line Interface

The Arrow Maze system provides comprehensive CLI options for data generation:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--num_of_data` | 100 | Number of puzzles to generate |
| `--max_attempts` | 10000 | Maximum generation attempts per puzzle |
| `--width` | 8 | Grid width |
| `--height` | 8 | Grid height |
| `--arrow_fill_rate_min` | 0.0 | Minimum pre-fill ratio |
| `--arrow_fill_rate_max` | 0.0 | Maximum pre-fill ratio |

**Example Usage:**
```bash
python -m games.tasks.arrow_maze.scripts.arrow_maze \
  --num_of_data 100 \
  --width 8 \
  --height 8 \
  --arrow_fill_rate_min 0.0 \
  --arrow_fill_rate_max 0.3
```

Sources: [games/tasks/arrow_maze/scripts/arrow_maze.py:1143-1198](), [games/tasks/arrow_maze/README.md:74-87]()

---

# Page: Arrow Maze Implementation

# Arrow Maze Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [games/tasks/arrow_maze/README.md](games/tasks/arrow_maze/README.md)
- [games/tasks/arrow_maze/scripts/arrow_maze.py](games/tasks/arrow_maze/scripts/arrow_maze.py)
- [games/tasks/arrow_maze/scripts/arrow_maze_prompt.py](games/tasks/arrow_maze/scripts/arrow_maze_prompt.py)
- [games/tasks/arrow_maze/scripts/arrow_maze_verifier.py](games/tasks/arrow_maze/scripts/arrow_maze_verifier.py)

</details>



This document covers the complete Arrow Maze game implementation within the SynLogic framework. The Arrow Maze is a logical reasoning puzzle game where players fill empty grid cells with directional arrows according to specific ray-casting rules. For information about other game implementations, see [Boolean Expressions Implementation](#4.2). For the broader game generation system, see [Game Generation System](#4).

## Purpose and Scope

The Arrow Maze implementation provides a complete system for generating, verifying, and prompting arrow-based logic puzzles. The system generates n×m grids where numbers represent ray starting points and players must fill empty cells with directional arrows such that the total arrow count in all rays from each number equals that number's value.

## Game Rules and Mechanics

The Arrow Maze follows a specific set of logical constraints:

| Rule Component | Description |
|----------------|-------------|
| Grid Structure | n×m grid with "X" representing empty cells |
| Ray Starting Points | Numbers represent the origin points for arrow rays |
| Arrow Directions | Eight directions: ↑, ↓, ←, →, ↖, ↗, ↘, ↙ |
| Ray Constraint | Total arrows in all rays from a number must equal that number |
| Coverage Rule | All arrows must be covered by some ray |

### Arrow Direction Mapping

```mermaid
graph TD
    subgraph "Arrow Direction System"
        A["ARROWS Dictionary"] --> B["↑: (-1, 0)"]
        A --> C["↓: (1, 0)"]
        A --> D["←: (0, -1)"]
        A --> E["→: (0, 1)"]
        A --> F["↖: (-1, -1)"]
        A --> G["↗: (-1, 1)"]
        A --> H["↘: (1, 1)"]
        A --> I["↙: (1, -1)"]
    end
```

Sources: [games/tasks/arrow_maze/scripts/arrow_maze.py:24-34](), [games/tasks/arrow_maze/scripts/arrow_maze_verifier.py:26-35]()

## Core Implementation Architecture

The Arrow Maze system consists of three primary classes that work together to provide complete game functionality:

```mermaid
classDiagram
    class ArrowMaze {
        +string name
        +ArrowMazeVerifier verifier
        +dict ARROWS
        +generate(num_of_questions, max_attempts, width, height, arrow_fill_rate_min, arrow_fill_rate_max) List~Data~
        +extract_answer(test_solution) string
        -_generate_maze(n, m, num_numbers, min_numbers) Tuple
        -_generate_basic_maze(n, m, num_numbers, min_numbers) Tuple
        -_mark_covered_arrows(solution, covered, i, j) void
        -_is_valid_maze(maze, solution) bool
        -_count_arrow_rays(solution, i, j) int
    }
    
    class ArrowMazeVerifier {
        +set VALID_ARROWS
        +dict ARROWS_DIRECTIONS
        +verify(data, test_solution_str) bool
        +extract_answer(test_solution) string
        -_verify_grid_size(test_answer, question_grid) bool
        -_verify_number_positions(test_answer, question_grid) bool
        -_verify_all_blanks_filled(test_answer, question_grid) bool
        -_verify_arrow_symbols(test_answer) bool
        -_verify_prefilled_arrows(test_answer, question_grid) bool
        -_verify_arrow_rays(test_answer) bool
        -_verify_number_rays(test_answer) bool
        -_count_arrow_rays(grid, i, j) int
    }
    
    class PromptGeneration {
        +list chinese_prompt_candidates
        +list english_prompt_candidates
        +format_maze(maze) string
        +prompt_arrow_maze(maze, n, m, is_chinese) string
    }
    
    Game <|-- ArrowMaze
    Verifier <|-- ArrowMazeVerifier
    ArrowMaze --> ArrowMazeVerifier : uses
    ArrowMaze --> PromptGeneration : uses
```

Sources: [games/tasks/arrow_maze/scripts/arrow_maze.py:14-40](), [games/tasks/arrow_maze/scripts/arrow_maze_verifier.py:7-36](), [games/tasks/arrow_maze/scripts/arrow_maze_prompt.py:5-84]()

## Maze Generation System

The `ArrowMaze.generate()` method implements a sophisticated maze generation algorithm with multiple fallback strategies:

```mermaid
flowchart TD
    A["generate(num_of_questions, max_attempts, width, height, arrow_fill_rate_min, arrow_fill_rate_max)"] --> B["Initialize empty maze and solution grids"]
    B --> C["Calculate actual_num_numbers and arrow_fill_rate"]
    C --> D["_generate_maze(n, m, num_numbers, min_numbers)"]
    D --> E["Divide maze into 9 regions"]
    E --> F["Place numbers in regions with distance constraints"]
    F --> G["Create rays from each number using balanced priority"]
    G --> H["Fill remaining positions with arrows or numbers"]
    H --> I["Merge value-1 numbers to increase complexity"]
    I --> J["_is_valid_maze(maze, solution)"]
    J -->|Valid| K["Apply arrow_fill_rate pre-filling"]
    J -->|Invalid| L["_generate_basic_maze(n, m, num_numbers, min_numbers)"]
    K --> M["Create Data object with metadata"]
    L --> M
    M --> N["Return game_data_list"]
```

### Region-Based Number Placement

The generation algorithm divides the maze into 9 regions to ensure balanced number distribution:

| Region | Position | Number Allocation |
|--------|----------|-------------------|
| Center | (n//3 to 2*n//3, m//3 to 2*m//3) | Extra numbers allocated |
| Corners | 4 corner regions | Base allocation |
| Edges | 4 edge regions | Base allocation |

Sources: [games/tasks/arrow_maze/scripts/arrow_maze.py:42-128](), [games/tasks/arrow_maze/scripts/arrow_maze.py:148-186](), [games/tasks/arrow_maze/scripts/arrow_maze.py:187-249]()

## Verification System

The `ArrowMazeVerifier` implements a comprehensive seven-step verification process:

```mermaid
flowchart TD
    A["verify(data, test_solution_str)"] --> B["extract_answer(test_solution_str)"]
    B --> C["_verify_grid_size(test_answer, question_grid)"]
    C --> D["_verify_number_positions(test_answer, question_grid)"]
    D --> E["_verify_all_blanks_filled(test_answer, question_grid)"]
    E --> F["_verify_arrow_symbols(test_answer)"]
    F --> G["_verify_prefilled_arrows(test_answer, question_grid)"]
    G --> H["_verify_arrow_rays(test_answer)"]
    H --> I["_verify_number_rays(test_answer)"]
    I --> J["Return verification result"]
    
    subgraph "Verification Rules"
        K["Grid dimensions match"]
        L["Number positions and values match"]
        M["All X cells filled with arrows"]
        N["Only valid arrow symbols used"]
        O["Pre-filled arrows unchanged"]
        P["All arrows covered by rays"]
        Q["Ray counts equal number values"]
    end
```

### Ray Coverage Algorithm

The verification system uses a coverage marking algorithm to ensure all arrows are reachable from number starting points:

```mermaid
graph TD
    A["Initialize covered[n][m] = False"] --> B["Mark all number positions as covered"]
    B --> C["For each number position (i,j)"]
    C --> D["For each arrow direction"]
    D --> E["Follow ray: (ni, nj) = (i+di, j+dj)"]
    E --> F["While in bounds and arrow matches direction"]
    F --> G["Mark covered[ni][nj] = True"]
    G --> H["Continue ray: (ni, nj) = (ni+di, nj+dj)"]
    H --> F
    F --> I["Check if all arrows are covered"]
```

Sources: [games/tasks/arrow_maze/scripts/arrow_maze_verifier.py:37-92](), [games/tasks/arrow_maze/scripts/arrow_maze_verifier.py:170-208](), [games/tasks/arrow_maze/scripts/arrow_maze_verifier.py:210-256]()

## Answer Extraction and Parsing

Both `ArrowMaze` and `ArrowMazeVerifier` implement identical `extract_answer()` methods using regex patterns to parse model responses:

| Pattern Type | Regex Pattern | Purpose |
|--------------|---------------|---------|
| Python Code Block | `r'```python\s*\n(.*?\[.*?\].*?)\n```'` | Standard code blocks |
| Generic Code Block | `r'```\s*\n(.*?\[.*?\].*?)\n```'` | Untagged code blocks |
| Inline Code | `r'```(.*?\[.*?\].*?)```'` | Single-line code blocks |
| Direct Lists | `r'\[\s*\[.*?\]\s*\]'` | Raw 2D array patterns |

Sources: [games/tasks/arrow_maze/scripts/arrow_maze.py:1093-1140](), [games/tasks/arrow_maze/scripts/arrow_maze_verifier.py:258-304]()

## Prompt Generation System

The prompt generation system provides multilingual support with template variation:

```mermaid
graph LR
    A["prompt_arrow_maze(maze, n, m, is_chinese)"] --> B["format_maze(maze)"]
    B --> C{"is_chinese?"}
    C -->|True| D["random.choice(chinese_prompt_candidates)"]
    C -->|False| E["random.choice(english_prompt_candidates)"]
    D --> F["Add Chinese format requirements"]
    E --> G["Add English format requirements"]
    F --> H["Format with maze_str, n, m parameters"]
    G --> H
    H --> I["Return formatted prompt"]
```

### Template Categories

| Language | Template Count | Format Requirements |
|----------|----------------|-------------------|
| Chinese | 10 templates | Python code block with 2D array |
| English | 10 templates | Python code block with 2D array |

Sources: [games/tasks/arrow_maze/scripts/arrow_maze_prompt.py:5-84](), [games/tasks/arrow_maze/scripts/arrow_maze_prompt.py:59-84]()

## Difficulty Control Mechanisms

The system provides multiple difficulty control parameters:

| Parameter | Range | Effect |
|-----------|-------|--------|
| `arrow_fill_rate_min/max` | 0.0-1.0 | Controls pre-filled arrow percentage |
| `width` and `height` | Configurable | Controls maze size |
| `num_numbers` | 4 to m+n | Controls number density |

The `arrow_fill_rate` parameter specifically controls puzzle difficulty by pre-filling a percentage of the solution arrows, making the puzzle easier as more arrows are revealed.

Sources: [games/tasks/arrow_maze/scripts/arrow_maze.py:42-54](), [games/tasks/arrow_maze/scripts/arrow_maze.py:67-93]()

---

# Page: Boolean Expressions Implementation

# Boolean Expressions Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [corpus/misc/tasks/bbh/scripts/boolean_expressions_verifier.py](corpus/misc/tasks/bbh/scripts/boolean_expressions_verifier.py)
- [games/tasks/boolean_expressions/scripts/boolean_expressions.py](games/tasks/boolean_expressions/scripts/boolean_expressions.py)

</details>



This document covers the Boolean Expressions game implementation within SynLogic's game generation system. This system generates complex logical reasoning tasks involving boolean expression evaluation with multi-choice answers. For BBH task verification of boolean expressions, see [3.1](#3.1). For the general game generation framework, see [4](#4).

## System Overview

The Boolean Expressions implementation consists of a comprehensive expression generation engine that creates logical reasoning problems by combining arithmetic operations, factual statements, and boolean logic operators. The system supports both English and Chinese languages and generates configurable difficulty levels through expression depth control.

**Boolean Expressions Architecture**

```mermaid
graph TB
    subgraph "BooleanExpressions Game Class"
        A[BooleanExpressions] --> B["generate()"]
        A --> C["generate_problem()"]
        A --> D["generate_boolean_expr()"]
        A --> E["evaluate_expression()"]
    end
    
    subgraph "Expression Types"
        F["generate_arithmetic_expr()"] --> G["Arithmetic Operations"]
        H["generate_comparison_expr()"] --> I["Comparison Logic"]
        J["generate_fact_expr()"] --> K["Factual Statements"]
    end
    
    subgraph "Language Support"
        L["TRUE_FACTS_EN/CN"] --> M["English Facts"]
        L --> N["Chinese Facts"]
        O["TEXT_TO_OP_EN/CN"] --> P["English Operators"]
        O --> Q["Chinese Operators"]
    end
    
    subgraph "Verification Integration"
        R[BooleanExpressionsVerifier] --> S["extract_answer()"]
        R --> T["verify()"]
    end
    
    A --> F
    A --> H
    A --> J
    D --> F
    D --> H
    D --> J
    
    A --> L
    A --> O
    A --> R
    
    B --> U[Data]
    C --> U
```

Sources: [games/tasks/boolean_expressions/scripts/boolean_expressions.py:1-462]()

## Expression Generation System

The core of the Boolean Expressions system lies in its multi-layered expression generation approach. The `BooleanExpressions` class implements three primary expression types that can be recursively combined to create complex logical structures.

**Expression Generation Workflow**

```mermaid
flowchart TD
    A["generate_boolean_expr(depth)"] --> B{"depth <= 0 or random"}
    B -->|"Base case"| C["Terminal Expression"]
    B -->|"Recursive"| D["Operator Selection"]
    
    C --> E["generate_comparison_expr()"]
    C --> F["generate_fact_expr()"]
    C --> G["True/False literal"]
    
    D --> H["NOT operator (35%)"]
    D --> I["AND operator (35%)"]
    D --> J["OR operator (30%)"]
    
    H --> K["not (sub_expression)"]
    I --> L["(left) and (right)"]
    J --> M["(left) or (right)"]
    
    E --> N["generate_arithmetic_expr()"]
    F --> O["TRUE_FACTS/FALSE_FACTS"]
    
    N --> P["Arithmetic with TEXT_TO_OP"]
    O --> Q["Factual statements"]
    
    K --> R["preprocess_expression()"]
    L --> R
    M --> R
    P --> R
    Q --> R
    
    R --> S["evaluate_expression()"]
    S --> T["Boolean result"]
```

Sources: [games/tasks/boolean_expressions/scripts/boolean_expressions.py:205-239](), [games/tasks/boolean_expressions/scripts/boolean_expressions.py:146-186](), [games/tasks/boolean_expressions/scripts/boolean_expressions.py:188-196](), [games/tasks/boolean_expressions/scripts/boolean_expressions.py:198-203]()

### Arithmetic Expression Generation

The `generate_arithmetic_expr()` method creates mathematical expressions using both symbolic and textual operators. The system supports basic arithmetic operations (`+`, `-`, `*`, `/`) and can generate either simple binary operations or complex nested expressions.

| Operation Type | Example Expression | Text Equivalent |
|---|---|---|
| Basic Binary | `5 + 3` | `5 plus 3` |
| Complex Nested | `2 * 3 + 4 * 5` | `2 times 3 plus 4 times 5` |
| Division Safety | `7 - (8 / 2)` | `7 minus (8 divided by 2)` |

The method includes safety mechanisms to prevent division by zero and uses the `TEXT_TO_OP` mapping to convert between natural language operators and mathematical symbols.

Sources: [games/tasks/boolean_expressions/scripts/boolean_expressions.py:146-186]()

### Factual Statement Integration

The system maintains curated databases of true and false factual statements in both English and Chinese. The `generate_fact_expr()` method randomly selects from these databases to create expression components based on real-world knowledge.

**Fact Database Structure**

```mermaid
graph LR
    A["TRUE_FACTS_EN"] --> B["15 verified true statements"]
    C["FALSE_FACTS_EN"] --> D["15 verified false statements"]
    E["TRUE_FACTS_CN"] --> F["15 Chinese true statements"]
    G["FALSE_FACTS_CN"] --> H["15 Chinese false statements"]
    
    B --> I["The capital of France is Paris"]
    B --> J["Water boils at 100 degrees Celsius"]
    D --> K["The capital of India is Mumbai"]
    D --> L["Humans have three lungs"]
    
    F --> M["法国的首都是巴黎"]
    H --> N["印度的首都是孟买"]
```

Sources: [games/tasks/boolean_expressions/scripts/boolean_expressions.py:24-95](), [games/tasks/boolean_expressions/scripts/boolean_expressions.py:198-203]()

## Multi-Language Support Architecture

The Boolean Expressions system implements comprehensive bilingual support through parallel data structures and operator mappings. The language selection affects fact databases, operator translations, and prompt templates.

**Language Configuration System**

```mermaid
graph TB
    A["Language Selection"] --> B["cn (Chinese)"]
    A --> C["en (English)"]
    A --> D["mixed (Random)"]
    
    B --> E["TRUE_FACTS_CN"]
    B --> F["FALSE_FACTS_CN"]
    B --> G["TEXT_TO_OP_CN"]
    B --> H["prompts_zh"]
    
    C --> I["TRUE_FACTS_EN"]
    C --> J["FALSE_FACTS_EN"]
    C --> K["TEXT_TO_OP_EN"]
    C --> L["prompts_en"]
    
    D --> M["Random choice per question"]
    M --> B
    M --> C
    
    E --> N["自然语言操作符映射"]
    I --> O["Natural language operator mapping"]
```

Sources: [games/tasks/boolean_expressions/scripts/boolean_expressions.py:97-135](), [games/tasks/boolean_expressions/scripts/boolean_expressions.py:389-405]()

### Operator Translation System

The `TEXT_TO_OP` mappings enable natural language mathematical expressions in both languages:

| English Operator | Chinese Operator | Symbol |
|---|---|---|
| `is greater than` | `大于` | `>` |
| `plus` | `加` | `+` |
| `multiplied by` | `乘以` | `*` |
| `is equal to` | `等于` | `==` |

The `preprocess_expression()` method handles the conversion from natural language to evaluable Python expressions by replacing textual operators with their symbolic equivalents.

Sources: [games/tasks/boolean_expressions/scripts/boolean_expressions.py:102-135](), [games/tasks/boolean_expressions/scripts/boolean_expressions.py:241-264]()

## Problem Generation and Multiple Choice Logic

The `generate_problem()` method orchestrates the creation of complete multiple-choice questions by generating several boolean expressions and formatting them as selectable options.

**Multiple Choice Generation Process**

```mermaid
sequenceDiagram
    participant GP as "generate_problem()"
    participant GE as "generate_expressions()"
    participant BE as "generate_boolean_expr()"
    participant EE as "evaluate_expression()"
    participant PE as "preprocess_expression()"
    
    GP->>GE: Request n expressions with depth d
    loop For each expression
        GE->>BE: Generate boolean expression
        BE->>BE: Recursive expression building
        BE-->>GE: Raw expression string
        GE->>PE: Preprocess expression
        PE-->>GE: Python-evaluable expression
        GE->>EE: Evaluate preprocessed expression
        EE-->>GE: Boolean result (True/False)
    end
    GE-->>GP: List of (expression, value) tuples
    GP->>GP: Format as multiple choice options
    GP->>GP: Identify correct answers
    GP-->>GP: Return question and answer
```

Sources: [games/tasks/boolean_expressions/scripts/boolean_expressions.py:314-372](), [games/tasks/boolean_expressions/scripts/boolean_expressions.py:279-312]()

### Answer Generation Logic

The system generates answers by collecting all option labels (A, B, C, etc.) that correspond to expressions evaluating to `True`. The final answer is a comma-separated list of these labels, sorted alphabetically.

```python
# Example answer generation logic
true_options = []  # Collect labels for True expressions
for i, (expr, value) in enumerate(expressions):
    if value:  # Expression evaluates to True
        true_options.append(self.OPTION_LABELS[i])
answer = ",".join(sorted(true_options))  # "A,C,E"
```

Sources: [games/tasks/boolean_expressions/scripts/boolean_expressions.py:337-353]()

## Integration with Verification System

The Boolean Expressions game integrates with the verification framework through the `BooleanExpressionsVerifier` class, which handles answer extraction and validation.

**Verification Integration**

```mermaid
graph LR
    A[BooleanExpressions] --> B[BooleanExpressionsVerifier]
    B --> C["extract_answer()"]
    B --> D["verify()"]
    
    C --> E["_extract_solution_with_thought()"]
    C --> F["_search_boolean()"]
    
    E --> G["Parse <think> delimiters"]
    F --> H["Regex pattern matching"]
    
    D --> I["Compare with ground truth"]
    I --> J["Return accuracy score"]
```

The verifier implements sophisticated answer extraction logic that handles thought delimiters and multiple answer formats, ensuring robust evaluation of model responses.

Sources: [games/tasks/boolean_expressions/scripts/boolean_expressions.py:140-144](), [corpus/misc/tasks/bbh/scripts/boolean_expressions_verifier.py:62-83]()

## Configuration and Usage Parameters

The `BooleanExpressions` class accepts several configuration parameters that control the complexity and format of generated problems:

| Parameter | Default Range | Description |
|---|---|---|
| `min_depth` | 2 | Minimum expression nesting depth |
| `max_depth` | 5 | Maximum expression nesting depth |
| `min_options` | 3 | Minimum number of multiple choice options |
| `max_options` | 6 | Maximum number of multiple choice options |
| `language` | "mixed" | Language selection: "cn", "en", or "mixed" |

The command-line interface supports flexible parameter configuration for batch generation of training data with specific difficulty characteristics.

Sources: [games/tasks/boolean_expressions/scripts/boolean_expressions.py:16-21](), [games/tasks/boolean_expressions/scripts/boolean_expressions.py:421-441]()

---

# Page: Development and Usage

# Development and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [games/tasks/arrow_maze/run.sh](games/tasks/arrow_maze/run.sh)
- [games/tasks/boolean_expressions/run.sh](games/tasks/boolean_expressions/run.sh)

</details>



This document provides practical guidance for developers and users working with the SynLogic framework. It covers system execution, development workflows, and project organization principles that enable effective use of the data synthesis capabilities.

For step-by-step setup instructions and script execution details, see [Getting Started](#5.1). For detailed codebase organization and development practices, see [Project Structure and Development](#5.2).

## System Execution Overview

The SynLogic framework provides multiple entry points for generating logical reasoning data through shell scripts, Python modules, and direct API usage. The system is designed for both batch generation and interactive development workflows.

### Execution Entry Points

```mermaid
graph TB
    subgraph "User Interface Layer"
        A["Shell Scripts"]
        B["Python Scripts"] 
        C["Direct API Usage"]
    end
    
    subgraph "Task Execution Scripts"
        D["games/tasks/arrow_maze/run.sh"]
        E["games/tasks/boolean_expressions/run.sh"]
        F["scripts/arrow_maze.py"]
        G["scripts/boolean_expressions.py"]
    end
    
    subgraph "Core Generation System"
        H["Game Class Implementations"]
        I["Corpus Class Implementations"]
        J["Verifier Implementations"]
    end
    
    subgraph "Output Management"
        K["data/ Directory"]
        L["JSONL Files"]
        M["HuggingFace Dataset"]
    end
    
    A --> D
    A --> E
    B --> F
    B --> G
    C --> H
    C --> I
    
    D --> F
    E --> G
    F --> H
    G --> H
    
    H --> J
    I --> J
    J --> K
    K --> L
    L --> M
    
    style A fill:#f9f9f9
    style H fill:#f0f0f0
    style K fill:#e8f4fd
```

**System Execution Flow Diagram**

The execution model follows a layered approach where shell scripts provide convenient batch processing, Python scripts offer parameterized generation, and direct API usage enables programmatic integration.

Sources: [games/tasks/arrow_maze/run.sh:1-12](), [games/tasks/boolean_expressions/run.sh:1-7]()

### Script-Based Generation Pattern

The framework employs a standardized script pattern for task generation. Each task type provides both shell script wrappers and Python script implementations:

| Component | Purpose | Example |
|-----------|---------|---------|
| Shell Scripts | Batch processing with predefined parameters | `run.sh` files in task directories |
| Python Scripts | Parameterized generation with command-line arguments | `scripts/*.py` modules |
| Parameter Ranges | Systematic exploration of task difficulty | Nested loops over depth, options, dimensions |

The arrow maze generation demonstrates this pattern with parameterized dimensions and fill rates [games/tasks/arrow_maze/run.sh:11](), while boolean expressions use systematic parameter sweeps [games/tasks/boolean_expressions/run.sh:1-6]().

Sources: [games/tasks/arrow_maze/run.sh:11](), [games/tasks/boolean_expressions/run.sh:1-6]()

## Development Workflow Architecture

The development workflow supports both individual task development and system-wide generation campaigns through modular script organization and consistent directory structures.

### File Organization Strategy

```mermaid
graph TB
    subgraph "Project Root Structure"
        A["Root Directory"]
        B["games/"]
        C["corpus/"]
        D["scripts/"]
        E["base/"]
    end
    
    subgraph "Task Implementation Pattern"
        F["games/tasks/{task_name}/"]
        G["run.sh"]
        H["README.md"]
        I["scripts/{task_name}.py"]
    end
    
    subgraph "Development Assets"
        J["data/"]
        K["utils/"]
        L["eval/"]
        M["tests/"]
    end
    
    subgraph "Version Control Exclusions"
        N[".gitignore"]
        O["*.pyc, *.json, *.jsonl"]
        P["data/, eval/, tests/"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    
    B --> F
    F --> G
    F --> H
    D --> I
    
    A --> J
    A --> K
    A --> L
    A --> M
    
    A --> N
    N --> O
    N --> P
    
    style A fill:#f9f9f9
    style F fill:#f0f0f0
    style N fill:#ffe8e8
```

**Development File Organization Diagram**

The project structure separates executable scripts, implementation code, and generated data to support clean development workflows and version control practices.

Sources: [.gitignore:1-19]()

### Task Development Lifecycle

Each reasoning task follows a standardized development pattern that ensures consistency across the framework's 35+ task implementations:

1. **Base Class Implementation** - Inherit from `Game` or `Corpus` abstract classes
2. **Verifier Development** - Implement task-specific verification logic
3. **Script Creation** - Develop parameterized Python generation scripts
4. **Shell Wrapper** - Create convenience scripts for batch execution
5. **Data Directory Setup** - Establish output directory structure

The shell scripts create necessary directories and invoke Python scripts with specific parameter configurations [games/tasks/arrow_maze/run.sh:7-11]().

Sources: [games/tasks/arrow_maze/run.sh:7-11]()

## System Integration Points

The SynLogic framework provides multiple integration approaches to accommodate different usage patterns, from research experimentation to production data generation.

### API Integration Architecture

```mermaid
graph LR
    subgraph "Integration Approaches"
        A["Command Line Interface"]
        B["Python Module Import"]
        C["Shell Script Execution"]
        D["Batch Processing"]
    end
    
    subgraph "Core Framework APIs"
        E["Data.from_jsonl_file()"]
        F["Game.generate()"]
        G["Corpus.generate()"]
        H["Verifier.verify()"]
    end
    
    subgraph "Parameter Configuration"
        I["--num_of_data"]
        J["--width, --height"]
        K["--arrow_fill_rate_min/max"]
        L["--min_depth, --max_depth"]
    end
    
    subgraph "Output Handling"
        M["JSONL File Generation"]
        N["Data Object Creation"]
        O["Verification Results"]
        P["Metadata Enrichment"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
    
    A --> I
    B --> J
    C --> K
    D --> L
    
    F --> M
    G --> N
    H --> O
    E --> P
    
    style E fill:#f0f0f0
    style I fill:#e8f4fd
    style M fill:#f0f8e8
```

**System Integration Points Diagram**

The integration architecture supports flexible parameter configuration and consistent output handling across different usage modalities.

Sources: [games/tasks/arrow_maze/run.sh:11](), [games/tasks/boolean_expressions/run.sh:3-4]()

### Parameterization Strategy

The framework employs systematic parameterization to enable controlled generation of reasoning tasks with varying difficulty levels:

| Parameter Category | Arrow Maze Example | Boolean Expressions Example |
|-------------------|-------------------|----------------------------|
| **Structural** | `--width 5 --height 5` | `--min_depth 2 --max_depth 4` |
| **Content Density** | `--arrow_fill_rate_min 0.3` | `--min_options 4 --max_options 6` |
| **Generation Volume** | `--num_of_data 1000` | `--num_of_data 100` |
| **Output Control** | Data directory creation | Systematic parameter sweeps |

The boolean expressions script demonstrates nested parameter exploration through loop structures [games/tasks/boolean_expressions/run.sh:1-6](), while arrow maze uses range-based fill rate configuration [games/tasks/arrow_maze/run.sh:11]().

Sources: [games/tasks/arrow_maze/run.sh:11](), [games/tasks/boolean_expressions/run.sh:1-6]()

## Project Configuration and Environment

The framework maintains a clean separation between source code, generated data, and development artifacts through comprehensive `.gitignore` configuration and directory conventions.

### Version Control Strategy

The project excludes generated content and development artifacts to maintain repository cleanliness:

- **Python Artifacts**: `*.pyc`, `*.pyo`, `*.pyd`, `*.pyw`, `*.pyz`, `*.pywz`
- **Generated Data**: `data/`, `*.json`, `*.jsonl`  
- **Development Areas**: `eval/`, `tests/`, `playground/`, `utils/`
- **Build Scripts**: `debug.sh`, `gen_scripts/`, `filter.sh`

This configuration ensures that only source code and documentation are version-controlled, while allowing developers to generate and experiment with data locally [.gitignore:1-19]().

### Directory Conventions

Each task implementation follows consistent directory organization:
- Task-specific scripts in `games/tasks/{task_name}/run.sh`
- Python implementations in `scripts/{task_name}.py`
- Generated data output to `data/` directory
- Base classes and interfaces in `base/` module

This structure supports both individual task development and system-wide generation campaigns while maintaining clear separation of concerns.

Sources: [.gitignore:1-19](), [games/tasks/arrow_maze/run.sh:7]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [games/tasks/arrow_maze/run.sh](games/tasks/arrow_maze/run.sh)
- [games/tasks/boolean_expressions/run.sh](games/tasks/boolean_expressions/run.sh)

</details>



This document provides a step-by-step guide for setting up and running SynLogic to generate logical reasoning data. It covers installation, basic script execution, parameter configuration, and understanding the data generation workflow.

For understanding the underlying system architecture and base classes, see [Core Architecture](#2). For detailed information about specific task implementations, see [Game Generation System](#4).

## Installation and Setup

SynLogic requires Python with several dependencies for data generation and verification. The installation process is straightforward using the provided requirements file.

```bash
git clone https://github.com/MiniMax-AI/SynLogic.git
cd SynLogic
pip install -r requirements.txt
```

The framework is designed to work immediately after installation without additional configuration. All task generators and verifiers are self-contained within the codebase.

**Sources:** [README.md:49-53]()

## Running Your First Task

The simplest way to start with SynLogic is to run one of the provided shell scripts. Each task type includes a preconfigured execution script that demonstrates typical usage patterns.

### Arrow Maze Example

```bash
# Navigate to the arrow maze task directory
cd games/tasks/arrow_maze

# Run the default configuration
bash run.sh
```

This executes the arrow maze generator with predefined parameters, creating 1000 maze puzzles with 5x5 grids and variable arrow densities.

### Boolean Expressions Example

```bash
# Navigate to the boolean expressions task directory  
cd games/tasks/boolean_expressions

# Run the parameterized generation loop
bash run.sh
```

This script generates boolean expression puzzles across multiple difficulty levels by varying expression depth and the number of multiple choice options.

**Sources:** [README.md:55-67](), [games/tasks/arrow_maze/run.sh:1-12](), [games/tasks/boolean_expressions/run.sh:1-7]()

## Script Execution Workflow

The following diagram illustrates how shell scripts interface with Python scripts and the core SynLogic framework:

**Script to Framework Execution Flow**
```mermaid
flowchart TD
    A["run.sh"] --> B["python scripts/arrow_maze.py"]
    C["run.sh"] --> D["python3 scripts/boolean_expressions.py"]
    
    B --> E["ArrowMaze class"]
    D --> F["BooleanExpressions class"]
    
    E --> G["base/game.py Game interface"]
    F --> G
    
    G --> H["Data generation loop"]
    H --> I["Verifier.verify()"]
    I --> J["JSONL output files"]
    
    K["--num_of_data"] --> B
    L["--width --height"] --> B
    M["--arrow_fill_rate_min/max"] --> B
    
    N["--min_depth --max_depth"] --> D
    O["--min_options --max_options"] --> D
    P["--num_of_data"] --> D
```

The execution follows a consistent pattern where shell scripts call Python scripts with command-line parameters, which then instantiate task-specific classes that inherit from the base `Game` interface.

**Sources:** [games/tasks/arrow_maze/run.sh:10-11](), [games/tasks/boolean_expressions/run.sh:3-4]()

## Parameter Configuration and Data Generation

Each task script accepts multiple parameters to control generation characteristics. The parameter system allows fine-tuning of difficulty, quantity, and task-specific attributes.

### Arrow Maze Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `--num_of_data` | Number of puzzles to generate | 1000 |
| `--width` | Maze grid width | 5 |
| `--height` | Maze grid height | 5 |
| `--arrow_fill_rate_min` | Minimum arrow density | 0.3 |
| `--arrow_fill_rate_max` | Maximum arrow density | 0.9 |

### Boolean Expressions Parameters

| Parameter | Description | Usage Pattern |
|-----------|-------------|---------------|
| `--num_of_data` | Puzzles per configuration | 100 |
| `--min_depth` | Minimum expression depth | Varied in loops |
| `--max_depth` | Maximum expression depth | Varied in loops |
| `--min_options` | Minimum choice options | Varied in loops |
| `--max_options` | Maximum choice options | Varied in loops |

**Data Generation Parameter Flow**
```mermaid
flowchart LR
    A["Command Line Args"] --> B["argparse.ArgumentParser"]
    B --> C["Task Constructor"]
    C --> D["Generation Loop"]
    
    D --> E["Problem Generation"]
    E --> F["Solution Computation"]
    F --> G["Verification Check"]
    G --> H["Data Object Creation"]
    H --> I["JSONL Serialization"]
    
    J["--num_of_data"] --> D
    K["--width --height"] --> E
    L["--depth parameters"] --> E
    M["Task-specific args"] --> E
```

**Sources:** [games/tasks/arrow_maze/run.sh:11](), [games/tasks/boolean_expressions/run.sh:1-6]()

## Output Structure and Verification

The data generation process creates structured output files in JSONL format. Each generated puzzle includes question text, correct answer, metadata, and verification information.

### Generated File Structure

The shell scripts create output files in task-specific directories:

```
games/tasks/arrow_maze/data/
games/tasks/boolean_expressions/data/
```

Each JSONL file contains `Data` objects serialized with the following structure:
- `question`: Human-readable problem statement
- `answer`: Correct solution
- `difficulty`: Numerical difficulty rating
- `metadata`: Task-specific additional information
- `gpt_response`: Generated solution explanation

### Verification Integration

Every generated puzzle undergoes automatic verification through task-specific `Verifier` implementations. This ensures data quality and provides the foundation for reinforcement learning applications.

**Verification and Output Workflow**
```mermaid
flowchart TD
    A["Generated Problem"] --> B["Solution Computation"]
    B --> C["Verifier.verify()"]
    C --> D{"Verification Passed?"}
    
    D -->|Yes| E["Data Object Creation"]
    D -->|No| F["Regenerate Problem"]
    F --> A
    
    E --> G["to_json() Serialization"]
    G --> H["JSONL File Append"]
    H --> I["Final Dataset"]
    
    J["ExactMatchVerifier"] --> C
    K["Task-specific Verifiers"] --> C
```

The verification system ensures that all generated data meets quality standards before inclusion in the final dataset, making the output suitable for both supervised learning and reinforcement learning applications.

**Sources:** [README.md:37-38](), [README.md:43]()

---

# Page: Project Structure and Development

# Project Structure and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)

</details>



This document provides a comprehensive guide to the SynLogic codebase organization, development workflows, and architectural patterns from a developer perspective. It covers the directory structure, key modules, development practices, and build processes that enable maintainable development across the 35+ logical reasoning tasks.

For step-by-step execution instructions and usage examples, see [Getting Started](#5.1). For detailed information about the base classes and interfaces, see [Core Architecture](#2).

## Codebase Organization

The SynLogic framework follows a modular architecture with clear separation between base functionality, task implementations, and supporting infrastructure.

### Directory Structure

```mermaid
graph TB
    subgraph "SynLogic Repository Structure"
        A["synlogic/"] --> B["base/"]
        A --> C["corpus/"]
        A --> D["games/"]
        A --> E["utils/"]
        A --> F["data/"]
        A --> G["eval/"]
        A --> H["tests/"]
        A --> I["gen_scripts/"]
        A --> J["playground/"]
        
        B --> B1["data.py"]
        B --> B2["verifier.py"]
        
        C --> C1["misc/"]
        C1 --> C2["base/corpus.py"]
        C --> C3["bbh/"]
        C --> C4["gpqa/"]
        C --> C5["arc_agi/"]
        C --> C6["zebra_puzzle/"]
        
        D --> D1["base/game.py"]
        D --> D2["arrow_maze/"]
        D --> D3["boolean_expressions/"]
        
        E --> E1["[build utilities]"]
        F --> F1["[generated datasets]"]
        G --> G1["[evaluation scripts]"]
        H --> H1["[test suites]"]
        I --> I1["[generation scripts]"]
        J --> J2["[development workspace]"]
    end
```

**Sources:** [.gitignore:1-19]()

### Core Module Hierarchy

The framework implements a three-tier architecture with base classes, abstract interfaces, and concrete implementations.

```mermaid
classDiagram
    direction TB
    
    class base_data["base/data.py::Data"] {
        +question: str
        +answer: str
        +difficulty: int
        +metadata: dict
        +to_json()
        +from_jsonl_file()
    }
    
    class base_verifier["base/verifier.py::Verifier"] {
        <<abstract>>
        +verify()
        +extract_answer()
    }
    
    class corpus_base["corpus/misc/base/corpus.py::Corpus"] {
        <<abstract>>
        +name: str
        +verifier: Verifier
        +generate()
    }
    
    class game_base["games/base/game.py::Game"] {
        <<abstract>>
        +name: str
        +verifier: Verifier
        +generate()
    }
    
    class task_implementations["Task Implementations"] {
        corpus/bbh/*
        corpus/gpqa/*
        corpus/arc_agi/*
        games/arrow_maze/*
        games/boolean_expressions/*
        [30+ more tasks]
    }
    
    base_verifier <|-- task_implementations
    corpus_base <|-- task_implementations
    game_base <|-- task_implementations
    corpus_base --> base_verifier
    game_base --> base_verifier
    corpus_base --> base_data
    game_base --> base_data
```

**Sources:** [.gitignore:1-19]()

## Development Workflow

### Build and Generation Pipeline

The project uses a script-based generation workflow that separates data creation from evaluation and testing.

```mermaid
flowchart TD
    subgraph "Development Workflow"
        A["Developer Code Changes"] --> B["gen_scripts/"]
        B --> C["Data Generation"]
        C --> D["data/ Directory"]
        D --> E["eval/ Scripts"]
        E --> F["Performance Metrics"]
        
        G["tests/ Directory"] --> H["Unit Testing"]
        H --> I["Verification Testing"]
        
        J["playground/ Directory"] --> K["Experimental Code"]
        K --> L["Prototype Development"]
        
        M["utils/ Directory"] --> N["Build Utilities"]
        N --> O["Support Functions"]
    end
    
    subgraph "Ignored Artifacts"
        P["*.json files"]
        Q["*.jsonl files"]
        R["*.pyc bytecode"]
        S["*.log files"]
    end
    
    C --> P
    C --> Q
    A --> R
    E --> S
```

**Sources:** [.gitignore:1-19]()

### File Management Strategy

The project uses comprehensive `.gitignore` patterns to separate source code from generated artifacts.

| File Type | Directory/Pattern | Purpose | Git Tracking |
|-----------|------------------|---------|--------------|
| Source Code | `base/`, `corpus/`, `games/` | Core implementation | Tracked |
| Generated Data | `data/`, `*.json`, `*.jsonl` | Output datasets | Ignored |
| Build Artifacts | `*.pyc`, `*.pyo`, `*.pyd` | Python bytecode | Ignored |
| Development Tools | `utils/`, `gen_scripts/` | Build utilities | Mixed |
| Testing | `tests/`, `eval/` | Quality assurance | Mixed |
| Workspace | `playground/` | Development scratch | Ignored |

**Sources:** [.gitignore:1-19]()

## Module Architecture Patterns

### Task Implementation Pattern

Each reasoning task follows a consistent implementation pattern across the codebase.

```mermaid
graph TB
    subgraph "Task Implementation Pattern"
        A["Task Directory"] --> B["__init__.py"]
        A --> C["verifier.py"]
        A --> D["corpus.py or game.py"]
        A --> E["prompts.py"]
        A --> F["utils.py"]
        
        B --> B1["Export Classes"]
        C --> C1["TaskSpecificVerifier"]
        C1 --> C2["inherit base/verifier.py::Verifier"]
        D --> D1["TaskCorpus or TaskGame"]
        D1 --> D2["inherit corpus/misc/base/corpus.py::Corpus"]
        D1 --> D3["inherit games/base/game.py::Game"]
        E --> E1["Template Strings"]
        F --> F1["Helper Functions"]
    end
    
    subgraph "Example: BBH Boolean Expressions"
        G["corpus/bbh/boolean_expressions/"] --> H["verifier.py::BBHBooleanExpressionsVerifier"]
        G --> I["corpus.py::BBHBooleanExpressions"]
        G --> J["prompts.py::PROMPT_TEMPLATE"]
    end
```

**Sources:** [.gitignore:8-10]()

### Verification Architecture

The verification system implements a strategy pattern with task-specific implementations.

```mermaid
graph LR
    subgraph "Verification Strategy Implementation"
        A["base/verifier.py::Verifier"] --> B["ExactMatchVerifier"]
        A --> C["RegexVerifier"]
        A --> D["FuzzyMatchVerifier"]
        A --> E["JSONComparisonVerifier"]
        
        F["Task Verifiers"] --> G["BBHBooleanExpressionsVerifier"]
        F --> H["ArcAGIVerifier"] 
        F --> I["GPQAVerifier"]
        F --> J["ZebraPuzzleVerifier"]
        
        B --> G
        C --> G
        D --> H
        E --> I
        C --> J
    end
    
    subgraph "Verification Flow"
        K["Raw Model Output"] --> L["extract_answer()"]
        L --> M["verify()"]
        M --> N["Boolean Result"]
    end
```

**Sources:** [.gitignore:1-19]()

## Development Environment

### Python Environment Management

The project follows standard Python development practices with bytecode and cache management.

```mermaid
graph TB
    subgraph "Python Environment"
        A["Python Source Files"] --> B["Compilation"]
        B --> C["*.pyc Bytecode"]
        B --> D["*.pyo Optimized"]
        B --> E["*.pyd Extensions"]
        
        F["Development Tools"] --> G["*.pyw Windows"]
        F --> H["*.pyz Archives"]
        F --> I["*.pywz Compressed"]
        
        J["Runtime Artifacts"] --> K["__pycache__/"]
        J --> L["*.log Files"]
    end
    
    subgraph "Git Ignored Artifacts"
        C --> M["Ignored"]
        D --> M
        E --> M
        G --> M
        H --> M
        I --> M
        K --> M
        L --> M
    end
```

**Sources:** [.gitignore:2-7,13]()

### Project Licensing

The project uses MIT License from MiniMax, providing broad usage permissions.

| License Aspect | Details |
|----------------|---------|
| License Type | MIT License |
| Copyright Holder | MiniMax (2025) |
| Usage Rights | Use, modify, publish, distribute, sublicense, sell |
| Requirements | Include copyright notice and license |
| Warranty | Provided "AS IS" without warranty |

**Sources:** [LICENSE:1-5]()

## Development Best Practices

### Separation of Concerns

The architecture enforces clear boundaries between different types of functionality:

- **Base Classes** (`base/`): Core interfaces and data structures
- **Task Implementations** (`corpus/`, `games/`): Specific reasoning task logic  
- **Build Tools** (`utils/`, `gen_scripts/`): Generation and utility functions
- **Artifacts** (`data/`, `eval/`): Generated outputs and evaluation results
- **Development** (`playground/`, `tests/`): Experimental and testing code

### Code Organization Principles

1. **Interface Segregation**: Abstract base classes define minimal required interfaces
2. **Dependency Inversion**: Concrete implementations depend on abstractions
3. **Single Responsibility**: Each module has a focused, well-defined purpose
4. **Open/Closed**: New tasks can be added without modifying existing code

**Sources:** [.gitignore:1-19](), [LICENSE:1-5]()