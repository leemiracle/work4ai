# Page: PyFLP Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [.editorconfig](.editorconfig)
- [README.md](README.md)
- [docs/architecture/reference.rst](docs/architecture/reference.rst)
- [docs/conf.py](docs/conf.py)
- [docs/handbook.rst](docs/handbook.rst)
- [docs/helping.rst](docs/helping.rst)
- [docs/index.rst](docs/index.rst)
- [pyflp/__init__.py](pyflp/__init__.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



This page guides you through installing PyFLP and using its core API functions to load and save FL Studio project files. By the end of this guide, you will understand how to parse `.flp` files into Python objects and serialize them back to disk.

For detailed information about the internal architecture and how PyFLP represents FL Studio data structures, see [Core Architecture](#3). For practical examples of manipulating project content, see [User Guide](#4).

---

## Installation

PyFLP requires **Python 3.8 or higher** and supports both CPython and PyPy implementations.

### Via pip

Install the latest stable release from PyPI:

```bash
python -m pip install -U pyflp
```

This command installs PyFLP and its required dependencies:

| Dependency | Purpose | Version Constraint |
|------------|---------|-------------------|
| `construct-typing` | Binary parsing with type hints | ≥0.5.6 |
| `sortedcontainers` | Efficient sorted list for EventTree | ≥2.4.0 |
| `typing_extensions` | Backported typing features | ≥4.6.1 |
| `f-enum` | Fast enum performance (Python ≤3.10) | ≥0.2.0 |

**Sources:** [pyproject.toml:28-33](), [pyproject.toml:10](), [README.md:313-317]()

---

## Basic Workflow Overview

PyFLP provides two primary API functions: `parse()` for loading projects and `save()` for writing them back to disk. The diagram below shows the complete data flow:

```mermaid
graph LR
    FLP_FILE["Binary .flp File<br/>(FL Studio Format)"]
    PARSE["pyflp.parse()"]
    PROJECT["Project Object<br/>(Python Model)"]
    SAVE["pyflp.save()"]
    OUTPUT["Modified .flp File"]
    
    USER["User Code"]
    
    FLP_FILE -->|"file path"| PARSE
    PARSE -->|"returns"| PROJECT
    PROJECT -->|"passed to"| USER
    USER -->|"manipulates"| PROJECT
    PROJECT -->|"passed to"| SAVE
    SAVE -->|"writes"| OUTPUT
```

The `Project` object returned by `parse()` is a stateless view over an internal `EventTree` data structure that contains all parsed binary events from the FLP file. When you access properties like `project.tempo` or iterate over `project.channels`, descriptors translate these high-level operations into event queries.

**Sources:** [pyflp/__init__.py:14-28](), [pyflp/__init__.py:71-173](), [pyflp/__init__.py:176-199]()

---

## Loading a Project File

The `parse()` function reads an FLP file from disk and returns a `Project` object:

```python
import pyflp
project = pyflp.parse("/path/to/project.flp")
```

### Function Signature

```python
def parse(file: pathlib.Path | str) -> Project
```

The function accepts either a string path or a `pathlib.Path` object and returns a fully parsed `Project` instance.

**Sources:** [pyflp/__init__.py:71-80]()

### What Happens During Parsing

The following diagram shows the parsing pipeline's key stages:

```mermaid
graph TB
    INPUT["FLP File"]
    HEADER["Read Header<br/>FLP_HEADER.unpack()"]
    VALIDATE["Validate Header<br/>magic, size, format, ppq"]
    EVENTS["Parse Event Stream<br/>EventEnum identification"]
    TREE["Build EventTree<br/>IndexedEvent wrapping"]
    PROJECT["Construct Project<br/>Model initialization"]
    
    INPUT --> HEADER
    HEADER --> VALIDATE
    VALIDATE -->|"valid"| EVENTS
    VALIDATE -->|"invalid"| EXCEPTION["HeaderCorrupted Exception"]
    EVENTS --> TREE
    TREE --> PROJECT
    
    subgraph "Event Type Resolution"
        EVENTS --> U8["U8Event (IDs 0-63)"]
        EVENTS --> U16["U16Event (IDs 64-127)"]
        EVENTS --> U32["U32Event (IDs 128-191)"]
        EVENTS --> STR["AsciiEvent/UnicodeEvent (IDs 192+)"]
        EVENTS --> STRUCT["StructEvent (plugin data)"]
    end
```

1. **Header Reading** ([pyflp/__init__.py:85-116]()): Unpacks the FLP header using `FLP_HEADER` struct to extract format, channel count, and PPQ (pulses per quarter note)
2. **Header Validation** ([pyflp/__init__.py:92-116]()): Checks magic bytes (`FLhd`, `FLdt`), validates format and PPQ values
3. **Event Parsing** ([pyflp/__init__.py:118-166]()): Iterates through the binary stream, determining event type by ID range
4. **EventTree Construction** ([pyflp/__init__.py:169]()): Wraps events in `IndexedEvent` containers and stores in a sorted list
5. **Project Creation** ([pyflp/__init__.py:168-173]()): Instantiates the `Project` model with the `EventTree` and header metadata

**Sources:** [pyflp/__init__.py:71-173]()

### Exceptions

The `parse()` function may raise these exceptions:

| Exception | Cause | Thrown At |
|-----------|-------|-----------|
| `HeaderCorrupted` | Invalid header magic bytes, size, format, or PPQ | [pyflp/__init__.py:90-116]() |
| `VersionNotDetected` | Could not determine string encoding (ASCII vs Unicode) | [pyflp/__init__.py:156]() |

**Sources:** [pyflp/__init__.py:77-79]()

---

## Exploring Project Structure

The `Project` object exposes FL Studio's domain model through typed Python properties. The diagram below shows the main subsystems:

```mermaid
graph TB
    PROJECT["Project"]
    
    CHANNELS["project.channels<br/>(Channel collection)"]
    PATTERNS["project.patterns<br/>(Pattern collection)"]
    MIXER["project.mixer<br/>(Insert collection)"]
    ARRANGEMENTS["project.arrangements<br/>(Arrangement collection)"]
    TIMEMARKERS["project.timemarkers<br/>(Timemarker collection)"]
    
    PROJECT --> CHANNELS
    PROJECT --> PATTERNS
    PROJECT --> MIXER
    PROJECT --> ARRANGEMENTS
    PROJECT --> TIMEMARKERS
    
    CHANNELS --> SAMPLER["Sampler channels"]
    CHANNELS --> INSTRUMENT["Instrument channels"]
    CHANNELS --> AUTOMATION["Automation channels"]
    CHANNELS --> LAYER["Layer channels"]
    
    PATTERNS --> NOTES["Notes"]
    PATTERNS --> CONTROLLERS["Controllers"]
    
    MIXER --> SLOTS["Effect slots"]
    MIXER --> PLUGINS["Mixer plugins"]
    
    ARRANGEMENTS --> TRACKS["Tracks"]
    TRACKS --> PLITEMS["Playlist items"]
```

### Basic Property Access

Each subsystem is accessible as a collection property on the `Project` object:

```python
# Project-level properties
tempo = project.tempo
ppq = project.ppq
title = project.title

# Channel rack
for channel in project.channels:
    print(channel.name)

# Patterns
for pattern in project.patterns:
    print(pattern.name, len(pattern.notes))

# Mixer inserts
for insert in project.mixer:
    print(f"Insert {insert.index}: {len(insert.slots)} effect slots")
```

These collections support standard Python iteration, indexing, and length operations through `__iter__`, `__getitem__`, and `__len__` implementations on the model classes.

**Sources:** [README.md:341-342](), Diagram 1 from architecture overview (Model Layer section)

---

## Saving a Project File

The `save()` function serializes a `Project` object back to an FLP file:

```python
pyflp.save(project, "/path/to/output.flp")
```

### Function Signature

```python
def save(project: Project, file: pathlib.Path | str) -> None
```

**Warning:** Always maintain backups of your original FLP files before saving modified versions. While PyFLP aims for accurate serialization, FL Studio's binary format is complex and undocumented.

**Sources:** [pyflp/__init__.py:176-185](), [README.md:337-339]()

### Serialization Process

The following table shows the serialization stages:

| Stage | Operation | Code Location |
|-------|-----------|---------------|
| 1. Header Construction | Pack format, channel count, PPQ into `FLP_HEADER` | [pyflp/__init__.py:188]() |
| 2. Event Iteration | Iterate `project.events` from EventTree | [pyflp/__init__.py:192]() |
| 3. Event Encoding | Convert each event to bytes via `bytes(event)` | [pyflp/__init__.py:193]() |
| 4. Size Calculation | Sum total event bytes and update data chunk size | [pyflp/__init__.py:191-196]() |
| 5. File Writing | Write complete buffer to disk | [pyflp/__init__.py:198-199]() |

The `save()` function does **not** validate that modifications produce a valid FLP. It is the user's responsibility to ensure that property changes maintain internal consistency.

**Sources:** [pyflp/__init__.py:176-199]()

---

## Complete Example: Reading Project Metadata

This example demonstrates loading a project and accessing its metadata:

```python
import pyflp

# Load the project
project = pyflp.parse("my_song.flp")

# Access project-level properties
print(f"Title: {project.title}")
print(f"Genre: {project.genre}")
print(f"Tempo: {project.tempo} BPM")
print(f"Time Signature: {project.numerator}/{project.denominator}")
print(f"PPQ: {project.ppq}")

# Count different channel types
samplers = len(project.channels.samplers)
instruments = len(project.channels.instruments)
print(f"Channels: {samplers} samplers, {instruments} instruments")

# List patterns
print(f"\nPatterns ({len(project.patterns)}):")
for i, pattern in enumerate(project.patterns, 1):
    note_count = len(pattern.notes)
    print(f"  {i}. {pattern.name} ({note_count} notes)")

# Mixer information
print(f"\nMixer Inserts: {len(project.mixer)}")
```

**Sources:** [pyflp/__init__.py:18-25](), [README.md:321-335]()

---

## Complete Example: Unlocking Demo Projects

This practical example shows how to unlock projects saved in FL Studio's demo mode:

```python
import pyflp

# Load demo project
project = pyflp.parse("demo_project.flp")

# Unlock the project itself
project.licensed = True

# Unlock native plugin demos in channel rack
for instrument in project.channels.instruments:
    if instrument.plugin is not None:
        instrument.plugin.demo_mode = False

# Unlock native plugin demos in mixer
for insert in project.mixer:
    for slot in insert.slots:
        if slot.plugin is not None:
            slot.plugin.demo_mode = False

# Save unlocked version
pyflp.save(project, "demo_project_unlocked.flp")
```

**Note:** This only affects PyFLP's in-memory representation and the saved file. An unregistered version of FL Studio will re-apply demo restrictions when you next save the project from within FL Studio.

**Sources:** [docs/handbook.rst:74-122]()

---

## Next Steps

Now that you understand the basic API, explore these topics:

- **[Core Architecture](#3)**: Learn about EventTree, descriptors, and the two-stage parsing system
- **[Working with Projects](#4.1)**: Access tempo, time signature, title, and other project-level properties
- **[Channels & Instruments](#4.2)**: Manipulate sampler settings, plugin parameters, and channel routing
- **[Patterns & Notes](#4.3)**: Create, modify, and delete notes and controller data
- **[Mixer & Effects](#4.4)**: Configure insert routing, effect slots, and EQ settings
- **[Arrangements & Tracks](#4.5)**: Work with playlist items and track properties

For contributing to PyFLP development, see [Development Guide](#5).

**Sources:** TOC structure, [README.md:341-342](), [docs/handbook.rst:1-123]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/architecture.rst](docs/architecture.rst)
- [docs/architecture/flp-format.rst](docs/architecture/flp-format.rst)
- [docs/architecture/how-it-works.rst](docs/architecture/how-it-works.rst)
- [docs/architecture/reference.rst](docs/architecture/reference.rst)
- [docs/features.rst](docs/features.rst)
- [docs/guides.rst](docs/guides.rst)
- [docs/guides/reversing.rst](docs/guides/reversing.rst)
- [docs/handbook.rst](docs/handbook.rst)
- [docs/index.rst](docs/index.rst)
- [docs/limitations.rst](docs/limitations.rst)
- [docs/reference.rst](docs/reference.rst)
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

</details>



## Purpose and Scope

This document provides a comprehensive overview of PyFLP's internal architecture, focusing on the **two-stage parsing system** and the **layered design philosophy** that enables manipulation of FL Studio project files. It explains how binary data flows from `.flp` files through events into high-level model objects, and how changes propagate back.

For specific subsystem details:
- Event parsing and EventTree data structure: see [Event System & EventTree](#3.1)
- Model implementation and descriptors: see [Model Layer & Descriptors](#3.2)
- FLP binary format details: see [FLP Binary Format](#3.3)
- Plugin type resolution: see [Plugin System](#3.4)

---

## Two-Stage Parsing System

PyFLP employs a **two-stage parsing architecture** where binary data is first transformed into typed events, then lazily exposed through model objects. This separation enables both low-level event manipulation and high-level semantic operations.

### Stage 1: Binary to Events

```mermaid
graph LR
    FLP["FLP Binary File"] --> PARSER["pyflp.parse()"]
    PARSER --> HEADER["Header Validation<br/>FLhd chunk"]
    HEADER --> EVENT_PARSE["Event Parser<br/>FLdt chunk"]
    EVENT_PARSE --> ID_RANGE{"Event ID Range"}
    
    ID_RANGE -->|"0-63"| U8["U8Event/I8Event/BoolEvent<br/>1 byte fixed"]
    ID_RANGE -->|"64-127"| U16["U16Event/I16Event<br/>2 bytes fixed"]
    ID_RANGE -->|"128-191"| U32["U32Event/I32Event/F32Event<br/>4 bytes fixed"]
    ID_RANGE -->|"192-207"| STR["AsciiEvent/UnicodeEvent<br/>VarInt prefixed"]
    ID_RANGE -->|"208-255"| DATA["StructEventBase/ListEventBase<br/>VarInt prefixed"]
    
    U8 --> TREE["EventTree<br/>SortedList[IndexedEvent]"]
    U16 --> TREE
    U32 --> TREE
    STR --> TREE
    DATA --> TREE
```

**Stage 1 Entry Point**: `pyflp.parse()` function at [pyflp/__init__.py:26-75]()

The parser creates instances of event classes based on ID ranges:
- **Fixed-size events** (ID 0-191): `ByteEventBase`, `WordEventBase`, `DWordEventBase` subclasses
- **Variable-length events** (ID 192-255): `StrEventBase`, `StructEventBase`, `ListEventBase` subclasses

All events wrap their data using `construct` library parsers defined in their `STRUCT` class attribute.

**Sources**: [pyflp/_events.py:102-163](), [CHANGELOG.md:213-223]()

### Stage 2: Events to Models

```mermaid
graph TB
    TREE["EventTree<br/>parent/child hierarchy"] --> SUBTREE["EventTree.subtree()<br/>filtered view"]
    
    SUBTREE --> PROJECT["Project(events)"]
    SUBTREE --> CHANNELS["ChannelRack(events)"]
    SUBTREE --> MIXER["Mixer(events)"]
    SUBTREE --> PATTERNS["Patterns(events)"]
    SUBTREE --> ARRANGEMENTS["Arrangements(events)"]
    
    PROJECT --> PROP1["EventProp descriptors<br/>read event.value"]
    CHANNELS --> PROP2["StructProp descriptors<br/>read event['field']"]
    MIXER --> PROP3["PluginProp descriptor<br/>dynamic type resolution"]
    
    PROP1 --> USER["User Code<br/>project.tempo"]
    PROP2 --> USER
    PROP3 --> USER
```

**Stage 2 Base Classes**: 
- `EventModel` at [pyflp/_models.py:73-83]()
- `ItemModel` at [pyflp/_models.py:45-71]()

Models receive an `EventTree` containing only relevant events. Property access triggers descriptor `__get__` methods which read from events.

**Sources**: [pyflp/_models.py:40-130](), [pyflp/_descriptors.py:55-119]()

---

## Layered Architecture

PyFLP's architecture consists of five distinct layers, each with clear responsibilities and minimal coupling:

```mermaid
graph TB
    subgraph "Layer 1: Public API"
        PARSE["pyflp.parse(path) → Project"]
        SAVE["pyflp.save(project, path)"]
    end
    
    subgraph "Layer 2: Model Layer"
        PROJECT["Project"]
        CHANNELRACK["ChannelRack"]
        CHANNEL["Channel<br/>Sampler/Instrument/Layer/Automation"]
        MIXER["Mixer"]
        INSERT["Insert"]
        PATTERNS["Patterns"]
        PATTERN["Pattern"]
        ARRANGEMENTS["Arrangements"]
        
        PROJECT --> CHANNELRACK
        PROJECT --> PATTERNS
        PROJECT --> MIXER
        PROJECT --> ARRANGEMENTS
        CHANNELRACK --> CHANNEL
        MIXER --> INSERT
        PATTERNS --> PATTERN
    end
    
    subgraph "Layer 3: Data Access Layer"
        EVENTPROP["EventProp[T]<br/>direct event.value access"]
        STRUCTPROP["StructProp[T]<br/>struct field access"]
        NESTEDPROP["NestedProp[M]<br/>nested model creation"]
        PLUGINPROP["PluginProp<br/>dynamic type dispatch"]
        FLAGPROP["FlagProp<br/>bitfield manipulation"]
    end
    
    subgraph "Layer 4: Event System"
        EVENTTREE["EventTree<br/>SortedList[IndexedEvent]"]
        INDEXEDEVENT["IndexedEvent<br/>(root_index, event)"]
        EVENTBASE["EventBase[T]<br/>STRUCT: Construct"]
    end
    
    subgraph "Layer 5: Binary Processing"
        CONSTRUCT["construct library<br/>parse()/build()"]
        BYTES["bytes ↔ Container"]
    end
    
    CHANNEL -.->|"uses"| EVENTPROP
    INSERT -.->|"uses"| STRUCTPROP
    CHANNEL -.->|"uses"| PLUGINPROP
    
    EVENTPROP --> EVENTTREE
    STRUCTPROP --> EVENTTREE
    NESTEDPROP --> EVENTTREE
    PLUGINPROP --> EVENTTREE
    
    EVENTTREE --> EVENTBASE
    EVENTBASE --> CONSTRUCT
    CONSTRUCT --> BYTES
```

### Layer Responsibilities

| Layer | Key Components | Primary Responsibility |
|-------|---------------|------------------------|
| **Public API** | `pyflp.parse()`, `pyflp.save()` | Entry points for users; hide implementation details |
| **Model Layer** | `Project`, `Channel`, `Pattern`, `Insert` classes | Domain objects representing FL Studio concepts |
| **Data Access** | `EventProp`, `StructProp`, `PluginProp` descriptors | Bridge between model attributes and event data |
| **Event System** | `EventTree`, `EventBase` subclasses | Mutable tree structure organizing parsed events |
| **Binary Processing** | `construct` library integration | Serialize/deserialize bytes to/from Python objects |

**Sources**: [pyflp/project.py:144-242](), [pyflp/channel.py:1196-1267](), [pyflp/_descriptors.py:1-303](), [pyflp/_events.py:407-602]()

---

## Design Philosophy

PyFLP's architecture is guided by three core principles:

### 1. Lazy Evaluation

Properties are **not validated or computed until accessed**. This minimizes parse time and memory usage:

```mermaid
graph LR
    ACCESS["user accesses<br/>channel.name"] --> DESC_GET["EventProp.__get__()"]
    DESC_GET --> LOOKUP["events.first(ChannelID._Name)"]
    LOOKUP --> VALUE["return event.value"]
```

No private instance variables cache property values. Each property access re-reads from the event tree.

**Sources**: [CHANGELOG.md:420-421](), [pyflp/_descriptors.py:96-108]()

### 2. Stateless Models

Models are **thin wrappers** over `EventTree` instances. They store no state beyond:
- `events`: The `EventTree` containing their data
- `_kw`: Keyword arguments passed at construction (e.g., version info, parent references)

```mermaid
classDiagram
    class EventModel {
        +EventTree events
        +dict _kw
        +__init__(events, **kw)
    }
    
    class Channel {
        +str name
        +int iid
        +RGBA color
    }
    
    class EventProp {
        +EventEnum[] _ids
        +__get__(ins, owner)
        +__set__(ins, value)
    }
    
    EventModel <|-- Channel
    Channel ..> EventProp : uses as descriptor
    EventProp --> EventTree : reads from
```

Changes to properties immediately modify the underlying events, which are shared with parent `EventTree` instances.

**Sources**: [pyflp/_models.py:40-83](), [CHANGELOG.md:419-423]()

### 3. Mutable Views via EventTree

The `EventTree` class provides **parent-aware mutable views**. Changes to a child tree propagate to all ancestors:

```mermaid
graph TB
    ROOT["Root EventTree<br/>all project events"]
    
    ROOT -->|"subtree()"| CHANNELS["Channel Events<br/>filtered view"]
    ROOT -->|"subtree()"| MIXER["Mixer Events<br/>filtered view"]
    
    CHANNELS -->|"divide()"| CH1["Channel 1 Events"]
    CHANNELS -->|"divide()"| CH2["Channel 2 Events"]
    
    CH1 -.->|"insert() propagates up"| CHANNELS
    CHANNELS -.->|"propagates up"| ROOT
    
    CH2 -.->|"remove() propagates up"| CHANNELS
```

When an event is inserted or removed from a child, `_recursive()` method updates all parent trees.

**Sources**: [pyflp/_events.py:407-602](), [CHANGELOG.md:213-223]()

---

## Data Flow Through Layers

### Read Path: Accessing a Property

```mermaid
sequenceDiagram
    participant User
    participant Channel as "Channel model"
    participant Descriptor as "EventProp"
    participant Tree as "EventTree"
    participant Event as "U16Event"
    
    User->>Channel: channel.volume
    Channel->>Descriptor: __get__(self, Channel)
    Descriptor->>Channel: _get_event(channel)
    Channel->>Tree: events.first(ChannelID.Volume)
    Tree->>Event: return event
    Descriptor->>Event: event.value
    Event-->>Descriptor: 12800
    Descriptor-->>User: 12800
```

**Key Classes**:
- Descriptor base: [pyflp/_descriptors.py:55-119]()
- `EventTree.first()`: [pyflp/_events.py:496-505]()

**Sources**: [pyflp/_descriptors.py:192-203](), [pyflp/_events.py:496-505]()

### Write Path: Setting a Property

```mermaid
sequenceDiagram
    participant User
    participant Channel as "Channel model"
    participant Descriptor as "EventProp"
    participant Tree as "EventTree"
    participant Event as "U16Event"
    
    User->>Channel: channel.volume = 8000
    Channel->>Descriptor: __set__(self, 8000)
    Descriptor->>Channel: _get_event(channel)
    Channel->>Tree: events.first(ChannelID.Volume)
    Tree->>Event: return event
    Descriptor->>Event: event.value = 8000
    Note over Event: Modification happens in place
    Note over Tree: Change visible to all parents
```

The event is modified directly in the `SortedList` that all parent `EventTree` instances share.

**Sources**: [pyflp/_descriptors.py:110-118](), [pyflp/_events.py:463-470]()

---

## Key Architectural Decisions

### EventTree Uses SortedList

The `EventTree` stores `IndexedEvent` instances in a `SortedList` from the `sortedcontainers` library:

```python
# From pyflp/_events.py:387-393
@dataclass(order=True)
class IndexedEvent:
    r: int  # Root index (file position)
    e: AnyEvent  # The actual event
```

This design enables:
- **O(log n) insertion/removal** while maintaining original file order
- **Parent-child synchronization** through shared `IndexedEvent` references
- **Efficient serialization** by sorting on `r` before writing

**Sources**: [pyflp/_events.py:387-434](), [CHANGELOG.md:227-231]()

### Descriptors as Type-Safe Bridges

Descriptors provide **compile-time type safety** while translating property access to event operations:

| Descriptor Class | Purpose | Example |
|-----------------|---------|---------|
| `EventProp[T]` | Direct `event.value` access | `tempo = EventProp[int](ProjectID.Tempo)` |
| `StructProp[T]` | Struct field access | `pan = StructProp[int](prop="pan")` |
| `FlagProp` | Bitfield manipulation | `enabled = FlagProp(Flags.Enabled)` |
| `NestedProp[M]` | Nested model creation | `eq = NestedProp(InsertEQ, ...)` |
| `PluginProp` | Dynamic type dispatch | `plugin = PluginProp(VSTPlugin, BooBass, ...)` |

All descriptors inherit from `PropBase[T]` which implements the descriptor protocol.

**Sources**: [pyflp/_descriptors.py:55-303]()

### Construct Library for Binary Parsing

PyFLP delegates binary parsing to the `construct` library. Each event class defines a `STRUCT` attribute:

```python
# Example from pyflp/_events.py:187-188
class BoolEvent(ByteEventBase[bool]):
    STRUCT = c.Flag
```

`construct` provides:
- **Declarative syntax** for binary formats
- **Bidirectional parsing** (bytes ↔ Python objects)
- **Compilation** for performance on hot paths

**Sources**: [pyflp/_events.py:102-385](), [CHANGELOG.md:271-276]()

### Plugin System Uses Dynamic Dispatch

The `PluginProp` descriptor performs **runtime type resolution** based on `PluginID.Data` event type:

```mermaid
graph TD
    ACCESS["channel.plugin"] --> PLUGINPROP["PluginProp.__get__()"]
    PLUGINPROP --> DATA["events.first(PluginID.Data)"]
    DATA --> CHECK{"isinstance(event, ?)"}
    
    CHECK -->|"VSTPluginEvent"| VST["VSTPlugin(events)"]
    CHECK -->|"BooBassEvent"| BOOBASS["BooBass(events)"]
    CHECK -->|"PluckedEvent"| PLUCKED["Plucked(events)"]
    CHECK -->|"UnknownDataEvent"| GENERIC["_PluginBase(events)"]
```

The event type is determined during parsing based on `PluginID.InternalName`.

**Sources**: [pyflp/plugin.py:415-448](), [CHANGELOG.md:39-40]()

---

This architecture enables PyFLP to provide a **Pythonic, type-safe API** while maintaining **complete fidelity** to the underlying binary format. Changes made through models automatically propagate to the event tree and can be serialized back to disk with `pyflp.save()`.

---

# Page: Event System & EventTree

# Event System & EventTree

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/architecture.rst](docs/architecture.rst)
- [docs/architecture/flp-format.rst](docs/architecture/flp-format.rst)
- [docs/architecture/how-it-works.rst](docs/architecture/how-it-works.rst)
- [docs/features.rst](docs/features.rst)
- [docs/guides.rst](docs/guides.rst)
- [docs/guides/reversing.rst](docs/guides/reversing.rst)
- [docs/limitations.rst](docs/limitations.rst)
- [docs/reference.rst](docs/reference.rst)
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
- [tests/assets/FL 20.8.4.flp](tests/assets/FL 20.8.4.flp)
- [tests/test_arrangement.py](tests/test_arrangement.py)
- [tests/test_channel.py](tests/test_channel.py)
- [tests/test_events.py](tests/test_events.py)
- [tests/test_mixer.py](tests/test_mixer.py)
- [tests/test_pattern.py](tests/test_pattern.py)
- [tests/test_project.py](tests/test_project.py)

</details>



This page documents PyFLP's event-based parsing architecture and the `EventTree` data structure that organizes parsed events. Events represent the atomic units of data in FL Studio project files, while `EventTree` provides mutable views over these events that maintain parent-child relationships.

For information about how models access events through descriptors, see [Model Layer & Descriptors](#3.2). For details about the binary FLP format and TLV encoding, see [FLP Binary Format](#3.3).

---

## Overview

PyFLP's event system consists of two layers:

1. **Event Types** - Typed wrappers around binary data chunks that handle serialization/deserialization
2. **EventTree** - A container that organizes events and provides filtered, mutable views

When an FLP file is parsed, the binary stream is converted into typed event objects, which are then organized into an `EventTree`. Models create subtree views to access only the events relevant to them.

**Sources**: [pyflp/_events.py:1-602](), [CHANGELOG.md:213-223]()

---

## Event Types

### Event ID Ranges

Events are identified by a single-byte ID that determines both the event's type and its data size. The ID ranges are:

| Range | Type | Data Size | Examples |
|-------|------|-----------|----------|
| 0-63 | Byte | 1 byte fixed | Boolean flags, small integers |
| 64-127 | Word | 2 bytes fixed | Channel count, pattern IDs |
| 128-191 | DWord | 4 bytes fixed | Tempo, colors, file format |
| 192-207 | Text | Variable (VarInt prefix) | Strings, file paths |
| 208-255 | Data | Variable (VarInt prefix) | Structured data, arrays |

**Diagram: Event ID to Type Mapping**

```mermaid
graph LR
    ID["Event ID<br/>(0-255)"]
    
    subgraph "Fixed Size"
        BYTE["ByteEventBase<br/>(0-63)<br/>1 byte"]
        WORD["WordEventBase<br/>(64-127)<br/>2 bytes"]
        DWORD["DWordEventBase<br/>(128-191)<br/>4 bytes"]
    end
    
    subgraph "Variable Size"
        TEXT["StrEventBase<br/>(192-207)<br/>VarInt + string"]
        DATA["Data Events<br/>(208-255)<br/>VarInt + bytes"]
    end
    
    ID -->|"0-63"| BYTE
    ID -->|"64-127"| WORD
    ID -->|"128-191"| DWORD
    ID -->|"192-207"| TEXT
    ID -->|"208-255"| DATA
    
    BYTE --> U8["U8Event"]
    BYTE --> I8["I8Event"]
    BYTE --> BOOL["BoolEvent"]
    
    WORD --> U16["U16Event"]
    WORD --> I16["I16Event"]
    
    DWORD --> U32["U32Event"]
    DWORD --> I32["I32Event"]
    DWORD --> F32["F32Event"]
    DWORD --> COLOR["ColorEvent"]
    DWORD --> TUPLE["U16TupleEvent"]
    
    TEXT --> ASCII["AsciiEvent"]
    TEXT --> UNICODE["UnicodeEvent"]
    
    DATA --> STRUCT["StructEventBase"]
    DATA --> LIST["ListEventBase"]
    DATA --> UNK["UnknownDataEvent"]
```

**Sources**: [pyflp/_events.py:41-51](), [pyflp/_events.py:167-277]()

---

### EventBase Class Hierarchy

All event types inherit from `EventBase[T]`, which provides:

- **Parsing**: Constructor takes `id: EventEnum` and `data: bytes`, parses using `STRUCT` attribute
- **Serialization**: `__bytes__()` builds binary representation with ID byte and optional VarInt length
- **Equality**: `__eq__()` and `__ne__()` compare both ID and value
- **Size calculation**: `size` property returns serialized byte count

**Diagram: Event Type Hierarchy**

```mermaid
graph TB
    BASE["EventBase[T]<br/>Generic ABC"]
    
    subgraph "Fixed Size Events"
        BYTE["ByteEventBase<br/>ALLOWED_IDS: 0-63"]
        WORD["WordEventBase<br/>ALLOWED_IDS: 64-127"]
        DWORD["DWordEventBase<br/>ALLOWED_IDS: 128-191"]
    end
    
    subgraph "Variable Size Events"
        STR["StrEventBase<br/>ALLOWED_IDS: 192-207"]
        STRUCT["StructEventBase<br/>AnyDict protocol"]
        LIST["ListEventBase<br/>AnyList protocol"]
    end
    
    subgraph "Concrete Types"
        U8["U8Event<br/>STRUCT: Int8ul"]
        BOOL["BoolEvent<br/>STRUCT: Flag"]
        I8["I8Event<br/>STRUCT: Int8sl"]
        
        U16["U16Event<br/>STRUCT: Int16ul"]
        I16["I16Event<br/>STRUCT: Int16sl"]
        
        U32["U32Event<br/>STRUCT: Int32ul"]
        I32["I32Event<br/>STRUCT: Int32sl"]
        F32["F32Event<br/>STRUCT: Float32l"]
        COLOR["ColorEvent<br/>STRUCT: Bytes(4)"]
        
        ASCII["AsciiEvent<br/>STRUCT: GreedyString(ascii)"]
        UNICODE["UnicodeEvent<br/>STRUCT: GreedyString(utf-16-le)"]
    end
    
    BASE --> BYTE
    BASE --> WORD
    BASE --> DWORD
    BASE --> STR
    BASE --> STRUCT
    BASE --> LIST
    
    BYTE --> U8
    BYTE --> BOOL
    BYTE --> I8
    
    WORD --> U16
    WORD --> I16
    
    DWORD --> U32
    DWORD --> I32
    DWORD --> F32
    DWORD --> COLOR
    
    STR --> ASCII
    STR --> UNICODE
```

**Sources**: [pyflp/_events.py:102-162](), [pyflp/_events.py:167-326]()

---

### EventEnum

`EventEnum` is an `IntEnum` that maps event IDs to their designated types. It uses a custom metaclass to support:

- **Dynamic member creation**: Unknown IDs in range 0-255 create pseudo-members automatically
- **Subclass lookup**: `_missing_()` searches subclasses before creating new members
- **Type association**: Each member stores `(id, type)` tuple

```python
# Example: ChannelID inherits EventEnum
class ChannelID(EventEnum):
    IsEnabled = (0, BoolEvent)      # ID 0, boolean
    Type = (21, U8Event)            # ID 21, unsigned byte
    New = (WORD, U16Event)          # ID 64, unsigned word
    FineTune = (DWORD + 14, I32Event)  # ID 142, signed dword
    Name = TEXT + 1                 # ID 193, string (type inferred)
    Parameters = (DATA + 7, ParametersEvent)  # ID 215, structured
```

**Sources**: [pyflp/_events.py:53-100](), [pyflp/channel.py:315-375]()

---

### Structured Events

`StructEventBase` and `ListEventBase` handle complex data:

**StructEventBase** - Fixed-size structured data using `construct`:
- Implements `AnyDict` protocol for dict-like access
- `value` attribute is a `construct.Container`
- `__setitem__()` validates key existence and non-None values
- Used for single records like channel parameters, insert flags

**ListEventBase** - Arrays of structured data:
- Implements `AnyList` protocol for list-like access
- `value` attribute is a list of `construct.Container` objects
- `SIZES` attribute provides manual `sizeof()` overrides for version differences
- Used for note arrays, automation points, playlist items

**Diagram: Structured Event Parsing**

```mermaid
graph LR
    BYTES["Binary Data<br/>(VarInt + payload)"]
    
    subgraph "StructEventBase"
        PARSE1["construct.parse()"]
        CONT1["Container<br/>(dict-like)"]
        DICT["AnyDict protocol<br/>__getitem__<br/>__setitem__"]
    end
    
    subgraph "ListEventBase"
        PARSE2["construct.parse()"]
        CONT2["List[Container]<br/>(list of dicts)"]
        LIST["AnyList protocol<br/>__getitem__<br/>__iter__"]
    end
    
    BYTES -->|"StructEventBase.__init__()"| PARSE1
    PARSE1 --> CONT1
    CONT1 --> DICT
    
    BYTES -->|"ListEventBase.__init__()"| PARSE2
    PARSE2 --> CONT2
    CONT2 --> LIST
```

**Sources**: [pyflp/_events.py:328-379](), [pyflp/channel.py:84-120](), [pyflp/pattern.py:49-85]()

---

## EventTree Architecture

### IndexedEvent Wrapper

Events are wrapped in `IndexedEvent` dataclass before storage:

```python
@dataclass(order=True)
class IndexedEvent:
    r: int              # Root index (file position)
    e: AnyEvent         # The actual event (not compared)
```

The `r` field preserves the original file order, enabling:
- Round-trip serialization without reordering
- Efficient position tracking for insert/remove operations
- Sorted storage by file position

**Sources**: [pyflp/_events.py:387-394]()

---

### EventTree Class

`EventTree` is a container that stores `IndexedEvent` objects in a `SortedList` and maintains parent-child relationships. It provides:

**Core Attributes**:
- `lst: SortedList[IndexedEvent]` - Sorted by root index
- `parent: EventTree | None` - Immediate ancestor
- `root: EventTree` - Topmost parent
- `children: list[EventTree]` - Child subtrees

**Key Properties**:
- `ids: frozenset[EventEnum]` - Unique event IDs present
- `indexes: frozenset[int]` - Root indexes of all events

**Diagram: EventTree Structure**

```mermaid
graph TB
    ROOT["Root EventTree<br/>All project events<br/>lst: SortedList"]
    
    subgraph "Children (Mutable Views)"
        CHANNEL["Channel Subtree<br/>ChannelID events only"]
        PATTERN["Pattern Subtree<br/>PatternID events only"]
        MIXER["Mixer Subtree<br/>InsertID + SlotID events"]
    end
    
    subgraph "Grandchildren"
        SLOT1["Slot 1 Subtree<br/>SlotID.Index == 0"]
        SLOT2["Slot 2 Subtree<br/>SlotID.Index == 1"]
        
        NOTE1["Note Group 1"]
        NOTE2["Note Group 2"]
    end
    
    ROOT -->|"subtree(lambda e: e.id in ChannelID)"| CHANNEL
    ROOT -->|"subtree(lambda e: e.id in PatternID)"| PATTERN
    ROOT -->|"subtree(lambda e: e.id in (InsertID, SlotID))"| MIXER
    
    MIXER -->|"divide(SlotID.Index, ...)"| SLOT1
    MIXER -->|"divide(SlotID.Index, ...)"| SLOT2
    
    PATTERN -->|"group(*TimeMarkerID)"| NOTE1
    PATTERN -->|"group(*TimeMarkerID)"| NOTE2
```

**Sources**: [pyflp/_events.py:407-602](), [CHANGELOG.md:213-223]()

---

### Parent-Child Propagation

The `_recursive()` method ensures mutations propagate through the hierarchy:

```python
def _recursive(self, action: Callable[[EventTree], None]) -> None:
    """Recursively performs action on self and all parents."""
    action(self)
    ancestor = self.parent
    while ancestor is not None:
        action(ancestor)
        ancestor = ancestor.parent
```

**Mutation operations** (`insert`, `remove`, `pop`) use `_recursive()` to:
1. Apply change to current tree
2. Walk up to parent, apply change
3. Repeat until root is reached

**Index shifting**: When inserting/removing events, all `IndexedEvent.r` values at or after the affected position are shifted to prevent collisions:

```python
def insert(self, pos: int, e: AnyEvent) -> None:
    rootidx = sorted(self.indexes)[pos] if len(self) else 0
    
    # Shift all indexes >= rootidx by +1
    for ie in self.root.lst:
        if ie.r >= rootidx:
            ie.r += 1
    
    # Add to self and all parents
    self._recursive(lambda et: et.lst.add(IndexedEvent(rootidx, e)))
```

**Sources**: [pyflp/_events.py:463-470](), [pyflp/_events.py:517-527]()

---

## EventTree Operations

### Filtering Operations

**`subtree(select: Callable) -> EventTree`** - Create mutable view with custom filter:

```python
def subtree(self, select: Callable[[AnyEvent], bool | None]) -> EventTree:
    """Returns a mutable view containing events where select returned True."""
    el: list[IndexedEvent] = []
    for ie in self.lst:
        if select(ie.e):
            el.append(ie)
    obj = EventTree(self, el)
    self.children.append(obj)
    return obj
```

Usage example from `Project.channels`:
```python
def select(e: AnyEvent) -> bool | None:
    if e.id == InsertID.Flags:
        return False  # Stop at first insert
    if e.id in (*ChannelID, *DisplayGroupID, *PluginID, *RackID):
        return True
return ChannelRack(self.events.subtree(select), ...)
```

**Sources**: [pyflp/_events.py:553-566](), [pyflp/project.py:209-222]()

---

### Grouping Operations

**`divide(separator: EventEnum, *ids: EventEnum) -> Iterator[EventTree]`** - Split events by separator:

Yields subtrees where each begins with a `separator` event and continues until the next separator. Used to separate channels, patterns, tracks:

```python
# Example: Split channels (each starts with ChannelID.New)
for channel_tree in root.divide(ChannelID.New, *ChannelID):
    yield Channel(channel_tree)
```

**`group(*ids: EventEnum) -> Iterator[EventTree]`** - Zip events by ID:

Yields subtrees containing one event of each ID, aligned by occurrence order. Used for envelopes, LFOs:

```python
# Example: Group envelope events (5 IDs per envelope)
for env_tree in events.group(
    EnvelopeID.Predelay,
    EnvelopeID.Attack,
    EnvelopeID.Hold,
    EnvelopeID.Decay,
    EnvelopeID.Release
):
    yield Envelope(env_tree)
```

**`separate(id: EventEnum) -> Iterator[EventTree]`** - One subtree per event:

Yields a separate `EventTree` for each occurrence of the specified event ID.

**Sources**: [pyflp/_events.py:479-516](), [pyflp/_events.py:548-551](), [pyflp/channel.py:1217-1225]()

---

### Iteration and Access

**`get(*ids: EventEnum) -> Iterator[AnyEvent]`** - Iterate events by ID:
```python
for event in tree.get(ChannelID.Pan, ChannelID.Volume):
    # Process pan or volume events
```

**`first(id: EventEnum) -> AnyEvent`** - Get first event with ID (raises `KeyError` if missing):
```python
pan_event = channel_tree.first(ChannelID.Pan)
```

**`count(id: EventEnum) -> int`** - Count occurrences of event ID:
```python
num_channels = root.count(ChannelID.New)
```

**`__contains__(id: EventEnum) -> bool`** - Check if ID exists:
```python
if ChannelID.Pan in channel_tree:
    # Has pan event
```

**Sources**: [pyflp/_events.py:435-509]()

---

### Multi-iteration with subtrees()

**`subtrees(select: Callable, repeat: int) -> Iterator[EventTree]`** - Repeatedly yield subtrees:

Similar to `subtree()` but yields multiple trees. The `select` function returns:
- `True`: Include event in current subtree
- `False`: Yield current subtree and start a new one with this event
- `None`: Skip event

Used for arrangements and patterns:

```python
def select(e: AnyEvent) -> bool | None:
    if e.id == ArrangementID.New:
        return False  # Start new arrangement
    if e.id in (*ArrangementID, *TrackID, *TimeMarkerID):
        return True
    # else: None (skip)

for arr_tree in root.subtrees(select, num_arrangements):
    yield Arrangement(arr_tree)
```

**Sources**: [pyflp/_events.py:568-593](), [pyflp/arrangement.py:458-479]()

---

## Event Serialization

When saving a project, `EventTree` is serialized by:

1. **Sorting by root index**: `SortedList` maintains order automatically
2. **Converting to bytes**: Each `IndexedEvent.e` is converted via `__bytes__()`
3. **Building chunk**: Events are concatenated into the FLdt data chunk

The root `EventTree` contains all events at their original positions, so serialization produces identical output to the input (null check passes).

**Diagram: Round-trip Flow**

```mermaid
graph LR
    FLP1["FLP File<br/>(binary)"]
    PARSE["parse()"]
    ROOT["Root EventTree<br/>(sorted by r)"]
    
    subgraph "Model Operations"
        MODELS["Models access<br/>via subtrees"]
        MODIFY["Mutations propagate<br/>via _recursive()"]
    end
    
    SAVE["save()"]
    FLP2["FLP File<br/>(binary)"]
    
    FLP1 --> PARSE
    PARSE -->|"Create IndexedEvent<br/>for each event"| ROOT
    ROOT --> MODELS
    MODELS --> MODIFY
    MODIFY -->|"Changes reach root"| ROOT
    ROOT --> SAVE
    SAVE -->|"Serialize by r index"| FLP2
    
    FLP1 -.->|"Identical bytes<br/>(null check)"| FLP2
```

**Sources**: [pyflp/__init__.py:70-94](), [tests/test_project.py:62-67]()

---

## Usage Examples

### Creating a Channel Subtree

From [pyflp/project.py:209-222]():

```python
def select(e: AnyEvent) -> bool | None:
    if e.id == InsertID.Flags:
        return False  # First insert marks end of channels
    if e.id in (*ChannelID, *DisplayGroupID, *PluginID, *RackID):
        return True

channel_events = root.subtree(select)
return ChannelRack(channel_events, channel_count=self.channel_count)
```

### Dividing Patterns

From [pyflp/pattern.py:340-355]():

```python
# Patterns use divide to separate by PatternID.New
tmp_dict = defaultdict(list)
for ie in self.events.lst:
    if ie.e.id == PatternID.New:
        cur_pat_id = ie.e.value
    if ie.e.id in (*PatternID, *TimeMarkerID):
        tmp_dict[cur_pat_id].append(ie)

for events in tmp_dict.values():
    et = EventTree(self.events, events)
    self.events.children.append(et)
    yield Pattern(et)
```

### Grouping Envelopes

From [pyflp/channel.py:1217-1225]():

```python
def envelopes(self) -> dict[EnvelopeName, Envelope]:
    result: dict[EnvelopeName, Envelope] = {}
    for name, id in ENVELOPE_NAMES.items():
        if id in self.events.ids:
            # Each envelope has 5 event IDs - group them
            for et in self.events.group(*ENVELOPE_IDS):
                result[name] = Envelope(et)
    return result
```

**Sources**: [pyflp/project.py:209-222](), [pyflp/pattern.py:340-355](), [pyflp/channel.py:1217-1225]()

---

## Key Design Principles

### Mutable Views

`EventTree` subtrees are **views**, not copies. All subtrees share references to the same `IndexedEvent` objects. Mutations propagate via `_recursive()`, ensuring consistency across all views.

**Benefits**:
- **Memory efficiency**: No event duplication
- **Automatic synchronization**: Changes visible to all views
- **Flexibility**: Models can create ad-hoc views without performance penalty

### Lazy Evaluation

Events are parsed during `pyflp.parse()`, but models only validate/access them when properties are read. This enables:
- Fast initial parsing
- Minimal memory overhead for unused properties
- Graceful handling of unknown events

### Non-destructive Editing

The `IndexedEvent.r` field preserves original file positions. When serializing:
- Events are written in their original order
- Unchanged projects produce byte-identical output
- Round-trip fidelity is guaranteed (null check passes)

**Sources**: [CHANGELOG.md:213-223](), [CHANGELOG.md:416-427](), [tests/test_project.py:62-67]()

---

## Performance Characteristics

**EventTree Operations** (from [CHANGELOG.md:135-136]()):

| Operation | Complexity | Notes |
|-----------|-----------|-------|
| `__contains__` | O(n) | Iterates through list |
| `first()` | O(n) | Stops at first match |
| `get()` | O(n) | Yields matching events |
| `count()` | O(n) | Counts matches |
| `insert()` | O(n) | Shifts indexes, sorted insert |
| `remove()`/`pop()` | O(n) | Shifts indexes, removes from list |
| `subtree()` | O(n) | Filters events |

**SortedList** (from `sortedcontainers` library):
- Insert: O(log n)
- Remove: O(log n)
- Iteration: O(n)

The 10% performance boost mentioned in [CHANGELOG.md:135]() was from switching to `SortedList` from a previous dict-based implementation.

**Sources**: [CHANGELOG.md:135-136](), [pyflp/_events.py:424-425]()

---

# Page: Model Layer & Descriptors

# Model Layer & Descriptors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/architecture.rst](docs/architecture.rst)
- [docs/architecture/flp-format.rst](docs/architecture/flp-format.rst)
- [docs/architecture/how-it-works.rst](docs/architecture/how-it-works.rst)
- [docs/features.rst](docs/features.rst)
- [docs/guides.rst](docs/guides.rst)
- [docs/guides/reversing.rst](docs/guides/reversing.rst)
- [docs/limitations.rst](docs/limitations.rst)
- [docs/reference.rst](docs/reference.rst)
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
- [tests/assets/FL 20.8.4.flp](tests/assets/FL 20.8.4.flp)
- [tests/test_arrangement.py](tests/test_arrangement.py)
- [tests/test_channel.py](tests/test_channel.py)
- [tests/test_events.py](tests/test_events.py)
- [tests/test_mixer.py](tests/test_mixer.py)
- [tests/test_pattern.py](tests/test_pattern.py)
- [tests/test_project.py](tests/test_project.py)

</details>



The Model Layer provides a high-level, object-oriented interface over PyFLP's event-based data structure. Rather than working directly with events and EventTree, users interact with domain models like `Project`, `Channel`, `Pattern`, and `Mixer`. **Descriptors** act as the bridge, translating property access on models into event operations on the underlying EventTree. This layer enables a natural Python API while maintaining the flexibility and efficiency of the event system.

For information about the EventTree data structure that models operate on, see [Event System & EventTree](#3.1). For the binary format that events represent, see [FLP Binary Format](#3.3).

---

## Model Architecture

Models in PyFLP are **stateless views** over event data. They do not store attributes in instance variables; instead, all property access is mediated through descriptors that read from and write to the EventTree. This design ensures that models remain synchronized with the underlying event data and enables multiple models to reference the same events without duplication.

### Model Type Hierarchy

```mermaid
graph TB
    ModelBase["ModelBase<br/>[_models.py:40]"]
    EventModel["EventModel<br/>[_models.py:73]<br/>Has EventTree"]
    ItemModel["ItemModel<br/>[_models.py:45]<br/>Wraps Struct Container"]
    
    Project["Project<br/>[project.py:144]"]
    Channel["Channel<br/>[channel.py:1142]"]
    Pattern["Pattern<br/>[pattern.py:234]"]
    Mixer["Mixer<br/>[mixer.py:560]"]
    Insert["Insert<br/>[mixer.py:375]"]
    Track["Track<br/>[arrangement.py:248]"]
    
    Note["Note<br/>[pattern.py:110]"]
    PLItemBase["PLItemBase<br/>[arrangement.py:176]"]
    AutomationPoint["AutomationPoint<br/>[channel.py:1109]"]
    
    ModelBase --> EventModel
    ModelBase --> ItemModel
    
    EventModel --> Project
    EventModel --> Channel
    EventModel --> Pattern
    EventModel --> Mixer
    EventModel --> Insert
    EventModel --> Track
    
    ItemModel --> Note
    ItemModel --> PLItemBase
    ItemModel --> AutomationPoint
    
    style EventModel fill:#e1f5ff
    style ItemModel fill:#fff4e1
```

**Sources**: [pyflp/_models.py:40-83](), [pyflp/project.py:144](), [pyflp/channel.py:1142](), [pyflp/pattern.py:234](), [pyflp/mixer.py:560](), [pyflp/arrangement.py:248]()

### EventModel: Models with EventTree

`EventModel` subclasses hold a reference to an `EventTree` and use descriptors to access events within it. All major domain models (`Project`, `Channel`, `Pattern`, etc.) inherit from `EventModel`.

```mermaid
graph LR
    User["User Code"]
    Model["Channel Instance"]
    EventTree["EventTree<br/>(events attribute)"]
    Events["Indexed Events"]
    
    User -->|"channel.volume"| Model
    Model -->|"Descriptor accesses"| EventTree
    EventTree -->|"Contains"| Events
    Model -->|"Stores reference"| EventTree
    
    style Model fill:#e1f5ff
```

**Constructor Pattern**:
```python
# From channel.py:1142-1145
class Channel(EventModel):
    def __init__(self, events: EventTree, **kw: Unpack[_ChannelKW]) -> None:
        super().__init__(events, **kw)
```

The `events` attribute provides access to the underlying EventTree, while keyword arguments (`**kw`) store non-event metadata like version information.

**Sources**: [pyflp/_models.py:73-76](), [pyflp/channel.py:1142-1145]()

### ItemModel: Wrappers for Struct Containers

`ItemModel` subclasses wrap individual items from `ListEventBase` or fields from `StructEventBase`. Unlike `EventModel`, they don't have their own EventTree but reference a parent event and an index within it. Examples include `Note` (wraps items in `NotesEvent`), `PLItemBase` (wraps playlist items), and `AutomationPoint`.

```mermaid
graph TB
    Pattern["Pattern<br/>(EventModel)"]
    NotesEvent["NotesEvent<br/>(ListEventBase)"]
    Container1["Container[0]<br/>(construct.Container)"]
    Container2["Container[1]<br/>(construct.Container)"]
    Note1["Note Instance<br/>(ItemModel)"]
    Note2["Note Instance<br/>(ItemModel)"]
    
    Pattern -->|"events.first(PatternID.Notes)"| NotesEvent
    NotesEvent -->|"Contains list"| Container1
    NotesEvent -->|"Contains list"| Container2
    Note1 -->|"_item=Container[0]<br/>_index=0<br/>_parent=NotesEvent"| Container1
    Note2 -->|"_item=Container[1]<br/>_index=1<br/>_parent=NotesEvent"| Container2
    
    style Note1 fill:#fff4e1
    style Note2 fill:#fff4e1
```

**Constructor Pattern**:
```python
# From _models.py:48-59
class ItemModel(ModelBase, Generic[VE]):
    def __init__(self, item: c.Container[Any], index: int, parent: VE, **kw: Any):
        self._item = item      # The parsed struct
        self._index = index    # Position in parent list
        self._parent = parent  # Reference to ListEventBase
```

When a property is set via `__setitem__`, changes propagate back:
```python
# From _models.py:64-70
def __setitem__(self, prop: str, value: Any) -> None:
    self._item[prop] = value
    self._parent[self._index] = self._item  # Write back to parent
```

**Sources**: [pyflp/_models.py:45-71](), [pyflp/pattern.py:110-220](), [pyflp/arrangement.py:176-200]()

---

## Descriptor System

Descriptors are Python classes that implement the descriptor protocol (`__get__`, `__set__`, `__delete__`). In PyFLP, descriptors bridge model properties to event data. When you access `channel.volume`, a descriptor retrieves the value from the appropriate event; when you set it, the descriptor updates the event.

### Descriptor Type Taxonomy

```mermaid
graph TB
    PropBase["PropBase<br/>[_descriptors.py:55]<br/>Abstract Base"]
    
    EventProp["EventProp<br/>Direct event.value access"]
    StructProp["StructProp<br/>Access struct fields"]
    FlagProp["FlagProp<br/>Check enum flags"]
    NestedProp["NestedProp<br/>Create nested models"]
    
    SpecialProps["Special Descriptors"]
    KWProp["KWProp<br/>Keyword argument access"]
    PluginProp["PluginProp<br/>Dynamic type resolution"]
    
    PropBase --> EventProp
    PropBase --> StructProp
    PropBase --> FlagProp
    PropBase --> NestedProp
    
    SpecialProps --> KWProp
    SpecialProps --> PluginProp
    
    style PropBase fill:#ffd1dc
    style SpecialProps fill:#d1e7dd
```

**Sources**: [pyflp/_descriptors.py:55-226]()

### Property Access Flow

The following diagram shows how a property read/write flows from user code through descriptors to events:

```mermaid
sequenceDiagram
    participant User
    participant Descriptor as "Descriptor<br/>(e.g., EventProp)"
    participant Model as "Channel Instance"
    participant EventTree
    participant Event as "U32Event"
    
    User->>Descriptor: channel.volume (read)
    Descriptor->>Model: __get__(channel, Channel)
    Descriptor->>Descriptor: _get_event(channel)
    Descriptor->>EventTree: events.first(ChannelID.Volume)
    EventTree-->>Descriptor: U32Event instance
    Descriptor->>Event: event.value
    Event-->>Descriptor: 12800
    Descriptor-->>User: 12800
    
    User->>Descriptor: channel.volume = 10000 (write)
    Descriptor->>Model: __set__(channel, 10000)
    Descriptor->>Descriptor: _get_event(channel)
    Descriptor->>EventTree: events.first(ChannelID.Volume)
    EventTree-->>Descriptor: U32Event instance
    Descriptor->>Event: event.value = 10000
    Descriptor-->>User: (property set)
```

**Sources**: [pyflp/_descriptors.py:95-119]()

---

## Core Descriptor Types

### EventProp: Direct Event Value Access

`EventProp` provides direct access to an event's `value` attribute. It's used for simple properties that map one-to-one with a single event.

**Declaration Syntax**:
```python
# From channel.py:1206
volume = EventProp[int](ChannelID.Volume)
pan = EventProp[int](ChannelID.Pan)
name = EventProp[str](ChannelID.Name)
```

**Implementation**:
```python
# From _descriptors.py:192-199
class EventProp(PropBase[T]):
    def _get(self, ev_or_ins: AnyEvent) -> T | None:
        return ev_or_ins.value
    
    def _set(self, ev_or_ins: AnyEvent, value: T) -> None:
        ev_or_ins.value = value
```

**Fallback to Multiple IDs**:
EventProp supports checking multiple event IDs in order, useful when properties moved between IDs across FL versions:
```python
# From project.py:224
comments = EventProp[str](ProjectID.Comments, ProjectID._RTFComments)
```

**Sources**: [pyflp/_descriptors.py:192-199](), [pyflp/channel.py:1206-1208](), [pyflp/project.py:224]()

### StructProp: Structured Event Field Access

`StructProp` accesses specific fields within `StructEventBase` instances. These events contain multiple related values parsed via `construct`.

**Declaration Syntax**:
```python
# From channel.py:451-471
class Arp(EventModel):
    chord = StructProp[int]()  # Auto-derives field name from property name
    direction = StructProp[ArpDirection]()
    gate = StructProp[float]()
```

For nested fields:
```python
# From channel.py:560-567
class Filter(EventModel):
    mod_x = StructProp[int](ChannelID.Levels, prop="filter.mod_x")
    mod_y = StructProp[int](ChannelID.Levels, prop="filter.mod_y")
    type = StructProp[FilterType](ChannelID.Levels, prop="filter.type")
```

**Implementation**:
```python
# From _descriptors.py:214-225
class StructProp(PropBase[T], NamedPropMixin):
    def __init__(self, *ids: EventEnum, prop: str | None = None, **kwds: Any):
        super().__init__(*ids, **kwds)
        NamedPropMixin.__init__(self, prop)
    
    def _get(self, ev_or_ins: ItemModel[Any]) -> T | None:
        return ev_or_ins[self._prop]
    
    def _set(self, ev_or_ins: ItemModel[Any], value: T) -> None:
        ev_or_ins[self._prop] = value
```

The `NamedPropMixin` uses `__set_name__` to automatically derive the field name:
```python
# From _descriptors.py:46-52
class NamedPropMixin:
    def __init__(self, prop: str | None = None):
        self._prop = prop or ""
    
    def __set_name__(self, _: Any, name: str):
        if not self._prop:
            self._prop = name  # Use property name if not specified
```

**Sources**: [pyflp/_descriptors.py:214-225](), [pyflp/_descriptors.py:46-52](), [pyflp/channel.py:451-471](), [pyflp/channel.py:560-567]()

### FlagProp: Enum Flag Checking

`FlagProp` checks whether a specific flag is set in an `IntFlag` enum value. It's commonly used for boolean properties stored as bitfields.

**Declaration Syntax**:
```python
# From channel.py:677-702
class FX(EventModel):
    clip = FlagProp(_FXFlags.Clip, ChannelID.FXFlags)
    fade_stereo = FlagProp(_FXFlags.FadeStereo, ChannelID.FXFlags)
    reverse = FlagProp(_FXFlags.Reverse, ChannelID.FXFlags)
    swap_stereo = FlagProp(_FXFlags.SwapStereo, ChannelID.FXFlags)
```

For flags within structs:
```python
# From channel.py:871-872
synced = FlagProp(_EnvLFOFlags.EnvelopeTempoSync)  # No ID; uses parent event
```

**Inverted Flags**:
```python
# From mixer.py:421
bypassed = FlagProp(_InsertFlags.EnableEffects, InsertID.Flags, inverted=True)
```

**Implementation**:
```python
# From _descriptors.py:146-169
def _get(self, ev_or_ins: Any) -> bool | None:
    flags = ev_or_ins[self._prop] if isinstance(ev_or_ins, (ItemModel, StructEventBase)) else ev_or_ins.value
    if flags is not None:
        retbool = self._flag in self._flag_type(flags)
        return not retbool if self._inverted else retbool

def _set(self, ev_or_ins: Any, value: bool) -> None:
    if self._inverted:
        value = not value
    
    if isinstance(ev_or_ins, (ItemModel, StructEventBase)):
        if value:
            ev_or_ins[self._prop] |= self._flag
        else:
            ev_or_ins[self._prop] &= ~self._flag
```

**Sources**: [pyflp/_descriptors.py:121-169](), [pyflp/channel.py:677-702](), [pyflp/mixer.py:421]()

### NestedProp: Nested Model Creation

`NestedProp` creates nested model instances on-the-fly by filtering the parent's EventTree to events matching specified IDs. This enables hierarchical model structures.

**Declaration Syntax**:
```python
# From arrangement.py:542-544
time_signature = NestedProp(
    TimeSignature, 
    ArrangementsID.TimeSigNum, 
    ArrangementsID.TimeSigBeat
)
```

```python
# From channel.py:745
reverb = NestedProp[Reverb](Reverb, ChannelID.Reverb)
```

**Implementation**:
```python
# From _descriptors.py:202-211
class NestedProp(ROProperty[EMT_co]):
    def __init__(self, type: type[EMT_co], *ids: EventEnum):
        self._ids = ids
        self._type = type
    
    def __get__(self, ins: EventModel, owner: Any = None) -> EMT_co:
        if owner is None:
            return NotImplemented
        return self._type(ins.events.subtree(lambda e: e.id in self._ids))
```

This creates a filtered subtree view and passes it to the nested model's constructor. The subtree remains connected to the parent tree, so modifications propagate.

**Sources**: [pyflp/_descriptors.py:202-211](), [pyflp/arrangement.py:542-544](), [pyflp/channel.py:745]()

---

## Advanced Descriptor Patterns

### KWProp: Keyword Argument Access

Some properties are stored as constructor keyword arguments rather than events. `KWProp` provides access to these:

```python
# From project.py:246-247
format = KWProp[FileFormat]()
ppq = KWProp[int]()
```

**Implementation**:
```python
# From _descriptors.py:172-189
class KWProp(NamedPropMixin, RWProperty[T]):
    def __get__(self, ins: ModelBase | None, owner: Any = None) -> T | Self:
        if ins is None:
            return self
        return ins._kw[self._prop]
    
    def __set__(self, ins: ModelBase, value: T) -> None:
        if self._prop not in ins._kw:
            raise KeyError(self._prop)
        ins._kw[self._prop] = value
```

**Sources**: [pyflp/_descriptors.py:172-189](), [pyflp/project.py:246-247]()

### PluginProp: Dynamic Type Resolution

`PluginProp` performs runtime type resolution for plugins, creating different model types based on the plugin's internal name. See [Plugin System](#3.4) for full details.

```python
# From channel.py:1217-1220
plugin = PluginProp(Sampler, BooBass, FruitKick, Plucked)
```

**Type Resolution Logic**:
```mermaid
graph TB
    Access["User accesses<br/>channel.plugin"]
    GetData["Get PluginID.Data event"]
    CheckType{"Event type?"}
    
    Unknown["UnknownDataEvent"]
    BooBassEv["BooBassEvent"]
    FruitKickEv["FruitKickEvent"]
    PluckedEv["PluckedEvent"]
    
    GenericModel["Return _PluginBase"]
    BooBassModel["Return BooBass model"]
    FruitKickModel["Return FruitKick model"]
    PluckedModel["Return Plucked model"]
    
    Access --> GetData
    GetData --> CheckType
    
    CheckType -->|"isinstance check"| Unknown
    CheckType -->|"isinstance check"| BooBassEv
    CheckType -->|"isinstance check"| FruitKickEv
    CheckType -->|"isinstance check"| PluckedEv
    
    Unknown --> GenericModel
    BooBassEv --> BooBassModel
    FruitKickEv --> FruitKickModel
    PluckedEv --> PluckedModel
```

**Sources**: [pyflp/_descriptors.py](), [pyflp/plugin.py:415-448](), [pyflp/channel.py:1217-1220]()

---

## Lazy Evaluation

A core design principle of PyFLP models is **lazy evaluation**: properties are not validated at model construction time. Instead, validation happens when a property is accessed. This approach:

1. **Enables partial parsing**: Models can be created even if some events are missing
2. **Improves performance**: No upfront validation cost for unused properties
3. **Simplifies error handling**: Errors occur at access time, making stack traces clearer

### Default Values

Descriptors support default values for missing events:

```python
# From channel.py:1047
root_note = EventProp[int](ChannelID.RootNote, default=60)
```

```python
# From pattern.py:289
looped = EventProp[bool](PatternID.Looped, default=False)
```

When the event is not present in the EventTree, the descriptor returns the default value instead of `None`.

**Sources**: [pyflp/channel.py:1047](), [pyflp/pattern.py:289]()

### None Handling

If no default is specified and the event is missing, descriptors return `None`. User code must handle this:

```python
# From mixer.py:438-448
@property
def dock(self) -> InsertDock | None:
    try:
        event = cast(InsertFlagsEvent, self.events.first(InsertID.Flags))
    except KeyError:
        return None
    # ... process flags ...
```

**Sources**: [pyflp/mixer.py:438-448]()

### Read-Only Properties

Some properties cannot be set because the underlying event is never created by FL Studio:

```python
# From _descriptors.py:55-59
class PropBase(abc.ABC, RWProperty[T]):
    def __init__(self, *ids: EventEnum, default: T | None = None, readonly: bool = False):
        self._readonly = readonly
```

Setting a read-only property or a property whose event is missing raises `PropertyCannotBeSet`:

```python
# From _descriptors.py:109-118
@final
def __set__(self, ins: Any, value: T) -> None:
    if self._readonly:
        raise PropertyCannotBeSet(*self._ids)
    
    event: Any = self._get_event(ins)
    if event is not None:
        self._set(event, value)
    else:
        raise PropertyCannotBeSet(*self._ids)
```

**Sources**: [pyflp/_descriptors.py:55-118](), [pyflp/exceptions.py:58-60]()

---

## Property Declaration Examples

### Simple Properties

| Property Type | Event Type | Code Example |
|---------------|-----------|--------------|
| Integer | U32Event | `volume = EventProp[int](ChannelID.Volume)` |
| String | AsciiEvent/UnicodeEvent | `name = EventProp[str](ChannelID.Name)` |
| Boolean | BoolEvent | `enabled = EventProp[bool](ChannelID.IsEnabled)` |
| Color | ColorEvent | `color = EventProp[RGBA](ChannelID.Color)` |
| Enum | U8Event/U32Event | `type = EventProp[ChannelType](ChannelID.Type)` |

**Sources**: [pyflp/channel.py:1202-1215]()

### Struct Field Properties

```python
# From channel.py:788-869 - Envelope properties from StructEventBase
class Envelope(EventModel):
    enabled = StructProp[bool](prop="envelope.enabled")
    predelay = StructProp[int](prop="envelope.predelay")
    attack = StructProp[int](prop="envelope.attack")
    hold = StructProp[int](prop="envelope.hold")
    decay = StructProp[int](prop="envelope.decay")
    sustain = StructProp[int](prop="envelope.sustain")
    release = StructProp[int](prop="envelope.release")
```

**Sources**: [pyflp/channel.py:788-869]()

### Flag Properties

```python
# From channel.py:416-425 - Channel FX flags
class _FXFlags(enum.IntFlag):
    FadeStereo = 1 << 0
    Reverse = 1 << 1
    Clip = 1 << 2
    SwapStereo = 1 << 8

class FX(EventModel):
    fade_stereo = FlagProp(_FXFlags.FadeStereo, ChannelID.FXFlags)
    reverse = FlagProp(_FXFlags.Reverse, ChannelID.FXFlags)
```

**Sources**: [pyflp/channel.py:416-425](), [pyflp/channel.py:701-746]()

### Computed Properties

Some properties require custom logic beyond descriptor capabilities and are implemented as `@property`:

```python
# From mixer.py:510-525
@property
def routes(self) -> Iterator[int]:
    """Send volumes to routed inserts."""
    items = iter(cast(InsertRoutingEvent, self.events.first(InsertID.Routing)))
    for id, item in cast(_InsertItems, self._kw["params"]).own.items():
        if id >= _MixerParamsID.RouteVolStart:
            try:
                cond = next(items)
            except StopIteration:
                continue
            else:
                if cond:
                    yield item["msg"]
```

**Sources**: [pyflp/mixer.py:510-525]()

---

## Model Collections

Many models act as collections, providing iteration and indexing over child models. PyFLP uses a protocol-based approach for type-safety.

### ModelCollection Protocol

```python
# From _models.py:89-98
@runtime_checkable
class ModelCollection(Iterable[MT_co], Protocol[MT_co]):
    @overload
    def __getitem__(self, i: int | str) -> MT_co: ...
    
    @overload
    def __getitem__(self, i: slice) -> Sequence[MT_co]: ...
```

### Collection Implementation Pattern

```mermaid
graph TB
    User["User Code"]
    Collection["ChannelRack<br/>(ModelCollection)"]
    GetItem["__getitem__(i)"]
    Iter["__iter__()"]
    Divide["EventTree.divide()"]
    Channel["Channel Instance"]
    
    User -->|"channels[0]"| GetItem
    User -->|"for ch in channels"| Iter
    
    GetItem --> Collection
    Iter --> Collection
    
    Collection -->|"Filter & create subtrees"| Divide
    Divide -->|"Yields EventTree per channel"| Channel
    
    style Collection fill:#e1f5ff
```

**Example Implementation**:
```python
# From channel.py:1269-1294
class ChannelRack(EventModel, ModelCollection[Channel]):
    def __iter__(self) -> Iterator[Channel]:
        # Divide EventTree by ChannelID.New markers
        for ed in self.events.divide(ChannelID.New, *ChannelID, *PluginID):
            type_event = ed.first(ChannelID.Type)
            # Dynamic type selection based on ChannelType
            if type_event.value == ChannelType.Sampler:
                yield Sampler(ed)
            elif type_event.value == ChannelType.Instrument:
                yield Instrument(ed)
            # ... etc
    
    def __getitem__(self, i: int | str) -> Channel:
        for idx, channel in enumerate(self):
            if (isinstance(i, int) and idx == i) or i == channel.name:
                return channel
        raise ModelNotFound(i)
```

**Sources**: [pyflp/_models.py:89-98](), [pyflp/channel.py:1269-1294]()

### Slice Support

The `@supports_slice` decorator adds slice indexing to collections:

```python
# From _models.py:100-117
def supports_slice(func: Callable[[ModelCollection[MT_co], str | int | slice], MT_co]):
    @functools.wraps(func)
    def wrapper(self: Any, i: Any) -> MT_co | Sequence[MT_co]:
        if isinstance(i, slice):
            return [model for idx, model in enumerate(self) if idx in range(i.start, i.stop)]
        return func(self, i)
    return wrapper
```

**Usage**:
```python
# From mixer.py:582-598
class Mixer(EventModel, ModelCollection[Insert]):
    @supports_slice
    def __getitem__(self, i: int | str | slice) -> Insert:
        for idx, insert in enumerate(self):
            if (isinstance(i, int) and idx == i + 1) or i == insert.name:
                return insert
        raise ModelNotFound(i)
```

This enables: `mixer[0:5]` to get inserts 0 through 4.

**Sources**: [pyflp/_models.py:100-117](), [pyflp/mixer.py:582-598]()

---

## Change Propagation

Because models are views over EventTree, changes made through model properties automatically propagate to the underlying events and through the tree hierarchy.

### Write-Through to Events

```mermaid
sequenceDiagram
    participant User
    participant Descriptor
    participant Event
    participant EventTree
    participant Parent as "Parent EventTree"
    
    User->>Descriptor: channel.volume = 10000
    Descriptor->>Event: event.value = 10000
    Note over Event: Value changed in event
    Note over EventTree: Child tree sees change
    Note over Parent: Parent tree sees change
```

Changes to event values are immediately visible to all models referencing those events, because they all share the same event instances via EventTree's parent-child relationships.

### ItemModel Write-Back

For `ItemModel` subclasses wrapping struct items in list events, changes must be explicitly written back:

```python
# From _models.py:64-70
def __setitem__(self, prop: str, value: Any) -> None:
    self._item[prop] = value
    self._parent[self._index] = self._item  # Write back to parent event
```

This ensures the `ListEventBase` container is updated when an item changes.

**Sources**: [pyflp/_models.py:64-70]()

### Event Insertion and Removal

The EventTree's `insert()` and `remove()` methods propagate changes up through parent trees via the `_recursive` helper:

```python
# From _events.py:463-469
def _recursive(self, action: Callable[[EventTree], None]) -> None:
    """Recursively performs action on self and all parents."""
    action(self)
    ancestor = self.parent
    while ancestor is not None:
        action(ancestor)
        ancestor = ancestor.parent
```

This ensures that adding/removing events from a subtree updates all ancestor trees.

**Sources**: [pyflp/_events.py:463-469]()

---

## Summary

| Concept | Description | Key Files |
|---------|-------------|-----------|
| **Model** | Stateless view over EventTree providing domain-specific interface | `_models.py`, `channel.py`, `mixer.py` |
| **EventModel** | Models with an EventTree reference | `_models.py:73-83` |
| **ItemModel** | Models wrapping construct Containers | `_models.py:45-71` |
| **Descriptor** | Property access mediator between models and events | `_descriptors.py` |
| **EventProp** | Direct event value access | `_descriptors.py:192-199` |
| **StructProp** | Struct field access | `_descriptors.py:214-225` |
| **FlagProp** | Enum flag checking | `_descriptors.py:121-169` |
| **NestedProp** | Nested model creation | `_descriptors.py:202-211` |
| **Lazy Evaluation** | Properties validated at access time, not construction time | Throughout codebase |
| **ModelCollection** | Protocol for iterable/indexable model collections | `_models.py:89-98` |

The Model Layer and Descriptor system work together to provide a Pythonic interface over PyFLP's event-based architecture. Models remain lightweight and stateless, descriptors handle the complexity of event access, and lazy evaluation ensures flexibility and performance.

**Sources**: [pyflp/_models.py](), [pyflp/_descriptors.py](), [pyflp/channel.py](), [pyflp/mixer.py](), [pyflp/arrangement.py](), [pyflp/pattern.py](), [CHANGELOG.md:213-223](), [CHANGELOG.md:420-422]()

---

# Page: FLP Binary Format

# FLP Binary Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [CHANGELOG.md](CHANGELOG.md)
- [docs/architecture.rst](docs/architecture.rst)
- [docs/architecture/flp-format.rst](docs/architecture/flp-format.rst)
- [docs/architecture/how-it-works.rst](docs/architecture/how-it-works.rst)
- [docs/conf.py](docs/conf.py)
- [docs/features.rst](docs/features.rst)
- [docs/guides.rst](docs/guides.rst)
- [docs/guides/reversing.rst](docs/guides/reversing.rst)
- [docs/helping.rst](docs/helping.rst)
- [docs/limitations.rst](docs/limitations.rst)
- [docs/reference.rst](docs/reference.rst)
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



This page documents the binary structure of FL Studio project files (.flp), the Type-Length-Value (TLV) encoding used for events, event ID ranges, and how PyFLP uses the `construct` library for parsing and serialization.

For information about how events are organized after parsing, see [Event System & EventTree](#3.1). For information about how models access event data, see [Model Layer & Descriptors](#3.2).

---

## File Structure Overview

An FLP file consists of two main chunks arranged sequentially:

```mermaid
graph LR
    FLP["FLP File"] --> HEADER["Header Chunk<br/>'FLhd'"]
    FLP --> DATA["Data Chunk<br/>'FLdt'"]
    HEADER --> H1["Magic: 'FLhd'"]
    HEADER --> H2["Size: 6"]
    HEADER --> H3["Format"]
    HEADER --> H4["Channel Count"]
    HEADER --> H5["PPQ"]
    DATA --> D1["Magic: 'FLdt'"]
    DATA --> D2["Size: N bytes"]
    DATA --> D3["Event Stream"]
```

**Sources:** [pyflp/__init__.py:63-117](), [docs/architecture/flp-format.rst:13-60]()

### Header Chunk (`FLhd`)

The header is a fixed-size 14-byte structure:

| Offset | Size | Type | Field | Description |
|--------|------|------|-------|-------------|
| 0 | 4 | char[4] | magic | Always `FLhd` |
| 4 | 4 | uint32 | size | Always `6` |
| 8 | 2 | int16 | format | File format type (see `FileFormat` enum) |
| 10 | 2 | uint16 | num_channels | Number of channels in channel rack |
| 12 | 2 | uint16 | ppq | Pulses per quarter note |

The header is parsed and validated in [pyflp/__init__.py:85-104](). Valid PPQs are defined in [pyflp/project.py:61]() as `(24, 48, 72, 96, 120, 144, 168, 192, 384, 768, 960)`.

**Sources:** [pyflp/__init__.py:63-104](), [pyflp/project.py:61](), [docs/architecture/flp-format.rst:16-60]()

### Data Chunk (`FLdt`)

The data chunk contains all project data as a sequence of events:

| Offset | Size | Type | Field | Description |
|--------|------|------|-------|-------------|
| 14 | 4 | char[4] | magic | Always `FLdt` |
| 18 | 4 | uint32 | size | Size of event data in bytes |
| 22 | N | bytes | events | Event stream |

The total file size must equal `events_size + 22` bytes, validated in [pyflp/__init__.py:106-116]().

**Sources:** [pyflp/__init__.py:106-133]()

---

## Event Encoding

FLP uses a Type-Length-Value (TLV) encoding scheme where the event structure depends on the event ID range.

### Event ID Ranges

```mermaid
graph TB
    subgraph "Event ID Ranges 0-255"
        BYTE["0-63<br/>BYTE<br/>1 byte data"]
        WORD["64-127<br/>WORD<br/>2 byte data"]
        DWORD["128-191<br/>DWORD<br/>4 byte data"]
        TEXT["192-207<br/>TEXT<br/>Variable length string"]
        DATA["208-255<br/>DATA<br/>Variable length struct"]
    end
    
    BYTE --> U8["U8Event"]
    BYTE --> I8["I8Event"]
    BYTE --> BOOL["BoolEvent"]
    
    WORD --> U16["U16Event"]
    WORD --> I16["I16Event"]
    
    DWORD --> U32["U32Event"]
    DWORD --> I32["I32Event"]
    DWORD --> F32["F32Event"]
    DWORD --> COLOR["ColorEvent"]
    DWORD --> TUPLE["U16TupleEvent"]
    
    TEXT --> ASCII["AsciiEvent"]
    TEXT --> UNICODE["UnicodeEvent"]
    
    DATA --> STRUCT["StructEventBase"]
    DATA --> LIST["ListEventBase"]
    DATA --> UNKNOWN["UnknownDataEvent"]
```

Event ID range constants are defined in [pyflp/_events.py:41-45]():

```python
BYTE: Final = 0
WORD: Final = 64
DWORD: Final = 128
TEXT: Final = 192
DATA: Final = 208
```

**Sources:** [pyflp/_events.py:41-50](), [pyflp/__init__.py:123-134]()

### Fixed-Size Events (0-191)

Fixed-size events have a simple structure:

```
[ID: 1 byte][Data: 1/2/4 bytes]
```

Example event sizes:
- **BYTE events (0-63)**: 2 bytes total (1 ID + 1 data)
- **WORD events (64-127)**: 3 bytes total (1 ID + 2 data)
- **DWORD events (128-191)**: 5 bytes total (1 ID + 4 data)

Size validation occurs in [pyflp/_events.py:108-121]():

```python
if id < TEXT:
    if id < WORD:
        expected_size = 1
    elif id < DWORD:
        expected_size = 2
    else:
        expected_size = 4
```

**Sources:** [pyflp/_events.py:102-162]()

### Variable-Length Events (192-255)

Variable-length events use a VarInt-encoded length prefix:

```
[ID: 1 byte][Length: VarInt][Data: N bytes]
```

The VarInt encoding is handled by the `construct` library's `VarInt` construct, which uses continuation bits to encode integers of arbitrary size. The length encoding is performed in [pyflp/_events.py:137-145]():

```python
def __bytes__(self) -> bytes:
    id = c.Byte.build(self.id)
    data = self.STRUCT.build(self.value, **self._kwds)
    
    if self.id < TEXT:
        return id + data
    
    length = c.VarInt.build(len(data))
    return id + length + data
```

**Sources:** [pyflp/_events.py:137-145](), [pyflp/__init__.py:132-133]()

---

## Event Type Mapping

```mermaid
graph TB
    subgraph "Parsing Logic"
        STREAM["Binary Stream"]
        READ_ID["Read Event ID<br/>1 byte"]
        STREAM --> READ_ID
    end
    
    subgraph "ID Range Check"
        READ_ID --> RANGE{"ID Range?"}
        RANGE -->|"0-63"| READ1["Read 1 byte"]
        RANGE -->|"64-127"| READ2["Read 2 bytes"]
        RANGE -->|"128-191"| READ4["Read 4 bytes"]
        RANGE -->|"192+"| READVAR["Read VarInt length<br/>then N bytes"]
    end
    
    subgraph "Type Resolution"
        READ1 --> BYTE_TYPE["ByteEventBase<br/>U8Event, I8Event, BoolEvent"]
        READ2 --> WORD_TYPE["WordEventBase<br/>U16Event, I16Event"]
        READ4 --> DWORD_TYPE["DWordEventBase<br/>U32Event, I32Event<br/>F32Event, ColorEvent"]
        READVAR --> TEXT_TYPE["StrEventBase<br/>AsciiEvent, UnicodeEvent"]
        READVAR --> DATA_TYPE["StructEventBase<br/>ListEventBase<br/>UnknownDataEvent"]
    end
    
    subgraph "Event Creation"
        BYTE_TYPE --> CREATE["Event Instance"]
        WORD_TYPE --> CREATE
        DWORD_TYPE --> CREATE
        TEXT_TYPE --> CREATE
        DATA_TYPE --> CREATE
    end
    
    CREATE --> TREE["EventTree"]
```

The type resolution logic in [pyflp/__init__.py:142-166]() follows this process:

1. Check if the ID is registered in an `EventEnum` subclass
2. If registered, use the associated type from the enum member
3. If not registered, use default type based on ID range
4. Special handling for `PluginID.Data` events (see [Plugin System](#3.4))

**Sources:** [pyflp/__init__.py:142-166](), [pyflp/_events.py:167-277]()

---

## String Encoding

String events (IDs 192-207) use different encodings based on FL Studio version:

```mermaid
graph LR
    VERSION{"FL Studio<br/>Version"}
    VERSION -->|"< 11.5"| ASCII["AsciiEvent<br/>ASCII encoding"]
    VERSION -->|">= 11.5"| UNICODE["UnicodeEvent<br/>UTF-16-LE encoding"]
    
    ASCII --> NULL1["Null-terminated<br/>strings"]
    UNICODE --> NULL2["Null-terminated<br/>UTF-16 strings"]
```

Version detection occurs in [pyflp/__init__.py:135-140]():

```python
if id == ProjectID.FLVersion:
    parts = value.decode("ascii").rstrip("\0").split(".")
    if [int(part) for part in parts][0:2] >= [11, 5]:
        str_type = UnicodeEvent
    else:
        str_type = AsciiEvent
```

Certain newer text events (defined in `NEW_TEXT_IDS` at [pyflp/_events.py:46-50]()) always use the version-appropriate string type:
- `TEXT + 49`: `ArrangementID.Name`
- `TEXT + 39`: `DisplayGroupID.Name`
- `TEXT + 47`: `TrackID.Name`

**Sources:** [pyflp/__init__.py:135-140](), [pyflp/_events.py:289-326](), [pyflp/_events.py:46-50]()

---

## Construct Library Integration

PyFLP uses the `construct` library (version 2.10+) for declarative binary parsing and building. All structured events define a `STRUCT` class attribute containing a `construct.Struct` definition.

### Basic Event Structure

```mermaid
graph TB
    subgraph "EventBase Hierarchy"
        BASE["EventBase[T]<br/>Generic base class"]
        BASE --> BYTE["ByteEventBase<br/>IDs: 0-63"]
        BASE --> WORD["WordEventBase<br/>IDs: 64-127"]
        BASE --> DWORD["DWordEventBase<br/>IDs: 128-191"]
        BASE --> STR["StrEventBase<br/>IDs: 192-207"]
        BASE --> STRUCT_EV["StructEventBase<br/>IDs: 208-255"]
        BASE --> LIST_EV["ListEventBase<br/>IDs: 208-255"]
    end
    
    subgraph "Construct Struct"
        STRUCT_EV --> STRUCT_DEF["STRUCT: c.Struct"]
        LIST_EV --> LIST_DEF["STRUCT: c.GreedyRange"]
    end
    
    subgraph "Parse/Build"
        STRUCT_DEF --> PARSE["parse self.value"]
        LIST_DEF --> PARSE
        PARSE --> CONTAINER["c.Container"]
        CONTAINER --> BUILD["build bytes"]
    end
```

All event types inherit from `EventBase[T]` defined in [pyflp/_events.py:102-162](). The parsing flow:

1. `__init__` receives raw bytes
2. Calls `self.STRUCT.parse(data)` to parse into `self.value`
3. `__bytes__` calls `self.STRUCT.build(self.value)` to serialize back

**Sources:** [pyflp/_events.py:102-162]()

### Struct Event Example

The `ParametersEvent` in [pyflp/channel.py:247-288]() demonstrates a complex struct:

```python
class ParametersEvent(StructEventBase):
    STRUCT = c.Struct(
        "_u1" / c.Optional(c.Bytes(9)),
        "fx.remove_dc" / c.Optional(c.Flag),
        "delay.flags" / c.Optional(StdEnum[_DelayFlags](c.Int8ul)),
        "keyboard.main_pitch" / c.Optional(c.Flag),
        # ... more fields
        "stretching.mode" / c.Optional(StdEnum[StretchMode](c.Int32sl)),
        "_extra" / c.GreedyBytes,
    )
```

Key construct features used:
- **`c.Optional`**: Field may or may not be present depending on data size
- **`c.Flag`**: Single-byte boolean
- **`StdEnum`**: Custom adapter for Python enums (see [pyflp/_adapters.py]())
- **`c.GreedyBytes`**: Consume remaining bytes (for version flexibility)

**Sources:** [pyflp/channel.py:247-288]()

### List Event Example

The `NotesEvent` in [pyflp/pattern.py:67-86]() demonstrates an array of structs:

```python
class NotesEvent(ListEventBase):
    STRUCT = c.GreedyRange(
        c.Struct(
            "position" / c.Int32ul,
            "flags" / StdEnum[_NoteFlags](c.Int16ul),
            "rack_channel" / c.Int16ul,
            "length" / c.Int32ul,
            "key" / c.Int16ul,
            # ... more fields per note
        )
    )
```

`c.GreedyRange` parses as many structs as possible from the data. The result is a list-like container accessible via `event[index]`.

**Sources:** [pyflp/pattern.py:67-86](), [pyflp/_events.py:349-378]()

### Adapters and Transformations

PyFLP provides custom construct adapters in `pyflp/_adapters.py` for domain-specific transformations:

| Adapter | Purpose | Example Usage |
|---------|---------|---------------|
| `StdEnum` | Map integers to Python enums | `StdEnum[ChannelType](c.Int8ul)` |
| `LinearMusical` | Convert integer to musical time | Used for time stretching |
| `Log2` | Logarithmic scaling | Used for stretch multiplier |
| `LogNormal` | Normalized logarithmic range | Used for FX start/length |
| `List2Tuple` | Convert list to tuple | Key region tuples |
| `FourByteBool` | 4-byte boolean | Various flags |

**Sources:** [pyflp/_adapters.py](), [pyflp/channel.py:25]()

### Compiled Structs

For performance, frequently-used structs are compiled using `.compile()`:

```python
STRUCT = c.Struct(
    "pan" / c.Optional(c.Int32sl),
    "volume" / c.Optional(c.Int32ul),
    # ...
).compile()
```

Compilation is mentioned in [CHANGELOG.md:186]() as improving performance. Examples are in [pyflp/channel.py:122-130](), [pyflp/mixer.py:106-111]().

**Sources:** [pyflp/channel.py:122-130](), [pyflp/mixer.py:106-111](), [CHANGELOG.md:186]()

---

## Parsing Flow

```mermaid
sequenceDiagram
    participant File as FLP File
    participant Parse as parse()
    participant Stream as BytesIO
    participant Construct as construct
    participant Event as Event Classes
    participant Tree as EventTree
    
    File->>Parse: Open file
    Parse->>Stream: Read into memory
    Parse->>Parse: Validate header<br/>(magic, size, format, ppq)
    
    loop For each event in stream
        Parse->>Stream: Read event ID (1 byte)
        alt ID < 192
            Stream->>Parse: Read fixed-size data
        else ID >= 192
            Stream->>Parse: Read VarInt length
            Stream->>Parse: Read N bytes
        end
        
        Parse->>Parse: Determine event type<br/>(from EventEnum or ID range)
        Parse->>Event: Instantiate event(id, data)
        Event->>Construct: STRUCT.parse(data)
        Construct->>Event: Parsed value
        Event->>Parse: Event instance
        Parse->>Parse: Add to events list
    end
    
    Parse->>Tree: Create EventTree with IndexedEvents
    Tree->>Parse: EventTree instance
    Parse->>Parse: Create Project(events, ...)
    Parse->>File: Return Project
```

The complete parsing implementation is in [pyflp/__init__.py:71-173]().

**Sources:** [pyflp/__init__.py:71-173]()

---

## Serialization Flow

```mermaid
sequenceDiagram
    participant User as User Code
    participant Save as save()
    participant Project as Project
    participant Tree as EventTree
    participant Event as Event Classes
    participant Construct as construct
    participant File as FLP File
    
    User->>Save: save(project, file)
    Save->>Save: Create buffer
    Save->>Save: Build header<br/>(FLhd, format, channels, ppq)
    Save->>Save: Write FLdt magic + placeholder size
    
    Save->>Project: Iterate events
    loop For each event
        Project->>Tree: Get next event
        Tree->>Event: Return event
        Event->>Event: __bytes__()
        Event->>Construct: STRUCT.build(value)
        Construct->>Event: Binary data
        Event->>Save: Serialized bytes
        Save->>Save: Append to buffer<br/>Track total size
    end
    
    Save->>Save: Update FLdt size field
    Save->>File: Write buffer to file
    File->>User: File saved
```

The serialization implementation is in [pyflp/__init__.py:176-199](). Key points:

1. Header is rebuilt from `Project` properties
2. Events are serialized in order from `EventTree`
3. Total size is calculated and written back to header
4. The result is byte-identical to the original if no changes were made

**Sources:** [pyflp/__init__.py:176-199]()

---

## Special Event Types

### Plugin Data Events

Plugin data events (`PluginID.Data`) have dynamic types determined by the preceding `PluginID.InternalName` event:

```python
if id == PluginID.InternalName:
    plug_name = event_type(id, value).value
elif id == PluginID.Data and plug_name is not None:
    event_type = get_event_by_internal_name(plug_name)
```

The mapping is defined in [pyflp/plugin.py:533-566]() with entries like:

```python
"BooBass": BooBassEvent,
"Plucked": PluckedEvent,
"FruitKick": FruitKickEvent,
# ...
```

**Sources:** [pyflp/__init__.py:159-164](), [pyflp/plugin.py:533-566]()

### VST Plugin Events

VST plugin events use nested TLV encoding within their data:

```python
class VSTPluginEvent(StructEventBase):
    STRUCT = c.Struct(
        "type" / c.Int32ul,
        "events" / c.GreedyRange(
            c.Struct(
                "id" / StdEnum[_VSTPluginEventID](c.Int32ul),
                "data" / c.Prefixed(
                    c.Int64ul,  # Sub-event length
                    c.Switch(
                        c.this["id"],
                        {
                            _VSTPluginEventID.MIDI: _MIDIStruct,
                            _VSTPluginEventID.Flags: _FlagsStruct,
                            # ...
                        },
                        default=c.GreedyBytes,
                    ),
                ),
            ),
        ),
    )
```

Each VST plugin event contains a list of sub-events with their own IDs and prefixed lengths.

**Sources:** [pyflp/plugin.py:270-313]()

---

## Version Compatibility

The format has evolved significantly across FL Studio versions. PyFLP handles this through:

1. **Optional fields**: Using `c.Optional` allows parsing files from different versions
2. **Greedy bytes**: `c.GreedyBytes` at struct end absorbs unknown trailing data
3. **Size detection**: Some events use data length to determine struct layout
4. **Version checks**: String encoding changes at version 11.5

Example of size-dependent parsing in [pyflp/plugin.py:76-83]():

```python
class BooBassEvent(StructEventBase):
    STRUCT = c.Struct(
        "_u1" / c.If(c.this._.len == 16, c.Bytes(4)),
        "bass" / c.Int32ul,
        "mid" / c.Int32ul,
        "high" / c.Int32ul,
    )
```

The `c.this._.len` context variable accesses the total data length passed during parsing.

**Sources:** [pyflp/plugin.py:76-83](), [pyflp/channel.py:247-288]()

---

## Error Handling

PyFLP validates the binary format at multiple levels:

### Parse-Time Validation

Errors raised during parsing in [pyflp/__init__.py:71-173]():

| Exception | Condition | Location |
|-----------|-----------|----------|
| `HeaderCorrupted` | Invalid magic bytes | Line 92 |
| `HeaderCorrupted` | Header size != 6 | Line 95 |
| `HeaderCorrupted` | Unknown file format | Line 100 |
| `HeaderCorrupted` | Invalid PPQ | Line 104 |
| `HeaderCorrupted` | Wrong data chunk magic | Line 106 |
| `HeaderCorrupted` | Size mismatch | Line 116 |
| `VersionNotDetected` | No version event found | Line 156 |

### Event Construction Validation

Errors raised in event constructors [pyflp/_events.py:108-121]():

| Exception | Condition | 
|-----------|-----------|
| `EventIDOutOfRange` | ID outside allowed range for event type |
| `InvalidEventChunkSize` | Fixed-size event has wrong data length |

**Sources:** [pyflp/__init__.py:71-173](), [pyflp/_events.py:108-121](), [pyflp/exceptions.py]()

---

## Summary

The FLP binary format uses a hybrid approach:
- **Fixed-size events** (IDs 0-191) for simple data types
- **Variable-length events** (IDs 192-255) with VarInt-prefixed data
- **Nested TLV** encoding within some complex events (e.g., VST plugins)

PyFLP leverages the `construct` library's declarative syntax to define event structures, handle version differences through optional fields, and maintain byte-perfect serialization. The `EventTree` organizes parsed events into a queryable structure, while maintaining original file order for serialization.

**Sources:** [pyflp/__init__.py:71-199](), [pyflp/_events.py:102-602](), [docs/architecture/flp-format.rst:1-80]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/architecture/reference.rst](docs/architecture/reference.rst)
- [docs/handbook.rst](docs/handbook.rst)
- [docs/index.rst](docs/index.rst)
- [docs/reference/controllers.rst](docs/reference/controllers.rst)
- [docs/reference/exceptions.rst](docs/reference/exceptions.rst)
- [docs/reference/project.rst](docs/reference/project.rst)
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
- [tests/assets/plugins/fruity-blood-overdrive.fst](tests/assets/plugins/fruity-blood-overdrive.fst)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_plugin.py](tests/test_plugin.py)

</details>



## Purpose and Scope

The plugin system in PyFLP provides dynamic type resolution and model instantiation for both VST plugins and native FL Studio plugins. It enables type-safe access to plugin-specific parameters while maintaining a unified interface through the `PluginProp` descriptor. This system is used by instrument channels ([4.2](#4.2)) and mixer effect slots ([4.4](#4.4)) to expose plugins.

For information about using plugins in practical workflows, see [4.6 Plugins (VST & Native)](#4.6). For details on the descriptor pattern used by the plugin system, see [3.2 Model Layer & Descriptors](#3.2).

---

## Architecture Overview

The plugin system uses a three-layer architecture: event parsing, type resolution, and model instantiation. Plugin data is stored in `PluginID.Data` events with different binary structures depending on the plugin type. The `PluginProp` descriptor identifies the plugin type by examining the event structure and `PluginID.InternalName`, then instantiates the appropriate model class.

**Diagram: Plugin System Architecture**

```mermaid
graph TB
    subgraph "Event Storage Layer"
        DataEvent["PluginID.Data Event<br/>(Binary Plugin State)"]
        NameEvent["PluginID.InternalName Event<br/>(String Identifier)"]
        WrapperEvent["PluginID.Wrapper Event<br/>(FL Wrapper Properties)"]
    end
    
    subgraph "Event Type Resolution"
        Parser["Event Parser<br/>construct library"]
        VSTEvent["VSTPluginEvent<br/>(Fruity Wrapper)"]
        NativeEvents["Native Plugin Events<br/>BooBassEvent, FruitKickEvent<br/>PluckedEvent, etc."]
        UnknownEvent["UnknownDataEvent<br/>(Fallback)"]
    end
    
    subgraph "Descriptor Layer"
        PluginProp["PluginProp Descriptor<br/>__get__ / __set__<br/>isinstance checks"]
    end
    
    subgraph "Model Layer"
        VSTModel["VSTPlugin<br/>name, vendor, path<br/>MIDI, flags, state"]
        NativeModels["Native Plugin Models<br/>BooBass, FruitKick<br/>Plucked, Soundgoodizer"]
        PluginBase["_PluginBase<br/>(Unknown Plugins)"]
    end
    
    subgraph "Integration"
        Channel["Instrument.plugin"]
        Slot["Slot.plugin"]
    end
    
    DataEvent --> Parser
    NameEvent --> PluginProp
    WrapperEvent --> PluginProp
    
    Parser --> VSTEvent
    Parser --> NativeEvents
    Parser --> UnknownEvent
    
    VSTEvent --> PluginProp
    NativeEvents --> PluginProp
    UnknownEvent --> PluginProp
    
    PluginProp --> VSTModel
    PluginProp --> NativeModels
    PluginProp --> PluginBase
    
    VSTModel --> Channel
    VSTModel --> Slot
    NativeModels --> Channel
    NativeModels --> Slot
    PluginBase --> Channel
    PluginBase --> Slot
```

**Sources**: [pyflp/plugin.py:1-57](), [pyflp/plugin.py:327-340](), [pyflp/plugin.py:415-448](), [CHANGELOG.md:134-135]()

---

## Event Storage and Identification

Plugins are stored using three primary event types, defined in the `PluginID` enum. The `Data` event contains the plugin's binary state, while `InternalName` identifies the plugin type and `Wrapper` stores FL Studio's wrapper properties.

**Table: Plugin Event Types**

| Event ID | Event Type | Purpose | FL Version |
|----------|------------|---------|------------|
| `PluginID.Data` | Various | Binary plugin state and parameters | v1.6.5+ |
| `PluginID.InternalName` | `TEXT + 9` | String identifier ("Fruity Wrapper" for VSTs, factory name for native) | — |
| `PluginID.Wrapper` | `WrapperEvent` | FL wrapper properties (visible, page, dimensions) | — |
| `PluginID.Name` | `TEXT + 11` | User-assigned plugin name | v3.3.0+ |
| `PluginID.Color` | `ColorEvent` | Plugin color | — |
| `PluginID.Icon` | `U32Event` | Plugin icon ID | — |

VST plugins are identified by `internal_name == "Fruity Wrapper"`, while native plugins use their factory names (e.g., "BooBass", "Plucked"). The `PluginID.Data` event is parsed during event collection ([pyflp/__init__.py]()) into one of several event types.

**Diagram: Event Parsing Flow**

```mermaid
graph LR
    subgraph "FLP Binary"
        FLPData["PluginID.Data bytes<br/>(variable length)"]
        FLPName["PluginID.InternalName<br/>(text string)"]
    end
    
    subgraph "Event Collection"
        Check{{"Check InternalName"}}
    end
    
    subgraph "Event Types"
        VSTEvt["VSTPluginEvent<br/>STRUCT with nested events"]
        BBEvt["BooBassEvent<br/>bass, mid, high fields"]
        FKEvt["FruitKickEvent<br/>freq, decay fields"]
        PlEvt["PluckedEvent<br/>decay, color, gate"]
        UnknownEvt["UnknownDataEvent<br/>(GreedyBytes)"]
    end
    
    FLPData --> Check
    FLPName --> Check
    
    Check -->|"Fruity Wrapper"| VSTEvt
    Check -->|"BooBass"| BBEvt
    Check -->|"FruitKick"| FKEvt
    Check -->|"Plucked"| PlEvt
    Check -->|"Other/Unknown"| UnknownEvt
```

**Sources**: [pyflp/plugin.py:327-340](), [pyflp/plugin.py:270-325](), [pyflp/plugin.py:76-189](), [pyflp/plugin.py:191-192]()

---

## Dynamic Type Resolution with PluginProp

The `PluginProp` descriptor implements dynamic type resolution by examining the `PluginID.Data` event's runtime type and instantiating the corresponding model class. This allows `Instrument.plugin` and `Slot.plugin` to return type-specific plugin models without requiring explicit type checking in user code.

**Diagram: PluginProp Resolution Process**

```mermaid
graph TB
    subgraph "Descriptor Invocation"
        GetCall["ins.plugin<br/>PluginProp.__get__"]
    end
    
    subgraph "Event Retrieval"
        GetEvent["ins.events.first(PluginID.Data)"]
        EventType{{"isinstance check"}}
    end
    
    subgraph "Type Matching"
        CheckVST{{"isinstance(event, VSTPluginEvent)"}}
        CheckNative{{"isinstance(event, NativeEvent)"}}
        CheckUnknown{{"isinstance(event, UnknownDataEvent)"}}
    end
    
    subgraph "Model Instantiation"
        VSTInst["VSTPlugin(events)"]
        NativeInst["NativePlugin(events)<br/>BooBass, FruitKick, etc."]
        BaseInst["_PluginBase(events)"]
    end
    
    GetCall --> GetEvent
    GetEvent --> EventType
    EventType --> CheckVST
    EventType --> CheckNative
    EventType --> CheckUnknown
    
    CheckVST -->|"Yes"| VSTInst
    CheckNative -->|"Yes"| NativeInst
    CheckUnknown -->|"Yes"| BaseInst
    
    VSTInst --> Return["Return plugin instance"]
    NativeInst --> Return
    BaseInst --> Return
```

The descriptor's `__get__` method iterates through the `_types` parameter (provided during initialization) and checks if the data event is an instance of each type's expected event class. The first match determines the model class to instantiate.

**Code Example: PluginProp Usage**

```python
# In pyflp/channel.py:1184-1193
class Instrument:
    plugin = PluginProp(
        VSTPlugin,
        BooBass,
        FruitKick,
        Plucked,
    )
```

The descriptor creates a subtree containing only `PluginID.Wrapper` and `PluginID.Data` events when instantiating the model, ensuring isolation from unrelated events.

**Sources**: [pyflp/plugin.py:415-448](), [pyflp/channel.py:1184-1193](), [pyflp/mixer.py:350-362](), [CHANGELOG.md:39]()

---

## Plugin Model Hierarchy

All plugin models inherit from `_PluginBase`, which provides common wrapper properties. VST plugins use `VSTPlugin` with sub-properties accessed via `_VSTPluginProp`, while native plugins have dedicated classes with `_NativePluginProp` for parameters.

**Diagram: Plugin Model Class Hierarchy**

```mermaid
graph TB
    subgraph "Base Classes"
        EventModel["EventModel<br/>(events: EventTree)"]
        PluginBase["_PluginBase[_PE_co]<br/>Generic base class"]
    end
    
    subgraph "VST Plugin"
        VSTPlugin["VSTPlugin<br/>_PluginBase[VSTPluginEvent]"]
        VSTProps["VST Properties<br/>name: _VSTPluginProp<br/>vendor: _VSTPluginProp<br/>plugin_path: _VSTPluginProp<br/>midi: nested props<br/>flags: nested props"]
    end
    
    subgraph "Native Plugins"
        BooBass["BooBass<br/>_PluginBase[BooBassEvent]"]
        FruitKick["FruitKick<br/>_PluginBase[FruitKickEvent]"]
        Plucked["Plucked<br/>_PluginBase[PluckedEvent]"]
        Soundgoodizer["Soundgoodizer<br/>_PluginBase[SoundgoodizerEvent]"]
        Others["FruityBalance, FruityCenter<br/>FruityFastDist, etc."]
    end
    
    subgraph "Wrapper Properties (Inherited)"
        WrapperProps["visible: _WrapperProp<br/>detached: _WrapperProp<br/>demo_mode: _WrapperProp<br/>page: StructProp<br/>width: StructProp<br/>height: StructProp"]
    end
    
    EventModel --> PluginBase
    PluginBase --> VSTPlugin
    PluginBase --> BooBass
    PluginBase --> FruitKick
    PluginBase --> Plucked
    PluginBase --> Soundgoodizer
    PluginBase --> Others
    
    PluginBase -.->|"provides"| WrapperProps
    VSTPlugin --> VSTProps
```

**Table: Implemented Native Plugins**

| Class | Event Type | Parameters | FL Version |
|-------|-----------|------------|------------|
| `BooBass` | `BooBassEvent` | `bass`, `mid`, `high` | — |
| `FruitKick` | `FruitKickEvent` | `max_freq`, `min_freq`, `freq_decay`, `amp_decay`, `click`, `distortion` | — |
| `Plucked` | `PluckedEvent` | `decay`, `color`, `normalize`, `gate`, `widen` | — |
| `Soundgoodizer` | `SoundgoodizerEvent` | `amount`, `mode` | — |
| `FruityBalance` | `FruityBalanceEvent` | `pan`, `volume` | — |
| `FruityBloodOverdrive` | `FruityBloodOverdriveEvent` | `pre_band`, `color`, `pre_amp`, `x100`, `post_filter`, `post_gain` | — |
| `FruityCenter` | `FruityCenterEvent` | `enabled` | — |
| `FruityFastDist` | `FruityFastDistEvent` | `pre`, `threshold`, `kind`, `mix`, `post` | — |
| `FruityNotebook2` | `FruityNotebook2Event` | `active_page`, `pages`, `editable` | — |
| `FruitySend` | `FruitySendEvent` | `pan`, `dry`, `volume`, `send_to` | — |
| `FruitySoftClipper` | `FruitySoftClipperEvent` | `threshold`, `post` | — |
| `FruityStereoEnhancer` | `FruityStereoEnhancerEvent` | `pan`, `volume`, `stereo_separation`, `phase_offset`, `effect_position`, `phase_inversion` | — |

**Sources**: [pyflp/plugin.py:356-410](), [pyflp/plugin.py:473-539](), [pyflp/plugin.py:541-685](), [tests/test_plugin.py:32-113]()

---

## VST Plugin Architecture

VST plugins use a nested event structure within `VSTPluginEvent`, with sub-events identified by `_VSTPluginEventID`. The `_VSTPluginProp` descriptor extracts values from this nested structure, while automation, MIDI, and compatibility settings are exposed as dedicated property groups.

**Diagram: VSTPluginEvent Structure**

```mermaid
graph TB
    subgraph "VSTPluginEvent Container"
        Type["type: Int32ul<br/>(8 or 10 for VSTs)"]
        Events["events: GreedyRange"]
    end
    
    subgraph "Sub-Events (by _VSTPluginEventID)"
        MIDI["MIDI (id=1)<br/>input, output, pb_range"]
        Flags["Flags (id=2)<br/>flags, flags2, fast_idle"]
        IO["IO (id=30)<br/>(undiscovered)"]
        PluginInfo["PluginInfo (id=50)<br/>(undiscovered)"]
        FourCC["FourCC (id=51)<br/>String (UTF-8)"]
        GUID["GUID (id=52)<br/>Bytes"]
        State["State (id=53)<br/>Binary plugin state"]
        Name["Name (id=54)<br/>Plugin name (UTF-8)"]
        Path["PluginPath (id=55)<br/>DLL path (UTF-8)"]
        Vendor["Vendor (id=56)<br/>Vendor name (UTF-8)"]
    end
    
    Events --> MIDI
    Events --> Flags
    Events --> IO
    Events --> PluginInfo
    Events --> FourCC
    Events --> GUID
    Events --> State
    Events --> Name
    Events --> Path
    Events --> Vendor
```

**Table: VST Plugin Properties**

| Property | Type | Descriptor | Purpose |
|----------|------|------------|---------|
| `name` | `str` | `_VSTPluginProp` | Plugin display name |
| `vendor` | `str` | `_VSTPluginProp` | Plugin vendor/manufacturer |
| `plugin_path` | `pathlib.Path` | `_VSTPluginProp` | DLL/dylib/so file path |
| `four_cc` | `str` | `_VSTPluginProp` | Four-character plugin code |
| `guid` | `bytes` | `_VSTPluginProp` | Plugin GUID (VST3) |
| `state` | `bytes` | `_VSTPluginProp` | Serialized plugin state |
| `midi.*` | nested | `NestedProp[VSTMIDI]` | MIDI input/output/pb_range |
| `automation.*` | nested | `NestedProp[VSTAutomation]` | Automation settings |
| `compatibility.*` | nested | `NestedProp[VSTCompatibility]` | Compatibility flags |
| `processing.*` | nested | `NestedProp[VSTProcessing]` | Processing settings |
| `ui.*` | nested | `NestedProp[VSTUI]` | UI-related flags |

**VSTPlugin Flag Groups:**

The VST plugin exposes multiple flag groups through `_VSTFlags` and `_VSTFlags2` enums, accessible via nested properties:

- **Automation**: `send_pb_range`, `send_loop_pos`, `send_mod_x`, `dont_notify_changes`
- **Compatibility**: `fixed_size_buffers`, `load_bridged`, `dpi_aware_bridged`
- **Processing**: `notify_render`, `process_inactive`, `allow_threaded`, `dont_keep_cpu_state`, `update_when_hidden`, `dont_reset_on_transport`
- **UI**: `external_window`, `keep_focus`, `accept_file_drop`, `scale_editor`

**Sources**: [pyflp/plugin.py:270-325](), [pyflp/plugin.py:473-539](), [pyflp/plugin.py:225-263](), [pyflp/plugin.py:455-471](), [tests/test_plugin.py:115-135]()

---

## FL Studio Wrapper System

All plugins are wrapped by FL Studio with common properties stored in `WrapperEvent`. The `_PluginBase` class provides these properties through `_WrapperProp` descriptors, which use `FlagProp` for boolean flags and `StructProp` for other values.

**Table: Wrapper Properties**

| Property | Type | Flag/Struct | Purpose | FL UI Location |
|----------|------|-------------|---------|----------------|
| `visible` | `bool` | `_WrapperFlags.Visible` | Whether editor is open | Window state |
| `detached` | `bool` | `_WrapperFlags.Detached` | Multi-monitor support | Window menu |
| `minimized` | `bool` | `_WrapperFlags.Minimized` | Window minimized | Window menu |
| `compact` | `bool` | `_WrapperFlags.HideSettings` | Hide detailed settings | Toolbar |
| `demo_mode` | `bool` | `_WrapperFlags.DemoMode` | Saved in demo version | — |
| `smart_disable` | `bool` | `_WrapperFlags.SmartDisable` | Smart disable enabled | Processing menu |
| `multithreaded` | `bool` | `_WrapperFlags.ThreadedProcessing` | Threaded processing | Processing menu |
| `generator` | `bool` | `_WrapperFlags.Generator` | Is generator vs effect | Plugin type |
| `page` | `WrapperPage` | Struct | Active wrapper page | Tab selection |
| `width` | `int` | Struct | Editor width (pixels) | Window size |
| `height` | `int` | Struct | Editor height (pixels) | Window size |

**Wrapper Page Enum:**

The `WrapperPage` enum defines the available wrapper pages ([pyflp/plugin.py:195-210]()):

| Value | Page Name | Purpose |
|-------|-----------|---------|
| 0 | `Editor` | Plugin editor |
| 1 | `Settings` | VST wrapper settings |
| 3 | `Sample` | Sample settings (instruments) |
| 4 | `Envelope` | Envelope/instrument settings |
| 5 | `Miscellaneous` | Miscellaneous functions |

**Sources**: [pyflp/plugin.py:212-223](), [pyflp/plugin.py:356-410](), [pyflp/plugin.py:60-74](), [pyflp/plugin.py:195-210](), [CHANGELOG.md:176]()

---

## Integration with Channels and Mixer

The plugin system integrates with PyFLP's domain models through the `PluginProp` descriptor. Instrument channels use `Instrument.plugin` for generator plugins, while mixer slots use `Slot.plugin` for effect plugins. Both use the same descriptor with different type parameters.

**Diagram: Plugin Integration Points**

```mermaid
graph TB
    subgraph "Channel Rack"
        Instrument["Instrument<br/>(Generator Channel)"]
        InstPlugin["plugin: PluginProp<br/>VSTPlugin, BooBass<br/>FruitKick, Plucked"]
    end
    
    subgraph "Mixer"
        Insert["Insert<br/>(Mixer Track)"]
        Slot["Slot<br/>(Effect Slot)"]
        SlotPlugin["plugin: PluginProp<br/>VSTPlugin, FruityBalance<br/>FruityCenter, Soundgoodizer<br/>etc."]
    end
    
    subgraph "Event Storage"
        ChannelEvents["Channel Events<br/>PluginID.Data<br/>PluginID.Wrapper<br/>PluginID.Name"]
        SlotEvents["Slot Events<br/>PluginID.Data<br/>PluginID.Wrapper<br/>PluginID.Name"]
    end
    
    subgraph "Models"
        VSTModel["VSTPlugin"]
        NativeModels["Native Plugins"]
        BaseModel["_PluginBase"]
    end
    
    Instrument --> InstPlugin
    InstPlugin --> ChannelEvents
    
    Insert --> Slot
    Slot --> SlotPlugin
    SlotPlugin --> SlotEvents
    
    ChannelEvents --> VSTModel
    ChannelEvents --> NativeModels
    SlotEvents --> VSTModel
    SlotEvents --> NativeModels
    
    VSTModel -.->|"fallback"| BaseModel
    NativeModels -.->|"fallback"| BaseModel
```

**Property Access Patterns:**

```python
# Accessing plugin from instrument channel
instrument = project.channels[0]
plugin = instrument.plugin
if isinstance(plugin, VSTPlugin):
    print(plugin.name, plugin.vendor)
elif isinstance(plugin, Plucked):
    plugin.decay = 200

# Accessing plugin from mixer slot
insert = project.mixer[1]
slot = insert[0]
plugin = slot.plugin
if isinstance(plugin, FruityBalance):
    plugin.pan = 0
```

When a plugin type is not implemented, `PluginProp` returns a `_PluginBase` instance with only wrapper properties accessible. This provides forward compatibility as new native plugins are added to FL Studio.

**Sources**: [pyflp/channel.py:1184-1193](), [pyflp/mixer.py:350-362](), [pyflp/plugin.py:415-448](), [CHANGELOG.md:134-135]()

---

## Limitations and Unknown Plugins

The plugin system has several known limitations documented in the codebase:

1. **Unknown Native Plugins**: Native plugins without dedicated event types return `_PluginBase` instances with only wrapper properties accessible ([CHANGELOG.md:134-135]()).

2. **VST State Parsing**: The `State` sub-event in `VSTPluginEvent` contains opaque binary data that PyFLP does not attempt to parse ([pyflp/plugin.py:270-325]()).

3. **Undiscovered Sub-Events**: Some `_VSTPluginEventID` values (IO, PluginInfo, _57) are not fully understood ([pyflp/plugin.py:225-240]()).

4. **Waveshell/VST3 Variations**: FourCC and some other sub-events may be absent for Waveshells and VST3 plugins ([pyflp/plugin.py:233-239]()).

5. **Patcher Presets**: While `FileFormat._ProbablyPatcher` exists, Patcher presets are actually stored as `PluginState` ([pyflp/project.py:111]()).

**Table: Plugin Support Matrix**

| Plugin Type | Support Level | Access Pattern |
|-------------|---------------|----------------|
| VST2/VST3 | Full | All properties via `VSTPlugin` |
| Native (implemented) | Full | Type-specific properties |
| Native (unknown) | Partial | Wrapper properties only via `_PluginBase` |
| DirectX | Legacy | Detected via `directx` wrapper flag |

**Sources**: [pyflp/plugin.py:191-192](), [pyflp/plugin.py:356-410](), [CHANGELOG.md:102](), [CHANGELOG.md:134-135]()

---

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/architecture/reference.rst](docs/architecture/reference.rst)
- [docs/handbook.rst](docs/handbook.rst)
- [docs/index.rst](docs/index.rst)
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
- [tests/assets/FL 20.8.4.flp](tests/assets/FL 20.8.4.flp)
- [tests/test_arrangement.py](tests/test_arrangement.py)
- [tests/test_channel.py](tests/test_channel.py)
- [tests/test_events.py](tests/test_events.py)
- [tests/test_mixer.py](tests/test_mixer.py)
- [tests/test_pattern.py](tests/test_pattern.py)
- [tests/test_project.py](tests/test_project.py)

</details>



The User Guide provides practical guidance for using PyFLP to read and manipulate FL Studio project files programmatically. This document is organized by FL Studio's functional domains: projects, channels, patterns, mixer, arrangements, and plugins. Each section explains how to access and modify the corresponding components through PyFLP's model layer.

**Scope**: This guide covers the public API exposed by PyFLP models. For low-level event manipulation, see [Core Architecture](#3). For information on setting up a development environment, see [Environment Setup](#5.1).

---

## API Overview

### Loading and Saving Projects

PyFLP provides two primary entry points in the public API layer:

```mermaid
graph LR
    USER["User Code"]
    PARSE["pyflp.parse()"]
    SAVE["pyflp.save()"]
    PROJECT["Project Object"]
    FLP["FLP File"]
    
    USER -->|"path: str|Path"| PARSE
    PARSE -->|"reads"| FLP
    PARSE -->|"returns"| PROJECT
    PROJECT -->|"manipulate"| USER
    USER -->|"project, path"| SAVE
    SAVE -->|"writes"| FLP
```

**Basic workflow:**

1. Load a project using `pyflp.parse()` which returns a `Project` instance
2. Access domain-specific collections via properties: `project.channels`, `project.patterns`, `project.mixer`, `project.arrangements`
3. Modify properties on model objects - changes propagate automatically to the underlying EventTree
4. Save the modified project using `pyflp.save()`

**Sources**: [pyflp/project.py:144-154](), [CHANGELOG.md:21]()

### Model Layer Architecture

```mermaid
graph TB
    PROJECT["Project<br/>(EventModel)"]
    CHANNELS["ChannelRack<br/>(ModelCollection)"]
    PATTERNS["Patterns<br/>(ModelCollection)"]
    MIXER["Mixer<br/>(ModelCollection)"]
    ARRANGEMENTS["Arrangements<br/>(ModelCollection)"]
    
    CHANNEL["Channel<br/>Sampler/Instrument/Layer"]
    PATTERN["Pattern"]
    INSERT["Insert"]
    ARRANGEMENT["Arrangement"]
    
    SLOT["Slot"]
    TRACK["Track"]
    NOTE["Note<br/>(ItemModel)"]
    PLITEM["PLItemBase<br/>ChannelPLItem/PatternPLItem"]
    
    PROJECT -->|".channels"| CHANNELS
    PROJECT -->|".patterns"| PATTERNS
    PROJECT -->|".mixer"| MIXER
    PROJECT -->|".arrangements"| ARRANGEMENTS
    
    CHANNELS -->|"__iter__"| CHANNEL
    PATTERNS -->|"__iter__"| PATTERN
    MIXER -->|"__iter__"| INSERT
    ARRANGEMENTS -->|"__iter__"| ARRANGEMENT
    
    INSERT -->|"__iter__"| SLOT
    ARRANGEMENT -->|".tracks"| TRACK
    PATTERN -->|".notes"| NOTE
    TRACK -->|"__iter__"| PLITEM
```

**Key classes:**

| Base Class | Description | Examples |
|------------|-------------|----------|
| `EventModel` | Models backed by events in the EventTree | `Project`, `Channel`, `Pattern`, `Insert`, `Track` |
| `ItemModel` | Models representing items in list events | `Note`, `Controller`, `PLItemBase` |
| `ModelCollection` | Collections that support iteration and indexing | `ChannelRack`, `Patterns`, `Mixer`, `Arrangements` |

**Sources**: [pyflp/_models.py:40-84](), [pyflp/project.py:144-181]()

### Property Access Patterns

Properties are implemented using descriptors that automatically read from and write to the underlying EventTree:

| Descriptor Type | Purpose | Example |
|-----------------|---------|---------|
| `EventProp[T]` | Fixed-size or string events | `channel.name`, `pattern.color` |
| `StructProp[T]` | Values within structured events | `envelope.attack`, `filter.mod_x` |
| `FlagProp` | Boolean flags within flag fields | `insert.enabled`, `note.slide` |
| `NestedProp[T]` | Nested model properties | `sampler.fx.reverb`, `insert.eq` |
| `PluginProp` | Dynamic plugin type resolution | `channel.plugin`, `slot.plugin` |

**Sources**: [pyflp/_descriptors.py:55-119](), [pyflp/channel.py:667-785]()

---

## Model Collections: Indexing and Iteration

All model collections (`ChannelRack`, `Patterns`, `Mixer`, `Arrangements`) support two indexing modes:

```mermaid
graph LR
    COLLECTION["ModelCollection"]
    
    INDEX_INT["Integer Index"]
    INDEX_STR["String Name"]
    INDEX_SLICE["Slice"]
    
    MODEL["Single Model"]
    SEQUENCE["Sequence[Model]"]
    
    COLLECTION -->|"collection[int]"| INDEX_INT
    COLLECTION -->|"collection[str]"| INDEX_STR
    COLLECTION -->|"collection[slice]"| INDEX_SLICE
    
    INDEX_INT --> MODEL
    INDEX_STR --> MODEL
    INDEX_SLICE --> SEQUENCE
```

**Indexing examples:**

| Operation | Description | Exception on failure |
|-----------|-------------|----------------------|
| `channels[0]` | Get channel by 0-based index | `ModelNotFound` |
| `patterns["Default"]` | Get pattern by name | `ModelNotFound` |
| `mixer[0:5]` | Get slice of inserts | N/A (returns sequence) |
| `len(arrangements)` | Count items in collection | `NoModelsFound` if empty |

**Notes:**
- String indexing searches by the `name` property
- Mixer uses `-1` for "current" insert, `0` for master
- Pattern index `0` triggers a warning (patterns are 1-indexed internally)

**Sources**: [pyflp/_models.py:90-98](), [pyflp/channel.py:1382-1406](), [pyflp/mixer.py:583-598]()

---

## Exception Handling

| Exception | Base Classes | When Raised |
|-----------|-------------|-------------|
| `ModelNotFound` | `DataCorrupted`, `IndexError` | Invalid index/name in `__getitem__` |
| `NoModelsFound` | `DataCorrupted`, `LookupError` | Collection is empty when `__iter__` or `__len__` is called |
| `PropertyCannotBeSet` | `Error`, `AttributeError` | Required event missing when setting property |
| `HeaderCorrupted` | `DataCorrupted`, `ValueError` | Invalid header chunk during parsing |
| `EventIDOutOfRange` | `Error`, `ValueError` | Event created with wrong ID range |

**Sources**: [pyflp/exceptions.py:33-88](), [pyflp/_models.py:44]()

---

## Property Mutability

### Read-Only Properties

Properties marked as read-only raise `PropertyCannotBeSet` when assignment is attempted:

| Property | Class | Reason |
|----------|-------|--------|
| `channel.iid` | `Channel` | Internal index assigned by FL Studio |
| `pattern.iid` | `Pattern` | Can be changed via `iid` setter, but careful of collisions |
| `insert.iid` | `Insert` | Derived from position in mixer |
| `eq.low` / `mid` / `high` | `InsertEQ` | Returns `InsertEQBand` objects |

### Conditional Properties

Some properties return `None` if their backing event is not present:

| Pattern | Example | Meaning |
|---------|---------|---------|
| Event not present | `channel.name is None` | Property never set in FL Studio |
| Default value | `channel.enabled` (default: `True`) | Event absent, descriptor returns default |
| Computed value | `reverb.type` | Calculated from `Reverb` event value |

**Sources**: [pyflp/_descriptors.py:84-107](), [pyflp/channel.py:625-655]()

---

## Data Type Conversions

PyFLP performs several automatic conversions between FL Studio's internal representation and Python types:

| FL Internal | Python Type | Example Properties |
|-------------|-------------|-------------------|
| Integers (0-12800) | `int` | `channel.volume`, `insert.pan` |
| Color bytes (4 bytes) | `RGBA` namedtuple | `channel.color`, `track.color` |
| Flags (bitfield) | `bool` via `FlagProp` | `layer.random`, `insert.enabled` |
| Path (UTF-16 string) | `pathlib.Path` | `sampler.sample_path`, `project.data_path` |
| Timestamp (Delphi epoch) | `datetime.datetime` | `project.created_on` |
| Enum (int) | `EnumBase` subclass | `stretch_mode`, `filter.type` |

**Special cases:**
- `Track.height` returns a percentage string (e.g., `"100%"`)
- `Note.key` converts integer (0-131) to/from note name with octave (e.g., `"C5"`)
- Linear and logarithmic values are decoded by custom adapters in events

**Sources**: [pyflp/types.py](), [pyflp/_adapters.py](), [pyflp/pattern.py:140-162]()

---

## Validation and Constraints

Properties enforce constraints via setter validation:

```mermaid
graph TD
    SETTER["Property Setter"]
    VALIDATE{"Validate<br/>Value"}
    SET["Update Event"]
    RAISE["Raise ValueError"]
    
    SETTER --> VALIDATE
    VALIDATE -->|"valid"| SET
    VALIDATE -->|"invalid"| RAISE
```

**Common validation patterns:**

| Property | Constraint | Exception Message |
|----------|-----------|-------------------|
| `project.tempo` | 10.0 ≤ tempo ≤ 522.0 | `"Expected tempo in 10.0-522.0"` |
| `project.ppq` | Must be in `VALID_PPQS` tuple | Lists valid values |
| `project.channel_count` | ≥ 0 | `"Channel count cannot be less than zero"` |
| `note.key` (string) | Valid note name format | `"Invalid key name: {value}"` |

**Sources**: [pyflp/project.py:257-272](), [pyflp/pattern.py:151-162]()

---

# Page: Working with Projects

# Working with Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/architecture/reference.rst](docs/architecture/reference.rst)
- [docs/handbook.rst](docs/handbook.rst)
- [docs/index.rst](docs/index.rst)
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
- [tests/assets/FL 20.8.4.flp](tests/assets/FL 20.8.4.flp)
- [tests/test_arrangement.py](tests/test_arrangement.py)
- [tests/test_channel.py](tests/test_channel.py)
- [tests/test_events.py](tests/test_events.py)
- [tests/test_mixer.py](tests/test_mixer.py)
- [tests/test_pattern.py](tests/test_pattern.py)
- [tests/test_project.py](tests/test_project.py)

</details>



This page covers project-level operations in PyFLP, including accessing metadata, timing properties, global settings, and navigating to subsystems. The `Project` class serves as the entry point to an FL Studio project file after parsing.

For information about parsing and saving project files, see [Getting Started](#2). For details about specific subsystems like channels, mixer, patterns, and arrangements, see sections [4.2](#4.2), [4.4](#4.4), [4.3](#4.3), and [4.5](#4.5) respectively.

---

## Overview

The `Project` class represents the root of an FL Studio project file hierarchy. It provides access to project metadata, global settings, timing configuration, and serves as the gateway to all subsystems (channels, mixer, patterns, arrangements).

### Project Object Structure

```mermaid
graph TB
    subgraph "Project Model"
        PROJ[Project]
        
        subgraph "Metadata"
            TITLE[title]
            COMMENTS[comments]
            ARTISTS[artists]
            GENRE[genre]
            URL[url]
            LICENSE[licensee]
        end
        
        subgraph "Timing & Format"
            TEMPO[tempo]
            PPQ[ppq]
            VERSION[version]
            FORMAT[format]
            CREATED[created_on]
            TIMESPENT[time_spent]
        end
        
        subgraph "Global Settings"
            PANLAW[pan_law]
            PITCH[main_pitch]
            VOLUME[main_volume]
            LOOPED[looped]
            SHOWINFO[show_info]
        end
        
        subgraph "Subsystem Access"
            CHANNELS[channels]
            MIXER[mixer]
            PATTERNS[patterns]
            ARRANGEMENTS[arrangements]
        end
    end
    
    PROJ --> TITLE
    PROJ --> COMMENTS
    PROJ --> ARTISTS
    PROJ --> GENRE
    PROJ --> URL
    PROJ --> LICENSE
    
    PROJ --> TEMPO
    PROJ --> PPQ
    PROJ --> VERSION
    PROJ --> FORMAT
    PROJ --> CREATED
    PROJ --> TIMESPENT
    
    PROJ --> PANLAW
    PROJ --> PITCH
    PROJ --> VOLUME
    PROJ --> LOOPED
    PROJ --> SHOWINFO
    
    PROJ --> CHANNELS
    PROJ --> MIXER
    PROJ --> PATTERNS
    PROJ --> ARRANGEMENTS
```

**Sources**: [pyflp/project.py:144-289]()

---

## Accessing the Project Object

After parsing an FLP file with `pyflp.parse()`, you receive a `Project` instance:

```python
import pyflp

project = pyflp.parse("path/to/file.flp")
```

The `Project` class is defined in [pyflp/project.py:144-289]() and inherits from `EventModel` ([pyflp/_models.py:73-83]()).

**Sources**: [README.md:1-4](), [pyflp/project.py:144-154]()

---

## Project Metadata

Project metadata includes user-provided information about the project such as title, comments, artists, genre, and URL. These properties are stored as text events.

### Event ID Mapping for Metadata

```mermaid
graph LR
    subgraph "ProjectID Event IDs"
        TITLE_ID["Title<br/>(TEXT + 2)"]
        COMMENTS_ID["Comments<br/>(TEXT + 3)"]
        ARTISTS_ID["Artists<br/>(TEXT + 15)"]
        GENRE_ID["Genre<br/>(TEXT + 14)"]
        URL_ID["Url<br/>(TEXT + 5)"]
        LICENSEE_ID["Licensee<br/>(TEXT + 8)"]
    end
    
    subgraph "Project Properties"
        TITLE_PROP["project.title"]
        COMMENTS_PROP["project.comments"]
        ARTISTS_PROP["project.artists"]
        GENRE_PROP["project.genre"]
        URL_PROP["project.url"]
        LICENSEE_PROP["project.licensee"]
    end
    
    TITLE_ID --> TITLE_PROP
    COMMENTS_ID --> COMMENTS_PROP
    ARTISTS_ID --> ARTISTS_PROP
    GENRE_ID --> GENRE_PROP
    URL_ID --> URL_PROP
    LICENSEE_ID --> LICENSEE_PROP
```

### Available Metadata Properties

| Property | Type | Event ID | Description | FL Version |
|----------|------|----------|-------------|------------|
| `title` | `str \| None` | `ProjectID.Title` | Project title | All |
| `comments` | `str \| None` | `ProjectID.Comments` | Project description/notes | All |
| `artists` | `str \| None` | `ProjectID.Artists` | Author/artist information | 5.0+ |
| `genre` | `str \| None` | `ProjectID.Genre` | Genre classification | 5.0+ |
| `url` | `str \| None` | `ProjectID.Url` | Project URL/website | All |
| `licensee` | `str \| None` | `ProjectID.Licensee` | FL Studio license holder | 1.3.9+ |

**Example Usage**:

```python
# Reading metadata
print(f"Title: {project.title}")
print(f"Genre: {project.genre}")
print(f"Artists: {project.artists}")

# Modifying metadata
project.title = "My New Track"
project.comments = "Created with PyFLP"
project.artists = "Artist Name"
```

**Note**: The `comments` property may contain RTF (Rich Text Format) in very old FL Studio versions. PyFLP stores these as plain strings without parsing the RTF structure.

**Sources**: [pyflp/project.py:183-233](), [tests/test_project.py:13-47]()

---

## Tempo and Timing Configuration

### Tempo

The tempo is stored in beats per minute (BPM) and has a valid range enforced by FL Studio.

| Property | Type | Valid Range | Default | Event ID |
|----------|------|-------------|---------|----------|
| `tempo` | `float` | 10.0 - 522.0 | 140.0 | `ProjectID.Tempo` |

```python
# Reading tempo
current_tempo = project.tempo  # e.g., 120.5

# Setting tempo
project.tempo = 140.0

# Validation
try:
    project.tempo = 999.0  # Raises ValueError
except ValueError as e:
    print(e)  # "Expected a value between 10.0-522.0"
```

**Sources**: [pyflp/project.py:257-275](), [tests/test_project.py:43](), [tests/test_project.py:55-56]()

### PPQ (Pulses Per Quarter Note)

PPQ defines the project's timing resolution. FL Studio only supports specific PPQ values.

| Property | Type | Valid Values | Default | Event ID |
|----------|------|--------------|---------|----------|
| `ppq` | `int` | 24, 48, 72, 96, 120, 144, 168, 192, 384, 768, 960 | 96 | Stored in header |

```python
# Reading PPQ
resolution = project.ppq  # e.g., 96

# Setting PPQ
project.ppq = 192

# Validation
try:
    project.ppq = 100  # Raises ValueError
except ValueError as e:
    print(e)  # References VALID_PPQS constant
```

The constant `VALID_PPQS` is defined in [pyflp/project.py:61-62]().

**Sources**: [pyflp/project.py:276-289](), [pyflp/project.py:61-62](), [tests/test_project.py:41](), [tests/test_project.py:52-53]()

---

## Global Audio Settings

### Pan Law

Pan law determines how volume is distributed when panning audio left or right.

```mermaid
graph TD
    PANLAW["project.pan_law"]
    
    CIRCULAR["PanLaw.Circular<br/>(value: 0)"]
    TRIANGULAR["PanLaw.Triangular<br/>(value: 2)"]
    
    PANLAW --> CIRCULAR
    PANLAW --> TRIANGULAR
    
    CIRCULAR --> DESC1["Equal power panning"]
    TRIANGULAR --> DESC2["Linear panning"]
```

**Usage**:

```python
from pyflp.project import PanLaw

# Reading pan law
current_pan_law = project.pan_law  # PanLaw.Circular or PanLaw.Triangular

# Setting pan law
project.pan_law = PanLaw.Triangular
```

**Sources**: [pyflp/project.py:70-74](), [pyflp/project.py:290-292](), [tests/test_project.py:40]()

### Main Pitch and Volume

| Property | Type | Range | Description | Event ID |
|----------|------|-------|-------------|----------|
| `main_pitch` | `int \| None` | -1200 to +1200 cents | Global pitch shift | `ProjectID.Pitch` |
| `main_volume` | `int \| None` | 0 to 12800 | Global volume level | `ProjectID._Volume` |

```python
# Reading/setting main pitch (in cents)
project.main_pitch = 100  # +100 cents (1 semitone up)
project.main_pitch = -50  # -50 cents (slightly flat)

# Main volume
if project.main_volume is not None:
    print(f"Volume: {project.main_volume}")
```

**Sources**: [pyflp/project.py:293-311](), [tests/test_project.py:38-39]()

---

## Project State and Display Settings

| Property | Type | Description | Event ID |
|----------|------|-------------|----------|
| `looped` | `bool \| None` | Whether playlist loop is active | `ProjectID.LoopActive` |
| `show_info` | `bool \| None` | Whether info panel is visible | `ProjectID.ShowInfo` |
| `licensed` | `bool \| None` | Whether FL Studio is licensed (not trial) | `ProjectID.Licensed` |

```python
# Check if project has loop enabled
if project.looped:
    print("Loop is active")

# Check licensing status
if project.licensed:
    print(f"Licensed to: {project.licensee}")
```

**Sources**: [pyflp/project.py:312-335](), [tests/test_project.py:35-37]()

---

## Version and Format Information

### FL Studio Version

The version information is stored as a `FLVersion` object that can be compared and represented as strings.

```mermaid
graph LR
    VERSION["project.version"]
    FLVERSION["FLVersion object"]
    
    MAJOR["major: int"]
    MINOR["minor: int"]
    BUILD["build: int"]
    PATCH["patch: int"]
    
    VERSION --> FLVERSION
    FLVERSION --> MAJOR
    FLVERSION --> MINOR
    FLVERSION --> BUILD
    FLVERSION --> PATCH
    
    STR["String representation<br/>'20.8.4.2576'"]
    FLVERSION --> STR
```

**Usage**:

```python
from pyflp.types import FLVersion

# Reading version
version = project.version  # FLVersion(20, 8, 4, 2576)
print(version)  # "20.8.4.2576"

# Accessing components
print(version.major)  # 20
print(version.minor)  # 8
print(version.build)  # 4
print(version.patch)  # 2576

# Comparison
if version >= FLVersion(20, 0, 0):
    print("FL Studio 20 or newer")

# Setting version (requires all 4 components)
project.version = FLVersion(20, 9, 0, 1)
```

**Sources**: [pyflp/project.py:336-368](), [tests/test_project.py:47](), [tests/test_project.py:58-59]()

### File Format

The `format` property indicates what type of FL Studio file this is.

```mermaid
graph TD
    FORMAT["project.format"]
    
    PROJECT["FileFormat.Project<br/>(0)<br/>.flp files"]
    SCORE["FileFormat.Score<br/>(0x10)<br/>.fsc files"]
    AUTOMATION["FileFormat.Automation<br/>(24)<br/>Automation FST"]
    CHANNELSTATE["FileFormat.ChannelState<br/>(0x20)<br/>Channel FST"]
    PLUGINSTATE["FileFormat.PluginState<br/>(0x30)<br/>Native plugin FST"]
    GENSTATE["FileFormat.GeneratorState<br/>(0x31)<br/>VST instrument FST"]
    FXSTATE["FileFormat.FXState<br/>(0x32)<br/>VST effect FST"]
    INSERTSTATE["FileFormat.InsertState<br/>(0x40)<br/>Insert FST"]
    
    FORMAT --> PROJECT
    FORMAT --> SCORE
    FORMAT --> AUTOMATION
    FORMAT --> CHANNELSTATE
    FORMAT --> PLUGINSTATE
    FORMAT --> GENSTATE
    FORMAT --> FXSTATE
    FORMAT --> INSERTSTATE
```

**Common Formats**:

| Format | Value | Extension | Description |
|--------|-------|-----------|-------------|
| `FileFormat.Project` | 0 | `.flp` | Full project file |
| `FileFormat.ChannelState` | 0x20 | `.fst` | Channel preset |
| `FileFormat.PluginState` | 0x30 | `.fst` | Native plugin preset |
| `FileFormat.InsertState` | 0x40 | `.fst` | Mixer insert preset |

```python
from pyflp.project import FileFormat

# Check file format
if project.format == FileFormat.Project:
    print("This is a full project file")
elif project.format == FileFormat.ChannelState:
    print("This is a channel preset")
```

**Sources**: [pyflp/project.py:78-112](), [pyflp/project.py:369-375](), [tests/test_project.py:33]()

---

## Time Tracking

FL Studio tracks when a project was created and total time spent working on it.

```mermaid
graph LR
    TIMESTAMP_EVENT["TimestampEvent<br/>(DATA + 29)"]
    
    CREATED["created_on<br/>datetime"]
    SPENT["time_spent<br/>timedelta"]
    
    TIMESTAMP_EVENT --> CREATED
    TIMESTAMP_EVENT --> SPENT
    
    DELPHI["Delphi Epoch<br/>1899-12-30"]
    DELPHI --> CREATED
```

| Property | Type | Description | Event ID |
|----------|------|-------------|----------|
| `created_on` | `datetime.datetime \| None` | Local date/time when project was created | `ProjectID.Timestamp` |
| `time_spent` | `datetime.timedelta \| None` | Total time spent on project | `ProjectID.Timestamp` |

```python
import datetime

# Read creation timestamp
if project.created_on:
    print(f"Created: {project.created_on}")
    # Example: Created: 2022-09-16 20:47:12.746000

# Read total work time
if project.time_spent:
    hours = project.time_spent.total_seconds() / 3600
    print(f"Time spent: {hours:.1f} hours")
```

**Note**: These timestamps are stored as durations in days since the Delphi epoch (December 30, 1899), defined in [pyflp/project.py:57]().

**Sources**: [pyflp/project.py:235-256](), [pyflp/project.py:65-66](), [tests/test_project.py:31]()

---

## Additional Project Properties

### Channel Count

The `channel_count` property tracks the total number of channels in the project.

```python
# Read channel count
total_channels = project.channel_count  # e.g., 19

# Modify (validate non-negative)
try:
    project.channel_count = -1  # Raises ValueError
except ValueError as e:
    print(e)  # "Channel count cannot be less than zero"
```

**Sources**: [pyflp/project.py:191-206](), [tests/test_project.py:15](), [tests/test_project.py:49-50]()

### Data Path

The `data_path` property stores the location of project data files.

```python
import pathlib

# Read data path
path = project.data_path  # pathlib.Path object
print(path)  # e.g., Path("C:/Projects/MyProject/Data")
```

**Sources**: [pyflp/project.py:376-384](), [tests/test_project.py:32]()

---

## Navigating to Subsystems

The `Project` object provides properties that return subsystem collections. These are entry points to explore channels, mixer, patterns, and arrangements.

### Subsystem Access Pattern

```mermaid
graph TB
    PROJECT["Project"]
    
    CHANNELS["project.channels<br/>ChannelRack"]
    MIXER["project.mixer<br/>Mixer"]
    PATTERNS["project.patterns<br/>Patterns"]
    ARRANGEMENTS["project.arrangements<br/>Arrangements"]
    
    PROJECT --> CHANNELS
    PROJECT --> MIXER
    PROJECT --> PATTERNS
    PROJECT --> ARRANGEMENTS
    
    CHANNELS --> CHANNEL_ITEMS["Channel objects"]
    MIXER --> INSERT_ITEMS["Insert objects"]
    PATTERNS --> PATTERN_ITEMS["Pattern objects"]
    ARRANGEMENTS --> ARRANGEMENT_ITEMS["Arrangement objects"]
```

### Channel Rack

```python
# Access channel rack
rack = project.channels  # ChannelRack instance

# Iterate channels
for channel in rack:
    print(f"Channel: {channel.name}")

# Access specific channel
first_channel = rack[0]

# Channel rack properties
print(f"Height: {rack.height}px")
print(f"Swing: {rack.swing}")
```

The `channels` property uses event filtering to create a subtree containing only channel-related events. Implementation: [pyflp/project.py:208-222]().

**Sources**: [pyflp/project.py:208-222]()

### Mixer

```python
# Access mixer
mixer = project.mixer  # Mixer instance

# Iterate inserts (0 = master, -1 = current)
for insert in mixer:
    print(f"Insert: {insert.name}")

# Access specific insert
master = mixer[0]
insert_1 = mixer[1]
```

Implementation: [pyflp/project.py:385-393]().

**Sources**: [pyflp/project.py:385-393]()

### Patterns

```python
# Access patterns collection
patterns = project.patterns  # Patterns instance

# Iterate patterns
for pattern in patterns:
    print(f"Pattern: {pattern.name}")

# Access by index or name
pattern_1 = patterns[0]
pattern_by_name = patterns["My Pattern"]

# Pattern collection properties
current = patterns.current  # Currently selected pattern
```

Implementation: [pyflp/project.py:394-404]().

**Sources**: [pyflp/project.py:394-404]()

### Arrangements

```python
# Access arrangements
arrangements = project.arrangements  # Arrangements instance

# Iterate arrangements
for arrangement in arrangements:
    print(f"Arrangement: {arrangement.name}")
    for track in arrangement.tracks:
        print(f"  Track: {track.name}")

# Arrangement properties
current = arrangements.current  # Currently active arrangement
max_tracks = arrangements.max_tracks  # 199 or 500 depending on version
loop_pos = arrangements.loop_pos  # (start, end) tuple
time_sig = arrangements.time_signature  # Time signature object
```

Implementation: [pyflp/project.py:156-181]().

**Sources**: [pyflp/project.py:156-181]()

---

## Event ID Reference for Project

The following table maps `Project` properties to their underlying event IDs defined in `ProjectID` enum:

| Property | Event ID | Event Type | Value Range/Type |
|----------|----------|------------|------------------|
| `looped` | `ProjectID.LoopActive` (9) | `BoolEvent` | Boolean |
| `show_info` | `ProjectID.ShowInfo` (10) | `BoolEvent` | Boolean |
| `main_volume` | `ProjectID._Volume` (12) | `U8Event` | 0-255 |
| `pan_law` | `ProjectID.PanLaw` (23) | `U8Event` | 0 or 2 |
| `licensed` | `ProjectID.Licensed` (28) | `BoolEvent` | Boolean |
| `main_pitch` | `ProjectID.Pitch` (WORD+16) | `I16Event` | -1200 to +1200 |
| `tempo` | `ProjectID.Tempo` (DWORD+28) | `U32Event` | Special encoding |
| `title` | `ProjectID.Title` (TEXT+2) | String | Any text |
| `comments` | `ProjectID.Comments` (TEXT+3) | String | Any text |
| `url` | `ProjectID.Url` (TEXT+5) | String | Any text |
| `version` | `ProjectID.FLVersion` (TEXT+7) | `AsciiEvent` | Version string |
| `licensee` | `ProjectID.Licensee` (TEXT+8) | String | Any text |
| `data_path` | `ProjectID.DataPath` (TEXT+10) | String | Path string |
| `genre` | `ProjectID.Genre` (TEXT+14) | String | Any text |
| `artists` | `ProjectID.Artists` (TEXT+15) | String | Any text |
| `created_on`/`time_spent` | `ProjectID.Timestamp` (DATA+29) | `TimestampEvent` | Delphi date values |

**Sources**: [pyflp/project.py:114-135]()

---

## Summary

The `Project` class provides:

1. **Metadata access**: Title, comments, artists, genre, URL, licensee
2. **Timing configuration**: Tempo (10-522 BPM), PPQ (specific values only)
3. **Global settings**: Pan law, main pitch, main volume, loop state
4. **Version information**: FL Studio version, file format type
5. **Time tracking**: Creation timestamp, total work time
6. **Subsystem navigation**: Access to channels, mixer, patterns, arrangements

All properties use the descriptor pattern ([pyflp/_descriptors.py:55-119]()) to provide transparent event access with validation. Changes to properties automatically update the underlying events in the `EventTree`.

**Sources**: [pyflp/project.py:144-404](), [pyflp/_descriptors.py:55-119]()

---

# Page: Channels & Instruments

# Channels & Instruments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/reference/channel/automation.rst](docs/reference/channel/automation.rst)
- [docs/reference/channel/instrument.rst](docs/reference/channel/instrument.rst)
- [docs/reference/channel/layer.rst](docs/reference/channel/layer.rst)
- [docs/reference/channel/sampler.rst](docs/reference/channel/sampler.rst)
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
- [tests/assets/FL 20.8.4.flp](tests/assets/FL 20.8.4.flp)
- [tests/test_arrangement.py](tests/test_arrangement.py)
- [tests/test_channel.py](tests/test_channel.py)
- [tests/test_events.py](tests/test_events.py)
- [tests/test_mixer.py](tests/test_mixer.py)
- [tests/test_pattern.py](tests/test_pattern.py)
- [tests/test_project.py](tests/test_project.py)

</details>



This page explains how to work with channels in the FL Studio Channel Rack using PyFLP. Channels are the sound sources in an FL Studio project, including samplers, synthesizers, automation clips, and layered channels. For information about patterns and notes that channels play, see [Patterns & Notes](#4.3). For plugin-specific functionality, see [Plugins (VST & Native)](#4.6).

## Channel Type Hierarchy

FL Studio organizes channels into distinct types, each with specific capabilities and properties. PyFLP models this hierarchy through specialized classes.

```mermaid
graph TB
    Channel["Channel<br/>(Base Class)"]
    Sampler["Sampler<br/>Audio clips & samples"]
    Instrument["Instrument<br/>VST/Native synths"]
    Layer["Layer<br/>Multi-channel container"]
    Automation["Automation<br/>Parameter automation"]
    
    Channel --> Sampler
    Channel --> Instrument
    Channel --> Layer
    Channel --> Automation
    
    Sampler --> SamplerProps["• sample_path<br/>• fx<br/>• filter<br/>• envelopes<br/>• playback"]
    Instrument --> InstrumentProps["• plugin<br/>• arp<br/>• delay<br/>• polyphony"]
    Layer --> LayerProps["• children<br/>• crossfade<br/>• random"]
    Automation --> AutomationProps["• points<br/>• lfo"]
```

**Sources:** [pyflp/channel.py:401-414](), [pyflp/channel.py:1177-1352]()

## Accessing the Channel Rack

The Channel Rack is accessed through the `Project` object and provides an iterator over all channels plus rack-level properties.

```mermaid
graph LR
    Project["Project"] -->|.channels| ChannelRack["ChannelRack"]
    ChannelRack -->|iteration| Channel1["Channel 0"]
    ChannelRack -->|iteration| Channel2["Channel 1"]
    ChannelRack -->|iteration| ChannelN["Channel N"]
    ChannelRack -->|.groups| DisplayGroup["DisplayGroup"]
    ChannelRack --> RackProps["• height<br/>• swing<br/>• fit_to_steps"]
    
    Channel1 --> Type1["type: Sampler"]
    Channel2 --> Type2["type: Instrument"]
    ChannelN --> TypeN["type: Layer"]
```

**Sources:** [pyflp/project.py:208-223](), [pyflp/channel.py:1427-1540]()

### Basic Channel Access

```python
import pyflp

project = pyflp.parse("project.flp")
rack = project.channels

# Iterate over all channels
for channel in rack:
    print(f"{channel.name} - {channel.display_name}")

# Access by index (0-based)
first_channel = rack[0]

# Access by name
kick = rack["Kick"]

# Get channel count
num_channels = len(rack)  # or project.channel_count

# Rack properties
print(f"Rack height: {rack.height}px")
print(f"Global swing: {rack.swing}")
```

**Sources:** [pyflp/channel.py:1484-1519](), [tests/test_channel.py:53-59]()

## Common Channel Properties

All channel types share a base set of properties defined in the `Channel` class.

### Identity and Organization

| Property | Type | Description | Event ID |
|----------|------|-------------|----------|
| `iid` | `int` | Internal index (0-based) | Derived |
| `name` | `str` | User-assigned name | `ChannelID._Name` |
| `display_name` | `str` | Name shown in UI (auto-generated if `name` is None) | Computed |
| `color` | `RGBA` | Channel color (values <20 ignored by FL) | `ChannelID.Color` |
| `icon` | `int` | Icon ID (0 = none) | `ChannelID.Icon` |
| `group` | `DisplayGroup` | Parent display group | `ChannelID.GroupNum` |

**Sources:** [pyflp/channel.py:1177-1237]()

### State Properties

| Property | Type | Description | Default |
|----------|------|-------------|---------|
| `enabled` | `bool` | Whether channel is enabled | `True` |
| `locked` | `bool` | Whether channel settings are locked | `False` |
| `zipped` | `bool` | Whether sample is stored in project file | `False` |

**Sources:** [pyflp/channel.py:1239-1272]()

### Audio Properties

| Property | Type | Range | Description |
|----------|------|-------|-------------|
| `pan` | `int` | 0 (left) to 12800 (right) | Stereo panning |
| `volume` | `int` | 0 to 12800 | Channel volume |
| `insert` | `int` | -1 to 127 | Target mixer insert (-1 = none) |

**Sources:** [pyflp/channel.py:1274-1313]()

### Example: Working with Properties

```python
# Get a channel by name
kick = rack["Kick"]

# Check and modify properties
if kick.enabled:
    kick.volume = 10000  # Reduce volume
    kick.color = RGBA(255, 0, 0, 0)  # Set to red
    kick.insert = 10  # Route to insert 10

# Check channel type
if isinstance(kick, pyflp.channel.Sampler):
    print(f"Sample path: {kick.sample_path}")
elif isinstance(kick, pyflp.channel.Instrument):
    print(f"Plugin: {kick.plugin}")
```

**Sources:** [tests/test_channel.py:71-109]()

## Channel Type Detection

PyFLP automatically determines channel types during parsing based on `ChannelID.Type` events and content analysis.

```mermaid
graph TD
    Parse["Parse Channel Events"] --> CheckType["Check ChannelID.Type"]
    CheckType --> Type0["Type = 0<br/>Sampler"]
    CheckType --> Type2["Type = 2<br/>Native"]
    CheckType --> Type3["Type = 3<br/>Layer"]
    CheckType --> Type4["Type = 4<br/>Instrument"]
    CheckType --> Type5["Type = 5<br/>Automation"]
    
    Type0 --> SamplerClass["Sampler()"]
    Type2 --> CheckNative["Has PluginID.Data?"]
    Type3 --> LayerClass["Layer()"]
    Type4 --> InstrumentClass["Instrument()"]
    Type5 --> AutomationClass["Automation()"]
    
    CheckNative -->|Yes| InstrumentClass
    CheckNative -->|No| SamplerClass
```

**Sources:** [pyflp/channel.py:1496-1517]()

## Sampler Channels

Samplers handle audio clips and samples with extensive audio manipulation capabilities.

### Sampler Structure

```mermaid
graph TB
    Sampler["Sampler"] --> SamplePath["sample_path: Path<br/>Audio file location"]
    Sampler --> Content["content: Content<br/>Loading & processing"]
    Sampler --> FX["fx: FX<br/>Pre-computed effects"]
    Sampler --> Filter["filter: Filter<br/>Cutoff & resonance"]
    Sampler --> Playback["playback: Playback<br/>Loop & timing"]
    Sampler --> TS["stretching: TimeStretching<br/>Pitch & time"]
    Sampler --> Envelopes["envelopes: dict<br/>5 PAHDSR envelopes"]
    Sampler --> LFOs["lfos: dict<br/>5 LFO modulators"]
    
    Envelopes --> EnvTypes["Panning<br/>Volume<br/>Mod X<br/>Mod Y<br/>Pitch"]
    LFOs --> LFOTypes["Panning<br/>Volume<br/>Mod X<br/>Mod Y<br/>Pitch"]
```

**Sources:** [pyflp/channel.py:1028-1175]()

### Sampler FX Section

The `FX` model provides pre-computed effects applied before routing to the mixer.

```python
sampler = rack["Audio Clip"]
fx = sampler.fx

# Boost and processing
fx.boost = 200         # Pre-amp gain (0-256)
fx.clip = True         # Clip output at 0dB

# Filters
fx.cutoff = 512        # Filter Mod X (16-1024)
fx.resonance = 320     # Filter Mod Y (0-640)

# Fades and timing
fx.fade_in = 512       # Quick fade-in (0-1024)
fx.fade_out = 256      # Quick fade-out (0-1024)
fx.fade_stereo = True  # Stereo fade mode

# Frequency manipulation
fx.freq_tilt = 128     # Frequency balance (0-256, 128=center)
fx.stereo_delay = 2048 # Stereo delay (0-4096, 2048=center)

# Sample trimming
fx.start = 0.0         # Sample start point (0.0-1.0)
fx.length = 1.0        # Sample end point (0.0-1.0)
fx.trim = 50           # Silence trim threshold (0-256)
fx.fix_trim = False    # Legacy trim compatibility

# Special effects
fx.ringmod = (128, 128)  # (mix, frequency) both 0-256
fx.pogo = 256          # Pitch bend (0-512, 256=center)
fx.reverse = False     # Play sample backwards
fx.swap_stereo = False # Swap L/R channels
```

**Sources:** [pyflp/channel.py:657-786](), [tests/test_channel.py:223-250]()

### Sampler Envelopes and LFOs

Each sampler has 5 independent envelope generators and 5 LFOs for modulation.

```python
sampler = rack["Plucked"]

# Access envelopes by name
volume_env = sampler.envelopes["Volume"]
mod_x_env = sampler.envelopes["Mod X"]

# Envelope parameters (all accept ranges shown in comments)
volume_env.enabled = True
volume_env.predelay = 100      # 100-65536
volume_env.attack = 20000      # 100-65536
volume_env.hold = 20000        # 100-65536  
volume_env.decay = 30000       # 100-65536
volume_env.sustain = 50        # 0-128
volume_env.release = 20000     # 100-65536
volume_env.amount = 64         # -128 to +128
volume_env.synced = True       # Tempo sync

# Tension controls curve shape (-128 to +128)
volume_env.attack_tension = 0
volume_env.decay_tension = 0
volume_env.release_tension = -101

# LFOs use similar parameter names
pan_lfo = sampler.lfos["Panning"]
pan_lfo.amount = 32            # -128 to +128
pan_lfo.speed = 32950          # 200-65536, tempo-synced values
pan_lfo.shape = LFOShape.Sine  # Sine, Triangle, Pulse
pan_lfo.synced = True          # Tempo sync
pan_lfo.retrig = True          # Phase retrigger mode
pan_lfo.predelay = 100         # 100-65536
pan_lfo.attack = 20000         # 100-65536
```

**Sources:** [pyflp/channel.py:788-909](), [pyflp/channel.py:911-969](), [tests/test_channel.py:188-214]()

### Filter Configuration

```python
sampler = rack["Bass"]
filter = sampler.filter

filter.type = FilterType.SVFLPx2  # Various filter types available
filter.mod_x = 128                # Cutoff (0-256)
filter.mod_y = 64                 # Resonance (0-256)
```

**Sources:** [pyflp/channel.py:554-568](), [tests/test_channel.py:216-221]()

### Playback and Stretching

```python
sampler = rack["Vocal"]

# Playback controls
playback = sampler.playback
playback.start_offset = 1000  # Start position offset (PPQ-dependent)
playback.use_loop_points = True
playback.ping_pong_loop = False

# Time stretching
stretch = sampler.stretching
stretch.mode = StretchMode.E3Generic
stretch.time = 1.0              # Linear time stretch (0.0-2.0)
stretch.pitch = 0               # Pitch shift in cents (-1200 to +1200)
stretch.multiplier = 1.0        # Logarithmic multiplier
```

**Sources:** [pyflp/channel.py:1065-1105](), [pyflp/channel.py:1107-1153]()

### Content Settings

```python
sampler = rack["Drum Loop"]
content = sampler.content

content.keep_on_disk = True       # Don't load into memory
content.resample = False          # High-quality resampling
content.load_regions = False      # Load defined sample regions
content.load_slices = True        # Load slice markers
content.declick_mode = DeclickMode.Generic
```

**Sources:** [pyflp/channel.py:1155-1175](), [tests/test_channel.py:175-182]()

## Instrument Channels

Instruments host VST/AU plugins and native FL Studio synthesizers.

### Instrument-Specific Features

```mermaid
graph TB
    Instrument["Instrument"] --> Plugin["plugin: AnyPlugin<br/>Loaded synthesizer"]
    Instrument --> Shared["Shared with Sampler:<br/>• arp<br/>• delay<br/>• keyboard<br/>• polyphony<br/>• time<br/>• tracking<br/>• level_adjusts"]
```

**Sources:** [pyflp/channel.py:1342-1352]()

### Arpeggiator

```python
instrument = rack["Plucked"]
arp = instrument.arp

arp.direction = ArpDirection.UpDownBounce  # Off, Up, Down, UpDownBounce, UpDownSticky, Random
arp.range = 2                  # Range in octaves
arp.chord = 0                  # Arpeggio chord index
arp.time = 0.25                # Note delay
arp.gate = 0.8                 # Note length factor
arp.slide = True               # Slide between notes
arp.repeat = 1                 # Note repetitions
```

**Sources:** [pyflp/channel.py:445-472]()

### Delay / Echo

```python
instrument = rack["Synth"]
delay = instrument.delay

delay.echoes = 5               # Number of echoes (1-10)
delay.feedback = 12800         # Echo decay (0-25600, 200%)
delay.time = 144               # Tempo-synced delay time (PPQ-dependent)
delay.pan = -3200              # Pan (-6400 to +6400)
delay.pitch_shift = 0          # Cents (-1200 to +1200)
delay.mod_x = 128              # Effect modulation (0-256)
delay.mod_y = 128              # Effect modulation (0-256)
delay.fat_mode = False         # Fat mode toggle
delay.ping_pong = True         # Ping-pong delay
```

**Sources:** [pyflp/channel.py:474-552](), [tests/test_channel.py:111-121]()

### Polyphony Settings

```python
instrument = rack["Lead"]
poly = instrument.polyphony

poly.max = 8                   # Max voices
poly.mono = False              # Monophonic mode
poly.porta = True              # Portamento mode
poly.slide = 820               # Portamento time (0-1660, nonlinear)
```

**Sources:** [pyflp/channel.py:971-997](), [tests/test_channel.py:132-138]()

### Keyboard Settings

```python
instrument = rack["Piano"]
keyboard = instrument.keyboard

keyboard.root_note = 60        # C5 (0-131, C0-B10)
keyboard.fine_tune = 0         # -100 to +100 cents
keyboard.main_pitch = True     # Affected by project main pitch
keyboard.add_root = False      # Add root note vs pitch shift
keyboard.key_region = (48, 72) # (start, end) playable range
```

**Sources:** [pyflp/channel.py:1035-1063](), [tests/test_channel.py:123-130]()

### Tracking (Key Tracking)

```python
instrument = rack["Bass"]
tracking = instrument.tracking["keyboard"]

tracking.middle_value = 60     # Reference note (0-131)
tracking.pan = 0               # Pan tracking (-256 to +256)
tracking.mod_x = 0             # Filter tracking (-256 to +256)
tracking.mod_y = 0             # Resonance tracking (-256 to +256)
```

**Sources:** [pyflp/channel.py:999-1033](), [tests/test_channel.py:152-161]()

### Time Settings

```python
instrument = rack["Drum"]
time = instrument.time

time.swing = 64                # Swing amount (0-128)
time.shift = 0                 # Fine time shift (0-1024)
time.gate = 1447               # Note gate (450-1447, 1447=off)
time.full_porta = False        # Bypass gate when porta is on
```

**Sources:** [pyflp/channel.py:584-617](), [tests/test_channel.py:143-150]()

## Automation Channels

Automation channels control parameters over time using either automation points or an LFO.

### Automation Structure

```mermaid
graph LR
    Automation["Automation"] --> Points["AutomationPoint[]<br/>Breakpoint automation"]
    Automation --> LFO["AutomationLFO<br/>LFO modulation"]
    
    Points --> PointProps["• position<br/>• value<br/>• tension"]
    LFO --> LFOProps["• amount<br/>• speed<br/>• shape<br/>• synced<br/>• retrig"]
```

**Sources:** [pyflp/channel.py:1354-1425]()

### Working with Automation Points

```python
automation = rack["Cutoff Automation"]

# Iterate over automation points
for point in automation:
    print(f"Position: {point.position}, Value: {point.value}")
    print(f"Tension: {point.tension}")  # Curve tension

# Access specific points
first_point = automation.points[0]
first_point.value = 0.75
first_point.tension = 0.0  # Linear curve
```

**Sources:** [pyflp/channel.py:1402-1425](), [tests/test_channel.py:66-69]()

### Automation LFO

```python
automation = rack["LFO Automation"]
lfo = automation.lfo

lfo.amount = 64                # LFO depth (-128 to +128)
lfo.speed = 32950              # LFO speed (200-65536)
lfo.shape = LFOShape.Sine      # Sine, Triangle, Pulse
lfo.synced = True              # Tempo sync
lfo.retrig = False             # Global vs retriggered
lfo.predelay = 100             # Pre-delay (100-65536)
lfo.attack = 20000             # Attack time (100-65536)
```

**Sources:** [pyflp/channel.py:1377-1425](), [tests/test_channel.py:61-64]()

## Layer Channels

Layers group multiple child channels for unified control.

```python
layer = rack["Drum Kit"]

# Layer-specific properties
layer.crossfade = True         # Crossfade between children
layer.random = False           # Random child selection

# Child channels (read-only property)
num_children = layer.children  # Returns count
```

**Sources:** [pyflp/channel.py:1315-1340](), [tests/test_channel.py:167-173]()

## Display Groups

Display groups organize channels in the Channel Rack UI.

### Accessing Groups

```python
rack = project.channels

# Iterate over groups
for group in rack.groups:
    print(f"Group: {group.name}")

# Get channel's group
kick = rack["Kick"]
print(f"Kick is in group: {kick.group.name}")

# Check group membership
for channel in rack:
    if channel.group.name == "Drums":
        print(f"  {channel.name}")
```

**Sources:** [pyflp/channel.py:1521-1530](), [tests/test_channel.py:79-87]()

## Plugin Integration

Channels and mixer slots can host plugins. See [Plugins (VST & Native)](#4.6) for detailed plugin functionality.

```python
instrument = rack["Synth"]

# Check if plugin is loaded
if instrument.plugin:
    plugin = instrument.plugin
    print(f"Plugin: {plugin.name}")
    
    # Common plugin properties (see page 4.6 for details)
    plugin.visible = False     # Hide plugin window
    plugin.detached = True     # Detach from FL Studio window
    plugin.page = WrapperPage.Editor  # Active page
```

**Sources:** [pyflp/channel.py:1313](), [pyflp/plugin.py:356-410]()

## Routing Channels to Mixer

```python
# Route channel to specific insert
channel = rack["Kick"]
channel.insert = 10  # Route to insert 10 (-1 for none, 0-127)

# Check routing
if channel.insert >= 0:
    print(f"Routed to insert {channel.insert}")
else:
    print("Not routed to mixer")
```

**Sources:** [pyflp/channel.py:1307-1313](), [tests/test_channel.py:140-142]()

## Summary

**Channel Type Usage:**
- **Sampler**: Audio clips with extensive FX, filtering, envelopes, and time stretching
- **Instrument**: VST/AU/Native plugins with shared controls (arp, delay, keyboard, polyphony)
- **Automation**: Parameter automation via points or LFO
- **Layer**: Groups multiple channels with crossfade/random options

**Key Access Patterns:**
- `project.channels` → `ChannelRack` iterator and properties
- `rack[index]` or `rack["name"]` → Individual `Channel` instances
- Type-checking with `isinstance()` for type-specific features
- Nested models accessed via properties (e.g., `sampler.fx`, `instrument.arp`)

**Sources:** [pyflp/channel.py:1-1540](), [tests/test_channel.py:1-267]()

---

# Page: Patterns & Notes

# Patterns & Notes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/architecture/reference.rst](docs/architecture/reference.rst)
- [docs/handbook.rst](docs/handbook.rst)
- [docs/index.rst](docs/index.rst)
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
- [tests/assets/FL 20.8.4.flp](tests/assets/FL 20.8.4.flp)
- [tests/test_arrangement.py](tests/test_arrangement.py)
- [tests/test_channel.py](tests/test_channel.py)
- [tests/test_events.py](tests/test_events.py)
- [tests/test_mixer.py](tests/test_mixer.py)
- [tests/test_pattern.py](tests/test_pattern.py)
- [tests/test_project.py](tests/test_project.py)

</details>



This page covers working with FL Studio patterns, including creating and modifying MIDI notes, automation controllers, and timemarkers. Patterns are reusable sequences that can contain note data and automation, which are then placed on the arrangement playlist.

For information about channels (instruments/samplers), see [Channels & Instruments](#4.2). For information about the arrangement and playlist items, see [Arrangements & Tracks](#4.5).

---

## Overview

A **Pattern** in FL Studio is a container for MIDI note sequences, automation data (controllers), and timemarkers. Patterns can be placed as clips on the arrangement playlist and contain note data that triggers channels in the channel rack.

The pattern system in PyFLP is organized as follows:

```mermaid
graph TB
    Project["Project"]
    Patterns["Patterns<br/>(Collection)"]
    Pattern1["Pattern"]
    Pattern2["Pattern"]
    Pattern3["Pattern"]
    Notes["notes<br/>(Iterator[Note])"]
    Controllers["controllers<br/>(Iterator[Controller])"]
    Timemarkers["timemarkers<br/>(Iterator[TimeMarker])"]
    Note1["Note"]
    Note2["Note"]
    Ctrl1["Controller"]
    Ctrl2["Controller"]
    TM1["TimeMarker"]
    
    Project -->|"patterns"| Patterns
    Patterns --> Pattern1
    Patterns --> Pattern2
    Patterns --> Pattern3
    Pattern1 --> Notes
    Pattern1 --> Controllers
    Pattern1 --> Timemarkers
    Notes --> Note1
    Notes --> Note2
    Controllers --> Ctrl1
    Controllers --> Ctrl2
    Timemarkers --> TM1
```

**Sources**: [pyflp/pattern.py:1-361](), [pyflp/project.py:252-261]()

---

## Accessing Patterns

Patterns are accessed through the `Project.patterns` property, which returns a `Patterns` collection:

```python
import pyflp

project = pyflp.parse("project.flp")

# Access all patterns
for pattern in project.patterns:
    print(f"Pattern: {pattern.name}, IID: {pattern.iid}")

# Get pattern by index (0-based)
first_pattern = project.patterns[0]

# Get pattern by name
named_pattern = project.patterns["My Pattern"]

# Get currently selected pattern
current = project.patterns.current

# Get total number of patterns
count = len(project.patterns)

# Check if cut notes are played
play_cut_notes = project.patterns.play_cut_notes
```

The `Patterns` collection supports iteration, indexing by position, and lookup by name.

**Sources**: [pyflp/pattern.py:317-361](), [pyflp/project.py:252-261]()

---

## Pattern Properties

Each `Pattern` object exposes several properties that control its behavior and appearance:

| Property | Type | Description |
|----------|------|-------------|
| `iid` | `int` | Internal 1-based index (read/write) |
| `name` | `str` | User-assigned name |
| `color` | `RGBA` | Pattern color in FL Studio interface |
| `length` | `int` | Number of steps × PPQ (None if in Auto mode) |
| `looped` | `bool` | Whether pattern is in live loop mode (FL 2.5.0+) |

```python
pattern = project.patterns[0]

# Read pattern properties
print(f"Pattern IID: {pattern.iid}")
print(f"Pattern name: {pattern.name}")
print(f"Pattern color: {pattern.color}")
print(f"Pattern length: {pattern.length}")
print(f"Is looped: {pattern.looped}")

# Modify pattern properties
pattern.name = "Drums"
pattern.color = RGBA(1.0, 0.0, 0.0, 0.0)  # Red
pattern.looped = True
```

**Note**: When `looped` is `False`, the pattern is in "Auto" mode and `length` returns `None`.

**Sources**: [pyflp/pattern.py:234-314](), [pyflp/pattern.py:88-108]()

---

## Pattern-Event Relationship

The following diagram shows how pattern data is stored in the FLP file format and exposed through the model layer:

```mermaid
graph TB
    subgraph "Binary FLP File"
        FLP["FLP File"]
        PatternEvents["Pattern Events"]
        NotesEvt["NotesEvent<br/>PatternID.Notes"]
        CtrlEvt["ControllerEvent<br/>PatternID.Controllers"]
    end
    
    subgraph "Event Layer"
        EventTree["EventTree"]
        PatternNew["PatternID.New"]
        PatternName["PatternID.Name"]
        PatternColor["PatternID.Color"]
        PatternLength["PatternID.Length"]
        PatternNotes["PatternID.Notes"]
        PatternCtrl["PatternID.Controllers"]
    end
    
    subgraph "Model Layer"
        Patterns["Patterns"]
        Pattern["Pattern"]
        NoteProp["notes property"]
        CtrlProp["controllers property"]
        NoteModel["Note<br/>(ItemModel)"]
        CtrlModel["Controller<br/>(ItemModel)"]
    end
    
    FLP --> PatternEvents
    PatternEvents --> NotesEvt
    PatternEvents --> CtrlEvt
    
    NotesEvt --> EventTree
    CtrlEvt --> EventTree
    EventTree --> PatternNew
    EventTree --> PatternName
    EventTree --> PatternColor
    EventTree --> PatternLength
    EventTree --> PatternNotes
    EventTree --> PatternCtrl
    
    Patterns --> Pattern
    Pattern --> NoteProp
    Pattern --> CtrlProp
    NoteProp --> NoteModel
    CtrlProp --> CtrlModel
    PatternNotes -.->|"yields from"| NoteModel
    PatternCtrl -.->|"yields from"| CtrlModel
```

**Sources**: [pyflp/pattern.py:49-86](), [pyflp/_events.py:349-379]()

---

## Working with Notes

Notes are MIDI note events stored within a pattern. Each `Note` is an `ItemModel` wrapping a struct from the `NotesEvent`.

### Accessing Notes

```python
pattern = project.patterns["Melody"]

# Iterate over all notes
for note in pattern.notes:
    print(f"Key: {note.key}, Position: {note.position}")

# Notes is an iterator, convert to list for indexing
notes_list = list(pattern.notes)
first_note = notes_list[0]
```

**Note**: The `notes` property returns an iterator, not a list. Convert to a list if you need random access.

### Note Properties

The `Note` class exposes the following properties:

| Property | Type | Range | Default | Description |
|----------|------|-------|---------|-------------|
| `key` | `str` or `int` | 0-131 (C0-B10) | - | Note pitch with octave |
| `position` | `int` | - | - | PPQ-dependent position |
| `length` | `int` | - | 0 | Note duration (0 for step sequencer) |
| `rack_channel` | `int` | - | - | Channel IID this note triggers |
| `velocity` | `int` | 0-128 | 100 | Note velocity |
| `pan` | `int` | 0-128 | 64 | Panning (0=left, 128=right) |
| `release` | `int` | 0-128 | 64 | Release velocity |
| `fine_pitch` | `int` | 0-240 | 120 | Fine pitch (-1200 to +1200 cents) |
| `mod_x` | `int` | 0-255 | 128 | Plugin-configurable parameter X |
| `mod_y` | `int` | 0-255 | 128 | Plugin-configurable parameter Y |
| `midi_channel` | `int` | 0-15 | - | MIDI channel / note color |
| `group` | `int` | - | 0 | Group number (0 = ungrouped) |
| `slide` | `bool` | - | False | Whether note slides to next note |

```python
note = list(pattern.notes)[0]

# Read note properties
print(f"Key: {note.key}")  # e.g., "C5"
print(f"Position: {note.position}")
print(f"Length: {note.length}")
print(f"Velocity: {note.velocity}")
print(f"Channel IID: {note.rack_channel}")

# Modify note properties
note.key = "D#5"  # Set by name
note.key = 63     # Or by MIDI note number
note.velocity = 120
note.pan = 0      # Pan fully left
note.slide = True
```

### Note Key Representation

The `key` property can be set using either:
- **String format**: Note name + octave (e.g., `"C5"`, `"A#3"`)
- **Integer format**: MIDI note number 0-131 (C0 to B10)

Only sharp key names are used (C#, D#, etc.), not flats.

```python
note.key = "C#5"   # String format
note.key = 61      # Integer format (equivalent)
print(note.key)    # Always returns string: "C#5"
```

### Note Structure Details

```mermaid
graph LR
    subgraph "NotesEvent Structure"
        NotesEvt["NotesEvent<br/>(ListEventBase)"]
        Struct1["Struct[0]"]
        Struct2["Struct[1]"]
        Struct3["Struct[2]"]
    end
    
    subgraph "Note Fields (24 bytes each)"
        position["position: Int32ul"]
        flags["flags: Int16ul"]
        rack_channel["rack_channel: Int16ul"]
        length["length: Int32ul"]
        key["key: Int16ul"]
        group["group: Int16ul"]
        fine_pitch["fine_pitch: Int8ul"]
        release["release: Int8ul"]
        midi_channel["midi_channel: Int8ul"]
        pan["pan: Int8ul"]
        velocity["velocity: Int8ul"]
        mod_x["mod_x: Int8ul"]
        mod_y["mod_y: Int8ul"]
    end
    
    subgraph "Note Model"
        NoteModel["Note<br/>ItemModel"]
        NoteProps["Properties via<br/>StructProp/FlagProp"]
    end
    
    NotesEvt --> Struct1
    NotesEvt --> Struct2
    NotesEvt --> Struct3
    
    Struct1 --> position
    Struct1 --> flags
    Struct1 --> rack_channel
    Struct1 --> length
    Struct1 --> key
    Struct1 --> group
    Struct1 --> fine_pitch
    Struct1 --> release
    Struct1 --> midi_channel
    Struct1 --> pan
    Struct1 --> velocity
    Struct1 --> mod_x
    Struct1 --> mod_y
    
    Struct1 -.->|"ItemModel wraps"| NoteModel
    NoteModel --> NoteProps
```

**Sources**: [pyflp/pattern.py:67-86](), [pyflp/pattern.py:110-221]()

---

## Working with Controllers

Controllers are automation points for channel parameters stored within a pattern.

### Accessing Controllers

```python
pattern = project.patterns["Automation"]

# Iterate over controllers
for controller in pattern.controllers:
    print(f"Channel: {controller.channel}, Position: {controller.position}")
    print(f"Value: {controller.value}")

# Convert to list for indexing
controllers_list = list(pattern.controllers)
```

### Controller Properties

| Property | Type | Description |
|----------|------|-------------|
| `channel` | `int` | Containing channel's IID |
| `position` | `int` | PPQ-dependent position |
| `value` | `float` | Automation value |

```python
ctrl = list(pattern.controllers)[0]

# Read controller properties
print(f"Channel IID: {ctrl.channel}")
print(f"Position: {ctrl.position}")
print(f"Value: {ctrl.value}")

# Modify controller properties
ctrl.position = 384  # Move to different position
ctrl.value = 0.75    # Change automation value
```

**Sources**: [pyflp/pattern.py:49-59](), [pyflp/pattern.py:223-232]()

---

## Working with Timemarkers

Patterns can contain timemarkers that provide visual markers in the piano roll.

```python
pattern = project.patterns["Marked"]

# Iterate over timemarkers
for timemarker in pattern.timemarkers:
    print(f"Name: {timemarker.name}")
    print(f"Position: {timemarker.position}")
```

For detailed information about timemarkers, see the `TimeMarker` class documentation.

**Sources**: [pyflp/pattern.py:311-314]()

---

## Pattern Iteration and Grouping

The `Patterns` collection uses a custom iteration strategy because `PatternID.New` events occur twice per pattern:

```mermaid
graph TB
    subgraph "EventTree"
        Events["All Events in EventTree"]
    end
    
    subgraph "Pattern Grouping Logic"
        Iterate["Iterate over IndexedEvents"]
        CheckNew["Check if PatternID.New"]
        SaveID["Save pattern IID"]
        CheckRelevant["Check if event in PatternID/TimeMarkerID"]
        Group["Group by pattern IID"]
    end
    
    subgraph "Pattern Creation"
        Dict["DefaultDict[int, list[IndexedEvent]]"]
        CreateTree["Create EventTree for each pattern"]
        CreatePattern["Instantiate Pattern"]
    end
    
    Events --> Iterate
    Iterate --> CheckNew
    CheckNew -->|Yes| SaveID
    CheckNew -->|No| CheckRelevant
    SaveID --> CheckRelevant
    CheckRelevant -->|Yes| Group
    Group --> Dict
    Dict --> CreateTree
    CreateTree --> CreatePattern
```

This approach correctly handles the fact that `PatternID.New` appears twice: once before note/controller events and once before other pattern properties.

**Sources**: [pyflp/pattern.py:338-356]()

---

## Complete Usage Example

```python
import pyflp
from pyflp.types import RGBA

# Load project
project = pyflp.parse("song.flp")

# Access patterns
patterns = project.patterns
print(f"Total patterns: {len(patterns)}")

# Get specific pattern
pattern = patterns["Melody"]

# Read pattern info
print(f"Pattern: {pattern.name}")
print(f"IID: {pattern.iid}")
print(f"Color: {pattern.color}")
print(f"Length: {pattern.length}")
print(f"Looped: {pattern.looped}")

# Work with notes
for note in pattern.notes:
    if note.key.startswith("C"):  # All C notes
        print(f"C note at position {note.position}")
        note.velocity = 100  # Normalize velocity
        
# Work with controllers
for ctrl in pattern.controllers:
    print(f"Automation on channel {ctrl.channel}: {ctrl.value}")

# Work with timemarkers
for tm in pattern.timemarkers:
    print(f"Marker '{tm.name}' at position {tm.position}")

# Modify pattern properties
pattern.name = "New Melody"
pattern.color = RGBA(0.0, 1.0, 0.0, 0.0)  # Green

# Save changes
pyflp.save(project, "modified.flp")
```

**Sources**: [pyflp/pattern.py:1-361](), [tests/test_pattern.py:1-89]()

---

## Key Points

1. **Patterns** are accessed via `Project.patterns` and support iteration and lookup by index or name
2. **Notes** represent MIDI note events with properties like key, velocity, pan, and mod parameters
3. **Controllers** represent automation data for channel parameters
4. **Note.key** can be set as either a string (`"C5"`) or integer (60) and always returns a string
5. Both `notes` and `controllers` return iterators—convert to list for random access
6. Pattern `length` is PPQ-dependent and returns `None` when in Auto mode (`looped=False`)
7. Changes to note/controller properties automatically propagate back to the underlying event data

**Sources**: [pyflp/pattern.py:1-361](), [pyflp/_descriptors.py:1-213]()

---

# Page: Mixer & Effects

# Mixer & Effects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/architecture/reference.rst](docs/architecture/reference.rst)
- [docs/handbook.rst](docs/handbook.rst)
- [docs/index.rst](docs/index.rst)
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
- [tests/assets/FL 20.8.4.flp](tests/assets/FL 20.8.4.flp)
- [tests/test_arrangement.py](tests/test_arrangement.py)
- [tests/test_channel.py](tests/test_channel.py)
- [tests/test_events.py](tests/test_events.py)
- [tests/test_mixer.py](tests/test_mixer.py)
- [tests/test_pattern.py](tests/test_pattern.py)
- [tests/test_project.py](tests/test_project.py)

</details>



This page covers working with FL Studio's mixer system through PyFLP, including inserts (mixer tracks), effect slots, routing, and the built-in 3-band EQ. 

For information about plugins loaded in mixer slots, see [Plugins (VST & Native)](#4.6). For channel routing to mixer inserts, see [Channels & Instruments](#4.2).

---

## Overview

The mixer in FL Studio is organized hierarchically:

```mermaid
graph TB
    Project["Project"]
    Mixer["Mixer<br/>(pyflp.mixer.Mixer)"]
    Insert0["Insert 0<br/>(Master)"]
    Insert1["Insert 1"]
    InsertN["Insert N"]
    Slot0["Slot 0<br/>(pyflp.mixer.Slot)"]
    Slot1["Slot 1"]
    SlotM["Slot M"]
    EQ["InsertEQ<br/>(3-band)"]
    Plugin["Plugin<br/>(VSTPlugin, etc.)"]
    
    Project -->|".mixer"| Mixer
    Mixer -->|"[0] (master)"| Insert0
    Mixer -->|"[1]"| Insert1
    Mixer -->|"[n]"| InsertN
    Insert1 -->|"[0]"| Slot0
    Insert1 -->|"[1]"| Slot1
    Insert1 -->|"[m]"| SlotM
    Insert1 -->|".eq"| EQ
    Slot0 -->|".plugin"| Plugin
```

**Sources:** [pyflp/mixer.py:560-640](), [pyflp/project.py:263-267]()

---

## Accessing the Mixer

The mixer is accessed through the `Project.mixer` property, which returns a `Mixer` instance:

```python
import pyflp

project = pyflp.parse("project.flp")
mixer = project.mixer
```

The `Mixer` class provides iteration and indexed access to inserts:

```python
# Iterate over all inserts
for insert in mixer:
    print(f"Insert {insert.iid}: {insert.name}")

# Access specific insert
master = mixer[0]           # Master insert
insert_1 = mixer[1]         # Insert 1
insert_by_name = mixer["Drums"]  # By name
```

**Sources:** [pyflp/mixer.py:560-624](), [pyflp/project.py:263-267]()

---

## Insert Structure and Properties

```mermaid
graph LR
    Insert["Insert"]
    
    subgraph "Audio Processing"
        Volume["volume<br/>(0-16000)"]
        Pan["pan<br/>(-6400 to 6400)"]
        StereoSep["stereo_separation<br/>(-64 to 64)"]
        EQ["eq<br/>(InsertEQ)"]
    end
    
    subgraph "Routing"
        Input["input<br/>(insert index)"]
        Output["output<br/>(insert index)"]
        Routes["routes<br/>(send levels)"]
    end
    
    subgraph "State Flags"
        Enabled["enabled"]
        Bypassed["bypassed"]
        IsLocked["locked"]
        IsSolo["is_solo"]
        Reversed["polarity_reversed"]
        Swapped["channels_swapped"]
    end
    
    subgraph "Visual"
        Name["name"]
        Color["color (RGBA)"]
        Icon["icon"]
        Dock["dock (InsertDock)"]
        SepShown["separator_shown"]
    end
    
    Insert --> Volume
    Insert --> Pan
    Insert --> StereoSep
    Insert --> EQ
    Insert --> Input
    Insert --> Output
    Insert --> Routes
    Insert --> Enabled
    Insert --> Bypassed
    Insert --> IsLocked
    Insert --> IsSolo
    Insert --> Reversed
    Insert --> Swapped
    Insert --> Name
    Insert --> Color
    Insert --> Icon
    Insert --> Dock
    Insert --> SepShown
```

**Sources:** [pyflp/mixer.py:375-552]()

### Insert Indexing

Inserts use a special indexing scheme:
- **-1**: "Current" insert (the one currently selected in FL Studio)
- **0**: Master insert
- **1 to 127**: Regular inserts (max depends on FL Studio version)

The `Insert.iid` property returns this internal index:

```python
master = mixer[0]
print(master.iid)  # Returns 0

insert_125 = mixer[125]
print(insert_125.iid)  # Returns 125
```

**Sources:** [pyflp/mixer.py:406-408](), [pyflp/mixer.py:566-574]()

### Audio Properties

```python
insert = mixer[1]

# Volume (logarithmic scale)
# Min: 0 (silent), Max: 16000 (125%), Default: 12800 (100%)
insert.volume = 12800

# Pan (linear)
# Min: -6400 (100% left), Max: 6400 (100% right), Default: 0 (center)
insert.pan = 0

# Stereo separation (linear)
# Min: -64 (100% separated), Max: 64 (100% merged), Default: 0 (no effect)
insert.stereo_separation = 0
```

**Sources:** [pyflp/mixer.py:495-551]()

### State Flags

```python
insert = mixer[1]

# Enable/disable the insert
insert.enabled = True

# Bypass all effects in the insert
insert.bypassed = False

# Solo the insert
insert.is_solo = False

# Lock the insert (prevents accidental changes)
insert.locked = False

# Reverse polarity/phase
insert.polarity_reversed = False

# Swap left and right channels
insert.channels_swapped = False
```

**Sources:** [pyflp/mixer.py:421-509]()

### Visual Properties

```python
insert = mixer[1]

# Name
insert.name = "Kick"

# Color (values below 20 for any component are ignored by FL Studio)
from pyflp.types import RGBA
insert.color = RGBA(255, 0, 0, 0)  # Red

# Icon (internal FL Studio icon ID)
insert.icon = 42

# Dock position (Left, Middle, Right)
from pyflp.mixer import InsertDock
print(insert.dock)  # Returns InsertDock.Left, .Middle, or .Right

# Separator (visual divider before insert)
insert.separator_shown = False
```

**Sources:** [pyflp/mixer.py:427-531]()

---

## Effect Slots

Each insert contains up to 10 effect slots (version-dependent). Slots are accessed through indexed iteration:

```mermaid
graph TB
    Insert["Insert"]
    Slot0["Slot 0"]
    Slot1["Slot 1"]
    Slot9["Slot 9"]
    
    subgraph "Slot Properties"
        Plugin["plugin<br/>(VSTPlugin, Native)"]
        Enabled["enabled"]
        Mix["mix<br/>(-6400 to 6400)"]
        Name["name"]
        IntName["internal_name"]
        Color["color"]
        Icon["icon"]
        Index["index / iid"]
    end
    
    Insert -->|"[0]"| Slot0
    Insert -->|"[1]"| Slot1
    Insert -->|"[9]"| Slot9
    
    Slot0 --> Plugin
    Slot0 --> Enabled
    Slot0 --> Mix
    Slot0 --> Name
    Slot0 --> IntName
    Slot0 --> Color
    Slot0 --> Icon
    Slot0 --> Index
```

**Sources:** [pyflp/mixer.py:314-363]()

### Accessing Slots

```python
insert = mixer[1]

# Iterate all slots (includes empty ones)
for slot in insert:
    if slot.plugin:
        print(f"Slot {slot.index}: {slot.name}")

# Get specific slot by index
slot_0 = insert[0]

# Get slot by name
reverb_slot = insert["Fruity Reverb 2"]
```

**Sources:** [pyflp/mixer.py:388-419]()

### Slot Properties

```python
slot = insert[0]

# Plugin instance
plugin = slot.plugin  # Returns None if slot is empty
if plugin:
    print(f"Plugin type: {type(plugin).__name__}")

# Enable/disable the slot
slot.enabled = True

# Dry/wet mix
# Min: -6400 (100% left), Max: 6400 (100% right), Default: 0 (centered)
slot.mix = 0

# Slot name (user-given)
slot.name = "Reverb"

# Internal plugin name
print(slot.internal_name)  # e.g., "Fruity Wrapper" for VSTs

# Slot color
from pyflp.types import RGBA
slot.color = RGBA(0, 255, 0, 0)

# Icon and index
print(slot.icon)
print(slot.index)  # or slot.iid (0-based)
```

**Sources:** [pyflp/mixer.py:326-362]()

---

## Insert EQ

Each insert has a built-in 3-band post-effect EQ with adjustable frequency, gain, and resonance:

```mermaid
graph LR
    InsertEQ["InsertEQ"]
    
    subgraph "Low Band (Shelf)"
        LowFreq["low.freq<br/>(0-65536)<br/>Default: 5777 (90 Hz)"]
        LowGain["low.gain<br/>(-1800 to 1800)"]
        LowReso["low.reso<br/>(0-65536)<br/>Default: 17500"]
    end
    
    subgraph "Mid Band"
        MidFreq["mid.freq<br/>(0-65536)<br/>Default: 33145 (1500 Hz)"]
        MidGain["mid.gain<br/>(-1800 to 1800)"]
        MidReso["mid.reso<br/>(0-65536)<br/>Default: 17500"]
    end
    
    subgraph "High Band (Shelf)"
        HighFreq["high.freq<br/>(0-65536)<br/>Default: 55825 (8000 Hz)"]
        HighGain["high.gain<br/>(-1800 to 1800)"]
        HighReso["high.reso<br/>(0-65536)<br/>Default: 17500"]
    end
    
    InsertEQ --> LowFreq
    InsertEQ --> LowGain
    InsertEQ --> LowReso
    InsertEQ --> MidFreq
    InsertEQ --> MidGain
    InsertEQ --> MidReso
    InsertEQ --> HighFreq
    InsertEQ --> HighGain
    InsertEQ --> HighReso
```

**Sources:** [pyflp/mixer.py:262-292]()

### Working with EQ

```python
insert = mixer[1]
eq = insert.eq

# Low shelf band
low_band = eq.low
low_band.freq = 5777    # Frequency (nonlinear scale: 0=10Hz, 65536=16kHz)
low_band.gain = 0       # Gain (-1800 to 1800)
low_band.reso = 17500   # Resonance/Q (0 to 65536)

# Mid band (peaking)
mid_band = eq.mid
mid_band.freq = 33145
mid_band.gain = 0
mid_band.reso = 17500

# High shelf band
high_band = eq.high
high_band.freq = 55825
high_band.gain = 0
high_band.reso = 17500
```

**Sources:** [pyflp/mixer.py:262-292](), [pyflp/mixer.py:464-469]()

### EQ Band Properties

Each `InsertEQBand` provides three properties:

| Property | Range | Default | Description |
|----------|-------|---------|-------------|
| `freq` | 0 - 65536 | Band-dependent | Frequency (nonlinear, 10 Hz to 16 kHz) |
| `gain` | -1800 - 1800 | 0 | Gain/boost amount |
| `reso` | 0 - 65536 | 17500 | Resonance/Q factor |

**Sources:** [pyflp/mixer.py:203-233](), [pyflp/mixer.py:278-291]()

---

## Routing and Sends

```mermaid
graph LR
    Channel["Channel"]
    Insert1["Insert 1"]
    Insert2["Insert 2"]
    Insert3["Insert 3"]
    Master["Insert 0<br/>(Master)"]
    
    Channel -->|"routed_to"| Insert1
    Insert1 -->|"output"| Master
    Insert1 -.->|"send (routes)"| Insert2
    Insert1 -.->|"send (routes)"| Insert3
    Insert2 -->|"output"| Master
    Insert3 -->|"output"| Master
```

**Sources:** [pyflp/mixer.py:492-526]()

### Insert Routing

Each insert has primary routing via `output` and optional sends via `routes`:

```python
insert = mixer[1]

# Primary output (where insert is routed to)
insert.output = 0  # Route to master

# Input (which insert routes to this one)
# Read-only property
print(insert.input)  # e.g., 5

# Send levels (parallel routing to other inserts)
for send_level in insert.routes:
    print(f"Send level: {send_level}")
```

The `routes` property yields send volumes for inserts that this insert sends to. This is determined by:
1. The `InsertID.Routing` event (boolean flags indicating which inserts are routed to)
2. The `MixerParamsEvent` containing send volumes (starting at `RouteVolStart = 64`)

**Sources:** [pyflp/mixer.py:477-526]()

---

## Mixer Version Limits

The mixer's capacity has evolved across FL Studio versions:

| FL Version | Max Inserts | Max Slots |
|------------|-------------|-----------|
| 1.6.5 | 5 | 4 |
| 2.0.1 | 8 | 4 |
| 3.0.0 | 18 | 8 |
| 3.3.0 | 20 | 8 |
| 4.0.0 | 64 | 8 |
| 9.0.0 | 105 | 8 |
| 12.9.0 | 127 | 10 |

Access these limits through the mixer:

```python
max_inserts = mixer.max_inserts  # Version-dependent
max_slots = mixer.max_slots      # Version-dependent
```

**Sources:** [pyflp/mixer.py:566-577]()

---

## Common Operations

### Finding Inserts with Effects

```python
mixer = project.mixer

for insert in mixer:
    # Check if insert has any effects loaded
    has_effects = any(slot.plugin is not None for slot in insert)
    if has_effects:
        print(f"Insert {insert.iid} '{insert.name}' has effects:")
        for slot in insert:
            if slot.plugin:
                print(f"  Slot {slot.index}: {slot.name}")
```

### Analyzing Routing

```python
def print_routing_chain(mixer, insert_index):
    insert = mixer[insert_index]
    print(f"Insert {insert.iid}: {insert.name}")
    
    # Show output
    if insert.output is not None:
        output_insert = mixer[insert.output]
        print(f"  → Routes to: {output_insert.name}")
    
    # Show sends
    sends = list(insert.routes)
    if sends:
        print(f"  → Has {len(sends)} send(s)")

# Example
print_routing_chain(mixer, 1)
```

### Modifying Insert Settings

```python
insert = mixer[1]

# Configure audio properties
insert.volume = 12800       # 100%
insert.pan = 0              # Center
insert.stereo_separation = 0

# Configure EQ
insert.eq.low.gain = 300    # Boost low frequencies
insert.eq.mid.gain = 0
insert.eq.high.gain = -200  # Cut high frequencies

# Set visual properties
from pyflp.types import RGBA
insert.name = "Processed Drums"
insert.color = RGBA(255, 100, 0, 0)  # Orange
insert.separator_shown = True

# Enable effects in first slot
if insert[0].plugin:
    insert[0].enabled = True
    insert[0].mix = 6400  # 100% wet
```

### Batch Operations

```python
# Mute all inserts except master
for insert in mixer:
    if insert.iid != 0:  # Skip master
        insert.enabled = False

# Reset all EQ gains
for insert in mixer:
    insert.eq.low.gain = 0
    insert.eq.mid.gain = 0
    insert.eq.high.gain = 0

# Find inserts routed to master
master_inputs = [ins for ins in mixer if ins.output == 0]
print(f"{len(master_inputs)} inserts route to master")
```

**Sources:** [pyflp/mixer.py:560-640](), [tests/test_mixer.py:1-88]()

---

## Data Structure Details

### MixerParamsEvent

The `MixerParamsEvent` stores most mixer parameter values including slot enables/mix levels, insert volumes/pans, and EQ settings. It's organized by insert and slot indices:

```python
# Internal structure (for understanding)
# event.items_[insert_idx].own[param_id] = value for insert params
# event.items_[insert_idx].slots[slot_idx][param_id] = value for slot params
```

This event is parsed during project loading and distributed to `Insert` and `Slot` instances via the `params` keyword argument.

**Sources:** [pyflp/mixer.py:125-150](), [pyflp/mixer.py:320-321](), [pyflp/mixer.py:607-622]()

### Insert Flags

The `InsertFlagsEvent` contains bitflags stored in an `_InsertFlags` enum:

| Flag | Property | Description |
|------|----------|-------------|
| `Enabled` | `enabled` | Insert is active |
| `EnableEffects` | `bypassed` (inverted) | Effects are bypassed |
| `Locked` | `locked` | Insert is locked |
| `Solo` | `is_solo` | Insert is solo'd |
| `PolarityReversed` | `polarity_reversed` | Phase inverted |
| `SwapLeftRight` | `channels_swapped` | Channels swapped |
| `DockMiddle` | `dock` | Docked in middle |
| `DockRight` | `dock` | Docked on right |
| `SeparatorShown` | `separator_shown` | Separator visible |

**Sources:** [pyflp/mixer.py:66-84](), [pyflp/mixer.py:105-111]()

---

# Page: Arrangements & Tracks

# Arrangements & Tracks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yaml](.readthedocs.yaml)
- [docs/reference/arrangement/arrangement.rst](docs/reference/arrangement/arrangement.rst)
- [docs/reference/arrangement/index.rst](docs/reference/arrangement/index.rst)
- [docs/reference/arrangement/playlist.rst](docs/reference/arrangement/playlist.rst)
- [docs/reference/arrangement/track.rst](docs/reference/arrangement/track.rst)
- [pyflp/timemarker.py](pyflp/timemarker.py)
- [tests/assets/FL 20.8.4.flp](tests/assets/FL 20.8.4.flp)
- [tests/test_arrangement.py](tests/test_arrangement.py)
- [tests/test_channel.py](tests/test_channel.py)
- [tests/test_events.py](tests/test_events.py)
- [tests/test_mixer.py](tests/test_mixer.py)
- [tests/test_pattern.py](tests/test_pattern.py)
- [tests/test_project.py](tests/test_project.py)

</details>



This page explains how to work with FL Studio's playlist/arrangement system using PyFLP. The arrangement view is where you place patterns and audio clips on a timeline to build your song's structure. This page covers accessing arrangements, manipulating tracks, working with playlist items (patterns and audio clips), and managing timemarkers.

For information about patterns themselves (notes and controllers), see [Patterns & Notes](#4.3). For project-level properties, see [Working with Projects](#4.1).

---

## System Overview

The arrangement system provides access to FL Studio's playlist, which organizes your project's structure. FL Studio supports multiple arrangements (introduced in FL Studio 20), allowing you to create different versions of your song within a single project.

```mermaid
graph TB
    subgraph "Model Layer"
        PROJECT["Project"]
        ARRANGEMENTS["Arrangements<br/>Collection"]
        ARRANGEMENT["Arrangement<br/>Individual arrangement"]
        TRACK["Track<br/>Horizontal row"]
        PLITEM_BASE["PLItemBase<br/>Base class"]
        CHANNEL_ITEM["ChannelPLItem<br/>Audio clip"]
        PATTERN_ITEM["PatternPLItem<br/>Pattern clip"]
        TIMEMARKER["TimeMarker<br/>Position marker"]
    end
    
    subgraph "Referenced Models"
        CHANNEL["Channel"]
        PATTERN["Pattern"]
    end
    
    PROJECT -->|arrangements| ARRANGEMENTS
    ARRANGEMENTS -->|by index| ARRANGEMENT
    ARRANGEMENT -->|tracks| TRACK
    ARRANGEMENT -->|timemarkers| TIMEMARKER
    TRACK -->|items| PLITEM_BASE
    PLITEM_BASE -.->|specialized| CHANNEL_ITEM
    PLITEM_BASE -.->|specialized| PATTERN_ITEM
    CHANNEL_ITEM -->|channel ref| CHANNEL
    PATTERN_ITEM -->|pattern ref| PATTERN
```

**Sources:** [tests/test_arrangement.py:1-183](), [docs/reference/arrangement/index.rst:1-20]()

---

## Arrangements Collection

The `Arrangements` collection provides access to all arrangements in the project and global playlist settings.

```mermaid
graph LR
    PROJECT["project: Project"]
    ARRANGEMENTS["arrangements: Arrangements"]
    ARR0["arrangements[0]"]
    ARR1["arrangements[1]"]
    CURRENT["current"]
    
    PROJECT -->|.arrangements| ARRANGEMENTS
    ARRANGEMENTS -->|index access| ARR0
    ARRANGEMENTS -->|index access| ARR1
    ARRANGEMENTS -->|.current| CURRENT
```

### Accessing Arrangements

```python
import pyflp

project = pyflp.parse("song.flp")
arrangements = project.arrangements

# Access by index
first_arrangement = arrangements[0]
second_arrangement = arrangements[1]

# Get currently selected arrangement
current = arrangements.current

# Iterate over all arrangements
for arrangement in arrangements:
    print(arrangement.name)

# Count arrangements
num_arrangements = len(arrangements)
```

### Global Playlist Properties

The `Arrangements` collection exposes properties that apply to all arrangements:

| Property | Type | Description |
|----------|------|-------------|
| `loop_pos` | `tuple[int, int]` | Loop start and end positions in PPQ ticks |
| `max_tracks` | `int` | Maximum number of tracks (typically 500) |
| `time_signature` | `TimeSignature` | Default time signature (numerator/denominator) |

```python
# Get loop position (start, end) in PPQ ticks
start, end = arrangements.loop_pos
print(f"Loop: {start} to {end}")

# Get time signature
time_sig = arrangements.time_signature
print(f"Time signature: {time_sig.num}/{time_sig.beat}")  # e.g., "4/4"

# Check maximum tracks
max_tracks = arrangements.max_tracks  # Usually 500
```

**Sources:** [tests/test_arrangement.py:20-27](), [pyflp/arrangement.py]()

---

## Individual Arrangements

Each `Arrangement` represents a complete playlist view with its own tracks and timemarkers.

### Arrangement Properties

| Property | Type | Description |
|----------|------|-------------|
| `name` | `str` | Arrangement name (e.g., "Main", "Alternative") |
| `tracks` | `Iterator[Track]` | All tracks in this arrangement |
| `timemarkers` | `Iterator[TimeMarker]` | Position and time signature markers |

```python
arrangement = arrangements[0]

# Get arrangement name
print(arrangement.name)  # "Main"

# Access tracks
for track in arrangement.tracks:
    if track.name:
        print(f"Track: {track.name}")

# Access timemarkers
for marker in arrangement.timemarkers:
    print(f"Marker: {marker.name} at {marker.position}")

# Count tracks (all 500 tracks exist even if empty)
num_tracks = len(tuple(arrangement.tracks))  # Always 500
```

**Sources:** [tests/test_arrangement.py:171-182](), [docs/reference/arrangement/arrangement.rst:1-15]()

---

## Working with Tracks

Tracks are the horizontal rows in the playlist. Each track can contain multiple playlist items (audio clips or patterns).

```mermaid
graph TB
    TRACK["Track"]
    
    subgraph "Track Properties"
        NAME["name: str"]
        COLOR["color: RGBA"]
        ENABLED["enabled: bool"]
        HEIGHT["height: str"]
        ICON["icon: int"]
        LOCKED["locked: bool"]
        GROUPED["grouped: bool"]
    end
    
    subgraph "Performance Properties"
        MOTION["motion: TrackMotion"]
        PRESS["press: TrackPress"]
        SYNC["position_sync: TrackSync"]
        TOLERANT["tolerant: bool"]
        QUEUED["queued: bool"]
        CONTENT_LOCKED["content_locked: bool"]
    end
    
    subgraph "Track Items"
        ITEMS["Iterator of PLItems"]
    end
    
    TRACK --> NAME
    TRACK --> COLOR
    TRACK --> ENABLED
    TRACK --> HEIGHT
    TRACK --> ICON
    TRACK --> LOCKED
    TRACK --> GROUPED
    TRACK --> MOTION
    TRACK --> PRESS
    TRACK --> SYNC
    TRACK --> TOLERANT
    TRACK --> QUEUED
    TRACK --> CONTENT_LOCKED
    TRACK --> ITEMS
```

### Visual Properties

```python
track = arrangement.tracks[0]

# Track identification
track.name = "Drums"
track.icon = 70  # Icon number
track.color = RGBA(1.0, 0.0, 0.0, 0.0)  # Red

# Track height (as percentage string)
track.height = "200%"  # Double height
# Valid values: "0%" to "1000%"

# Track state
track.enabled = True  # Track is active
track.locked = True   # Prevent editing
track.grouped = True  # Group with next track
```

### Performance Properties

Tracks have properties that control their playback behavior in performance mode:

```python
from pyflp.arrangement import TrackMotion, TrackPress, TrackSync

# Motion: How track plays in performance mode
track.motion = TrackMotion.Stay      # Stay on current pattern
track.motion = TrackMotion.Random    # Random selection

# Press: Trigger behavior
track.press = TrackPress.Retrigger   # Restart on trigger
track.press = TrackPress.Latch       # Toggle on/off

# Position Sync: Pattern synchronization
track.position_sync = TrackSync.Off  # No sync
track.position_sync = TrackSync.Auto # Auto sync

# Other performance options
track.tolerant = True      # Timing tolerance
track.queued = True        # Queue for next bar
track.content_locked = True # Lock clips to size
```

**Performance Mode Enums:**

| Enum | Values | Purpose |
|------|--------|---------|
| `TrackMotion` | `Stay`, `Random` | Pattern selection behavior |
| `TrackPress` | `Retrigger`, `Latch` | Trigger mode |
| `TrackSync` | `Off`, `Auto` | Position synchronization |

**Sources:** [tests/test_arrangement.py:42-169](), [docs/reference/arrangement/track.rst:1-51]()

---

## Working with Playlist Items

Tracks contain playlist items, which are either audio clips (`ChannelPLItem`) or pattern clips (`PatternPLItem`).

```mermaid
graph TB
    TRACK["Track"]
    PLITEM_BASE["PLItemBase<br/>Base class"]
    
    subgraph "Audio Clips"
        CHANNEL_ITEM["ChannelPLItem"]
        CHANNEL_REF["channel: Channel<br/>Reference to audio"]
    end
    
    subgraph "Pattern Clips"
        PATTERN_ITEM["PatternPLItem"]
        PATTERN_REF["pattern: Pattern<br/>Reference to pattern"]
    end
    
    subgraph "Common Properties"
        POSITION["position: int<br/>Start position (PPQ)"]
        LENGTH["length: int<br/>Duration (PPQ)"]
        GROUP["group: int<br/>Group number"]
        START_OFFSET["start_offset: int"]
        END_OFFSET["end_offset: int"]
    end
    
    TRACK -->|items| PLITEM_BASE
    PLITEM_BASE -.->|type| CHANNEL_ITEM
    PLITEM_BASE -.->|type| PATTERN_ITEM
    CHANNEL_ITEM --> CHANNEL_REF
    PATTERN_ITEM --> PATTERN_REF
    PLITEM_BASE --> POSITION
    PLITEM_BASE --> LENGTH
    PLITEM_BASE --> GROUP
    PLITEM_BASE --> START_OFFSET
    PLITEM_BASE --> END_OFFSET
```

### Accessing Playlist Items

```python
from pyflp.arrangement import ChannelPLItem, PatternPLItem

track = arrangement.tracks[0]

# Iterate over all items in track
for item in track:
    # Get item position in PPQ ticks
    print(f"Position: {item.position}")
    
    # Get item length
    print(f"Length: {item.length}")
    
    # Get group number
    print(f"Group: {item.group}")
    
    # Check item type
    if isinstance(item, ChannelPLItem):
        # Audio clip - get referenced channel
        channel = item.channel
        print(f"Audio clip: {channel.name}")
    elif isinstance(item, PatternPLItem):
        # Pattern clip - get referenced pattern
        pattern = item.pattern
        print(f"Pattern clip: {pattern.name}")

# Count items in track
num_items = len(track)

# Filter items by type
audio_clips = [item for item in track if isinstance(item, ChannelPLItem)]
pattern_clips = [item for item in track if isinstance(item, PatternPLItem)]
```

### Playlist Item Properties

All playlist items (both `ChannelPLItem` and `PatternPLItem`) share these base properties:

| Property | Type | Description |
|----------|------|-------------|
| `position` | `int` | Start position in PPQ ticks |
| `length` | `int` | Duration in PPQ ticks |
| `group` | `int` | Group number for selection |
| `start_offset` | `int` | Trim from start |
| `end_offset` | `int` | Trim from end |

### Specialized Properties

**ChannelPLItem** (Audio clips):
- `channel`: Reference to the `Channel` object (sampler/audio)

**PatternPLItem** (Pattern clips):
- `pattern`: Reference to the `Pattern` object (notes/automation)

```python
# Working with audio clips
audio_track = arrangement.tracks[7]  # Track named "Audio track"
for item in audio_track:
    if isinstance(item, ChannelPLItem):
        channel = item.channel
        print(f"Channel: {channel.name}")
        print(f"Sample: {channel.sample_path}")
        
# Working with pattern clips
midi_track = arrangement.tracks[9]  # Track named "MIDI"
for item in midi_track:
    if isinstance(item, PatternPLItem):
        pattern = item.pattern
        print(f"Pattern: {pattern.name}")
        print(f"Notes: {len(tuple(pattern.notes))}")
```

**Sources:** [tests/test_arrangement.py:83-100](), [docs/reference/arrangement/playlist.rst:1-16]()

---

## Working with TimeMarkers

TimeMarkers are position markers and time signature changes in the arrangement timeline.

```mermaid
graph TB
    ARRANGEMENT["Arrangement"]
    TIMEMARKER["TimeMarker"]
    
    subgraph "TimeMarker Types"
        MARKER["TimeMarkerType.Marker<br/>Position marker"]
        SIGNATURE["TimeMarkerType.Signature<br/>Time signature change"]
    end
    
    subgraph "Common Properties"
        NAME["name: str"]
        POSITION["position: int"]
        TYPE["type: TimeMarkerType"]
    end
    
    subgraph "Signature Properties"
        NUMERATOR["numerator: int"]
        DENOMINATOR["denominator: int"]
    end
    
    ARRANGEMENT -->|timemarkers| TIMEMARKER
    TIMEMARKER -.->|type| MARKER
    TIMEMARKER -.->|type| SIGNATURE
    TIMEMARKER --> NAME
    TIMEMARKER --> POSITION
    TIMEMARKER --> TYPE
    TIMEMARKER --> NUMERATOR
    TIMEMARKER --> DENOMINATOR
```

### TimeMarker Types

FL Studio has two types of timemarkers:

1. **Marker** (`TimeMarkerType.Marker`): Simple position markers with optional names
2. **Signature** (`TimeMarkerType.Signature`): Time signature changes

```python
from pyflp.timemarker import TimeMarker, TimeMarkerType

arrangement = arrangements[1]  # Arrangement with timemarkers

for marker in arrangement.timemarkers:
    print(f"Position: {marker.position}")
    print(f"Name: {marker.name}")
    print(f"Type: {marker.type}")
    
    if marker.type == TimeMarkerType.Signature:
        # Time signature marker
        time_sig = f"{marker.numerator}/{marker.denominator}"
        print(f"Time signature: {time_sig}")
```

### TimeMarker Properties

| Property | Type | Description |
|----------|------|-------------|
| `position` | `int` | Position in PPQ ticks |
| `name` | `str` | Optional marker name |
| `type` | `TimeMarkerType` | Marker or Signature |
| `numerator` | `int` | Time signature numerator (for Signature type) |
| `denominator` | `int` | Time signature denominator (for Signature type) |

### String Representation

`TimeMarker` has a useful string representation:

```python
for marker in arrangement.timemarkers:
    print(str(marker))
    # Output examples:
    # "Marker 'Verse' @ 3840"
    # "Unnamed marker @ 7680"
    # "Signature 'Bridge' (3/4) @ 15360"
    # "Unnamed 4/4 signature @ 0"
```

**Sources:** [pyflp/timemarker.py:1-83](), [tests/test_pattern.py:33-34]()

---

## Code Structure

The arrangement system is organized into several modules:

### Key Classes and Enums

| Class/Enum | Module | Purpose |
|------------|--------|---------|
| `Arrangements` | `pyflp.arrangement` | Collection of all arrangements |
| `Arrangement` | `pyflp.arrangement` | Individual arrangement/playlist |
| `Track` | `pyflp.arrangement` | Playlist track (horizontal row) |
| `PLItemBase` | `pyflp.arrangement` | Base class for playlist items |
| `ChannelPLItem` | `pyflp.arrangement` | Audio clip reference |
| `PatternPLItem` | `pyflp.arrangement` | Pattern clip reference |
| `TimeMarker` | `pyflp.timemarker` | Position marker or time signature |
| `TimeMarkerType` | `pyflp.timemarker` | Marker vs Signature enum |
| `TrackMotion` | `pyflp.arrangement` | Performance mode motion behavior |
| `TrackPress` | `pyflp.arrangement` | Performance mode trigger behavior |
| `TrackSync` | `pyflp.arrangement` | Position synchronization mode |
| `TimeSignature` | `pyflp.arrangement` | Time signature (numerator/denominator) |

### Event ID Enums

| Enum | Module | Purpose |
|------|--------|---------|
| `ArrangementsID` | `pyflp.arrangement` | Events for Arrangements collection |
| `ArrangementID` | `pyflp.arrangement` | Events for individual Arrangement |
| `TrackID` | `pyflp.arrangement` | Events for Track properties |
| `TimeMarkerID` | `pyflp.timemarker` | Events for TimeMarker data |

**Sources:** [docs/reference/arrangement/index.rst:1-20](), [docs/reference/arrangement/track.rst:1-51](), [pyflp/timemarker.py:14-32]()

---

## Complete Example

Here's a comprehensive example that demonstrates working with arrangements, tracks, and playlist items:

```python
import pyflp
from pyflp.arrangement import ChannelPLItem, PatternPLItem, TrackMotion, TrackPress
from pyflp.timemarker import TimeMarkerType

# Load project
project = pyflp.parse("song.flp")
arrangements = project.arrangements

# Print arrangement overview
print(f"Arrangements: {len(arrangements)}")
print(f"Loop: {arrangements.loop_pos}")
print(f"Time signature: {arrangements.time_signature.num}/{arrangements.time_signature.beat}")
print(f"Current: {arrangements.current.name}")

# Iterate arrangements
for i, arrangement in enumerate(arrangements):
    print(f"\n=== Arrangement {i}: {arrangement.name} ===")
    
    # Show timemarkers
    markers = tuple(arrangement.timemarkers)
    print(f"TimeMarkers: {len(markers)}")
    for marker in markers:
        if marker.type == TimeMarkerType.Signature:
            print(f"  {marker.numerator}/{marker.denominator} at {marker.position}")
        else:
            print(f"  {marker.name or 'Unnamed'} at {marker.position}")
    
    # Analyze tracks
    non_empty_tracks = []
    for track in arrangement.tracks:
        if len(track) > 0:  # Track has items
            non_empty_tracks.append(track)
    
    print(f"Non-empty tracks: {len(non_empty_tracks)}")
    
    # Show track details
    for track in non_empty_tracks:
        if track.name:
            print(f"\n  Track: {track.name}")
            print(f"    Enabled: {track.enabled}")
            print(f"    Height: {track.height}")
            print(f"    Motion: {track.motion}")
            print(f"    Items: {len(track)}")
            
            # Show items
            for item in track:
                pos_bars = item.position / 384  # Convert PPQ to bars (96 PPQ * 4 beats)
                
                if isinstance(item, ChannelPLItem):
                    channel_name = item.channel.name or "(unnamed)"
                    print(f"      Audio: {channel_name} @ bar {pos_bars:.1f}")
                elif isinstance(item, PatternPLItem):
                    pattern_name = item.pattern.name or "(unnamed)"
                    print(f"      Pattern: {pattern_name} @ bar {pos_bars:.1f}")
```

**Sources:** [tests/test_arrangement.py:1-183]()

---

# Page: Plugins (VST & Native)

# Plugins (VST & Native)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/architecture/reference.rst](docs/architecture/reference.rst)
- [docs/handbook.rst](docs/handbook.rst)
- [docs/index.rst](docs/index.rst)
- [docs/reference/controllers.rst](docs/reference/controllers.rst)
- [docs/reference/exceptions.rst](docs/reference/exceptions.rst)
- [docs/reference/project.rst](docs/reference/project.rst)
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
- [tests/assets/plugins/fruity-blood-overdrive.fst](tests/assets/plugins/fruity-blood-overdrive.fst)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_plugin.py](tests/test_plugin.py)

</details>



This page documents how PyFLP represents and handles plugins, including both VST/AU plugins and FL Studio's native plugins. Plugins can be loaded into [channels](#4.2) (as instruments) or [mixer insert slots](#4.4) (as effects).

For information about accessing specific plugin parameters, see the API reference for individual plugin model classes. For general information about the event system underlying plugin storage, see [Event System & EventTree](#3.1).

---

## Plugin Architecture Overview

PyFLP uses a **dynamic type resolution system** to handle the diverse range of plugins FL Studio supports. All plugin data is stored in events under the `PluginID` enumeration.

### Core Plugin Events

```mermaid
graph TD
    subgraph "Event Layer"
        InternalName["PluginID.InternalName<br/>(TEXT + 9)"]
        Data["PluginID.Data<br/>(DATA + 5)"]
        Wrapper["PluginID.Wrapper<br/>(DATA + 4)"]
        Name["PluginID.Name<br/>(TEXT + 11)"]
        Color["PluginID.Color<br/>(DWORD)"]
    end
    
    subgraph "Type Resolution"
        InternalName -->|"'Fruity Wrapper'"| VSTEvent["VSTPluginEvent"]
        InternalName -->|"'BooBass'"| BooBassEvent["BooBassEvent"]
        InternalName -->|"'Plucked'"| PluckedEvent["PluckedEvent"]
        InternalName -->|other natives| OtherEvents["Other NativePluginEvents"]
    end
    
    subgraph "Model Layer"
        VSTEvent --> VSTPlugin["VSTPlugin"]
        BooBassEvent --> BooBass["BooBass"]
        PluckedEvent --> Plucked["Plucked"]
        OtherEvents --> OtherNative["Other Native Models"]
        
        Wrapper --> AllPlugins["All Plugin Models"]
    end
    
    subgraph "Integration"
        AllPlugins --> ChannelPlugin["Channel.plugin"]
        AllPlugins --> SlotPlugin["Slot.plugin"]
    end
```

**Sources:** [pyflp/plugin.py:328-340](), [pyflp/channel.py:45](), [pyflp/mixer.py:350-362]()

---

## Plugin Discovery and Type Resolution

The `PluginProp` descriptor implements **runtime type resolution** by examining the parsed `PluginID.Data` event to determine which plugin model class to instantiate.

### PluginProp Resolution Flow

```mermaid
graph TB
    Access["Access channel.plugin or slot.plugin"]
    GetEvent["PluginProp.__get__()"]
    CheckData["Check PluginID.Data event"]
    
    Access --> GetEvent
    GetEvent --> CheckData
    
    CheckData -->|"No event"| ReturnNone["Return None"]
    CheckData -->|"Event exists"| CheckType["Check event type via isinstance()"]
    
    CheckType -->|"UnknownDataEvent"| GenericPlugin["Return _PluginBase"]
    CheckType -->|"VSTPluginEvent"| ReturnVST["Return VSTPlugin"]
    CheckType -->|"BooBassEvent"| ReturnBooBass["Return BooBass"]
    CheckType -->|"PluckedEvent"| ReturnPlucked["Return Plucked"]
    CheckType -->|other typed events| ReturnOther["Return appropriate native model"]
```

**Sources:** [pyflp/plugin.py:415-448]()

### Event Parsing During Collection

Plugin events are parsed into their specific types **during the initial event collection phase** by `pyflp.parse()`. The parser uses `PluginID.InternalName` to select the correct event class:

| Internal Name | Event Type | Model Class |
|--------------|------------|-------------|
| `"Fruity Wrapper"` | `VSTPluginEvent` | `VSTPlugin` |
| `"BooBass"` | `BooBassEvent` | `BooBass` |
| `"Plucked"` | `PluckedEvent` | `Plucked` |
| `"Fruity Kick"` | `FruitKickEvent` | `FruitKick` |
| `"Soundgoodizer"` | `SoundgoodizerEvent` | `Soundgoodizer` |
| (unknown) | `UnknownDataEvent` | `_PluginBase` |

**Sources:** [pyflp/plugin.py:76-189](), [pyflp/plugin.py:342-346]()

---

## VST/AU Plugins

VST and Audio Unit plugins are identified by `PluginID.InternalName` value of `"Fruity Wrapper"`. FL Studio wraps third-party plugins in its own interface layer.

### VSTPluginEvent Structure

```mermaid
graph LR
    subgraph "VSTPluginEvent"
        Type["type: int<br/>(8 or 10)"]
        Events["events: List"]
    end
    
    subgraph "Sub-Events"
        MIDI["MIDI<br/>input/output/pb_range"]
        Flags["Flags<br/>VST behavior flags"]
        IO["IO/Inputs/Outputs"]
        PluginInfo["PluginInfo"]
        FourCC["FourCC<br/>VST2 identifier"]
        GUID["GUID<br/>VST3 identifier"]
        State["State<br/>serialized plugin state"]
        Name["Name"]
        Path["PluginPath"]
        Vendor["Vendor"]
    end
    
    Events --> MIDI
    Events --> Flags
    Events --> IO
    Events --> PluginInfo
    Events --> FourCC
    Events --> GUID
    Events --> State
    Events --> Name
    Events --> Path
    Events --> Vendor
```

**Sources:** [pyflp/plugin.py:270-314]()

### VSTPlugin Model Properties

The `VSTPlugin` class exposes VST-specific properties through specialized descriptors:

#### MIDI Configuration
- `midi_input` - MIDI input port/channel (`_VSTPluginProp`)
- `midi_output` - MIDI output port/channel  
- `pb_range` - Pitch bend range in semitones

#### Processing Flags
- `allow_threaded` - Multi-threaded processing enabled
- `send_loop_pos` - Send loop position to plugin
- `fixed_buffers` - Use fixed-size audio buffers
- `process_inactive` - Process when transport stopped

#### Integration Flags
- `smart_disable` - Auto-disable when no input
- `external_window` - Plugin uses external window
- `keep_focus` - Maintain editor focus
- `scale_editor` - Scale editor for HiDPI

**Sources:** [pyflp/plugin.py:455-583]()

### VST-Specific Properties Example

| Property | Type | Description |
|----------|------|-------------|
| `name` | `str` | Plugin name as reported by VST |
| `vendor` | `str` | Plugin manufacturer/vendor |
| `plugin_path` | `str` | Absolute path to VST DLL/dylib |
| `fourcc` | `str` | VST2 unique identifier |
| `state` | `bytes` | Serialized plugin state |

**Sources:** [pyflp/plugin.py:522-583]()

---

## Native FL Studio Plugins

Native plugins are FL Studio's built-in instruments and effects. Each has a specific event type and model class with parameters as properties.

### Implemented Native Plugins

```mermaid
graph TD
    subgraph "Generators/Instruments"
        BooBass["BooBass<br/>bass, mid, high"]
        FruitKick["FruitKick<br/>frequencies, decay, click"]
        Plucked["Plucked<br/>decay, color, gate"]
    end
    
    subgraph "Effects"
        Balance["FruityBalance<br/>pan, volume"]
        BloodOD["FruityBloodOverdrive<br/>pre_amp, color, post_gain"]
        Center["FruityCenter<br/>enabled"]
        FastDist["FruityFastDist<br/>pre, threshold, mix"]
        Send["FruitySend<br/>send_to, dry, volume"]
        SoftClip["FruitySoftClipper<br/>threshold, post"]
        StereoEnh["FruityStereoEnhancer<br/>stereo_separation, phase"]
        Soundgoodizer["Soundgoodizer<br/>mode, amount"]
        Notebook["FruityNotebook2<br/>pages, editable"]
    end
```

**Sources:** [pyflp/plugin.py:42-57]()

### Native Plugin Event Structures

Each native plugin has a dedicated `StructEventBase` subclass that defines its binary format:

#### BooBass
```
bass: Int32ul
mid: Int32ul  
high: Int32ul
```

#### FruitKick
```
max_freq: Int32sl
min_freq: Int32sl
freq_decay: Int32ul
amp_decay: Int32ul
click: Int32ul
distortion: Int32ul
```

#### Plucked
```
decay: Int32ul
color: Int32ul
normalize: FourByteBool
gate: FourByteBool
widen: FourByteBool
```

**Sources:** [pyflp/plugin.py:76-189]()

### Native Plugin Properties

Native plugins expose their parameters as properties using `_NativePluginProp`:

```mermaid
graph LR
    Property["Property Access<br/>e.g., plucked.decay"]
    Descriptor["_NativePluginProp"]
    Event["PluginID.Data event"]
    Struct["StructEventBase['decay']"]
    
    Property --> Descriptor
    Descriptor --> Event
    Event --> Struct
    Struct -->|get/set| Value["Integer Value"]
```

**Sources:** [pyflp/plugin.py:450-453]()

---

## Wrapper Properties

All plugins (VST and native) share common **wrapper properties** derived from the `PluginID.Wrapper` event. These control FL Studio's plugin host interface.

### WrapperEvent Structure

The `WrapperEvent` stores FL Studio's plugin wrapper state:

```mermaid
graph TD
    WrapperEvent["WrapperEvent"]
    
    WrapperEvent --> Flags["flags: _WrapperFlags<br/>16 boolean flags"]
    WrapperEvent --> Page["page: WrapperPage<br/>Editor/Settings/Sample/etc"]
    WrapperEvent --> Width["width: Int32ul<br/>Editor width in pixels"]
    WrapperEvent --> Height["height: Int32ul<br/>Editor height in pixels"]
```

**Sources:** [pyflp/plugin.py:212-223]()

### Wrapper Flags

The `_WrapperFlags` enum defines plugin wrapper behavior:

| Flag | Property | Description |
|------|----------|-------------|
| `Visible` | `visible` | Editor window is open |
| `Detached` | `detached` | Editor can move between monitors |
| `Generator` | `generator` | Plugin is a generator (not effect) |
| `SmartDisable` | `smart_disable` | Auto-disable optimization enabled |
| `ThreadedProcessing` | `multithreaded` | Multi-threaded processing |
| `DemoMode` | `demo_mode` | Saved with demo/trial version |
| `HideSettings` | `compact` | Hide detailed settings toolbar |
| `Minimized` | `minimized` | Editor is minimized |

**Sources:** [pyflp/plugin.py:60-74](), [pyflp/plugin.py:351-409]()

### Wrapper Pages

The `WrapperPage` enum represents the active tab in FL Studio's plugin interface:

| Value | Name | Description |
|-------|------|-------------|
| `0` | `Editor` | Plugin editor interface |
| `1` | `Settings` | VST wrapper settings |
| `3` | `Sample` | Sample settings (for samplers) |
| `4` | `Envelope` | Envelope/instrument settings |
| `5` | `Miscellaneous` | Miscellaneous functions |

**Sources:** [pyflp/plugin.py:195-210]()

---

## Integration Points

Plugins are accessed through two primary integration points in PyFLP's model hierarchy.

### Channel Integration

Channels can contain plugins as instruments:

```mermaid
graph TD
    Channel["Channel"]
    
    Channel -->|type=Instrument| Instrument["Instrument"]
    Channel -->|type=Sampler| Sampler["Sampler"]
    
    Instrument --> Plugin1["plugin: PluginProp<br/>VSTPlugin | BooBass | FruitKick | Plucked"]
    Sampler --> Plugin2["plugin: PluginProp<br/>(same as Instrument)"]
```

The `plugin` property on `Instrument` and `Sampler` is defined using `PluginProp` with supported types:

**Sources:** [pyflp/channel.py:1172-1181](), [pyflp/channel.py:1227-1237]()

### Mixer Slot Integration

Mixer insert slots contain plugins as effects:

```mermaid
graph TD
    Mixer["Mixer"]
    Insert["Insert"]
    Slot["Slot"]
    
    Mixer --> Insert
    Insert -->|10 slots| Slot
    
    Slot --> PluginProp["plugin: PluginProp"]
    PluginProp --> Types["VSTPlugin |<br/>FruityBalance |<br/>FruityBloodOverdrive |<br/>FruityCenter |<br/>FruityFastDist |<br/>FruityNotebook2 |<br/>FruitySend |<br/>FruitySoftClipper |<br/>FruityStereoEnhancer |<br/>Soundgoodizer"]
```

**Sources:** [pyflp/mixer.py:350-362]()

---

## Working with Plugins

### Accessing Plugin Information

```python
import pyflp

project = pyflp.parse("my_project.flp")

# Access channel plugins
for channel in project.channels:
    if hasattr(channel, 'plugin') and channel.plugin:
        print(f"Channel: {channel.name}")
        print(f"  Plugin: {channel.plugin.internal_name}")
        
        if isinstance(channel.plugin, pyflp.plugin.VSTPlugin):
            print(f"  VST: {channel.plugin.name}")
            print(f"  Vendor: {channel.plugin.vendor}")
            print(f"  Path: {channel.plugin.plugin_path}")

# Access mixer slot plugins
for insert in project.mixer:
    for slot in insert:
        if slot.plugin:
            print(f"Insert {insert.iid} Slot {slot.index}: {slot.name}")
```

### Checking Plugin Types

```python
from pyflp.plugin import VSTPlugin, Plucked, BooBass, _PluginBase

plugin = channel.plugin

if plugin is None:
    print("No plugin loaded")
elif isinstance(plugin, VSTPlugin):
    print(f"VST: {plugin.name}")
elif isinstance(plugin, Plucked):
    print(f"Plucked plugin: decay={plugin.decay}")
elif isinstance(plugin, BooBass):
    print(f"BooBass: bass={plugin.bass}, mid={plugin.mid}")
elif isinstance(plugin, _PluginBase):
    print("Unimplemented native plugin")
```

### Modifying Wrapper Properties

```python
# Common properties across all plugins
plugin = channel.plugin

# Window state
plugin.visible = True
plugin.minimized = False
plugin.detached = True

# Editor dimensions
plugin.width = 800
plugin.height = 600

# Active page
from pyflp.plugin import WrapperPage
plugin.page = WrapperPage.Editor

# Processing options
plugin.multithreaded = True
plugin.smart_disable = True
```

### Native Plugin Parameters

```python
from pyflp.plugin import Plucked, FruitKick

# Access native plugin parameters
plucked = channel.plugin  # assuming it's a Plucked instance
plucked.decay = 176
plucked.color = 56
plucked.normalize = True
plucked.gate = True

# FruitKick parameters
kick = another_channel.plugin
kick.max_freq = -876
kick.min_freq = 75
kick.freq_decay = 163
kick.amp_decay = 208
```

**Sources:** [tests/test_plugin.py:28-52](), [tests/test_plugin.py:100-107]()

---

## Unimplemented Plugins

When PyFLP encounters a native plugin it doesn't recognize, it creates a generic `_PluginBase` instance with only wrapper properties available. The `PluginID.Data` event is stored as `UnknownDataEvent`.

To add support for a new native plugin:

1. Define a new `StructEventBase` subclass mapping the binary structure
2. Create a model class inheriting from `_PluginBase[YourEvent]`
3. Add `INTERNAL_NAME` class variable
4. Expose parameters using `_NativePluginProp`
5. Register in `PluginProp` type list

**Sources:** [pyflp/plugin.py:191-193](), [pyflp/plugin.py:412](), [pyflp/plugin.py:432-433]()

---

## Plugin Event Lifecycle

```mermaid
sequenceDiagram
    participant Parser as pyflp.parse()
    participant EventTree
    participant PluginProp
    participant Model as Plugin Model
    
    Parser->>EventTree: Parse PluginID.InternalName
    Parser->>EventTree: Parse PluginID.Data<br/>(creates typed event)
    Parser->>EventTree: Parse PluginID.Wrapper
    
    Note over Parser,EventTree: Events stored in EventTree
    
    PluginProp->>EventTree: Get PluginID.Data
    EventTree-->>PluginProp: VSTPluginEvent/NativeEvent/Unknown
    
    PluginProp->>PluginProp: isinstance() check
    PluginProp->>Model: Instantiate correct model class
    Model->>EventTree: Create subtree view
    
    Note over Model: Properties access event data
```

**Sources:** [pyflp/plugin.py:415-448]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/settings.json](.vscode/settings.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [MANIFEST.in](MANIFEST.in)
- [docs/contributing.rst](docs/contributing.rst)
- [tox.ini](tox.ini)

</details>



This guide provides an overview of PyFLP's development process, tooling, and contribution workflow for developers who want to contribute to the project. It covers the development environment setup, quality assurance tools, testing infrastructure, and the continuous integration pipeline that ensures code quality.

For detailed instructions on specific topics, refer to the child pages: [Environment Setup](#5.1), [Testing Strategy](#5.2), [Contributing Code](#5.3), [CI/CD Pipeline](#5.4), and [Documentation System](#5.5).

## Development Workflow Overview

PyFLP follows a standard fork-and-pull-request workflow with multiple quality gates to ensure code reliability and consistency across the codebase.

```mermaid
graph TB
    FORK["Fork Repository"]
    CLONE["Clone Locally"]
    BRANCH["Create Feature Branch"]
    DEVELOP["Develop & Test Locally"]
    COMMIT["Commit Changes"]
    PRECOMMIT["pre-commit Hooks<br/>black, ruff, pyupgrade"]
    FIX["Fix Issues"]
    PUSH["Push to Fork"]
    PR["Create Pull Request"]
    CI["CI Pipeline Runs<br/>test.yml"]
    MATRIX["Test Matrix<br/>3 OS × 6 Python versions"]
    REVIEW["Code Review"]
    MERGE["Merge to master"]
    DEPLOY["Auto-deploy on Tag<br/>publish.yml"]
    
    FORK --> CLONE
    CLONE --> BRANCH
    BRANCH --> DEVELOP
    DEVELOP --> COMMIT
    COMMIT --> PRECOMMIT
    PRECOMMIT -->|Fails| FIX
    FIX --> COMMIT
    PRECOMMIT -->|Passes| PUSH
    PUSH --> PR
    PR --> CI
    CI --> MATRIX
    MATRIX --> REVIEW
    REVIEW -->|Changes requested| DEVELOP
    REVIEW -->|Approved| MERGE
    MERGE --> DEPLOY
```

**Sources**: [docs/contributing.rst:1-183](), [.pre-commit-config.yaml:1-27](), [.github/workflows/test.yml:1-59](), [.github/workflows/publish.yml:1-39]()

## Repository Structure

Understanding the repository structure helps contributors navigate the codebase effectively:

| Directory/File | Purpose |
|----------------|---------|
| `pyflp/` | Main package source code (models, events, descriptors) |
| `tests/` | Test suite with pytest test cases |
| `tests/assets/` | Test assets including FL Studio presets and FLP files |
| `docs/` | Sphinx documentation source files (RST format) |
| `.github/workflows/` | GitHub Actions CI/CD workflow definitions |
| `.vscode/` | VS Code workspace settings and recommendations |
| `tox.ini` | Tox environment configuration for multi-version testing |
| `.pre-commit-config.yaml` | Pre-commit hook definitions |
| `pyproject.toml` | Project metadata and build configuration |
| `requirements.txt` | Runtime dependencies |
| `docs/requirements.txt` | Documentation build dependencies |

**Sources**: [.gitignore:1-149](), [MANIFEST.in:1-6]()

## Development Tools

PyFLP uses a comprehensive toolchain to maintain code quality:

```mermaid
graph LR
    subgraph "Code Quality"
        BLACK["black<br/>Code Formatter"]
        RUFF["ruff<br/>Fast Linter"]
        PYUPGRADE["pyupgrade<br/>Syntax Modernizer"]
        MYPY["mypy<br/>Type Checker"]
    end
    
    subgraph "Testing"
        PYTEST["pytest<br/>Test Framework"]
        COVERAGE["coverage<br/>Coverage Analysis"]
        TOX["tox<br/>Environment Manager"]
    end
    
    subgraph "Documentation"
        SPHINX["sphinx<br/>Doc Generator"]
        AUTODOC["autodoc<br/>API Reference"]
        M2R2["m2r2<br/>Markdown Support"]
    end
    
    subgraph "Version Control"
        GIT["git<br/>VCS"]
        PRECOMMIT["pre-commit<br/>Hook Manager"]
    end
    
    GIT --> PRECOMMIT
    PRECOMMIT --> BLACK
    PRECOMMIT --> RUFF
    PRECOMMIT --> PYUPGRADE
    
    TOX --> PYTEST
    TOX --> MYPY
    PYTEST --> COVERAGE
```

**Sources**: [.pre-commit-config.yaml:14-26](), [tox.ini:6-14](), [docs/contributing.rst:152-177]()

### Code Formatting and Linting

All code must pass through automated formatters and linters before being committed:

- **black**: Enforces consistent code formatting with zero configuration
- **ruff**: Fast Python linter that replaces multiple tools (flake8, isort, etc.)
- **pyupgrade**: Automatically upgrades syntax to Python 3.8+ features
- **mypy**: Static type checker for type hint validation

These tools run automatically via pre-commit hooks configured in [.pre-commit-config.yaml:1-27](). Contributors using VS Code benefit from integrated support via workspace settings in [.vscode/settings.json:1-17]().

**Sources**: [.pre-commit-config.yaml:1-27](), [.vscode/settings.json:1-17](), [docs/contributing.rst:17-19]()

### Testing Infrastructure

PyFLP's testing strategy relies on:

- **pytest**: Primary test framework for writing and executing tests
- **coverage**: Measures code coverage with branch analysis
- **tox**: Creates isolated environments for testing across multiple Python versions

The test suite uses FL Studio **preset files** (`.fst`) as test assets, allowing isolated testing of individual models. See [Testing Strategy](#5.2) for details on the preset-based testing approach.

**Sources**: [tox.ini:6-14](), [docs/contributing.rst:98-128]()

## Quality Gates

Contributors encounter multiple quality gates that ensure code meets project standards:

```mermaid
graph TB
    WRITE["Write Code"]
    LOCALTEST["Run Tests Locally<br/>pytest"]
    COMMIT["Attempt Commit"]
    PRECOMMIT_GATE["Pre-commit Gate"]
    
    subgraph "Pre-commit Checks"
        TRAILING["trailing-whitespace"]
        ENDFILE["end-of-file-fixer"]
        CHECKTOML["check-toml"]
        CHECKYAML["check-yaml"]
        LARGEFILES["check-added-large-files"]
        BLACK_RUN["black"]
        RUFF_RUN["ruff"]
        PYUPGRADE_RUN["pyupgrade --py38-plus"]
    end
    
    PUSH["Push to Remote"]
    CI_GATE["CI Gate"]
    
    subgraph "CI Checks"
        MATRIX_TEST["Test Matrix<br/>py38-py311, pypy38-39"]
        COVERAGE_REPORT["Coverage Analysis"]
        MYPY_CHECK["Type Checking"]
        DOCS_BUILD["Documentation Build"]
    end
    
    CODECOV["Upload to Codecov"]
    
    WRITE --> LOCALTEST
    LOCALTEST --> COMMIT
    COMMIT --> PRECOMMIT_GATE
    
    PRECOMMIT_GATE --> TRAILING
    PRECOMMIT_GATE --> ENDFILE
    PRECOMMIT_GATE --> CHECKTOML
    PRECOMMIT_GATE --> CHECKYAML
    PRECOMMIT_GATE --> LARGEFILES
    PRECOMMIT_GATE --> BLACK_RUN
    PRECOMMIT_GATE --> RUFF_RUN
    PRECOMMIT_GATE --> PYUPGRADE_RUN
    
    BLACK_RUN --> PUSH
    RUFF_RUN --> PUSH
    PYUPGRADE_RUN --> PUSH
    
    PUSH --> CI_GATE
    
    CI_GATE --> MATRIX_TEST
    CI_GATE --> MYPY_CHECK
    CI_GATE --> DOCS_BUILD
    
    MATRIX_TEST --> COVERAGE_REPORT
    COVERAGE_REPORT --> CODECOV
```

**Sources**: [.pre-commit-config.yaml:1-27](), [tox.ini:1-40](), [.github/workflows/test.yml:1-59]()

### Local Quality Gate: Pre-commit Hooks

The first quality gate runs on every commit via pre-commit hooks. These hooks automatically:

1. Fix trailing whitespace and ensure files end with newlines
2. Validate TOML and YAML syntax
3. Prevent commits of large files
4. Format code with `black`
5. Lint code with `ruff`
6. Upgrade syntax to Python 3.8+ with `pyupgrade --py38-plus`

Configuration: [.pre-commit-config.yaml:1-27]()

**Sources**: [.pre-commit-config.yaml:1-27](), [docs/contributing.rst:14-19]()

### CI Quality Gate: GitHub Actions

The second quality gate runs on every push and pull request via GitHub Actions workflow `test.yml`. The workflow:

1. Tests code across **3 operating systems**: macOS, Windows, Ubuntu
2. Tests code across **6 Python versions**: 3.8, 3.9, 3.10, 3.11, PyPy 3.8, PyPy 3.9
3. Runs type checking with `mypy`
4. Collects coverage data from all test runs
5. Uploads combined coverage to Codecov for analysis

Configuration: [.github/workflows/test.yml:1-59]()

The `tox.ini` configuration defines environment-specific behavior through the `[gh]` section mapping Python versions to tox environments.

**Sources**: [.github/workflows/test.yml:1-59](), [tox.ini:32-40]()

## Development Environment

Contributors can use any IDE, but PyFLP provides optimized configuration for **VS Code**. The workspace includes:

- **Recommended settings** for Python development ([.vscode/settings.json:1-17]())
- **Extension recommendations** for enhanced productivity ([.vscode/extensions.json:1-17]())
- **Task shortcuts** for common operations on Windows ([.vscode/tasks.json:1-19]())

Key VS Code features:

| Feature | Configuration |
|---------|---------------|
| Type checking | Pylance strict mode enabled |
| Formatting | black on save |
| Linting | ruff and mypy enabled |
| Testing | pytest with test discovery |
| Inlay hints | Function return types shown |
| Auto-import | Disabled (frequently wrong) |
| Import format | Relative imports preferred |

For detailed setup instructions, see [Environment Setup](#5.1).

**Sources**: [.vscode/settings.json:1-17](), [.vscode/extensions.json:1-17](), [.vscode/tasks.json:1-19](), [docs/contributing.rst:63-94]()

## Testing Approach

PyFLP employs a unique testing strategy using **FL Studio preset files** as isolated test assets. This approach allows testing individual models without requiring complete FLP project files.

### Preset-Based Test Assets

Test assets are organized in `tests/assets/`:

- **Channel presets**: Test sampler, instrument, automation, and layer channels
- **Insert presets**: Test mixer inserts and effect slots
- **Plugin presets**: Test VST and native plugin models (e.g., `plucked.fst`, `fruit-kick.fst`)
- **Common FLP files**: Test models that cannot be exported as presets (Pattern, Arrangement)

### Test Asset Limitations

The preset-based approach has a known limitation: **Insert models require version information from parent Mixer/Project**, which presets don't include. This dependency is acknowledged as a design issue that complicates testing.

Additionally, some models like **Pattern** and the entire **arrangement** module cannot be exported as presets, requiring full FLP files for testing.

For detailed testing guidelines and test structure, see [Testing Strategy](#5.2).

**Sources**: [docs/contributing.rst:98-128]()

## Pull Request Process

Contributors follow a standard GitHub flow:

1. **Fork** the repository to your GitHub account
2. **Clone** your fork locally
3. **Create a branch** for your feature/bugfix: `git checkout -b my_feature`
4. **Install dependencies**: `pip install -r requirements.txt -r docs/requirements.txt tox`
5. **Develop** your changes with local testing: `pytest`
6. **Commit** changes (pre-commit hooks run automatically)
7. **Push** to your fork: `git push origin my_feature`
8. **Create a pull request** on GitHub
9. **Wait for CI** to complete (test matrix runs)
10. **Address review feedback** if needed
11. **Merge** after approval

All pull requests must:
- Pass all pre-commit hooks
- Pass the full test matrix (18 combinations: 3 OS × 6 Python versions)
- Maintain or improve code coverage
- Include updated documentation if APIs changed

For detailed contribution guidelines and code style requirements, see [Contributing Code](#5.3).

**Sources**: [docs/contributing.rst:14-52]()

## Continuous Integration Pipeline

The CI pipeline executes on every push and pull request via two GitHub Actions workflows:

### Test Workflow (`test.yml`)

Runs comprehensive testing across environments:

```mermaid
graph TB
    TRIGGER["Push/PR to master"]
    CHECKOUT["Checkout Code"]
    SETUP["Setup Python Matrix<br/>3.8, 3.9, 3.10, 3.11<br/>pypy3.8, pypy3.9"]
    CACHE["Cache pip Dependencies"]
    INSTALL["Install tox + tox-gh"]
    TOX_RUN["Run tox"]
    
    subgraph "Tox Environments"
        PY38["py38 environment"]
        PY39["py39 environment"]
        PY310["py310 environment"]
        PY311["py311 environment<br/>+ precommit"]
        PYPY38["pypy38 environment"]
        PYPY39["pypy39 environment"]
        DOCS["docs environment<br/>py310 only"]
    end
    
    UPLOAD["Upload Coverage Artifacts"]
    COMBINE["Combine Coverage Data"]
    CODECOV["Upload to Codecov"]
    
    TRIGGER --> CHECKOUT
    CHECKOUT --> SETUP
    SETUP --> CACHE
    CACHE --> INSTALL
    INSTALL --> TOX_RUN
    
    TOX_RUN --> PY38
    TOX_RUN --> PY39
    TOX_RUN --> PY310
    TOX_RUN --> PY311
    TOX_RUN --> PYPY38
    TOX_RUN --> PYPY39
    TOX_RUN --> DOCS
    
    PY38 --> UPLOAD
    PY39 --> UPLOAD
    PY310 --> UPLOAD
    PY311 --> UPLOAD
    PYPY38 --> UPLOAD
    PYPY39 --> UPLOAD
    
    UPLOAD --> COMBINE
    COMBINE --> CODECOV
```

The workflow runs on **3 operating systems** (macOS, Windows, Ubuntu) for each Python version, resulting in **18 total test runs** per push.

**Sources**: [.github/workflows/test.yml:1-59](), [tox.ini:1-40]()

### Publish Workflow (`publish.yml`)

Triggers on version tags (e.g., `v1.0.0`) to automate releases:

1. Build source distribution and wheel with `python -m build`
2. Validate packages with `twine check dist/*`
3. Extract changelog for the version using `changelog-reader-action`
4. Create GitHub release with artifacts and changelog
5. Publish to PyPI using `gh-action-pypi-publish`

**Sources**: [.github/workflows/publish.yml:1-39]()

For detailed CI/CD configuration and troubleshooting, see [CI/CD Pipeline](#5.4).

## Documentation System

PyFLP uses **Sphinx** for documentation generation with a custom transformation pipeline. The system handles a unique challenge: Python docstrings are written in **GitHub-flavored Markdown** (for VS Code compatibility), but Sphinx uses **reStructuredText**.

The `docs/conf.py` implements a five-stage transformation pipeline:

1. Replace version text with shields.io badge HTML
2. Extract type information from descriptor classes
3. Convert GFM tables and images to RST via `m2r2`
4. Remove erroneous `__init__` signatures from models
5. Include underscore-prefixed obsolete event IDs in documentation

Documentation builds automatically on Read the Docs for every commit to the master branch.

For detailed documentation guidelines and Sphinx configuration, see [Documentation System](#5.5).

**Sources**: [docs/contributing.rst:130-177]()

## Dependency Management

PyFLP uses **Dependabot** for automated dependency updates:

- **Schedule**: Weekly updates on Mondays
- **Scope**: Python packages in `requirements.txt` and `docs/requirements.txt`
- **Process**: Dependabot creates PRs that trigger CI pipeline
- **Assignment**: PRs auto-assigned to maintainer
- **Exception**: `m2r2` is excluded from updates

Configuration: [.github/dependabot.yml:1-16]()

**Sources**: [.github/dependabot.yml:1-16]()

## Key Development Commands

Common commands for contributors:

```bash
# Clone and setup
git clone https://github.com/demberto/PyFLP
cd PyFLP
python -m venv venv
./venv/Scripts/activate  # Windows
source venv/bin/activate  # Unix
pip install -r requirements.txt -r docs/requirements.txt tox

# Run tests locally
pytest                    # All tests
pytest tests/test_channel.py  # Specific test file
coverage run -m pytest    # With coverage
coverage report           # Show coverage report

# Run tox environments
tox                       # All environments
tox -e py310              # Specific Python version
tox -e precommit          # Pre-commit checks only
tox -e docs               # Documentation build

# Manual code quality checks
black pyflp tests         # Format code
ruff pyflp tests          # Lint code
mypy pyflp                # Type checking

# Documentation
cd docs
make html                 # Build documentation
make linkcheck            # Check for broken links
```

**Sources**: [tox.ini:1-40](), [docs/contributing.rst:53-61]()

## Next Steps

For detailed information on specific topics, proceed to the relevant child page:

- **[Environment Setup](#5.1)**: Detailed instructions for setting up development environment, configuring VS Code, and installing dependencies
- **[Testing Strategy](#5.2)**: In-depth guide to test asset creation, test structure, and the `conftest.py` helper infrastructure
- **[Contributing Code](#5.3)**: Code style guidelines, branching strategy, commit message conventions, and PR best practices
- **[CI/CD Pipeline](#5.4)**: Detailed GitHub Actions workflow configurations, tox environment specifications, and release automation
- **[Documentation System](#5.5)**: Sphinx configuration details, custom transformations, Markdown-to-RST conversion, and documentation deployment

**Sources**: [docs/contributing.rst:1-183]()

---

# Page: Environment Setup

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/settings.json](.vscode/settings.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [docs/conf.py](docs/conf.py)
- [docs/contributing.rst](docs/contributing.rst)
- [docs/helping.rst](docs/helping.rst)
- [pyflp/__init__.py](pyflp/__init__.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



This page guides contributors through setting up a local development environment for PyFLP. It covers Python version requirements, dependency installation, VS Code integration, pre-commit hook configuration, and development tooling. 

For information about running tests after setup, see [Testing Strategy](#5.2). For details about the CI/CD pipeline that builds upon this local setup, see [CI/CD Pipeline](#5.4).

## Prerequisites

### Python Version Requirements

PyFLP supports Python 3.8 through 3.11, including PyPy implementations. The minimum version constraint is defined in [pyproject.toml:10]():

```toml
requires-python = ">=3.8"
```

Supported Python implementations are declared in [pyproject.toml:17-22]():
- **CPython**: 3.8, 3.9, 3.10, 3.11
- **PyPy**: Compatible with PyPy3

The codebase uses Python 3.8 as the baseline for type checking, as configured in [pyproject.toml:74]() for `mypy` and [pyproject.toml:90]() for `ruff`.

**Sources**: [pyproject.toml:10](), [pyproject.toml:17-22](), [pyproject.toml:74](), [pyproject.toml:90]()

### Required System Tools

- **Git**: For cloning the repository and version control
- **Python 3.8+**: With `pip` and `venv` module

**Sources**: [docs/contributing.rst:22-26]()

## Getting the Source Code

Clone the PyFLP repository from GitHub:

```console
git clone https://github.com/demberto/PyFLP
cd PyFLP
```

Create a feature branch for your work:

```console
git branch my_new_feature
git checkout my_new_feature
```

**Sources**: [docs/contributing.rst:22-34]()

## Virtual Environment Setup

PyFLP development uses Python's built-in `venv` module for environment isolation. Create and activate a virtual environment in the repository root:

### Creating the Environment

```console
python -m venv venv
```

This creates a `venv/` directory containing an isolated Python environment. This directory is excluded from version control via [.gitignore:115]().

### Activating the Environment

**Windows**:
```console
.\venv\Scripts\activate
```

**Unix/macOS**:
```console
source venv/bin/activate
```

**Sources**: [docs/contributing.rst:37-51](), [.gitignore:115]()

## Dependency Installation

PyFLP has three categories of dependencies with distinct purposes. The dependency structure diagram below shows their organization:

```mermaid
graph TB
    subgraph "Runtime Dependencies"
        CONSTRUCT["construct-typing>=0.5.6"]
        FENUM["f-enum>=0.2.0<br/>(Python ≤3.10 only)"]
        SORTED["sortedcontainers>=2.4.0"]
        TYPING["typing_extensions>=4.6.1"]
    end
    
    subgraph "Development Dependencies"
        COVERAGE["coverage>=7.2.6"]
        PRECOMMIT["pre-commit>=3.3.2"]
        PYTEST["pytest>=7.3.1"]
        TOX["tox>=4.5.1"]
    end
    
    subgraph "Documentation Dependencies"
        SPHINX["Sphinx"]
        M2R2["m2r2"]
        FURO["furo"]
        SPHINXEXT["sphinx extensions<br/>autodoc, napoleon, etc"]
    end
    
    PYFLP[PyFLP Package]
    
    CONSTRUCT --> PYFLP
    FENUM --> PYFLP
    SORTED --> PYFLP
    TYPING --> PYFLP
    
    COVERAGE -.->|test coverage| PYFLP
    PRECOMMIT -.->|code quality| PYFLP
    PYTEST -.->|testing| PYFLP
    TOX -.->|multi-env testing| PYFLP
    
    SPHINX -.->|build docs| PYFLP
    M2R2 -.->|markdown conversion| PYFLP
    FURO -.->|docs theme| PYFLP
    SPHINXEXT -.->|doc generation| PYFLP
```

### Runtime Dependencies

These are required for using PyFLP as a library. Install from [requirements.txt:1-5]():

```console
pip install -r requirements.txt
```

| Dependency | Version | Purpose |
|------------|---------|---------|
| `construct-typing` | >=0.5.6 | Binary parsing with type hints for FLP format |
| `f-enum` | >=0.2.0 | Fast enum implementation (Python ≤3.10 only; see [pyflp/__init__.py:65-68]()) |
| `sortedcontainers` | >=2.4.0 | Efficient `SortedList` for `EventTree` storage |
| `typing_extensions` | >=4.6.1 | Backports for type hints on Python 3.8-3.10 |

**Sources**: [requirements.txt:1-5](), [pyproject.toml:28-33]()

### Development Dependencies

These enable local testing, code formatting, and quality checks. Install from [pyproject.toml:37-42]():

```console
pip install -e ".[dev]"
```

| Dependency | Version | Purpose |
|------------|---------|---------|
| `coverage` | >=7.2.6 | Code coverage measurement and reporting |
| `pre-commit` | >=3.3.2 | Git hook framework for automated checks |
| `pytest` | >=7.3.1 | Testing framework |
| `tox` | >=4.5.1 | Multi-environment test orchestration |

**Sources**: [pyproject.toml:37-42]()

### Documentation Dependencies

These build the Sphinx documentation. Install from `docs/requirements.txt`:

```console
pip install -r docs/requirements.txt
```

Key dependencies include:
- `Sphinx>=5.0`: Core documentation generator
- `furo`: Modern light/dark theme (configured in [docs/conf.py:59]())
- `m2r2`: Markdown-to-RST conversion for docstrings
- `sphinx-toolbox`: Additional documentation utilities
- `sphinxcontrib-spelling`: Spell checking

**Sources**: [docs/conf.py:36-57](), [pyproject.toml:43]()

### Complete Installation

To set up a full development environment with all dependencies:

```console
python -m pip install --upgrade pip
pip install -r requirements.txt -r docs/requirements.txt tox
pip install -e ".[dev]"
```

**Sources**: [docs/contributing.rst:54-61]()

## VS Code Integration

PyFLP includes VS Code configuration files to streamline development. The IDE is configured for strict type checking, automatic formatting, and integrated testing.

### Workspace Settings

The workspace settings in [.vscode/settings.json:1-17]() configure the Python extension with opinionated defaults:

```mermaid
graph LR
    VSCODE["VS Code Workspace"]
    
    subgraph "Analysis Settings"
        PYLANCE["Pylance Language Server"]
        STRICT["Strict Type Checking Mode"]
        INLAY["Function Return Type Hints"]
        IMPORTS["Relative Import Format"]
    end
    
    subgraph "Formatting & Linting"
        BLACK["Black Formatter<br/>line-length=100"]
        MYPY["mypy Type Checker"]
    end
    
    subgraph "Testing"
        PYTEST_EN["pytest Framework"]
        NO_UNITTEST["unittest Disabled"]
    end
    
    VSCODE --> PYLANCE
    VSCODE --> STRICT
    VSCODE --> INLAY
    VSCODE --> IMPORTS
    VSCODE --> BLACK
    VSCODE --> MYPY
    VSCODE --> PYTEST_EN
    VSCODE --> NO_UNITTEST
```

| Setting | Value | Purpose |
|---------|-------|---------|
| `python.analysis.typeCheckingMode` | `"strict"` | Enables Pylance strict mode |
| `python.formatting.provider` | `"black"` | Uses Black for code formatting |
| `python.linting.mypyEnabled` | `true` | Enables mypy type checking |
| `python.testing.pytestEnabled` | `true` | Uses pytest for testing |
| `python.analysis.importFormat` | `"relative"` | Enforces relative imports |
| `python.analysis.inlayHints.functionReturnTypes` | `true` | Shows return type hints inline |

**Sources**: [.vscode/settings.json:1-17]()

### Recommended Extensions

The [.vscode/extensions.json:1-17]() file lists extensions that enhance the PyFLP development experience:

| Extension | ID | Purpose |
|-----------|-----|---------|
| Better Comments | `aaron-bond.better-comments` | Syntax highlighting for annotated comments |
| Ruff | `charliermarsh.ruff` | Fast Python linter |
| Python | `ms-python.python` | Pylance, debugging, IntelliSense |
| autodocstring | `njpwerner.autodocstring` | Quick docstring generation |
| Sphinx Highlight | `leonhard-s.python-sphinx-highlight` | RST syntax in docstrings |
| Even Better TOML | `tamasfe.even-better-toml` | `pyproject.toml` editing support |
| Simple RST | `trond-snekvik.simple-rst` | RST file support |
| Esbonio | `swyddfa.esbonio` | RST language server |

VS Code will prompt to install these extensions when opening the workspace.

**Sources**: [.vscode/extensions.json:1-17]()

### Custom Tasks

For Windows developers, [.vscode/tasks.json:1-19]() defines shortcuts for common operations:

- **`coverage: all`**: Runs pytest with coverage, generates HTML report, opens in browser
- **`sphinx: clean run`**: Clean builds documentation and opens in browser

Execute tasks via `Ctrl+Shift+P` → "Tasks: Run Task".

**Sources**: [.vscode/tasks.json:1-19]()

## Pre-commit Hooks

Pre-commit hooks enforce code quality standards before commits reach version control. The framework is configured in [.pre-commit-config.yaml:1-27]().

### Hook Pipeline

The following diagram shows the pre-commit execution flow:

```mermaid
graph TB
    COMMIT["git commit"]
    
    subgraph "Pre-commit Framework"
        HOOKS["pre-commit run"]
        
        subgraph "pre-commit/pre-commit-hooks v4.4.0"
            TRAIL["trailing-whitespace"]
            EOF["end-of-file-fixer"]
            TOML["check-toml"]
            YAML["check-yaml"]
            LARGE["check-added-large-files"]
            REQ["requirements-txt-fixer"]
            VCS["check-vcs-permalinks"]
        end
        
        subgraph "psf/black rev: 23.3.0"
            BLACK["black<br/>Format Python code"]
        end
        
        subgraph "astral-sh/ruff-pre-commit v0.0.277"
            RUFF["ruff<br/>Lint Python code"]
        end
        
        subgraph "asottile/pyupgrade v3.9.0"
            PYUPGRADE["pyupgrade --py38-plus<br/>Modernize syntax"]
        end
    end
    
    SUCCESS["Commit Succeeds"]
    FAILURE["Commit Blocked<br/>Fix Issues"]
    
    COMMIT --> HOOKS
    HOOKS --> TRAIL
    TRAIL --> EOF
    EOF --> TOML
    TOML --> YAML
    YAML --> LARGE
    LARGE --> REQ
    REQ --> VCS
    VCS --> BLACK
    BLACK --> RUFF
    RUFF --> PYUPGRADE
    
    PYUPGRADE -->|All Pass| SUCCESS
    PYUPGRADE -->|Any Fail| FAILURE
    FAILURE -.->|Fix & Retry| COMMIT
```

### Installing Hooks

After installing `pre-commit` via dev dependencies, install the git hooks:

```console
pre-commit install
```

This configures git to run the hooks automatically on `git commit`. The hooks run only on staged files.

**Sources**: [.pre-commit-config.yaml:1-27](), [pyproject.toml:39]()

### Hook Details

#### File Sanitization Hooks

From `pre-commit/pre-commit-hooks` [.pre-commit-config.yaml:4-13]():

- **`trailing-whitespace`**: Removes trailing whitespace from all files
- **`end-of-file-fixer`**: Ensures files end with a single newline
- **`check-toml`**: Validates TOML syntax
- **`check-yaml`**: Validates YAML syntax
- **`check-added-large-files`**: Prevents committing large files
- **`requirements-txt-fixer`**: Sorts `requirements.txt` alphabetically
- **`check-vcs-permalinks`**: Ensures GitHub URLs use commit SHAs, not branch names

#### Code Formatting

From `psf/black` [.pre-commit-config.yaml:14-17]():

- **`black`**: Formats all Python code to match Black's opinionated style
  - Line length: 100 characters (configured in [pyproject.toml:52]())

#### Linting

From `astral-sh/ruff-pre-commit` [.pre-commit-config.yaml:18-21]():

- **`ruff`**: Fast Python linter checking for errors, style issues, and complexity
  - Target version: Python 3.8 (configured in [pyproject.toml:90]())
  - Line length: 100 characters (configured in [pyproject.toml:91]())

#### Syntax Modernization

From `asottile/pyupgrade` [.pre-commit-config.yaml:22-26]():

- **`pyupgrade --py38-plus`**: Automatically upgrades syntax to Python 3.8+ idioms
  - Converts old-style format strings to f-strings
  - Modernizes type annotations
  - Removes Python 2 compatibility code

**Sources**: [.pre-commit-config.yaml:4-26](), [pyproject.toml:51-52](), [pyproject.toml:89-91]()

### Manual Execution

Run hooks on all files without committing:

```console
pre-commit run --all-files
```

Update hook versions to latest:

```console
pre-commit autoupdate
```

**Sources**: Documentation inferred from pre-commit framework behavior

## Tool Configuration

PyFLP uses `pyproject.toml` for centralized tool configuration. The following sections define behavior for various development tools:

### Black (Code Formatter)

Configuration in [pyproject.toml:51-52]():

```toml
[tool.black]
line-length = 100
```

Black reformats Python code to a consistent style. The 100-character line length balances readability with horizontal space efficiency.

### Ruff (Linter)

Configuration in [pyproject.toml:89-91]():

```toml
[tool.ruff]
target-version = "py38"
line-length = 100
```

Ruff provides fast linting with checks for code quality, style violations, and potential errors. It targets Python 3.8 syntax compatibility.

### isort (Import Sorter)

Configuration in [pyproject.toml:69-71]():

```toml
[tool.isort]
profile = "black"
line-length = 100
```

isort organizes imports alphabetically and groups them by type (standard library, third-party, local). The `"black"` profile ensures compatibility with Black's formatting.

### mypy (Type Checker)

Configuration in [pyproject.toml:73-78]():

```toml
[tool.mypy]
python_version = "3.8"
check_untyped_defs = true
enable_incomplete_feature = ["Unpack"]
ignore_missing_imports = true
warn_no_return = false
```

mypy performs static type checking. Key settings:
- `check_untyped_defs`: Type-checks functions without annotations
- `enable_incomplete_feature = ["Unpack"]`: Enables experimental `TypedDict` unpacking
- `ignore_missing_imports`: Doesn't fail on missing type stubs for third-party libraries

### Pyright (Type Checker)

Configuration in [pyproject.toml:80-82]():

```toml
[tool.pyright]
reportPrivateUsage = false
reportMissingTypeStubs = false
```

Pyright is the type checker used by Pylance in VS Code. These settings suppress false positives for internal code patterns.

### pytest (Test Framework)

Configuration in [pyproject.toml:84-87]():

```toml
[tool.pytest.ini_options]
minversion = "6.0"
addopts = "-ra -q"
testpaths = "tests"
```

- `addopts = "-ra -q"`: Shows summary of all test results (`-ra`) in quiet mode (`-q`)
- `testpaths = "tests"`: Limits test discovery to the `tests/` directory

### Coverage (Code Coverage)

Configuration in [pyproject.toml:54-67]():

```toml
[tool.coverage.run]
branch = true
parallel = true
omit = ["main.py"]

[tool.coverage.report]
exclude_lines = [
  "pragma: no cover",
  "def __repr__",
  "\\.\\.\\.",
  "if owner is None:",
  "@(abc\\.)?abstractmethod",
]
ignore_errors = true
```

Coverage tracks which code lines are executed during tests. Key settings:
- `branch = true`: Measures branch coverage, not just line coverage
- `parallel = true`: Supports parallel test execution
- `exclude_lines`: Ignores coverage for common patterns (abstract methods, repr, ellipsis, descriptor checks)

**Sources**: [pyproject.toml:51-87]()

### setuptools_scm (Version Management)

Configuration in [pyproject.toml:96-97]():

```toml
[tool.setuptools_scm]
write_to = "pyflp/_version.py"
```

setuptools_scm automatically generates version numbers from git tags and writes them to [pyflp/_version.py](). This file is gitignored ([.gitignore:30]()) and regenerated on each build.

**Sources**: [pyproject.toml:96-97](), [.gitignore:30]()

## EditorConfig

The [.editorconfig:1-16]() file defines editor-agnostic formatting rules that work across IDEs:

| Pattern | Setting | Value |
|---------|---------|-------|
| `[*]` | `charset` | `utf-8` |
| `[*]` | `indent_style` | `space` |
| `[*]` | `indent_size` | `2` |
| `[*]` | `insert_final_newline` | `true` |
| `[*]` | `trim_trailing_whitespace` | `true` |
| `[*.{cfg,py}]` | `indent_size` | `4` |

Python files use 4-space indentation, while configuration files (YAML, TOML, JSON) use 2-space indentation.

**Sources**: [.editorconfig:1-16]()

## Verification

After completing setup, verify your environment:

1. **Check Python version**:
   ```console
   python --version  # Should be 3.8+
   ```

2. **Verify dependencies**:
   ```console
   pip list  # Should show construct-typing, pytest, coverage, etc.
   ```

3. **Test pre-commit hooks**:
   ```console
   pre-commit run --all-files  # Should pass all checks
   ```

4. **Run tests** (see [Testing Strategy](#5.2) for details):
   ```console
   pytest  # Should discover and run all tests
   ```

5. **Check type checking**:
   ```console
   mypy pyflp  # Should report no errors
   ```

**Sources**: [docs/contributing.rst:54-61]()

## Next Steps

With your environment configured, you can:
- **Write code**: Make changes to PyFLP's codebase
- **Run tests**: See [Testing Strategy](#5.2) for testing workflows
- **Build documentation**: See [Documentation System](#5.5) for Sphinx usage
- **Submit contributions**: See [Contributing Code](#5.3) for PR guidelines

**Sources**: Table of contents section numbers

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [MANIFEST.in](MANIFEST.in)
- [docs/contributing.rst](docs/contributing.rst)
- [tests/assets/FL 20.8.4.flp](tests/assets/FL 20.8.4.flp)
- [tests/test_arrangement.py](tests/test_arrangement.py)
- [tests/test_channel.py](tests/test_channel.py)
- [tests/test_events.py](tests/test_events.py)
- [tests/test_mixer.py](tests/test_mixer.py)
- [tests/test_pattern.py](tests/test_pattern.py)
- [tests/test_project.py](tests/test_project.py)
- [tox.ini](tox.ini)

</details>



## Purpose and Scope

This page describes PyFLP's testing infrastructure, test asset creation process, test execution environments, and coverage strategy. It covers how FL Studio presets are leveraged to create isolated test scenarios, the organization of test suites by domain, and the CI/CD pipeline that ensures quality across multiple Python versions and operating systems.

For information about setting up your development environment, see [Environment Setup](#5.1). For details on the CI/CD pipeline configuration, see [CI/CD Pipeline](#5.4). For contribution guidelines, see [Contributing Code](#5.3).

---

## Test Asset Strategy

PyFLP's testing strategy leverages **FL Studio's preset export feature** to create isolated test scenarios. Rather than using full project files for every test, presets contain only the events necessary to test specific models or properties. This approach enables fine-grained testing while minimizing dependencies between test cases.

### Preset-Based Test Isolation

```mermaid
graph TB
    subgraph "FL Studio"
        FLAPP["FL Studio Application"]
        EXPORT["Export Preset<br/>(Right-click → Save preset as...)"]
    end
    
    subgraph "Test Assets Directory"
        CHANNELS["tests/assets/channels/<br/>*.fst files"]
        INSERTS["tests/assets/inserts/<br/>*.fst files"]
        PLUGINS["tests/assets/plugins/<br/>*.fst files"]
        PATTERNS["tests/assets/patterns/<br/>*.fsc files"]
        COMMON["tests/assets/<br/>FL 20.8.4.flp"]
    end
    
    subgraph "Test Categories"
        EXPORTABLE["Exportable Models<br/>Channel, Insert, Plugin"]
        NOTEXPORTABLE["Non-Exportable Models<br/>Pattern, Arrangement"]
    end
    
    FLAPP -->|exports| EXPORT
    EXPORT -->|Channel presets| CHANNELS
    EXPORT -->|Insert presets| INSERTS
    EXPORT -->|Plugin presets| PLUGINS
    EXPORT -->|Pattern scores| PATTERNS
    FLAPP -->|saves full project| COMMON
    
    CHANNELS --> EXPORTABLE
    INSERTS --> EXPORTABLE
    PLUGINS --> EXPORTABLE
    PATTERNS --> NOTEXPORTABLE
    COMMON --> NOTEXPORTABLE
```

**Sources:** [tests/test_channel.py:27-50](), [tests/test_mixer.py:11-22](), [docs/contributing.rst:101-118]()

### Test Asset Naming Convention

Test asset files follow a naming convention that describes the property or state being tested:

| Asset Type | Examples | Purpose |
|------------|----------|---------|
| Channel presets | `colored.fst`, `disabled.fst`, `100%-left.fst` | Test single channel property |
| Insert presets | `effects-bypassed.fst`, `locked.fst`, `100%-merged.fst` | Test single insert property |
| Plugin presets | `plucked.fst`, `fruit-kick.fst`, `boobass.fst` | Test specific plugin configuration |
| Pattern scores | `c-major-scale.fsc`, `empty.fsc`, `multi-channel.flp` | Test note and controller data |
| Common FLP | `FL 20.8.4.flp` | Test non-exportable models and integration |

**Sources:** [tests/test_channel.py:72-100](), [tests/test_mixer.py:25-72](), [tests/test_pattern.py:9-11]()

---

## Test Infrastructure Components

### Helper Functions and Fixtures

```mermaid
graph LR
    subgraph "tests/conftest.py"
        GETMODEL["get_model()<br/>Parse preset + filter events + construct model"]
        PROJFIX["project fixture<br/>Session-scoped"]
        CHANFIX["channels fixture<br/>From project"]
        MIXFIX["mixer fixture<br/>From project"]
        PATFIX["patterns fixture<br/>From project"]
        ARRFIX["arrangements fixture<br/>From project"]
    end
    
    subgraph "Test Files"
        CHANTEST["test_channel.py"]
        MIXTEST["test_mixer.py"]
        PLUGTEST["test_plugin.py"]
        PATTEST["test_pattern.py"]
        ARRTEST["test_arrangement.py"]
        PROJTEST["test_project.py"]
    end
    
    GETMODEL -->|used by| CHANTEST
    GETMODEL -->|used by| MIXTEST
    GETMODEL -->|used by| PLUGTEST
    GETMODEL -->|used by| PATTEST
    
    PROJFIX -->|provides| CHANFIX
    PROJFIX -->|provides| MIXFIX
    PROJFIX -->|provides| PATFIX
    PROJFIX -->|provides| ARRFIX
    
    CHANFIX -->|used by| CHANTEST
    MIXFIX -->|used by| MIXTEST
    PATFIX -->|used by| PATTEST
    ARRFIX -->|used by| ARRTEST
    PROJFIX -->|used by| PROJTEST
```

The `get_model()` helper function provides a clean interface for loading and parsing preset files:

1. Opens the preset file from `tests/assets/`
2. Filters events by the specified event IDs
3. Constructs the model instance from the filtered events
4. Returns the typed model for testing

**Session-scoped fixtures** load the comprehensive test FLP once (`FL 20.8.4.flp`) and expose its subsystems for reuse across multiple tests, avoiding redundant parsing.

**Sources:** [tests/test_channel.py:22-50](), [tests/test_mixer.py:11-22](), [tests/test_arrangement.py:29-39]()

### Channel Test Helper Functions

```mermaid
graph TD
    LOADCHAN["load_channel(preset)<br/>Returns Channel"]
    LOADAUTO["load_automation(preset)<br/>Returns Automation"]
    LOADINST["load_instrument(preset)<br/>Returns Instrument"]
    LOADLAYER["load_layer(preset)<br/>Returns Layer"]
    LOADSAMP["load_sampler(preset)<br/>Returns Sampler"]
    
    PRIVATE["_load_channel(preset, type)<br/>Private generic loader"]
    
    LOADCHAN --> PRIVATE
    LOADAUTO --> PRIVATE
    LOADINST --> PRIVATE
    LOADLAYER --> PRIVATE
    LOADSAMP --> PRIVATE
    
    PRIVATE -->|calls| GETMODEL["get_model(path, type)"]
```

These type-specific helper functions ensure proper type inference for test assertions while avoiding complex generic type annotations.

**Sources:** [tests/test_channel.py:27-50]()

---

## Test Organization by Domain

### Test File Structure

| Test File | Domain | Uses Presets | Uses Common FLP | Line Count |
|-----------|--------|--------------|-----------------|------------|
| `test_channel.py` | Channel models (Sampler, Instrument, Automation, Layer) | ✓ | ✓ | ~297 |
| `test_mixer.py` | Mixer inserts, slots, EQ, routing | ✓ | ✓ | ~91 |
| `test_pattern.py` | Pattern notes, controllers, timemarkers | ✓ | ✓ | ~93 |
| `test_arrangement.py` | Arrangements, tracks, playlist items | ✗ | ✓ | ~183 |
| `test_project.py` | Project metadata, settings, version | ✗ | ✓ | ~68 |
| `test_events.py` | EventTree, event types, error conditions | ✗ | ✗ | ~31 |

**Sources:** [tests/test_channel.py:1](), [tests/test_mixer.py:1](), [tests/test_pattern.py:1](), [tests/test_arrangement.py:1](), [tests/test_project.py:1](), [tests/test_events.py:1]()

### Test Function Naming Convention

Test functions follow the pattern: `test_{model}_{property}` or `test_{model_collection}`

**Examples:**

```python
# Channel tests
test_channel_color()          # Tests Channel.color property
test_channel_enabled()        # Tests Channel.enabled property
test_sampler_envelopes()      # Tests Sampler.envelopes property
test_instrument_polyphony()   # Tests Instrument.polyphony property

# Mixer tests
test_insert_bypassed()        # Tests Insert.bypassed property
test_insert_eq()              # Tests Insert.eq property

# Pattern tests
test_note_velocity()          # Tests Note.velocity property
test_pattern_timemarkers()    # Tests Pattern.timemarkers collection

# Collection tests
test_channels(rack)           # Tests ChannelRack as a whole
test_arrangements(arr)        # Tests Arrangements collection
```

**Sources:** [tests/test_channel.py:61-297](), [tests/test_mixer.py:25-91](), [tests/test_pattern.py:13-93]()

---

## Test Execution Environments

### Local Testing with pytest

PyFLP uses `pytest` as its test framework. Tests can be executed locally with:

```bash
# Run all tests
pytest

# Run with coverage
coverage run -m pytest

# Run specific test file
pytest tests/test_channel.py

# Run specific test function
pytest tests/test_channel.py::test_channel_color

# Run with verbose output
pytest -v
```

**Sources:** [tox.ini:6-14]()

### Environment Management with tox

```mermaid
graph TB
    subgraph "tox.ini Configuration"
        TOXINI["[tox]<br/>envlist definition"]
        TESTENV["[testenv]<br/>Test execution"]
        PRECOMMIT["[testenv:precommit]<br/>Code quality"]
        DOCS["[testenv:docs]<br/>Documentation"]
    end
    
    subgraph "Test Environments"
        PY38["py38<br/>Python 3.8"]
        PY39["py39<br/>Python 3.9"]
        PY310["py310<br/>Python 3.10"]
        PY311["py311<br/>Python 3.11"]
        PYPY38["pypy38<br/>PyPy 3.8"]
        PYPY39["pypy39<br/>PyPy 3.9"]
    end
    
    subgraph "Commands Executed"
        COV["coverage run -m pytest"]
        MYPY["mypy pyflp"]
        PRECOM["pre-commit run --all-files"]
        SPHINX["sphinx-build -b linkcheck"]
    end
    
    TOXINI -->|defines| PY38
    TOXINI -->|defines| PY39
    TOXINI -->|defines| PY310
    TOXINI -->|defines| PY311
    TOXINI -->|defines| PYPY38
    TOXINI -->|defines| PYPY39
    
    TESTENV -->|runs| COV
    TESTENV -->|runs| MYPY
    PRECOMMIT -->|runs| PRECOM
    DOCS -->|runs| SPHINX
```

The `tox` configuration enables parallel testing across multiple Python versions and ensures consistency between local development and CI/CD environments.

**Key tox environments:**

- **py{38,39,310,311}**: CPython versions 3.8-3.11
- **pypy{38,39}**: PyPy implementations for Python 3.8 and 3.9
- **precommit**: Code formatting and linting checks
- **docs**: Documentation link checking (excludes macOS due to PyEnchant issues)

**Sources:** [tox.ini:1-40]()

### tox.ini Configuration Details

| Section | Purpose | Commands |
|---------|---------|----------|
| `[tox]` | Define test matrix | `envlist = precommit,py{38,39,310,311},pypy{38,39},docs` |
| `[testenv]` | Standard test execution | `coverage run -m pytest`, `mypy pyflp` |
| `[testenv:precommit]` | Code quality gates | `pre-commit run --all-files` |
| `[testenv:docs]` | Documentation validation | `sphinx-build -b linkcheck docs docs/_build/linkcheck` |
| `[gh]` | GitHub Actions mapping | Maps Python versions to tox environments |

**Sources:** [tox.ini:1-40]()

---

## CI/CD Testing Matrix

### GitHub Actions Test Workflow

```mermaid
graph TB
    subgraph "Trigger Events"
        PUSH["Push to master"]
        PR["Pull Request to master"]
        MANUAL["workflow_dispatch"]
    end
    
    subgraph "Test Matrix"
        PYVER["Python Versions<br/>3.8, 3.9, 3.10, 3.11<br/>pypy3.8, pypy3.9"]
        OSVER["Operating Systems<br/>ubuntu-latest<br/>windows-latest<br/>macos-latest"]
    end
    
    subgraph "Test Job Steps"
        CHECKOUT["actions/checkout@v3"]
        SETUP["actions/setup-python@v4<br/>with pip cache"]
        INSTALL["pip install tox tox-gh"]
        RUNTOX["tox"]
        UPLOAD["actions/upload-artifact@v3<br/>coverage artifacts"]
    end
    
    subgraph "Coverage Job"
        DOWNLOAD["actions/download-artifact@v3"]
        COMBINE["coverage combine"]
        CODECOV["codecov/codecov-action@v3"]
    end
    
    PUSH --> PYVER
    PR --> PYVER
    MANUAL --> PYVER
    
    PYVER --> CHECKOUT
    OSVER --> CHECKOUT
    
    CHECKOUT --> SETUP
    SETUP --> INSTALL
    INSTALL --> RUNTOX
    RUNTOX --> UPLOAD
    
    UPLOAD -->|after all tests| DOWNLOAD
    DOWNLOAD --> COMBINE
    COMBINE --> CODECOV
```

**Test Matrix Dimensions:**

- **6 Python versions**: 3.8, 3.9, 3.10, 3.11, PyPy 3.8, PyPy 3.9
- **3 Operating Systems**: Ubuntu (Linux), Windows, macOS
- **Total combinations**: 18 parallel test jobs

**Sources:** [.github/workflows/test.yml:1-59]()

### GitHub Actions Workflow Configuration

The test workflow consists of two jobs:

**Job 1: Test Matrix**

```yaml
strategy:
  matrix:
    python-version: ["3.8", "3.9", "3.10", "3.11", "pypy3.8", "pypy3.9"]
    os: ["macos-latest", "windows-latest", "ubuntu-latest"]
```

Each job:
1. Checks out the repository
2. Sets up Python with pip caching enabled
3. Installs `tox` and `tox-gh` (GitHub Actions integration)
4. Runs `tox` (which automatically selects the appropriate environment)
5. Uploads coverage data as artifacts (`.coverage.*` files)

**Job 2: Upload to Codecov**

After all test jobs complete:
1. Downloads all coverage artifacts
2. Combines coverage data with `coverage combine`
3. Uploads combined coverage to Codecov

**Sources:** [.github/workflows/test.yml:12-59]()

---

## Coverage Reporting

### Coverage Collection and Analysis

```mermaid
graph LR
    subgraph "Test Execution"
        PYTEST["pytest runs tests"]
        COV["coverage run -m pytest"]
    end
    
    subgraph "Local Coverage"
        COVDATA[".coverage data file"]
        COVHTML["htmlcov/ directory"]
        COVREPORT["coverage report"]
    end
    
    subgraph "CI Coverage"
        ARTIFACTS[".coverage.* artifacts<br/>from each job"]
        COMBINE["coverage combine"]
        COMBINED[".coverage combined"]
        CODECOV["Codecov upload"]
    end
    
    COV --> COVDATA
    COVDATA -->|coverage html| COVHTML
    COVDATA -->|coverage report| COVREPORT
    
    COV -->|18 parallel jobs| ARTIFACTS
    ARTIFACTS --> COMBINE
    COMBINE --> COMBINED
    COMBINED --> CODECOV
```

**Coverage Commands:**

```bash
# Run tests with coverage
coverage run -m pytest

# Generate HTML report (creates htmlcov/ directory)
coverage html

# Display terminal report
coverage report

# Combine coverage from multiple runs (CI)
coverage combine
```

**Coverage configuration** is stored in `pyproject.toml` under `[tool.coverage]`.

**Sources:** [tox.ini:9-13](), [.github/workflows/test.yml:48-58]()

### Coverage Workflow in CI

The GitHub Actions workflow uploads coverage data through a multi-stage process:

1. **Each test job** runs `coverage run -m pytest`, creating a `.coverage.<platform>.<python>` file
2. **Upload step** saves all `.coverage.*` files as artifacts named `coverage-artifacts`
3. **Separate job** downloads all artifacts after tests complete
4. **Combine step** merges all coverage files into a single `.coverage` file
5. **Upload step** sends combined coverage to Codecov

This approach ensures accurate coverage across all Python versions and platforms.

**Sources:** [.github/workflows/test.yml:33-58]()

---

## Known Limitations and Workarounds

### Preset Isolation Issues

**Problem:** Insert presets cannot be fully isolated because `Insert` models depend on version information from their parent `Mixer`, which in turn gets version information from the `Project`. FL Studio preset files do not include this hierarchical context.

**Impact:** Testing `Insert` properties that depend on version information requires special handling.

**Current Workaround:**

The `get_insert()` helper in [tests/test_mixer.py:11-22]() works around this by:

1. Parsing the preset file as a `Mixer` model (to capture `MixerID.Params` event)
2. Extracting the `MixerParamsEvent` which contains insert parameters
3. Manually constructing an `Insert` with the extracted parameters and a fixed insert ID

```python
def get_insert(preset: str):
    # Parse as Mixer to get events, because an Insert cannot parse
    # MixerID.Params which holds most of its information.
    mixer = get_model(f"inserts/{preset}", Mixer)
    
    params = cast(MixerParamsEvent, mixer.events.first(MixerID.Params))
    items = tuple(params.items_.values())[0]
    return Insert(mixer.events, iid=0, max_slots=10, params=items)
```

**Developer Note:** The inline comment acknowledges this is "not good" and requires improvement.

**Sources:** [tests/test_mixer.py:11-22](), [docs/contributing.rst:108-113]()

### Non-Exportable Models

Certain models cannot be exported as presets from FL Studio:

| Model | Exportable? | Test Strategy |
|-------|-------------|---------------|
| `Channel` (Sampler, Instrument, Automation, Layer) | ✓ | Use individual channel presets |
| `Insert` | ✓ (with limitations) | Use insert presets + workaround |
| `Plugin` | ✓ | Use plugin presets |
| `Pattern` | ✗ (scores only) | Use common FLP or pattern score files |
| `Arrangement` | ✗ | Use common FLP |
| `Track` | ✗ | Use common FLP |

**Workaround:** Tests for non-exportable models rely on a comprehensive test FLP file (`FL 20.8.4.flp`) that contains all necessary test scenarios.

**Sources:** [docs/contributing.rst:115-118](), [tests/test_pattern.py:1-93](), [tests/test_arrangement.py:1-183]()

### Pattern Score Export

While complete `Pattern` models cannot be exported as presets, FL Studio can export **pattern scores** (`.fsc` files) containing only note and controller data. Tests leverage this for `Note` property testing.

**Example:** The `get_notes()` helper in [tests/test_pattern.py:9-11]() loads pattern scores:

```python
def get_notes(score: str):
    return tuple(get_model(f"patterns/{score}", Pattern, *PatternID).notes)
```

Pattern scores contain:
- Note events (position, key, velocity, length, etc.)
- Controller events
- Time signature markers

But **exclude**:
- Pattern metadata (name, color)
- Channel assignments
- Parent project context

**Sources:** [tests/test_pattern.py:9-93]()

---

## Test Execution Best Practices

### Running Tests Locally

**Quick test run:**
```bash
pytest
```

**With coverage:**
```bash
coverage run -m pytest
coverage report
```

**Test a specific domain:**
```bash
pytest tests/test_channel.py
pytest tests/test_mixer.py
```

**Test a specific property:**
```bash
pytest tests/test_channel.py::test_channel_color
pytest tests/test_mixer.py::test_insert_eq
```

**Full test matrix (all Python versions):**
```bash
tox
```

**Run pre-commit checks:**
```bash
tox -e precommit
```

**Validate documentation:**
```bash
tox -e docs
```

**Sources:** [tox.ini:1-40](), [docs/contributing.rst:99-128]()

### Creating New Test Assets

When adding new test coverage:

1. **Create a minimal preset** in FL Studio with only the property/state to test
2. **Name the preset** descriptively (e.g., `polarity-reversed.fst`, `100%-merged.fst`)
3. **Save in appropriate directory**: `tests/assets/channels/`, `tests/assets/inserts/`, etc.
4. **Write the test function** following naming conventions
5. **Run the test** to verify it works
6. **Check coverage** to ensure the new property is covered

**Example workflow for testing a new channel property:**

```python
# tests/test_channel.py
def test_channel_new_property():
    channel = load_channel("new-property.fst")
    assert channel.new_property == expected_value
```

**Sources:** [docs/contributing.rst:120-126]()

---

## Summary

PyFLP's testing strategy combines:

1. **Preset-based isolation** - Leverages FL Studio's export feature for minimal test assets
2. **Domain organization** - Tests structured by model type (channel, mixer, pattern, etc.)
3. **Helper infrastructure** - Reusable functions and fixtures reduce boilerplate
4. **Multi-environment testing** - Tox ensures compatibility across Python versions
5. **CI/CD validation** - 18-way test matrix (6 Python × 3 OS) on every push
6. **Coverage tracking** - Codecov integration provides visibility into test coverage

This approach enables comprehensive testing while maintaining test isolation and fast execution times. Known limitations around preset context are documented and worked around where necessary.

**Sources:** [tox.ini:1-40](), [.github/workflows/test.yml:1-59](), [docs/contributing.rst:99-128]()

---

# Page: Contributing Code

# Contributing Code

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/settings.json](.vscode/settings.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [MANIFEST.in](MANIFEST.in)
- [docs/contributing.rst](docs/contributing.rst)
- [tox.ini](tox.ini)

</details>



This page describes the workflow for contributing code to PyFLP, including branching strategy, code style standards, pre-commit hooks, and the pull request process. For information about setting up your development environment, see [Environment Setup](#5.1). For details on writing tests, see [Testing Strategy](#5.2). For information about the automated CI/CD pipeline, see [CI/CD Pipeline](#5.4).

## Contribution Workflow

PyFLP follows a standard fork-and-branch workflow for contributions. All changes must go through pull requests that are reviewed and tested before merging.

### Branching Strategy

The repository uses a simple branching model:

- **`master` branch**: Main development branch, always in a releasable state
- **Feature branches**: Short-lived branches for individual features or bug fixes
- **Release tags**: Version tags (e.g., `v2.1.0`) trigger automated publishing

Branch names should be descriptive and lowercase with hyphens, such as `fix-channel-parsing` or `add-arrangement-support`.

**Sources**: [docs/contributing.rst:22-34](), [.github/workflows/test.yml:4-9](), [.github/workflows/publish.yml:4-6]()

### Pull Request Process

```mermaid
graph TB
    Fork["Fork Repository"]
    Clone["Clone Fork Locally"]
    Branch["Create Feature Branch"]
    Commit["Make Changes & Commit"]
    PreCommit["pre-commit Hooks Run"]
    Push["Push to Fork"]
    PR["Open Pull Request"]
    CITests["GitHub Actions: test.yml"]
    Review["Code Review"]
    Merge["Merge to master"]
    
    Fork --> Clone
    Clone --> Branch
    Branch --> Commit
    Commit --> PreCommit
    PreCommit -->|"Pass"| Push
    PreCommit -->|"Fail"| Commit
    Push --> PR
    PR --> CITests
    CITests -->|"Pass"| Review
    CITests -->|"Fail"| Commit
    Review -->|"Changes Requested"| Commit
    Review -->|"Approved"| Merge
```

**Workflow Steps**:

1. **Fork and clone**: Fork the repository on GitHub, then clone your fork locally
2. **Create branch**: Create a feature branch from `master` ([docs/contributing.rst:28-34]())
3. **Make changes**: Implement your feature or bug fix
4. **Commit**: Make commits with descriptive messages
5. **Pre-commit checks**: Hooks automatically run (see below)
6. **Push**: Push your branch to your fork
7. **Open PR**: Create a pull request to the `demberto/PyFLP` repository
8. **CI validation**: GitHub Actions runs tests across all platforms/versions
9. **Code review**: Maintainers review your changes
10. **Merge**: Once approved and tests pass, changes are merged

**Sources**: [docs/contributing.rst:14-61](), [.github/workflows/test.yml]()

## Code Style Standards

PyFLP enforces strict code style standards to maintain consistency and quality across the codebase.

### Formatting: Black

All Python code must be formatted with [black](https://github.com/psf/black), the uncompromising Python code formatter. Black is configured in [pyproject.toml](https://github.com/demberto/PyFLP/blob/master/pyproject.toml) and runs automatically via pre-commit hooks.

**Manual execution**:
```bash
black pyflp tests
```

### Linting: Ruff

[Ruff](https://github.com/astral-sh/ruff) is used for fast Python linting. It checks for code quality issues, unused imports, undefined variables, and various Python best practices.

**Manual execution**:
```bash
ruff check pyflp tests
```

### Syntax Upgrades: pyupgrade

[pyupgrade](https://github.com/asottile/pyupgrade) automatically upgrades Python syntax to modern patterns. It is configured to enforce Python 3.8+ syntax ([.pre-commit-config.yaml:26]()).

**Manual execution**:
```bash
pyupgrade --py38-plus **/*.py
```

### Type Checking: mypy

PyFLP uses [mypy](http://mypy-lang.org/) for static type checking. The codebase aims for full type coverage. Type checking runs in the `tox` test environments ([tox.ini:14]()).

**Manual execution**:
```bash
mypy pyflp
```

### VS Code Configuration

For contributors using VS Code, recommended settings are provided in [.vscode/settings.json]():

| Setting | Value | Purpose |
|---------|-------|---------|
| `python.formatting.provider` | `"black"` | Use black for formatting |
| `python.linting.enabled` | `true` | Enable linting |
| `python.linting.mypyEnabled` | `true` | Enable mypy type checking |
| `python.analysis.typeCheckingMode` | `"strict"` | Pylance strict mode |
| `python.analysis.importFormat` | `"relative"` | Use relative imports |
| `python.testing.pytestEnabled` | `true` | Use pytest for testing |

**Sources**: [.vscode/settings.json](), [.pre-commit-config.yaml](), [tox.ini:1-40]()

## Pre-commit Hooks

Pre-commit hooks provide immediate feedback before code is committed, catching issues early in the development process.

```mermaid
graph LR
    GitCommit["git commit"]
    PreCommitFramework["pre-commit Framework"]
    TrailingWS["trailing-whitespace"]
    EOFFixer["end-of-file-fixer"]
    CheckTOML["check-toml"]
    CheckYAML["check-yaml"]
    CheckLargeFiles["check-added-large-files"]
    Black["black"]
    Ruff["ruff"]
    Pyupgrade["pyupgrade --py38-plus"]
    Success["Commit Created"]
    Failure["Commit Blocked"]
    
    GitCommit --> PreCommitFramework
    PreCommitFramework --> TrailingWS
    PreCommitFramework --> EOFFixer
    PreCommitFramework --> CheckTOML
    PreCommitFramework --> CheckYAML
    PreCommitFramework --> CheckLargeFiles
    PreCommitFramework --> Black
    PreCommitFramework --> Ruff
    PreCommitFramework --> Pyupgrade
    
    TrailingWS -->|"All Pass"| Success
    EOFFixer -->|"All Pass"| Success
    CheckTOML -->|"All Pass"| Success
    CheckYAML -->|"All Pass"| Success
    CheckLargeFiles -->|"All Pass"| Success
    Black -->|"All Pass"| Success
    Ruff -->|"All Pass"| Success
    Pyupgrade -->|"All Pass"| Success
    
    TrailingWS -->|"Any Fail"| Failure
    EOFFixer -->|"Any Fail"| Failure
    CheckTOML -->|"Any Fail"| Failure
    CheckYAML -->|"Any Fail"| Failure
    CheckLargeFiles -->|"Any Fail"| Failure
    Black -->|"Any Fail"| Failure
    Ruff -->|"Any Fail"| Failure
    Pyupgrade -->|"Any Fail"| Failure
```

### Hook Configuration

Pre-commit hooks are configured in [.pre-commit-config.yaml]() and include:

**File Quality Hooks** ([.pre-commit-config.yaml:4-13]()):
- `trailing-whitespace`: Removes trailing whitespace from lines
- `end-of-file-fixer`: Ensures files end with a newline
- `check-toml`: Validates TOML file syntax
- `check-yaml`: Validates YAML file syntax
- `check-added-large-files`: Prevents accidentally committing large files
- `requirements-txt-fixer`: Sorts `requirements.txt` entries
- `check-vcs-permalinks`: Ensures VCS URLs are permalinks

**Code Style Hooks** ([.pre-commit-config.yaml:14-26]()):
- `black`: Formats all Python code
- `ruff`: Lints Python code for quality issues
- `pyupgrade`: Upgrades syntax to Python 3.8+ patterns

### Installing Pre-commit Hooks

After cloning the repository and creating your virtual environment (see [Environment Setup](#5.1)), install the pre-commit hooks:

```bash
pre-commit install
```

This creates a `.git/hooks/pre-commit` script that runs automatically on every commit.

### Running Hooks Manually

To run all hooks on all files without committing:

```bash
pre-commit run --all-files
```

To run hooks on staged files only:

```bash
pre-commit run
```

To update hook versions to latest:

```bash
pre-commit autoupdate
```

### VS Code Integration

Pre-commit hooks integrate with VS Code's Python extension. The workspace settings ([.vscode/settings.json]()) configure formatters and linters to match the pre-commit configuration, providing real-time feedback in the editor before committing.

**Sources**: [.pre-commit-config.yaml](), [.vscode/settings.json:9-11](), [tox.ini:16-19]()

## Pull Request Validation

When a pull request is opened or updated, GitHub Actions automatically runs a comprehensive test suite across multiple platforms and Python versions.

### Test Matrix Execution

```mermaid
graph TB
    PushToFork["Push to Fork / Update PR"]
    TriggerCI["Trigger: .github/workflows/test.yml"]
    
    subgraph "Test Matrix: 18 Jobs"
        Python38["Python 3.8"]
        Python39["Python 3.9"]
        Python310["Python 3.10"]
        Python311["Python 3.11"]
        PyPy38["PyPy 3.8"]
        PyPy39["PyPy 3.9"]
        
        macOS["macOS-latest"]
        Windows["Windows-latest"]
        Ubuntu["Ubuntu-latest"]
    end
    
    InstallDeps["pip install tox tox-gh"]
    RunTox["tox: Run tests + mypy"]
    UploadCoverage["Upload .coverage.* artifacts"]
    
    CombineCoverage["Combine coverage data"]
    UploadCodecov["Upload to Codecov"]
    
    PRStatus["Update PR Status"]
    
    PushToFork --> TriggerCI
    TriggerCI --> Python38
    TriggerCI --> Python39
    TriggerCI --> Python310
    TriggerCI --> Python311
    TriggerCI --> PyPy38
    TriggerCI --> PyPy39
    
    Python38 --> macOS
    Python38 --> Windows
    Python38 --> Ubuntu
    
    Python39 --> macOS
    Python39 --> Windows
    Python39 --> Ubuntu
    
    Python310 --> macOS
    Python310 --> Windows
    Python310 --> Ubuntu
    
    Python311 --> macOS
    Python311 --> Windows
    Python311 --> Ubuntu
    
    PyPy38 --> macOS
    PyPy38 --> Windows
    PyPy38 --> Ubuntu
    
    PyPy39 --> macOS
    PyPy39 --> Windows
    PyPy39 --> Ubuntu
    
    macOS --> InstallDeps
    Windows --> InstallDeps
    Ubuntu --> InstallDeps
    
    InstallDeps --> RunTox
    RunTox --> UploadCoverage
    UploadCoverage --> CombineCoverage
    CombineCoverage --> UploadCodecov
    UploadCodecov --> PRStatus
```

### Matrix Configuration

The test matrix ([.github/workflows/test.yml:14-19]()) runs **18 parallel jobs**:

| Dimension | Values |
|-----------|--------|
| **Operating Systems** | `macos-latest`, `windows-latest`, `ubuntu-latest` |
| **Python Versions** | `3.8`, `3.9`, `3.10`, `3.11`, `pypy3.8`, `pypy3.9` |
| **Total Combinations** | 3 OS × 6 Python = **18 jobs** |

### Test Execution Flow

Each matrix job executes the following steps ([.github/workflows/test.yml:20-37]()):

1. **Checkout code**: Uses `actions/checkout@v3`
2. **Setup Python**: Uses `actions/setup-python@v4` with pip caching
3. **Install dependencies**: `pip install tox tox-gh`
4. **Run tox**: Executes `tox` command, which:
   - Installs dependencies from [requirements.txt]()
   - Runs `coverage run -m pytest` ([tox.ini:13]())
   - Runs `mypy pyflp` ([tox.ini:14]())
5. **Upload coverage**: Uploads `.coverage.*` artifacts

### Coverage Reporting

After all test jobs complete, a separate job combines coverage data and uploads to Codecov ([.github/workflows/test.yml:38-58]()):

1. Downloads all `.coverage.*` artifacts from the 18 test jobs
2. Runs `coverage combine` to merge coverage data
3. Uploads combined coverage to [Codecov](https://codecov.io/)

### Pre-commit Validation

On Python 3.11, the `tox` command also runs the `precommit` environment ([tox.ini:37]()), which executes:

```bash
pre-commit run --all-files
```

This ensures all pre-commit hooks pass in CI, even if a contributor bypassed them locally.

**Sources**: [.github/workflows/test.yml](), [tox.ini:1-40]()

## Pull Request Checklist

Before submitting a pull request, ensure the following requirements are met:

### Code Quality

- [ ] **All tests pass locally**: Run `pytest` or `tox` to verify
- [ ] **Code is formatted**: Run `black pyflp tests` (or let pre-commit handle it)
- [ ] **No linting errors**: Run `ruff check pyflp tests`
- [ ] **Type checking passes**: Run `mypy pyflp`
- [ ] **Pre-commit hooks pass**: Run `pre-commit run --all-files`

### Testing

- [ ] **New code has tests**: Add tests for new features or bug fixes (see [Testing Strategy](#5.2))
- [ ] **Test assets created**: Create isolated preset files in `tests/assets/` when possible
- [ ] **Coverage maintained**: Ensure new code is covered by tests

### Documentation

- [ ] **Docstrings added**: All new classes, methods, and functions have docstrings
- [ ] **User docs updated**: Update relevant pages in `docs/` if user-facing behavior changes
- [ ] **Changelog entry**: Add an entry to `CHANGELOG.md` describing the change

### Code Organization

- [ ] **Imports are clean**: No unused imports (checked by `ruff`)
- [ ] **Type hints present**: All function signatures have type hints
- [ ] **Code follows patterns**: Match existing code style and architectural patterns

**Sources**: [docs/contributing.rst:14-183](), [tox.ini:12-14]()

## Best Practices

### Commit Messages

Write clear, descriptive commit messages that explain the "what" and "why" of changes:

**Good**:
```
Fix Channel.name parsing for FL Studio 20.9+

The name event changed format in 20.9. Updated parser to handle
both old and new formats based on version detection.
```

**Bad**:
```
fixed bug
```

### Code Organization

Follow these organizational principles observed in the codebase:

1. **Separation of concerns**: Models, events, and descriptors are in separate modules
2. **Type safety**: Use type hints consistently, aiming for mypy strict mode
3. **Lazy evaluation**: Properties should validate only when accessed (descriptor pattern)
4. **Immutability awareness**: Remember that models are stateless views over `EventTree`

### When to Update Documentation

Update documentation when:

- Adding new public API methods or classes
- Changing existing public API behavior
- Adding support for new FL Studio features or events
- Fixing bugs that affect documented behavior

Documentation builds automatically on Read the Docs for every commit to `master`, but you can test locally:

```bash
cd docs
make clean
make html
```

Or use the VS Code task "sphinx: clean run" ([.vscode/tasks.json:13-17]()) on Windows.

### Dependency Updates

PyFLP uses Dependabot for automated dependency updates ([.github/dependabot.yml]()):

- Runs **weekly** on Monday
- Creates PRs for outdated dependencies
- Automatically assigns to `@demberto`
- Triggers full CI test suite

The `m2r2` dependency is ignored ([.github/dependabot.yml:14-15]()) due to maintenance considerations.

**Sources**: [docs/contributing.rst](), [.github/dependabot.yml](), [.vscode/tasks.json]()

## Troubleshooting Common Issues

### Pre-commit Hook Failures

**Issue**: Commit blocked by `black` formatting

**Solution**: Let black auto-fix the files:
```bash
black pyflp tests
git add -u
git commit
```

**Issue**: Commit blocked by `ruff` linting errors

**Solution**: Fix the reported issues manually or use auto-fix:
```bash
ruff check --fix pyflp tests
```

### Test Failures in CI But Not Locally

**Issue**: Tests pass locally but fail in GitHub Actions

**Possible causes**:
- **Platform-specific behavior**: Test on all platforms using `tox -e py38,py39,py310,py311`
- **Python version differences**: Test with the failing Python version
- **Cached data**: CI uses fresh environments, local may have cached data

### Type Checking Failures

**Issue**: `mypy` reports type errors

**Common solutions**:
- Add explicit type hints to function signatures
- Use `typing.cast()` for complex type narrowing
- Add `# type: ignore[error-code]` comments with justification (sparingly)

### Large File Blocking Commits

**Issue**: Pre-commit hook blocks commit due to large file

**Solution**: 
- Don't commit generated files (check `.gitignore`)
- For test assets, ensure they're minimal presets, not full FLP files
- If a large asset is truly needed, discuss in an issue first

**Sources**: [.pre-commit-config.yaml](), [.gitignore](), [tox.ini]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/settings.json](.vscode/settings.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [MANIFEST.in](MANIFEST.in)
- [docs/conf.py](docs/conf.py)
- [docs/helping.rst](docs/helping.rst)
- [pyflp/__init__.py](pyflp/__init__.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [tox.ini](tox.ini)

</details>



This document describes PyFLP's continuous integration and continuous deployment (CI/CD) infrastructure, including GitHub Actions workflows, test matrix configuration, pre-commit hooks, and automated dependency management. For local development setup and tool configuration, see [Environment Setup](#5.1). For testing strategy and test assets, see [Testing Strategy](#5.2).

## Overview

PyFLP uses a multi-layered quality assurance approach with automated checks at three stages: pre-commit (local), continuous integration (on push/PR), and deployment (on tag). The system ensures code quality across 18 different environment configurations (3 operating systems × 6 Python implementations) before any release.

```mermaid
graph TB
    subgraph Local["Local Development"]
        DEV["Developer"]
        GIT["git commit"]
        PRECOMMIT[".pre-commit-config.yaml<br/>Hooks"]
    end
    
    subgraph CI["Continuous Integration"]
        PUSH["git push / PR"]
        TEST_WF["test.yml Workflow"]
        TOX["tox<br/>Environment Manager"]
        MATRIX["Test Matrix<br/>3 OS × 6 Python"]
        PYTEST["pytest + coverage"]
        CODECOV["Codecov Upload"]
    end
    
    subgraph CD["Continuous Deployment"]
        TAG["git tag push"]
        PUBLISH_WF["publish.yml Workflow"]
        BUILD["python -m build"]
        TWINE["twine check"]
        GH_RELEASE["GitHub Release"]
        PYPI["PyPI Upload"]
    end
    
    subgraph Automation["Automated Maintenance"]
        DEPENDABOT["dependabot.yml<br/>Weekly Updates"]
        DEPS_PR["Dependency PRs"]
    end
    
    DEV -->|commits| GIT
    GIT -->|triggers| PRECOMMIT
    PRECOMMIT -->|black, ruff, pyupgrade| GIT
    
    GIT -->|success| PUSH
    PUSH -->|triggers| TEST_WF
    TEST_WF -->|spawns| TOX
    TOX -->|creates| MATRIX
    MATRIX -->|runs| PYTEST
    PYTEST -->|uploads artifacts| CODECOV
    
    DEV -->|creates tag| TAG
    TAG -->|triggers| PUBLISH_WF
    PUBLISH_WF -->|builds dist| BUILD
    BUILD -->|validates| TWINE
    TWINE -->|creates| GH_RELEASE
    TWINE -->|publishes| PYPI
    
    DEPENDABOT -->|creates| DEPS_PR
    DEPS_PR -->|triggers| TEST_WF
```

**Diagram: CI/CD Pipeline Flow**

Sources: [.github/workflows/test.yml:1-59](), [.github/workflows/publish.yml:1-39](), [.pre-commit-config.yaml:1-27](), [.github/dependabot.yml:1-16]()

## GitHub Actions Workflows

PyFLP uses two primary GitHub Actions workflows located in [.github/workflows/]().

### Test Workflow

The `test` workflow ([.github/workflows/test.yml]()) runs on every push to `master`, pull requests targeting `master`, and manual triggers. It consists of two jobs: `test` and `upload-to-codecov`.

```mermaid
graph TB
    subgraph Triggers["Workflow Triggers"]
        PUSH_MASTER["push: master"]
        PR_MASTER["pull_request: master"]
        MANUAL["workflow_dispatch"]
    end
    
    subgraph TestJob["test Job"]
        CHECKOUT["actions/checkout@v3"]
        SETUP_PY["actions/setup-python@v4<br/>Matrix: python-version"]
        INSTALL["pip install tox tox-gh"]
        RUN_TOX["tox command"]
        UPLOAD_COV["actions/upload-artifact@v3<br/>name: coverage-artifacts<br/>path: ./.coverage.*"]
    end
    
    subgraph UploadJob["upload-to-codecov Job"]
        CHECKOUT2["actions/checkout@v3"]
        SETUP_PY2["actions/setup-python@v4<br/>Python 3.10"]
        INSTALL_COV["pip install coverage[toml]"]
        DOWNLOAD_COV["actions/download-artifact@v3<br/>name: coverage-artifacts"]
        COMBINE["coverage combine"]
        CODECOV_UPLOAD["codecov/codecov-action@v3"]
    end
    
    PUSH_MASTER --> TestJob
    PR_MASTER --> TestJob
    MANUAL --> TestJob
    
    CHECKOUT --> SETUP_PY
    SETUP_PY --> INSTALL
    INSTALL --> RUN_TOX
    RUN_TOX --> UPLOAD_COV
    
    UPLOAD_COV -->|needs: test| CHECKOUT2
    CHECKOUT2 --> SETUP_PY2
    SETUP_PY2 --> INSTALL_COV
    INSTALL_COV --> DOWNLOAD_COV
    DOWNLOAD_COV --> COMBINE
    COMBINE --> CODECOV_UPLOAD
```

**Diagram: Test Workflow Job Flow**

The workflow implements the following steps:

| Step | Action | Configuration |
|------|--------|---------------|
| Checkout | `actions/checkout@v3` | Default branch/PR head |
| Setup Python | `actions/setup-python@v4` | Matrix variable, pip cache enabled |
| Install Dependencies | Shell command | `pip install tox tox-gh` |
| Run Tests | Shell command | `tox` (auto-detects environment) |
| Upload Coverage | `actions/upload-artifact@v3` | Artifacts: `.coverage.*` files |
| Download Coverage | `actions/download-artifact@v3` | From previous job |
| Combine Coverage | Shell command | `coverage combine` |
| Upload to Codecov | `codecov/codecov-action@v3` | Auto-detects combined coverage |

**Table: Test Workflow Steps**

Sources: [.github/workflows/test.yml:12-59]()

### Publish Workflow

The `publish` workflow ([.github/workflows/publish.yml]()) triggers on version tag pushes matching `v*` pattern (e.g., `v1.2.3`) or manual dispatch. It creates a GitHub release and publishes the package to PyPI.

```mermaid
graph TB
    subgraph Triggers["Workflow Triggers"]
        TAG["push: tags: v*"]
        MANUAL["workflow_dispatch"]
    end
    
    subgraph PublishJob["publish Job<br/>runs-on: ubuntu-latest"]
        CHECKOUT["actions/checkout@v3"]
        SETUP["actions/setup-python@v3<br/>Python 3.x"]
        INSTALL["pip install build twine"]
        BUILD["python -m build"]
        TWINE_CHECK["twine check dist/*"]
        CHANGELOG["mindsers/changelog-reader-action@v2<br/>Extract CHANGELOG.md"]
        RELEASE["ncipollo/release-action@v1<br/>artifacts: dist/*<br/>body: changelog"]
        PYPI["pypa/gh-action-pypi-publish@release/v1<br/>token: PYPI_API_TOKEN"]
    end
    
    TAG --> PublishJob
    MANUAL --> PublishJob
    
    CHECKOUT --> SETUP
    SETUP --> INSTALL
    INSTALL --> BUILD
    BUILD --> TWINE_CHECK
    TWINE_CHECK --> CHANGELOG
    CHANGELOG --> RELEASE
    RELEASE --> PYPI
```

**Diagram: Publish Workflow Steps**

The workflow performs the following operations:

| Step | Purpose | Details |
|------|---------|---------|
| Build | Create distribution packages | Uses `python -m build` ([pyproject.toml:1-3]() defines build system) |
| Validate | Check package metadata | `twine check dist/*` verifies PyPI compatibility |
| Extract Changelog | Get release notes | Parses `CHANGELOG.md` for current version |
| Create Release | GitHub release with artifacts | Attaches `dist/*` (wheel + sdist) |
| Publish | Upload to PyPI | Uses token stored in `PYPI_API_TOKEN` secret |

**Table: Publish Workflow Operations**

Sources: [.github/workflows/publish.yml:9-39](), [pyproject.toml:1-4]()

## Test Matrix Configuration

The test matrix ensures compatibility across different environments. The workflow defines a 2-dimensional matrix in [.github/workflows/test.yml:17-19]():

```mermaid
graph LR
    subgraph Matrix["Test Matrix Strategy"]
        subgraph PythonVersions["python-version"]
            PY38["3.8"]
            PY39["3.9"]
            PY310["3.10"]
            PY311["3.11"]
            PYPY38["pypy3.8"]
            PYPY39["pypy3.9"]
        end
        
        subgraph OS["os"]
            MACOS["macos-latest"]
            WINDOWS["windows-latest"]
            UBUNTU["ubuntu-latest"]
        end
    end
    
    PythonVersions -.-> OS
    
    subgraph Execution["Total: 18 Combinations"]
        JOBS["Each combination runs:<br/>1. tox (pytest + mypy)<br/>2. coverage upload"]
    end
    
    Matrix --> Execution
```

**Diagram: Test Matrix Structure**

The matrix produces 18 unique test combinations:

| OS | Python Versions |
|----|-----------------|
| macOS | 3.8, 3.9, 3.10, 3.11, pypy3.8, pypy3.9 |
| Windows | 3.8, 3.9, 3.10, 3.11, pypy3.8, pypy3.9 |
| Ubuntu | 3.8, 3.9, 3.10, 3.11, pypy3.8, pypy3.9 |

**Table: Test Matrix Coverage**

The `tox-gh` plugin ([.github/workflows/test.yml:30]()) automatically maps GitHub Actions matrix variables to tox environments defined in [tox.ini:32-39]():

```
[gh]
python =
  3.8: py38
  3.9: py39
  3.10: py310, docs
  3.11: py311, precommit
  pypy-3.8: pypy38
  pypy-3.9: pypy39
```

Sources: [.github/workflows/test.yml:14-32](), [tox.ini:32-39]()

## Tox Environments

Tox ([tox.ini]()) manages isolated test environments and is configured with [tox.ini:2]() `envlist = precommit,py{38,39,310,311},pypy{38,39},docs`.

```mermaid
graph TB
    subgraph ToxConfig["tox.ini Configuration"]
        ENVLIST["envlist = precommit,py{38,39,310,311},pypy{38,39},docs"]
        MINVERSION["minversion = 4.0"]
        PARALLEL["parallel = auto"]
    end
    
    subgraph StandardEnv["[testenv]<br/>py38, py39, py310, py311, pypy38, pypy39"]
        DEPS1["deps: requirements.txt, coverage, mypy, pytest"]
        CMDS1["commands:<br/>1. coverage run -m pytest<br/>2. mypy pyflp"]
    end
    
    subgraph PrecommitEnv["[testenv:precommit]<br/>Runs on: py311"]
        SKIP["skip_install = True"]
        DEPS2["deps: pre-commit"]
        CMDS2["commands: pre-commit run --all-files"]
    end
    
    subgraph DocsEnv["[testenv:docs]<br/>Runs on: py310"]
        PLATFORM["platform: ^((?!darwin).)*$<br/>Excludes macOS"]
        BASEPY["base_python = py310"]
        DEPS3["deps: docs/requirements.txt, requirements.txt"]
        CMDS3["commands: sphinx-build -b linkcheck"]
    end
    
    ToxConfig --> StandardEnv
    ToxConfig --> PrecommitEnv
    ToxConfig --> DocsEnv
```

**Diagram: Tox Environment Structure**

### Standard Test Environments

Each Python version environment ([tox.ini:6-14]()) installs dependencies from [requirements.txt]() and executes:

1. **Coverage Test Execution**: `coverage run -m pytest` ([tox.ini:13]())
   - Runs all tests in [tests/]() directory
   - Configured by [pyproject.toml:84-87]() pytest options
   - Coverage settings in [pyproject.toml:54-67]()

2. **Type Checking**: `mypy pyflp` ([tox.ini:14]())
   - Validates type annotations
   - Configuration in [pyproject.toml:73-78]()

### Special Environments

#### precommit Environment

The `precommit` environment ([tox.ini:16-19]()) validates code quality without installing the package:

- **Skip Installation**: `skip_install = True` reduces execution time
- **Command**: `pre-commit run --all-files` executes all hooks
- **Mapped To**: Python 3.11 in CI ([tox.ini:37]())

#### docs Environment

The `docs` environment ([tox.ini:21-30]()) builds and validates documentation:

- **Platform Restriction**: Excludes macOS due to `PyEnchant` issues with Apple Silicon
- **Base Python**: Fixed to Python 3.10
- **Command**: `sphinx-build -b linkcheck` validates all documentation links
- **Dependencies**: [docs/requirements.txt]() includes Sphinx and extensions

Sources: [tox.ini:1-40](), [pyproject.toml:54-87]()

## Pre-commit Hooks

Pre-commit hooks ([.pre-commit-config.yaml]()) run automatically before each commit to enforce code quality standards locally.

```mermaid
graph TB
    subgraph PreCommitRepos["Pre-commit Hook Repositories"]
        subgraph Repo1["pre-commit/pre-commit-hooks<br/>v4.4.0"]
            TRAIL["trailing-whitespace"]
            EOF["end-of-file-fixer"]
            TOML["check-toml"]
            YAML["check-yaml"]
            LARGE["check-added-large-files"]
            REQTXT["requirements-txt-fixer"]
            PERMA["check-vcs-permalinks"]
        end
        
        subgraph Repo2["psf/black<br/>23.3.0"]
            BLACK["black formatter<br/>line-length: 100"]
        end
        
        subgraph Repo3["astral-sh/ruff-pre-commit<br/>v0.0.277"]
            RUFF["ruff linter<br/>line-length: 100"]
        end
        
        subgraph Repo4["asottile/pyupgrade<br/>v3.9.0"]
            PYUP["pyupgrade<br/>--py38-plus"]
        end
    end
    
    subgraph Execution["Execution Order"]
        EXEC["1. File checks<br/>2. black<br/>3. ruff<br/>4. pyupgrade"]
    end
    
    PreCommitRepos --> Execution
```

**Diagram: Pre-commit Hook Configuration**

### Hook Categories

| Repository | Hook | Purpose | Configuration |
|------------|------|---------|---------------|
| `pre-commit-hooks` | `trailing-whitespace` | Remove trailing whitespace | Default |
| `pre-commit-hooks` | `end-of-file-fixer` | Ensure files end with newline | Default |
| `pre-commit-hooks` | `check-toml` | Validate TOML syntax | Default |
| `pre-commit-hooks` | `check-yaml` | Validate YAML syntax | Default |
| `pre-commit-hooks` | `check-added-large-files` | Prevent large file commits | Default |
| `pre-commit-hooks` | `requirements-txt-fixer` | Sort requirements.txt | Default |
| `pre-commit-hooks` | `check-vcs-permalinks` | Validate version control links | Default |
| `black` | `black` | Code formatting | `line-length: 100` |
| `ruff` | `ruff` | Fast Python linting | `line-length: 100` |
| `pyupgrade` | `pyupgrade` | Syntax modernization | `--py38-plus` |

**Table: Pre-commit Hooks**

### Tool Configurations

All tools reference configurations in [pyproject.toml]():

- **black**: [pyproject.toml:51-52]() - `line-length = 100`
- **ruff**: [pyproject.toml:89-91]() - `target-version = "py38"`, `line-length = 100`
- **isort**: [pyproject.toml:69-71]() - `profile = "black"`, `line-length = 100`

Pre-commit is invoked:
1. Automatically on `git commit` (if installed via [pyproject.toml:39]() dev dependencies)
2. In CI via tox `precommit` environment ([tox.ini:16-19]())
3. Manually via `pre-commit run --all-files`

Sources: [.pre-commit-config.yaml:1-27](), [pyproject.toml:51-91](), [tox.ini:16-19]()

## Code Coverage

Coverage tracking uses the `coverage` package configured in [pyproject.toml:54-67]().

```mermaid
graph TB
    subgraph CoverageRun["Coverage Collection<br/>[tool.coverage.run]"]
        BRANCH["branch = true<br/>Track branch coverage"]
        PARALLEL["parallel = true<br/>Multiple processes"]
        OMIT["omit = ['main.py']<br/>Exclude test files"]
    end
    
    subgraph CoverageReport["Coverage Reporting<br/>[tool.coverage.report]"]
        EXCLUDE["exclude_lines:<br/>- pragma: no cover<br/>- def __repr__<br/>- \\.\\.\\.<br/>- if owner is None:<br/>- @abstractmethod"]
        IGNORE["ignore_errors = true"]
    end
    
    subgraph Workflow["Coverage Workflow"]
        LOCAL["Local: coverage run -m pytest<br/>coverage html"]
        CI["CI: Each matrix job<br/>uploads .coverage.*"]
        COMBINE["upload-to-codecov job<br/>coverage combine"]
        UPLOAD["Upload to Codecov"]
    end
    
    CoverageRun --> Workflow
    CoverageReport --> Workflow
    LOCAL --> Workflow
    CI --> COMBINE
    COMBINE --> UPLOAD
```

**Diagram: Coverage Configuration and Flow**

### Coverage Configuration

[pyproject.toml:54-67]() defines:

```
[tool.coverage.run]
branch = true          # Measure branch coverage, not just line coverage
parallel = true        # Support parallel test execution
omit = ["main.py"]    # Exclude test/debug files

[tool.coverage.report]
exclude_lines = [
  "pragma: no cover",         # Standard pragma
  "def __repr__",             # Repr methods often trivial
  "\\.\\.\\.",                # Ellipsis in protocols
  "if owner is None:",        # Descriptor __get__ checks
  "@(abc\\.)?abstractmethod", # Abstract methods
]
ignore_errors = true
```

### Coverage Workflow

1. **During Test Execution** ([tox.ini:13]()): Each tox environment runs `coverage run -m pytest`
   - Creates `.coverage.*` file per environment
   - Files uploaded as artifacts ([.github/workflows/test.yml:34-37]())

2. **Combining Results** ([.github/workflows/test.yml:56]()): The `upload-to-codecov` job:
   - Downloads all `.coverage.*` artifacts
   - Runs `coverage combine` to merge results
   - Uploads combined data to Codecov

3. **Local Development**: Developers can view HTML coverage reports:
   - Run: `coverage run -m pytest && coverage html`
   - Open: `htmlcov/index.html`
   - Task defined in [.vscode/tasks.json:7-11]()

Sources: [pyproject.toml:54-67](), [.github/workflows/test.yml:34-59](), [tox.ini:13]()

## Automated Dependency Management

Dependabot ([.github/dependabot.yml]()) automates dependency updates.

```mermaid
graph TB
    subgraph DependabotConfig["dependabot.yml Configuration"]
        ECOSYSTEM["package-ecosystem: pip"]
        DIR["directory: /"]
        SCHEDULE["schedule: weekly"]
        ASSIGNEE["assignees: demberto"]
        IGNORE["ignore: m2r2"]
    end
    
    subgraph DependencyFlow["Dependency Update Flow"]
        SCAN["Weekly Scan<br/>requirements.txt<br/>pyproject.toml<br/>docs/requirements.txt"]
        PR["Create PR<br/>per dependency"]
        ASSIGN["Assign to demberto"]
        CI["Trigger test.yml<br/>Run full test matrix"]
        REVIEW["Manual Review"]
        MERGE["Merge if CI passes"]
    end
    
    DependabotConfig --> SCAN
    SCAN --> PR
    PR --> ASSIGN
    ASSIGN --> CI
    CI --> REVIEW
    REVIEW --> MERGE
```

**Diagram: Dependabot Workflow**

### Configuration Details

Dependabot configuration ([.github/dependabot.yml:7-15]()):

| Setting | Value | Purpose |
|---------|-------|---------|
| `package-ecosystem` | `pip` | Monitor Python dependencies |
| `directory` | `/` | Scan root directory |
| `schedule.interval` | `weekly` | Check weekly (default: Mondays) |
| `assignees` | `demberto` | Auto-assign PRs |
| `ignore.dependency-name` | `m2r2` | Skip m2r2 updates |

### Dependency Files Monitored

Dependabot scans:
- [requirements.txt]() - Runtime dependencies
- [pyproject.toml:28-33]() - Project dependencies
- [pyproject.toml:37-42]() - Development dependencies
- [docs/requirements.txt]() - Documentation build dependencies

Each dependency update PR automatically triggers the full test matrix via [.github/workflows/test.yml](), ensuring updates don't break compatibility.

Sources: [.github/dependabot.yml:1-16](), [pyproject.toml:28-42]()

## Version Management

PyFLP uses `setuptools_scm` for automatic versioning based on git tags.

```mermaid
graph LR
    subgraph VersionSource["Version Source"]
        GITTAG["Git Tags<br/>e.g., v1.2.3"]
    end
    
    subgraph SetuptoolsSCM["setuptools_scm"]
        CONFIG["[tool.setuptools_scm]<br/>write_to = pyflp/_version.py"]
        GENERATE["Generate _version.py<br/>at build time"]
    end
    
    subgraph Usage["Version Usage"]
        BUILD["python -m build<br/>reads version"]
        IMPORT["importlib.metadata.version('pyflp')<br/>used in docs/conf.py"]
        GITIGNORE[".gitignore excludes<br/>pyflp/_version.py"]
    end
    
    GITTAG --> SetuptoolsSCM
    SetuptoolsSCM --> GENERATE
    GENERATE --> BUILD
    GENERATE --> IMPORT
    GENERATE -.-> GITIGNORE
```

**Diagram: Version Management Flow**

Configuration in [pyproject.toml:96-97]():

```
[tool.setuptools_scm]
write_to = "pyflp/_version.py"
```

- Version determined from `git describe --tags` output
- Generated file `pyflp/_version.py` excluded from version control ([.gitignore:30]())
- Documentation reads version via `importlib.metadata.version("pyflp")` ([docs/conf.py:35]())
- Tag-based versioning ensures deployment versions match git tags

Sources: [pyproject.toml:96-97](), [.gitignore:30](), [docs/conf.py:35]()

## Integration with Development Tools

The CI/CD pipeline integrates with local development tools configured in [.vscode/]().

### VS Code Tasks

[.vscode/tasks.json]() defines tasks that mirror CI operations:

| Task | Command | Purpose |
|------|---------|---------|
| `coverage: all` | `coverage run -m pytest && coverage combine && coverage report && coverage html` | Generate local coverage report |
| `sphinx: clean run` | `./docs/make.bat clean && ./docs/make.bat html` | Build documentation locally |

**Table: VS Code Development Tasks**

### VS Code Settings

[.vscode/settings.json]() configures development environment to match CI standards:

- **Formatting**: `python.formatting.provider = "black"` ([.vscode/settings.json:9]())
- **Type Checking**: `python.analysis.typeCheckingMode = "strict"` ([.vscode/settings.json:8]())
- **Linting**: `python.linting.mypyEnabled = true` ([.vscode/settings.json:12]())
- **Testing**: `python.testing.pytestEnabled = true` ([.vscode/settings.json:15]())

These settings ensure local development uses the same tools as CI, reducing the chance of CI failures.

Sources: [.vscode/settings.json:1-17](), [.vscode/tasks.json:1-19]()

## Package Building

The publish workflow builds distribution packages using modern Python packaging tools.

```mermaid
graph TB
    subgraph BuildSystem["Build System<br/>[build-system]"]
        REQUIRES["requires:<br/>setuptools>=61.0.0<br/>setuptools_scm[toml]>=6.2"]
        BACKEND["build-backend:<br/>setuptools.build_meta"]
    end
    
    subgraph BuildProcess["Build Process"]
        INSTALL["pip install build twine"]
        BUILD["python -m build<br/>Creates dist/ directory"]
        WHEEL["Builds wheel:<br/>pyflp-X.Y.Z-py3-none-any.whl"]
        SDIST["Builds source dist:<br/>pyflp-X.Y.Z.tar.gz"]
        VALIDATE["twine check dist/*<br/>Validates metadata"]
    end
    
    subgraph Distribution["Distribution"]
        GITHUB["GitHub Release<br/>Attaches dist/*"]
        PYPI["PyPI Upload<br/>pypa/gh-action-pypi-publish"]
    end
    
    BuildSystem --> BuildProcess
    INSTALL --> BUILD
    BUILD --> WHEEL
    BUILD --> SDIST
    WHEEL --> VALIDATE
    SDIST --> VALIDATE
    VALIDATE --> GITHUB
    VALIDATE --> PYPI
```

**Diagram: Package Build and Distribution**

### Build Configuration

[pyproject.toml:1-4]() specifies the build system:

```
[build-system]
requires = ["setuptools>=61.0.0", "setuptools_scm[toml]>=6.2"]
build-backend = "setuptools.build_meta"
```

- **setuptools**: Modern declarative configuration via `pyproject.toml`
- **setuptools_scm**: Automatic versioning from git tags
- **Build Backend**: Standard PEP 517 interface

### Package Metadata

[pyproject.toml:5-34]() defines package metadata used in distribution:

| Field | Value | Source |
|-------|-------|--------|
| `name` | `"pyflp"` | [pyproject.toml:6]() |
| `authors` | `demberto <demberto@protonmail.com>` | [pyproject.toml:7]() |
| `requires-python` | `">=3.8"` | [pyproject.toml:10]() |
| `license` | `GPL-3.0` | [pyproject.toml:27]() |
| `version` | Dynamic (from git tags) | [pyproject.toml:34]() |

The publish workflow validates this metadata with `twine check` before uploading to PyPI.

Sources: [pyproject.toml:1-34](), [.github/workflows/publish.yml:22-35]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yaml](.readthedocs.yaml)
- [docs/contributing.rst](docs/contributing.rst)
- [docs/reference/arrangement/arrangement.rst](docs/reference/arrangement/arrangement.rst)
- [docs/reference/arrangement/index.rst](docs/reference/arrangement/index.rst)
- [docs/reference/arrangement/playlist.rst](docs/reference/arrangement/playlist.rst)
- [docs/reference/arrangement/track.rst](docs/reference/arrangement/track.rst)
- [docs/requirements.txt](docs/requirements.txt)

</details>



This page documents PyFLP's documentation generation system, including Sphinx configuration, custom transformation pipelines, and Read the Docs deployment. For information about contributing documentation content, see [Contributing Code](#5.3). For information about testing strategies, see [Testing Strategy](#5.2).

---

## Overview

PyFLP's documentation system solves a fundamental challenge: Python docstrings are written in **GitHub-Flavored Markdown** (GFM) for IDE compatibility, but **Sphinx** requires **reStructuredText** (RST). The system implements a custom transformation pipeline in `docs/conf.py` that converts Markdown to RST while adding PyFLP-specific enhancements like FL Studio version badges and descriptor type annotations.

The documentation is built using **Sphinx** with multiple extensions and deployed automatically to **Read the Docs** at https://docs.pyflp.org on every commit.

**Sources:** [docs/contributing.rst:152-177](), Diagram 5 from architecture overview

---

## Documentation Sources and Structure

PyFLP documentation is generated from three primary sources:

| Source Type | Location | Purpose |
|-------------|----------|---------|
| **Python Docstrings** | `pyflp/**/*.py` | API documentation extracted via `sphinx.ext.autodoc` |
| **RST Files** | `docs/*.rst`, `docs/reference/**/*.rst` | Structural documentation, user guides, reference pages |
| **Image Assets** | `docs/img/` | Diagrams and screenshots for both light and dark modes |

### Documentation Tree Structure

```mermaid
graph TB
    subgraph "Documentation Root"
        INDEX["docs/index.rst<br/>Main entry point"]
        ARCH["docs/architecture.rst<br/>Architecture guide"]
        CONTRIB["docs/contributing.rst<br/>Contributor guide"]
    end
    
    subgraph "Reference Documentation"
        REFINDEX["docs/reference/index.rst"]
        ARRANGEMENT["docs/reference/arrangement/index.rst"]
        ARRTRACK["docs/reference/arrangement/track.rst"]
        ARRPLAYLIST["docs/reference/arrangement/playlist.rst"]
        ARRARR["docs/reference/arrangement/arrangement.rst"]
    end
    
    subgraph "Auto-Generated from Code"
        PYCODE["pyflp/**/*.py<br/>Python source with docstrings"]
        AUTODOC["sphinx.ext.autodoc<br/>Extracts docstrings"]
    end
    
    INDEX --> ARCH
    INDEX --> CONTRIB
    INDEX --> REFINDEX
    
    REFINDEX --> ARRANGEMENT
    ARRANGEMENT --> ARRTRACK
    ARRANGEMENT --> ARRPLAYLIST
    ARRANGEMENT --> ARRARR
    
    PYCODE --> AUTODOC
    AUTODOC --> REFINDEX
```

**Sources:** [docs/reference/arrangement/index.rst:1-20](), [docs/reference/arrangement/track.rst:1-51](), [docs/reference/arrangement/playlist.rst:1-16](), [docs/reference/arrangement/arrangement.rst:1-15]()

---

## Sphinx Extensions and Dependencies

PyFLP uses a carefully selected set of Sphinx extensions to enable advanced documentation features:

### Core Extensions

| Extension | Version | Purpose |
|-----------|---------|---------|
| `sphinx` | 6.1.3 | Core documentation generator |
| `furo` | 2023.5.20 | Modern, responsive theme with light/dark mode support |
| `m2r2` | 0.3.2 | Markdown to reStructuredText conversion |

### Feature Extensions

| Extension | Purpose |
|-----------|---------|
| `sphinx-copybutton` | Adds copy buttons to code blocks |
| `sphinx-design` | Provides grid layouts and cards (used in track.rst) |
| `sphinx-hoverxref` | Hover tooltips for cross-references |
| `sphinx-toolbox` | Additional utilities for documentation |

### Quality Extensions

| Extension | Purpose |
|-----------|---------|
| `sphinxcontrib-spelling` | Spell-checking for documentation |
| `sphinxcontrib-svgbob` | ASCII art to SVG conversion |

**Sources:** [docs/requirements.txt:1-10]()

---

## Custom Transformation Pipeline

The `docs/conf.py` file implements a five-stage transformation pipeline that processes docstrings before they reach Sphinx's rendering engine. This pipeline runs during the `autodoc-process-docstring` event.

### Transformation Stages

```mermaid
graph LR
    DOCSTRING["Original Markdown<br/>Docstring"]
    
    STAGE1["Stage 1:<br/>Version Badge<br/>Replacement"]
    STAGE2["Stage 2:<br/>Descriptor<br/>Annotations"]
    STAGE3["Stage 3:<br/>Markdown to RST<br/>Conversion"]
    STAGE4["Stage 4:<br/>Signature<br/>Cleanup"]
    STAGE5["Stage 5:<br/>Obsolete ID<br/>Inclusion"]
    
    SPHINX["sphinx.ext.autodoc<br/>Documentation<br/>Generation"]
    
    DOCSTRING --> STAGE1
    STAGE1 --> STAGE2
    STAGE2 --> STAGE3
    STAGE3 --> STAGE4
    STAGE4 --> STAGE5
    STAGE5 --> SPHINX
```

### Stage 1: FL Studio Version Badge Replacement

Replaces text patterns like `*New in FL Studio 20*` with shields.io badges.

**Input:**
```markdown
*New in FL Studio 20*
```

**Output:**
```rst
.. image:: https://img.shields.io/badge/FL%20Studio-20+-5f686d?labelColor=ff7629&style=for-the-badge
```

This transformation makes FL Studio version requirements visually prominent in the rendered documentation.

### Stage 2: Descriptor Type Annotations

Extracts type information from descriptor classes and adds it to the model's `__annotations__` dictionary. This enables proper type hints in the generated documentation.

**Example:** For a model with `EventProp` descriptors, the transformation inspects the descriptor's `_type` attribute and populates `__annotations__` so that autodoc generates proper type signatures.

### Stage 3: Markdown to RST Conversion

Converts GitHub-Flavored Markdown constructs to reStructuredText using the `m2r2` library.

**Key conversions:**
- GFM tables → RST tables
- Markdown image syntax → RST image directives
- Markdown code blocks → RST code blocks
- Inline code → RST inline literals

### Stage 4: Signature Cleanup

Removes erroneous `__init__` method signatures from enum and model classes that don't need them documented.

This prevents autodoc from generating misleading constructor documentation for classes where users shouldn't directly instantiate them.

### Stage 5: Obsolete Event ID Inclusion

Includes "private" (underscore-prefixed) members of `EventEnum` classes in the documentation. These represent obsolete event IDs that may still appear in older FLP files.

**Sources:** [docs/contributing.rst:164-175]()

---

## Sphinx Configuration Components

### Autodoc Configuration

The `sphinx.ext.autodoc` extension extracts documentation from Python source code. PyFLP's configuration:

```python
# Configured in docs/conf.py
extensions = [
    'sphinx.ext.autodoc',
    'sphinx.ext.napoleon',  # Google-style docstrings
    'sphinx.ext.intersphinx',  # Cross-project references
    'm2r2',  # Markdown support
]

autodoc_member_order = 'bysource'  # Preserve source order
autodoc_typehints = 'description'  # Show types in description
```

### Napoleon Extension

The `sphinx.ext.napoleon` extension enables Google-style and NumPy-style docstring parsing. PyFLP uses Google-style docstrings:

```python
def example_function(param1: str, param2: int) -> bool:
    """Brief description.
    
    Args:
        param1: Description of param1
        param2: Description of param2
        
    Returns:
        Description of return value
    """
```

### Furo Theme Configuration

The Furo theme provides a modern, responsive design with built-in light/dark mode support. It's configured in `docs/conf.py`:

```python
html_theme = 'furo'
html_theme_options = {
    # Theme-specific options
}
```

**Sources:** [docs/contributing.rst:155-162]()

---

## Build Process

### Local Documentation Build

To build documentation locally:

```bash
# Install dependencies
pip install -r docs/requirements.txt

# Build HTML documentation
cd docs
sphinx-build -b html . _build/html

# View documentation
# Open _build/html/index.html in browser
```

### Read the Docs Integration

PyFLP uses Read the Docs for automatic documentation deployment. The configuration is defined in `.readthedocs.yaml`:

```mermaid
graph TB
    COMMIT["Git Push/PR<br/>to GitHub"]
    WEBHOOK["Read the Docs<br/>Webhook Trigger"]
    
    subgraph "Build Environment"
        UBUNTU["Ubuntu 22.04<br/>Python 3"]
        INSTALL["Install Dependencies<br/>requirements.txt<br/>docs/requirements.txt"]
        SPHINXBUILD["sphinx-build<br/>-b html<br/>docs docs/_build/html"]
    end
    
    DEPLOY["Deploy to<br/>docs.pyflp.org"]
    
    COMMIT --> WEBHOOK
    WEBHOOK --> UBUNTU
    UBUNTU --> INSTALL
    INSTALL --> SPHINXBUILD
    SPHINXBUILD --> DEPLOY
```

**Configuration breakdown:**

| Setting | Value | Purpose |
|---------|-------|---------|
| `version` | 2 | RTD configuration format version |
| `build.os` | ubuntu-22.04 | Build environment OS |
| `build.tools.python` | "3" | Python version |
| `sphinx.configuration` | docs/conf.py | Sphinx config file path |
| `python.install[0].path` | . | Install PyFLP package (for importlib.version) |
| `python.install[1]` | docs/requirements.txt | Sphinx and extensions |
| `python.install[2]` | requirements.txt | PyFLP runtime dependencies |

**Sources:** [.readthedocs.yaml:1-23]()

---

## Quality Assurance

### Link Checking

Sphinx includes a `linkcheck` builder that validates all external and internal links:

```bash
sphinx-build -b linkcheck docs docs/_build/linkcheck
```

This ensures documentation links remain valid as the project evolves.

### Spell Checking

The `sphinxcontrib-spelling` extension provides spell-checking capabilities:

```bash
sphinx-build -b spelling docs docs/_build/spelling
```

This helps maintain professional documentation quality.

**Sources:** [docs/requirements.txt:8]()

---

## Documentation Best Practices

PyFLP follows specific documentation conventions outlined in the contributor guide:

### Formatting Guidelines

| Guideline | Rationale |
|-----------|-----------|
| **80 columns max** | Improves readability in text editors |
| **Inline links** if used only once | Reduces clutter from reference definitions |
| **Clean text representation** | Should be readable in plain text viewers |
| **Emojis for emphasis** | Conveys meaning visually (✴️, 📖, 🛠, etc.) |
| **Light + dark mode images** | Ensures visibility in both theme modes |

### Sentence Structure

- **Don't start new sentences at line ends** - Makes diffs cleaner and improves readability
- **Use short, clear sentences** - Technical documentation should be precise

### Code Examples

When documenting code:
- Use inline code (single backticks) for class names, function names, and parameters
- Use code blocks for multi-line examples
- Include type hints in examples when relevant

### Visual Elements

The documentation extensively uses Sphinx Design grids for side-by-side layouts, particularly in reference documentation:

```rst
.. grid::

   .. grid-item::

      .. autoclass:: TrackMotion
         :members:

   .. grid-item::
      :child-align: center
      :columns: auto

      .. image:: /img/arrangement/track/motion.png
```

This pattern places API documentation next to relevant screenshots from FL Studio, helping users understand the connection between PyFLP models and FL Studio UI.

**Sources:** [docs/contributing.rst:137-151](), [docs/reference/arrangement/track.rst:9-21]()

---

## Docstring Format

PyFLP uses **GitHub-Flavored Markdown** for all Python docstrings, with the following structure:

### Standard Docstring Template

```python
class ExampleModel:
    """Brief one-line description.
    
    Detailed description that can span multiple paragraphs.
    Can include:
    - Bullet lists
    - **Bold text**
    - `inline code`
    - Tables (converted to RST by m2r2)
    
    *New in FL Studio 20* - Converted to badge by transformation
    """
    
    property_name: PropertyType
    """Property description.
    
    *Read-only* or *Read-write* indicator.
    
    Additional details about property behavior.
    """
```

### Why Markdown in Docstrings?

The choice to use Markdown instead of reStructuredText in docstrings is driven by:

1. **IDE Compatibility**: VS Code and other modern IDEs render Markdown docstrings natively
2. **Developer Familiarity**: Most developers know Markdown better than RST
3. **Easier Maintenance**: Markdown is simpler to write and read in source code
4. **GitHub Preview**: Markdown docstrings render correctly in GitHub's code browser

The custom transformation pipeline bridges the gap between developer convenience (Markdown) and Sphinx requirements (RST).

**Sources:** [docs/contributing.rst:159-177]()

---

## File Structure Reference

```
docs/
├── conf.py                      # Sphinx configuration + transformations
├── index.rst                    # Documentation entry point
├── architecture.rst             # Architecture documentation
├── contributing.rst             # Contributor guide
├── requirements.txt             # Sphinx and extension dependencies
├── img/                         # Image assets
│   ├── arrangement/
│   │   └── track/
│   │       ├── motion.png
│   │       ├── press.png
│   │       └── sync.png
│   └── contributing/
│       ├── pytest.svg
│       └── vscode.svg
└── reference/                   # API reference documentation
    ├── index.rst
    └── arrangement/
        ├── index.rst
        ├── arrangement.rst
        ├── playlist.rst
        └── track.rst
```

The reference documentation follows a hierarchical structure that mirrors PyFLP's module organization, making it easy for users to navigate from high-level concepts to specific API details.

**Sources:** [docs/reference/arrangement/index.rst:1-20](), [docs/reference/arrangement/track.rst:1-51]()

---

## Common Issues and Solutions

### Issue: m2r2 Table Conversion Failures

**Problem:** Complex Markdown tables with special characters may fail conversion.

**Solution:** Use simple table structures in docstrings, or use RST table syntax directly.

### Issue: Badge Rendering in Local Builds

**Problem:** FL Studio version badges require internet connection to render shields.io images.

**Solution:** Badges will show as broken images when building offline; this is expected and doesn't affect functionality.

### Issue: Missing Type Hints

**Problem:** Descriptor properties may not show type information if Stage 2 transformation fails.

**Solution:** Ensure descriptor classes have properly typed `_type` attributes. The transformation pipeline automatically extracts these.

**Sources:** [docs/contributing.rst:164-177]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/architecture.rst](docs/architecture.rst)
- [docs/architecture/flp-format.rst](docs/architecture/flp-format.rst)
- [docs/architecture/how-it-works.rst](docs/architecture/how-it-works.rst)
- [docs/faq.rst](docs/faq.rst)
- [docs/features.rst](docs/features.rst)
- [docs/guides.rst](docs/guides.rst)
- [docs/guides/reversing.rst](docs/guides/reversing.rst)
- [docs/limitations.rst](docs/limitations.rst)
- [docs/reference.rst](docs/reference.rst)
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

</details>



This section provides technical reference documentation for PyFLP's APIs, event types, model classes, known limitations, and frequently asked questions. Use this as a quick lookup guide for specific classes, properties, event IDs, and their behaviors.

**Navigation:**
- For a complete catalog of event types and IDs, see [Event Types Reference](#6.1)
- For detailed API documentation of all model classes, see [Model Classes Reference](#6.2)
- For known limitations and version compatibility information, see [Limitations & Known Issues](#6.3)
- For common questions and troubleshooting, see [FAQ](#6.4)

For architectural details about how these components work together, see [Core Architecture](#3).

## Component Overview

PyFLP's API is organized into three primary layers that work together to provide access to FL Studio project data:

```mermaid
graph TB
    subgraph "Public API"
        PARSE["pyflp.parse()"]
        SAVE["pyflp.save()"]
    end
    
    subgraph "Model Layer - Domain Objects"
        PROJECT["Project"]
        CHANNEL["ChannelRack<br/>Channel, Sampler<br/>Instrument, Layer<br/>Automation"]
        PATTERN["Patterns<br/>Pattern, Note<br/>Controller"]
        ARRANGE["Arrangements<br/>Arrangement, Track<br/>ChannelPLItem, PatternPLItem"]
        MIXER["Mixer<br/>Insert, Slot<br/>InsertEQ"]
        PLUGIN["VSTPlugin<br/>BooBass, FruitKick<br/>Plucked, etc."]
    end
    
    subgraph "Event Layer - Binary Data"
        EVENTIDS["Event IDs<br/>ProjectID, ChannelID<br/>PatternID, ArrangementID<br/>MixerID, PluginID"]
        EVENTTYPES["Event Types<br/>BoolEvent, U8Event<br/>U32Event, StrEventBase<br/>StructEventBase, ListEventBase"]
        EVENTTREE["EventTree<br/>IndexedEvent<br/>Mutable Views"]
    end
    
    PARSE --> PROJECT
    PROJECT --> CHANNEL
    PROJECT --> PATTERN
    PROJECT --> ARRANGE
    PROJECT --> MIXER
    CHANNEL --> PLUGIN
    MIXER --> PLUGIN
    
    CHANNEL -.-> EVENTTREE
    PATTERN -.-> EVENTTREE
    ARRANGE -.-> EVENTTREE
    MIXER -.-> EVENTTREE
    PLUGIN -.-> EVENTTREE
    
    EVENTTREE --> EVENTIDS
    EVENTTREE --> EVENTTYPES
    
    SAVE -.-> EVENTTREE
```

**Diagram: PyFLP Component Hierarchy**

Sources: [pyflp/project.py:144-182](), [pyflp/_events.py:407-602](), [pyflp/channel.py:1-74]()

## Quick Reference Tables

### Core Model Classes

| Model Class | Source File | Primary Purpose | Key Properties |
|-------------|-------------|-----------------|----------------|
| `Project` | [pyflp/project.py:144-485]() | Top-level project container | `tempo`, `ppq`, `version`, `title` |
| `ChannelRack` | [pyflp/channel.py:1409-1520]() | Channel collection and rack properties | `channels`, `height`, `swing` |
| `Channel` | [pyflp/channel.py:1083-1360]() | Individual channel (base class) | `name`, `color`, `iid`, `enabled` |
| `Sampler` | [pyflp/channel.py:1171-1277]() | Audio sampler channel | `sample_path`, `fx`, `envelopes` |
| `Instrument` | [pyflp/channel.py:1279-1313]() | Plugin instrument channel | `plugin`, `arp`, `polyphony` |
| `Pattern` | [pyflp/pattern.py:234-315]() | MIDI pattern container | `notes`, `controllers`, `length` |
| `Arrangement` | [pyflp/arrangement.py:344-400]() | Playlist arrangement | `tracks`, `timemarkers`, `name` |
| `Mixer` | [pyflp/mixer.py:560-640]() | Mixer with inserts | `inserts`, `max_inserts`, `max_slots` |
| `Insert` | [pyflp/mixer.py:375-552]() | Mixer track/insert | `slots`, `eq`, `volume`, `pan` |

Sources: [pyflp/project.py:144-485](), [pyflp/channel.py:1-1520](), [pyflp/pattern.py:1-361](), [pyflp/arrangement.py:1-549](), [pyflp/mixer.py:1-640]()

### Event ID Enums

| Enum Class | Source File | Domain | Example Members |
|------------|-------------|--------|-----------------|
| `ProjectID` | [pyflp/project.py:114-136]() | Project-wide properties | `Tempo`, `Title`, `FLVersion`, `Licensee` |
| `ChannelID` | [pyflp/channel.py:315-375]() | Channel properties | `IsEnabled`, `SamplePath`, `Levels`, `Parameters` |
| `PatternID` | [pyflp/pattern.py:95-108]() | Pattern data | `Notes`, `Controllers`, `Length`, `Color` |
| `ArrangementID` | [pyflp/arrangement.py:163-168]() | Arrangement data | `Playlist`, `Name`, `New` |
| `MixerID` | [pyflp/mixer.py:164-167]() | Mixer properties | `Params` (MixerParamsEvent) |
| `InsertID` | [pyflp/mixer.py:153-161]() | Mixer insert properties | `Color`, `Name`, `Routing`, `Flags` |
| `PluginID` | [pyflp/plugin.py:328-340]() | Plugin data | `Data`, `Wrapper`, `Name`, `InternalName` |

Sources: [pyflp/project.py:114-136](), [pyflp/channel.py:315-375](), [pyflp/pattern.py:95-108](), [pyflp/arrangement.py:163-168](), [pyflp/mixer.py:153-167](), [pyflp/plugin.py:328-340]()

### Event Type Classes

| Event Type | Source File | ID Range | Data Size | Purpose |
|------------|-------------|----------|-----------|---------|
| `BoolEvent` | [pyflp/_events.py:185-188]() | 0-63 | 1 byte | Boolean flags |
| `U8Event` | [pyflp/_events.py:197-201]() | 0-63 | 1 byte | Unsigned 8-bit integers |
| `I8Event` | [pyflp/_events.py:191-194]() | 0-63 | 1 byte | Signed 8-bit integers |
| `U16Event` | [pyflp/_events.py:227-230]() | 64-127 | 2 bytes | Unsigned 16-bit integers |
| `I16Event` | [pyflp/_events.py:221-224]() | 64-127 | 2 bytes | Signed 16-bit integers |
| `U32Event` | [pyflp/_events.py:264-267]() | 128-191 | 4 bytes | Unsigned 32-bit integers |
| `I32Event` | [pyflp/_events.py:257-260]() | 128-191 | 4 bytes | Signed 32-bit integers |
| `F32Event` | [pyflp/_events.py:251-254]() | 128-191 | 4 bytes | 32-bit floats |
| `AsciiEvent` | [pyflp/_events.py:306-315]() | 192-207 | Variable | ASCII strings |
| `UnicodeEvent` | [pyflp/_events.py:317-326]() | 192-207 | Variable | UTF-16 strings |
| `StructEventBase` | [pyflp/_events.py:328-347]() | 192-255 | Variable | Fixed structured data |
| `ListEventBase` | [pyflp/_events.py:349-379]() | 192-255 | Variable | Array of structures |

Sources: [pyflp/_events.py:185-379]()

## Descriptor System

PyFLP uses Python descriptors to bridge model properties to event data. Understanding these is key to extending PyFLP:

```mermaid
graph LR
    subgraph "Descriptor Types"
        EVENTPROP["EventProp<br/>Direct event value access"]
        STRUCTPROP["StructProp<br/>Struct field access"]
        FLAGPROP["FlagProp<br/>Enum flag bit checking"]
        NESTEDPROP["NestedProp<br/>Creates child model"]
        PLUGINPROP["PluginProp<br/>Dynamic type resolution"]
    end
    
    subgraph "Model Class"
        MODEL["Channel"]
        PROP1["name: EventProp"]
        PROP2["enabled: FlagProp"]
        PROP3["pan: StructProp"]
        MODEL --> PROP1
        MODEL --> PROP2
        MODEL --> PROP3
    end
    
    subgraph "EventTree"
        TREE["EventTree"]
        EVENT1["StrEvent: 'Piano'"]
        EVENT2["U32Event: flags=0x08"]
        EVENT3["LevelsEvent: pan=0"]
        TREE --> EVENT1
        TREE --> EVENT2
        TREE --> EVENT3
    end
    
    EVENTPROP --> PROP1
    FLAGPROP --> PROP2
    STRUCTPROP --> PROP3
    
    PROP1 -.-> EVENT1
    PROP2 -.-> EVENT2
    PROP3 -.-> EVENT3
```

**Diagram: Descriptor-to-Event Data Flow**

Sources: [pyflp/_descriptors.py:1-226](), [pyflp/channel.py:1083-1360]()

### Descriptor Class Reference

| Descriptor | Source File | Use Case | Read/Write |
|------------|-------------|----------|------------|
| `EventProp` | [pyflp/_descriptors.py:192-200]() | Fixed-size or string events | Read/Write |
| `StructProp` | [pyflp/_descriptors.py:214-226]() | Fields within StructEventBase | Read/Write |
| `FlagProp` | [pyflp/_descriptors.py:121-170]() | Individual bits in flag fields | Read/Write |
| `NestedProp` | [pyflp/_descriptors.py:202-212]() | Creating child model instances | Read-only |
| `KWProp` | [pyflp/_descriptors.py:172-190]() | Constructor keyword arguments | Read/Write |
| `PluginProp` | [pyflp/plugin.py:415-448]() | Dynamic plugin type resolution | Read/Write |

Sources: [pyflp/_descriptors.py:55-226](), [pyflp/plugin.py:415-448]()

## Model Collection Pattern

Many models act as collections, implementing iteration and indexing protocols:

```mermaid
graph TB
    subgraph "Collection Models"
        ARRANGEMENTS["Arrangements"]
        PATTERNS["Patterns"]
        CHANNELRACK["ChannelRack"]
        MIXER["Mixer"]
        INSERT["Insert"]
    end
    
    subgraph "Item Models"
        ARRANGEMENT["Arrangement"]
        PATTERN["Pattern"]
        CHANNEL["Channel"]
        INSERT_ITEM["Insert"]
        SLOT["Slot"]
    end
    
    subgraph "Iteration Protocol"
        ITER["__iter__()"]
        GETITEM["__getitem__(i: int | str | slice)"]
        LEN["__len__()"]
    end
    
    ARRANGEMENTS -->|"yields"| ARRANGEMENT
    PATTERNS -->|"yields"| PATTERN
    CHANNELRACK -->|"yields"| CHANNEL
    MIXER -->|"yields"| INSERT_ITEM
    INSERT -->|"yields"| SLOT
    
    ARRANGEMENTS --> ITER
    ARRANGEMENTS --> GETITEM
    ARRANGEMENTS --> LEN
    
    PATTERNS --> ITER
    PATTERNS --> GETITEM
    PATTERNS --> LEN
```

**Diagram: ModelCollection Protocol**

Sources: [pyflp/_models.py:89-118](), [pyflp/arrangement.py:428-549](), [pyflp/pattern.py:317-361]()

### Collection Access Patterns

All collection models support three access patterns:

1. **Iteration**: `for item in collection: ...`
2. **Index access**: `collection[0]` or `collection[-1]`
3. **Name access**: `collection["Item Name"]`
4. **Slice access**: `collection[0:5]`

Example implementations:
- `Arrangements.__iter__()` at [pyflp/arrangement.py:458-479]()
- `Patterns.__getitem__()` at [pyflp/pattern.py:323-336]()
- `ChannelRack.__getitem__()` at [pyflp/channel.py:1448-1467]()

Sources: [pyflp/_models.py:89-118](), [pyflp/arrangement.py:428-549](), [pyflp/pattern.py:317-361](), [pyflp/channel.py:1409-1520]()

## Event ID Organization

Event IDs are organized into ranges based on their data size and purpose:

```mermaid
graph TB
    subgraph "ID Ranges by Size"
        BYTE["0-63: BYTE<br/>1 byte data"]
        WORD["64-127: WORD<br/>2 byte data"]
        DWORD["128-191: DWORD<br/>4 byte data"]
        TEXT["192-207: TEXT<br/>Variable length strings"]
        DATA["208-255: DATA<br/>Variable length structs"]
    end
    
    subgraph "Domain-Specific IDs"
        PROJECTID["ProjectID<br/>Project-wide settings"]
        CHANNELID["ChannelID<br/>Per-channel properties"]
        PATTERNID["PatternID<br/>Pattern data"]
        MIXERID["MixerID<br/>Mixer data"]
        PLUGINID["PluginID<br/>Plugin data"]
    end
    
    BYTE --> PROJECTID
    WORD --> CHANNELID
    DWORD --> PATTERNID
    TEXT --> MIXERID
    DATA --> PLUGINID
    
    PROJECTID -.->|"example"| PROJ_TEMPO["ProjectID.Tempo<br/>DWORD + 28"]
    CHANNELID -.->|"example"| CHAN_NAME["ChannelID._Name<br/>TEXT"]
    PATTERNID -.->|"example"| PAT_NOTES["PatternID.Notes<br/>DATA + 16"]
```

**Diagram: Event ID Organization and Examples**

Sources: [pyflp/_events.py:41-50](), [pyflp/project.py:114-136](), [pyflp/channel.py:315-375]()

## Common Property Types

Understanding the common property types helps navigate the API:

| Property Type | Python Type | Example Properties | FL Studio UI |
|---------------|-------------|-------------------|--------------|
| Boolean flags | `bool` | `Channel.enabled`, `Insert.locked` | Checkboxes, switches |
| Color values | `RGBA` | `Channel.color`, `Track.color` | Color pickers |
| Integer ranges | `int` | `Insert.volume`, `Channel.pan` | Knobs, faders |
| Enumerations | `Enum` | `ChannelType`, `TrackMotion` | Dropdown menus |
| File paths | `pathlib.Path` | `Sampler.sample_path` | File browsers |
| Tempo-synced | `int` (PPQ units) | `Pattern.length`, `Note.position` | Time-based controls |
| Nested models | Model class | `Insert.eq`, `Channel.delay` | Expandable sections |

Sources: [pyflp/types.py:1-89](), [pyflp/channel.py:1-1520](), [pyflp/mixer.py:1-640]()

## Version Compatibility

PyFLP supports FL Studio versions from early releases to the latest:

| FL Version | Format Changes | PyFLP Support |
|------------|----------------|---------------|
| 1.x - 2.x | Basic event system | ✓ Partial (limited testing) |
| 3.x - 11.x | UTF-16 strings (11.5+) | ✓ Full support |
| 12.x - 20.x | Multiple arrangements (12.9.1+) | ✓ Full support |
| 21.x | New playlist format | ✓ Full support |

Version detection occurs via:
- `Project.version` property at [pyflp/project.py:313-335]()
- `ProjectID.FLVersion` event at [pyflp/project.py:131]()

Sources: [pyflp/project.py:114-136](), [pyflp/project.py:313-335](), [CHANGELOG.md:1-721]()

## Performance Considerations

Key performance characteristics:

1. **Lazy Evaluation**: Model properties are only validated when accessed, not during parsing
2. **Non-Thread-Safe**: Uses `sortedcontainers.SortedList` which is not thread-safe
3. **Memory Efficient**: Subtrees share event references with parent trees
4. **Parse Speed**: Typical projects parse in <1 second on modern hardware

For detailed limitations, see [Limitations & Known Issues](#6.3).

Sources: [pyflp/_events.py:407-602](), [docs/limitations.rst:1-84]()

## Common Patterns

### Accessing Model Properties

```python
# Direct property access
project.tempo = 140
channel.name = "Bass"

# Nested model access  
channel.delay.feedback = 12800
insert.eq.low.gain = 200

# Collection iteration
for pattern in project.patterns:
    print(pattern.name, len(list(pattern.notes)))
```

### Event Tree Operations

```python
# Check if event exists
if ChannelID.SamplePath in channel.events:
    path = channel.events.first(ChannelID.SamplePath).value

# Count occurrences
num_channels = project.events.count(ChannelID.IsEnabled)

# Filter events
subtree = project.events.subtree(lambda e: e.id == PatternID.Notes)
```

Sources: [pyflp/_events.py:407-602](), [pyflp/_models.py:73-83]()

## Related Sections

- [Event Types Reference](#6.1) - Complete event type and ID catalog
- [Model Classes Reference](#6.2) - Detailed API documentation for all models
- [Limitations & Known Issues](#6.3) - Known limitations and workarounds
- [FAQ](#6.4) - Common questions and troubleshooting

Sources: [docs/reference.rst:1-22](), [docs/limitations.rst:1-84](), [docs/faq.rst:1-77]()

---

# Page: Event Types Reference

# Event Types Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/architecture.rst](docs/architecture.rst)
- [docs/architecture/flp-format.rst](docs/architecture/flp-format.rst)
- [docs/architecture/how-it-works.rst](docs/architecture/how-it-works.rst)
- [docs/features.rst](docs/features.rst)
- [docs/guides.rst](docs/guides.rst)
- [docs/guides/reversing.rst](docs/guides/reversing.rst)
- [docs/limitations.rst](docs/limitations.rst)
- [docs/reference.rst](docs/reference.rst)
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
- [tests/assets/FL 20.8.4.flp](tests/assets/FL 20.8.4.flp)
- [tests/test_arrangement.py](tests/test_arrangement.py)
- [tests/test_channel.py](tests/test_channel.py)
- [tests/test_events.py](tests/test_events.py)
- [tests/test_mixer.py](tests/test_mixer.py)
- [tests/test_pattern.py](tests/test_pattern.py)
- [tests/test_project.py](tests/test_project.py)

</details>



This page provides a complete technical catalog of event types used throughout PyFLP's binary parsing system. Events are the fundamental units of data in FL Studio's `.flp` file format, each identified by an ID and containing typed data.

**Scope**: This reference covers event type classes, ID range conventions, and EventEnum declarations. For information about the EventTree container and how events are organized, see [Core Architecture](#3). For model classes that use these events, see [Model Classes Reference](#6.2).

## Overview

Events in PyFLP represent individual chunks of data parsed from FLP files. Each event consists of:
- An **Event ID** (0-255): Determines the event type and data size
- **Data**: The actual payload, which can be fixed-size (1-4 bytes) or variable-length (strings, structs, lists)

The event ID range determines how data is encoded:
- **0-63**: 1 byte of data (no length prefix)
- **64-127**: 2 bytes of data (no length prefix)  
- **128-191**: 4 bytes of data (no length prefix)
- **192-255**: Variable-length data (VarInt length prefix)

**Sources**: [pyflp/_events.py:41-50]()

## Event ID Range System

```mermaid
graph TB
    subgraph "Event ID Space (0-255)"
        BYTE["BYTE (0-63)<br/>1 byte fixed"]
        WORD["WORD (64-127)<br/>2 bytes fixed"]
        DWORD["DWORD (128-191)<br/>4 bytes fixed"]
        TEXT["TEXT (192-207)<br/>Variable string"]
        DATA["DATA (208-255)<br/>Variable struct/list"]
    end
    
    subgraph "Fixed-Size Events"
        BYTE --> ByteEventBase
        WORD --> WordEventBase
        DWORD --> DWordEventBase
    end
    
    subgraph "Variable-Length Events"
        TEXT --> StrEventBase
        DATA --> StructEventBase
        DATA --> ListEventBase
    end
    
    ByteEventBase --> U8["U8Event<br/>BoolEvent<br/>I8Event"]
    WordEventBase --> U16["U16Event<br/>I16Event"]
    DWordEventBase --> U32["U32Event<br/>I32Event<br/>F32Event<br/>U16TupleEvent<br/>ColorEvent"]
    StrEventBase --> STR["AsciiEvent<br/>UnicodeEvent"]
    
    style BYTE fill:#f9f9f9
    style WORD fill:#f9f9f9
    style DWORD fill:#f9f9f9
    style TEXT fill:#f9f9f9
    style DATA fill:#f9f9f9
```

**Diagram**: Event ID ranges and their corresponding base classes

The constants defining these ranges are:

| Constant | Value | Range | Description |
|----------|-------|-------|-------------|
| `BYTE` | 0 | 0-63 | Single byte events |
| `WORD` | 64 | 64-127 | Two-byte events |
| `DWORD` | 128 | 128-191 | Four-byte events |
| `TEXT` | 192 | 192-207 | String events |
| `DATA` | 208 | 208-255 | Structured/list events |

**Sources**: [pyflp/_events.py:41-50]()

## Base Event Classes

### EventBase[T]

The generic abstract base class for all events. All concrete event types inherit from this.

**Key attributes**:
- `id`: EventEnum - The event's identifier
- `value`: T - The parsed data value
- `STRUCT`: construct.Construct - Parser/builder for the data
- `ALLOWED_IDS`: Sequence[int] - Valid ID range for this event type

**Key methods**:
- `__init__(id, data, **kwds)`: Parse data into value
- `__bytes__()`: Serialize event back to bytes
- `size`: Property returning serialized size in bytes

**Sources**: [pyflp/_events.py:102-162]()

### Fixed-Size Event Bases

#### ByteEventBase[T]

Base for 1-byte events. Valid IDs: 0-63.

**Concrete implementations**:
- `BoolEvent`: Stores a boolean flag (`STRUCT = c.Flag`)
- `I8Event`: Signed 8-bit integer (`STRUCT = c.Int8sl`)
- `U8Event`: Unsigned 8-bit integer (`STRUCT = c.Int8ul`)

**Sources**: [pyflp/_events.py:167-201]()

#### WordEventBase

Base for 2-byte events. Valid IDs: 64-127.

**Concrete implementations**:
- `I16Event`: Signed 16-bit integer (`STRUCT = c.Int16sl`)
- `U16Event`: Unsigned 16-bit integer (`STRUCT = c.Int16ul`)

**Sources**: [pyflp/_events.py:203-230]()

#### DWordEventBase[T]

Base for 4-byte events. Valid IDs: 128-191.

**Concrete implementations**:
- `F32Event`: 32-bit float (`STRUCT = c.Float32l`)
- `I32Event`: Signed 32-bit integer (`STRUCT = c.Int32sl`)
- `U32Event`: Unsigned 32-bit integer (`STRUCT = c.Int32ul`)
- `U16TupleEvent`: Tuple of two 16-bit unsigned integers
- `ColorEvent`: RGBA color stored as 4 bytes

**Sources**: [pyflp/_events.py:233-286]()

### Variable-Length Event Bases

#### StrEventBase

Base for string events. Valid IDs: 192-207 (plus special IDs in `NEW_TEXT_IDS`).

**Concrete implementations**:
- `AsciiEvent`: ASCII-encoded string with null terminator
- `UnicodeEvent`: UTF-16-LE encoded string with null terminator

String encoding depends on FL Studio version (determined during parsing):
- FL Studio < 11.5: ASCII
- FL Studio >= 11.5: UTF-16-LE

**Sources**: [pyflp/_events.py:289-326](), [pyflp/_events.py:46-50]()

#### StructEventBase

Base for fixed-size structured data events. These contain collections of POD types (int, bool, float) but not strings.

**Key features**:
- Implements dict-like interface (`__getitem__`, `__setitem__`)
- `data` attribute holds parsed container
- Size determined by event data length and FL version
- Each subclass defines its own `STRUCT` using `construct` library

**Examples of StructEventBase subclasses**:
- `DelayEvent`: Echo delay parameters
- `EnvelopeLFOEvent`: PAHDSR envelope settings
- `ParametersEvent`: Various channel parameters
- `TrackEvent`: Playlist track properties
- `WrapperEvent`: Plugin wrapper settings
- `VSTPluginEvent`: VST plugin data with nested sub-events

**Sources**: [pyflp/_events.py:328-347](), [pyflp/channel.py:122-130](), [pyflp/channel.py:150-169](), [pyflp/arrangement.py:131-149](), [pyflp/plugin.py:212-223](), [pyflp/plugin.py:270-325]()

#### ListEventBase

Base for arrays of structured data. Contains multiple instances of the same struct.

**Key features**:
- Implements list-like interface (inherits from `AnyList`)
- `STRUCT`: Typically `c.GreedyRange(c.Struct(...))`
- `SIZES`: Manual size overrides when struct size is ambiguous
- `data` attribute holds parsed list container
- `_struct_size`: Calculated size of each struct element

**Examples of ListEventBase subclasses**:
- `ControllerEvent`: Pattern controller automation points
- `NotesEvent`: MIDI notes in a pattern
- `PlaylistEvent`: Playlist items on arrangement tracks
- `MixerParamsEvent`: Mixer insert/slot parameters
- `InsertRoutingEvent`: Insert routing flags

**Sources**: [pyflp/_events.py:349-379](), [pyflp/pattern.py:49-60](), [pyflp/pattern.py:67-85](), [pyflp/arrangement.py:70-91](), [pyflp/mixer.py:125-150]()

## Special Event Types

### UnknownDataEvent

Placeholder for events whose structure is not yet understood. Simply stores raw bytes.

```python
STRUCT = c.GreedyBytes
```

Used as `NativePluginEvent` alias for unimplemented native plugin data events.

**Sources**: [pyflp/_events.py:381-384](), [pyflp/plugin.py:191-192]()

### ColorEvent

Specialized 4-byte event for RGBA colors. Converts between bytes and `RGBA` type.

```python
STRUCT = c.ExprAdapter(
    c.Bytes(4),
    lambda obj, *_: RGBA.from_bytes(obj),
    lambda obj, *_: bytes(obj),
)
```

**Sources**: [pyflp/_events.py:279-286]()

### U16TupleEvent

4-byte event storing two 16-bit unsigned integers as a tuple.

**Sources**: [pyflp/_events.py:269-276]()

## EventEnum System

```mermaid
graph TB
    EventEnum["EventEnum<br/>(int, enum.Enum)"]
    
    subgraph "Domain-Specific Enums"
        ProjectID["ProjectID<br/>Project-level events"]
        ChannelID["ChannelID<br/>Channel rack events"]
        PatternID["PatternID<br/>Pattern events"]
        MixerID["MixerID<br/>Mixer events"]
        InsertID["InsertID<br/>Insert events"]
        SlotID["SlotID<br/>Slot events"]
        ArrangementID["ArrangementID<br/>Arrangement events"]
        TrackID["TrackID<br/>Track events"]
        PluginID["PluginID<br/>Plugin events"]
    end
    
    EventEnum --> ProjectID
    EventEnum --> ChannelID
    EventEnum --> PatternID
    EventEnum --> MixerID
    EventEnum --> InsertID
    EventEnum --> SlotID
    EventEnum --> ArrangementID
    EventEnum --> TrackID
    EventEnum --> PluginID
    
    ProjectID -.-> |"e.g. Tempo, Title"| U32Event
    ChannelID -.-> |"e.g. Volume, Pan"| U16Event
    PatternID -.-> |"e.g. Notes, Controllers"| ListEventBase
    InsertID -.-> |"e.g. Flags, Routing"| StructEventBase
```

**Diagram**: EventEnum hierarchy across PyFLP subsystems

`EventEnum` is a specialized enum where each member stores both an ID (int) and an associated event type class. It uses a custom metaclass to support dynamic member creation for unknown IDs.

**Key features**:
- Members defined as `ID_NAME = (id_value, EventType)` tuples
- `_missing_` method creates pseudo-members for unknown IDs (0-255 range)
- Subclass checking finds correct enum for any given ID
- Names prefixed with `_` indicate deprecated/obsolete events

**Sources**: [pyflp/_events.py:53-100]()

## EventEnum Declarations by Subsystem

### Project-Level Events (ProjectID)

| Event Name | ID | Type | Description |
|------------|----|----- |-------------|
| `LoopActive` | 9 | BoolEvent | Loop mode enabled |
| `ShowInfo` | 10 | BoolEvent | Show info window |
| `PanLaw` | 23 | U8Event | Pan law setting |
| `Licensed` | 28 | BoolEvent | Licensed version flag |
| `Pitch` | WORD+16 | I16Event | Main pitch |
| `Tempo` | DWORD+28 | U32Event | Tempo in milliseconds |
| `FLBuild` | DWORD+31 | U32Event | FL Studio build number |
| `Title` | TEXT+2 | - | Project title |
| `Comments` | TEXT+3 | - | Project comments |
| `FLVersion` | TEXT+7 | AsciiEvent | FL Studio version string |
| `Timestamp` | DATA+29 | TimestampEvent | Creation date & time spent |

**Sources**: [pyflp/project.py:114-136]()

### Channel Events (ChannelID)

| Event Name | ID | Type | Description |
|------------|----|----- |-------------|
| `IsEnabled` | 0 | BoolEvent | Channel enabled flag |
| `Zipped` | 15 | BoolEvent | Sample compressed |
| `PingPongLoop` | 20 | BoolEvent | Ping pong loop mode |
| `Type` | 21 | U8Event | Channel type marker |
| `RoutedTo` | 22 | I8Event | Insert routing |
| `IsLocked` | 32 | BoolEvent | Channel locked |
| `New` | WORD | U16Event | New channel marker |
| `Cutoff` | WORD+7 | U16Event | Filter cutoff |
| `Preamp` | WORD+10 | U16Event | Preamp gain |
| `FadeOut` | WORD+11 | U16Event | Fade out time |
| `Resonance` | WORD+19 | U16Event | Filter resonance |
| `StereoDelay` | WORD+21 | U16Event | Stereo delay |
| `Swing` | WORD+33 | U16Event | Swing amount |
| `RingMod` | DWORD+3 | U16TupleEvent | Ring modulation |
| `CutGroup` | DWORD+4 | U16TupleEvent | Cut group settings |
| `RootNote` | DWORD+7 | U32Event | Root note |
| `Reverb` | DWORD+11 | U32Event | Reverb settings |
| `FineTune` | DWORD+14 | I32Event | Fine tuning |
| `SamplerFlags` | DWORD+15 | U32Event | Sampler flags |
| `LayerFlags` | DWORD+16 | U32Event | Layer flags |
| `GroupNum` | DWORD+17 | I32Event | Display group |
| `SamplePath` | TEXT+4 | - | Sample file path |
| `Delay` | DATA+1 | DelayEvent | Echo delay settings |
| `Parameters` | DATA+7 | ParametersEvent | Various parameters |
| `EnvelopeLFO` | DATA+10 | EnvelopeLFOEvent | Envelope/LFO settings |
| `Levels` | DATA+11 | LevelsEvent | Pan/volume/pitch |
| `Polyphony` | DATA+13 | PolyphonyEvent | Polyphony settings |
| `Tracking` | DATA+20 | TrackEvent | Key tracking |
| `LevelAdjusts` | DATA+21 | LevelAdjustsEvent | Level adjustments |
| `Automation` | DATA+26 | AutomationEvent | Automation points |

**Sources**: [pyflp/channel.py:315-375]()

### Pattern Events (PatternID)

| Event Name | ID | Type | Description |
|------------|----|----- |-------------|
| `Looped` | 26 | BoolEvent | Live loop mode |
| `New` | WORD+1 | U16Event | Pattern index |
| `Color` | DWORD+22 | ColorEvent | Pattern color |
| `Name` | TEXT+1 | - | Pattern name |
| `Length` | DWORD+36 | U32Event | Pattern length |
| `Controllers` | DATA+15 | ControllerEvent | Parameter automation |
| `Notes` | DATA+16 | NotesEvent | MIDI notes |

**Sources**: [pyflp/pattern.py:95-108]()

### Mixer Events

#### MixerID

| Event Name | ID | Type | Description |
|------------|----|----- |-------------|
| `APDC` | 29 | - | Automatic PDC |
| `Params` | DATA+17 | MixerParamsEvent | All mixer parameters |

**Sources**: [pyflp/mixer.py:164-166]()

#### InsertID

| Event Name | ID | Type | Description |
|------------|----|----- |-------------|
| `Icon` | WORD+31 | I16Event | Insert icon |
| `Output` | DWORD+19 | I32Event | Output routing |
| `Color` | DWORD+21 | ColorEvent | Insert color |
| `Input` | DWORD+26 | I32Event | Input routing |
| `Name` | TEXT+12 | - | Insert name |
| `Routing` | DATA+27 | InsertRoutingEvent | Routing flags |
| `Flags` | DATA+28 | InsertFlagsEvent | Various flags |

**Sources**: [pyflp/mixer.py:153-160]()

#### SlotID

| Event Name | ID | Type | Description |
|------------|----|----- |-------------|
| `Index` | WORD+34 | U16Event | Slot index |

**Sources**: [pyflp/mixer.py:170-171]()

### Arrangement Events

#### ArrangementsID

| Event Name | ID | Type | Description |
|------------|----|----- |-------------|
| `TimeSigNum` | 17 | U8Event | Time signature numerator |
| `TimeSigBeat` | 18 | U8Event | Time signature denominator |
| `Current` | WORD+36 | U16Event | Current arrangement |
| `_LoopPos` | DWORD+24 | U16TupleEvent | Loop position (deprecated) |
| `PLSelection` | DATA+9 | PLSelectionEvent | Playlist selection |

**Sources**: [pyflp/arrangement.py:153-160]()

#### ArrangementID

| Event Name | ID | Type | Description |
|------------|----|----- |-------------|
| `New` | WORD+35 | U16Event | Arrangement index |
| `Name` | TEXT+49 | - | Arrangement name |
| `Playlist` | DATA+25 | PlaylistEvent | Playlist items |

**Sources**: [pyflp/arrangement.py:163-167]()

#### TrackID

| Event Name | ID | Type | Description |
|------------|----|----- |-------------|
| `Name` | TEXT+47 | - | Track name |
| `Data` | DATA+30 | TrackEvent | Track properties |

**Sources**: [pyflp/arrangement.py:171-173]()

### Plugin Events (PluginID)

Shared between channels and mixer slots:

| Event Name | ID | Type | Description |
|------------|----|----- |-------------|
| `Color` | DWORD | ColorEvent | Plugin color |
| `Icon` | DWORD+27 | U32Event | Plugin icon |
| `InternalName` | TEXT+9 | - | Internal plugin name |
| `Name` | TEXT+11 | - | User-given name |
| `Wrapper` | DATA+4 | WrapperEvent | Wrapper settings |
| `Data` | DATA+5 | (varies) | Plugin-specific data |

The `Data` event type is determined at parse time based on `InternalName`:
- "Fruity Wrapper" → `VSTPluginEvent`
- Native plugin names → Specific StructEventBase subclasses (e.g., `BooBassEvent`, `PluckedEvent`)
- Unknown → `UnknownDataEvent`

**Sources**: [pyflp/plugin.py:328-340]()

## Event Serialization Format

```mermaid
graph LR
    subgraph "Fixed-Size Events (ID 0-191)"
        FID[ID byte]
        FDATA[Data<br/>1, 2, or 4 bytes]
        FID --> FDATA
    end
    
    subgraph "Variable-Length Events (ID 192-255)"
        VID[ID byte]
        VLEN[VarInt length]
        VDATA[Data<br/>N bytes]
        VID --> VLEN
        VLEN --> VDATA
    end
```

**Diagram**: Binary serialization format for events

### Fixed-Size Events

Format: `[ID:1 byte][Data:1/2/4 bytes]`

The data size is implied by the ID range:
- ID 0-63: 1 byte follows
- ID 64-127: 2 bytes follow
- ID 128-191: 4 bytes follow

### Variable-Length Events

Format: `[ID:1 byte][Length:VarInt][Data:N bytes]`

The length is encoded as a VarInt (variable-length integer) using construct's `VarInt` type. This allows efficient encoding of any data size.

**Sources**: [pyflp/_events.py:137-145]()

## IndexedEvent and EventTree

While not event types per se, these are critical to understanding how events are organized:

### IndexedEvent

A wrapper that associates an event with its root index (position in the original file):

```python
@dataclass(order=True)
class IndexedEvent:
    r: int              # Root index
    e: AnyEvent         # The event
```

Used by EventTree to maintain event ordering and enable efficient insertion/deletion.

**Sources**: [pyflp/_events.py:387-393]()

### EventTree

A sorted container for IndexedEvent instances that provides mutable views with parent-child relationships. Events are stored in a `SortedList` by root index.

**Key operations**:
- `first(id)`: Get first event with given ID
- `get(*ids)`: Iterate events matching IDs
- `group(*ids)`: Create subtrees grouping events by ID
- `divide(separator, *ids)`: Split into subtrees at separator events
- `subtree(select)`: Create filtered view
- `insert(pos, event)`: Insert event (updates all parents)
- `pop(id, pos)`: Remove event (updates all parents)

**Sources**: [pyflp/_events.py:407-602]()

## Usage Patterns

### EventEnum Member Definition

```python
class MyID(EventEnum):
    SimpleValue = (10, U8Event)           # ID 10, single byte
    ComplexValue = (DWORD + 5, U32Event)  # ID 133, four bytes
    TextValue = TEXT + 2                  # ID 194, string (no type)
    StructValue = (DATA + 10, MyEvent)    # ID 218, structured data
```

### Creating Events

```python
# Fixed-size event
tempo_event = U32Event(EventEnum(DWORD + 28), b'\x10\x0e\x00\x00')

# String event (encoding determined by version)
name_event = UnicodeEvent(EventEnum(TEXT + 1), b'N\x00a\x00m\x00e\x00\x00\x00')

# Structured event
params_event = ParametersEvent(EventEnum(DATA + 7), param_bytes)
```

### Accessing Event Data

```python
# Get value directly
value = event.value

# For StructEventBase, dict-like access
cutoff = params_event["fx"]["cutoff"]
params_event["fx"]["cutoff"] = 128

# For ListEventBase, list-like access
first_note = notes_event[0]
notes_event[0]["velocity"] = 100
```

**Sources**: [pyflp/_events.py:102-162](), [pyflp/_events.py:328-379]()

---

This reference covers all event types and ID conventions in PyFLP. For information about how models use these events to provide high-level interfaces, see [Model Classes Reference](#6.2). For the EventTree container architecture, see [Event System & EventTree](#3.1).

---

# Page: Model Classes Reference

# Model Classes Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/reference/controllers.rst](docs/reference/controllers.rst)
- [docs/reference/exceptions.rst](docs/reference/exceptions.rst)
- [docs/reference/project.rst](docs/reference/project.rst)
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
- [tests/assets/FL 20.8.4.flp](tests/assets/FL 20.8.4.flp)
- [tests/assets/plugins/fruity-blood-overdrive.fst](tests/assets/plugins/fruity-blood-overdrive.fst)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_arrangement.py](tests/test_arrangement.py)
- [tests/test_channel.py](tests/test_channel.py)
- [tests/test_events.py](tests/test_events.py)
- [tests/test_mixer.py](tests/test_mixer.py)
- [tests/test_pattern.py](tests/test_pattern.py)
- [tests/test_plugin.py](tests/test_plugin.py)
- [tests/test_project.py](tests/test_project.py)

</details>



This page provides a complete API reference for all model classes in PyFLP. Model classes represent FL Studio project entities (channels, patterns, mixer inserts, etc.) and provide a high-level, Pythonic interface for accessing and modifying their properties.

For usage examples and practical guidance, see the User Guide ([Section 4](#4)). For information about the underlying event system, see [Event Types Reference](#6.1). For architectural details about how models work internally, see [Model Layer & Descriptors](#3.2).

## Overview

PyFLP uses a **model layer** that provides stateless views over the event-based data structure. Models are organized hierarchically, starting from the `Project` class at the root and branching into specialized subsystems (channels, patterns, mixer, arrangements). All models inherit from base classes defined in [pyflp/_models.py:1-130]().

**Key characteristics:**
- **Stateless**: Models don't store data; they provide views over `EventTree` instances
- **Lazy evaluation**: Properties are computed on-access from underlying events
- **Type-safe**: All properties are type-hinted for IDE support
- **Hierarchical**: Models compose naturally (e.g., `project.channels[0].fx.reverb.mix`)

Sources: [pyflp/_models.py:1-130](), [CHANGELOG.md:420-426]()

## Model Class Hierarchy

```mermaid
graph TB
    subgraph "Base Classes"
        ModelBase["ModelBase<br/>[_models.py:40]"]
        EventModel["EventModel<br/>[_models.py:73]<br/>Has EventTree"]
        ItemModel["ItemModel<br/>[_models.py:45]<br/>Wraps Struct/List item"]
    end
    
    subgraph "Top-Level Models"
        Project["Project<br/>[project.py:144]"]
        ChannelRack["ChannelRack<br/>[channel.py:1340]"]
        Patterns["Patterns<br/>[pattern.py:317]"]
        Mixer["Mixer<br/>[mixer.py:560]"]
        Arrangements["Arrangements<br/>[arrangement.py:428]"]
    end
    
    subgraph "Channel System"
        Channel["Channel<br/>[channel.py:1175]"]
        Sampler["Sampler<br/>[channel.py:1184]"]
        Instrument["Instrument<br/>[channel.py:1287]"]
        Layer["Layer<br/>[channel.py:1322]"]
        Automation["Automation<br/>[channel.py:1310]"]
    end
    
    subgraph "Pattern System"
        Pattern["Pattern<br/>[pattern.py:234]"]
        Note["Note<br/>[pattern.py:110]"]
        Controller["Controller<br/>[pattern.py:223]"]
    end
    
    subgraph "Mixer System"
        Insert["Insert<br/>[mixer.py:375]"]
        Slot["Slot<br/>[mixer.py:314]"]
        InsertEQ["InsertEQ<br/>[mixer.py:262]"]
    end
    
    subgraph "Arrangement System"
        Arrangement["Arrangement<br/>[arrangement.py:344]"]
        Track["Track<br/>[arrangement.py:248]"]
        PLItemBase["PLItemBase<br/>[arrangement.py:176]"]
        ChannelPLItem["ChannelPLItem<br/>[arrangement.py:202]"]
        PatternPLItem["PatternPLItem<br/>[arrangement.py:218]"]
    end
    
    subgraph "Nested Models"
        FX["FX<br/>[channel.py:657]"]
        Envelope["Envelope<br/>[channel.py:788]"]
        LFO["SamplerLFO<br/>[channel.py:911]"]
        Delay["Delay<br/>[channel.py:474]"]
        VSTPlugin["VSTPlugin<br/>[plugin.py:509]"]
    end
    
    ModelBase --> EventModel
    ModelBase --> ItemModel
    
    EventModel --> Project
    EventModel --> ChannelRack
    EventModel --> Patterns
    EventModel --> Mixer
    EventModel --> Arrangements
    EventModel --> Channel
    EventModel --> Pattern
    EventModel --> Insert
    EventModel --> Slot
    EventModel --> Arrangement
    EventModel --> Track
    EventModel --> FX
    EventModel --> Envelope
    EventModel --> LFO
    EventModel --> Delay
    EventModel --> VSTPlugin
    EventModel --> InsertEQ
    
    ItemModel --> Note
    ItemModel --> Controller
    ItemModel --> PLItemBase
    
    PLItemBase --> ChannelPLItem
    PLItemBase --> PatternPLItem
    
    Channel --> Sampler
    Channel --> Instrument
    Channel --> Layer
    Channel --> Automation
    
    Project -.->|"exposes"| ChannelRack
    Project -.->|"exposes"| Patterns
    Project -.->|"exposes"| Mixer
    Project -.->|"exposes"| Arrangements
    
    ChannelRack -.->|"contains"| Channel
    Patterns -.->|"contains"| Pattern
    Mixer -.->|"contains"| Insert
    Insert -.->|"contains"| Slot
    Arrangements -.->|"contains"| Arrangement
    Arrangement -.->|"contains"| Track
    
    Pattern -.->|"contains"| Note
    Pattern -.->|"contains"| Controller
    Track -.->|"contains"| PLItemBase
    
    Sampler -.->|"has"| FX
    Sampler -.->|"has"| Envelope
    Sampler -.->|"has"| LFO
    Instrument -.->|"has"| Delay
```

Sources: [pyflp/_models.py:40-83](), [pyflp/project.py:144-389](), [pyflp/channel.py:1175-1358](), [pyflp/pattern.py:110-361](), [pyflp/mixer.py:262-625](), [pyflp/arrangement.py:176-549]()

## Base Model Types

### ModelBase

Abstract base class for all models. Stores keyword arguments passed during construction.

| Location | [pyflp/_models.py:40-42]() |
|----------|---------------------------|
| **Constructor** | `__init__(*args, **kw)` |
| **Attributes** | `_kw: dict` - keyword arguments storage |

### EventModel

Models that wrap an `EventTree` and provide property-based access to events.

| Location | [pyflp/_models.py:73-83]() |
|----------|---------------------------|
| **Inherits** | `ModelBase` |
| **Constructor** | `__init__(events: EventTree, **kw)` |
| **Attributes** | `events: EventTree` - underlying event tree |
| **Methods** | `__eq__()` - compares event trees |

**Example classes:** `Project`, `Channel`, `Pattern`, `Insert`, `FX`

### ItemModel[VE]

Generic model wrapping a single struct/list item from a `StructEventBase` or `ListEventBase`.

| Location | [pyflp/_models.py:45-71]() |
|----------|---------------------------|
| **Inherits** | `ModelBase`, `Generic[VE]` |
| **Constructor** | `__init__(item: Container, index: int, parent: VE, **kw)` |
| **Type param** | `VE` - bound to `StructEventBase` or `ListEventBase` |
| **Attributes** | `_item: Container` - parsed struct<br/>`_index: int` - position in parent<br/>`_parent: VE` - parent event |
| **Methods** | `__getitem__(prop)` - read property<br/>`__setitem__(prop, value)` - write property (propagates to parent) |

**Example classes:** `Note`, `Controller`, `ChannelPLItem`, `PatternPLItem`

### ModelCollection[MT]

Protocol for models that act as iterable collections of other models.

| Location | [pyflp/_models.py:90-98]() |
|----------|---------------------------|
| **Type param** | `MT_co` - covariant bound to `ModelBase` |
| **Methods** | `__getitem__(i: int \| str)` - by index or name<br/>`__getitem__(i: slice)` - slice support<br/>`__iter__()` - iterate over items<br/>`__len__()` - count items |

**Example classes:** `ChannelRack`, `Patterns`, `Mixer`, `Arrangements`, `Insert` (slots), `Track` (items)

Sources: [pyflp/_models.py:40-118]()

## Property Descriptor Types

Models use descriptors to provide typed, validated property access. All descriptors are defined in [pyflp/_descriptors.py:1-226]().

```mermaid
graph LR
    subgraph "Descriptor Hierarchy"
        PropBase["PropBase<br/>[_descriptors.py:55]<br/>Base for event-bound props"]
        ROProperty["ROProperty<br/>[_descriptors.py:31]<br/>Protocol: read-only"]
        RWProperty["RWProperty<br/>[_descriptors.py:39]<br/>Protocol: read-write"]
    end
    
    subgraph "Concrete Descriptors"
        EventProp["EventProp<br/>[_descriptors.py:192]<br/>Simple event.value"]
        StructProp["StructProp<br/>[_descriptors.py:214]<br/>Struct field access"]
        FlagProp["FlagProp<br/>[_descriptors.py:121]<br/>IntFlag bit check"]
        NestedProp["NestedProp<br/>[_descriptors.py:202]<br/>Subtree -> Model"]
        KWProp["KWProp<br/>[_descriptors.py:172]<br/>Constructor kwarg"]
        PluginProp["PluginProp<br/>[plugin.py:415]<br/>Dynamic plugin type"]
    end
    
    PropBase --> EventProp
    PropBase --> StructProp
    PropBase --> FlagProp
    
    ROProperty -.->|"implements"| NestedProp
    RWProperty -.->|"implements"| KWProp
    RWProperty -.->|"implements"| PropBase
    RWProperty -.->|"implements"| PluginProp
```

### Descriptor Comparison Table

| Descriptor | Use Case | Example Property | File Location |
|------------|----------|------------------|---------------|
| **EventProp** | Direct event value access | `Channel.name`, `Pattern.color` | [_descriptors.py:192-199]() |
| **StructProp** | Nested struct field | `Envelope.attack`, `FX.boost` | [_descriptors.py:214-225]() |
| **FlagProp** | Boolean flag in bitmask | `Channel.enabled`, `Insert.locked` | [_descriptors.py:121-169]() |
| **NestedProp** | Create nested model | `Sampler.fx`, `Insert.eq` | [_descriptors.py:202-211]() |
| **KWProp** | Non-event attribute | `Project.format`, `Insert.iid` | [_descriptors.py:172-189]() |
| **PluginProp** | Dynamic plugin typing | `Channel.plugin`, `Slot.plugin` | [plugin.py:415-447]() |

**Property access flow:**
1. User accesses `channel.enabled`
2. Descriptor `__get__` called with `channel` instance
3. Descriptor calls `channel.events.first(ChannelID.IsEnabled)`
4. Returns `event.value` (for `EventProp`) or `event["field"]` (for `StructProp`)

Sources: [pyflp/_descriptors.py:55-225](), [pyflp/plugin.py:415-447]()

## Project Model

The root model representing an entire FL Studio project.

### Class Definition

```mermaid
graph TB
    Project["Project<br/>[project.py:144]"]
    
    subgraph "Project Properties"
        Meta["Metadata<br/>title, comments, artists<br/>genre, url, licensee"]
        Settings["Settings<br/>tempo, ppq, pan_law<br/>main_pitch, loop_pos"]
        Timestamps["Timestamps<br/>version, format<br/>created_on, time_spent"]
        Paths["Paths<br/>data_path"]
    end
    
    subgraph "Subsystem Access"
        GetChannels["channels: ChannelRack"]
        GetPatterns["patterns: Patterns"]
        GetMixer["mixer: Mixer"]
        GetArrangements["arrangements: Arrangements"]
    end
    
    Project --> Meta
    Project --> Settings
    Project --> Timestamps
    Project --> Paths
    
    Project --> GetChannels
    Project --> GetPatterns
    Project --> GetMixer
    Project --> GetArrangements
```

### Key Properties

| Property | Type | Event ID | Description |
|----------|------|----------|-------------|
| `title` | `str \| None` | `ProjectID.Title` | Project title |
| `comments` | `str \| None` | `ProjectID.Comments` | Project description |
| `artists` | `str \| None` | `ProjectID.Artists` | Author/artist info (FL 5.0+) |
| `genre` | `str \| None` | `ProjectID.Genre` | Genre tag (FL 5.0+) |
| `tempo` | `float` | `ProjectID.Tempo` | BPM (10.0-522.0) |
| `ppq` | `int` | - | Pulses per quarter note |
| `pan_law` | `PanLaw` | `ProjectID.PanLaw` | Circular or Triangular |
| `main_pitch` | `int` | `ProjectID.Pitch` | Global pitch shift |
| `version` | `FLVersion` | `ProjectID.FLVersion` | FL Studio version |
| `format` | `FileFormat` | - | Project/preset type marker |
| `created_on` | `datetime \| None` | `ProjectID.Timestamp` | Creation timestamp |

### Subsystem Access

| Property | Return Type | Description |
|----------|-------------|-------------|
| `channels` | `ChannelRack` | Channel rack with all channels |
| `patterns` | `Patterns` | All patterns and pattern properties |
| `mixer` | `Mixer` | Mixer with all inserts |
| `arrangements` | `Arrangements` | All arrangements and tracks |

Sources: [pyflp/project.py:144-389](), [tests/test_project.py:13-67]()

## Channel Models

### ChannelRack

Collection of all channels with channel rack properties.

| Location | [pyflp/channel.py:1340-1358]() |
|----------|--------------------------------|
| **Implements** | `ModelCollection[Channel]` |
| **Iteration** | Yields channels grouped by `ChannelID.New` |
| **Properties** | `height: int` - rack height (pixels)<br/>`swing: int \| None` - global swing<br/>`groups: Iterator[DisplayGroup]` - channel groups |

```python
# Example usage
rack = project.channels
for channel in rack:
    print(f"{channel.iid}: {channel.name}")

generator_group = next(g for g in rack.groups if g.name == "Generators")
```

### Channel Type Hierarchy

```mermaid
graph TB
    Channel["Channel<br/>[channel.py:1175]<br/>Base channel class"]
    
    Sampler["Sampler<br/>[channel.py:1184]<br/>Audio sampler + synth"]
    Instrument["Instrument<br/>[channel.py:1287]<br/>Plugin instrument"]
    Layer["Layer<br/>[channel.py:1322]<br/>Layer channel"]
    Automation["Automation<br/>[channel.py:1310]<br/>Automation clip"]
    
    Channel --> Sampler
    Channel --> Instrument
    Channel --> Layer
    Channel --> Automation
    
    subgraph "Sampler Features"
        SamplerFX["fx: FX"]
        SamplerFilter["filter: Filter"]
        SamplerEnvs["envelopes: dict"]
        SamplerLFOs["lfos: dict"]
        SamplerPlay["playback: Playback"]
        SamplerStretch["stretching: TimeStretching"]
    end
    
    subgraph "Instrument Features"
        InstDelay["delay: Delay"]
        InstArp["arp: Arp"]
    end
    
    subgraph "Shared Features"
        SharedPoly["polyphony: Polyphony"]
        SharedTime["time: Time"]
        SharedKbd["keyboard: Keyboard"]
        SharedTrack["tracking: Tracking"]
        SharedLevels["level_adjusts: LevelAdjusts"]
    end
    
    Sampler --> SamplerFX
    Sampler --> SamplerFilter
    Sampler --> SamplerEnvs
    Sampler --> SamplerLFOs
    Sampler --> SamplerPlay
    Sampler --> SamplerStretch
    
    Instrument --> InstDelay
    Instrument --> InstArp
    
    Sampler --> SharedPoly
    Sampler --> SharedTime
    Sampler --> SharedKbd
    Sampler --> SharedTrack
    Sampler --> SharedLevels
    
    Instrument --> SharedPoly
    Instrument --> SharedTime
    Instrument --> SharedKbd
    Instrument --> SharedTrack
    Instrument --> SharedLevels
```

### Channel Base Properties

All channel types share these properties:

| Property | Type | Event ID | Description |
|----------|------|----------|-------------|
| `iid` | `int` | `ChannelID.New` | Internal ID (0-based) |
| `name` | `str \| None` | `ChannelID._Name` | User-given name |
| `color` | `RGBA \| None` | `ChannelID.Color` | Channel color |
| `enabled` | `bool` | `ChannelID.IsEnabled` | Enabled/disabled state |
| `locked` | `bool` | `ChannelID.IsLocked` | Locked state (FL 12.3+) |
| `zipped` | `bool` | `ChannelID.Zipped` | Zip/unzip channel |
| `icon` | `int \| None` | `ChannelID.Icon` | Icon ID |
| `insert` | `int` | `ChannelID.RoutedTo` | Target insert (-1 for master) |
| `volume` | `int \| None` | `ChannelID._VolWord` | Volume level |
| `pan` | `int \| None` | `ChannelID._PanWord` | Pan position |
| `group` | `DisplayGroup` | - | Containing display group |
| `plugin` | `AnyPlugin \| None` | `PluginID.Data` | Loaded plugin/sampler |

Sources: [pyflp/channel.py:1175-1182]()

### Sampler-Specific Models

The `Sampler` class has these nested model properties:

#### FX (Pre-computed Effects)

| Location | [pyflp/channel.py:657-786]() |
|----------|------------------------------|
| **Properties** | `boost`, `clip`, `crossfade`, `cutoff`, `fade_in`, `fade_out`, `fade_stereo`, `fix_trim`, `freq_tilt`, `inverted`, `length`, `normalize`, `pogo`, `remove_dc`, `resonance`, `reverb`, `reverse`, `ringmod`, `start`, `stereo_delay`, `swap_stereo`, `trim` |

#### Envelope (PAHDSR)

| Location | [pyflp/channel.py:788-909]() |
|----------|------------------------------|
| **Properties** | `enabled`, `predelay`, `amount`, `attack`, `hold`, `decay`, `sustain`, `release`, `synced`, `attack_tension`, `decay_tension`, `release_tension` |
| **Access** | `sampler.envelopes["Volume"]`, `sampler.envelopes["Panning"]`, `sampler.envelopes["Mod X"]`, `sampler.envelopes["Mod Y"]`, `sampler.envelopes["Pitch"]` |

#### SamplerLFO

| Location | [pyflp/channel.py:911-969]() |
|----------|------------------------------|
| **Properties** | `amount`, `attack`, `predelay`, `speed`, `synced`, `retrig`, `shape` |
| **Access** | Same keys as envelopes |

#### Playback

| Location | [pyflp/channel.py:1065-1098]() |
|----------|--------------------------------|
| **Properties** | `ping_pong_loop`, `start_offset`, `use_loop_points` |

#### TimeStretching

| Location | [pyflp/channel.py:1100-1139]() |
|----------|--------------------------------|
| **Properties** | `mode`, `multiplier`, `pitch`, `time` |

Sources: [pyflp/channel.py:657-1182](), [tests/test_channel.py:53-243]()

### Instrument-Specific Models

#### Delay (Echo Delay)

| Location | [pyflp/channel.py:474-551]() |
|----------|------------------------------|
| **Properties** | `echoes`, `fat_mode`, `feedback`, `mod_x`, `mod_y`, `pan`, `ping_pong`, `pitch_shift`, `time` |
| **Access** | `instrument.delay.echoes` |

#### Arp (Arpeggiator)

| Location | [pyflp/channel.py:445-472]() |
|----------|------------------------------|
| **Properties** | `chord`, `direction`, `gate`, `range`, `repeat`, `slide`, `time` |
| **Access** | `instrument.arp.direction` |

Sources: [pyflp/channel.py:445-551](), [pyflp/channel.py:1287-1309]()

### Shared Nested Models

These are available on both `Sampler` and `Instrument`:

| Model | Properties | Location |
|-------|-----------|----------|
| **Polyphony** | `mono`, `porta`, `max`, `slide` | [channel.py:971-997]() |
| **Time** | `swing`, `gate`, `shift`, `full_porta` | [channel.py:584-617]() |
| **Keyboard** | `fine_tune`, `root_note`, `main_pitch`, `add_root`, `key_region` | [channel.py:1035-1063]() |
| **Tracking** | `middle_value`, `mod_x`, `mod_y`, `pan` | [channel.py:999-1033]() |
| **LevelAdjusts** | `mod_x`, `mod_y`, `pan`, `volume` | [channel.py:570-582]() |

Sources: [pyflp/channel.py:570-1063]()

## Pattern Models

### Patterns

Collection of all patterns with pattern-related settings.

| Location | [pyflp/pattern.py:317-361]() |
|----------|------------------------------|
| **Implements** | `ModelCollection[Pattern]` |
| **Properties** | `current: Pattern \| None` - currently selected pattern<br/>`play_cut_notes: bool \| None` - play truncated notes setting |
| **Iteration** | Groups events by `PatternID.New` occurrences |

### Pattern

Represents a single pattern containing notes and controllers.

| Location | [pyflp/pattern.py:234-315]() |
|----------|------------------------------|
| **Properties** | `iid: int` - 1-based internal index<br/>`name: str \| None` - pattern name<br/>`color: RGBA \| None` - pattern color<br/>`looped: bool` - live loop mode (FL 2.5.0+)<br/>`length: int \| None` - pattern length in PPQ units |
| **Iterables** | `notes: Iterator[Note]` - MIDI notes<br/>`controllers: Iterator[Controller]` - automation<br/>`timemarkers: Iterator[TimeMarker]` - time markers |

### Note

MIDI note in a pattern.

| Location | [pyflp/pattern.py:110-221]() |
|----------|------------------------------|
| **Inherits** | `ItemModel[NotesEvent]` |
| **Properties** | `key: str` - note name (e.g. "C5", "A#3")<br/>`position: int` - position in PPQ<br/>`length: int` - duration in PPQ<br/>`rack_channel: int` - containing channel IID<br/>`velocity: int` - 0-128<br/>`pan: int` - 0-128<br/>`release: int` - 0-128<br/>`fine_pitch: int` - detune (0-240)<br/>`mod_x: int` - 0-255<br/>`mod_y: int` - 0-255<br/>`midi_channel: int` - MIDI channel / color<br/>`group: int` - note group number<br/>`slide: bool` - sliding note |

### Controller

Automation point in a pattern.

| Location | [pyflp/pattern.py:223-231]() |
|----------|------------------------------|
| **Inherits** | `ItemModel[ControllerEvent]` |
| **Properties** | `channel: int` - containing channel IID<br/>`position: int` - position in PPQ<br/>`value: float` - automation value |

Sources: [pyflp/pattern.py:110-361](), [tests/test_pattern.py:1-93]()

## Mixer Models

### Mixer

Collection of all mixer inserts.

| Location | [pyflp/mixer.py:560-625]() |
|----------|----------------------------|
| **Implements** | `ModelCollection[Insert]` |
| **Class attrs** | `_MAX_INSERTS: dict` - version-dependent insert limit<br/>`_MAX_SLOTS: dict` - version-dependent slot limit |
| **Properties** | `max_inserts: int` - max number of inserts<br/>`max_slots: int` - max slots per insert |
| **Indexing** | `mixer[0]` - master insert<br/>`mixer[-1]` - current insert<br/>`mixer[1]` - insert 1<br/>`mixer["Insert Name"]` - by name |

### Insert

Mixer track with effect slots and routing.

```mermaid
graph TB
    Insert["Insert<br/>[mixer.py:375]"]
    
    subgraph "Insert Properties"
        BasicProps["Basic<br/>iid, name, color<br/>icon, input, output"]
        StateProps["State<br/>enabled, locked, bypassed<br/>is_solo, separator_shown"]
        LayoutProps["Layout<br/>dock, channels_swapped<br/>polarity_reversed"]
        MixerProps["Mixer Params<br/>volume, pan<br/>stereo_separation"]
    end
    
    subgraph "Nested Models"
        Slots["Slots<br/>0-9 effect slots"]
        EQ["eq: InsertEQ<br/>3-band EQ"]
        Routes["routes: Iterator[int]<br/>Send volumes"]
    end
    
    Insert --> BasicProps
    Insert --> StateProps
    Insert --> LayoutProps
    Insert --> MixerProps
    Insert --> Slots
    Insert --> EQ
    Insert --> Routes
```

| Property | Type | Location | Description |
|----------|------|----------|-------------|
| `iid` | `int` | Kwarg | -1=current, 0=master, 1-max_inserts |
| `name` | `str \| None` | `InsertID.Name` | Insert name (FL 3.5.4+) |
| `color` | `RGBA \| None` | `InsertID.Color` | Insert color (FL 4.0+) |
| `enabled` | `bool \| None` | Flags | Enabled/disabled state |
| `locked` | `bool \| None` | Flags | Locked state |
| `bypassed` | `bool \| None` | Flags | All effects bypassed (inverted) |
| `is_solo` | `bool \| None` | Flags | Solo state |
| `dock` | `InsertDock \| None` | Flags | Left/Middle/Right position |
| `volume` | `int \| None` | `MixerParamsID.Volume` | Post-fader volume (0-16000) |
| `pan` | `int \| None` | `MixerParamsID.Pan` | Pan position (-6400 to 6400) |
| `stereo_separation` | `int \| None` | `MixerParamsID.StereoSeparation` | Stereo separation (-64 to 64) |

Sources: [pyflp/mixer.py:375-552]()

### Slot

Effect slot in an insert.

| Location | [pyflp/mixer.py:314-363]() |
|----------|----------------------------|
| **Properties** | `iid: int \| None` - 0-based slot index<br/>`index: int \| None` - same as iid<br/>`name: str \| None` - slot name<br/>`internal_name: str \| None` - plugin internal name<br/>`color: RGBA \| None` - slot color<br/>`icon: int \| None` - icon ID<br/>`enabled: bool \| None` - slot enabled<br/>`mix: int \| None` - dry/wet mix<br/>`plugin: AnyPlugin \| None` - loaded effect |

### InsertEQ

3-band post-effect EQ for an insert.

| Location | [pyflp/mixer.py:262-291]() |
|----------|----------------------------|
| **Properties** | `low: InsertEQBand` - low shelf (default 90 Hz)<br/>`mid: InsertEQBand` - mid band (default 1500 Hz)<br/>`high: InsertEQBand` - high shelf (default 8000 Hz) |

#### InsertEQBand

| Location | [pyflp/mixer.py:203-232]() |
|----------|----------------------------|
| **Properties** | `gain: int` - gain (-1800 to 1800)<br/>`freq: int` - frequency (0-65536, nonlinear)<br/>`reso: int` - resonance (0-65536) |

Sources: [pyflp/mixer.py:203-625](), [tests/test_mixer.py:1-85]()

## Arrangement Models

### Arrangements

Collection of all arrangements with global arrangement properties.

| Location | [pyflp/arrangement.py:428-549]() |
|----------|-----------------------------------|
| **Implements** | `ModelCollection[Arrangement]` |
| **Properties** | `current: Arrangement \| None` - currently selected<br/>`loop_pos: tuple[int, int] \| None` - loop start/end<br/>`max_tracks: Literal[500, 199]` - version-dependent<br/>`time_signature: TimeSignature` - global time signature |

### Arrangement

Single arrangement containing tracks and timemarkers.

| Location | [pyflp/arrangement.py:344-400]() |
|----------|-----------------------------------|
| **Properties** | `iid: int` - 1-based internal index<br/>`name: str \| None` - arrangement name |
| **Iterables** | `tracks: Iterator[Track]` - playlist tracks<br/>`timemarkers: Iterator[TimeMarker]` - time markers |

### Track

Playlist track containing items.

```mermaid
graph TB
    Track["Track<br/>[arrangement.py:248]"]
    
    subgraph "Track Properties"
        Basic["Basic<br/>iid, name, color<br/>icon, height"]
        State["State<br/>enabled, locked<br/>content_locked, grouped"]
        Performance["Performance<br/>motion, press<br/>trigger_sync, position_sync<br/>queued, tolerant"]
    end
    
    subgraph "Track Items"
        Items["items: list[PLItemBase]<br/>Audio clips & patterns"]
        ChannelItem["ChannelPLItem<br/>Audio clip / automation"]
        PatternItem["PatternPLItem<br/>Pattern block"]
    end
    
    Track --> Basic
    Track --> State
    Track --> Performance
    Track --> Items
    Items --> ChannelItem
    Items --> PatternItem
```

| Property | Type | Event ID | Description |
|----------|------|----------|-------------|
| `iid` | `int` | Struct | 1-based track number |
| `name` | `str \| None` | `TrackID.Name` | Track name |
| `color` | `RGBA` | Struct | Track color |
| `enabled` | `bool \| None` | Struct | Enabled/disabled |
| `locked` | `bool \| None` | Struct | Locked state |
| `content_locked` | `bool \| None` | Struct | Lock to content |
| `grouped` | `bool \| None` | Struct | Grouped with track above |
| `height` | `str \| None` | Struct | Height as percentage (e.g. "100%") |
| `icon` | `int \| None` | Struct | Icon ID |
| `motion` | `TrackMotion \| None` | Struct | Performance motion mode |
| `press` | `TrackPress \| None` | Struct | Performance press mode |
| `trigger_sync` | `TrackSync \| None` | Struct | Trigger sync mode |
| `position_sync` | `TrackSync \| None` | Struct | Position sync mode |
| `queued` | `bool \| None` | Struct | Queued state |
| `tolerant` | `bool \| None` | Struct | Tolerant playback |

### PLItemBase

Base class for playlist items (audio clips and pattern blocks).

| Location | [pyflp/arrangement.py:176-200]() |
|----------|-----------------------------------|
| **Inherits** | `ItemModel[PlaylistEvent]` |
| **Properties** | `position: int` - start position (PPQ)<br/>`length: int` - duration (PPQ)<br/>`group: int` - group number (0 if ungrouped)<br/>`muted: bool` - muted state (FL 9.0.0+)<br/>`offsets: tuple[float, float]` - start/end offsets |

#### ChannelPLItem

Audio clip or automation clip on the playlist.

| Location | [pyflp/arrangement.py:202-216]() |
|----------|-----------------------------------|
| **Inherits** | `PLItemBase` |
| **Properties** | `channel: Channel` - source channel |

#### PatternPLItem

Pattern block on the playlist.

| Location | [pyflp/arrangement.py:218-232]() |
|----------|-----------------------------------|
| **Inherits** | `PLItemBase` |
| **Properties** | `pattern: Pattern` - source pattern |

Sources: [pyflp/arrangement.py:176-549](), [tests/test_arrangement.py:1-124]()

## Plugin Models

PyFLP supports dynamic plugin type resolution. The `PluginProp` descriptor examines the `PluginID.InternalName` event to determine which plugin class to instantiate.

### Plugin Type Resolution

```mermaid
graph TB
    PluginData["PluginID.Data event<br/>Binary plugin state"]
    PluginName["PluginID.InternalName event<br/>String identifier"]
    
    Mapper["PluginProp descriptor<br/>[plugin.py:415]"]
    
    subgraph "Plugin Types"
        VST["VSTPlugin<br/>InternalName = 'Fruity Wrapper'"]
        BooBass["BooBass<br/>InternalName = 'BooBass'"]
        FruitKick["FruitKick<br/>InternalName = 'Fruit Kick'"]
        Plucked["Plucked<br/>InternalName = 'Plucked!'"]
        Other["Other natives<br/>Balance, BloodOverdrive, etc."]
        Unknown["_PluginBase<br/>Unknown plugin"]
    end
    
    PluginName --> Mapper
    PluginData --> Mapper
    
    Mapper -->|"'Fruity Wrapper'"| VST
    Mapper -->|"'BooBass'"| BooBass
    Mapper -->|"'Fruit Kick'"| FruitKick
    Mapper -->|"'Plucked!'"| Plucked
    Mapper -->|"Known native"| Other
    Mapper -->|"No match"| Unknown
```

### _PluginBase

Base class for all plugins with wrapper properties.

| Location | [pyflp/plugin.py:356-410]() |
|----------|----------------------------|
| **Properties** | `compact: bool \| None` - hide toolbar<br/>`demo_mode: bool \| None` - saved in demo version<br/>`detached: bool \| None` - detached window<br/>`disabled: bool \| None` - legacy property<br/>`directx: bool \| None` - DirectX plugin<br/>`generator: bool \| None` - generator vs effect<br/>`height: int \| None` - editor height (px)<br/>`minimized: bool \| None` - minimized state<br/>`multithreaded: bool \| None` - threaded processing<br/>`page: WrapperPage \| None` - active page<br/>`smart_disable: bool \| None` - smart disable enabled<br/>`visible: bool \| None` - editor visible<br/>`width: int \| None` - editor width (px) |

### VSTPlugin

VST2 and VST3 plugin wrapper.

| Location | [pyflp/plugin.py:509-705]() |
|----------|----------------------------|
| **Inherits** | `_PluginBase[VSTPluginEvent]` |
| **Properties** | `name: str \| None` - plugin name<br/>`vendor: str \| None` - plugin vendor<br/>`path: Path \| None` - plugin DLL path<br/>`four_cc: str \| None` - VST2 FourCC<br/>`guid: bytes \| None` - VST3 GUID<br/>`state: bytes \| None` - plugin state chunk |
| **Automation** | `midi_in: int \| None`, `midi_out: int \| None`, `pb_range: int \| None` |
| **Compatibility** | Multiple flags for MIDI, rendering, threading, etc. |

### Native Plugin Classes

| Plugin | Location | Properties |
|--------|----------|------------|
| **BooBass** | [plugin.py:707-715]() | `bass`, `mid`, `high` |
| **FruitKick** | [plugin.py:717-730]() | `max_freq`, `min_freq`, `freq_decay`, `amp_decay`, `click`, `distortion` |
| **FruityBalance** | [plugin.py:732-739]() | `pan`, `volume` |
| **FruityBloodOverdrive** | [plugin.py:741-753]() | `pre_band`, `color`, `pre_amp`, `x100`, `post_filter`, `post_gain` |
| **FruityCenter** | [plugin.py:755-760]() | `enabled` |
| **FruityFastDist** | [plugin.py:762-772]() | `pre`, `threshold`, `kind`, `mix`, `post` |
| **FruityNotebook2** | [plugin.py:774-782]() | `editable`, `active_page`, `pages` |
| **FruitySend** | [plugin.py:784-792]() | `dry`, `pan`, `send_to`, `volume` |
| **FruitySoftClipper** | [plugin.py:794-800]() | `post`, `threshold` |
| **FruityStereoEnhancer** | [plugin.py:802-815]() | `effect_position`, `pan`, `phase_inversion`, `phase_offset`, `stereo_separation`, `volume` |
| **Plucked** | [plugin.py:817-826]() | `color`, `decay`, `gate`, `normalize`, `widen` |
| **Soundgoodizer** | [plugin.py:828-834]() | `amount`, `mode` |

Sources: [pyflp/plugin.py:356-834](), [tests/test_plugin.py:1-124]()

## Navigation Patterns

### Accessing Nested Models

Models are accessed hierarchically starting from `Project`:

```mermaid
graph LR
    Project["project: Project"]
    
    Project -->|".channels"| ChannelRack["ChannelRack"]
    ChannelRack -->|"[0]"| Channel["Channel"]
    Channel -->|".fx"| FX["FX"]
    FX -->|".reverb"| Reverb["Reverb"]
    Reverb -->|".mix"| Value1["int"]
    
    Project -->|".mixer"| Mixer["Mixer"]
    Mixer -->|"[1]"| Insert["Insert"]
    Insert -->|".eq"| EQ["InsertEQ"]
    EQ -->|".low"| Band["InsertEQBand"]
    Band -->|".gain"| Value2["int"]
    
    Project -->|".patterns"| Patterns["Patterns"]
    Patterns -->|"[0]"| Pattern["Pattern"]
    Pattern -->|".notes"| Notes["Iterator[Note]"]
    
    Project -->|".arrangements"| Arrangements["Arrangements"]
    Arrangements -->|"[0]"| Arrangement["Arrangement"]
    Arrangement -->|".tracks"| Tracks["Iterator[Track]"]
    Tracks -->|"next()"| Track["Track"]
    Track -->|"[0]"| Item["PLItemBase"]
```

### Model Access Examples

| Example | Description |
|---------|-------------|
| `project.channels[0].name` | First channel's name |
| `project.channels["Kick"].plugin` | Plugin in channel named "Kick" |
| `project.patterns[0].notes` | Iterator over notes in first pattern |
| `project.mixer[0].volume` | Master insert volume |
| `project.mixer[1].eq.low.gain` | Insert 1 low EQ gain |
| `project.arrangements[0].tracks` | Iterator over tracks |
| `project.arrangements.current` | Currently selected arrangement |

### Collection Iteration

All collection models support standard iteration:

```python
# Iterate over channels
for channel in project.channels:
    if isinstance(channel, Sampler):
        print(f"Sampler: {channel.sample_path}")

# Iterate over patterns
for pattern in project.patterns:
    for note in pattern.notes:
        print(f"{note.key} at {note.position}")

# Iterate over mixer inserts
for insert in project.mixer:
    print(f"Insert {insert.iid}: {insert.name}")
    for slot in insert:
        if slot.plugin:
            print(f"  - {slot.plugin.name}")

# Iterate over arrangements and tracks
for arrangement in project.arrangements:
    for track in arrangement.tracks:
        print(f"Track {track.iid}: {len(track)} items")
```

Sources: [pyflp/project.py:144-389](), [pyflp/_models.py:90-117]()

## Model State and Mutation

Models are **stateless views** over the `EventTree`. Property changes directly modify events:

```mermaid
sequenceDiagram
    participant User
    participant Model as "Channel Model"
    participant Desc as "EventProp Descriptor"
    participant Tree as "EventTree"
    participant Event as "BoolEvent"
    
    User->>Model: channel.enabled = True
    Model->>Desc: __set__(channel, True)
    Desc->>Tree: events.first(ChannelID.IsEnabled)
    Tree->>Event: returns BoolEvent instance
    Desc->>Event: event.value = True
    Event->>Event: Updates internal value
    
    Note over Tree,Event: Change propagates to parent trees
    
    User->>Model: enabled = channel.enabled
    Model->>Desc: __get__(channel, Channel)
    Desc->>Tree: events.first(ChannelID.IsEnabled)
    Tree->>Event: returns BoolEvent instance
    Desc->>Event: event.value
    Event-->>Desc: returns True
    Desc-->>Model: returns True
    Model-->>User: returns True
```

**Key points:**
- No internal state in models (no instance variables for properties)
- All property accesses go through descriptors
- Descriptors query the `EventTree` on every access
- Changes to events automatically propagate to parent trees via `EventTree._recursive()`
- Multiple models can view the same events (parent-child relationship)

Sources: [pyflp/_models.py:73-83](), [pyflp/_descriptors.py:55-119](), [pyflp/_events.py:407-602]()

## Type Annotations

All models and properties are fully type-hinted for IDE support:

| Type | Usage | Example |
|------|-------|---------|
| `int \| None` | Optional integer property | `Channel.volume` |
| `str \| None` | Optional string property | `Pattern.name` |
| `bool \| None` | Optional boolean property | `Insert.enabled` |
| `RGBA \| None` | Optional color | `Channel.color` |
| `Iterator[T]` | Lazy iterable | `Pattern.notes` |
| `tuple[int, int]` | Fixed tuple | `Keyboard.key_region` |
| `Literal[...]` | Enum-like literal | `Arrangements.max_tracks` |
| `FLVersion` | Version object | `Project.version` |
| `pathlib.Path` | File path | `Sampler.sample_path` |
| `datetime.datetime` | Timestamp | `Project.created_on` |

**Generic types:**
- `ModelCollection[MT_co]` - collection of models
- `ItemModel[VE]` - struct/list item wrapper
- `_PluginBase[_PE_co]` - plugin with specific event type

Sources: [pyflp/_models.py:20-37](), [pyflp/types.py:1-70]()

---

**Summary**: This reference documents 50+ model classes organized into 6 major subsystems (Project, Channels, Patterns, Mixer, Arrangements, Plugins). Models provide stateless, type-safe property access via 6 descriptor types. All models inherit from `ModelBase`, with `EventModel` for event-backed models and `ItemModel` for struct items. Navigation follows a hierarchical pattern from `Project` through collections to individual items.

Sources: [pyflp/_models.py:1-130](), [pyflp/_descriptors.py:1-226](), [pyflp/project.py:144-389](), [pyflp/channel.py:1-1358](), [pyflp/pattern.py:1-361](), [pyflp/mixer.py:1-625](), [pyflp/arrangement.py:1-549](), [pyflp/plugin.py:1-834]()

---

# Page: Limitations & Known Issues

# Limitations & Known Issues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [README.md](README.md)
- [docs/architecture.rst](docs/architecture.rst)
- [docs/architecture/flp-format.rst](docs/architecture/flp-format.rst)
- [docs/architecture/how-it-works.rst](docs/architecture/how-it-works.rst)
- [docs/architecture/reference.rst](docs/architecture/reference.rst)
- [docs/faq.rst](docs/faq.rst)
- [docs/features.rst](docs/features.rst)
- [docs/guides.rst](docs/guides.rst)
- [docs/guides/reversing.rst](docs/guides/reversing.rst)
- [docs/handbook.rst](docs/handbook.rst)
- [docs/index.rst](docs/index.rst)
- [docs/limitations.rst](docs/limitations.rst)
- [docs/reference.rst](docs/reference.rst)

</details>



This document catalogs the known limitations, constraints, and issues in PyFLP's implementation. These limitations arise from the closed-source nature of the FLP format, architectural design decisions, and the complexity of reverse-engineering a proprietary binary format. For information about supported features, see [Features](#4). For architectural background that explains some of these limitations, see [Core Architecture](#3).

## Overview of Constraint Categories

PyFLP's limitations can be categorized into several areas:

| Category | Root Cause | Impact Level |
|----------|-----------|--------------|
| Format Understanding | FLP is closed-source, undocumented | High |
| Architecture | EventTree lazy evaluation | Medium |
| Thread Safety | `sortedcontainers` dependency | High |
| Version Compatibility | FL Studio format evolution | Variable |
| Item Management | Incomplete format knowledge | High |
| Performance | Python + construct library | Medium |

**Sources:** [docs/limitations.rst:1-84](), [docs/faq.rst:52-56]()

---

## FL Studio Version Compatibility

### Format Version Support

PyFLP supports parsing FLP files across multiple FL Studio versions, but with varying levels of completeness. The `Project.format` property indicates the internal file format version.

```mermaid
graph LR
    subgraph "FL Studio Versions"
        FL11["FL Studio 11<br/>format: ~131"]
        FL12["FL Studio 12<br/>format: ~135"]
        FL20["FL Studio 20<br/>format: ~160+"]
        FL21["FL Studio 21<br/>format: ~180+"]
    end
    
    subgraph "PyFLP Support Level"
        FULL["Full Support<br/>Parse + Modify"]
        PARTIAL["Partial Support<br/>Parse Only"]
        LIMITED["Limited Support<br/>May Fail"]
    end
    
    FL11 --> FULL
    FL12 --> FULL
    FL20 --> PARTIAL
    FL21 --> LIMITED
    
    subgraph "Known Incompatibilities"
        DEMO["Demo Version Unlocking<br/>Broken in FL21"]
        NEWEVENT["New Event IDs<br/>Parsed as Unknown"]
    end
    
    FL21 --> DEMO
    FL21 --> NEWEVENT
```

**Diagram: FL Studio Version Compatibility Matrix**

The `Project.format` property ([pyflp/project.py]()) stores the internal format version from the FLP header. Higher format values indicate newer FL Studio versions, which may contain events that PyFLP doesn't recognize.

**Sources:** [docs/limitations.rst:4-7](), [docs/handbook.rst:77-80](), [docs/architecture/flp-format.rst:44-47]()

### Version-Specific Known Issues

#### FL Studio 21 Demo Version Unlocking

The technique for unlocking demo-mode FLP files does not work for FL Studio 21 projects:

```python
# This works for FL Studio 20 and earlier
project.licensed = True  # ❌ Does not work for FL21

# Demo mode plugin unlocking also affected
for instrument in project.channels.instruments:
    instrument.plugin.demo_mode = False  # ❌ Does not work for FL21
```

**Issue:** FL Studio 21 introduced changes to the licensing validation mechanism that PyFLP cannot currently circumvent.

**Sources:** [docs/handbook.rst:74-122]()

---

## Thread Safety

### Non-Thread-Safe Architecture

PyFLP is **not thread-safe** and cannot be safely used in multi-threaded contexts where multiple threads access the same `Project` instance.

```mermaid
graph TB
    subgraph "Thread Safety Violation"
        T1["Thread 1<br/>project.channels[0].name = 'Kick'"]
        T2["Thread 2<br/>project.channels[1].name = 'Snare'"]
    end
    
    subgraph "EventTree Core"
        SORTED["SortedList<br/>(sortedcontainers)"]
        EVENTS["Event Collection"]
    end
    
    subgraph "Race Conditions"
        RACE1["Concurrent Modification<br/>❌ Not Synchronized"]
        RACE2["Index Corruption<br/>❌ Possible"]
    end
    
    T1 --> SORTED
    T2 --> SORTED
    SORTED --> EVENTS
    SORTED -.-> RACE1
    SORTED -.-> RACE2
```

**Diagram: Thread Safety Violation in EventTree**

The root cause is PyFLP's dependency on `sortedcontainers.SortedList` for maintaining event ordering by root index. The `SortedList` implementation is not thread-safe by design.

### Affected Operations

All operations that modify the `EventTree` are unsafe in concurrent contexts:

| Operation | Affected Classes | Risk Level |
|-----------|-----------------|------------|
| Property assignment | All models with descriptors | High |
| Event insertion | `EventTree`, subtrees | High |
| Event removal | `EventTree`, subtrees | High |
| Event modification | All `Event` subclasses | Medium |

**Workaround:** Use process-level parallelism instead of threading, or implement external locking mechanisms around PyFLP operations.

**Sources:** [docs/faq.rst:52-56](), [docs/architecture/how-it-works.rst:55-73]()

---

## Performance Considerations

### Parsing Performance

PyFLP's parsing performance is slower than a native C/C++ implementation due to several architectural factors:

```mermaid
graph TB
    subgraph "Performance Bottlenecks"
        CONSTRUCT["construct Library<br/>Pure Python Binary Parsing"]
        ENUM["EventEnum Lookups<br/>Python Enum Overhead"]
        SORTED["SortedList Operations<br/>Pure Python Implementation"]
        LAZY["Lazy Evaluation<br/>Deferred Validation"]
    end
    
    subgraph "Parse Flow"
        PARSE["pyflp.parse()"]
        EVENTS["Event Parsing"]
        TREE["EventTree Build"]
        MODEL["Model Construction"]
    end
    
    PARSE --> CONSTRUCT
    CONSTRUCT --> EVENTS
    EVENTS --> ENUM
    EVENTS --> TREE
    TREE --> SORTED
    TREE --> MODEL
    MODEL -.->|"Delayed until property access"| LAZY
    
    subgraph "Optimizations Applied"
        COMPILED["construct Compiled Structs<br/>✓ Enabled for MIDI, Playlist"]
        FENUM["f-enum Patch<br/>✓ 50% Parse Time Reduction"]
    end
    
    CONSTRUCT -.->|"Some structs"| COMPILED
    ENUM -.->|"Patched"| FENUM
```

**Diagram: Parse Performance Bottlenecks and Optimizations**

### Performance Characteristics

| Operation | Typical Time | Notes |
|-----------|--------------|-------|
| Parse small FLP (~100 KB) | 50-200ms | Single pattern, few channels |
| Parse medium FLP (~1 MB) | 200-1000ms | Multiple patterns, instruments |
| Parse large FLP (~10 MB) | 2-10s | Many automation clips, VST state |
| Property access (first time) | <1ms | Lazy evaluation overhead |
| Property access (cached) | <0.1ms | Direct event access |
| Save operation | Similar to parse | Event serialization |

### Optimization Notes

The `construct` library supports compilation for some struct types ([construct documentation]()), which is enabled for frequently-occurring events like:
- MIDI notes (`pyflp.pattern.Note`)
- Playlist items (`pyflp.arrangement` classes)

The `f-enum` library patch reduced parse time by approximately 50% by optimizing Python enum lookups.

**Sources:** [docs/limitations.rst:39-56](), [docs/architecture/how-it-works.rst:69-73]()

---

## Binary Format Limitations

### Property Representation

Many properties are discovered through reverse engineering, but their exact mathematical representations remain unknown.

```mermaid
graph LR
    subgraph "FL Studio UI"
        UI_FREQ["Frequency Knob<br/>20 Hz - 20 kHz<br/>Logarithmic"]
        UI_VOL["Volume Fader<br/>-INF to +6 dB<br/>Non-linear"]
        UI_TIME["Time Value<br/>Musical notation"]
    end
    
    subgraph "Binary Storage"
        BIN_INT["Integer Value<br/>0 - 65535"]
    end
    
    subgraph "PyFLP Representation"
        RAW["Raw Integer<br/>❌ No conversion"]
        UNKNOWN["Formula Unknown<br/>⚠️ Non-linear mapping"]
    end
    
    UI_FREQ --> BIN_INT
    UI_VOL --> BIN_INT
    UI_TIME --> BIN_INT
    
    BIN_INT --> RAW
    RAW --> UNKNOWN
    
    subgraph "Known Conversions"
        LINEAR["Linear Properties<br/>✓ Pan, Some Levels"]
        FLAGS["Boolean Flags<br/>✓ Enabled/Disabled"]
        ENUM_["Enumerated Options<br/>✓ Dropdown Selections"]
    end
```

**Diagram: Property Representation Challenges**

### Examples of Unknown Representations

1. **Frequency mappings** - Many filter and oscillator frequency parameters use non-linear scales
2. **Envelope timings** - ADSR envelope times may use complex formulas
3. **Volume curves** - Volume and gain parameters often use dB scales with custom curves
4. **Musical timings** - Bar/beat/tick conversions depend on PPQ and tempo

### Impact on Usage

Properties with unknown representations are exposed as their raw integer values:

```python
# Example: Some properties return raw integers
filter_cutoff = sampler.cutoff  # Returns integer, not Hz
# User must manually map to frequency if needed

# Well-understood properties return typed values
pan = sampler.pan  # Returns -1.0 to 1.0 float ✓
enabled = sampler.enabled  # Returns bool ✓
```

**Sources:** [docs/limitations.rst:13-20](), [docs/guides/reversing.rst:32-36]()

### Undiscovered Event Fields

Many `StructEvent` types contain undiscovered fields, marked with `_u` prefix in construct structs:

```python
# Example from plugin events (hypothetical)
class PluginState:
    known_field: int
    _u1: bytes  # Undiscovered field 1
    _u2: int    # Undiscovered field 2
    _u3: bytes  # Undiscovered field 3
```

These fields are preserved during parse/save operations but their meaning is unknown.

**Sources:** [docs/guides/reversing.rst:32-39]()

---

## Item Management Limitations

### Cannot Add or Remove Items

PyFLP **cannot add or remove** items from collections. Only modification of existing items is supported.

```mermaid
graph TB
    subgraph "Supported Operations"
        READ["✓ Read Properties<br/>channel.name"]
        MODIFY["✓ Modify Properties<br/>channel.name = 'Kick'"]
    end
    
    subgraph "Unsupported Operations"
        ADD["❌ Add Items<br/>channels.append(new_channel)"]
        REMOVE["❌ Remove Items<br/>channels.remove(channel)"]
        CLONE["❓ Clone Items<br/>Planned"]
    end
    
    subgraph "Affected Collections"
        CHANNELS["project.channels<br/>ChannelRack"]
        PATTERNS["project.patterns<br/>Pattern list"]
        MIXER["project.mixer<br/>Insert list"]
        ARRANGE["project.arrangements<br/>Arrangement list"]
        NOTES["pattern.notes<br/>Note list"]
    end
    
    READ --> CHANNELS
    MODIFY --> CHANNELS
    ADD -.->|"Not implemented"| CHANNELS
    REMOVE -.->|"Not implemented"| CHANNELS
    
    CHANNELS --> PATTERNS
    CHANNELS --> MIXER
    CHANNELS --> ARRANGE
    CHANNELS --> NOTES
```

**Diagram: Item Management Capabilities**

### Reason for Limitation

The limitation exists due to **incomplete format knowledge**. Adding or removing items requires:

1. Understanding all event types that compose an item
2. Knowing the correct event ordering
3. Understanding inter-item dependencies and references
4. Maintaining correct index references across all events

Since FLP is a closed-source format that evolves with each FL Studio version, implementing item addition/removal risks creating corrupted FLP files that FL Studio cannot open.

### Exception: Low-Level Event Manipulation

Advanced users can add/remove events directly through the `EventTree` API:

```python
# ⚠️ Advanced usage - requires deep format knowledge
from pyflp._events import U8Event, EventID

# Can add events directly
project._events.append(U8Event(EventID.SOME_ID, value=42))

# Can remove events directly  
project._events.remove(some_event)
```

**Warning:** Direct event manipulation can easily corrupt FLP files if done incorrectly.

**Sources:** [docs/limitations.rst:22-37](), [docs/faq.rst:27-42]()

### Planned Features

Clone-like operations are planned for future versions, where existing items can be duplicated:

```python
# Planned API (not yet implemented)
new_channel = project.channels[0].clone()  # ❓ Future
new_pattern = project.patterns[0].clone()  # ❓ Future
```

**Sources:** [docs/limitations.rst:28-30]()

---

## Lazy Evaluation Limitations

### Deferred Validation

PyFLP uses lazy evaluation for model properties - validation only occurs when properties are accessed, not during parsing.

```mermaid
graph LR
    subgraph "Parse Stage"
        PARSE["pyflp.parse()"]
        EVENTTREE["EventTree Built"]
        MODEL["Model Created"]
    end
    
    subgraph "Property Access Stage"
        ACCESS["property.name"]
        DESCRIPTOR["Descriptor __get__"]
        VALIDATE["Validation Occurs"]
        ERROR["Exception Raised"]
    end
    
    subgraph "Silent Failures"
        MISSING["Missing Event<br/>Returns None/Default"]
        MALFORMED["Malformed Event<br/>Struct Parse Fails"]
    end
    
    PARSE --> EVENTTREE
    EVENTTREE --> MODEL
    MODEL -.->|"No validation yet"| ACCESS
    ACCESS --> DESCRIPTOR
    DESCRIPTOR --> VALIDATE
    VALIDATE --> ERROR
    
    VALIDATE -.->|"If events OK"| MISSING
    VALIDATE -.->|"If events corrupt"| MALFORMED
```

**Diagram: Lazy Evaluation Flow**

### Implications

1. **Parse may succeed for partially corrupt FLPs** - Corruption only detected when accessing specific properties
2. **No upfront validation** - Cannot determine file validity without accessing all properties
3. **Unpredictable error locations** - Errors occur at property access time, not parse time

### Testing Impact

Due to lazy evaluation, comprehensive unit tests are essential. Each property must be individually tested to ensure the descriptor implementation is correct.

**Sources:** [docs/limitations.rst:70-83](), [docs/architecture/how-it-works.rst:69-73]()

---

## Validation and Error Handling

### Limited Range Validation

PyFLP performs minimal validation on property values:

```python
# Setting out-of-range values may not raise errors
channel.volume = 999999  # Typically accepts any integer
# FL Studio's behavior with invalid values is undefined
```

### Rationale for Lenient Validation

1. **Format evolution** - Valid ranges may change between FL Studio versions
2. **Incomplete knowledge** - True valid ranges may not be fully understood
3. **Testing limitations** - Can only validate behavior observed in FL Studio

### Validation Strategy

| Validation Type | Implementation | Purpose |
|----------------|----------------|---------|
| Type validation | Enforced by descriptors | Prevent type errors |
| Range validation | Not enforced (usually) | Allow format flexibility |
| C datatype limits | Enforced by construct | Prevent buffer overflows |
| Structural validation | Partial | Detect corrupt events |

**Sources:** [docs/limitations.rst:80-83]()

---

## Portability Limitations

### Python-Specific Features

PyFLP's architecture relies heavily on Python-specific features that are difficult to replicate in other languages:

```mermaid
graph TB
    subgraph "Python-Specific Features"
        DESC["Descriptors<br/>__get__, __set__, __delete__"]
        LAZY["Lazy Properties<br/>@property + caching"]
        DYNAMIC["Dynamic Typing<br/>Runtime type resolution"]
    end
    
    subgraph "Portability Challenges"
        CPP["C/C++<br/>No direct descriptor equivalent"]
        JAVA["Java<br/>Getters/setters verbose"]
        RUST["Rust<br/>Borrow checker conflicts"]
        JS["JavaScript<br/>Proxy objects possible"]
    end
    
    DESC --> CPP
    DESC --> JAVA
    DESC --> RUST
    DESC --> JS
    
    LAZY --> CPP
    LAZY --> JAVA
    
    subgraph "Interop Options"
        PYTHON_INTEROP["Python FFI Libraries<br/>pybind11, JPype, PyO3"]
    end
    
    CPP --> PYTHON_INTEROP
    JAVA --> PYTHON_INTEROP
    RUST --> PYTHON_INTEROP
```

**Diagram: Portability Challenges**

### Descriptor System

The descriptor protocol (`__get__`, `__set__`) is central to PyFLP's design. It enables:
- Stateless models (models don't store data)
- Automatic event synchronization
- Property-like syntax for event access

Most languages lack equivalent features for implementing this pattern cleanly.

**Sources:** [docs/limitations.rst:58-68]()

---

## Known Issues and Workarounds

### Missing Sample Path Resolution

FL Studio performs complex path resolution for missing samples, which PyFLP does not replicate:

**Issue:** When a sampler's sample file is missing, FL Studio searches:
- Current directory
- All browser folders (recursively)
- Previous sample locations
- Directories containing other samples in the project

**PyFLP Behavior:** Returns the stored path exactly as it appears in the FLP, without searching.

**Workaround:** Implement custom path resolution logic in your application.

**Sources:** [docs/handbook.rst:46-72]()

### Stock Sample Paths

FL Studio doesn't store full paths for stock samples (samples that ship with FL Studio).

**Issue:** Stock sample paths are stored as relative references that FL Studio resolves internally.

**PyFLP Behavior:** Returns the stored relative path, which may not resolve correctly outside FL Studio.

**Workaround:** Maintain a mapping of stock sample references to absolute paths based on FL Studio installation directory.

**Sources:** [docs/handbook.rst:68-72]()

### Insert Preset Isolation

Mixer insert presets cannot be fully isolated from project context:

**Issue:** Insert models depend on version information from their parent `Mixer` or `Project`, but preset files don't include this context.

**Impact:** Testing insert models in isolation (from preset files) is incomplete.

**Current Status:** Acknowledged limitation in test infrastructure - "not good" per source comments.

**Sources:** Referenced in high-level test strategy diagram (Diagram 6 in provided context)

---

## Architectural Constraints

### EventTree Mutability Constraints

The `EventTree` supports modification but with constraints:

```mermaid
graph TB
    subgraph "EventTree Operations"
        SUBTREE["Subtree Views<br/>Filtered event collections"]
        PARENT["Parent-Child Links<br/>_parent references"]
        SORTED["Sorted by root_index<br/>SortedList"]
    end
    
    subgraph "Modification Constraints"
        INSERT["Insert Event<br/>May break parent links"]
        DELETE["Delete Event<br/>May orphan children"]
        REORDER["Reorder Events<br/>May break references"]
    end
    
    subgraph "Safety Mechanisms"
        RECURSIVE["_recursive()<br/>Update parent/child"]
        VALIDATION["Event validation<br/>Type checking"]
    end
    
    SUBTREE --> INSERT
    PARENT --> INSERT
    SORTED --> INSERT
    
    INSERT --> RECURSIVE
    DELETE --> RECURSIVE
    REORDER --> RECURSIVE
    
    RECURSIVE --> VALIDATION
```

**Diagram: EventTree Modification Constraints**

### Subtree View Limitations

Subtree views (filtered event collections) share the same underlying events as the root `EventTree`:

- Modifications through a subtree affect the root tree
- Multiple subtrees may contain the same events
- Deleting an event from one subtree removes it from all views

**Sources:** High-level architecture diagrams (Diagram 3 in provided context)

---

## Development and Testing Limitations

### Test Asset Dependencies

PyFLP's test suite depends on FL Studio for creating test assets:

```mermaid
graph LR
    subgraph "Test Asset Creation"
        FLSTUDIO["FL Studio<br/>Commercial Software"]
        PRESETS["Export Presets<br/>.fst files"]
        PROJECTS["Save Projects<br/>.flp files"]
    end
    
    subgraph "Limitations"
        LICENSE["Requires FL Studio License"]
        MANUAL["Manual test asset creation"]
        VERSION["Version-specific assets"]
    end
    
    subgraph "Test Coverage Gaps"
        NOEXPORT["Non-exportable models<br/>Pattern, Arrangement"]
        ISOLATION["Isolation issues<br/>Insert presets"]
    end
    
    FLSTUDIO --> PRESETS
    FLSTUDIO --> PROJECTS
    
    FLSTUDIO --> LICENSE
    PRESETS --> MANUAL
    PROJECTS --> VERSION
    
    PRESETS -.->|"Some models cannot"| NOEXPORT
    PRESETS -.->|"Context required"| ISOLATION
```

**Diagram: Test Asset Creation Dependencies**

### Cannot Automate Test Asset Generation

Unlike software with programmatic APIs, FL Studio requires manual interaction to create test files. This limits:
- Automated regression test generation
- Exhaustive boundary testing
- Rapid test case creation

**Sources:** Referenced in testing strategy diagram (Diagram 6 in provided context)

---

## Summary of Impact Levels

| Limitation | User Impact | Workaround Available | Future Plans |
|------------|-------------|---------------------|--------------|
| Thread safety | High - Cannot use in concurrent code | Use multiprocessing | No change planned |
| Performance | Medium - Slower than native code | Use smaller files, optimize usage | Ongoing optimizations |
| Cannot add/remove items | High - Limits use cases | Direct event manipulation | Clone operations planned |
| Unknown property formulas | Medium - Must work with raw values | Manual conversion | Ongoing research |
| Version compatibility | Variable - Depends on FL Studio version | Test each version | Continuous updates |
| No validation | Low - Assumes valid input | External validation | No change planned |
| Lazy evaluation | Low - Only affects error detection | Access all properties early | Design constraint |

**Sources:** [docs/limitations.rst:1-84](), [docs/faq.rst:1-56]()

---

## Recommendations

1. **Always backup FLP files** before modifying with PyFLP
2. **Test modified files** in FL Studio before relying on them
3. **Avoid concurrent access** to `Project` instances from multiple threads
4. **Report unknown events** when parsing new FL Studio versions
5. **Use try-except** blocks around property access for defensive programming
6. **Check compatibility** against your FL Studio version
7. **Document observed behavior** when working with undiscovered properties

For reporting issues or contributing improvements, see the project's [GitHub Issues](https://github.com/demberto/PyFLP/issues).

**Sources:** [README.md:327-342](), [docs/limitations.rst:9-11]()

---

# Page: FAQ

# FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [README.md](README.md)
- [docs/architecture.rst](docs/architecture.rst)
- [docs/architecture/flp-format.rst](docs/architecture/flp-format.rst)
- [docs/architecture/how-it-works.rst](docs/architecture/how-it-works.rst)
- [docs/architecture/reference.rst](docs/architecture/reference.rst)
- [docs/faq.rst](docs/faq.rst)
- [docs/features.rst](docs/features.rst)
- [docs/guides.rst](docs/guides.rst)
- [docs/guides/reversing.rst](docs/guides/reversing.rst)
- [docs/handbook.rst](docs/handbook.rst)
- [docs/index.rst](docs/index.rst)
- [docs/limitations.rst](docs/limitations.rst)
- [docs/reference.rst](docs/reference.rst)

</details>



## Purpose and Scope

This page answers frequently asked questions about using PyFLP, its capabilities and limitations, performance characteristics, and contribution guidelines. For architectural details about how PyFLP works internally, see [Core Architecture](#3). For known bugs and feature limitations, see [Limitations & Known Issues](#6.3). For step-by-step development setup instructions, see [Environment Setup](#5.1).

---

## Getting Help and Support

### Where can I get help with PyFLP?

Multiple channels are available for assistance:

| Channel | Use Case | Response Time |
|---------|----------|---------------|
| [GitHub Discussions](https://github.com/demberto/PyFLP/discussions) | General questions, usage patterns, feature discussions | ~1 day |
| [GitHub Issues](https://github.com/demberto/PyFLP/issues) | Bug reports, feature requests | ~1 day |
| Email: `demberto(at)proton.me` | Direct contact | ~1 day |

When reporting issues, include:
- The PyFLP version (`python -m pip show pyflp`)
- FL Studio version that created the FLP file
- Minimal code example reproducing the issue
- Error traceback if applicable

**Sources**: [docs/faq.rst:7-15]()

---

## Feature Support and Implementation Status

### How do I know if feature "X" is supported?

```mermaid
graph TB
    USER["User wants to know:<br/>Is feature X supported?"]
    
    subgraph "Documentation Check"
        README["Check README.md<br/>Feature table"]
        REFERENCE["Check reference docs<br/>at docs.pyflp.org"]
        MODEL["Locate model class:<br/>Project, Channel, Pattern<br/>Mixer, Arrangement"]
    end
    
    subgraph "Code Inspection"
        PROPS["Inspect model properties<br/>using dir() or IDE autocomplete"]
        DOCSTRING["Read property docstrings<br/>for min/max/default values"]
        EVENTS["Check underlying events<br/>via EventTree (advanced)"]
    end
    
    subgraph "Result"
        SUPPORTED["Feature is supported:<br/>Property exists with docs"]
        PARTIAL["Partially supported:<br/>Property exists but may<br/>have TODO comments"]
        UNSUPPORTED["Not supported:<br/>No property found"]
        ISSUE["Open issue or PR"]
    end
    
    USER --> README
    README --> REFERENCE
    REFERENCE --> MODEL
    MODEL --> PROPS
    PROPS --> DOCSTRING
    DOCSTRING --> SUPPORTED
    DOCSTRING --> PARTIAL
    DOCSTRING --> UNSUPPORTED
    SUPPORTED --> EVENTS
    PARTIAL --> EVENTS
    UNSUPPORTED --> ISSUE
```

**Feature Organization by Domain**:

The codebase is organized to mirror FL Studio's GUI hierarchy:

| Domain | Model Class | File Path |
|--------|-------------|-----------|
| Project settings | `pyflp.project.Project` | [pyflp/project/\_\_init\_\_.py]() |
| Channel Rack | `pyflp.channel.Channel` and subclasses | [pyflp/channel/\_\_init\_\_.py]() |
| Patterns | `pyflp.pattern.Pattern` | [pyflp/pattern/\_\_init\_\_.py]() |
| Mixer | `pyflp.mixer.Mixer`, `pyflp.mixer.Insert` | [pyflp/mixer/\_\_init\_\_.py]() |
| Arrangements | `pyflp.arrangement.Arrangement` | [pyflp/arrangement/\_\_init\_\_.py]() |
| Plugins | `pyflp.plugin.VSTPlugin` and native classes | [pyflp/plugin/\_\_init\_\_.py]() |

**Checking Feature Support Programmatically**:

```python
import pyflp

project = pyflp.parse("my_project.flp")

# List all available properties on a model
channel = project.channels[0]
properties = [attr for attr in dir(channel) if not attr.startswith('_')]

# Check if specific property exists
has_volume = hasattr(channel, 'volume')

# Inspect property documentation
help(channel.volume)
```

**Sources**: [docs/faq.rst:17-25](), [README.md:90-309]()

---

## Adding and Removing Items

### Why can't I add or remove channels, patterns, or other items?

**Diagram: Limitation Origin in Event System**

```mermaid
graph TB
    subgraph "User Request"
        ADDCHAN["project.channels.add()"]
        ADDPAT["project.patterns.add()"]
        REMNOTE["pattern.notes.remove()"]
    end
    
    subgraph "Why Not Supported"
        CLOSED["FLP is closed-source format"]
        UNDOC["No official documentation"]
        EVOLVES["Format evolves with each<br/>FL Studio release"]
        IMAGELINECONTROL["Controlled by Image-Line"]
    end
    
    subgraph "Technical Constraints"
        EVENTTREE["pyflp._events.EventTree<br/>stores parsed events"]
        INDICES["Events have root_index<br/>preserving file position"]
        ORDERING["Event ordering is critical<br/>but rules are undocumented"]
        VALIDATION["No way to validate<br/>new event sequences"]
    end
    
    subgraph "Risk Assessment"
        CORRUPTION["High risk of<br/>file corruption"]
        COMPATIBILITY["Version compatibility<br/>not guaranteed"]
        TESTING["Cannot unit test<br/>against FL Studio"]
    end
    
    subgraph "What IS Supported"
        MODIFY["Modify existing properties:<br/>channel.volume = 0.5<br/>pattern.name = 'New'"]
        EVENTS["Add/remove events directly<br/>(advanced users only)"]
    end
    
    ADDCHAN --> CLOSED
    ADDPAT --> CLOSED
    REMNOTE --> CLOSED
    
    CLOSED --> UNDOC
    UNDOC --> EVOLVES
    EVOLVES --> IMAGELINECONTROL
    
    IMAGELINECONTROL --> EVENTTREE
    EVENTTREE --> INDICES
    INDICES --> ORDERING
    ORDERING --> VALIDATION
    
    VALIDATION --> CORRUPTION
    CORRUPTION --> COMPATIBILITY
    COMPATIBILITY --> TESTING
    
    TESTING --> MODIFY
    TESTING --> EVENTS
```

**What CAN be modified**:

| Operation | Supported | API Example |
|-----------|-----------|-------------|
| Modify existing channel properties | ✅ Yes | `channel.volume = 0.8` |
| Modify existing pattern properties | ✅ Yes | `pattern.name = "New Name"` |
| Modify existing note properties | ✅ Yes | `note.key = 60` |
| Modify mixer routing | ✅ Yes | `insert.input = 5` |
| Modify plugin parameters | ✅ Yes (VST state preserved) | `plugin.demo_mode = False` |
| Add new channels | ❌ No | Not supported |
| Remove channels | ❌ No | Not supported |
| Add new patterns | ❌ No | Not supported |
| Add new notes | 🚧 Planned | See roadmap issue |
| Add new automation points | 🚧 Planned | See roadmap issue |

**Advanced Users: Direct Event Manipulation**

As noted in [docs/limitations.rst:34-37](), users with deep understanding of the event system can add/remove events directly:

```python
# Advanced: Direct event manipulation (not recommended for most users)
project = pyflp.parse("test.flp")

# Access the event tree
event_tree = project._events  # pyflp._events.EventTree instance

# Add events (requires understanding of event ordering)
# See pyflp._events module for event types
```

**Future Plans**:

Simple operations that haven't changed significantly since early FL Studio versions are planned:
- Adding/removing MIDI notes from patterns
- Adding/removing automation points
- Adding/removing time markers

Complex operations remain unsupported:
- Adding/removing channels (too many dependencies)
- Adding/removing patterns (complex routing)
- Adding/removing mixer inserts (affects routing)

**Sources**: [docs/faq.rst:27-42](), [docs/limitations.rst:22-37]()

---

## Performance Considerations

### Why does PyFLP feel slow?

```mermaid
graph LR
    subgraph "Performance Bottlenecks"
        CONSTRUCT["construct library<br/>Binary parsing overhead"]
        ENUMS["Python enums<br/>Slow isinstance checks"]
        SORTED["sortedcontainers.SortedList<br/>Pure Python implementation"]
        LAZY["Lazy evaluation<br/>Delays are deferred"]
    end
    
    subgraph "Mitigation Strategies"
        COMPILE["construct compilation<br/>Enabled for common structs"]
        FENUM["f-enum library<br/>50% parse time reduction"]
        CACHE["Cache property access<br/>results when possible"]
        BATCH["Batch operations<br/>instead of per-item"]
    end
    
    subgraph "Performance Profile"
        PARSE["pyflp.parse()<br/>One-time cost"]
        ACCESS["Property access<br/>First access validates"]
        SAVE["pyflp.save()<br/>Rebuilds binary"]
    end
    
    CONSTRUCT --> COMPILE
    ENUMS --> FENUM
    SORTED --> CACHE
    LAZY --> BATCH
    
    COMPILE --> PARSE
    FENUM --> PARSE
    CACHE --> ACCESS
    BATCH --> ACCESS
    
    PARSE --> SAVE
    ACCESS --> SAVE
```

**Performance Characteristics**:

| Operation | Performance | Details |
|-----------|-------------|---------|
| `pyflp.parse()` | Moderate (one-time) | Parses entire file, builds `EventTree` |
| First property access | Slow | Validates events, constructs structs |
| Subsequent property access | Fast | Direct event lookup |
| `pyflp.save()` | Moderate | Rebuilds binary from events |

**Key Performance Factors**:

1. **Lazy Evaluation**: As explained in [docs/architecture/how-it-works.rst:69-73](), models use descriptors that validate events only when accessed. Delays don't occur upfront during `pyflp.parse()`.

2. **Python Enums**: The `f-enum` library patch reduced parse time by 50% ([docs/limitations.rst:53-54]()).

3. **construct Library**: Provides robust binary parsing but adds overhead. Compilation is enabled for frequently-occurring structs like MIDI notes and playlist items ([docs/limitations.rst:44-49]()).

4. **SortedList**: `sortedcontainers.SortedList` is pure Python. The `EventTree` requires sorting by `root_index` ([docs/limitations.rst:55-56]()).

**Optimization Tips**:

```python
# ❌ Slow: Accessing property in loop
for channel in project.channels:
    for _ in range(1000):
        vol = channel.volume  # Validates each time if not cached
        
# ✅ Fast: Cache property value
for channel in project.channels:
    vol = channel.volume  # Access once
    for _ in range(1000):
        # Use cached vol
        pass

# ✅ Fast: Batch modifications
channels_to_modify = [ch for ch in project.channels if ch.volume > 0.5]
for channel in channels_to_modify:
    channel.volume = 0.3
```

**Sources**: [docs/limitations.rst:39-56]()

---

## Thread Safety and Concurrency

### Is PyFLP thread-safe?

**No.** PyFLP is **not thread-safe**.

```mermaid
graph TB
    QUESTION["Can I use PyFLP in multiple threads?"]
    
    subgraph "Root Cause"
        SORTED["sortedcontainers.SortedList"]
        NOTTHREAD["Not thread-safe by design"]
        EVENTTREE["pyflp._events.EventTree<br/>uses SortedList internally"]
    end
    
    subgraph "Implications"
        NOREAD["Cannot read from multiple threads"]
        NOWRITE["Cannot write from multiple threads"]
        CORRUPTION["Risk of data corruption"]
    end
    
    subgraph "Workarounds"
        PROCESS["Use multiprocessing<br/>instead of threading"]
        SEPARATE["Parse separate FLP files<br/>in separate processes"]
        LOCK["Use locks if threading<br/>is absolutely required"]
    end
    
    QUESTION --> SORTED
    SORTED --> NOTTHREAD
    NOTTHREAD --> EVENTTREE
    
    EVENTTREE --> NOREAD
    EVENTTREE --> NOWRITE
    EVENTTREE --> CORRUPTION
    
    CORRUPTION --> PROCESS
    CORRUPTION --> SEPARATE
    CORRUPTION --> LOCK
```

**Technical Details**:

The `EventTree` class ([pyflp/\_events/\_\_init\_\_.py]()) uses `sortedcontainers.SortedList` to maintain events sorted by their `root_index`. As documented in the [sortedcontainers issue #105](https://github.com/grantjenks/python-sortedcontainers/issues/105), this library is not thread-safe.

**Safe Usage Patterns**:

```python
# ✅ Safe: Separate processes
from multiprocessing import Process

def process_flp(path):
    import pyflp
    project = pyflp.parse(path)
    # ... do work

p1 = Process(target=process_flp, args=("file1.flp",))
p2 = Process(target=process_flp, args=("file2.flp",))
p1.start()
p2.start()

# ❌ Unsafe: Multiple threads accessing same Project
from threading import Thread

project = pyflp.parse("file.flp")

def modify_channel():
    project.channels[0].volume = 0.5

t1 = Thread(target=modify_channel)
t2 = Thread(target=modify_channel)
t1.start()  # Risk of corruption
t2.start()

# ⚠️ Use with caution: Locks
from threading import Lock

project = pyflp.parse("file.flp")
lock = Lock()

def modify_with_lock():
    with lock:
        project.channels[0].volume = 0.5
```

**Sources**: [docs/faq.rst:52-56]()

---

## FL Studio Version Compatibility

### Which FL Studio versions are supported?

PyFLP supports FL Studio projects across a wide version range, but with caveats:

```mermaid
graph TB
    subgraph "FL Studio Versions"
        OLD["Very Old Versions<br/>< FL Studio 10"]
        MID["Mainstream Versions<br/>FL Studio 10-20"]
        FL21["FL Studio 21"]
        FUTURE["Future Versions"]
    end
    
    subgraph "PyFLP Support Level"
        BASIC["Basic parsing works<br/>Core features supported"]
        FULL["Full support<br/>Most features work"]
        LIMITED["Limited support<br/>Some features broken"]
        UNKNOWN["Unknown<br/>May work or fail"]
    end
    
    subgraph "Specific Limitations"
        DEMOLOCK["Demo unlock broken<br/>for FL Studio 21"]
        NEWFEATURES["New features not yet<br/>reverse-engineered"]
        OLDFORMAT["Ancient format changes<br/>not documented"]
    end
    
    OLD --> BASIC
    MID --> FULL
    FL21 --> LIMITED
    FUTURE --> UNKNOWN
    
    FL21 --> DEMOLOCK
    FUTURE --> NEWFEATURES
    OLD --> OLDFORMAT
```

**Version-Specific Issues**:

| FL Studio Version | Support Status | Known Issues |
|-------------------|----------------|--------------|
| < 10 | Partial | Some event IDs may differ |
| 10-20 | Full | Well-tested, stable |
| 21+ | Partial | Demo unlock doesn't work ([README.md:78-80]()) |
| Future | Unknown | New events require reverse engineering |

**Project Format Property**:

The `Project.format` property ([pyflp/project/\_\_init\_\_.py]()) indicates the internal file format version. This is read from the FLP header ([docs/architecture/flp-format.rst:27-31]()):

```python
import pyflp

project = pyflp.parse("my_project.flp")
print(f"Format version: {project.format}")

# Format is stored in header:
# struct Header {
#     char magic[4];      // 'FLhd'
#     uint32_t size;      // always 6
#     int16_t format;     // Internal file format
#     uint16_t num_channels;
#     uint16_t ppq;
# }
```

**Handling Version Incompatibilities**:

1. **Report Issues**: If a specific FL Studio version fails to parse, open an issue with the format version ([README.md:328-329]())
2. **Low-Level Access**: Use the event API directly if the high-level API fails ([docs/architecture/how-it-works.rst:36-40]())
3. **Test Assets**: Review [tests/assets/]() for example files from different versions

**Sources**: [README.md:78-80](), [docs/architecture/flp-format.rst:27-47](), [docs/limitations.rst:4-7]()

---

## Contributing to PyFLP

### How do I contribute?

```mermaid
graph TB
    START["I want to contribute"]
    
    subgraph "Preparation"
        READ_CONTRIB["Read contributing.html<br/>docs/contributing.rst"]
        READ_ARCH["Read architecture docs<br/>docs/architecture/"]
        SETUP["Setup environment<br/>See Wiki Page 5.1"]
    end
    
    subgraph "Choose Contribution Type"
        BUG["Fix a bug"]
        FEATURE["Add a feature"]
        DOCS["Improve documentation"]
        TESTS["Add tests"]
        REVERSE["Reverse engineer events"]
    end
    
    subgraph "Development Workflow"
        FORK["Fork repository"]
        BRANCH["Create feature branch"]
        CODE["Write code"]
        TEST["Run tests locally:<br/>pytest"]
        PRECOMMIT["Pre-commit checks:<br/>black, ruff, pyupgrade"]
        PR["Open Pull Request"]
    end
    
    subgraph "Code Quality Gates"
        CI["GitHub Actions CI:<br/>.github/workflows/test.yml"]
        MATRIX["Test matrix:<br/>3 OS × 6 Python versions"]
        COVERAGE["Codecov check:<br/>>85% coverage"]
        REVIEW["Code review"]
    end
    
    START --> READ_CONTRIB
    READ_CONTRIB --> READ_ARCH
    READ_ARCH --> SETUP
    
    SETUP --> BUG
    SETUP --> FEATURE
    SETUP --> DOCS
    SETUP --> TESTS
    SETUP --> REVERSE
    
    BUG --> FORK
    FEATURE --> FORK
    DOCS --> FORK
    TESTS --> FORK
    REVERSE --> FORK
    
    FORK --> BRANCH
    BRANCH --> CODE
    CODE --> TEST
    TEST --> PRECOMMIT
    PRECOMMIT --> PR
    
    PR --> CI
    CI --> MATRIX
    MATRIX --> COVERAGE
    COVERAGE --> REVIEW
```

**Key Contribution Areas**:

| Area | Skills Required | Entry Point |
|------|----------------|-------------|
| Bug fixes | Python, debugging | GitHub issues with `bug` label |
| Feature implementation | Python, reverse engineering | GitHub issues with `enhancement` label |
| Documentation | Technical writing | [docs/]() directory |
| Test coverage | Python, pytest | [tests/]() directory |
| Event reverse engineering | Binary analysis, FL Studio | See [guides/reversing.rst]() |

**Development Setup**:

Detailed setup instructions are in [Environment Setup](#5.1), but key steps:

```bash
# Clone and setup
git clone https://github.com/demberto/PyFLP
cd PyFLP
python -m pip install -e ".[dev]"

# Install pre-commit hooks
pre-commit install

# Run tests
pytest

# Check types
pyright
mypy pyflp
```

**Code Quality Requirements**:

All code must pass:
1. **black** formatter ([.pre-commit-config.yaml]())
2. **ruff** linter ([.pre-commit-config.yaml]())
3. **pyright** type checker
4. **pytest** test suite
5. **Coverage** > 85% ([README.md:70-74]())

**Reverse Engineering Contributions**:

To contribute new event discoveries:

1. **Use FLPEdit**: See [docs/guides/reversing.rst:10-20]() for the tool
2. **Follow Workflow**: [docs/guides/reversing.rst:41-52]()
3. **Document in Code**: Add type hints and docstrings
4. **Add Tests**: Create test assets in [tests/assets/]()

**Sources**: [docs/faq.rst:44-50](), [README.md:376-377](), [.all-contributorsrc:1-45]()

---

## Troubleshooting Common Issues

### Common Error: "ModuleNotFoundError: No module named 'pyflp'"

**Solution**: Install PyFLP:
```bash
python -m pip install -U pyflp
```

Requires Python 3.8+ or PyPy 3.8+ ([README.md:313]()).

---

### Common Error: Parsing fails with exception

**Diagnosis Path**:

```mermaid
graph TB
    ERROR["pyflp.parse() raises exception"]
    
    subgraph "Diagnostic Steps"
        CHECK1["Is file a valid FLP?<br/>Check header magic"]
        CHECK2["Is FL Studio version supported?<br/>Check project.format"]
        CHECK3["Is file corrupted?<br/>Open in FL Studio"]
        CHECK4["Is it a known issue?<br/>Search GitHub issues"]
    end
    
    subgraph "Actions"
        REPORT["Report issue with:<br/>- FLP format version<br/>- Full traceback<br/>- Minimal example"]
        LOWLEVEL["Try low-level event API:<br/>project._events"]
        WAIT["Wait for fix or<br/>contribute one"]
    end
    
    ERROR --> CHECK1
    CHECK1 --> CHECK2
    CHECK2 --> CHECK3
    CHECK3 --> CHECK4
    
    CHECK4 --> REPORT
    CHECK4 --> LOWLEVEL
    REPORT --> WAIT
    LOWLEVEL --> WAIT
```

**Debug Steps**:

```python
import pyflp

# 1. Check if file is valid FLP
try:
    project = pyflp.parse("my_file.flp")
except Exception as e:
    print(f"Parse error: {e}")
    # Report this with full traceback

# 2. Check format version
if project:
    print(f"Format: {project.format}")
    print(f"Channels: {project.channel_count}")
    print(f"PPQ: {project.ppq}")

# 3. Try low-level event access
if project:
    events = project._events  # EventTree instance
    print(f"Total events: {len(events)}")
    
    # Inspect first few events
    for idx, event in enumerate(events[:10]):
        print(f"Event {idx}: ID={event.id}, Type={type(event)}")
```

**Sources**: [README.md:328-329](), [docs/architecture/how-it-works.rst:36-40]()

---

### Issue: Modified FLP doesn't open in FL Studio

**Checklist**:

1. **Make Backups**: Always backup original files ([README.md:337-339]())
2. **Validate Save**: Check returned value from `pyflp.save()`
3. **Test Incrementally**: Make small changes and test each
4. **Check Event Ordering**: Event order matters but isn't always validated

```python
import pyflp

# Safe modification pattern
project = pyflp.parse("original.flp")

# Make ONE change at a time
project.channels[0].volume = 0.5

# Save to NEW file
pyflp.save(project, "modified.flp")

# Test in FL Studio before making more changes
```

**Sources**: [README.md:337-339]()

---

### Issue: "AttributeError" when accessing properties

**Cause**: Property may not exist for the specific model type or FL Studio version.

```python
import pyflp

project = pyflp.parse("file.flp")
channel = project.channels[0]

# Check what type of channel it is
print(type(channel).__name__)  # e.g., "Sampler", "Instrument"

# List available properties
props = [attr for attr in dir(channel) if not attr.startswith('_')]
print(props)

# Check if property exists before accessing
if hasattr(channel, 'sample_path'):
    print(channel.sample_path)
else:
    print("This channel type doesn't have sample_path")
```

**Common Type Confusion**:

| Property | Available On | Not Available On |
|----------|-------------|------------------|
| `sample_path` | `Sampler` | `Instrument`, `Automation`, `Layer` |
| `plugin` | `Instrument` | `Sampler`, `Automation` |
| `children` | `Layer` | `Sampler`, `Instrument` |

**Sources**: [pyflp/channel/\_\_init\_\_.py]()

---

## Summary Table: Quick Reference

| Question | Answer | More Info |
|----------|--------|-----------|
| Where to get help? | GitHub discussions, issues, or email | [Getting Help and Support](#getting-help-and-support) |
| Is feature X supported? | Check README feature table and model properties | [Feature Support](#feature-support-and-implementation-status) |
| Can I add/remove items? | No, only modify existing items | [Adding and Removing Items](#adding-and-removing-items) |
| Why is it slow? | Lazy evaluation, Python enums, construct overhead | [Performance](#performance-considerations) |
| Is it thread-safe? | No, use multiprocessing instead | [Thread Safety](#thread-safety-and-concurrency) |
| Which FL versions work? | FL 10-20 fully, others partially | [Version Compatibility](#fl-studio-version-compatibility) |
| How to contribute? | Read contributing guide, setup dev env | [Contributing](#contributing-to-pyflp) |
| Parse fails? | Check format, report issue with traceback | [Troubleshooting](#troubleshooting-common-issues) |

**Sources**: [docs/faq.rst:1-57](), [docs/limitations.rst:1-84](), [README.md:1-389]()