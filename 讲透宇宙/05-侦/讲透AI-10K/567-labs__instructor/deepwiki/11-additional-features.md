<!-- source: DeepWiki mcp.deepwiki.com · repo 567-labs/instructor · page 11 Additional Features · fetched 2026-11-19 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pyright.yml](.github/workflows/pyright.yml)
- [.github/workflows/scheduled-release.yml](.github/workflows/scheduled-release.yml)
- [instructor/batch/models.py](instructor/batch/models.py)
- [instructor/cli/usage.py](instructor/cli/usage.py)
- [instructor/client.py](instructor/client.py)
- [instructor/hooks.py](instructor/hooks.py)
- [instructor/providers/anthropic/utils.py](instructor/providers/anthropic/utils.py)
- [instructor/providers/bedrock/client.py](instructor/providers/bedrock/client.py)
- [instructor/providers/gemini/utils.py](instructor/providers/gemini/utils.py)
- [instructor/utils/core.py](instructor/utils/core.py)
- [instructor/validators.py](instructor/validators.py)
- [tests/llm/test_genai/test_utils.py](tests/llm/test_genai/test_utils.py)
- [tests/llm/test_openai/test_hooks.py](tests/llm/test_openai/test_hooks.py)
- [tests/test_process_response.py](tests/test_process_response.py)
- [tests/test_response_model_conversion.py](tests/test_response_model_conversion.py)
- [tests/test_schema.py](tests/test_schema.py)

</details>



This page documents the advanced capabilities of the Instructor library that extend beyond basic structured data extraction. These features enable production-ready applications with multimodal inputs, fine-tuning through distillation, custom behavior via hooks, performance optimization through caching, and scalable processing with batch and asynchronous operations.

For core concepts like patching mechanisms and response models, see [Core Concepts](3). For provider-specific implementations, see [Provider Integration](4).

## Multimodal Support

Instructor provides a unified, provider-agnostic interface for working with multimodal inputs including images, audio files, and PDFs. The system abstracts provider-specific formatting requirements through a common interface while maintaining optimal performance for each provider.

**Multimodal Class Architecture**

```mermaid
flowchart TD
    subgraph "instructor.multimodal"
        A[Image] --> D["from_url()"]
        A --> E["from_path()"]
        A --> F["from_base64()"]
        A --> G["autodetect()"]
        
        B[Audio] --> H["from_url()"]
        B --> I["from_path()"]
        
        C[PDF] --> J["from_url()"]
        C --> K["from_path()"]
        C --> L["from_base64()"]
        C --> M["autodetect()"]
    end
    
    subgraph "Provider Conversion Methods"
        N["to_openai()"]
        O["to_anthropic()"]
        P["to_genai()"]
        Q["to_mistral()"]
    end
    
    A --> N
    A --> O
    A --> P
    
    B --> N
    B --> O
    B --> P
    
    C --> N
    C --> O
    C --> P
    C --> Q
```

### Image Processing

The `Image` class handles image loading and provider-specific conversion. It supports multiple input formats and automatically converts to the appropriate format for each provider.

**Key Methods:**
- `Image.from_url()` - Load from URL
- `Image.from_path()` - Load from file path
- `Image.from_base64()` - Load from base64 string
- `Image.autodetect()` - Automatically detect input type

The `autodetect_images` parameter in client calls enables automatic conversion of image URLs or paths in messages.

Sources: [instructor/processing/multimodal.py:57-299]()

### Audio Processing

The `Audio` class at [instructor/processing/multimodal.py:301-459]() provides audio file support for OpenAI and Google Gemini providers. It handles loading from URLs, Google Cloud Storage URLs, and file paths with appropriate format conversion.

**Supported Methods:**
- `Audio.from_url()` - Load from HTTP/HTTPS URL
- `Audio.from_gs_url()` - Load from Google Cloud Storage URL
- `Audio.from_path()` - Load from local file path
- `Audio.from_base64()` - Load from base64 data URI
- `Audio.autodetect()` - Automatically detect source type
- `Audio.autodetect_safely()` - Safe autodetection with fallback

**Valid Audio MIME Types:**
The class supports multiple audio formats including `audio/aac`, `audio/flac`, `audio/mp3`, `audio/m4a`, `audio/mpeg`, `audio/wav`, `audio/webm`, and others as defined in `VALID_AUDIO_MIME_TYPES`.

**Provider Conversion:**
- `to_openai()` - Converts to OpenAI's input_audio format
- `to_genai()` - Converts to Google GenAI's Part format

Sources: [instructor/processing/multimodal.py:301-459]()

### PDF Processing

The `PDF` class at [instructor/processing/multimodal.py:488-759]() enables PDF document processing across providers. It includes specialized variants for provider-specific features like caching and file API integration.

**Core Classes:**
- `PDF` - Basic PDF processing with URL, path, and base64 support
- `PDFWithCacheControl` - Anthropic caching support with automatic cache control
- `PDFWithGenaiFile` - Google Gemini Files API integration with upload/retrieval support

**Key Methods:**
- `PDF.from_url()` - Load from HTTP/HTTPS URL
- `PDF.from_gs_url()` - Load from Google Cloud Storage URL
- `PDF.from_path()` - Load from local file path
- `PDF.from_base64()` - Load from base64 data URI
- `PDF.from_raw_base64()` - Load from raw base64 string (validates PDF header)
- `PDF.autodetect()` - Automatically detect source type
- `PDF.autodetect_safely()` - Safe autodetection with fallback

**Provider Conversion:**
- `to_openai()` - Converts to OpenAI's file/input_file format
- `to_anthropic()` - Converts to Anthropic's document format with URL or base64 source
- `to_mistral()` - Converts to Mistral's document_url format
- `to_genai()` - Converts to Google GenAI's Part format

**Special PDF Classes:**

`PDFWithCacheControl` at [instructor/processing/multimodal.py:761-769]() automatically adds cache control for Anthropic prompt caching:
```python
def to_anthropic(self) -> dict[str, Any]:
    result = super().to_anthropic()
    result["cache_control"] = {"type": "ephemeral"}
    return result
```

`PDFWithGenaiFile` at [instructor/processing/multimodal.py:771-832]() provides integration with Google's Files API:
- `from_new_genai_file()` - Upload new file and wait for processing
- `from_existing_genai_file()` - Use previously uploaded file by name

Sources: [instructor/processing/multimodal.py:488-832]()

### Helper Functions

The multimodal module provides helper functions for automatic conversion:

**`convert_contents()`** at [instructor/processing/multimodal.py:834-880]():
- Converts content items to provider-specific format
- Handles strings, dicts, Image, Audio, and PDF objects
- Returns formatted content based on Mode (OpenAI, Anthropic, Gemini, etc.)

**`convert_messages()`** at [instructor/processing/multimodal.py:922-1003]():
- Converts entire message arrays to provider format
- Supports `autodetect_images` parameter for automatic media detection
- Handles cache control for Anthropic images via `ImageWithCacheControl`

**`autodetect_media()`** at [instructor/processing/multimodal.py:882-920]():
- Automatically detects and converts Image, Audio, or PDF from source
- Uses MIME type detection and data URI parsing
- Falls back to original source if detection fails

Sources: [instructor/processing/multimodal.py:834-1003]()

## Function Distillation

The distillation system enables "distilling" Python function capabilities into fine-tuned models, replacing computationally expensive operations with efficient model inferences. This represents a unique approach to AI optimization by automatically generating training data from function executions.

**Distillation Process Flow**

```mermaid
flowchart TD
    A["Python Function"] -->|"@instructions.distil"| B["Decorated Function"]
    B -->|"Function Execution"| C["Pydantic Response"]
    B -->|"Automatic Logging"| D["JSONL Dataset"]
    D -->|"instructor jobs create-from-file"| E["Fine-tuned Model"]
    E -->|"@instructions.distil(model='ft-model', mode='dispatch')"| F["Optimized Function"]
    
    subgraph "Data Collection Phase"
        A
        B
        C
        D
    end
    
    subgraph "Model Training Phase"
        E
    end
    
    subgraph "Production Deployment"
        F
    end
```

### Instructions Class Architecture

The `Instructions` class at [instructor/distil.py:99-131]() manages the distillation lifecycle through configuration and logging:

**Initialization Parameters:**
- `name` - Optional function identifier for dataset organization
- `id` - Optional unique identifier (defaults to UUID)
- `log_handlers` - List of logging handlers for dataset storage (e.g., `FileHandler`)
- `finetune_format` - Output format enum (FinetuneFormat.MESSAGES or FinetuneFormat.RAW)
- `indent` - JSON indentation for output (default: 2)
- `include_code_body` - Whether to include function source code in training data
- `openai_client` - Optional OpenAI client for dispatch mode

**FinetuneFormat Enum:**
The `FinetuneFormat` enum at [instructor/distil.py:35-38]() defines output formats:
- `MESSAGES` - OpenAI messages format with function calls
- `RAW` - Raw format with function metadata, args, kwargs, and response

**Distillation Modes:**
The `distil()` decorator at [instructor/distil.py:132-208]() supports two modes:
- `mode="distil"` - Records function calls and responses for training data generation
- `mode="dispatch"` - Replaces function execution with fine-tuned model API calls

**Internal Methods:**
- `track()` at [instructor/distil.py:210-258]() - Logs function execution data in selected format
- `openai_kwargs()` at [instructor/distil.py:259-291]() - Generates OpenAI-compatible message format

Sources: [instructor/distil.py:35-291]()

### Implementation Pattern

The distillation decorator at [instructor/distil.py:132-208]() transforms regular functions into data-generating training pipelines:

**Decorator Signature:**
```python
def distil(
    self,
    *args: Any,
    name: Optional[str] = None,
    mode: Literal["distil", "dispatch"] = "distil",
    model: str = "gpt-3.5-turbo",
    fine_tune_format: Optional[FinetuneFormat] = None,
)
```

**Workflow:**
1. **Data Collection** (mode="distil"): Function executions generate training examples logged to JSONL
2. **Dataset Creation**: Logs formatted in OpenAI fine-tuning format with function schemas
3. **Model Training**: Use `instructor jobs create-from-file` CLI command
4. **Production Deployment** (mode="dispatch"): Function replaced with fine-tuned model calls

**Return Type Validation:**
The decorator validates at [instructor/distil.py:85-96]() that functions return Pydantic `BaseModel` subclasses using `is_return_type_base_model_or_instance()`.

**Function Formatting:**
- `get_signature_from_fn()` at [instructor/distil.py:40-63]() extracts function signature and docstring
- `format_function()` at [instructor/distil.py:65-83]() extracts full function source code

Sources: [instructor/distil.py:40-208]()

### CLI Integration

The distillation system integrates with Instructor's CLI tools for fine-tuning job management:

**Creating Fine-tuning Jobs:**
```bash
instructor jobs create-from-file finetune_data.jsonl
```

**Monitoring Jobs:**
```bash
instructor jobs list
instructor jobs get <job_id>
```

Sources: [docs/blog/posts/distilation-part1.md:132-134]()

### Performance Benefits

Distillation can achieve significant performance improvements:

- **Latency Reduction**: 20x faster execution for complex processes
- **Cost Reduction**: 50x lower costs compared to iterative approaches
- **Scalability**: Fine-tuned models handle high-throughput scenarios

Real-world applications include Chain of Density summarization, where multi-step reasoning processes are distilled into single model calls.

Sources: [docs/blog/posts/distilation-part1.md:88-98]()

## Hooks and Events

The hooks system provides event-driven interception points throughout the completion lifecycle, enabling custom logging, error handling, and performance monitoring without modifying core application code.

**Hook Event Flow**

```mermaid
flowchart LR
    A["User Code"] -->|"API Call"| B["Instructor Client"]
    
    B -->|"completion:kwargs"| C["Hook Handlers"]
    B -->|"Request"| D["LLM Provider API"]
    
    D -->|"Response"| B
    B -->|"completion:response"| C
    
    B -->|"Process Response"| E["Parsing/Validation"]
    E -->|"Validation Error"| F["Retry Logic"]
    E -->|"parse:error"| C
    
    F -->|"Max Retries Reached"| C
    F -->|"completion:last_attempt"| C
    
    E -->|"Valid Response"| G["Pydantic Object"]
    G --> A
```

### Hook Event Types

The hooks system provides the following event types as referenced in the system diagrams:

| Event | Description | Timing | Data Provided |
|-------|-------------|--------|---------------|
| `completion:kwargs` | Fired when completion arguments are provided | Before API call | Request kwargs including messages, model, response_model |
| `completion:response` | Fired when response is received from LLM | After API call | Raw API response object |
| `completion:error` | Fired when error occurs during completion | On API errors | Exception details |
| `parse:error` | Fired when error occurs parsing response | During validation | ValidationError with details |
| `completion:last_attempt` | Fired when max retries exhausted | On final retry | Error context from all attempts |

**Hook Integration Points:**
As shown in Diagram 6 (Cross-Cutting Concerns Integration), hooks integrate at multiple stages:
1. Request preparation - `completion:kwargs` provides observability before API calls
2. Response handling - `completion:response` enables logging of raw responses
3. Error handling - `parse:error` and `completion:error` for failure tracking
4. Retry logic - `completion:last_attempt` for final failure handling

### Hook Registration

Hooks are registered using the `on` method of the client:

```python
def log_completion_kwargs(*args, **kwargs):
    print("Completion arguments:", kwargs)

client.on("completion:kwargs", log_completion_kwargs)
```

### Use Cases

**Performance Monitoring:**
- Track API call latency
- Monitor token usage
- Measure retry rates

**Error Handling:**
- Custom error logging
- Fallback mechanisms
- Alert systems

**Development Tools:**
- Request/response debugging
- Usage analytics
- Cost tracking

Sources: [docs/concepts/hooks.md:16-54](), [docs/concepts/hooks.md:110-162]()

## Caching and Performance

Instructor provides multiple caching strategies to optimize performance and reduce costs, from simple in-memory caching to distributed Redis solutions. The caching system is essential for production applications where repeated API calls can be expensive.

**Caching Strategy Comparison**

| Strategy | Speed | Persistence | Distribution | Use Case |
|----------|-------|-------------|--------------|----------|
| `functools.cache` | 200,000x faster | No | Single process | Development/testing |
| `diskcache` | 5-10x faster | Yes | Single machine | Local applications |
| `Redis` | 20-50x faster | Yes | Multi-process | Production systems |

### Provider-Specific Caching

**Anthropic Prompt Caching**
Anthropic supports native prompt caching for large text inputs and multimodal content. Cache control is specified via content block metadata:

```python
messages=[{
    "role": "user",
    "content": [
        {
            "type": "text",
            "text": "<large_context>" + context + "</large_context>",
            "cache_control": {"type": "ephemeral"}
        }
    ]
}]
```

**OpenAI Prompt Caching**
OpenAI provides prompt caching for supported models. The caching is automatic based on prompt prefixes.

### Multimodal Caching

Specialized classes at [instructor/processing/multimodal.py]() provide caching for multimodal inputs:

**`ImageWithCacheControl`** at [instructor/processing/multimodal.py:461-486]():
- Extends `Image` class with `cache_control` field
- `from_image_params()` factory method creates instances from image parameter dictionaries
- `to_anthropic()` includes cache_control in output

**`PDFWithCacheControl`** at [instructor/processing/multimodal.py:761-769]():
- Extends `PDF` class with automatic cache control
- Overrides `to_anthropic()` to always include `{"type": "ephemeral"}` cache control
- Enables PDF caching without explicit configuration

**`PDFWithGenaiFile`** at [instructor/processing/multimodal.py:771-832]():
- Integrates with Google GenAI Files API for server-side caching
- `from_new_genai_file()` uploads and waits for file processing with retry logic
- `from_existing_genai_file()` references previously uploaded files by name
- Files remain cached on Google's servers for reuse across requests

Sources: [instructor/processing/multimodal.py:461-832](), [docs/integrations/anthropic.md:396-470]()

### Custom Caching Implementation

Instructor supports custom caching decorators that work with Pydantic models:

**Key Features:**
- Automatic serialization/deserialization with `model_dump_json()` and `model_validate_json()`
- Schema-based cache invalidation
- TTL (Time To Live) support
- Error handling for cache failures

**Performance Benefits:**
- Development: 207,636x speed improvement with `functools.cache`
- Production: 50-80% cost reduction with proper cache hit rates
- Latency: Sub-millisecond response times for cached results

Sources: [docs/blog/posts/caching.md:32-55](), [docs/blog/posts/caching.md:577-621]()

## Batch Processing

Instructor provides batch processing capabilities for handling large-scale operations efficiently. The system supports both programmatic batch processing and CLI-based batch management for production workloads.

**Batch Processing Architecture**

```mermaid
flowchart TD
    A["Input Dataset"] --> B["Batch Controller"]
    B --> C["Worker Pool"]
    C --> D["Worker 1"]
    C --> E["Worker 2"]
    C --> F["Worker 3"]
    D --> G["Results Aggregator"]
    E --> G
    F --> G
    G --> H["Output Dataset"]
    
    subgraph "Error Handling"
        I["Retry Logic"]
        J["Failure Recovery"]
    end
    
    D --> I
    E --> I
    F --> I
    I --> J
    J --> G
```

### Programmatic Batch Processing

**Simple Batch Processing:**
```python
results = [
    client.chat.completions.create(
        model="gpt-4",
        response_model=OutputModel,
        messages=[{"role": "user", "content": input_text}]
    )
    for input_text in input_texts
]
```

**Async Batch Processing:**
```python
async def process_batch(items):
    tasks = [
        client.chat.completions.create(
            model="gpt-4",
            response_model=OutputModel,
            messages=[{"role": "user", "content": item}]
        )
        for item in items
    ]
    return await asyncio.gather(*tasks)
```

### CLI Batch Management

The `instructor` CLI provides batch processing capabilities for production workloads. Based on the fine-tuning integration pattern shown in [examples/distilations/three_digit_mul.py](), the CLI supports:

**Jobs Management:**
- `instructor jobs create-from-file` - Create fine-tuning jobs from JSONL datasets
- `instructor jobs list` - List active and completed jobs
- `instructor jobs get` - Retrieve job details and status

**Usage Pattern:**
The distillation workflow generates JSONL files (as seen in [examples/distilations/math_finetunes.jsonl]()) which can be used to create fine-tuning jobs:

```bash
instructor jobs create-from-file math_finetunes.jsonl
```

**JSONL Format:**
Each line contains a complete training example with:
- `messages` array with system, user, and assistant messages
- `functions` array with function schemas
- Function call responses in assistant messages

**Error Handling:**
- Validation of JSONL format before upload
- Progress tracking during job creation
- Status monitoring for job completion

### Performance Considerations

**Concurrency Control:**
- Rate limiting to respect API limits
- Semaphore-based concurrency control
- Backoff strategies for rate limit handling

**Resource Management:**
- Memory-efficient streaming for large datasets
- Disk-based temporary storage for intermediate results
- Configurable batch sizes

Sources: [docs/blog/posts/chain-of-density.md:480-483](), [docs/blog/posts/learn-async.md:154-203]()

## Asynchronous Processing

Instructor provides comprehensive async support for concurrent processing, enabling high-throughput applications with proper concurrency control and error handling.

**Async Processing Flow**

```mermaid
flowchart TD
    A["AsyncOpenAI Client"] --> B["instructor.from_openai()"]
    B --> C["Async Instructor Client"]
    C --> D["create() with await"]
    C --> E["create_partial() with await"]
    C --> F["create_iterable() with await"]
    
    subgraph "Concurrency Patterns"
        G["asyncio.gather()"]
        H["asyncio.as_completed()"]
        I["Rate Limited Processing"]
    end
    
    D --> G
    E --> H
    F --> I
    
    subgraph "Performance Benefits"
        J["200x Speed Improvement"]
        K["Concurrent API Calls"]
        L["Resource Efficiency"]
    end
    
    G --> J
    H --> K
    I --> L
```

### Async Client Setup

Async processing requires the appropriate async client and Instructor patching:

**Setup Pattern:**
1. Use async client (`AsyncOpenAI`, `AsyncAnthropic`, etc.)
2. Apply Instructor patch with `instructor.from_<provider>`
3. Use `await` with client methods

### Concurrency Patterns

**`asyncio.gather()` - Ordered Results:**
- Executes all tasks concurrently
- Returns results in input order
- Best for when all tasks must complete

**`asyncio.as_completed()` - Streaming Results:**
- Processes results as they complete
- Returns results in completion order
- Best for streaming and large datasets

**Rate-Limited Processing:**
- Uses `asyncio.Semaphore` for concurrency control
- Respects API rate limits
- Implements backoff strategies

Sources: [docs/blog/posts/learn-async.md:34-152]()

### Streaming Approaches

**Partial Streaming (`create_partial`):**
- Streams single object as it's built
- Real-time updates to Pydantic model
- Ideal for progressive UI updates

**Iterable Streaming (`create_iterable`):**
- Streams multiple objects of same type
- Yields completed objects as available
- Efficient for processing lists

### Performance Characteristics

**Speed Improvements:**
- Sequential: Baseline performance
- `asyncio.gather`: 7x faster (0.85s vs 6.17s)
- `asyncio.as_completed`: 6.5x faster (0.95s vs 6.17s)
- Rate-limited: 2x faster with controlled concurrency

**Resource Efficiency:**
- Memory-efficient streaming
- Configurable concurrency limits
- Proper error handling and recovery

Sources: [docs/blog/posts/learn-async.md:206-238](), [docs/integrations/openai.md:65-98]()

## Conclusion

The advanced features of Instructor provide powerful capabilities beyond basic structured data extraction. By leveraging multimodal support, distillation for fine-tuning, hooks, caching, batch processing, and asynchronous execution, you can build more sophisticated applications that are both performant and cost-effective.

These features allow you to:
- Process complex inputs including images, audio, and PDFs
- Optimize performance by fine-tuning models to replace expensive operations
- Customize behavior with hooks for logging and error handling
- Reduce costs with intelligent caching
- Scale your applications with batch processing and async support

By combining these advanced features with Instructor's core functionality, you can create robust, production-ready LLM-powered applications.

---

