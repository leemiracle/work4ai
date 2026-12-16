<!-- source: DeepWiki mcp.deepwiki.com · repo getagentseal/codeburn · extra page Main Process and CLI Bridge · fetched 2026-11-19 -->

# Main Process and CLI Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/electron/cli-win32-tree-kill.test.ts](app/electron/cli-win32-tree-kill.test.ts)
- [app/electron/cli.test.ts](app/electron/cli.test.ts)
- [app/electron/cli.ts](app/electron/cli.ts)
- [app/electron/menubar.test.ts](app/electron/menubar.test.ts)
- [app/electron/menubar.ts](app/electron/menubar.ts)
- [app/electron/quota/claude.test.ts](app/electron/quota/claude.test.ts)
- [app/electron/quota/claude.ts](app/electron/quota/claude.ts)
- [app/electron/quota/codex-refresh.test.ts](app/electron/quota/codex-refresh.test.ts)
- [app/electron/quota/codex.test.ts](app/electron/quota/codex.test.ts)
- [app/electron/quota/codex.ts](app/electron/quota/codex.ts)
- [app/electron/quota/index.test.ts](app/electron/quota/index.test.ts)
- [app/electron/quota/index.ts](app/electron/quota/index.ts)
- [app/electron/quota/kimi.test.ts](app/electron/quota/kimi.test.ts)
- [app/electron/quota/kimi.ts](app/electron/quota/kimi.ts)
- [app/electron/quota/security.test.ts](app/electron/quota/security.test.ts)
- [app/electron/quota/security.ts](app/electron/quota/security.ts)
- [app/electron/quota/types.ts](app/electron/quota/types.ts)
- [app/electron/telemetry.test.ts](app/electron/telemetry.test.ts)
- [app/electron/telemetry.ts](app/electron/telemetry.ts)
- [app/electron/tray-settings-lock.test.ts](app/electron/tray-settings-lock.test.ts)
- [app/electron/tray-settings.test.ts](app/electron/tray-settings.test.ts)
- [app/electron/tray-settings.ts](app/electron/tray-settings.ts)
- [app/renderer/components/ConnectAffordance.tsx](app/renderer/components/ConnectAffordance.tsx)
- [app/renderer/lib/providers.ts](app/renderer/lib/providers.ts)
- [app/scripts/tray-settings-xproc-worker.ts](app/scripts/tray-settings-xproc-worker.ts)
- [mac/Tests/CodeBurnMenubarTests/CodexQuotaSummaryTests.swift](mac/Tests/CodeBurnMenubarTests/CodexQuotaSummaryTests.swift)
- [src/serve.ts](src/serve.ts)
- [tests/serve-progressive-hydration.test.ts](tests/serve-progressive-hydration.test.ts)
- [tests/serve-stdio.test.ts](tests/serve-stdio.test.ts)
- [tests/surface-hydration.test.ts](tests/surface-hydration.test.ts)
- [windows/src-tauri/src/settings.rs](windows/src-tauri/src/settings.rs)

</details>



The main process and CLI bridge form the foundational architecture of the CodeBurn Electron desktop application (`app/electron/`). This subsystem is responsible for discovering, spawning, and communicating with the resident `codeburn` CLI or bundled executable, managing IPC routing via `createBridgeHandlers`, multiplexing heavy query parsing through a progress channel (`CODEBURN_PROGRESS`), synchronizing Windows tray/menubar lifecycle and companion settings, executing atomic preference locking across processes (`tray-settings.ts`), and managing opt-in regional telemetry.

---

## 1. CLI Spawning, Resolution, and Concurrency Scheduling

The desktop application interacts with the CodeBurn engine through programmatic child-process spawns managed by `app/electron/cli.ts`. Depending on whether the app runs in development mode or a packaged binary distribution, `resolveCodeburnPath()` and `resolveTarget()` determine whether to invoke an external standalone executable, a repository build (`dist/cli.js`), or a bundled copy running via Electron's `ELECTRON_RUN_AS_NODE` (`[app/electron/cli.ts:20-27]()`).

Spawning is governed by a strict concurrency scheduler (`MAX_CONCURRENT_CLI = 2`) that segregates work into two priority queues: `interactive` tasks (user-initiated clicks, settings mutations, and visible polls) and `background` tasks (speculative overview prefetches) (`[app/electron/cli.ts:16-18](), [app/electron/cli.ts:91-108]()`). Interactive requests preempt background warms immediately upon slot availability.

```mermaid
graph TD
    subgraph "Natural Language Space: CLI Spawning Request"
      Req["User Click / Panel Poll"]
    end
    subgraph "Code Entity Space: app/electron/cli.ts"
      Resolve["resolveCodeburnPath()"] --> Target["resolveTarget()"]
      Target --> Sch["Concurrency Scheduler (MAX_CONCURRENT = 2)"]
      Sch --> IQ["interactiveQueue"]
      Sch --> BQ["backgroundQueue"]
      IQ --> Spawn["spawnCli() / spawnCliAction()"]
      BQ --> Spawn
      Spawn --> Child["ChildProcess (stdio: pipe)"]
    end
    Req --> Resolve

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: CLI Spawning and Concurrency Resolution Flow.*

Sources: `[app/electron/cli.ts:1-145](), [app/electron/cli.test.ts:123-150]()`

---

## 2. IPC Routing and the Progress Channel

Main-to-renderer communication operates via `createBridgeHandlers`, which wires Electron IPC channels to underlying CLI actions. For long-running operations like cold-cache ingestion or heavy session parsing, the CLI emits heartbeat lines prefixed with `CODEBURN_PROGRESS` (`[app/electron/cli.ts:61-65](), [app/electron/cli.ts:85-86]()`). 

The `spawnCli` runner watches stdout/stderr streams for `PROGRESS_LINE_PREFIX`, parsing JSON payloads representing parser stage progress (e.g., provider scan phases, generation epoch checks) and forwarding them to the renderer via IPC without blocking the primary command output channel (`[app/electron/cli.test.ts:64-78]()`).

```mermaid
graph TD
    subgraph "Natural Language Space: IPC Bridge & Progress"
      Client["Renderer UI Component"]
    end
    subgraph "Code Entity Space: app/electron/cli.ts"
      CBH["createBridgeHandlers()"] --> Spawn["spawnCli()"]
      Spawn --> Out["Stdout / Stderr Stream"]
      Out --> Check{"Matches PROGRESS_LINE_PREFIX?"}
      Check -- Yes --> Emit["Forward Progress Payload via IPC"]
      Check -- No --> Accum["Accumulate Output Buffer"]
    end
    Client --> CBH
    Emit --> Client

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: IPC Routing and Progress Channel Multiplexing.*

Sources: `[app/electron/cli.ts:1-145](), [app/electron/cli.test.ts:64-78]()`

---

## 3. Menubar / Tray Integration & Preferences Locking

On Windows and macOS, CodeBurn coordinates a native tray/menubar companion app (`windows/` Tauri binary or Swift menubar app). In the Electron desktop app, `app/electron/menubar.ts` and `app/electron/tray-settings.ts` manage MSI staged installations (`STAGED_MSI_FLAG`), launch-at-login registry keys, and companion settings file synchronization (`windows-settings.json`, `windows-dock.json`) (`[app/electron/menubar.ts:40-75]()`).

To prevent race conditions between the Electron desktop app and the Rust tray binary reading and writing shared preference files simultaneously, a cross-process file-locking protocol is implemented in `app/electron/tray-settings.ts` and mirrored in `windows/src-tauri/src/settings.rs` (`[windows/src-tauri/src/settings.rs:44-87](), [app/electron/tray-settings.ts:104-129]()`).

```mermaid
graph TD
    subgraph "Natural Language Space: Cross-Process Preference Sync"
      Mut["Desktop App or Tray App Settings Mutation"]
    end
    subgraph "Code Entity Space: tray-settings.ts & settings.rs"
      Lock["Acquire .<stem>.lock (Exclusive 'wx')"] --> CheckAlive{"Holder PID Alive & Fresh?"}
      CheckAlive -- "Stale / Dead" --> Reclaim["Reclaim via .takeover arbiter"]
      CheckAlive -- "Active" --> Poll["Poll until WAIT_BUDGET runs out"]
      Reclaim --> Write["writeFileAtomic() + renameOnto()"]
      Write --> Rel["Guard Drop: Release Lock & Unlink"]
    end
    Mut --> Lock

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 3: Cross-Process Preferences Locking Protocol.*

Sources: `[app/electron/menubar.ts:28-130](), [app/electron/tray-settings.ts:44-129](), [windows/src-tauri/src/settings.rs:44-121]()`

---

## 4. Telemetry Subsystem

The telemetry module (`app/electron/telemetry.ts`) records opt-in usage events, app opens, and aggregated feature metrics (`[app/electron/telemetry.test.ts:21-36]()`). It enforces regional privacy defaults through `defaultEnabledFor()`, which automatically disables telemetry for EU, EEA, UK, and CH regions while defaulting to enabled elsewhere (`[app/electron/telemetry.test.ts:38-44]()`).

Key security and privacy guarantees enforced by `Telemetry`:
- **Gating**: No events transmit until onboarding completion (`[app/electron/telemetry.test.ts:54-60]()`).
- **Sanitization**: Unknown event names are dropped, and properties are strictly typed, truncated, or scrubbed (`[app/electron/telemetry.test.ts:107-129]()`).
- **Install ID Rotation**: Opting out immediately rotates the persistent `installId`, unlinking historical telemetry payloads (`[app/electron/telemetry.test.ts:76-83]()`).

Sources: `[app/electron/telemetry.test.ts:1-163]()`

---

