<!-- source: DeepWiki mcp.deepwiki.com · repo aaif-goose/goose · page 9 Testing & Evaluation · fetched 2026-11-19 -->

# Testing & Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/goose/src/config/signup_openrouter/mod.rs](crates/goose/src/config/signup_openrouter/mod.rs)
- [crates/goose/src/config/signup_tetrate/mod.rs](crates/goose/src/config/signup_tetrate/mod.rs)
- [scripts/test_compaction.sh](scripts/test_compaction.sh)
- [scripts/test_mcp.sh](scripts/test_mcp.sh)
- [scripts/test_subagents.sh](scripts/test_subagents.sh)
- [scripts/test_subrecipes.sh](scripts/test_subrecipes.sh)
- [ui/desktop/tests/integration/test_providers.test.ts](ui/desktop/tests/integration/test_providers.test.ts)
- [ui/desktop/tests/integration/test_providers_code_exec.test.ts](ui/desktop/tests/integration/test_providers_code_exec.test.ts)
- [ui/desktop/tests/integration/test_providers_lib.ts](ui/desktop/tests/integration/test_providers_lib.ts)
- [ui/desktop/vitest.integration.config.ts](ui/desktop/vitest.integration.config.ts)

</details>



This page provides a high-level overview of the testing and evaluation strategies employed across the Goose codebase. The system uses a multi-layered approach to ensure robustness and reliability, covering core internal components, protocol compliance, external provider interactions, user-facing UI flows, and agent performance evaluation.

For detailed technical breakdowns and extensive coverage, see the following child pages:
- [Unit, Integration & E2E Tests](#9.1) — Covers Rust unit and integration tests for the agent, context management, ACP server, MCP replay, provider behavior, subprocess cleanup, plus scenario runners, desktop Vitest and Playwright suites, and provider-error-proxy tools for testing.
- [Benchmarking, Harbor & Evaluation Frameworks](#9.2) — Covers the evals/harbor benchmark tooling including the GooseBinaryAgent adapter and CLI tools, bench post-processing scripts and LLM judge flows, release risk check workflow recipes, and comprehensive model tool-call conformance sweeps.

---

## Overview of Testing Strategies

Goose employs several complementary testing methodologies that target different levels of functionality, integration, and runtime environments:

| Test Type | Scope | Key Tools & Infrastructure |
| --------- | ----- | -------------------------- |
| **Unit & Integration Tests** | Core agent logic, state machine operations, context compaction, ACP server, MCP replay server integrations, and provider-specific behaviors. | Rust's `cargo test`, with tests in crates such as `goose`, `goose-agent`, `goose-providers`, and supplementary crates like `goose-test-support` [crates/goose/tests/mcp_integration_test.rs:1-232](). |
| **MCP Replay & Conformance Tests** | Deterministic replay of recorded JSON-RPC traffic from various MCP server implementations (e.g., GitHub MCP), to verify protocol conformance and tool call correctness. | Recorded sessions in `crates/goose/tests/mcp_replays/`; integration tests invoking `capture` replay binary from goose-test crate for playback [crates/goose/tests/mcp_integration_test.rs:90-122](), [crates/goose-test-support/src/mcp.rs:1-180]() |
| **Provider Smoke & Subrecipe Tests** | Vitest-based integration suites (`ui/desktop/tests/integration/test_providers.test.ts`) and shell scripts (`scripts/test_mcp.sh`, `scripts/test_compaction.sh`, `scripts/test_subrecipes.sh`, `scripts/test_subagents.sh`) testing live external providers, compaction, and multi-agent subrecipe orchestration. | `ui/desktop/tests/integration/test_providers_lib.ts`, `scripts/test_mcp.sh`, `scripts/test_subrecipes.sh`, `scripts/test_subagents.sh` [ui/desktop/tests/integration/test_providers_lib.ts:1-223](), [scripts/test_mcp.sh:1-83](), [scripts/test_subrecipes.sh:1-126]() |
| **End-to-End Desktop UI Tests** | Playwright and Vitest-driven automated tests validating desktop app flows: chat interface, settings, model/provider selection, context management alerts, manual compaction workflows, and provider configuration dialogs. | Playwright-based tests in `ui/desktop/tests/e2e/`; fixture management code that launches fresh Electron app instances per test for isolation [ui/desktop/tests/e2e/app.spec.ts:1-188](), [ui/desktop/tests/e2e/fixtures.ts:1-176]() |
| **Benchmarking & Evaluation Frameworks** | Automated evaluation of agent task competency, accuracy, safety, and tool-call conformance using benchmark scenarios and post-processing judges. | The `evals/harbor` benchmark tooling using GooseBinaryAgent adapter with CLI and Python tooling, release risk check workflows, and LLM model conformance testing [Benchmarking, Harbor & Evaluation Frameworks](#9.2) |

Sources: [crates/goose/tests/mcp_integration_test.rs:1-232](), [crates/goose-test-support/src/mcp.rs:1-180](), [ui/desktop/tests/integration/test_providers_lib.ts:1-223](), [scripts/test_mcp.sh:1-83](), [scripts/test_subrecipes.sh:1-126](), [ui/desktop/tests/e2e/app.spec.ts:1-188](), [ui/desktop/tests/e2e/fixtures.ts:1-176]()

---

## Core Testing Infrastructure

The Goose testing architecture includes a mix of in-code Rust test harnesses, protocol replay facilities, scripting for live smoke tests, and E2E UI automation. The architecture ensures coverage from low-level internal logic through fully integrated desktop client workflows.

### MCP Replay System

Due to the complex and protocol-driven nature of MCP servers, Goose uses a record-and-playback approach for reliable MCP testing:

- **MockProvider**: Implements stubbed behavior returning deterministic assistant messages enabling reproducible MCP session tests [crates/goose/tests/mcp_integration_test.rs:44-86]().
- **Replay Logs**: Store captured JSON-RPC protocol exchanges from real MCP servers or reference implementations. These are stored in `crates/goose/tests/mcp_replays/` covering GitHub MCP servers, the canonical modelcontextprotocol server, and FastMCP instances.
- **Capture Binary**: The `goose-test` crate includes a `capture` binary which performs protocol message recording (capture mode) and deterministic replay from saved JSON logs (replay mode) [crates/goose/tests/mcp_integration_test.rs:90-122]().
- **Fixture MCP Servers**: Implements a test MCP server `McpFixtureServer` providing tools and context inspection endpoints used to validate MCP client handling in tests [crates/goose-test-support/src/mcp.rs:60-180]().

Sources: [crates/goose/tests/mcp_integration_test.rs:44-122](), [crates/goose-test-support/src/mcp.rs:60-180]()

### Integration & Script Validation

Live shell scripts and Vitest integration suites exercise critical runtime scenarios:

- `scripts/test_mcp.sh`: Launches temporary FastMCP servers to validate client MCP extension lifecycle, tool discovery, and tool execution correctness [scripts/test_mcp.sh:1-83]().
- `scripts/test_compaction.sh`: Tests manual trigger prompts and threshold-based auto-compaction logic against exported session structures [scripts/test_compaction.sh:1-110]().
- `scripts/test_subrecipes.sh`: Verifies multi-agent orchestration and parallel execution of user scenarios (subrecipes), such as file stats gathering and code pattern extraction workflows [scripts/test_subrecipes.sh:1-126]().
- `scripts/test_subagents.sh`: Smoke-tests subagent `@`-mention delegation behavior using specialized test agents (e.g. `janpier`, `peterjoris`) and LLM judge validation [scripts/test_subagents.sh:1-209]().
- `ui/desktop/tests/integration/test_providers.test.ts` & `test_providers_code_exec.test.ts`: Vitest-driven provider smoke tests covering both normal tool-use mode and JavaScript batching code execution mode across configured LLM backends [ui/desktop/tests/integration/test_providers.test.ts:1-70](), [ui/desktop/tests/integration/test_providers_code_exec.test.ts:1-52]().

Sources: [scripts/test_mcp.sh:1-83](), [scripts/test_compaction.sh:1-110](), [scripts/test_subrecipes.sh:1-126](), [scripts/test_subagents.sh:1-209](), [ui/desktop/tests/integration/test_providers.test.ts:1-70](), [ui/desktop/tests/integration/test_providers_code_exec.test.ts:1-52]()

### End-to-End Desktop UI Tests

UI and UX validation uses Playwright-based E2E tests orchestrated with test fixtures that launch a fresh Electron desktop app instance per test, ensuring environment isolation and stable test runs.

- Fixture (`ui/desktop/tests/e2e/fixtures.ts`) launches Electron with remote debugging for Playwright control [ui/desktop/tests/e2e/fixtures.ts:1-176]().
- Tests (`ui/desktop/tests/e2e/*.spec.ts`) cover basic chat flows, provider configuration dialogs, and context management workflows [ui/desktop/tests/e2e/app.spec.ts:1-188]().
- UI helpers display test overlays for visibility during runs (`test-overlay.ts`) [ui/desktop/tests/e2e/test-overlay.ts:1-52]().
- Playwright config is tuned for robust test execution, video capture, screenshot on failure, and adjusted timeouts [ui/desktop/playwright.config.ts:1-26]().

Sources: [ui/desktop/tests/e2e/app.spec.ts:1-188](), [ui/desktop/tests/e2e/fixtures.ts:1-176](), [ui/desktop/tests/e2e/test-overlay.ts:1-52]()

---

## Evaluation Frameworks & Benchmarking

Goose includes production-grade evaluation frameworks to continuously assess agent skill accuracy, safety, and tool compliance:

- **Harbor benchmarking tooling** in `evals/harbor` measures agent performance in scripted conversational tasks.
- The `GooseBinaryAgent` adapter allows integrating Goose agent runs into evaluation workflows.
- Benchmark results are post-processed by LLM judges to generate scored outcomes and evaluations.
- Automated "release risk check" workflows validate new releases against benchmark suites.
- Model tool-call schema conformance and provider response correctness are automatically swept to ensure integration fidelity.

For details, see the dedicated child page: [Benchmarking, Harbor & Evaluation Frameworks](#9.2).

Sources: [Benchmarking, Harbor & Evaluation Frameworks](#9.2)()

---

## Testing Architecture Diagrams

### Mapping Natural Language "MCP Replay Test" to Code

```mermaid
graph TD
  NLTest["MCP Replay Test (Natural Language)"] -->|Implemented by| RustTestFunc["test_replayed_session"]
  RustTestFunc --> MCPClient["McpClientTrait::call_tool"]
  MCPClient --> ToolCtx["ToolCallContext Struct"]
  ToolCtx --> CaptureBin["goose-test capture binary (replay mode)"]
  CaptureBin --> ReplayJson["Replay JSON logs: crates/goose/tests/mcp_replays/"]
  CaptureBin --> LiveMCP["Live MCP Server (record mode)"]
  ReplayJson -.-> MCPClient

  classDef codeEntity fill:#f9f,stroke:#333,stroke-width:1px;
  class NLTest,RustTestFunc,MCPClient,ToolCtx,CaptureBin,ReplayJson,LiveMCP codeEntity;

  subgraph "Code Space"
    RustTestFunc
    MCPClient
    ToolCtx
    CaptureBin
  end

  subgraph "Natural Language Space"
    NLTest
  end
```

This diagram connects the natural language concept of "MCP replay tests" with the real code constructs:
- `test_replayed_session` in the Rust test suite orchestrates calls.
- Calls flow into MCP client traits and tool call context.
- Playback is performed by the `capture` binary, reading JSON replay files.
- Optionally, captures live MCP servers for recording new test data.

Sources: [crates/goose/tests/mcp_integration_test.rs:165-224](), [crates/goose/src/agents/mcp_client.rs:80-125](), [crates/goose-test-support/src/mcp.rs:60-180]()

---

### Mapping Desktop Integration Provider Smoke Test to Code

```mermaid
graph TD
  NLConcept["Provider Smoke Test (Natural Language)"] -->|Implemented by| VitestTest["ui/desktop/tests/integration/test_providers.test.ts"]
  VitestTest --> ProviderLib["Shared Library: test_providers_lib.ts"]
  ProviderLib --> BuildGoose["buildGoose (cargo build --bin goose)"]
  BuildGoose --> GooseBin["Target Binary: target/debug/goose"]
  VitestTest --> RunGoose["runGoose with GOOSE_PROVIDER and GOOSE_MODEL"]
  RunGoose --> ShellTool["Shell Tool & Developer Builtin Validation"]

  classDef codeEntity fill:#f9f,stroke:#333,stroke-width:1px;
  class NLConcept,VitestTest,ProviderLib,BuildGoose,GooseBin,RunGoose,ShellTool codeEntity;

  subgraph "Code Space"
    VitestTest
    ProviderLib
    BuildGoose
    GooseBin
    RunGoose
    ShellTool
  end

  subgraph "Natural Language Space"
    NLConcept
  end
```

This diagram illustrates the provider smoke test suite in the desktop integration tests:
- The Vitest integration test (`ui/desktop/tests/integration/test_providers.test.ts`) imports helper routines from `test_providers_lib.ts`.
- `buildGoose` compiles the Rust binary (`target/debug/goose`) if needed.
- `runGoose` executes live provider runs utilizing environment-based credentials against configured models.

Sources: [ui/desktop/tests/integration/test_providers.test.ts:1-70](), [ui/desktop/tests/integration/test_providers_lib.ts:1-223](), [ui/desktop/vitest.integration.config.ts:1-21]()

---

## Sub-pages

- **[Unit, Integration & E2E Tests](#9.1)**  
  Deep dive into unit and integration testing approaches, the test-support framework, scenario runners, and the desktop UI test suites via Playwright and Vitest.

- **[Benchmarking, Harbor & Evaluation Frameworks](#9.2)**  
  Detailed coverage of benchmarking tooling, agent evaluation workflows, benchmark post-processing with LLM judges, and conformance sweeps for model tooling.

---

Sources:

- [crates/goose/tests/mcp_integration_test.rs:1-232]()
- [crates/goose-test-support/src/mcp.rs:1-180]()
- [ui/desktop/tests/integration/test_providers_lib.ts:1-223]()
- [ui/desktop/tests/integration/test_providers.test.ts:1-70]()
- [ui/desktop/tests/integration/test_providers_code_exec.test.ts:1-52]()
- [ui/desktop/vitest.integration.config.ts:1-21]()
- [scripts/test_mcp.sh:1-83]()
- [scripts/test_compaction.sh:1-110]()
- [scripts/test_subrecipes.sh:1-126]()
- [scripts/test_subagents.sh:1-209]()
- [ui/desktop/tests/e2e/app.spec.ts:1-188]()
- [ui/desktop/tests/e2e/fixtures.ts:1-176]()
- [ui/desktop/tests/e2e/test-overlay.ts:1-52]()
- [crates/goose/src/agents/mcp_client.rs:80-125]()

---

