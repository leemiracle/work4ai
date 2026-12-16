<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/mlc-llm · page 8 Benchmarking System · fetched 2026-11-18 -->

# Benchmarking System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pylintrc](.pylintrc)
- [python/mlc_llm/bench/__init__.py](python/mlc_llm/bench/__init__.py)
- [python/mlc_llm/bench/__main__.py](python/mlc_llm/bench/__main__.py)
- [python/mlc_llm/bench/api_endpoint.py](python/mlc_llm/bench/api_endpoint.py)
- [python/mlc_llm/bench/dataset.py](python/mlc_llm/bench/dataset.py)
- [python/mlc_llm/bench/request_processor.py](python/mlc_llm/bench/request_processor.py)
- [python/mlc_llm/bench/request_record.py](python/mlc_llm/bench/request_record.py)
- [python/mlc_llm/cli/lib_delivery.py](python/mlc_llm/cli/lib_delivery.py)
- [python/mlc_llm/serve/entrypoints/debug_entrypoints.py](python/mlc_llm/serve/entrypoints/debug_entrypoints.py)
- [python/mlc_llm/support/logging.py](python/mlc_llm/support/logging.py)

</details>



This page documents the `mlc_llm.bench` module, which provides a comprehensive framework for benchmarking LLM serving performance. The system supports multiple dataset types, execution modes, API backends, and generates detailed performance metrics.

For information on serving deployment, see page 7. For engine configuration, see page 6.

## Overview

The `mlc_llm.bench` module is a modular benchmarking framework that measures LLM serving performance. It provides:

**Dataset Support**:
- `ShareGPTDataset`: Real conversation data from ShareGPT [python/mlc_llm/bench/dataset.py:46-168]()
- `LoogleDataset`: Long-context QA tasks with common prefix sharing [python/mlc_llm/bench/dataset.py:170-261]()
- `LLMPerfDataset`: Synthetic workload generation [python/mlc_llm/bench/dataset.py:264-343]()
- `ReActDataset`: Multi-turn agent interaction traces [python/mlc_llm/bench/dataset.py:407-587]()
- `WildChatDataset`: Real-world chat conversations [python/mlc_llm/bench/dataset.py:590-708]()
- `AzureLLMInferenceDataset`: Production trace replay with timestamps [python/mlc_llm/bench/dataset.py:711-786]()
- `JSONModeEvalDataset`: Structured output validation [python/mlc_llm/bench/dataset.py:345-404]()

**Execution Modes**:
- Fixed concurrent requests (`FixedConcurrentRequestExecutor`) [python/mlc_llm/bench/request_processor.py:372-481]()
- Fixed request rate (`FixTimestampExecutor` with Poisson arrival) [python/mlc_llm/bench/request_processor.py:484-600]()
- Dataset replay (`FixTimestampExecutor` with original timestamps) [python/mlc_llm/bench/request_processor.py:484-600]()

**Backend Support**:
- OpenAI-compatible APIs: `/v1/chat/completions` and `/v1/completions` [python/mlc_llm/bench/api_endpoint.py:36-248]()
- TensorRT-LLM: `/v2/models/ensemble/generate_stream` [python/mlc_llm/bench/api_endpoint.py:251-431]()
- Compatible with MLC, vLLM, SGLang servers [python/mlc_llm/bench/api_endpoint.py:438-464]()

**Metrics**:
- TTFT (Time To First Token): Prefill latency [python/mlc_llm/bench/request_record.py:27-43]()
- TPOT (Time Per Output Token): Decode latency per token [python/mlc_llm/bench/request_record.py:27-43]()
- ITL (Inter-Token Latency): Average latency per token [python/mlc_llm/bench/request_record.py:27-43]()
- Throughput: Requests/sec, tokens/sec [python/mlc_llm/bench/request_record.py:88-99]()
- Latency distributions: P25, P50, P75, P90, P95, P99 [python/mlc_llm/bench/request_record.py:148-158]()

The benchmark can launch an MLC server automatically via `PopenServer` or connect to an existing endpoint [python/mlc_llm/bench/__main__.py:76-85]().

Sources: [python/mlc_llm/bench/__main__.py:1-32](), [python/mlc_llm/bench/dataset.py:1-20](), [python/mlc_llm/bench/api_endpoint.py:438-464]()

## Benchmarking Architecture

### System Components

```mermaid
graph TB
    subgraph "Entry Point"
        Main["__main__.py<br/>main()"]
        Args["ArgumentParser<br/>CLI Arguments"]
    end
    
    subgraph "Dataset Layer"
        DatasetFactory["create_dataset()"]
        ShareGPT["ShareGPTDataset"]
        Loogle["LoogleDataset"]
        LLMPerf["LLMPerfDataset"]
        ReAct["ReActDataset"]
        WildChat["WildChatDataset"]
        Azure["AzureLLMInferenceDataset"]
        JSONMode["JSONModeEvalDataset"]
    end
    
    subgraph "Request Processing Pipeline"
        Pipeline["RequestProcessor<br/>Base Class"]
        SampleReq["SampleRequests"]
        AttachTS["AttachRequestRateTimestamp"]
        AttachModel["AttachModelName"]
        AttachStream["AttachStreamFlag"]
        AttachSampling["AttachSamplingOptions"]
        WarmupRun["WarmupAndRun"]
    end
    
    subgraph "Execution Layer"
        Executor["Executor<br/>Base Class"]
        FixedConcurrent["FixedConcurrentRequestExecutor"]
        FixedTimestamp["FixTimestampExecutor"]
    end
    
    subgraph "API Backend Layer"
        APIFactory["create_api_endpoint()"]
        OpenAIChat["OpenAIChatEndPoint"]
        OpenAI["OpenAIEndPoint"]
        TensorRT["TensorRTLLMEndPoint"]
    end
    
    subgraph "Metrics & Analysis"
        RequestRecord["RequestRecord<br/>Metrics"]
        MetricAnalyzer["MetricAnalyzer"]
        Reporter["generate_metrics_summary()<br/>pretty_print_report()"]
    end
    
    subgraph "Optional MLC Server"
        PopenServer["mlc_llm.serve.PopenServer"]
    end
    
    Main --> Args
    Main --> DatasetFactory
    Main --> APIFactory
    Main --> PopenServer
    
    DatasetFactory --> ShareGPT
    DatasetFactory --> Loogle
    DatasetFactory --> LLMPerf
    DatasetFactory --> ReAct
    DatasetFactory --> WildChat
    DatasetFactory --> Azure
    DatasetFactory --> JSONMode
    
    ShareGPT --> SampleReq
    
    SampleReq --> AttachModel
    AttachModel --> AttachTS
    AttachTS --> AttachStream
    AttachStream --> AttachSampling
    AttachSampling --> WarmupRun
    WarmupRun --> FixedConcurrent
    WarmupRun --> FixedTimestamp
    
    FixedConcurrent --> OpenAIChat
    FixedConcurrent --> OpenAI
    FixedTimestamp --> OpenAIChat
    
    OpenAIChat --> RequestRecord
    OpenAI --> RequestRecord
    TensorRT --> RequestRecord
    
    RequestRecord --> MetricAnalyzer
    MetricAnalyzer --> Reporter
```

**Key Components**:
- `main()`: Orchestrates benchmark execution, launches optional server, coordinates dataset and pipeline creation [python/mlc_llm/bench/__main__.py:129-176]().
- `Dataset` classes: Generate `RequestRecord` objects with input/output specifications [python/mlc_llm/bench/dataset.py:22-43]().
- `RequestProcessor` pipeline: Transform requests through modular processors (sampling, timestamp attachment, warmup) [python/mlc_llm/bench/request_processor.py:30-38]().
- `Executor` implementations: Execute requests with different concurrency patterns [python/mlc_llm/bench/request_processor.py:372-600]().
- `APIEndPoint` backends: Send requests to serving endpoints and collect metrics [python/mlc_llm/bench/api_endpoint.py:18-33]().

Sources: [python/mlc_llm/bench/__main__.py:88-176](), [python/mlc_llm/bench/dataset.py:22-43](), [python/mlc_llm/bench/request_processor.py:30-38](), [python/mlc_llm/bench/api_endpoint.py:18-33]()

### Request Processing Flow

```mermaid
graph LR
    subgraph "Input Generation"
        Dataset["Dataset.generate_request_records()"]
        RawRecords["List[RequestRecord]<br/>chat_cmpl, metrics"]
    end
    
    subgraph "Pipeline Processing"
        Sample["SampleRequests<br/>(num_requests)"]
        Attach1["AttachModelName"]
        Attach2["AttachRequestRateTimestamp"]
        Attach3["AttachStreamFlag"]
        Attach4["AttachSamplingOptions<br/>(temperature, top_p)"]
        Attach5["AttachExecutionFeature"]
        Warmup["WarmupAndRun"]
    end
    
    subgraph "Execution"
        Executor["FixedConcurrentRequestExecutor<br/>or FixTimestampExecutor"]
        APICall["APIEndPoint.__call__()"]
        Metrics["Collect Metrics<br/>(TTFT, latency)"]
    end
    
    subgraph "Analysis"
        Analyze["MetricAnalyzer<br/>(tokenize outputs)"]
        Summary["generate_metrics_summary()"]
        Report["pretty_print_report()"]
    end
    
    Dataset --> RawRecords
    RawRecords --> Sample
    Sample --> Attach1
    Attach1 --> Attach2
    Attach2 --> Attach3
    Attach3 --> Attach4
    Attach4 --> Attach5
    Attach5 --> Warmup
    Warmup --> Executor
    Executor --> APICall
    APICall --> Metrics
    Metrics --> Analyze
    Analyze --> Summary
    Summary --> Report
```

**Processing Stages**:
1. **Dataset Generation**: Creates requests with input/output length specifications [python/mlc_llm/bench/dataset.py:35-43]().
2. **Request Sampling**: Selects `num_requests` from dataset, assigns `request_id` [python/mlc_llm/bench/request_processor.py:51-121]().
3. **Attribute Attachment**: Adds model name, timestamps, sampling parameters, execution features [python/mlc_llm/bench/request_processor.py:124-211]().
4. **Warmup**: Runs warmup requests to stabilize server state [python/mlc_llm/bench/request_processor.py:256-338]().
5. **Execution**: Sends requests via executors with concurrency control [python/mlc_llm/bench/request_processor.py:372-600]().
6. **Metrics Analysis**: Tokenizes outputs, computes derived metrics (TPOT, ITL) [python/mlc_llm/bench/request_processor.py:214-253]().
7. **Report Generation**: Aggregates statistics and prints results [python/mlc_llm/bench/request_record.py:67-113]().

Sources: [python/mlc_llm/bench/__main__.py:88-116](), [python/mlc_llm/bench/request_processor.py:603-692]()

## Dataset Support

The benchmarking system supports multiple dataset types, each with specific characteristics:

| Dataset Class | Purpose | Timestamp Support | Fake Warmup Required | Key Features |
|--------------|---------|-------------------|---------------------|--------------|
| `ShareGPTDataset` | Real conversation data | No | No | Filters by conversation length, supports chat templates [python/mlc_llm/bench/dataset.py:46-168]() |
| `LoogleDataset` | Long-context QA | No | Yes | Common prefix sharing, grouped requests [python/mlc_llm/bench/dataset.py:170-261]() |
| `LLMPerfDataset` | Synthetic workload | No | No | Configurable input/output lengths with std dev [python/mlc_llm/bench/dataset.py:264-343]() |
| `ReActDataset` | Multi-turn agent traces | No | Yes | Grouped sequential requests with shared context [python/mlc_llm/bench/dataset.py:407-587]() |
| `WildChatDataset` | Real chat conversations | No | No | Similar to ShareGPT, different source [python/mlc_llm/bench/dataset.py:590-708]() |
| `AzureLLMInferenceDataset` | Production trace replay | Yes | No | Contains actual timestamps for replay [python/mlc_llm/bench/dataset.py:711-786]() |
| `JSONModeEvalDataset` | Structured output | No | No | JSON schema validation [python/mlc_llm/bench/dataset.py:345-404]() |

Sources: [python/mlc_llm/bench/dataset.py:22-43](), [python/mlc_llm/bench/dataset.py:46-108](), [python/mlc_llm/bench/dataset.py:170-209](), [python/mlc_llm/bench/dataset.py:264-343](), [python/mlc_llm/bench/dataset.py:407-587](), [python/mlc_llm/bench/dataset.py:590-708](), [python/mlc_llm/bench/dataset.py:711-786](), [python/mlc_llm/bench/dataset.py:345-404]()

### Dataset Implementation

```mermaid
graph TB
    subgraph "Dataset Base Class"
        Base["Dataset<br/>truncate_length=100000"]
        GenRecords["generate_request_records()<br/>→ List[RequestRecord]"]
        Flags["require_fake_warmup: bool<br/>timestamp_available: bool"]
    end
    
    subgraph "ShareGPT Dataset"
        SGPTInit["__init__(dataset_path, tokenizer,<br/>apply_chat_template)"]
        SGPTTokenize["Tokenize prompts & completions<br/>Filter by length"]
        SGPTGen["Generate RequestRecord<br/>with random input/output len"]
    end
    
    subgraph "LoogleDataset"
        LoogleInit["__init__(tokenizer, testset_name)"]
        LooglePrompt["task2prompt mapping<br/>(shortdep_qa, longdep_qa, etc)"]
        LoogleGroup["GroupedRequestRecord<br/>for shared prefix"]
    end
    
    subgraph "AzureLLMInference"
        AzureInit["__init__(dataset_path, tokenizer)"]
        AzureCSV["Load from CSV<br/>(TIMESTAMP, ContextTokens, GeneratedTokens)"]
        AzureReplay["Assign timestamps<br/>from dataset"]
    end
    
    Base --> GenRecords
    Base --> Flags
    
    SGPTInit --> SGPTTokenize
    SGPTTokenize --> SGPTGen
    SGPTGen --> GenRecords
    
    LoogleInit --> LooglePrompt
    LooglePrompt --> LoogleGroup
    LoogleGroup --> GenRecords
    
    AzureInit --> AzureCSV
    AzureCSV --> AzureReplay
    AzureReplay --> GenRecords
```

**Key Methods**:
- `generate_request_records(input_len, output_len, input_len_std, output_len_std)`: Generates list of `RequestRecord` objects [python/mlc_llm/bench/dataset.py:35-43]().
- For datasets with `timestamp_available=True`, timestamps are preserved for replay [python/mlc_llm/bench/dataset.py:33]().
- For datasets with `require_fake_warmup=True`, warmup uses synthetic requests to avoid prefix cache pollution [python/mlc_llm/bench/dataset.py:29]().

Sources: [python/mlc_llm/bench/dataset.py:22-43](), [python/mlc_llm/bench/dataset.py:46-167](), [python/mlc_llm/bench/dataset.py:170-261](), [python/mlc_llm/bench/dataset.py:711-786]()

## Request Processors and Executors

### Request Processor Pipeline

The `RequestProcessor` base class enables modular request transformation:

```mermaid
graph TB
    subgraph "Transformation Processors"
        Sample["SampleRequests<br/>Select num_requests<br/>Assign request_id"]
        Model["AttachModelName<br/>Set model field"]
        Rate["AttachRequestRateTimestamp<br/>Exponential inter-arrival"]
        Stream["AttachStreamFlag<br/>Enable/disable streaming"]
        Sampling["AttachSamplingOptions<br/>temperature, top_p, ignore_eos"]
        Feature["AttachExecutionFeature<br/>exec_feature metadata"]
        Scale["ScaleTimestamp<br/>Multiply by scale factor"]
    end
    
    subgraph "Orchestration Processors"
        Seq["SequentialProcessor<br/>Chain multiple processors"]
        Warmup["WarmupAndRun<br/>Warmup + Benchmark"]
    end
    
    subgraph "Analysis Processors"
        Analyze["MetricAnalyzer<br/>Tokenize outputs<br/>Compute TPOT, ITL"]
    end
    
    Seq --> Sample
    Seq --> Model
    Seq --> Rate
    Seq --> Stream
    Seq --> Sampling
    Seq --> Feature
    Seq --> Scale
    Seq --> Warmup
    Warmup --> Analyze
```

**Processor Types**:
- **Transformation**: Modify request attributes (model name, timestamps, sampling params) [python/mlc_llm/bench/request_processor.py:124-211]().
- **Orchestration**: Coordinate multiple processors (`SequentialProcessor`, `WarmupAndRun`) [python/mlc_llm/bench/request_processor.py:256-369]().
- **Analysis**: Post-process results to compute derived metrics [python/mlc_llm/bench/request_processor.py:214-253]().

Sources: [python/mlc_llm/bench/request_processor.py:30-253](), [python/mlc_llm/bench/request_processor.py:341-353]()

### Executor Implementations

```mermaid
graph TB
    subgraph "FixedConcurrentRequestExecutor"
        FCInit["__init__(num_concurrent_requests,<br/>multi_round)"]
        FCPartition["Partition requests<br/>across num_processes"]
        FCTask["For each process:<br/>asyncio tasks with<br/>num_concurrent_requests limit"]
        FCRound["Multi-round mode:<br/>Maintain chat_history"]
    end
    
    subgraph "FixTimestampExecutor"
        FTInit["__init__(max_schedule_gap)"]
        FTSort["Sort requests by timestamp"]
        FTPartition["Partition across processes"]
        FTSchedule["loop.call_at(launch_time)<br/>Schedule each request"]
        FTWait["Sleep until all launched"]
    end
    
    subgraph "Process Pool"
        Pool["ProcessPoolExecutor<br/>max_workers=num_processes"]
        Task1["Process 1:<br/>AsyncMLCEngine calls"]
        Task2["Process 2:<br/>AsyncMLCEngine calls"]
        TaskN["Process N:<br/>AsyncMLCEngine calls"]
    end
    
    FCInit --> FCPartition
    FCPartition --> Pool
    Pool --> FCTask
    FCTask --> FCRound
    
    FTInit --> FTSort
    FTSort --> FTPartition
    FTPartition --> Pool
    Pool --> FTSchedule
    FTSchedule --> FTWait
    
    Pool --> Task1
    Pool --> Task2
    Pool --> TaskN
```

**FixedConcurrentRequestExecutor** [python/mlc_llm/bench/request_processor.py:372-481]():
- Maintains constant number of concurrent requests.
- When a request completes, immediately starts next request [python/mlc_llm/bench/request_processor.py:468-471]().
- Supports `multi_round` mode to simulate conversation with history [python/mlc_llm/bench/request_processor.py:374]().
- Auto-calculates `num_processes` based on concurrency (max 32 requests per process) [python/mlc_llm/bench/request_processor.py:382-385]().

**FixTimestampExecutor** [python/mlc_llm/bench/request_processor.py:484-600]():
- Sends requests according to specified timestamps [python/mlc_llm/bench/request_processor.py:575-580]().
- Uses `asyncio.loop.call_at()` for precise scheduling [python/mlc_llm/bench/request_processor.py:579]().
- Accounts for `max_schedule_gap` tolerance in scheduling [python/mlc_llm/bench/request_processor.py:487]().
- Supports request rate (exponential inter-arrival) and dataset replay modes [python/mlc_llm/bench/request_processor.py:136-148]().

Sources: [python/mlc_llm/bench/request_processor.py:372-600]()

## API Endpoints

The `APIEndPoint` abstraction supports multiple serving backends:

```mermaid
graph TB
    subgraph "APIEndPoint Base"
        Base["APIEndPoint<br/>async context manager"]
        Call["__call__(request: RequestRecord)<br/>→ RequestRecord with metrics"]
    end
    
    subgraph "OpenAIChatEndPoint"
        OCInit["POST /v1/chat/completions"]
        OCStream["Stream: parse SSE chunks<br/>Extract delta content"]
        OCMetrics["time_to_first_token_s<br/>end_to_end_latency_s"]
        OCServer["Optional server_metrics<br/>from stream_options"]
    end
    
    subgraph "OpenAIEndPoint"
        OInit["POST /v1/completions"]
        OStream["Stream: parse SSE chunks<br/>Extract text field"]
        ONoChat["Single message only<br/>No conversation support"]
    end
    
    subgraph "TensorRTLLMEndPoint"
        TRTInit["POST /v2/models/ensemble/<br/>generate_stream"]
        TRTPayload["accumulate_tokens: True<br/>min_length for ignore_eos"]
        TRTStream["Parse streaming JSON<br/>text_output field"]
    end
    
    Base --> Call
    Call --> OCInit
    Call --> OInit
    Call --> TRTInit
    
    OCInit --> OCStream
    OCStream --> OCMetrics
    OCMetrics --> OCServer
    
    OInit --> OStream
    OStream --> ONoChat
    
    TRTInit --> TRTPayload
    TRTPayload --> TRTStream
```

**Common Metrics Collected**:
- `start_time`, `finish_time`: Monotonic timestamps [python/mlc_llm/bench/api_endpoint.py:86-148]().
- `time_to_first_token_s`: Time until first content chunk [python/mlc_llm/bench/api_endpoint.py:106-107]().
- `end_to_end_latency_s`: Total request duration [python/mlc_llm/bench/api_endpoint.py:155]().
- `first_chunk_output_str`: First chunk for verification [python/mlc_llm/bench/api_endpoint.py:108]().
- `output_str`: Complete generated text [python/mlc_llm/bench/api_endpoint.py:126]().

**Server Metrics** (OpenAIChatEndPoint only, requires `include_server_metrics=True`):
- `prefill_tokens`, `prefill_tokens_per_s` [python/mlc_llm/bench/api_endpoint.py:114-117]().
- `inter_token_latency_s`, `decode_tokens_per_s` [python/mlc_llm/bench/api_endpoint.py:118-119]().
- Included in response `usage.extra` field [python/mlc_llm/bench/api_endpoint.py:109]().

Sources: [python/mlc_llm/bench/api_endpoint.py:18-431](), [python/mlc_llm/bench/api_endpoint.py:438-460]()

## Metrics Collection and Analysis

### Metrics Data Model

```mermaid
graph TB
    subgraph "RequestRecord"
        RR["RequestRecord<br/>Pydantic Model"]
        RRFields["request_id: Optional[int]<br/>chat_cmpl: ChatCompletionRequest<br/>output_str: Optional[str]<br/>first_chunk_output_str: str<br/>timestamp: Optional[float]<br/>metrics: Optional[Metrics]<br/>error_msg: Optional[str]"]
    end
    
    subgraph "Metrics"
        M["Metrics<br/>Pydantic Model"]
        MFields["success: bool<br/>start_time: float<br/>finish_time: float<br/>end_to_end_latency_s: float<br/>input_tokens: Optional[int]<br/>output_tokens: Optional[int]<br/>inter_token_latency_s: Optional[float]<br/>time_per_output_token_s: Optional[float]<br/>time_to_first_token_s: Optional[float]<br/>server_metrics: Optional[ServerMetrics]<br/>exec_feature: Optional[Dict]"]
    end
    
    subgraph "ServerMetrics"
        SM["ServerMetrics<br/>Pydantic Model"]
        SMFields["input_tokens: int<br/>prefill_tokens: int<br/>output_tokens: int<br/>end_to_end_latency_s: float<br/>prefill_tokens_per_s: float<br/>inter_token_latency_s: float<br/>time_per_output_token_s: float<br/>time_to_first_token_s: Optional[float]"]
    end
    
    RR --> RRFields
    RR --> M
    M --> MFields
    M --> SM
    SM --> SMFields
```

Sources: [python/mlc_llm/bench/request_record.py:14-54]()

### Metrics Computation

The `MetricAnalyzer` processor computes derived metrics after request completion:

```mermaid
graph LR
    subgraph "Input"
        Raw["RequestRecord<br/>with raw metrics"]
        RawFields["output_str<br/>first_chunk_output_str<br/>input_tokens<br/>time_to_first_token_s<br/>end_to_end_latency_s"]
    end
    
    subgraph "MetricAnalyzer"
        Tokenize["Tokenize output_str<br/>→ output_tokens"]
        TokenizeFirst["Tokenize first_chunk<br/>→ first_chunk_tokens"]
        Verify["Verify output_tokens ><br/>first_chunk_tokens"]
        ComputeTPOT["time_per_output_token_s =<br/>(E2E - TTFT) /<br/>(output - first_chunk)"]
        ComputeITL["inter_token_latency_s =<br/>E2E / output_tokens"]
    end
    
    subgraph "Output"
        Updated["Updated RequestRecord<br/>with computed metrics"]
        UpdatedFields["output_tokens<br/>inter_token_latency_s<br/>time_per_output_token_s"]
    end
    
    Raw --> RawFields
    RawFields --> Tokenize
    Tokenize --> TokenizeFirst
    TokenizeFirst --> Verify
    Verify --> ComputeTPOT
    Verify --> ComputeITL
    ComputeTPOT --> Updated
    ComputeITL --> Updated
    Updated --> UpdatedFields
```

**Key Metrics**:
- **TTFT (Time To First Token)**: `time_to_first_token_s` - latency until first token appears [python/mlc_llm/bench/request_record.py:39]().
- **TPOT (Time Per Output Token)**: `(end_to_end_latency_s - time_to_first_token_s) / (output_tokens - first_chunk_tokens)` - average decode time per token [python/mlc_llm/bench/request_processor.py:243-247]().
- **ITL (Inter-Token Latency)**: `end_to_end_latency_s / output_tokens` - average time per token including prefill [python/mlc_llm/bench/request_processor.py:249-250]().

Sources: [python/mlc_llm/bench/request_processor.py:214-252]()

### Report Generation

The `generate_metrics_summary()` function aggregates metrics across all requests [python/mlc_llm/bench/request_record.py:67-113]():

**Aggregated Statistics**:
- **Throughput**: `request_throughput`, `input_token_throughput`, `output_token_throughput` (per GPU) [python/mlc_llm/bench/request_record.py:90-99]().
- **Distributions**: P25, P50, P75, P90, P95, P99 percentiles for all latency metrics [python/mlc_llm/bench/request_record.py:151]().
- **Basic Stats**: Mean, min, max, stddev for each metric [python/mlc_llm/bench/request_record.py:154-157]().
- **Counts**: `num_total_requests`, `num_completed_requests`, `duration` [python/mlc_llm/bench/request_record.py:87-89]().

Sources: [python/mlc_llm/bench/request_record.py:67-113](), [python/mlc_llm/bench/request_record.py:169-272]()

## Performance Optimization Tools

### Debug Endpoints

The MLC server exposes debug endpoints for performance analysis [python/mlc_llm/serve/entrypoints/debug_entrypoints.py:1-133]():

```mermaid
graph TB
    subgraph "Debug Endpoints"
        DumpTrace["POST /debug/dump_event_trace<br/>→ Chrome Trace JSON"]
        CUDAStart["POST /debug/cuda_profiler_start<br/>Enable CUDA profiler"]
        CUDAStop["POST /debug/cuda_profiler_stop<br/>Disable CUDA profiler"]
        EngineMetrics["POST /debug/dump_engine_metrics<br/>→ Engine statistics"]
        ResetEngine["POST /debug/reset_engine<br/>Clear state & metrics"]
    end
    
    subgraph "Server Context"
        Context["ServerContext.current()"]
        GetEngine["get_engine(model)<br/>→ AsyncMLCEngine"]
    end
    
    subgraph "Engine Operations"
        TraceRecorder["state.trace_recorder<br/>dump_json()"]
        CUDAFunc["_debug_call_func_on_all_worker(<br/>'mlc.debug_cuda_profiler_start')"]
        Metrics["await engine.metrics()<br/>→ Dict[str, Any]"]
        Reset["engine.reset()"]
    end
    
    DumpTrace --> Context
    CUDAStart --> Context
    CUDAStop --> Context
    EngineMetrics --> Context
    ResetEngine --> Context
    
    Context --> GetEngine
    
    GetEngine --> TraceRecorder
    GetEngine --> CUDAFunc
    GetEngine --> Metrics
    GetEngine --> Reset
```

**Endpoint Usage**:

1. **Event Trace** [python/mlc_llm/serve/entrypoints/debug_entrypoints.py:16-54](): Returns recorded events in Chrome Trace Event Format.
2. **CUDA Profiling** [python/mlc_llm/serve/entrypoints/debug_entrypoints.py:60-83](): Starts/stops process-wise CUDA profiling via `mlc.debug_cuda_profiler_start/stop`.
3. **Engine Metrics** [python/mlc_llm/serve/entrypoints/debug_entrypoints.py:86-106](): Dumps current engine internal metrics.
4. **Engine Reset** [python/mlc_llm/serve/entrypoints/debug_entrypoints.py:109-132](): Resets engine state and clears metrics.

Sources: [python/mlc_llm/serve/entrypoints/debug_entrypoints.py:1-131]()

### CUDA Profiling Integration

The `WarmupAndRun` processor supports CUDA profiling via server debug endpoints [python/mlc_llm/bench/request_processor.py:311-320]():

```python
# In WarmupAndRun.__call__()
if self.cuda_profile_url is not None:
    # Start CUDA profiling before benchmark
    cuda_profiler_start_url = self.cuda_profile_url + "/debug/cuda_profiler_start"
    requests.post(cuda_profiler_start_url, timeout=60)

# Run benchmark
updated_request_records = self.pipeline(benchmark_requests)

if self.cuda_profile_url is not None:
    # Stop CUDA profiling after benchmark
    cuda_profiler_stop_url = self.cuda_profile_url + "/debug/cuda_profiler_stop"
    requests.post(cuda_profiler_stop_url, timeout=60)
```

Sources: [python/mlc_llm/bench/request_processor.py:311-320](), [python/mlc_llm/bench/__main__.py:375-380]()

### Warmup Strategy

The `WarmupAndRun` processor implements warmup with batch size variation [python/mlc_llm/bench/request_processor.py:324-338]():

- **First request**: 128 tokens to warm up large batches.
- **Subsequent requests**: Incrementing output length to warm up different batch sizes.
- **Fake Warmup**: For datasets with common prefix sharing (Loogle, ReAct), generates synthetic warmup requests to avoid prefix cache pollution [python/mlc_llm/bench/request_processor.py:272-289]().

Sources: [python/mlc_llm/bench/request_processor.py:324-338](), [python/mlc_llm/bench/request_processor.py:272-289]()

## Output Format

### CSV Report

The benchmark outputs a CSV file with flattened metrics via `convert_reports_to_df` [python/mlc_llm/bench/request_record.py:161-174]().

| Column | Description |
|--------|-------------|
| `exec_feature` | JSON string with execution parameters [python/mlc_llm/bench/request_record.py:108]() |
| `num_gpus` | Number of GPUs used [python/mlc_llm/bench/request_record.py:86]() |
| `duration` | Total benchmark duration (seconds) [python/mlc_llm/bench/request_record.py:87]() |
| `request_throughput` | Requests per second [python/mlc_llm/bench/request_record.py:90]() |
| `input_token_throughput` | Input tokens per second [python/mlc_llm/bench/request_record.py:96]() |
| `output_token_throughput` | Output tokens per second [python/mlc_llm/bench/request_record.py:98]() |
| `time_to_first_token_s.mean` | Mean TTFT [python/mlc_llm/bench/request_record.py:154]() |
| `time_to_first_token_s.quantiles.p50` | Median TTFT [python/mlc_llm/bench/request_record.py:151]() |

Sources: [python/mlc_llm/bench/request_record.py:153-166](), [python/mlc_llm/bench/__main__.py:159-162]()

### Debug Dump

The `--debug-dump` flag writes detailed `RequestRecord` objects to JSON for debugging [python/mlc_llm/bench/__main__.py:163-169]().

Sources: [python/mlc_llm/bench/__main__.py:163-169]()

---

