<!-- source: DeepWiki mcp.deepwiki.com · repo jackwener/OpenCLI · page 6 Architecture Deep Dive · fetched 2026-11-13 -->

# Architecture Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developer/ts-adapter.md](docs/developer/ts-adapter.md)
- [extension/dist/background.js](extension/dist/background.js)
- [extension/src/background.test.ts](extension/src/background.test.ts)
- [extension/src/background.ts](extension/src/background.ts)
- [extension/src/cdp.test.ts](extension/src/cdp.test.ts)
- [extension/src/cdp.ts](extension/src/cdp.ts)
- [extension/src/protocol.ts](extension/src/protocol.ts)
- [src/browser/cdp.test.ts](src/browser/cdp.test.ts)
- [src/browser/cdp.ts](src/browser/cdp.ts)
- [src/browser/daemon-client.ts](src/browser/daemon-client.ts)
- [src/browser/page.test.ts](src/browser/page.test.ts)
- [src/browser/page.ts](src/browser/page.ts)
- [src/build-manifest.test.ts](src/build-manifest.test.ts)
- [src/build-manifest.ts](src/build-manifest.ts)
- [src/discovery.ts](src/discovery.ts)
- [src/engine.test.ts](src/engine.test.ts)
- [src/execution.test.ts](src/execution.test.ts)
- [src/execution.ts](src/execution.ts)
- [src/main.ts](src/main.ts)
- [src/manifest-types.ts](src/manifest-types.ts)
- [src/registry.ts](src/registry.ts)
- [src/runtime.ts](src/runtime.ts)
- [src/serialization.test.ts](src/serialization.test.ts)
- [src/serialization.ts](src/serialization.ts)
- [src/site-slots.test.ts](src/site-slots.test.ts)
- [src/site-slots.ts](src/site-slots.ts)
- [src/types.ts](src/types.ts)

</details>



This page serves as a high-level architectural guide for contributors and advanced users working with OpenCLI. It outlines the internal subsystems, command execution lifecycles, browser transport mechanisms, pipeline engines, build systems, and observability layers. 

For detailed technical implementations, refer to the child pages linked throughout this document.

Sources: [src/main.ts:1-40](), [src/registry.ts:1-30]()

---

## 1. System Architecture Overview

OpenCLI maps web applications to a unified command-line interface through a three-tier architecture: the CLI runner process, the local daemon bridge, and the Chrome Extension background service worker communicating via Chrome Debugger Protocol (CDP).

### Architecture Mapping: Natural Language to Code Entities

The following diagram associates high-level system concepts with their exact code entities and entry points in the repository:

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CLI["CLI Entrypoint"]
        CommandRegistry["Command Registry"]
        BrowserSession["Browser Session"]
        BrowserBridgeExtension["Chrome Extension"]
    end

    subgraph "CodeEntitySpace"
        MainScript["src/main.ts"]
        RegistryMap["src/registry.ts"]
        DaemonClient["src/browser/daemon-client.ts"]
        ExtensionBackground["extension/src/background.ts"]
    end

    CLI --> MainScript
    CommandRegistry --> RegistryMap
    BrowserSession --> DaemonClient
    BrowserBridgeExtension --> ExtensionBackground
```

Sources: [src/main.ts:1-154](), [src/registry.ts:1-50](), [src/browser/daemon-client.ts:1-30](), [extension/src/background.ts:1-25]()

---

## 2. Command Execution Flow

When a user executes `opencli <site> <cmd>`, execution passes through `src/main.ts` where ultra-fast paths (such as version flags or shell completions) bypass full initialization [src/main.ts:34-91](). Standard commands trigger `discoverClis()`, loading either from the pre-compiled `cli-manifest.json` fast path or scanning `clis/` dynamically [src/discovery.ts:95-116](). Arguments are subsequently coerced and validated via `coerceAndValidateArgs` in `src/execution.ts` before capability routing and module import [src/execution.ts:53-97]().

For details, see [Command Execution Flow](#6.1).

Sources: [src/main.ts:34-91](), [src/discovery.ts:95-116](), [src/execution.ts:53-97]()

---

## 3. Browser Integration Implementation

OpenCLI abstracts browser automation via an `IPage` interface implemented by both the daemon-backed `Page` class (`src/browser/page.ts`) and the direct `CDPBridge` (`src/browser/cdp.ts`) [src/browser/page.ts:43](), [src/browser/cdp.ts:52](). The local daemon runs an HTTP and WebSocket server on `localhost:19825`, handling session leases, timeouts, and multi-profile context routing. The Chrome extension (`extension/src/background.ts`) listens via WebSocket and issues `chrome.debugger` commands [extension/src/background.ts:1-16]().

### Browser Subsystem Mapping: Concepts to Entities

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        BrowserAbstraction["Browser Page IPage"]
        LocalDaemon["Local Daemon Server"]
        ExtensionWorker["Extension Service Worker"]
    end

    subgraph "CodeEntitySpace"
        PageClass["src/browser/page.ts"]
        DaemonClient["src/browser/daemon-client.ts"]
        BackgroundScript["extension/src/background.ts"]
    end

    BrowserAbstraction --> PageClass
    LocalDaemon --> DaemonClient
    ExtensionWorker --> BackgroundScript
```

For details, see [Browser Integration Implementation](#6.2).

Sources: [src/browser/page.ts:42-58](), [src/browser/daemon-client.ts:1-25](), [extension/src/background.ts:1-20]()

---

## 4. Pipeline Execution Engine

Declarative adapters and pipeline workflows are processed by the modular execution engine located in `src/pipeline/`. The engine manages step registry lookups, context propagation across step boundaries, template rendering hooks, and request interception. Capability routing dynamically determines whether an operation executes in a browser instance or via node-network requests.

For details, see [Pipeline Execution Engine](#6.3).

Sources: [src/execution.ts:28-35]()

---

## 5. Build System and Release

The build system compiles TypeScript modules, generates performance manifests (`cli-manifest.json`) via `src/build-manifest.ts`, and configures package exports and postinstall shims [src/build-manifest.ts:1-23](). Automated release pipelines and CI checks are governed by GitHub Actions workflows covering compilation, extension packaging, and security audits.

For details, see [Build System and Release](#6.4).

Sources: [src/build-manifest.ts:1-40](), [src/discovery.ts:51-83]()

---

## 6. AutoResearch Engine

The AutoResearch engine provides autonomous self-improvement loops for adapters. It utilizes task definition files, evaluation runners (`eval-*`), and save adapters to measure command success rates and iteratively patch broken scraper logic when target website structures evolve.

For details, see [AutoResearch Engine](#6.5).

Sources: [src/execution.ts:37-39]()

---

## 7. Observation and Tracing System

The observation subsystem (`src/observation/`) captures telemetry streams including actions, network requests, console logs, screenshots, and error envelopes. It maintains a ring buffer for active sessions and supports exporting structured trace artifacts for diagnostics and error reporting.

For details, see [Observation and Tracing System](#6.6).

Sources: [src/execution.ts:37-39]()

---

## Related Child Pages
- [Command Execution Flow](#6.1)
- [Browser Integration Implementation](#6.2)
- [Pipeline Execution Engine](#6.3)
- [Build System and Release](#6.4)
- [AutoResearch Engine](#6.5)
- [Observation and Tracing System](#6.6)

---

