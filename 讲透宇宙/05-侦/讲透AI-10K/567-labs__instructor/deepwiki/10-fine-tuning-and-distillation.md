<!-- source: DeepWiki mcp.deepwiki.com · repo 567-labs/instructor · page 10 Fine-tuning and Distillation · fetched 2026-11-19 -->

# Fine-tuning and Distillation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/blog/posts/caching.md](docs/blog/posts/caching.md)
- [docs/blog/posts/citations.md](docs/blog/posts/citations.md)
- [docs/blog/posts/distilation-part1.md](docs/blog/posts/distilation-part1.md)
- [docs/blog/posts/generator.md](docs/blog/posts/generator.md)
- [docs/blog/posts/introduction.md](docs/blog/posts/introduction.md)
- [docs/blog/posts/learn-async.md](docs/blog/posts/learn-async.md)
- [docs/blog/posts/rag-and-beyond.md](docs/blog/posts/rag-and-beyond.md)
- [docs/blog/posts/validation-part1.md](docs/blog/posts/validation-part1.md)
- [examples/citations/run.py](examples/citations/run.py)
- [examples/distilations/math_finetunes.jsonl](examples/distilations/math_finetunes.jsonl)
- [examples/distilations/three_digit_mul.py](examples/distilations/three_digit_mul.py)
- [examples/distilations/three_digit_mul_dispatch.py](examples/distilations/three_digit_mul_dispatch.py)
- [instructor/distil.py](instructor/distil.py)

</details>



Fine-tuning and distillation in Instructor enable you to create custom fine-tuned models from function executions and deploy them as drop-in replacements for the original functions. This workflow allows you to distill complex, multi-step processes into efficient single-model calls, reducing latency and costs while maintaining backward compatibility.

The core component is the `Instructions` class in [instructor/distil.py](), which provides the `@distil` decorator that automatically logs function inputs and outputs in OpenAI fine-tuning format. The system operates in two modes:

- **Distil Mode** (covered in detail in page 10.1): Executes the original function while logging training data
- **Dispatch Mode** (covered in detail in page 10.2): Replaces function execution with calls to a fine-tuned model

This page provides an overview of the fine-tuning and distillation system. For implementation details, see pages 10.1 (Distillation Mode) and 10.2 (Dispatch Mode).

## Complete Workflow: From Function to Fine-tuned Model

**End-to-End Fine-tuning Workflow**

```mermaid
flowchart TB
    subgraph Phase1["Phase 1: Data Collection (Distil Mode)"]
        direction TB
        U1["User calls fn(args)"] --> D["@instructions.distil decorator"]
        D --> W1["_distil wrapper (instructor/distil.py:190-201)"]
        W1 --> E1["Execute original fn"]
        E1 --> R1["Return BaseModel instance"]
        W1 --> T1["Instructions.track()"]
        T1 --> OK["openai_kwargs(): Build messages"]
        OK --> OS["openai_schema(): Get function schema"]
        T1 --> L1["logger.info(json.dumps())"]
        L1 --> J1["math_finetunes.jsonl"]
    end
    
    subgraph Phase2["Phase 2: Fine-tuning with OpenAI"]
        direction TB
        J1 --> CLI["instructor jobs create-from-file"]
        CLI --> UP["Upload to OpenAI"]
        UP --> API["OpenAI Fine-tuning API"]
        API --> FT["Fine-tuning Job"]
        FT --> M["ft:gpt-3.5-turbo-0125:personal::9i1JeuxJ"]
    end
    
    subgraph Phase3["Phase 3: Production Deployment (Dispatch Mode)"]
        direction TB
        U2["User calls fn(args)"] --> D2["@instructions.distil(mode='dispatch')"]
        D2 --> W2["_dispatch wrapper (instructor/distil.py:176-188)"]
        W2 --> OK2["openai_kwargs(): Format prompt"]
        OK2 --> CC["client.chat.completions.create()"]
        CC --> M
        M --> RP["response_model parsing"]
        RP --> R2["Return BaseModel instance"]
    end
    
    Phase1 --> Phase2
    Phase2 --> Phase3
    
    style J1 fill:#f9f9f9
    style M fill:#f9f9f9
    style R1 fill:#f9f9f9
    style R2 fill:#f9f9f9
```

Sources: [instructor/distil.py:132-208](), [instructor/distil.py:176-188](), [instructor/distil.py:190-201](), [instructor/distil.py:210-257](), [instructor/distil.py:259-290](), [examples/distilations/three_digit_mul.py:1-73](), [docs/blog/posts/distilation-part1.md:126-134]()

### Mode Comparison

The `mode` parameter in `@instructions.distil()` controls execution behavior:

| Mode | Function Behavior | Return Value | Data Logged | Use Case |
|------|------------------|--------------|-------------|----------|
| `"distil"` | Executes original function | Original function result | Yes (via `track()`) | Generating training data |
| `"dispatch"` | Calls fine-tuned model | Model prediction from API | No | Production inference with fine-tuned model |

The mode determines which wrapper is returned by the decorator: `_distil` at [instructor/distil.py:190-201]() or `_dispatch` at [instructor/distil.py:176-188]().

Sources: [instructor/distil.py:136-143](), [instructor/distil.py:168-203](), [instructor/distil.py:162-163]()

## Instructions Class

**Instructions Class Structure**

```mermaid
classDiagram
    class Instructions {
        +str name
        +str id
        +str unique_id
        +FinetuneFormat finetune_format
        +int indent
        +bool include_code_body
        +Logger logger
        +OpenAI client
        +__init__(name, id, log_handlers, finetune_format, indent, include_code_body, openai_client)
        +distil(name, mode, model, fine_tune_format) Callable
        +track(fn, args, kwargs, resp, name, finetune_format) None
        +openai_kwargs(name, fn, args, kwargs, base_model) OpenAIChatKwargs
    }
    
    class FinetuneFormat {
        <<enumeration>>
        MESSAGES
        RAW
    }
    
    class OpenAIChatKwargs {
        +list~ChatCompletionMessageParam~ messages
        +list~dict~ functions
    }
    
    Instructions --> FinetuneFormat : uses
    Instructions ..> OpenAIChatKwargs : generates
    Instructions --> OpenAI : wraps
```

Sources: [instructor/distil.py:99-131](), [instructor/distil.py:35-39](), [instructor/distil.py:30-33]()

### Initialization Parameters

The `Instructions.__init__()` method at [instructor/distil.py:100-130]() accepts:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `name` | `Optional[str]` | `None` | Identifier for the distillation job |
| `id` | `Optional[str]` | `uuid.uuid4()` | Unique ID for the instruction set |
| `log_handlers` | `Optional[list[logging.Handler]]` | `None` | Handlers for writing training data (e.g., `FileHandler`) |
| `finetune_format` | `FinetuneFormat` | `FinetuneFormat.MESSAGES` | Output format (`MESSAGES` or `RAW`) |
| `indent` | `int` | `2` | JSON indentation for logged data |
| `include_code_body` | `bool` | `False` | Whether to include function source in prompts |
| `openai_client` | `Optional[OpenAI]` | `OpenAI()` | Client for dispatch mode |

Sources: [instructor/distil.py:100-130]()

### Key Methods

**distil() Decorator**

The `distil()` method at [instructor/distil.py:132-208]() is a decorator factory that returns either `_distil` or `_dispatch` wrapper based on the `mode` parameter. It validates that the decorated function returns a `BaseModel` subclass.

**track() Method**

The `track()` method at [instructor/distil.py:210-257]() serializes function calls into fine-tuning format:
- For `FinetuneFormat.MESSAGES`: Generates OpenAI chat format with system/user/assistant messages
- For `FinetuneFormat.RAW`: Generates function metadata with raw inputs/outputs

**openai_kwargs() Method**

The `openai_kwargs()` method at [instructor/distil.py:259-290]() constructs the prompt structure:
- System message: Function signature (and optionally full source code)
- User message: Function call with arguments formatted as `fn(arg1, kwarg1=val1)`

Sources: [instructor/distil.py:132-290]()

## Quick Start Example

Here's a minimal example showing the complete workflow from data collection to deployment:

**Step 1: Set up Instructions and define model**

The `Instructions` class at [instructor/distil.py:99-131]() is initialized with logging handlers that write training data to disk:

```python
import logging
from instructor import Instructions
from pydantic import BaseModel

# Configure logging to write to JSONL file
instructions = Instructions(
    name="three_digit_multiply",
    finetune_format="messages",
    log_handlers=[logging.FileHandler("math_finetunes.jsonl")]
)

class Multiply(BaseModel):
    a: int
    b: int
    result: int
```

See [examples/distilations/three_digit_mul.py:6-21]() for the complete setup.

**Step 2: Decorate function (Distil Mode)**

Apply the `@instructions.distil` decorator to automatically log each execution:

```python
@instructions.distil
def fn(a: int, b: int) -> Multiply:
    result = a * b
    return Multiply(a=a, b=b, result=result)

# Each call generates a training example in math_finetunes.jsonl
for _ in range(100):
    fn(random.randint(100, 999), random.randint(100, 999))
```

The `@distil` decorator at [instructor/distil.py:132-208]() wraps the function to call `Instructions.track()` after each execution. See [examples/distilations/three_digit_mul.py:24-72]() for the complete example.

**Step 3: Fine-tune the model**

Use the Instructor CLI to upload the training data and create a fine-tuning job:

```bash
instructor jobs create-from-file math_finetunes.jsonl
```

This returns a model ID like `ft:gpt-3.5-turbo-0125:personal::9i1JeuxJ`. See [docs/blog/posts/distilation-part1.md:126-134]() for CLI usage.

**Step 4: Deploy with Dispatch Mode**

Update the decorator to use the fine-tuned model:

```python
@instructions.distil(
    mode="dispatch",
    model="ft:gpt-3.5-turbo-0125:personal::9i1JeuxJ"
)
def fn(a: int, b: int) -> Multiply:
    # Function body is not executed in dispatch mode
    result = a * b
    return Multiply(a=a, b=b, result=result)

# Now calls the fine-tuned model instead of executing the function
result = fn(972, 508)
```

The `_dispatch` wrapper at [instructor/distil.py:176-188]() intercepts the call and sends it to the fine-tuned model. The original function body remains for backward compatibility. See [examples/distilations/three_digit_mul_dispatch.py:30-44]() for the complete example.

For detailed information about each mode:
- **Distillation Mode**: See page 10.1 for data collection internals
- **Dispatch Mode**: See page 10.2 for deployment patterns

Sources: [examples/distilations/three_digit_mul.py:1-73](), [examples/distilations/three_digit_mul_dispatch.py:1-52](), [instructor/distil.py:132-208](), [instructor/distil.py:176-188](), [docs/blog/posts/distilation-part1.md:126-134]()

## Training Data Generation

**Data Flow in Distil Mode**

```mermaid
sequenceDiagram
    participant U as "User Code"
    participant D as "_distil wrapper<br/>(distil.py:190-201)"
    participant F as "Original fn()"
    participant T as "Instructions.track()<br/>(distil.py:210-257)"
    participant OK as "openai_kwargs()<br/>(distil.py:259-290)"
    participant GS as "get_signature_from_fn()<br/>(distil.py:40-62)"
    participant OS as "openai_schema()<br/>(function_calls.py)"
    participant L as "logger.info()"
    participant J as "math_finetunes.jsonl"
    
    U->>D: "fn(a=133, b=539)"
    D->>F: "Execute original function"
    F-->>D: "Multiply(a=133, b=539, result=71687)"
    D->>T: "track(fn, args, kwargs, resp)"
    
    Note over T: "Build training example"
    T->>OK: "Generate prompt messages"
    OK->>GS: "Extract function signature"
    GS-->>OK: "def fn(a: int, b: int) -> Multiply"
    OK-->>T: "OpenAIChatKwargs with messages"
    
    T->>OS: "Get function call schema"
    OS-->>T: "openai_function_call dict"
    
    T->>T: "Combine messages + function_call + schema"
    T->>L: "json.dumps(training_example)"
    L->>J: "Append JSONL line"
    D-->>U: "Return Multiply instance"
```

Sources: [instructor/distil.py:190-201](), [instructor/distil.py:210-257](), [instructor/distil.py:259-290](), [instructor/distil.py:40-62]()

### Generated Format (MESSAGES)

The `FinetuneFormat.MESSAGES` format at [instructor/distil.py:233-246]() produces OpenAI chat completions format:

| Field | Content | Generated By |
|-------|---------|--------------|
| `messages[0]` (system) | Function signature + docstring | `openai_kwargs()` via `get_signature_from_fn()` |
| `messages[1]` (user) | `"Return fn(a, b=c)"` | `openai_kwargs()` formatting arguments |
| `messages[2]` (assistant) | `function_call` with JSON args | `track()` + `BaseModel.model_dump_json()` |
| `functions[0]` | OpenAI function schema | `openai_schema()` from [instructor/processing/function_calls.py]() |

See [examples/distilations/math_finetunes.jsonl:1]() for a complete example of generated training data.

Sources: [instructor/distil.py:233-246](), [instructor/distil.py:259-290](), [examples/distilations/math_finetunes.jsonl:1-11]()

### Generated Format (RAW)

The `FinetuneFormat.RAW` format at [instructor/distil.py:248-257]() produces a simpler dictionary structure containing:
- `fn_name`: Function name
- `fn_repr`: Full function source via `format_function()`
- `args`, `kwargs`: Raw inputs
- `resp`: `BaseModel.model_dump()` output
- `schema`: `BaseModel.model_json_schema()`

Sources: [instructor/distil.py:248-257](), [instructor/distil.py:66-82]()

## Fine-tuning Process

### CLI Commands

The Instructor CLI provides commands for managing fine-tuning jobs. The primary command for creating jobs from distilled data is:

```bash
instructor jobs create-from-file math_finetunes.jsonl
```

This uploads the JSONL file to OpenAI and initiates a fine-tuning job. The job returns a model ID like `ft:gpt-3.5-turbo-0125:personal::9i1JeuxJ`.

Sources: [docs/blog/posts/distilation-part1.md:126-134]()

### Switching to Dispatch Mode

Once fine-tuning completes, update the decorator with the fine-tuned model ID:

```python
@instructions.distil(
    mode="dispatch",
    model="ft:gpt-3.5-turbo-0125:personal::9i1JeuxJ"
)
def fn(a: int, b: int) -> Multiply:
    # Function body is not executed in dispatch mode
    resp = a * b
    return Multiply(a=a, b=b, result=resp)
```

See [examples/distilations/three_digit_mul_dispatch.py:30-34]() for a complete example. Note that the function body remains for backward compatibility but is never executed when `mode="dispatch"`.

Sources: [examples/distilations/three_digit_mul_dispatch.py:30-44](), [instructor/distil.py:176-188]()

## Dispatch Mode Execution

**Dispatch Mode Request Flow**

```mermaid
sequenceDiagram
    participant U as "User Code"
    participant W as "_dispatch wrapper"
    participant OK as "Instructions.openai_kwargs()"
    participant C as "client.chat.completions.create()"
    participant API as "Fine-tuned Model"
    participant P as "Response Parser"
    
    U->>W: fn(a=972, b=508)
    Note over W: Original function NOT called
    W->>OK: Generate prompt from args
    OK-->>W: OpenAIChatKwargs
    W->>C: Create completion request
    Note over C: model='ft:gpt-3.5-turbo:...'
    Note over C: response_model=Multiply
    C->>API: POST request
    API-->>C: ChatCompletion
    C->>P: Parse via response_model
    P-->>C: Multiply instance
    C-->>W: Multiply(a=972, b=508, result=493056)
    W-->>U: Return Multiply
```

Sources: [instructor/distil.py:176-188](), [examples/distilations/three_digit_mul_dispatch.py:30-51]()

The `_dispatch` wrapper at [instructor/distil.py:176-188]() constructs the API call by:

1. Calling `openai_kwargs()` to format the function signature and arguments into messages
2. Passing `response_model=return_base_model` to enable structured output parsing
3. Using `self.client.chat.completions.create()` with the fine-tuned model
4. Returning the parsed Pydantic model instance

Note that the `response_model` parameter is added by the `instructor.from_openai()` patch and is not part of the standard OpenAI SDK.

Sources: [instructor/distil.py:176-188](), [instructor/distil.py:183-188]()

## Advanced Configuration

### Fine-tune Format Options

The `FinetuneFormat` enum at [instructor/distil.py:35-38]() defines two output formats:

**MESSAGES Format**
- Default format used by OpenAI fine-tuning
- Generates chat completion format with system/user/assistant roles
- Includes function calling schema in `functions` field
- Implemented at [instructor/distil.py:233-246]()

**RAW Format**
- Simplified format containing function metadata
- Stores `fn_name`, `fn_repr`, `args`, `kwargs`, `resp`, and `schema`
- Does not use chat format or function calling
- Implemented at [instructor/distil.py:248-257]()

Set the format via the `finetune_format` parameter when instantiating `Instructions`.

Sources: [instructor/distil.py:35-39](), [instructor/distil.py:233-257]()

### Code Body Inclusion

By default, `openai_kwargs()` uses `get_signature_from_fn()` at [instructor/distil.py:40-62]() to extract only the function signature and docstring.

Setting `include_code_body=True` switches to `format_function()` at [instructor/distil.py:66-82](), which includes the full source code in the system message. This provides more context to the model but increases token usage.

The logic is at [instructor/distil.py:267-270]():
```python
if self.include_code_body:
    func_def = format_function(fn)
else:
    func_def = get_signature_from_fn(fn)
```

Sources: [instructor/distil.py:100-108](), [instructor/distil.py:267-270]()

### Custom OpenAI Client

The `Instructions` class accepts an `openai_client` parameter to use a custom or pre-configured OpenAI client:

```python
import instructor
from openai import OpenAI

custom_client = instructor.from_openai(OpenAI(api_key="..."))

instructions = Instructions(
    name="my_function",
    openai_client=custom_client,
)
```

This is required for dispatch mode and can be useful for controlling API settings like timeouts or base URLs. See [examples/distilations/three_digit_mul_dispatch.py:8-20]() for usage.

Sources: [instructor/distil.py:108](), [instructor/distil.py:126](), [examples/distilations/three_digit_mul_dispatch.py:8-20]()

## Real-world Applications and Performance

### Use Cases for Fine-tuning and Distillation

Fine-tuning with Instructor is particularly valuable for:

**1. Compressing Iterative Processes**

Complex multi-step processes can be distilled into single model calls. For example, Chain of Density summarization normally requires multiple sequential LLM calls, but can be distilled:

```python
@instructions.distil
def distil_summarization(text: str) -> GeneratedSummary:
    # Original: Multiple LLM calls with refinement loops
    summary_chain = summarize_article(text)
    return GeneratedSummary(summary=summary_chain[-1])
```

After fine-tuning, a single model call replaces the entire iterative process.

**2. Optimizing Validation-Heavy Workflows**

Functions with extensive Pydantic validation can be distilled to fine-tuned models that inherently produce valid outputs, reducing retry overhead.

**3. Reducing Complex Pipeline Latency**

RAG pipelines with query understanding, retrieval, and formatting steps can be distilled into streamlined models that maintain quality while reducing steps. See [docs/blog/posts/rag-and-beyond.md]() for RAG optimization patterns.

**4. Creating Specialized Extractors**

Domain-specific extraction functions (e.g., medical records, legal documents) can be distilled into specialized models with improved accuracy on your specific data.

Sources: [docs/blog/posts/distilation-part1.md:94-173](), [docs/blog/posts/rag-and-beyond.md:1-244](), [docs/blog/posts/validation-part1.md:1-492]()

### Performance Improvements

Real-world distillation results demonstrate significant improvements:

**Chain of Density Summarization**

| Metric | Original (GPT-4, Multi-step) | Distilled (GPT-3.5, Single Call) | Improvement |
|--------|------------------------------|----------------------------------|-------------|
| Mean Latency | 49.5 seconds | 2.1 seconds | **23.6x faster** |
| Cost per Summary | $0.65 | $0.0091 | **71.4x cheaper** |
| Entity Density | 0.15 | 0.14-0.15 | Maintained quality |

**Simple Function Distillation (3-digit multiplication)**

| Metric | Original Function | Fine-tuned Model |
|--------|------------------|------------------|
| Latency | ~0ms (local compute) | ~100-200ms (API call) |
| Accuracy | 100% (deterministic) | ~98-99% (model-dependent) |
| Use Case | Simple operations | Complex pattern learning |

**Key Insights:**
- Distillation excels when compressing **iterative or multi-step** processes
- Simple deterministic functions may not benefit from distillation
- Cost reduction is most significant for processes using expensive models (GPT-4) distilled to cheaper ones (GPT-3.5)
- Latency improvements are dramatic for processes with multiple sequential LLM calls

Sources: [docs/blog/posts/distilation-part1.md:23-173](), [examples/distilations/three_digit_mul_dispatch.py:43-51]()

## Integration with Other Instructor Features

Distillation works well with other Instructor features:

- **Pydantic Validation**: The distilled model outputs are validated using Pydantic
- **Function Calls**: Distillation leverages OpenAI's function calling API
- **CLI Tools**: Fine-tuning jobs can be managed using Instructor's CLI

```mermaid
flowchart TB
    subgraph "Instructor Ecosystem"
        A["Distillation Feature"] --- B["Pydantic Validation"]
        A --- C["Function Calls API"]
        A --- D["CLI Tools"]
        A --- E["Response Processing"]
    end
```

Sources: [docs/blog/posts/distilation-part1.md:101-135](), [docs/blog/posts/chain-of-density.md:475-482]()

## Conclusion

Distillation in Instructor provides a powerful way to transform Python functions into fine-tuned language models. By automating the data collection process and providing tools for model deployment, it enables more efficient use of LLMs in production systems. This feature is particularly valuable for reducing costs, improving latency, and maintaining backward compatibility while leveraging the capabilities of language models.

---

