<!-- source: DeepWiki mcp.deepwiki.com · repo ConardLi/easy-dataset · page 6 Configuration & Settings · fetched 2026-11-19 -->

# Configuration & Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/projects/[projectId]/model-config/route.js](app/api/projects/[projectId]/model-config/route.js)
- [app/api/projects/[projectId]/tasks/route.js](app/api/projects/[projectId]/tasks/route.js)
- [app/projects/[projectId]/settings/page.js](app/projects/[projectId]/settings/page.js)
- [components/Navbar/ActionButtons.js](components/Navbar/ActionButtons.js)
- [components/settings/BasicSettings.js](components/settings/BasicSettings.js)
- [components/settings/ModelSettings.js](components/settings/ModelSettings.js)
- [hooks/useSnackbar.js](hooks/useSnackbar.js)
- [lib/llm/prompts/addLabel.js](lib/llm/prompts/addLabel.js)
- [lib/llm/prompts/answer.js](lib/llm/prompts/answer.js)
- [lib/llm/prompts/label.js](lib/llm/prompts/label.js)
- [lib/llm/prompts/newAnswer.js](lib/llm/prompts/newAnswer.js)
- [lib/llm/prompts/optimizeCot.js](lib/llm/prompts/optimizeCot.js)
- [lib/llm/prompts/question.js](lib/llm/prompts/question.js)

</details>



This document provides an overview of the configuration and settings system in Easy Dataset. The application utilizes a combination of project-level task configurations, global model provider settings, and customizable prompts to control the behavior of the data processing pipeline.

For detailed information on specific areas, please refer to the child pages:
- [Task Settings](#6.1) — Detailed text splitting, question generation, and PDF processing parameters.
- [Model Configuration](#6.2) — Managing LLM providers, API keys, and model-specific parameters.
- [Custom Prompts](#6.3) — Overriding default system prompts for different languages and tasks.

## Settings Architecture Overview

The configuration system is split between database-backed records (for model configurations and project metadata) and file-based storage for task-specific parameters. The main entry point for these settings is the `SettingsPage` which organizes configuration into four tabs: `BASIC`, `MODEL`, `TASK`, and `PROMPTS` [app/projects/[projectId]/settings/page.js:15-20]().

### Configuration Flow Diagram

```mermaid
graph TD
    subgraph "Frontend UI [components/settings/]"
        BasicSettings["BasicSettings.js"]
        ModelSettings["ModelSettings.js"]
        TaskSettings["TaskSettings.js"]
        PromptSettings["PromptSettings.js"]
    end
    
    subgraph "API Layer [app/api/projects/]"
        ProjectAPI["/[projectId]/route.js"]
        ModelAPI["/[projectId]/model-config/route.js"]
        TaskAPI["/[projectId]/tasks/route.js"]
    end
    
    subgraph "Persistence"
        SQLite["SQLite (via Prisma)"]
        TaskJSON["task-config.json"]
    end

    BasicSettings --> ProjectAPI
    ModelSettings --> ModelAPI
    TaskSettings --> TaskAPI
    PromptSettings --> TaskAPI
    
    ProjectAPI --> SQLite
    ModelAPI --> SQLite
    TaskAPI --> TaskJSON
    TaskAPI --> SQLite
```
**Sources:** [app/projects/[projectId]/settings/page.js:9-20](), [components/settings/ModelSettings.js:151-162](), [app/api/projects/[projectId]/tasks/route.js:96-100](), [components/settings/BasicSettings.js:52-63]()

## Basic Project Settings

Basic settings allow for the modification of project metadata. While the Project ID is immutable once created, the name and description can be updated via the `BasicSettings` component [components/settings/BasicSettings.js:8-14]().

- **Project ID**: A unique identifier used for directory naming and database relations [components/settings/BasicSettings.js:93-100]().
- **Name/Description**: User-defined labels for project organization [components/settings/BasicSettings.js:101-121]().

**Sources:** [components/settings/BasicSettings.js:42-49](), [components/settings/BasicSettings.js:93-100]()

## Model Configuration

Easy Dataset supports a wide range of LLM providers. Configurations are managed at the project level, allowing different projects to use different models or API keys. The system handles endpoint normalization, such as removing `/chat/completions` suffixes automatically [app/api/projects/[projectId]/model-config/route.js:7-16]().

### Model Entity Mapping

```mermaid
graph LR
    subgraph "Model Configuration Space"
        ModelConfigForm["modelConfigForm (State)"]
        ModelSettingsComp["ModelSettings Component"]
    end

    subgraph "Code Entity Space"
        DB_ModelConfig["Table: ModelConfig"]
        API_Providers["/api/llm/providers"]
        LLM_Client["LLMClient Class"]
        DEFAULT_MODEL["DEFAULT_MODEL_SETTINGS"]
    end

    ModelSettingsComp -- "manages" --> ModelConfigForm
    ModelConfigForm -- "persists to" --> DB_ModelConfig
    ModelSettingsComp -- "fetches from" --> API_Providers
    DB_ModelConfig -- "uses defaults" --> DEFAULT_MODEL
    DB_ModelConfig -- "instantiates" --> LLM_Client
```
**Sources:** [components/settings/ModelSettings.js:66-80](), [app/api/projects/[projectId]/model-config/route.js:19-57](), [app/api/projects/[projectId]/model-config/route.js:2-3]()

### Key Model Settings
- **Endpoint & API Key**: Connection details for providers. Ollama is treated uniquely as it often does not require an API key [components/settings/ModelSettings.js:90-93]().
- **Parameters**: `temperature`, `maxTokens`, `topP`, and `topK` [components/settings/ModelSettings.js:75-78]().
- **Validation**: `maxTokens` must be a positive integer [app/api/projects/[projectId]/model-config/route.js:91-95]().

For details, see [Model Configuration](#6.2).

**Sources:** [components/settings/ModelSettings.js:66-80](), [app/api/projects/[projectId]/model-config/route.js:85-95]()

## Task Settings

Task settings define how documents are ingested and processed. These are persisted in a `task-config.json` file within the project's filesystem root [app/api/projects/[projectId]/tasks/route.js:96-100]().

- **Text Splitting**: Strategies for breaking down large documents into chunks.
- **Question Generation**: Parameters governing how many questions to generate per chunk.
- **Language**: Default language for tasks (e.g., `zh-CN`, `en`) [app/api/projects/[projectId]/tasks/route.js:135]().

For details, see [Task Settings](#6.1).

**Sources:** [app/api/projects/[projectId]/tasks/route.js:68-107](), [app/api/projects/[projectId]/tasks/route.js:128-141]()

## Custom Prompts

The system utilizes a template-based prompt management layer. Prompts are localized and can be overridden at the project level to specialize the AI's behavior for specific domains.

| Task Area | Prompt Entity | Role |
| :--- | :--- | :--- |
| **Question Gen** | `QUESTION_PROMPT` | Extracting questions from text chunks [lib/llm/prompts/question.js:3-50]() |
| **Answer Gen** | `ANSWER_PROMPT` | Generating grounded answers [lib/llm/prompts/answer.js:4-39]() |
| **Domain Tree** | `LABEL_PROMPT` | Building hierarchical taxonomies [lib/llm/prompts/label.js:3-57]() |
| **Optimization** | `NEW_ANSWER_PROMPT` | Refining answers based on user feedback [lib/llm/prompts/newAnswer.js:3-39]() |
| **COT** | `OPTIMIZE_COT_PROMPT` | Cleaning Chain-of-Thought reasoning [lib/llm/prompts/optimizeCot.js:3-34]() |

For details, see [Custom Prompts](#6.3).

**Sources:** [lib/llm/prompts/question.js:3-50](), [lib/llm/prompts/answer.js:4-39](), [lib/llm/prompts/label.js:3-57](), [lib/llm/prompts/newAnswer.js:3-39]()

---

