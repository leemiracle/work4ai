<!-- source: DeepWiki mcp.deepwiki.com · repo FyroxEngine/Fyrox · page 3 Resource Management · fetched 2026-11-12 -->

# Resource Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- fyrox-resource/src/builtin.rs
- fyrox-resource/src/constructor.rs
- fyrox-resource/src/graph.rs
- fyrox-resource/src/lib.rs
- fyrox-resource/src/manager.rs
- fyrox-resource/src/registry.rs
- fyrox-resource/src/state.rs
- fyrox-resource/src/untyped.rs
- fyrox-sound/src/buffer/mod.rs
- fyrox-sound/src/renderer/hrtf.rs

</details>



This page covers the `fyrox-resource` crate: the types, traits, and infrastructure used to identify, load, cache, and manage the lifecycle of all asset types in the engine. For documentation on specific asset types such as `Model`, `Texture`, `SoundBuffer`, and `Material`, see [Asset Types](#3.2). For how `ResourceManager` is initialized and registered loaders are set up during engine startup, see [Engine and Executor](#7.1).

---

## Purpose and Scope

The `fyrox-resource` crate provides a type-erased, UUID-based, asynchronous resource system. Its responsibilities are:

- Defining the core traits that all resource data types must implement (`ResourceData`, `TypedResourceData`)
- Wrapping resource data in smart pointer handles (`UntypedResource`, `Resource<T>`) that can be shared, cloned, and awaited
- Tracking load state via a state machine (`ResourceState`)
- Maintaining a registry of `UUID → file path` mappings (`ResourceRegistry`)
- Routing load requests through pluggable loaders (`ResourceLoader`)
- Supporting built-in (executable-embedded) resources alongside external (file system) ones

---

## Core Traits

### `ResourceData`

All resource data types must implement `ResourceData`, defined in [fyrox-resource/src/lib.rs:73-93]().

| Method | Purpose |
|---|---|
| `type_uuid()` | Returns the unique type UUID of the resource data |
| `save(path)` | Serializes data back to a file (optional) |
| `can_be_saved()` | Whether `save` is supported |
| `try_clone_box()` | Optional clone via type erasure |

### `TypedResourceData`

A blanket-implemented extension trait requiring `ResourceData + Default + TypeUuidProvider`. Any type implementing all three automatically implements `TypedResourceData`, which is required for use with `Resource<T>`. Defined in [fyrox-resource/src/lib.rs:99-101]().

---

## Resource Handles

**Resource type hierarchy — code entities**

```mermaid
classDiagram
    class "UntypedResource" {
        +Arc~Mutex~ResourceHeader~~
        +resource_uuid() Uuid
        +lock() MutexGuard~ResourceHeader~
        +is_ok() bool
        +is_loading() bool
        +commit(state)
        +try_cast~T~() Option~Resource~T~~
    }

    class "Resource~T~" {
        +untyped: UntypedResource
        +phantom: PhantomData~T~
        +data_ref() ResourceDataRef~T~
        +state() ResourceHeaderGuard~T~
        +is_ok() bool
        +resource_uuid() Uuid
    }

    class "ResourceHeader" {
        +uuid: Uuid
        +kind: ResourceKind
        +state: ResourceState
    }

    class "ResourceState" {
        Unloaded
        Pending wakers
        LoadError path error
        Ok data
    }

    class "ResourceKind" {
        Embedded
        External
    }

    "Resource~T~" --> "UntypedResource" : wraps
    "UntypedResource" --> "ResourceHeader" : Arc~Mutex~
    "ResourceHeader" --> "ResourceState" : contains
    "ResourceHeader" --> "ResourceKind" : contains
```

Sources: [fyrox-resource/src/lib.rs:180-478](), [fyrox-resource/src/untyped.rs:56-630](), [fyrox-resource/src/state.rs:275-297]()

### `UntypedResource`

Defined in [fyrox-resource/src/untyped.rs:257-260](). It is an `Arc<Mutex<ResourceHeader>>` behind a newtype. Because it wraps a shared pointer, cloning produces another handle to the same underlying data — not a copy.

Key behaviors:
- Implements `Future`: `.await` on an `UntypedResource` blocks (asynchronously) until the state is no longer `Pending`.
- Equality is pointer equality (`Arc::ptr_eq`), so two handles to the same resource are equal regardless of their state.
- Serialization writes only the UUID; deserialization resolves back to a shared instance via `ResourceManager`.

### `Resource<T>`

A typed wrapper around `UntypedResource` ([fyrox-resource/src/lib.rs:192-196]()). It performs runtime type checks at construction and when accessing data. Like `UntypedResource`, it implements `Future` and returns `Result<Self, LoadError>`.

Access to the inner data is via `data_ref()`, which returns a `ResourceDataRef<'_, T>`. Dereferencing panics if the resource is not in `ResourceState::Ok`.

### `ResourceKind`

Defined in [fyrox-resource/src/untyped.rs:57-72](). Controls serialization behavior:

| Variant | Behavior |
|---|---|
| `Embedded` | Data is serialized inline with the resource handle |
| `External` | Only the UUID is serialized; data is loaded from a file on demand |

---

## Resource State Machine

**ResourceState transitions**

```mermaid
stateDiagram-v2
    [*] --> "Unloaded" : new_unloaded()
    "Unloaded" --> "Pending" : request_resource()
    "Pending" --> "Ok" : commit_ok(data)
    "Pending" --> "LoadError" : commit_error(path, error)
    "LoadError" --> "Pending" : reload / switch_to_pending_state()
    "Ok" --> "Pending" : reload / switch_to_pending_state()
```

Sources: [fyrox-resource/src/state.rs:275-467]()

`ResourceState` is an enum with four variants:

| Variant | Meaning |
|---|---|
| `Unloaded` | Handle exists, no load requested |
| `Pending { wakers }` | Load in progress; wakers are notified on completion |
| `LoadError { path, error }` | Load failed; error is wrapped in `LoadError` |
| `Ok { data }` | Loaded; `data` is a `ResourceDataWrapper(Box<dyn ResourceData>)` |

The `commit()` method transitions out of `Pending`, draining and waking all registered futures.

---

## Resource Manager

### Structure

**ResourceManager and ResourceManagerState — code entities**

```mermaid
classDiagram
    class "ResourceManager" {
        +state: Arc~Mutex~ResourceManagerState~~
        +request~T~(path) Resource~T~
        +find~T~(path) Resource~T~
        +request_untyped(path) UntypedResource
        +register(resource, path) Result
        +reload_resources()
        +update_or_load_registry()
        +add_loader~T~(loader) Option~T~
        +register_built_in_resource(resource)
        +move_resource(resource, new_path, overwrite)
    }

    class "ResourceManagerState" {
        +loaders: Arc~Mutex~ResourceLoadersContainer~~
        +event_broadcaster: ResourceEventBroadcaster
        +constructors_container: ResourceConstructorContainer
        +built_in_resources: BuiltInResourcesContainer
        +resource_io: Arc~dyn ResourceIo~
        +resource_registry: Arc~Mutex~ResourceRegistry~~
        -resources: Vec~TimedEntry~UntypedResource~~
        -task_pool: Arc~TaskPool~
        -watcher: Option~FileSystemWatcher~
    }

    "ResourceManager" --> "ResourceManagerState" : Arc~Mutex~
```

Sources: [fyrox-resource/src/manager.rs:85-122]()

`ResourceManager` is a cheaply cloneable handle (`Arc<Mutex<ResourceManagerState>>`). Locking is done via `state()` which calls `safe_lock()` internally.

`ResourceManagerState` owns:
- `loaders` — registered `ResourceLoader` implementations, keyed by file extension
- `resources` — the live resource cache as `Vec<TimedEntry<UntypedResource>>`
- `resource_registry` — the `UUID → path` database
- `task_pool` — async task pool for spawning load operations
- `built_in_resources` — in-process resources not loaded from disk
- `watcher` — optional file system watcher for hot-reload

### Key Methods

| Method | Behavior |
|---|---|
| `request<T>(path)` | Looks up or creates a resource handle and begins loading if not already in progress |
| `find<T>(path)` | Returns an existing or new `Unloaded` handle without triggering a load |
| `request_resource(&mut resource)` | Begins loading an already-constructed handle |
| `register(resource, path)` | Registers a newly created resource in the registry and writes its metadata file |
| `update_or_load_registry()` | Scans the project folder (or loads an existing registry on WASM) |
| `reload_resources()` | Forces all loaded resources to reload; async, heavy operation |
| `move_resource(resource, new_path, overwrite)` | Moves a resource file and updates registry and metadata |

Sources: [fyrox-resource/src/manager.rs:376-924]()

### Request Flow

**Resource request flow — code entities**

```mermaid
sequenceDiagram
    participant "caller"
    participant "ResourceManager"
    participant "ResourceManagerState"
    participant "ResourceRegistry"
    participant "ResourceLoadersContainer"
    participant "TaskPool"
    participant "ResourceLoader"

    "caller" ->> "ResourceManager": request~T~(path)
    "ResourceManager" ->> "ResourceManagerState": state().request(path)
    "ResourceManagerState" ->> "ResourceRegistry": uuid for path
    "ResourceManagerState" ->> "ResourceManagerState": check live cache
    alt "not in cache"
        "ResourceManagerState" ->> "ResourceManagerState": create UntypedResource (Pending)
        "ResourceManagerState" ->> "ResourceLoadersContainer": find loader by extension
        "ResourceManagerState" ->> "TaskPool": spawn loader future
        "TaskPool" ->> "ResourceLoader": load(path, io)
        "ResourceLoader" -->> "TaskPool": LoaderPayload
        "TaskPool" -->> "ResourceManagerState": commit_ok(data) / commit_error(...)
    end
    "ResourceManagerState" -->> "ResourceManager": UntypedResource
    "ResourceManager" -->> "caller": Resource~T~
```

Sources: [fyrox-resource/src/manager.rs:588-621]()

---

## Resource Registry

The `ResourceRegistry` ([fyrox-resource/src/registry.rs:315-333]()) maintains a persistent `BTreeMap<Uuid, PathBuf>` mapping. It is serialized as a RON file at `data/resources.registry` by default (`ResourceRegistry::DEFAULT_PATH`).

### Scanning

`ResourceRegistry::scan()` ([fyrox-resource/src/registry.rs:482-562]()) walks the project directory, identifies files with registered extensions, and reads or creates `.meta` sidecar files (`ResourceMetadata`). Each `.meta` file stores the resource's UUID. If no `.meta` exists, a random UUID is generated and saved.

### Status

The registry uses `ResourceRegistryStatusFlag` ([fyrox-resource/src/registry.rs:125-176]()) which itself implements `Future`. Code that needs the registry to be ready before accessing resources can `.await` the flag.

| Status | Meaning |
|---|---|
| `Unknown` | Registry not yet initialized; resource requests will fail immediately |
| `Loading` | Registry scan/load in progress |
| `Loaded` | Ready for use |

### Mutation via `ResourceRegistryRefMut`

Mutations go through `registry.modify()` which returns a `ResourceRegistryRefMut`. On `Drop`, if any changes were made, the registry is automatically saved to disk ([fyrox-resource/src/registry.rs:304-310]()).

Key operations on `ResourceRegistryRefMut`:

| Method | Effect |
|---|---|
| `register(uuid, path)` | Adds a `UUID → path` entry |
| `unregister(uuid)` | Removes an entry by UUID |
| `write_metadata(uuid, path)` | Creates a `.meta` file and registers the UUID |
| `remove_metadata(path)` | Deletes the `.meta` file and unregisters the entry |

Sources: [fyrox-resource/src/registry.rs:181-310]()

---

## Built-in Resources

Built-in resources have their data embedded directly in the executable (e.g., using `include_bytes!`). They are useful for engine-internal defaults (default textures, shaders, etc.).

Types involved:

| Type | File | Role |
|---|---|---|
| `BuiltInResource<T>` | [fyrox-resource/src/builtin.rs:141-191]() | Typed wrapper with an id path and resource handle |
| `UntypedBuiltInResource` | [fyrox-resource/src/builtin.rs:69-79]() | Type-erased version |
| `BuiltInResourcesContainer` | [fyrox-resource/src/builtin.rs:207-258]() | `FxHashMap<PathBuf, UntypedBuiltInResource>` |
| `DataSource` | [fyrox-resource/src/builtin.rs:35-57]() | Holds the raw embedded bytes and file extension |

The macro `embedded_data_source!` ([fyrox-resource/src/builtin.rs:62-66]()) combines `include_bytes!` with `DataSource::new` to avoid writing the path twice.

Registration:

```
resource_manager.register_built_in_resource(BuiltInResource::new_no_source(id, resource))
```

After registration, `resource_manager.request::<T>(id)` works as normal. The manager resolves the id to the pre-loaded instance from `built_in_resources` rather than dispatching a loader.

Sources: [fyrox-resource/src/builtin.rs]()

---

## Resource Constructors

`ResourceConstructorContainer` ([fyrox-resource/src/constructor.rs:48-104]()) maps `Uuid → Box<dyn FnMut() -> Box<dyn ResourceData>>`. It is used during deserialization of embedded resources: when reading a scene file, the type UUID stored in the file is looked up here to construct a default instance into which the data can then be deserialized.

| Method | Effect |
|---|---|
| `add::<T>()` | Registers a default constructor for `T: ResourceData + Default + TypeUuidProvider` |
| `try_create(type_uuid)` | Creates a `Box<dyn ResourceData>` for the given UUID, or returns `None` |

Sources: [fyrox-resource/src/constructor.rs:48-104]()

---

## Resource Dependency Graph

`ResourceDependencyGraph` ([fyrox-resource/src/graph.rs:91-115]()) builds a tree of resource dependencies by using reflection (`collect_used_resources` from [fyrox-resource/src/lib.rs:604-696]()) to walk the fields of a loaded resource and collect any nested `UntypedResource` fields.

```mermaid
graph TD
    "ResourceDependencyGraph" --> "root: ResourceGraphNode"
    "ResourceGraphNode" --> "resource: UntypedResource"
    "ResourceGraphNode" --> "children: Vec~ResourceGraphNode~"
    "children: Vec~ResourceGraphNode~" --> "ResourceGraphNode"
```

`collect_used_resources` uses the `Reflect` trait to iterate fields recursively, skipping large numeric `Vec` types for performance. It handles arrays, hash maps, `InheritableVariable`, and plain struct fields. This enables tools like the editor's asset browser and export pipeline to know what files a scene or model depends on.

Sources: [fyrox-resource/src/graph.rs](), [fyrox-resource/src/lib.rs:604-696]()

---

## Serialization Behavior

Resources serialize differently based on their `ResourceKind`:

| Kind | Write | Read |
|---|---|---|
| `External` | Writes UUID only | Reads UUID, calls `resource_manager.state().request_resource(self)` |
| `Embedded` | Writes UUID + type UUID + full data | Reads data using `ResourceConstructorContainer`, then deserializes |

The `ResourceManager` instance must be registered in the visitor's blackboard before deserialization, or the process will panic with `"Resource manager must be available when deserializing resources!"`. See [fyrox-resource/src/untyped.rs:331-366]().

---

## Resource IO Abstraction

All file access goes through the `ResourceIo` trait ([fyrox-resource/src/io.rs]()), allowing the resource system to work on platforms without a conventional file system (e.g., WebAssembly). The concrete implementation for desktop platforms is `FsResourceIo`.

The `resource_io` field on `ResourceManagerState` is the single point through which all loaders and registry operations access the underlying storage.

---

