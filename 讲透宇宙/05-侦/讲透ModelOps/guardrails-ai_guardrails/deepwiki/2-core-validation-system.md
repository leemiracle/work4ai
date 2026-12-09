<!-- source: DeepWiki mcp.deepwiki.com · repo guardrails-ai/guardrails · page 2 Core Validation System · fetched 2026-11-28 -->

# Core Validation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [guardrails/api_client.py](guardrails/api_client.py)
- [guardrails/async_guard.py](guardrails/async_guard.py)
- [guardrails/guard.py](guardrails/guard.py)
- [guardrails/llm_providers.py](guardrails/llm_providers.py)
- [guardrails/run/async_runner.py](guardrails/run/async_runner.py)
- [guardrails/run/async_stream_runner.py](guardrails/run/async_stream_runner.py)
- [guardrails/run/runner.py](guardrails/run/runner.py)
- [guardrails/run/stream_runner.py](guardrails/run/stream_runner.py)
- [guardrails/validator_base.py](guardrails/validator_base.py)
- [tests/integration_tests/test_streaming.py](tests/integration_tests/test_streaming.py)

</details>



This document describes the central validation engine of Guardrails, including the Guard orchestration layer, the Validator system, execution runners, and the validation lifecycle. The Core Validation System is responsible for calling LLMs, parsing their outputs, executing validators, handling validation failures, and managing re-asks when validation fails.

For information about schema definition and type systems, see [Schema System](#3). For details on the Validator Hub and package management, see [Guardrails Hub Ecosystem](#4). For advanced history tracking and telemetry, see [Advanced Topics](#8).

---

## System Architecture Overview

The Core Validation System is built around three primary components: **Guards** (orchestration), **Validators** (validation logic), and **Runners** (execution engines). Guards coordinate the entire validation workflow, Validators implement validation rules, and Runners manage the LLM call and validation iteration loops.

### Core Components Mapping

```mermaid
graph TB
    subgraph "User Entry Points"
        GuardClass["Guard<br/>(guardrails/guard.py)"]
        AsyncGuardClass["AsyncGuard<br/>(guardrails/async_guard.py)"]
    end
    
    subgraph "Validation Logic"
        ValidatorBase["Validator<br/>(guardrails/validator_base.py)"]
        ValidatorRegistry["validators_registry<br/>(validator_base.py:536)"]
        ValidatorService["validator_service<br/>(guardrails/validator_service/)"]
    end
    
    subgraph "Execution Engines"
        RunnerClass["Runner<br/>(guardrails/run/runner.py)"]
        StreamRunnerClass["StreamRunner<br/>(guardrails/run/stream_runner.py)"]
        AsyncRunnerClass["AsyncRunner<br/>(guardrails/run/async_runner.py)"]
        AsyncStreamRunnerClass["AsyncStreamRunner<br/>(guardrails/run/async_stream_runner.py)"]
    end
    
    subgraph "LLM Integration"
        LLMProviders["LLM Provider Callables<br/>(guardrails/llm_providers.py)"]
        PromptCallableBase["PromptCallableBase<br/>(llm_providers.py:23)"]
        AsyncPromptCallableBase["AsyncPromptCallableBase<br/>(llm_providers.py:587)"]
    end
    
    subgraph "Validation Results"
        ValidationOutcome["ValidationOutcome<br/>(classes/validation_outcome.py)"]
        ValidationResult["ValidationResult<br/>(classes/validation/)"]
        ReAsk["ReAsk / FieldReAsk / SkeletonReAsk<br/>(actions/reask.py)"]
    end
    
    GuardClass --> RunnerClass
    GuardClass --> StreamRunnerClass
    AsyncGuardClass --> AsyncRunnerClass
    AsyncGuardClass --> AsyncStreamRunnerClass
    
    RunnerClass --> ValidatorService
    StreamRunnerClass --> ValidatorService
    AsyncRunnerClass --> ValidatorService
    AsyncStreamRunnerClass --> ValidatorService
    
    ValidatorService --> ValidatorBase
    ValidatorBase --> ValidatorRegistry
    
    RunnerClass --> LLMProviders
    StreamRunnerClass --> LLMProviders
    AsyncRunnerClass --> LLMProviders
    AsyncStreamRunnerClass --> LLMProviders
    
    LLMProviders --> PromptCallableBase
    LLMProviders --> AsyncPromptCallableBase
    
    RunnerClass --> ValidationOutcome
    ValidatorBase --> ValidationResult
    ValidationResult --> ReAsk
```

**Sources:** [guardrails/guard.py](), [guardrails/async_guard.py](), [guardrails/validator_base.py](), [guardrails/run/runner.py](), [guardrails/run/stream_runner.py](), [guardrails/llm_providers.py]()

---

## Guard: The Orchestration Layer

The `Guard` class is the primary user-facing interface for Guardrails. It encapsulates the validation configuration, manages the execution lifecycle, and provides factory methods for different schema types.

### Guard Initialization Patterns

The Guard class supports multiple initialization patterns:

| Pattern | Factory Method | Purpose |
|---------|---------------|---------|
| RAIL File | `Guard.for_rail(rail_file)` | Load schema from `.rail` XML file |
| RAIL String | `Guard.for_rail_string(rail_string)` | Parse schema from RAIL XML string |
| Pydantic Model | `Guard.for_pydantic(output_class)` | Use Pydantic BaseModel as schema |
| String Validation | `Guard.for_string(validators)` | Validate string outputs |
| Programmatic | `Guard().use(validator)` | Build schema by chaining validators |

**Sources:** [guardrails/guard.py:418-687]()

### Guard Internal State

```mermaid
graph LR
    subgraph "Guard State"
        OutputSchema["output_schema: ModelSchema<br/>(guard.py:124)"]
        Validators["validators: List[ValidatorReference]<br/>(guard.py:123)"]
        ValidatorMap["_validator_map: ValidatorMap<br/>(guard.py:195)"]
        ValidatorList["_validators: List[Validator]<br/>(guard.py:196)"]
        OutputType["_output_type: OutputTypes<br/>(guard.py:197)"]
        ExecOpts["_exec_opts: GuardExecutionOptions<br/>(guard.py:198)"]
        History["history: Stack[Call]<br/>(guard.py:125)"]
    end
    
    subgraph "Configuration"
        NumReasks["_num_reasks: Optional[int]<br/>(guard.py:190)"]
        Tracer["_tracer: Optional[Tracer]<br/>(guard.py:199)"]
        BaseModel["_base_model: Optional[ModelOrListOfModels]<br/>(guard.py:192)"]
    end
    
    Validators --> ValidatorMap
    ValidatorMap --> ValidatorList
    OutputSchema --> OutputType
```

The Guard maintains two representations of validators:
- **`validators`**: Serialized `ValidatorReference` objects for persistence and API transport
- **`_validator_map`**: Runtime validator instances organized by the field path they validate
- **`_validators`**: Flattened list of all validator instances

**Sources:** [guardrails/guard.py:123-208]()

### Guard Execution Flow

The `__call__` method is the main execution entry point:

```mermaid
sequenceDiagram
    participant User
    participant Guard
    participant _execute
    participant _exec
    participant Runner
    participant ValidationOutcome
    
    User->>Guard: __call__(llm_api, messages, num_reasks)
    Guard->>Guard: trace_guard_execution wrapper
    Guard->>_execute: Execute with context isolation
    _execute->>_execute: _fill_validator_map()
    _execute->>_execute: _fill_validators()
    _execute->>_execute: verify_metadata_requirements()
    
    alt Server-side execution
        _execute->>_execute: _call_server()
    else Local execution
        _execute->>_execute: Create Call log
        _execute->>_exec: Execute locally
        _exec->>_exec: get_llm_ask() to wrap LLM
        
        alt Streaming enabled
            _exec->>Runner: Create StreamRunner
        else Batch mode
            _exec->>Runner: Create Runner
        end
        
        Runner-->>_exec: Call log
        _exec-->>_execute: ValidationOutcome
    end
    
    _execute-->>Guard: Result
    Guard-->>User: ValidationOutcome
```

**Sources:** [guardrails/guard.py:881-932](), [guardrails/guard.py:689-812](), [guardrails/guard.py:814-879]()

### Key Guard Methods

| Method | Line Reference | Purpose |
|--------|---------------|---------|
| `__call__()` | [guard.py:882-932]() | Main execution entry point with LLM API |
| `parse()` | [guard.py:935-988]() | Parse and validate known LLM output without calling LLM |
| `configure()` | [guard.py:258-282]() | Set runtime options (num_reasks, tracer, metrics) |
| `use()` | [guard.py:1146-1192]() | Add a validator to the Guard |
| `use_many()` | [guard.py:1194-1238]() | Add multiple validators at once |
| `_fill_validator_map()` | [guard.py:331-355]() | Instantiate validators from references |

**Sources:** [guardrails/guard.py]()

---

## AsyncGuard: Asynchronous Validation

`AsyncGuard` extends `Guard` to support asynchronous LLM APIs and validation. It inherits most Guard functionality but overrides execution methods to use async/await patterns.

### AsyncGuard Execution Model

```mermaid
graph TB
    AsyncGuardCall["AsyncGuard.__call__()<br/>(async_guard.py:386)"]
    AsyncExecute["async _execute()<br/>(async_guard.py:165)"]
    AsyncExec["async _exec()<br/>(async_guard.py:295)"]
    
    AsyncGuardCall --> AsyncExecute
    AsyncExecute --> AsyncExec
    
    AsyncExec --> ServerCall["_call_server()<br/>(async_guard.py:240)"]
    AsyncExec --> AsyncRunnerChoice{"Streaming?"}
    
    AsyncRunnerChoice -->|Yes| AsyncStreamRunner["AsyncStreamRunner<br/>(async_guard.py:337)"]
    AsyncRunnerChoice -->|No| AsyncRunner["AsyncRunner<br/>(async_guard.py:361)"]
    
    AsyncStreamRunner --> AsyncIterator["AsyncIterator[ValidationOutcome]<br/>(async_guard.py:359)"]
    AsyncRunner --> AwaitableOutcome["Awaitable[ValidationOutcome]<br/>(async_guard.py:380)"]
```

Key differences from synchronous Guard:
- Uses `async def` for all execution methods
- Returns `Awaitable[ValidationOutcome]` or `AsyncIterator[ValidationOutcome]`
- Delegates to `AsyncRunner` or `AsyncStreamRunner`
- Supports async LLM APIs like `litellm.acompletion`

**Sources:** [guardrails/async_guard.py:48-503]()

---

## Validator System

The Validator system provides the core validation logic. Every validator inherits from the `Validator` base class and implements the `_validate()` method.

### Validator Base Class Structure

```mermaid
classDiagram
    class Validator {
        +str rail_alias
        +bool run_in_separate_process
        +bool override_value_on_pass
        +List[str] required_metadata_keys
        +Union[OnFailAction, Callable] on_fail_descriptor
        +Optional[Callable] on_fail_method
        
        +__init__(on_fail, **kwargs)
        +validate(value, metadata) ValidationResult
        +async_validate(value, metadata) ValidationResult
        +validate_stream(chunk, metadata) Optional[ValidationResult]
        +async_validate_stream(chunk, metadata) Optional[ValidationResult]
        
        #_validate(value, metadata) ValidationResult
        #_inference(model_input) Any
        #_inference_local(model_input) Any
        #_inference_remote(model_input) Any
        #_chunking_function(chunk) List[str]
    }
    
    class ValidationResult {
        <<abstract>>
    }
    
    class PassResult {
        +Optional[Any] validated_chunk
        +Optional[Any] value_override
    }
    
    class FailResult {
        +Optional[Any] validated_chunk
        +str error_message
        +Optional[List[ErrorSpan]] error_spans
        +Optional[str] fix_value
    }
    
    ValidationResult <|-- PassResult
    ValidationResult <|-- FailResult
    Validator --> ValidationResult
```

**Sources:** [guardrails/validator_base.py:94-533]()

### Validator Registration

Validators are registered using the `@register_validator` decorator, which adds them to the global `validators_registry`:

```python
@register_validator(name="my-validator", data_type=["string", "list"])
class MyValidator(Validator):
    def _validate(self, value: Any, metadata: Dict[str, Any]) -> ValidationResult:
        # Implementation
        pass
```

The registration system:
- Maps validator names (rail_alias) to validator classes
- Associates validators with supported data types
- Enables dynamic validator loading from the Hub

**Sources:** [guardrails/validator_base.py:552-592](), [guardrails/validator_base.py:536-537]()

### OnFail Actions

Validators support multiple failure handling strategies via the `on_fail` parameter:

| OnFailAction | Behavior | Implementation |
|--------------|----------|----------------|
| `EXCEPTION` | Raise exception immediately | Default behavior |
| `NOOP` | Return failed value unchanged | Pass through |
| `FIX` | Apply automatic correction | Use `fix_value` from FailResult |
| `FILTER` | Remove failed value from output | Filter out field/element |
| `REFRAIN` | Stop generation entirely | Return empty response |
| `REASK` | Re-prompt LLM with failure info | Trigger re-ask iteration |
| `CUSTOM` | Execute custom function | Call user-provided callable |

**Sources:** [guardrails/validator_base.py:142-158](), [guardrails/types/on_fail.py]()

### Streaming Validation

Validators can validate streaming LLM outputs chunk-by-chunk using `validate_stream()`:

```mermaid
sequenceDiagram
    participant StreamRunner
    participant Validator
    participant ChunkBuffer
    
    loop For each LLM chunk
        StreamRunner->>Validator: validate_stream(chunk, metadata)
        Validator->>ChunkBuffer: accumulated_chunks.append(chunk)
        Validator->>Validator: _chunking_function(accumulated_text)
        
        alt Enough chunks accumulated
            Validator->>Validator: validate(chunk_to_validate, metadata)
            Validator-->>StreamRunner: ValidationResult
        else Not enough chunks
            Validator-->>StreamRunner: None (continue accumulating)
        end
    end
```

The chunking strategy (controlled by `_chunking_function()`) determines when enough text has accumulated for validation. The default implementation splits on sentence boundaries.

**Sources:** [guardrails/validator_base.py:292-367](), [guardrails/validator_base.py:41-90]()

---

## Execution Pipeline: Runners

Runners orchestrate the complete validation lifecycle: preparing inputs, calling the LLM, parsing outputs, executing validators, and managing re-asks. There are four runner implementations:

| Runner | File | Async | Streaming | Purpose |
|--------|------|-------|-----------|---------|
| `Runner` | [run/runner.py]() | No | No | Synchronous batch validation |
| `StreamRunner` | [run/stream_runner.py]() | No | Yes | Synchronous streaming validation |
| `AsyncRunner` | [run/async_runner.py]() | Yes | No | Asynchronous batch validation |
| `AsyncStreamRunner` | [run/async_stream_runner.py]() | Yes | Yes | Asynchronous streaming validation |

### Runner Architecture

```mermaid
graph TB
    subgraph "Runner State"
        OutputSchema["output_schema: Dict"]
        OutputType["output_type: OutputTypes"]
        ValidationMap["validation_map: ValidatorMap"]
        Messages["messages: List[Dict]"]
        API["api: PromptCallableBase"]
        NumReasks["num_reasks: int"]
    end
    
    subgraph "Execution Methods"
        Call["__call__(call_log, prompt_params)<br/>(runner.py:143)"]
        Step["step(index, output_schema, call_log)<br/>(runner.py:205)"]
        Prepare["prepare(call_log, attempt_number)<br/>(runner.py:377)"]
        CallLLM["call(messages, api, output)<br/>(runner.py:403)"]
        Parse["parse(output, output_schema)<br/>(runner.py:436)"]
        Validate["validate(iteration, attempt_number)<br/>(runner.py:443)"]
        Introspect["introspect(validated_output)<br/>(runner.py:482)"]
        PrepareToLoop["prepare_to_loop(reasks, output_schema)<br/>(runner.py:499)"]
    end
    
    Call --> Step
    Step --> Prepare
    Step --> CallLLM
    Step --> Parse
    Step --> Validate
    Step --> Introspect
    Call --> PrepareToLoop
```

**Sources:** [guardrails/run/runner.py:40-526]()

### Validation Lifecycle

The complete lifecycle for a single iteration:

```mermaid
sequenceDiagram
    participant Guard
    participant Runner
    participant LLMProvider
    participant ValidatorService
    participant Validator
    participant Call as Call Log
    
    Guard->>Runner: __call__(call_log, prompt_params)
    
    loop For each reask (0 to num_reasks)
        Runner->>Runner: step(index, output_schema, call_log)
        
        Note over Runner: 1. PREPARE
        Runner->>Runner: prepare(call_log, attempt_number)
        Runner->>Runner: prepare_messages(messages, prompt_params)
        Runner->>ValidatorService: validate messages (if configured)
        
        Note over Runner: 2. CALL
        Runner->>LLMProvider: call(messages, api)
        LLMProvider-->>Runner: LLMResponse
        Runner->>Call: Record LLM response
        
        Note over Runner: 3. PARSE
        Runner->>Runner: parse(raw_output, output_schema)
        Runner->>Call: Record parsed output
        
        Note over Runner: 4. VALIDATE
        Runner->>ValidatorService: validate(parsed_output, validator_map)
        ValidatorService->>Validator: validate(value, metadata)
        Validator-->>ValidatorService: ValidationResult
        ValidatorService-->>Runner: Validated output
        Runner->>Call: Record validation response
        
        Note over Runner: 5. INTROSPECT
        Runner->>Runner: introspect(validated_output)
        Runner->>Call: Record reasks
        
        alt Has reasks and budget remaining
            Runner->>Runner: prepare_to_loop(reasks, output_schema)
            Note over Runner: Generate reask prompt and continue
        else No reasks or budget exhausted
            Runner-->>Guard: Call log
        end
    end
```

**Sources:** [guardrails/run/runner.py:143-201](), [guardrails/run/runner.py:205-285]()

### Step Execution Details

Each `step()` execution records detailed information in an `Iteration` object:

```mermaid
graph LR
    subgraph "Iteration Inputs"
        LLMApi["llm_api: PromptCallableBase"]
        LLMOutput["llm_output: Optional[str]"]
        Messages["messages: List[Dict]"]
        PromptParams["prompt_params: Dict"]
        NumReasks["num_reasks: int"]
        Metadata["metadata: Dict"]
    end
    
    subgraph "Iteration Outputs"
        LLMResponseInfo["llm_response_info: LLMResponse"]
        RawOutput["raw_output: str"]
        ParsedOutput["parsed_output: Any"]
        ValidationResponse["validation_response: Any"]
        GuardedOutput["guarded_output: Any"]
        Reasks["reasks: List[ReAsk]"]
        Exception["exception: Optional[Exception]"]
    end
    
    Inputs["Inputs(...)"] --> LLMApi
    Inputs --> LLMOutput
    Inputs --> Messages
    Inputs --> PromptParams
    
    Outputs["Outputs(...)"] --> LLMResponseInfo
    Outputs --> RawOutput
    Outputs --> ParsedOutput
    Outputs --> ValidationResponse
    Outputs --> GuardedOutput
    Outputs --> Reasks
```

**Sources:** [guardrails/run/runner.py:218-285](), [guardrails/classes/history/iteration.py]()

---

## LLM Provider Integration

The LLM provider layer abstracts different LLM APIs behind a common interface. Guards work with any callable that returns text or implements the expected streaming interface.

### Provider Hierarchy

```mermaid
graph TB
    subgraph "Base Classes"
        PromptCallableBase["PromptCallableBase<br/>(llm_providers.py:23)"]
        AsyncPromptCallableBase["AsyncPromptCallableBase<br/>(llm_providers.py:587)"]
    end
    
    subgraph "Synchronous Providers"
        LiteLLMCallable["LiteLLMCallable<br/>(llm_providers.py:146)"]
        ManifestCallable["ManifestCallable<br/>(llm_providers.py:89)"]
        HuggingFaceModelCallable["HuggingFaceModelCallable<br/>(llm_providers.py:260)"]
        HuggingFacePipelineCallable["HuggingFacePipelineCallable<br/>(llm_providers.py:365)"]
        ArbitraryCallable["ArbitraryCallable<br/>(llm_providers.py:435)"]
    end
    
    subgraph "Asynchronous Providers"
        AsyncLiteLLMCallable["AsyncLiteLLMCallable<br/>(llm_providers.py:613)"]
        AsyncManifestCallable["AsyncManifestCallable<br/>(llm_providers.py:727)"]
        AsyncArbitraryCallable["AsyncArbitraryCallable<br/>(llm_providers.py:795)"]
    end
    
    PromptCallableBase --> LiteLLMCallable
    PromptCallableBase --> ManifestCallable
    PromptCallableBase --> HuggingFaceModelCallable
    PromptCallableBase --> HuggingFacePipelineCallable
    PromptCallableBase --> ArbitraryCallable
    
    AsyncPromptCallableBase --> AsyncLiteLLMCallable
    AsyncPromptCallableBase --> AsyncManifestCallable
    AsyncPromptCallableBase --> AsyncArbitraryCallable
```

**Sources:** [guardrails/llm_providers.py]()

### Provider Detection and Wrapping

The `get_llm_ask()` function automatically detects and wraps LLM APIs:

```mermaid
flowchart TD
    Start["get_llm_ask(llm_api, **kwargs)<br/>(llm_providers.py:506)"]
    
    Start --> CheckLiteLLM{"Is litellm.completion<br/>or model= provided?"}
    CheckLiteLLM -->|Yes| LiteLLM["Return LiteLLMCallable<br/>(llm_providers.py:518)"]
    
    CheckLiteLLM -->|No| CheckManifest{"Is manifest.Manifest?"}
    CheckManifest -->|Yes| Manifest["Return ManifestCallable<br/>(llm_providers.py:536)"]
    
    CheckManifest -->|No| CheckHFModel{"Is HuggingFace<br/>PreTrainedModel.generate?"}
    CheckHFModel -->|Yes| HFModel["Return HuggingFaceModelCallable<br/>(llm_providers.py:559)"]
    
    CheckHFModel -->|No| CheckHFPipeline{"Is HuggingFace<br/>Pipeline?"}
    CheckHFPipeline -->|Yes| HFPipeline["Return HuggingFacePipelineCallable<br/>(llm_providers.py:570)"]
    
    CheckHFPipeline -->|No| Arbitrary["Return ArbitraryCallable<br/>(llm_providers.py:579)"]
```

**Sources:** [guardrails/llm_providers.py:506-579]()

### LLMResponse Structure

All provider callables return an `LLMResponse` object:

```python
class LLMResponse:
    output: str                                    # For batch calls
    stream_output: Optional[Iterator[str]]         # For sync streaming
    async_stream_output: Optional[AsyncIterator[str]]  # For async streaming
    prompt_token_count: Optional[int]
    response_token_count: Optional[int]
```

This unified response format enables the runner to handle different provider types uniformly.

**Sources:** [guardrails/classes/llm/llm_response.py]()

---

## Re-asking and Iteration Management

When validators fail with `on_fail=OnFailAction.REASK`, the system generates a modified prompt that includes information about the validation failures and asks the LLM to correct its output.

### ReAsk Types

```mermaid
classDiagram
    class ReAsk {
        <<abstract>>
        +str incorrect_value
        +str error_message
    }
    
    class FieldReAsk {
        +str field_name
        +str path
    }
    
    class SkeletonReAsk {
        +Dict incomplete_schema
    }
    
    class NonParseableReAsk {
        +str raw_output
        +str parsing_error
    }
    
    ReAsk <|-- FieldReAsk
    ReAsk <|-- SkeletonReAsk
    ReAsk <|-- NonParseableReAsk
```

**ReAsk Types:**
- **`FieldReAsk`**: Specific field failed validation (e.g., value too long)
- **`SkeletonReAsk`**: Entire schema structure invalid
- **`NonParseableReAsk`**: Output couldn't be parsed as expected format

**Sources:** [guardrails/actions/reask.py]()

### Re-ask Loop Flow

```mermaid
sequenceDiagram
    participant Runner
    participant LLM
    participant Validator
    participant ReaskSetup as get_reask_setup
    
    Note over Runner: Initial call (iteration 0)
    Runner->>LLM: Call with original messages
    LLM-->>Runner: Raw output
    Runner->>Runner: Parse and validate
    Runner->>Validator: validate(output)
    Validator-->>Runner: FailResult with on_fail=REASK
    
    Note over Runner: Introspect: extract reasks
    Runner->>Runner: introspect(validated_output)
    Runner->>Runner: Check: has reasks and budget?
    
    alt Has reasks and attempts remaining
        Runner->>ReaskSetup: prepare_to_loop(reasks, output_schema)
        ReaskSetup->>ReaskSetup: get_reask_setup()
        
        alt Full schema reask
            ReaskSetup->>ReaskSetup: Generate full schema with errors
        else Pruned schema reask
            ReaskSetup->>ReaskSetup: Prune schema to failed fields only
        end
        
        ReaskSetup-->>Runner: Modified output_schema, reask_messages
        
        Note over Runner: Next iteration (iteration 1)
        Runner->>LLM: Call with reask messages
        Note over Runner: Repeat validation process
    else No reasks or budget exhausted
        Runner-->>Runner: Return final result
    end
```

**Sources:** [guardrails/run/runner.py:168-191](), [guardrails/run/runner.py:499-525](), [guardrails/actions/reask.py]()

### Full Schema vs Pruned Reask

The `full_schema_reask` parameter controls reask behavior:

| Mode | Setting | Behavior |
|------|---------|----------|
| Full Schema | `full_schema_reask=True` | LLM regenerates entire output structure |
| Pruned | `full_schema_reask=False` | LLM only regenerates failed fields |

Full schema reask is enabled by default when using Pydantic models, as it maintains better type consistency.

**Sources:** [guardrails/guard.py:734-735](), [guardrails/actions/reask.py]()

---

## Streaming Validation

Streaming validation processes LLM output chunks incrementally rather than waiting for the complete response. This enables real-time validation and early stopping on validation failures.

### StreamRunner Flow

```mermaid
sequenceDiagram
    participant Guard
    participant StreamRunner
    participant LLM
    participant Validator
    participant User
    
    Guard->>StreamRunner: __call__(call_log, prompt_params)
    StreamRunner->>StreamRunner: step(index=0, ...)
    StreamRunner->>LLM: Call API with stream=True
    
    LLM-->>StreamRunner: Return generator
    
    loop For each chunk
        StreamRunner->>StreamRunner: get_chunk_text(chunk, api)
        StreamRunner->>StreamRunner: fragment += chunk_text
        
        Note over StreamRunner: Parsing
        StreamRunner->>StreamRunner: parse(fragment, output_schema)
        
        alt Parsing incomplete
            Note over StreamRunner: Continue to next chunk
        else Parsing successful
            Note over StreamRunner: Validation
            StreamRunner->>Validator: validate_stream(chunk, metadata)
            
            alt Enough accumulated for validation
                Validator->>Validator: validate(accumulated_chunk)
                Validator-->>StreamRunner: ValidationResult
                
                alt Validation passed
                    StreamRunner->>User: yield ValidationOutcome(validated_output)
                else Validation failed (no reask in streaming)
                    StreamRunner->>User: yield ValidationOutcome(with errors)
                end
            else Not enough accumulated
                Validator-->>StreamRunner: None (continue)
            end
        end
    end
    
    StreamRunner-->>Guard: Generator exhausted
```

**Sources:** [guardrails/run/stream_runner.py:32-240]()

### Chunk Processing

The `get_chunk_text()` method extracts text from various chunk formats:

```python
def get_chunk_text(chunk: Any, api: PromptCallableBase) -> str:
    # Handles:
    # - Plain strings: return directly
    # - ChatCompletionChunk: extract from chunk.choices[0].delta.content
    # - Completion chunks: extract from chunk.choices[0].text
```

This abstraction supports different LLM provider response formats.

**Sources:** [guardrails/run/stream_runner.py:254-311]()

### Streaming Limitations

Current streaming implementation limitations:
- **No re-asking**: Re-asks require the complete output and are not supported in streaming mode
- **Structured output only**: JSON/Dict schemas parse incrementally; complex nesting may have issues
- **String validation**: Supported via chunk accumulation and sentence-based validation

When reask validators are used with streaming, an error is raised:

```python
if reasks:
    raise ValueError(
        "Reasks are not yet supported with streaming. Please "
        "remove reasks from schema or disable streaming."
    )
```

**Sources:** [guardrails/run/stream_runner.py:171-174](), [guardrails/run/stream_runner.py:217-220]()

---

## Validation Outcome

The `ValidationOutcome` class encapsulates the complete result of a Guard execution, including raw LLM output, validated output, validation status, and detailed history.

### ValidationOutcome Structure

```python
@dataclass
class ValidationOutcome(Generic[OT]):
    call_id: str
    raw_llm_output: Optional[str]
    validated_output: Optional[OT]
    validation_passed: bool
    error: Optional[str] = None
```

The generic type parameter `OT` (Output Type) is determined by the Guard's schema:
- `ValidationOutcome[str]` for string schemas
- `ValidationOutcome[Dict]` for object/Pydantic schemas
- `ValidationOutcome[List]` for list schemas

**Sources:** [guardrails/classes/validation_outcome.py]()

### Creating ValidationOutcome from History

```mermaid
graph LR
    Call["Call<br/>(History log)"]
    LastIteration["Last Iteration"]
    ValidationResponse["validation_response"]
    GuardedOutput["guarded_output"]
    
    Call --> LastIteration
    LastIteration --> ValidationResponse
    LastIteration --> GuardedOutput
    
    ValidationResponse --> ValidatedOutput["validated_output"]
    GuardedOutput --> ValidatedOutputFallback["validated_output<br/>(if validation_response is ReAsk)"]
    
    ValidationOutcome["ValidationOutcome.from_guard_history()"]
    ValidatedOutput --> ValidationOutcome
    ValidatedOutputFallback --> ValidationOutcome
```

The `from_guard_history()` factory method constructs a ValidationOutcome from the call history, selecting the appropriate output based on validation status.

**Sources:** [guardrails/classes/validation_outcome.py]()

---

## Server-Side Validation (Guardrails as a Service)

When `settings.use_server=True`, Guards delegate validation to a remote Guardrails server instead of executing locally.

### Server Call Flow

```mermaid
sequenceDiagram
    participant Guard
    participant ApiClient as GuardrailsApiClient
    participant Server as Guardrails Server
    
    Guard->>Guard: Check settings.use_server
    Guard->>Guard: Check model_is_supported_server_side()
    
    alt Server-side execution enabled
        Guard->>ApiClient: _call_server(llm_api, num_reasks, ...)
        ApiClient->>ApiClient: Prepare ValidatePayload
        ApiClient->>Server: POST /guards/{name}/validate
        Server-->>ApiClient: ValidationOutcome
        ApiClient-->>Guard: ValidationOutcome
    else Local execution
        Guard->>Guard: Local validation flow
    end
```

**Sources:** [guardrails/guard.py:761-773](), [guardrails/api_client.py:66-84]()

### Server-Side Streaming

Streaming validation can also be delegated to the server:

```python
response = self._api_client.stream_validate(
    guard=self,
    payload=ValidatePayload.from_dict(payload),
    openai_api_key=get_call_kwarg("api_key"),
)

for fragment in response:
    validation_output = fragment
    yield ValidationOutcome(...)
```

**Sources:** [guardrails/api_client.py:86-117](), [guardrails/async_guard.py:505-535]()

---

## Summary: Validation System Data Flow

The complete data flow through the Core Validation System:

```mermaid
graph TB
    UserCode["User Code<br/>guard(llm_api, messages)"]
    
    subgraph "Guard Layer"
        GuardCall["Guard.__call__()"]
        GuardExecute["Guard._execute()"]
        GuardExec["Guard._exec()"]
    end
    
    subgraph "Runner Layer"
        RunnerCall["Runner.__call__()"]
        RunnerStep["Runner.step()"]
        Prepare["prepare()"]
        CallLLM["call()"]
        Parse["parse()"]
        Validate["validate()"]
        Introspect["introspect()"]
    end
    
    subgraph "LLM Integration"
        PromptCallable["PromptCallableBase"]
        LLMProvider["LLM API"]
    end
    
    subgraph "Validation Layer"
        ValidatorService["validator_service"]
        Validators["Validator.validate()"]
    end
    
    subgraph "Results"
        Call["Call History"]
        ValidationOutcome["ValidationOutcome"]
    end
    
    UserCode --> GuardCall
    GuardCall --> GuardExecute
    GuardExecute --> GuardExec
    GuardExec --> RunnerCall
    
    RunnerCall --> RunnerStep
    RunnerStep --> Prepare
    RunnerStep --> CallLLM
    RunnerStep --> Parse
    RunnerStep --> Validate
    RunnerStep --> Introspect
    
    CallLLM --> PromptCallable
    PromptCallable --> LLMProvider
    LLMProvider --> CallLLM
    
    Validate --> ValidatorService
    ValidatorService --> Validators
    Validators --> ValidatorService
    ValidatorService --> Validate
    
    RunnerStep --> Call
    Call --> ValidationOutcome
    ValidationOutcome --> UserCode
    
    Introspect -.->|Has reasks?| RunnerStep
```

**Sources:** All files in Core Validation System

---

