<!-- source: DeepWiki mcp.deepwiki.com · repo sinaptik-ai/pandas-ai · page 2 Getting Started · fetched 2026-11-19 -->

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

