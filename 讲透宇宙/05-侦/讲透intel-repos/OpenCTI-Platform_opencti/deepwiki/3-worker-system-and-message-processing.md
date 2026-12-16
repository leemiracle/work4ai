<!-- source: DeepWiki mcp.deepwiki.com · repo OpenCTI-Platform/opencti · page 3 Worker System and Message Processing · fetched 2026-11-19 -->

# Worker System and Message Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opencti-platform/opencti-graphql/src/database/rabbitmq.js](opencti-platform/opencti-graphql/src/database/rabbitmq.js)
- [opencti-platform/opencti-graphql/tests/01-unit/database/rabbitmq-test.ts](opencti-platform/opencti-graphql/tests/01-unit/database/rabbitmq-test.ts)
- [opencti-worker/src/listen_handler.py](opencti-worker/src/listen_handler.py)
- [opencti-worker/src/message_queue_consumer.py](opencti-worker/src/message_queue_consumer.py)
- [opencti-worker/src/push_handler.py](opencti-worker/src/push_handler.py)
- [opencti-worker/src/thread_pool_selector.py](opencti-worker/src/thread_pool_selector.py)
- [opencti-worker/src/worker.py](opencti-worker/src/worker.py)
- [opencti-worker/tests/test_message_queue_consumer_resilience.py](opencti-worker/tests/test_message_queue_consumer_resilience.py)
- [opencti-worker/tests/test_push_handler_resilience.py](opencti-worker/tests/test_push_handler_resilience.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the Python worker system in OpenCTI, which handles asynchronous processing of messages received from RabbitMQ queues. It covers the worker architecture including thread pool management, message consumption patterns, STIX bundle processing, webhook forwarding, and telemetry instrumentation.

We also overview how the worker interacts with RabbitMQ queues configured by the backend and integrates with external connectors. For more detailed coverage, this page links down to child pages on worker implementation, RabbitMQ queue management, and connector integration.

---

## Worker Architecture Overview

The worker is a standalone Python service that manages multiple message consumers for connector queues dynamically discovered through the OpenCTI API. It supports separate thread pools for standard and realtime jobs, and differentiated handling for push (ingestion) and listen (webhook) messages.

### Key Components and Relationships

| Component               | Code Entity and Location                                | Responsibility                                     |
|------------------------|---------------------------------------------------------|--------------------------------------------------|
| `Worker`               | `opencti-worker/src/worker.py:52-192`                   | Orchestrates consumers, config, thread pools     |
| `MessageQueueConsumer` | `opencti-worker/src/message_queue_consumer.py:10-105`   | Consumes messages from RabbitMQ queues            |
| `PushHandler`          | `opencti-worker/src/push_handler.py:14-165`             | Processes STIX bundle ingestion messages          |
| `ListenHandler`        | `opencti-worker/src/listen_handler.py:18-87`             | Forwards messages to external connector webhooks |

Title: Worker Architecture Component Mapping
```mermaid
graph TB
    subgraph Worker_Process ["Worker Process (worker.py)"]
        WORKER["Worker<br/>class"]
        EXIT_EVENT["threading.Event (exit_event)"]
        API_CLIENT["OpenCTIApiClient (self.api)"]
    end

    subgraph Thread_Pools
        DEFAULT_POOL["ThreadPoolExecutor<br/>default_execution_pool"]
        REALTIME_POOL["ThreadPoolExecutor<br/>realtime_execution_pool"]
        LISTEN_POOL["ThreadPoolExecutor<br/>listen_execution_pool"]
    end

    subgraph Consumers ["Consumers (Dict[str, MessageQueueConsumer])"]
        MQC_PUSH["MessageQueueConsumer (push queue)"]
        MQC_LISTEN["MessageQueueConsumer (listen queue)"]
        MQC_OTHERS["..."]
    end

    subgraph Handlers
        PUSH_HANDLER["PushHandler (handle_message)"]
        LISTEN_HANDLER["ListenHandler (handle_message)"]
    end

    WORKER --> EXIT_EVENT
    WORKER --> API_CLIENT
    WORKER --> DEFAULT_POOL
    WORKER --> REALTIME_POOL
    WORKER --> LISTEN_POOL

    WORKER --> MQC_PUSH
    WORKER --> MQC_LISTEN
    WORKER --> MQC_OTHERS

    MQC_PUSH --> PUSH_HANDLER
    MQC_PUSH --> DEFAULT_POOL
    MQC_PUSH --> REALTIME_POOL

    MQC_LISTEN --> LISTEN_HANDLER
    MQC_LISTEN --> LISTEN_POOL

    PUSH_HANDLER --> API_CLIENT
```

Sources: [opencti-worker/src/worker.py:52-190](), [opencti-worker/src/message_queue_consumer.py:10-105](), [opencti-worker/src/push_handler.py:14-165](), [opencti-worker/src/listen_handler.py:18-87]()

---

## Worker Initialization and Configuration

The `Worker` class loads its configuration from environment variables and optionally a YAML file `config.yml`. The `get_config_variable` function manages variable precedence.

### Important Configuration Parameters

| Parameter                        | Env Variable / YAML Key                 | Default | Description                                           |
|---------------------------------|---------------------------------------|---------|-------------------------------------------------------|
| `opencti_url`                   | `OPENCTI_URL` / `opencti.url`         | None    | URL of the OpenCTI API                                |
| `opencti_token`                 | `OPENCTI_TOKEN` / `opencti.token`     | None    | Authentication token for the API                      |
| `opencti_pool_size`             | `OPENCTI_EXECUTION_POOL_SIZE`          | 2       | Number of threads in the default push thread pool    |
| `opencti_realtime_pool_size`    | `OPENCTI_REALTIME_EXECUTION_POOL_SIZE`| 3       | Number of threads for realtime priority tasks        |
| `listen_pool_size`              | `WORKER_LISTEN_POOL_SIZE`               | 5       | Thread pool size for listen (webhook) queue consumers|
| `objects_max_refs`              | `WORKER_OBJECTS_MAX_REFS`               | 0       | Threshold of max refs on objects before bundle splitting |
| `telemetry_enabled`             | `WORKER_TELEMETRY_ENABLED`              | False   | Enable Prometheus telemetry                            |
| `telemetry_prometheus_port`    | `WORKER_PROMETHEUS_TELEMETRY_PORT`     | 14270   | Port exposing Prometheus metrics                       |

The worker creates `OpenCTIApiClient` for backend API access and sets up telemetry if enabled [opencti-worker/src/worker.py:57-190]().

Sources: [opencti-worker/src/worker.py:52-190]()

---

## Telemetry and Metrics

OpenTelemetry metrics instruments the worker for Prometheus scraping. Provided metrics include:

| Metric Name                   | Type      | Description                             |
|-------------------------------|-----------|-------------------------------------|
| `opencti_bundles_global_counter` | Counter   | Total number of bundles processed    |
| `opencti_bundles_processing_time_gauge` | Histogram | Processing time distribution of bundles |
| `opencti_max_ingestion_units`  | Gauge     | Configured maximum ingestion unit count |
| `opencti_running_ingestion_units` | Gauge     | Current running ingestion units     |

When telemetry is enabled, a Prometheus server is started on the configured port [opencti-worker/src/worker.py:28-44,169-178]().

Sources: [opencti-worker/src/worker.py:28-44,169-178]()

---

## Message Consumer Lifecycle and Thread Pools

The worker manages dynamic consumers for RabbitMQ queues identified per connector. The main `consumers` dictionary maps queue names to `MessageQueueConsumer` instances.

Each consumer consumes messages on its thread, handing off message processing to thread pools:

- **Default push pool:** For regular push message processing.
- **Realtime push pool:** For priority realtime connectors to ensure timely processing.
- **Listen pool:** For listen queue messages forwarded to external connectors.

A specialized `ThreadPoolSelector` class manages submission of tasks, balancing load between default and realtime pools, ensuring the realtime pool's capacity is respected but allowing spillover to the default pool if full [opencti-worker/src/thread_pool_selector.py:7-57]().

### Consumer Management Flow

Title: Consumer Lifecycle State Machine
```mermaid
stateDiagram-v2
    [*] --> FetchConnectors: Periodic fetch (every 60s)
    FetchConnectors --> CheckConsumers: For each connector queue
    CheckConsumers --> CreateConsumer: If consumer missing
    CheckConsumers --> VerifyAlive: If consumer present
    VerifyAlive --> RecreateConsumer: If consumer thread not alive
    VerifyAlive --> KeepConsumer: If consumer alive
    CreateConsumer --> RegisterConsumer: Instantiate `MessageQueueConsumer`
    RecreateConsumer --> RegisterConsumer
```

Consumers use `pika` `BlockingConnection` consuming messages with prefetch count 1 [opencti-worker/src/message_queue_consumer.py:20-105]().

Sources: [opencti-worker/src/message_queue_consumer.py:20-105](), [opencti-worker/src/thread_pool_selector.py:7-57]()

---

## Message Processing Handlers

### PushHandler: STIX Bundle Ingestion

The `PushHandler` handles messages delivered to push queues, representing STIX bundles sent from connectors.

Steps:

1. Deserialize JSON message, decode base64-encoded STIX bundle [opencti-worker/src/push_handler.py:87-117]().
2. Set API headers for tracking (`applicant_id`, `playbook_id`, `event_id`, `draft_id`, `work_id`) [opencti-worker/src/push_handler.py:101-108]().
3. If bundle contains one STIX object or is marked `no_split`, directly import the bundle via `OpenCTIApiClient.stix2.import_bundle_from_json()` [opencti-worker/src/push_handler.py:122-130]().
4. If the bundle has multiple objects and not marked to skip splitting, split the bundle into sub-bundles via `OpenCTIStix2Splitter` and requeue each sub-bundle onto the push queue for efficient processing [opencti-worker/src/push_handler.py:124,162-165]().
5. Log and send too-large bundles to a dead-letter queue [opencti-worker/src/push_handler.py:131-160]().

Title: Push Bundle Processing Flow
```mermaid
graph TB
    Start["PushHandler.handle_message(body)"]
    Parse["Parse JSON"]
    SetHeaders["Set API Headers"]
    Decode["Decode base64 content"]
    CheckSplit{"Bundle Single Object or no_split?"}
    DirectImport["import_bundle_from_json()"]
    SplitBundle["Split bundle via OpenCTIStix2Splitter"]
    RequeueSubBundles["Send sub-bundles to push queue"]
    DeadLetter["Send too large bundles to dead letter queue"]
    Ack["Return 'ack'"]

    Start --> Parse --> SetHeaders --> Decode --> CheckSplit
    CheckSplit -- Yes --> DirectImport --> DeadLetter --> Ack
    CheckSplit -- No --> SplitBundle --> RequeueSubBundles --> Ack
```

This architecture prevents memory exhaustion when processing large bundles and enables parallel processing of smaller bundles [opencti-worker/src/push_handler.py:76-165]().

Sources: [opencti-worker/src/push_handler.py:76-165]()

### ListenHandler: External Connector Webhook Forwarding

The `ListenHandler` forwards listen queue messages to external connector webhooks via HTTP POST [opencti-worker/src/listen_handler.py:46-64]().

Key features:

- Uses an internal cached JWT token for authentication, refreshed every 30 minutes [opencti-worker/src/listen_handler.py:15,33-44]().
- Handles network errors or timeouts by re-queuing the message [opencti-worker/src/listen_handler.py:69-77]().
- Nacks unrecoverable errors without requeue [opencti-worker/src/listen_handler.py:78-87]().

This handler ensures external connectors receive relevant events asynchronously and reliably [opencti-worker/src/listen_handler.py:18-87]().

Sources: [opencti-worker/src/listen_handler.py:18-87]()

---

## RabbitMQ Queue Management Overview

RabbitMQ infrastructure is managed primarily by the backend GraphQL server to enforce queue consistency and routing [opencti-platform/opencti-graphql/src/database/rabbitmq.js:18-161]().

### Naming Conventions and Exchanges

Queues follow a naming and routing pattern:

| Naming Prefix         | Purpose                      | Exchange                        |
|----------------------|------------------------------|--------------------------------|
| `push_`              | Queues for STIX ingestion     | `WORKER_EXCHANGE` (`${RABBIT_QUEUE_PREFIX}amqp.worker.exchange`) [opencti-platform/opencti-graphql/src/database/rabbitmq.js:18-19]() |
| `listen_`            | Queues for connector webhook  | `CONNECTOR_EXCHANGE` (`${RABBIT_QUEUE_PREFIX}amqp.connector.exchange`) [opencti-platform/opencti-graphql/src/database/rabbitmq.js:18-19]() |

Exchange and queue lifecycle, including creation and binding, is ensured by backend initialization and connection code [opencti-platform/opencti-graphql/src/database/rabbitmq.js:65-161]().

Sources: [opencti-platform/opencti-graphql/src/database/rabbitmq.js:18-161]()

---

## Connector Integration and Work Tracking

Connectors are external processes that communicate bidirectionally with OpenCTI using queues:

- **Push queues:** Connectors push STIX data for ingestion.
- **Listen queues:** Workers push updates and notifications for connectors to consume via webhooks.

The python `pycti` client SDK includes the `OpenCTIConnectorHelper` to assist connector development (more in [Connector Integration](#3.3)).

To track progress, OpenCTI uses a `Work` API:

| Operation         | Description                                  | Code Reference                           |
|-------------------|----------------------------------------------|-----------------------------------------|
| `initiate_work`   | Create new work tracking entry               | `client-python/pycti/api/opencti_api_work.py:46-71` |
| `add_expectations`| Increment expected objects count             | `client-python/pycti/api/opencti_api_work.py:115-151` |
| `to_processed`    | Mark work unit processed                      | `client-python/pycti/api/opencti_api_work.py:182-205` |

These functions enable coordinating asynchronous ingestion workflows and reporting accurate progress and error states.

Sources: [opencti-platform/opencti-graphql/src/database/rabbitmq.js:18-161]()

---

## Summary and Further Reading

The OpenCTI worker system is a resilient, multithreaded Python service that efficiently processes asynchronous ingestion and webhook notification messages from RabbitMQ. It integrates tightly with the platform API, uses thread pools to prioritize realtime work, splits large STIX bundles for scalable ingestion, and exposes operational telemetry.

For extensive technical details, consult the linked child pages:

- [Worker Architecture](#3.1) — Detailed worker.py internals, thread pool behavior, consumers, bundle splitting, and telemetry
- [RabbitMQ Queue Management](#3.2) — Queue naming, exchange routing, queue lifecycle, and backend queue consistency
- [Connector Integration](#3.3) — External connector system, pycti helpers, webhook callbacks, lifecycle, and ingestion catalog

Sources:  
- [opencti-worker/src/worker.py:1-190]()  
- [opencti-worker/src/message_queue_consumer.py:1-105]()  
- [opencti-worker/src/push_handler.py:1-165]()  
- [opencti-worker/src/listen_handler.py:1-87]()  
- [opencti-worker/src/thread_pool_selector.py:1-57]()  
- [opencti-platform/opencti-graphql/src/database/rabbitmq.js:1-161]()

---

