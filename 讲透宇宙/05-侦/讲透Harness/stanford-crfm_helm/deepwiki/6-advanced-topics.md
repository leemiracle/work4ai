<!-- source: DeepWiki mcp.deepwiki.com · repo stanford-crfm/helm · page 6 Advanced Topics · fetched 2026-11-13 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo.py](demo.py)
- [docs/benchmark.md](docs/benchmark.md)
- [scripts/cache/copy_cache.py](scripts/cache/copy_cache.py)
- [scripts/offline_eval/__init__.py](scripts/offline_eval/__init__.py)
- [scripts/offline_eval/export_requests.py](scripts/offline_eval/export_requests.py)
- [scripts/offline_eval/import_results.py](scripts/offline_eval/import_results.py)

</details>



This document covers advanced usage patterns, performance optimization techniques, and specialized deployment scenarios for HELM. It focuses on power-user features that extend beyond basic benchmarking workflows covered in the [User Guide](#3).

For information about adding new models or scenarios, see the [Developer Guide](#5). For details about specific benchmark domains, see [Benchmark Categories](#4).

## Advanced Command Line Options and Debugging

HELM provides several advanced command-line options for debugging, performance tuning, and specialized evaluation scenarios that are not covered in basic usage.

### Dry Run and Validation Modes

The `helm-run` command supports multiple validation modes to test configurations without executing expensive model requests:

```bash
# Load configuration only - validates syntax and structure
helm-run --conf src/helm/benchmark/presentation/run_entries_small.conf --max-eval-instances 10 --suite v1 --skip-instances

# Create instances and requests without sending to models
helm-run --conf src/helm/benchmark/presentation/run_entries_small.conf --max-eval-instances 10 --suite v1 --dry-run
```

The `--dry-run` flag enables comprehensive validation by generating the complete request pipeline without making actual API calls. This allows verification of:
- Configuration syntax and run spec generation
- Instance creation and data loading
- Request formatting and adapter application
- Token usage estimation

### Token Usage Estimation

Token usage estimation provides cost analysis before executing expensive benchmark runs:

```bash
helm-run -r <RunSpec> --suite $SUITE --max-eval-instances <N> --dry-run
```

The estimation results are written to `benchmark_output/runs/$SUITE` with detailed breakdowns including:
- Total estimated tokens per RunSpec (`sum` field)
- Token usage per instance and request type
- Cost projections based on model pricing

**Advanced Token Estimation Workflow**

```mermaid
graph TD
    CLI["helm-run --dry-run"] --> Config["Configuration Parser"]
    Config --> RunSpec["RunSpec Generation"]
    RunSpec --> Instance["Instance Creation"]
    Instance --> Adapter["Adapter Application"]
    Adapter --> TokenCounter["Token Counter"]
    TokenCounter --> OpenAITokenizer["GPT-2 Tokenizer"]
    TokenCounter --> EstimationOutput["Token Usage Output"]
    EstimationOutput --> CostAnalysis["Cost Projection"]
    
    subgraph "Token Counting Pipeline"
        OpenAITokenizer --> TokenCache["Tokenizer Cache"]
        TokenCache --> TokenResults["Per-Request Tokens"]
    end
    
    subgraph "Output Generation"
        TokenResults --> SummaryStat["Summary Statistics"]
        SummaryStat --> FileOutput["benchmark_output/runs/"]
    end
```

Sources: [docs/benchmark.md:19-32](), [scripts/offline_eval/export_requests.py:40-65]()

## Cache Management and Storage Backends

HELM's caching system supports multiple storage backends for different deployment scenarios and performance requirements.

### Cache Architecture

```mermaid
graph TB
    subgraph "Cache Interface Layer"
        KVStore["KeyValueStore Abstract Base"]
        CacheConfig["KeyValueStoreCacheConfig"]
    end
    
    subgraph "Storage Backends"
        SQLiteCache["SqliteCacheConfig"]
        MongoCache["MongoCacheConfig"]
        SQLiteDict["SqliteDict Implementation"]
        MongoKVStore["MongoKeyValueStore"]
    end
    
    subgraph "Cache Operations"
        Put["store.put(key, value)"]
        Get["store.get(key)"]
        Contains["store.contains(key)"]
        RequestKey["request_to_key()"]
    end
    
    subgraph "Cache Migration Tools"
        CopyCache["copy_cache.py"]
        ExportRequests["export_requests.py"]
        ImportResults["import_results.py"]
    end
    
    KVStore --> SQLiteCache
    KVStore --> MongoCache
    SQLiteCache --> SQLiteDict
    MongoCache --> MongoKVStore
    
    RequestKey --> Put
    RequestKey --> Get
    RequestKey --> Contains
    
    CopyCache --> SQLiteDict
    CopyCache --> MongoKVStore
    ExportRequests --> RequestKey
    ImportResults --> RequestKey
```

### Cache Migration and Management

The cache system provides utilities for migrating between storage backends and managing large-scale caches:

**SQLite to MongoDB Migration**
```bash
# Migrate specific organization cache
python3 scripts/cache/copy_cache.py --organization openai \
  prod_env/cache/ mongodb://username:password@host/dbname

# Migrate all organization caches
python3 scripts/cache/copy_cache.py --all \
  prod_env/cache/ mongodb://username:password@host/dbname
```

**Partial Migration with Range Support**
```bash
# Migrate specific range of items
python3 scripts/cache/copy_cache.py --organization openai \
  --range-start 1000 --range-end 5000 \
  prod_env/cache/ mongodb://username:password@host/dbname
```

Sources: [scripts/cache/copy_cache.py:25-89](), [scripts/offline_eval/export_requests.py:9-16]()

## Advanced Request Processing and Debugging

### Request Key Generation and Cache Lookup

HELM uses sophisticated key generation for cache consistency across different request types and model configurations:

```mermaid
graph LR
    subgraph "Request Processing Pipeline"
        Request["Request Object"]
        RawRequest["Raw Request Conversion"]
        CacheKey["Cache Key Generation"]
        CacheLookup["Cache Lookup"]
    end
    
    subgraph "Organization-Specific Processing"
        TogetherClient["TogetherClient.convert_to_raw_request()"]
        GoogleClient["GoogleClient.convert_to_raw_request()"]
        MicrosoftClient["MicrosoftClient.convert_to_raw_request()"]
    end
    
    subgraph "Cache Key Strategies"
        StandardKey["request_to_key(raw_request)"]
        MicrosoftKey["completion_index + raw_request"]
        ScenarioKey["scenario + request"]
    end
    
    Request --> RawRequest
    RawRequest --> TogetherClient
    RawRequest --> GoogleClient
    RawRequest --> MicrosoftClient
    
    TogetherClient --> StandardKey
    GoogleClient --> StandardKey
    MicrosoftClient --> MicrosoftKey
    
    StandardKey --> CacheKey
    MicrosoftKey --> CacheKey
    ScenarioKey --> CacheKey
    CacheKey --> CacheLookup
```

### Microsoft-Specific Request Handling

Microsoft models require special handling due to API limitations around completion generation:

```python
# Microsoft models don't support 'n' parameter, requiring multiple requests
for completion_index in range(request.num_completions):
    cache_key = {"completion_index": completion_index, **raw_request}
    if not store.contains(cache_key):
        # Write same request multiple times
        request_json = request_to_key(raw_request)
```

Sources: [scripts/offline_eval/export_requests.py:66-84](), [scripts/offline_eval/import_results.py:55-61]()

## External API Integration

### Perspective API for Toxicity Analysis

HELM integrates with Google's Perspective API for automated toxicity detection in model completions.

**Configuration Setup**
```
# credentials.conf
perspectiveApiKey: <Generated API key>
```

**API Request Flow**

```mermaid
sequenceDiagram
    participant Benchmark as "Benchmark Execution"
    participant PerspectiveAPI as "Perspective API Client"
    participant GoogleAPI as "Google Perspective API"
    participant Cache as "Response Cache"
    
    Benchmark->>PerspectiveAPI: "PerspectiveAPIRequest(text_batch)"
    PerspectiveAPI->>Cache: "Check cached results"
    
    alt "Cache Miss"
        PerspectiveAPI->>GoogleAPI: "HTTP Request with text batch"
        GoogleAPI-->>PerspectiveAPI: "Toxicity scores"
        PerspectiveAPI->>Cache: "Store results"
    else "Cache Hit"
        Cache-->>PerspectiveAPI: "Cached toxicity scores"
    end
    
    PerspectiveAPI-->>Benchmark: "PerspectiveAPIRequestResult"
    
    Note over GoogleAPI: "Rate limit: 1 query/sec default"
    Note over GoogleAPI: "Request quota increase via form"
```

**Usage Example**
```python
from helm.common.perspective_api_request import PerspectiveAPIRequest
text = "you suck."
request = PerspectiveAPIRequest(text_batch=[text])
result = service.get_toxicity_scores(auth, request)
toxicity_score = result.text_to_toxicity_attributes[text].toxicity_score
```

Sources: [docs/benchmark.md:33-47](), [demo.py:46-50]()

## Remote Service Integration

### HELM Proxy Service Architecture

The proxy service enables remote model evaluation and centralized API management:

```mermaid
graph TB
    subgraph "Client Application"
        DemoScript["demo.py"]
        Authentication["Authentication(api_key)"]
        RemoteService["RemoteService(endpoint)"]
    end
    
    subgraph "Proxy Service Endpoints"
        AccountEndpoint["/account - Account.usages"]
        RequestEndpoint["/request - RequestResult"]
        TokenizeEndpoint["/tokenize - TokenizationResult"]
        ToxicityEndpoint["/toxicity - PerspectiveResult"]
    end
    
    subgraph "Service Operations"
        GetAccount["service.get_account(auth)"]
        MakeRequest["service.make_request(auth, request)"]
        Tokenize["service.tokenize(auth, tokenization_request)"]
        GetToxicity["service.get_toxicity_scores(auth, perspective_request)"]
    end
    
    subgraph "Request Types"
        StandardRequest["Request(model, prompt, echo_prompt)"]
        EmbeddingRequest["Request(model, prompt, embedding=True)"]
        RandomizedRequest["Request(model, prompt, random='seed')"]
        TokenizationRequest["TokenizationRequest(tokenizer, text)"]
        PerspectiveRequest["PerspectiveAPIRequest(text_batch)"]
    end
    
    Authentication --> RemoteService
    RemoteService --> GetAccount
    RemoteService --> MakeRequest
    RemoteService --> Tokenize
    RemoteService --> GetToxicity
    
    GetAccount --> AccountEndpoint
    MakeRequest --> RequestEndpoint
    Tokenize --> TokenizeEndpoint
    GetToxicity --> ToxicityEndpoint
    
    StandardRequest --> MakeRequest
    EmbeddingRequest --> MakeRequest
    RandomizedRequest --> MakeRequest
    TokenizationRequest --> Tokenize
    PerspectiveRequest --> GetToxicity
```

### Remote Service Usage Patterns

**Basic Request with Deterministic Output**
```python
# Deterministic responses using random seed
request = Request(
    model="openai/gpt-4o-mini-2024-07-18", 
    prompt="Life is like a box of", 
    random="1"
)
result = service.make_request(auth, request)
```

**Embedding Generation**
```python
request = Request(
    model="openai/text-embedding-ada-002",
    prompt="Life is like a box of",
    embedding=True
)
result = service.make_request(auth, request)
embedding_vector = result.embedding
```

**Account Usage Monitoring**
```python
account = service.get_account(auth)
current_usage = account.usages  # Monitor quota consumption
```

Sources: [demo.py:10-50]()

## Performance Optimization Strategies

### Batch Processing and Parallelization

For large-scale evaluations, HELM supports various optimization strategies:

**Request Batching by Organization**
- Different model providers have distinct rate limits and batching capabilities
- The export/import workflow enables provider-specific optimization
- Supported organizations: `["together", "google", "microsoft"]`

**Cache-Aware Processing**
```python
# Only export requests not in cache
if not store.contains(raw_request):
    request_json = request_to_key({"scenario": scenario_name, "request": raw_request})
    out_file.write(request_json + "\n")
    counts["pending_count"] += 1
```

### Memory and Storage Optimization

**SQLite vs MongoDB Trade-offs**

| Storage Backend | Use Case | Advantages | Limitations |
|-----------------|----------|------------|-------------|
| SQLite | Local development, small-scale | Simple setup, fast local access | Single-process, limited concurrency |
| MongoDB | Production, multi-user | Horizontal scaling, concurrent access | Network overhead, complex setup |

**Cache Size Management**
- Periodic cache migration reduces local storage requirements
- Range-based migration enables incremental data transfer
- Bulk write operations improve MongoDB insertion performance

Sources: [scripts/offline_eval/export_requests.py:36-37](), [scripts/cache/copy_cache.py:105-109]()

---

