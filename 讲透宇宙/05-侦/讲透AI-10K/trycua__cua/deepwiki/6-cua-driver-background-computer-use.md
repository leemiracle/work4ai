<!-- source: DeepWiki mcp.deepwiki.com · repo trycua/cua · page 6 cua-driver: Background Computer-Use · fetched 2026-11-19 -->

# cua-driver: Background Computer-Use

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/cua-driver/python/pyproject.toml](libs/cua-driver/python/pyproject.toml)
- [libs/cua-driver/python/src/cua_driver/__init__.py](libs/cua-driver/python/src/cua_driver/__init__.py)
- [libs/cua-driver/rust/CHANGELOG.md](libs/cua-driver/rust/CHANGELOG.md)
- [libs/cua-driver/rust/Cargo.lock](libs/cua-driver/rust/Cargo.lock)
- [libs/cua-driver/rust/Cargo.toml](libs/cua-driver/rust/Cargo.toml)
- [libs/cua-driver/rust/Skills/cua-driver/SKILL.md](libs/cua-driver/rust/Skills/cua-driver/SKILL.md)
- [libs/cua-driver/rust/VERSION](libs/cua-driver/rust/VERSION)
- [libs/cua-driver/typescript/package-lock.json](libs/cua-driver/typescript/package-lock.json)
- [libs/cua-driver/typescript/package.json](libs/cua-driver/typescript/package.json)

</details>



`cua-driver` is a background computer-use automation driver that allows Large Language Models (LLMs) to observe and control an operating system without stealing focus from the user. It exposes OS-level controls (Accessibility, Screen Recording, Input Synthesis) as [Model Context Protocol (MCP)](https://modelcontextprotocol.io) tools.

The driver exists in two primary implementations:
1. **Swift (macOS native):** The reference implementation providing deep integration with `AppKit` and `Accessibility.framework`.
2. **Rust (`cua-driver-rs`):** The current canonical cross-platform implementation providing native support for macOS, Windows, and Linux [libs/cua-driver/rust/Cargo.toml:1-20]().

### High-Level System Architecture

The following diagram illustrates how a Natural Language request from an LLM (the "Natural Language Space") is translated into concrete OS actions within the "Code Entity Space" via `cua-driver`.

**From Intent to OS Action**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL["'Click the Submit button in Chrome'"]
    end

    subgraph "Cua Driver (Code Entity Space)"
        MCP["'cua-driver mcp' (cua_driver/__main__.py)"]
        TR["ToolRegistry (cua-driver-contract)"]
        CH["ToolHandler (click, type_text, etc)"]
        Daemon["'cua-driver serve' (Daemon)"]
        
        subgraph "Platform Implementation"
            AX["'platform-macos' (Accessibility.framework)"]
            UIA["'platform-windows' (UI Automation)"]
            LINUX["'platform-linux' (X11 / Wayland Portal)"]
        end
    end

    NL -->|"JSON-RPC"| MCP
    MCP -->|"Lookup"| TR
    TR -->|"Invoke"| CH
    CH -->|"IPC (Unix Socket / Named Pipe)"| Daemon
    Daemon --> AX
    Daemon --> UIA
    Daemon --> LINUX
```
Sources: [libs/cua-driver/rust/Cargo.toml:1-20](), [libs/cua-driver/python/src/cua_driver/__main__.py:1-20](), [libs/cua-driver/rust/Cargo.toml:10-15]()

---

## cua-driver Architecture and MCP Tools

The driver operates on a **daemon-proxy model**. When invoked as an MCP server (`cua-driver mcp`), it detects if it has the necessary TCC (Transparency, Consent, and Control) permissions. On macOS, it typically proxies to the installed `CuaDriver.app` daemon so AX and Screen Recording grants retain the signed app-bundle identity.

Key features include the tool surface, tool registry defined in `cua-driver-contract` [libs/cua-driver/rust/Cargo.toml:5](), and CLI command parity where every MCP tool is callable from the shell [libs/cua-driver/rust/Skills/cua-driver/SKILL.md:41-48]().

For details, see [cua-driver Architecture and MCP Tools](#6.1).

Sources: [libs/cua-driver/rust/Cargo.toml:1-20](), [libs/cua-driver/rust/Skills/cua-driver/SKILL.md:1-74]()

---

## cua-driver Installation and Setup

`cua-driver` provides a streamlined installation experience across macOS, Windows, and Linux using installation scripts. The installer manages versioned binaries and path configuration [libs/cua-driver/rust/VERSION:1](), [libs/cua-driver/python/pyproject.toml:5-10](). On Windows, it registers scheduled tasks for autostart, while macOS requires explicit Accessibility and Screen Recording permission grants through the `cua-driver permissions` utility.

For details, see [cua-driver Installation and Setup](#6.2).

Sources: [libs/cua-driver/rust/VERSION:1](), [libs/cua-driver/python/pyproject.toml:1-25]()

---

## Platform Backends and Input Delivery

The `cua-driver` Rust workspace is structured into specialized crates handling platform interactions [libs/cua-driver/rust/Cargo.toml:1-20]().

**Cross-Platform Binary Structure**
```mermaid
graph LR
    subgraph "Workspace Root (Cargo.toml)"
        Core["'cua-driver-core'"]
        SDK["'cua-driver-sdk'"]
        Contract["'cua-driver-contract'"]
    end

    subgraph "Platform Backends"
        PMac["'platform-macos'"]
        PWin["'platform-windows'"]
        PLin["'platform-linux'"]
    end

    subgraph "Helpers"
        UIA["'cua-driver-uia' (Windows UIPI Bypass)"]
        Overlay["'cursor-overlay'"]
        Bindgen["'cua-driver-bindgen'"]
    end

    Core --> PMac
    Core --> PWin
    Core --> PLin
    PWin --> UIA
    SDK --> Bindgen
```
Sources: [libs/cua-driver/rust/Cargo.toml:1-20]()

* **macOS:** Utilizes `Accessibility.framework` (AX), `SkyLight`, and `ScreenCaptureKit`.
* **Windows:** Leverages `UI Automation` (UIA) and `Win32` APIs, supported by `cua-driver-uia` [libs/cua-driver/rust/Cargo.toml:10]().
* **Linux:** Integrates with `AT-SPI`, `X11`, and `Wayland`.
* **Cursor Overlays:** Managed via the `cursor-overlay` crate [libs/cua-driver/rust/Cargo.toml:15]().

For details, see [Platform Backends and Input Delivery](#6.3).

Sources: [libs/cua-driver/rust/Cargo.toml:1-20](), [libs/cua-driver/rust/CHANGELOG.md:1-50]()

---

## Background Computer-Use and Browser Integration

`cua-driver` enables agents to drive applications without hijacking the user's focus through the "no-foreground principle" [libs/cua-driver/rust/Skills/cua-driver/SKILL.md:67-69](). Actions are grounded using accessibility trees (`element_token`) returned by tools like `get_window_state` [libs/cua-driver/rust/Skills/cua-driver/SKILL.md:41-48](). Browser integration covers CDP, WebKit, and Electron endpoints, allowing profile attachments and consent management.

For details, see [Background Computer-Use and Browser Integration](#6.4).

Sources: [libs/cua-driver/rust/Skills/cua-driver/SKILL.md:1-74](), [libs/cua-driver/rust/Cargo.toml:1-20]()

---

## cua-driver SDKs and Language Bindings

`cua-driver` provides Python [libs/cua-driver/python/pyproject.toml:6-10]() and TypeScript SDKs generated via UniFFI. The Python package bundles the native binary and exposes modules through `_native` [libs/cua-driver/python/src/cua_driver/__init__.py:9-15](), while the TypeScript package provides embedded Node runtime builds and channel communication [libs/cua-driver/typescript/package.json:1-30]().

For details, see [cua-driver SDKs and Language Bindings](#6.5).

Sources: [libs/cua-driver/python/pyproject.toml:1-30](), [libs/cua-driver/python/src/cua_driver/__init__.py:1-40](), [libs/cua-driver/typescript/package.json:1-30]()

---

## cua-driver Demos and Examples

The ecosystem features specialized demos illustrating multi-cursor synchronization, MIDI-driven CUA Jukebox execution, and integration patterns with diverse UI frameworks (Qt, GTK, Electron, WPF, SwiftUI).

For details, see [cua-driver Demos and Examples](#6.6).

Sources: [libs/cua-driver/python/pyproject.toml:1-20]()

---

## Hyprland Plugin and Compositor Integration

For Wayland environments, `cua-driver` provides an experimental Hyprland plugin, `portal-libei` isolated input support, and companion helpers like `wayland-helper` to operate securely across modern Linux compositors [libs/cua-driver/rust/CHANGELOG.md:50-70]().

For details, see [Hyprland Plugin and Compositor Integration](#6.7).

Sources: [libs/cua-driver/rust/CHANGELOG.md:50-70]()

---

## Recording and Trajectory Capture in cua-driver

The driver recording subsystem supports trajectory capture using `start_recording` and `stop_recording` tools [libs/cua-driver/rust/Skills/cua-driver/SKILL.md:48-48](). Integrated with `cua-driver-testkit` and `cua-driver-e2e` [libs/cua-driver/rust/Cargo.toml:8-9](), it validates agent execution trajectories against defined contracts.

For details, see [Recording and Trajectory Capture in cua-driver](#6.8).

Sources: [libs/cua-driver/rust/Skills/cua-driver/SKILL.md:40-50](), [libs/cua-driver/rust/Cargo.toml:1-15]()

---

