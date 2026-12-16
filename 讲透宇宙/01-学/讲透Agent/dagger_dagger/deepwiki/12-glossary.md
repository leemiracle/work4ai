<!-- source: DeepWiki mcp.deepwiki.com · repo dagger/dagger · page 12 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changes/unreleased/Fixed-20260907-201921.yaml](.changes/unreleased/Fixed-20260907-201921.yaml)
- [core/git_host_history.go](core/git_host_history.go)
- [core/git_host_history_test.go](core/git_host_history_test.go)
- [core/integration/workspace_api_test.go](core/integration/workspace_api_test.go)
- [core/integration/workspace_synthetic_test.go](core/integration/workspace_synthetic_test.go)
- [core/schema/workspace.go](core/schema/workspace.go)
- [core/schema/workspace_checkpoint.go](core/schema/workspace_checkpoint.go)
- [core/schema/workspace_checkpoint_prompt_test.go](core/schema/workspace_checkpoint_prompt_test.go)
- [core/schema/workspace_overlay_search_test.go](core/schema/workspace_overlay_search_test.go)
- [core/schema/workspace_targets.go](core/schema/workspace_targets.go)
- [core/schema/workspace_test.go](core/schema/workspace_test.go)
- [core/workspace.go](core/workspace.go)
- [core/workspace_client_context.go](core/workspace_client_context.go)
- [core/workspace_context.go](core/workspace_context.go)
- [core/workspace_identity.go](core/workspace_identity.go)
- [core/workspace_identity_test.go](core/workspace_identity_test.go)
- [core/workspace_persistence_test.go](core/workspace_persistence_test.go)
- [dagger.lock](dagger.lock)
- [dagger.toml](dagger.toml)
- [dagql/builtins.go](dagql/builtins.go)
- [dagql/dagql_test.go](dagql/dagql_test.go)
- [dagql/directives.go](dagql/directives.go)
- [dagql/internal/pipes/schema.go](dagql/internal/pipes/schema.go)
- [dagql/internal/points/schema.go](dagql/internal/points/schema.go)
- [dagql/introspection/types.go](dagql/introspection/types.go)
- [dagql/nullables.go](dagql/nullables.go)
- [dagql/objects.go](dagql/objects.go)
- [dagql/server.go](dagql/server.go)
- [dagql/testdata/introspection.json](dagql/testdata/introspection.json)
- [dagql/types.go](dagql/types.go)
- [docs/current_docs/config/index.mdx](docs/current_docs/config/index.mdx)
- [docs/current_docs/config/migrate-dagger-json.mdx](docs/current_docs/config/migrate-dagger-json.mdx)
- [docs/current_docs/reference/client-libraries/index.mdx](docs/current_docs/reference/client-libraries/index.mdx)
- [docs/current_docs/reference/glossary.mdx](docs/current_docs/reference/glossary.mdx)
- [docs/netlify.toml](docs/netlify.toml)
- [docs/sidebars.ts](docs/sidebars.ts)
- [docs/versioned_docs/version-1.0-beta/config/includes.mdx](docs/versioned_docs/version-1.0-beta/config/includes.mdx)
- [docs/versioned_docs/version-1.0-beta/config/index.mdx](docs/versioned_docs/version-1.0-beta/config/index.mdx)
- [docs/versioned_docs/version-1.0-beta/config/migrate-dagger-json.mdx](docs/versioned_docs/version-1.0-beta/config/migrate-dagger-json.mdx)
- [docs/versioned_docs/version-1.0-beta/config/module-wiring.mdx](docs/versioned_docs/version-1.0-beta/config/module-wiring.mdx)
- [docs/versioned_docs/version-1.0-beta/config/user.mdx](docs/versioned_docs/version-1.0-beta/config/user.mdx)
- [docs/versioned_docs/version-1.0-beta/partials/version.js](docs/versioned_docs/version-1.0-beta/partials/version.js)
- [docs/versioned_docs/version-1.0-beta/reference/cli/index.mdx](docs/versioned_docs/version-1.0-beta/reference/cli/index.mdx)
- [docs/versioned_docs/version-1.0-beta/reference/config-files/dagger-toml.mdx](docs/versioned_docs/version-1.0-beta/reference/config-files/dagger-toml.mdx)
- [docs/versioned_docs/version-1.0-beta/reference/sdks/dang.mdx](docs/versioned_docs/version-1.0-beta/reference/sdks/dang.mdx)
- [docs/versioned_docs/version-1.0-beta/reference/sdks/python.mdx](docs/versioned_docs/version-1.0-beta/reference/sdks/python.mdx)
- [docs/versioned_docs/version-1.0-beta/reference/sdks/typescript.mdx](docs/versioned_docs/version-1.0-beta/reference/sdks/typescript.mdx)
- [docs/versioned_sidebars/version-1.0-beta-sidebars.json](docs/versioned_sidebars/version-1.0-beta-sidebars.json)
- [engine/session/git/git_capture.go](engine/session/git/git_capture.go)
- [engine/session/git/git_capture_test.go](engine/session/git/git_capture_test.go)

</details>



This page defines codebase-specific terms, jargon, abbreviations, and domain concepts used across the Dagger codebase. Each entry details technical implementation mechanics, data flows, key classes, functions, and precise code citations.

---

## Configuration & Workspace Management

### `dagger.toml`
The top-level configuration file that defines a Dagger **workspace**, listing member modules, remote pins, environment overrides, and global settings [dagger.toml:1-12](). It is parsed and managed by workspace resolution logic to establish project boundaries and module wiring [core/schema/workspace.go:33-56]().

Sources:
- [dagger.toml:1-12]()
- [core/schema/workspace.go:33-56]()

### `dagger-module.toml`
The module-level configuration file (historically `dagger.json`) residing at the root of an individual Dagger module directory [core/modulesource.go:180-182](). It specifies the module's name, SDK, dependencies, and code generation settings.

Sources:
- [core/modulesource.go:180-182]()

### `workspace`
A top-level execution and filesystem boundary represented by the `core.Workspace` struct [core/workspace.go:96-100](). A workspace aggregates source checkouts, read-only mounts, configuration files, and active environment parameters, providing unified access to project assets.

Sources:
- [core/workspace.go:96-100]()
- [core/schema/workspace.go:58-105]()

### `dag:// address`
A URI-like addressing scheme (`dag://<path>`) used to uniquely select workspace artifacts and resolve typed loaders directly through `Workspace.resolve` without falling back to external resolution [core/schema/workspace.go:59-65]().

Sources:
- [core/schema/workspace.go:59-65]()

### `toolchain`
External dependencies or execution runtimes (such as compilers, linters, or SDK toolchains) declared in `dagger.toml` or module configurations that are automatically provisioned and consumed during module execution [dagger.toml:28-31]().

Sources:
- [dagger.toml:28-31]()

```mermaid
graph TD
    A["Natural Language: Workspace Config"] --> B["Code Entity: core.Workspace"]
    C["Natural Language: Module Config"] --> D["Code Entity: ModuleSource"]
    E["Natural Language: DAG Address"] --> F["Code Entity: workspaceSchema.resolve"]

    subgraph "Natural Language Space"
        A
        C
        E
    end

    subgraph "Code Entity Space"
        B["core/workspace.go:Workspace"]
        D["core/modulesource.go:ModuleSource"]
        F["core/schema/workspace.go:resolve"]
    end
```

Sources:
- [core/workspace.go:96-100]()
- [core/modulesource.go:180-182]()
- [core/schema/workspace.go:59-65]()

---

## Core Data Structures & Identifiers

### `call.ID`
A content-addressed identifier structure (`call.ID`) that uniquely identifies objects, receivers, field selections, and their arguments within `dagql` [dagql/call/id.go:1-10](). It forms the backbone of Dagger's execution graph and caching mechanism.

Sources:
- [dagql/call/id.go:1-10]()

### `recipe ID`
A canonical, semantic recipe identifier requested via the `recipe: true` argument on object IDs (`RecipeIDable`), representing the semantic definition required to reproduce an object rather than a session-local runtime handle [dagql/objects.go:141-180]().

Sources:
- [dagql/objects.go:141-180]()

### `changeset`
An object tracking filesystem diffs, patches, and code modifications produced by generators or workspace edits [core/schema/workspace.go:43-52]().

Sources:
- [core/schema/workspace.go:43-52]()

### `overlay`
A filesystem overlay mechanism that combines a base directory or workspace source with modifications or mounts without mutating the underlying base content [core/workspace.go:110-120]() [core/schema/workspace_test.go:121-127]().

Sources:
- [core/workspace.go:110-120]()
- [core/schema/workspace_test.go:121-127]()

### `checkpoint`
A saved state or snapshot point within a workspace or git host history, allowing integration previews and commit comparisons [core/schema/workspace.go:80-88]().

Sources:
- [core/schema/workspace.go:80-88]()

### `artifact`
A typed collection or individual build output managed by `core.Artifact` and exposed to CLI and LLM tool environments via address resolution [core/schema/workspace.go:61-64]().

Sources:
- [core/schema/workspace.go:61-64]()

---

## Execution Engine & dagql

### `dagql`
The custom GraphQL server and query execution engine powering Dagger's API (`dagql.Server`), providing dynamic schema mutation, resolvers, and caching [dagql/server.go:35-42]().

Sources:
- [dagql/server.go:35-42]()

### `part`
An individual evaluable piece of a result's value identified by `dagql.PartKey`, enabling fine-grained cache partitioning and snapshot sharing [dagql/types.go:180-185]().

Sources:
- [dagql/types.go:180-185]()

### `snapshot sharing`
The engine mechanism allowing immutable BuildKit snapshots and cache parts to be shared across concurrent queries and sessions [dagql/types.go:180-188]().

Sources:
- [dagql/types.go:180-188]()

### `client scope`
The isolation boundary separating individual client connections, session caches, and per-client configurations within the Dagger Engine [dagql/server.go:68-73]().

Sources:
- [dagql/server.go:68-73]()

### `lifecycle lease`
Resource leases managed by the engine to control the retention and garbage collection of active session resources, blobs, and references [dagql/types.go:159-163]().

Sources:
- [dagql/types.go:159-163]()

### `passthrough span`
Telemetry spans that bypass normal transformation or filtering to preserve raw trace provenance across execution boundaries [core/schema/workspace.go:33-39]().

Sources:
- [core/schema/workspace.go:33-39]()

### `wcprof`
Workspace and engine profiling tools integrated with OpenTelemetry and internal tracing (`wcprof`) to analyze performance hotspots [dagql/objects.go:21-22]().

Sources:
- [dagql/objects.go:21-22]()

```mermaid
graph TD
    A["Natural Language: GraphQL Engine"] --> B["Code Entity: dagql.Server"]
    C["Natural Language: Cache Part"] --> D["Code Entity: dagql.PartKey"]
    E["Natural Language: Profiler"] --> F["Code Entity: wcprof"]

    subgraph "Natural Language Space"
        A
        C
        E
    end

    subgraph "Code Entity Space"
        B["dagql/server.go:Server"]
        D["dagql/types.go:PartKey"]
        F["engine/wcprof"]
    end
```

Sources:
- [dagql/server.go:35-42]()
- [dagql/types.go:180-185]()
- [dagql/objects.go:21-22]()

---

## Modules, Checks & Generators

### `check`
A validation function annotated with `@check` in modules, used for linting and testing via `dagger check` [dagger.toml:148-152]().

Sources:
- [dagger.toml:148-152]()

### `generator`
A module function annotated with `@generate` that produces changesets or generated code files [dagger.toml:42-48]().

Sources:
- [dagger.toml:42-48]()

### `Dang SDK`
Dagger's GraphQL-native SDK (`dang-sdk`) utilizing `.dang` files and schema-first definitions for building modules interpreted directly by the engine [dagger.toml:146-147]().

Sources:
- [dagger.toml:146-147]()

---

## AI, MCP & Agent Tooling

### `MCP`
The Model Context Protocol integration enabling LLMs to interact with Dagger functions and tools natively [dagger.toml:179-180]().

Sources:
- [dagger.toml:179-180]()

### `object tools`
The binding of Dagger objects as callable tools via `withTools` in LLM environments [dagger.toml:179-184]().

Sources:
- [dagger.toml:179-184]()

### `continuation`
Stateful resumption mechanisms supporting trace-native agent and LLM execution flows [dagger.toml:197-202]().

Sources:
- [dagger.toml:197-202]()

### `dagui`
The terminal user interface (TUI) and BubbleTea-based visualization frontend (`dagql/idtui`) for rendering execution traces, checks, and conversation reports [dagger.toml:131-131]().

Sources:
- [dagger.toml:131-131]()