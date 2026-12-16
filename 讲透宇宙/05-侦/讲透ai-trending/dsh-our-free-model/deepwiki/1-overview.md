<!-- source: DeepWiki mcp.deepwiki.com · repo Ebony-Vinyl/dsh-our-free-model · page 1 Overview · fetched 2026-12-01 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [catalog/dsh-plugin.json](catalog/dsh-plugin.json)
- [catalog/integrity.json](catalog/integrity.json)
- [catalog/provenance.json](catalog/provenance.json)
- [client.js](client.js)
- [feed/announcements.json](feed/announcements.json)
- [feed/manifest.json](feed/manifest.json)
- [index.js](index.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/test-all.mjs](scripts/test-all.mjs)

</details>



`dsh-our-free-model` is a plugin for the DeepSeek Harness (`dsh`) ecosystem that provides keyless access to frontier Large Language Models (LLMs) through free lanes, Kilo, the EAC co-paid lane, channel-pack accounts, and 76 aggregate providers [README.md:21-76](). Its primary purpose is to offer a seamless and unlimited experience for users to interact with advanced LLMs without requiring manual API keys or registration [README.md:21-27]().

For details on installation, settings options, and entrypoints, see [Getting Started & Configuration](#1.1). For details on the plugin manifest, provenance, and integrity checks, see [Plugin Manifest, Provenance & Integrity](#1.2).

## High-Level Architecture

The plugin extends the `dsh` runtime with backend services, a local forward listener, background probes, and a browser-side settings UI. It adheres to strict isolation rules (`adapter/kernel.js`) and operates across multiple transport rails [catalog/provenance.json:15-20]().

```mermaid
graph TD
    subgraph "DeepSeek Harness Host"
        DSH_CORE["dsh Core Kernel"]
        OFM_INDEX["index.js (Host Runtime)"]
        OFM_CLIENT["client.js (Browser UI)"]
        OFM_ADAPTER["FreeModelAdapter"]
        OFM_FORWARD["Forward & Relay Server"]
    end

    subgraph "Upstream Rails"
        ZEN["OpenCode Zen Gateway"]
        KILO["Kilo AI Public Gateway"]
        EAC["EAC Co-Paid Lane"]
        AGG["76 Aggregate Providers"]
    end

    DSH_CORE -- "Registers" --> OFM_INDEX
    OFM_INDEX -- "Exposes API" --> OFM_CLIENT
    OFM_INDEX -- "Registers LlmAdapter" --> OFM_ADAPTER
    OFM_INDEX -- "Starts HTTP Server" --> OFM_FORWARD
    OFM_ADAPTER -- "Queries" --> ZEN
    OFM_ADAPTER -- "Queries" --> KILO
    OFM_ADAPTER -- "Queries" --> EAC
    OFM_ADAPTER -- "Queries" --> AGG
```
Sources: [catalog/dsh-plugin.json:8-12](), [index.js:2-6]()

## Repository Layout

The codebase is organized into modular directories supporting the host runtime, core adapter logic, bundled channel packs, standalone binaries, and test harnesses:

*   `index.js`: Main host-side entry point containing routing, background sync loops, and SSE push hub [index.js:2-24]()
*   `client.js`: Browser-side bundle registering via `window.__ModuleLoader__` [client.js:21-25]()
*   `src/`: Core engine implementations including routing, adapters, recovery, and streaming logic [package.json:48-103]()
*   `packages/`: Standalone services and desktop wrappers (`packages/standalone`, `packages/desktop`)
*   `vendor/`: Vendored modules such as `vendor/channel-pack` and `vendor/magpie` [catalog/provenance.json:21-28](), [package.json:104-114]()
*   `worker/`: Cloudflare worker and Node host shims
*   `scripts/`: Automated testing, probes, and release scripts [scripts/test-all.mjs:1-14]()

Sources: [package.json:44-115]()

## Child Pages

- [Getting Started & Configuration](#1.1)
- [Plugin Manifest, Provenance & Integrity](#1.2)
- [Host Plugin Runtime (index.js)](#2)
  - [LLM Adapter & Model Catalog](#2.1)
  - [HTTP Transport & Stream Processing](#2.2)
    - [Stream Recovery & Truncation Handling](#2.2.1)
  - [Egress, Probing & Availability](#2.3)
  - [Local OpenAI/Anthropic-Compatible Forward Port](#2.4)
  - [Persistence, Stats & Push Channel](#2.5)
  - [Token Savers, RTK & Prompt Shaping](#2.6)
  - [Extensions, Picks & Routing Chains](#2.7)
- [Lanes & Providers](#3)
  - [Free Lane & Kilo Channel](#3.1)
  - [Aggregate Provider Registry](#3.2)
  - [Co-Paid Lane (EAC) & Vault](#3.3)
    - [Vault: Seals, Shards & Host Gating](#3.3.1)
    - [EAC Lane Protocol & Login](#3.3.2)
  - [Channel Pack (vendor/channel-pack)](#3.4)
    - [Account Pool, RPC & Credits](#3.4.1)
    - [Provider Adapters & Queue Rotation](#3.4.2)
    - [OpenAI Gateway Translation & Build](#3.4.3)
- [Gateway Worker](#4)
  - [Worker Request Handling & Node Shim](#4.1)
  - [Gateway Auth Gate & Dashboard](#4.2)
- [Browser UI (client.js)](#5)
  - [Settings Page & UI Components](#5.1)
  - [Announcements, Onboarding & Localization](#5.2)
- [Standalone Product (packages/standalone)](#6)
  - [Service, CLI & Management API](#6.1)
  - [Standalone React Console](#6.2)
  - [Channels Runtime & EAC Router in Standalone](#6.3)
  - [Standalone UI Build & Preview Tooling](#6.4)
- [Desktop App (packages/desktop)](#7)
  - [Tauri Shell, Build & Packaging](#7.1)
  - [Desktop Service Host, Splash & Updates](#7.2)
- [Magpie Engine & Model Workspace](#8)
  - [Engine Binary Build & Parts](#8.1)
  - [Engine Runtime & Policy](#8.2)
- [Distribution: Feed, Updater & Hot Reload](#9)
  - [Release Feed & Manifest Building](#9.1)
  - [Updater & Hot Reload](#9.2)
  - [Announcement Feed Backend](#9.3)
- [Testing, Probes & CI](#10)
  - [Test Suite Structure](#10.1)
  - [Live Probes](#10.2)
  - [Release Process & CI Workflows](#10.3)
  - [Design Notes, Plans & Verification Records](#10.4)
- [Glossary](#11)

Sources: [README.md:21-76](), [catalog/provenance.json:1-45]()

---

