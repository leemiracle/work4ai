<!-- source: DeepWiki mcp.deepwiki.com · repo agentgateway/agentgateway · extra page Streaming Guardrails · fetched 2026-11-22 -->

# Streaming Guardrails

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controller/api/v1alpha1/agentgateway/ai_policy.go](controller/api/v1alpha1/agentgateway/ai_policy.go)
- [controller/pkg/agentgateway/plugins/ai_policies.go](controller/pkg/agentgateway/plugins/ai_policies.go)
- [controller/pkg/agentgateway/plugins/testdata/backendpolicy/ai.yaml](controller/pkg/agentgateway/plugins/testdata/backendpolicy/ai.yaml)
- [crates/agentgateway/src/llm/policy/azure_content_safety.rs](crates/agentgateway/src/llm/policy/azure_content_safety.rs)
- [crates/agentgateway/src/llm/policy/bedrock_guardrails.rs](crates/agentgateway/src/llm/policy/bedrock_guardrails.rs)
- [crates/agentgateway/src/llm/policy/google_model_armor.rs](crates/agentgateway/src/llm/policy/google_model_armor.rs)
- [crates/agentgateway/src/llm/policy/mod.rs](crates/agentgateway/src/llm/policy/mod.rs)
- [crates/agentgateway/src/llm/policy/moderation.rs](crates/agentgateway/src/llm/policy/moderation.rs)
- [crates/agentgateway/src/llm/policy/streaming_guardrails.rs](crates/agentgateway/src/llm/policy/streaming_guardrails.rs)
- [crates/agentgateway/src/llm/policy/tests.rs](crates/agentgateway/src/llm/policy/tests.rs)
- [crates/agentgateway/src/llm/policy/webhook.rs](crates/agentgateway/src/llm/policy/webhook.rs)

</details>



This page documents the technical implementation of streaming guardrail evaluation in agentgateway, covering windowed buffering strategies, SSE stream interception, deduplication of metrics, and third-party moderation integrations located primarily in `crates/agentgateway/src/llm/policy/streaming_guardrails.rs` [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:1-19]() and `crates/agentgateway/src/llm/policy/moderation.rs` [crates/agentgateway/src/llm/policy/moderation.rs:1-49]().

---

## 1. Purpose and Scope

When serving Large Language Models (LLMs) via Server-Sent Events (SSE) streaming, responses are generated incrementally token-by-token. Applying guardrails—such as PII detection, profanity filtering, regex-based rules, or remote webhook evaluations—to streaming responses requires balancing security with time-to-first-byte (TTFB) latency and accuracy.

Agentgateway addresses this challenge via **windowed guardrail evaluation**, implemented in `crates/agentgateway/src/llm/policy/streaming_guardrails.rs` [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:1-19](). Incoming SSE byte frames are buffered into a window until a text length threshold is reached, evaluated against a set of streaming evaluators with an overlap tail to prevent pattern splits, and then either flushed downstream or intercepted with a synthetic SSE error event signaling guardrail enforcement.

Sources:
- `crates/agentgateway/src/llm/policy/streaming_guardrails.rs` [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:1-19]()

---

## 2. Windowed Streaming Evaluation Architecture

The streaming guardrail architecture uses a buffering state machine that intercepts SSE payloads before forwarding to the client. Since guardrails need contiguous text for pattern matching and NLP models, raw SSE chunks are accumulated until a certain byte threshold triggers evaluation.

### Evaluation Lifecycle and Data Flow

```mermaid
graph TD
    "IncomingSSE"["SSE Byte Stream (Upstream)"] -->|Raw Frames| "GuardedSseBody"["GuardedSseBody State Machine"]
    "GuardedSseBody" -->|Accumulate Text Deltas| "BufferCheck"{"Threshold Reached? (DEFAULT_EVAL_THRESHOLD)"}
    "BufferCheck" -- "No" --> "GuardedSseBody"
    "BufferCheck" -- "Yes" --> "WindowGen"["evaluate_window (Overlap Tail + Pending Batch)"]
    "WindowGen" --> "Evaluators"["ResponseGuardEvaluator"]
    "Evaluators" --> "ResultCheck"{"Outcome"}
    "ResultCheck" -- "Pass / None" --> "Flush"["Flush Held Frames Downstream"]
    "ResultCheck" -- "Audit / Allowed" --> "Flush"
    "ResultCheck" -- "Blocked" --> "Intercept"["guardrail_blocked_sse_bytes"]
```
*Figure 1: Streaming guardrail evaluation lifecycle and SSE buffering.*

The flow is:

- Incoming SSE frames are intercepted by `GuardedSseBody` [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:1-19]().
- Text content from these frames is buffered until a threshold (typically 1024 bytes) is reached [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:41-45]().
- A window is constructed consisting of the last overlap tail from previously evaluated text (default 256 bytes) plus the new buffered data [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:46-49]().
- This window is passed to all registered streaming evaluators [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:64-67]().
- If all evaluators pass (or only audit), buffered frames are flushed downstream to the client [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:1-19]().
- If any evaluator blocks, the buffered frames are discarded, and a synthetic SSE error event is sent downstream to terminate the stream [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:1-19]().

This design balances latency and secure filtering but allows some possibility of missing pattern matches longer than the overlap window or spanning flushed/batched boundaries [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:1-19]().

Sources:
- `crates/agentgateway/src/llm/policy/streaming_guardrails.rs` [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:1-87]()

---

## 3. Key Components and Implementation Details

### 3.1 Windowing Parameters and Tail Extraction

Two key constants in `streaming_guardrails.rs` control buffering behavior:

| Constant | Description | Value |
|---|---|---|
| `DEFAULT_EVAL_THRESHOLD` | Number of text bytes accumulated before triggering guardrail evaluation. Larger values reduce the number of guardrail API calls but increase TTFB and potential discarded content if blocked mid-stream. [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:42-45]() | 1024 |
| `OVERLAP_BYTES` | Number of bytes from the tail of previously evaluated text prepended to each new window. Prevents pattern boundaries being missed by spanning batches. [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:47-49]() | 256 |

A helper function ensures the last `max_bytes` of UTF-8 is extracted safely, avoiding splitting multibyte characters [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:51-61]():

```rust
/// Return the last `max_bytes` of `s`, respecting UTF-8 char boundaries.
pub fn tail_chars(s: &str, max_bytes: usize) -> &str {
    if s.len() <= max_bytes {
        return s;
    }
    let mut start = s.len() - max_bytes;
    while !s.is_char_boundary(start) {
        start += 1;
    }
    &s[start..]
}
```

This is critical for maintaining well-formed UTF-8 input to guardrail evaluators [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:51-61]().

Sources:
- `crates/agentgateway/src/llm/policy/streaming_guardrails.rs` [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:41-61]()

### 3.2 `StreamingEvaluator` Trait and `ResponseGuardEvaluator`

Guardrails implement the `StreamingEvaluator` trait — an async interface that receives text windows and returns whether the content should be blocked or allowed [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:64-87]().

The concrete `ResponseGuardEvaluator` struct implements `StreamingEvaluator` for response guards and maintains [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:124-132]():

- The `ResponseGuard` configuration [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:125]().
- HTTP headers of the current request [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:127]().
- An optional original request snapshot [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:128]().
- A `GuardrailLog` for recording audit/metrics [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:129]().
- Tracking fields to deduplicate metrics per stream and track worst action seen (`Allow` < `Audit` < `Reject`) [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:130-132]().
- Honor for guardrail configured `FailureMode` (`FailOpen` or `FailClosed`) [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:146-149]().

Key parts of the evaluator lifecycle:

```mermaid
graph TD
    "StartEval"["ResponseGuardEvaluator::evaluate"] --> "CallPromptGuard"["PromptGuard::evaluate_streaming_response_window"]
    "CallPromptGuard" --> "OutcomeCheck"{"Result from Guard Evaluation"}
    "OutcomeCheck" -- "Ok(Outcome)" --> "UpdateMetrics"["Update worst_action, record audit once"]
    "OutcomeCheck" -- "Err(e)" --> "FailModeCheck"{"FailureMode"}
    "FailModeCheck" -- "FailClosed" --> "RejectAction"["Return Blocked Outcome"]
    "FailModeCheck" -- "FailOpen" --> "AllowAction"["Log warning, return None (allow)"]
```

- It calls prompt guards to evaluate the incoming window text [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:159-166]().
- On success updates worst action state, and records audit metrics only once per stream [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:169-172]().
- On error, depending on failure mode, it either rejects (`FailClosed`) or logs a warning and allows the content (`FailOpen`) [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:174-187]().
- On drop, it records the final guardrail outcome as metrics [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:140-144]().

The evaluator implementation ensures single metric emission per stream for audit/fail open, preventing metric explosion due to many small windows [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:124-193]().

Sources:
- `crates/agentgateway/src/llm/policy/streaming_guardrails.rs` [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:124-193]()

### 3.3 `GuardedSseBody` — SSE Stream Buffering and Interception

While not fully shown in the snippet, `GuardedSseBody` is a key struct implementing the actual streaming interception of SSE byte frames [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:1-19]().

Its core responsibilities include:

- Receiving SSE frames streaming from the upstream LLM backend [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:1-19]().
- Buffering incoming token text until the evaluation threshold is met [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:1-19]().
- Managing an overlap tail window from previous evaluations [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:1-19]().
- Invoking `evaluate_window()` to check guardrails on the current text window [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:64-87]().
- Flushing buffered frames if allowed or discarding them and emitting synthetic SSE error frames if blocked [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:1-19]().

The buffering ensures that patterns spanning across incoming SSE frame boundaries are still evaluated correctly by providing a sliding overlapping window [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:1-19]().

Sources:
- `crates/agentgateway/src/llm/policy/streaming_guardrails.rs` [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:1-203]()

---

## 4. Synthetic SSE Error Injection on Block

When a streaming guardrail blocks content, it cannot retract what was already flushed downstream (since SSE streams are unidirectional) [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:1-19](). The implementation discards only buffered frames yet to be sent and sends a synthetic SSE error event as a replacement [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:202-205]():

```rust
fn guardrail_blocked_sse_bytes(body: Bytes) -> Bytes {
    let message = String::from_utf8_lossy(&body);
    let event = serde_json::json!({
        "error": {
            "type": "guardrail_blocked",
            "code": "guardrail_intervention",
            "message": message,
        }
    });
    Bytes::from(format!("data: {event}\n\n"))
}
```

This event is an SSE `data:` message compliant with common streaming LLM protocols signalling termination due to a guardrail intervention [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:202-205]().

Sources:
- `crates/agentgateway/src/llm/policy/streaming_guardrails.rs` [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:202-215]()

---

## 5. Integration with Moderation and Third-Party Guardrails

Agentgateway supports various guardrail implementations which can be used synchronously or asynchronously as streaming evaluators:

- OpenAI Moderation integration is implemented in `crates/agentgateway/src/llm/policy/moderation.rs` [crates/agentgateway/src/llm/policy/moderation.rs:1-49]().
- AWS Bedrock Guardrails support in `bedrock_guardrails.rs` [crates/agentgateway/src/llm/policy/bedrock_guardrails.rs:1-216]().
- Google Model Armor [crates/agentgateway/src/llm/policy/google_model_armor.rs:1-220]() and Azure Content Safety [crates/agentgateway/src/llm/policy/azure_content_safety.rs:1-214]() integrations with specialized API request/response handling.
- Webhook-based guardrails [crates/agentgateway/src/llm/policy/mod.rs:1-80]() can also be configured to evaluate streaming responses.

### Example: OpenAI Moderation API Integration

The async function `send_request()` in `moderation.rs` sends a moderation check request [crates/agentgateway/src/llm/policy/moderation.rs:10-15]():

```rust
pub async fn send_request(
	content: Vec<String>,
	claims: Option<Claims>,
	client: &PolicyClient,
	moderation: &Moderation,
) -> anyhow::Result<async_openai::types::moderations::CreateModerationResponse>
```

- Extracts user prompt text.
- Builds an HTTP POST moderation request to the OpenAI moderation endpoint [crates/agentgateway/src/llm/policy/moderation.rs:25-28]().
- Adds TLS and authorization backend policies [crates/agentgateway/src/llm/policy/moderation.rs:20-23]().
- Sends the request asynchronously through the gateway outbound transport [crates/agentgateway/src/llm/policy/moderation.rs:42-45]().
- Parses the moderation response JSON [crates/agentgateway/src/llm/policy/moderation.rs:46-47]().

This modular API abstraction allows transparent extension to other policies and guardrail mechanisms, seamlessly integrated with streaming evaluations [crates/agentgateway/src/llm/policy/moderation.rs:10-49]().

Sources:
- `crates/agentgateway/src/llm/policy/moderation.rs` [crates/agentgateway/src/llm/policy/moderation.rs:1-49]()
- `crates/agentgateway/src/llm/policy/mod.rs` [crates/agentgateway/src/llm/policy/mod.rs:1-80]()
- `crates/agentgateway/src/llm/policy/bedrock_guardrails.rs` [crates/agentgateway/src/llm/policy/bedrock_guardrails.rs:1-216]()
- `crates/agentgateway/src/llm/policy/google_model_armor.rs` [crates/agentgateway/src/llm/policy/google_model_armor.rs:1-220]()
- `crates/agentgateway/src/llm/policy/azure_content_safety.rs` [crates/agentgateway/src/llm/policy/azure_content_safety.rs:1-214]()

---

## 6. Summary Diagram: Natural Language to Guardrail Code Flow

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        "NL_IncomingStream"["LLM SSE Stream"]
        "NL_Buffer"["Buffered SSE Frames"]
        "NL_EvalWindow"["Windowed Text with Overlap Tail"]
        "NL_Guardrails"["Streaming Guardrail Evaluation"]
        "NL_Outcome"["Guardrail Outcome: Pass, Audit, Block"]
        "NL_Client"["Client SSE Stream"]
    end

    subgraph "CodeEntitySpace"
        "GB"["GuardedSseBody (streaming_guardrails.rs)"]
        "EvalFn"["evaluate_window()"]
        "Evaluator"["ResponseGuardEvaluator"]
        "LogMetrics"["Policy::record_guardrail_trip()"]
        "SSE_Error"["guardrail_blocked_sse_bytes()"]
        "ClientCall"["PolicyClient outbound call"]
        "ModerationAPI"["moderation::send_request()"]
        "BedrockGuardrailsAPI"["bedrock_guardrails::send_request()"]
        "GoogleModelArmorAPI"["google_model_armor::send_request()"]
    end

    "NL_IncomingStream" --> "GB"
    "GB" --> "NL_Buffer"
    "NL_Buffer" --> "NL_EvalWindow"
    "NL_EvalWindow" --> "EvalFn"
    "EvalFn" --> "Evaluator"
    "Evaluator" --> "LogMetrics"
    "EvalFn" --> "NL_Outcome"
    "NL_Outcome" -- pass --> "NL_Client"
    "NL_Outcome" -- block --> "SSE_Error"
    "SSE_Error" --> "NL_Client"

    "Evaluator" -->|Calls| "ClientCall"
    "ClientCall" -->|Calls| "ModerationAPI"
    "ClientCall" -->|Calls| "BedrockGuardrailsAPI"
    "ClientCall" -->|Calls| "GoogleModelArmorAPI"
```

*Figure 2: Mapping of the streaming guardrail natural language data flow to key code entities.*

Sources:
- `crates/agentgateway/src/llm/policy/streaming_guardrails.rs` [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:1-193]()
- `crates/agentgateway/src/llm/policy/moderation.rs` [crates/agentgateway/src/llm/policy/moderation.rs:1-49]()

---

## 7. References and Related Modules

- `crates/agentgateway/src/llm/policy/streaming_guardrails.rs` [crates/agentgateway/src/llm/policy/streaming_guardrails.rs]() — Core streaming guardrail buffering, window evaluation, and SSE interception.
- `crates/agentgateway/src/llm/policy/moderation.rs` [crates/agentgateway/src/llm/policy/moderation.rs]() — OpenAI moderation API integration.
- `crates/agentgateway/src/llm/policy/mod.rs` [crates/agentgateway/src/llm/policy/mod.rs]() — Policy core abstractions, helper traits, and enums.
- `crates/agentgateway/src/llm/policy/bedrock_guardrails.rs` [crates/agentgateway/src/llm/policy/bedrock_guardrails.rs]() — AWS Bedrock Guardrails integration.
- `crates/agentgateway/src/llm/policy/google_model_armor.rs` [crates/agentgateway/src/llm/policy/google_model_armor.rs]() — Google Model Armor integration.
- `crates/agentgateway/src/llm/policy/azure_content_safety.rs` [crates/agentgateway/src/llm/policy/azure_content_safety.rs]() — Azure Content Safety integration.

Sources:
- `crates/agentgateway/src/llm/policy/streaming_guardrails.rs` [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:1-203]()
- `crates/agentgateway/src/llm/policy/moderation.rs` [crates/agentgateway/src/llm/policy/moderation.rs:1-49]()
- `crates/agentgateway/src/llm/policy/mod.rs` [crates/agentgateway/src/llm/policy/mod.rs:1-80]()
- `crates/agentgateway/src/llm/policy/bedrock_guardrails.rs` [crates/agentgateway/src/llm/policy/bedrock_guardrails.rs:1-216]()
- `crates/agentgateway/src/llm/policy/google_model_armor.rs` [crates/agentgateway/src/llm/policy/google_model_armor.rs:1-220]()
- `crates/agentgateway/src/llm/policy/azure_content_safety.rs` [crates/agentgateway/src/llm/policy/azure_content_safety.rs:1-214]()

---

# Appendix: Key Function and Struct Summaries

| Code Entity | Description | Location |
|---|---|---|
| `GuardedSseBody` | SSE stream interceptor that buffers token frames and manages windowed evaluation. | `streaming_guardrails.rs` [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:1-19]() |
| `evaluate_window` | Runs all `StreamingEvaluator`s on the provided text window and returns block outcome if any. | `streaming_guardrails.rs` [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:64-87]() |
| `make_evaluator` | Factory building a `StreamingEvaluator` from a `ResponseGuard`. | `streaming_guardrails.rs` [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:107-122]() |
| `ResponseGuardEvaluator` | `StreamingEvaluator` implementation capturing state, dedup metrics, and guard eval logic. | `streaming_guardrails.rs` [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:124-193]() |
| `guardrail_blocked_sse_bytes` | Constructs a synthetic SSE error frame for blocked streaming content. | `streaming_guardrails.rs` [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:202-205]() |
| `send_request` (OpenAI moderation) | Sends content moderation request, handles response and errors. | `moderation.rs` [crates/agentgateway/src/llm/policy/moderation.rs:10-49]() |

Sources:
- `crates/agentgateway/src/llm/policy/streaming_guardrails.rs` [crates/agentgateway/src/llm/policy/streaming_guardrails.rs:1-215]()
- `crates/agentgateway/src/llm/policy/moderation.rs` [crates/agentgateway/src/llm/policy/moderation.rs:1-49]()

---

