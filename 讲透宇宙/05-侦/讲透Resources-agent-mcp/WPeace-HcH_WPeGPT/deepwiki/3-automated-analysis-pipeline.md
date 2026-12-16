<!-- source: DeepWiki mcp.deepwiki.com · repo WPeace-HcH/WPeGPT · page 3 Automated Analysis Pipeline · fetched 2026-11-16 -->

# Automated Analysis Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IMG/auto-wpegpt_menu.png](IMG/auto-wpegpt_menu.png)
- [IMG/autogptExample.gif](IMG/autogptExample.gif)
- [README.md](README.md)
- [WPeGPT_Config/wpe_ai_controller.py](WPeGPT_Config/wpe_ai_controller.py)

</details>



The **Automated Analysis Pipeline** in WPeGPT is a multi-stage, headless orchestration system designed to perform deep binary analysis without constant manual intervention. Driven by the `wpe_ai_controller.py` script, the pipeline coordinates between IDA Pro's static analysis engine and external Large Language Models (LLMs) to identify program intent, extract indicators of compromise (IoCs), and detect vulnerabilities.

### Pipeline Architecture Overview

The pipeline operates by establishing a TCP connection to the `WPeServer` running inside an IDA instance. It then executes a series of phases that transition from broad, global data collection to narrow, deep semantic analysis of specific code entities.

#### Analysis Workflow Diagram
The following diagram illustrates the flow from the initial connection through the three analysis phases, mapping the controller's logical steps to the underlying code entities.

```mermaid
graph TD
    subgraph "Natural Language Space (Controller Logic)"
        A["Start wpe_ai_controller.py"] --> B["Phase 0: Connection"]
        B --> C["Phase 1: Global Scan"]
        C --> D["Phase 2: Critical Path"]
        D --> E{"Mode == 'full'?"}
        E -- "Yes" --> F["Phase 3: Full Scan"]
        E -- "No" --> G["Generate Conclusion"]
        F --> G
        G --> H["Write Reports (JSON/MD)"]
    end

    subgraph "Code Entity Space (WPeGPT Entities)"
        B1["_phase0_connect()"]
        C1["_phase1_global_scan()"]
        D1["_phase2_critical_analysis()"]
        F1["_phase3_full_scan()"]
        G1["_generate_conclusion()"]
        
        B -.-> B1
        C -.-> C1
        D -.-> D1
        F -.-> F1
        G -.-> G1

        C1 --> S1["get_strings"]
        C1 --> S2["_extract_network_addresses"]
        D1 --> F2["get_call_tree"]
        D1 --> F3["_rank_functions"]
        F1 --> F4["explain_function (Batch)"]
    end
```
**Sources:** [WPeGPT_Config/wpe_ai_controller.py:388-466](), [WPeGPT_Config/wpe_ai_controller.py:535-560]()

---

### Analysis Modes

WPeGPT supports three distinct analysis modes that determine the depth of the pipeline and the resource allocation (time and API tokens). The mode is selected via the `ANALYSIS_MODE` setting in `config.py` or passed as a command-line argument to the controller.

| Mode | Phases Included | Focus | Resource Usage |
| :--- | :--- | :--- | :--- |
| `light` | 1 & 2 | Rapid assessment of strings and entry-point logic. | Low (~2-5 min) |
| `full` | 1, 2, & 3 | Exhaustive analysis of all reachable user functions. | High (~10-30 min) |
| `vuln` | 1 & 2 (Vuln) | Security-centric scan focusing on bug patterns. | Medium (~5-20 min) |

For detailed configuration of these modes, including function limits, see **[Analysis Modes: Light, Full, and Vuln](#3.1)**.

**Sources:** [README.md:32-38](), [WPeGPT_Config/config.py:46-52]()

---

### The Three Phases

The pipeline is structured to minimize noise by filtering standard library functions and prioritizing code that is likely to contain the "core" logic of the binary.

#### Phase 1: Global Scan
The initial phase performs a "wide-angle" scan of the binary's metadata. It fetches the entire string table and uses the LLM to categorize strings into behavioral buckets (e.g., networking, persistence, anti-analysis). It also attempts to automatically decrypt potential C2 addresses.
*   **Key Functions:** `_phase1_global_scan`, `_extract_network_addresses`.
*   For details, see **[Phase 1: Global Scan — String Classification & Network IoC Extraction](#3.2)**.

#### Phase 2: Critical Path Analysis
This phase builds a call graph starting from the binary's entry points (e.g., `main`, `WinMain`). It uses a Breadth-First Search (BFS) to identify reachable user functions and ranks them using a suspicion scoring algorithm based on keyword matching and complexity.
*   **Key Functions:** `_rank_functions`, `get_call_tree`.
*   For details, see **[Phase 2: Critical Path Analysis — Function Scoring & BFS Traversal](#3.3)**.

#### Phase 3: Full Scan & Conclusion
In `full` mode, the pipeline continues to analyze remaining functions that were not on the immediate critical path. Finally, it synthesizes all gathered intelligence into a high-level summary, classifying the binary as Malicious, Legitimate, or an Installer.
*   **Key Functions:** `_phase3_full_scan`, `_generate_conclusion`.
*   For details, see **[Phase 3: Full Scan & Conclusion Generation](#3.4)**.

**Sources:** [WPeGPT_Config/wpe_ai_controller.py:410-456](), [README.md:58]()

---

### Triggering the Pipeline

The pipeline can be initiated through three primary methods:

1.  **IDA Interactive Menu:** Navigating to `Edit -> WPeGPT -> Auto-WPeGPT` within IDA Pro. This spawns the controller as a subprocess using `AutoHandler`.
2.  **Keyboard Shortcut:** Pressing `Ctrl+Alt+W` triggers a `light` mode analysis by default.
3.  **Headless CLI:** Running `python wpe_ai_controller.py` from a terminal. The controller will automatically discover the active IDA instance by scanning for `.wpe_server_port_[PID]` files in the system temporary directory.

#### Connection Discovery Diagram
This diagram shows how the external controller locates and connects to the IDA-resident server.

```mermaid
graph LR
    subgraph "IDA Pro Process"
        P1["WPeGPT.py Plugin"] --> S1["WPeServer (TCP)"]
        S1 --> F1[".wpe_server_port_PID file"]
    end

    subgraph "External Controller"
        C1["wpe_ai_controller.py"] --> D1["_discover_port_files()"]
        D1 -- "Reads Port/PID" --> F1
        C1 -- "TCP Connect" --> S1
    end
```

**Sources:** [WPeGPT.py:1012-1025](), [WPeGPT_Config/wpe_ai_controller.py:49-88](), [README.md:105-109]()

---

