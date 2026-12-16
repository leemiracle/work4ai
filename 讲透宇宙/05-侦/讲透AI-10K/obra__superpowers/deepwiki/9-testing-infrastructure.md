<!-- source: DeepWiki mcp.deepwiki.com · repo obra/superpowers · page 9 Testing Infrastructure · fetched 2026-11-19 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/testing.md](docs/testing.md)

</details>



This page describes the automated test suites and supporting tooling used to verify Superpowers behavior. The infrastructure validates that non-LLM code, skill definitions, servers, and harness integrations function correctly.

For background on what skills contain and how they are loaded, see [Core Concepts](#3).

---

## Test Suite Organization

The Superpowers testing infrastructure is split between unit/integration checks in `tests/` and live LLM behavior evaluations in `evals/` [docs/testing.md:3-7](). The `tests/` directory houses Bash, Node, and Python integration tests validating plugin code, server mechanics, and bootstrap caching.

```mermaid
graph TD
    A["Testing Infrastructure"] --> B["tests/ Directory (Plugin & Server Tests)"]
    A --> C["evals/ Directory (Live LLM Evaluator / Quorum)"]
    
    B --> B1["tests/claude-code/"]
    B --> B2["tests/opencode/"]
    B --> B3["tests/brainstorm-server/"]
    B --> B4["tests/codex-plugin-sync/"]
    
    C --> C1["evals/scenarios/"]
    
    subgraph "Code Entity Space"
    B1 --- [tests/claude-code/run-skill-tests.sh:1]()
    B2 --- [tests/opencode/test-bootstrap-caching.mjs:1]()
    B3 --- [tests/brainstorm-server/]()
    C --- [evals/README.md:1]()
    end
```

Sources: [docs/testing.md:1-27]()

---

## Test Suite Overview

This section provides a high-level overview of the test infrastructure, including `run-skill-tests.sh`, per-harness test directories, categories, and execution flow. For details, see [Test Suite Overview](#9.1).

The primary harness test script is `run-skill-tests.sh`, which orchestrates test suites, handles timeouts, and reports pass/fail tallies [tests/claude-code/run-skill-tests.sh:2-191]().

**Test Execution Flow:**

```mermaid
graph TD
    A["User Command"] --> B["run-skill-tests.sh"]
    B --> C["Parse CLI Options [--verbose, --test, --integration]"]
    C --> D["Select Test Scripts"]
    D --> E["Execute test-subagent-driven-development.sh"]
    E --> F["Source test-helpers.sh"]
    F --> G["run_claude()"]
    G --> H["claude CLI Session"]
    H --> I["Model Response"]
    I --> J["assert_contains() / assert_order()"]

    subgraph "Code Entity Space"
    B --- [tests/claude-code/run-skill-tests.sh:2]()
    F --- [tests/claude-code/test-helpers.sh:2]()
    G --- [tests/claude-code/test-helpers.sh:6]()
    J --- [tests/claude-code/test-helpers.sh:35]()
    end
```

Sources: [tests/claude-code/run-skill-tests.sh:1-191](), [tests/claude-code/test-helpers.sh:1-208]()

---

## Fast Skill-Behavior Tests

Fast skill-behavior tests verify skill instructions and invocation behavior through model queries or deterministic structural checks. For details, see [Fast Skill-Behavior Tests](#9.2).

These tests query the model in headless mode via `run_claude` and run regex assertions to check that instructions correctly prescribe workflows like self-review or review ordering [tests/claude-code/test-subagent-driven-development.sh:20-177](). Additionally, plugin-level unit tests like `test-bootstrap-caching.mjs` verify Node module caching and frontmatter parsing without hitting live LLM endpoints [.opencode/plugins/superpowers.js:33-141](), [tests/opencode/test-bootstrap-caching.mjs:1-175]().

**Fast Test Validation Flow:**

```mermaid
graph TD
    A["test-bootstrap-caching.mjs"] --> B["SuperpowersPlugin()"]
    B --> C["experimental.chat.messages.transform"]
    C --> D["extractAndStripFrontmatter()"]
    D --> E["Cache Check (_bootstrapCache)"]
    E --> F["Verify fs.existsSync & fs.readFileSync counts"]

    subgraph "Code Entity Space"
    A --- [tests/opencode/test-bootstrap-caching.mjs:1]()
    B --- [.opencode/plugins/superpowers.js:32]()
    C --- [.opencode/plugins/superpowers.js:33]()
    D --- [.opencode/plugins/superpowers.js:33]()
    E --- [.opencode/plugins/superpowers.js:113]()
    end
```

Sources: [.opencode/plugins/superpowers.js:33-141](), [tests/opencode/test-bootstrap-caching.mjs:1-88](), [tests/claude-code/test-subagent-driven-development.sh:20-177]()

---

## Integration Tests

Integration tests execute full workflows with real projects, including SDD integration and token-usage analysis. For details, see [Integration Tests](#9.3).

These tests create temporary directories, set up mock codebases and implementation plans, and drive the agent through full end-to-end task cycles. They verify git commits, test execution, and proper sequencing of spec compliance versus code quality reviews [tests/claude-code/README.md:97-124]().

Sources: [tests/claude-code/README.md:97-124](), [docs/testing.md:16-18]()

---

## Brainstorm Server Test Suite

The visual companion server includes a Node.js test suite covering server startup, authentication, WebSocket framing, helper utilities, and cross-platform lifecycle behavior. For details, see [Brainstorm Server Test Suite](#9.4).

These tests run independently of LLM endpoints to guarantee reliable protocol handling and state persistence under various host conditions [docs/testing.md:12]().

Sources: [docs/testing.md:10-12]()

---

## Testing Tools, Helpers, and Lint

This section provides a reference for testing utilities, helper assertions, and lint suites. For details, see [Testing Tools, Helpers, and Lint](#9.5).

### Shared Helpers: `test-helpers.sh`

Claude Code test scripts source `test-helpers.sh` to obtain robust assertion primitives [tests/claude-code/test-helpers.sh:2]().

*   **`run_claude`**: Executes Claude Code in headless mode with timeout handling [tests/claude-code/test-helpers.sh:6-29]().
*   **`assert_contains` / `assert_not_contains`**: Case-insensitive pattern checking on model output [tests/claude-code/test-helpers.sh:35-69]().
*   **`assert_count`**: Verifies exact pattern frequency [tests/claude-code/test-helpers.sh:73-91]().
*   **`assert_order`**: Line-number comparison ensuring strict workflow sequencing [tests/claude-code/test-helpers.sh:96-129]().
*   **`create_test_project` / `create_test_plan`**: Provisions temporary workspaces and plans for workflow verification [tests/claude-code/test-helpers.sh:131-198]().

Sources: [tests/claude-code/test-helpers.sh:1-208]()

---

