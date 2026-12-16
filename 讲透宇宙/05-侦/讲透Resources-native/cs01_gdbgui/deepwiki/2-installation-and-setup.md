<!-- source: DeepWiki mcp.deepwiki.com · repo cs01/gdbgui · page 2 Installation and Setup · fetched 2026-11-16 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/index.md](docs/index.md)
- [docs/installation.md](docs/installation.md)
- [setup.py](setup.py)

</details>



This document provides high-level instructions for installing and setting up `gdbgui`, a browser-based frontend for the GNU Debugger (GDB). It covers supported platforms, core requirements, and an overview of installation paths.

## System Requirements

Before installing `gdbgui`, ensure your system meets the following prerequisites:

### Operating System Support
*   **Linux**: Fully supported (Ubuntu, Fedora, etc.) [setup.py:68-69]().
*   **macOS**: Supported, but requires GDB codesigning [setup.py:67](), [docs/installation.md:91-93]().
*   **Windows**: **Not supported** for versions 0.14.x and newer [setup.py:7-11](). Users on Windows must use legacy versions or a Linux compatibility layer like WSL.

### Core Dependencies
*   **Python**: Version **3.13 or newer** is required for the current codebase [setup.py:73]().
*   **GDB**: The GNU Debugger must be installed and accessible in your system path [docs/installation.md:78]().
*   **pip**: Version 8 or higher [docs/installation.md:80]().

Sources: [setup.py:6-11](), [setup.py:73](), [docs/installation.md:74-81]()

## Installation Methods

There are several ways to install `gdbgui` depending on your workflow. For a deep dive into these methods, see **[Installation Methods](#2.1)**.

| Method | Description | Recommendation |
| :--- | :--- | :--- |
| **pipx** | Installs `gdbgui` in an isolated virtual environment while making the binary available globally. | **Recommended** |
| **pip** | Standard Python package manager installation. | Use for virtualenvs |
| **Binary** | Standalone executable that bundles Python and dependencies. | Use if Python is unavailable |
| **pex** | Python Executable file containing the entire environment. | Advanced portability |

### Quick Start (pipx)
```bash
pipx install gdbgui
gdbgui
```

Sources: [docs/installation.md:5-73](), [setup.py:54-60]()

## Command-Line Configuration

`gdbgui` is configured primarily through CLI flags passed at startup. These options control networking (host/port), security (auth/SSL), and debugger behavior.

### Key CLI Entities
The following diagram maps CLI concepts to the internal `argparse` configuration:

**CLI Argument Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCmd["'gdbgui --port 8000 --gdb-cmd /usr/bin/gdb'"]
    end

    subgraph "Code Entity Space (gdbgui.cli)"
        Main["main() function"]
        Parser["argparse.ArgumentParser"]
        
        subgraph "Internal Arguments"
            ArgPort["--port"]
            ArgGdb["--gdb-cmd"]
            ArgHost["--host"]
            ArgRemote["--remote"]
        end
    end

    UserCmd --> Main
    Main --> Parser
    Parser --> ArgPort
    Parser --> ArgGdb
    Parser --> ArgHost
    Parser --> ArgRemote
```

For a complete list of all available flags and their effects on the backend server, see **[Command-Line Options](#2.2)**.

Sources: [setup.py:58](), [docs/installation.md:30]()

## Installation Architecture

When `gdbgui` is installed, it registers a console script entry point that links the terminal command to the Python backend.

**Entry Point to Backend Flow**
```mermaid
graph LR
    subgraph "Terminal"
        Bin["/usr/local/bin/gdbgui"]
    end

    subgraph "Python Environment (site-packages)"
        Pkg["gdbgui package"]
        CLI["gdbgui.cli:main"]
        App["gdbgui.app:app"]
    end

    subgraph "External Dependencies"
        GDB["gdb (System Process)"]
    end

    Bin -- "calls" --> CLI
    CLI -- "initializes" --> App
    App -- "spawns" --> GDB
```

The `console_scripts` configuration in `setup.py` ensures that typing `gdbgui` invokes the `main` function within the `gdbgui.cli` module [setup.py:54-60]().

Sources: [setup.py:54-60](), [docs/installation.md:30-33]()

## Verification

After installation, you can verify the setup by querying the version:

```bash
gdbgui --version
```

This version string is sourced from the internal `VERSION.txt` file [setup.py:20-24]().

Sources: [setup.py:20-24]()

---

