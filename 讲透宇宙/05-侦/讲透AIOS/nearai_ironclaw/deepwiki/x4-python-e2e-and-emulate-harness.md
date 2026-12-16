<!-- source: DeepWiki mcp.deepwiki.com · repo nearai/ironclaw · extra page Python E2E and Emulate Harness · fetched 2026-11-16 -->

# Python E2E and Emulate Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/reborn-e2e.yml](.github/workflows/reborn-e2e.yml)
- [crates/product/ironclaw_webui/frontend/src/design-system/select-menu.dom.test.tsx](crates/product/ironclaw_webui/frontend/src/design-system/select-menu.dom.test.tsx)
- [crates/product/ironclaw_webui/frontend/src/design-system/select-menu.stories.tsx](crates/product/ironclaw_webui/frontend/src/design-system/select-menu.stories.tsx)
- [crates/product/ironclaw_webui/frontend/src/design-system/select-menu.test.ts](crates/product/ironclaw_webui/frontend/src/design-system/select-menu.test.ts)
- [crates/product/ironclaw_webui/frontend/src/design-system/select-menu.tsx](crates/product/ironclaw_webui/frontend/src/design-system/select-menu.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/settings/components/settings-field.test.ts](crates/product/ironclaw_webui/frontend/src/pages/settings/components/settings-field.test.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/settings/components/settings-field.tsx](crates/product/ironclaw_webui/frontend/src/pages/settings/components/settings-field.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/settings/components/user-model-preference-selector.test.ts](crates/product/ironclaw_webui/frontend/src/pages/settings/components/user-model-preference-selector.test.ts)
- [tests/CLAUDE.md](tests/CLAUDE.md)
- [tests/e2e/CLAUDE.md](tests/e2e/CLAUDE.md)
- [tests/e2e/README.md](tests/e2e/README.md)
- [tests/e2e/conftest.py](tests/e2e/conftest.py)
- [tests/e2e/emulate_provider.py](tests/e2e/emulate_provider.py)
- [tests/e2e/fixtures/emulate/github.yaml](tests/e2e/fixtures/emulate/github.yaml)
- [tests/e2e/fixtures/emulate/google_gmail.yaml](tests/e2e/fixtures/emulate/google_gmail.yaml)
- [tests/e2e/fixtures/emulate/slack.yaml](tests/e2e/fixtures/emulate/slack.yaml)
- [tests/e2e/fixtures/provider_capability_coverage.toml](tests/e2e/fixtures/provider_capability_coverage.toml)
- [tests/e2e/helpers.py](tests/e2e/helpers.py)
- [tests/e2e/mock_llm.py](tests/e2e/mock_llm.py)
- [tests/e2e/provider_capability_inventory.py](tests/e2e/provider_capability_inventory.py)
- [tests/e2e/provider_fault_cases.py](tests/e2e/provider_fault_cases.py)
- [tests/e2e/provider_fault_proxy.py](tests/e2e/provider_fault_proxy.py)
- [tests/e2e/provider_operation_cases.py](tests/e2e/provider_operation_cases.py)
- [tests/e2e/provider_operation_github_pull_cases.py](tests/e2e/provider_operation_github_pull_cases.py)
- [tests/e2e/provider_operation_gmail_cases.py](tests/e2e/provider_operation_gmail_cases.py)
- [tests/e2e/provider_operation_google_calendar_cases.py](tests/e2e/provider_operation_google_calendar_cases.py)
- [tests/e2e/provider_operation_google_docs_cases.py](tests/e2e/provider_operation_google_docs_cases.py)
- [tests/e2e/provider_operation_google_drive_cases.py](tests/e2e/provider_operation_google_drive_cases.py)
- [tests/e2e/provider_operation_google_sheets_cases.py](tests/e2e/provider_operation_google_sheets_cases.py)
- [tests/e2e/provider_operation_google_slides_cases.py](tests/e2e/provider_operation_google_slides_cases.py)
- [tests/e2e/provider_operation_types.py](tests/e2e/provider_operation_types.py)
- [tests/e2e/reborn_webui_harness.py](tests/e2e/reborn_webui_harness.py)
- [tests/e2e/scenarios/test_emulate_reborn_provider_contracts.py](tests/e2e/scenarios/test_emulate_reborn_provider_contracts.py)
- [tests/e2e/scenarios/test_provider_capability_inventory.py](tests/e2e/scenarios/test_provider_capability_inventory.py)
- [tests/e2e/scenarios/test_provider_fault_proxy.py](tests/e2e/scenarios/test_provider_fault_proxy.py)
- [tests/e2e/scenarios/test_reborn_emulate_full_path.py](tests/e2e/scenarios/test_reborn_emulate_full_path.py)
- [tests/e2e/scenarios/test_reborn_qa_trace_full_path.py](tests/e2e/scenarios/test_reborn_qa_trace_full_path.py)
- [tests/e2e/scenarios/test_reborn_qa_trace_replay.py](tests/e2e/scenarios/test_reborn_qa_trace_replay.py)
- [tests/e2e/scenarios/test_reborn_webui_v2_extensions_api.py](tests/e2e/scenarios/test_reborn_webui_v2_extensions_api.py)
- [tests/e2e/scenarios/test_reborn_webui_v2_legacy_approval.py](tests/e2e/scenarios/test_reborn_webui_v2_legacy_approval.py)
- [tests/e2e/scenarios/test_reborn_webui_v2_legacy_auth_flows.py](tests/e2e/scenarios/test_reborn_webui_v2_legacy_auth_flows.py)
- [tests/e2e/scenarios/test_reborn_webui_v2_legacy_core.py](tests/e2e/scenarios/test_reborn_webui_v2_legacy_core.py)
- [tests/e2e/scenarios/test_reborn_webui_v2_legacy_dom_resource_limits.py](tests/e2e/scenarios/test_reborn_webui_v2_legacy_dom_resource_limits.py)
- [tests/e2e/scenarios/test_reborn_webui_v2_legacy_pending_messages.py](tests/e2e/scenarios/test_reborn_webui_v2_legacy_pending_messages.py)
- [tests/e2e/scenarios/test_reborn_webui_v2_legacy_skills.py](tests/e2e/scenarios/test_reborn_webui_v2_legacy_skills.py)
- [tests/e2e/scenarios/test_reborn_webui_v2_legacy_sse_history.py](tests/e2e/scenarios/test_reborn_webui_v2_legacy_sse_history.py)
- [tests/e2e/scenarios/test_reborn_webui_v2_legacy_tool_execution.py](tests/e2e/scenarios/test_reborn_webui_v2_legacy_tool_execution.py)
- [tests/e2e/scenarios/test_reborn_webui_v2_smoke.py](tests/e2e/scenarios/test_reborn_webui_v2_smoke.py)

</details>



The purpose of this page is to document the Python end-to-end (E2E) testing framework and Emulate provider harness located under `tests/e2e/` [tests/e2e/README.md:1-12]() and `tests/e2e/CLAUDE.md:1-20](). This suite provides browser-level validation using Playwright, deterministic OpenAI-compatible model mocking (`mock_llm.py`) [tests/e2e/mock_llm.py:1-6](), and stateful provider emulation (Google, GitHub, Slack) via the `Emulate` provider fixture framework [tests/e2e/README.md:85-105]().

Sources: [tests/e2e/README.md:1-12](), [tests/e2e/CLAUDE.md:1-20](), [tests/e2e/mock_llm.py:1-6]()

---

## 1. Test Environment and Conftest Fixtures

The E2E test lifecycle is governed by pytest fixtures defined in `tests/e2e/conftest.py` [tests/e2e/conftest.py:1-10]() and `tests/e2e/reborn_webui_harness.py` [tests/e2e/reborn_webui_harness.py:1-10](). Fixtures operate at two primary scopes:
- **Session-scoped**: Builds the shipping binary (`ironclaw-reborn`), provisions temporary test home directories, spins up the mock LLM server, starts the `ironclaw serve` instance, and manages artifact retention budgets [tests/e2e/conftest.py:1-40](), [tests/e2e/reborn_webui_harness.py:35-50]().
- **Function-scoped**: Provisions isolated Playwright browser contexts and pages per test method, injecting authentication tokens and forwarding environmental configurations [tests/e2e/conftest.py:4-6](), [tests/e2e/reborn_webui_harness.py:1-10]().

```mermaid
graph TD
    A["PytestSessionScope"] --> B["conftest.py::_cargo_target_dir"]
    B --> C["ironclaw_reborn_binary"]
    C --> D["mock_llm_server"]
    D --> E["reborn_v2_server"]
    E --> F["PlaywrightBrowser"]
    F --> G["FunctionScopedPage"]

    subsource1["Sources: tests/e2e/conftest.py:1-40, tests/e2e/reborn_webui_harness.py:1-10"]
    style A fill:#fff,stroke:#333,stroke-width:1px
```

Sources: [tests/e2e/conftest.py:1-40](), [tests/e2e/reborn_webui_harness.py:1-10]()

---

## 2. Mock LLM and Trace Replay

The mock LLM server (`tests/e2e/mock_llm.py`) simulates an OpenAI-compatible API endpoint capable of processing both streaming and non-streaming chat completions [tests/e2e/mock_llm.py:1-10](). It evaluates regular expression trigger patterns (`CANNED_RESPONSES`, `TOOL_FAILURE_TRIGGER`, `MULTI_STEP_TRIGGER`) to return deterministic answers or simulate failures [tests/e2e/mock_llm.py:29-167]().

For advanced scenarios, harvested Reborn QA traces are replayed through the full path via `tests/e2e/scenarios/test_reborn_qa_trace_full_path.py` [tests/e2e/scenarios/test_reborn_qa_trace_full_path.py:1-10](). The trace controls model assertions while capability execution crosses the served Reborn runtime, first-party WASM extensions, credential boundaries, and Emulate providers [tests/e2e/scenarios/test_reborn_qa_trace_full_path.py:1-7]().

```mermaid
graph TD
    A["InboundLLMRequest"] --> B["mock_llm.py:chat_completions"]
    B --> C{{"Evaluate Triggers"}}
    C -->|Canned Match| D["CANNED_RESPONSES"]
    C -->|Trace Replay| E["mock_llm_trace.py:next_llm_trace_response"]
    C -->|Tool Failure| F["TOOL_FAILURE_TRIGGER"]
    D --> G["OpenAIStreamResponse"]
    E --> G
    F --> H["SimulatedErrorResponse"]

    subsource2["Sources: tests/e2e/mock_llm.py:1-167, tests/e2e/mock_llm_trace.py:1-30"]
    style A fill:#fff,stroke:#333,stroke-width:1px
```

Sources: [tests/e2e/mock_llm.py:1-167](), [tests/e2e/scenarios/test_reborn_qa_trace_full_path.py:1-10]()

---

## 3. Playwright Scenarios and WebUI v2 Harness

Playwright scenarios drive the React SPA served by `ironclaw serve` at `/` through the `/api/webchat/v2/*` endpoints [tests/e2e/CLAUDE.md:13-18](). All DOM selectors are centralized in `tests/e2e/helpers.py` under the `SEL` and `SEL_V2` dictionaries to ensure stability during UI refactoring [tests/e2e/helpers.py:20-50]().

The test infrastructure enforces a strict artifact and diagnostic budget (defaulting to 256 MiB per shard) via `tests/e2e/reborn_webui_harness.py` [tests/e2e/reborn_webui_harness.py:35-155](). Server stdout and stderr streams are continuously drained to bounded files (`_drain_stream_to_bounded_file`), and test outcome sentinels (`_finalize_registered_artifact_bundles`) manage context video, traces, and screenshot prunes [tests/e2e/reborn_webui_harness.py:80-210]().

| Harness Component | Target Entity / File | Role |
| :--- | :--- | :--- |
| **Selectors** | `tests/e2e/helpers.py` (`SEL` / `SEL_V2`) | Centralized DOM target registry for auth, chat input, approvals, and extension settings. |
| **WebUI v2 Server** | `tests/e2e/reborn_webui_harness.py` (`start_reborn_webui_v2_server`) | Boots `ironclaw serve` with isolated home directories and environment overrides. |
| **Artifact Manager** | `tests/e2e/reborn_webui_harness.py` (`_enforce_artifact_budget`) | Prunes oldest unprotected Playwright context directories when storage exceeds limits. |

Sources: [tests/e2e/helpers.py:20-50](), [tests/e2e/reborn_webui_harness.py:35-210](), [tests/e2e/CLAUDE.md:13-18]()

---

## 4. Emulate Provider Worlds and Fault Proxy

To test external SaaS tool integrations without hitting live vendor APIs, the E2E framework integrates with the `Emulate` provider suite [tests/e2e/README.md:85-105](). 

- **Provider Contracts**: Validated directly via `tests/e2e/scenarios/test_emulate_reborn_provider_contracts.py`, ensuring seeded data (Google Gmail/Calendar/Drive, GitHub repos/issues, Slack channels) and stateful writes operate correctly [tests/e2e/README.md:60-65]().
- **Fault Proxy**: Managed via `tests/e2e/provider_fault_proxy.py` and `tests/e2e/scenarios/test_provider_fault_proxy.py`, this component acts as a transparent proxy between IronClaw and Emulate servers [tests/e2e/README.md:113-118](). It injects configurable status codes, timeouts, connection resets, and lost acknowledgements to verify the agentic loop's resilience [tests/e2e/README.md:113-118]().

```mermaid
graph TD
    A["IronClawWasmExtension"] -->|"HTTP Request"| B["ProviderFaultProxyWorld::proxy_server"]
    B -->|"Inject Fault / Log Request"| C{{"FaultProfileMatch"}}
    C -->|Normal Forward| D["EmulateProviderServer::google/slack/github"]
    C -->|Simulated Timeout/Reset| E["ReturnFaultResponse"]
    D --> B
    B --> A

    subsource3["Sources: tests/e2e/provider_fault_proxy.py:1-100, tests/e2e/scenarios/test_provider_fault_proxy.py:1-20"]
    style A fill:#fff,stroke:#333,stroke-width:1px
```

Sources: [tests/e2e/README.md:85-118](), [tests/e2e/provider_fault_proxy.py:1-50](), [tests/e2e/scenarios/test_emulate_reborn_provider_contracts.py:1-20]()

---

## 5. Journey and Provider Operation Cases

Complex multi-step interactions are modeled as journey cases (`tests/e2e/journey_cases.py`) and provider operation cases (`tests/e2e/provider_operation_cases.py`) [tests/e2e/scenarios/test_reborn_qa_trace_full_path.py:27-61](). These modules structure end-to-end sequences (e.g., GitHub issue creation, cross-service Slack notifications, Google Drive-to-Doc compilation) and assert exact request ledgers against provider expectations [tests/e2e/README.md:85-110]().

```mermaid
graph TD
    A["NaturalLanguageUserTurn"] -->|"tests/e2e/scenarios/test_reborn_qa_trace_full_path.py"| B["reborn_qa_emulate_runtime"]
    B -->|"Executes Tool Capability"| C["ironclaw_host_api::CapabilityHost"]
    C -->|"HTTP Rewrite Map"| D["provider_fault_proxy_world"]
    D -->|"Emulate Provider API"| E["emulate_provider::build_provider_journey_world"]
    E -->|"State Assertion"| F["assert_google_provider_outcome"]

    subsource4["Sources: tests/e2e/scenarios/test_reborn_qa_trace_full_path.py:80-180, tests/e2e/journey_cases.py:1-30"]
    style A fill:#fff,stroke:#333,stroke-width:1px
```

Sources: [tests/e2e/scenarios/test_reborn_qa_trace_full_path.py:1-180](), [tests/e2e/journey_cases.py:1-30]()

---

