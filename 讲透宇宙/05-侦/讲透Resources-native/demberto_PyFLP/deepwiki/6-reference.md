<!-- source: DeepWiki mcp.deepwiki.com · repo demberto/PyFLP · page 6 Reference · fetched 2026-11-16 -->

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

