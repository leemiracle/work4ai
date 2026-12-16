<!-- source: DeepWiki mcp.deepwiki.com · repo Niko1221/Strata · page 2 Desktop App and Host Server · fetched 2026-11-19 -->

# Desktop App and Host Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/host/index.html](apps/host/index.html)
- [apps/host/server/index.mjs](apps/host/server/index.mjs)
- [apps/host/server/native-control.mjs](apps/host/server/native-control.mjs)
- [apps/host/server/native-parallel.mjs](apps/host/server/native-parallel.mjs)
- [apps/host/server/native-settings.mjs](apps/host/server/native-settings.mjs)
- [apps/host/src/components/NativeModels.tsx](apps/host/src/components/NativeModels.tsx)
- [apps/host/src/lib/drafting.ts](apps/host/src/lib/drafting.ts)
- [apps/host/src/lib/native.ts](apps/host/src/lib/native.ts)
- [apps/host/tests/drafting.test.mjs](apps/host/tests/drafting.test.mjs)
- [apps/host/tests/window-title.test.mjs](apps/host/tests/window-title.test.mjs)

</details>



The `apps/` directory houses the user-facing product surfaces of Strata, combining a cross-platform Tauri desktop shell (`apps/desktop`) with a self-contained Node.js host server [apps/host/server/index.mjs:24-32](). The host server (`apps/host/server/index.mjs`) manages hardware detection, the model library, engine lifecycles, agent sessions, and serves the React Web UI [apps/host/server/index.mjs:24-32](). 

This parent page provides a high-level overview of the desktop application and host server subsystems. Detailed technical specifications are organized into the child sections below.

```mermaid
title "Desktop Architecture to Code Entity Space"
graph TD
  subgraph DesktopShell["Desktop Shell (Rust/Tauri)"]
    TauriMain["main.rs"] --> TauriSupervisor["supervisor.rs"]
    TauriSupervisor --> TauriUpdater["updater.rs"]
  end
  subgraph HostServer["Host Server (Node.js)"]
    HttpServer["index.mjs"] --> NativeControl["native-control.mjs"]
    HttpServer --> AgentBridge["agent-bridge.mjs"]
    HttpServer --> AppStore["store.ts"]
  end
  TauriSupervisor -->|"Spawns and Monitors"| HttpServer
```
Sources: `apps/host/server/index.mjs:1-50`, `apps/host/server/native-control.mjs:1-40`

---

## 2.1. Native Control Plane

The native control plane provides a JSON-RPC bridge to Python-based Strata Control binaries, supporting packaged deployment modes, job persistence via `native-jobs.json`, auto-tuning, resource profiling, hardware probing, and engine installation or rollback [apps/host/server/native-control.mjs:1-57](). It governs configuration modules like `native-settings.mjs`, `native-parallel.mjs`, and `native-resources.mjs` [apps/host/server/native-control.mjs:1-11]().

For details, see [Native Control Plane](#2.1).
Sources: `apps/host/server/native-control.mjs:1-57`, `apps/host/server/native-settings.mjs:1-28`, `apps/host/server/native-parallel.mjs:1-22`

---

## 2.2. Agent Bridge and Harness Integration

The agent subsystem integrates DeepSeek Harness sessions with execution mode presets (manual, plan, and bypass), `strata-gate` permissions, turn projector events, timeskip version forks, web search integration, custom skills, and model providers [apps/host/server/index.mjs:13-21](). It exposes a chat streaming HTTP API for real-time interaction [apps/host/server/index.mjs:51-64]().

For details, see [Agent Bridge and Harness Integration](#2.2).
Sources: `apps/host/server/index.mjs:13-21`, `apps/host/server/index.mjs:51-64`

---

## 2.3. Host Web UI (React)

The React-based frontend (`apps/host/src`) provides screens for Chat, ModelRun, Monitor, Serving, Setup, and Skills. Reusable components include `NativeModels`, `NativeTune`, `GuidedSetup`, `PcFitCard`, and Markdown renderers, backed by synchronization libraries like `native.ts`, polling routines, localization files, and styling frameworks [apps/host/src/components/NativeModels.tsx:1-38]().

For details, see [Host Web UI (React)](#2.3).
Sources: `apps/host/src/components/NativeModels.tsx:1-38`, `apps/host/src/lib/native.ts:1-25`

---

## 2.4. Monitoring, Telemetry and Storage

The host server implements monitoring dashboards, system telemetry collectors, device sensor probes, polling loops for Windows environments, serving performance metrics, state persistence via `store.mjs`, model directory managers, and local port-sharing mechanisms [apps/host/server/index.mjs:33-50]().

For details, see [Monitoring, Telemetry and Storage](#2.4).
Sources: `apps/host/server/index.mjs:33-50`

---

## 2.5. Desktop Shell, Packaging and Updates

The `apps/desktop` directory contains the Tauri and Rust desktop shell (`main.rs`, `updater.rs`, `supervisor.rs`), build configurations for NSIS installers, DMG packages, macOS code-signing utilities, and host-side bundled engine update workflows [apps/host/server/index.mjs:65-75]().

For details, see [Desktop Shell, Packaging and Updates](#2.5).
Sources: `apps/host/server/index.mjs:65-75`

---

```mermaid
title "Request and Event Flow Entity Map"
graph TD
  ReactUI["NativeModels.tsx"] -->|"HTTP /api/native"| ExpressServer["index.mjs"]
  ExpressServer -->|"JSON-RPC"| NativeCtl["native-control.mjs"]
  ExpressServer -->|"Harness RPC"| AgentB["agent-bridge.mjs"]
  AgentB -->|"NDJSON Stream and Events"| ReactUI
```
Sources: `apps/host/server/index.mjs:1-50`, `apps/host/server/native-control.mjs:1-35`, `apps/host/src/components/NativeModels.tsx:20-30`

---

