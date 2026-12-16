<!-- source: DeepWiki mcp.deepwiki.com · repo juspay/hyperswitch · extra page Observability & Monitoring (Grafana/Loki/Tempo/OTEL) · fetched 2026-11-17 -->

# Observability & Monitoring (Grafana/Loki/Tempo/OTEL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/vector.yaml](config/vector.yaml)
- [crates/analytics/docs/README.md](crates/analytics/docs/README.md)
- [crates/analytics/src/opensearch.rs](crates/analytics/src/opensearch.rs)
- [crates/analytics/src/search.rs](crates/analytics/src/search.rs)
- [crates/api_models/src/analytics/search.rs](crates/api_models/src/analytics/search.rs)
- [crates/drainer/src/errors.rs](crates/drainer/src/errors.rs)
- [crates/drainer/src/handler.rs](crates/drainer/src/handler.rs)
- [crates/drainer/src/lib.rs](crates/drainer/src/lib.rs)
- [crates/drainer/src/main.rs](crates/drainer/src/main.rs)
- [crates/drainer/src/metrics.rs](crates/drainer/src/metrics.rs)
- [crates/drainer/src/query.rs](crates/drainer/src/query.rs)
- [crates/drainer/src/services.rs](crates/drainer/src/services.rs)
- [crates/drainer/src/settings.rs](crates/drainer/src/settings.rs)
- [crates/drainer/src/stream.rs](crates/drainer/src/stream.rs)
- [crates/drainer/src/types.rs](crates/drainer/src/types.rs)
- [crates/drainer/src/utils.rs](crates/drainer/src/utils.rs)
- [crates/router/src/bin/router.rs](crates/router/src/bin/router.rs)
- [crates/router/src/bin/scheduler.rs](crates/router/src/bin/scheduler.rs)
- [crates/router/src/consts/opensearch.rs](crates/router/src/consts/opensearch.rs)
- [crates/router/src/env.rs](crates/router/src/env.rs)
- [crates/router/src/middleware.rs](crates/router/src/middleware.rs)
- [crates/router/src/routes/metrics.rs](crates/router/src/routes/metrics.rs)
- [crates/router/src/workflows.rs](crates/router/src/workflows.rs)
- [crates/router_env/README.md](crates/router_env/README.md)
- [crates/router_env/build.rs](crates/router_env/build.rs)
- [crates/router_env/src/cargo_workspace.rs](crates/router_env/src/cargo_workspace.rs)
- [crates/router_env/src/env.rs](crates/router_env/src/env.rs)
- [crates/router_env/src/logger/config.rs](crates/router_env/src/logger/config.rs)
- [crates/router_env/src/logger/formatter.rs](crates/router_env/src/logger/formatter.rs)
- [crates/router_env/src/logger/setup.rs](crates/router_env/src/logger/setup.rs)
- [crates/router_env/src/logger/storage.rs](crates/router_env/src/logger/storage.rs)
- [crates/router_env/src/metrics.rs](crates/router_env/src/metrics.rs)
- [crates/router_env/src/vergen.rs](crates/router_env/src/vergen.rs)
- [crates/router_env/tests/logger.rs](crates/router_env/tests/logger.rs)
- [crates/storage_impl/src/config.rs](crates/storage_impl/src/config.rs)
- [crates/storage_impl/src/database/store.rs](crates/storage_impl/src/database/store.rs)
- [docker/fluentd/conf/fluent.conf](docker/fluentd/conf/fluent.conf)

</details>



Hyperswitch employs a robust observability stack to provide deep visibility into payment flows, system performance, and business metrics. The architecture leverages OpenTelemetry (OTEL) for instrumentation, Grafana for visualization, and specialized data stores like OpenSearch for high-performance analytics.

## System Architecture Overview

The monitoring stack is primarily orchestrated via `docker-compose.yml` using the `monitoring` profile. It consists of data collectors, storage engines, and visualization layers.

### Data Flow Diagram

The following diagram illustrates how telemetry data flows from the `hyperswitch-server` to the final monitoring interfaces.

**Telemetry Data Flow**
```mermaid
graph TD
    subgraph "Application_Space"["Application Space"]
        Router["router.rs (hyperswitch-server)"]
        Scheduler["scheduler.rs (hyperswitch-scheduler)"]
        Drainer["drainer.rs (hyperswitch-drainer)"]
    end

    subgraph "Collection_Layer"["Collection Layer"]
        OTEL["OpenTelemetry Collector"]
        Vector["vector.yaml"]
    end

    subgraph "Storage_Layer"["Storage Layer"]
        Loki[("Grafana Loki")]
        Tempo[("Grafana Tempo")]
        Prometheus[("Prometheus")]
        OpenSearch[("OpenSearch")]
        Kafka[("Kafka Topics")]
    end

    subgraph "Visualization"["Visualization"]
        Grafana["Grafana Dashboards"]
    end

    Router -- "Traces (OTLP)" --> OTEL
    Router -- "Metrics" --> Prometheus
    Router -- "Logs (Docker)" --> Vector
    Router -- "Events (Kafka)" --> Kafka
    Scheduler -- "Logs (Docker)" --> Vector
    Drainer -- "Logs (Docker)" --> Vector
    Kafka -- "Events" --> Vector
    
    Vector -- "Log Events" --> Loki
    Vector -- "Search Data" --> OpenSearch
    
    OTEL -- "Trace Spans" --> Tempo
    
    Loki --> Grafana
    Tempo --> Grafana
    Prometheus --> Grafana
    OpenSearch --> Grafana
```
Sources: [crates/router_env/src/logger/setup.rs:30-38](), [crates/router_env/src/logger/setup.rs:75-117](), [config/vector.yaml:9-283](), [crates/router/src/bin/router.rs:45-56](), [crates/router/src/bin/scheduler.rs:95-105](), [crates/drainer/src/main.rs:38-48]()

## Logging & Tracing Implementation

Hyperswitch uses the `tracing` ecosystem for structured logging and distributed tracing. The `router_env` crate provides the core setup for these subsystems.

### Telemetry Initialization
The `router_env` crate re-exports and initializes the logging, metrics, and tracing pipelines.
- **Traces**: OpenTelemetry integration is provided via `opentelemetry` re-exports. The `setup_tracing_pipeline` function in [crates/router_env/src/logger/setup.rs:31]() conditionally enables tracing based on `config.telemetry.traces_enabled`.
- **Logs**: Structured logging is managed through `tracing` and `tracing_appender`. The `setup` function in [crates/router_env/src/logger/setup.rs:22-124]() configures file and console logging, supporting `Default`, `Json`, and `PrettyJson` formats [crates/router_env/src/logger/config.rs:110-119]().
- **Request ID**: Every request is assigned a unique identifier. The `LogSpanInitializer` middleware [crates/router/src/middleware.rs:30-109]() creates a root span for each request and records fields like `payment_id`, `merchant_id`, and `tenant_id`.

### Request Instrumentation
The system uses a `LogSpanInitializer` middleware to enrich the tracing root span with contextual metadata [crates/router/src/middleware.rs:30-109]().
- **Flow Correlation**: Logs include the `flow` name (e.g., Payments, Refunds) to allow filtering by business operation [crates/router/src/middleware.rs:101]().
- **Performance Tracking**: The `StorageSubscription` layer [crates/router_env/src/logger/storage.rs:104-183]() records the `elapsed_milliseconds` for each span, providing performance metrics.
- **Persistent Keys**: Key fields like `payment_id`, `merchant_id`, `connector_name`, `flow`, `payment_method`, and `status_code` are propagated to parent spans for better correlation [crates/router_env/src/logger/storage.rs:95-102]().

Sources: [crates/router_env/src/logger/setup.rs:22-124](), [crates/router_env/src/logger/config.rs:110-119](), [crates/router/src/middleware.rs:30-109](), [crates/router_env/src/logger/storage.rs:95-183]()

## Analytics & Search Infrastructure

Hyperswitch distinguishes between operational monitoring and business analytics.

### OpenSearch Integration
OpenSearch is used for global search functionality across payment intents, attempts, refunds, disputes, and payouts.
- **`OpenSearchClient`**: Manages the `OpenSearch` transport, credentials, and index names [crates/analytics/src/opensearch.rs:198-202](). It handles authentication via Basic Auth or AWS SigV4 [crates/analytics/src/opensearch.rs:36-39]().
- **Search Logic**: The `msearch_results` function [crates/analytics/src/search.rs:40-196]() constructs complex queries using `OpenSearchQueryBuilder` to filter by fields like `currency`, `status`, `payment_method`, and `customer_email` [crates/analytics/src/search.rs:65-178]().
- **Data Mapping**: The `SearchFilters` struct defines the searchable fields which are then converted into OpenSearch query clauses [crates/api_models/src/analytics/search.rs:14-40]().
- **Search Indexes**: The `get_search_indexes` function [crates/router/src/consts/opensearch.rs:3-15]() defines the various `SearchIndex` types that OpenSearch queries can target, including `PaymentAttempts`, `PaymentIntents`, `Refunds`, `Disputes`, `Payouts`, and their sessionized counterparts.

**Code to System Mapping: Analytics Domains**
```mermaid
classDiagram
    class OpenSearchClient {
        +OpenSearch client
        +OpenSearchIndexes indexes
        +create(conf)
    }
    class SearchFilters {
        +Option~Vec~String~~ payment_method
        +Option~Vec~String~~ status
        +Option~Vec~String~~ customer_id
        +Option~Vec~HashedString~~ customer_email
    }
    class OpenSearchQueryBuilder {
        +new(query, params)
        +add_filter_clause(key, value)
        +set_time_range(range)
    }
    class OpenSearchConfig {
        +String host
        +OpenSearchAuth auth
        +OpenSearchIndexes indexes
    }
    class SearchIndex {
        <<enum>>
        PaymentAttempts
        PaymentIntents
        Refunds
        Disputes
        Payouts
        SessionizerPaymentAttempts
        SessionizerPaymentIntents
        SessionizerRefunds
        SessionizerDisputes
    }

    OpenSearchClient --> OpenSearchQueryBuilder : executes
    SearchFilters --> OpenSearchQueryBuilder : provides filters
    OpenSearchConfig --> OpenSearchClient : configures
    OpenSearchClient --> SearchIndex : targets
```
Sources: [crates/analytics/src/opensearch.rs:198-202](), [crates/api_models/src/analytics/search.rs:14-40](), [crates/analytics/src/search.rs:40-178](), [crates/analytics/src/opensearch.rs:71-78](), [crates/router/src/consts/opensearch.rs:3-15]()

### ClickHouse & Multi-Source Analytics
Hyperswitch supports querying analytics data from both PostgreSQL (via `SqlxClient`) and ClickHouse (via `ClickhouseClient`).
- **`AnalyticsProvider`**: An enum that defines how metrics are fetched. It can be `Sqlx`, `Clickhouse`, or a `Combined` mode for data validation [crates/analytics/src/lib.rs:91-96]().
- **`get_payment_metrics`**: A core method that uses the provider to load metrics from the configured backend [crates/analytics/src/lib.rs:119-127]().
- **Query Building**: The `query.rs` module provides traits like `QueryFilter` and `GroupByClause` to generate SQL compatible with both PostgreSQL and ClickHouse [crates/analytics/src/query.rs:36-50]().
- **Kafka to ClickHouse**: Events from Kafka topics are ingested into ClickHouse. The `crates/analytics/docs/README.md` describes how Kafka topics are consumed by ClickHouse tables, which then feed into materialized views and storage tables.

**Analytics Data Provider Mapping**
```mermaid
graph LR
    subgraph "Analytics_Collections"["AnalyticsCollection Enum"]
        PD["Payment"]
        RD["Refund"]
        DD["Dispute"]
        AD["Authentications"]
    end

    subgraph "Data_Sources"["AnalyticsDataSource Trait"]
        SQLX["SqlxClient (Postgres)"]
        CKH["ClickhouseClient"]
    end

    PD --> SQLX
    PD --> CKH
    RD --> SQLX
    RD --> CKH
    
    SQLX -- "load_results" --> PD
    CKH -- "load_results" --> PD

    subgraph "ClickHouse_Ingestion"
        KafkaTopics[("Kafka Topics")]
        KafkaEngineTable["Kafka Engine Table"]
        MaterializedView["Materialized View (MV)"]
        StorageTable["Storage Table"]
    end

    KafkaTopics --> KafkaEngineTable
    KafkaEngineTable --> MaterializedView
    MaterializedView --> StorageTable
    StorageTable --> CKH
```
Sources: [crates/analytics/docs/README.md:85-90](), [crates/analytics/docs/README.md:20-35](), [crates/analytics/src/lib.rs:91-96](), [crates/analytics/src/lib.rs:119-127](), [crates/analytics/src/query.rs:36-50]()

### Connector Event Logging
The system tracks fine-grained events for connector interactions, including request/response payloads, latency, and status codes.
- **`get_connector_events`**: Retrieves logs from either Hyperswitch direct connectors or Prism (shadow) mode.
- **`AnalyticsCollection`**: Differentiates between `ConnectorEvents` and `ConnectorPayoutEvents` during query construction [crates/analytics/src/clickhouse.rs:154-155]().
- **Metrics**: The `crates/router/src/routes/metrics.rs` file defines various metrics related to connector calls, such as `CONNECTOR_REQUEST_TIME` [crates/router/src/routes/metrics.rs:181]() and `CONNECTOR_CALL_COUNT` [crates/router/src/routes/metrics.rs:184](). It also tracks HTTP status codes from connectors [crates/router/src/routes/metrics.rs:200-202]().

Sources: [crates/router/src/routes/metrics.rs:181](), [crates/router/src/routes/metrics.rs:184](), [crates/router/src/routes/metrics.rs:200-202](), [crates/analytics/src/clickhouse.rs:154-155]()

### Vector Pipeline
The `vector.yaml` file acts as the primary data router for structured events and logs.
- **Sources**: Consumes from Kafka topics (e.g., `hyperswitch-payment-attempt-events` [config/vector.yaml:15-16]()) and Docker logs (`app_logs` [config/vector.yaml:41-44]()).
- **Transforms**: Remaps timestamps using VRL (Vector Remap Language) (e.g., `events_create_ts` [config/vector.yaml:58-63]()) and parses JSON messages from application logs (`parsed_hs_server_logs` [config/vector.yaml:80-83]()).
- **Sinks**: 
    - **OpenSearch**: Events are indexed into indices like `vector-{{ .topic }}` [config/vector.yaml:130-131]() or `logs-{{ .container_name }}` [config/vector.yaml:203-204]().
    - **Loki**: App logs and Kafka events are pushed to Loki for log aggregation (e.g., `log_events` [config/vector.yaml:206-218](), `log_app_loki` [config/vector.yaml:219-231]()).
    - **Prometheus**: Internal and host metrics are exposed via `prometheus_exporter` [config/vector.yaml:233-237]().
    - **AWS S3**: Revenue recovery events are sent to S3 [config/vector.yaml:251-283]().

Sources: [config/vector.yaml:9-283]()

## Summary of Monitoring Components

| Component | Purpose | Code Entity / Implementation |
| :--- | :--- | :--- |
| **Grafana** | Visualization layer | Dashboards for OpenSearch/Loki/Prometheus |
| **Loki** | Log aggregation | `vector.yaml` configuration [config/vector.yaml:206-231]() |
| **Tempo** | Distributed tracing | `router_env` instrumentation [crates/router_env/src/logger/setup.rs:30-32]() |
| **OpenSearch** | Global search engine | `OpenSearchClient` [crates/analytics/src/opensearch.rs:198]() |
| **Vector** | Data router | `vector.yaml` configuration [config/vector.yaml:9-283]() |
| **ClickHouse** | OLAP Analytics | `docker-compose --profile olap up -d` [crates/analytics/docs/README.md:46]() |
| **Prometheus** | Metrics collection | `router_env` metrics pipeline [crates/router_env/src/logger/setup.rs:37](), `crates/router/src/routes/metrics.rs` [crates/router/src/routes/metrics.rs:1-202]() |
| **Analytics API** | Metrics/Filters Access | `crates/analytics/src/search.rs` [crates/analytics/src/search.rs:40-205]() |

Sources: [crates/analytics/src/opensearch.rs:72-78](), [crates/analytics/docs/README.md:46](), [crates/analytics/src/search.rs:40-205](), [crates/router_env/src/logger/setup.rs:30-38](), [config/vector.yaml:9-283](), [crates/router/src/routes/metrics.rs:1-202]()

---

