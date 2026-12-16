<!-- source: DeepWiki mcp.deepwiki.com · repo dagger/dagger · extra page Workspace Configuration and Modules · fetched 2026-11-13 -->

# Workspace Configuration and Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changes/unreleased/Added-20260917-150000.yaml](.changes/unreleased/Added-20260917-150000.yaml)
- [.changes/unreleased/Fixed-20260901-194652.yaml](.changes/unreleased/Fixed-20260901-194652.yaml)
- [.changes/unreleased/Fixed-20260917-150000.yaml](.changes/unreleased/Fixed-20260917-150000.yaml)
- [.changes/unreleased/Fixed-20261016-125101-14707.yaml](.changes/unreleased/Fixed-20261016-125101-14707.yaml)
- [core/integration/command_hints_test.go](core/integration/command_hints_test.go)
- [core/integration/env_helpers_test.go](core/integration/env_helpers_test.go)
- [core/integration/lockfile_test.go](core/integration/lockfile_test.go)
- [core/integration/module_helpers_test.go](core/integration/module_helpers_test.go)
- [core/integration/module_loading_test.go](core/integration/module_loading_test.go)
- [core/integration/module_path_inputs_test.go](core/integration/module_path_inputs_test.go)
- [core/integration/module_private_deps_test.go](core/integration/module_private_deps_test.go)
- [core/integration/testdata/modules/go/worktree-context-entries/dagger.json](core/integration/testdata/modules/go/worktree-context-entries/dagger.json)
- [core/integration/testdata/modules/go/worktree-context-entries/main.go](core/integration/testdata/modules/go/worktree-context-entries/main.go)
- [core/integration/workspace_compat_test.go](core/integration/workspace_compat_test.go)
- [core/integration/workspace_config_test.go](core/integration/workspace_config_test.go)
- [core/integration/workspace_cwd_test.go](core/integration/workspace_cwd_test.go)
- [core/integration/workspace_env_management_test.go](core/integration/workspace_env_management_test.go)
- [core/integration/workspace_modules_test.go](core/integration/workspace_modules_test.go)
- [core/integration/workspace_selection_test.go](core/integration/workspace_selection_test.go)
- [core/integration/workspace_settings_test.go](core/integration/workspace_settings_test.go)
- [core/integration/workspace_sparse_base_test.go](core/integration/workspace_sparse_base_test.go)
- [core/integration/workspace_test.go](core/integration/workspace_test.go)
- [core/integration/workspace_user_config_test.go](core/integration/workspace_user_config_test.go)
- [core/schema/lockfile.go](core/schema/lockfile.go)
- [core/schema/lockfile_test.go](core/schema/lockfile_test.go)
- [core/schema/workspace_builders.go](core/schema/workspace_builders.go)
- [core/schema/workspace_client.go](core/schema/workspace_client.go)
- [core/schema/workspace_config.go](core/schema/workspace_config.go)
- [core/schema/workspace_lock.go](core/schema/workspace_lock.go)
- [core/schema/workspace_module.go](core/schema/workspace_module.go)
- [core/schema/workspace_overlay_test.go](core/schema/workspace_overlay_test.go)
- [core/schema/workspace_sdk.go](core/schema/workspace_sdk.go)
- [core/schema/workspace_sdk_test.go](core/schema/workspace_sdk_test.go)
- [core/schema/workspace_settings_hints.go](core/schema/workspace_settings_hints.go)
- [core/schema/workspace_settings_hints_test.go](core/schema/workspace_settings_hints_test.go)
- [core/workspace/config.go](core/workspace/config.go)
- [core/workspace/config_document.go](core/workspace/config_document.go)
- [core/workspace/config_test.go](core/workspace/config_test.go)
- [core/workspace/detect.go](core/workspace/detect.go)
- [core/workspace/detect_test.go](core/workspace/detect_test.go)
- [core/workspace/lock.go](core/workspace/lock.go)
- [core/workspace/lock_test.go](core/workspace/lock_test.go)
- [core/workspace_module.go](core/workspace_module.go)
- [docs/static/reference/dagger-workspace.schema.json](docs/static/reference/dagger-workspace.schema.json)
- [hack/designs/lockfile.md](hack/designs/lockfile.md)
- [internal/cmd/dagger/sdk_init_dynamic.go](internal/cmd/dagger/sdk_init_dynamic.go)
- [internal/cmd/dagger/settings.go](internal/cmd/dagger/settings.go)
- [internal/cmd/dagger/settings_test.go](internal/cmd/dagger/settings_test.go)
- [util/lockfile/lockfile.go](util/lockfile/lockfile.go)
- [util/lockfile/lockfile_test.go](util/lockfile/lockfile_test.go)

</details>



### Purpose and Scope
This page documents the architecture, data structures, and runtime semantics of Dagger workspaces managed via `dagger.toml` and `dagger.lock`. It details workspace detection, configuration schema parsing (`workspace.Config`), module entry declarations (`workspace.ModuleEntry`), constructor settings coercion, user configuration overlays, environment-specific overrides, and content-addressed lockfiles.

---

## 1. Workspace Detection and Layout

Dagger detects workspaces by traversing upward from the current working directory (`cwd`) to locate a `dagger.toml` configuration file or a recognized project root [core/schema/workspace_config.go:36-74](). When a native configuration is absent, the engine falls back to legacy compatibility checks or initializes a new workspace config during installation commands [core/integration/workspace_modules_test.go:104-125]().

The core workspace runtime state is managed by the `Workspace` object, which tracks the active configuration file path (`ConfigFile`), the associated lockfile (`LockFile`), and host filesystem mount points [core/schema/workspace_config.go:69-74]().

```mermaid
graph TD
    A["HostDirectory"] --> B["workspace.Detect"]
    B --> C{"dagger.toml Exists?"}
    C -- "Yes" --> D["core.Workspace (Native)"]
    C -- "No" --> E{"dagger.json Exists?"}
    E -- "Yes" --> F["core.Workspace (Compat)"]
    E -- "No" --> G["Uninitialized Workspace / CLI Init"]
```
*Diagram 1: Workspace Detection and Initialization Flow linking host discovery to `workspace` detection functions [core/workspace/detect.go:1-50]().*

Sources:
- `core/schema/workspace_config.go:36-74`
- `core/integration/workspace_modules_test.go:104-125`

---

## 2. `dagger.toml` Schema and Parsing

The workspace configuration schema is parsed from `dagger.toml` into the `Config` struct [core/workspace/config.go:80-97](). The configuration supports global workspace settings, module registrations, SDK bindings, port mappings, and environment overrides [core/workspace/config.go:80-97]().

```go
type Config struct {
	Include            []IncludeEntry         `json:"include,omitempty" toml:"include,omitempty"`
	Modules            map[string]ModuleEntry `json:"modules,omitempty" toml:"modules"`
	SDKs               map[string]SDKEntry    `json:"sdks,omitempty" toml:"sdks"`
	Ignore             []string               `json:"ignore,omitempty" toml:"ignore"`
	DefaultsFromDotEnv bool                   `json:"defaults_from_dotenv,omitempty" toml:"defaults_from_dotenv,omitempty"`
	CheckGenerated     *bool                  `json:"check-generated,omitempty" toml:"check-generated,omitempty"`
	Env                map[string]EnvOverlay  `json:"env,omitempty" toml:"env"`
	Ports              map[string]PortMapping `json:"ports,omitempty" toml:"ports,omitempty"`
}
```
*(Defined in `core/workspace/config.go:80-97`)*

Parsing is performed using `workspace.ParseConfig` or `workspace.ParseConfigAt`, which decode the TOML payload, validate field constraints, and handle legacy syntax translations [core/workspace/config_test.go:113-157]().

Sources:
- `core/workspace/config.go:80-97`
- `core/workspace/config_test.go:113-157`

---

## 3. Module Entries and Fields

Each registered module in `dagger.toml` is represented by a `ModuleEntry` struct [core/workspace/config.go:121-140](). Module entries define how modules are loaded, pinned, and invoked within the workspace DAG.

```go
type ModuleEntry struct {
	Source   string         `json:"source,omitempty" toml:"source"`
	Pin      string         `json:"pin,omitempty" toml:"pin,omitempty"`
	Settings map[string]any `json:"settings,omitempty" toml:"settings,omitempty"`
	Main     bool           `json:"main,omitempty" toml:"main,omitempty"`
	Entrypoint        *bool      `json:"-" toml:"entrypoint,omitempty"`
	LegacyDefaultPath bool       `json:"legacy-default-path,omitempty" toml:"legacy-default-path,omitempty"`
	Up                ModuleSkip `json:"up,omitempty" toml:"up,omitempty"`
	Generate          ModuleSkip `json:"generate,omitempty" toml:"generate,omitempty"`
	Check             ModuleSkip `json:"check,omitempty" toml:"check,omitempty"`
}
```
*(Defined in `core/workspace/config.go:121-140`)*

### Key Fields:
- **`source`**: The local directory path relative to `dagger.toml` or a remote Git/OCI reference [core/workspace/config.go:127]().
- **`pin`**: A content hash or git commit SHA locking the module reference [core/workspace/config.go:128]().
- **`settings`**: A map of keyword arguments passed to the module's constructor [core/workspace/config.go:129]().
- **`main`**: A boolean flag designating the primary workspace entrypoint module [core/workspace/config.go:130]().
- **`entrypoint`**: A deprecated alias for `main` preserved for backward compatibility and automatically normalized upon config edits [core/workspace/config_test.go:159-192]().
- **`up` / `generate` / `check`**: Per-action skip flags (`ModuleSkip`) containing glob patterns to exclude specific leaf functions from `dagger up`, `dagger generate`, and `dagger check` workflows [core/workspace/config.go:137-140]().

Sources:
- `core/workspace/config.go:121-140`
- `core/workspace/config_test.go:159-192`

---

## 4. Settings Hints and Type Coercion

Module constructor settings declared under `[modules.<name>.settings]` are validated and coerced against the module's GraphQL schema parameters [core/schema/workspace_builders.go:158-196](). 

When settings values are written or evaluated, the schema engine inspects setting hints to parse specialized inputs:
- Environment variable references (`env://NAME`) [core/integration/workspace_config_test.go:189]().
- Service bindings (`tcp://service:port`) [core/integration/workspace_config_test.go:190]().
- Filesystem path references [core/integration/workspace_config_test.go:188]().

Sources:
- `core/schema/workspace_builders.go:158-196`
- `core/integration/workspace_config_test.go:173-196`

---

## 5. User Configuration and Environments

The effective workspace configuration merges base settings with user-level overrides and environment-specific overlays [core/schema/workspace_builders.go:86-100]().

```mermaid
graph TD
    A["dagger.toml (Base Config)"] --> C["workspace.ApplyUserOverlay"]
    B["User Config Overlay"] --> C
    C --> D["Effective Base Config"]
    D --> E["workspace.ApplyEnvOverlay"]
    F["Selected Environment ([env.<name>])"] --> E
    E --> G["Final Effective Config"]
```
*Diagram 2: Configuration Overlay Resolution pipeline linking `workspace.ApplyUserOverlay` and `workspace.ApplyEnvOverlay` [core/schema/workspace_builders.go:86-100]().*

The function `effectiveWorkspaceConfig` resolves these layers sequentially before instantiating modules or executing queries [core/schema/workspace_builders.go:86-100]().

Sources:
- `core/schema/workspace_builders.go:86-100`

---

## 6. Lockfiles (`dagger.lock`)

Workspaces record resolved runtime dependencies and Git references in `dagger.lock`, managed by the `workspace.NewLock` subsystem [core/integration/lockfile_test.go:127]().

### Lockfile Semantics:
- **Git Commit Pinning**: Remote git dependencies and module imports are pinned to explicit commit SHAs in the lockfile [core/integration/lockfile_test.go:134-140]().
- **`noLock` Bypasses**: Queries and references can specify `noLock: true` to bypass reading from or writing to `dagger.lock` [core/integration/lockfile_test.go:83-110]().
- **Validation**: The engine validates lock digests during query evaluation, returning errors on invalid or malformed lock entries [core/integration/lockfile_test.go:70-81]().

Sources:
- `core/หวาน/lockfile_test.go:1-214` (Note: `core/integration/lockfile_test.go:1-214`)
- `core/integration/lockfile_test.go:127-150`

---

