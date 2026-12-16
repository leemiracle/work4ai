<!-- source: DeepWiki mcp.deepwiki.com · repo demberto/PyFLP · page 4 User Guide · fetched 2026-11-16 -->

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

