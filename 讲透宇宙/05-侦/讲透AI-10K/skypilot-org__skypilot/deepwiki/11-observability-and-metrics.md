<!-- source: DeepWiki mcp.deepwiki.com · repo skypilot-org/skypilot · page 11 Observability and Metrics · fetched 2026-11-19 -->

# Observability and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [charts/skypilot/DCGM_MONITORING.md](charts/skypilot/DCGM_MONITORING.md)
- [charts/skypilot/manifests/api-server-overview.json](charts/skypilot/manifests/api-server-overview.json)
- [charts/skypilot/manifests/autoscaling-dashboard.json](charts/skypilot/manifests/autoscaling-dashboard.json)
- [charts/skypilot/manifests/vllm-serving-dashboard.json](charts/skypilot/manifests/vllm-serving-dashboard.json)
- [charts/skypilot/templates/autoscaling-dashboard-grafana-configmap.yaml](charts/skypilot/templates/autoscaling-dashboard-grafana-configmap.yaml)
- [charts/skypilot/templates/vllm-serving-dashboard-grafana-configmap.yaml](charts/skypilot/templates/vllm-serving-dashboard-grafana-configmap.yaml)
- [charts/skypilot/tests/metrics_test.yaml](charts/skypilot/tests/metrics_test.yaml)
- [docs/source/cloud-setup/external-logging.rst](docs/source/cloud-setup/external-logging.rst)
- [docs/source/reference/api-server/examples/api-server-metrics-setup.rst](docs/source/reference/api-server/examples/api-server-metrics-setup.rst)
- [sky/logs/__init__.py](sky/logs/__init__.py)
- [sky/logs/agent.py](sky/logs/agent.py)
- [sky/logs/aws.py](sky/logs/aws.py)
- [sky/logs/gcp.py](sky/logs/gcp.py)
- [sky/metrics/utils.py](sky/metrics/utils.py)
- [sky/server/metrics.py](sky/server/metrics.py)
- [sky/server/uvicorn.py](sky/server/uvicorn.py)
- [sky/server/websocket_utils.py](sky/server/websocket_utils.py)
- [sky/sky_logging.py](sky/sky_logging.py)
- [sky/templates/websocket_proxy.py](sky/templates/websocket_proxy.py)
- [sky/utils/env_options.py](sky/utils/env_options.py)
- [sky/utils/yaml_utils.py](sky/utils/yaml_utils.py)
- [tests/smoke_tests/test_aws_logs.py](tests/smoke_tests/test_aws_logs.py)
- [tests/smoke_tests/test_logs.py](tests/smoke_tests/test_logs.py)
- [tests/unit_tests/test_metrics_federation.py](tests/unit_tests/test_metrics_federation.py)
- [tests/unit_tests/test_sky/jobs/test_managed_jobs_metrics.py](tests/unit_tests/test_sky/jobs/test_managed_jobs_metrics.py)
- [tests/unit_tests/test_sky/logs/__init__.py](tests/unit_tests/test_sky/logs/__init__.py)
- [tests/unit_tests/test_sky/logs/test_aws.py](tests/unit_tests/test_sky/logs/test_aws.py)
- [tests/unit_tests/test_sky/metrics/test_metrics_util.py](tests/unit_tests/test_sky/metrics/test_metrics_util.py)
- [tests/unit_tests/test_sky/server/test_metrics.py](tests/unit_tests/test_sky/server/test_metrics.py)

</details>



SkyPilot provides a comprehensive observability stack designed to monitor the health of the API server, track resource costs, and centralize logs from distributed clusters. This system integrates with industry-standard tools like Prometheus, Grafana, and Fluent Bit to provide real-time insights into multi-cloud AI workloads.

## System Overview

The observability architecture spans from the central API server to individual worker nodes in the cloud. It is categorized into two primary domains: **Metrics** (numerical data for monitoring and alerting) and **Logging** (textual data for debugging and auditing).

### Code Entity Mapping
The following diagram illustrates how observability concepts map to specific classes and modules within the SkyPilot codebase.

**Observability Component Map**
```mermaid
graph TD
    subgraph "API_Server_Process"
        A["FastAPI_App"] --> B["PrometheusMiddleware"]
        B --> C["metrics_utils"]
        D["BurnRateCollector"] -- "polls" --> E["global_user_state"]
        F["ManagedJobsCollector"] -- "polls" --> G["managed_job_state"]
        H["multiproc_reaper_daemon"] -- "cleans" --> I["PROMETHEUS_MULTIPROC_DIR"]
    end

    subgraph "Worker_Node_Space"
        J["LoggingAgent"] --> K["FluentbitAgent"]
        K --> L["CloudwatchLoggingAgent"]
        K --> M["GCPLoggingAgent"]
        N["skylet"] -- "writes" --> O["SKY_LOGS_DIRECTORY"]
    end

    C["sky.metrics.utils"] -- "defines" --> P["SKY_APISERVER_REQUESTS_TOTAL"]
    D["sky.server.metrics"] -- "implements" --> Q["BurnRateCollector"]
    L["sky.logs.aws"] -- "implements" --> R["CloudwatchLoggingAgent"]
```
**Sources:** [sky/server/metrics.py:30-143](), [sky/metrics/utils.py:42-182](), [sky/logs/agent.py:12-31](), [sky/logs/aws.py:45-62](), [sky/server/metrics.py:120-152]()

---

## Metrics and Monitoring

SkyPilot exposes a variety of Prometheus metrics through the API server to monitor operational performance and financial spend.

### Core Metrics
*   **API Server Performance:** Tracks request counts, durations, and status codes using `PrometheusMiddleware` [sky/server/metrics.py:431-470](). It specifically monitors `SKY_APISERVER_REQUESTS_TOTAL` and `SKY_APISERVER_REQUEST_DURATION_SECONDS` [sky/metrics/utils.py:63-84]().
*   **Burn Rate:** The `BurnRateCollector` calculates the total estimated hourly spend (USD/hr) across all active clusters by querying the `global_user_state` [sky/server/metrics.py:178-185]().
*   **Managed Jobs:** Tracks the count of managed jobs categorized by their current status, including `SKY_MANAGED_JOBS_CONTROLLER_RUNNING_COUNT` [sky/metrics/utils.py:189-194]().
*   **Resource Usage:** Monitors process-level metrics like `SKY_APISERVER_PROCESS_CPU_TOTAL` and `SKY_APISERVER_PROCESS_PEAK_RSS` for API server workers [sky/metrics/utils.py:128-139]().
*   **Multiproc Management:** In multi-worker deployments (e.g., uvicorn), the `multiproc_reaper_daemon` ensures that stale metrics files from dead PIDs are removed to prevent data pinning [sky/server/metrics.py:123-176]().

### Kubernetes and GPU Monitoring
SkyPilot supports aggregating GPU metrics from multiple Kubernetes clusters. The `/gpu-metrics` endpoint dynamically discovers all Kubernetes contexts and scrapes metrics via temporary port-forwards to internal services [sky/server/metrics.py:284-315]().

### Visualization
Pre-configured Grafana dashboards are provided in the Helm chart:
*   **API Server Overview:** Panels for server status, worker counts, and request latency [charts/skypilot/manifests/api-server-overview.json:113-209]().
*   **Specialized Dashboards:** Includes `vllm-serving-dashboard.json` and `autoscaling-dashboard.json` for specific workload types [charts/skypilot/manifests/vllm-serving-dashboard.json:1-100](), [charts/skypilot/manifests/autoscaling-dashboard.json:1-100]().

For detailed configuration of Prometheus endpoints and GPU exporters, see [Metrics and Monitoring](#11.1).

**Sources:** [sky/server/metrics.py:1-225](), [sky/metrics/utils.py:47-182](), [charts/skypilot/manifests/api-server-overview.json:1-209](), [sky/server/uvicorn.py:60-87]()

---

## External Logging

SkyPilot features a centralized logging system that ships logs from remote cluster nodes to persistent cloud storage backends. This ensures that logs are preserved even after a cluster is terminated or preempted.

### Architecture
The logging system uses a `LoggingAgent` abstraction. When a cluster is provisioned, SkyPilot generates a setup command that installs and configures a logging daemon (typically Fluent Bit) on every node [sky/logs/agent.py:12-76]().

**Logging Flow**
```mermaid
sequenceDiagram
    participant C as Cluster Node
    participant FB as FluentbitAgent
    participant S as Cloud Store (CloudWatch/GCP)
    
    C->>C: Task writes to SKY_LOGS_DIRECTORY
    FB->>C: Tail *.log files (refresh_interval: 1s)
    FB->>FB: Parse with 'sky-ray-parser' regex
    FB->>S: Push to cloud output config via fluentbit_output_config()
    Note over FB,S: Authenticates via IAM Role or credentials_file
```
**Sources:** [sky/logs/agent.py:31-110](), [sky/logs/aws.py:45-163](), [sky/logs/gcp.py:38-73]()

### Supported Backends
1.  **AWS CloudWatch:** Implemented via `CloudwatchLoggingAgent`. It supports authentication through IAM roles, environment variables, or specific `credentials_file` [sky/logs/aws.py:45-130]().
2.  **GCP Cloud Logging:** Implemented via `GCPLoggingAgent`. It forwards logs to Stackdriver and supports project-level labeling via `additional_labels` [sky/logs/gcp.py:38-87]().

### Real-time Log Streaming
For interactive use cases, SkyPilot uses a WebSocket-based proxy to stream logs from Kubernetes pods even when the user lacks local `kubectl` credentials [sky/templates/websocket_proxy.py:7-23](). This involves a `latency_monitor` to ensure connection stability [sky/templates/websocket_proxy.py:114-146]().

For instructions on enabling these stores in `~/.sky/config.yaml`, see [External Logging](#11.2).

**Sources:** [sky/logs/agent.py:1-110](), [sky/logs/aws.py:1-163](), [sky/logs/gcp.py:1-93](), [sky/templates/websocket_proxy.py:1-150]()

---

