<!-- source: DeepWiki mcp.deepwiki.com · repo ElykDeer/nehebn2 · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo.gif](demo.gif)
- [nehebn2.py](nehebn2.py)
- [readme.md](readme.md)

</details>



Nehebn2 (NEarlyHEadlessBinaryNinja2) is a lightweight, curses-based Text User Interface (TUI) front-end designed to interface with Binary Ninja's headless Python API [readme.md:1-10](). It bridges the gap between fully headless scripting environments and heavy graphical user interfaces, offering a terminal-native workspace featuring linear disassembly [readme.md:14](), cross-references [readme.md:15](), a scrollable function list [readme.md:16](), a hex view [readme.md:17](), and customizable keybindings [readme.md:20](). 

This parent page provides a high-level summary of the system architecture and repository layout. For more granular instructions and technical mechanics, consult the child pages linked below.

- [Getting Started](#1.1) — Installation requirements, headless license prerequisites, execution syntax, and settings configuration.
- [Application Entrypoint and Main Loop](#1.2) — Deep dive into `nehebn2.py`, argument parsing, initialization, analysis progress loops, input debuffering, and curses rendering ticks.

---

## High-Level Architecture

The Nehebn2 architecture centers around a main execution loop managed by `nehebn2.py`, which initializes the curses wrapper, loads the target binary via Binary Ninja's API [nehebn2.py:23](), displays an analysis progress bar [nehebn2.py:25-42](), and instantiates the core application state machine (`ProgramState`) [nehebn2.py:43](). 

```mermaid
graph TD
    subgraph "CLI Layer"
        A["nehebn2.py:main"] -->|Parses Arguments| B["argparse.ArgumentParser"]
    end
    subgraph "Binary Ninja Headless API"
        A -->|Loads Binary| C["binja.BinaryViewType.get_view_of_file"]
        C -->|Updates Analysis| D["binja.BinaryView.update_analysis"]
    end
    subgraph "Curses TUI Engine"
        A -->|Wraps Terminal| E["curses.wrapper"]
        E -->|Event & Input Loop| F["stdscr.getkey"]
        F -->|Delegates Input| G["components.ProgramState.parseInput"]
        E -->|Render Tick| H["components.ProgramState.render"]
    end

    style A fill:none,stroke:none
    style C fill:none,stroke:none
    style E fill:none,stroke:none
```

**Sources:** `nehebn2.py:13-74`, `readme.md:1-10`

---

## Repository Layout and Core Modules

The repository is structured around a central entrypoint script and a `components` package that handles state management, UI views, configuration, and rendering utilities. 

- `nehebn2.py`: Application entry point, command-line argument handling, loading progress display, and the primary input/render event loop [nehebn2.py:1-74].
- `components/`: Contains the modular subsystems, including context managers (`ProgramState`), view renderers (Linear, Hex, CFG, LeftSideBar), settings management, and curses utility helpers.

For details on the specific view implementations and configuration schemas, see the overarching wiki structure.

**Sources:** `nehebn2.py:1-74`, `readme.md:1-59`

---

