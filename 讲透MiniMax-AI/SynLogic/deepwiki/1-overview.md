<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/SynLogic · page 1 Overview · fetched 2026-12-14 -->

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

