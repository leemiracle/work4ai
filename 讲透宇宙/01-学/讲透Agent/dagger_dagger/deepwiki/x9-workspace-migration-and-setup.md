<!-- source: DeepWiki mcp.deepwiki.com · repo dagger/dagger · extra page Workspace Migration and Setup · fetched 2026-11-13 -->

# Workspace Migration and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dagger/modules/release/go.mod](.dagger/modules/release/go.mod)
- [.dagger/modules/release/go.sum](.dagger/modules/release/go.sum)
- [core/integration/module_migration_test.go](core/integration/module_migration_test.go)
- [core/integration/private_key_ro_dagger_modules_test_github.pem](core/integration/private_key_ro_dagger_modules_test_github.pem)
- [core/integration/ssh_helper.go](core/integration/ssh_helper.go)
- [core/integration/workspace_init_test.go](core/integration/workspace_init_test.go)
- [core/integration/workspace_migration_test.go](core/integration/workspace_migration_test.go)
- [core/schema/workspace_migrate.go](core/schema/workspace_migrate.go)
- [core/schema/workspace_migrate_module_config.go](core/schema/workspace_migrate_module_config.go)
- [core/schema/workspace_migrate_modules.go](core/schema/workspace_migrate_modules.go)
- [core/schema/workspace_migrate_parent.go](core/schema/workspace_migrate_parent.go)
- [core/workspace/legacy.go](core/workspace/legacy.go)
- [core/workspace/legacy_test.go](core/workspace/legacy_test.go)
- [core/workspace/migrate.go](core/workspace/migrate.go)
- [core/workspace/migrate_test.go](core/workspace/migrate_test.go)
- [core/workspace/module_migrate_test.go](core/workspace/module_migrate_test.go)
- [internal/cmd/dagger/module_init.go](internal/cmd/dagger/module_init.go)
- [internal/cmd/dagger/module_init_test.go](internal/cmd/dagger/module_init_test.go)
- [internal/cmd/dagger/sdk.go](internal/cmd/dagger/sdk.go)
- [internal/cmd/dagger/setup.go](internal/cmd/dagger/setup.go)

</details>



## Purpose and Scope
This document details the architecture, implementation, and execution flows for migrating legacy Dagger configurations (`dagger.json`) to the modern workspace layout (`dagger.toml` and `dagger-module.toml`), initializing new projects with `dagger init`, managing SDK scopes, and configuring toolchains.

Sources: `internal/cmd/dagger/setup.go:19-54` [internal/cmd/dagger/setup.go:19-54](), `core/workspace/legacy.go:30-45` [core/workspace/legacy.go:30-45]()

---

## 1. Legacy Configuration and Compatibility
Dagger supports transitioning older repositories from the legacy single-file `dagger.json` format to the workspace-centric `dagger.toml` and modular `dagger-module.toml` setup. The compatibility layer parses legacy structures into projection models that can be evaluated dynamically or migrated on-disk.

### Natural Language to Code Entity Mapping: Legacy Parsing
The following diagram links human-facing migration terms to their underlying Go code implementations in the `core/workspace` package.

```mermaid
graph TD
    LegacyProject[""Legacy Project (dagger.json)""] --> ParseCompat[""workspace.ParseCompatWorkspaceAt()""]
    CompatModel[""CompatWorkspace Structure""] --> CompatWorkspaceCode[""core/workspace.CompatWorkspace""]
    MainModule[""Main Module Projection""] --> CompatMain[""core/workspace.CompatMainModule""]
    Toolchains[""Legacy Toolchains""] --> CompatModules[""[]core/workspace.CompatWorkspaceModule""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `core/workspace/legacy.go:30-88` [core/workspace/legacy.go:30-88]()

The compatibility projection extracts modules, blueprints, and toolchains into `workspace.CompatWorkspace` structures using `workspace.ParseCompatWorkspaceAt` [core/workspace/legacy.go:78-87](). This allows the engine to run legacy projects without immediate modification or to build a precise on-disk migration plan.

Sources: `core/workspace/legacy.go:30-196` [core/workspace/legacy.go:30-196]()

---

## 2. Workspace Migration Architecture and Data Flow
Workspace migration is orchestrated via the GraphQL schema layer (`core/schema/workspace_migrate.go`) and executed either through CLI commands or direct API calls. The migration engine stages changes in-memory before writing them to disk.

### Migration Pipeline Data Flow
The sequence below illustrates how a migration request flows from the CLI/API through staging and planning into file modifications.

```mermaid
graph TD
    CLICommand[""CLI / API Request (dagger workspace migrate)""] --> SchemaMigrate[""schema.migrate()""]
    SchemaMigrate --> StageMigration[""schema.stageWorkspaceMigration()""]
    StageMigration --> LegacyMigrate[""schema.migrateLegacy()""]
    LegacyMigrate --> CompatDiscovery[""workspace.ParseMigrationCompatWorkspaceAt()""]
    
    StageMigration --> ModulePlanner[""schema.newModuleMigrationPlanner()""]
    ModulePlanner --> PlanMigration[""workspace.PlanModuleMigration()""]
    PlanMigration --> ResultBundle[""core.WorkspaceMigration Result""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `core/schema/workspace_migrate.go:128-206` [core/schema/workspace_migrate.go:128-206](), `core/schema/workspace_migrate_modules.go:30-67` [core/schema/workspace_migrate_modules.go:30-67]()

The core entrypoint `schema.migrate` [core/schema/workspace_migrate_modules.go:30-67]() calls `schema.stageWorkspaceMigration` [core/schema/workspace_migrate.go:78-140]() to evaluate legacy configuration files, construct migration plan bundles, resolve SDK references, and compute changeset diffs without altering the host until explicitly applied.

Sources: `core/schema/workspace_migrate.go:128-206` [core/schema/workspace_migrate.go:128-206](), `core/schema/workspace_migrate_modules.go:30-67` [core/schema/workspace_migrate_modules.go:30-67]()

---

## 3. Module Configuration Conversion (`dagger.json` to `dagger-module.toml`)
When converting individual modules or root configurations, legacy JSON properties are mapped to TOML structures.

- **In-place Replacement**: Plain module configs replace `dagger.json` with `dagger-module.toml` at the exact same path [core/schema/workspace_migrate_module_config.go:48-65]().
- **Source Preservation**: Relative paths (e.g., `source = "src"`) are preserved so external references by path remain valid [core/workspace/migrate_test.go:29-54]().
- **Workspace Scopes**: Subdirectory modules or toolchain dependencies are registered as workspace-managed SDK scopes inside `dagger.toml` [core/workspace/migrate.go:52-81]().

Sources: `core/schema/workspace_migrate_module_config.go:11-100` [core/schema/workspace_migrate_module_config.go:11-100](), `core/workspace/migrate.go:52-81` [core/workspace/migrate.go:52-81]()

---

## 4. Initialization and Setup Wizard (`dagger init`)
New project workspaces are initialized using the `dagger init` command [internal/cmd/dagger/setup.go:19-35](). 

### Initialization Flow
1. **Repository Verification**: Ensures the command is executed inside a valid local Git repository [internal/cmd/dagger/setup.go:28]().
2. **Configuration Detection**: Detects existing `dagger.toml` configurations or directs users to `dagger workspace migrate` if legacy workspace settings are present in `dagger.json` [internal/cmd/dagger/setup.go:24-26]().
3. **Workspace File Creation**: Creates an empty `dagger.toml` if no configuration exists, leaving existing module files untouched [internal/cmd/dagger/setup.go:26]().

Sources: `internal/cmd/dagger/setup.go:19-35` [internal/cmd/dagger/setup.go:19-35]()

---

## 5. SDK Scopes and Configuration Management
SDKs and their associated scopes are managed globally within the workspace configuration (`dagger.toml`). The CLI provides dedicated commands under `dagger sdk scope` to inspect and modify scope settings [internal/cmd/dagger/sdk.go:34-82]().

- **Scope Fields**: Scopes define whether a directory contains a module (`is-module`), the module name (`name`), and the owning runtime SDK (`sdk`) [internal/cmd/dagger/sdk.go:51-80]().
- **Config Edits**: Field modifications update `dagger.toml` directly without triggering immediate file generation or code scaffolding [internal/cmd/dagger/sdk.go:37]().

Sources: `internal/cmd/dagger/sdk.go:34-140` [internal/cmd/dagger/sdk.go:34-140]()

---

