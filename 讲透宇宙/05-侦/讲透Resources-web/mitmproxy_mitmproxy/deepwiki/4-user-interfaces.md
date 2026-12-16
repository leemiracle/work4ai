<!-- source: DeepWiki mcp.deepwiki.com · repo mitmproxy/mitmproxy · page 4 User Interfaces · fetched 2026-11-16 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mitmproxy/addons/__init__.py](mitmproxy/addons/__init__.py)
- [mitmproxy/options.py](mitmproxy/options.py)
- [mitmproxy/optmanager.py](mitmproxy/optmanager.py)
- [mitmproxy/tools/cmdline.py](mitmproxy/tools/cmdline.py)
- [mitmproxy/tools/main.py](mitmproxy/tools/main.py)
- [test/mitmproxy/data/addonscripts/custom_option.py](test/mitmproxy/data/addonscripts/custom_option.py)
- [test/mitmproxy/data/addonscripts/shutdown.py](test/mitmproxy/data/addonscripts/shutdown.py)
- [test/mitmproxy/test_optmanager.py](test/mitmproxy/test_optmanager.py)
- [test/mitmproxy/test_proxy.py](test/mitmproxy/test_proxy.py)
- [test/mitmproxy/tools/test_main.py](test/mitmproxy/tools/test_main.py)

</details>



This page provides a high-level overview of the three primary user interfaces provided by mitmproxy. While they share the same core proxy engine and addon architecture, each interface is optimized for a distinct operational workflow: interactive terminal navigation, graphical browser-based inspection, or automated command-line execution.

## Overview of Available User Interfaces

Mitmproxy separates core proxy event handling from the presentation layer. Each interface is driven by a specialized `Master` subclass that inherits from the base `mitmproxy.master.Master` class [mitmproxy/tools/main.py:42-50](), [mitmproxy/tools/main.py:146-174]().

1. **Console Interface (`mitmproxy`)**: An interactive terminal UI built using the `urwid` library, optimized for rapid keyboard-driven control [mitmproxy/tools/main.py:146-150]().
2. **Web Interface (`mitmweb`)**: A browser-based graphical UI utilizing a React frontend and a Tornado-based Python backend [mitmproxy/tools/main.py:170-174]().
3. **Command-line Interface (`mitmdump`)**: A non-interactive, headless tool designed for scripting, automated testing, and log output via the `Dumper` addon [mitmproxy/tools/main.py:153-167]().

### UI Architecture and Component Mapping

The following diagram bridges the natural language names of the user interfaces to their corresponding core code entities and shared state systems.

```mermaid
graph TD
    subgraph "Natural Language: User Interfaces"
        CLI["Command-line (mitmdump)"]
        Web["Web UI (mitmweb)"]
        Console["Console UI (mitmproxy)"]
    end

    subgraph "Code Entity Space: Masters"
        DumpMaster["class DumpMaster (mitmproxy/tools/dump.py)"]
        WebMaster["class WebMaster (mitmproxy/tools/web/master.py)"]
        ConsoleMaster["class ConsoleMaster (mitmproxy/tools/console/master.py)"]
        BaseMaster["class Master (mitmproxy/master.py)"]
    end

    subgraph "Shared Subsystems"
        OptMgr["class Options (mitmproxy/options.py)"]
    end

    CLI --> DumpMaster
    Web --> WebMaster
    Console --> ConsoleMaster

    DumpMaster -- "inherits" --> BaseMaster
    WebMaster -- "inherits" --> BaseMaster
    ConsoleMaster -- "inherits" --> BaseMaster

    ConsoleMaster -- "uses" --> OptMgr
    WebMaster -- "uses" --> OptMgr
```
Sources: [mitmproxy/tools/main.py:42-174](), [mitmproxy/options.py:12-37]()

---

## Console Interface (mitmproxy) {#4.1}

The console interface provides a feature-rich, windowed terminal environment built on `urwid`. It manages flow lists, detail inspectors, command editing, and custom palettes through `ConsoleMaster`.

For detailed information on the Urwid widget hierarchy, window stack management, keybindings, and command line integration, see the **[Console Interface (mitmproxy)](#4.1)** child page.

Sources: [mitmproxy/tools/main.py:146-150]()

---

## Web Interface (mitmweb) {#4.2}

`mitmweb` provides a browser-based UI backed by a Tornado application (`WebMaster`) that communicates state changes and flow data to a React frontend via WebSockets and REST endpoints.

For detailed documentation on the Tornado backend, JSON flow serialization, authentication, and React frontend components (including child topics such as React Frontend Components [4.2.1] and Frontend State Management [4.2.2]), see the **[Web Interface (mitmweb)](#4.2)** child page.

Sources: [mitmproxy/tools/main.py:170-174]()

---

## Command-line Interface (mitmdump) {#4.3}

`mitmdump` is mitmproxy's headless interface. It executes without any interactive UI components, relying instead on stream filters, log handlers, and dumpers to print or export intercepted traffic.

For detailed information on headless master initialization (`DumpMaster`), flow formatting output, and HAR export workflows, see the **[Command-line Interface (mitmdump)](#4.3)** child page.

Sources: [mitmproxy/tools/main.py:153-167]()

---

## Shared UI Subsystems and Options

All three interfaces rely on common core data structures and reactive option management systems (`OptManager`) to govern behavior and display filters [mitmproxy/optmanager.py:99-110]().

| Component | Code Entity | Role in User Interfaces |
| :--- | :--- | :--- |
| **Option Manager** | `mitmproxy.optmanager.OptManager` | Manages configuration states, type validation, and reactive updates for UI settings [mitmproxy/optmanager.py:99-110]() |
| **Options Definitions** | `mitmproxy.options.Options` | Defines global options for proxy ports, modes, and filtering [mitmproxy/options.py:12-37]() |

Sources: [mitmproxy/optmanager.py:99-110](), [mitmproxy/options.py:12-37]()

---

