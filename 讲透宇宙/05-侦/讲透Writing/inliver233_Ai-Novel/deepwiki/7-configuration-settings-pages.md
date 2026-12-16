<!-- source: DeepWiki mcp.deepwiki.com · repo inliver233/Ai-Novel · page 7 Configuration & Settings Pages · fetched 2026-11-12 -->

# Configuration & Settings Pages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/pages/PromptsPage.tsx
- frontend/src/pages/SettingsPage.tsx
- frontend/src/pages/prompts/PromptsVectorRagSection.tsx
- frontend/src/pages/prompts/llmApiError.test.ts
- frontend/src/pages/prompts/llmApiError.ts
- frontend/src/pages/prompts/promptsCopy.test.ts
- frontend/src/pages/prompts/promptsCopy.ts
- frontend/src/pages/prompts/usePromptsPageState.ts
- frontend/src/pages/settings/SettingsCoreSections.tsx
- frontend/src/pages/settings/SettingsFeatureDefaultsSection.tsx

</details>



The configuration interface in Ai-Novel provides users with granular control over the Large Language Model (LLM) orchestration, retrieval-augmented generation (RAG) parameters, and project-level creative constraints. These settings are primarily managed through two main interfaces: the **Prompts Page** (focusing on model connectivity and RAG) and the **Settings Page** (focusing on project metadata and automation).

## Overview of Configuration Modules

The configuration system is divided into functional modules that govern how the AI interacts with the project data. The frontend utilizes specialized hooks like `usePromptsPageState` and `useSettingsPageState` to manage the complex state of these forms, including dirty checking and unsaved changes guards [frontend/src/pages/prompts/usePromptsPageState.ts:85-160](), [frontend/src/pages/SettingsPage.tsx:114-141]().

### LLM & Prompt Configuration
The system distinguishes between a **Main Module** (default model for all tasks) and **Task Modules** (specific overrides for tasks like "Chapter Generation" or "Outline Planning").
*   **LLM Profiles**: User-level credentials and API keys [frontend/src/pages/prompts/usePromptsPageState.ts:104-106]().
*   **LLM Presets**: Project-level configurations that link a project to specific profiles and parameters [frontend/src/pages/prompts/usePromptsPageState.ts:108-112]().
*   **Prompt Studio**: A specialized editor for fine-tuning the block-based prompt templates used by the backend [frontend/src/pages/PromptsPage.tsx:88-98]().

For details, see [Prompts Page & LLM Preset Panel](#7.1).

### Project & RAG Settings
Project-specific settings control the "Creative DNA" of the novel and the technical behavior of the knowledge retrieval system.
*   **Core Settings**: Metadata such as `genre`, `logline`, and creative guides (`world_setting`, `style_guide`) [frontend/src/pages/settings/SettingsCoreSections.tsx:85-154]().
*   **Vector RAG**: Configuration for embeddings and reranking, including provider selection and top-k filtering [frontend/src/pages/prompts/PromptsVectorRagSection.tsx:108-127]().
*   **Automation**: Toggles for `auto_update_worldbook_enabled`, `auto_update_characters_enabled`, and other background tasks that trigger upon chapter completion [frontend/src/pages/settings/SettingsCoreSections.tsx:174-193]().

For details, see [Settings Page & Project Configuration](#7.2).

## System Configuration Mapping

The following diagram illustrates how the frontend configuration components map to backend entities and the flow of settings data.

**Configuration Entity Mapping**
```mermaid
graph TD
    subgraph "Frontend UI (React)"
        PP["PromptsPage"]
        SP["SettingsPage"]
        LPP["LlmPresetPanel"]
        VRS["PromptsVectorRagSection"]
    end

    subgraph "Code Entities (Frontend)"
        UPPS["usePromptsPageState"]
        USPS["useSettingsPageState"]
        DLM["deriveLlmModuleAccessState"]
    end

    subgraph "Backend API & Models"
        LMP["LLMPreset Model"]
        LTP["LLMTaskPreset Model"]
        PS["ProjectSettings Model"]
        API_P["/api/projects/{id}/llm_preset"]
        API_S["/api/projects/{id}/settings"]
    end

    PP --> UPPS
    SP --> USPS
    UPPS --> LPP
    UPPS --> VRS
    LPP -- "saves to" --> API_P
    VRS -- "saves to" --> API_S
    API_P -- "persists" --> LMP
    API_P -- "persists" --> LTP
    API_S -- "persists" --> PS
    UPPS -- "logic" --> DLM
```
Sources: [frontend/src/pages/PromptsPage.tsx:66-105](), [frontend/src/pages/SettingsPage.tsx:114-141](), [frontend/src/pages/prompts/usePromptsPageState.ts:160-200](), [frontend/src/components/prompts/llmConnectionState.ts:6]().

## Connectivity & Validation

The configuration interface includes built-in "Dry Run" capabilities to validate connectivity before starting expensive generation tasks. This is particularly important for Vector RAG and LLM providers.

| Feature | Validation Mechanism | Code Reference |
| :--- | :--- | :--- |
| **LLM Connection** | Tests model list fetching and basic completion | [frontend/src/pages/prompts/usePromptsPageState.ts:98-101]() |
| **Embedding** | Validates API key and model against the vector provider | [frontend/src/pages/prompts/PromptsVectorRagSection.tsx:143-147]() |
| **Rerank** | Tests the reranking pipeline (e.g., Cohere, Jina) | [frontend/src/pages/prompts/PromptsVectorRagSection.tsx:148-162]() |
| **Error Handling** | Formats upstream LLM errors (e.g., `LLM_BAD_REQUEST`) | [frontend/src/pages/prompts/llmApiError.ts:3-54]() |

**LLM Validation Flow**
```mermaid
sequenceDiagram
    participant UI as LlmPresetPanel
    participant Hook as usePromptsPageState
    participant Client as apiClient
    participant Srv as LLM Provider

    UI->>Hook: onRunTest()
    Hook->>Client: apiJson("/api/llm_test")
    Client->>Srv: Request Completion
    Srv-->>Client: 400 Bad Request (Invalid Model)
    Client-->>Hook: ApiError (LLM_BAD_REQUEST)
    Hook->>Hook: formatLlmTestApiError(err)
    Hook-->>UI: Display "请求参数有误..."
```
Sources: [frontend/src/pages/prompts/usePromptsPageState.ts:155-156](), [frontend/src/pages/prompts/llmApiError.ts:45-48](), [frontend/src/pages/prompts/llmApiError.test.ts:17-35]().

## Child Pages

*   **[Prompts Page & LLM Preset Panel](#7.1)**: Detailed breakdown of the multi-module LLM configuration, thinking budget settings, and provider-specific parameter mapping.
*   **[Settings Page & Project Configuration](#7.2)**: Deep dive into project metadata, RBAC member management, and the query preprocessing pipeline for RAG.
*   **[Prompt Studio & Template Editor](#7.3)**: Technical guide to the block-based prompt editor, Jinja2 template strings, and the prompt preview system.

---

