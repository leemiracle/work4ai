<!-- source: DeepWiki mcp.deepwiki.com · repo zy-zmc/tianming-novel-ai-writer · page 5 Feature Modules · fetched 2026-11-12 -->

# Feature Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Core/App/Bootstrap/DependencyInjection.cs
- Core/App/Build/Modules.props

</details>



The **Feature Modules** layer, located within the `Modules/` directory, contains the core business logic and user interfaces of the Tianming Novel AI Writer. This layer is organized into four primary domains: **AI Assistant**, **Design**, **Generate**, and **Validate**. 

Each module follows a consistent pattern where UI components (XAML Views and ViewModels) are backed by dedicated business services. These modules are registered within the application's dependency injection container to ensure loose coupling and high maintainability.

### Module Architecture Overview

The modules are dynamically included in the build system via the `Modules.props` configuration [Core/App/Build/Modules.props:1-20](), which ensures that all XAML and C# files within the subdirectories are correctly compiled and linked.

The following diagram illustrates the relationship between the four modules and their supporting service layer:

**Feature Module Orchestration**
```mermaid
graph TD
    subgraph "Modules/ (UI & Feature Logic)"
        A["[Modules.AIAssistant]"]
        B["[Modules.Design]"]
        C["[Modules.Generate]"]
        D["[Modules.Validate]"]
    end

    subgraph "Services/Modules/ (Business Services)"
        S1["[ProjectData Services]"]
        S2["[AI Engine Services]"]
        S3["[Validation Services]"]
    end

    A --> S2
    B --> S1
    C --> S1
    C --> S2
    D --> S3
    D --> S1
```
*Sources: [Core/App/Build/Modules.props:7-18](), [Core/App/Bootstrap/DependencyInjection.cs:30-67]()*

---

### 1. AI Assistant Module
The **AI Assistant** module serves as the primary interface for managing the "intelligence" of the application. It handles the integration of various LLM providers and the management of prompts that drive the creative process.

*   **Model Integration:** Provides the `ModelManagement` UI for configuring multi-provider API keys (OpenAI, Anthropic, etc.) and tracks usage via `IAIUsageStatisticsService`.
*   **Prompt Tools:** Manages a repository of over 20 templates across 14 novel genres using the `PromptService` [Core/App/Bootstrap/DependencyInjection.cs:47-49](). It also includes tools for A/B testing prompt versions.
*   **Memory Management:** Implements structured memory extraction to maintain consistency across long-form conversations.

For details, see [AI Assistant Module](#5.1).

### 2. Design Module
The **Design Module** is where the "World Building" happens. It provides the tools necessary to define the rules, characters, and settings of a novel.

*   **Elements:** Sub-modules for `CharacterRules`, `FactionRules`, `LocationRules`, and `PlotRules` [Core/App/Bootstrap/DependencyInjection.cs:56-59](). Each provides full CRUD interfaces and AI-assisted generation of element details.
*   **Global Settings:** Managed by the `WorldRulesService` [Core/App/Bootstrap/DependencyInjection.cs:55](), defining the foundational laws of the story world.
*   **Smart Parsing:** Features the `BookAnalysisService` [Core/App/Bootstrap/DependencyInjection.cs:53](), which utilizes a `WebView2`-based crawler to analyze existing web novels for structural patterns and "essences."

For details, see [Design Module](#5.2).

### 3. Generate Module
The **Generate Module** transforms design elements and outlines into actual prose. It acts as the bridge between the author's intent and the AI's output.

*   **Content Generation:** Orchestrates the creation of outlines and volume designs via the `VolumeDesignService` [Core/App/Bootstrap/DependencyInjection.cs:64]().
*   **Chapter Production:** Uses the `ChapterService` and `BlueprintService` [Core/App/Bootstrap/DependencyInjection.cs:65-66]() to generate draft content, which is then refined by the `ContentPolisher`.
*   **Visualization:** Integrates `DiffPlex` to allow authors to visualize changes during chapter rewrites and AI-assisted editing.

For details, see [Generate Module](#5.3).

### 4. Validate Module
The **Validate Module** ensures the logical integrity of the manuscript. It checks for contradictions between the generated text and the established world rules or character profiles.

*   **Validation Logic:** Uses the `UnifiedValidationService` to trigger checks across world rules, character consistency, and plot progression.
*   **Reporting:** Results are aggregated by the `ValidationSummaryService` [Core/App/Bootstrap/DependencyInjection.cs:43-45]() and presented to the user for review.
*   **Auto-Repair:** Includes the `ChapterRepairService` [Core/App/Bootstrap/DependencyInjection.cs:61]() and `ConsistencyReconciler` to automatically suggest fixes for identified contradictions.

For details, see [Validate Module](#5.4).

---

### Module-to-Service Mapping
The following table maps the Feature Modules to their primary implementation services as registered in `DependencyInjection.cs`.

| Module | Primary Service | Implementation Class |
| :--- | :--- | :--- |
| **AIAssistant** | `IPromptRepository` | `PromptService` [Core/App/Bootstrap/DependencyInjection.cs:47-49]() |
| **AIAssistant** | Model Management | `ModelService` [Core/App/Bootstrap/DependencyInjection.cs:50]() |
| **Design** | `IWorldRulesService` | `WorldRulesService` [Core/App/Bootstrap/DependencyInjection.cs:55]() |
| **Design** | Element Rules | `CharacterRulesService`, `PlotRulesService`, etc. [Core/App/Bootstrap/DependencyInjection.cs:56-59]() |
| **Generate** | Chapter Generation | `ChapterService` [Core/App/Bootstrap/DependencyInjection.cs:65]() |
| **Generate** | Outline/Volume | `OutlineService`, `VolumeDesignService` [Core/App/Bootstrap/DependencyInjection.cs:63-64]() |
| **Validate** | Validation Summary | `ValidationSummaryService` [Core/App/Bootstrap/DependencyInjection.cs:43-45]() |

**Sources:**
- [Core/App/Bootstrap/DependencyInjection.cs:30-67]()
- [Core/App/Build/Modules.props:1-20]()

---

