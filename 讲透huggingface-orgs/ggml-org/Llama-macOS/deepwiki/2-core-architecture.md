<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/Llama-macOS · page 2 Core Architecture · fetched 2026-11-18 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Llama/Common/Notifications.swift](Llama/Common/Notifications.swift)
- [Llama/Downloads/ModelManager.swift](Llama/Downloads/ModelManager.swift)
- [Llama/GlobalInput/ShowGlobalInputCommand.swift](Llama/GlobalInput/ShowGlobalInputCommand.swift)
- [Llama/Server/LlamaServer.swift](Llama/Server/LlamaServer.swift)

</details>



The Llama for macOS architecture is designed to bridge the gap between a high-performance C++ inference engine (`llama.cpp`) and a native macOS user experience. It operates as a coordinated system of long-running background processes, asynchronous download pipelines, and a notification-driven UI layer.

### System Overview

The application is structured around four primary pillars that manage the lifecycle of the local AI environment:

1.  **Process Management**: Supervising the `llama-server` binary (`LlamaServer`) [Llama/Server/LlamaServer.swift:30-32]().
2.  **Model Lifecycle**: Orchestrating downloads and disk management (`ModelManager`) [Llama/Downloads/ModelManager.swift:19-21]().
3.  **Storage & Metadata**: Handling the Hugging Face (HF) cache structure and GGUF parsing.
4.  **Binary Management**: Ensuring the correct engine binaries are installed and compatible.

The interaction between these components is primarily decoupled through a central **Notification Event Bus** (`NotificationCenter`) [Llama/Common/Notifications.swift:3-26](), allowing the UI to remain responsive while heavy operations occur in the background.

### Component Interaction Diagram

This diagram illustrates how code entities interact to move a model from a remote repository to a running local inference server.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User clicks 'Download'"]
        Status["'Server Running'"]
    end

    subgraph "Code Entity Space"
        MM["ModelManager"]
        LS["LlamaServer"]
        HFC["HFCache"]
        API["LlamaServerAPI"]
        NS["NotificationCenter"]
        
        User --> MM
        MM -- "1. Initiates Download" --> HFC
        HFC -- "2. Scans/Promotes Blobs" --> MM
        MM -- "3. Updates models.ini" --> LS
        LS -- "4. Spawns llama-server" --> Process["llama-server (Child Process)"]
        LS -- "5. Health Checks" --> API
        API -- "GET /models" --> Process
        Process -- "Status Update" --> API
        API -- "Update State" --> LS
        LS -- "Post .LBServerStateDidChange" --> NS
        NS -- "Trigger UI Refresh" --> Menu["MenuController"]
    end
```
**Sources:**
- `Llama/Server/LlamaServer.swift:30-32` (`LlamaServer` definition)
- `Llama/Downloads/ModelManager.swift:19-21` (`ModelManager` definition)
- `Llama/Common/Notifications.swift:3-26` (Notification definitions)

---

### Event & Notification Flow Diagram

This second bridge diagram associates system-level state updates with the concrete notification and controller entities that propagate them across the app.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NLUser["State or configuration change occurs"]
    end

    subgraph "Code Entity Space"
        MM["ModelManager"]
        LS["LlamaServer"]
        NC["NotificationCenter"]
        MC["MenuController"]
        
        MM -- "Posts .LBModelDownloadsDidChange" --> NC
        LS -- "Posts .LBServerStateDidChange" --> NC
        NC -- "Delivers notification" --> MC
        MC -- "Triggers UI refresh" --> UI["Status Bar Menu"]
    end
```
**Sources:**
- `Llama/Common/Notifications.swift:3-26` (Notification Center extensions and event names)

---

### Major Subsystems

#### LlamaServer: Process Management
The `LlamaServer` class acts as a supervisor for the `llama-server` child process [Llama/Server/LlamaServer.swift:30-32](). It manages the server's lifecycle, ensuring it runs in "router mode" to support dynamic model loading and unloading without restarting the process [Llama/Server/LlamaServer.swift:24-28](). It handles port allocation, health monitoring via `LlamaServerAPI`, and standard output/error redirection for logging.

For details, see [LlamaServer: Process Management](#2.1).

#### Model Manager & Download Pipeline
`ModelManager` is the central orchestrator for all model-related actions [Llama/Downloads/ModelManager.swift:19-21](). It tracks `activeDownloads`, `pausedDownloads`, and `downloadedModels` [Llama/Downloads/ModelManager.swift:22-60](). It utilizes a `NWPathMonitor` to provide network resiliency, automatically pausing and resuming downloads based on connectivity [Llama/Downloads/ModelManager.swift:78-116]().

For details, see [Model Manager & Download Pipeline](#2.2).

#### Hugging Face Cache & GGUF Integration
The system leverages a standard Hugging Face Hub cache layout to store models. The `HFCache` utility scans this directory for valid GGUF files and associated "sidecar" files like multimodal projectors (`mmproj`). It is responsible for the atomic promotion of downloaded blobs into the final snapshot directory structure.

For details, see [Hugging Face Cache & GGUF Integration](#2.3).

#### Engine Binary Management
The application manages the `llama-server` binaries independently of the app bundle to allow for updates and architecture-specific optimizations. This subsystem handles version checking against a `floorVersion` and manages the installation of required CLI tools.

For details, see [Engine Binary Management](#2.4).

---

### Notification Event Bus
Communication between the background managers and the UI is handled via `NotificationCenter` extensions [Llama/Common/Notifications.swift:3-26](). This ensures that the `MenuController` or settings views can react to state changes without tight coupling.

| Notification Name | Triggering Event |
| :--- | :--- |
| `.LBServerStateDidChange` | Server starts, stops, or encounters a launch error [Llama/Common/Notifications.swift:4](). |
| `.LBModelDownloadsDidChange` | Progress updates for active model downloads [Llama/Common/Notifications.swift:5](). |
| `.LBModelDownloadedListDidChange` | Installed model set changes on disk [Llama/Common/Notifications.swift:6](). |
| `.LBUserSettingsDidChange` | User modifies port, network bind, or other preferences [Llama/Common/Notifications.swift:7](). |
| `.LBModelDownloadDidFail` | Download encounters an unrecoverable failure [Llama/Common/Notifications.swift:8](). |
| `.LBModelDownloadDidComplete` | Weights are verified and promoted to the HF cache [Llama/Common/Notifications.swift:11](). |
| `.LBModelStatusDidChange` | Model status changes (e.g. loading/unloading) [Llama/Common/Notifications.swift:12](). |

**Sources:**
- `Llama/Common/Notifications.swift:3-26` (Full list of architectural notifications)
- `Llama/Server/LlamaServer.swift:30-32` (`LlamaServer` implementation)
- `Llama/Downloads/ModelManager.swift:19-21` (`ModelManager` implementation)

---

