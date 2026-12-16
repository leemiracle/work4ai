<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/playwright · extra page Tracing and Snapshot Capture · fetched 2026-11-19 -->

# Tracing and Snapshot Capture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/api/class-tracing.md](docs/src/api/class-tracing.md)
- [packages/isomorphic/stringUtils.ts](packages/isomorphic/stringUtils.ts)
- [packages/isomorphic/trace/snapshotRenderer.ts](packages/isomorphic/trace/snapshotRenderer.ts)
- [packages/isomorphic/trace/snapshotServer.ts](packages/isomorphic/trace/snapshotServer.ts)
- [packages/isomorphic/trace/snapshotStorage.ts](packages/isomorphic/trace/snapshotStorage.ts)
- [packages/isomorphic/trace/trace.ts](packages/isomorphic/trace/trace.ts)
- [packages/isomorphic/trace/traceUtils.ts](packages/isomorphic/trace/traceUtils.ts)
- [packages/isomorphic/trace/versions/traceV10.ts](packages/isomorphic/trace/versions/traceV10.ts)
- [packages/isomorphic/trace/versions/traceV9.ts](packages/isomorphic/trace/versions/traceV9.ts)
- [packages/playwright-core/src/client/channelOwner.ts](packages/playwright-core/src/client/channelOwner.ts)
- [packages/playwright-core/src/client/clientInstrumentation.ts](packages/playwright-core/src/client/clientInstrumentation.ts)
- [packages/playwright-core/src/client/connection.ts](packages/playwright-core/src/client/connection.ts)
- [packages/playwright-core/src/client/tracing.ts](packages/playwright-core/src/client/tracing.ts)
- [packages/playwright-core/src/server/dispatchers/dispatcher.ts](packages/playwright-core/src/server/dispatchers/dispatcher.ts)
- [packages/playwright-core/src/server/instrumentation.ts](packages/playwright-core/src/server/instrumentation.ts)
- [packages/playwright-core/src/server/progress.ts](packages/playwright-core/src/server/progress.ts)
- [packages/playwright-core/src/server/trace/recorder/tracing.ts](packages/playwright-core/src/server/trace/recorder/tracing.ts)
- [packages/playwright-core/src/tools/backend/emulation.ts](packages/playwright-core/src/tools/backend/emulation.ts)
- [packages/playwright-core/src/tools/backend/tools.ts](packages/playwright-core/src/tools/backend/tools.ts)
- [packages/playwright-core/src/tools/cli-daemon/command.ts](packages/playwright-core/src/tools/cli-daemon/command.ts)
- [packages/playwright-core/src/tools/cli-daemon/helpGenerator.ts](packages/playwright-core/src/tools/cli-daemon/helpGenerator.ts)
- [tests/config/utils.ts](tests/config/utils.ts)
- [tests/library/snapshot-renderer.spec.ts](tests/library/snapshot-renderer.spec.ts)
- [tests/library/tracing.spec.ts](tests/library/tracing.spec.ts)
- [tests/mcp/cli-emulation.spec.ts](tests/mcp/cli-emulation.spec.ts)
- [tests/mcp/cli-help.spec.ts](tests/mcp/cli-help.spec.ts)

</details>



This page documents the server-side tracing and snapshot capture system within Playwright. It covers the implementation details of how Playwright records structured trace events during browser automation, captures DOM and accessibility snapshots, records screenshots and screencast frames, and manages trace event versions. We describe the key classes and modules involved in recording and saving traces, the snapshot capture and streaming mechanism, and how tracing integrates with the test runner to support per-test trace collection.

---

## Overview and Purpose

Tracing in Playwright enables capturing a detailed timeline of browser automation activity, including user actions, network requests, DOM snapshots, accessibility (ARIA) snapshots, screenshots, and video frames. The traces are stored as structured events along with associated resource files (such as screenshots and network responses) and can be later consumed by the Trace Viewer to aid debugging and test analysis.

Key components handle:

- **Recording**: The server-side `Tracing` class orchestrates recording trace events, snapshots, network activity, and manages trace files.
- **Trace Event Model and Versions**: Trace data format is versioned, with Playwright currently at version 10.
- **Snapshot Capture and Streaming**: The `Snapshotter` captures DOM, resource, and accessibility snapshots and streams them via an injected snapshot streamer script into the browser.
- **Replay Support**: `snapshotRenderer` and `snapshotServer` read and render snapshots for trace replay.
- **Test Runner Integration**: Per-test tracing is enabled in the test runner for automatic trace start/stop around test execution.

This page focuses on the **recording side** of tracing: how trace events and snapshots are captured and packaged during a run.

---

## 1. Server-Side Tracing Architecture

### 1.1 The `Tracing` Class

The core server-side tracing logic lives in the `Tracing` class, implemented in:

- File: `packages/playwright-core/src/server/trace/recorder/tracing.ts` [16-170]()

The `Tracing` class is instantiated per `BrowserContext` or `APIRequestContext`. It acts as an instrumentation listener, capturing lifecycle events and API calls, bundling them into a trace format.

#### Key Responsibilities

- **Start and stop trace recording** with options such as:
  - Whether to capture DOM snapshots (`snapshotDom`).
  - Accessibility (ARIA) snapshots (`snapshotAria`).
  - Screenshots for every action (`snapshotScreen`).
  - Video screencasts (`screencast`).
  - Code coverage (`coverage`).
  - Live mode for real-time access (`live`).

- **Manage trace files and directories**:
  - Organizes trace data into chunks to avoid large monolithic files.
  - Maintains sets of referenced resource files for deduplication.
  - Writes trace events and resource blobs into specialized files (e.g., `.trace`, `.network`).

- **Capture snapshots** delegated to the `Snapshotter`.
- **Record network activity and HAR data** with `HarTracer`.
- **Coordinate instrumentation listeners** to capture API calls, screenshots, dialogs, navigation events.
- **Maintain state** of in-progress API calls, groups of actions, and pending HAR entries.
- **Support resuming and resetting snapshotter state** for browser context reuse.

#### Construction and Initialization

When constructed, if tied to a `BrowserContext`, it creates a `Snapshotter` instance and sets up a trace context event with metadata including Playwright version, platform, browser name, and context options.

#### Lifecycle Methods

- `start(progress: Progress, options: TracerOptions)`: Initializes tracing state and begins capturing data.
- `stop(progress: Progress, options)`: Finalizes the trace by closing streams and optionally packaging the trace into a ZIP file.
- `startChunk(options)`, `stopChunk(path)`: Support writing trace data in chunks for performance.
- `resetForReuse(progress)`: Clears snapshotter state, allowing the context to be reused cleanly.

#### Event Capture and Writing

The `Tracing` class implements several interfaces:

- **InstrumentationListener**: Hooks into SDK API calls (`onBeforeCall`, `onAfterCall`), input actions, and pages lifecycle.
- **SnapshotterDelegate**: Receives snapshot blobs and writes them.
- **HarTracerDelegate**: Manages HAR entries and resources.

It writes timestamped trace events with monotonic time for ordering and wall clock time for real time reference.

#### Internal State Overview

The internal `RecordingState` contains:

- Current options and trace file paths.
- Sets of files referenced across chunks (`crossChunkFiles`) and per chunk (`chunkFiles`).
- Flags for recording state and tracking current call IDs.
- Stack for grouping related API calls.

```mermaid
flowchart TD
  Tracing["Tracing (tracing.ts)"]
  Snapshotter["Snapshotter (snapshotter.ts)"]
  HarTracer["HarTracer (harTracer.ts)"]
  SerializedFS["SerializedFS (fileUtils/serializedFS.ts)"]
  Page["Page (instrumentation target)"]
  Screencast["Screencast listeners"]

  Tracing --> Snapshotter
  Tracing --> HarTracer
  Tracing --> SerializedFS
  Tracing --> Screencast
  Tracing --> Page
```

Sources: `packages/playwright-core/src/server/trace/recorder/tracing.ts` [16-170]()

---

### 1.2 Trace Event Model and Versions

Tracing produces line-delimited JSON trace files that capture a variety of event types describing actions and the browser state over time.

#### Event Types Include:

| Event Type          | Description                                              |
|---------------------|----------------------------------------------------------|
| `context-options`   | Metadata about browser context options and environment.  |
| `before`            | Signal start of an API call (e.g., navigation, click).   |
| `input`             | Input events associated with an action.                  |
| `after`             | Signal end of an API call, with results or error info.   |
| `resource-snapshot` | Serialized network resource snapshots (response bodies). |
| `frame-snapshot`    | Serialized frame DOM snapshot capturing page state.      |
| `aria-snapshot`     | Accessibility tree snapshot.                              |
| `screenshot`        | Screenshots captured during tracing.                      |
| `screencast-frame`  | Video screencast frame capture events.                    |

Each event records both **monotonic time** (for event ordering) and **wall clock time** (real-world timestamp).

#### Trace Versioning

The trace format is versioned to allow schema evolution. Playwright currently writes version 10 trace files.

```typescript
const version: trace.VERSION = 10;
```

Backward compatibility and parsing logic accommodates previous versions.

#### Trace Chunking

To improve performance and manage trace sizes, trace data is split into chunks that produce multiple `.trace` and `.network` files per session. This design also supports incremental upload or real-time trace consumption.

Sources: `packages/playwright-core/src/server/trace/recorder/tracing.ts` [16-170]()  
`packages/isomorphic/trace/trace.ts`

---

## 2. Snapshot Capture and Streaming

### 2.1 The `Snapshotter`

The `Snapshotter` class is created and managed by the `Tracing` class to handle snapshot-related data capture.

- Constructed for each `BrowserContext` in `Tracing` ([tracing.ts: 132-133]())
- Implements the `SnapshotterDelegate` interface to receive snapshot blobs from the browser
- Coordinates injection of snapshot streaming script into the browser for incremental data capture.

#### Snapshot Data Types Captured

- **DOM snapshot** of frames, serialized to compact format
- **Network resource snapshots** (html, css, scripts, images)
- **ARIA (accessibility) snapshots** capturing the accessibility tree state
- **Screenshots** (optional per action screen grab)
- **Screencast frames** captured as video frames if enabled

The snapshotter requests data from the browser via an injected **snapshot streamer** client script that observes DOM mutations and streams incremental snapshot blobs to the server.

### 2.2 Injected Snapshot Streamer

The injected snapshot streamer runs inside the browser page context and:

- Collects DOM nodes, attributes, resources incrementally
- Sends snapshot blobs via Playwright's internal channels to the `Snapshotter` on the server
- Enables efficient, incremental snapshotting without blocking user interactions
- Strips out unsafe or irrelevant elements (e.g. `<script>` tags)

This design offloads the expensive work of snapshotting from the server, and compresses data transmitted.

### 2.3 Snapshot Rendering and Server for Replay

On the replay side (read-only), two important modules allow playback and visualization of snapshots:

- **snapshotRenderer**: Transforms serialized snapshots into HTML views with support for safe rendering, incremental DOM reconstruction, and matching closest screenshots.

- **snapshotServer**: HTTP server that serves snapshot resources such as images, scripts, and trace data for the Trace Viewer UI.

Together they enable interactive replay of traces in the browser.

Sources: `packages/isomorphic/trace/snapshotRenderer.ts` and `packages/isomorphic/trace/snapshotServer.ts`

---

## 3. Tracing in the Test Runner

### 3.1 Per-Test Tracing

Playwright Test integrates tracing on a per-test basis by:

- Automatically starting tracing before each test runs.
- Stopping and saving traced data after test completion.
- Emitting trace files named per test, e.g., `trace.zip`.

This isolation helps users analyze failures with exact trace slices.

The system records actions, snapshots, screenshots, and network data relevant only for that particular test run.

### Example from test `tracing.spec.ts`:

```ts
await context.tracing.start({ screenshots: true, snapshots: true });
await page.goto(server.PREFIX + '/frames/frame.html');
await page.click('"Click"');
await context.tracing.stop({ path: testInfo.outputPath('trace.zip') });
```

Test assertions verify that:

- Trace contains expected event types (`frame-snapshot`, `screencast-frame`)
- Resources like stylesheets are archived correctly
- Sensitive data (e.g., passwords, cookies) is not captured in trace

Sources: `tests/library/tracing.spec.ts` [28-149]()

---

## 4. Data Flow and Class Interaction Diagram

```mermaid
flowchart TD
  ClientAPI["BrowserContext.tracing API (client-side)"] -->|calls| TracingServer["Tracing class (server-side)"]
  TracingServer -->|creates| Snapshotter["Snapshotter"]
  TracingServer -->|records| HarTracer["HarTracer (network tracing)"]
  TracingServer -->|subscribes to| Instrumentation["Instrumentation listeners"]
  Snapshotter -->|injects| SnapshotStreamer["Injected snapshot streamer (in browser)"]
  SnapshotStreamer -->|streams| Snapshotter
  TracingServer -->|writes| TraceFiles["Trace event files (.trace, .network, .zip)"]
  TracingServer -->|captures| ScreencastFrames["Screencast frames"]
  TestRunner["@playwright/test runner"] -->|controls| TracingServer
  TraceFiles -->|consumed by| TraceViewer["Trace Viewer UI"]
  TraceViewer -->|uses| SnapshotRenderer["SnapshotRenderer"]
  TraceViewer -->|served by| SnapshotServer["SnapshotServer"]
```

**Legend:**

- `Tracing` class orchestrates trace recording.
- `Snapshotter` handles snapshot data capture.
- `SnapshotStreamer` is client code that sends snapshots to server.
- `HarTracer` collects network HAR data.
- Trace files stored as `.trace`, `.network`, and optional `.zip`.
- Test runner controls tracing lifecycle.
- Trace Viewer loads and renders trace using snapshotRenderer/snapshotServer.

Sources: `tracing.ts`, `tracing.spec.ts`, `snapshotRenderer.ts`, `snapshotServer.ts`

---

## 5. Key Functions and Methods

### Tracing Class Highlights (`tracing.ts`)

| Method                 | Description                                      |
|------------------------|------------------------------------------------|
| `start(progress, options)` | Initializes tracing state and starts recording. |
| `stop(progress, options)`  | Stops recording and packages the trace archive. |
| `startChunk(options)`       | Starts a trace chunk for chunked trace writing. |
| `stopChunk(path)`           | Stops the current chunk, optionally saving to path. |
| `resetForReuse(progress)`   | Resets internal Snapshotter for reuse after context reset. |
| `onBeforeCall(...)`         | Handles API call starts for trace event capture. |
| `onAfterCall(...)`          | Handles API call ends for trace event capture. |
| `onSnapshot(...)`           | Receives DOM/accessibility snapshot blobs.     |

The class also maintains file sets to avoid duplicate resource archival and tracks open API calls and groups.

### Snapshotter

- Injects script into the browser that streams snapshot incremental data.
- Captures DOM tree, attributes, styles, ARIA trees, resource bodies.
- Called by `Tracing` during trace start and actions.
- Reset for context reuse to avoid stale data carryover.

---

## 6. Trace Event Example (Partial)

Below is an illustrative snippet of JSON trace events:

```json
{"type":"context-options","version":10,"wallTime":1650000000,"browserName":"chromium", ...}
{"type":"before","method":"goto","callId":"abc123","startTime":1234}
{"type":"resource-snapshot","snapshot":{"request":{"url":"style.css", ...},"response":{"status":200, "content":{}}}}
{"type":"frame-snapshot","snapshot":{...}}
{"type":"aria-snapshot","snapshot":{...}}
{"type":"screenshot","file":"screenshots/abc123-before.png"}
{"type":"after","method":"goto","callId":"abc123","endTime":1240}
```

- Events indicate API calls (before/after), snapshots of frames and resources, and screenshots.
- Resource snapshots embed network request and response metadata plus bodies.
- Events reference disk files (screenshots, resources) by filename for space efficiency.

---

## 7. Summary of Key Source Files

| Module                          | Role                                               | Main Classes / Concepts         |
|--------------------------------|---------------------------------------------------|--------------------------------|
| `trace/recorder/tracing.ts`    | Server-side trace recording controller             | `Tracing`                      |
| `trace/recorder/snapshotter.ts`| Captures DOM and resource snapshots, streams data | `Snapshotter`, `SnapshotterDelegate` |
| `trace/snapshotRenderer.ts`    | Renders snapshot HTML for trace replay             | `SnapshotRenderer`             |
| `trace/snapshotServer.ts`      | HTTP server for serving snapshots for Trace Viewer | Snapshot HTTP serving          |
| `client/tracing.ts`             | Client tracing API wrapping server calls           | Client `Tracing` class         |
| `tests/library/tracing.spec.ts` | Functional tests covering trace capture and events | Trace capture test cases       |

Sources: Various above, including test coverage in `tests/library/tracing.spec.ts` [28-149]()

---

# Summary

Tracing and snapshot capture are critical developer tooling components in Playwright that provide rich diagnostic data by recording detailed browser automation activity. The server-side `Tracing` class coordinates capture of trace events, DOM and accessibility snapshots, screenshots, and network information, with incremental streaming from the browser via injected snapshotter scripts. The test runner leverages this to enable per-test tracing for systematic debugging. The trace events are versioned and structured to enable efficient storage and playback in the Trace Viewer.

This page has detailed the internal recording architecture, data flow, and key entities involved in Playwright's tracing implementation.

---

# Mermaid Diagrams Recap

### 1. Tracing Class Composition and Collaborators

```mermaid
flowchart TD
  Tracing["Tracing class (packages/playwright-core/src/server/trace/recorder/tracing.ts)"]
  Snapshotter["Snapshotter (trace/recorder/snapshotter.ts)"]
  HarTracer["HarTracer (trace/recorder/harTracer.ts)"]
  SerializedFS["SerializedFS (utils/serializedFS.ts)"]
  Page["Page (instrumentation target)"]
  Screencast["ScreencastRecorder"]

  Tracing --> Snapshotter
  Tracing --> HarTracer
  Tracing --> SerializedFS
  Tracing --> Screencast
  Tracing --> Page
```

### 2. Tracing End-to-End Data Flow from Client API to Trace Viewer

```mermaid
flowchart TD
  ClientAPI["BrowserContext.tracing start/stop (client)"]
  TracingServer["Tracing class (server, tracing.ts)"]
  Snapshotter["Snapshotter (snapshotter.ts)"]
  SnapshotStreamer["Injected snapshot streamer (in-browser script)"]
  FileSystem["Trace files (.trace, .network, .zip)"]
  TraceViewer["Trace Viewer UI"]
  SnapshotRenderer["SnapshotRenderer"]
  SnapshotServer["SnapshotServer"]

  ClientAPI --> TracingServer
  TracingServer --> Snapshotter
  Snapshotter --> SnapshotStreamer
  SnapshotStreamer --> Snapshotter
  TracingServer --> FileSystem
  FileSystem --> TraceViewer
  TraceViewer --> SnapshotRenderer
  TraceViewer --> SnapshotServer
```

---

# Sources

- `packages/playwright-core/src/server/trace/recorder/tracing.ts` [16-170]()
- `tests/library/tracing.spec.ts` [28-149]()
- `packages/playwright-core/src/client/tracing.ts` [27-132]()
- `packages/isomorphic/trace/snapshotRenderer.ts`
- `packages/isomorphic/trace/snapshotServer.ts`
- `packages/playwright-core/src/server/instrumentation.ts`

---

