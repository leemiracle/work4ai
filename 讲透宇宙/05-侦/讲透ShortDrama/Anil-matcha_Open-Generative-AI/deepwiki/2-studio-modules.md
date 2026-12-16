<!-- source: DeepWiki mcp.deepwiki.com · repo Anil-matcha/Open-Generative-AI · page 2 Studio Modules · fetched 2026-11-12 -->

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

