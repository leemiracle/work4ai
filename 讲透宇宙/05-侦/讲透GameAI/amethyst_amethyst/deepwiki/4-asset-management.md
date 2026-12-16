<!-- source: DeepWiki mcp.deepwiki.com · repo amethyst/amethyst · page 4 Asset Management · fetched 2026-11-12 -->

# Asset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Cargo.toml
- amethyst_animation/Cargo.toml
- amethyst_assets/Cargo.toml
- amethyst_assets/src/asset.rs
- amethyst_assets/src/lib.rs
- amethyst_assets/src/loader.rs
- amethyst_assets/src/simple_importer.rs
- amethyst_assets/src/storage.rs
- amethyst_audio/Cargo.toml
- amethyst_config/Cargo.toml
- amethyst_controls/Cargo.toml
- amethyst_core/Cargo.toml
- amethyst_derive/Cargo.toml
- amethyst_gltf/Cargo.toml
- amethyst_input/Cargo.toml
- amethyst_rendy/Cargo.toml
- amethyst_tiles/Cargo.toml
- amethyst_ui/Cargo.toml
- amethyst_utils/Cargo.toml
- amethyst_window/Cargo.toml

</details>



This page documents Amethyst's asset management system, which is responsible for loading, processing, and storing game assets. The asset system enables asynchronous loading of game resources such as textures, meshes, sounds, and other data files, with support for hot-reloading during development.

For information about GLTF assets specifically, see [GLTF Support](#4.2).

## Core Concepts

The asset management system in Amethyst is built around several key abstractions:

- **Assets**: Game resources that are loaded from files or generated at runtime
- **Handles**: References to assets that may still be loading
- **Storage**: Containers that store loaded assets and manage their lifecycle
- **Formats**: Converters that transform raw bytes into usable asset data
- **Processors**: Systems that transform intermediate data into final assets

Sources: [amethyst_assets/src/lib.rs:1-67]()

## Asset System Architecture

```mermaid
flowchart TD
    AF["Asset File"]
    AL["DefaultLoader"]
    PQ["ProcessingQueue"]
    APS["AssetProcessorSystem"]
    AS["AssetStorage"]
    HC["Handle\<T>"]
    F["Format"]
    GC["Game Code"]

    AF -->|"Bytes"| F
    F -->|"Asset::Data"| AL
    AL -->|"Enqueues"| PQ
    PQ -->|"Processes"| APS
    APS -->|"Stores"| AS
    AL -->|"Creates"| HC
    HC -->|"References"| AS
    GC -->|"Uses"| HC
    GC -->|"Queries"| AS
```

The asset system follows a pipeline architecture. Raw asset files are loaded and converted by a `Format` implementation into an intermediate representation (`Asset::Data`). The `DefaultLoader` enqueues this data into a `ProcessingQueue`, which is then processed by an `AssetProcessorSystem` into the final asset type. Assets are stored in type-specific `AssetStorage` containers, and are accessed through `Handle<T>` references.

Sources: [amethyst_assets/src/loader.rs:1-601](), [amethyst_assets/src/storage.rs:1-213]()

## Asset and Handle Types

```mermaid
classDiagram
    class Asset {
        <<trait>>
        +name() static str
        +Data type
    }
    
    class ProcessableAsset {
        <<trait>>
        +process(data, storage, handle) Result~ProcessingState~
    }
    
    class AssetStorage~A~ {
        -assets HashMap~LoadHandle, AssetState~A~~
        -uncommitted HashMap~LoadHandle, AssetState~A~~
        +get(handle) Option~A~
        +get_version(handle) Option~u32~
        +contains(loadHandle) bool
    }
    
    class Handle~T~ {
        -ref_sender Sender~RefOp~
        -load_handle LoadHandle
        +clone() Handle~T~
    }
    
    class WeakHandle {
        -load_handle LoadHandle
        +upgrade() Option~Handle~
    }
    
    ProcessableAsset --|> Asset
    Handle~T~ ..> AssetStorage~A~ : references
    WeakHandle ..> Handle~T~ : can upgrade to
```

The asset system uses several key types:

- `Asset`: A trait defining what constitutes an asset type, with an associated `Data` type
- `ProcessableAsset`: A refinement of `Asset` that defines how to process raw data into the final asset
- `AssetStorage<A>`: Stores assets of type `A` and manages their lifecycle
- `Handle<T>`: A strong reference to an asset that may still be loading
- `WeakHandle`: A weak reference that doesn't prevent the asset from being unloaded

Handles implement reference counting to track when assets are no longer needed and can be unloaded.

Sources: [amethyst_assets/src/asset.rs:1-107](), [amethyst_assets/src/storage.rs:1-213]()

## Loading Assets

To load assets in Amethyst, you typically use the `Loader` trait, which is implemented by `DefaultLoader`. Here's how assets are typically loaded:

| Method | Description | Use Case |
|--------|-------------|----------|
| `load<T>` | Loads an asset by path | When you know the asset path and type |
| `load_asset<T>` | Loads an asset by UUID | When you have the asset's UUID |
| `load_asset_generic` | Loads any asset by UUID | For loading screens, when type is unknown |
| `load_from_data` | Creates an asset from in-memory data | For procedurally generated assets |

The loader returns a `Handle<T>` immediately, which you can store and use even before the asset is fully loaded. The actual loading happens asynchronously.

### Asset Loading Pipeline

```mermaid
sequenceDiagram
    participant GC as Game Code
    participant L as DefaultLoader
    participant F as Format
    participant PQ as ProcessingQueue
    participant APS as AssetProcessorSystem
    participant AS as AssetStorage

    GC->>L: load<T>(path)
    L-->>GC: Handle<T>
    L->>L: Add reference to asset
    L->>F: Import file bytes
    F->>L: Return intermediate data
    L->>PQ: Enqueue(handle, data)
    
    loop Each frame
        APS->>PQ: Process pending
        PQ->>APS: Get intermediate data
        APS->>AS: update_asset(handle, processed)
        L->>AS: commit_asset(handle)
    end

    GC->>AS: get(handle)
    AS-->>GC: Option<&T>
```

This diagram shows the complete lifecycle of asset loading, from the initial load request to the asset being available for use.

Sources: [amethyst_assets/src/loader.rs:142-266]()

## Asset Processing

Assets go through several stages during loading:

1. **Loading**: Raw bytes are read from storage
2. **Conversion**: Bytes are converted to intermediate data by a `Format`
3. **Processing**: Intermediate data is transformed into the final asset
4. **Storage**: The final asset is committed to the appropriate `AssetStorage`

The `ProcessingState` enum represents where an asset is in this pipeline:

```
ProcessingState::NotReady - Asset needs more data or time to process
ProcessingState::Loaded - Asset is fully processed and ready
ProcessingState::Error - Processing failed with an error
```

Sources: [amethyst_assets/src/processor.rs]()

## Custom Asset Types

Creating a custom asset type in Amethyst requires several steps:

1. Define your asset type and implement the `Asset` trait
2. Define your intermediate data type (what your asset is loaded from)
3. Implement `ProcessableAsset` for your asset type
4. Register your asset type using `register_asset_type!`
5. Create a `Format` implementation for your asset

```rust
// Example from the code comments
#[derive(Serialize, Deserialize, TypeUuid)]
#[uuid = "00000000-0000-0000-0000-000000000000"]
pub struct VertexData {
    buffer: Vec<u8>,
}

#[derive(Default, TypeUuid)]
#[uuid = "00000000-0000-0000-0000-000000000001"]
pub struct Vertex {
    positions: Vec<[f32; 3]>,
    tex_coords: Vec<[f32; 2]>,
}

impl Asset for Vertex {
    fn name() -> &'static str {
        "Vertex"
    }
    type Data = VertexData;
}

register_asset_type!(VertexData => Vertex; AssetProcessorSystem<Vertex>);

impl ProcessableAsset for Vertex {
   fn process(
       data: VertexData,
       _storage: &mut AssetStorage<Vertex>,
       _handle: &LoadHandle,
   ) -> Result<ProcessingState<VertexData, Vertex>, Error> {
       log::debug!("Loading Vertex");
       Ok(ProcessingState::Loaded(Vertex::default()))
   }
}
```

Sources: [amethyst_assets/src/loader.rs:548-589]()

## File Formats and Importers

Amethyst uses the concept of `Format` implementations to decode asset files. To associate file extensions with formats, use the `register_importer!` macro:

```rust
// Register a format for .wav files
register_importer!(".wav", WavFormat);
```

This allows the asset system to automatically detect and use the correct format when loading files with that extension. Formats can be customized with options that control how the asset is loaded.

Sources: [amethyst_assets/src/simple_importer.rs:1-150]()

## Asset Hot-Reloading

Amethyst supports hot-reloading of assets during development through the `asset-daemon` feature. When enabled, the asset system monitors files for changes and automatically reloads assets when their source files are modified.

The reloading system uses versioning to track asset changes. Each loaded asset has a version number that is incremented when the asset is reloaded. This allows systems to detect when an asset has changed and update accordingly.

Sources: [amethyst_assets/Cargo.toml:69-72]()

## Built-in Asset Types

Amethyst includes several built-in asset types:

| Asset Type | Description | Crate |
|------------|-------------|-------|
| Mesh | 3D model geometry | amethyst_rendy |
| Texture | 2D image data | amethyst_rendy |
| Material | Surface properties | amethyst_rendy |
| Animation | Keyframe animations | amethyst_animation |
| Audio | Sound data | amethyst_audio |
| Font | Text rendering | amethyst_ui |
| Sprite | 2D game sprites | amethyst_rendy |
| GLTF | 3D model scenes | amethyst_gltf |
| Locale | Localization text | amethyst_locale |

Each of these asset types is implemented using the asset system architecture described above, with appropriate formats and processors.

Sources: [Cargo.toml:27-72]()

## Integration with ECS

Amethyst's asset system integrates with the Entity Component System (ECS) architecture. Asset storage objects are registered as resources in the ECS world, making them accessible to systems. Asset processors are implemented as ECS systems and run during the game update loop.

```mermaid
flowchart TD
    subgraph "ECS World/Resources"
        AS1["AssetStorage<Mesh>"]
        AS2["AssetStorage<Texture>"]
        AS3["AssetStorage<Audio>"]
        PQ1["ProcessingQueue<MeshData>"]
        PQ2["ProcessingQueue<TextureData>"]
        PQ3["ProcessingQueue<AudioData>"]
    end
    
    subgraph "ECS Systems"
        PS1["MeshProcessor"]
        PS2["TextureProcessor"]
        PS3["AudioProcessor"]
    end
    
    PQ1 --> PS1
    PQ2 --> PS2
    PQ3 --> PS3
    
    PS1 --> AS1
    PS2 --> AS2
    PS3 --> AS3
    
    GC["Game Code"] --> AS1
    GC --> AS2
    GC --> AS3
```

The `LoaderBundle` is used to set up the asset system resources and systems in the ECS.

Sources: [amethyst_assets/src/loader.rs:232-245](), [amethyst_assets/src/bundle.rs]()

## Using Assets in Game Code

Here's a typical pattern for using assets in game code:

1. Load the asset and store the handle
2. Check if the asset is ready using the `AssetStorage`
3. Use the asset when it's available

The asset system provides convenience methods to check asset status:

- `get_load_status` - Returns the loading status of an asset
- `get` - Returns the asset if it's loaded, or `None` if not

This design allows your game to continue running even when assets are still loading, which is important for maintaining performance during level transitions or when loading large assets.

Sources: [amethyst_assets/src/loader.rs:85-119]()

---

