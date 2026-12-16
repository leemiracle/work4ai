<!-- source: DeepWiki mcp.deepwiki.com · repo sinaptik-ai/pandas-ai · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/mint.json](docs/mint.json)
- [docs/v3/ai-dashboards.mdx](docs/v3/ai-dashboards.mdx)
- [docs/v3/getting-started.mdx](docs/v3/getting-started.mdx)
- [docs/v3/introduction.mdx](docs/v3/introduction.mdx)
- [docs/v3/overview-nl.mdx](docs/v3/overview-nl.mdx)
- [docs/v3/permission-management.mdx](docs/v3/permission-management.mdx)
- [docs/v3/privacy-security.mdx](docs/v3/privacy-security.mdx)
- [docs/v3/semantic-layer.mdx](docs/v3/semantic-layer.mdx)
- [pandasai/llm/__init__.py](pandasai/llm/__init__.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This document provides a comprehensive overview of PandasAI, a conversational data analysis framework that enables users to interact with data using natural language. PandasAI combines a sophisticated data preparation layer with AI-powered code generation to transform natural language queries into executable Python and SQL code.

For specific implementation details about individual components, see [Core Architecture](#3), [Data Management](#4), [Natural Language Processing](#5), [Configuration and Error Handling](#6), [Security and Validation](#7), and [Extensions System](#8).

## Purpose and Capabilities

PandasAI serves as a comprehensive platform for conversational data analysis, bridging the gap between natural language questions and data insights. The system transforms user queries into executable code while maintaining security, configurability, and extensibility across multiple data sources and AI providers.

### Core Features

**Conversational Data Analysis**: Users can ask questions in natural language using the `chat()` method on DataFrames or through global functions like `pandasai.chat()`. The system generates and executes Python or SQL code to provide answers in various formats including text, charts, tables, and numbers.

**Semantic Data Layer**: A metadata-driven approach to data management that allows definition of schemas, relationships, and transformations. Users can create persistent datasets using `pandasai.create()` and load them with `pandasai.load()` for consistent analysis across sessions.

**Multi-Source Data Integration**: Support for diverse data sources including local files (CSV, Parquet, Excel), SQL databases, NoSQL databases, and external APIs like Yahoo Finance, all unified under a common interface.

**Security and Sandboxing**: Production-ready security features including Docker-based sandboxed execution, SQL query sanitization, and code validation to prevent malicious code execution.

**Extensible LLM Integration**: Support for multiple Large Language Model providers including OpenAI, Anthropic, Google VertexAI, and local models through a unified abstraction layer.

Sources: [pyproject.toml:1-59](), [README.md:1-206](), [docs/v3/introduction.mdx:1-64]()

## System Architecture Overview

The PandasAI architecture follows a layered design pattern with clear separation of concerns across four main layers:

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["pai CLI Command"]
        DataFrameAPI["DataFrame.chat()"]
        GlobalAPI["pandasai.chat()"]
        CreateLoad["pandasai.create()/load()"]
    end
    
    subgraph "Core Orchestration"
        Agent["Agent System"]
        Config["Configuration Manager"]
        Memory["Conversation Memory"]
    end
    
    subgraph "AI & Code Generation"
        LLMLayer["LLM Abstraction Layer"]
        CodeGen["Code Generator"]
        CodeExec["Code Executor"]
        Sandbox["Docker Sandbox"]
    end
    
    subgraph "Data Management"
        DataFrame["Enhanced DataFrame"]
        SemanticLayer["Semantic Layer"]
        DataLoaders["Data Loaders"]
        VirtualDF["Virtual DataFrame"]
    end
    
    CLI --> Agent
    DataFrameAPI --> Agent
    GlobalAPI --> Agent
    CreateLoad --> SemanticLayer
    
    Agent --> LLMLayer
    Agent --> CodeGen
    Agent --> CodeExec
    Agent --> Memory
    Agent --> Config
    
    CodeGen --> LLMLayer
    CodeExec --> Sandbox
    
    Agent --> DataFrame
    DataFrame --> SemanticLayer
    SemanticLayer --> DataLoaders
    DataLoaders --> VirtualDF
```

Sources: [pyproject.toml:48-49](), [docs/v3/getting-started.mdx:1-175]()

## Conversational Analysis Flow

The following diagram illustrates how natural language queries are processed through the system's core components:

```mermaid
sequenceDiagram
    participant User
    participant DataFrame
    participant Agent
    participant LLM
    participant CodeExecutor
    participant DataSource
    
    User->>DataFrame: "df.chat('Show top 5 sales by country')"
    DataFrame->>Agent: "Initialize/reuse agent"
    Agent->>Agent: "Add query to memory"
    Agent->>LLM: "Generate Python/SQL code"
    LLM-->>Agent: "Generated code"
    Agent->>Agent: "Validate & clean code"
    Agent->>CodeExecutor: "Execute code"
    CodeExecutor->>DataSource: "SQL query execution"
    DataSource-->>CodeExecutor: "Query results"
    CodeExecutor-->>Agent: "Execution results"
    Agent->>Agent: "Parse response"
    Agent-->>DataFrame: "Formatted response"
    DataFrame-->>User: "Answer (chart/data/text)"
```

This flow supports follow-up questions through conversation memory, allowing users to build upon previous queries and maintain context across multiple interactions.

Sources: [README.md:45-128](), [docs/v3/overview-nl.mdx:1-62]()

## Core Components

### Data Layer Components

| Component | Purpose | Key Classes/Functions |
|-----------|---------|----------------------|
| Enhanced DataFrame | Conversational interface for data | `DataFrame.chat()` |
| Semantic Layer | Schema and metadata management | `pandasai.create()`, `pandasai.load()` |
| Data Loaders | Multi-source data integration | Loader Factory pattern |
| Virtual DataFrame | Database connection abstraction | SQL query execution |

### AI Processing Components

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| LLM Abstraction Layer | Multi-provider AI integration | OpenAI, Anthropic, VertexAI support |
| Code Generator | Natural language to code translation | Python and SQL generation |
| Code Executor | Secure code execution | Local and sandboxed execution |
| Conversation Memory | Context preservation | Follow-up question support |

### Configuration and Security

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Configuration Manager | Global and local settings | `pandasai.config.set()` |
| Security Layer | Code validation and sanitization | SQL sanitization, import validation |
| Docker Sandbox | Isolated execution environment | Docker container isolation |
| Error Handling | Comprehensive error management | Custom exception hierarchy |

Sources: [docs/v3/semantic-layer.mdx:1-23](), [docs/v3/privacy-security.mdx:1-82]()

## Data Management Architecture

The data management system provides a unified interface across diverse data sources while maintaining performance and security:

```mermaid
graph LR
    subgraph "Data Sources"
        CSV["CSV Files"]
        Parquet["Parquet Files"] 
        SQL["SQL Databases"]
        APIs["External APIs"]
    end
    
    subgraph "Data Loaders"
        LocalLoader["LocalDataLoader"]
        SQLLoader["SQLDataLoader"]
        ViewLoader["ViewDataLoader"]
        Factory["LoaderFactory"]
    end
    
    subgraph "DataFrame Abstractions"
        DataFrame["EnhancedDataFrame"]
        VirtualDF["VirtualDataFrame"]
        SerializedDF["SerializedDataFrame"]
    end
    
    subgraph "Semantic Layer"
        SchemaDefn["schema.yaml"]
        Relations["data_relations"]
        Transforms["transformations"]
        Metadata["column_metadata"]
    end
    
    CSV --> LocalLoader
    Parquet --> LocalLoader
    SQL --> SQLLoader
    APIs --> SQLLoader
    
    SchemaDefn --> Factory
    Relations --> Factory
    Transforms --> Factory
    
    Factory --> LocalLoader
    Factory --> SQLLoader
    Factory --> ViewLoader
    
    LocalLoader --> DataFrame
    SQLLoader --> VirtualDF
    ViewLoader --> VirtualDF
    
    DataFrame --> SerializedDF
    VirtualDF --> SerializedDF
```

Sources: [docs/v3/semantic-layer.mdx:1-23](), [docs/v3/getting-started.mdx:89-168]()

## LLM Integration and Code Generation

PandasAI's AI processing pipeline transforms natural language into executable code through a sophisticated multi-stage process:

```mermaid
graph TD
    subgraph "LLM Providers"
        OpenAI["OpenAI GPT-3.5/4"]
        Anthropic["Anthropic Claude"]
        VertexAI["Google VertexAI"]
        Local["Local Models"]
    end
    
    subgraph "LLM Abstraction"
        LLMBase["LLM Base Class"]
        LLMFactory["LLM Factory"]
        PromptSystem["Prompt System"]
    end
    
    subgraph "Code Generation Pipeline"
        PromptGen["Prompt Generation"]
        CodeGen["Code Generation"]
        CodeClean["Code Cleaning"]
        Validation["SQL Sanitization"]
        Security["Security Checks"]
    end
    
    subgraph "Execution Environment"
        LocalExec["Local Execution"]
        SandboxExec["Docker Sandbox"]
        ErrorHandling["Error Handling & Retry"]
    end
    
    OpenAI --> LLMBase
    Anthropic --> LLMBase
    VertexAI --> LLMBase
    Local --> LLMBase
    
    LLMBase --> LLMFactory
    LLMFactory --> PromptSystem
    
    PromptSystem --> PromptGen
    PromptGen --> CodeGen
    CodeGen --> CodeClean
    CodeClean --> Validation
    Validation --> Security
    
    Security --> LocalExec
    Security --> SandboxExec
    
    LocalExec --> ErrorHandling
    SandboxExec --> ErrorHandling
    
    ErrorHandling --> PromptGen
```

The system supports multiple retry attempts with error correction, allowing the LLM to learn from execution failures and generate improved code on subsequent attempts.

Sources: [pandasai/llm/__init__.py:1-6](), [docs/v3/overview-nl.mdx:11-62]()

## Entry Points and APIs

PandasAI provides multiple entry points for different use cases and user preferences:

### Command Line Interface
The `pai` command provides CLI access to PandasAI functionality, configured in [pyproject.toml:48-49]().

### DataFrame API
Direct integration with pandas-style DataFrames through the `chat()` method, enabling conversational analysis on existing data structures.

### Global Functions
Top-level functions including:
- `pandasai.chat()` - Global chat interface for multiple DataFrames
- `pandasai.create()` - Create semantic datasets with schema definitions  
- `pandasai.load()` - Load previously created semantic datasets
- `pandasai.config.set()` - Configure system-wide settings

### Configuration Management
Centralized configuration through `pandasai.config.set()` supporting LLM selection, logging preferences, retry limits, and security settings.

Sources: [pyproject.toml:48-49](), [README.md:45-124](), [docs/v3/getting-started.mdx:44-77]()

## Key Differentiators

**Semantic Layer**: Unlike simple query translation tools, PandasAI provides a comprehensive data preparation layer that allows definition of schemas, relationships, and transformations that persist across sessions.

**Security-First Design**: Multiple layers of security validation from SQL sanitization to Docker sandboxing ensure safe execution in production environments.

**Multi-Provider LLM Support**: Abstraction layer enables switching between different AI providers without code changes, supporting both cloud and local models.

**Conversational Memory**: The system maintains context across multiple queries, enabling natural follow-up questions and building complex analyses iteratively.

**Production Ready**: Comprehensive error handling, logging, configuration management, and monitoring capabilities make the system suitable for enterprise deployment.

Sources: [docs/v3/privacy-security.mdx:11-82](), [docs/v3/introduction.mdx:17-44]()

---

