<!-- source: DeepWiki mcp.deepwiki.com · repo FlashML-org/FreeToken · page 3 API Server · fetched 2026-11-19 -->

# API Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/freetoken/control_cli.py](python/freetoken/control_cli.py)
- [python/freetoken/message/__init__.py](python/freetoken/message/__init__.py)
- [python/freetoken/message/backend.py](python/freetoken/message/backend.py)
- [python/freetoken/server/api_server.py](python/freetoken/server/api_server.py)
- [python/freetoken/server/control_api.py](python/freetoken/server/control_api.py)
- [python/freetoken/server/request_ring.py](python/freetoken/server/request_ring.py)
- [python/freetoken/server/stats.py](python/freetoken/server/stats.py)
- [tests/server/test_generation_accounting.py](tests/server/test_generation_accounting.py)

</details>



The FreeToken API Server (implemented in `python/freetoken/server/api_server.py`) [python/freetoken/server/api_server.py:1-171]() is a high-performance, multi-process HTTP gateway that provides compatibility with major LLM provider protocols. It acts as the frontend coordinator, translating external HTTP requests into internal ZeroMQ (ZMQ) messages for the inference engine while managing request lifecycle, telemetry, and protocol-specific formatting.

## Architecture and FrontendManager

FreeToken utilizes a decoupled multi-process architecture to ensure that the Python Global Interpreter Lock (GIL) and HTTP overhead do not interfere with high-throughput inference. The system is divided into a Frontend API process and one or more Backend Engine processes. The `FrontendManager` class `[python/freetoken/server/api_server.py:132-171]()` orchestrates this flow using asynchronous ZMQ push/pull queues (`ZmqAsyncPushQueue` `[python/freetoken/server/api_server.py:134]()`, `ZmqAsyncPullQueue` `[python/freetoken/server/api_server.py:135]()`).

The server manages request correlation through internal mapping structures (`ack_map` and `event_map` `[python/freetoken/server/api_server.py:138-139]()`) and transitions through explicit maintenance states (`loading`, `serving`, `rebuilding`, `failed`) tracked by `FrontendManager.maintenance_state` `[python/freetoken/server/api_server.py:149-157]()`.

Title: FrontendManager and ZMQ IPC Architecture
```mermaid
graph TD
    subgraph "python/freetoken/server/api_server.py"
    FM["FrontendManager"]
    PushQ["ZmqAsyncPushQueue[BaseTokenizerMsg]"]
    PullQ["ZmqAsyncPullQueue[BaseFrontendMsg]"]
    AckMap["ack_map: Dict[int, List[UserReply]]"]
    EventMap["event_map: Dict[int, asyncio.Event]"]
    end

    subgraph "Internal Messaging"
    TokenizeMsg["TokenizeMsg / UserMsg"]
    UserReply["UserReply"]
    end

    FM -- "Push Request" --> PushQ
    PushQ -- "ZMQ Socket" --> TokenizeMsg
    UserReply -- "ZMQ Socket" --> PullQ
    PullQ -- "Dispatch" --> AckMap
    PullQ -- "Notify" --> EventMap
```
**Sources:** [python/freetoken/server/api_server.py:132-171](), [python/freetoken/message/__init__.py:1-44]()

## Protocol Adapters and Endpoints

FreeToken supports multiple API protocol standards, registering modular routers during server initialization (`register_openai_routes`, `register_anthropic_routes`, `register_control_routes`, `register_accounting_routes`) `[python/freetoken/server/api_server.py:39-46]()`.

- **OpenAI-Compatible API**: Implements `/v1/chat/completions`, `/v1/models`, and `/v1/responses` endpoints with SSE streaming and tool calling. For details, see [OpenAI-Compatible API](#3.1).
- **Anthropic-Compatible API**: Implements the Anthropic Messages API adapter (`/v1/messages`) with block management and XML tool parsing. For details, see [Anthropic-Compatible API](#3.2).
- **Control API**: Provides read-only control-plane and maintenance endpoints such as `/health`, `/v1/requests`, and `/v1/stats` (`python/freetoken/server/control_api.py`) `[python/freetoken/server/control_api.py:52-80]()`.

**Sources:** [python/freetoken/server/api_server.py:38-46](), [python/freetoken/server/control_api.py:52-80]()

## Generation Core and Tool-Call Parsing

The protocol-neutral generation layer coordinates event streams (`generate_events`, `generate_full`, `GenSpec`, `GenEvent`) `[tests/server/test_generation_accounting.py:22-27]()`, parsing tool calls and reasoning segments from raw token outputs.

- For details on generation loops, `FunctionCallParser`, `ReasoningParser`, and model-specific parsing, see [Generation Core and Tool-Call Parsing](#3.3).

**Sources:** [tests/server/test_generation_accounting.py:20-27]()

## Telemetry, Stats, and Request Accounting

Runtime metrics and request auditing are managed via the `StatsTracker` class (`python/freetoken/server/stats.py`) `[python/freetoken/server/stats.py:13-102]()` and the `RequestRing` buffer (`python/freetoken/server/request_ring.py`) `[python/freetoken/server/request_ring.py:29-71]()`. Every `UserReply` observed by `FrontendManager` updates sliding-window throughput, token counters, and VRAM utilization metrics.

Title: StatsTracker and RequestRing Telemetry Architecture
```mermaid
graph TD
    subgraph "python/freetoken/server/stats.py"
    ST["StatsTracker"]
    ObserveMethod["observe(reply, now)"]
    DecodeRate["decode_tps()"]
    PrefillRate["prefill_tps()"]
    end

    subgraph "python/freetoken/server/request_ring.py"
    Ring["RequestRing"]
    RecordAdd["add(rec: RequestRecord)"]
    P95["p95_ms()"]
    end

    subgraph "Endpoints"
    StatsRoute["/v1/stats"]
    ReqRoute["/v1/requests"]
    end

    ObserveMethod --> ST
    ST --> DecodeRate
    ST --> PrefillRate
    RecordAdd --> Ring
    Ring --> P95
    DecodeRate --> StatsRoute
    P95 --> StatsRoute
    Ring --> ReqRoute
```
**Sources:** [python/freetoken/server/stats.py:13-102](), [python/freetoken/server/request_ring.py:29-71](), [python/freetoken/server/control_api.py:52-80]()

- For details on request accounting middleware and sliding-window metrics, see [Telemetry, Stats, and Request Accounting](#3.4).

---

