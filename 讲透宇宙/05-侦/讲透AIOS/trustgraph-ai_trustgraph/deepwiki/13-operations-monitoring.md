<!-- source: DeepWiki mcp.deepwiki.com · repo trustgraph-ai/trustgraph · page 13 Operations & Monitoring · fetched 2026-11-16 -->

# Operations & Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tech-specs/logging-strategy.md](docs/tech-specs/logging-strategy.md)
- [requirements.txt](requirements.txt)
- [trustgraph-base/trustgraph/base/logging.py](trustgraph-base/trustgraph/base/logging.py)

</details>



This page outlines operational concerns for TrustGraph deployments, focusing on observability, monitoring, and infrastructure management. TrustGraph is designed for high observability and robustness in asynchronous multi-service pipelines by leveraging centralized metrics collection, structured logging with context propagation, and diagnostic tooling.

---

### System Observability Overview

TrustGraph adopts a push-based observability model where each asynchronous processor emits standardized metrics and logs to central collectors. This model enables tracing system health, message-bus traffic, and audit events across multi-tenant deployments. Authentication and authorization are tightly integrated with audit event pipelines to ensure secure operation and traceability.

#### Component Interaction Diagram

The following diagram illustrates the relation between key operational components and TrustGraph’s core services:

```mermaid
graph TD
    subgraph "External_Access"
        "User" -->|"HTTPS/WWS"| GW["gateway.service.Api"]
        "Admin" -->|"Port 3000"| Grafana["Grafana_Dashboard"]
    end

    subgraph "TrustGraph_Core"
        GW -->|"PubSubBackend"| Bus["Message_Bus"]
        Bus <--> P1["base.flow_processor.FlowProcessor"]
        Bus <--> P2["base.async_processor.AsyncProcessor"]
        
        P1 -.->|"Metrics (Port 8000)"| Prom["Prometheus"]
        P2 -.->|"Metrics (Port 8000)"| Prom
        GW -.->|"Metrics (Port 8000)"| Prom
        
        P1 -.->|"logging.LokiHandler"| Loki["Loki_Log_Aggregator"]
        P2 -.->|"logging.LokiHandler"| Loki
        
        GW -->|"IamRequest"| IAM["iam.service.Processor"]
        GW -->|"AuditEvent"| Audit["AuditPublisher"]
    end

    subgraph "Storage_Monitoring"
        Prom --> Grafana
        Loki --> Grafana
        P1 -->|"State"| DB["Multi-model_Storage"]
        IAM -->|"Storage"| Cassandra["Cassandra_IAM_DB"]
    end
```
Sources: [trustgraph-flow/trustgraph/gateway/service.py:41-71](), [trustgraph-flow/trustgraph/iam/service/service.py:42-168](), [trustgraph-base/trustgraph/base/logging.py:106-160](), [trustgraph-base/trustgraph/base/audit_publisher.py:12-50]()

---

### Monitoring & Observability Overview

TrustGraph services expose Prometheus metrics and integrate with Grafana dashboards for real-time monitoring. Metrics instrumentation is automated via base processor classes (`AsyncProcessor` and `FlowProcessor`) which emit counters, histograms, and custom metrics consistently [trustgraph-base/trustgraph/base/async_processor.py:40-45]().

TrustGraph employs structured logging unified through the `trustgraph.base.logging` module, which configures console output alongside an asynchronous, queue-based Loki logging integration. This approach ensures non-blocking behavior even in high-throughput environments. The logs are enriched with a processor ID context variable, enabling log correlation across asynchronous tasks.

For comprehensive details on metrics collection, dashboard setups, Loki aggregation, and logging strategies, see the child page: [Monitoring & Observability](#13.1).

#### Mapping Code Entities to Monitoring Components

```mermaid
graph LR
    subgraph "Code_Entity_Space"
        IA["iam.service.Processor.iam_request_metric"]
        GA["gateway.auth.IamAuth.authz_decision_metric"]
        LP["base.logging.LokiHandler"]
        AP["base.audit_publisher.AuditPublisher"]
        PID["base.logging._ProcessorIdFilter"]
    end

    subgraph "Operational_Space"
        IA -->|"Counter"| PROM["Prometheus:8000"]
        GA -->|"Counter"| PROM
        LP -->|"Log Stream"| LOKI["Loki:3100"]
        PID -->|"Log Label: processor_id"| LOKI
        AP -->|"Audit Stream"| BUS["Pulsar:audit_events_queue"]
    end

    PROM --- Grafana["Grafana_Dashboard"]
    LOKI --- Grafana
```

This diagram connects key codebase entities to the monitoring infrastructure, revealing how metrics from `iam.service.Processor` and `IamAuth` components feed Prometheus, while the `LokiHandler` streams logs to Loki with enriched labels injected by `_ProcessorIdFilter`. Audit events are published onto Pulsar topics consumed by auditing pipelines.  

Sources: [trustgraph-flow/trustgraph/iam/service/service.py:123-127](), [trustgraph-flow/trustgraph/gateway/auth.py:151-155](), [trustgraph-base/trustgraph/base/logging.py:147-160](), [trustgraph-base/trustgraph/base/audit_publisher.py:42-50](), [trustgraph-base/trustgraph/base/logging.py:41-57]()

---

### Logging Strategy and Configuration

All TrustGraph server-side services use a centralized logging configuration module implemented in `trustgraph.base.logging`. This module standardizes log formatting, supports dynamic log-level control, and enables dual output: console for local visibility and Loki for centralized aggregation.

- **Log Levels:** Configurable via CLI flags (default: INFO), supporting DEBUG, INFO, WARNING, ERROR, and CRITICAL.
- **Processor ID Context:** A context variable stamps each log record with the current processor identifier, facilitating log correlation in asynchronous execution contexts.
- **Loki Integration:** Uses Python’s `QueueHandler` and `QueueListener` to push logs asynchronously to Loki without blocking main flows. Graceful fallback to console-only if Loki is unavailable.

Example service startup snippet:

```python
from trustgraph.base import add_logging_args, setup_logging
import argparse

def main():
    parser = argparse.ArgumentParser()
    add_logging_args(parser)
    # Add service-specific arguments here
    args = vars(parser.parse_args())
    setup_logging(args)
    
    logger = logging.getLogger(__name__)
    logger.info("Service starting...")
```

For complete logging patterns, best practices, and environment variable support, see the detailed logging docs and [Monitoring & Observability](#13.1).

Sources: [trustgraph-base/trustgraph/base/logging.py:59-194](), [docs/tech-specs/logging-strategy.md:1-223]()

---

### Reverse Gateway & Infrastructure Management

TrustGraph supports deployment scenarios where direct inbound connectivity is restricted by network security policies. The `rev-gateway` (reverse gateway) service implements an outbound WebSocket relay that bridges internal services to external clients or other TrustGraph clusters.

This relay mechanism allows operations behind firewalls or NATs without opening inbound ports. It includes a dispatcher architecture for request routing and supports multi-tenant isolation.

Infrastructure management also involves configuration services backed by Cassandra/ScyllaDB, containerized deployments with environment variable configuration, and automated bootstrap procedures for system initialization.

For an in-depth explanation of the reverse gateway service, dispatcher internals, and use cases, see [Reverse Gateway](#13.2).

Sources: [trustgraph-flow/trustgraph/rev_gateway/service.py:28-185](), [trustgraph-flow/trustgraph/iam/service/service.py:42-168]()

---

### Diagnostics and Queue Debugging

TrustGraph's asynchronous messaging and workflows require instrumentation for live operational debugging. The system provides CLI tools and interactive commands to inspect message queues, verify system health, audit active prompt templates, and examine flow state machines.

Key tools include:

- `tg-verify-system-status` — Checks overall system readiness and correctness
- `tg-dump-queues` — Dumps current message queue states for inspection
- `monitor-prompts` — Observes prompt template usage in real-time
- `show-flow-state` — Displays current flow variables and state transitions

These tools empower operators to diagnose bottlenecks, message backlogs, or misconfigurations in a distributed multi-tenant environment.

For detailed usage and command references, see [Diagnostics & Queue Debugging](#13.3).

Sources: [trustgraph-base/trustgraph/base/logging.py:106-184]()

---

### Summary Table: Operational Components

| Component           | Class / Service                     | Purpose                                          | Code Reference                                |
|---------------------|-----------------------------------|-------------------------------------------------|-----------------------------------------------|
| Logging Setup       | `setup_logging`                    | Configure console + Loki logging with context    | [trustgraph-base/trustgraph/base/logging.py:106-184]() |
| IAM Service        | `iam.service.Processor`             | Authorization, metrics, and token management      | [trustgraph-flow/trustgraph/iam/service/service.py:42-168]() |
| Audit Publisher    | `AuditPublisher`                    | Emits audit events to Pulsar for traceability    | [trustgraph-base/trustgraph/base/audit_publisher.py:12-58]() |
| Reverse Gateway    | `ReverseGateway`                    | Outbound WS relay for firewall/proxy scenarios   | [trustgraph-flow/trustgraph/rev_gateway/service.py:28-185]() |
| API Gateway        | `gateway.service.Api`               | Central HTTP/WSS ingress with metrics & audit    | [trustgraph-flow/trustgraph/gateway/service.py:41-172]() |

---

This parent page summarizes key operational aspects and their interrelations. For deep technical details about observability, the reverse gateway, and diagnostics tooling, please navigate to the respective child pages:

- [Monitoring & Observability](#13.1)  
- [Reverse Gateway](#13.2)  
- [Diagnostics & Queue Debugging](#13.3)  

Sources:  
[trustgraph-base/trustgraph/base/logging.py:1-194]()  
[trustgraph-flow/trustgraph/gateway/service.py:41-172]()  
[trustgraph-flow/trustgraph/iam/service/service.py:42-168]()  
[trustgraph-base/trustgraph/base/audit_publisher.py:12-58]()  
[trustgraph-flow/trustgraph/rev_gateway/service.py:28-185]()  
[docs/tech-specs/logging-strategy.md:1-223]()

---

