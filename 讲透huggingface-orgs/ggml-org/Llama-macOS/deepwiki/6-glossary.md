<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/Llama-macOS · page 6 Glossary · fetched 2026-11-18 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Llama/Downloads/ModelManager.swift](Llama/Downloads/ModelManager.swift)
- [Llama/Engine/LlamaBinaries.swift](Llama/Engine/LlamaBinaries.swift)
- [Llama/Engine/LlamaInstallManager.swift](Llama/Engine/LlamaInstallManager.swift)
- [Llama/Engine/LlamaVersion.swift](Llama/Engine/LlamaVersion.swift)
- [Llama/HF/HFCache.swift](Llama/HF/HFCache.swift)
- [Llama/Server/LlamaServer.swift](Llama/Server/LlamaServer.swift)

</details>



This page defines the technical terms, abbreviations, and domain-specific concepts used throughout the Llama-macOS codebase. It serves as a reference for the relationship between high-level LLM concepts and their specific implementations in Swift and `llama.cpp`.

## Core System Entities

### Model ID
A stable, unique string identifying a model across the entire system. It follows the grammar `{org}/{repo}:{TAG}`, which mirrors the `llama-server` `-hf` shorthand [Llama/Models/Model.swift:8-11](). The ID is decomposed for display purposes (e.g., hiding the default `ggml-org` prefix) but remains the primary key for lookups and server requests [Llama/Models/ModelIdParser.swift:15-20]().

### LlamaServer
The process manager for the `llama-server` binary. It operates in **Router Mode**, meaning the process is started once at app launch (`ensureCLIThenStartServer`) and stays alive even when no model is loaded to host the web UI and serve incoming requests [Llama/Server/LlamaServer.swift:22-28](). It manages port reclamation, effective bind addresses, custom web UI directories, and health monitoring [Llama/Server/LlamaServer.swift:34-111]().

### Model Manager
The central orchestrator for the model lifecycle (`ModelManager`). It handles discovery of local files, download initiation (`downloadModel`), pause/resume mechanics, retries, and network path monitoring via `NWPathMonitor` [Llama/Downloads/ModelManager.swift:18-83]().

### Managed Binary
An application-managed `llama` executable stored at `~/.llama-app/llama` [Llama/Engine/LlamaBinaries.swift:13-17](), [Llama/Engine/LlamaBinaries.swift:56-57](). The app automatically provisions and updates it to a pinned `targetVersion` [Llama/Engine/LlamaBinaries.swift:69-72](), while respecting unmanaged user installs (such as Homebrew or explicit PATH entries) as long as they meet a minimum `floorVersion` [Llama/Engine/LlamaBinaries.swift:7-12](), [Llama/Engine/LlamaBinaries.swift:74-83]().

---

## Memory & Compatibility Terms

The application uses a sophisticated budgeting system to ensure models fit within macOS hardware constraints without wedging the system.

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Working Set** | The portion of RAM Metal/macOS recommends for GPU tasks. | [Llama/Models/Model+Compatibility.swift:33-35]() |
| **OS Floor** | A reserved ~4GB of physical RAM kept free for macOS and other apps. | [Llama/Models/Model+Compatibility.swift:23-23]() |
| **Fit Slack** | A ~1GB buffer used to account for memory estimation errors. | [Llama/Models/Model+Compatibility.swift:15-15]() |
| **Resident Bytes** | The actual measured memory used by model weights (critical for MoE). | [Llama/Models/Model.swift:24-28]() |
| **Context Tier** | A predefined token limit (e.g., 4k, 32k, 128k) with associated memory costs. | [Llama/Menu/ExpandedModelDetailsView.swift:75-79]() |

### Memory Budget Data Flow
The following diagram illustrates how the system determines if a model is "Compatible" with the user's Mac.

**Memory Compatibility Logic**
```mermaid
graph TD
    subgraph "Hardware Inputs"
        RAM["SystemMemory.memoryMb"]
        GPU["SystemMemory.gpuWorkingSetMb"]
    end

    subgraph "Constraints [Model+Compatibility.swift]"
        Floor["osFloorMb (4GB)"]
        Slack["fitSlackMb (1GB)"]
    end

    subgraph "Budget Calculation"
        RAMLimb["RAM Limb = RAM - Floor"]
        GPULimb["GPU Limb = GPU - Slack"]
        Budget["deviceMemoryBudgetMb = min(RAMLimb, GPULimb)"]
    end

    subgraph "Model Stats [Model.swift]"
        Weights["residentBytes"]
        KV["ctxBytesPer1kTokens"]
    end

    Budget --> CompCheck{"isCompatible?"}
    Weights --> CompCheck
    KV --> CompCheck
    CompCheck -- "Yes" --> UI_Green["Show Install/Run"]
    CompCheck -- "No" --> UI_Red["Show IncompatibilitySummary"]
```
**Sources:** [Llama/Models/Model+Compatibility.swift:53-60](), [Llama/Models/Model.swift:23-28](), [Llama/Models/Model+Compatibility.swift:80-90]()

---

## Hugging Face & Storage

### HF Cache
The standard directory layout used by Hugging Face Hub (`~/.cache/huggingface/hub/`) [Llama/HF/HFCache.swift:5-18]().
*   **Blobs:** Actual model files named by their SHA256 content hash [Llama/HF/HFCache.swift:9-12]().
*   **Snapshots:** Directories containing symlinks pointing to blobs, organized by commit hash [Llama/HF/HFCache.swift:15-17]().
*   **Partial Directory:** A hidden folder (`.llama-partial`) where downloads are staged before being atomically promoted to `blobs` [Llama/HF/HFCache.swift:23-27](), [Llama/HF/HFCache.swift:68-81](). Each staged download also drops a `.model.json` placeholder to rehydrate paused download rows across app launches [Llama/HF/HFCache.swift:134-142]().

### Sidecars & Additional Weights
*   **mmproj:** Vision projection weights required by multi-modal vision-language models [Llama/Models/Model.swift:36-38]().
*   **MTP / Draft Head:** Multi-token-prediction draft heads used for speculative decoding acceleration [Llama/Models/Model.swift:39-43]().

---

## Engine & Lifecycle Concepts

### Preset Rejection
A recovery state triggered when a server load operation fails due to incompatible arguments or flags. When a preset rejection occurs, user overrides (`UserModelOverrides`) can suspend or adjust parameters to allow successful execution [Llama/Server/LlamaServer.swift]().

### LlamaInstallManager
The component responsible for ensuring a usable binary is available at launch, driving `LlamaInstaller`, managing installation state (`.idle`, `.installing`, `.failed`), and handling background target version staging [Llama/Engine/LlamaInstallManager.swift:4-32](), [Llama/Engine/LlamaInstallManager.swift:133-151]().

### LlamaVersion
A structure representing a `llama.cpp` build number (e.g., `b12110`) that parses both older tag formats and newer version command outputs to compare versions monotonically [Llama/Engine/LlamaVersion.swift:3-39]().

---

## User Interface Concepts

### ItemView
The base class for rows in the status bar menu, handling layout constraints, hover states, and gesture coordination [Llama/Menu/CatalogItemView.swift:8-8]().

### Global Input Panel
A Spotlight-style non-activating panel (`CapturePanel`) driven by `GlobalInputController` that provides quick chat interaction and model selection via `CaptureView` [Llama/GlobalInput/CaptureView.swift:6-26]().

### Code-to-UI Mapping
This diagram bridges the UI components seen by the user to the classes and logic that drive them.

**Status Bar Menu Architecture**
```mermaid
graph TD
    subgraph "UI Layer [AppKit/SwiftUI]"
        StatusBar["NSStatusBarButton"]
        Menu["MenuController"]
        Row["ModelItemView"]
        Details["ExpandedModelDetailsView"]
    end

    subgraph "Data Transformation [Formatters.swift]"
        Parser["ModelIdParser.parse(id)"]
        ChipGen["Format.chip(text, style)"]
    end

    subgraph "Core Data [Model.swift]"
        M_Entity["Model Struct"]
    end

    StatusBar -- "Triggers" --> Menu
    Menu -- "Populates with" --> Row
    Row -- "Expanded State" --> Details
    Row -- "Uses for labels" --> Parser
    Parser -- "Generates" --> ChipGen
    M_Entity -- "Backs" --> Row
```
**Sources:** [Llama/Menu/CatalogItemView.swift:8-15](), [Llama/Common/Formatters.swift:91-105](), [Llama/Models/ModelIdParser.swift:79-85](), [Llama/Menu/ExpandedModelDetailsView.swift:9-11]()

---

## Technical Abbreviations

*   **GGUF:** The binary format for LLM weights used by `llama.cpp` [Llama/Models/Model.swift:1-30]().
*   **KV Cache:** Key-Value cache; memory used to store conversation history during inference [Llama/Models/Model.swift:21-23]().
*   **MoE:** Mixture of Experts; a model architecture where only a subset of weights (experts) are active at once [Llama/Models/Model.swift:26-28]().
*   **Quant:** Short for Quantization; the process of reducing weight precision (e.g., Q4_K_M) to save memory [Llama/Models/ModelIdParser.swift:29-32]().
*   **MTP:** Multi-Token Prediction [Llama/Models/Model.swift:39-43]().

**Sources:** [Llama/Server/LlamaServer.swift:1-111](), [Llama/Engine/LlamaBinaries.swift:4-90](), [Llama/Downloads/ModelManager.swift:7-83](), [Llama/HF/HFCache.swift:5-142](), [Llama/Engine/LlamaInstallManager.swift:4-151](), [Llama/Engine/LlamaVersion.swift:3-39]()