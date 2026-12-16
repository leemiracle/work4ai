<!-- source: DeepWiki mcp.deepwiki.com · repo sinaptik-ai/pandas-ai · page 3 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pandasai/__init__.py](pandasai/__init__.py)
- [pandasai/constants.py](pandasai/constants.py)
- [pandasai/dataframe/base.py](pandasai/dataframe/base.py)
- [pandasai/dataframe/virtual_dataframe.py](pandasai/dataframe/virtual_dataframe.py)
- [pandasai/helpers/path.py](pandasai/helpers/path.py)
- [pandasai/llm/__init__.py](pandasai/llm/__init__.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [tests/unit_tests/dataframe/test_dataframe.py](tests/unit_tests/dataframe/test_dataframe.py)
- [tests/unit_tests/test_pandasai_init.py](tests/unit_tests/test_pandasai_init.py)

</details>



This document provides an overview of PandasAI's core architectural components and how they interact to enable conversational data analysis. It covers the main system layers, data flow patterns, and integration points between subsystems.

For detailed information about specific components, see [DataFrame System](#3.1), [Agent System](#3.2), [LLM Integration](#3.3), and [Legacy Interfaces](#3.4). For data source management and schemas, see [Data Management](#4).

## System Overview

PandasAI uses a layered architecture that extends pandas DataFrames with conversational AI capabilities. The system consists of four primary layers: user interfaces, orchestration, AI processing, and data management.

### High-Level Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        DataFrame["DataFrame.chat()"]
        GlobalChat["pandasai.chat()"]
        CreateLoad["pandasai.create()/load()"]
        CLI["pai CLI Command"]
    end
    
    subgraph "Orchestration Layer"
        Agent["Agent"]
        ConfigManager["ConfigManager"]
        APIKeyManager["APIKeyManager"]
    end
    
    subgraph "AI Processing Layer"
        LLMBase["LLM (base)"]
        CodeGen["Code Generation"]
        Sandbox["Sandbox"]
    end
    
    subgraph "Data Management Layer"
        DatasetLoader["DatasetLoader"]
        SemanticLayerSchema["SemanticLayerSchema"]
        VirtualDataFrame["VirtualDataFrame"]
        DataframeSerializer["DataframeSerializer"]
    end
    
    subgraph "Storage & Sources"
        LocalFiles["Local Files (CSV/Parquet)"]
        SQLDatabases["SQL Databases"]
        FileManager["FileManager"]
    end
    
    DataFrame --> Agent
    GlobalChat --> Agent
    CreateLoad --> DatasetLoader
    CLI --> Agent
    
    Agent --> LLMBase
    Agent --> ConfigManager
    Agent --> CodeGen
    Agent --> Sandbox
    
    CodeGen --> LLMBase
    
    Agent --> DatasetLoader
    DatasetLoader --> SemanticLayerSchema
    DatasetLoader --> VirtualDataFrame
    DatasetLoader --> DataframeSerializer
    
    DatasetLoader --> LocalFiles
    DatasetLoader --> SQLDatabases
    SemanticLayerSchema --> FileManager
    
    ConfigManager --> APIKeyManager
```

Sources: [pandasai/__init__.py:1-328](), [pandasai/dataframe/base.py:1-194](), [pandasai/dataframe/virtual_dataframe.py:1-52]()

## Core Components

### DataFrame System

The `DataFrame` class extends `pandas.DataFrame` with conversational capabilities through the `chat()` method. It maintains schema metadata and manages agent instances for conversation continuity.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `DataFrame` | Enhanced pandas DataFrame | `chat()`, `follow_up()`, `serialize_dataframe()` |
| `VirtualDataFrame` | SQL-backed virtual DataFrame | `execute_sql_query()`, `head()` |
| `SemanticLayerSchema` | Data schema and metadata | Column definitions, transformations, relations |

The DataFrame system supports both physical data (loaded into memory) and virtual data (SQL connections) through a unified interface.

Sources: [pandasai/dataframe/base.py:31-194](), [pandasai/dataframe/virtual_dataframe.py:14-52]()

### Agent Orchestration

The `Agent` class serves as the central orchestrator, managing conversation flow, code generation, and execution. It maintains conversation history and coordinates between LLMs and data sources.

```mermaid
graph LR
    subgraph "Agent Responsibilities"
        ConversationMgmt["Conversation Management"]
        CodeOrchestration["Code Orchestration"]
        ExecutionControl["Execution Control"]
        ErrorHandling["Error Handling"]
    end
    
    subgraph "Agent Interactions"
        DataFrame --> Agent
        Agent --> LLMBase
        Agent --> CodeGenerator
        Agent --> Sandbox
        Agent --> Memory
    end
    
    ConversationMgmt --> Memory
    CodeOrchestration --> LLMBase
    CodeOrchestration --> CodeGenerator
    ExecutionControl --> Sandbox
```

Sources: [pandasai/__init__.py:214-251](), [pandasai/dataframe/base.py:100-125]()

### Configuration Management

Global configuration is handled through `ConfigManager` and `APIKeyManager` singletons, providing centralized settings for LLMs, file management, and security policies.

| Configuration Area | Manager | Key Settings |
|-------------------|---------|--------------|
| LLM Settings | `ConfigManager` | Model selection, API endpoints |
| Authentication | `APIKeyManager` | API keys, authentication tokens |
| File Operations | `ConfigManager` | File permissions, storage paths |
| Security | `ConfigManager` | Sandbox settings, validation rules |

Sources: [pandasai/__init__.py:209-212](), [pandasai/constants.py:1-80]()

## Data Flow Architecture

### Query Processing Flow

```mermaid
sequenceDiagram
    participant User
    participant DataFrame
    participant Agent
    participant LLM
    participant CodeGenerator
    participant Sandbox
    participant DataLoader
    
    User->>DataFrame: "df.chat('Show top 5 sales')"
    DataFrame->>Agent: "Initialize/reuse agent"
    Agent->>Agent: "Add query to conversation history"
    Agent->>LLM: "Generate code prompt"
    LLM-->>Agent: "Generated Python/SQL code"
    Agent->>CodeGenerator: "validate_and_clean_code()"
    CodeGenerator-->>Agent: "Cleaned code"
    Agent->>Sandbox: "execute_code()"
    Sandbox->>DataLoader: "Execute SQL query"
    DataLoader-->>Sandbox: "Query results"
    Sandbox-->>Agent: "Execution results"
    Agent-->>DataFrame: "Formatted response"
    DataFrame-->>User: "Answer (chart/data/text)"
```

Sources: [pandasai/dataframe/base.py:100-118](), [pandasai/__init__.py:214-231]()

### Data Source Integration

The system supports multiple data source types through a loader factory pattern:

```mermaid
graph TB
    subgraph "Data Sources"
        CSV["CSV Files"]
        Parquet["Parquet Files"] 
        MySQL["MySQL Database"]
        PostgreSQL["PostgreSQL Database"]
        SQLite["SQLite Database"]
    end
    
    subgraph "Loader Layer"
        LocalLoader["Local Data Loader"]
        SQLLoader["SQL Dataset Loader"]
        LoaderFactory["DatasetLoader.create_loader_from_schema()"]
    end
    
    subgraph "DataFrame Layer"
        DataFrame["DataFrame (physical)"]
        VirtualDataFrame["VirtualDataFrame (virtual)"]
    end
    
    CSV --> LocalLoader
    Parquet --> LocalLoader
    MySQL --> SQLLoader
    PostgreSQL --> SQLLoader
    SQLite --> SQLLoader
    
    LoaderFactory --> LocalLoader
    LoaderFactory --> SQLLoader
    
    LocalLoader --> DataFrame
    SQLLoader --> VirtualDataFrame
```

Sources: [pandasai/constants.py:23-47](), [pandasai/__init__.py:254-286]()

## Component Integration Patterns

### Global vs Instance-Level APIs

PandasAI provides both global convenience functions and instance methods:

| Pattern | Entry Point | Agent Management |
|---------|-------------|------------------|
| Global API | `pandasai.chat()` | Stored in `_current_agent` |
| Instance API | `DataFrame.chat()` | Stored in `DataFrame._agent` |
| Follow-up Queries | `pandasai.follow_up()` or `DataFrame.follow_up()` | Reuses existing agent |

The global API maintains a single agent instance for follow-up queries, while DataFrame instances maintain their own agents for conversation continuity.

Sources: [pandasai/__init__.py:206-251](), [pandasai/dataframe/base.py:100-125]()

### Dataset Management

The `create()` and `load()` functions provide dataset lifecycle management:

```mermaid
graph LR
    subgraph "Dataset Creation"
        CreateFunc["pandasai.create()"]
        ValidatePath["get_validated_dataset_path()"]
        SaveSchema["Save schema.yaml"]
        SaveData["Save data.parquet"]
    end
    
    subgraph "Dataset Loading"
        LoadFunc["pandasai.load()"]
        FindDataset["Find local/remote dataset"]
        CreateLoader["DatasetLoader.create_loader_from_path()"]
        LoadData["loader.load()"]
    end
    
    CreateFunc --> ValidatePath
    ValidatePath --> SaveSchema
    ValidatePath --> SaveData
    
    LoadFunc --> FindDataset
    FindDataset --> CreateLoader
    CreateLoader --> LoadData
```

Sources: [pandasai/__init__.py:43-203](), [pandasai/helpers/path.py:71-93]()

### Security and Validation

The architecture includes multiple security layers:

- **Input Validation**: Path validation, SQL sanitization
- **Code Generation**: Import restrictions, malicious code detection  
- **Execution Environment**: Optional Docker sandbox isolation
- **Data Access**: Schema-based column and table authorization

Sources: [pandasai/constants.py:1-80](), [pandasai/helpers/path.py:49-93]()

---

