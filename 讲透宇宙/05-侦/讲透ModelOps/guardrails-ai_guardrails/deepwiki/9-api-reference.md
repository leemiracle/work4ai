<!-- source: DeepWiki mcp.deepwiki.com · repo guardrails-ai/guardrails · page 9 API Reference · fetched 2026-11-28 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/pydocs/generate_pydocs.py](docs/pydocs/generate_pydocs.py)
- [docs/pydocs/pydocs_to_md.py](docs/pydocs/pydocs_to_md.py)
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



This page provides comprehensive documentation of the core classes, methods, and utilities in the guardrails-ai framework. For architectural overview and design patterns, see [Architecture Overview](#1.2). For usage examples and integration patterns, see [Usage Examples and Integration Patterns](#6).

## Core Entry Points

The primary way to interact with Guardrails is through the `Guard` and `AsyncGuard` classes, which orchestrate validation workflows.

### Guard Class Hierarchy

```mermaid
graph TB
    IGuard["IGuard<br/>(guardrails_api_client)"]
    Guard["Guard[OT]<br/>guardrails/guard.py"]
    AsyncGuard["AsyncGuard[OT]<br/>guardrails/async_guard.py"]
    
    IGuard --> Guard
    Guard --> AsyncGuard
    
    Guard --> use["use(validator)"]
    Guard --> use_many["use_many(*validators)"]
    Guard --> for_rail["for_rail(rail_file)"]
    Guard --> for_rail_string["for_rail_string(rail_string)"]
    Guard --> for_pydantic["for_pydantic(output_class)"]
    Guard --> for_string["for_string(validators)"]
    Guard --> call["__call__(llm_api, ...)"]
    Guard --> parse["parse(llm_output, ...)"]
    Guard --> configure["configure(num_reasks, tracer, ...)"]
```

**Sources:** [guardrails/guard.py:102-1965](), [guardrails/async_guard.py:48-516]()

### Guard Initialization Patterns

#### Constructor

```python
Guard(
    id: Optional[str] = None,
    name: Optional[str] = None,
    description: Optional[str] = None,
    validators: Optional[List[ValidatorReference]] = None,
    output_schema: Optional[Dict[str, Any]] = None,
    base_url: Optional[str] = None,
    api_key: Optional[str] = None
)
```

Creates a Guard with serialized validator references and a JSON Schema output schema.

**Sources:** [guardrails/guard.py:129-244]()

#### Class Methods for Schema-Based Initialization

| Method | Purpose | Returns |
|--------|---------|---------|
| `for_rail(rail_file, ...)` | Load from RAIL XML file | `Guard[str\|Dict\|List]` |
| `for_rail_string(rail_string, ...)` | Load from RAIL XML string | `Guard[str\|Dict\|List]` |
| `for_pydantic(output_class, ...)` | Use Pydantic model as schema | `Guard[Dict\|List]` |
| `for_string(validators, ...)` | Validate string outputs | `Guard[str]` |

**Sources:** [guardrails/guard.py:417-686]()

#### Fluent Validator Attachment

```python
guard = Guard()
guard = guard.use(ValidatorClass, arg1=val1, on="output")
guard = guard.use_many(
    (ValidatorClass1, {"arg": "value"}, "output"),
    (ValidatorClass2, {"arg": "value"}, "$.field"),
)
```

**Sources:** [guardrails/guard.py:1043-1174]()

### Guard Execution Methods

#### Primary Execution: `__call__`

```python
guard(
    llm_api: Optional[Callable] = None,
    prompt_params: Optional[Dict] = None,
    num_reasks: Optional[int] = 1,
    messages: Optional[List[Dict]] = None,
    metadata: Optional[Dict] = None,
    full_schema_reask: Optional[bool] = None,
    **kwargs
) -> Union[ValidationOutcome[OT], Iterator[ValidationOutcome[OT]]]
```

Calls the LLM API and validates the output. Returns an iterator if `stream=True` is passed in `kwargs`.

**Parameters:**
- `llm_api`: LLM callable (e.g., `openai.completions.create`, `litellm.completion`)
- `prompt_params`: Variables for prompt templating
- `num_reasks`: Maximum re-ask attempts on validation failure
- `messages`: Message history for chat models
- `metadata`: Additional data for validators
- `full_schema_reask`: Whether to regenerate entire schema or just invalid parts on reask

**Sources:** [guardrails/guard.py:880-931]()

#### Parse Pre-Existing Output: `parse`

```python
guard.parse(
    llm_output: str,
    metadata: Optional[Dict] = None,
    llm_api: Optional[Callable] = None,
    num_reasks: Optional[int] = None,
    prompt_params: Optional[Dict] = None,
    full_schema_reask: Optional[bool] = None,
    **kwargs
) -> ValidationOutcome[OT]
```

Validates output that has already been generated, without calling an LLM. Useful for validating cached or pre-generated responses.

**Sources:** [guardrails/guard.py:933-987]()

#### Configuration: `configure`

```python
guard.configure(
    num_reasks: Optional[int] = None,
    tracer: Optional[Tracer] = None,
    allow_metrics_collection: Optional[bool] = None
)
```

Configure Guard-level settings. This method modifies the Guard instance in place.

**Sources:** [guardrails/guard.py:257-281]()

### AsyncGuard

`AsyncGuard` extends `Guard` to support asynchronous LLM APIs. All `for_*` class methods are available and return `AsyncGuard` instances.

```python
# Async execution
outcome = await guard(
    llm_api=async_llm_function,
    messages=[{"role": "user", "content": "..."}],
    ...
)

# Async streaming
async_generator = await guard(
    llm_api=async_llm_function,
    stream=True,
    ...
)
async for outcome in async_generator:
    print(outcome.validated_output)
```

**Sources:** [guardrails/async_guard.py:48-496]()

## Validator System

### Validator Base Class

```mermaid
graph TB
    Validator["Validator<br/>guardrails/validator_base.py"]
    
    Validator --> validate["validate(value, metadata)<br/>Returns ValidationResult"]
    Validator --> async_validate["async_validate(value, metadata)<br/>Async version"]
    Validator --> validate_stream["validate_stream(chunk, metadata)<br/>For streaming"]
    Validator --> _inference["_inference(model_input)<br/>Local or remote ML"]
    
    validate --> PassResult["PassResult"]
    validate --> FailResult["FailResult"]
    
    FailResult --> ErrorSpan["ErrorSpan<br/>(start, end, reason)"]
    
    Validator --> on_fail_descriptor["on_fail_descriptor: OnFailAction<br/>(EXCEPTION, FIX, FILTER, REFRAIN, NOOP, CUSTOM)"]
    Validator --> required_metadata_keys["required_metadata_keys: List[str]"]
    Validator --> rail_alias["rail_alias: str"]
```

**Sources:** [guardrails/validator_base.py:94-533]()

### Validator Methods

#### Core Validation: `validate`

```python
def validate(self, value: Any, metadata: Dict[str, Any]) -> ValidationResult:
    """Validate a value and return PassResult or FailResult."""
```

This is the main method you override when creating custom validators. Do not override the wrapper method; instead, implement `_validate()`.

**Sources:** [guardrails/validator_base.py:234-242]()

#### Async Validation: `async_validate`

```python
async def async_validate(self, value: Any, metadata: Dict[str, Any]) -> ValidationResult:
    """Asynchronous validation for use with AsyncGuard."""
```

**Sources:** [guardrails/validator_base.py:244-255]()

#### Streaming Validation: `validate_stream`

```python
def validate_stream(
    self,
    chunk: Any,
    metadata: Dict[str, Any],
    *,
    property_path: Optional[str] = "$",
    context_vars: Optional[ContextVar[Dict[str, ContextVar[List[str]]]]] = None,
    context: Optional[Context] = None,
    **kwargs
) -> Optional[ValidationResult]:
    """Validates chunks from streaming LLM output."""
```

Accumulates chunks until sufficient text is available based on `_chunking_function()`, then validates. Returns `None` if more accumulation is needed.

**Sources:** [guardrails/validator_base.py:292-367]()

#### ML Model Inference: `_inference`

```python
def _inference(self, model_input: Any) -> Any:
    """Routes to local or remote ML model inference."""
```

Calls either `_inference_local()` or `_inference_remote()` based on the `use_local` flag.

**Sources:** [guardrails/validator_base.py:257-278]()

### Validation Results

```mermaid
graph LR
    ValidationResult["ValidationResult<br/>(base class)"]
    PassResult["PassResult<br/>validated_chunk<br/>value_override"]
    FailResult["FailResult<br/>validated_chunk<br/>error_message<br/>fix_value<br/>error_spans"]
    ErrorSpan["ErrorSpan<br/>start: int<br/>end: int<br/>reason: str"]
    
    ValidationResult --> PassResult
    ValidationResult --> FailResult
    FailResult --> ErrorSpan
```

**Sources:** [guardrails/classes/validation/validation_result.py:1-200]()

#### PassResult

```python
PassResult(
    validated_chunk: Optional[Any] = None,
    value_override: Optional[Any] = None,
    metadata: Optional[Dict] = None
)
```

Returned when validation succeeds. `value_override` can replace the validated value if the validator's `override_value_on_pass` is `True`.

#### FailResult

```python
FailResult(
    validated_chunk: Optional[Any] = None,
    error_message: str = "",
    fix_value: Optional[Any] = None,
    error_spans: Optional[List[ErrorSpan]] = None,
    metadata: Optional[Dict] = None
)
```

Returned when validation fails. The `error_spans` field provides precise locations of errors within the text.

#### ErrorSpan

```python
ErrorSpan(
    start: int,
    end: int,
    reason: str
)
```

Identifies a specific substring that failed validation.

**Sources:** [guardrails/classes/validation/validation_result.py:1-200]()

### OnFailAction Enum

```python
class OnFailAction(str, Enum):
    EXCEPTION = "exception"  # Raise ValidationError
    FIX = "fix"             # Attempt automatic correction
    FILTER = "filter"       # Remove invalid values
    REFRAIN = "refrain"     # Skip/omit invalid values
    NOOP = "noop"           # Pass through unchanged
    CUSTOM = "custom"       # Use custom on_fail callable
```

**Sources:** [guardrails/types/on_fail.py:1-50]()

### Validator Registration

```python
from guardrails.validator_base import register_validator, Validator

@register_validator(name="my_validator", data_type=["string", "object"])
class MyValidator(Validator):
    def __init__(self, arg1: str, on_fail: Optional[Callable] = None, **kwargs):
        super().__init__(on_fail=on_fail, arg1=arg1, **kwargs)
        self._arg1 = arg1
    
    def _validate(self, value: Any, metadata: Dict[str, Any]) -> ValidationResult:
        if self.is_valid(value):
            return PassResult()
        return FailResult(error_message="Validation failed")
```

The `@register_validator` decorator adds the validator to the global `validators_registry`.

**Sources:** [guardrails/validator_base.py:552-592]()

## LLM Provider Integration

### PromptCallable Architecture

```mermaid
graph TB
    PromptCallableBase["PromptCallableBase<br/>guardrails/llm_providers.py"]
    
    LiteLLMCallable["LiteLLMCallable<br/>litellm.completion"]
    ManifestCallable["ManifestCallable<br/>manifest.Manifest"]
    HuggingFaceModelCallable["HuggingFaceModelCallable<br/>model.generate"]
    HuggingFacePipelineCallable["HuggingFacePipelineCallable<br/>Pipeline"]
    ArbitraryCallable["ArbitraryCallable<br/>Custom functions"]
    
    AsyncPromptCallableBase["AsyncPromptCallableBase"]
    AsyncLiteLLMCallable["AsyncLiteLLMCallable"]
    AsyncManifestCallable["AsyncManifestCallable"]
    AsyncArbitraryCallable["AsyncArbitraryCallable"]
    
    PromptCallableBase --> LiteLLMCallable
    PromptCallableBase --> ManifestCallable
    PromptCallableBase --> HuggingFaceModelCallable
    PromptCallableBase --> HuggingFacePipelineCallable
    PromptCallableBase --> ArbitraryCallable
    
    AsyncPromptCallableBase --> AsyncLiteLLMCallable
    AsyncPromptCallableBase --> AsyncManifestCallable
    AsyncPromptCallableBase --> AsyncArbitraryCallable
```

**Sources:** [guardrails/llm_providers.py:1-900]()

### LLM Callable Detection: `get_llm_ask`

```python
get_llm_ask(
    llm_api: Optional[Callable] = None,
    *args,
    **kwargs
) -> Optional[PromptCallableBase]
```

Automatically detects the LLM API type and returns the appropriate wrapper. Supports:
- LiteLLM (`litellm.completion`)
- Manifest (`manifest.Manifest` instances)
- Hugging Face models (`transformers.PreTrainedModel.generate`)
- Hugging Face pipelines (`transformers.Pipeline`)
- Arbitrary callables (fallback)

**Sources:** [guardrails/llm_providers.py:506-580]()

### LLMResponse

```python
@dataclass
class LLMResponse:
    output: str
    stream_output: Optional[Iterator[str]] = None
    async_stream_output: Optional[AsyncIterator[str]] = None
    prompt_token_count: Optional[int] = None
    response_token_count: Optional[int] = None
```

Standardized response format from all LLM providers.

**Sources:** [guardrails/classes/llm/llm_response.py:1-50]()

## Runner System

### Runner Class Relationships

```mermaid
graph TB
    Runner["Runner<br/>guardrails/run/runner.py<br/>Synchronous execution"]
    AsyncRunner["AsyncRunner<br/>guardrails/run/async_runner.py<br/>Async execution"]
    StreamRunner["StreamRunner<br/>guardrails/run/stream_runner.py<br/>Streaming execution"]
    AsyncStreamRunner["AsyncStreamRunner<br/>guardrails/run/async_stream_runner.py<br/>Async streaming"]
    
    Runner --> AsyncRunner
    Runner --> StreamRunner
    StreamRunner --> AsyncStreamRunner
    AsyncRunner --> AsyncStreamRunner
    
    Runner --> __call__["__call__(call_log, prompt_params)<br/>Returns Call"]
    Runner --> step["step(index, output_schema, call_log)<br/>Returns Iteration"]
    Runner --> prepare["prepare(call_log, messages, ...)<br/>Input validation"]
    Runner --> call["call(messages, api, output)<br/>LLM invocation"]
    Runner --> parse["parse(output, output_schema)<br/>Parse response"]
    Runner --> validate["validate(iteration, parsed_output)<br/>Validate response"]
    Runner --> introspect["introspect(validated_output)<br/>Check for reasks"]
```

**Sources:** [guardrails/run/runner.py:40-520](), [guardrails/run/async_runner.py:29-320](), [guardrails/run/stream_runner.py:23-336](), [guardrails/run/async_stream_runner.py:36-341]()

### Runner Initialization

```python
Runner(
    output_type: OutputTypes,
    output_schema: Dict[str, Any],
    num_reasks: int,
    validation_map: ValidatorMap,
    *,
    messages: Optional[List[Dict]] = None,
    api: Optional[PromptCallableBase] = None,
    metadata: Optional[Dict[str, Any]] = None,
    output: Optional[str] = None,
    base_model: Optional[ModelOrListOfModels] = None,
    full_schema_reask: bool = False,
    disable_tracer: Optional[bool] = True,
    exec_options: Optional[GuardExecutionOptions] = None
)
```

Runners are internal execution engines typically created by `Guard._exec()`. Users rarely instantiate them directly.

**Sources:** [guardrails/run/runner.py:81-140]()

### Runner Execution Flow

```mermaid
sequenceDiagram
    participant Guard
    participant Runner
    participant API as LLM API
    participant Validator
    
    Guard->>Runner: __call__(call_log, prompt_params)
    
    loop num_reasks + 1 times
        Runner->>Runner: step(index, ...)
        Runner->>Runner: prepare(messages)
        Note over Runner: Input validation
        
        Runner->>API: call(messages)
        API-->>Runner: LLMResponse
        
        Runner->>Runner: parse(raw_output)
        Note over Runner: Parse JSON/string
        
        Runner->>Validator: validate(parsed_output)
        Validator-->>Runner: ValidationResult
        
        Runner->>Runner: introspect(validated_output)
        Note over Runner: Check for ReAsks
        
        alt No ReAsks
            Runner-->>Guard: Call (success)
        else Has ReAsks & Budget Remaining
            Runner->>Runner: prepare_to_loop()
            Note over Runner: Setup reask messages
        end
    end
    
    Runner-->>Guard: Call (final)
```

**Sources:** [guardrails/run/runner.py:142-201](), [guardrails/run/runner.py:203-285]()

### Streaming Execution

#### StreamRunner.step

For streaming execution, the Runner processes chunks incrementally:

```python
def step(
    self,
    index: int,
    api: Optional[PromptCallableBase],
    messages: Optional[List[Dict]],
    prompt_params: Dict,
    output_schema: Dict[str, Any],
    call_log: Call,
    output: Optional[str] = None
) -> Iterator[ValidationOutcome[OT]]:
    """Yields ValidationOutcome for each validated chunk."""
```

**Sources:** [guardrails/run/stream_runner.py:65-240]()

## Validation Outcome

### ValidationOutcome Structure

```mermaid
graph TB
    ValidationOutcome["ValidationOutcome[OT]<br/>guardrails/classes/validation_outcome.py"]
    
    ValidationOutcome --> call_id["call_id: str"]
    ValidationOutcome --> raw_llm_output["raw_llm_output: Optional[str]"]
    ValidationOutcome --> validated_output["validated_output: Optional[OT]"]
    ValidationOutcome --> reask["reask: Optional[ReAsk]"]
    ValidationOutcome --> validation_passed["validation_passed: Optional[bool]"]
    ValidationOutcome --> error["error: Optional[str]"]
    
    ValidationOutcome --> from_guard_history["from_guard_history(call: Call)<br/>Factory method"]
```

**Sources:** [guardrails/classes/validation_outcome.py:1-350]()

### Creating ValidationOutcome

The primary factory method creates outcomes from execution history:

```python
ValidationOutcome.from_guard_history(call: Call) -> ValidationOutcome[OT]
```

This extracts the most recent iteration's results and creates a ValidationOutcome with:
- `raw_llm_output`: Original LLM response
- `validated_output`: Validated/corrected output
- `validation_passed`: Whether validation succeeded
- `error`: Error message if validation failed
- `reask`: ReAsk details if validation failed

**Sources:** [guardrails/classes/validation_outcome.py:100-250]()

## History Tracking

### Call and Iteration Hierarchy

```mermaid
graph TB
    Call["Call<br/>guardrails/classes/history/call.py"]
    Iteration["Iteration<br/>guardrails/classes/history/iteration.py"]
    Inputs["Inputs<br/>guardrails/classes/history/inputs.py"]
    Outputs["Outputs<br/>guardrails/classes/history/outputs.py"]
    
    Call --> iterations["iterations: Stack[Iteration]"]
    Call --> status["status: str"]
    Call --> error["error: Optional[str]"]
    
    Iteration --> inputs["inputs: Inputs"]
    Iteration --> outputs["outputs: Outputs"]
    
    Inputs --> llm_api["llm_api: Callable"]
    Inputs --> messages["messages: List[Dict]"]
    Inputs --> prompt_params["prompt_params: Dict"]
    Inputs --> metadata["metadata: Dict"]
    
    Outputs --> llm_response_info["llm_response_info: LLMResponse"]
    Outputs --> raw_output["raw_output: str"]
    Outputs --> parsed_output["parsed_output: Any"]
    Outputs --> validation_response["validation_response: Any"]
    Outputs --> guarded_output["guarded_output: Any"]
    Outputs --> reasks["reasks: List[ReAsk]"]
    Outputs --> validator_logs["validator_logs: List[ValidatorLog]"]
```

**Sources:** [guardrails/classes/history/call.py:1-250](), [guardrails/classes/history/iteration.py:1-150](), [guardrails/classes/history/inputs.py:1-100](), [guardrails/classes/history/outputs.py:1-200]()

### Call Object

```python
@dataclass
class Call:
    """Represents a complete Guard execution."""
    id: str
    inputs: CallInputs
    iterations: Stack[Iteration]
    
    # Computed properties
    @property
    def status(self) -> str:
        """Overall status: 'pass', 'fail', 'not run', 'error'"""
    
    @property
    def validation_response(self) -> Any:
        """Final validated output from last iteration"""
    
    @property
    def guarded_output(self) -> Any:
        """Final corrected output"""
```

**Sources:** [guardrails/classes/history/call.py:1-250]()

### Iteration Object

```python
@dataclass
class Iteration:
    """Represents a single LLM call + validation cycle."""
    call_id: str
    index: int
    inputs: Inputs
    outputs: Outputs
    
    @property
    def status(self) -> str:
        """Status for this iteration"""
    
    @property
    def reasks(self) -> Sequence[ReAsk]:
        """ReAsks generated during this iteration"""
```

**Sources:** [guardrails/classes/history/iteration.py:1-150]()

## Configuration and Settings

### RC (Runtime Configuration)

```mermaid
graph TB
    RC["RC<br/>guardrails/classes/rc.py"]
    
    RC --> id["id: Optional[str]<br/>Anonymous user ID"]
    RC --> token["token: Optional[str]<br/>Hub API key"]
    RC --> enable_metrics["enable_metrics: Optional[bool]<br/>Telemetry opt-in"]
    RC --> use_remote_inferencing["use_remote_inferencing: Optional[bool]<br/>Remote validation"]
    
    RC --> load["load(logger) -> RC<br/>Load from ~/.guardrailsrc"]
    RC --> exists["exists() -> bool<br/>Check if config exists"]
    RC --> from_dict["from_dict(obj) -> RC<br/>Create from dict"]
```

**Sources:** [guardrails/classes/rc.py:1-150]()

### Loading Configuration

```python
from guardrails.classes.rc import RC

# Load from ~/.guardrailsrc
rc = RC.load()

# Access properties
api_key = rc.token
metrics_enabled = rc.enable_metrics
```

The `.guardrailsrc` file format:
```
id=<uuid>
token=<jwt-token>
enable_metrics=true
use_remote_inferencing=true
```

**Sources:** [guardrails/classes/rc.py:50-120]()

### CLI Configuration: `guardrails configure`

```python
guardrails configure [OPTIONS]

Options:
  --enable-metrics / --disable-metrics
  --token TEXT
  --enable-remote-inferencing / --disable-remote-inferencing
  --clear-token
```

Creates or updates `~/.guardrailsrc` with Hub credentials and preferences.

**Sources:** [guardrails/cli/configure.py:57-141]()

## Schema Types

### OutputTypes Enum

```python
class OutputTypes(str, Enum):
    STRING = "str"
    LIST = "list"
    DICT = "dict"
```

**Sources:** [guardrails/classes/output_type.py:1-50]()

### ModelSchema

```python
@dataclass
class ModelSchema:
    """JSON Schema with validation."""
    type: ValidationType
    properties: Optional[Dict[str, Any]]
    items: Optional[Any]
    # ... other JSON Schema fields
    
    @classmethod
    def from_dict(cls, obj: Dict[str, Any]) -> "ModelSchema":
        """Create from JSON Schema dict"""
```

**Sources:** [guardrails/classes/schema/model_schema.py:1-250]()

## ReAsk System

### ReAsk Types

```mermaid
graph TB
    ReAsk["ReAsk<br/>(base)"]
    FieldReAsk["FieldReAsk<br/>Specific field failed"]
    SkeletonReAsk["SkeletonReAsk<br/>Schema mismatch"]
    NonParseableReAsk["NonParseableReAsk<br/>Parsing failed"]
    
    ReAsk --> FieldReAsk
    ReAsk --> SkeletonReAsk
    ReAsk --> NonParseableReAsk
    
    FieldReAsk --> incorrect_value["incorrect_value: Any"]
    FieldReAsk --> fail_results["fail_results: List[FailResult]"]
    FieldReAsk --> path["path: List[str]"]
    
    SkeletonReAsk --> incomplete_schema["incomplete_schema: Dict"]
    
    NonParseableReAsk --> error_message["error_message: str"]
```

**Sources:** [guardrails/actions/reask.py:1-400]()

### FieldReAsk

```python
@dataclass
class FieldReAsk(ReAsk):
    """Indicates a specific field failed validation."""
    incorrect_value: Any
    fail_results: List[FailResult]
    path: List[str]  # JSON path to failed field
```

Used when individual validators fail on specific fields.

### SkeletonReAsk

```python
@dataclass
class SkeletonReAsk(ReAsk):
    """Indicates the output schema doesn't match expected structure."""
    incomplete_schema: Dict[str, Any]
```

Used when JSON structure is malformed or missing required fields.

### NonParseableReAsk

```python
@dataclass
class NonParseableReAsk(ReAsk):
    """Indicates the output couldn't be parsed."""
    error_message: str
```

Used when JSON parsing fails entirely.

**Sources:** [guardrails/actions/reask.py:50-350]()

## Utility Functions

### Schema Utilities

#### JSON Function Calling Schema

```python
from guardrails.utils.structured_data_utils import json_function_calling_tool

tool = json_function_calling_tool(
    output_schema: Dict[str, Any],
    strict: bool = False
) -> Dict[str, Any]
```

Converts a JSON Schema into OpenAI function calling format.

**Sources:** [guardrails/utils/structured_data_utils.py:1-300]()

#### Output Format JSON Schema

```python
from guardrails.utils.structured_data_utils import output_format_json_schema

schema_str = output_format_json_schema(json_schema: Dict[str, Any]) -> str
```

Formats JSON Schema for inclusion in prompts.

**Sources:** [guardrails/utils/structured_data_utils.py:1-300]()

### Validator Utilities

#### Parse Validator Reference

```python
from guardrails.utils.validator_utils import parse_validator_reference

validator = parse_validator_reference(
    validator_reference: ValidatorReference
) -> Optional[Validator]
```

Instantiates a Validator from a ValidatorReference.

**Sources:** [guardrails/utils/validator_utils.py:1-250]()

#### Verify Metadata Requirements

```python
from guardrails.utils.validator_utils import verify_metadata_requirements

missing_keys = verify_metadata_requirements(
    metadata: Dict[str, Any],
    validators: List[Validator]
) -> List[str]
```

Checks if required metadata keys are present for all validators.

**Sources:** [guardrails/utils/validator_utils.py:1-250]()

### Error Handling

#### ValidationError

```python
from guardrails.errors import ValidationError

raise ValidationError("Validation failed for field X")
```

Raised when validation fails and `on_fail=OnFailAction.EXCEPTION`.

**Sources:** [guardrails/errors.py:1-100]()

## Type Definitions

### Common Type Aliases

```python
from guardrails.types import ValidatorMap, MessageHistory

# ValidatorMap: property path -> list of validators
ValidatorMap = Dict[str, List[Validator]]

# MessageHistory: list of chat messages
MessageHistory = List[Dict[str, Union[str, Prompt]]]
```

**Sources:** [guardrails/types/__init__.py:1-100](), [guardrails/types/validator.py:1-100](), [guardrails/types/inputs.py:1-50]()

## Complete Workflow Example

```mermaid
sequenceDiagram
    participant User
    participant Guard
    participant Runner
    participant PromptCallable
    participant LLM
    participant Validator
    
    User->>Guard: guard = Guard.for_pydantic(MyModel)
    User->>Guard: guard.use(MyValidator)
    User->>Guard: guard(llm_api, messages=[...])
    
    Guard->>Guard: _fill_validator_map()
    Guard->>Guard: _execute(...)
    Guard->>Runner: Runner.__call__(call_log)
    
    loop num_reasks + 1
        Runner->>Runner: step(index, ...)
        Runner->>PromptCallable: call(messages)
        PromptCallable->>LLM: API request
        LLM-->>PromptCallable: Response
        PromptCallable-->>Runner: LLMResponse
        
        Runner->>Runner: parse(raw_output)
        
        loop For each validator
            Runner->>Validator: validate(parsed_output, metadata)
            Validator-->>Runner: PassResult/FailResult
        end
        
        Runner->>Runner: introspect(validated_output)
        
        alt Validation Passed
            Runner-->>Guard: Call (success)
            Guard-->>User: ValidationOutcome
        else Validation Failed & Budget Remains
            Runner->>Runner: prepare_to_loop()
            Note over Runner: Prepare reask messages
        else Validation Failed & No Budget
            Runner-->>Guard: Call (with failures)
            Guard-->>User: ValidationOutcome (errors)
        end
    end
```

**Sources:** [guardrails/guard.py:688-878](), [guardrails/run/runner.py:142-520]()