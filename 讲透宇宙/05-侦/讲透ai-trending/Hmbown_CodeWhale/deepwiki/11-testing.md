<!-- source: DeepWiki mcp.deepwiki.com · repo Hmbown/CodeWhale · page 11 Testing · fetched 2026-11-19 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui/src/tui/ocean.rs](crates/tui/src/tui/ocean.rs)
- [crates/tui/tests/qa_pty.rs](crates/tui/tests/qa_pty.rs)
- [crates/tui/tests/release_runtime_qa.rs](crates/tui/tests/release_runtime_qa.rs)
- [crates/tui/tests/support/qa_harness/README.md](crates/tui/tests/support/qa_harness/README.md)
- [crates/tui/tests/support/qa_harness/frame.rs](crates/tui/tests/support/qa_harness/frame.rs)
- [crates/tui/tests/support/qa_harness/harness.rs](crates/tui/tests/support/qa_harness/harness.rs)
- [crates/tui/tests/support/qa_harness/keys.rs](crates/tui/tests/support/qa_harness/keys.rs)
- [crates/tui/tests/support/qa_harness/mod.rs](crates/tui/tests/support/qa_harness/mod.rs)
- [crates/tui/tests/support/qa_harness/pty.rs](crates/tui/tests/support/qa_harness/pty.rs)

</details>



The CodeWhale testing strategy is designed to ensure stability across a complex, multi-crate workspace that involves asynchronous event loops, terminal UI rendering, and external LLM provider integrations. The suite spans from low-level unit tests for the core engine to high-level, end-to-end integration tests that drive a real pseudo-terminal (PTY).

### Testing Taxonomy

Testing is categorized into three primary layers:

1.  **Unit Tests**: Located within individual crates, these focus on isolated logic such as configuration resolution, tool registration, and state transitions. For example, `ocean.rs` contains unit tests for terminal color ramp calculations [crates/tui/src/tui/ocean.rs:186-216]().
2.  **Parity Tests**: Specialized tests ensuring that schemas and data structures remain consistent across crate boundaries, specifically between the core logic and the protocol/state definitions (e.g., `parity_state.rs`, `parity_tools.rs`).
3.  **Integration Tests (QA PTY Harness)**: Located in `crates/tui/tests/qa_pty.rs` [crates/tui/tests/qa_pty.rs:1-11](), these tests boot the full `codewhale-tui` binary in a "sealed" environment to verify user-facing behaviors like UI rendering and input handling.
4.  **Release Runtime QA**: Extended integration tests in `release_runtime_qa.rs` [crates/tui/tests/release_runtime_qa.rs:1-6]() that cover multi-worker fanout, cancellation, and loopback `wiremock` provider scenarios [crates/tui/tests/release_runtime_qa.rs:139-160]().

### Code Entity Mapping: Test Infrastructure

The following diagram illustrates how the testing infrastructure relates to the codebase entities.

**Test Architecture Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Unit Testing"]
        B["PTY Integration Testing"]
        C["Schema Parity"]
        D["LLM Client Mocking"]
        F["TUI Rendering Logic"]
        G["Runtime QA"]
    end

    subgraph "Code Entity Space"
        A --> E_Tests["engine/tests.rs"]
        B --> QaHarness["Harness (harness.rs)"]
        B --> PtySession["PtySession (pty.rs)"]
        C --> ParityCrates["parity_state.rs / parity_tools.rs"]
        D --> MockLlmClient["MockLlmClient (mock.rs)"]
        F --> OceanTests["ocean.rs (tests)"]
        G --> ReleaseQA["release_runtime_qa.rs"]
    end

    E_Tests --> Engine["Engine Struct"]
    QaHarness --> TuiBin["codewhale-tui Binary"]
    PtySession --> Vt100["vt100::Parser (frame.rs)"]
    MockLlmClient --> LlmClientTrait["LlmClient Trait"]
    ReleaseQA --> WireMock["wiremock::MockServer"]
    OceanTests --> OceanRamp["OceanRamp Struct"]
```
Sources: [crates/tui/tests/support/qa_harness/harness.rs:16-20](), [crates/tui/tests/support/qa_harness/pty.rs:19-27](), [crates/tui/tests/support/qa_harness/frame.rs:9-12](), [crates/tui/tests/qa_pty.rs:50-50](), [crates/tui/tests/release_runtime_qa.rs:139-151](), [crates/tui/src/tui/ocean.rs:186-193]()

---

### QA PTY Harness & Integration Tests

The integration test suite utilizes a custom harness to simulate a real user environment. This is critical for testing the `ratatui`-based interface and the `crossterm` input pipeline.

*   **`Harness`**: The primary entry point for driving integration tests. It manages a `PtySession` and a `Frame` buffer [crates/tui/tests/support/qa_harness/harness.rs:16-20]().
*   **Sealed Workspaces**: Tests use `make_sealed_workspace` to ensure that the binary cannot access the developer's real `$HOME` or config directory [crates/tui/tests/support/qa_harness/harness.rs:79-82]().
*   **Frame Capture**: The harness uses `vt100::Parser` to translate raw ANSI byte streams from the PTY into a queryable `Frame` object [crates/tui/tests/support/qa_harness/frame.rs:1-12]().
*   **Key Injection**: The `keys.rs` module provides helpers for simulating raw terminal input, including `key::enter()` [crates/tui/tests/support/qa_harness/keys.rs:14-16]() and `paste::bracketed()` [crates/tui/tests/support/qa_harness/keys.rs:28-32]().

For details on PTY simulation, key injection, and running full scenarios, see **[QA PTY Harness & Integration Tests](#11.1)**.

Sources: [crates/tui/tests/qa_pty.rs:1-9](), [crates/tui/tests/support/qa_harness/harness.rs:16-20](), [crates/tui/tests/support/qa_harness/frame.rs:1-12](), [crates/tui/tests/support/qa_harness/keys.rs:8-32]()

---

### Engine & Parity Tests

The `Engine` handles the core turn loop, and its tests ensure stability across streaming and non-streaming LLM interactions.

*   **Engine Unit Tests**: Verify behaviors such as tool-call round-trips and reasoning replay invariants.
*   **Parity Verification**: Parity tests ensure that data structures serialized into the `RuntimeThreadStore` remain compatible with the `codewhale-protocol` definitions used by external APIs.
*   **TUI Logic Testing**: Components like `OceanRamp` include unit tests to ensure visual treatments like the "Ombre" effect are perceptibly different at various depths [crates/tui/src/tui/ocean.rs:195-203]().

For details on the Engine test suite and cross-crate consistency checks, see **[Engine & Parity Tests](#11.2)**.

Sources: [crates/tui/src/tui/ocean.rs:186-216]()

---

### Test Execution Flow

The following diagram bridges the test execution process to the code entities responsible for each phase.

**Test Execution Pipeline**
```mermaid
sequenceDiagram
    participant T as Test Runner (cargo test)
    participant H as Harness (harness.rs)
    participant P as PtySession (pty.rs)
    participant B as codewhale-tui (Binary)
    participant F as Frame (frame.rs)
    participant W as WireMock (release_runtime_qa)

    T->>H: "spawn()"
    H->>P: "builder.spawn()"
    P->>B: "spawn_command(cmd)"
    B-->>P: "ANSI Byte Stream"
    P->>H: "drain()"
    H->>F: "feed(bytes)"
    T->>F: "contains('Composer')"

    alt LLM Interaction (Release QA)
        B->>W: "POST /v1/chat/completions"
        W-->>B: "SSE Stream (text_sse)"
    end
```
Sources: [crates/tui/tests/support/qa_harness/harness.rs:84-118](), [crates/tui/tests/support/qa_harness/pty.rs:116-116](), [crates/tui/tests/support/qa_harness/frame.rs:22-28](), [crates/tui/tests/release_runtime_qa.rs:153-160]()

### Key Test Utilities

| Utility | File | Purpose |
| :--- | :--- | :--- |
| `Harness` | `harness.rs` | Composes `PtySession` and `Frame` to drive TUI integration tests [crates/tui/tests/support/qa_harness/harness.rs:16-20](). |
| `PtySession` | `pty.rs` | Wraps `portable-pty` to drive the binary via a real terminal [crates/tui/tests/support/qa_harness/pty.rs:19-27](). |
| `Frame` | `frame.rs` | Parses PTY output using `vt100::Parser` to allow text assertions [crates/tui/tests/support/qa_harness/frame.rs:9-12](). |
| `MockServer` | `wiremock` | Used in `release_runtime_qa.rs` to mock HTTP LLM provider endpoints [crates/tui/tests/release_runtime_qa.rs:139-151](). |
| `SealedWorkspace`| `harness.rs` | Provides a temporary directory for `$HOME` and workspace to isolate tests [crates/tui/tests/support/qa_harness/harness.rs:79-82](). |

Sources: [crates/tui/tests/support/qa_harness/harness.rs:16-20](), [crates/tui/tests/support/qa_harness/pty.rs:19-27](), [crates/tui/tests/support/qa_harness/frame.rs:9-12](), [crates/tui/tests/release_runtime_qa.rs:139-151]()

---

