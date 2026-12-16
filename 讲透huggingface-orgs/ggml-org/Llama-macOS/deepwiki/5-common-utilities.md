<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/Llama-macOS · page 5 Common Utilities · fetched 2026-11-18 -->

# Common Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Llama/Common/Formatters.swift](Llama/Common/Formatters.swift)
- [Llama/System/SystemMemory.swift](Llama/System/SystemMemory.swift)

</details>



The **Common Utilities** layer provides a shared foundation of formatting logic, system abstractions, and event bus definitions used throughout the Llama-macOS codebase. These utilities ensure consistency in how data is presented to the user and how different subsystems communicate.

### Overview of Utility Categories

The codebase divides utilities into two primary domains:

1.  **Presentation & Parsing**: Logic for converting raw model identifiers and byte counts into human-readable strings and UI "chips."
2.  **System & Environment**: Wrappers for macOS-specific APIs, memory management, and the application-wide notification bus.

### Data Flow: From Model ID to UI
The following diagram illustrates how raw model data is processed by the `ModelIdParser` and `Format` utilities before being rendered in the UI.

**Model Identity Processing Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space (User View)"
        A["'Unsloth Llama 3 8B Q4_K_M'"]
    end

    subgraph "Code Entity Space"
        B["Model ID String"] --> C["ModelIdParser.parse(_:)"]
        C --> D["Parsed Struct"]
        D --> E["Format.modelName(_:...)"]
        E --> F["NSAttributedString"]
        
        subgraph "Entities in [Llama/Models/ModelIdParser.swift:15-136]()"
            C
            D
        end
        
        subgraph "Entities in [Llama/Common/Formatters.swift:4-147]()"
            E
            G["Format.ChipStyle"]
        end
    end

    F --> A
```
Sources: [Llama/Common/Formatters.swift:4-147](), [Llama/Models/ModelIdParser.swift:15-136]()

---

### Memory Query and Hardware Abstraction Pipeline
The following diagram illustrates how natural-language hardware expectations map to concrete system calls and properties in `SystemMemory`.

**Memory Budgeting & Hardware Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space (System Requirements)"
        NM["'Physical RAM & GPU Working Set'"]
    end

    subgraph "Code Entity Space"
        NM --> SM["SystemMemory"]
        SM --> SYS["sysctlbyname hw.memsize"]
        SM --> MTL["MTLCreateSystemDefaultDevice()"]
        MTL --> GWS["gpuWorkingSetBytes"]
        GWS --> MB["SystemMemory.gpuWorkingSetMb"]
        
        subgraph "Entities in [Llama/System/SystemMemory.swift:5-55]()"
            SM
            SYS
            MTL
            GWS
            MB
        end
    end
```
Sources: [Llama/System/SystemMemory.swift:5-55]()

---

### Core Utility Components

#### 1. Formatters & Parsing
The `Format` enum and `ModelIdParser` handle the visual identity of models. The parser decomposes standard Hugging Face identifiers into components like `org`, `name`, `params`, and `quant` [Llama/Models/ModelIdParser.swift:18-36](). The formatter then renders these as `NSAttributedString` objects, utilizing custom `ChipStyle` enums to draw metadata badges (e.g., squared boxes for parameter counts and rounded pills for quantization levels) [Llama/Common/Formatters.swift:85-88]().

*   **Key Logic**: Includes binary vs. decimal unit scaling. For example, `Format.tokens` uses binary units (1k = 1024) [Llama/Common/Formatters.swift:31-35](), while `Format.gigabytes` uses decimal units (1 GB = 1e9 bytes) to match network download conventions [Llama/Common/Formatters.swift:11-14]().
*   **For details, see [Formatters & Model ID Parser](#5.1).**
Sources: [Llama/Common/Formatters.swift:4-147](), [Llama/Models/ModelIdParser.swift:15-136]()

#### 2. System Utilities & Event Bus
System utilities provide access to hardware-level information and application-wide events. This includes monitoring GPU working sets via `SystemMemory.gpuWorkingSetMb`, physical RAM availability, and disk space [Llama/System/SystemMemory.swift:45-54](). 

*   **Notification Bus**: The `Notification.Name` extension defines the application's event-driven communication protocol. Major events include `LBServerStateDidChange`, `LBModelDownloadsDidChange`, and `LBShowGlobalInput` [Llama/Common/Notifications.swift:4-26]().
*   **Logging**: A centralized `Logging` enum defines the subsystem identifier used for OSLog, branching between production and development environments [Llama/Common/Logging.swift:3-9]().
*   **For details, see [System Utilities](#5.2).**
Sources: [Llama/System/SystemMemory.swift:5-55](), [Llama/Common/Notifications.swift:3-26](), [Llama/Common/Logging.swift:3-9]()

### Notification Inter-connectivity
This diagram shows how the `Notification.Name` extensions act as the glue between independent subsystems.

**Notification Event Bus**
```mermaid
graph LR
    subgraph "Subsystems"
        SVR["LlamaServer"]
        DL["ModelManager"]
        UI["MenuController"]
        INP["GlobalInputController"]
    end

    subgraph "Event Bus [Llama/Common/Notifications.swift:3-26]()"
        N1["LBServerStateDidChange"]
        N2["LBModelDownloadsDidChange"]
        N3["LBShowGlobalInput"]
        N4["LBModelDownloadDidComplete"]
    end

    SVR -- posts --> N1
    DL -- posts --> N2
    DL -- posts --> N4
    N1 -- triggers --> UI
    N2 -- triggers --> UI
    N4 -- triggers --> UI
    N3 -- triggers --> INP
```
Sources: [Llama/Common/Notifications.swift:3-26]()

---

### Child Pages
- **[Formatters & Model ID Parser](#5.1)**: Deep dive into string manipulation, unit scaling, and metadata chip rendering logic.
- **[System Utilities](#5.2)**: Detailed documentation on hardware monitoring, file system helpers, and the global notification registry.

---

