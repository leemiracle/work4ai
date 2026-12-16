<!-- source: DeepWiki mcp.deepwiki.com · repo wux1an/wxapkg · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app.go](app.go)
- [assets/screenshot.png](assets/screenshot.png)
- [main.go](main.go)

</details>



The `wxapkg` codebase implements a cross-platform desktop GUI application built with [Wails](https://wails.io) (Go backend and Vite/Vue frontend) designed for scanning, decrypting, and unpacking WeChat Mini Program (`.wxapkg`) package files [README.md:1-5](), [main.go:1-36](). It allows users to discover local mini-program packages, decrypt them using `wxid`-based keys, extract the original source code structure, and optionally beautify code artifacts [README.md:9-16]().

For details on downloading or installing prebuilt binaries, see [Installation](#1.1). For setting up the local development environment, see [Development Setup](#1.2).

Sources: [README.md:1-5](), [main.go:1-36]()

## Core Purpose and Features

The application provides a unified desktop interface to inspect and recover WeChat Mini Program source code. Key capabilities include:

- **Automatic & Manual Scanning**: Automatically discover WeChat installation directories across operating systems or allow manual specification of files and directories [README.md:9-13](), [app.go:72-79]().
- **Decryption & Unpacking**: Decrypt `.wxapkg` packages and unpack them into readable source directories reflecting the original project structure [README.md:9-13](), [app.go:127-134]().
- **Code Beautification**: Automatically format extracted JSON, HTML, and JavaScript files to improve readability [README.md:9-13]().
- **Desktop Integration**: Native dialogs for folder and file selection, clipboard operations, system file explorer integration, and asynchronous progress events [app.go:47-70](), [app.go:123-149]().

Sources: [README.md:9-16](), [app.go:47-79](), [app.go:123-149]()

## High-Level System Architecture

The application adopts a two-tier desktop architecture: a Go backend (`AppService`) handling core business logic, file system operations, and WeChat unpacking algorithms, paired with a Vue-based frontend rendering the user interface through Wails bindings.

```mermaid
graph TD
    subgraph "Frontend Layer (Vue 3 + PrimeVue)"
        A["App.vue [App Shell]"] -->|Calls IPC Bindings| B["wailsjs/go/main/AppService"]
        A -->|Listens to Events| C["runtime.EventsOn unpack:progress-changed"]
    end

    subgraph "Wails Bridge Layer"
        B --> D["main.go [Wails Runtime]"]
    end

    subgraph "Backend Layer (Go)"
        D -->|Binds & Invokes| E["app.go [AppService struct]"]
        E -->|Scans & Unpacks| F["wechat package [Core Engine]"]
        E -->|Emits Events| G["runtime.EventsEmit"]
    end

    G --> C
```

Sources: [main.go:18-36](), [app.go:20-23](), [app.go:127-134]()

## System Operation Workflow

When the user interacts with the desktop interface, requests flow from the Vue frontend through Wails IPC bindings into the `AppService` backend methods defined in `app.go`.

```mermaid
sequenceDiagram
    participant User as "User (Vue Frontend)"
    participant Wails as "Wails Bridge"
    participant App as "app.go [AppService]"
    participant Wechat as "wechat Package"

    User->>Wails: Invoke ScanWxapkgItem(path, scan)
    Wails->>App: ScanWxapkgItem()
    App->>Wechat: wechat.ScanWxapkgItem()
    Wechat-->>App: []WxapkgItem results
    App-->>User: Return items to frontend DataTable

    User->>Wails: Invoke UnpackWxapkgItem(item, options)
    Wails->>App: UnpackWxapkgItem()
    App->>Wechat: wechat.NewUnpacker().UnpackWithStatusCallback()
    loop Progress Callback
        Wechat-->>App: Status update
        App->>Wails: runtime.EventsEmit(ctx, unpack:progress-changed)
        Wails-->>User: Frontend updates progress bar
    end
```

Sources: [app.go:76-79](), [app.go:127-134]()

## Subsystem Navigation

This wiki is organized into the following major documentation sections:

- [Installation](#1.1) — Instructions for obtaining prebuilt binaries, system requirements, and basic desktop usage.
- [Development Setup](#1.2) — Developer environment configuration, Wails CLI usage, and frontend build commands.
- **Application Architecture** — Detailed breakdown of `main.go`, `app.go` (`AppService`), and IPC bindings.
- **wechat Package: Core Unpacking Engine** — Package discovery, decryption algorithms, unpacking lifecycle, and code beautification.
- **Frontend Application** — Vue 3 + PrimeVue dashboard shell, scan dialogs, unpack dialogs, and styling layers.
- **Build and Release** — GitHub Actions CI/CD workflows, platform bundle configs (`Info.plist`, manifests), and dependencies.
- **Glossary** — Codebase-specific terminology and data structure references.

Sources: [README.md:17-39](), [main.go:1-36](), [app.go:20-23]()

---

