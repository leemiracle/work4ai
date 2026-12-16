<!-- source: DeepWiki mcp.deepwiki.com · repo WPeace-HcH/WPeGPT · page 5 Output & Reporting · fetched 2026-11-16 -->

# Output & Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IMG/resultExample.gif](IMG/resultExample.gif)
- [README.md](README.md)
- [WPeGPT_Config/wpe_ai_controller.py](WPeGPT_Config/wpe_ai_controller.py)

</details>



WPeGPT persists analysis results through three primary mechanisms: direct annotations within the IDA database, structured external reports (JSON/Markdown), and real-time execution logs. This multi-layered approach ensures that insights are available both interactively during a reverse engineering session and offline for automated processing.

## IDA Database Annotations

The primary output for an analyst is the enrichment of the IDA `.idb` or `.i64` database. WPeGPT writes AI-generated insights directly into the database to provide immediate context during manual inspection.

### Comment Markers
To prevent redundant API calls and re-analysis, WPeGPT uses specific state markers within IDA comments. When a function is explained, the result is wrapped in `WPeChat_START` and `WPeChat_END` tags. The plugin checks for these tags before initiating new requests.

### Data Persistence Methods
The plugin utilizes several IDA Pro API wrappers to modify the database:
*   **Function Summaries**: Written as function-level comments using `idc.set_func_cmt` [WPeGPT.py:1016-1017]().
*   **Vulnerability/Exploit Data**: Written as repeatable or non-repeatable comments at specific addresses via `idc.set_cmt` [WPeGPT.py:1018-1019]().
*   **Variable Renaming**: AI-suggested names for local variables are applied using `ida_hexrays.rename_lvar` [WPeGPT.py:1030-1033]().
*   **Function Renaming**: Subroutines can be renamed globally using `idc.set_name` [WPeGPT.py:1027-1028]().

For details, see [IDA Database Annotations](#5.1).

## WPeAI_Results Report Directory

When running the [Automated Analysis Pipeline](#3), the `wpe_ai_controller.py` script generates a structured output directory named `<binary_name>_WPeAI_Results/` [wpe_ai_controller.py:109](). This directory serves as the permanent record for headless analysis runs.

### Report Formats
| Format | File Name | Purpose |
| :--- | :--- | :--- |
| **JSON** | `analysis_report.json` | Machine-readable schema containing binary metadata, categorized strings, network IoCs, and function scores. |
| **Markdown** | `analysis_report.md` | Human-readable report summarizing findings, suspicious functions, and the final AI conclusion. |
| **Log** | `wpe_ai_controller.log` | Real-time trace of the analysis execution, captured via the `TeeWriter` class. |

### TeeWriter Mechanism
The `TeeWriter` class in `wpe_ai_controller.py` [wpe_ai_controller.py:113-131]() facilitates real-time logging by simultaneously streaming data to `sys.stdout` (the console) and the log file. This ensures that even if the controller crashes, the progress up to that point is preserved.

For details, see [WPeAI_Results Report Directory](#5.2).

## Data Flow: From AI to Persistence

The following diagram illustrates how analysis data flows from the AI engine through the controller and plugin to reach the final output formats.

### Persistence Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space (AI Output)"
        AI_RESP["AI Response (JSON/Text)"]
    end

    subgraph "Code Entity Space (wpe_ai_controller.py)"
        CONTROLLER["WPeAIController"]
        TEE["TeeWriter"]
        REP_GEN["_generate_conclusion"]
    end

    subgraph "IDA Space (WPeGPT.py)"
        PLUGIN["WPeGPT Plugin"]
        CMT_TAGS["WPeChat_START/END Tags"]
    end

    AI_RESP --> CONTROLLER
    CONTROLLER --> TEE
    CONTROLLER --> REP_GEN
    
    REP_GEN -->|"Write File"| JSON["analysis_report.json"]
    REP_GEN -->|"Write File"| MD["analysis_report.md"]
    TEE -->|"Stream"| LOG["wpe_ai_controller.log"]
    
    CONTROLLER -->|"set_comment command"| PLUGIN
    PLUGIN -->|"idc.set_func_cmt"| CMT_TAGS
```
**Sources:** [wpe_ai_controller.py:113-131](), [wpe_ai_controller.py:157-159](), [WPeGPT.py:1016-1019]()

## Reporting Components and Code Entities

This table maps reporting features to the specific code entities responsible for their generation.

| System Name | Code Entity (Class/Function) | File Path |
| :--- | :--- | :--- |
| **Log Streamer** | `TeeWriter` | [WPeGPT_Config/wpe_ai_controller.py:113-131]() |
| **JSON Exporter** | `WPeAIController.run` | [WPeGPT_Config/wpe_ai_controller.py:20-20]() |
| **MD Exporter** | `_generate_conclusion` | [WPeGPT_Config/wpe_ai_controller.py:157-160]() |
| **IDA Writer** | `WPeCommandHandler` (set_comment) | [WPeGPT.py:823-833]() |
| **Variable Renamer** | `rename_lvar` | [WPeGPT.py:1030-1033]() |

### Data Association Diagram
```mermaid
graph LR
    subgraph "Reporting Logic"
        direction TB
        A["wpe_ai_controller.py"]
        B["WPeGPT.py"]
    end

    subgraph "Output Entities"
        JSON_OUT["analysis_report.json"]
        MD_OUT["analysis_report.md"]
        LOG_OUT["wpe_ai_controller.log"]
        IDA_DB["IDA .idb/.i64"]
    end

    A -- "TeeWriter.write()" --> LOG_OUT
    A -- "json.dump()" --> JSON_OUT
    A -- "markdown templates" --> MD_OUT
    B -- "idc.set_func_cmt()" --> IDA_DB
    B -- "ida_hexrays.rename_lvar()" --> IDA_DB
```
**Sources:** [wpe_ai_controller.py:119-123](), [WPeGPT.py:1016-1033]()

---
**Sources:**
*   Persistence logic: [WPeGPT.py:1010-1040]()
*   Report generation: [wpe_ai_controller.py:157-174]()
*   Logging mechanism: [wpe_ai_controller.py:113-131]()
*   Headless execution entry: [wpe_ai_controller.py:1-20]()

---

