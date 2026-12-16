<!-- source: DeepWiki mcp.deepwiki.com · repo inliver233/Ai-Novel · page 3 LLM Integration Layer · fetched 2026-11-12 -->

# LLM Integration Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routes/llm.py
- backend/app/api/routes/llm_preset.py
- backend/app/api/routes/llm_profiles.py
- backend/app/api/routes/projects.py
- backend/app/core/logging.py
- backend/app/llm/capabilities.py
- backend/app/llm/client.py
- backend/app/schemas/llm_test.py
- backend/app/services/generation_service.py
- backend/requirements.lock.txt
- backend/requirements.txt
- backend/tests/test_llm_client_logging.py
- backend/tests/test_llm_profile_sync_preset_defaults.py
- backend/tests/test_llm_test_endpoint_retry_details.py
- backend/tests/test_logging_setup.py

</details>



The **LLM Integration Layer** is the core subsystem responsible for communicating with Large Language Model providers. It abstracts the complexities of different API protocols (OpenAI, Anthropic, Gemini) into a unified internal interface, manages user credentials via encrypted profiles, and provides a sophisticated prompt engineering engine based on modular blocks.

### System Architecture

The layer is structured into three distinct tiers that bridge high-level writing tasks to low-level network requests:

1.  **Client Abstraction**: A unified calling interface (`call_llm` / `call_llm_stream`) that handles provider dispatching, retry logic, and parameter filtering.
2.  **Configuration Management**: A hierarchy of `LLMProfile` (credentials), `LLMPreset` (project defaults), and `LLMTaskPreset` (task-specific overrides).
3.  **Prompt Engineering**: A block-based assembly system that uses Jinja2 templates to build complex context windows while staying within model token limits.

#### Data Flow: Task to API Call
The following diagram illustrates how a generation request (e.g., "Write Chapter") resolves its configuration and prompts before hitting the network.

**Configuration & Prompt Resolution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["Generation Task (e.g., Write Chapter)"]
        PromptReq["Prompt Template (Jinja2)"]
    end

    subgraph "Code Entity Space"
        Preset["LLMPreset (Project Level)"]
        TaskPreset["LLMTaskPreset (Task Level)"]
        Profile["LLMProfile (User Credentials)"]
        
        Client["call_llm / call_llm_stream"]
        Dispatcher["Provider Dispatcher"]
        
        subgraph "Providers"
            OAI["OpenAI Provider"]
            ANT["Anthropic Provider"]
            GEM["Gemini Provider"]
        end
    end

    Task --> TaskPreset
    TaskPreset -- "Overrides" --> Preset
    Preset -- "Uses ID" --> Profile
    
    Profile -- "API Key / Base URL" --> Client
    TaskPreset -- "Model / Params" --> Client
    PromptReq -- "System/User String" --> Client
    
    Client --> Dispatcher
    Dispatcher --> OAI
    Dispatcher --> ANT
    Dispatcher --> GEM
```
**Sources:** [backend/app/llm/client.py:122-205](), [backend/app/api/routes/llm_profiles.py:67-94](), [backend/app/api/routes/llm_preset.py:74-108]()

---

### 3.1 LLM Client & Provider Abstraction
The system provides a unified interface for both blocking and streaming LLM calls. It supports multiple backends including OpenAI (and compatible APIs), Anthropic, and Google Gemini.

*   **Unified Interface**: Functions like `call_llm` and `call_llm_stream` accept a standard set of parameters and handle the conversion to provider-specific payloads [backend/app/llm/client.py:84-110]().
*   **Parameter Filtering**: Since providers support different hyperparameters (e.g., `top_k` for Gemini/Anthropic vs `presence_penalty` for OpenAI), the client automatically filters unsupported keys to prevent API errors [backend/app/llm/client.py:17-41]().
*   **Resilience**: Implements automatic retry logic with exponential backoff for retryable errors (e.g., rate limits, timeouts) [backend/app/api/routes/llm.py:93-147]().
*   **Security**: All logs are passed through a redaction engine that masks API keys and sensitive tokens using regex patterns [backend/app/core/logging.py:128-141]().

For details, see [LLM Client & Provider Abstraction](#3.1)

---

### 3.2 LLM Profiles, Presets & Task Modules
Configuration is managed through a tiered system to balance global ease-of-use with granular control.

| Entity | Scope | Purpose |
| :--- | :--- | :--- |
| **LLMProfile** | User | Stores encrypted API keys, base URLs, and default provider settings [backend/app/models/llm_profile.py](). |
| **LLMPreset** | Project | Defines the default model and parameters for an entire project [backend/app/models/llm_preset.py](). |
| **LLMTaskPreset** | Task | Overrides settings for specific tasks (e.g., using a cheaper model for "Outline" but a premium one for "Chapter Write") [backend/app/models/llm_task_preset.py](). |

*   **Encryption**: API keys are encrypted at rest using `SECRET_ENCRYPTION_KEY` [backend/app/api/routes/llm_profiles.py:128-135]().
*   **Synchronization**: Updating a Profile can automatically propagate changes (like base URL or model) to all bound Project Presets [backend/app/api/routes/llm_profiles.py:67-94]().
*   **Capability Registry**: The system normalizes `max_tokens` and context window limits based on the detected model to ensure prompts don't exceed provider constraints [backend/app/llm/capabilities.py:18-38]().

For details, see [LLM Profiles, Presets & Task Modules](#3.2)

---

### 3.3 Prompt Presets & Prompt Engineering
The "Prompt Studio" architecture allows for complex, context-aware prompt generation without hardcoding strings in the backend logic.

*   **Block-Based Assembly**: Prompts are composed of `PromptBlock` entities, which can be shared across different presets.
*   **Jinja2 Templating**: Supports dynamic variable injection (e.g., `{{ chapter_title }}`, `{{ world_settings }}`) for rich context [backend/app/services/prompt_presets.py]().
*   **Budgeting & Enforcement**: The system calculates the token cost of each block and can "audit" or "enforce" limits, ensuring the most important information (like the current scene) is prioritized over less critical context (like distant world-building entries).

**Prompt Component Mapping**
```mermaid
classDiagram
    class PromptPreset {
        +String name
        +String active_for_task
        +List blocks
    }
    class PromptBlock {
        +String identifier
        +String template_content
        +Int priority_rank
        +Int injection_order
    }
    class JinjaRenderer {
        +render(template, context)
    }
    PromptPreset "1" *-- "many" PromptBlock : contains
    PromptBlock ..> JinjaRenderer : processed by
```
**Sources:** [backend/app/services/prompt_presets.py](), [backend/app/api/routes/llm_profiles.py:15-28]()

For details, see [Prompt Presets & Prompt Engineering](#3.3)

---

