<!-- source: DeepWiki mcp.deepwiki.com · repo demberto/PyFLP · page 3 Core Architecture · fetched 2026-11-16 -->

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

