<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/playwright · page 5 Developer Tools · fetched 2026-11-19 -->

# Developer Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/browsers.md](docs/src/browsers.md)
- [docs/src/codegen-intro.md](docs/src/codegen-intro.md)
- [docs/src/codegen.md](docs/src/codegen.md)
- [docs/src/debug.md](docs/src/debug.md)
- [docs/src/getting-started-vscode-js.md](docs/src/getting-started-vscode-js.md)
- [packages/playwright-core/src/server/trace/viewer/traceViewer.ts](packages/playwright-core/src/server/trace/viewer/traceViewer.ts)
- [packages/playwright/src/isomorphic/testServerConnection.ts](packages/playwright/src/isomorphic/testServerConnection.ts)
- [packages/playwright/src/isomorphic/testServerInterface.ts](packages/playwright/src/isomorphic/testServerInterface.ts)
- [packages/playwright/src/runner/testServer.ts](packages/playwright/src/runner/testServer.ts)
- [packages/trace-viewer/src/sw/main.ts](packages/trace-viewer/src/sw/main.ts)
- [packages/trace-viewer/src/ui/sourceTab.tsx](packages/trace-viewer/src/ui/sourceTab.tsx)
- [packages/trace-viewer/src/ui/timeline.css](packages/trace-viewer/src/ui/timeline.css)
- [packages/trace-viewer/src/ui/timeline.tsx](packages/trace-viewer/src/ui/timeline.tsx)
- [packages/trace-viewer/src/ui/uiModeTraceView.tsx](packages/trace-viewer/src/ui/uiModeTraceView.tsx)
- [packages/trace-viewer/src/ui/uiModeView.tsx](packages/trace-viewer/src/ui/uiModeView.tsx)
- [packages/trace-viewer/src/ui/workbench.tsx](packages/trace-viewer/src/ui/workbench.tsx)
- [packages/trace-viewer/src/ui/workbenchLoader.css](packages/trace-viewer/src/ui/workbenchLoader.css)
- [packages/trace-viewer/src/ui/workbenchLoader.tsx](packages/trace-viewer/src/ui/workbenchLoader.tsx)
- [packages/trace-viewer/src/vite-env.d.ts](packages/trace-viewer/src/vite-env.d.ts)

</details>



Playwright provides a comprehensive suite of developer tools to assist developers in debugging, analyzing, and interacting with tests throughout the development process. These tools enable interactive test generation by recording browser actions, inspect test execution live, explore detailed trace analysis post-run, and manage test execution via a powerful UI. 

This page introduces Playwright’s interactive developer tooling at a high level and links to detailed child pages dedicated to each tool.

## Overview

Playwright’s developer tools include:

1. **Inspector/Recorder** — An interactive debugging window linked to a `BrowserContext`. It records user interactions in the browser and automatically generates corresponding Playwright test code in multiple supported languages. It enables stepping through test scripts, live locator picking, and editing during test execution. Activated via the `--debug` CLI flag, the `PWDEBUG=1` environment variable, or programmatic `page.pause()` calls.  
   For detailed documentation, see [Recorder and Code Generation](#5.1).

2. **UI Mode** — A browser-based interactive test runner launched with `npx playwright test --ui`. It provides a tree view of test files and cases, advanced filtering by test status and tags, and live previews of traces with time-travel capabilities. UI Mode facilitates iterative test development with integrated trace data, DOM snapshots, and source navigation.  
   For further information, see [UI Mode](#5.2).

3. **Trace Viewer** — A standalone diagnostic tool for analyzing recorded Playwright trace archives (`trace.zip`). It renders the full test execution timeline, including network requests, console logs, errors, and interactive DOM snapshots, allowing deep root-cause analysis especially useful in CI environments.  
   Launched via `npx playwright show-trace` or browsed online.  
   For exhaustive details, see [Trace Viewer](#5.3).

4. **Playwright CLI and Dashboard** — The CLI provides a unified command interface for running tests, controlling browsers, managing traces, and invoking developer tools. The background daemon multiplexes multiple clients for session management. The Dashboard web app presents a live, session-oriented UI for managing browser sessions and traces.  
   See [Playwright CLI, Daemon and Dashboard](#5.4) for architectural and usage details.

5. **Shared Web UI Components** — A shared React component library used by Recorder, UI Mode, Trace Viewer, and Dashboard. It supplies UI building blocks such as `TreeView`, `TabbedPane`, `SplitView`, and UI wrappers around editors and terminals, ensuring consistency and accessibility across developer tools.  
   Documented in [Shared Web UI Components](#5.5).

---

### Developer Tools Architecture

The following diagram maps user entry points through server-side logic to frontend UI systems:

```mermaid
graph LR
    subgraph "Entry_Points"
        PWDEBUG["--debug / PWDEBUG=1<br/>page.pause()"]
        UI["npx playwright test --ui"]
        SHOWTRACE["npx playwright show-trace"]
    end

    subgraph "Server_Side_Logic"
        Recorder["Recorder<br/>(playwright-core/src/server/recorder.ts)"]
        RecorderApp["RecorderApp<br/>(playwright-core/src/server/recorder/recorderApp.ts)"]
        TestServer["TestServerDispatcher<br/>(playwright/src/runner/testServer.ts)"]
        TraceServer["TraceViewerServer<br/>(playwright-core/src/server/trace/viewer/traceViewer.ts)"]
    end

    subgraph "Frontend_UI"
        RecorderUI["Recorder React UI<br/>(recorder/src/recorder.tsx)"]
        UIMode["UIModeView<br/>(trace-viewer/src/ui/uiModeView.tsx)"]
        Workbench["Workbench<br/>(trace-viewer/src/ui/workbench.tsx)"]
    end

    PWDEBUG --> Recorder
    Recorder --> RecorderApp
    RecorderApp --> RecorderUI
    UI --> TestServer
    TestServer --> TraceServer
    TraceServer --> UIMode
    SHOWTRACE --> TraceServer
    TraceServer --> Workbench
```

This architecture shows how enabling debugging (e.g., `PWDEBUG=1`) connects the user through server components to the interactive Inspector UI; how UI Mode leverages the TestServerDispatcher coupled with the TraceViewerServer for live test iteration; and how Trace Viewer accesses the TraceViewerServer for standalone trace analysis.

**Sources:**  
[packages/playwright-core/src/server/recorder.ts:76-118](), [packages/playwright-core/src/server/recorder/recorderApp.ts:49-66](),  
[packages/playwright/src/runner/testServer.ts:113-135](), [packages/playwright-core/src/server/trace/viewer/traceViewer.ts:90-124](),  
[packages/trace-viewer/src/ui/uiModeView.tsx:97-129](), [packages/trace-viewer/src/ui/workbench.tsx:67-75]()

---

## Inspector and Recorder

Playwright’s **Inspector and Recorder** system enables interactive test generation and debugging:

- The **Inspector** is a debugging window attached to a running `BrowserContext` that allows stepping through test commands, live editing of locators, and pausing/resuming test execution.
- The **Recorder** tracks user interactions in the browser and translates them into resilient Playwright test code, supporting multiple programming languages.
- Key components include the `Recorder` class managing event capture and processing, `RecorderApp` coordinating UI and code generation, and `DebugController` handling multiple debug sessions.
- It injects scripts into test pages to listen for DOM events and user actions actively; the captured actions are displayed and can be edited in the inspector UI.
- The Recorder and Inspector activate when tests are run with debugging flags or when `page.pause()` is invoked.

This tool is essential to quickly create tests without manual scripting and to troubleshoot locator or action issues live.

For an in-depth technical guide, visit [Recorder and Code Generation](#5.1).

**Sources:**  
[packages/playwright-core/src/server/recorder.ts:76-160](), [packages/playwright-core/src/server/recorder/recorderApp.ts:135-175](),  
[packages/recorder/src/recorder.tsx:37-101](), [packages/playwright-core/src/server/debugController.ts:30-50]()

---

## UI Mode

**UI Mode** offers a rich, browser-based interface for iterative test development and execution:

- Launched via `npx playwright test --ui`, it runs a local server exposing a React frontend (`UIModeView`) that connects to the Playwright test backend (`TestServerDispatcher`).
- Displays a navigable test tree with files and test cases, featuring filters by status (passed, failed, skipped), tags, and projects.
- Supports running individual tests or full suites with configurable concurrency and updates the UI with test progress in real time.
- Provides integrated trace previews with time-travel, displaying DOM snapshots, action call details, console and network logs.
- Allows DOM element locator picking directly in the snapshots, facilitating test refinement.
- UI components also include detailed tabs for call stack, errors, attachments, and logs.
- Supports pop-out windows for DOM snapshots and integration with browser DevTools for inspection.

This environment promotes quick feedback during test writing, debugging, and visual inspection of test results.

See [UI Mode](#5.2) for comprehensive component and protocol details.

**Sources:**  
[packages/playwright/src/runner/testServer.ts:113-157](), [packages/trace-viewer/src/ui/uiModeView.tsx:37-129](), [packages/playwright/src/runner/testServer.ts:62-70]()

---

## Trace Viewer

The **Trace Viewer** is a powerful UI for post-run analysis of detailed Playwright traces:

- It visualizes the entire timeline of test execution, with breakdowns of browser events and user actions.
- Renders DOM snapshots before and after each action with interactive highlighting and locator picking.
- Shows detailed network requests and responses, console logs, errors, and other diagnostic data to assist root-cause analysis.
- Features fully-fledged tabs including `ActionList`, `Timeline`, `SnapshotTabsView`, `SourceTab`, `CallTab`, `ErrorsTab`, and `AttachmentsTab`.
- Runs as a dedicated Electron or browser-based app served by the `TraceViewerServer` Node.js HTTP server.
- The server handles requests for trace files, synthesizes JSON views of trace archives, and serves static frontend resources.
- Often used in CI to diagnose flaky failures or verify test outcomes visually.

You can launch the Trace Viewer with:

```bash
npx playwright show-trace path/to/trace.zip
```

or upload traces at [trace.playwright.dev](https://trace.playwright.dev).

For full technical insight, see [Trace Viewer](#5.3).

**Sources:**  
[packages/playwright-core/src/server/trace/viewer/traceViewer.ts:90-124](), [packages/trace-viewer/src/ui/workbench.tsx:67-93](), [packages/trace-viewer/src/ui/snapshotTab.tsx:45-104]()

---

## Playwright CLI, Daemon and Dashboard

Playwright’s CLI and background daemon system enables command-oriented control over tests and development tooling:

- The **Playwright CLI** (`@playwright/cli`) manages commands for running tests, controlling browsers, recording traces, and launching developer tools.
- The **CLI daemon** runs as a background process managing browser sessions, multiplexing clients to share resources effectively.
- The **Dashboard** is a browser-based web app served by the daemon to present active sessions, browse open pages, and navigate traces in an integrated environment.
- Terminal output formatting and trace command line functionality ensure consistent user experience.
- This infrastructure supports seamless developer workflows linking local development and automated CI runs.

Refer to [Playwright CLI, Daemon and Dashboard](#5.4) for architectural specifics.

---

## Shared Web UI Components

Developer tools share a common React component library (`packages/web`):

- Provides UI primitives like `TreeView`, `ListView`, `TabbedPane`, `SplitView` for building consistent user interfaces.
- Includes wrappers around popular editors and terminals such as `CodeMirror` for code display/editing and `xterm` for terminal emulation.
- Supports theming, accessibility, and ansi terminal sequence rendering via `ansi2html`.
- Used across Trace Viewer, UI Mode, Recorder, Dashboard, and HTML Reporter to maintain UI consistency and reuse.

See [Shared Web UI Components](#5.5) for detailed component documentation and usage.

---

## Developer Tools Summary

| Tool                      | Frontend UI Component                 | Backend / Server-Side Component                           | Purpose                                              |
|---------------------------|-------------------------------------|----------------------------------------------------------|------------------------------------------------------|
| Inspector / Recorder       | `Recorder` ([recorder.tsx])         | `Recorder` ([recorder.ts])                                | Interactive debugging and test code generation        |
| UI Mode                   | `UIModeView` ([uiModeView.tsx])    | `TestServerDispatcher` ([testServer.ts])                  | Live test running and incremental development         |
| Trace Viewer              | `Workbench` ([workbench.tsx])       | `TraceViewerServer` ([traceViewer.ts])                    | Post-run trace visualization and diagnostics           |
| Playwright CLI & Dashboard| CLI/Daemon + Dashboard Web UI       | CLI client + CLI daemon (packages/cli)                     | Command-line control and live session dashboard         |
| Shared Web UI Components  | React component library (packages/web) | N/A                                                      | UI primitives shared by all developer tools             |

---

By integrating these developer tools, Playwright streamlines the testing development lifecycle — from recording and debugging tests to viewing detailed traces and managing test execution — enabling efficient and effective test creation and maintenance.

For full technical details and step-by-step developer documentation for each tool, see the dedicated child pages:

- [Recorder and Code Generation](#5.1)  
- [UI Mode](#5.2)  
- [Trace Viewer](#5.3)  
- [Playwright CLI, Daemon and Dashboard](#5.4)  
- [Shared Web UI Components](#5.5)

---

**Sources:**  
- [packages/playwright-core/src/server/recorder.ts:76-160]()  
- [packages/playwright-core/src/server/recorder/recorderApp.ts:49-84]()  
- [packages/recorder/src/recorder.tsx:37-101]()  
- [packages/playwright-core/src/server/debugController.ts:30-50]()  
- [packages/playwright/src/runner/testServer.ts:113-157]()  
- [packages/trace-viewer/src/ui/uiModeView.tsx:37-129]()  
- [packages/playwright-core/src/server/trace/viewer/traceViewer.ts:90-124]()  
- [packages/trace-viewer/src/ui/workbench.tsx:67-93]()  
- [packages/trace-viewer/src/ui/snapshotTab.tsx:45-104]()

---

