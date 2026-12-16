<!-- source: DeepWiki mcp.deepwiki.com · repo apache/flink · page 9 Metrics and Monitoring · fetched 2026-11-19 -->

# Metrics and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content.zh/docs/concepts/flink-architecture.md](docs/content.zh/docs/concepts/flink-architecture.md)
- [docs/content.zh/docs/concepts/glossary.md](docs/content.zh/docs/concepts/glossary.md)
- [docs/content.zh/docs/deployment/advanced/historyserver.md](docs/content.zh/docs/deployment/advanced/historyserver.md)
- [docs/content.zh/docs/deployment/config.md](docs/content.zh/docs/deployment/config.md)
- [docs/content.zh/docs/deployment/ha/overview.md](docs/content.zh/docs/deployment/ha/overview.md)
- [docs/content.zh/docs/deployment/metric_reporters.md](docs/content.zh/docs/deployment/metric_reporters.md)
- [docs/content.zh/docs/deployment/overview.md](docs/content.zh/docs/deployment/overview.md)
- [docs/content.zh/docs/internals/application_lifecycle.md](docs/content.zh/docs/internals/application_lifecycle.md)
- [docs/content.zh/docs/ops/metrics.md](docs/content.zh/docs/ops/metrics.md)
- [docs/content.zh/docs/ops/state/large_state_tuning.md](docs/content.zh/docs/ops/state/large_state_tuning.md)
- [docs/content.zh/docs/ops/state/state_backends.md](docs/content.zh/docs/ops/state/state_backends.md)
- [docs/content/docs/concepts/flink-architecture.md](docs/content/docs/concepts/flink-architecture.md)
- [docs/content/docs/concepts/glossary.md](docs/content/docs/concepts/glossary.md)
- [docs/content/docs/deployment/advanced/historyserver.md](docs/content/docs/deployment/advanced/historyserver.md)
- [docs/content/docs/deployment/config.md](docs/content/docs/deployment/config.md)
- [docs/content/docs/deployment/ha/overview.md](docs/content/docs/deployment/ha/overview.md)
- [docs/content/docs/deployment/metric_reporters.md](docs/content/docs/deployment/metric_reporters.md)
- [docs/content/docs/deployment/overview.md](docs/content/docs/deployment/overview.md)
- [docs/content/docs/ops/metrics.md](docs/content/docs/ops/metrics.md)
- [docs/content/docs/ops/state/large_state_tuning.md](docs/content/docs/ops/state/large_state_tuning.md)
- [docs/content/docs/ops/state/state_backends.md](docs/content/docs/ops/state/state_backends.md)
- [docs/layouts/shortcodes/generated/forst_configurable_configuration.html](docs/layouts/shortcodes/generated/forst_configurable_configuration.html)
- [docs/layouts/shortcodes/generated/forst_native_metric_configuration.html](docs/layouts/shortcodes/generated/forst_native_metric_configuration.html)
- [docs/layouts/shortcodes/generated/fs_state_changelog_configuration.html](docs/layouts/shortcodes/generated/fs_state_changelog_configuration.html)
- [docs/layouts/shortcodes/generated/influxdb_reporter_configuration.html](docs/layouts/shortcodes/generated/influxdb_reporter_configuration.html)
- [docs/layouts/shortcodes/generated/influxdb_reporter_configuration_zh.html](docs/layouts/shortcodes/generated/influxdb_reporter_configuration_zh.html)
- [docs/layouts/shortcodes/generated/metric_reporters_section_zh.html](docs/layouts/shortcodes/generated/metric_reporters_section_zh.html)
- [docs/layouts/shortcodes/generated/prometheus_push_gateway_reporter_configuration.html](docs/layouts/shortcodes/generated/prometheus_push_gateway_reporter_configuration.html)
- [docs/layouts/shortcodes/generated/prometheus_push_gateway_reporter_configuration_zh.html](docs/layouts/shortcodes/generated/prometheus_push_gateway_reporter_configuration_zh.html)
- [docs/layouts/shortcodes/generated/state_changelog_section.html](docs/layouts/shortcodes/generated/state_changelog_section.html)
- [docs/layouts/shortcodes/include_reporter_config.html](docs/layouts/shortcodes/include_reporter_config.html)
- [flink-annotations/src/main/java/org/apache/flink/annotation/docs/Documentation.java](flink-annotations/src/main/java/org/apache/flink/annotation/docs/Documentation.java)
- [flink-docs/pom.xml](flink-docs/pom.xml)
- [flink-docs/src/main/java/org/apache/flink/docs/configuration/ConfigOptionsDocGenerator.java](flink-docs/src/main/java/org/apache/flink/docs/configuration/ConfigOptionsDocGenerator.java)
- [flink-docs/src/main/java/org/apache/flink/docs/util/ConfigurationOptionLocator.java](flink-docs/src/main/java/org/apache/flink/docs/util/ConfigurationOptionLocator.java)
- [flink-metrics/flink-metrics-prometheus/pom.xml](flink-metrics/flink-metrics-prometheus/pom.xml)
- [flink-metrics/flink-metrics-prometheus/src/main/java/org/apache/flink/metrics/prometheus/AbstractPrometheusReporter.java](flink-metrics/flink-metrics-prometheus/src/main/java/org/apache/flink/metrics/prometheus/AbstractPrometheusReporter.java)
- [flink-metrics/flink-metrics-prometheus/src/main/java/org/apache/flink/metrics/prometheus/PrometheusPushGatewayReporter.java](flink-metrics/flink-metrics-prometheus/src/main/java/org/apache/flink/metrics/prometheus/PrometheusPushGatewayReporter.java)
- [flink-metrics/flink-metrics-prometheus/src/main/java/org/apache/flink/metrics/prometheus/PrometheusPushGatewayReporterFactory.java](flink-metrics/flink-metrics-prometheus/src/main/java/org/apache/flink/metrics/prometheus/PrometheusPushGatewayReporterFactory.java)
- [flink-metrics/flink-metrics-prometheus/src/main/java/org/apache/flink/metrics/prometheus/PrometheusPushGatewayReporterOptions.java](flink-metrics/flink-metrics-prometheus/src/main/java/org/apache/flink/metrics/prometheus/PrometheusPushGatewayReporterOptions.java)
- [flink-metrics/flink-metrics-prometheus/src/main/java/org/apache/flink/metrics/prometheus/PrometheusReporter.java](flink-metrics/flink-metrics-prometheus/src/main/java/org/apache/flink/metrics/prometheus/PrometheusReporter.java)
- [flink-metrics/flink-metrics-prometheus/src/main/java/org/apache/flink/metrics/prometheus/PrometheusReporterFactory.java](flink-metrics/flink-metrics-prometheus/src/main/java/org/apache/flink/metrics/prometheus/PrometheusReporterFactory.java)
- [flink-metrics/flink-metrics-prometheus/src/test/java/org/apache/flink/metrics/prometheus/PrometheusPushGatewayReporterTest.java](flink-metrics/flink-metrics-prometheus/src/test/java/org/apache/flink/metrics/prometheus/PrometheusPushGatewayReporterTest.java)
- [flink-metrics/flink-metrics-prometheus/src/test/java/org/apache/flink/metrics/prometheus/PrometheusReporterTaskScopeTest.java](flink-metrics/flink-metrics-prometheus/src/test/java/org/apache/flink/metrics/prometheus/PrometheusReporterTaskScopeTest.java)
- [flink-metrics/flink-metrics-prometheus/src/test/java/org/apache/flink/metrics/prometheus/PrometheusReporterTest.java](flink-metrics/flink-metrics-prometheus/src/test/java/org/apache/flink/metrics/prometheus/PrometheusReporterTest.java)
- [flink-metrics/flink-metrics-prometheus/src/test/java/org/apache/flink/metrics/prometheus/TestUtils.java](flink-metrics/flink-metrics-prometheus/src/test/java/org/apache/flink/metrics/prometheus/TestUtils.java)
- [flink-metrics/flink-metrics-prometheus/src/test/resources/META-INF/services/org.junit.jupiter.api.extension.Extension](flink-metrics/flink-metrics-prometheus/src/test/resources/META-INF/services/org.junit.jupiter.api.extension.Extension)
- [flink-runtime/src/main/java/org/apache/flink/runtime/executiongraph/IOMetrics.java](flink-runtime/src/main/java/org/apache/flink/runtime/executiongraph/IOMetrics.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/metrics/MetricNames.java](flink-runtime/src/main/java/org/apache/flink/runtime/metrics/MetricNames.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/metrics/groups/TaskIOMetricGroup.java](flink-runtime/src/main/java/org/apache/flink/runtime/metrics/groups/TaskIOMetricGroup.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/metrics/groups/TaskIOMetricGroupTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/metrics/groups/TaskIOMetricGroupTest.java)

</details>



This document describes Flink's metrics system, which enables gathering and exposing operational metrics to external monitoring systems. It covers the metrics architecture, how to register custom metrics in user code, the hierarchy of system-provided metrics, and configuration of metric reporters. For information about monitoring checkpoints specifically, see [Checkpoint Coordinator](#6.1). For general cluster monitoring via the REST API, see [REST API and Web Interface](#8).

## Metrics System Overview

Flink's metrics system allows both the runtime and user code to expose measurements about the state and performance of the system. Metrics are organized hierarchically into metric groups, with each component (JobManager, TaskManager, Task, Operator) having its own group. Metrics are typed (Counter, Gauge, Histogram, Meter) and are identified by a scope and name. Configured metric reporters periodically query these metrics and push them to external systems like Prometheus, InfluxDB, or Graphite.

```mermaid
graph TB
    subgraph "User Code"
        UDF["RichFunction<br/>getRuntimeContext()"]
    end
    
    subgraph "Metric Groups Hierarchy"
        JMGroup["JobManagerMetricGroup"]
        TMGroup["TaskManagerMetricGroup"]
        JobGroup["JobMetricGroup"]
        TaskGroup["TaskMetricGroup"]
        OpGroup["OperatorMetricGroup"]
        TaskIOGroup["TaskIOMetricGroup"]
    end
    
    subgraph "Metric Types"
        Counter["Counter<br/>inc()/dec()"]
        Gauge["Gauge<br/>getValue()"]
        Histogram["Histogram<br/>update()"]
        Meter["Meter<br/>markEvent()"]
    end
    
    subgraph "Metric Registry"
        Registry["MetricRegistryImpl"]
        Reporters["MetricReporters[]"]
    end
    
    subgraph "External Systems"
        Prometheus["Prometheus"]
        InfluxDB["InfluxDB"]
        Graphite["Graphite"]
    end
    
    UDF --> TaskGroup
    
    JMGroup --> Registry
    TMGroup --> Registry
    JobGroup --> TaskGroup
    TaskGroup --> OpGroup
    TaskGroup --> TaskIOGroup
    
    TaskGroup --> Counter
    TaskGroup --> Gauge
    TaskGroup --> Histogram
    TaskGroup --> Meter
    
    Registry --> Reporters
    Reporters --> Prometheus
    Reporters --> InfluxDB
    Reporters --> Graphite
```

Sources: [docs/content/docs/ops/metrics.md:29-40](), [flink-runtime/src/main/java/org/apache/flink/runtime/metrics/groups/TaskIOMetricGroup.java:48-290]()

## Metric Types

Flink provides four fundamental metric types, each suited for different measurement scenarios:

| Metric Type | Purpose | Key Methods | Use Cases |
|-------------|---------|-------------|-----------|
| **Counter** | Count occurrences | `inc()`, `dec()`, `inc(long n)`, `dec(long n)` | Record counts, event counts, error counts |
| **Gauge** | Provide instantaneous value | `getValue()` | Queue size, current memory usage, connection pool size |
| **Histogram** | Measure distribution of values | `update(long value)` | Latency distribution, message size distribution |
| **Meter** | Measure average throughput | `markEvent()`, `markEvent(long n)` | Records per second, bytes per second |

### Counter

A `Counter` tracks a numeric value that can be incremented or decremented. Flink provides a `SimpleCounter` implementation, but users can also provide custom implementations.

```java
public class MyMapper extends RichMapFunction<String, String> {
  private transient Counter counter;

  @Override
  public void open(OpenContext ctx) {
    this.counter = getRuntimeContext()
      .getMetricGroup()
      .counter("myCounter");
  }

  @Override
  public String map(String value) throws Exception {
    this.counter.inc();
    return value;
  }
}
```

Sources: [docs/content/docs/ops/metrics.md:42-87]()

### Gauge

A `Gauge` provides a value of any type on demand. It requires implementing the `org.apache.flink.metrics.Gauge` interface with a `getValue()` method. Reporters will convert the exposed object to a string representation.

Sources: [docs/content/docs/ops/metrics.md:122-177]()

### Histogram

A `Histogram` measures the distribution of long values. Flink does not provide a default implementation but offers a `DropwizardHistogramWrapper` for using Codahale/DropWizard histograms.

Sources: [docs/content/docs/ops/metrics.md:178-253]()

### Meter

A `Meter` measures average throughput over time. Flink provides a `MeterView` implementation that wraps a `Counter` to calculate rate.

Sources: [docs/content/docs/ops/metrics.md:254-342]()

## Metric Groups and Scopes

Every metric is assigned an identifier composed of three parts: a user-defined name, an optional user-defined scope, and a system-provided scope. The full identifier format is: `<system_scope>.<user_scope>.<metric_name>`.

```mermaid
graph TB
    subgraph "Metric Group Hierarchy"
        Root["MetricGroup Root"]
        JM["JobManager Scope<br/>metrics.scope.jm"]
        TM["TaskManager Scope<br/>metrics.scope.tm"]
        Job["Job Scope<br/>metrics.scope.tm-job"]
        Task["Task Scope<br/>metrics.scope.task"]
        Operator["Operator Scope<br/>metrics.scope.operator"]
    end
    
    subgraph "Scope Variables"
        SysVars["System Variables:<br/>&lt;host&gt;, &lt;tm_id&gt;,<br/>&lt;job_name&gt;, &lt;task_name&gt;,<br/>&lt;operator_name&gt;,<br/>&lt;subtask_index&gt;"]
        UserVars["User Variables:<br/>addGroup(key, value)"]
    end
    
    subgraph "Example Identifier"
        Full["localhost.taskmanager.1234.MyJob.MyOperator.0.MyMetric"]
    end
    
    Root --> JM
    Root --> TM
    TM --> Job
    Job --> Task
    Task --> Operator
    
    JM --> SysVars
    TM --> SysVars
    Task --> SysVars
    Operator --> SysVars
    
    Operator --> UserVars
    
    SysVars --> Full
    UserVars --> Full
```

Sources: [docs/content/docs/ops/metrics.md:343-491]()

### System Scope Configuration

System scopes are configured via the Flink configuration file and control the hierarchical naming of metrics:

| Configuration Key | Default Value | Applied To |
|-------------------|---------------|------------|
| `metrics.scope.jm` | `<host>.jobmanager` | JobManager metrics |
| `metrics.scope.tm` | `<host>.taskmanager.<tm_id>` | TaskManager metrics |
| `metrics.scope.task` | `<host>.taskmanager.<tm_id>.<job_name>.<task_name>.<subtask_index>` | Task metrics |

Sources: [docs/content/docs/ops/metrics.md:390-439]()

## System Metrics

Flink automatically registers numerous metrics providing insights into the system's operation. These are organized by scope and component.

```mermaid
graph TB
    subgraph "Metric Names Provider"
        MN["MetricNames.java"]
    end

    subgraph "JobManager Metrics"
        JMCluster["Cluster Metrics<br/>numRegisteredTaskManagers<br/>numRunningJobs<br/>taskSlotsAvailable"]
    end
    
    subgraph "TaskManager Metrics"
        TMJVM["JVM Metrics<br/>Status.JVM.CPU.Load<br/>Status.JVM.Memory.*"]
    end
    
    subgraph "Task Metrics"
        TaskIO["TaskIOMetricGroup<br/>numRecordsIn<br/>numRecordsOut<br/>numBytesIn<br/>numBytesOut"]
        TaskTime["Time Metrics<br/>idleTimeMsPerSecond<br/>busyTimeMsPerSecond<br/>backPressuredTimeMsPerSecond"]
    end

    MN --> |Defines Constants| JMCluster
    MN --> |Defines Constants| TMJVM
    MN --> |Defines Constants| TaskIO
    MN --> |Defines Constants| TaskTime
```

Sources: [flink-runtime/src/main/java/org/apache/flink/runtime/metrics/MetricNames.java:22-160](), [flink-runtime/src/main/java/org/apache/flink/runtime/metrics/groups/TaskIOMetricGroup.java:48-290](), [docs/content/docs/ops/metrics.md:496-1695]()

### TaskIOMetricGroup Implementation

The `TaskIOMetricGroup` class implements pre-defined I/O metrics for tasks. It uses `MetricNames` for standardized keys and manages counters and gauges for record/byte flow and backpressure.

Sources: [flink-runtime/src/main/java/org/apache/flink/runtime/metrics/groups/TaskIOMetricGroup.java:48-290](), [flink-runtime/src/main/java/org/apache/flink/runtime/metrics/MetricNames.java:22-160]()

## Metric Reporters

Metric reporters are responsible for exporting metrics to external monitoring systems. Reporters are configured in the Flink configuration file (`config.yaml` or `flink-conf.yaml`).

### Reporter Configuration

Reporters are configured using the pattern `metrics.reporter.<name>.<config>`. Flink supports multiple reporters simultaneously.

```yaml
metrics.reporters: my_jmx_reporter,prom_reporter

metrics.reporter.my_jmx_reporter.factory.class: org.apache.flink.metrics.jmx.JMXReporterFactory
metrics.reporter.my_jmx_reporter.port: 9020-9040

metrics.reporter.prom_reporter.factory.class: org.apache.flink.metrics.prometheus.PrometheusReporterFactory
```

Sources: [docs/content/docs/deployment/metric_reporters.md:44-57](), [docs/content/docs/deployment/config.md:40-71]()

### Built-in Reporters

| Reporter | Factory Class | Type |
|----------|---------------|------|
| **Prometheus** | `org.apache.flink.metrics.prometheus.PrometheusReporterFactory` | Pull/Tags |
| **JMX** | `org.apache.flink.metrics.jmx.JMXReporterFactory` | Pull/Tags |
| **InfluxDB** | `org.apache.flink.metrics.influxdb.InfluxdbReporterFactory` | Push/Tags |
| **Graphite** | `org.apache.flink.metrics.graphite.GraphiteReporterFactory` | Push/Identifier |

Sources: [docs/content/docs/deployment/metric_reporters.md:88-210](), [flink-metrics/flink-metrics-prometheus/src/main/java/org/apache/flink/metrics/prometheus/PrometheusReporterFactory.java:31-50]()

## Configuration Documentation

Flink uses an automated system to generate configuration documentation from the source code.

### ConfigOptionsDocGenerator

The `ConfigOptionsDocGenerator` utility scans the codebase for `ConfigOption` definitions and uses reflection to extract descriptions and default values. It relies on the `@Documentation` annotation to categorize options.

Sources: [flink-docs/src/main/java/org/apache/flink/docs/configuration/ConfigOptionsDocGenerator.java:78-100](), [flink-annotations/src/main/java/org/apache/flink/annotation/docs/Documentation.java:29-162]()

For details on the architecture of the metrics system, see [Metrics System Architecture](#9.1).
For details on the auto-generated configuration system, see [Configuration Documentation](#9.2).

---

