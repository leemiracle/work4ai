<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/SynLogic · page 5 Development and Usage · fetched 2026-12-14 -->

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

