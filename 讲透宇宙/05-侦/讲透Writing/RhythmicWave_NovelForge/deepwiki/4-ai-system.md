<!-- source: DeepWiki mcp.deepwiki.com · repo RhythmicWave/NovelForge · page 4 AI System · fetched 2026-11-12 -->

# AI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/endpoints/ai.py
- backend/app/services/ai/core/llm_service.py
- backend/app/services/ai/generation/continuation_context_service.py

</details>



This page provides an overview of the AI subsystem: how LLMs are configured and instantiated, the `ChatModel` factory pattern, quota tracking, and the three main generation pathways exposed via the `/ai` API router.

Detailed coverage of each concern is split across child pages:
- For LLM provider configuration, see [LLM Configuration](#4.1)
- For the `/ai/generate` and `/ai/generate/continuation` endpoints, see [Content Generation Endpoints](#4.2)
- For the instruction-stream generation flow, see [Instruction Stream Generation](#4.3)
- For the assistant chat interface, see [Inspiration Assistant](#4.4) and [Assistant Tools](#4.5)
- For workflow code generation, see [Workflow Agent](#4.6)

---

## Subsystem Layout

All AI backend code lives under `backend/app/services/ai/` and is exposed through the FastAPI router at `backend/app/api/endpoints/ai.py`.

**Module map:**

| Module | Path | Role |
|---|---|---|
| API router | `backend/app/api/endpoints/ai.py` | HTTP endpoints, request validation, SSE responses |
| LLM service | `backend/app/services/ai/core/llm_service.py` | Orchestrates structured and streaming generation |
| ChatModel factory | `backend/app/services/ai/core/chat_model_factory.py` | Instantiates LangChain `ChatModel` from config |
| Quota manager | `backend/app/services/ai/core/quota_manager.py` | Pre-checks and records token/call usage |
| Token utilities | `backend/app/services/ai/core/token_utils.py` | `calc_input_tokens`, `estimate_tokens` |
| Instruction generator | `backend/app/services/ai/generation/instruction_generator.py` | Emits atomic JSON instruction stream |
| Instruction validator | `backend/app/services/ai/generation/instruction_validator.py` | Validates and applies each instruction |
| Prompt builder | `backend/app/services/ai/generation/prompt_builder.py` | Assembles system prompt for instruction-stream mode |
| Structured runtime | `backend/app/services/ai/generation/structured_runtime.py` | `generate_structured_via_instruction_flow_model` |
| Continuation context | `backend/app/services/ai/generation/continuation_context_service.py` | Enriches continuation requests with facts subgraph |

**Module dependency diagram:**

```mermaid
graph TD
    router["ai.py\n(APIRouter)"]
    llm_svc["llm_service.py"]
    factory["chat_model_factory.py\nbuild_chat_model()"]
    quota["quota_manager.py\nprecheck_quota() / record_usage()"]
    tokens["token_utils.py\ncalc_input_tokens() / estimate_tokens()"]
    instr_gen["instruction_generator.py\ngenerate_instruction_stream()"]
    instr_val["instruction_validator.py\nvalidate_instruction() / apply_instruction()"]
    prompt_bld["prompt_builder.py\nbuild_instruction_system_prompt()"]
    struct_rt["structured_runtime.py\ngenerate_structured_via_instruction_flow_model()"]
    cont_ctx["continuation_context_service.py\nenrich_continuation_context_info()"]

    router --> llm_svc
    router --> instr_gen
    router --> prompt_bld
    router --> cont_ctx

    llm_svc --> factory
    llm_svc --> quota
    llm_svc --> tokens
    llm_svc --> struct_rt

    instr_gen --> instr_val
    instr_gen --> factory
    instr_gen --> quota

    struct_rt --> factory
    struct_rt --> quota
```

Sources: [backend/app/api/endpoints/ai.py:1-32](), [backend/app/services/ai/core/llm_service.py:1-22]()

---

## Three Generation Pathways

The router exposes three distinct generation routes, each targeting a different use case.

**Generation pathway overview:**

```mermaid
flowchart LR
    subgraph "POST /ai/generate"
        G1["GeneralAIRequest"] --> G2["compose_full_schema()"]
        G2 --> G3["build_model_from_json_schema()"]
        G3 --> G4["llm_service.generate_structured()"]
        G4 --> G5["ApiResponse (JSON)"]
    end

    subgraph "POST /ai/generate/continuation"
        C1["ContinuationRequest"] --> C2["enrich_continuation_context_info()"]
        C2 --> C3["llm_service.generate_continuation_streaming()"]
        C3 --> C4["StreamingResponse (SSE)\nor ApiResponse"]
    end

    subgraph "POST /ai/generate/stream"
        S1["InstructionGenerateRequest"] --> S2["compose_full_schema()"]
        S2 --> S3["build_instruction_system_prompt()"]
        S3 --> S4["generate_instruction_stream()"]
        S4 --> S5["StreamingResponse (SSE)\natomic JSON instructions"]
    end
```

Sources: [backend/app/api/endpoints/ai.py:135-358]()

### `/ai/generate` — Structured Generation

Used for card content generation. The endpoint:

1. Assembles a full JSON schema via `compose_full_schema` (merges card-type `$defs` with the submitted schema).
2. Optionally strips fields marked `x-ai-exclude` with `filter_schema_for_ai`.
3. Builds a dynamic Pydantic model using `build_model_from_json_schema`.
4. Loads and knowledge-injects the named prompt via `prompt_service.inject_knowledge`.
5. Calls `llm_service.generate_structured` with the composed system prompt and dynamic output type.
6. On success, emits `generate.finished` to trigger downstream workflows.

Key request fields from `GeneralAIRequest`: `input`, `llm_config_id`, `prompt_name`, `response_model_schema`, `exclude_ai_fields`, `max_tokens`, `temperature`, `timeout`.

Sources: [backend/app/api/endpoints/ai.py:135-210]()

### `/ai/generate/continuation` — Streaming Chapter Continuation

Used by the Chapter Editor for streaming prose generation. The endpoint:

1. Loads the system prompt by `prompt_name` and injects the knowledge base.
2. Calls `enrich_continuation_context_info` to auto-assemble a facts subgraph from the relation graph and merge it into `context_info`.
3. For streaming mode (`request.stream == True`): performs a quota pre-check with `llm_config_service.can_consume`, then streams tokens via `llm_service.generate_continuation_streaming` wrapped in an SSE `StreamingResponse`.
4. For non-streaming mode: collects all chunks and returns a single `ContinuationResponse`.
5. Emits `generate.finished` after streaming completes.

Sources: [backend/app/api/endpoints/ai.py:212-280](), [backend/app/services/ai/generation/continuation_context_service.py:45-80]()

### `/ai/generate/stream` — Instruction Stream Generation

Used for real-time card editing in the frontend's `InstructionExecutor`. The endpoint emits a stream of atomic JSON instructions rather than a single structured object. The endpoint:

1. Runs `compose_full_schema` on the submitted schema.
2. Loads and knowledge-injects the optional `prompt_template`.
3. Calls `build_instruction_system_prompt` to produce a system prompt that embeds both the card prompt and the instruction protocol specification.
4. Calls `generate_instruction_stream`, which yields SSE events of the form `data: {json}\n\n`.

See [Instruction Stream Generation](#4.3) for the full validation and auto-correction loop.

Sources: [backend/app/api/endpoints/ai.py:290-358]()

---

## ChatModel Factory Pattern

All three pathways ultimately construct a LangChain `ChatModel` instance through the single function `build_chat_model` in `backend/app/services/ai/core/chat_model_factory.py`. This function reads an `LLMConfig` record by its ID, selects the correct LangChain provider class, and instantiates it with the resolved API key, base URL, model name, and runtime parameters (`temperature`, `max_tokens`, `timeout`).

This indirection means that callers never reference a provider directly; swapping a config record changes the model used throughout all pathways.

**Invocation signatures (from `llm_service.py`):**

```
build_chat_model(
    session=session,
    llm_config_id=...,
    temperature=...,
    max_tokens=...,
    timeout=...,
)
```

For structured generation, the result is wrapped: `model.with_structured_output(output_type)`.  
For streaming generation, it is invoked as: `model.astream(messages)`.

Sources: [backend/app/services/ai/core/llm_service.py:124-132](), [backend/app/services/ai/core/llm_service.py:264-270]()

---

## Quota and Usage Tracking

Every LLM call goes through a two-phase accounting mechanism:

| Phase | Function | When |
|---|---|---|
| Pre-check | `precheck_quota(session, llm_config_id, input_tokens, need_calls)` | Before any LLM call |
| Record | `record_usage(session, llm_config_id, in_tokens, out_tokens, calls, aborted)` | After completion or on cancellation |

Token counts are estimated before the call with `calc_input_tokens(system_prompt, user_prompt)`, and output tokens are estimated after with `estimate_tokens(text)`.

If `precheck_quota` returns `(False, reason)`, the request raises a `ValueError` that the endpoint converts to an HTTP 400 response before any network call is made.

On `asyncio.CancelledError` (client disconnect during streaming), usage is still recorded with `aborted=True` to track partial consumption.

See [LLM Configuration](#4.1) for the `LLMConfig` fields that define token and call limits, and how usage resets are managed.

Sources: [backend/app/services/ai/core/llm_service.py:111-119](), [backend/app/services/ai/core/llm_service.py:145-162](), [backend/app/services/ai/core/llm_service.py:253-261](), [backend/app/services/ai/core/llm_service.py:305-314]()

---

## Event Integration

After every successful generation, the AI endpoints emit the `generate.finished` event via `emit_event` from `app.core`. This event carries:

- `session` — the current database session
- `card` — the `Card` instance being generated for (or `None` for continuations)
- `project_id` — the project the generation belongs to

Registered workflow listeners on `generate.finished` are thereby triggered automatically. See the [Workflow System](#7) for how event-driven workflows are registered and executed.

Sources: [backend/app/api/endpoints/ai.py:192-209](), [backend/app/api/endpoints/ai.py:253-258]()

---

## Data Flow Summary

**Structured generation call trace:**

```mermaid
sequenceDiagram
    participant FE as "Frontend"
    participant EP as "ai.py endpoint"
    participant PS as "prompt_service"
    participant LS as "llm_service.py"
    participant QM as "quota_manager.py"
    participant CF as "chat_model_factory.py"
    participant LLM as "LangChain ChatModel"

    FE->>EP: "POST /ai/generate (GeneralAIRequest)"
    EP->>PS: "get_prompt_by_name() + inject_knowledge()"
    EP->>LS: "generate_structured()"
    LS->>QM: "precheck_quota()"
    LS->>CF: "build_chat_model()"
    CF-->>LS: "ChatModel instance"
    LS->>LLM: "model.with_structured_output().ainvoke()"
    LLM-->>LS: "Pydantic model instance"
    LS->>QM: "record_usage()"
    LS-->>EP: "structured result"
    EP-->>FE: "ApiResponse(data=result)"
```

Sources: [backend/app/api/endpoints/ai.py:135-210](), [backend/app/services/ai/core/llm_service.py:96-191]()

---

