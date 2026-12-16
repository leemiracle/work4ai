<!-- source: DeepWiki mcp.deepwiki.com · repo exo-explore/exo · extra page Error Handling and Request Resilience · fetched 2026-11-19 -->

# Error Handling and Request Resilience

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/exo/api/__init__.py](src/exo/api/__init__.py)
- [src/exo/api/adapters/__init__.py](src/exo/api/adapters/__init__.py)
- [src/exo/api/tests/test_api_error_handling.py](src/exo/api/tests/test_api_error_handling.py)
- [src/exo/api/tests/test_cancel_command.py](src/exo/api/tests/test_cancel_command.py)
- [src/exo/api/tests/test_claude_tool_use.py](src/exo/api/tests/test_claude_tool_use.py)
- [src/exo/api/tests/test_interrupted_generation_streams.py](src/exo/api/tests/test_interrupted_generation_streams.py)
- [src/exo/api/tests/test_launches_at_once.py](src/exo/api/tests/test_launches_at_once.py)
- [src/exo/api/tests/test_request_resend.py](src/exo/api/tests/test_request_resend.py)
- [src/exo/api/tests/test_request_to_deleted_instance.py](src/exo/api/tests/test_request_to_deleted_instance.py)
- [src/exo/api/tests/test_review2_stream_errors_swallowed.py](src/exo/api/tests/test_review2_stream_errors_swallowed.py)
- [src/exo/api/tests/test_stream_error_codes.py](src/exo/api/tests/test_stream_error_codes.py)
- [src/exo/master/tests/test_event_log_requests.py](src/exo/master/tests/test_event_log_requests.py)
- [src/exo/master/tests/test_master_applies_own_events.py](src/exo/master/tests/test_master_applies_own_events.py)
- [src/exo/master/tests/test_master_change_tasks.py](src/exo/master/tests/test_master_change_tasks.py)
- [src/exo/master/tests/test_master_takeover.py](src/exo/master/tests/test_master_takeover.py)
- [src/exo/master/tests/test_node_departure.py](src/exo/master/tests/test_node_departure.py)
- [src/exo/master/tests/test_requests_to_deleted_instances.py](src/exo/master/tests/test_requests_to_deleted_instances.py)
- [src/exo/master/tests/test_silent_nodes.py](src/exo/master/tests/test_silent_nodes.py)
- [src/exo/shared/request_errors.py](src/exo/shared/request_errors.py)

</details>



This page documents the error handling taxonomy, request resilience mechanisms, streaming error codes, request deduplication/resending, handling of requests directed to deleted or missing instances, task cancellation, and context-length error propagation in `exo`.

---

## 1. Error Taxonomy and Stable Codes

When an inference request or model management operation fails in `exo`, the core engine isolates deep runtime tracebacks and system logs to the node while presenting a concise, user-facing error message and a stable machine-readable error code to API clients. 

The error taxonomy is defined in `src/exo/shared/request_errors.py` [src/exo/shared/request_errors.py:1-40](). The `GenerationErrorCode` literal defines the stable string identifiers exposed to clients:

```python
GenerationErrorCode = Literal[
    "device_left",
    "device_unreachable",
    "model_stopped",
    "out_of_memory",
    "gpu_timeout",
    "model_stalled",
    "model_failed",
    "interrupted",
    "model_not_ready",
    "context_length_exceeded",
    "invalid_request",
]
``` [src/exo/shared/request_errors.py:17-40]()

Mapping dictionaries (`_CODES` and `_PREFIX_CODES`) translate human-readable error strings back into these stable codes via `generation_error_code(message)` [src/exo/shared/request_errors.py:83-125]():

```mermaid
graph TD
    subcode["Natural Language Space"]
    msg["error_message: str"] --> checkExact["_CODES Lookup"]
    msg --> checkPrefix["_PREFIX_CODES Prefix Match"]
    checkExact -->|Match| code["GenerationErrorCode"]
    checkPrefix -->|Match| code
    checkExact -->|Miss| fallback["None / Raw Status"]

    classDef default stroke:#000,fill:#fff;
```
*Sources: `src/exo/shared/request_errors.py` [src/exo/shared/request_errors.py:1-126]()*

Instance removals map directly to deterministic user-facing messages via `removal_message(reason)` based on `InstanceRemovalReason` [src/exo/shared/request_errors.py:105-116]():
* `NodeLost` / `NodeLeft` $\rightarrow$ `DEVICE_LEFT` ("A device serving this model left the cluster before the reply finished.") [src/exo/shared/request_errors.py:45-107]()
* `UserStopped` $\rightarrow$ `MODEL_STOPPED` ("The model was stopped before the reply finished.") [src/exo/shared/request_errors.py:54-108]()
* `Duplicate` $\rightarrow$ `INTERRUPTED` [src/exo/shared/request_errors.py:72-109]()
* `StartFailed` $\rightarrow$ `MODEL_FAILED` [src/exo/shared/request_errors.py:69-110]()

*Sources: `src/exo/shared/request_errors.py` [src/exo/shared/request_errors.py:1-147]()*

---

## 2. Streaming Error Codes and Client Responses

When streaming responses (OpenAI-compatible, Claude, Ollama, or Responses API), errors encountered mid-stream are encapsulated within an `ErrorChunk` [src/exo/shared/types/chunks.py](). The FastAPI server and protocol adapters unpack these chunks and format them into SSE (Server-Sent Events) payloads containing the stable error code [src/exo/api/tests/test_stream_error_codes.py:65-77]().

```mermaid
graph TD
    subgraph "Code Entity Space"
    EC[ErrorChunk] -->|passed to| GCS[generate_chat_stream]
    GCS -->|parsed by| GEC[generation_error_code]
    GEC -->|embeds code| SSE[SSE Data Payload]
    end

    classDef default stroke:#000,fill:#fff;
```
*Sources: `src/exo/api/tests/test_stream_error_codes.py` [src/exo/api/tests/test_stream_error_codes.py:58-77](), `src/exo/shared/request_errors.py` [src/exo/shared/request_errors.py:119-126]()*

When an instance is abruptly terminated, the API engine calls `_close_streams_for_instance()` which broadcasts the corresponding `removal_message()` into all active generation queues associated with that instance ID [src/exo/api/tests/test_stream_error_codes.py:144-160]().

*Sources: `src/exo/api/tests/test_stream_error_codes.py` [src/exo/api/tests/test_stream_error_codes.py:1-223]()*

---

## 3. Request Resilience: Idempotency and Command Resends

To handle flaky cluster networks where a command packet might fail to reach the master node, the API client implements an automatic request resend mechanism governed by exponential backoff or configurable wait intervals (`REQUEST_RESEND_WAITS`) [src/exo/api/tests/test_request_resend.py:39-41]().

```mermaid
graph TD
    subgraph "Code Entity Space"
    API_SEND["API._send(request)"] -->|Dispatches Command| MasterQueue["Master Command Receiver"]
    API_SEND -->|Starts Wait Timer| WaitCheck{"_mark_accepted() called?"}
    WaitCheck -->|No / Timeout| Resend["Resend Command (or SendInputChunk)"]
    Resend --> API_SEND
    WaitCheck -->|Yes| Acknowledged["Stream Active / Complete"]
    end

    classDef default stroke:#000,fill:#fff;
```
*Sources: `src/exo/api/tests/test_request_resend.py` [src/exo/api/tests/test_request_resend.py:1-129]()*

Key behaviors tested in `test_request_resend.py`:
* Unacknowledged requests are re-sent up to the configured retry limit before returning an `ErrorChunk` indicating the master did not accept the command [src/exo/api/tests/test_request_resend.py:77-88]().
* Once `API._mark_accepted(command_id)` is triggered upon receiving the initial cluster event, further resends are suppressed [src/exo/api/tests/test_request_resend.py:90-99]().
* Associated input data chunks (`SendInputChunk`) are tracked alongside the primary request and re-transmitted together if delivery fails [src/exo/api/tests/test_request_resend.py:110-129]().

*Sources: `src/exo/api/tests/test_request_resend.py` [src/exo/api/tests/test_request_resend.py:1-129]()*

---

## 4. Instance Deletion and In-Flight Request Handling

A common race condition in distributed inference clusters is a chat request arriving at the master milliseconds after a user or system event has deleted the target model instance. 

In older architectures, masters applied events asynchronously through the network topology, causing a lag window where incoming requests were assigned tasks on dead runners, resulting in indefinite stream hanging [src/exo/api/tests/test_request_to_deleted_instances.py:2-10](). 

Current versions eliminate this lag:
1. The `Master` applies its generated events immediately upon decision [src/exo/master/tests/test_requests_to_deleted_instances.py:7-9]().
2. Any request targeting a deleted instance encounters an immediate termination condition, yielding `INSTANCE_GONE_BEFORE_START` ("The model instance was shut down before this request could start.") [src/exo/shared/request_errors.py:57-59]() rather than awaiting non-existent runner output.

*Sources: `src/exo/api/tests/test_request_to_deleted_instances.py` [src/exo/api/tests/test_request_to_deleted_instances.py:1-270](), `src/exo/master/tests/test_requests_to_deleted_instances.py` [src/exo/master/tests/test_requests_to_deleted_instances.py:1-291]()*

---

## 5. Cancellation and Context-Length Error Handling

### Task Cancellation
Clients can cancel active generation streams mid-flight. When a cancellation request is received:
* A `TaskCancelled` command with the target `command_id` is dispatched to the master [src/exo/master/tests/test_master_change_tasks.py:133-143]().
* The master updates the task status to `TaskStatus.Cancelled` and broadcasts a `TaskStatusUpdated` event across the cluster [src/exo/master/tests/test_master_change_tasks.py:133-143]().
* Active runner supervisors intercept the cancellation signal, halting tensor or pipeline compute steps immediately.

### Context-Length Errors
When prompts exceed the model's maximum supported sequence length:
* The inference runner detects the token overflow and emits an error string starting with `CONTEXT_LENGTH_EXCEEDED` ("This model's maximum context length is...") [src/exo/shared/request_errors.py:75-76]().
* `generation_error_code()` identifies the `"context_length_exceeded"` stable code [src/exo/shared/request_errors.py:99](), enabling API gateways to return standard HTTP 400 Bad Request responses with OpenAI-compliant error codes.

*Sources: `src/exo/shared/request_errors.py` [src/exo/shared/request_errors.py:1-147](), `src/exo/master/tests/test_master_change_tasks.py` [src/exo/master/tests/test_master_change_tasks.py:1-145]()*

---

