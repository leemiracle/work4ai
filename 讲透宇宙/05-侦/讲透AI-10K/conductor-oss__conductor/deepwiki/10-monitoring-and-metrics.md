<!-- source: DeepWiki mcp.deepwiki.com · repo conductor-oss/conductor · page 10 Monitoring and Metrics · fetched 2026-11-19 -->

# Monitoring and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [core/src/main/java/com/netflix/conductor/metrics/MetricsCollector.java](core/src/main/java/com/netflix/conductor/metrics/MetricsCollector.java)
- [core/src/main/java/com/netflix/conductor/metrics/Monitors.java](core/src/main/java/com/netflix/conductor/metrics/Monitors.java)
- [core/src/test/java/com/netflix/conductor/metrics/MetricsCollectorTest.java](core/src/test/java/com/netflix/conductor/metrics/MetricsCollectorTest.java)
- [core/src/test/java/com/netflix/conductor/metrics/MonitorsTest.java](core/src/test/java/com/netflix/conductor/metrics/MonitorsTest.java)
- [docker/README.md](docker/README.md)
- [docker/docker-compose.yaml](docker/docker-compose.yaml)
- [docker/server/Dockerfile](docker/server/Dockerfile)
- [docker/server/bin/startup.sh](docker/server/bin/startup.sh)
- [docker/server/config/config-mysql.properties](docker/server/config/config-mysql.properties)
- [docker/server/config/config-postgres.properties](docker/server/config/config-postgres.properties)
- [docker/server/config/config-redis.properties](docker/server/config/config-redis.properties)
- [docker/server/config/config.properties](docker/server/config/config.properties)
- [docker/ui/Dockerfile](docker/ui/Dockerfile)
- [docker/ui/README.md](docker/ui/README.md)
- [redis-configuration/build.gradle](redis-configuration/build.gradle)
- [scheduler/core/build.gradle](scheduler/core/build.gradle)
- [server/src/main/java/com/netflix/conductor/Conductor.java](server/src/main/java/com/netflix/conductor/Conductor.java)
- [task-status-listener/src/main/java/com/netflix/conductor/contribs/listener/StatusNotifierNotificationProperties.java](task-status-listener/src/main/java/com/netflix/conductor/contribs/listener/StatusNotifierNotificationProperties.java)
- [task-status-listener/src/main/java/com/netflix/conductor/contribs/listener/TaskStatusPublisher.java](task-status-listener/src/main/java/com/netflix/conductor/contribs/listener/TaskStatusPublisher.java)
- [task-status-listener/src/test/java/com/netflix/conductor/contribs/listener/TaskStatusPublisherTest.java](task-status-listener/src/test/java/com/netflix/conductor/contribs/listener/TaskStatusPublisherTest.java)
- [workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/statuschange/StatusChangePublisher.java](workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/statuschange/StatusChangePublisher.java)
- [workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/statuschange/StatusChangePublisherConfiguration.java](workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/statuschange/StatusChangePublisherConfiguration.java)
- [workflow-event-listener/src/test/java/com/netflix/conductor/contribs/listener/statuschange/StatusChangePublisherTest.java](workflow-event-listener/src/test/java/com/netflix/conductor/contribs/listener/statuschange/StatusChangePublisherTest.java)

</details>



## Introduction

Conductor provides comprehensive monitoring and metrics capabilities to track the health, performance, and operational characteristics of workflows and tasks. The metrics system is built on **Micrometer**, a vendor-neutral application metrics facade that supports integration with multiple monitoring systems including Prometheus, Datadog, CloudWatch, and others.

The metrics cover workflow execution, task processing, queue operations, and system health. All metrics are collected through the `Monitors` class, which provides a static API to record operational data throughout the engine [core/src/main/java/com/netflix/conductor/metrics/Monitors.java:42-190]().

Sources: [core/src/main/java/com/netflix/conductor/metrics/Monitors.java:13-42](), [core/src/main/java/com/netflix/conductor/metrics/MetricsCollector.java:1-30]()

## Metrics Architecture

### Overview

Conductor's metrics architecture uses Micrometer's `CompositeMeterRegistry` pattern. This allows metrics to be published to multiple monitoring backends simultaneously. The `MetricsCollector` class initializes this composite registry and registers all configured exporters [core/src/main/java/com/netflix/conductor/metrics/Monitors.java:45-51]().

**Metrics Architecture Diagram**

```mermaid
graph TB
    subgraph ServiceLayer["Service Layer"]
        WE["WorkflowExecutor"]
        ES["ExecutionService"]
        DS["DeciderService"]
        SCP["StatusChangePublisher"]
    end
    
    subgraph MetricsFacade["Metrics Facade"]
        MON["Monitors.java<br/>Static API"]
    end
    
    subgraph MicrometerCore["Micrometer Core"]
        MC["MetricsCollector.java<br/>@Component"]
        CMR["CompositeMeterRegistry<br/>registry"]
        SMR["SimpleMeterRegistry<br/>(Internal Cache)"]
    end
    
    subgraph Exporters["Exporters - Conditional @Bean"]
        PROM["PrometheusMeterRegistry"]
        DD["DatadogMeterRegistry"]
        CW["CloudWatchMeterRegistry"]
        LOG["LoggingMeterRegistry"]
    end
    
    WE --> MON
    ES --> MON
    DS --> MON
    SCP --> MON
    
    MON --> CMR
    MC --> CMR
    CMR --> SMR
    
    CMR --> PROM
    CMR --> DD
    CMR --> CW
    CMR --> LOG
```

Sources: [core/src/main/java/com/netflix/conductor/metrics/Monitors.java:45-64](), [core/src/main/java/com/netflix/conductor/metrics/MetricsCollector.java:23-45]()

### Core Components

**Monitors Class**
The `Monitors` class is the primary entry point for instrumentation. It maintains cached instances of counters, timers, gauges, and distribution summaries in concurrent maps to ensure high-performance recording [core/src/main/java/com/netflix/conductor/metrics/Monitors.java:67-73]().

**MetricsCollector**
The `MetricsCollector` is a Spring-managed component that wires the `MeterRegistry` beans into the static `Monitors` registry [core/src/main/java/com/netflix/conductor/metrics/MetricsCollector.java:32-45](). It ensures that even if external registries (like Prometheus) are not yet ready, metrics are not dropped by utilizing an internal `SimpleMeterRegistry` [core/src/main/java/com/netflix/conductor/metrics/Monitors.java:47-51]().

**Metric Entity Association**

```mermaid
classDiagram
    class Monitors {
        +getCounter(name, tags)$ Counter
        +getTimer(name, tags)$ Timer
        +getGauge(name, tags)$ AtomicDouble
        +recordQueueWaitTime(taskType, time)$
        +recordTaskExecutionTime(taskType, time, status)$
        +recordWorkflowCompletion(name, time, status)$
        +recordWebhookPublishSuccess(type, name, status)$
    }
    
    class MetricsCollector {
        -CompositeMeterRegistry compositeRegistry
        +MetricsCollector(List~MeterRegistry~ registries)
    }

    class StatusChangePublisher {
        -BlockingQueue~WorkflowModel~ blockingQueue
        +onWorkflowCompleted(workflow)
    }

    Monitors <.. StatusChangePublisher : calls recordWebhookPublishSuccess
    MetricsCollector --> Monitors : addMeterRegistry()
```

Sources: [core/src/main/java/com/netflix/conductor/metrics/Monitors.java:76-185](), [workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/statuschange/StatusChangePublisher.java:77-80]()

## Key Metric Types

Conductor tracks several categories of metrics to provide visibility into the orchestration engine.

### Workflow Execution Metrics
Recorded during the lifecycle of a workflow execution.

| Metric Name | Type | Description | Tags |
|:---|:---|:---|:---|
| `workflow_completion` | Timer | Time taken for a workflow to complete | `workflowName`, `status`, `version` |
| `workflow_failure` | Counter | Number of failed workflows | `workflowName`, `status`, `version` |
| `workflow_start_error` | Counter | Errors during workflow initiation | `workflowName`, `errorType` |

Sources: [core/src/main/java/com/netflix/conductor/metrics/Monitors.java:188-190]()

### Task and Worker Metrics
Critical for understanding worker performance and queue health.

| Metric Name | Type | Description | Tags |
|:---|:---|:---|:---|
| `task_queue_wait` | Timer | Time a task spends in the queue before being polled | `taskType` |
| `task_execution` | Timer | Time taken by a worker to execute the task | `taskType`, `status` |
| `task_poll` | Counter | Rate of task polling by workers | `taskType`, `domain` |
| `task_poll_error` | Counter | Errors during task polling | `taskType` |

Sources: [core/src/main/java/com/netflix/conductor/metrics/Monitors.java:180-185]()

### Webhook and Listener Metrics
Tracks the health of status change notifications and external listeners.

| Metric Name | Type | Description | Tags |
|:---|:---|:---|:---|
| `webhook_publish_success` | Counter | Successful status notifications sent | `type`, `name`, `status` |
| `webhook_publish_failure` | Counter | Failed status notifications | `type`, `name`, `error` |
| `webhook_queue_depth` | Gauge | Number of notifications pending in the internal buffer | `type` |

Sources: [workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/statuschange/StatusChangePublisher.java:77-99](), [core/src/main/java/com/netflix/conductor/metrics/Monitors.java:190-210]()

## Configuration and Exporters

### Prometheus Integration
Prometheus is commonly used with Conductor. It is enabled via Spring Boot properties and exposed through the `/actuator/prometheus` endpoint.

```properties
# Example configuration for Prometheus
conductor.metrics-prometheus.enabled=true
management.endpoints.web.exposure.include=prometheus
```
Sources: [docker/server/config/config-mysql.properties:25-26]()

### Persistence Specific Metrics
Different persistence backends may contribute specific metrics. For example, Redis-based deployments track connection pool health and command latency through Micrometer's standard instrumentation.

| Backend | Implementation Detail |
|:---|:---|
| **Redis** | Uses `micrometer-core` for tracking Jedis/Lettuce connection pools [redis-configuration/build.gradle:9-10]() |
| **SQL** | Standard Spring Boot DataSource metrics for connection counts and query times |

### Configuration via Environment
Configuration can be passed through a properties file specified by `CONDUCTOR_CONFIG_FILE` [server/src/main/java/com/netflix/conductor/Conductor.java:109-115]().

```bash
# Starting Conductor with a specific config file containing metrics settings
java -DCONDUCTOR_CONFIG_FILE=/app/config/config-mysql.properties -jar conductor-server.jar
```
Sources: [docker/server/bin/startup.sh:33](), [server/src/main/java/com/netflix/conductor/Conductor.java:109-126]()

## Operational Monitoring Best Practices

1. **Queue Depth**: Monitor `task_queue_depth` (exposed via `Monitors.recordQueueDepth`) to identify bottlenecks where workers are not keeping up with the task generation rate.
2. **Error Rates**: Alert on `workflow_server_error` which tracks internal exceptions within the Conductor server, tagged by class and method name [core/src/main/java/com/netflix/conductor/metrics/Monitors.java:172-175]().
3. **Webhook Latency**: If using `StatusChangePublisher`, monitor the `webhook_queue_depth` gauge. A rising value indicates that the external notification endpoint is slow or unreachable [workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/statuschange/StatusChangePublisher.java:38-41]().

Sources: [core/src/main/java/com/netflix/conductor/metrics/Monitors.java:172-175](), [workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/statuschange/StatusChangePublisher.java:117-120]()

---

