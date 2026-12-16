<!-- source: DeepWiki mcp.deepwiki.com · repo gaasedelen/tenet · page 3 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/tenet/ui/hex_view.py](plugins/tenet/ui/hex_view.py)
- [plugins/tenet/ui/palette.py](plugins/tenet/ui/palette.py)
- [plugins/tenet/ui/reg_view.py](plugins/tenet/ui/reg_view.py)
- [plugins/tenet/ui/resources/themes/horizon.json](plugins/tenet/ui/resources/themes/horizon.json)
- [plugins/tenet/ui/trace_view.py](plugins/tenet/ui/trace_view.py)

</details>



This document provides an overview of Tenet's user interface components, explaining how they work together to create a cohesive execution trace analysis experience. For information about the trace data system that powers these components, see [Trace System](#2).

The UI consists of several key components, each specialized for a specific aspect of trace analysis:

1. **TraceView** - Visualizes the execution timeline
2. **RegisterView** - Displays CPU register states
3. **HexView** - Shows memory contents and access patterns
4. **StackView** - Specialized memory view for stack analysis
5. **Theme System** - Provides consistent visual styling

## UI Architecture Overview

Tenet's UI follows a Model-View-Controller (MVC) pattern with a few exceptions.

```mermaid
graph TD
    subgraph "UI Components"
        TV["TraceView"]
        RV["RegisterView"]
        HV["HexView"]
        SV["StackView"]
    end
    
    subgraph "Controllers"
        BP["BreakpointController"]
        Reg["RegisterController"]
        Mem["MemoryController"]
        Stack["StackController"]
    end
    
    subgraph "Models"
        BPM["BreakpointModel"]
        RegM["RegistersModel"]
        MemM["HexModel"]
    end
    
    subgraph "Core"
        TR["TraceReader"]
        TC["TenetContext"]
    end
    
    RV --> Reg
    HV --> Mem
    SV --> Stack
    
    BP --> BPM
    Reg --> RegM
    Mem --> MemM
    Stack --> MemM
    
    TR --> TV
    TR --> RV
    TR --> HV
    TR --> SV
    
    TC --> TR
    TC --> BP
    TC --> Reg
    TC --> Mem
    TC --> Stack
```

Sources: [plugins/tenet/ui/trace_view.py:10-18](), [plugins/tenet/ui/reg_view.py:7-16](), [plugins/tenet/ui/hex_view.py:8-15]()

## Component Interactions

The UI components communicate through controllers and events to provide a synchronized view of the execution trace:

```mermaid
sequenceDiagram
    participant User
    participant TraceView
    participant RegisterView
    participant HexView
    participant TraceReader
    
    User->>TraceView: Select execution point
    TraceView->>TraceReader: seek(idx)
    TraceReader-->>RegisterView: idx_changed event
    RegisterView->>RegisterView: refresh()
    TraceReader-->>HexView: idx_changed event
    HexView->>HexView: refresh()
    
    User->>RegisterView: Double-click IP
    RegisterView->>BreakpointController: set_ip_breakpoint()
    BreakpointController-->>TraceView: breakpoints_changed event
    TraceView->>TraceView: _refresh_trace_highlights()
    
    User->>HexView: Set memory breakpoint
    HexView->>BreakpointController: pin_memory()
    BreakpointController-->>TraceView: breakpoints_changed event
    TraceView->>TraceView: _refresh_trace_highlights()
```

Sources: [plugins/tenet/ui/trace_view.py:191-204](), [plugins/tenet/ui/reg_view.py:118](), [plugins/tenet/ui/hex_view.py:367-467]()

## TraceView Component

The TraceView provides a visual timeline of program execution, allowing navigation through the trace and highlighting important events.

```mermaid
graph TD
    subgraph "TraceView Structure"
        TB["TraceBar"]
        VIZ["Visualization Modes"]
        SEL["Selection Management"]
        NAV["Navigation"]
    end
    
    subgraph "Events Highlighted"
        EXEC["Execution Breakpoints"]
        READ["Memory Reads"]
        WRITE["Memory Writes"]
    end
    
    subgraph "Visualization Modes"
        DENSE["Dense View"]
        CELL["Cell View"]
    end
    
    TB --> VIZ
    TB --> SEL
    TB --> NAV
    
    VIZ --> DENSE
    VIZ --> CELL
    
    DENSE --> EXEC
    DENSE --> READ
    DENSE --> WRITE
    
    CELL --> EXEC
    CELL --> READ
    CELL --> WRITE
```

The TraceBar offers two visualization modes:
- **Dense View** - Used when zoomed out, showing execution as simple lines
- **Cell View** - Used when zoomed in, showing individual instructions as distinct cells

Sources: [plugins/tenet/ui/trace_view.py:28-32](), [plugins/tenet/ui/trace_view.py:142-161](), [plugins/tenet/ui/trace_view.py:857-873](), [plugins/tenet/ui/trace_view.py:899-956]()

## RegisterView Component

The RegisterView displays CPU register states at the current execution position and provides navigation tools to track register changes.

```mermaid
graph TD
    subgraph "RegisterView Structure"
        RV["RegisterView"]
        RA["RegisterArea"]
        TS["TimestampShell"]
    end
    
    subgraph "RegisterArea Features"
        RN["Register Names"]
        RVAL["Register Values"]
        RARR["Navigation Arrows"]
    end
    
    subgraph "Highlighting"
        RC["Value Changes"]
        RS["User Selection"]
        BP["IP Breakpoint Match"]
    end
    
    RV --> RA
    RV --> TS
    
    RA --> RN
    RA --> RVAL
    RA --> RARR
    
    RVAL --> RC
    RVAL --> RS
    RVAL --> BP
```

Key features:
- Displays register values at the current execution point
- Highlights changes from the previous instruction
- Provides navigation arrows to find next/previous register value changes
- Special highlighting for IP register when it matches a breakpoint
- Timestamp display showing the current trace position

Sources: [plugins/tenet/ui/reg_view.py:7-35](), [plugins/tenet/ui/reg_view.py:84-88](), [plugins/tenet/ui/reg_view.py:409-494]()

## HexView Component

The HexView displays memory contents at the current execution point and visualizes memory accesses.

```mermaid
graph TD
    subgraph "HexView Structure"
        HV["HexView"]
        AD["Address Column"]
        HX["Hex Data Column"]
        AX["ASCII Column"]
    end
    
    subgraph "Data Formats"
        BY["Byte Format"]
        DW["Dword Format"]
        QW["Qword Format"]
        MG["Magic/Pointer Format"]
    end
    
    subgraph "Highlighting"
        MR["Memory Reads"]
        MW["Memory Writes"]
        MB["Memory Breakpoints"]
        US["User Selection"]
    end
    
    HV --> AD
    HV --> HX
    HV --> AX
    
    HX --> BY
    HX --> DW
    HX --> QW
    HX --> MG
    
    HX --> MR
    HX --> MW
    HX --> MB
    HX --> US
```

Key features:
- Shows memory contents in various formats (byte, dword, qword, or automatic pointer detection)
- Highlights memory reads and writes
- Displays active memory breakpoints
- Allows selection of memory regions for analysis
- Provides context menu for navigation and breakpoint operations

Sources: [plugins/tenet/ui/hex_view.py:8-16](), [plugins/tenet/ui/hex_view.py:684-720](), [plugins/tenet/ui/hex_view.py:806-972]()

## Theming System

Tenet includes a flexible theming system that provides consistent visual styling across all UI components.

```mermaid
graph TD
    subgraph "Theme System Components"
        PP["PluginPalette"]
        TF["Theme JSON Files"]
        TC["Theme Colors"]
        TH["Theme Hints"]
    end
    
    subgraph "Theme Sources"
        PT["Plugin Themes"]
        UT["User Themes"]
    end
    
    subgraph "UI Components"
        TV["TraceView"]
        RV["RegisterView"]
        HV["HexView"]
    end
    
    PT --> TF
    UT --> TF
    
    TF --> PP
    TH --> PP
    
    PP --> TC
    
    TC --> TV
    TC --> RV
    TC --> HV
```

Key features:
- Theme definitions stored in JSON files
- Support for both built-in and user-defined themes
- Automatic selection of appropriate theme based on disassembler theme
- Theme change notifications to update all UI components

Sources: [plugins/tenet/ui/palette.py:19-26](), [plugins/tenet/ui/resources/themes/horizon.json:1-94](), [plugins/tenet/ui/palette.py:94-96]()

## UI Components Table

| Component | Primary Class | Purpose | Key Features |
|-----------|--------------|---------|--------------|
| TraceView | `TraceBar` | Visualize execution timeline | Zoom levels, event highlighting, selection |
| RegisterView | `RegisterView` | Display CPU register states | Register highlighting, navigation arrows, timestamp |
| HexView | `HexView` | Show memory contents | Multiple formats, memory access visualization, breakpoints |
| StackView | (Extends HexView) | Analyze stack contents | Stack-specific visualization and navigation |
| Theme System | `PluginPalette` | Provide consistent styling | JSON theme files, automatic theme selection |

Sources: [plugins/tenet/ui/trace_view.py:28-32](), [plugins/tenet/ui/reg_view.py:7-10](), [plugins/tenet/ui/hex_view.py:8-15](), [plugins/tenet/ui/palette.py:19-26]()

## Color Palettes and Theme Elements

Tenet's theming system defines colors for various UI elements:

```mermaid
graph LR
    subgraph "Theme Color Categories"
        SELECT["Selection Colors"]
        REG["Register Colors"]
        HEX["Hex View Colors"]
        TRACE["Trace Colors"]
        BREAK["Breakpoint Colors"]
        NAV["Navigation Colors"]
    end
    
    subgraph "Theme File Structure"
        NAME["Theme Name"]
        COLORS["Color Definitions"]
        FIELDS["Field Mappings"]
    end
    
    NAME --> COLORS
    COLORS --> FIELDS
    
    FIELDS --> SELECT
    FIELDS --> REG
    FIELDS --> HEX
    FIELDS --> TRACE
    FIELDS --> BREAK
    FIELDS --> NAV
```

The theme system allows for extensive customization of the UI appearance while maintaining consistency across components.

Sources: [plugins/tenet/ui/resources/themes/horizon.json:39-93](), [plugins/tenet/ui/palette.py:384-417]()

## UI Event Flow

The following diagram illustrates how user interactions trigger events and updates across the UI:

```mermaid
graph TD
    subgraph "User Actions"
        CLICK["Click in TraceView"]
        REGSEL["Select Register"]
        MEMSEL["Select Memory"]
        SETBP["Set Breakpoint"]
    end
    
    subgraph "Event Processing"
        SEEK["TraceReader.seek()"]
        IDXCHG["idx_changed Event"]
        BPCHG["breakpoints_changed Event"]
    end
    
    subgraph "UI Updates"
        UPDTR["Update TraceView"]
        UPDREG["Update RegisterView"]
        UPDHEX["Update HexView"]
    end
    
    CLICK --> SEEK
    REGSEL --> SEEK
    MEMSEL --> SEEK
    
    SETBP --> BPCHG
    
    SEEK --> IDXCHG
    
    IDXCHG --> UPDTR
    IDXCHG --> UPDREG
    IDXCHG --> UPDHEX
    
    BPCHG --> UPDTR
```

Sources: [plugins/tenet/ui/trace_view.py:654-659](), [plugins/tenet/ui/reg_view.py:391-400](), [plugins/tenet/ui/hex_view.py:645-651]()

## Summary

Tenet's user interface provides a comprehensive set of tools for analyzing execution traces:

- **TraceView** visualizes the execution timeline and important events
- **RegisterView** displays and tracks changes in CPU register states
- **HexView** shows memory contents and access patterns
- **Theme System** ensures a consistent and customizable visual appearance

These components work together to provide an integrated trace analysis experience, allowing users to navigate through program execution, track changes in program state, and analyze memory access patterns.

For detailed information about specific UI components, see the following sections:
- [Trace View](#3.1)
- [Register View](#3.2)
- [Memory View](#3.3)
- [Stack View](#3.4)
- [Theming System](#3.5)

---

