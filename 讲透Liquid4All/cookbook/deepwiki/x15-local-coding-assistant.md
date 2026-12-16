<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/cookbook · extra page Local Coding Assistant · fetched 2026-11-26 -->

# Local Coding Assistant

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/local-coding-assistant/.env.example](examples/local-coding-assistant/.env.example)
- [examples/local-coding-assistant/.gitignore](examples/local-coding-assistant/.gitignore)
- [examples/local-coding-assistant/.python-version](examples/local-coding-assistant/.python-version)
- [examples/local-coding-assistant/MEETING_INTELLIGENCE.md](examples/local-coding-assistant/MEETING_INTELLIGENCE.md)
- [examples/local-coding-assistant/README.md](examples/local-coding-assistant/README.md)
- [examples/local-coding-assistant/benchmark/results/.gitignore](examples/local-coding-assistant/benchmark/results/.gitignore)
- [examples/local-coding-assistant/benchmark/run.py](examples/local-coding-assistant/benchmark/run.py)
- [examples/local-coding-assistant/benchmark/tasks_llamacpp.py](examples/local-coding-assistant/benchmark/tasks_llamacpp.py)
- [examples/local-coding-assistant/pyproject.toml](examples/local-coding-assistant/pyproject.toml)
- [examples/local-coding-assistant/src/local_coding_assistant/__init__.py](examples/local-coding-assistant/src/local_coding_assistant/__init__.py)
- [examples/local-coding-assistant/src/local_coding_assistant/agent.py](examples/local-coding-assistant/src/local_coding_assistant/agent.py)

</details>



The **Local Coding Assistant (LCA)** is a minimal agentic coding assistant designed to mirror the architectural patterns of advanced tools like Claude Code but at a human-readable scale. It features a model-independent agentic loop and a suite of four essential coding tools, supporting both high-performance cloud backends and privacy-preserving local LFM (Liquid Foundation Model) backends via `llama.cpp` [examples/local-coding-assistant/README.md:1-5](), [examples/local-coding-assistant/MEETING_INTELLIGENCE.md:34-43]().

## System Architecture

The LCA architecture is built around a central **Agentic Loop** that coordinates between a `ContextManager`, an `LLMClient`, and a set of `TOOLS`. The design emphasizes a strict separation between the reasoning engine (LLM) and the execution environment (Tools).

### The Agentic Loop
The core logic resides in the `Agent` class [examples/local-coding-assistant/src/local_coding_assistant/agent.py:7-9](). It implements a `while True` loop that continues until the LLM provides a final text response without further tool calls [examples/local-coding-assistant/src/local_coding_assistant/agent.py:18-39]().

### Data Flow: Natural Language to Code Execution

The following diagram illustrates how a user's natural language request is transformed into code entity manipulations through the `Agent` loop.

**LCA Agentic Flow**
```mermaid
graph TD
    User["User Input"] --> AgentRun["Agent.run_turn()"]
    subgraph "Agentic Loop (agent.py)"
        AgentRun --> ContextGet["ContextManager.get_messages()"]
        ContextGet --> LLMChat["LLMClient.chat()"]
        LLMChat --> ResponseCheck{"Tool Calls?"}
        
        ResponseCheck -- "Yes" --> ToolExec["execute_tool()"]
        ToolExec --> ToolResult["Add 'tool_result' to Context"]
        ToolResult --> ContextGet
        
        ResponseCheck -- "No" --> FinalOutput["Print Text Response"]
    end
    
    subgraph "Code Entity Space (tools.py)"
        ToolExec --> ReadFile["read_file()"]
        ToolExec --> WriteFile["write_file()"]
        ToolExec --> ListDir["list_directory()"]
        ToolExec --> RunBash["run_bash()"]
    end
```
Sources: [examples/local-coding-assistant/src/local_coding_assistant/agent.py:14-54](), [examples/local-coding-assistant/src/local_coding_assistant/tools.py:4-4]()

## Core Components

### 1. Agent and Context Management
The `Agent` maintains a conversation history using the `ContextManager` [examples/local-coding-assistant/src/local_coding_assistant/agent.py:12-12](). 
- **Context Compaction**: To prevent exceeding the model's context window, the agent triggers `ContextManager.should_compact()` and executes `compact()` when thresholds are met [examples/local-coding-assistant/src/local_coding_assistant/agent.py:19-21]().
- **System Prompt**: The `SYSTEM_PROMPT` (defined in `context.py`) provides the instructions for the agent's behavior and tool usage [examples/local-coding-assistant/src/local_coding_assistant/agent.py:2-2](), [examples/local-coding-assistant/src/local_coding_assistant/agent.py:26-26]().

### 2. LLM Backend Abstraction
LCA supports multiple backends through the `LLMClient` protocol [examples/local-coding-assistant/src/local_coding_assistant/llm/base.py:1-5](). This allows the same agent logic to run against:
- **Anthropic**: Using `AnthropicClient` for cloud-based reasoning [examples/local-coding-assistant/src/local_coding_assistant/llm/anthropic_client.py:1-5]().
- **Local LFM**: Using `LlamaClient` to connect to a local `llama.cpp` server [examples/local-coding-assistant/src/local_coding_assistant/llm/llama_client.py:1-5](). The system can automatically start and stop the `llama-server` if a model path is provided [examples/local-coding-assistant/README.md:84-85]().

### 3. Coding Tools
The assistant interacts with the local filesystem and shell through four primary tools defined in `tools.py` [examples/local-coding-assistant/src/local_coding_assistant/tools.py:4-4]():

| Tool | Implementation | Description |
| :--- | :--- | :--- |
| `read_file` | `read_file(path)` | Reads the content of a specific file from disk [examples/local-coding-assistant/README.md:21-21](). |
| `write_file` | `write_file(path, content)` | Creates or overwrites a file with provided content [examples/local-coding-assistant/README.md:22-22](). |
| `list_directory` | `list_directory(path)` | Lists files and subdirectories in a given path [examples/local-coding-assistant/README.md:23-23](). |
| `run_bash` | `run_bash(command)` | Executes arbitrary shell commands (grep, git, python, etc.) [examples/local-coding-assistant/README.md:24-24](). |

Sources: [examples/local-coding-assistant/src/local_coding_assistant/agent.py:42-51](), [examples/local-coding-assistant/README.md:17-24]()

## Benchmarking and Verification

The repository includes a benchmark runner in `benchmark/run.py` to evaluate the performance of different models on coding tasks [examples/local-coding-assistant/benchmark/run.py:1-9]().

### Benchmark Architecture
The benchmark system uses an `InstrumentedLLMClient` to wrap the standard client, capturing metrics like input/output tokens, turn counts, and specific tool invocations [examples/local-coding-assistant/benchmark/run.py:55-73]().

**Benchmark Verification Logic**
```mermaid
graph LR
    subgraph "Benchmark Runner (run.py)"
        TaskRunner["run_task()"] --> FreshAgent["New Agent Instance"]
        FreshAgent --> RunTurn["Agent.run_turn(task.prompt)"]
        RunTurn --> Capture["Capture stdout (io.StringIO)"]
    end
    
    subgraph "Verification (tasks_llamacpp.py)"
        Capture --> Verifier["Task.verifier()"]
        Verifier --> ShellExec["_run() subprocess"]
        ShellExec --> CheckResult["Boolean Pass/Fail"]
    end
```
Sources: [examples/local-coding-assistant/benchmark/run.py:84-134](), [examples/local-coding-assistant/benchmark/tasks_llamacpp.py:22-37]()

### Task Suites
A specialized suite targeting the `llama.cpp` repository is provided, containing tasks of varying difficulty:
- **Easy**: Listing top-level directories or describing the project from README.md [examples/local-coding-assistant/benchmark/tasks_llamacpp.py:82-100]().
- **Medium**: Finding the public API header (`include/llama.h`) and counting API functions [examples/local-coding-assistant/benchmark/tasks_llamacpp.py:114-138]().
- **Hard**: Requiring the agent to write and execute Python scripts to analyze the codebase (e.g., `api_surface.py`, `module_sizes.py`) [examples/local-coding-assistant/benchmark/tasks_llamacpp.py:156-180]().

## Configuration
Configuration is managed via environment variables (often loaded from a `.env` file) and a `Config` dataclass [examples/local-coding-assistant/src/local_coding_assistant/config.py:1-5]().

| Variable | Default | Description |
| :--- | :--- | :--- |
| `LCA_BACKEND` | `anthropic` | Backend to use: `anthropic` or `local` [examples/local-coding-assistant/README.md:123-123](). |
| `LCA_LOCAL_BASE_URL` | `http://localhost:8080/v1` | llama.cpp server URL [examples/local-coding-assistant/README.md:126-126](). |
| `LCA_LOCAL_MODEL` | `local` | Model passed to the server (HF path or file path) [examples/local-coding-assistant/README.md:127-127](). |
| `LCA_WORKING_DIR` | `.` | Working directory for bash commands [examples/local-coding-assistant/README.md:131-131](). |

Sources: [examples/local-coding-assistant/README.md:117-132](), [examples/local-coding-assistant/src/local_coding_assistant/agent.py:10-12]()

---

