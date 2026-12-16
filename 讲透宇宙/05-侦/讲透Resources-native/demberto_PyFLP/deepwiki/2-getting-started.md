<!-- source: DeepWiki mcp.deepwiki.com · repo demberto/PyFLP · page 2 Getting Started · fetched 2026-11-16 -->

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

