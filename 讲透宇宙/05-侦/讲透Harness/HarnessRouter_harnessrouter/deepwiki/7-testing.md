<!-- source: DeepWiki mcp.deepwiki.com · repo HarnessRouter/harnessrouter · page 7 Testing · fetched 2026-11-13 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [gateway/pytest.ini](gateway/pytest.ini)
- [gateway/tests/test_dual_loop.py](gateway/tests/test_dual_loop.py)
- [gateway/tests/test_incomplete_reason.py](gateway/tests/test_incomplete_reason.py)
- [runner/pytest.ini](runner/pytest.ini)
- [runner/systemone_driver.py](runner/systemone_driver.py)
- [runner/tests/test_opencode_base_url.py](runner/tests/test_opencode_base_url.py)
- [runner/tests/test_opencode_normalize.py](runner/tests/test_opencode_normalize.py)
- [runner/tests/test_systemone_backend.py](runner/tests/test_systemone_backend.py)

</details>



HarnessRouter employs a comprehensive testing strategy covering the **Gateway**, **Runner**, **User Interface (UI)**, and **Unified Harness Protocol (UHP) Conformance Suite**. The tests verify functional correctness, security (especially around credential handling), and conformance to the UHP standard. This page provides a high-level overview of the testing approach and how the major suites interrelate. Deep technical details are delegated to dedicated child pages.

---

## Test Strategy Overview

HarnessRouter follows a pragmatic "real app" approach in its tests:

- Tests instantiate real framework instances (e.g. a `FastAPI` app in the Gateway) with a local SQLite backing store, exercising most of the request lifecycle and data interactions as in production.
- Network interactions with external model providers are intercepted by mock transports allowing full adapter behavior to be validated without incurring actual calls or cost.
- Recorded real session data (e.g. agent reasoning strips) are used as fixtures to ensure replay compatibility and safety.
- Credential safety is paramount: tests enforce that sensitive tokens never leak into responses or logs.
- Asynchronous and streaming interactions are covered, reflecting the event-driven architecture of the Gateway and Runner.

This approach ensures end-to-end validation of the main subsystems, with minimal mocking and maximum fidelity to production setups.

---

## Testing Architecture and Code Relationships

The following diagram maps how the testing entities correspond to codebase components across test suites:

```mermaid
graph TD
    subgraph "Test Space"
        TC["Test Client"] -->|Authenticated Requests| APIGW["Gateway app.py"]
        MT["MockTransport"] -.->|Intercepts| ProvAdapters["Provider Adapters"]
    end

    subgraph "Gateway Code"
        APIGW --> MP["media_plane.py"]
        APIGW --> SQLP["sql_plane.py"]
        MP --> ProvAdapters
    end

    subgraph "Runner Code"
        SRV["server.py"] --> SAN["Sanitizer Functions"]
        SAN --> RLOG["Rollout Logs and Normalizers"]
    end

    TC -- "gateway/tests/*.py" --> APIGW
    SRV -- "runner/tests/*.py" --> SAN
```

The Gateway tests operate by sending HTTP requests to a live `app.py` instance, verifying routing, permission checks, and media/catalog planes. The Runner tests interface directly with `server.py` components, focusing on event normalization, driver specifics, and workspace isolation.

**Sources:**  
[gateway/tests/test_media_mcp.py:5-17](), [gateway/tests/test_database_mcp.py:87-118](), [runner/tests/test_codex_reasoning_strip.py:31-35]()

---

## Gateway Tests

The Gateway test suite validates the orchestration layer responsible for UHP endpoint routing, session lifecycle, and media/SQL plane interactions.

Key testing aspects:

- **Media MCP Tests**: Validate model candidate selection, media job lifecycle, ffmpeg export functionality, and asset durability.
- **SQL Plane Tests**: Verify database integration including connection string encryption and refutation of SSRF attacks.
- **Credential Safety**: "Sentinel" strings are forbidden in output to ensure no secret leakage.
- **Dual Loop Calibration**: Tests the `Calibrator` harness that drives inner harnesses via scoped transient tokens. Ensures route scoping and token expiration work correctly.
- **Turn Completion Reasons**: Confirms incomplete turns properly carry their `reason` property (e.g., `max_steps`, `no_confident_action`) and attach any `handoff` information, while completed turns clear stale incomplete state.

For detailed coverage, see [Gateway Tests](#7.1).

**Sources:**  
[gateway/tests/test_media_mcp.py:1-4](), [gateway/tests/test_database_mcp.py:1-15](), [gateway/tests/test_dual_loop.py:20-58](), [gateway/tests/test_incomplete_reason.py:21-38]()

---

## Runner Tests

The Runner suite focuses on the execution pipeline for agent backends, including event normalization, workspace management, and relay interactions.

Highlights include:

- **Codex Reasoning Strip & Rollout Sanitization**: Sanitizes rollout logs for safe replay by removing account-bound data but preserving reasoning anchors required to avoid replay errors.
- **OpenCode Event Normalization**: Validates that streamed event payloads are correctly parsed, transformed, and that token usage billing is properly aggregated. Handles malformed input gracefully.
- **Backend Driver Specific Tests**: 
  - `opencode` base URL normalization to always end on `/v1` for compatibility.
  - `systemone` driver behavior including relay routing to provider API roots instead of `/v1` paths, event emission order, and persistence of the built-in order desk environment.
- **Sandbox and Workspace Isolation**: Verifies that runner properly manages workspace hydration and checks for sandbox leaks, ensuring isolated execution contexts by session UID.

For detailed runner test information, see [Runner Tests](#7.2).

**Sources:**  
[runner/tests/test_codex_reasoning_strip.py:1-25](), [runner/tests/test_opencode_normalize.py:1-142](), [runner/tests/test_opencode_base_url.py:10-45](), [runner/tests/test_systemone_backend.py:30-57](), [runner/tests/test_systemone_backend.py:108-124]()

---

## UI Tests

The UI test suite targets the Next.js frontend console, focusing on:

- Jest configuration for unit and integration tests.
- Core helper utilities such as `csvToTable` and `public-artifact-response`.
- Proxy routing and duration test logic.
- Conventions and utilities for testing console helpers.

The UI tests ensure the frontend correctly orchestrates the user experience and APIs but details belong in the dedicated [UI Tests](#7.3) page.

---

## Protocol Conformance Suite

Separate from these component-focused suites is the **UHP Conformance Suite** which verifies compliance with the Unified Harness Protocol specification.

- It runs against any UHP-capable server.
- It checks Core, Extended, and Full conformance classes.
- Generates detailed reports and defect stubs.
- The conformance tests ensure interoperability between HarnessRouter components and external implementations.

---

## Integration and Data Flow in Testing

The integration between Gateway and Runner is tested to simulate realistic request flows:

```mermaid
sequenceDiagram
    participant Test as Test Runner
    participant Gateway as Gateway (app.py)
    participant Backing as Database/Filesystem
    participant Runner as Runner (server.py)

    Test->>Gateway: POST /v1/harnesses (Create harness)
    Gateway->>Backing: Store metadata
    Test->>Gateway: POST /v1/tasks (Execute task)
    Gateway->>Runner: Dispatch turn execution
    Runner->>Runner: Sanitize rollout logs
    Runner-->>Gateway: Stream SSE events back
    Gateway-->>Test: Return task response per UHP
```

This diagram reflects the division of responsibilities and the asynchronous streaming model in the test setups.

**Sources:**  
[gateway/tests/test_database_mcp.py:137-143](), [runner/tests/test_codex_reasoning_strip.py:70-76](), [gateway/tests/test_media_mcp.py:40-55]()

---

# Links to Child Pages

- [Gateway Tests](#7.1) — Covers gateway orchestration, media/SQL planes, and security-critical tests.  
- [Runner Tests](#7.2) — Details backend driver tests, event normalization, and sandbox isolation.  
- [UI Tests](#7.3) — Frontend console tests, jest config, and helper utilities.  

---

This multi-pronged approach ensures HarnessRouter's stability, security, and compliance with the UHP standard through continuous integration and detailed coverage across components.

# End of Testing (Section 7)

---

**Sources:**  
[gateway/tests/test_media_mcp.py:1-70](),  
[gateway/tests/test_database_mcp.py:1-15,87-118,137-143](),  
[gateway/tests/test_dual_loop.py:20-58,60-120](),  
[gateway/tests/test_incomplete_reason.py:21-38,53-91](),  
[runner/tests/test_codex_reasoning_strip.py:1-35,70-76](),  
[runner/tests/test_opencode_normalize.py:1-142](),  
[runner/tests/test_opencode_base_url.py:10-45](),  
[runner/tests/test_systemone_backend.py:30-57,108-124](),  
.github/workflows/tests.yml:12-130]()

---

