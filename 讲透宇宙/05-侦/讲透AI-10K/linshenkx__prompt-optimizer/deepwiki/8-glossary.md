<!-- source: DeepWiki mcp.deepwiki.com · repo linshenkx/prompt-optimizer · page 8 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/user/README.md](docs/user/README.md)
- [docs/user/context-mode.md](docs/user/context-mode.md)
- [docs/user/context-mode_en.md](docs/user/context-mode_en.md)
- [docs/user/deployment/cloudflare-pages.md](docs/user/deployment/cloudflare-pages.md)
- [docs/user/deployment/cloudflare-pages_en.md](docs/user/deployment/cloudflare-pages_en.md)
- [docs/user/deployment/vercel.md](docs/user/deployment/vercel.md)
- [docs/user/deployment/vercel_en.md](docs/user/deployment/vercel_en.md)
- [mkdocs/docs/en/deployment/web.md](mkdocs/docs/en/deployment/web.md)
- [mkdocs/docs/zh/deployment/web.md](mkdocs/docs/zh/deployment/web.md)
- [packages/core/src/services/adapters/index.ts](packages/core/src/services/adapters/index.ts)
- [packages/core/src/services/compare/errors.ts](packages/core/src/services/compare/errors.ts)
- [packages/core/src/services/compare/index.ts](packages/core/src/services/compare/index.ts)
- [packages/core/src/services/compare/types.ts](packages/core/src/services/compare/types.ts)
- [packages/core/src/services/evaluation/errors.ts](packages/core/src/services/evaluation/errors.ts)
- [packages/core/src/services/history/errors.ts](packages/core/src/services/history/errors.ts)
- [packages/core/src/services/llm/errors.ts](packages/core/src/services/llm/errors.ts)
- [packages/core/src/services/model/errors.ts](packages/core/src/services/model/errors.ts)
- [packages/core/src/services/prompt/factory.ts](packages/core/src/services/prompt/factory.ts)
- [packages/core/src/services/shared/index.ts](packages/core/src/services/shared/index.ts)
- [packages/ui/src/components/InputPanel.vue](packages/ui/src/components/InputPanel.vue)
- [packages/ui/src/components/app-layout/PromptOptimizerApp.vue](packages/ui/src/components/app-layout/PromptOptimizerApp.vue)
- [packages/ui/src/components/basic-mode/BasicSystemWorkspace.vue](packages/ui/src/components/basic-mode/BasicSystemWorkspace.vue)
- [packages/ui/src/components/basic-mode/BasicUserWorkspace.vue](packages/ui/src/components/basic-mode/BasicUserWorkspace.vue)
- [packages/ui/src/components/context-mode/ContextSystemWorkspace.vue](packages/ui/src/components/context-mode/ContextSystemWorkspace.vue)
- [packages/ui/src/components/context-mode/ContextUserWorkspace.vue](packages/ui/src/components/context-mode/ContextUserWorkspace.vue)
- [packages/ui/src/components/image-mode/ImageImage2ImageWorkspace.vue](packages/ui/src/components/image-mode/ImageImage2ImageWorkspace.vue)
- [packages/ui/src/components/image-mode/ImageMultiImageWorkspace.vue](packages/ui/src/components/image-mode/ImageMultiImageWorkspace.vue)
- [packages/ui/src/components/image-mode/ImageText2ImageWorkspace.vue](packages/ui/src/components/image-mode/ImageText2ImageWorkspace.vue)
- [packages/ui/tests/unit/components/TestWorkspaceControls.spec.ts](packages/ui/tests/unit/components/TestWorkspaceControls.spec.ts)
- [vercel.json](vercel.json)
- [wrangler.jsonc](wrangler.jsonc)

</details>



## Purpose and Scope

This glossary defines technical terms, codebase-specific jargon, abbreviations, and domain concepts within the Prompt Optimizer repository (`https://github.com/linshenkx/prompt-optimizer`). It provides precise definitions and code pointers for onboarding developers and contributors, covering prompt engineering concepts, architecture patterns, testing terminology, and platform-specific implementations.

---

## 1. Core Architecture Patterns

### Workspace
A workspace is a top-level UI container corresponding to a specific prompt optimization mode. Each workspace manages a split-pane layout for input, optimization, and testing results, maintaining session state and coordinating interactions.

- **Basic Mode**: Simple optimization for System or User prompts (`BasicSystemWorkspace`, `BasicUserWorkspace`).
- **Pro/Context Mode**: Multi-turn conversation or variable-driven complex prompts (`ContextSystemWorkspace`, `ContextUserWorkspace`).
- **Image Mode**: Workflows for Text-to-Image (`ImageText2ImageWorkspace`), Image-to-Image (`Image2ImageWorkspace`), and Multi-Image generation (`ImageMultiImageWorkspace`).

**Code pointers:**
- Basic system workspace implementation: [packages/ui/src/stores/session/useBasicSystemSession.ts:80-126]()
- Context system workspace implementation: [packages/ui/src/stores/session/useProMultiMessageSession.ts:33-64]()
- Context user workspace implementation: [packages/ui/src/stores/session/useProVariableSession.ts:66-100]()
- Image Text-to-Image workspace: [packages/ui/src/stores/session/useImageText2ImageSession.ts:73-103]()
- Image-to-Image workspace: [packages/ui/src/stores/session/useImageImage2ImageSession.ts:74-107]()
- Multi-Image workspace: [packages/ui/src/stores/session/useImageMultiImageSession.ts:74-107]()

Sources: [packages/ui/src/stores/session/useBasicSystemSession.ts:80-126](), [packages/ui/src/stores/session/useProMultiMessageSession.ts:33-64](), [packages/ui/src/stores/session/useProVariableSession.ts:66-100](), [packages/ui/src/stores/session/useImageText2ImageSession.ts:73-103](), [packages/ui/src/stores/session/useImageImage2ImageSession.ts:74-107](), [packages/ui/src/stores/session/useImageMultiImageSession.ts:74-107]()

---

### Session Store
Pinia-based reactive stores that persist workspace state, including current prompts, selected AI models, variable values, and test variants.

- Sessions are isolated per mode to prevent state leakage.
- Sessions support multimodal state and session projection utilities for standard exports.

**Code pointers:**
- Basic System Session Store: [packages/ui/src/stores/session/useBasicSystemSession.ts:1-14]()
- Pro Variable Session Store: [packages/ui/src/stores/session/useProVariableSession.ts:1-8]()
- Pro Multi-Message Session Store: [packages/ui/src/stores/session/useProMultiMessageSession.ts:1-9]()
- Image Text2Image Session Store: [packages/ui/src/stores/session/useImageText2ImageSession.ts:1-7]()
- Image Image2Image Session Store: [packages/ui/src/stores/session/useImageImage2ImageSession.ts:1-8]()
- Image MultiImage Session Store: [packages/ui/src/stores/session/useImageMultiImageSession.ts:1-8]()
- Session Persistence Utilities: [packages/ui/src/stores/session/sessionPersistence.ts:1-10]()

Sources: [packages/ui/src/stores/session/useBasicSystemSession.ts:1-14](), [packages/ui/src/stores/session/useProVariableSession.ts:1-8](), [packages/ui/src/stores/session/useProMultiMessageSession.ts:1-9](), [packages/ui/src/stores/session/useImageText2ImageSession.ts:1-7](), [packages/ui/src/stores/session/useImageImage2ImageSession.ts:1-8](), [packages/ui/src/stores/session/useImageMultiImageSession.ts:1-8](), [packages/ui/src/stores/session/sessionPersistence.ts:1-10]()

---

### Adapter Pattern
A design pattern used in the `LLMService` and image service layers to abstract provider-specific API details across various vendors.

- The text adapter registry maintains a map of providers to their implementations.
- Adapters transform standard message arrays into provider-specific payloads.

**Code pointers:**
- `LLMService` constructor using `ITextAdapterRegistry`: [packages/core/src/services/llm/service.ts:26-31]()
- `TextAdapterRegistry` export: [packages/core/src/index.ts:53]()
- `ImageAdapterRegistry` export: [packages/core/src/index.ts:85]()

Sources: [packages/core/src/services/llm/service.ts:26-31](), [packages/core/src/index.ts:53](), [packages/core/src/index.ts:85]()

---

### Natural Language to Code Entity Mapping (Part 1)

This diagram bridges the gap between user-facing prompt operations and the underlying code entities responsible for model configuration and execution.

**Diagram: UI Action to Core Service Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        U1[""AddCustomModel""]
        U2[""InitializeModels""]
        U3[""ConvertLegacyConfig""]
    end

    subgraph "CodeEntitySpace"
        C1["ModelManager.addModel"]
        C2["ModelManager.init"]
        C3["convertLegacyToTextModelConfig"]
    end

    subgraph "ImplementationFiles"
        F1["packages/core/src/services/model/manager.ts"]
        F2["packages/core/src/services/model/manager.ts"]
        F3["packages/core/src/services/model/converter.ts"]
    end

    U1 --> C1
    U2 --> C2
    U3 --> C3

    C1 --> F1
    C2 --> F2
    C3 --> F3
```

Sources: [packages/core/src/services/model/manager.ts:28-82](), [packages/core/src/services/model/converter.ts:1-21]()

---

### Natural Language to Code Entity Mapping (Part 2)

This second mapping diagram links utility-level natural language requests (such as text model configuration and metadata handling) to their implementation structures.

**Diagram: Dynamic Configuration to Utility Code Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1[""GetTextModelConfigIdentity""]
        NL2[""ResolveTextModelMetadata""]
        NL3[""HasExplicitTextModelIdentity""]
    end

    subgraph "CodeEntitySpace"
        CE1["getTextModelConfigIdentity"]
        CE2["resolveTextModelMetadata"]
        CE3["hasExplicitTextModelIdentity"]
    end

    subgraph "ImplementationFiles"
        IF1["packages/core/src/services/model/metadata-resolver.ts"]
        IF2["packages/core/src/services/model/metadata-resolver.ts"]
        IF3["packages/core/src/services/model/metadata-resolver.ts"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3

    CE1 --> IF1
    CE2 --> IF2
    CE3 --> IF3
```

Sources: [packages/core/src/services/model/metadata-resolver.ts:1-25]()

---

## 2. Advanced Concepts & Key Terminology

### prompt-optimizer-standard
A format marker (metadata tag) used in exported JSON files to identify native standard formats. This enables lossless round-trip processing, ensuring complex data like message histories, tool calls, and precise model parameters are preserved during import/export.

**Code pointers:**
- Core service entry point and data exports: [packages/core/src/index.ts:152-165]()

Sources: [packages/core/src/index.ts:152-165]()

---

### Preflight Validation
A safety mechanism used in batch imports and model managers. Before data is written to persistence layers, the system validates the entire batch structure and capabilities. If any entry is malformed or violates provider/model metadata consistency, the operation aborts to prevent partial data corruption.

**Code pointers:**
- Model manager unit tests checking metadata mismatches: [packages/core/tests/unit/model/manager.test.ts:82-95]()
- `LLMService.validateMessages` for message format validation: [packages/core/src/services/llm/service.ts:34-54]()
- `LLMService.validateModelConfig` for model configuration validation: [packages/core/src/services/llm/service.ts:58-77]()

Sources: [packages/core/tests/unit/model/manager.test.ts:82-95](), [packages/core/src/services/llm/service.ts:34-54](), [packages/core/src/services/llm/service.ts:58-77]()

---

### Lossless Round-Trip Import/Export
An architecture pattern ensuring that exporting user data (prompts, model configurations, history chains, metadata) to JSON and subsequently re-importing it results in zero data loss or structural degradation.

**Code pointers:**
- Core package entry point and storage exports: [packages/core/src/index.ts:127-144]()
- DataManager for import/export functionality: [packages/core/src/index.ts:161-165]()

Sources: [packages/core/src/index.ts:127-144](), [packages/core/src/index.ts:161-165]()

---

### Built-in Model Auto-Migration
A background initialization process in `ModelManager` and `ImageModelManager` that updates built-in model definitions and metadata without overwriting user customizations, and automatically enables built-in models when corresponding API keys are supplied.

**Code pointers:**
- Model manager initialization loop and built-in patching: [packages/core/src/services/model/manager.ts:96-180]()
- `ModelManager` constructor and `init` method: [packages/core/src/services/model/manager.ts:34-42]()

Sources: [packages/core/src/services/model/manager.ts:34-180]()

---

## 3. Platform & Data Flow Mapping

**Diagram: System Data Flow Architecture**
```mermaid
graph LR
    subgraph "DeploymentTargets"
        Web[""WebClient""]
        Desktop[""ElectronApp""]
        Docker[""DockerContainer""]
    end

    subgraph "CoreServices"
        MM[""ModelManager""]
        IMM[""ImageModelManager""]
        TM[""TemplateManager""]
        HS[""HistoryManager""]
    end

    subgraph "StorageAdapters"
        Storage[""StorageAdapter""]
        Dexie[""DexieStorageProvider""]
        File[""FileStorageProvider""]
        Local[""LocalStorageProvider""]
        Memory[""MemoryStorageProvider""]
    end

    Web --> MM
    Web --> IMM
    Web --> TM
    Web --> HS

    Desktop --> MM
    Desktop --> IMM
    Desktop --> TM
    Desktop --> HS

    Docker --> MM
    Docker --> IMM
    Docker --> TM
    Docker --> HS

    MM --> Storage
    IMM --> Storage
    TM --> Storage
    HS --> Storage

    Storage --> Dexie
    Storage --> File
    Storage --> Local
    Storage --> Memory
```

Sources: [packages/core/src/services/model/manager.ts:28-42](), [packages/core/src/services/image-model/manager.ts:1-35](), [packages/core/src/services/template/manager.ts:1-30](), [packages/core/src/services/history/manager.ts:1-30](), [packages/core/src/index.ts:127-134]()

---

## 4. Technical Terms Reference Table

| Term | Definition | Code Pointers |
| :--- | :--- | :--- |
| **TextModelConfig** | Core configuration schema defining text models, capabilities, connection properties, and parameter overrides. | [packages/core/src/services/model/types.ts:1-100]() |
| **ImageModelConfig** | Configuration schema for text-to-image and image-to-image generation models. | [packages/core/src/services/image/types.ts:100-103]() |
| **ModelIdentity** | Unique provider/model strings used for schema validation and cross-storage normalization. | [packages/core/src/services/model/metadata-resolver.ts:1-10]() |
| **StorageAdapter** | Bridge wrapper providing advanced CRUD capabilities across various concrete storage providers. | [packages/core/src/services/storage/adapter.ts:1-20]() |
| **PromptOptimizerApp** | Root orchestrator component uniting application shell, internationalization, and service injection. | [packages/ui/src/components/PromptOptimizerApp.vue:1-30]() |
| **ModelManager** | Manages the lifecycle of text model configurations, including CRUD operations, migration, and auto-enablement. | [packages/core/src/services/model/manager.ts:28-42]() |
| **ImageModelManager** | Manages the lifecycle of image model configurations, similar to `ModelManager` but for image generation models. | [packages/core/src/services/image-model/manager.ts:1-35]() |
| **TemplateManager** | Manages prompt templates, including categories, CRUD operations, and language-specific content. | [packages/core/src/services/template/manager.ts:1-30]() |
| **HistoryManager** | Manages the history of prompt optimizations, tracking versions and chains of iterations. | [packages/core/src/services/history/manager.ts:1-30]() |
| **TestPanelVersionValue** | Defines the source for a test variant's prompt content, e.g., 'workspace', 'previous', 'v0', or a specific version number. | [packages/ui/src/stores/session/useBasicSystemSession.ts:40-47](), [packages/ui/src/stores/session/useProVariableSession.ts:35-36](), [packages/ui/src/stores/session/useProMultiMessageSession.ts:67-73](), [packages/ui/src/stores/session/useImageText2ImageSession.ts:48-51](), [packages/ui/src/stores/session/useImageImage2ImageSession.ts:48-51]() |

Sources: [packages/core/src/services/model/types.ts:1-100](), [packages/core/src/services/image/types.ts:100-103](), [packages/core/src/services/model/metadata-resolver.ts:1-10](), [packages/core/src/services/storage/adapter.ts:1-20](), [packages/ui/src/components/PromptOptimizerApp.vue:1-30](), [packages/core/src/services/model/manager.ts:28-42](), [packages/core/src/services/image-model/manager.ts:1-35](), [packages/core/src/services/template/manager.ts:1-30](), [packages/core/src/services/history/manager.ts:1-30](), [packages/ui/src/stores/session/useBasicSystemSession.ts:40-47]()