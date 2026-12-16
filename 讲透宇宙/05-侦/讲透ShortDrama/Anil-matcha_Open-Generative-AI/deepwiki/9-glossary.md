<!-- source: DeepWiki mcp.deepwiki.com · repo Anil-matcha/Open-Generative-AI · page 9 Glossary · fetched 2026-11-12 -->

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