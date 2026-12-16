<!-- source: DeepWiki mcp.deepwiki.com · repo patois/genmc · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [genmc.py](genmc.py)

</details>



`genmc` is an IDAPython script and plugin hybrid designed to inspect and display Hex-Rays decompiler microcode [README.md:1-4](). It serves as an interactive utility for developers building microcode-based IDA Pro plugins, offering text, graph, and instruction-level tree views of the internal representation stages [README.md:3](). 

This parent page provides a high-level architectural overview of the plugin. For in-depth technical details, refer to the child pages linked below.

---

## 1.1. Installation and Usage

`genmc` can be executed directly as a standalone IDAPython script within IDA Pro or installed permanently as a user plugin [README.md:9-14](). Installation copies the script into the user's local IDA plugin directory via `install_plugin()` [README.md:9-11](). Once installed, it integrates into the IDA **Plugins** menu and can be invoked using the `Ctrl-Shift-M` hotkey combination [README.md:13-14](). 

The tool requires IDA Pro and Hex-Rays decompiler versions 7.3 or higher [README.md:16](). Python 3 is natively supported [README.md:18]().

For detailed instructions, prerequisites, and a demonstration of usage, see [Installation and Usage](#1.1).

Sources: `README.md:1-18`, `genmc.py:49-98`

---

## 1.2. Plugin Lifecycle and Entrypoints

The codebase supports dual entry modes: execution as a standard IDAPython script or loading as a compiled IDA plugin module [README.md:3](). Initialization checks compatibility against IDA SDK version requirements and initializes the Hex-Rays decompiler API [genmc.py:105-110](). 

Lifecycle management revolves around standard IDA plugin structures (`PLUGIN_ENTRY`, `plugin_t` lifecycle hooks) which handle initialization (`init`), execution (`run`), and termination (`term`), culminating in widget instantiation via routines like `create_mc_widget`.

```mermaid
graph TD
    A["IDA Host Environment"] -->|Loads Script/Plugin| B["is_compatible() genmc.py:105"]
    B -->|SDK >= 7.3| C["PLUGIN_ENTRY genmc.py"]
    C -->|User Invocation| D["run() plugin_t"]
    D -->|Opens Dialog| E["create_mc_widget()"]

    subgraph "Code Entity Space"
        B
        C
        D
        E
    end
```
*Figure 1: High-level lifecycle entrypoints mapping execution flow to code entities.*

For detailed implementation of entry points, initialization routines, and lifecycle hooks, see [Plugin Lifecycle and Entrypoints](#1.2).

Sources: `README.md:3`, `genmc.py:49-110`

---

## Big Picture Architecture

```mermaid
graph TD
    A["User Input Ctrl-Shift-M"] -->|Triggers| B["plugin_t.run()"]
    B -->|Prompts Maturity| C["MaturityForm"]
    C -->|Retrieves MBA| D["hr.gen_microcode()"]
    D -->|Renders Output| E["microcode_viewer_t"]
    D -->|Builds CFG| F["microcode_graphviewer_t"]
    D -->|Walks Operands| G["microcode_insnviewer_t"]

    subgraph "Code Entity Space"
        C
        D
        E
        F
        G
    end
```
*Figure 2: Overview of the microcode viewing pipeline and associated UI classes.*

For subsequent topics in the microcode generation pipeline, see [Microcode Generation Pipeline](../2) and [Viewers and UI](../3).

---

