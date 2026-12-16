<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/open-data-scientist · page 4 User Interfaces · fetched 2026-12-02 -->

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

