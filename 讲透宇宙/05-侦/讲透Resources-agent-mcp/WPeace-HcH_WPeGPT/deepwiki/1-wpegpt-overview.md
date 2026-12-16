<!-- source: DeepWiki mcp.deepwiki.com · repo WPeace-HcH/WPeGPT · page 1 WPeGPT Overview · fetched 2026-11-16 -->

# WPeGPT Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ZH_CN.md](README.ZH_CN.md)
- [README.md](README.md)

</details>



WPeGPT is a sophisticated IDA Pro plugin designed to integrate Large Language Models (LLMs) into the binary analysis workflow. Originally inspired by Gepetto, WPeGPT has evolved into a multi-component architecture that supports both interactive analyst-driven exploration and fully automated, headless binary auditing.

The system leverages AI to explain function logic, rename variables, identify vulnerabilities, and generate exploits directly within the IDA environment or as part of an external analysis pipeline.

### System Capabilities
*   **Intelligent Analysis**: Automated categorization of strings into 10 behavioral buckets (e.g., networking, crypto, injection) [README.md:40-40]().
*   **IoC Extraction**: Automated extraction and decryption of network indicators (IPs, domains, C2 addresses) [README.md:41-41]().
*   **Prioritized Auditing**: A scoring system that ranks functions by "suspiciousness" using keyword matching and call tree analysis [README.md:42-42]().
*   **Automated Reporting**: Generation of structured JSON and human-readable Markdown reports [README.md:44-44]().

---

### High-Level Architecture

WPeGPT operates using a two-component model: an **IDA-resident plugin** that interacts with the Hex-Rays decompiler and an **external controller** that orchestrates complex analysis tasks via a custom TCP protocol.

#### Component Interaction Diagram
This diagram illustrates how the natural language requests from the analyst or controller are translated into code-level operations within IDA Pro.

```mermaid
graph TD
    subgraph "External Space"
        [Controller] --> |"JSON-RPC over TCP"| [WPeServer]
        [Controller] --> |"HTTPS"| [LLM_API]
    end

    subgraph "IDA Pro Process"
        [WPeServer] --> |"Command Dispatch"| [WPeGPT_Plugin]
        [WPeGPT_Plugin] --> |"Decompile"| [HexRays_Decompiler]
        [WPeGPT_Plugin] --> |"Write Comments/Names"| [IDA_Database]
        [Analyst_UI] --> |"Hotkeys/Menu"| [WPeGPT_Plugin]
    end

    [WPeGPT_Plugin] -.-> |"Async Requests"| [LLM_API]

    style [WPeServer] stroke-dasharray: 5 5
```
**Sources:** [README.md:26-30](), [README.md:58-58]()

---

### Core Components

The codebase is organized into three primary functional areas:

| Component | File / Directory | Role |
| :--- | :--- | :--- |
| **IDA Plugin** | `WPeGPT.py` | The main entry point for IDA. Handles UI integration, hotkeys, and direct AI queries. |
| **Configuration** | `WPeGPT_Config/config.py` | Centralized settings for API keys, models, proxies, and analysis thresholds. |
| **Automation Controller** | `wpe_ai_controller.py` | External script that manages the three-phase automated analysis pipeline. |

For a deep dive into the internal mechanics of these components, see [Core Architecture](#2).

---

### Automated Analysis Pipeline

WPeGPT v3.0 introduces a structured pipeline to move from a raw binary to a finished report without manual intervention. This pipeline is driven by `wpe_ai_controller.py` which communicates with the `WPeServer` running inside IDA.

#### Pipeline Flow: From Code to Intelligence
This diagram maps the logical analysis phases to the specific code entities responsible for them.

```mermaid
graph LR
    subgraph "Phase 1: Global Scan"
        P1["_extract_network_addresses"]
    end

    subgraph "Phase 2: Critical Path"
        P2["_rank_functions"]
    end

    subgraph "Phase 3: Deep Dive"
        P3["_generate_conclusion"]
    end

    P1 --> P2
    P2 --> P3

    subgraph "Code Entity Mapping"
        P1 --- F1["Strings Table"]
        P2 --- F2["Call Tree / BFS"]
        P3 --- F3["Shellcode Heuristics"]
    end
```
**Sources:** [README.md:31-31](), [README.md:58-58]()

For detailed information on these phases and the different analysis modes (`light`, `full`, `vuln`), see [Automated Analysis Pipeline](#3).

---

### Navigating the Wiki

To explore specific aspects of WPeGPT, follow the links below:

*   **[Getting Started: Installation & Configuration](#1.1)**: Setup instructions, dependency management (`requirements.txt`), and configuring `config.py` for different LLM providers like OpenAI or DeepSeek.
*   **[Interactive Usage: IDA Pro UI Integration](#1.2)**: Guide to using the plugin manually, including keyboard shortcuts (e.g., `Ctrl+Alt+G` for analysis) and the pseudocode context menu.
*   **[Core Architecture](#2)**: Technical details on `WPeServer`, the threading model, and the `WPeAIController`.
*   **[AI Integration & LLM Communication](#4)**: Details on prompt engineering (`_PROMPTS_CN`/`EN`), API transport, and proxy handling.
*   **[Output & Reporting](#5)**: Documentation on how results are stored in the `.idb` and the structure of the `WPeAI_Results` directory.

**Sources:** [README.md:60-109]()

---

