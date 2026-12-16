<!-- source: DeepWiki mcp.deepwiki.com · repo google/gvisor · page 10 Observability and Debugging · fetched 2026-11-16 -->

# Observability and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/seccheck/BUILD](examples/seccheck/BUILD)
- [examples/seccheck/pod_init.json](examples/seccheck/pod_init.json)
- [examples/seccheck/server.cc](examples/seccheck/server.cc)
- [pkg/abi/sentry/BUILD](pkg/abi/sentry/BUILD)
- [pkg/abi/sentry/sentry.go](pkg/abi/sentry/sentry.go)
- [pkg/abi/sentry/syscall.go](pkg/abi/sentry/syscall.go)
- [pkg/metric/BUILD](pkg/metric/BUILD)
- [pkg/metric/metric.go](pkg/metric/metric.go)
- [pkg/metric/metric.proto](pkg/metric/metric.proto)
- [pkg/metric/metric_custom.go](pkg/metric/metric_custom.go)
- [pkg/metric/metric_test.go](pkg/metric/metric_test.go)
- [pkg/metric/metric_unsafe.go](pkg/metric/metric_unsafe.go)
- [pkg/metric/profiling_metric.go](pkg/metric/profiling_metric.go)
- [pkg/metric/utils_test.go](pkg/metric/utils_test.go)
- [pkg/prometheus/BUILD](pkg/prometheus/BUILD)
- [pkg/prometheus/prometheus.go](pkg/prometheus/prometheus.go)
- [pkg/prometheus/prometheus_test.go](pkg/prometheus/prometheus_test.go)
- [pkg/prometheus/prometheus_verify.go](pkg/prometheus/prometheus_verify.go)
- [pkg/sentry/control/metrics.go](pkg/sentry/control/metrics.go)
- [pkg/sentry/fsimpl/eventfd/BUILD](pkg/sentry/fsimpl/eventfd/BUILD)
- [pkg/sentry/fsimpl/eventfd/eventfd.go](pkg/sentry/fsimpl/eventfd/eventfd.go)
- [pkg/sentry/fsimpl/eventfd/eventfd_test.go](pkg/sentry/fsimpl/eventfd/eventfd_test.go)
- [pkg/sentry/fsimpl/eventfd/save_restore.go](pkg/sentry/fsimpl/eventfd/save_restore.go)
- [pkg/sentry/fsimpl/timerfd/BUILD](pkg/sentry/fsimpl/timerfd/BUILD)
- [pkg/sentry/fsimpl/timerfd/timerfd.go](pkg/sentry/fsimpl/timerfd/timerfd.go)
- [pkg/sentry/kernel/posixtimer.go](pkg/sentry/kernel/posixtimer.go)
- [pkg/sentry/kernel/seccheck.go](pkg/sentry/kernel/seccheck.go)
- [pkg/sentry/kernel/syscalls.go](pkg/sentry/kernel/syscalls.go)
- [pkg/sentry/kernel/table_test.go](pkg/sentry/kernel/table_test.go)
- [pkg/sentry/kernel/task_acct.go](pkg/sentry/kernel/task_acct.go)
- [pkg/sentry/kernel/task_sched.go](pkg/sentry/kernel/task_sched.go)
- [pkg/sentry/kernel/task_syscall.go](pkg/sentry/kernel/task_syscall.go)
- [pkg/sentry/kernel/timekeeper.go](pkg/sentry/kernel/timekeeper.go)
- [pkg/sentry/kernel/timekeeper_state.go](pkg/sentry/kernel/timekeeper_state.go)
- [pkg/sentry/kernel/timekeeper_test.go](pkg/sentry/kernel/timekeeper_test.go)
- [pkg/sentry/ktime/BUILD](pkg/sentry/ktime/BUILD)
- [pkg/sentry/ktime/ktime.go](pkg/sentry/ktime/ktime.go)
- [pkg/sentry/seccheck/metadata.go](pkg/sentry/seccheck/metadata.go)
- [pkg/sentry/seccheck/metadata_amd64.go](pkg/sentry/seccheck/metadata_amd64.go)
- [pkg/sentry/seccheck/metadata_arm64.go](pkg/sentry/seccheck/metadata_arm64.go)
- [pkg/sentry/seccheck/points/BUILD](pkg/sentry/seccheck/points/BUILD)
- [pkg/sentry/seccheck/points/common.proto](pkg/sentry/seccheck/points/common.proto)
- [pkg/sentry/seccheck/points/container.proto](pkg/sentry/seccheck/points/container.proto)
- [pkg/sentry/seccheck/points/sentry.proto](pkg/sentry/seccheck/points/sentry.proto)
- [pkg/sentry/seccheck/points/syscall.proto](pkg/sentry/seccheck/points/syscall.proto)
- [pkg/sentry/seccheck/seccheck.go](pkg/sentry/seccheck/seccheck.go)
- [pkg/sentry/seccheck/sinks/remote/remote.go](pkg/sentry/seccheck/sinks/remote/remote.go)
- [pkg/sentry/seccheck/syscall.go](pkg/sentry/seccheck/syscall.go)
- [pkg/sentry/syscalls/linux/error.go](pkg/sentry/syscalls/linux/error.go)
- [pkg/sentry/syscalls/linux/linux64_test.go](pkg/sentry/syscalls/linux/linux64_test.go)
- [pkg/sentry/syscalls/linux/points.go](pkg/sentry/syscalls/linux/points.go)
- [pkg/sentry/syscalls/syscalls.go](pkg/sentry/syscalls/syscalls.go)
- [pkg/sentry/time/calibrated_clock.go](pkg/sentry/time/calibrated_clock.go)
- [pkg/sentry/watchdog/BUILD](pkg/sentry/watchdog/BUILD)
- [pkg/sentry/watchdog/watchdog.go](pkg/sentry/watchdog/watchdog.go)
- [pkg/sentry/watchdog/watchdog_test.go](pkg/sentry/watchdog/watchdog_test.go)
- [runsc/metricserver/BUILD](runsc/metricserver/BUILD)
- [runsc/metricserver/containermetrics/BUILD](runsc/metricserver/containermetrics/BUILD)
- [runsc/metricserver/containermetrics/containermetrics.go](runsc/metricserver/containermetrics/containermetrics.go)
- [runsc/metricserver/metricserver.go](runsc/metricserver/metricserver.go)
- [runsc/metricserver/metricserver_http.go](runsc/metricserver/metricserver_http.go)
- [runsc/metricserver/metricserver_lifecycle.go](runsc/metricserver/metricserver_lifecycle.go)
- [runsc/metricserver/metricserver_metrics.go](runsc/metricserver/metricserver_metrics.go)
- [runsc/metricserver/metricserver_profile.go](runsc/metricserver/metricserver_profile.go)
- [runsc/metricserver/metricserver_test.go](runsc/metricserver/metricserver_test.go)
- [test/trace/BUILD](test/trace/BUILD)
- [test/trace/trace_amd64_test.go](test/trace/trace_amd64_test.go)
- [test/trace/trace_arm64_test.go](test/trace/trace_arm64_test.go)
- [test/trace/trace_test.go](test/trace/trace_test.go)
- [test/trace/workload/BUILD](test/trace/workload/BUILD)
- [test/trace/workload/workload.cc](test/trace/workload/workload.cc)
- [test/util/eventfd_util.h](test/util/eventfd_util.h)

</details>



gVisor provides a comprehensive suite of observability tools designed to monitor sandbox health, profile performance, and trace system execution. Because the Sentry emulates a Linux kernel in userspace, traditional tools like `strace` and `pprof` are implemented within the Sentry itself or via the `runsc` runtime.

## Monitoring and Metrics

gVisor features a built-in metric collection system that tracks internal state, such as syscall counts, networking statistics, and memory usage. These metrics are designed to be exported to Prometheus-compatible systems.

*   **Metric Framework**: Defined in `pkg/metric`, this system allows the Sentry to register `Uint64Metric` and `DistributionMetric` objects [pkg/metric/metric.go:145-154](). It uses an internal `allMetrics` set to manage registration [pkg/metric/metric.go:162-163]().
*   **Metric Server**: A standalone component in `runsc` that aggregates metrics from multiple sandboxes and serves them over HTTP in Prometheus format [runsc/metricserver/metricserver.go:15-16]().
*   **Profiling Metrics**: A specialized collection mechanism that records snapshots of metrics at high frequency (e.g., for performance analysis) and writes them to a sink, often with a `GVISOR_METRICS` prefix [pkg/metric/profiling_metric.go:49-64]().

For details, see [Metrics and Prometheus](#10.1).

## Tracing and Debugging

Debugging a sandboxed application requires visibility into the interaction between the application and the Sentry kernel.

*   **strace**: gVisor implements a native `strace` emulation that logs syscall arguments and return values directly from the Sentry. This is controlled via `StraceEnableBits` in the `SyscallFlagsTable` [pkg/sentry/kernel/syscalls.go:126-127]().
*   **seccheck**: A sophisticated tracing framework (security check points) that allows for schematized event collection. It supports "points" like `PointContainerStart` and `PointSyscallOpen` [pkg/sentry/seccheck/metadata.go:27-33](). Events are serialized as Protobufs and sent to `Sink` implementations [pkg/sentry/seccheck/metadata.go:122-134]().
*   **Watchdog**: A background thread that monitors for "stuck" tasks (tasks spending too much time in the kernel without blocking). It periodically queries tasks in states like `TaskGoroutineRunningSys` [pkg/sentry/watchdog/watchdog.go:19-22](). It can trigger `LogWarning` or `Panic` actions [pkg/sentry/watchdog/watchdog.go:87-93]().
*   **Profiling**: Integration with Go's `pprof` for CPU and memory profiling of the Sentry process.

For details, see [Tracing and Debugging Tools](#10.2).

## Architecture: Metric Collection Flow

The following diagram illustrates how metrics flow from the Sentry kernel to an external Prometheus scraper.

```mermaid
graph TD
    subgraph "Sentry_Process"
        T["pkg/sentry/kernel.Task"] -- "Updates" --> M["pkg/metric.Uint64Metric"]
        M -- "Registered in" --> MS["pkg/metric.allMetrics"]
        MS -- "Snapshot" --> PROM["pkg/prometheus.Snapshot"]
    end

    subgraph "Runsc_Metric_Server"
        DS["runsc/metricserver.metricServer"] -- "RPC/GetMetrics" --> MS
        HTTP["HTTP_Endpoint_/:metrics"] -- "Serves" --> DS
    end

    SCRAPER["Prometheus_Scraper"] -- "GET" --> HTTP
```
Sources: [pkg/metric/metric.go:145-163](), [pkg/prometheus/prometheus.go:57-66](), [runsc/metricserver/metricserver.go:15-46]()

## Architecture: Syscall Tracing Pipeline

This diagram shows how syscall execution in the Sentry kernel triggers both `strace` and `seccheck` points.

```mermaid
graph LR
    subgraph "Syscall_Entry"
        EX["Task.executeSyscall"] --> SFT["kernel.SyscallFlagsTable"]
        SFT -- "Word(sysno)" --> FE["Feature_Enable_Bits"]
    end

    subgraph "Tracing_Logic"
        FE -- "SecCheckEnter" --> SC["seccheck.Global.SentToSinks"]
        FE -- "StraceEnableBits" --> ST["SyscallTable.Stracer.SyscallEnter"]
    end

    subgraph "Sinks"
        SC -- "Protobuf" --> RS["seccheck/sinks/remote.RemoteSink"]
        ST -- "Log" --> LOG["pkg/log"]
    end
```
Sources: [pkg/sentry/kernel/task_syscall.go:84-130](), [pkg/sentry/kernel/syscalls.go:131-158](), [pkg/sentry/seccheck/metadata.go:122-134]()

## Key Debugging Components

| Component | Package | Role |
| :--- | :--- | :--- |
| **Metric** | `pkg/metric` | Defines `Uint64Metric` and `DistributionMetric` for telemetry [pkg/metric/metric.go:145](). |
| **SyscallFlagsTable** | `pkg/sentry/kernel` | Manages enable bits for strace, seccheck, and external hooks [pkg/sentry/kernel/syscalls.go:131](). |
| **Watchdog** | `pkg/sentry/watchdog` | Monitors `kernel.Task` goroutines for hangs [pkg/sentry/watchdog/watchdog.go:122](). |
| **Seccheck** | `pkg/sentry/seccheck` | Framework for structured security auditing and tracing [pkg/sentry/seccheck/metadata.go:15](). |
| **Prometheus** | `pkg/prometheus` | Utilities for exporting data in Prometheus exposition format [pkg/prometheus/prometheus.go:15](). |

## Specialized Tools

### metricsviz
A tool located in `test/metricsviz` that charts profiling metrics data and renders them to HTML for visual performance analysis.

### Watchdog Actions
The watchdog can be configured via `watchdog.Opts` to take specific actions when a task is deemed stuck [pkg/sentry/watchdog/watchdog.go:47-63]():
*   **LogWarning**: Logs a warning and a stack dump of all goroutines [pkg/sentry/watchdog/watchdog.go:88-89]().
*   **Panic**: Logs and then calls `panic()`, terminating the sandbox [pkg/sentry/watchdog/watchdog.go:91-92]().
*   **Weirdness Tracking**: Increments `WeirdnessMetric` with `WeirdnessTypeWatchdogStuckTasks` when issues occur [pkg/metric/metric.go:64](), [pkg/sentry/watchdog/watchdog.go:236]().

Sources: [pkg/metric/metric.go:15-109](), [pkg/sentry/kernel/task_syscall.go:84-207](), [pkg/sentry/watchdog/watchdog.go:15-125](), [pkg/sentry/seccheck/metadata.go:15-75]()

---

