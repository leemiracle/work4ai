<!-- source: DeepWiki mcp.deepwiki.com · repo zy-zmc/tianming-novel-ai-writer · page 2 Application Core & Startup · fetched 2026-11-12 -->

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

