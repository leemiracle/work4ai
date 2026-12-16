<!-- source: DeepWiki mcp.deepwiki.com · repo qemu/qemu · page 8 User Interface and Management · fetched 2026-11-19 -->

# User Interface and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [block/monitor/block-hmp-cmds.c](block/monitor/block-hmp-cmds.c)
- [hmp-commands-info.hx](hmp-commands-info.hx)
- [hmp-commands.hx](hmp-commands.hx)
- [include/block/block-hmp-cmds.h](include/block/block-hmp-cmds.h)
- [include/monitor/hmp.h](include/monitor/hmp.h)
- [include/monitor/monitor.h](include/monitor/monitor.h)
- [include/monitor/qmp-helpers.h](include/monitor/qmp-helpers.h)
- [include/ui/console.h](include/ui/console.h)
- [include/ui/egl-helpers.h](include/ui/egl-helpers.h)
- [include/ui/gtk.h](include/ui/gtk.h)
- [include/ui/qemu-spice-module.h](include/ui/qemu-spice-module.h)
- [include/ui/qemu-spice.h](include/ui/qemu-spice.h)
- [include/ui/sdl2.h](include/ui/sdl2.h)
- [include/ui/shader.h](include/ui/shader.h)
- [include/ui/spice-display.h](include/ui/spice-display.h)
- [include/ui/surface.h](include/ui/surface.h)
- [monitor/fds.c](monitor/fds.c)
- [monitor/hmp-cmds.c](monitor/hmp-cmds.c)
- [monitor/hmp.c](monitor/hmp.c)
- [monitor/monitor-internal.h](monitor/monitor-internal.h)
- [monitor/monitor.c](monitor/monitor.c)
- [monitor/qmp-cmds-control.c](monitor/qmp-cmds-control.c)
- [monitor/qmp-cmds.c](monitor/qmp-cmds.c)
- [monitor/qmp.c](monitor/qmp.c)
- [stubs/fdset.c](stubs/fdset.c)
- [stubs/monitor-internal.c](stubs/monitor-internal.c)
- [ui/cocoa.m](ui/cocoa.m)
- [ui/console-gl.c](ui/console-gl.c)
- [ui/console.c](ui/console.c)
- [ui/curses.c](ui/curses.c)
- [ui/egl-headless.c](ui/egl-headless.c)
- [ui/egl-helpers.c](ui/egl-helpers.c)
- [ui/gtk-egl.c](ui/gtk-egl.c)
- [ui/gtk-gl-area.c](ui/gtk-gl-area.c)
- [ui/gtk.c](ui/gtk.c)
- [ui/keymaps.c](ui/keymaps.c)
- [ui/keymaps.h](ui/keymaps.h)
- [ui/sdl2-2d.c](ui/sdl2-2d.c)
- [ui/sdl2-gl.c](ui/sdl2-gl.c)
- [ui/sdl2-input.c](ui/sdl2-input.c)
- [ui/sdl2.c](ui/sdl2.c)
- [ui/shader.c](ui/shader.c)
- [ui/spice-core.c](ui/spice-core.c)
- [ui/spice-display.c](ui/spice-display.c)
- [ui/spice-module.c](ui/spice-module.c)
- [ui/ui-hmp-cmds.c](ui/ui-hmp-cmds.c)
- [ui/ui-qmp-cmds.c](ui/ui-qmp-cmds.c)
- [util/osdep.c](util/osdep.c)

</details>



This document covers QEMU's user interface and management systems, which provide both human-readable and machine-readable interfaces for controlling and introspecting running QEMU instances. QEMU offers multiple ways to interact with virtual machines, including graphical interfaces, text-based consoles, and programmatic APIs.

The monitor system forms the core infrastructure enabling interactive control, automation, and debugging capabilities, while various display backends provide visual interaction with the guest system.

For information about system initialization and command-line processing, see [System Initialization](#11). For details on live migration management interfaces, see [Live Migration](#10).

---

## Monitor System Architecture

QEMU's monitor system is the fundamental interface for managing and controlling virtual machines. It provides two primary protocols:

- **Human Monitor Protocol (HMP)**: A text-based, human-friendly command line interface.
- **QEMU Machine Protocol (QMP)**: A JSON-based protocol optimized for programmatic interaction and automation.

Both protocols share a common core monitoring infrastructure (`Monitor`, `MonitorHMP`, `MonitorQMP`) implemented in `monitor/monitor.c` and `monitor/monitor-internal.h`, while differing in how commands are parsed, dispatched, and responses are delivered.

Title: "Monitor System Core Architecture"
```mermaid
graph TB
    subgraph "Monitor_Core_Infrastructure"
        Monitor["Monitor"]
        MonitorHMP["MonitorHMP"]
        MonitorQMP["MonitorQMP"]
        
        Monitor --> MonitorHMP
        Monitor --> MonitorQMP
    end
    
    subgraph "Character_Device_Layer"
        CharBackend["CharBackend"]
        Chardev["Chardev"]
        
        CharBackend --> Chardev
    end
    
    subgraph "Command_Processing"
        HMPCommands["hmp_cmds"]
        QMPCommands["qmp_commands"]
        HMPCommand_Struct["HMPCommand"]
        
        HMPCommands --> HMPCommand_Struct
    end
    
    subgraph "IO_and_Threading"
        IOThread["mon_iothread"]
        QMPDispatcher["qmp_dispatcher_co"]
    end
    
    Monitor --> CharBackend
    MonitorHMP --> HMPCommands
    MonitorQMP --> QMPCommands
    MonitorQMP --> QMPDispatcher
    IOThread --> QMPDispatcher
```

Sources: [monitor/monitor-internal.h:9-30](), [monitor/hmp-cmds.c:51-54](), [monitor/qmp.c:75-80](), [monitor/monitor.c:56-66]()

### Monitor Data Structures

| Structure      | Description                                                                                     | Location                             |
|----------------|-------------------------------------------------------------------------------------------------|------------------------------------|
| `Monitor`      | Common base structure holding generic monitor state and references to backends, commands, etc. | [include/monitor/monitor.h:11-20]() |
| `MonitorHMP`   | Extends `Monitor` for text-based human interface, includes a `ReadLineState` for CLI handling. | [monitor/hmp.c:40-60]()             |
| `MonitorQMP`   | Extends `Monitor` for JSON-based protocol, includes JSON message parser and coroutine dispatcher. | [monitor/qmp.c:75-120]()            |
| `HMPCommand`   | Defines command properties for HMP including name, arguments, help text, and handler function. | [monitor/monitor-internal.h:50-75]() |
| `hmp_cmds`     | Array of `HMPCommand` entries defining all available HMP commands, populated from `.hx` files.  | [monitor/hmp-cmds.c:45-60]()       |

Sources: [include/monitor/monitor.h:1-20](), [monitor/monitor-internal.h:9-75](), [monitor/hmp-cmds.c:45-54]()

For in-depth discussion, usage, and extension details see [Monitor System (HMP/QMP)](#8.1).

---

## Human Monitor Protocol (HMP)

The Human Monitor Protocol (HMP) offers a command-line interface for QEMU management primarily oriented towards human users. It supports interactive features like command history, completion, synchronous execution, and reporting.

HMP commands enter through `readline` input loops which invoke `handle_hmp_command` to parse and dispatch execution against structures defined in `monitor/hmp-cmds.c` and `.hx` files (`[hmp-commands.hx:9-16]()`).

Title: "HMP Command Processing Flow"
```mermaid
graph TB
    subgraph "Command_Input_Processing"
        ReadLine["readline_start"]
        HandleHMP["handle_hmp_command"]
    end
    
    subgraph "Command_Lookup_and_Execution"
        FindCmd["lookup_cmd"]
        ExecCmd["hmp_quit, hmp_stop"]
    end
    
    subgraph "Command_Definitions"
        HMPCmds["hmp_cmds"]
        HMPCommandsHX["hmp-commands.hx"]
        HMPInfoHX["hmp-commands-info.hx"]
    end
    
    ReadLine --> HandleHMP
    HandleHMP --> FindCmd
    FindCmd --> ExecCmd
    
    FindCmd --> HMPCmds
    HMPCmds --> HMPCommandsHX
    HMPCmds --> HMPInfoHX
```

Sources: [monitor/hmp-cmds.c:45-54](), [hmp-commands.hx:9-16](), [monitor/hmp.c:138-148]()

Sources: [monitor/hmp-cmds.c:100-200](), [hmp-commands.hx:1-250](), [hmp-commands-info.hx:1-250]()

---

## QEMU Machine Protocol (QMP)

QMP provides a structured JSON-based management protocol designed for automation and tooling integration. It supports asynchronous command dispatch, event notifications, and strict adherence to QAPI schemas (`[monitor/qmp.c:75-160]`).

A dedicated coroutine (`qmp_dispatcher_co` in `monitor/monitor.c`) serializes incoming JSON requests parsed via `json_message_parser`.

| Component            | File                     | Role                                             |
|----------------------|--------------------------|--------------------------------------------------|
| `qmp_dispatcher_co`  | [monitor/monitor.c:56-66]() | Process coroutine for QMP commands               |
| `json_message_parser` | [monitor/qmp.c:150-160]()   | Parses input JSON, triggers command dispatch     |
| `handle_qmp_command` | [monitor/qmp.c:150-160]()   | Callback queues request for execution             |

Sources: [monitor/monitor.c:56-66](), [monitor/qmp.c:63-92](), [monitor/qmp.c:150-160]()

For elaboration on QMP internals and usage, see [Monitor System (HMP/QMP)](#8.1).

---

## Display and UI Backends

QEMU supports various graphical and text-based display backends implementing the `DisplayChangeListener` interface (`[include/ui/console.h:176-209]`), providing framebuffer updates, input handling, and cursor management.

The central `QemuConsole` abstraction (`[ui/console.c:49-65]`) represents a display console managed by `DisplayState`, which routes updates to backends such as GTK (`[ui/gtk.c]()`), SDL2 (`[ui/sdl2.c]()`), Cocoa (`[ui/cocoa.m]()`), and Curses (`[ui/curses.c]()`).

Title: "Display Console and Listener Architecture"
```mermaid
graph TB
    subgraph "Console_Core"
        QemuConsole["QemuConsole"]
        GraphicConsole["QemuGraphicConsole"]
        DisplayState["DisplayState"]
    end
    
    subgraph "UI_Backends"
        GTK["ui/gtk.c"]
        SDL2["ui/sdl2.c"]
        Cocoa["ui/cocoa.m"]
        Curses["ui/curses.c"]
    end
    
    QemuConsole --> DisplayState
    DisplayState --> GTK
    DisplayState --> SDL2
    DisplayState --> Cocoa
    DisplayState --> Curses
```

Sources: [ui/console.c:49-75](), [include/ui/console.h:12-23](), [ui/gtk.c:148-184]()

For detailed functionality, implementations, and extensions refer to [Display and UI Backends](#8.2).

---

## QEMU Guest Agent

The QEMU Guest Agent (`qemu-ga`) runs inside guest VMs, providing a communication channel via virtio-serial to the host for executing guest-side commands. It implements QAPI schemas (`[qga/qapi-schema.json]`) and platform-specific handlers for POSIX (`[qga/commands-posix.c]`) and Windows (`[qga/commands-win32.c]`).

For comprehensive details, consult [QEMU Guest Agent](#8.3).

---

# Summary Diagram: User Interface and Management Components Bridge

Title: "User Interface and Management Component Bridge"
```mermaid
graph TB
    subgraph "User Interaction"
        HMP["HMP CLI"]
        QMP["QMP JSON API"]
        QGA["QEMU Guest Agent"]
        DisplayBackends["Display & UI Backends"]
    end

    subgraph "Codebase Entities"
        Monitor["monitor/monitor.c\nMonitor, MonitorHMP, MonitorQMP"]
        HmpCmds["monitor/hmp-cmds.c\nhmp_cmds, HMPCommand"]
        QmpCore["monitor/qmp.c\nqmp_dispatcher_co, json_message_parser"]
        UiConsole["ui/console.c\nQemuConsole, DisplayState"]
        GtkUi["ui/gtk.c\nGTK Backend"]
        SdlUi["ui/sdl2.c\nSDL2 Backend"]
        CocoaUi["ui/cocoa.m\nCocoa Backend"]
        GuestAgent["qga/commands-posix.c,\nqga/commands-win32.c"]
    end

    HMP --> HmpCmds
    QMP --> QmpCore
    QGA --> GuestAgent
    DisplayBackends --> UiConsole
    UiConsole --> GtkUi
    UiConsole --> SdlUi
    UiConsole --> CocoaUi
    Monitor --> HmpCmds
    Monitor --> QmpCore
```

Sources: [monitor/monitor-internal.h:9-75](), [monitor/monitor.c:56-66](), [monitor/hmp-cmds.c:45-60](), [monitor/qmp.c:75-160](), [ui/console.c:49-228](), [include/ui/console.h:1-209](), [ui/gtk.c:100-254](), [ui/sdl2.c:83-133](), [ui/cocoa.m:117-127]()

---

This page has three detailed child pages that cover specific areas:

- [Monitor System (HMP/QMP)](#8.1) — Details the architecture, command handling, QAPI schema, and event generation for the HMP and QMP monitor protocols.
- [Display and UI Backends](#8.2) — Explains console abstractions, graphical backends (SDL, GTK, Cocoa), remote displays (Spice, VNC), and device emulation for graphics hardware.
- [QEMU Guest Agent](#8.3) — Describes the in-guest agent architecture, communication protocols, platform-specific commands, and snapshot integration.

---

**Sources:**  
- [monitor/monitor-internal.h:9-75]()  
- [monitor/monitor.c:56-66]()  
- [monitor/hmp-cmds.c:45-60]()  
- [monitor/qmp.c:75-160]()  
- [hmp-commands.hx:1-150]()  
- [hmp-commands-info.hx:1-250]()  
- [ui/console.c:49-228]()  
- [include/ui/console.h:1-209]()  
- [ui/gtk.c:100-254]()  
- [ui/sdl2.c:83-133]()  
- [ui/cocoa.m:117-127]()

---

