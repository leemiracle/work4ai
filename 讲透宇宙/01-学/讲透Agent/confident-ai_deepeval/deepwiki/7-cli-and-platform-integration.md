<!-- source: DeepWiki mcp.deepwiki.com · repo confident-ai/deepeval · page 7 CLI and Platform Integration · fetched 2026-11-13 -->

# CLI and Platform Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepeval/cli/main.py](deepeval/cli/main.py)
- [deepeval/cli/server.py](deepeval/cli/server.py)
- [deepeval/cli/utils.py](deepeval/cli/utils.py)
- [deepeval/confident/api.py](deepeval/confident/api.py)
- [deepeval/key_handler.py](deepeval/key_handler.py)
- [deepeval/metrics/utils.py](deepeval/metrics/utils.py)
- [deepeval/models/__init__.py](deepeval/models/__init__.py)
- [deepeval/models/llms/__init__.py](deepeval/models/llms/__init__.py)
- [deepeval/prompt/__init__.py](deepeval/prompt/__init__.py)
- [deepeval/prompt/api.py](deepeval/prompt/api.py)
- [deepeval/prompt/prompt.py](deepeval/prompt/prompt.py)
- [deepeval/prompt/utils.py](deepeval/prompt/utils.py)
- [tests/test_confident/test_prompt.py](tests/test_confident/test_prompt.py)
- [tests/test_core/test_prompts/test_interpolation.py](tests/test_core/test_prompts/test_interpolation.py)

</details>



This document provides an overview of DeepEval's integration layers: the command-line interface (CLI), the Confident AI platform, and the pytest plugin. These components enable users to configure model providers, execute evaluations at scale, manage prompts, and synchronize results with a centralized cloud dashboard.

For detailed information about specific components, see:
- [DeepEval CLI](#7.1) — Document all CLI commands including login, settings, provider configuration, test execution, and the `deepeval inspect` TUI for browsing saved test runs.
- [Confident AI Platform](#7.2) — Explain cloud integration, dataset sync, trace upload, test run visualization, prompt management, and API endpoints.
- [Pytest Plugin](#7.3) — Document pytest integration, hooks, test discovery, and running evaluations via pytest.

## System Overview

DeepEval provides three primary integration points for running evaluations and managing results:

1.  **CLI (Command-Line Interface)**: The `deepeval` command provides sub-commands for authentication, provider configuration, test execution, prompt management, and local inspection.
2.  **Confident AI Platform**: A cloud-based service for storing `TestRun` data, datasets, traces, and managing versioned `Prompt` objects.
3.  **Pytest Plugin**: Hooks into the pytest lifecycle to enable `deepeval test run` and automatic discovery of evaluation test cases.

**Integration Architecture**

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["deepeval CLI [deepeval/cli/main.py:app]"]
        TUI["deepeval inspect TUI [deepeval/cli/inspect.py]"]
    end
    
    subgraph "CLI Commands"
        AuthCmds["login/logout [deepeval/cli/main.py:217]"]
        ProviderCmds["set-*/unset-* [deepeval/cli/main.py:163]"]
        PromptCmds["prompt push/pull [deepeval/prompt/prompt.py:270]"]
    end
    
    subgraph "Execution & Management"
        TRM["global_test_run_manager [deepeval/test_run/test_run.py:44]"]
        PromptObj["Prompt Class [deepeval/prompt/prompt.py:118]"]
    end
    
    subgraph "Cloud Integration"
        ApiClient["Api [deepeval/confident/api.py:168]"]
        Endpoints["Endpoints Enum [deepeval/confident/api.py:125]"]
    end
    
    CLI --> AuthCmds
    CLI --> ProviderCmds
    CLI --> PromptCmds
    CLI --> TUI
    
    PromptCmds --> PromptObj
    PromptObj --> ApiClient
    TRM --> ApiClient
    ApiClient --> Endpoints
```

Sources: [deepeval/cli/main.py:66-70](), [deepeval/confident/api.py:125-148](), [deepeval/prompt/prompt.py:118-164]()

## CLI and Configuration Management

The CLI application is built using `typer` [deepeval/cli/main.py:66]() and manages the lifecycle of local configuration and remote authentication.

### Authentication and Regional Support
DeepEval supports multiple data regions (US, EU, AU) to comply with data residency requirements. The region can be set via `deepeval set-confident-region` [deepeval/cli/main.py:163]() and is persisted in the `Settings` [deepeval/cli/main.py:192-194](). The `Api` client automatically determines the correct base URL by checking the regional setting or inferring it from the API key prefix (e.g., `confident_eu_...`) [deepeval/confident/api.py:31-77]().

### Provider Configuration
The CLI provides commands to configure various LLM providers such as `GPTModel`, `AnthropicModel`, and `OllamaModel` [deepeval/models/llms/__init__.py:1-14]().
- **Secrets Management**: API keys are considered sensitive and are never written to the local JSON store [deepeval/cli/main.py:8-11](). They are persisted to `.env.local` if the `--save` flag is used [deepeval/cli/main.py:218-223]().
- **Non-Secrets**: Model names, endpoints, and deployment configurations are stored in the hidden `.deepeval` directory [deepeval/cli/main.py:6-7]().

Sources: [deepeval/cli/main.py:1-16](), [deepeval/confident/api.py:54-77](), [deepeval/key_handler.py:190-202]()

## Confident AI Platform Integration

Integration with Confident AI is facilitated by the `Api` class [deepeval/confident/api.py:168](), which implements standard HTTP methods with built-in retry logic [deepeval/confident/api.py:187-191]().

### Prompt Management
DeepEval includes a robust prompt management system via the `Prompt` class [deepeval/prompt/prompt.py:118]().
- **Versioning**: Prompts are versioned and can be pulled by `hash`, `version` string, or `label` [deepeval/prompt/prompt.py:184-196]().
- **Interpolation**: Supports multiple formats including `FSTRING`, `MUSTACHE`, and `JINJA` [deepeval/prompt/api.py:165-171]().
- **Polling**: The system can background-poll the Confident AI platform to automatically refresh prompt templates when they are updated in the UI [deepeval/prompt/prompt.py:67-87]().

### Code Entity Space Mapping

| System Concept | Code Entity | File Path |
| :--- | :--- | :--- |
| CLI Entry Point | `app = typer.Typer()` | [deepeval/cli/main.py:66]() |
| Platform API Client | `class Api` | [deepeval/confident/api.py:168]() |
| Prompt Management | `class Prompt` | [deepeval/prompt/prompt.py:118]() |
| Model Settings | `class ModelSettings` | [deepeval/prompt/api.py:50]() |
| Regional Regions | `class Regions(Enum)` | [deepeval/cli/main.py:72]() |

Sources: [deepeval/prompt/prompt.py:118-164](), [deepeval/confident/api.py:168-185](), [deepeval/prompt/api.py:50-89]()

## Pytest Plugin and Test Discovery

The `deepeval` CLI includes a `test` sub-command that acts as a wrapper around `pytest` to discover and run evaluation test cases.

### Execution Flow
1.  **Discovery**: The CLI invokes `pytest` to discover files containing `LLMTestCase` or `ConversationalTestCase` definitions.
2.  **Plugin Hooks**: The plugin manages the `global_test_run_manager` to aggregate results across multiple test files.
3.  **Result Capture**: Metrics calculated during `assert_test` or `evaluate` are captured and associated with the current `TestRun`.
4.  **TUI Inspection**: Users can use `deepeval inspect` [deepeval/cli/main.py:69]() to browse the results of the latest test runs locally before or after uploading to the cloud.

Sources: [deepeval/cli/main.py:67-69](), [deepeval/metrics/utils.py:61-70](), [deepeval/test_run/test_run.py:42-45]()

---

