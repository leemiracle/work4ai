<!-- source: DeepWiki mcp.deepwiki.com · repo bevyengine/bevy · page 4 Asset System · fetched 2026-11-12 -->

# Asset System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- _release-content/migration-guides/load_source_asset_typed.md
- _release-content/migration-guides/transformed_asset_from_loaded.md
- crates/bevy_asset/src/assets.rs
- crates/bevy_asset/src/handle.rs
- crates/bevy_asset/src/id.rs
- crates/bevy_asset/src/io/file/mod.rs
- crates/bevy_asset/src/io/source.rs
- crates/bevy_asset/src/lib.rs
- crates/bevy_asset/src/loader.rs
- crates/bevy_asset/src/loader_builders.rs
- crates/bevy_asset/src/meta.rs
- crates/bevy_asset/src/path.rs
- crates/bevy_asset/src/processor/mod.rs
- crates/bevy_asset/src/processor/process.rs
- crates/bevy_asset/src/processor/tests.rs
- crates/bevy_asset/src/reflect.rs
- crates/bevy_asset/src/saver.rs
- crates/bevy_asset/src/server/info.rs
- crates/bevy_asset/src/server/loaders.rs
- crates/bevy_asset/src/server/mod.rs
- crates/bevy_asset/src/transformer.rs
- crates/bevy_render/src/texture/mod.rs
- examples/asset/asset_decompression.rs
- examples/asset/custom_asset_reader.rs
- examples/asset/processing/asset_processing.rs

</details>



The Asset System provides asynchronous loading and management of game assets (textures, models, audio, etc.) from various sources. Assets are loaded via [`AssetServer`], stored in [`Assets<T>`] collections, and referenced through handle-based pointers [crates/bevy_asset/src/lib.rs:1-17]().

**Key Components**:
- [`AssetServer`] [crates/bevy_asset/src/server/mod.rs:66-68](): Coordinates async loading, manages [`AssetLoaders`] [crates/bevy_asset/src/server/mod.rs:73](), and tracks load states [crates/bevy_asset/src/server/mod.rs:50-51]().
- [`Assets<T>`] [crates/bevy_asset/src/assets.rs:115-119](): Typed storage for loaded assets with generational indexing via [`AssetIndexAllocator`] [crates/bevy_asset/src/assets.rs:45-54]().
- [`Handle<T>`] [crates/bevy_asset/src/handle.rs:98-122](): Reference-counted smart pointer that keeps assets alive and provides ID-based lookup [crates/bevy_asset/src/lib.rs:13-16]().
- [`AssetLoader`] [crates/bevy_asset/src/loader.rs:32-52](): Trait for converting bytes from a [`Reader`] into typed assets.
- [`AssetPath`] [crates/bevy_asset/src/path.rs:54-61](): Virtual filesystem path with optional source and label [crates/bevy_asset/src/path.rs:17-25]().

**Core Capabilities**:
- **Asynchronous loading**: Uses task pools and `async` tasks for non-blocking I/O [crates/bevy_asset/src/lib.rs:12-15]().
- **Reference counting**: Prevents premature unloading while handles exist; assets are freed when counts hit zero [crates/bevy_asset/src/lib.rs:81-83]().
- **Dependency tracking**: Automatically tracks nested assets and recursive load states [crates/bevy_asset/src/server/info.rs:25-37]().
- **Asset hot reloading**: Updates assets when source files change via the file watcher backend [crates/bevy_asset/src/lib.rs:55-64]().
- **Asset processing pipeline**: Build-time optimization for artist-authored content [crates/bevy_asset/src/processor/mod.rs:1-38]().
- **Pluggable I/O**: Support for multiple storage backends including filesystem and memory [crates/bevy_asset/src/server/mod.rs:50-51]().

For loading mechanics, handle references, and event dispatch, see [Asset Loading and Handles](#4.1). For implementing custom loaders and handling formats, see [Asset Loaders and Formats](#4.2). For asset transformation and processing workflows, see [Asset Processing Pipeline](#4.3). For I/O layers and source backends, see [Asset I/O and Sources](#4.4).

Sources: [crates/bevy_asset/src/lib.rs:1-17](), [crates/bevy_asset/src/server/mod.rs:50-76](), [crates/bevy_asset/src/assets.rs:45-54](), [crates/bevy_asset/src/handle.rs:98-122](), [crates/bevy_asset/src/loader.rs:32-52](), [crates/bevy_asset/src/path.rs:17-61]()

## Core Architecture

The asset system consists of three primary code structures: [`AssetServer`] orchestrates loading, [`Assets<T>`] collections store loaded data, and [`Handle<T>`] references provide safe access [crates/bevy_asset/src/lib.rs:12-17]().

Diagram: Component Interaction Overview
```mermaid
graph TB
    subgraph User["User Code Space"]
    System["fn setup(asset_server: Res<AssetServer>)"]
    end
    
    subgraph Server["AssetServer Entity Space"]
    Load["AssetServer::load<A>(path)"]
    Loaders["AssetLoaders"]
    Sources["AssetSources"]
    end
    
    subgraph Storage["Assets<T> Storage Space"]
    Dense["DenseAssetStorage<A>"]
    Index["AssetIndexAllocator"]
    Provider["AssetHandleProvider"]
    end
    
    subgraph Handles["Handle System Space"]
    Strong["Handle::Strong(Arc<StrongHandle>)"]
    Uuid["Handle::Uuid(Uuid, PhantomData)"]
    end
    
    System -->|"1. load()"| Load
    Load -->|"2. spawn task"| Loaders
    Loaders -->|"3. run loader"| Sources
    Sources -->|"4. read bytes"| Loaders
    Load -->|"5. return Handle"| Strong
    Strong -->|"6. ref counted"| Provider
    Provider -->|"7. allocate index"| Index
    Dense -->|"8. store asset"| Index
    Strong -->|"9. on drop"| Provider
```

Sources: [crates/bevy_asset/src/server/mod.rs:62-76](), [crates/bevy_asset/src/assets.rs:46-119](), [crates/bevy_asset/src/handle.rs:22-115]()

### AssetServer

[`AssetServer`] is the central coordination point for asset loading. It is a cloneable resource backed by `Arc<AssetServerData>`, enabling parallel access from multiple systems [crates/bevy_asset/src/server/mod.rs:61-68]().

The server tracks all asset load states in [`AssetInfos`], which maps [`AssetPath`] to [`AssetIndex`] and maintains per-asset metadata including dependencies and load progress [crates/bevy_asset/src/server/info.rs:122-141]().

For deep dives into `AssetServer::load`, load states, and `AssetEvent` streams, see [Asset Loading and Handles](#4.1).

Sources: [crates/bevy_asset/src/server/mod.rs:62-155](), [crates/bevy_asset/src/server/info.rs:122-141]()

### Assets Collections

[`Assets<T>`] is a resource that stores loaded assets of type `T`, providing generational runtime indexing via [`AssetIndex`] [crates/bevy_asset/src/assets.rs:18-26](). [`DenseAssetStorage<A>`] uses a vector-based layout combined with [`AssetIndexAllocator`] to recycle identifiers and prevent use-after-free bugs [crates/bevy_asset/src/assets.rs:45-119]().

Procedural assets can be manually injected into collections using [`Assets::add`] [crates/bevy_asset/src/lib.rs:65-69]().

Sources: [crates/bevy_asset/src/assets.rs:18-119]()

### Handle System

[`Handle<A>`] is a smart pointer to assets with reference-counted (`Handle::Strong`) and static (`Handle::Uuid`) variants [crates/bevy_asset/src/handle.rs:115-122](). When a strong handle is cloned, its inner [`StrongHandle`] reference count increments; dropping the final handle triggers cleanup through [`AssetHandleProvider`] [crates/bevy_asset/src/handle.rs:22-96]().

Diagram: Handle Lifecycle
```mermaid
graph TB
    subgraph HandleEnum["Handle<A: Asset>"]
    Strong["Handle::Strong(Arc<StrongHandle>)"]
    Uuid["Handle::Uuid(Uuid, PhantomData)"]
    end
    
    subgraph StrongHandleData["StrongHandle"]
    Index["index: AssetIndex"]
    TypeId["type_id: TypeId"]
    DropSender["drop_sender: Sender<DropEvent>"]
    end
    
    subgraph Provider["AssetHandleProvider"]
    Allocator["AssetIndexAllocator"]
    DropReceiver["drop_receiver"]
    end
    
    Strong --> StrongHandleData
    StrongHandleData --> DropSender
    DropSender -.->|"on Arc::drop"| DropReceiver
    DropReceiver -.->|"track_assets"| Removal["recycle()"]
```

For complete reference counting mechanics, weak handles, and handle lifecycle details, see [Asset Loading and Handles](#4.1).

Sources: [crates/bevy_asset/src/handle.rs:22-122](), [crates/bevy_asset/src/assets.rs:46-89]()

---

## Sub-Topics and Child Pages

- **[Asset Loading and Handles](#4.1)**: Covers `AssetServer::load`, strong and weak reference semantics, reference counting drop events, load states, and `AssetEvent` emission.
- **[Asset Loaders and Formats](#4.2)**: Explains the [`AssetLoader`] trait, [`LoadContext`] usage, labeled sub-assets, image format support in `bevy_image`, and glTF loading via `bevy_gltf`.
- **[Asset Processing Pipeline](#4.3)**: Documents [`AssetProcessor`], the [`Process`] trait, [`LoadTransformAndSave`], transaction logging, and processed asset modes.
- **[Asset I/O and Sources](#4.4)**: Details `AssetReader` and `AssetWriter` traits, `AssetSource` backend configurations, hot-reloading watchers, and the structure of the `assets/` directory.

Sources: [crates/bevy_asset/src/lib.rs:1-97](), [crates/bevy_asset/src/loader.rs:32-52](), [crates/bevy_asset/src/processor/mod.rs:1-101](), [crates/bevy_asset/src/io/source.rs:117-149]()

---

