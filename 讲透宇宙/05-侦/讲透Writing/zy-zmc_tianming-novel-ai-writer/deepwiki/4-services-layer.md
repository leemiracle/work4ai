<!-- source: DeepWiki mcp.deepwiki.com · repo zy-zmc/tianming-novel-ai-writer · page 4 Services Layer · fetched 2026-11-12 -->

# Services Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Core/App/Bootstrap/DependencyInjection.cs
- Core/App/Build/Services.props

</details>



The **Services Layer** acts as the central orchestration engine of the Tianming Novel AI Writer. It is strategically divided into two primary domains: **Framework Services**, which handle low-level technical integrations such as the Semantic Kernel AI engine and system-level utilities, and **Modules Services**, which manage the domain-specific logic for novel projects, including data consistency, version tracking, and AI context assembly.

## Layer Overview

The services layer is automatically included in the build system via recursive wildcards defined in the project configuration [Core/App/Build/Services.props:7-15](). These services are registered as singletons or transients within the dependency injection container to ensure consistent state management across the application [Core/App/Bootstrap/DependencyInjection.cs:30-102]().

### Services Architecture Mapping

The following diagram illustrates how the abstract service concepts map to concrete code entities and how they bridge the gap between user intent and the underlying AI/Storage systems.

**System Entity Relationship Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        A["Novel Drafting"]
        B["World Building"]
        C["Consistency Checking"]
    end

    subgraph "Code Entity Space (Services Layer)"
        direction TB
        subgraph "Framework Services"
            AIS["AIService (IAITextGenerationService)"]
            AKR["ApiKeyRotationService"]
            VSS["VectorSearchService"]
        end

        subgraph "Modules Services"
            PM["ProjectManager"]
            WS["WorkScopeService"]
            GCS["GeneratedContentService"]
            CS["ContextService"]
            TRK["Tracking Sub-system"]
        end
    end

    subgraph "Infrastructure (Storage/External)"
        SK["Semantic Kernel"]
        DB["Local Storage"]
    end

    A --> GCS
    B --> WS
    C --> TRK
    
    GCS --> CS
    CS --> AIS
    AIS --> SK
    PM --> DB
    TRK --> VSS
```
Sources: [Core/App/Bootstrap/DependencyInjection.cs:30-45](), [Core/App/Bootstrap/DependencyInjection.cs:94-102](), [Core/App/Build/Services.props:1-19]()

---

## 4.1 AI Engine & Semantic Kernel Integration

The AI Engine is the core intelligence of the application. It abstracts various AI providers (OpenAI, Anthropic, Google) through a unified interface, allowing the application to switch models or rotate API keys seamlessly without affecting the business logic.

*   **Core Interfaces**: The system relies on `IAITextGenerationService`, `IAIConfigurationService`, and `IAILibraryService`, all implemented by the central `AIService` [Core/App/Bootstrap/DependencyInjection.cs:95-101]().
*   **Semantic Kernel Integration**: Utilizes `SKChatService` and `NovelAgent` to manage complex multi-turn conversations and agentic workflows.
*   **Prompt Engineering**: Features a `LayeredPromptBuilder` and `ChatPromptBridge` to assemble complex instructions based on the current novel genre and context.
*   **Local Intelligence**: Includes a `VectorSearchService` using local ONNX embeddings (`bge-small-zh`) to perform semantic searches over the novel's history and settings.

For a deep dive into model rotation, prompt strategies, and agent plugins, see **[AI Engine & Semantic Kernel Integration](#4.1)**.

---

## 4.2 Project Data Services

Project Data Services manage the lifecycle of a novel project. This sub-layer is responsible for ensuring that the AI has the correct "memory" of the story and that all generated content remains consistent with established world-building rules.

*   **Project Lifecycle**: Managed by `ProjectManager` and `WorkScopeService`, which handle opening, saving, and switching between different novel projects [Core/App/Bootstrap/DependencyInjection.cs:31-32, 76]().
*   **Context Management**: The `ContextService` and `SessionContextCache` assemble the "AI Context"—gathering character sheets, faction lore, and previous chapter summaries to feed into the AI prompt.
*   **Tracking & Consistency**: A comprehensive tracking sub-system (e.g., `CharacterStateService`, `TimelineService`) monitors changes in the story. The `ConsistencyReconciler` and `LedgerConsistencyChecker` ensure that if a character is "killed" in Chapter 5, they do not reapppear in Chapter 6 [Core/App/Bootstrap/DependencyInjection.cs:33-40]().
*   **Validation**: The `UnifiedValidationService` orchestrates various validators to check for plot holes or character contradictions [Core/App/Bootstrap/DependencyInjection.cs:43-45]().

For details on the state tracking sub-system and context assembly logic, see **[Project Data Services](#4.2)**.

---

## Service Communication Flow

This diagram demonstrates the interaction between the UI ViewModels, the Modules Services, and the Framework AI services during a typical chapter generation request.

**Generation Request Sequence**
```mermaid
sequenceDiagram
    participant UI as "ChapterService (ViewModel)"
    participant PM as "ProjectManager"
    participant CS as "ContextService"
    participant AIS as "AIService (Framework)"
    participant SK as "Semantic Kernel"

    UI->>PM: GetCurrentWorkScope()
    PM-->>UI: WorkScopeData
    UI->>CS: PrepareContext(WorkScopeData)
    CS-->>UI: CompiledPromptContext
    UI->>AIS: GenerateTextAsync(CompiledPromptContext)
    AIS->>SK: InvokeAsync(KernelArguments)
    SK-->>AIS: RawResponse
    AIS-->>UI: FormattedNovelContent
```
Sources: [Core/App/Bootstrap/DependencyInjection.cs:31-34](), [Core/App/Bootstrap/DependencyInjection.cs:65](), [Core/App/Bootstrap/DependencyInjection.cs:95-97]()

---

