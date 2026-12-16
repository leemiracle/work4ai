<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/open-data-scientist · page 3 Core Architecture · fetched 2026-12-02 -->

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

