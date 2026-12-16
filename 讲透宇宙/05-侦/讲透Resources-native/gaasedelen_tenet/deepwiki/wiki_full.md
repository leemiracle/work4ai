# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugins/tenet/context.py](plugins/tenet/context.py)
- [plugins/tenet/integration/ida_loader.py](plugins/tenet/integration/ida_loader.py)

</details>



This page provides instructions for installing the Tenet plugin and getting started with your first execution trace analysis. For information about the trace file format specifics, see [Trace File Format](#2.1).

## Overview

Tenet is a cross-platform Python 3 plugin for IDA Pro that allows you to explore execution traces. The installation process is straightforward, requiring no third-party dependencies, making it easy to set up across Windows, macOS, and Linux environments.

```mermaid
flowchart TD
    subgraph "Installation Flow"
        A["Find Plugin Directory"] --> B["Copy Files"]
        B --> C["Restart IDA Pro"]
        C --> D["Load Trace"]
    end
    
    subgraph "Components Installed"
        E["IDA Pro Plugin Entry"]
        F["Tenet Core"]
        G["UI Components"]
        H["Trace Processing"]
    end
    
    D --> F
    E --> F
    F --> G
    F --> H
```

Sources: [README.md:20-30](), [plugins/tenet/integration/ida_loader.py:33-78]()

## System Requirements

Before installing Tenet, ensure your system meets the following requirements:

| Requirement | Details |
|-------------|---------|
| Disassembler | IDA Pro 7.5 or newer |
| Operating System | Windows, macOS, or Linux |
| Python | Python 3 |
| Dependencies | None (zero third-party dependencies) |

Sources: [README.md:20-30]()

## Installation Process

Installing Tenet involves three simple steps:

1. **Locate your IDA Pro plugin directory**:
   From IDA Pro's Python console, run:
   ```python
   import idaapi, os
   print(os.path.join(idaapi.get_user_idadir(), "plugins"))
   ```

2. **Copy plugin files**:
   Copy the contents of the repository's `/plugins/` folder to the directory identified in step 1.

3. **Restart IDA Pro**:
   Close and reopen IDA Pro to complete the installation.

```mermaid
flowchart LR
    subgraph "File Structure"
        A["Repository"] --> B["plugins/"]
        B --> C["tenet/"]
        C --> D["integration/"]
        C --> E["trace/"]
        C --> F["ui/"]
        C --> G["...other modules"]
    end
    
    subgraph "Target Location"
        H["IDA plugins directory"] --> I["tenet/"]
    end
    
    B -- "Copy to" --> H
```

Sources: [README.md:20-30]()

## Plugin Initialization

When IDA Pro loads, it scans the plugins directory for Python files with a `PLUGIN_ENTRY()` function. Tenet's entry point is defined in the ida_loader.py file, which creates an instance of `TenetIDAPlugin` and returns it to IDA.

```mermaid
sequenceDiagram
    participant "IDA Pro" as IDA
    participant "PLUGIN_ENTRY()" as Entry
    participant "TenetIDAPlugin" as Plugin
    participant "TenetIDA" as Core
    participant "TenetContext" as Context
    
    IDA->>Entry: Call during startup
    Entry->>Plugin: Create instance
    IDA->>Plugin: init()
    Plugin->>Core: Create TenetIDA core
    Plugin->>Core: load()
    Core->>Context: Create per-database context
    IDA->>Plugin: term() (when closing)
    Plugin->>Core: unload()
```

Sources: [plugins/tenet/integration/ida_loader.py:33-78](), [plugins/tenet/context.py:43-104]()

## Loading Your First Trace

After installation, you can load an execution trace through the IDA Pro menu:

1. Open your target binary in IDA Pro
2. Navigate to the Tenet menu entry (typically under "Edit" → "Plugins")
3. Select "Load Trace..."
4. Browse to your trace file and select it
5. Wait for the trace to be processed and loaded

```mermaid
flowchart TD
    A["User selects 'Load Trace...'"] --> B["interactive_load_trace()"]
    B --> C["_select_trace_file()"]
    C --> D["load_trace(filepath)"]
    D --> E["TraceReader creation"]
    E --> F["Controllers attachment"]
    F --> G["show_ui()"]
    
    subgraph "TenetContext Methods"
        B
        C
        D
        G
    end
    
    subgraph "UI Components Shown"
        H["RegisterView"]
        I["MemoryView"]
        J["StackView"]
        K["TraceView"]
    end
    
    G --> H
    G --> I
    G --> J
    G --> K
```

Sources: [plugins/tenet/context.py:143-306]()

When loading a trace for the first time, Tenet will:

1. Parse the trace file
2. Create a compressed `.tt` file for faster future loading
3. Attempt to detect the ASLR slide for correct address mapping
4. Initialize and display the UI components

### Trace File Selection

The trace file selection is handled by the `_select_trace_file()` method, which presents a file dialog to select a trace. The method remembers the last directory used to make subsequent selections more convenient.

Sources: [plugins/tenet/context.py:393-428]()

### Trace Processing

Once a trace file is selected, Tenet creates a `TraceReader` instance which:

1. Loads the trace file from disk
2. Analyzes the trace to detect the ASLR slide
3. Provides APIs for navigating the trace and querying memory/register states

Sources: [plugins/tenet/context.py:143-173]()

## UI Component Setup

After a trace is loaded, Tenet displays its UI components:

| Component | Purpose | Location |
|-----------|---------|----------|
| Register View | Shows register values at the current trace position | Right side of IDA |
| Memory View | Shows memory contents at the current trace position | Bottom of IDA (Tab) |
| Stack View | Shows stack contents at the current trace position | Right of Memory View |
| Trace Timeline | Visualizes the execution trace and allows navigation | Right toolbar area |

Tenet handles the initial positioning of these components automatically with the `show_ui()` method.

Sources: [plugins/tenet/context.py:233-262]()

## Trace File Format

Tenet accepts simple human-readable text traces. On first load, it will process and convert the trace into a compressed `.tt` file, which will load much faster on subsequent uses.

For information on generating compatible trace files or the specific format required, see the tracers readme in the repository or refer to the [Trace File Format](#2.1) wiki page.

Sources: [README.md:35-41](), [README.md:156-159]()

## Troubleshooting

### Common Installation Issues

If you encounter issues during installation or when loading Tenet:

1. **Verify IDA Pro Version**: Ensure you're using IDA Pro 7.5 or newer
2. **Check Plugin Path**: Confirm the plugin files were copied to the correct directory
3. **Python Environment**: Make sure IDA Pro is using Python 3
4. **Plugin Loading**: Look for any error messages in the IDA output window during startup

### Trace Loading Issues

If you have problems loading a trace:

1. **Trace Format**: Ensure your trace file follows the expected format
2. **File Size**: Very large traces (>10 million instructions) may load slowly
3. **ASLR Detection**: If Tenet fails to detect the ASLR slide, you may need to manually rebase your database
4. **Corrupted .tt File**: If you encounter issues, try deleting any existing `.tt` file and reload the original trace

Sources: [README.md:160-167]()

## Next Steps

After successfully installing Tenet and loading your first trace, you can explore the execution timeline and use the various navigation features described in the [Trace View](#3.1) and [User Interface](#3) sections of this wiki.

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/tenet/context.py](plugins/tenet/context.py)
- [plugins/tenet/core.py](plugins/tenet/core.py)
- [plugins/tenet/integration/api/__init__.py](plugins/tenet/integration/api/__init__.py)
- [plugins/tenet/integration/api/api.py](plugins/tenet/integration/api/api.py)

</details>



This document explains the overall architecture of Tenet, including the relationship between key components and data flow. It covers the core building blocks of the system, how they interact, and the design principles behind them. For specific details about the Trace System, see [Trace System](#2).

## Overview

Tenet is designed as a plugin for disassemblers (currently IDA Pro) that provides advanced execution trace analysis capabilities. The architecture follows a layered design with clear separation of concerns, allowing for extensibility and potential support for other disassemblers.

```mermaid
graph TD
    User["User"] --> Disassembler["Disassembler (IDA Pro)"]
    Disassembler --> TenetCore["TenetCore"]
    TenetCore --> TenetContext["TenetContext"]
    
    TenetContext --> TraceReader["TraceReader"]
    TenetContext --> Controllers["Controllers"]
    TenetContext --> UI["UI Components"]
    
    Controllers --> BPC["BreakpointController"]
    Controllers --> RegC["RegisterController"] 
    Controllers --> MemC["MemoryController"]
    Controllers --> StackC["StackController"]
    
    UI --> TraceV["TraceDock/TraceView"]
    UI --> RegV["RegisterView"]
    UI --> MemV["HexView"]
    UI --> StackV["StackView"]
    
    TraceReader --> TraceFile["TraceFile"]
    TraceReader --> TraceAnalysis["TraceAnalysis"]
```

Sources: [plugins/tenet/context.py:43-107](), [plugins/tenet/core.py:26-64]()

## Key Components

### TenetCore

The `TenetCore` class serves as the entry point and global plugin manager. It:

1. Manages plugin initialization and teardown
2. Handles integration with the disassembler UI 
3. Maintains a registry of context objects (one per database)
4. Provides a global color palette for consistent UI styling

`TenetCore` is an abstract class that must be implemented by disassembler-specific integration layers. This design allows Tenet to potentially support multiple disassemblers.

Sources: [plugins/tenet/core.py:26-64]()

### TenetContext

The `TenetContext` class is the central hub for managing a plugin instance within a specific database. It:

1. Initializes and manages controllers for different aspects of the UI
2. Handles trace file loading and processing
3. Provides access to the trace reader and UI components
4. Coordinates communication between components

Each open database in the disassembler has its own `TenetContext` instance, allowing multiple traces to be analyzed independently.

```mermaid
classDiagram
    class TenetContext {
        +TenetCore core
        +TraceReader reader
        +BreakpointController breakpoints
        +RegisterController registers
        +MemoryController memory
        +StackController stack
        +TraceDock trace
        +load_trace(filepath)
        +close_trace()
        +show_ui()
    }
    
    TenetContext --> TraceReader
    TenetContext --> BreakpointController
    TenetContext --> RegisterController
    TenetContext --> MemoryController 
    TenetContext --> StackController
    TenetContext --> TraceDock
```

Sources: [plugins/tenet/context.py:43-107](), [plugins/tenet/context.py:137-193]()

### Disassembler API Abstraction

Tenet implements a disassembler abstraction layer to separate the core logic from specific disassembler APIs:

```mermaid
graph TD
    subgraph "Abstraction Layer"
        DisassemblerCoreAPI["DisassemblerCoreAPI (Abstract)"]
        DisassemblerContextAPI["DisassemblerContextAPI (Abstract)"]
    end
    
    subgraph "IDA Implementation"
        IDACoreAPI["IDACoreAPI"]
        IDAContextAPI["IDAContextAPI"]
    end
    
    subgraph "Future Implementations"
        BinjaCoreAPI["BinjaCoreAPI (Commented)"]
        BinjaContextAPI["BinjaContextAPI (Commented)"]
    end
    
    DisassemblerCoreAPI --> IDACoreAPI
    DisassemblerCoreAPI --> BinjaCoreAPI
    DisassemblerContextAPI --> IDAContextAPI
    DisassemblerContextAPI --> BinjaContextAPI
    
    TenetCode["Tenet Core Code"] --> DisassemblerCoreAPI
    TenetCode --> DisassemblerContextAPI
```

Sources: [plugins/tenet/integration/api/api.py:28-112](), [plugins/tenet/integration/api/api.py:221-326](), [plugins/tenet/integration/api/__init__.py:11-39]()

## Architecture Patterns

### Model-View-Controller (MVC)

Tenet uses an MVC pattern for UI components:

```mermaid
graph TD
    subgraph "Controllers"
        BP["BreakpointController"]
        Reg["RegisterController"]
        Mem["MemoryController"]
        Stack["StackController"]
    end
    
    subgraph "Models"
        BPModel["BreakpointModel"]
        RegModel["RegisterModel"]
        MemModel["HexModel"]
    end
    
    subgraph "Views"
        TraceView["TraceDock/TraceView"]
        RegView["RegisterView"]
        HexView["HexView"]
        StackView["StackView"]
    end
    
    BP --> BPModel
    BP --> TraceView
    
    Reg --> RegModel
    Reg --> RegView
    
    Mem --> MemModel
    Mem --> HexView
    
    Stack --> MemModel
    Stack --> StackView
    
    TenetContext["TenetContext"] --> BP
    TenetContext --> Reg
    TenetContext --> Mem
    TenetContext --> Stack
```

Sources: [plugins/tenet/context.py:63-67]()

### Database Context Isolation

Tenet maintains separate context objects for each open database, ensuring isolation between different analysis sessions:

```mermaid
graph TD
    TenetCore["TenetCore"] --> Contexts["contexts (dictionary)"]
    Contexts --> DB1["Database 1 Context"]
    Contexts --> DB2["Database 2 Context"]
    Contexts --> DBn["Database n Context"]
    
    DB1 --> Components1["UI Components & Controllers"]
    DB2 --> Components2["UI Components & Controllers"]
    DBn --> Componentsn["UI Components & Controllers"]
```

Sources: [plugins/tenet/core.py:49](), [plugins/tenet/core.py:109-113]()

## Data Flow

The following diagram illustrates how data flows through the system when a trace is loaded and analyzed:

```mermaid
flowchart TD
    subgraph "Input"
        TraceFile["Raw Trace File"]
    end
    
    subgraph "Processing"
        Reader["TraceReader"]
        Analysis["TraceAnalysis"]
    end
    
    subgraph "Controllers"
        BP["BreakpointController"]
        Reg["RegisterController"]
        Mem["MemoryController"]
        Stack["StackController"]
    end
    
    subgraph "UI"
        TraceView["TraceDock/TraceView"]
        RegisterView["RegisterView"]
        HexView["HexView"]
        StackView["StackView"]
    end
    
    TraceFile --> Reader
    Reader --> Analysis
    Analysis --> Reader
    
    TenetContext["TenetContext"] --> Reader
    
    BP <--> Reader
    Reg <--> Reader
    Mem <--> Reader
    Stack <--> Reader
    
    BP --> TraceView
    Reg --> RegisterView
    Mem --> HexView
    Stack --> StackView
    
    User["User Interaction"] --> TraceView
    User --> RegisterView
    User --> HexView
    User --> StackView
    
    TraceView --> BP
    RegisterView --> Reg
    HexView --> Mem
    StackView --> Stack
```

Sources: [plugins/tenet/context.py:137-193]()

## Initialization Process

When a user loads a trace file, Tenet follows this initialization sequence:

1. The `TenetCore` receives a command to load a trace file
2. It obtains or creates the appropriate `TenetContext` for the current database
3. The `TenetContext` creates a `TraceReader` to process the trace file
4. The `TraceReader` loads the trace and performs initial analysis
5. Controllers are attached to the `TraceReader`
6. UI components are shown and arranged in the disassembler interface

```mermaid
sequenceDiagram
    participant User
    participant TenetCore
    participant TenetContext
    participant TraceReader
    participant Controllers
    participant UI
    
    User->>TenetCore: Load trace file
    TenetCore->>TenetContext: get_context(db)
    TenetContext->>TenetContext: start()
    
    TenetContext->>TenetContext: interactive_load_trace()
    TenetContext->>User: File selection dialog
    User->>TenetContext: Select trace file
    
    TenetContext->>TraceReader: Create(filepath, arch, disassembler)
    TraceReader->>TraceReader: Load and process trace
    TraceReader->>TraceReader: Perform analysis
    
    TenetContext->>Controllers: attach_reader(reader)
    TenetContext->>UI: attach_reader(reader)
    
    TenetContext->>UI: show_ui()
    UI->>User: Display trace views
```

Sources: [plugins/tenet/context.py:143-192](), [plugins/tenet/context.py:233-262](), [plugins/tenet/core.py:213-231]()

## Component Responsibilities

| Component | Responsibility |
|-----------|----------------|
| TenetCore | Plugin lifecycle management, disassembler integration |
| TenetContext | Database-specific state management, component coordination |
| TraceReader | Trace file loading, parsing, and providing access to trace data |
| TraceAnalysis | ASLR detection, memory region analysis |
| BreakpointController | Managing execution and memory breakpoints |
| RegisterController | Managing register state and navigation |
| MemoryController | Managing memory state and navigation |
| StackController | Managing stack state and navigation |
| TraceDock/TraceView | Visualization of the execution timeline |
| RegisterView | Display of register values at specific trace points |
| HexView | Visualization of memory at specific trace points |
| StackView | Visualization of the stack at specific trace points |

Sources: [plugins/tenet/context.py:43-67](), [plugins/tenet/core.py:26-64]()

## Summary

Tenet's architecture is designed with modularity and extensibility in mind. The core components are:

1. **TenetCore**: The global plugin manager that integrates with the disassembler
2. **TenetContext**: The database-specific core that coordinates components
3. **TraceReader**: The engine that processes trace files and provides access to trace data
4. **Controllers**: Components that manage specific aspects of the UI and functionality
5. **UI Components**: Visual elements for interacting with the trace

This architecture enables:
- Clear separation of concerns
- Potential support for multiple disassemblers
- Independent analysis of multiple traces
- Extensibility through new UI components and controllers

For more details about the Trace System specifically, see [Trace System](#2).

---

# Page: Trace System

# Trace System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/tenet/trace/file.py](plugins/tenet/trace/file.py)
- [plugins/tenet/trace/reader.py](plugins/tenet/trace/reader.py)
- [screenshots/tenet_overview.gif](screenshots/tenet_overview.gif)
- [tracers/README.md](tracers/README.md)

</details>



The Trace System is the core data processing and management framework that powers Tenet's execution trace analysis capabilities. It is responsible for ingesting, processing, storing, and providing efficient access to execution trace data. This system serves as the foundation upon which the user interface and analysis components are built.

For information about the specific file format used to store traces, see [Trace File Format](#2.1). For details on how traces are accessed programmatically, see [Trace Reader](#2.2).

## System Overview

The Trace System is designed to efficiently handle large execution traces while providing fast, random access to execution data at any timestamp. It implements a sophisticated multi-layer architecture that handles everything from raw trace ingestion to high-level analysis.

```mermaid
flowchart TD
    subgraph "Trace Data Flow"
        RawTrace["Raw Text Trace"]
        ProcessedTrace["Processed .tt Trace"]
        InMemoryAccess["In-Memory Access Structures"]
        QueryResults["Query Results"]
        
        RawTrace --> |"Load/Process"| ProcessedTrace
        ProcessedTrace --> |"Load/Decompress"| InMemoryAccess
        InMemoryAccess --> |"Query/Navigate"| QueryResults
    end
    
    subgraph "Core Components"
        TraceFile["TraceFile"]
        TraceSegment["TraceSegment"]
        TraceReader["TraceReader"]
        TraceAnalysis["TraceAnalysis"]
        
        TraceFile --> TraceSegment
        TraceFile --> TraceReader
        TraceReader --> TraceAnalysis
    end
    
    RawTrace -.-> TraceFile
    ProcessedTrace -.-> TraceFile
    InMemoryAccess -.-> TraceSegment
    QueryResults -.-> TraceReader
```

Sources: [plugins/tenet/trace/file.py:214-820](), [plugins/tenet/trace/reader.py:52-106]()

### Component Responsibilities

The Trace System consists of four primary components, each with specific responsibilities:

| Component | Role | Key Responsibilities |
|-----------|------|---------------------|
| `TraceFile` | Data loading & storage | Processes raw text traces, compresses them into .tt format, manages trace segments |
| `TraceSegment` | Execution segment storage | Stores execution for a fixed window of instructions (default 64k), provides efficient access to register/memory state |
| `TraceReader` | High-level API | Provides debugger-like interface for trace navigation, querying registers/memory at any timestamp |
| `TraceAnalysis` | Trace enhancement | Detects ASLR slides, identifies unmapped memory regions, enhances usability |

Sources: [plugins/tenet/trace/file.py:214-234](), [plugins/tenet/trace/file.py:856-875](), [plugins/tenet/trace/reader.py:52-65]()

## Trace Processing and Storage

Tenet processes raw text traces into an efficient binary format for storage and analysis. This approach significantly reduces both on-disk and in-memory footprint while enabling faster searching and navigation.

```mermaid
flowchart TD
    subgraph "Raw Trace Format"
        RawTrace["Raw Text Trace\n(Human-Readable)"]
        TraceEntry["Execution Delta\nesp=0xcfef4,eip=0x1005f91,mr=0xcfef0:915f0001"]
    end
    
    subgraph "Processed Trace Format"
        TTFile[".tt Compressed Trace"]
        
        subgraph "TraceFile"
            GlobalHeader["Global Header\n- Architecture Magic\n- Pointers\n- Memory Maps"]
            Segments["Trace Segments"]
        end
        
        subgraph "TraceSegment"
            SegmentHeader["Segment Header"]
            IPTrace["Instruction Pointer Trace"]
            RegMasks["Register Change Masks"]
            RegData["Register Data"]
            MemReads["Memory Read Data"]
            MemWrites["Memory Write Data"]
        end
        
        TTFile --> GlobalHeader
        GlobalHeader --> Segments
        Segments --> SegmentHeader
        SegmentHeader --> IPTrace
        SegmentHeader --> RegMasks
        SegmentHeader --> RegData
        SegmentHeader --> MemReads
        SegmentHeader --> MemWrites
    end
    
    RawTrace --> |"TraceFile._load_text_trace()"| TTFile
    TraceEntry --> |"Parse execution delta"| RegMasks
    TraceEntry --> |"Extract register changes"| RegData
    TraceEntry --> |"Extract memory accesses"| MemReads
    TraceEntry --> |"Extract memory accesses"| MemWrites
```

Sources: [plugins/tenet/trace/file.py:589-633](), [tracers/README.md:14-68]()

### Trace Compression Techniques

Tenet uses several compression techniques to reduce trace size:

1. **Instruction Pointer Deduplication**: Unique IP addresses are stored once in a global table and referenced by ID
2. **Register Delta Encoding**: Only changed registers are stored for each execution step
3. **Register Mask Compression**: Common register change patterns are deduplicated and referenced by ID
4. **Memory Address Alignment**: Memory addresses are 8-byte aligned and referenced by ID
5. **Memory Access Bitmasks**: Bitfields track which bytes within an aligned block were accessed

These techniques allow Tenet to achieve significant compression while maintaining random access to any execution point.

Sources: [plugins/tenet/trace/file.py:245-259](), [plugins/tenet/trace/file.py:268-276]()

## Segmented Storage Architecture

Traces are divided into segments of fixed length (default 64k instructions) to improve management and access efficiency.

```mermaid
flowchart TD
    subgraph "TraceFile"
        Header["Global Header & Tables"]
        SegTable["Segment Table"]
        
        subgraph "Segments"
            Seg0["Segment #0\n(0-64k)"]
            Seg1["Segment #1\n(64k-128k)"]
            Seg2["Segment #2\n(128k-192k)"]
            SegN["..."]
        end
        
        Header --> SegTable
        SegTable --> Seg0
        SegTable --> Seg1
        SegTable --> Seg2
        SegTable --> SegN
    end
    
    subgraph "Access Patterns"
        GetReg["get_register(timestamp)"]
        GetMem["read_memory(address, timestamp)"]
        FindExec["find_next_execution(address)"]
    end
    
    GetReg --> |"1. Locate segment"| SegTable
    GetReg --> |"2. Extract from segment"| Seg1
    
    GetMem --> |"1. Locate segment"| SegTable
    GetMem --> |"2. Extract from segment"| Seg2
    
    FindExec --> |"1. Search segments"| SegTable
    FindExec --> |"2. Search within segment"| Seg0
```

Sources: [plugins/tenet/trace/file.py:284-291](), [plugins/tenet/trace/file.py:856-954]()

### Segment Structure

Each segment contains several key components:

- **Instruction Pointer Trace**: Sequence of IPs for each step in the segment
- **Register Delta Masks**: Bitfields indicating which registers changed at each step
- **Register Delta Data**: Actual values of changed registers
- **Memory Read Data**: Memory read access information and content
- **Memory Write Data**: Memory write access information and content
- **Cached Register Offsets**: Acceleration structure for faster register access

This structure allows Tenet to efficiently retrieve the state at any execution point while minimizing memory usage.

Sources: [plugins/tenet/trace/file.py:856-935]()

## Trace Navigation and Querying

The `TraceReader` provides a high-level API for navigating and querying trace data, implementing debugger-like functionality.

```mermaid
flowchart TD
    subgraph "Navigation APIs"
        Seek["seek(timestamp)"]
        SeekPercent["seek_percent(percent)"]
        Step["step_forward(n, step_over)"]
        StepBack["step_backward(n, step_over)"]
        SeekBp["seek_to_next(address, type, length)"]
    end
    
    subgraph "Query APIs"
        GetReg["get_register(reg, timestamp)"]
        ReadMem["read_memory(address, size, timestamp)"]
        GetExec["get_executions(address, resolution)"]
        GetMemAccess["get_memory_accesses(address, resolution)"]
    end
    
    subgraph "Internal Components"
        Reader["TraceReader"]
        File["TraceFile"]
        Segment["TraceSegment"]
        Analysis["TraceAnalysis"]
    end
    
    Seek --> Reader
    SeekPercent --> Reader
    Step --> Reader
    StepBack --> Reader
    SeekBp --> Reader
    
    GetReg --> Reader
    ReadMem --> Reader
    GetExec --> Reader
    GetMemAccess --> Reader
    
    Reader --> File
    File --> Segment
    Reader --> Analysis
    
    style Reader fill:#f9f,stroke:#333,stroke-width:1px
```

Sources: [plugins/tenet/trace/reader.py:135-216](), [plugins/tenet/trace/reader.py:391-746]()

### Navigation Capabilities

The TraceReader provides several powerful navigation capabilities:

1. **Basic Navigation**:
   - Seek to specific timestamps
   - Step forward/backward
   - Seek to percentage of trace

2. **Breakpoint-based Navigation**:
   - Find when a specific address was executed
   - Find when memory was read/written
   - Find accesses to memory regions

3. **Smart Navigation**:
   - Step over function calls
   - Follow register value changes
   - Track memory access patterns

These capabilities make it possible to efficiently navigate even very large traces.

Sources: [plugins/tenet/trace/reader.py:135-388]()

### Resolution-Based Querying

The TraceReader implements a "resolution" system for efficient querying of large traces. This allows the UI to fetch approximate results rather than exact matches, greatly improving performance for visualization purposes.

```mermaid
flowchart LR
    subgraph "Request"
        Query["Find executions of address 0x401000\nin trace with 10M instructions"]
        Resolution["Resolution = 1000 (1 hit per 1000 instructions)"]
    end
    
    subgraph "Processing"
        Search["Search trace segments"]
        Window["Group hits by resolution window"]
        Filter["Return one hit per window"]
    end
    
    subgraph "Result"
        ReducedHits["~10,000 hits (vs potentially millions)"]
        VisData["Visualization-ready data"]
    end
    
    Query --> Search
    Resolution --> Window
    Search --> Window
    Window --> Filter
    Filter --> ReducedHits
    ReducedHits --> VisData
```

Resolution-based querying is particularly important for UI components like the timeline view, where displaying every single hit would be impractical and visually overwhelming.

Sources: [plugins/tenet/trace/reader.py:390-415](), [plugins/tenet/trace/reader.py:423-482]()

## Memory Model and Access Tracking

The Trace System implements a sophisticated memory model to efficiently track and query memory accesses throughout program execution.

```mermaid
flowchart TD
    subgraph "Memory Access Representation"
        Access["Memory Access"]
        AlignedAddr["Aligned Address (8-byte boundary)"]
        AccessMask["Access Mask (bitfield)"]
        AccessData["Access Data (bytes)"]
        
        Access --> AlignedAddr
        Access --> AccessMask
        Access --> AccessData
    end
    
    subgraph "Memory Access APIs"
        FindRead["find_next_read(address)"]
        FindWrite["find_next_write(address)"]
        FindRegionAccess["find_next_region_access(address, length)"]
        GetAccessesBetween["get_memory_accesses_between(address, start, end)"]
    end
    
    subgraph "Memory Tracking"
        GlobalMemTable["Global Memory Address Table"]
        GlobalMemMasks["Global Memory Access Masks"]
        SegmentReads["Segment Read Entries"]
        SegmentWrites["Segment Write Entries"]
    end
    
    AlignedAddr --> GlobalMemTable
    AccessMask --> GlobalMemMasks
    AccessData --> SegmentReads
    AccessData --> SegmentWrites
    
    FindRead --> GlobalMemTable
    FindRead --> SegmentReads
    FindWrite --> GlobalMemTable
    FindWrite --> SegmentWrites
    FindRegionAccess --> GlobalMemTable
    FindRegionAccess --> GlobalMemMasks
    GetAccessesBetween --> SegmentReads
    GetAccessesBetween --> SegmentWrites
```

Sources: [plugins/tenet/trace/file.py:660-694](), [plugins/tenet/trace/reader.py:484-1339]()

### Memory Access Tracking Optimizations

To minimize storage requirements while maintaining query performance, the Trace System employs several optimizations:

1. **Address Alignment**: Memory addresses are aligned to 8-byte boundaries
2. **Access Masks**: Bitfields track which specific bytes were accessed within an aligned block
3. **Segmented Storage**: Memory accesses are stored within their respective segments
4. **Global Address Table**: Unique memory addresses are deduplicated across the trace
5. **Delta Encoding**: Only memory that changed is stored for each step

These optimizations significantly reduce the storage needed for memory access tracking in large traces.

Sources: [plugins/tenet/trace/file.py:232-259](), [plugins/tenet/trace/file.py:662-694]()

## Integration with Other Systems

The Trace System is designed to integrate with other components of Tenet through well-defined interfaces.

```mermaid
flowchart TD
    subgraph "Trace System" 
        TraceFile["TraceFile"]
        TraceSegment["TraceSegment"]
        TraceReader["TraceReader"]
        TraceAnalysis["TraceAnalysis"]
    end
    
    subgraph "UI Components"
        TraceView["TraceView/Timeline"]
        RegisterView["RegisterView"]
        MemoryView["HexView/MemoryView"]
    end
    
    subgraph "Controllers"
        BreakpointCtrl["BreakpointController"]
        RegisterCtrl["RegisterController"]
        MemoryCtrl["MemoryController"]
    end
    
    subgraph "Disassembler"
        IDA["IDA Pro"]
        DisasmAPI["Disassembler API"]
    end
    
    TraceFile --> TraceSegment
    TraceReader --> TraceFile
    TraceReader --> TraceAnalysis
    
    TraceReader --> TraceView
    TraceReader --> RegisterView
    TraceReader --> MemoryView
    
    BreakpointCtrl --> TraceReader
    RegisterCtrl --> TraceReader
    MemoryCtrl --> TraceReader
    
    TraceAnalysis --> DisasmAPI
    DisasmAPI --> IDA
```

The TraceReader acts as the primary interface between the Trace System and other components of Tenet, providing a high-level API for navigation and state querying.

Sources: [plugins/tenet/trace/reader.py:52-106]()

## Performance Considerations

The Trace System is optimized for specific use cases but has some limitations:

1. **Trace Size**: The current implementation is designed for traces up to 10 million instructions
2. **Python Implementation**: The core trace handling is implemented in Python, which limits performance
3. **Memory Usage**: Large traces can consume significant memory during processing
4. **Seeking Performance**: Random seeks are optimized but still have some overhead

For future development, a native implementation of the Trace System components would significantly improve performance for larger traces.

Sources: [plugins/tenet/trace/file.py:17-36](), [plugins/tenet/trace/reader.py:18-40]()

---

# Page: Trace File Format

# Trace File Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/tenet/trace/file.py](plugins/tenet/trace/file.py)
- [screenshots/tenet_overview.gif](screenshots/tenet_overview.gif)
- [tracers/README.md](tracers/README.md)

</details>



## Introduction

The Trace File Format is the foundation of Tenet's trace analysis capabilities, defining how execution traces are stored, compressed, and accessed efficiently. This document details the internal format structure, compression techniques, and data organization that powers Tenet's analysis features.

For information on generating compatible traces, see [Trace System](#2). For details on accessing trace data programmatically, see [Trace Reader](#2.2).

## Trace File Types

Tenet works with two forms of trace files:

1. **Text Traces**: Human-readable files where each line represents an execution step with register changes and memory accesses.
2. **Compressed Traces**: Binary files with the `.tt` (Tenet Trace) extension that store trace data in an optimized format.

When a text trace is first loaded, Tenet automatically processes and compresses it into a `.tt` file, which is then used for faster loading in subsequent sessions.

Sources: [plugins/tenet/trace/file.py:458-496](), [tracers/README.md:14-32]()

## Text Trace Format

The input text trace format is line-based, with each line representing one instruction execution:

```
esp=0xcfef4,eip=0x1005f91,mr=0xcfef0:915f0001
ebx=0x0,eip=0x1005f93
esp=0xcfef0,eip=0x1005f94,mw=0xcfef0:00000000
```

Each line contains comma-separated entries:
- Register changes: `register=value` (in hexadecimal)
- Memory reads: `mr=address:hexbytes`
- Memory writes: `mw=address:hexbytes`
- Memory read-writes: `mrw=address:hexbytes`

Sources: [tracers/README.md:16-26](), [plugins/tenet/trace/file.py:1504-1566]()

## Compressed Trace Structure

The Trace File Architecture

```mermaid
graph TD
    TraceFile["Tenet Trace (.tt)"]
    Header["Header (TraceInfo)"]
    GlobalData["Global Data"]
    Segments["Segments"]
    
    IPAddrs["IP Address Table"]
    MemAddrs["Memory Address Table"]
    MemMasks["Memory Access Masks"]
    RegMasks["Register Masks Table"]
    
    Segment1["Segment 1"]
    Segment2["Segment 2"]
    SegmentN["Segment N..."]
    
    SegHeader["Segment Header (SegmentInfo)"]
    IPTrace["IP Trace"]
    RegMaskIds["Register Mask IDs"]
    RegData["Register Delta Data"]
    MemReadInfo["Memory Read Metadata"]
    MemReadData["Memory Read Data"]
    MemWriteInfo["Memory Write Metadata"]
    MemWriteData["Memory Write Data"]
    MemDeltas["Memory Snapshots"]
    
    TraceFile --> Header
    TraceFile --> GlobalData
    TraceFile --> Segments
    
    GlobalData --> IPAddrs
    GlobalData --> MemAddrs
    GlobalData --> MemMasks
    GlobalData --> RegMasks
    
    Segments --> Segment1
    Segments --> Segment2
    Segments --> SegmentN
    
    Segment1 --> SegHeader
    Segment1 --> IPTrace
    Segment1 --> RegMaskIds
    Segment1 --> RegData
    Segment1 --> MemReadInfo
    Segment1 --> MemReadData
    Segment1 --> MemWriteInfo
    Segment1 --> MemWriteData
    Segment1 --> MemDeltas
```

Sources: [plugins/tenet/trace/file.py:424-454](), [plugins/tenet/trace/file.py:528-566]()

The compressed `.tt` file is a ZIP archive with structured data organized as shown in the diagram above. It consists of a header, global data tables, and multiple segments.

### Header

The header (`TraceInfo` structure) contains metadata about the trace:

```
struct TraceInfo {
    uint32_t arch_magic;      // Architecture identifier
    uint32_t ip_num;          // Number of unique IPs
    uint32_t mem_addrs_num;   // Number of unique memory addresses
    uint32_t mask_num;        // Number of unique register masks
    uint8_t mem_idx_width;    // Byte width of memory indices
    uint8_t mem_addr_width;   // Byte width of memory addresses
    uint32_t original_hash;   // CRC32 of original trace
}
```

Sources: [plugins/tenet/trace/file.py:170-180](), [plugins/tenet/trace/file.py:430-437]()

### Global Data

The global data section contains:

- **IP Address Table**: A sorted array of all unique instruction pointer values that appear in the trace
- **Memory Address Table**: A sorted array of 8-byte aligned memory addresses referenced in the trace
- **Memory Masks**: Bit masks indicating which bytes at each memory address were accessed
- **Register Masks**: A table of unique register change patterns that occur throughout the trace

Sources: [plugins/tenet/trace/file.py:232-259](), [plugins/tenet/trace/file.py:438-446]()

### Segments

The trace is divided into segments, each containing up to 64K instruction steps (configured by `DEFAULT_SEGMENT_LENGTH`). Each segment has:

- **Segment Info**: Metadata about the segment, stored in a `SegmentInfo` structure
- **IP Trace**: Compressed sequence of instruction pointers for this segment
- **Register Masks**: Register change patterns for each instruction
- **Register Data**: Values of the changed registers
- **Memory Data**: Information and data for memory reads and writes
- **Memory Deltas**: Current state of memory at various points

Sources: [plugins/tenet/trace/file.py:856-954](), [plugins/tenet/trace/file.py:184-201]()

## Trace Segmentation

Trace segmentation is a key strategy for managing large traces:

```mermaid
flowchart LR
    subgraph "TraceFile"
        direction TB
        Trace["Full Trace (millions of instructions)"]
        Segments["Segmented Storage"]
        
        Trace --- Segments
        
        subgraph "Segments"
            direction LR
            Seg1["TraceSegment 1: 0-64K"] --- Seg2["TraceSegment 2: 64K-128K"] --- Seg3["TraceSegment 3: 128K-192K"] --- SegN["..."]
        end
    end
    
    Query["get_segment(idx)"] --> |"Returns segment containing idx"| TargetSegment["TraceSegment for timestamp"]
```

Each segment operates independently, allowing for:
1. Efficient loading of specific trace portions
2. Faster searching within segments
3. Reduced memory usage when only part of a trace is needed

The default segment size is 65,535 instructions (64K), defined by `DEFAULT_SEGMENT_LENGTH` in the code.

Sources: [plugins/tenet/trace/file.py:98](), [plugins/tenet/trace/file.py:291-292](), [plugins/tenet/trace/file.py:386-393]()

## Compression Techniques

### Address Mapping

Both instruction pointers and memory addresses are mapped to integer IDs:

```mermaid
graph LR
    subgraph "Original Addresses"
        Addr1["IP: 0x7FFFF7A24000"]
        Addr2["IP: 0x7FFFF7A24080"]
        Addr3["Memory: 0x6000A000"]
        Addr4["Memory: 0x6000A008"]
    end
    
    subgraph "Mapping Tables"
        IPTable["ip_addrs[0] = 0x7FFFF7A24000
                 ip_addrs[1] = 0x7FFFF7A24080"]
        MemTable["mem_addrs[0] = 0x6000A000
                  mem_addrs[1] = 0x6000A008"]
    end
    
    subgraph "Trace Data"
        IPIds["ips[0] = 0
               ips[1] = 1
               ips[2] = 0"]
        MemIds["read_addrs[0] = 1
                write_addrs[0] = 0"]
    end
    
    Addr1 --> IPTable
    Addr2 --> IPTable
    Addr3 --> MemTable
    Addr4 --> MemTable
    
    IPTable --> IPIds
    MemTable --> MemIds
```

This mapping reduces storage requirements by using smaller integer IDs instead of full addresses throughout the trace.

Sources: [plugins/tenet/trace/file.py:597-599](), [plugins/tenet/trace/file.py:707-721]()

### Register Delta Compression

For each instruction step, Tenet stores:

1. **Register Mask**: A bit mask indicating which registers changed (stored as an ID into a table of unique masks)
2. **Register Values**: Only the values of changed registers

```mermaid
flowchart TB
    subgraph "Register Changes"
        RegDelta["EAX changed from 0x1 to 0x5
                  EBX unchanged
                  ECX unchanged
                  EDX changed from 0x4 to 0x7"]
    end
    
    subgraph "Storage Format"
        MaskID["reg_masks[idx] = 9"]
        MaskTable["masks[9] = 0x9 (binary 1001 -> EAX and EDX)"]
        Values["reg_data = 0x5, 0x7 (only changed values)"]
    end
    
    RegDelta --> MaskID
    MaskID --> MaskTable
    MaskTable --> Values
```

This approach avoids storing unchanged register values, saving considerable space.

Sources: [plugins/tenet/trace/file.py:1667-1701](), [plugins/tenet/trace/file.py:1007-1054]()

### Memory Access Compression

Memory accesses are compressed using:

1. **8-byte Alignment**: Addresses are aligned to 8-byte boundaries
2. **Access Masks**: Bit masks specify which specific bytes in the 8-byte block were accessed
3. **Sparse Storage**: Only storing bytes that were actually accessed

This is particularly efficient for small, scattered memory accesses.

Sources: [plugins/tenet/trace/file.py:662-694](), [plugins/tenet/trace/file.py:1618-1648]()

## Processing Pipeline

When loading a trace, Tenet follows this process:

```mermaid
flowchart LR
    TextTrace["Text Trace (.txt)"] --> HashCheck["Check for existing .tt with matching hash"]
    HashCheck -->|"No match"| Process["Process text trace"]
    Process --> CreateTables["Create mapping tables"]
    CreateTables --> CreateSegments["Organize into segments"]
    CreateSegments --> CompressTT["Save compressed .tt file"]
    
    HashCheck -->|"Match found"| LoadTT["Load .tt file directly"]
    CompressTT --> LoadTT
    
    LoadTT --> TraceReader["Ready for TraceReader access"]
```

Sources: [plugins/tenet/trace/file.py:458-496](), [plugins/tenet/trace/file.py:589-633]()

## Implementation Classes

### TraceFile

The `TraceFile` class is the main interface for trace file operations:
- Loads traces from text or compressed format
- Maintains global tables (IPs, memory addresses, register masks)
- Provides methods to query trace data across segments

Key methods:
- `get_segment(idx)`: Returns the segment containing a specific timestamp
- `get_ip(idx)`: Returns the instruction pointer at a specific timestamp
- `get_reg_delta(idx)`: Returns register changes at a specific timestamp
- `get_read_delta(idx)`: Returns memory reads at a specific timestamp
- `get_write_delta(idx)`: Returns memory writes at a specific timestamp

Sources: [plugins/tenet/trace/file.py:214-305](), [plugins/tenet/trace/file.py:359-407]()

### TraceSegment

Each `TraceSegment` represents a portion of the trace:
- Contains data for up to 64K consecutive instructions
- Stores compressed register and memory data
- Provides methods to extract and decompress data for specific instructions

Key methods:
- `get_ip(idx)`: Returns the IP for a specific timestamp in this segment
- `get_reg_delta(idx)`: Returns register changes for a timestamp
- `get_read_delta(idx)` and `get_write_delta(idx)`: Return memory accesses
- `get_reg_info(idx, reg_names)`: Finds values of specific registers

Sources: [plugins/tenet/trace/file.py:856-866](), [plugins/tenet/trace/file.py:999-1197]()

## Performance Considerations

The trace file implementation has important limitations noted in the code:

> "This is a 100% prototype implementation of a basic trace log file specification. It has not been designed with exhaustive attention to scalability + performance for use-cases that exceed the recommended 'maximum' of 10,000,000 (10m) instructions."

Key considerations:
- Recommended for traces up to 10 million instructions
- Implemented in Python without native acceleration
- No multiprocessing for trace processing
- Intended to be replaced with a native backend

Sources: [plugins/tenet/trace/file.py:17-24](), [tracers/README.md:95-97]()

## Querying Example

To illustrate how the trace file is queried:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant TF as "TraceFile"
    participant TS as "TraceSegment"
    
    Client->>TF: get_reg_delta(1234)
    TF->>TF: get_segment(1234)
    TF->>TS: get_reg_delta(1234)
    TS->>TS: Calculate relative_idx = 1234 - base_idx
    TS->>TS: Fetch mask from reg_masks[relative_idx]
    TS->>TS: Decode register values from reg_data
    TS-->>TF: Return register delta dictionary
    TF-->>Client: Return register delta dictionary
```

This process provides efficient access to trace data while maintaining the benefits of compression.

Sources: [plugins/tenet/trace/file.py:359-366](), [plugins/tenet/trace/file.py:1006-1054]()

---

# Page: Trace Reader

# Trace Reader

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/tenet/context.py](plugins/tenet/context.py)
- [plugins/tenet/trace/reader.py](plugins/tenet/trace/reader.py)

</details>



The Trace Reader is a core component of Tenet that provides a high-level, debugger-like interface for querying and navigating execution traces. It abstracts the complexity of the underlying trace storage format and offers intuitive APIs for accessing execution state (registers, memory) at any point in time, navigating through the trace, and performing various searches across the execution history. For information about the trace file format and storage, see [Trace File Format](#2.1).

## Overview

The `TraceReader` provides an intuitive interface that lets other components in Tenet query execution trace data without needing to understand the internal representation. It's positioned in the data flow between the raw trace data and the various visualization components.

```mermaid
flowchart TB
    subgraph "Input Layer"
        TraceFile["TraceFile"]
        TraceSegments["TraceSegments"]
    end

    subgraph "Access Layer"
        Reader["TraceReader"]
        Analysis["TraceAnalysis"]
    end

    subgraph "Visualization Layer"
        TraceView["TraceView"]
        RegisterView["RegisterView"]
        MemoryView["HexView"]
        StackView["Stack View"]
    end

    subgraph "Controllers"
        BP["BreakpointController"]
        Reg["RegisterController"]
        Mem["MemoryController"]
        Stack["StackController"]
    end

    TraceFile --> Reader
    TraceSegments --> Reader
    Reader --> Analysis
    Analysis --> Reader

    Reader --> TraceView
    Reader --> RegisterView
    Reader --> MemoryView
    Reader --> StackView

    Reader --> BP
    Reader --> Reg
    Reader --> Mem
    Reader --> Stack
```

Sources: [plugins/tenet/trace/reader.py:17-40](), [plugins/tenet/context.py:146-162]()

## Core Architecture

The Trace Reader is implemented as a Python class that wraps a `TraceFile` instance and provides higher-level query and navigation APIs. It also incorporates a `TraceAnalysis` component for enhanced features like ASLR offset detection.

```mermaid
classDiagram
    class TraceReader {
        -idx: int
        -trace: TraceFile
        -analysis: TraceAnalysis
        -arch: Architecture
        +seek(idx)
        +get_registers()
        +get_memory()
        +find_next_execution()
    }
    
    class TraceDelta {
        +registers
        +mem_reads
        +mem_writes
    }
    
    class TraceFile {
        +length: int
        +segments: List[TraceSegment]
        +get_segment(idx)
    }
    
    class TraceAnalysis {
        +slide: int
        +rebase_pointer()
    }
    
    TraceReader --> TraceFile: contains
    TraceReader --> TraceAnalysis: contains
    TraceReader --> TraceDelta: returns
```

The `TraceReader` is instantiated when a trace file is loaded through the Tenet UI. It maintains the current position in the trace (idx) and provides accessor methods to query the state at that position or navigate to different positions.

Sources: [plugins/tenet/trace/reader.py:52-64](), [plugins/tenet/context.py:157-162]()

## Key Properties and State Access

The `TraceReader` provides several properties and methods to access the current execution state:

| Property/Method | Description |
|----------------|-------------|
| `ip` | Current instruction pointer |
| `rebased_ip` | Instruction pointer adjusted for ASLR offset |
| `sp` | Current stack pointer |
| `registers` | Dictionary of all register values |
| `segment` | Current trace segment |
| `delta` | State changes since previous timestamp |
| `get_registers()` | Get register values at current or specified timestamp |
| `get_memory()` | Get memory values at current or specified timestamp |
| `read_pointer()` | Read a pointer-sized value from memory |

The `delta` property returns a `TraceDelta` object containing register changes and memory reads/writes that occurred at the current timestamp, which is useful for highlighting state changes in the UI.

Sources: [plugins/tenet/trace/reader.py:79-129](), [plugins/tenet/trace/reader.py:1549-1932]()

## Navigation API

The Trace Reader provides a rich set of methods for navigating through the trace:

```mermaid
flowchart LR
    subgraph "Basic Navigation"
        seek["seek(idx)"]
        seek_percent["seek_percent(%)"]
        step_forward["step_forward(n)"]
        step_backward["step_backward(n)"]
    end

    subgraph "Execution Navigation"
        seek_to_next["seek_to_next(address)"]
        seek_to_prev["seek_to_prev(address)"]
        seek_to_first["seek_to_first(address)"]
        seek_to_final["seek_to_final(address)"]
    end

    subgraph "Step Over Support"
        step_over_forward["step_over(forward)"]
        step_over_backward["step_over(backward)"]
    end
```

### Basic Navigation

* `seek(idx)`: Navigate to a specific index in the trace
* `seek_percent(percent)`: Navigate to an approximate percentage through the trace
* `step_forward(n=1, step_over=False)`: Step forward n instructions
* `step_backward(n=1, step_over=False)`: Step backward n instructions

### Advanced Navigation

* Step-over functionality for skipping function calls (when a disassembler context is available)
* Finding next/previous execution of specific addresses
* Getting future/past instruction pointers for preview

The step-over functionality is particularly complex as it needs to analyze the instruction stream and stack to determine when a call returns to properly simulate the behavior of a debugger's "step over" command.

Sources: [plugins/tenet/trace/reader.py:134-408](), [plugins/tenet/context.py:308-355]()

## Search and Query Features

### Execution Points

The Trace Reader can find timestamps where specific addresses are executed:

* `find_next_execution(address)`: Find the next execution of a specific address
* `find_prev_execution(address)`: Find the previous execution of a specific address
* `get_executions(address)`: Get all timestamps where an address is executed
* `get_executions_between(address, start, end)`: Get executions within a time range

### Memory Access

The reader can also search for memory access patterns:

* `find_next_read(address)`, `find_prev_read(address)`: Find memory reads
* `find_next_write(address)`, `find_prev_write(address)`: Find memory writes
* `find_next_access(address)`, `find_prev_access(address)`: Find any memory access
* Region-based variants for tracking access to ranges of memory

### Register Changes

* `find_next_register_change(reg_name)`: Find when a register changes next
* `find_prev_register_change(reg_name)`: Find when a register last changed

Sources: [plugins/tenet/trace/reader.py:417-1490]()

## Resolution-Based Searching

One important performance optimization in the Trace Reader is the concept of "resolution" for searches. This allows the reader to return approximate results when high precision isn't needed, significantly improving performance when visualizing large traces.

```mermaid
flowchart TD
    subgraph "High Resolution (1)"
        HR["Check every instruction"]
    end
    
    subgraph "Medium Resolution (100)"
        MR["Sample every ~100 instructions"]
    end
    
    subgraph "Low Resolution (10,000)"
        LR["Sample every ~10,000 instructions"]
    end
    
    resolution["Select Resolution based on visualization needs"]
    
    resolution --> HR
    resolution --> MR
    resolution --> LR
    
    HR --> high_detail["Detailed View (zoomed in)"]
    MR --> medium_detail["Medium Detail"]
    LR --> overview["Overview (zoomed out)"]
```

When visualizing a 10-million instruction trace in a 1000-pixel timeline, there's no need to fetch every single execution point since many would map to the same pixel. The resolution parameter allows requesting just enough detail for the current visualization scale.

Sources: [plugins/tenet/trace/reader.py:390-415]()

## Memory Access Representation

The Trace Reader uses an efficient representation for memory access patterns. Memory is tracked in aligned chunks with access masks to indicate which bytes within the chunk were accessed:

```mermaid
flowchart TD
    subgraph "Memory Address Space"
        addr1["0x1000 (aligned)"]
        addr2["0x1008 (aligned)"]
        addr3["0x1010 (aligned)"]
    end
    
    subgraph "Access Tracking"
        mask1["Access Mask: 0x03"]
        mask2["Access Mask: 0xFF"]
        mask3["Access Mask: 0x80"]
    end
    
    addr1 --> mask1
    addr2 --> mask2
    addr3 --> mask3
    
    mask1 -.- byte_access1["Bytes 0-1 accessed"]
    mask2 -.- byte_access2["All bytes accessed"]
    mask3 -.- byte_access3["Byte 7 accessed"]
```

This representation makes it efficient to search for accesses to specific memory addresses or regions within the trace.

Sources: [plugins/tenet/trace/reader.py:1492-1544]()

## Performance Considerations

As noted in the code comments, the current Python implementation of the Trace Reader is intended as a prototype rather than a production-ready implementation. For production use with large traces, the interface should be maintained but implemented in a native language for better performance.

```mermaid
flowchart LR
    subgraph "Current Implementation"
        python["Python TraceReader"]
        limited["Limited Scalability"]
    end
    
    subgraph "Future Implementation"
        native["Native Language Implementation"]
        scaled["Scaled to Billions of Instructions"]
    end
    
    python --> limited
    api["Same API Interface"] --> native
    native --> scaled
```

The current implementation is adequate for demonstrating the capabilities of Tenet and for working with smaller traces, but may struggle with traces containing billions of instructions.

Sources: [plugins/tenet/trace/reader.py:24-40]()

## Integration with Tenet Context

The Trace Reader is created and managed by the `TenetContext` class, which serves as the central hub for the plugin. When a trace is loaded, the context creates a new TraceReader instance and connects it to the various UI components and controllers.

```mermaid
sequenceDiagram
    participant User
    participant Context as "TenetContext"
    participant Reader as "TraceReader"
    participant UI as "UI Components"
    
    User->>Context: load_trace(filepath)
    Context->>Reader: create TraceReader
    Reader->>Reader: load TraceFile
    Reader->>Reader: create TraceAnalysis
    Context->>UI: attach_reader(reader)
    Context->>Reader: connect callbacks
    User->>UI: interact with UI
    UI->>Reader: query trace data
    Reader->>UI: return results
```

The `TenetContext` also manages the lifecycle of the TraceReader, including creation and cleanup.

Sources: [plugins/tenet/context.py:143-199](), [plugins/tenet/context.py:200-232]()

## Callbacks and Event Handling

The TraceReader implements a callback system for notifying other components when the current trace position changes:

* `idx_changed(callback)`: Register a callback for when the trace position changes
* `_notify_idx_changed()`: Internal method to trigger the callbacks

This allows UI components to update when the user navigates to a different point in the trace.

Sources: [plugins/tenet/trace/reader.py:1937-1947](), [plugins/tenet/context.py:356-391]()

---

# Page: Trace Analysis

# Trace Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/tenet/trace/analysis.py](plugins/tenet/trace/analysis.py)
- [plugins/tenet/trace/reader.py](plugins/tenet/trace/reader.py)

</details>



This page documents the trace analysis system within Tenet, which is responsible for augmenting raw trace data with additional context that makes it more useful for reverse engineering. The trace analysis system serves as a bridge between raw execution traces and the higher-level debugging features offered by Tenet, enabling accurate address mapping and region identification. For information about how traces are stored and accessed, see [Trace File Format](#2.1) and [Trace Reader](#2.2).

## Overview

The `TraceAnalysis` class examines execution traces to enhance them with additional metadata, particularly:

1. ASLR (Address Space Layout Randomization) detection and resolution
2. Identification of unmapped memory regions in the trace

```mermaid
graph TD
    subgraph "TraceAnalysis System"
        TA["TraceAnalysis"] --> ASLR["ASLR Detection"]
        TA --> Unmapped["Unmapped Region Detection"]
    end
    
    subgraph "Inputs"
        TF["TraceFile"] --> TA
        DC["Disassembler Context"] --> TA
    end
    
    subgraph "Outputs"
        ASLR --> RS["Rebased Addresses"]
        Unmapped --> UEP["Unmapped Entry Points"]
    end
    
    subgraph "Consumers"
        TR["TraceReader"] --> TA
        TR --> RP["rebase_pointer()"]
        TR --> RIP["rebased_ip property"]
    end
```

Sources: [plugins/tenet/trace/analysis.py:22-27](), [plugins/tenet/trace/reader.py:62-64]()

## ASLR Resolution

ASLR is a security feature that randomizes the base addresses of loaded executables and libraries. This creates a challenge for trace analysis since addresses in the trace will not match addresses in the disassembler. The `TraceAnalysis` class resolves this by calculating the "slide" between trace and disassembler addresses.

```mermaid
flowchart TD
    subgraph "ASLR Resolution Process"
        A["Collect instruction addresses"] --> 
        B["Bucket addresses by lower 12 bits"] -->
        C["Compare trace and disasm buckets"] -->
        D["Calculate potential slides"] -->
        E["Find most frequent slide"] -->
        F["Validate slide (>95% match)"] -->
        G["Store slide for address translation"]
    end

    subgraph "Address Translation"
        TA["Trace Address"] --> RPF["rebase_pointer()"]
        RPF --> DA["Disassembler Address"]
    end
```

The ASLR resolution algorithm works as follows:

1. Collects all instruction addresses from the disassembler
2. Buckets addresses by their lower 12 bits (page offset)
3. Does the same for addresses in the trace
4. Calculates potential ASLR slides between matching buckets
5. Finds the most frequent slide value
6. Validates that the slide produces a high match rate (>95%)
7. Stores the slide for future address translations

Sources: [plugins/tenet/trace/analysis.py:73-205]()

### ASLR Slide Calculation

The following table outlines the key steps in the ASLR slide calculation process:

| Step | Description |
|------|-------------|
| Address Collection | Gathers all instruction addresses from disassembler |
| Bucketing | Groups addresses by lower 12 bits (non-ASLR'd portion) |
| Slide Frequency Analysis | Counts occurrences of each potential slide value |
| Validation | Ensures high match rate (>95%) between rebased addresses |
| Application | Stores slide and remapped region information |

Once the ASLR slide is identified, it is used to translate addresses between trace space and disassembler space via the `rebase_pointer` method.

Sources: [plugins/tenet/trace/analysis.py:73-205](), [plugins/tenet/trace/analysis.py:39-50]()

## Unmapped Region Detection

Execution traces often contain code that runs in memory regions not present in the disassembler. These could be:

- Dynamically generated code
- Shellcode
- Libraries not loaded in the disassembler

The `TraceAnalysis` class identifies transitions between mapped and unmapped regions, recording "entry points" where execution leaves mapped code.

```mermaid
sequenceDiagram
    participant TR as "Trace Reader"
    participant TA as "TraceAnalysis"
    participant MP as "Mapped Regions"
    participant UM as "Unmapped Entry Points"
    
    Note over TR,UM: For each instruction in trace
    TR->>TA: Check if address is mapped
    TA->>MP: Address in mapped region?
    
    alt Address is mapped
        MP->>TA: Yes, update last_good_idx
    else Address is unmapped
        MP->>TA: No
        TA->>UM: Record last_good_idx as entry point
        TA->>TA: Reset last_good_idx
    end
    
    TR->>TA: get_prev_mapped_idx(idx)
    TA->>TR: Return nearest unmapped entry point
```

Sources: [plugins/tenet/trace/analysis.py:207-253](), [plugins/tenet/trace/analysis.py:52-60]()

### Implementation Details

The unmapped region detection process:

1. Uses the ASLR slide to determine which addresses are mapped in the disassembler
2. Tracks the "last good index" (last position in mapped code)
3. When execution moves to an unmapped region, records the last good index
4. Provides a lookup method (`get_prev_mapped_idx`) to find the nearest entry point before a given index

This information helps users navigate between mapped and unmapped regions and understand where execution diverges from the loaded binary.

Sources: [plugins/tenet/trace/analysis.py:207-253]()

## Integration with Trace Reader

The `TraceReader` instantiates a `TraceAnalysis` object and uses it to provide enhanced trace navigation and analysis features.

```mermaid
classDiagram
    class TraceReader {
        +idx: int
        +trace: TraceFile
        +analysis: TraceAnalysis
        +ip: int
        +rebased_ip: int
        +seek(idx)
        +find_next_execution(address)
    }
    
    class TraceAnalysis {
        +slide: int
        +_remapped_regions: list
        +_unmapped_entry_points: list
        +rebase_pointer(address)
        +get_prev_mapped_idx(idx)
        -_analyze_aslr()
        -_analyze_unmapped()
    }
    
    TraceReader --> TraceAnalysis: uses
```

Key integration points:

1. The `rebased_ip` property in `TraceReader` uses `TraceAnalysis.rebase_pointer()` to map the current instruction pointer to disassembler space
2. Execution breakpoint navigation uses rebased addresses to find matching instructions
3. Region navigation can use unmapped entry points to move between known and unknown code regions

Sources: [plugins/tenet/trace/reader.py:62-64](), [plugins/tenet/trace/reader.py:89-91]()

## API Reference

The `TraceAnalysis` class provides the following public methods and attributes:

| Method/Attribute | Description |
|------------------|-------------|
| `rebase_pointer(address)` | Translates an address between trace space and disassembler space |
| `get_prev_mapped_idx(idx)` | Returns the previous trace index that falls within a mapped region |
| `slide` | The calculated ASLR slide value (or None if no slide was detected) |

Sources: [plugins/tenet/trace/analysis.py:39-60]()

## Future Enhancements

The current implementation focuses on basic ASLR resolution and unmapped region detection. As noted in the code comments, future enhancements might include:

> "In the future, I imagine this file will be used to indexing events such as function calls, returns, entry and exit to unmapped regions, service pointer annotations, and much more." — [plugins/tenet/trace/analysis.py:16-19]()

Potential future enhancements could include:

1. Function call/return detection and indexing
2. Multi-module ASLR support for complex binaries
3. Service pointer annotations
4. Classification of unmapped regions by likely source (JIT code, shellcode, etc.)
5. Performance optimizations for large trace files

Sources: [plugins/tenet/trace/analysis.py:9-20]()

---

# Page: User Interface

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

# Page: Trace View

# Trace View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/tenet/context.py](plugins/tenet/context.py)
- [plugins/tenet/ui/trace_view.py](plugins/tenet/ui/trace_view.py)

</details>



The Trace View is a key component of Tenet that visualizes program execution history from a loaded trace. It provides both global and zoomed views of the execution timeline, allowing navigation through the trace and visualization of events like memory accesses and breakpoints. This document explains the Trace View's architecture, visualization methods, and user interaction features.

For information about the underlying trace data structures and processing, see [Trace System](#2). For details on how breakpoints integrate with the Trace View, see [Breakpoint Controller](#4.2).

## Component Structure

The Trace View system in Tenet consists of three primary classes that work together to provide trace visualization functionality:

```mermaid
classDiagram
    class TraceBar {
        -reader: TraceReader
        -start_idx: int
        -end_idx: int
        +attach_reader(reader)
        +set_bounds(start_idx, end_idx)
        +set_selection(start_idx, end_idx)
        -_draw_base()
        -_draw_highlights()
        -_draw_selection()
        -_draw_cursor()
    }

    class TraceView {
        -trace_global: TraceBar
        -trace_local: TraceBar
        +attach_reader(reader)
        +detach_reader()
    }

    class TraceDock {
        -view: TraceView
        +attach_reader(reader)
        +detach_reader()
    }

    TraceDock --> TraceView : contains
    TraceView --> "2" TraceBar : contains
    TraceBar ..> TraceReader : uses
```

- **TraceBar**: The core visualization component that renders a portion of the execution trace. It handles drawing, user interaction, and selection mechanics.

- **TraceView**: Manages two TraceBar instances - a global overview and a zoomed local view - and coordinates their interactions.

- **TraceDock**: A Qt toolbar that houses the TraceView and provides integration with the disassembler's UI.

The `TenetContext` initializes and manages these components, connecting them to the `TraceReader` when a trace is loaded.

Sources: [plugins/tenet/ui/trace_view.py:20-40](), [plugins/tenet/ui/trace_view.py:1221-1311](), [plugins/tenet/ui/trace_view.py:1314-1335](), [plugins/tenet/context.py:42-66]()

## Integration with Tenet Architecture

The Trace View is a core UI component in Tenet's architecture, interacting with multiple subsystems:

```mermaid
flowchart TD
    subgraph "Tenet Architecture"
        TenetContext["TenetContext"]
        TraceReader["TraceReader"]
        BPController["BreakpointController"]
        RegController["RegisterController"]
        MemController["MemoryController"]
        
        subgraph "UI Components"
            TraceViz["TraceDock/TraceView"]
            RegView["RegisterView"]
            MemView["MemoryView"]
        end
        
        TenetContext --> TraceReader
        TenetContext --> BPController
        TenetContext --> RegController
        TenetContext --> MemController
        TenetContext --> TraceViz

        TraceReader --> TraceViz : "data"
        TraceReader --> RegView : "data"
        TraceReader --> MemView : "data"
        
        BPController --> TraceViz : "highlights breakpoints"
        
        TraceViz -->|"navigation\nevents"| TraceReader
        TraceViz -->|"selection\nchanges"| RegView
        TraceViz -->|"selection\nchanges"| MemView
    end
```

When a user navigates in the Trace View (by clicking or scrolling), it sends navigation commands to the `TraceReader`, which updates its current position. The `TraceReader` then notifies other components (Register View, Memory View) of the position change, updating their display to show the state at that point in the trace.

Sources: [plugins/tenet/context.py:157-199](), [plugins/tenet/ui/trace_view.py:189-205](), [plugins/tenet/ui/trace_view.py:1251-1256]()

## Visualization Modes

The Trace View adapts its visualization based on the density of instructions being displayed:

```mermaid
flowchart TB
    subgraph "Visualization Modes"
        direction TB
        VC["Visualization Controller"]
        
        subgraph "Cell-Based Mode"
            direction LR
            C1["Cell 1"] --- C2["Cell 2"] --- C3["Cell 3"]
            C1 -->|"Each cell = one\ninstruction"| C1
        end
        
        subgraph "Trace-Based Mode"
            direction LR
            T["Dense line representation\nfor high instruction density"]
        end
        
        VC -->|"Low density\n(zoomed in)"| "Cell-Based Mode"
        VC -->|"High density\n(zoomed out)"| "Trace-Based Mode"
        
        DensityCalc["Density = instructions/pixel"]
    end
```

1. **Cell-Based Visualization (Zoomed In)**
   - Each executed instruction is represented as a distinct "cell"
   - Cells have configurable height, border, and spacing
   - Used when there's enough vertical space to show individual instructions

2. **Trace-Based Visualization (Zoomed Out)**
   - Instructions are represented as a continuous "landscape" with colored lines
   - Used when instruction density is too high for individual cells
   - Provides a macro view of the execution trace

The visualization mode is automatically determined based on the calculated density (instructions per pixel) and available display space.

Sources: [plugins/tenet/ui/trace_view.py:386-442](), [plugins/tenet/ui/trace_view.py:858-898](), [plugins/tenet/ui/trace_view.py:899-957]()

## Rendering Layers

The TraceBar visualization is built using multiple rendering layers that combine to create the final display:

```mermaid
flowchart TD
    subgraph "TraceBar Rendering Layers"
        Base["Base Layer\nInstruction Trace/Cells"]
        Highlights["Highlights Layer\nBreakpoints & Memory Accesses"]
        Selection["Selection Layer\nUser-Selected Regions"]
        Border["Border Layer\nTrace Border"]
        Cursor["Cursor Layer\nCurrent Position"]
        Final["Final Composite Image"]
        
        Base --> Final
        Highlights --> Final
        Selection --> Final
        Border --> Final
        Cursor --> Final
    end
```

Each layer is rendered independently and then combined in the `paintEvent` method:

1. **Base Layer**: Shows the execution history as either cells or trace lines
2. **Highlights Layer**: Visualizes memory accesses and breakpoints
3. **Selection Layer**: Shows user-selected regions of the trace
4. **Border Layer**: Draws the border around the trace visualization
5. **Cursor Layer**: Indicates the current execution position

This layered approach allows for efficient rendering, as only the affected layers need to be redrawn when something changes.

Sources: [plugins/tenet/ui/trace_view.py:788-834](), [plugins/tenet/ui/trace_view.py:835-957](), [plugins/tenet/ui/trace_view.py:958-1038](), [plugins/tenet/ui/trace_view.py:1039-1121](), [plugins/tenet/ui/trace_view.py:1122-1176](), [plugins/tenet/ui/trace_view.py:1177-1204]()

## User Interaction Model

The Trace View provides several ways for users to interact with the execution trace:

```mermaid
flowchart LR
    subgraph "User Interactions"
        Click["Single Click\nJump to Position"]
        Drag["Click & Drag\nSelect Region"]
        Scroll["Mouse Wheel\nStep Through Trace"]
        Context["Right Click\nContext Menu"]
        
        subgraph "Selection Actions"
            ZoomIn["Zoom In\nShow Selected Region"]
            Navigate["Navigate\nGo to Selected Position"]
        end
        
        Click --> Navigate
        Drag --> ZoomIn
        
        subgraph "Context Menu Options"
            LoadTrace["Load New Trace"]
            CloseTrace["Close Trace"]
            ClearBPs["Clear All Breakpoints"]
        end
        
        Context --> LoadTrace
        Context --> CloseTrace
        Context --> ClearBPs
    end
```

### Navigation and Selection

1. **Clicking**:
   - Click anywhere on the trace to navigate to that point
   - The system includes "magnetism" that helps users click on highlighted events like breakpoints

2. **Selection**:
   - Click and drag to select a region of the trace
   - In the global view, selections are visualized and can be used to set the bounds of the local view
   - In the local view, selections update the global view's selected region

3. **Scrolling**:
   - Mouse wheel scrolls forward/backward through the trace
   - Holding Shift while scrolling activates "step over" mode

### Context Menu

Right-clicking on the Trace View provides options for:
- Loading a new trace
- Closing the current trace
- Clearing all breakpoints

Sources: [plugins/tenet/ui/trace_view.py:272-368](), [plugins/tenet/ui/trace_view.py:631-708](), [plugins/tenet/ui/trace_view.py:1275-1303]()

## Coordinate Translation

A critical aspect of the Trace View is translating between screen coordinates and trace indices:

```mermaid
flowchart LR
    subgraph "Coordinate Mapping System"
        ScreenY["Screen Y-Coordinate"]
        TraceIdx["Trace Index (idx)"]
        
        ScreenY -->|"_pos2idx()"| TraceIdx
        TraceIdx -->|"_idx2pos()"| ScreenY
        
        CalcDensity["Calculate Density\n(instructions/pixel)"]
        CellMetrics["Cell Height, Border,\nand Spacing"]
        
        CalcDensity --> "_pos2idx()"
        CalcDensity --> "_idx2pos()"
        CellMetrics --> "_pos2idx()"
        CellMetrics --> "_idx2pos()"
    end
```

The Trace View implements two key translation methods:

1. `_idx2pos(idx)`: Converts a trace index to its corresponding Y-coordinate in the visualization
2. `_pos2idx(y)`: Converts a Y-coordinate to the closest corresponding trace index

These translation functions handle both cell-based and trace-based visualizations, accounting for different rendering metrics in each mode.

Sources: [plugins/tenet/ui/trace_view.py:443-493](), [plugins/tenet/ui/trace_view.py:494-534]()

## Highlight System

The Trace View visualizes various events in the trace through a highlighting system:

### Types of Highlights

1. **Execution Breakpoints**: Shows when instruction breakpoints are hit
2. **Memory Reads**: Visualizes memory read operations at breakpoint addresses
3. **Memory Writes**: Shows memory write operations at breakpoint addresses
4. **Current Position**: Highlights the current execution position

### Implementation

The highlight system queries the `TraceReader` for events like memory accesses and instruction executions. It then renders these events at their corresponding positions on the visualization:

- In cell mode, highlighted events are shown as colored cell backgrounds
- In trace mode, highlighted events are shown as colored lines

Events can be highlighted in response to:
- Breakpoints set by the user
- Memory regions being monitored
- The current trace position

Sources: [plugins/tenet/ui/trace_view.py:730-773](), [plugins/tenet/ui/trace_view.py:974-1038]()

## Global and Local Views

The Trace View includes two coordinated visualization bars:

1. **Global View** (`trace_global`): Shows the entire trace or a large section of it, providing context and overview
2. **Local View** (`trace_local`): Shows a zoomed-in view of a selected region from the global view

These views are connected through selection events:
- Selecting a region in the global view updates the bounds of the local view
- Selecting a region in the local view updates the selection in the global view

This dual-view approach allows users to maintain context while examining specific parts of the trace in detail.

Sources: [plugins/tenet/ui/trace_view.py:1232-1269]()

## Integration with Disassembler

The Trace View is integrated with the disassembler through the `TraceDock` class, which creates a Qt toolbar containing the Trace View. When the user navigates in the trace, the disassembler's view is synchronized to show the corresponding code:

```mermaid
sequenceDiagram
    participant User
    participant TraceView
    participant TraceReader
    participant TenetContext
    participant Disassembler
    
    User->>TraceView: Click on position
    TraceView->>TraceReader: seek(idx)
    TraceReader-->>TenetContext: idx_changed event
    TenetContext->>TraceReader: Get current IP
    TraceReader-->>TenetContext: Return rebased address
    TenetContext->>Disassembler: Navigate to address
    Disassembler-->>User: Update display
```

The `_idx_changed` method in `TenetContext` handles this synchronization, rebasing trace addresses to match the disassembler's memory space and navigating to the appropriate location.

Sources: [plugins/tenet/context.py:356-392](), [plugins/tenet/ui/trace_view.py:1314-1335]()

## Context Menu and User Actions

The Trace View includes a context menu that provides access to common actions:

| Action | Description |
|--------|-------------|
| Clear all breakpoints | Removes all breakpoints from the current trace |
| Load new trace | Opens a file dialog to select and load a new trace file |
| Close trace | Closes the current trace and resets the UI |

These actions are implemented through the `_ctx_menu_handler` method in the `TraceView` class.

Sources: [plugins/tenet/ui/trace_view.py:1272-1303]()

## Technical Notes

1. **MVC Pattern Exception**: Unlike other UI components in Tenet, the Trace View doesn't strictly follow the Model-View-Controller pattern. As noted in a TODO comment, this is because it was prototyped last and the logic hasn't been moved into a dedicated controller class yet.

2. **Painting Optimization**: The Trace View uses Qt's painting system with multiple image layers. Each layer is managed separately and combined in the final display. The code includes specific handling for Qt's image resources to prevent memory leaks.

3. **Dynamic Metrics**: Cell visualization metrics (height, border, spacing) are dynamically calculated based on available space and the number of instructions to display, allowing the visualization to adapt to different window sizes and zoom levels.

Sources: [plugins/tenet/ui/trace_view.py:9-18](), [plugins/tenet/ui/trace_view.py:108-117](), [plugins/tenet/ui/trace_view.py:386-442]()

---

# Page: Register View

# Register View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/tenet/registers.py](plugins/tenet/registers.py)
- [plugins/tenet/ui/reg_view.py](plugins/tenet/ui/reg_view.py)

</details>



The Register View component in Tenet provides a real-time visualization of CPU register values during trace analysis. This view displays the current state of all CPU registers, highlights changes between trace positions, and enables navigation through the trace based on register value changes. This document covers the Register View's architecture, components, and key features. For information about memory visualization, see [Memory View](#3.3).

## Architecture

The Register View follows the Model-View-Controller (MVC) pattern, with clear separation between data representation, visual presentation, and interaction logic.

```mermaid
flowchart TD
    subgraph "User Interface"
        RV["RegisterView"]
        RA["RegisterArea"]
        TS["TimestampShell"]
    end

    subgraph "Controller"
        RC["RegisterController"]
    end

    subgraph "Model"
        RM["RegistersModel"]
    end

    subgraph "External Components"
        TC["TenetContext"]
        TR["TraceReader"]
        BP["BreakpointController"]
        MC["MemoryController"]
    end

    RV --> RA
    RV --> TS
    RC --> RM
    RA --> RC
    TS --> RC
    RC --> TC
    RC <--> TR
    RC <--> BP
    RC <--> MC
```

Sources: [plugins/tenet/ui/reg_view.py:7-30](). [plugins/tenet/registers.py:18-31]().

## Components

### RegisterView

The `RegisterView` class serves as the main container widget that hosts the RegisterArea and TimestampShell components. It manages the layout and coordinates refresh operations between its child components.

```mermaid
classDiagram
    class RegisterView {
        +controller
        +model
        +reg_area
        +idx_shell
        +refresh()
        -_init_ui()
    }
    
    class RegisterArea {
        +pctx
        +controller
        +model
        +refresh()
        +mousePressEvent()
        +mouseDoubleClickEvent()
        +paintEvent()
    }
    
    class TimestampShell {
        +model
        +controller
        +head
        +shell
        +refresh()
    }
    
    RegisterView --> RegisterArea: contains
    RegisterView --> TimestampShell: contains
```

Sources: [plugins/tenet/ui/reg_view.py:7-35]().

### RegisterArea

The `RegisterArea` is the primary visual component that displays register names, values, and navigation arrows. It inherits from `QAbstractScrollArea` and implements custom drawing and interaction logic.

Key features:
- Custom painting of register names and values
- Highlighting of changed register values
- Navigation arrows for seeking to next/previous register change
- Double-click support for setting execution breakpoints on instruction pointer

```mermaid
flowchart LR
    subgraph "RegisterField"
        name["Name Rect"]
        value["Value Rect"]
        prev["Previous Arrow"]
        next["Next Arrow"]
    end
    
    name --> value
    prev --> name
    name --> next
    
    subgraph "Mouse Interactions"
        click_name["Click on Name"]
        click_value["Click on Value"]
        click_prev["Click on Prev Arrow"]
        click_next["Click on Next Arrow"]
        dclick_ip["Double-click on IP"]
    end
    
    click_name -->|"Focus register name"| name
    click_value -->|"Focus register value"| value
    click_prev -->|"Seek to previous change"| prev
    click_next -->|"Seek to next change"| next
    dclick_ip -->|"Set execution breakpoint"| value
```

Sources: [plugins/tenet/ui/reg_view.py:84-538]().

### TimestampShell

The `TimestampShell` provides a command line interface for navigating to specific positions in the trace. It displays the current trace position (index) and allows direct entry of timestamps or special commands.

Features:
- Display of current trace position
- Direct navigation to specific indices
- Command parsing for special navigation (percentage-based seeking, seeking to last mapped address)

Sources: [plugins/tenet/ui/reg_view.py:36-83](), [plugins/tenet/registers.py:165-248]().

## Register Visualization

Each register is displayed with its name, current value, and navigation arrows. The register values are colored to indicate changes:

| Element | Description |
|---------|-------------|
| Register Name | The CPU register identifier (e.g., RAX, RBX, RIP) |
| Value | The current hexadecimal value of the register |
| Previous Arrow | Navigates to previous change of this register |
| Next Arrow | Navigates to next change of this register |

The Register View highlights register changes in several ways:
- Registers that changed as a result of the previous instruction execution are highlighted
- The instruction pointer (IP) is specially highlighted when it matches an active execution breakpoint
- Selected registers are highlighted with the standard selection color

```mermaid
graph LR
    subgraph "Register Layout Example"
        reg_name["Register Name"] --> prev_arrow["◀"]
        prev_arrow --> reg_value["Register Value"]
        reg_value --> next_arrow["▶"]
    end
```

Sources: [plugins/tenet/ui/reg_view.py:424-487]().

## Register Field Structure

Each register is represented by a `RegisterField` object that stores the layout information for rendering:

```mermaid
classDiagram
    class RegisterField {
        +name: string
        +name_rect: QRect
        +value_rect: QRect
        +prev_rect: QRect
        +next_rect: QRect
    }
```

Sources: [plugins/tenet/ui/reg_view.py:539-545]().

## User Interactions

### Mouse Controls

The Register View supports the following mouse interactions:

| Mouse Action | Target | Result |
|--------------|--------|--------|
| Left Click | Register Name | Focus register name |
| Left Click | Register Value | Focus register value |
| Left Click | Previous Arrow | Navigate to previous change of this register |
| Left Click | Next Arrow | Navigate to next change of this register |
| Left Click | Empty Area | Clear register focus |
| Double Click | IP Value | Set execution breakpoint on current IP |
| Double Click | Empty Area | Clear execution breakpoints |
| Right Click | Register | Show context menu |
| Mouse Wheel | IP Value | Navigate to previous/next execution breakpoint |

Sources: [plugins/tenet/ui/reg_view.py:286-407]().

### Context Menu

Right-clicking on a register value displays a context menu with the following options:

- Copy value - Copies the register value to the clipboard
- Follow in dump - Navigates the memory view to the address contained in the register
- Follow in disassembler - Navigates the disassembler to the address contained in the register
- Clear code breakpoints - Removes all execution breakpoints

Sources: [plugins/tenet/ui/reg_view.py:125-252]().

## Model and Data Management

The `RegistersModel` maintains the following state:

- Current registers and their values
- The registers that changed due to execution (delta_trace)
- The registers that changed due to navigation (delta_navigation)
- Currently focused register name and value
- Current trace position (idx)

```mermaid
classDiagram
    class RegistersModel {
        +idx: int
        +registers: dict
        +delta_trace: list
        +delta_navigation: list
        +focused_reg_name: string
        +focused_reg_value: string
        +execution_breakpoints: set
        +arch: Architecture
        +reset()
        +set_registers(registers, delta)
        +registers_changed(callback)
    }
```

Sources: [plugins/tenet/registers.py:280-376]().

## Controller Logic

The `RegisterController` implements all the logic for interacting with the Register View:

- Handling user interface events
- Managing the connection to the trace reader
- Processing timestamp navigation commands
- Updating the model when the trace position changes
- Responding to breakpoint changes

```mermaid
flowchart TD
    subgraph "Controller Operations"
        attach["attach_reader()"]
        detach["detach_reader()"]
        show["show()"]
        hide["hide()"]
        set_bp["set_ip_breakpoint()"]
        evaluate["evaluate_expression()"]
        focus["focus_register_*()"]
        follow["follow_in_dump()"]
    end
    
    subgraph "Events"
        idx_changed["_idx_changed()"]
        bp_changed["_breakpoints_changed()"]
    end
    
    attach --> idx_changed
    idx_changed --> set_registers["set_registers()"]
    bp_changed --> refresh["refresh()"]
    evaluate --> commands["_handle_command()"]
```

Sources: [plugins/tenet/registers.py:18-279]().

## Navigation Features

The Register View provides several methods for navigating through the trace:

1. **Register-based navigation**: Clicking the arrows next to a register navigates to the next/previous change of that register
2. **Timestamp navigation**: Entering a timestamp in the shell navigates directly to that position
3. **Command-based navigation**:
   - `!n` - Navigate to n% of the trace (e.g., `!0` for start, `!100` for end)
   - `!last` - Navigate to the last mapped address in the trace
4. **Breakpoint navigation**: Mouse wheel over the IP value navigates between execution breakpoints

Sources: [plugins/tenet/registers.py:165-248](), [plugins/tenet/ui/reg_view.py:286-317]().

## Integration with Tenet

The Register View integrates with other Tenet components:

- Trace Reader: Provides register values and change notifications
- Breakpoint Controller: Manages execution breakpoints
- Memory Controller: Allows following register values in memory
- Trace View: Coordinates navigation events
- Plugin Context: Provides access to all plugin subsystems
- Theme System: Provides colors for UI elements

Sources: [plugins/tenet/registers.py:18-31](), [plugins/tenet/registers.py:87-110]().

---

# Page: Memory View

# Memory View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/tenet/hex.py](plugins/tenet/hex.py)
- [plugins/tenet/ui/hex_view.py](plugins/tenet/ui/hex_view.py)

</details>



The Memory View is a hex dump visualization component in Tenet that allows users to examine and interact with memory contents from an execution trace. This view displays memory in hexadecimal format, highlights memory access events, supports memory breakpoints, and provides navigation capabilities between memory events during trace analysis.

## Overview

```mermaid
graph TD
    subgraph "Memory View System"
        HexController["HexController"]
        HexModel["HexModel"]
        HexView["HexView"]
    end
    
    subgraph "Integration"
        TraceReader["TraceReader"]
        BreakpointController["BreakpointController"]
        TenetContext["TenetContext"]
    end
    
    HexController --> HexModel
    HexController --> HexView
    HexView --> HexModel
    
    TraceReader --> HexController
    HexController --> BreakpointController
    TenetContext --> HexController
    
    HexController --> |"refresh_memory()"| HexView
    TraceReader --> |"get_memory()"| HexModel
    BreakpointController --> |"memory_breakpoints"| HexModel
```

Sources: [plugins/tenet/hex.py:18-171](), [plugins/tenet/ui/hex_view.py:8-21]()

The Memory View follows a Model-View-Controller (MVC) architecture:

- **HexModel**: Stores memory data, selection state, and view configuration
- **HexView**: Qt widget that renders memory contents and handles user interaction
- **HexController**: Coordinates between the model, view, and other Tenet components

## UI Layout

```mermaid
graph LR
    subgraph "HexView Layout"
        AddressArea["Address Area"]
        HexArea["Hex Data Area"]
        AuxArea["ASCII Area"]
    end
    
    AddressArea --> |"separator"| HexArea
    HexArea --> |"separator"| AuxArea
    
    style AddressArea fill:white,stroke:black
    style HexArea fill:white,stroke:black
    style AuxArea fill:white,stroke:black
```

Sources: [plugins/tenet/ui/hex_view.py:684-710]()

The Memory View interface consists of three main areas:

1. **Address Area**: Displays memory addresses for each line (left column)
2. **Hex Data Area**: Shows memory contents in hexadecimal format (middle section)
3. **ASCII Area**: Displays the ASCII representation of memory bytes (right column)

Each section is rendered with appropriate styling and highlighting based on memory events, breakpoints, and user selections.

## Data Model

The `HexModel` stores all data required for the Memory View display:

| Property | Description |
|----------|-------------|
| `data` | Raw byte data from memory |
| `mask` | Indicates which bytes are known (0xFF) or unknown (0x00) |
| `address` | Base address of the displayed memory region |
| `data_size` | Number of bytes to display |
| `delta` | Memory read/write events |
| `fade_address` | Address threshold where content fading begins |
| `pointer_size` | Size of memory pointers (4 or 8 bytes) |
| `hex_format` | Display format for bytes (byte, dword, qword, magic) |
| `aux_format` | Format for auxiliary display (ASCII) |
| `num_bytes_per_line` | Number of bytes displayed per horizontal line |

Sources: [plugins/tenet/hex.py:217-305]()

## Memory Visualization

The Memory View visualizes memory content with various highlighting features:

```mermaid
graph TD
    subgraph "Memory Highlighting"
        MemRead["Memory Read"]
        MemWrite["Memory Write"]
        UserSelection["User Selection"]
        BreakpointRegion["Breakpoint Region"]
        Pointer["Pointer Detection"]
    end
    
    subgraph "HexView"
        Paint["_paint_line()"]
    end
    
    Paint --> MemRead
    Paint --> MemWrite
    Paint --> UserSelection
    Paint --> BreakpointRegion
    Paint --> Pointer
    
    MemRead --> |"Highlight"| Memory["Memory Display"]
    MemWrite --> |"Highlight"| Memory
    UserSelection --> |"Highlight"| Memory
    BreakpointRegion --> |"Highlight"| Memory
    Pointer --> |"Format"| Memory
```

Sources: [plugins/tenet/ui/hex_view.py:712-1012]()

Key visualization features include:

1. **Memory Access Highlighting**: Memory reads and writes are highlighted with distinct colors
2. **Breakpoint Visualization**: Areas with active memory breakpoints are highlighted
3. **Selection Highlighting**: User-selected memory regions receive special highlighting
4. **Pointer Detection**: In "magic" mode, the view attempts to identify and format pointers
5. **Faded Regions**: Areas beyond the `fade_address` are displayed with reduced opacity

The painting process is handled by the `_paint_line()` and related methods, which render each line of hex data with appropriate formatting based on the current state.

## User Interaction

### Selection and Navigation

The Memory View supports various interaction methods:

1. **Mouse Selection**: Click and drag to select memory regions
2. **Scrolling Navigation**: Mouse wheel scrolls through memory
3. **Address Navigation**: Press 'G' to jump to a specific memory address
4. **Memory Access Navigation**: Hovering over memory access regions and scrolling navigates between accesses

Sources: [plugins/tenet/ui/hex_view.py:472-571]()

```mermaid
sequenceDiagram
    participant "User" as User
    participant "HexView" as View
    participant "HexController" as Controller
    participant "TraceReader" as Reader
    
    User->>View: Click on memory region
    View->>View: point_to_address()
    View->>View: Store selection
    
    User->>View: Press 'G'
    View->>Controller: navigate(address)
    Controller->>Reader: get_memory(address, size)
    Reader-->>Controller: Memory data
    Controller->>View: refresh()
    
    User->>View: Scroll over highlighted read/write
    View->>Reader: seek_to_prev/next(address, type)
    Reader-->>Controller: Position changed
    Controller->>View: refresh_memory()
```

Sources: [plugins/tenet/ui/hex_view.py:598-671](), [plugins/tenet/hex.py:112-127]()

### Context Menu

Right-clicking in the Memory View opens a context menu with these options:

1. **Copy**: Copy selected memory bytes in hex format
2. **Follow in dump**: Navigate to the selected address in the disassembler
3. **Break on...**: Set memory breakpoint on the selected region
   - Read: Break on memory reads
   - Write: Break on memory writes
   - Access: Break on any memory access
4. **Go to first/previous/next/final...**: Navigate to memory access events
5. **Clear mem breakpoints**: Remove all memory breakpoints

Sources: [plugins/tenet/ui/hex_view.py:56-115](), [plugins/tenet/ui/hex_view.py:367-466]()

## Memory Breakpoints

Memory breakpoints allow tracking specific regions of memory during trace analysis. A memory breakpoint can be:

```mermaid
graph TD
    subgraph "Memory Breakpoint Types"
        ReadBP["READ Breakpoint"]
        WriteBP["WRITE Breakpoint"]
        AccessBP["ACCESS Breakpoint"]
    end
    
    subgraph "Setting Methods"
        DoubleClick["Double-Click"]
        ContextMenu["Context Menu"]
    end
    
    subgraph "Navigation Options"
        First["First Access"]
        Prev["Previous Access"]
        Next["Next Access"]
        Final["Final Access"]
    end
    
    DoubleClick --> |"Creates"| AccessBP
    ContextMenu --> |"Creates"| ReadBP
    ContextMenu --> |"Creates"| WriteBP
    ContextMenu --> |"Creates"| AccessBP
    
    ReadBP --> First
    ReadBP --> Prev
    ReadBP --> Next
    ReadBP --> Final
    WriteBP --> First
    WriteBP --> Prev
    WriteBP --> Next
    WriteBP --> Final
    AccessBP --> First
    AccessBP --> Prev
    AccessBP --> Next
    AccessBP --> Final
```

Sources: [plugins/tenet/ui/hex_view.py:472-495](), [plugins/tenet/hex.py:160-168]()

Memory breakpoints can be set by:
1. **Double-clicking** on a memory region (sets ACCESS breakpoint)
2. **Right-clicking** and selecting a breakpoint type from the context menu

Once a memory breakpoint is set, users can:
1. **Navigate** between occurrences of memory access events
2. **Scroll** the mouse wheel while hovering over a breakpoint to navigate between accesses
3. **Right-click** and choose navigation options from the context menu

## Integration with Other Components

The Memory View integrates with several other Tenet components:

1. **TraceReader**: Provides memory data from execution trace
   - `reader.get_memory()`: Fetches memory contents
   - `reader.seek_to_*()`: Navigates to memory access points

2. **BreakpointController**: Manages memory breakpoints
   - `pctx.breakpoints.add_breakpoint()`: Sets memory breakpoints
   - `pctx.breakpoints.clear_memory_breakpoints()`: Clears all memory breakpoints

3. **Theming System**: Provides styling for the Memory View
   - Colors for background, text, selection, and highlights come from `PluginPalette`

4. **Stack View**: The Memory View architecture is also used by the Stack View. For more information about stack visualization, see [Stack View](#3.4).

Sources: [plugins/tenet/hex.py:87-104](), [plugins/tenet/hex.py:169-186]()

## Summary

The Memory View provides a comprehensive interface for examining memory contents during trace analysis. Its key features include:

1. **Hex Dump Display**: Visualize memory in various formats (byte, dword, qword)
2. **Memory Access Tracking**: Highlights memory reads and writes
3. **Memory Breakpoints**: Set and navigate memory access points
4. **Pointer Detection**: Automatically identify and format memory pointers
5. **Integration**: Works with TraceReader and BreakpointController for seamless analysis

The MVC architecture ensures clean separation of concerns, with the controller managing communication between the model, view, and other components of the Tenet system.

---

# Page: Stack View

# Stack View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/tenet/hex.py](plugins/tenet/hex.py)
- [plugins/tenet/stack.py](plugins/tenet/stack.py)

</details>



## Purpose and Overview

The Stack View component in Tenet provides a specialized view of the execution stack during program analysis. It allows reverse engineers to visualize the stack contents at any point in a trace, helping to understand function calls, local variables, and parameter passing. Unlike a standard memory hex dump, the Stack View is tailored specifically for stack visualization with appropriate formatting and navigation features.

For information about the general memory visualization system, see [Memory View](#3.3).

Sources: [plugins/tenet/stack.py:7-18]()

## Architecture

The Stack View extends Tenet's hex dump visualization system to provide stack-specific functionality. It uses a Model-View-Controller (MVC) architecture:

```mermaid
graph TD
    subgraph "Stack View System"
        SC["StackController"]
        HV["HexView"]
        HM["HexModel"]
    end

    subgraph "Base Classes"
        HC["HexController"]
    end

    subgraph "Related Components"
        TC["TenetContext"]
        TR["TraceReader"]
        MC["MemoryController"]
    end

    SC -->|"inherits from"| HC
    SC -->|"configures"| HM
    SC -->|"uses"| HV
    SC -->|"references"| TC
    SC -->|"uses"| TR
    SC -->|"interacts with"| MC

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [plugins/tenet/stack.py:20-26](), [plugins/tenet/hex.py:18-32]()

## Stack Visualization Configuration

The Stack View is configured specifically to display stack data in a way that makes sense for stack analysis:

1. **Display Format**: Shows data as pointers (DWORDs for 32-bit or QWORDs for 64-bit) rather than individual bytes
2. **Layout**: One pointer per line for clearer stack frame visualization
3. **Visual Cues**: Unallocated stack space (above the current stack pointer) is visually faded

```mermaid
graph TD
    subgraph "Stack View Configuration"
        SC["StackController"]
        A1["attach_reader()"]
        A2["Configure num_bytes_per_line"]
        A3["Set hex_format to DWORD/QWORD"]
        A4["Set aux_format to STACK"]
        A5["Fade unallocated stack space"]
    end

    SC -->|"contains"| A1
    A1 -->|"performs"| A2
    A1 -->|"performs"| A3
    A1 -->|"performs"| A4
    SC -->|"performs in _idx_changed()"| A5

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [plugins/tenet/stack.py:29-36](), [plugins/tenet/stack.py:71-77]()

## Stack Navigation and Layout

The Stack View provides specific navigation behavior tailored for stack analysis:

1. **Stack Pinning**: The view automatically pins to the stack pointer location by default
2. **Buffer Zone**: Shows a few lines (3) of unallocated stack space to provide context about stack operations
3. **Selection Override**: When the user makes a selection, the automatic stack pinning is temporarily disabled to preserve the user's view

When the trace position changes, the Stack View updates to show the relevant stack region, always keeping the stack pointer in view with some context above it.

```mermaid
sequenceDiagram
    participant TR as "TraceReader"
    participant SC as "StackController"
    participant HM as "HexModel"
    participant HV as "HexView"
    
    TR->>SC: "_idx_changed(idx)"
    SC->>SC: "set_fade_threshold(reader.sp)"
    
    alt User has selection or view is ignoring navigation
        SC->>SC: "refresh_memory()"
        SC->>HV: "refresh()"
    else Normal navigation
        SC->>SC: "navigate(reader.sp - buffer)"
        SC->>HM: "update address"
        SC->>SC: "refresh_memory()"
    end
    
    SC->>TR: "get_memory(address, size)"
    TR-->>SC: "Memory data"
    SC->>HM: "Update model data"
    SC->>HV: "refresh()"
```

Sources: [plugins/tenet/stack.py:71-105]()

## Interaction Features

The Stack View provides specialized interaction features for stack analysis:

### Follow Pointers in Stack

One of the most useful features of the Stack View is the ability to follow pointers directly from the stack to see what they reference in memory:

```mermaid
graph LR
    subgraph "User Action"
        UA["User selects stack address"]
    end
    
    subgraph "Stack View"
        FD["follow_in_dump()"]
        SA["Align address"]
        GD["Extract pointer data"]
        VP["Validate pointer"]
        UP["Unpack pointer"]
    end
    
    subgraph "Memory View"
        MC["MemoryController"]
        NV["Navigate to target"]
    end
    
    UA -->|"triggers"| FD
    FD -->|"performs"| SA
    FD -->|"performs"| GD
    FD -->|"performs"| VP
    FD -->|"performs"| UP
    FD -->|"calls"| MC
    MC -->|"performs"| NV

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

When following a pointer, the function:
1. Aligns the address to pointer size boundary
2. Extracts the data at that location from the model
3. Validates that all bytes are known (no unresolved memory)
4. Unpacks the data as a pointer
5. Navigates the Memory View to that address

Sources: [plugins/tenet/stack.py:38-69]()

## Implementation Details

### Stack Controller

The `StackController` class extends the `HexController` to provide stack-specific functionality:

- **Pointer Size Adaptation**: Automatically adjusts to the architecture's pointer size (32-bit or 64-bit)
- **Stack Address Validation**: Ensures addresses are properly aligned when following pointers
- **Smart Navigation**: Balances between showing the current stack frame and preserving user selections

The controller communicates with the `TraceReader` to fetch stack memory and with the `MemoryController` to drive navigation between views.

Sources: [plugins/tenet/stack.py:20-25](), [plugins/tenet/stack.py:38-69]()

### Stack Fade Threshold

The Stack View uses the fade threshold feature inherited from the `HexModel` to visually distinguish between allocated and unallocated stack space:

```
High Memory
   |          ← Faded Region (unallocated)
   |
   | SP       ← Stack Pointer (fade threshold)
   |
   |          ← Normal Display (allocated stack)
   V
Low Memory
```

This visual cue helps analysts quickly identify the current stack boundary and understand stack frame changes.

Sources: [plugins/tenet/stack.py:71-77](), [plugins/tenet/hex.py:187-194]()

### Memory Access 

The Stack View, like other memory views in Tenet, accesses memory data through the `TraceReader`. When the view needs to refresh, it requests memory starting at the current view address through to the end of the visible area.

The memory data includes:
- Raw byte values (in `.data`)
- Validity mask (in `.mask`) indicating which bytes are known/unknown
- Delta information showing what bytes have changed since the previous trace position

Sources: [plugins/tenet/hex.py:169-186]()

## Integration with Tenet

The Stack View integrates with the rest of Tenet primarily through the plugin context (`pctx`). Through this context, it interacts with:

1. **Trace Reader**: To access memory and register state at the current trace position
2. **Memory Controller**: To navigate the memory view when following pointers
3. **Breakpoint Controller**: To respond to breakpoint changes that might affect the stack display

The Stack View is particularly useful in conjunction with the Register View (showing register values) and the Trace View (for navigating the execution trace).

Sources: [plugins/tenet/stack.py:25-26](), [plugins/tenet/stack.py:69]()

---

# Page: Theming System

# Theming System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/tenet/ui/palette.py](plugins/tenet/ui/palette.py)
- [plugins/tenet/ui/resources/themes/horizon.json](plugins/tenet/ui/resources/themes/horizon.json)
- [plugins/tenet/ui/resources/themes/synth.json](plugins/tenet/ui/resources/themes/synth.json)

</details>



The Tenet Theming System provides a flexible mechanism for customizing the visual appearance of the plugin. This document explains the theme architecture, how themes are structured, where they are stored, and how the system selects and applies themes to provide a consistent user interface experience throughout the plugin.

For information about creating custom themes, see [Creating Custom Themes](#6.2).

## 1. Theme System Architecture

The theming system is built around the `PluginPalette` class, which manages theme loading, detection, and application. The system supports both built-in themes and user-defined themes.

```mermaid
graph TD
    subgraph "Theme Management"
        PP["PluginPalette"]
        TF["Theme Files (.json)"]
        TD["Theme Detection"]
        TA["Theme Application"]
        TN["Theme Notification"]
    end
    
    subgraph "Storage Locations"
        PD["Plugin Theme Directory"]
        UD["User Theme Directory"]
        AT[".active_theme file"]
    end
    
    subgraph "UI Components"
        TV["TraceView"]
        RV["RegisterView"]
        HV["HexView"]
        OC["Other Components"]
    end
    
    TF --> |"loaded by"| PP
    PD --> |"contains"| TF
    UD --> |"contains"| TF
    UD --> |"contains"| AT
    AT --> |"records preference"| PP
    
    PP --> |"detects theme hints"| TD
    TD --> |"informs"| PP
    
    PP --> |"applies colors to"| TA
    TA --> |"styles"| TV
    TA --> |"styles"| RV
    TA --> |"styles"| HV
    TA --> |"styles"| OC
    
    PP --> |"notifies of changes"| TN
    TN --> |"updates"| TV
    TN --> |"updates"| RV
    TN --> |"updates"| HV
    TN --> |"updates"| OC
```

Sources: [plugins/tenet/ui/palette.py:19-29](), [plugins/tenet/ui/palette.py:56-72]()

## 2. Theme File Structure

Themes are defined in JSON files with a specific structure. Each theme file contains two main sections:

1. **Colors**: Raw color definitions as RGB triplets
2. **Fields**: Semantic mappings of UI elements to colors

```mermaid
classDiagram
    class "ThemeFile" {
        name: String
        colors: Object
        fields: Object
    }
    
    class "Colors" {
        black: [0,0,0]
        white: [255,255,255]
        light_red: [170,57,57]
        blue: [30,136,229]
        ...
    }
    
    class "Fields" {
        navigation_selection_bg: "light_red"
        navigation_selection_fg: "white"
        reg_bg: "darkest_gray"
        trace_bedrock: "darkest_gray"
        breakpoint: "light_red"
        ...
    }
    
    "ThemeFile" --> "Colors"
    "ThemeFile" --> "Fields"
```

### Example Theme File Structure

Here's a simplified structure of a theme file:

```
{
    "name": "Theme Name",
    
    "colors": {
        "color_name1": [R, G, B],
        "color_name2": [R, G, B],
        ...
    },
    
    "fields": {
        "ui_element1": "color_name1",
        "ui_element2": "color_name2",
        ...
    }
}
```

### Field Categories

Tenet uses the following field categories for different UI elements:

| Category Prefix | Description | Example Fields |
|-----------------|-------------|----------------|
| `navigation_*` | Navigation selection colors | `navigation_selection_bg`, `navigation_selection_fg` |
| `standard_*` | Standard selection colors | `standard_selection_bg`, `standard_selection_fg` |
| `reg_*` | Register view colors | `reg_bg`, `reg_name_fg`, `reg_value_fg` |
| `hex_*` | Hex view colors | `hex_text_fg`, `hex_address_bg`, `hex_data_bg` |
| `trace_*` | Trace view colors | `trace_bedrock`, `trace_unmapped`, `trace_instruction` |
| `arrow_*` | Navigation arrow colors | `arrow_prev`, `arrow_next`, `arrow_idle` |

Sources: [plugins/tenet/ui/resources/themes/synth.json:4-35](), [plugins/tenet/ui/resources/themes/synth.json:37-90]()

## 3. Theme Storage and Directories

Tenet stores themes in two locations:

```mermaid
flowchart TD
    subgraph "Theme Locations"
        PD["Plugin Theme Directory"]
        UD["User Theme Directory"]
    end
    
    subgraph "Default Themes"
        DT1["synth.json (dark)"]
        DT2["horizon.json (light)"]
    end
    
    subgraph "User Content"
        CT["Custom Themes (.json)"]
        AT[".active_theme"]
    end
    
    PD --> |"contains"| DT1
    PD --> |"contains"| DT2
    
    UD --> |"contains copies of"| DT1
    UD --> |"contains copies of"| DT2
    UD --> |"may contain"| CT
    UD --> |"may contain"| AT
    
    AT --> |"points to"| CT
    AT --> |"or points to"| DT1
    AT --> |"or points to"| DT2
```

1. **Plugin Theme Directory**: Contains built-in themes shipped with Tenet
   - Location: `plugins/tenet/ui/resources/themes/`
   - Contains default themes like `synth.json` (dark) and `horizon.json` (light)

2. **User Theme Directory**: Where users can store and modify custom themes
   - Location: `<disassembler_user_directory>/tenet_themes/`
   - On first run, default themes are copied here for user customization
   - Contains a `.active_theme` file that stores the path to the user's preferred theme

The system will automatically create the user theme directory if it doesn't exist and populate it with copies of the default themes.

Sources: [plugins/tenet/ui/palette.py:56-72](), [plugins/tenet/ui/palette.py:235-267]()

## 4. Theme Loading and Selection Process

Tenet uses a sophisticated process to determine which theme to load:

```mermaid
flowchart TD
    Start["Theme Warmup"] --> Preferred{"User Preferred\nTheme Available?"}
    Preferred -->|"Yes"| LoadPreferred["Load Preferred Theme"]
    Preferred -->|"No"| Hints["Detect Theme Hints"]
    
    Hints --> QT["Qt Widget Theme\n(light/dark)"]
    Hints --> Disasm["Disassembler Theme\n(light/dark)"]
    
    QT --> Match{"Do Hints Match?"}
    Disasm --> Match
    
    Match -->|"Yes"| LoadMatched["Load Matching Theme\n(synth.json or horizon.json)"]
    Match -->|"No"| LoadDefault["Load Default Theme\n(synth.json)"]
    
    LoadPreferred --> End["Apply Theme"]
    LoadMatched --> End
    LoadDefault --> End
    
    End --> Notify["Notify Components\nof Theme Change"]
```

The theme selection process follows these steps:

1. **Check for preferred theme**:
   - Look for a `.active_theme` file in the user theme directory
   - If found, attempt to load the specified theme

2. **Theme hint detection** (if no preferred theme):
   - Detect Qt UI theme (light/dark) by examining Qt widget colors
   - Detect disassembler theme (light/dark) by examining disassembly background
   - If both hints match, load the appropriate built-in theme:
     - Dark: `synth.json`
     - Light: `horizon.json`
   - If hints don't match, default to `synth.json` (dark theme)

3. **Theme application**:
   - Parse the theme JSON file
   - Validate that all required fields are present
   - Apply colors to the plugin's palette
   - Notify subscribed components of the theme change

Sources: [plugins/tenet/ui/palette.py:94-120](), [plugins/tenet/ui/palette.py:326-363](), [plugins/tenet/ui/palette.py:482-561]()

## 5. Interactive Theme Changing

Users can change the theme through the plugin's UI. The process is handled by the `interactive_change_theme()` method in the `PluginPalette` class:

```mermaid
sequenceDiagram
    participant User
    participant Dialog as "File Dialog"
    participant Palette as "PluginPalette"
    participant Themes as "Theme Files"
    participant UI as "UI Components"
    
    User->>Palette: Request theme change
    Palette->>Dialog: Open file dialog
    Dialog->>User: Display theme options
    User->>Dialog: Select theme file
    Dialog->>Palette: Return selected file
    
    Palette->>Palette: Validate file location
    Note over Palette: Must be in user theme directory
    
    Palette->>Themes: Read theme file
    Themes->>Palette: Return theme data
    
    Palette->>Palette: Validate theme data
    Palette->>Palette: Apply theme
    
    Palette->>Themes: Save as .active_theme
    Palette->>UI: Notify theme changed
    UI->>UI: Update appearance
```

The system also includes:
- Validation to ensure theme files are selected from the user theme directory
- Error handling for invalid theme files
- Recording of the selected theme as the user's preference

Sources: [plugins/tenet/ui/palette.py:121-194](), [plugins/tenet/ui/palette.py:365-419]()

## 6. Theme Validation and Application

When loading a theme, Tenet performs several validation steps:

1. **Theme structure validation**:
   - Checks that the theme has a `fields` section
   - Ensures all required fields are present

2. **Theme application**:
   - Reads color definitions from the theme
   - Applies colors to the palette attributes
   - Handles color variants (dark/light) based on theme hints

The system maintains a list of required fields extracted from a known-good theme, ensuring that any user themes contain all necessary color definitions.

Sources: [plugins/tenet/ui/palette.py:268-284](), [plugins/tenet/ui/palette.py:365-419](), [plugins/tenet/ui/palette.py:435-476]()

## 7. Theme Change Notification System

The theming system includes a notification mechanism to update UI components when the theme changes:

```mermaid
flowchart TD
    PP["PluginPalette"] --> |"registers callback"| TV["TraceView"]
    PP --> |"registers callback"| RV["RegisterView"] 
    PP --> |"registers callback"| HV["HexView"]
    PP --> |"registers callback"| OC["Other Components"]
    
    Theme["Theme Change"] --> PP
    
    PP --> |"notifies"| Callbacks["Theme Changed Callbacks"]
    
    Callbacks --> TV
    Callbacks --> RV
    Callbacks --> HV
    Callbacks --> OC
    
    TV --> |"updates colors"| TVE["TraceView Elements"]
    RV --> |"updates colors"| RVE["RegisterView Elements"]
    HV --> |"updates colors"| HVE["HexView Elements"]
    OC --> |"updates colors"| OCE["Other UI Elements"]
```

Components can subscribe to theme change events by registering a callback:

```python
# Component registering for theme changes
palette.theme_changed(self.on_theme_changed)

# Component updating when theme changes
def on_theme_changed(self):
    self.update_colors()
    self.refresh()
```

This notification system ensures that all UI components maintain a consistent appearance when the theme changes.

Sources: [plugins/tenet/ui/palette.py:77-89]()

## 8. Dynamic Color Generation

The theming system includes utilities for dynamically generating colored UI elements, such as icons. For example, the `gen_arrow_icon()` method creates colored arrow icons for navigation:

```mermaid
flowchart LR
    IP["Icon Path"] --> |"loads"| QP["QPixmap"]
    
    QP --> |"optional rotation"| TR["Transformed Pixmap"]
    TR --> PM["Painter Mask"]
    
    PM --> |"applies color"| CP["Colored Pixmap"]
    
    CP --> |"converts to"| BA["QByteArray"]
    BA --> |"returns as"| PD["PNG Data"]
```

This allows the system to create themed UI elements on the fly rather than requiring pre-colored assets.

Sources: [plugins/tenet/ui/palette.py:196-229]()

## Summary

The Tenet Theming System provides a flexible, user-customizable approach to styling the plugin's UI. With built-in themes, automatic theme detection, and support for user-defined themes, it ensures that the plugin maintains a consistent and visually appealing interface that adapts to the user's preferences and environment.

The system's modular design allows for easy extension with new themes and ensures that all UI components reflect theme changes consistently. By separating color definitions (RGB values) from their semantic application (UI elements), themes can be created and modified without requiring changes to the plugin code.

---

# Page: Controllers

# Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/tenet/breakpoints.py](plugins/tenet/breakpoints.py)
- [plugins/tenet/context.py](plugins/tenet/context.py)
- [plugins/tenet/hex.py](plugins/tenet/hex.py)
- [plugins/tenet/registers.py](plugins/tenet/registers.py)

</details>



The Controllers module in Tenet implements the controller portion of the Model-View-Controller (MVC) architecture. Controllers serve as intermediaries between data models and UI views, managing application state, handling user interactions, and coordinating data flow between subsystems. This page documents the controller architecture, primary controller types, and their interactions within the Tenet trace analysis system.

For information about the central context object that manages these controllers, see [Plugin Context](#4.1).

## Controller Architecture Overview

Tenet implements a classic MVC pattern across its subsystems. Each major feature of the plugin has a dedicated controller that follows a consistent design pattern:

```mermaid
classDiagram
    class "BaseController" {
        +pctx: TenetContext
        +model: DataModel
        +view: View
        +dockable: DockableWindow
        +show()
        +hide()
        +attach_reader(reader)
        +detach_reader()
    }
    
    "BaseController" <|-- "BreakpointController"
    "BaseController" <|-- "RegisterController"
    "BaseController" <|-- "HexController"
    "HexController" <|-- "MemoryController"
    "HexController" <|-- "StackController"
    
    "TenetContext" --> "BreakpointController" : creates
    "TenetContext" --> "RegisterController" : creates
    "TenetContext" --> "MemoryController" : creates
    "TenetContext" --> "StackController" : creates
```

Sources: [plugins/tenet/context.py:47-67](), [plugins/tenet/breakpoints.py:27-148](), [plugins/tenet/registers.py:18-278](), [plugins/tenet/hex.py:18-216]()

### Controller Lifecycle and Pattern

All controllers in Tenet follow a common pattern with these key responsibilities:

1. **State Management**: Maintain the state of their respective subsystem
2. **UI Integration**: Create and manage UI components when needed
3. **Trace Interaction**: Connect to and process trace data
4. **Event Handling**: Process user interactions and system events
5. **Cross-Controller Communication**: Coordinate with other controllers

The typical controller lifecycle includes:

```mermaid
sequenceDiagram
    participant TC as "TenetContext"
    participant C as "Controller"
    participant M as "Model"
    participant V as "View"
    participant TR as "TraceReader"
    
    TC->>+C: initialize()
    C->>+M: initialize()
    M-->>-C: 
    C-->>-TC: 
    
    TC->>+C: load_trace()
    C->>+TR: attach_reader(reader)
    TR->>C: idx_changed(callback)
    TR-->>-C: 
    C-->>-TC: 
    
    TC->>+C: show_ui()
    C->>+V: create_view()
    V-->>-C: 
    C-->>-TC: 
    
    TR->>+C: idx_changed(new_idx)
    C->>+M: update_data()
    M-->>-C: 
    C->>+V: refresh()
    V-->>-C: 
    C-->>-TR: 
    
    TC->>+C: close_trace()
    C->>+TR: detach_reader()
    TR-->>-C: 
    C->>+V: hide()
    V-->>-C: 
    C-->>-TC: 
```

Sources: [plugins/tenet/context.py:136-232](), [plugins/tenet/registers.py:36-103](), [plugins/tenet/hex.py:37-103]()

## Central Context and Controller Creation

The `TenetContext` class serves as the central manager for all controllers. It creates and maintains references to each controller, providing them with access to shared resources and coordinating their interactions.

```mermaid
flowchart TD
    subgraph "TenetContext"
        direction LR
        core["core"]
        reader["reader (TraceReader)"]
        arch["arch (ArchAMD64/ArchX86)"]
    end
    
    subgraph "Controllers"
        direction TB
        bp["breakpoints (BreakpointController)"]
        reg["registers (RegisterController)"]
        mem["memory (MemoryController)"]
        stack["stack (StackController)"]
        trace["trace (TraceDock)"]
    end
    
    TenetContext -- "creates" --> Controllers
    reader -- "attaches to" --> bp
    reader -- "attaches to" --> reg
    reader -- "attaches to" --> mem
    reader -- "attaches to" --> stack
    reader -- "attaches to" --> trace
```

The controller initialization happens during `TenetContext` creation:

```python
# Controllers are initialized in the TenetContext constructor
self.breakpoints = BreakpointController(self)
self.trace = TraceDock(self)  # TODO: port this one to MVC pattern
self.stack = StackController(self)
self.memory = MemoryController(self)
self.registers = RegisterController(self)
```

Sources: [plugins/tenet/context.py:63-67]()

## Core Controller Types

### BreakpointController

The `BreakpointController` manages breakpoints within the trace navigation system. It supports four types of breakpoints:

1. **Execution Breakpoints**: Break on instruction execution at a specific address
2. **Read Breakpoints**: Break on memory reads from a specific address
3. **Write Breakpoints**: Break on memory writes to a specific address
4. **Access Breakpoints**: Break on any memory access (read or write) at a specific address

The controller maintains mappings of addresses to breakpoint objects and handles synchronization between the UI breakpoints and trace navigation.

```python
# Adding various types of breakpoints
def add_execution_breakpoint(self, address):
    self.model.bp_exec[address] = TraceBreakpoint(address, BreakpointType.EXEC)
    self.model._notify_breakpoints_changed()

def add_read_breakpoint(self, address, length=1):
    self.model.bp_read[address] = TraceBreakpoint(address, BreakpointType.READ, length)
    self.model._notify_breakpoints_changed()
```

Sources: [plugins/tenet/breakpoints.py:27-148](), [plugins/tenet/breakpoints.py:149-196]()

### RegisterController

The `RegisterController` manages the register view and related functionality. It tracks register values and changes, handles register-focused navigation, and supports CPU register inspection.

Key features include:
- Displaying current register values at a trace position
- Highlighting changed registers (both from single-stepping and navigation)
- Supporting register-focused navigation and breakpoints
- Providing an IDX shell for trace position commands

```python
# Handle trace position change events
def _idx_changed(self, idx):
    """
    The trace position has been changed.
    """
    self.model.idx = idx
    self.set_registers(
        self.reader.registers, 
        self.reader.trace.get_reg_delta(idx).keys()
    )
```

Sources: [plugins/tenet/registers.py:18-278](), [plugins/tenet/registers.py:280-376]()

### HexController and Derivatives

The `HexController` provides a generic implementation for hex dump views. Both the `MemoryController` and `StackController` extend this base class, specializing it for different memory regions:

1. **MemoryController**: Displays arbitrary memory regions
2. **StackController**: Specifically displays the stack memory region

The hex controller manages:
- Memory data display and formatting
- Memory navigation and seeking
- Copy operations for selected memory
- Memory breakpoints (read/write/access)

```python
# Navigation in memory views
def navigate(self, address):
    """
    Navigate the hex view to a given address.
    """
    if address < 0:
        address = 0

    last_visible_address = address + self.model.data_size
    if last_visible_address > 0xFFFFFFFFFFFFFFFF:
        last_visible_address = 0xFFFFFFFFFFFFFFFF

    self.model.address = address
    self.refresh_memory()
```

Sources: [plugins/tenet/hex.py:18-216](), [plugins/tenet/hex.py:217-305]()

## Controller Communication Patterns

Controllers in Tenet communicate through several mechanisms:

### 1. Direct References

Controllers maintain references to other controllers through the shared `TenetContext` object:

```python
# Example of a controller accessing another controller
def follow_in_dump(self, reg_name):
    """
    Follow a given register value in the memory dump.
    """
    address = self.model.registers[reg_name]
    self.pctx.memory.navigate(address)
```

### 2. Signal/Callback Pattern

Controllers use a signal/callback pattern for event notification:

```mermaid
flowchart LR
    subgraph "Emitter"
        event["Event Occurs"]
        notify["_notify_callback()"]
    end
    
    subgraph "Subscriber"
        register["register_callback()"]
        handler["Handle Event"]
    end
    
    event --> notify
    register -. "Registers" .-> Emitter
    notify --> handler
```

Example from the `BreakpointModel`:

```python
# Signal registration
def breakpoints_changed(self, callback):
    """
    Subscribe a callback for a breakpoint changed event.
    """
    register_callback(self._breakpoints_changed_callbacks, callback)

# Signal emission
def _notify_breakpoints_changed(self):
    """
    Notify listeners of a breakpoint changed event.
    """
    notify_callback(self._breakpoints_changed_callbacks)
```

Sources: [plugins/tenet/breakpoints.py:185-195](), [plugins/tenet/registers.py:365-376]()

### 3. TraceReader as Central Bus

The `TraceReader` serves as a central event bus for trace navigation events:

```python
# Subscribing to trace reader events in a controller
def attach_reader(self, reader):
    """
    Attach a trace reader to this controller.
    """
    self.reader = reader
    
    # attach trace reader signals to this controller / window
    reader.idx_changed(self._idx_changed)
    
    # directly call our event handler with the current idx
    self._idx_changed(reader.idx)
```

Sources: [plugins/tenet/registers.py:87-103](), [plugins/tenet/hex.py:87-103]()

## Integration with UI and Trace System

Controllers serve as the bridge between the trace data system and the UI. This integration follows a consistent pattern across different controllers:

```mermaid
flowchart TD
    subgraph "Disassembler Integration"
        direction LR
        dctx["DisassemblerContextAPI"]
        ui_hooks["UI Hooks"]
    end
    
    subgraph "Trace System"
        direction LR
        reader["TraceReader"]
        analysis["TraceAnalysis"]
    end
    
    subgraph "Controller Layer"
        direction TB
        bp_ctrl["BreakpointController"]
        reg_ctrl["RegisterController"]
        mem_ctrl["MemoryController"]
        stack_ctrl["StackController"]
    end
    
    subgraph "UI Layer"
        direction TB
        reg_view["RegisterView"]
        mem_view["HexView (Memory)"]
        stack_view["HexView (Stack)"]
        trace_view["TraceView"]
    end
    
    reader -- "events" --> Controller Layer
    Controller Layer -- "updates" --> UI Layer
    UI Layer -- "events" --> Controller Layer
    Controller Layer -- "queries" --> reader
    Disassembler Integration -- "events" --> Controller Layer
    Controller Layer -- "commands" --> Disassembler Integration
```

### Controller UI Lifecycle

Controllers follow a consistent pattern for managing UI components:

1. **Lazy Initialization**: UI components are only created when needed
2. **Show/Hide Management**: Controllers handle showing and positioning UI windows
3. **UI Cleanup**: Controllers properly clean up UI resources when detached

```python
def show(self, target=None, position=0):
    """
    Make the window attached to this controller visible.
    """
    # if there is no Qt (eg, our UI framework...) then there is no UI
    if not QT_AVAILABLE:
        return

    # the UI has already been created, and is also visible. nothing to do
    if (self.dockable and self.dockable.visible):
        return

    # Create view and dockable window if needed
    self.view = RegisterView(self, self.model)
    new_dockable = DockableWindow("CPU Registers", self.view)
    
    # Position window appropriately
    if self.dockable:
        new_dockable.copy_dock_position(self.dockable)
    elif (target or position):
        new_dockable.set_dock_position(target, position)

    # make the dockable/widget visible
    self.dockable = new_dockable
    self.dockable.show()
```

Sources: [plugins/tenet/registers.py:36-71](), [plugins/tenet/hex.py:37-71]()

## Controller Interaction Table

This table summarizes the primary interactions between controllers:

| Controller | Interacts With | Interaction Type | Purpose |
|------------|----------------|------------------|---------|
| TenetContext | All Controllers | Creation, Management | Creates and coordinates all controllers |
| BreakpointController | TraceReader | Navigation | Navigates trace based on breakpoints |
| RegisterController | MemoryController | Navigation | "Follow in dump" feature - follow register value in memory |
| RegisterController | BreakpointController | Event Subscription | Updates when breakpoints change |
| MemoryController | BreakpointController | Event Subscription | Updates display when memory breakpoints change |
| StackController | BreakpointController | Event Subscription | Updates display when stack breakpoints change |

Sources: [plugins/tenet/context.py:136-232](), [plugins/tenet/registers.py:146-152](), [plugins/tenet/breakpoints.py:27-148]()

## Summary

Controllers in Tenet implement a clean MVC architecture that separates concerns between data management, business logic, and UI presentation. By following consistent patterns for lifecycle management, UI integration, and inter-component communication, the system achieves good separation of concerns while ensuring coordinated behavior across subsystems.

The controller architecture enables flexible navigation through execution traces using various reference points (code addresses, memory addresses, register values) while maintaining consistent state across all views.

Sources: [plugins/tenet/context.py:43-67](), [plugins/tenet/breakpoints.py:27-148](), [plugins/tenet/registers.py:18-278](), [plugins/tenet/hex.py:18-216]()

---

# Page: Plugin Context

# Plugin Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/tenet/context.py](plugins/tenet/context.py)
- [plugins/tenet/core.py](plugins/tenet/core.py)

</details>



The Plugin Context is a central component of Tenet's architecture that manages the plugin state and subsystems on a per-database basis. While the TenetCore class (covered in [Core Architecture](#1.2)) manages plugin-wide functionality, the TenetContext class encapsulates database-specific components, UI elements, and trace data. This separation enables Tenet to properly support disassemblers that can have multiple databases open simultaneously.

## Overview

The Plugin Context serves as a database-specific runtime container for Tenet. It creates, orchestrates, and manages all of the plugin's subsystems that are tied to a specific database session, including controllers, UI elements, and trace reading capabilities.

```mermaid
graph TD
    subgraph "Plugin Core"
        TC["TenetCore"]
        CTX_DICT["contexts{} dictionary"]
    end
    
    subgraph "Per-Database Context"
        PCTX["TenetContext"]
        TR["TraceReader"]
        ARCH["Architecture (ArchX86/ArchAMD64)"]
        
        subgraph "Controllers"
            BP["BreakpointController"]
            REG["RegisterController"]
            MEM["MemoryController"]
            STACK["StackController"]
        end
        
        subgraph "UI Components"
            TRACE_UI["TraceDock"]
            REG_UI["Register View"]
            MEM_UI["Memory View"]
            STACK_UI["Stack View"]
        end
    end
    
    TC --- CTX_DICT
    CTX_DICT --"db_id: context"--> PCTX
    
    PCTX --- TR
    PCTX --- ARCH
    PCTX --- BP
    PCTX --- REG
    PCTX --- MEM
    PCTX --- STACK
    PCTX --- TRACE_UI
    
    BP --- TRACE_UI
    REG --- REG_UI
    MEM --- MEM_UI
    STACK --- STACK_UI
```

Sources: [plugins/tenet/context.py:43-67](), [plugins/tenet/core.py:49-50]()

## Class Structure and Initialization

The `TenetContext` class is initialized with references to the core plugin object and a database object. During initialization, it:

1. Creates a disassembler API interface for the given database
2. Selects an appropriate trace architecture based on the binary
3. Initializes controllers for breakpoints, registers, memory, and stack views
4. Sets up the trace interface UI

```mermaid
classDiagram
    class TenetContext {
        -core: TenetCore
        -db: Database
        -arch: Architecture
        -reader: TraceReader
        -breakpoints: BreakpointController
        -trace: TraceDock
        -stack: StackController
        -memory: MemoryController
        -registers: RegisterController
        -_last_directory: String
        -_started: Boolean
        +__init__(core, db)
        +start()
        +terminate()
        +trace_loaded(): Boolean
        +load_trace(filepath)
        +close_trace()
        +show_ui()
        +interactive_load_trace(reloading)
        +interactive_next_execution()
        +interactive_prev_execution()
        +interactive_first_execution()
        +interactive_final_execution()
    }
```

Sources: [plugins/tenet/context.py:43-78]()

## Lifecycle Management

The TenetContext has a defined lifecycle that begins with instantiation and ends with termination:

```mermaid
sequenceDiagram
    participant Core as TenetCore
    participant Context as TenetContext
    participant Reader as TraceReader
    participant UI as UI Components
    
    Core->>Context: create(core, db)
    Context->>Context: Initialize controllers
    
    Note over Context: User loads trace
    Context->>Context: start()
    Context->>Reader: create TraceReader
    Reader-->>Context: reader instance
    Context->>Core: hook()
    Context->>UI: attach_reader(reader)
    
    Note over Context: User closes trace/database
    Context->>Context: close_trace()
    Context->>Core: unhook()
    Context->>UI: detach_reader(), hide()
    Core->>Context: terminate()
```

Sources: [plugins/tenet/context.py:112-131](), [plugins/tenet/context.py:143-231](), [plugins/tenet/core.py:66-84]()

## Core Responsibilities

### 1. State Management

The TenetContext manages:
- The current trace reader instance
- Architecture information for the binary
- UI state and component organization
- Last file dialog location

### 2. Trace Loading and Management

The context handles all aspects of loading, managing, and closing traces:

```mermaid
flowchart TD
    subgraph "Trace Loading Process"
        START["User selects 'Load Trace'"]
        FILE_DLG["_select_trace_file()"]
        LOAD["load_trace(filepath)"]
        CREATE_READER["Create TraceReader"]
        HOOK["Hook disassembler"]
        ATTACH["Attach reader to controllers"]
        END["Show UI"]
    end
    
    START --> FILE_DLG
    FILE_DLG --> LOAD
    LOAD --> CREATE_READER
    CREATE_READER --> HOOK
    HOOK --> ATTACH
    ATTACH --> END
```

The trace loading process includes:
- Selecting a trace file through a file dialog
- Creating a TraceReader to parse and access the trace
- Detecting ASLR slides through trace analysis
- Connecting the trace reader to UI controllers
- Setting up event handlers for trace navigation

Sources: [plugins/tenet/context.py:143-193](), [plugins/tenet/context.py:268-307]()

### 3. UI Integration and Coordination

The context is responsible for integrating Tenet's UI components with the disassembler:

```mermaid
graph TD
    subgraph "UI Components"
        TRACE["TraceDock"]
        REG["RegisterView"]
        MEM["Memory View"]
        STACK["Stack View"]
    end
    
    subgraph "Disassembler"
        DASM["IDA Pro/Other Disassembler"]
        RIGHT_TB["Right Toolbar Area"]
        OUTPUT["Output Window"]
    end
    
    PCTX["TenetContext"] --> TRACE
    PCTX --> REG
    PCTX --> MEM
    PCTX --> STACK
    
    TRACE --> RIGHT_TB
    REG --> DASM
    MEM --> OUTPUT
    STACK --> MEM
```

The `show_ui()` method positions and displays the UI components within the disassembler interface, arranging them in a logical layout that makes the information easily accessible.

Sources: [plugins/tenet/context.py:233-262]()

### 4. Navigation Control

The context provides methods for navigating through the execution trace:

| Method | Purpose |
|--------|---------|
| `interactive_next_execution()` | Navigate to the next execution of the current address |
| `interactive_prev_execution()` | Navigate to the previous execution of the current address |
| `interactive_first_execution()` | Navigate to the first execution of the current address |
| `interactive_final_execution()` | Navigate to the last execution of the current address |

When the trace position changes, the `_idx_changed()` method synchronizes the disassembler view with the execution point, ensuring that the UI properly reflects the current execution state.

Sources: [plugins/tenet/context.py:308-354](), [plugins/tenet/context.py:356-391]()

## Component Interactions

The TenetContext manages interactions between various components:

```mermaid
graph TD
    subgraph "TenetContext"
        READER["TraceReader"]
        BP["BreakpointController"]
        REG["RegisterController"]
        MEM["MemoryController"]
        STACK["StackController"]
        TRACE["TraceDock"]
    end
    
    READER --"idx_changed"--> PCTX["TenetContext"]
    PCTX --"seek_to_next/prev"--> READER
    
    PCTX --"attach_reader"--> BP
    PCTX --"attach_reader"--> REG
    PCTX --"attach_reader"--> MEM
    PCTX --"attach_reader"--> STACK
    PCTX --"attach_reader"--> TRACE
    
    BP --"update"--> REG
    BP --"update"--> MEM
    BP --"update"--> TRACE
```

Key relationships include:
- The TraceReader signals position changes in the trace to the context
- The context relays navigation commands to the TraceReader
- The context connects the TraceReader to all controllers
- Controllers communicate with each other through the context

Sources: [plugins/tenet/context.py:143-193](), [plugins/tenet/context.py:308-354]()

## Palette Integration

The TenetContext provides access to the plugin's color palette through a property, ensuring consistent visual presentation across all UI components:

```python
@property
def palette(self):
    return self.core.palette
```

This property is used by controllers and UI components to apply the current theme to their visual elements.

Sources: [plugins/tenet/context.py:104-106]()

## Relationship with TenetCore

The TenetContext is created and managed by the TenetCore. The core maintains a dictionary of contexts, with each entry corresponding to a specific database session:

```mermaid
graph TD
    subgraph "TenetCore"
        CORE["TenetCore instance"]
        CTX_DICT["contexts dictionary"]
    end
    
    subgraph "Database Sessions"
        DB1["Database 1"]
        DB2["Database 2"]
        DBN["Database N"]
    end
    
    subgraph "TenetContext Instances"
        CTX1["TenetContext for DB1"]
        CTX2["TenetContext for DB2"]
        CTXN["TenetContext for DBN"]
    end
    
    DB1 --> CTX1
    DB2 --> CTX2
    DBN --> CTXN
    
    CTX_DICT --"db1: ctx1"--> CTX1
    CTX_DICT --"db2: ctx2"--> CTX2
    CTX_DICT --"dbN: ctxN"--> CTXN
    
    CORE --> CTX_DICT
```

This architecture ensures that:
- Each database has its own isolated plugin state
- Multiple databases can be open simultaneously
- Resources are properly managed on a per-database basis

Sources: [plugins/tenet/core.py:49-50](), [plugins/tenet/core.py:213-231](), [plugins/tenet/context.py:43-78]()

## Summary

The TenetContext is the central hub of database-specific plugin operations in Tenet. It coordinates between the trace data, controllers, and UI components, ensuring a cohesive user experience while properly isolating each database session. By managing the lifecycle of trace reading, UI components, and disassembler integration, it provides a clean architecture that separates concerns and enables flexible operation across different disassembler platforms.

---

# Page: Breakpoint Controller

# Breakpoint Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/tenet/breakpoints.py](plugins/tenet/breakpoints.py)
- [plugins/tenet/context.py](plugins/tenet/context.py)

</details>



The Breakpoint Controller is a core component of Tenet that manages execution and memory breakpoints within the trace analysis system. It enables users to set breakpoints of various types and navigate through trace data based on those breakpoints.

For information about how trace navigation works, see [Trace Reader](#2.2).

## Architecture

The Breakpoint Controller follows the Model-View-Controller (MVC) pattern:

- `BreakpointController`: Handles the logic for managing breakpoints
- `BreakpointModel`: Stores the breakpoint data
- `BreakpointView`: UI component for displaying breakpoints (partially implemented)

### System Integration

The following diagram shows how the Breakpoint Controller integrates with other Tenet components:

```mermaid
graph TD
    subgraph "Core System"
        TenetContext["TenetContext"]
        TraceReader["TraceReader"]
    end
    
    subgraph "Controllers"
        BPController["BreakpointController"]
        RegController["RegisterController"]
        MemController["MemoryController"]
        StackController["StackController"]
    end
    
    subgraph "Breakpoint System"
        BPModel["BreakpointModel"]
        BPView["BreakpointView"]
    end
    
    TenetContext --> BPController
    TenetContext --> RegController
    TenetContext --> MemController
    TenetContext --> StackController
    
    BPController --> BPModel
    BPController --> BPView
    
    TraceReader <--> BPController
    
    DisassemblerAPI["disassembler[self]"] <--> BPController
```

Sources: [plugins/tenet/context.py:63-67](). [plugins/tenet/breakpoints.py:27-148]()

### Breakpoint Types

The controller manages four types of breakpoints through the `BreakpointType` enum:

```mermaid
classDiagram
    class BreakpointType {
        <<enumeration>>
        EXEC
        READ
        WRITE
        ACCESS
    }
    
    class TraceBreakpoint {
        +address: int
        +access_type: BreakpointType
        +length: int
    }
    
    class BreakpointModel {
        +bp_exec: dict
        +bp_read: dict
        +bp_write: dict
        +bp_access: dict
        +memory_breakpoints: iterable
        +breakpoints_changed(callback)
        +_notify_breakpoints_changed()
        +reset()
    }
    
    TraceBreakpoint --> BreakpointType: uses
    BreakpointModel --> TraceBreakpoint: contains
```

Sources: [plugins/tenet/breakpoints.py:149-195](), [plugins/tenet/types.py]()

## Implementation Details

### Controller Class

The `BreakpointController` class provides the core functionality for managing breakpoints. It is instantiated by the `TenetContext` during initialization:

```python
# In TenetContext.__init__
self.breakpoints = BreakpointController(self)
```

The controller initializes its model and UI components:

```python
def __init__(self, pctx):
    self.pctx = pctx
    self.model = BreakpointModel()

    # UI components
    if QT_AVAILABLE:
        self.view = BreakpointView(self, self.model)
        self.dockable = DockableWindow("Trace Breakpoints", self.view)
```

Sources: [plugins/tenet/context.py:63](), [plugins/tenet/breakpoints.py:32-42]()

### Managing Breakpoints

The controller provides methods for adding and clearing different types of breakpoints:

| Method | Purpose |
|--------|---------|
| `add_breakpoint(address, access_type, length=1)` | Add a breakpoint of any type |
| `add_execution_breakpoint(address)` | Add an execution breakpoint |
| `add_read_breakpoint(address, length=1)` | Add a read breakpoint |
| `add_write_breakpoint(address, length=1)` | Add a write breakpoint |
| `add_access_breakpoint(address, length=1)` | Add an access breakpoint |
| `clear_breakpoints()` | Clear all breakpoints |
| `clear_execution_breakpoints()` | Clear execution breakpoints |
| `clear_memory_breakpoints()` | Clear memory breakpoints |

Sources: [plugins/tenet/breakpoints.py:54-121]()

### Breakpoint Model

The `BreakpointModel` class maintains separate dictionaries for each type of breakpoint:

```python
def reset(self):
    self.bp_exec = {}
    self.bp_read = {}
    self.bp_write = {}
    self.bp_access = {}
```

It also provides a property to access all memory breakpoints:

```python
@property
def memory_breakpoints(self):
    """
    Return an iterable list of all memory breakpoints.
    """
    bps = itertools.chain(
        self.bp_read.values(),
        self.bp_write.values(),
        self.bp_access.values()
    )
    return bps
```

Sources: [plugins/tenet/breakpoints.py:163-179]()

### Disassembler Integration

The controller interfaces with the disassembler through the `disassembler` API:

```python
def _delete_disassembler_breakpoints(self):
    """
    Remove all execution breakpoints from the disassembler UI.
    """
    dctx = disassembler[self.pctx]

    self._ignore_signals = True
    for address in self.model.bp_exec:
        dctx.delete_breakpoint(address)
    self._ignore_signals = False
```

Sources: [plugins/tenet/breakpoints.py:138-147]()

## Trace Navigation with Breakpoints

The Breakpoint Controller plays a crucial role in Tenet's trace navigation. The `TenetContext` uses it to implement interactive navigation commands:

```mermaid
sequenceDiagram
    participant User
    participant TenetContext
    participant TraceReader
    participant BreakpointController
    
    User->>TenetContext: "interactive_next_execution()"
    TenetContext->>TenetContext: "Get current address"
    TenetContext->>TraceReader: "seek_to_next(address, EXEC)"
    TraceReader-->>TenetContext: "Result"
    
    User->>TenetContext: "interactive_prev_execution()"
    TenetContext->>TenetContext: "Get current address"
    TenetContext->>TraceReader: "seek_to_prev(address, EXEC)"
    TraceReader-->>TenetContext: "Result"
    
    User->>TenetContext: "interactive_first_execution()"
    TenetContext->>TenetContext: "Get current address"
    TenetContext->>TraceReader: "seek_to_first(address, EXEC)"
    TraceReader-->>TenetContext: "Result"
    
    User->>TenetContext: "interactive_final_execution()"
    TenetContext->>TenetContext: "Get current address"
    TenetContext->>TraceReader: "seek_to_final(address, EXEC)"
    TraceReader-->>TenetContext: "Result"
```

Sources: [plugins/tenet/context.py:308-354]()

## Event System

The `BreakpointModel` implements a callback system to notify subscribers of breakpoint changes:

```python
def breakpoints_changed(self, callback):
    """
    Subscribe a callback for a breakpoint changed event.
    """
    register_callback(self._breakpoints_changed_callbacks, callback)

def _notify_breakpoints_changed(self):
    """
    Notify listeners of a breakpoint changed event.
    """
    notify_callback(self._breakpoints_changed_callbacks)
```

When breakpoints are added or removed, the model notifies all registered listeners through these callbacks, allowing other components (like the UI views) to update accordingly.

Sources: [plugins/tenet/breakpoints.py:185-195]()

## Current Limitations

The current implementation has some notable limitations:

1. The system artificially limits usage to one execution breakpoint and one memory breakpoint at a time
2. A dedicated breakpoint management UI window was planned but not fully implemented for the initial release

These limitations are documented in the code comments and may be addressed in future versions of the plugin.

Sources: [plugins/tenet/breakpoints.py:17-25]()

## Initialization and Usage

During trace loading, the `TenetContext` resets the Breakpoint Controller:

```python
def load_trace(self, filepath):
    # ...
    self.breakpoints.reset()
    # ...
```

Similarly, during trace closing, the controller is reset:

```python
def close_trace(self):
    # ...
    self.breakpoints.reset()
    # ...
```

Sources: [plugins/tenet/context.py:188](), [plugins/tenet/context.py:228]()

When a breakpoint is added or removed in the disassembler UI, the controller handles these events through its `_ui_breakpoint_changed` method, which adds or removes the corresponding execution breakpoint in the model.

Sources: [plugins/tenet/breakpoints.py:123-137]()

---

# Page: Register Controller

# Register Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/tenet/registers.py](plugins/tenet/registers.py)
- [plugins/tenet/ui/reg_view.py](plugins/tenet/ui/reg_view.py)

</details>



The Register Controller is a core component of Tenet's MVC (Model-View-Controller) architecture responsible for managing CPU register state visualization and interaction throughout trace navigation. It handles register value display, highlighting of changed registers, and register-based trace navigation features.

This page explains the Register Controller's architecture, functionality, and integration with other Tenet components. For information about memory management, see [Memory Controller](#4.4).

## Architecture Overview

The Register Controller follows a Model-View-Controller pattern:

```mermaid
graph TD
    subgraph "Controller"
        RC["RegisterController"]
    end
    
    subgraph "Model"
        RM["RegistersModel"]
    end
    
    subgraph "View"
        RV["RegisterView"]
        RA["RegisterArea"]
        TS["TimestampShell"]
        TL["TimestampLine"]
    end
    
    subgraph "External Components"
        TR["TraceReader"]
        BP["Breakpoint Controller"]
        MC["Memory Controller"]
    end
    
    RC --> RM
    RC --> RV
    RC -.-> TR
    RC -.-> BP
    RC -.-> MC
    
    RV --> RA
    RV --> TS
    TS --> TL
    
    TR -.-> RC
    BP -.-> RC
```

Sources: [plugins/tenet/registers.py:18-278](), [plugins/tenet/ui/reg_view.py:7-34]()

## Controller Components

### RegisterController

The RegisterController is the main logic component that:
- Manages the RegistersModel and UI components
- Handles signal connections with the trace reader
- Processes user interactions
- Coordinates with other controllers

Key methods include:
- `attach_reader()`: Connects to a trace reader to receive register updates
- `set_ip_breakpoint()`: Sets execution breakpoints on instruction pointers
- `follow_in_dump()`: Navigates to register values in the memory view
- `evaluate_expression()`: Processes navigation commands from the timestamp input

The controller also supports special command handling with the `!` prefix:
- Percentage-based seeking (e.g., `!50` for 50% through the trace)
- Special navigation commands (e.g., `!last` to navigate to the last mapped address)

Sources: [plugins/tenet/registers.py:18-277]()

### RegistersModel

The RegistersModel maintains the register data state:

```mermaid
classDiagram
    class RegistersModel {
        idx: int
        registers: dict
        delta_trace: list
        delta_navigation: list
        focused_reg_name: str
        focused_reg_value: str
        +set_registers(registers, delta)
        +reset()
        +registers_changed(callback)
    }
```

Key properties:
- `registers`: Dictionary mapping register names to their values
- `delta_trace`: Registers changed since the previous trace position
- `delta_navigation`: Registers changed since the last navigation event
- `focused_reg_name`/`focused_reg_value`: Currently selected register fields

Sources: [plugins/tenet/registers.py:280-377]()

## UI Components

The Register View consists of several interconnected UI components:

```mermaid
graph TD
    subgraph "RegisterView"
        RV["RegisterView"]
        RA["RegisterArea"]
        TS["TimestampShell"]
        TL["TimestampLine"]
        RF["RegisterField"]
    end
    
    RV --> RA
    RV --> TS
    TS --> TL
    RA --> RF
```

Sources: [plugins/tenet/ui/reg_view.py:7-545]()

### RegisterView

The `RegisterView` is the main UI container that:
- Holds the register display area and timestamp input
- Handles layout of the components
- Delegates refresh events to child components

Sources: [plugins/tenet/ui/reg_view.py:7-34]()

### RegisterArea

The `RegisterArea` is the primary display component that:
- Renders register names and values
- Highlights changed registers
- Handles user interactions (clicks, double-clicks, mouse wheel)
- Provides navigation arrows for register value changes

Key user interactions:
- Left-clicking registers to select them
- Double-clicking the IP register to set execution breakpoints
- Using navigation arrows to find next/previous register changes
- Right-clicking for context menu options

Sources: [plugins/tenet/ui/reg_view.py:84-538]()

### TimestampShell

The `TimestampShell` provides:
- Display of the current trace position (timestamp/index)
- Input field for direct navigation to specific trace positions
- Support for special navigation commands

Sources: [plugins/tenet/ui/reg_view.py:36-62](), [plugins/tenet/ui/reg_view.py:63-82]()

## Register Visualization and Interaction

The Register Controller provides several key visualization features:

1. **Register Value Display**: Shows current register values at the active trace position
2. **Change Highlighting**: Visually indicates registers that have changed
3. **Navigation Arrows**: Allows seeking to previous/next register changes
4. **Context Menu Actions**:
   - Copy register value
   - Follow register value in memory dump
   - Follow register value in disassembler
   - Clear execution breakpoints

```mermaid
sequenceDiagram
    participant User
    participant RV as "RegisterView"
    participant RC as "RegisterController"
    participant TR as "TraceReader"
    
    User->>RV: Click register value
    RV->>RC: focus_register_value(name)
    User->>RV: Click navigation arrow
    RV->>TR: find_next_register_change(name)
    TR->>RC: seek(position)
    RC->>RV: refresh()
    User->>RV: Double-click IP
    RV->>RC: set_ip_breakpoint()
    RC->>RC: pctx.breakpoints.add_execution_breakpoint()
```

Sources: [plugins/tenet/ui/reg_view.py:370-407](), [plugins/tenet/registers.py:126-145]()

## Data Flow

The register data flows through the system as follows:

```mermaid
flowchart TD
    subgraph "Trace Processing"
        TR["TraceReader"]
        TR_REG["reader.registers"]
        TR_DELTA["trace.get_reg_delta()"]
    end
    
    subgraph "Controller/Model"
        RC["RegisterController"]
        RM["RegistersModel"]
        RM_REG["model.registers"]
        RM_DELTA["model.delta_trace"]
    end
    
    subgraph "View"
        RV["RegisterView"]
        RA["RegisterArea"]
    end
    
    TR --"idx_changed"--> RC
    TR_REG --"register values"--> RC
    TR_DELTA --"changed registers"--> RC
    
    RC --"set_registers()"--> RM
    RM_REG --"register data"--> RA
    RM_DELTA --"highlight info"--> RA
    
    RA --"renders"--> RV
```

Sources: [plugins/tenet/registers.py:250-270](), [plugins/tenet/registers.py:349-361]()

## Integration with Other Components

### Trace Reader Integration

The Register Controller integrates with the Trace Reader to:
- Receive notifications of trace position changes
- Retrieve register values at specific positions
- Navigate to positions where registers change

Source: [plugins/tenet/registers.py:87-103]()

### Breakpoint Integration

Integration with the Breakpoint Controller allows:
- Setting execution breakpoints on instruction pointer values
- Clearing all execution breakpoints
- Highlighting IP values that match active breakpoints

Source: [plugins/tenet/registers.py:111-124](), [plugins/tenet/registers.py:272-278]()

### Memory Controller Integration

The Register Controller connects with the Memory Controller to:
- Navigate to memory addresses stored in registers
- Follow register values in the hexdump view

Source: [plugins/tenet/registers.py:146-151]()

## Expression Evaluation

The timestamp input field supports several types of expressions:

| Expression Type | Example | Description |
|-----------------|---------|-------------|
| Raw number | `12345` | Navigate to a specific trace index |
| Formatted number | `5,218,121` | Navigate to a specific trace index (with commas) |
| Percentage | `!50` | Navigate to 50% of the trace |
| Special commands | `!last` | Navigate to the last mapped instruction |

Source: [plugins/tenet/registers.py:165-248]()

## RegisterField Data Structure

The `RegisterField` class stores layout information for each register display:

```mermaid
classDiagram
    class RegisterField {
        name: str
        name_rect: QRect
        value_rect: QRect
        prev_rect: QRect
        next_rect: QRect
    }
```

This structure maintains the positions of:
- Register name
- Register value
- Navigation arrows (previous/next change)

Source: [plugins/tenet/ui/reg_view.py:539-545]()

---

# Page: Memory Controller

# Memory Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/tenet/hex.py](plugins/tenet/hex.py)
- [plugins/tenet/stack.py](plugins/tenet/stack.py)

</details>



The Memory Controller is a core component within Tenet's controller architecture that manages memory view state, memory-based navigation, and memory breakpoints. This controller is responsible for providing access to the target program's memory at various points in an execution trace, allowing users to inspect memory contents as they change throughout program execution.

For information about stack-specific memory visualization, see [Stack View](#3.4) and [Stack Controller](#4.3).

## Overview and Architecture

The Memory Controller is implemented as a specialized extension of the `HexController` base class, which provides generalized hex dump functionality. It allows users to view memory contents at any address, follow pointers, set memory breakpoints, and navigate through memory accesses in the trace.

```mermaid
classDiagram
    class "HexController" {
        +model: HexModel
        +reader: TraceReader
        +view: HexView
        +navigate(address)
        +refresh_memory()
        +pin_memory()
        +copy_selection()
    }
    class "MemoryController" {
        +follow_in_disasm()
        +_handle_memory_events()
    }
    class "StackController" {
        +follow_in_dump()
        +_idx_changed()
    }
    
    "HexController" <|-- "MemoryController"
    "HexController" <|-- "StackController"
    
    class "HexModel" {
        +address: int
        +data: bytes
        +mask: bytes
        +delta: bytes
        +hex_format: HexType
        +aux_format: AuxType
    }
    
    "HexController" --> "HexModel": contains
```

Sources: [plugins/tenet/hex.py:18-216]()

## Core Components and Data Flow

The Memory Controller works within Tenet's MVC (Model-View-Controller) architecture. It mediates between the memory data (accessed through the trace reader) and the visual hex view component.

```mermaid
flowchart TD
    subgraph "Data Sources"
        TR["TraceReader"]
    end
    
    subgraph "Controllers"
        MC["MemoryController"]
        BC["BreakpointController"]
    end
    
    subgraph "Views"
        HV["HexView"]
    end
    
    subgraph "Models"
        HM["HexModel"]
        BM["BreakpointModel"]
    end
    
    TR --> MC
    MC --> HM
    MC --> HV
    
    BC <--> MC
    BM --> BC
    
    TR -.-> |"notify about\ntrace position changes"| MC
    MC -.-> |"refresh view"| HV
    BC -.-> |"notify about\nbreakpoint changes"| MC
```

Sources: [plugins/tenet/hex.py:18-216]()

## Key Functions and Responsibilities

The Memory Controller inherits most of its core functionality from the `HexController` class while adding memory-specific features. Key responsibilities include:

1. **Memory Navigation**: Allowing users to view memory at any address within the trace
2. **Memory Breakpoints**: Setting and managing breakpoints on memory accesses
3. **Data Visualization**: Displaying both the raw hex values and their interpretations
4. **Memory Access Tracking**: Following memory reads and writes throughout the trace
5. **Selection Management**: Enabling users to select and copy memory regions

### Memory Navigation

The Memory Controller enables navigation through memory space using several mechanisms:

- Direct address navigation via `navigate(address)` method
- Following pointers in memory
- Navigating between memory access events (reads/writes to the same location)
- Synchronizing memory views with the current trace position

```mermaid
sequenceDiagram
    participant User
    participant TV as "TraceView"
    participant MC as "MemoryController"
    participant TR as "TraceReader"
    participant HV as "HexView"
    
    User->>TV: Navigate to trace position
    TV->>TR: Set idx(position)
    TR-->>MC: Notify idx_changed
    MC->>TR: get_memory(address, size)
    TR-->>MC: Return memory data
    MC->>HV: Update view
    
    alt User directly navigates memory
        User->>HV: Enter address/click pointer
        HV->>MC: Navigate(address)
        MC->>TR: get_memory(address, size)
        TR-->>MC: Return memory data
        MC->>HV: Update view
    end
```

Sources: [plugins/tenet/hex.py:112-127](), [plugins/tenet/hex.py:199-204]()

### Memory Data Model

The Memory Controller uses a `HexModel` to store and manage memory data:

| Component | Purpose |
|-----------|---------|
| `address` | Base address of the displayed memory region |
| `data` | Actual bytes from memory |
| `mask` | Indicates validity of each byte (0xFF for valid bytes) |
| `delta` | Tracks changes between consecutive trace positions |
| `hex_format` | How to display the hex data (byte, word, dword, qword) |
| `aux_format` | How to display the auxiliary view (ASCII, pointers, etc.) |

Sources: [plugins/tenet/hex.py:217-305]()

## Memory Breakpoints

The Memory Controller integrates with the Breakpoint Controller to manage memory breakpoints. These breakpoints allow users to pin specific memory regions and quickly navigate to trace positions where that memory is accessed.

```mermaid
sequenceDiagram
    participant User
    participant HV as "HexView"
    participant MC as "MemoryController"
    participant BC as "BreakpointController"
    
    User->>HV: Select memory region
    User->>HV: Set memory breakpoint
    HV->>MC: pin_memory(address, access_type, length)
    MC->>BC: clear_memory_breakpoints()
    MC->>BC: add_breakpoint(address, access_type, length)
    BC-->>MC: Notify breakpoints_changed
    MC->>HV: refresh()
```

The `pin_memory` method allows setting a memory breakpoint of different types:

| Access Type | Description |
|-------------|-------------|
| `BreakpointType.READ` | Break on memory reads |
| `BreakpointType.WRITE` | Break on memory writes |
| `BreakpointType.ACCESS` | Break on any memory access |

Sources: [plugins/tenet/hex.py:160-167](), [plugins/tenet/hex.py:206-215]()

## Interaction with Other Controllers

The Memory Controller interacts with several other components in the Tenet system:

1. **Trace Reader**: Retrieves memory data for the current trace position
2. **Breakpoint Controller**: Manages memory breakpoints
3. **Stack Controller**: Stack view uses Memory Controller to follow pointers (as seen in `follow_in_dump` method)
4. **Register Controller**: May work together to provide context for memory addresses

### Stack Controller Integration

The Stack Controller (which specializes the Hex Controller for stack visualization) uses the Memory Controller for certain operations, like following pointers from stack locations:

```python
def follow_in_dump(self, stack_address):
    # ...
    # navigate the memory dump window to the 'pointer' we carved off the stack
    self.pctx.memory.navigate(parsed_address)
```

Sources: [plugins/tenet/stack.py:38-70]()

## Memory View Operations

The Memory Controller supports several operations on the memory view:

1. **Copying Memory**: Selected regions can be copied to the clipboard
2. **Refreshing View**: Updates the display with the latest memory data
3. **Following Pointers**: Allows navigating to addresses stored in memory
4. **Customizing Display**: Supports different formats for hex and auxiliary displays

Sources: [plugins/tenet/hex.py:135-158](), [plugins/tenet/hex.py:169-186]()

## Conclusion

The Memory Controller is a central component in Tenet's architecture for memory analysis during trace playback. By integrating with the Trace Reader and providing specialized visualization through the Hex View, it enables reverse engineers to analyze memory contents, track changes, and understand memory access patterns throughout program execution.

---

# Page: Disassembler Integration

# Disassembler Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/tenet/integration/api/api.py](plugins/tenet/integration/api/api.py)
- [plugins/tenet/integration/ida_integration.py](plugins/tenet/integration/ida_integration.py)

</details>



This document provides a comprehensive overview of Tenet's disassembler integration architecture. It explains how Tenet interfaces with disassemblers like IDA Pro, the abstraction layer that enables potential multi-platform support, and the specific integration points with IDA Pro's UI and event systems. For specific details about IDA Pro integration, see [IDA Pro Integration](#5.1).

## Disassembler Integration Architecture

Tenet is designed with a layered architecture that separates core functionality from disassembler-specific implementations. This design allows the plugin to remain largely disassembler-agnostic, with potential support for multiple platforms through the abstract API layer.

```mermaid
graph TD
    subgraph "Tenet Core"
        TenetCore["TenetCore"]
        TenetContext["TenetContext"]
        Subsystems["Subsystems<br/>(Controllers, UI, etc.)"]
    end
    
    subgraph "Integration Layer"
        DisAPI["DisassemblerCoreAPI<br/>(Abstract)"]
        DisCtxAPI["DisassemblerContextAPI<br/>(Abstract)"]
        IDAIntegration["TenetIDA<br/>(IDA Implementation)"]
        IDAHooks["IDA Hooks<br/>(DbgHooks, UIHooks)"]
    end
    
    subgraph "Disassembler"
        IDA["IDA Pro"]
    end
    
    TenetCore --> DisAPI
    TenetContext --> Subsystems
    TenetCore --> TenetContext
    
    DisAPI --> IDAIntegration
    DisCtxAPI --> IDAIntegration
    IDAIntegration --> IDAHooks
    IDAHooks --> IDA
    IDAIntegration --> TenetCore
```

Sources: [plugins/tenet/integration/ida_integration.py:27-31](), [plugins/tenet/integration/api/api.py:28-31]()

## Abstract Disassembler API

Tenet employs an abstraction layer to decouple its core functionality from specific disassembler implementations. This abstraction is defined through two primary abstract classes:

```mermaid
classDiagram
    class DisassemblerCoreAPI {
        <<abstract>>
        +NAME: string
        +version_major()
        +version_minor()
        +version_patch()
        +headless()
        +execute_read()
        +execute_write()
        +execute_ui()
        +get_disassembler_user_directory()
        +get_disassembly_background_color()
        +message()
        +create_dockable()
    }
    
    class DisassemblerContextAPI {
        <<abstract>>
        +busy: bool
        +is_64bit()
        +get_current_address()
        +get_database_directory()
        +get_function_addresses()
        +get_function_name_at()
        +navigate()
    }
    
    class TenetIDA {
        +hook()
        +unhook()
        +get_context()
        +_install_actions()
        +_breakpoint_changed_hook()
        +_render_lines()
    }
    
    DisassemblerCoreAPI <|-- TenetIDA
```

The abstraction layer provides:

1. **Core API** - Universal operations like threading, UI synchronization, and platform features
2. **Context API** - Database-specific operations like navigation, address resolution, and function management

Sources: [plugins/tenet/integration/api/api.py:28-326]()

## IDA Pro Integration Implementation

The current implementation focuses on IDA Pro integration through the `TenetIDA` class, which inherits from `TenetCore` and implements the abstract disassembler API.

| Component | Purpose |
|-----------|---------|
| `TenetIDA` | Main integration class that extends `TenetCore` |
| `IDACtxEntry` | Helper for integrating with IDA's action system |
| `DbgHooks` | Debugger event hooks for breakpoint changes |
| `UIHooks` | UI event hooks for rendering and context menus |

### Key Integration Points

1. **Plugin Context Management**: The integration layer maintains a global context for IDA Pro sessions, as IDA can only have one binary open at a time.

   ```python
   def get_context(self, dctx, startup=True):
       assert dctx is IDA_GLOBAL_CTX
       # ...
       if dctx not in self.contexts:
           pctx = TenetContext(self, dctx)
           # ...
       return self.contexts[dctx]
   ```

2. **UI Action Registration**: The integration adds custom actions to IDA's menu system.

3. **Event Hooks**: Tenet hooks into IDA's event system to intercept user interactions.

Sources: [plugins/tenet/integration/ida_integration.py:89-116](), [plugins/tenet/integration/ida_integration.py:128-286]()

## Event Handling System

Tenet integrates with IDA's event system via hooks that capture and process user interactions:

```mermaid
graph TD
    subgraph "IDA Events"
        Breakpoint["Breakpoint Events"]
        UIEvents["UI Events"]
        Popup["Context Menu Events"]
        Rendering["Line Rendering Events"]
    end
    
    subgraph "Hook Implementations"
        DbgHooks["DbgHooks"]
        UIHooks["UIHooks"]
    end
    
    subgraph "Event Processing"
        TenetIDA["TenetIDA"]
        BreakpointHandler["_breakpoint_changed_hook"]
        PopupHandler["_popup_hook"]
        RenderHandler["_render_lines"]
    end
    
    subgraph "Tenet Core"
        Callbacks["Event Callbacks"]
        TraceNav["Trace Navigation"]
        Highlighting["Code Highlighting"]
    end
    
    Breakpoint --> DbgHooks
    UIEvents --> UIHooks
    Popup --> UIHooks
    Rendering --> UIHooks
    
    DbgHooks --> BreakpointHandler
    UIHooks -- "popup events" --> PopupHandler
    UIHooks -- "rendering events" --> RenderHandler
    
    BreakpointHandler --> Callbacks
    PopupHandler --> Callbacks
    RenderHandler --> Highlighting
    
    Callbacks --> TraceNav
```

Sources: [plugins/tenet/integration/ida_integration.py:292-472](), [plugins/tenet/integration/ida_integration.py:515-525]()

## UI Integration

Tenet integrates with IDA's UI through several mechanisms:

1. **Menu Entries**: Custom actions in IDA's menus for trace navigation and loading.

2. **Context Menus**: Navigation options in the right-click menu:
   - Go to next execution
   - Go to previous execution
   - Go to first execution
   - Go to final execution

3. **Visual Highlighting**: Code highlighting for execution paths:
   ```
   _highlight_disassesmbly() applies visual highlighting to show:
   - Current execution point
   - Forward execution trail
   - Backward execution trail
   ```

4. **Custom Icons**: For navigation actions:
   ```python
   icon_data = self.palette.gen_arrow_icon(self.palette.arrow_next, 0)
   self._icon_id_next_execution = ida_kernwin.load_custom_icon(data=icon_data)
   ```

Sources: [plugins/tenet/integration/ida_integration.py:118-127](), [plugins/tenet/integration/ida_integration.py:311-390](), [plugins/tenet/integration/ida_integration.py:402-472]()

## Callback System

Tenet implements a callback registration system to handle events from IDA:

```mermaid
graph LR
    subgraph "IDA Events"
        BPEvent["IDA Breakpoint Change"]
    end
    
    subgraph "TenetIDA"
        BPHandler["_breakpoint_changed_hook"]
        BPNotify["_notify_ui_breakpoint_changed"]
    end
    
    subgraph "Callback System"
        Registration["ui_breakpoint_changed"]
        Callbacks["_ui_breakpoint_changed_callbacks"]
    end
    
    subgraph "Tenet Components"
        Subscriber1["Subscriber Component"]
        Subscriber2["Subscriber Component"]
    end
    
    BPEvent --> BPHandler
    BPHandler --> BPNotify
    BPNotify --> Callbacks
    
    Subscriber1 -- "register" --> Registration
    Subscriber2 -- "register" --> Registration
    Registration --> Callbacks
    
    Callbacks -- "notify" --> Subscriber1
    Callbacks -- "notify" --> Subscriber2
```

This callback system allows Tenet components to respond to disassembler events without tight coupling.

Sources: [plugins/tenet/integration/ida_integration.py:477-481](), [plugins/tenet/integration/ida_integration.py:296-308]()

## Extending to Other Disassemblers

While Tenet currently focuses on IDA Pro, its architecture supports extension to other disassemblers:

1. Implement the abstract `DisassemblerCoreAPI` and `DisassemblerContextAPI` classes
2. Create appropriate hook mechanisms for the target disassembler
3. Map disassembler-specific events to Tenet's event system

The abstract API classes document requirements for supporting new disassemblers:

```
"By subclassing the templated classes below, the plugin can support other 
disassembler plaforms relatively easily. at the moment, implementing these
subclasses is ~50% of the work that is required to add support for this 
plugin to any given interactive disassembler."
```

Sources: [plugins/tenet/integration/api/api.py:8-26]()

## Summary

Tenet's disassembler integration:

1. Uses an abstract API layer to separate core functionality from disassembler-specific code
2. Implements IDA Pro integration through the `TenetIDA` class
3. Hooks into IDA's event system for UI interaction and visual enhancements
4. Provides a callback system for internal components to react to disassembler events
5. Supports extension to other disassemblers through the abstraction layer

The design prioritizes clean separation of concerns, making the codebase maintainable and extensible while providing a seamless integration with the host disassembler.

---

# Page: IDA Pro Integration

# IDA Pro Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/tenet/integration/ida_integration.py](plugins/tenet/integration/ida_integration.py)
- [plugins/tenet/integration/ida_loader.py](plugins/tenet/integration/ida_loader.py)

</details>



This page documents the integration between Tenet and IDA Pro, explaining how Tenet hooks into IDA Pro's interface, registers actions, and handles events. For information about the abstraction layer that allows Tenet to potentially support multiple disassemblers, see [API Abstraction](#5.2).

## Overview

Tenet integrates with IDA Pro through a dedicated integration layer that handles plugin registration, UI hooks, debugger hooks, and custom actions. This integration enables Tenet to display execution traces alongside IDA's disassembly view, enhance the UI with trace-specific context menus, and synchronize between trace navigation and IDA's interface.

```mermaid
graph TD
    subgraph "IDA Pro"
        IDAUI["IDA UI"]
        IDADbg["IDA Debugger"]
        IDADisasm["Disassembly View"]
    end
    
    subgraph "Tenet Integration"
        TenetIDA["TenetIDA Class"]
        IDALoader["TenetIDAPlugin"]
        UIHooks["UI Hooks"]
        DbgHooks["Debugger Hooks"]
        Actions["IDA Actions"]
    end
    
    subgraph "Tenet Core"
        TenetCore["TenetCore"]
        TenetContext["TenetContext"]
        TraceReader["TraceReader"]
    end
    
    IDALoader -->|"initializes"| TenetIDA
    TenetIDA -->|"extends"| TenetCore
    TenetIDA -->|"creates/manages"| UIHooks
    TenetIDA -->|"creates/manages"| DbgHooks
    TenetIDA -->|"registers"| Actions
    
    UIHooks -->|"hooks into"| IDAUI
    DbgHooks -->|"hooks into"| IDADbg
    Actions -->|"extends"| IDAUI
    
    TenetIDA -->|"provides"| TenetContext
    TenetContext -->|"uses"| TraceReader
    TraceReader -->|"highlights"| IDADisasm
```

Sources: [plugins/tenet/integration/ida_integration.py:27-117](), [plugins/tenet/integration/ida_loader.py:33-78]()

## Plugin Loading Mechanism

Tenet integrates with IDA Pro through the standard IDA plugin loading mechanism. The integration consists of two main components:

1. **Plugin Entry Point**: The `PLUGIN_ENTRY()` function required by IDA Pro
2. **Plugin Class**: The `TenetIDAPlugin` class that implements IDA's plugin interface

When IDA Pro starts, it scans its plugins directory for Python files, imports them, and calls their `PLUGIN_ENTRY()` function, which returns a plugin object derived from `ida_idaapi.plugin_t`.

```mermaid
sequenceDiagram
    participant IDA as "IDA Pro"
    participant Loader as "ida_loader.py"
    participant Integration as "TenetIDA"
    participant Core as "TenetCore"
    
    IDA->>Loader: Import module
    IDA->>Loader: Call PLUGIN_ENTRY()
    Loader->>IDA: Return TenetIDAPlugin instance
    IDA->>Loader: Call init()
    Loader->>Integration: Create TenetIDA instance
    Integration->>Core: Initialize TenetCore
    Loader->>Integration: Call load()
    Integration->>Integration: Register IDA actions
    Integration->>Integration: Set up hooks
    Loader->>IDA: Return PLUGIN_KEEP
    
    Note over IDA, Core: Plugin is now loaded and ready
    
    IDA->>Loader: Call term() (on IDA exit)
    Loader->>Integration: Call unload()
    Integration->>Integration: Unhook and cleanup
```

Sources: [plugins/tenet/integration/ida_loader.py:33-105]()

### Plugin Configuration

The `TenetIDAPlugin` class configures how IDA Pro should handle the plugin:

| Property | Value | Description |
|----------|-------|-------------|
| flags | PLUGIN_PROC \| PLUGIN_MOD \| PLUGIN_HIDE | Plugin can modify database, loads/unloads with IDB, hidden from menu |
| comment | "Trace Explorer" | Short description |
| wanted_name | "Tenet" | Plugin name |
| wanted_hotkey | "" | No default hotkey |

Sources: [plugins/tenet/integration/ida_loader.py:39-56]()

## The TenetIDA Class

The `TenetIDA` class is the core integration layer between Tenet and IDA Pro. It extends `TenetCore` to provide IDA-specific functionality.

### Key Responsibilities

1. **Hook Management**: Registers and manages UI and debugger hooks
2. **Action Registration**: Creates and registers custom IDA actions
3. **Context Management**: Provides access to the plugin context
4. **Event Handling**: Processes IDA events and updates Tenet accordingly
5. **UI Enhancement**: Adds custom rendering for disassembly views

```mermaid
classDiagram
    class TenetCore {
        +load()
        +unload()
        +palette
        +contexts
    }
    
    class TenetIDA {
        -_icon_id_file
        -_icon_id_next_execution
        -_icon_id_prev_execution
        -_hooked
        -_ui_hooks
        -_dbg_hooks
        -_ui_breakpoint_changed_callbacks
        +hook()
        +unhook()
        +get_context()
        -_install_actions()
        -_uninstall_actions()
        -_breakpoint_changed_hook()
        -_popup_hook()
        -_render_lines()
        -_highlight_disassembly()
    }
    
    class UIHooks {
        +get_lines_rendering_info()
        +finish_populating_widget_popup()
    }
    
    class DbgHooks {
        +dbg_bpt_changed()
    }
    
    TenetCore <|-- TenetIDA
    TenetIDA --> UIHooks
    TenetIDA --> DbgHooks
```

Sources: [plugins/tenet/integration/ida_integration.py:27-117](), [plugins/tenet/integration/ida_integration.py:515-525]()

### Context Management

The `TenetIDA` class manages contexts for IDA databases through the `get_context()` method. Unlike multi-database disassemblers, IDA Pro can only have one database open at a time, so Tenet uses a single global context:

```mermaid
sequenceDiagram
    participant Caller as "Caller"
    participant TenetIDA as "TenetIDA"
    participant TenetContext as "TenetContext"
    
    Caller->>TenetIDA: get_context(IDA_GLOBAL_CTX)
    
    alt Context doesn't exist
        TenetIDA->>TenetContext: Create new TenetContext
        TenetContext-->>TenetIDA: Return new context
        TenetIDA->>TenetContext: start()
        TenetIDA->>TenetIDA: Store context in self.contexts
    end
    
    TenetIDA-->>Caller: Return context
```

Sources: [plugins/tenet/integration/ida_integration.py:89-116]()

## IDA Actions

Tenet registers several custom actions in IDA Pro to enhance the user interface with trace-specific functionality:

| Action ID | Display Text | Description | 
|-----------|--------------|-------------|
| tenet:load_trace | Tenet trace file... | Loads a trace file |
| tenet:first_execution | Go to first execution | Navigates to first execution of current address |
| tenet:final_execution | Go to final execution | Navigates to final execution of current address |
| tenet:next_execution | Go to next execution | Navigates to next execution of current address |
| tenet:prev_execution | Go to previous execution | Navigates to previous execution of current address |

These actions are registered with IDA and attached to various menus:
- The "Load trace file" action is added to the File menu
- The execution navigation actions appear in context menus in disassembly views

```mermaid
graph TD
    subgraph "Action Registration"
        RegisterAction["Register Action with IDA"]
        AttachToMenu["Attach Action to Menu"]
        CreateIcon["Create Custom Icon"]
    end
    
    subgraph "Action IDs"
        LoadTrace["tenet:load_trace"]
        FirstExec["tenet:first_execution"]
        FinalExec["tenet:final_execution"]
        NextExec["tenet:next_execution"]
        PrevExec["tenet:prev_execution"]
    end
    
    subgraph "IDA Menus"
        FileMenu["File Menu"]
        ContextMenu["Disassembly Context Menu"]
        GotoSubmenu["Go to... Submenu"]
    end
    
    LoadTrace -->|"registers"| RegisterAction
    FirstExec -->|"registers"| RegisterAction
    FinalExec -->|"registers"| RegisterAction
    NextExec -->|"registers"| RegisterAction
    PrevExec -->|"registers"| RegisterAction
    
    NextExec -->|"creates"| CreateIcon
    PrevExec -->|"creates"| CreateIcon
    
    RegisterAction -->|"enables"| AttachToMenu
    
    LoadTrace -->|"attaches to"| FileMenu
    FirstExec -->|"attaches to"| GotoSubmenu
    FinalExec -->|"attaches to"| GotoSubmenu
    NextExec -->|"attaches to"| ContextMenu
    PrevExec -->|"attaches to"| ContextMenu
    
    GotoSubmenu -->|"part of"| ContextMenu
```

Sources: [plugins/tenet/integration/ida_integration.py:122-286](), [plugins/tenet/integration/ida_integration.py:311-390]()

### Action Handlers

Each action is handled by the `IDACtxEntry` class, which implements IDA's `action_handler_t` interface. When an action is triggered, it calls the corresponding function in the `TenetIDA` class:

```mermaid
sequenceDiagram
    participant User as "User"
    participant IDA as "IDA Pro"
    participant Handler as "IDACtxEntry"
    participant TenetIDA as "TenetIDA"
    
    User->>IDA: Click on action in menu
    IDA->>Handler: activate(ctx)
    Handler->>TenetIDA: action_function(IDA_GLOBAL_CTX)
    TenetIDA->>TenetIDA: Process action (e.g., load trace)
    TenetIDA-->>Handler: Return result
    Handler-->>IDA: Return 1 (success)
```

Sources: [plugins/tenet/integration/ida_integration.py:487-509]()

## Event Handling

Tenet hooks into IDA Pro's event system to respond to UI and debugger events:

### UI Hooks

The `UIHooks` class inherits from `ida_kernwin.UI_Hooks` and handles UI-related events:

1. **Line Rendering**: `get_lines_rendering_info` enables Tenet to customize how disassembly lines are displayed, adding trace-based highlights
2. **Popup Menus**: `finish_populating_widget_popup` allows Tenet to add custom items to context menus
3. **IDA Startup**: `ready_to_run` can be used to perform actions when IDA is ready

### Debugger Hooks

The `DbgHooks` class inherits from `ida_dbg.DBG_Hooks` and handles debugger-related events:

1. **Breakpoint Changes**: `dbg_bpt_changed` notifies Tenet when breakpoints are added, removed, or modified

```mermaid
sequenceDiagram
    participant IDA as "IDA Pro"
    participant UIHooks as "UIHooks"
    participant DbgHooks as "DbgHooks"
    participant TenetIDA as "TenetIDA"
    participant Callbacks as "Callbacks"
    
    alt UI Event: Rendering Lines
        IDA->>UIHooks: get_lines_rendering_info()
        UIHooks->>TenetIDA: _render_lines()
        TenetIDA->>TenetIDA: _highlight_disassembly()
    end
    
    alt UI Event: Popup Menu
        IDA->>UIHooks: finish_populating_widget_popup()
        UIHooks->>TenetIDA: _popup_hook()
        TenetIDA->>IDA: Modify popup menu
    end
    
    alt Debugger Event: Breakpoint Changed
        IDA->>DbgHooks: dbg_bpt_changed()
        DbgHooks->>TenetIDA: _breakpoint_changed_hook()
        TenetIDA->>Callbacks: _notify_ui_breakpoint_changed()
    end
```

Sources: [plugins/tenet/integration/ida_integration.py:292-472](), [plugins/tenet/integration/ida_integration.py:515-525]()

## Disassembly Highlighting

One of Tenet's key features is highlighting execution trails in the disassembly view. This is implemented in the `_highlight_disassembly` method, which:

1. Gets the current trace position
2. Determines trail of instructions before and after the current position
3. Calculates colors based on position in the trail
4. Applies custom rendering to the disassembly lines

This allows users to easily visualize the execution flow around the current instruction.

Sources: [plugins/tenet/integration/ida_integration.py:402-472]()

## Callback System

Tenet implements a callback system to notify components when certain events occur. For example, the breakpoint changed callback notifies interested components when IDA breakpoints are modified:

```mermaid
sequenceDiagram
    participant IDA as "IDA Pro"
    participant DbgHooks as "DbgHooks"
    participant TenetIDA as "TenetIDA"
    participant Components as "Tenet Components"
    
    Components->>TenetIDA: ui_breakpoint_changed(callback)
    TenetIDA->>TenetIDA: Register callback
    
    IDA->>DbgHooks: dbg_bpt_changed(code, bpt)
    DbgHooks->>TenetIDA: _breakpoint_changed_hook(code, bpt)
    
    alt Breakpoint Added
        TenetIDA->>TenetIDA: _notify_ui_breakpoint_changed(bpt.ea, ADDED)
    else Breakpoint Enabled
        TenetIDA->>TenetIDA: _notify_ui_breakpoint_changed(bpt.ea, ENABLED)
    else Breakpoint Disabled
        TenetIDA->>TenetIDA: _notify_ui_breakpoint_changed(bpt.ea, DISABLED)
    else Breakpoint Removed
        TenetIDA->>TenetIDA: _notify_ui_breakpoint_changed(bpt.ea, REMOVED)
    end
    
    TenetIDA->>Components: Execute callback(address, code)
```

Sources: [plugins/tenet/integration/ida_integration.py:292-309](), [plugins/tenet/integration/ida_integration.py:477-481]()

## Summary

The IDA Pro integration in Tenet provides a seamless interface between the trace analysis capabilities of Tenet and the disassembly interface of IDA Pro. This integration:

1. Loads as a standard IDA Pro plugin
2. Hooks into UI and debugger events
3. Registers custom actions for trace navigation
4. Enhances the disassembly view with execution highlighting
5. Provides a callback system for event notification

Through these mechanisms, Tenet enhances IDA Pro with powerful trace analysis capabilities while maintaining a clean separation between the core functionality and the IDA-specific integration layer.

---

# Page: API Abstraction

# API Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/tenet/integration/api/__init__.py](plugins/tenet/integration/api/__init__.py)
- [plugins/tenet/integration/api/api.py](plugins/tenet/integration/api/api.py)

</details>



## Purpose and Overview

The API Abstraction system provides a unified interface for Tenet to interact with different disassembler platforms. This enables the plugin to be more maintainable and potentially support multiple disassemblers beyond IDA Pro with minimal changes to the core codebase.

This page documents the architecture and components of Tenet's disassembler API abstraction layer. For specific information about IDA Pro integration that uses this abstraction, see [IDA Pro Integration](#5.1).

Sources: [plugins/tenet/integration/api/api.py:8-26]()

## Architecture Overview

The API abstraction system consists of three main components:

1. **API Selector** - Detects and loads the appropriate disassembler API implementation
2. **Abstract API Definitions** - Defines required interfaces through abstract base classes
3. **Disassembler-Specific Implementations** - Concrete implementations for each supported disassembler

```mermaid
graph TD
    TenetPlugin["Tenet Plugin Components"] --> APISelector["API Selector (__init__.py)"]
    APISelector --> IDAShim["IDA API Shim (ida_api.py)"]
    APISelector --> BinjaShim["Binja API Shim (binja_api.py) <commented>"]
    
    IDAShim -.-> |"implements"| AbstractAPI["Abstract API (api.py)"]
    BinjaShim -.-> |"implements"| AbstractAPI
    
    AbstractAPI --> CoreAPI["DisassemblerCoreAPI"]
    AbstractAPI --> ContextAPI["DisassemblerContextAPI"]
    
    TenetPlugin --> CoreAPI
    TenetPlugin --> ContextAPI
```

Sources: [plugins/tenet/integration/api/__init__.py:1-41](), [plugins/tenet/integration/api/api.py:1-326]()

## API Selection Process

The API selector determines which disassembler platform is currently running and loads the appropriate implementation. Currently, the system primarily supports IDA Pro, with commented-out code indicating future support for Binary Ninja.

```mermaid
flowchart LR
    start["API Selector"] --> ida{"Is IDA Pro?"}
    ida -->|"Yes"| loadIDA["Load IDA API Shim"]
    ida -->|"No"| binja{"Is Binary Ninja? <commented>"}
    binja -->|"Yes"| loadBinja["Load Binja API Shim <commented>"]
    binja -->|"No"| error["Raise NotImplementedError"]
    
    loadIDA --> disassembler["Set disassembler = IDACoreAPI()"]
    loadBinja --> disassembler2["Set disassembler = BinjaCoreAPI() <commented>"]
```

Sources: [plugins/tenet/integration/api/__init__.py:11-39]()

## Core API Abstract Classes

The abstraction layer is built on two main abstract base classes:

### DisassemblerCoreAPI

`DisassemblerCoreAPI` defines universal/global disassembler functionality that is not specific to any particular database context:

- Disassembler identity and version information
- Thread synchronization for database operations
- UI operations (waitboxes, dockables, colors)
- General disassembler utilities

```mermaid
classDiagram
    class DisassemblerCoreAPI {
        <<abstract>>
        NAME: str
        _version_major: int
        _version_minor: int
        _version_patch: int
        _waitbox: WaitBox
        __init__()
        version_major()
        version_minor()
        version_patch()
        headless() property
        execute_read(function) static
        execute_write(function) static
        execute_ui(function) static
        get_disassembler_user_directory()
        get_disassembly_background_color()
        is_msg_inited()
        warning(text)
        message(text)
        create_dockable(name, widget)
        show_wait_box(text, modal)
        hide_wait_box()
        replace_wait_box(text)
    }
```

Sources: [plugins/tenet/integration/api/api.py:28-216]()

### DisassemblerContextAPI

`DisassemblerContextAPI` defines database/context-specific operations:

- Database information (image base, 64-bit detection)
- Function management and enumeration
- Navigation and cursor functionality
- Code/function name manipulation

```mermaid
classDiagram
    class DisassemblerContextAPI {
        <<abstract>>
        __init__(dctx)
        busy property
        is_64bit()
        get_current_address()
        get_database_directory()
        get_function_addresses()
        get_function_name_at(address)
        get_function_raw_name_at(address)
        get_imagebase()
        get_root_filename()
        navigate(address, function_address)
        navigate_to_function(function_address, address)
        set_function_name_at(address, new_name)
    }
```

Sources: [plugins/tenet/integration/api/api.py:221-326]()

## Thread Synchronization Abstractions

A key feature of the abstraction layer is providing decorators for thread-safe operations:

- `execute_read` - For safely reading from the disassembler database
- `execute_write` - For safely writing to the disassembler database
- `execute_ui` - For executing UI operations from background threads

This allows Tenet to perform thread-safe operations regardless of the underlying disassembler's threading model.

Sources: [plugins/tenet/integration/api/api.py:96-120]()

## UI and Interaction Abstractions

The abstraction provides common UI operations:

- Creating dockable windows
- Showing/hiding wait boxes with progress information
- Displaying warnings and messages to the user
- Getting UI colors for theming consistency

These abstractions allow Tenet to maintain a consistent UI experience across different disassembler platforms.

Sources: [plugins/tenet/integration/api/api.py:147-215]()

## Current Implementations

Currently, Tenet primarily supports IDA Pro through concrete implementations:

- `IDACoreAPI` - Implements `DisassemblerCoreAPI` for IDA Pro
- `IDAContextAPI` - Implements `DisassemblerContextAPI` for IDA Pro

Binary Ninja support is partially implemented but commented out:

- `BinjaCoreAPI` - (Commented) Implementation for Binary Ninja
- `BinjaContextAPI` - (Commented) Implementation for Binary Ninja

Sources: [plugins/tenet/integration/api/__init__.py:17-32]()

## Using the API Abstraction

When a component of Tenet needs to interact with the disassembler, it uses the abstraction layer instead of directly calling disassembler-specific APIs:

```mermaid
flowchart LR
    subgraph "Tenet Components"
        direction TB
        TenetCore["TenetCore"]
        Controllers["Controllers"]
        UI["UI Components"]
    end
    
    subgraph "API Abstraction"
        direction TB
        CoreAPI["DisassemblerCoreAPI"]
        ContextAPI["DisassemblerContextAPI"]
    end
    
    subgraph "Implementations"
        direction TB
        IDAAPI["IDA-specific implementation"]
        BinjaAPI["Binja-specific implementation (future)"]
    end
    
    TenetCore --> CoreAPI
    TenetCore --> ContextAPI
    Controllers --> CoreAPI
    Controllers --> ContextAPI
    UI --> CoreAPI
    UI --> ContextAPI
    
    CoreAPI --> IDAAPI
    CoreAPI -.-> BinjaAPI
    ContextAPI --> IDAAPI
    ContextAPI -.-> BinjaAPI
    
    IDAAPI --> IDA["IDA Pro SDK"]
    BinjaAPI -.-> Binja["Binary Ninja SDK"]
```

Sources: [plugins/tenet/integration/api/api.py:8-26](), [plugins/tenet/integration/api/__init__.py:1-41]()

## Extending to New Disassemblers

To add support for a new disassembler platform, developers would need to:

1. Create a new module with implementations of both abstract base classes
2. Update the API selector in `__init__.py` to load the new implementation
3. Ensure all abstract methods are properly implemented

According to code comments, implementing these abstractions constitutes approximately 50% of the work required to support a new disassembler platform.

Sources: [plugins/tenet/integration/api/api.py:17-25](), [plugins/tenet/integration/api/__init__.py:22-32]()

## Benefits of the Abstraction Layer

The API abstraction provides several key benefits:

1. **Maintainability** - Disassembler-specific code is isolated to implementation classes
2. **Extensibility** - New disassemblers can be supported without changing core plugin code
3. **Consistency** - Plugin components have a uniform interface for disassembler operations
4. **Thread Safety** - Synchronization mechanisms are standardized across platforms

Sources: [plugins/tenet/integration/api/api.py:8-26]()

---

# Page: Development and Extension

# Development and Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [plugins/tenet/__init__.py](plugins/tenet/__init__.py)
- [plugins/tenet/integration/api/api.py](plugins/tenet/integration/api/api.py)
- [plugins/tenet/util/log.py](plugins/tenet/util/log.py)

</details>



This page provides technical guidance for developers who want to extend or modify the Tenet execution trace plugin. For information about using Tenet as an end user, see [Overview](#1) and [Installation and Setup](#1.1).

## Extension Architecture Overview

Tenet follows a modular architecture designed for extensibility. The system consists of several key components that can be extended or modified independently:

1. **Trace Sources** - How Tenet processes different execution trace formats
2. **Disassembler Integration** - Support for different disassemblers through an abstraction layer
3. **UI Components** - Views and controllers that can be extended with new features
4. **Theming System** - Customizable appearance through theme files

```mermaid
graph TD
    subgraph "Extension Points"
        TP["Trace Parsers"] --> TraceP["TraceFile Processing"]
        DI["Disassembler Integration"] --> API["API Implementation"]
        UI["UI Components"] --> Views["Custom Views"]
        TH["Theming"] --> Themes["Theme Files"]
    end

    subgraph "Core Architecture"
        TenetCtx["TenetContext"] --> TR["TraceReader"]
        TenetCtx --> CTRL["Controllers"]
        TenetCtx --> UIComp["UI Components"]
        TR --> TFile["TraceFile"]
        TR --> TAnal["TraceAnalysis"]
    end

    TP --> TFile
    DI --> TenetCtx
    UI --> UIComp
    TH --> UIComp
```

Sources: [plugins/tenet/integration/api/api.py:8-26]()

## Development Environment Setup

To develop for Tenet, you'll need to set up an environment that allows for debugging and testing your changes.

### Enabling Development Mode

Tenet includes a development mode that enables detailed logging. To enable it:

1. Set the environment variable `TENET_DEV` to any value before starting the disassembler
2. Logs will be created in the `tenet_logs` directory within the disassembler's user directory
3. The latest log will be named `tenet.[process_id].log`

```mermaid
flowchart TD
    SetEnv["Set TENET_DEV environment variable"] --> StartIDA["Start IDA Pro"]
    StartIDA --> LoadPlugin["Load Tenet plugin"]
    LoadPlugin --> CheckLogs["Check logs in tenet_logs directory"]
    
    subgraph "Log Processing"
        LogInit["start_logging()"] --> DevCheck["is_plugin_dev() check"]
        DevCheck -->|True| CreateLogs["Create log files"]
        DevCheck -->|False| DisableLogs["Disable logging"]
        CreateLogs --> ProxyStdOut["Proxy STDOUT/STDERR to logs"]
    end
```

Sources: [plugins/tenet/util/log.py:103-146](), [plugins/tenet/util/log.py:11-40]()

### Logging System

Tenet provides a comprehensive logging system that developers can use to debug extensions:

- `pmsg(message)` - Prints a message to the disassembler output window with a "[Tenet]" prefix
- Automatic log rotation (keeps the last 10 logs)
- STDOUT and STDERR are redirected to the log file

Sources: [plugins/tenet/util/log.py:12-24](), [plugins/tenet/util/log.py:71-101]()

## Extending Disassembler Support

Tenet currently focuses on IDA Pro but is designed with a disassembler-agnostic architecture that allows for supporting additional platforms.

### Disassembler API Abstraction

The `DisassemblerCoreAPI` and `DisassemblerContextAPI` abstract base classes define the interface that must be implemented to support a new disassembler:

```mermaid
classDiagram
    class DisassemblerCoreAPI {
        <<abstract>>
        +NAME: string
        +version_major()
        +version_minor()
        +version_patch()
        +headless: bool
        +execute_read(function)
        +execute_write(function)
        +execute_ui(function)
        +get_disassembler_user_directory()
        +get_disassembly_background_color()
        +is_msg_inited()
        +message(text)
        +create_dockable(name, widget)
    }
    
    class DisassemblerContextAPI {
        <<abstract>>
        +busy: bool
        +is_64bit()
        +get_current_address()
        +get_database_directory()
        +get_function_addresses()
        +get_function_name_at(address)
        +get_imagebase()
        +navigate(address)
    }
    
    class IDADisassemblerAPI {
        +implementation for IDA Pro
    }
    
    class NewDisassemblerAPI {
        +implementation for new disassembler
    }
    
    DisassemblerCoreAPI <|-- IDADisassemblerAPI
    DisassemblerCoreAPI <|-- NewDisassemblerAPI
    DisassemblerContextAPI <|-- IDAContextAPI
    DisassemblerContextAPI <|-- NewContextAPI
```

Sources: [plugins/tenet/integration/api/api.py:28-90](), [plugins/tenet/integration/api/api.py:219-326]()

### Implementing a New Disassembler Integration

To add support for a new disassembler:

1. Create new subclasses of `DisassemblerCoreAPI` and `DisassemblerContextAPI`
2. Implement all abstract methods specified in the base classes
3. Pay special attention to synchronization methods (`execute_read`, `execute_write`, `execute_ui`) as they are critical for thread safety
4. Implement UI integration methods like `create_dockable` to embed Tenet's views in the disassembler

Sources: [plugins/tenet/integration/api/api.py:8-26](), [plugins/tenet/integration/api/api.py:95-121]()

## Adding New Trace Sources

Tenet processes execution traces to provide a rich analysis environment. Developers can extend Tenet to support additional trace formats.

### Trace Processing Pipeline

```mermaid
flowchart TD
    RawTrace["Raw Trace File"] --> Parser["Trace Parser"]
    Parser --> TF["TraceFile"]
    TF --> Segments["TraceSegments"]
    TF --> Compressed["Compressed Format (.tt)"]
    Segments --> TR["TraceReader"]
    Compressed --> TR
    TR --> Analysis["TraceAnalysis"]
    Analysis -->|ASLR Offsets| TR
    Analysis -->|Memory Mapping| TR
    TR --> Views["UI Views"]
```

### Adding a New Trace Parser

To add support for a new trace format:

1. Create a new parser module in the `trace` directory
2. Implement the parsing logic to convert the raw trace into Tenet's internal format
3. Register the new parser with the trace loading system
4. Update the UI to allow selection of the new trace format

The parser should extract the following key information from traces:
- Instruction addresses
- Register values at each step
- Memory accesses (reads and writes)
- Memory values

### Trace Format Considerations

When implementing a new trace format, consider:

1. **Performance** - Traces can be very large, so efficient parsing is essential
2. **Compression** - Tenet uses a compressed format for storage
3. **Segmentation** - Traces are divided into segments for efficient loading
4. **ASLR handling** - The parser should provide information to detect ASLR offsets

## Creating Custom Themes

Tenet includes a theming system that allows customization of the UI appearance. Developers can create and distribute custom themes.

### Theme File Structure

Themes are defined in JSON files with color definitions for various UI elements:

```mermaid
flowchart TD
    ThemeFile["Theme JSON File"] --> Palette["PluginPalette"]
    SystemHints["System UI Hints"] --> Palette
    DisassemblerBG["Disassembler Background"] --> SystemHints
    Palette --> UIComponents["UI Components"]
    UIComponents --> TraceView["TraceView"]
    UIComponents --> RegisterView["RegisterView"]
    UIComponents --> HexView["HexView"]
```

### Creating a Custom Theme

To create a custom theme:

1. Create a new JSON file in the themes directory
2. Define colors for all the required UI elements
3. Ensure the theme provides good contrast for all UI components
4. Test with both light and dark disassembler color schemes

### Theme Installation

Custom themes can be installed by:

1. Placing the theme JSON file in the user themes directory
2. Selecting the theme in Tenet's settings

## Plugin Architecture Deep Dive

For developers looking to make more substantial modifications to Tenet, understanding the core architecture is essential.

```mermaid
classDiagram
    class TenetContext {
        +trace_reader: TraceReader
        +controllers: list
        +views: list
        +initialize()
        +terminate()
    }
    
    class TraceReader {
        +trace_file: TraceFile
        +trace_analysis: TraceAnalysis
        +read_instruction(position)
        +read_registers(position)
        +read_memory(position, address, size)
    }
    
    class Controller {
        <<abstract>>
        +context: TenetContext
        +initialize()
        +terminate()
    }
    
    class View {
        <<abstract>>
        +context: TenetContext
        +initialize()
        +terminate()
    }
    
    TenetContext "1" --> "*" Controller: manages
    TenetContext "1" --> "*" View: manages
    TenetContext "1" --> "1" TraceReader: owns
    Controller --> TraceReader: uses
    View --> TraceReader: uses
    Controller --> View: updates
```

### Extending Core Components

To extend existing core components:

1. **Adding a Controller** - Subclass the appropriate controller class and register it with `TenetContext`
2. **Creating a New View** - Implement a new UI view and register it with `TenetContext`
3. **Enhancing TraceAnalysis** - Add new analysis capabilities by extending the `TraceAnalysis` class

### Event System

Tenet uses an event-driven architecture for communication between components:

```mermaid
flowchart TD
    EventSource["Event Source"] -->|"emit(event)"| EventBus["Event Bus"]
    EventBus -->|"notify(event)"| Listener1["Listener 1"]
    EventBus -->|"notify(event)"| Listener2["Listener 2"]
    EventBus -->|"notify(event)"| ListenerN["Listener N"]
```

Components can subscribe to relevant events and respond accordingly, making the system highly extensible.

## Best Practices for Development

1. **Follow Existing Patterns** - Maintain consistency with Tenet's architecture
2. **Use the Logging System** - Leverage the development logging for debugging
3. **Thread Safety** - Always use the appropriate synchronization decorators for disassembler interactions
4. **UI Responsiveness** - Long operations should be performed in background threads
5. **Error Handling** - Gracefully handle errors to prevent plugin crashes

## Conclusion

Tenet's architecture is designed for extensibility, allowing developers to enhance its capabilities through new trace sources, disassembler integrations, UI components, and themes.

For specific implementation details, refer to the GitHub repository and examine existing components as examples for your extensions.

---

# Page: Adding New Trace Sources

# Adding New Trace Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/tenet/trace/file.py](plugins/tenet/trace/file.py)
- [screenshots/tenet_overview.gif](screenshots/tenet_overview.gif)
- [tracers/README.md](tracers/README.md)

</details>



This document provides instructions for creating new execution trace generators compatible with the Tenet trace explorer. It covers the trace format specification, implementation guidelines, and best practices for developing custom tracers. For information about loading and analyzing existing traces, see [Trace File Format](#2.1) and [Trace Reader](#2.2).

## Trace Format Specification

Tenet uses a simple, human-readable text format for execution traces. Each line in the trace file represents a single step of execution with associated register and memory changes.

```
rax=0x1000,rbx=0x2000,rip=0x401500,mr=0x1000:deadbeef
rcx=0x3000,rip=0x401507,mw=0x2000:cafebabe
rip=0x40150a,mrw=0x3000:01020304
```

### Register Delta Format

Register changes are recorded in the format `register_name=hex_value`:

- Register names must match those defined in the architecture (see `trace/arch/` files)
- Register values should be in hexadecimal (with or without `0x` prefix)
- Multiple register changes are separated by commas
- Only registers that changed since the last instruction need to be recorded
- The program counter (EIP/RIP) should be included in every line

### Memory Access Format

Memory accesses use the following format: `access_type=address:hex_bytes`

| Access Type | Description |
|-------------|-------------|
| `mr`        | Memory read |
| `mw`        | Memory write |
| `mrw`       | Memory read and write (same location) |

- Address should be in hexadecimal
- Bytes should be written as a continuous hex string without spaces
- Multiple memory accesses can be included on the same line

Sources: [tracers/README.md:15-69](), [plugins/tenet/trace/file.py:15-45]()

## Implementing a Basic Tracer

The following diagram illustrates the general process for generating Tenet-compatible traces:

```mermaid
flowchart TD
    subgraph "Target Program"
        Execution["Program Execution"]
    end
    
    subgraph "Tracer Implementation"
        InstrHook["Instruction Hook"]
        MemHook["Memory Access Hook"]
        RegRead["Register State Capture"]
        Buffer["Execution Delta Buffer"]
        Format["Format Line Entry"]
    end
    
    subgraph "Trace Output"
        TraceFile["Text Trace File (.txt)"]
        TenetPlugin["Tenet Plugin Process"]
        CompressedTrace["Compressed Trace (.tt)"]
    end
    
    Execution -->|"Next instruction"| InstrHook
    Execution -->|"Memory access"| MemHook
    MemHook -->|"Record (addr,size,type)"| Buffer
    InstrHook -->|"Compare registers"| RegRead
    RegRead -->|"Register changes"| Buffer
    Buffer -->|"Current execution step"| Format
    Format -->|"Write line"| TraceFile
    TraceFile -->|"Load"| TenetPlugin
    TenetPlugin -->|"Process & compress"| CompressedTrace
```

To implement a basic tracer:

1. **Hook execution before each instruction**:
   - Record the current instruction address
   - Compare register states to detect changes
   - Store changed registers in a buffer

2. **Hook memory access events**:
   - Record address, size, and type (read/write) of each memory access
   - Store the actual bytes being read or written

3. **Generate trace entries**:
   - At each instruction boundary, output all changes from the previous instruction
   - Clear the buffer and prepare for the next instruction

4. **Optimization considerations**:
   - Prefer recording only changes rather than full state dumps
   - Consider filtering out uninteresting regions of execution
   - Verify byte ordering is consistent with Tenet's expectations

Sources: [tracers/README.md:70-87](), [plugins/tenet/trace/file.py:1212-1227]()

## Trace Processing Internals

Understanding how Tenet processes traces can help when designing a new tracer. The following diagram shows how raw text traces are processed into compressed trace segments:

```mermaid
flowchart LR
    subgraph "Raw Text Trace"
        TextFile["Text Trace (.txt)"]
    end
    
    subgraph "TraceFile Processing"
        HashOriginal["Compute CRC32 Hash"]
        ParseLines["Parse Text Lines"]
        ExtractRegs["Extract Register Changes"]
        ExtractMem["Extract Memory Accesses"]
        CompressData["Compress & Index Data"]
    end
    
    subgraph "Compressed Format"
        TTFile["Tenet Trace (.tt)"]
        TraceInfo["Trace Info"]
        IPTable["Instruction Pointers"]
        MemTable["Memory Addresses"]
        RegisterData["Register Changes"]
        MemoryData["Memory Access Data"]
        Segments["Trace Segments"]
    end
    
    TextFile --> HashOriginal
    TextFile --> ParseLines
    ParseLines --> ExtractRegs
    ParseLines --> ExtractMem
    ExtractRegs --> CompressData
    ExtractMem --> CompressData
    HashOriginal --> TraceInfo
    CompressData --> TTFile
    
    TTFile --> TraceInfo
    TTFile --> IPTable
    TTFile --> MemTable
    TTFile --> RegisterData
    TTFile --> MemoryData
    TTFile --> Segments
```

When your tracer's output is loaded by Tenet:

1. The file is first parsed line-by-line [plugins/tenet/trace/file.py:589-633]()
2. Each line is broken down into register and memory deltas [plugins/tenet/trace/file.py:519-566]()
3. The data is organized into segments for efficient access [plugins/tenet/trace/file.py:856-862]()
4. The processed trace is saved as a compressed `.tt` file [plugins/tenet/trace/file.py:413-455]()

Sources: [plugins/tenet/trace/file.py:413-505](), [plugins/tenet/trace/file.py:589-633]()

## Best Practices

### Initial State Capture

Always dump the full register state at the beginning of the trace. This ensures Tenet has a complete starting state.

```
eax=0x0,ebx=0x0,ecx=0x0,edx=0x0,esi=0x0,edi=0x0,ebp=0x0,esp=0xffff0000,eip=0x401000
```

### Performance Considerations

- Traces should ideally be less than 10 million instructions for optimal performance
- Consider splitting large traces into multiple files
- For larger traces, focus on capturing only the most relevant execution segments

### Error Handling

Be careful with edge cases in your tracer:

- Handle self-modifying code correctly
- Properly detect and record memory-mapped I/O operations
- Consider how to handle context switches in multi-threaded applications

Sources: [tracers/README.md:80-87](), [plugins/tenet/trace/file.py:676-694]()

## Supporting Custom Architectures

To support a new CPU architecture:

1. Understand the limitations:
   - Maximum of 32 unique registers per architecture
   - All registers must be of equal size in the architecture definition
   - Register names must match those in the trace file

2. Create a new architecture definition file in the `trace/arch/` directory
   - Define register names and special registers (e.g., program counter)
   - Specify pointer size and other architecture-specific details

```mermaid
classDiagram
    class ArchBase {
        +REGISTERS: list
        +POINTER_SIZE: int
        +IP: str
        +MAGIC: int
    }
    
    class ArchX86 {
        +REGISTERS = ["EAX", "EBX", ...]
        +POINTER_SIZE = 4
        +IP = "EIP"
        +MAGIC = 0x86
    }
    
    class ArchAMD64 {
        +REGISTERS = ["RAX", "RBX", ...]
        +POINTER_SIZE = 8
        +IP = "RIP"
        +MAGIC = 0x64
    }
    
    class YourNewArch {
        +REGISTERS = [...]
        +POINTER_SIZE = ?
        +IP = "..."
        +MAGIC = ?
    }
    
    ArchBase <|-- ArchX86
    ArchBase <|-- ArchAMD64
    ArchBase <|-- YourNewArch
```

Sources: [tracers/README.md:89-97](), [plugins/tenet/trace/file.py:56-60]()

## Example Tracers

Tenet comes with several reference tracer implementations that can serve as starting points:

1. **Intel PIN Tracer** - For Windows/Linux usermode applications
2. **QEMU Tracer** - Demonstrates tracing for emulated environments
3. **PANDA Tracer** - A more advanced tracer built on the PANDA platform
4. **Snapshot Fuzzer Integration** - Generating traces from snapshot-based fuzzing

Examining these implementations can provide valuable insights for your custom tracer development.

Sources: [tracers/README.md:1-12]()

## Common Issues and Troubleshooting

| Issue | Possible Solution |
|-------|------------------|
| Missing initial register state | Ensure the first line of your trace contains all registers |
| Incorrect memory access format | Verify format follows `mr=address:bytes` pattern exactly |
| Trace too large to load | Split trace or focus on smaller execution segments |
| Register name mismatch | Ensure register names match the architecture definition |
| Parsing errors | Check for comma separators between entries |

If you encounter parsing errors, Tenet will output the line number and contents that failed:

```
LINE PARSE FAILED, line ~1,234, contents 'rax=0x1000,rbx=...'
```

Sources: [plugins/tenet/trace/file.py:510-513](), [plugins/tenet/trace/file.py:1673-1684]()

---

# Page: Creating Custom Themes

# Creating Custom Themes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/tenet/ui/palette.py](plugins/tenet/ui/palette.py)
- [plugins/tenet/ui/resources/themes/horizon.json](plugins/tenet/ui/resources/themes/horizon.json)
- [plugins/tenet/ui/resources/themes/synth.json](plugins/tenet/ui/resources/themes/synth.json)

</details>



This document provides a comprehensive guide on creating, installing, and managing custom themes for the Tenet plugin. Tenet's theming system allows users to customize the appearance of various UI components to match their preferences or integrate better with their disassembler theme.

## Theme System Overview

Tenet uses a flexible JSON-based theming system that separates color definitions from their application to UI elements. This allows for consistent color schemes and easy customization.

```mermaid
graph TD
    subgraph "Theme Sources"
        PluginThemes["Plugin Theme Directory"]
        UserThemes["User Theme Directory"]
    end
    
    subgraph "Theme System"
        ThemeFiles["Theme JSON Files"]
        PluginPalette["PluginPalette Class"]
        ThemeValidation["Theme Validation"]
        ThemeHints["Theme Hints System"]
    end
    
    subgraph "UI Components"
        TraceView["TraceView"]
        RegisterView["RegisterView"]
        HexView["HexView"]
    end
    
    PluginThemes --> ThemeFiles
    UserThemes --> ThemeFiles
    ThemeFiles --> PluginPalette
    
    DisassemblerBG["Disassembler Background"] --> ThemeHints
    QtWidgetPalette["Qt Widget Palette"] --> ThemeHints
    
    ThemeHints --> PluginPalette
    PluginPalette --> ThemeValidation
    PluginPalette --> |"Applies colors to"| TraceView
    PluginPalette --> |"Applies colors to"| RegisterView
    PluginPalette --> |"Applies colors to"| HexView
    
    ActiveTheme[".active_theme file"] --> PluginPalette
```

Sources: [plugins/tenet/ui/palette.py:18-562]()

## Theme File Structure

Tenet theme files use a JSON format with three main sections: `name`, `colors`, and `fields`. 

```mermaid
graph TD
    subgraph "Theme File JSON Structure"
        ThemeRoot["Theme File Root"]
        ThemeRoot --> Name["name: String"]
        ThemeRoot --> Colors["colors: Object"]
        ThemeRoot --> Fields["fields: Object"]
        
        Colors --> ColorDefinitions["Color Definitions"]
        ColorDefinitions --> ColorEntry["colorName: [R, G, B]"]
        
        Fields --> FieldDefinitions["Field Definitions"]
        FieldDefinitions --> FieldEntry["elementName: colorName"]
        
        ColorEntry --> |"referenced by"| FieldEntry
    end
```

Sources: [plugins/tenet/ui/resources/themes/synth.json:1-92](), [plugins/tenet/ui/resources/themes/horizon.json:1-94]()

### Section Details

1. **Name**: A string identifier for the theme
2. **Colors**: Defines named color values as RGB arrays (0-255)
3. **Fields**: Maps specific UI elements to the colors defined in the `colors` section

Example of a simplified theme structure:

```json
{
    "name": "My Custom Theme",
    
    "colors": {
        "black": [0, 0, 0],
        "white": [255, 255, 255],
        "red": [255, 0, 0],
        "blue": [0, 0, 255]
    },
    
    "fields": {
        "hex_text_fg": "white",
        "hex_data_bg": "black",
        "breakpoint": "red",
        "trace_cursor": "red"
    }
}
```

Sources: [plugins/tenet/ui/resources/themes/synth.json:1-92]()

## Theme Storage and Management

Tenet stores themes in two locations:

1. **Plugin Theme Directory**: Contains built-in themes distributed with Tenet
2. **User Theme Directory**: For custom user-created themes

```mermaid
graph TD
    subgraph "Theme Directory Structure"
        PluginDir["Plugin Theme Directory"]
        UserDir["User Theme Directory"]
        
        PluginDir --> BuiltInThemes["Built-in Themes (synth.json, horizon.json)"]
        UserDir --> CustomThemes["Custom Theme Files (.json)"]
        UserDir --> ActiveTheme[".active_theme file"]
        
        CustomThemes --> |"referenced in"| ActiveTheme
    end
```

Sources: [plugins/tenet/ui/palette.py:56-72](), [plugins/tenet/ui/palette.py:235-267]()

### Directory Locations

- **Plugin Theme Directory**: Located at `plugins/tenet/ui/resources/themes/` within the Tenet installation
- **User Theme Directory**: Located at `<disassembler_user_directory>/tenet_themes/`

When Tenet is started for the first time, it copies the built-in themes to the user theme directory to provide starting points for customization.

The currently active theme is stored in a file named `.active_theme` in the user theme directory, which contains the path to the current theme file.

Sources: [plugins/tenet/ui/palette.py:235-267]()

## Required Theme Fields

Your custom theme must define all the fields that Tenet requires. These fields control the appearance of various UI elements.

The following table lists some of the key fields required in a theme file:

| Field | Description |
|-------|-------------|
| `navigation_selection_bg` | Background color for navigation selections |
| `navigation_selection_fg` | Foreground color for navigation selections |
| `standard_selection_bg` | Background color for standard selections |
| `standard_selection_fg` | Foreground color for standard selections |
| `reg_bg` | Background color for register view |
| `reg_name_fg` | Foreground color for register names |
| `reg_value_fg` | Foreground color for register values |
| `reg_changed_trace_fg` | Color for registers changed in trace |
| `hex_text_fg` | Foreground color for hex view text |
| `hex_address_fg` | Foreground color for addresses in hex view |
| `hex_data_bg` | Background color for hex data |
| `trace_bedrock` | Background color for trace view |
| `trace_instruction` | Color for traced instructions |
| `breakpoint` | Color for breakpoints |
| `mem_read_bg` | Background color for memory reads |
| `mem_write_bg` | Background color for memory writes |

For a complete list of required fields, examine one of the built-in themes like `synth.json` or `horizon.json`.

Sources: [plugins/tenet/ui/resources/themes/synth.json:37-91](), [plugins/tenet/ui/resources/themes/horizon.json:37-93](), [plugins/tenet/ui/palette.py:268-284]()

## Creating a Custom Theme

To create a custom theme, follow these steps:

1. Navigate to your user theme directory (`<disassembler_user_directory>/tenet_themes/`)
2. Copy an existing theme file (e.g., `synth.json` or `horizon.json`) to use as a template
3. Rename the file to something descriptive (e.g., `mytheme.json`)
4. Open the file in a text editor
5. Modify the `name` field to give your theme a unique name
6. Modify the color definitions in the `colors` section
7. Adjust the field mappings in the `fields` section to use your custom colors

```mermaid
flowchart TD
    Start["Start Creating Theme"] --> CopyExisting["Copy Existing Theme"]
    CopyExisting --> EditName["Edit Theme Name"]
    EditName --> DefineColors["Define Custom Colors"]
    DefineColors --> MapFields["Map UI Fields to Colors"]
    MapFields --> SaveFile["Save Theme File to User Directory"]
    SaveFile --> LoadTheme["Load Theme in Tenet"]
```

Sources: [plugins/tenet/ui/palette.py:121-194]()

### Theme Validation

When you load a custom theme, Tenet validates it to ensure it contains all required fields. If any fields are missing, the theme will not load and you'll see an error message.

The validation process:
1. Checks if the theme has a `fields` section
2. Verifies that all required fields are present
3. Ensures all color references are valid

Sources: [plugins/tenet/ui/palette.py:365-382]()

## Color Definition Best Practices

Here are some best practices for defining colors in your theme:

1. **Reuse Colors**: Define base colors once and reuse them for multiple UI elements to maintain consistency
2. **Consider Contrast**: Ensure sufficient contrast between foreground and background colors for readability
3. **Group Related Colors**: Organize colors logically (e.g., grayscale colors, accent colors)
4. **Test with Different Content**: Verify your theme works well with various code samples and trace scenarios

Example of organized color definitions from the built-in themes:

```json
"colors": {
    "black":          [  0,   0,   0],
    "white":          [255, 255, 255],

    "lightest_gray":  [221, 221, 221],
    "light_gray":     [160, 160, 160],
    "gray":           [ 90,  90,  90],
    "medium_gray":    [ 60,  60,  60],
    "dark_gray":      [ 40,  40,  40],
    "darkest_gray":   [ 25,  25,  25],

    "true_red":       [255,   0,   0],
    "light_red":      [170,  57,  57],
    "red":            [118,   0,   0],
    "dark_red":       [ 85,   0,   0]
}
```

Sources: [plugins/tenet/ui/resources/themes/synth.json:4-35]()

## Loading and Applying Custom Themes

To apply your custom theme in Tenet:

1. Start Tenet in your disassembler
2. Use the "Change Theme" option in Tenet's menu
3. Navigate to the user theme directory
4. Select your custom theme file
5. The theme will be loaded and applied immediately if valid

If your theme fails to load, check the console for error messages that can help you identify and fix the issues.

Tenet will remember your theme selection and automatically load it the next time you start the plugin.

Sources: [plugins/tenet/ui/palette.py:121-194]()

## Theme Hints System

Tenet includes a theme hints system that automatically selects an appropriate built-in theme based on your disassembler's UI theme (light or dark).

```mermaid
flowchart TD
    ThemeLoad["Theme Loading Process"] --> PreferredTheme{"Load User Preferred Theme?"}
    PreferredTheme -->|"Yes"| LoadUser["Load User's Preferred Theme"]
    PreferredTheme -->|"No"| CheckHints["Check UI Theme Hints"]
    
    CheckHints --> QtHint["Get Qt Widget Hint"]
    CheckHints --> DisasHint["Get Disassembler Background Hint"]
    
    QtHint --> CompareHints{"Do Hints Match?"}
    DisasHint --> CompareHints
    
    CompareHints -->|"Yes"| LoadMatching["Load Matching Theme (light/dark)"]
    CompareHints -->|"No"| LoadDefault["Load Default Dark Theme"]
    
    LoadUser --> ApplyTheme["Apply Theme to UI"]
    LoadMatching --> ApplyTheme
    LoadDefault --> ApplyTheme
```

The hints system:
1. Checks the background color of the disassembler view
2. Examines the palette of Qt widgets
3. Determines whether to use a light or dark theme
4. Selects the appropriate built-in theme

This ensures that Tenet's UI integrates well with your disassembler's appearance even without a custom theme.

Sources: [plugins/tenet/ui/palette.py:293-316](), [plugins/tenet/ui/palette.py:482-561]()

## Advanced: Extending the Theme System

For advanced users who want to extend the theme system, you can:

1. Add new color definitions to your theme
2. Reference these colors in custom UI components
3. Subscribe to theme change events to update your components

Theme change callbacks can be registered using the `theme_changed` method of the `PluginPalette` class:

```python
# Example of registering a theme change callback
palette.theme_changed(my_component.update_colors)
```

Sources: [plugins/tenet/ui/palette.py:78-88]()

## Conclusion

Creating custom themes for Tenet allows you to personalize the plugin's appearance to match your preferences or integrate better with your disassembler theme. By following the structure and requirements outlined in this document, you can create themes that enhance your experience with Tenet.

For more information about the Tenet UI components that use these themes, see [User Interface](#3) and its sub-pages.