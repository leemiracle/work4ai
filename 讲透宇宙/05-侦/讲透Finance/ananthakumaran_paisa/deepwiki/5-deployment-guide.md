<!-- source: DeepWiki mcp.deepwiki.com · repo ananthakumaran/paisa · page 5 Deployment Guide · fetched 2026-11-12 -->

# Deployment Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/linux-cli.yml](.github/workflows/linux-cli.yml)
- [.github/workflows/mac.yml](.github/workflows/mac.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [Dockerfile](Dockerfile)
- [Dockerfile.all](Dockerfile.all)
- [Dockerfile.beancount](Dockerfile.beancount)
- [Dockerfile.demo](Dockerfile.demo)
- [Dockerfile.hledger](Dockerfile.hledger)
- [fly.toml](fly.toml)

</details>



This guide provides high-level instructions for deploying and running Paisa, a personal finance management application built on ledger-style plain text accounting. Paisa can be deployed as a containerized service, a native desktop application, or a standalone CLI tool.

## Deployment Options Overview

Paisa supports multiple deployment targets to accommodate different user workflows, ranging from local desktop usage to remote server hosting.

### System Mapping: Deployment to Code Entities

The following diagram maps deployment concepts to the specific code entities and build configurations used in the Paisa repository.

```mermaid
graph TD
    subgraph "Build & Deployment Space"
        Dockerfile["Dockerfile"]
        Wails["desktop/main.go (Wails)"]
        CLI["paisa (Binary)"]
    end

    subgraph "Code Entity Space"
        Serve["cmd.serve"]
        Init["cmd.init"]
        Update["cmd.update"]
        DesktopApp["desktop.App"]
    end

    subgraph "Natural Language Space"
        Docker["Docker Deployment"]
        Desktop["Desktop Application"]
        Terminal["CLI Usage"]
    end

    Docker --> Dockerfile
    Dockerfile -- "executes" --> Serve
    
    Desktop --> Wails
    Wails -- "wraps" --> DesktopApp
    
    Terminal --> CLI
    CLI -- "provides" --> Init
    CLI -- "provides" --> Update
    CLI -- "provides" --> Serve

```

Sources: [Dockerfile:22-22](), [desktop/main.go:1-79](), [.github/workflows/linux-cli.yml:32-33]()

## Docker Deployment

Docker is the recommended method for deploying Paisa as a persistent web service. The project provides several Dockerfile variants to support different plain text accounting backends.

*   **Standard Image**: Includes the core Paisa application and `ledger`. [Dockerfile:1-23]()
*   **Tool-Specific Images**: Specialized images are available for `hledger` and `beancount` users. [Dockerfile.hledger:1-8](), [Dockerfile.beancount:1-8]()
*   **All-in-One**: A comprehensive image containing all supported accounting tools. [Dockerfile.all:1-8]()

For detailed setup instructions, including volume mounting and environment variables, see **[Docker Deployment](#5.1)**.

## Desktop Application

For users who prefer a traditional application experience, Paisa is packaged as a native desktop app for Windows, macOS, and Linux. This version leverages the **Wails** framework to embed the Go backend and Svelte frontend into a single executable.

### Platform Support and Build Artifacts

| Platform | Build Tool / Format | CI Workflow |
| :--- | :--- | :--- |
| **Windows** | NSIS Installer (`.exe`) | [.github/workflows/windows.yml:1-46]() |
| **macOS** | DMG Disk Image (`.dmg`) | [.github/workflows/mac.yml:1-44]() |
| **Linux** | AppImage / Binary | [.github/workflows/linux-cli.yml:1-42]() |

The desktop application automates the lifecycle of the Paisa server, making it ideal for local-only financial tracking. For details, see **[Desktop Application](#5.2)**.

## CLI and Manual Deployment

Paisa can be run directly from the command line. This is useful for automation or custom server setups where Docker is not available.

### Core CLI Workflow
The `paisa` binary provides several subcommands to manage the application lifecycle:

1.  `paisa init`: Generates a default `paisa.yaml` configuration. [Dockerfile.demo:21-21]()
2.  `paisa update`: Synchronizes the internal database with the ledger files. [Dockerfile.demo:21-21]()
3.  `paisa serve`: Starts the web server on the configured port (default 7500). [Dockerfile:21-22]()

### Configuration
The application behavior is controlled via `paisa.yaml`. For example, the demo environment enables `readonly` mode to prevent modifications. [Dockerfile.demo:21-21]()

## Deployment Pipeline Architecture

The following diagram illustrates how the source code is transformed into various deployment artifacts via GitHub Actions.

```mermaid
flowchart LR
    subgraph "Source"
        GO["Go Backend"]
        WEB["Svelte Frontend"]
    end

    subgraph "CI/CD Pipelines"
        D_WF[".github/workflows/docker.yml"]
        W_WF[".github/workflows/windows.yml"]
        M_WF[".github/workflows/mac.yml"]
        L_WF[".github/workflows/linux-cli.yml"]
    end

    subgraph "Artifacts"
        D_IMG["Docker Images"]
        W_EXE["Windows Installer"]
        M_DMG["macOS DMG"]
        L_BIN["Linux Binary"]
    end

    GO & WEB --> D_WF & W_WF & M_WF & L_WF
    D_WF --> D_IMG
    W_WF --> W_EXE
    M_WF --> M_DMG
    L_WF --> L_BIN
```

Sources: [.github/workflows/docker.yml:1-80](), [.github/workflows/windows.yml:1-46](), [.github/workflows/mac.yml:1-44](), [.github/workflows/linux-cli.yml:1-42]()

---

