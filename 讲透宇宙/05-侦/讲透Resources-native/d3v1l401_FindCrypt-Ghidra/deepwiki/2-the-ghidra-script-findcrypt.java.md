<!-- source: DeepWiki mcp.deepwiki.com · repo d3v1l401/FindCrypt-Ghidra · page 2 The Ghidra Script (FindCrypt.java) · fetched 2026-11-16 -->

# The Ghidra Script (FindCrypt.java)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FindCrypt.java](FindCrypt.java)

</details>



This section provides a high-level overview of `FindCrypt.java`, the core Ghidra script that drives the cryptographic signature scanning process. The script acts as the main entry point for the plugin, coordinating configuration, database loading, memory scanning heuristics, results visualization, and update management. 

Because `FindCrypt.java` is structured around distinct subsystems, its internal classes and execution flow are delegated across specialized child pages. Below is an architectural summary of how these components interact within `FindCrypt.java`.

```mermaid
graph TD
    subgraph "Code Entity Space: FindCrypt.java Architecture"
        A["FindCrypt.java (Script Entry Point)"] --> B["WorksetManager"]
        A --> C["UpdateManager"]
        A --> D["Scanning Engine"]
        A --> E["GuiHandler"]
        
        B -->| "Loads Signatures" | F["database.d3v"]
        C -->| "Checks GitHub" | G["Remote Updates & State Files"]
        D -->| "Scans Memory Blocks" | H["Ghidra Memory API"]
        E -->| "Displays Results" | I["TableChooserDialog"]
    end
```
*Sources: [FindCrypt.java:1-137]()*

---

## Subsystem Summary and Child Pages

The functionality within `FindCrypt.java` is partitioned into three major architectural pillars. Each pillar is fully detailed in its respective child page:

### 1. Scanning Engine and Detection Heuristics
The scanning engine implements the core heuristic algorithms used to identify cryptographic constants, S-boxes, and initialization vectors (IVs) within loaded binary memory blocks. It manages the `run()` lifecycle, iterative memory searching, fragmented sub-constant matching, and score thresholds.
* **Key Concepts:** `run()` lifecycle, memory searching, fragmented sub-constant scanning, `DETECT_THRESHOLD`, `SKIP_SMALLER_SUB_CONSTANTS`, and `CRYPT_COUNTER`.
* **For details, see [Scanning Engine and Detection Heuristics](#2.1).**

*Sources: [FindCrypt.java:1-137]()*

### 2. Results UI and Ghidra Integration
Once signatures are matched, the results integration layer is responsible for presenting findings to the analyst and writing annotations back to the Ghidra database. This includes managing interactive tables, creating bookmarks, applying data types within transaction blocks, and supporting headless execution modes.
* **Key Concepts:** `GuiHandler`, `TableChooserDialog`, `ResultRow`, `FoundCryptoEntry`, bookmarks, data type creation transactions, and headless output.
* **For details, see [Results UI and Ghidra Integration](#2.2).**

*Sources: [FindCrypt.java:1-137]()*

### 3. Workset and Update Managers
The workset and update management components oversee initialization tasks, parse local state files, and communicate with GitHub to check for newer script versions, database updates, and changelogs.
* **Key Concepts:** `WorksetManager` initialization, `UpdateManager` remote version/db/changelog checks, and local state files.
* **For details, see [Workset and Update Managers](#2.3).**

*Sources: [FindCrypt.java:1-137]()*

---

## Execution Flow Overview

The following sequence diagram illustrates the high-level execution flow when `FindCrypt.java` is invoked inside the Ghidra Script Manager or via headless execution.

```mermaid
sequenceDiagram
    participant User as "User / Ghidra Script Manager"
    participant FC as "FindCrypt.java"
    participant WM as "WorksetManager"
    participant UM as "UpdateManager"
    participant SE as "Scanning Engine"
    participant UI as "GuiHandler"

    User->>FC: "run()"
    FC->>UM: "Check for updates & state files"
    FC->>WM: "Initialize and load signature database"
    WM-->>FC: "Parsed crypto signatures"
    FC->>SE: "Execute memory scan heuristics"
    SE-->>FC: "Matched crypto entries"
    FC->>UI: "Populate TableChooserDialog & create bookmarks"
    UI-->>User: "Display results UI"
```
*Sources: [FindCrypt.java:1-137]()*

---

