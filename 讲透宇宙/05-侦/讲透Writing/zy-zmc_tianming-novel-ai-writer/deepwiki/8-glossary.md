<!-- source: DeepWiki mcp.deepwiki.com · repo zy-zmc/tianming-novel-ai-writer · page 8 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Core/App/App.xaml.cs
- Core/App/Bootstrap/DependencyInjection.cs
- Core/App/Build/Dependencies.props
- Core/App/Build/Framework.props
- Core/App/Build/Modules.props

</details>



This page provides definitions for codebase-specific terminology, domain concepts related to Chinese web fiction writing, and architectural jargon used within the **天命 (Tianming)** project. It serves as a bridge between natural language concepts and their technical implementations.

## 1. Domain Concepts (Novel Writing)

These terms describe the business logic of AI-assisted novel writing.

| Term | Description | Key Code Entities |
| :--- | :--- | :--- |
| **Volume Design (卷设计)** | High-level planning for a story arc or book volume, preceding chapter generation. | `VolumeDesignService`, `VolumeDesignViewModel` |
| **Blueprint (蓝图)** | A detailed AI-generated plan for a specific chapter, including plot points and emotional beats. | `BlueprintService`, `ChapterGenerationBridge` |
| **Fact Archive (事实存档)** | A structured snapshot of world-building facts (characters, locations, factions) used for consistency checking. | `VolumeFactArchiveStore`, `FactSnapshotExtractor` |
| **Foreshadowing (伏笔)** | Tracked plot elements that are "planted" in early chapters to be "resolved" later. | `ForeshadowingStatusService` |
| **Ledger (账目)** | A consistency tracking system for internal logic (e.g., character levels, currency, inventory). | `LedgerConsistencyChecker` |

**Sources:** [Core/App/Bootstrap/DependencyInjection.cs:64-66](), [Services/Modules/ProjectData/Interfaces/IWorkScopeService.cs:1-10]() *(implied)*.

---

## 2. Architectural Jargon

### 2.1 Bootstrapping & Protection
The initialization sequence of the application involves several specialized services to ensure environment integrity and performance.

*   **SC (Security Check):** A protection routine called during startup to verify application integrity.
    *   `ProtectionService.SC()` [Core/App/App.xaml.cs:170-170]()
*   **Power Throttling:** Win32 optimization to prevent the OS from throttling the application's CPU usage.
    *   `PROCESS_POWER_THROTTLING_STATE` [Core/App/App.xaml.cs:58-64]()
*   **DI (Dependency Injection):** The process of wiring up services using `Microsoft.Extensions.DependencyInjection`.
    *   `DependencyInjection.ConfigureServices()` [Core/App/Bootstrap/DependencyInjection.cs:14-14]()

### 2.2 UI & Layout Concepts
*   **ThreeColumnLayout:** The primary shell of the application, dividing the workspace into Navigation (Left), Editor/Dashboard (Center), and AI/Tools (Right).
    *   `ThreeColumnLayout.xaml` [Core/App/Build/Framework.props:9-9]()
*   **UnifiedWindow:** A standardized window base class that provides custom chrome, theming, and consistent behavior.
    *   `UnifiedWindow.xaml` [Core/App/Build/Framework.props:16-16]()
*   **BusyOverlay:** A UI component that blocks interaction during long-running operations (e.g., AI generation or network calls).
    *   `BusyOverlay` [Core/App/App.xaml.cs:147-147]() *(referenced via UIStateCache)*

**Sources:** [Core/App/App.xaml.cs:58-170](), [Core/App/Build/Framework.props:9-36]().

---

## 3. Technical Abbreviations

| Abbreviation | Full Term | Context in Code |
| :--- | :--- | :--- |
| **SK** | Semantic Kernel | Microsoft's orchestrator for AI models. Used in `SKChatService`. |
| **KM** | Kernel Memory | Used for vector search and local embeddings. `Microsoft.KernelMemory.Core`. |
| **TTS** | Text-to-Speech | Voice broadcast features in the notification system. `System.Speech`. |
| **PAC** | Proxy Auto-Config | Script-based proxy routing in `ProxyService`. |
| **ONNX** | Open Neural Network Exchange | Format used for local embedding models (e.g., `bge-small-zh`). |

**Sources:** [Core/App/Build/Dependencies.props:20-27](), [Core/App/Build/Dependencies.props:17-17]().

---

## 4. Concept-to-Code Mapping

The following diagrams bridge natural language space to specific code entities.

### Diagram 1: Startup & Security Pipeline
This diagram maps the high-level "Application Launch" concept to the specific Win32 and DI logic in `App.xaml.cs`.

```mermaid
graph TD
    subgraph "Natural Language: Startup"
        Start["User Launches App"]
        Integrity["Check Integrity"]
        Optimize["Optimize Performance"]
        Wiring["Register Services"]
    end

    subgraph "Code Entity Space: Core/App"
        OnStartup["App.OnStartup()"]
        SC["ProtectionService.SC()"]
        PowerThrottling["SetProcessInformation()"]
        DI_Config["DependencyInjection.ConfigureServices()"]
        Priority["ProcessPriorityClass.High"]
    end

    Start --> OnStartup
    Integrity --> SC
    Optimize --> PowerThrottling
    Optimize --> Priority
    Wiring --> DI_Config

    OnStartup --> SC
    OnStartup --> PowerThrottling
    OnStartup --> DI_Config
```
**Sources:** [Core/App/App.xaml.cs:88-173](), [Core/App/Bootstrap/DependencyInjection.cs:10-15]().

### Diagram 2: Content Generation Flow
This diagram maps the creative process of "Writing a Chapter" to the module and service entities.

```mermaid
graph LR
    subgraph "Natural Language: Writing Process"
        Concept["Volume Concept"]
        Plan["Chapter Blueprint"]
        Draft["Generate Draft"]
        Review["Consistency Check"]
    end

    subgraph "Code Entity Space: Modules & Services"
        VDS["VolumeDesignService"]
        BPS["BlueprintService"]
        CS["ChapterService"]
        UVS["UnifiedValidationService"]
        GCS["GuideContextService"]
    end

    Concept --> VDS
    Plan --> BPS
    Draft --> CS
    Review --> UVS

    VDS -.-> GCS
    BPS -.-> GCS
    CS -.-> GCS
    UVS -.-> GCS
```
**Sources:** [Core/App/Bootstrap/DependencyInjection.cs:30-67](), [Core/App/Build/Modules.props:12-17]().

---

## 5. Storage & Persistence Terms

*   **WorkScope:** The current active context (Project/Volume/Chapter) the user is working on.
    *   `IWorkScopeService` [Core/App/Bootstrap/DependencyInjection.cs:31-32]()
*   **Flush:** The act of persisting in-memory data to disk.
    *   `RecoverPendingFlush` (Logic inside `GuideManager`)
*   **Staging/Bak:** Intermediate file states used by the `ConsistencyReconciler` to prevent data loss during crashes.
*   **ModuleServiceBase:** A base class that automates category and data management for feature modules.
    *   `ModuleServiceBase` [Core/App/Bootstrap/DependencyInjection.cs:102-105]() *(referenced via registration pattern)*

**Sources:** [Core/App/Bootstrap/DependencyInjection.cs:30-45](), [Core/App/Build/Framework.props:44-47]().