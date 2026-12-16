<!-- source: DeepWiki mcp.deepwiki.com · repo demberto/PyFLP · page 1 PyFLP Overview · fetched 2026-11-16 -->

# PyFLP Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [.editorconfig](.editorconfig)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/architecture/reference.rst](docs/architecture/reference.rst)
- [docs/conf.py](docs/conf.py)
- [docs/handbook.rst](docs/handbook.rst)
- [docs/helping.rst](docs/helping.rst)
- [docs/index.rst](docs/index.rst)
- [pyflp/__init__.py](pyflp/__init__.py)
- [pyflp/_descriptors.py](pyflp/_descriptors.py)
- [pyflp/_events.py](pyflp/_events.py)
- [pyflp/_models.py](pyflp/_models.py)
- [pyflp/arrangement.py](pyflp/arrangement.py)
- [pyflp/channel.py](pyflp/channel.py)
- [pyflp/controller.py](pyflp/controller.py)
- [pyflp/exceptions.py](pyflp/exceptions.py)
- [pyflp/mixer.py](pyflp/mixer.py)
- [pyflp/pattern.py](pyflp/pattern.py)
- [pyflp/plugin.py](pyflp/plugin.py)
- [pyflp/project.py](pyflp/project.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document provides a comprehensive overview of PyFLP, an unofficial parser for FL Studio project files (.flp) and preset files (.fst). It covers the library's purpose, key features, public API, and high-level architecture. For detailed information about specific subsystems, see:

- Installation and basic usage: [Getting Started](#2)
- Internal architecture details: [Core Architecture](#3)
- Practical usage examples: [User Guide](#4)
- Development setup and contribution: [Development Guide](#5)

## What is PyFLP?

PyFLP is a Python library that parses and manipulates FL Studio project files. It provides a high-level, domain-driven API for reading and modifying FL Studio projects programmatically without requiring FL Studio itself.

**Key Capabilities:**
- Parse FL Studio project files (.flp) from versions 1.6.5 through 21+
- Read and modify project metadata, tempo, PPQ, and other settings
- Access and manipulate channels, patterns, mixer inserts, and arrangements
- Read plugin data for both VST and native FL Studio plugins
- Save modified projects back to .flp format
- Parse preset files (.fst) for channels, inserts, and plugins

**Platform Support:**
- Written in pure Python (3.8+)
- Cross-platform: Windows, macOS, Linux
- Supports CPython and PyPy implementations

Sources: [README.md:1-10](), [pyproject.toml:6-26](), [pyflp/__init__.py:14-28]()

## Public API

PyFLP exposes a simple two-function API for end users:

### Entry Points

```python
import pyflp

# Parse an FL Studio project
project = pyflp.parse("/path/to/file.flp")

# Modify the project using domain model API
project.tempo = 140
project.title = "My Song"

# Save back to file
pyflp.save(project, "/path/to/output.flp")
```

**Function: `pyflp.parse(file: Path | str) -> Project`**
- Reads binary .flp file from disk
- Parses header chunk (`FLhd`) for format, channel count, and PPQ
- Parses data chunk (`FLdt`) as event stream
- Returns fully-initialized `Project` object

**Function: `pyflp.save(project: Project, file: Path | str) -> None`**
- Serializes `Project` object back to binary format
- Rebuilds header with current metadata
- Writes event stream in correct order
- Creates valid .flp file

Sources: [pyflp/__init__.py:71-199]()

### The Project Model

The `Project` class is the root object that provides access to all subsystems:

```mermaid
graph TB
    User["User Code"]
    Parse["pyflp.parse()"]
    Save["pyflp.save()"]
    Project["Project"]
    
    Channels["ChannelRack<br/>project.channels"]
    Patterns["Patterns<br/>project.patterns"]
    Mixer["Mixer<br/>project.mixer"]
    Arrangements["Arrangements<br/>project.arrangements"]
    
    User -->|"parse('file.flp')"| Parse
    Parse -->|"returns"| Project
    
    Project -->|"contains"| Channels
    Project -->|"contains"| Patterns
    Project -->|"contains"| Mixer
    Project -->|"contains"| Arrangements
    
    User -->|"save(project, 'out.flp')"| Save
    Save -->|"serializes"| Project
```

**Diagram: Public API Surface and Project Structure**

The `Project` class exposes properties for project-level settings (`tempo`, `title`, `version`, etc.) and provides access to collection objects (`channels`, `patterns`, `mixer`, `arrangements`) that contain domain-specific models.

Sources: [pyflp/__init__.py:71-173](), [pyflp/project.py:144-270]()

## High-Level Architecture

PyFLP uses a layered architecture that separates concerns and provides multiple levels of abstraction:

```mermaid
graph TB
    subgraph Layer1["Layer 1: Public API"]
        ParseFunc["pyflp.parse()"]
        SaveFunc["pyflp.save()"]
    end
    
    subgraph Layer2["Layer 2: Domain Models"]
        Project["Project"]
        Channel["Channel<br/>Sampler, Instrument<br/>Layer, Automation"]
        Pattern["Pattern<br/>Note, Controller"]
        Mixer["Mixer<br/>Insert, Slot"]
        Arrangement["Arrangement<br/>Track, PLItem"]
        Plugin["Plugin<br/>VSTPlugin<br/>Native Plugins"]
    end
    
    subgraph Layer3["Layer 3: Descriptors"]
        EventProp["EventProp"]
        StructProp["StructProp"]
        FlagProp["FlagProp"]
        NestedProp["NestedProp"]
        PluginProp["PluginProp"]
    end
    
    subgraph Layer4["Layer 4: Event System"]
        EventTree["EventTree<br/>Mutable Views"]
        Events["Event Classes<br/>U8Event, U32Event<br/>StructEvent, ListEvent"]
    end
    
    subgraph Layer5["Layer 5: Binary Processing"]
        Construct["construct Library<br/>Binary Parsing"]
        FLPFile[".flp Binary File"]
    end
    
    ParseFunc --> Project
    Project --> EventTree
    
    Channel -.->|"uses"| EventProp
    Pattern -.->|"uses"| StructProp
    Mixer -.->|"uses"| FlagProp
    Plugin -.->|"uses"| PluginProp
    
    EventProp --> EventTree
    StructProp --> EventTree
    FlagProp --> EventTree
    NestedProp --> EventTree
    PluginProp --> EventTree
    
    EventTree --> Events
    Events --> Construct
    Construct <--> FLPFile
    
    SaveFunc --> Project
```

**Diagram: Layered Architecture Overview**

### Layer 1: Public API
Two functions (`parse()` and `save()`) provide the user-facing interface. `parse()` reads files and returns a `Project`, while `save()` serializes a `Project` back to disk.

### Layer 2: Domain Models
Object-oriented classes representing FL Studio concepts: `Project`, `Channel`, `Pattern`, `Mixer`, `Arrangement`, etc. These provide intuitive property-based access (e.g., `project.tempo`, `channel.volume`).

### Layer 3: Descriptors
Python descriptors (`EventProp`, `StructProp`, `FlagProp`, `NestedProp`, `PluginProp`) bridge models to events. They provide property access syntax while delegating to the event system for actual data storage and retrieval.

### Layer 4: Event System
The core data structure. `EventTree` provides mutable views over parsed events with parent-child relationships. Event classes (`U8Event`, `StructEvent`, etc.) represent typed binary chunks.

### Layer 5: Binary Processing
The `construct` library handles binary parsing and building. It reads the .flp file's TLV (Type-Length-Value) encoding and creates event objects.

Sources: [CHANGELOG.md:213-223](), [pyflp/__init__.py:71-173](), [pyflp/_events.py:407-602](), [pyflp/_descriptors.py:55-119]()

## Event-Based Architecture

PyFLP's core innovation is its event-based architecture. FL Studio stores project data as a stream of events, and PyFLP preserves this structure internally while providing high-level model APIs.

```mermaid
graph LR
    subgraph Binary["FLP Binary Structure"]
        Header["Header Chunk<br/>FLhd"]
        DataChunk["Data Chunk<br/>FLdt"]
        EventStream["Event Stream<br/>TLV Pairs"]
    end
    
    subgraph Parsing["Event Parsing"]
        Parser["Event Parser<br/>pyflp.parse()"]
        EventID{Event ID<br/>Range?}
        U8["U8Event<br/>0-63<br/>1 byte"]
        U16["U16Event<br/>64-127<br/>2 bytes"]
        U32["U32Event<br/>128-191<br/>4 bytes"]
        Text["StrEvent<br/>192-207<br/>VarInt + data"]
        Data["StructEvent<br/>ListEvent<br/>208-255<br/>VarInt + data"]
    end
    
    subgraph Organization["Event Organization"]
        Root["EventTree Root"]
        Indexed["IndexedEvent<br/>(root_index, event)"]
        Sorted["SortedList<br/>by root_index"]
    end
    
    subgraph Models["Model Construction"]
        DomainModels["Domain Models<br/>Project, Channel, etc."]
        Subtrees["EventTree Subtrees<br/>Filtered Views"]
    end
    
    Header --> Parser
    DataChunk --> EventStream
    EventStream --> Parser
    
    Parser --> EventID
    EventID -->|"0-63"| U8
    EventID -->|"64-127"| U16
    EventID -->|"128-191"| U32
    EventID -->|"192-207"| Text
    EventID -->|"208-255"| Data
    
    U8 --> Indexed
    U16 --> Indexed
    U32 --> Indexed
    Text --> Indexed
    Data --> Indexed
    
    Indexed --> Sorted
    Sorted --> Root
    
    Root --> Subtrees
    Subtrees --> DomainModels
```

**Diagram: Event Parsing and Organization Flow**

### Event Types by ID Range

FL Studio uses a Type-Length-Value (TLV) encoding where event IDs determine data size:

| ID Range | Event Type | Data Size | Example Classes |
|----------|------------|-----------|-----------------|
| 0-63 | `ByteEventBase` | 1 byte | `BoolEvent`, `U8Event`, `I8Event` |
| 64-127 | `WordEventBase` | 2 bytes | `U16Event`, `I16Event` |
| 128-191 | `DWordEventBase` | 4 bytes | `U32Event`, `I32Event`, `F32Event`, `ColorEvent` |
| 192-207 | `StrEventBase` | Variable (VarInt length prefix) | `AsciiEvent`, `UnicodeEvent` |
| 208-255 | Data events | Variable (VarInt length prefix) | `StructEventBase`, `ListEventBase` |

**Fixed-Size Events (0-191)**: ID determines size. Data follows immediately: `[ID:1][Data:N]`

**Variable-Size Events (192-255)**: Length prefixed with VarInt encoding: `[ID:1][Length:VarInt][Data:Length]`

Sources: [pyflp/_events.py:41-50](), [pyflp/_events.py:167-384]()

### EventTree: Core Data Structure

`EventTree` is PyFLP's central innovation. It wraps events in `IndexedEvent` objects that track original file position (`root_index`), stores them in a `SortedList`, and provides mutable view semantics.

```mermaid
graph TB
    subgraph Root["EventTree Root"]
        RootList["SortedList<br/>[IndexedEvent(0, e1),<br/>IndexedEvent(1, e2),<br/>IndexedEvent(2, e3), ...]"]
        RootIds["IDs: {ChannelID.New,<br/>ChannelID.Volume,<br/>PatternID.New, ...}"]
    end
    
    subgraph Child1["Child: Channel Subtree"]
        ChannelList["SortedList<br/>[IndexedEvent(0, e1),<br/>IndexedEvent(1, e2)]"]
        ChannelIds["IDs: {ChannelID.New,<br/>ChannelID.Volume}"]
        ChannelModel["Channel Model"]
    end
    
    subgraph Child2["Child: Pattern Subtree"]
        PatternList["SortedList<br/>[IndexedEvent(2, e3)]"]
        PatternIds["IDs: {PatternID.New}"]
        PatternModel["Pattern Model"]
    end
    
    RootList -->|"subtree()"| ChannelList
    RootList -->|"subtree()"| PatternList
    
    ChannelList --> ChannelModel
    PatternList --> PatternModel
    
    ChannelModel -.->|"changes propagate<br/>via _recursive()"| RootList
    PatternModel -.->|"changes propagate<br/>via _recursive()"| RootList
```

**Diagram: EventTree Parent-Child Relationships**

**Key Features:**

**Parent-Child Relationships**: Each `EventTree` maintains `parent` and `children` pointers. Changes propagate bidirectionally through `_recursive()` method.

**Mutable Views**: Methods like `subtree()`, `divide()`, `group()` create filtered views without copying data. All subtrees share the same underlying event instances.

**Preserves Order**: `root_index` in `IndexedEvent` maintains original file position. When serializing, events are sorted by `root_index` to preserve original order.

**Dictionary-Like API**: 
- Query: `first()`, `get()`, `count()`, `__contains__()`
- Modify: `append()`, `insert()`, `pop()`, `remove()`
- Organize: `subtree()`, `subtrees()`, `divide()`, `group()`, `separate()`

Sources: [pyflp/_events.py:407-602](), [CHANGELOG.md:213-223]()

## Model System

Models provide the domain-driven API. They are stateless views over `EventTree` instances, with properties implemented via descriptors.

```mermaid
graph TB
    subgraph Base["Model Base Classes"]
        ModelBase["ModelBase<br/>Abstract base"]
        EventModel["EventModel<br/>Has EventTree"]
        ItemModel["ItemModel<br/>Has construct.Container"]
    end
    
    subgraph Collections["Model Collections"]
        ModelCollection["ModelCollection<br/>__iter__, __getitem__, __len__"]
        ChannelRack["ChannelRack"]
        Patterns["Patterns"]
        Mixer["Mixer"]
        Arrangements["Arrangements"]
    end
    
    subgraph Individual["Individual Models"]
        Project["Project"]
        Channel["Channel<br/>Sampler<br/>Instrument<br/>Automation<br/>Layer"]
        Pattern["Pattern"]
        Insert["Insert"]
        Arrangement["Arrangement"]
        Track["Track"]
    end
    
    subgraph Items["Item Models"]
        Note["Note"]
        Controller["Controller"]
        PLItem["PLItem"]
    end
    
    subgraph Nested["Nested Models"]
        Envelope["Envelope"]
        LFO["SamplerLFO"]
        InsertEQ["InsertEQ"]
        Polyphony["Polyphony"]
    end
    
    ModelBase --> EventModel
    ModelBase --> ItemModel
    
    EventModel --> ModelCollection
    ModelCollection --> ChannelRack
    ModelCollection --> Patterns
    ModelCollection --> Mixer
    ModelCollection --> Arrangements
    
    EventModel --> Project
    EventModel --> Channel
    EventModel --> Pattern
    EventModel --> Insert
    EventModel --> Arrangement
    EventModel --> Track
    
    ItemModel --> Note
    ItemModel --> Controller
    ItemModel --> PLItem
    
    EventModel --> Envelope
    EventModel --> LFO
    EventModel --> InsertEQ
    EventModel --> Polyphony
```

**Diagram: Model Class Hierarchy**

### Model Characteristics

**Stateless Design**
- Models don't store data in instance variables (except `_kw` for constructor args)
- All domain data lives in events within `EventTree`
- Properties read/write through descriptors to events
- Multiple model instances can wrap the same `EventTree`

**Lazy Evaluation**
- Properties are evaluated only when accessed
- No validation at parse time (enables forward compatibility)
- Errors surface at property access time
- Unknown events simply aren't exposed as properties

**Type Safety**
- Fully type-hinted with generic type parameters
- `EventModel` for models backed by `EventTree`
- `ItemModel[VE]` for models backed by `construct.Container` (notes, controllers, playlist items)
- Collections use `ModelCollection[T]` with proper `__iter__` and `__getitem__` return types

Sources: [pyflp/_models.py:40-120](), [CHANGELOG.md:420-427](), [pyflp/channel.py:1-100](), [pyflp/pattern.py:110-221]()

## Descriptor System

Descriptors bridge models to events. They implement Python's descriptor protocol (`__get__` and `__set__`) to provide property-like access while delegating to the event system.

```mermaid
graph TB
    subgraph Descriptors["Descriptor Types"]
        EventProp["EventProp[T]<br/>Single event by ID"]
        StructProp["StructProp[T]<br/>Field in StructEvent"]
        FlagProp["FlagProp<br/>Bit in IntFlag"]
        NestedProp["NestedProp[T]<br/>Nested model"]
        PluginProp["PluginProp<br/>Dynamic type resolution"]
    end
    
    subgraph Protocol["Descriptor Protocol"]
        GetMethod["__get__(ins, owner)<br/>Read property value"]
        SetMethod["__set__(ins, value)<br/>Write property value"]
    end
    
    subgraph Access["Event Access"]
        GetEvent["_get_event()<br/>Find event by ID"]
        GetValue["_get()<br/>Extract value"]
        SetValue["_set()<br/>Update value"]
    end
    
    subgraph EventSystem["Event System"]
        EventTreeAccess["EventTree.first()<br/>EventTree.get()"]
        EventValue["event.value<br/>event['field']"]
    end
    
    EventProp --> GetMethod
    StructProp --> GetMethod
    FlagProp --> GetMethod
    NestedProp --> GetMethod
    PluginProp --> GetMethod
    
    EventProp --> SetMethod
    StructProp --> SetMethod
    FlagProp --> SetMethod
    
    GetMethod --> GetEvent
    GetEvent --> GetValue
    GetValue --> EventTreeAccess
    EventTreeAccess --> EventValue
    
    SetMethod --> GetEvent
    GetEvent --> SetValue
    SetValue --> EventTreeAccess
    EventTreeAccess --> EventValue
```

**Diagram: Descriptor System Architecture**

### Descriptor Types and Usage

**`EventProp[T]`** - Accesses a value directly from an event by ID
```python
# In Channel class
volume = EventProp[int](ChannelID.Volume)
# Accesses event with ID ChannelID.Volume, returns event.value
```

**`StructProp[T]`** - Accesses a field within a `StructEvent` using dot notation
```python
# In Envelope class  
attack = StructProp[int](ChannelID.EnvelopeLFO, prop="envelope.attack")
# Accesses event with ID ChannelID.EnvelopeLFO, returns event["envelope"]["attack"]
```

**`FlagProp`** - Checks or sets a bit in an `IntFlag` enum
```python
# In Insert class
bypassed = FlagProp(_InsertFlags.EnableEffects, InsertID.Flags, inverted=True)
# Checks if _InsertFlags.EnableEffects bit is set in event flags
```

**`NestedProp[T]`** - Creates a nested model from events
```python
# In Sampler class
envelope = NestedProp[Envelope](Envelope, ChannelID.EnvelopeLFO)
# Creates Envelope model from filtered EventTree containing ChannelID.EnvelopeLFO
```

**`PluginProp`** - Dynamically resolves plugin type based on `InternalName` event
```python
# In Channel/Slot class
plugin = PluginProp(VSTPlugin, BooBass, FruitKick, Plucked)
# Returns appropriate plugin model based on parsed event type
```

Sources: [pyflp/_descriptors.py:55-243](), [pyflp/channel.py:442-1450](), [pyflp/mixer.py:314-363]()

## Plugin Architecture

PyFLP supports both VST plugins and native FL Studio plugins through a dynamic type resolution system.

```mermaid
graph TB
    subgraph Detection["Plugin Detection"]
        PluginData["PluginID.Data event<br/>Binary plugin state"]
        InternalName["PluginID.InternalName event<br/>String identifier"]
        Mapper["Event Type Mapper<br/>get_event_by_internal_name()"]
    end
    
    subgraph EventTypes["Event Types"]
        VSTEvent["VSTPluginEvent<br/>'Fruity Wrapper'"]
        BooBassEvent["BooBassEvent<br/>'BooBass'"]
        FruitKickEvent["FruitKickEvent<br/>'Fruit Kick'"]
        PluckedEvent["PluckedEvent<br/>'Plucked'"]
        UnknownEvent["UnknownDataEvent<br/>fallback"]
    end
    
    subgraph ModelTypes["Model Types"]
        VSTPlugin["VSTPlugin"]
        BooBass["BooBass"]
        FruitKick["FruitKick"]
        Plucked["Plucked"]
        PluginBase["_PluginBase"]
    end
    
    subgraph Props["Model Properties"]
        VSTProps["VSTPlugin Properties<br/>name, vendor, path<br/>midi_input, midi_output<br/>automation, ui_flags"]
        WrapperProps["Wrapper Properties<br/>visible, detached, demo_mode<br/>width, height, page"]
        NativeProps["Native Plugin Props<br/>bass, mid, high (BooBass)<br/>decay, color (Plucked)<br/>plugin-specific params"]
    end
    
    InternalName --> Mapper
    PluginData --> Mapper
    
    Mapper -->|"'Fruity Wrapper'"| VSTEvent
    Mapper -->|"'BooBass'"| BooBassEvent
    Mapper -->|"'Fruit Kick'"| FruitKickEvent
    Mapper -->|"'Plucked'"| PluckedEvent
    Mapper -->|"unknown"| UnknownEvent
    
    VSTEvent --> VSTPlugin
    BooBassEvent --> BooBass
    FruitKickEvent --> FruitKick
    PluckedEvent --> Plucked
    UnknownEvent --> PluginBase
    
    VSTPlugin --> VSTProps
    VSTPlugin --> WrapperProps
    BooBass --> NativeProps
    FruitKick --> NativeProps
    Plucked --> NativeProps
```

**Diagram: Plugin Type Resolution Flow**

### Plugin Discovery Process

1. **Parse `PluginID.InternalName`** event during initial parsing - stores string identifier
2. **Map to Event Type** via `get_event_by_internal_name()` - returns correct event class
3. **Parse `PluginID.Data`** event - binary data parsed using event-specific struct definition
4. **Create Model** - `PluginProp` descriptor uses `isinstance()` checks to instantiate appropriate model class

### VST Plugin Support

VST plugins use `VSTPluginEvent`, which contains nested sub-events in a custom format:

| Sub-Event ID | Purpose | Data Type |
|--------------|---------|-----------|
| `MIDI` (1) | MIDI routing configuration | Struct with `input`, `output`, `pb_range` |
| `Flags` (2) | Processing options | Flags struct (threading, buffers, automation) |
| `Name` (54) | Plugin display name | UTF-8 string |
| `Vendor` (56) | Vendor/manufacturer name | UTF-8 string |
| `PluginPath` (55) | File system path to DLL/VST3 | UTF-8 string |
| `FourCC` (51) | Plugin unique identifier | UTF-8 string (4 chars) |
| `State` (53) | Plugin internal state | Opaque binary blob |

### Native Plugin Support

Native FL Studio plugins have dedicated event types with structured data:

| Plugin | Event Type | Key Properties |
|--------|------------|----------------|
| BooBass | `BooBassEvent` | `bass`, `mid`, `high` (all `Int32ul`) |
| Fruit Kick | `FruitKickEvent` | `max_freq`, `min_freq`, `freq_decay`, `amp_decay`, `click`, `distortion` |
| Plucked | `PluckedEvent` | `decay`, `color`, `normalize`, `gate`, `widen` |
| Soundgoodizer | `SoundgoodizerEvent` | `mode` (enum: A/B/C/D), `amount` |
| Fruity Balance | `FruityBalanceEvent` | `pan`, `volume` |
| Fruity Send | `FruitySendEvent` | `pan`, `dry`, `volume`, `send_to` |

Unknown native plugins fall back to `_PluginBase` which exposes only generic wrapper properties.

Sources: [pyflp/plugin.py:270-449](), [pyflp/plugin.py:76-189](), [pyflp/__init__.py:158-166]()

## Data Flow

```mermaid
sequenceDiagram
    participant User
    participant parse as pyflp.parse()
    participant construct
    participant EventTree
    participant Project
    participant Descriptor
    
    User->>parse: parse("file.flp")
    parse->>construct: Read binary header (FLhd)
    construct-->>parse: format, ppq, channel_count
    
    loop For each event in data chunk
        parse->>construct: Parse event ID & data
        construct-->>parse: Event object
        parse->>EventTree: Append IndexedEvent
    end
    
    parse->>Project: Create with EventTree
    parse-->>User: Return Project
    
    Note over User,Project: Reading a property
    User->>Project: project.tempo
    Project->>Descriptor: EventProp.__get__()
    Descriptor->>EventTree: first(ProjectID.Tempo)
    EventTree-->>Descriptor: U32Event
    Descriptor->>Descriptor: Extract event.value
    Descriptor-->>User: 140 (int)
    
    Note over User,Project: Writing a property
    User->>Project: project.tempo = 150
    Project->>Descriptor: EventProp.__set__(150)
    Descriptor->>EventTree: first(ProjectID.Tempo)
    EventTree-->>Descriptor: U32Event
    Descriptor->>EventTree: Update event.value = 150
    
    Note over User,Project: Saving project
    User->>parse: save(project, "out.flp")
    parse->>Project: Access events
    Project->>EventTree: Iterate by root_index
    EventTree-->>parse: Sorted events
    loop For each event
        parse->>construct: Build binary
        construct-->>parse: Bytes
    end
    parse->>User: Write to disk
```

**Diagram: Complete Data Flow Through PyFLP**

This sequence diagram shows the complete lifecycle: parsing binary data into events, organizing into `EventTree`, constructing models, accessing properties via descriptors, modifying values, and serializing back to binary.

Sources: [pyflp/__init__.py:71-199](), [pyflp/_descriptors.py:95-119](), [pyflp/_events.py:471-546]()

## Version Compatibility

PyFLP supports FL Studio versions from 1.6.5 through 21+ (as of PyFLP 2.2.1).

### String Encoding Detection

FL Studio changed string encoding in version 11.5:
- **Versions < 11.5**: ASCII encoding (`AsciiEvent`)
- **Versions ≥ 11.5**: UTF-16-LE encoding (`UnicodeEvent`)

PyFLP detects this automatically by parsing the `ProjectID.FLVersion` event during the initial pass and selecting the appropriate string decoder.

### Event ID Evolution

New events are added across FL Studio versions. PyFLP's `EventEnum._missing_()` method handles unknown IDs gracefully by creating pseudo-members dynamically, enabling forward compatibility with future FL Studio versions.

### Preset File Formats

Different file formats are distinguished by the `FileFormat` enum in the header:

| Format | Value | Extension | Contains |
|--------|-------|-----------|----------|
| Project | 0 | .flp | Complete project |
| Score | 16 | .fsc | Pattern notes & controllers only |
| ChannelState | 32 | .fst | Channel including plugin |
| PluginState | 48 | .fst | Plugin data only |
| InsertState | 64 | .fst | Insert including all slots |

Sources: [pyflp/__init__.py:118-160](), [pyflp/project.py:78-112](), [pyflp/_events.py:82-99]()

## Thread Safety

**PyFLP is NOT thread-safe.** The `EventTree` maintains parent-child relationships and mutable shared state. Concurrent modifications from multiple threads will corrupt internal data structures.

**Safe Usage:**
- Don't share `Project` instances across threads
- Don't modify projects from multiple threads simultaneously
- Parsing multiple different projects in separate threads is safe (different instances)

Sources: [CHANGELOG.md:239](), [pyflp/_events.py:407-602]()

## Performance Characteristics

### Parse Performance
- **Python 3.8-3.10**: Uses `fastenum` library for 33% faster event enum lookups
- **Python 3.11+**: Built-in enum performance improvements, `fastenum` not used
- Event parsing is **eager**: all events parsed during `parse()` call
- Model construction is **lazy**: models created on first property access

### Memory Usage
- Events stored once in root `EventTree`
- Subtrees share event references (no copying)
- `SortedList` from `sortedcontainers` for O(log n) insertion/removal

### Trade-offs
- **Eager parsing**: Slower initial load, but faster subsequent property access
- **Mutable views**: Memory efficient, but requires careful parent tracking
- **Descriptor overhead**: Each property access involves descriptor protocol calls

Sources: [pyflp/__init__.py:66-68](), [CHANGELOG.md:172](), [pyproject.toml:28-33]()

## Key Dependencies

| Library | Purpose | Minimum Version |
|---------|---------|-----------------|
| `construct-typing` | Binary parsing/building with type hints | 0.5.6 |
| `sortedcontainers` | `SortedList` for `EventTree` | 2.4.0 |
| `typing_extensions` | Backported typing features for Python 3.8 | 4.6.1 |
| `f-enum` (Python ≤3.10) | Faster enum performance | 0.2.0 |

The core `construct` library provides the declarative binary format definitions and parsing/building engine that powers PyFLP's event system.

Sources: [pyproject.toml:28-33](), [requirements.txt:1-5]()

## Architecture Philosophy

PyFLP's design follows several key principles:

**1. Preserve FL Studio's Data Model**
- Event-based architecture mirrors the .flp binary format
- No data transformation or normalization during parsing
- One-to-one mapping between file events and in-memory events

**2. Provide Multiple Abstraction Levels**
- Low-level: Direct event access via `EventTree` methods
- High-level: Domain models with typed properties
- Escape hatch: Can always drop down to raw event manipulation

**3. Lazy and Stateless**
- Models are thin wrappers over events
- Properties evaluated on access, not at parse time
- Enables forward compatibility with unknown events

**4. Type-Safe**
- Comprehensive type hints throughout codebase
- Generic type parameters for container classes
- Descriptor typing with protocols

**5. Fail Gracefully**
- Unknown events parse as `UnknownDataEvent`
- Unknown plugins use `_PluginBase` fallback
- Missing optional properties return `None` instead of raising exceptions

Sources: [CHANGELOG.md:213-223](), [CHANGELOG.md:414-427](), [pyflp/_events.py:82-99]()

## Summary

PyFLP provides a comprehensive solution for programmatically working with FL Studio project files. Its layered architecture separates concerns clearly:

- **Public API** (`parse()`/`save()`) provides simple entry points
- **Domain Models** offer intuitive, FL Studio-native concepts as Python objects
- **Descriptors** bridge models to data storage automatically  
- **EventTree** manages mutable, hierarchical event data with efficient parent-child tracking
- **Binary Processing** handles low-level TLV encoding via the `construct` library

This design enables both casual use (simple property access on domain models) and advanced use (direct event manipulation) while maintaining type safety, forward compatibility with future FL Studio versions, and reasonable performance characteristics.

For detailed information about specific subsystems and internal implementation, see:
- [Event System & EventTree](#3.1) - Deep dive into event types and the EventTree data structure
- [Model Layer & Descriptors](#3.2) - How models and descriptors interact
- [FLP Binary Format](#3.3) - Low-level file format details
- [Plugin System](#3.4) - Plugin type resolution and wrapper architecture

Sources: [CHANGELOG.md:213-223](), [README.md:90-280](), [pyflp/__init__.py:14-28](), [pyflp/_events.py:407-602]()

---

