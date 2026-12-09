<!-- source: DeepWiki mcp.deepwiki.com · repo guardrails-ai/guardrails · page 6 Usage Examples and Patterns · fetched 2026-11-28 -->

# Usage Examples and Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tests/integration_tests/mock_llm_outputs.py](tests/integration_tests/mock_llm_outputs.py)
- [tests/integration_tests/test_async.py](tests/integration_tests/test_async.py)
- [tests/integration_tests/test_guard.py](tests/integration_tests/test_guard.py)
- [tests/integration_tests/test_multi_reask.py](tests/integration_tests/test_multi_reask.py)
- [tests/integration_tests/test_parsing.py](tests/integration_tests/test_parsing.py)
- [tests/integration_tests/test_pydantic.py](tests/integration_tests/test_pydantic.py)
- [tests/integration_tests/test_python_rail.py](tests/integration_tests/test_python_rail.py)

</details>



This page provides practical examples and common patterns for using Guardrails in real-world applications. It demonstrates how to initialize Guards, configure validators, handle different validation outcomes, and integrate with LLM APIs. The examples are drawn from production patterns and the test suite.

**Scope:** This page covers practical usage patterns and code examples. For detailed API reference, see [API Reference](#9). For specific validator documentation, see [Validators and Validation Pipeline](#2.2). For integration with specific LLM frameworks, see [LLM Framework Integrations](#6.2). For production deployment considerations, see [Best Practices](#6.3).

---

## Guard Initialization Patterns

Guardrails provides multiple ways to initialize a `Guard` depending on your schema definition approach. Each initialization method creates a `Guard` instance that orchestrates validation.

```mermaid
graph TB
    subgraph "Schema Definition Methods"
        RAIL["RAIL String/File<br/>XML-like schema"]
        Pydantic["Pydantic BaseModel<br/>Python classes"]
        String["String validators<br/>Primitive types"]
        JSON["JSON Schema<br/>Standard format"]
    end
    
    subgraph "Guard Factory Methods"
        ForRailString["Guard.for_rail_string()"]
        ForRailFile["Guard.for_rail()"]
        ForPydantic["Guard.for_pydantic()"]
        FromString["Guard.from_string()"]
        Constructor["Guard()"]
    end
    
    subgraph "Guard Instance"
        GuardObj["Guard object<br/>validation orchestrator"]
        AsyncGuardObj["AsyncGuard object<br/>async validation"]
    end
    
    RAIL --> ForRailString
    RAIL --> ForRailFile
    Pydantic --> ForPydantic
    String --> FromString
    JSON --> Constructor
    
    ForRailString --> GuardObj
    ForRailFile --> GuardObj
    ForPydantic --> GuardObj
    FromString --> GuardObj
    Constructor --> GuardObj
    
    GuardObj -.async variant.-> AsyncGuardObj
    
    style GuardObj fill:#e1f5ff,stroke:#333,stroke-width:3px
```

**Sources:** [README.md:69-86](), [README.md:131-170](), [tests/integration_tests/test_guard.py:106-113]()

### Pattern 1: Pydantic Model Schema

The most common pattern for structured output generation. Uses Python type hints and Pydantic models to define the expected schema.

**Code Pattern:**
```python
from pydantic import BaseModel, Field
from guardrails import Guard

class Pet(BaseModel):
    pet_type: str = Field(description="Species of pet")
    name: str = Field(description="a unique pet name")

# Initialize Guard with Pydantic model
guard = Guard.for_pydantic(
    output_class=Pet,
    messages=[{"role": "user", "content": "What kind of pet should I get?"}]
)
```

**When to use:** Structured data extraction, JSON generation, type-safe outputs.

**Test example:** [tests/integration_tests/test_guard.py:136-139](), [tests/integration_tests/test_python_rail.py:98-134]()

**Sources:** [README.md:133-170](), [tests/integration_tests/test_python_rail.py:86-96]()

### Pattern 2: RAIL String Schema

XML-like declarative schema definition. Useful for complex validation rules and legacy compatibility.

**Code Pattern:**
```python
from guardrails import Guard

rail_spec = """
<rail version="0.1">
<output>
    <string name="dummy_string" description="Any dummy string" />
    <integer name="dummy_integer" description="Any dummy integer" />
</output>
<prompt>
Generate a JSON of dummy data.
${gr.complete_json_suffix}
</prompt>
</rail>
"""

guard = Guard.for_rail_string(rail_spec)
```

**When to use:** Complex nested schemas, migration from older Guardrails versions, declarative configuration.

**Test example:** [tests/integration_tests/test_guard.py:38-64]()

**Sources:** [tests/integration_tests/test_guard.py:115-118]()

### Pattern 3: String Validation

Validates and constrains string outputs without structured JSON.

**Code Pattern:**
```python
from guardrails import Guard
from guardrails.hub import TwoWords

validators = [TwoWords(on_fail=OnFailAction.REASK)]

guard = Guard.from_string(
    validators=validators,
    string_description="Name for the pizza",
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Given ${ingredients}, name this pizza."}
    ]
)
```

**When to use:** Simple string validation, non-structured outputs, text generation tasks.

**Test example:** [tests/integration_tests/test_python_rail.py:187-232]()

**Sources:** [tests/integration_tests/test_python_rail.py:205-226]()

---

## Validator Configuration Patterns

Validators are attached to Guards using the `.use()` or `.use_many()` methods. Each validator specifies an `on_fail` action that determines behavior when validation fails.

```mermaid
graph TB
    subgraph "Validator Attachment"
        SingleValidator["guard.use(Validator)"]
        MultipleValidators["guard.use_many(V1, V2, V3)"]
    end
    
    subgraph "OnFailAction Options"
        EXCEPTION["OnFailAction.EXCEPTION<br/>Raise exception immediately"]
        REASK["OnFailAction.REASK<br/>Generate new LLM call"]
        FIX["OnFailAction.FIX<br/>Apply validator fix"]
        FILTER["OnFailAction.FILTER<br/>Remove invalid value"]
        NOOP["OnFailAction.NOOP<br/>Keep invalid value"]
        REFRAIN["OnFailAction.REFRAIN<br/>Return None"]
    end
    
    subgraph "Validation Flow"
        ValidateValue["Validate LLM output"]
        CheckResult["Check ValidationResult"]
        
        Pass["PassResult<br/>Continue"]
        Fail["FailResult<br/>Apply on_fail action"]
    end
    
    SingleValidator --> ValidateValue
    MultipleValidators --> ValidateValue
    
    ValidateValue --> CheckResult
    CheckResult --> Pass
    CheckResult --> Fail
    
    Fail --> EXCEPTION
    Fail --> REASK
    Fail --> FIX
    Fail --> FILTER
    Fail --> NOOP
    Fail --> REFRAIN
    
    EXCEPTION -.raises.-> Exception["ValidationError"]
    REASK -.triggers.-> NewIteration["New LLM call with reask prompt"]
    FIX -.applies.-> FixedValue["FailResult.fix_value"]
    FILTER -.returns.-> NullValue["None or filtered object"]
    NOOP -.returns.-> OriginalValue["Original invalid value"]
    REFRAIN -.returns.-> RefainValue["guard.refrain_sentinel"]
    
    style Fail fill:#ffe1e1,stroke:#333,stroke-width:2px
    style Pass fill:#e1ffe1,stroke:#333,stroke-width:2px
```

**Sources:** [README.md:71-89](), [tests/integration_tests/test_guard.py:139-187]()

### Pattern 1: Single Validator with Exception

Simplest pattern for strict validation. Raises an exception if validation fails.

**Code Pattern:**
```python
from guardrails import Guard, OnFailAction
from guardrails.hub import RegexMatch

guard = Guard().use(
    RegexMatch,
    regex=r"\(?\d{3}\)?-? *\d{3}-? *-?\d{4}",
    on_fail=OnFailAction.EXCEPTION
)

try:
    guard.validate("123-456-7890")  # Passes
    guard.validate("invalid")        # Raises ValidationError
except Exception as e:
    print(f"Validation failed: {e}")
```

**When to use:** Critical validations where failure should halt execution, simple validation workflows.

**Test example:** [README.md:71-89]()

**Sources:** [README.md:71-89]()

### Pattern 2: Multiple Validators with use_many

Combines multiple validators that run in sequence. Each validator can have different `on_fail` actions.

**Code Pattern:**
```python
from guardrails import Guard, OnFailAction
from guardrails.hub import CompetitorCheck, ToxicLanguage

guard = Guard().use_many(
    CompetitorCheck(
        competitors=["Apple", "Microsoft", "Google"],
        on_fail=OnFailAction.EXCEPTION
    ),
    ToxicLanguage(
        threshold=0.5,
        validation_method="sentence",
        on_fail=OnFailAction.EXCEPTION
    )
)

result = guard.validate("An apple a day keeps the doctor away.")
```

**When to use:** Multi-dimensional validation (toxicity, competitors, PII), complex validation requirements.

**Test example:** [README.md:100-126]()

**Sources:** [README.md:100-126]()

### Pattern 3: Reask for Self-Correction

Uses `OnFailAction.REASK` to automatically retry with the LLM when validation fails. The reask prompt includes information about what failed.

**Code Pattern:**
```python
from guardrails import Guard
from pydantic import BaseModel, Field
from guardrails.hub import ValidLength

class Details(BaseModel):
    website: str = Field(
        json_schema_extra={
            "validators": [ValidLength(min=9, max=100, on_fail=OnFailAction.REASK)]
        }
    )

guard = Guard.for_pydantic(Details)

# If website is too short/long, LLM is called again with reask prompt
result = guard(
    llm_api=openai.chat.completions.create,
    model="gpt-3.5-turbo",
    messages=[{"role": "user", "content": "Generate website details"}],
    num_reasks=2  # Maximum 2 reask attempts
)
```

**When to use:** Self-correcting validation, iterative refinement, recoverable validation errors.

**Test examples:** [tests/integration_tests/test_guard.py:139-252](), [tests/integration_tests/test_async.py:16-90]()

**Sources:** [tests/integration_tests/test_python_rail.py:59-68](), [tests/integration_tests/test_guard.py:139-187]()

### Pattern 4: Fix Action for Automatic Correction

Validators with `on_fail=OnFailAction.FIX` automatically correct invalid values using the validator's `fix_value`.

**Code Pattern:**
```python
# Example: TwoWords validator with FIX
# Input: "my chase plan" (3 words)
# Fixed: "my chase" (2 words, last word removed)

guard = Guard.for_pydantic(
    output_class=MyModel,
    messages=[{"role": "user", "content": prompt}]
)

result = guard(
    model="gpt-3.5-turbo",
    prompt_params={"document": content},
    num_reasks=1
)

# If validation fails, fix_value is applied automatically
# result.validated_output contains the fixed value
```

**When to use:** Deterministic corrections, truncation/formatting fixes, non-critical validation failures.

**Test examples:** [tests/integration_tests/test_guard.py:365-411](), [tests/integration_tests/test_async.py:232-270]()

**Sources:** [tests/integration_tests/test_guard.py:372-410]()

### Pattern 5: Filter to Remove Invalid Data

`OnFailAction.FILTER` removes invalid values from collections or sets fields to `None`.

**Code Pattern:**
```python
# Filter invalid entries from a list
# If an item fails validation, it's removed from the list
# If all items fail, the entire field becomes None

guard = Guard.for_rail_string(rail_spec_with_filter)

result = guard(
    model="gpt-3.5-turbo",
    prompt_params={"document": content}
)

# result.validated_output may have fewer items than raw output
# result.validation_passed will be False if anything was filtered
```

**When to use:** List validation where some failures are acceptable, cleaning noisy data.

**Test examples:** [tests/integration_tests/test_guard.py:312-363](), [tests/integration_tests/test_async.py:189-230]()

**Sources:** [tests/integration_tests/test_guard.py:322-362]()

### Pattern 6: Noop to Flag Without Blocking

`OnFailAction.NOOP` logs validation failures but doesn't modify the output.

**Code Pattern:**
```python
guard = Guard.for_rail_string(rail_spec_with_noop)

result = guard(
    model="gpt-3.5-turbo",
    prompt_params={"document": content}
)

# result.validation_passed = False
# result.validated_output contains original (invalid) value
# Use for monitoring/logging without blocking
```

**When to use:** Soft validation, monitoring mode, gradual rollout of validators.

**Test examples:** [tests/integration_tests/test_guard.py:254-310](), [tests/integration_tests/test_async.py:92-137]()

**Sources:** [tests/integration_tests/test_guard.py:261-309]()

### Pattern 7: Refrain to Signal Uncertainty

`OnFailAction.REFRAIN` returns a sentinel value indicating the LLM should not have generated output.

**Code Pattern:**
```python
guard = Guard.for_rail_string(rail_spec_with_refrain)

result = guard(
    model="gpt-3.5-turbo",
    prompt_params={"document": content}
)

# result.validated_output contains guard.refrain_sentinel for failed fields
# Useful when LLM should admit uncertainty rather than hallucinate
```

**When to use:** Preventing hallucinations, uncertain outputs, safety-critical applications.

**Test examples:** [tests/integration_tests/test_guard.py:413-462](), [tests/integration_tests/test_async.py:272-310]()

**Sources:** [tests/integration_tests/test_guard.py:423-461]()

---

## Execution Patterns

```mermaid
graph LR
    subgraph "Guard Call Methods"
        Call["guard(llm_api, ...)"]
        Parse["guard.parse(llm_output)"]
        Validate["guard.validate(value)"]
    end
    
    subgraph "Execution Modes"
        SyncBatch["Sync + Batch<br/>guard()"]
        AsyncBatch["Async + Batch<br/>await async_guard()"]
        SyncStream["Sync + Stream<br/>guard(stream=True)"]
        AsyncStream["Async + Stream<br/>await async_guard(stream=True)"]
    end
    
    subgraph "LLM Provider Support"
        OpenAISync["openai.chat.completions.create"]
        OpenAIAsync["await openai.chat.completions.create"]
        LiteLLM["litellm.completion"]
        CustomSync["Custom callable"]
        CustomAsync["Async custom callable"]
    end
    
    Call --> SyncBatch
    Call --> AsyncBatch
    Call --> SyncStream
    Call --> AsyncStream
    
    Parse -.no LLM call.-> ValidationOnly["Validation only"]
    Validate -.no LLM call.-> ValidationOnly
    
    SyncBatch --> OpenAISync
    SyncBatch --> LiteLLM
    SyncBatch --> CustomSync
    
    AsyncBatch --> OpenAIAsync
    AsyncBatch --> CustomAsync
    
    SyncStream --> OpenAISync
    AsyncStream --> OpenAIAsync
```

**Sources:** [tests/integration_tests/test_guard.py:176-184](), [tests/integration_tests/test_async.py:16-48]()

### Pattern 1: Standard Guard Call with LLM

The primary pattern for validating LLM outputs. The Guard calls the LLM, validates the response, and handles reasks automatically.

**Code Pattern:**
```python
from guardrails import Guard
import openai

guard = Guard.for_pydantic(Pet, prompt=prompt)

# Guard orchestrates: LLM call -> validation -> reask loop
result = guard(
    llm_api=openai.completions.create,
    engine="gpt-3.5-turbo-instruct",
    prompt_params={"context": "..."},
    num_reasks=1,
    max_tokens=500
)

# Access results
raw_llm_output = result.raw_llm_output
validated_output = result.validated_output
validation_passed = result.validation_passed
```

**Key parameters:**
- `llm_api`: LLM function to call (OpenAI, LiteLLM, custom)
- `model` or `engine`: Model identifier
- `prompt_params`: Template variable substitution
- `num_reasks`: Maximum reask iterations (default 0)
- `max_tokens`, `temperature`, etc.: LLM parameters

**Test examples:** [tests/integration_tests/test_guard.py:176-187](), [tests/integration_tests/test_python_rail.py:137-142]()

**Sources:** [README.md:146-162](), [tests/integration_tests/test_guard.py:106-113]()

### Pattern 2: Parse Pre-existing LLM Output

Validates LLM output that was generated outside of Guardrails. Useful for integrating with existing LLM pipelines.

**Code Pattern:**
```python
guard = Guard.for_pydantic(Pet)

# LLM output from elsewhere
llm_output = '{"pet_type": "dog", "name": "Buddy"}'

# Validate without calling LLM
result = guard.parse(
    llm_output=llm_output,
    num_reasks=0  # Parse doesn't support reask
)

# Or with reask capability
result = guard.parse(
    llm_output=llm_output,
    llm_api=openai.completions.create,
    model="gpt-3.5-turbo",
    num_reasks=1  # Will call LLM if validation fails
)
```

**When to use:** Integrating with existing LLM wrappers, batch processing pre-generated outputs.

**Test examples:** [tests/integration_tests/test_guard.py:115-118](), [tests/integration_tests/test_async.py:313-360]()

**Sources:** [tests/integration_tests/test_async.py:313-320]()

### Pattern 3: Validate Without LLM

Pure validation without any LLM interaction. Used for input validation or validating data from other sources.

**Code Pattern:**
```python
from guardrails import Guard, OnFailAction
from guardrails.hub import RegexMatch

guard = Guard().use(
    RegexMatch,
    regex=r"\(?\d{3}\)?-? *\d{3}-? *-?\d{4}",
    on_fail=OnFailAction.EXCEPTION
)

# Validate a value without LLM
guard.validate("123-456-7890")  # Returns ValidationOutcome

# Can also validate Python objects
guard.validate({"pet_type": "dog", "name": "Buddy"})
```

**When to use:** Input validation, non-LLM data validation, testing validators.

**Test example:** [README.md:79-89]()

**Sources:** [README.md:79-80]()

### Pattern 4: Async Execution

Use `AsyncGuard` for async/await patterns. Essential for async frameworks like FastAPI, async batch processing.

**Code Pattern:**
```python
from guardrails import AsyncGuard

async def validate_llm_output():
    guard = AsyncGuard.for_rail_string(rail_spec)
    
    result = await guard(
        llm_api=async_llm_function,
        prompt_params={"document": content},
        num_reasks=1
    )
    
    return result.validated_output

# Also supports async parse
async def parse_existing_output():
    guard = AsyncGuard.for_pydantic(Pet)
    result = await guard.parse(llm_output)
    return result.validated_output
```

**When to use:** Async web servers, concurrent validation, async LLM APIs.

**Test examples:** [tests/integration_tests/test_async.py:16-48](), [tests/integration_tests/test_async.py:92-137]()

**Sources:** [tests/integration_tests/test_async.py:38-48](), [tests/integration_tests/test_async.py:313-320]()

### Pattern 5: Message History and Chat Context

Pass conversation history to maintain context across turns.

**Code Pattern:**
```python
guard = Guard.for_pydantic(output_class=Pet)

messages = [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "What's a good pet?"},
    {"role": "assistant", "content": "Dogs are loyal companions."},
    {"role": "user", "content": "Give me a specific dog name."}
]

result = guard(
    llm_api=openai.chat.completions.create,
    model="gpt-3.5-turbo",
    messages=messages  # Full conversation context
)
```

**When to use:** Multi-turn conversations, maintaining context, chat applications.

**Test examples:** [tests/integration_tests/test_guard.py:787-832](), [tests/integration_tests/test_guard.py:835-891]()

**Sources:** [tests/integration_tests/test_guard.py:808-814](), [tests/integration_tests/test_guard.py:862-867]()

---

## Reask Patterns

Reask is Guardrails' mechanism for self-correction. When validation fails with `on_fail=OnFailAction.REASK`, the Guard generates a new prompt explaining the failure and calls the LLM again.

```mermaid
graph TB
    subgraph "Reask Types"
        FieldReask["FieldReAsk<br/>Specific field failed"]
        SkeletonReask["SkeletonReAsk<br/>Parsing failed"]
        FullSchemaReask["Full Schema Reask<br/>Retry entire schema"]
    end
    
    subgraph "Reask Flow"
        InitialCall["Initial LLM call"]
        Validate["Run validators"]
        CheckFailures["Check for failures"]
        
        NoFailures["No failures<br/>Return validated output"]
        HasFailures["Has failures with REASK"]
        
        GenerateReaskPrompt["Generate reask prompt<br/>Include failure info"]
        ReaskCall["New LLM call with reask prompt"]
        ReaskValidate["Validate reask output"]
        CheckIterations["Check num_reasks limit"]
        
        MaxReached["Max reasks reached<br/>Return with failures"]
        ContinueReask["Continue reask loop"]
    end
    
    InitialCall --> Validate
    Validate --> CheckFailures
    CheckFailures --> NoFailures
    CheckFailures --> HasFailures
    
    HasFailures --> FieldReask
    HasFailures --> SkeletonReask
    
    FieldReask --> GenerateReaskPrompt
    SkeletonReask --> GenerateReaskPrompt
    
    GenerateReaskPrompt --> ReaskCall
    ReaskCall --> ReaskValidate
    ReaskValidate --> CheckIterations
    
    CheckIterations --> MaxReached
    CheckIterations --> ContinueReask
    ContinueReask --> CheckFailures
    
    FullSchemaReask -.configuration.-> GenerateReaskPrompt
    
    style HasFailures fill:#ffe1e1,stroke:#333,stroke-width:2px
    style NoFailures fill:#e1ffe1,stroke:#333,stroke-width:2px
```

**Sources:** [tests/integration_tests/test_guard.py:139-252](), [tests/integration_tests/test_guard.py:707-785]()

### Pattern 1: Field-Level Reask (Default)

When `full_schema_reask=False` (default), only failed fields are included in the reask prompt. More efficient but requires LLM to understand partial schema.

**Code Pattern:**
```python
guard = Guard.for_pydantic(output_class=EntityModel)

result = guard(
    model="gpt-3.5-turbo",
    prompt_params={"document": content},
    num_reasks=1,
    full_schema_reask=False  # Default: only reask failed fields
)

# Reask prompt includes:
# - Original prompt context
# - Which fields failed validation
# - Error messages from validators
# - Request to fix only those fields
```

**Reask prompt structure:**
- Original system/user messages
- Validation failure details: `"The following fields failed validation: fees.1.name - must be exactly two words"`
- Instructions to correct only failed fields

**Test examples:** [tests/integration_tests/test_guard.py:139-187](), [tests/integration_tests/test_guard.py:612-705]()

**Sources:** [tests/integration_tests/test_guard.py:180-184]()

### Pattern 2: Full Schema Reask

When `full_schema_reask=True`, the entire schema is requested again. More robust but uses more tokens.

**Code Pattern:**
```python
guard = Guard.for_pydantic(output_class=EntityModel)

result = guard(
    model="gpt-3.5-turbo",
    prompt_params={"document": content},
    num_reasks=1,
    full_schema_reask=True  # Request complete output again
)

# Reask prompt includes:
# - Original prompt
# - Complete schema
# - Validation failure information
# - Request to generate entire output again
```

**When to use:** Complex interdependent fields, LLMs that struggle with partial updates, critical accuracy requirements.

**Test examples:** [tests/integration_tests/test_guard.py:122-136](), [tests/integration_tests/test_pydantic.py:103-183]()

**Sources:** [tests/integration_tests/test_guard.py:183]()

### Pattern 3: Skeleton Reask for Parsing Failures

When the LLM output can't be parsed (e.g., invalid JSON), a `SkeletonReAsk` is generated with an example structure.

**Code Pattern:**
```python
guard = Guard.for_rail_string(rail_spec)

result = guard(
    model="gpt-3.5-turbo",
    prompt_params={"document": content},
    max_tokens=1000,
    num_reasks=1
)

# If LLM returns unparseable output:
# 1. SkeletonReAsk is created with example structure
# 2. Reask prompt includes correct JSON structure
# 3. LLM tries again with the example
```

**Test examples:** [tests/integration_tests/test_guard.py:707-785](), [tests/integration_tests/test_parsing.py:14-63]()

**Sources:** [tests/integration_tests/test_guard.py:707-751](), [tests/integration_tests/test_parsing.py:32-41]()

### Pattern 4: Multi-Iteration Reask

Control maximum reask attempts with `num_reasks` parameter. Each iteration validates and potentially triggers another reask.

**Code Pattern:**
```python
guard = Guard.for_pydantic(output_class=ComplexModel)

result = guard(
    model="gpt-3.5-turbo",
    num_reasks=3  # Up to 3 reask iterations
)

# Access iteration history
call = guard.history.first
print(f"Total iterations: {call.iterations.length}")

for i, iteration in enumerate(call.iterations):
    print(f"Iteration {i}:")
    print(f"  Raw output: {iteration.raw_output}")
    print(f"  Validation: {iteration.validation_response}")
```

**Test examples:** [tests/integration_tests/test_pydantic.py:15-101](), [tests/integration_tests/test_multi_reask.py:9-76]()

**Sources:** [tests/integration_tests/test_guard.py:180-184](), [tests/integration_tests/test_pydantic.py:46]()

---

## Common Use Cases

### Use Case 1: Entity Extraction from Documents

Extract structured information from unstructured text like PDFs or web pages.

**Code Pattern:**
```python
from guardrails import Guard
from pydantic import BaseModel
from typing import List

class Fee(BaseModel):
    name: str
    value: float
    explanation: str

class FinancialData(BaseModel):
    fees: List[Fee]
    interest_rates: dict

guard = Guard.for_pydantic(
    output_class=FinancialData,
    messages=[{
        "role": "user",
        "content": "Extract all fees from this document: ${document}"
    }]
)

# Read document
content = docs_utils.read_pdf("agreement.pdf")

# Extract entities with validation
result = guard(
    model="gpt-3.5-turbo",
    prompt_params={"document": content[:6000]},
    num_reasks=1
)

fees = result.validated_output["fees"]
```

**Test examples:** [tests/integration_tests/test_guard.py:139-187](), [tests/integration_tests/test_guard.py:254-310]()

**Sources:** [tests/integration_tests/test_guard.py:175-187]()

### Use Case 2: Text Generation with Constraints

Generate text that meets specific criteria like length, format, or content restrictions.

**Code Pattern:**
```python
from guardrails import Guard, OnFailAction
from guardrails.hub import TwoWords, ValidLength

guard = Guard.from_string(
    validators=[
        TwoWords(on_fail=OnFailAction.REASK),
        ValidLength(min=5, max=50, on_fail=OnFailAction.FIX)
    ],
    string_description="A creative pizza name",
    messages=[{
        "role": "user",
        "content": "Create a name for a pizza with ${ingredients}"
    }]
)

result = guard(
    model="gpt-3.5-turbo",
    prompt_params={"ingredients": "pepperoni, mushrooms"},
    num_reasks=2
)

pizza_name = result.validated_output  # Guaranteed to be 2 words, 5-50 chars
```

**Test examples:** [tests/integration_tests/test_python_rail.py:187-232](), [tests/integration_tests/test_guard.py:787-832]()

**Sources:** [tests/integration_tests/test_python_rail.py:205-232]()

### Use Case 3: Multi-Validator Content Filtering

Apply multiple validation criteria simultaneously (toxicity, competitors, PII, etc.).

**Code Pattern:**
```python
from guardrails import Guard, OnFailAction
from guardrails.hub import CompetitorCheck, ToxicLanguage, PIIFilter

guard = Guard().use_many(
    CompetitorCheck(
        competitors=["Apple", "Microsoft"],
        on_fail=OnFailAction.FILTER
    ),
    ToxicLanguage(
        threshold=0.5,
        on_fail=OnFailAction.EXCEPTION
    ),
    PIIFilter(
        pii_entities=["EMAIL", "PHONE"],
        on_fail=OnFailAction.FIX
    )
)

# Validate user-generated content
result = guard.validate(user_content)

if result.validation_passed:
    publish(result.validated_output)
else:
    log_failures(result.reask)
```

**Test example:** [README.md:100-126]()

**Sources:** [README.md:100-119]()

### Use Case 4: Enum and Literal Validation

Ensure outputs match specific allowed values.

**Code Pattern:**
```python
from pydantic import BaseModel
from typing import Literal
import enum

class TaskStatus(enum.Enum):
    not_started = "not started"
    on_hold = "on hold"
    in_progress = "in progress"

class Task(BaseModel):
    status: TaskStatus  # Must be one of the enum values
    priority: Literal["low", "medium", "high"]  # Literal type

guard = Guard.for_pydantic(Task)

result = guard(
    llm_api=custom_llm,
    messages=[{"role": "user", "content": "What is the task status?"}],
    num_reasks=1  # Reask if invalid enum value
)
```

**Test example:** [tests/integration_tests/test_guard.py:980-1028]()

**Sources:** [tests/integration_tests/test_guard.py:980-1028]()

### Use Case 5: List and Collection Validation

Validate lists of structured objects with per-item validators.

**Code Pattern:**
```python
from pydantic import BaseModel
from typing import List

class Item(BaseModel):
    name: str
    price: float

# List[Item] as top-level type
guard = Guard.for_pydantic(
    output_class=List[Item],
    messages=[{
        "role": "user",
        "content": "List grocery items with prices"
    }]
)

result = guard(model="gpt-3.5-turbo")

# result.validated_output is a list of validated Item objects
for item in result.validated_output:
    print(f"{item['name']}: ${item['price']}")
```

**Test example:** [tests/integration_tests/test_guard.py:1030-1058]()

**Sources:** [tests/integration_tests/test_guard.py:1040-1057]()

---

## Validation Outcomes and History

Every Guard execution returns a `ValidationOutcome` and stores detailed history.

```mermaid
graph TB
    subgraph "Guard Execution"
        CallGuard["guard(llm_api, ...)"]
    end
    
    subgraph "ValidationOutcome"
        RawOutput["raw_llm_output<br/>Original LLM response"]
        ValidatedOutput["validated_output<br/>Validated/fixed output"]
        ValidationPassed["validation_passed<br/>bool"]
        Reask["reask<br/>FieldReAsk or SkeletonReAsk"]
        ErrorMsg["error<br/>Exception message if any"]
    end
    
    subgraph "Guard History"
        History["guard.history<br/>Stack of Calls"]
        Call["Call object<br/>Single guard execution"]
        Iterations["iterations<br/>Stack of Iteration objects"]
        
        Iteration["Iteration<br/>Single LLM call + validation"]
        IterRawOutput["raw_output"]
        IterValidation["validation_response"]
        IterTokens["token counts"]
        IterLogs["validator_logs"]
    end
    
    CallGuard --> ValidationOutcome
    CallGuard --> History
    
    ValidationOutcome --> RawOutput
    ValidationOutcome --> ValidatedOutput
    ValidationOutcome --> ValidationPassed
    ValidationOutcome --> Reask
    ValidationOutcome --> ErrorMsg
    
    History --> Call
    Call --> Iterations
    Iterations --> Iteration
    
    Iteration --> IterRawOutput
    Iteration --> IterValidation
    Iteration --> IterTokens
    Iteration --> IterLogs
    
    style ValidationOutcome fill:#e1f5ff,stroke:#333,stroke-width:3px
    style History fill:#fff4e1,stroke:#333,stroke-width:2px
```

**Sources:** [tests/integration_tests/test_guard.py:186-252]()

### Accessing Validation Results

**Code Pattern:**
```python
result = guard(llm_api=openai.chat.completions.create, model="gpt-4")

# Primary outputs
raw_output = result.raw_llm_output          # Original LLM response
validated = result.validated_output         # Validated/corrected output
passed = result.validation_passed           # bool: all validations passed

# Failure information
if not passed:
    reask_info = result.reask               # FieldReAsk or SkeletonReAsk
    error_message = result.error            # Exception message if any

# Utility properties
call_id = result.call_id                    # Unique identifier
validated_dict = result.validated_output_dict  # Dict representation
```

**Test examples:** [tests/integration_tests/test_guard.py:186-187](), [tests/integration_tests/test_pydantic.py:50-100]()

**Sources:** [tests/integration_tests/test_guard.py:187](), [tests/integration_tests/test_pydantic.py:51-52]()

### Accessing Guard History

The history provides full execution trace for debugging and analysis.

**Code Pattern:**
```python
guard = Guard.for_pydantic(MyModel)
result = guard(model="gpt-3.5-turbo", num_reasks=2)

# Access last call
call = guard.history.first  # Most recent call
call = guard.history.last   # Oldest call

# Call-level information
compiled_messages = call.compiled_messages  # Prompts sent to LLM
reask_prompts = call.reask_messages        # Reask prompts if any
all_raw_outputs = call.raw_outputs         # All LLM responses
final_output = call.guarded_output         # Final validated output
status = call.status                       # "pass", "fail", or "error"

# Iteration-level details
num_iterations = call.iterations.length
first_iteration = call.iterations.first
last_iteration = call.iterations.last

# Per-iteration information
iteration = call.iterations.first
iteration.raw_output                       # LLM response
iteration.validation_response              # Validation result
iteration.prompt_tokens_consumed           # Token usage
iteration.completion_tokens_consumed       
iteration.validator_logs                   # Individual validator results
```

**Test examples:** [tests/integration_tests/test_guard.py:189-251](), [tests/integration_tests/test_pydantic.py:54-100]()

**Sources:** [tests/integration_tests/test_guard.py:189-251]()

### Validator Logs

Detailed per-validator execution logs for debugging.

**Code Pattern:**
```python
call = guard.history.first
iteration = call.iterations.first

# Filter validator logs
two_words_logs = [
    log for log in iteration.validator_logs
    if log.registered_name == "two-words"
]

for log in two_words_logs:
    print(f"Validator: {log.validator_name}")
    print(f"Property: {log.property_path}")
    print(f"Before: {log.value_before_validation}")
    print(f"After: {log.value_after_validation}")
    print(f"Passed: {log.validation_result}")
```

**Test examples:** [tests/integration_tests/test_guard.py:203-226](), [tests/integration_tests/test_guard.py:673-691]()

**Sources:** [tests/integration_tests/test_guard.py:203-226]()

---

## Integration with LLM Providers

Guardrails supports multiple LLM providers through a unified interface.

### OpenAI SDK

**Code Pattern:**
```python
import openai
from guardrails import Guard

guard = Guard.for_pydantic(MyModel)

# Completion API (deprecated models)
result = guard(
    llm_api=openai.completions.create,
    engine="gpt-3.5-turbo-instruct",
    max_tokens=500
)

# Chat Completions API
result = guard(
    llm_api=openai.chat.completions.create,
    model="gpt-4",
    messages=[{"role": "user", "content": "Generate data"}]
)
```

**Test examples:** [README.md:146-162]()

**Sources:** [README.md:156-159]()

### LiteLLM (Multiple Providers)

**Code Pattern:**
```python
import litellm
from guardrails import Guard

guard = Guard.for_pydantic(MyModel)

# Works with any LiteLLM-supported provider
result = guard(
    llm_api=litellm.completion,
    model="claude-2",  # Anthropic
    # model="gpt-4",   # OpenAI
    # model="command-nightly",  # Cohere
    messages=[{"role": "user", "content": prompt}]
)
```

**Sources:** [tests/integration_tests/test_guard.py:1060-1108]()

### Custom Callables

**Code Pattern:**
```python
from guardrails import Guard

def my_custom_llm(messages, **kwargs):
    """Custom LLM function."""
    # Your LLM logic here
    response = call_my_model(messages)
    return response  # Return string

guard = Guard.for_pydantic(MyModel)

result = guard(
    llm_api=my_custom_llm,
    messages=[{"role": "user", "content": prompt}],
    custom_param="value"  # Passed to your function
)
```

**Test examples:** [tests/integration_tests/test_guard.py:980-1006]()

**Sources:** [tests/integration_tests/test_guard.py:991-1005]()

### Async Callables

**Code Pattern:**
```python
from guardrails import AsyncGuard

async def my_async_llm(messages, **kwargs):
    """Async LLM function."""
    response = await call_async_model(messages)
    return response

guard = AsyncGuard.for_pydantic(MyModel)

result = await guard(
    llm_api=my_async_llm,
    messages=[{"role": "user", "content": prompt}]
)
```

**Test examples:** [tests/integration_tests/test_async.py:16-48]()

**Sources:** [tests/integration_tests/test_async.py:40-44]()

---

This page covered the core usage patterns. For framework-specific integrations (LangChain, etc.), see [LLM Framework Integrations](#6.2). For production deployment patterns, see [Best Practices](#6.3). For implementation details of the validation system, see [Validators and Validation Pipeline](#2.2).

---

