<!-- source: DeepWiki mcp.deepwiki.com · repo 567-labs/instructor · page 9 Performance and Optimization · fetched 2026-11-19 -->

# Performance and Optimization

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
- [docs/concepts/caching.md](docs/concepts/caching.md)
- [docs/concepts/lists.md](docs/concepts/lists.md)
- [docs/concepts/maybe.md](docs/concepts/maybe.md)
- [docs/concepts/models.md](docs/concepts/models.md)
- [docs/concepts/parallel.md](docs/concepts/parallel.md)
- [docs/concepts/partial.md](docs/concepts/partial.md)
- [docs/concepts/raw_response.md](docs/concepts/raw_response.md)
- [docs/concepts/reask_validation.md](docs/concepts/reask_validation.md)
- [docs/concepts/retrying.md](docs/concepts/retrying.md)
- [docs/concepts/types.md](docs/concepts/types.md)
- [docs/concepts/usage.md](docs/concepts/usage.md)
- [examples/citations/run.py](examples/citations/run.py)

</details>



This page documents strategies for optimizing Instructor's performance including caching, asynchronous processing, streaming, retry logic, and batch operations. These techniques are essential for building production-ready applications that are both fast and cost-effective.

For core concepts like validation and response models, see [Core Concepts](3). For provider-specific implementations, see [Provider-Specific Integration](5).

## Performance Metrics Overview

Understanding performance in Instructor involves multiple dimensions:

**Performance Optimization Dimensions**

```mermaid
graph TB
    A["Performance Optimization"]
    A --> B["Latency Reduction"]
    A --> C["Cost Optimization"]
    A --> D["Throughput Scaling"]
    
    B --> B1["Time to First Token"]
    B --> B2["Total Response Time"]
    B --> B3["Retry Overhead"]
    
    C --> C1["Cache Hit Rate"]
    C --> C2["API Call Reduction"]
    C --> C3["Token Usage"]
    
    D --> D1["Concurrent Requests"]
    D --> D2["Batch Processing"]
    D --> D3["Streaming Patterns"]
```

| Optimization Type | Primary Benefit | Implementation Complexity | Best For |
|------------------|-----------------|--------------------------|----------|
| Caching | 200,000x speed improvement, 50-90% cost reduction | Low | Repeated queries, static data |
| Async Processing | 7x faster with concurrent requests | Medium | High-throughput applications |
| Streaming | 5x faster time-to-first-token | Low | Real-time UIs, progressive display |
| Retry Logic | Improved reliability, 95%+ success rate | Low | Production systems with validation |
| Batch Processing | 3-7x cost reduction | Medium | Large dataset processing |

Sources: [docs/blog/posts/caching.md:577-586](), [docs/blog/posts/learn-async.md:206-214](), [docs/blog/posts/generator.md:66-111]()

## Caching Strategies

Instructor provides multiple caching strategies to optimize performance and reduce costs, from simple in-memory caching to distributed Redis solutions. Effective caching is critical for production applications where repeated API calls can be expensive.

**Caching Architecture**

```mermaid
flowchart TD
    A["client.create()"] --> B{"Cache Check"}
    B -->|"Hit"| C["Return Cached Model"]
    B -->|"Miss"| D["LLM API Call"]
    D --> E["Parse Response"]
    E --> F["Validate Model"]
    F --> G["Store in Cache"]
    G --> H["Return Model"]
    
    subgraph "Cache Key Generation"
        I["make_cache_key()"]
        J["Hash: messages + model + schema"]
    end
    
    B --> I
    I --> J
    
    subgraph "Cache Backends"
        K["AutoCache (LRU)"]
        L["DiskCache"]
        M["RedisCache"]
    end
    
    G --> K
    G --> L
    G --> M
```

Sources: [docs/concepts/caching.md:1-82]()

### Built-in Caching (v1.9.1+)

Instructor v1.9.1 introduced native caching support with drop-in cache adapters:

**Cache Adapter Setup**
Pass a cache adapter when creating the client via the `cache` parameter:

```python
from instructor import from_provider
from instructor.cache import AutoCache, DiskCache, RedisCache

# In-memory LRU cache
client = from_provider("openai/gpt-4o", cache=AutoCache(maxsize=1000))

# Persistent disk cache
client = from_provider("anthropic/claude-3-haiku", cache=DiskCache(directory=".cache"))

# Distributed Redis cache
client = from_provider("google/gemini-2.5-flash", cache=RedisCache(host="localhost"))
```

The `cache` parameter flows through to all provider implementations via `**kwargs`.

**Cache Key Design**
The `make_cache_key()` function at [instructor/cache/__init__.py]() generates deterministic SHA-256 keys based on:

| Component | Why It Matters |
|-----------|----------------|
| `model` | Different models yield different answers |
| `messages` / `contents` | Full chat history affects output |
| `mode` | JSON vs TOOLS vs RESPONSES changes formatting |
| `response_model` schema | Any schema change busts cache automatically |

**Per-Call TTL Override**
Set expiration for individual calls with `cache_ttl`:

```python
client.create(
    messages=[{"role": "user", "content": "Hi"}],
    response_model=User,
    cache_ttl=3600,  # 1 hour expiration
)
```

**What Gets Cached**

| Method | Cached | Notes |
|--------|--------|-------|
| `create()` | ✅ Yes | Pydantic model + raw completion JSON |
| `create_with_completion()` | ✅ Yes | Second tuple element restored from cache |
| `create_partial()` | ❌ No | Streaming generators not cached yet |
| `create_iterable()` | ❌ No | Streaming generators not cached yet |
| `stream=True` | ❌ No | Provider always invoked |

**Raw Response Reconstruction**
For `create_with_completion()`, raw completion objects are reconstructed using `SimpleNamespace`:

```python
# When caching
raw_json = completion.model_dump_json()

# When restoring
import json
from types import SimpleNamespace
restored = json.loads(raw_json, object_hook=lambda d: SimpleNamespace(**d))
```

This preserves dot-notation access patterns (e.g., `completion.usage.total_tokens`) without requiring original class definitions.

Sources: [docs/blog/posts/caching.md:37-101](), [docs/concepts/caching.md:3-93]()

### Performance Comparison

**Validated Real-World Performance**

| Strategy | First Call | Cached Call | Speed Improvement | Memory Usage | Persistence |
|----------|------------|-------------|-------------------|--------------|-------------|
| No Cache | 104ms | 104ms | 1x | Low | No |
| `functools.cache` | 104ms | **0.0005ms** | **207,636x** | Medium | No |
| `diskcache` | 104ms | 10-20ms | 5-10x | Low | Yes |
| Redis (local) | 104ms | 2-5ms | 20-50x | Low | Yes |
| Redis (network) | 104ms | 15-30ms | 3-7x | Low | Yes |

**Cost Impact Analysis**

| Application Scale | Daily Calls | Hit Rate | Daily Cost (No Cache) | Daily Cost (Cached) | Monthly Savings |
|-------------------|-------------|----------|----------------------|---------------------|-----------------|
| Small App | 1,000 | 50% | $2.00 | $1.00 | $30.00 (50%) |
| Medium App | 10,000 | 70% | $20.00 | $6.00 | $420.00 (70%) |
| Large App | 100,000 | 80% | $200.00 | $40.00 | $4,800.00 (80%) |

Sources: [docs/blog/posts/caching.md:577-621]()

### functools.cache (In-Memory)

For simple in-memory caching, use Python's built-in `functools.cache` decorator:

```python
import functools
import instructor

client = instructor.from_provider("openai/gpt-4.1-mini")

@functools.cache
def extract(data: str) -> UserDetail:
    return client.chat.completions.create(
        response_model=UserDetail,
        messages=[{"role": "user", "content": data}],
    )
```

**Benefits:**
- Zero configuration required
- 200,000x+ speed improvement for cached calls
- Perfect for development and testing

**Limitations:**
- Cache lost on process restart
- No size limits by default (use `lru_cache` for bounded cache)
- Not suitable for distributed systems
- Model changes don't invalidate cache

**Use `lru_cache` for Bounded Cache:**

```python
@functools.lru_cache(maxsize=1000)
def extract_with_limit(data: str, model: str = "gpt-3.5-turbo") -> UserDetail:
    return client.chat.completions.create(
        model=model,
        response_model=UserDetail,
        messages=[{"role": "user", "content": data}],
    )
```

Sources: [docs/concepts/caching.md:93-142](), [docs/blog/posts/caching.md:146-255]()

### diskcache (Persistent Storage)

For persistent caching between sessions, use `diskcache`:

```python
import diskcache
import functools
import instructor

cache = diskcache.Cache('./my_cache_directory')
client = instructor.from_provider("openai/gpt-4.1-mini")

def instructor_cache(func):
    return_type = inspect.signature(func).return_annotation
    
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        key = f"{func.__name__}-{functools._make_key(args, kwargs, typed=False)}"
        
        if (cached := cache.get(key)) is not None:
            return return_type.model_validate_json(cached)
        
        result = func(*args, **kwargs)
        cache.set(key, result.model_dump_json())
        return result
    
    return wrapper
```

**Benefits:**
- Survives application restarts
- Thread-safe operations
- Configurable size limits and eviction policies
- ~10,000 reads/second, ~5,000 writes/second

**Use Cases:**
- Development workflows requiring cache persistence
- Data processing pipelines that run periodically
- Applications with expensive computations
- Local development avoiding repeated API calls

Sources: [docs/concepts/caching.md:176-280](), [docs/blog/posts/caching.md:256-403]()

### Redis (Distributed Caching)

For distributed systems with multiple processes, use Redis:

```python
import redis
import functools
import instructor

cache = redis.Redis("localhost")
client = instructor.from_provider("openai/gpt-4.1-mini")

def instructor_cache(func):
    return_type = inspect.signature(func).return_annotation
    
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        key = f"{func.__name__}-{functools._make_key(args, kwargs, typed=False)}"
        
        if (cached := cache.get(key)) is not None:
            return return_type.model_validate_json(cached)
        
        result = func(*args, **kwargs)
        cache.set(key, result.model_dump_json())
        return result
    
    return wrapper
```

**Benefits:**
- 100,000+ operations/second on modern hardware
- Sub-millisecond response times
- Horizontal scaling with cluster mode
- Built-in expiration and eviction policies
- Monitoring and observability features

**Production Features:**

```python
# Connection pooling
redis_pool = redis.ConnectionPool(
    host='localhost',
    port=6379,
    max_connections=20,
    decode_responses=True
)
cache = redis.Redis(connection_pool=redis_pool)

# TTL support
cache.setex(key, ttl=3600, value=serialized_result)
```

**Use Cases:**
- Production web applications with multiple instances
- Distributed data processing across workers
- Microservices with shared caching needs
- High-frequency trading or real-time applications

Sources: [docs/concepts/caching.md:282-382](), [docs/blog/posts/caching.md:404-565]()

### Provider-Specific Caching

**Anthropic Prompt Caching**
Anthropic supports native prompt caching for large context and multimodal content:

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

Use `PDFWithCacheControl` for automatic PDF caching:

```python
from instructor.processing.multimodal import PDFWithCacheControl

pdf = PDFWithCacheControl.from_url("https://example.com/doc.pdf")
```

**OpenAI Prompt Caching**
OpenAI provides automatic prompt caching for supported models based on prompt prefixes. No explicit configuration required.

**Google GenAI Files API**
Use `PDFWithGenaiFile` for server-side file caching:

```python
from instructor.processing.multimodal import PDFWithGenaiFile

# Upload and cache on Google's servers
pdf = PDFWithGenaiFile.from_new_genai_file(
    path="document.pdf",
    display_name="My Document"
)

# Reuse cached file
pdf = PDFWithGenaiFile.from_existing_genai_file(name="files/abc123")
```

Sources: [instructor/processing/multimodal.py:761-832]()

## Streaming and Generators

Streaming reduces latency by processing results incrementally, which is critical for user-facing applications. Instructor supports two streaming patterns: partial responses and iterable responses.

**Streaming Performance Benefits**

```mermaid
flowchart LR
    subgraph "Traditional Approach"
        A1["Wait for Complete Response"] --> A2["5+ seconds"]
        A2 --> A3["Display Result"]
    end
    
    subgraph "Partial Streaming"
        B1["Stream Partial Updates"] --> B2["1 second to first token"]
        B2 --> B3["Progressive Display"]
    end
    
    subgraph "Iterable Streaming"
        C1["Stream Complete Objects"] --> C2["0.85 seconds per item"]
        C2 --> C3["Display as Available"]
    end
```

**Performance Comparison:**

| Method | Time to First Result | Total Time | Best For |
|--------|---------------------|------------|----------|
| List (no streaming) | 5.02s | 5.02s | Batch processing |
| Generator (streaming) | **1.00s** | 5.02s | Progressive UI updates |
| Async gather | 0.85s | 0.85s | Concurrent processing |

Sources: [docs/blog/posts/generator.md:66-111]()

### Partial Streaming (create_partial)

The `create_partial()` method streams incremental snapshots of a single object as it's being constructed:

```python
import instructor
from pydantic import BaseModel

client = instructor.from_provider("openai/gpt-4.1-mini")

class User(BaseModel):
    name: str
    age: int

extraction_stream = client.chat.completions.create_partial(
    response_model=User,
    messages=[{"role": "user", "content": "Jason is 25 years old"}],
    stream=True,
)

for partial in extraction_stream:
    print(partial)
    # User(name=None, age=None)
    # User(name="Jason", age=None)
    # User(name="Jason", age=25)  # Final complete object
```

**How It Works:**
1. All model fields become `Optional` in partial mode
2. The `jiter` parser processes JSON incrementally
3. Yields snapshots as fields populate
4. Last yielded value is the complete, validated object

**Use Cases:**
- Real-time UI updates (progress bars, live text)
- Immediate user feedback
- Streaming chat interfaces
- Progressive form filling

**Limitations:**
- No validator support (fields may be incomplete)
- Requires `PartialLiteralMixin` for `Literal` fields

Sources: [docs/concepts/partial.md:1-157](), [docs/blog/posts/generator.md:148-295]()

### Iterable Streaming (create_iterable)

The `create_iterable()` method streams multiple complete objects as they're available:

```python
import instructor
from typing import Iterable
from pydantic import BaseModel

client = instructor.from_provider("openai/gpt-4.1-mini")

class User(BaseModel):
    name: str
    age: int

users = client.chat.completions.create(
    response_model=Iterable[User],
    messages=[{"role": "user", "content": "Jason is 10 and John is 30"}],
    stream=True,
)

for user in users:
    print(user)
    # User(name="Jason", age=10)
    # User(name="John", age=30)
```

**How It Works:**
1. Buffers JSON chunks until complete object detected
2. Validates each object individually
3. Yields validated objects immediately
4. Continues until all objects processed

**Use Cases:**
- Processing lists of entities
- E-commerce product ranking
- Multi-item extraction
- Streaming search results

**Real-World Example:**
E-commerce product ranking with 2x faster time-to-first-result:

```python
class ProductRecommendation(BaseModel):
    product_id: str
    product_name: str

recommendations_stream = client.chat.completions.create(
    response_model=Iterable[ProductRecommendation],
    stream=True,
    messages=[...],
)

start = time.perf_counter()
for product in recommendations_stream:
    print(f"First result: {time.perf_counter() - start:.2f}s")
    # First result: 4.33s (streaming)
    # vs 8.63s (non-streaming)
    break
```

Sources: [docs/concepts/lists.md:1-177](), [docs/blog/posts/generator.md:157-322]()

### Async Streaming

Both streaming patterns support async iteration:

```python
import instructor
from pydantic import BaseModel

client = instructor.from_provider(
    "openai/gpt-4.1-mini",
    async_client=True,
)

class User(BaseModel):
    name: str
    age: int

async def stream_partial():
    user = client.chat.completions.create_partial(
        response_model=User,
        stream=True,
        messages=[{"role": "user", "content": "Jason is 12 years old"}],
    )
    async for m in user:
        print(m)

async def stream_iterable():
    users = client.chat.completions.create(
        response_model=Iterable[User],
        stream=True,
        messages=[{"role": "user", "content": "Make two up people"}],
    )
    async for user in users:
        print(user)
```

Sources: [docs/concepts/partial.md:158-203](), [docs/concepts/lists.md:137-177]()

## Asynchronous Processing

Async processing enables concurrent API calls, dramatically improving throughput for applications making multiple LLM requests. Instructor provides comprehensive async support with proper concurrency control and error handling.

**Async Processing Architecture**

```mermaid
flowchart TD
    A["async_client"] --> B["from_provider()"]
    B --> C["AsyncInstructor"]
    
    C --> D["await create()"]
    C --> E["await create_partial()"]
    C --> F["await create_iterable()"]
    
    subgraph "Concurrency Control"
        G["asyncio.gather()"]
        H["asyncio.as_completed()"]
        I["asyncio.Semaphore"]
    end
    
    D --> G
    E --> H
    F --> I
    
    subgraph "Performance Impact"
        J["7x Faster"]
        K["Ordered Results"]
        L["Rate Limiting"]
    end
    
    G --> J
    G --> K
    I --> L
```

Sources: [docs/blog/posts/learn-async.md:23-42]()

### Async Client Setup

Create an async client by setting `async_client=True`:

```python
import instructor
from pydantic import BaseModel

client = instructor.from_provider(
    "openai/gpt-4.1-mini",
    async_client=True,
)

class Person(BaseModel):
    name: str
    age: int

async def extract_person(text: str) -> Person:
    return await client.chat.completions.create(
        response_model=Person,
        messages=[{"role": "user", "content": f"Extract: {text}"}]
    )
```

**Supported Async Clients:**
- `AsyncOpenAI` (OpenAI, Groq, DeepSeek, etc.)
- `AsyncAnthropic` (Anthropic)
- `AsyncClient` (Google GenAI)
- Provider async clients automatically detected by `from_provider()`

Sources: [docs/blog/posts/learn-async.md:43-78]()

### asyncio.gather() - Concurrent Execution

Execute multiple tasks concurrently and return results in input order:

```python
async def gather_processing(items: list[str]) -> list[Person]:
    tasks = [extract_person(text) for text in items]
    persons = await asyncio.gather(*tasks)
    return persons

# Example
items = [
    "John Smith is 30",
    "Sarah Johnson is 25",
    "Mike Davis is 35"
]
persons = await gather_processing(items)
```

**Performance:**
- Sequential: 6.17s for 7 items
- `asyncio.gather`: **0.85s** for 7 items (**7.3x faster**)

**When to Use:**
- Need results in input order
- All tasks must complete
- Want fastest possible execution
- Memory usage not a concern

Sources: [docs/blog/posts/learn-async.md:101-126]()

### asyncio.as_completed() - Streaming Results

Process results as they complete, regardless of input order:

```python
async def as_completed_processing(items: list[str]) -> list[Person]:
    tasks = [extract_person(text) for text in items]
    persons = []
    
    for task in asyncio.as_completed(tasks):
        person = await task
        persons.append(person)
        print(f"Completed: {person.name}")
    
    return persons
```

**Performance:**
- `asyncio.as_completed`: **0.95s** for 7 items (**6.5x faster**)
- Slightly slower than `gather` but provides streaming

**When to Use:**
- Want to process results as they arrive
- Order doesn't matter
- Streaming data to clients
- Large datasets with memory constraints

Sources: [docs/blog/posts/learn-async.md:128-150]()

### Rate-Limited Async Processing

Control concurrency with `asyncio.Semaphore` to respect API rate limits:

```python
async def rate_limited_extract(text: str, semaphore: asyncio.Semaphore) -> Person:
    async with semaphore:
        return await extract_person(text)

async def rate_limited_gather(items: list[str], concurrency_limit: int = 3) -> list[Person]:
    semaphore = asyncio.Semaphore(concurrency_limit)
    tasks = [rate_limited_extract(text, semaphore) for text in items]
    return await asyncio.gather(*tasks)

async def rate_limited_as_completed(items: list[str], concurrency_limit: int = 3) -> list[Person]:
    semaphore = asyncio.Semaphore(concurrency_limit)
    tasks = [rate_limited_extract(text, semaphore) for text in items]
    persons = []
    
    for task in asyncio.as_completed(tasks):
        person = await task
        persons.append(person)
    
    return persons
```

**Performance with Limited Concurrency:**
- Rate-limited gather (limit=2): 3.04s for 7 items
- Rate-limited as_completed (limit=2): 3.26s for 7 items
- Still 2x faster than sequential while respecting API limits

**When to Use:**
- Working with API rate limits
- Being respectful to external services
- Managing resource consumption
- Production applications

Sources: [docs/blog/posts/learn-async.md:152-203]()

### Performance Comparison Table

| Method | Execution Time | Concurrency | Best Use Case |
|--------|---------------|-------------|---------------|
| Sequential | 6.17s | 1 | Baseline, debugging |
| `asyncio.gather` | 0.85s | 7 | Fast processing, ordered results |
| `asyncio.as_completed` | 0.95s | 7 | Streaming results, progress updates |
| Rate-limited gather | 3.04s | 2 | API-friendly, controlled load |
| Rate-limited as_completed | 3.26s | 2 | Streaming + rate limiting |

Sources: [docs/blog/posts/learn-async.md:206-214]()

### Async Streaming

Both partial and iterable streaming support async iteration:

```python
# Async partial streaming
async def stream_partial():
    extraction = client.chat.completions.create_partial(
        response_model=Person,
        stream=True,
        messages=[{"role": "user", "content": "Jason is 25"}],
    )
    async for partial in extraction:
        print(partial)

# Async iterable streaming
async def stream_iterable():
    persons = client.chat.completions.create(
        response_model=Iterable[Person],
        stream=True,
        messages=[{"role": "user", "content": "Make three people"}],
    )
    async for person in persons:
        print(person)
```

Sources: [docs/concepts/partial.md:158-203](), [docs/concepts/lists.md:137-177]()

## Retry Logic and Error Handling

Robust retry logic is essential for production LLM applications. Instructor provides built-in retry mechanisms with automatic reask functionality, and integrates seamlessly with Tenacity for advanced retry strategies.

**Retry Flow with Reask**

```mermaid
flowchart TD
    A["API Request"] --> B["LLM Response"]
    B --> C["Parse Response"]
    C --> D{"Validation"}
    
    D -->|"Success"| E["Return Model"]
    D -->|"Failure"| F{"Retries Remaining?"}
    
    F -->|"Yes"| G["Build Reask Message"]
    G --> H["Add Validation Error Context"]
    H --> I["New API Request"]
    I --> B
    
    F -->|"No"| J["InstructorRetryException"]
    J --> K["FailedAttempt History"]
    
    subgraph "Error Context"
        L["attempt_number"]
        M["exception"]
        N["completion"]
    end
    
    K --> L
    K --> M
    K --> N
```

Sources: [docs/concepts/retrying.md:458-509]()

### Built-in Retry with max_retries

Instructor's built-in retry system automatically reasks the model when validation fails:

```python
import instructor
from pydantic import BaseModel, field_validator

client = instructor.from_provider("openai/gpt-4.1-mini")

class UserDetails(BaseModel):
    name: str
    age: int
    
    @field_validator("name")
    @classmethod
    def validate_name(cls, v):
        if v.upper() != v:
            raise ValueError("Name must be in uppercase.")
        return v

model = client.chat.completions.create(
    response_model=UserDetails,
    max_retries=2,
    messages=[
        {"role": "user", "content": "Extract jason is 25 years old"},
    ],
)

assert model.name == "JASON"  # Model self-corrected to uppercase
```

**How It Works:**
1. Model returns `jason` (lowercase)
2. Validation fails with error message
3. Error message added to conversation history
4. Model reasks itself with error context
5. Model returns `JASON` (corrected)

**Reask Behavior:**
When validation fails, Instructor appends a message with error details:
```python
{
    "role": "user",
    "content": "Please correct the function call; errors encountered:\n{error_message}"
}
```

Sources: [docs/concepts/reask_validation.md:110-197]()

### Failed Attempts Tracking

When retries exhaust, `InstructorRetryException` includes comprehensive failure history:

```python
from instructor.core.exceptions import InstructorRetryException

try:
    result = client.chat.completions.create(
        response_model=UserDetails,
        messages=[{"role": "user", "content": "Extract: John is -5 years old"}],
        max_retries=3
    )
except InstructorRetryException as e:
    print(f"Failed after {e.n_attempts} attempts")
    
    for attempt in e.failed_attempts:
        print(f"Attempt {attempt.attempt_number}: {attempt.exception}")
    
    # Exception includes XML-formatted context:
    # <failed_attempts>
    #   <generation number="1">
    #     <exception>ValidationError: Age -5 is invalid</exception>
    #     <completion>{"name": "John", "age": -5}</completion>
    #   </generation>
    # </failed_attempts>
```

**FailedAttempt Object:**
- `attempt_number` - Which retry attempt failed
- `exception` - ValidationError details
- `completion` - Raw LLM response that failed

Sources: [docs/concepts/retrying.md:458-509]()

### Tenacity Integration

For advanced retry strategies, integrate Tenacity for rate limits and network errors:

```python
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from openai import RateLimitError

@retry(
    retry=retry_if_exception_type(RateLimitError),
    stop=stop_after_attempt(5),
    wait=wait_exponential(multiplier=2, min=1, max=120)
)
def rate_limit_safe_extraction(text: str) -> UserDetails:
    return client.chat.completions.create(
        response_model=UserDetails,
        messages=[{"role": "user", "content": text}]
    )
```

**Common Retry Strategies:**

| Error Type | Retry Strategy | Wait Time | Max Attempts |
|------------|---------------|-----------|--------------|
| `ValidationError` | Immediate | 1-10s exponential | 2-3 |
| `RateLimitError` | Exponential backoff | 1-120s | 5 |
| `NetworkError` | Random exponential | 4-30s | 4 |

Sources: [docs/concepts/retrying.md:166-203]()

### Context-Based Validation with Retries

Use `context` parameter for dynamic validation that adapts to runtime data:

```python
from pydantic import ValidationInfo, field_validator

class Citation(BaseModel):
    claim: str
    quote: str
    
    @field_validator('quote')
    @classmethod
    def verify_quote_exists(cls, v: str, info: ValidationInfo):
        context = info.context
        if context:
            source_text = context.get('source_text', '')
            if v not in source_text:
                raise ValueError(
                    f"Quote '{v}' not found in source text. "
                    "All quotes must be exact substrings from the source."
                )
        return v

@retry(
    retry=retry_if_exception_type(ValidationError),
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=10)
)
def extract_citation(claim: str, source_text: str) -> Citation:
    return client.chat.completions.create(
        response_model=Citation,
        messages=[...],
        context={"source_text": source_text}
    )
```

**Benefits:**
- Validation rules adapt based on runtime data
- Validate against databases, APIs, or external sources
- Multi-field dependencies with context
- Reusable validators across different contexts

Sources: [docs/concepts/retrying.md:206-341](), [docs/concepts/reask_validation.md:199-265]()

### Retry Best Practices

**Choose Appropriate Strategies:**

```python
# For rate limits - longer delays
@retry(
    wait=wait_exponential(multiplier=2, min=1, max=60),
    stop=stop_after_attempt(5)
)

# For validation errors - shorter delays
@retry(
    wait=wait_exponential(multiplier=1, min=1, max=10),
    stop=stop_after_attempt(3)
)

# For network issues - moderate delays
@retry(
    wait=wait_exponential(multiplier=1.5, min=2, max=30),
    stop=stop_after_attempt(4)
)
```

**Performance Considerations:**
- Each retry adds latency
- More retries = higher API costs
- Balance reliability with responsiveness
- Monitor retry rates for optimization

Sources: [docs/concepts/retrying.md:511-588]()

## Batch Processing

Batch processing enables efficient handling of large-scale operations with proper concurrency control and error recovery.

**Batch Processing Patterns**

```mermaid
flowchart TD
    A["Input Dataset"] --> B{"Processing Strategy"}
    
    B -->|"Small Dataset"| C["Sequential Processing"]
    B -->|"Medium Dataset"| D["asyncio.gather()"]
    B -->|"Large Dataset"| E["Rate-Limited Async"]
    
    C --> F["Single Thread"]
    D --> G["Concurrent Execution"]
    E --> H["Controlled Concurrency"]
    
    F --> I["Results"]
    G --> I
    H --> I
    
    subgraph "Error Handling"
        J["Retry Failed Items"]
        K["Store Partial Results"]
        L["Continue on Error"]
    end
    
    I --> J
    I --> K
    I --> L
```

### Simple Batch Processing

Process items sequentially or with list comprehension:

```python
# Sequential processing
results = []
for text in input_texts:
    result = client.chat.completions.create(
        response_model=OutputModel,
        messages=[{"role": "user", "content": text}]
    )
    results.append(result)

# List comprehension (eager evaluation)
results = [
    client.chat.completions.create(
        response_model=OutputModel,
        messages=[{"role": "user", "content": text}]
    )
    for text in input_texts
]
```

### Async Batch Processing

For better performance, use async processing with `asyncio.gather()`:

```python
async def process_batch(items: list[str]) -> list[OutputModel]:
    tasks = [
        client.chat.completions.create(
            response_model=OutputModel,
            messages=[{"role": "user", "content": item}]
        )
        for item in items
    ]
    return await asyncio.gather(*tasks)

# Usage
results = await process_batch(input_texts)
```

**Performance:**
- 7x faster than sequential processing
- Processes all items concurrently
- Returns results in input order

### Rate-Limited Batch Processing

For production systems, add rate limiting:

```python
async def rate_limited_batch(
    items: list[str],
    concurrency_limit: int = 10
) -> list[OutputModel]:
    semaphore = asyncio.Semaphore(concurrency_limit)
    
    async def process_with_limit(item: str) -> OutputModel:
        async with semaphore:
            return await client.chat.completions.create(
                response_model=OutputModel,
                messages=[{"role": "user", "content": item}]
            )
    
    tasks = [process_with_limit(item) for item in items]
    return await asyncio.gather(*tasks)
```

**Benefits:**
- Respects API rate limits
- Prevents overwhelming external services
- Configurable concurrency for different providers

### Error Handling in Batches

Handle errors gracefully without failing entire batch:

```python
async def resilient_batch(items: list[str]) -> tuple[list[OutputModel], list[Exception]]:
    results = []
    errors = []
    
    tasks = [
        client.chat.completions.create(
            response_model=OutputModel,
            messages=[{"role": "user", "content": item}]
        )
        for item in items
    ]
    
    for i, task in enumerate(asyncio.as_completed(tasks)):
        try:
            result = await task
            results.append(result)
        except Exception as e:
            errors.append((i, e))
            print(f"Failed to process item {i}: {e}")
    
    return results, errors
```

Sources: [docs/blog/posts/learn-async.md:398-429]()

## Performance Best Practices

### Optimization Strategy Selection

**Decision Matrix:**

| Scenario | Recommended Strategy | Expected Improvement |
|----------|---------------------|---------------------|
| Development/testing with repeated calls | `functools.cache` | 200,000x faster |
| Production with repeated queries | Redis cache | 20-50x faster, persistent |
| Single large dataset | Async gather | 7x faster |
| Streaming results to users | Async as_completed + streaming | 5x faster TTF |
| Rate-limited APIs | Semaphore + exponential backoff | Reliable, 2x faster |
| High failure rate | Tenacity + max_retries | 95%+ success rate |

### Cost Optimization

**Cache Hit Rate Impact:**

| Hit Rate | Cost Reduction | Implementation |
|----------|---------------|----------------|
| 50% | $1,500/month saved | Basic caching |
| 70% | $4,200/month saved | Persistent cache + TTL |
| 80% | $4,800/month saved | Distributed cache + invalidation |

**Token Usage Optimization:**
- Disable Pydantic error URLs with `disable_pydantic_error_url()` to save tokens
- Use shorter field descriptions in schemas
- Cache common queries with high hit rates
- Use streaming for early termination when possible

Sources: [docs/concepts/reask_validation.md:266-304]()

### Latency Optimization

**Layered Optimization Approach:**

1. **Level 1: Caching** (200,000x improvement)
   - Start with `functools.cache` for development
   - Upgrade to Redis for production

2. **Level 2: Streaming** (5x improvement for TTF)
   - Use `create_partial` for progressive display
   - Use `create_iterable` for list processing

3. **Level 3: Async** (7x improvement for throughput)
   - Use `asyncio.gather` for batch operations
   - Use rate limiting for production reliability

4. **Level 4: Provider Selection**
   - Consider provider latency characteristics
   - Use faster models for simple tasks
   - Use prompt caching features (Anthropic, OpenAI)

### Monitoring and Metrics

Track these key metrics for optimization:

**Performance Metrics:**
- Time to first token (TTF)
- Total response time
- Cache hit rate
- Retry rate
- Concurrent request count

**Cost Metrics:**
- API calls per day
- Token usage per request
- Cache storage costs
- Failed request costs

**Reliability Metrics:**
- Success rate after retries
- Validation error rate
- Network error rate
- Rate limit hit rate

Sources: [docs/blog/posts/caching.md:723-780]()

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

