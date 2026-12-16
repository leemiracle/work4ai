<!-- source: DeepWiki mcp.deepwiki.com · repo vectorize-io/hindsight · extra page System Tests and Stub Server · fetched 2026-11-19 -->

# System Tests and Stub Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hindsight-api-slim/hindsight_api/admin/reembed.py](hindsight-api-slim/hindsight_api/admin/reembed.py)
- [hindsight-api-slim/hindsight_api/engine/bank_aliases.py](hindsight-api-slim/hindsight_api/engine/bank_aliases.py)
- [hindsight-api-slim/hindsight_api/engine/decision_model.py](hindsight-api-slim/hindsight_api/engine/decision_model.py)
- [hindsight-api-slim/hindsight_api/engine/retain/embedding_processing.py](hindsight-api-slim/hindsight_api/engine/retain/embedding_processing.py)
- [hindsight-api-slim/hindsight_api/engine/retain/fold.py](hindsight-api-slim/hindsight_api/engine/retain/fold.py)
- [hindsight-api-slim/hindsight_api/engine/search/decision_reranker.py](hindsight-api-slim/hindsight_api/engine/search/decision_reranker.py)
- [hindsight-api-slim/hindsight_api/engine/search/reranking.py](hindsight-api-slim/hindsight_api/engine/search/reranking.py)
- [hindsight-api-slim/hindsight_api/extensions/base.py](hindsight-api-slim/hindsight_api/extensions/base.py)
- [hindsight-api-slim/hindsight_api/extensions/loader.py](hindsight-api-slim/hindsight_api/extensions/loader.py)
- [hindsight-api-slim/tests/aiohttp_stub.py](hindsight-api-slim/tests/aiohttp_stub.py)
- [hindsight-api-slim/tests/store_seed.py](hindsight-api-slim/tests/store_seed.py)
- [hindsight-api-slim/tests/sub_batch_helpers.py](hindsight-api-slim/tests/sub_batch_helpers.py)
- [hindsight-api-slim/tests/test_admin_rename_bank.py](hindsight-api-slim/tests/test_admin_rename_bank.py)
- [hindsight-api-slim/tests/test_append_body_invariants.py](hindsight-api-slim/tests/test_append_body_invariants.py)
- [hindsight-api-slim/tests/test_append_coalesces.py](hindsight-api-slim/tests/test_append_coalesces.py)
- [hindsight-api-slim/tests/test_bank_aliases.py](hindsight-api-slim/tests/test_bank_aliases.py)
- [hindsight-api-slim/tests/test_batch_chunking.py](hindsight-api-slim/tests/test_batch_chunking.py)
- [hindsight-api-slim/tests/test_cloud_login.py](hindsight-api-slim/tests/test_cloud_login.py)
- [hindsight-api-slim/tests/test_decision_model_config.py](hindsight-api-slim/tests/test_decision_model_config.py)
- [hindsight-api-slim/tests/test_decision_reranker.py](hindsight-api-slim/tests/test_decision_reranker.py)
- [hindsight-api-slim/tests/test_document_body_accumulation.py](hindsight-api-slim/tests/test_document_body_accumulation.py)
- [hindsight-api-slim/tests/test_document_body_hash_once.py](hindsight-api-slim/tests/test_document_body_hash_once.py)
- [hindsight-api-slim/tests/test_entity_labels.py](hindsight-api-slim/tests/test_entity_labels.py)
- [hindsight-api-slim/tests/test_extension_alembic_tree.py](hindsight-api-slim/tests/test_extension_alembic_tree.py)
- [hindsight-api-slim/tests/test_full_recall_temporal_window.py](hindsight-api-slim/tests/test_full_recall_temporal_window.py)
- [hindsight-api-slim/tests/test_large_document_replacement.py](hindsight-api-slim/tests/test_large_document_replacement.py)
- [hindsight-api-slim/tests/test_list_banks_ordered_page.py](hindsight-api-slim/tests/test_list_banks_ordered_page.py)
- [hindsight-api-slim/tests/test_list_banks_pagination.py](hindsight-api-slim/tests/test_list_banks_pagination.py)
- [hindsight-api-slim/tests/test_mental_model_refresh_pending_dedupe_3487.py](hindsight-api-slim/tests/test_mental_model_refresh_pending_dedupe_3487.py)
- [hindsight-api-slim/tests/test_op_cancellation.py](hindsight-api-slim/tests/test_op_cancellation.py)
- [hindsight-api-slim/tests/test_oversized_append_truncates_document.py](hindsight-api-slim/tests/test_oversized_append_truncates_document.py)
- [hindsight-api-slim/tests/test_retain_document_serialization.py](hindsight-api-slim/tests/test_retain_document_serialization.py)
- [hindsight-api-slim/tests/test_retain_outbox_session.py](hindsight-api-slim/tests/test_retain_outbox_session.py)
- [hindsight-api-slim/tests/test_retain_store_owned_no_connection.py](hindsight-api-slim/tests/test_retain_store_owned_no_connection.py)
- [hindsight-api-slim/tests/test_store_owned_retain_parity.py](hindsight-api-slim/tests/test_store_owned_retain_parity.py)
- [hindsight-docs/docs/developer/decision-models.mdx](hindsight-docs/docs/developer/decision-models.mdx)
- [hindsight-system-tests/README.md](hindsight-system-tests/README.md)
- [hindsight-system-tests/hindsight_system_tests/__init__.py](hindsight-system-tests/hindsight_system_tests/__init__.py)
- [hindsight-system-tests/hindsight_system_tests/rulebook.py](hindsight-system-tests/hindsight_system_tests/rulebook.py)
- [hindsight-system-tests/hindsight_system_tests/server.py](hindsight-system-tests/hindsight_system_tests/server.py)
- [hindsight-system-tests/hindsight_system_tests/stub_server.py](hindsight-system-tests/hindsight_system_tests/stub_server.py)
- [hindsight-system-tests/server_extensions/jsonl_model_calls.py](hindsight-system-tests/server_extensions/jsonl_model_calls.py)
- [hindsight-system-tests/tests/conftest.py](hindsight-system-tests/tests/conftest.py)
- [hindsight-system-tests/tests/test_12_append_document.py](hindsight-system-tests/tests/test_12_append_document.py)
- [hindsight-system-tests/tests/test_55_bank_aliases.py](hindsight-system-tests/tests/test_55_bank_aliases.py)
- [hindsight-system-tests/tests/test_73_decision_model_recall.py](hindsight-system-tests/tests/test_73_decision_model_recall.py)
- [hindsight-system-tests/tests/test_95b_model_call_extension.py](hindsight-system-tests/tests/test_95b_model_call_extension.py)
- [hindsight-system-tests/uv.lock](hindsight-system-tests/uv.lock)

</details>



## Purpose and Scope

This page documents the system-test architecture and test-harness behavior implemented in `hindsight-system-tests`: the HTTP provider stub (`hindsight_system_tests/stub_server.py`), its rulebook (`hindsight_system_tests/rulebook.py`) and validation boundary (`hindsight_system_tests/validation.py`), pytest fixture setup (`tests/conftest.py`), numbered E2E scenarios (such as document appending and decision model recall), and worker-related test isolation. [hindsight-system-tests/hindsight_system_tests/stub_server.py:1-40](), [hindsight-system-tests/hindsight_system_tests/rulebook.py:1-30](), [hindsight-system-tests/tests/conftest.py:1-50](), [hindsight-system-tests/tests/test_12_append_document.py:1-30]()

**Sources:** [hindsight-system-tests/hindsight_system_tests/stub_server.py:1-40](), [hindsight-system-tests/hindsight_system_tests/rulebook.py:1-30](), [hindsight-system-tests/tests/conftest.py:1-50](), [hindsight-system-tests/tests/test_12_append_document.py:1-30]()

## 1. Stub Server

### Overview

The system-test provider stub is a FastAPI application initialized by `create_stub_app(stubs)` that the real Hindsight server talks to over real HTTP [hindsight-system-tests/hindsight_system_tests/stub_server.py:38-94](). Environment variables configured via `stub_environment()` point production provider clients to the stub's chat-completions, embeddings, and reranker endpoints [hindsight-system-tests/hindsight_system_tests/server.py:132-172](). This setup exercises production provider code—such as the OpenAI client, JSON-repair paths, retry/rate-limit handling, and structured-output plumbing—without in-process fakes or monkeypatching [hindsight-system-tests/hindsight_system_tests/stub_server.py:1-21]().

**Sources:** [hindsight-system-tests/hindsight_system_tests/stub_server.py:1-94](), [hindsight-system-tests/hindsight_system_tests/server.py:132-172]()

### Request and Response Flow

When a chat completion request arrives at `chat_completions()`, the stub validates it via `validate_chat()` and builds a `ChatRequest` containing the model, messages, tools, API key, and lowercased headers [hindsight-system-tests/hindsight_system_tests/stub_server.py:95-108](). It resolves the request through `stubs.llm.resolve()` [hindsight-system-tests/hindsight_system_tests/stub_server.py:110](). If no rule matches, it logs a rule suggestion and returns an HTTP 400 error (`no_stub_rule`) to prevent burning retry budgets on unstubbed calls [hindsight-system-tests/hindsight_system_tests/stub_server.py:111-120](). If matched, it checks for a held request via `stubs.llm.hold_for()` to park the request before returning the scripted `StubbedReply` or provider error [hindsight-system-tests/hindsight_system_tests/stub_server.py:125-135]().

**Sources:** [hindsight-system-tests/hindsight_system_tests/stub_server.py:95-155]()

**Diagram: Provider request path through the stub**

```mermaid
sequenceDiagram
    participant Test as "SystemTest"
    participant API as "HindsightServer"
    participant Stub as "create_stub_app"
    participant Validator as "validate_chat"
    participant Rules as "stubs.llm.resolve"

    Test->>API: "Call public API"
    API->>Stub: "POST /v1/chat/completions"
    Stub->>Validator: "Validate request JSON"
    Validator-->>Stub: "Validated request"
    Stub->>Rules: "Resolve ChatRequest"
    alt "No rule matches"
        Rules-->>Stub: "No reply"
        Stub-->>API: "HTTP 400 with rule suggestion"
    else "Rule matches"
        Rules-->>Stub: "StubbedReply"
        Stub-->>API: "Completion response or provider error"
    end
    API-->>Test: "Public API response"
```

**Sources:** [hindsight-system-tests/hindsight_system_tests/stub_server.py:95-155](), [hindsight-system-tests/hindsight_system_tests/rulebook.py:34-46](), [hindsight-system-tests/hindsight_system_tests/rulebook.py:78-95]()

### Routes and Provider Compatibility

The stub exposes endpoints including `/health`, `/v1/chat/completions`, `/v1/oauth/token`, and `/v1/messages` [hindsight-system-tests/hindsight_system_tests/stub_server.py:91-158](). It also supports embedding, reranker, and System One decision model endpoints configured via environment variables [hindsight-system-tests/hindsight_system_tests/stub_server.py:1-14]().

**Sources:** [hindsight-system-tests/hindsight_system_tests/stub_server.py:1-14](), [hindsight-system-tests/hindsight_system_tests/stub_server.py:91-158]()

### Code entities behind the stub

| System-test concept | Code entity | Role |
|---|---|---|
| FastAPI provider stub | `create_stub_app(stubs)` | Builds the stub application and registers HTTP routes. [hindsight-system-tests/hindsight_system_tests/stub_server.py:83-94]() |
| Parsed rule input | `ChatRequest` | Normalizes model, messages, offered tools, API key, and request headers for rule matching. [hindsight-system-tests/hindsight_system_tests/rulebook.py:34-46]() |
| Scripted response | `StubbedReply` | Encapsulates an assistant message, finish reason, usage metadata, or provider error status. [hindsight-system-tests/hindsight_system_tests/rulebook.py:78-103]() |
| Rule predicate | `ChatRule.matches()` | Evaluates prompt substrings and tool constraints against a `ChatRequest`. [hindsight-system-tests/hindsight_system_tests/rulebook.py:134-140]() |
| Rejection handler | `RequestRejected` exception handler | Intercepts validation failures, records rejections, and returns HTTP 400. [hindsight-system-tests/hindsight_system_tests/stub_server.py:86-90]() |

**Sources:** [hindsight-system-tests/hindsight_system_tests/stub_server.py:83-94](), [hindsight-system-tests/hindsight_system_tests/stub_server.py:86-90](), [hindsight-system-tests/hindsight_system_tests/rulebook.py:34-46](), [hindsight-system-tests/hindsight_system_tests/rulebook.py:78-103](), [hindsight-system-tests/hindsight_system_tests/rulebook.py:134-140]()

## 2. Rulebook and Validation Harness

### Rule matching

The rulebook matches on request content rather than exact serialized bodies using `ChatRule` and `RuleBuilder` [hindsight-system-tests/hindsight_system_tests/rulebook.py:1-18](), [hindsight-system-tests/hindsight_system_tests/rulebook.py:114-142](). A `ChatRequest` extracts text via `user_text` and `all_text` properties [hindsight-system-tests/hindsight_system_tests/rulebook.py:48-55](). Rules check for required substring needles in `all_text` and optional tool names [hindsight-system-tests/hindsight_system_tests/rulebook.py:134-140]().

**Sources:** [hindsight-system-tests/hindsight_system_tests/rulebook.py:1-18](), [hindsight-system-tests/hindsight_system_tests/rulebook.py:34-55](), [hindsight-system-tests/hindsight_system_tests/rulebook.py:114-140]()

### Scripted reply forms

`RuleBuilder` provides fluent methods to complete rules: `returns()` serializes a Pydantic model into structured JSON content, while `fails_with_status()` simulates provider errors and rate limits with optional `Retry-After` headers [hindsight-system-tests/hindsight_system_tests/rulebook.py:142-178]().

**Sources:** [hindsight-system-tests/hindsight_system_tests/rulebook.py:142-178]()

### Validation boundary

The validation module (`hindsight_system_tests/validation.py`) inspects chat payloads, embeddings, and reranker calls before they reach rule resolution, raising `RequestRejected` on schema or format violations [hindsight-system-tests/hindsight_system_tests/stub_server.py:37](), [hindsight-system-tests/hindsight_system_tests/stub_server.py:86-90]().

**Sources:** [hindsight-system-tests/hindsight_system_tests/stub_server.py:37](), [hindsight-system-tests/hindsight_system_tests/stub_server.py:86-90]()

**Diagram: Natural-language test intent mapped to rulebook entities**

```mermaid
flowchart LR
    Intent["TestSaysWhatCallIsAbout"]
    Step["PipelineStepAnchor"]
    PromptText["TestControlledSubstring"]
    Request["ChatRequest"]
    Match["ChatRule.matches"]
    Reply["StubbedReply"]
    Route["POST_/v1/chat/completions"]

    Intent --> Step
    Intent --> PromptText
    Step --> Request
    PromptText --> Request
    Request --> Match
    Match --> Reply
    Reply --> Route
```

**Sources:** [hindsight-system-tests/hindsight_system_tests/rulebook.py:5-18](), [hindsight-system-tests/hindsight_system_tests/rulebook.py:34-46](), [hindsight-system-tests/hindsight_system_tests/rulebook.py:134-140](), [hindsight-system-tests/hindsight_system_tests/stub_server.py:95-155]()

## 3. Pytest Fixtures and Conftest Setup

### Session-Scoped Servers and Fixtures

The system suite conftest (`hindsight-system-tests/tests/conftest.py`) defines session-scoped fixtures for the `Stubs` instance, `stub_server`, and `hindsight_server` [hindsight-system-tests/tests/conftest.py:36-57](). The `hindsight_server` fixture sweeps leftover test banks via `_delete_leftover_banks()` at startup [hindsight-system-tests/tests/conftest.py:52-54](). Additional session-scoped servers like `typesafe_server`, `split_embeddings_server`, `decision_model_server`, and `decision_model_prune_server` launch separate processes with specialized environment overrides and background workers disabled (`HINDSIGHT_API_WORKER_ENABLED=false`) to isolate test runs [hindsight-system-tests/tests/conftest.py:60-162]().

**Sources:** [hindsight-system-tests/tests/conftest.py:36-162]()

## 4. Numbered E2E Scenarios and Concurrency

System tests exercise complex end-to-end user journeys, such as document appending (`test_12_append_document.py`), decision model recall (`tests/test_73_decision_model_recall.py`), bank aliases (`tests/test_55_bank_aliases.py`), and model call extensions (`tests/test_95b_model_call_extension.py`).

### Append Scenario Flow

`test_12_append_document.py` validates that `update_mode="append"` extends documents and preserves prior turns without running full removal diffs [hindsight-system-tests/tests/test_12_append_document.py:1-62]().

```mermaid
sequenceDiagram
    participant Test as "test_12_append_document"
    participant Rules as "Stubs / LLMStub"
    participant Client as "HindsightClient"
    participant API as "HindsightServer"

    Test->>Rules: "Script extract_facts rules for turns"
    Test->>Client: "aretain(FIRST, update_mode=replace)"
    Client->>API: "POST /banks/{id}/memories"
    API-->>Client: "Retain queued/settled"
    Test->>Client: "aretain(SECOND, update_mode=append)"
    Client->>API: "POST /banks/{id}/memories (append)"
    API-->>Client: "Appended document stored"
    Test->>Client: "memory.list_memories()"
    Client-->>Test: "Both facts survive"
```

**Sources:** [hindsight-system-tests/tests/test_12_append_document.py:40-66]()

## Summary

The system test suite and provider stub architecture provide reliable, deterministic black-box testing against real FastAPI server processes and client SDKs. Content-based `ChatRequest` matching, strict validation boundaries, session-scoped conftest fixtures, and isolated server processes ensure comprehensive coverage of core memory engine operations. [hindsight-system-tests/hindsight_system_tests/stub_server.py:1-20](), [hindsight-system-tests/hindsight_system_tests/rulebook.py:5-18](), [hindsight-system-tests/tests/conftest.py:36-162]()

**Sources:** [hindsight-system-tests/hindsight_system_tests/stub_server.py:1-20](), [hindsight-system-tests/hindsight_system_tests/rulebook.py:5-18](), [hindsight-system-tests/tests/conftest.py:36-162]()

---

