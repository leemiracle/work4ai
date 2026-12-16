<!-- source: DeepWiki mcp.deepwiki.com · repo doronz88/fa · page 4 Loaders & Integrations · fetched 2026-11-16 -->

# Loaders & Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-app.yml](.github/workflows/python-app.yml)
- [.github/workflows/python-publish.yml](.github/workflows/python-publish.yml)
- [elf_loader.py](elf_loader.py)
- [fa/ida_plugin.py](fa/ida_plugin.py)
- [pyproject.toml](pyproject.toml)
- [tests/conftest.py](tests/conftest.py)

</details>



The Loaders & Integrations subsystem defines how the Firmware Analysis (FA) framework attaches to target binaries and analysis environments. FA supports multiple integration vectors: an interactive IDA Pro plugin, a standalone ELF parser using `pyelftools`, and a remote RPyC service launcher for external command execution. 

This is a parent page providing a high-level overview of the loader architecture. For deep technical details, refer to the respective child pages:
- [IDA Pro Plugin](#4.1)
- [RPyC Service & IDA Launcher](#4.2)
- [ELF Loader](#4.3)

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Interactive IDA GUI"] --> B["IDA Pro Plugin"]
        C["Standalone ELF Analysis"] --> D["ELF Loader"]
        E["Remote Execution"] --> F["RPyC Service & Launcher"]
    end

    subgraph "Code Entity Space"
        B --> G["IdaLoader fa/ida_plugin.py:61-66"]
        D --> H["ElfLoader elf_loader.py:7-10"]
        F --> I["FaService fa/service.py"]
    end
```
Sources: [fa/ida_plugin.py:61-66](), [elf_loader.py:7-10]()

---

## 4.1 IDA Pro Plugin

The IDA Pro integration acts as the primary host environment for FA, bridging the interpreter engine with IDA's IDB database, UI widgets, and navigation APIs. The core integration is managed by `IdaLoader` [fa/ida_plugin.py:61-66], which extends `fainterp.FaInterp` to inject IDA-specific capabilities such as waitboxes [fa/ida_plugin.py:189-198], automatic template signature creation from current functions [fa/ida_plugin.py:86-136], and IDB modification tracking.

Key features handled by the plugin include:
- **UI Forms & Actions:** Integrates custom forms for project selection, export options, and settings management.
- **Temporary Signatures:** Generates signatures on-the-fly from active functions in the disassembly view and stores them in temporary locations like `TEMP_SIG_FILENAME` [fa/ida_plugin.py:32].
- **Headless and Interactive Modes:** Supports running FA routines both interactively via IDA menu extensions or headlessly via command-line switches.

For detailed documentation on UI forms, plugin registration (`FAIDAPlugIn`), and resource packaging, see [IDA Pro Plugin](#4.1).

Sources: [fa/ida_plugin.py:32](), [fa/ida_plugin.py:61-66](), [fa/ida_plugin.py:86-198]()

---

## 4.2 RPyC Service & IDA Launcher

To enable external control and automated analysis pipelines that interact with active IDA Pro sessions, FA implements a client-server architecture using RPyC (Remote Python Call). 

The launcher subsystem (`fa/ida_launcher.py`) handles dynamic port allocation, terminal spawning, and bootstrapping an IPython session connected to a running IDA instance. On the server side, `FaService` exposes `FaInterp` methods remotely, allowing external scripts to query and mutate IDB databases without embedding directly inside IDA's internal thread model.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Shell Command"] --> B["IDA Launcher Script"]
        B --> C["RPyC Client"]
        C --> D["Remote IDA Service"]
    end

    subgraph "Code Entity Space"
        B --> E["ida_launcher.py"]
        D --> F["FaService fa/service.py"]
        D --> G["IdaLoader fa/ida_plugin.py:61-66"]
    end
```
Sources: [fa/ida_plugin.py:61-66](), [elf_loader.py:7-10]()

For complete instructions on configuring remote mode, spawning IPython shells, and managing port allocations, see [RPyC Service & IDA Launcher](#4.2).

---

## 4.3 ELF Loader

When IDA Pro is unavailable or when lightweight signature verification is required, FA provides a standalone ELF loader implemented in `elf_loader.py` [elf_loader.py:7-10]. 

`ElfLoader` subclasses `fainterp.FaInterp` and leverages `pyelftools` to parse ELF binaries directly from disk:
- **Segment Loading:** Iterates through ELF program headers and loads `PT_LOAD` segments into memory dictionaries (`self._segments`) mapped by virtual addresses [elf_loader.py:15-24].
- **Endianness Detection:** Automatically sets interpreter endianness based on ELF header metadata [elf_loader.py:17].
- **Command-Line Interface:** Implements a Click-based CLI entry point (`main`) that runs signature matching and outputs resolved symbols directly to stdout [elf_loader.py:30-47].

Because `ElfLoader` operates without an active IDA database (`ida_context`), commands requiring database mutation (such as `set-name` or `set-type`) are restricted or bypassed during standalone runs.

Sources: [elf_loader.py:7-50]()

For detailed usage examples of standalone execution and segment loading mechanics, see [ELF Loader](#4.3).

---

