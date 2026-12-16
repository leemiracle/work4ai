<!-- source: DeepWiki mcp.deepwiki.com · repo zy-zmc/tianming-novel-ai-writer · page 1 Project Overview · fetched 2026-11-12 -->

# Project Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Core/App/App.xaml
- Core/App/App.xaml.cs
- Core/App/Build/Dependencies.props

</details>



天命 (Tianming) is an AI-assisted desktop application designed specifically for Chinese web fiction authors. It integrates advanced Large Language Models (LLMs) into the creative writing workflow, providing structured tools for world-building, plot design, automated generation, and consistency validation.

Built on **.NET 8** and **WPF**, the application leverages **Semantic Kernel** to bridge the gap between creative natural language and structured narrative data.

## Core Feature Areas

The application is organized into five primary functional modules that support the end-to-end novel creation process:

| Module | Purpose | Key Components |
|:---|:---|:---|
| **Design** | Structured world-building and element management. | `CharacterRules`, `FactionRules`, `PlotRules` |
| **Generate** | AI-driven content creation from outlines to chapters. | `ChapterGenerationBridge`, `VolumeDesignService` |
| **Validate** | Ensuring narrative consistency and logic across the work. | `UnifiedValidationService`, `ConsistencyReconciler` |
| **AI Assistant** | General-purpose interaction and prompt management. | `SKChatService`, `PromptManagement` |
| **Editor** | A specialized markdown environment for novel writing. | `ChapterMarkdownEditor`, `EditorTabManager` |

**Sources:** [Services/Modules/ProjectData/ChapterGenerationBridge.cs:1-20](), [Modules/Validate/UnifiedValidationService.cs:1-15](), [Framework/UI/Workspace/Panels/Editor/ChapterMarkdownEditor.xaml.cs:1-10]()

## Technology Stack

The project utilizes a modern C# stack optimized for desktop performance and AI integration:

*   **UI Framework:** WPF (Windows Presentation Foundation) with a custom three-column layout [Framework/UI/Workspace/Layout/ThreeColumnLayout.xaml:1-50]().
*   **AI Orchestration:** **Semantic Kernel (v1.73.0)** for managing LLM interactions and agents [Core/App/Build/Dependencies.props:20-24]().
*   **Memory & Search:** **Kernel Memory** with local ONNX embeddings (`bge-small-zh`) for vector-based context retrieval [Core/App/Build/Dependencies.props:26-29]().
*   **Data Persistence:** A hybrid strategy involving `SingleFileStorage` and `DirectoryStorage` for project assets [Storage/IDataStorageStrategy.cs:1-10]().
*   **Resilience:** **Polly** for handling API retries, circuit breaking, and timeouts [Core/App/Build/Dependencies.props:33-35]().

**Sources:** [Core/App/Build/Dependencies.props:1-50]()

## Layered Architecture

Tianming follows a strict layered architecture to separate infrastructure from business logic.

### System Architecture Diagram
This diagram illustrates the flow from the user interface down to the underlying storage and AI providers.

```mermaid
graph TD
    subgraph "UI Layer (Modules)"
        A["Modules.Design"]
        B["Modules.Generate"]
        C["Modules.Validate"]
        D["Modules.AIAssistant"]
    end

    subgraph "Logic Layer (Services)"
        E["Services.Modules (ProjectData)"]
        F["Services.Framework (AI Engine)"]
    end

    subgraph "Infrastructure (Framework)"
        G["Framework.Appearance"]
        H["Framework.Common"]
        I["Framework.Storage"]
    end

    subgraph "External"
        J["LLM Providers (OpenAI/Anthropic)"]
        K["Local SQLite/File System"]
    end

    A & B & C & D --> E
    E --> F
    F --> J
    E & G & H --> I
    I --> K
```
**Sources:** [Core/App/DependencyInjection.cs:1-100](), [Core/App/Build/Framework.props:1-10]()

### Code-to-System Mapping
The following diagram maps high-level system concepts to specific code entities within the repository.

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL1["Novel Outline"]
        NL2["Character Backstory"]
        NL3["Consistency Check"]
    end

    subgraph "Code Entity Space"
        CE1["VolumeDesignService"]
        CE2["CharacterStateService"]
        CE3["UnifiedValidationService"]
        CE4["SKChatService"]
    end

    NL1 -.-> CE1
    NL2 -.-> CE2
    NL3 -.-> CE3
    
    CE1 -->|"Uses"| CE4
    CE2 -->|"Uses"| CE4
    CE3 -->|"Uses"| CE4
```
**Sources:** [Services/Modules/ProjectData/ProjectManager.cs:1-50](), [Services/Framework/AI/SKChatService.cs:1-30]()

## Repository Organization

The codebase is divided into five primary directories:

1.  **Core**: Contains the application entry point (`App.xaml.cs`), bootstrapping logic, and the DI container [Core/App/App.xaml.cs:1-100]().
2.  **Framework**: Reusable infrastructure including the theme engine, notification system, and base ViewModels [Framework/Appearance/ThemeManagement/ThemeManager.cs:1-20]().
3.  **Services**: The "brain" of the application, containing the AI engine and project data management [Services/Framework/AI/AIService.cs:1-15]().
4.  **Modules**: Feature-specific UI and ViewModels (Design, Generate, etc.) [Modules/Design/Elements/Character/CharacterViewModel.cs:1-10]().
5.  **Storage**: Logic for data persistence and file system abstractions [Storage/StoragePathHelper.cs:1-10]().

For a detailed breakdown of the build system and project organization, see [Repository Structure & Build System](#1.2).

## Getting Started

To run the project locally, you must configure the .NET 8 environment and set up your AI API keys. The application includes a protection system (SSL pinning and integrity checks) that must be handled during local development.

For step-by-step instructions, see [Getting Started & Local Deployment](#1.1).

## Child Pages

*   [Getting Started & Local Deployment](#1.1): Setup guide and environment configuration.
*   [Repository Structure & Build System](#1.2): Deep dive into the MSBuild organization and file auto-inclusion.

**Sources:** [Core/App/App.xaml.cs:89-155](), [Core/App/Build/Dependencies.props:1-56](), [Framework/Common/Helpers/Storage/StoragePathHelper.cs:1-20]()

---

