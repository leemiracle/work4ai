<!-- source: DeepWiki mcp.deepwiki.com · repo dagger/dagger · page 2 Core API Objects · fetched 2026-11-13 -->

# Core API Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/container.go](core/container.go)
- [core/directory.go](core/directory.go)
- [core/file.go](core/file.go)
- [core/integration/container_test.go](core/integration/container_test.go)
- [core/integration/directory_test.go](core/integration/directory_test.go)
- [core/integration/file_test.go](core/integration/file_test.go)
- [core/persisted_visitors.go](core/persisted_visitors.go)
- [core/schema/container.go](core/schema/container.go)
- [core/schema/directory.go](core/schema/directory.go)
- [core/schema/file.go](core/schema/file.go)
- [core/util.go](core/util.go)
- [docs/docs-graphql/schema.graphqls](docs/docs-graphql/schema.graphqls)
- [docs/static/api/reference/index.html](docs/static/api/reference/index.html)
- [sdk/elixir/lib/dagger/gen/container.ex](sdk/elixir/lib/dagger/gen/container.ex)
- [sdk/elixir/lib/dagger/gen/file.ex](sdk/elixir/lib/dagger/gen/file.ex)
- [sdk/elixir/lib/dagger/gen/workspace.ex](sdk/elixir/lib/dagger/gen/workspace.ex)
- [sdk/php/generated/Container.php](sdk/php/generated/Container.php)
- [sdk/php/generated/File.php](sdk/php/generated/File.php)
- [sdk/php/generated/Workspace.php](sdk/php/generated/Workspace.php)
- [sdk/python/src/dagger/client/gen.py](sdk/python/src/dagger/client/gen.py)
- [sdk/rust/crates/dagger-sdk/src/gen.rs](sdk/rust/crates/dagger-sdk/src/gen.rs)
- [sdk/typescript/src/api/client.gen.ts](sdk/typescript/src/api/client.gen.ts)

</details>



## Purpose and scope

Dagger operations manipulate typed objects exposed through the GraphQL API. This page gives a high-level map of those objects and how they relate; each category’s operations and lifecycle are documented on its child page. The core `Container`, `Directory`, and `File` implementations are content-addressed values, while the schema exposes object fields and operations through `dagql`. [core/container.go:68-70](), [core/directory.go:45-48](), [core/file.go:34-38](), [core/schema/container.go:41-55]()

Sources: [core/container.go:68-70](), [core/directory.go:45-48](), [core/file.go:34-38](), [core/schema/container.go:41-55]()

## Core object map

The objects below are a practical map of the API categories covered in this section. A `Container` carries filesystem state and metadata, and its schema exposes operations such as `from`, `rootfs`, `directory`, and `file`. `Directory` and `File` represent filesystem values; `Directory` fields include operations such as `glob`, `withFile`, and `withDirectory`. [core/container.go:91-130](), [core/schema/container.go:69-80](), [core/schema/container.go:117-139](), [core/directory.go:45-63](), [core/schema/directory.go:63-68](), [core/schema/directory.go:91-116]()

The GraphQL `Address` type provides typed loading fields for several object categories, including containers, directories, files, Git references and repositories, secrets, and services. For details on each category, see the linked child pages below. [docs/docs-graphql/schema.graphqls:94-179]()

Sources: [core/container.go:91-130](), [core/schema/container.go:69-80](), [core/schema/container.go:117-139](), [core/directory.go:45-63](), [core/schema/directory.go:63-68](), [core/schema/directory.go:91-116](), [docs/docs-graphql/schema.graphqls:94-179]()

### Object categories

| Category | Role in the API | Details |
|---|---|---|
| `Container` | Container state, including a root filesystem, image configuration, platform, mounts, secrets, ports, and service bindings. [core/container.go:91-130]() | [Container Operations](#2.1) |
| `Directory` and `File` | Content-addressed filesystem objects. [core/directory.go:45-63](), [core/file.go:34-53]() | [Directory and File Operations](#2.2) |
| `Service` | A loadable API object associated with service management. [docs/docs-graphql/schema.graphqls:168-170]() | [Service Management](#2.3) |
| `GitRepository` and `GitRef` | Loadable repository and reference objects. [docs/docs-graphql/schema.graphqls:152-164]() | [Git Repository Integration](#2.4) |
| `Secret` | A loadable API object that can be included in container state. [docs/docs-graphql/schema.graphqls:165-167](), [core/container.go:114-116]() | [Secrets and Authentication](#2.5) |
| `Changeset` and generators | API concepts for changes and generated output; see the child page for details. [docs/docs-graphql/schema.graphqls:31-32](), [docs/docs-graphql/schema.graphqls:55-56]() | [Changesets and Generators](#2.6) |
| `EnvFile` and environment variables | Environment-related API objects; see the child page for parsing and configuration details. [docs/docs-graphql/schema.graphqls:94-100]() | [EnvFile and Environment Variables](#2.7) |
| `Artifact` and `Artifacts` | Artifact-related API objects; see the child page for collections and address handling. | [Artifacts and Collections](#2.8) |

Sources: [core/container.go:91-130](), [core/directory.go:45-63](), [core/file.go:34-53](), [docs/docs-graphql/schema.graphqls:31-32](), [docs/docs-graphql/schema.graphqls:55-56](), [docs/docs-graphql/schema.graphqls:94-100](), [docs/docs-graphql/schema.graphqls:152-179]()

## From API names to implementation entities

The GraphQL schema names object categories and exposes their operations; core structs hold implementation state, while schema resolver registration connects API fields to resolver functions. For example, `containerSchema.Install` registers a `container` query field, and `directorySchema.Install` registers a `directory` query field. [core/schema/container.go:37-52](), [core/schema/directory.go:26-35]()

**GraphQL fields and Go implementation**

```mermaid
flowchart LR
    gqlContainer["GraphQL field: container"]
    resolverContainer["containerSchema.Install"]
    coreContainer["core.Container"]
    gqlDirectory["GraphQL field: directory"]
    resolverDirectory["directorySchema.Install"]
    coreDirectory["core.Directory"]
    gqlFile["GraphQL type: File"]
    coreFile["core.File"]

    gqlContainer --> resolverContainer
    resolverContainer --> coreContainer
    gqlDirectory --> resolverDirectory
    resolverDirectory --> coreDirectory
    gqlFile --> coreFile
```

Sources: [core/schema/container.go:37-52](), [core/container.go:68-70](), [core/schema/directory.go:26-35](), [core/directory.go:45-48](), [core/file.go:34-38]()

## Composing filesystem and execution objects

The API lets callers move between container and filesystem objects: the container schema registers `rootfs`, `directory`, and `file` fields, while the directory schema registers file lookup and directory mutation fields. This provides a high-level path from container state to filesystem values and back into container workflows. [core/schema/container.go:117-139](), [core/schema/directory.go:91-116]()

**Container and filesystem transitions**

```mermaid
flowchart LR
    naturalContainer["Container workflow"]
    apiContainer["containerSchema.Install"]
    coreContainer["core.Container"]
    apiRootfs["rootfs"]
    apiDirectory["directory"]
    apiFile["file"]
    coreDirectory["core.Directory"]
    coreFile["core.File"]
    apiDirectoryOps["directorySchema.Install"]
    apiGlob["glob"]
    apiWithFile["withFile"]
    apiWithDirectory["withDirectory"]

    naturalContainer --> apiContainer
    apiContainer --> coreContainer
    coreContainer --> apiRootfs
    coreContainer --> apiDirectory
    coreContainer --> apiFile
    apiRootfs --> coreDirectory
    apiDirectory --> coreDirectory
    apiFile --> coreFile
    coreDirectory --> apiDirectoryOps
    apiDirectoryOps --> apiGlob
    apiDirectoryOps --> apiWithFile
    apiDirectoryOps --> apiWithDirectory
```

Sources: [core/schema/container.go:117-139](), [core/schema/directory.go:26-35](), [core/schema/directory.go:63-68](), [core/schema/directory.go:91-116](), [core/container.go:68-70](), [core/directory.go:45-48](), [core/file.go:34-38]()

## Child pages

- [Container Operations](#2.1) — Container construction, execution, mounts, exports, terminal access, and image handling.
- [Directory and File Operations](#2.2) — Filesystem reads, writes, filtering, comparison, and export.
- [Service Management](#2.3) — Service lifecycle, bindings, networking, and health checks.
- [Git Repository Integration](#2.4) — Repository and ref workflows.
- [Secrets and Authentication](#2.5) — Secret sources, handling, and use in containers.
- [Changesets and Generators](#2.6) — Filesystem change tracking and generation.
- [EnvFile and Environment Variables](#2.7) — Dotenv parsing and environment configuration.
- [Artifacts and Collections](#2.8) — Artifact objects, collections, and address resolution.

Sources: [core/container.go:68-130](), [core/directory.go:45-63](), [core/file.go:34-53](), [docs/docs-graphql/schema.graphqls:94-179]()

---

