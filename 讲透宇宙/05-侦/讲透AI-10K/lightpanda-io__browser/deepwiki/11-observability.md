<!-- source: DeepWiki mcp.deepwiki.com · repo lightpanda-io/browser · page 11 Observability · fetched 2026-11-19 -->

# Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/App.zig](src/App.zig)
- [src/network/IpFilter.zig](src/network/IpFilter.zig)
- [src/network/Network.zig](src/network/Network.zig)
- [src/telemetry/lightpanda.zig](src/telemetry/lightpanda.zig)
- [src/telemetry/telemetry.zig](src/telemetry/telemetry.zig)

</details>



This document provides a high-level overview of the observability facilities within the Lightpanda browser codebase. Observability here encompasses telemetry for usage analytics, structured logging for operational monitoring and debugging, and crash handling for fault diagnostics. These systems provide crucial insights into browser behavior, performance, and errors to aid development and maintenance.

This page acts as a parent overview and links to dedicated child pages for detailed coverage of each observability subsystem:
- [Telemetry System](#11.1) — Event tracking, LightPanda telemetry provider, and async network submission.
- [Logging](#11.2) — Logging framework, log levels, scopes, output formats, and CDP integration.
- [Crash Handling and Diagnostics](#11.3) — Crash handlers, core dumps, stall watchdogs, V8 heap protections, and metrics counters.

---

## Observability Architecture

The observability system is composed mainly of independent telemetry and logging subsystems integrated at the application layer, with minor integration to the Chrome DevTools Protocol (CDP) domain for logging.

The diagram below maps key system components between their natural language roles and their associated code entities:

```mermaid
flowchart TB
  subgraph ApplicationLayer ["Application Layer"]
    App["App (src/App.zig)"]
    Server["Server (src/Server.zig)"]
  end

  subgraph TelemetrySystem ["Telemetry System"]
    Telemetry["Telemetry (src/telemetry/telemetry.zig)"]
    Provider["LightPanda Provider (src/telemetry/lightpanda.zig)"]
    EventBuffer["Event Buffer (telemetry.Event)"]
    NetworkFlush["flushCallback (Network.onTick, src/network/Network.zig)"]
  end

  subgraph LoggingSystem ["Logging System"]
    LogModule["log module (src/log.zig)"]
    LogWriter["Log Writer (stderr)"]
    FormatLogfmt["logfmt Formatter"]
    FormatPretty["pretty Formatter"]
  end

  subgraph CDPIntegration ["CDP Integration"]
    LogDomain["Log Domain (src/cdp/domains/log.zig)"]
  end

  App --> Telemetry
  App --> LogModule
  Server --> LogModule

  Telemetry --> Provider
  Provider --> EventBuffer
  Provider --> NetworkFlush

  LogModule --> FormatLogfmt
  LogModule --> FormatPretty
  FormatLogfmt --> LogWriter
  FormatPretty --> LogWriter

  LogDomain -.-> LogModule
```

Sources: [src/App.zig:39-42](), [src/telemetry/telemetry.zig:21-25](), [src/telemetry/lightpanda.zig:18-33](), [src/network/Network.zig:171-197](), [src/log.zig:26-44](), [src/Server.zig:28-30]()

---

## 11.1 Telemetry System

### Overview

The telemetry subsystem records structured usage events inside the browser process and asynchronously forwards them to the LightPanda telemetry backend. Events include navigation actions, tool usage, LLM provider initialization, buffer overflow warnings, and MCP client actions.

Telemetry events are enqueued into a thread-safe dynamic ring buffer, then drained and posted in batched HTTP requests on a dedicated background sender thread. This design minimizes runtime overhead and prevents telemetry failures from impacting browser stability.

### System Components

| Component | Code Entity | Description |
|-----------|-------------|-------------|
| Telemetry interface | `Telemetry` struct ([src/telemetry/telemetry.zig:21-77]()) | Generic event recorder wrapping a telemetry provider. |
| Provider implementation | `LightPanda` struct ([src/telemetry/lightpanda.zig:16-187]()) | Implements the buffer, event merges, thread, and HTTP submission. |
| Event definitions | `Event` union ([src/telemetry/telemetry.zig:115-197]()) | Union type enumerating all telemetry event kinds. |
| Network submission | `Network.onTick()` ([src/network/Network.zig:171-197]()) | Flush callback draining events and invoking HTTP POST. |

### Telemetry Flow

```mermaid
flowchart LR
  subgraph "Event Recording"
    Record["Telemetry.record(Event) (src/telemetry/telemetry.zig)"]
    ProviderSend["LightPanda.send(raw_event)"]
  end

  subgraph "Internal State"
    Buffer["pending: ArrayList(telemetry.Event)"]
    Dropped["dropped: u32"]
  end

  subgraph "Async Submission"
    NetworkTick["Network.onTick() (src/network/Network.zig)"]
    PostEvents["LightPanda.postEvent()"]
    HttpSubmit["Network.submitRequest()"]
  end

  Record --> ProviderSend
  ProviderSend --> Buffer
  ProviderSend --> Dropped

  NetworkTick --> PostEvents
  PostEvents --> HttpSubmit
  PostEvents --> Buffer
```

**Sources:** [src/telemetry/telemetry.zig:29-64](), [src/telemetry/lightpanda.zig:16-187](), [src/network/Network.zig:171-197]()

For full technical detail, see the [Telemetry System](#11.1) child page.

---

## 11.2 Logging

### Overview

The logging system delivers thread-safe, structured logging to stderr with configurable verbosity. It supports categorized log scopes (e.g. `dom`, `js`, `network`) and levels (`debug`, `info`, `warn`, `err`, `fatal`), allowing fine-grained control over logged output.

Logs can be formatted either in:
- **logfmt**, a stable key=value structured format suitable for machine parsing,
- or a colorful, human-friendly **pretty** format intended for development.

### Logging Architecture and Flow

```mermaid
sequenceDiagram
  participant Caller as Caller Code
  participant Logger as log module (src/log.zig)
  participant Formatter as Formatter (logfmt/pretty)
  participant Output as Log Writer (stderr)

  Caller->>Logger: log.info(scope, "message", keyvals)
  Logger->>Logger: check enabled(scope, level)
  alt Enabled
    Logger->>Output: std.debug.lockStdErr()
    Logger->>Formatter: format log entry
    Formatter->>Output: write formatted buffer
    Logger->>Output: std.debug.unlockStdErr()
  else Disabled
    Logger->>Caller: return without output
  end
```

### Log Levels

| Level | Enum Value ([src/log.zig:81-85]()) | Default Enabled (Debug) | Default Enabled (Release) |
|-------|-----------------------------------|-------------------------|---------------------------|
| debug | `debug`                           | yes                     | no                        |
| info  | `info`                            | yes                     | no                        |
| warn  | `warn`                            | yes                     | yes                       |
| err   | `err`                             | yes                     | yes                       |
| fatal | `fatal`                           | yes                     | yes                       |

### CDP Integration

The logging subsystem exposes a CDP domain (`src/cdp/domains/log.zig`) which forwards internal logs over the Chrome DevTools Protocol to connected clients, aiding remote debugging.

**Sources:** [src/log.zig:26-44](), [src/log.zig:80-86](), [src/log.zig:113-128](), [src/log.zig:149-162]()

For details, see the [Logging](#11.2) child page.

---

## 11.3 Crash Handling and Diagnostics

While not detailed on this parent page, the crash diagnostics system provides:

- Signal handling and core dump generation on critical failures.
- Watchdog stall detection to identify UI thread hangs.
- V8 heap limit protections that preempt crashes caused by out-of-memory conditions.
- Various metrics counters exposed for monitoring crash-related events.

These mechanisms ensure robustness by capturing diagnostic information and preventing silent failures.

For a comprehensive description, see the [Crash Handling and Diagnostics](#11.3) child page.

---

## Summary

The observability capabilities in Lightpanda browser are architected as modular subsystems integrated within the application layer:

- **Telemetry** asynchronously collects and submits rich usage analytics events.
- **Logging** provides structured, configurable runtime logging with CDP exposure.
- **Crash diagnostics** offer resilience and fault reporting to improve reliability.

These systems complement each other by covering metrics collection, event tracing, error reporting, and developer diagnostics, enabling comprehensive monitoring and troubleshooting of browser activities.

---

# References

- src/App.zig:39-42
- src/telemetry/telemetry.zig:21-77, 115-197
- src/telemetry/lightpanda.zig:16-187
- src/network/Network.zig:171-197
- src/log.zig:26-44, 80-86, 113-128, 149-162
- src/Server.zig:28-30

---

