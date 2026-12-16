<!-- source: DeepWiki mcp.deepwiki.com · repo luohoa97/cordial · page 6 Plugin System · fetched 2026-11-16 -->

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cordial-plugins/Cargo.toml](crates/cordial-plugins/Cargo.toml)
- [crates/cordial-plugins/src/capability.rs](crates/cordial-plugins/src/capability.rs)
- [crates/cordial-plugins/src/enablement.rs](crates/cordial-plugins/src/enablement.rs)
- [crates/cordial-plugins/src/host.rs](crates/cordial-plugins/src/host.rs)
- [crates/cordial-plugins/src/lib.rs](crates/cordial-plugins/src/lib.rs)
- [crates/cordial-plugins/src/manifest.rs](crates/cordial-plugins/src/manifest.rs)
- [crates/cordial-plugins/src/plugin_data.rs](crates/cordial-plugins/src/plugin_data.rs)
- [crates/cordial-plugins/src/preferences.rs](crates/cordial-plugins/src/preferences.rs)
- [crates/cordial-plugins/src/protocol.rs](crates/cordial-plugins/src/protocol.rs)
- [crates/cordial-plugins/src/resolve.rs](crates/cordial-plugins/src/resolve.rs)
- [crates/cordial-plugins/src/sandbox.rs](crates/cordial-plugins/src/sandbox.rs)
- [crates/cordial-plugins/src/settings.rs](crates/cordial-plugins/src/settings.rs)
- [crates/cordial-plugins/tests/discord_presence_plugin.rs](crates/cordial-plugins/tests/discord_presence_plugin.rs)
- [crates/cordial-plugins/tests/registry_example.rs](crates/cordial-plugins/tests/registry_example.rs)
- [crates/cordial-runtime/src/plugin_host.rs](crates/cordial-runtime/src/plugin_host.rs)
- [crates/cordial-shell/src/plugin_listing.rs](crates/cordial-shell/src/plugin_listing.rs)
- [docs/adr/ADR-018-plugin-sub-sandboxing.md](docs/adr/ADR-018-plugin-sub-sandboxing.md)
- [docs/plugin-api.md](docs/plugin-api.md)
- [docs/plugins.md](docs/plugins.md)
- [plugins/README.md](plugins/README.md)
- [plugins/discord-presence/plugin.json](plugins/discord-presence/plugin.json)
- [plugins/flag-inspector/plugin.json](plugins/flag-inspector/plugin.json)
- [plugins/index.example.json](plugins/index.example.json)

</details>



## Purpose and Scope

The Cordial plugin system enables extending the client via third-party or bundled TypeScript modules running under [Deno](https://deno.com) (`docs/plugins.md:1-10`). To maintain security and stability, plugins execute as separate host processes with **no native file, network, environment, or subprocess permissions** (`crates/cordial-plugins/src/host.rs:1-12`). All interactions with Cordial are mediated by a closed capability broker and communicated via newline-delimited JSON over standard input/output (`crates/cordial-plugins/src/protocol.rs:1-12`).

This page provides a high-level architectural overview of the plugin infrastructure. For deeper implementation details, refer to the following child pages:
- [Plugin Host, Sandbox and Capabilities](#6.1) — covers `plugin_host/host.rs` lifecycle, bubblewrap sandboxing, manifests, capability broker, and IPC framing.
- [Plugin API and Events](#6.2) — covers the event bus, observe/decide/act model, flag/overlay APIs, and preferences UI.
- [Bundled Plugins](#6.3) — covers `discord-presence`, `fps-flex`, `flag-inspector`, and `hide-gui`.

---

## Architectural Overview

The plugin system bridges the native Rust runtime (`cordial-runtime`) and untrusted guest scripts (`cordial-plugins`) through a strict broker architecture. Each plugin runs as an isolated child process managed by a dedicated worker thread (`crates/cordial-runtime/src/plugin_host.rs:1-12`).

### System Component Architecture

```mermaid
graph TD
    subgraph CordialClient ["cordial-runtime"]
        PH["cordial_runtime::plugin_host"]
        SH["Shared State Registry"]
    end

    subgraph CordialPlugins ["cordial-plugins"]
        HOST["cordial_plugins::host::Plugin"]
        BROKER["cordial_plugins::broker::Broker"]
        SANDBOX["cordial_plugins::sandbox::Sandbox"]
        RECON["cordial_plugins::reconcile"]
    end

    subgraph GuestProcess ["Deno Guest Process"]
        DENO["deno main.ts"]
    end

    PH --> HOST
    HOST --> DENO
    DENO -- "stdio JSON Request" --> BROKER
    BROKER -- "Checked Capability" --> HOST
    SANDBOX --> HOST
    RECON --> PH
```
*Sources: `crates/cordial-runtime/src/plugin_host.rs:1-35`, `crates/cordial-plugins/src/host.rs:1-15`, `crates/cordial-plugins/src/sandbox.rs:75-95`*

### Isolation and Capability Model

Plugins cannot directly access host resources. Instead, permissions are statically requested via `plugin.json` manifests (`crates/cordial-plugins/src/manifest.rs:40-90`) and dynamically authorized per-profile via `plugin-grants.json` (`plugins/README.md:15-25`). 

The capability list is closed and enumerated by the `Capability` type, preventing ambient authority escalation (`crates/cordial-plugins/src/capability.rs:1-13`:

```mermaid
graph LR
    Manifest["plugin.json Manifest"] -->|Requests| ClosedCaps["Capability Enum (capability.rs)"]
    Profile["Per-Profile Grants"] -->|Authorizes| Broker["Broker Check (protocol.rs)"]
    ClosedCaps --> Broker
    Broker -->|Allows/Denies| Action["Host Effect (Presence, Flags, Overlay)"]
```
*Sources: `crates/cordial-plugins/src/manifest.rs:40-65`, `crates/cordial-plugins/src/capability.rs:17-30`, `crates/cordial-plugins/src/protocol.rs:60-96`*

---

## Sub-Topics and Child Pages

### 6.1. Plugin Host, Sandbox and Capabilities
The plugin lifecycle is managed through process spawning, optional kernel-level confinement (`bubblewrap`), and an asynchronous pump design (`crate::host::Pump`) that prevents stuck plugins from blocking engine threads (`crates/cordial-plugins/src/host.rs:80-120`). Hot-swap reconciliation (ADR-038) dynamically monitors profile grants and filesystem changes without requiring client restarts (`plugins/README.md:35-48`).
- For details, see [Plugin Host, Sandbox and Capabilities](#6.1).

### 6.2. Plugin API and Events
Plugins interact with Cordial through requests (`Request`), responses (`Response`), and asynchronous pushes (`Push`) (`crates/cordial-plugins/src/protocol.rs:16-60`). The core event bus (`cordial_plugins::core_events`) implements an observe/decide/act pipeline allowing plugins to react to client state changes, read and write FastFlags, register asset overrides (`assets.override`), and render declarative preferences panels (`crates/cordial-plugins/src/manifest.rs:80-90`).
- For details, see [Plugin API and Events](#6.2).

### 6.3. Bundled Plugins
Cordial ships with core extensions that implement essential quality-of-life integrations. These include `discord-presence` (bridging game state to Discord IPC), `fps-flex`, `flag-inspector`, and `hide-gui` (`crates/cordial-plugins/tests/discord_presence_plugin.rs:1-15`). These plugins serve as reference implementations for manifest definitions, event subscriptions, and preference declarations.
- For details, see [Bundled Plugins](#6.3).

---
*Sources: `crates/cordial-plugins/src/lib.rs:1-51`, `crates/cordial-runtime/src/plugin_host.rs:1-50`, `plugins/README.md:1-50`*

---

