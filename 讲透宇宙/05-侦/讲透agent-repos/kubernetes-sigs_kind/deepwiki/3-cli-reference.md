<!-- source: DeepWiki mcp.deepwiki.com · repo kubernetes-sigs/kind · page 3 CLI Reference · fetched 2026-11-19 -->

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/kind/app/main.go](cmd/kind/app/main.go)
- [cmd/kind/app/main_test.go](cmd/kind/app/main_test.go)
- [main.go](main.go)
- [pkg/cmd/doc.go](pkg/cmd/doc.go)
- [pkg/cmd/iostreams.go](pkg/cmd/iostreams.go)
- [pkg/cmd/kind/build/build.go](pkg/cmd/kind/build/build.go)
- [pkg/cmd/kind/completion/completion.go](pkg/cmd/kind/completion/completion.go)
- [pkg/cmd/kind/completion/powershell/powershell.go](pkg/cmd/kind/completion/powershell/powershell.go)
- [pkg/cmd/kind/create/create.go](pkg/cmd/kind/create/create.go)
- [pkg/cmd/kind/delete/delete.go](pkg/cmd/kind/delete/delete.go)
- [pkg/cmd/kind/export/export.go](pkg/cmd/kind/export/export.go)
- [pkg/cmd/kind/get/get.go](pkg/cmd/kind/get/get.go)
- [pkg/cmd/kind/load/load.go](pkg/cmd/kind/load/load.go)
- [pkg/cmd/kind/root.go](pkg/cmd/kind/root.go)
- [pkg/cmd/logger.go](pkg/cmd/logger.go)

</details>



This document provides a high-level overview of the KIND (Kubernetes IN Docker) command-line interface. It details the command structure, global flags, and the primary subcommands used to manage local Kubernetes clusters. For deep technical details on specific operations, refer to the child pages: [Creating Clusters](#3.1), [Loading Images](#3.2), and [Building Node Images](#3.3).

## Command Structure

KIND is built using the `cobra` library [pkg/cmd/kind/root.go:23](). The CLI follows a hierarchical structure where the root `kind` command delegates to specialized subcommands. The application entry point is a stub in the root directory [main.go:24-26]() that invokes the `Main` function in the `app` package [cmd/kind/app/main.go:35-39]().

### CLI Entry Point to Code Mapping
The following diagram maps the CLI commands to their corresponding implementation packages and initialization functions.

```mermaid
flowchart TD
    subgraph "CLI Command Space"
        K["kind"]
        KC["create cluster"]
        KD["delete cluster(s)"]
        KL["load docker-image/image-archive"]
        KB["build node-image"]
        KG["get clusters/nodes/kubeconfig"]
        KE["export logs/kubeconfig"]
        KCOMP["completion bash/zsh/fish/powershell"]
    end

    subgraph "Code Entity Space"
        root["NewCommand() in pkg/cmd/kind/root.go"]
        create["NewCommand() in pkg/cmd/kind/create/create.go"]
        delete["NewCommand() in pkg/cmd/kind/delete/delete.go"]
        load["NewCommand() in pkg/cmd/kind/load/load.go"]
        build["NewCommand() in pkg/cmd/kind/build/build.go"]
        get["NewCommand() in pkg/cmd/kind/get/get.go"]
        export["NewCommand() in pkg/cmd/kind/export/export.go"]
        completion["NewCommand() in pkg/cmd/kind/completion/completion.go"]
    end

    K -- "initializes" --> root
    root -- "AddCommand" --> create
    root -- "AddCommand" --> delete
    root -- "AddCommand" --> load
    root -- "AddCommand" --> build
    root -- "AddCommand" --> get
    root -- "AddCommand" --> export
    root -- "AddCommand" --> completion

    KC -.-> create
    KD -.-> delete
    KL -.-> load
    KB -.-> build
    KG -.-> get
    KE -.-> export
    KCOMP -.-> completion
```
Sources: [pkg/cmd/kind/root.go:73-80](), [cmd/kind/app/main.go:52](), [pkg/cmd/kind/completion/completion.go:34-51]()

## Global Flags

The root command defines persistent flags that affect the behavior of all subcommands, primarily focusing on logging and output control via the `flagpole` struct [pkg/cmd/kind/root.go:37-40]().

| Flag | Short | Type | Description |
|------|-------|------|-------------|
| `--verbosity` | `-v` | `int32` | Info log verbosity; higher values produce more output [pkg/cmd/kind/root.go:58-64](). |
| `--quiet` | `-q` | `bool` | Silences all stderr output [pkg/cmd/kind/root.go:65-71](). |

The `Run` function in the entry point package checks for the `--quiet` flag early using `checkQuiet` [cmd/kind/app/main.go:62-79]() to initialize a `log.NoopLogger{}` and discard `ErrOut` [cmd/kind/app/main.go:43-50]().

Sources: [pkg/cmd/kind/root.go:37-71](), [cmd/kind/app/main.go:43-50](), [cmd/kind/app/main.go:62-79]()

## Main Command Groups

### Cluster Lifecycle
*   **`create cluster`**: Provisions a new Kubernetes cluster. It supports flags for configuration files, node images, and waiting for control-plane readiness. For details, see [Creating Clusters](#3.1).
*   **`delete cluster`**: Deletes a specific cluster by name [pkg/cmd/kind/delete/delete.go:46]().
*   **`delete clusters`**: Deletes multiple clusters [pkg/cmd/kind/delete/delete.go:47]().

### Image Management
*   **`load docker-image`**: Sideloads an image from the host's Docker daemon into cluster nodes.
*   **`load image-archive`**: Sideloads an image from a `.tar` archive.
For details, see [Loading Images](#3.2).

### Image Building
*   **`build node-image`**: Compiles a custom KIND node image from Kubernetes source, a release tarball, or an existing image [pkg/cmd/kind/build/build.go:46](). For details, see [Building Node Images](#3.3).

### State Inspection (`get`)
The `get` command group [pkg/cmd/kind/get/get.go:32-52]() is used to list resources managed by KIND.

| Subcommand | Description | Implementation Package |
|------------|-------------|------------------------|
| `clusters` | Lists existing KIND clusters by name. | `pkg/cmd/kind/get/clusters` |
| `nodes` | Lists nodes for a specific cluster. | `pkg/cmd/kind/get/nodes` |
| `kubeconfig` | Prints the kubeconfig for a given cluster. | `pkg/cmd/kind/get/kubeconfig` |

Sources: [pkg/cmd/kind/get/get.go:48-51](), [pkg/cmd/kind/delete/delete.go:32-49]()

### Data Export (`export`)
*   **`export logs`**: Collects logs from all nodes in a cluster [pkg/cmd/kind/export/export.go:47]().
*   **`export kubeconfig`**: Writes the cluster kubeconfig to a file [pkg/cmd/kind/export/export.go:48]().

## Provider Interaction

KIND interacts with the underlying container runtime through a provider abstraction. The CLI commands initialize a logger—potentially with a spinner if in a smart terminal [pkg/cmd/logger.go:31-37]()—and execute logic through this provider.

### CLI Execution and Logging Flow
This diagram shows how the `app.Run` function prepares the environment before executing the Cobra command.

```mermaid
flowchart TD
    subgraph "Initialization"
        MAIN["app.Main()"]
        RUN["app.Run()"]
        CQ["checkQuiet()"]
        NL["cmd.NewLogger()"]
        IS["env.IsSmartTerminal()"]
        SP["cli.NewSpinner()"]
    end

    subgraph "Execution"
        NC["kind.NewCommand()"]
        EXEC["cobra.Command.Execute()"]
        LE["logError()"]
    end

    MAIN --> RUN
    RUN --> CQ
    RUN --> NL
    NL --> IS
    IS -- "true" --> SP
    RUN --> NC
    RUN --> EXEC
    EXEC -- "error" --> LE
```
Sources: [cmd/kind/app/main.go:35-59](), [pkg/cmd/logger.go:31-37](), [cmd/kind/app/main.go:82-108]()

## Shell Completion

KIND provides built-in support for generating shell completion scripts. This functionality is implemented in the `completion` package [pkg/cmd/kind/completion/completion.go:18]().

*   **`kind completion bash`** [pkg/cmd/kind/completion/completion.go:48]()
*   **`kind completion zsh`** [pkg/cmd/kind/completion/completion.go:47]()
*   **`kind completion fish`** [pkg/cmd/kind/completion/completion.go:49]()
*   **`kind completion powershell`**: Uses the `GenPowerShellCompletion` method from the parent command [pkg/cmd/kind/completion/powershell/powershell.go:34]().

The `completion` command provides detailed installation instructions for each shell in its long description [pkg/cmd/kind/completion/completion.go:54-78]().

Sources: [pkg/cmd/kind/completion/completion.go:34-78](), [pkg/cmd/kind/completion/powershell/powershell.go:28-37]()

---

