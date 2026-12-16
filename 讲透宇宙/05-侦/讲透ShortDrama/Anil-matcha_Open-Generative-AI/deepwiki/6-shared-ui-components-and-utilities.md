<!-- source: DeepWiki mcp.deepwiki.com · repo Anil-matcha/Open-Generative-AI · page 6 Shared UI Components and Utilities · fetched 2026-11-12 -->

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

