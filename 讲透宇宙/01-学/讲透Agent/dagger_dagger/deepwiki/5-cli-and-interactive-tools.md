<!-- source: DeepWiki mcp.deepwiki.com · repo dagger/dagger · page 5 CLI and Interactive Tools · fetched 2026-11-13 -->

# CLI and Interactive Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changes/unreleased/Added-20260910-112110.yaml](.changes/unreleased/Added-20260910-112110.yaml)
- [.changes/unreleased/Changed-20260903-100100.yaml](.changes/unreleased/Changed-20260903-100100.yaml)
- [.changes/unreleased/Deprecated-20260903-100200.yaml](.changes/unreleased/Deprecated-20260903-100200.yaml)
- [.changes/unreleased/Fixed-20261020-094251.yaml](.changes/unreleased/Fixed-20261020-094251.yaml)
- [core/integration/testdata/modules/.envrc](core/integration/testdata/modules/.envrc)
- [core/integration/workspace_exec_test.go](core/integration/workspace_exec_test.go)
- [docs/current_docs/reference/cli/index.mdx](docs/current_docs/reference/cli/index.mdx)
- [future/cli-global-flag-scoping.md](future/cli-global-flag-scoping.md)
- [internal/cmd/dagger/capabilities.go](internal/cmd/dagger/capabilities.go)
- [internal/cmd/dagger/capabilities_test.go](internal/cmd/dagger/capabilities_test.go)
- [internal/cmd/dagger/engine_help.go](internal/cmd/dagger/engine_help.go)
- [internal/cmd/dagger/engine_help_test.go](internal/cmd/dagger/engine_help_test.go)
- [internal/cmd/dagger/lock.go](internal/cmd/dagger/lock.go)
- [internal/cmd/dagger/main.go](internal/cmd/dagger/main.go)
- [internal/cmd/dagger/main_test.go](internal/cmd/dagger/main_test.go)
- [internal/cmd/dagger/module.go](internal/cmd/dagger/module.go)
- [internal/cmd/dagger/module_sdk.go](internal/cmd/dagger/module_sdk.go)
- [internal/cmd/dagger/module_sdk_dynamic.go](internal/cmd/dagger/module_sdk_dynamic.go)
- [internal/cmd/dagger/module_sdk_test.go](internal/cmd/dagger/module_sdk_test.go)
- [internal/cmd/dagger/workspace.go](internal/cmd/dagger/workspace.go)
- [internal/cmd/dagger/workspace_exec.go](internal/cmd/dagger/workspace_exec.go)
- [internal/cmd/dagger/workspace_exec_test.go](internal/cmd/dagger/workspace_exec_test.go)
- [internal/cmd/dagger/workspace_export.go](internal/cmd/dagger/workspace_export.go)
- [internal/cmd/dagger/workspace_test.go](internal/cmd/dagger/workspace_test.go)

</details>



## Purpose and scope

This page introduces the Dagger CLI as the user-facing interface for workspace operations, module and API commands, interactive workflows, and progress output. It summarizes how these areas fit together and links to child pages for implementation details. [docs/current_docs/reference/cli/index.mdx:7-41]()

Sources: [docs/current_docs/reference/cli/index.mdx:7-41]()

## CLI Architecture Overview

The CLI uses Cobra commands organized into groups for setup, daily work, workspace management, toolbox commands, and utilities. Its command surface includes workspace-oriented operations such as `check`, `generate`, `start`, and `workspace`; module and SDK management; direct API access; and utilities such as `shell`, `trace`, and `version`. [internal/cmd/dagger/main.go:158-225]() [docs/current_docs/reference/cli/index.mdx:22-41]()

Workspace context connects many commands to the project configured by `dagger.toml`. By default, workspace-aware commands use the workspace reachable from the current directory; `-W`/`--workspace` selects another workspace, including a local path or Git ref. Global flags are capability-scoped, so a flag is available only where its behavior applies. [internal/cmd/dagger/workspace.go:33-44]() [internal/cmd/dagger/capabilities.go:16-29]() [internal/cmd/dagger/capabilities.go:102-119]()

For command groups and flag behavior, see [CLI Commands](#5.1).

Sources: [internal/cmd/dagger/main.go:158-225](), [internal/cmd/dagger/workspace.go:33-44](), [internal/cmd/dagger/capabilities.go:16-29](), [internal/cmd/dagger/capabilities.go:102-119]()

### CLI Entry Point and Command Registration

The root command registers the main command families. This diagram maps user-facing command names to the command entities registered in `internal/cmd/dagger/main.go`. [internal/cmd/dagger/main.go:197-225]() [internal/cmd/dagger/module.go:33-44]() [internal/cmd/dagger/workspace.go:33-49]()

**Title: CLI Command Registration**

```mermaid
graph TD
    rootCmd["rootCmd"] --> daily["Daily commands"]
    rootCmd --> workspaceGroup["Workspace commands"]
    rootCmd --> toolbox["Toolbox commands"]
    rootCmd --> utility["Utility commands"]
    daily --> checksCmd["checksCmd"]
    daily --> generateCmd["generateCmd"]
    daily --> startCmd["startCmd"]
    daily --> shellCmd["shellCmd"]
    workspaceGroup --> moduleCmd["moduleCmd"]
    workspaceGroup --> lockCmd["lockCmd"]
    workspaceGroup --> sdkCmd["sdkCmd"]
    toolbox --> apiCmd["apiCmd"]
    toolbox --> workspaceCmd["workspaceCmd"]
    toolbox --> cloudCmd["cloudCmd"]
    utility --> versionRoot["versionRoot"]
    utility --> traceCmd["traceCmd"]
```

Sources: [internal/cmd/dagger/main.go:158-225](), [internal/cmd/dagger/module.go:33-44](), [internal/cmd/dagger/workspace.go:33-49]()

### Workspace Context and Command Selection

The workspace command describes the workspace as a project with `dagger.toml`, installed modules, environment overlays, and settings. The `workspace` command also has the `ws` alias. This diagram connects workspace concepts and flags to the code entities that expose them. [internal/cmd/dagger/workspace.go:33-49]() [internal/cmd/dagger/capabilities.go:16-29]() [internal/cmd/dagger/capabilities.go:102-119]()

**Title: Workspace Selection and Inspection**

```mermaid
graph LR
    user["Current directory"] --> currentWorkspace["CurrentWorkspace()"]
    flag["-W / --workspace"] --> workspaceRef["workspaceRef"]
    workspaceRef --> selectedWorkspace["Selected workspace"]
    currentWorkspace --> selectedWorkspace
    selectedWorkspace --> config["dagger.toml"]
    selectedWorkspace --> workspaceCmd["workspaceCmd"]
    workspaceCmd --> alias["ws"]
    workspaceCmd --> rootCmd["workspaceRootCmd"]
    workspaceCmd --> cwdCmd["workspaceCwdCmd"]
    workspaceCmd --> lsCmd["workspaceLsCmd"]
    workspaceCmd --> catCmd["workspaceCatCmd"]
```

Sources: [internal/cmd/dagger/workspace.go:33-49](), [internal/cmd/dagger/workspace.go:51-94](), [internal/cmd/dagger/workspace.go:96-185](), [internal/cmd/dagger/capabilities.go:16-29]()

## CLI Commands

Commands cover workspace tasks, module and SDK management, direct API interaction, and utilities. The API command group provides advanced access to the GraphQL API served by the engine; the CLI reference also lists commands such as `check`, `generate`, `install`, `shell`, and `version`. [docs/current_docs/reference/cli/index.mdx:22-41]() [docs/current_docs/reference/cli/index.mdx:83-109]()

The global `-W`/`--workspace` flag selects a workspace location. Global flags are scoped to command capabilities, including engine access, workspace selection, pipeline rendering, and output production; this affects which commands accept or display particular flags. [docs/current_docs/reference/cli/index.mdx:63-77]() [internal/cmd/dagger/capabilities.go:16-29]() [internal/cmd/dagger/capabilities.go:102-119]()

For command lists, groups, aliases, and flags, see [CLI Commands](#5.1).

Sources: [docs/current_docs/reference/cli/index.mdx:22-41](), [docs/current_docs/reference/cli/index.mdx:63-77](), [docs/current_docs/reference/cli/index.mdx:83-109](), [internal/cmd/dagger/capabilities.go:16-29](), [internal/cmd/dagger/capabilities.go:102-119]()

## Dynamic Function Commands

Alongside fixed Cobra commands, the CLI exposes API commands for calling functions and listing available functions in a module. The API reference describes these commands as direct access to the engine’s GraphQL API, whose schema combines core types with extensions loaded from modules. [docs/current_docs/reference/cli/index.mdx:83-109]()

For how module introspection becomes callable CLI commands, see [Dynamic Function Commands](#5.2).

Sources: [docs/current_docs/reference/cli/index.mdx:83-109]()

## Interactive Shell

The CLI includes `dagger shell`, described as opening a terminal for a container or directory in a project. The root CLI also supports script execution through `-c`/`--command` or file arguments. [docs/current_docs/reference/cli/index.mdx:11-20]() [docs/current_docs/reference/cli/index.mdx:22-41]()

For shell state, command resolution, pipelines, and agent sessions, see [Interactive Shell](#5.3).

Sources: [docs/current_docs/reference/cli/index.mdx:11-20](), [docs/current_docs/reference/cli/index.mdx:22-41]()

## Progress Display and Telemetry

The CLI exposes progress options including `auto`, `plain`, `tty`, `dots`, `logs`, and `report`, alongside controls for quiet, silent, debug, and keeping the UI open after completion. The selected frontend is represented by the package-level `Frontend` value of type `idtui.Frontend`; terminal detection is also recorded by the CLI. [docs/current_docs/reference/cli/index.mdx:63-77]() [internal/cmd/dagger/main.go:89-96]()

For frontend implementations, telemetry UI, reports, and trace rendering, see [Progress Display and Telemetry UI](#5.4).

Sources: [docs/current_docs/reference/cli/index.mdx:63-77](), [internal/cmd/dagger/main.go:89-96]()

---

