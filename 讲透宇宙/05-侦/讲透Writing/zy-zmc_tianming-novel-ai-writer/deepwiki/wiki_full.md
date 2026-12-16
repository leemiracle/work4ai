# Page: Project Overview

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

# Page: Getting Started & Local Deployment

# Getting Started & Local Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Core/App/Properties/AssemblyInfo.cs
- Core/App/runtimeconfig.template.json

</details>



This guide provides technical instructions for setting up the **天命 (Tianming)** development environment. It covers the necessary steps to clone the repository, bypass production security systems for local development, and configure the AI engine and data storage requirements.

## Prerequisites

Before beginning, ensure your environment meets the following requirements:
*   **Operating System**: Windows 10/11 (Required for WPF/Win32 optimizations).
*   **IDE**: Visual Studio 2022 (17.8+) or JetBrains Rider.
*   **SDK**: [.NET 8.0 SDK](https://dotnet.microsoft.com/en-us/download/dotnet/8.0).
*   **Storage**: ~2GB free space for ONNX embedding models and local vector databases.

## 1. Cloning and Project Structure

Clone the repository using Git:

```bash
git clone https://github.com/zy-zmc/tianming-novel-ai-writer.git
cd tianming-novel-ai-writer
```

The project utilizes a custom MSBuild-based build system. Global namespaces and common assembly definitions are managed via `AssemblyInfo.cs` to simplify XAML development.

| Namespace URI | Purpose | Target Namespace Examples |
| :--- | :--- | :--- |
| `http://TM.app/schemas/common` | UI Controls & Helpers | `TM.Framework.Common.Controls`, `TM.Framework.Common.Converters` |

Sources: [Core/App/Properties/AssemblyInfo.cs:4-22]()

## 2. Disabling Protection Systems for Development

The application includes several security measures designed for production (e.g., SSL pinning, integrity hashing). To run the project locally without connecting to the official production backend, you must modify the `ProtectionService`.

### Disabling Integrity and SSL Pinning
In local development, the `ProtectionService` and `SslPinningHandler` should be bypassed to prevent application termination or network blocks.

1.  **Integrity Checks**: Locate `IntegrityHash.cs` and ensure the verification logic returns `true` or is commented out during debugging.
2.  **SSL Pinning**: Locate `SslPinningHandler.cs`. For local debugging against a proxy or mock server, disable the certificate thumbprint validation.
3.  **Protection Service**: In `ProtectionService.cs`, disable the heartbeat and anti-tamper routines.

### Skipping Server Authentication
To enter the main workspace without a valid server account:
1.  Navigate to the `LoginService.cs`.
2.  Modify the `LoginAsync` method to return a successful `UserSession` regardless of the server response.
3.  In `BootstrapManager.cs`, the startup pipeline includes an `Environment` check. Ensure this does not block execution if the backend is unreachable.

## 3. Configuring the AI Engine

The core functionality of Tianming relies on the **Semantic Kernel** integration.

### API Key Configuration
AI settings are managed in the `AIService`.
1.  Launch the application (after bypassing login).
2.  Navigate to **Settings > AI Configuration**.
3.  Add a provider (OpenAI, Anthropic, or Gemini).
4.  Input your API Key and Base URL (if using a proxy).

### Embedding Model (Local Vector Search)
The `VectorSearchService` uses a local ONNX model for semantic search (bge-small-zh).
*   The model must be placed in the `Storage/Services/AI/Models/` directory.
*   The application uses `Microsoft.ML.OnnxRuntime` to execute embeddings locally, ensuring user data does not leave the machine during the indexing phase.

## 4. Deployment Architecture

The following diagram illustrates the data flow and system initialization during a local deployment run.

### Startup Pipeline & Data Flow
"Natural Language Space" (User Input) is converted into "Code Entity Space" (Semantic Kernel / Storage) via the `BootstrapManager`.

```mermaid
graph TD
    subgraph "Startup Phase (Core/App)"
        A["App.xaml.cs"] --> B["BootstrapManager.OnStartup()"]
        B --> C["DependencyInjection.cs"]
        C --> D["ProtectionService (Bypass in Dev)"]
    end

    subgraph "Service Layer (Services/Framework)"
        D --> E["AIService"]
        E --> F["VectorSearchService (ONNX)"]
        F --> G["SKChatService"]
    end

    subgraph "Persistence (Storage/)"
        G --> H["SingleFileStorage"]
        G --> I["DirectoryStorage"]
    end

    style D stroke-dasharray: 5 5
```
Sources: [Core/App/runtimeconfig.template.json:1-5]()

## 5. OAuth & Third-Party Integration (Optional)

If you wish to test OAuth login (GitHub, Google, WeChat), you must configure the callback URLs in your local environment.
*   **File**: `Framework/User/AccountBinding/OAuthConfiguration.cs`
*   **Local Redirect**: Ensure your local `hosts` file points the callback domain to `127.0.0.1` if required by the provider.

## 6. Building and Execution

The build system uses recursive wildcards defined in `.props` files. You do not need to manually add every `.cs` file to the `.csproj`.

1.  Open `Tianming.sln`.
2.  Set `Core/App` as the Startup Project.
3.  Ensure `runtimeconfig.template.json` is present to allow handling of corrupted state exceptions during debugging.
4.  Press `F5` to Build and Run.

### Runtime Configuration
The `runtimeconfig.template.json` ensures the application can handle low-level Win32 exceptions often encountered during UI interop or specialized shell integrations.

```json
{
  "configProperties": {
    "System.Runtime.HandleProcessCorruptedStateExceptions": true
  }
}
```
Sources: [Core/App/runtimeconfig.template.json:1-5]()

## Summary of Key Classes for Setup

| Class Name | Role | File Path Reference |
| :--- | :--- | :--- |
| `BootstrapManager` | Manages the sequence of service initialization. | `Core/App/Bootstrap/` |
| `DependencyInjection` | Composition root for all services and ViewModels. | `Core/App/DI/` |
| `AIService` | Entry point for AI generation and configuration. | `Services/Framework/AI/` |
| `StoragePathHelper` | Resolves physical paths for local data storage. | `Framework/Common/Helpers/Storage/` |

Sources: [Core/App/Properties/AssemblyInfo.cs:17-20]()

---

# Page: Repository Structure & Build System

# Repository Structure & Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Core/App/Build/Build.props
- Core/App/Build/Dependencies.props
- Core/App/Build/Framework.props
- Core/App/Build/Modules.props
- Core/App/Build/Services.props

</details>



This page details the physical and logical organization of the 天命 (Tianming) codebase and the MSBuild-based build system that orchestrates its compilation. The project utilizes a modular, props-based architecture to manage a large-scale WPF application efficiently.

## 1. Directory Structure

The repository is organized into five primary top-level source directories, each representing a distinct layer of the architectural stack.

### 1.1 Top-Level Directories

| Directory | Purpose | Key Responsibilities |
| :--- | :--- | :--- |
| **Core** | Entry point & Bootstrapping | Contains `App.xaml`, dependency injection composition, and the build system configuration files. |
| **Framework** | Infrastructure & UI Kits | Reusable UI components, themes, base ViewModels, and system-level utilities (Logging, Security, User management). |
| **Services** | Business Logic & AI | The "Engine" layer. Contains the Semantic Kernel integration, Project Management, and AI processing pipelines. |
| **Modules** | Feature Implementation | High-level business features (Design, Generate, Validate, Assistant) combining UI and Service calls. |
| **Storage** | Data Persistence | Definitions for data models, storage strategies (JSON/File), and configuration schemas. |

### 1.2 The Build System Hierarchy

The project avoids a monolithic `.csproj` file by delegating file inclusion to specialized `.props` files. This allows for cleaner version control and easier management of recursive file patterns.

**Core Build Files:**
*   **Build.props**: Defines global `using` directives for common namespaces across the entire project [Core/App/Build/Build.props:1-16]().
*   **Dependencies.props**: Acts as the central manifest for all NuGet packages (e.g., Semantic Kernel, Polly, NAudio) [Core/App/Build/Dependencies.props:1-49]().
*   **Framework.props**: Manages the inclusion of UI components, theme management, and system settings [Core/App/Build/Framework.props:1-100]().
*   **Services.props**: Uses recursive wildcards to include all logic in the `Services/` directory [Core/App/Build/Services.props:1-15]().
*   **Modules.props**: Manages the inclusion of the four main business modules [Core/App/Build/Modules.props:1-18]().

**Sources:**
* [Core/App/Build/Build.props:1-18]()
* [Core/App/Build/Dependencies.props:1-56]()
* [Core/App/Build/Framework.props:1-100]()
* [Core/App/Build/Modules.props:1-20]()
* [Core/App/Build/Services.props:1-17]()

---

## 2. Build Automation & Wildcards

The build system relies heavily on MSBuild wildcards to reduce manual file registration. This is particularly evident in the `Modules` and `Services` layers.

### 2.1 Recursive Inclusion Patterns
The system uses the `**` wildcard to automatically pick up new files added to the directory structure. In `Modules.props`, the system explicitly removes default inclusions to ensure the props file remains the "Source of Truth" [Core/App/Build/Modules.props:9-17]().

**Data Flow: Source to Compilation**
The following diagram illustrates how the `.props` files aggregate source code into the final compilation unit.

Title: MSBuild Source Aggregation Pipeline
```mermaid
graph TD
    subgraph "Source Space"
        F_DIR["/Framework/**/*.cs"]
        S_DIR["/Services/**/*.cs"]
        M_DIR["/Modules/**/*.xaml"]
    end

    subgraph "Build System (Props)"
        F_PROPS["Framework.props"]
        S_PROPS["Services.props"]
        M_PROPS["Modules.props"]
        B_PROPS["Build.props (Global Usings)"]
        D_PROPS["Dependencies.props (NuGet)"]
    end

    F_DIR --> F_PROPS
    S_DIR --> S_PROPS
    M_DIR --> M_PROPS

    F_PROPS --> CSPROJ["Tianming.csproj"]
    S_PROPS --> CSPROJ
    M_PROPS --> CSPROJ
    B_PROPS --> CSPROJ
    D_PROPS --> CSPROJ

    CSPROJ --> BIN["App.exe / DLLs"]
```
**Sources:**
* [Core/App/Build/Modules.props:11-17]()
* [Core/App/Build/Services.props:9-14]()
* [Core/App/Build/Framework.props:24-30]()

---

## 3. Dependency Management

All external libraries are centralized in `Dependencies.props`. This ensures version consistency across the application.

### 3.1 Key External Dependencies
The system integrates several heavy-duty frameworks for AI and UI functionality:
*   **AI/LLM**: `Microsoft.SemanticKernel` (v1.73.0) and `Microsoft.KernelMemory.Core` for vector search [Core/App/Build/Dependencies.props:20-27]().
*   **Resilience**: `Polly.Extensions` for handling AI API retries and circuit breaking [Core/App/Build/Dependencies.props:34]().
*   **UI/Markdown**: `Markdig.Wpf` for rendering AI-generated novel content [Core/App/Build/Dependencies.props:40-41]().
*   **Browser**: `Microsoft.Web.WebView2` for the `NovelCrawlerService` in the Design module [Core/App/Build/Dependencies.props:47-48]().

### 3.2 Global Namespaces
To reduce boilerplate, `Build.props` defines `GlobalUsings`. Every C# file in the repository automatically has access to these namespaces without explicit `using` statements.

| Namespace Alias | Path Reference |
| :--- | :--- |
| `TM.Framework.Common.Helpers` | [Core/App/Build/Build.props:6]() |
| `TM.Framework.Common.Helpers.MVVM` | [Core/App/Build/Build.props:12]() |
| `TM.Framework.Common.Services` | [Core/App/Build/Build.props:15]() |

**Sources:**
* [Core/App/Build/Dependencies.props:7-48]()
* [Core/App/Build/Build.props:5-16]()

---

## 4. Logical Layer Mapping

The following diagram bridges the high-level "Natural Language" concepts of the app to the specific "Code Entities" defined in the build system.

Title: Concept-to-Code Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        AI["AI Writer Engine"]
        UI["Visual Appearance"]
        FEAT["Novel Design Features"]
        PERSIST["Data Storage"]
    end

    subgraph "Code Entity Space"
        AI_CODE["Services.props <br/> (Microsoft.SemanticKernel)"]
        UI_CODE["Framework.props <br/> (ThemeManager.cs)"]
        FEAT_CODE["Modules.props <br/> (DesignModule)"]
        PERSIST_CODE["Storage/ <br/> (IDataStorageStrategy)"]
    end

    AI --- AI_CODE
    UI --- UI_CODE
    FEAT --- FEAT_CODE
    PERSIST --- PERSIST_CODE
    
    subgraph "Global Configuration"
        B_CODE["Build.props <br/> (Global Usings)"]
        D_CODE["Dependencies.props <br/> (NuGet Manifest)"]
    end

    AI_CODE -.-> D_CODE
    UI_CODE -.-> B_CODE
```

**Sources:**
* [Core/App/Build/Framework.props:78]()
* [Core/App/Build/Dependencies.props:20]()
* [Core/App/Build/Modules.props:1-18]()

---

# Page: Application Core & Startup

# Application Core & Startup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Core/App/App.xaml
- Core/App/App.xaml.cs
- Core/App/Bootstrap/DependencyInjection.cs
- Core/App/MainWindow.xaml
- Core/App/MainWindow.xaml.cs

</details>



The **Application Core & Startup** layer serves as the foundation of the 天命 (Tianming) desktop environment. It manages the application lifecycle from initial process optimization and dependency injection to the orchestration of the main UI shell. This layer ensures that all framework services, module logic, and storage strategies are correctly wired and initialized before the user interacts with the editor.

### System Architecture Overview

The startup process follows a strict pipeline: Win32 process-level optimization → Dependency Injection (DI) composition → Bootstrap sequence → Authentication → Shell activation.

#### Core Startup Flow
The following diagram illustrates the transition from the OS entry point to the functional `MainWindow`.

**Diagram: Startup & Shell Initialization Flow**
```mermaid
graph TD
    subgraph "Process Initialization"
        A["App.xaml.cs:OnStartup"] --> B["Win32 Optimization"]
        B --> C["DependencyInjection:ConfigureServices"]
    end

    subgraph "Bootstrapping Pipeline"
        C --> D["BootstrapManager:Execute"]
        D --> E["Service Registration (Singletons/Transients)"]
        E --> F["Environment & Data Integrity Checks"]
    end

    subgraph "UI Activation"
        F --> G["SplashWindow / LoginWindow"]
        G --> H["MainWindow:InitializeComponent"]
        H --> I["ThreeColumnLayout Shell"]
    end

    style A stroke-width:2px
    style I stroke-width:2px
```
**Sources:** [Core/App/App.xaml.cs:88-155](), [Core/App/Bootstrap/DependencyInjection.cs:14-19]()

---

### 2.1 Bootstrapping & Dependency Injection

The application utilizes a centralized **Composition Root** to manage the complex graph of services required for AI generation and project management. The bootstrapping phase is not merely about loading UI; it involves process-level tuning and safety checks.

*   **Process Optimization**: On startup, the application elevates its priority to `High` and sets `GCLatencyMode.Interactive` to ensure UI responsiveness during heavy AI background tasks [Core/App/App.xaml.cs:97-101](). It also applies `PROCESS_POWER_THROTTLING_STATE` via Win32 API to prevent the OS from suspending background indexing [Core/App/App.xaml.cs:106-115]().
*   **DI Composition**: The `DependencyInjection` class registers over 100 services, including singletons like `AIService` and `ProjectManager`, and transients like `MainWindow` [Core/App/Bootstrap/DependencyInjection.cs:21-105]().
*   **Bootstrap Pipeline**: Managed by the `BootstrapManager` (detailed in the child page), this pipeline handles environment verification, data integrity hashing, and pre-warming AI embedding models.

For technical details on the DI container and the specific tasks in the bootstrap pipeline, see **[Bootstrapping & Dependency Injection](#2.1)**.

**Sources:** [Core/App/App.xaml.cs:136-155](), [Core/App/Bootstrap/DependencyInjection.cs:1-110]()

---

### 2.2 Main Window & UI Shell

The `MainWindow` acts as the primary host for the application's workspace. It is built around a custom chrome and a flexible layout system designed for long-form writing and AI interaction.

*   **ThreeColumnLayout**: The core shell is the `ThreeColumnLayout` component, which manages the navigation (left), the editor/dashboard (center), and the AI assistant/context panels (right) [Core/App/MainWindow.xaml:19]().
*   **Network Resilience**: The window implements a system-level network monitor using `NetworkChange`. It includes a **10-second debounce** mechanism to prevent flickering during brief connectivity drops [Core/App/MainWindow.xaml.cs:131-150](). When a persistent disconnect is detected, a `BusyOverlay` blocks the UI to prevent data desynchronization [Core/App/MainWindow.xaml:20-30]().
*   **Security & AppLock**: The shell integrates `AppLockSettings` to handle auto-locking via an inactivity timer and a "switch-lock" that triggers when the user switches windows [Core/App/App.xaml.cs:79-80](), [Core/App/MainWindow.xaml.cs:119-121]().

For details on the UI layout, network monitoring logic, and tray integration, see **[Main Window & UI Shell](#2.2)**.

**Sources:** [Core/App/MainWindow.xaml:1-32](), [Core/App/MainWindow.xaml.cs:70-129]()

---

### Core Entity Mapping

This table maps high-level application concepts to their specific implementation classes within the Core layer.

| Concept | Code Entity | File Path |
| :--- | :--- | :--- |
| **Composition Root** | `DependencyInjection` | [Core/App/Bootstrap/DependencyInjection.cs]() |
| **Main Shell** | `MainWindow` | [Core/App/MainWindow.xaml.cs]() |
| **Layout Engine** | `ThreeColumnLayout` | [Core/App/MainWindow.xaml]() |
| **Startup Logic** | `App.OnStartup` | [Core/App/App.xaml.cs]() |
| **Network Guard** | `EvaluateNetworkState` | [Core/App/MainWindow.xaml.cs]() |
| **Service Locator** | `ServiceLocator` | [Core/App/App.xaml.cs]() |

**Sources:** [Core/App/App.xaml.cs:139-147](), [Core/App/MainWindow.xaml.cs:188-213]()

---

# Page: Bootstrapping & Dependency Injection

# Bootstrapping & Dependency Injection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Core/App/App.xaml.cs
- Core/App/Bootstrap/DependencyInjection.cs

</details>



The bootstrapping process of the Tianming Novel AI Writer is a multi-stage pipeline designed to optimize process-level performance, establish a secure execution environment, and initialize the Dependency Injection (DI) container. The application utilizes a "Composition Root" pattern where all service lifetimes are centrally managed before the UI shell is presented to the user.

## Application Lifecycle

The application lifecycle is managed within `App.xaml.cs`, covering the transition from process initialization to the main execution loop and eventual shutdown.

### Startup Pipeline (OnStartup)
When the application starts, it executes several low-level Win32 optimizations before initializing the .NET runtime environment.

1.  **Process Optimization**: The process priority is set to `High` and `GCLatencyMode.Interactive` is enabled to ensure UI responsiveness during heavy AI generation tasks [Core/App/App.xaml.cs:97-100]().
2.  **Power Throttling**: The application calls `SetProcessInformation` to disable power throttling (Efficiency Mode) on Windows 11, ensuring the AI embedding and indexing tasks receive full CPU resources [Core/App/App.xaml.cs:106-113]().
3.  **Debug/Console Redirection**: If not in `--debug` mode, `stderr` is redirected to the `NUL` device to suppress native library noise [Core/App/App.xaml.cs:121-128]().
4.  **DI Composition**: The `DependencyInjection.ConfigureServices()` method is invoked to build the service provider [Core/App/App.xaml.cs:136]().
5.  **Security Initialization**: The `ProtectionService.SC()` task runs in the background to verify environment integrity [Core/App/App.xaml.cs:168-172]().

### Return to Login (ReturnToLogin)
The `ReturnToLogin` method handles session expiration or manual logout. It disposes of the current `MainWindow`, clears the `AuthTokenManager`, and re-initializes the `SplashWindow` to restart the authentication flow [Core/App/App.xaml.cs:157-159]().

### Shutdown (OnExit)
Upon exit, the application ensures data integrity by triggering the `PersistenceService` to flush all cached module data to disk and stops the `SystemThemeMonitor` [Core/App/App.xaml.cs:33-82]().

**Diagram: Application Startup Flow**
```mermaid
graph TD
    Start["Main() Entry"] --> Win32Opt["Win32: SetProcessInformation (Disable Throttling)"]
    Win32Opt --> GCOpt["GC: Interactive Latency Mode"]
    GCOpt --> DI["DependencyInjection: ConfigureServices()"]
    DI --> ServiceLoc["ServiceLocator: Populate Singletons"]
    ServiceLoc --> Prot["ProtectionService: SC() Integrity Check"]
    Prot --> Auth["ServerAuthService: Validate Token"]
    Auth --> UI["WindowFactory: Create SplashWindow"]
```
Sources: [Core/App/App.xaml.cs:88-185](), [Core/App/Bootstrap/DependencyInjection.cs:14-20]()

## Dependency Injection & Composition Root

The application uses `Microsoft.Extensions.DependencyInjection` to manage service lifetimes. The configuration is centralized in `DependencyInjection.cs`.

### Service Registration Categories
Services are registered with specific lifetimes based on their role in the system:

| Category | Lifetime | Examples |
| :--- | :--- | :--- |
| **Factories** | Singleton | `IWindowFactory`, `IViewFactory`, `IObjectFactory` |
| **Core Services** | Singleton | `AIService`, `ProjectManager`, `LoginService` |
| **Module Services** | Singleton | `CharacterRulesService`, `OutlineService`, `WorldRulesService` |
| **UI Components** | Transient | `LoginWindow`, `MainWindow`, `SplashWindow` |

### Composition Root Implementation
The `ConfigureServices` method acts as the single point of truth for the object graph. It also handles interface-to-implementation mapping, such as mapping `IAITextGenerationService` to the concrete `AIService` [Core/App/Bootstrap/DependencyInjection.cs:96-97]().

**Diagram: DI Entity Mapping**
```mermaid
classDiagram
    class ServiceProvider {
        <<Interface>>
        +GetRequiredService()
    }
    class DependencyInjection {
        +ConfigureServices() IServiceProvider
    }
    class AIService {
        <<Singleton>>
        +GenerateTextAsync()
    }
    class ProjectManager {
        <<Singleton>>
        +OpenProject()
    }
    class MainWindow {
        <<Transient>>
    }

    DependencyInjection ..> ServiceProvider : Creates
    ServiceProvider --> AIService : Resolves
    ServiceProvider --> ProjectManager : Resolves
    ServiceProvider --> MainWindow : Resolves
```
Sources: [Core/App/Bootstrap/DependencyInjection.cs:14-102]()

## BootstrapManager Task Pipeline

The application uses a structured sequence to "warm up" services before the user interacts with the editor. This pipeline is coordinated between `App.xaml.cs` and various framework initializers.

### Pipeline Stages
1.  **Environment Setup**: Loading `StoragePathHelper` to resolve data directories [Core/App/Bootstrap/DependencyInjection.cs:24]().
2.  **Data Integrity**: Reconciling file hashes and checking for pending flushes via the `ConsistencyReconciler`.
3.  **AI Pre-warm**: Initializing the `AIService` and loading the local ONNX embedding models for vector search [Core/App/Bootstrap/DependencyInjection.cs:95-101]().
4.  **UI Appearance**: `ThemeManager` loads the user's preferred theme and fonts before the first window renders [Core/App/App.xaml.cs:139]().

### Global Exception Handling
To prevent silent failures, `App.xaml.cs` subscribes to:
*   `DispatcherUnhandledException`: Captures UI thread crashes [Core/App/App.xaml.cs:10-11]().
*   `AppDomain.CurrentDomain.UnhandledException`: Captures background task failures.
*   `TaskScheduler.UnobservedTaskException`: Specifically for async/await errors in the AI pipeline.

Sources: [Core/App/App.xaml.cs:149-155](), [Core/App/Bootstrap/DependencyInjection.cs:30-67]()

## Process-Level Optimizations

The application utilizes native interop to ensure it runs as a high-priority desktop application, which is critical for the `Semantic Kernel` integration and local vector database operations.

### Win32 Imports
The application imports `kernel32.dll` to manage process behavior:
*   `SetProcessInformation`: Used with `PROCESS_POWER_THROTTLING_STATE` to prevent the OS from slowing down background indexing [Core/App/App.xaml.cs:53-64]().
*   `SetStdHandle`: Redirects error streams [Core/App/App.xaml.cs:51-52]().

### Memory Management
The `MemoryOptimizationService` is registered as a singleton to periodically trim the working set during idle periods, preventing the large LLM context buffers from consuming excessive RAM [Core/App/Bootstrap/DependencyInjection.cs:71]().

Sources: [Core/App/App.xaml.cs:34-70](), [Core/App/Bootstrap/DependencyInjection.cs:70-75]()

---

# Page: Main Window & UI Shell

# Main Window & UI Shell

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Core/App/App.xaml
- Core/App/MainWindow.xaml
- Core/App/MainWindow.xaml.cs

</details>



The `MainWindow` serves as the primary container and UI shell for the Tianming Novel AI Writer application. It implements a custom window chrome, manages high-level application states such as network connectivity and security locking, and integrates the core workspace layout.

## 1. UI Architecture & Custom Chrome

The window is defined as a borderless, transparent container `[Core/App/MainWindow.xaml:13-15]()` that hosts the `ThreeColumnLayout` component. This layout provides the structural foundation for the application's navigation, editor, and auxiliary panels.

### Window Chrome Implementation
Since `WindowStyle="None"`, the standard Windows title bar is replaced by custom controls within the `ThreeColumnLayout`. The `MainWindow` constructor hooks into these controls to provide standard windowing behavior:
*   **Drag Support**: Implemented via `MouseLeftButtonDown` calling `DragMove()` `[Core/App/MainWindow.xaml.cs:88-101]()`.
*   **Window State Management**: Minimize, Maximize/Restore, and Close actions are bound to the `LayoutComponent` buttons `[Core/App/MainWindow.xaml.cs:79-86]()`.

### Component Hierarchy
The root `Grid` contains two primary layers:
1.  **Layout Layer**: The `ThreeColumnLayout` (`LayoutComponent`) which manages the workspace `[Core/App/MainWindow.xaml:19]()`.
2.  **Overlay Layer**: A `BusyOverlay` used for blocking UI interaction during network outages, controlled by the `IsNetworkBlocked` property `[Core/App/MainWindow.xaml:20-30]()`.

**Sources:** `[Core/App/MainWindow.xaml:1-32]()`, `[Core/App/MainWindow.xaml.cs:70-101]()`.

## 2. Network Monitoring & Debounce Logic

The application monitors system network status to prevent data corruption or AI service failures during intermittent connectivity.

### Implementation Details
*   **Initialization**: Monitoring starts when the window is loaded `[Core/App/MainWindow.xaml.cs:107]()` by subscribing to `NetworkChange.NetworkAvailabilityChanged` and `NetworkAddressChanged` `[Core/App/MainWindow.xaml.cs:140-141]()`.
*   **10-Second Debounce**: To avoid flickering or blocking the user during brief network hiccups, the application uses a `CancellationTokenSource` (`_networkDebounceCts`) to delay the "Network Blocked" state by 10 seconds `[Core/App/MainWindow.xaml.cs:224-235]()`.
*   **State Recovery**: Once the network is restored, the debounce timer is cancelled. If the UI was already blocked, the system initiates a re-login sequence via `BeginReloginAfterNetworkRestored()` `[Core/App/MainWindow.xaml.cs:207-212]()`.

### Network State Data Flow
| Property / Method | Description |
| :--- | :--- |
| `IsNetworkBlocked` | DependencyProperty that toggles the `BusyOverlay` visibility `[Core/App/MainWindow.xaml.cs:51-55]()`. |
| `EvaluateNetworkState` | Core logic that checks `NetworkInterface.GetIsNetworkAvailable()` `[Core/App/MainWindow.xaml.cs:188-213]()`. |
| `StartNetworkDebounceLock` | Initiates the 10s countdown before showing the "Disconnected" UI `[Core/App/MainWindow.xaml.cs:215-240]()`. |

**Sources:** `[Core/App/MainWindow.xaml.cs:131-252]()`.

## 3. Security & AppLock (Password Protection)

`MainWindow` integrates with `PasswordProtectionService` to secure the application during inactivity or when the user switches away.

### Security Mechanisms
1.  **Auto-Lock (Inactivity)**: The window monitors `PreviewMouseDown` via `OnGlobalMouseDown` `[Core/App/MainWindow.xaml.cs:121]()`. Every interaction resets the inactivity timer in `PasswordProtectionService` `[Core/App/MainWindow.xaml.cs:338-341]()`.
2.  **Switch-Lock**: If enabled in settings, the application locks itself when the window loses focus (`Deactivated` event) `[Core/App/MainWindow.xaml.cs:321-331]()`.
3.  **Lock Execution**: When a lock trigger occurs, `ShowLockOverlay()` is called, which instantiates a `LockWindow` as a modal dialog `[Core/App/MainWindow.xaml.cs:343-360]()`.

### AppLock State Diagram
The following diagram illustrates the transition between Active and Locked states managed by `MainWindow`.

```mermaid
graph TD
    subgraph "MainWindow State Management"
        A["Active State"] -- "Inactivity (Timer)" --> B["Lock Triggered"]
        A -- "Deactivated (Switch-Lock Enabled)" --> B
        B -- "ShowLockOverlay()" --> C["LockWindow (Modal)"]
        C -- "Correct Password" --> A
        A -- "OnGlobalMouseDown" --> D["Reset Inactivity Timer"]
        D --> A
    end

    style C stroke-width:2px
```
**Sources:** `[Core/App/MainWindow.xaml.cs:302-360]()`.

## 4. TrayIcon & System Integration

The `TrayIconService` manages the application's presence in the Windows System Tray, allowing the app to run in the background or provide quick access.

### Integration Points
*   **Initialization**: The service is initialized during `MainWindow` construction `[Core/App/MainWindow.xaml.cs:103]()`.
*   **Visibility**: The service is notified of window state changes (Minimized/Normal) to update tray context menus or icon behavior `[Core/App/MainWindow.xaml.cs:268-285]()`.
*   **Cleanup**: On window close, `TrayIconService.Dispose()` is called to remove the icon from the taskbar `[Core/App/MainWindow.xaml.cs:262]()`.

### UI Shell Code Entity Mapping
This diagram maps UI components to their underlying implementation classes.

```mermaid
classDiagram
    class MainWindow {
        +IsNetworkBlocked: bool
        +NetworkOverlayMessage: string
        +EvaluateNetworkState()
        +ShowLockOverlay()
    }
    class ThreeColumnLayout {
        +MinimizeBtn: Button
        +MaximizeBtn: Button
        +CloseBtn: Button
    }
    class BusyOverlay {
        +IsBusy: bool
        +OverlayContent: object
    }
    class TrayIconService {
        +Initialize(Window)
        +UpdateState()
    }
    class PasswordProtectionService {
        +ResetInactivityTimer()
        +CheckLockRequirements()
    }

    MainWindow *-- ThreeColumnLayout : "LayoutComponent"
    MainWindow *-- BusyOverlay : "Network UI Block"
    MainWindow ..> TrayIconService : "Lifecycle Management"
    MainWindow ..> PasswordProtectionService : "Security Triggers"
```

**Sources:** `[Core/App/MainWindow.xaml:19-20]()`, `[Core/App/MainWindow.xaml.cs:103-129]()`, `[Core/App/MainWindow.xaml.cs:254-265]()`.

---

# Page: Framework Layer

# Framework Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Core/App/Build/Build.props
- Core/App/Build/Framework.props

</details>



The **Framework Layer** provides the foundational infrastructure and reusable UI components that support the entire application. It is designed to be domain-agnostic, handling cross-cutting concerns such as theme management, standardized UI controls, notification dispatching, user authentication, and system-level configurations.

By abstracting these low-level details, the Framework layer allows the [Services Layer](#4) and [Feature Modules](#5) to focus on novel-writing logic while maintaining a consistent user experience and robust operational environment.

## Architecture Overview

The Framework layer is organized into specialized sub-systems, each responsible for a specific aspect of the application's infrastructure.

### Bridge: System Names to Code Entities

The following diagram maps high-level framework responsibilities to their primary implementation classes and file locations.

**Framework Infrastructure Mapping**
```mermaid
graph TD
    subgraph "Framework Layer"
        [AppearanceSubsystem] --> ThemeManager["ThemeManager.cs"]
        [AppearanceSubsystem] --> FontManager["FontManager.cs"]
        
        [UIWorkspace] --> WorkspaceLayout["WorkspaceLayout.xaml"]
        [UIWorkspace] --> PanelComm["PanelCommunicationService.cs"]
        
        [UserSecurity] --> LoginService["LoginService.cs"]
        [UserSecurity] --> AppLock["AppLockSettings.cs"]
        
        [NotificationStack] --> NotifMgmt["NotificationManagement.cs"]
        [NotificationStack] --> SoundLib["SoundLibrary.cs"]
        
        [SystemSettings] --> ProxyChain["ProxyChain.cs"]
        [SystemSettings] --> LogRotation["LogRotation.cs"]
    end

    style ThemeManager stroke-dasharray: 5 5
    style WorkspaceLayout stroke-dasharray: 5 5
```
**Sources:** [Core/App/Build/Framework.props:66-95](), [Core/App/Build/Framework.props:122-150]()

## Sub-System Overviews

### 3.1 Appearance: Themes, Animations & Fonts
This sub-system manages the visual identity of the application. It includes the `ThemeManager` for runtime switching between built-in and custom themes, and the `AutoTheme` system which uses `SunCalculator` and `SystemThemeMonitor` to synchronize the UI with environmental factors. It also handles complex font requirements, including ligature detection and monospace support for the editor.
*   **Key Entities:** `ThemeManager`, `ThemeTransitionService`, `FontManager`, `AIColorSchemeService`.
*   **For details, see [Appearance: Themes, Animations & Fonts](#3.1).**

### 3.2 Common Controls, Converters & Helpers
The application utilizes a library of 78+ standardized reusable components located in `Framework/Common`. This includes specialized UI controls like `SearchTextBox` and `TwoColumnEditorLayout`, as well as MVVM primitives like `RelayCommand` and `ObservableObject` that are globally available via `Build.props`.
*   **Key Entities:** `StandardDialog`, `ToastNotification`, `RelayCommand`, `StoragePathHelper`.
*   **Sources:** [Core/App/Build/Build.props:4-16](), [Core/App/Build/Framework.props:100-115]()
*   **For details, see [Common Controls, Converters & Helpers](#3.2).**

### 3.3 ViewModel Base Classes
To ensure architectural consistency and reduce boilerplate, the framework provides a hierarchy of ViewModel base classes. `DataManagementViewModelBase` alone provides a 70% reduction in code for standard tree-based data management (characters, locations, etc.), while the `AIGenerationConfig` system provides a unified way to handle AI input/output field mapping.
*   **Key Entities:** `DataManagementViewModelBase`, `TreeDataViewModelBase`, `SmartFieldExtractor`.
*   **For details, see [ViewModel Base Classes](#3.3).**

### 3.4 UI Workspace: Panels & Editor
The `ThreeColumnLayout` defines the primary interaction model. The framework manages the orchestration between the `LeftPanel` (navigation), `CenterPanel` (Chapter Editor/Dashboard), and `RightPanel` (AI Conversation). The `PanelCommunicationService` enables decoupled messaging between these distinct UI regions.
*   **Key Entities:** `WorkspaceLayout`, `EditorTabManager`, `ChapterMarkdownEditorViewModel`, `PanelCommunicationService`.
*   **Sources:** [Core/App/Build/Framework.props:26-56]()
*   **For details, see [UI Workspace: Panels & Editor](#3.4).**

### 3.5 Notifications System
A multi-channel notification stack that supports UI toasts, system-level Windows notifications (via `Microsoft.Toolkit.Uwp.Notifications`), and an audio sub-system. It includes features for notification history and a "Do Not Disturb" mode to prevent interruptions during writing sessions.
*   **Key Entities:** `NotificationManagement`, `SoundLibrary`, `VoiceBroadcast` (TTS).
*   **Sources:** [Core/App/Build/Framework.props:122-140]()
*   **For details, see [Notifications System](#3.5).**

### 3.6 System Settings
This sub-system handles technical configurations including network proxy management (PAC scripts, `ProxyChain`), diagnostic logging with rotation, and application health monitoring. It also manages SSL certificate updates and data cleanup routines.
*   **Key Entities:** `ProxyChain`, `LogRotation`, `AppInfoSettings`.
*   **Sources:** [Core/App/Build/Framework.props:142-155]()
*   **For details, see [System Settings](#3.6).**

### 3.7 User Account & Security
Manages the user lifecycle from splash screen and login to profile management. It supports OAuth integration (GitHub, Google, WeChat, etc.) and provides high-security features like `AppLockSettings` (auto-lock on inactivity) and `zxcvbn` password strength validation.
*   **Key Entities:** `LoginService`, `UserProfileService`, `AppLockSettings`, `LoginHistory`.
*   **Sources:** [Core/App/Build/Framework.props:158-185]()
*   **For details, see [User Account & Security](#3.7).**

## Core Framework Relationships

The diagram below illustrates how framework services interact to support a typical UI operation (e.g., opening a protected project).

**Framework Service Interaction Flow**
```mermaid
sequenceDiagram
    participant UI as WorkspaceLayout
    participant Sec as AppLockSettings
    participant User as LoginService
    participant Notif as NotificationManagement
    participant Theme as ThemeManager

    UI->>Sec: Check Lock Status [AppLockSettings.cs]
    Sec-->>UI: Locked
    UI->>User: Request Auth [LoginService.cs]
    User-->>UI: Auth Success
    UI->>Theme: Apply User Preference [ThemeManager.cs]
    UI->>Notif: Notify "Welcome Back" [NotificationManagement.cs]
```
**Sources:** [Core/App/Build/Framework.props:78-80](), [Core/App/Build/Framework.props:158-165]()

---

# Page: Appearance: Themes, Animations & Fonts

# Appearance: Themes, Animations & Fonts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Framework/Appearance/Animation/LoadingAnimation/LoadingAnimationService.cs
- Framework/Appearance/Animation/LoadingAnimation/LoadingAnimationView.xaml
- Framework/Appearance/Animation/ThemeTransition/EasingFunctions.cs
- Framework/Appearance/Animation/ThemeTransition/ThemeTransitionService.cs
- Framework/Appearance/Animation/ThemeTransition/ThemeTransitionView.xaml
- Framework/Appearance/Animation/ThemeTransition/ThemeTransitionViewModel.cs
- Framework/Appearance/Animation/UIResolution/UIResolutionService.cs
- Framework/Appearance/AutoTheme/ConflictResolver.cs
- Framework/Appearance/AutoTheme/SystemFollow/SceneDetector.cs
- Framework/Appearance/AutoTheme/SystemFollow/SystemFollowController.cs
- Framework/Appearance/AutoTheme/SystemFollow/SystemThemeMonitor.cs
- Framework/Appearance/AutoTheme/TimeBased/HolidayLibrary.cs
- Framework/Appearance/AutoTheme/TimeBased/SunCalculator.cs
- Framework/Appearance/AutoTheme/TimeBased/TimeScheduleService.cs
- Framework/Appearance/AutoTheme/TimeBased/TimelineControl.xaml
- Framework/Appearance/Font/FontConfigurationSettings.cs
- Framework/Appearance/Font/FontManager.cs
- Framework/Appearance/Font/Services/FontFallbackService.cs
- Framework/Appearance/Font/Services/LigatureDetector.cs
- Framework/Appearance/Font/Services/MonospaceFontDetector.cs
- Framework/Appearance/IntelligentGeneration/AIColorScheme/AIColorSchemeView.xaml
- Framework/Appearance/IntelligentGeneration/AIColorScheme/AIColorSchemeViewModel.cs
- Framework/Appearance/IntelligentGeneration/GenerationHistory/GenerationHistoryView.xaml

</details>



The Appearance sub-system provides a comprehensive framework for managing the visual state of the application. It encompasses runtime theme switching, automated theme triggers (system-based and time-based), sophisticated loading animations, UI scaling, and a robust font management system tailored for Chinese web fiction authors.

## Theme Management & Transitions

The core of the appearance system is the `ThemeManager`, which handles the registration and switching of visual themes. To provide a premium user experience, the `ThemeTransitionService` orchestrates visual transitions during theme changes.

### Theme Transition Pipeline
When a theme switch is triggered, the `ThemeTransitionService` captures the current UI state and applies animations to the container. It supports standard effects (Slide, Blur, Rotate) and complex combinations.

| Class | Responsibility |
| :--- | :--- |
| `ThemeManager` | Manages active `ResourceDictionary` and theme state. |
| `ThemeTransitionService` | Executes Storyboard-based animations during theme swaps [Framework/Appearance/Animation/ThemeTransition/ThemeTransitionService.cs:10-11](). |
| `EasingFunctions` | Provides mathematical curves (Elastic, Bounce, Cubic) for smooth motion [Framework/Appearance/Animation/ThemeTransition/EasingFunctions.cs:22-23](). |
| `ThemeTransitionViewModel` | Handles UI logic for configuring duration, FPS targets, and effect presets [Framework/Appearance/Animation/ThemeTransition/ThemeTransitionViewModel.cs:18-19](). |

**Sources:** [Framework/Appearance/Animation/ThemeTransition/ThemeTransitionService.cs](), [Framework/Appearance/Animation/ThemeTransition/EasingFunctions.cs](), [Framework/Appearance/Animation/ThemeTransition/ThemeTransitionViewModel.cs]()

## Auto-Theme Sub-system

The application can automatically switch themes based on system settings or environmental factors. This is managed through two primary controllers coordinated by a `ConflictResolver`.

### System Follow (SystemThemeMonitor)
The `SystemThemeMonitor` utilizes Win32 API and Registry monitoring to detect Windows-level theme changes.
*   **Registry Path:** `Software\Microsoft\Windows\CurrentVersion\Themes\Personalize\AppsUseLightTheme` [Framework/Appearance/AutoTheme/SystemFollow/SystemThemeMonitor.cs:138-140]().
*   **Scene Detection:** The `SceneDetector` identifies current user activity (e.g., "Working", "Entertainment") by scanning running processes like `WINWORD`, `Code`, or `Spotify` to prevent intrusive theme switches during critical tasks [Framework/Appearance/AutoTheme/SystemFollow/SceneDetector.cs:118-140]().

### Time-Based Triggers
The `TimeScheduleService` manages theme transitions based on clock time or solar position.
*   **SunCalculator:** Calculates sunrise and sunset times based on geographic coordinates to align the UI with natural light cycles.
*   **HolidayLibrary:** Contains pre-defined data for Chinese national holidays (2024-2030) to allow for festive theme overrides [Framework/Appearance/AutoTheme/TimeBased/HolidayLibrary.cs:11-16]().

### Conflict Resolution Logic
When multiple triggers (e.g., a "Dark" system preference vs. a "Holiday" festive theme) overlap, the `ConflictResolver` evaluates the `Priority` property of each `ThemeRequest` [Framework/Appearance/AutoTheme/ConflictResolver.cs:18-54]().

**Entity Association: Auto-Theme Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Environment"]
        B["Time of Day"]
        C["System Settings"]
    end

    subgraph "Code Entity Space"
        D["SystemThemeMonitor"]
        E["SunCalculator"]
        F["SceneDetector"]
        G["ConflictResolver"]
        H["ThemeManager"]
    end

    A --> F
    B --> E
    C --> D
    D -- "ThemeRequest" --> G
    E -- "ThemeRequest" --> G
    F -- "DisableSwitching" --> G
    G -- "ResolvedTheme" --> H
```
**Sources:** [Framework/Appearance/AutoTheme/SystemFollow/SystemThemeMonitor.cs](), [Framework/Appearance/AutoTheme/SystemFollow/SceneDetector.cs](), [Framework/Appearance/AutoTheme/ConflictResolver.cs](), [Framework/Appearance/AutoTheme/TimeBased/HolidayLibrary.cs]()

## Loading & Resolution Services

### LoadingAnimationService
This service provides a non-blocking overlay for long-running tasks. It features:
*   **Minimum Display Time:** Prevents "flicker" for fast operations [Framework/Appearance/Animation/LoadingAnimation/LoadingAnimationService.cs:141-145]().
*   **Execution Wrapper:** `ExecuteWithLoading<T>` automatically shows the spinner if a task exceeds a defined `DelayTime` [Framework/Appearance/Animation/LoadingAnimation/LoadingAnimationService.cs:172-198]().

### UIResolutionService
Handles high-DPI scaling and window sizing across different monitor configurations.
*   **Global Scaling:** Uses `UIScaleHelper` to apply `LayoutTransform` to window root elements [Framework/Appearance/Animation/UIResolution/UIResolutionService.cs:181-187]().
*   **Automatic Centering:** Calculates `Left` and `Top` positions based on `SystemParameters.PrimaryScreenWidth` [Framework/Appearance/Animation/UIResolution/UIResolutionService.cs:134-135]().

**Sources:** [Framework/Appearance/Animation/LoadingAnimation/LoadingAnimationService.cs](), [Framework/Appearance/Animation/UIResolution/UIResolutionService.cs]()

## Font Management

The `FontManager` is a specialized sub-system designed to handle the complexities of Chinese typography and editor-specific requirements.

### Key Components
1.  **Ligature & Monospace Detection:**
    *   `LigatureDetector`: Identifies if a font supports programming ligatures (e.g., Fira Code).
    *   `MonospaceFontDetector`: Determines if a font is fixed-width, which is essential for the editor's "Zen Mode" and alignment [Framework/Appearance/Font/Services/MonospaceFontDetector.cs]().
2.  **Font Fallback Service:**
    *   `FontFallbackService`: Ensures that if a preferred font is missing, a visually similar alternative is selected (e.g., falling back from a specific "Kaiti" font to a system-standard "Microsoft YaHei").
3.  **Editor/UI Split:**
    *   Allows users to set different fonts for the UI (prioritizing readability) and the Editor (prioritizing writing comfort).

**Sources:** [Framework/Appearance/Font/FontManager.cs](), [Framework/Appearance/Font/Services/MonospaceFontDetector.cs](), [Framework/Appearance/Font/Services/FontFallbackService.cs]()

## Intelligent Generation

The system includes AI-driven appearance features located in `IntelligentGeneration`.

*   **AIColorSchemeService:** Uses LLMs to generate harmonious color palettes based on text descriptions (e.g., "A theme inspired by a misty bamboo forest") [Framework/Appearance/IntelligentGeneration/AIColorScheme/AIColorSchemeViewModel.cs]().
*   **ImageColorPicker:** Extracts dominant color schemes from user-provided background images to create a cohesive UI look.

**Entity Association: Intelligent Generation Flow**
```mermaid
graph LR
    subgraph "Input"
        Prompt["'Misty Forest'"]
        Image["Background.jpg"]
    end

    subgraph "Services"
        AIC["AIColorSchemeService"]
        ICP["ImageColorPicker"]
    end

    subgraph "Storage & Application"
        GHV["GenerationHistoryView"]
        TM["ThemeManager"]
    end

    Prompt --> AIC
    Image --> ICP
    AIC -- "Palette" --> TM
    ICP -- "Palette" --> TM
    AIC -- "Log" --> GHV
```
**Sources:** [Framework/Appearance/IntelligentGeneration/AIColorScheme/AIColorSchemeViewModel.cs](), [Framework/Appearance/IntelligentGeneration/GenerationHistory/GenerationHistoryView.xaml]()

---

# Page: Common Controls, Converters & Helpers

# Common Controls, Converters & Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Core/App/Build/Build.props

</details>



The `Framework/Common` namespace provides the foundational UI and logic building blocks for the Tianming Novel AI Writer. This layer contains 78 standardized, reusable components designed to ensure UI consistency across modules (Design, Generate, Validate) and to simplify MVVM development. These components are globally accessible via the `Build.props` auto-include system [Core/App/Build/Build.props:4-16]().

## UI Controls & Layouts

The application utilizes a set of specialized WPF controls tailored for text-heavy AI generation workflows.

### Specialized Input & Navigation
*   **SearchTextBox**: An enhanced text input control with integrated clear buttons and debounced search triggers.
*   **DataTreeView**: A customized TreeView optimized for hierarchical data management (Volumes, Chapters, Characters), supporting drag-and-drop and context-aware styling.
*   **DualTabContainer**: A tab control designed for side-by-side comparison or multi-context editing, frequently used in the "Generate" module to compare AI outputs.

### Editor & Content Visualization
*   **TwoColumnEditorLayout**: The standard layout for data entry, providing a label column and an input/control column.
*   **Markdown Components**: A suite of controls for rendering AI-generated Markdown content, including support for tables and emphasis.
*   **CodeBlockViewer**: Used primarily in the AI Assistant module to display structured data or prompts with syntax highlighting.
*   **TokenStatistics**: A status bar component that visualizes AI token usage and costs in real-time.

### Feedback & Overlays
*   **BusyOverlay**: A full-screen or container-level overlay that blocks user interaction during long-running tasks (e.g., AI generation or network calls) [Core/App/Build/Build.props:13-13]().
*   **ToastNotification**: Lightweight, non-intrusive popups for transient status updates.
*   **StandardDialog**: A unified base for modal interactions, ensuring consistent button placement and styling across the application [Core/App/Build/Build.props:14-14]().

### UI Component Data Flow
The following diagram illustrates how Common Controls interact with the Framework's UI services.

**UI Component Integration Architecture**
```mermaid
graph TD
    subgraph "View Space (XAML)"
        A["StandardDialog"] -- "uses" --> B["BusyOverlay"]
        C["TwoColumnEditorLayout"] -- "contains" --> D["SearchTextBox"]
        E["MarkdownViewer"] -- "uses" --> F["CodeBlockViewer"]
    end

    subgraph "Framework Logic (C#)"
        G["RelayCommand"] -- "triggers" --> H["ToastNotification"]
        I["ObservableObject"] -- "updates" --> J["TokenStatistics"]
    end

    subgraph "Service Layer"
        K["AIService"] -- "pushes data" --> J
        L["ThemeManager"] -- "applies styles" --> A
    end

    D -- "Search Logic" --> I
    H -- "UI Feedback" --> A
```
Sources: [Core/App/Build/Build.props:12-15]()

## Converters & Behaviors

Converters and behaviors bridge the gap between raw data models and the visual representation in XAML.

### Standard Converters
*   **Visibility Converters**: `BooleanToVisibilityConverter`, `NullToVisibilityConverter`, and `InverseBooleanToVisibilityConverter` for conditional UI rendering.
*   **Value Converters**: `StringFormatConverter` for dynamic text shaping and `DateTimeToHumanizedConverter` for relative time display.
*   **Comparison Converters**: `EqualityToBooleanConverter` used to highlight selected items in lists or tree views.
*   **Layout Converters**: `MathConverter` for dynamic UI scaling and coordinate calculation.

### Interactive Behaviors
*   **FocusBehavior**: Automatically sets focus to specific controls upon view loading or property changes.
*   **SmoothScrollBehavior**: Enhances the standard WPF ScrollViewer with eased scrolling, primarily used in the long-form Chapter Editor.

## MVVM & Logic Helpers

The framework provides a robust set of utilities to reduce boilerplate in ViewModels and Services.

### Core MVVM Support
*   **RelayCommand**: A lightweight `ICommand` implementation for binding UI actions to ViewModel methods [Core/App/Build/Build.props:12-12]().
*   **ObservableObject**: The base class for all data-bound entities, implementing `INotifyPropertyChanged` with caller-member-name support [Core/App/Build/Build.props:12-12]().

### Storage & Path Helpers
*   **StoragePathHelper**: Centralizes path resolution for the application's structured storage (Config, Framework, Modules, Services), ensuring data is stored in the correct sub-directories [Core/App/Build/Build.props:10-10]().

### SmartFieldExtractor Service
The `SmartFieldExtractor` is a specialized service used during AI generation. It identifies and extracts structured data (like character names, faction traits, or plot points) from unstructured AI text responses using regex-based strategies and field aliases.

**Data Extraction Flow**
```mermaid
graph LR
    subgraph "Natural Language Space"
        A["Raw AI Response Text"]
    end

    subgraph "SmartFieldExtractor Logic"
        B["FieldAlias Mapping"]
        C["Regex Strategy"]
        D["Extraction Engine"]
    end

    subgraph "Code Entity Space"
        E["ViewModel Property"]
        F["Design Element (Character/Faction)"]
    end

    A --> D
    B --> D
    C --> D
    D --> E
    D --> F
```
Sources: [Core/App/Build/Build.props:8-8](), [Core/App/Build/Build.props:15-15]()

## Namespace Organization

All common helpers are organized into logical sub-namespaces and are automatically included in every file via `Build.props`.

| Namespace | Responsibility |
| :--- | :--- |
| `TM.Framework.Common.Helpers.UI` | UI-specific utilities (Color, DPI, Resolution) |
| `TM.Framework.Common.Helpers.Validation` | Data validation and integrity checking |
| `TM.Framework.Common.Helpers.Security` | Encryption, hashing, and password protection |
| `TM.Framework.Common.Helpers.Storage` | File system operations and path management |
| `TM.Framework.Common.Helpers.MVVM` | Command and Notification base classes |
| `TM.Framework.Common.Controls.Feedback` | Toasts, overlays, and progress indicators |

Sources: [Core/App/Build/Build.props:6-15]()

---

# Page: UI Workspace: Panels & Editor

# UI Workspace: Panels & Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Core/App/Build/Framework.props
- Core/App/MainWindow.xaml

</details>



The UI Workspace architecture in 天命 (Tianming) is built around a flexible, three-column design that facilitates a seamless transition between high-level project planning and low-level chapter editing. The workspace is managed by the `ThreeColumnLayout` component, which orchestrates the navigation, content editing, and AI assistance panels.

### Workspace Architecture Overview

The application utilizes a specialized layout system defined in `ThreeColumnLayout.xaml`. This system divides the interface into three functional zones: the **LeftPanel** (Navigation), the **CenterPanel** (Editor/Content), and the **RightPanel** (AI Conversation/Context).

#### Workspace Layout Implementation
The layout is integrated directly into the `MainWindow` and serves as the primary container for all writing activities. It manages the visibility and relative widths of the panels, allowing users to focus on specific tasks like "Design" or "Write" while maintaining access to the AI assistant.

| Component | Role | Primary ViewModels/Classes |
| :--- | :--- | :--- |
| **LeftPanel** | Module navigation and project structure. | `LeftPanelViewModel`, `ProjectManager` |
| **CenterPanel** | Document editing and dashboard views. | `ChapterMarkdownEditorViewModel`, `EditorTabManager` |
| **RightPanel** | AI chat and context-aware assistance. | `SKConversationViewModel`, `RightPanelViewModel` |
| **BottomPanel** | Validation reports and status feedback. | `ValidationReportViewModel`, `PanelCommunicationService` |

**Sources:**
- [Core/App/MainWindow.xaml:19-19]()
- [Core/App/Build/Framework.props:8-12]()
- [Core/App/Build/Framework.props:32-36]()

### CenterPanel: Editor & Tab Management

The `CenterPanel` is the core of the workspace, hosting the `ChapterMarkdownEditor`. It uses a tabbed interface managed by the `EditorTabManager` to handle multiple open documents, including chapters, world-building plans, and the project dashboard.

#### Editor Implementation
The `ChapterMarkdownEditor` provides a Markdown-based writing environment. It communicates content changes through `ContentModifiedEventArgs` to trigger auto-save and consistency checks.

- **EditorTabManager**: Manages the lifecycle of tabs (Open, Close, Switch). It tracks the active `Chapter` or `PlanView`.
- **PlanView & PlanViewModel**: Specialized view for high-level novel planning, outline design, and volume organization.
- **DashboardView & HomepageView**: Entry points for project statistics, recent activity, and quick-access tools.

**Sources:**
- [Core/App/Build/Framework.props:52-57]()
- [Core/App/Build/Framework.props:26-30]()

### RightPanel: AI Conversation & Modes

The `RightPanel` is dedicated to the AI Assistant, powered by Semantic Kernel (SK). It is primarily driven by the `SKConversationViewModel`, which handles real-time interaction between the author and the AI models.

#### Key Components
- **SKConversationViewModel**: Orchestrates the chat flow, including prompt building and response streaming.
- **Conversation Modes**: Defined in `Framework/UI/Workspace/RightPanel/Modes/`, these allow the assistant to switch between "Writer Mode" (focused on text generation) and "Researcher Mode" (focused on world-building consistency).
- **Context Integration**: The RightPanel has direct access to the `WorkScopeService` to ensure the AI understands the current project context.

**Sources:**
- [Core/App/Build/Framework.props:40-43]()
- [Core/App/Build/Framework.props:51-51]()

### Cross-Panel Communication

To ensure synchronization between the three columns (e.g., clicking a chapter in the LeftPanel opens it in the CenterPanel), the system employs the `PanelCommunicationService`.

#### Data Flow and Messaging
The `PanelCommunicationService` acts as a message broker using a Publish/Subscribe pattern or direct service calls.

**Workspace Communication Diagram**
```mermaid
graph TD
    subgraph "Workspace Shell"
        TCL["ThreeColumnLayout"]
    end

    subgraph "Services"
        PCS["PanelCommunicationService"]
        ETM["EditorTabManager"]
    end

    subgraph "Panels"
        LP["LeftPanel (Navigation)"]
        CP["CenterPanel (Editor)"]
        RP["RightPanel (AI Assistant)"]
    end

    LP -- "NavigateToChapter(chapterId)" --> PCS
    PCS -- "OpenTab(chapterId)" --> ETM
    ETM -- "UpdateView" --> CP
    
    CP -- "ContentChanged" --> PCS
    PCS -- "UpdateContext" --> RP
    
    RP -- "InsertText(suggestion)" --> PCS
    PCS -- "AppendToActiveEditor" --> CP
```

**Sources:**
- [Core/App/Build/Framework.props:44-47]()
- [Core/App/Build/Framework.props:53-53]()

### Validation and Feedback

The `ValidationReport` panel (often appearing as a bottom drawer or overlay) provides real-time feedback on the consistency of the manuscript.

- **UnifiedValidationService**: Orchestrates validation across world rules, character traits, and plot logic.
- **ValidationReportViewModel**: Aggregates errors and warnings from the `ValidationReportService` and displays them to the user with "Jump to Location" capabilities.

**Sources:**
- [Core/App/Build/Framework.props:26-30]()

### Code Entity Mapping

The following diagram maps the logical workspace components to their specific implementation classes in the codebase.

**UI Workspace Entity Map**
```mermaid
classDiagram
    class "ThreeColumnLayout" as TCL {
        +LeftPanel
        +CenterPanel
        +RightPanel
    }
    class "ChapterMarkdownEditorViewModel" as CMEV {
        +CurrentContent: string
        +SaveCommand: ICommand
    }
    class "EditorTabManager" as ETM {
        +Tabs: ObservableCollection
        +ActiveTab: TabItem
        +OpenChapter(id)
    }
    class "SKConversationViewModel" as SKCV {
        +ChatHistory: List
        +SendMessageAsync()
    }
    class "PanelCommunicationService" as PCS {
        +NotifyContentChanged()
        +RequestNavigation()
    }

    TCL *-- ETM : "manages center"
    TCL *-- SKCV : "manages right"
    ETM o-- CMEV : "contains"
    CMEV ..> PCS : "reports changes"
    SKCV ..> PCS : "receives context"
```

**Sources:**
- [Core/App/Build/Framework.props:27-27]()
- [Core/App/Build/Framework.props:41-41]()
- [Core/App/Build/Framework.props:45-45]()
- [Core/App/Build/Framework.props:53-54]()

---

# Page: Notifications System

# Notifications System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Core/App/Build/Dependencies.props
- Core/App/Build/Framework.props

</details>



The Notifications System in the 天命 (Tianming) AI novel writer is a comprehensive framework responsible for delivering multi-channel feedback to the user. It encompasses visual toasts, historical logging, audible cues, Text-to-Speech (TTS) broadcasts, and native Windows system tray notifications.

## 1. Notification Management Stack

The core of the system resides in `Framework/Notifications/NotificationManagement`. This sub-system manages the lifecycle of internal application notifications, including their types, persistence in history, and user preferences such as "Do Not Disturb" (DND) mode.

### 1.1 Notification Types and History
The system categorizes notifications into several types (Information, Success, Warning, Error, AI Insight). Each notification is captured by the `NotificationHistoryService` to allow users to review past alerts that may have faded from the UI.

*   **NotificationManagementService**: The primary orchestrator for dispatching notifications.
*   **NotificationHistoryViewModel**: Manages the collection of historical notifications for display in the UI.

### 1.2 Data Flow: Notification Dispatch
The following diagram illustrates how a notification request from a Service or ViewModel propagates through the management stack.

**Notification Dispatch Sequence**
```mermaid
sequenceDiagram
    participant App as "Any Service/ViewModel"
    participant NMS as "NotificationManagementService"
    participant NHS as "NotificationHistoryService"
    participant DND as "DoNotDisturbManager"
    participant UI as "ToastNotification Control"

    App->>NMS: Notify(title, message, type)
    NMS->>NHS: AddToHistory(notificationItem)
    NMS->>DND: CheckStatus()
    DND-->>NMS: IsAllowed
    alt IsAllowed == true
        NMS->>UI: ShowToast()
        NMS->>SoundSub: PlayEventSound(type)
    else IsAllowed == false
        NMS->>NHS: MarkAsUnread()
    end
```
**Sources:**
- `Framework/Notifications/NotificationManagement/NotificationManagementService.cs`
- `Framework/Notifications/NotificationManagement/NotificationHistoryService.cs`
- `Framework/Notifications/NotificationManagement/DoNotDisturbManager.cs`

---

## 2. Sound Sub-system

The sound sub-system provides auditory feedback and accessibility features. It is built on the `NAudio` library for playback and `System.Speech` for TTS capabilities.

### 2.1 Sound Architecture
The system supports "Sound Schemes," allowing users to customize the audio profile of the application.

| Class | Responsibility |
| :--- | :--- |
| `SoundLibrary` | Manages the registry of available `.wav` and `.mp3` assets. |
| `SoundScheme` | Defines a mapping between application events (e.g., "AI Generation Complete") and specific sound files. |
| `VolumeAndDeviceManager` | Handles output device selection and master volume levels via `NAudio`. |
| `VoiceBroadcastService` | Implements TTS using `System.Speech.Synthesis` for reading AI-generated content or status updates. |

### 2.2 Entity Mapping: Sound Entities
This diagram maps the logical sound concepts to their implementation classes.

**Sound Entity Space Mapping**
```mermaid
classDiagram
    class "SoundLibrary" {
        +GetSoundStream(id)
        +RegisterSound(path)
    }
    class "SoundSchemeManager" {
        +CurrentScheme: SoundScheme
        +ApplyScheme(schemeId)
    }
    class "VoiceBroadcastService" {
        +SpeakAsync(text)
        +SetVoice(voiceInfo)
    }
    class "VolumeAndDeviceManager" {
        +ActiveDevice: WaveOutEvent
        +Volume: float
    }

    SoundSchemeManager --> SoundLibrary : "resolves assets"
    SoundSchemeManager ..> VolumeAndDeviceManager : "uses for playback"
    VoiceBroadcastService ..> VolumeAndDeviceManager : "routes audio"
```
**Sources:**
- `Core/App/Build/Dependencies.props:12-17` (NAudio and System.Speech references)
- `Framework/Notifications/Sound/SoundLibrary.cs`
- `Framework/Notifications/Sound/SoundSchemeManager.cs`
- `Framework/Notifications/Sound/VoiceBroadcast/VoiceBroadcastService.cs`
- `Framework/Notifications/Sound/VolumeAndDevice/VolumeAndDeviceManager.cs`

---

## 3. System Notifications (Windows Integration)

For notifications that must persist when the application is minimized or in the background, the system utilizes the `Microsoft.Toolkit.Uwp.Notifications` library to send native Windows Toast notifications.

### 3.1 SystemNotificationService
The `SystemNotificationService` wraps the UWP Notification toolkit to provide a clean API for the rest of the WPF application.

*   **Implementation**: It uses `ToastContentBuilder` to construct the visual payload, including support for images and action buttons.
*   **Integration**: Integrated with the `TrayIconService` in `MainWindow.xaml.cs` to ensure the application can alert the user even when hidden to the system tray.

### 3.2 Data Flow: Native Toast Delivery
This diagram shows how internal notifications are bridged to the Windows Action Center.

**Native Toast Flow**
```mermaid
graph LR
    subgraph "Tianming Framework"
        A["NotificationManagementService"] --> B["SystemNotificationService"]
    end
    
    subgraph "Windows OS"
        B --> C["Microsoft.Toolkit.Uwp.Notifications"]
        C --> D["Windows Action Center / Toast"]
    end

    style D stroke-width:2px
```
**Sources:**
- `Core/App/Build/Dependencies.props:11-11` (Microsoft.Toolkit.Uwp.Notifications reference)
- `Framework/Notifications/SystemNotifications/SystemNotificationService.cs`
- `Core/App/Windows/MainWindow.xaml.cs` (TrayIconService usage)

---

## 4. Implementation Details

### 4.1 Dependency Injection Registration
The notification services are registered as singletons during the application bootstrapping phase to maintain state (like notification history) across the application lifecycle.

*   **Registration Site**: `Core/App/Bootstrap/DependencyInjection.cs`
*   **Key Services**: 
    *   `INotificationService` -> `NotificationManagementService`
    *   `ISoundService` -> `SoundManager`
    *   `IVoiceService` -> `VoiceBroadcastService`

### 4.2 Configuration and Persistence
Notification settings, including sound schemes and DND schedules, are persisted in the `Storage/Framework/Notifications/` directory.

*   **Settings Class**: `NotificationSettings.cs`
*   **Storage Strategy**: Uses `SingleFileStorage` for configuration and `DirectoryStorage` for custom sound assets.

**Sources:**
- `Core/App/Bootstrap/DependencyInjection.cs`
- `Framework/Notifications/NotificationManagement/NotificationSettings.cs`
- `Storage/Framework/Notifications/` (Path convention)

---

# Page: System Settings

# System Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Core/App/Build/Framework.props

</details>



The **System Settings** framework provides the foundational infrastructure for application-level configuration, network connectivity, diagnostic logging, and automated maintenance. It is designed to ensure the application remains performant, observable, and capable of operating across diverse network environments.

## 1. Proxy Configuration Subsystem

The proxy subsystem manages outbound network traffic through a tiered architecture. It supports static rules, Proxy Auto-Configuration (PAC) scripts, and a "Proxy Chain" mechanism for routing requests through multiple intermediaries.

### Implementation Details
*   **ProxyChain**: Implements a sequential routing logic where requests are passed through a series of configured proxy servers until a connection is established or the chain is exhausted.
*   **ProxyRules**: Defines domain-based and IP-based filtering. It uses a rule-matching engine to determine if a specific request should bypass the proxy or use a specific node in the chain.
*   **PAC Scripts**: Integrates a JavaScript execution environment to evaluate standard Proxy Auto-Config files, allowing for dynamic, enterprise-grade proxy routing.
*   **ProxyTest**: A diagnostic utility that validates proxy connectivity by attempting to reach known endpoints (e.g., AI provider APIs) and measuring latency.

### Data Flow: Proxy Resolution
The following diagram illustrates how the `ProxyManager` resolves a request URI to a specific network endpoint.

**Proxy Resolution Logic**
```mermaid
graph TD
    "RequestUri" --> "ProxyManager[ProxyManager.cs]"
    "ProxyManager[ProxyManager.cs]" --> "RuleCheck[ProxyRules.cs]"
    "RuleCheck[ProxyRules.cs]" -- "Match Found" --> "Direct/SpecificProxy"
    "RuleCheck[ProxyRules.cs]" -- "No Match" --> "PACEngine[PACScriptProcessor.cs]"
    "PACEngine[PACScriptProcessor.cs]" -- "Script Executed" --> "ResolvedProxy"
    "PACEngine[PACScriptProcessor.cs]" -- "No PAC" --> "ChainExec[ProxyChain.cs]"
    "ChainExec[ProxyChain.cs]" --> "Node1"
    "Node1" --> "Node2"
    "Node2" --> "FinalEndpoint"
```
Sources: [Core/App/Build/Framework.props:145-165]()

## 2. Logging and Diagnostics

The logging system is built for high-performance telemetry and long-term auditability. It supports structured logging and automated log lifecycle management.

### Logging Components
*   **LogLevel & LogFormat**: Configurable via `LogSettings.cs`. Supports `Trace`, `Debug`, `Info`, `Warning`, `Error`, and `Critical` levels. Formats can be toggled between plain text and JSON for machine ingestion.
*   **LogOutput**: Directs logs to multiple sinks simultaneously, including the local file system, the application console, and an internal memory buffer for the "Log Viewer" UI.
*   **LogRotation**: Managed by `LogRotationService.cs`. It monitors log file sizes and ages, archiving old logs into compressed formats and deleting logs that exceed the retention policy (default 30 days).

### System Monitoring
The `SystemMonitoringService` tracks host resources to ensure the AI generation tasks do not exhaust system memory or CPU.

| Metric | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Memory Usage** | `MemoryMonitor` | Triggers `DataCleanup` if thresholds are exceeded. |
| **CPU Load** | `CpuUsageTracker` | Throttles background indexing/embedding tasks. |
| **Disk Space** | `StorageHealthCheck` | Alerts user if the `Storage/` directory is nearing capacity. |

Sources: [Core/App/Build/Framework.props:145-165](), [Core/App/Build/Framework.props:201-215]()

## 3. Data Cleanup and Maintenance

To prevent performance degradation over time, the application implements an automated cleanup strategy.

*   **Temporary Files**: Clears the `AppData/Local/Temp/Tianming` directory on startup and shutdown.
*   **Cache Invalidation**: The `DataCleanupService` identifies orphaned embedding vectors or expired AI session contexts and removes them from `Storage/`.
*   **Database Vacuuming**: Periodically runs maintenance on local SQLite/LiteDB files to reclaim space and rebuild indexes.

Sources: [Core/App/Build/Framework.props:145-165]()

## 4. Info & Update Server Configuration

The `AppInfoSettings` class acts as the central repository for application metadata and update coordination.

*   **Update Server**: Configures the URL for the version manifest. The application polls this server to compare `LocalVersion` against `RemoteVersion`.
*   **Diagnostic Reports**: When an unhandled exception occurs, the `DiagnosticCollector` gathers `AppInfoSettings` (anonymized) and system logs to generate a report.

### System Diagnostics Mapping
This diagram maps the natural language diagnostic concepts to the internal code entities.

**Diagnostic Entity Mapping**
```mermaid
classDiagram
    class "Diagnostic System" {
        +AppInfoSettings Settings
        +LogRotationService Rotator
        +SystemMonitoringService Monitor
    }
    class "AppInfoSettings.cs" {
        +UpdateServerUrl
        +CurrentVersion
        +EnvironmentName
    }
    class "LogRotationService.cs" {
        +RotateLogs()
        +CleanupOldLogs()
    }
    class "SystemMonitoringService.cs" {
        +GetPerformanceMetrics()
        +MonitorResources()
    }
    "Diagnostic System" -- "AppInfoSettings.cs" : reads
    "Diagnostic System" -- "LogRotationService.cs" : manages
    "Diagnostic System" -- "SystemMonitoringService.cs" : tracks
```
Sources: [Core/App/Build/Framework.props:145-165](), [Core/App/Build/Framework.props:201-215]()

## 5. Security and SSL Utilities

The system includes utilities for managing SSL certificates, particularly useful in environments with intercepting proxies or for maintaining the application's SSL pinning integrity.

*   **SSL Pinning**: Managed via `SslPinningHandler.cs`.
*   **Certificate Update**: The `Scripts/update-ssl-pin.ps1` PowerShell script is provided to update the embedded public key hashes when the server-side certificates are rotated. This ensures that the application can securely communicate with the update server and AI providers without manual re-installation.

Sources: [Core/App/Build/Framework.props:145-165](), [Core/App/Build/Framework.props:201-215]()

---

# Page: User Account & Security

# User Account & Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Core/App/App.xaml.cs
- Core/App/Build/Framework.props
- Core/App/MainWindow.xaml.cs

</details>



The **User Account & Security** subsystem manages the complete lifecycle of user identity, authentication, and application-level protection. It encompasses the login/registration pipeline, multi-provider OAuth integration, user profile management, and a robust security layer including application locking and password strength validation.

## 1. Account & Authentication Subsystem

The authentication system is centered around the `LoginService` and a specialized UI pipeline that transitions from a splash screen to either the main workspace or a login window based on the validity of stored tokens.

### 1.1 Data Flow: Startup to Authentication
The application startup sequence determines the user's authentication state via the `ServerAuthService` and `AuthTokenManager`.

1.  **SplashWindow**: Displays during initial bootstrap and service initialization [Core/App/App.xaml.cs:174-175]().
2.  **Token Validation**: The `AuthTokenManager` checks for existing JWT tokens.
3.  **State Transition**:
    *   If a valid token exists, the app proceeds to `MainWindow`.
    *   If no token exists or it has expired, the `LoginWindow` is presented [Core/App/App.xaml.cs:157-158]().
    *   **Force Logout**: Triggered via `OnForceLogout` events from the server, causing a `ReturnToLogin` call [Core/App/App.xaml.cs:157-158]().

### 1.2 Multi-Provider OAuth (Account Binding)
The system supports several third-party authentication providers for account binding and OAuth login:
*   **International**: GitHub, Google, Microsoft.
*   **Domestic (China)**: WeChat, QQ, Baidu.

### 1.3 Login History & IP2Region
Every successful login is recorded in the `LoginHistory`. This includes integration with `IP2Region` to resolve IP addresses to geographic locations for security auditing and user notification of suspicious logins.

### 1.4 Account Management
*   **Registration**: Handled via `RegisterWindow` with built-in validation for usernames and email formats.
*   **Deletion**: Users can request account deletion, which triggers a cleanup process via `AccountDeletion` services.

**Entity Relationship: Authentication & Identity**

```mermaid
graph TD
    subgraph "Identity_Layer"
        CU["CurrentUserContext"]
        BIS["BasicInfoSettings"]
        BIM["BasicInfoModel"]
    end

    subgraph "Auth_Services"
        LS["LoginService"]
        SAS["ServerAuthService"]
        ATM["AuthTokenManager"]
    end

    subgraph "UI_Components"
        LW["LoginWindow"]
        RW["RegisterWindow"]
        SW["SplashWindow"]
    end

    SW --> ATM
    ATM --> SAS
    SAS -- "ForceLogout" --> LW
    LW --> LS
    LS --> SAS
    SAS --> CU
    CU --> BIM
    BIM -- "Persisted In" --> BIS
```
**Sources:** [Core/App/App.xaml.cs:73-82](), [Core/App/App.xaml.cs:140-147](), [Core/App/App.xaml.cs:157-166]()

---

## 2. Profile & Preferences

User profiles are managed through the `UserProfileService`, which handles both local persistence and server synchronization of user metadata.

### 2.1 Basic Info & Avatar
*   **BasicInfoModel**: Stores core user attributes (Username, Nickname, Email, Subscription Level).
*   **Avatar Upload**: Supports local image selection, cropping, and uploading to the storage backend via the profile service.
*   **Persistence**: Profile data is cached locally in `BasicInfoSettings` to allow offline access to UI personalization [Core/App/App.xaml.cs:142]().

### 2.2 Subscription Management
The system tracks user subscription tiers (e.g., Free, Pro, Premium) which control access to specific AI models and generation quotas. This state is maintained in the `CurrentUserContext` [Core/App/App.xaml.cs:143]().

---

## 3. Security Framework

The security framework provides defense-in-depth, protecting both the user's account and the local application instance.

### 3.1 Password Protection & zxcvbn
The `AccountSecurityService` utilizes the `zxcvbn` library to provide real-time password strength estimation during registration or password changes. It enforces complexity requirements beyond simple character counts.

### 3.2 AppLock (Application Locking)
The `AppLockSettings` and `PasswordProtection` system allow users to lock the application interface without logging out.

*   **Switch-Lock**: Users can manually lock the app via the UI or tray icon.
*   **Auto-Lock**: A `DispatcherTimer` (the `_autoLockTimer`) monitors user inactivity [Core/App/App.xaml.cs:85]().
*   **Inactivity Detection**: The `MainWindow` intercepts global mouse and keyboard events to reset the timer [Core/App/MainWindow.xaml.cs:121]().

**Sequence: Application Auto-Lock**

```mermaid
sequenceDiagram
    participant User
    participant MW as MainWindow
    participant AL as AppLockSettings
    participant PPS as PasswordProtectionService

    User->>MW: [No Activity]
    MW->>MW: _autoLockTimer_Tick()
    MW->>AL: Check AutoLockEnabled
    AL-->>MW: True
    MW->>PPS: ShowLockOverlay()
    Note over MW, PPS: UI is obscured; Input blocked.
    User->>PPS: Enter PIN/Password
    PPS->>PPS: Validate()
    PPS->>MW: Unlock()
```
**Sources:** [Core/App/App.xaml.cs:79-80](), [Core/App/MainWindow.xaml.cs:119-122](), [Core/App/App.xaml.cs:144-145]()

---

## 4. Technical Implementation Details

### 4.1 Dependency Injection Registrations
Key security and account services are registered as singletons during the `BootstrapManager` phase to ensure consistent state across the application.

| Class | Role | Lifetime |
| :--- | :--- | :--- |
| `ServerAuthService` | Communication with auth backend, JWT handling | Singleton |
| `AuthTokenManager` | Local encrypted storage of tokens | Singleton |
| `CurrentUserContext` | In-memory state of the logged-in user | Singleton |
| `AccountSecurityService`| Password strength and security logs | Singleton |
| `AppLockSettings` | Configuration for auto-lock and PINs | Singleton |

**Sources:** [Core/App/App.xaml.cs:136-148]()

### 4.2 Network-Aware Authentication
The `MainWindow` monitors network availability. If the network is lost, the application enters a "Blocked" state to prevent inconsistent data synchronization, especially for account-bound AI services [Core/App/MainWindow.xaml.cs:131-150]().

*   **Debounce Logic**: A 10-second debounce timer prevents flickering during intermittent connectivity [Core/App/MainWindow.xaml.cs:40]().
*   **Restoration**: Upon network restoration, the `BeginReloginAfterNetworkRestored` method validates the session silently [Core/App/MainWindow.xaml.cs:211-213]().

**Sources:** [Core/App/MainWindow.xaml.cs:44-68](), [Core/App/MainWindow.xaml.cs:188-213]()

---

# Page: Services Layer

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

# Page: AI Engine & Semantic Kernel Integration

# AI Engine & Semantic Kernel Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Core/App/App.xaml.cs
- Core/App/Bootstrap/DependencyInjection.cs
- Core/App/Build/Dependencies.props

</details>



The AI Engine serves as the cognitive core of the Tianming Novel AI Writer, abstracting complex Large Language Model (LLM) interactions into high-level services for novel design, generation, and validation. It leverages **Semantic Kernel (SK)** as the primary orchestration framework, integrating multi-provider support, vector-based memory, and agentic workflows to support the creative process.

## AI Service Architecture & Multi-Provider Support

The foundational AI capabilities are encapsulated within the `AIService`, which implements a trinity of interfaces to manage text generation, configuration, and prompt libraries.

### Core Service Implementation
*   **AIService**: The central coordinator that manages the lifecycle of AI connectors and configurations. It implements `IAITextGenerationService` for execution, `IAIConfigurationService` for model settings, and `IAILibraryService` for managing the prompt repository [Core/App/Bootstrap/DependencyInjection.cs:95-101]().
*   **Multi-Provider Connectors**: The engine supports a diverse array of LLM providers through Semantic Kernel connectors:
    *   **OpenAI**: Standard integration for GPT-4o/o1 models [Core/App/Build/Dependencies.props:21]().
    *   **Anthropic**: Integration for Claude 3.5 Sonnet/Opus models via official connectors [Core/App/Build/Dependencies.props:30-31]().
    *   **Google**: Support for Gemini Pro models [Core/App/Build/Dependencies.props:31]().
*   **ApiKeyRotationService**: A utility service registered as a singleton to manage API key health and rotate through available keys to bypass rate limits or handle key exhaustion [Core/App/Bootstrap/DependencyInjection.cs:94]().

### Resilience with Polly
To ensure stability during long-form chapter generation, the system replaces basic retry logic with **Polly** resilience strategies [Core/App/Build/Dependencies.props:33-34](). This includes:
*   **Retry Policies**: Handling transient network failures and 429 Rate Limit errors.
*   **Circuit Breakers**: Temporarily halting requests to a provider if it consistently fails.
*   **Timeouts**: Ensuring the UI remains responsive even if a model hangs.

## SKChatService & Session Management

The `SKChatService` handles conversational state and history, bridging the gap between raw LLM completions and the interactive AI Assistant module.

### Session and History Optimization
*   **SessionManager**: Manages multiple concurrent conversation threads, persisting state to the `Modules/AIAssistant` storage directory [Core/App/Bootstrap/DependencyInjection.cs:104]().
*   **ChatHistoryCompressionService**: As conversations grow, this service utilizes summarization techniques to compress older messages, maintaining relevant context while staying within the model's token limits [Core/App/Bootstrap/DependencyInjection.cs:103]().
*   **ChatPromptBridge**: Acts as a translator between structured UI inputs and the `ChatHistory` objects required by Semantic Kernel [Core/App/Bootstrap/DependencyInjection.cs:105]().

### AI Generation Data Flow
The following diagram illustrates the path from a user request to an AI-generated response:

**AI Generation Sequence**
```mermaid
sequenceDiagram
    participant UI as "SKConversationViewModel"
    participant SKCS as "SKChatService"
    participant LPB as "LayeredPromptBuilder"
    participant AIS as "AIService"
    participant SK as "Semantic Kernel"
    participant LLM as "LLM Provider (OpenAI/Anthropic)"

    UI->>SKCS: SendMessageAsync(userInput)
    SKCS->>LPB: BuildPrompt(context, history)
    LPB-->>SKCS: SystemPrompt + UserPrompt
    SKCS->>AIS: GetStreamingResponse(prompt)
    AIS->>SK: InvokeAsync(kernelFunction)
    SK->>LLM: REST API Request
    LLM-->>SK: Token Stream
    SK-->>AIS: IAsyncEnumerable<StreamingContent>
    AIS-->>UI: GenerationProgressHub Update
```
*Sources: [Core/App/Bootstrap/DependencyInjection.cs:95-105](), [Core/App/Build/Dependencies.props:20-21]()*

## Semantic Kernel Agents & Plugins

The application utilizes the **Semantic Kernel Agent Framework** to create specialized "personas" for different novel-writing tasks.

### NovelAgent & Plugin Ecosystem
The `NovelAgent` is a high-level abstraction that coordinates multiple plugins to perform complex reasoning [Core/App/Build/Dependencies.props:23-24]().
*   **AutoRewriteEngine**: A plugin specifically designed for the "Refine" feature, using DiffPlex to visualize changes between original and AI-suggested text [Core/App/Build/Dependencies.props:36-37]().
*   **DataLookupPlugin**: Enables the AI to query the project's internal database (Characters, Factions, Locations) during generation to maintain consistency.
*   **WriterPlugin**: Contains core logic for creative prose generation, including style mimicry and pacing control.
*   **GenerationProgressHub**: A real-time reporting mechanism that pushes status updates (e.g., "Analyzing Plot", "Drafting Scene") to the UI [Core/App/Bootstrap/DependencyInjection.cs:106]().

## Vector Search & Knowledge Retrieval

To handle the "Long Context" problem in web fiction (which can exceed millions of words), the system implements a local RAG (Retrieval-Augmented Generation) pipeline.

### VectorSearchService
*   **Local Embedding**: Uses the `bge-small-zh` model via ONNX runtime for privacy and offline capability.
*   **Kernel Memory**: Integration with `Microsoft.KernelMemory` provides the infrastructure for indexing and searching novel facts [Core/App/Build/Dependencies.props:26-29]().
*   **QueryRoutingService**: Analyzes user intent to decide whether to search the vector database (for historical facts) or the relational database (for current character rules) [Core/App/Bootstrap/DependencyInjection.cs:108]().

## Prompt Engineering Framework

The `LayeredPromptBuilder` is responsible for assembling the final prompt sent to the LLM by combining multiple data sources.

| Layer | Source Entity | Purpose |
| :--- | :--- | :--- |
| **System Layer** | `IPromptRepository` | Defines the genre (e.g., Xianxia, Sci-Fi) and tone [Core/App/Bootstrap/DependencyInjection.cs:48-49](). |
| **Context Layer** | `GuideContextService` | Injects relevant character facts and world-building rules [Core/App/Bootstrap/DependencyInjection.cs:30](). |
| **Instruction Layer** | `AIGenerationConfig` | Specific task instructions (e.g., "Write a fight scene") [Core/App/Bootstrap/DependencyInjection.cs:98](). |
| **History Layer** | `ChatHistory` | Recent conversation turns for continuity. |

### Code Entity Mapping: AI Engine

This diagram maps the logical AI components to their specific implementation classes in the codebase.

**AI Engine Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User Writing Request"]
        NovelContext["Novel World Context"]
        LLMResponse["AI Generated Prose"]
    end

    subgraph "Code Entity Space"
        direction LR
        AIService["AIService.cs (IAITextGenerationService)"]
        SKCS["SKChatService.cs"]
        LPB["LayeredPromptBuilder.cs"]
        VSS["VectorSearchService.cs"]
        QRS["QueryRoutingService.cs"]
        Agent["NovelAgent.cs"]
    end

    UserIntent --> QRS
    QRS --> VSS
    QRS --> LPB
    NovelContext --> VSS
    LPB --> AIService
    AIService --> Agent
    Agent --> LLMResponse
```
*Sources: [Core/App/Bootstrap/DependencyInjection.cs:94-110](), [Core/App/Build/Dependencies.props:19-35]()*

## Integration Lifecycle

1.  **Initialization**: During `OnStartup`, the `BootstrapManager` warms up the AI services and pre-loads the embedding models [Core/App/App.xaml.cs:88-155]().
2.  **Configuration**: The `ModelService` provides the UI for users to configure their API keys and select preferred models for different tasks (e.g., GPT-4 for planning, Claude for prose) [Core/App/Bootstrap/DependencyInjection.cs:50]().
3.  **Execution**: When a generation task is triggered, the `AIService` acquires a kernel instance, applies the `LayeredPromptBuilder` output, and streams the result back through the `GenerationProgressHub`.
4.  **Cleanup**: Upon application exit, the `SessionManager` flushes all chat histories to the `Storage/Modules/AIAssistant` directory to ensure no progress is lost.

*Sources: [Core/App/App.xaml.cs:88-155](), [Core/App/Bootstrap/DependencyInjection.cs:14-110](), [Core/App/Build/Dependencies.props:1-56]()*

---

# Page: Project Data Services

# Project Data Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Core/App/App.xaml.cs
- Core/App/Bootstrap/DependencyInjection.cs
- Core/App/Build/Services.props

</details>



The Project Data Services layer provides the foundational logic for managing a novel's lifecycle, maintaining consistency across AI-generated content, and tracking the state of the story world. It bridges the gap between raw data storage and the AI generation engine by providing structured context and validation.

## Project Lifecycle & Work Scope

The management of the project lifecycle is handled by the `ProjectManager` and `WorkScopeService`. These services coordinate how a novel project is loaded, saved, and scoped during an active writing session.

*   **ProjectManager**: Acts as the central authority for project-level operations, including creation, opening, and closing of novel projects. It integrates with the UI shell to manage the workspace state [Core/App/Bootstrap/DependencyInjection.cs:76-76]().
*   **WorkScopeService**: Defines the current active "scope" for the AI and the editor (e.g., specific volume or chapter). It implements `IWorkScopeService` to ensure that AI generation is constrained to relevant project segments [Core/App/Bootstrap/DependencyInjection.cs:31-32]().

### Data Flow: Project Initialization
1.  `ProjectManager` triggers a project load.
2.  `WorkScopeService` initializes the active chapter/volume context.
3.  `GuideContextService` loads the associated metadata and guides [Core/App/Bootstrap/DependencyInjection.cs:30-30]().

**Sources:** [Core/App/Bootstrap/DependencyInjection.cs:31-76]()

## Guide & Context Management

The system uses a "Guide" architecture to store distilled story information that informs the AI without requiring the full text of previous chapters.

### GuideManager Sub-systems
*   **ChapterMilestoneStore**: Tracks key plot points that must be reached within a chapter.
*   **ChapterSummaryStore**: Stores AI-generated summaries of completed chapters to maintain narrative continuity.
*   **VolumeFactArchiveStore**: Archives established facts at the volume level to prevent "hallucinations" in long-running series.

### AI Context Assembly
The `GuideContextService` and `SessionContextCache` are responsible for assembling the "Prompt Context."

| Service | Responsibility |
| :--- | :--- |
| `GuideContextService` | Retrieves structured facts, character states, and plot summaries from storage [Core/App/Bootstrap/DependencyInjection.cs:30-30](). |
| `SessionContextCache` | Caches frequently accessed context data to reduce I/O overhead during iterative generation. |
| `FocusContextService` | Filters the global project data into a "focused" subset relevant to the current scene [Core/App/Bootstrap/DependencyInjection.cs:33-34](). |

**Sources:** [Core/App/Bootstrap/DependencyInjection.cs:30-34]()

## Generation & Content Polishing

The transition from a blueprint/outline to final prose is managed by a specialized pipeline that handles both initial drafting and iterative refinement.

### Core Generation Classes
*   **GeneratedContentService**: Orchestrates the call to the AI Engine (`AIService`) using structured prompts.
*   **ContentPolisher**: A post-processing service that applies stylistic rules, checks for banned words, and ensures the tone matches the project settings [Modules/Generate/Elements/Chapter/Services/ChapterService.cs]().
*   **ChapterGenerationBridge**: Connects the `BlueprintService` (which holds the logical structure) to the actual text generation logic [Core/App/Bootstrap/DependencyInjection.cs:65-66]().

### Content Generation Flow
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["ChapterService"] --> B["BlueprintService"]
        B --> C["GeneratedContentService"]
        C --> D["AIService"]
        D --> E["ContentPolisher"]
        E --> F["CurrentChapterPersistenceService"]
    end

    subgraph "Natural Language Space"
        G["Plot Outline"] -- "Transforms to" --> H["AI Prompt"]
        H -- "Generates" --> I["Raw Prose"]
        I -- "Refines to" --> J["Polished Chapter"]
    end

    B -.-> G
    D -.-> I
    E -.-> J
```
**Sources:** [Core/App/Bootstrap/DependencyInjection.cs:65-77]()

## Tracking Sub-system (World State)

The Tracking sub-system maintains a "Living World" model. As the story progresses, these services track changes to entities to ensure the AI knows, for example, that a character is currently injured or at a specific location.

| Service | Entity Tracked | Key Responsibility |
| :--- | :--- | :--- |
| `CharacterStateService` | Characters | Tracks health, equipment, and current emotional state. |
| `FactionStateService` | Factions | Tracks influence, membership, and inter-faction relationships. |
| `LocationStateService` | Locations | Tracks status (e.g., "destroyed") and current inhabitants. |
| `TimelineService` | Time | Maintains a linear chronology of events across chapters. |
| `ForeshadowingStatusService` | Plot Hooks | Tracks "planted" clues and ensures they are eventually "paid off." |

### Consistency & Snapshots
*   **FactSnapshotExtractor**: Automatically extracts new facts from generated text to update the state services.
*   **LedgerConsistencyChecker**: Validates that the state changes (the "Ledger") do not contradict previously established facts.

**Sources:** [Core/App/Bootstrap/DependencyInjection.cs:55-59]()

## Validation & Recovery

The `UnifiedValidationService` acts as an orchestrator for all quality and consistency checks.

*   **UnifiedValidationService**: Runs a suite of validators (Character, Plot, World) against the current project state.
*   **ValidationReportService**: Aggregates errors and warnings into a `ValidationSummaryService` for UI display [Core/App/Bootstrap/DependencyInjection.cs:43-45]().
*   **ConsistencyReconciler**: A critical service for crash recovery and data integrity. It reconciles the `IDataStorageStrategy` staging files if the application closes unexpectedly [Core/App/App.xaml.cs:168-172]().
*   **ChapterRepairService**: Provides AI-assisted fixes for identified consistency errors [Core/App/Bootstrap/DependencyInjection.cs:61-61]().

### Validation Data Flow
```mermaid
graph LR
    subgraph "Validation Engine"
        UVS["UnifiedValidationService"] --> CR["ConsistencyReconciler"]
        UVS --> VSS["ValidationSummaryService"]
        VSS --> VRS["ValidationReportService"]
    end

    subgraph "Storage Layer"
        DS["IDataStorageStrategy"] -- "Staging Files" --> CR
        CR -- "Repaired Data" --> DS
    end

    subgraph "UI Space"
        VRS -- "Display Results" --> UI["ValidationPanel"]
    end
```
**Sources:** [Core/App/App.xaml.cs:168-172](), [Core/App/Bootstrap/DependencyInjection.cs:43-45]()

---

# Page: Feature Modules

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

# Page: AI Assistant Module

# AI Assistant Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Core/App/Bootstrap/DependencyInjection.cs
- Core/App/Build/Dependencies.props
- Core/App/Build/Modules.props

</details>



The **AI Assistant Module** serves as the central orchestration point for large language model (LLM) interactions within the Tianming Novel AI Writer. It provides the administrative and creative infrastructure required to manage multiple AI providers, curate complex prompt templates for novel writing, and maintain long-term conversational memory.

## Module Architecture

The module is structured into three primary sub-systems: **ModelIntegration**, **PromptTools**, and **MemoryManagement**. These systems interact with the core `AIService` to provide a unified interface for the application's generative features.

### System Interaction Diagram
The following diagram illustrates how the AI Assistant Module components bridge the user interface to the underlying Semantic Kernel and Service layers.

```mermaid
graph TD
    subgraph "UI Space (Modules/AIAssistant)"
        MVVM["ModelManagementView / ViewModel"]
        PVVM["PromptManagementView / ViewModel"]
        TVVM["VersionTestingView / ViewModel"]
    end

    subgraph "Logic Space (Modules/AIAssistant Services)"
        MS["ModelService"]
        PS["PromptService"]
        VTS["VersionTestingService"]
    end

    subgraph "Core Service Space (Services/Framework/AI)"
        AIS["AIService (IAITextGenerationService)"]
        SKC["SKChatService"]
        AKR["ApiKeyRotationService"]
    end

    MVVM --> MS
    PVVM --> PS
    TVVM --> VTS

    MS --> AIS
    PS --> AIS
    VTS --> AIS
    AIS --> SKC
    AIS --> AKR
```
**Sources:** [Core/App/Bootstrap/DependencyInjection.cs:47-51](), [Core/App/Bootstrap/DependencyInjection.cs:94-101]()

---

## Model Integration & Management

The Model Integration sub-module handles the configuration and health monitoring of various AI providers (OpenAI, Anthropic, Google, etc.). It abstracts the provider-specific details from the rest of the application.

### Key Components
*   **ModelService**: The primary manager for AI model configurations. It handles the persistence of API keys, endpoint URLs, and model parameters. It is registered as a singleton in the DI container.
*   **IAIUsageStatisticsService**: Tracks token consumption and API call frequency across different models to provide users with cost and usage insights.
*   **Multi-Provider Support**: Integrated via Semantic Kernel connectors for OpenAI, Anthropic, and Google.

### Implementation Details
The `ModelService` acts as a bridge to the `AIService`, ensuring that when a user switches a model in the UI, the underlying `IAIConfigurationService` is updated.

| Class | Responsibility | DI Scope |
| :--- | :--- | :--- |
| `ModelService` | CRUD for model configs and provider settings | Singleton |
| `AIService` | Core execution logic for text generation | Singleton |
| `ApiKeyRotationService` | Manages pools of keys to prevent rate limiting | Singleton |

**Sources:** [Core/App/Bootstrap/DependencyInjection.cs:50-50](), [Core/App/Bootstrap/DependencyInjection.cs:94-101](), [Core/App/Build/Dependencies.xml:19-32]()

---

## Prompt Tools

The Prompt Tools sub-module is a specialized environment for managing the "DNA" of the AI's writing style. It supports over 20+ templates across 14 novel genres (e.g., Xianxia, Sci-Fi, Mystery).

### Prompt Management
The `PromptService` implements `IPromptRepository`, providing a centralized store for system prompts, character voice templates, and plot generation logic.

*   **Genre-Specific Templates**: Pre-configured prompts tailored for specific Chinese web fiction tropes.
*   **LayeredPromptBuilder**: (Located in `Services/Framework/AI`) Used by the Prompt sub-module to assemble final prompts from base templates, user context, and world rules.

### Version Testing (A/B Testing)
The `VersionTestingService` allows authors to compare outputs from different prompt versions or different models side-by-side.

```mermaid
sequenceDiagram
    participant U as User (UI)
    participant VTS as VersionTestingService
    participant PS as PromptService
    participant AIS as AIService

    U->>VTS: Start A/B Test (Prompt A vs Prompt B)
    VTS->>PS: Fetch Template Versions
    VTS->>AIS: Execute Request (Version A)
    VTS->>AIS: Execute Request (Version B)
    AIS-->>VTS: Return Results
    VTS->>U: Display Comparison (DiffPlex Visualization)
```
**Sources:** [Core/App/Bootstrap/DependencyInjection.cs:47-51](), [Core/App/Build/Dependencies.xml:36-37]()

---

## Memory Management

Memory Management focuses on structured extraction and retrieval of information from long-running conversations to maintain narrative consistency.

### Implementation Strategy
The system utilizes **Kernel Memory** for vector-based retrieval and a custom extraction pipeline for structured data.

1.  **Structured Extraction**: As conversations progress, the system identifies key facts (character traits, plot points) and stores them in the `ChapterFactArchiveStore`.
2.  **Vector Search**: Integrated via `Microsoft.KernelMemory`, using local ONNX embeddings (`bge-small-zh`) to perform semantic searches over past dialogue and plot notes.
3.  **ChatHistoryCompressionService**: To manage context window limits, this service summarizes older parts of the conversation while preserving essential "Memory Anchors."

### Code Entity Mapping
| Feature | Code Entity | Path |
| :--- | :--- | :--- |
| **Vector Retrieval** | `VectorSearchService` | `Services/Framework/AI/VectorSearchService.cs` |
| **Memory Storage** | `Microsoft.KernelMemory.Core` | `NuGet: Microsoft.KernelMemory.Core` |
| **Fact Archiving** | `ChapterFactArchiveStore` | `Services/Modules/ProjectData/GuideManager.cs` |

**Sources:** [Core/App/Build/Dependencies.xml:26-29](), [Core/App/Bootstrap/DependencyInjection.cs:102-105]() (implied by service context).

---

## Data Flow: Generation Request

The following diagram shows the data flow when the AI Assistant is triggered to generate content using the managed prompts and models.

```mermaid
flowchart LR
    subgraph "AIAssistant Module"
        UI["PromptManagementView"] -- "Select Template" --> PS["PromptService"]
    end

    subgraph "AI Core Services"
        PS -- "Template Data" --> AIS["AIService"]
        AIS -- "Get Active Model" --> MS["ModelService"]
        AIS -- "Context Injection" --> CS["ContextService"]
        AIS -- "Execute" --> SK["Semantic Kernel"]
    end

    SK -- "API Call" --> Provider["LLM Provider (OpenAI/Anthropic)"]
    Provider -- "Response" --> SK
    SK -- "Clean Content" --> UI
```

**Sources:** [Core/App/Bootstrap/DependencyInjection.cs:47-51](), [Core/App/Bootstrap/DependencyInjection.cs:95-101]()

---

# Page: Design Module

# Design Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Core/App/Bootstrap/DependencyInjection.cs
- Core/App/Build/Modules.props

</details>



The **Design Module** serves as the foundational architectural layer for novel creation within the Tianming Novel AI Writer. It encompasses the definition of world-building elements, the establishment of global narrative rules, and the extraction of essence from existing literary works. This module bridges the gap between abstract creative ideas and structured data entities that the AI engine can utilize for content generation.

## 1. Elements Sub-Modules (Character, Faction, Location, Plot)

The core of the Design module is organized into specialized sub-modules for managing story elements. Each sub-module follows a standardized architectural pattern for CRUD (Create, Read, Update, Delete) operations and AI-assisted data population.

### Architecture and Data Flow
Every element sub-module (Character, Faction, Location, Plot) is backed by a dedicated service registered in the dependency injection container [Core/App/Bootstrap/DependencyInjection.cs:56-59](). These services inherit from a common base logic that manages persistence via the `Storage/Modules/Design/` directory.

The UI utilizes `DataManagementViewModelBase` to provide a consistent tree-based management interface, allowing authors to categorize elements (e.g., "Protagonists" vs "Antagonists" under Characters).

| Sub-Module | Service Class | Primary Responsibility |
| :--- | :--- | :--- |
| **CharacterRules** | `CharacterRulesService` | Manages character profiles, motivations, and growth arcs. |
| **FactionRules** | `FactionRulesService` | Defines organizations, power structures, and inter-faction relationships. |
| **LocationRules** | `LocationRulesService` | Details geography, climate, and cultural settings of specific sites. |
| **PlotRules** | `PlotRulesService` | Outlines narrative beats, conflict structures, and foreshadowing requirements. |

### AI Generation Integration
Each element utilizes the `AIGenerationConfig` system. When a user requests AI to "generate" a character or location detail, the system:
1.  Retrieves the specific prompt template from `PromptService` [Core/App/Bootstrap/DependencyInjection.cs:47-49]().
2.  Maps UI fields to AI parameters using `FieldAliases` and `OutputFieldGetters`.
3.  Calls the `AIService` [Core/App/Bootstrap/DependencyInjection.cs:95]() to process the request and returns structured data to the view.

**Sources:** [Core/App/Bootstrap/DependencyInjection.cs:56-59](), [Core/App/Bootstrap/DependencyInjection.cs:95]()

---

## 2. Global Settings: WorldRulesService

The `WorldRulesService` [Core/App/Bootstrap/DependencyInjection.cs:55]() manages the "World Bible" of the novel. Unlike specific elements, world rules define the overarching logic of the setting, such as magic systems, technological levels, or social norms.

### Implementation Details
*   **Persistence:** Rules are stored as structured JSON objects, allowing for complex nested settings (e.g., "Magic System" -> "Mana Limitations").
*   **Context Injection:** The data managed by this service is a primary input for the `ContextService` in the Generate module. When generating a chapter, the `WorldRulesService` provides the "Global Constraints" that ensure the AI does not violate the established laws of the fictional world.

**Sources:** [Core/App/Bootstrap/DependencyInjection.cs:55]()

---

## 3. Smart Parsing & Book Analysis

The Design module includes advanced tools for analyzing existing literature to help authors understand market trends or deconstruct successful narrative structures.

### NovelCrawlerService (WebView2)
This service utilizes the Microsoft Edge `WebView2` control to scrape content from web fiction platforms. 
*   **Scraping Strategy:** It bypasses simple anti-crawling measures by rendering the page in a headless or visible browser instance, allowing it to capture dynamically loaded text.
*   **Data Extraction:** Once captured, the raw text is passed to the `BookAnalysisService` [Core/App/Bootstrap/DependencyInjection.cs:53]().

### EssenceChapterSelectionService
This service identifies "key chapters" (Golden Chapters) within a crawled novel. It uses AI to analyze:
1.  **Plot Density:** Identifying chapters where major conflicts are resolved or introduced.
2.  **Character Introduction:** Pinpointing the first appearance and establishment of key traits.
3.  **Pacing:** Analyzing the ratio of dialogue to description to determine the "essence" of the author's style.

### System Entity Mapping: Analysis Flow
The following diagram illustrates how the natural language of a crawled book is transformed into structured design data.

**Diagram: Book Analysis and Entity Extraction**
```mermaid
graph TD
    subgraph "Natural Language Space (External)"
        WEB["Web Fiction Site (HTML/Text)"]
    end

    subgraph "Code Entity Space (Modules.Design)"
        NC["NovelCrawlerService (WebView2)"]
        BAS["BookAnalysisService"]
        ECS["EssenceChapterSelectionService"]
        CR["CharacterRulesService"]
        WR["WorldRulesService"]
    end

    WEB -- "Raw HTML" --> NC
    NC -- "Clean Text" --> BAS
    BAS -- "Chapter Segments" --> ECS
    ECS -- "Extracted Archetypes" --> CR
    ECS -- "Extracted Settings" --> WR
    
    BAS -- "Persist Analysis" --> DI["DependencyInjection (Singleton)"]
```
**Sources:** [Core/App/Bootstrap/DependencyInjection.cs:53](), [Core/App/Build/Modules.props:12-17]()

---

## 4. Design Module Structure

The module's files are organized via the `Modules.props` MSBuild file, which ensures all XAML and C# files within the `Modules/Design/` directory are correctly compiled and linked [Core/App/Build/Modules.props:12-17]().

### Key Components Table

| Component | File Path Pattern | Role |
| :--- | :--- | :--- |
| **Views** | `Modules/Design/**/Views/*.xaml` | Standardized UI for element editing. |
| **ViewModels** | `Modules/Design/**/ViewModels/*.cs` | Logic for CRUD and AI generation triggers. |
| **Services** | `Modules/Design/**/Services/*.cs` | Data persistence and domain-specific logic. |
| **Templates** | `Modules/Design/Templates/` | Pre-defined world-building skeletons. |

### Data Flow: Design to Generation
The Design module acts as the "Source of Truth" for the entire application.

**Diagram: Design Module Data Flow**
```mermaid
graph LR
    subgraph "Design Module (Source of Truth)"
        CR["CharacterRulesService"]
        LR["LocationRulesService"]
        WR["WorldRulesService"]
    end

    subgraph "Service Layer (Processing)"
        CS["ContextService"]
        SK["Semantic Kernel / AIService"]
    end

    subgraph "Generate Module (Output)"
        GS["ChapterGenerationBridge"]
    end

    CR --> CS
    LR --> CS
    WR --> CS
    CS -- "Prompt Context" --> SK
    SK -- "Generated Content" --> GS
```

**Sources:** [Core/App/Build/Modules.props:1-20](), [Core/App/Bootstrap/DependencyInjection.cs:53-59]()

---

# Page: Generate Module

# Generate Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Core/App/Bootstrap/DependencyInjection.cs
- Core/App/Build/Dependencies.props
- Core/App/Build/Modules.props

</details>



The **Generate Module** is the core content production engine of the Tianming Novel AI Writer. It orchestrates the transition from abstract story design (outlines and world-building) to concrete literary artifacts (volumes, blueprints, and chapters). The module leverages the **Semantic Kernel** for LLM interaction, utilizes **DiffPlex** for visualizing content revisions, and implements strict rate-limiting via a specialized gate service to ensure API stability.

## Architectural Overview

The module is structured into four primary functional areas:
1.  **Global Settings**: Configuration for layered generation parameters (e.g., `LayeredContextConfig`).
2.  **Elements Generation**: Specialized services for character, faction, location, and item content.
3.  **Volume & Chapter Workflow**: The pipeline from `VolumeDesignService` to `ChapterGenerationBridge`.
4.  **Content Refinement**: Post-processing and visualization using `ContentPolisher` and `DiffPlex`.

### Component Map: Natural Language to Code Entity

The following diagram maps the high-level generation concepts to their respective implementation classes and services within the codebase.

**Figure 1: Generation Concept to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Novel Outline"]
        B["Volume Design"]
        C["Chapter Content"]
        D["Rewrite Suggestions"]
    end

    subgraph "Code Entity Space (Modules.Generate)"
        A1["OutlineService"]
        B1["VolumeDesignService"]
        C1["ChapterService"]
        C2["ChapterGenerationBridge"]
        D1["ContentPolisher"]
        D2["DiffPlex.Wpf"]
    end

    subgraph "Infrastructure (Services.Modules.ProjectData)"
        S1["GeneratedContentService"]
        S2["ContextService"]
    end

    A --> A1
    B --> B1
    C --> C1
    C1 --> C2
    C2 --> S1
    D --> D1
    D1 --> D2
    S1 --> S2
```
**Sources:** [Core/App/Bootstrap/DependencyInjection.cs:63-67](), [Core/App/Build/Dependencies.props:36-38]()

---

## Core Generation Services

### 1. Volume & Chapter Pipeline
The generation process follows a hierarchical flow. The `VolumeDesignService` handles the macro-level structure of the novel, which is then decomposed into individual chapters via the `ChapterService`.

*   **VolumeDesignService**: Manages the structural design of novel volumes, ensuring that the AI respects the overarching plot milestones defined in the Design module.
*   **ChapterGenerationBridge**: Acts as the intermediary between the UI ViewModels and the underlying `AIService`. It handles the assembly of the "Blueprint" (a detailed plan for a single chapter) before triggering full text generation.
*   **BlueprintService**: Responsible for generating the chapter-level plan, including required plot points, character appearances, and environmental descriptions.

### 2. Elements Generation
Beyond prose, the module generates structured data for world-building elements. These services are registered as singletons and provide the logic for the "Generate" buttons found in the Design module's element editors.

| Service | Responsibility |
| :--- | :--- |
| `CharacterRulesService` | Generates character backstories, personality traits, and dialogue styles. |
| `FactionRulesService` | Generates organizational hierarchies, goals, and historical backgrounds. |
| `LocationRulesService` | Generates geographical descriptions and atmospheric details. |
| `PlotRulesService` | Generates plot hooks and conflict resolutions. |

**Sources:** [Core/App/Bootstrap/DependencyInjection.cs:55-67](), [Core/App/Bootstrap/DependencyInjection.cs:30-34]()

---

## Generation Workflow & Data Flow

The data flow within the Generate module is governed by the `LayeredContextConfig`. This configuration ensures that the AI has access to the correct "layer" of information (e.g., global world rules vs. specific chapter context).

**Figure 2: Content Generation Data Flow**
```mermaid
sequenceDiagram
    participant UI as "GenerateViewModel"
    participant Gate as "GenerationGate"
    participant Bridge as "ChapterGenerationBridge"
    participant Context as "ContextService"
    participant AI as "AIService"
    participant Polish as "ContentPolisher"

    UI->>Gate: "RequestGeneration()"
    Gate->>Gate: "CheckRateLimit()"
    Gate->>Bridge: "Execute()"
    Bridge->>Context: "GetLayeredContext(LayeredContextConfig)"
    Context-->>Bridge: "Context Data"
    Bridge->>AI: "InvokeSemanticKernel(Prompt)"
    AI-->>Bridge: "Raw Prose"
    Bridge->>Polish: "RefineContent(RawProse)"
    Polish-->>UI: "Final Chapter Text"
```
**Sources:** [Core/App/Bootstrap/DependencyInjection.cs:95-101](), [Core/App/Build/Dependencies.props:19-22]()

---

## Content Refinement & Visualization

### ContentPolisher
The `ContentPolisher` service is invoked after the initial generation. Its primary roles include:
*   **Consistency Checking**: Comparing the generated text against the `ChapterMilestoneStore`.
*   **Style Alignment**: Adjusting the prose to match the user's defined writing style.
*   **Formatting**: Cleaning up AI-generated artifacts (e.g., markdown headers or unnecessary meta-commentary).

### Rewrite Visualization (DiffPlex)
When a user requests a rewrite of an existing chapter, the system uses the `DiffPlex.Wpf` library to provide a side-by-side comparison.
*   **Implementation**: The `DiffPlex` engine calculates line-level and word-level differences between the `CurrentChapterPersistenceService` state and the new output from the `AIService`.
*   **UI Integration**: The visualization is hosted within a `StandardDialog` or a dedicated comparison pane in the `CenterPanel`.

**Sources:** [Core/App/Build/Dependencies.props:36-38](), [Core/App/Bootstrap/DependencyInjection.cs:75-77]()

---

## GenerationGate & Rate Limiting

To prevent API exhaustion and provide a responsive UI, the `GenerationGate` service manages all outgoing AI requests from the Generate module.

*   **Concurrency Control**: Limits the number of simultaneous generation tasks.
*   **Queueing**: If the AI is busy, requests are queued with a priority based on the operation type (e.g., manual "Regenerate" takes priority over background "Blueprint" generation).
*   **Status Reporting**: Integrates with the `LoadingAnimationService` and `BusyOverlay` to provide visual feedback to the user during long-running generation tasks.

**Sources:** [Core/App/Bootstrap/DependencyInjection.cs:68-71](), [Core/App/Build/Dependencies.props:33-35]()

---

# Page: Validate Module

# Validate Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Core/App/Bootstrap/DependencyInjection.cs
- Core/App/Build/Modules.props

</details>



The Validate Module (`Modules/Validate`) provides the functionality for validating various content types within the Tianming novel AI writer. This includes world settings, character details, plot outlines, chapter content, and full novel texts. The module orchestrates a series of services to extract entities, validate descriptions, and identify inconsistencies, with a focus on auto-repair capabilities for contradictions.

## Overview of Validation Process

The validation process is initiated through the `ValidationIntro` UI, which allows users to select the scope of validation (e.g., world, character, plot, chapter, full text). Once triggered, the `UnifiedValidationService` coordinates the extraction of content entities, validation of their descriptions, and reconciliation of inconsistencies. The results are then displayed in the `ValidationSummary` UI, powered by `ValidationSummaryService` and `ValidationReportService`.

### Key Components

*   **`ValidationIntro`**: The user interface for selecting validation scope and initiating the validation process.
*   **`ValidationSummary`**: The UI component responsible for displaying validation results and reports.
*   **`ValidationSummaryService`**: Manages the overall validation summary data and interacts with `IValidationSummaryService`. [Core/App/Bootstrap/DependencyInjection.cs:43-45]()
*   **`IValidationSummaryService`**: An interface defining the contract for validation summary operations. [Core/App/Bootstrap/DependencyInjection.cs:43-45]()
*   **`ValidationReportService`**: Handles the generation and display of detailed validation reports.
*   **`UnifiedValidationService`**: The central orchestration service for all validation tasks.
*   **`ContentEntityExtractor`**: Responsible for identifying and extracting relevant entities from the novel content.
*   **`ContentDescriptionValidator`**: Validates the descriptions of extracted entities against predefined rules or contextual information.
*   **`ConsistencyReconciler`**: A crucial component for identifying and suggesting auto-repairs for contradictions found during validation.
*   **`ChapterRepairService`**: Specifically handles repair suggestions for chapter-level inconsistencies. [Core/App/Bootstrap/DependencyInjection.cs:61]()

## Validation Workflow

The following diagram illustrates the high-level workflow of the validation module:

```mermaid
graph TD
    A[ValidationIntro UI] --> B{Trigger Validation};
    B -- User Selection --> C[UnifiedValidationService];
    C -- Orchestrates --> D[ContentEntityExtractor];
    D -- Extracted Entities --> E[ContentDescriptionValidator];
    E -- Validation Results --> F[ConsistencyReconciler];
    F -- Contradictions/Suggestions --> G[ValidationSummaryService];
    G -- Displays --> H[ValidationSummary UI];
    F -- Auto-repair (e.g., Chapter) --> I[ChapterRepairService];
```
Sources:
[Core/App/Bootstrap/DependencyInjection.cs:43-45]()
[Core/App/Bootstrap/DependencyInjection.cs:61]()

## Implementation Details

### `ValidationIntro`

The `ValidationIntro` component serves as the entry point for users to interact with the validation system. It presents options for different validation scopes, such as:

*   **World Validation**: Checks consistency of world-building rules and facts.
*   **Character Validation**: Verifies character traits, backstories, and actions.
*   **Plot Validation**: Analyzes plot coherence, causality, and progression.
*   **Outline Validation**: Ensures the outline's structure and logical flow.
*   **Chapter Validation**: Focuses on individual chapter consistency and adherence to the plot.
*   **Full-Text Validation**: Comprehensive validation across the entire novel.

### `ValidationSummary` and Reporting

The `ValidationSummary` UI displays the results of the validation process. It leverages `ValidationSummaryService` and `IValidationSummaryService` to manage and present the data. The `ValidationReportService` is responsible for generating detailed reports, which might include:

*   List of identified issues (e.g., contradictions, inconsistencies, missing information).
*   Severity levels for each issue.
*   Contextual information for each issue (e.g., location in text, related entities).
*   Suggestions for auto-repair or manual correction.

The `ValidationSummaryService` is registered as a singleton in the dependency injection container, with `IValidationSummaryService` resolving to this implementation. [Core/App/Bootstrap/DependencyInjection.cs:43-45]()

### `UnifiedValidationService`

This service acts as the central coordinator for the entire validation pipeline. It orchestrates the calls to `ContentEntityExtractor`, `ContentDescriptionValidator`, and `ConsistencyReconciler`. Its responsibilities include:

1.  Receiving validation requests with specified scope.
2.  Initializing and managing the state of the validation process.
3.  Aggregating results from various sub-services.
4.  Passing aggregated results to `ValidationSummaryService` for display.

### `ContentEntityExtractor`

This component is responsible for parsing the novel content (world settings, character descriptions, plot points, chapter text) and identifying key entities. This might involve:

*   Named Entity Recognition (NER) for characters, locations, items, and factions.
*   Fact extraction from descriptive texts.
*   Relationship identification between entities.

### `ContentDescriptionValidator`

After entities are extracted, the `ContentDescriptionValidator` checks their descriptions for internal consistency and adherence to established rules. This could involve:

*   Checking character traits against their actions.
*   Verifying location descriptions against world rules.
*   Ensuring plot events align with character motivations.
*   Identifying logical fallacies or factual errors within descriptions.

### `ConsistencyReconciler`

The `ConsistencyReconciler` is a critical component that goes beyond simple error detection. It aims to:

*   Identify contradictions between different pieces of information (e.g., a character's age changing, a location's description conflicting with a map).
*   Propose solutions or auto-repairs for these contradictions.
*   For chapter-specific issues, it might interact with the `ChapterRepairService`.

The `ChapterRepairService` is registered as a singleton, indicating its central role in automated chapter corrections. [Core/App/Bootstrap/DependencyInjection.cs:61]()

### Dependency Injection Configuration

The validation-related services are configured as singletons in `DependencyInjection.cs`:

```csharp
services.AddSingleton<Services.Modules.ProjectData.Implementations.ValidationSummaryService>();
services.AddSingleton<Services.Modules.ProjectData.Interfaces.IValidationSummaryService>(sp =>
    sp.GetRequiredService<Services.Modules.ProjectData.Implementations.ValidationSummaryService>());
services.AddSingleton<Modules.Validate.ValidationSummary.ValidationResult.ChapterRepairService>();
```
Sources:
[Core/App/Bootstrap/DependencyInjection.cs:43-45]()
[Core/App/Bootstrap/DependencyInjection.cs:61]()

## Module Structure

The `Modules/Validate` directory contains the UI components and related services. The `Modules.props` file ensures that all XAML and C# files within this directory are automatically included in the build process. [Core/App/Build/Modules.props:11-17]()

```mermaid
graph TD
    subgraph "Modules/Validate"
        A[ValidationIntro.xaml/cs] --> B[ValidationIntroViewModel];
        C[ValidationSummary.xaml/cs] --> D[ValidationSummaryViewModel];
        B --> E[UnifiedValidationService];
        D --> E;
        E --> F[ContentEntityExtractor];
        E --> G[ContentDescriptionValidator];
        E --> H[ConsistencyReconciler];
        H --> I[ChapterRepairService];
        E --> J[ValidationSummaryService];
        J --> D;
        J --> K[ValidationReportService];
    end

    subgraph "Services/Modules/ProjectData"
        J_impl[ValidationSummaryService (Impl)]
        J_interface[IValidationSummaryService]
    end

    J --> J_impl;
    J_impl -- Implements --> J_interface;

    style J_impl fill:#f9f,stroke:#333,stroke-width:2px
    style J_interface fill:#f9f,stroke:#333,stroke-width:2px
```
Title: "Validate Module Code Entity Relationships"
Sources:
[Core/App/Bootstrap/DependencyInjection.cs:43-45]()
[Core/App/Bootstrap/DependencyInjection.cs:61]()
[Core/App/Build/Modules.props:11-17]()

---

# Page: Data Storage & Persistence

# Data Storage & Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Core/App/App.xaml.cs
- Core/App/Bootstrap/DependencyInjection.cs
- Core/App/Build/Services.props

</details>



The **Storage/** layer provides a unified infrastructure for managing application state, user configurations, and domain-specific data. It abstracts the complexities of file I/O, path resolution, and data consistency, ensuring that the AI-assisted writing process remains persistent across sessions. The system employs a "flush-on-exit" and "periodic-flush" pattern to minimize disk overhead while maintaining data integrity.

## Storage Architecture Overview

The persistence layer is built upon a strategy-based architecture that separates the *what* (data models) from the *how* (storage mechanisms). This allows the application to handle diverse data types—from simple JSON configuration files to complex directory structures for large novel projects—using a consistent set of interfaces.

### Core Storage Abstractions

The system categorizes storage into two primary patterns:
1.  **SingleFileStorage**: Used for flat configuration objects (e.g., UI settings, proxy rules).
2.  **DirectoryStorage**: Used for hierarchical module data where entities (like Characters or Plot Rules) are stored in individual files within a categorized folder structure.

The `StoragePathHelper` service acts as the central authority for path resolution, ensuring that all data is stored relative to the application's root `Storage/` directory using standardized naming conventions.

### Persistence Lifecycle

Data persistence is managed through a lifecycle that prioritizes performance and reliability:
*   **Initialization**: Services load data into memory during the BootstrapManager() phase.
*   **In-Memory Operations**: Active modifications occur on live objects within the `Services` or `Modules` layers.
*   **Flushing**: Data is serialized back to disk during application shutdown OnExit() or via periodic background tasks.
*   **Recovery**: A `ConsistencyReconciler` mechanism handles staging files and backup (`.bak`) reconciliation in the event of an unexpected crash.

For details, see [Storage Architecture & Strategies](#6.1).

## Data Storage Strategy Diagram

This diagram illustrates how the `IDataStorageStrategy` implementations bridge the gap between high-level service requests and the physical file system.

"Storage Strategy Logic"
```mermaid
graph TD
    subgraph "Code Entity Space (Services)"
        A["ModuleServiceBase"] -- "Request Persistence" --> B["IDataStorageStrategy"]
        C["ProjectManager"] -- "Path Resolution" --> D["IStoragePathHelper"]
    end

    subgraph "Persistence Implementation"
        B --> E["SingleFileStorage"]
        B --> F["DirectoryStorage"]
        E -- "Serialize JSON" --> G["AppConfig.json"]
        F -- "Manage Categories" --> H["ICategorySaver"]
    end

    subgraph "Physical Storage Space"
        G --> I["/Storage/Config/"]
        H --> J["/Storage/Modules/Design/Characters/"]
    end

    D -- "Resolve Path" --> I
    D -- "Resolve Path" --> J
```
Sources: [Core/App/Bootstrap/DependencyInjection.cs:24-25](), [Core/App/App.xaml.cs:21-22]()

## Physical Storage Layout

The physical `Storage/` directory is organized into four main sub-directories, each serving a specific layer of the application:

| Directory | Content Type | Examples |
| :--- | :--- | :--- |
| `Config/` | Core Application Config | `AppInfo.json`, `ProxySettings.json` |
| `Framework/` | UI & Appearance State | `ThemeSettings.json`, `FontPreferences.json`, `UIStateCache.json` |
| `Modules/` | Feature-specific Data | `AIAssistant/Sessions/`, `Design/Characters/`, `Generate/Blueprints/` |
| `Services/` | Backend Service Data | `AI/EmbeddingModels/`, `Project/PackageHistory/` |

### Module Data Management
Modules utilize the `ModuleServiceBase` to manage data without manual file handling. For instance, the `CharacterRulesService` [Modules/Design/Elements/CharacterRules/Services/CharacterRulesService.cs]() automatically maps its internal collection to the `/Storage/Modules/Design/Characters/` directory using the `DirectoryStorage` strategy.

For details, see [Storage Layout & Data Files](#6.2).

## Storage Path Resolution Diagram

This diagram maps the logical data categories used in the code to their physical locations on disk via the `StoragePathHelper`.

"Path Resolution Mapping"
```mermaid
graph LR
    subgraph "Logical Data Entities"
        Character["CharacterRules"]
        Theme["AppearanceTheme"]
        Model["AIModelConfig"]
        Session["ChatSession"]
    end

    subgraph "Code Helpers"
        SPH["StoragePathHelperService"]
    end

    subgraph "Disk Locations"
        D1["Storage/Modules/Design/Characters/*.json"]
        D2["Storage/Framework/Appearance/Theme.json"]
        D3["Storage/Modules/AIAssistant/Models/"]
        D4["Storage/Modules/AIAssistant/Sessions/"]
    end

    Character --> SPH
    Theme --> SPH
    Model --> SPH
    Session --> SPH

    SPH --> D1
    SPH --> D2
    SPH --> D3
    SPH --> D4
```
Sources: [Core/App/Bootstrap/DependencyInjection.cs:24-25](), [Core/App/App.xaml.cs:147-148]()

## Data Integrity and Recovery

To prevent data loss, the system implements a robust flushing mechanism. During the application shutdown sequence in `App.xaml.cs`, the `OnExit` method ensures all singleton services implementing persistence are flushed:

1.  **Stop Background Tasks**: Timers like `_autoLockTimer` are stopped [Core/App/App.xaml.cs:85]().
2.  **UI State Persistence**: Current UI state (window size, panel positions) is cached via `UIStateCache` [Core/App/App.xaml.cs:147]().
3.  **Service Flushing**: The `ProjectManager` and `GuideManager` trigger a final write-to-disk for all active novel data.
4.  **Consistency Check**: On next startup, the `ConsistencyReconciler` checks for `.tmp` or `.bak` files that indicate an interrupted write, performing auto-recovery where possible.

Sources: [Core/App/App.xaml.cs:85-148](), [Core/App/Bootstrap/DependencyInjection.cs:30-45]()

---

# Page: Storage Architecture & Strategies

# Storage Architecture & Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Core/App/App.xaml.cs
- Core/App/Build/Services.props

</details>



The storage architecture of the 天命 (Tianming) novel writer is designed to provide a robust, extensible, and crash-resilient persistence layer. It abstracts the physical storage medium through a strategy pattern, allowing the system to handle diverse data types—from simple application configurations to complex, hierarchical novel project data—while maintaining data integrity through a multi-stage flush and reconciliation mechanism.

## Storage Abstraction & Strategies

The system utilizes the `IDataStorageStrategy` interface to decouple business logic from file I/O operations. This allows different modules to choose the most efficient storage format (single file vs. directory structure) without changing the service implementation.

### Implementation Types

| Strategy | Implementation Class | Use Case |
| :--- | :--- | :--- |
| **Single File** | `SingleFileStorage` | Ideal for flat configurations, user preferences, and small datasets where atomic file writes are sufficient. |
| **Directory Based** | `DirectoryStorage` | Used for complex entities like novel chapters or character rules, where each item is stored as an individual file to prevent large-file corruption and improve partial update performance. |

### Standardized Path Resolution
The `StoragePathHelper` class acts as the central authority for path resolution. It ensures that all data is stored in standardized locations relative to the application execution directory, typically under the `Storage/` root. It handles the mapping between logical category names and physical disk paths.

**Sources:**
- `Framework/Common/Helpers/Storage/StoragePathHelper.cs` (Class definition)
- `Storage/IDataStorageStrategy.cs` (Interface definition)
- `Storage/Strategies/SingleFileStorage.cs` (Implementation)
- `Storage/Strategies/DirectoryStorage.cs` (Implementation)

---

## Module Data Management

The architecture simplifies data persistence for feature modules (Design, Generate, Validate) through the `ModuleServiceBase` and `ICategorySaver` interfaces. This "zero-maintenance" approach allows developers to add new data categories by simply registering them in the service layer.

### ModuleServiceBase Workflow
`ModuleServiceBase` provides a foundation for services that manage collections of data. It automates the loading and saving cycles, ensuring that data is correctly routed to the appropriate `IDataStorageStrategy`.

### ICategorySaver Interface
The `ICategorySaver` interface is implemented by services that need to participate in the global "Flush-on-Exit" or periodic save routines. It forces a standardized `SaveAsync` and `LoadAsync` pattern across all module-level storage.

**Data Flow Diagram: Module Storage Lifecycle**

```mermaid
graph TD
    subgraph "Service Layer"
        A["ModuleServiceBase"] -- "implements" --> B["ICategorySaver"]
        A -- "uses" --> C["IDataStorageStrategy"]
    end

    subgraph "Persistence Strategy"
        C -- "JSON Serialization" --> D["SingleFileStorage"]
        C -- "Individual Files" --> E["DirectoryStorage"]
    end

    subgraph "Physical Storage"
        D -- "Write" --> F["Storage/Modules/*.json"]
        E -- "Write" --> G["Storage/Modules/Category/Item.json"]
    end

    H["App.OnExit"] -- "Triggers" --> B
    B -- "FlushAll" --> A
```

**Sources:**
- `Framework/Common/Services/ModuleServiceBase.cs` (Base logic)
- `Storage/ICategorySaver.cs` (Interface definition)

---

## Consistency & Crash Recovery

The `GuideManager` and `ConsistencyReconciler` form the core of the system's data integrity layer. Because novel writing involves frequent, incremental updates, the system uses a staging mechanism to prevent data loss during power failures or application crashes.

### GuideManager Flush Mechanism
The `GuideManager` manages high-frequency data such as `ChapterMilestoneStore` and `ChapterSummaryStore`. It does not write directly to the primary data file on every change. Instead:
1. Data is updated in memory.
2. A `PendingFlush` flag is set.
3. On a scheduled interval or application exit, it executes `RecoverPendingFlush`.

### ConsistencyReconciler & Staging
The `ConsistencyReconciler` is responsible for reconciling the state between the working memory, the `.staging` files, and the `.bak` (backup) files.

- **Staging:** Before writing to the main file, data is written to a `.staging` file.
- **Atomic Swap:** Once the staging write is verified, it replaces the main file.
- **Recovery:** Upon startup, the `ConsistencyReconciler` checks for orphaned `.staging` files. If found, it indicates a crash occurred during the last save, and the reconciler restores the most complete version.

**Code Entity Mapping: Recovery Logic**

```mermaid
sequenceDiagram
    participant App as "App.xaml.cs"
    participant CM as "ConsistencyReconciler"
    participant GM as "GuideManager"
    participant FS as "FileSystem"

    App->>CM: "ReconcileAsync()"
    CM->>FS: "Check for .staging files"
    alt "Staging Found"
        CM->>FS: "Validate integrity"
        CM->>FS: "Restore to .json"
    else "No Staging"
        CM->>FS: "Verify .bak integrity"
    end
    
    App->>GM: "LoadAsync()"
    GM->>FS: "Read reconciled .json"
```

**Sources:**
- `Services/Modules/ProjectData/GuideManager.cs` (Flush logic)
- `Services/Modules/ProjectData/ConsistencyReconciler.cs` (Recovery logic)
- `Core/App/App.xaml.cs:88-155` (Startup sequence calling recovery)

---

## Performance Optimizations

To ensure a smooth user experience even with large projects, the storage layer implements several Win32-level optimizations during the startup and shutdown phases.

- **Priority Boosting:** During the `OnStartup` sequence, the process priority is set to `High` and `LatencyMode` to `Interactive` to speed up initial data loading [Core/App/App.xaml.cs:97-100]().
- **Power Throttling:** The application disables `PROCESS_POWER_THROTTLING` to ensure the CPU does not downclock while the `ConsistencyReconciler` is performing integrity checks [Core/App/App.xaml.cs:106-113]().
- **Async I/O:** All storage strategies implement `Task`-based asynchronous methods to prevent UI thread blocking during disk operations.

**Sources:**
- `Core/App/App.xaml.cs:95-115` (Process optimizations)
- `Storage/IDataStorageStrategy.cs` (Async method signatures)

---

# Page: Storage Layout & Data Files

# Storage Layout & Data Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Core/App/Build/Modules.props
- Core/App/Build/Services.props

</details>



This page documents the physical storage architecture of the 天命 (Tianming) AI Writer. The system utilizes a structured directory hierarchy under the `Storage/` root to separate application configuration, framework state, module-specific business data, and service-level assets like AI models.

## Storage Root Overview

The application follows a strict "Flush-on-Exit" and "Periodic-Flush" pattern to ensure data integrity. The physical layout is mirrored by the `StoragePathHelper` utility, which provides standardized path resolution for all components.

### Directory Hierarchy

| Root Directory | Purpose | Key Data Types |
| :--- | :--- | :--- |
| `Config/` | Application-level settings | `AppConfig.json`, API keys, global environment variables. |
| `Framework/` | UI and Infrastructure state | Themes, notification history, window positions, user preferences. |
| `Modules/` | Feature-specific business data | AI sessions, design rules, generated chapter drafts. |
| `Services/` | Service-level assets & configs | Embedding models (ONNX), vector indices, service-specific JSON. |

---

## Physical Directory Layout

### 1. Config/ (Application Configuration)
This directory contains the core configuration files required for the application to boot and connect to external services.
*   **Implementation:** Managed primarily by `BootstrapManager` during the `OnStartup` lifecycle [Core/App/App.xaml.cs:20-35]().
*   **Key Files:**
    *   `NetworkSettings.json`: Proxy configurations, PAC scripts, and SSL pinning hashes.
    *   `Security.json`: Encrypted credentials and application lock settings.

### 2. Framework/ (Infrastructure & UI)
Stores data related to the `Framework/` layer, ensuring the UI environment remains consistent across sessions.
*   **Appearance/**: Contains custom theme XAML files and `ThemeSettings.json` (SystemFollow, TimeBased triggers) [Framework/Appearance/ThemeManager.cs]().
*   **Notifications/**: `NotificationHistory.db` or JSON stores for past alerts and sound scheme preferences.
*   **User/**: Local profile cache, avatar images, and login history (IP2Region data).

### 3. Modules/ (Business Logic Data)
This is the most volatile directory, containing the actual creative output and rules defined by the user.
*   **AIAssistant/**: Stores `SKChatService` session histories and prompt version testing results.
*   **Design/**: Contains the structured rules for the world-building elements:
    *   `CharacterRules/`, `FactionRules/`, `LocationRules/`: JSON files defining the schema and AI generation parameters for each entity type.
*   **Generate/**: Stores the outputs of the `ChapterGenerationBridge`, including draft versions and `DiffPlex` rewrite histories.

### 4. Services/ (Service Assets)
Used for heavy assets and service-specific persistence that is independent of the UI modules.
*   **AI/Embeddings/**: Stores the local ONNX `bge-small-zh` model files used by `VectorSearchService` [Services/Framework/AI/VectorSearchService.cs]().
*   **ProjectData/**: Managed by `ProjectManager`. Contains the `WorkScope` data, including `ChapterMilestoneStore` and `VolumeFactArchiveStore`.

**Sources:** [Core/App/Build/Modules.props:1-20](), [Core/App/Build/Services.props:1-17]()

---

## Data Flow & Persistence Strategy

The application uses a layered storage strategy to balance performance with data safety.

### Persistence Lifecycle Diagram
This diagram shows how data moves from the "Code Entity Space" (ViewModels/Services) to the "Natural Language Space" (Physical Files).

**Title: Data Persistence Pipeline**
```mermaid
graph TD
    subgraph "Code Entity Space"
        VM["ViewModel (e.g., CharacterRulesViewModel)"]
        MB["ModuleServiceBase"]
        DS["IDataStorageStrategy"]
    end

    subgraph "Storage Layer (Physical)"
        SFS["SingleFileStorage (.json)"]
        DIRS["DirectoryStorage (Folders)"]
        BAK["Backup Staging (.bak)"]
    end

    VM -- "Update Data" --> MB
    MB -- "Trigger Flush" --> DS
    DS -- "Write Atomically" --> BAK
    BAK -- "Rename & Replace" --> SFS
    DS -- "Partitioned Save" --> DIRS

    style VM stroke-width:2px
    style SFS stroke-dasharray: 5 5
```
**Sources:** [Core/App/Build/Modules.props:7-18](), [Core/App/Build/Services.props:7-15]()

---

## QuestPDF Export & Versioning

The application includes a specialized pipeline for exporting novel content and managing version history.

### QuestPDF Export Pipeline
When a user exports a project, the `ProjectManager` invokes the QuestPDF-based pipeline:
1.  **Content Assembly**: `GeneratedContentService` fetches all chapter drafts.
2.  **Formatting**: The `Framework/Common` markdown components are converted into QuestPDF primitives.
3.  **Layout**: The `ThreeColumnLayout` logic is adapted for paginated PDF generation.
4.  **Output**: A physical `.pdf` file is written to the user-specified path outside the `Storage/` directory.

### Version History Packaging
The system maintains a history of changes using a snapshot mechanism:
*   **Incremental Backups**: Every major save operation (triggered by `GuideManager`) creates a timestamped entry in the `Storage/Services/ProjectData/History/` folder.
*   **Integrity Checks**: The `LedgerConsistencyChecker` validates that the physical files in `Modules/` match the metadata in `Services/`.
*   **Recovery**: In the event of a crash, the `ConsistencyReconciler` scans for `.bak` or `.tmp` files in the `Storage/` tree to restore the last known good state.

**Title: Storage Path Resolution**
```mermaid
graph LR
    subgraph "Path Logic"
        SH["StoragePathHelper"]
        BP["Build.props (GlobalPaths)"]
    end

    subgraph "Physical Targets"
        CFG["Storage/Config/"]
        FRM["Storage/Framework/"]
        MOD["Storage/Modules/"]
        SRV["Storage/Services/"]
    end

    SH -- "GetConfigPath()" --> CFG
    SH -- "GetThemePath()" --> FRM
    SH -- "GetModuleData(moduleName)" --> MOD
    SH -- "GetModelPath()" --> SRV
    BP -- "Defines BaseDir" --> SH
```
**Sources:** [Core/App/Build/Modules.props:12-17](), [Core/App/Build/Services.props:9-14]()

---

# Page: Glossary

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