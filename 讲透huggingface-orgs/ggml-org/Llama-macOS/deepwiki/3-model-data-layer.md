<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/Llama-macOS · page 3 Model Data Layer · fetched 2026-11-18 -->

# Model Data Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Llama/Menu/ExpandedModelDetailsView.swift](Llama/Menu/ExpandedModelDetailsView.swift)
- [Llama/Menu/SeparatorView.swift](Llama/Menu/SeparatorView.swift)
- [Llama/Models/Model+Compatibility.swift](Llama/Models/Model+Compatibility.swift)
- [Llama/Models/Model.swift](Llama/Models/Model.swift)
- [Llama/Models/ResolvedPaths.swift](Llama/Models/ResolvedPaths.swift)

</details>



The Model Data Layer provides a unified representation of AI models throughout their lifecycle—from discovery in a remote catalog to local installation and runtime execution. It handles the complexities of Hugging Face repository structures, GGUF file sharding, and hardware-specific memory constraints.

### Architectural Positioning

The data layer bridges the gap between raw file system entities (managed by `HFCache`) and high-level UI components. It ensures that a model identified via a `llama://` deeplink is treated identically to one scanned from the local disk.

Title: "Model Data Layer Architecture"
```mermaid
graph TD
    subgraph "Natural Language & Remote Space"
        URL["llama://deeplink"]
        Catalog["Catalog.fetchFeatured"]
    end

    subgraph "Code Entity Space (Model Data Layer)"
        Model["Model Struct"]
        ModelIdParser["ModelIdParser"]
        ResolvedPaths["ResolvedPaths"]
        ContextTier["ContextTier Enum"]
    end

    subgraph "Physical Space"
        GGUF["GGUF Files (main/shards)"]
        Sidecars["Sidecars (mmproj/mtp)"]
        HFCacheDir["HF Repo Directory"]
    end

    URL -->|Resolves to| Model
    Catalog -->|Populates| Model
    Model -->|Decomposed by| ModelIdParser
    Model -->|Points to| ResolvedPaths
    ResolvedPaths -->|Maps to| GGUF
    ResolvedPaths -->|Maps to| Sidecars
    ResolvedPaths -->|References| HFCacheDir
```
**Sources:** [Llama/Models/Model.swift:3-11](), [Llama/Models/ResolvedPaths.swift:3-5]()

---

### Model Identity & Data Structure
The primary entity is the `Model` struct [Llama/Models/Model.swift:7](). It serves as a stable descriptor that persists across the application.

*   **Stable Identity**: Models are identified by a `{org}/{repo}:{TAG}` format, which aligns with the `llama-server` `-hf` shorthand [Llama/Models/Model.swift:8-12]().
*   **Memory Profiling**: The struct tracks `residentBytes` (actual weight memory) and `ctxBytesPer1kTokens` (KV-cache footprint) to enable precise compatibility checks [Llama/Models/Model.swift:21-28]().
*   **Sidecar Tracking**: It manages associations with vision projectors (`mmprojUrl`) and Multi-Token Prediction heads (`draftUrl`) [Llama/Models/Model.swift:33-41]().

For a deep dive into ID decomposition, schema evolution, and sidecar tracking, see **[Model Identity & Data Structure](#3.1)**.

**Sources:** [Llama/Models/Model.swift:7-46](), [Llama/Models/Model.swift:80-82]()

---

### Memory Compatibility & Context Tiers
Before a model is loaded, the system evaluates if it fits within the device's hardware limits. This involves calculating the working set against the available system memory budget.

| Component | Description |
| :--- | :--- |
| **Context Tiers** | Discrete steps used to bucket context lengths and memory scaling [Llama/Menu/ExpandedModelDetailsView.swift:13-16](). |
| **Memory Budgeting** | Logic that accounts for `osFloorMb` and `fitSlackMb` to prevent system instability [Llama/Models/Model+Compatibility.swift:15-24](). |
| **Hardware Inversion** | A system for generating user-friendly messaging when a model exceeds available RAM. |

For details on how compatibility and memory budgeting are calculated, see **[Memory Compatibility & Context Tiers](#3.2)**.

**Sources:** [Llama/Models/Model+Compatibility.swift:15-60](), [Llama/Menu/ExpandedModelDetailsView.swift:13-28]()

---

### Catalog & Deeplink System
The data layer is populated through two primary external interfaces: the curated remote catalog and the `llama://` protocol handler.

Title: "Deeplink Resolution Flow"
```mermaid
sequenceDiagram
    participant U as User
    participant DH as DeeplinkHandler
    participant R as HFRepoResolver
    participant M as Model Struct

    U->>DH: Click llama:// link
    DH->>R: Resolve {org}/{repo}
    R->>R: Query HF API for GGUFs
    R->>R: Select best Quantization
    R->>M: Instantiate Model(id, urls, ...)
    M-->>U: Display in Download Queue
```
**Sources:** [Llama/Models/Model.swift:29-32](), [Llama/Models/ResolvedPaths.swift:37-45]()

*   **Remote Catalog**: Fetches featured models and organizes them into a hierarchy of Family, Size, and Build.
*   **Deeplink Resolution**: Handles the `llama://` scheme to resolve Hugging Face repositories into downloadable `Model` objects.
*   **Quantization Selection**: Logic to automatically pick the optimal `.gguf` file based on the user's hardware.

For details on the remote catalog, URL scheme handling, and state transitions, see **[Catalog & Deeplink System](#3.3)**.

**Sources:** [Llama/Models/Model.swift:29-35](), [Llama/Models/ResolvedPaths.swift:37-53]()

---

