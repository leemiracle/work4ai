# Page: Overview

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

# Page: Getting Started

# Getting Started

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



This document provides installation instructions, initial setup, and quick start guide for the Open Data Scientist system. It covers the basic steps needed to install, configure, and run your first data analysis session using either cloud-based (TCI) or local Docker execution.

For detailed information about the system architecture and components, see [Core Architecture](#3). For advanced development setup including Docker service configuration, see [Development Environment](#5).

## Prerequisites

Before installing Open Data Scientist, ensure you have the following requirements:

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Python | 3.10+ | Core runtime environment |
| Together AI API Key | - | Required for TCI cloud execution |
| Docker & Docker Compose | Latest | Optional, for local execution mode |
| uv (recommended) | Latest | Fast Python package manager |

### API Key Setup

You'll need a Together AI API key to use the cloud execution mode. Get one at [together.ai](https://together.ai) and set it as an environment variable:

```bash
export TOGETHER_API_KEY="your-api-key-here"
```

Sources: [README.md:23-24](), [README.md:45](), [README.md:67-68]()

## Installation Methods

### Method 1: PyPI Installation (Recommended)

The simplest way to get started is installing the pre-built package from PyPI:

```bash
pip install open-data-scientist
```

This installs the `open-data-scientist` CLI command and makes the Python API available for import.

**Installation Flow Diagram**

```mermaid
graph TD
    Start["User starts installation"] --> PyPI["pip install open-data-scientist"]
    PyPI --> Dependencies["Install dependencies"]
    Dependencies --> CLIAvailable["CLI command available"]
    Dependencies --> PythonAPI["Python API available"]
    
    subgraph "Dependencies Installed"
        MLStack["together>=1.0.0<br/>pandas>=2.2.3<br/>numpy>=2.2.6"]
        DataStack["matplotlib>=3.7.0<br/>seaborn>=0.12.0<br/>scikit-learn>=1.3.0"]
        InfraStack["ipython>=9.2.0<br/>rich>=14.0.0<br/>requests>=2.31.0"]
    end
    
    Dependencies --> MLStack
    Dependencies --> DataStack  
    Dependencies --> InfraStack
    
    CLIAvailable --> Ready["Ready to use"]
    PythonAPI --> Ready
```

Sources: [README.md:17-20](), [pyproject.toml:27-40](), [pyproject.toml:50-51]()

### Method 2: Source Installation

For development or customization, install from source:

```bash
# Install uv package manager
curl -LsSf https://astral.sh/uv/install.sh | sh

# Create and activate virtual environment
uv venv --python=3.12
source .venv/bin/activate

# Install in development mode
uv pip install -e .
```

This method provides access to the full source code and enables modifications to the system.

Sources: [README.md:56-64]()

## Execution Mode Configuration

Open Data Scientist supports two execution modes for running Python code. The choice affects where your code runs and how your data is handled.

**Execution Mode Decision Flow**

```mermaid
graph TD
    UserTask["User has data analysis task"] --> ModeChoice{"Choose execution mode"}
    
    ModeChoice -->|"--executor tci"| TCISetup["TCI Cloud Mode"]
    ModeChoice -->|"--executor internal"| DockerSetup["Docker Local Mode"]
    
    subgraph "TCI Cloud Configuration"
        TCISetup --> APIKeyCheck["Check TOGETHER_API_KEY"]
        APIKeyCheck --> TCIReady["Ready for cloud execution"]
    end
    
    subgraph "Docker Local Configuration"  
        DockerSetup --> DockerCheck["Check Docker availability"]
        DockerCheck --> DockerBuild["docker-compose up --build -d"]
        DockerBuild --> HealthCheck["Health check :8123"]
        HealthCheck --> DockerReady["Ready for local execution"]
    end
    
    TCIReady --> Execute["execute_code_tci()"]
    DockerReady --> Execute2["execute_code_internal()"]
```

Sources: [open_data_scientist/utils/executors.py:99-118](), [README.md:143-157]()

### TCI Cloud Mode (Default Recommended)

TCI mode executes code in Together AI's cloud environment. Setup is minimal:

```bash
# Set API key
export TOGETHER_API_KEY="your-api-key-here"

# Run with TCI mode
open-data-scientist --executor tci
```

**Characteristics:**
- Files uploaded to Together AI servers
- Pre-configured environment with ML libraries
- Automatic session management
- Plot saving capabilities

Sources: [README.md:21-28](), [README.md:147-157]()

### Docker Internal Mode

Docker mode executes code locally in an isolated container. Requires Docker setup:

```bash
# Start Docker service
cd interpreter
docker-compose up --build -d

# Verify service is running
curl http://localhost:8123/health

# Run with internal mode
open-data-scientist --executor internal
```

**Characteristics:**
- All processing stays local
- Custom Docker environment
- Limited session isolation
- Direct file system access

Sources: [README.md:71-83](), [interpreter/README.md:11-25](), [open_data_scientist/utils/executors.py:105-112]()

## First Run Examples

### Basic Cloud Execution

Start with a simple data analysis task using TCI mode:

```bash
# Basic TCI execution
open-data-scientist --executor tci

# With custom model and iterations
open-data-scientist --executor tci --model "deepseek-ai/DeepSeek-V3" --iterations 15

# With data directory upload
open-data-scientist --executor tci --data-dir ./my_data --write-report
```

### Local Docker Execution

```bash
# Basic local execution
open-data-scientist

# With specific data directory
open-data-scientist --data-dir /path/to/data

# Multiple options combined
open-data-scientist --model "deepseek-ai/DeepSeek-V3" --iterations 20 --data-dir ./data
```

### Python API Usage

For programmatic access, use the Python API directly:

```python
from open_data_scientist.codeagent import ReActDataScienceAgent

# Cloud execution
agent = ReActDataScienceAgent(
    executor="tci",
    data_dir="path/to/data",
    max_iterations=10
)

# Local execution  
agent = ReActDataScienceAgent(
    executor="internal",
    data_dir="path/to/data", 
    max_iterations=10
)

result = agent.run("Explore the uploaded CSV files and create summary statistics")
```

Sources: [README.md:92-107](), [README.md:121-141](), [open_data_scientist/__init__.py:9-10]()

## Command Line Options Reference

| Option | Short | Description | Default |
|--------|-------|-------------|---------|
| `--model` | `-m` | Language model to use | `deepseek-ai/DeepSeek-V3` |
| `--iterations` | `-i` | Maximum reasoning iterations | `20` |
| `--executor` | `-e` | Execution mode: `tci` or `internal` | `internal` |
| `--data-dir` | `-d` | Data directory to upload | Current directory |
| `--session-id` | `-s` | Reuse existing session ID | Auto-generated |
| `--write-report` | - | Generate analysis report | False |
| `--help` | `-h` | Show help message | - |

Sources: [README.md:111-118]()

## Verification Steps

### Test TCI Mode

Verify cloud execution is working:

```bash
# Test basic TCI functionality
open-data-scientist --executor tci
# When prompted, enter: "print('Hello from TCI!')"
```

Expected output should show successful code execution and session ID.

### Test Docker Mode

Verify local Docker execution:

```bash
# Check Docker service health
curl http://localhost:8123/health

# Test basic execution
open-data-scientist --executor internal  
# When prompted, enter: "import pandas as pd; print(pd.__version__)"
```

Expected output should show pandas version and successful execution.

**Verification Flow Diagram**

```mermaid
graph TD
    Start["Installation complete"] --> TestChoice{"Test which mode?"}
    
    TestChoice --> TCITest["Test TCI mode"]
    TestChoice --> DockerTest["Test Docker mode"]
    
    subgraph "TCI Verification"
        TCITest --> TCIApiKey["Verify TOGETHER_API_KEY set"]
        TCIApiKey --> TCIExecute["Run simple code"]
        TCIExecute --> TCISuccess["See session ID and output"]
    end
    
    subgraph "Docker Verification"
        DockerTest --> DockerHealth["curl localhost:8123/health"]
        DockerHealth --> DockerExecute["Run simple code"]
        DockerExecute --> DockerSuccess["See execution results"]
    end
    
    TCISuccess --> Ready["System ready for use"]
    DockerSuccess --> Ready
```

Sources: [open_data_scientist/utils/executors.py:105-112](), [interpreter/README.md:17-20]()

## Next Steps

Once installation is complete and verified:

1. **Explore Examples**: See [Examples and Use Cases](#7) for detailed analysis walkthroughs
2. **Read Architecture**: Understand the system design in [Core Architecture](#3)  
3. **Advanced Configuration**: Set up development environment in [Development Environment](#5)
4. **Evaluation**: Learn about performance testing in [Evaluation Framework](#6)

## Important Considerations

### Privacy Warning
- **TCI Mode**: Files are uploaded to Together AI's cloud servers
- **Docker Mode**: All processing stays local but has directory access limitations

### Session Management
- TCI sessions are automatically managed by Together AI
- Docker sessions have limited isolation between concurrent users
- Use `--session-id` to reuse existing sessions

### File Handling
The system automatically handles common file types including `.csv`, `.txt`, `.json`, `.py` files. Excel files (`.xlsx`, `.xls`) are skipped during upload.

Sources: [README.md:158-161](), [interpreter/README.md:66-78](), [open_data_scientist/utils/executors.py:40-51]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [interpreter/README.md](interpreter/README.md)
- [open_data_scientist/codeagent.py](open_data_scientist/codeagent.py)
- [open_data_scientist/utils/executors.py](open_data_scientist/utils/executors.py)

</details>



This document provides an overview of the Open Data Scientist system's core architectural components, design patterns, and execution flow. It covers the system's dual execution model, ReAct framework implementation, and key architectural decisions that enable flexible AI-powered data analysis.

For specific implementation details of the ReAct agent, see [ReAct Data Science Agent](#3.1). For execution environment configuration and usage, see [Execution Environments](#3.2). For code execution internals, see [Code Execution Engine](#3.3).

## System Overview

The Open Data Scientist implements a **ReAct (Reasoning + Acting) framework** with a **dual execution architecture** that supports both cloud-based and local Docker-based code execution. The system is built around the `ReActDataScienceAgent` class which orchestrates the reasoning loop, code execution, and result processing.

### High-Level Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["CLI Tool<br/>open-data-scientist"]
        PythonAPI["Python API<br/>ReActDataScienceAgent"]
    end
    
    subgraph "Core Agent System"
        Agent["ReActDataScienceAgent<br/>codeagent.py"]
        PromptSystem["PROMPT_TEMPLATE<br/>strings.py"]
        ExecutorFactory["execute_code_factory()<br/>executors.py"]
    end
    
    subgraph "Execution Backends"
        TCI["TCI Backend<br/>execute_code_tci()"]
        Internal["Internal Backend<br/>execute_code_internal()"]
    end
    
    subgraph "External Services"
        TogetherAPI["Together AI API<br/>Code Interpreter"]
        DockerService["Docker Container<br/>localhost:8123"]
    end
    
    subgraph "Data Management"
        FileCollector["collect_files()<br/>executors.py"]
        TCIUploader["upload_files_tci()<br/>executors.py"]
        InternalUploader["upload_file_internal()<br/>executors.py"]
    end
    
    CLI --> Agent
    PythonAPI --> Agent
    
    Agent --> PromptSystem
    Agent --> ExecutorFactory
    
    ExecutorFactory --> TCI
    ExecutorFactory --> Internal
    
    TCI --> TogetherAPI
    Internal --> DockerService
    
    Agent --> FileCollector
    FileCollector --> TCIUploader
    FileCollector --> InternalUploader
    
    TCIUploader --> TogetherAPI
    InternalUploader --> DockerService
```

**Sources:** [open_data_scientist/codeagent.py:30-57](), [open_data_scientist/utils/executors.py:99-118](), [README.md:1-162]()

## Core Components

### ReAct Agent Architecture

The `ReActDataScienceAgent` class serves as the central orchestrator implementing the ReAct pattern with the following key responsibilities:

| Component | File Location | Purpose |
|-----------|---------------|---------|
| `ReActDataScienceAgent` | [open_data_scientist/codeagent.py:30]() | Main agent class implementing ReAct loop |
| `llm_call()` | [open_data_scientist/codeagent.py:58-67]() | Language model interaction |
| `parse_response()` | [open_data_scientist/codeagent.py:69-106]() | Extract thoughts and actions from LLM responses |
| `run()` | [open_data_scientist/codeagent.py:109-223]() | Main execution loop |

```mermaid
graph TD
    subgraph "ReActDataScienceAgent Class"
        Constructor["__init__()<br/>Initialize agent, executor, session"]
        LLMCall["llm_call()<br/>Call Together AI API"]
        ParseResponse["parse_response()<br/>Extract thought and action"]
        RunLoop["run()<br/>Main ReAct execution loop"]
    end
    
    subgraph "Agent State"
        History["self.history<br/>Conversation messages"]
        SessionID["self.session_id<br/>Execution session"]
        Executor["self.executor<br/>Code execution function"]
        Model["self.model<br/>LLM model name"]
    end
    
    subgraph "External Dependencies"
        TogetherClient["together.Client()<br/>LLM API client"]
        ExecutorFunc["execute_code_factory()<br/>Backend selection"]
    end
    
    Constructor --> History
    Constructor --> SessionID
    Constructor --> Executor
    Constructor --> Model
    
    Constructor --> TogetherClient
    Constructor --> ExecutorFunc
    
    RunLoop --> LLMCall
    RunLoop --> ParseResponse
    RunLoop --> Executor
    
    LLMCall --> TogetherClient
    ParseResponse --> History
```

**Sources:** [open_data_scientist/codeagent.py:30-57](), [open_data_scientist/codeagent.py:58-106]()

### Execution Backend Factory

The system uses a factory pattern to abstract execution backends through `execute_code_factory()`:

```mermaid
graph LR
    subgraph "Factory Pattern"
        Factory["execute_code_factory(type)<br/>executors.py:99"]
        TCICheck["type == 'tci'"]
        InternalCheck["type == 'internal'"]
        HealthCheck["Docker Health Check<br/>GET /health"]
    end
    
    subgraph "Backend Functions"
        TCIExecutor["execute_code_tci()<br/>executors.py:286"]
        InternalExecutor["execute_code_internal()<br/>executors.py:120"]
    end
    
    Factory --> TCICheck
    Factory --> InternalCheck
    
    TCICheck --> TCIExecutor
    InternalCheck --> HealthCheck
    HealthCheck --> InternalExecutor
```

The factory performs backend-specific validation:
- **TCI mode**: Validates Together API key via environment variable
- **Internal mode**: Performs health check on Docker service at `localhost:8123`

**Sources:** [open_data_scientist/utils/executors.py:99-118](), [open_data_scientist/utils/executors.py:105-112]()

## ReAct Execution Flow

The ReAct framework implements an iterative **Thought → Action → Observation** cycle:

```mermaid
graph TD
    Start["User Input"] --> Initialize["Initialize ReActDataScienceAgent"]
    Initialize --> History["Add to self.history<br/>system + user messages"]
    
    subgraph "ReAct Loop"
        LLMCall["llm_call()<br/>Generate response"]
        Parse["parse_response()<br/>Extract thought/action"]
        Decision{"Response Type?"}
        
        ThoughtAction["Thought + Action Input<br/>Python code block"]
        FinalAnswer["Final Answer<br/>Task completion"]
        
        Execute["self.executor(code, session_id)<br/>Execute Python code"]
        ProcessResult["get_execution_summary()<br/>Format observation"]
        UpdateHistory["Add to self.history<br/>assistant + user roles"]
        
        IterationCheck{"current_iteration <<br/>max_iterations?"}
    end
    
    History --> LLMCall
    LLMCall --> Parse
    Parse --> Decision
    
    Decision --> ThoughtAction
    Decision --> FinalAnswer
    
    ThoughtAction --> Execute
    Execute --> ProcessResult
    ProcessResult --> UpdateHistory
    UpdateHistory --> IterationCheck
    
    IterationCheck --> LLMCall
    IterationCheck --> MaxReached["Max Iterations Reached"]
    
    FinalAnswer --> Complete["Task Complete"]
    MaxReached --> Complete
```

### Session Management

The system maintains execution state through session IDs:

| Execution Mode | Session Management | Session Validation |
|----------------|-------------------|-------------------|
| TCI | `response.data.session_id` | Automatic via Together API |
| Internal | Docker container sessions | Health check + session persistence |

**Sources:** [open_data_scientist/codeagent.py:109-223](), [open_data_scientist/codeagent.py:169-176]()

## Data Flow Architecture

### File Upload and Processing

```mermaid
graph TD
    subgraph "File Collection"
        DataDir["data_dir parameter"]
        CollectFiles["collect_files(directory)<br/>executors.py:17"]
        FileFiltering["Filter by extensions<br/>.csv, .txt, .json, .py"]
    end
    
    subgraph "Upload Routing"
        ExecutorType{"executor type?"}
        TCIUpload["upload_files_tci()<br/>executors.py:325"]
        InternalUpload["upload_file_internal()<br/>executors.py:192"]
    end
    
    subgraph "Backend Processing"
        TCISession["create_tci_session_with_data()<br/>executors.py:59"]
        DockerAPI["POST /upload<br/>localhost:8123"]
    end
    
    DataDir --> CollectFiles
    CollectFiles --> FileFiltering
    FileFiltering --> ExecutorType
    
    ExecutorType --> TCIUpload
    ExecutorType --> InternalUpload
    
    TCIUpload --> TCISession
    InternalUpload --> DockerAPI
```

### Code Execution Data Flow

The execution flow varies by backend but follows a consistent interface:

```mermaid
graph TD
    subgraph "Execution Request"
        CodeInput["Python code string"]
        SessionID["session_id (optional)"]
        ExecutorCall["self.executor(code, session_id)"]
    end
    
    subgraph "Backend Processing"
        TCIPath["TCI: code_interpreter.run()"]
        InternalPath["Internal: POST /execute"]
    end
    
    subgraph "Result Processing"
        RawResult["Backend-specific response"]
        Standardize["Standardize to common format"]
        ExecutionSummary["get_execution_summary()<br/>strings.py"]
    end
    
    subgraph "Common Result Format"
        Status["status: success/failure"]
        Outputs["outputs: list of results"]
        Errors["errors: list of error messages"]
        NewSessionID["session_id: updated session"]
    end
    
    CodeInput --> ExecutorCall
    SessionID --> ExecutorCall
    
    ExecutorCall --> TCIPath
    ExecutorCall --> InternalPath
    
    TCIPath --> RawResult
    InternalPath --> RawResult
    
    RawResult --> Standardize
    Standardize --> ExecutionSummary
    
    ExecutionSummary --> Status
    ExecutionSummary --> Outputs
    ExecutionSummary --> Errors
    ExecutionSummary --> NewSessionID
```

**Sources:** [open_data_scientist/utils/executors.py:17-56](), [open_data_scientist/utils/executors.py:286-323](), [open_data_scientist/utils/executors.py:120-189]()

## Error Handling and Resilience

The system implements several error handling mechanisms:

### Session Consistency Validation

```python
# Session ID validation in ReActDataScienceAgent.run()
if execution_result and "session_id" in execution_result:
    new_session_id = execution_result["session_id"]
    if self.session_id is not None and new_session_id != self.session_id:
        raise SessionSwapError("Session ID changed unexpectedly")
```

### Backend Health Validation

The internal executor performs health checks before execution:

```python
# Health check in execute_code_factory()
health_response = requests.get(f"{base_url}/health", timeout=5)
if health_response.status_code != 200:
    raise requests.exceptions.RequestException("Health check failed")
```

**Sources:** [open_data_scientist/codeagent.py:171-175](), [open_data_scientist/utils/executors.py:106-112](), [open_data_scientist/codeagent.py:26-27]()

## Configuration and Extensibility

The architecture supports configuration through several mechanisms:

| Configuration | Location | Default Value |
|---------------|----------|---------------|
| `reasoning_model` | [open_data_scientist/codeagent.py:21]() | `"deepseek-ai/DeepSeek-V3"` |
| `max_iterations` | [open_data_scientist/codeagent.py:22]() | `20` |
| `temperature` | [open_data_scientist/codeagent.py:23]() | `0.1` |
| `CODE_INTERPRETER_URL` | Environment variable | `"http://localhost:8123"` |

The modular design allows for easy extension of execution backends by implementing the common interface expected by `execute_code_factory()`.

**Sources:** [open_data_scientist/codeagent.py:21-24](), [open_data_scientist/utils/executors.py:105](), [open_data_scientist/utils/executors.py:139]()

---

# Page: ReAct Data Science Agent

# ReAct Data Science Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [open_data_scientist/codeagent.py](open_data_scientist/codeagent.py)

</details>



This document covers the core `ReActDataScienceAgent` class implementation, which serves as the primary reasoning engine for the Open Data Scientist system. The agent follows the ReAct (Reasoning + Acting) framework to iteratively solve data science problems through a cycle of thinking, acting, and observing results.

For information about execution environments that the agent coordinates with, see [Execution Environments](#3.2). For details about the CLI and Python API interfaces that initialize the agent, see [User Interfaces](#4).

## Architecture Overview

The `ReActDataScienceAgent` class implements a sophisticated reasoning loop that combines large language model inference with code execution capabilities. The agent maintains conversation state, handles multiple execution backends, and provides rich terminal output for user interaction.

### ReAct Agent Class Structure

```mermaid
classDiagram
    class ReActDataScienceAgent {
        -Client client
        -str session_id
        -str model
        -int max_iterations
        -str data_dir
        -dict system_prompt
        -list history
        -Callable executor
        +__init__(session_id, model, max_iterations, executor, data_dir)
        +llm_call() str
        +parse_response() tuple
        +run(user_input) str
    }
    
    class SessionSwapError {
        +Exception
    }
    
    class Console {
        +print()
        +Panel()
        +Syntax()
    }
    
    class Client {
        +chat.completions.create()
    }
    
    ReActDataScienceAgent --> Client : "uses Together API"
    ReActDataScienceAgent --> Console : "rich output"
    ReActDataScienceAgent ..> SessionSwapError : "raises"
    
    note for ReActDataScienceAgent "reasoning_model = 'deepseek-ai/DeepSeek-V3'\nmax_iterations = 20\ntemperature = 0.1"
```

**Sources:** [open_data_scientist/codeagent.py:30-56]()

### ReAct Reasoning Loop Flow

The agent follows a structured reasoning pattern where each iteration consists of generating a thought, taking an action (executing code), and observing the results.

```mermaid
flowchart TD
    Start["run(user_input)"] --> Init["Initialize history with user_input"]
    Init --> LoopCheck{"current_iteration < max_iterations"}
    
    LoopCheck -->|Yes| ParseResp["parse_response()"]
    ParseResp --> LLMCall["llm_call()"]
    LLMCall --> ParseResult{"Parse LLM Response"}
    
    ParseResult -->|"Final Answer:"| FinalAnswer["Display final answer\nReturn result"]
    ParseResult -->|"Action Input:"| ExtractCode["Extract thought and action_input"]
    ParseResult -->|Invalid Format| FormatError["Add format error to history"]
    
    ExtractCode --> DisplayThought["Console: Thought Panel"]
    DisplayThought --> DisplayAction["Console: Action Panel (Syntax highlighted)"]
    DisplayAction --> ExecuteCode["executor(action_input, session_id)"]
    
    ExecuteCode --> CheckSession{"execution_result contains session_id?"}
    CheckSession -->|Yes, Different| SessionError["Raise SessionSwapError"]
    CheckSession -->|Yes, Same| UpdateSession["Update self.session_id"]
    CheckSession -->|No| ProcessResult["Process execution result"]
    
    UpdateSession --> ProcessResult
    ProcessResult --> DisplayResult["print_rich_execution_result()"]
    DisplayResult --> UpdateHistory["Add to self.history:\n- assistant: thought + action\n- user: observation"]
    
    UpdateHistory --> IncrementIter["current_iteration += 1"]
    FormatError --> IncrementIter
    IncrementIter --> LoopCheck
    
    LoopCheck -->|No| MaxIterError["Display max iterations warning"]
    MaxIterError --> End["Return result"]
    FinalAnswer --> End
    SessionError --> FatalExit["sys.exit(1)"]
    
    ExecuteCode -->|Exception| CatchError["Add error to history\nIncrement iteration"]
    CatchError --> LoopCheck
```

**Sources:** [open_data_scientist/codeagent.py:109-224]()

## Core Components

### Language Model Integration

The agent uses the Together AI client to communicate with the DeepSeek-V3 model for reasoning:

```mermaid
sequenceDiagram
    participant Agent as "ReActDataScienceAgent"
    participant Client as "Together Client"
    participant Model as "deepseek-ai/DeepSeek-V3"
    
    Agent->>Client: llm_call()
    Client->>Model: chat.completions.create(model, messages, temperature=0.1, max_tokens=20000)
    Model-->>Client: response.choices[0].message.content
    Client-->>Agent: str response
    Agent->>Agent: parse_response()
```

The `llm_call()` method handles all communication with the language model, using consistent parameters:
- **Model**: `deepseek-ai/DeepSeek-V3` 
- **Temperature**: `0.1` (low for consistent reasoning)
- **Max Tokens**: `20000` (allows for detailed responses)

**Sources:** [open_data_scientist/codeagent.py:21-23](), [open_data_scientist/codeagent.py:58-67]()

### Response Parsing Logic

The `parse_response()` method extracts structured information from LLM responses using pattern matching:

| Response Pattern | Extraction Method | Return Value |
|-----------------|-------------------|--------------|
| Contains "Action Input:" | Extract thought + code block | `(thought, action_input)` |
| Contains "Final Answer:" | Extract final answer | `(final_answer, None)` |
| Invalid format | Generate error message | `(error_thought, error_action)` |

The method uses regex pattern `r"```(?:python)?\s*(.*?)\s*```"` to extract Python code blocks from the "Action Input:" section.

**Sources:** [open_data_scientist/codeagent.py:69-106]()

### Conversation History Management

The agent maintains a conversation history following OpenAI's chat format:

```mermaid
graph TD
    SystemPrompt["system: PROMPT_TEMPLATE['DATA_SCIENCE_AGENT']"] --> UserInput["user: Initial task"]
    UserInput --> AssistantThought["assistant: 'Thought: ...\nAction Input: ```python\n...\n```'"]
    AssistantThought --> UserObservation["user: 'Observation: execution_summary'"]
    UserObservation --> NextIteration["Next ReAct cycle..."]
    
    SystemPrompt -.-> HistoryList["self.history = [...]"]
    UserInput -.-> HistoryList
    AssistantThought -.-> HistoryList
    UserObservation -.-> HistoryList
```

The history structure enables the model to maintain context across iterations and learn from execution results.

**Sources:** [open_data_scientist/codeagent.py:47-48](), [open_data_scientist/codeagent.py:185-193]()

## Executor Integration

The agent integrates with different execution backends through the factory pattern:

```mermaid
graph LR
    Agent["ReActDataScienceAgent"] --> ExecutorFactory["execute_code_factory(executor)"]
    ExecutorFactory -->|"internal"| InternalExec["Internal Docker Executor"]
    ExecutorFactory -->|"tci"| TCIExec["TCI Cloud Executor"]
    
    InternalExec --> DockerAPI["Docker Service :8123"]
    TCIExec --> TogetherAPI["Together Code Interpreter"]
    
    Agent --> DataUpload{"data_dir provided?"}
    DataUpload -->|"executor='tci'"| TCISession["create_tci_session_with_data()"]
    DataUpload -->|"executor='internal'"| InternalUpload["upload_file_internal()"]
```

The executor is stored as a `Callable` that accepts `(action_input, session_id)` and returns execution results.

**Sources:** [open_data_scientist/codeagent.py:50-56]()

## Error Handling and Safety

### Session Management

The agent includes session integrity checks to prevent data corruption:

```python
if execution_result and "session_id" in execution_result:
    new_session_id = execution_result["session_id"]
    if self.session_id is not None and new_session_id != self.session_id:
        raise SessionSwapError("Session ID changed unexpectedly")
```

When a `SessionSwapError` occurs, the program terminates with `sys.exit(1)` to prevent data corruption.

**Sources:** [open_data_scientist/codeagent.py:26-27](), [open_data_scientist/codeagent.py:171-175](), [open_data_scientist/codeagent.py:198-203]()

### Iteration Limits and Recovery

The agent implements several safety mechanisms:

| Safety Feature | Implementation | Purpose |
|---------------|----------------|---------|
| Max iterations | `current_iteration < self.max_iterations` | Prevent infinite loops |
| Exception handling | Try-catch around execution | Continue on errors |
| Format validation | Parse response structure | Handle malformed LLM output |

**Sources:** [open_data_scientist/codeagent.py:127](), [open_data_scientist/codeagent.py:204-215](), [open_data_scientist/codeagent.py:217-221]()

## Rich Console Output

The agent provides structured visual feedback using the `rich` library:

```mermaid
graph TD
    Startup["🚀 Startup Panel"] --> ThoughtPanel["🤔 Thought Panel"]
    ThoughtPanel --> ActionPanel["🛠️ Action Panel (Syntax highlighted)"]
    ActionPanel --> ResultPanel["📊 Result Panel"]
    ResultPanel --> RuleBar["Rule separator"]
    RuleBar --> NextIteration["Next iteration..."]
    
    FinalAnswer["🎯 Final Answer Panel"]
    MaxIter["⚠️ Max iterations warning"]
    Error["❌ Error messages"]
```

Each panel type uses specific styling and emojis for visual consistency and easy scanning of output.

**Sources:** [open_data_scientist/codeagent.py:115-125](), [open_data_scientist/codeagent.py:145-166](), [open_data_scientist/codeagent.py:177-180]()

---

# Page: Execution Environments

# Execution Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [interpreter/README.md](interpreter/README.md)
- [open_data_scientist/utils/executors.py](open_data_scientist/utils/executors.py)

</details>



This document covers the dual execution environments supported by the Open Data Scientist system: cloud-based execution via Together Code Interpreter (TCI) and local execution via Docker containers. It explains the architecture, implementation, and trade-offs between these execution modes.

For information about the overall system architecture, see [Core Architecture](#3). For details about the Docker interpreter service implementation, see [Docker Interpreter Service](#5.1).

## Execution Mode Overview

The Open Data Scientist system supports two distinct execution environments for running Python code generated by the ReAct agent. Each environment offers different characteristics regarding security, performance, file handling, and deployment requirements.

### Execution Environment Comparison

| Feature | TCI (Together Code Interpreter) | Internal (Docker) |
|---------|--------------------------------|-------------------|
| **Location** | Cloud-based (Together AI) | Local Docker container |
| **Setup** | API key only | Docker + docker-compose |
| **File Privacy** | Files uploaded to cloud | Files stay local |
| **Session Isolation** | Full isolation per session | Limited isolation (shared global state) |
| **Concurrent Usage** | Multiple users safely | Single-user recommended |
| **Plot Persistence** | Plots saved to disk | Plots not saved |
| **Dependencies** | Pre-installed ML environment | Custom Docker environment |

### Execution Mode Selection

The system uses a factory pattern implemented in the `execute_code_factory()` function to determine which executor to use based on user preference.

```mermaid
graph TD
    UserRequest["User Request"] --> ExecutorFactory["execute_code_factory(type)"]
    
    ExecutorFactory --> TCICheck{"`type == 'tci'`"}
    ExecutorFactory --> InternalCheck{"`type == 'internal'`"}
    
    TCICheck -->|Yes| TCIExecutor["execute_code_tci()"]
    InternalCheck -->|Yes| HealthCheck["Docker Health Check :8123"]
    
    HealthCheck --> HealthOK{"`Health OK?`"}
    HealthOK -->|Yes| InternalExecutor["execute_code_internal()"]
    HealthOK -->|No| SystemExit["sys.exit(1)"]
    
    TCIExecutor --> TCIExecution["TCI Cloud Execution"]
    InternalExecutor --> DockerExecution["Docker Container Execution"]
    
    style ExecutorFactory fill:#f9f9f9
    style HealthCheck fill:#fff3e0
    style SystemExit fill:#ffebee
```

**Sources:** [open_data_scientist/utils/executors.py:99-118](), [README.md:143-157]()

## TCI (Cloud) Execution Environment

The TCI execution environment leverages Together AI's cloud-based code interpreter service for running Python code in a managed, scalable environment.

### TCI Architecture

```mermaid
graph TB
    Agent["ReActDataScienceAgent"] --> TCIExecutor["execute_code_tci()"]
    
    subgraph "TCI Session Management"
        TCIExecutor --> SessionCheck{"`session_id provided?`"}
        SessionCheck -->|No| NewSession["Create new session"]
        SessionCheck -->|Yes| ExistingSession["Use existing session"]
    end
    
    subgraph "Together AI Cloud"
        NewSession --> TCIService["Together Code Interpreter API"]
        ExistingSession --> TCIService
        TCIService --> CloudExecution["Python Code Execution"]
        CloudExecution --> TCIResponse["Execution Response"]
    end
    
    subgraph "Response Processing"
        TCIResponse --> OutputParser["Parse outputs[] array"]
        OutputParser --> ErrorHandler["Handle errors[] if present"]
        ErrorHandler --> ResultReturn["Return formatted result"]
    end
    
    Agent --> FileUpload["upload_files_tci()"]
    FileUpload --> TCIService
    
    style TCIService fill:#e8f5e8
    style CloudExecution fill:#f0f8ff
```

**Sources:** [open_data_scientist/utils/executors.py:286-323](), [open_data_scientist/utils/executors.py:325-366]()

### TCI Session Creation and File Handling

The `create_tci_session_with_data()` function manages the initialization of TCI sessions with optional file uploads:

```mermaid
graph TD
    DataDir["data_dir parameter"] --> DirExists{"`Directory exists?`"}
    
    DirExists -->|Yes| CollectFiles["collect_files(data_dir)"]
    DirExists -->|No| NoSession["Return None"]
    
    CollectFiles --> FileCheck{"`Files found?`"}
    FileCheck -->|Yes| UploadFiles["upload_files_tci(files)"]
    FileCheck -->|No| NoFiles["No valid files message"]
    
    UploadFiles --> SessionExtract["Extract session_id from response"]
    SessionExtract --> SessionReturn["Return session_id"]
    
    NoFiles --> NoSession
    
    style CollectFiles fill:#fff3e0
    style UploadFiles fill:#e8f5e8
```

The `collect_files()` function supports multiple file types including CSV, TXT, JSON, and Python files, with special handling for text encoding and binary file exclusion.

**Sources:** [open_data_scientist/utils/executors.py:59-97](), [open_data_scientist/utils/executors.py:17-56]()

## Internal (Docker) Execution Environment

The internal execution environment runs Python code within a local Docker container, providing isolation while keeping data and execution completely local.

### Docker Execution Architecture

```mermaid
graph TB
    Agent["ReActDataScienceAgent"] --> InternalExecutor["execute_code_internal()"]
    
    subgraph "Health Check & Setup"
        InternalExecutor --> HealthCheck["GET localhost:8123/health"]
        HealthCheck --> HealthOK{"`Status 200?`"}
        HealthOK -->|No| Exit["sys.exit(1) with error message"]
    end
    
    subgraph "Docker Container :8123"
        HealthOK -->|Yes| ExecuteEndpoint["POST /execute"]
        ExecuteEndpoint --> CodeExecution["Python Code Execution"]
        CodeExecution --> ResultCapture["Capture stdout/stderr/display_data"]
    end
    
    subgraph "Response Adaptation"
        ResultCapture --> ResponseAdapter["Adapt to TCI-compatible format"]
        ResponseAdapter --> OutputsArray["Build outputs[] array"]
        OutputsArray --> ErrorsArray["Build errors[] array if needed"]
        ErrorsArray --> FormattedResult["Return formatted result"]
    end
    
    Agent --> FileUploadInternal["upload_file_internal()"]
    FileUploadInternal --> UploadEndpoint["POST /upload (multipart)"]
    UploadEndpoint --> CustomDataDir["/app/custom_data/"]
    
    style CodeExecution fill:#fff3e0
    style ResponseAdapter fill:#f9f9f9
```

**Sources:** [open_data_scientist/utils/executors.py:120-189](), [open_data_scientist/utils/executors.py:192-284]()

### Docker Service Endpoints

The internal execution environment communicates with a Docker service running on port 8123, providing these key endpoints:

- `GET /health` - Service health check
- `POST /execute` - Execute Python code with optional session_id
- `POST /upload` - Upload files via multipart form data

The service maintains session isolation at the variable level but shares global state across all sessions.

**Sources:** [open_data_scientist/utils/executors.py:105-112](), [interpreter/README.md:66-89]()

## Executor Factory Pattern

The system uses a factory pattern to abstract executor selection and provide consistent interfaces regardless of execution environment.

### Factory Implementation

```mermaid
graph TD
    FactoryCall["execute_code_factory(type)"] --> TypeCheck{"`Executor type?`"}
    
    TypeCheck -->|"'internal'"| InternalPath["Internal execution path"]
    TypeCheck -->|"'tci'"| TCIPath["TCI execution path"]
    TypeCheck -->|"other"| ValueError["raise ValueError()"]
    
    subgraph "Internal Path Validation"
        InternalPath --> BaseURL["Get CODE_INTERPRETER_URL env var"]
        BaseURL --> HealthRequest["requests.get(base_url/health)"]
        HealthRequest --> HealthSuccess{"`Status == 200?`"}
        HealthSuccess -->|Yes| ReturnInternal["return execute_code_internal"]
        HealthSuccess -->|No| ErrorExit["Print error & sys.exit(1)"]
    end
    
    subgraph "TCI Path"
        TCIPath --> ReturnTCI["return execute_code_tci"]
    end
    
    style FactoryCall fill:#f9f9f9
    style HealthRequest fill:#fff3e0
    style ErrorExit fill:#ffebee
```

The factory function performs health validation for internal execution but assumes TCI availability when the API key is present.

**Sources:** [open_data_scientist/utils/executors.py:99-118]()

## Session Management

Both execution environments support session persistence to maintain state across multiple code execution calls within a single analysis workflow.

### Session Lifecycle

```mermaid
graph TD
    AgentStart["Agent Initialization"] --> SessionChoice{"`Executor type?`"}
    
    SessionChoice -->|"TCI"| TCISession["create_tci_session_with_data()"]
    SessionChoice -->|"Internal"| InternalSession["Docker session creation"]
    
    subgraph "TCI Session Flow"
        TCISession --> TCIFiles{"`Files to upload?`"}
        TCIFiles -->|Yes| TCIUpload["Upload files with session creation"]
        TCIFiles -->|No| TCINoSession["session_id = None"]
        TCIUpload --> TCISessionID["Extract session_id"]
    end
    
    subgraph "Internal Session Flow"
        InternalSession --> InternalFiles{"`Files to upload?`"}
        InternalFiles -->|Yes| InternalUpload["upload_file_internal()"]
        InternalFiles -->|No| InternalNoSession["session_id = None"]
        InternalUpload --> InternalSessionID["Docker assigns session_id"]
    end
    
    TCISessionID --> ExecutionLoop["Code execution with session_id"]
    InternalSessionID --> ExecutionLoop
    TCINoSession --> ExecutionLoop
    InternalNoSession --> ExecutionLoop
    
    style TCIUpload fill:#e8f5e8
    style InternalUpload fill:#fff3e0
```

**Sources:** [open_data_scientist/utils/executors.py:59-97](), [open_data_scientist/utils/executors.py:192-284]()

## File Handling

The two execution environments handle file uploads and management differently, with distinct implications for data privacy and workflow efficiency.

### File Upload Mechanisms

| Aspect | TCI File Handling | Internal File Handling |
|--------|-------------------|------------------------|
| **Upload Method** | `upload_files_tci()` with Together API | `upload_file_internal()` via multipart HTTP |
| **File Format** | JSON with name/encoding/content | Standard multipart form data |
| **Supported Encodings** | string, base64 | string, base64, utf-8 |
| **Destination** | Together AI cloud storage | `/app/custom_data/` in container |
| **Persistence** | Until session expires | Until container restart |

### File Collection Process

The `collect_files()` function scans directories recursively and prepares files for upload:

- Supports text formats: CSV, TXT, JSON, Python files
- Excludes hidden files (starting with `.`)
- Handles encoding errors gracefully
- Skips Excel files with notification

**Sources:** [open_data_scientist/utils/executors.py:17-56](), [open_data_scientist/utils/executors.py:325-366](), [open_data_scientist/utils/executors.py:192-284]()

## Security Considerations

The execution environments have different security profiles and are suitable for different use cases.

### TCI Security Model

- **Data Privacy**: Files uploaded to Together AI cloud servers
- **Session Isolation**: Complete isolation between sessions
- **Network Access**: Full internet access within cloud environment
- **Suitable For**: Non-sensitive data, collaborative workflows

### Internal Docker Security Model

- **Data Privacy**: All data remains local
- **Container Isolation**: Code runs in isolated Docker container
- **Limited Session Isolation**: Variables isolated, global state shared
- **Host Access**: Read-write access to mounted directories only
- **Suitable For**: Sensitive data, single-user development

### Security Warnings

The Docker environment has specific limitations documented in the interpreter service:

- Module modifications affect all sessions
- Global state changes (sys.path, os.environ) are shared
- Library monkey-patching corrupts other sessions
- Best for single-user local development workflows

**Sources:** [README.md:158-162](), [interpreter/README.md:65-89]()

---

# Page: Code Execution Engine

# Code Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [interpreter/code_executor.py](interpreter/code_executor.py)

</details>



This document details the code execution engine that safely executes Python code within isolated sessions. The engine is responsible for running user-submitted code in a controlled environment while maintaining security and session isolation.

For information about the overall execution environments (TCI vs Internal Docker), see [Execution Environments](#3.2). For details about the Docker interpreter service that hosts this engine, see [Docker Interpreter Service](#5.1).

## Overview

The code execution engine is implemented in the `CodeExecutor` class and serves as the core component for safely executing Python code within the Docker interpreter service. It provides a sandboxed environment with pre-configured data science libraries while maintaining strict isolation between different user sessions.

**CodeExecutor Execution Flow**

```mermaid
graph TD
    ExecuteRequest["execute(code, session)"] --> LockAcquisition["Acquire session.lock"]
    LockAcquisition --> SetupCapture["Setup stdout_capture, stderr_capture"]
    SetupCapture --> UpdateNamespace["session.namespace.update(safe_builtins)"]
    UpdateNamespace --> ChangeCWD["os.chdir('/app/custom_data')"]
    ChangeCWD --> TryEval["Try compile(code, '<string>', 'eval')"]
    
    TryEval --> EvalSuccess["eval() execution"]
    TryEval --> SyntaxError["SyntaxError"]
    
    EvalSuccess --> CaptureOutput["Capture stdout output"]
    SyntaxError --> TryExec["Try compile(code, '<string>', 'exec')"]
    
    TryExec --> ExecSuccess["exec() execution"]
    TryExec --> ExecFail["Exception"]
    
    ExecSuccess --> CaptureExecOutput["Capture stdout/stderr"]
    CaptureOutput --> ReturnResult["Return result or output"]
    CaptureExecOutput --> CheckError["Check stderr for errors"]
    
    CheckError --> HasError["stderr content exists"]
    CheckError --> NoError["No stderr"]
    
    HasError --> RaiseException["raise Exception(stderr)"]
    NoError --> ReturnOutput["Return output or None"]
    ExecFail --> RaiseOriginal["raise original exception"]
    
    ReturnResult --> RestoreCWD["os.chdir(original_cwd)"]
    ReturnOutput --> RestoreCWD
    RaiseException --> RestoreCWD
    RaiseOriginal --> RestoreCWD
```

Sources: [interpreter/code_executor.py:72-128]()

## Security Model

The `CodeExecutor` implements a restrictive security model through controlled built-ins and namespace isolation. The engine maintains a curated set of safe built-in functions and modules to prevent malicious code execution.

**Safe Builtins Configuration**

| Category | Built-ins | Purpose |
|----------|-----------|---------|
| Core Functions | `print`, `len`, `range`, `str`, `int`, `float`, `bool` | Basic Python operations |
| Data Structures | `list`, `dict`, `tuple`, `set` | Container types |
| Math Operations | `abs`, `max`, `min`, `sum`, `round`, `pow` | Mathematical functions |
| Iteration | `enumerate`, `zip`, `map`, `filter`, `sorted` | Iteration utilities |
| Introspection | `type`, `isinstance`, `hasattr`, `getattr`, `dir` | Object inspection |
| System Access | `os`, `open`, `__import__` | Controlled system access |
| Data Science | `pd`, `pandas`, `np`, `numpy`, `plt`, `sklearn` | Pre-imported libraries |

The security model relies on namespace isolation rather than process isolation, as the Docker container provides the primary security boundary.

Sources: [interpreter/code_executor.py:15-70]()

## Execution Modes

The engine supports two execution modes to handle different types of Python code:

**Dual Execution Strategy**

```mermaid
graph TD
    CodeInput["Python Code Input"] --> CompileEval["compile(code, '<string>', 'eval')"]
    CompileEval --> EvalMode["Expression Evaluation Mode"]
    CompileEval --> SyntaxError["SyntaxError Exception"]
    
    EvalMode --> EvalExecution["eval(compiled_code, namespace)"]
    SyntaxError --> CompileExec["compile(code, '<string>', 'exec')"]
    
    CompileExec --> ExecMode["Statement Execution Mode"]
    EvalExecution --> EvalResult["Return expression result"]
    ExecMode --> ExecExecution["exec(compiled_code, namespace)"]
    
    ExecExecution --> ExecResult["Return None or stdout"]
    
    subgraph "Capture Mechanisms"
        EvalExecution --> StdoutCapture["redirect_stdout(stdout_capture)"]
        ExecExecution --> StdoutStderrCapture["redirect_stdout & redirect_stderr"]
    end
    
    EvalResult --> OutputProcessing["Process captured output"]
    ExecResult --> OutputProcessing
    OutputProcessing --> FinalResult["Return final result"]
```

### Expression Mode (eval)
- Used for single expressions that return values
- Examples: `2 + 2`, `df.head()`, `np.array([1, 2, 3])`
- Returns the computed value directly

### Statement Mode (exec)
- Used for multi-line code blocks and statements
- Examples: variable assignments, function definitions, control flow
- Returns captured stdout or None

Sources: [interpreter/code_executor.py:84-89](), [interpreter/code_executor.py:96-105]()

## Session Integration

The execution engine integrates tightly with the session management system to provide isolated execution contexts. Each session maintains its own namespace and execution state.

**Session Namespace Management**

```mermaid
graph TD
    SessionCreated["Session Created"] --> InitNamespace["session.namespace = {}"]
    InitNamespace --> ExecutionRequest["Code Execution Request"]
    
    ExecutionRequest --> AcquireLock["async with session.lock"]
    AcquireLock --> UpdateBuiltins["session.namespace.update(safe_builtins)"]
    UpdateBuiltins --> ExecuteCode["Execute Code in Namespace"]
    
    ExecuteCode --> PersistState["Variables Persist in session.namespace"]
    PersistState --> ReleaseLock["Release Lock"]
    
    subgraph "Concurrent Execution Prevention"
        AcquireLock --> BlockOtherRequests["Block Other Requests to Same Session"]
        ReleaseLock --> AllowNextRequest["Allow Next Request"]
    end
    
    subgraph "State Persistence"
        PersistState --> VariableA["Variable 'df' from previous execution"]
        PersistState --> VariableB["Function definitions"]
        PersistState --> VariableC["Imported modules"]
    end
```

The session lock (`session.lock`) ensures that only one code execution can occur per session at a time, preventing race conditions and maintaining consistent state.

Sources: [interpreter/code_executor.py:72-73](), [interpreter/code_executor.py:77]()

## Working Directory Management

The execution engine automatically changes the working directory to `/app/custom_data` during code execution, providing access to uploaded files and datasets.

**Directory Context Management**

```mermaid
graph TD
    BeforeExecution["original_cwd = os.getcwd()"] --> ChangeToData["os.chdir('/app/custom_data')"]
    ChangeToData --> ExecuteUserCode["Execute User Code"]
    ExecuteUserCode --> AccessFiles["Code can access uploaded files"]
    
    ExecuteUserCode --> Success["Successful Execution"]
    ExecuteUserCode --> Exception["Exception Raised"]
    
    Success --> RestoreDirectory["os.chdir(original_cwd)"]
    Exception --> RestoreDirectory
    RestoreDirectory --> ReturnResult["Return Result or Re-raise Exception"]
    
    subgraph "Available File Access"
        AccessFiles --> UploadedFiles["/app/custom_data/user_uploads"]
        AccessFiles --> DatasetFiles["/app/custom_data/datasets"]
        AccessFiles --> TempFiles["/app/custom_data/temp"]
    end
```

This approach ensures that user code has direct access to uploaded data files without requiring complex path manipulation, while the `finally` block guarantees that the working directory is always restored.

Sources: [interpreter/code_executor.py:79-80](), [interpreter/code_executor.py:126-127]()

## Error Handling and Output Capture

The execution engine implements comprehensive error handling with detailed output capture for both successful executions and failures.

**Error Processing Pipeline**

```mermaid
graph TD
    ExecutionStart["Code Execution Begins"] --> CaptureSetup["Setup stdout_capture & stderr_capture"]
    CaptureSetup --> ExecutionAttempt["Attempt Code Execution"]
    
    ExecutionAttempt --> SuccessPath["Successful Execution"]
    ExecutionAttempt --> ErrorPath["Exception Raised"]
    
    SuccessPath --> CheckStdout["Check stdout_capture.getvalue()"]
    CheckStdout --> HasOutput["Output exists"]
    CheckStdout --> NoOutput["No output"]
    
    HasOutput --> ReturnOutput["return output.strip()"]
    NoOutput --> ReturnResult["return execution result"]
    
    ErrorPath --> CheckStderr["Check stderr_capture.getvalue()"]
    CheckStderr --> HasStderr["stderr content exists"]
    CheckStderr --> NoStderr["No stderr content"]
    
    HasStderr --> RaiseStderr["raise Exception(stderr.strip())"]
    NoStderr --> RaiseOriginal["raise original exception"]
    
    subgraph "Output Types"
        ReturnOutput --> PrintStatements["Output from print() calls"]
        ReturnResult --> ExpressionValues["Values from expressions"]
        RaiseStderr --> ErrorMessages["Error messages from stderr"]
    end
```

The engine prioritizes captured output over return values, ensuring that `print()` statements and error messages are properly displayed to users.

Sources: [interpreter/code_executor.py:74-75](), [interpreter/code_executor.py:90-93](), [interpreter/code_executor.py:108-125]()

## Library Pre-configuration

The execution engine comes pre-configured with essential data science libraries to provide immediate functionality without requiring imports.

**Pre-imported Library Mapping**

| Alias | Library | Purpose |
|-------|---------|---------|
| `pd`, `pandas` | pandas | Data manipulation and analysis |
| `np`, `numpy` | numpy | Numerical computing |
| `plt` | matplotlib | Plotting and visualization |
| `sklearn` | scikit-learn | Machine learning |

These libraries are automatically available in the execution namespace, allowing users to write code like `pd.read_csv()` or `np.array()` without explicit import statements.

Sources: [interpreter/code_executor.py:64-70]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [open_data_scientist/__init__.py](open_data_scientist/__init__.py)
- [open_data_scientist/cli.py](open_data_scientist/cli.py)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document covers the user-facing interfaces available for interacting with the Open Data Scientist system. The system provides two primary interfaces: a command-line interface (CLI) for interactive terminal usage and a Python API for programmatic integration. Both interfaces provide access to the same underlying `ReActDataScienceAgent` functionality with different interaction patterns suited for different use cases.

For detailed implementation of the core agent system, see [Core Architecture](#3). For specific CLI command reference, see [Command Line Interface](#4.1). For programmatic usage examples, see [Python API](#4.2).

## Interface Overview

The Open Data Scientist system exposes two complementary user interfaces that both utilize the same core `ReActDataScienceAgent` class:

| Interface | Entry Point | Use Case | Target Users |
|-----------|-------------|----------|--------------|
| CLI | `open-data-scientist` command | Interactive terminal sessions | Data scientists, analysts |
| Python API | `from open_data_scientist import ReActDataScienceAgent` | Programmatic integration | Developers, automation scripts |

Both interfaces support the same execution modes (`tci` for cloud execution, `internal` for local Docker) and share identical configuration options for model selection, iteration limits, and data handling.

## User Interaction Flow

```mermaid
graph TD
    User["User"] --> InterfaceChoice{"Interface Choice"}
    
    InterfaceChoice -->|Terminal Usage| CLI["CLI: open-data-scientist"]
    InterfaceChoice -->|Python Script| PythonAPI["Python API Import"]
    
    subgraph "CLI Flow"
        CLI --> ArgParse["argparse.ArgumentParser"]
        ArgParse --> ValidateArgs["validate_executor()"]
        ValidateArgs --> DataDirPrompt["get_data_directory()"]
        DataDirPrompt --> ConfigTable["show_configuration()"]
        ConfigTable --> UserConfirm["Confirm.ask()"]
        UserConfirm --> CreateAgent1["ReActDataScienceAgent()"]
        CreateAgent1 --> InteractiveLoop["Interactive Prompt Loop"]
        InteractiveLoop --> TaskPrompt["Prompt.ask()"]
        TaskPrompt --> AgentRun1["agent.run()"]
    end
    
    subgraph "Python API Flow"
        PythonAPI --> DirectImport["from open_data_scientist import ReActDataScienceAgent"]
        DirectImport --> CreateAgent2["ReActDataScienceAgent()"]
        CreateAgent2 --> DirectCall["agent.run()"]
    end
    
    subgraph "Common Agent Execution"
        AgentRun1 --> ReactLoop["ReAct Reasoning Loop"]
        DirectCall --> ReactLoop
        ReactLoop --> ExecutorChoice{"Executor Type"}
        ExecutorChoice -->|tci| TCIExecution["TCI Cloud Execution"]
        ExecutorChoice -->|internal| DockerExecution["Docker Local Execution"]
        TCIExecution --> Results["Analysis Results"]
        DockerExecution --> Results
    end
```

Sources: [open_data_scientist/cli.py:111-284](), [open_data_scientist/__init__.py:9-10](), [pyproject.toml:50-51]()

## CLI Command Structure

The CLI provides a rich command-line interface with comprehensive argument parsing and interactive features:

```mermaid
graph TB
    CLIEntry["open-data-scientist"] --> MainFunc["cli.main()"]
    MainFunc --> ArgParser["argparse.ArgumentParser"]
    
    subgraph "Command Arguments"
        ArgParser --> ModelArg["--model/-m<br/>default: deepseek-ai/DeepSeek-V3"]
        ArgParser --> IterArg["--iterations/-i<br/>default: 20"]
        ArgParser --> ExecArg["--executor/-e<br/>choices: [tci, internal]"]
        ArgParser --> DataArg["--data-dir/-d<br/>optional data directory"]
        ArgParser --> SessionArg["--session-id/-s<br/>optional session reuse"]
        ArgParser --> ReportArg["--write-report/-w<br/>generate analysis report"]
    end
    
    subgraph "Input Validation"
        ModelArg --> ValidateExecutor["validate_executor()"]
        IterArg --> IterationCheck["iterations >= 1"]
        ExecArg --> ValidateExecutor
        DataArg --> GetDataDir["get_data_directory()"]
    end
    
    subgraph "Interactive Features"
        GetDataDir --> FileScanning["Scan for .csv/.json/.txt files"]
        FileScanning --> UserConfirm["Confirm.ask() for directory usage"]
        UserConfirm --> ConfigDisplay["show_configuration() table"]
        ConfigDisplay --> ProceedConfirm["Confirm.ask() to proceed"]
    end
    
    subgraph "Rich Console Output"
        ProceedConfirm --> WelcomePanel["Panel() with configuration"]
        WelcomePanel --> TaskLoop["Interactive task input loop"]
        TaskLoop --> PromptAsk["Prompt.ask() for analysis task"]
        PromptAsk --> AgentExecution["agent.run()"]
    end
```

Sources: [open_data_scientist/cli.py:111-135](), [open_data_scientist/cli.py:83-91](), [open_data_scientist/cli.py:23-81]()

## Configuration Management

Both interfaces share a common configuration pattern for initializing the `ReActDataScienceAgent`:

| Parameter | CLI Argument | Python Parameter | Purpose |
|-----------|-------------|------------------|---------|
| Model | `--model` | `model` | Language model identifier |
| Max Iterations | `--iterations` | `max_iterations` | ReAct reasoning loop limit |
| Executor | `--executor` | `executor` | Execution backend (`tci`/`internal`) |
| Data Directory | `--data-dir` | `data_dir` | Local files to upload |
| Session ID | `--session-id` | `session_id` | Resume existing session |

The CLI provides additional interactive features for configuration validation and user confirmation, while the Python API expects direct parameter specification:

```mermaid
graph LR
    subgraph "CLI Configuration"
        CLIArgs["CLI Arguments"] --> Validation["Input Validation"]
        Validation --> Interactive["Interactive Prompts"]
        Interactive --> ConfigTable["Rich Table Display"]
        ConfigTable --> UserApproval["User Confirmation"]
        UserApproval --> AgentInit1["ReActDataScienceAgent()"]
    end
    
    subgraph "Python API Configuration"
        PythonParams["Direct Parameters"] --> AgentInit2["ReActDataScienceAgent()"]
    end
    
    subgraph "Common Agent Configuration"
        AgentInit1 --> CommonConfig["model, max_iterations,<br/>executor, data_dir, session_id"]
        AgentInit2 --> CommonConfig
        CommonConfig --> ExecutorFactory["Executor Factory Selection"]
        ExecutorFactory --> DataUpload["File Upload Processing"]
    end
```

Sources: [open_data_scientist/cli.py:136-175](), [open_data_scientist/cli.py:225-233]()

## Error Handling and User Experience

The CLI implements comprehensive error handling with rich console formatting:

- **Argument Validation**: Invalid executor choices and iteration counts are caught early with descriptive error messages
- **Environment Validation**: TCI mode requires `TOGETHER_API_KEY` environment variable with clear setup instructions
- **Directory Validation**: Data directory existence and accessibility checks with user-friendly error messages
- **Interactive Recovery**: Users can cancel operations at confirmation prompts and retry with different settings

The Python API uses standard Python exception handling, allowing programmatic error recovery and logging integration.

```mermaid
graph TD
    UserInput["User Input"] --> ValidationLayer["Validation Layer"]
    
    subgraph "CLI Error Handling"
        ValidationLayer --> CLIValidation["CLI Argument Validation"]
        CLIValidation --> InvalidExecutor{"Invalid Executor?"}
        InvalidExecutor -->|Yes| ExecutorError["console.print() error message<br/>sys.exit(1)"]
        InvalidExecutor -->|No| EnvCheck["Environment Check"]
        EnvCheck --> MissingAPIKey{"Missing API Key?"}
        MissingAPIKey -->|Yes| APIKeyError["Instructions for TOGETHER_API_KEY<br/>sys.exit(1)"]
        MissingAPIKey -->|No| DirCheck["Directory Validation"]
        DirCheck --> InvalidDir{"Invalid Directory?"}
        InvalidDir -->|Yes| DirError["Directory error message<br/>sys.exit(1)"]
        InvalidDir -->|No| Success["Proceed to Agent Creation"]
    end
    
    subgraph "Python API Error Handling"
        ValidationLayer --> PythonValidation["Parameter Validation"]
        PythonValidation --> ExceptionRaise["Raise Python Exceptions"]
        ExceptionRaise --> UserHandling["User Exception Handling"]
    end
```

Sources: [open_data_scientist/cli.py:83-91](), [open_data_scientist/cli.py:214-223](), [open_data_scientist/cli.py:67-78](), [open_data_scientist/cli.py:234-236]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [open_data_scientist/__init__.py](open_data_scientist/__init__.py)
- [open_data_scientist/cli.py](open_data_scientist/cli.py)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document covers the command-line interface for the Open Data Scientist system, implemented in the `open_data_scientist.cli` module. The CLI provides an interactive terminal-based interface for users to run data science analyses using the ReAct agent framework. 

For programmatic usage of the agent, see [Python API](#4.2). For details about the underlying agent implementation, see [ReAct Data Science Agent](#3.1).

## Installation and Entry Point

The CLI is distributed as a console script through the Python package. When the package is installed, the `open-data-scientist` command becomes available system-wide.

**Package Entry Point Configuration**

| Component | Value |
|-----------|-------|
| Script Name | `open-data-scientist` |
| Entry Point | `open_data_scientist.cli:main` |
| Module | `open_data_scientist.cli` |
| Main Function | `main()` |

The entry point is defined in the package configuration and maps directly to the `main()` function in the CLI module.

Sources: [pyproject.toml:50-51](), [open_data_scientist/__init__.py:10]()

## Command Line Arguments

The CLI uses `argparse.ArgumentParser` to handle command-line options with comprehensive help text and validation.

**CLI Argument Specification**

| Argument | Short Form | Type | Default | Description |
|----------|------------|------|---------|-------------|
| `--model` | `-m` | str | `deepseek-ai/DeepSeek-V3` | Language model identifier |
| `--iterations` | `-i` | int | `20` | Maximum reasoning iterations |
| `--executor` | `-e` | str | `internal` | Execution mode: `tci` or `internal` |
| `--data-dir` | `-d` | str | None | Directory containing data files |
| `--session-id` | `-s` | str | None | Existing session ID to reuse |
| `--write-report` | `-w` | flag | False | Generate analysis report file |

**Argument Processing Flow**

```mermaid
graph TD
    Start["main()"] --> ParseArgs["argparse.ArgumentParser.parse_args()"]
    ParseArgs --> ValidateExecutor["validate_executor(args.executor)"]
    ValidateExecutor --> ValidateIterations["Check iterations >= 1"]
    ValidateIterations --> HandleDataDir["get_data_directory(args.data_dir)"]
    HandleDataDir --> ShowConfig["show_configuration(args)"]
    ShowConfig --> Confirm["Confirm.ask() for settings"]
    Confirm --> CreateAgent["ReActDataScienceAgent()"]
    
    ValidateExecutor --> Error1["Exit if invalid executor"]
    ValidateIterations --> Error2["Exit if iterations < 1"]
    HandleDataDir --> Error3["Exit if data-dir invalid"]
    Confirm --> Exit["Exit if user cancels"]
```

The `parser` object includes detailed help text and usage examples in the `epilog` section, demonstrating different execution modes and parameter combinations.

Sources: [open_data_scientist/cli.py:113-177](), [open_data_scientist/cli.py:83-92]()

## Interactive Data Directory Selection

The `get_data_directory()` function implements intelligent data directory handling with user confirmation for the current directory.

**Data Directory Selection Logic**

```mermaid
graph TD
    GetDataDir["get_data_directory(data_dir)"] --> CheckSpecified{data_dir specified?}
    CheckSpecified -->|No| CurrentDir["current_dir = os.getcwd()"]
    CheckSpecified -->|Yes| ValidatePath["Validate path exists and is directory"]
    
    CurrentDir --> ScanFiles["Scan for data files (.csv, .json, .txt, .py, .xlsx, .xls)"]
    ScanFiles --> ShowFiles["Display found files (max 10)"]
    ShowFiles --> ConfirmCurrent["Confirm.ask() use current directory"]
    ConfirmCurrent -->|Yes| ReturnCurrent["return current_dir"]
    ConfirmCurrent -->|No| ReturnNone["return None"]
    
    ValidatePath --> PathExists{Path exists?}
    PathExists -->|No| ExitError1["Exit with error"]
    PathExists -->|Yes| IsDirectory{Is directory?}
    IsDirectory -->|No| ExitError2["Exit with error"]
    IsDirectory -->|Yes| ReturnSpecified["return data_dir"]
```

The function scans for common data file extensions and presents the user with a preview of available files before requesting confirmation.

Sources: [open_data_scientist/cli.py:23-81]()

## Configuration Display and Validation

Before initializing the agent, the CLI displays a formatted configuration table using the Rich library and requests user confirmation.

**Configuration Validation Functions**

| Function | Purpose | Validation Rules |
|----------|---------|------------------|
| `validate_executor()` | Executor validation | Must be `tci` or `internal` |
| `show_configuration()` | Display settings table | Uses `rich.table.Table` |
| API key check | TCI mode validation | Requires `TOGETHER_API_KEY` env var |

**Configuration Display Flow**

```mermaid
graph TD
    ShowConfig["show_configuration(args)"] --> CreateTable["Table(title='ReAct Data Science Agent Configuration')"]
    CreateTable --> AddRows["Add parameter rows: Model, Max Iterations, Executor, Data Directory"]
    AddRows --> PrintTable["console.print(table)"]
    PrintTable --> ConfirmSettings["Confirm.ask('Proceed with these settings?')"]
    
    ConfirmSettings -->|No| CancelExit["Exit with cancellation message"]
    ConfirmSettings -->|Yes| CheckTCI{executor == 'tci'?}
    CheckTCI -->|Yes| CheckAPIKey["Check TOGETHER_API_KEY env var"]
    CheckTCI -->|No| CreateAgent["Create ReActDataScienceAgent"]
    CheckAPIKey -->|Missing| ExitAPIError["Exit with API key error"]
    CheckAPIKey -->|Present| CreateAgent
```

The `show_configuration()` function creates a formatted table displaying all configuration parameters with color-coded output.

Sources: [open_data_scientist/cli.py:94-109](), [open_data_scientist/cli.py:213-223]()

## Agent Integration and Interactive Loop

After configuration, the CLI creates a `ReActDataScienceAgent` instance and enters an interactive task loop.

**Agent Creation and Task Loop**

```mermaid
graph TD
    CreateAgent["ReActDataScienceAgent(session_id, model, max_iterations, executor, data_dir)"] --> WelcomePanel["Display welcome Panel with Rich"]
    WelcomePanel --> InteractiveLoop["Enter while True loop"]
    
    InteractiveLoop --> PromptTask["Prompt.ask('What would you like me to analyze?')"]
    PromptTask --> CheckQuit{task in ['quit', 'exit', 'q']?}
    CheckQuit -->|Yes| GoodbyeExit["Print goodbye message and break"]
    CheckQuit -->|No| CheckEmpty{task.strip()?}
    CheckEmpty -->|Empty| PromptAgain["Continue to next iteration"]
    CheckEmpty -->|Valid| RunAnalysis["agent.run(task)"]
    
    RunAnalysis --> WriteReport{args.write_report?}
    WriteReport -->|Yes| CallWriteReport["_write_report(task, result, agent.history, model)"]
    WriteReport -->|No| ContinuePrompt["Confirm.ask('Would you like to run another analysis?')"]
    CallWriteReport --> ContinuePrompt
    
    ContinuePrompt -->|Yes| PromptAgain
    ContinuePrompt -->|No| SuccessExit["Print completion message and break"]
    
    InteractiveLoop --> KeyboardInterrupt["Catch KeyboardInterrupt"]
    KeyboardInterrupt --> InterruptExit["Print interrupted message"]
```

The interactive loop uses `rich.prompt.Prompt.ask()` for user input and `rich.prompt.Confirm.ask()` for yes/no confirmations. Exception handling covers both user interruption and unexpected errors.

Sources: [open_data_scientist/cli.py:225-281](), [open_data_scientist/cli.py:198-212]()

## CLI Error Handling and Validation

The CLI implements comprehensive error handling at multiple levels:

**Error Handling Strategies**

| Error Type | Function | Handling Method |
|------------|----------|-----------------|
| Invalid executor | `validate_executor()` | Print error and `sys.exit(1)` |
| Invalid iterations | Inline check | Print error and `sys.exit(1)` |
| Missing data directory | `get_data_directory()` | Print error and `sys.exit(1)` |
| Missing API key | Inline check | Print error with instructions and `sys.exit(1)` |
| Agent creation failure | Try-catch block | Print error and `sys.exit(1)` |
| User interruption | KeyboardInterrupt | Print goodbye message |
| Unexpected errors | Generic exception | Print error and `sys.exit(1)` |

All error messages use Rich console formatting with color coding: `[bold red]Error:[/bold red]` for error labels and `[yellow]` for warnings or instructions.

Sources: [open_data_scientist/cli.py:83-92](), [open_data_scientist/cli.py:234-236](), [open_data_scientist/cli.py:276-281]()

## Usage Examples and Help Text

The CLI includes comprehensive usage examples in the argument parser epilog, demonstrating common usage patterns:

**Built-in Usage Examples**

```
# Basic usage with TCI (cloud) executor
open-data-scientist

# Use specific model and more iterations  
open-data-scientist --model "deepseek-ai/DeepSeek-V3" --iterations 15

# Use local Docker executor with specific data directory
open-data-scientist --executor internal --data-dir /path/to/data

# Interactive mode with custom settings
open-data-scientist --model "meta-llama/Meta-Llama-3.1-405B-Instruct-Turbo" --iterations 20 --data-dir ./my_data
```

The help text also includes execution mode descriptions explaining the difference between `tci` (cloud) and `internal` (Docker) execution modes.

Sources: [open_data_scientist/cli.py:116-133]()

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [open_data_scientist/__init__.py](open_data_scientist/__init__.py)
- [open_data_scientist/codeagent.py](open_data_scientist/codeagent.py)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document covers the programmatic Python interface for the Open Data Scientist system. The Python API allows direct instantiation and control of the `ReActDataScienceAgent` class for integration into Python applications, scripts, and Jupyter notebooks.

For command-line usage, see [Command Line Interface](#4.1). For development setup and testing, see [Development Environment](#5).

## Installation and Import

The Open Data Scientist package is distributed via PyPI and can be installed using pip:

```bash
pip install open-data-scientist
```

The main agent class can be imported directly from the package:

```python
from open_data_scientist import ReActDataScienceAgent
```

**Sources:** [pyproject.toml:5-6](), [open_data_scientist/__init__.py:9]()

## Core API Architecture

The Python API centers around the `ReActDataScienceAgent` class which implements the ReAct (Reasoning + Acting) framework for automated data science tasks.

### Class Hierarchy and Dependencies

```mermaid
graph TB
    subgraph "open_data_scientist Package"
        Init["__init__.py<br/>Package Entry Point"]
        CodeAgent["codeagent.py<br/>ReActDataScienceAgent"]
        Utils["utils/ Directory"]
        Executors["utils/executors.py<br/>execute_code_factory"]
        Strings["utils/strings.py<br/>PROMPT_TEMPLATE"]
    end
    
    subgraph "External Dependencies"
        TogetherClient["together.Client<br/>LLM API"]
        RichConsole["rich.Console<br/>Terminal Output"]
    end
    
    subgraph "User Space"
        UserCode["User Python Code"]
        JupyterNotebook["Jupyter Notebook"]
        Script["Python Script"]
    end
    
    Init --> CodeAgent
    CodeAgent --> Executors
    CodeAgent --> Strings
    CodeAgent --> TogetherClient
    CodeAgent --> RichConsole
    
    UserCode --> Init
    JupyterNotebook --> Init
    Script --> Init
    
    Executors --> Utils
    Strings --> Utils
```

**Sources:** [open_data_scientist/__init__.py:9](), [open_data_scientist/codeagent.py:1-18]()

## ReActDataScienceAgent Class

### Constructor Parameters

The `ReActDataScienceAgent` class accepts the following initialization parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `session_id` | `Optional[str]` | `None` | Existing session ID for continuity |
| `model` | `str` | `"deepseek-ai/DeepSeek-V3"` | Language model identifier |
| `max_iterations` | `int` | `20` | Maximum ReAct loop iterations |
| `executor` | `str` | `"internal"` | Execution backend: `"internal"` or `"tci"` |
| `data_dir` | `Optional[str]` | `None` | Directory to upload for analysis |

```python
agent = ReActDataScienceAgent(
    model="deepseek-ai/DeepSeek-V3",
    max_iterations=10,
    executor="internal",
    data_dir="/path/to/data"
)
```

**Sources:** [open_data_scientist/codeagent.py:30-38]()

### Core Methods

#### `run(user_input: str) -> str`

Executes the main ReAct reasoning loop with the provided task description.

```python
result = agent.run("Analyze the uploaded CSV file and create a summary report")
```

#### `llm_call() -> str`

Makes a direct call to the configured language model with the current conversation history.

#### `parse_response() -> tuple`

Parses LLM responses to extract thoughts and actions according to the ReAct format.

**Sources:** [open_data_scientist/codeagent.py:58-68](), [open_data_scientist/codeagent.py:69-106](), [open_data_scientist/codeagent.py:109-223]()

## Execution Flow and Session Management

### ReAct Loop Implementation

```mermaid
graph TD
    UserInput["user_input: str"] --> InitHistory["Initialize history with system prompt"]
    InitHistory --> ReActLoop["ReAct Loop<br/>(max_iterations)"]
    
    subgraph "ReAct Iteration"
        ReActLoop --> LLMCall["llm_call()<br/>→ together.Client"]
        LLMCall --> ParseResponse["parse_response()<br/>Extract thought + action"]
        ParseResponse --> CheckType{"Response Type?"}
        
        CheckType -->|"Action Input"| ExtractCode["Extract Python code<br/>from markdown block"]
        CheckType -->|"Final Answer"| FinalAnswer["Return final result"]
        
        ExtractCode --> ExecuteCode["self.executor()<br/>execute_code_factory"]
        ExecuteCode --> UpdateHistory["Add to self.history<br/>assistant + user roles"]
        UpdateHistory --> CheckMax{"current_iteration < max_iterations?"}
        CheckMax -->|"Yes"| ReActLoop
        CheckMax -->|"No"| MaxReached["Max iterations reached"]
    end
    
    subgraph "Session Management"
        ExecuteCode --> SessionCheck{"execution_result['session_id']<br/>!= self.session_id?"}
        SessionCheck -->|"Yes"| SessionSwapError["Raise SessionSwapError<br/>sys.exit(1)"]
        SessionCheck -->|"No"| UpdateSession["Update self.session_id"]
        UpdateSession --> UpdateHistory
    end
    
    FinalAnswer --> Return["Return result"]
    MaxReached --> Return
```

**Sources:** [open_data_scientist/codeagent.py:109-223](), [open_data_scientist/codeagent.py:26-27](), [open_data_scientist/codeagent.py:198-203]()

### Session ID Management

The agent maintains session continuity through the `session_id` attribute, which is updated after each code execution. Session ID changes trigger a `SessionSwapError` to prevent data corruption.

**Sources:** [open_data_scientist/codeagent.py:171-175]()

## Usage Patterns

### Basic Usage

```python
from open_data_scientist import ReActDataScienceAgent

# Create agent instance
agent = ReActDataScienceAgent(
    executor="internal",
    max_iterations=15
)

# Run analysis task
result = agent.run("Load the data and perform exploratory analysis")
print(result)
```

### With Data Directory

```python
# Upload data directory and analyze
agent = ReActDataScienceAgent(
    executor="tci",
    data_dir="/path/to/dataset",
    max_iterations=20
)

task = """
Analyze the uploaded CSV files:
1. Show basic statistics
2. Create visualizations
3. Identify patterns or anomalies
"""

result = agent.run(task)
```

### Session Continuity

```python
# Continue from existing session
agent = ReActDataScienceAgent(
    session_id="existing_session_123",
    executor="internal"
)

result = agent.run("Continue the previous analysis with additional insights")
```

**Sources:** [open_data_scientist/codeagent.py:226-277]()

## Error Handling and Exceptions

### SessionSwapError

Raised when the execution environment unexpectedly changes session IDs, indicating potential data corruption or long-running task issues.

```python
try:
    result = agent.run(task)
except SessionSwapError as e:
    print(f"Session integrity compromised: {e}")
    # Handle session recovery or restart
```

### General Exception Handling

The `run()` method includes built-in error recovery that adds errors to the conversation history, allowing the agent to learn from failures and retry with different approaches.

**Sources:** [open_data_scientist/codeagent.py:26-27](), [open_data_scientist/codeagent.py:198-215]()

## Configuration and Environment

### Model Configuration

The agent uses the Together AI API client for language model interactions. The default model is `"deepseek-ai/DeepSeek-V3"` with a temperature of `0.1`.

### Execution Backends

The `executor` parameter determines the code execution environment:

- `"internal"`: Uses local Docker interpreter service on port 8123
- `"tci"`: Uses Together Code Interpreter cloud service

**Sources:** [open_data_scientist/codeagent.py:21-24](), [open_data_scientist/codeagent.py:56]()

## Integration with Utilities

### Code Execution Factory

The agent uses `execute_code_factory()` to create executor functions based on the specified backend type.

### File Management

Data directory uploads are handled automatically through `upload_file_internal()` and `create_tci_session_with_data()` functions.

### Rich Console Output

The agent uses Rich library components for formatted terminal output, including panels, syntax highlighting, and progress indicators.

**Sources:** [open_data_scientist/codeagent.py:10-15](), [open_data_scientist/codeagent.py:50-55]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [interpreter/Dockerfile](interpreter/Dockerfile)
- [interpreter/docker-compose.yml](interpreter/docker-compose.yml)

</details>



This document covers setting up a local development environment for the Open Data Scientist system, including the containerized interpreter service, dependency management, and development workflow. For detailed information about the interpreter service APIs and endpoints, see [Docker Interpreter Service](#5.1). For testing procedures and test suite execution, see [Testing Framework](#5.2). For automated deployment and CI/CD processes, see [CI/CD Pipeline](#5.3).

## Prerequisites and System Requirements

The development environment requires Docker and Docker Compose for running the containerized interpreter service locally. The system is designed to work with Python 3.12 and includes comprehensive machine learning dependencies.

### Required Software

| Component | Version | Purpose |
|-----------|---------|---------|
| Docker | Latest | Container runtime for interpreter service |
| Docker Compose | Latest | Service orchestration |
| Python | 3.12+ | Development and testing |
| curl | Any | Health check validation |

## Local Development Setup

### Docker Environment Architecture

The development environment centers around a containerized interpreter service that provides isolated code execution capabilities.

```mermaid
graph TB
    subgraph "Host Development Machine"
        DevCode["Developer Code"]
        DockerCompose["docker-compose.yml"]
        TestSuite["Test Suite"]
    end
    
    subgraph "Docker Container :8123"
        FastAPI["FastAPI Web Server"]
        PythonRuntime["Python 3.12 Runtime"]
        MLStack["ML Dependencies<br/>pandas, numpy, sklearn"]
        AppDirectory["/app (Working Directory)"]
        
        subgraph "Data Directories"
            CustomData["/app/custom_data/<br/>(User uploads)"]
            DownloadedData["/app/downloaded_data/<br/>(Pre-provisioned)"]
            SpookyMount["/app/spooky<br/>(Volume mount)"]
            JigsawMount["/app/jigsaw<br/>(Volume mount)"]
        end
        
        subgraph "API Endpoints"
            HealthEndpoint["/health"]
            SessionsEndpoint["/sessions"]
            ExecuteEndpoint["/execute"]
            UploadEndpoint["/upload"]
        end
    end
    
    subgraph "Host Volume Mounts"
        SpookyData["../eval/kaggle_data/spooky"]
        JigsawData["../eval/kaggle_data/jigsaw"]
    end
    
    DockerCompose --> FastAPI
    DevCode --> HealthEndpoint
    TestSuite --> SessionsEndpoint
    TestSuite --> ExecuteEndpoint
    
    FastAPI --> PythonRuntime
    PythonRuntime --> MLStack
    PythonRuntime --> AppDirectory
    
    SpookyData --> SpookyMount
    JigsawData --> JigsawMount
    
    AppDirectory --> CustomData
    AppDirectory --> DownloadedData
```

Sources: [interpreter/docker-compose.yml:1-18](), [interpreter/Dockerfile:1-47]()

### Container Build Process

The Docker container follows a specific build sequence to ensure all dependencies and data are properly configured.

```mermaid
graph TD
    BaseImage["python:3.12-slim"]
    SystemDeps["Install gcc + system deps"]
    WorkDir["Set WORKDIR=/app"]
    CustomDataDir["Create /app/custom_data"]
    
    CopyReqs["Copy requirements.txt"]
    InstallPython["Install Python dependencies"]
    InstallML["Install ML packages<br/>huggingface_hub, transformers"]
    
    CopyApp["Copy application code"]
    CreateDownloaded["mkdir -p /app/downloaded_data"]
    DownloadData["Run download_data.py"]
    DebugFilesystem["Debug filesystem state"]
    
    ExposePort["EXPOSE 8000"]
    RunApp["CMD python run.py"]
    
    BaseImage --> SystemDeps
    SystemDeps --> WorkDir
    WorkDir --> CustomDataDir
    CustomDataDir --> CopyReqs
    CopyReqs --> InstallPython
    InstallPython --> InstallML
    InstallML --> CopyApp
    CopyApp --> CreateDownloaded
    CreateDownloaded --> DownloadData
    DownloadData --> DebugFilesystem
    DebugFilesystem --> ExposePort
    ExposePort --> RunApp
```

Sources: [interpreter/Dockerfile:1-47]()

## Environment Configuration

### Docker Compose Service Definition

The `docker-compose.yml` configures the interpreter service with specific port mappings, volume mounts, and health monitoring.

| Configuration | Value | Purpose |
|---------------|--------|---------|
| Service Name | `interpreter` | Container identifier |
| Port Mapping | `8123:8123` | External access to API |
| Restart Policy | `unless-stopped` | Automatic recovery |
| Health Check | `curl -f http://localhost:8123/health` | Service monitoring |

**Volume Mounts:**
- `../eval/kaggle_data/spooky:/app/spooky:rw` - Kaggle Spooky dataset
- `../eval/kaggle_data/jigsaw:/app/jigsaw:rw` - Kaggle Jigsaw dataset

**Environment Variables:**
- `PYTHONPATH=/app` - Python module resolution
- `PYTHONDONTWRITEBYTECODE=1` - Disable .pyc files
- `PYTHONUNBUFFERED=1` - Real-time output

Sources: [interpreter/docker-compose.yml:1-18](), [interpreter/Dockerfile:10-13]()

### Health Check Configuration

The service includes comprehensive health monitoring with specific timing parameters:

- **Interval:** 30 seconds between checks
- **Timeout:** 10 seconds per check
- **Retries:** 3 attempts before failure
- **Start Period:** 40 seconds initial grace period

Sources: [interpreter/docker-compose.yml:12-17]()

## Development Workflow

### Starting the Development Environment

1. **Build and Start Services:**
   ```bash
   cd interpreter
   docker-compose up --build
   ```

2. **Verify Service Health:**
   ```bash
   curl -f http://localhost:8123/health
   ```

3. **Monitor Logs:**
   ```bash
   docker-compose logs -f interpreter
   ```

### File System Layout

The container organizes files into specific directories for different purposes:

```mermaid
graph TB
    AppRoot["/app (Container Root)"]
    
    subgraph "Application Code"
        PythonModules["Python modules"]
        RunScript["run.py (Entry point)"]
        DownloadScript["download_data.py"]
        Requirements["requirements.txt"]
    end
    
    subgraph "Data Directories"
        CustomData["/app/custom_data/<br/>(Runtime uploads)"]
        DownloadedData["/app/downloaded_data/<br/>(Build-time data)"]
        SpookyData["/app/spooky<br/>(Kaggle mount)"]
        JigsawData["/app/jigsaw<br/>(Kaggle mount)"]
    end
    
    AppRoot --> PythonModules
    AppRoot --> RunScript
    AppRoot --> DownloadScript
    AppRoot --> Requirements
    AppRoot --> CustomData
    AppRoot --> DownloadedData
    AppRoot --> SpookyData
    AppRoot --> JigsawData
```

Sources: [interpreter/Dockerfile:5-42](), [interpreter/docker-compose.yml:9-10]()

### Debugging Build Issues

The Dockerfile includes extensive debugging output to troubleshoot data download and filesystem issues:

**Debug Commands in Build:**
- List `/app` contents after download script
- Recursively list `/app/downloaded_data` contents  
- Global search for `payments.csv`
- Current working directory verification

These debug statements help identify issues with the `download_data.py` script execution and file placement.

Sources: [interpreter/Dockerfile:37-42]()

## Development Integration Points

### Port Configuration

The development environment uses specific port mappings to avoid conflicts:

- **Container Internal:** Port 8000 (exposed in Dockerfile)
- **Host External:** Port 8123 (mapped in docker-compose)
- **Health Check:** Uses port 8123 for external validation

This configuration allows the interpreter service to run alongside other development services without port conflicts.

Sources: [interpreter/Dockerfile:44](), [interpreter/docker-compose.yml:5](), [interpreter/docker-compose.yml:13]()

### Data Volume Strategy

The system uses a hybrid approach for data management:

1. **Build-time Data:** Downloaded during container build via `download_data.py`
2. **Runtime Data:** Uploaded via API to `/app/custom_data/`
3. **Evaluation Data:** Mounted from host filesystem for Kaggle datasets

This strategy balances performance (pre-downloaded data) with flexibility (runtime uploads) and evaluation needs (external datasets).

Sources: [interpreter/Dockerfile:35](), [interpreter/Dockerfile:8](), [interpreter/docker-compose.yml:9-10]()

---

# Page: Docker Interpreter Service

# Docker Interpreter Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [interpreter/Dockerfile](interpreter/Dockerfile)
- [tests/test_functional.py](tests/test_functional.py)

</details>



The Docker Interpreter Service provides a containerized Python execution environment that enables secure, isolated code execution for the Open Data Scientist system. This service runs as a standalone Docker container and exposes a REST API for executing Python code, managing execution sessions, and handling file uploads. For information about how this service integrates with the overall system architecture, see [Core Architecture](#3). For details about the testing framework that validates this service, see [Testing Framework](#5.2).

## Service Architecture

The Docker Interpreter Service operates as a self-contained execution environment built on Python 3.12 with pre-installed data science libraries. It provides session-based isolation, allowing multiple concurrent users to execute code independently without interference.

### Container Structure

```mermaid
graph TB
    subgraph DockerContainer["Docker Container :8123"]
        subgraph WebLayer["Web Server Layer"]
            FastAPI["FastAPI Application"]
            RunPy["run.py"]
        end
        
        subgraph ExecutionLayer["Execution Layer"]
            PythonRuntime["Python 3.12 Runtime"]
            SessionManager["Session Management"]
            CodeExecutor["Code Execution Engine"]
        end
        
        subgraph FileSystem["File System"]
            CustomData["/app/custom_data/<br/>User Uploaded Files"]
            DownloadedData["/app/downloaded_data/<br/>Pre-provisioned Data"]
            AppDir["/app/<br/>Application Root"]
        end
        
        subgraph Libraries["Pre-installed Libraries"]
            DataScience["pandas, numpy, sklearn<br/>matplotlib, seaborn"]
            MLLibs["huggingface_hub<br/>sentence-transformers<br/>transformers, torch"]
        end
    end
    
    subgraph ExternalClients["External Clients"]
        TestSuite["test_functional.py"]
        CLIAgent["CLI Agent"]
        PythonAPI["Python API"]
    end
    
    RunPy --> FastAPI
    FastAPI --> SessionManager
    FastAPI --> CodeExecutor
    CodeExecutor --> PythonRuntime
    SessionManager --> PythonRuntime
    
    PythonRuntime --> CustomData
    PythonRuntime --> DownloadedData
    PythonRuntime --> DataScience
    PythonRuntime --> MLLibs
    
    TestSuite --> FastAPI
    CLIAgent --> FastAPI
    PythonAPI --> FastAPI
```

**Sources:** [interpreter/Dockerfile:1-47](), [tests/test_functional.py:11]()

## REST API Endpoints

The service exposes several REST endpoints for different operations. All endpoints communicate via HTTP on port 8123.

### API Endpoint Structure

```mermaid
graph TB
    subgraph HTTPServer["HTTP Server :8123"]
        subgraph HealthEndpoint["Health Check"]
            HealthGET["GET /health"]
        end
        
        subgraph SessionEndpoints["Session Management"]
            SessionsPOST["POST /sessions"]
            SessionsGET["GET /sessions/{id}"]
            SessionsDELETE["DELETE /sessions/{id}"]
        end
        
        subgraph ExecutionEndpoint["Code Execution"]
            ExecutePOST["POST /execute"]
        end
        
        subgraph FileEndpoint["File Management"]
            UploadPOST["POST /upload"]
        end
    end
    
    subgraph ResponseStructure["Response Structure"]
        HealthResponse["{\"status\": \"healthy\"}"]
        SessionResponse["{\"session_id\": \"uuid\"}"]
        ExecuteResponse["{\"success\": bool,<br/>\"result\": any,<br/>\"error\": str,<br/>\"session_id\": str}"]
        UploadResponse["{\"success\": bool,<br/>\"uploaded_files\": list,<br/>\"error\": str}"]
    end
    
    HealthGET --> HealthResponse
    SessionsPOST --> SessionResponse
    SessionsGET --> SessionResponse
    ExecutePOST --> ExecuteResponse
    UploadPOST --> UploadResponse
```

**Sources:** [tests/test_functional.py:14-17](), [tests/test_functional.py:20-25](), [tests/test_functional.py:28-34]()

### Endpoint Behavior

| Endpoint | Method | Purpose | Key Features |
|----------|--------|---------|--------------|
| `/health` | GET | Service health check | Returns `{"status": "healthy"}` |
| `/sessions` | POST | Create new session | Returns unique `session_id` |
| `/sessions/{id}` | GET | Get session info | Returns session variables and metadata |
| `/sessions/{id}` | DELETE | Delete session | Cleans up session resources |
| `/execute` | POST | Execute Python code | Supports both session-specific and stateless execution |
| `/upload` | POST | Upload files | Stores files in `/app/custom_data/` directory |

**Sources:** [tests/test_functional.py:14-148]()

## Session Management and Isolation

The service implements robust session isolation, ensuring that variables, file operations, and memory usage in one session do not affect others. Each session maintains its own Python namespace and execution context.

### Session Lifecycle

```mermaid
graph TD
    CreateSession["POST /sessions"] --> SessionID["Generate UUID session_id"]
    SessionID --> SessionStorage["Store session in memory"]
    
    subgraph SessionOperations["Session Operations"]
        ExecuteCode["POST /execute with session_id"]
        GetInfo["GET /sessions/{id}"]
        UploadFiles["POST /upload (global)"]
    end
    
    SessionStorage --> ExecuteCode
    SessionStorage --> GetInfo
    
    ExecuteCode --> VariableState["Maintain variable state"]
    ExecuteCode --> FileState["Maintain file system state"]
    
    subgraph Isolation["Isolation Mechanisms"]
        VariableState --> NamespaceIsolation["Separate Python namespaces"]
        FileState --> WorkdirIsolation["Separate working directories"]
        MemoryState["Memory isolation"] --> ProcessIsolation["Process-level separation"]
    end
    
    DeleteSession["DELETE /sessions/{id}"] --> Cleanup["Clean up resources"]
    Cleanup --> RemoveNamespace["Remove Python namespace"]
    Cleanup --> RemoveFiles["Clean temporary files"]
```

**Sources:** [tests/test_functional.py:45-68](), [tests/test_functional.py:70-94](), [tests/test_functional.py:96-122]()

### Concurrent Session Testing

The service has been validated to handle high concurrency scenarios. The test suite verifies isolation across 50 concurrent sessions executing different mathematical operations simultaneously.

**Sources:** [tests/test_functional.py:299-355](), [tests/test_functional.py:358-423](), [tests/test_functional.py:425-465]()

## Code Execution Environment

The execution environment provides a complete Python 3.12 runtime with pre-installed data science libraries. Code execution supports both expression evaluation and complex multi-statement programs.

### Execution Features

| Feature | Description | Example Test |
|---------|-------------|--------------|
| Expression evaluation | Returns computed values directly | `2 + 2` returns `4` |
| Print statement handling | Captures and returns printed output | `print('hello')` returns `"hello world"` |
| Stateful execution | Variables persist within sessions | Set `x = 10`, then use `x` in subsequent calls |
| Error handling | Returns structured error information | Syntax errors and runtime errors captured |
| Library support | Full access to scientific Python ecosystem | `numpy`, `pandas`, `matplotlib`, `sklearn` |

**Sources:** [tests/test_functional.py:28-43](), [tests/test_functional.py:124-138](), [interpreter/Dockerfile:23-26]()

### Pre-installed Libraries

The container includes comprehensive data science libraries installed during the Docker build process:

- **Core Data Science**: `pandas`, `numpy`, `matplotlib`, `seaborn`, `scikit-learn`
- **Machine Learning**: `huggingface_hub`, `sentence-transformers`, `transformers`, `torch`, `accelerate`
- **System Libraries**: Built with `gcc` for compiled extensions

**Sources:** [interpreter/Dockerfile:21-26]()

## File Handling System

The service provides file upload capabilities and manages two distinct data directories for user files and pre-provisioned datasets.

### File System Structure

```mermaid
graph TB
    subgraph FileSystem["Container File System"]
        subgraph UserData["User Data (/app/custom_data/)"]
            UploadedFiles["Uploaded CSV/Text Files"]
            TempFiles["Session Temporary Files"]
        end
        
        subgraph PreData["Pre-provisioned Data (/app/downloaded_data/)"]
            KaggleData["Kaggle Datasets"]
            FinancialData["payments.csv"]
        end
        
        subgraph AppRoot["Application Root (/app/)"]
            PythonCode["Python Application Code"]
            RequirementsFile["requirements.txt"]
            DownloadScript["download_data.py"]
        end
    end
    
    subgraph UploadProcess["Upload Process"]
        ClientUpload["Client POST /upload"] --> ClearPrevious["Clear /app/custom_data/"]
        ClearPrevious --> SaveFiles["Save uploaded files"]
        SaveFiles --> ReturnList["Return uploaded_files list"]
    end
    
    ClientUpload --> UserData
    DownloadScript --> PreData
```

**Sources:** [tests/test_functional.py:150-248](), [interpreter/Dockerfile:8](), [interpreter/Dockerfile:32-35]()

### File Upload Behavior

The upload endpoint implements a "replace all" strategy - each upload operation clears the `/app/custom_data/` directory before saving new files. This ensures a clean state for each analysis session.

**Key Upload Features:**
- Supports single and multiple file uploads
- Clears previous uploads automatically
- Makes files available at `/app/custom_data/` path
- Returns list of successfully uploaded filenames
- Integrates with code execution for data analysis

**Sources:** [tests/test_functional.py:193-217](), [tests/test_functional.py:219-248]()

## Docker Container Configuration

The container is built using a multi-stage process that ensures all dependencies are properly installed and data is pre-provisioned.

### Build Process

The Dockerfile follows this sequence:
1. **Base Setup**: Python 3.12-slim with working directory `/app`
2. **System Dependencies**: Install `gcc` for compiled Python packages
3. **Python Dependencies**: Install from `requirements.txt` plus additional ML libraries
4. **Application Code**: Copy source code and configuration
5. **Data Provisioning**: Run `download_data.py` to fetch datasets
6. **Service Startup**: Execute via `run.py`

**Sources:** [interpreter/Dockerfile:1-47]()

### Environment Configuration

The container sets critical environment variables for proper operation:

```
PYTHONPATH=/app
PYTHONDONTWRITEBYTECODE=1
PYTHONUNBUFFERED=1
```

These ensure the Python runtime can locate application modules and provides immediate output for code execution feedback.

**Sources:** [interpreter/Dockerfile:11-13]()

### Port Configuration

The container exposes port 8000 internally but the service listens on port 8123 for external connections. This configuration allows for flexible deployment scenarios with port mapping.

**Sources:** [interpreter/Dockerfile:44](), [tests/test_functional.py:11]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_functional.py](tests/test_functional.py)
- [tests/test_variable_isolation.py](tests/test_variable_isolation.py)

</details>



This document covers the comprehensive testing framework for the Open Data Scientist system, focusing on functional testing of the Docker interpreter service, session isolation validation, and end-to-end integration testing. The testing framework ensures reliable execution environments, proper session management, and concurrent operation safety.

For information about the Docker interpreter service architecture, see [Docker Interpreter Service](#5.1). For details about CI/CD pipeline integration, see [CI/CD Pipeline](#5.3).

## Test Architecture Overview

The testing framework is built around two primary test suites that validate different aspects of the system through HTTP API testing against the containerized interpreter service.

### Testing Components Architecture

```mermaid
graph TB
    subgraph "Test Suites"
        TestFunctional["test_functional.py<br/>Functional Tests"]
        TestIsolation["test_variable_isolation.py<br/>Session Isolation Tests"]
    end
    
    subgraph "Test Infrastructure"
        HTTPXClient["HTTPX Client<br/>HTTP Testing"]
        AsyncioRunner["Asyncio<br/>Async Test Runner"]
        ThreadPoolExecutor["ThreadPoolExecutor<br/>Concurrent Testing"]
        PytestFramework["pytest<br/>Test Framework"]
    end
    
    subgraph "Target System :8123"
        HealthEndpoint["/health<br/>Health Check"]
        SessionsEndpoint["/sessions<br/>Session Management"]
        ExecuteEndpoint["/execute<br/>Code Execution"]
        UploadEndpoint["/upload<br/>File Upload"]
    end
    
    subgraph "Integration Components"
        ReActAgent["ReActDataScienceAgent<br/>End-to-End Testing"]
        TempFileSystem["tempfile<br/>File Management"]
        ExternalDataSources["External Data<br/>Titanic Dataset"]
    end
    
    TestFunctional --> HTTPXClient
    TestIsolation --> HTTPXClient
    
    HTTPXClient --> HealthEndpoint
    HTTPXClient --> SessionsEndpoint
    HTTPXClient --> ExecuteEndpoint
    HTTPXClient --> UploadEndpoint
    
    TestFunctional --> AsyncioRunner
    TestFunctional --> ThreadPoolExecutor
    TestIsolation --> ThreadPoolExecutor
    
    TestFunctional --> ReActAgent
    TestFunctional --> TempFileSystem
    TestFunctional --> ExternalDataSources
    
    PytestFramework --> TestFunctional
    PytestFramework --> TestIsolation
```

Sources: [tests/test_functional.py:1-11](), [tests/test_variable_isolation.py:1-6]()

## Core Functional Tests

The `test_functional.py` module provides comprehensive validation of the Docker interpreter service's core functionality through direct HTTP API testing.

### Basic Service Tests

| Test Function | Purpose | Endpoint Tested |
|---------------|---------|-----------------|
| `test_health_check` | Validates service availability | `GET /health` |
| `test_create_session` | Tests session creation | `POST /sessions` |
| `test_get_session_info` | Verifies session metadata retrieval | `GET /sessions/{id}` |
| `test_delete_session` | Confirms session cleanup | `DELETE /sessions/{id}` |

### Code Execution Test Matrix

```mermaid
graph TD
    subgraph "Execution Test Categories"
        SimpleExecution["test_execute_simple_expression<br/>Basic arithmetic: 2 + 2"]
        PrintExecution["test_execute_with_print<br/>Output capture: print('hello world')"]
        StatefulExecution["test_stateful_execution<br/>Variable persistence across calls"]
        ErrorHandling["Error Tests<br/>Syntax & Runtime Errors"]
    end
    
    subgraph "Session Management Tests"
        MultipleSessionsIsolation["test_multiple_sessions_isolation<br/>Cross-session variable isolation"]
        SessionInfo["test_get_session_info<br/>Session metadata validation"]
        SessionCleanup["test_delete_session<br/>Session deletion verification"]
    end
    
    subgraph "Advanced Execution Tests"
        FileOperations["test_session_file_operations_isolation<br/>File system isolation"]
        LargeDataIsolation["test_session_large_data_isolation<br/>Memory isolation validation"]
        ConcurrentExecution["Concurrent Tests<br/>Multi-threaded execution"]
    end
    
    SimpleExecution --> ExecuteEndpoint["/execute endpoint"]
    PrintExecution --> ExecuteEndpoint
    StatefulExecution --> ExecuteEndpoint
    ErrorHandling --> ExecuteEndpoint
    
    MultipleSessionsIsolation --> ExecuteEndpoint
    SessionInfo --> SessionsEndpoint["/sessions/{id} endpoint"]
    SessionCleanup --> SessionsEndpoint
    
    FileOperations --> ExecuteEndpoint
    LargeDataIsolation --> ExecuteEndpoint
    ConcurrentExecution --> ExecuteEndpoint
```

Sources: [tests/test_functional.py:14-148](), [tests/test_functional.py:425-525]()

### File Upload Testing

The file upload functionality is validated through a series of tests that ensure proper file handling and integration with code execution:

- `test_upload_single_file`: Validates single file upload to `/upload`
- `test_upload_multiple_files`: Tests batch file upload functionality  
- `test_upload_clears_previous_files`: Ensures file replacement behavior
- `test_upload_with_code_execution`: Validates file accessibility from Python code

Sources: [tests/test_functional.py:150-248]()

## Session Isolation Testing

The `test_variable_isolation.py` module focuses specifically on validating that execution sessions maintain proper isolation boundaries.

### Isolation Test Categories

```mermaid
graph LR
    subgraph "Variable Isolation Tests"
        BasicIsolation["test_basic_variable_isolation<br/>Simple variable separation"]
        ComplexIsolation["test_complex_variable_isolation<br/>Data structure isolation"]
        FunctionIsolation["test_function_definition_isolation<br/>Function scope separation"]
        ClassIsolation["test_class_definition_isolation<br/>Class definition isolation"]
    end
    
    subgraph "Advanced Isolation Tests"
        ImportIsolation["test_variable_isolation_with_imports<br/>Module import + variable isolation"]
        ConcurrentIsolation["test_concurrent_variable_isolation<br/>Thread-safe isolation"]
    end
    
    BasicIsolation --> SessionA["Session A: x = 100"]
    BasicIsolation --> SessionB["Session B: x = 200"]
    
    ComplexIsolation --> SessionAComplex["Session A: Complex dict structures"]
    ComplexIsolation --> SessionBComplex["Session B: Different dict structures"]
    
    FunctionIsolation --> SessionAFunc["Session A: calculate(x) = x*10+1"]
    FunctionIsolation --> SessionBFunc["Session B: calculate(x) = x*100+2"]
    
    ImportIsolation --> SharedModules["json, os modules<br/>shared across sessions"]
    ImportIsolation --> IsolatedVars["Variables remain<br/>session-isolated"]
```

Sources: [tests/test_variable_isolation.py:8-275]()

## Concurrent Testing Framework

The system includes sophisticated concurrent testing to validate thread safety and session isolation under load.

### Concurrent Test Implementations

| Test Method | Concurrency Model | Sessions Tested | Validation Focus |
|-------------|-------------------|-----------------|------------------|
| `test_concurrent_sessions_isolation` | asyncio + AsyncClient | 50 | Mathematical operations isolation |
| `test_concurrent_sessions_isolation_threads` | ThreadPoolExecutor | 50 | Thread-based concurrent access |
| `test_concurrent_variable_isolation` | ThreadPoolExecutor | 10 | Variable isolation under load |

### Concurrent Testing Flow

```mermaid
sequenceDiagram
    participant TestRunner as "Test Runner"
    participant ThreadPool as "ThreadPoolExecutor"
    participant Sessions as "Multiple Sessions"
    participant DockerService as "Docker Service :8123"
    
    TestRunner->>ThreadPool: Submit 50 concurrent tasks
    
    loop For each session (1-50)
        ThreadPool->>DockerService: POST /sessions
        DockerService-->>ThreadPool: session_id
        
        ThreadPool->>DockerService: POST /execute (base_value = session_number)
        DockerService-->>ThreadPool: success
        
        ThreadPool->>DockerService: POST /execute (result = base_value * 102)
        DockerService-->>ThreadPool: calculated result
        
        ThreadPool->>DockerService: POST /execute (return result)
        DockerService-->>ThreadPool: final value
    end
    
    ThreadPool-->>TestRunner: All 50 results
    TestRunner->>TestRunner: Validate each session_number * 102
```

Sources: [tests/test_functional.py:299-423](), [tests/test_variable_isolation.py:277-332]()

## End-to-End Integration Testing

The testing framework includes full integration testing with the `ReActDataScienceAgent` to validate complete system functionality.

### Integration Test Flow

```mermaid
graph TD
    TestStart["test_end_to_end_agent_analysis"]
    
    TestStart --> DownloadData["Download Titanic Dataset<br/>requests.get(github.com/.../titanic.csv)"]
    DownloadData --> CreateTempFile["tempfile.NamedTemporaryFile<br/>Save CSV locally"]
    CreateTempFile --> UploadFile["httpx.post /upload<br/>Upload to Docker service"]
    UploadFile --> InitAgent["ReActDataScienceAgent<br/>executor='internal', max_iterations=5"]
    InitAgent --> RunTask["agent.run('open csv and tell me columns')"]
    RunTask --> ValidateResult["Assert 'PassengerId' in result"]
    ValidateResult --> Cleanup["os.unlink(temp_file_path)"]
    
    subgraph "Integration Points"
        ExternalAPI["External Data Source<br/>raw.githubusercontent.com"]
        FileSystem["Local File System<br/>tempfile management"]
        DockerAPI["Docker Service API<br/>:8123/upload"]
        AgentSystem["ReAct Agent System<br/>codeagent.py"]
    end
```

Sources: [tests/test_functional.py:258-297]()

## Error Handling Validation

The testing framework comprehensively validates error conditions and edge cases:

### Error Test Coverage

| Error Type | Test Function | Expected Behavior |
|------------|---------------|-------------------|
| Syntax Error | `test_execute_syntax_error` | Returns `success: false` with error details |
| Runtime Error | `test_execute_runtime_error` | Captures `NameError` for undefined variables |
| Nonexistent Session | `test_nonexistent_session_get` | Returns HTTP 404 |
| Empty File Upload | `test_upload_empty_files_list` | Returns HTTP 422 validation error |

Sources: [tests/test_functional.py:124-148](), [tests/test_functional.py:250-256]()

## Test Configuration and Setup

### Base Configuration

The testing framework uses a standardized base URL configuration:

```python
BASE_URL = "http://localhost:8123"
```

All tests assume the Docker interpreter service is running and accessible on port 8123. The tests use the `httpx` library for both synchronous and asynchronous HTTP operations.

### Test Dependencies

- `httpx`: HTTP client for API testing
- `pytest`: Test framework and execution
- `asyncio`: Asynchronous testing support  
- `concurrent.futures.ThreadPoolExecutor`: Concurrent testing
- `tempfile`: Temporary file management for integration tests
- `requests`: External data downloading for integration tests

Sources: [tests/test_functional.py:1-11](), [tests/test_variable_isolation.py:1-6]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)

</details>



This document covers the continuous integration and continuous deployment (CI/CD) pipeline for the Open Data Scientist system. The pipeline is implemented using GitHub Actions and focuses on automated testing of the core system components, including the Docker interpreter service and the ReAct agent functionality.

For information about the Docker interpreter service being tested, see [Docker Interpreter Service](#5.1). For details about the individual test suites, see [Testing Framework](#5.2).

## Overview

The CI/CD pipeline provides automated validation of code changes by building the Docker interpreter service, running comprehensive functional tests, and ensuring system reliability across different execution environments. The pipeline is triggered on every push to the main branch and validates the complete system stack from the Docker interpreter service to the ReAct agent functionality.

Sources: [.github/workflows/ci.yml:1-53]()

## GitHub Actions Workflow

The CI pipeline is defined in a single GitHub Actions workflow that orchestrates the entire testing process. The workflow runs on Ubuntu and follows a systematic approach to validate system functionality.

### Workflow Configuration

| Property | Value |
|----------|-------|
| **Trigger** | Push to `main` branch |
| **Runner** | `ubuntu-latest` |
| **Python Version** | 3.12 |
| **Container Port** | 8123 |

The workflow is configured to run automatically on pushes to the main branch, ensuring that all changes are validated before integration.

Sources: [.github/workflows/ci.yml:1-10]()

### CI Pipeline Flow

The following diagram shows the complete CI pipeline execution flow:

```mermaid
graph TD
    Trigger["Push to main branch"] --> Checkout["Checkout code"]
    Checkout --> PythonSetup["Set up Python 3.12"]
    PythonSetup --> InstallDeps["Install test dependencies"]
    InstallDeps --> BuildDocker["Build Docker image"]
    BuildDocker --> StartContainer["Start container on port 8123"]
    StartContainer --> WaitHealthy["Wait for /health endpoint"]
    WaitHealthy --> RunTests["Run functional tests"]
    RunTests --> Cleanup["Stop and remove container"]
    
    subgraph "Test Dependencies"
        InstallDeps --> pytest["pytest"]
        InstallDeps --> pytestasyncio["pytest-asyncio"]
        InstallDeps --> httpx["httpx"]
        InstallDeps --> requests["requests"]
        InstallDeps --> packageinstall["pip install -e ."]
    end
    
    subgraph "Test Suite Execution"
        RunTests --> testfunctional["test_functional.py"]
        RunTests --> testagent["test_agent_data_analysis.py"]
        RunTests --> testvariable["test_variable_isolation.py"]
        RunTests --> testexecutors["test_executors.py"]
    end
    
    subgraph "Docker Operations"
        BuildDocker --> dockerbuild["docker build -t interpreter-test"]
        StartContainer --> dockerrun["docker run -d --name interpreter-container"]
        Cleanup --> dockerstop["docker stop interpreter-container"]
        Cleanup --> dockerrm["docker rm interpreter-container"]
    end
```

Sources: [.github/workflows/ci.yml:11-53]()

## Pipeline Stages

### Environment Setup

The pipeline begins by establishing a clean testing environment with the required dependencies and runtime configuration.

**Python Environment Setup:**
- Python 3.12 installation using `actions/setup-python@v4`
- Package manager upgrade: `python -m pip install --upgrade pip`
- Test dependency installation: `pytest`, `pytest-asyncio`, `httpx`, `requests`
- Development package installation: `pip install -e .`

Sources: [.github/workflows/ci.yml:15-24]()

### Docker Image Build and Deployment

The pipeline builds and deploys the interpreter Docker image to create an isolated testing environment.

```mermaid
graph LR
    BuildContext["interpreter/ directory"] --> DockerBuild["docker build -t interpreter-test"]
    DockerBuild --> DockerRun["docker run -d --name interpreter-container -p 8123:8123"]
    DockerRun --> HealthCheck["curl -f http://localhost:8123/health"]
    HealthCheck --> TestReady["Container ready for testing"]
```

The Docker container is started with the name `interpreter-container` and exposes the interpreter service on port 8123. A health check with a 60-second timeout ensures the container is fully operational before testing begins.

Sources: [.github/workflows/ci.yml:26-38]()

### Test Execution

The pipeline executes a comprehensive test suite that validates different aspects of the system functionality:

| Test File | Purpose |
|-----------|---------|
| `test_functional.py` | Core system functionality validation |
| `test_agent_data_analysis.py` | ReAct agent data analysis capabilities |
| `test_variable_isolation.py` | Session isolation and variable scoping |
| `test_executors.py` | Code execution engine validation |

All tests are executed using `pytest` with verbose output (`-v` flag) to provide detailed test results. The `TOGETHER_API_KEY` environment variable is made available to tests that require external API access.

Sources: [.github/workflows/ci.yml:40-47]()

### Cleanup and Resource Management

The pipeline includes robust cleanup procedures to ensure proper resource management:

```mermaid
graph TD
    TestComplete["Test execution complete"] --> AlwaysCleanup["if: always()"]
    AlwaysCleanup --> StopContainer["docker stop interpreter-container"]
    StopContainer --> RemoveContainer["docker rm interpreter-container"]
    StopContainer --> StopError["Stop fails"]
    StopError --> TrueFlag["|| true"]
    RemoveContainer --> RemoveError["Remove fails"]
    RemoveError --> TrueFlag2["|| true"]
    TrueFlag --> CleanupComplete["Cleanup complete"]
    TrueFlag2 --> CleanupComplete
```

The cleanup stage uses the `if: always()` condition to ensure container cleanup occurs regardless of test outcomes. The `|| true` operators prevent cleanup failures from affecting the overall pipeline status.

Sources: [.github/workflows/ci.yml:49-53]()

## Integration with System Components

The CI pipeline directly integrates with and validates several core system components:

### Docker Interpreter Service Integration

The pipeline builds and tests the Docker interpreter service by:
- Building the Docker image from the `interpreter/` directory
- Starting the container with the `interpreter-test` tag
- Validating the `/health` endpoint availability
- Testing the complete API surface through functional tests

### ReAct Agent Testing

The pipeline validates the ReAct agent functionality through:
- `test_agent_data_analysis.py`: Tests the agent's data analysis capabilities
- `test_variable_isolation.py`: Validates session isolation between agent interactions
- `test_executors.py`: Tests the dual execution environment support (TCI vs Internal)

### Functional System Validation

The `test_functional.py` suite provides end-to-end validation of the complete system stack, ensuring that all components work together correctly in the CI environment.

Sources: [.github/workflows/ci.yml:44-46]()

## Environment Variables and Secrets

The pipeline uses GitHub Secrets to manage sensitive configuration:

| Secret | Purpose |
|--------|---------|
| `TOGETHER_API_KEY` | Authentication for Together AI API during TCI executor tests |

The API key is securely injected into the test environment and enables validation of cloud-based execution scenarios.

Sources: [.github/workflows/ci.yml:41-42]()

---

# Page: Evaluation Framework

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/README.md](eval/README.md)
- [eval/results/dabstep_submission.jsonl](eval/results/dabstep_submission.jsonl)
- [eval/results/kaggle_jigsaw_submission.csv](eval/results/kaggle_jigsaw_submission.csv)
- [eval/results/kaggle_spooky_submission.csv](eval/results/kaggle_spooky_submission.csv)

</details>



This document covers the comprehensive evaluation system used to assess the ReAct Data Science Agent's performance across different domains and task types. The evaluation framework consists of two specialized evaluation tracks: DABstep for financial data analysis and Kaggle for machine learning competitions.

For information about the core agent architecture that powers these evaluations, see [Core Architecture](#3). For details about the execution environments used during evaluation, see [Execution Environments](#3.2).

## Overview

The evaluation framework provides two distinct testing environments designed to validate different aspects of the agent's capabilities. Each evaluation track uses specialized prompting strategies and domain-specific datasets to ensure comprehensive assessment of the agent's reasoning and code execution abilities.

```mermaid
graph TB
    subgraph "Evaluation Framework"
        EvalController["eval/"]
        DABstepEval["dabstep.py"]
        KaggleEval["kaggle.py"]
        ResultsDir["results/"]
    end
    
    subgraph "DABstep Track"
        DABstepData["/app/downloaded_data/"]
        PaymentsCSV["payments.csv"]
        ManualMD["manual.md"]
        DABstepSubmission["dabstep_submission.jsonl"]
    end
    
    subgraph "Kaggle Track"
        KaggleData["/app/kaggle_data/"]
        JigsawData["jigsaw/"]
        SpookyData["spooky/"]
        KaggleSubmissions["*.csv submissions"]
    end
    
    subgraph "Agent Integration"
        ReActAgent["ReActDataScienceAgent"]
        ExecutorFactory["executors.py"]
        InternalExecutor["Internal Docker"]
    end
    
    EvalController --> DABstepEval
    EvalController --> KaggleEval
    
    DABstepEval --> DABstepData
    DABstepEval --> ReActAgent
    DABstepData --> PaymentsCSV
    DABstepData --> ManualMD
    DABstepEval --> DABstepSubmission
    
    KaggleEval --> KaggleData
    KaggleEval --> ReActAgent
    KaggleData --> JigsawData
    KaggleData --> SpookyData
    KaggleEval --> KaggleSubmissions
    
    ReActAgent --> ExecutorFactory
    ExecutorFactory --> InternalExecutor
    
    DABstepSubmission --> ResultsDir
    KaggleSubmissions --> ResultsDir
```

**Sources:** [eval/README.md:1-114](), [eval/results/dabstep_submission.jsonl:1-10](), [eval/results/kaggle_spooky_submission.csv:1-10]()

## DABstep Evaluation

DABstep provides domain-specific evaluation focusing on financial data analysis with complex multi-step reasoning requirements. The evaluation emphasizes precise numerical and categorical answer generation within a specialized financial domain context.

### Architecture and Data Flow

```mermaid
graph LR
    subgraph "DABstep Execution Flow"
        PythonScript["dabstep.py"]
        TestCases["DABstep Test Cases"]
        DomainPrompts["Domain-Specific Prompts"]
        
        subgraph "Data Sources"
            PaymentsData["/app/downloaded_data/data/context/payments.csv"]
            DomainManual["/app/downloaded_data/manual.md"]
            FeesJSON["fees.json"]
        end
        
        subgraph "Agent Processing"
            AgentInstance["ReActDataScienceAgent"]
            PromptTemplate["Financial Domain Instructions"]
            CodeExecution["Docker Execution Environment"]
        end
        
        subgraph "Output Generation"
            TaskResults["Individual Task Results"]
            SubmissionFile["dabstep_submission.jsonl"]
            ResultFormat["{task_id, agent_answer, reasoning_trace}"]
        end
    end
    
    PythonScript --> TestCases
    TestCases --> DomainPrompts
    DomainPrompts --> AgentInstance
    
    PaymentsData --> AgentInstance
    DomainManual --> AgentInstance
    FeesJSON --> AgentInstance
    
    AgentInstance --> PromptTemplate
    PromptTemplate --> CodeExecution
    CodeExecution --> TaskResults
    TaskResults --> SubmissionFile
    SubmissionFile --> ResultFormat
```

**Sources:** [eval/README.md:6-40](), [eval/results/dabstep_submission.jsonl:1-50]()

### Implementation Details

The DABstep evaluation uses automatic data provisioning through Docker build processes, eliminating manual setup requirements. The evaluation script [eval/dabstep.py]() implements specialized prompting that emphasizes domain manual consultation and precise financial terminology understanding.

Key features include:
- **Automatic data setup**: Data files are pre-downloaded during `interpreter/Dockerfile` build
- **Domain expertise**: Specialized prompts reference financial transaction analysis concepts
- **Precise file paths**: Uses absolute paths like `/app/downloaded_data/data/context/payments.csv`
- **Ground truth validation**: Compares agent answers against expected responses

The submission format uses JSONL with fields: `task_id`, `agent_answer`, and `reasoning_trace`, as demonstrated in [eval/results/dabstep_submission.jsonl:1-10]().

**Sources:** [eval/README.md:18-40](), [eval/results/dabstep_submission.jsonl:1-50]()

## Kaggle Competition Evaluation

The Kaggle evaluation framework tests end-to-end machine learning capabilities across multiple competition types. This evaluation emphasizes the agent's ability to perform complete ML pipelines from data exploration to submission generation.

### Competition Support Matrix

| Competition | Task Type | Submission Format | Data Directory |
|-------------|-----------|-------------------|----------------|
| `jigsaw` | Multi-label Classification | `id,toxic,severe_toxic,obscene,threat,insult,identity_hate` | `/app/jigsaw/` |
| `spooky` | Multi-class Classification | `id,EAP,HPL,MWS` | `/app/spooky/` |

**Sources:** [eval/README.md:84-87](), [eval/results/kaggle_jigsaw_submission.csv:1-5](), [eval/results/kaggle_spooky_submission.csv:1-5]()

### Evaluation Workflow

```mermaid
graph TD
    subgraph "Kaggle Evaluation Process"
        KaggleScript["kaggle.py"]
        CompetitionConfig["COMPETITIONS mapping"]
        APICredentials["~/.kaggle/kaggle.json"]
        
        subgraph "Data Acquisition"
            DownloadScripts["download_*_data.sh"]
            CompetitionData["/app/kaggle_data/{competition}/"]
            TrainData["train.csv"]
            TestData["test.csv"]
        end
        
        subgraph "Agent Execution"
            MLPrompts["General ML Competition Prompts"]
            DataExploration["Exploratory Data Analysis"]
            ModelTraining["Model Development"]
            PredictionGeneration["Test Set Predictions"]
        end
        
        subgraph "Submission Generation"
            SubmissionCSV["submission.csv"]
            CompetitionFormat["Competition-specific columns"]
            ResultsStorage["eval/results/"]
        end
    end
    
    KaggleScript --> CompetitionConfig
    CompetitionConfig --> APICredentials
    APICredentials --> DownloadScripts
    DownloadScripts --> CompetitionData
    CompetitionData --> TrainData
    CompetitionData --> TestData
    
    TrainData --> MLPrompts
    TestData --> MLPrompts
    MLPrompts --> DataExploration
    DataExploration --> ModelTraining
    ModelTraining --> PredictionGeneration
    PredictionGeneration --> SubmissionCSV
    SubmissionCSV --> CompetitionFormat
    CompetitionFormat --> ResultsStorage
```

**Sources:** [eval/README.md:55-94](), [eval/README.md:84-87]()

### Implementation Architecture

The Kaggle evaluation requires manual setup including API credentials and data download scripts. The [eval/kaggle.py]() script implements flexible prompting strategies that adapt to different competition types while maintaining consistent submission formatting requirements.

Key implementation components:
- **Manual data acquisition**: Users execute competition-specific download scripts
- **Dynamic path handling**: Uses competition-specific directories like `/app/jigsaw` and `/app/spooky`
- **Flexible prompting**: General ML instructions that work across different problem types
- **Submission validation**: Ensures proper CSV formatting with competition-required columns

The evaluation supports extensibility through the `COMPETITIONS` mapping, allowing addition of new competitions by extending the configuration structure.

**Sources:** [eval/README.md:55-83](), [eval/README.md:84-94]()

## Results and Submission Formats

The evaluation framework generates structured output files for analysis and validation. Each evaluation track produces distinct submission formats optimized for their respective validation processes.

### DABstep Results Structure

DABstep submissions use JSONL format in [eval/results/dabstep_submission.jsonl]() with structure:
```json
{"task_id": "1480", "agent_answer": "156, 159, 298, 424, 522, 528, 703, 742", "reasoning_trace": "Not available"}
```

### Kaggle Results Structure

Kaggle submissions generate competition-specific CSV files:
- **Jigsaw**: [eval/results/kaggle_jigsaw_submission.csv]() with columns for multi-label toxicity classification
- **Spooky**: [eval/results/kaggle_spooky_submission.csv]() with probability distributions across author classes

The results demonstrate the agent's capability to handle both precise factual answers (DABstep) and probabilistic predictions (Kaggle) across different domains.

**Sources:** [eval/results/dabstep_submission.jsonl:1-50](), [eval/results/kaggle_jigsaw_submission.csv:1-10](), [eval/results/kaggle_spooky_submission.csv:1-10]()

## Framework Comparison

| Aspect | DABstep | Kaggle |
|--------|---------|---------|
| **Setup Process** | Automatic via Docker build | Manual API + download scripts |
| **Domain Focus** | Financial data analysis | General ML competitions |
| **Task Type** | Factoid Q&A with precise answers | End-to-end ML model building |
| **File Paths** | Fixed absolute paths (`/app/downloaded_data/`) | Dynamic competition-specific (`/app/{competition}/`) |
| **Submission Format** | JSONL with `task_id`, `agent_answer` | CSV with competition-specific columns |
| **Validation Method** | Ground truth comparison | Competition leaderboard submission |

This dual-track evaluation approach validates the ReAct Data Science Agent's versatility across structured analytical tasks and open-ended machine learning challenges, demonstrating the framework's adaptability to different prompting strategies and domain requirements.

**Sources:** [eval/README.md:95-106](), [eval/README.md:107-114]()

---

# Page: DABstep Evaluation

# DABstep Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/README.md](eval/README.md)
- [eval/dabstep.py](eval/dabstep.py)
- [eval/results/dabstep_submission.jsonl](eval/results/dabstep_submission.jsonl)
- [eval/results/kaggle_jigsaw_submission.csv](eval/results/kaggle_jigsaw_submission.csv)
- [eval/results/kaggle_spooky_submission.csv](eval/results/kaggle_spooky_submission.csv)

</details>



This document covers the DABstep evaluation framework, a specialized system for testing the ReAct Data Science Agent's capabilities on complex financial data analysis tasks. DABstep focuses on domain-specific reasoning with multi-step questions requiring precise factual answers based on financial transaction data.

For information about the broader evaluation framework including Kaggle competitions, see [Evaluation Framework](#6). For details about the core agent being evaluated, see [ReAct Data Science Agent](#3.1).

## System Architecture

The DABstep evaluation system is built around the `ReActDataScienceAgent` and implements a concurrent task processing pipeline with specialized domain prompting.

### Core Components Architecture

```mermaid
graph TB
    subgraph "Task Processing"
        TaskResult["TaskResult"]
        process_task["process_task()"]
        main["main()"]
    end
    
    subgraph "Agent Integration"
        ReActDataScienceAgent["ReActDataScienceAgent"]
        executor_internal["executor='internal'"]
    end
    
    subgraph "Data Sources"
        adyen_dataset["adyen/DABstep dataset"]
        downloaded_data["/app/downloaded_data/"]
        payments_csv["payments.csv"]
        manual_md["manual.md"]
        fees_json["fees.json"]
    end
    
    subgraph "Output Generation"
        jsonl_submission["dabstep_submission.jsonl"]
        write_jsonl["write_jsonl()"]
        results_dir["eval/results/"]
    end
    
    subgraph "Concurrency Control"
        ThreadPoolExecutor["ThreadPoolExecutor"]
        max_workers["max_workers=10"]
    end
    
    main --> ThreadPoolExecutor
    ThreadPoolExecutor --> process_task
    process_task --> TaskResult
    process_task --> ReActDataScienceAgent
    ReActDataScienceAgent --> executor_internal
    
    adyen_dataset --> main
    downloaded_data --> process_task
    payments_csv --> downloaded_data
    manual_md --> downloaded_data
    fees_json --> downloaded_data
    
    TaskResult --> write_jsonl
    write_jsonl --> jsonl_submission
    jsonl_submission --> results_dir
```

Sources: [eval/dabstep.py:1-254](), [eval/results/dabstep_submission.jsonl:1-150]()

### Task Processing Pipeline

```mermaid
graph TD
    subgraph "Dataset Loading"
        load_dataset["load_dataset('adyen/DABstep', 'tasks')"]
        which_split["dataset[which_split]"]
        filter_hard["filter(level != 'hard')"]
    end
    
    subgraph "Task Execution"
        concurrent_futures["concurrent.futures.ThreadPoolExecutor"]
        process_task_func["process_task(task, submit, data_dir)"]
        ReActDataScienceAgent_run["agent.run(PROMPT)"]
    end
    
    subgraph "Result Processing"
        TaskResult_creation["TaskResult(tid, question, answer, llm_answer, is_correct)"]
        exception_handling["Exception handling -> 'Error: Task failed with exception'"]
        accuracy_calculation["correct_count / number_of_examples"]
    end
    
    subgraph "Output Generation"
        submission_format["{task_id, agent_answer, reasoning_trace}"]
        write_jsonl_func["write_jsonl(results_to_submit, filepath)"]
        results_jsonl["eval/results/dabstep_submission.jsonl"]
    end
    
    load_dataset --> which_split
    which_split --> filter_hard
    filter_hard --> concurrent_futures
    
    concurrent_futures --> process_task_func
    process_task_func --> ReActDataScienceAgent_run
    ReActDataScienceAgent_run --> TaskResult_creation
    ReActDataScienceAgent_run --> exception_handling
    
    TaskResult_creation --> accuracy_calculation
    TaskResult_creation --> submission_format
    submission_format --> write_jsonl_func
    write_jsonl_func --> results_jsonl
```

Sources: [eval/dabstep.py:152-221](), [eval/dabstep.py:21-139]()

## Data Sources and Setup

DABstep operates on pre-configured financial datasets that are automatically provisioned during Docker container setup.

### Available Data Files

| File Path | Content Type | Description |
|-----------|--------------|-------------|
| `/app/downloaded_data/data/context/payments.csv` | Transaction Data | Core payment transaction records |
| `/app/downloaded_data/data/context/manual.md` | Domain Manual | Financial terminology and definitions |
| `/app/downloaded_data/data/context/fees.json` | Fee Structure | Fee calculation rules and rates |
| `/app/downloaded_data/data/context/merchant_data.json` | Merchant Info | Merchant categorization and metadata |
| `/app/downloaded_data/data/context/acquirer_countries.csv` | Geographic Data | Country-specific acquirer information |
| `/app/downloaded_data/data/context/merchant_category_codes.csv` | MCC Data | Merchant category code mappings |

The evaluation system emphasizes absolute file path usage to ensure reliable data access across different execution environments.

Sources: [eval/dabstep.py:28-37](), [eval/README.md:36-38]()

### Automatic Data Provisioning

Unlike Kaggle evaluations that require manual data setup, DABstep data is automatically downloaded during Docker build process. This ensures consistent data availability and eliminates setup friction for evaluation runs.

Sources: [eval/README.md:11](), [eval/README.md:36]()

## Task Processing Implementation

### TaskResult Data Structure

The `TaskResult` dataclass encapsulates all evaluation metadata for individual tasks:

```python
@dataclass(frozen=True)
class TaskResult:
    tid: str                    # Task identifier
    question: str              # Original question text
    answer: str | None = None  # Ground truth answer (when not submitting)
    llm_answer: str | None = None  # Agent's response
    is_correct: bool | None = None  # Accuracy flag
    reasoning_trace: str | None = None  # Agent's reasoning process
```

Sources: [eval/dabstep.py:11-18]()

### Concurrent Task Execution

The system uses `ThreadPoolExecutor` with 10 workers to process multiple tasks simultaneously:

```python
with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
    future_to_task = {
        executor.submit(process_task, task, submit, data_dir): task
        for task in dataset
    }
```

This approach balances throughput with resource constraints, particularly important when working with the internal Docker executor.

Sources: [eval/dabstep.py:177-181]()

## Domain-Specific Prompting Strategy

### Manual-First Approach

The DABstep prompting strategy emphasizes thorough manual reading as a critical first step:

```text
1) CRITICAL FIRST STEP: You MUST thoroughly read and internalize the manual.md file COMPLETELY before proceeding.
   - The manual contains domain-specific definitions that are ESSENTIAL for correct interpretation
   - Terms like "fees", "transactions", and other concepts have specialized meanings in this context
   - Misunderstanding these definitions will GUARANTEE incorrect answers
```

This approach ensures the agent understands financial domain terminology before attempting analysis.

Sources: [eval/dabstep.py:42-47]()

### Multi-Step Reasoning Requirements

The prompts explicitly break down complex reasoning into structured steps:

| Step | Focus | Requirements |
|------|-------|--------------|
| Manual Reading | Domain Understanding | Complete internalization of financial terminology |
| Question Mapping | Terminology Alignment | Map questions to exact manual definitions |
| Multi-Step Breakdown | Logical Decomposition | Filter → Calculate → Aggregate → Compare |
| Data Validation | Quality Assurance | Check for missing values, duplicates, inconsistencies |
| Verification | Answer Validation | Re-read manual, double-check calculations |

Sources: [eval/dabstep.py:54-88]()

### Error Handling and Precision

The system emphasizes precise numerical answers and explicit error reporting:

```text
- Be precise with numerical answers (include appropriate decimal places, units, etc.)
- If data is missing or incomplete, state this clearly rather than guessing
- If you encounter any errors accessing files or processing data, clearly state what went wrong rather than providing a guess.
```

Sources: [eval/dabstep.py:97-109]()

## Configuration Options

### Command Line Interface

The evaluation supports multiple execution modes through command-line arguments:

| Argument | Type | Purpose | Default |
|----------|------|---------|---------|
| `--test-first-only` | flag | Process only first 3 tasks | False |
| `--submit` | flag | Generate submission file | False |
| `--which-split` | string | Dataset split selection | "dev" |
| `--skip-hard` | flag | Skip difficult questions | False |
| `--data-dir` | string | Custom data directory | None |

Sources: [eval/dabstep.py:224-244]()

### Split and Difficulty Filtering

The system supports filtering by difficulty level and dataset splits:

```python
if skip_hard:
    dataset = dataset.filter(lambda example: example.get("level") != "hard")

if test_first_only:
    dataset = dataset.select([0, 1, 2])
```

This allows for targeted evaluation on specific question types or reduced test sets for development.

Sources: [eval/dabstep.py:169-173]()

## Results and Submission Format

### Output Structure

DABstep results are stored in JSONL format with the following schema:

```json
{
    "task_id": "1480",
    "agent_answer": "156, 159, 298, 424, 522, 528, 703, 742",
    "reasoning_trace": "Not available"
}
```

Each line represents one task result with the agent's answer and optional reasoning trace.

Sources: [eval/results/dabstep_submission.jsonl:1-2]()

### Submission Generation

When `--submit` flag is used, the system generates properly formatted submission files:

```python
results_to_submit = [
    {
        "task_id": result.tid,
        "agent_answer": str(result.llm_answer),
        "reasoning_trace": str(result.reasoning_trace),
    }
    for result in results
]
```

Submission files are written to `eval/results/dabstep_submission.jsonl` for leaderboard submission.

Sources: [eval/dabstep.py:193-200](), [eval/dabstep.py:212-215]()

### Accuracy Reporting

The system calculates and reports accuracy metrics for non-submission runs:

```python
correct_count = sum(r.is_correct for r in results if r.is_correct is not None)
print(f"Results: {correct_count}/{number_of_examples} correct answers ({correct_count / number_of_examples * 100:.2f}%)")
```

This provides immediate feedback on agent performance during development and testing.

Sources: [eval/dabstep.py:217-220]()

---

# Page: Kaggle Competition Evaluation

# Kaggle Competition Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/README.md](eval/README.md)
- [eval/kaggle.py](eval/kaggle.py)
- [eval/kaggle_data/jigsaw/download_jigsaw_data.sh](eval/kaggle_data/jigsaw/download_jigsaw_data.sh)

</details>



## Purpose and Scope

The Kaggle Competition Evaluation framework tests the ReActDataScienceAgent's ability to solve real machine learning competitions end-to-end. This system evaluates the agent's capability to understand competition requirements, analyze datasets, build predictive models, and generate properly formatted submissions for Kaggle competitions.

This document covers the competition evaluation infrastructure, data setup processes, and execution workflows. For financial domain evaluation, see [DABstep Evaluation](#6.1). For the core agent implementation, see [ReAct Data Science Agent](#3.1).

## System Overview

The Kaggle evaluation system follows a manual setup approach that mirrors real-world data science workflows where practitioners must acquire and prepare their own datasets.

### Kaggle Evaluation Architecture

```mermaid
graph TD
    User["User"] --> Setup["Manual Data Setup"]
    Setup --> KaggleAPI["kaggle CLI"]
    KaggleAPI --> Download["Download Competition Data"]
    Download --> Extract["Extract & Organize Files"]
    Extract --> Ready["Data Ready"]
    
    Ready --> Execute["python kaggle.py"]
    Execute --> Agent["ReActDataScienceAgent"]
    Agent --> Prompt["Competition Prompt Template"]
    
    subgraph "Agent Execution Loop"
        Prompt --> Understand["Understand Task"]
        Understand --> Analyze["Analyze Data Files"]
        Analyze --> Build["Build Solution"]
        Build --> Submit["Generate submission.csv"]
    end
    
    subgraph "Competition Data Structure"
        DataDir["/app/{competition}/"]
        TrainCSV["train.csv"]
        TestCSV["test.csv"]
        SampleSub["sample_submission.csv"]
        
        DataDir --> TrainCSV
        DataDir --> TestCSV
        DataDir --> SampleSub
    end
    
    Submit --> DataDir
    Ready --> DataDir
```

Sources: [eval/README.md:41-94](), [eval/kaggle.py:1-62]()

## Competition Support Structure

The system uses a mapping-based architecture to support multiple Kaggle competitions through a unified interface.

### COMPETITIONS Mapping

```mermaid
graph LR
    subgraph "Competition Configuration"
        CompMap["COMPETITIONS Dict"]
        Spooky["'spooky': 'spooky'"]
        Jigsaw["'jigsaw': 'jigsaw'"]
        
        CompMap --> Spooky
        CompMap --> Jigsaw
    end
    
    subgraph "Data Directory Resolution"
        DataPath["/app/{competition_dir}"]
        SpookyPath["/app/spooky"]
        JigsawPath["/app/jigsaw"]
        
        Spooky --> SpookyPath
        Jigsaw --> JigsawPath
    end
    
    subgraph "Evaluation Execution"
        KagglePy["kaggle.py --competition"]
        SpookyExec["--competition spooky"]
        JigsawExec["--competition jigsaw"]
        
        KagglePy --> SpookyExec
        KagglePy --> JigsawExec
    end
    
    SpookyExec --> SpookyPath
    JigsawExec --> JigsawPath
```

Sources: [eval/kaggle.py:5-9](), [eval/kaggle.py:24-26]()

## Data Setup Process

Unlike DABstep evaluation which uses automatic Docker-based data provisioning, Kaggle evaluation requires manual data acquisition to simulate realistic competition workflows.

### Manual Setup Workflow

| Step | Component | Description |
|------|-----------|-------------|
| 1 | Kaggle API Setup | Configure `~/.kaggle/kaggle.json` credentials |
| 2 | Download Scripts | Execute competition-specific download scripts |
| 3 | Data Extraction | Unzip and organize competition files |
| 4 | Verification | Confirm required files are present |

### Jigsaw Competition Setup Example

```mermaid
graph TD
    Start["Setup Jigsaw Competition"] --> Creds["Place kaggle.json in ~/.kaggle/"]
    Creds --> Script["cd eval/kaggle_data/jigsaw"]
    Script --> Execute["./download_jigsaw_data.sh"]
    
    subgraph "Download Script Actions"
        Execute --> KaggleDownload["kaggle competitions download -c jigsaw-toxic-comment-classification-challenge"]
        KaggleDownload --> Extract["unzip -o *.zip"]
        Extract --> Cleanup["rm -f *.zip"]
        Cleanup --> Verify["Verify train.csv, test.csv exist"]
    end
    
    Verify --> Success["Data Ready for Evaluation"]
    Verify --> Error["Exit with Error"]
```

Sources: [eval/README.md:53-72](), [eval/kaggle_data/jigsaw/download_jigsaw_data.sh:1-79]()

## Evaluation Execution Flow

The evaluation process uses the `ReActDataScienceAgent` with a dynamically generated prompt template that adapts to different competition types.

### Execution Components

```mermaid
graph TD
    CLI["python kaggle.py --competition {name}"] --> ArgParse["argparse.ArgumentParser"]
    ArgParse --> CompKey["competition_key = args.competition.lower()"]
    CompKey --> DataDir["data_dir = f'/app/{COMPETITIONS[competition_key]}'"]
    
    DataDir --> PromptGen["Generate Dynamic PROMPT"]
    PromptGen --> Agent["ReActDataScienceAgent(executor='internal')"]
    Agent --> Run["agent.run(PROMPT)"]
    
    subgraph "Prompt Template Structure"
        PromptGen --> Task["TASK: Solve Kaggle competition"]
        Task --> DataLocation["Dataset in {data_dir} folder"]
        DataLocation --> Instructions["4-step process instructions"]
        Instructions --> Submission["Create {data_dir}/submission.csv"]
    end
    
    Run --> Result["Print execution result"]
    Result --> Check["Check for submission.csv file"]
```

Sources: [eval/kaggle.py:12-58]()

### Prompt Template Structure

The system generates competition-agnostic prompts that work across different ML problem types:

| Prompt Section | Purpose | Dynamic Element |
|---------------|---------|-----------------|
| Task Definition | Explain competition solving objective | Competition-specific data directory |
| Data Location | Specify dataset location | `{data_dir}` path injection |
| Analysis Steps | 4-step problem-solving process | Generic ML workflow |
| Submission Format | Output file requirements | Competition-specific submission path |

Sources: [eval/kaggle.py:28-46]()

## File Organization and Paths

The evaluation system uses a structured directory layout that separates competition data from evaluation scripts.

### Directory Structure

```mermaid
graph TD
    subgraph "Repository Structure"
        EvalDir["eval/"]
        KagglePy["kaggle.py"]
        KaggleData["kaggle_data/"]
        
        EvalDir --> KagglePy
        EvalDir --> KaggleData
    end
    
    subgraph "Competition Data Directories"
        KaggleData --> JigsawDir["jigsaw/"]
        KaggleData --> SpookyDir["spooky/"]
        
        JigsawDir --> JigsawScript["download_jigsaw_data.sh"]
        JigsawDir --> JigsawFiles["train.csv, test.csv, sample_submission.csv"]
        
        SpookyDir --> SpookyScript["download_spooky_data.sh"]
        SpookyDir --> SpookyFiles["train.csv, test.csv, sample_submission.csv"]
    end
    
    subgraph "Docker Container Paths"
        AppDir["/app/"]
        JigsawMount["/app/jigsaw/"]
        SpookyMount["/app/spooky/"]
        
        AppDir --> JigsawMount
        AppDir --> SpookyMount
        
        JigsawMount --> TargetJigsaw["→ Jigsaw competition files"]
        SpookyMount --> TargetSpooky["→ Spooky competition files"]
    end
```

Sources: [eval/README.md:64-82](), [eval/kaggle.py:26]()

## Extending to New Competitions

Adding support for new Kaggle competitions requires updates to both the competition mapping and data setup infrastructure.

### Extension Requirements

| Component | Required Changes |
|-----------|-----------------|
| Competition Mapping | Add entry to `COMPETITIONS` dict in `kaggle.py` |
| Data Directory | Create `eval/kaggle_data/{competition}/` directory |
| Download Script | Implement `download_{competition}_data.sh` script |
| Docker Mount | Ensure `/app/{competition}/` path is accessible |

### Competition Addition Workflow

```mermaid
graph LR
    NewComp["New Competition Request"] --> Mapping["Update COMPETITIONS dict"]
    Mapping --> Directory["Create kaggle_data/{name}/"]
    Directory --> Script["Write download_{name}_data.sh"]
    Script --> Test["Test data download & extraction"]
    Test --> Verify["Verify agent can access /app/{name}/"]
    Verify --> Ready["Competition Ready for Evaluation"]
```

Sources: [eval/kaggle.py:5-9](), [eval/README.md:84-87]()

The Kaggle Competition Evaluation framework provides a flexible foundation for testing the ReActDataScienceAgent's end-to-end machine learning capabilities across diverse competition domains while maintaining consistency in evaluation methodology.

---

# Page: Examples and Use Cases

# Examples and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/base/auto-mpg.csv](examples/base/auto-mpg.csv)
- [examples/solubility_prediction/README.md](examples/solubility_prediction/README.md)

</details>



This document demonstrates practical applications of the Open Data Scientist system through real-world examples and common usage patterns. It showcases how the `ReActDataScienceAgent` handles various data science tasks across different domains using both TCI and Internal execution modes.

For detailed technical documentation of the core agent implementation, see [ReAct Data Science Agent](#3.1). For command-line usage patterns, see [Command Line Interface](#4.1).

## Purpose and Scope

This page covers concrete examples of the Open Data Scientist system in action, including:
- Complete end-to-end data science workflows
- Domain-specific applications (molecular chemistry, automotive analysis)
- Usage patterns for different execution environments
- Integration examples with external datasets

## Available Examples

The system includes several pre-configured examples demonstrating different capabilities and domains:

| Example | Domain | Dataset | Key Features |
|---------|--------|---------|--------------|
| Molecular Solubility Prediction | Computational Chemistry | ESOL.csv (1144 compounds) | SMILES parsing, molecular descriptors, regression modeling |
| Automotive Analysis | Transportation | auto-mpg.csv (398 records) | Multi-feature regression, categorical analysis, performance metrics |

### Example Execution Pattern

```mermaid
graph TD
    UserInput["User: 'Analyze molecular solubility data'"] --> CLICommand["open-data-scientist --executor tci --write-report"]
    CLICommand --> AgentInit["ReActDataScienceAgent.__init__()"]
    AgentInit --> DataUpload["Upload examples/solubility_prediction/ESOL.csv"]
    DataUpload --> ReActLoop["ReAct reasoning loop"]
    
    subgraph "ReAct Execution Cycle"
        ReActLoop --> LLMThought["LLM generates thought + action"]
        LLMThought --> CodeExtraction["extract_code_from_response()"]
        CodeExtraction --> ExecutorCall["executor.execute_code()"]
        ExecutorCall --> ResultCapture["Capture execution results"]
        ResultCapture --> HistoryUpdate["Update conversation history"]
        HistoryUpdate --> ReActLoop
    end
    
    ReActLoop --> ReportGeneration["--write-report flag triggers report"]
    ReportGeneration --> FinalOutput["Generated analysis report"]
    
    style AgentInit fill:#e1f5fe
    style ExecutorCall fill:#fff3e0
    style ReportGeneration fill:#f3e5f5
```

Sources: [examples/solubility_prediction/README.md:11-21](), [open_data_scientist/cli.py](), [open_data_scientist/codeagent.py]()

## Molecular Solubility Prediction Workflow

The molecular solubility example demonstrates advanced computational chemistry analysis using the ESOL dataset.

### Data Processing Pipeline

```mermaid
graph LR
    ESolCSV["examples/solubility_prediction/ESOL.csv"] --> DataLoad["pandas.read_csv()"]
    DataLoad --> SMILESParsing["SMILES string analysis"]
    SMILESParsing --> MolecularDescriptors["Calculate molecular descriptors"]
    MolecularDescriptors --> FeatureEngineering["Feature engineering"]
    FeatureEngineering --> ModelTraining["scikit-learn regression"]
    ModelTraining --> Evaluation["Cross-validation metrics"]
    Evaluation --> Visualization["matplotlib/seaborn plots"]
    
    subgraph "Agent Execution Context"
        TCI["TCI Cloud Executor"] --> PythonRuntime["Python 3.12 Runtime"]
        Internal["Internal Docker Executor"] --> DockerContainer["Container :8123"]
    end
    
    DataLoad --> TCI
    DataLoad --> Internal
```

Sources: [examples/solubility_prediction/README.md:5-10](), [examples/solubility_prediction/README.md:23-26]()

### Chemical Data Analysis Pattern

The solubility prediction example follows this typical computational chemistry workflow:

1. **Data Ingestion**: Load ESOL.csv containing 1144 chemical compounds with SMILES strings
2. **Molecular Representation**: Parse SMILES notation for chemical structure analysis  
3. **Descriptor Calculation**: Generate molecular descriptors (molecular weight, LogP, etc.)
4. **Predictive Modeling**: Train regression models for solubility prediction
5. **Validation**: Cross-validation and performance metrics calculation
6. **Visualization**: Generate plots for model interpretation

### Code Entity Mapping

```mermaid
graph TB
    subgraph "Natural Language Domain"
        UserTask["Predict molecular solubility from SMILES"]
        ChemData["Chemical compound dataset"]
        MLModel["Machine learning regression"]
    end
    
    subgraph "Code Entity Space"
        ESolFile["examples/solubility_prediction/ESOL.csv"]
        AgentClass["ReActDataScienceAgent"]
        ExecutorFactory["get_executor_from_type()"]
        TCIExecutor["TCIExecutor.execute_code()"]
        InternalExecutor["InternalExecutor.execute_code()"]
        StringUtils["extract_code_from_response()"]
        ReportFlag["--write-report CLI flag"]
    end
    
    UserTask --> AgentClass
    ChemData --> ESolFile
    MLModel --> TCIExecutor
    MLModel --> InternalExecutor
    
    AgentClass --> ExecutorFactory
    ExecutorFactory --> TCIExecutor
    ExecutorFactory --> InternalExecutor
    AgentClass --> StringUtils
    UserTask --> ReportFlag
```

Sources: [examples/solubility_prediction/README.md:1-26](), [open_data_scientist/utils/executors.py](), [open_data_scientist/utils/strings.py]()

## Automotive Data Analysis Pattern

The auto-mpg example demonstrates traditional regression analysis with mixed data types and missing value handling.

### Dataset Characteristics

The `examples/base/auto-mpg.csv` dataset contains:
- **398 automotive records** from 1970-1982
- **9 features**: mpg, cylinders, displacement, horsepower, weight, acceleration, model_year, origin, car_name
- **Missing values**: Some horsepower entries marked as "?"
- **Mixed data types**: Numeric and categorical variables

### Analysis Workflow

```mermaid
graph TD
    AutoMPGFile["examples/base/auto-mpg.csv"] --> LoadData["pd.read_csv()"]
    LoadData --> DataInspection["df.info(), df.describe()"]
    DataInspection --> MissingValues["Handle missing values (?)"]
    MissingValues --> FeatureAnalysis["Correlation analysis"]
    FeatureAnalysis --> Visualization["Scatter plots, histograms"]
    Visualization --> ModelBuilding["Linear/polynomial regression"]
    ModelBuilding --> Validation["Train/test split, metrics"]
    
    subgraph "ReAct Agent Execution"
        ReActAgent["ReActDataScienceAgent"] --> ThoughtAction["Generate analysis code"]
        ThoughtAction --> Execute["executor.execute_code()"]
        Execute --> Observe["Parse execution results"]
        Observe --> ReActAgent
    end
    
    LoadData --> ReActAgent
```

Sources: [examples/base/auto-mpg.csv:1-400]()

## Common Usage Patterns

### CLI Execution Pattern

```bash
# TCI Cloud execution with report
export TOGETHER_API_KEY="your-api-key-here"
open-data-scientist --executor tci --write-report

# Internal Docker execution
open-data-scientist --executor internal --write-report
```

### Python API Pattern

```python
from open_data_scientist import ReActDataScienceAgent

agent = ReActDataScienceAgent(executor_type="tci")
result = agent.run("Analyze the uploaded dataset for predictive patterns")
```

### Execution Environment Selection

```mermaid
graph TD
    UserChoice{"Execution Environment?"}
    UserChoice -->|"--executor tci"| TCIPath["TCI Cloud Execution"]
    UserChoice -->|"--executor internal"| InternalPath["Internal Docker Execution"]
    
    subgraph "TCI Configuration"
        TCIPath --> APIKey["TOGETHER_API_KEY required"]
        APIKey --> CloudSession["Remote session management"]
        CloudSession --> CloudCompute["Scalable cloud resources"]
    end
    
    subgraph "Internal Configuration"
        InternalPath --> DockerHealth["Check localhost:8123/health"]
        DockerHealth --> LocalContainer["Docker interpreter service"]
        LocalContainer --> IsolatedExecution["Sandboxed Python environment"]
    end
    
    CloudCompute --> Results["Analysis results"]
    IsolatedExecution --> Results
    Results --> ReportGeneration{"--write-report flag?"}
    ReportGeneration -->|Yes| WriteReport["Generate analysis report"]
    ReportGeneration -->|No| DisplayResults["Display to console"]
```

Sources: [examples/solubility_prediction/README.md:13-19](), [open_data_scientist/cli.py](), [open_data_scientist/utils/executors.py]()

## Domain-Specific Application Patterns

### Computational Chemistry Applications
- **Molecular descriptor calculation** from SMILES notation
- **QSAR modeling** for property prediction
- **Chemical space visualization** and clustering
- **Structure-activity relationship analysis**

### Traditional Data Science Applications  
- **Regression analysis** with mixed data types
- **Time series analysis** (model year trends)
- **Categorical data encoding** and analysis
- **Missing value imputation** strategies

### Machine Learning Workflow Patterns
- **Automated EDA** (Exploratory Data Analysis)
- **Feature engineering** and selection
- **Model comparison** and hyperparameter tuning
- **Cross-validation** and performance metrics
- **Visualization** and interpretation

Sources: [examples/solubility_prediction/README.md:3-10](), [examples/base/auto-mpg.csv:1-10]()

## Integration with External Data Sources

The system supports various data ingestion patterns:

| Data Source | Format | Integration Method |
|-------------|--------|--------------------|
| Local files | CSV, JSON, Excel | Direct file upload via CLI or API |
| Kaggle datasets | Various | Pre-provisioned in Docker container |
| Chemical databases | SMILES, SDF | Parse through RDKit or similar libraries |
| Financial data | CSV, JSON | DABstep evaluation framework integration |

### File Upload Workflow

```mermaid
graph LR
    LocalFile["Local data file"] --> CLIUpload["CLI file selection"]
    CLIUpload --> ExecutorUpload["executor.upload_file()"]
    ExecutorUpload --> ProcessingEnv["Processing environment"]
    
    subgraph "Processing Environment"
        ProcessingEnv --> TCICloud["TCI: Cloud storage"]
        ProcessingEnv --> DockerVolume["Internal: /app/custom_data/"]
    end
    
    TCICloud --> Analysis["ReAct analysis loop"]
    DockerVolume --> Analysis
    Analysis --> Results["Generated insights"]
```

Sources: [open_data_scientist/utils/executors.py](), [examples/solubility_prediction/README.md:21]()

---

# Page: Molecular Solubility Prediction

# Molecular Solubility Prediction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/solubility_prediction/README.md](examples/solubility_prediction/README.md)
- [examples/solubility_prediction/build_an_ml_model_to_predict_molecular_solubility_.md](examples/solubility_prediction/build_an_ml_model_to_predict_molecular_solubility_.md)
- [examples/solubility_prediction/screenshots/report_result.png](examples/solubility_prediction/screenshots/report_result.png)

</details>



## Purpose and Scope

This document covers the molecular solubility prediction example, which demonstrates the Open Data Scientist's capabilities in computational chemistry and machine learning model development. This example showcases how the ReAct agent handles domain-specific data science tasks involving molecular property prediction from chemical structure data.

For information about the core agent architecture that powers this example, see [Core Architecture](#3). For details about other evaluation frameworks, see [Evaluation Framework](#6).

## Dataset Overview

The example uses the ESOL dataset containing 1,144 chemical compounds with their SMILES string representations and measured solubility values. The dataset originates from Delaney (2004) and was extracted from the envGNN repository by Zhu et al. (2023).

| Property | Details |
|----------|---------|
| **Size** | 1,144 compounds |
| **Target Variable** | log(solubility:mol/L) |
| **Input Format** | SMILES strings |
| **Source File** | `ESOL.csv` |
| **Range** | -11.6 to 1.58 log mol/L |

Sources: [examples/solubility_prediction/README.md:5-10](), [examples/solubility_prediction/build_an_ml_model_to_predict_molecular_solubility_.md:13-18]()

## Running the Example

The molecular solubility prediction example is executed through the CLI with specific configuration for cloud execution and report generation.

### Basic Execution

```bash
# Set API credentials
export TOGETHER_API_KEY="your-api-key-here"

# Run the analysis with TCI executor and report generation
open-data-scientist --executor tci --write-report
```

The `--executor tci` flag directs execution to the Together Code Interpreter cloud environment, while `--write-report` enables automatic generation of a comprehensive analysis report upon completion.

### Data Upload Process

During CLI execution, the user must upload the `ESOL.csv` file when prompted. The agent handles file processing automatically once uploaded to the execution environment.

Sources: [examples/solubility_prediction/README.md:11-21]()

## Agent Workflow for Molecular Property Prediction

The following diagram illustrates how the ReAct Data Science Agent processes molecular solubility prediction tasks:

### Molecular Property Prediction Workflow

```mermaid
graph TD
    UserInput["User Task: Predict Molecular Solubility"] --> FileUpload["Upload ESOL.csv Dataset"]
    FileUpload --> DataExploration["Agent: Explore Dataset Structure"]
    
    subgraph "ReAct Reasoning Loop"
        DataExploration --> EDA["Thought: Need exploratory data analysis"]
        EDA --> LoadData["Action: Load and examine ESOL.csv"]
        LoadData --> DataSummary["Observation: 1144 compounds, SMILES + solubility"]
        
        DataSummary --> FeatureEngineering["Thought: Need molecular descriptors"]
        FeatureEngineering --> ComputeDescriptors["Action: Generate RDKit descriptors from SMILES"]
        ComputeDescriptors --> DescriptorMatrix["Observation: 217 molecular features computed"]
        
        DescriptorMatrix --> FeatureSelection["Thought: Need feature selection"]
        FeatureSelection --> SelectFeatures["Action: Correlation analysis + feature filtering"]
        SelectFeatures --> TopFeatures["Observation: 50 most relevant features selected"]
        
        TopFeatures --> ModelTraining["Thought: Need ML model comparison"]
        ModelTraining --> TrainModels["Action: Train RandomForest, GradientBoosting, SVR"]
        TrainModels --> ModelResults["Observation: GradientBoosting best (R²=0.917)"]
    end
    
    ModelResults --> ReportGeneration["Generate Analysis Report"]
    ReportGeneration --> FinalOutput["build_an_ml_model_to_predict_molecular_solubility_.md"]
    
    style DataExploration fill:#f9f9f9
    style FeatureEngineering fill:#f9f9f9
    style FeatureSelection fill:#f9f9f9
    style ModelTraining fill:#f9f9f9
```

Sources: [examples/solubility_prediction/build_an_ml_model_to_predict_molecular_solubility_.md:41-61]()

## Data Processing Pipeline

The agent follows a systematic approach to transform raw molecular data into predictive models:

### Molecular Feature Engineering Pipeline

```mermaid
graph LR
    subgraph "Input Data"
        SMILES["SMILES Strings"] 
        Solubility["Target: log(mol/L)"]
    end
    
    subgraph "RDKit Processing"
        MolObjects["Mol Objects"]
        Descriptors["217 Molecular Descriptors"]
        FingerprintCalc["Morgan Fingerprints"]
    end
    
    subgraph "Feature Processing"
        CorrelationAnalysis["Correlation Analysis"]
        FeatureFiltering["Remove Constant/Correlated"]
        TopFeatures["50 Selected Features"]
    end
    
    subgraph "ML Pipeline"
        TrainTestSplit["80-20 Split"]
        ModelTraining["RandomForest, GradientBoosting, SVR"]
        CrossValidation["Model Evaluation"]
    end
    
    subgraph "Key Descriptors"
        MolLogP["MolLogP"]
        PEOE_VSA6["PEOE_VSA6"] 
        MolWt["Molecular Weight"]
        BCUT["BCUT Descriptors"]
    end
    
    SMILES --> MolObjects
    MolObjects --> Descriptors
    MolObjects --> FingerprintCalc
    
    Descriptors --> CorrelationAnalysis
    CorrelationAnalysis --> FeatureFiltering
    FeatureFiltering --> TopFeatures
    
    TopFeatures --> TrainTestSplit
    Solubility --> TrainTestSplit
    TrainTestSplit --> ModelTraining
    ModelTraining --> CrossValidation
    
    TopFeatures --> MolLogP
    TopFeatures --> PEOE_VSA6
    TopFeatures --> MolWt
    TopFeatures --> BCUT
```

Sources: [examples/solubility_prediction/build_an_ml_model_to_predict_molecular_solubility_.md:44-49](), [examples/solubility_prediction/build_an_ml_model_to_predict_molecular_solubility_.md:34-40]()

## Report Generation and Results

The agent automatically generates a comprehensive analysis report when the `--write-report` flag is used. The report includes executive summary, methodology, results, and conclusions.

### Performance Results

The agent evaluated three regression models and achieved the following performance metrics:

| Model | R² Score | MAE | RMSE |
|-------|----------|-----|------|
| **Gradient Boosting** | 0.917 | 0.452 | 0.600 |
| Random Forest | 0.910 | 0.460 | 0.627 |
| Support Vector Regression | 0.816 | 0.562 | 0.894 |

### Generated Artifacts

The agent produces several outputs during execution:

- **Analysis Report**: `build_an_ml_model_to_predict_molecular_solubility_.md`
- **Visualization Plots**: Distribution plots and model comparison charts
- **Feature Importance**: Ranking of molecular descriptors by predictive power
- **Model Performance Metrics**: Comprehensive evaluation statistics

Sources: [examples/solubility_prediction/build_an_ml_model_to_predict_molecular_solubility_.md:64-73](), [examples/solubility_prediction/build_an_ml_model_to_predict_molecular_solubility_.md:1-7]()

## Integration with Core System

This example demonstrates several key system capabilities:

### File Management Integration

The example showcases the system's file upload and processing capabilities through the TCI executor. The `ESOL.csv` dataset is uploaded during CLI interaction and becomes available to the agent's execution environment.

### ReAct Framework Application

The molecular solubility task requires multi-step reasoning typical of the ReAct framework:
1. **Thought**: Understanding the chemical data structure
2. **Action**: Computing molecular descriptors from SMILES
3. **Observation**: Analyzing descriptor distributions and correlations
4. **Iteration**: Refining feature selection and model approaches

### Domain Expertise Demonstration

The agent successfully navigates domain-specific concepts including:
- SMILES string parsing with RDKit
- Molecular descriptor computation
- Chemical feature interpretation
- Drug discovery-relevant evaluation metrics

Sources: [examples/solubility_prediction/README.md:1-26](), [examples/solubility_prediction/build_an_ml_model_to_predict_molecular_solubility_.md:80-95]()

---

# Page: Utilities and Internals

# Utilities and Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [interpreter/README.md](interpreter/README.md)
- [open_data_scientist/utils/executors.py](open_data_scientist/utils/executors.py)
- [open_data_scientist/utils/strings.py](open_data_scientist/utils/strings.py)

</details>



This document covers the internal utility functions, data structures, and processing components that support the core ReAct agent functionality. These utilities handle prompt templating, execution result processing, file management, and the abstraction layer between different execution backends.

For information about the core agent logic and reasoning loop, see [ReAct Data Science Agent](#3.1). For details about execution environments and their APIs, see [Execution Environments](#3.2).

## Prompt Template System

The system uses structured prompt templates to guide the language model's behavior and ensure consistent output formatting. The templates are defined in a centralized dictionary and used throughout the agent's reasoning process.

### Template Architecture

```mermaid
graph TD
    PROMPT_TEMPLATE["PROMPT_TEMPLATE dict"] --> DATA_SCIENCE_AGENT["DATA_SCIENCE_AGENT template"]
    PROMPT_TEMPLATE --> REPORT_WRITER["REPORT_WRITER template"]
    
    DATA_SCIENCE_AGENT --> ReActFormat["ReAct Format Rules"]
    DATA_SCIENCE_AGENT --> SafetyGuidelines["Safety Guidelines"]
    DATA_SCIENCE_AGENT --> CodeExamples["Code Examples"]
    
    REPORT_WRITER --> ReportStructure["Report Structure"]
    REPORT_WRITER --> MarkdownFormat["Markdown Formatting"]
    
    ReActDataScienceAgent["ReActDataScienceAgent class"] --> DATA_SCIENCE_AGENT
    ReportGeneration["Report Generation"] --> REPORT_WRITER
```

Sources: [open_data_scientist/utils/strings.py:15-131]()

The `PROMPT_TEMPLATE` dictionary contains two main templates:

- **DATA_SCIENCE_AGENT**: Defines the ReAct framework format with strict rules for single-action execution, safety guidelines, and example code patterns
- **REPORT_WRITER**: Structures the format for generating comprehensive analysis reports from execution traces

## Execution Result Processing Pipeline

The system processes execution results through a structured pipeline that extracts, categorizes, and formats different types of outputs from code execution.

### Result Processing Flow

```mermaid
graph TD
    ExecutionResult["execution_result dict"] --> _parse_execution_result["_parse_execution_result()"]
    
    _parse_execution_result --> ParsedExecutionResult["ParsedExecutionResult dataclass"]
    
    ParsedExecutionResult --> status["status: str"]
    ParsedExecutionResult --> stdout_outputs["stdout_outputs: list[str]"]
    ParsedExecutionResult --> display_outputs["display_outputs: list[str]"]
    ParsedExecutionResult --> image_data["image_data: list[str]"]
    ParsedExecutionResult --> other_outputs["other_outputs: list[str]"]
    ParsedExecutionResult --> errors["errors: list[str]"]
    
    ParsedExecutionResult --> get_execution_summary["get_execution_summary()"]
    ParsedExecutionResult --> print_rich_execution_result["print_rich_execution_result()"]
    
    get_execution_summary --> ModelHistory["Model Conversation History"]
    print_rich_execution_result --> UserDisplay["User Display Output"]
    
    image_data --> save_image_to_disk["save_image_to_disk()"]
    save_image_to_disk --> DiskFiles["Saved PNG Files"]
```

Sources: [open_data_scientist/utils/strings.py:133-156](), [open_data_scientist/utils/strings.py:158-211](), [open_data_scientist/utils/strings.py:214-278]()

### ParsedExecutionResult Structure

The `ParsedExecutionResult` dataclass provides a structured representation of execution outputs:

| Property | Type | Description |
|----------|------|-------------|
| `status` | `str` | Execution status ("success", "failure", etc.) |
| `stdout_outputs` | `list[str]` | Text printed to stdout |
| `display_outputs` | `list[str]` | Rich display outputs and plot notifications |
| `image_data` | `list[str]` | Base64-encoded image data from plots |
| `other_outputs` | `list[str]` | Other execution artifacts |
| `errors` | `list[str]` | Error messages and exceptions |

The dataclass includes utility properties like `has_errors`, `has_images`, and `combined_text_output` for easy result inspection.

## Executor Factory and Backend Abstraction

The system uses a factory pattern to abstract different code execution backends, allowing seamless switching between local Docker execution and cloud-based TCI execution.

### Executor Architecture

```mermaid
graph TD
    execute_code_factory["execute_code_factory(type)"] --> TypeCheck{"type parameter"}
    
    TypeCheck -->|"internal"| HealthCheck["Docker Health Check"]
    TypeCheck -->|"tci"| TCIReturn["return execute_code_tci"]
    
    HealthCheck --> HealthPass{"Health OK?"}
    HealthPass -->|"Yes"| InternalReturn["return execute_code_internal"]
    HealthPass -->|"No"| SystemExit["sys.exit(1)"]
    
    InternalReturn --> execute_code_internal["execute_code_internal()"]
    TCIReturn --> execute_code_tci["execute_code_tci()"]
    
    execute_code_internal --> LocalDocker["Docker Container :8123"]
    execute_code_tci --> TogetherAPI["Together API"]
    
    LocalDocker --> ExecutionResult1["Execution Result"]
    TogetherAPI --> ExecutionResult2["Execution Result"]
    
    ExecutionResult1 --> StandardizedFormat["Standardized Result Format"]
    ExecutionResult2 --> StandardizedFormat
```

Sources: [open_data_scientist/utils/executors.py:99-118](), [open_data_scientist/utils/executors.py:120-189](), [open_data_scientist/utils/executors.py:286-323]()

### Backend Implementation Details

The factory function `execute_code_factory()` performs the following operations:

1. **Type Validation**: Checks if type is "internal" or "tci"
2. **Health Verification**: For internal execution, validates Docker service availability at `localhost:8123`
3. **Function Return**: Returns the appropriate executor function

Both executor functions (`execute_code_internal` and `execute_code_tci`) return results in a standardized format that can be processed by the result processing pipeline.

## File Management System

The system provides comprehensive file handling capabilities for both execution backends, with functions for collecting, uploading, and managing data files.

### File Collection and Upload Flow

```mermaid
graph TD
    DataDirectory["data_dir parameter"] --> collect_files["collect_files(directory)"]
    
    collect_files --> PathExists{"Path exists?"}
    PathExists -->|"No"| EmptyList["return []"]
    PathExists -->|"Yes"| FileLoop["rglob('*') iteration"]
    
    FileLoop --> FileCheck{"is_file() and not hidden?"}
    FileCheck -->|"Yes"| FileTypeCheck{"File type check"}
    FileCheck -->|"No"| FileLoop
    
    FileTypeCheck --> TextFiles[".csv, .txt, .json, .py, .log"]
    FileTypeCheck --> ExcelFiles[".xlsx, .xls (skipped)"]
    
    TextFiles --> FileDict["File dict: name, encoding, content"]
    FileDict --> FilesList["List of file dicts"]
    
    FilesList --> UploadBranch{"Upload destination?"}
    UploadBranch -->|"TCI"| upload_files_tci["upload_files_tci()"]
    UploadBranch -->|"Internal"| upload_file_internal["upload_file_internal()"]
    
    upload_files_tci --> TCISession["TCI Session with files"]
    upload_file_internal --> DockerUpload["Docker /upload endpoint"]
```

Sources: [open_data_scientist/utils/executors.py:17-56](), [open_data_scientist/utils/executors.py:325-366](), [open_data_scientist/utils/executors.py:192-284]()

### Session Management with Data

The `create_tci_session_with_data()` function orchestrates the complete process of file collection and session initialization:

| Step | Function | Purpose |
|------|----------|---------|
| 1 | `collect_files(data_dir)` | Gather all valid files from directory |
| 2 | `upload_files_tci(files)` | Upload files and create TCI session |
| 3 | Session ID extraction | Return session ID for subsequent executions |

## Image Processing and Storage

The system handles plot and image outputs from executed code, providing both immediate display and persistent storage capabilities.

### Image Handling Pipeline

```mermaid
graph TD
    ExecutionOutput["Code execution output"] --> ImageDetection{"Contains image/png?"}
    
    ImageDetection -->|"Yes"| Base64Data["Base64 image data"]
    ImageDetection -->|"No"| TextOutput["Text output only"]
    
    Base64Data --> TwoPath{"Processing path"}
    
    TwoPath --> UserDisplay["display_image() for user"]
    TwoPath --> ModelHistory["save_image_to_disk() for model"]
    
    UserDisplay --> IPythonDisplay["IPython.display.Image"]
    ModelHistory --> FilenameGeneration["Generate timestamp filename"]
    
    FilenameGeneration --> FileWrite["Write PNG to disk"]
    FileWrite --> FilenameReturn["Return filename to model"]
    
    FilenameReturn --> ExecutionSummary["Execution summary with filename"]
    ExecutionSummary --> ModelContext["Model conversation context"]
```

Sources: [open_data_scientist/utils/strings.py:281-284](), [open_data_scientist/utils/strings.py:287-306](), [open_data_scientist/utils/strings.py:229-241]()

### Filename Generation Strategy

The image saving functionality uses timestamp-based naming:

- Single image: `plot_YYYYMMDD_HHMMSS.png`
- Multiple images: `plot_1_YYYYMMDD_HHMMSS.png`, `plot_2_YYYYMMDD_HHMMSS.png`, etc.

The `sanitize_filename()` function ensures safe filenames by removing invalid characters and limiting length.

## Internal Data Structures and Utilities

The utilities module provides several helper functions and data structures that support the overall system operation.

### Key Utility Functions

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `get_execution_summary()` | Create model-readable execution summary | `execution_result: Dict` | `str` |
| `print_rich_execution_result()` | Display formatted results to user | `execution_result: dict` | Console output |
| `sanitize_filename()` | Clean filenames for safe storage | `filename: str` | Sanitized string |
| `_parse_execution_result()` | Parse raw execution output | `execution_result: dict` | `ParsedExecutionResult` |

### Rich Console Integration

The system uses the Rich library for enhanced console output, providing:

- **Panel formatting**: Bordered output boxes with status indicators
- **Color coding**: Green for success, yellow for warnings/errors
- **Output truncation**: Long outputs are truncated with continuation indicators
- **Error highlighting**: Clear visual distinction for error states

Sources: [open_data_scientist/utils/strings.py:308-373](), [open_data_scientist/utils/strings.py:8-13](), [open_data_scientist/utils/strings.py:374-387]()

---

# Page: Prompt Templates and Result Processing

# Prompt Templates and Result Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [open_data_scientist/utils/strings.py](open_data_scientist/utils/strings.py)

</details>



This document covers the prompt template system and result processing utilities that form the foundation of the Open Data Scientist's interaction with language models and user presentation. This includes the structured prompt templates that guide the ReAct agent's behavior, the parsing and processing of code execution results, and the rich display formatting for user interfaces.

For information about the execution environments themselves, see [Execution Environments](#3.2). For file management and executor backend details, see [File Management and Executors](#8.2).

## Prompt Template System

The system uses structured prompt templates to provide consistent instructions to language models. The templates are defined in the `PROMPT_TEMPLATE` dictionary and serve different roles in the agent's workflow.

### ReAct Agent Template

The `DATA_SCIENCE_AGENT` template provides the core instructions for the ReAct framework implementation. It enforces critical behavioral rules including single-action execution, methodical analysis, and data validation requirements.

**Template Structure:**
- **Critical Rules**: Non-negotiable constraints (single action execution, methodical approach)
- **Important Guidelines**: Best practices for data science workflows
- **Format Requirements**: Strict adherence to Thought/Action/Final Answer pattern
- **Example Usage**: Concrete demonstration of proper formatting

### Report Writer Template

The `REPORT_WRITER` template structures the generation of comprehensive analysis reports from execution traces. It defines a standardized report format with sections for executive summary, methodology, findings, and conclusions.

**Report Structure:**
```
DISCLAIMER → Executive Summary → Introduction → Data Exploration → 
Analysis & Methodology → Results & Findings → Conclusions
```

## Template Usage Flow

```mermaid
graph TD
    UserInput["User Input"] --> AgentType{"Agent Type"}
    
    AgentType -->|"ReAct Analysis"| DataScienceTemplate["DATA_SCIENCE_AGENT Template"]
    AgentType -->|"Report Generation"| ReportTemplate["REPORT_WRITER Template"]
    
    DataScienceTemplate --> PromptConstruction["Prompt Construction"]
    ReportTemplate --> ReportConstruction["Report Prompt Construction"]
    
    PromptConstruction --> LLMCall["Language Model Call"]
    ReportConstruction --> ReportLLMCall["Report Generation Call"]
    
    LLMCall --> ResponseParsing["Response Parsing"]
    ReportLLMCall --> ReportOutput["Final Report"]
    
    ResponseParsing --> ActionExtraction["Action Extraction"]
    ActionExtraction --> CodeExecution["Code Execution"]
    
    CodeExecution --> ResultProcessing["Result Processing"]
    ResultProcessing --> UserDisplay["User Display"]
```

Sources: [open_data_scientist/utils/strings.py:15-131]()

## Execution Result Processing

All code execution results are processed through a structured pipeline that extracts, categorizes, and formats output data for both model context and user presentation.

### ParsedExecutionResult Structure

The system uses the `ParsedExecutionResult` dataclass to represent execution outcomes in a structured format:

| Field | Type | Purpose |
|-------|------|---------|
| `status` | str | Execution status (success/failed/unknown) |
| `stdout_outputs` | list[str] | Standard output text |
| `display_outputs` | list[str] | Display data representations |
| `image_data` | list[str] | Base64-encoded image data |
| `other_outputs` | list[str] | Miscellaneous output types |
| `errors` | list[str] | Error messages and exceptions |

### Result Processing Pipeline

```mermaid
graph TD
    ExecutionResult["Execution Result Dict"] --> ParseFunction["_parse_execution_result()"]
    
    ParseFunction --> OutputClassification["Output Classification"]
    
    OutputClassification --> StdoutExtraction["stdout_outputs"]
    OutputClassification --> DisplayExtraction["display_outputs"]
    OutputClassification --> ImageExtraction["image_data"]
    OutputClassification --> ErrorExtraction["errors"]
    OutputClassification --> OtherExtraction["other_outputs"]
    
    StdoutExtraction --> ParsedResult["ParsedExecutionResult"]
    DisplayExtraction --> ParsedResult
    ImageExtraction --> ParsedResult
    ErrorExtraction --> ParsedResult
    OtherExtraction --> ParsedResult
    
    ParsedResult --> ModelSummary["get_execution_summary()"]
    ParsedResult --> UserDisplay["print_rich_execution_result()"]
    
    ModelSummary --> AgentHistory["Agent Conversation History"]
    UserDisplay --> RichPanel["Rich Console Panel"]
    
    ImageExtraction --> ImageSaving["save_image_to_disk()"]
    ImageSaving --> DiskStorage["Timestamped PNG Files"]
```

Sources: [open_data_scientist/utils/strings.py:133-211]()

### Core Processing Functions

**`_parse_execution_result(execution_result: dict)`**: Core parser that extracts and categorizes all output components from raw execution results.

**`get_execution_summary(execution_result: Dict)`**: Creates comprehensive summaries for the agent's conversation history, including automatic image saving with timestamped filenames.

**`print_rich_execution_result(execution_result: dict)`**: Handles user-facing display with rich formatting, truncation for long outputs, and immediate image display.

Sources: [open_data_scientist/utils/strings.py:158-279]()

## Image Handling System

The system provides comprehensive image handling capabilities for matplotlib plots and other visual outputs generated during code execution.

### Image Processing Workflow

```mermaid
graph TD
    CodeExecution["Python Code Execution"] --> ImageGeneration["matplotlib/seaborn plots"]
    ImageGeneration --> Base64Encoding["Base64 Encoded Image Data"]
    
    Base64Encoding --> ImageDetection["display_data type detection"]
    ImageDetection --> ImageProcessing["Image Processing"]
    
    ImageProcessing --> AutoSaving["Automatic Saving"]
    ImageProcessing --> UserDisplay["Rich Display"]
    
    AutoSaving --> FilenameGeneration["Timestamp-based Filename"]
    FilenameGeneration --> DiskWrite["save_image_to_disk()"]
    DiskWrite --> FileSystem["Local PNG Files"]
    
    UserDisplay --> InlineDisplay["display_image()"]
    InlineDisplay --> JupyterDisplay["IPython.display.Image"]
    
    FilenameGeneration --> SanitizeFilename["sanitize_filename()"]
    SanitizeFilename --> SafeFilename["Sanitized Filename"]
```

Sources: [open_data_scientist/utils/strings.py:281-387]()

### Image Filename Management

The system generates timestamped filenames for saved images using the pattern:
- Single image: `plot_YYYYMMDD_HHMMSS.png`
- Multiple images: `plot_N_YYYYMMDD_HHMMSS.png`

Filename sanitization removes invalid characters, replaces spaces with underscores, and limits length to 50 characters.

## Display and Formatting System

The system provides rich console formatting using the `rich` library for enhanced user experience and clear result presentation.

### Rich Console Display Features

**Panel Formatting**: Results are displayed in bordered panels with:
- Dynamic emoji indicators (📊 for success, ⚠️ for errors)
- Color-coded borders (green for success, yellow for warnings)
- Automatic width adjustment (80 characters)
- Truncation for long outputs (preserves first 8 and last 8 lines)

**Output Categorization**: Different output types receive distinct formatting:
- Text outputs: Direct display
- Visual outputs: Mentioned with image count
- Errors: Highlighted with warning styling
- No output: Explicit "No text output" message

### User vs Model Context Separation

The system maintains clear separation between user-facing displays and model conversation context:

- **User Display**: Rich formatted panels with immediate image display
- **Model Context**: Text summaries with saved image filenames for reference

This separation ensures users see visually rich output while the language model receives structured text summaries that maintain conversation continuity.

Sources: [open_data_scientist/utils/strings.py:308-373]()

---

# Page: File Management and Executors

# File Management and Executors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [interpreter/README.md](interpreter/README.md)
- [open_data_scientist/utils/executors.py](open_data_scientist/utils/executors.py)

</details>



This document covers the low-level infrastructure components responsible for managing files and orchestrating code execution across different backend environments. The system supports two execution modes: TCI (Together Code Interpreter) for cloud-based execution and internal Docker-based execution for local development.

For higher-level information about the execution environments and their user-facing features, see [Execution Environments](#3.2). For details about the Docker interpreter service itself, see [Docker Interpreter Service](#5.1).

## Executor Factory Pattern

The system uses a factory pattern to abstract the choice between different execution backends. The `execute_code_factory()` function serves as the central dispatcher that determines which executor to use based on the requested execution type.

```mermaid
graph TD
    UserRequest["User Request with --executor flag"] --> Factory["execute_code_factory(type)"]
    
    Factory --> TypeCheck{"Execution Type?"}
    
    TypeCheck -->|"tci"| TCIPath["Return execute_code_tci"]
    TypeCheck -->|"internal"| HealthCheck["Health Check localhost:8123"]
    TypeCheck -->|"unknown"| Error["ValueError: Unsupported code type"]
    
    HealthCheck --> HealthOK{"Health Check OK?"}
    HealthOK -->|"Yes"| InternalPath["Return execute_code_internal"]
    HealthOK -->|"No"| Exit["sys.exit(1) with error message"]
    
    TCIPath --> TCIExecutor["execute_code_tci()"]
    InternalPath --> InternalExecutor["execute_code_internal()"]
```

The factory function implements health checking for the internal executor to ensure the Docker service is available before attempting to use it. If the health check fails, the system exits with an error message suggesting the user switch to TCI mode.

Sources: [open_data_scientist/utils/executors.py:99-118]()

## File Collection and Management

The file management system centers around the `collect_files()` function, which recursively scans directories to prepare files for upload to execution environments. The system handles different file types and encodings appropriately.

### File Collection Process

```mermaid
graph TD
    StartDir["collect_files(directory)"] --> DirExists{"Directory exists?"}
    
    DirExists -->|"No"| EmptyList["Return empty list"]
    DirExists -->|"Yes"| ScanFiles["Path(directory).rglob('*')"]
    
    ScanFiles --> FileLoop["For each file_path"]
    FileLoop --> IsFile{"Is file?"}
    IsFile -->|"No"| NextFile["Continue to next"]
    IsFile -->|"Yes"| HiddenCheck{"Hidden file/directory?"}
    
    HiddenCheck -->|"Yes"| NextFile
    HiddenCheck -->|"No"| FileType{"File extension?"}
    
    FileType -->|".csv, .txt, .json, .py, .log"| ReadText["Read as UTF-8 text"]
    FileType -->|".xlsx, .xls"| SkipExcel["Skip Excel files"]
    FileType -->|"Other"| NextFile
    
    ReadText --> AddToList["Add to files list with 'string' encoding"]
    SkipExcel --> NextFile
    AddToList --> NextFile
    NextFile --> FileLoop
    
    FileLoop --> ReturnFiles["Return files list"]
```

The file collection process filters out hidden files and directories (those starting with `.`) and handles specific file types. Excel files are explicitly skipped with a notification message.

Sources: [open_data_scientist/utils/executors.py:17-57]()

### File Data Structure

Each collected file is represented as a dictionary with the following structure:

| Field | Type | Description |
|-------|------|-------------|
| `name` | `str` | Relative path from the collection directory |
| `encoding` | `str` | Always `"string"` for text files |
| `content` | `str` | Full file content as UTF-8 string |

## TCI (Cloud) Execution Backend

The TCI backend handles execution in Together AI's cloud environment. It manages session creation, file uploads, and code execution through the Together AI API.

### TCI Session and File Management

```mermaid
graph TD
    CreateSession["create_tci_session_with_data(data_dir)"] --> HasDataDir{"data_dir provided?"}
    
    HasDataDir -->|"No"| NoSession["Return None"]
    HasDataDir -->|"Yes"| CollectFiles["collect_files(data_dir)"]
    
    CollectFiles --> HasFiles{"Files found?"}
    HasFiles -->|"No"| NoValidFiles["Print 'No valid files found'"]
    HasFiles -->|"Yes"| UploadFiles["upload_files_tci(files)"]
    
    UploadFiles --> UploadResult{"Upload successful?"}
    UploadResult -->|"Yes"| ExtractSessionID["Extract session_id from result"]
    UploadResult -->|"No"| UploadError["Print upload error"]
    
    ExtractSessionID --> ReturnSessionID["Return session_id"]
    UploadError --> NoSession
    NoValidFiles --> NoSession
```

The TCI backend uses the `code_interpreter.run()` method from the Together client to execute code and upload files. The `upload_files_tci()` function creates a session by executing a dummy print statement along with the file upload.

Sources: [open_data_scientist/utils/executors.py:59-97](), [open_data_scientist/utils/executors.py:325-367]()

### TCI Code Execution

The `execute_code_tci()` function handles code execution in the cloud environment:

```mermaid
graph TD
    ExecuteCode["execute_code_tci(code, session_id)"] --> PrepareArgs["Prepare args: code, language='python'"]
    PrepareArgs --> AddSession{"session_id provided?"}
    
    AddSession -->|"Yes"| IncludeSession["Add session_id to args"]
    AddSession -->|"No"| CallAPI["code_interpreter.run(**args)"]
    IncludeSession --> CallAPI
    
    CallAPI --> ProcessResponse["Process API response"]
    ProcessResponse --> BuildResult["Build result dictionary"]
    
    BuildResult --> IncludeOutputs["Add outputs array"]
    IncludeOutputs --> CheckErrors{"Errors present?"}
    CheckErrors -->|"Yes"| AddErrors["Add errors to result"]
    CheckErrors -->|"No"| ReturnResult["Return result"]
    AddErrors --> ReturnResult
```

Sources: [open_data_scientist/utils/executors.py:286-323]()

## Internal (Docker) Execution Backend

The internal execution backend communicates with a local Docker container running on port 8123. It handles file uploads via multipart form data and executes code through REST API calls.

### Internal Execution Flow

```mermaid
graph TD
    ExecuteInternal["execute_code_internal(code, session_id, files)"] --> CheckFiles{"Files provided?"}
    
    CheckFiles -->|"Yes"| RejectFiles["ValueError: Files not supported"]
    CheckFiles -->|"No"| PreparePayload["Prepare JSON payload"]
    
    PreparePayload --> AddSessionID{"session_id provided?"}
    AddSessionID -->|"Yes"| IncludeSessionID["Add session_id to payload"]
    AddSessionID -->|"No"| SendRequest["POST to /execute endpoint"]
    IncludeSessionID --> SendRequest
    
    SendRequest --> ProcessResponse["Process raw response"]
    ProcessResponse --> CheckSuccess{"Response success?"}
    
    CheckSuccess -->|"Yes"| BuildSuccessResponse["Build success response"]
    CheckSuccess -->|"No"| BuildErrorResponse["Build error response"]
    
    BuildSuccessResponse --> AdaptToTCI["Adapt output format to match TCI"]
    BuildErrorResponse --> AdaptToTCI
    AdaptToTCI --> ReturnResult["Return standardized result"]
```

The internal executor attempts to mimic the TCI response format by converting the Docker service's response into a standardized format that matches TCI's output structure.

Sources: [open_data_scientist/utils/executors.py:120-190]()

### Internal File Upload Mechanism

```mermaid
graph TD
    UploadInternal["upload_file_internal(files, session_id)"] --> InputType{"Input type?"}
    
    InputType -->|"String (directory path)"| CollectFromDir["collect_files(directory_path)"]
    InputType -->|"List of file dicts"| ProcessFiles["Process file list"]
    
    CollectFromDir --> HasCollectedFiles{"Files collected?"}
    HasCollectedFiles -->|"No"| ReturnError["Return error response"]
    HasCollectedFiles -->|"Yes"| ProcessFiles
    
    ProcessFiles --> PrepareMultipart["Prepare multipart form data"]
    PrepareMultipart --> HandleEncodings["Handle different encodings"]
    
    HandleEncodings --> Base64Check{"encoding == 'base64'?"}
    Base64Check -->|"Yes"| DecodeBase64["base64.b64decode(content)"]
    Base64Check -->|"No"| StringCheck{"encoding == 'string'?"}
    
    StringCheck -->|"Yes"| EncodeUTF8["content.encode('utf-8')"]
    StringCheck -->|"No"| EncodeSpecified["content.encode(encoding)"]
    
    DecodeBase64 --> CreateFileObj["Create BytesIO object"]
    EncodeUTF8 --> CreateFileObj
    EncodeSpecified --> CreateFileObj
    
    CreateFileObj --> SendMultipart["POST multipart to /upload"]
    SendMultipart --> CleanupFiles["Close file objects"]
    CleanupFiles --> ReturnResponse["Return upload response"]
```

The internal file upload system handles multiple encoding types and converts file content to BytesIO objects for multipart form submission to the Docker container's `/upload` endpoint.

Sources: [open_data_scientist/utils/executors.py:192-284]()

## Session Management and State Handling

Both execution backends maintain session state differently:

| Aspect | TCI Backend | Internal Backend |
|--------|-------------|------------------|
| **Session Creation** | Automatic via `upload_files_tci()` or `execute_code_tci()` | Managed by Docker service |
| **Session Persistence** | Handled by Together AI infrastructure | Local Docker container state |
| **File Storage** | Cloud-based temporary storage | Local `custom_data` directory |
| **State Isolation** | Full isolation between sessions | Limited isolation (see [Docker Interpreter Service](#5.1)) |

### Environment Configuration

The system uses environment variables for configuration:

| Variable | Purpose | Default |
|----------|---------|---------|
| `TOGETHER_API_KEY` | Together AI API authentication | Required for TCI |
| `CODE_INTERPRETER_URL` | Internal Docker service URL | `http://localhost:8123` |

Sources: [open_data_scientist/utils/executors.py:11-12](), [open_data_scientist/utils/executors.py:105](), [open_data_scientist/utils/executors.py:139](), [open_data_scientist/utils/executors.py:224]()