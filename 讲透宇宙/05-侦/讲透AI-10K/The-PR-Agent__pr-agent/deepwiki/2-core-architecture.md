<!-- source: DeepWiki mcp.deepwiki.com · repo The-PR-Agent/pr-agent · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/usage-guide/changing_a_model.md](docs/docs/usage-guide/changing_a_model.md)
- [pr_agent/agent/pr_agent.py](pr_agent/agent/pr_agent.py)
- [pr_agent/algo/__init__.py](pr_agent/algo/__init__.py)
- [pr_agent/algo/ai_handlers/litellm_ai_handler.py](pr_agent/algo/ai_handlers/litellm_ai_handler.py)
- [pr_agent/algo/git_patch_processing.py](pr_agent/algo/git_patch_processing.py)
- [pr_agent/algo/pr_processing.py](pr_agent/algo/pr_processing.py)
- [pr_agent/cli.py](pr_agent/cli.py)
- [pr_agent/servers/github_action_runner.py](pr_agent/servers/github_action_runner.py)
- [pr_agent/servers/github_polling.py](pr_agent/servers/github_polling.py)
- [pr_agent/servers/help.py](pr_agent/servers/help.py)
- [pr_agent/settings/.secrets_template.toml](pr_agent/settings/.secrets_template.toml)
- [tests/unittest/test_extend_patch.py](tests/unittest/test_extend_patch.py)
- [tests/unittest/test_get_max_tokens.py](tests/unittest/test_get_max_tokens.py)
- [tests/unittest/test_litellm_api_key_guard.py](tests/unittest/test_litellm_api_key_guard.py)
- [tests/unittest/test_litellm_reasoning_effort.py](tests/unittest/test_litellm_reasoning_effort.py)

</details>



PR-Agent is designed as a modular, command-driven system that bridges the gap between raw Git data and Large Language Models (LLMs). The architecture follows a pipeline where a request is received, dispatched to a specific tool, processed through a diff-compression engine, and finally handled by an AI abstraction layer.

## System Overview

The following diagram illustrates the high-level flow from a user request to the AI response, mapping system components to their respective code entities.

### Request Flow & Entity Mapping
```mermaid
graph TD
    subgraph "Entrypoints [Natural Language Space]"
        CLI["cli.py"]
        GA["github_action_runner.py"]
        Poll["github_polling.py"]
    end

    subgraph "Orchestration [Code Entity Space]"
        Agent["PRAgent class<br/>(pr_agent/agent/pr_agent.py)"]
        Dispatcher["command2class mapping"]
    end

    subgraph "Logic Layers"
        Tools["PR Tools<br/>(pr_agent/tools/*)"]
        DiffPipe["get_pr_diff<br/>(pr_agent/algo/pr_processing.py)"]
        AIHandler["LiteLLMAIHandler<br/>(pr_agent/algo/ai_handlers/litellm_ai_handler.py)"]
    end

    CLI --> Agent
    GA --> Agent
    Poll --> Agent
    Agent --> Dispatcher
    Dispatcher --> Tools
    Tools --> DiffPipe
    Tools --> AIHandler
    AIHandler --> LLM["External LLM (OpenAI, Anthropic, etc.)"]
```
**Sources:** [pr_agent/agent/pr_agent.py:24-50](), [pr_agent/cli.py:69-105](), [pr_agent/servers/github_action_runner.py:33-140](), [pr_agent/algo/pr_processing.py:38-43]()

---

## Major Subsystems

### 1. Agent Orchestrator & Entrypoints
The `PRAgent` class serves as the central dispatcher. It receives a PR URL and a command string, validates the arguments using `CliArgs`, and maps the command to the appropriate tool class using the `command2class` dictionary [pr_agent/agent/pr_agent.py:24-44]().

*   **Entrypoints:** PR-Agent can be invoked via CLI [pr_agent/cli.py](), as a GitHub Action [pr_agent/servers/github_action_runner.py](), or through a polling daemon [pr_agent/servers/github_polling.py]().
*   **Localization:** The orchestrator automatically injects language-specific instructions into the prompts based on the `response_language` setting [pr_agent/agent/pr_agent.py:79-99]().

For details, see [PRAgent Orchestrator & Entrypoints](#2.1).

### 2. Diff Processing Pipeline
Before sending code to an LLM, PR-Agent must transform raw Git diffs into a structured, token-efficient format. This layer, primarily located in `pr_agent/algo/pr_processing.py` and `pr_agent/algo/git_patch_processing.py`, handles:
*   **PR Compression:** `pr_generate_compressed_diff` implements strategies to fit large PRs into LLM context windows [pr_agent/algo/pr_processing.py:81-82]().
*   **Hunk Formatting:** `extend_patch` and `decouple_and_convert_to_hunks_with_lines_numbers` convert standard diffs into the custom format used by the tools [pr_agent/algo/git_patch_processing.py:16-17]().
*   **Token Budgeting:** `get_max_tokens` and `clip_tokens` are used to manage the `MAX_TOKENS` registry for various models [pr_agent/algo/pr_processing.py:15](), [pr_agent/algo/__init__.py:1-130]().

For details, see [Diff Processing Pipeline](#2.2).

### 3. AI Handler Layer
The system interacts with AI providers through an abstraction layer defined by `BaseAiHandler` [pr_agent/agent/pr_agent.py:4](). The primary implementation is `LiteLLMAIHandler`, which leverages the LiteLLM library to support dozens of providers (OpenAI, Anthropic, Cohere, etc.) with a unified interface [pr_agent/algo/ai_handlers/litellm_ai_handler.py:30](). It manages model-specific quirks like `STREAMING_REQUIRED_MODELS` and `SUPPORT_REASONING_EFFORT_MODELS` [pr_agent/algo/ai_handlers/litellm_ai_handler.py:13-17]().

For details, see [AI Handler Layer](#2.3).

### 4. Utility & Parsing Layer
A collection of algorithmic utilities in `pr_agent/algo/utils.py` handles the "messy" parts of AI interaction:
*   **Parsing:** Fallback strategies for handling LLM output errors in YAML or JSON.
*   **Markdown:** Formatting tool outputs for Git provider comments.
*   **Token Management:** `get_max_tokens` resolves the context window for the active model [pr_agent/algo/utils.py:15]().

For details, see [Utility & Parsing Layer](#2.4).

---

## Core Component Interaction

The diagram below shows how a specific tool (e.g., `PRReviewer`) coordinates between the Git Provider and the AI Handler.

### Tool Execution Sequence
```mermaid
sequenceDiagram
    participant E as Entrypoint (CLI/Action)
    participant A as PRAgent
    participant T as Tool (e.g., PRReviewer)
    participant G as GitProvider
    participant AI as LiteLLMAIHandler

    E->>A: handle_request(url, "review")
    A->>T: run()
    T->>G: get_diff_files()
    G-->>T: List[FilePatchInfo]
    T->>T: get_pr_diff() (Compression & Formatting)
    T->>AI: chat_completion(prompt)
    AI-->>T: AI Response (YAML/JSON)
    T->>T: parse_and_format()
    T->>G: publish_comment()
```
**Sources:** [pr_agent/agent/pr_agent.py:106-119](), [pr_agent/algo/pr_processing.py:54](), [pr_agent/algo/ai_handlers/litellm_ai_handler.py:30]()

### File-Level Architecture Map

| Layer | Key Files / Classes | Responsibility |
| :--- | :--- | :--- |
| **Orchestration** | `PRAgent` [pr_agent/agent/pr_agent.py:50]() | Dispatching, settings overrides, localization. |
| **Entrypoints** | `cli.py`, `github_action_runner.py` | Environment setup, input parsing. |
| **Tools** | `PRReviewer`, `PRDescription`, `PRCodeSuggestions` | Tool-specific logic and prompt construction. |
| **AI Abstraction** | `LiteLLMAIHandler` [pr_agent/algo/ai_handlers/litellm_ai_handler.py:30]() | Provider communication, retries, token limits. |
| **Diff Logic** | `pr_processing.py` [pr_agent/algo/pr_processing.py]() | Diff retrieval, compression, and hunk extension. |
| **Git Interface** | `GitProvider` [pr_agent/algo/pr_processing.py:17]() | Abstracting GitHub, GitLab, Bitbucket, etc. |

**Sources:** [pr_agent/agent/pr_agent.py:11-22](), [pr_agent/cli.py:5-8](), [pr_agent/servers/github_action_runner.py:6-14]()

---

