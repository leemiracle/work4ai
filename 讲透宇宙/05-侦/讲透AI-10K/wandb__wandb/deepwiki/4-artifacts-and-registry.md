<!-- source: DeepWiki mcp.deepwiki.com · repo wandb/wandb · page 4 Artifacts and Registry · fetched 2026-11-19 -->

# Artifacts and Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/system_tests/test_artifacts/test_artifact_public_api.py](tests/system_tests/test_artifacts/test_artifact_public_api.py)
- [tests/system_tests/test_registries/test_registry.py](tests/system_tests/test_registries/test_registry.py)
- [tests/system_tests/test_registries/test_registry_artifacts_public_api.py](tests/system_tests/test_registries/test_registry_artifacts_public_api.py)
- [tests/unit_tests/test_registries/test_utils.py](tests/unit_tests/test_registries/test_utils.py)
- [tools/graphql_codegen/artifacts/artifact_collections.graphql](tools/graphql_codegen/artifacts/artifact_collections.graphql)
- [tools/graphql_codegen/artifacts/artifacts.graphql](tools/graphql_codegen/artifacts/artifacts.graphql)
- [tools/graphql_codegen/artifacts/misc.graphql](tools/graphql_codegen/artifacts/misc.graphql)
- [tools/graphql_codegen/artifacts/registries.graphql](tools/graphql_codegen/artifacts/registries.graphql)
- [wandb/_pydantic/pagination.py](wandb/_pydantic/pagination.py)
- [wandb/apis/public/api.py](wandb/apis/public/api.py)
- [wandb/apis/public/artifacts.py](wandb/apis/public/artifacts.py)
- [wandb/apis/public/registries/_utils.py](wandb/apis/public/registries/_utils.py)
- [wandb/apis/public/registries/registries_search.py](wandb/apis/public/registries/registries_search.py)
- [wandb/apis/public/registries/registry.py](wandb/apis/public/registries/registry.py)
- [wandb/sdk/artifacts/_generated/__init__.py](wandb/sdk/artifacts/_generated/__init__.py)
- [wandb/sdk/artifacts/_generated/fragments.py](wandb/sdk/artifacts/_generated/fragments.py)
- [wandb/sdk/artifacts/_generated/operations.py](wandb/sdk/artifacts/_generated/operations.py)
- [wandb/sdk/artifacts/_validators.py](wandb/sdk/artifacts/_validators.py)
- [wandb/sdk/artifacts/artifact.py](wandb/sdk/artifacts/artifact.py)

</details>



This document provides a high-level overview of the artifact versioning system and the registry feature in Weights & Biases (W&B). The artifact system enables versioned storage, tracking, and lineage of datasets, models, and other ML assets across runs and projects. Registries extend this by organizing artifact collections centrally with access control and artifact type constraints.

For implementation details of the artifact class, manifest system, storage handlers, and Go service components, see the child page [Artifact Management](#4.1). For details on registries, aliases, tags, and policies, see [Registry System](#4.2).

---

## Overview

Artifacts in W&B represent immutable, versioned bundles of files and metadata. Each artifact version is uniquely identified by a content hash and stored in cloud or local storage. Artifacts are grouped into artifact collections (sequences or portfolios) based on usage patterns. Registries are specialized projects that provide governance over collections with fine-grained access and artifact type restrictions.

Artifacts support:
- Versioned datasets, models, and outputs
- Metadata, tags, and human-friendly aliases
- Multiple storage backends (S3, GCS, Azure, local)
- Directed linking between artifacts without data duplication
- TTL policies for automated lifecycle management

Registries facilitate:
- Organizing artifact collections under a governed namespace
- Restricting allowed artifact types
- Setting access controls and visibility levels
- Searching and filtering collections and versioned artifacts

Sources: [wandb/sdk/artifacts/artifact.py:115-149](), [wandb/apis/public/artifacts.py:1-5](), [wandb/apis/public/registries/registry.py:38-46]()

---

## Artifact Architecture

Artifacts are managed through a layered class and storage architecture:

```mermaid
graph TB
    subgraph "Public API Layer"
        Artifact["Artifact<br/>(wandb/sdk/artifacts/artifact.py)"]
        ArtifactCollection["ArtifactCollection<br/>(wandb/apis/public/artifacts.py)"]
        ArtifactType["ArtifactType<br/>(wandb/apis/public/artifacts.py)"]
    end
    
    subgraph "State & Manifest"
        ArtifactState["ArtifactState enum"]
        Manifest["ArtifactManifest<br/>(artifact_manifest.py)"]
        Entry["ArtifactManifestEntry"]
    end
    
    subgraph "Storage Layer"
        StoragePolicy["StoragePolicy<br/>(storage_policies/)"]
        S3Handler["S3 Handler"]
        GCSHandler["GCS Handler"]
        AzureHandler["Azure Handler"]
        LocalHandler["Local Handler"]
    end
    
    subgraph "Validation and TTL"
        Validators["_validators.py<br/>Validation functions"]
        TTL["ArtifactTTL<br/>(artifact_ttl.py)"]
    end
    
    Artifact --> ArtifactState
    Artifact --> Manifest
    Artifact --> Validators
    Artifact --> TTL
    Manifest --> Entry
    
    ArtifactCollection --> Artifact
    ArtifactType --> ArtifactCollection
    
    Entry --> StoragePolicy
    StoragePolicy --> S3Handler
    StoragePolicy --> GCSHandler
    StoragePolicy --> AzureHandler
    StoragePolicy --> LocalHandler
```

The `Artifact` class maintains key identity fields:
- `_name`: Human-readable artifact name with version tag (e.g., `mnist:v0`)
- `_entity` and `_project`: W&B namespace specifying location
- `_source_entity`, `_source_project`, and `_source_name`: For linked artifacts, these refer to the original artifact's location
- `_is_link`: Boolean indicating whether this artifact is a link pointing to another artifact

Sources: [wandb/sdk/artifacts/artifact.py:154-252](), [wandb/sdk/artifacts/artifact.py:553-693]()

---

## Lifecycle and States

Artifacts transition through well-defined states:

```mermaid
stateDiagram-v2
    [*] --> PENDING: Created locally (draft)
    PENDING --> COMMITTED: Logged to server
    COMMITTED --> DELETED: Marked deleted
    DELETED --> [*]
    
    note right of PENDING
       - No server-assigned ID
       - Mutable manifest and content
    end note
    
    note right of COMMITTED
       - Server-assigned unique ID
       - Immutable, versioned
       - Downloadable files
    end note
    
    note right of DELETED
       - Marked as deleted in server
       - Data may persist temporarily
    end note
```

The `ensure_logged` decorator guards properties only valid on logged artifacts, e.g.,

```python
@property
@ensure_logged
def version(self) -> str:
    assert self._version is not None
    return self._version
```

Sources: [wandb/sdk/artifacts/artifact.py:228-244](), [wandb/sdk/artifacts/_validators.py:241-256](), [wandb/sdk/artifacts/artifact_state.py]()

---

## Manifest System

Artifacts use JSON manifests to record file metadata, including checksums and storage URIs:

```mermaid
graph LR
    subgraph "Artifact Manifest"
        ManifestJSON["manifest.json"]
        
        subgraph "Entries"
            Entry1["path: 'model.pkl'<br/>digest: 'abc123'<br/>size: 1024"]
            Entry2["path: 'config.yaml'<br/>digest: 'def456'<br/>size: 256"]
            Entry3["path: 'data/train.csv'<br/>ref: 's3://bucket/key'"]
        end
    end
    
    subgraph "Storage Backends"
        S3["S3 Bucket"]
        GCS["GCS Bucket"]
        Local["Local Filesystem"]
    end
    
    ManifestJSON --> Entry1
    ManifestJSON --> Entry2
    ManifestJSON --> Entry3
    
    Entry1 --> S3
    Entry2 --> GCS
    Entry3 --> S3
```

Entries can be direct files stored by W&B or references to external storage (e.g., S3 URIs). The `ArtifactManifest` class handles deduplication and file metadata management.

Manifests are lazily fetched from the backend via GraphQL queries and then downloaded from storage.

Sources: [wandb/sdk/artifacts/artifact_manifest.py](), [wandb/sdk/artifacts/artifact_manifest_entry.py]()

---

## Manifest Fetching Flow

```mermaid
sequenceDiagram
    participant User
    participant Artifact
    participant GraphQL
    participant Storage
    
    User->>Artifact: request to download artifact
    Artifact->>Artifact: check if manifest cached
    alt Manifest not in cache
        Artifact->>GraphQL: FETCH_ARTIFACT_MANIFEST_GQL
        GraphQL-->>Artifact: manifest URL
        Artifact->>Storage: download manifest.json
        Storage-->>Artifact: manifest contents
        Artifact->>Artifact: parse & cache manifest
    end
    Artifact->>Storage: download files in manifest
    Storage-->>User: files ready
```

Sources: [wandb/sdk/artifacts/artifact.py:1240-1296](), [tools/graphql_codegen/artifacts/artifacts.graphql:181-187]()

---

## GraphQL Schema and Codegen

Artifacts and registries are backed by GraphQL schemas in `tools/graphql_codegen/artifacts/`. Operations and fragments are auto-generated via `ariadne-codegen` into:

- `operations.py` — query and mutation strings
- `fragments.py` — Pydantic models for GraphQL fragments
- `input_types.py` — GraphQL mutation input models

```mermaid
graph TB
    subgraph "GraphQL Schema"
        ArtifactsGQL["artifacts.graphql"]
        CollectionsGQL["artifact_collections.graphql"]
        RegistriesGQL["registries.graphql"]
    end
    
    subgraph "Code Generation"
        Ariadne["ariadne-codegen tool"]
    end
    
    subgraph "Generated Code"
        Operations["operations.py"]
        Fragments["fragments.py"]
        InputTypes["input_types.py"]
    end
    
    subgraph "SDK Usage"
        ArtifactClass["Artifact class"]
        ArtifactCollectionClass["ArtifactCollection class"]
        RegistryClass["Registry class"]
    end
    
    ArtifactsGQL --> Ariadne
    CollectionsGQL --> Ariadne
    RegistriesGQL --> Ariadne
    
    Ariadne --> Operations
    Ariadne --> Fragments
    Ariadne --> InputTypes
    
    Operations --> ArtifactClass
    Fragments --> ArtifactClass
    Operations --> ArtifactCollectionClass
    Operations --> RegistryClass
```

Key fragments include `ArtifactFragment`, `ArtifactMembershipFragment`, `ArtifactCollectionFragment`, and `RegistryFragment`.

Sources: [tools/graphql_codegen/artifacts/artifacts.graphql:27-58](), [wandb/sdk/artifacts/_generated/fragments.py:72-102]()

---

## Artifact Fetching Strategies

Artifacts can be fetched using three primary GraphQL query paths depending on server capabilities:

```mermaid
graph TD
    Start["Fetch Artifact"]
    CheckMethod{"Fetch Method?"}
    
    Start --> CheckMethod
    
    CheckMethod -->|"By ID"| FromID["Artifact._from_id()<br/>ARTIFACT_BY_ID_GQL"]
    CheckMethod -->|"By Name (membership)"| FromMembership["Artifact._membership_from_name()<br/>ARTIFACT_MEMBERSHIP_BY_NAME_GQL"]
    CheckMethod -->|"By Name (legacy)"| FromName["Artifact._from_name()<br/>ARTIFACT_BY_NAME_GQL"]
    
    FromMembership -->|"If supported"| UseMembership["Use membership path"]
    FromName -->|"Fallback"| UseLegacy["Use legacy path"]
    
    FromID --> ParseResponse["Parse GraphQL response"]
    UseMembership --> ParseResponse
    UseLegacy --> ParseResponse
    
    ParseResponse --> CreateArtifact["Create and cache Artifact instance"]
    CreateArtifact --> Cache["Store in instance cache"]
    Cache --> Return["Return Artifact"]
```

The membership query path is preferred because it scopes aliases per membership and handles linked artifacts naturally, avoiding unnecessary queries.

Sources: [wandb/sdk/artifacts/artifact.py:256-346]()

---

## Artifact Collections

Artifacts belong to collections which group versions or related artifacts.

| Collection Type      | Description                                  | Use Case                    |
|---------------------|----------------------------------------------|-----------------------------|
| `ArtifactSequence`      | Ordered versions of the same artifact        | Typical dataset or model versioning |
| `ArtifactPortfolio`     | Group of linked artifacts from multiple sources | Registries and cross-project grouping |

```mermaid
graph TB
    subgraph "ArtifactSequence"
        Seq["my-dataset"]
        V0["v0"]
        V1["v1"]
        V2["v2"]
        
        Seq --> V0
        Seq --> V1
        Seq --> V2
    end
    
    subgraph "ArtifactPortfolio"
        Portfolio["production-models"]
        Link1["model-a:v5<br/>(linked)"]
        Link2["model-b:v3<br/>(linked)"]
        Link3["model-c:v1<br/>(linked)"]
        
        Portfolio --> Link1
        Portfolio --> Link2
        Portfolio --> Link3
    end
    
    V2 -.->|"linked to"| Link1
```

The `ArtifactCollection` class exposes properties for editing name, description, tags, and type (sequences only), and supports saving and deleting collections.

Sources: [wandb/apis/public/artifacts.py:368-703](), [tools/graphql_codegen/artifacts/artifact_collections.graphql:1-144]()

---

## Pagination and Iterators

W&B uses relay-style cursor pagination in the public API iterators:

```mermaid
graph LR
    subgraph "Iterators"
        ArtifactTypes["ArtifactTypes<br/>(RelayPaginator)"]
        ArtifactCollections["ArtifactCollections<br/>(SizedRelayPaginator)"]
        Artifacts["Artifacts<br/>(SizedRelayPaginator)"]
    end
    
    subgraph "Base Classes"
        RelayPaginator["RelayPaginator<br/>(cursor-based)"]
        SizedRelayPaginator["SizedRelayPaginator"]
    end
    
    ArtifactTypes --> RelayPaginator
    ArtifactCollections --> SizedRelayPaginator
    Artifacts --> SizedRelayPaginator
    
    SizedRelayPaginator --> RelayPaginator
```

Iterator classes implement:
- `_update_response()` to fetch next page results via GraphQL
- `_convert(node)` to convert GraphQL nodes to Python SDK objects
- `last_response` caching

Sources: [wandb/apis/public/artifacts.py:114-163](), [wandb/apis/public/artifacts.py:713-825]()

---

## Registry System

Registries are specialized W&B projects prefixed with `wandb-registry-` that provide centralized management of artifact collections.

```mermaid
graph TB
    subgraph "Organization"
        Org["acme-corp"]
        
        subgraph "Registry Projects"
            RegModel["wandb-registry-models"]
            RegDataset["wandb-registry-datasets"]
        end
        
        subgraph "Regular Projects"
            Proj1["project-a"]
            Proj2["project-b"]
        end
    end
    
    subgraph "Registry: models"
        Visibility["Visibility:<br/>organization/restricted"]
        AllowedTypes["Allowed Types:<br/>['model', 'model-card']"]
        
        subgraph "Collections (Portfolios)"
            Coll1["resnet50"]
            Coll2["gpt-model"]
        end
        
        subgraph "Linked Artifacts"
            Link1["project-a/model:v5"]
            Link2["project-a/model:v8"]
            Link3["project-b/model:v2"]
        end
    end
    
    RegModel --> Visibility
    RegModel --> AllowedTypes
    RegModel --> Coll1
    RegModel --> Coll2
    
    Coll1 --> Link1
    Coll1 --> Link2
    Coll2 --> Link3
    
    Link1 -.->|"source artifact links"| Proj1
    Link2 -.->|"source artifact links"| Proj1
    Link3 -.->|"source artifact links"| Proj2
```

The `Registry` class maintains two copies of data—`_saved` reflecting server state and `_current` for local edits—with automatic change tracking and persistence via `save()`.

Sources: [wandb/apis/public/registries/registry.py:38-112](), [wandb/sdk/artifacts/_models/registry.py:19-107]()

---

## Managing Registries

```mermaid
sequenceDiagram
    participant User
    participant Api
    participant Registry
    participant GraphQL
    
    User->>Api: create_registry(name, visibility)
    Api->>GraphQL: UPSERT_REGISTRY_GQL
    GraphQL-->>Api: Registry created
    Api->>Registry: instantiate Registry object
    
    User->>Registry: modify description, artifact_types
    User->>Registry: save()
    Registry->>GraphQL: UPSERT_REGISTRY_GQL (update)
    GraphQL-->>Registry: confirmation
    
    User->>Registry: delete()
    Registry->>GraphQL: DELETE_REGISTRY_GQL
    GraphQL-->>Registry: success
```

Registries can restrict artifact types:
- `allow_all_artifact_types=True`: Accept any type
- `allow_all_artifact_types=False`: Only allow types in `artifact_types`

Removing saved artifact types is disallowed to maintain consistency.

Sources: [wandb/apis/public/registries/registry.py:221-292](), [wandb/apis/public/registries/_freezable_list.py]()

---

## Searching Registries

Registries support nested iterators for searching collections and versions with filters:

```mermaid
graph TB
    Registries["Registries"]
    Collections["Collections"]
    Versions["Versions"]
    
    Registries -->|collections(filter)| Collections
    Registries -->|versions(filter)| Versions
    Collections -->|versions(filter)| Versions
    
    subgraph Filters Example
        F1["{'name': 'model-registry'}"]
        F2["{'tags': {'$in': ['prod']}}"]
        F3["{'state': 'COMMITTED'}"]
    end
```

Usage example:

```python
registries = api.registries(
     organization="acme-corp",
     filter={"name": {"$regex": "model.*"}}
)
collections = registries.collections(filter={"tags": {"$in": ["production"]}})
versions = collections.versions(filter={"state": "COMMITTED"})
```

Sources: [wandb/apis/public/registries/registries_search.py:35-312](), [tools/graphql_codegen/artifacts/registries.graphql:1-165]()

---

## Aliases and Tags

### Aliases

Aliases are user-friendly mutable names pointing to immutable artifact versions, e.g., `latest`, `production`.

```mermaid
graph LR
    subgraph "Artifact Sequence: my-model"
        V0["v0<br/>digest: abc123"]
        V1["v1<br/>digest: def456"]
        V2["v2<br/>digest: ghi789"]
    end
    
    subgraph "Aliases"
        Latest["latest"]
        Prod["production"]
        Staging["staging"]
    end
    
    Latest -.->|"points to"| V2
    Prod -.->|"points to"| V1
    Staging -.->|"points to"| V1
    
    V2 -->|"immutable version"| V2
```

Aliases can be added or removed at the artifact or collection level. Version aliases like `v0` are system-generated and immutable.

Sources: [wandb/sdk/artifacts/artifact.py:946-989](), [wandb/sdk/artifacts/_validators.py:119-132]()

### Tags

Tags organize artifacts and collections for easy filtering and classification:

```python
artifact.tags = ["experiment-a", "baseline"]
collection.tags = ["production", "verified"]
```

Tag names must match the regex pattern `^[-\w]+( +[-\w]+)*$`.

Sources: [wandb/sdk/artifacts/artifact.py:968-989](), [wandb/sdk/artifacts/_validators.py:149-169]()

---

## TTL (Time to Live) Policies

Artifacts support TTL policies to automate artifact lifecycle and deletion:

```mermaid
stateDiagram-v2
    [*] --> NoTTL: Default (no TTL)
    NoTTL --> Inherited: Inherit team TTL
    NoTTL --> Custom: User custom TTL set
    Inherited --> Custom: Override with custom
    Custom --> NoTTL: Disable TTL (None)
    Custom --> Inherited: Switch to inherit
    
    note right of NoTTL
      ttl_duration_seconds = None
      ttl_is_inherited = False
    end note
    
    note right of Inherited
      ttl_duration_seconds = team default
      ttl_is_inherited = True
    end note
    
    note right of Custom
      ttl_duration_seconds = user-specified
      ttl_is_inherited = False
    end note
```

Example usage:

```python
from datetime import timedelta
from wandb.sdk.artifacts.artifact_ttl import ArtifactTTL

artifact.ttl = timedelta(days=30)          # Set custom TTL
artifact.ttl = ArtifactTTL.INHERIT         # Inherit team TTL
artifact.ttl = None                         # Disable TTL
```

Restrictions:
- TTL cannot be set on link artifacts (must set on source)
- TTL cannot be applied to `wandb-history` artifacts
- TTL durations must be positive

Sources: [wandb/sdk/artifacts/artifact.py:884-945](), [wandb/sdk/artifacts/artifact_ttl.py](), [wandb/sdk/artifacts/_validators.py:227-234]()

---

## Artifact Linking

Linking allows artifacts in different collections or registries to reference the same underlying data immutably without duplication.

```mermaid
graph TB
    subgraph "Source Project: training"
        SourceSeq["Sequence: my-model"]
        SourceV3["v3 (source)<br/>_is_link=False"]
        SourceSeq --> SourceV3
    end
    
    subgraph "Target Project: model-registry"
        Portfolio["Portfolio: production"]
        LinkV1["v1 (link artifact)<br/>_is_link=True"]
        Portfolio --> LinkV1
    end
    
    LinkV1 -.->|"points to source artifact"| SourceV3
    
    subgraph "Link Artifact Metadata"
        LinkProps["_entity: model-registry<br/>_project: model-registry<br/>_name: production:v1<br/>_source_entity: training<br/>_source_project: training<br/>_source_name: my-model:v3"]
    end
    
    LinkV1 --> LinkProps
```

The `_is_link` flag is computed based on comparing artifact location and naming fields.

Properties behave as follows:

| Property             | Linked Artifact Behavior           | Source Artifact Behavior       |
|----------------------|----------------------------------|-------------------------------|
| `entity`, `project`, `name` | Returns link's project and name | Returns original project and name |
| `source_entity`, `source_project`, `source_name` | Returns original artifact | Returns self                   |
| `is_link`             | `True`                          | `False`                       |
| `source_artifact`     | Returns source artifact           | Returns self                   |
| `linked_artifacts`    | Empty list                       | List of all link artifacts     |

Links are created using the GraphQL mutation `link_artifact`:

```python
run.link_artifact(
    artifact=artifact,
    target_path="entity/registry-project/collection:alias"
)
```

Sources: [wandb/sdk/artifacts/artifact.py:432-446](), [wandb/sdk/artifacts/artifact.py:686-736](), [tools/graphql_codegen/artifacts/artifacts.graphql:292-306]()

---

## Validation System

W&B enforces strict validation on artifact metadata through the `_validators.py` module.

Validation highlights:

| Validator               | Purpose                         | Rules                                                              |
|-------------------------|---------------------------------|-------------------------------------------------------------------|
| `validate_artifact_name()` | Validate artifact names          | Max 128 chars, no `/` characters                                  |
| `validate_artifact_type()` | Validate artifact type strings   | No reserved prefixes (e.g. `wandb-`), max length check           |
| `validate_project_name()`  | Validate project/registry names  | No invalid URI chars, max length 128                              |
| `validate_aliases()`       | Validate alias names             | No `/` or `:` characters                                          |
| `validate_tags()`          | Validate tags                   | Regex pattern `^[-\w]+( +[-\w]+)*$`                              |
| `validate_metadata()`      | Validate metadata dict          | Max 100 keys, JSON-compatible values                             |

Reserved prefixes:
- `wandb-` reserved for internal artifact types
- Projects starting with `wandb-registry-` indicate registries
- `job` is a reserved type; users cannot set it

Two decorators enforce correct state usage:

- `@ensure_logged`: Methods and properties that require the artifact be logged
- `@ensure_not_finalized`: Methods to prevent modification after artifact finalized

Sources: [wandb/sdk/artifacts/_validators.py:65-234](), [wandb/sdk/artifacts/_validators.py:171-200]()

---

## Public API Relationships

```mermaid
graph TB
    Api["wandb.Api<br/>(Public API Entry)"]
    
    subgraph "Types Layer"
        ArtifactTypes["ArtifactTypes<br/>(iterable of types)"]
        ArtifactType["ArtifactType<br/>(single type)"]
    end
    
    subgraph "Collections Layer"
        ArtifactCollections["ArtifactCollections<br/>(iterable of collections)"]
        ArtifactCollection["ArtifactCollection<br/>(single collection)"]
    end
    
    subgraph "Artifact Versions"
        Artifacts["Artifacts<br/>(iterable of versions)"]
        Artifact["Artifact<br/>(single version)"]
        RunArtifacts["RunArtifacts (input/output)"]
    end
    
    subgraph "Registries"
        Registries["Registries<br/>(iterable)"]
        Registry["Registry<br/>(single)"]
        Collections["Collections in registry"]
        Versions["Versions in registry collections"]
    end
    
    Api --> ArtifactTypes
    Api --> Registries
    Api --> Registry
    
    ArtifactTypes --> ArtifactType
    ArtifactType --> ArtifactCollections
    ArtifactCollections --> ArtifactCollection
    ArtifactCollection --> Artifacts
    Artifacts --> Artifact
    
    Registry --> Collections
    Registry --> Versions
    Registries --> Collections
    Registries --> Versions
    Collections --> Artifact
    Versions --> Artifact
```

Usage examples:

```python
# Working with artifact types and collections
artifact_type = api.artifact_type("dataset", "my-project")
collections = artifact_type.collections()
collection = artifact_type.collection("my-dataset")

# Direct artifact access
artifact = api.artifact("entity/project/artifact:v0")

# Run-related artifacts (inputs and outputs)
run = api.run("entity/project/run_id")
output_artifacts = run.logged_artifacts()
input_artifacts = run.used_artifacts()

# Registry access and search
registry = api.registry("models", organization="acme-corp")
collections = registry.collections(filter={"tags": {"$in": ["prod"]}})
```

Sources: [wandb/apis/public/artifacts.py:165-273](), [wandb/apis/public/artifacts.py:368-703](), [wandb/apis/public/artifacts.py:713-825]()

---

## Storage Integration

Artifact storage uses a multi-backend architecture with pluggable `StoragePolicy` implementations to access various storage types.

```mermaid
graph TB
    subgraph "Storage Policy Layer"
        Policy["StoragePolicy<br/>(make_storage_policy)"]
    end
    
    subgraph "Handler Registry"
        Registry["StorageHandler Registry"]
        S3Handler["S3Handler<br/>s3://"]
        GCSHandler["GCSHandler<br/>gs://"]
        AzureHandler["AzureHandler<br/>azure://"]
        HTTPHandler["HTTPHandler<br/>http://"]
        LocalHandler["LocalFileHandler<br/>file://"]
        RefHandler["WBReferenceHandler<br/>wandb-artifact://"]
    end
    
    subgraph "Operations"
        Store["store_path()<br/>Upload file"]
        Load["load_path()<br/>Download file"]
        StoreBatch["store_file_batch()<br/>Batch upload"]
    end
    
    Policy --> Registry
    Registry --> S3Handler
    Registry --> GCSHandler
    Registry --> AzureHandler
    Registry --> HTTPHandler
    Registry --> LocalHandler
    Registry --> RefHandler
    
    S3Handler --> Store
    S3Handler --> Load
    GCSHandler --> Store
    GCSHandler --> Load
    
    Store --> StoreBatch
```

Storage handler selection resolves by URI scheme (e.g., `s3://`, `gs://`). Reference artifacts can point to external storage locations instead of duplicating data.

Sources: [wandb/sdk/artifacts/storage_handlers/](), [wandb/sdk/artifacts/storage_policies/](), [wandb/sdk/artifacts/_factories.py]()

---

## Artifact Instance Caching

The SDK maintains caches to avoid redundant artifact fetches:

```python
# Cache by server ID
artifact_instance_cache: dict[str, Artifact] = {}

# Cache by client-assigned draft ID
artifact_instance_cache_by_client_id: dict[str, Artifact] = {}
```

Fetching by server ID first checks cache, then queries backend if needed. This optimizes performance especially for repeated artifact accesses.

Sources: [wandb/sdk/artifacts/artifact.py:256-282](), [wandb/sdk/artifacts/artifact_instance_cache.py]()

---

## Incremental Artifact Versions (Drafts)

New artifact versions can be created incrementally as draft copies of existing committed artifacts:

```python
artifact = run.use_artifact("my-dataset:v5")
draft = artifact.new_draft()
draft.add_file("new_file.csv")
run.log_artifact(draft)  # commits as v6
```

The draft:
- Copies the manifest from the source artifact
- Has no server-assigned ID (pending state)
- Points back to source entity/project for proper lineage tracking

Sources: [wandb/sdk/artifacts/artifact.py:518-551]()

---

## File Download Process

Artifact file downloads happen lazily on first access:

```mermaid
sequenceDiagram
    participant User
    participant Artifact
    participant Manifest
    participant Entry
    participant Storage
    
    User->>Artifact: download()
    Artifact->>Manifest: get files
    loop For each manifest entry
        Manifest->>Entry: get entry details
        Entry->>Storage: download file (root, skip_cache)
        
        alt Cache hit
            Storage-->>Entry: local path
        else
            Storage->>Storage: fetch from backend/cloud
            Storage-->>Entry: local path
        end
        
        Entry-->>Manifest: file path
    end
    Manifest-->>Artifact: all files downloaded
    Artifact-->>User: root directory path
```

Users can specify the download root location and whether to skip local cache when downloading.

Sources: [wandb/sdk/artifacts/artifact.py:1435-1625](), [wandb/sdk/artifacts/artifact_manifest_entry.py]()

---

## GraphQL Query and Mutation Summary

### Queries

| Query Name                 | Purpose                            | Reported Fields                       |
|----------------------------|----------------------------------|-------------------------------------|
| `ARTIFACT_BY_ID_GQL`       | Fetch artifact by unique ID       | ID, digest, size, state, aliases    |
| `ARTIFACT_BY_NAME_GQL`     | Fetch artifact by name (legacy)   | Same as above                       |
| `ARTIFACT_MEMBERSHIP_BY_NAME_GQL` | Fetch by membership (new preferred) | Version index, aliases, artifact  |
| `PROJECT_ARTIFACTS_GQL`    | List artifacts within a collection | Pagination, filtering, ordering    |
| `FETCH_ARTIFACT_MANIFEST_GQL` | Fetch URL for artifact manifest  | Current manifest download URL       |
| `FETCH_LINKED_ARTIFACTS_GQL`| Retrieve all linked artifacts    | Artifact memberships, aliases       |

### Mutations

| Mutation Name              | Purpose                           | Key Input Fields                  |
|----------------------------|---------------------------------|---------------------------------|
| `UPDATE_ARTIFACT_GQL`      | Update metadata and TTL          | Description, metadata, TTL       |
| `ADD_ALIASES_GQL`          | Add alias names                  | Artifact ID, list of aliases     |
| `DELETE_ALIASES_GQL`       | Remove aliases                  | Artifact ID, list of aliases     |
| `LINK_ARTIFACT_GQL`        | Create an artifact link          | Artifact ID, target path         |
| `UNLINK_ARTIFACT_GQL`      | Remove a link                    | Artifact ID, portfolio name      |
| `DELETE_ARTIFACT_GQL`      | Delete an artifact version       | Artifact ID                     |

Sources: [wandb/sdk/artifacts/_generated/operations.py:1-1600](), [tools/graphql_codegen/artifacts/artifacts.graphql:1-307]()

---

This page provides a structured, high-level introduction to W&B's artifacts and registry systems. For detailed code explanations, usage examples, and implementation details, consult the linked child pages:
- [Artifact Management](#4.1)
- [Registry System](#4.2)

---

**Sources:**
- wandb/sdk/artifacts/artifact.py:1-182,128-346,432-446,518-551,884-945,946-989,1240-1296,1435-1625
- wandb/apis/public/artifacts.py:1-212,368-703,713-825
- wandb/sdk/artifacts/_validators.py:65-132,149-169,171-234,241-274
- wandb/sdk/artifacts/artifact_manifest.py
- wandb/sdk/artifacts/artifact_manifest_entry.py
- wandb/apis/public/registries/registry.py:36-112,221-292
- wandb/apis/public/registries/registries_search.py:1-202
- wandb/sdk/artifacts/_generated/operations.py:1-300
- wandb/sdk/artifacts/_generated/fragments.py:14-102
- tools/graphql_codegen/artifacts/artifacts.graphql:1-307

---

