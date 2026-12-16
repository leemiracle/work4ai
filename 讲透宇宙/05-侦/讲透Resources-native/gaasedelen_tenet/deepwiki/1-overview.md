<!-- source: DeepWiki mcp.deepwiki.com · repo gaasedelen/tenet · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugins/tenet/context.py](plugins/tenet/context.py)
- [plugins/tenet/core.py](plugins/tenet/core.py)
- [screenshots/tenet_overview.gif](screenshots/tenet_overview.gif)
- [tracers/README.md](tracers/README.md)

</details>



This page provides a high-level introduction to Tenet, an execution trace analysis plugin for reverse engineers. Tenet enables intuitive exploration of program execution through a set of specialized interfaces and navigation controls, allowing analysts to move bidirectionally through recorded execution traces while correlating code, memory, and register states.

## What is Tenet?

Tenet is an IDA Pro plugin designed to make analyzing execution traces more intuitive and efficient. While most debugging interfaces only allow forward execution, Tenet provides the ability to freely navigate backward and forward through time within a recorded execution trace, effectively allowing you to "rewind" program execution. 

The plugin's primary goal is to provide natural, human-oriented controls for navigating complex execution flows, with specialized interfaces for correlating code, memory, and register states at any point in the execution timeline.

### Tenet System Architecture

```mermaid
graph TD
    subgraph "Disassembler Integration"
        IDA["IDA Pro"]
        DisAPI["Disassembler API"]
    end
    
    subgraph "Core Components"
        Core["TenetCore"]
        Context["TenetContext"]
        Reader["TraceReader"]
        Analysis["TraceAnalysis"]
    end
    
    subgraph "Controllers"
        BP["BreakpointController"]
        Reg["RegisterController"]
        Mem["MemoryController"]
        Stack["StackController"]
    end
    
    subgraph "UI Components"
        TraceV["TraceDock/TraceView"]
        RegV["RegisterView"]
        MemV["MemoryView"]
        StackV["StackView"]
    end
    
    IDA --- DisAPI
    DisAPI --- Core
    Core --- Context
    
    Context --- Reader
    Context --- BP
    Context --- Reg
    Context --- Mem
    Context --- Stack
    Context --- TraceV
    
    Reader --- Analysis
    
    BP --- TraceV
    Reg --- RegV
    Mem --- MemV
    Stack --- StackV
    
    Reader --- RegV
    Reader --- MemV
    Reader --- StackV
```

Sources: [plugins/tenet/core.py:26-257](), [plugins/tenet/context.py:43-428]()

The architecture of Tenet consists of several layers:

1. **Core Layer**: Manages plugin initialization, UI integration, and coordinates database-specific contexts
   - `TenetCore`: The foundation of the plugin responsible for loading/unloading and hooking into the disassembler
   - `TenetContext`: Manages database-specific state and components

2. **Trace Processing Layer**: Handles loading, analyzing, and providing access to trace data
   - `TraceReader`: Provides API for navigating and querying trace data
   - `TraceAnalysis`: Analyzes traces to detect features like ASLR slides

3. **Controller Layer**: Manages different aspects of trace interaction
   - `BreakpointController`: Manages execution and memory breakpoints
   - `RegisterController`: Tracks register states and register-based navigation
   - `MemoryController`: Manages memory view and memory-based navigation
   - `StackController`: Specializes in stack memory visualization and navigation

4. **UI Layer**: Provides interfaces for visualization and user interaction
   - `TraceDock`/`TraceView`: Timeline visualization and navigation
   - `RegisterView`: Displays register states
   - `MemoryView`: Shows memory contents
   - `StackView`: Specialized view for stack memory

### Data Flow Architecture

```mermaid
flowchart TD
    subgraph "Input"
        RawTrace["Raw Text Trace Files"]
    end

    subgraph "Processing"
        TraceFile["TraceFile"]
        Analysis["TraceAnalysis"]
    end

    subgraph "Storage"
        TTFile[".tt Compressed Trace"]
        Segments["TraceSegments"]
    end

    subgraph "Access"
        Reader["TraceReader"]
    end

    subgraph "Visualization"
        TViz["TraceView/Timeline"]
        RViz["RegisterView"]
        MViz["MemoryView"]
        SViz["StackView"]
    end

    RawTrace --> TraceFile
    TraceFile --> TTFile
    TraceFile --> Segments
    TTFile --> Reader
    Segments --> Reader
    
    Reader --> Analysis
    Analysis --> Reader
    
    Reader --> TViz
    Reader --> RViz
    Reader --> MViz
    Reader --> SViz
```

Sources: [tracers/README.md:14-168](), [plugins/tenet/context.py:136-162]()

The data flow in Tenet starts with raw text trace files, which are processed by the `TraceFile` class. This processing includes:

1. **Parsing**: Converting the human-readable trace into structured data
2. **Compression**: Creating an optimized .tt file for quicker loading in future sessions
3. **Segmentation**: Breaking the trace into manageable segments for efficient access
4. **Analysis**: Detecting features like ASLR slide to map trace addresses to the database

Once processed, the `TraceReader` provides a unified API for accessing and navigating the trace data, which is then visualized through the various UI components.

## Key Features

Tenet provides several unique capabilities that make trace analysis more intuitive:

### Bidirectional Navigation

```mermaid
graph LR
    subgraph "Timeline Navigation"
        TScroll["Timeline Scrolling"]
        StepOver["Step Over (Shift+Scroll)"]
        Seek["Direct Timestamp Seek"]
    end
    
    subgraph "Code Navigation"
        NextExec["Go to Next Execution"]
        PrevExec["Go to Previous Execution"]
        FirstExec["Go to First Execution"]
        FinalExec["Go to Final Execution"]
    end
    
    subgraph "Data Navigation"
        RegSeek["Register Value Seek"]
        MemRead["Memory Read Seek"]
        MemWrite["Memory Write Seek"]
    end
    
    TScroll --> Forward["Forward in Time"]
    TScroll --> Backward["Backward in Time"]
    StepOver --> Forward
    StepOver --> Backward
    Seek --> Forward
    Seek --> Backward
    
    NextExec --> Forward
    PrevExec --> Backward
    FirstExec --> Backward
    FinalExec --> Forward
    
    RegSeek --> Backward
    RegSeek --> Forward
    MemRead --> Backward
    MemRead --> Forward
    MemWrite --> Backward
    MemWrite --> Forward
```

Sources: [plugins/tenet/context.py:308-354](), [README.md:42-51]()

Tenet allows analysts to move both forward and backward through an execution trace. This is accomplished through multiple navigation methods:

- **Timeline scrolling**: Scroll while hovering over the timeline to move step-by-step
- **Step over**: Hold SHIFT while scrolling to step over function calls
- **Code navigation**: Seek to specific executions of instructions (first, previous, next, final)
- **Data navigation**: Seek to where registers or memory were read/written

### Execution Visualization

Tenet visualizes execution flow using "trails" - blue lines showing future execution and red lines showing past execution from the current position. The trace timeline also provides a visual representation of execution events, memory accesses, and breakpoints.

Sources: [README.md:42-48]()

### Breakpoint System

```mermaid
graph TD
    subgraph "Breakpoint Types"
        ExecBP["Execution Breakpoints"]
        MemBP["Memory Breakpoints"]
        RegBP["Region Breakpoints"]
    end
    
    subgraph "Setting Methods"
        IDAKey["IDA F2 Hotkey"]
        DblClick["Double Click"]
        RightClick["Right Click Menu"]
        SelectRegion["Select + Double Click"]
    end
    
    subgraph "Navigation"
        Scroll["Scroll While Hovering"]
        Menu["Context Menu Navigation"]
        NextPrev["Next/Previous Controls"]
    end
    
    IDAKey --> ExecBP
    DblClick --> ExecBP
    DblClick --> MemBP
    RightClick --> ExecBP
    SelectRegion --> RegBP
    
    ExecBP --> Scroll
    ExecBP --> Menu
    MemBP --> Scroll
    MemBP --> Menu
    MemBP --> NextPrev
    RegBP --> Scroll
    RegBP --> NextPrev
```

Sources: [README.md:62-106]()

Tenet offers three types of breakpoints to facilitate trace navigation:

1. **Execution Breakpoints**: Set by double-clicking an instruction's address or using IDA's F2 key. These highlight where a specific instruction was executed throughout the trace.

2. **Memory Breakpoints**: Set by double-clicking bytes in memory/stack views. These show all reads and writes to specific memory locations, color-coded (yellow for reads, blue for writes).

3. **Region Breakpoints**: Set by selecting a memory region and double-clicking. These track accesses to an entire memory region.

After setting breakpoints, users can navigate between occurrences by scrolling while hovering over the highlighted element or using context menus.

### Register Analysis

```mermaid
graph TD
    subgraph "Register View Features"
        States["Register States"]
        Changes["Value Changes (Highlighted)"]
        SeekBack["Seek Back (Red Arrow)"]
        SeekForward["Seek Forward (Blue Arrow)"]
    end
    
    subgraph "Navigation Actions"
        RClick["Register Right-Click"]
        DClick["Register Double-Click"]
        Arrow["Click Navigation Arrows"]
    end
    
    subgraph "Analysis Features"
        LastWrite["Find Last Write"]
        NextWrite["Find Next Write"]
        ValueTrack["Track Value Changes"]
    end
    
    RClick --> LastWrite
    RClick --> NextWrite
    DClick --> ValueTrack
    Arrow --> LastWrite
    Arrow --> NextWrite
    
    LastWrite --> SeekBack
    NextWrite --> SeekForward
    ValueTrack --> Changes
```

Sources: [README.md:108-119]()

Tenet's register view provides specialized features for tracking register values throughout execution:

- Displays register states at the current execution point
- Highlights registers that changed in the current instruction
- Provides navigation arrows to seek backward (red) to where a register was last written or forward (blue) to the next write
- Enables quick navigation to understand data flow through registers

### Trace Timeline

The trace timeline provides a visual representation of the entire execution trace, allowing users to:

- Zoom in/out by clicking and dragging
- Navigate by scrolling while hovering
- See execution breakpoints and memory accesses visualized
- Use a timestamp shell to directly seek to specific positions

Sources: [README.md:52-61](), [README.md:120-129]()

## Integration with IDA Pro

```mermaid
graph TD
    subgraph "IDA Integration Layer"
        Core["TenetCore"]
        API["DisassemblerContextAPI"]
        Hooks["IDA UI/Event Hooks"]
        Menu["IDA Menu Entries"]
    end
    
    subgraph "IDA Components"
        IDB["IDA Database"]
        IDAView["IDA View"]
        IDAPalette["IDA Color Scheme"]
    end
    
    subgraph "Tenet Components"
        Context["TenetContext"]
        UI["Tenet UI Components"]
        Reader["TraceReader"]
    end
    
    Core --- API
    Core --- Hooks
    Core --- Menu
    
    API --- IDB
    Hooks --- IDAView
    IDAPalette --- UI
    
    Core --- Context
    Context --- UI
    Context --- Reader
    
    Reader --- IDB
```

Sources: [plugins/tenet/context.py:233-262](), [plugins/tenet/core.py:41-207]()

Tenet integrates with IDA Pro through several mechanisms:

1. **Menu Integration**: Adds entries to IDA's menus for loading traces and navigation
2. **UI Hooks**: Hooks into IDA's UI events to coordinate visualization with the disassembler
3. **Docking**: UI components are docked within IDA's interface
4. **Theming**: Automatically detects and adapts to IDA's color scheme

The plugin is designed with an abstraction layer that could potentially allow it to work with other disassemblers in the future, though currently it only supports IDA Pro 7.5 and newer.

## Trace Format

Tenet works with human-readable text traces, where each line represents an execution delta. The format captures:

- **Register Changes**: `<REG_NAME>=<REG_VALUE_AS_BASE_16>`
- **Memory Accesses**: `<ACCESS_TYPE>=<ACCESS_ADDRESS>:<HEX_BYTE_DATA>`
  - `mr`: Memory read
  - `mw`: Memory write
  - `mrw`: Memory read & write

Example trace line:
```
esp=0xcfef4,eip=0x1005f94,mw=0xcfef0:00000000
```

When a trace is loaded, Tenet processes it into a more efficient format (.tt file) for subsequent loads.

Sources: [tracers/README.md:14-68]()

## Workflow

```mermaid
graph TD
    subgraph "Preparation"
        Record["Record Trace Externally"]
        Load["Load Trace in Tenet"]
        Auto["ASLR Detection"]
    end
    
    subgraph "Analysis"
        Navigate["Navigate Timeline"]
        Set["Set Breakpoints"]
        RegNav["Register Navigation"]
        MemNav["Memory Navigation"]
        Zoom["Zoom Timeline"]
    end
    
    subgraph "Advanced"
        Shell["Use Timestamp Shell"]
        Region["Region Breakpoints"]
        Theme["Theme Customization"]
    end
    
    Record --> Load
    Load --> Auto
    Auto --> Navigate
    
    Navigate --> Set
    Navigate --> RegNav
    Navigate --> MemNav
    Navigate --> Zoom
    
    Set --> Shell
    MemNav --> Region
    Zoom --> Theme
```

Sources: [README.md:32-141]()

The typical workflow when using Tenet involves:

1. **Trace Generation**: Using external tools to record an execution trace
2. **Loading**: Loading the trace into Tenet via the File menu
3. **Initial Analysis**: Tenet automatically detects ASLR slides and maps trace addresses
4. **Exploration**: Using the timeline, breakpoints, and navigation features to explore the trace
5. **Detailed Analysis**: Leveraging register and memory views to understand data flow

## Limitations and Considerations

- Currently only supports x86 and AMD64 architectures
- Recommended trace size limit is ~10 million instructions until the native backend is implemented
- Memory in traces might show changes without visible writes due to kernel-level operations
- Currently only supports IDA Pro 7.5+

Sources: [README.md:148-168]()

## Further Information

For more specific details on individual components and usage, see:
- [Trace System](#2) for details on trace processing and analysis
- [User Interface](#3) for information on UI components
- [Controllers](#4) for details on the controller architecture
- [Disassembler Integration](#5) for more on the IDA Pro integration

Sources: [README.md:176-195]()

---

