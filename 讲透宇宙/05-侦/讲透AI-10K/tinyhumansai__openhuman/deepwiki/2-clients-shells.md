<!-- source: DeepWiki mcp.deepwiki.com · repo tinyhumansai/openhuman · page 2 Clients & Shells · fetched 2026-11-19 -->

# Clients & Shells

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/rules/README.md](.claude/rules/README.md)
- [.github/workflows/ci-full.yml](.github/workflows/ci-full.yml)
- [.github/workflows/ci-lite.yml](.github/workflows/ci-lite.yml)
- [.github/workflows/e2e-reusable.yml](.github/workflows/e2e-reusable.yml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [app/package.json](app/package.json)
- [gitbooks/README.md](gitbooks/README.md)
- [gitbooks/SUMMARY.md](gitbooks/SUMMARY.md)
- [gitbooks/developing/README.md](gitbooks/developing/README.md)
- [gitbooks/developing/agent-observability.md](gitbooks/developing/agent-observability.md)
- [gitbooks/developing/architecture.md](gitbooks/developing/architecture.md)
- [gitbooks/developing/architecture/README.md](gitbooks/developing/architecture/README.md)
- [gitbooks/developing/architecture/frontend.md](gitbooks/developing/architecture/frontend.md)
- [gitbooks/developing/architecture/tauri-shell.md](gitbooks/developing/architecture/tauri-shell.md)
- [gitbooks/developing/cef.md](gitbooks/developing/cef.md)
- [gitbooks/developing/getting-set-up.md](gitbooks/developing/getting-set-up.md)
- [gitbooks/developing/testing-strategy.md](gitbooks/developing/testing-strategy.md)
- [gitbooks/features/native-tools/README.md](gitbooks/features/native-tools/README.md)
- [gitbooks/features/native-tools/web-search.md](gitbooks/features/native-tools/web-search.md)
- [gitbooks/features/obsidian-wiki/README.md](gitbooks/features/obsidian-wiki/README.md)
- [gitbooks/features/obsidian-wiki/auto-fetch.md](gitbooks/features/obsidian-wiki/auto-fetch.md)
- [gitbooks/features/obsidian-wiki/memory-tree.md](gitbooks/features/obsidian-wiki/memory-tree.md)
- [gitbooks/features/platform.md](gitbooks/features/platform.md)
- [gitbooks/features/privacy-and-security.md](gitbooks/features/privacy-and-security.md)
- [gitbooks/features/token-compression.md](gitbooks/features/token-compression.md)
- [gitbooks/overview/getting-started.md](gitbooks/overview/getting-started.md)
- [package.json](package.json)
- [scripts/kernel-floor.limits](scripts/kernel-floor.limits)

</details>



Overview of every surface that fronts the core runtime: the Tauri desktop shell, mobile host, terminal UI, and the embeddable library facade.

The OpenHuman architecture separates the core business logic, inference management, and persistence layer (`openhuman-core`) from the presentation surfaces and client shells. The core exposes a JSON-RPC interface and event stream over HTTP/SSE/WebSockets [gitbooks/developing/architecture/tauri-shell.md:8-15](). Clients communicate with this runtime either locally via an in-process Tokio task or remotely via the transport abstraction layer [gitbooks/developing/architecture/tauri-shell.md:14-17]().

```mermaid
graph TD
    subgraph "Client Surfaces"
        A["openhuman-app Tauri Desktop Shell"]
        B["Mobile Host app/src-tauri-mobile"]
        C["Terminal UI crates/openhuman-tui"]
        D["Embedding Library crates/openhuman-embed"]
    end

    subgraph "Shared Contracts"
        E["crates/openhuman-rpc"]
    end

    subgraph "Core Runtime"
        F["openhuman-core"]
    end

    A --> E
    B --> E
    C --> E
    D --> E
    E --> F
```
Sources: [Cargo.toml:1-12](), [AGENTS.md:16-23](), [gitbooks/developing/architecture/tauri-shell.md:8-15]()

---

## Tauri Desktop Shell & Core Process Lifecycle

The desktop host is housed in `crates/openhuman-app` and acts as a thin Tauri v2 (Wry) wrapper around the React UI and the embedded Rust core engine [gitbooks/developing/architecture/tauri-shell.md:8-15](). Unlike older architectures using Chromium Embedded Framework (CEF), the modern shell leverages the OS-native webview while running the core runtime as an in-process Tokio task managed by `CoreProcessHandle` in `core_process.rs` [gitbooks/developing/architecture/tauri-shell.md:14-17](). 

IPC communication between the WebView frontend and the core uses a per-launch random bearer token (`core_rpc_token`) and a local HTTP port (`core_rpc_url`) [gitbooks/developing/architecture/tauri-shell.md:84-88](). For non-loopback or mixed-content scenarios, the host-side relay command `relay_http_rpc` provides fallback transport [gitbooks/developing/architecture/tauri-shell.md:84-88](). Startup recovery procedures (`process_recovery.rs`) automatically clean up orphaned background processes or port conflicts prior to boot [gitbooks/developing/architecture/tauri-shell.md:24-28]().

For details, see [Tauri Desktop Shell & Core Process Lifecycle](#2.1).

Sources: [gitbooks/developing/architecture/tauri-shell.md:8-88](), [crates/openhuman-app/Cargo.toml:1-10]()

---

## Global Hotkeys, Overlay, Mascot & Notifications

The desktop client provides native OS-level integration points including global keyboard shortcut registration for push-to-talk and dictation (`dictation_hotkeys.rs`, `ptt_hotkeys.rs`), floating overlay windows (the "Orb" and notch views), and system tray lifecycle management [gitbooks/developing/architecture/tauri-shell.md:14-15]() [gitbooks/developing/architecture/tauri-shell.md:52-54](). 

Native notification bridging connects core-generated events to system notification centers via frontend services. Additionally, interactive mascot surfaces integrate Rive animation runtimes to provide real-time visual feedback for agent states.

For details, see [Global Hotkeys, Overlay, Mascot & Notifications](#2.2).

Sources: [gitbooks/developing/architecture/tauri-shell.md:14-15](), [gitbooks/developing/architecture/tauri-shell.md:52-54]()

---

## Mobile Shell (iOS & Android)

The mobile companion host (`app/src-tauri-mobile`) adapts the frontend and transport layers for mobile platforms using native WebViews (WKWebView on iOS, Android WebView) [gitbooks/developing/architecture/tauri-shell.md:35-36](). Because mobile targets do not embed the heavy Rust core locally in the same manner as desktop builds, the mobile shell connects to remote or hosted core instances via the transport layer [gitbooks/developing/architecture/tauri-shell.md:35-36]().

Specialized native capabilities are exposed through custom plugins such as `tauri-plugin-ptt` for push-to-talk voice streaming, barcode scanning integrations, and platform-specific UI flows, supported by a continuous integration and metadata build pipeline via fastlane.

For details, see [Mobile Shell (iOS & Android)](#2.3).

Sources: [AGENTS.md:35-36](), [gitbooks/developing/architecture/tauri-shell.md:35-36]()

---

## Terminal UI (`openhuman-tui`) & Embedding Library (`openhuman-embed`)

Beyond graphical user interfaces, OpenHuman provides headless and terminal-driven access surfaces. `crates/openhuman-tui` provides a standalone terminal client featuring state machine management across its cockpit, composer, and rendering components [AGENTS.md:23]() [Cargo.toml:12]().

Concurrently, `crates/openhuman-embed` provides the typed `Harness` facade (`openhuman-embed`) allowing external Rust applications to embed the core runtime directly as a library [AGENTS.md:21]() [Cargo.toml:12](). Both surfaces interact with the core via the shared type definitions and contracts provided by `crates/openhuman-rpc` [AGENTS.md:21-23]().

For details, see [Terminal UI (openhuman-tui) & Embedding Library (openhuman-embed)](#2.4).

Sources: [Cargo.toml:10-12](), [AGENTS.md:21-23]()

---

```mermaid
classDiagram
    class TauriAppHost {
        +run()
        +setup_tray()
    }
    class CoreProcessHandle {
        +tokio_task
        +rpc_token
        +port_allocation
    }
    class EmbedHarness {
        +openhuman_embed
        +start_embedded()
    }
    class TerminalUi {
        +openhuman_tui
        +render_loop()
    }

    TauriAppHost --> CoreProcessHandle : "spawns"
    EmbedHarness --> CoreProcessHandle : "wraps core"
    TerminalUi --> CoreProcessHandle : "connects via rpc"
```
Sources: [Cargo.toml:1-12](), [gitbooks/developing/architecture/tauri-shell.md:14-45]()

---

