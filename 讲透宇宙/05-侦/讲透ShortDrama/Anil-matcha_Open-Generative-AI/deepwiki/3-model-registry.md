<!-- source: DeepWiki mcp.deepwiki.com · repo Anil-matcha/Open-Generative-AI · page 3 Model Registry · fetched 2026-11-12 -->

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

