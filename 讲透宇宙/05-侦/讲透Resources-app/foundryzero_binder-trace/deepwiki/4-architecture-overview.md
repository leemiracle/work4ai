<!-- source: DeepWiki mcp.deepwiki.com · repo foundryzero/binder-trace · page 4 Architecture Overview · fetched 2026-11-16 -->

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binder_trace/binder_trace/__main__.py](binder_trace/binder_trace/__main__.py)
- [binder_trace/binder_trace/generator.py](binder_trace/binder_trace/generator.py)
- [binder_trace/binder_trace/js/interceptbinder.js](binder_trace/binder_trace/js/interceptbinder.js)
- [binder_trace/binder_trace/parcel.py](binder_trace/binder_trace/parcel.py)
- [binder_trace/binder_trace/parsing.py](binder_trace/binder_trace/parsing.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of binder-trace's architecture, explaining how components are organized, how they interact, and how data flows through the system from Binder interception on an Android device to parsed output in the terminal UI.

For detailed information about specific components, see:
- CLI argument parsing and initialization: [#5.1](#5.1)
- Frida injection mechanics: [#5.2](#5.2)
- JavaScript hooking implementation: [#5.3](#5.3)
- Parsing engine details: [#5.4](#5.4)
- Parcel deserialization logic: [#5.5](#5.5)
- Structure definition system: [#6](#6)

## System Boundaries

binder-trace operates across two distinct environments connected via Frida's client-server architecture:

| Environment | Components | Runtime |
|-------------|------------|---------|
| **Host Machine** | Python application, Frida client library | CPython 3.9-3.13 |
| **Android Device** | frida-server, JavaScript hook, target process | Android 9-14 |

The host machine runs the complete Python application including the CLI, parsing engine, structure store, and terminal UI. The Android device runs frida-server as a root process, which injects the JavaScript hook into the target process to intercept Binder IPC calls.

**Sources:** [binder_trace/binder_trace/__main__.py:1-115](), [binder_trace/binder_trace/generator.py:1-121]()

## High-Level Architecture

```mermaid
graph TB
    subgraph HostMachine["Host Machine"]
        MainPy["__main__.py<br/>setupArgParser()<br/>main()"]
        GeneratorPy["generator.py<br/>FridaInjector"]
        ParsingPy["parsing.py<br/>on_message()"]
        ParcelPy["parcel.py<br/>ParcelParser"]
        StructureStore["StructureStore<br/>get_interface()<br/>get_struct()"]
        BlockQueue["queue.Queue[Block]"]
        TUI["TUI Interface"]
    end
    
    subgraph AndroidDevice["Android Device"]
        FridaServer["frida-server<br/>(root process)"]
        JSHook["interceptbinder.js<br/>Interceptor.attach()"]
        TargetProc["Target Process<br/>(attached/spawned)"]
        BinderIPC["Binder IPC<br/>IPCThreadState::transact()"]
    end
    
    MainPy -->|"instantiates"| GeneratorPy
    MainPy -->|"passes block_queue"| TUI
    GeneratorPy -->|"frida.attach()/spawn()"| FridaServer
    FridaServer -->|"injects"| JSHook
    JSHook -->|"hooks"| BinderIPC
    BinderIPC <-->|"transactions"| TargetProc
    JSHook -->|"send(message, data)"| FridaServer
    FridaServer -->|"TCP"| GeneratorPy
    GeneratorPy -->|"_message_handler()"| ParsingPy
    ParsingPy -->|"ParcelParser(data)"| ParcelPy
    ParcelPy -->|"get_interface()"| StructureStore
    ParsingPy -->|"Block objects"| BlockQueue
    BlockQueue -->|"consumed by"| TUI
```

**Diagram: Overall System Architecture with Code Entity Mapping**

The architecture follows a pipeline pattern where raw Binder transaction data flows from device-side interception through Frida's transport layer to host-side parsing and ultimately to the terminal UI. The `FridaInjector` class orchestrates the entire process, managing both the Frida session lifecycle and the parsing pipeline.

**Sources:** [binder_trace/binder_trace/__main__.py:96-99](), [binder_trace/binder_trace/generator.py:21-121](), [binder_trace/binder_trace/parsing.py:26-66]()

## Component Responsibilities

### Host-Side Components

#### `__main__.py` - Application Entry Point
- Defines `setupArgParser()` to configure CLI arguments [binder_trace/binder_trace/__main__.py:20-65]()
- Maps Android version strings to struct directory names [binder_trace/binder_trace/__main__.py:73-84]()
- Instantiates `FridaInjector` with process identifier and struct path [binder_trace/binder_trace/__main__.py:97]()
- Launches TUI via `binder_trace.tui.interface.start_ui()` [binder_trace/binder_trace/__main__.py:99]()

#### `generator.py` - Frida Orchestration
- `FridaInjector` class manages the complete Frida lifecycle
- Maintains two queues: `message_queue` (unused) and `block_queue` for parsed blocks [binder_trace/binder_trace/generator.py:43-44]()
- Loads JavaScript from `js/interceptbinder.js` [binder_trace/binder_trace/generator.py:24]()
- Implements `_message_handler()` to receive raw messages and invoke `parsing.on_message()` [binder_trace/binder_trace/generator.py:95-103]()
- Supports both attach and spawn modes for process targeting [binder_trace/binder_trace/generator.py:62-70]()

#### `parsing.py` - Message Orchestration
- `on_message()` is the entry point for all intercepted messages [binder_trace/binder_trace/parsing.py:26-65]()
- Routes to `on_message_in()` for TRANSACT or `on_message_out()` for REPLY [binder_trace/binder_trace/parsing.py:55-60]()
- Instantiates `ParcelParser` for each message [binder_trace/binder_trace/parsing.py:50]()
- Creates `Block` objects containing parsed field trees [binder_trace/binder_trace/parsing.py:80-88]()
- Implements `parse()` function to recursively parse structure definitions [binder_trace/binder_trace/parsing.py:276-306]()

#### `parcel.py` - Binary Deserialization
- `ParcelParser` class reads typed data from raw byte buffers
- Maintains read position with `pos` field and provides `add()`, `align4()`, `align8()` methods [binder_trace/binder_trace/parcel.py:36-89]()
- Implements readers for primitives: `readInt32()`, `readString16()`, `readBool()`, etc. [binder_trace/binder_trace/parcel.py:96-255]()
- Implements complex readers: `readParcelable()`, `readBundle()`, `readArrayMap()` [binder_trace/binder_trace/parcel.py:427-713]()
- Depends on `StructureStore` via `self.struct_store` for type definitions [binder_trace/binder_trace/parcel.py:34]()

#### `StructureStore` - Type Definition Repository
- Loads Android version-specific structure files from disk
- Provides `get_interface()` to retrieve AIDL interface definitions
- Provides `get_struct()` to retrieve Parcelable structure definitions
- Integrates with override system for complex types

**Sources:** [binder_trace/binder_trace/__main__.py:1-115](), [binder_trace/binder_trace/generator.py:21-121](), [binder_trace/binder_trace/parsing.py:1-349](), [binder_trace/binder_trace/parcel.py:24-757]()

### Device-Side Components

#### `interceptbinder.js` - Native Interception
- Hooks `IPCThreadState::transact()` in `libbinder.so` [binder_trace/binder_trace/js/interceptbinder.js:205]()
- Defines native structure accessors: `binder_write_read()`, `interface_token()`, `parcel()` [binder_trace/binder_trace/js/interceptbinder.js:103-170]()
- Extracts transaction code from arguments [binder_trace/binder_trace/js/interceptbinder.js:210-224]()
- Sends raw parcel bytes via `send()` with metadata [binder_trace/binder_trace/js/interceptbinder.js:177]()
- Handles architecture differences (32-bit vs 64-bit) in parcel structure [binder_trace/binder_trace/js/interceptbinder.js:139-169]()

**Sources:** [binder_trace/binder_trace/js/interceptbinder.js:1-249]()

## Data Flow Pipeline

```mermaid
flowchart TD
    A1["Binder Transaction<br/>IPCThreadState::transact()"]
    A2["Interceptor.attach()<br/>onEnter/onLeave"]
    A3["parcel(args[3])<br/>interface_token()"]
    A4["send(metadata, data)"]
    
    B1["frida-server<br/>message transport"]
    
    C1["FridaInjector<br/>._message_handler()"]
    C2["parsing.on_message()<br/>(struct_store, message, data)"]
    C3["on_message_in() or<br/>on_message_out()"]
    C4["ParcelParser(struct_store, data)"]
    C5["parse_field()<br/>readInt32(), readString16(), etc."]
    C6["StructureStore<br/>.get_interface()"]
    C7["Block(interface, method, fields)"]
    
    D1["block_queue.put(block)"]
    D2["TUI.start_ui()"]
    
    A1 --> A2
    A2 --> A3
    A3 --> A4
    A4 --> B1
    B1 --> C1
    C1 --> C2
    C2 --> C3
    C3 --> C4
    C4 --> C5
    C5 --> C6
    C6 --> C5
    C5 --> C7
    C7 --> D1
    D1 --> D2
```

**Diagram: Data Flow Through Code Entities**

The pipeline operates in five stages:

1. **Interception**: JavaScript hook captures native Binder calls
2. **Transport**: Frida server transmits raw bytes to host
3. **Orchestration**: `parsing.on_message()` routes messages by type
4. **Deserialization**: `ParcelParser` reads typed fields using `StructureStore`
5. **Output**: `Block` objects placed in queue for TUI consumption

**Sources:** [binder_trace/binder_trace/js/interceptbinder.js:205-248](), [binder_trace/binder_trace/generator.py:95-103](), [binder_trace/binder_trace/parsing.py:26-66]()

## Message Flow: TRANSACT vs REPLY

binder-trace handles two distinct message types with different parsing paths:

### TRANSACT Messages (Device → Service)

```mermaid
flowchart LR
    JS["interceptbinder.js<br/>onEnter"]
    Meta["metadata = {<br/>type: 'TRANSACT',<br/>code: args[2]<br/>}"]
    Data["data = p.data<br/>(raw parcel bytes)"]
    OMI["parsing.on_message_in()"]
    Token["parse_field()<br/>'interface-token'"]
    Desc["extract descriptor<br/>from token"]
    GetInt["struct_store<br/>.get_interface(descriptor)"]
    Parse["read_interface_input()"]
    
    JS --> Meta
    JS --> Data
    Meta --> OMI
    Data --> OMI
    OMI --> Token
    Token --> Desc
    Desc --> GetInt
    GetInt --> Parse
```

**Diagram: TRANSACT Message Processing**

TRANSACT messages begin with an interface token that identifies the target service [binder_trace/binder_trace/parcel.py:256-268](). The token contains the interface descriptor string, which `parsing.on_message_in()` uses to look up the interface definition and determine how to parse subsequent fields [binder_trace/binder_trace/parsing.py:124-129]().

**Sources:** [binder_trace/binder_trace/parsing.py:112-156](), [binder_trace/binder_trace/parcel.py:256-268]()

### REPLY Messages (Service → Device)

```mermaid
flowchart LR
    JS["interceptbinder.js<br/>onLeave"]
    Meta["metadata = {<br/>type: 'REPLY',<br/>code: this.code,<br/>descriptor: this.descriptor<br/>}"]
    Data["data = this.reply.data"]
    OMO["parsing.on_message_out()"]
    GetInt["struct_store<br/>.get_interface(descriptor)"]
    GetCall["get_call(interface, code)"]
    Parse["read_interface_output()"]
    
    JS --> Meta
    JS --> Data
    Meta --> OMO
    Data --> OMO
    OMO --> GetInt
    GetInt --> GetCall
    GetCall --> Parse
```

**Diagram: REPLY Message Processing**

REPLY messages do not contain an interface token. The JavaScript hook captures the descriptor from the original TRANSACT and passes it in the metadata [binder_trace/binder_trace/js/interceptbinder.js:230-242](). The parsing engine uses both descriptor and code to locate the correct method definition [binder_trace/binder_trace/parsing.py:76-78]().

**Sources:** [binder_trace/binder_trace/parsing.py:68-109](), [binder_trace/binder_trace/js/interceptbinder.js:236-243]()

## Component Interaction Patterns

### Structure Store Integration

```mermaid
graph TB
    subgraph Initialization["Initialization Phase"]
        Main["__main__.main()"]
        StructPath["struct_path =<br/>structs/android-X.X.X_rXX"]
        Injector["FridaInjector(struct_path)"]
        Store["StructureStore(struct_path)"]
    end
    
    subgraph Runtime["Runtime Phase"]
        Parser["ParcelParser(struct_store)"]
        GetInt["struct_store.get_interface()<br/>returns interface definition"]
        GetStruct["struct_store.get_struct()<br/>returns parcelable definition"]
        ReadParc["readParcelable()<br/>uses definition"]
    end
    
    Main --> StructPath
    StructPath --> Injector
    Injector --> Store
    Store --> Parser
    Parser --> GetInt
    Parser --> GetStruct
    GetInt --> ReadParc
    GetStruct --> ReadParc
```

**Diagram: StructureStore Lifecycle and Usage**

The `StructureStore` is instantiated once during `FridaInjector` initialization with the Android version-specific struct path [binder_trace/binder_trace/generator.py:46](). It is then passed to each `ParcelParser` instance, which queries it repeatedly during parsing to resolve type definitions [binder_trace/binder_trace/parcel.py:27-34](), [binder_trace/binder_trace/parcel.py:446]().

**Sources:** [binder_trace/binder_trace/__main__.py:82-97](), [binder_trace/binder_trace/generator.py:46](), [binder_trace/binder_trace/parcel.py:27-37]()

### Field Tree Construction

The parsing process builds a hierarchical tree of `Field` objects:

| Class | Purpose | Key Attributes |
|-------|---------|----------------|
| `Block` | Root container for one transaction/reply | `interface`, `method`, `code`, `direction`, `root_field` |
| `Field` | Single parsed value or container | `name`, `content`, `type_name`, `position`, `parent` |
| `FieldData` | Byte offset tracking | `start_offset`, `end_offset` |

The `ParcelParser.parse_field()` method creates `Field` objects and automatically links them to their parent [binder_trace/binder_trace/parcel.py:39-64]():

```python
def parse_field(self, name, type_name, read_func, parent=None):
    field = Field(name, [], type_name, None, parent)
    if parent:
        parent.content.append(field)
    start = self.pos
    read_func(field)
    end = self.pos
    field.position = FieldData(start, end)
    return field
```

**Sources:** [binder_trace/binder_trace/parcel.py:39-64](), [binder_trace/binder_trace/parsedParcel.py]()

### Override System Integration

The override system provides escape hatches for complex Parcelable types:

```mermaid
flowchart TD
    ReadParc["ParcelParser<br/>.readParcelable(name)"]
    CheckOvr["overrides<br/>.parcelableHasOverride(name)"]
    DoOvr["overrides<br/>.parcelableOverride(parser, name)"]
    GetStruct["struct_store<br/>.get_struct(name)"]
    ReadDef["_read_parcelable()<br/>(use definition)"]
    
    ReadParc --> CheckOvr
    CheckOvr -->|"True"| DoOvr
    CheckOvr -->|"False"| GetStruct
    DoOvr --> GetStruct
    GetStruct --> ReadDef
```

**Diagram: Override System Decision Flow**

Before parsing a Parcelable using structure definitions, the system checks if an override exists [binder_trace/binder_trace/parcel.py:442-443](). If present, the override function executes custom parsing logic. Overrides may partially parse and then delegate back to the structure definition system.

**Sources:** [binder_trace/binder_trace/parcel.py:427-447](), [binder_trace/binder_trace/parsing.py:172-179]()

## Threading Model

| Thread | Created By | Purpose | Key Methods |
|--------|----------|---------|-------------|
| Main Thread | Python runtime | CLI, TUI, initialization | `main()`, `start_ui()` |
| Frida Handler | `FridaInjector.start()` | Frida session management | `_start()`, waits on `_stop_event` |
| Frida Message Thread | Frida library | Receives messages from device | `_message_handler()` |

The `FridaInjector` spawns a handler thread that loads the script and waits for a stop event [binder_trace/binder_trace/generator.py:76-86](), [binder_trace/binder_trace/generator.py:105-120](). Messages from the device are delivered on a separate thread managed by the Frida library, invoking `_message_handler()` which parses and enqueues blocks [binder_trace/binder_trace/generator.py:95-103](). The main thread consumes blocks from `block_queue` in the TUI.

**Sources:** [binder_trace/binder_trace/generator.py:58-120]()

## Android Version Handling

The system maintains version-specific behavior in two places:

1. **Structure Definitions**: Separate directory per Android version
   - `structs/android9/`, `structs/android-12.1.0_r27/`, etc.
   - Selected via `-a` CLI argument [binder_trace/binder_trace/__main__.py:44-51]()

2. **Runtime Parsing Logic**: Version-aware code branches
   - Interface token parsing differs by version [binder_trace/binder_trace/parcel.py:262-267]()
   - JavaScript hook adjusts token structure [binder_trace/binder_trace/js/interceptbinder.js:122-134]()
   - Strong binder status field added in Android 10+ [binder_trace/binder_trace/parcel.py:569-570]()

The `android_version` parameter flows from CLI → `FridaInjector` → `ParcelParser` → conditional logic [binder_trace/binder_trace/__main__.py:97](), [binder_trace/binder_trace/generator.py:27](), [binder_trace/binder_trace/parcel.py:27]().

**Sources:** [binder_trace/binder_trace/__main__.py:44-51](), [binder_trace/binder_trace/parcel.py:262-267](), [binder_trace/binder_trace/js/interceptbinder.js:79-81]()

## Error Handling Strategy

The system employs layered error handling:

1. **JavaScript Layer**: Silent failures, sends partial data
   - Checks for null pointers [binder_trace/binder_trace/js/interceptbinder.js:217-221]()
   - Gracefully handles missing replies [binder_trace/binder_trace/js/interceptbinder.js:225-233]()

2. **Parsing Layer**: Catch and log exceptions, create error blocks
   - `on_message()` catches all exceptions [binder_trace/binder_trace/generator.py:101-103]()
   - Parse errors logged to `PARSING_LOG` [binder_trace/binder_trace/parsing.py:97-98]()
   - Blocks marked with `errors` and `unsupported_call` flags [binder_trace/binder_trace/parsing.py:93-94]()

3. **Deserialization Layer**: Raise `ParseError` for unrecoverable failures
   - Bounds checking prevents buffer overruns [binder_trace/binder_trace/parcel.py:211-213]()
   - Type validation on parsed fields [binder_trace/binder_trace/parcel.py:220-221]()

Errors do not halt the system; each message is processed independently. Failed parses result in incomplete `Block` objects that may still display partial data in the TUI.

**Sources:** [binder_trace/binder_trace/generator.py:101-103](), [binder_trace/binder_trace/parsing.py:92-98](), [binder_trace/binder_trace/parcel.py:211-221]()

---

