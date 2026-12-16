# Page: Overview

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

# Page: Getting Started

# Getting Started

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

</details>



This document provides a comprehensive guide for installing, configuring, and using PandasAI for conversational data analysis. It covers the essential setup steps, core usage patterns, and security considerations needed to start analyzing data through natural language queries.

For information about the underlying system architecture, see [Core Architecture](#3). For advanced configuration and error handling, see [Configuration and Error Handling](#6).

## Installation and Requirements

PandasAI requires Python `3.8+ <3.12` and can be installed using pip or poetry.

### Basic Installation

```bash
# Using pip
pip install "pandasai>=3.0.0b2"

# Using poetry (recommended)
poetry add "pandasai>=3.0.0b2"
```

### LLM Provider Extensions

PandasAI requires a Large Language Model to function. Install the appropriate extension for your chosen provider:

```bash
# For OpenAI (via LiteLLM)
pip install pandasai-litellm

# For OpenAI (direct)
pip install pandasai-openai

# For Docker sandbox (production security)
pip install pandasai-docker
```

Sources: [README.md:21-40](), [docs/v3/getting-started.mdx:21-41]()

## Basic Configuration Setup

The core entry point for PandasAI configuration is the `pai.config.set()` method, which configures the LLM and other system settings.

```mermaid
graph TB
    UserConfig["User Configuration"] --> PaiConfig["pai.config.set()"]
    LLMProvider["LLM Provider"] --> PaiConfig
    PaiConfig --> ConfigManager["Configuration Manager"]
    ConfigManager --> Agent["Agent System"]
    Agent --> LLMLayer["LLM Abstraction Layer"]
    Agent --> CodeGen["Code Generator"]
    Agent --> Memory["Conversation Memory"]
```

### LLM Configuration

```python
import pandasai as pai
from pandasai_litellm.litellm import LiteLLM

# Initialize LLM
llm = LiteLLM(model="gpt-4.1-mini", api_key="YOUR_OPENAI_API_KEY")

# Configure PandasAI
pai.config.set({
    "llm": llm,
    "save_logs": True,
    "verbose": False,
    "max_retries": 3
})
```

### Alternative OpenAI Configuration

```python
from pandasai_openai.openai import OpenAI

llm = OpenAI("OPEN_AI_API_KEY")
pai.config.set({"llm": llm})
```

Sources: [README.md:45-66](), [docs/v3/getting-started.mdx:44-56](), [docs/v3/overview-nl.mdx:24-37]()

## Core Usage Patterns

### Single DataFrame Analysis

The primary interface for data analysis is the `DataFrame.chat()` method, which accepts natural language queries and returns various output formats.

```mermaid
sequenceDiagram
    participant User
    participant DataFrame["pai.DataFrame"]
    participant Agent
    participant LLM["LLM Provider"]
    participant CodeExecutor["Code Executor"]
    
    User->>DataFrame: "df.chat('top 5 countries by sales')"
    DataFrame->>Agent: "Initialize/reuse agent"
    Agent->>LLM: "Generate code prompt"
    LLM-->>Agent: "Python/SQL code"
    Agent->>CodeExecutor: "Execute generated code"
    CodeExecutor-->>Agent: "Execution results"
    Agent-->>DataFrame: "Formatted response"
    DataFrame-->>User: "Answer (text/chart/data)"
```

```python
# Create DataFrame from data
df = pai.DataFrame({
    "country": ["United States", "United Kingdom", "France", "Germany"],
    "revenue": [5000, 3200, 2900, 4100]
})

# Ask questions in natural language
response = df.chat('Which are the top 5 countries by sales?')
print(response)  # Output: "China, United States, Japan, Germany, Australia"

# Complex analysis
response = df.chat("What is the total sales for the top 3 countries?")
print(response)  # Output: "The total sales for the top 3 countries is 16500."
```

Sources: [README.md:55-80]()

### Multi-DataFrame Queries

The global `pai.chat()` function enables analysis across multiple DataFrames simultaneously.

```python
employees_df = pai.DataFrame({
    'EmployeeID': [1, 2, 3, 4, 5],
    'Name': ['John', 'Emma', 'Liam', 'Olivia', 'William'],
    'Department': ['HR', 'Sales', 'IT', 'Marketing', 'Finance']
})

salaries_df = pai.DataFrame({
    'EmployeeID': [1, 2, 3, 4, 5],
    'Salary': [5000, 6000, 4500, 7000, 5500]
})

# Cross-dataframe analysis
result = pai.chat("Who gets paid the most?", employees_df, salaries_df)
print(result)  # Output: "Olivia gets paid the most."
```

Sources: [README.md:94-128]()

### Data Loading and CSV Integration

PandasAI provides convenient data loading functions for common file formats.

```python
# Load data from CSV
df = pai.read_csv("data/companies.csv")

# Query loaded data
response = df.chat("What is the average revenue by region?")
```

Sources: [docs/v3/getting-started.mdx:72-77]()

## Semantic Layer and Dataset Management

### Creating Datasets with Semantic Schemas

The `pai.create()` function establishes persistent datasets with semantic metadata, enabling more sophisticated data analysis.

```mermaid
graph LR
    RawData["Raw CSV/Data"] --> CreateFunction["pai.create()"]
    SchemaDefinition["Column Schemas"] --> CreateFunction
    CreateFunction --> SemanticDataset["Semantic Dataset"]
    SemanticDataset --> LocalStorage["datasets/ folder"]
    SemanticDataset --> SchemaFile["schema.yaml"]
    SemanticDataset --> DataFile["data.parquet"]
    
    LoadFunction["pai.load()"] --> SemanticDataset
    SemanticDataset --> ChatInterface["DataFrame.chat()"]
```

### Basic Dataset Creation

```python
# Load data and create semantic dataset
df = pai.read_csv("data/companies.csv")

companies = pai.create(
    path="my-org/companies",
    df=df,
    description="Customer companies dataset"
)
```

### Explicit Schema Definition

```python
companies = pai.create(
    path="my-org/companies",
    df=df,
    description="Customer companies dataset",
    columns=[
        {
            "name": "company_name",
            "type": "string",
            "description": "The name of the company"
        },
        {
            "name": "revenue",
            "type": "float",
            "description": "The revenue of the company"
        },
        {
            "name": "region",
            "type": "string",
            "description": "The region of the company"
        }
    ]
)
```

### Loading Existing Datasets

```python
# Load previously created datasets
stocks = pai.load("organization/coca_cola_stock")
companies = pai.load("organization/companies")

# Query individual datasets
response = stocks.chat("What is the volatility of the Coca Cola stock?")

# Cross-dataset analysis
result = pai.chat("Compare revenue between Coca Cola and Apple", stocks, companies)
```

Sources: [docs/v3/getting-started.mdx:89-167]()

## Security and Sandbox Execution

### Docker Sandbox for Production

For production environments, PandasAI supports secure code execution through Docker containers using the `DockerSandbox` class.

```mermaid
graph TB
    UserQuery["Natural Language Query"] --> SecurityValidation["Input Validation"]
    SecurityValidation --> CodeGeneration["LLM Code Generation"]
    CodeGeneration --> SandboxDecision{"Production Mode?"}
    
    SandboxDecision -->|Yes| DockerSandbox["DockerSandbox.start()"]
    SandboxDecision -->|No| LocalExecution["Local Execution"]
    
    DockerSandbox --> IsolatedContainer["Isolated Docker Container"]
    IsolatedContainer --> ResourceLimits["CPU/Memory Limits"]
    IsolatedContainer --> NetworkIsolation["No Network Access"]
    IsolatedContainer --> FileSystemIsolation["Restricted File Access"]
    
    LocalExecution --> DirectCodeExecution["Direct Code Execution"]
```

### Sandbox Usage Pattern

```python
from pandasai_docker import DockerSandbox

# Initialize and start sandbox
sandbox = DockerSandbox()
sandbox.start()

# Secure execution with sandbox
result = pai.chat(
    "Who gets paid the most?", 
    employees_df, 
    salaries_df, 
    sandbox=sandbox
)

# Always stop sandbox when done
sandbox.stop()
```

### When to Use Sandbox

The sandbox environment is recommended for:
- Public-facing applications
- Production deployments
- Processing untrusted user inputs
- Multi-tenant environments
- Handling sensitive data

Sources: [README.md:130-179](), [docs/v3/privacy-security.mdx:11-81]()

## Configuration Options

### Core Configuration Parameters

The `pai.config.set()` method accepts multiple configuration options for controlling system behavior.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `llm` | LLM Instance | Required | The language model provider |
| `save_logs` | `bool` | `True` | Save execution logs to `pandasai.log` |
| `verbose` | `bool` | `False` | Print console logs during execution |
| `max_retries` | `int` | `3` | Maximum retry attempts for error correction |

### Advanced Configuration Example

```python
pai.config.set({
    "llm": llm,
    "save_logs": True,
    "verbose": True,
    "max_retries": 5
})
```

Sources: [docs/v3/overview-nl.mdx:39-62]()

## Output Formats and Response Types

PandasAI supports multiple output formats depending on the nature of the query:

- **String**: Text-based answers and explanations
- **DataFrame**: Tabular data results
- **Chart**: Visualizations and plots
- **Number**: Numerical computations

```python
# Text response
response = df.chat("Which country has the highest revenue?")
# Returns: "China"

# Visualization request
chart = df.chat("Plot histogram of countries by revenue with different colors")
# Returns: Chart object

# Numerical computation
total = df.chat("What is the total revenue?")
# Returns: Numerical value
```

Sources: [docs/v3/getting-started.mdx:79-87](), [README.md:82-92]()

## System Integration Flow

```mermaid
graph TB
    subgraph "User Interface Layer"
        DataFrameChat["DataFrame.chat()"]
        GlobalChat["pai.chat()"]
        CreateLoad["pai.create()/pai.load()"]
    end
    
    subgraph "Core System"
        ConfigManager["pai.config"]
        Agent["Agent System"]
        Memory["Conversation Memory"]
    end
    
    subgraph "Execution Layer"
        LLMProvider["LLM Provider"]
        CodeGenerator["Code Generator"]
        CodeExecutor["Code Executor"]
        SandboxEnv["Docker Sandbox (Optional)"]
    end
    
    subgraph "Data Layer"
        SemanticLayer["Semantic Layer"]
        DataLoaders["Data Loaders"]
        DataSources["CSV/Parquet/SQL"]
    end
    
    DataFrameChat --> Agent
    GlobalChat --> Agent
    CreateLoad --> SemanticLayer
    
    ConfigManager --> Agent
    Agent --> LLMProvider
    Agent --> CodeGenerator
    Agent --> Memory
    
    CodeGenerator --> CodeExecutor
    CodeExecutor --> SandboxEnv
    
    SemanticLayer --> DataLoaders
    DataLoaders --> DataSources
```

Sources: Architecture diagrams from context, [README.md:1-206]()

## Next Steps

- Learn about the [Core Architecture](#3) for deeper system understanding
- Explore [Data Management](#4) for advanced data loading and schema management
- Review [Security and Validation](#7) for production deployment considerations
- Check [Configuration Management](#6.1) for detailed configuration options
- Join the [Discord Community](https://discord.gg/KYKj9F2FRH) for support and discussion

Sources: [docs/v3/getting-started.mdx:169-175](), [docs/v3/introduction.mdx:54-64]()

---

# Page: Core Architecture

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

# Page: DataFrame System

# DataFrame System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pandasai/__init__.py](pandasai/__init__.py)
- [pandasai/constants.py](pandasai/constants.py)
- [pandasai/dataframe/base.py](pandasai/dataframe/base.py)
- [pandasai/dataframe/virtual_dataframe.py](pandasai/dataframe/virtual_dataframe.py)
- [pandasai/helpers/path.py](pandasai/helpers/path.py)
- [tests/unit_tests/dataframe/test_dataframe.py](tests/unit_tests/dataframe/test_dataframe.py)
- [tests/unit_tests/test_pandasai_init.py](tests/unit_tests/test_pandasai_init.py)

</details>



## Purpose and Scope

The DataFrame System provides the primary user-facing API for PandasAI, implementing modern DataFrame operations with natural language capabilities and semantic layer integration. This system serves as the main entry point for creating, loading, and interacting with data through conversational interfaces.

This document covers the core DataFrame API functions (`create`, `load`, `chat`, `read_csv`) and DataFrame classes (`DataFrame`, `VirtualDataFrame`). For information about the underlying Agent orchestration, see [Agent System](#3.2). For details about LLM integration and code generation, see [LLM Interface](#3.3).

## Core API Functions

The DataFrame System exposes four primary functions in the main module namespace for data operations:

### Dataset Creation and Loading

```mermaid
graph TB
    subgraph "DataFrame Creation API"
        CreateFunc["pai.create()"]
        LoadFunc["pai.load()"]
        ReadCSVFunc["pai.read_csv()"]
    end
    
    subgraph "Data Sources"
        LocalFiles["Local Files<br/>(CSV, Parquet)"]
        RemoteDatasets["Remote Datasets<br/>(PandasAI Cloud)"]
        SQLSources["SQL Sources<br/>(MySQL, PostgreSQL)"]
    end
    
    subgraph "Output Types"
        DataFrameOutput["DataFrame<br/>(Physical Data)"]
        VirtualDataFrameOutput["VirtualDataFrame<br/>(SQL-backed)"]
    end
    
    CreateFunc --> DataFrameOutput
    CreateFunc --> VirtualDataFrameOutput
    LoadFunc --> DataFrameOutput
    LoadFunc --> VirtualDataFrameOutput
    ReadCSVFunc --> DataFrameOutput
    
    CreateFunc --> LocalFiles
    CreateFunc --> SQLSources
    LoadFunc --> LocalFiles
    LoadFunc --> RemoteDatasets
    ReadCSVFunc --> LocalFiles
```

Sources: [pandasai/__init__.py:45-206](), [pandasai/__init__.py:256-307](), [pandasai/__init__.py:310-313]()

The `create()` function [pandasai/__init__.py:45-206]() supports multiple creation patterns:
- **Physical datasets**: Creates local parquet files with semantic schemas
- **SQL-backed datasets**: Creates virtual views over database tables
- **Relational views**: Creates datasets with table joins and relationships

The `load()` function [pandasai/__init__.py:256-307]() handles both local and remote dataset loading with automatic fallback to PandasAI Cloud when datasets are not found locally.

### Conversational Interface

```mermaid
graph LR
    subgraph "Chat API Functions"
        ChatFunc["pai.chat(query, *dataframes)"]
        FollowUpFunc["pai.follow_up(query)"]
    end
    
    subgraph "DataFrame Methods"
        DFChat["df.chat(prompt)"]
        DFFollowUp["df.follow_up(query)"]
    end
    
    subgraph "Agent System"
        GlobalAgent["_current_agent<br/>(Global State)"]
        InstanceAgent["df._agent<br/>(Instance State)"]
    end
    
    ChatFunc --> GlobalAgent
    FollowUpFunc --> GlobalAgent
    DFChat --> InstanceAgent
    DFFollowUp --> InstanceAgent
    
    GlobalAgent --> AgentClass["Agent([dataframes])"]
    InstanceAgent --> AgentClass
```

Sources: [pandasai/__init__.py:216-253](), [pandasai/dataframe/base.py:100-125]()

The chat interface operates through two patterns:
- **Global functions**: `pai.chat()` and `pai.follow_up()` maintain conversation state in `_current_agent`
- **Instance methods**: `df.chat()` and `df.follow_up()` maintain state per DataFrame instance

## DataFrame Classes

### Base DataFrame Class

The `DataFrame` class [pandasai/dataframe/base.py:31-284]() extends `pandas.DataFrame` with conversational capabilities and semantic layer integration:

```mermaid
graph TB
    subgraph "DataFrame Class Structure"
        PandasDF["pd.DataFrame<br/>(Base Class)"]
        PandasAIDF["pandasai.DataFrame"]
        VirtualDF["VirtualDataFrame"]
    end
    
    subgraph "Key Attributes"
        Schema["schema: SemanticLayerSchema"]
        Agent["_agent: Optional[Agent]"]
        ColumnHash["_column_hash: str"]
        TableName["_table_name: str"]
        Path["path: str"]
    end
    
    subgraph "Core Methods"
        Chat["chat(prompt, sandbox)"]
        Serialize["serialize_dataframe()"]
        Push["push()"]
        Pull["pull()"]
    end
    
    PandasDF --> PandasAIDF
    PandasAIDF --> VirtualDF
    
    PandasAIDF --> Schema
    PandasAIDF --> Agent
    PandasAIDF --> ColumnHash
    PandasAIDF --> TableName
    PandasAIDF --> Path
    
    PandasAIDF --> Chat
    PandasAIDF --> Serialize
    PandasAIDF --> Push
    PandasAIDF --> Pull
```

Sources: [pandasai/dataframe/base.py:31-84](), [pandasai/dataframe/base.py:100-150]()

Key features of the DataFrame class:
- **Metadata preservation**: Uses `_metadata` to preserve custom attributes during pandas operations
- **Schema integration**: Automatic schema generation from pandas dtypes or explicit semantic schemas
- **Column hashing**: MD5 hash of column names for consistent table naming
- **Agent lifecycle**: Lazy instantiation of Agent instances for conversational features

### VirtualDataFrame Class

The `VirtualDataFrame` class [pandasai/dataframe/virtual_dataframe.py:14-52]() provides SQL-backed data access without loading full datasets into memory:

```mermaid
graph LR
    subgraph "VirtualDataFrame Architecture"
        VirtualDF["VirtualDataFrame"]
        Loader["_loader: SQLDatasetLoader"]
        QueryBuilder["query_builder"]
    end
    
    subgraph "Data Access Pattern"
        Head["head()<br/>(Cached Sample)"]
        RowCount["rows_count<br/>(Query Count)"]
        ExecuteSQL["execute_sql_query(query)"]
    end
    
    subgraph "Backend Integration"
        SQLQuery["SQL Query Execution"]
        DatabaseConn["Database Connection"]
    end
    
    VirtualDF --> Loader
    Loader --> QueryBuilder
    
    VirtualDF --> Head
    VirtualDF --> RowCount  
    VirtualDF --> ExecuteSQL
    
    Head --> SQLQuery
    RowCount --> SQLQuery
    ExecuteSQL --> SQLQuery
    SQLQuery --> DatabaseConn
```

Sources: [pandasai/dataframe/virtual_dataframe.py:26-52]()

The VirtualDataFrame implements lazy loading patterns:
- **Head caching**: First call to `head()` caches sample data for schema inference
- **Row count queries**: Dynamic counting without loading full datasets
- **Query delegation**: SQL execution through the underlying loader's query builder

## Semantic Layer Integration

The DataFrame System integrates tightly with the semantic layer schema system:

```mermaid
graph TB
    subgraph "Schema Generation"
        AutoSchema["get_default_schema()"]
        ExplicitSchema["Explicit SemanticLayerSchema"]
        ColumnInference["Column Type Inference"]
    end
    
    subgraph "Schema Components"
        SchemaName["schema.name"]
        SchemaDesc["schema.description"]
        SchemaColumns["schema.columns[]"]
        SchemaSource["schema.source"]
        SchemaTransforms["schema.transformations[]"]
        SchemaGroupBy["schema.group_by[]"]
    end
    
    subgraph "Data Sources"
        ParquetSource["Source(type='parquet')"]
        SQLSource["Source(type='mysql|postgres')"]
        ViewSource["View with Relations"]
    end
    
    AutoSchema --> SchemaColumns
    ColumnInference --> SchemaColumns
    ExplicitSchema --> SchemaName
    ExplicitSchema --> SchemaDesc
    ExplicitSchema --> SchemaTransforms
    ExplicitSchema --> SchemaGroupBy
    
    SchemaSource --> ParquetSource
    SchemaSource --> SQLSource
    SchemaSource --> ViewSource
```

Sources: [pandasai/dataframe/base.py:265-284](), [pandasai/__init__.py:159-196]()

Schema creation supports:
- **Automatic inference**: Column types inferred from pandas dtypes using `get_column_type()` mapping
- **Manual specification**: Explicit column definitions with types, descriptions, and transformations
- **Source configuration**: Different source types (parquet, SQL databases) with appropriate metadata

## Cloud Platform Integration

The DataFrame System provides bidirectional synchronization with PandasAI Cloud:

```mermaid
graph LR
    subgraph "Local Environment"
        LocalDF["DataFrame"]
        LocalFiles["Local Dataset Files<br/>(schema.yaml, data.parquet)"]
    end
    
    subgraph "Cloud Operations"
        PushOp["df.push()"]
        PullOp["df.pull()"]
        LoadRemote["pai.load() fallback"]
    end
    
    subgraph "PandasAI Cloud"
        CloudAPI["PANDABI_API_URL"]
        DatasetEndpoint["/datasets/push<br/>/datasets/pull"]
        CloudStorage["Cloud Dataset Storage"]
    end
    
    subgraph "Authentication"
        APIKey["PANDABI_API_KEY"]
        AuthHeaders["Bearer Token Headers"]
    end
    
    LocalDF --> PushOp
    PushOp --> DatasetEndpoint
    CloudStorage --> PullOp
    PullOp --> LocalDF
    LoadRemote --> DatasetEndpoint
    
    APIKey --> AuthHeaders
    AuthHeaders --> DatasetEndpoint
    DatasetEndpoint --> CloudStorage
    
    PushOp --> LocalFiles
    LocalFiles --> PullOp
```

Sources: [pandasai/dataframe/base.py:154-245](), [pandasai/__init__.py:274-295]()

Cloud integration features:
- **Push operations**: Upload local datasets with schema and data files to cloud storage
- **Pull operations**: Download and replace local datasets with cloud versions
- **Automatic fallback**: `load()` function automatically attempts cloud download when local datasets are missing
- **Authentication**: API key-based authentication with configurable endpoints

## System Architecture Overview

```mermaid
graph TB
    subgraph "User API Layer"
        CreateAPI["pai.create()"]
        LoadAPI["pai.load()"]
        ChatAPI["pai.chat()"]
        ReadCSVAPI["pai.read_csv()"]
    end
    
    subgraph "DataFrame Instances"
        DataFrameInst["DataFrame Instance"]
        VirtualDFInst["VirtualDataFrame Instance"]
        DFMethods["df.chat()<br/>df.push()<br/>df.pull()"]
    end
    
    subgraph "Backend Systems"
        DatasetLoader["DatasetLoader.create_loader_from_*()"]
        SemanticSchema["SemanticLayerSchema"]
        AgentSystem["Agent System"]
        CloudAPI["PandasAI Cloud API"]
    end
    
    subgraph "Data Persistence"
        LocalStorage["Local Files<br/>(datasets/ directory)"]
        CloudStorage["Cloud Storage"]
        DatabaseConn["Database Connections"]
    end
    
    CreateAPI --> DataFrameInst
    CreateAPI --> VirtualDFInst
    LoadAPI --> DataFrameInst
    LoadAPI --> VirtualDFInst
    ChatAPI --> AgentSystem
    ReadCSVAPI --> DataFrameInst
    
    DataFrameInst --> DFMethods
    VirtualDFInst --> DFMethods
    DFMethods --> AgentSystem
    DFMethods --> CloudAPI
    
    CreateAPI --> DatasetLoader
    LoadAPI --> DatasetLoader
    DatasetLoader --> SemanticSchema
    
    DataFrameInst --> LocalStorage
    VirtualDFInst --> DatabaseConn
    CloudAPI --> CloudStorage
```

Sources: [pandasai/__init__.py:1-328](), [pandasai/dataframe/base.py:1-284](), [pandasai/dataframe/virtual_dataframe.py:1-52]()

The DataFrame System serves as the primary orchestration layer that:
- **Unifies data access**: Single API for local files, databases, and cloud datasets
- **Enables conversation**: Natural language interface through Agent integration
- **Manages metadata**: Semantic schemas for rich data understanding
- **Provides portability**: Push/pull operations for dataset sharing and collaboration

---

# Page: Agent System

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pandasai/agent/__init__.py](pandasai/agent/__init__.py)
- [pandasai/agent/base.py](pandasai/agent/base.py)
- [pandasai/agent/state.py](pandasai/agent/state.py)
- [pandasai/config.py](pandasai/config.py)
- [tests/unit_tests/agent/test_agent.py](tests/unit_tests/agent/test_agent.py)
- [tests/unit_tests/test_config.py](tests/unit_tests/test_config.py)

</details>



The Agent System serves as the central orchestration layer for conversational data analysis in PandasAI. It manages the complete workflow from user queries to code generation, execution, and response formatting. The system coordinates between LLM integration, memory management, code execution, and state tracking to enable multi-turn conversations with dataframes.

For LLM integration details, see [LLM Integration](#3.3). For conversation memory and training, see [Memory and Conversation Management](#5.2). For data source management, see [DataFrame System](#3.1).

## Architecture Overview

The Agent System consists of two main components: the `Agent` class that handles workflow orchestration and the `AgentState` class that manages conversation context and configuration.

### Core Components

```mermaid
graph TB
    subgraph "Agent System Core"
        Agent["Agent Class<br/>(pandasai.agent.base.Agent)"]
        AgentState["AgentState Class<br/>(pandasai.agent.state.AgentState)"]
        Memory["Memory<br/>(pandasai.helpers.memory.Memory)"]
        Logger["Logger<br/>(pandasai.helpers.logger.Logger)"]
    end
    
    subgraph "External Dependencies"
        CodeGenerator["CodeGenerator<br/>(pandasai.core.code_generation.base)"]
        CodeExecutor["CodeExecutor<br/>(pandasai.core.code_execution.code_executor)"]
        ResponseParser["ResponseParser<br/>(pandasai.core.response.parser)"]
        VectorStore["VectorStore<br/>(pandasai.vectorstores.vectorstore)"]
        Config["Config<br/>(pandasai.config.Config)"]
        DataFrame["DataFrame/VirtualDataFrame<br/>(pandasai.dataframe)"]
    end
    
    Agent --> AgentState
    AgentState --> Memory
    AgentState --> Logger
    AgentState --> Config
    AgentState --> DataFrame
    Agent --> CodeGenerator
    Agent --> CodeExecutor
    Agent --> ResponseParser
    AgentState --> VectorStore
```

**Sources:** [pandasai/agent/base.py:34-82](), [pandasai/agent/state.py:22-126]()

## Agent Class

The `Agent` class in [pandasai/agent/base.py]() serves as the main interface for conversational data analysis. It orchestrates the entire workflow from query processing to response generation.

### Key Methods and Responsibilities

| Method | Purpose | Lines |
|--------|---------|-------|
| `chat()` | Start new conversation with query | [83-94]() |
| `follow_up()` | Continue existing conversation | [96-100]() |
| `generate_code()` | Generate code using LLM | [102-112]() |
| `execute_code()` | Execute generated code | [114-124]() |
| `train()` | Train agent with query/code pairs | [207-238]() |
| `_process_query()` | Core query processing workflow | [260-284]() |

### Agent Initialization

The `Agent` constructor accepts multiple dataframes, configuration, memory size, vectorstore, and description parameters:

```mermaid
graph LR
    InitParams["Initialization Parameters"]
    Agent["Agent Instance"]
    
    subgraph "Required Parameters"
        DFs["dfs: DataFrame/VirtualDataFrame<br/>or List[DataFrame/VirtualDataFrame]"]
    end
    
    subgraph "Optional Parameters"
        Config["config: Config/dict"]
        MemorySize["memory_size: int = 10"]
        VectorStore["vectorstore: VectorStore"]
        Description["description: str"]
        Sandbox["sandbox: Sandbox"]
    end
    
    DFs --> Agent
    Config --> Agent
    MemorySize --> Agent
    VectorStore --> Agent
    Description --> Agent
    Sandbox --> Agent
    
    Agent --> StateInit["AgentState.initialize()"]
```

**Sources:** [pandasai/agent/base.py:39-82]()

## AgentState Management

The `AgentState` class manages conversation context, configuration, and intermediate values throughout the agent's lifecycle.

### State Attributes

| Attribute | Type | Purpose |
|-----------|------|---------|
| `dfs` | `List[DataFrame/VirtualDataFrame]` | Data sources for analysis |
| `config` | `Config` | Agent configuration |
| `memory` | `Memory` | Conversation history |
| `vectorstore` | `VectorStore` | Knowledge base for training |
| `logger` | `Logger` | Logging interface |
| `last_code_generated` | `str` | Last generated code |
| `last_prompt_used` | `str` | Last LLM prompt |
| `output_type` | `str` | Expected response format |

### Configuration Management

```mermaid
graph TD
    ConfigInput["Configuration Input"]
    ConfigManager["ConfigManager.get()"]
    LocalConfig["Local Config"]
    GlobalConfig["Global Config"]
    
    ConfigInput --> IsNone{"config is None?"}
    IsNone -->|Yes| ConfigManager
    IsNone -->|No| IsDict{"config is dict?"}
    IsDict -->|Yes| LocalConfig["Config(**config)"]
    IsDict -->|No| DirectConfig["Use config directly"]
    
    ConfigManager --> GlobalConfig
    LocalConfig --> FinalConfig["Final Config"]
    DirectConfig --> FinalConfig
    GlobalConfig --> FinalConfig
```

**Sources:** [pandasai/agent/state.py:71-83](), [pandasai/agent/state.py:109-126]()

## Conversation Workflow

The agent implements a complete conversational workflow with error handling and retry logic.

### Query Processing Sequence

```mermaid
sequenceDiagram
    participant User
    participant Agent
    participant AgentState
    participant CodeGenerator
    participant CodeExecutor
    participant ResponseParser
    participant Memory
    
    User->>Agent: "chat('Show top 5 countries by GDP')"
    Agent->>Agent: "start_new_conversation()"
    Agent->>Memory: "clear()"
    Agent->>Agent: "_process_query(query, output_type)"
    Agent->>AgentState: "assign_prompt_id()"
    Agent->>Agent: "generate_code_with_retries(query)"
    Agent->>Memory: "add(query, is_user=True)"
    Agent->>CodeGenerator: "generate_code(prompt)"
    CodeGenerator-->>Agent: "generated_code"
    Agent->>Agent: "execute_with_retries(code)"
    Agent->>CodeExecutor: "execute_and_return_result(code)"
    CodeExecutor-->>Agent: "execution_result"
    Agent->>ResponseParser: "parse(result, code)"
    ResponseParser-->>Agent: "formatted_response"
    Agent-->>User: "final_response"
    
    Note over User,Memory: Follow-up queries use<br/>follow_up() instead of chat()
```

**Sources:** [pandasai/agent/base.py:83-100](), [pandasai/agent/base.py:260-284]()

### Error Handling and Retries

The agent implements sophisticated retry logic for both code generation and execution:

```mermaid
graph TD
    StartExecution["Execute Code"]
    ExecutionSuccess["Execution Success"]
    ExecutionError["Execution Error"]
    CheckRetries{"Attempts <= max_retries?"}
    RegenerateCode["_regenerate_code_after_error()"]
    MaxRetriesReached["Max Retries Reached"]
    
    StartExecution --> ExecutionResult{"Success?"}
    ExecutionResult -->|Yes| ExecutionSuccess
    ExecutionResult -->|No| ExecutionError
    ExecutionError --> CheckRetries
    CheckRetries -->|Yes| RegenerateCode
    CheckRetries -->|No| MaxRetriesReached
    RegenerateCode --> StartExecution
```

**Sources:** [pandasai/agent/base.py:160-184](), [pandasai/agent/base.py:186-205](), [pandasai/agent/base.py:285-297]()

## Code Generation and Execution

### Code Generation Pipeline

The agent uses the `CodeGenerator` to create SQL or Python code based on user queries:

| Component | Responsibility | Code Reference |
|-----------|----------------|----------------|
| `generate_code()` | Get LLM-generated code | [102-112]() |
| `get_chat_prompt_for_sql()` | Create SQL-focused prompt | [108]() |
| `_code_generator.generate_code()` | LLM code generation | [110]() |

### SQL Query Execution

The agent can execute SQL queries on registered dataframes through the `_execute_sql_query()` method:

```mermaid
graph LR
    SQLQuery["SQL Query"]
    CheckDataFrames{"DataFrames available?"}
    DuckDBManager["DuckDBConnectionManager"]
    QueryBuilder["DataFrame.query_builder"]
    TableMapping["Table Mapping"]
    SQLParser["SQLParser.replace_table_and_column_names()"]
    FinalQuery["Final Query"]
    ExecuteQuery["Execute Query"]
    
    SQLQuery --> CheckDataFrames
    CheckDataFrames -->|No| Error["ValueError: No DataFrames available"]
    CheckDataFrames -->|Yes| AnalyzeDataFrames["Analyze DataFrame Types"]
    AnalyzeDataFrames --> QueryBuilder
    AnalyzeDataFrames --> DuckDBManager
    QueryBuilder --> TableMapping
    TableMapping --> SQLParser
    DuckDBManager --> SQLParser
    SQLParser --> FinalQuery
    FinalQuery --> ExecuteQuery
```

**Sources:** [pandasai/agent/base.py:126-158]()

## Memory and Training

### Conversation Memory

The agent maintains conversation context through the `Memory` class stored in `AgentState`:

| Method | Purpose | Usage |
|--------|---------|-------|
| `add_message()` | Add message to memory | Manual message addition |
| `clear_memory()` | Clear conversation history | Start new conversation |
| `start_new_conversation()` | Reset conversation state | New chat session |

### Training Capabilities

The agent supports training through the `train()` method which accepts queries, codes, and documentation:

```mermaid
graph TD
    TrainInput["Training Input"]
    CheckVectorStore{"VectorStore exists?"}
    ValidateInputs{"Validate query/code pairs"}
    AddDocs["vectorstore.add_docs(docs)"]
    AddQA["vectorstore.add_question_answer(queries, codes)"]
    TrainingComplete["Training Complete"]
    
    TrainInput --> CheckVectorStore
    CheckVectorStore -->|No| VectorStoreError["MissingVectorStoreError"]
    CheckVectorStore -->|Yes| ValidateInputs
    ValidateInputs -->|Invalid| ValidationError["ValueError"]
    ValidateInputs -->|Valid| HasDocs{"docs provided?"}
    HasDocs -->|Yes| AddDocs
    HasDocs -->|No| HasQA{"queries/codes provided?"}
    AddDocs --> HasQA
    HasQA -->|Yes| AddQA
    HasQA -->|No| TrainingComplete
    AddQA --> TrainingComplete
```

**Sources:** [pandasai/agent/base.py:207-238](), [pandasai/agent/base.py:240-258]()

## Properties and State Access

The agent provides read-only access to execution state through properties:

| Property | Returns | Source |
|----------|---------|--------|
| `last_generated_code` | Last generated code string | [307-308]() |
| `last_code_executed` | Last executed code string | [311-312]() |
| `last_prompt_used` | Last LLM prompt used | [315-316]() |

**Sources:** [pandasai/agent/base.py:306-317]()

---

# Page: LLM Integration

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pandasai/llm/base.py](pandasai/llm/base.py)
- [pandasai/llm/fake.py](pandasai/llm/fake.py)

</details>



The LLM Integration system provides an abstraction layer for Large Language Model providers and manages the code generation pipeline that converts natural language queries into executable Python code. This system enables PandasAI to work with multiple LLM providers while maintaining a consistent interface for prompt processing, code generation, and response extraction.

For information about the Agent system that orchestrates LLM calls, see [Agent System](#3.2). For details about code execution and validation, see [Code Generation and Validation](#5.1).

## LLM Abstraction Architecture

The LLM integration follows a provider-agnostic design where all LLM implementations inherit from a common base class and implement standardized methods for prompt processing and code generation.

```mermaid
graph TB
    subgraph "LLM Base Layer"
        LLMBase["LLM (base.py)"]
        BasePrompt["BasePrompt"]
        AgentState["AgentState"]
    end
    
    subgraph "LLM Implementations"
        OpenAILLM["OpenAI LLM"]
        AnthropicLLM["Anthropic LLM"] 
        VertexAILLM["VertexAI LLM"]
        FakeLLM["FakeLLM (fake.py)"]
        CustomLLM["Custom LLM"]
    end
    
    subgraph "Core Methods"
        CallMethod["call()"]
        GenerateCode["generate_code()"]
        ExtractCode["_extract_code()"]
        PolishCode["_polish_code()"]
    end
    
    subgraph "Memory Integration"
        Memory["Memory"]
        SystemPrompt["get_system_prompt()"]
        Messages["get_messages()"]
    end
    
    LLMBase --> OpenAILLM
    LLMBase --> AnthropicLLM
    LLMBase --> VertexAILLM
    LLMBase --> FakeLLM
    LLMBase --> CustomLLM
    
    BasePrompt --> CallMethod
    AgentState --> CallMethod
    CallMethod --> GenerateCode
    GenerateCode --> ExtractCode
    ExtractCode --> PolishCode
    
    Memory --> SystemPrompt
    Memory --> Messages
    SystemPrompt --> CallMethod
    Messages --> CallMethod
```

Sources: [pandasai/llm/base.py:22-175](), [pandasai/llm/fake.py:11-34]()

## Base LLM Class Structure

The `LLM` base class defines the interface that all LLM providers must implement. It provides common functionality for code extraction, prompt processing, and conversation memory integration.

### Core Properties and Methods

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `call()` | Abstract method to execute LLM with prompt | `str` |
| `generate_code()` | Generate Python code from instruction | `str` |
| `type` | Property identifying LLM provider type | `str` |
| `_extract_code()` | Extract code from LLM response | `str` |
| `_polish_code()` | Clean and format generated code | `str` |

### Key Implementation Details

The base class provides several utility methods for processing LLM responses:

- **Code Extraction**: The `_extract_code()` method [pandasai/llm/base.py:94-121]() handles parsing LLM responses to isolate Python code blocks, supporting both markdown code blocks and raw code responses.

- **Code Polishing**: The `_polish_code()` method [pandasai/llm/base.py:60-78]() removes markdown artifacts, language identifiers, and formatting inconsistencies from generated code.

- **Validation**: The `_is_python_code()` method [pandasai/llm/base.py:79-93]() uses AST parsing to validate that extracted code is syntactically correct Python.

Sources: [pandasai/llm/base.py:22-175]()

## Code Generation Pipeline

The LLM integration follows a structured pipeline from natural language input to executable Python code, with multiple validation and cleaning steps.

```mermaid
sequenceDiagram
    participant Agent
    participant LLM as "LLM Instance"
    participant BasePrompt
    participant Memory
    participant CodeExtractor as "_extract_code()"
    participant CodePolisher as "_polish_code()"
    participant ASTValidator as "_is_python_code()"
    
    Agent->>BasePrompt: "Create instruction prompt"
    Agent->>Memory: "Get conversation history"
    Agent->>LLM: "generate_code(instruction, context)"
    
    LLM->>Memory: "get_system_prompt()"
    Memory-->>LLM: "System prompt with context"
    
    LLM->>LLM: "call(instruction, context)"
    Note over LLM: "LLM provider-specific implementation"
    LLM-->>LLM: "Raw LLM response"
    
    LLM->>CodeExtractor: "_extract_code(response)"
    CodeExtractor->>CodePolisher: "_polish_code(code)"
    CodePolisher-->>CodeExtractor: "Cleaned code"
    
    CodeExtractor->>ASTValidator: "_is_python_code(code)"
    ASTValidator-->>CodeExtractor: "Validation result"
    
    alt Valid Python Code
        CodeExtractor-->>LLM: "Extracted code"
        LLM-->>Agent: "Generated Python code"
    else Invalid Code
        CodeExtractor->>CodeExtractor: "raise NoCodeFoundError"
        CodeExtractor-->>Agent: "Error: No valid code found"
    end
```

Sources: [pandasai/llm/base.py:161-175](), [pandasai/llm/base.py:94-121](), [pandasai/llm/base.py:60-78]()

## Memory and Context Integration

The LLM system integrates with PandasAI's conversation memory to maintain context across multiple interactions and generate appropriate system prompts.

### System Prompt Generation

The `get_system_prompt()` method [pandasai/llm/base.py:131-137]() creates contextual system prompts using the `GenerateSystemMessagePrompt` class, which includes:

- Agent configuration and capabilities
- Previous conversation history from memory
- Data schema and context information

### Message Formatting

The `get_messages()` method [pandasai/llm/base.py:138-145]() retrieves formatted conversation history from memory, allowing LLMs that support chat-based interfaces to maintain conversational context.

For LLMs that don't support structured messages, the `prepend_system_prompt()` method [pandasai/llm/base.py:122-130]() combines system prompts with user prompts into a single string.

Sources: [pandasai/llm/base.py:122-145]()

## Testing and Development Support

The LLM integration includes testing utilities to support development and debugging without requiring actual LLM API calls.

### FakeLLM Implementation

The `FakeLLM` class [pandasai/llm/fake.py:11-34]() provides a mock implementation for testing:

```python
# Default mock response
_output: str = """result = { 'type': 'string', 'value': "Hello World" }"""
```

The `FakeLLM` tracks method calls and stores the last prompt for testing verification:

- `called` property indicates if the LLM was invoked
- `last_prompt` stores the last instruction prompt for assertion testing

Sources: [pandasai/llm/fake.py:11-34]()

## Error Handling and Validation

The LLM integration implements comprehensive error handling for common failure scenarios:

### Exception Types

- **`APIKeyNotFoundError`**: Raised when LLM type property is not implemented [pandasai/llm/base.py:58]()
- **`MethodNotImplementedError`**: Raised when required abstract methods are not implemented [pandasai/llm/base.py:159]()
- **`NoCodeFoundError`**: Raised when no valid Python code can be extracted from LLM response [pandasai/llm/base.py:118]()

### Code Validation Pipeline

The system validates generated code through multiple stages:

1. **Syntax Validation**: AST parsing to ensure valid Python syntax
2. **Code Extraction**: Pattern matching to isolate code blocks from markdown
3. **Code Polishing**: Removal of formatting artifacts and language identifiers

Sources: [pandasai/llm/base.py:12-16](), [pandasai/llm/base.py:94-121]()

---

# Page: Legacy Interfaces

# Legacy Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pandasai/smart_dataframe/__init__.py](pandasai/smart_dataframe/__init__.py)
- [pandasai/smart_datalake/__init__.py](pandasai/smart_datalake/__init__.py)

</details>



This document covers the deprecated `SmartDataframe` and `SmartDatalake` classes that provided the original conversational data analysis interfaces in PandasAI. These classes are being phased out in favor of the modern `DataFrame.chat()` interface documented in [DataFrame System](#3.1).

For information about the current agent-based architecture that replaced these interfaces, see [Agent System](#3.2). For details on the underlying data management that both legacy and current systems use, see [Data Management](#4).

## Overview

The legacy interface system consists of two main wrapper classes that provided early conversational capabilities:

| Class | Purpose | Current Status | Replacement |
|-------|---------|----------------|-------------|
| `SmartDataframe` | Single dataframe conversational interface | Deprecated | `DataFrame.chat()` |
| `SmartDatalake` | Multiple dataframe conversational interface | Deprecated | `Agent` with multiple dataframes |

Both classes internally delegate to the modern `Agent` system but maintain backward compatibility through wrapper interfaces.

## Legacy Architecture Overview

```mermaid
graph TB
    subgraph "Legacy Interface Layer"
        SmartDataframe["SmartDataframe"]
        SmartDatalake["SmartDatalake"]
    end
    
    subgraph "Modern Core System"
        Agent["Agent"]
        DataFrame["DataFrame"]
        Config["Config"]
    end
    
    subgraph "User Input"
        PDDataFrame["pd.DataFrame"]
        PDDataFrameList["List[pd.DataFrame]"]
    end
    
    PDDataFrame --> SmartDataframe
    PDDataFrameList --> SmartDatalake
    
    SmartDataframe --> DataFrame
    SmartDataframe --> Agent
    SmartDatalake --> DataFrame
    SmartDatalake --> Agent
    
    Agent --> Config
    DataFrame --> Config
    
    SmartDataframe -.->|"Deprecation Warning"| Agent
    SmartDatalake -.->|"Deprecation Warning"| Agent
```

Sources: [pandasai/smart_dataframe/__init__.py:1-211](), [pandasai/smart_datalake/__init__.py:1-165]()

## SmartDataframe Class

The `SmartDataframe` class wraps a single pandas DataFrame to provide conversational analysis capabilities. It serves as a compatibility layer over the modern `Agent` and `DataFrame` systems.

### Class Structure and Initialization

```mermaid
graph LR
    subgraph "SmartDataframe Initialization"
        Init["__init__()"]
        LoadDF["load_df()"]
        CreateAgent["Agent([dataframe])"]
    end
    
    subgraph "Input Parameters"
        PDDataFrame["pd.DataFrame"]
        Name["name: str"]
        Description["description: str"]
        CustomHead["custom_head: pd.DataFrame"]
        ConfigParam["config: Config"]
    end
    
    subgraph "Internal State"
        OriginalImport["_original_import"]
        DataFrame["dataframe: DataFrame"]
        Agent["_agent: Agent"]
        TableName["_table_name"]
        TableDescription["_table_description"]
        CustomHeadCSV["_custom_head: str"]
    end
    
    PDDataFrame --> Init
    Name --> Init
    Description --> Init
    CustomHead --> Init
    ConfigParam --> Init
    
    Init --> LoadDF
    LoadDF --> DataFrame
    Init --> CreateAgent
    CreateAgent --> Agent
    
    Init --> OriginalImport
    Init --> TableName
    Init --> TableDescription
    Init --> CustomHeadCSV
```

Sources: [pandasai/smart_dataframe/__init__.py:22-49](), [pandasai/smart_dataframe/__init__.py:50-59]()

### Core Methods and Properties

The `SmartDataframe` class provides these key interfaces:

| Method/Property | Purpose | Delegation Target |
|----------------|---------|-------------------|
| `chat(query, output_type)` | Execute conversational queries | `_agent.chat()` |
| `head_df` | Get DataFrame head as DataFrame | `dataframe.get_head()` |
| `head_csv` | Get DataFrame head as CSV string | `dataframe.get_head().to_csv()` |
| `last_prompt` | Access last executed prompt | `_agent.last_prompt` |
| `last_code_generated` | Access generated code | `_agent.last_code_generated` |
| `last_code_executed` | Access executed code | `_agent.last_code_executed` |
| `logger` | Access logging system | `_agent.logger` |

### Deprecation Implementation

The class emits a deprecation warning during initialization:

```mermaid
graph TD
    Init["SmartDataframe.__init__()"]
    Warning["warnings.warn()"]
    DepMessage["'SmartDataframe will soon be deprecated. Please use df.chat() instead.'"]
    StackLevel["stacklevel=2"]
    
    Init --> Warning
    Warning --> DepMessage
    Warning --> StackLevel
```

Sources: [pandasai/smart_dataframe/__init__.py:30-40]()

## SmartDatalake Class

The `SmartDatalake` class provides conversational capabilities for multiple DataFrames simultaneously. It creates an `Agent` instance that can query across all provided dataframes.

### Multi-DataFrame Processing

```mermaid
graph TB
    subgraph "SmartDatalake Initialization"
        Init["__init__(dfs, config)"]
        LoadDFs["load_dfs()"]
        CreateAgent["Agent(dfs, config)"]
    end
    
    subgraph "DataFrame Processing"
        InputList["List[pd.DataFrame]"]
        ValidationLoop["for df in dfs"]
        TypeCheck["isinstance(df, pd.DataFrame)"]
        WrapDataFrame["DataFrame(df)"]
        ValueError["ValueError()"]
    end
    
    subgraph "Agent Setup"
        AgentInstance["_agent: Agent"]
        MultiDFContext["context with multiple DataFrames"]
    end
    
    InputList --> Init
    Init --> LoadDFs
    LoadDFs --> ValidationLoop
    ValidationLoop --> TypeCheck
    TypeCheck -->|Yes| WrapDataFrame
    TypeCheck -->|No| ValueError
    WrapDataFrame --> CreateAgent
    CreateAgent --> AgentInstance
    AgentInstance --> MultiDFContext
```

Sources: [pandasai/smart_datalake/__init__.py:14-42]()

### Delegation Pattern

Both legacy classes follow a consistent delegation pattern to the modern `Agent` system:

| Legacy Method | Agent Delegation | Purpose |
|---------------|------------------|---------|
| `chat()` | `_agent.chat()` | Execute queries |
| `clear_memory()` | `_agent.clear_memory()` | Reset conversation |
| `last_prompt_id` | `_agent.last_prompt_id` | Get prompt identifier |
| `config` | `_agent.context.config` | Access configuration |
| `memory` | `_agent.context.memory` | Access conversation memory |
| `dfs` | `_agent.context.dfs` | Access wrapped dataframes |

Sources: [pandasai/smart_datalake/__init__.py:44-165]()

## Migration Guide

### From SmartDataframe to DataFrame.chat()

**Legacy Approach:**
```python
# Deprecated
from pandasai import SmartDataframe
smart_df = SmartDataframe(df, config=config)
result = smart_df.chat("What is the average sales?")
```

**Modern Approach:**
```python
# Current recommended usage
from pandasai import DataFrame
df = DataFrame(df, config=config)
result = df.chat("What is the average sales?")
```

### From SmartDatalake to Agent

**Legacy Approach:**
```python
# Deprecated  
from pandasai import SmartDatalake
lake = SmartDatalake([df1, df2], config=config)
result = lake.chat("Compare sales between datasets")
```

**Modern Approach:**
```python
# Current recommended usage
from pandasai import Agent
agent = Agent([df1, df2], config=config)
result = agent.chat("Compare sales between datasets")
```

### Migration Compatibility

```mermaid
graph LR
    subgraph "Legacy Code"
        SmartDataframeCall["SmartDataframe(df)"]
        SmartDatalakeCall["SmartDatalake([df1, df2])"]
    end
    
    subgraph "Internal Translation"
        CreateDataFrame["DataFrame(df)"]
        CreateAgent["Agent([DataFrame])"]
        DeprecationWarning["warnings.warn()"]
    end
    
    subgraph "Modern Equivalent"
        DirectDataFrame["DataFrame(df).chat()"]
        DirectAgent["Agent([df1, df2]).chat()"]
    end
    
    SmartDataframeCall --> CreateDataFrame
    SmartDataframeCall --> CreateAgent
    SmartDataframeCall --> DeprecationWarning
    SmartDatalakeCall --> CreateDataFrame
    SmartDatalakeCall --> CreateAgent
    SmartDatalakeCall --> DeprecationWarning
    
    CreateDataFrame -.->|"Same functionality"| DirectDataFrame
    CreateAgent -.->|"Same functionality"| DirectAgent
```

Sources: [pandasai/smart_dataframe/__init__.py:196-211](), [pandasai/smart_datalake/__init__.py:13-31]()

## Property Access Patterns

Both legacy classes expose agent properties through a consistent pattern:

```mermaid
graph TD
    subgraph "SmartDataframe Properties"
        SD_Config["config"]
        SD_Verbose["verbose"]
        SD_SaveLogs["save_logs"]
        SD_SaveCharts["save_charts"]
        SD_Memory["N/A"]
    end
    
    subgraph "SmartDatalake Properties"
        SDL_Config["config"]
        SDL_Verbose["verbose"]
        SDL_SaveLogs["save_logs"]
        SDL_SaveCharts["save_charts"]
        SDL_Memory["memory"]
    end
    
    subgraph "Agent Context"
        AgentConfig["_agent.context.config"]
        AgentMemory["_agent.context.memory"]
        AgentLogger["_agent.logger"]
    end
    
    SD_Config --> AgentConfig
    SD_Verbose --> AgentConfig
    SD_SaveLogs --> AgentConfig
    SD_SaveCharts --> AgentConfig
    
    SDL_Config --> AgentConfig
    SDL_Verbose --> AgentConfig
    SDL_SaveLogs --> AgentConfig
    SDL_SaveCharts --> AgentConfig
    SDL_Memory --> AgentMemory
```

Sources: [pandasai/smart_dataframe/__init__.py:128-163](), [pandasai/smart_datalake/__init__.py:97-165]()

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pandasai/data_loader/loader.py](pandasai/data_loader/loader.py)
- [pandasai/data_loader/local_loader.py](pandasai/data_loader/local_loader.py)
- [pandasai/data_loader/semantic_layer_schema.py](pandasai/data_loader/semantic_layer_schema.py)
- [pandasai/query_builders/base_query_builder.py](pandasai/query_builders/base_query_builder.py)
- [pandasai/query_builders/local_query_builder.py](pandasai/query_builders/local_query_builder.py)
- [pandasai/query_builders/view_query_builder.py](pandasai/query_builders/view_query_builder.py)
- [tests/unit_tests/conftest.py](tests/unit_tests/conftest.py)
- [tests/unit_tests/data_loader/test_loader.py](tests/unit_tests/data_loader/test_loader.py)
- [tests/unit_tests/dataframe/test_semantic_layer_schema.py](tests/unit_tests/dataframe/test_semantic_layer_schema.py)
- [tests/unit_tests/query_builders/test_group_by.py](tests/unit_tests/query_builders/test_group_by.py)
- [tests/unit_tests/query_builders/test_query_builder.py](tests/unit_tests/query_builders/test_query_builder.py)
- [tests/unit_tests/query_builders/test_view_query_builder.py](tests/unit_tests/query_builders/test_view_query_builder.py)

</details>



This document covers PandasAI's data management system, which provides schema-driven data loading, transformation, and query generation capabilities. The system supports multiple data sources including local files, SQL databases, and virtual views through a unified semantic layer approach.

For natural language processing and AI-driven code generation, see [Natural Language Processing](#5). For security aspects of data access and query validation, see [Security and Validation](#7).

## System Overview

PandasAI's data management system operates through a three-tier architecture: semantic schemas define data structure and metadata, loaders handle data source connectivity, and query builders generate optimized SQL for different backends.

```mermaid
graph TB
    subgraph "Schema Definition Layer"
        SemanticLayerSchema["SemanticLayerSchema"]
        Column["Column"]
        Source["Source"]
        Transformation["Transformation"]
        Relation["Relation"]
    end
    
    subgraph "Data Loader Layer"
        DatasetLoader["DatasetLoader (ABC)"]
        LocalDatasetLoader["LocalDatasetLoader"]
        SQLDatasetLoader["SQLDatasetLoader"]
        ViewDatasetLoader["ViewDatasetLoader"]
    end
    
    subgraph "Query Builder Layer"
        BaseQueryBuilder["BaseQueryBuilder"]
        LocalQueryBuilder["LocalQueryBuilder"]
        SqlQueryBuilder["SqlQueryBuilder"]
        ViewQueryBuilder["ViewQueryBuilder"]
    end
    
    subgraph "Data Sources"
        CSV["CSV Files"]
        Parquet["Parquet Files"]
        MySQL["MySQL Database"]
        PostgreSQL["PostgreSQL Database"]
        Views["Virtual Views"]
    end
    
    SemanticLayerSchema --> DatasetLoader
    Column --> BaseQueryBuilder
    Source --> DatasetLoader
    Transformation --> BaseQueryBuilder
    Relation --> ViewQueryBuilder
    
    DatasetLoader --> LocalDatasetLoader
    DatasetLoader --> SQLDatasetLoader
    DatasetLoader --> ViewDatasetLoader
    
    LocalDatasetLoader --> LocalQueryBuilder
    SQLDatasetLoader --> SqlQueryBuilder
    ViewDatasetLoader --> ViewQueryBuilder
    
    BaseQueryBuilder --> LocalQueryBuilder
    BaseQueryBuilder --> SqlQueryBuilder
    BaseQueryBuilder --> ViewQueryBuilder
    
    LocalDatasetLoader --> CSV
    LocalDatasetLoader --> Parquet
    SQLDatasetLoader --> MySQL
    SQLDatasetLoader --> PostgreSQL
    ViewDatasetLoader --> Views
```

Sources: [pandasai/data_loader/semantic_layer_schema.py:270-401](), [pandasai/data_loader/loader.py:22-93](), [pandasai/query_builders/base_query_builder.py:12-109]()

## Data Source Types and Integration

The system categorizes data sources into local and remote types, each handled by specialized loaders with appropriate connection management and security validation.

### Supported Data Sources

| Source Type | Loader Class | Query Builder | File Extensions |
|-------------|--------------|---------------|-----------------|
| CSV | `LocalDatasetLoader` | `LocalQueryBuilder` | .csv |
| Parquet | `LocalDatasetLoader` | `LocalQueryBuilder` | .parquet |
| MySQL | `SQLDatasetLoader` | `SqlQueryBuilder` | N/A |
| PostgreSQL | `SQLDatasetLoader` | `SqlQueryBuilder` | N/A |
| Virtual Views | `ViewDatasetLoader` | `ViewQueryBuilder` | N/A |

The loader factory pattern automatically selects the appropriate loader based on schema configuration:

```mermaid
graph TD
    schema_source["schema.source.type"]
    schema_view["schema.view"]
    
    factory["DatasetLoader.create_loader_from_schema()"]
    
    local_check{{"type in LOCAL_SOURCE_TYPES"}}
    view_check{{"schema.view exists"}}
    
    LocalDatasetLoader["LocalDatasetLoader"]
    ViewDatasetLoader["ViewDatasetLoader"]
    SQLDatasetLoader["SQLDatasetLoader"]
    
    schema_source --> factory
    schema_view --> factory
    factory --> local_check
    factory --> view_check
    
    local_check -->|"True"| LocalDatasetLoader
    view_check -->|"True"| ViewDatasetLoader
    local_check -->|"False"| SQLDatasetLoader
    view_check -->|"False"| SQLDatasetLoader
```

Sources: [pandasai/data_loader/loader.py:38-61](), [pandasai/constants.py:15-17](), [pandasai/data_loader/semantic_layer_schema.py:198-255]()

## Schema-Driven Data Management

The `SemanticLayerSchema` class serves as the central configuration object that defines data structure, transformations, relationships, and query parameters for each dataset.

### Core Schema Components

```mermaid
graph LR
    subgraph "SemanticLayerSchema Components"
        name["name: str"]
        source["source: Source"]
        columns["columns: List[Column]"]
        relations["relations: List[Relation]"]
        transformations["transformations: List[Transformation]"]
        group_by["group_by: List[str]"]
        order_by["order_by: List[str]"]
        limit["limit: int"]
    end
    
    subgraph "Column Definition"
        col_name["name: str"]
        col_type["type: str"]
        col_desc["description: str"]
        col_expr["expression: str"]
        col_alias["alias: str"]
    end
    
    subgraph "Source Configuration"
        src_type["type: str"]
        src_path["path: str"]
        src_connection["connection: SQLConnectionConfig"]
        src_table["table: str"]
    end
    
    columns --> col_name
    columns --> col_type
    columns --> col_desc
    columns --> col_expr
    columns --> col_alias
    
    source --> src_type
    source --> src_path
    source --> src_connection
    source --> src_table
```

Sources: [pandasai/data_loader/semantic_layer_schema.py:270-302](), [pandasai/data_loader/semantic_layer_schema.py:46-74](), [pandasai/data_loader/semantic_layer_schema.py:198-255]()

### Schema Validation and Constraints

The schema system enforces several validation rules to ensure data integrity and query correctness:

- **Column uniqueness**: Duplicate column names are rejected
- **View constraints**: Views require properly formatted column names (`table.column`) and complete relationship definitions
- **Group-by validation**: Non-aggregated columns must be included in `group_by` when aggregations are present
- **Source compatibility**: View sources must be compatible for joining

Sources: [pandasai/data_loader/semantic_layer_schema.py:303-394](), [pandasai/data_loader/semantic_layer_schema.py:316-331]()

## Query Generation Pipeline

The query builder system generates optimized SQL queries based on semantic schemas, with different implementations for local files, remote databases, and virtual views.

```mermaid
graph TD
    subgraph "Query Generation Flow"
        schema_input["SemanticLayerSchema"]
        query_builder["BaseQueryBuilder._get_columns()"]
        transformation_mgr["SQLTransformationManager"]
        column_processing["Column Expression Processing"]
        sql_generation["SQL Query Generation"]
        security_validation["Security Validation"]
    end
    
    subgraph "Query Builder Types"
        LocalQueryBuilder["LocalQueryBuilder<br/>READ_CSV/READ_PARQUET"]
        SqlQueryBuilder["SqlQueryBuilder<br/>Standard SQL"]
        ViewQueryBuilder["ViewQueryBuilder<br/>Multi-table Joins"]
    end
    
    schema_input --> query_builder
    query_builder --> transformation_mgr
    transformation_mgr --> column_processing
    column_processing --> sql_generation
    sql_generation --> security_validation
    
    sql_generation --> LocalQueryBuilder
    sql_generation --> SqlQueryBuilder
    sql_generation --> ViewQueryBuilder
```

Sources: [pandasai/query_builders/base_query_builder.py:25-88](), [pandasai/query_builders/local_query_builder.py:13-28](), [pandasai/query_builders/view_query_builder.py:73-84]()

### Local Data Query Building

For local files, the `LocalQueryBuilder` generates DuckDB-compatible queries using `READ_CSV()` and `READ_PARQUET()` functions:

```mermaid
graph LR
    dataset_path["dataset_path"]
    schema_source_path["schema.source.path"]
    file_manager["ConfigManager.file_manager"]
    
    abs_path["filemanager.abs_path()"]
    source_type["schema.source.type"]
    
    csv_func["READ_CSV('path')"]
    parquet_func["READ_PARQUET('path')"]
    
    dataset_path --> abs_path
    schema_source_path --> abs_path
    file_manager --> abs_path
    
    abs_path --> source_type
    source_type -->|"csv"| csv_func
    source_type -->|"parquet"| parquet_func
```

Sources: [pandasai/query_builders/local_query_builder.py:13-28]()

## Data Loading and Execution

The data loading process combines schema-driven query generation with secure execution through specialized loaders.

### Loading Process Flow

```mermaid
sequenceDiagram
    participant Client
    participant DatasetLoader
    participant QueryBuilder
    participant Executor
    participant DataSource
    
    Client->>DatasetLoader: load()
    DatasetLoader->>QueryBuilder: build_query()
    QueryBuilder-->>DatasetLoader: SQL query
    DatasetLoader->>DatasetLoader: Security validation
    DatasetLoader->>Executor: execute_query(query)
    Executor->>DataSource: Execute SQL
    DataSource-->>Executor: Raw data
    Executor-->>DatasetLoader: DataFrame
    DatasetLoader-->>Client: Enhanced DataFrame with schema
```

Sources: [pandasai/data_loader/loader.py:84-93](), [pandasai/data_loader/local_loader.py:35-41](), [pandasai/data_loader/local_loader.py:53-67]()

### Security Integration

Local data loading includes malicious query detection before execution:

- SQL query sanitization through `is_sql_query_safe()`
- Pattern replacement for validation (e.g., `READ_PARQUET` blocks)
- DuckDB execution with error handling and runtime protection

Sources: [pandasai/data_loader/local_loader.py:53-67](), [pandasai/helpers/sql_sanitizer.py:11]()

## Virtual Views and Multi-Table Operations

Virtual views enable complex multi-table queries through relationship definitions, with automatic join generation and column aliasing.

### View Query Construction

The `ViewQueryBuilder` handles complex multi-table scenarios:

1. **Relationship processing**: Converts `relations` into SQL JOIN conditions
2. **Column aliasing**: Transforms `table.column` references to safe SQL identifiers
3. **Subquery nesting**: Creates nested queries for each dependent table
4. **Security sanitization**: Applies SQL injection protection to all identifiers

```mermaid
graph TD
    view_schema["View Schema"]
    relations["relations: List[Relation]"]
    dependencies["schema_dependencies_dict"]
    
    first_table["First table selection"]
    join_conditions["JOIN condition grouping"]
    subquery_gen["Subquery generation"]
    
    column_aliasing["Column aliasing<br/>table.column → table_column"]
    sql_sanitization["SQL identifier sanitization"]
    final_query["Final nested query"]
    
    view_schema --> relations
    view_schema --> dependencies
    
    relations --> first_table
    relations --> join_conditions
    dependencies --> subquery_gen
    
    first_table --> column_aliasing
    join_conditions --> column_aliasing
    subquery_gen --> column_aliasing
    
    column_aliasing --> sql_sanitization
    sql_sanitization --> final_query
```

Sources: [pandasai/query_builders/view_query_builder.py:100-148](), [pandasai/query_builders/view_query_builder.py:26-33](), [pandasai/helpers/sql_sanitizer.py:sanitize_view_column_name]()

---

# Page: Semantic Layer and Schemas

# Semantic Layer and Schemas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pandasai/data_loader/loader.py](pandasai/data_loader/loader.py)
- [pandasai/data_loader/local_loader.py](pandasai/data_loader/local_loader.py)
- [pandasai/data_loader/semantic_layer_schema.py](pandasai/data_loader/semantic_layer_schema.py)
- [pandasai/query_builders/base_query_builder.py](pandasai/query_builders/base_query_builder.py)
- [pandasai/query_builders/local_query_builder.py](pandasai/query_builders/local_query_builder.py)
- [pandasai/query_builders/view_query_builder.py](pandasai/query_builders/view_query_builder.py)
- [tests/unit_tests/conftest.py](tests/unit_tests/conftest.py)
- [tests/unit_tests/data_loader/test_loader.py](tests/unit_tests/data_loader/test_loader.py)
- [tests/unit_tests/dataframe/test_semantic_layer_schema.py](tests/unit_tests/dataframe/test_semantic_layer_schema.py)
- [tests/unit_tests/query_builders/test_group_by.py](tests/unit_tests/query_builders/test_group_by.py)
- [tests/unit_tests/query_builders/test_query_builder.py](tests/unit_tests/query_builders/test_query_builder.py)
- [tests/unit_tests/query_builders/test_view_query_builder.py](tests/unit_tests/query_builders/test_view_query_builder.py)

</details>



## Purpose and Scope

The Semantic Layer provides a declarative schema system for defining data structure, metadata, relationships, and transformations in PandasAI. This system enables users to create reusable dataset definitions that include column semantics, data source connections, relationships between tables, and data transformation rules. The semantic layer serves as the foundation for automated SQL generation and intelligent data analysis.

For information about how schemas are used in data loading operations, see [Data Loaders](#4.2). For details about SQL query generation from schemas, see [Query Processing and SQL](#4.3).

## Schema Architecture Overview

```mermaid
graph TB
    subgraph "Schema Definition"
        SemanticLayerSchema["SemanticLayerSchema"]
        Source["Source"]
        Column["Column"] 
        Relation["Relation"]
        Transformation["Transformation"]
        Destination["Destination"]
    end
    
    subgraph "Schema Types"
        TableSchema["Table Schema<br/>(source defined)"]
        ViewSchema["View Schema<br/>(view=true)"]
    end
    
    subgraph "Data Sources"
        LocalSource["Local Sources<br/>(csv, parquet)"]
        RemoteSource["Remote Sources<br/>(mysql, postgresql)"]
    end
    
    subgraph "Query Builders"
        LocalQueryBuilder["LocalQueryBuilder"]
        SqlQueryBuilder["SqlQueryBuilder"] 
        ViewQueryBuilder["ViewQueryBuilder"]
    end
    
    subgraph "Loaders"
        LocalDatasetLoader["LocalDatasetLoader"]
        SQLDatasetLoader["SQLDatasetLoader"]
        ViewDatasetLoader["ViewDatasetLoader"]
    end
    
    SemanticLayerSchema --> Source
    SemanticLayerSchema --> Column
    SemanticLayerSchema --> Relation
    SemanticLayerSchema --> Transformation
    SemanticLayerSchema --> Destination
    
    SemanticLayerSchema --> TableSchema
    SemanticLayerSchema --> ViewSchema
    
    TableSchema --> LocalSource
    TableSchema --> RemoteSource
    ViewSchema --> Relation
    
    LocalSource --> LocalQueryBuilder
    RemoteSource --> SqlQueryBuilder
    ViewSchema --> ViewQueryBuilder
    
    LocalQueryBuilder --> LocalDatasetLoader
    SqlQueryBuilder --> SQLDatasetLoader
    ViewQueryBuilder --> ViewDatasetLoader
```

Sources: [pandasai/data_loader/semantic_layer_schema.py:270-410](), [pandasai/data_loader/loader.py:22-61]()

## Core Schema Components

### SemanticLayerSchema Class

The `SemanticLayerSchema` class is the main schema definition that describes a dataset's structure, metadata, and processing rules. It uses Pydantic for validation and supports two primary modes: table schemas (with a `source`) and view schemas (with `view=True`).

| Field | Type | Description |
|-------|------|-------------|
| `name` | `str` | Dataset identifier (must use underscore format) |
| `source` | `Source` | Data source configuration (for tables) |
| `view` | `bool` | Indicates if this is a view combining multiple datasets |
| `columns` | `List[Column]` | Column definitions with metadata |
| `relations` | `List[Relation]` | Relationships between tables (for views) |
| `transformations` | `List[Transformation]` | Data transformation rules |
| `group_by` | `List[str]` | Grouping columns for aggregations |
| `order_by` | `List[str]` | Sorting criteria |
| `limit` | `int` | Record limit |

Sources: [pandasai/data_loader/semantic_layer_schema.py:270-302]()

### Column Definitions

The `Column` class defines individual column metadata including data types, descriptions, aggregation expressions, and aliases:

```python
Column(
    name="sales_amount",
    type="float", 
    description="Total sales amount in USD",
    expression="sum(amount)",
    alias="total_sales"
)
```

Columns support aggregation expressions that are validated as SQL expressions using `sqlglot.parse_one()`. When `group_by` is specified, columns must either be included in the grouping or have an aggregation expression.

Sources: [pandasai/data_loader/semantic_layer_schema.py:46-74](), [pandasai/data_loader/semantic_layer_schema.py:316-331]()

### Data Sources

The `Source` class defines where data originates from, supporting both local files and remote databases:

**Local Sources:**
- `csv`: CSV files with path specification
- `parquet`: Parquet files with path specification

**Remote Sources:**  
- `mysql`: MySQL databases with `SQLConnectionConfig`
- `postgresql`: PostgreSQL databases with `SQLConnectionConfig`

Source compatibility is checked via `is_compatible_source()` to ensure sources can be combined in views.

Sources: [pandasai/data_loader/semantic_layer_schema.py:198-255]()

### Relationships and Views

The `Relation` class defines how tables connect in view schemas:

```python
Relation(
    name="customer_orders",
    from_="customers.id", 
    to="orders.customer_id"
)
```

View schemas require all columns to use the format `[dataset_name].[column_name]` and must define relations between all referenced datasets.

Sources: [pandasai/data_loader/semantic_layer_schema.py:76-84](), [pandasai/data_loader/semantic_layer_schema.py:333-393]()

## Schema Loading and Validation Pipeline

```mermaid
graph TB
    subgraph "Schema File System"
        SchemaYAML["schema.yaml<br/>YAML definition"]
        DatasetPath["dataset_path<br/>(org/dataset)"]
    end
    
    subgraph "Schema Loading"
        ReadSchemaFile["DatasetLoader._read_schema_file()"]
        YAMLParse["yaml.safe_load()"]
        PydanticValidation["SemanticLayerSchema(**raw_schema)"]
    end
    
    subgraph "Validation Rules"
        NameValidation["validate_underscore_name_format()"]
        SourceValidation["Source.validate_type_and_fields()"]
        ColumnValidation["_validate_group_by_columns()"]
        RelationValidation["_validate_columns_relations()"]
    end
    
    subgraph "Loader Factory"
        CreateLoader["DatasetLoader.create_loader_from_schema()"]
        LoaderTypes["LocalDatasetLoader<br/>SQLDatasetLoader<br/>ViewDatasetLoader"]
    end
    
    subgraph "Query Builder Validation"
        QueryBuilderValidation["query_builder.validate_query_builder()"]
        SQLGeneration["sqlglot.parse_one(build_query())"]
    end
    
    SchemaYAML --> ReadSchemaFile
    DatasetPath --> ReadSchemaFile
    ReadSchemaFile --> YAMLParse
    YAMLParse --> PydanticValidation
    
    PydanticValidation --> NameValidation
    PydanticValidation --> SourceValidation  
    PydanticValidation --> ColumnValidation
    PydanticValidation --> RelationValidation
    
    PydanticValidation --> CreateLoader
    CreateLoader --> LoaderTypes
    LoaderTypes --> QueryBuilderValidation
    QueryBuilderValidation --> SQLGeneration
```

Sources: [pandasai/data_loader/loader.py:71-82](), [pandasai/data_loader/semantic_layer_schema.py:303-309](), [pandasai/query_builders/base_query_builder.py:17-23]()

## Data Transformations

The transformation system provides declarative data processing rules that are applied during query generation. The `Transformation` class supports various operations:

| Transformation Type | Purpose | Parameters |
|-------------------|---------|------------|
| `anonymize` | Hash sensitive data | `column` |
| `convert_timezone` | Timezone conversion | `column`, `to_tz`, `from_tz` |
| `remove_duplicates` | Deduplication | None (applies DISTINCT) |
| `fill_na` | Handle missing values | `column`, `value` |
| `map_values` | Value mapping | `column`, `mapping` |
| `rename` | Column renaming | `column`, `new_name` |

Transformations are applied during SQL generation by the `SQLTransformationManager.apply_column_transformations()` method.

Sources: [pandasai/data_loader/semantic_layer_schema.py:175-196](), [pandasai/data_loader/semantic_layer_schema.py:87-172]()

## Query Generation from Schemas

```mermaid
graph LR
    subgraph "Schema Input"
        Schema["SemanticLayerSchema"]
        Columns["columns[]"]
        GroupBy["group_by[]"]
        OrderBy["order_by[]"]
        Transformations["transformations[]"]
    end
    
    subgraph "Query Builders"
        BaseQueryBuilder["BaseQueryBuilder<br/>_get_columns()"]
        LocalQueryBuilder["LocalQueryBuilder<br/>READ_CSV/PARQUET"]
        SqlQueryBuilder["SqlQueryBuilder<br/>FROM table"]
        ViewQueryBuilder["ViewQueryBuilder<br/>JOIN operations"]
    end
    
    subgraph "SQL Generation"
        ColumnGeneration["Column expressions<br/>+ aliases"]
        TransformationApplication["SQLTransformationManager<br/>.apply_column_transformations()"]
        SQLConstruction["sqlglot.select()<br/>.from_().group_by()"]
    end
    
    subgraph "Output"
        SQLQuery["Generated SQL<br/>(quoted identifiers)"]
        Validation["sqlglot.parse_one()<br/>validation"]
    end
    
    Schema --> BaseQueryBuilder
    Columns --> ColumnGeneration
    GroupBy --> SQLConstruction
    OrderBy --> SQLConstruction
    Transformations --> TransformationApplication
    
    BaseQueryBuilder --> LocalQueryBuilder
    BaseQueryBuilder --> SqlQueryBuilder  
    BaseQueryBuilder --> ViewQueryBuilder
    
    ColumnGeneration --> TransformationApplication
    TransformationApplication --> SQLConstruction
    SQLConstruction --> SQLQuery
    SQLQuery --> Validation
```

Sources: [pandasai/query_builders/base_query_builder.py:25-42](), [pandasai/query_builders/base_query_builder.py:64-88](), [pandasai/query_builders/view_query_builder.py:73-84]()

## Schema File Format

Schema definitions are stored as YAML files (`schema.yaml`) in dataset directories with the structure `{org_name}/{dataset_name}/schema.yaml`. The schema file format supports:

**Table Schema Example:**
```yaml
name: sales_data
source:
  type: csv
  path: sales.csv
columns:
  - name: customer_id
    type: integer
    description: Customer identifier
  - name: amount
    type: float
    expression: sum(amount)
    alias: total_amount
group_by: [customer_id]
order_by: [total_amount DESC]
limit: 1000
```

**View Schema Example:**
```yaml
name: customer_sales_view
view: true
columns:
  - name: customers.name
  - name: sales.amount
    expression: sum(amount)
    alias: total_sales
relations:
  - from: customers.id
    to: sales.customer_id
group_by: [customers.name]
```

Sources: [pandasai/data_loader/loader.py:71-82](), [tests/unit_tests/conftest.py:36-112]()

## Security and Validation

The semantic layer implements multiple validation layers to prevent SQL injection and ensure schema integrity:

1. **Name Validation**: Dataset names must follow underscore format via `validate_underscore_name_format()`
2. **SQL Expression Validation**: Column expressions are validated using `sqlglot.parse_one()`
3. **Query Builder Validation**: Generated queries are parsed and validated before execution
4. **Identifier Quoting**: All identifiers are quoted using `quote_identifiers()` transformation

View column names are sanitized through `sanitize_view_column_name()` to prevent injection attacks while maintaining readability.

Sources: [pandasai/data_loader/semantic_layer_schema.py:310-314](), [pandasai/data_loader/semantic_layer_schema.py:66-73](), [pandasai/query_builders/base_query_builder.py:17-23](), [pandasai/query_builders/view_query_builder.py:26-32]()

---

# Page: Data Loaders

# Data Loaders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pandasai/data_loader/duck_db_connection_manager.py](pandasai/data_loader/duck_db_connection_manager.py)
- [pandasai/data_loader/loader.py](pandasai/data_loader/loader.py)
- [pandasai/data_loader/local_loader.py](pandasai/data_loader/local_loader.py)
- [pandasai/data_loader/semantic_layer_schema.py](pandasai/data_loader/semantic_layer_schema.py)
- [pandasai/data_loader/sql_loader.py](pandasai/data_loader/sql_loader.py)
- [pandasai/data_loader/view_loader.py](pandasai/data_loader/view_loader.py)
- [pandasai/helpers/sql_sanitizer.py](pandasai/helpers/sql_sanitizer.py)
- [pandasai/query_builders/base_query_builder.py](pandasai/query_builders/base_query_builder.py)
- [pandasai/query_builders/local_query_builder.py](pandasai/query_builders/local_query_builder.py)
- [pandasai/query_builders/sql_parser.py](pandasai/query_builders/sql_parser.py)
- [pandasai/query_builders/view_query_builder.py](pandasai/query_builders/view_query_builder.py)
- [tests/unit_tests/conftest.py](tests/unit_tests/conftest.py)
- [tests/unit_tests/data_loader/test_duckdbmanager.py](tests/unit_tests/data_loader/test_duckdbmanager.py)
- [tests/unit_tests/data_loader/test_loader.py](tests/unit_tests/data_loader/test_loader.py)
- [tests/unit_tests/data_loader/test_sql_loader.py](tests/unit_tests/data_loader/test_sql_loader.py)
- [tests/unit_tests/dataframe/test_semantic_layer_schema.py](tests/unit_tests/dataframe/test_semantic_layer_schema.py)
- [tests/unit_tests/helpers/test_sql_sanitizer.py](tests/unit_tests/helpers/test_sql_sanitizer.py)
- [tests/unit_tests/query_builders/test_group_by.py](tests/unit_tests/query_builders/test_group_by.py)
- [tests/unit_tests/query_builders/test_query_builder.py](tests/unit_tests/query_builders/test_query_builder.py)
- [tests/unit_tests/query_builders/test_sql_parser.py](tests/unit_tests/query_builders/test_sql_parser.py)
- [tests/unit_tests/query_builders/test_view_query_builder.py](tests/unit_tests/query_builders/test_view_query_builder.py)

</details>



This document covers the data loading system in PandasAI, which provides a unified interface for accessing data from various sources including local files, SQL databases, and multi-dataset views. The data loader system transforms raw data sources into queryable DataFrame objects through schema-driven configuration and query generation.

For information about the semantic layer schemas that define data structure and relationships, see [Semantic Layer and Schemas](#4.1). For details about SQL query processing and security validation, see [Query Processing and SQL](#4.3).

## Architecture Overview

The data loader system implements a factory pattern with specialized loaders for different data source types. Each loader combines a semantic schema definition with a query builder to provide consistent data access patterns.

```mermaid
classDiagram
    class DatasetLoader {
        <<abstract>>
        +schema: SemanticLayerSchema
        +dataset_path: str
        +query_builder: BaseQueryBuilder
        +execute_query(query: str)*
        +create_loader_from_schema()*
        +create_loader_from_path()*
        +load(): DataFrame*
    }
    
    class LocalDatasetLoader {
        +query_builder: LocalQueryBuilder
        +execute_query(query: str)
        +load(): DataFrame
        +register_table()
    }
    
    class SQLDatasetLoader {
        +query_builder: SqlQueryBuilder
        +execute_query(query: str)
        +load(): VirtualDataFrame
        +load_head(): DataFrame
        +get_row_count(): int
    }
    
    class ViewDatasetLoader {
        +dependencies_datasets: set[str]
        +schema_dependencies_dict: dict
        +query_builder: ViewQueryBuilder
        +execute_query(query: str)
        +load(): VirtualDataFrame
    }
    
    class SemanticLayerSchema {
        +name: str
        +source: Source
        +columns: List[Column]
        +relations: List[Relation]
        +transformations: List[Transformation]
        +view: bool
    }
    
    DatasetLoader <|-- LocalDatasetLoader
    DatasetLoader <|-- SQLDatasetLoader
    SQLDatasetLoader <|-- ViewDatasetLoader
    DatasetLoader --> SemanticLayerSchema
```

Sources: [pandasai/data_loader/loader.py:22-93](), [pandasai/data_loader/local_loader.py:17-68](), [pandasai/data_loader/sql_loader.py:19-86](), [pandasai/data_loader/view_loader.py:21-116]()

## Factory Pattern and Loader Selection

The `DatasetLoader` class provides factory methods that automatically select the appropriate loader based on the schema configuration:

```mermaid
flowchart TD
    A["create_loader_from_path()"] --> B["read schema.yaml"]
    B --> C["create_loader_from_schema()"]
    C --> D{Check schema.source.type}
    D -->|LOCAL_SOURCE_TYPES| E["LocalDatasetLoader"]
    D -->|schema.view = true| F["ViewDatasetLoader"] 
    D -->|REMOTE_SOURCE_TYPES| G["SQLDatasetLoader"]
    E --> H["validate_query_builder()"]
    F --> H
    G --> H
    H --> I["Return loader instance"]
```

The factory method in `create_loader_from_schema()` [pandasai/data_loader/loader.py:39-60]() determines loader type based on:

- **Local Sources**: If `schema.source.type` is in `LOCAL_SOURCE_TYPES` (CSV, Parquet), creates `LocalDatasetLoader`
- **View Sources**: If `schema.view` is true, creates `ViewDatasetLoader` 
- **Remote Sources**: Otherwise creates `SQLDatasetLoader` for database connections

Sources: [pandasai/data_loader/loader.py:39-82](), [pandasai/constants.py:15-16]()

## Local Data Loading

The `LocalDatasetLoader` handles file-based data sources using DuckDB as the processing engine:

```mermaid
graph LR
    A["CSV/Parquet Files"] --> B["LocalDatasetLoader"]
    B --> C["LocalQueryBuilder"]
    C --> D["READ_CSV()/READ_PARQUET()"]
    D --> E["DuckDBConnectionManager"]
    E --> F["DataFrame"]
    B --> G["SQL Sanitization"]
    G --> E
```

### File Type Support

The `LocalQueryBuilder` [pandasai/query_builders/local_query_builder.py:13-28]() generates appropriate DuckDB functions:

- **CSV files**: `READ_CSV('/absolute/path')`  
- **Parquet files**: `READ_PARQUET('/absolute/path')`

File paths are resolved through the `ConfigManager.file_manager.abs_path()` to ensure consistent path handling across environments.

### Query Execution and Security

Local query execution [pandasai/data_loader/local_loader.py:53-67]() includes security validation:

1. Replace `READ_PARQUET` blocks with dummy tables for validation
2. Check query safety using `is_sql_query_safe()` 
3. Execute through `DuckDBConnectionManager.sql()`
4. Handle DuckDB errors and convert to `RuntimeError`

Sources: [pandasai/data_loader/local_loader.py:17-68](), [pandasai/query_builders/local_query_builder.py:8-28](), [pandasai/data_loader/duck_db_connection_manager.py:8-40]()

## SQL Database Loading  

The `SQLDatasetLoader` provides access to remote databases through connection-specific adapters:

```mermaid
graph TB
    A["SQLDatasetLoader"] --> B["SqlQueryBuilder"]
    B --> C["Standard SQL Query"]
    C --> D["SQLParser.transpile_sql_dialect()"]
    D --> E["Database-Specific SQL"]
    E --> F["is_sql_query_safe()"]
    F --> G["Connector Module"]
    G --> H{Database Type}
    H -->|MySQL| I["pandasai_sql.mysql"]
    H -->|PostgreSQL| J["pandasai_sql.postgresql"] 
    H -->|Other| K["SUPPORTED_SOURCE_CONNECTORS"]
    I --> L["load_from_mysql()"]
    J --> M["load_from_postgresql()"]
    K --> N["load_from_<type>()"]
```

### Connection Management

Database connections are defined in the `SemanticLayerSchema.source.connection` using `SQLConnectionConfig` [pandasai/data_loader/semantic_layer_schema.py:25-44]():

- **host**: Database server hostname
- **port**: Database server port  
- **database**: Target database name
- **user**: Database username
- **password**: Database password

### Dynamic Connector Loading

The `_get_loader_function()` method [pandasai/data_loader/sql_loader.py:65-76]() dynamically imports database-specific connectors:

1. Look up module name in `SUPPORTED_SOURCE_CONNECTORS`
2. Import the module using `importlib.import_module()`
3. Get the `load_from_{source_type}` function
4. Handle `ModuleNotFoundError` with helpful installation messages

Sources: [pandasai/data_loader/sql_loader.py:19-86](), [pandasai/data_loader/semantic_layer_schema.py:25-44](), [pandasai/constants.py:12-13]()

## View Data Loading

The `ViewDatasetLoader` enables combining multiple datasets through SQL joins and relationships:

```mermaid
graph TD
    A["ViewDatasetLoader"] --> B["Parse Dependencies"]
    B --> C["Load Dependency Schemas"]
    C --> D["Validate Source Compatibility"] 
    D --> E["ViewQueryBuilder"]
    E --> F["Generate Join Query"]
    F --> G{Source Type}
    G -->|LOCAL_SOURCE_TYPES| H["execute_local_query()"]
    G -->|REMOTE_SOURCE_TYPES| I["execute_query()"]
    H --> J["DuckDBConnectionManager"]
    I --> K["Database Connector"]
    J --> L["VirtualDataFrame"]
    K --> L
```

### Dependency Resolution

View dependency resolution [pandasai/data_loader/view_loader.py:43-71]() follows this process:

1. Extract dataset names from `schema.relations` or first column name
2. Load each dependency using `DatasetLoader.create_loader_from_path()`  
3. Validate source compatibility with `check_compatible_sources()`
4. Build dependencies dictionary for query generation

### Source Compatibility Rules

Sources are compatible for views if [pandasai/data_loader/semantic_layer_schema.py:206-226]():

- **Both are local**: Both source types in `LOCAL_SOURCE_TYPES`
- **Both are remote with same connection**: Same database connection parameters

### Query Generation

The `ViewQueryBuilder` creates complex join queries by:

1. Building subqueries for each dependency dataset
2. Generating column aliases in `dataset_column` format  
3. Creating JOIN conditions from schema relations
4. Applying transformations and aggregations

Sources: [pandasai/data_loader/view_loader.py:21-116](), [pandasai/query_builders/view_query_builder.py:16-149](), [pandasai/data_loader/semantic_layer_schema.py:206-226]()

## Schema-Driven Configuration

Data loaders are configured through `SemanticLayerSchema` objects that define structure, relationships, and processing rules:

| Schema Component | Purpose | Example |
|------------------|---------|---------|
| `source` | Data source location and connection | File path or database connection |
| `columns` | Column definitions with types and expressions | `{"name": "amount", "expression": "sum(amount)"}` |
| `relations` | Join conditions between datasets | `{"from": "users.id", "to": "orders.user_id"}` |
| `transformations` | Data processing rules | `{"type": "anonymize", "params": {"column": "email"}}` |
| `view` | Multi-dataset view flag | `true` for views, `false` for tables |

### Schema Validation

Schema validation [pandasai/data_loader/semantic_layer_schema.py:303-394]() enforces:

- **Naming conventions**: Lowercase with underscores only
- **Source requirements**: Path for local, connection+table for remote
- **View constraints**: Proper column naming (`dataset.column`) and complete relations
- **Group by rules**: Aggregated columns excluded, non-aggregated columns required

Sources: [pandasai/data_loader/semantic_layer_schema.py:270-410]()

## Security and Query Sanitization

All data loaders implement security measures to prevent malicious SQL injection:

```mermaid
flowchart LR
    A["SQL Query"] --> B["SQLParser.transpile_sql_dialect()"]
    B --> C["is_sql_query_safe()"]
    C --> D{Safe Query?}
    D -->|Yes| E["Execute Query"]
    D -->|No| F["MaliciousQueryError"]
    E --> G["Return Results"]
    F --> H["Block Execution"]
```

### SQL Sanitization Process

The `is_sql_query_safe()` function [pandasai/helpers/sql_sanitizer.py:40-112]() validates queries by:

1. **Keyword filtering**: Block dangerous operations (INSERT, UPDATE, DELETE, DROP, etc.)
2. **Query parsing**: Ensure main query is SELECT statement
3. **Subquery validation**: Check all subqueries for malicious content  
4. **Comment blocking**: Prevent SQL comment injection attempts

### Special Handling for Local Files

Local loaders apply additional security for file-based queries [pandasai/data_loader/local_loader.py:43-51]():

- Replace `READ_PARQUET()` blocks with dummy table names for validation
- Validate the modified query structure
- Execute original query only if validation passes

Sources: [pandasai/helpers/sql_sanitizer.py:40-112](), [pandasai/data_loader/local_loader.py:53-67](), [pandasai/data_loader/sql_loader.py:39-63]()

## Integration with DataFrame System

Data loaders integrate with the DataFrame system by returning appropriate DataFrame types:

- **LocalDatasetLoader**: Returns standard `DataFrame` with loaded data
- **SQLDatasetLoader**: Returns `VirtualDataFrame` for lazy evaluation  
- **ViewDatasetLoader**: Returns `VirtualDataFrame` combining multiple sources

The loaders attach schema metadata and dataset path information to enable intelligent query generation and conversation context in the AI system.

Sources: [pandasai/data_loader/local_loader.py:35-41](), [pandasai/data_loader/sql_loader.py:32-37](), [pandasai/data_loader/view_loader.py:73-78]()

---

# Page: Query Processing and SQL

# Query Processing and SQL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pandasai/data_loader/duck_db_connection_manager.py](pandasai/data_loader/duck_db_connection_manager.py)
- [pandasai/data_loader/sql_loader.py](pandasai/data_loader/sql_loader.py)
- [pandasai/data_loader/view_loader.py](pandasai/data_loader/view_loader.py)
- [pandasai/helpers/sql_sanitizer.py](pandasai/helpers/sql_sanitizer.py)
- [pandasai/query_builders/sql_parser.py](pandasai/query_builders/sql_parser.py)
- [tests/unit_tests/data_loader/test_duckdbmanager.py](tests/unit_tests/data_loader/test_duckdbmanager.py)
- [tests/unit_tests/data_loader/test_sql_loader.py](tests/unit_tests/data_loader/test_sql_loader.py)
- [tests/unit_tests/helpers/test_sql_sanitizer.py](tests/unit_tests/helpers/test_sql_sanitizer.py)
- [tests/unit_tests/query_builders/test_sql_parser.py](tests/unit_tests/query_builders/test_sql_parser.py)

</details>



This document covers SQL query generation, execution, and security validation within PandasAI's data management system. It details how natural language queries are converted to SQL, how those SQL queries are validated for security, and how they are executed against various data sources.

For information about data loading and source integration, see [Data Loaders](#4.2). For details about semantic schemas that inform query generation, see [Semantic Layer and Schemas](#4.1).

## Overview

PandasAI's query processing system transforms natural language questions into secure SQL queries that can be executed against various database backends. The system includes comprehensive security validation, SQL dialect transpilation, and specialized execution paths for both direct database connections and local data processing.

## SQL Query Processing Architecture

The following diagram shows how queries flow through PandasAI's SQL processing pipeline:

**SQL Query Processing Flow**
```mermaid
sequenceDiagram
    participant User
    participant Agent["Agent System"]
    participant QueryBuilder["SqlQueryBuilder/ViewQueryBuilder"]
    participant SQLParser["SQLParser"]
    participant SQLSanitizer["sql_sanitizer"]
    participant DataLoader["SQLDatasetLoader/ViewDatasetLoader"]
    participant Database["Database/DuckDB"]
    
    User->>Agent: "Show top 5 sales by region"
    Agent->>QueryBuilder: generate_sql_query()
    QueryBuilder->>SQLParser: replace_table_and_column_names()
    SQLParser-->>QueryBuilder: transformed SQL
    QueryBuilder-->>Agent: raw SQL query
    Agent->>SQLSanitizer: is_sql_query_safe()
    SQLSanitizer-->>Agent: validation result
    Agent->>DataLoader: execute_query(sql, params)
    DataLoader->>SQLParser: transpile_sql_dialect()
    SQLParser-->>DataLoader: dialect-specific SQL
    DataLoader->>Database: execute SQL
    Database-->>DataLoader: result DataFrame
    DataLoader-->>Agent: processed results
    Agent-->>User: final answer
```

Sources: [pandasai/data_loader/sql_loader.py:39-63](), [pandasai/data_loader/view_loader.py:89-115](), [pandasai/query_builders/sql_parser.py:59-74](), [pandasai/helpers/sql_sanitizer.py:40-112]()

## Core SQL Processing Components

The SQL processing system consists of several key components that work together to ensure secure and efficient query execution:

**SQL Processing Component Architecture**
```mermaid
graph TB
    subgraph "Query Generation"
        SqlQueryBuilder["SqlQueryBuilder"]
        ViewQueryBuilder["ViewQueryBuilder"]
        BaseQueryBuilder["BaseQueryBuilder"]
    end
    
    subgraph "SQL Processing"
        SQLParser["SQLParser"]
        SQLSanitizer["sql_sanitizer"]
        DuckDBConnectionManager["DuckDBConnectionManager"]
    end
    
    subgraph "Data Loaders"
        SQLDatasetLoader["SQLDatasetLoader"]
        ViewDatasetLoader["ViewDatasetLoader"]
        LocalDatasetLoader["LocalDatasetLoader"]
    end
    
    subgraph "Execution Targets"
        MySQL["MySQL Database"]
        PostgreSQL["PostgreSQL Database"]
        DuckDB["DuckDB Local"]
        MongoDB["MongoDB"]
    end
    
    SqlQueryBuilder --> SQLParser
    ViewQueryBuilder --> SQLParser
    BaseQueryBuilder --> SqlQueryBuilder
    BaseQueryBuilder --> ViewQueryBuilder
    
    SQLParser --> SQLSanitizer
    SQLSanitizer --> SQLDatasetLoader
    SQLSanitizer --> ViewDatasetLoader
    
    SQLDatasetLoader --> MySQL
    SQLDatasetLoader --> PostgreSQL
    ViewDatasetLoader --> DuckDBConnectionManager
    ViewDatasetLoader --> MySQL
    
    DuckDBConnectionManager --> DuckDB
    
    LocalDatasetLoader --> DuckDBConnectionManager
```

Sources: [pandasai/data_loader/sql_loader.py:19-31](), [pandasai/data_loader/view_loader.py:21-41](), [pandasai/query_builders/sql_parser.py:10-58](), [pandasai/data_loader/duck_db_connection_manager.py:8-39]()

## SQL Security and Validation

### Query Sanitization

The `sql_sanitizer` module provides comprehensive security validation to prevent malicious SQL injection attacks. The `is_sql_query_safe` function performs multiple security checks:

| Security Check | Description | Implementation |
|---|---|---|
| Keyword Filtering | Blocks dangerous SQL keywords (INSERT, UPDATE, DELETE, DROP, etc.) | [pandasai/helpers/sql_sanitizer.py:43-79]() |
| Query Structure Validation | Ensures main query is SELECT using sqlglot parsing | [pandasai/helpers/sql_sanitizer.py:86-91]() |
| Subquery Analysis | Recursively checks subqueries for malicious content | [pandasai/helpers/sql_sanitizer.py:99-106]() |
| Comment Detection | Blocks SQL comments that could hide malicious code | [pandasai/helpers/sql_sanitizer.py:77-78]() |

The validation process uses `sqlglot` for robust SQL parsing and supports multiple database dialects:

```python
# Example from sql_sanitizer.py:40-108
def is_sql_query_safe(query: str, dialect: str = "postgres") -> bool:
    # Parse using sqlglot with specific dialect
    parsed = sqlglot.parse_one(temp_query, dialect=dialect)
    
    # Ensure main query is SELECT
    if parsed.key.upper() != "SELECT":
        return False
    
    # Check subqueries recursively
    for subquery in parsed.find_all(sqlglot.exp.Subquery):
        # Validate each subquery for dangerous keywords
```

Sources: [pandasai/helpers/sql_sanitizer.py:40-112](), [tests/unit_tests/helpers/test_sql_sanitizer.py:31-98]()

### SQL Dialect Transpilation

The `SQLParser` class handles SQL dialect transpilation to ensure queries work across different database backends:

**SQL Dialect Support**
```mermaid
graph LR
    GenericSQL["Generic SQL Query"]
    SQLParser["SQLParser.transpile_sql_dialect()"]
    
    SQLParser --> MySQL["MySQL Dialect"]
    SQLParser --> PostgreSQL["PostgreSQL Dialect"] 
    SQLParser --> DuckDB["DuckDB Dialect"]
    SQLParser --> SQLite["SQLite Dialect"]
    
    GenericSQL --> SQLParser
    
    MySQL --> MySQLConnector["MySQL Database"]
    PostgreSQL --> PostgreSQLConnector["PostgreSQL Database"]
    DuckDB --> DuckDBManager["DuckDBConnectionManager"]
    SQLite --> SQLiteConnector["SQLite Database"]
```

The transpilation handles parameter placeholders differently based on the target dialect:

| Database | Parameter Format | Example |
|---|---|---|
| MySQL/PostgreSQL | `%s` | `SELECT * FROM users WHERE id = %s` |
| DuckDB | `?` | `SELECT * FROM users WHERE id = ?` |
| SQLite | `?` | `SELECT * FROM users WHERE id = ?` |

Sources: [pandasai/query_builders/sql_parser.py:59-74](), [pandasai/data_loader/duck_db_connection_manager.py:29-32]()

## Query Execution Paths

### SQL Dataset Execution

The `SQLDatasetLoader` handles execution against remote databases:

```python
# From sql_loader.py:39-63
def execute_query(self, query: str, params: Optional[list] = None) -> pd.DataFrame:
    source_type = self.schema.source.type
    connection_info = self.schema.source.connection
    
    # Get appropriate connector function
    load_function = self._get_loader_function(source_type)
    
    # Transpile to target dialect
    query = SQLParser.transpile_sql_dialect(query, to_dialect=source_type)
    
    # Security validation
    if not is_sql_query_safe(query, source_type):
        raise MaliciousQueryError("The SQL query is deemed unsafe")
    
    # Execute with appropriate connector
    return load_function(connection_info, query, params)
```

Sources: [pandasai/data_loader/sql_loader.py:39-63]()

### View Dataset Execution

The `ViewDatasetLoader` handles complex queries that may span multiple datasets:

**View Query Execution Flow**
```mermaid
graph TD
    ViewDatasetLoader["ViewDatasetLoader"]
    Dependencies["_get_dependencies_datasets()"]
    SchemaValidation["_get_dependencies_schemas()"]
    CompatibilityCheck["BaseQueryBuilder.check_compatible_sources()"]
    
    ExecutionDecision{"Local or Remote?"}
    LocalExecution["execute_local_query()"]
    RemoteExecution["execute_query()"]
    
    DuckDBManager["DuckDBConnectionManager"]
    RemoteDatabase["Remote Database"]
    
    ViewDatasetLoader --> Dependencies
    Dependencies --> SchemaValidation
    SchemaValidation --> CompatibilityCheck
    CompatibilityCheck --> ExecutionDecision
    
    ExecutionDecision -->|"LOCAL_SOURCE_TYPES"| LocalExecution
    ExecutionDecision -->|"Remote Sources"| RemoteExecution
    
    LocalExecution --> DuckDBManager
    RemoteExecution --> RemoteDatabase
```

Sources: [pandasai/data_loader/view_loader.py:43-71](), [pandasai/data_loader/view_loader.py:80-115]()

### Local Query Processing with DuckDB

For local data processing, PandasAI uses `DuckDBConnectionManager`:

| Operation | Method | Purpose |
|---|---|---|
| Table Registration | `register(name, df)` | Register pandas DataFrame as SQL table |
| Query Execution | `sql(query, params)` | Execute SQL against registered tables |
| Cleanup | `unregister(name)` | Remove table from DuckDB context |
| Connection Management | `close()` | Properly close DuckDB connection |

The DuckDB manager automatically handles SQL dialect transpilation for local execution:

```python
# From duck_db_connection_manager.py:29-32
def sql(self, query: str, params: Optional[list] = None):
    query = SQLParser.transpile_sql_dialect(query, to_dialect="duckdb")
    return self.connection.sql(query, params=params)
```

Sources: [pandasai/data_loader/duck_db_connection_manager.py:8-39](), [tests/unit_tests/data_loader/test_duckdbmanager.py:14-21]()

## Error Handling and Security

The query processing system includes comprehensive error handling for various failure scenarios:

| Error Type | Exception | Cause | Handler Location |
|---|---|---|---|
| Malicious Query | `MaliciousQueryError` | Security validation failure | [pandasai/data_loader/sql_loader.py:46-49]() |
| Missing Connector | `ImportError` | Database driver not installed | [pandasai/data_loader/sql_loader.py:55-58]() |
| Execution Failure | `RuntimeError` | Query execution error | [pandasai/data_loader/sql_loader.py:60-63]() |
| Missing Dependencies | `FileNotFoundError` | View dataset dependencies missing | [pandasai/data_loader/view_loader.py:57-60]() |

The system provides user-friendly error messages with installation instructions:

```python
# Example error handling from sql_loader.py:55-58
except ModuleNotFoundError as e:
    raise ImportError(
        f"{source_type.capitalize()} connector not found. "
        f"Please install the pandasai_sql[{source_type}] library, "
        f"e.g. `pip install pandasai_sql[{source_type}]`."
    ) from e
```

Sources: [pandasai/data_loader/sql_loader.py:46-63](), [pandasai/data_loader/view_loader.py:57-60](), [tests/unit_tests/data_loader/test_sql_loader.py:54-81]()

---

# Page: Natural Language Processing

# Natural Language Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pandasai/core/code_generation/code_cleaning.py](pandasai/core/code_generation/code_cleaning.py)
- [pandasai/helpers/dataframe_serializer.py](pandasai/helpers/dataframe_serializer.py)
- [tests/unit_tests/core/code_generation/test_code_cleaning.py](tests/unit_tests/core/code_generation/test_code_cleaning.py)
- [tests/unit_tests/helpers/test_dataframe_serializer.py](tests/unit_tests/helpers/test_dataframe_serializer.py)
- [tests/unit_tests/helpers/test_folder.py](tests/unit_tests/helpers/test_folder.py)
- [tests/unit_tests/prompts/test_sql_prompt.py](tests/unit_tests/prompts/test_sql_prompt.py)

</details>



This document covers the natural language processing components that handle the translation of human language queries into executable code within PandasAI. The NLP system serves as the core bridge between user intent and data analysis operations, encompassing DataFrame serialization for LLMs, code generation, validation, and security.

The NLP pipeline consists of three primary stages: DataFrame serialization using `DataframeSerializer`, LLM-driven code generation through the abstraction layer, and code validation through `CodeCleaner`. This architecture ensures secure, reliable translation of natural language to executable Python and SQL code.

For detailed information about specific components, see [Code Generation and Validation](#5.1), [Memory and Conversation Management](#5.2), and [Vector Stores and Training](#5.3).

## DataFrame Serialization for LLMs

The NLP pipeline begins with `DataframeSerializer`, which converts DataFrame objects into a structured text format that LLMs can understand and reason about. This serialization includes schema metadata, column information, and sample data.

### DataFrame Serialization Architecture

```mermaid
graph TD
    A["DataFrame"] --> B["DataframeSerializer.serialize()"]
    B --> C["_truncate_dataframe()"]
    C --> D["truncate_value()"]
    B --> E["Schema metadata extraction"]
    E --> F["table_name, description, columns"]
    B --> G["Sample data via df.head()"]
    G --> H["to_csv() conversion"]
    
    F --> I["<table> XML wrapper"]
    H --> I
    I --> J["Serialized string for LLM"]
    
    subgraph "Metadata Fields"
        K["dialect attribute"]
        L["table_name attribute"] 
        M["description attribute"]
        N["columns JSON"]
        O["dimensions attribute"]
    end
    
    F --> K
    F --> L
    F --> M
    F --> N
    F --> O
```

### Serialization Process

The `DataframeSerializer.serialize()` method creates LLM-consumable representations through several steps:

| Step | Method | Purpose |
|------|--------|---------|
| **Metadata Extraction** | `serialize()` | Extracts `schema.name`, `schema.description`, and column definitions |
| **Data Truncation** | `_truncate_dataframe()` | Limits string values to `MAX_COLUMN_TEXT_LENGTH` (200 chars) |
| **Value Processing** | `truncate_value()` | Converts JSON objects to strings and truncates long text |
| **CSV Generation** | `df.head().to_csv()` | Creates sample data in CSV format |
| **XML Wrapping** | `<table>` tags | Wraps everything in structured XML with attributes |

The output format follows this structure:
```xml
<table dialect="postgres" table_name="table_name" description="..." columns="[...]" dimensions="5x3">
column1,column2,column3
value1,value2,value3
...
</table>
```

Sources: [pandasai/helpers/dataframe_serializer.py:12-46](), [pandasai/helpers/dataframe_serializer.py:48-61]()

## LLM Abstraction Layer

The `LLM` base class provides a unified interface for different language model providers, handling code generation, extraction, and validation. The abstraction supports both direct LLM calls and structured code generation workflows.

### LLM Base Architecture

```mermaid
classDiagram
    class LLM {
        +Optional[str] last_prompt
        +Optional[str] api_key
        +call(instruction: BasePrompt, context: AgentState) str*
        +generate_code(instruction: BasePrompt, context: AgentState) str
        +_extract_code(response: str, separator: str) str
        +_polish_code(code: str) str
        +_is_python_code(string) bool
        +get_system_prompt(memory: Memory) Any
        +prepend_system_prompt(prompt: BasePrompt, memory: Memory)
    }
    
    class FakeLLM {
        +str _output
        +bool called
        +call(instruction: BasePrompt, context: AgentState) str
        +type() str
    }
    
    class GeneratePythonCodeWithSQLPrompt {
        +to_string() str
        +context: AgentState
        +output_type: str
    }
    
    class AgentState {
        +dfs: List[DataFrame]
        +config: Config
        +last_prompt_id: int
    }
    
    LLM <|-- FakeLLM
    LLM --> GeneratePythonCodeWithSQLPrompt : uses
    GeneratePythonCodeWithSQLPrompt --> AgentState : reads
```

### Code Generation Workflow

The `generate_code()` method orchestrates the complete code generation process:

1. **LLM Invocation**: Calls the abstract `call()` method with instruction prompts
2. **Code Extraction**: Uses `_extract_code()` to isolate code blocks from responses
3. **Code Polishing**: Applies `_polish_code()` to clean and standardize output
4. **Syntax Validation**: Employs `_is_python_code()` with `ast.parse()` for validation

Sources: [tests/unit_tests/prompts/test_sql_prompt.py:10-12](), [tests/unit_tests/prompts/test_sql_prompt.py:55-58]()

## Complete NLP Pipeline

The complete natural language processing pipeline integrates DataFrame serialization, LLM interaction, and code cleaning to produce safe, executable code from user queries.

### End-to-End Processing Flow

```mermaid
sequenceDiagram
    participant User
    participant Agent
    participant DataframeSerializer
    participant GeneratePythonCodeWithSQLPrompt
    participant LLM
    participant CodeCleaner
    participant CodeExecutor
    
    User->>Agent: "Natural language query"
    Agent->>DataframeSerializer: serialize(df, dialect="postgres")
    DataframeSerializer->>DataframeSerializer: _truncate_dataframe()
    DataframeSerializer-->>Agent: "<table>...</table>"
    
    Agent->>GeneratePythonCodeWithSQLPrompt: Create prompt with context
    GeneratePythonCodeWithSQLPrompt-->>Agent: Structured prompt
    
    Agent->>LLM: generate_code(prompt, context)
    LLM->>LLM: call() -> _extract_code() -> _polish_code()
    LLM-->>Agent: Raw Python/SQL code
    
    Agent->>CodeCleaner: clean_code(code)
    CodeCleaner->>CodeCleaner: _validate_and_make_table_name_case_sensitive()
    CodeCleaner->>CodeCleaner: _clean_sql_query()
    CodeCleaner->>CodeCleaner: _replace_output_filenames_with_temp_chart()
    CodeCleaner-->>Agent: Validated, secure code
    
    Agent->>CodeExecutor: execute(cleaned_code)
    CodeExecutor-->>Agent: Results
    Agent-->>User: Analysis results
```

### Prompt Generation System

The `GeneratePythonCodeWithSQLPrompt` class creates structured prompts that include:

- **Serialized DataFrames**: Using `DataframeSerializer` output in `<table>` tags
- **Available Functions**: SQL execution functions like `execute_sql_query()`
- **Output Type Templates**: Specific formatting requirements based on expected result type
- **Code Templates**: Initial Python structure with import statements and result declarations

The prompt system supports different output types with specific templates:

| Output Type | Template Example |
|-------------|------------------|
| `"string"` | `{ "type": "string", "value": f"Result: {value}" }` |
| `"number"` | `{ "type": "number", "value": 125 }` |
| `"dataframe"` | `{ "type": "dataframe", "value": pd.DataFrame({...}) }` |
| `"plot"` | `{ "type": "plot", "value": "temp_chart.png" }` |

Sources: [tests/unit_tests/prompts/test_sql_prompt.py:55-103](), [pandasai/helpers/dataframe_serializer.py:24-46]()

## Code Cleaning and Validation

The `CodeCleaner` class provides comprehensive code validation and security checks for LLM-generated code, ensuring safe execution while maintaining functionality.

### CodeCleaner Architecture

```mermaid
graph TD
    A["Raw LLM Code"] --> B["CodeCleaner.clean_code()"]
    B --> C["_replace_output_filenames_with_temp_chart()"]
    C --> D["Remove plt.show() calls"]
    D --> E["ast.parse() - Build AST"]
    E --> F["Iterate AST nodes"]
    
    F --> G["_check_direct_sql_func_def_exists()"]
    G --> H{"SQL function definition?"}
    H -->|Yes| I["Skip node (security)"]
    H -->|No| J["_validate_and_make_table_name_case_sensitive()"]
    
    J --> K["_clean_sql_query()"]
    K --> L["SQLParser.extract_table_names()"]
    L --> M["_replace_table_names()"]
    M --> N{"Table authorized?"}
    N -->|No| O["Raise MaliciousQueryError"]
    N -->|Yes| P["Update AST node"]
    
    P --> Q["astor.to_source()"]
    Q --> R["Clean, validated code"]
    
    I --> Q
```

### Security Validation Process

The `CodeCleaner` implements multiple security layers:

| Validation Type | Method | Purpose |
|----------------|--------|---------|
| **Function Filtering** | `_check_direct_sql_func_def_exists()` | Prevents redefinition of `execute_sql_query()` |
| **Table Authorization** | `_replace_table_names()` | Validates SQL table access against allowed tables |
| **SQL Sanitization** | `_clean_sql_query()` | Removes semicolons, validates table references |
| **File Path Security** | `_replace_output_filenames_with_temp_chart()` | Redirects file outputs to secure temp directories |

### SQL Query Processing

The SQL validation pipeline ensures queries only access authorized data sources:

```mermaid
flowchart LR
    A["SQL Query"] --> B["SQLParser.extract_table_names()"]
    B --> C["Table name list"]
    C --> D["Check against context.dfs"]
    D --> E{"All tables authorized?"}
    E -->|No| F["MaliciousQueryError"]
    E -->|Yes| G["Replace with case-sensitive names"]
    G --> H["Remove trailing semicolons"]
    H --> I["Validated SQL"]
```

The system maintains an `allowed_table_names` dictionary mapping table references to actual DataFrame schema names, preventing unauthorized data access.

Sources: [pandasai/core/code_generation/code_cleaning.py:17-26](), [pandasai/core/code_generation/code_cleaning.py:129-156](), [pandasai/core/code_generation/code_cleaning.py:53-64](), [tests/unit_tests/core/code_generation/test_code_cleaning.py:49-65]()

## Memory and System Prompt Integration

The NLP system integrates closely with PandasAI's memory system to maintain conversation context and generate appropriate system prompts for LLM interactions.

### System Prompt Generation

```mermaid
graph TD
    A["Memory"] --> B["get_system_prompt()"]
    B --> C["GenerateSystemMessagePrompt"]
    C --> D["System prompt string"]
    
    E["BasePrompt"] --> F["prepend_system_prompt()"]
    F --> G["Combined prompt"]
    
    A --> H["get_messages()"]
    H --> I["Previous conversation"]
    
    D --> F
    E --> F
    
    style C fill:#E6E6FA
    style G fill:#98FB98
```

The system provides two key methods for prompt management:

- **`get_system_prompt`**: Generates system-level instructions using `GenerateSystemMessagePrompt` with conversation memory
- **`prepend_system_prompt`**: Combines system prompts with user prompts for models without native chat history support

The `get_messages` method retrieves formatted conversation history from the memory system, enabling context-aware code generation across multiple interactions.

Sources: [pandasai/llm/base.py:122-145]()

## Error Handling and Exceptions

The NLP system includes comprehensive error handling for common failure modes in natural language to code translation.

### Exception Types

| Exception | Trigger Condition | Source Method |
|-----------|-------------------|---------------|
| `NoCodeFoundError` | Invalid Python code after extraction | `_extract_code` |
| `APIKeyNotFoundError` | Missing LLM type implementation | `type` property |
| `MethodNotImplementedError` | Abstract method not implemented | `call` method |

The system uses Python's AST parser as the final validation step, ensuring that only syntactically correct Python code is returned from the generation pipeline. This prevents downstream execution errors and provides clear feedback when code generation fails.

Sources: [pandasai/llm/base.py:12-16](), [pandasai/llm/base.py:117-118](), [pandasai/llm/base.py:156-159]()

---

# Page: Code Generation and Validation

# Code Generation and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pandasai/core/code_generation/code_cleaning.py](pandasai/core/code_generation/code_cleaning.py)
- [pandasai/core/prompts/templates/correct_execute_sql_query_usage_error_prompt.tmpl](pandasai/core/prompts/templates/correct_execute_sql_query_usage_error_prompt.tmpl)
- [pandasai/core/prompts/templates/correct_output_type_error_prompt.tmpl](pandasai/core/prompts/templates/correct_output_type_error_prompt.tmpl)
- [pandasai/core/prompts/templates/generate_python_code_with_sql.tmpl](pandasai/core/prompts/templates/generate_python_code_with_sql.tmpl)
- [pandasai/core/prompts/templates/shared/dataframe.tmpl](pandasai/core/prompts/templates/shared/dataframe.tmpl)
- [pandasai/helpers/__init__.py](pandasai/helpers/__init__.py)
- [pandasai/helpers/dataframe_serializer.py](pandasai/helpers/dataframe_serializer.py)
- [tests/unit_tests/core/code_generation/test_code_cleaning.py](tests/unit_tests/core/code_generation/test_code_cleaning.py)
- [tests/unit_tests/helpers/test_dataframe_serializer.py](tests/unit_tests/helpers/test_dataframe_serializer.py)
- [tests/unit_tests/helpers/test_folder.py](tests/unit_tests/helpers/test_folder.py)
- [tests/unit_tests/prompts/test_sql_prompt.py](tests/unit_tests/prompts/test_sql_prompt.py)

</details>



This document describes the system responsible for translating natural language queries into executable Python code, including the validation, cleaning, and security mechanisms that ensure the generated code is safe and correct. The system handles both direct Python code generation and SQL-based data querying through Python wrappers.

For information about the LLM interface and prompt orchestration, see [LLM Interface](#3.3). For memory and conversation management, see [Memory and Conversation Management](#5.2).

## Code Generation Pipeline

The code generation process transforms natural language queries into executable Python code through a multi-stage pipeline involving prompt construction, LLM interaction, and code validation.

### Code Generation Flow

```mermaid
flowchart TB
    NLQuery["Natural Language Query"]
    DataframeSerializer["DataframeSerializer.serialize()"]
    PromptTemplate["Jinja2 Templates<br/>(generate_python_code_with_sql.tmpl)"]
    LLMCall["LLM API Call"]
    RawCode["Raw Generated Code"]
    CodeCleanerClean["CodeCleaner.clean_code()"]
    ValidatedCode["Validated Python Code"]
    CodeExecutor["CodeExecutor.execute()"]
    
    NLQuery --> DataframeSerializer
    DataframeSerializer --> PromptTemplate
    PromptTemplate --> LLMCall
    LLMCall --> RawCode
    RawCode --> CodeCleanerClean
    CodeCleanerClean --> ValidatedCode
    ValidatedCode --> CodeExecutor
    
    subgraph "CodeCleaner Methods"
        CleanSQL["_clean_sql_query()"]
        ValidateTableNames["_validate_and_make_table_name_case_sensitive()"]
        ReplaceFilenames["_replace_output_filenames_with_temp_chart()"]
        ASTModule["ast.parse() + astor.to_source()"]
    end
    
    CodeCleanerClean --> CleanSQL
    CodeCleanerClean --> ValidateTableNames
    CodeCleanerClean --> ReplaceFilenames
    CodeCleanerClean --> ASTModule
```

Sources: [pandasai/core/code_generation/code_cleaning.py:129-156](), [pandasai/helpers/dataframe_serializer.py:12-46]()

### Prompt Template System

The system uses Jinja2 templates to construct structured prompts that provide context and constraints for code generation:

| Template | Purpose | Key Features |
|----------|---------|--------------|
| `generate_python_code_with_sql.tmpl` | SQL-based queries | Includes `execute_sql_query()` function, table schemas |
| `correct_execute_sql_query_usage_error_prompt.tmpl` | SQL error correction | Error-specific feedback and correction |
| `correct_output_type_error_prompt.tmpl` | Output type validation | Type-specific validation and correction |
| `shared/dataframe.tmpl` | DataFrame context | Standardized DataFrame serialization |

Sources: [pandasai/core/prompts/templates/generate_python_code_with_sql.tmpl:1-34](), [pandasai/core/prompts/templates/shared/dataframe.tmpl:1-2]()

## Code Cleaning and Validation

The `CodeCleaner` class implements comprehensive code validation and sanitization through Abstract Syntax Tree (AST) analysis and transformation.

### CodeCleaner Architecture

```mermaid
classDiagram
    class CodeCleaner {
        +AgentState context
        +__init__(context: AgentState)
        +clean_code(code: str) str
        +_check_direct_sql_func_def_exists(node: ast.AST) bool
        +_replace_table_names(sql_query: str, table_names: list, allowed_table_names: dict) str
        +_clean_sql_query(sql_query: str) str
        +_validate_and_make_table_name_case_sensitive(node: ast.AST) ast.AST
        +_replace_output_filenames_with_temp_chart(code: str) str
        +get_target_names(targets) tuple
        +check_is_df_declaration(node: ast.AST) bool
    }
    
    class AgentState {
        +list dfs
        +Config config
        +Logger logger
        +str last_prompt_id
    }
    
    class SQLParser {
        +extract_table_names(sql_query: str, dialect: str) list
    }
    
    class MaliciousQueryError {
        <<exception>>
        +str message
    }
    
    class astor {
        +to_source(tree: ast.Module) str
    }
    
    class ast {
        +parse(code: str) ast.Module
        +AST
        +FunctionDef
        +Assign
    }
    
    CodeCleaner --> AgentState
    CodeCleaner --> SQLParser
    CodeCleaner --> MaliciousQueryError
    CodeCleaner --> astor
    CodeCleaner --> ast
```

Sources: [pandasai/core/code_generation/code_cleaning.py:17-26](), [pandasai/core/code_generation/code_cleaning.py:129-156](), [pandasai/query_builders/sql_parser.py]()

### Validation Components

The code cleaning process includes several critical validation steps:

1. **SQL Query Validation**: Validates table names against authorized DataFrames
2. **AST Transformation**: Removes dangerous code constructs and validates function calls
3. **File Path Sanitization**: Replaces output filenames with secure temporary paths
4. **Import Validation**: Ensures only safe imports are used

### Code Validation Sequence

```mermaid
sequenceDiagram
    participant RawCode as "Raw Generated Code"
    participant CodeCleaner as "CodeCleaner"
    participant ASTModule as "ast.parse()"
    participant SQLParser as "SQLParser.extract_table_names()"
    participant AgentState as "AgentState.dfs"
    participant Astor as "astor.to_source()"
    
    RawCode->>CodeCleaner: clean_code(code)
    CodeCleaner->>CodeCleaner: _replace_output_filenames_with_temp_chart()
    Note over CodeCleaner: Replace plt.show() calls
    CodeCleaner->>ASTModule: ast.parse(code)
    ASTModule-->>CodeCleaner: ast.Module tree
    
    loop For each node in tree.body
        CodeCleaner->>CodeCleaner: _check_direct_sql_func_def_exists(node)
        Note over CodeCleaner: Skip execute_sql_query function definitions
        CodeCleaner->>CodeCleaner: _validate_and_make_table_name_case_sensitive(node)
        CodeCleaner->>SQLParser: extract_table_names(sql_query, dialect)
        SQLParser-->>CodeCleaner: table_names list
        CodeCleaner->>AgentState: Check against context.dfs
        AgentState-->>CodeCleaner: authorized table names dict
        alt Unauthorized table found
            CodeCleaner->>CodeCleaner: raise MaliciousQueryError
        end
    end
    
    CodeCleaner->>Astor: astor.to_source(new_tree)
    Astor-->>CodeCleaner: clean source code
    CodeCleaner-->>RawCode: Validated Python code
```

Sources: [pandasai/core/code_generation/code_cleaning.py:129-156](), [pandasai/core/code_generation/code_cleaning.py:66-101]()

Sources: [pandasai/core/code_generation/code_cleaning.py:128-156](), [pandasai/core/code_generation/code_cleaning.py:53-63]()

## DataFrame Serialization

The `DataframeSerializer` converts DataFrame objects into structured text representations suitable for LLM prompts, including schema information and sample data.

### DataFrame Serialization Process

```mermaid
flowchart LR
    PandasAIDataFrame["pandasai.DataFrame"]
    SerializeMethod["DataframeSerializer.serialize()"]
    DFSchema["df.schema"]
    DFHead["df.head()"]
    TruncateMethod["_truncate_dataframe()"]
    TableXML["<table> XML format"]
    
    PandasAIDataFrame --> SerializeMethod
    SerializeMethod --> DFSchema
    SerializeMethod --> DFHead
    DFHead --> TruncateMethod
    DFSchema --> TableXML
    TruncateMethod --> TableXML
    
    subgraph "Schema Attributes"
        SchemaName["df.schema.name"]
        SchemaDescription["df.schema.description"]  
        SchemaColumns["df.schema.columns"]
        DFDimensions["df.rows_count x df.columns_count"]
    end
    
    subgraph "Truncation Logic"
        MaxLength["MAX_COLUMN_TEXT_LENGTH = 200"]
        TruncateValue["truncate_value()"]
        JSONDumps["json.dumps()"]
    end
    
    DFSchema --> SchemaName
    DFSchema --> SchemaDescription
    DFSchema --> SchemaColumns
    SerializeMethod --> DFDimensions
    TruncateMethod --> MaxLength
    TruncateMethod --> TruncateValue
    TruncateMethod --> JSONDumps
```

Sources: [pandasai/helpers/dataframe_serializer.py:12-46](), [pandasai/helpers/dataframe_serializer.py:48-60]()

### Serialization Output Format

The `DataframeSerializer.serialize()` method produces structured XML-like output with comprehensive metadata:

```xml
<table dialect="postgres" table_name="table_6c30b42101939c7bdf95f4c1052d615c" 
       columns="[{"name": "A", "type": "integer", "description": null, "expression": null, "alias": null}]" 
       dimensions="3x2">
A,B
1,4
2,5
3,6
</table>
```

The serialization process includes:

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| `MAX_COLUMN_TEXT_LENGTH` | 200 characters | Truncates long text values with "…" |
| `df.head()` | Sample rows | Provides data preview for LLM context |
| `json.dumps()` | Column metadata | Serializes schema information |
| CSV format | `to_csv(index=False)` | Provides readable data structure |

Sources: [pandasai/helpers/dataframe_serializer.py:24-46](), [tests/unit_tests/helpers/test_dataframe_serializer.py:8-16]()

## SQL Query Processing

The system includes specialized handling for SQL-based queries, with security measures to prevent malicious queries and ensure proper table name resolution.

### SQL Validation Components

| Component | Function | Security Feature |
|-----------|----------|------------------|
| `_clean_sql_query()` | Removes semicolons, validates table names | Prevents SQL injection |
| `_replace_table_names()` | Maps query tables to authorized DataFrames | Access control |
| `SQLParser.extract_table_names()` | Parses SQL to identify referenced tables | Query analysis |
| `MaliciousQueryError` | Raises exceptions for unauthorized queries | Security enforcement |

```mermaid
flowchart TB
    SQLQuery["SQL Query String"]
    ExtractTables["SQLParser.extract_table_names()"]
    TableNames["Extracted Table Names"]
    AuthorizedTables["context.dfs authorized tables"]
    ValidateAccess["_replace_table_names()"]
    CleanQuery["_clean_sql_query()"]
    ValidatedSQL["Validated SQL Query"]
    
    SQLQuery --> ExtractTables
    ExtractTables --> TableNames
    TableNames --> ValidateAccess
    AuthorizedTables --> ValidateAccess
    ValidateAccess --> CleanQuery
    CleanQuery --> ValidatedSQL
    
    ValidateAccess -->|Unauthorized table| MaliciousQueryError["MaliciousQueryError"]
```

Sources: [pandasai/core/code_generation/code_cleaning.py:53-63](), [pandasai/core/code_generation/code_cleaning.py:33-51]()

## Security Considerations

The code generation system implements multiple security layers to prevent malicious code execution:

### Security Mechanisms

1. **SQL Injection Prevention**: Table name validation against authorized DataFrames
2. **File System Protection**: Output path sanitization and temporary file usage
3. **Function Call Validation**: AST-level analysis of function definitions and calls
4. **Import Restrictions**: Validation of imported modules and functions

### Chart Output Security

The `_replace_output_filenames_with_temp_chart()` method automatically replaces user-specified output filenames with secure temporary paths:

```python
# Original generated code
plt.savefig("user_specified.png")

# After _replace_output_filenames_with_temp_chart()
plt.savefig("exports\\charts\\temp_chart_{uuid4}.png")
```

The implementation uses:

| Component | Function | Security Benefit |
|-----------|----------|------------------|
| `uuid.uuid4()` | Generate unique identifier | Prevents filename collisions |
| `DEFAULT_CHART_DIRECTORY` | "exports/charts/" | Sandboxed output location |
| `re.sub()` with regex pattern | `r"""(['"])([^'"]*\.png)\1"""` | Replaces all .png references |
| Path escaping | `chart_path.replace("\\", "\\\\")` | Handles Windows path separators |

Sources: [pandasai/core/code_generation/code_cleaning.py:158-169](), [pandasai/constants.py:DEFAULT_CHART_DIRECTORY]()

## Integration with Agent System

The code generation and validation system integrates tightly with the Agent system through the `AgentState` context, providing access to:

- **DataFrame Registry**: Available DataFrames for query validation
- **Configuration**: Security settings and execution parameters  
- **Logging**: Audit trail for code generation and validation events
- **Memory System**: Conversation history for context-aware code generation

Sources: [pandasai/agent/state.py](), [pandasai/core/code_generation/code_cleaning.py:18-25]()

---

# Page: Memory and Conversation Management

# Memory and Conversation Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pandasai/helpers/memory.py](pandasai/helpers/memory.py)

</details>



This document covers the conversation memory system in PandasAI, which maintains conversation history and context to enable follow-up questions and contextual interactions. The memory system stores user queries and AI responses, manages conversation length limits, and formats conversations for different LLM providers.

For information about the Agent system that uses this memory, see [Agent System](#3.2). For details about code generation and validation that processes the conversation context, see [Code Generation and Validation](#5.1).

## Purpose and Architecture

The memory system is implemented through the `Memory` class, which provides conversation storage, retrieval, and formatting capabilities. It maintains a configurable sliding window of recent conversation history to provide context for follow-up questions while managing memory usage.

### Memory System Architecture

```mermaid
graph TB
    subgraph "Conversation Flow"
        UserQuery["User Query"]
        AgentResponse["Agent Response"]
        FollowUp["Follow-up Query"]
    end
    
    subgraph "Memory Class"
        MemoryInit["Memory.__init__()"]
        AddMethod["Memory.add()"]
        MessagesStore["_messages: list"]
        MemorySize["_memory_size: int"]
        AgentDesc["agent_description: str"]
    end
    
    subgraph "Retrieval Methods"
        GetMessages["get_messages()"]
        GetConversation["get_conversation()"]
        GetPrevious["get_previous_conversation()"]
        GetLast["get_last_message()"]
    end
    
    subgraph "Formatting Methods"
        ToJSON["to_json()"]
        ToOpenAI["to_openai_messages()"]
        Truncate["_truncate()"]
    end
    
    UserQuery --> AddMethod
    AgentResponse --> AddMethod
    FollowUp --> AddMethod
    
    AddMethod --> MessagesStore
    MemoryInit --> MemorySize
    MemoryInit --> AgentDesc
    
    MessagesStore --> GetMessages
    GetMessages --> GetConversation
    GetMessages --> GetPrevious
    GetMessages --> GetLast
    
    GetMessages --> ToJSON
    GetMessages --> ToOpenAI
    GetMessages --> Truncate
    
    ToOpenAI --> LLMProviders["LLM Providers"]
    ToJSON --> APIResponses["API Responses"]
```

**Sources:** [pandasai/helpers/memory.py:1-106]()

## Message Storage and Structure

The `Memory` class stores conversations as a list of message dictionaries, where each message contains the content and a flag indicating whether it originated from the user or the AI assistant.

### Message Format

Each message in the `_messages` list follows this structure:

| Field | Type | Description |
|-------|------|-------------|
| `message` | `str` | The actual message content |
| `is_user` | `bool` | `True` for user queries, `False` for AI responses |

### Core Storage Operations

The memory system provides these fundamental operations:

- **`add(message: str, is_user: bool)`** - Adds a new message to the conversation history
- **`count()`** - Returns the total number of messages stored
- **`all()`** - Returns the complete list of messages
- **`last()`** - Returns the most recent message
- **`clear()`** - Removes all messages from memory

**Sources:** [pandasai/helpers/memory.py:19-26](), [pandasai/helpers/memory.py:28-29](), [pandasai/helpers/memory.py:100-101]()

## Conversation Retrieval and Formatting

The memory system provides multiple methods to retrieve and format conversation history for different use cases, including LLM prompting and API responses.

### Conversation Formatting Pipeline

```mermaid
graph LR
    subgraph "Raw Storage"
        RawMessages["_messages: list[dict]"]
    end
    
    subgraph "Retrieval Layer"
        GetMessages["get_messages(limit)"]
        MemorySize["_memory_size limit"]
        Slice["messages[-limit:]"]
    end
    
    subgraph "Format Processing"
        TruncateMethod["_truncate(max_length=100)"]
        QueryFormat["### QUERY format"]
        AnswerFormat["### ANSWER format"]
    end
    
    subgraph "Output Formats"
        GetConversation["get_conversation()"]
        ToOpenAI["to_openai_messages()"]
        ToJSON["to_json()"]
        GetPrevious["get_previous_conversation()"]
        GetLast["get_last_message()"]
    end
    
    subgraph "Consumer Systems"
        LLMPrompts["LLM Prompts"]
        APIResponses["API Responses"]
        ConversationContext["Conversation Context"]
    end
    
    RawMessages --> GetMessages
    MemorySize --> GetMessages
    GetMessages --> Slice
    
    Slice --> TruncateMethod
    Slice --> QueryFormat
    Slice --> AnswerFormat
    
    TruncateMethod --> GetConversation
    QueryFormat --> GetConversation
    AnswerFormat --> GetConversation
    
    GetConversation --> ConversationContext
    ToOpenAI --> LLMPrompts
    ToJSON --> APIResponses
    GetPrevious --> ConversationContext
    GetLast --> ConversationContext
```

**Sources:** [pandasai/helpers/memory.py:39-71](), [pandasai/helpers/memory.py:81-98](), [pandasai/helpers/memory.py:72-79]()

### Message Truncation

Long AI responses are automatically truncated to prevent overwhelming the conversation context. The `_truncate()` method limits messages to 100 characters by default, appending "..." to indicate truncation.

**Sources:** [pandasai/helpers/memory.py:31-37]()

## Memory Size Management

The memory system implements a sliding window approach to manage conversation history, keeping only the most recent messages within the configured `memory_size` limit.

### Memory Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `memory_size` | `int` | `1` | Maximum number of message pairs to retain |
| `agent_description` | `str` | `None` | System prompt for the agent |

### Memory Retrieval Patterns

The system provides several patterns for accessing conversation history:

- **Current conversation** - `get_conversation()` returns the last N message pairs
- **Previous context** - `get_previous_conversation()` excludes the most recent message
- **Last message only** - `get_last_message()` returns just the most recent entry

**Sources:** [pandasai/helpers/memory.py:12-17](), [pandasai/helpers/memory.py:51-71]()

## LLM Provider Integration

The memory system formats conversations appropriately for different LLM providers, particularly OpenAI's message format requirements.

### OpenAI Message Format

The `to_openai_messages()` method converts the internal message format to OpenAI's expected structure:

1. **System message** - Added first if `agent_description` is configured
2. **User messages** - Role: "user", Content: user query
3. **Assistant messages** - Role: "assistant", Content: AI response

### JSON Export Format

The `to_json()` method provides a generic JSON representation suitable for API responses and debugging, using "user" and "assistant" roles without OpenAI-specific formatting.

**Sources:** [pandasai/helpers/memory.py:81-98](), [pandasai/helpers/memory.py:72-79]()

## Integration Points

The `Memory` class integrates with the broader PandasAI system through:

- **Agent system** - Agents use memory to maintain conversation context across multiple queries
- **LLM providers** - Memory formats conversations appropriately for different LLM APIs
- **Code generation** - Previous conversation context informs code generation decisions
- **Error handling** - Conversation history helps with error recovery and retry logic

The memory size property is accessible via the `size` property, allowing other system components to understand the current memory configuration.

**Sources:** [pandasai/helpers/memory.py:103-105]()

---

# Page: Vector Stores and Training

# Vector Stores and Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pandasai/vectorstores/__init__.py](pandasai/vectorstores/__init__.py)
- [pandasai/vectorstores/vectorstore.py](pandasai/vectorstores/vectorstore.py)

</details>



This document covers the vector store system in PandasAI, which provides persistent storage and retrieval capabilities for training data and knowledge base management. The vector store system enables the framework to store question-answer pairs, documentation, and other training materials that can be retrieved to improve code generation through few-shot learning and contextual examples.

For information about conversation memory and context management during active sessions, see [Memory and Conversation Management](#5.2). For details about the AI code generation pipeline that utilizes vector store data, see [Code Generation and Validation](#5.1).

## Purpose and Architecture

The vector store system serves as a knowledge repository that enhances PandasAI's ability to generate accurate code by providing relevant examples and documentation during the generation process. The system is designed around an abstract interface that can be implemented by various vector database backends.

### Vector Store Interface Design

```mermaid
graph TB
    subgraph "Abstract Interface"
        VectorStore["VectorStore (ABC)"]
    end
    
    subgraph "Core Operations"
        AddQA["add_question_answer()"]
        AddDocs["add_docs()"]
        UpdateQA["update_question_answer()"]
        UpdateDocs["update_docs()"]
        DeleteQA["delete_question_and_answers()"]
        DeleteDocs["delete_docs()"]
    end
    
    subgraph "Retrieval Operations"
        GetRelevantQA["get_relevant_question_answers()"]
        GetRelevantDocs["get_relevant_docs()"]
        GetQAById["get_relevant_question_answers_by_id()"]
        GetDocsById["get_relevant_docs_by_id()"]
        GetQADocuments["get_relevant_qa_documents()"]
        GetDocsDocuments["get_relevant_docs_documents()"]
    end
    
    subgraph "Utility Operations"
        FormatQA["_format_qa()"]
        DeleteCollection["delete_collection()"]
    end
    
    VectorStore --> AddQA
    VectorStore --> AddDocs
    VectorStore --> UpdateQA
    VectorStore --> UpdateDocs
    VectorStore --> DeleteQA
    VectorStore --> DeleteDocs
    VectorStore --> GetRelevantQA
    VectorStore --> GetRelevantDocs
    VectorStore --> GetQAById
    VectorStore --> GetDocsById
    VectorStore --> GetQADocuments
    VectorStore --> GetDocsDocuments
    VectorStore --> FormatQA
    VectorStore --> DeleteCollection
```

Sources: [pandasai/vectorstores/vectorstore.py:1-180]()

## Data Types and Storage

The vector store system manages two primary types of training data that serve different purposes in the code generation pipeline.

### Question-Answer Pairs

Question-answer pairs represent successful query-to-code mappings that can be used as examples during code generation. These pairs consist of natural language questions and their corresponding generated Python or SQL code.

| Component | Description | Method |
|-----------|-------------|---------|
| Queries | Natural language questions from users | `add_question_answer()` |
| Codes | Generated Python/SQL code that solved the query | `add_question_answer()` |
| Metadata | Additional context about the Q&A pair | Optional parameter |
| IDs | Unique identifiers for retrieval and updates | Optional parameter |

### Documentation Storage

The system also stores general documentation and reference materials that provide context for code generation beyond specific examples.

| Component | Description | Method |
|-----------|-------------|---------|
| Documents | Text documentation, API references, examples | `add_docs()` |
| Metadata | Document categorization and tagging | Optional parameter |
| IDs | Unique identifiers for document management | Optional parameter |

Sources: [pandasai/vectorstores/vectorstore.py:9-49]()

## CRUD Operations

The vector store interface defines comprehensive create, read, update, and delete operations for managing training data throughout the system lifecycle.

### Data Addition and Updates

```mermaid
graph LR
    subgraph "Addition Flow"
        NewQA["New Q&A Pairs"] --> AddQAMethod["add_question_answer()"]
        NewDocs["New Documents"] --> AddDocsMethod["add_docs()"]
        AddQAMethod --> QAStorage["Q&A Storage"]
        AddDocsMethod --> DocsStorage["Document Storage"]
    end
    
    subgraph "Update Flow"
        ExistingQA["Existing Q&A"] --> UpdateQAMethod["update_question_answer()"]
        ExistingDocs["Existing Docs"] --> UpdateDocsMethod["update_docs()"]
        UpdateQAMethod --> QAStorage
        UpdateDocsMethod --> DocsStorage
    end
    
    subgraph "Deletion Flow"
        QAIDs["Q&A IDs"] --> DeleteQAMethod["delete_question_and_answers()"]
        DocIDs["Document IDs"] --> DeleteDocsMethod["delete_docs()"]
        CollectionName["Collection Name"] --> DeleteCollectionMethod["delete_collection()"]
    end
```

### Key Method Signatures

The abstract interface defines the following core methods for data management:

- `add_question_answer(queries, codes, ids, metadatas)` - Add new question-answer training pairs [pandasai/vectorstores/vectorstore.py:9-29]()
- `add_docs(docs, ids, metadatas)` - Add documentation to the knowledge base [pandasai/vectorstores/vectorstore.py:32-49]()
- `update_question_answer(ids, queries, codes, metadatas)` - Update existing Q&A pairs [pandasai/vectorstores/vectorstore.py:51-69]()
- `delete_question_and_answers(ids)` - Remove Q&A pairs by ID [pandasai/vectorstores/vectorstore.py:90-104]()

Sources: [pandasai/vectorstores/vectorstore.py:9-116]()

## Retrieval and Search

The vector store system provides sophisticated retrieval capabilities that enable the framework to find relevant examples and documentation based on semantic similarity to incoming queries.

### Similarity-Based Retrieval

```mermaid
graph TB
    subgraph "Query Processing"
        UserQuery["User Query"] --> SimilaritySearch["Similarity Search"]
    end
    
    subgraph "Retrieval Methods"
        SimilaritySearch --> GetRelevantQA["get_relevant_question_answers()"]
        SimilaritySearch --> GetRelevantDocs["get_relevant_docs()"]
        SimilaritySearch --> GetQADocuments["get_relevant_qa_documents()"]
        SimilaritySearch --> GetDocsDocuments["get_relevant_docs_documents()"]
    end
    
    subgraph "ID-Based Retrieval"
        SpecificIDs["Known IDs"] --> GetQAById["get_relevant_question_answers_by_id()"]
        SpecificIDs --> GetDocsById["get_relevant_docs_by_id()"]
    end
    
    subgraph "Results"
        GetRelevantQA --> QAResults["Q&A Results with Metadata"]
        GetRelevantDocs --> DocsResults["Document Results with Metadata"]
        GetQADocuments --> QATexts["Q&A Text Only"]
        GetDocsDocuments --> DocsTexts["Document Text Only"]
        GetQAById --> QAByIdResults["Specific Q&A Results"]
        GetDocsById --> DocsByIdResults["Specific Document Results"]
    end
```

### Retrieval Method Types

The interface provides multiple retrieval patterns optimized for different use cases:

| Method | Return Type | Use Case |
|--------|-------------|----------|
| `get_relevant_question_answers()` | `List[dict]` | Full Q&A objects with metadata |
| `get_relevant_docs()` | `List[dict]` | Full document objects with metadata |
| `get_relevant_qa_documents()` | `List[str]` | Q&A text content only |
| `get_relevant_docs_documents()` | `List[str]` | Document text content only |
| `get_relevant_question_answers_by_id()` | `List[dict]` | Specific Q&A by ID |
| `get_relevant_docs_by_id()` | `List[dict]` | Specific documents by ID |

Sources: [pandasai/vectorstores/vectorstore.py:128-155](), [pandasai/vectorstores/vectorstore.py:157-176]()

## Question-Answer Formatting

The vector store includes a standardized formatting mechanism for question-answer pairs that ensures consistent representation across different storage backends.

### Format Structure

The `_format_qa()` method provides a standard format for combining queries and code responses:

```
Q: {query}
A: {code}
```

This formatting convention ensures that question-answer pairs are stored and retrieved in a consistent structure that can be easily parsed by the LLM during few-shot learning scenarios.

Sources: [pandasai/vectorstores/vectorstore.py:178-179]()

## Integration with PandasAI System

The vector store system integrates with the broader PandasAI architecture to enhance code generation through contextual examples and documentation retrieval.

```mermaid
graph TB
    subgraph "User Interaction"
        UserQuery["User Query"]
    end
    
    subgraph "Agent System"
        Agent["Agent"]
        Memory["Conversation Memory"]
    end
    
    subgraph "Vector Store System"
        VectorStore["VectorStore Interface"]
        QAStorage["Q&A Pairs Storage"]
        DocsStorage["Documentation Storage"]
    end
    
    subgraph "LLM Integration"
        PromptGen["Prompt Generation"]
        LLM["Language Model"]
        CodeGen["Generated Code"]
    end
    
    subgraph "Execution & Learning"
        CodeExec["Code Execution"]
        Success["Successful Execution"]
        NewTraining["New Training Data"]
    end
    
    UserQuery --> Agent
    Agent --> Memory
    Agent --> VectorStore
    
    VectorStore --> QAStorage
    VectorStore --> DocsStorage
    
    QAStorage --> PromptGen
    DocsStorage --> PromptGen
    Memory --> PromptGen
    
    PromptGen --> LLM
    LLM --> CodeGen
    CodeGen --> CodeExec
    
    CodeExec --> Success
    Success --> NewTraining
    NewTraining --> VectorStore
```

### Training Data Lifecycle

1. **Query Processing**: When a user submits a query, the system searches the vector store for relevant examples
2. **Context Enhancement**: Retrieved Q&A pairs and documentation are included in the LLM prompt
3. **Code Generation**: The LLM generates code using the provided context and examples
4. **Execution Feedback**: Successful query-code pairs are added back to the vector store as new training data
5. **Continuous Learning**: The system continuously builds its knowledge base through successful interactions

Sources: [pandasai/vectorstores/vectorstore.py:1-180](), [pandasai/vectorstores/__init__.py:1-8]()

---

# Page: Configuration and Error Handling

# Configuration and Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pandasai/exceptions.py](pandasai/exceptions.py)
- [pandasai/llm/__init__.py](pandasai/llm/__init__.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This page covers PandasAI's configuration management system and comprehensive error handling mechanisms. The configuration system manages global settings, agent-specific configuration, API key management, and system defaults. The error handling system provides detailed exception types for different failure scenarios, enabling robust error recovery and debugging.

For information about agent state management beyond configuration, see [Agent System](#3.2). For LLM-specific configuration details, see [LLM Integration](#3.3).

## System Overview

PandasAI implements a dual-layer system for configuration management and error handling. The configuration layer manages runtime settings and component initialization, while the exception system provides detailed error categorization and recovery mechanisms.

### Configuration and Error Handling Architecture

```mermaid
graph TD
    subgraph "Configuration Layer"
        ConfigManager["ConfigManager<br/>Global Singleton"]
        Config["Config<br/>Pydantic Model"]
        APIKeyManager["APIKeyManager<br/>PANDASAI_API_KEY"]
        FileManager["DefaultFileManager<br/>File Operations"]
    end
    
    subgraph "Error Handling Layer"
        BaseExceptions["Core Exceptions<br/>InvalidRequestError<br/>APIKeyNotFoundError<br/>LLMNotFoundError"]
        SecurityExceptions["Security Exceptions<br/>BadImportError<br/>MaliciousQueryError<br/>MaliciousCodeGenerated"]
        ExecutionExceptions["Execution Exceptions<br/>NoCodeFoundError<br/>CodeExecutionError<br/>ExecuteSQLQueryNotUsed"]
        DataExceptions["Data Exceptions<br/>InvalidDataSourceType<br/>DatasetNotFound<br/>LazyLoadError"]
    end
    
    subgraph "Integration Points"
        AgentState["AgentState<br/>_config property"]
        Pipeline["Pipeline Execution<br/>Error Recovery"]
        LLMLayer["LLM Integration<br/>UnsupportedModelError"]
    end
    
    ConfigManager --> Config
    Config --> APIKeyManager
    Config --> FileManager
    
    AgentState --> ConfigManager
    Pipeline --> BaseExceptions
    Pipeline --> SecurityExceptions
    Pipeline --> ExecutionExceptions
    LLMLayer --> BaseExceptions
    
    BaseExceptions --> Pipeline
    SecurityExceptions --> Pipeline
    ExecutionExceptions --> Pipeline
    DataExceptions --> Pipeline
```

Sources: [pandasai/config.py:11-79](), [pandasai/exceptions.py:1-293](), [pandasai/agent/state.py:23-129]()

## Configuration Management

The configuration system uses a layered approach with global defaults that can be overridden at the agent level. The system automatically handles LLM initialization and API key management.

### Configuration Hierarchy

```mermaid
graph TD
    subgraph "Environment Integration"
        EnvVars["PANDASAI_API_KEY<br/>Environment Variable"]
        PyProject["pyproject.toml<br/>pai CLI Script"]
    end
    
    subgraph "Core Configuration"
        ConfigManager["ConfigManager<br/>_config: Config"]
        Config["Config<br/>save_logs: bool<br/>verbose: bool<br/>max_retries: int<br/>llm: Optional[LLM]"]
        APIKeyManager["APIKeyManager<br/>_api_key: Optional[str]"]
    end
    
    subgraph "Agent Integration"
        AgentState["AgentState<br/>_config: Optional[Config]"]
        ConfigProperty["config property<br/>Dynamic Resolution"]
    end
    
    EnvVars --> APIKeyManager
    PyProject --> CLICommand["pai CLI Command"]
    APIKeyManager --> ConfigManager
    ConfigManager --> Config
    AgentState --> ConfigProperty
    ConfigProperty --> Config
    ConfigManager -.->|"Fallback"| ConfigProperty
```

Sources: [pandasai/config.py:11-79](), [pandasai/agent/state.py:111-121](), [pyproject.toml:48-49]()

### Core Configuration Classes

The configuration system is built around three primary classes that manage different aspects of system behavior and initialization.

```mermaid
classDiagram
    class Config {
        +save_logs: bool = True
        +verbose: bool = False  
        +max_retries: int = 3
        +llm: Optional[LLM] = None
        +file_manager: FileManager
        +from_dict(config_dict: Dict) Config
    }
    
    class ConfigManager {
        -_config: Config
        +set(config_dict: Dict) None
        +get() Config
        +update(config_dict: Dict) None
        +validate_llm() None
    }
    
    class APIKeyManager {
        -_api_key: Optional[str]
        +set(api_key: str) None
        +get() Optional[str]
    }
    
    Config --> DefaultFileManager
    Config --> LLM
    ConfigManager --> Config
    APIKeyManager --> ConfigManager : "triggers validate_llm()"
```

| Configuration Field | Type | Default | Error Scenarios |
|---------------------|------|---------|-----------------|
| `save_logs` | `bool` | `True` | File permission errors |
| `verbose` | `bool` | `False` | Output redirection issues |
| `max_retries` | `int` | `3` | `InvalidConfigError` if < 0 |
| `llm` | `Optional[LLM]` | `None` | `LLMNotFoundError`, `UnsupportedModelError` |
| `file_manager` | `FileManager` | `DefaultFileManager()` | `InvalidWorkspacePathError` |

Sources: [pandasai/config.py:11-23](), [pandasai/config.py:25-66](), [pandasai/config.py:68-79](), [pandasai/exceptions.py:28-34](), [pandasai/exceptions.py:64-78](), [pandasai/exceptions.py:149-154]()

### Global Configuration Management

The `ConfigManager` implements a singleton pattern for global state management with automatic LLM initialization and error handling.

#### Configuration Lifecycle with Error Handling

```mermaid
sequenceDiagram
    participant Client
    participant ConfigManager
    participant Config
    participant BambooLLM
    participant Environment
    participant Exceptions
    
    Client->>ConfigManager: "set(config_dict)"
    ConfigManager->>Config: "from_dict(config_dict)"
    
    alt Invalid config format
        Config->>Exceptions: "raise InvalidConfigError"
        Exceptions-->>Client: "Configuration validation failed"
    else Valid config
        Config-->>ConfigManager: "Config instance"
        ConfigManager->>ConfigManager: "validate_llm()"
        ConfigManager->>Environment: "check PANDASAI_API_KEY"
        Environment-->>ConfigManager: "api_key or None"
        
        alt API key exists and llm is None
            ConfigManager->>BambooLLM: "initialize()"
            alt LLM initialization fails
                BambooLLM->>Exceptions: "raise APIKeyNotFoundError"
                Exceptions-->>Client: "API key validation failed"
            else Success
                BambooLLM-->>ConfigManager: "LLM instance"
            end
        else No API key or LLM exists
            alt No LLM available when needed
                ConfigManager->>Exceptions: "raise LLMNotFoundError"
                Exceptions-->>Client: "No LLM configured"
            end
        end
    end
    
    Client->>ConfigManager: "get()"
    ConfigManager-->>Client: "Config instance"
```

Sources: [pandasai/config.py:30-55](), [pandasai/config.py:57-66](), [pandasai/exceptions.py:19-25](), [pandasai/exceptions.py:28-34](), [pandasai/exceptions.py:149-154]()

### Agent-Level Configuration

The `AgentState` class manages agent-specific configuration with fallback to global settings and comprehensive error handling during initialization.

#### Agent Configuration Resolution with Error Handling

```mermaid
graph TD
    subgraph "AgentState Configuration Flow"
        AgentInit["AgentState.initialize()"]
        GetConfig["_get_config()"]
        CheckParam{"config parameter provided?"}
        UseGlobal["Use ConfigManager.get()"]
        ValidateDict{"Is dict?"}
        CheckAPIKey{"PANDASAI_API_KEY exists?"}
        AddBamboo["Add BambooLLM to dict"]
        CreateConfig["Config(**dict)"]
        HandleError["InvalidConfigError<br/>APIKeyNotFoundError"]
        ReturnConfig["Return Config instance"]
    end
    
    subgraph "Error Scenarios"
        ConfigError["InvalidConfigError"]
        APIError["APIKeyNotFoundError"] 
        LLMError["LLMNotFoundError"]
        WorkspaceError["InvalidWorkspacePathError"]
    end
    
    AgentInit --> GetConfig
    GetConfig --> CheckParam
    CheckParam -->|No| UseGlobal
    CheckParam -->|Yes| ValidateDict
    ValidateDict -->|No| ReturnConfig
    ValidateDict -->|Yes| CheckAPIKey
    CheckAPIKey -->|Yes| AddBamboo
    CheckAPIKey -->|No| CreateConfig
    AddBamboo --> CreateConfig
    CreateConfig --> ReturnConfig
    UseGlobal --> ReturnConfig
    
    CreateConfig -.->|"On failure"| HandleError
    HandleError --> ConfigError
    HandleError --> APIError
    HandleError --> LLMError
    HandleError --> WorkspaceError
```

Sources: [pandasai/agent/state.py:72-82](), [pandasai/agent/state.py:111-121](), [pandasai/exceptions.py:149-154](), [pandasai/exceptions.py:19-25](), [pandasai/exceptions.py:140-146]()

### API Key Management

The `APIKeyManager` handles secure API key storage with environment variable integration and comprehensive error handling for authentication scenarios.

#### API Key Operations with Error Handling

```mermaid
stateDiagram-v2
    [*] --> NoKey : "Initial State"
    NoKey --> KeySet : "set(api_key)"
    NoKey --> APIKeyError : "get() with no key"
    KeySet --> KeyRetrieved : "get()"
    KeyRetrieved --> KeySet : "set(new_key)"
    APIKeyError --> [*] : "PandasAIApiKeyError"
    
    state KeySet {
        [*] --> SetEnvVar : "PANDASAI_API_KEY"
        SetEnvVar --> SetInstanceVar : "_api_key"
        SetInstanceVar --> TriggerValidation : "ConfigManager.validate_llm()"
        TriggerValidation --> [*]
    }
    
    state KeyRetrieved {
        [*] --> CheckEnvVar : "os.environ.get()"
        CheckEnvVar --> ReturnKey : "if exists"
        CheckEnvVar --> ReturnInstance : "fallback to _api_key"
        ReturnKey --> [*]
        ReturnInstance --> [*]
    }
```

The `APIKeyManager` integrates with multiple error types for robust authentication handling:

| Error Type | Trigger Condition | Recovery Strategy |
|------------|-------------------|-------------------|
| `PandasAIApiKeyError` | Missing API key for remote services | Set `PANDASAI_API_KEY` environment variable |
| `APIKeyNotFoundError` | Invalid or expired API key | Re-authenticate with valid credentials |
| `PandasAIApiCallError` | API request failures | Retry with backoff or check network connectivity |

Sources: [pandasai/config.py:68-79](), [pandasai/exceptions.py:205-212](), [pandasai/exceptions.py:19-25](), [pandasai/exceptions.py:215-220]()

## Configuration Integration Points

### File Management Configuration

The configuration system integrates with the file management layer through the `file_manager` field, which defaults to `DefaultFileManager()`.

### Logger Integration

Agent initialization uses configuration values to set up logging behavior:

```mermaid
graph LR
    Config["Config<br/>save_logs, verbose"] --> Logger["Logger<br/>Initialization"]
    AgentState["AgentState"] --> Logger
    Logger --> FileSystem["File System<br/>Log Output"]
```

Sources: [pandasai/agent/state.py:61-63]()

### Chart Directory Configuration

The system automatically creates required directories during agent initialization, with the default chart directory managed through constants.

```mermaid
flowchart TD
    Configure["AgentState._configure()"]
    CreateFolder["Folder.create(DEFAULT_CHART_DIRECTORY)"]
    CheckExists{"Directory exists?"}
    CreateDir["Create directory with permissions"]
    Continue["Continue initialization"]
    
    Configure --> CreateFolder
    CreateFolder --> CheckExists
    CheckExists -->|No| CreateDir
    CheckExists -->|Yes| Continue
    CreateDir --> Continue
```

Sources: [pandasai/agent/state.py:67-70](), [pandasai/helpers/folder.py:15-27]()

## Configuration Validation and Error Handling

### Validation Flow

The configuration system includes validation logic that ensures proper initialization of required components, particularly LLM instances.

### Error Handling

Configuration errors are handled through:
- Pydantic validation for type checking
- Environment variable fallbacks
- Automatic component initialization
- Graceful degradation when optional components are unavailable

Sources: [pandasai/config.py:11-79](), [pandasai/agent/state.py:72-86]()

---

# Page: Configuration Management

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pandasai/agent/base.py](pandasai/agent/base.py)
- [pandasai/agent/state.py](pandasai/agent/state.py)
- [pandasai/config.py](pandasai/config.py)
- [pandasai/llm/__init__.py](pandasai/llm/__init__.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [tests/unit_tests/agent/test_agent.py](tests/unit_tests/agent/test_agent.py)
- [tests/unit_tests/test_config.py](tests/unit_tests/test_config.py)

</details>



This document covers the configuration management system in PandasAI, including global and local configuration handling, API key management, and integration with the agent system. Configuration management provides centralized control over system behavior, LLM settings, logging preferences, and execution parameters.

For information about LLM configuration and provider setup, see [LLM Integration](#3.3). For agent orchestration and state management, see [Agent System](#3.2).

## Configuration Architecture

PandasAI implements a hierarchical configuration system with global defaults and optional local overrides. The system centers around three main components: the `Config` model for validation, `ConfigManager` for global state, and `APIKeyManager` for credential handling.

```mermaid
classDiagram
    class Config {
        +save_logs: bool
        +verbose: bool
        +max_retries: int
        +llm: Optional[LLM]
        +file_manager: FileManager
        +from_dict(config: Dict) Config
    }
    
    class ConfigManager {
        -_config: Config
        +set(config_dict: Dict) None
        +get() Config
        +update(config_dict: Dict) None
    }
    
    class APIKeyManager {
        -_api_key: Optional[str]
        +set(api_key: str) None
        +get() Optional[str]
    }
    
    class AgentState {
        -_config: Union[Config, dict]
        +config: Config
        +_get_config(config) Config
        +_get_llm(llm) LLM
    }
    
    class Agent {
        -_state: AgentState
        +__init__(dfs, config, ...)
    }
    
    ConfigManager --> Config : manages
    AgentState --> Config : uses
    Agent --> AgentState : contains
    APIKeyManager --> "Environment Variables" : sets PANDABI_API_KEY
```

Sources: [pandasai/config.py:11-49](), [pandasai/agent/state.py:22-126](), [pandasai/agent/base.py:39-77]()

## Global Configuration Management

The `ConfigManager` class implements a singleton pattern to maintain global configuration state across the application. It provides three primary operations: setting complete configuration, getting current configuration, and updating specific values.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant CM as "ConfigManager"
    participant Config as "Config"
    
    App->>CM: set(config_dict)
    CM->>Config: from_dict(config_dict)
    Config-->>CM: Config instance
    CM->>CM: _config = Config instance
    
    App->>CM: get()
    CM-->>App: _config
    
    App->>CM: update(new_values)
    CM->>CM: current_config = _config.model_dump()
    CM->>CM: current_config.update(new_values)
    CM->>Config: from_dict(current_config)
    Config-->>CM: Updated Config instance
    CM->>CM: _config = Updated Config instance
```

The global configuration is accessed through `ConfigManager.get()` and can be modified using `ConfigManager.set()` for complete replacement or `ConfigManager.update()` for partial updates. The configuration persists throughout the application lifecycle.

Sources: [pandasai/config.py:25-49](), [tests/unit_tests/test_config.py:29-43]()

## Configuration Model and Validation

The `Config` class extends Pydantic's `BaseModel` to provide typed configuration with validation. It defines core system parameters including logging behavior, retry logic, LLM instances, and file management.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `save_logs` | `bool` | `True` | Enable/disable log file persistence |
| `verbose` | `bool` | `False` | Control detailed output during execution |
| `max_retries` | `int` | `3` | Maximum retry attempts for failed operations |
| `llm` | `Optional[LLM]` | `None` | Language model instance for code generation |
| `file_manager` | `FileManager` | `DefaultFileManager()` | File system interface |

The configuration uses `ConfigDict(arbitrary_types_allowed=True)` to support complex objects like LLM instances and file managers. Configuration can be created from dictionaries using the `from_dict()` class method, which validates all fields during instantiation.

Sources: [pandasai/config.py:11-23](), [pandasai/helpers/filemanager.py]()

## API Key Management

The `APIKeyManager` handles secure storage and retrieval of authentication credentials, particularly for LLM providers. It maintains both in-memory state and environment variables for credential persistence.

```mermaid
flowchart TD
    App["Application Code"] --> SetKey["APIKeyManager.set(api_key)"]
    SetKey --> EnvVar["os.environ['PANDABI_API_KEY'] = api_key"]
    SetKey --> MemStore["_api_key = api_key"]
    
    App --> GetKey["APIKeyManager.get()"]
    GetKey --> ReturnKey["return _api_key"]
    
    Agent["Agent"] --> CheckLLM["Check config.llm"]
    CheckLLM --> NoLLM["if llm is None"]
    NoLLM --> RaiseError["Raise ValueError with API key message"]
```

The API key is set using `APIKeyManager.set(api_key)` which stores the key in both the class variable `_api_key` and the environment variable `PANDABI_API_KEY`. This dual storage ensures availability across different parts of the system.

Sources: [pandasai/config.py:51-61](), [pandasai/agent/base.py:87-91](), [tests/unit_tests/test_config.py:44-59]()

## Agent Configuration Integration

Agents integrate with the configuration system through the `AgentState` class, which manages configuration hierarchy and provides fallback mechanisms. The system supports both local configuration (deprecated) and global configuration access.

```mermaid
graph TD
    AgentInit["Agent.__init__(dfs, config, ...)"] --> DepWarning["Deprecation Warning for config param"]
    DepWarning --> StateInit["AgentState.initialize()"]
    
    StateInit --> GetConfig["_get_config(config)"]
    GetConfig --> ConfigCheck{"config is None?"}
    
    ConfigCheck -->|Yes| GlobalConfig["ConfigManager.get()"]
    ConfigCheck -->|No| TypeCheck{"isinstance(config, dict)?"}
    
    TypeCheck -->|Yes| CreateConfig["Config(**config)"]
    TypeCheck -->|No| ReturnConfig["return config"]
    
    GlobalConfig --> ConfigReady["Config Ready"]
    CreateConfig --> ConfigReady
    ReturnConfig --> ConfigReady
    
    ConfigReady --> SetLLM["_get_llm(config.llm)"]
    SetLLM --> StateReady["AgentState Configured"]
```

The `AgentState._get_config()` method implements the configuration resolution logic. When `config` is `None`, it returns the global configuration via `ConfigManager.get()`. For dictionary input, it creates a new `Config` instance. Existing `Config` objects are returned unchanged.

Sources: [pandasai/agent/state.py:71-83](), [pandasai/agent/base.py:60-66](), [tests/unit_tests/agent/test_agent.py:334-363]()

## Configuration Lifecycle and Property Access

The `AgentState` class implements a dynamic configuration property that provides transparent access to both local and global configuration. This design allows agents to seamlessly fall back to global settings when local configuration is not provided.

```mermaid
stateDiagram-v2
    [*] --> LocalConfigSet : _config is not None
    [*] --> GlobalConfigAccess : _config is None
    
    LocalConfigSet --> ReturnLocal : return _config
    GlobalConfigAccess --> ImportPAI : import pandasai as pai
    ImportPAI --> GetGlobal : pai.config.get()
    GetGlobal --> ReturnGlobal : return global config
    
    ReturnLocal --> [*]
    ReturnGlobal --> [*]
    
    state "Config Property Access" as ConfigAccess {
        LocalConfigSet
        GlobalConfigAccess
    }
```

The configuration property getter at [pandasai/agent/state.py:108-118]() first checks if `_config` is set locally. If not, it imports the global PandasAI module and retrieves the global configuration. The setter at [pandasai/agent/state.py:120-125]() handles both dictionary and `Config` object assignment with automatic type conversion.

This pattern ensures that configuration changes propagate appropriately - local changes remain isolated to the agent instance, while global changes affect all agents using global configuration.

Sources: [pandasai/agent/state.py:108-126](), [tests/unit_tests/agent/test_agent.py:334-363]()

---

# Page: Exception Handling

# Exception Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pandasai/exceptions.py](pandasai/exceptions.py)

</details>



## Purpose and Scope

PandasAI implements a comprehensive exception handling system to provide clear error messages, enable proper debugging, and ensure system security. This page documents the custom exception types, their categorization, and how they integrate with the broader error handling patterns throughout the system.

For information about system configuration that affects error handling behavior, see [Configuration Management](#6.1). For details about security validation that raises security-related exceptions, see [Security and Validation](#7).

## Exception Categories

PandasAI defines over 25 custom exception types organized into logical categories based on the system component or error type. These exceptions provide specific error messages and context to help users and developers identify and resolve issues.

### API and Authentication Errors

| Exception | Purpose | Usage Context |
|-----------|---------|---------------|
| `InvalidRequestError` | General request failures | HTTP/API request validation |
| `APIKeyNotFoundError` | Missing API credentials | LLM provider authentication |
| `PandasAIApiKeyError` | Missing PandasAI service key | Remote vector store and LLM access |
| `PandasAIApiCallError` | API request execution failures | Service communication errors |

### LLM and Model Management Errors

| Exception | Purpose | Usage Context |
|-----------|---------|---------------|
| `LLMNotFoundError` | Missing LLM configuration | Agent initialization |
| `UnsupportedModelError` | Invalid model specification | LLM provider validation |
| `MissingModelError` | Required model parameters missing | Azure deployment configuration |
| `InvalidLLMOutputType` | LLM response type validation | Output parsing |
| `InvalidOutputValueMismatch` | Output value type conflicts | Response validation |

### Code Generation and Execution Errors

| Exception | Purpose | Usage Context |
|-----------|---------|---------------|
| `NoCodeFoundError` | Empty code generation response | LLM code extraction |
| `NoResultFoundError` | Missing execution results | Code execution validation |
| `BadImportError` | Unauthorized library imports | Code security validation |
| `MaliciousQueryError` | Dangerous SQL detection | Query security scanning |
| `MaliciousCodeGenerated` | Harmful code patterns | Code safety analysis |
| `CodeExecutionError` | Runtime execution failures | Code execution environment |
| `ExecuteSQLQueryNotUsed` | SQL query validation | Database operation validation |

Sources: [pandasai/exceptions.py:10-186]()

## Exception Hierarchy and System Integration

```mermaid
graph TB
    subgraph "Standard Python Exceptions"
        Exception["Exception (Base)"]
        FileNotFoundError["FileNotFoundError"]
    end
    
    subgraph "Authentication & API Layer"
        InvalidRequestError["InvalidRequestError"]
        APIKeyNotFoundError["APIKeyNotFoundError"] 
        PandasAIApiKeyError["PandasAIApiKeyError"]
        PandasAIApiCallError["PandasAIApiCallError"]
    end
    
    subgraph "LLM Management Layer"
        LLMNotFoundError["LLMNotFoundError"]
        UnsupportedModelError["UnsupportedModelError"]
        MissingModelError["MissingModelError"]
        InvalidLLMOutputType["InvalidLLMOutputType"]
        InvalidOutputValueMismatch["InvalidOutputValueMismatch"]
    end
    
    subgraph "Security & Code Validation"
        BadImportError["BadImportError"]
        MaliciousQueryError["MaliciousQueryError"]
        MaliciousCodeGenerated["MaliciousCodeGenerated"]
        CodeExecutionError["CodeExecutionError"]
    end
    
    subgraph "Data & Schema Management"
        InvalidDataSourceType["InvalidDataSourceType"]
        InvalidTrainJson["InvalidTrainJson"]
        InvalidSchemaJson["InvalidSchemaJson"]
        LazyLoadError["LazyLoadError"]
        DatasetNotFound["DatasetNotFound"]
        VirtualizationError["VirtualizationError"]
        UnsupportedTransformation["UnsupportedTransformation"]
    end
    
    subgraph "Configuration & Templates"
        InvalidConfigError["InvalidConfigError"]
        InvalidWorkspacePathError["InvalidWorkspacePathError"]
        TemplateFileNotFoundError["TemplateFileNotFoundError"]
    end
    
    Exception --> InvalidRequestError
    Exception --> APIKeyNotFoundError
    Exception --> PandasAIApiKeyError
    Exception --> PandasAIApiCallError
    Exception --> LLMNotFoundError
    Exception --> UnsupportedModelError
    Exception --> MissingModelError
    Exception --> InvalidLLMOutputType
    Exception --> InvalidOutputValueMismatch
    Exception --> BadImportError
    Exception --> MaliciousQueryError
    Exception --> MaliciousCodeGenerated
    Exception --> CodeExecutionError
    Exception --> InvalidDataSourceType
    Exception --> InvalidTrainJson
    Exception --> InvalidSchemaJson
    Exception --> LazyLoadError
    Exception --> DatasetNotFound
    Exception --> VirtualizationError
    Exception --> UnsupportedTransformation
    Exception --> InvalidConfigError
    Exception --> InvalidWorkspacePathError
    
    FileNotFoundError --> TemplateFileNotFoundError
```

Sources: [pandasai/exceptions.py:1-293]()

## Exception Flow Through System Components

```mermaid
sequenceDiagram
    participant User
    participant DataFrame
    participant Agent
    participant LLM
    participant CodeValidator
    participant Executor
    participant DataSource
    
    User->>DataFrame: "df.chat(query)"
    
    alt Missing LLM Configuration
        DataFrame->>Agent: Initialize agent
        Agent-->>DataFrame: LLMNotFoundError
        DataFrame-->>User: Error: LLM not configured
    end
    
    alt Invalid API Key
        Agent->>LLM: Generate code
        LLM-->>Agent: APIKeyNotFoundError
        Agent-->>DataFrame: Authentication failed
        DataFrame-->>User: Error: Invalid credentials
    end
    
    alt Malicious Code Detection
        LLM->>CodeValidator: Validate generated code
        CodeValidator-->>LLM: BadImportError/MaliciousCodeGenerated
        LLM->>Agent: Regenerate with constraints
        Agent-->>DataFrame: Retry or fail
    end
    
    alt Code Execution Failure
        Agent->>Executor: Execute validated code
        Executor-->>Agent: CodeExecutionError
        Agent->>Agent: Log error details
        Agent-->>DataFrame: Execution failed
        DataFrame-->>User: Error: Code execution failed
    end
    
    alt Data Source Issues
        Executor->>DataSource: Query data
        DataSource-->>Executor: DatasetNotFound/VirtualizationError
        Executor-->>Agent: Data access failed
        Agent-->>DataFrame: Data error
        DataFrame-->>User: Error: Cannot access data
    end
```

Sources: [pandasai/exceptions.py:1-293]()

## Security Exception Handling

PandasAI implements multiple layers of security validation, each with specific exception types to handle security violations:

### Import Security Validation

The `BadImportError` exception prevents unauthorized library imports in generated code. This exception includes the specific library name and provides context about whitelist violations.

```mermaid
graph LR
    GeneratedCode["Generated Python Code"]
    ImportValidator["Import Validator"]
    WhitelistCheck["Whitelist Check"]
    BadImportError["BadImportError"]
    CleanCode["Clean Code"]
    
    GeneratedCode --> ImportValidator
    ImportValidator --> WhitelistCheck
    WhitelistCheck -->|"Not in whitelist"| BadImportError
    WhitelistCheck -->|"Approved import"| CleanCode
    BadImportError --> RegenerateCode["Regenerate Code"]
```

### SQL Injection Prevention

The `MaliciousQueryError` exception is raised when potentially dangerous SQL patterns are detected in generated queries.

### Code Safety Analysis

The `MaliciousCodeGenerated` exception provides a final safety check for harmful code patterns that may have passed earlier validation stages.

Sources: [pandasai/exceptions.py:90-110](), [pandasai/exceptions.py:157-163](), [pandasai/exceptions.py:259-265]()

## Configuration and Template Error Handling

### Configuration Validation

The system uses `InvalidConfigError` to handle configuration value validation failures, ensuring that runtime settings are properly validated before use.

### Workspace Path Validation

`InvalidWorkspacePathError` specifically handles cases where workspace environment variables exist but point to invalid paths.

### Template File Management

`TemplateFileNotFoundError` extends Python's `FileNotFoundError` to provide specific context about missing prompt template files, including both the template path and prompt name for debugging.

Sources: [pandasai/exceptions.py:112-130](), [pandasai/exceptions.py:140-155]()

## Data Management Exception Patterns

### Schema and Data Validation

| Exception Type | Validation Target | Error Context |
|----------------|-------------------|---------------|
| `InvalidSchemaJson` | Schema definitions | YAML/JSON structure validation |
| `InvalidTrainJson` | Training data format | Training dataset structure |
| `InvalidDataSourceType` | Data source types | Unsupported data source |
| `DatasetNotFound` | Dataset availability | Missing dataset resources |

### DataFrame Virtualization

The `VirtualizationError` and `UnsupportedTransformation` exceptions handle errors specific to DataFrame virtualization and transformation operations.

### Lazy Loading

`LazyLoadError` is raised when attempting to access data that hasn't been loaded in lazy load mode, providing clear feedback about data availability.

Sources: [pandasai/exceptions.py:231-293]()

## Error Message Patterns and Debugging

### Contextual Error Messages

Many exceptions include detailed context in their error messages. For example:

- `UnsupportedModelError` includes the specific model name that failed
- `BadImportError` identifies the prohibited library name
- `TemplateFileNotFoundError` provides both file path and prompt name

### Custom Initialization Patterns

Several exceptions implement custom `__init__` methods to provide enhanced error context:

- `UnsupportedModelError` formats model-specific error messages
- `BadImportError` includes library-specific security context
- `TemplateFileNotFoundError` combines path and prompt information
- `PandasAIApiKeyError` provides default guidance for API key setup

Sources: [pandasai/exceptions.py:73-79](), [pandasai/exceptions.py:98-109](), [pandasai/exceptions.py:117-129](), [pandasai/exceptions.py:210-213]()

---

# Page: Security and Validation

# Security and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pandasai/core/code_generation/code_cleaning.py](pandasai/core/code_generation/code_cleaning.py)
- [pandasai/data_loader/duck_db_connection_manager.py](pandasai/data_loader/duck_db_connection_manager.py)
- [pandasai/data_loader/sql_loader.py](pandasai/data_loader/sql_loader.py)
- [pandasai/data_loader/view_loader.py](pandasai/data_loader/view_loader.py)
- [pandasai/helpers/dataframe_serializer.py](pandasai/helpers/dataframe_serializer.py)
- [pandasai/helpers/sql_sanitizer.py](pandasai/helpers/sql_sanitizer.py)
- [pandasai/query_builders/sql_parser.py](pandasai/query_builders/sql_parser.py)
- [tests/unit_tests/core/code_generation/test_code_cleaning.py](tests/unit_tests/core/code_generation/test_code_cleaning.py)
- [tests/unit_tests/data_loader/test_duckdbmanager.py](tests/unit_tests/data_loader/test_duckdbmanager.py)
- [tests/unit_tests/data_loader/test_sql_loader.py](tests/unit_tests/data_loader/test_sql_loader.py)
- [tests/unit_tests/helpers/test_dataframe_serializer.py](tests/unit_tests/helpers/test_dataframe_serializer.py)
- [tests/unit_tests/helpers/test_folder.py](tests/unit_tests/helpers/test_folder.py)
- [tests/unit_tests/helpers/test_sql_sanitizer.py](tests/unit_tests/helpers/test_sql_sanitizer.py)
- [tests/unit_tests/prompts/test_sql_prompt.py](tests/unit_tests/prompts/test_sql_prompt.py)
- [tests/unit_tests/query_builders/test_sql_parser.py](tests/unit_tests/query_builders/test_sql_parser.py)

</details>



This document covers the comprehensive security and validation mechanisms implemented throughout PandasAI to ensure safe execution of AI-generated code and SQL queries. The system employs multiple layers of protection including SQL sanitization, code cleaning, table name validation, and malicious query detection.

For information about error handling and exception management, see [Exception Handling](#6.2). For details about code execution environments, see [Code Generation and Validation](#5.1).

## Overview

PandasAI implements a defense-in-depth security model with validation occurring at multiple stages:

- **Input Validation**: SQL query sanitization and safety checks
- **Code Generation Security**: Python code cleaning and import validation  
- **Data Access Control**: Table name validation and schema enforcement
- **Execution Safety**: Sandboxed environments and resource limitations
- **Output Protection**: Data serialization with truncation limits

```mermaid
graph TB
    subgraph "User Input"
        NLQuery["Natural Language Query"]
    end
    
    subgraph "AI Code Generation"
        LLMGen["LLM Generated Code"]
        SqlGen["Generated SQL Query"]
    end
    
    subgraph "Security Validation Layer"
        CodeCleaner["CodeCleaner"]
        SqlSanitizer["is_sql_query_safe()"]
        TableValidator["Table Name Validator"]
        ImportValidator["Import Validator"]
    end
    
    subgraph "Safe Execution"
        SafeCode["Validated Python Code"]
        SafeSQL["Sanitized SQL Query"]
        Executor["Code Executor"]
    end
    
    subgraph "Error Handling"
        MaliciousError["MaliciousQueryError"]
        SecurityLog["Security Logging"]
    end
    
    NLQuery --> LLMGen
    NLQuery --> SqlGen
    
    LLMGen --> CodeCleaner
    SqlGen --> SqlSanitizer
    
    CodeCleaner --> TableValidator
    CodeCleaner --> ImportValidator
    
    SqlSanitizer --> SafeSQL
    TableValidator --> SafeCode
    ImportValidator --> SafeCode
    
    SafeCode --> Executor
    SafeSQL --> Executor
    
    SqlSanitizer -.-> MaliciousError
    CodeCleaner -.-> MaliciousError
    MaliciousError --> SecurityLog
```

Sources: [pandasai/core/code_generation/code_cleaning.py:1-170](), [pandasai/helpers/sql_sanitizer.py:1-135](), [pandasai/data_loader/sql_loader.py:39-63]()

## SQL Query Security

The `sql_sanitizer` module provides comprehensive SQL query validation to prevent malicious operations and ensure only safe SELECT queries are executed.

### Query Safety Validation

The `is_sql_query_safe()` function implements a multi-layered approach to SQL security:

```mermaid
flowchart TD
    SqlQuery["SQL Query Input"]
    
    subgraph "Parsing Validation"
        ParseCheck["SQLGlot Parse Check"]
        SelectCheck["Verify SELECT Statement"]
    end
    
    subgraph "Keyword Filtering"
        InfectedKeywords["Block Dangerous Keywords"]
        CommentCheck["Block SQL Comments"]
        SubqueryCheck["Validate Subqueries"]
    end
    
    subgraph "Dialect Processing"
        PlaceholderReplace["Replace Query Parameters"]
        DialectTranspile["Transpile to Target Dialect"]
    end
    
    SqlQuery --> ParseCheck
    ParseCheck --> SelectCheck
    SelectCheck --> InfectedKeywords
    InfectedKeywords --> CommentCheck
    CommentCheck --> SubqueryCheck
    SubqueryCheck --> PlaceholderReplace
    PlaceholderReplace --> DialectTranspile
    
    ParseCheck -.-> Reject["Return False"]
    SelectCheck -.-> Reject
    InfectedKeywords -.-> Reject
    CommentCheck -.-> Reject
    SubqueryCheck -.-> Reject
    
    DialectTranspile --> SafeQuery["Safe Query Approved"]
```

The system blocks these dangerous SQL operations:

| Category | Blocked Keywords |
|----------|------------------|
| **Data Modification** | `INSERT`, `UPDATE`, `DELETE`, `MERGE`, `REPLACE`, `TRUNCATE` |
| **Schema Changes** | `DROP`, `ALTER`, `CREATE` |
| **System Access** | `EXEC`, `EXECUTE`, `CALL`, `LOAD` |
| **Security** | `GRANT`, `REVOKE`, `USER`, `CURRENT_USER`, `SESSION_USER` |
| **Information Disclosure** | `SHOW`, `DESCRIBE`, `EXPLAIN`, `DATABASE`, `VERSION` |
| **Comments** | `--`, `/* */` (inline and block comments) |

Sources: [pandasai/helpers/sql_sanitizer.py:40-112]()

### Table Name Sanitization

The system provides functions to sanitize table and column names for safe SQL usage:

- `sanitize_sql_table_name()`: Replaces invalid characters and truncates to 64 characters
- `sanitize_view_column_name()`: Applies proper quoting for database identifiers
- `sanitize_file_name()`: Converts file paths to safe table names

Sources: [pandasai/helpers/sql_sanitizer.py:19-38]()

## Code Generation Security

The `CodeCleaner` class validates and sanitizes AI-generated Python code before execution to prevent malicious operations and ensure code safety.

### Code Cleaning Pipeline

```mermaid
graph TB
    subgraph "Input Processing"
        RawCode["AI Generated Python Code"]
        ASTParse["AST Parsing"]
    end
    
    subgraph "Security Validation"
        SQLValidation["SQL Query Validation"]
        TableNameCheck["Table Name Authorization"]
        ImportCheck["Import Validation"]
        FunctionCheck["Direct SQL Function Check"]
    end
    
    subgraph "Code Transformation"
        ChartPathReplace["Replace Chart Filenames"]
        PltShowRemoval["Remove plt.show() calls"]
        CaseSensitiveNames["Make Table Names Case-Sensitive"]
    end
    
    subgraph "Output Generation"
        CleanedAST["Cleaned AST"]
        SafePythonCode["Safe Python Code"]
    end
    
    RawCode --> ASTParse
    ASTParse --> SQLValidation
    ASTParse --> TableNameCheck
    ASTParse --> ImportCheck
    ASTParse --> FunctionCheck
    
    SQLValidation --> ChartPathReplace
    TableNameCheck --> ChartPathReplace
    ImportCheck --> ChartPathReplace
    FunctionCheck --> ChartPathReplace
    
    ChartPathReplace --> PltShowRemoval
    PltShowRemoval --> CaseSensitiveNames
    CaseSensitiveNames --> CleanedAST
    CleanedAST --> SafePythonCode
    
    SQLValidation -.-> MaliciousError["MaliciousQueryError"]
    TableNameCheck -.-> MaliciousError
```

Sources: [pandasai/core/code_generation/code_cleaning.py:129-157]()

### SQL Query Validation in Generated Code

The `CodeCleaner._validate_and_make_table_name_case_sensitive()` method processes AST nodes to validate SQL queries embedded in Python code:

- **Assignment Validation**: Checks variables named `sql_query` or `query`
- **Function Call Validation**: Validates `execute_sql_query()` function calls
- **Table Name Authorization**: Ensures only authorized table names are referenced

Sources: [pandasai/core/code_generation/code_cleaning.py:66-102]()

### Chart Output Security

The system securely handles chart generation by replacing user-specified filenames with controlled temporary paths:

- Generates unique chart filenames using UUID
- Places charts in controlled `DEFAULT_CHART_DIRECTORY`
- Prevents path traversal attacks through filename sanitization

Sources: [pandasai/core/code_generation/code_cleaning.py:158-170]()

## Data Validation and Serialization

The `DataframeSerializer` implements security controls for data serialization to prevent memory exhaustion and information disclosure.

### Serialization Security Controls

```mermaid
graph LR
    subgraph "Input DataFrame"
        OriginalDF["DataFrame with Raw Data"]
        LongStrings["Potentially Long Text Values"]
        JSONData["JSON-like Objects"]
    end
    
    subgraph "Security Processing"
        TruncationCheck["Check Text Length"]
        JSONConversion["Convert Objects to Strings"]
        LengthLimit["Apply 200 Character Limit"]
    end
    
    subgraph "Safe Output"
        TruncatedData["Truncated Values with …"]
        SafeCSV["Safe CSV Format"]
        XMLWrapper["XML Table Wrapper"]
    end
    
    OriginalDF --> TruncationCheck
    LongStrings --> TruncationCheck
    JSONData --> JSONConversion
    
    TruncationCheck --> LengthLimit
    JSONConversion --> LengthLimit
    
    LengthLimit --> TruncatedData
    TruncatedData --> SafeCSV
    SafeCSV --> XMLWrapper
```

The serializer implements these protections:

- **Text Truncation**: Limits text values to `MAX_COLUMN_TEXT_LENGTH` (200 characters)
- **JSON Object Handling**: Converts dict/list objects to JSON strings before truncation
- **Memory Protection**: Uses `df.head()` to serialize only a subset of rows
- **Metadata Inclusion**: Adds schema information and data dimensions

Sources: [pandasai/helpers/dataframe_serializer.py:12-61]()

## Execution Environment Security

Database loaders implement query execution security through validation and error handling.

### SQL Loader Security

The `SQLDatasetLoader` and `ViewDatasetLoader` classes implement comprehensive query security:

```mermaid
sequenceDiagram
    participant Client
    participant SQLLoader
    participant SqlSanitizer
    participant QueryExecutor
    participant Database
    
    Client->>SQLLoader: execute_query(query)
    SQLLoader->>SQLLoader: SQLParser.transpile_sql_dialect()
    SQLLoader->>SqlSanitizer: is_sql_query_safe(query, dialect)
    
    alt Query is Safe
        SqlSanitizer-->>SQLLoader: True
        SQLLoader->>QueryExecutor: Execute validated query
        QueryExecutor->>Database: Safe SQL execution
        Database-->>QueryExecutor: Results
        QueryExecutor-->>SQLLoader: DataFrame
        SQLLoader-->>Client: Safe results
    else Query is Malicious
        SqlSanitizer-->>SQLLoader: False
        SQLLoader->>SQLLoader: raise MaliciousQueryError
        SQLLoader-->>Client: Security Exception
    end
```

Sources: [pandasai/data_loader/sql_loader.py:39-63](), [pandasai/data_loader/view_loader.py:89-116]()

### Connection Security

The system provides secure database connection handling:

- **Module Import Validation**: Validates required database connectors are available
- **Parameter Sanitization**: Handles query parameters safely to prevent injection
- **Error Isolation**: Wraps execution errors to prevent information disclosure

Sources: [pandasai/data_loader/sql_loader.py:55-77]()

## Error Handling and Malicious Query Detection

The security system uses `MaliciousQueryError` exceptions to handle security violations consistently across the codebase.

### Security Exception Flow

```mermaid
graph TD
    subgraph "Detection Points"
        SqlCheck["SQL Safety Check Failure"]
        TableAuth["Unauthorized Table Access"]
        ImportBlock["Dangerous Import Detected"]
        CodeValidation["Code Validation Failure"]
    end
    
    subgraph "Exception Handling"
        MaliciousError["MaliciousQueryError"]
        ErrorLogging["Security Event Logging"]
        UserMessage["Safe Error Message"]
    end
    
    subgraph "System Response"
        ExecutionHalt["Stop Code Execution"]
        SecurityAudit["Security Audit Trail"]
        RetryPrompt["Retry with Corrections"]
    end
    
    SqlCheck --> MaliciousError
    TableAuth --> MaliciousError
    ImportBlock --> MaliciousError
    CodeValidation --> MaliciousError
    
    MaliciousError --> ErrorLogging
    MaliciousError --> UserMessage
    
    ErrorLogging --> ExecutionHalt
    UserMessage --> ExecutionHalt
    
    ExecutionHalt --> SecurityAudit
    ExecutionHalt --> RetryPrompt
```

### Security Violation Types

The system detects and handles these security violations:

| Violation Type | Detection Method | Response |
|----------------|------------------|----------|
| **Malicious SQL** | `is_sql_query_safe()` | `MaliciousQueryError` with query rejection |
| **Unauthorized Tables** | Table name validation | `MaliciousQueryError` with table name |
| **Dangerous Imports** | AST analysis | Code cleaning and sanitization |
| **Path Traversal** | Filename validation | Safe path substitution |
| **Code Injection** | AST parsing validation | Code structure validation |

Sources: [pandasai/data_loader/view_loader.py:98-101](), [pandasai/data_loader/sql_loader.py:46-49](), [pandasai/core/code_generation/code_cleaning.py:48-51]()

---

# Page: Extensions System

# Extensions System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions/connectors/sql/poetry.lock](extensions/connectors/sql/poetry.lock)
- [extensions/connectors/sql/pyproject.toml](extensions/connectors/sql/pyproject.toml)
- [extensions/connectors/yfinance/poetry.lock](extensions/connectors/yfinance/poetry.lock)
- [extensions/connectors/yfinance/pyproject.toml](extensions/connectors/yfinance/pyproject.toml)

</details>



The Extensions System provides a pluggable architecture for data connectors, LLM providers, and other extensible components within PandasAI. This system allows third-party developers to create specialized connectors and providers as separate packages that integrate seamlessly with the core framework. For information about core data loading functionality, see [Data Loaders](#4.2). For details about LLM integration, see [LLM Integration](#3.3).

## Extension Architecture

The extension system is built around a modular package architecture where extensions are distributed as separate Python packages that depend on the core `pandasai` library. Each extension follows a standardized pattern for integration and discovery.

### Extension Package Structure

```mermaid
graph TB
    subgraph "Core PandasAI"
        CorePkg["pandasai"]
        ExtensionRegistry["Extension Registry"]
        LoaderFactory["Loader Factory"]
        LLMFactory["LLM Factory"]
    end
    
    subgraph "SQL Extension Package"
        SQLPkg["pandasai-sql"]
        SQLConnector["SQL Connector"]
        PostgresExtra["postgres extras"]
        MySQLExtra["mysql extras"]
        CockroachExtra["cockroach extras"]
    end
    
    subgraph "YFinance Extension Package"
        YFinancePkg["pandasai-yfinance"]
        YFinanceConnector["YFinance Connector"]
        YFinanceDeps["yfinance + pyarrow"]
    end
    
    subgraph "Custom Extensions"
        CustomPkg["pandasai-custom"]
        CustomConnector["Custom Connector"]
        CustomLLM["Custom LLM Provider"]
    end
    
    SQLPkg --> CorePkg
    YFinancePkg --> CorePkg
    CustomPkg --> CorePkg
    
    SQLConnector --> LoaderFactory
    YFinanceConnector --> LoaderFactory
    CustomConnector --> LoaderFactory
    CustomLLM --> LLMFactory
    
    SQLConnector --> PostgresExtra
    SQLConnector --> MySQLExtra
    SQLConnector --> CockroachExtra
    YFinanceConnector --> YFinanceDeps
```

Sources: [extensions/connectors/sql/pyproject.toml:1-33](), [extensions/connectors/yfinance/pyproject.toml:1-26]()

### Extension Discovery and Registration

The extension system uses Python's package discovery mechanisms to locate and register available extensions at runtime. Extensions register themselves with the core system through well-defined interfaces and factory patterns.

```mermaid
graph LR
    subgraph "Runtime Discovery"
        PkgDiscovery["Package Discovery"]
        EntryPoints["Entry Points"]
        ImportSystem["Import System"]
    end
    
    subgraph "Registration Process"
        ExtensionInit["Extension __init__"]
        FactoryReg["Factory Registration"]
        CapabilityReg["Capability Registration"]
    end
    
    subgraph "Core Integration"
        ConnectorFactory["ConnectorFactory"]
        LLMRegistry["LLM Registry"]
        ValidatorRegistry["Validator Registry"]
    end
    
    PkgDiscovery --> EntryPoints
    EntryPoints --> ImportSystem
    ImportSystem --> ExtensionInit
    ExtensionInit --> FactoryReg
    FactoryReg --> CapabilityReg
    
    CapabilityReg --> ConnectorFactory
    CapabilityReg --> LLMRegistry
    CapabilityReg --> ValidatorRegistry
```

Sources: [extensions/connectors/sql/pyproject.toml:1-33](), [extensions/connectors/yfinance/pyproject.toml:1-26]()

## Data Connector Extensions

Data connector extensions provide specialized interfaces for different data sources. Each connector implements a standardized interface that allows the core system to interact with various data backends uniformly.

### SQL Connector Extension

The SQL connector extension (`pandasai-sql`) provides comprehensive database connectivity through SQLAlchemy with support for multiple database backends.

```mermaid
graph TB
    subgraph "pandasai-sql Package"
        SQLBase["SQL Base Connector"]
        SQLAlchemy["SQLAlchemy Integration"]
        
        subgraph "Database Drivers"
            PostgresDriver["PostgreSQL Driver"]
            MySQLDriver["MySQL Driver"]  
            CockroachDriver["CockroachDB Driver"]
        end
        
        subgraph "Optional Dependencies"
            Psycopg2["psycopg2-binary"]
            PyMySQL["pymysql"]
            CockroachDB["cockroachdb"]
        end
    end
    
    subgraph "Core Integration"
        DataLoader["DataLoader Interface"]
        VirtualDataFrame["VirtualDataFrame"]
        QueryExecutor["Query Executor"]
    end
    
    SQLBase --> SQLAlchemy
    SQLAlchemy --> PostgresDriver
    SQLAlchemy --> MySQLDriver
    SQLAlchemy --> CockroachDriver
    
    PostgresDriver --> Psycopg2
    MySQLDriver --> PyMySQL
    CockroachDriver --> CockroachDB
    
    SQLBase --> DataLoader
    DataLoader --> VirtualDataFrame
    DataLoader --> QueryExecutor
```

**Package Configuration:**
- Package name: `pandasai-sql`
- Version: `0.1.7`
- Core dependency: `pandasai >= 3.0.0b4`
- Base dependency: `sqlalchemy ^2.0.0`

**Optional Database Extras:**
- `postgres`: Installs `psycopg2-binary ^2.9.10`
- `mysql`: Installs `pymysql ^1.1.1`  
- `cockroach`: Installs `cockroachdb ^0.3.5`

Sources: [extensions/connectors/sql/pyproject.toml:1-33]()

### YFinance Connector Extension

The YFinance connector extension (`pandasai-yfinance`) provides financial data connectivity through the Yahoo Finance API.

```mermaid
graph TB
    subgraph "pandasai-yfinance Package"
        YFinanceConnector["YFinance Connector"]
        YFinanceAPI["yfinance Library"]
        ArrowSupport["PyArrow Support"]
    end
    
    subgraph "Data Pipeline"
        FinancialData["Financial Data Fetcher"]
        DataTransformer["Data Transformer"]
        CacheLayer["Cache Layer"]
    end
    
    subgraph "Core Integration"
        APIConnector["API Connector Interface"]
        DataFrameWrapper["DataFrame Wrapper"]
        MetadataProvider["Metadata Provider"]
    end
    
    YFinanceConnector --> YFinanceAPI
    YFinanceConnector --> ArrowSupport
    YFinanceConnector --> FinancialData
    
    FinancialData --> DataTransformer
    DataTransformer --> CacheLayer
    
    YFinanceConnector --> APIConnector
    APIConnector --> DataFrameWrapper
    APIConnector --> MetadataProvider
```

**Package Configuration:**
- Package name: `pandasai-yfinance`
- Version: `0.1.4`
- Core dependency: `pandasai >= 3.0.0b4`
- Required dependencies: `yfinance ^0.2.35`, `pyarrow ^14.0.1`

Sources: [extensions/connectors/yfinance/pyproject.toml:1-26]()

## LLM Provider Extensions

The extension system supports pluggable LLM providers that implement the core LLM interface. This allows integration of custom or specialized language models beyond the built-in providers.

```mermaid
graph TB
    subgraph "Core LLM System"
        LLMBase["LLM Base Class"]
        LLMFactory["LLM Factory"]
        PromptSystem["Prompt System"]
    end
    
    subgraph "Built-in Providers"
        OpenAIProvider["OpenAI Provider"]
        AnthropicProvider["Anthropic Provider"] 
        VertexAIProvider["VertexAI Provider"]
    end
    
    subgraph "Extension Providers"
        CustomLLMExt["Custom LLM Extension"]
        LocalModelExt["Local Model Extension"]
        SpecializedExt["Specialized LLM Extension"]
    end
    
    subgraph "Provider Interface"
        ProviderInterface["Provider Interface"]
        AuthManager["Auth Manager"]
        ResponseParser["Response Parser"]
        ErrorHandler["Error Handler"]
    end
    
    LLMFactory --> LLMBase
    LLMBase --> PromptSystem
    
    OpenAIProvider --> LLMBase
    AnthropicProvider --> LLMBase
    VertexAIProvider --> LLMBase
    
    CustomLLMExt --> ProviderInterface
    LocalModelExt --> ProviderInterface
    SpecializedExt --> ProviderInterface
    
    ProviderInterface --> LLMBase
    ProviderInterface --> AuthManager
    ProviderInterface --> ResponseParser
    ProviderInterface --> ErrorHandler
```

Sources: [extensions/connectors/sql/pyproject.toml:1-33](), [extensions/connectors/yfinance/pyproject.toml:1-26]()

## Extension Development Patterns

### Package Structure Standards

All extensions follow a consistent package structure and dependency pattern:

| Component | Requirement | Example |
|-----------|-------------|---------|
| Package Name | `pandasai-{extension}` | `pandasai-sql`, `pandasai-yfinance` |
| Core Dependency | `pandasai >= 3.0.0b4` | Ensures compatibility |
| Python Version | `>=3.9,<3.12` | Matches core constraints |
| Build System | `poetry-core` | Standardized build |
| License | `MIT` | Consistent licensing |

### Extension Registration Interface

Extensions register with the core system through standardized interfaces:

```mermaid
graph LR
    subgraph "Extension Package"
        ExtensionModule["Extension Module"]
        ConnectorClass["Connector Class"]
        ProviderClass["Provider Class"]
    end
    
    subgraph "Registration APIs"
        RegisterConnector["register_connector()"]
        RegisterLLM["register_llm_provider()"]
        RegisterValidator["register_validator()"]
    end
    
    subgraph "Core Registry"
        ConnectorRegistry["Connector Registry"]
        LLMRegistry["LLM Provider Registry"]
        ValidatorRegistry["Validator Registry"]
    end
    
    ExtensionModule --> ConnectorClass
    ExtensionModule --> ProviderClass
    
    ConnectorClass --> RegisterConnector
    ProviderClass --> RegisterLLM
    ExtensionModule --> RegisterValidator
    
    RegisterConnector --> ConnectorRegistry
    RegisterLLM --> LLMRegistry
    RegisterValidator --> ValidatorRegistry
```

### Testing and Quality Standards

Extensions maintain the same testing standards as the core system:

| Test Type | Framework | Coverage Requirement |
|-----------|-----------|---------------------|
| Unit Tests | `pytest ^7.4.0` | Full coverage |
| Coverage Analysis | `pytest-cov ^4.1.0` | Automated reporting |
| Mock Testing | `pytest-mock ^3.11.1` | External dependencies |

Sources: [extensions/connectors/sql/pyproject.toml:22-29](), [extensions/connectors/yfinance/pyproject.toml:15-22]()

## Extension Lifecycle Management

The extension system manages the complete lifecycle of extensions from discovery to cleanup:

```mermaid
graph TD
    subgraph "Discovery Phase"
        PkgScan["Package Scanning"]
        DepCheck["Dependency Checking"]
        VersionValidation["Version Validation"]
    end
    
    subgraph "Loading Phase"
        ModuleImport["Module Import"]
        InterfaceValidation["Interface Validation"]
        Registration["Registration"]
    end
    
    subgraph "Runtime Phase"
        FactoryLookup["Factory Lookup"]
        InstanceCreation["Instance Creation"]
        Capability["Capability Execution"]
    end
    
    subgraph "Cleanup Phase"
        ResourceCleanup["Resource Cleanup"]
        ConnectionClose["Connection Close"]
        MemoryRelease["Memory Release"]
    end
    
    PkgScan --> DepCheck
    DepCheck --> VersionValidation
    VersionValidation --> ModuleImport
    
    ModuleImport --> InterfaceValidation
    InterfaceValidation --> Registration
    Registration --> FactoryLookup
    
    FactoryLookup --> InstanceCreation
    InstanceCreation --> Capability
    Capability --> ResourceCleanup
    
    ResourceCleanup --> ConnectionClose
    ConnectionClose --> MemoryRelease
```

Sources: [extensions/connectors/sql/pyproject.toml:1-33](), [extensions/connectors/yfinance/pyproject.toml:1-26]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [poetry.toml](poetry.toml)

</details>



This document covers the development workflow, tooling, and contribution process for PandasAI. It includes setup instructions for the development environment, code quality tools, testing procedures, and guidelines for contributing to the project.

For information about the core architecture and system components, see [Core Architecture](#3). For details about configuration management, see [Configuration Management](#6).

## Development Environment Setup

PandasAI uses Poetry for dependency management and requires specific development tooling to maintain code quality standards.

### Package Management with Poetry

The project uses Poetry as the primary package manager, configured through [poetry.toml:1-4]() to create virtual environments within the project directory.

```mermaid
graph TD
    subgraph "Development Setup"
        Poetry["poetry install --all-extras --with dev"]
        VirtualEnv["Virtual Environment<br/>.venv/"]
        DevDeps["Development Dependencies"]
    end
    
    subgraph "Project Structure"
        PyProject["pyproject.toml<br/>Dependencies & Config"]
        PoetryLock["poetry.lock<br/>Locked Versions"]
        PoetryToml["poetry.toml<br/>Virtual Env Config"]
    end
    
    Poetry --> VirtualEnv
    Poetry --> DevDeps
    PyProject --> Poetry
    PoetryLock --> Poetry
    PoetryToml --> VirtualEnv
    
    DevDeps --> Ruff["ruff (linting/formatting)"]
    DevDeps --> Pytest["pytest (testing)"]
    DevDeps --> PreCommit["pre-commit (hooks)"]
```

**Development Environment Setup Workflow**

Sources: [CONTRIBUTING.md:20-26](), [poetry.toml:1-4]()

## Code Quality and Pre-commit Hooks

The project enforces code quality through automated pre-commit hooks that run linting, formatting, and testing before each commit.

### Pre-commit Hook Configuration

The pre-commit configuration [.pre-commit-config.yaml:1-41]() defines multiple stages of code validation:

```mermaid
graph LR
    subgraph "Pre-commit Pipeline"
        Commit["git commit"]
        RuffLint["ruff --fix --select=I"]
        RuffFormat["ruff-format"]
        PoetryCheck["poetry-check"]
        PoetryLock["poetry-lock"]
        InstallDeps["make install_deps install_extension_deps"]
        PytestCheck["make test_all"]
        Sourcery["sourcery --diff=git diff HEAD"]
    end
    
    Commit --> RuffLint
    RuffLint --> RuffFormat
    RuffFormat --> PoetryCheck
    PoetryCheck --> PoetryLock
    PoetryLock --> InstallDeps
    InstallDeps --> PytestCheck
    PytestCheck --> Sourcery
    Sourcery --> Success["Commit Success"]
```

**Pre-commit Hook Execution Flow**

### Code Quality Tools

| Tool | Purpose | Configuration |
|------|---------|---------------|
| `ruff` | Linting and import sorting | `--fix --select=I` on `pandasai`, `examples`, `tests` |
| `ruff-format` | Code formatting | Default configuration |
| `poetry` | Dependency validation | `poetry-check` and `poetry-lock` |
| `sourcery` | Code quality analysis | `--diff=git diff HEAD --no-summary` |

### Make Commands for Development

The project provides several make targets for development tasks:

- `make format_diff` - Run ruff linting
- `make format` - Run ruff formatting  
- `make spell_fix` - Run codespell for spell checking
- `make tests` - Run pytest test suite
- `make install_deps install_extension_deps` - Install dependencies

Sources: [.pre-commit-config.yaml:1-41](), [CONTRIBUTING.md:36-60]()

## Testing Framework

PandasAI uses pytest for its testing framework with comprehensive test coverage requirements.

### Test Execution Pipeline

```mermaid
graph TD
    subgraph "Testing Workflow"
        MakeTest["make tests"]
        Pytest["pytest execution"]
        TestAll["make test_all"]
        Coverage["Coverage reporting"]
    end
    
    subgraph "Test Types"
        UnitTests["Unit Tests"]
        IntegrationTests["Integration Tests"]
        ExtensionTests["Extension Tests"]
    end
    
    subgraph "Test Artifacts"
        CoverageXML["coverage.xml"]
        CoverageReport[".coverage"]
        TestCache[".pytest_cache/"]
    end
    
    MakeTest --> Pytest
    TestAll --> Pytest
    Pytest --> UnitTests
    Pytest --> IntegrationTests  
    Pytest --> ExtensionTests
    Pytest --> Coverage
    Coverage --> CoverageXML
    Coverage --> CoverageReport
    Pytest --> TestCache
```

**Testing Framework Architecture**

The testing configuration excludes generated artifacts through [.gitignore:6,43-44]() which ignores `.pytest_cache`, `.coverage`, and `coverage.xml`.

Sources: [CONTRIBUTING.md:63-71](), [.gitignore:6,43-44](), [.pre-commit-config.yaml:25-31]()

## Contributing Workflow

The contribution process follows a structured workflow ensuring code quality and compatibility.

### Contribution Process Flow

```mermaid
graph TD
    subgraph "Contribution Workflow"
        Fork["Fork Repository"]
        Clone["Clone Fork"]
        Changes["Make Changes"]
        Tests["Add Tests"]
        PreCommit["pre-commit install"]
        Lint["Code Quality Check"]
        TestSuite["Run Test Suite"]
        PR["Submit Pull Request"]
    end
    
    subgraph "Quality Gates"
        RuffCheck["make format_diff"]
        FormatCheck["make format"] 
        SpellCheck["make spell_fix"]
        TestCheck["make tests"]
    end
    
    subgraph "Validation Steps"
        ModifiedCode["Modified Code"]
        NewFeature["New Feature"]
        BugFix["Bug Fix"]
        TestCoverage["Test Coverage"]
    end
    
    Fork --> Clone
    Clone --> PreCommit
    PreCommit --> Changes
    Changes --> Tests
    Tests --> RuffCheck
    RuffCheck --> FormatCheck
    FormatCheck --> SpellCheck
    SpellCheck --> TestCheck
    TestCheck --> PR
    
    ModifiedCode --> TestCoverage
    NewFeature --> TestCoverage
    BugFix --> TestCoverage
```

**Complete Contribution Workflow**

### Code Quality Requirements

Before submitting a pull request, contributors must ensure:

1. **Linting compliance**: No ruff errors or warnings
2. **Format compliance**: Code formatted with ruff-format
3. **Test coverage**: All modified code includes tests
4. **Spell checking**: No spelling errors detected by codespell
5. **Dependency validation**: Poetry configuration is valid

Sources: [CONTRIBUTING.md:5-16](), [CONTRIBUTING.md:36-71]()

## Sample Datasets

The project includes sample datasets for development and testing purposes, located in the `examples/data/` directory.

### Available Sample Datasets

| Dataset | Description | Use Case |
|---------|-------------|----------|
| `heart.csv` | Heart disease dataset | Health data analysis, classification tasks |
| `loans_payments.csv` | Loan payment records | Financial data analysis, payment prediction |

### Dataset Structure

**Heart Disease Dataset** [examples/data/heart.csv:1-920]()
- **Records**: 919 patient records
- **Features**: Age, Sex, ChestPainType, RestingBP, Cholesterol, FastingBS, RestingECG, MaxHR, ExerciseAngina, Oldpeak, ST_Slope, HeartDisease
- **Use Cases**: Medical data analysis, binary classification

**Loan Payments Dataset** [examples/data/loans_payments.csv:1-502]()
- **Records**: 500 loan records  
- **Features**: Loan_ID, loan_status, Principal, terms, effective_date, due_date, paid_off_time, past_due_days, age, education, Gender
- **Status Types**: PAIDOFF, COLLECTION, COLLECTION_PAIDOFF
- **Use Cases**: Financial analysis, payment behavior prediction

These datasets are excluded from version control through [.gitignore:49-50]() but are maintained in the repository for consistent development and testing.

```mermaid
graph LR
    subgraph "Sample Data Usage"
        Examples["examples/data/"]
        HeartCSV["heart.csv<br/>Medical Dataset"]
        LoansCSV["loans_payments.csv<br/>Financial Dataset"]
        
        Testing["Development Testing"]
        Documentation["Example Scripts"]
        Tutorials["Tutorial Content"]
    end
    
    Examples --> HeartCSV
    Examples --> LoansCSV
    HeartCSV --> Testing
    HeartCSV --> Documentation
    LoansCSV --> Testing
    LoansCSV --> Tutorials
```

**Sample Dataset Integration**

Sources: [examples/data/heart.csv:1-920](), [examples/data/loans_payments.csv:1-502](), [.gitignore:49-50]()

## Release Process

The release process is currently manual and managed by developers with administrative rights to the repository. Releases typically occur when new features or bug fixes are ready for distribution.

The release workflow involves:
1. Creating a new release on GitHub
2. Publishing the new version to PyPI
3. Updating version numbers and documentation

Sources: [CONTRIBUTING.md:73-75]()