<!-- source: DeepWiki mcp.deepwiki.com · repo ningbainb/deepseek-harness-desktop · page 2 Desktop Application (Electron Shell) · fetched 2026-11-13 -->

# Desktop Application (Electron Shell)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.en.md](README.en.md)
- [README.md](README.md)
- [apps/dsh-desktop/package.json](apps/dsh-desktop/package.json)
- [apps/dsh-desktop/runtime-support/community-plugin-quality.json](apps/dsh-desktop/runtime-support/community-plugin-quality.json)
- [apps/dsh-desktop/runtime-support/known-good.json](apps/dsh-desktop/runtime-support/known-good.json)
- [apps/dsh-desktop/runtime-support/supported-runtimes.json](apps/dsh-desktop/runtime-support/supported-runtimes.json)
- [apps/dsh-desktop/scripts/verify-packaged-orphaned-managed-link.mjs](apps/dsh-desktop/scripts/verify-packaged-orphaned-managed-link.mjs)
- [apps/dsh-desktop/scripts/verify-profile-migration.mjs](apps/dsh-desktop/scripts/verify-profile-migration.mjs)
- [apps/dsh-desktop/src/electron-app.mjs](apps/dsh-desktop/src/electron-app.mjs)
- [apps/dsh-desktop/src/profile.mjs](apps/dsh-desktop/src/profile.mjs)
- [apps/dsh-desktop/test/profile.test.mjs](apps/dsh-desktop/test/profile.test.mjs)
- [docs/archive/desktop-2.5-dsh-coupling-audit.json](docs/archive/desktop-2.5-dsh-coupling-audit.json)
- [docs/archive/desktop-2.5-dsh-coupling-audit.md](docs/archive/desktop-2.5-dsh-coupling-audit.md)
- [docs/desktop.md](docs/desktop.md)
- [docs/launch/release-notes.md](docs/launch/release-notes.md)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/feature-baseline.json](scripts/feature-baseline.json)
- [scripts/validate-website.mjs](scripts/validate-website.mjs)
- [scripts/validate-website.test.mjs](scripts/validate-website.test.mjs)
- [website/index.html](website/index.html)
- [website/llms.txt](website/llms.txt)
- [website/robots.txt](website/robots.txt)
- [website/sitemap.xml](website/sitemap.xml)

</details>



The DeepSeek Harness Desktop application, located in `apps/dsh-desktop/` [apps/dsh-desktop/package.json:2-2](), serves as an Electron shell that integrates the DeepSeek Harness (DSH) runtime and a web-UI plugin monorepo. It provides a comprehensive AI coding desktop client, extending the capabilities of the official DSH runtime and web UI with desktop-specific features like plugin management, task automation, Git integration, and remote development [README.md:35-38](). This page offers a high-level overview of its core components, including main process startup, runtime supervision, inter-process communication (IPC), and window management.

The desktop application is designed to be an "out-of-the-box" solution, bundling Node.js and DSH, and even Git on Windows, eliminating the need for manual setup [README.md:40-41, README.md:118-122](). It operates with an independent `desktop` profile, ensuring it does not interfere with existing DSH configurations [README.md:210-211]().

For detailed information on specific aspects of the desktop application, please refer to the following child pages:
- [Runtime Lifecycle & Transport](#2.1)
- [Window Chrome, UI Surfaces & IPC](#2.2)
- [Extension Dock & Plugin Management](#2.3)
- [Conversation & Productivity Features](#2.4)
- [Telemetry, Privacy & Analytics](#2.5)

## Architecture Overview

The DeepSeek Harness Desktop application leverages Electron to provide a native desktop experience while hosting the DSH Web UI. The architecture involves a main Electron process that manages the application lifecycle, supervises the DSH runtime, handles IPC with renderer processes, and controls various window surfaces.

```mermaid
graph TD
    subgraph "DeepSeek Harness Desktop (Electron)"
        A[Main Process] --> B(DshRuntimeController);
        A --> C(IPC Main);
        A --> D(Window Management);
        A --> E(PluginManager);
        A --> F(TelemetryClient);
        C --> G(Renderer Process 1 - Main Window);
        C --> H(Renderer Process 2 - Settings Window);
        D --> G;
        D --> H;
        B --> I(DSH Runtime);
        E --> J(Extension Dock);
        F --> K(Product Analytics State);
        G --> L(Web UI Plugin Ecosystem);
        H --> L;
    end

    subgraph "DSH Runtime"
        I --> M(DSH Core Services);
        I --> N(DSH Web UI);
    end

    subgraph "Web UI Plugin Ecosystem"
        L --> O(Cordis-based Plugins);
        L --> P(Settings Bridge);
    end

    subgraph "External Services"
        K --> Q(Telemetry Endpoint);
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#bbf,stroke:#333,stroke-width:2px
    style G fill:#ccf,stroke:#333,stroke-width:2px
    style H fill:#ccf,stroke:#333,stroke-width:2px
    style I fill:#fcf,stroke:#333,stroke-width:2px
    style J fill:#ccf,stroke:#333,stroke-width:2px
    style K fill:#ccf,stroke:#333,stroke-width:2px
    style L fill:#fcf,stroke:#333,stroke-width:2px
    style M fill:#fcf,stroke:#333,stroke-width:2px
    style N fill:#fcf,stroke:#333,stroke-width:2px
    style O fill:#fcf,stroke:#333,stroke-width:2px
    style P fill:#fcf,stroke:#333,stroke-width:2px
    style Q fill:#fcf,stroke:#333,stroke-width:2px
```
Sources: [apps/dsh-desktop/src/electron-app.mjs:1-3224](), [apps/dsh-desktop/package.json:2-2](), [README.md:35-38](), [README.md:210-211]()

## Main Process Startup

The Electron main process (`src/main.mjs`) is the entry point for the desktop application. It initializes the Electron environment, sets up various services, and manages the overall application lifecycle. Key responsibilities during startup include:

*   **Application Icon and Version Resolution**: Resolving and applying the application icon and version information [apps/dsh-desktop/src/electron-app.mjs:9-10]().
*   **Community Links**: Defining and making available community-related URLs [apps/dsh-desktop/src/electron-app.mjs:18-23]().
*   **Desktop Ingress and Protocol Registration**: Setting up custom desktop protocols and ingress points [apps/dsh-desktop/src/electron-app.mjs:34-34]().
*   **Migration Services**: Handling migrations for community home, desktop versions (e.g., `DesktopV41Migration`, `DesktopV42Migration`), and legacy plugins [apps/dsh-desktop/src/electron-app.mjs:35-38, apps/dsh-desktop/src/electron-app.mjs:91-93]().
*   **Network Configuration**: Applying Electron proxy configurations and resolving network plans [apps/dsh-desktop/src/electron-app.mjs:78-83]().
*   **Profile Management**: Ensuring the desktop profile is correctly set up and handling agent team profile enablement [apps/dsh-desktop/src/electron-app.mjs:108-114]().
*   **Runtime Baseline and Integrity**: Creating a runtime baseline and validating the protected runtime graph to ensure integrity [apps/dsh-desktop/src/electron-app.mjs:115-117]().
*   **IPC Setup**: Registering desktop IPC channels for communication between main and renderer processes [apps/dsh-desktop/src/electron-app.mjs:67-67]().

For details on how the DSH runtime is managed, see [Runtime Lifecycle & Transport](#2.1).

Sources: [apps/dsh-desktop/src/electron-app.mjs:9-10](), [apps/dsh-desktop/src/electron-app.mjs:18-23](), [apps/dsh-desktop/src/electron-app.mjs:34-34](), [apps/dsh-desktop/src/electron-app.mjs:35-38](), [apps/dsh-desktop/src/electron-app.mjs:67-67](), [apps/dsh-desktop/src/electron-app.mjs:78-83](), [apps/dsh-desktop/src/electron-app.mjs:91-93](), [apps/dsh-desktop/src/electron-app.mjs:108-114](), [apps/dsh-desktop/src/electron-app.mjs:115-117]()

## Runtime Supervision

The desktop application is responsible for supervising the DSH runtime, which is the core AI programming environment. This involves launching, monitoring, and restarting the runtime as needed. The `DshRuntimeController` [apps/dsh-desktop/src/electron-app.mjs:134-134]() plays a central role in this process. The application also manages the transport mechanism for communication with the runtime, which can be either HTTP or a pipe-based transport [apps/dsh-desktop/src/electron-app.mjs:137-140]().

The runtime supervision also includes:
*   **Runtime Provider**: Managing the `ActiveRuntimeProvider` and `DshRuntimeProvider` [apps/dsh-desktop/src/electron-app.mjs:135-135]().
*   **Repair Coordinators**: Implementing `AutomaticRepairRunner` and `RepairRuntimeController` to handle incidents and ensure runtime stability [apps/dsh-desktop/src/electron-app.mjs:98-100, apps/dsh-desktop/src/electron-app.mjs:143-143]().
*   **Terminal Sessions**: Creating and managing desktop terminal panels [apps/dsh-desktop/src/electron-app.mjs:128-128]().

For a deeper dive into the runtime's lifecycle and transport mechanisms, refer to [Runtime Lifecycle & Transport](#2.1).

Sources: [apps/dsh-desktop/src/electron-app.mjs:98-100](), [apps/dsh-desktop/src/electron-app.mjs:128-128](), [apps/dsh-desktop/src/electron-app.mjs:134-134](), [apps/dsh-desktop/src/electron-app.mjs:135-135](), [apps/dsh-desktop/src/electron-app.mjs:137-140](), [apps/dsh-desktop/src/electron-app.mjs:143-143]()

## Inter-Process Communication (IPC)

IPC is crucial for communication between the Electron main process and its renderer processes (web views). The desktop application establishes various IPC channels to facilitate this interaction. `registerDesktopIpc` and `registerDesktopStartupIpc` [apps/dsh-desktop/src/electron-app.mjs:67-67]() are key functions for setting up these channels.

The IPC system supports:
*   **Extension IPC**: Communication specifically for managing extensions [apps/dsh-desktop/src/electron-app.mjs:42-42]().
*   **Runtime Protocol Streams**: Registering IPC for desktop runtime protocol streams [apps/dsh-desktop/src/electron-app.mjs:139-140]().
*   **Renderer Permissions**: Installing appropriate permissions for renderer processes [apps/dsh-desktop/src/electron-app.mjs:125-125]().

The `docs/archive/desktop-2.5-dsh-coupling-audit.md` [docs/archive/desktop-2.5-dsh-coupling-audit.md:1-2163]() and `docs/archive/desktop-2.5-dsh-coupling-audit.json` [docs/archive/desktop-2.5-dsh-coupling-audit.json:1-14450]() files provide a detailed audit of DSH coupling, including static imports and their classifications, which are relevant to understanding the IPC boundaries and capabilities.

For more in-depth information on IPC and UI surfaces, see [Window Chrome, UI Surfaces & IPC](#2.2).

Sources: [apps/dsh-desktop/src/electron-app.mjs:42-42](), [apps/dsh-desktop/src/electron-app.mjs:67-67](), [apps/dsh-desktop/src/electron-app.mjs:125-125](), [apps/dsh-desktop/src/electron-app.mjs:139-140](), [docs/archive/desktop-2.5-dsh-coupling-audit.md:1-2163](), [docs/archive/desktop-2.5-dsh-coupling-audit.json:1-14450]()

## Window Management

The desktop application manages various windows and UI surfaces to provide a rich user experience. This includes the main application window, settings window, and other specialized surfaces.

*   **Main Window**: The primary interface for interacting with DeepSeek Harness.
*   **Settings Window**: A dedicated window for managing application settings, installed via `installSettingsWindow` [apps/dsh-desktop/src/electron-app.mjs:124-124](). The state of this window is managed by `SettingsWindowStateStore` [apps/dsh-desktop/src/electron-app.mjs:127-127]().
*   **Star Prompt Surface**: A specialized UI surface for star prompts, installed via `installStarPromptSurface` [apps/dsh-desktop/src/electron-app.mjs:128-128]().
*   **Custom Window Chrome**: The application features a custom title bar and manages window state and DPI settings.
*   **Menus**: Installation of application menus, including an edit context menu [apps/dsh-desktop/src/electron-app.mjs:73-73]().
*   **Notifications**: Handling desktop notifications through `DesktopNotificationService` [apps/dsh-desktop/src/electron-app.mjs:88-88]().

The `DESKTOP_SURFACES` constant [apps/dsh-desktop/src/electron-app.mjs:53-53]() defines the various UI surfaces available in the desktop application.

For more details on window management and UI elements, refer to [Window Chrome, UI Surfaces & IPC](#2.2).

Sources: [apps/dsh-desktop/src/electron-app.mjs:53-53](), [apps/dsh-desktop/src/electron-app.mjs:73-73](), [apps/dsh-desktop/src/electron-app.mjs:88-88](), [apps/dsh-desktop/src/electron-app.mjs:124-124](), [apps/dsh-desktop/src/electron-app.mjs:127-127](), [apps/dsh-desktop/src/electron-app.mjs:128-128]()

## Plugin and Extension Management

The desktop application provides a robust system for managing plugins and extensions, enhancing the core DSH functionality. This is primarily handled by the `PluginManager` [apps/dsh-desktop/src/electron-app.mjs:59-59]().

Key aspects include:
*   **Staging and Compatibility**: `PluginStagingManager` [apps/dsh-desktop/src/electron-app.mjs:58-58]() handles the staging of external plugins, and `createHostCompatibilityProvider` [apps/dsh-desktop/src/electron-app.mjs:56-57]() ensures compatibility.
*   **Registry and Discovery**: `PluginRegistry` [apps/dsh-desktop/src/electron-app.mjs:60-60]() manages registered plugins, and `discoverSkills` [apps/dsh-desktop/src/electron-app.mjs:61-61]() finds available skills.
*   **Community Market**: Integration with a community market for extensions, managed by `createCommunityMarketService` [apps/dsh-desktop/src/electron-app.mjs:43-43]().
*   **Recovery**: `DesktopPluginRecovery` [apps/dsh-desktop/src/electron-app.mjs:91-91]() and `PluginRecoveryStore` [apps/dsh-desktop/src/electron-app.mjs:92-92]() are in place for recovering plugins.

The `scripts/feature-baseline.json` [scripts/feature-baseline.json:1-1073]() file outlines the core features and built-in plugins, including their IDs, packages, and required status in different contexts.

For a detailed explanation of plugin management, refer to [Extension Dock & Plugin Management](#2.3).

Sources: [apps/dsh-desktop/src/electron-app.mjs:43-43](), [apps/dsh-desktop/src/electron-app.mjs:56-57](), [apps/dsh-desktop/src/electron-app.mjs:58-58](), [apps/dsh-desktop/src/electron-app.mjs:59-59](), [apps/dsh-desktop/src/electron-app.mjs:60-60](), [apps/dsh-desktop/src/electron-app.mjs:61-61](), [apps/dsh-desktop/src/electron-app.mjs:91-91](), [apps/dsh-desktop/src/electron-app.mjs:92-92](), [scripts/feature-baseline.json:1-1073]()

## Telemetry, Privacy & Analytics

The desktop application incorporates telemetry and analytics features to understand usage patterns and improve the product, while adhering to privacy policies.

*   **Telemetry Client**: `ProductTelemetryClient` [apps/dsh-desktop/src/electron-app.mjs:130-130]() is responsible for sending telemetry data.
*   **Product Analytics State**: `ProductAnalyticsIdentityStore` [apps/dsh-desktop/src/electron-app.mjs:97-97]() manages the state of product analytics.
*   **Metrics Recorder**: `ProductMetricsRecorder` [apps/dsh-desktop/src/electron-app.mjs:95-95]() records various product metrics.
*   **Privacy Policy**: The application explicitly states its privacy policy, which details what data is collected and what is not (e.g., no conversations, code, paths, screenshots, or credentials) [README.en.md:74-74]().

For more information on data collection and privacy, see [Telemetry, Privacy & Analytics](#2.5).

Sources: [apps/dsh-desktop/src/electron-app.mjs:95-95](), [apps/dsh-desktop/src/electron-app.mjs:97-97](), [apps/dsh-desktop/src/electron-app.mjs:130-130](), [README.en.md:74-74]()

---

