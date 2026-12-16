<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/data-formulator · page 6 AI and Model System · fetched 2026-11-19 -->

# AI and Model System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/dev-guides/14-model-capability-runtime-degradation.md](docs/dev-guides/14-model-capability-runtime-degradation.md)
- [py-src/data_formulator/agents/agent_code_explanation.py](py-src/data_formulator/agents/agent_code_explanation.py)
- [py-src/data_formulator/agents/client_utils.py](py-src/data_formulator/agents/client_utils.py)
- [py-src/data_formulator/app.py](py-src/data_formulator/app.py)
- [src/views/ModelSelectionDialog.tsx](src/views/ModelSelectionDialog.tsx)
- [tests/backend/agents/test_client_utils.py](tests/backend/agents/test_client_utils.py)

</details>



This document describes the AI and model infrastructure that powers Data Formulator's natural language data transformation capabilities. It covers the LLM client abstraction layer, model configuration, the unified agent architecture, and the utilities for prompt engineering and response parsing.

For information about specific agent implementations, see [Unified Analyst Agent](#6.2). For details on the data transformation execution pipeline, see [Data Transformation Pipeline](#6.3). For configuring LiteLLM provider settings, see [LiteLLM Integration](#6.4).

## Overview

The AI system consists of three layers:

1.  **Model Configuration Layer** - User-facing interface for adding, testing, and selecting LLM models from multiple providers.
2.  **Client Abstraction Layer** - Unified interface via LiteLLM that routes requests to appropriate providers and manages runtime degradation.
3.  **Agent Layer** - Specialized agents (primarily the `AnalystAgent`) that construct prompts, call LLMs, and execute tools.

## Model Configuration System

### Model Configuration Structure

Each model in Data Formulator is represented by a `ModelConfig` object stored in Redux state. The system distinguishes between `globalModels` (pre-configured by the administrator) and user-defined `models`.

| Property | Type | Description |
| :--- | :--- | :--- |
| `id` | string | Unique identifier for the model configuration. |
| `endpoint` | string | Provider name: `openai`, `azure`, `anthropic`, `gemini`, `ollama`. |
| `model` | string | Model identifier (e.g., `gpt-4o`, `claude-3.5-sonnet`). |
| `auth_mode` | string | Authentication strategy, e.g., `api_key` or `azure_identity`. |
| `api_key` | string | API key (masked as `******` in UI if already configured). |

**Sources:** [src/views/ModelSelectionDialog.tsx:8-13](), [src/views/ModelSelectionDialog.tsx:79-100]()

### Model Selection and Testing

The `ModelSelectionDialog` component provides the interface for managing models. Users can test configurations via the `/api/models/test` endpoint, which performs a live completion check.

```mermaid
graph TB
    subgraph "ModelSelectionDialog Component"
        ModelTable["Model Table View"]
        TestBtn["Test Button"]
        Status["Status Indicator"]
    end
    
    subgraph "Redux State (dfSlice)"
        GlobalModels["globalModels"]
        UserModels["models"]
        SelectedModel["selectedModelId"]
        TestedModels["testedModels"]
    end
    
    subgraph "Backend Routes"
        TestRoute["/api/models/test"]
        AzureStatus["/api/local/azure-status"]
    end
    
    ModelTable --> GlobalModels
    ModelTable --> UserModels
    TestBtn --> |"POST"| TestRoute
    TestRoute --> |"Update"| TestedModels
    Status --> TestedModels
```

**Sources:** [src/views/ModelSelectionDialog.tsx:93-172](), [py-src/data_formulator/app.py:103-121]()

## Client and Runtime Degradation

Data Formulator uses a unified `Client` class to interface with LiteLLM. This layer handles provider-specific model prefixing (e.g., adding `ollama/` or `anthropic/`) and normalizes API base URLs.

### Capability Degradation Strategy

The system adopts a "no pre-check" strategy. Instead of checking model capabilities (vision, reasoning) upfront, it attempts the call and handles failures gracefully:
*   **`drop_params=True`**: LiteLLM automatically ignores unsupported parameters like `reasoning_effort` for older models.
*   **Image Degradation**: If a model fails to deserialize images, the client catches the error, strips image blocks from the message, and retries with text only.
*   **Reasoning Tiers**: Agents use `reasoning_effort_for()` to request specific intensity (e.g., `low`, `minimal`), which is mapped to provider-specific settings (like Claude's `thinking` budget).

**Sources:** [py-src/data_formulator/agents/client_utils.py:26-55](), [docs/dev-guides/14-model-capability-runtime-degradation.md:3-48]()

## Unified Agent Architecture

Data Formulator has transitioned to a unified `AnalystAgent` architecture. This agent serves as the central brain, coordinating between visualization, data transformation, and reporting through a tool-calling loop.

### Core Agent Utilities

Agents rely on several utility functions for processing data and LLM responses:
*   **`generate_data_summary`**: Creates a Markdown representation of tables, including schema and sample values, to provide context to the LLM.
*   **`_salvage_tool_calls_from_content`**: A recovery mechanism for weaker models that emit JSON actions in the text content rather than using native tool-calling features.
*   **`inject_language_instruction`**: Injects i18n instructions into system prompts based on the user's selected UI language.

**Sources:** [py-src/data_formulator/agents/client_utils.py:170-200](), [py-src/data_formulator/agents/agent_code_explanation.py:160-176]()

### Specialist Agents

While the `AnalystAgent` handles the main loop, specialized agents perform focused tasks:

| Agent | File | Purpose |
| :--- | :--- | :--- |
| `CodeExplanationAgent` | `agent_code_explanation.py` | Generates LaTeX formulas and natural language summaries for derived fields. |
| `DataCleanAgent` | `agent_data_clean.py` | Handles data extraction from images and unstructured text. |

```mermaid
graph LR
    subgraph "AnalystAgent (Brain)"
        Loop["Tool Calling Loop"]
    end
    
    subgraph "Specialized Agents"
        Explainer["CodeExplanationAgent"]
        Cleaner["DataCleanAgent"]
    end
    
    subgraph "Execution Skills"
        Python["execute_python_script"]
        Vis["visualize"]
        Report["report"]
    end
    
    Loop --> Python
    Loop --> Vis
    Loop --> Report
    Explainer -.-> |"Explains Output"| Python
```

**Sources:** [py-src/data_formulator/agents/agent_code_explanation.py:151-180](), [docs/dev-guides/14-model-capability-runtime-degradation.md:52-68]()

## Detailed Sub-Pages

*   **[Model Configuration and Selection](#6.1)**: Details on provider setup, Azure Identity, and the testing interface.
*   **[Unified Analyst Agent](#6.2)**: Architecture of the tool-calling loop, skills, and the sandbox session.
*   **[Data Transformation Pipeline](#6.3)**: How code is generated, repaired, and executed against DuckDB.
*   **[LiteLLM Integration](#6.4)**: Unified interface details, salvage operations, and i18n prompt injection.

---

