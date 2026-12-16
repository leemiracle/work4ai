<!-- source: DeepWiki mcp.deepwiki.com · repo Sherin-SEF-AI/CanLab · page 8 Workspace Tabs Reference · fetched 2026-11-16 -->

# Workspace Tabs Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canlab/tabs/frames_tab.py](canlab/tabs/frames_tab.py)
- [docs/guide.html](docs/guide.html)
- [docs/index.html](docs/index.html)
- [docs/integrations.html](docs/integrations.html)
- [docs/site_src/build_site.py](docs/site_src/build_site.py)
- [docs/tabs.html](docs/tabs.html)

</details>



## Purpose and Scope

This page provides a high-level overview of the 16 primary interface tabs in CanLab, which are logically organized into five functional workspaces: **CAPTURE**, **EXPLORE**, **DETECT**, **DEFINE**, and **BUS**. The UI architecture is designed using a PyQt6 layout model where tabs encapsulate specific monitoring, analysis, or transmission workflows [canlab/tabs/frames_tab.py:30-49](). 

As a PARENT page, this document outlines the macro-structure of the tab system and its architectural integration with the application state and compute workers. For granular implementation details, widget compositions, and operational workflows, refer to the child pages:
- **Capture & Explore Tabs**: For details, see [Capture & Explore Tabs](#8.1) (covers Frames, Sniffer with Notch, Signals, Plot, Timeline, and Dashboard).
- **Detect & Define Tabs**: For details, see [Detect & Define Tabs](#8.2) (covers Auto-RE, Intelligence, ML Intel, AI Engine, DBC Builder, and Code Gen).

Sources: `canlab/tabs/frames_tab.py:30-49](), [docs/tabs.html:1-38]()`

---

## Workspace Architecture & Grouping

The 16 tabs of CanLab are categorized into five distinct workspaces via the workspace toolbar. Each workspace groups related diagnostic and engineering tasks to streamline bus reverse-engineering workflows.

| Workspace | Included Tabs | Primary Role & Code Association |
| :--- | :--- | :--- |
| **CAPTURE** | FRAMES, DASHBOARD | Live bus acquisition monitoring and high-level health metrics (`canlab/tabs/frames_tab.py`) [canlab/tabs/frames_tab.py:30-49](). |
| **EXPLORE** | SNIFFER, SIGNALS, PLOT, TIMELINE | Visual inspection, bit-level change tracking, multi-signal plotting, and video synchronization [docs/tabs.html:39-81](). |
| **DETECT** | AUTO-RE, INTELLIGENCE, ML INTEL, AI ENGINE | Heuristic scanning, counter/checksum discovery, anomaly detection, and LLM-backed interpretation [docs/tabs.html:82-90]()]. |
| **DEFINE** | DBC BUILDER, CODE GEN | Signal definition, bit grid manipulation, cantools integration, and target code generation [docs/tabs.html:91-105](). |
| **BUS** | INJECTION, GATEWAY, DIAGNOSTICS, OBD-II | Active bus transmission, UDS/ISO-TP diagnostic routines, and gateway packet routing [docs/tabs.html:100-124](). |

Sources: `canlab/tabs/frames_tab.py:30-49](), [docs/tabs.html:30-124]()`

### Diagram: Workspace Navigation to UI Code Entities

The following diagram bridges the user-facing workspace groupings to the underlying PyQt6 widget and state classes.

```mermaid
graph TD
    subgraph "Natural Language Space"
        W1["CAPTURE Workspace"]
        W2["EXPLORE Workspace"]
        W3["DETECT Workspace"]
        W4["DEFINE Workspace"]
        W5["BUS Workspace"]
    end

    subgraph "Code Entity Space"
        C1["FramesTab (canlab/tabs/frames_tab.py)"]
        C2["SnifferTab & PlotTab"]
        C3["AutoRETab & AIEngineTab"]
        C4["DbcBuilderTab & CodeGenTab"]
        C5["InjectionTab & DiagnosticsTab"]
        
        AppState["AppState Singleton (canlab/core/state.py)"]
    end

    W1 --> C1
    W2 --> C2
    W3 --> C3
    W4 --> C4
    W5 --> C5
    
    C1 --> AppState
    C2 --> AppState
    C3 --> AppState
    C4 --> AppState
    C5 --> AppState
```

Sources: `canlab/tabs/frames_tab.py:30-49](), [docs/tabs.html:30-124]()`

---

## 8.1 Capture & Explore Tabs

The **CAPTURE** and **EXPLORE** workspaces contain interactive visualization components tailored for real-time frame inspection and historical analysis. 

* **FRAMES**: Provides raw tabular stream viewing with sub-millisecond delta calculations, hex ID filtering, and UI thread coalescing timers [canlab/tabs/frames_tab.py:30-47]().
* **SNIFFER**: Delivers message-centric state changes with the *Notch* feature to isolate bit activity by masking background noise [docs/tabs.html:49-66]().
* **SIGNALS**: Aggregates payload entropy, frame rates, and estimated message classifications per arbitration ID [docs/tabs.html:67-72]().
* **PLOT**: Synchronizes time-series plotting of raw byte segments alongside decoded physical DBC values [docs/tabs.html:73-81]().
* **TIMELINE & DASHBOARD**: Correlates external event marks, video streams, and high-level gauges against capture timelines [docs/tabs.html:100-124]().

For deep technical specifications, layout properties, and rendering optimizations, see [Capture & Explore Tabs](#8.1).

Sources: `canlab/tabs/frames_tab.py:30-47](), [docs/tabs.html:39-124]()`

---

## 8.2 Detect & Define Tabs

The **DETECT** and **DEFINE** workspaces transition raw frames into structured signal databases using automated heuristic engines and manual mapping tools.

* **AUTO-RE & INTELLIGENCE**: Execute background heuristics to locate rolling counters, checksum algorithms, and multiplexed fields [docs/guide.html:60-70]().
* **ML INTEL & AI ENGINE**: Provide anomaly detection models and streaming LLM integration (via `canlab/core/ai_worker.py`) to interpret unknown payloads [docs/tabs.html:82-90]().
* **DBC BUILDER**: Manages cantools-backed database definitions, bit grid alignments, and live decode previews [docs/guide.html:71-96]().
* **CODE GEN**: Translates signal definitions into target parser outputs [docs/tabs.html:91-105]().

For detailed worker thread architectures, detector algorithms, and UI dispatch mechanics, see [Detect & Define Tabs](#8.2).

Sources: `docs/guide.html:60-96](), [docs/tabs.html:82-105]()`

### Diagram: Detector Dispatch to Compute Workers

The following diagram maps high-level analysis requests from the Detect workspace to background execution threads.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Req1["Auto-RE Counter/Checksum Search"]
        Req2["AI Engine Payload Analysis"]
        Req3["DBC Signal Compilation"]
    end

    subgraph "Code Entity Space"
        UI["AutoRETab / AIEngineTab"]
        Worker["ComputeWorker / AIWorker"]
        Core["canlab/core/dbc_manager.py"]
        Store["FrameStore DataFrame"]
    end

    Req1 --> UI
    Req2 --> UI
    Req3 --> UI
    
    UI -->|"dispatch task"| Worker
    Worker -->|"read payload"| Store
    Worker -->|"cantools backend"| Core
    Core -->|"return decoded signals"| UI
```

Sources: `docs/guide.html:91-96](), [docs/tabs.html:82-105]()`

---

