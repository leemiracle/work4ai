<!-- source: DeepWiki mcp.deepwiki.com · repo Ebony-Vinyl/dsh-our-free-model · page 7 Desktop App (packages/desktop) · fetched 2026-12-01 -->

# Desktop App (packages/desktop)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/desktop/package.json](packages/desktop/package.json)
- [packages/desktop/src-tauri/Cargo.lock](packages/desktop/src-tauri/Cargo.lock)
- [packages/desktop/src-tauri/Cargo.toml](packages/desktop/src-tauri/Cargo.toml)
- [packages/desktop/src-tauri/tauri.conf.json](packages/desktop/src-tauri/tauri.conf.json)

</details>



## Purpose and Scope

The `packages/desktop` package provides a native desktop wrapper for the Our Free Model (OFM) standalone service, built using Tauri v2. It bundles the backend service and frontend assets into standalone desktop applications for Windows and macOS, featuring a custom splash screen, window chrome, single-instance locking, and automated update flows.

As a parent page, this document outlines the high-level architecture of the desktop shell. For deep implementation details, see the child pages:
- [Tauri Shell, Build & Packaging](#7.1)
- [Desktop Service Host, Splash & Updates](#7.2)

---

## High-Level Architecture

The desktop application architecture bridges Tauri's Rust-based host shell with Node.js-driven service management. The Tauri configuration (`tauri.conf.json`) defines product metadata, window settings, and resource inclusion bundles, while `Cargo.toml` manages native Rust dependencies such as single-instance enforcement and system tray integration.

```mermaid
graph TD
    sub5["Code Entity Space"]
    sub5 --> A["packages/desktop/src-tauri/tauri.conf.json"]
    sub5 --> B["packages/desktop/src-tauri/Cargo.toml"]
    sub5 --> C["packages/desktop/package.json"]
    sub5 --> D["packages/desktop/src-tauri/src/lib.rs"]

    A -->|"Defines Bundling & Metadata"| E["NSIS / DMG Targets"]
    B -->|"Build Dependencies"| F["tauri v2 & single-instance"]
    C -->|"Scripts & Staging"| G["prepare-desktop.mjs"]
    D -->|"Rust Backend Logic"| H["Native Tray & Window Hooks"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

Sources:
- `packages/desktop/src-tauri/tauri.conf.json:1-48`
- `packages/desktop/src-tauri/Cargo.toml:1-25`
- `packages/desktop/package.json:1-19`

---

## 7.1 Tauri Shell, Build & Packaging

The Tauri v2 shell is configured through `tauri.conf.json`, specifying the bundle targets (`nsis` for Windows and `dmg` for macOS) and resource directories that bundle the standalone service runtime [packages/desktop/src-tauri/tauri.conf.json:18-47](). The Rust workspace dependencies are defined in `Cargo.toml`, integrating `tauri`, `tauri-plugin-single-instance`, and utility crates like `dirs` and `serde_json` [packages/desktop/src-tauri/Cargo.toml:17-24](). Staging scripts (`prepare-desktop.mjs`) assemble assets prior to compilation.

For full technical specifications, configuration keys, bundling hooks, and CI release workflows, see [Tauri Shell, Build & Packaging](#7.1).

Sources:
- `packages/desktop/src-tauri/tauri.conf.json:1-48`
- `packages/desktop/src-tauri/Cargo.toml:1-25`
- `packages/desktop/package.json:1-10`

---

## 7.2 Desktop Service Host, Splash & Updates

At runtime, the desktop wrapper spawns and supervises the local OFM standalone service process. A lightweight service host script (`service-host.mjs`) manages process lifecycles, health checks, and communication bridging. The user experience is enhanced with a native splash screen, custom titlebar UI components (`ui/titlebar.js`), and an automated update mechanism (`desktop-update.mjs` and `update.rs`) that detects bridge availability and applies binary patches securely.

```mermaid
graph TD
    sub6["Code Entity Space"]
    sub6 --> I["service-host.mjs"]
    sub6 --> J["ui/titlebar.js"]
    sub6 --> K["desktop-update.mjs"]
    sub6 --> L["update.rs"]

    I -->|"Spawns & Monitors"| M["Standalone Service"]
    J -->|"Renders Chrome"| N["Custom Window Controls"]
    K -->|"Checks Feeds"| O["Release Manifest"]
    L -->|"Applies Patches"| P["Native Binary Replacement"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

For detailed architectural flow, splash page error handling, and update verification sequences, see [Desktop Service Host, Splash & Updates](#7.2).

Sources:
- `packages/desktop/package.json:1-19`
- `packages/desktop/src-tauri/tauri.conf.json:1-48`

---

