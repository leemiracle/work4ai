<!-- source: DeepWiki mcp.deepwiki.com · repo nearai/ironclaw · extra page Rust Integration Test Harness · fetched 2026-11-16 -->

# Rust Integration Test Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/contracts/ironclaw_loop_contracts/src/host/mod.rs](crates/contracts/ironclaw_loop_contracts/src/host/mod.rs)
- [crates/contracts/ironclaw_loop_contracts/src/host/model.rs](crates/contracts/ironclaw_loop_contracts/src/host/model.rs)
- [crates/contracts/ironclaw_loop_contracts/src/instruction_bundle.rs](crates/contracts/ironclaw_loop_contracts/src/instruction_bundle.rs)
- [crates/contracts/ironclaw_loop_contracts/src/lib.rs](crates/contracts/ironclaw_loop_contracts/src/lib.rs)
- [crates/extensions/ironclaw_extension_manager/src/extension_lifecycle_capabilities.rs](crates/extensions/ironclaw_extension_manager/src/extension_lifecycle_capabilities.rs)
- [crates/kernel/ironclaw_host_runtime/src/first_party_tools/shell.rs](crates/kernel/ironclaw_host_runtime/src/first_party_tools/shell.rs)
- [crates/kernel/ironclaw_host_runtime/src/surface.rs](crates/kernel/ironclaw_host_runtime/src/surface.rs)
- [crates/kernel/ironclaw_turns/src/host_managed_ports/prompt.rs](crates/kernel/ironclaw_turns/src/host_managed_ports/prompt.rs)
- [crates/kernel/ironclaw_turns/tests/agent_loop_host_contract.rs](crates/kernel/ironclaw_turns/tests/agent_loop_host_contract.rs)
- [crates/loop/ironclaw_loop_host/src/tool_disclosure.rs](crates/loop/ironclaw_loop_host/src/tool_disclosure.rs)
- [crates/loop/ironclaw_loop_host/src/tool_disclosure_port.rs](crates/loop/ironclaw_loop_host/src/tool_disclosure_port.rs)
- [tests/integration/CLAUDE.md](tests/integration/CLAUDE.md)
- [tests/integration/group_extensions/main.rs](tests/integration/group_extensions/main.rs)
- [tests/integration/support/assertions.rs](tests/integration/support/assertions.rs)
- [tests/integration/support/builder.rs](tests/integration/support/builder.rs)
- [tests/integration/support/capability_backend.rs](tests/integration/support/capability_backend.rs)
- [tests/integration/support/doubles/mod.rs](tests/integration/support/doubles/mod.rs)
- [tests/integration/support/group.rs](tests/integration/support/group.rs)
- [tests/integration/support/group_constructors.rs](tests/integration/support/group_constructors.rs)
- [tests/integration/support/group_options.rs](tests/integration/support/group_options.rs)
- [tests/integration/support/harness/assembly.rs](tests/integration/support/harness/assembly.rs)
- [tests/integration/support/harness/mod.rs](tests/integration/support/harness/mod.rs)
- [tests/integration/support/harness/profiles/core_builtin.rs](tests/integration/support/harness/profiles/core_builtin.rs)
- [tests/integration/support/harness/profiles/github.rs](tests/integration/support/harness/profiles/github.rs)
- [tests/integration/support/harness/profiles/mock_mcp.rs](tests/integration/support/harness/profiles/mock_mcp.rs)
- [tests/integration/support/harness/profiles/qa_smoke.rs](tests/integration/support/harness/profiles/qa_smoke.rs)
- [tests/integration/support/harness/profiles/web_access.rs](tests/integration/support/harness/profiles/web_access.rs)
- [tests/integration/support/mod.rs](tests/integration/support/mod.rs)
- [tests/integration/tool_disclosure.rs](tests/integration/tool_disclosure.rs)
- [tests/reborn_trace_coding_read_tools_parity.rs](tests/reborn_trace_coding_read_tools_parity.rs)
- [tests/reborn_trace_error_path_parity.rs](tests/reborn_trace_error_path_parity.rs)
- [tests/reborn_trace_file_tools_parity.rs](tests/reborn_trace_file_tools_parity.rs)
- [tests/snapshots/golden_payload__context_surfacing.snap](tests/snapshots/golden_payload__context_surfacing.snap)
- [tests/snapshots/golden_payload__gated_turn_approve.snap](tests/snapshots/golden_payload__gated_turn_approve.snap)
- [tests/snapshots/golden_payload__image_attachment.snap](tests/snapshots/golden_payload__image_attachment.snap)
- [tests/snapshots/golden_payload__parallel_tool_calls.snap](tests/snapshots/golden_payload__parallel_tool_calls.snap)
- [tests/snapshots/golden_payload__tool_call.snap](tests/snapshots/golden_payload__tool_call.snap)

</details>



## Purpose and Scope

The Rust Integration Test Harness (`RebornIntegrationHarness` and `RebornIntegrationGroup`) provides an integration-tier test environment that runs the complete internal Reborn stack (`ironclaw_integration_tests`) [Cargo.toml:62-72] while intercepting model interactions at the vendor-SDK seam [tests/integration/support/builder.rs:1-14]. Unlike binary end-to-end harnesses that substitute the entire model gateway, this tier wires the real `LlmProviderModelGateway` over the real `ironclaw_llm` decorator chain, scripting only the raw provider underneath via `TraceLlm` to test model-profile resolution, request/tool-definition assembly, and retry/routing/circuit/cache decorators under realistic execution conditions [tests/integration/support/builder.rs:1-14].

---

## Harness Architecture and Natural Language to Code Mapping

The integration test harness bridges high-level test scenarios (such as single-turn tool calls, multi-thread persistence, and failure recovery) with concrete Rust structs, builders, and storage backends.

```mermaid
graph TD
    TestScenario["Natural Language: Multi-Thread Shared Group Test"] --> GroupStruct["Code Entity: RebornIntegrationGroup"]
    GroupStruct --> SharedRuntime["Code Entity: DefaultPlannedRuntimeParts"]
    GroupStruct --> CompFs["Code Entity: CompositeRootFilesystem"]
    GroupStruct --> ThreadHarness["Code Entity: RebornThreadHarness"]
    
    HarnessBuilder["Code Entity: RebornIntegrationHarnessBuilder"] --> HarnessInstance["Code Entity: RebornIntegrationHarness"]
    HarnessInstance --> TraceLlm["Code Entity: TraceLlm / LlmProviderModelGateway"]
    HarnessInstance --> StorageBackend["Code Entity: StorageMode (InMemory/LibSql/Postgres)"]
```
*Sources: [tests/integration/support/builder.rs:1-113](), [tests/integration/support/group.rs:1-11]*

---

## Builder Options & Configuration

`RebornIntegrationHarnessBuilder` constructs single-shot or group-associated test harnesses with pre-scripted replies, custom storage backends, and capability policies [tests/integration/support/builder.rs:138-148].

### Core Builder Settings

| Builder Method / Property | Code Entity | Description |
| :--- | :--- | :--- |
| `storage(StorageMode)` | `StorageMode` [tests/integration/support/builder.rs:100-113]() | Selects `InMemory`, `LibSql`, or `Postgres` storage backends. |
| `push_script(...)` | `RebornScriptedReply` [tests/integration/support/builder.rs:71]() | Queues FIFO scripted replies for the model session. |
| `safety_context(...)` | `InstructionSafetyContext` [tests/integration/support/group_options.rs:44-47]() | Wires a model-visible instruction safety banner into the runtime. |
| `with_turn_event_sink()` | `InMemoryTurnEventSink` [tests/integration/support/group_options.rs:93-96]() | Installs an in-memory event sink for turn tracking via `C-TRACECAP`. |

```rust
// Example harness construction pattern
let harness = RebornIntegrationHarnessBuilder::default()
    .storage(StorageMode::LibSql)
    .with_tool_disclosure_bridged()
    .build()
.await?;
```
*Sources: [tests/integration/support/builder.rs:138-148](), [tests/integration/support/group_options.rs:29-141]()*

---

## Storage Modes & Composite Filesystem

The harness mounts durable storage through a shared `CompositeRootFilesystem` layout at `/tenants/...` [tests/integration/support/builder.rs:10-14]. 

```mermaid
graph TD
    CompositeFS["Code Entity: CompositeRootFilesystem"] --> ModeInMemory["Code Entity: InMemoryBackend"]
    CompositeFS --> ModeLibSql["Code Entity: LibSqlRootFilesystem (TempDir SQLite)"]
    CompositeFS --> ModePostgres["Code Entity: Postgres Container (testcontainers)"]
    
    CompositeFS --> TenantsPath["Virtual Path: /tenants/..."]
    CompositeFS --> MemoryPath["Virtual Path: /memory"]
    CompositeFS --> EventsPath["Virtual Path: /events"]
```
*Sources: [tests/integration/support/builder.rs:90-133](), [tests/integration/support/group.rs:62-68]*

### Storage Modes Reference

- **`StorageMode::InMemory`**: Default fast execution mode with zero filesystem I/O, optimized for unit and baseline validation [tests/integration/support/builder.rs:100-104].
- **`StorageMode::LibSql`**: Spins up a real SQLite file inside a per-`build()` `TempDir` with complete migrations and CAS semantics, enabling cross-reopen persistence checks (`assert_reply_persists_after_reopen`) [tests/integration/support/builder.rs:105-108].
- **`StorageMode::Postgres`**: Provisions a real PostgreSQL testcontainer via `testcontainers`, validating full SQL parity [tests/integration/support/builder.rs:109-113].

*Sources: [tests/integration/support/builder.rs:90-133]()*

---

## Harness Profiles

Test environments are organized into modular harness profiles located under `tests/integration/support/harness/profiles/` [tests/integration/support/harness/mod.rs:10-12]. These profiles provision specific capability fixtures, mounts, and authorization rules.

| Profile Name | Module Entity | Purpose / Scope |
| :--- | :--- | :--- |
| Core Builtin | `core_builtin.rs` [tests/integration/support/harness/profiles/core_builtin.rs]() | Standard built-in capabilities (file I/O, shell, memory, time). |
| GitHub | `github.rs` [tests/integration/support/harness/profiles/github.rs]() | GitHub extension capabilities, mock network egress, and token auth. |
| QA Smoke | `qa_smoke.rs` [tests/integration/support/harness/profiles/qa_smoke.rs]() | End-to-end smoke verification mounts and system triggers. |
| Web Access | `web_access.rs` [tests/integration/support/harness/profiles/web_access.rs]() | Outbound HTTP egress sandboxing, HTML fetching, and URL matchers. |
| Mock MCP | `mock_mcp.rs` [tests/integration/support/harness/profiles/mock_mcp.rs]() | Model Context Protocol (MCP) server integration and JSON-RPC dispatch. |

*Sources: [tests/integration/support/harness/mod.rs:10-84]()*

---

## Test Doubles & Scripted Provider (`TraceLlm`)

Model interactions are intercepted by `TraceLlm` and supported by specialized test doubles that simulate failure modes, concurrency locks, and gateway behaviors.

- **`TraceLlm`**: Captures raw prompt payloads, system instructions, tool definitions, and message histories while replaying scripted responses [tests/integration/support/builder.rs:78()].
- **`ParkingModelGate`**: Simulates concurrency contention and gating blocks during model turn coordination [tests/integration/support/scripted_provider.rs:73()].
- **`RecoverableModelFailure`**: Injects transient LLM errors (`ErrLlmKind`) to test retry and failover decorator chains [tests/integration/support/scripted_provider.rs:72-75()].
- **`RecordingSecurityAuditSink`**: Asserts security boundary evaluations and policy enforcement on capability invocations [tests/integration/support/doubles/mod.rs]().

*Sources: [tests/integration/support/builder.rs:72-78](), [tests/integration/support/scripted_provider.rs:1-137]()*

---

## Golden Payload Snapshots

To prevent regressions in prompt assembly, instruction safety banners, and tool surface declarations, the harness serializes inference requests into golden payload snapshots [tests/snapshots/golden_payload__tool_call.snap:1-3].

```rust
// Typical assertion verifying golden snapshot payload parity
let payload = harness.capture_latest_inference_payload().await?;
insta::assert_snapshot!("tool_call", payload);
```

### Key Snapshot Assets

| Snapshot File | Target Verified Behavior |
| :--- | :--- |
| `golden_payload__tool_call.snap` [tests/snapshots/golden_payload__tool_call.snap]() | System prompt structure, tool discovery manifests, and tool call serialization. |
| `golden_payload__context_surfacing.snap` [tests/snapshots/golden_payload__context_surfacing.snap]() | System reminders, channel attachment states, and active session telemetry. |
| `golden_payload__parallel_tool_calls.snap` [tests/snapshots/golden_payload__parallel_tool_calls.snap]() | Multi-tool concurrency payload formatting and result reference injection. |

*Sources: [tests/snapshots/golden_payload__tool_call.snap:1-41](), [tests/snapshots/golden_payload__context_surfacing.snap:1-20](), [tests/snapshots/golden_payload__parallel_tool_calls.snap:1-30]()*

---

## Trace Parity Tests

Trace parity tests replay recorded execution traces across alternative runtime configurations to guarantee deterministic behavior and rule adherence.

- **`tests/reborn_trace_file_tools_parity.rs`** [tests/reborn_trace_file_tools_parity.rs](): Verifies file manipulation tool execution consistency between legacy and Reborn execution paths.
- **`tests/reborn_trace_error_path_parity.rs`** [tests/reborn_trace_error_path_parity.rs](): Asserts that capability errors and denial reasons surface identical structures to the model and event log.
- **`tests/reborn_trace_coding_read_tools_parity.rs`** [tests/reborn_trace_coding_read_tools_parity.rs](): Validates structured parsing views for read operations across various storage backends.

*Sources: [tests/reborn_trace_file_tools_parity.rs](), [tests/reborn_trace_error_path_parity.rs](), [tests/reborn_trace_coding_read_tools_parity.rs]()^*

---

