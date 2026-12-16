<!-- source: DeepWiki mcp.deepwiki.com · repo xai-org/grok-build · page 9 Testing Infrastructure · fetched 2026-11-19 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)

</details>



The Grok Build codebase employs a comprehensive and layered testing strategy designed to validate the robustness of the terminal user interface (TUI), the agentic shell, the inference protocol implementations, and associated subsystems. This infrastructure spans from precise unit tests for individual modules to elaborate pseudo-terminal (PTY) based end-to-end tests that emulate real user terminal interactions.

## Testing Layers

The testing framework is organized into several focused tiers, each addressing different aspects and layers of the system:

| Layer                   | Crate / Location                                 | Purpose                                                                                           |
|-------------------------|-------------------------------------------------|-------------------------------------------------------------------------------------------------|
| **PTY End-to-End (E2E)**| `crates/codegen/xai-grok-pager/tests/pty_e2e/` | Simulates terminal input/output flows to exhaustively test the complete TUI and Agent lifecycle. [crates/codegen/xai-grok-pager/tests/pty_e2e_smoke.rs:1-3]()|
| **Multi-Client Leader**  | `crates/codegen/xai-grok-pager/tests/leader_pty_e2e/` | Validates shared session and synchronization logic across multiple PTY clients.                  |
| **Integration Tests**    | `crates/codegen/xai-grok-shell/tests/`          | Tests ACP (Agent Client Protocol) implementations and communication via mock SSE servers.       |
| **Unit Tests**           | Distributed in various `src/` directories        | Verifies isolated logic units such as UI event routing ([PromptWidget](crates/codegen/xai-grok-pager/src/views/prompt_widget/mod.rs:62-70)()) or dispatch handlers ([dispatch tests](crates/codegen/xai-grok-pager/src/app/dispatch/tests/mod.rs:1-19)()). |
| **Benchmarks**           | `crates/codegen/xai-grok-shell/benches/`         | Performance measurement on session loading and conversation compaction.                          |

This stratification facilitates focused test coverage from micro-level component correctness to holistic functional validation.

**Sources:**  
[crates/codegen/xai-grok-pager/tests/pty_e2e_smoke.rs:1-69](), [crates/codegen/xai-grok-pager/src/app/dispatch/tests/mod.rs:1-57](), [crates/codegen/xai-grok-pager/src/views/prompt_widget/mod.rs:62-70]()

---

### PTY End-to-End Test Harness

The core framework for simulating full terminal sessions is provided by the `xai-grok-pager-pty-harness`. This harness spawns the `grok` binary inside a pseudo-terminal and employs a `ContentController` to mimic backend agent and inference server behavior. This setup enables scripted, reproducible terminal interactions with fine-grained assertions on prompt contents and UI state transitions after injecting key sequences.

**Key Components:**

- **`PtyHarness`**: Manages the PTY lifecycle, launching and controlling the child process environment.  
- **`ContentController`**: Orchestrates mocked backend responses, controls tool outputs, and sets environmental variables seen by the pager. It facilitates controlling and synchronizing state to the running `grok` instance. [crates/codegen/xai-grok-pager/tests/pty_e2e/common.rs:7-8]()  
- **`ScriptedScenario`**: Defines declarative test flows including terminal dimensions, workspace environment preparation, and stepwise expected screen states and TUI behavior.

This design ensures tests resemble real user interactions closely, validating the UI rendering, input handling, and state machine logic cohesively.

For an in-depth exploration, refer to [PTY End-to-End Test Harness](#9.1).

**Sources:**  
[crates/codegen/xai-grok-pager/tests/pty_e2e_smoke.rs:1-10](), [crates/codegen/xai-grok-pager/tests/pty_e2e/common.rs:7-12]()

---

### Session and Integration Tests

Integration tests mainly cover the protocol layer between the shell and the inference server, using template-driven mock servers and test utilities to simulate real network interactions.

Important facets include:

- **`MockInferenceServer`**: A mock SSE server implementing scripted streams for ChatCompletions and Response APIs, allowing tests to verify JSON-RPC-over-stdio protocol correctness with the `SamplingClient`.  
- **LeaderCluster Testing**: Simulates multi-client leader session management, ensuring proper coordination and persistent durable logs in `updates.jsonl`.  
- **Durable Replay and Soak Tests**: Confirms sessions can gracefully resume, cancel, or recover from leader failures without loss or corruption.

The `xai-grok-test-support` crate aids in scaffolding these tests with helpers, while `xai-test-utils` delivers generalized test utilities.

Explore details in [Session and Integration Tests](#9.2).

**Sources:**  
[crates/codegen/xai-grok-pager/src/app/dispatch/tests/mod.rs:60-61](), [crates/codegen/xai-grok-pager/tests/pty_e2e_smoke.rs:14-19]()

---

### PTY Interaction Scenarios

This suite catalogs a broad array of critical terminal user interaction scenarios, to maintain the TUI's responsiveness and correctness under complex conditions and edge cases, including:

- **Welcome Screen Rendering**: Checks the Braille logo, alignment, and initial display correctness. [crates/codegen/xai-grok-pager/tests/pty_e2e_smoke.rs:48-51]()  
- **Prompt Routing and Event Handling**: Tests the `EnterOutcome` logic accounting for quirks like the Apple Terminal modifier rescue and line continuation with backslashes. [crates/codegen/xai-grok-pager/src/views/prompt_widget/mod.rs:72-89]()  
- **Mode Switching**: Covers cycling through modes, e.g., switching between plan and chat modes via `Shift+Tab`. [crates/codegen/xai-grok-pager/tests/pty_e2e_smoke.rs:38-41]()  
- **Terminal Wrapping and Clipboard Handling**: Verifies signal restoration and OSC 52 clipboard transparency after running `grok wrap`. [crates/codegen/xai-grok-pager/tests/pty_e2e_smoke.rs:52-69]()

This ensures user workflows retain fidelity and fine usability during long or complex interactive sessions.

Refer to [PTY Interaction Scenarios](#9.3) for the complete catalog.

**Sources:**  
[crates/codegen/xai-grok-pager/tests/pty_e2e_smoke.rs:38-69](), [crates/codegen/xai-grok-pager/src/views/prompt_widget/mod.rs:72-89]()

---

## System Component Mapping Diagrams

The diagrams below relate the abstract testing components and scenarios with the concrete code entities and binaries they interact with.

### Infrastructure Relationship Diagram

This diagram illustrates the interplay between the test infrastructure components and the main system binaries and services.

```mermaid
graph TD
    subgraph "Test_Execution_Space"
        A["tokio::test Harness"] --> B["PtyHarness"]
        A --> C["MockInferenceServer"]
        B --> D["ContentController"]
        A --> LC["LeaderCluster (Multi-Client Session Manager)"]
    end

    subgraph "Code_Entity_Space"
        B -- "spawns PTY child" --> E["xai-grok-pager Binary"]
        E -- "connects" --> F["xai-grok-shell Agent Backend"]
        F -- "requests completions to" --> C
        D -- "provides config/env" --> E
        LC -- "manages session state for" --> E
    end

    subgraph "Filesystem_and_Network"
        C -- "SSE streams via HTTP" --> F
        E -- "PTY stdin/stdout" --> B
        F -- "writes updates log (updates.jsonl)" --> LC
    end
```

**Sources:**  
[crates/codegen/xai-grok-pager/tests/pty_e2e/common.rs:7-12](), [crates/codegen/xai-grok-pager/tests/pty_e2e_smoke.rs:1-10]()

---

### TUI Input Test Mapping Diagram

This diagram connects the natural language test descriptions of keyboard input to the specific TUI code components processing them. It shows how inputs injected into the PTY flow through `AppView` and subcomponents to yield UI behavior.

```mermaid
graph LR
    subgraph "PTY Test Input (pty_e2e_smoke.rs)"
        TI["Key Event (e.g. Shift+Tab)"]
    end

    subgraph "TUI Logic (xai-grok-pager)"
        PV["PromptWidget"] -- "route_enter()" --> EO["EnterOutcome Decision"]
        AV["AppView"] -- "handle_input()" --> AD["Dispatch Modes & Actions"]
        AD -- "cycles through" --> PM["Prompt Mode State"]
    end

    TI -- "pipes input into PTY" --> AV
    AV -- "delegates key events" --> PV
```

**Sources:**  
[crates/codegen/xai-grok-pager/src/views/prompt_widget/mod.rs:72-89](), [crates/codegen/xai-grok-pager/src/app/dispatch/tests/mod.rs:43-46](), [crates/codegen/xai-grok-pager/tests/pty_e2e_smoke.rs:38-41]()

---

## Child Pages

For deeper technical details, the topics are subdivided into the following child pages:

* [PTY End-to-End Test Harness](#9.1) — Inside the PTY simulation: `PtyHarness`, `ContentController`, scripted scenario definitions, TUI state validation, and key chord constants.  
* [Session and Integration Tests](#9.2) — ACP client test utilities, mock inference server-based tests, multi-client leader soak tests, git contention E2E, load benchmarking, and shared test utilities in `xai-grok-test-support` and `xai-test-utils`.  
* [PTY Interaction Scenarios](#9.3) — A comprehensive catalog of PTY scenario tests for queue lifecycle, send-now/interjection, bash-mode, verb group folding, scrolling, paste and drag-select, ESC key handling, and mode switching.

---

**Sources:**  
[crates/codegen/xai-grok-pager/tests/pty_e2e_smoke.rs:1-69](),  
[crates/codegen/xai-grok-pager/src/views/prompt_widget/mod.rs:1-151](),  
[crates/codegen/xai-grok-pager/src/app/dispatch/tests/mod.rs:1-163]()

---

