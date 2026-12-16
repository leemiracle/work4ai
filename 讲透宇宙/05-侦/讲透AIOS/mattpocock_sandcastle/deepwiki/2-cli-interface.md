<!-- source: DeepWiki mcp.deepwiki.com · repo mattpocock/sandcastle · page 2 CLI Interface · fetched 2026-11-16 -->

# CLI Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/build-image-missing-dockerfile.md](.changeset/build-image-missing-dockerfile.md)
- [src/InitService.test.ts](src/InitService.test.ts)
- [src/InitService.ts](src/InitService.ts)
- [src/cli.ts](src/cli.ts)
- [tests/cli.test.ts](tests/cli.test.ts)

</details>



The `sandcastle` command-line tool provides a suite of commands for scaffolding projects, managing containerized environments (`docker` and `podman`), and executing sandbox or local sessions. It is built using the `@effect/cli` library [src/cli.ts:1-217]() and leverages the `Display` Effect service [src/Display.ts:1-50]() for an interactive, spinner-driven terminal experience.

The CLI serves as the primary entry point for users to initialize the `.sandcastle/` configuration directory, build container images, and execute diagnostic or interactive tasks.

### Command Composition and Execution

The CLI entry point is wired in `src/main.ts`, combining the `NodeContext`, `ClackDisplay` layer, and error-handling middleware via `withFriendlyErrors`. A terminal cleanup hook ensures state restoration on exit.

Diagram: CLI Command Composition Architecture
```mermaid
---
title: "CLI Command Composition Architecture"
---
graph TD
    subgraph "Natural Language Space"
        CmdInit["sandcastle init"]
        CmdDocker["sandcastle docker build-image"]
        CmdPodman["sandcastle podman build-image"]
    end

    subgraph "Code Entity Space"
        CLI["cli [src/cli.ts:1-217]"]
        InitCmd["scaffold [src/InitService.ts:1-60]"]
        DockerBuild["buildImage [src/DockerLifecycle.ts:1-100]"]
        PodmanBuild["buildImage [src/PodmanLifecycle.ts:1-100]"]
    end

    CmdInit --> CLI
    CmdDocker --> CLI
    CmdPodman --> CLI
    CLI --> InitCmd
    CLI --> DockerBuild
    CLI --> PodmanBuild
```
Sources: [src/cli.ts:1-217](), [src/InitService.ts:1-60](), [src/DockerLifecycle.ts:1-100](), [src/PodmanLifecycle.ts:1-68]()

---

### Core Subcommands

The CLI is organized into functional groups that manage the lifecycle of the Sandcastle environment.

#### Project Initialization and Container Management (`init`, `docker`, `podman`)
The `init` command scaffolds the `.sandcastle/` directory interactively or via non-interactive flags [src/cli.ts:120-168](). The `docker` and `podman` namespaces provide commands to build and remove local container images [src/cli.ts:165-217](), including UID/GID host alignment build-args [src/cli.ts:62-73]().

For details, options, flags, and scaffolding internals, see [CLI Commands: init, docker, podman](#2.1).
Sources: [src/cli.ts:62-73](), [src/cli.ts:120-217](), [src/InitService.ts:1-60]()

#### Debugging and Exploration (`interactive`)
The `interactive` command drops developers into a live sandbox or host session (`--no-sandbox`) with a TTY-enabled agent process, handling prompt argument collection via `@clack/prompts` [src/cli.ts:4-4]() and syncing back changes.

For details, see [CLI Command: interactive](#2.2).
Sources: [src/cli.ts:4-4]()

---

### Error Handling and Terminal Stability

Sandcastle uses a specialized error handling pipeline to ensure that internal typed errors are presented with actionable hints [src/cli.ts:43-44]().

Diagram: Error Flow and Friendly Message Mapping
```mermaid
---
title: "Error Flow and Friendly Message Mapping"
---
graph LR
    subgraph "Code Entity Space"
        CDE["ConfigDirError [src/errors.ts:1-50]"]
        InitErr["InitError [src/errors.ts:1-50]"]
        WFE["withFriendlyErrors [src/ErrorHandler.ts:1-100]"]
        CD["ClackDisplay [src/Display.ts:1-50]"]
    end

    subgraph "Natural Language Space"
        Reason["'No .sandcastle/ found'"]
        Hint["'Run sandcastle init first'"]
    end

    CDE -- "contains" --> Reason
    WFE -- "catches" --> CDE
    WFE -- "returns string" --> CD
    CD -- "renders" --> Terminal["Red Error Status Line"]
```
Sources: [src/cli.ts:43-44](), [src/errors.ts:1-50](), [src/ErrorHandler.ts:1-100](), [src/Display.ts:1-50]()

#### Terminal Cleanup
Because the CLI uses raw mode for interactive prompts, abrupt exits trigger cleanup handlers to restore normal terminal mode and show the cursor.

For details on error taxonomies and terminal recovery, see [Error Handling and Terminal Cleanup](#2.3).
Sources: [src/cli.ts:43-44](), [src/errors.ts:1-50]()

---

