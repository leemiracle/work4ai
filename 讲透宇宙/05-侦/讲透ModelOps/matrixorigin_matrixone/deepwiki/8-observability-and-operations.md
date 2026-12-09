<!-- source: DeepWiki mcp.deepwiki.com · repo matrixorigin/matrixone · page 8 Observability and Operations · fetched 2026-11-28 -->

# Observability and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/common/morpc/metrics.go](pkg/common/morpc/metrics.go)
- [pkg/config/configuration.go](pkg/config/configuration.go)
- [pkg/fileservice/object_storage_metrics.go](pkg/fileservice/object_storage_metrics.go)
- [pkg/frontend/mysql_buffer.go](pkg/frontend/mysql_buffer.go)
- [pkg/frontend/mysql_buffer_test.go](pkg/frontend/mysql_buffer_test.go)
- [pkg/frontend/server.go](pkg/frontend/server.go)
- [pkg/util/metric/v2/dashboard/grafana_dashboard.go](pkg/util/metric/v2/dashboard/grafana_dashboard.go)
- [pkg/util/metric/v2/dashboard/grafana_dashboard_frontend.go](pkg/util/metric/v2/dashboard/grafana_dashboard_frontend.go)
- [pkg/util/metric/v2/dashboard/grafana_dashboard_fs.go](pkg/util/metric/v2/dashboard/grafana_dashboard_fs.go)
- [pkg/util/metric/v2/dashboard/grafana_dashboard_logtail.go](pkg/util/metric/v2/dashboard/grafana_dashboard_logtail.go)
- [pkg/util/metric/v2/dashboard/grafana_dashboard_rpc.go](pkg/util/metric/v2/dashboard/grafana_dashboard_rpc.go)
- [pkg/util/metric/v2/dashboard/grafana_dashboard_task.go](pkg/util/metric/v2/dashboard/grafana_dashboard_task.go)
- [pkg/util/metric/v2/dashboard/grafana_dashboard_test.go](pkg/util/metric/v2/dashboard/grafana_dashboard_test.go)
- [pkg/util/metric/v2/dashboard/grafana_dashboard_txn.go](pkg/util/metric/v2/dashboard/grafana_dashboard_txn.go)
- [pkg/util/metric/v2/fileservice.go](pkg/util/metric/v2/fileservice.go)
- [pkg/util/metric/v2/frontend.go](pkg/util/metric/v2/frontend.go)
- [pkg/util/metric/v2/logtail.go](pkg/util/metric/v2/logtail.go)
- [pkg/util/metric/v2/metrics.go](pkg/util/metric/v2/metrics.go)
- [pkg/util/metric/v2/morpc.go](pkg/util/metric/v2/morpc.go)
- [pkg/util/metric/v2/task.go](pkg/util/metric/v2/task.go)
- [pkg/util/metric/v2/txn.go](pkg/util/metric/v2/txn.go)
- [pkg/util/trace/impl/motrace/Aggr_test.go](pkg/util/trace/impl/motrace/Aggr_test.go)
- [pkg/util/trace/impl/motrace/buffer_pipe_test.go](pkg/util/trace/impl/motrace/buffer_pipe_test.go)
- [pkg/util/trace/impl/motrace/config.go](pkg/util/trace/impl/motrace/config.go)
- [pkg/util/trace/impl/motrace/ptrace.go](pkg/util/trace/impl/motrace/ptrace.go)
- [pkg/util/trace/impl/motrace/report_log.go](pkg/util/trace/impl/motrace/report_log.go)
- [pkg/util/trace/impl/motrace/report_statement.go](pkg/util/trace/impl/motrace/report_statement.go)
- [pkg/util/trace/impl/motrace/report_statement_test.go](pkg/util/trace/impl/motrace/report_statement_test.go)
- [pkg/util/trace/impl/motrace/statistic/stats_array.go](pkg/util/trace/impl/motrace/statistic/stats_array.go)
- [pkg/util/trace/impl/motrace/statistic/stats_array_test.go](pkg/util/trace/impl/motrace/statistic/stats_array_test.go)
- [pkg/util/trace/impl/motrace/trace.go](pkg/util/trace/impl/motrace/trace.go)
- [test/distributed/cases/log/query_stats.result](test/distributed/cases/log/query_stats.result)
- [test/distributed/cases/log/query_stats.sql](test/distributed/cases/log/query_stats.sql)

</details>



The MatrixOne observability framework provides deep visibility into the distributed system's performance, resource utilization, and operational health. It integrates metrics collection via Prometheus, structured tracing for SQL statements and internal events, and automated dashboard generation for Grafana.

## Observability Architecture

The observability system is built around three primary pillars: Metrics, Tracing, and Logging. These are unified through a central registry and exported to both external monitoring tools and internal system tables for SQL-based analysis.

### System Components to Code Entities
The following diagram maps high-level observability concepts to their specific implementations in the MatrixOne codebase.

"Observability Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        M["Prometheus Metrics"]
        T["Statement Tracing"]
        D["Grafana Dashboards"]
        C["Configuration"]
    end

    subgraph "Code Entity Space"
        M --> M_V2["pkg/util/metric/v2"]
        M_V2 --> Reg["registry = prometheus.NewRegistry()"]
        
        T --> MOT["pkg/util/trace/impl/motrace"]
        MOT --> SI["StatementInfo struct"]
        MOT --> SA["StatsArray [17]float64"]
        
        D --> GDC["pkg/util/metric/v2/dashboard"]
        GDC --> DC["DashboardCreator struct"]
        
        C --> PUnit["pkg/config.ParameterUnit"]
        C --> OParams["config.ObservabilityParameters"]
    end
    
    Reg --> M_Files["fileservice.go"]
    Reg --> M_Txn["txn.go"]
    SI --> Report["report_statement.go"]
```
Sources: [pkg/util/metric/v2/metrics.go:25-74](), [pkg/util/trace/impl/motrace/report_statement.go:178-215](), [pkg/util/metric/v2/dashboard/grafana_dashboard.go:50-60](), [pkg/config/configuration.go:106-125]()

## Metrics and Tracing

MatrixOne uses a custom metric versioning system (`v2`) that leverages the Prometheus client library. Metrics are categorized by subsystem, including `txn`, `fs` (File Service), `logtail`, and `morpc`.

### Key Metrics Subsystems
| Subsystem | Primary Responsibilities | Core Metrics |
| :--- | :--- | :--- |
| **Transaction** | Tracks lifecycle, commits, and locks | `txn_commit_duration_seconds`, `txn_lock_total` |
| **File Service** | Monitors S3 and local IO performance | `fs_s3_io_bytes`, `fs_cache_bytes` |
| **Statement Trace** | Captures SQL execution statistics | `RowsRead`, `BytesScan`, `CU` (Compute Units) |

The tracing system, specifically `motrace`, captures detailed execution data for every SQL statement. This data is aggregated using a `StatsArray` [pkg/util/trace/impl/motrace/statistic/stats_array.go:30-73]() which tracks 17 different resource dimensions including CPU, Memory, and IO.

For details, see [Metrics and Tracing](#8.1).

Sources: [pkg/util/metric/v2/metrics.go:37-74](), [pkg/util/metric/v2/txn.go:21-60](), [pkg/util/metric/v2/fileservice.go:21-50](), [pkg/util/trace/impl/motrace/statistic/stats_array.go:54-73]()

## Operational Tooling and Dashboards

MatrixOne includes a `DashboardCreator` that programmatically generates Grafana dashboards. This ensures that monitoring visualizations stay in sync with the underlying metrics defined in the code.

"Dashboard Generation Flow"
```mermaid
flowchart LR
    subgraph "Metrics Definition"
        V2["pkg/util/metric/v2/metrics.go"]
    end
    
    subgraph "Dashboard Logic"
        DC["DashboardCreator.Create()"]
        TXN["initTxnDashboard()"]
        FS["initFileServiceDashboard()"]
    end
    
    subgraph "External Output"
        G["Grafana API"]
    end
    
    V2 -- defines --> DC
    DC --> TXN & FS
    TXN -- "UpsertDashboard" --> G
    FS -- "UpsertDashboard" --> G
```
Sources: [pkg/util/metric/v2/dashboard/grafana_dashboard.go:142-200](), [pkg/util/metric/v2/dashboard/grafana_dashboard_txn.go:27-69](), [pkg/util/metric/v2/dashboard/grafana_dashboard_fs.go:28-53]()

## Build, Test, and CI Infrastructure

Operations are supported by a robust build and testing pipeline. The system configuration is managed via a `ParameterUnit` [pkg/config/configuration.go:81]() which defines default timeouts, buffer sizes, and observability intervals (e.g., `defaultTraceExportInterval` [pkg/config/configuration.go:107]()).

The infrastructure includes:
- **Build System**: Makefile-driven compilation and Docker image creation.
- **CI/CD**: GitHub Actions for unit tests (UT) and Behavior Verification Tests (BVT).
- **Testing**: Embedded cluster testing frameworks for simulating distributed environments.

For details, see [Build, Test, and CI Infrastructure](#8.2).

Sources: [pkg/config/configuration.go:51-125](), [pkg/frontend/server.go:72-84]()

---

