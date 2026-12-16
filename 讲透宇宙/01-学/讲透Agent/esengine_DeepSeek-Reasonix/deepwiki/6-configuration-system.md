<!-- source: DeepWiki mcp.deepwiki.com · repo esengine/DeepSeek-Reasonix · page 6 Configuration System · fetched 2026-11-13 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/FILE_PREVIEW.md](docs/FILE_PREVIEW.md)
- [internal/assembly/boot/effect_present_files_test.go](internal/assembly/boot/effect_present_files_test.go)
- [internal/assembly/boot/effect_test.go](internal/assembly/boot/effect_test.go)
- [internal/assembly/boot/present_files_tool.go](internal/assembly/boot/present_files_tool.go)
- [internal/assembly/boot/system_prompt_file_test.go](internal/assembly/boot/system_prompt_file_test.go)
- [internal/assembly/boot/testdata/golden/prefix_shape.json](internal/assembly/boot/testdata/golden/prefix_shape.json)
- [internal/assembly/boot/testdata/golden/provider_request.json](internal/assembly/boot/testdata/golden/provider_request.json)
- [internal/assembly/boot/testdata/golden/tool_schemas.json](internal/assembly/boot/testdata/golden/tool_schemas.json)
- [internal/assembly/boot/tool_contract_surface_test.go](internal/assembly/boot/tool_contract_surface_test.go)
- [internal/contract/config/config.go](internal/contract/config/config.go)
- [internal/contract/config/present_files_test.go](internal/contract/config/present_files_test.go)
- [internal/contract/config/project_scope.go](internal/contract/config/project_scope.go)
- [internal/contract/config/render.go](internal/contract/config/render.go)
- [internal/contract/config/render_tools_switches.go](internal/contract/config/render_tools_switches.go)
- [internal/contract/config/system_prompt_test.go](internal/contract/config/system_prompt_test.go)
- [internal/contract/config/video_native_limit_test.go](internal/contract/config/video_native_limit_test.go)
- [internal/contract/config/video_url_passthrough_test.go](internal/contract/config/video_url_passthrough_test.go)
- [internal/tools/builtin/present_files.go](internal/tools/builtin/present_files.go)

</details>



The purpose of this page is to provide a high-level overview of Reasonix's hierarchical configuration system, covering TOML loading, merge order, provider resolution, credentials, configuration migrations, and the boot assembly pipeline [internal/contract/config/config.go:1-5](). 

As a parent page, this document outlines the macro architecture and links to detailed child pages for specific implementations:
- For configuration loading, TOML rendering, schema mutators, and project scope constraints, see [Config Loading, Schema & Editing](#6.1).
- For the boot sequence, provider resolution, tool wiring, and effect tests, see [Boot Assembly Pipeline](#6.2).
- For diagnostic checks, telemetry policies, and doctor capabilities, see [Diagnostics, Doctor & Telemetry](#6.3).

---

## Hierarchical Loading & Schema

Reasonix employs a strict resolution order for configuration: command-line flags take precedence over project-local `./reasonix.toml` files (falling back to `.reasonix/reasonix.toml`), which override user-global configuration files (`~/.config/reasonix/config.toml` or OS equivalents), falling back finally to built-in defaults [internal/contract/config/config.go:1-5](). Secrets are decoupled from TOML files and are managed via environment variables (`api_key_env`) rather than being stored directly in configuration files [internal/contract/config/config.go:1-5]().

The primary configuration schema is defined by the `Config` struct in `internal/contract/config/config.go`, which manages providers, agents, permissions, sandboxes, UI preferences, and workspace write lease behavior [internal/contract/config/config.go:23-58](). Serialization and scope rendering are handled by `RenderTOMLForScope`, which separates project-specific overrides from user-global preferences [internal/contract/config/render.go:26-37](). Furthermore, project scope enforcement via `heldScope` ensures that cloned repositories cannot widen privileges or loosen security settings [internal/contract/config/project_scope.go:20-70]().

Title: Config Loading & Mutation Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        N_Loader["Hierarchical Loader"]
        N_Mutator["Project Scope Narrower"]
        N_Scope["Scope Renderer"]
    end
    subgraph "Code Entity Space"
        C_Loader["config.Config"]
        C_Mutator["config.heldScope"]
        C_Scope["config.RenderTOMLForScope"]
    end
    N_Loader --> C_Loader
    N_Mutator --> C_Mutator
    N_Scope --> C_Scope
```
Sources: [internal/contract/config/config.go:1-58](), [internal/contract/config/render.go:26-37](), [internal/contract/config/project_scope.go:20-70]()

For deep technical details, refer to [Config Loading, Schema & Editing](#6.1).

---

## Boot Assembly Pipeline

The boot assembly sequence is responsible for taking loaded user configuration and turning it into a fully initialized runtime environment via `Build()` options, provider/model resolution, and session runtime setup [internal/assembly/boot/effect_test.go:63-111](). Shared across all frontends, this pipeline ensures consistent kernel initialization without redundant re-derivation.

The pipeline coordinates workspace lease configuration, respecting user settings such as strict vs. optimistic write lease modes, and wires event handlers for lease contention and release statistics. Effect tests serve as executable specifications to verify final-boundary behavior through the real build stack [internal/assembly/boot/effect_test.go:3-6]。

Title: Boot Pipeline & Session Runtime Assembly
```mermaid
graph TD
    subgraph "Natural Language Space"
        N_Boot["Session Runtime Starter"]
        N_Lease["Workspace Lease Owner"]
        N_Jobs["Job Manager Options"]
    end
    subgraph "Code Entity Space"
        C_Boot["boot.Build"]
        C_Lease["config.Config"]
        C_Jobs["effectRecordingProvider"]
    end
    N_Boot --> C_Boot
    N_Lease --> C_Lease
    N_Jobs --> C_Jobs
```
Sources: [internal/assembly/boot/effect_test.go:63-111]()

For deep technical details, refer to [Boot Assembly Pipeline](#6.2).

---

## Diagnostics, Doctor & Telemetry

Reasonix maintains robust operational oversight through doctor diagnostics, telemetry collection policies, and load warnings management [internal/contract/config/config.go:78-86](). Telemetry settings such as content-free CLI metrics (`cli_metrics`) are strictly user-global and cannot be altered or opted-into via project-local configuration files [internal/contract/config/config.go:149-154]().

For deep technical details, refer to [Diagnostics, Doctor & Telemetry](#6.3).

---

## Related Pages
- [Config Loading, Schema & Editing](#6.1)
- [Boot Assembly Pipeline](#6.2)
- [Diagnostics, Doctor & Telemetry](#6.3)

---

