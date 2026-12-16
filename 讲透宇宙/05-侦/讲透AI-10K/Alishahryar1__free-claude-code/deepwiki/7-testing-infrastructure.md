<!-- source: DeepWiki mcp.deepwiki.com · repo Alishahryar1/free-claude-code · page 7 Testing Infrastructure · fetched 2026-11-19 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [smoke/README.md](smoke/README.md)
- [smoke/capabilities.py](smoke/capabilities.py)
- [smoke/features.py](smoke/features.py)
- [smoke/lib/http.py](smoke/lib/http.py)
- [smoke/prereq/test_provider_prereq_live.py](smoke/prereq/test_provider_prereq_live.py)
- [smoke/product/test_client_product_live.py](smoke/product/test_client_product_live.py)
- [smoke/product/test_provider_product_live.py](smoke/product/test_provider_product_live.py)
- [src/free_claude_code/providers/kilo/__init__.py](src/free_claude_code/providers/kilo/__init__.py)
- [src/free_claude_code/providers/kilo/models.py](src/free_claude_code/providers/kilo/models.py)
- [tests/conftest.py](tests/conftest.py)

</details>



The Free Claude Code test suite is designed to ensure zero-defect engineering and high reliability across its proxy, CLI, and messaging layers. It leverages `pytest` for execution, `uv` for environment management, and a robust mocking strategy to simulate external providers and CLI subprocesses [smoke/README.md:1-5]().

The testing infrastructure is organized into three distinct suites:
1.  **`tests/`**: Unit tests, integration tests, and structural contract tests running in standard CI.
2.  **`smoke/`**: Local-only product smoke tests that can launch subprocesses, touch real providers, and verify live integrations [smoke/README.md:1-5]().
3.  **`e2e/`**: Browser-based End-to-End automation covering the Admin UI via Playwright [smoke/README.md:5]().

### CI & Quality Gates
The project uses a multi-stage CI pipeline defined in GitHub Actions. All checks must pass before merging to `main`.

| Job ID | Tool | Purpose |
| :--- | :--- | :--- |
| **Ban suppressions** | `grep` | Blocks `# type: ignore` and legacy future annotations. |
| **ruff-format** | `ruff` | Ensures code follows the project's formatting standard. |
| **ruff-check** | `ruff` | Static analysis and linting. |
| **ty** | `ty` | Strict type checking without suppressions. |
| **pytest** | `pytest` | Executes the unit and contract test suite. |
| **playwright** | `playwright` | E2E testing of the Admin UI using Chromium. |

Sources: [smoke/README.md:1-5]()

---

### Mocking Strategy & Entity Mapping
The test suite utilizes `unittest.mock` to decouple core logic from side-effect-heavy components like the Claude Code CLI and messaging APIs.

#### Testing Entity Relationship
This diagram bridges natural language test constructs to the underlying code entities in `tests/conftest.py`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["TestRunner"]
        B["IsolatedConfigFixture"]
        C["MockCliSession"]
    end

    subgraph "Code Entity Space"
        A --> D["pytest"]
        B --> E["_isolate_managed_config"]
        C --> F["mock_cli_session"]
        
        E -.-> G["free_claude_code.config.paths"]
        F -.-> H["ManagedClaudeSessionProtocol"]
        
        I["mock_platform"] -.-> J["OutboundMessenger"]
        K["mock_cli_manager"] -.-> L["ManagedClaudeSessionManagerProtocol"]
    end
```
Sources: [tests/conftest.py:50-103](), [tests/conftest.py:176-208]()

---

### Core Infrastructure Components

#### 1. Test Fixtures & Contract Tests
The `tests/conftest.py` file defines global fixtures and isolation helpers. Key behaviors include:
*   **Environment Isolation**: The `_isolate_managed_config` fixture patches configuration paths to a temporary directory and clears the settings cache to prevent cross-test contamination [tests/conftest.py:50-103]().
*   **Provider Factories**: Pre-configured fixtures for `NvidiaNimProvider`, `OpenRouterProvider`, and local models allow for rapid testing of provider-specific logic [tests/conftest.py:121-173]().

For details, see [Test Fixtures & Contract Tests](#7.1).

#### 2. API & Provider Tests
These tests validate the FastAPI routing layer, translation of Anthropic-formatted requests into provider-specific formats, and error mapping. They use `TestClient` alongside mocked provider endpoints to verify the four-protocol matrix.

For details, see [API & Provider Tests](#7.2).

#### 3. Messaging & Harness Tests
Focuses on the complex state management required for remote agent interactions, Discord/Telegram platform adapters, and harness integrations (Claude Code, VS Code, JetBrains, Codex, dsh).

For details, see [Messaging & Harness Tests](#7.3).

#### 4. Smoke Tests & E2E Tests
The `smoke/` suite houses `SmokeConfig`, `FEATURE_INVENTORY`, and `CAPABILITY_CONTRACTS`, alongside live target runners (`FCC_LIVE_SMOKE`) for validating real provider interactions, installers, and desktop apps.

For details, see [Smoke Tests & E2E Tests](#7.4).

---

### Async Testing Patterns
Since the codebase relies heavily on asynchronous FastAPI and message streaming workflows, tests use `pytest-asyncio`, `AsyncMock`, and custom event delivery context bindings.

```mermaid
sequenceDiagram
    participant T as "pytest"
    participant M as "OutboundMessenger"
    participant H as "ClaudeMessageHandler"
    
    T->>H: "handle_message(incoming_msg)"
    H->>M: "send_message(\"Processing...\")"
    M-->>H: "return \"msg_123\""
    Note over H: "Start CLI Subprocess via mock_cli_manager"
    H->>M: "queue_edit_message(\"chat_1\", \"msg_123\", \"CLI Output...\")"
```
Sources: [tests/conftest.py:1-47](), [tests/conftest.py:203-208]()

---

### Sub-pages
*   **[Test Fixtures & Contract Tests](#7.1)** — conftest fixtures and isolation helpers; contract tests for provider catalog order, import boundaries, uv policy, smoke config/tiers, feature manifest, admin provider manifest, stream contracts, issue form versions, and offline startup.
*   **[API & Provider Tests](#7.2)** — API route tests (TestClient, error mapping, four-protocol matrix, request lifetime, auth, safe logging), provider test suites and shared support doubles, streaming/recovery tests, and history/reasoning lifecycle tests.
*   **[Messaging & Harness Tests](#7.3)** — Messaging handler/tree/limiter/voice tests and harness integration tests (Claude, Claude Desktop, VS Code chat, JetBrains ACP, Codex, dsh), plus thread diagnostics.
*   **[Smoke Tests & E2E Tests](#7.4)** — smoke/: SmokeConfig, FEATURE_INVENTORY, CAPABILITY_CONTRACTS, FCC_LIVE_SMOKE targets, server_runtime/child_process drivers, installer and desktop smoke suites, reports/skips; e2e/: Playwright Admin UI tests and artifacts.

Sources: [tests/conftest.py:1-208](), [smoke/README.md:1-35](), [smoke/features.py:1-30]()

---

