<!-- source: DeepWiki mcp.deepwiki.com · repo milvus-io/milvus · page 9 Observability and Operations · fetched 2026-11-19 -->

# Observability and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/distributed/proxy/httpserver/handler_v2_admission_test.go](internal/distributed/proxy/httpserver/handler_v2_admission_test.go)
- [internal/http/healthz/healthz_handler.go](internal/http/healthz/healthz_handler.go)
- [internal/http/healthz/livez_handler.go](internal/http/healthz/livez_handler.go)
- [internal/http/router.go](internal/http/router.go)
- [internal/http/server.go](internal/http/server.go)
- [internal/http/server_test.go](internal/http/server_test.go)
- [internal/proxy/management.go](internal/proxy/management.go)
- [internal/proxy/management_test.go](internal/proxy/management_test.go)
- [internal/util/function/embedding/function_executor.go](internal/util/function/embedding/function_executor.go)
- [internal/util/function/minhash_function.go](internal/util/function/minhash_function.go)
- [internal/util/function/minhash_function_test.go](internal/util/function/minhash_function_test.go)
- [internal/util/function/validator/validator.go](internal/util/function/validator/validator.go)
- [internal/util/function/validator/validator_test.go](internal/util/function/validator/validator_test.go)
- [pkg/metrics/datacoord_metrics.go](pkg/metrics/datacoord_metrics.go)
- [pkg/metrics/datanode_metrics.go](pkg/metrics/datanode_metrics.go)
- [pkg/metrics/metrics.go](pkg/metrics/metrics.go)
- [pkg/metrics/metrics_test.go](pkg/metrics/metrics_test.go)
- [pkg/metrics/proxy_metrics.go](pkg/metrics/proxy_metrics.go)
- [pkg/metrics/querynode_metrics.go](pkg/metrics/querynode_metrics.go)
- [pkg/metrics/rootcoord_metrics.go](pkg/metrics/rootcoord_metrics.go)
- [pkg/metrics/streaming_service_metrics.go](pkg/metrics/streaming_service_metrics.go)
- [pkg/util/paramtable/http_param.go](pkg/util/paramtable/http_param.go)
- [pkg/util/paramtable/http_param_test.go](pkg/util/paramtable/http_param_test.go)

</details>



This page provides a high-level overview of the observability and operational frameworks within Milvus. It covers how the system tracks its internal state through metrics, enforces resource boundaries via quota management, and provides visibility into request lifecycles through logging and tracing.

## Metrics and Monitoring

Milvus uses [Prometheus](https://prometheus.io/) for system-wide metrics collection. Each major component (Proxy, RootCoord, DataCoord, QueryNode, DataNode) registers its own set of metrics to track performance, latency, and resource utilization.

### Component Metrics Overview
The metrics are defined using the Prometheus `client_golang` library and are organized by component roles:

| Component | Key Metrics | Code Reference |
|---|---|---|
| **Proxy** | Request NQ, Search/Insert/Delete vector counts, gRPC latency | [pkg/metrics/proxy_metrics.go:28-100]() |
| **RootCoord** | DDL request counts, ID allocation, TSO timestamp lag | [pkg/metrics/rootcoord_metrics.go:31-75]() |
| **QueryNode** | Search/Query latency, segment loading status, TSafe lag | [pkg/metrics/querynode_metrics.go:167-240]() |
| **DataCoord** | Segment counts, binlog sizes, compaction task status | [pkg/metrics/datacoord_metrics.go:37-200]() |
| **DataNode** | Flush throughput, flowgraph counts, save latency | [pkg/metrics/datanode_metrics.go:29-130]() |

### Metrics Registration
The global `Register` function in `pkg/metrics/metrics.go` serves as the entry point for exposing metrics via an HTTP endpoint (usually `/metrics`). It uses `prometheus.ExponentialBuckets` to provide granular latency histograms for technical analysis [pkg/metrics/metrics.go:156-204](). For example, `QueryNodeNumCollections` tracks the number of loaded collections on a QueryNode [pkg/metrics/querynode_metrics.go:29-36](), while `ProxySearchVectors` counts successfully searched vectors on the Proxy [pkg/metrics/proxy_metrics.go:37-43]().

For details, see [Metrics and Monitoring](#9.1).

Sources: [pkg/metrics/querynode_metrics.go:29-36](), [pkg/metrics/proxy_metrics.go:37-43](), [pkg/metrics/metrics.go:156-204]()

---

## Quota and Rate Limiting

Milvus implements a sophisticated quota management system to protect cluster stability and enforce multi-tenancy limits. This is primarily managed by the `QuotaCenter` within the RootCoord.

### QuotaCenter Architecture
The `QuotaCenter` collects metrics from all nodes and calculates real-time rates for DDL, DML, and DQL operations [internal/rootcoord/quota_center.go:120-138]().

#### Natural Language to Code Entity Mapping: Quota Enforcement
The following diagram illustrates how high-level quota concepts map to specific code entities and their interactions.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Rate Limiting Policy"]
        B["Resource Protection"]
        C["Request Interception"]
    end

    subgraph "Code Entity Space"
        A --> D["internalpb.RateType"]
        D --> E["QuotaCenter.rateLimiter"]
        E --> F["ratelimitutil.Limiter"]
        
        B --> G["QuotaCenter.calculateRates()"]
        G --> H["MemoryProtection"]
        G --> I["DiskQuotaProtection"]
        
        C --> J["proxy.RateLimitInterceptor"]
        J --> K["Proxy.limiter.Check()"]
    end

    E -- "Notifies" --> J
    K -- "Validates" --> D
```
*Sources: [internal/rootcoord/quota_center.go:120-170](), [internal/proxy/rate_limit_interceptor.go:40-73]()*

### Protections and Limits
The system supports several automated protection mechanisms:
*   **Memory Protection**: Dynamically reduces DML rates when QueryNode or DataNode memory exceeds high water levels [internal/rootcoord/quota_center.go:130-131]().
*   **TT Protection**: Limits DQL rates if the TimeTick (TT) delay becomes too large [internal/rootcoord/quota_center.go:129-129]().
*   **Disk Quota**: Force-denies writing if the total binlog size exceeds the configured `DiskQuota` [pkg/util/paramtable/quota_param.go:150-155]().

For details, see [Quota and Rate Limiting](#9.2).

Sources: [internal/rootcoord/quota_center.go:129-131](), [pkg/util/paramtable/quota_param.go:150-155]()

---

## Access Logging and Tracing

Visibility into individual requests is provided through the access logging framework and distributed tracing.

*   **Access Logging**: Captured primarily at the Proxy layer via gRPC interceptors. It logs request metadata, including `db_name`, `collection_name`, and the `full_method` being called [internal/proxy/rate_limit_interceptor.go:46-60]().
*   **Distributed Tracing**: Milvus integrates with OpenTelemetry to trace requests across component boundaries, allowing developers to identify bottlenecks in the distributed execution path.

For details, see [Access Logging and Tracing](#9.3).

Sources: [internal/proxy/rate_limit_interceptor.go:46-60]()

---

## Deployment and Operations

Operational tooling supports the lifecycle of a Milvus cluster, from initial deployment to maintenance and migration.

### Operational Tooling
*   **Meta Migration**: Tools to migrate metadata stored in etcd during version upgrades.
*   **CDC (Change Data Capture)**: Mechanisms to capture and stream data changes to external systems.
*   **Configuration Management**: The `paramtable` package provides a centralized, refreshable configuration system for all observability and quota parameters [pkg/util/paramtable/quota_param.go:44-150]().
*   **Internal HTTP Management Server**: Milvus components expose an internal HTTP server for management and debugging purposes. This server, defined in `internal/http/server.go`, handles routes for log level changes, health checks (`/healthz`, `/livez`), event logs, and pprof endpoints [internal/http/server.go:83-101](). It can also register handlers for specific management tasks, such as pausing DataCoord GC or listing QueryNodes [internal/proxy/management.go:42-104](). The server can optionally enable a web UI [internal/http/server.go:103-105]().

#### Natural Language to Code Entity Mapping: Operational Lifecycle
```mermaid
graph LR
    subgraph "Natural Language Space"
        L1["Cluster Configuration"]
        L2["Node Identification"]
        L3["Health Monitoring"]
        L4["Management API"]
    end

    subgraph "Code Entity Space"
        L1 --> C1["paramtable.BaseTable"]
        C1 --> C2["quotaConfig"]
        
        L2 --> N1["paramtable.GetNodeID()"]
        N1 --> N2["metrics.nodeIDLabelName"]
        
        L3 --> H1["internal/http/healthz.Handler()"]
        H1 --> H2["internal/http/server.go::HealthzRouterPath"]
        
        L4 --> M1["internal/http/server.go::Register()"]
        M1 --> M2["internal/proxy/management.go::RegisterMgrRoute()"]
    end
```
*Sources: [pkg/util/paramtable/quota_param.go:44-50](), [internal/rootcoord/quota_center.go:150-155](), [pkg/metrics/metrics.go:96-96](), [internal/http/server.go:83-101](), [internal/proxy/management.go:42-104]()*

For details, see [Deployment and Operations](#9.4).

Sources: [internal/http/server.go:83-101](), [internal/proxy/management.go:42-104]()

---

## CDC and Cluster Replication

Milvus includes a Change Data Capture (CDC) subsystem for managing data replication and consistency across clusters. This involves a replication controller, cluster registry, and mechanisms for handling replicated messages within the Write-Ahead Log (WAL).

For details, see [CDC and Cluster Replication](#9.5).

---

### Sources:
* [internal/rootcoord/quota_center.go:120-184]()
* [pkg/metrics/metrics.go:26-204]()
* [pkg/metrics/proxy_metrics.go:27-160]()
* [pkg/metrics/querynode_metrics.go:28-240]()
* [pkg/metrics/datacoord_metrics.go:35-225]()
* [pkg/metrics/datanode_metrics.go:28-210]()
* [pkg/metrics/rootcoord_metrics.go:9-210]()
* [pkg/util/paramtable/quota_param.go:44-155]()
* [internal/proxy/rate_limit_interceptor.go:39-73]()
* [internal/http/server.go:83-101]()
* [internal/proxy/management.go:42-104]()

---

