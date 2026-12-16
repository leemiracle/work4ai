<!-- source: DeepWiki mcp.deepwiki.com · repo linshenkx/prompt-optimizer · page 2 Core Services Layer · fetched 2026-11-19 -->

# Core Services Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/index.ts](packages/core/src/index.ts)
- [packages/core/src/services/adapters/index.ts](packages/core/src/services/adapters/index.ts)
- [packages/core/src/services/compare/errors.ts](packages/core/src/services/compare/errors.ts)
- [packages/core/src/services/compare/index.ts](packages/core/src/services/compare/index.ts)
- [packages/core/src/services/compare/types.ts](packages/core/src/services/compare/types.ts)
- [packages/core/src/services/evaluation/errors.ts](packages/core/src/services/evaluation/errors.ts)
- [packages/core/src/services/history/errors.ts](packages/core/src/services/history/errors.ts)
- [packages/core/src/services/llm/errors.ts](packages/core/src/services/llm/errors.ts)
- [packages/core/src/services/model/errors.ts](packages/core/src/services/model/errors.ts)
- [packages/core/src/services/model/manager.ts](packages/core/src/services/model/manager.ts)
- [packages/core/src/services/model/types.ts](packages/core/src/services/model/types.ts)
- [packages/core/src/services/prompt/factory.ts](packages/core/src/services/prompt/factory.ts)
- [packages/core/src/services/shared/index.ts](packages/core/src/services/shared/index.ts)
- [packages/core/tests/unit/model/manager.test.ts](packages/core/tests/unit/model/manager.test.ts)
- [packages/ui/src/components/HistoryDrawer.vue](packages/ui/src/components/HistoryDrawer.vue)
- [packages/ui/src/components/Modal.vue](packages/ui/src/components/Modal.vue)
- [packages/ui/src/components/ModelManager.vue](packages/ui/src/components/ModelManager.vue)
- [packages/ui/src/components/TemplateManager.vue](packages/ui/src/components/TemplateManager.vue)
- [packages/ui/src/components/TemplateSelect.vue](packages/ui/src/components/TemplateSelect.vue)

</details>



The `@prompt-optimizer/core` package (located at `packages/core/`) implements all business logic for the Prompt Optimizer application. It provides platform-independent services for LLM interactions, prompt optimization, template management, history tracking, and data persistence. This package employs a service-oriented design with dependency injection, maintaining a strict separation of storage, configuration, and business logic. It is designed to be consumed by various frontends (Web, Electron, Chrome Extension) and servers (MCP Server).

## Package Structure

```
packages/core/
├── src/
│   ├── services/          # Core business logic services
│   │   ├── llm/          # LLM service and provider adapters [packages/core/src/services/llm/]()
│   │   ├── model/        # Model configuration management [packages/core/src/services/model/]()
│   │   ├── template/     # Template system [packages/core/src/services/template/]()
│   │   ├── prompt/       # Prompt optimization orchestration [packages/core/src/services/prompt/]()
│   │   ├── history/      # Version control and history [packages/core/src/services/history/]()
│   │   ├── storage/      # Storage abstraction layer [packages/core/src/services/storage/]()
│   │   ├── evaluation/   # Evaluation system [packages/core/src/services/evaluation/]()
│   │   ├── image/        # Image generation services [packages/core/src/services/image/]()
│   │   ├── image-model/  # Image model configuration [packages/core/src/services/image-model/]()
│   │   ├── prompt-model/ # Standardized prompt domain models [packages/core/src/services/prompt-model/]()
│   │   └── data/         # Data import/export orchestration [packages/core/src/services/data/]()
│   ├── utils/            # Shared utilities (environment, IPC) [packages/core/src/utils/]()
│   ├── constants/        # Error codes, storage keys [packages/core/src/constants/storage-keys.ts]()
│   └── index.ts          # Package exports [packages/core/src/index.ts]()
└── tests/                # Unit and integration tests [packages/core/tests/]()
```

Sources: [packages/core/src/index.ts:1-175](), [packages/core/src/services/model/manager.ts:30-44]()

## Service Architecture

### Service Dependency Graph

The core services follow a layered architecture where higher-level orchestrators depend on specialized business logic services. This design allows the MCP server and UI layer to reuse the same backend logic by instantiating core services through dependency injection.

Diagram Title: "Core Services Dependency Injection Architecture"
```mermaid
graph TB
    subgraph "OrchestrationLayer"
        PromptService["PromptService"]
        DataManager["DataManager"]
        EvaluationService["EvaluationService"]
    end
    
    subgraph "BusinessLogicLayer"
        LLMService["LLMService"]
        TemplateManager["TemplateManager"]
        HistoryManager["HistoryManager"]
        ModelManager["ModelManager"]
        ImageModelManager["ImageModelManager"]
    end
    
    subgraph "AdapterAndRegistryLayer"
        TextAdapterRegistry["TextAdapterRegistry"]
        StorageAdapter["StorageAdapter"]
    end
    
    subgraph "StorageLayer"
        IStorageProvider["IStorageProvider"]
    end
    
    PromptService --> LLMService
    PromptService --> TemplateManager
    PromptService --> HistoryManager
    PromptService --> ModelManager
    
    LLMService --> TextAdapterRegistry
    LLMService --> ModelManager
    
    DataManager --> ModelManager
    DataManager --> TemplateManager
    DataManager --> HistoryManager
    
    ModelManager --> StorageAdapter
    TemplateManager --> IStorageProvider
    HistoryManager --> StorageAdapter
    StorageAdapter --> IStorageProvider
```
Sources: [packages/core/src/services/model/manager.ts:30-44](), [packages/core/src/index.ts:20-53]()

### Natural Language Space to Code Entity Space Mappings

To bridge conceptual prompt engineering operations with concrete codebase implementations, the core services map natural language workflows directly to service classes and adapter structures.

Diagram Title: "Natural Language to Code Entity Mapping: Prompt & Model Operations"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_Opt[""Prompt Optimization""]
        NL_Model[""Model Configuration""]
        NL_History[""Version Control Chain""]
    end

    subgraph "CodeEntitySpace"
        CE_Prompt["PromptService<br/>packages/core/src/services/prompt/service.ts"]
        CE_Model["ModelManager<br/>packages/core/src/services/model/manager.ts"]
        CE_History["HistoryManager<br/>packages/core/src/services/history/manager.ts"]
    end

    NL_Opt --> CE_Prompt
    NL_Model --> CE_Model
    NL_History --> CE_History
```
Sources: [packages/core/src/services/model/manager.ts:30-44](), [packages/core/src/index.ts:33-151]()

Diagram Title: "Natural Language to Code Entity Mapping: Templates & Storage"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_Template[""Template Management""]
        NL_Storage[""Data Persistence & Storage""]
        NL_Eval[""Prompt Evaluation""]
    end

    subgraph "CodeEntitySpace"
        CE_Template["TemplateManager<br/>packages/core/src/services/template/manager.ts"]
        CE_Storage["StorageAdapter<br/>packages/core/src/services/storage/adapter.ts"]
        CE_Eval["EvaluationService<br/>packages/core/src/services/evaluation/"]
    end

    NL_Template --> CE_Template
    NL_Storage --> CE_Storage
    NL_Eval --> CE_Eval
```
Sources: [packages/core/src/index.ts:20-31](), [packages/core/src/services/model/manager.ts:36-39]()

## Core Sub-Services and Child Pages

### 2.1 Model Configuration Management
`ModelManager` and `ImageModelManager` handle CRUD operations, text/image model config structures (`TextModelConfig`, `ImageModelConfig`), legacy format migration, auto-enablement, and metadata refresh. For details, see [Model Configuration Management](#2.1).
Sources: [packages/core/src/services/model/types.ts:43-75](), [packages/core/src/services/model/manager.ts:30-44]()

### 2.2 LLM Service and Provider Adapters
`LLMService` abstracts underlying provider interactions using an adapter registry pattern (`TextAdapterRegistry`) supporting streaming, tool calls, and reasoning tokens. For details, see [LLM Service and Provider Adapters](#2.2).
Sources: [packages/core/src/index.ts:38-53]()

### 2.3 Template System
`TemplateManager` manages optimization, iteration, and evaluation templates in simple or advanced message-based formats, processed via `TemplateProcessor`. For details, see [Template System](#2.3).
Sources: [packages/core/src/index.ts:20-31]()

### 2.4 Prompt Optimization Service
`PromptService` acts as the primary high-level orchestrator coordinating `LLMService`, `TemplateManager`, and `HistoryManager` for `optimizePrompt`, `iteratePrompt`, and test workflows. For details, see [Prompt Optimization Service](#2.4).
Sources: [packages/core/src/index.ts:146-152]()

### 2.5 History and Version Control
`HistoryManager` manages `PromptRecordChain` version tracking (`v0`, `v1`, `v2...`), chain ID generation, and persistence. For details, see [History and Version Control](#2.5).
Sources: [packages/core/src/index.ts:32-37]()

### 2.6 Variable Management System
Handles the three-tier variable system (global, temporary, predefined), variable extraction, and smart value generation. For details, see [Variable Management System](#2.6).
Sources: [packages/core/src/index.ts:20-31]()

### 2.7 Data Persistence and Storage
Provides abstraction via `IStorageProvider`, `StorageAdapter`, `DexieStorageProvider`, `LocalStorageProvider`, `MemoryStorageProvider`, and `FileStorageProvider` (Electron). For details, see [Data Persistence and Storage](#2.7).
Sources: [packages/core/src/index.ts:128-144]()

### 2.8 Evaluation System
`EvaluationService` supports prompt scoring, improvement suggestions, and comparison sub-systems. For details, see [Evaluation System](#2.8).
Sources: [packages/core/src/index.ts:156-160]()

### 2.9 Favorites and External Prompt Integration
`FavoriteManager` handles category management, reproducibility, and Prompt Garden import integration. For details, see [Favorites and External Prompt Integration](#2.9).
Sources: [packages/core/src/index.ts:1-25]()

### 2.10 Prompt Model Standardization Layer
Normalizes prompt data across workspaces via `PromptContract`, `PromptContent`, and session registries. For details, see [Prompt Model Standardization Layer](#2.10).
Sources: [packages/core/src/index.ts:153-155]()

### 2.11 Image Generation and Understanding Services
`ImageService` coordinates image generation adapters along with input normalization, image understanding, and specific prompt composition templates. For details, see [Image Generation and Understanding Services](#2.11).
Sources: [packages/core/src/index.ts:85-127]()

---

