<!-- source: DeepWiki mcp.deepwiki.com · repo Anil-matcha/Open-Generative-AI · page 7 Desktop Application (Electron) · fetched 2026-11-12 -->

# Desktop Application (Electron)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- afterPack.js
- electron/lib/localInference.js
- electron/lib/localInferenceRuntime.js
- electron/main.js
- package.json
- tests/localInferenceProgress.test.js

</details>



The Open Generative AI desktop application provides a native experience for the generative studios by wrapping the Vite-built frontend in an Electron container. This implementation allows for cross-platform distribution (macOS, Windows, Linux) while maintaining a unified codebase with the web version and enabling advanced local inference capabilities.

### System Architecture Overview

The desktop application operates as a standalone shell that loads the production build of the Vite application. The main process handles window lifecycle management, security configurations, platform-specific workarounds, and the orchestration of local AI engines.

#### Electron to Frontend Mapping
The following diagram illustrates how the Electron main process interacts with the filesystem, the frontend assets, and the local inference modules.

**Electron Process and Asset Flow**
```mermaid
graph TD
    subgraph "Main Process [electron/main.js]"
        A["app.whenReady()"] --> B["createWindow()"]
        B --> C["new BrowserWindow()"]
        C --> D["mainWindow.loadFile()"]
        A --> E["registerLocalInference()"]
        A --> F["registerWan2gp()"]
    end

    subgraph "Local Engines [electron/lib/]"
        E --> G["localInference.js (sd.cpp)"]
        F --> H["wan2gpProvider.js"]
    end

    subgraph "Frontend Assets [dist/]"
        I["index.html"]
        J["assets/ (JS/CSS)"]
    end

    subgraph "Platform Distribution"
        K["macOS (.dmg)"]
        L["Windows (.exe)"]
        M["Linux (.AppImage/.deb)"]
    end

    D -.->|"Loads"| I
    I --> J
    "electron-builder" --> K
    "electron-builder" --> L
    "electron-builder" --> M
```
**Sources:**
- [electron/main.js:70-82]()
- [package.json:139-140]()
- [package.json:39-116]()

---

### Main Process and Window Configuration

The core of the desktop application is defined in `electron/main.js`, which serves as the entry point for the Electron runtime [package.json:139](). It initializes a `BrowserWindow` with specific dimensions and security preferences tailored for the studio environment.

Key configurations include:
*   **Window Dimensions**: A default resolution of 1440x900 with a minimum size of 1024x640 [electron/main.js:29-33]().
*   **Security**: Implements `contextIsolation: true` and `nodeIntegration: false` to protect the application from untrusted web content, utilizing a `preload.js` script for IPC [electron/main.js:34-39]().
*   **External Links**: Overrides the default window opening behavior to force external URLs to open in the user's default system browser via `shell.openExternal` [electron/main.js:56-59]().

For a deep dive into the window lifecycle and macOS-specific styling (like `titleBarStyle: 'hiddenInset'`), see **[Electron Main Process (#7.1)]**.

**Sources:**
- [electron/main.js:26-68]()

---

### Build Pipeline and Platform Support

The application uses `electron-builder` to package the software for multiple operating systems. The build process is integrated into the root `package.json` scripts, requiring a sequence of setup, studio library compilation, and Vite bundling before the Electron packaging begins [package.json:24-30]().

#### Platform Targets
| Platform | Target Formats | Architectures |
| :--- | :--- | :--- |
| **macOS** | DMG | x64, arm64 (Apple Silicon) [package.json:60-72]() |
| **Windows** | NSIS (Installer) | x64 [package.json:74-84]() |
| **Linux** | AppImage, DEB | x64 [package.json:91-115]() |

#### Build Optimizations and Security
*   **SWC Pruning**: The `afterPack.js` script removes foreign Next.js SWC native binaries from the final bundle to reduce package size [afterPack.js:5-30]().
*   **Linux AppArmor**: The application includes a custom AppArmor profile to handle Chromium's user namespace sandbox restrictions on modern Linux kernels [package.json:95-100]().
*   **macOS Signing**: Implements ad-hoc codesigning during the packaging process [afterPack.js:32-37]().

For details on the build commands and the `afterPack.js` logic, see **[Build Pipeline and Packaging (#7.2)]**.

**Sources:**
- [package.json:24-37]()
- [afterPack.js:1-38]()

---

### Local Inference Engines

A primary feature of the desktop application is the ability to run AI models locally, bypassing remote API costs and latency. This is managed through two primary providers registered in the main process [electron/main.js:74-75]().

#### Local Inference Architecture
The system supports local image generation using `sd.cpp` and video/image generation via `Wan2GP` (Gradio-based).

**Inference Entity Mapping**
```mermaid
graph TD
    subgraph "Local Runtime [electron/lib/]"
        A["localInference.js"] -- "spawns" --> B["sd-cli / sd-cli.exe"]
        C["localInferenceRuntime.js"] -- "parses" --> D["ANSI Progress Chunks"]
        E["localInferenceAssets.js"] -- "manages" --> F["Binary Downloads"]
    end

    subgraph "Data Storage"
        G["MODELS_DIR"]
        H["BIN_DIR"]
    end

    A --> G
    A --> H
    D --> I["IPC: local-ai-progress"]
```

*   **sd.cpp Integration**: Uses a bundled or downloaded `sd-cli` binary to perform local image generation. It includes a robust download manager with range-resume support [electron/lib/localInference.js:71-146]() and a progress parser that translates raw terminal output into UI-friendly progress percentages [electron/lib/localInferenceRuntime.js:75-94]().
*   **Wan2GP**: Provides integration with local Gradio servers for advanced models like Wan2.1.

For details on model management, binary paths, and the IPC bridge, see **[Local Inference Engines (#7.3)]**.

**Sources:**
- [electron/lib/localInference.js:1-43]()
- [electron/lib/localInferenceRuntime.js:75-104]()
- [electron/main.js:3-4]()

---

