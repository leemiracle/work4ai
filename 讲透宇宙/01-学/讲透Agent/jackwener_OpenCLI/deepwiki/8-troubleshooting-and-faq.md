<!-- source: DeepWiki mcp.deepwiki.com · repo jackwener/OpenCLI · page 8 Troubleshooting and FAQ · fetched 2026-11-13 -->

# Troubleshooting and FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clis/uiverse/_shared.js](clis/uiverse/_shared.js)
- [clis/uiverse/_shared.test.js](clis/uiverse/_shared.test.js)
- [clis/uiverse/code.js](clis/uiverse/code.js)
- [clis/uiverse/preview.js](clis/uiverse/preview.js)
- [docs/guide/browser-bridge.md](docs/guide/browser-bridge.md)
- [docs/guide/troubleshooting.md](docs/guide/troubleshooting.md)
- [docs/zh/guide/browser-bridge.md](docs/zh/guide/browser-bridge.md)
- [src/browser/bridge-readiness.test.ts](src/browser/bridge-readiness.test.ts)
- [src/browser/bridge-readiness.ts](src/browser/bridge-readiness.ts)
- [src/browser/daemon-lifecycle.ts](src/browser/daemon-lifecycle.ts)
- [src/browser/daemon-transport.ts](src/browser/daemon-transport.ts)
- [src/browser/errors.test.ts](src/browser/errors.test.ts)
- [src/browser/errors.ts](src/browser/errors.ts)
- [src/commands/daemon.test.ts](src/commands/daemon.test.ts)
- [src/commands/daemon.ts](src/commands/daemon.ts)

</details>



This wiki page provides high-level troubleshooting guidance, error taxonomy, and an FAQ for OpenCLI. It serves as a parent page linking to detailed documentation on specific error codes, exit statuses, and performance optimization techniques.

**Child Pages:**
- [Common Errors and Exit Codes](#8.1) — Error taxonomy and sysexits exit codes (66 empty result, 69 bridge down, 75 timeout/session busy, 77 auth required, 78 config error), CliError subclasses, and fixes.
- [Performance Optimization](#8.2) — Tuning: strategy choice, manifest fast path and lazy loading, slot pools, sessions, and stealth tradeoffs.

---

## System Health and Diagnostics

The primary entry point for diagnosing environment and bridge issues is `opencli doctor`, which verifies the background daemon status, Chrome extension connectivity, and live bridge evaluation [src/doctor.ts:81-101]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        HealthCheck["System Health Check"]
        DaemonService["Background Micro-Daemon"]
        BrowserExtension["Browser Bridge Extension"]
    end

    subgraph "Code Entity Space"
        DoctorFn["src/doctor.ts:runBrowserDoctor"]
        TransportFn["src/browser/daemon-transport.ts:fetchDaemonStatus"]
        BridgeConnect["src/browser/bridge.ts:BrowserBridge"]
    end

    HealthCheck --> DoctorFn
    DoctorFn --> TransportFn
    TransportFn --> BridgeConnect
    BridgeConnect --> BrowserExtension
```
Sources: [src/doctor.ts:81-123](), [src/browser/bridge.ts:28-53](), [src/browser/daemon-transport.ts:69-82]()

---

## Unified Error Taxonomy and Exit Codes

OpenCLI maps runtime failures to standard sysexits-based error classes via `CliError` subclasses [src/errors.ts:25-57](). For detailed breakdowns of each exit code, error handling flows, and recovery steps, see [Common Errors and Exit Codes](#8.1).

```mermaid
graph TD
    subgraph "Natural Language Space"
        CommandFailure["Runtime Command Failure"]
        ErrorClassification["Transient vs Permanent Classification"]
        ExitMapping["Standard Unix Exit Code"]
    end

    subgraph "Code Entity Space"
        CliErrorClass["src/errors.ts:CliError"]
        ClassifyBrowser["src/browser/errors.ts:classifyBrowserError"]
        AuthErrorClass["src/errors.ts:AuthRequiredError"]
    end

    CommandFailure --> CliErrorClass
    CliErrorClass --> AuthErrorClass
    CommandFailure --> ClassifyBrowser
```
Sources: [src/errors.ts:25-115](), [src/browser/errors.ts:88-114]()

---

## Performance Tuning Overview

Adapter execution speed and resource consumption depend on strategy choices, manifest pre-loading, and browser session caching. For optimization parameters, cache tuning, and concurrency limits, see [Performance Optimization](#8.2).

Sources: [clis/_shared.js:1-49](), [src/browser/daemon-transport.ts:1-101]()

---

## Frequently Asked Questions

### Q: Why does OpenCLI use YAML and TypeScript adapters?
**A:** YAML provides a declarative syntax for simple pipeline adapters, while TypeScript supports complex state manipulation, direct `IPage` usage, and custom handlers. For details, see [Adapters and the Registry](#2.1).

### Q: How do I resolve a "Stale daemon" warning?
**A:** When the CLI version changes, OpenCLI checks the background daemon version and attempts an automated graceful shutdown or `SIGKILL` fallback [src/browser/daemon-lifecycle.ts:105-136](). You can also manually manage it using `opencli daemon stop` [src/commands/daemon.ts:19-27]().

### Q: Does OpenCLI store or transmit my login credentials?
**A:** No. OpenCLI interacts directly with your existing Chrome profile sessions via the Browser Bridge extension [docs/guide/browser-bridge.md:3-5](). Credentials never leave the local browser environment.

Sources: [src/browser/daemon-lifecycle.ts:105-136](), [src/commands/daemon.ts:19-27](), [docs/guide/browser-bridge.md:1-5]()

---

