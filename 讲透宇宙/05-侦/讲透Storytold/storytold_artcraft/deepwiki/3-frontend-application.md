<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/artcraft · page 3 Frontend Application · fetched 2026-11-16 -->

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/rules/code-style.md](.claude/rules/code-style.md)

</details>



The frontend application of ArtCraft serves as the primary graphical interface for artists, creators, and developers interacting with the ArtCraft desktop environment. Built as an Nx monorepo utilizing React, Vite, Zustand, Tailwind CSS, and Three.js, the frontend resides entirely within the `frontend/` workspace [.claude/rules/code-style.md:89-90]. It combines an application shell (`frontend/apps/artcraft`) with a rich suite of modular component and service libraries (`frontend/libs/`) that communicate with the Tauri desktop core and remote backend services via typed IPC commands and API clients.

Sources:
- [.claude/rules/code-style.md:87-92]()

```mermaid
graph TD
    A["FrontendWorkspace"] --> B["ShellApp[frontend/apps/artcraft]"]
    A --> C["SharedLibraries[frontend/libs]"]
    B --> D["ThreeJsViewer"]
    B --> E["PagedrawCanvas"]
    B --> F["PromptBoxUI"]
    C --> G["ApiClients[libs/api]"]
    C --> H["StateStores[libs/state]"]
    C --> I["TauriBridges[libs/tauri-api]"]
    
    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 3.1: Frontend Architecture Overview bridging monorepo modules to application subsystems.*

Sources:
- [.claude/rules/code-style.md:87-92]()

---

## 3.1 3D Scene Editor

The 3D Scene Editor provides a Three.js-based 3D viewer and page/scene composition environment within the frontend shell. It handles complex scene graphs, interactive camera controls, camera-settings modals, actor and asset placement, and direct handoffs from 3D scene renders to generation pipelines. 

For details, see [3D Scene Editor](#3.1).

Sources:
- [.claude/rules/code-style.md:87-92]()

---

## 3.2 2D Canvas & Moodboard Editors

The 2D composition layer features the pagedraw canvas and moodboard components. These modules manage freeform visual layouts, reference imagery collection, layer manipulations, and integrated file-uploader flows designed to feed visual context into generative models.

For details, see [2D Canvas & Moodboard Editors](#3.2).

Sources:
- [.claude/rules/code-style.md:87-92]()

---

## 3.3 Generation Interfaces

Generation interfaces orchestrate prompt creation and parameter tuning across multiple modalities (text-to-image, image-to-video, and audio). They encompass promptbox component structures, reference inputs, advanced parameter controls, and real-time generation-list progress UI tracking task execution.

For details, see [Generation Interfaces](#3.3).

Sources:
- [.claude/rules/code-style.md:87-92]()

---

## 3.4 Media Gallery & Management

Media management tools handle the organization, caching, and local storage of generated assets. The subsystem includes gallery modals, lightbox viewers, media file categorization, and caching layers that bridge local file storage with remote assets.

For details, see [Media Gallery & Management](#3.4).

Sources:
- [.claude/rules/code-style.md:87-92]()

---

## 3.5 Model & Provider Selection

The model and provider selection subsystem empowers users to configure their own provider accounts, manage billing credentials, and select specific generative models. It integrates `libs/model-list` and `api-enums` metadata to drive dynamic model selection UI and provider setup modals.

For details, see [Model & Provider Selection](#3.5).

Sources:
- [.claude/rules/code-style.md:87-92]()

---

## 3.6 Video Editor & VFX

The video editor provides timeline-based multi-clip arrangement, audio playback via soundboard components, and a specialized VFX library for post-generation editing and visual effects application.

For details, see [Video Editor & VFX](#3.6).

Sources:
- [.claude/rules/code-style.md:87-92]()

---

## 3.7 Frontend Libraries & State

The shared library layer houses foundational utilities supporting the application shell. This includes API and `api-enums` clients, Zustand state stores, analytics integration, icon sets, markdown content renderers, the omni-gen pipeline, and Tauri bridges (`tauri-api`, `tauri-events`, `tauri-utils`), alongside testing and performance tooling configurations.

For details, see [Frontend Libraries & State](#3.7).

Sources:
- [.claude/rules/code-style.md:87-92]()

---

