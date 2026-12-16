<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/tui-test · page 10 Glossary · fetched 2026-11-22 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [crates/tui-test/src/api.rs](crates/tui-test/src/api.rs)
- [crates/tui-test/src/engine.rs](crates/tui-test/src/engine.rs)
- [references/cli.md](references/cli.md)
- [references/javascript.md](references/javascript.md)
- [references/python.md](references/python.md)

</details>



## Purpose and Scope
This page defines codebase-specific terms, abbreviations, and domain concepts used within `tui-test`. It serves as a technical reference for onboarding engineers to understand how high-level terminal concepts map to specific implementation details in the Rust core library, FFI boundary, CLI, and client bindings.

Sources: [README.md:1-3](), [crates/tui-test/src/engine.rs:1-6]()

---

## Core Domain Terms

### Session / TerminalSession
A **Session** (`TerminalSession`) represents an active terminal instance wrapping a pseudo-terminal (PTY) and a terminal emulator grid state. Sessions handle input injection, resizing, process lifecycle management, and capture.
*   **Implementation**: Defined in `crates/tui-test/src/session.rs` and driven by the in-process `Engine` [crates/tui-test/src/engine.rs:44-60]().
*   **Lifecycle**: Created via open/run operations and terminated via `close()` [README.md:111-125]().

### Engine
The **Engine** (`Engine`) is the reusable in-process execution runtime that manages session locks, operation histories, tracing state, recording, and thread synchronization across asynchronous or synchronous API calls.
*   **Implementation**: Defined as `Engine` in [crates/tui-test/src/engine.rs:44-60]().

### Locator
A **Locator** (`LocatorQuery`, `LocatorSelector`) is a query abstraction used to find, inspect, expect, click, or highlight text, styles, or hyperlinks within the terminal grid, supporting directional anchors (e.g., `after`, `before`) and match selections (`any`, `unique`, `first`, `last`, `nth`) [README.md:201-212]().
*   **Implementation**: Located in `crates/tui-test/src/terminal/locator.rs`.

### Backend
The **Backend** refers to the pluggable terminal emulator backends supported by the engine (such as Alacritty, Ghostty, Rio, and xterm.js) which share a common grid and cell abstraction (`EmuCell`) [crates/tui-test/src/api.rs:79-79]().
*   **Implementation**: Defined in `crates/tui-test/src/terminal/backend.rs` and `crates/tui-test/src/terminal/emu.rs`.

### Viewport and Native History
The **Viewport** manages the visible window over the terminal buffer and its scrollback history. It tracks scroll offsets above the live screen [references/cli.md:79-84]().
*   **Implementation**: Managed via viewport operations and terminal history limits configured in `OpenOptions` [crates/tui-test/src/api.rs:78-97]().

### Asciicast
An **Asciicast** is the v2 JSON-based recording format (`.cast`) used to capture terminal sessions, including output byte streams and resize events, compatible with external players like `asciinema`.
*   **Implementation**: Handled by the recording pipeline in `crates/tui-test/src/diagnostics/`.

### Seed State
The initial setup parameters, environment variables, working directory, and terminal dimensions provided when opening or restarting a session.
*   **Implementation**: Captured in `OpenOptions` and `RunOptions` [crates/tui-test/src/api.rs:78-139]().

### Generation Lock
A concurrency primitive (`generation lock` / `interrupt_generation`) used to track and cancel stale or interrupted operations when sessions are restarted, resized, or explicitly interrupted.
*   **Implementation**: Managed via atomic generation counters in `Engine` [crates/tui-test/src/engine.rs:52-53]().

### Trace Mode
An observability setting (`off`, `on`, `on-failure`) that controls when execution timelines (`timeline.json`), markdown summaries (`trace.md`), and raw structured data (`trace.json`) are generated.
*   **Implementation**: Configured via `TraceOptions` and managed in `Engine` [crates/tui-test/src/engine.rs:57-57]().

### Failure Artifact
Structured diagnostic outputs generated upon assertion or operation failures, including text reports, HTML summaries, screenshots, and automatic recordings.
*   **Implementation**: Handled by failure observation structures in `crates/tui-test/src/diagnostics/` [crates/tui-test/src/engine.rs:23-30]().

### Profile
A collection of terminal styling, color palettes, and rendering settings resolved from configuration files or defaults.
*   **Implementation**: Defined as `Profile` in `crates/tui-test/src/profile.rs` and referenced in `OpenOptions` [crates/tui-test/src/api.rs:85-85]().

### FFI Task Handle
A cross-language abstraction (`tui-test-ffi`) representing asynchronous or synchronous tasks executed across the C ABI boundary for Python, JavaScript, and Go bindings.
*   **Implementation**: Defined in the `tui-test-ffi` crate.

### Bindgen Boundary
The code generation boundary and toolset (`tools/bindgen`) that emits header files (`tui_test.h`) and generated Rust FFI modules (`*_generated.rs`) to keep multi-language bindings synchronized.
*   **Implementation**: Maintained under the tools and FFI directory structures.

### Ephemeral Session
A temporary, self-contained terminal session automatically cleaned up after test execution completes (e.g. `TuiTest.ephemeral()`) [README.md:81-81]().
*   **Implementation**: Provided across Python, JavaScript, and Go client libraries.

Sources: [README.md:81-125](), [references/cli.md:79-84](), [crates/tui-test/src/api.rs:78-139](), [crates/tui-test/src/engine.rs:44-60]()

---

## Architecture Diagrams

### From Natural Language to Engine and Session Entities
This diagram bridges user-facing session concepts to the specific structs and enums that implement them in the Rust core library.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction[""Run Program or Open Session""
        ]
        EphemeralTerm[""Ephemeral Terminal Instance""
        ]
    end

    subgraph "Code Entity Space"
        UserAction -->|Configures| OpenOpts["api::OpenOptions"]
        OpenOpts -->|Spawns| EngineStruct["engine::Engine"]
        EngineStruct -->|Manages| TermSession["session::Session"]
        EphemeralTerm -->|Wraps| EngineStruct
        TermSession -->|Allocates| PtyLayer["terminal::pty::Pty"]
        TermSession -->|Maintains| TermState["session::TermState"]
    end
```
Sources: [README.md:81-125](), [crates/tui-test/src/api.rs:78-97](), [crates/tui-test/src/engine.rs:44-50]()

### From Natural Language to Locator and Diagnostics Entities
This diagram connects query expressions and diagnostics reporting to their underlying code entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        FindText[""Find Text with Locator""
        ]
        CaptureFailure[""Capture Failure Artifacts""
        ]
    end

    subgraph "Code Entity Space"
        FindText -->|Builds| LocatorQuery["api::LocatorQuery"]
        LocatorQuery -->|Evaluates| LocatorEngine["terminal::locator"]
        LocatorEngine -->|Queries| EmuGrid["terminal::cell::EmuCell"]
        CaptureFailure -->|Triggers| FailureObs["diagnostics::FailureObservation"]
        FailureObs -->|Writes| TraceState["engine::TraceState"]
    end
```
Sources: [crates/tui-test/src/api.rs:8-14](), [crates/tui-test/src/engine.rs:23-30](), [crates/tui-test/src/terminal/locator.rs:1-5]()

---

## Technical Glossary Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Asciicast** | v2 JSON session recording format (`.cast`). | [crates/tui-test/src/diagnostics/]() |
| **Backend** | Pluggable terminal emulator implementations (Alacritty, Ghostty, etc.). | [crates/tui-test/src/terminal/backend.rs:1-20]() |
| **Bindgen Boundary** | C ABI generation tool and header emitters. | [crates/tui-test-ffi/]() |
| **Cell (`EmuCell`)** | A single character grid position with styling and attributes. | [crates/tui-test/src/terminal/cell.rs:1-30]() |
| **Engine** | In-process terminal execution runtime managing concurrency and state. | [crates/tui-test/src/engine.rs:44-60]() |
| **Ephemeral Session** | Automatically cleaned up temporary session context. | [README.md:81-81]() |
| **Failure Artifact** | Structured reports, logs, and recordings generated on test failure. | [crates/tui-test/src/diagnostics/MOD.rs]() |
| **FFI Task Handle** | Cross-language task handle for C ABI interop. | [crates/tui-test-ffi/]() |
| **Generation Lock** | Atomic counter tracking operation validity and cancellation. | [crates/tui-test/src/engine.rs:52-53]() |
| **Locator** | Query mechanism for matching text, styles, and links on the screen. | [crates/tui-test/src/terminal/locator.rs:1-15]() |
| **Profile** | Resolved terminal color palette and rendering settings. | [crates/tui-test/src/profile.rs:1-20]() |
| **Session (`TerminalSession`)** | Instance combining PTY, emulator grid, and recorder. | [crates/tui-test/src/session.rs:1-35]() |
| **Trace Mode** | Observability level controlling timeline and trace output generation. | [crates/tui-test/src/diagnostics/MOD.rs]() |
| **Viewport** | Scrollback window offset over the active terminal buffer. | [crates/tui-test/src/session.rs:20-40]() |

Sources: [README.md:81-81](), [crates/tui-test/src/engine.rs:44-60](), [crates/tui-test/src/session.rs:1-40](), [crates/tui-test/src/terminal/backend.rs:1-20](), [crates/tui-test/src/terminal/cell.rs:1-30](), [crates/tui-test/src/terminal/locator.rs:1-15](), [crates/tui-test/src/profile.rs:1-20]()