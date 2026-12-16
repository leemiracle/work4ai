<!-- source: DeepWiki mcp.deepwiki.com · repo treeverse/dvc · page 3 Data Management · fetched 2026-11-19 -->

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [dvc/config.py](dvc/config.py)
- [dvc/data_cloud.py](dvc/data_cloud.py)
- [dvc/output.py](dvc/output.py)
- [dvc/repo/index.py](dvc/repo/index.py)
- [dvc/stage/__init__.py](dvc/stage/__init__.py)
- [pyproject.toml](pyproject.toml)
- [tests/func/test_remote.py](tests/func/test_remote.py)
- [tests/func/test_repo_index.py](tests/func/test_repo_index.py)
- [tests/unit/command/test_status.py](tests/unit/command/test_status.py)

</details>



## Purpose and Scope

This document provides an overview of DVC's data versioning and storage architecture. It covers the core concepts of content-addressed storage, the three-layer storage model (workspace, cache, remote), and the key abstractions that manage data throughout its lifecycle.

For implementation details of specific subsystems, see:
- Filesystem abstraction layer: [Filesystem Abstraction](#3.1)
- Local cache implementation: [Cache and Object Database](#3.2)
- Remote storage operations: [Remote Storage Operations](#3.3)
- File state management: [State Tracking](#3.4)

For repository and stage-level operations that use these abstractions, see [Repository Management](#2.1) and [Stage and Output System](#2.2).

## Architecture Overview

DVC's data management system is built on three foundational principles:

1. **Content-Addressed Storage**: Files are stored and retrieved by their content hash, enabling deduplication and integrity verification
2. **Three-Layer Architecture**: Data flows between workspace (working directory), cache (local content store), and remote storage (cloud/network storage)
3. **Declarative Tracking**: Data artifacts are tracked in `.dvc` files or `dvc.yaml`, with metadata separated from actual content

```mermaid
graph TB
    subgraph "Workspace Layer"
        WS["Working Directory<br/>User-visible files"]
        Out["Output Class<br/>dvc/output.py"]
    end
    
    subgraph "Cache Layer"
        Cache["CacheManager<br/>dvc/cachemgr.py"]
        LocalODB["HashFileDB<br/>local cache"]
        LegacyODB["HashFileDB<br/>legacy md5-dos2unix"]
    end
    
    subgraph "Remote Layer"
        DataCloud["DataCloud<br/>dvc/data_cloud.py"]
        Remote["Remote<br/>name, path, fs"]
        RemoteODB["HashFileDB<br/>remote storage"]
    end
    
    subgraph "Core Abstractions"
        HashInfo["HashInfo<br/>content hash"]
        Meta["Meta<br/>file metadata"]
        Tree["Tree<br/>directory structure"]
    end
    
    Out --> WS
    Out --> Cache
    Out --> HashInfo
    Out --> Meta
    Cache --> LocalODB
    Cache --> LegacyODB
    DataCloud --> Remote
    Remote --> RemoteODB
    LocalODB --> Tree
    
    style Out fill:#e1f5ff
    style Cache fill:#fff4e1
    style DataCloud fill:#e1ffe1
```

Sources: [dvc/output.py:281-487](), [dvc/data_cloud.py:67-124](), [dvc/repo/index.py:286-346]()

## Storage Layers

### Workspace

The workspace contains user-visible files in their original locations. The `Output` class in [dvc/output.py:281]() manages the relationship between workspace files and their tracked state.

| Attribute | Description |
|-----------|-------------|
| `fs_path` | Absolute path to file/directory |
| `def_path` | Path as defined in DVC file |
| `hash_info` | Content hash (HashInfo object) |
| `meta` | File metadata (size, mtime, isdir, etc.) |
| `use_cache` | Whether to store in cache |

### Cache (Local ODB)

The cache is a content-addressed object database stored in `.dvc/cache/files/`. Files are stored by their hash value, enabling deduplication across the repository.

```mermaid
graph LR
    subgraph "CacheManager Structure"
        CM["CacheManager<br/>repo.cache"]
        Local["local: HashFileDB<br/>.dvc/cache/files/md5/"]
        Legacy["legacy: HashFileDB<br/>.dvc/cache/md5-dos2unix/"]
        FSCache["fs_cache<br/>external fs cache"]
    end
    
    CM --> Local
    CM --> Legacy
    CM --> FSCache
    
    subgraph "HashFileDB Operations"
        Local --> Add["add(path)<br/>build + transfer"]
        Local --> Get["get(hash)<br/>retrieve object"]
        Local --> Exists["exists(hash)<br/>check presence"]
    end
```

Sources: [dvc/output.py:511-527](), [dvc/data_cloud.py:32-50]()

### Remote Storage

Remote storage backends (S3, GS, Azure, SSH, etc.) are accessed through the `DataCloud` class, which provides a unified interface for push/pull/status operations.

The `Remote` class [dvc/data_cloud.py:21-50]() wraps:
- `name`: Remote identifier
- `path`: Storage location
- `fs`: FileSystem implementation
- `odb`: HashFileDB for content storage
- `legacy_odb`: HashFileDB for legacy checksums

Sources: [dvc/data_cloud.py:21-50](), [dvc/config.py:71-209]()

## Content-Addressed Storage

### Hash Algorithms

DVC supports multiple hash algorithms with automatic selection based on the storage backend:

| Hash Name | Usage | Serialization |
|-----------|-------|---------------|
| `md5` | Default for DVC 3.x local files | `hash_info.to_dict()` |
| `md5-dos2unix` | Legacy DVC 2.x format | Serialized as `"md5"` key |
| `etag` | S3, GS, OSS, Azure, HTTP | Case-sensitive |
| `checksum` | HDFS | Standard format |

The hash name is determined in [dvc/output.py:407-423]():
```python
def _compute_hash_info_from_meta(self, hash_name: Optional[str]) -> tuple[str, HashInfo]:
    if self.is_in_repo:
        if hash_name is None:
            # Legacy 2.x output, use "md5-dos2unix" but read "md5" from file meta
            hash_name = "md5-dos2unix"
            meta_name = "md5"
        else:
            meta_name = hash_name
    else:
        hash_name = meta_name = self.fs.PARAM_CHECKSUM
```

Sources: [dvc/output.py:54-80](), [dvc/output.py:407-441]()

### Directory Handling

Directories are tracked using `Tree` objects that store the structure and hashes of all contained files. The directory itself gets a `.dir` hash computed from its contents:

```mermaid
graph TD
    Dir["Directory<br/>data/"]
    DirHash["HashInfo<br/>name: md5<br/>value: abc123.dir"]
    Tree["Tree Object<br/>Sorted list of entries"]
    
    File1["data/file1.txt<br/>hash: def456"]
    File2["data/file2.txt<br/>hash: ghi789"]
    
    Dir --> DirHash
    DirHash --> Tree
    Tree --> File1
    Tree --> File2
    
    Cache["Cache Storage<br/>.dvc/cache/files/md5/"]
    Cache --> TreeFile["ab/c123.dir<br/>(JSON metadata)"]
    Cache --> DataFile1["de/f456<br/>(actual content)"]
    Cache --> DataFile2["gh/i789<br/>(actual content)"]
```

Sources: [dvc/output.py:220-241](), [dvc/output.py:425-441](), [dvc/repo/index.py:259-283]()

## Data Operations Flow

### Building and Saving

When tracking a file with `dvc add` or saving an output, the system:

1. **Build**: Computes hashes recursively [dvc/output.py:538-565]()
2. **Transfer**: Moves/links content to cache if `use_cache=True`
3. **Save metadata**: Updates `hash_info` and `meta` on the Output object

```mermaid
sequenceDiagram
    participant User
    participant Output
    participant BuildFunc as "build()<br/>dvc_data.hashfile.build"
    participant ODB as "HashFileDB<br/>(cache)"
    participant FS as "FileSystem"
    
    User->>Output: save()
    Output->>Output: Check exists, isfile/isdir
    Output->>BuildFunc: _build(odb, fs_path, fs, hash_name)
    BuildFunc->>FS: Walk directory/read file
    BuildFunc->>BuildFunc: Compute hashes
    BuildFunc->>ODB: Transfer files
    BuildFunc-->>Output: (staging_odb, meta, obj)
    Output->>Output: self.hash_info = obj.hash_info
    Output->>Output: self.meta = meta
```

Sources: [dvc/output.py:682-728](), [dvc/output.py:538-565]()

### Checkout

Checkout restores files from cache to workspace [dvc/output.py:939-986]():

```python
def checkout(self, force=False, progress_callback=DEFAULT_CALLBACK, 
             relink=False, filter_info=None, allow_missing=False, **kwargs):
    if not self.use_cache:
        return None
    
    obj = self.get_obj(filter_info=filter_info)
    modified = self._checkout(
        filter_info or self.fs_path,
        self.fs,
        obj,
        self.cache,
        force=force,
        progress_callback=callback,
        relink=relink,
        state=self.repo.state,
        prompt=prompt.confirm,
    )
    self.set_exec()
    return added, modified
```

### Commit

Commit updates cache from workspace, used after running a pipeline stage [dvc/output.py:752-820]():

1. **Build**: Scan workspace files and compute hashes
2. **Transfer**: Copy/link new content to cache
3. **Relink**: Optionally relink workspace files to cache (for hardlink cache types)

Sources: [dvc/output.py:752-820](), [dvc/output.py:737-750]()

## Key Classes and Their Roles

### Output Class

The `Output` class [dvc/output.py:281]() is the primary abstraction for tracked data artifacts:

| Method | Purpose |
|--------|---------|
| `save()` | Build hash, transfer to cache, update metadata |
| `checkout()` | Restore from cache to workspace |
| `commit()` | Update cache from workspace |
| `get_hash()` | Compute current hash |
| `changed()` | Check if workspace differs from tracked state |
| `get_obj()` | Retrieve Tree/HashFile object |

Key properties:
- `cache`: Returns appropriate ODB (local or legacy) based on hash_name [dvc/output.py:511-527]()
- `index_key`: Returns (workspace, key) tuple for data index [dvc/output.py:587-597]()
- `is_in_repo`: Whether output is inside repository [dvc/output.py:493-501]()

Sources: [dvc/output.py:281-1064]()

### DataCloud Class

The `DataCloud` class [dvc/data_cloud.py:67]() manages remote operations:

```python
def push(self, objs, jobs=None, remote=None, odb=None) -> TransferResult:
    """Push data items in a cloud-agnostic way."""
    # Split objects by hash algorithm (legacy vs default)
    legacy_objs, default_objs = _split_legacy_hash_infos(objs)
    
    # Push legacy objects
    if legacy_objs:
        odb = self.get_remote_odb(remote, "push", hash_name="md5-dos2unix")
        result.update(self._push(legacy_objs, jobs=jobs, odb=odb))
    
    # Push default objects
    if default_objs:
        odb = self.get_remote_odb(remote, "push")
        result.update(self._push(default_objs, jobs=jobs, odb=odb))
```

Similar patterns exist for `pull()` [dvc/data_cloud.py:228-288]() and `status()` [dvc/data_cloud.py:290-350]().

Sources: [dvc/data_cloud.py:67-356]()

### Index and Data Management

The `Index` class [dvc/repo/index.py:286]() aggregates outputs and provides access to the data index:

```mermaid
graph TB
    Index["Index<br/>repo.index"]
    
    subgraph "Data Access"
        DataTree["data_tree<br/>_build_tree_from_outs()"]
        Data["data<br/>dict[workspace, DataIndex]"]
        DataKeys["data_keys<br/>by workspace"]
    end
    
    subgraph "Data Loading"
        LoadData["_load_data_from_outs()<br/>Populate data index"]
        LoadStorage["_load_storage_from_out()<br/>Map to cache/remote"]
    end
    
    Index --> DataTree
    Index --> Data
    Index --> DataKeys
    
    DataTree --> LoadData
    Data --> LoadData
    Data --> LoadStorage
    
    LoadStorage --> CacheStorage["ObjectStorage<br/>cache ODB"]
    LoadStorage --> RemoteStorage["ObjectStorage<br/>remote ODB"]
    LoadStorage --> ImportStorage["FileStorage<br/>import source"]
```

The data index provides a unified view across all tracked data, with entries keyed by workspace and path components. Storage mappings enable transparent access to data in cache, remote, or import sources.

Sources: [dvc/repo/index.py:132-257](), [dvc/repo/index.py:556-591]()

## File Metadata and Serialization

### HashInfo and Meta

Data tracking uses two key structures:

**HashInfo** [dvc_data.hashfile.hash_info.HashInfo]():
- `name`: Hash algorithm (md5, etag, etc.)
- `value`: Hash value
- `obj_name`: Optional human-readable name

**Meta** [dvc_data.hashfile.meta.Meta]():
- `size`: File size in bytes
- `nfiles`: Number of files (for directories)
- `isdir`: Whether this is a directory
- `isexec`: Whether file is executable
- `version_id`: Cloud version identifier
- `remote`: Remote storage name

### Serialization Format

Outputs are serialized to `.dvc` files or `dvc.yaml` with different formats based on hash algorithm [dvc/output.py:822-891]():

**DVC 3.x format** (default):
```yaml
outs:
- path: data.csv
  hash: md5
  md5: abc123...
  size: 1024
```

**DVC 2.x legacy format**:
```yaml
outs:
- path: data.csv
  md5: abc123...  # md5-dos2unix algorithm
  size: 1024
```

**Directory with files**:
```yaml
outs:
- path: data/
  hash: md5
  md5: abc123.dir
  size: 4096
  nfiles: 3
  files:
  - relpath: file1.txt
    md5: def456
    size: 1024
  - relpath: file2.txt
    md5: ghi789
    size: 2048
```

Sources: [dvc/output.py:200-218](), [dvc/output.py:822-891]()

## Transfer Operations

### Push/Pull Architecture

Data transfer between cache and remote follows a consistent pattern:

```mermaid
sequenceDiagram
    participant Repo
    participant DataCloud
    participant ODB as "Source/Dest ODB"
    participant Transfer as "transfer()<br/>dvc_data"
    participant Index as "get_index()"
    
    Repo->>DataCloud: push(objs, remote)
    DataCloud->>DataCloud: Split legacy/default objs
    DataCloud->>DataCloud: get_remote_odb(remote, hash_name)
    DataCloud->>ODB: Resolve cache & remote ODB
    DataCloud->>Index: Get remote index
    DataCloud->>Transfer: transfer(cache, remote, objs)
    Transfer->>Transfer: Validate, copy files
    Transfer-->>DataCloud: TransferResult
    DataCloud-->>Repo: TransferResult
```

The `transfer()` function from `dvc_data.hashfile.transfer` handles the actual file copying with:
- Progress callbacks
- Error handling
- Partial transfer support
- Cache validation

Sources: [dvc/data_cloud.py:157-288](), [dvc/output.py:1018-1063]()

### Import Operations

Imports from external sources follow a specialized flow [dvc/repo/index.py:190-257]():

1. **Import URL**: Downloads from HTTP/cloud URL to cache
2. **Repo Import**: Tracks data from another DVC repository
3. **Partial Import**: Tracks metadata without downloading content

Storage mapping for imports [dvc/repo/index.py:190-220]():
- Import sources get `FileStorage` with `read_only=True`
- Cache gets `FileStorage` for filesystem-cached imports
- Version-aware imports store metadata for efficient updates

Sources: [dvc/repo/index.py:190-257]()

---

