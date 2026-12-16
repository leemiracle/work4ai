<!-- source: DeepWiki mcp.deepwiki.com · repo godotengine/godot · page 5 Resource System · fetched 2026-11-12 -->

# Resource System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/io/json.cpp
- core/io/json.h
- core/io/resource.cpp
- core/io/resource.h
- core/io/resource_format_binary.cpp
- core/io/resource_format_binary.h
- core/io/resource_importer.cpp
- core/io/resource_importer.h
- core/io/resource_loader.cpp
- core/io/resource_loader.h
- core/io/resource_saver.cpp
- core/io/resource_saver.h
- core/math/expression.cpp
- core/math/expression.h
- core/object/worker_thread_pool.cpp
- core/object/worker_thread_pool.h
- core/templates/command_queue_mt.h
- core/variant/variant_parser.cpp
- core/variant/variant_parser.h
- doc/classes/JSON.xml
- doc/classes/Resource.xml
- doc/classes/ResourceFormatLoader.xml
- doc/classes/ResourceFormatSaver.xml
- doc/classes/ResourcePreloader.xml
- doc/classes/ResourceSaver.xml
- doc/classes/ViewportTexture.xml
- doc/classes/WorkerThreadPool.xml
- modules/raycast/SCsub
- modules/raycast/config.py
- modules/raycast/raycast_occlusion_cull.cpp
- modules/raycast/raycast_occlusion_cull.h
- scene/resources/resource_format_text.cpp
- scene/resources/resource_format_text.h
- servers/rendering/renderer_scene_occlusion_cull.cpp
- servers/rendering/renderer_scene_occlusion_cull.h
- thirdparty/embree/common/simd/arm/sse2neon.h

</details>



This page provides an overview of Godot's resource system: the data model, loading pipeline, caching, file formats, import system, and saving pipeline. It is intended as a map of how these subsystems connect.

Detailed treatment of each subsystem is in the child pages:

- For the `ResourceLoader` singleton and threaded loading, see [ResourceLoader](#5.1)
- For the `Resource` base class, see [Resource Class](#5.2)
- For caching internals, see [Resource Cache](#5.3)
- For the import pipeline, see [Resource Import System](#5.4)
- For the `ResourceSaver` singleton and savers, see [ResourceSaver](#5.5)

---

## What Is a Resource?

A **resource** is a reference-counted, serializable data object. Every resource:

- Inherits from `Resource` [core/io/resource.h:52-52]()
- Inherits from `RefCounted`, so it is freed automatically when all references drop to zero [doc/classes/Resource.xml:7-10]()
- Has a `resource_path` (e.g., `res://my_sprite.png`) that uniquely identifies it in the global cache [core/io/resource.cpp:79-116]()
- Can be saved to and loaded from disk via `ResourceSaver` and `ResourceLoader` [doc/classes/ResourceLoader.xml:7-8]()
- Emits a `changed` signal when its data changes [core/io/resource.cpp:49-60]()

Resources are the primary unit of data interchange in Godot: textures, meshes, animations, materials, scripts, and packed scenes are all resources.

**Sources:** [core/io/resource.h:52-188](), [doc/classes/Resource.xml:2-11](), [core/io/resource.cpp:49-116]()

---

## Major Components

**System Architecture Diagram**

```mermaid
graph TD
    subgraph "Public_API"
        RLS["ResourceLoader (singleton)"]
        RSS["ResourceSaver (singleton)"]
    end

    subgraph "Format_Handlers"
        RFL["ResourceFormatLoader (interface)"]
        RFS["ResourceFormatSaver (interface)"]
        RFLB["ResourceFormatLoaderBinary"]
        RFLT["ResourceFormatLoaderText"]
        RFSB["ResourceFormatSaverBinaryInstance"]
        RFST["ResourceFormatSaverText"]
        RFI["ResourceFormatImporter"]
    end

    subgraph "Data_Model"
        RES["Resource (base class)"]
        RCH["ResourceCache (static)"]
        RUID["ResourceUID"]
    end

    RLS -->|"queries"| RFL
    RLS -->|"checks"| RCH
    RSS -->|"queries"| RFS
    RFL -->|"subclass"| RFLB
    RFL -->|"subclass"| RFLT
    RFL -->|"subclass"| RFI
    RFS -->|"uses"| RFSB
    RFLB -->|"instantiates"| RES
    RFLT -->|"instantiates"| RES
    RLS -->|"resolves"| RUID
    RES -->|"registers in"| RCH
```

**Sources:** [core/io/resource_loader.h:48-143](), [core/io/resource_saver.h:36-104](), [core/io/resource.h:52-188](), [core/io/resource_importer.h:41-108](), [core/io/resource_format_binary.h:109-124](), [scene/resources/resource_format_text.cpp:31-181]()

---

## The Resource Class

`Resource` [core/io/resource.h:52-53]() is the base class for all Godot resources. Key fields and behaviors:

| Member | Type | Purpose |
|---|---|---|
| `path_cache` | `String` | Canonical `res://` path; key into `ResourceCache` [core/io/resource.h:73]() |
| `scene_unique_id` | `String` | ID within a `.tscn` or `.scn` file (e.g., `AbCd1`) [core/io/resource.h:74]() |
| `name` | `String` | Optional human-readable label [core/io/resource.h:72]() |
| `local_to_scene` | `bool` | If true, resource is duplicated per scene instance [core/io/resource.h:88]() |

### Path and Cache Registration

`Resource::set_path()` [core/io/resource.cpp:79-116]() atomically:
1. Removes the old path entry from `ResourceCache::resources` [core/io/resource.cpp:92-93]()
2. Checks whether the new path is already occupied [core/io/resource.cpp:97-99]()
3. Registers the new path in `ResourceCache::resources` [core/io/resource.cpp:110-112]()

### Built-in Resources

A resource is "built-in" (embedded in another file) when it lacks a standalone file path on disk. These are identified by `is_built_in()` [core/io/resource.h:147]() and use unique IDs generated via `Resource::generate_scene_unique_id()` [core/io/resource.cpp:133-169]().

### Duplication

`Resource::duplicate()` performs a shallow or deep copy [doc/classes/Resource.xml:58-71]():

- **Shallow**: copies exported properties; sub-resources are shared.
- **Deep** (`p_deep = true`): recursively duplicates sub-resources [doc/classes/Resource.xml:64-64]().
- **`duplicate_deep()`**: extends deep copy control with `ResourceDeepDuplicateMode` [core/io/resource.h:155]().

### Change Notification

`Resource::emit_changed()` [core/io/resource.cpp:49-60]() emits the `changed` signal. During threaded loading, if not on the main thread, it notifies `ResourceLoader::resource_changed_emit()` to handle the emission [core/io/resource.cpp:54-57]().

**Sources:** [core/io/resource.cpp:41-196](), [core/io/resource.h:52-188](), [doc/classes/Resource.xml:2-115]()

---

## ResourceCache

`ResourceCache` [core/io/resource.h:70-70]() (referenced as a friend in `Resource`) manages a global map of all currently live resources.

```mermaid
graph LR
    subgraph "ResourceCache_Entity"
        MAP["resources: HashMap&lt;String, Resource*&gt;"]
        LOCK["lock: Mutex"]
    end
    RL["ResourceLoader::load()"] -->|"ResourceLoader::get_cached_ref(path)"| MAP
    RS["Resource::set_path()"] -->|"ResourceCache::resources[path] = this"| MAP
    RD["Resource::~Resource()"] -->|"ResourceCache::resources.erase(path)"| MAP
```

Access to the map is protected by `ResourceCache::lock` [core/io/resource.cpp:89-89]().

**Sources:** [core/io/resource.h:70-70](), [core/io/resource.cpp:89-113](), [doc/classes/Resource.xml:9-9]()

---

## ResourceLoader

`ResourceLoader` [core/io/resource_loader.h:103-103]() is a singleton that routes load requests to registered `ResourceFormatLoader` instances.

### Registration

Loaders are stored in a fixed-size array `loader[MAX_LOADERS]` (64 slots) [core/io/resource_loader.cpp:58-60](). They are registered via `ResourceLoader::add_resource_format_loader()` [doc/classes/ResourceLoader.xml:17-25]().

### Cache Modes

`ResourceLoader::CacheMode` controls whether existing cache entries are used or replaced [core/io/resource_loader.h:114-120]():

| Mode | Behavior |
|---|---|
| `CACHE_MODE_IGNORE` | Neither the main resource nor its sub-resources use the cache [core/io/resource_loader.h:115]() |
| `CACHE_MODE_REUSE` | Cache entries are used if present (default) [core/io/resource_loader.h:116]() |
| `CACHE_MODE_REPLACE` | Existing cached resource data is refreshed from disk [core/io/resource_loader.h:117]() |

### Threaded Loading

`ResourceLoader` supports asynchronous loading via `ThreadLoadStatus` [core/io/resource_loader.h:121-126]():

- `THREAD_LOAD_IN_PROGRESS`: Resource is still being processed [core/io/resource_loader.h:123]().
- `THREAD_LOAD_LOADED`: Loading is complete [core/io/resource_loader.h:125]().

**Sources:** [core/io/resource_loader.h:48-311](), [core/io/resource_loader.cpp:58-145](), [doc/classes/ResourceLoader.xml:1-115]()

---

## ResourceFormatLoader

`ResourceFormatLoader` [core/io/resource_loader.h:48-49]() is the abstract interface for format-specific loaders.

**ResourceFormatLoader Hierarchy**

```mermaid
classDiagram
    class ResourceFormatLoader {
        +_get_recognized_extensions()
        +_recognize_path(path, type)
        +_handles_type(type)
        +_load(path, original_path, use_sub_threads, cache_mode)
    }
    class ResourceFormatLoaderBinary {
        +load()
    }
    class ResourceFormatLoaderText {
        +load()
    }
    class ResourceFormatImporter {
        +load()
    }
    ResourceFormatLoader <|-- ResourceFormatLoaderBinary
    ResourceFormatLoader <|-- ResourceFormatLoaderText
    ResourceFormatLoader <|-- ResourceFormatImporter
```

**Sources:** [core/io/resource_loader.h:48-95](), [core/io/resource_loader.cpp:62-182]()

---

## File Formats

### Text Format (`.tres` / `.tscn`)
Handled by `ResourceLoaderText` [scene/resources/resource_format_text.cpp:44-46](). It uses `VariantParser` to process human-readable tags like `[ext_resource]` [scene/resources/resource_format_text.cpp:126-126]() and `[sub_resource]` [scene/resources/resource_format_text.cpp:105-105]().

### Binary Format (`.res` / `.scn`)
Handled by `ResourceLoaderBinary` [core/io/resource_format_binary.h:38-38](). It uses a compact binary stream with a versioned format (current version `FORMAT_VERSION = 6`) [core/io/resource_format_binary.cpp:99-99]().

**Sources:** [scene/resources/resource_format_text.cpp:1-181](), [core/io/resource_format_binary.cpp:46-102]()

---

## Resource Import System

`ResourceImporter` [core/io/resource_importer.h:110-111]() is the base class for converting external assets (like `.png` or `.obj`) into Godot-native resources. The `ResourceFormatImporter` [core/io/resource_importer.h:41-42]() acts as a bridge, allowing `ResourceLoader` to handle these external files by looking up their imported counterparts via `_get_path_and_type()` [core/io/resource_importer.cpp:44-156]().

**Sources:** [core/io/resource_importer.h:41-158](), [core/io/resource_importer.cpp:44-156]()

---

## ResourceSaver

`ResourceSaver` [core/io/resource_saver.h:103-103]() is the singleton for persisting resources. It uses `ResourceFormatSaver` implementations to write data to disk.

Key methods include `ResourceSaver::save()` [core/io/resource_saver.cpp:102-155]() which iterates through registered savers to find one that can `recognize()` [core/io/resource_saver.cpp:113-113]() the resource and its target path.

**Sources:** [core/io/resource_saver.h:36-104](), [core/io/resource_saver.cpp:1-155]()

---

## Resource UID System

Godot uses a Unique Identifier (UID) system to maintain resource links even if files are moved or renamed. `ResourceFormatLoader::get_resource_uid()` [core/io/resource_loader.cpp:118-129]() retrieves these IDs. If a custom implementation isn't provided, it attempts to read a `.uid` sidecar file [core/io/resource_loader.cpp:123-127]().

**Sources:** [core/io/resource_loader.cpp:118-134](), [core/io/resource_loader.h:85-86]()

---

