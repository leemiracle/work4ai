<!-- source: DeepWiki mcp.deepwiki.com · repo invoke-ai/InvokeAI · page 12 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/coordination.md](.agents/coordination.md)
- [.agents/evaluation.md](.agents/evaluation.md)
- [AGENTS.md](AGENTS.md)
- [docs/src/content/docs/Users Guide/03.Models/02.model-families.mdx](docs/src/content/docs/Users Guide/03.Models/02.model-families.mdx)
- [docs/src/content/docs/Users Guide/03.Models/Local Models/anima.mdx](docs/src/content/docs/Users Guide/03.Models/Local Models/anima.mdx)
- [docs/src/content/docs/Users Guide/03.Models/Local Models/flux-1.mdx](docs/src/content/docs/Users Guide/03.Models/Local Models/flux-1.mdx)
- [docs/src/content/docs/configuration/Optimization/fp8-storage.mdx](docs/src/content/docs/configuration/Optimization/fp8-storage.mdx)
- [invokeai/app/AGENTS.md](invokeai/app/AGENTS.md)
- [invokeai/backend/model_manager/configs/lora.py](invokeai/backend/model_manager/configs/lora.py)
- [invokeai/backend/patches/lora_conversions/anima_lora_constants.py](invokeai/backend/patches/lora_conversions/anima_lora_constants.py)
- [invokeai/backend/quantization/fp8_scaled.py](invokeai/backend/quantization/fp8_scaled.py)
- [invokeai/frontend/webv2/AGENTS.md](invokeai/frontend/webv2/AGENTS.md)
- [invokeai/frontend/webv2/ARCHITECTURE.md](invokeai/frontend/webv2/ARCHITECTURE.md)
- [invokeai/frontend/webv2/VERIFICATION.md](invokeai/frontend/webv2/VERIFICATION.md)
- [invokeai/frontend/webv2/package.json](invokeai/frontend/webv2/package.json)
- [invokeai/frontend/webv2/performance/README.md](invokeai/frontend/webv2/performance/README.md)
- [invokeai/frontend/webv2/scripts/guidance-links.test.mjs](invokeai/frontend/webv2/scripts/guidance-links.test.mjs)
- [invokeai/frontend/webv2/src/architecture/dependencyPolicy.test.ts](invokeai/frontend/webv2/src/architecture/dependencyPolicy.test.ts)
- [invokeai/frontend/webv2/src/features/generation/core/__snapshots__/generateGraphNodeTypes.json](invokeai/frontend/webv2/src/features/generation/core/__snapshots__/generateGraphNodeTypes.json)
- [invokeai/frontend/webv2/src/features/generation/core/baseGenerationPolicies.test.ts](invokeai/frontend/webv2/src/features/generation/core/baseGenerationPolicies.test.ts)
- [invokeai/frontend/webv2/src/features/generation/core/baseGenerationPolicies.ts](invokeai/frontend/webv2/src/features/generation/core/baseGenerationPolicies.ts)
- [invokeai/frontend/webv2/src/features/generation/core/canvas/compileCanvasGraph.test.ts](invokeai/frontend/webv2/src/features/generation/core/canvas/compileCanvasGraph.test.ts)
- [invokeai/frontend/webv2/src/features/generation/core/graph.test.ts](invokeai/frontend/webv2/src/features/generation/core/graph.test.ts)
- [invokeai/frontend/webv2/src/features/generation/core/graph.ts](invokeai/frontend/webv2/src/features/generation/core/graph.ts)
- [invokeai/frontend/webv2/src/features/generation/core/settings.test.ts](invokeai/frontend/webv2/src/features/generation/core/settings.test.ts)
- [invokeai/frontend/webv2/src/features/generation/core/settings.ts](invokeai/frontend/webv2/src/features/generation/core/settings.ts)
- [invokeai/frontend/webv2/src/features/generation/ui/GenerateSettingsForm.browser.test.tsx](invokeai/frontend/webv2/src/features/generation/ui/GenerateSettingsForm.browser.test.tsx)
- [tests/backend/model_manager/configs/test_anima_diffusers_lora_config.py](tests/backend/model_manager/configs/test_anima_diffusers_lora_config.py)
- [tests/backend/model_manager/configs/test_ltx2_lora_probe_independence.py](tests/backend/model_manager/configs/test_ltx2_lora_probe_independence.py)
- [tests/backend/model_manager/configs/test_sd3_lora_probe_independence.py](tests/backend/model_manager/configs/test_sd3_lora_probe_independence.py)
- [tests/backend/model_manager/load/test_scaled_fp8_fold_axis.py](tests/backend/model_manager/load/test_scaled_fp8_fold_axis.py)
- [tests/backend/quantization/test_fp8_scaled.py](tests/backend/quantization/test_fp8_scaled.py)

</details>



## Purpose and Scope

This wiki page provides formal technical definitions for InvokeAI-specific terms, architectural concepts, quantization formats, and generation parameters. Each entry details its role within the codebase, key classes or functions, and data flow across the FastAPI backend and React 19 frontend (`webv2`).

---

## 1. Execution & Graph Runtime

### Invocation
An **Invocation** represents an atomic unit of execution in the backend graph runtime (e.g., VAE encoding, denoising step, prompt parsing). Invocations subclass `BaseInvocation` and are registered in the node dispatch registry.
- **Code Reference**: `invokeai/backend/invoke_api/` (invocation definitions and runner bindings).

### Graph Contract
A **Graph Contract** (`BackendGraphContract`) defines the structural schema of nodes and directed edges transmitted from the frontend to the backend execution queue [invokeai/frontend/webv2/src/features/generation/core/graph.ts:1-7](). It specifies how data flows between invocations during graph compilation [invokeai/frontend/webv2/src/features/generation/core/canvas/compileCanvasGraph.test.ts:1-25]().

### Session Queue
The **Session Queue** manages the persistence, ordering, and execution lifecycle of graph sessions. It handles cancellation, batch iteration, and dispatching executable sessions to the session processor worker.

### Trusted Routes
**Trusted Routes** are FastAPI backend endpoints secured by internal auth guards or administrative privileges, isolating sensitive model management and system configuration routines from unverified client contexts [invokeai/frontend/webv2/ARCHITECTURE.md:25-42]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Generation Request"] --> B["Graph Compilation"]
        B --> C["Session Execution"]
    end
    subgraph "Code Entity Space"
        D["compileGenerateGraph()"] --> E["BackendGraphContract"]
        E --> F["SessionQueue.enqueue_session()"]
        F --> G["SessionProcessorWorker"]
    end
    A --> D
    B --> E
    C --> F
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [invokeai/frontend/webv2/src/features/generation/core/graph.ts:1-68](), [invokeai/frontend/webv2/ARCHITECTURE.md:25-42]()*

---

## 2. Model Management & Architectures

### ModelOnDisk
`ModelOnDisk` is the core backend abstraction representing a model artifact stored on the local file system. It provides lazy loading utilities, metadata extraction, and safe state-dictionary loading hooks [invokeai/backend/model_manager/configs/lora.py:33-33]().

### ModelConfigFactory
`ModelConfigFactory` instantiates architecture-specific configuration models (such as `MainModelConfig`, `LoraModelDefaultSettings`) by probing file headers, directory structures, and taxonomy types [invokeai/backend/model_manager/configs/lora.py:121-154]().

### GGUF
**GGUF** (Grand Unified Universal Format) is a single-file quantization format originating from the llama.cpp ecosystem. Weights remain packed in memory and are unpacked layer-by-layer during execution. Supported for SD 3, FLUX, Z-Image, Wan, and various text encoders [docs/src/content/docs/Users Guide/03.Models/02.model-families.mdx:47-47]().

### NVFP4
**NVFP4** is a 4-bit floating-point quantization format based on NVIDIA's scaling specifications. Weights are unpacked per-layer during the forward pass, enabling low-memory execution without requiring specialised hardware primitives [docs/src/content/docs/Users Guide/03.Models/02.model-families.mdx:52-52]().

### MXFP8
**MXFP8** is an OCP Microscaling format storing 8-bit floating-point values with one block-wise exponent scale per 32 weights [docs/src/content/docs/Users Guide/03.Models/02.model-families.mdx:54-54](). In InvokeAI, MXFP8 checkpoints are unpacked at load time to prevent underflow unless explicitly handled by architecture-specific loaders [docs/src/content/docs/Users Guide/03.Models/02.model-families.mdx:54-54]().

### int8_convrot
`int8_convrot` refers to quantized model weights stored in 8-bit integer format with rotation applied to convolutional layers (originating from ComfyUI repackages) [docs/src/content/docs/Users Guide/03.Models/02.model-families.mdx:50-50](). These layers run in int8 across all devices including Apple Silicon without auxiliary configuration steps [docs/src/content/docs/Users Guide/03.Models/02.model-families.mdx:50-50]().

### FP8 Storage / Compute
- **FP8 Storage**: A per-model optimization setting that halves VRAM usage by storing full-precision model weights as `float8_e4m3fn` on the GPU, casting them to compute precision (FP16/BF16) just before execution [docs/src/content/docs/configuration/Optimization/fp8-storage.mdx:11-17]().
- **FP8 Compute**: Utilizes native hardware FP8 tensor cores to accelerate matrix multiplications where supported.

### Expert Swapper
The **Expert Swapper** is a memory management utility used in Mixture-of-Experts (MoE) video models (such as Wan 2.2) to swap dual-expert network weights dynamically between system RAM and VRAM during temporal generation loops.

### Starter Models
**Starter Models** are curated catalogs of pre-validated HuggingFace repository IDs and configurations integrated into the Model Manager UI to facilitate one-click installation of core architectures and their dependencies [docs/src/content/docs/Users Guide/03.Models/Local Models/flux-1.mdx:46-56]().

---

## 3. Patching & Adaptation

### LyCORIS
**LyCORIS** (LOHA, LOCRE, LoKr, etc.) represents advanced LoRA decomposition and alternative parameter-efficient fine-tuning architectures supported via the backend layer patcher and conversion registry [invokeai/backend/model_manager/configs/lora.py:73-73]().

### DoRA
**DoRA** (Weight-Decomposed Low-Rank Adaptation) decomposes weight updates into magnitude and direction components, allowing fine-grained adaptation that matches full fine-tuning capacity while operating within low-rank constraints.

### Working Memory Estimator
The **Working Memory Estimator** is a calibration framework that calculates peak VRAM and RAM consumption for selected models, component combinations, and resolutions before graph execution begins, preventing out-of-memory crashes.

---

## 4. Frontend Architecture & Workbench

### Widget
A **Widget** is a self-contained, atomic UI component within the `webv2` React application (e.g., aspect ratio picker, upscale control) that encapsulates domain inputs and local component state.

### Workbench
The **Workbench** (`workbench/`) is the top-level project aggregate module group that controls layout presets, multi-panel window management, toolbars, and the overarching workspace shell [invokeai/frontend/webv2/ARCHITECTURE.md:3-7]().

### Launchpad
The **Launchpad** is the initial landing environment providing project management, quick-start templates, global model installation views, and startup redirection logic [invokeai/frontend/webv2/ARCHITECTURE.md:40-42]().

### Feature Public Interface
The **Feature Public Interface** enforces module boundaries by requiring callers to import only from a domain's top-level entry module (`features/<domain>/index.ts`), treating internal implementation details as private [invokeai/frontend/webv2/ARCHITECTURE.md:14-15]().

### Pure Core
A **Pure Core** is a domain sub-module (`features/<domain>/core/`) containing pure business logic, state reducers, or graph compilers that never import transport layers, React hooks, UI components, or external side effects [invokeai/frontend/webv2/ARCHITECTURE.md:15-15]().

### Document Index & Stacks Forest
- **Document Index**: The spatial indexing data structure inside the canvas engine managing coordinates, layer bounds, and viewport hit-testing.
- **Stacks Forest**: The hierarchical tree structure representing canvas layers, grouped selections, and adjustment masks.

### Canvas Engine
The **Canvas Engine** is the core rendering and interaction engine powering the infinite-canvas image editing workbench, handling pixel ownership, transforms, and history undo/redo buffers [invokeai/frontend/webv2/ARCHITECTURE.md:17-17]().

```mermaid
graph TD
    subgraph "Natural Language Space"
    A["User Opens Workbench"] --> B["Feature Public Interface"]
    B --> C["Pure Core Graph Builder"]
    end
    subgraph "Code Entity Space"
    D["src/app/main.tsx"] --> E["src/workbench/"]
    E --> F["src/features/generation/index.ts"]
    F --> G["src/features/generation/core/graph.ts"]
    end
    A --> D
    B --> F
    C --> G
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [invokeai/frontend/webv2/ARCHITECTURE.md:3-15](), [invokeai/frontend/webv2/src/features/generation/core/graph.ts:1-20]*

---

## 5. Generation, Conditioning & Decoding Enhancements

### DyPE
**DyPE** (Dynamic Position Extrapolation) is a scaling technique for FLUX models that adjusts positional embeddings dynamically during generation to support resolutions exceeding native training bounds without structural degradation [docs/src/content/docs/Users Guide/03.Models/Local Models/flux-1.mdx:111-114]().

### HiDiffusion
**HiDiffusion** is an acceleration and resolution-scaling patch that optimizes attention blocks and latent structures to generate high-resolution images rapidly with reduced artifacts [invokeai/frontend/webv2/src/features/generation/core/baseGenerationPolicies.ts:98-99]().

### PiD Decode
**PiD Decode** (Plug-in Decoder) is a dedicated super-resolution decoding pipeline utilized during high-resolution canvas operations to process latent spaces through lightweight refinement decoders [invokeai/frontend/webv2/src/features/generation/core/graph.ts:70-70]().

---
*Sources: [invokeai/frontend/webv2/src/features/generation/core/graph.ts:1-100](), [docs/src/content/docs/Users Guide/03.Models/02.model-families.mdx:33-56](), [invokeai/frontend/webv2/ARCHITECTURE.md:1-43]()