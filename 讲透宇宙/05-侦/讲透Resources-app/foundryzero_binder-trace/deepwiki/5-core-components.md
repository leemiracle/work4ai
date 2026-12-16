<!-- source: DeepWiki mcp.deepwiki.com · repo foundryzero/binder-trace · page 5 Core Components · fetched 2026-11-16 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binder_trace/binder_trace/__main__.py](binder_trace/binder_trace/__main__.py)
- [binder_trace/binder_trace/generator.py](binder_trace/binder_trace/generator.py)
- [binder_trace/binder_trace/parsing.py](binder_trace/binder_trace/parsing.py)

</details>



## Purpose and Scope

This document provides an overview of the core functional components that comprise the binder-trace tracing pipeline. These components work together to intercept, transmit, parse, and display Android Binder IPC transactions.

The components covered here include:
- CLI Entry Point: command-line interface and initialization
- Frida Injection System: process attachment and JavaScript hook management
- Binder Interception Hook: device-side native hooking
- Parsing Engine: high-level parsing orchestration
- Parcel Deserialization: low-level binary parcel reading
- Data Structures: in-memory representation of parsed transactions

For information about structure definitions and Android version compatibility, see [Structure Definition System](#6). For TUI display and filtering, see [Configuration and Filtering](#3.1). For development setup and code organization, see [Development Guide](#8).

## Component Overview

The following table summarizes the core components and their primary responsibilities:

| Component | Primary Class/Module | Key Responsibility | Output |
|-----------|---------------------|-------------------|--------|
| CLI Entry Point | `__main__.py::main()` | Parse arguments, initialize components, orchestrate startup | `FridaInjector` instance |
| Frida Injection System | `FridaInjector` | Attach to process, inject JavaScript, route messages | Message queue, block queue |
| Binder Interception Hook | `interceptbinder.js` | Hook native Binder functions, extract raw parcel bytes | Frida messages with raw data |
| Parsing Engine | `parsing.py::on_message()` | Orchestrate parcel parsing, handle TRANSACT/REPLY | `Block` objects |
| Parcel Deserialization | `ParcelParser` | Read typed data from raw bytes, handle alignment | `Field` objects |
| Data Structures | `parsedParcel.py` | Represent parsed transactions in memory | `Block`, `Field`, `FieldData` |

## Component Architecture

### System Component Interaction

```mermaid
graph TB
    subgraph "CLI Layer [__main__.py]"
        main["main()"]
        setupArgParser["setupArgParser()"]
        args["Parsed Arguments"]
    end
    
    subgraph "Injection Layer [generator.py]"
        FridaInjector["FridaInjector"]
        start["FridaInjector.start()"]
        message_handler["_message_handler()"]
        message_queue["message_queue: Queue[str]"]
        block_queue["block_queue: Queue[Block]"]
        script["frida.Script"]
    end
    
    subgraph "Device Layer [js/interceptbinder.js]"
        init["init()"]
        transact_hook["IPCThreadState::transact hook"]
        send_message["send() with raw data"]
    end
    
    subgraph "Parsing Layer [parsing.py]"
        on_message["on_message()"]
        on_message_in["on_message_in()"]
        on_message_out["on_message_out()"]
        parse["parse()"]
    end
    
    subgraph "Deserialization Layer [parcel.py]"
        ParcelParser["ParcelParser"]
        read_methods["read_*() methods"]
        parse_field["parse_field()"]
    end
    
    subgraph "Structure Layer [structure.py]"
        StructureStore["StructureStore"]
        get_interface["get_interface()"]
    end
    
    subgraph "Data Layer [parsedParcel.py]"
        Block["Block"]
        Field["Field"]
        Direction["Direction enum"]
        FieldData["FieldData"]
    end
    
    main --> setupArgParser
    setupArgParser --> args
    args --> FridaInjector
    FridaInjector --> start
    start --> script
    script --> init
    script --> message_handler
    init --> transact_hook
    transact_hook --> send_message
    send_message --> message_handler
    message_handler --> on_message
    on_message --> on_message_in
    on_message --> on_message_out
    on_message_in --> ParcelParser
    on_message_out --> ParcelParser
    on_message_in --> parse
    on_message_out --> parse
    parse --> parse_field
    parse_field --> read_methods
    ParcelParser --> StructureStore
    parse --> StructureStore
    StructureStore --> get_interface
    on_message --> Block
    parse_field --> Field
    Block --> block_queue
    Block --> Direction
    Field --> FieldData
```

**Diagram: Core Component Interaction and Call Flow**

This diagram maps the actual code entities involved in the tracing pipeline. Solid arrows represent direct function calls or object creation; the flow proceeds top-to-bottom from CLI initialization through to Block creation.

Sources: [binder_trace/binder_trace/__main__.py:1-115](), [binder_trace/binder_trace/generator.py:1-121](), [binder_trace/binder_trace/parsing.py:1-349]()

### Data Transformation Pipeline

```mermaid
flowchart LR
    subgraph Device["Android Device"]
        A1["Binder Transaction<br/>(Native Code)"]
        A2["IPCThreadState::transact<br/>Hooked"]
        A3["Parcel* object<br/>(C++ struct)"]
        A4["Raw bytes extracted"]
    end
    
    subgraph Transport["Frida Channel"]
        B1["message payload<br/>+ data buffer"]
        B2["FridaInjector._message_handler"]
    end
    
    subgraph Orchestration["parsing.py"]
        C1["on_message()"]
        C2["ParcelParser(struct_store, data)"]
        C3["on_message_in() or<br/>on_message_out()"]
        C4["parse() recursion"]
    end
    
    subgraph Deserialization["parcel.py"]
        D1["ParcelParser instance"]
        D2["read_interface_token()"]
        D3["readParcelable()"]
        D4["read_*() primitives"]
        D5["parse_field()"]
    end
    
    subgraph Output["parsedParcel.py"]
        E1["Field objects"]
        E2["Block object"]
        E3["block_queue.put()"]
    end
    
    A1 --> A2
    A2 --> A3
    A3 --> A4
    A4 --> B1
    B1 --> B2
    B2 --> C1
    C1 --> C2
    C2 --> D1
    C1 --> C3
    C3 --> C4
    C4 --> D5
    D5 --> D2
    D5 --> D3
    D5 --> D4
    D5 --> E1
    C3 --> E2
    E1 --> E2
    E2 --> E3
```

**Diagram: Data Transformation Through the Pipeline**

This diagram shows how raw Binder transaction data is progressively transformed from native C++ structures into Python `Block` objects. Each stage corresponds to a specific module or class that performs the transformation.

Sources: [binder_trace/binder_trace/generator.py:95-104](), [binder_trace/binder_trace/parsing.py:26-66]()

## Component Responsibilities

### CLI Entry Point

The CLI entry point in [binder_trace/binder_trace/__main__.py]() serves as the application bootstrap. It performs the following functions:

1. **Argument Parsing** ([__main__.py:20-65]()):
   - Defines mutually exclusive `-p/--pid` and `-n/--name` options
   - Requires Android version selection via `-a/--android-version`
   - Supports optional structure path override via `-s/--structpath`
   - Handles optional configuration file via `-c/--config`
   - Manages spawn mode via `--spawn` flag

2. **Structure Path Resolution** ([__main__.py:73-88]()):
   - Maps Android version strings to struct directory names
   - Constructs default path: `binder_trace/structs/android-X.X.X_rXX/`
   - Validates structure path existence

3. **Component Initialization** ([__main__.py:96-99]()):
   - Instantiates `FridaInjector` with validated parameters
   - Starts injection thread
   - Launches TUI with block queue reference

4. **Lifecycle Management** ([__main__.py:101-110]()):
   - Catches exceptions and logs errors
   - Handles keyboard interrupts gracefully
   - Ensures `FridaInjector.stop()` is called in finally block

Sources: [binder_trace/binder_trace/__main__.py:1-115]()

### Frida Injection System

The `FridaInjector` class in [binder_trace/binder_trace/generator.py]() manages the Frida instrumentation lifecycle:

1. **Initialization** ([generator.py:26-56]()):
   - Loads JavaScript hook from `SCRIPT_FILE = "js/interceptbinder.js"`
   - Connects to device via `frida.get_usb_device()` or `frida.get_device(device_name)`
   - Initializes `StructureStore` with provided struct path
   - Creates `message_queue: Queue[str]` and `block_queue: Queue[Block]`

2. **Process Attachment** ([generator.py:58-70]()):
   - Attempts `self.device.attach(process_identifier)` first
   - Falls back to `self.device.spawn()` if `spawn_process=True` and process not found
   - Raises `ProcessNotFoundError` if neither succeeds

3. **Script Injection** ([generator.py:72-78]()):
   - Creates script via `self.session.create_script(script_content)`
   - Registers `_message_handler` callback via `script.on("message", ...)`
   - Loads script in separate thread via `_start()`
   - Calls `script.exports.init()` with Android version

4. **Message Routing** ([generator.py:95-103]()):
   - Receives messages from JavaScript via `_message_handler(message, data)`
   - Checks `self.recording` flag for pause/unpause functionality
   - Invokes `parsing.on_message(self.struct_store, message, data, self.android_version)`
   - Enqueues resulting `Block` objects to `block_queue`

5. **Lifecycle Control** ([generator.py:80-93]()):
   - `stop()` sets `_stop_event` and joins handler thread
   - `pause_unpause()` toggles `self.recording` flag
   - Detaches session and unloads script on cleanup

Sources: [binder_trace/binder_trace/generator.py:1-121]()

### Binder Interception Hook

The JavaScript component `js/interceptbinder.js` (referenced but not shown in provided files) performs device-side interception:

1. **Native Function Hooking**:
   - Locates `IPCThreadState::transact` symbol in `libbinder.so`
   - Intercepts calls to capture Parcel objects before transmission

2. **Data Extraction**:
   - Reads raw bytes from native Parcel C++ structure
   - Extracts metadata (transaction code, interface descriptor)
   - Distinguishes TRANSACT vs REPLY messages

3. **Host Communication**:
   - Sends messages via `send(payload, data)` where:
     - `payload` contains metadata dict with `type`, `code`, `descriptor`
     - `data` contains raw parcel bytes as ArrayBuffer

The JavaScript hook is loaded via `FridaInjector.script.load()` and initialized via `script.exports.init()` with Android version information.

Sources: [binder_trace/binder_trace/generator.py:24](), [binder_trace/binder_trace/generator.py:111]()

### Parsing Engine

The parsing engine in [binder_trace/binder_trace/parsing.py]() orchestrates high-level parcel interpretation:

1. **Message Dispatching** ([parsing.py:26-65]()):
   - `on_message(struct_store, message, data, android_version)` entry point
   - Increments global `frameNumber` counter
   - Routes to `on_message_in()` for TRANSACT messages
   - Routes to `on_message_out()` for REPLY messages
   - Returns `Block` object or `None`

2. **TRANSACT Parsing** ([parsing.py:112-156]()):
   - Reads interface token via `parcel.read_interface_token()`
   - Extracts descriptor string from token
   - Looks up interface via `struct_store.get_interface(descriptor)`
   - Retrieves call definition via `get_call(interface, code)`
   - Invokes `read_interface_input(call, parcel, root_field)`
   - Constructs `Block` with `Direction.IN`

3. **REPLY Parsing** ([parsing.py:68-109]()):
   - Receives descriptor from message metadata
   - Looks up interface and call definition
   - Invokes `read_interface_output(call, parcel, root_field)`
   - Constructs `Block` with `Direction.OUT`

4. **Recursive Field Parsing** ([parsing.py:276-307]()):
   - `parse(definition, parcel, parent)` recursively processes field definitions
   - Handles special definition types:
     - `__parcelType`: Parcelable or ParcelableVector
     - `__type`: Generic List<T>
     - `__repeated`: Loop based on backreference count
     - `__conditional`: Parse only if backreference is truthy
     - Otherwise: Simple value definition
   - Delegates to appropriate parsing helper functions

5. **Field Type Handlers**:
   - `parse_parcel_type()` ([parsing.py:159-179]()): Parcelable objects
   - `parse_generic_type()` ([parsing.py:182-193]()): Generic lists
   - `parse_repeated_value()` ([parsing.py:247-273]()): Repeated fields
   - `parse_conditional()` ([parsing.py:214-244]()): Conditional fields
   - `parse_value_from_definition()` ([parsing.py:196-211]()): Primitive values

6. **Error Handling**:
   - Catches `FileNotFoundError` for missing structure definitions
   - Sets `block.unsupported_call = True` for unsupported interfaces
   - Catches generic exceptions and logs to `parsing_log`
   - Stores errors in `block.errors` field

Sources: [binder_trace/binder_trace/parsing.py:1-349]()

### Parcel Deserialization

The `ParcelParser` class (imported from `parcel.py`, not shown in provided files) handles low-level binary deserialization:

1. **Initialization**:
   - Constructed with `ParcelParser(struct_store, data, android_version)`
   - Maintains position cursor `pos` for sequential reading
   - References `StructureStore` for type lookups

2. **Primitive Readers**:
   - Methods like `readInt32()`, `readFloat()`, `readString()`, etc.
   - Handle data alignment requirements
   - Advance `pos` cursor appropriately

3. **Complex Type Readers**:
   - `read_interface_token()`: Reads Binder interface token structure
   - `readParcelable(parcelType)`: Deserializes Parcelable by type name
   - `readParcelableVector(parcelType)`: Deserializes arrays of Parcelables
   - `readList()`: Deserializes generic lists

4. **Field Construction**:
   - `parse_field(name, type_hint, reader, parent)`: Creates `Field` objects
   - Executes reader function and captures result
   - Records byte position range in `FieldData`
   - Adds field to parent's content list

5. **Structure Store Integration**:
   - Queries structure definitions during parcelable parsing
   - Looks up field types and nested structures
   - Handles version-specific type variations

The `ParcelParser` is instantiated per message in `on_message()` at [parsing.py:50]().

Sources: [binder_trace/binder_trace/parsing.py:50](), [binder_trace/binder_trace/parsing.py:125](), [binder_trace/binder_trace/parsing.py:176-178]()

### Data Structures

The data structures in `parsedParcel.py` (imported but not shown) represent parsed transactions:

1. **`Block` Class**:
   - Represents a complete Binder transaction (TRANSACT or REPLY)
   - Constructor signature: `Block(data, interface, method, code, oneway, direction, root_field)`
   - Fields include:
     - `data`: Raw parcel bytes
     - `interface`: Interface descriptor string
     - `method`: Method name from structure definition
     - `code`: Numeric transaction code
     - `oneway`: Boolean indicating one-way call
     - `direction`: `Direction.IN` or `Direction.OUT`
     - `root_field`: Root `Field` containing parsed tree
     - `errors`: Exception object if parsing failed
     - `unsupported_call`: Boolean for missing structure support

2. **`Field` Class**:
   - Represents a single parsed field or field group
   - Contains:
     - `name`: Field name string
     - `content`: Parsed value (primitive, list of Fields, or special object)
     - `type_hint`: Optional type information string
     - `position`: `FieldData` with byte range
     - `parent`: Reference to parent Field
   - Methods:
     - `walk_back_to(name)`: Search ancestors for named field
     - `empty()`: Factory for empty placeholder fields

3. **`Direction` Enum**:
   - `Direction.IN`: TRANSACT message (input to interface method)
   - `Direction.OUT`: REPLY message (output from interface method)

4. **`FieldData` Class**:
   - Stores byte position information
   - Fields: `start` and `end` byte offsets

These structures are created during parsing and enqueued to `FridaInjector.block_queue` for consumption by the TUI.

Sources: [binder_trace/binder_trace/parsing.py:11](), [binder_trace/binder_trace/parsing.py:79-88](), [binder_trace/binder_trace/parsing.py:131-139](), [binder_trace/binder_trace/generator.py:44]()

## Component Lifecycle

The following diagram illustrates the temporal lifecycle of core components from application startup to shutdown:

```mermaid
sequenceDiagram
    participant User
    participant main as __main__.main()
    participant Injector as FridaInjector
    participant Script as frida.Script
    participant JSHook as interceptbinder.js
    participant Parser as parsing.on_message()
    participant Queue as block_queue
    participant TUI as tui.interface
    
    User->>main: binder-trace -p 1234 -a 11
    main->>main: setupArgParser()
    main->>main: Resolve struct_path
    main->>Injector: FridaInjector(args)
    Injector->>Injector: Load StructureStore
    Injector->>Injector: Load interceptbinder.js
    main->>Injector: start()
    Injector->>Script: session.create_script()
    Injector->>Script: script.on("message", handler)
    Injector->>Script: script.load()
    Script->>JSHook: Initialize in target process
    Injector->>Script: exports.init(version=11)
    JSHook->>JSHook: Hook IPCThreadState::transact
    main->>TUI: start_ui(block_queue)
    
    loop Binder Transactions
        JSHook->>Script: send(payload, data)
        Script->>Injector: _message_handler(message, data)
        Injector->>Parser: on_message(struct_store, msg, data)
        Parser->>Parser: Dispatch to on_message_in/out
        Parser->>Parser: Recursive parse()
        Parser-->>Injector: Return Block
        Injector->>Queue: block_queue.put(block)
        Queue->>TUI: Display Block
    end
    
    User->>TUI: Quit
    TUI-->>main: Return from start_ui()
    main->>Injector: stop()
    Injector->>Script: session.detach()
    Injector->>Injector: Join handler thread
    main->>main: Exit
```

**Diagram: Component Lifecycle and Message Flow**

This sequence diagram shows the temporal ordering of component initialization, the message processing loop, and cleanup. The `block_queue` acts as the producer-consumer boundary between the parsing thread and the TUI thread.

Sources: [binder_trace/binder_trace/__main__.py:96-110](), [binder_trace/binder_trace/generator.py:58-121](), [binder_trace/binder_trace/generator.py:95-103]()

## Key Design Patterns

### Producer-Consumer Pattern

The system uses queues to decouple components:

| Queue | Producer | Consumer | Data Type |
|-------|----------|----------|-----------|
| `message_queue` | `FridaInjector` | (Unused in provided code) | `str` |
| `block_queue` | `parsing.on_message()` | TUI display | `Block` |

The `block_queue` is created in `FridaInjector.__init__()` at [generator.py:44]() and passed to the TUI at [__main__.py:99]().

### Recursive Descent Parsing

The `parse()` function implements recursive descent parsing:
- Each structure definition is recursively decomposed
- Special cases (`__parcelType`, `__repeated`, `__conditional`) dispatch to specialized handlers
- The recursion builds a tree of `Field` objects rooted at `block.root_field`

See [parsing.py:276-307]() for the main dispatch logic.

### Callback-Based Message Handling

Frida uses callback-based message delivery:
- JavaScript calls `send(payload, data)` on device
- Python callback `_message_handler(message, data)` receives messages
- Synchronous callback invokes parsing immediately
- Parsed blocks are enqueued for asynchronous TUI consumption

The callback is registered at [generator.py:73]() and implemented at [generator.py:95-103]().

### Error Isolation

Errors are isolated to individual message processing:
- `try/except` wrapper in `_message_handler()` at [generator.py:95-103]()
- Errors logged but don't crash the injection thread
- Malformed blocks can be enqueued with `errors` field set
- TUI can display partial/failed parses

## Thread Architecture

```mermaid
graph TB
    subgraph "Main Thread"
        CLI["CLI Initialization"]
        TUI["TUI Event Loop<br/>(blocks on user input)"]
    end
    
    subgraph "Injector Thread (_handler_process)"
        ScriptLoad["script.load()"]
        StopWait["_stop_event.wait()"]
        Detach["session.detach()"]
    end
    
    subgraph "Frida Internal Threads"
        MessageDispatch["Message Dispatch Thread"]
        CallbackExec["_message_handler() Execution"]
        ParsingExec["parsing.on_message() Execution"]
    end
    
    CLI --> TUI
    CLI --> ScriptLoad
    ScriptLoad --> StopWait
    StopWait --> Detach
    TUI -.->|"pause_unpause()"| CallbackExec
    MessageDispatch --> CallbackExec
    CallbackExec --> ParsingExec
    ParsingExec -.->|"block_queue.put()"| TUI
```

**Diagram: Thread Architecture**

The system uses multiple threads:
- **Main thread**: Runs TUI event loop, blocks on user input
- **Injector thread**: Manages Frida script lifecycle, waits on stop event
- **Frida internal threads**: Dispatch messages from device, execute Python callbacks

Thread synchronization occurs via:
- `threading.Event` for `_stop_event` at [generator.py:39]()
- `queue.Queue` for `block_queue` (thread-safe) at [generator.py:44]()
- `self.recording` flag for pause control (no explicit locking, simple boolean toggle)

Sources: [binder_trace/binder_trace/generator.py:39-48](), [binder_trace/binder_trace/generator.py:76-77](), [binder_trace/binder_trace/generator.py:114-115]()

---

For detailed information about each component, see the respective subsections:
- [CLI Entry Point](#5.1) - Command-line interface and argument parsing
- [Frida Injection System](#5.2) - Process attachment and hook management
- [Binder Interception Hook](#5.3) - JavaScript hooking implementation
- [Parsing Engine](#5.4) - Message parsing orchestration
- [Parcel Deserialization](#5.5) - Binary data reading
- [Data Structures](#5.6) - Block and Field classes

---

