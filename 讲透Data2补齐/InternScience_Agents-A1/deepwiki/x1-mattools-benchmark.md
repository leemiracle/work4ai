<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/Agents-A1 · extra page MatTools Benchmark · fetched 2026-11-22 -->

# MatTools Benchmark

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/Tools/mattools/Dockerfile](evaluation/Tools/mattools/Dockerfile)
- [evaluation/Tools/mattools/README.md](evaluation/Tools/mattools/README.md)
- [evaluation/Tools/mattools/pyproject.toml](evaluation/Tools/mattools/pyproject.toml)
- [evaluation/Tools/mattools/requirements.txt](evaluation/Tools/mattools/requirements.txt)
- [evaluation/Tools/mattools/src/RAG_agent_test/build_agent.py](evaluation/Tools/mattools/src/RAG_agent_test/build_agent.py)
- [evaluation/Tools/mattools/src/call_llms.py](evaluation/Tools/mattools/src/call_llms.py)
- [evaluation/Tools/mattools/src/claude_cli_test/build_agent.py](evaluation/Tools/mattools/src/claude_cli_test/build_agent.py)
- [evaluation/Tools/mattools/src/defects_doc/api_overview.txt](evaluation/Tools/mattools/src/defects_doc/api_overview.txt)
- [evaluation/Tools/mattools/src/docker_sandbox.py](evaluation/Tools/mattools/src/docker_sandbox.py)
- [evaluation/Tools/mattools/src/json_handler.py](evaluation/Tools/mattools/src/json_handler.py)

</details>



The **MatTools** benchmark is a specialized materials-science evaluation suite designed to test the capabilities of Large Language Models (LLMs) in using domain-specific tools and reasoning over complex scientific codebases [evaluation/Tools/mattools/README.md:1-6](). It primarily focuses on the `pymatgen` ecosystem, challenging agents to generate functional Python code that solves real-world materials science problems [evaluation/Tools/mattools/src/claude_cli_test/build_agent.py:1-10]().

## System Architecture

The MatTools framework consists of a read-only source corpus, a question-segmentation dataset, and a multi-modal execution environment including RAG-based agents and a Claude Code agent runner.

### Data Flow & Execution Pipeline

The benchmark operates by providing an agent with a natural language question and access to a vendored version of the `pymatgen` source code. The agent must then produce a zero-argument Python function that returns a dictionary of results [evaluation/Tools/mattools/src/claude_cli_test/build_agent.py:74-80]().

#### MatTools Inference Sequence
The following diagram illustrates the flow from question ingestion to result extraction using the Claude Code runner.

"MatTools Inference Flow"
```mermaid
sequenceDiagram
    participant Orchestrator as "run_mattools.sh"
    participant Runner as "claude_cli_test/build_agent.py"
    participant Claude as "Claude Code (CLI)"
    participant Corpus as "pymatgen Source"

    Orchestrator->>Runner: Start Inference Job
    Runner->>Runner: load_questions_path_from_directories()
    loop For each Question
        Runner->>Claude: build_prompt(question)
        Note right of Claude: Allowed Tools: Read, Grep, Glob
        Claude->>Corpus: Inspect API / Source
        Corpus-->>Claude: Code Context
        Claude-->>Runner: stream-json (stdout)
        Runner->>Runner: extract_stream_json_text()
        Runner->>Runner: extract_response()
        Runner->>Runner: Save JSONL Contract
    end
```
Sources: [evaluation/Tools/mattools/src/claude_cli_test/build_agent.py:33-54](), [evaluation/Tools/mattools/src/claude_cli_test/build_agent.py:100-118](), [evaluation/Tools/mattools/src/claude_cli_test/build_agent.py:120-164]()

## Core Components

### 1. Claude Code Read-Only Runner
The primary evaluation path uses `Claude Code` in a "method1" read-only configuration [evaluation/Tools/mattools/src/claude_cli_test/build_agent.py:1-10](). This allows the agent to use tools like `Read`, `Grep`, and `Glob` to navigate the `pymatgen` source tree without modifying the environment [evaluation/Tools/mattools/src/claude_cli_test/build_agent.py:41-54]().

*   **Instruction Set**: The `METHOD1_READ_ONLY_INSTRUCTIONS` explicitly forbids shell commands or file creation, forcing the model to rely on static analysis [evaluation/Tools/mattools/src/claude_cli_test/build_agent.py:81-97]().
*   **Output Format**: The runner extracts content from `stream-json` events provided by the Claude CLI [evaluation/Tools/mattools/src/claude_cli_test/build_agent.py:120-145]().

### 2. RAG Agent Testbed
In addition to the agentic CLI runner, MatTools includes a `RAG_agent_test` module that uses `LangGraph` and `Chroma` for vector-based retrieval of code segments [evaluation/Tools/mattools/src/RAG_agent_test/build_agent.py:8-12]().

*   **State Management**: Uses a `TypedDict` class `State` to track `question`, `context`, and `retriever_type` [evaluation/Tools/mattools/src/RAG_agent_test/build_agent.py:133-138]().
*   **Retrieval Modes**: Supports multiple retrieval strategies including `retrieve` (raw code), `retrieve_doc` (documentation), and `retrieve_llm_doc` (LLM-generated summaries) [evaluation/Tools/mattools/src/RAG_agent_test/build_agent.py:140-173]().

### 3. Docker Sandbox Execution
To safely evaluate the generated code, MatTools provides a `DockerSandbox` class [evaluation/Tools/mattools/src/docker_sandbox.py:8-12]().

*   **Environment**: The `Dockerfile` defines a Python 3.11 environment pre-loaded with scientific libraries like `numpy`, `ase`, `pymatgen`, and `phonopy` [evaluation/Tools/mattools/Dockerfile:8-25]().
*   **Execution Logic**: The `execute_file` method serializes function parameters using `pickle`, injects them into the container, and executes a wrapper script to capture the output [evaluation/Tools/mattools/src/docker_sandbox.py:58-123]().

"Code Entity to Execution Space"
```mermaid
graph TD
    subgraph "Local Code Space"
        QA["question.txt"]
        BLD["build_agent.py"]
        SRC["tool_source_code/pymatgen"]
    end

    subgraph "Docker Sandbox (mat-tool-ben)"
        WRAP["wrapper.py"]
        PKL["params.pkl"]
        MAIN["main.py"]
    end

    BLD -- "build_prompt" --> QA
    BLD -- "execute_file()" --> WRAP
    BLD -- "pickle.dumps()" --> PKL
    WRAP -- "import" --> MAIN
    MAIN -- "returns dict" --> WRAP
    WRAP -- "json.dumps" --> STDOUT["stdout/stderr"]
    STDOUT -- "logs" --> BLD
```
Sources: [evaluation/Tools/mattools/src/docker_sandbox.py:58-69](), [evaluation/Tools/mattools/src/docker_sandbox.py:125-157](), [evaluation/Tools/mattools/Dockerfile:1-30]()

## Implementation Details

### Evaluator Contract Format
The benchmark enforces a strict JSONL contract for evaluation. Every successful run must produce a JSON line with the following keys:
| Key | Description |
| :--- | :--- |
| `question_file_path` | Path to the source question segment [evaluation/Tools/mattools/src/claude_cli_test/build_agent.py:6]() |
| `function` | The complete string of the generated Python function [evaluation/Tools/mattools/src/claude_cli_test/build_agent.py:6]() |
| `function_name` | The exact name of the generated function [evaluation/Tools/mattools/src/claude_cli_test/build_agent.py:6]() |

### Data Structures

| File/Class | Responsibility |
| :--- | :--- |
| `JsonFileProcessor` | Handles extraction of `md_content` and code metadata from pre-processed JSON corpora [evaluation/Tools/mattools/src/json_handler.py:5-7](). |
| `MatToolBenLogger` | Custom logger for tracking benchmark progress and token usage [evaluation/Tools/mattools/src/RAG_agent_test/build_agent.py:4](). |
| `load_chat_llm` | Factory function in `call_llms.py` that initializes `ChatOpenAI` or `ChatGoogleGenerativeAI` instances based on environment variables [evaluation/Tools/mattools/src/call_llms.py:59-86](). |

Sources: [evaluation/Tools/mattools/src/json_handler.py:18-47](), [evaluation/Tools/mattools/src/call_llms.py:14-58](), [evaluation/Tools/mattools/src/RAG_agent_test/build_agent.py:93-131]()

## Setup and Usage

### Environment Configuration
MatTools requires several environment variables for different runners:
*   `MATTOOLS_MODEL`: The target model name (e.g., `Agents-A1`) [evaluation/Tools/mattools/README.md:44]().
*   `CLAUDE_BIN`: Path to the Claude Code executable [evaluation/Tools/mattools/README.md:45]().
*   `OPENAI_API_KEY` / `GEMINI_API_KEY` / `DEEPSEEK_OFFICIAL`: Provider-specific keys [evaluation/Tools/mattools/src/call_llms.py:29-55]().

### Execution Commands
The benchmark is typically orchestrated via the `run_mattools.sh` script:
```bash
# Parser self-test (no LLM calls)
./scripts/run_mattools.sh --parser-self-test

# Standard inference run
MATTOOLS_LIMIT=6 MATTOOLS_MAX_PROCESS=2 ./scripts/run_mattools.sh
```
Sources: [evaluation/Tools/mattools/README.md:31-64]()

---

