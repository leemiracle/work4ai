<!-- source: DeepWiki mcp.deepwiki.com · repo gaasedelen/tenet · page 6 Development and Extension · fetched 2026-11-16 -->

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

