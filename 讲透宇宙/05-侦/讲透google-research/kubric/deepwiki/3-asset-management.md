<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/kubric · page 3 Asset Management · fetched 2026-11-24 -->

# Asset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kubric/__init__.py](kubric/__init__.py)
- [kubric/assets/__init__.py](kubric/assets/__init__.py)
- [kubric/assets/asset_preprocessing.py](kubric/assets/asset_preprocessing.py)
- [kubric/assets/asset_source.py](kubric/assets/asset_source.py)
- [kubric/assets/utils.py](kubric/assets/utils.py)
- [kubric/utils.py](kubric/utils.py)
- [test/test_blender.py](test/test_blender.py)
- [test/test_postprocessing.py](test/test_postprocessing.py)

</details>



The Asset Management system in Kubric provides a structured way to source, load, and preprocess 3D assets used in simulations and renderings. This page describes how assets are defined, loaded from various sources, and prepared for use within the Kubric framework.

For information about using assets in scenes, see [Scene System](#2.1). For details about object types and hierarchies, see [Assets and Objects](#2.2).

## Asset Source System Overview

The core of Kubric's asset management is the `AssetSource` class. This system enables loading 3D models, textures, and other assets from local or remote sources while handling caching, preprocessing, and cleanup.

```mermaid
flowchart TD
    subgraph "Asset Source System"
        AssetSource["AssetSource"] --> |"inherits from"| ClosableResource["ClosableResource"]
        AssetSource --> |"creates"| Asset["Asset Instances"]
        AssetSource --> |"loads from"| Manifest["Asset Manifest"]
        AssetSource --> |"manages"| LocalCache["Local Cache"]
        
        Manifest --> |"describes"| AssetEntry["Asset Entry"]
        AssetEntry --> AssetType["Asset Type"]
        AssetEntry --> AssetPath["Asset Path"]
        AssetEntry --> AssetMetadata["Asset Metadata"]
        AssetEntry --> AssetKwargs["Asset Constructor Args"]
        
        LocalCache --> |"stores"| ExtractedAssets["Extracted Asset Files"]
    end
    
    subgraph "Input Sources"
        RemoteSource["Remote Storage\n(GCS, etc)"]
        LocalSource["Local Files"]
    end
    
    subgraph "Asset Types"
        FileBasedObject["FileBasedObject"]
        Texture["Texture"]
    end
    
    RemoteSource --> |"fetched to"| LocalCache
    LocalSource --> |"copied to"| LocalCache
    AssetType --> |"resolves to"| FileBasedObject
    AssetType --> |"resolves to"| Texture
```

Sources: [kubric/assets/asset_source.py:59-242](), [kubric/__init__.py:58-59]()

## Asset Manifests

Assets are typically defined in JSON manifest files that catalog available assets. Each entry in the manifest includes the asset type, file path, constructor arguments, and metadata.

Example manifest structure:
```
{
  "name": "KuBasic",
  "data_dir": "gs://kubric-public/assets/KuBasic",
  "assets": {
    "cube": {
      "asset_type": "FileBasedObject",
      "path": "cube.tar.gz",
      "kwargs": {
        "scale": 1.0
      },
      "metadata": {
        "category": "primitive",
        "license": "CC0"
      }
    },
    "dome": {
      "asset_type": "FileBasedObject",
      "path": "dome.tar.gz",
      "kwargs": {
        "scale": 100.0
      },
      "metadata": {
        "category": "environment"
      }
    }
  }
}
```

An `AssetSource` can be created from a manifest file using the class method `from_manifest()`:

```mermaid
sequenceDiagram
    participant User
    participant AssetSource
    participant FileIO
    participant RemoteStorage
    participant LocalCache
    
    User->>AssetSource: from_manifest(manifest_path, scratch_dir)
    AssetSource->>FileIO: read_json(manifest_path)
    FileIO-->>AssetSource: manifest data
    AssetSource->>AssetSource: Initialize with manifest data
    AssetSource-->>User: AssetSource instance
    
    User->>AssetSource: create("cube")
    AssetSource->>AssetSource: Find asset entry in manifest
    AssetSource->>AssetSource: Resolve asset type and path
    AssetSource->>AssetSource: fetch(asset_path, asset_id)
    AssetSource->>RemoteStorage: Copy file to local cache
    RemoteStorage-->>LocalCache: asset.tar.gz
    AssetSource->>LocalCache: Extract archive
    AssetSource->>AssetSource: Construct asset with kwargs
    AssetSource-->>User: Asset instance
```

Sources: [kubric/assets/asset_source.py:63-79](), [kubric/assets/asset_source.py:167-217]()

## Asset Fetching and Caching

When assets are requested, Kubric first checks if they exist in the local cache. If not, they are fetched from the source location (which could be remote storage like GCS), extracted, and stored in a temporary directory for future use.

```mermaid
flowchart LR
    subgraph "Asset Fetching Process"
        direction TB
        Request["Request asset\nby ID"] --> LocalCheck["Check local cache"]
        LocalCheck -->|"Not present"| FetchRemote["Fetch from\nremote source"]
        LocalCheck -->|"Present"| UseLocal["Use cached version"]
        FetchRemote --> Extract["Extract tar.gz"]
        Extract --> Cache["Store in local cache"]
        Cache --> ReturnPath["Return local path"]
        UseLocal --> ReturnPath
    end
```

Sources: [kubric/assets/asset_source.py:219-241]()

## Asset Creation Workflow

The creation of an asset involves several steps, from identifying the asset in the manifest to constructing it with the appropriate parameters and metadata.

```mermaid
flowchart TD
    subgraph "Asset Creation Process"
        Start["create(asset_id)"] --> FindEntry["Find asset entry\nin manifest"]
        FindEntry --> ResolveType["Resolve asset type\n(FileBasedObject, Texture)"]
        ResolveType --> ResolvePath["Resolve asset path"]
        ResolvePath --> NeedsFetch{"Path exists?"}
        NeedsFetch -->|"Yes"| FetchAsset["Fetch and extract\nasset files"]
        NeedsFetch -->|"No"| BuildArgs["Build constructor\narguments"]
        FetchAsset --> BuildArgs
        BuildArgs --> AdjustPaths["Adjust paths in args\n(replace {asset_dir})"]
        AdjustPaths --> CreateAsset["Create asset instance"]
        CreateAsset --> AddMetadata["Add metadata\nfrom manifest"]
        AddMetadata --> ReturnAsset["Return asset"]
    end
```

Sources: [kubric/assets/asset_source.py:167-217]()

## Asset Resource Management

`AssetSource` inherits from `ClosableResource`, which provides a mechanism for tracking and cleaning up resources. When an `AssetSource` is no longer needed, the `close()` method should be called to remove temporary files.

```mermaid
classDiagram
    class ClosableResource {
        -_set_of_open_resources: WeakSet
        +__init__()
        +close()
        +close_all()
    }
    
    class AssetSource {
        -name: str
        -data_dir: PathLike
        -local_dir: Path
        -_assets: Dict
        +__init__(name, data_dir, assets, scratch_dir)
        +close()
        +__enter__()
        +__exit__()
        +from_manifest(manifest_path, scratch_dir)
        +create(asset_id, add_metadata, **kwargs)
        +fetch(asset_path, asset_id)
        +get_test_split(fraction)
        -_resolve_asset_type(asset_type)
        -_resolve_asset_path(path, asset_id)
        -_adjust_paths(asset_kwargs, asset_dir)
    }
    
    ClosableResource <|-- AssetSource
```

Sources: [kubric/assets/asset_source.py:34-57](), [kubric/assets/asset_source.py:96-102](), [kubric/assets/__init__.py:15]()

## Asset Preprocessing

Before assets can be used in simulations or renderings, they often need preprocessing. The `asset_preprocessing.py` module provides utilities for:

1. Creating and validating Trimesh objects
2. Centering meshes
3. Computing physical properties (mass, inertia, etc.)
4. Exporting assets to different formats (OBJ, URDF)

```mermaid
flowchart TD
    subgraph "Asset Preprocessing"
        ObjFile["3D Object File"] --> CreateTrimesh["Create Trimesh"]
        CreateTrimesh --> Validate["Validate Mesh\n(watertight, etc.)"]
        Validate --> ComputeProps["Compute Physical\nProperties"]
        ComputeProps --> CenterMesh["Center Mesh"]
        CenterMesh --> ExportVis["Export Visual\nGeometry"]
        CenterMesh --> ConvexHull["Create Convex Hull\nfor Collision"]
        ConvexHull --> ExportColl["Export Collision\nGeometry"]
        ExportVis --> CreateURDF["Create URDF File"]
        ExportColl --> CreateURDF
        ComputeProps --> CreateURDF
        CreateURDF --> PackTarGz["Pack as tar.gz"]
    end
```

Sources: [kubric/assets/asset_preprocessing.py:88-257]()

## Practical Usage Examples

### Creating an AssetSource from a Manifest

```python
# Create an asset source from a manifest file
asset_source = kb.AssetSource.from_manifest(
    "gs://kubric-public/assets/KuBasic.json",
    scratch_dir="/tmp/kubric_cache"
)

# Use with context manager for automatic cleanup
with kb.AssetSource.from_manifest("gs://kubric-public/assets/KuBasic.json") as source:
    # source will be automatically closed when exiting the context
    cube = source.create("cube")
```

### Creating Assets from an AssetSource

```python
# Create a simple asset
cube = asset_source.create("cube", scale=2.0)

# Create an asset with custom properties
sphere = asset_source.create(
    "sphere", 
    scale=1.5, 
    position=(0, 0, 1),
    material=kb.PrincipledBSDFMaterial(color=kb.Color.from_name("red"))
)
```

### Using Utility Functions for Common Assets

The `utils.py` module provides helper functions for creating common asset setups:

```python
# Create CLEVR-style lighting
lights = kb.assets.utils.get_clevr_lights()

# Create a random object with materials
obj = kb.assets.utils.get_random_kubasic_object(
    asset_source,
    objects_set="kubasic",  # or "clevr"
    color_strategy="uniform_hue",
    size_strategy="uniform"
)
```

Sources: [kubric/assets/utils.py:28-141]()

## Best Practices

1. **Use context managers for AssetSource**: This ensures proper cleanup of temporary files.
   ```python
   with kb.AssetSource.from_manifest("path/to/manifest.json") as source:
       # work with source...
   ```

2. **Reuse AssetSource objects**: Creating multiple instances of the same asset source is inefficient.

3. **Specify a scratch directory**: By default, assets are extracted to a temporary directory. For better performance across multiple runs, specify a persistent scratch directory.

4. **Clean up resources**: Call `ClosableResource.close_all()` to ensure all resources are cleaned up, especially in long-running programs.
   ```python
   # At the end of your program
   kb.assets.ClosableResource.close_all()
   ```

5. **Consider asset test/train splits**: For machine learning applications, use `get_test_split()` to create consistent train/test splits of your assets.

Sources: [kubric/assets/asset_source.py:243-258](), [kubric/utils.py:114-125]()

## Resource Limitations and Considerations

- **Memory usage**: Large assets can consume significant memory when loaded.
- **Disk space**: The local cache can grow large with many assets.
- **Network bandwidth**: Remote assets need to be downloaded, which can be slow for large assets.
- **Cleanup**: Failing to close AssetSource objects can leave temporary files on disk.

The `ClosableResource` system helps manage these resources, but it's important to be mindful of resource usage, especially when working with large assets or in constrained environments.

Sources: [kubric/assets/asset_source.py:34-57](), [kubric/utils.py:114-125]()

---

