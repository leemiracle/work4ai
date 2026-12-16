# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- afterPack.js
- docs/assets/video-23-thumbnail-v2.png
- docs/assets/video-23-thumbnail.png
- package.json

</details>



Open Generative AI is a free, uncensored, open-source alternative to proprietary creative platforms like Higgsfield AI, Freepik, and Krea AI [README.md:1-6](). It provides a unified interface for generating AI images, videos, cinematic shots, and lip-synced animations using over 400 state-of-the-art models [README.md:6]().

The project is built on a **Bring Your Own Key (BYOK)** model, where users provide their own [Muapi.ai](https://muapi.ai) API key to access high-performance inference engines while maintaining full control over their data and creative workflows [README.md:3-6]().

### High-Level System Architecture

The application is structured as a monorepo that supports three distinct distribution channels: a hosted Next.js web application, a local Vite-based development environment, and a cross-platform Electron desktop application [package.json:14-37]().

#### Code Entity Mapping: From UI to Logic
The following diagram illustrates how user-facing "Studio" concepts and external submodules map to specific code entities within the monorepo.

**System Entity Relationship**
```mermaid
graph TD
    subgraph "Natural Language Space (UI)"
        A["Image/Video/Cinema Studios"]
        B["Workflow Studio"]
        C["Agent Studio"]
        D["Design Agent"]
    end

    subgraph "Code Entity Space (Logic)"
        E["packages/studio"]
        F["packages/Vibe-Workflow"]
        G["packages/Open-Poe-AI"]
        H["packages/Open-AI-Design-Agent"]
        I["MuapiClient (lib/muapi.js)"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
    
    E & F & G & H --> I["MuapiClient (Unified SDK)"]
```
**Sources:** [package.json:8-13](), [package.json:123-126](), [README.md:76-78]()

### Monorepo Organization

The project uses `npm workspaces` to manage dependencies and shared logic across core studios and integrated submodules [package.json:8-13]().

| Path | Description | Role |
| :--- | :--- | :--- |
| `packages/studio` | Core Component Library | Shared React UI for Image, Video, Lip Sync, and Cinema studios [package.json:9](). |
| `packages/Vibe-Workflow` | Workflow Builder | Node-based AI pipeline builder [package.json:10](). |
| `packages/Open-Poe-AI` | Agent Platform | Conversational AI agent framework [package.json:11](). |
| `packages/Open-AI-Design-Agent` | Design Canvas | Creative agent for design tasks [package.json:12](). |
| `app/` | Next.js Application | Primary web entry point [package.json:15](). |
| `electron/` | Electron Main Process | Desktop wrapper and local inference management [package.json:139](). |

#### Architecture Data Flow
This diagram shows how different frontend entry points consume shared packages to communicate with the Muapi.ai backend or local inference binaries.

**Data Flow & Dependency Diagram**
```mermaid
graph LR
    subgraph "Entry Points"
        Next["Next.js App (app/)"]
        Vite["Vite/Electron (src/)"]
    end

    subgraph "Logic Layers"
        Studio["packages/studio"]
        LocalAI["Local Inference (sd.cpp/Wan2GP)"]
    end

    subgraph "External"
        API["api.muapi.ai"]
    end

    Next --> Studio
    Vite --> Studio
    Vite -.-> LocalAI
    Studio --> API
    LocalAI -.-> API
```
**Sources:** [package.json:14-37](), [package.json:123-126](), [afterPack.js:8-16]()

### Core Concepts

#### 1. The BYOK Model
The application does not manage its own user accounts or billing. It captures an API key and uses it in the `x-api-key` header for requests to the Muapi backend [README.md:3](). For desktop users, it also supports local inference via `sd.cpp` and `Wan2GP` [package.json:33]().

#### 2. Submodule Integration
The project leverages Git submodules to include specialized tools like `Vibe-Workflow` and `Open-Poe-AI`. These are built as separate workspaces and integrated into the main UI [package.json:8-13](), [package.json:24]().

#### 3. Desktop Distribution
The project includes a robust Electron build pipeline that packages the app for macOS, Windows, and Linux [package.json:27-37](). It features specialized post-build scripts to prune foreign SWC binaries and handle macOS ad-hoc signing [afterPack.js:5-38]().

### Next Steps

To dive deeper into specific areas of the codebase, refer to the following child pages:

*   **[Getting Started](#1.1)**: Step-by-step guide for local setup, npm workspace configuration, and obtaining Muapi.ai API keys.
*   **[Monorepo Architecture](#1.2)**: Detailed breakdown of the npm workspaces, submodule management, and how the Next.js and Electron shells consume shared packages.

**Sources:** [README.md:1-81](), [package.json:1-140](), [afterPack.js:1-38]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Dockerfile
- README.md
- afterPack.js
- docker-compose.yml
- docs/assets/video-23-thumbnail-v2.png
- docs/assets/video-23-thumbnail.png
- package.json

</details>



This guide provides the technical steps required to set up the Open Generative AI project locally. The project is structured as a monorepo using **npm workspaces**, containing a shared studio component library, a workflow builder, an agent framework, and multiple frontend implementations (Next.js and Vite/Electron).

## Prerequisites

Before beginning the installation, ensure your environment meets the following requirements:
*   **Node.js**: Version 20.0.0 or higher (Version 20 is used in the production Docker environment [Dockerfile:1-1]()).
*   **npm**: Version 7 or higher (required for workspace support).
*   **Git**: Required for submodule initialization.
*   **Operating System**: macOS, Windows, or Linux.

## Local Development Setup

The project uses a monorepo architecture where the core logic resides in `packages/` and is consumed by the root applications [package.json:8-13]().

### 1. Repository Initialization
Clone the repository and run the setup script. The `setup` script is critical as it initializes submodules, installs dependencies, and builds all internal packages [package.json:24-24]().

```bash
git clone https://github.com/Anil-matcha/Open-Generative-AI.git
cd Open-Generative-AI
npm run setup
```

### 2. Building Packages
The `npm run setup` command automatically triggers `build:packages`. This ensures that `studio`, `workflow-builder`, `ai-agent`, and `design-agent` are compiled and available for the frontends [package.json:19-23]().

### 3. Running the Development Servers
Open Generative AI provides two different web environments:

#### Next.js Web App
This is the primary web-based interface. It supports Server-Side Rendering (SSR) and hosts the Agent and Workflow modules.
```bash
npm run dev
```
The application will be available at `http://localhost:3000`.

#### Vite/Electron Frontend
This environment is used for the desktop application wrapper and provides a faster Hot Module Replacement (HMR) experience for client-side studio development.
```bash
npm run vite:dev
```
Sources: [package.json:14-25]()

### Data Flow: Installation to Execution

The following diagram illustrates the relationship between the npm scripts and the resulting build artifacts across the monorepo.

**Build Pipeline and Workspace Resolution**
```mermaid
graph TD
    subgraph "NPM_SCRIPTS [package.json]"
        SETUP["npm run setup"]
        BUILD_PKGS["npm run build:packages"]
        VITE_DEV["npm run vite:dev"]
        NEXT_DEV["npm run dev"]
    end

    subgraph "WORKSPACES [package.json]"
        STUDIO["packages/studio"]
        WORKFLOW["packages/Vibe-Workflow/..."]
        AGENTS["packages/Open-Poe-AI/..."]
        DESIGN["packages/Open-AI-Design-Agent/..."]
    end

    SETUP -->|"git submodule update"| WORKFLOW
    SETUP -->|"git submodule update"| AGENTS
    SETUP -->|"Triggers"| BUILD_PKGS
    
    BUILD_PKGS --> STUDIO
    BUILD_PKGS --> WORKFLOW
    BUILD_PKGS --> AGENTS
    BUILD_PKGS --> DESIGN

    STUDIO -->|"Imported by"| NEXT_DEV
    STUDIO -->|"Imported by"| VITE_DEV
    WORKFLOW -->|"Linked via file:"| NEXT_DEV
    AGENTS -->|"Linked via file:"| NEXT_DEV

    NEXT_DEV -->|"Serves Port 3000"| WEB_URL["Next.js App"]
    VITE_DEV -->|"Serves Port 5173"| VITE_URL["Vite SPA"]
```
Sources: [package.json:8-13](), [package.json:23-25](), [package.json:124-126]()

## Obtaining a Muapi.ai API Key

Open Generative AI operates on a "Bring Your Own Key" (BYOK) model. While the software is open-source, the underlying GPU compute is provided by the Muapi.ai infrastructure [README.md:1-6]().

1.  Visit [Muapi.ai](https://muapi.ai).
2.  Create an account to generate an API Key.
3.  In the Open Generative AI interface, enter your key in the **Settings** or **API Key** modal.
4.  The key is stored in `localStorage` and used by the `MuapiClient` to authenticate requests to the backend [README.md:23-30]().

## System Integration Map

This diagram bridges the gap between the high-level setup steps and the specific code entities that handle the application's initialization.

**Initialization Logic Map**
```mermaid
graph LR
    subgraph "Configuration_Entities"
        PKG_JSON["package.json"]
        DOCKER["Dockerfile"]
        AFTER_PACK["afterPack.js"]
    end

    subgraph "Build_Entities"
        NEXT_BUILD["next build"]
        VITE_BUILD["vite build"]
        ELECTRON_BUILD["electron-builder"]
    end

    PKG_JSON -- "defines workspaces" --> WORKSPACES["packages/*"]
    PKG_JSON -- "scripts.setup" --> SETUP_FLOW["Submodule + Install + Build"]
    DOCKER -- "multi-stage build" --> NEXT_BUILD
    VITE_BUILD -- "outputs dist/" --> ELECTRON_BUILD
    ELECTRON_BUILD -- "calls" --> AFTER_PACK
    AFTER_PACK -- "prunes" --> SWC_BIN["@next/swc-* binaries"]
```
Sources: [package.json:8-13](), [package.json:27-32](), [Dockerfile:13-17](), [afterPack.js:8-16]()

## Desktop App Installation (Optional)

To build the standalone desktop application, use the following commands based on your target platform. The build process first triggers a Vite production build before packaging with Electron [package.json:28-30]().

| Platform | Command | Output Directory |
| :--- | :--- | :--- |
| **macOS** | `npm run electron:build` | `release/` |
| **Windows** | `npm run electron:build:win` | `release/` |
| **Linux** | `npm run electron:build:linux` | `release/` |

**Post-Build Pruning:** The build pipeline includes an `afterPack.js` hook that removes foreign Next.js SWC native binaries (e.g., removing `swc-linux` when building for `mac`) to reduce the final `.asar` package size [afterPack.js:8-30]().

Sources: [package.json:28-37](), [package.json:43-46](), [afterPack.js:18-30]()

---

# Page: Monorepo Architecture

# Monorepo Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitmodules
- afterPack.js
- jsconfig.json
- next.config.mjs
- package-lock.json
- package.json
- packages/studio/package.json
- postcss.config.js
- vite.config.mjs

</details>



The Open Generative AI project is organized as a monorepo using **npm workspaces**. This architecture allows for a unified development environment where a shared component library (`packages/studio`) and several specialized submodule packages serve multiple frontend implementations, including a Next.js web application and a Vite-powered Electron desktop application.

## Workspace Structure

The repository is defined as a private workspace in the root `package.json` [package.json:1-13](). It manages dependencies for the top-level application while linking internal packages and submodules.

| Path | Type | Technology | Purpose |
| :--- | :--- | :--- | :--- |
| `/` | Root App | Next.js / Vite | Host for the web platform and entry point for Electron. |
| `/packages/studio` | Shared Library | React / Babel | Core AI generation interfaces and shared UI components. |
| `/packages/Vibe-Workflow` | Submodule | React / ReactFlow | Visual node-based pipeline builder (`workflow-builder`). |
| `/packages/Open-Poe-AI` | Submodule | React | Conversational AI agent interfaces (`ai-agent`). |
| `/packages/Open-AI-Design-Agent` | Submodule | React | Canvas-based creative agent (`design-agent`). |

### Dependency Graph

The following diagram illustrates how the different parts of the monorepo interact. The `studio` package acts as the central UI hub, consuming submodules and being consumed by the primary shells.

**System Architecture & Code Entities**
```mermaid
graph TD
    subgraph "Internal Packages & Submodules"
        STUDIO["package: studio"]
        WORKFLOW["package: workflow-builder"]
        AGENT["package: ai-agent"]
        DESIGN["package: design-agent"]
    end

    subgraph "Web Frontend (Next.js)"
        NEXT_APP["Root Next.js App"]
        STANDALONE["components/StandaloneShell.js"]
        NEXT_PAGE["app/studio/page.js"]
        NEXT_CONFIG["next.config.mjs"]
    end

    subgraph "Desktop Frontend (Vite/Electron)"
        VITE_APP["Vite SPA Shell"]
        MAIN_JS["src/main.js"]
        ELECTRON_MAIN["electron/main.js"]
    end

    STUDIO -->|Depends on| WORKFLOW
    STUDIO -->|Depends on| AGENT
    STUDIO -->|Depends on| DESIGN
    
    NEXT_CONFIG -->|Transpiles| STUDIO
    NEXT_PAGE -->|Renders| STANDALONE
    STANDALONE -->|Imports| STUDIO
    
    MAIN_JS -->|Imports| STUDIO
    ELECTRON_MAIN -->|Loads| VITE_APP
```
Sources: [package.json:8-13](), [packages/studio/package.json:27-29](), [next.config.mjs:1-4](), [package.json:139-139]()

## The Shared Studio Package

The `packages/studio` directory contains the business logic and UI for the generative AI tools. It is built as a standalone React library [packages/studio/package.json:1-5]().

### Key Characteristics:
- **Modular Consumption:** It exports the core studio modules (Image, Video, Cinema, Lip Sync) and the newer Agent/Workflow integrations.
- **Babel Compilation:** It uses Babel to transpile source files into a distributable `dist` directory [packages/studio/package.json:13-13]().
- **Tailwind Integration:** The studio has its own Tailwind CSS build process [packages/studio/package.json:12-12]() which generates a minified `dist/tailwind.css` consumed by the host apps.
- **Transpilation:** In the Next.js environment, the `next.config.mjs` is configured to transpile `studio`, `ai-agent`, `workflow-builder`, and `design-agent` to ensure compatibility [next.config.mjs:3-3]().

Sources: [packages/studio/package.json:1-14](), [next.config.mjs:1-6]()

## Submodule Integration

The monorepo leverages Git submodules to incorporate specialized AI tools. These are registered in `.gitmodules` [.gitmodules:1-10]() and linked via npm workspaces [package.json:10-12]().

1.  **Vibe-Workflow:** Provides the `workflow-builder` package for node-based AI pipelines [package.json:124-124]().
2.  **Open-Poe-AI:** Provides the `ai-agent` package for chat-based LLM interactions [package.json:125-125]().
3.  **Open-AI-Design-Agent:** Provides the `design-agent` package for canvas-driven AI design [package.json:12-12]().

These packages are mapped in `jsconfig.json` to facilitate clean imports across the monorepo [jsconfig.json:4-9]().

## Frontend Consumption Patterns

### 1. Next.js Implementation (Web)
The root Next.js application uses the `StandaloneShell` component to wrap the studio modules.
- **Route:** `app/studio/page.js`
- **Shell:** `StandaloneShell.js` handles high-level state like tab switching and API key management for the web environment.

### 2. Vite/Electron Implementation (Desktop)
The project uses Vite to build a Single Page Application (SPA) that is then wrapped by Electron.
- **Entry Point:** `src/main.js`
- **Desktop Wrapper:** `electron/main.js` creates the `BrowserWindow` [package.json:139-139]().
- **Packaging:** Uses `electron-builder` to package the `dist/` directory into platform-specific installers [package.json:28-32]().

### Build & Dev Pipeline

| Command | Action |
| :--- | :--- |
| `npm run setup` | Initializes submodules, installs dependencies, and builds all packages [package.json:24-24](). |
| `npm run build:packages` | Sequentially builds workflow, agent, design, and studio packages [package.json:23-23](). |
| `npm run dev` | Starts the Next.js development server [package.json:15-15](). |
| `npm run electron:dev` | Builds the Vite app and launches Electron [package.json:27-27](). |

**Data Flow: Build and Distribution**
```mermaid
sequenceDiagram
    participant S as Submodules (Workflow/Agent)
    participant P as packages/studio
    participant B as Build Scripts (package.json)
    participant E as Electron (Dist)
    
    Note over B: npm run setup
    B->>S: git submodule update
    B->>S: npm run build -w workflow-builder
    B->>S: npm run build -w ai-agent
    B->>P: npm run build:studio
    
    Note over B: npm run electron:build
    B->>P: Vite bundles studio into /dist
    B->>E: electron-builder packages /dist
    E->>E: afterPack.js (Prune SWC binaries)
```
Sources: [package.json:23-28](), [afterPack.js:1-30](), [packages/studio/package.json:11-14]()

## Platform Optimization (afterPack.js)
To optimize the Electron distribution, the `afterPack.js` script [afterPack.js:5-5]() executes after the bundling process. It performs two critical tasks:
1.  **Binary Pruning:** It removes Next.js SWC native binaries that do not match the target platform (e.g., removing `swc-linux` when building for macOS) to reduce the `app.asar` size [afterPack.js:8-30]().
2.  **Ad-hoc Signing:** On macOS, it performs an ad-hoc codesign of the `.app` bundle to ensure it can run on modern macOS versions [afterPack.js:32-37]().

Sources: [afterPack.js:1-38](), [package.json:46-46]()

---

# Page: Studio Modules

# Studio Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/studio/src/components/CinemaStudio.jsx
- packages/studio/src/components/ClippingStudio.jsx
- packages/studio/src/components/ImageStudio.jsx
- packages/studio/src/components/LipSyncStudio.jsx
- packages/studio/src/components/VideoStudio.jsx

</details>



The Open Generative AI platform is organized into specialized studio modules, each designed to handle specific generative modalities. These modules provide a unified interface for over 200 state-of-the-art AI models, abstracting the complexity of different API schemas into a consistent user experience.

The studios are implemented as modular components within `packages/studio` and are consumed by both the Next.js web application and the Vite/Electron desktop application [packages/studio/src/components/ImageStudio.jsx:1-1]().

### Module Overview

| Module | Primary Function | Input Types | Key Models / Families |
| :--- | :--- | :--- | :--- |
| **Image Studio** | Static visual generation | Text, Image(s) | Flux, Midjourney, SDXL, Nano [packages/studio/src/components/ImageStudio.jsx:13-14]() |
| **Video Studio** | Temporal visual generation | Text, Image, Video | Kling, Luma, Wan 2.1, Minimax [packages/studio/src/components/VideoStudio.jsx:13-15]() |
| **Lip Sync Studio** | Audio-driven facial animation | Image/Video + Audio | Infinite Talk, LTX Lipsync [packages/studio/src/components/LipSyncStudio.jsx:12-14]() |
| **Cinema Studio** | High-fidelity cinematic shots | Text + Camera Rig | Nano Banana Pro [packages/studio/src/components/CinemaStudio.jsx:138-138]() |
| **Extended Studios** | Specialized creative tools | Video, Audio, Assets | Clipping, Marketing, Recast [packages/studio/src/components/ClippingStudio.jsx:202-202]() |

### Architecture and Data Flow

All modules follow a shared lifecycle: configuration via standardized UI components (like `PromptComposer`), submission via the `MuapiClient` (proxied through `muapi.js`), and asynchronous polling. The following diagram illustrates how the frontend "Natural Language Space" maps to the "Code Entity Space".

**Studio-to-Backend Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (UI)"
        A["User Prompt / Parameters"]
        B["Selected Model ID"]
        C["Uploaded Assets"]
    end

    subgraph "Code Entity Space"
        D["ImageStudio.jsx / VideoStudio.jsx"]
        E["muapi.js (MuapiClient)"]
        F["models.js (Model Registry)"]
        G["persistKey.js (scopedPersistKey)"]
    end

    A --> D
    B --> F
    C --> E
    D --> E
    E -->|POST /api/v1/generate| H["Muapi.ai API"]
    H -->|Job ID| E
    D --> G
    E -->|Result Polling| D
```
Sources: [packages/studio/src/components/ImageStudio.jsx:5-7](), [packages/studio/src/components/VideoStudio.jsx:5-7](), [packages/studio/src/components/LipSyncStudio.jsx:5-7]()

---

### 1. Image Studio
The **Image Studio** handles Text-to-Image (T2I) and Image-to-Image (I2I) workflows. It includes a `DrawModal` for sketch-to-image tasks [packages/studio/src/components/ImageStudio.jsx:8-8]() and supports multi-image input for models like Flux Kontext [packages/studio/src/components/ImageStudio.jsx:21-21](). It uses `scopedPersistKey` to maintain user settings across sessions [packages/studio/src/components/ImageStudio.jsx:7-7]().

For details, see [Image Studio](#2.1).

### 2. Video Studio
The **Video Studio** provides tools for T2V, I2V, and V2V generation. It features a complex `ModelDropdown` that categorizes models by modality and provider [packages/studio/src/components/VideoStudio.jsx:149-176](). It supports advanced parameters like aspect ratio, duration, and resolution [packages/studio/src/components/VideoStudio.jsx:16-18]().

For details, see [Video Studio](#2.2).

### 3. Lip Sync Studio
The **Lip Sync Studio** focuses on audio-reactive animation. It operates in two distinct modes:
*   **Portrait Image:** Animates a static face using an audio file.
*   **Video Mode:** Re-syncs the lips of an existing video to match new audio [packages/studio/src/components/LipSyncStudio.jsx:13-14]().

It utilizes a `MediaPickerButton` to manage the multi-file upload pipeline for both source media and audio [packages/studio/src/components/LipSyncStudio.jsx:46-58]().

For details, see [Lip Sync Studio](#2.3).

### 4. Cinema Studio
The **Cinema Studio** is a specialized interface for photorealistic output. It provides a virtual camera rig UI where users select professional `CAMERA_MAP` bodies, `LENS_MAP` optics, and `APERTURE_EFFECT` settings [packages/studio/src/components/CinemaStudio.jsx:27-48](). These selections are processed by `buildNanoBananaPrompt` to generate highly descriptive prompts for the `nano-banana-pro` model [packages/studio/src/components/CinemaStudio.jsx:138-166]().

For details, see [Cinema Studio](#2.4).

### 5. Extended Studios
This category includes specialized modules like the **Clipping Studio**, which extracts highlights from long-form video [packages/studio/src/components/ClippingStudio.jsx:5-5](), and other creative tools for audio, motion graphics, and marketing. These studios often use the same `PromptComposer` primitives but with unique upload requirements and processing logic [packages/studio/src/components/ClippingStudio.jsx:11-27]().

For details, see [Extended Studios](#2.5).

### 6. Workflow and Agent Studios
These modules provide higher-level abstractions, such as node-based pipeline building and conversational AI agents. They integrate with external submodules like `Vibe-Workflow` and `Open-Poe-AI`.

For details, see [Workflow Studio and Agent Studios](#2.6).

---

### Navigation and Shell Integration

The modules are orchestrated by the application shell. The Next.js shell manages state and balance polling, while the Vite/Electron shell handles routing. Both shells utilize `PromptComposer` components to maintain a unified design language [packages/studio/src/components/prompt/PromptComposer.jsx:1-45]().

**Navigation and Component Loading**
```mermaid
graph LR
    subgraph "App Shell"
        Nav["Navigation State"]
    end

    subgraph "packages/studio/src/components"
        IS["ImageStudio.jsx"]
        VS["VideoStudio.jsx"]
        LS["LipSyncStudio.jsx"]
        CS["CinemaStudio.jsx"]
        CL["ClippingStudio.jsx"]
    end

    Nav -->|tab: image| IS
    Nav -->|tab: video| VS
    Nav -->|tab: lipsync| LS
    Nav -->|tab: cinema| CS
    Nav -->|tab: clipping| CL
```
Sources: [packages/studio/src/components/ImageStudio.jsx:1-1](), [packages/studio/src/components/VideoStudio.jsx:1-1](), [packages/studio/src/components/LipSyncStudio.jsx:1-1](), [packages/studio/src/components/CinemaStudio.jsx:1-1](), [packages/studio/src/components/ClippingStudio.jsx:1-1]()

---

# Page: Image Studio

# Image Studio

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/studio/src/components/DrawModal.jsx
- packages/studio/src/components/ImageStudio.jsx
- packages/studio/src/components/VideoStudio.jsx
- src/components/ImageStudio.js

</details>



The **Image Studio** is a comprehensive module designed for high-fidelity image generation and transformation. It supports both **Text-to-Image (T2I)** and **Image-to-Image (I2I)** workflows, providing a granular control layer over diffusion parameters such as guidance scale, sampling steps, and LoRA integration. The studio leverages a standardized model registry to dynamically adjust its UI based on the capabilities of the selected model.

## 1. Architecture and Data Flow

The Image Studio is implemented across two primary environments: a React-based component in `packages/studio` and a vanilla JS implementation in the root `src` directory. It manages a complex state machine for generation parameters, image uploads, and polling lifecycles, bridging user intent with the `muapi` client.

### System Entity Map
The following diagram maps the logical Studio components to their corresponding code entities.

**Natural Language to Code Entity Space**
```mermaid
graph TD
    subgraph "UI Layer (packages/studio/src/components/ImageStudio.jsx)"
        A["'Generate' Button"] --> B["handleGenerate() function"]
        C["Model Selector"] --> D["t2iModels / i2iModels"]
        E["UploadButton"] --> F["uploadFile()"]
        M["Canvas Overlay"] --> N["DrawModal.jsx"]
    end

    subgraph "Logic Layer (packages/studio/src/muapi.js)"
        B --> G["generateImage() / generateI2I()"]
        G --> H["MuapiClient API Call"]
        B --> I["scopedPersistKey()"]
    end

    subgraph "Persistence & Utilities"
        I --> J[("localStorage: image-studio-state")]
        F --> K["uploadHistory.js"]
        K --> L[("localStorage: muapi_uploads")]
    end

    style A stroke-dasharray: 5 5
    style C stroke-dasharray: 5 5
    style E stroke-dasharray: 5 5
```
**Sources:** [packages/studio/src/components/ImageStudio.jsx:3-43](), [packages/studio/src/muapi.js:5-10](), [packages/studio/src/persistKey.js:1-7]()

## 2. Generation Workflows

The studio toggles between modes based on the presence of reference images or specific model selections.

### 2.1 Text-to-Image (T2I)
The default mode where `imageMode` is `false`. It utilizes the `t2iModels` array to populate available models.
*   **Prompt Enhancer:** In the vanilla implementation, `ENHANCE_TAGS` are used to append descriptive quality modifiers [src/components/ImageStudio.js:9]().
*   **Quick Starters:** Pre-defined prompt templates from `QUICK_PROMPTS` allow users to rapidly test different styles [src/components/ImageStudio.js:9]().

### 2.2 Image-to-Image (I2I)
Triggered when a user uploads an image via the `UploadButton` or `createUploadPicker`.
*   **Model Switching:** The system switches the `selectedModel` to the first available entry in `i2iModels` and updates aspect ratio constraints [packages/studio/src/components/ImageStudio.jsx:204-215]().
*   **Multi-Image Support:** Certain models support multiple reference images. The `getMaxImagesForI2IModel` utility determines the selection limit [packages/studio/src/components/ImageStudio.jsx:21]().
*   **Draw-to-Edit:** The `DrawModal` component provides a canvas for users to sketch over images, which are then processed via `generateI2I` [packages/studio/src/components/DrawModal.jsx:2-15]().

**Sources:** [packages/studio/src/components/ImageStudio.jsx:200-230](), [src/components/ImageStudio.js:113-131](), [packages/studio/src/components/DrawModal.jsx:11-18]()

## 3. Advanced Parameters and LoRA

The studio provides controls to expose low-level diffusion settings:

| Parameter | React State | Vanilla State | Description |
| :--- | :--- | :--- | :--- |
| **Guidance Scale** | `guidanceScale` | `guidanceScale` | Controls prompt adherence (CFG Scale). [src/components/ImageStudio.js:49]() |
| **Steps** | `steps` | `steps` | Number of denoising iterations. [src/components/ImageStudio.js:50]() |
| **Seed** | `seed` | `seed` | Random seed; `-1` for randomization. [src/components/ImageStudio.js:51]() |
| **LoRA** | `lora` | `selectedLora` | Civitai LoRA model ID injection. [src/components/ImageStudio.js:60]() |
| **Aspect Ratio** | `aspectRatio` | `selectedAr` | Target dimensions (e.g., 1:1, 16:9). [packages/studio/src/components/ImageStudio.jsx:175]() |

**Sources:** [packages/studio/src/components/ImageStudio.jsx:170-190](), [src/components/ImageStudio.js:47-62]()

## 4. The Generation Lifecycle

The generation process is asynchronous, involving state updates, API submission, and polling.

### Lifecycle Sequence
```mermaid
sequenceDiagram
    participant User
    participant Studio as ImageStudio.jsx
    participant Canvas as DrawModal.jsx
    participant API as muapi.js
    participant Local as localInferenceClient.js

    User->>Canvas: Sketch/Draw
    Canvas->>API: generateI2I()
    User->>Studio: Click Generate
    alt Local Inference
        Studio->>Local: localAI.generate()
    else Remote API
        Studio->>API: generateImage() / generateI2I()
        API-->>Studio: Return Job ID
        loop Polling
            Studio->>API: pollForResult(jobId)
        end
    end
    Studio->>User: Display Result via downloadImage()
```

### Key Implementation Details:
1.  **Job Submission:** `handleGenerate` constructs the payload (prompt, model, negative prompt, scale) and calls `generateImage` or `generateI2I` [packages/studio/src/components/ImageStudio.jsx:5]().
2.  **Local Inference:** The desktop application can bypass the remote API using `localAI` via `localInferenceClient.js` for models like `sd.cpp` [src/components/ImageStudio.js:7-8]().
3.  **Asset Handling:** `downloadImage` facilitates local saving by creating a temporary blob URL from the result [packages/studio/src/components/ImageStudio.jsx:47-62]().

**Sources:** [packages/studio/src/components/ImageStudio.jsx:47-62](), [src/components/ImageStudio.js:42-45](), [packages/studio/src/components/DrawModal.jsx:400-415]()

## 5. DrawModal and Sketch-to-Image

The `DrawModal` is a specialized sub-module for interactive image editing.

*   **Tooling:** Supports `pencil`, `eraser`, `rect`, `arrow`, `text`, and `image` insertion [packages/studio/src/components/DrawModal.jsx:21-22]().
*   **Object-Based Canvas:** Instead of raw pixels, it maintains a `canvasObjects` array, allowing for Undo/Redo functionality [packages/studio/src/components/DrawModal.jsx:27-34]().
*   **Mask Generation:** For "draw-to-edit" modes, it flattens the canvas objects into an image overlay that serves as the `image` or `mask` field in the I2I request [packages/studio/src/components/DrawModal.jsx:11-15]().

**Sources:** [packages/studio/src/components/DrawModal.jsx:1-40](), [packages/studio/src/components/DrawModal.jsx:161-190]()

---

# Page: Video Studio

# Video Studio

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/studio/src/components/ImageStudio.jsx
- packages/studio/src/components/VideoStudio.jsx
- src/components/VideoStudio.js
- src/lib/muapi.js
- src/lib/pendingJobs.js

</details>



The **Video Studio** is a comprehensive interface for generating and manipulating AI videos. It supports three primary operational modes: **Text-to-Video (T2V)**, **Image-to-Video (I2V)**, and **Video-to-Video (V2V)**. The studio provides granular control over cinematic parameters including aspect ratio, duration, resolution, and motion effects, while leveraging the **Seedance 2.0** engine for extended video generation.

## Operational Modes and Data Flow

The studio dynamically switches its state based on user input and model selection. The logic for these transitions is handled by tracking `imageMode` and `v2vMode` flags [src/components/VideoStudio.js:48-51]().

| Mode | Trigger | Input Source | Model Registry |
| :--- | :--- | :--- | :--- |
| **T2V** | Default state | Text Prompt | `t2vModels` |
| **I2V** | Image upload via `UploadPicker` | Image + Text Prompt | `i2vModels` |
| **V2V** | Video file upload | Video + Tool Selection | `v2vModels` |

### Generation Lifecycle Diagram
This diagram illustrates the transition from user interaction in the UI to the execution of API calls in the `MuapiClient`.

```mermaid
graph TD
    subgraph "UI Layer (VideoStudio.js / VideoStudio.jsx)"
        A["User Input (Prompt/Upload)"] --> B{"Check Mode"}
        B -- "No Assets" --> C["Text-to-Video (T2V)"]
        B -- "Image Uploaded" --> D["Image-to-Video (I2V)"]
        B -- "Video Uploaded" --> E["Video-to-Video (V2V)"]
    end

    subgraph "Logic Layer"
        C --> F["generateVideo()"]
        D --> G["generateI2V()"]
        E --> H["processV2V()"]
    end

    subgraph "API Client (muapi.js)"
        F --> I["POST /v1/video/generations"]
        G --> J["POST /v1/video/image-to-video"]
        H --> K["POST /v1/video/video-to-video"]
        I & J & K --> L["savePendingJob()"]
        L --> M["pollForResult()"]
    end

    subgraph "Persistence"
        L -.-> N[("localStorage: muapi_pending_jobs")]
    end
```
**Sources:** [src/components/VideoStudio.js:22-54](), [packages/studio/src/components/VideoStudio.jsx:5-26](), [src/lib/pendingJobs.js:1-7](), [src/lib/muapi.js:171-200]()

---

## Parameter Controls

The Video Studio implements a dynamic configuration system that fetches valid parameters based on the `selectedModel`.

### 1. Aspect Ratio and Resolution
Aspect ratios (e.g., 16:9, 9:16, 1:1) are retrieved via utility functions that filter available options per model.
*   **Functions:** `getAspectRatiosForVideoModel(id)` and `getAspectRatiosForI2VModel(id)` [packages/studio/src/components/VideoStudio.jsx:16-19]().
*   **Implementation:** The UI renders these as a `PromptMenuItem` list within the `PromptComposer` [packages/studio/src/components/VideoStudio.jsx:32-42]().

### 2. Duration and Quality
*   **Duration:** Controlled by `getDurationsForModel(id)`, typically ranging from 5 to 10 seconds depending on the model's capabilities [src/components/VideoStudio.js:62-65]().
*   **Quality:** Models may expose a `quality` enum (e.g., "standard", "high") which is accessed via `getQualitiesForModel(id)` [packages/studio/src/components/VideoStudio.jsx:49-52]().

### 3. Motion and Effects (V2V)
When in `v2vMode`, the studio allows selecting specific "modes" or "effects" (e.g., watermark removal, style transfer).
*   **Logic:** `getModesForModel(id)` fetches the available operations for the selected tool [src/components/VideoStudio.js:70-70]().

**Sources:** [src/components/VideoStudio.js:57-80](), [packages/studio/src/components/VideoStudio.jsx:16-26](), [packages/studio/src/components/VideoStudio.jsx:49-52]()

---

## Seedance 2.0 Extend Mode

A specialized feature of the Video Studio is the **Extend** functionality, specifically associated with the Seedance model family. This allows users to take an existing generation and prolong its duration.

*   **Implementation:** The studio tracks `lastGenerationId` [src/components/VideoStudio.js:45-45](). When a generation is completed, an "Extend" button appears if the model supports it.
*   **Data Flow:** The `lastGenerationId` is passed as a `request_id` in the `generateVideo` payload to the Muapi backend [src/lib/muapi.js:181-181](), instructing the model to maintain temporal consistency from the previous clip.

**Sources:** [src/components/VideoStudio.js:45-46](), [src/lib/muapi.js:181-181](), [packages/studio/src/components/VideoStudio.jsx:5-6]()

---

## System Architecture: Code Entity Space

The following diagram maps the high-level Video Studio features to the specific JavaScript functions and Model Registry entities that implement them.

```mermaid
graph LR
    subgraph "Model Registry (models.js)"
        T2V_M["t2vModels Array"]
        I2V_M["i2vModels Array"]
        V2V_M["v2vModels Array"]
    end

    subgraph "Component State (VideoStudio.js)"
        S_MODEL["selectedModel"]
        S_AR["selectedAr"]
        S_DUR["selectedDuration"]
        S_IMG["uploadedImageUrl"]
    end

    subgraph "Helper Utilities"
        U_AR["getAspectRatiosForVideoModel()"]
        U_RES["getResolutionsForVideoModel()"]
        U_DUR["getDurationsForModel()"]
    end

    S_MODEL --> U_AR
    S_MODEL --> U_RES
    S_MODEL --> U_DUR
    
    T2V_M -.-> S_MODEL
    I2V_M -.-> S_MODEL
    V2V_M -.-> S_MODEL

    U_AR --> UI_DISPLAY["PromptComposer Dropdowns"]
```
**Sources:** [src/lib/models.js:1-2](), [src/components/VideoStudio.js:36-44](), [src/components/VideoStudio.js:57-69]()

---

## Generation and Polling

The studio follows an asynchronous "Submit-then-Poll" pattern to handle the long-running nature of video generation.

1.  **Submission:** The `handleSubmit` function triggers `generateVideo`, `generateI2V`, or `processV2V` via the `MuapiClient` [src/lib/muapi.js:171-200]().
2.  **Persistence:** Immediately after submission, the job metadata (ID, model, prompt) is stored in `localStorage` via `savePendingJob(job)` [src/lib/pendingJobs.js:3-11]().
3.  **Polling:** The system enters a polling loop using `pollForResult(requestId, key)` [src/lib/muapi.js:123-169](). This method checks the `/api/v1/predictions/{requestId}/result` endpoint at set intervals [src/lib/muapi.js:124-124]().
4.  **UI Updates:**
    *   **Pending:** The UI displays a loading state based on the polling status.
    *   **Success:** The `lastGenerationId` is updated, and the video URL (extracted from `result.outputs` or `result.url`) is rendered [src/lib/muapi.js:106-108]().
    *   **Failure:** `removePendingJob(requestId)` is called [src/lib/pendingJobs.js:13-20](), and an error is caught and formatted via `formatErrorMessage` [packages/studio/src/components/VideoStudio.jsx:6-6]().

**Sources:** [src/lib/muapi.js:123-169](), [src/lib/pendingJobs.js:1-25](), [packages/studio/src/components/VideoStudio.jsx:5-7]()

---

# Page: Lip Sync Studio

# Lip Sync Studio

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/studio/src/components/LipSyncStudio.jsx
- src/components/AgentStudio.js
- src/components/LipSyncStudio.js
- src/components/Sidebar.js
- src/components/WorkflowStudio.js

</details>



The Lip Sync Studio provides a specialized interface for synchronizing human speech or audio with visual media. It supports two primary operational modes: **Portrait Image** (generating a video from a static face and audio) and **Video mode** (re-syncing the mouth movements of an existing video to a new audio track).

## Overview and Implementation

The Lip Sync Studio is implemented as a modular component within the `packages/studio` library and integrated into the main application shells. It utilizes a two-step process: uploading media assets to a storage provider and then dispatching a processing job to the Muapi.ai backend.

### Operational Modes
The studio toggles between two modes which dictate the required inputs and available models:
1.  **Portrait Image Mode**: Requires a static image of a face (`uploadedImageUrl`) and an audio file (`uploadedAudioUrl`). [src/components/LipSyncStudio.js:13-15]().
2.  **Video Mode**: Requires a source video (`uploadedVideoUrl`) and a replacement audio file (`uploadedAudioUrl`). [src/components/LipSyncStudio.js:14-15]().

### Component Architecture
The UI is constructed using functional components that manage local state for file uploads, model selection, and resolution settings. The React implementation in `packages/studio` utilizes a sophisticated `PromptComposer` system for the input bar.

| Component | Responsibility |
| :--- | :--- |
| `LipSyncStudio` | Main container, state management for `inputMode`, `selectedModel`, and `selectedResolution`. [src/components/LipSyncStudio.js:8-24](), [packages/studio/src/components/LipSyncStudio.jsx:1-35]() |
| `MediaPickerButton` | Handles file selection, upload progress visualization (using `strokeDashoffset` for circular progress), and preview rendering for both images and videos. [packages/studio/src/components/LipSyncStudio.jsx:46-169]() |
| `Dropdown` | Custom floating menu for selecting models and resolutions, utilizing `PromptPopover` and `PromptMenuList`. [packages/studio/src/components/LipSyncStudio.jsx:174-232]() |
| `UploadPicker` | Shared utility for managing image uploads and history. [src/components/LipSyncStudio.js:95-112]() |
| `HistoryThumb` | Renders previous generations in a sidebar with status indicators and download actions. [packages/studio/src/components/LipSyncStudio.jsx:237-300]() |

**Sources:** [src/components/LipSyncStudio.js:8-112](), [packages/studio/src/components/LipSyncStudio.jsx:1-300]()

---

## Data Flow and Generation Lifecycle

The generation process follows an asynchronous pattern. Files are first uploaded to obtain public URLs, which are then sent as parameters to the generation API.

### Generation Pipeline Diagram
This diagram bridges the UI interaction to the underlying `MuapiClient` methods.

**Title: Lip Sync Generation Pipeline**
```mermaid
graph TD
    subgraph "UI Layer (LipSyncStudio.jsx / .js)"
        A["User Selects Mode"] --> B["MediaPickerButton / UploadPicker"]
        B --> C["Select Model (lipsyncModels)"]
        C --> D["Click Generate (handleGenerate)"]
    end

    subgraph "API Layer (muapi.js)"
        D --> E["uploadFile()"]
        E --> F["processLipSync()"]
    end

    subgraph "State Persistence"
        F --> G["savePendingJob()"]
    end

    subgraph "Polling Lifecycle"
        G --> H["muapi.pollForResult()"]
        H -- "status: 'processing'" --> H
        H -- "status: 'completed'" --> I["Update UI / removePendingJob()"]
    end
```
**Sources:** [src/components/LipSyncStudio.js:338-390](), [packages/studio/src/components/LipSyncStudio.jsx:5-17](), [src/lib/pendingJobs.js:6-6]()

### File Upload Pipeline
Before a generation starts, the studio ensures all required assets are hosted.
*   **Image/Video Assets**: Handled via `uploadFile`. In Video mode, the `videoFileInput` triggers an upload that updates `uploadedVideoUrl`. [src/components/LipSyncStudio.js:115-160]().
*   **Audio Assets**: Handled via `audioFileInput`. The studio tracks `uploadedAudioUrl` and displays a "✓ Audio ready" state upon completion. [src/components/LipSyncStudio.js:175-220]().
*   **Progress Tracking**: The React version uses a circular SVG progress indicator in `MediaPickerButton` to show real-time upload status. [packages/studio/src/components/LipSyncStudio.jsx:106-134]().

---

## Model Selection and Configuration

The studio filters available models based on the active `inputMode`. Models are defined in a central registry and categorized to ensure compatibility with the input types.

### Model Categories
The system uses helper functions to retrieve model metadata:
*   `imageLipSyncModels`: Models designed for static portraits (e.g., SadTalker). [src/components/LipSyncStudio.js:23-23](), [packages/studio/src/components/LipSyncStudio.jsx:13-13]()
*   `videoLipSyncModels`: Models designed for video-to-video translation (e.g., Wav2Lip). [src/components/LipSyncStudio.js:23-23](), [packages/studio/src/components/LipSyncStudio.jsx:14-14]()

### Model Mapping Diagram
This diagram shows how UI selections map to code entities in the model registry.

**Title: Model and Parameter Resolution**
```mermaid
graph LR
    subgraph "UI Selection"
        MODE["inputMode ('image' | 'video')"]
        MID["selectedModel (ID)"]
    end

    subgraph "Model Registry (models.js)"
        MODE --> F1["getCurrentModels()"]
        F1 --> LIST["imageLipSyncModels OR videoLipSyncModels"]
        MID --> F2["getLipSyncModelById()"]
        F2 --> M_OBJ["Model Object"]
        M_OBJ --> F3["getResolutionsForLipSyncModel()"]
    end

    subgraph "Generation Payload"
        M_OBJ --> P1["modelId"]
        F3 --> P2["resolution"]
    end
```
**Sources:** [src/components/LipSyncStudio.js:23-25](), [packages/studio/src/components/LipSyncStudio.jsx:12-17]()

---

## Generation Execution

The `handleGenerate` function orchestrates the final submission. It validates that the necessary API keys and files are present before calling the backend.

### Implementation Details
1.  **Validation**: Checks for `uploadedAudioUrl` and either `uploadedImageUrl` or `uploadedVideoUrl` depending on the mode. [src/components/LipSyncStudio.js:338-348]().
2.  **Payload Construction**: Maps internal state to the `muapi.processLipSync` parameters.
    *   For `image` mode: `image: uploadedImageUrl`. [src/components/LipSyncStudio.js:372-372]().
    *   For `video` mode: `video: uploadedVideoUrl`. [src/components/LipSyncStudio.js:373-373]().
3.  **Job Tracking**: Once a job is submitted, it is added to the `pendingJobs` store via `savePendingJob` to allow for session resumption if the user refreshes the page. [src/components/LipSyncStudio.js:385-385](), [src/lib/pendingJobs.js:6-6]().

### Execution Logic
The call to `processLipSync` abstracts the HTTP request to the Muapi backend, ensuring the correct `modelId` and media fields are populated.

```javascript
// Simplified logic from src/components/LipSyncStudio.js
const result = await muapi.processLipSync({
    modelId: selectedModel,
    audio: uploadedAudioUrl,
    image: inputMode === 'image' ? uploadedImageUrl : undefined,
    video: inputMode === 'video' ? uploadedVideoUrl : undefined,
    resolution: selectedResolution
});
```
**Sources:** [src/components/LipSyncStudio.js:368-380](), [packages/studio/src/muapi.js:5-5]()

## UI Integration
The studio is integrated into the application shells via dynamic routing. In the vanilla JS shell, the `Sidebar` triggers a `navigate` event which swaps the view to the `LipSyncStudio` container. [src/components/Sidebar.js:51-53]().

**Sources:** [src/components/Sidebar.js:21-84](), [src/components/LipSyncStudio.js:9-10]()

---

# Page: Cinema Studio

# Cinema Studio

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/studio/src/components/CinemaStudio.jsx
- src/components/CinemaStudio.js
- src/lib/promptUtils.js
- src/styles/global.css

</details>



Cinema Studio is a specialized interface within the Open Generative AI platform designed for high-end cinematic image generation. It abstracts complex prompt engineering into a "Camera Builder" UI, allowing users to configure virtual camera rigs—including specific camera bodies, lenses, focal lengths, and apertures—which are then translated into precise natural language descriptors for the underlying generative models.

## Camera Builder UI

The Cinema Studio provides a tactile interface for defining photographic parameters. This UI mimics the physical process of selecting gear in a film studio, offering visual previews for various professional equipment.

### Virtual Rig Parameters
The system tracks state for four primary cinematic variables:
*   **Camera Body**: Selects the sensor type and color science (e.g., Modular 8K Digital vs. Classic 16mm Film).
*   **Lens Type**: Defines the optical characteristics (e.g., Anamorphic, Extreme Macro, or Vintage Prime).
*   **Focal Length**: Controls the field of view and perspective compression (8mm to 85mm).
*   **Aperture**: Determines the depth of field and bokeh quality (f/1.4 to f/11).

### Implementation Details
The UI is implemented using a "Scroll Column" pattern where users can drag or scroll through visual previews of gear.
*   **State Management**: The `CinemaStudio` component maintains a `currentSettings` object [src/components/CinemaStudio.js:13-20](). In the React package, it uses `useState` hooks for `camera`, `lens`, `focalLength`, and `aperture` [packages/studio/src/components/CinemaStudio.jsx:218-221]().
*   **Visual Assets**: High-quality WebP previews for each piece of equipment are mapped in `ASSET_URLS` [packages/studio/src/components/CinemaStudio.jsx:107-129]().
*   **Interactivity**: The `CameraControls` function utilizes `mousedown`, `mousemove`, and `mouseup` listeners to implement custom drag-to-scroll logic with snapping capabilities [src/components/CameraControls.js:83-110]().

| Feature | Code Entity | Role |
| :--- | :--- | :--- |
| Main Container | `CinemaStudio()` | Orchestrates the hero section, prompt bar, and overlay [src/components/CinemaStudio.js:8-36](). |
| Gear Selector | `CameraControls()` | Manages the selection columns for camera, lens, and aperture [src/components/CameraControls.js:32-43](). |
| Preview Assets | `ASSET_URLS` | Maps gear names to WebP files in `/assets/cinema/` [packages/studio/src/components/CinemaStudio.jsx:107-129](). |
| Persistence | `scopedPersistKey` | Handles local storage of user settings [packages/studio/src/components/CinemaStudio.jsx:5](). |

**Sources:** [src/components/CinemaStudio.js:13-86](), [src/components/CameraControls.js:4-155](), [packages/studio/src/components/CinemaStudio.jsx:25-136]()

---

## Prompt Translation Layer

The core technical innovation of Cinema Studio is the translation of UI-selected gear into a structured prompt that the AI model can interpret effectively.

### The `buildNanoBananaPrompt` Function
This utility function acts as the "compiler" for the cinematic request. It takes the raw user input (base prompt) and appends a layered string of descriptors based on the selected camera rig.

```javascript
// Implementation of the prompt builder
function buildNanoBananaPrompt(basePrompt, camera, lens, focalLength, aperture) {
  const cameraDesc = CAMERA_MAP[camera] || camera;
  const lensDesc = LENS_MAP[lens] || lens;
  const perspective = FOCAL_PERSPECTIVE[focalLength] || "";
  const depthEffect = APERTURE_EFFECT[aperture] || "";
  const parts = [
    basePrompt,
    `shot on a ${cameraDesc}`,
    `using a ${lensDesc} at ${focalLength}mm ${perspective ? `(${perspective})` : ""}`,
    `aperture ${aperture}`,
    depthEffect,
    "cinematic lighting",
    "natural color science",
    "high dynamic range",
    "professional photography, ultra-detailed, 8K resolution",
  ];
  return parts.filter((p) => p && p.trim() !== "").join(", ");
}
```
[packages/studio/src/components/CinemaStudio.jsx:138-166]()

### Mapping Natural Language to Model Prompts
The system uses several lookup tables to convert technical settings into descriptive phrases:
*   **`CAMERA_MAP`**: Maps "Modular 8K Digital" to "modular 8K digital cinema camera" [src/lib/promptUtils.js:19-26]().
*   **`LENS_MAP`**: Maps "Creative Tilt Lens" to "creative tilt lens effect" [src/lib/promptUtils.js:28-40]().
*   **`FOCAL_PERSPECTIVE`**: Maps `35` (mm) to "natural cinematic perspective" [src/lib/promptUtils.js:42-49]().
*   **`APERTURE_EFFECT`**: Maps `f/1.4` to "shallow depth of field, creamy bokeh" [src/lib/promptUtils.js:51-55]().

### Data Flow: UI to Prompt
The following diagram illustrates how user interactions in the `CameraControls` component flow through the translation layer to form the final API payload.

**Cinema Studio Translation Pipeline**
```mermaid
graph TD
    subgraph "UI Space (CameraControls.js)"
        A["User selects 'f/1.4'"] --> B["updateState('aperture', 'f/1.4')"]
        C["User selects '85mm'"] --> D["updateState('focal', 85)"]
    end

    subgraph "Logic Space (promptUtils.js)"
        B --> E["buildNanoBananaPrompt()"]
        D --> E
        E --> F["Lookup APERTURE_EFFECT['f/1.4']"]
        E --> G["Lookup FOCAL_PERSPECTIVE[85]"]
        F --> H["'shallow depth of field, creamy bokeh'"]
        G --> I["'classic portrait perspective'"]
    end

    subgraph "Code Entity Space (muapi.js)"
        H --> J["Final Prompt String"]
        I --> J
        J --> K["generateImage(payload)"]
    end
```
**Sources:** [src/lib/promptUtils.js:19-92](), [packages/studio/src/components/CinemaStudio.jsx:138-166]()

---

## Technical Architecture and Data Flow

Cinema Studio follows a strict unidirectional data flow. When a user clicks "Generate", the local state is compiled into a single prompt string and sent to the high-fidelity image generation model.

### Component Hierarchy
1.  **`CinemaStudio`**: Root component. Holds the `currentSettings` state and manages the generation lifecycle [src/components/CinemaStudio.js:8-13]().
2.  **`CameraControls`**: Child component. Provides the interface for gear selection and fires `onChange` callbacks [src/components/CameraControls.js:63-70]().
3.  **`PromptComposer`**: (In React package) Standardized input bar for the base scene description and resolution/aspect ratio settings [packages/studio/src/components/CinemaStudio.jsx:325-412]().

### Interaction Sequence
The diagram below maps the sequence of function calls and data transformations during a generation cycle.

**Generation Lifecycle Sequence**
```mermaid
sequenceDiagram
    participant User
    participant CS as "CinemaStudio.jsx"
    participant CC as "CameraControls.js"
    participant PU as "promptUtils.js"
    participant MA as "muapi.js"

    User->>CC: Scrolls to 'Classic 16mm Film'
    CC->>CS: onChange(state)
    CS->>CS: setCamera('Classic 16mm Film')
    User->>CS: Clicks 'Generate'
    CS->>PU: buildNanoBananaPrompt(prompt, camera, lens, focal, aperture)
    PU-->>CS: Returns "Shot on classic 16mm film camera..."
    CS->>MA: generateImage({ prompt, aspect_ratio, resolution })
    MA-->>User: Returns Job ID / Starts Polling
```

### Model Constraints
While the UI offers granular control, the `buildNanoBananaPrompt` function injects mandatory quality tags to ensure high-fidelity output:
*   `professional photography`
*   `ultra-detailed`
*   `8K resolution`
*   `cinematic lighting`
*   `natural color science`
*   `high dynamic range`

These tags are hardcoded to maintain the "Cinema" aesthetic regardless of user input [packages/studio/src/components/CinemaStudio.jsx:149-163]().

**Sources:** [src/components/CinemaStudio.js:63-70](), [src/lib/promptUtils.js:66-92](), [packages/studio/src/muapi.js:4-10](), [packages/studio/src/components/CinemaStudio.jsx:138-166]()

---

# Page: Extended Studios

# Extended Studios

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/studio/src/components/AiInfluencerStudio.jsx
- packages/studio/src/components/AudioStudio.jsx
- packages/studio/src/components/ClippingStudio.jsx
- packages/studio/src/components/MarketingStudio.jsx
- packages/studio/src/components/RecastStudio.jsx
- packages/studio/src/components/VibeMotionStudio.jsx

</details>



The **Extended Studios** represent a suite of specialized generative AI modules within the platform, designed for specific creative workflows beyond standard text-to-image or text-to-video generation. These studios leverage the `MuapiClient` to interface with targeted AI models for highlight extraction, audio synthesis, motion graphics, character swapping, marketing automation, and digital influencer creation.

## Clipping Studio

The **Clipping Studio** is designed for AI-driven video highlight extraction. It allows users to upload long-form video content and automatically generate viral-style clips or specific highlights based on AI analysis.

### Workflow and Implementation
The studio utilizes a specialized upload pipeline restricted to `MAX_VIDEO_SIZE_MB` (100MB) [packages/studio/src/components/ClippingStudio.jsx:29-30](). It uses the `runClipping` function from the Muapi client to initiate the extraction process [packages/studio/src/components/ClippingStudio.jsx:5]().

**Key Functions:**
- `handleUpload`: Manages the binary upload via `uploadFile` and tracks progress [packages/studio/src/components/ClippingStudio.jsx:254-282]().
- `handleGenerate`: Calls `runClipping` with the uploaded `video_url` and optional prompt/aspect ratio [packages/studio/src/components/ClippingStudio.jsx:304-335]().

### Clipping Data Flow
| Step | Action | Code Reference |
| :--- | :--- | :--- |
| 1 | User selects video file | `UploadPicker` component |
| 2 | File uploaded to Muapi | `uploadFile(apiKey, file, onProgress)` [packages/studio/src/muapi.js:333-366]() |
| 3 | Generation Request | `runClipping(apiKey, params)` [packages/studio/src/muapi.js:255-266]() |
| 4 | Polling | `pollForResult(requestId)` [packages/studio/src/muapi.js:52-87]() |

**Sources:** [packages/studio/src/components/ClippingStudio.jsx:1-335](), [packages/studio/src/muapi.js:255-266]()

---

## Audio Studio

The **Audio Studio** provides text-to-audio and audio-to-audio generation capabilities, supporting models like `elevenlabs`, `stable-audio`, and `bark` defined in the `audioModels` registry [packages/studio/src/models.js:358-406]().

### Technical Architecture
The studio manages a complex state for audio playback and generation. It uses the `AudioFileUploader` component to handle reference tracks for audio-to-audio tasks [packages/studio/src/components/AudioStudio.jsx:70-119]().

**Core Logic:**
- **Model Selection:** Users choose from `audioModels` which determines if the input requires a prompt, an image, or a reference audio file [packages/studio/src/components/AudioStudio.jsx:322-350]().
- **Generation:** The `handleGenerate` function constructs a payload including `prompt`, `audio_url` (for reference), and `model` ID, then calls `generateAudio` [packages/studio/src/components/AudioStudio.jsx:434-469]().

**Sources:** [packages/studio/src/components/AudioStudio.jsx:1-469](), [packages/studio/src/models.js:358-406]()

---

## Vibe Motion Studio

**Vibe Motion Studio** is a motion graphics generator that translates text prompts into animated visual assets. A unique feature of this studio is its "Edit Mode," which allows for remixing existing animations by referencing a previous `request_id`.

### Motion Generation Pipeline
The studio tracks `history` in `localStorage` using a `scopedPersistKey` [packages/studio/src/components/VibeMotionStudio.jsx:79-82]().

**Key Methods:**
- `runMotionGraphics`: Used for initial generation [packages/studio/src/muapi.js:283-294]().
- `runMotionGraphicsEdit`: Used for remixing, passing an `edit_source_id` to the backend [packages/studio/src/muapi.js:296-308]().

### Remixing Logic
When a user clicks "Remix" on a history item, the `editMode` is enabled, and the `editSourceId` is set to the original item's `requestId` [packages/studio/src/components/VibeMotionStudio.jsx:158-165]().

**Sources:** [packages/studio/src/components/VibeMotionStudio.jsx:71-200](), [packages/studio/src/muapi.js:283-308]()

---

## Recast Studio

**Recast Studio** handles character and body swapping. It requires two primary inputs: a source video and a target identity (image or text description).

### Data Requirements
- **Source Video:** The base movement/scene.
- **Target Image:** The face or character to be "recast" into the video.
- **Model Registry:** Uses models from the `recastModels` array [packages/studio/src/models.js:408-430]().

### Component Structure
The studio implements an `AssetsDropdown` to manage previously uploaded videos and images, allowing users to reuse assets without re-uploading [packages/studio/src/components/RecastStudio.jsx:160-235](). The final generation is triggered via `processRecast` [packages/studio/src/muapi.js:268-281]().

**Sources:** [packages/studio/src/components/RecastStudio.jsx:1-235](), [packages/studio/src/muapi.js:268-281]()

---

## Marketing & AI Influencer Studios

These studios provide high-level abstractions over image and video generation for specific business use cases.

### Marketing Studio
Designed for AI ad generation, it allows users to upload product images and select "Avatars" (pre-defined influencers) to create promotional content [packages/studio/src/components/MarketingStudio.jsx:91-110]().
- **Function:** `generateMarketingStudioAd` [packages/studio/src/muapi.js:310-331]().

### AI Influencer Studio
A character builder that constructs a detailed prompt based on visual selections (Face, Hair, Body, Outfit, Environment).
- **Implementation:** It maps UI selections from `TABS_CONFIG` to `promptVal` strings [packages/studio/src/components/AiInfluencerStudio.jsx:16-100]().
- **Model:** Defaults to `nano-banana-pro` for high-fidelity character generation [packages/studio/src/components/AiInfluencerStudio.jsx:14]().

**Sources:** [packages/studio/src/components/MarketingStudio.jsx:1-110](), [packages/studio/src/components/AiInfluencerStudio.jsx:1-100]()

---

## Technical Mapping Diagrams

### Entity Association: UI to Muapi Methods
This diagram maps the Studio components to their corresponding `MuapiClient` (proxied via `muapi.js`) methods.

```mermaid
graph TD
    subgraph "React Components (Natural Language Space)"
        CS["ClippingStudio.jsx"]
        AS["AudioStudio.jsx"]
        VMS["VibeMotionStudio.jsx"]
        RS["RecastStudio.jsx"]
        MS["MarketingStudio.jsx"]
    end

    subgraph "API Methods (Code Entity Space)"
        RC["runClipping()"]
        GA["generateAudio()"]
        RMG["runMotionGraphics()"]
        PR["processRecast()"]
        GMA["generateMarketingStudioAd()"]
    end

    CS --> RC
    AS --> GA
    VMS --> RMG
    RS --> PR
    MS --> GMA
    
    RC --- muapi_js["muapi.js:255"]
    GA --- muapi_js2["muapi.js:241"]
    RMG --- muapi_js3["muapi.js:283"]
    PR --- muapi_js4["muapi.js:268"]
    GMA --- muapi_js5["muapi.js:310"]
```
**Sources:** [packages/studio/src/muapi.js:241-331](), [packages/studio/src/components/ClippingStudio.jsx:5](), [packages/studio/src/components/AudioStudio.jsx:5]()

### Generation Lifecycle: Recast & Clipping
This diagram illustrates the two-step upload and process flow shared by studios requiring binary inputs.

```mermaid
sequenceDiagram
    participant UI as RecastStudio / ClippingStudio
    participant U as uploadFile (muapi.js)
    participant M as Muapi API (submit)
    participant P as pollForResult (muapi.js)

    UI->>U: select file -> uploadFile()
    U-->>UI: returns file_url
    UI->>M: processRecast(file_url) / runClipping(file_url)
    M-->>UI: returns request_id
    loop Polling
        UI->>P: pollForResult(request_id)
        P-->>UI: status: "processing" | "completed"
    end
    UI->>UI: setHistory(result_url)
```
**Sources:** [packages/studio/src/muapi.js:333-366](), [packages/studio/src/muapi.js:52-87](), [packages/studio/src/components/RecastStudio.jsx:455-480]()

---

# Page: Workflow Studio and Agent Studios

# Workflow Studio and Agent Studios

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/layout.js
- packages/studio/src/components/AgentStudio.jsx
- packages/studio/src/components/AppsStudio.jsx
- packages/studio/src/components/DesignAgentStudio.jsx
- packages/studio/src/components/WorkflowStudio.jsx
- packages/studio/src/components/WorkflowUI.jsx
- src/components/AgentStudio.js
- src/components/LipSyncStudio.js
- src/components/Sidebar.js
- src/components/WorkflowStudio.js

</details>



The Workflow and Agent Studios provide high-level abstractions for building complex AI pipelines and conversational interfaces. While the core Studios focus on single-model generations, these modules integrate multi-step logic, canvas-based design, and template-driven application deployment by leveraging the `Vibe-Workflow` and `Open-Poe-AI` submodule packages.

## Workflow Studio

The **Workflow Studio** is a visual, node-based pipeline builder that allows users to connect multiple AI models and logic gates into a single execution graph. It serves as a playground for complex multi-model generations (e.g., generating an image, then upscaling it, then animating it).

### Architecture and Data Flow
The studio is built as a wrapper around the `WorkflowBuilder` component from the `workflow-builder` (Vibe-Workflow) package [packages/studio/src/components/WorkflowUI.jsx:4-25](). It handles the orchestration between the UI and the Muapi backend for workflow persistence and execution.

#### Workflow Studio Integration
- **WorkflowStudio.jsx**: Manages the high-level state, including fetching template workflows, user-created workflows, and published community flows [packages/studio/src/components/WorkflowStudio.jsx:6-16]().
- **WorkflowUI.jsx**: A dynamic, client-side only component that mounts the `WorkflowBuilder` to prevent SSR issues with `reactflow` [packages/studio/src/components/WorkflowUI.jsx:19-35]().

#### Key Operations
| Function | Description | Source |
| :--- | :--- | :--- |
| `executeWorkflow` | Sends the node graph and inputs to the backend for execution. | [packages/studio/src/muapi.js:13]() |
| `getAllNodeSchemas` | Fetches the definitions for available nodes (Image, Video, Logic). | [packages/studio/src/muapi.js:14]() |
| `getWorkflowData` | Retrieves the JSON representation of a specific graph. | [packages/studio/src/muapi.js:15]() |

### Workflow Execution Bridge
The following diagram illustrates how the `WorkflowStudio` component bridges user interaction to the underlying `WorkflowBuilder` code entities.

**Workflow Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User creates a Pipeline"]
        B["User adds an Image Node"]
        C["User runs the Workflow"]
    end

    subgraph "Code Entity Space"
        D["WorkflowStudio.jsx"]
        E["WorkflowUI.jsx"]
        F["WorkflowBuilder (package)"]
        G["executeWorkflow()"]
        H["muapi.js"]
    end

    A --> D
    D --> E
    E --> F
    B --> F
    C --> G
    G --> H
```
**Sources:** [packages/studio/src/components/WorkflowStudio.jsx:128-136](), [packages/studio/src/components/WorkflowUI.jsx:9-18](), [packages/studio/src/muapi.js:13-16]()

---

## Agent Studio

The **Agent Studio** provides a conversational interface for interacting with specialized AI agents. It supports a community marketplace of agents and maintains persistent chat histories.

### Functional Components
- **Templates & Discovery**: Users can browse pre-configured agents or community-published agents [packages/studio/src/components/AgentStudio.jsx:8-9]().
- **Conversation Management**: Handles the lifecycle of a chat, including message history, markdown rendering with `react-markdown`, and real-time polling for agent responses [packages/studio/src/components/AgentStudio.jsx:10-14]().
- **Agent Creation**: A UI for defining agent behavior, system prompts, and icons [packages/studio/src/components/AgentStudio.jsx:15-16]().

### Data Structure
Agents are identified by a `slug`. The studio uses a two-step communication pattern for chat:
1. `sendAgentChatMessage`: Submits the user prompt [packages/studio/src/components/AgentStudio.jsx:13]().
2. `pollAgentChatResult`: Polls for the generated response [packages/studio/src/components/AgentStudio.jsx:14]().

**Sources:** [packages/studio/src/components/AgentStudio.jsx:3-16](), [packages/studio/src/components/AgentStudio.jsx:135-157]()

---

## Design Agent Studio

The **Design Agent Studio** is a canvas-based creative environment. Unlike the node-based Workflow Studio, it focuses on a free-form "Creative Canvas" where agents can manipulate visual elements directly.

### Implementation Details
It integrates the `CreativeCanvas` from the `design-agent` package [packages/studio/src/components/DesignAgentStudio.jsx:4-5](). A critical implementation detail is the synchronization of authentication tokens to `localStorage` and `sessionStorage` before the canvas mounts, ensuring the submodule can make authenticated requests to its own session endpoints [packages/studio/src/components/DesignAgentStudio.jsx:25-28]().

#### User Data Handling
The studio detects if it is running in a white-label environment (where `userEmail` and `balance` are passed as props) or a BYOK environment (where it must fetch balance via `getUserBalance`) [packages/studio/src/components/DesignAgentStudio.jsx:36-59]().

**Sources:** [packages/studio/src/components/DesignAgentStudio.jsx:8-18](), [packages/studio/src/components/DesignAgentStudio.jsx:63-75]()

---

## Apps Studio

The **Apps Studio** acts as a template marketplace, showcasing full-stack SaaS applications built on top of the Open Generative AI infrastructure.

### Template Categories
The studio displays two types of applications:
1. **Template Apps**: Open-source repositories (e.g., "AI Headshot Studio", "Nano Banana Studio") that users can clone and deploy with built-in Stripe integration [packages/studio/src/components/AppsStudio.jsx:13-64]().
2. **Community Apps**: A curated list of lifestyle, business, and creative tools (e.g., "Pet Product Studio", "AI Recruiter") [packages/studio/src/components/AppsStudio.jsx:66-90]().

### Interest Registration
The studio includes a lead-generation mechanism where users can register interest in specific apps, which triggers the `registerAppInterest` function in the API client [packages/studio/src/components/AppsStudio.jsx:10]().

**Sources:** [packages/studio/src/components/AppsStudio.jsx:1-12](), [packages/studio/src/components/AppsStudio.jsx:13-64]()

---

## Integration Architecture

The following diagram bridges the high-level Studio concepts to the specific packages and API routes used for integration.

**Studio Integration Logic**
```mermaid
graph LR
    subgraph "Frontend Studio Modules"
        WFS["WorkflowStudio.jsx"]
        AGS["AgentStudio.jsx"]
        DAS["DesignAgentStudio.jsx"]
        APS["AppsStudio.jsx"]
    end

    subgraph "Submodule Packages"
        VIBE["workflow-builder (Vibe-Workflow)"]
        POE["open-poe-ai"]
        DES["design-agent"]
    end

    subgraph "API Routes (api.muapi.ai)"
        RW["/api/workflow/*"]
        RA["/api/agents/*"]
        RP["/api/app/*"]
    end

    WFS -- "mounts" --> VIBE
    VIBE -- "calls" --> RW
    AGS -- "calls" --> RA
    DAS -- "mounts" --> DES
    APS -- "calls" --> RP
```

**Sources:** [packages/studio/src/components/WorkflowUI.jsx:4-25](), [packages/studio/src/components/DesignAgentStudio.jsx:63-75](), [packages/studio/src/muapi.js:6-16]()

---

# Page: Model Registry

# Model Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- models_dump.json
- packages/studio/src/models.js
- scripts/test_minimax_provider.js
- src/lib/models.js

</details>



The **Model Registry** is the central configuration system that defines the capabilities, constraints, and parameters for over 200 generative AI models supported by the platform. This system ensures that the UI components in the `packages/studio` can dynamically render input controls based on the specific requirements of each model (e.g., Flux, Nano, Kontext, MiniMax) without hardcoding logic for every individual endpoint.

## Configuration Architecture

The registry is primarily defined in `packages/studio/src/models.js`, which is an auto-generated file containing large arrays of model objects [packages/studio/src/models.js:1-2](). These objects serve as the "Source of Truth" for both the frontend UI and the API payload construction. A bridge file at `src/lib/models.js` exports these definitions for use in the standalone Electron and Vite environments [src/lib/models.js:1-5]().

### Model Definition Structure
Each model entry contains:
- **Metadata**: Unique `id`, display `name`, and the backend `endpoint` [packages/studio/src/models.js:4-6]().
- **Input Schema**: A detailed `inputs` object defining parameters like `prompt`, `aspect_ratio`, `width`, and `height` [packages/studio/src/models.js:7-36]().
- **Validation Rules**: Constraints such as `minValue`, `maxValue`, `step`, and `enum` values used for frontend validation and slider increments [packages/studio/src/models.js:60-62]().
- **Provider Info**: The originating AI provider (e.g., `google`, `blackforest`, `minimax`) [packages/studio/src/models.js:37-38](), [packages/studio/src/models.js:85-86]().

### Data Flow: From Registry to UI
The following diagram illustrates how the `models.js` registry bridges the gap between raw model definitions and the interactive Studio UI.

**Model Registry to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User selects 'Flux Dev'"]
        Prompt["User types a prompt"]
    end

    subgraph "Code Entity Space (packages/studio/src/)"
        Registry["models.js (t2iModels Array)"]
        Helper["utils.js (getModelById)"]
        UI["ImageStudio.jsx / VideoStudio.jsx"]
    end

    User -->|Triggers| Helper
    Helper -->|Queries| Registry
    Registry -->|Returns JSON Schema| UI
    UI -->|Renders| Controls["Input Components (Slider, Select, TextArea)"]
    Prompt -->|Validated by| Registry
```
Sources: [packages/studio/src/models.js:1-100](), [src/lib/models.js:1-5]()

## Model Families and Categories

Models are categorized into primary arrays based on their modality:
- `t2iModels`: Text-to-Image (e.g., `nano-banana`, `flux-dev`, `minimax-image-01`) [packages/studio/src/models.js:2](), [scripts/test_minimax_provider.js:43]().
- `t2vModels`: Text-to-Video.
- `i2iModels`: Image-to-Image.
- `i2vModels`: Image-to-Video.
- `audioModels`: Text-to-Audio and Audio Generation.
- `recastModels`: Character and body swapping.

Within these categories, models belong to specific **Families** such as `flux`, `nano`, `wan`, and `minimax` [scripts/test_minimax_provider.js:62](). Each family often shares specific flags like `hasPrompt` or custom `imageField` requirements for API submission.

For details on how these families are organized and the specific flags used to manage them, see [Model Families and Categories (#3.1)]().

## Input Schema and Utilities

The registry uses a standardized schema to describe every controllable parameter. This allows the system to support complex inputs like LoRA arrays (used by `flux-dev-lora`) which require nested object properties such as `model` (Civitai ID) and `weight` [packages/studio/src/models.js:101-133]().

### Standardized Input Attributes
| Attribute | Description | Example |
| :--- | :--- | :--- |
| `type` | Data type (string, int, array, number) | `"int"` [packages/studio/src/models.js:57]() |
| `enum` | Fixed list of valid options | `["1:1", "16:9"]` [packages/studio/src/models.js:18-29]() |
| `default` | Initial value for the UI | `1024` [packages/studio/src/models.js:59]() |
| `isEdit` | Flag indicating if the field is user-modifiable | `true` [packages/studio/src/models.js:143]() |

To interact with this data, the studio provides utility functions like `getModelById` and `getAspectRatiosForModel` to extract valid configurations for the current context.

For details on the input schema specification and the available helper functions, see [Model Input Schema and Utility Functions (#3.2)]().

### Schema Interaction Diagram
This diagram shows how the `inputs` object in `models.js` maps to specific code behaviors in the generation lifecycle.

**Input Schema to API Mapping**
```mermaid
graph LR
    subgraph "Model Registry (models.js)"
        Schema["inputs: { width, height, model_id }"]
    end

    subgraph "Utility Layer (utils.js)"
        GetModel["getModelById()"]
    end

    subgraph "API Client (MuapiClient.js)"
        Payload["Payload Construction"]
        Submit["generateImage()"]
    end

    Schema -->|Provides Defaults| GetModel
    GetModel -->|Informs| Payload
    Payload -->|Mapped to| Submit
    Submit -->|POST to| Endpoint["/api/v1/{endpoint}"]
```
Sources: [packages/studio/src/models.js:134-167](), [scripts/test_minimax_provider.js:119-126]()

---

# Page: Model Families and Categories

# Model Families and Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- electron/lib/modelCatalog.js
- models_dump.json
- packages/studio/src/models.js
- scripts/test_minimax_provider.js
- src/lib/localModels.js
- src/lib/models.js

</details>



This page describes the organizational structure of the model registry within Open Generative AI. The system categorizes over 200 models into functional arrays and logical families, using specific metadata flags to drive UI rendering and API payload construction.

## Model Arrays (Functional Categories)

The codebase organizes models into primary exported arrays based on their input/output modality. These arrays are auto-generated from a central `models_dump.json` and are located in `packages/studio/src/models.js`.

| Array Name | Purpose | Example Models |
|:---|:---|:---|
| `t2iModels` | Text-to-Image generation. | `flux-dev`, `nano-banana` |
| `t2vModels` | Text-to-Video generation. | `kling-v1-5`, `wan2.1-t2v` |
| `i2iModels` | Image-to-Image transformation. | `flux-dev-redux`, `hidream-i1-fast` |
| `i2vModels` | Image-to-Video animation. | `kling-v1-i2v`, `luma-ray-i2v` |
| `audioModels` | Text-to-Audio and Audio generation. | `f5-tts`, `stable-audio` |
| `recastModels` | Body/Character swap and specialized editing. | `recast-v1` |
| `lipsyncModels` | Syncing lip movement to audio. | `wav2lip`, `liveportrait` |

### Data Flow: From Registry to UI
The following diagram illustrates how these arrays bridge the gap between raw model definitions and the Studio UI components.

**Model Registry Data Flow**
```mermaid
graph TD
    subgraph "Code Entity Space (packages/studio/src/models.js)"
        T2I["t2iModels Array"]
        T2V["t2vModels Array"]
        I2I["i2iModels Array"]
        I2V["i2vModels Array"]
        AM["audioModels Array"]
    end

    subgraph "UI Component Space"
        IS["ImageStudio.jsx"]
        VS["VideoStudio.jsx"]
        AS["AudioStudio.jsx"]
    end

    T2I -->|Populates Model Select| IS
    I2I -->|Populates Edit Tab| IS
    T2V -->|Populates Text Tab| VS
    I2V -->|Populates Image Tab| VS
    AM -->|Populates Audio List| AS
```
**Sources:** [packages/studio/src/models.js:1-210](), [src/lib/models.js:1-5]()

---

## Model Families

Models are logically grouped into "families" based on their underlying architecture or provider. This grouping often determines which specific parameters (like LoRA support or aspect ratios) are available.

### 1. Flux Family
The `flux` family (e.g., `flux-dev`, `flux-schnell`) represents high-quality image generation models. 
- **Key Feature:** Support for LoRAs via the `model_id` input array [packages/studio/src/models.js:97-129]().
- **Resolution Handling:** Uses explicit `width` and `height` inputs with `step: 64` constraints [packages/studio/src/models.js:52-70]().

### 2. Nano Family
The `nano` family (e.g., `nano-banana`) consists of optimized, fast models.
- **Key Feature:** Simplified aspect ratio selection using an `enum` [packages/studio/src/models.js:17-35]().
- **Integration:** Used heavily in the Cinema Studio for rapid prototyping via the `nano-banana-pro` endpoint.

### 3. Wan and Hunyuan Families
These families focus on state-of-the-art video generation.
- **Wan:** Includes `wan2.1-t2v` and `wan2.1-i2v`. In the desktop app, these can be served via a local `wan2gp` provider [src/lib/localModels.js:118-141]().
- **Hunyuan:** High-fidelity video models like `hunyuan-video` [src/lib/localModels.js:143-153]().

### 4. MiniMax and Kontext
- **MiniMax:** Integrated via the `minimax-image-01` endpoint, categorized under the `minimax` family [scripts/test_minimax_provider.js:43-67]().
- **Kontext:** Models like `flux-kontext-dev-t2i` emphasize prompt adherence and specific aspect ratios [packages/studio/src/models.js:172-201]().

---

## Key Per-Model Flags and Metadata

Each model object contains an `inputs` schema that dictates how the `MuapiClient` should build the request and how the Studio should render input fields.

### Logic Flags
While most configuration is within the `inputs` object, the presence of specific keys triggers different UI behaviors:

*   **`hasPrompt`**: Inferred by the presence of a `prompt` key in `inputs`. If present, a text area is rendered [packages/studio/src/models.js:8-16]().
*   **`imageField` / `videoField`**: These are used by the API client to map uploaded files to the correct key in the JSON payload (e.g., mapping an uploaded image to `input_image_url`).
*   **`maxImages`**: Defined by the `maxValue` of the `num_images` input [packages/studio/src/models.js:72-81]().
*   **`provider`**: Identifies the backend engine (e.g., `blackforest`, `google`, `minimax`, or local providers like `sdcpp` and `wan2gp`) [packages/studio/src/models.js:37-38](), [src/lib/localModels.js:13-14]().

### Input Schema Implementation
Every input follows a standardized structure:
- **`type`**: `string`, `int`, `number`, `array`, or `object`.
- **`enum`**: Provides a fixed list of options (e.g., aspect ratios) [packages/studio/src/models.js:18-29]().
- **`minValue` / `maxValue` / `step`**: Defines constraints for numeric sliders (e.g., `width`, `height`, `num_images`) [packages/studio/src/models.js:58-60]().
- **`default`**: The initial value used if the user doesn't provide one [packages/studio/src/models.js:34]().

**Entity Mapping: Schema to UI**
```mermaid
graph LR
    subgraph "Model Input Schema (packages/studio/src/models.js)"
        Type["type: 'int'"]
        Min["minValue: 128"]
        Max["maxValue: 2048"]
        Step["step: 64"]
    end

    subgraph "Code Implementation (Studio UI Components)"
        GenericInput["GenericInput.jsx / Slider.jsx"]
    end

    Type -->|Determines Component| GenericInput
    Min -->|Sets HTML min| GenericInput
    Max -->|Sets HTML max| GenericInput
    Step -->|Sets HTML step| GenericInput
```
**Sources:** [packages/studio/src/models.js:52-62](), [models_dump.json:52-60]()

---

## Local Model Catalog

For the Desktop (Electron) application, a separate catalog exists for models that run locally via `sd.cpp` or a user-hosted `wan2gp` server.

- **`sdcpp` Provider:** Supports models like `z-image-turbo`, `dreamshaper-8`, and `stable-diffusion-xl-base`. These often require auxiliary files like the `Qwen3-4B` text encoder [electron/lib/modelCatalog.js:5-43]().
- **`wan2gp` Provider:** Acts as a bridge to remote Gradio servers for heavy models like `wan2.2` or `hunyuan-video` [src/lib/localModels.js:92-165]().

**Sources:** [src/lib/localModels.js:6-166](), [electron/lib/modelCatalog.js:22-129]()

---

# Page: Model Input Schema and Utility Functions

# Model Input Schema and Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- models_dump.json
- packages/studio/src/models.js
- packages/studio/src/persistKey.js
- packages/studio/src/utils/formatError.js
- scripts/test_minimax_provider.js
- src/lib/models.js

</details>



This page documents the standardized data structures and helper functions that govern how generative AI models are configured and queried within the Open Generative AI ecosystem. By centralizing model definitions and providing consistent utility functions, the studio modules can dynamically render UI controls based on a model's specific capabilities.

## Standardized Input Schema

Every model in the registry (e.g., `t2iModels`, `t2vModels`) contains an `inputs` object. This schema defines the parameters required by the Muapi.ai backend and dictates how the frontend Studio components render input fields. The registry is defined in `packages/studio/src/models.js` [packages/studio/src/models.js:2-7]() and re-exported for the standalone app [src/lib/models.js:5-5]().

### Schema Properties

The system uses a set of common keys to describe each input parameter, often mirroring JSON Schema conventions to facilitate automatic UI generation:

| Key | Type | Description |
|:---|:---|:---|
| `type` | `string` | The data type (e.g., `string`, `int`, `number`, `array`). |
| `title` | `string` | The human-readable label used in the UI. |
| `description`| `string` | Tooltip or help text describing the parameter's effect. |
| `default` | `any` | The initial value assigned if the user does not provide one. |
| `enum` | `Array` | A list of allowed values (used for dropdowns like Aspect Ratio). |
| `minValue` | `number` | The lower bound for numeric/integer inputs. |
| `maxValue` | `number` | The upper bound for numeric/integer inputs. |
| `step` | `number` | The increment value for sliders and number pickers. |
| `isEdit` | `boolean` | Indicates if the field is exposed for user modification in specific contexts. |

### Example: Integer Input (Width/Height)
Models like `flux-dev` define dimensions with strict constraints (e.g., divisible by 64) to ensure compatibility with the underlying neural network:
[packages/studio/src/models.js:54-63]()

### Example: Enum Input (Aspect Ratio)
Models like `nano-banana` use predefined strings to handle layout constraints, allowing the UI to render fixed-option selectors:
[packages/studio/src/models.js:17-35]()

### Example: Complex Array Input (LoRA)
The `flux-dev-lora` model uses an `array` type with an `items` property defining nested object properties for Civitai model IDs and weights, including specific `minValue` and `maxValue` for the weight parameter:
[packages/studio/src/models.js:101-133]()

**Sources:**
- [packages/studio/src/models.js:1-210]()
- [src/lib/models.js:1-6]()
- [models_dump.json:1-200]()

---

## Utility Functions

The codebase provides a suite of utility functions to query the model registry and extract specific capabilities. These utilities ensure that the Studio UI (like the `VideoStudio` or `ImageStudio`) only shows options supported by the currently selected model.

### Data Flow: Model Selection to UI Rendering

The following diagram illustrates how utility functions bridge the gap between the raw model registry and the rendered UI components.

**Model Metadata Resolution**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "UserSelectsModel"["User selects 'Flux Dev'"]
    end

    subgraph "Code Entity Space"
        "Registry"["t2iModels Array in models.js"]
        "GetModel"["getModelById(id)"]
        "UI_Logic"["Studio Component State Hooks"]
        "Render"["Render Input Components"]

        "Registry" --> "GetModel"
        "GetModel" --> "UI_Logic"
        "UI_Logic" --> "Render"
    end

    "UserSelectsModel" -.-> "GetModel"
```

### Key Functions

While the raw data resides in `models.js`, the following conceptual utilities are used across the studio to filter and format data:

| Function | Purpose | Implementation Detail |
|:---|:---|:---|
| `getModelById` | Retrieves a full model object from the registry using its unique ID. | Iterates through `t2iModels`, `t2vModels`, etc. |
| `getAspectRatiosForModel` | Extracts the `enum` array from the `aspect_ratio` input field. | Checks `model.inputs.aspect_ratio.enum`. |
| `getDurationsForModel` | Retrieves valid video durations (seconds) for video models. | Accesses `model.inputs.duration.enum`. |
| `getResolutionsForVideoModel` | Retrieves valid output resolutions for video generation. | Accesses `model.inputs.resolution.enum`. |
| `formatErrorMessage` | Standardizes API error responses into user-friendly strings. | Handles 402 (Credits), 401/403 (Auth), and 429 (Rate Limit) [packages/studio/src/utils/formatError.js:4-43](). |
| `scopedPersistKey` | Scopes localStorage keys to the current API key to prevent data leakage between accounts. | Uses a stable hash of the API key [packages/studio/src/persistKey.js:6-15](). |

### Logic Association

The Studio components utilize these utilities to populate dropdown menus. For instance, when a user switches from `Nano Banana` to `Flux Kontext`, the `getAspectRatiosForModel` logic is triggered to refresh the available aspect ratio buttons in the sidebar based on the `enum` values in the registry [packages/studio/src/models.js:184-201]().

**Logic Association**
```mermaid
graph LR
    subgraph "Registry Entities"
        "t2iModels"["t2iModels (models.js)"]
        "t2vModels"["t2vModels (models.js)"]
    end

    subgraph "Utility Logic"
        "GMBID"["getModelById"]
        "GARFM"["getAspectRatiosForModel"]
        "FERM"["formatErrorMessage (formatError.js)"]
    end

    subgraph "Studio Components"
        "IS"["ImageStudio.js"]
        "VS"["VideoStudio.js"]
    end

    "t2iModels" --> "GMBID"
    "t2vModels" --> "GMBID"
    "GMBID" --> "GARFM"
    "GARFM" --> "IS"
    "IS" --> "FERM"
    "VS" --> "FERM"
```

**Sources:**
- [packages/studio/src/models.js:1-210]()
- [packages/studio/src/utils/formatError.js:1-43]()
- [packages/studio/src/persistKey.js:1-33]()
- [scripts/test_minimax_provider.js:23-87]() (Demonstrates validation logic for model schema)

---

# Page: API Client and Data Flow

# API Client and Data Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- components/StandaloneShell.js
- packages/studio/src/muapi.js
- src/components/VideoStudio.js
- src/lib/muapi.js
- src/lib/pendingJobs.js

</details>



This page provides a high-level overview of the communication layer between the frontend studios and the Muapi.ai backend. The system utilizes an asynchronous "Submit-then-Poll" pattern to handle long-running generative tasks while maintaining state across page reloads via a local persistence layer.

## MuapiClient and Request Lifecycle

Communication is centralized in the `MuapiClient` class (or the shared `muapi.js` functions in the studio package). The lifecycle of a generation request follows a strict two-step process to accommodate the time-intensive nature of AI model inference.

1.  **Submission**: The client sends a `POST` request to a specific model endpoint (e.g., `/api/v1/flux-pro`) containing the user's parameters.
2.  **Request ID Extraction**: The backend returns a `request_id`.
3.  **Polling**: The client enters a loop, querying the `/api/v1/predictions/{requestId}/result` endpoint until a terminal state (`succeeded` or `failed`) is reached.

### Communication Flow Diagram

The following diagram illustrates the interaction between the React Studio components, the `MuapiClient`, and the remote API.

**System Data Flow: Component to API**
```mermaid
sequenceDiagram
    participant UI as "Studio Component [e.g. VideoStudio.js]"
    participant Client as "MuapiClient [src/lib/muapi.js]"
    participant Storage as "pendingJobs.js"
    participant API as "Muapi.ai Backend"

    UI->>Client: "generateVideo(params)"
    Client->>API: "POST /api/v1/{endpoint}"
    API-->>Client: "200 OK (request_id)"
    Client->>UI: "onRequestId(id)"
    UI->>Storage: "savePendingJob(job)"
    
    loop Polling
        Client->>API: "GET /api/v1/predictions/{id}/result"
        API-->>Client: "200 OK (status: processing)"
    end

    API-->>Client: "200 OK (status: succeeded, outputs: [...])"
    Client->>UI: "Return normalized result"
    UI->>Storage: "removePendingJob(id)"
```
Sources: [src/lib/muapi.js:171-200](), [packages/studio/src/muapi.js:42-61](), [src/lib/pendingJobs.js:3-20]()

## Generation Methods

The client provides specialized methods for different generative modalities. These methods are responsible for mapping high-level studio parameters into the specific JSON payloads expected by the Muapi.ai inference engines.

| Method | Purpose | Key Parameters |
| :--- | :--- | :--- |
| `generateImage` | Text-to-Image / Image-to-Image | `prompt`, `aspect_ratio`, `image_url` |
| `generateVideo` | Text-to-Video | `prompt`, `duration`, `resolution` |
| `generateI2V` | Image-to-Video | `image_url`, `prompt`, `mode` |
| `processLipSync` | Audio-driven Lip Sync | `audio_url`, `image_url` / `video_url` |
| `uploadFile` | Asset Ingestion | `File` object (Multipart/form-data) |

For detailed documentation on payload construction and output normalization for each method, see **[MuapiClient — Generation Methods](#4.1)**.

Sources: [src/lib/muapi.js:27-114](), [packages/studio/src/muapi.js:63-120]()

## Polling and State Persistence

Because AI generations can take anywhere from seconds to minutes, the frontend must handle potential interruptions like page refreshes or browser crashes. 

*   **Polling Logic**: The `pollForResult` function implements fixed-interval retries (default 2000ms), checking for terminal statuses such as `completed`, `succeeded`, or `success`.
*   **Pending Jobs**: Before polling begins, the `requestId` is saved to `localStorage` via `savePendingJob`. 
*   **Session Resumption**: Upon initialization, each studio (e.g., `VideoStudio`) calls `getPendingJobs(studioType)` to identify any tasks that were in progress. It then re-attaches polling logic to these IDs, allowing the user to see their results even if they navigated away.

For details on the polling lifecycle and the persistence implementation, see **[Polling, Pending Jobs, and Session Resumption](#4.2)**.

**Code Entity Mapping: Persistence Layer**
```mermaid
graph TD
    subgraph "Browser Storage Space"
        LS[("localStorage: muapi_pending_jobs")]
    end

    subgraph "Code Entity Space"
        SPJ["savePendingJob() [src/lib/pendingJobs.js]"]
        RPJ["removePendingJob() [src/lib/pendingJobs.js]"]
        GPJ["getPendingJobs() [src/lib/pendingJobs.js]"]
    end

    SPJ -->| "JSON.stringify" | LS
    GPJ -->| "JSON.parse" | LS
    RPJ -->| "filter & save" | LS
```
Sources: [src/lib/pendingJobs.js:1-33](), [src/lib/muapi.js:123-169](), [src/components/VideoStudio.js:6-6]()

## Next.js API Proxy Layer

To bypass CORS restrictions and secure API keys, the frontend communicates with the backend through a proxy layer. 

*   **Base URL Resolution**: In the browser, `BASE_URL` is set to `/api` to target the local Next.js routes, while Electron or SSR environments call `https://api.muapi.ai` directly.
*   **Middleware**: Next.js middleware handles routing requests from `/api/v1/*` to the upstream Muapi servers.

For details on the proxy architecture and specialized upload routes, see **[Next.js API Proxy Layer](#4.3)**.

Sources: [packages/studio/src/muapi.js:6-9](), [components/StandaloneShell.js:12-12]()

---

# Page: MuapiClient — Generation Methods

# MuapiClient — Generation Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- components/StandaloneShell.js
- packages/studio/src/muapi.js
- src/components/VideoStudio.js
- src/lib/muapi.js
- src/lib/pendingJobs.js

</details>



The `MuapiClient` class and its associated functional exports in the studio package serve as the primary interface between the frontend studios and the Muapi.ai backend. These methods handle the conversion of UI state into API-compliant payloads, manage file uploads, and implement the asynchronous polling logic required for generative tasks.

### Core Architecture and Implementation

The generation logic is implemented in two primary locations: `src/lib/muapi.js` [src/lib/muapi.js:3-7]() for the main application and `packages/studio/src/muapi.js` [packages/studio/src/muapi.js:1-61]() for the shared studio components. Both follow a two-step "Submit-then-Poll" pattern.

#### Generation Lifecycle
1.  **Payload Construction**: The client maps generic parameters (e.g., `aspect_ratio`, `prompt`) to model-specific fields based on model metadata [packages/studio/src/muapi.js:64-78]().
2.  **Task Submission**: A `POST` request is sent to the model's endpoint via `submitAndPoll` [packages/studio/src/muapi.js:42-48]().
3.  **Request ID Extraction**: The client retrieves a `request_id` (or `id`) from the initial response [packages/studio/src/muapi.js:54-55]().
4.  **Persistence Hook**: The `onRequestId` callback is triggered, allowing the UI to save the job to `localStorage` via `savePendingJob` [packages/studio/src/muapi.js:57](), [src/lib/pendingJobs.js:3-11]().
5.  **Polling**: The client enters a loop, querying the predictions result endpoint until a terminal state is reached [packages/studio/src/muapi.js:17-40]().
6.  **Normalization**: The final output URL is extracted from varying response structures (`outputs[0]`, `url`, or `output.url`) [packages/studio/src/muapi.js:59-60]().

#### Data Flow: UI to API
The following diagram illustrates how UI interactions translate into code entities and network requests.

**UI to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language & UI Space"
        UserPrompt["User Prompt Input"]
        ModelSelect["Model Dropdown"]
        RatioSelect["Aspect Ratio Picker"]
    end

    subgraph "Code Entity Space (MuapiClient)"
        Params["params Object"]
        GetModel["getModelById()"]
        Submit["submitAndPoll()"]
        Poll["pollForResult()"]
    end

    subgraph "API Space (muapi.ai)"
        Endpoint["/api/v1/{endpoint}"]
        Predict["/api/v1/predictions/{id}/result"]
    end

    UserPrompt --> Params
    ModelSelect --> GetModel
    RatioSelect --> Params
    GetModel --> Submit
    Params --> Submit
    Submit --> Endpoint
    Endpoint -- "returns request_id" --> Poll
    Poll --> Predict
```
Sources: [packages/studio/src/muapi.js:42-61](), [packages/studio/src/muapi.js:63-80](), [src/lib/pendingJobs.js:3-11]()

---

### Generation Methods

#### 1. generateImage (T2I & I2I)
Handles text-to-image and image-to-image workflows. If an `image_url` is provided, it automatically includes a `strength` parameter (defaulting to 0.6) to treat the request as Image-to-Image [packages/studio/src/muapi.js:70-72]().

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `model` | string | The model ID (e.g., 'flux-1-schnell') |
| `prompt` | string | The text description |
| `image_url` | string | (Optional) Base image for I2I |
| `aspect_ratio`| string | e.g., "1:1", "16:9" |
| `quality` | string | Used by models like `seedream` |

Sources: [packages/studio/src/muapi.js:63-80](), [src/lib/muapi.js:27-114]()

#### 2. generateVideo & generateI2V
These methods support longer polling timeouts (up to 900 attempts / 30 minutes) compared to image generation [packages/studio/src/muapi.js:119](). They handle specific video parameters like `duration`, `mode`, and multi-asset lists [packages/studio/src/muapi.js:112-118]().

**Dynamic Field Mapping**
For Image-to-Video (I2V), the client checks the model definition's `imageField`. If the model expects `images_list`, the client wraps the URL in an array; otherwise, it uses the specified field name or defaults to `image_url` [packages/studio/src/muapi.js:127-138](). It also handles `lastImageField` for models supporting end-frame conditioning [packages/studio/src/muapi.js:139-149]().

Sources: [packages/studio/src/muapi.js:105-120](), [packages/studio/src/muapi.js:122-159]()

#### 3. processLipSync & processRecast
Coordinates synchronization or character swapping. `processLipSync` accepts `audio_url` alongside image or video inputs [packages/studio/src/muapi.js:176-179](). `processRecast` handles `swap_url` and `target_url` for body/character replacement [packages/studio/src/muapi.js:207-212]().

Sources: [packages/studio/src/muapi.js:170-184](), [packages/studio/src/muapi.js:201-215]()

---

### Specialized Methods

*   **runClipping**: Invokes AI highlight extraction, typically mapping to `clipping-v1` [packages/studio/src/muapi.js:186-192]().
*   **generateAudio**: Supports text-to-audio and audio-to-audio workflows [packages/studio/src/muapi.js:194-199]().
*   **runMotionGraphics**: Specifically for the Vibe Motion studio, utilizing the `vibe-motion-v1` endpoint [packages/studio/src/muapi.js:217-223]().
*   **generateMarketingStudioAd**: Handles complex payloads for ad generation including `product_image`, `brand_name`, and `industry` [packages/studio/src/muapi.js:225-235]().

---

### File Upload and Normalization

The `uploadFile` method uses a raw `XMLHttpRequest` to provide progress tracking to the UI via the `onProgress` callback [packages/studio/src/muapi.js:246-261]().

**Upload and Normalization Flow**
```mermaid
sequenceDiagram
    participant UI as UploadPicker.js
    participant Client as MuapiClient.uploadFile
    participant API as /api/v1/upload_file
    participant Normalizer as Output Normalization

    UI->>Client: File Object
    Client->>API: POST FormData (x-api-key)
    API-->>Client: JSON { data: { url: "..." } }
    Client->>Normalizer: Extract URL from response
    Normalizer-->>UI: Return Clean URL String
```

#### Output Normalization Logic
Because different underlying model providers return URLs in different JSON paths, the client applies a normalization strategy to find the result:
1. Check `result.outputs[0]` [packages/studio/src/muapi.js:59]()
2. Check `result.url` [packages/studio/src/muapi.js:59]()
3. Check `result.output.url` [packages/studio/src/muapi.js:59]()

Sources: [packages/studio/src/muapi.js:237-268](), [packages/studio/src/muapi.js:42-61]()

---

### Polling Mechanism (`pollForResult`)

The polling function is a robust loop that handles transient network errors and distinguishes between "Processing" and "Terminal" states.

*   **Terminal Success States**: `completed`, `succeeded`, `success` [packages/studio/src/muapi.js:33]().
*   **Terminal Error States**: `failed`, `error` [packages/studio/src/muapi.js:34]().
*   **Retry Logic**: If the API returns a 500+ status code, the client continues polling, assuming a temporary server-side issue [packages/studio/src/muapi.js:27]().
*   **Interval**: Defaulted to 2000ms between attempts [packages/studio/src/muapi.js:17]().

Sources: [packages/studio/src/muapi.js:17-40](), [src/lib/muapi.js:123-169]()

---

# Page: Polling, Pending Jobs, and Session Resumption

# Polling, Pending Jobs, and Session Resumption

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- components/StandaloneShell.js
- packages/studio/src/muapi.js
- src/components/VideoStudio.js
- src/lib/muapi.js
- src/lib/pendingJobs.js

</details>



This page details the asynchronous execution model of the Open Generative AI studios. Because generative AI tasks (Image, Video, Lip Sync) often take between 10 seconds and 3 minutes to complete, the system utilizes a non-blocking submission pattern paired with a robust polling mechanism and local persistence to ensure users do not lose progress if they navigate away or refresh the page.

## The Asynchronous Polling Lifecycle

The `MuapiClient` (and the functional `muapi.js` in `packages/studio`) implements a two-step "Submit-then-Poll" pattern for all generation methods. This prevents the frontend from hanging on a single long-lived HTTP request which might be terminated by browser timeouts or proxy limits.

### 1. Task Submission
When a user initiates a generation (e.g., via `generateImage`), the client first sends a `POST` request to the model's specific endpoint [packages/studio/src/muapi.js:43-48](). The API responds with a `request_id` (or `id`), which serves as the unique handle for that specific generation job [packages/studio/src/muapi.js:55]().

### 2. Polling for Results
Once the `request_id` is obtained, the client enters the `pollForResult` loop [packages/studio/src/muapi.js:58]().

- **Endpoint**: `GET /api/v1/predictions/${requestId}/result` [packages/studio/src/muapi.js:18]().
- **Interval**: Defaults to 2000ms [packages/studio/src/muapi.js:17]().
- **Max Attempts**: Defaults to 60 for images [packages/studio/src/muapi.js:79]() and up to 900 for video [packages/studio/src/muapi.js:119]().
- **Terminal States**: The loop terminates when the `status` field in the response becomes `completed`, `succeeded`, or `success` [packages/studio/src/muapi.js:33]().
- **Error States**: If the status is `failed` or `error`, the client throws an exception with the API's error message [packages/studio/src/muapi.js:34]().

### Data Flow: Submission to Completion

The following diagram illustrates the interaction between the `MuapiClient` (or the `submitAndPoll` utility), the backend API, and the polling state machine.

**Generation Lifecycle Flow**
```mermaid
sequenceDiagram
    participant S as "Studio Component (e.g. VideoStudio.js)"
    participant C as "Muapi Utility (muapi.js)"
    participant A as "Muapi API (api.muapi.ai)"
    
    S->>C: generateVideo(apiKey, params)
    C->>A: POST /api/v1/{endpoint}
    A-->>C: 200 OK { request_id: "job_123" }
    C->>S: onRequestId("job_123")
    Note over S: savePendingJob() called here
    
    loop pollForResult
        C->>A: GET /api/v1/predictions/job_123/result
        A-->>C: { status: "processing" }
        Note over C: Wait 2000ms
        C->>A: GET /api/v1/predictions/job_123/result
        A-->>C: { status: "succeeded", outputs: ["url..."] }
    end
    
    C-->>S: { url: "...", ...result }
    Note over S: removePendingJob("job_123")
```
**Sources:** [packages/studio/src/muapi.js:17-40](), [packages/studio/src/muapi.js:42-61](), [src/components/VideoStudio.js:6]()

---

## Pending Jobs Persistence

To handle page reloads or accidental navigation, the application maintains a "Pending Jobs" registry in `localStorage` under the key `muapi_pending_jobs` [src/lib/pendingJobs.js:1]().

### Key Functions
The `pendingJobs.js` module provides a clean interface for managing these background tasks:

| Function | Purpose |
| :--- | :--- |
| `savePendingJob(job)` | Adds or updates a job object in the store. It filters out existing jobs with the same `requestId` to prevent duplicates [src/lib/pendingJobs.js:3-11](). |
| `removePendingJob(requestId)` | Deletes a job from the store once it has finished or failed [src/lib/pendingJobs.js:13-20](). |
| `getPendingJobs(studioType)` | Retrieves jobs filtered by the studio that created them (e.g., 'image', 'video') [src/lib/pendingJobs.js:22-25](). |

### The Job Object Schema
A typical job object stored in `localStorage` contains:
- `requestId`: The ID returned by the API.
- `studioType`: Used to filter jobs when a specific Studio module loads.
- `params`: The original generation parameters (prompt, model, etc.) to allow the UI to reconstruct the state.

**Sources:** [src/lib/pendingJobs.js:1-34]()

---

## Session Resumption Logic

Every Studio module (Image, Video, Lip Sync) implements a resumption check during its initialization phase.

### Resumption Workflow
1. **Mount**: The Studio component mounts and calls `getPendingJobs(type)` [src/lib/pendingJobs.js:22]().
2. **Re-attach**: For every pending job found, the UI displays a loading/processing state for that item.
3. **Resume Polling**: The component calls `muapi.pollForResult(requestId, key)` directly (or via the `MuapiClient` instance).
4. **Cleanup**: When the resumed poll completes, the UI updates with the result, and `removePendingJob(requestId)` is called to clear the `localStorage` entry [src/lib/pendingJobs.js:13]().

### Logic Mapping: Code to Persistence

The following diagram bridges the high-level concept of "Session Resumption" to the specific code entities that manage the state.

**Session Resumption Architecture**
```mermaid
graph TD
    subgraph "Browser Storage"
        LS[("localStorage: 'muapi_pending_jobs'")]
    end

    subgraph "Logic Layer (src/lib/pendingJobs.js)"
        SPJ["savePendingJob(job)"]
        RPJ["removePendingJob(requestId)"]
        GPJ["getPendingJobs(studioType)"]
    end

    subgraph "API Client Logic (packages/studio/src/muapi.js)"
        PFR["pollForResult(requestId, key)"]
        SAP["submitAndPoll(endpoint, payload, key)"]
    end

    subgraph "Studio Components (e.g. VideoStudio.js)"
        SC["VideoStudio Function"]
    end

    SC -- "1. On Init calls" --> GPJ
    GPJ -- "Reads" --> LS
    SC -- "2. If jobs exist, calls" --> PFR
    PFR -- "3. On Success/Fail, calls" --> RPJ
    RPJ -- "Updates" --> LS
    SAP -- "4. onRequestId callback calls" --> SPJ
    SPJ -- "Writes" --> LS
```

**Sources:** [src/lib/pendingJobs.js:3-25](), [packages/studio/src/muapi.js:17-40](), [packages/studio/src/muapi.js:57-58](), [src/components/VideoStudio.js:6]()

---

# Page: Next.js API Proxy Layer

# Next.js API Proxy Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/agents/[[...path]]/route.js](app/api/agents/[[...path]]/route.js)
- [app/api/api/v1/[[...path]]/route.js](app/api/api/v1/[[...path]]/route.js)
- [app/api/app/[[...path]]/route.js](app/api/app/[[...path]]/route.js)
- app/api/upload-binary/route.js
- [app/api/v1/creative-agent/[[...path]]/route.js](app/api/v1/creative-agent/[[...path]]/route.js)
- app/api/v1/get_upload_url/route.js
- app/api/v1/upload-binary/route.js
- [app/api/workflow/[[...path]]/route.js](app/api/workflow/[[...path]]/route.js)
- app/assistant/page.js
- middleware.js
- src/lib/uploadProxyTarget.js

</details>



The Next.js API Proxy Layer serves as a secure intermediary between the client-side application and the Muapi.ai backend services. It facilitates Cross-Origin Resource Sharing (CORS) bypass, enforces security headers, manages authentication token injection, and provides specialized handling for binary file uploads to S3.

## Middleware and Security

The `middleware.js` file acts as the primary traffic controller for the API layer. It intercepts requests to `/api/v1/*`, `/api/workflow/*`, and `/api/app/*` to apply global security policies and perform URL rewrites [middleware.js:26-30]().

### Security Headers
Every response processed by the middleware is augmented with a suite of security headers to mitigate common web vulnerabilities:
*   **X-Content-Type-Options**: Set to `nosniff` to prevent MIME type sniffing [middleware.js:5]().
*   **X-Frame-Options**: Set to `DENY` to prevent clickjacking [middleware.js:7]().
*   **X-XSS-Protection**: Set to `1; mode=block` for legacy browser protection [middleware.js:9]().
*   **Content-Security-Policy**: Restricts script execution and defines allowed connect sources, including `*.muapi.ai` for media and asset fetching [middleware.js:16-19]().

### Request Rewriting
For general `/api/v1/*` requests that do not require specialized route handling, the middleware performs a transparent rewrite to `https://api.muapi.ai` [middleware.js:37-41]().

**Sources:** [middleware.js:1-55]()

## Proxy Route Architecture

The codebase utilizes Next.js dynamic route segments (`[[...path]]`) to proxy entire sub-trees of the Muapi API. Each proxy handler follows a consistent pattern: extracting the API key, cleaning sensitive browser headers, and forwarding the request to the upstream target.

### API Mapping Table

| Local Path | Upstream Target (api.muapi.ai) | Purpose |
| :--- | :--- | :--- |
| `/api/app/*` | `/app/*` | Application state and user metadata [app/api/app/[[...path]]/route.js:38]() |
| `/api/workflow/*` | `/workflow/*` | Visual workflow definitions and executions [app/api/workflow/[[...path]]/route.js:26]() |
| `/api/agents/*` | `/agents/*` | Agent templates and configuration [app/api/agents/[[...path]]/route.js:25-26]() |
| `/api/v1/creative-agent/*` | `/api/v1/creative-agent/*` | Specialized agentic generation logic [app/api/v1/creative-agent/[[...path]]/route.js:32]() |

### Data Flow: Standard Proxy Request

Title: Standard API Proxy Sequence
```mermaid
sequenceDiagram
    participant C as Client (Browser)
    participant P as Next.js Proxy Route
    participant M as api.muapi.ai

    C->>P: GET /api/app/user_info (Auth: Bearer XYZ)
    Note over P: getApiKey() extracts XYZ
    Note over P: cleanHeaders() removes Host/Cookie
    P->>M: GET /app/user_info (x-api-key: XYZ)
    M-->>P: JSON Response
    P-->>C: JSON Response
```

**Sources:** [app/api/app/[[...path]]/route.js:5-22](), [app/api/workflow/[[...path]]/route.js:5-18](), [app/api/agents/[[...path]]/route.js:5-27]()

## Specialized Upload Pipeline

To handle file uploads securely without exposing S3 pre-signed URLs directly to the client or suffering from CORS restrictions, the system implements a two-stage proxy.

### 1. URL Interception
When the client requests an upload URL via `/api/app/get_file_upload_url`, the proxy intercepts the response from Muapi. It replaces the real S3 destination with a local proxy path `/api/upload-binary` and embeds the original target URL into the `fields` object as `x-proxy-target-url` [app/api/app/[[...path]]/route.js:53-64]().

### 2. Binary Proxying and Validation
The `upload-binary` route handles the actual file transmission. It performs several critical security checks before forwarding the data to S3:
*   **Target Validation**: Uses `validateUploadProxyTarget` to ensure the `x-proxy-target-url` is a legitimate HTTPS S3 endpoint and not an internal network address [app/api/v1/upload-binary/route.js:20](), [src/lib/uploadProxyTarget.js:142-169]().
*   **File Filtering**: The `isBlockedFileType` function checks both the filename extension and the MIME type against a blacklist (e.g., `.html`, `.exe`, `.svg`) to prevent malicious uploads [app/api/v1/upload-binary/route.js:34-48](), [src/lib/uploadProxyTarget.js:105-140]().

Title: Secure Upload Proxy Data Flow
```mermaid
graph TD
    subgraph ClientSpace ["Client Space"]
        UC["UploadPicker.js"]
    end

    subgraph ProxyLayer ["Next.js Proxy Layer"]
        GU["get_upload_url/route.js"]
        UB["upload-binary/route.js"]
        V["uploadProxyTarget.js"]
    end

    subgraph External ["External Services"]
        MA["api.muapi.ai"]
        S3["AWS S3 Bucket"]
    end

    UC -->|1. Request URL| GU
    GU -->|2. Fetch S3 URL| MA
    MA -->|3. Return S3 URL| GU
    GU -->|4. Return /api/upload-binary| UC
    UC -->|5. POST Binary| UB
    UB -->|6. Validate Target/Type| V
    V -->|7. OK| UB
    UB -->|8. Forward Stream| S3
```

**Sources:** [app/api/v1/upload-binary/route.js:4-73](), [app/api/app/[[...path]]/route.js:52-64](), [src/lib/uploadProxyTarget.js:1-170]()

## Header Management and Authentication

The proxy layer enforces a "Bring Your Own Key" (BYOK) model by extracting keys from various client-side headers and normalizing them for the upstream API.

### Key Extraction Logic
The `getApiKey` utility function (implemented across various routes) checks for the key in the following order:
1.  `Authorization` header (stripping the `Bearer ` prefix) [app/api/v1/get_upload_url/route.js:7-9]().
2.  `x-api-key` header [app/api/v1/get_upload_url/route.js:11-12]().

### Header Cleaning
To prevent authentication conflicts and security leaks, `cleanHeaders` removes the following from the upstream request:
*   `host` and `connection`: Let the `fetch` API regenerate these for the target domain [app/api/app/[[...path]]/route.js:17-18]().
*   `cookie`: **CRITICAL**. Browser cookies are stripped to prevent forwarding session data to Muapi.ai, which could cause auth conflicts or CSRF risks [app/api/app/[[...path]]/route.js:19]().
*   `authorization`: Normalized into the `x-api-key` header before forwarding [app/api/v1/creative-agent/[[...path]]/route.js:21-22]().

**Sources:** [app/api/app/[[...path]]/route.js:5-22](), [app/api/v1/get_upload_url/route.js:5-23](), [app/api/v1/creative-agent/[[...path]]/route.js:5-24]()

---

# Page: Frontend Shell and Navigation

# Frontend Shell and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- components/StandaloneShell.js
- packages/studio/src/muapi.js
- src/components/Header.js
- src/main.js

</details>



The Open Generative AI codebase features two distinct frontend shells that serve as the primary containers for the AI Studio modules. While both shells consume the same core logic and studio components, they utilize different routing mechanisms and UI patterns.

## Architecture Overview

The system is designed around a "Bring Your Own Key" (BYOK) model. Users provide a Muapi API key which is stored in `localStorage` as `muapi_key` [packages/studio/src/muapi.js:46](). This key is used to authenticate requests and fetch the user's credit balance.

### Shell Comparison

| Feature | Next.js Shell (`StandaloneShell`) | Vite Shell (`main.js`) |
| :--- | :--- | :--- |
| **Framework** | Next.js (React) | Vanilla JS / Vite |
| **Routing** | State-based Tab Switching | Dynamic Import Router (DOM-based) |
| **Persistence** | `localStorage` (`muapi_key`) | `localStorage` (`muapi_key`) |
| **Balance Display** | Real-time Polling (30s) | On-demand via `SettingsModal` |
| **Entry Point** | `app/studio/page.js` | `src/main.js` |

## System Navigation Flow

The following diagram illustrates how the navigation systems map to the underlying code entities and how they transition between studio modules.

### Navigation and Routing Logic
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User clicks 'Video Studio'"]
        RouteState["Current Active View"]
    end

    subgraph "Code Entity Space"
        subgraph "Next.js Shell"
            SS["StandaloneShell.js"]
            TABS["TABS array"]
            setActiveTab["setActiveTab(id)"]
            
            SS --> TABS
            UserAction -.-> setActiveTab
            setActiveTab --> RouteState
        end

        subgraph "Vite Shell"
            MJS["main.js"]
            NAV["navigate(page)"]
            HEADER["Header.js"]
            MP["mountedPages cache"]
            
            HEADER -- "calls" --> NAV
            NAV -- "import()" --> VS["VideoStudio.js"]
            NAV -- "updates" --> MP
            UserAction -.-> HEADER
        end
    end

    RouteState -- "Renders" --> VS_COMP["VideoStudio Component"]
```
Sources: [components/StandaloneShell.js:15-179](), [src/main.js:12-56](), [src/components/Header.js:52-56]()

## Next.js Web App Shell

The Next.js shell is the primary web interface. It uses the `StandaloneShell` component to manage the application state, including authentication status and the active studio tab.

*   **Authentication Flow**: On mount, the shell checks `localStorage` for a key. If absent, it renders the `ApiKeyModal` [components/StandaloneShell.js:13]().
*   **Balance Management**: It implements balance polling using the `getUserBalance` utility from the `studio` package [components/StandaloneShell.js:6]().
*   **Tab Switching**: Uses an `activeTab` state and a `TABS` configuration array to render modules like `ImageStudio`, `VideoStudio`, `WorkflowStudio`, and `AgentStudio` [components/StandaloneShell.js:15-179]().
*   **Dynamic Loading**: Heavy components like `DesignAgentStudio` are loaded via `next/dynamic` to reduce initial bundle size [components/StandaloneShell.js:8-11]().

For details, see [Next.js Web App Shell](#5.1).

Sources: [components/StandaloneShell.js:1-179]()

## Vite/Vanilla-JS App Shell

The Vite-based shell is used for the standalone SPA and the Electron desktop wrapper. It utilizes a custom vanilla JavaScript router located in `src/main.js`.

*   **State Persistence**: To ensure async generations survive tab switches, the shell maintains a `mountedPages` cache [src/main.js:9](). Instead of destroying DOM nodes on navigation, it toggles `style.display = 'none'` [src/main.js:16-20]().
*   **Dynamic Loading**: It uses native dynamic `import()` statements to code-split studio modules like `VideoStudio`, `CinemaStudio`, and `AgentStudio` [src/main.js:31-54]().
*   **Header Navigation**: The `Header` component creates the navigation menu [src/components/Header.js:31-39]() and triggers the `navigate` function on click [src/components/Header.js:52-56]().
*   **Internationalization**: Integrated with `src/lib/i18n.js` to support English and Chinese locales via `t()` translation keys [src/components/Header.js:2]().

For details, see [Vite/Vanilla-JS App Shell](#5.2).

Sources: [src/main.js:1-80](), [src/components/Header.js:1-98]()

## Authentication and Settings

Both shells share common logic for handling API keys and routing through the `muapi.js` client.

### Key Lifecycle and API Proxying
```mermaid
graph LR
    subgraph "Natural Language Space"
        Input["User enters API Key"]
        Persist["Key saved to localStorage"]
        Proxy["Request routed via /api/v1"]
    end

    subgraph "Code Entity Space"
        Modal["ApiKeyModal / SettingsModal"]
        MUAPI["muapi.js"]
        BASE_URL["BASE_URL = '/api'"]
        FETCH["fetch(url, headers)"]
        
        Input --> Modal
        Modal -- "onSave" --> MUAPI
        MUAPI -- "defines" --> BASE_URL
        BASE_URL --> FETCH
        FETCH -- "x-api-key" --> Proxy
    end
```
Sources: [packages/studio/src/muapi.js:6-8](), [packages/studio/src/muapi.js:44-48](), [src/components/Header.js:77-79]()

### Shared Settings Functionality
*   **CORS Bypass**: The `BASE_URL` logic in `muapi.js` automatically detects if the app is running in a browser to route through the `/api` proxy (bypassing CORS) or calling `https://api.muapi.ai` directly for Electron/SSR [packages/studio/src/muapi.js:6-9]().
*   **Auth Interceptor**: Both shells respond to the `muapi:auth-required` custom event, which is dispatched by the API client when a `401` or `403` status is received [packages/studio/src/muapi.js:11-15]().

Sources: [packages/studio/src/muapi.js:1-61](), [src/components/Header.js:67-90]()

---

# Page: Next.js Web App Shell

# Next.js Web App Shell

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/agents/[agent_id]/AgentChatClient.js](app/agents/[agent_id]/AgentChatClient.js)
- [app/agents/[agent_id]/[conversation_id]/page.js](app/agents/[agent_id]/[conversation_id]/page.js)
- [app/agents/[agent_id]/page.js](app/agents/[agent_id]/page.js)
- app/agents/create/AgentCreateClient.js
- app/agents/create/page.js
- [app/agents/edit/[id]/AgentEditClient.js](app/agents/edit/[id]/AgentEditClient.js)
- [app/agents/edit/[id]/page.js](app/agents/edit/[id]/page.js)
- app/agents/layout.js
- app/globals.css
- [app/studio/[[...slug]]/page.js](app/studio/[[...slug]]/page.js)
- [app/workflow/[id]/[tab]/page.js](app/workflow/[id]/[tab]/page.js)
- [app/workflow/[id]/page.js](app/workflow/[id]/page.js)
- components/ApiKeyModal.js
- components/StandaloneShell.js
- packages/studio/src/index.js
- packages/studio/src/muapi.js

</details>



The Next.js Web App Shell provides the primary web-based entry point for the Open Generative AI platform. It implements a "Bring Your Own Key" (BYOK) architecture, allowing users to interface with the Muapi.ai backend using their own credentials. The shell manages high-level application state, including authentication (API key management), user balance tracking, and tab-based navigation between an extensive suite of generative studios and agent interfaces.

### Core Entry Points

The application is structured as a standard Next.js 14+ app using the App Router.

*   **Root Layout**: The `RootLayout` in `app/layout.js` defines the global HTML structure and metadata.
*   **Studio Page**: The `StudioPage` component serves as the primary container, rendering the `StandaloneShell` which manages the actual application lifecycle [app/studio/[[...slug]]/page.js:7-9]().
*   **Workflow Pages**: Dedicated routes for visual workflow editing also utilize the `StandaloneShell` [app/workflow/[id]/page.js:7-9]().
*   **Agent Pages**: Specialized routes under `/agents/*` host standalone AI agent chat and creation interfaces, using a distinct layout that omits the standard studio chrome [app/agents/layout.js:10-16]().

### StandaloneShell Implementation

The `StandaloneShell` is the central orchestrator for the web application. It handles mounting logic, persistent storage of API keys, global drag-and-drop interactions, and the polling mechanism for user credits.

#### Key State and Lifecycle
The shell utilizes several React state hooks to manage the UI and data flow:
*   `apiKey`: The Muapi.ai key retrieved from `localStorage` [components/StandaloneShell.js:17]().
*   `activeTab`: Tracks the current studio module, supporting a wide range of IDs including `image`, `video`, `clipping`, `vibe-motion`, `lipsync`, `body-swap`, `cinema`, `marketing`, `workflows`, `agents`, `design-agent`, `apps`, and `ai-influencer` [components/StandaloneShell.js:15-179]().
*   `balance`: The user's current Muapi.ai credit balance [components/StandaloneShell.js:19]().
*   `hasMounted`: A safety flag to prevent hydration mismatch errors when accessing `localStorage` [components/StandaloneShell.js:21]().

#### Global Interceptors and Drag-and-Drop
*   **Axios Interceptor**: The shell sets up a global Axios request interceptor that automatically attaches the `x-api-key` header to any relative or internal proxy requests (e.g., `/api/app`, `/api/workflow`, `/api/agents`) [components/StandaloneShell.js:12-14]().
*   **Global Drag-and-Drop**: Implements a global listener for file drag events, enabling a "Drop to Upload" overlay across all studio modules [components/StandaloneShell.js:215-245]().

#### Data Flow: Balance Polling
To keep the UI updated with the user's remaining credits, the shell implements an automated polling loop using the `getUserBalance` utility from the `studio` package [components/StandaloneShell.js:6]().

| Action | Frequency | Implementation |
| :--- | :--- | :--- |
| **Initial Fetch** | On Mount | `useEffect` calls `fetchBalance` if a key exists [components/StandaloneShell.js:32-39](). |
| **Periodic Refresh** | Every 30s | `setInterval` triggers `fetchBalance` while `apiKey` is present [components/StandaloneShell.js:54-58](). |
| **Manual Trigger** | On Key Save | `handleKeySave` updates the key and immediately fetches balance [components/StandaloneShell.js:41-45](). |

**Sources:** [components/StandaloneShell.js:1-245](), [packages/studio/src/index.js:1-18](), [app/studio/[[...slug]]/page.js:1-10]()

### Navigation and Routing Diagram

The following diagram illustrates how the `StandaloneShell` routes user interaction to specific studio components based on the `activeTab` state and URL slugs.

**Studio Routing Logic**
```mermaid
graph TD
    subgraph "Next.js App Shell [app/]"
        ROOT["app/studio/[[...slug]]/page.js"] --> SHELL["StandaloneShell.js"]
        SHELL --> NAV["Sidebar/Header (NAVIGATION_CATEGORIES)"]
        SHELL --> STATE["activeTab State"]
    end

    subgraph "Studio Components [packages/studio/src/components/]"
        STATE -- "image" --> IS["ImageStudio.js"]
        STATE -- "video" --> VS["VideoStudio.js"]
        STATE -- "clipping" --> CL["ClippingStudio.js"]
        STATE -- "lipsync" --> LS["LipSyncStudio.js"]
        STATE -- "workflows" --> WF["WorkflowStudio.js"]
        STATE -- "design-agent" --> DA["DesignAgentStudio.js (Dynamic)"]
    end

    NAV -- "onClick(tab.id)" --> STATE
    IS & VS & CL & LS & WF & DA -- "props" --> API["apiKey"]
```
**Sources:** [components/StandaloneShell.js:6-11](), [components/StandaloneShell.js:181-205](), [packages/studio/src/index.js:3-17]()

### BYOK Onboarding: ApiKeyModal

If no API key is found in `localStorage`, the shell renders the `ApiKeyModal`. This component facilitates the "Bring Your Own Key" workflow.

*   **Validation**: It performs basic trimming and presence checks before passing the key back to the shell via `onSave` [components/ApiKeyModal.js:9-14]().
*   **External Links**: Provides direct links to the Muapi.ai dashboard for users to retrieve or generate their keys [components/ApiKeyModal.js:46-48]().
*   **Persistence**: Once submitted, the `StandaloneShell` saves the key to `localStorage` under the key `muapi_key` [components/StandaloneShell.js:42]().

**Sources:** [components/ApiKeyModal.js:1-85](), [components/StandaloneShell.js:13](), [components/StandaloneShell.js:42-45]()

### Standalone Agent Interfaces

For the `/agents/*` routes, the application bypasses the `StandaloneShell` chrome to provide a focused chat or editing experience.

*   **Agent Layout**: `app/agents/layout.js` provides a full-screen black background container [app/agents/layout.js:10-16]().
*   **Client Components**: Pages like `AgentChatClient` and `AgentEditClient` wrap components from the `ai-agent` package.
*   **Auth Bridge**: These clients use a custom hook `useUser` to bridge the Muapi.ai `userData` (balance, email) to the agent UI [app/agents/edit/[id]/AgentEditClient.js:42-54]().
*   **Axios Sync**: Like the main shell, these clients instantiate an Axios interceptor to ensure the `muapi_key` is included in all agent-related API calls [app/agents/edit/[id]/AgentEditClient.js:13-40]().

### Authentication and Balance Flow Diagram

This diagram maps the authentication lifecycle from the UI components to the underlying storage and API calls.

**Auth & Balance Data Flow**
```mermaid
sequenceDiagram
    participant U as User
    participant S as StandaloneShell.js
    participant M as ApiKeyModal.js
    participant L as localStorage ("muapi_key")
    participant A as getUserBalance (packages/studio/src/muapi.js)

    U->>S: Access /studio
    S->>L: getItem()
    alt Key Missing
        S->>M: Render Modal
        U->>M: Enter API Key
        M->>S: onSave(key)
        S->>L: setItem(key)
    end
    
    Note over S,A: fetchBalance(key)
    S->>A: getUserBalance(apiKey)
    A-->>S: { balance: float, email: string }
    S->>S: setBalance(data.balance)
    
    loop Every 30 Seconds
        S->>A: fetchBalance(apiKey)
    end

    U->>S: Click "Change Key"
    S->>L: removeItem()
    S->>S: setApiKey(null)
```
**Sources:** [components/StandaloneShell.js:32-58](), [packages/studio/src/muapi.js:11-15](), [components/ApiKeyModal.js:9-14]()

### Styling and Global CSS
The shell's visual identity is defined in `app/globals.css`, which sets up:
*   **Tailwind Directives**: Base, components, and utilities [app/globals.css:1-3]().
*   **Design Tokens**: CSS variables for colors (e.g., `--color-primary: #22d3ee`), background panels, and glass effects [app/globals.css:16-25]().
*   **Glassmorphism**: The `.glass-panel` class provides a consistent blurred background for overlays [app/globals.css:27-31]().
*   **Custom Scrollbars**: Minimalist scrollbar styling for the studio panels [app/globals.css:33-54]().

**Sources:** [app/globals.css:1-61]()

---

# Page: Vite/Vanilla-JS App Shell

# Vite/Vanilla-JS App Shell

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- electron/lib/wan2gpModelAvailability.js
- electron/lib/wan2gpProvider.js
- index.html
- packages/studio/src/components/McpCliStudio.jsx
- project_knowledge.md
- src/components/AgentStudio.js
- src/components/AuthModal.js
- src/components/Header.js
- src/components/LipSyncStudio.js
- src/components/McpCliStudio.js
- src/components/SettingsModal.js
- src/components/Sidebar.js
- src/components/WorkflowStudio.js
- src/lib/i18n.js
- src/main.js
- src/style.css
- src/styles/variables.css
- tailwind.config.js
- tests/wan2gpModelAvailability.test.js

</details>



The Vite/Vanilla-JS App Shell provides a lightweight, Single Page Application (SPA) architecture for the Open Generative AI studio. Unlike the Next.js implementation, this shell relies on pure DOM manipulation and dynamic imports to manage state and navigation, making it highly suitable for the Electron desktop wrapper.

## Architecture Overview

The application is bootstrapped from `index.html` [index.html:1-16](), which serves as the entry point. It contains a single root element `<div id="app"></div>` [index.html:12-12]() where the entire UI is dynamically injected by `src/main.js` [src/main.js:58-65]().

### Core Components and Data Flow

The shell uses a centralized router within `main.js` to handle navigation between the different AI studios. To preserve generation states, the shell maintains a `mountedPages` cache [src/main.js:9-9](), hiding inactive pages rather than destroying them [src/main.js:12-20]().

#### System Navigation Map
This diagram maps logical navigation concepts to the specific JavaScript entities and events that handle them.

```mermaid
graph TD
    subgraph "Navigation_Logic"
        [User_Click] -- "calls navigate(page)" --> Router["main.js: navigate()"]
        [CustomEvent_navigate] -- "dispatched by components" --> Listener["main.js: window.addEventListener('navigate')"]
    end

    subgraph "Code_Entities"
        Router -- "appendChild" --> ContentArea["main.js: contentArea"]
        Listener -- "triggers" --> Router
        
        ContentArea -- "Dynamic Import" --> VS["VideoStudio.js"]
        ContentArea -- "Dynamic Import" --> CS["CinemaStudio.js"]
        ContentArea -- "Dynamic Import" --> LS["LipSyncStudio.js"]
        ContentArea -- "Dynamic Import" --> WS["WorkflowStudio.js"]
        ContentArea -- "Dynamic Import" --> AS["AgentStudio.js"]
        ContentArea -- "Dynamic Import" --> MCP["McpCliStudio.js"]
        ContentArea -- "Static Import" --> IS["ImageStudio.js"]
    end

    subgraph "UI_Shell"
        Header["Header.js"] -- "Nav Links" --> Router
        Sidebar["Sidebar.js"] -- "Nav Icons" --> Listener
    end
```
**Sources:** [src/main.js:9-56](), [src/main.js:71-79](), [src/components/Header.js:52-56](), [src/components/Sidebar.js:50-51]()

## Implementation Details

### The Router and Code Splitting
The `navigate` function in `src/main.js` manages the `contentArea`. To optimize initial load times, only `ImageStudio` is imported statically [src/main.js:3-3](). All other studios are loaded via dynamic imports when first accessed:

*   **Video Studio:** `import('./components/VideoStudio.js')` [src/main.js:31-33]()
*   **Cinema Studio:** `import('./components/CinemaStudio.js')` [src/main.js:35-37]()
*   **Lip Sync Studio:** `import('./components/LipSyncStudio.js')` [src/main.js:39-41]()
*   **Workflows & Agents:** `import('./components/WorkflowStudio.js')` and `import('./components/AgentStudio.js')` [src/main.js:43-49]()
*   **MCP CLI:** `import('./components/McpCliStudio.js')` [src/main.js:51-53]()

### Internationalization (i18n)
The app features a localized UI supporting English and Chinese (`zh-CN`). The system is managed by `src/lib/i18n.js` [src/lib/i18n.js:1-51]().

*   **Detection:** `initLocale()` detects browser language or retrieves the `og_lang` key from `localStorage` [src/lib/i18n.js:12-24]().
*   **Translation:** The `t(key)` function retrieves strings from the `translations` dictionary [src/lib/i18n.js:51-170]().
*   **Language Switching:** `setLang()` updates the preference and triggers a page reload or a custom `og_lang_change` event [src/lib/i18n.js:35-43]().

**Sources:** [src/lib/i18n.js:1-170](), [src/components/Header.js:82-87]()

## Authentication and Settings Flow

The application follows a "Bring Your Own Key" (BYOK) model. Access to generation features is gated by the presence of a `muapi_key` in `localStorage`.

### Key Management Lifecycle
1.  **Onboarding:** If no key is found, studios trigger the `AuthModal` [src/components/AuthModal.js:3-85]().
2.  **Storage:** The `AuthModal` saves the trimmed input to `localStorage.setItem('muapi_key', key)` [src/components/AuthModal.js:74-74]().
3.  **Updating:** The `Header` provides a settings button [src/components/Header.js:67-76]() that launches the `SettingsModal` [src/components/SettingsModal.js:5-118]().
4.  **Local Models:** The `SettingsModal` also integrates the `LocalModelManager` for Electron-based local inference [src/components/SettingsModal.js:72-72]().

```mermaid
sequenceDiagram
    participant U as User
    participant H as Header.js
    participant SM as SettingsModal.js
    participant LS as LocalStorage

    U->>H: Clicks Settings
    H->>SM: SettingsModal()
    SM->>LS: getItem('muapi_key')
    LS-->>SM: Returns current key
    U->>SM: Enters new key + Save
    SM->>LS: setItem('muapi_key', key)
    SM->>SM: close()
```
**Sources:** [src/components/Header.js:77-79](), [src/components/SettingsModal.js:56-60](), [src/components/AuthModal.js:71-81]()

## Layout and Styling

The shell uses **Tailwind CSS v4** for a high-aesthetic dark mode interface.

| Component | File | Role |
| :--- | :--- | :--- |
| **Header** | `Header.js` | Sticky top navigation with logo, studio tabs, and settings/language toggles [src/components/Header.js:4-98](). |
| **Sidebar** | `Sidebar.js` | Vertical navigation providing shortcuts to specific creative tools [src/components/Sidebar.js:1-82](). |
| **SettingsModal** | `SettingsModal.js` | Tabbed interface for API key management and local model configuration [src/components/SettingsModal.js:24-43](). |
| **AuthModal** | `AuthModal.js` | Onboarding overlay for initial API key configuration [src/components/AuthModal.js:10-47](). |

### Tailwind Configuration
The `tailwind.config.js` defines the design system, including the `primary` color (`#22d3ee`) and custom shadows like `glow` [tailwind.config.js:15-38](). It scans files across the root and the `packages/studio` workspace to ensure styles are applied to shared React components [tailwind.config.js:3-12]().

**Sources:** [tailwind.config.js:1-43](), [src/main.js:62-65](), [src/components/Header.js:11-11]()

---

# Page: Shared UI Components and Utilities

# Shared UI Components and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/studio/src/components/MobileGenerationActions.jsx
- packages/studio/src/components/prompt/PromptComposer.jsx
- packages/studio/src/components/prompt/README.md
- src/components/UploadPicker.js
- src/lib/uploadHistory.js

</details>



This section provides an overview of the reusable UI building blocks and client-side utilities that form the foundation of the Open Generative AI studio modules. By centralizing common logic for prompt composition, file handling, and visual styling, the codebase ensures a consistent user experience across Image, Video, Lip Sync, and Cinema studios.

## Shared UI Architecture

The shared system is divided into three primary domains: the PromptComposer system for standardized input, interactive components for media management, and a unified styling system.

### The PromptComposer System
To maintain consistency across diverse generative tools, the codebase utilizes a shared set of React primitives for the bottom generation bar. This system enforces a strict "Control Contract" regarding sizing (38px height) and typography.

*   **PromptComposer**: The root container providing the floating panel layout, backdrop blurs, and animations [packages/studio/src/components/prompt/PromptComposer.jsx:11-15]().
*   **PromptTextarea**: A specialized textarea with auto-resize logic and consistent placeholder treatment [packages/studio/src/components/prompt/PromptComposer.jsx:17-18]().
*   **PromptControls & Popovers**: Standardized buttons and dropdown menus for aspect ratios, durations, and quality settings [packages/studio/src/components/prompt/PromptComposer.jsx:163-225]().

For detailed documentation on the composer primitives and the integrated drawing canvas, see **[PromptComposer System and DrawModal](#6.1)**.

### Media Management and Uploads
The studio modules rely on a standardized interface for providing reference images. This is handled by the `UploadPicker` component and a supporting `uploadHistory` utility.

*   **UploadPicker**: A UI component providing a trigger button with state indicators (loading spinners, thumbnail previews) and an overlay panel for managing selections [src/components/UploadPicker.js:16-113](). It supports both single-image and multi-image modes.
*   **Upload History**: A persistence layer that caches the last 20 uploads in `localStorage` [src/lib/uploadHistory.js:1-3](). It includes `generateThumbnail` for client-side canvas processing to ensure the history panel remains performant [src/lib/uploadHistory.js:28-52]().

For detailed documentation on implementation and state management, see **[UploadPicker and Upload History](#6.2)**.

### Visual Design System
The application uses a modern "glassmorphism" aesthetic defined through a centralized CSS architecture. This system leverages Tailwind CSS for utility-first styling while maintaining a set of custom design tokens.

*   **Design Tokens**: Custom variables for colors, spacing, and glass effects.
*   **Tailwind Configuration**: Scoped configurations for both the root application and the `packages/studio` workspace.

For details on the CSS architecture and design tokens, see **[Styling System](#6.3)**.

## System Relationships

The following diagram illustrates how shared utilities and styles are consumed by the studio modules to create a unified interface.

### UI Component and Utility Integration
```mermaid
graph TD
    subgraph "Packages / Studio"
        A["Studio Modules (Image, Video, etc.)"]
        B["PromptComposer.jsx"]
        C["UploadPicker.js"]
        D["uploadHistory.js"]
        E["MobileGenerationActions.jsx"]
    end

    subgraph "Browser Environment"
        F[("localStorage: muapi_uploads")]
        G["navigator.clipboard"]
    end

    A --> B
    A --> C
    C --> D
    D --> F
    A --> E
    E --> G
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
```
**Sources:** [packages/studio/src/components/prompt/PromptComposer.jsx:1-43](), [src/components/UploadPicker.js:1-16](), [src/lib/uploadHistory.js:1-4](), [packages/studio/src/components/MobileGenerationActions.jsx:47-67]()

### Data Flow: Local Upload to UI State
This diagram maps the natural language action of "Uploading a Reference Image" to the specific code entities responsible for the transformation.

```mermaid
graph LR
    UserAction["'User Uploads Image'"] -- "calls" --> createUploadPicker["createUploadPicker()"]
    createUploadPicker -- "triggers" --> generateThumbnail["generateThumbnail()"]
    generateThumbnail -- "returns base64" --> saveUpload["saveUpload()"]
    saveUpload -- "persists to" --> STORAGE_KEY["STORAGE_KEY: 'muapi_uploads'"]
    STORAGE_KEY -- "hydrates" --> getUploadHistory["getUploadHistory()"]
    getUploadHistory -- "renders" --> panel["panel: HTMLElement"]

    subgraph "Code Entity Space"
        createUploadPicker
        generateThumbnail
        saveUpload
        STORAGE_KEY
        getUploadHistory
        panel
    end
```
**Sources:** [src/components/UploadPicker.js:119-126](), [src/lib/uploadHistory.js:1-28]()

## Summary of Shared Assets

| Asset Type | File Path | Key Responsibilities |
| :--- | :--- | :--- |
| **Prompt System** | `packages/studio/src/components/prompt/PromptComposer.jsx` | Standardized input bar, controls, and popover surfaces [packages/studio/src/components/prompt/PromptComposer.jsx:11-40]() |
| **Component** | `src/components/UploadPicker.js` | Trigger button, thumbnail badges, history panel UI [src/components/UploadPicker.js:16-110]() |
| **Utility** | `src/lib/uploadHistory.js` | `localStorage` CRUD, `generateThumbnail` canvas logic [src/lib/uploadHistory.js:12-52]() |
| **Actions** | `packages/studio/src/components/MobileGenerationActions.jsx` | `copyPrompt`, `copyImage`, and mobile action buttons [packages/studio/src/components/MobileGenerationActions.jsx:47-67]() |

---

## Child Pages
*   **[PromptComposer System and DrawModal](#6.1)**: Technical breakdown of the standardized input system and canvas tools.
*   **[UploadPicker and Upload History](#6.2)**: Detailed documentation of media selection and local persistence.
*   **[Styling System](#6.3)**: Documentation of the CSS variable architecture and Tailwind configuration.

---

# Page: PromptComposer System and DrawModal

# PromptComposer System and DrawModal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/studio/src/components/DrawModal.jsx
- packages/studio/src/components/MobileGenerationActions.jsx
- packages/studio/src/components/prompt/PromptComposer.jsx
- packages/studio/src/components/prompt/README.md

</details>



The **PromptComposer** system provides a standardized, modular UI framework for the input bar across all studios in the Open Generative AI platform. It ensures consistency in typography, layout, and control behaviors. **DrawModal** is an integrated canvas-based tool that enables users to create sketches or edit images using drawing tools, which are then processed by AI models.

## PromptComposer System

The PromptComposer system is a collection of React primitives located in `packages/studio/src/components/prompt/`. It standardizes the floating generation panel, ensuring that every studio uses the same visual language for prompts and parameters [packages/studio/src/components/prompt/README.md:1-6]().

### Component Architecture

The system is built using a "Control Contract" that enforces specific heights (38px for controls, 40px for media) and styles [packages/studio/src/components/prompt/README.md:30-40]().

| Component | Purpose |
| :--- | :--- |
| `PromptComposer` | The root floating panel providing background gradients, blur, and entry animations [packages/studio/src/components/prompt/PromptComposer.jsx:254-282](). |
| `PromptTextarea` | A self-resizing textarea for natural language input with shared placeholder styling [packages/studio/src/components/prompt/PromptComposer.jsx:284-335](). |
| `PromptControls` | A flex container for parameter selectors (Aspect Ratio, Duration, etc.) [packages/studio/src/components/prompt/PromptComposer.jsx:347-353](). |
| `PromptFooter` | The bottom row containing controls and the primary action button [packages/studio/src/components/prompt/PromptComposer.jsx:337-345](). |
| `PromptAction` | The primary generation button (e.g., "Generate") [packages/studio/src/components/prompt/PromptComposer.jsx:355-373](). |
| `PromptPopover` | Standardized dropdown surface for model pickers and settings [packages/studio/src/components/prompt/PromptComposer.jsx:163-185](). |

### Styling Utilities

The system exports functional CSS generators to maintain the 38px/40px contract without duplicating tailwind classes:
*   `promptControlClassName`: Generates classes for parameter buttons [packages/studio/src/components/prompt/PromptComposer.jsx:45-61]().
*   `promptMediaButtonClassName`: Generates classes for 40px circular media upload buttons [packages/studio/src/components/prompt/PromptComposer.jsx:63-74]().

### PromptComposer Data Flow

```mermaid
graph TD
    subgraph "PromptComposer System"
        PC["PromptComposer.jsx"] --> PT["PromptTextarea"]
        PC --> PF["PromptFooter"]
        PF --> PCTRL["PromptControls"]
        PF --> PA["PromptAction"]
        PCTRL --> PPOP["PromptPopover"]
    end

    subgraph "Studio Implementation (e.g. ImageStudio)"
        IS["ImageStudio.jsx"] -- "value/onChange" --> PT
        IS -- "onClick" --> PA
        IS -- "render content" --> PPOP
    end

    PA -- "trigger" --> GenFunc["MuapiClient.generateImage()"]
```
Sources: [packages/studio/src/components/prompt/PromptComposer.jsx:1-400](), [packages/studio/src/components/prompt/README.md:1-76]()

---

## DrawModal

`DrawModal.jsx` is a high-level component providing a canvas drawing interface. It supports three primary workflows: `sketch-to-video`, `draw-to-video`, and `draw-to-edit` [packages/studio/src/components/DrawModal.jsx:11]().

### Canvas Engine and Drawing Tools

The modal manages a dual-canvas system: a background canvas (`bgCanvasRef`) for reference images and a foreground canvas (`canvasRef`) for user drawings [packages/studio/src/components/DrawModal.jsx:44-45]().

**Supported Tools:**
*   **Pencil**: Freehand drawing with adjustable `brushSize` and `brushColor` [packages/studio/src/components/DrawModal.jsx:22-23]().
*   **Eraser**: Removes segments of drawing objects [packages/studio/src/components/DrawModal.jsx:21]().
*   **Shapes**: Rectangle (`rect`) and Arrow (`arrow`) tools for structured annotations [packages/studio/src/components/DrawModal.jsx:21]().
*   **Text**: Adding text labels to the canvas [packages/studio/src/components/DrawModal.jsx:147-149]().

### State and History Management

The canvas is object-based, not pixel-based. All drawings are stored in `canvasObjects` [packages/studio/src/components/DrawModal.jsx:27]().
*   **Undo/Redo**: Implemented via a `history` stack (array of object arrays) and a `historyIdx` pointer [packages/studio/src/components/DrawModal.jsx:31-32]().
*   **Keyboard Shortcuts**: Supports `Ctrl+Z` (Undo), `Ctrl+Y` (Redo), `V` (Pointer), `B` (Pencil), and `Delete` [packages/studio/src/components/DrawModal.jsx:114-154]().

### Generation Lifecycle

When a user clicks "Generate", the component performs the following steps:
1.  **Composite**: Merges the background image and drawing layers into a single blob.
2.  **Upload**: Calls `uploadFile` from `muapi.js` to store the composited image [packages/studio/src/components/DrawModal.jsx:2]().
3.  **Submit**: Calls `generateI2I` (Image-to-Image) with the uploaded file URL and the user's prompt [packages/studio/src/components/DrawModal.jsx:2]().

### Code Entity Mapping: DrawModal to API

```mermaid
graph LR
    subgraph "UI Space (DrawModal.jsx)"
        TOOL["Tool Selection (activeTool)"]
        HIST["History Stack (historyIdx)"]
        COMP["Composite Canvas (canvasRef)"]
    end

    subgraph "Code Space (muapi.js)"
        UF["uploadFile()"]
        GI2I["generateI2I()"]
    end

    COMP -- "toBlob()" --> UF
    UF -- "file_url" --> GI2I
    GI2I -- "params" --> API["api.muapi.ai"]
```
Sources: [packages/studio/src/components/DrawModal.jsx:1-190](), [packages/studio/src/components/MobileGenerationActions.jsx:5-67]()

---

## Shared Interaction Utilities

### MobileGenerationActions

This module provides helper functions for handling generation outputs, specifically for mobile-friendly interactions like copying images to the clipboard.

*   **`getClipboardPngBlob(url)`**: Fetches a remote image and converts it to a PNG blob using a temporary canvas to ensure clipboard compatibility [packages/studio/src/components/MobileGenerationActions.jsx:5-45]().
*   **`copyImage(url)`**: Uses the `navigator.clipboard.write` API to copy images, requiring a secure context (HTTPS) [packages/studio/src/components/MobileGenerationActions.jsx:52-67]().
*   **`GenerationCopyButtons`**: A UI component providing quick-action buttons for copying prompts or images with success/error feedback [packages/studio/src/components/MobileGenerationActions.jsx:134-204]().

### DrawModal Control Mapping

| Entity in Code | Role |
| :--- | :--- |
| `canvasObjects` | Array of objects `{id, type, points, x, y, color}` representing the drawing [packages/studio/src/components/DrawModal.jsx:27](). |
| `saveStateToHistory` | Function that pushes the current `canvasObjects` state to the history stack [packages/studio/src/components/DrawModal.jsx:161-168](). |
| `PRESET_COLORS` | Constant array of Tailwind-aligned hex codes for the drawing toolbar [packages/studio/src/components/DrawModal.jsx:62-71](). |
| `activeTab` | Switch between `sketch-to-video`, `draw-to-video`, and `draw-to-edit` modes [packages/studio/src/components/DrawModal.jsx:11](). |

Sources: [packages/studio/src/components/DrawModal.jsx:1-170](), [packages/studio/src/components/MobileGenerationActions.jsx:1-132]()

---

# Page: UploadPicker and Upload History

# UploadPicker and Upload History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/api/upload-binary/route.js
- app/api/v1/upload-binary/route.js
- src/components/UploadPicker.js
- src/lib/uploadHistory.js
- src/lib/uploadProxyTarget.js

</details>



The **UploadPicker** and **uploadHistory** utility provide a unified interface for handling user image uploads across all Studio modules. This system manages the lifecycle of a file from local selection to remote hosting, while maintaining a persistent client-side cache of recent uploads to facilitate rapid reuse of assets.

## 1. Upload History Utility

The `uploadHistory.js` module acts as a persistence layer using `localStorage`. It ensures that users do not have to re-upload the same reference images across different sessions or studio tabs.

### Key Functions and Constants
- **`STORAGE_KEY`**: Defined as `"muapi_uploads"` [src/lib/uploadHistory.js:1-1]().
- **`MAX_UPLOADS`**: Capped at 20 items to prevent `localStorage` bloat [src/lib/uploadHistory.js:2-2]().
- **`getUploadHistory()`**: Retrieves and parses the JSON array from storage [src/lib/uploadHistory.js:4-10]().
- **`saveUpload(entry)`**: Adds a new upload to the beginning of the array and enforces the 20-item cap using `slice(0, MAX_UPLOADS)` [src/lib/uploadHistory.js:12-16]().
- **`removeUpload(id)`**: Removes a specific entry from the history by its ID [src/lib/uploadHistory.js:18-21]().
- **`generateThumbnail(file)`**: Creates an 80x80 pixel base64 JPEG. It performs a center-crop by calculating the minimum dimension of the source image and applying offsets `sx` and `sy` to a canvas context [src/lib/uploadHistory.js:28-52]().

### Data Flow: Thumbnail Generation
The following diagram illustrates how a local file is transformed into a persistent history entry.

**Thumbnail Generation Logic**
```mermaid
graph TD
    A["File Object"] --> B["URL.createObjectURL"]
    B --> C["HTMLImageElement.onload"]
    C --> D["Calculate Center Crop (sx, sy)"]
    D --> E["Canvas drawImage (80x80)"]
    E --> F["canvas.toDataURL('image/jpeg', 0.6)"]
    F --> G["saveUpload() to localStorage"]
    G --> H["URL.revokeObjectURL"]
```
Sources: [src/lib/uploadHistory.js:28-52](), [src/lib/uploadHistory.js:12-16]()

---

## 2. UploadPicker Component

The `UploadPicker` is a complex UI component that manages a hidden file input, a trigger button with dynamic states, and a popover history panel. It is instantiated via `createUploadPicker` [src/components/UploadPicker.js:16-16]().

### Component Architecture
The component maintains internal state for `selectedEntries` (an array of `{url, thumbnail}`) and `maxImages` [src/components/UploadPicker.js:23-24]().

| State | Description |
| :--- | :--- |
| **Icon State** | Default view showing an upload SVG [src/components/UploadPicker.js:39-41](). |
| **Spinner State** | Shown during the `muapi.uploadFile` async operation [src/components/UploadPicker.js:44-46](). |
| **Thumbnail State** | Displays the first selected image with an optional count badge [src/components/UploadPicker.js:49-57](). |

### Selection Logic and Multi-Image Support
The component dynamically updates its UI based on the `maxImages` parameter:
- **Single Mode (`maxImages=1`)**: Shows a checkmark badge when an image is selected [src/components/UploadPicker.js:108-112]().
- **Multi Mode (`maxImages>1`)**: 
    - Shows a `+` badge if space is available to invite more uploads [src/components/UploadPicker.js:102-106]().
    - Shows a numeric badge (e.g., "3") if multiple images are selected [src/components/UploadPicker.js:97-101]().

### Code Entity Interaction
This diagram bridges the UI components to the underlying logic and API calls.

**UploadPicker Interaction Map**
```mermaid
graph TD
    subgraph "UI Entities"
        Trigger["trigger (Button)"]
        Panel["panel (History Overlay)"]
        FileInput["fileInput (Hidden)"]
    end

    subgraph "Logic Entities"
        CUP["createUploadPicker()"]
        UPH["uploadHistory.js"]
        MC["MuapiClient (muapi)"]
    end

    Trigger -- "onclick" --> FileInput
    FileInput -- "onchange" --> MC["muapi.uploadFile()"]
    MC -- "returns URL" --> UPH["saveUpload()"]
    UPH -- "provides data" --> Panel
    Panel -- "onSelect" --> CUP
    CUP -- "callback" --> Studio["Studio Module"]
```
Sources: [src/components/UploadPicker.js:16-120](), [src/lib/uploadHistory.js:12-16](), [src/lib/muapi.js:1-1]()

---

## 3. Implementation Details

### Upload Proxy and Security
When a file is uploaded via `muapi.uploadFile`, the request may pass through the Next.js API proxy layer. The `upload-binary` route validates the target S3 URL and checks for blocked file types [app/api/upload-binary/route.js:14-48]().

- **Target Validation**: `validateUploadProxyTarget` ensures the target is a valid HTTPS S3 endpoint [src/lib/uploadProxyTarget.js:142-169]().
- **File Type Blocking**: `isBlockedFileType` prevents uploading dangerous extensions like `.html`, `.exe`, or `.svg` [src/lib/uploadProxyTarget.js:123-140]().

### Panel Positioning
The history panel is positioned dynamically relative to the `anchorContainer`. It calculates the bounding rectangles of the trigger and container to ensure the panel appears correctly relative to the trigger button [src/components/UploadPicker.js:123-126]().

### Event Handling
1. **File Selection**: When a user selects a file, the component calls `showSpinner()`, generates a thumbnail via `generateThumbnail`, uploads the file via the provided `uploadFn` (defaulting to `muapi.uploadFile`), and then saves it to history [src/components/UploadPicker.js:20-21](), [src/components/UploadPicker.js:73-77]().
2. **History Selection**: Users can click existing images in the `panel`. In multi-image mode, the component manages an array of selections, allowing users to toggle images on/off until the `maxImages` limit is reached.
3. **Reset**: A `reset()` function is provided to clear `selectedEntries` and revert the trigger to the default icon state [src/components/UploadPicker.js:14-14]().

### CSS and Styling
The component uses "glassmorphism" styles defined in the global CSS system:
- **Panel**: `glass rounded-3xl p-3 shadow-4xl border border-white/10 w-72` [src/components/UploadPicker.js:117-117]().
- **Transitions**: Uses `opacity-0 scale-95` to `opacity-100 scale-100` for the opening animation [src/components/UploadPicker.js:117-122]().

Sources: [src/components/UploadPicker.js:116-126](), [src/lib/uploadHistory.js:28-52](), [src/lib/uploadProxyTarget.js:105-140](), [app/api/upload-binary/route.js:13-68]()

---

# Page: Styling System

# Styling System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- index.html
- packages/studio/src/components/McpCliStudio.jsx
- packages/studio/src/tailwind.css
- packages/studio/tailwind.config.js
- project_knowledge.md
- src/components/AuthModal.js
- src/components/McpCliStudio.js
- src/components/SettingsModal.js
- src/style.css
- src/styles/studio.css
- src/styles/variables.css
- tailwind.config.js

</details>



The Open Generative AI styling system is built on a dark-themed, high-contrast aesthetic characterized by "Electric Cyan" accents and heavy use of glassmorphism. The architecture utilizes **Tailwind CSS** for utility-first styling, supplemented by a structured set of CSS variables and component-specific stylesheets to ensure consistency across the root application and the shared `packages/studio` library.

## Core Architecture

The styling system is distributed across the monorepo to support both the Next.js web application and the Vite-based desktop/SPA shell. It relies on a centralized theme definition and a set of utility layers.

### CSS Variable System
The design tokens are defined in `src/styles/variables.css` using standard CSS custom properties. These variables serve as the single source of truth for colors, spacing, and effects.

| Category | Variable | Value / Description |
| :--- | :--- | :--- |
| **Brand** | `--color-primary` | `#22d3ee` (Electric Cyan) [src/styles/variables.css:3-4]() |
| **Brand** | `--color-accent` | `#a855f7` (Creative Purple) [src/styles/variables.css:6-7]() |
| **Backgrounds** | `--bg-app` | `#050505` (Deepest Black) [src/styles/variables.css:12-13]() |
| **Backgrounds** | `--bg-panel` | `#0a0a0a` [src/styles/variables.css:14]() |
| **Effects** | `--shadow-glow` | `0 0 20px rgba(176, 251, 93, 0.4)` [src/styles/variables.css:39]() |
| **Transitions** | `--transition-normal`| `300ms cubic-bezier(0.4, 0, 0.2, 1)` [src/styles/variables.css:45]() |

**Sources:** [src/styles/variables.css:1-49]()

### Tailwind Configuration
The project uses multiple Tailwind configurations to manage scope between the main app and the shared studio package.

1.  **Root Configuration**: Defined in `tailwind.config.js`, it covers the entire project including `./src`, `./app`, and `./packages/studio/src` [tailwind.config.js:3-12](). It extends the default theme with custom colors like `app-bg` (#050505) and `panel-bg` (#0a0a0a) [tailwind.config.js:20-21]().
2.  **Studio Package Configuration**: A localized configuration in `packages/studio/tailwind.config.js` ensures the component library remains portable, defining its own color palette that mirrors the root app [packages/studio/tailwind.config.js:9-16]().
3.  **Entry Points**: Styles are injected via `src/style.css` which imports global and studio-specific files [src/style.css:1-2](), and `packages/studio/src/tailwind.css` which initializes the standard Tailwind layers [packages/studio/src/tailwind.css:1-3]().

**Sources:** [tailwind.config.js:1-43](), [packages/studio/tailwind.config.js:1-20](), [src/style.css:1-29](), [packages/studio/src/tailwind.css:1-10]()

---

## Global Styles and Layers

The styling system implements high-level abstractions like glass panels and interactive glows to maintain the "Generative Media" aesthetic.

### Component Abstractions
Common UI patterns are encapsulated into reusable classes, particularly for glassmorphism and modal effects:

*   **`glass-panel`**: Used in components like `McpCliStudio` to create semi-transparent containers with subtle borders [src/components/McpCliStudio.js:27]().
*   **`shadow-glow`**: A primary cyan glow applied to prominent UI elements like the `AuthModal` icon container [src/components/AuthModal.js:17]() and the primary "Save" button [src/components/AuthModal.js:39]().
*   **`backdrop-blur-sm`**: Used on fixed overlays to isolate modals from the background content [src/components/AuthModal.js:5]().

### Layout Foundations
The root application container (`#app`) is configured as a full-screen flex column with hidden overflow to prevent scroll leakage outside of designated scrollable areas [src/style.css:5-12](). Scrollbars can be hidden globally using the `.no-scrollbar` utility [src/style.css:22-29]().

**Sources:** [src/components/McpCliStudio.js:27](), [src/components/AuthModal.js:5-39](), [src/style.css:5-29]()

---

## Studio-Specific Styles

Studio modules (Image, Video, etc.) require specific layouts for prompt inputs and result displays. These are managed in `src/styles/studio.css`.

### Visual Entities and Code Mapping
The following diagram maps visual UI elements to their corresponding CSS classes and implementation logic.

**Visual to Code Mapping: Studio UI Components**
```mermaid
graph LR
    subgraph "Natural Language Space"
        A["Selection Card"]
        B["Prompt Input"]
        C["Action Toolbar"]
    end

    subgraph "Code Entity Space"
        A --> CS1[".style-card"]
        B --> CS2[".prompt-field textarea"]
        C --> CS3[".canvas-toolbar"]
        
        CS1 -- "Hover Effect" --> V1["var(--shadow-glow)"]
        CS2 -- "Focus Border" --> V2["var(--color-primary)"]
        CS3 -- "Visibility" --> V3[".result-wrapper:hover"]
    end
```
**Sources:** [src/styles/studio.css:3-17](), [src/styles/studio.css:72-87](), [src/styles/studio.css:90-102]()

### Layout Components
*   **`.style-card`**: Used for model or style selection. It features a `16/10` aspect ratio and uses an absolute-positioned `.label` with a gradient overlay [src/styles/studio.css:3-47]().
*   **`.prompt-bar-container`**: A flexbox layout that aligns the prompt textarea and submission buttons [src/styles/studio.css:50-54]().
*   **`.canvas-toolbar`**: A floating overlay for generated assets that appears on hover, providing actions like download or upscale [src/styles/studio.css:90-102]().

**Sources:** [src/styles/studio.css:1-119]()

---

## Implementation Patterns

### Inline vs. Class-Based Styling
The codebase uses a hybrid approach:
1.  **Tailwind Classes**: Primary method for layout and responsive design (e.g., `grid md:grid-cols-3` in `McpCliStudio`) [src/components/McpCliStudio.js:33]().
2.  **CSS Variables**: Used in `SettingsModal.js` via `style.cssText` for dynamic or complex components that require strict theme adherence without heavy Tailwind utility strings [src/components/SettingsModal.js:7-10]().

**Component Styling Flow**
```mermaid
graph TD
    subgraph "Design Tokens"
        VAR["variables.css"]
    end

    subgraph "Styling Methods"
        TW["Tailwind Config"]
        INLINE["Inline style.cssText"]
        CLASS["studio.css Classes"]
    end

    subgraph "UI Entities"
        MODAL["SettingsModal.js"]
        STUDIO["ImageStudio.js"]
        CLI["McpCliStudio.js"]
    end

    VAR --> TW
    VAR --> INLINE
    VAR --> CLASS

    TW --> CLI
    INLINE --> MODAL
    CLASS --> STUDIO
```

### Animation and Motion
The system includes custom keyframes for polished entry transitions:
*   **`animate-fade-in-up`**: A standard utility used for modal entries to provide a smooth upward slide and opacity transition [src/components/AuthModal.js:8]().
*   **Hover Transitions**: Interactive elements like `featureCard` in the CLI studio use `transition-colors` and `group-hover` to animate borders and text colors [packages/studio/src/components/McpCliStudio.jsx:116-127]().

**Sources:** [src/components/McpCliStudio.js:33](), [src/components/SettingsModal.js:7-10](), [src/components/AuthModal.js:8](), [packages/studio/src/components/McpCliStudio.jsx:116-127]()

---

# Page: Desktop Application (Electron)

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

# Page: Electron Main Process

# Electron Main Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- electron/main.js
- electron/preload.js
- src/lib/localInferenceClient.js

</details>



The Electron Main Process serves as the entry point for the desktop version of the Open Generative AI application. It is responsible for lifecycle management, window creation, and configuring the native environment for the Vite-built frontend. The logic is encapsulated within `electron/main.js`, which orchestrates the transition from the operating system's shell to the application's user interface while registering local inference capabilities.

## Window Configuration and Initialization

The primary window is instantiated via the `createWindow` function [electron/main.js:26](). This function defines the physical dimensions, security constraints, and aesthetic integration with the host operating system.

### BrowserWindow Specifications
The `BrowserWindow` is initialized with a default resolution of 1440x900, while enforcing a minimum viable size to ensure the Studio UI remains functional [electron/main.js:29-33]().

| Property | Value | Description |
| :--- | :--- | :--- |
| `width` | 1440 | Default starting width [electron/main.js:30](). |
| `height` | 900 | Default starting height [electron/main.js:31](). |
| `minWidth` | 1024 | Prevents UI breakage on small screens [electron/main.js:32](). |
| `minHeight` | 640 | Prevents UI breakage on small screens [electron/main.js:33](). |
| `backgroundColor` | `#0d0d0d` | Matches the Studio's dark theme during load [electron/main.js:41](). |
| `show` | `false` | Hidden initially to prevent visual flickering [electron/main.js:42](). |

### Platform-Specific Enhancements
The application applies specific configurations based on the `process.platform` to provide a native feel:
*   **macOS (`darwin`)**: Uses `titleBarStyle: 'hiddenInset'` to hide the standard title bar while retaining the traffic light controls within the window content area [electron/main.js:40]().
*   **Linux**: Appends the `disable-dev-shm-usage` switch to the `app.commandLine`. This is a critical workaround for environments with restricted `/dev/shm` partitions, preventing renderer process crashes [electron/main.js:20-22]().

**Sources:**
* [electron/main.js:20-44]()

## Application Lifecycle and Data Flow

The Main Process manages the application lifecycle from the initial `app.whenReady()` signal to the termination of the process. It handles the loading of the compiled frontend assets and initializes local AI services.

### Startup Sequence
The diagram below illustrates the sequence from process start to the display of the UI, including the registration of local inference engines.

**Main Process Startup Flow**
```mermaid
sequenceDiagram
    participant OS as Operating System
    participant Main as Main Process (main.js)
    participant Local as localInference.js / wan2gpProvider.js
    participant BW as BrowserWindow
    participant Renderer as Renderer Process (index.html)

    OS->>Main: Launch Process
    Main->>Main: app.whenReady()
    Main->>Local: registerLocalInference()
    Main->>Local: registerWan2gp()
    Main->>BW: new BrowserWindow()
    Main->>BW: loadFile("../dist/index.html")
    BW->>Renderer: Load HTML/JS/CSS
    Renderer-->>BW: did-finish-load
    BW->>Main: ready-to-show
    Main->>BW: mainWindow.show()
```

### Resource Loading
The application loads the local production build of the Vite SPA using `mainWindow.loadFile()`. It targets the `../dist/index.html` file relative to the `electron/` directory [electron/main.js:46-47](). If the load fails, the error is caught and logged, and the window is forced to show to allow for potential debugging [electron/main.js:47-50]().

**Sources:**
* [electron/main.js:46-50]()
* [electron/main.js:70-89]()

## Security and IPC Bridge

The Main Process implements strict security policies to isolate the renderer process while exposing necessary local AI capabilities through a secure IPC bridge.

### WebPreferences and Preload
The `webPreferences` object is configured to ensure the frontend operates in a restricted sandbox while injecting the `preload.js` script [electron/main.js:34-39]():
*   **`contextIsolation: true`**: Ensures the renderer and main process scripts run in separate contexts [electron/main.js:36]().
*   **`nodeIntegration: false`**: Prevents the frontend from accessing Node.js APIs directly [electron/main.js:37]().
*   **`webSecurity: true`**: Enforces standard browser security policies [electron/main.js:35]().
*   **`preload`**: Points to `electron/preload.js` to bridge the gap between the Main and Renderer processes [electron/main.js:38]().

### The `window.localAI` Bridge
The `preload.js` file uses `contextBridge.exposeInMainWorld` to attach a `localAI` object to the global `window` scope of the renderer [electron/preload.js:3](). This object acts as a proxy for `ipcRenderer.invoke` calls, allowing the frontend to trigger local inference tasks without direct access to Node.js [electron/preload.js:7-28]().

**Entity Mapping: Local AI IPC Bridge**
```mermaid
graph TD
    subgraph "Renderer Space (localInferenceClient.js)"
        ClientCall["localAI.generate(params)"]
    end

    subgraph "Preload Bridge (preload.js)"
        Expose["contextBridge.exposeInMainWorld('localAI')"]
        Invoke["ipcRenderer.invoke('local-ai:generate')"]
    end

    subgraph "Main Process (main.js / localInference.js)"
        MainHandler["ipcMain.handle('local-ai:generate')"]
        Engine["sd.cpp / Wan2GP Logic"]
    end

    ClientCall --> Expose
    Expose --> Invoke
    Invoke --> MainHandler
    MainHandler --> Engine
```

### External Link Handling
To prevent the application from navigating away from the Studio interface, all window-open requests are intercepted. They are redirected to the user's default system browser using `shell.openExternal` [electron/main.js:56-59]().

**Sources:**
* [electron/main.js:34-39]()
* [electron/main.js:56-59]()
* [electron/preload.js:1-41]()
* [src/lib/localInferenceClient.js:9-107]()

## Event and Error Management

The Main Process monitors various events to maintain application state and handle platform-specific behaviors.

### Global Error Handling
A global listener for `uncaughtException` is established to catch critical failures early in the process, displaying a native error dialog if possible [electron/main.js:6-13]().

### Window and App Events
| Event | Logic | File Reference |
| :--- | :--- | :--- |
| `ready-to-show` | Triggers `mainWindow.show()` once the initial paint is ready. | [electron/main.js:61-63]() |
| `activate` | Re-creates the window on macOS if the dock icon is clicked and no windows are open. | [electron/main.js:84-88]() |
| `window-all-closed` | Quits the application on Windows/Linux; keeps it resident in memory on macOS. | [electron/main.js:91-95]() |
| `closed` | Dereferences the `mainWindow` object to allow for garbage collection. | [electron/main.js:65-67]() |

**Sources:**
* [electron/main.js:6-13]()
* [electron/main.js:61-95]()

---

# Page: Build Pipeline and Packaging

# Build Pipeline and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- afterPack.js
- build/installer.nsh
- build/linux/apparmor.profile
- build/local-ai/README.md
- electron/lib/localInferenceAssets.js
- package.json
- scripts/package-linux-deb.js
- scripts/stage-local-ai-binary.js
- src/components/CameraControls.js
- tests/localInferenceAssets.test.js

</details>



The Open Generative AI project utilizes a multi-stage build pipeline to transform its monorepo source code into production-ready web and desktop applications. The process involves compiling the shared React component library, bundling the Vite-based frontend, and packaging the result into platform-specific executables using Electron.

## Build Lifecycle and Commands

The build pipeline is managed through `npm` scripts defined in the root `package.json`. It follows a sequential dependency chain where the shared UI logic and submodules must be compiled before the application shells can be bundled.

### Initialization and Setup
The `npm run setup` command is the entry point for developers. It performs three critical tasks:
1.  Initializes and updates git submodules for `Vibe-Workflow`, `Open-Poe-AI`, and `Open-AI-Design-Agent` [package.json:24-24]().
2.  Installs all dependencies across the monorepo workspaces [package.json:24-24]().
3.  Triggers `build:packages`, which executes build scripts for the `workflow-builder`, `ai-agent`, `design-agent`, and `studio` packages [package.json:23-24]().

### Build Pipeline Flow
The following diagram illustrates the data flow from source code to the final Electron distribution.

**Build Data Flow: Source to Distribution**
```mermaid
graph TD
    subgraph "Monorepo Workspaces"
        W1["packages/studio"] -- "npm run build:studio" --> B1["Compiled Studio"]
        W2["packages/Vibe-Workflow"] -- "npm run build:workflow" --> B2["Compiled Workflow"]
        W3["packages/Open-Poe-AI"] -- "npm run build:agent" --> B3["Compiled Agents"]
    end

    subgraph "Root Workspace (Electron/Vite)"
        B1 & B2 & B3 --> V1["vite build"]
        V1 --> V2["/dist (Static Assets)"]
        
        V2 --> EB["electron-builder"]
        E_SRC["electron/main.js"] --> EB
        L_AI["build/local-ai/"] --> EB
        
        EB --> REL["/release (Executables)"]
    end

    subgraph "Output Targets"
        REL --> DMG["macOS (.dmg)"]
        REL --> EXE["Windows (.nsis)"]
        REL --> LIN["Linux (.AppImage / .deb)"]
    end
```
Sources: [package.json:19-37](), [package.json:47-59]()

## Packaging Configuration

The project uses `electron-builder` to manage the creation of desktop installers. The configuration is defined in the `build` block of `package.json` [package.json:39-116]().

### File Inclusion and Resources
The packager includes specific directories and extra resources:
*   `dist/**/*`: The bundled Vite frontend assets [package.json:48-48]().
*   `electron/**/*`: The main process logic and entry point [package.json:49-49]().
*   `extraResources`: Local AI binaries staged in `build/local-ai` are bundled into the application's resources directory [package.json:51-59]().

### Platform Targets
| Platform | Target Formats | Architectures | Config Key |
| :--- | :--- | :--- | :--- |
| **macOS** | DMG | x64, arm64 | `mac` [package.json:60-73]() |
| **Windows** | NSIS | x64 | `win` [package.json:74-85]() |
| **Linux** | AppImage, DEB | x64 | `linux` [package.json:91-115]() |

## Advanced Packaging Hooks

### SWC Binary Pruning
Because `next` is a dependency in the root `package.json`, Electron-builder normally bundles all native SWC binaries for every platform. To reduce package size, `afterPack.js` identifies the target platform and removes foreign SWC binaries from the unpacked ASAR [afterPack.js:8-30]().

### macOS Ad-hoc Signing
To ensure the application can run on macOS without immediate Gatekeeper rejection (for non-notarized builds), the `afterPack` hook executes a deep ad-hoc signature using the `codesign` utility if the platform is `mac` [afterPack.js:32-37]().

**Packaging Hook Implementation**
```mermaid
graph TD
    START["electron-builder: afterPack"] --> SWC["Identify Target Platform"]
    SWC --> PRUNE["fs.rmSync foreign @next/swc binaries"]
    PRUNE --> CHECK_MAC{"Is macOS?"}
    CHECK_MAC -- Yes --> SIGN["execSync: codesign --deep --force --sign -"]
    CHECK_MAC -- No --> EXIT["Finish Packing"]
    SIGN --> EXIT
```
Sources: [afterPack.js:5-38]()

### Windows NSIS Customization
The Windows installer uses a custom NSIS macro `build/installer.nsh`. It overrides the default installation directory to `$LOCALAPPDATA\Open Generative AI` and forcefully terminates any running instances of the app using `taskkill` to prevent file-lock errors during installation [build/installer.nsh:1-7]().

## Linux-Specific Packaging

### AppArmor Profile
For Linux distributions like Ubuntu that enforce AppArmor, the build includes a profile located at `build/linux/apparmor.profile` [build/linux/apparmor.profile:1-7](). This profile allows the executable to use unprivileged user namespaces (`userns`), which is mandatory for the Chromium sandbox to operate correctly [package.json:95-100]().

### Debian Package Generation
While `electron-builder` supports `.deb`, the project includes a specialized script `scripts/package-linux-deb.js` for finer control over the Debian packaging process [scripts/package-linux-deb.js:1-190]().
*   **Dependencies**: It explicitly defines `LINUX_DEPENDS` including `libasound2`, `libnss3`, and `xdg-utils` [scripts/package-linux-deb.js:12-36]().
*   **Permissions**: It sets `0o4755` permissions on the `chrome-sandbox` binary [scripts/package-linux-deb.js:141-144]().
*   **Wrappers**: It creates a shell wrapper in `/usr/bin/open-generative-ai` to launch the binary from `/opt` [scripts/package-linux-deb.js:146-150]().

## Build Command Reference

| Command | Action | Implementation |
| :--- | :--- | :--- |
| `npm run setup` | Bootstrap project | `git submodule update && npm install && build:packages` [package.json:24-24]() |
| `npm run stage:local-ai` | Stage binaries | `node scripts/stage-local-ai-binary.js` [package.json:33-33]() |
| `npm run vite:build` | Bundle frontend | `vite build` [package.json:26-26]() |
| `npm run electron:build` | Build macOS DMG | `vite build && electron-builder --mac` [package.json:28-28]() |
| `npm run electron:build:win` | Build Windows EXE | `vite build && electron-builder --win` [package.json:29-29]() |
| `npm run package:linux:deb` | Build Linux DEB | `node scripts/package-linux-deb.js` [package.json:34-34]() |

Sources: [package.json:14-38](), [scripts/package-linux-deb.js:110-190](), [afterPack.js:1-38](), [build/installer.nsh:1-7]()

---

# Page: Local Inference Engines

# Local Inference Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build/local-ai/README.md
- electron/lib/localInference.js
- electron/lib/localInferenceAssets.js
- electron/lib/localInferencePaths.js
- electron/lib/localInferenceRuntime.js
- electron/lib/modelCatalog.js
- electron/lib/wan2gpModelAvailability.js
- electron/lib/wan2gpProvider.js
- electron/preload.js
- scripts/package-linux-deb.js
- scripts/stage-local-ai-binary.js
- src/lib/i18n.js
- src/lib/localInferenceClient.js
- src/lib/localModels.js
- tests/localInferenceAssets.test.js
- tests/localInferencePaths.test.js
- tests/localInferenceProgress.test.js
- tests/wan2gpModelAvailability.test.js

</details>



Open Generative AI provides a dual-engine local inference architecture within its Electron desktop application. This system allows users to generate content without relying on external cloud APIs by utilizing either a bundled C++ engine (**sd.cpp**) or a remote Gradio integration (**Wan2GP**).

## Architecture Overview

The local inference system is bridged between the Electron Main process and the Renderer via a unified IPC interface defined in `preload.js`. The frontend consumes these services through a `LocalInferenceClient` which abstracts the provider-specific logic.

### Inference Data Flow
The following diagram illustrates how a generation request travels from the UI to the specific inference backend.

**Local Inference Request Routing**
```mermaid
graph TD
    subgraph "Renderer Process"
        UI["LocalModelManager / Studio UI"] -- "params" --> LIC["localInferenceClient.js"]
    end

    subgraph "Electron Main Process (preload.js bridge)"
        LIC -- "ipcRenderer.invoke" --> IPC["IPC Main Handlers"]
        IPC -- "provider: 'sdcpp'" --> SDCPP["localInference.js (sd.cpp)"]
        IPC -- "provider: 'wan2gp'" --> WAN["wan2gpProvider.js (Wan2GP)"]
    end

    subgraph "External / OS Level"
        SDCPP -- "spawn()" --> BIN["sd-cli binary"]
        BIN -- "load" --> GGUF[".gguf / .safetensors weights"]
        WAN -- "HTTP POST" --> GRADIO["Remote Wan2GP Gradio Server"]
    end
```
**Sources:** [src/lib/localInferenceClient.js:74-82](), [electron/preload.js:3-41](), [electron/lib/localInference.js:1-6]()

---

## sd.cpp Engine

The `sd.cpp` engine is a bundled, high-performance implementation for image generation. It is specifically optimized for Apple Silicon (Metal), CUDA, and Vulkan via GGUF quantization.

### Binary and Asset Management
The application manages its own lifecycle for the `sd-cli` binary. It handles platform-specific asset resolution, permission setting, and automated downloads from GitHub releases.

*   **Path Resolution:** Paths for binaries, models, and temporary files are resolved via `resolveLocalAiPaths`, defaulting to the user's application data directory `local-ai/` [electron/lib/localInferencePaths.js:9-24]().
*   **Permissions:** On non-Windows platforms, the app explicitly sets executable permissions (0o755) on the `sd-cli` and `sd-server` binaries [electron/lib/localInference.js:181-195]().
*   **Download Logic:** A robust HTTPS downloader in `localInference.js` supports 30x redirects, range-based resuming for interrupted downloads, and automatic retries [electron/lib/localInference.js:71-146]().

### Model Catalog (sd.cpp)
The catalog includes native GGUF support for Z-Image models and standard Safetensors for SD 1.5/XL.
*   **Z-Image Turbo:** Requires auxiliary files including the `Qwen3-4B` text encoder and `FLUX VAE` [electron/lib/modelCatalog.js:5-20]().
*   **Supported Types:** `z-image`, `sd1`, and `sdxl` [electron/lib/modelCatalog.js:22-129]().

### Runtime and Progress Tracking
The `localInferenceRuntime.js` module provides utilities to parse the raw stdout from the `sd-cli` process. It uses regex patterns to extract `step X/Y` information and convert it into a normalized progress percentage [electron/lib/localInferenceRuntime.js:45-73]().

**Sources:** [electron/lib/localInference.js:27-39](), [electron/lib/modelCatalog.js:1-131](), [electron/lib/localInferenceRuntime.js:75-94]()

---

## Wan2GP Engine

`Wan2GP` acts as a remote HTTP provider. It is designed for users who run a dedicated inference server (e.g., a Linux box with a 4090 GPU) but want to use the Electron app as the creative interface.

### Gradio API Integration
Unlike `sd.cpp`, Wan2GP communicates over HTTP/HTTPS to a Gradio server. Because Gradio `api_name` strings can change between versions, the provider implements a **Probing and Mapping** strategy.

1.  **Discovery:** The engine hits `/info` or `/api` on the target URL to retrieve `named_endpoints` [electron/lib/wan2gpProvider.js:165-180]().
2.  **Fuzzy Matching:** It compares catalog aliases (e.g., `flux_dev`, `flux_1_dev`) against the server's actual registered names to resolve the correct function index [electron/lib/wan2gpProvider.js:192-225]().
3.  **Availability Probing:** Models are marked as `ready: false` in the UI if the server does not expose a matching endpoint for that specific model family [electron/lib/wan2gpModelAvailability.js:1-31]().

### Supported Wan2GP Models
| Model ID | Family | Type | Notes |
| :--- | :--- | :--- | :--- |
| `wan2gp:flux-dev` | Flux | Image | 1024px output [electron/lib/wan2gpProvider.js:27-39]() |
| `wan2gp:wan22-t2v` | Wan | Video | Text-to-Video [electron/lib/wan2gpProvider.js:55-67]() |
| `wan2gp:ltx-video` | LTX | Video | Fastest video option [electron/lib/wan2gpProvider.js:98-110]() |

**Sources:** [electron/lib/wan2gpProvider.js:1-111](), [electron/lib/wan2gpModelAvailability.js:1-33](), [src/lib/localModels.js:91-166]()

---

## Implementation Details

### IPC Bridge (localInferenceClient.js)
The `LocalInferenceClient` class provides a unified interface for the frontend. It merges the model lists from both providers and routes generation calls based on the `model.provider` field.

**Entity Mapping: Frontend to Backend**
```mermaid
classDiagram
    class LocalInferenceClient {
        +listModels()
        +generate(params)
        +cancelGeneration()
        +onProgress(callback)
    }
    class localInference_js {
        <<sdcpp>>
        +activeProcess
        +spawnBinary()
        +downloadModel()
    }
    class wan2gpProvider_js {
        <<wan2gp>>
        +fnResolutionCache
        +probe(url)
        +generate(params)
    }

    LocalInferenceClient ..> localInference_js : IPC local-ai:generate
    LocalInferenceClient ..> wan2gpProvider_js : IPC wan2gp:generate
```
**Sources:** [src/lib/localInferenceClient.js:11-105](), [electron/preload.js:3-41]()

### Key Helper Modules
*   **localInferencePaths.js:** Manages the filesystem hierarchy. It supports an environment variable override `OPEN_GENERATIVE_AI_LOCAL_AI_DIR` for portable setups [electron/lib/localInferencePaths.js:3-24]().
*   **localInferenceAssets.js:** Contains the logic for picking the correct binary architecture (e.g., `arm64` vs `x64`) based on the host platform [electron/lib/localInference.js:8-10]().
*   **localInferenceRuntime.js:** Handles parameter coercion. For example, `resolveGenerationSteps` ensures that a generation never runs with 0 steps by falling back to model defaults or a hardcoded floor of 20 [electron/lib/localInferenceRuntime.js:7-19]().

**Sources:** [electron/lib/localInferencePaths.js:1-30](), [electron/lib/localInferenceRuntime.js:1-104]()

---

# Page: Prompt Engineering Utilities

# Prompt Engineering Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/studio/src/components/CinemaStudio.jsx
- src/components/CinemaStudio.js
- src/lib/promptUtils.js
- src/styles/global.css

</details>



The `promptUtils.js` module serves as the translation layer between high-level cinematic parameters and natural language prompts. It provides the structured data and logic necessary to transform user-selected camera rigs into the descriptive strings required by generative models, specifically the `nano-banana-pro` model used in Cinema Studio.

## Overview of Prompting Strategies

The utility module categorizes prompt construction into two main approaches:
1.  **General Enhancement**: A collection of tags and quick-start presets used across the Image and Video studios to improve output quality.
2.  **Layered Cinematic Prompting**: A specialized strategy that maps physical camera properties (sensor size, lens glass, focal length, and f-stop) to descriptive language.

### Code-to-Language Mapping
The following diagram illustrates how the `CinemaStudio.js` state maps through `promptUtils.js` to create the final prompt sent to the API.

**Cinema Studio Prompt Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NP["'shot on a modular 8k digital cinema camera'"]
        LP["'using a vintage prime lens at 35mm'"]
        AP["'shallow depth of field, creamy bokeh'"]
    end

    subgraph "Code Entity Space (promptUtils.js)"
        CM["CAMERA_MAP"]
        LM["LENS_MAP"]
        FP["FOCAL_PERSPECTIVE"]
        AE["APERTURE_EFFECT"]
        BNBP["buildNanoBananaPrompt()"]
    end

    subgraph "UI State (CinemaStudio.js)"
        CS["currentSettings.camera"]
        LS["currentSettings.lens"]
        FS["currentSettings.focal"]
        AS["currentSettings.aperture"]
    end

    CS --> CM
    LS --> LM
    FS --> FP
    AS --> AE

    CM --> BNBP
    LM --> BNBP
    FP --> BNBP
    AE --> BNBP

    BNBP --> NP
    BNBP --> LP
    BNBP --> AP
```
Sources: [src/lib/promptUtils.js:19-55](), [src/components/CinemaStudio.js:12-20]()

---

## Cinematic Lookup Tables

The module exports several constant objects that translate technical camera specifications into descriptive phrases. These are consumed by the `CameraControls` component to render the UI and by the prompt builder to generate the final string.

| Table Name | Purpose | Example Mapping |
|:---|:---|:---|
| `CAMERA_MAP` | Maps UI names to sensor/body descriptions | `"Modular 8K Digital"` → `"modular 8K digital cinema camera"` |
| `LENS_MAP` | Maps lens types to glass characteristics | `"Vintage Prime"` → `"vintage prime lens"` |
| `FOCAL_PERSPECTIVE` | Maps numeric focal lengths to visual perspective | `35` → `"natural cinematic perspective"` |
| `APERTURE_EFFECT` | Maps f-stops to depth of field descriptions | `"f/1.4"` → `"shallow depth of field, creamy bokeh"` |

Sources: [src/lib/promptUtils.js:19-55](), [packages/studio/src/components/CinemaStudio.jsx:27-48]()

---

## Layered Prompting Strategy

The core logic for Cinema Studio resides in the `buildNanoBananaPrompt` function. This function implements a "layered" strategy where the user's base description is augmented with technical metadata and hardcoded quality tags.

**Prompt Construction Flow**
```mermaid
graph LR
    subgraph "Input"
        B["Base Prompt"]
    end

    subgraph "Transformation (buildNanoBananaPrompt)"
        T1["Camera Body Layer"]
        T2["Lens & Focal Layer"]
        T3["Aperture & Bokeh Layer"]
        T4["Quality & Lighting Tags"]
    end

    subgraph "Output"
        Final["Final Compiled Prompt"]
    end

    B --> T1
    T1 --> T2
    T2 --> T3
    T3 --> T4
    T4 --> Final
```

For a detailed breakdown of how these layers are concatenated and the specific quality tags used (such as "natural color science" and "8K resolution"), see [Cinema Prompt Builder](#8.1).

Sources: [src/lib/promptUtils.js:66-92](), [packages/studio/src/components/CinemaStudio.jsx:138-166]()

---

## General Utilities

Beyond cinema-specific logic, the module contains general-purpose structures for the broader application:

*   **`ENHANCE_TAGS`**: Categories of keywords (Quality, Lighting, Mood, Style) used to programmatically "enhance" simple user prompts [src/lib/promptUtils.js:1-6]().
*   **`QUICK_PROMPTS`**: A registry of preset prompts for common use cases like "Portrait", "Sci-Fi", and "Architecture", providing users with high-quality starting points [src/lib/promptUtils.js:8-17]().

---

## Child Pages

- [Cinema Prompt Builder](#8.1) — Deep dive into `buildNanoBananaPrompt`: how camera body, lens type, focal length, and aperture selections are translated into natural language prompt segments, the hardcoded quality tags, and the nano-banana-pro model contract.
- [Cinema Asset Library](#8.2) — Documents the `public/assets/cinema/` directory: the 20 WebP preview images for camera bodies, lenses, and aperture settings used by `CameraControls.js` to render visual selectors in the Cinema Studio overlay. For mapping of these assets, see `ASSET_URLS` in [packages/studio/src/components/CinemaStudio.jsx:107-129]().

---

# Page: Cinema Prompt Builder

# Cinema Prompt Builder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/studio/src/components/CinemaStudio.jsx
- src/components/CinemaStudio.js
- src/lib/promptUtils.js
- src/styles/global.css

</details>



The **Cinema Prompt Builder** is a specialized translation layer within the Cinema Studio module designed to bridge the gap between technical cinematography parameters and natural language generative AI prompts. It utilizes a structured mapping system to convert camera bodies, lens types, focal lengths, and aperture selections into descriptive segments compatible with high-end generative models like `nano-banana-pro`.

## Implementation Overview

The core logic resides in `packages/studio/src/components/CinemaStudio.jsx` [packages/studio/src/components/CinemaStudio.jsx:138-166]() (and mirrored in `src/lib/promptUtils.js` [src/lib/promptUtils.js:66-92]()), which provides the `buildNanoBananaPrompt` function. This function acts as a compiler, aggregating user selections from the UI and merging them with hardcoded quality tokens to ensure cinematic output.

### Data Flow

1.  **Selection**: The user interacts with selection controls (e.g., `ScrollColumn` or `Dropdown`) within the Cinema Studio interface [packages/studio/src/components/CinemaStudio.jsx:170-210]().
2.  **State Management**: The studio maintains state for `camera`, `lens`, `focalLength`, and `aperture` [packages/studio/src/components/CinemaStudio.jsx:133-136]().
3.  **Compilation**: When a generation is triggered, `buildNanoBananaPrompt` is called with these state values [packages/studio/src/components/CinemaStudio.jsx:138-144]().
4.  **Translation**: Technical keys are looked up in `CAMERA_MAP`, `LENS_MAP`, `FOCAL_PERSPECTIVE`, and `APERTURE_EFFECT` [packages/studio/src/components/CinemaStudio.jsx:27-105]().
5.  **Submission**: The resulting natural language string is passed to `generateImage` to be processed by the backend [packages/studio/src/components/CinemaStudio.jsx:4]().

### Component Relationship Diagram

This diagram illustrates how the UI components interact with the prompt utility functions and lookup maps.

**Cinema Studio Logic Flow**
```mermaid
graph TD
    subgraph "UI_Space" ["UI Space (packages/studio/src/components/)"]
        CS["CinemaStudio.jsx"]
        SC["ScrollColumn"]
        DD["Dropdown"]
    end

    subgraph "Logic_Space" ["Logic Space (packages/studio/src/components/CinemaStudio.jsx)"]
        BNBP["buildNanoBananaPrompt()"]
        CM["CAMERA_MAP"]
        LM["LENS_MAP"]
        FP["FOCAL_PERSPECTIVE"]
        AE["APERTURE_EFFECT"]
    end

    CS -- "manages_state" --> SC
    CS -- "manages_state" --> DD
    SC -- "onChange" --> CS
    CS -- "calls_with_selections" --> BNBP
    BNBP -- "lookups" --> CM
    BNBP -- "lookups" --> LM
    BNBP -- "lookups" --> FP
    BNBP -- "lookups" --> AE
    BNBP -- "returns_string" --> CS
```
Sources: [packages/studio/src/components/CinemaStudio.jsx:138-166](), [packages/studio/src/components/CinemaStudio.jsx:214-220]()

---

## Translation Mappings

The system uses four primary lookup tables to translate technical UI labels into descriptive prompt fragments.

### 1. Camera Bodies (`CAMERA_MAP`)
Maps commercial/technical camera names to descriptive strings that emphasize the medium (film vs. digital) and sensor type.
[packages/studio/src/components/CinemaStudio.jsx:27-34]()

| UI Label | Prompt Fragment |
| :--- | :--- |
| "Modular 8K Digital" | "modular 8K digital cinema camera" |
| "Grand Format 70mm Film" | "grand format 70mm film camera" |
| "Studio Digital S35" | "Super 35 studio digital camera" |

### 2. Lens Characteristics (`LENS_MAP`)
Maps lens types to specific optical qualities, including vintage artifacts and specialized effects.
[packages/studio/src/components/CinemaStudio.jsx:36-48]()

| UI Label | Prompt Fragment |
| :--- | :--- |
| "Creative Tilt Lens" | "creative tilt lens effect" |
| "70s Cinema Prime" | "1970s cinema prime lens" |
| "Swirl Bokeh Portrait" | "swirl bokeh portrait lens" |
| "Halation Diffusion" | "halation diffusion filter" |

### 3. Focal Length and Perspective (`FOCAL_PERSPECTIVE`)
Translates millimeter values into the psychological or physical perspective they provide.
[packages/studio/src/components/CinemaStudio.jsx:92-99]()

| Focal Length (mm) | Perspective Description |
| :--- | :--- |
| 8 | "ultra-wide perspective" |
| 35 | "natural cinematic perspective" |
| 85 | "classic portrait perspective" |

### 4. Aperture and Depth of Field (`APERTURE_EFFECT`)
Translates f-stop values into descriptions of the background blur and focus depth.
[packages/studio/src/components/CinemaStudio.jsx:101-105]()

| Aperture | Effect Description |
| :--- | :--- |
| "f/1.4" | "shallow depth of field, creamy bokeh" |
| "f/11" | "deep focus clarity, sharp foreground to background" |

---

## Prompt Construction Logic

The `buildNanoBananaPrompt` function follows a strict "layered" approach to string concatenation. It ensures that the base user prompt is always primary, followed by the technical specifications.

### The buildNanoBananaPrompt Function
[packages/studio/src/components/CinemaStudio.jsx:138-166]()

The function constructs the prompt using the following sequence:
1.  **Base Prompt**: The user's original text input.
2.  **Camera**: `shot on a [cameraDesc]` [packages/studio/src/components/CinemaStudio.jsx:156]()
3.  **Lens & Focal**: `using a [lensDesc] at [focalLength]mm ([perspective])` [packages/studio/src/components/CinemaStudio.jsx:157]()
4.  **Aperture**: `aperture [aperture]` followed by `depthEffect` [packages/studio/src/components/CinemaStudio.jsx:158-159]()
5.  **Global Quality Tags**: Hardcoded constants to enforce high-fidelity output.

### Hardcoded Quality Tags
To maintain consistency across different user inputs, the following tags are appended to every cinematic generation:
*   `cinematic lighting` [packages/studio/src/components/CinemaStudio.jsx:160]()
*   `natural color science` [packages/studio/src/components/CinemaStudio.jsx:161]()
*   `high dynamic range` [packages/studio/src/components/CinemaStudio.jsx:162]()
*   `professional photography`, `ultra-detailed`, `8K resolution` [packages/studio/src/components/CinemaStudio.jsx:149-153]()

### Prompt Construction Diagram

**Prompt Layering Architecture**
```mermaid
graph LR
    subgraph "Input_Layer" ["Input Layer"]
        BP["basePrompt"]
    end

    subgraph "Translation_Layer" ["Translation Layer"]
        direction TB
        C["cameraDesc"]
        L["lensDesc + focalLength"]
        A["aperture + depthEffect"]
    end

    subgraph "Hardcoded_Layer" ["Hardcoded Layer"]
        QT["qualityTags (8K, ultra-detailed)"]
        LS["Lighting & Color Science"]
    end

    BP --> JOIN["parts.filter().join(', ')"]
    C --> JOIN
    L --> JOIN
    A --> JOIN
    QT --> JOIN
    LS --> JOIN

    JOIN --> FINAL["Final Prompt String"]
```
Sources: [packages/studio/src/components/CinemaStudio.jsx:154-165]()

---

## Visual Asset Mapping

The Cinema Studio visualizes these technical choices using a dedicated asset library located in `public/assets/cinema/`. Each configuration key maps directly to a `.webp` preview image defined in the `ASSET_URLS` constant.

[packages/studio/src/components/CinemaStudio.jsx:107-129]()

| Parameter | Asset Mapping Example | File Path |
| :--- | :--- | :--- |
| Camera | "Modular 8K Digital" | `/assets/cinema/modular_8k_digital.webp` |
| Lens | "70s Cinema Prime" | `/assets/cinema/70s_cinema_prime.webp` |
| Aperture | "f/1.4" | `/assets/cinema/f_1_4.webp` |

These assets are utilized by UI components to provide visual feedback during the selection process, ensuring the user understands the aesthetic impact of technical choices like "Swirl Bokeh" or "Anamorphic" lenses.

Sources: [packages/studio/src/components/CinemaStudio.jsx:107-129](), [src/components/CinemaStudio.js:63-70]()

---

# Page: Cinema Asset Library

# Cinema Asset Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- build/linux/apparmor.profile
- public/assets/cinema/70s_cinema_prime.webp
- public/assets/cinema/classic_16mm_film.webp
- public/assets/cinema/classic_anamorphic.webp
- public/assets/cinema/extreme_macro.webp
- public/assets/cinema/f_11.webp
- public/assets/cinema/f_1_4.webp
- src/components/CameraControls.js

</details>



The Cinema Asset Library is a specialized collection of visual assets located in the `public/assets/cinema/` directory. These assets consist of high-quality WebP preview images that serve as visual representations for camera bodies, lenses, and aperture settings within the Cinema Studio module.

## Purpose and Scope
The primary purpose of this library is to provide immediate visual feedback to the user when configuring a virtual camera rig. These previews are rendered within the `CameraControls.js` overlay, allowing users to intuitively select cinematic parameters that are subsequently translated into natural language prompt modifiers for generative models.

## Implementation Details

### Asset Mapping
The `CameraControls.js` component maintains a central mapping object, `ASSET_URLS`, which associates human-readable parameter names with their corresponding file paths in the public directory [src/components/CameraControls.js:4-30]().

| Category | Item Name | Asset Path |
| :--- | :--- | :--- |
| **Camera** | Modular 8K Digital | `./assets/cinema/modular_8k_digital.webp` |
| **Camera** | Full-Frame Cine Digital | `./assets/cinema/full_frame_cine_digital.webp` |
| **Camera** | Grand Format 70mm Film | `./assets/cinema/grand_format_70mm_film.webp` |
| **Camera** | Studio Digital S35 | `./assets/cinema/studio_digital_s35.webp` |
| **Camera** | Classic 16mm Film | `./assets/cinema/classic_16mm_film.webp` |
| **Camera** | Premium Large Format Digital | `./assets/cinema/premium_large_format_digital.webp` |
| **Lens** | Creative Tilt Lens | `./assets/cinema/creative_tilt_lens.webp` |
| **Lens** | Compact Anamorphic | `./assets/cinema/compact_anamorphic.webp` |
| **Lens** | Extreme Macro | `./assets/cinema/extreme_macro.webp` |
| **Lens** | 70s Cinema Prime | `./assets/cinema/70s_cinema_prime.webp` |
| **Lens** | Classic Anamorphic | `./assets/cinema/classic_anamorphic.webp` |
| **Lens** | Premium Modern Prime | `./assets/cinema/premium_modern_prime.webp` |
| **Lens** | Warm Cinema Prime | `./assets/cinema/warm_cinema_prime.webp` |
| **Lens** | Swirl Bokeh Portrait | `./assets/cinema/swirl_bokeh_portrait.webp` |
| **Lens** | Vintage Prime | `./assets/cinema/vintage_prime.webp` |
| **Lens** | Halation Diffusion | `./assets/cinema/halation_diffusion.webp` |
| **Lens** | Clinical Sharp Prime | `./assets/cinema/clinical_sharp_prime.webp` |
| **Aperture** | f/1.4 | `./assets/cinema/f_1_4.webp` |
| **Aperture** | f/4 | `./assets/cinema/f_4.webp` |
| **Aperture** | f/11 | `./assets/cinema/f_11.webp` |

**Sources:** [src/components/CameraControls.js:4-30]()

### Visual Selection Logic
The `CameraControls` function dynamically generates the UI by iterating through the keys of configuration maps imported from `promptUtils.js` [src/components/CameraControls.js:2-2](). For each item, it attempts to retrieve a preview image from the `ASSET_URLS` object [src/components/CameraControls.js:120-120]().

1.  **Image Rendering**: If a matching URL exists, an `<img>` element is created with `object-cover` styling to fill the selection thumbnail [src/components/CameraControls.js:127-130]().
2.  **Fallback Rendering**: If no image is found (specifically for numeric `focal` length items), the system renders the raw text value [src/components/CameraControls.js:131-136](). Otherwise, it provides a generic dot fallback [src/components/CameraControls.js:137-140]().

**Sources:** [src/components/CameraControls.js:112-155]()

## Data Flow: Asset to Prompt

The following diagram illustrates how a selection in the UI (linked to a physical asset) transitions from a visual entity to a code-processed prompt segment.

**Visual to Prompt Entity Mapping**
```mermaid
graph TD
    subgraph "UI / Asset Space"
        A["User Selection (e.g. 'Classic 16mm Film')"]
        B["ASSET_URLS Lookup"]
        C["public/assets/cinema/classic_16mm_film.webp"]
    end

    subgraph "Code Logic (CameraControls.js)"
        D["state.camera"]
        E["updateState()"]
    end

    subgraph "Prompt Space (promptUtils.js)"
        F["CAMERA_MAP"]
        G["buildNanoBananaPrompt()"]
        H["Natural Language Segment"]
    end

    A --> B
    B --> C
    A --> D
    D --> E
    E -- "onChange(state)" --> G
    G -- "Look up key in" --> F
    F --> H
```
**Sources:** [src/components/CameraControls.js:38-48](), [src/components/CameraControls.js:120-130](), [src/lib/promptUtils.js:2-2]()

## Component Integration

The assets are integrated into a "scroll-to-select" interface. The `createColumn` function builds a vertical carousel where the assets are displayed within a glassmorphic container [src/components/CameraControls.js:50-56]().

### Interaction Model
*   **Snap Alignment**: Items use `snap-center` to ensure the selected asset is always perfectly aligned in the middle of the selector [src/components/CameraControls.js:116-116]().
*   **Visual States**: Active assets are emphasized, while non-centered assets are de-emphasized using `opacity-30`, `scale-75`, and `blur-[1px]` [src/components/CameraControls.js:117-118]().
*   **Drag Support**: The library supports mouse-based dragging via `mousedown`, `mouseleave`, `mouseup`, and `mousemove` listeners to scroll through the asset list [src/components/CameraControls.js:83-110]().

**Sources:** [src/components/CameraControls.js:50-110]()

## Asset Technical Specifications
The assets are stored in **WebP** format to optimize loading times and reduce bundle size within the Studio environment [public/assets/cinema/f_11.webp:1-2](), [public/assets/cinema/f_1_4.webp:1-2]().

**Asset Architecture**
```mermaid
graph LR
    subgraph "Directory: public/assets/cinema/"
        W1["modular_8k_digital.webp"]
        W2["classic_16mm_film.webp"]
        W3["f_1_4.webp"]
        W4["swirl_bokeh_portrait.webp"]
    end

    subgraph "CameraControls.js Entity Mapping"
        AC["ASSET_URLS Object"]
    end

    W1 --> AC
    W2 --> AC
    W3 --> AC
    W4 --> AC

    AC -->|"render in"| UI["Camera Selector UI"]
```
**Sources:** [src/components/CameraControls.js:4-30](), [public/assets/cinema/classic_16mm_film.webp:1-2](), [public/assets/cinema/f_1_4.webp:1-2]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- components/StandaloneShell.js
- docs/assets/video-23-thumbnail-v2.png
- docs/assets/video-23-thumbnail.png
- electron/lib/localInference.js
- electron/lib/localInferenceRuntime.js
- models_dump.json
- packages/studio/src/components/WorkflowStudio.jsx
- packages/studio/src/components/WorkflowUI.jsx
- packages/studio/src/models.js
- packages/studio/src/muapi.js
- scripts/test_minimax_provider.js
- src/components/VideoStudio.js
- src/lib/models.js
- src/lib/muapi.js
- src/lib/pendingJobs.js
- tests/localInferenceProgress.test.js

</details>



This page provides definitions for codebase-specific terminology, architectural patterns, and domain concepts used within the Open Generative AI project. It serves as a reference for engineers to understand how abstract generative AI concepts are mapped to specific implementation details in the code.

## Core System Concepts

### BYOK (Bring Your Own Key)
The application follows a "Bring Your Own Key" architecture. It does not provide centralized compute; instead, it acts as a sophisticated frontend client for the [Muapi.ai](https://muapi.ai) API. Users provide their own API key, which is stored in the browser's `localStorage` and used for all authenticated requests [packages/studio/src/muapi.js:10-15]().

### The Studio Pattern
A "Studio" is a top-level functional module (Image, Video, Lip Sync, Cinema, etc.). Each studio encapsulates its own state, model selection logic, and specialized UI controls while sharing a common communication client (`MuapiClient` or `muapi.js` exports) [packages/studio/src/muapi.js:1-61](). Studios are dynamically loaded and managed by the shell [components/StandaloneShell.js:6-11]().

### Two-Step Generation Lifecycle
Because generative AI tasks are long-running, the system uses an asynchronous "Submit-then-Poll" pattern:
1.  **Submit**: A POST request is sent to a specific model endpoint (e.g., `/api/v1/flux-dev-image`). The API returns a `request_id` [packages/studio/src/muapi.js:42-56]().
2.  **Poll**: The client calls the results endpoint (e.g., `/api/v1/predictions/{id}/result`) until the status is `completed`, `succeeded`, or `success` [packages/studio/src/muapi.js:17-40]().

### Dual Mode (Cloud vs. Local)
The application supports both cloud-based generation via Muapi and local inference in the desktop app.
*   **Cloud Mode**: Uses `MuapiClient` to proxy requests through Next.js routes to `api.muapi.ai` [packages/studio/src/muapi.js:6-9]().
*   **Local Mode**: Uses `localAI` (IPC bridge to `sd.cpp`) or `Wan2GP` (local Gradio server) [src/components/VideoStudio.js:7-8]().

## Technical Terms & Abbreviations

| Term | Definition | Implementation Reference |
| :--- | :--- | :--- |
| **T2I / I2I** | Text-to-Image and Image-to-Image. | `t2iModels` [packages/studio/src/models.js:2](), `generateI2I` [packages/studio/src/muapi.js:82]() |
| **T2V / I2V / V2V** | Text-to-Video, Image-to-Video, and Video-to-Video. | `generateVideo` [packages/studio/src/muapi.js:105](), `generateI2V` [packages/studio/src/muapi.js:122](), `processV2V` [packages/studio/src/muapi.js:161]() |
| **LoRA** | Low-Rank Adaptation. Modifies base models for specific styles. | `flux-dev-lora` entry [packages/studio/src/models.js:89]() |
| **FLF** | First-Last Frame. A video model input style requiring two reference images. | `lastImageField` logic in `generateI2V` [packages/studio/src/muapi.js:139-149]() |
| **Wan2GP** | A local inference engine for Wan 3.0 models. | `isWan2gpModelId` and `adaptLocalToVideoEntry` [src/components/VideoStudio.js:8-20]() |
| **sd.cpp** | Bundled binary for local Stable Diffusion inference on desktop. | `electron/lib/localInference.js` [electron/lib/localInference.js:41-43]() |
| **ASAR** | Electron Archive format. Binaries must be unpacked from this to execute. | `getBundledBinaryResourceDir` [electron/lib/localInference.js:8-10]() |
| **scopedPersistKey** | Key used to store studio-specific UI state in `localStorage`. | Used across Studio modules for state persistence. |
| **agentSlug** | Unique identifier for a conversational AI agent. | Used in `AgentStudio` routing [components/StandaloneShell.js:134-145]() |

## Domain Mapping Diagrams

### Natural Language to Code Entity: Local vs Cloud Routing
This diagram bridges the user's choice of model to the specific execution path (Local binary vs Cloud API).

**Title: Model Execution Routing**
```mermaid
graph TD
  subgraph "Natural Language Space"
    A["'Generate Video with Wan 3.0'"] -- "User Selects Model" --> B["VideoStudio UI"]
  end

  subgraph "Code Entity Space"
    B -- "Check Availability" --> C["isLocalAIAvailable()"]
    C -- "If Local" --> D["localInferenceClient.js"]
    D -- "IPC to Main" --> E["electron/lib/localInference.js"]
    E -- "Execute" --> F["sd-cli / sd-server binary"]
    
    C -- "If Cloud" --> G["MuapiClient / muapi.js"]
    G -- "Fetch" --> H["/api/v1/predictions"]
    H -- "Proxy" --> I["api.muapi.ai"]
  end
```
**Sources:** [src/components/VideoStudio.js:7-33](), [packages/studio/src/muapi.js:6-10](), [electron/lib/localInference.js:1-45]()

### Natural Language to Code Entity: Workflow Execution
Associates visual node-based concepts with the internal Muapi workflow engine.

**Title: Workflow Execution Flow**
```mermaid
graph LR
  subgraph "User UI (WorkflowBuilder)"
    A["'Connect T2I Node to Upscaler'"]
  end

  subgraph "Code Entity Space"
    A -- "Save Graph" --> B["WorkflowStudio.jsx"]
    B -- "Call" --> C["muapi.js: executeWorkflow()"]
    C -- "POST" --> D["/api/workflow/execute"]
    D -- "Polling" --> E["pollForResult()"]
    E -- "Output" --> F["WorkflowUI.jsx Display"]
  end
```
**Sources:** [packages/studio/src/components/WorkflowStudio.jsx:9-16](), [packages/studio/src/components/WorkflowUI.jsx:25-35](), [packages/studio/src/muapi.js:9]()

## Model Input Schema Definitions

The system uses a standardized schema in `packages/studio/src/models.js` to describe model capabilities.

| Field | Type | Description |
| :--- | :--- | :--- |
| `type` | `string` | Data type for API (e.g., `int`, `string`, `array`) [packages/studio/src/models.js:57, 110](). |
| `enum` | `Array` | Allowed values for dropdowns (e.g., Aspect Ratios) [packages/studio/src/models.js:18-29](). |
| `minValue` / `maxValue` | `number` | Numeric bounds for sliders [packages/studio/src/models.js:60-61](). |
| `imageField` | `string` | The specific payload key for images (e.g., `image_url`) [packages/studio/src/muapi.js:87](). |
| `isEdit` | `boolean` | Flag indicating if a parameter is editable in the UI [packages/studio/src/models.js:143](). |

**Sources:** [packages/studio/src/models.js:1-170](), [packages/studio/src/muapi.js:82-103]()

## Codebase Structure Glossary

*   **`packages/studio`**: The shared React component library for all AI studios [components/StandaloneShell.js:6]().
*   **`Vibe-Workflow`**: Submodule/Package for the node-based visual pipeline builder [README.md:78]().
*   **`Zen Mode`**: A UI state that hides the sidebar/header for focused work [components/StandaloneShell.js:130-136]().
*   **`Recast`**: Domain term for character/body swapping workflows [packages/studio/src/muapi.js:183]().
*   **`Clipping`**: AI-driven highlight extraction from long-form video [packages/studio/src/muapi.js:192]().
*   **`PromptComposer`**: The standardized bottom-bar input system for all studios [src/components/VideoStudio.js:112-117]().

**Sources:** [README.md:1-81](), [components/StandaloneShell.js:1-179](), [packages/studio/src/muapi.js:1-200]()