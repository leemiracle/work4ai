<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/open-data-scientist · page 1 Overview · fetched 2026-12-02 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [interpreter/README.md](interpreter/README.md)
- [open_data_scientist/__init__.py](open_data_scientist/__init__.py)
- [open_data_scientist/utils/executors.py](open_data_scientist/utils/executors.py)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

The Open Data Scientist is an AI-powered data analysis assistant that implements the ReAct (Reasoning + Acting) framework to autonomously perform comprehensive data science tasks. The system combines large language model reasoning with iterative Python code execution to analyze data, generate insights, and create detailed reports. This document provides a high-level overview of the system architecture, core components, and execution modes.

For detailed installation and setup instructions, see [Getting Started](#2). For comprehensive documentation of the core reasoning engine, see [ReAct Data Science Agent](#3.1). For execution environment details, see [Execution Environments](#3.2).

## System Architecture

The Open Data Scientist follows a modular architecture with clear separation between reasoning, execution, and interface layers:

### High-Level Component Diagram

```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["CLI: open-data-scientist"]
        PythonAPI["Python API: ReActDataScienceAgent"]
    end
    
    subgraph "Core Agent System"
        Agent["ReActDataScienceAgent"]
        StringUtils["utils/strings.py"]
        Executors["utils/executors.py"]
    end
    
    subgraph "Execution Backends"
        TCI["execute_code_tci()"]
        Internal["execute_code_internal()"]
    end
    
    subgraph "External Services"
        TogetherAPI["Together AI API"]
        DockerService["Docker Container :8123"]
    end
    
    subgraph "Data Management"
        FileUpload["collect_files()"]
        SessionMgmt["create_tci_session_with_data()"]
    end
    
    CLI --> Agent
    PythonAPI --> Agent
    Agent --> StringUtils
    Agent --> Executors
    Executors --> TCI
    Executors --> Internal
    TCI --> TogetherAPI
    Internal --> DockerService
    Agent --> FileUpload
    Agent --> SessionMgmt
```

Sources: [README.md:1-162](), [open_data_scientist/__init__.py:1-12](), [open_data_scientist/utils/executors.py:99-118]()

## Core Components

### ReAct Data Science Agent

The `ReActDataScienceAgent` class serves as the central orchestrator, implementing the ReAct framework through iterative cycles of:
- **Thought**: LLM reasoning about the current state
- **Action**: Python code generation and execution  
- **Observation**: Analysis of execution results

The agent maintains conversation history and performs up to 20 reasoning iterations by default to solve complex data science problems.

### Execution Factory Pattern

The system uses a factory pattern in `execute_code_factory()` to dynamically select execution backends:

| Executor Type | Function | Backend |
|---------------|----------|---------|
| `"tci"` | `execute_code_tci()` | Together Code Interpreter (Cloud) |
| `"internal"` | `execute_code_internal()` | Local Docker Container |

### File Management System

Data handling is centralized through the `collect_files()` function which:
- Recursively scans directories for supported file types (`.csv`, `.txt`, `.json`, `.py`)
- Handles UTF-8 text encoding 
- Excludes hidden files and Excel formats
- Prepares files for upload to execution environments

Sources: [open_data_scientist/utils/executors.py:17-56](), [open_data_scientist/utils/executors.py:99-118](), [open_data_scientist/utils/executors.py:286-323]()

## Execution Flow

The system follows a consistent execution pattern regardless of backend:

### ReAct Execution Flow Diagram

```mermaid
graph TD
    UserInput["User Task Input"] --> AgentInit["ReActDataScienceAgent.__init__()"]
    AgentInit --> DataUpload["collect_files() + create_tci_session_with_data()"]
    DataUpload --> ReActLoop["ReAct Iteration Loop"]
    
    subgraph "ReAct Cycle"
        ReActLoop --> LLMCall["LLM Call: DeepSeek-V3"]
        LLMCall --> ParseResponse["Parse Response for Code"]
        ParseResponse --> ExecutorFactory["execute_code_factory(executor_type)"]
        
        ExecutorFactory --> TCIPath["execute_code_tci()"]
        ExecutorFactory --> InternalPath["execute_code_internal()"]
        
        TCIPath --> TCIResult["TCI Response Processing"]
        InternalPath --> InternalResult["Docker Response Processing"]
        
        TCIResult --> UpdateHistory["Add to Conversation History"]
        InternalResult --> UpdateHistory
        
        UpdateHistory --> IterationCheck["iterations < max_iterations"]
        IterationCheck --> ReActLoop
    end
    
    IterationCheck --> FinalOutput["Final Analysis Report"]
```

Sources: [open_data_scientist/utils/executors.py:59-96](), [open_data_scientist/utils/executors.py:286-323](), [open_data_scientist/utils/executors.py:120-189]()

## Key Interfaces

### Command Line Interface

The primary entry point is the `open-data-scientist` CLI command defined in `pyproject.toml`:

```
[project.scripts]
open-data-scientist = "open_data_scientist.cli:main"
```

Key CLI parameters include:
- `--executor {tci,internal}`: Execution backend selection
- `--model`: LLM model specification (default: `deepseek-ai/DeepSeek-V3`)
- `--iterations`: Maximum reasoning iterations (default: 20)
- `--data-dir`: Directory for automatic file upload
- `--write-report`: Generate analysis report

### Python API

Direct programmatic access through the `ReActDataScienceAgent` class:

```python
from open_data_scientist.codeagent import ReActDataScienceAgent

agent = ReActDataScienceAgent(
    executor="tci",
    data_dir="path/to/data",
    max_iterations=10
)
result = agent.run("Analyze the uploaded data")
```

Sources: [README.md:88-141](), [pyproject.toml:50-51](), [open_data_scientist/__init__.py:9-12]()

## Distribution and Packaging

### PyPI Package Structure

The system is distributed as `open-data-scientist` version `0.1.0a2` with the following key characteristics:

| Attribute | Value |
|-----------|-------|
| Package Name | `open-data-scientist` |
| Python Version | `>=3.10` |
| Main Module | `open_data_scientist` |
| Entry Point | `open_data_scientist.cli:main` |
| License | MIT |

### Core Dependencies

The package requires key dependencies for AI, data science, and infrastructure:

```mermaid
graph LR
    Package["open-data-scientist"] --> AIStack["together>=1.0.0<br/>huggingface-hub>=0.32.1"]
    Package --> DataStack["pandas>=2.2.3<br/>numpy>=2.2.6<br/>scipy>=1.15.3"]
    Package --> MLStack["scikit-learn>=1.3.0<br/>datasets>=3.6.0"]
    Package --> VizStack["matplotlib>=3.7.0<br/>seaborn>=0.12.0"]
    Package --> InfraStack["requests>=2.31.0<br/>rich>=14.0.0<br/>ipython>=9.2.0"]
```

### Docker Infrastructure

For local execution, the system includes a containerized Python interpreter service accessible at `http://localhost:8123` with FastAPI endpoints for code execution, session management, and file upload.

Sources: [pyproject.toml:5-40](), [pyproject.toml:50-56](), [interpreter/README.md:1-27]()

## Security Model

The system implements different security models based on execution mode:

- **TCI Mode**: Files uploaded to Together AI cloud infrastructure with managed isolation
- **Internal Mode**: Docker container isolation with limited host directory access
- **Session Management**: Basic session isolation for variables, with shared module state

For detailed security considerations and limitations, see [Docker Interpreter Service](#5.1).

Sources: [README.md:158-162](), [interpreter/README.md:27-96]()

---

