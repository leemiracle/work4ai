<!-- source: DeepWiki mcp.deepwiki.com · repo wasmerio/wasmer · page 8 Package Ecosystem · fetched 2026-11-16 -->

# Package Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [lib/backend-api/schema.graphql](lib/backend-api/schema.graphql)
- [lib/backend-api/src/query.rs](lib/backend-api/src/query.rs)
- [lib/backend-api/src/types.rs](lib/backend-api/src/types.rs)
- [lib/c-api/Cargo.toml](lib/c-api/Cargo.toml)
- [lib/cli/Cargo.toml](lib/cli/Cargo.toml)
- [lib/cli/src/commands/app/create.rs](lib/cli/src/commands/app/create.rs)
- [lib/cli/src/commands/app/deploy.rs](lib/cli/src/commands/app/deploy.rs)
- [lib/cli/src/commands/app/info.rs](lib/cli/src/commands/app/info.rs)
- [lib/cli/src/commands/app/logs.rs](lib/cli/src/commands/app/logs.rs)
- [lib/cli/src/commands/app/purge_cache.rs](lib/cli/src/commands/app/purge_cache.rs)
- [lib/cli/src/commands/app/version/activate.rs](lib/cli/src/commands/app/version/activate.rs)
- [lib/cli/src/commands/container/unpack.rs](lib/cli/src/commands/container/unpack.rs)
- [lib/cli/src/commands/package/build.rs](lib/cli/src/commands/package/build.rs)
- [lib/cli/src/commands/package/common/macros.rs](lib/cli/src/commands/package/common/macros.rs)
- [lib/cli/src/commands/package/common/mod.rs](lib/cli/src/commands/package/common/mod.rs)
- [lib/cli/src/commands/package/common/wait.rs](lib/cli/src/commands/package/common/wait.rs)
- [lib/cli/src/commands/package/mod.rs](lib/cli/src/commands/package/mod.rs)
- [lib/cli/src/commands/package/publish.rs](lib/cli/src/commands/package/publish.rs)
- [lib/cli/src/commands/package/push.rs](lib/cli/src/commands/package/push.rs)
- [lib/cli/src/commands/package/tag.rs](lib/cli/src/commands/package/tag.rs)
- [lib/cli/src/commands/package/unpack.rs](lib/cli/src/commands/package/unpack.rs)
- [lib/cli/src/commands/ssh.rs](lib/cli/src/commands/ssh.rs)
- [lib/cli/src/edge_config.rs](lib/cli/src/edge_config.rs)
- [lib/cli/src/utils/mod.rs](lib/cli/src/utils/mod.rs)
- [lib/cli/src/utils/package_wizard/mod.rs](lib/cli/src/utils/package_wizard/mod.rs)
- [lib/cli/src/utils/prompts.rs](lib/cli/src/utils/prompts.rs)
- [lib/journal/Cargo.toml](lib/journal/Cargo.toml)
- [lib/sys-utils/Cargo.toml](lib/sys-utils/Cargo.toml)
- [lib/virtual-fs/Cargo.toml](lib/virtual-fs/Cargo.toml)
- [lib/virtual-net/Cargo.toml](lib/virtual-net/Cargo.toml)
- [lib/wai-bindgen-wasmer/Cargo.toml](lib/wai-bindgen-wasmer/Cargo.toml)
- [lib/wasi-types/Cargo.toml](lib/wasi-types/Cargo.toml)
- [lib/wasix/Cargo.toml](lib/wasix/Cargo.toml)
- [tests/lib/wast/Cargo.toml](tests/lib/wast/Cargo.toml)

</details>



The package ecosystem provides the infrastructure for building, publishing, and distributing WebAssembly packages in the Wasmer platform. It encompasses the WebC container format for packaging applications, the WAPM (WebAssembly Package Manager) registry for hosting packages, and CLI tooling for package management operations. This system enables developers to share and reuse WebAssembly modules as versioned, distributable artifacts.

For detailed information about the WebC container format structure, see [WebC Container Format](#8.1). For registry API integration and GraphQL operations, see [WAPM Registry Integration](#8.2).

## Package Structure and Identification

Wasmer packages use two primary identification mechanisms: content-addressable hashing and human-readable naming.

### Package Manifest

Every package is defined by a `wasmer.toml` manifest file that contains metadata, dependencies, and execution configuration.

```toml
[package]
name = "namespace/package-name"
version = "1.0.0"
description = "Package description"
license = "MIT"
```

The manifest is represented by the `Manifest` type in [lib/config/src/package/manifest.rs]() and loaded using `load_package_manifest()` in [lib/cli/src/utils/mod.rs:78-109]().

### Package Identification Schemes

| Identifier Type | Format | Example | Usage |
|----------------|--------|---------|-------|
| **Hash-based** | `sha256:[hash]` | `sha256:abc123...` | Content-addressable, immutable |
| **Named** | `namespace/name@version` | `wasmer/python@3.12.6` | Human-readable, versioned |
| **Named (latest)** | `namespace/name` | `wasmer/python` | Resolves to latest version |

The `PackageIdent` enum in `wasmer-config` represents these identification schemes [lib/config/src/package/ident.rs]().

**Sources:** [lib/cli/src/commands/package/publish.rs:1-122](), [lib/cli/src/utils/mod.rs:73-109](), [Cargo.toml:88-94]()

## Package Publishing Workflow

The package publishing process consists of three distinct phases: build, push, and tag.

### Publishing Flow Diagram

```mermaid
graph TB
    Start["Developer Workspace"]
    
    subgraph "Build Phase"
        Manifest["wasmer.toml<br/>Manifest"]
        Build["PackageBuild::execute()"]
        Validate["Validate Manifest"]
        Compile["Compile to WebC"]
        Hash["Calculate SHA256"]
        Webc["package.webc<br/>Container File"]
    end
    
    subgraph "Push Phase"
        PushCmd["PackagePush::push()"]
        GetSignedUrl["get_signed_url_for_package_upload()"]
        S3Upload["HTTP PUT to S3"]
        S3Storage["S3 Bucket<br/>Package Binary Storage"]
        ReleaseId["PackageWebc<br/>release_id"]
    end
    
    subgraph "Tag Phase"
        TagCmd["PackageTag::do_tag()"]
        TagMutation["tag_package_release<br/>GraphQL Mutation"]
        Registry["WAPM Registry<br/>GraphQL API"]
        PackageVersion["PackageVersion<br/>namespace/name@version"]
    end
    
    subgraph "Wait Phase"
        WaitCheck["wait_package()"]
        PollState["Poll PackageVersionState"]
        States["container: ready<br/>bindings: ready<br/>native_executables: ready"]
    end
    
    Start --> Manifest
    Manifest --> Build
    Build --> Validate
    Validate --> Compile
    Compile --> Hash
    Hash --> Webc
    
    Webc --> PushCmd
    PushCmd --> GetSignedUrl
    GetSignedUrl --> S3Upload
    S3Upload --> S3Storage
    S3Storage --> ReleaseId
    
    ReleaseId --> TagCmd
    TagCmd --> TagMutation
    TagMutation --> Registry
    Registry --> PackageVersion
    
    PackageVersion --> WaitCheck
    WaitCheck --> PollState
    PollState --> States
```

**Sources:** [lib/cli/src/commands/package/publish.rs:82-122](), [lib/cli/src/commands/package/push.rs:58-184](), [lib/cli/src/commands/package/tag.rs:151-254]()

### Build Phase

The build phase creates a WebC container from the package manifest and source files.

```mermaid
graph LR
    BuildCmd["PackageBuild"]
    LoadManifest["load_package_manifest()"]
    CreatePackage["Package::from_manifest()"]
    WriteWebc["write_webc()"]
    CalcHash["SHA256 Digest"]
    
    BuildCmd --> LoadManifest
    LoadManifest --> CreatePackage
    CreatePackage --> WriteWebc
    WriteWebc --> CalcHash
```

The build operation is implemented in `PackageBuild::execute()` [lib/cli/src/commands/package/build.rs:49-118](), which:

1. Loads the manifest from `wasmer.toml`
2. Constructs a `Package` object containing all files and metadata
3. Serializes to WebC format
4. Computes SHA256 hash for content addressing

**Sources:** [lib/cli/src/commands/package/build.rs:1-118](), [Cargo.toml:94]()

### Push Phase

The push phase uploads the package binary to S3 storage and registers it with the backend.

```mermaid
sequenceDiagram
    participant CLI as PackagePush
    participant API as WasmerClient
    participant Backend as Registry Backend
    participant S3 as S3 Storage
    
    CLI->>API: get_signed_url_for_package_upload(hash)
    API->>Backend: GraphQL Query
    Backend->>API: SignedUrl { url, method: "PUT" }
    
    CLI->>S3: HTTP PUT package.webc
    S3-->>CLI: 200 OK
    
    CLI->>API: push_package_release(namespace, signed_url)
    API->>Backend: GraphQL Mutation
    Backend->>Backend: Verify S3 upload
    Backend-->>API: PackageWebc { id, webc_url }
    API-->>CLI: (namespace, PackageHash)
```

Key implementation in [lib/cli/src/commands/package/push.rs:100-184]():

- **Namespace Resolution**: Determines package owner via `get_namespace()` [lib/cli/src/commands/package/push.rs:59-88]()
- **Signed URL**: Requests time-limited S3 upload URL via GraphQL [lib/backend-api/src/query.rs:880-909]()
- **Upload**: Transfers binary using `upload()` helper [lib/cli/src/commands/package/common/mod.rs:38-130]()
- **Registration**: Calls `push_package_release` mutation [lib/backend-api/src/types.rs:463-469]()

**Sources:** [lib/cli/src/commands/package/push.rs:58-184](), [lib/cli/src/commands/package/common/mod.rs:38-130](), [lib/backend-api/src/query.rs:880-909]()

### Tag Phase

The tag phase associates a human-readable version identifier with the uploaded package hash.

The `PackageTag::do_tag()` method [lib/cli/src/commands/package/tag.rs:151-254]() invokes the `tag_package_release` GraphQL mutation with:

| Field | Source | Description |
|-------|--------|-------------|
| `package_release_id` | Push phase | Registry ID of uploaded binary |
| `namespace` | CLI flag / manifest | Package owner |
| `name` | CLI flag / manifest | Package name |
| `version` | CLI flag / manifest | Semantic version |
| `manifest` | wasmer.toml | Full manifest as JSON |
| `description` | Manifest | Package description |
| `license` | Manifest | License identifier |
| `readme` | README.md | README contents |

The mutation definition is in [lib/backend-api/src/types.rs:493-498]().

**Sources:** [lib/cli/src/commands/package/tag.rs:151-254](), [lib/backend-api/src/types.rs:493-504]()

### Wait Phase

After publishing, packages undergo asynchronous processing to generate bindings and native executables.

```mermaid
stateDiagram-v2
    [*] --> Uploaded
    Uploaded --> ContainerProcessing: Backend ingests WebC
    ContainerProcessing --> ContainerReady: WebC validated
    ContainerReady --> BindingsGeneration: Generate language bindings
    BindingsGeneration --> BindingsReady: Python, JS, etc.
    BindingsReady --> NativeCompilation: Cross-compile to native
    NativeCompilation --> NativeReady: x64, ARM64, etc.
    NativeReady --> [*]
```

The `PublishWait` enum defines wait conditions [lib/cli/src/commands/package/common/wait.rs:5-12]():

- `None`: Return immediately after tagging
- `Container`: Wait for WebC validation
- `NativeExecutables`: Wait for cross-compilation
- `Bindings`: Wait for language binding generation
- `All`: Wait for all processing to complete

Implementation uses `wait_package()` [lib/cli/src/commands/package/common/wait.rs:52-177]() which polls `get_package_version()` [lib/backend-api/src/query.rs:921-935]() to check `PackageVersionState` [lib/backend-api/src/types.rs:1780-1792]().

**Sources:** [lib/cli/src/commands/package/common/wait.rs:1-177](), [lib/backend-api/src/query.rs:921-935]()

## Registry Architecture

The WAPM registry is a GraphQL-based service that manages package metadata, versions, and access control.

### Registry Components

```mermaid
graph TB
    subgraph "Client Layer"
        CLI["wasmer CLI"]
        SDKs["Language SDKs"]
    end
    
    subgraph "API Layer"
        WasmerClient["WasmerClient<br/>lib/backend-api"]
        GraphQLQueries["GraphQL Operations"]
        AuthToken["Authentication Token"]
    end
    
    subgraph "Registry Backend"
        GraphQLAPI["GraphQL API<br/>schema.graphql"]
        
        subgraph "Mutations"
            PushRelease["push_package_release"]
            TagRelease["tag_package_release"]
            CreateSignedUrl["get_signed_url"]
        end
        
        subgraph "Queries"
            GetPackage["get_package"]
            GetPackageVersion["get_package_version"]
            GetPackageRelease["get_package_release"]
        end
    end
    
    subgraph "Storage Layer"
        S3["S3 Compatible Storage<br/>.webc binaries"]
        Database["PostgreSQL<br/>Metadata"]
    end
    
    CLI --> WasmerClient
    SDKs --> WasmerClient
    WasmerClient --> AuthToken
    WasmerClient --> GraphQLQueries
    
    GraphQLQueries --> GraphQLAPI
    
    GraphQLAPI --> PushRelease
    GraphQLAPI --> TagRelease
    GraphQLAPI --> CreateSignedUrl
    GraphQLAPI --> GetPackage
    GraphQLAPI --> GetPackageVersion
    GraphQLAPI --> GetPackageRelease
    
    PushRelease --> Database
    TagRelease --> Database
    GetPackage --> Database
    GetPackageVersion --> Database
    GetPackageRelease --> Database
    
    CreateSignedUrl --> S3
    PushRelease --> S3
```

**Sources:** [lib/backend-api/src/query.rs:1-1350](), [lib/backend-api/schema.graphql:1-100]()

### GraphQL Type System

The registry uses a rich GraphQL schema for package metadata:

| Type | Purpose | Key Fields |
|------|---------|------------|
| `Package` | Package entity | `id`, `package_name`, `namespace`, `last_version` |
| `PackageVersion` | Specific version | `id`, `version`, `created_at`, `distribution` |
| `PackageWebc` | Binary release | `id`, `webc_url`, `webc_sha256`, `tag` |
| `PackageDistribution` | Download info | `download_url`, `pirita_download_url`, `webc_version` |
| `WebcImage` | WebC metadata | `webc_url`, `webc_sha256`, `file_size`, `manifest` |

Type definitions are in [lib/backend-api/src/types.rs:140-213]().

### Authentication and Authorization

Package operations require authentication via API token:

1. Token stored in `$WASMER_DIR/wasmer.toml` via `wasmer login`
2. Sent in `Authorization: Bearer <token>` header
3. Backend validates and checks permissions via `viewer_can()` [lib/backend-api/src/types.rs:56-61]()

Permission checking for package publishing uses `OwnerAction::PublishPackage` [lib/backend-api/src/types.rs:64-67]().

**Sources:** [lib/backend-api/src/types.rs:56-213](), [lib/backend-api/schema.graphql:100-120]()

## Package Download and Resolution

Packages can be downloaded by hash or by name/version specifier.

### Download Resolution Flow

```mermaid
graph TD
    Input["Package Identifier"]
    
    CheckType{"Identifier Type?"}
    
    Hash["PackageHash<br/>sha256:..."]
    Named["NamedPackageIdent<br/>namespace/name@version"]
    
    GetRelease["get_package_release(hash)<br/>GraphQL Query"]
    GetVersion["get_package_version(name, version)<br/>GraphQL Query"]
    
    Distribution["PackageDistribution"]
    
    DownloadUrl["webc_url or<br/>pirita_download_url"]
    HttpGet["HTTP GET"]
    WebcFile["package.webc"]
    
    Input --> CheckType
    CheckType -->|Hash| Hash
    CheckType -->|Named| Named
    
    Hash --> GetRelease
    Named --> GetVersion
    
    GetRelease --> Distribution
    GetVersion --> Distribution
    
    Distribution --> DownloadUrl
    DownloadUrl --> HttpGet
    HttpGet --> WebcFile
```

The `fetch_webc_package()` function [lib/backend-api/src/query.rs:439-521]() implements download resolution:

- Hash-based: Queries `get_package_release` [lib/backend-api/src/query.rs:448-452]()
- Named: Queries `get_package_version` [lib/backend-api/src/query.rs:465-472]()
- Downloads from `webc_url` or constructs public URL

**Sources:** [lib/backend-api/src/query.rs:439-521](), [lib/backend-api/src/types.rs:413-435]()

## CLI Package Commands

The CLI provides a comprehensive set of package management commands.

### Command Summary

| Command | Module | Purpose |
|---------|--------|---------|
| `wasmer package build` | [lib/cli/src/commands/package/build.rs]() | Build WebC from manifest |
| `wasmer package publish` | [lib/cli/src/commands/package/publish.rs]() | Push and tag in one operation |
| `wasmer package push` | [lib/cli/src/commands/package/push.rs]() | Upload binary to registry |
| `wasmer package tag` | [lib/cli/src/commands/package/tag.rs]() | Tag existing hash with version |
| `wasmer package download` | [lib/cli/src/commands/package/download.rs]() | Download package locally |

### Publish Command Options

The `PackagePublish` struct [lib/cli/src/commands/package/publish.rs:20-79]() supports:

```bash
wasmer package publish [OPTIONS] [path]

Options:
  --namespace <namespace>     Override package namespace
  --name <name>              Override package name
  --version <version>        Override package version
  --bump                     Auto-increment patch version
  --no-validate              Skip validation
  --wait [<when>]            Wait for processing (none|container|bindings|all)
  --timeout <duration>       Query timeout (default: 5m)
  --non-interactive          No user prompts
  --dry-run                  Simulate without uploading
```

**Sources:** [lib/cli/src/commands/package/publish.rs:1-122](), [lib/cli/src/commands/package/build.rs:13-32]()

### Interactive Namespace Selection

When namespace is not specified, the CLI prompts the user to select from available namespaces:

```mermaid
sequenceDiagram
    participant CLI
    participant User
    participant API as WasmerClient
    
    CLI->>API: current_user_with_namespaces()
    API-->>CLI: UserWithNamespaces { namespaces: [...] }
    
    CLI->>User: prompt_for_namespace("Choose namespace...")
    User-->>CLI: Selected namespace
    
    CLI->>API: viewer_can(PublishPackage, namespace)
    API-->>CLI: true/false
    
    alt Has Permission
        CLI->>CLI: Proceed with publish
    else No Permission
        CLI->>User: Error: No permission
    end
```

Implementation in `prompt_for_namespace()` [lib/cli/src/utils/prompts.rs:75-122]() displays user namespaces from `GetCurrentUserWithNamespaces` query [lib/backend-api/src/types.rs:123-132]().

**Sources:** [lib/cli/src/utils/prompts.rs:75-122](), [lib/backend-api/src/types.rs:123-132](), [lib/cli/src/commands/package/push.rs:59-88]()

## Package Versioning and Bumping

Package versions follow semantic versioning (major.minor.patch).

The `--bump` flag auto-increments the patch version:

```rust
// From PackagePublish::run_async()
if self.bump && user_version.patch < u64::MAX {
    user_version.patch += 1;
    // Update manifest on disk
    update_manifest_version(manifest_path, &user_version).await?;
}
```

Implementation spans [lib/cli/src/commands/package/publish.rs]() and [lib/cli/src/commands/package/tag.rs:120-149]().

**Sources:** [lib/cli/src/commands/package/publish.rs:74](), [lib/cli/src/commands/package/tag.rs:120-149]()

## Integration with App Deployment

Package publishing integrates with app deployment workflows.

```mermaid
graph LR
    AppYaml["app.yaml<br/>package: .<br/>"]
    
    CheckManifest{"wasmer.toml<br/>exists?"}
    
    Publish["PackagePublish<br/>--namespace owner"]
    
    PackageIdent["namespace/name@version"]
    
    Deploy["CmdAppDeploy<br/>--build-remote"]
    
    AppYaml --> CheckManifest
    CheckManifest -->|Yes| Publish
    Publish --> PackageIdent
    PackageIdent --> Deploy
    
    CheckManifest -->|No| Deploy
```

The `CmdAppDeploy` command can trigger package publishing via `--publish-package` flag [lib/cli/src/commands/app/deploy.rs:56-60]():

```rust
if self.publish_package {
    let package_ident = self.publish(
        client, 
        owner, 
        manifest_dir_path
    ).await?;
}
```

**Sources:** [lib/cli/src/commands/app/deploy.rs:152-187](), [lib/cli/src/commands/package/publish.rs:82-122]()

---

