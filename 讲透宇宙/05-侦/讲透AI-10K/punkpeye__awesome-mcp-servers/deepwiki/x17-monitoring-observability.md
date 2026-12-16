<!-- source: DeepWiki mcp.deepwiki.com · repo punkpeye/awesome-mcp-servers · extra page Monitoring & Observability · fetched 2026-11-19 -->

# Monitoring & Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-zh.md](README-zh.md)
- [README.md](README.md)

</details>



This page documents MCP servers that provide integration with monitoring and observability platforms, enabling AI assistants to query application health metrics, analyze error reports, investigate logs, review performance data, and troubleshoot production systems. These servers bridge AI models with monitoring infrastructure including error tracking systems (Sentry, Raygun), metrics platforms (Prometheus, VictoriaMetrics), observability solutions (Grafana, Logfire), and system monitoring tools.

For infrastructure monitoring and cloud platform management, see [Cloud Platforms](#3.4.1). For security monitoring and threat analysis, see [Security & Threat Intelligence](#3.5.4). For database performance monitoring, see [Databases](#3.2.1).

## Monitoring Server Categories

Monitoring & Observability servers fall into five primary categories based on their data sources and integration patterns:

```mermaid
graph TB
    subgraph "Error Tracking & APM"
        Sentry["Sentry<br/>@modelcontextprotocol/server-sentry<br/>Python, Cloud"]
        Raygun["Raygun<br/>@MindscapeHQ/server-raygun<br/>TypeScript, Cloud"]
    end
    
    subgraph "Metrics & Time-Series"
        Prometheus["Prometheus<br/>pab1it0/prometheus-mcp-server<br/>Python, Cloud"]
        VictoriaMetrics["VictoriaMetrics<br/>VictoriaMetrics-Community/mcp-victoriametrics<br/>Go, Local"]
    end
    
    subgraph "Unified Observability"
        Grafana["Grafana<br/>grafana/mcp-grafana<br/>Python, Local/Cloud"]
        Loki["Grafana Loki<br/>tumf/grafana-loki-mcp<br/>Python, Local"]
        Logfire["Logfire<br/>pydantic/logfire-mcp<br/>Python, Cloud"]
    end
    
    subgraph "System Monitoring"
        MCPMonitor["mcp-monitor<br/>seekrays/mcp-monitor<br/>Go, Local"]
        SpeedTest["internet-speed-test<br/>inventer-dev/mcp-internet-speed-test<br/>Python, Cloud"]
    end
    
    subgraph "Infrastructure Monitoring"
        Metoro["Metoro<br/>metoro-io/metoro-mcp-server<br/>Go, Cloud"]
    end
    
    AIModels["AI Models<br/>Claude, GPT-4, etc."]
    
    AIModels -->|Query errors<br/>Review stack traces| Sentry
    AIModels -->|Analyze crashes<br/>RUM data| Raygun
    AIModels -->|PromQL queries<br/>Metric analysis| Prometheus
    AIModels -->|Query metrics<br/>Debug time-series| VictoriaMetrics
    AIModels -->|Search dashboards<br/>Investigate incidents| Grafana
    AIModels -->|Query logs<br/>LogQL searches| Loki
    AIModels -->|Trace analysis<br/>OpenTelemetry data| Logfire
    AIModels -->|System metrics<br/>CPU, memory, disk| MCPMonitor
    AIModels -->|Network diagnostics<br/>Latency, bandwidth| SpeedTest
    AIModels -->|K8s monitoring<br/>Container metrics| Metoro
    
    style Sentry fill:#f9f9f9
    style Grafana fill:#f9f9f9
    style Logfire fill:#f9f9f9
    style Metoro fill:#f9f9f9
```

**Sources:** [README.md:465-479]()

### Error Tracking & Application Performance Monitoring (APM)

These servers integrate with error tracking and APM platforms that capture application exceptions, crashes, and performance issues:

| Server | Platform | Language | Transport | Key Capabilities |
|--------|----------|----------|-----------|------------------|
| `@modelcontextprotocol/server-sentry` | Sentry.io | Python | Cloud | Error tracking, stack traces, performance monitoring, issue management |
| `@MindscapeHQ/server-raygun` | Raygun | TypeScript | Cloud | Crash reporting, real user monitoring (RUM), error grouping |

**Error Tracking Pattern**: AI models query recent errors, analyze stack traces, correlate issues across deployments, and suggest fixes based on error patterns.

### Metrics & Time-Series Databases

Servers that provide access to metrics storage and time-series data:

| Server | Platform | Language | Transport | Key Capabilities |
|--------|----------|----------|-----------|------------------|
| `pab1it0/prometheus-mcp-server` | Prometheus | Python | Cloud | PromQL queries, metric analysis, alerting rules |
| `VictoriaMetrics-Community/mcp-victoriametrics` | VictoriaMetrics | Go | Local | Time-series queries, metric ingestion, log analysis |

**Metrics Query Pattern**: AI models construct PromQL queries, analyze metric trends, identify anomalies, and correlate metrics across services.

### Unified Observability Platforms

Full-featured observability solutions combining metrics, logs, and traces:

| Server | Platform | Language | Transport | Key Capabilities |
|--------|----------|----------|-----------|------------------|
| `grafana/mcp-grafana` | Grafana | Python | Local/Cloud | Dashboard search, incident investigation, data source queries |
| `tumf/grafana-loki-mcp` | Grafana Loki | Python | Local | Log querying, LogQL searches, log aggregation |
| `pydantic/logfire-mcp` | Logfire | Python | Cloud | OpenTelemetry traces, distributed tracing, performance metrics |

**Observability Pattern**: AI models search dashboards, query logs with structured queries, analyze traces for latency issues, and investigate incidents across multiple data sources.

### System & Infrastructure Monitoring

Local system monitoring and network diagnostics:

| Server | Tool | Language | Transport | Key Capabilities |
|--------|------|----------|-----------|------------------|
| `seekrays/mcp-monitor` | System Metrics | Go | Local | CPU, memory, disk, network, process monitoring |
| `inventer-dev/mcp-internet-speed-test` | Speed Testing | Python | Cloud | Bandwidth testing, latency measurement, CDN detection |
| `metoro-io/metoro-mcp-server` | Metoro | Go | Cloud | Kubernetes monitoring, container metrics, cluster health |

**System Monitoring Pattern**: AI models query real-time system metrics, diagnose performance bottlenecks, analyze resource utilization, and recommend optimizations.

**Sources:** [README.md:465-479]()

## Integration Architecture

### Data Flow: Monitoring Platform to AI Model

```mermaid
sequenceDiagram
    participant AI as "AI Model<br/>(Claude, GPT-4)"
    participant MCP as "MCP Server<br/>(grafana/mcp-grafana)"
    participant API as "Platform API<br/>(Grafana REST API)"
    participant Backend as "Data Backend<br/>(Prometheus, Loki)"
    
    Note over AI,Backend: Query Dashboard Data
    AI->>MCP: search_dashboards(query="error rate")
    MCP->>API: GET /api/search?type=dash-db
    API->>Backend: Query dashboard metadata
    Backend-->>API: Dashboard list
    API-->>MCP: JSON response
    MCP-->>AI: Dashboard summaries
    
    Note over AI,Backend: Investigate Metrics
    AI->>MCP: query_datasource(datasource_uid, query)
    MCP->>API: POST /api/ds/query
    API->>Backend: Execute PromQL query
    Backend-->>API: Time-series data
    API-->>MCP: Metric results
    MCP-->>AI: Formatted metrics
    
    Note over AI,Backend: Analyze Logs
    AI->>MCP: query_logs(logql_query)
    MCP->>API: POST /loki/api/v1/query
    API->>Backend: Execute LogQL
    Backend-->>API: Log entries
    API-->>MCP: Log results
    MCP-->>AI: Structured logs
    
    Note over AI,Backend: Root Cause Analysis
    AI->>AI: Correlate metrics + logs
    AI->>AI: Identify patterns
    AI->>AI: Generate hypothesis
```

**Sources:** [README.md:472-473]()

### Monitoring Server Implementation Patterns

```mermaid
graph LR
    subgraph "Transport Layer"
        Stdio["stdio<br/>Local process"]
        SSE["SSE/HTTP<br/>Remote access"]
    end
    
    subgraph "MCP Server Core"
        Tools["Tools<br/>Query operations<br/>Search functions"]
        Resources["Resources<br/>Dashboard configs<br/>Alert rules"]
        Auth["Authentication<br/>API keys<br/>OAuth tokens"]
    end
    
    subgraph "Platform Integration"
        RestAPI["REST API Client<br/>HTTP requests<br/>JSON parsing"]
        QueryEngine["Query Builder<br/>PromQL/LogQL<br/>Query DSL"]
        DataFormatter["Data Formatter<br/>JSON to text<br/>Metric summaries"]
    end
    
    subgraph "Monitoring Platforms"
        ErrorTracking["Error Tracking<br/>Sentry, Raygun"]
        MetricsDB["Metrics DB<br/>Prometheus, VictoriaMetrics"]
        Observability["Observability<br/>Grafana, Logfire"]
    end
    
    Stdio --> Tools
    SSE --> Tools
    Tools --> Auth
    Auth --> RestAPI
    Tools --> Resources
    Resources --> QueryEngine
    RestAPI --> DataFormatter
    QueryEngine --> DataFormatter
    DataFormatter --> ErrorTracking
    DataFormatter --> MetricsDB
    DataFormatter --> Observability
    
    style Tools fill:#f9f9f9
    style RestAPI fill:#f9f9f9
    style DataFormatter fill:#f9f9f9
```

**Common Implementation Components:**

1. **Authentication Layer**: API key validation, OAuth token management, credential rotation
2. **Query Interface**: Platform-specific query language builders (PromQL, LogQL, custom DSLs)
3. **Data Transformation**: Convert platform-specific formats to AI-friendly text or structured JSON
4. **Rate Limiting**: Handle API quotas, implement backoff strategies
5. **Error Handling**: Graceful degradation, retry logic, timeout management

**Sources:** [README.md:465-479]()

## Key Monitoring Capabilities

### Error Analysis & Debugging

**Sentry Integration** (`@modelcontextprotocol/server-sentry`):
- Query recent errors by project, environment, or time range
- Retrieve full stack traces with source context
- Analyze error frequency and trends
- Access breadcrumb trails (user actions leading to errors)
- Review performance transaction data

**Typical AI Workflow**:
1. Query errors in production environment from last 24 hours
2. Analyze stack traces to identify root cause
3. Correlate errors with deployment events
4. Suggest code fixes based on error patterns

**Raygun Integration** (`@MindscapeHQ/server-raygun`):
- Crash reporting with detailed device/browser information
- Real User Monitoring (RUM) data access
- Error grouping and deduplication
- User-affected counts and impact analysis

### Metrics Query & Analysis

**Prometheus Integration** (`pab1it0/prometheus-mcp-server`):
- Execute PromQL queries against Prometheus API
- Retrieve instant vector and range vector queries
- Access alerting rule configurations
- Query label metadata and series data

**Example Query Pattern**:
```
rate(http_requests_total{status="500"}[5m])
```
AI models construct these queries to identify error rate spikes.

**VictoriaMetrics Integration** (`VictoriaMetrics-Community/mcp-victoriametrics`):
- Query time-series metrics with MetricsQL
- Access VictoriaLogs for log analysis
- Retrieve metric metadata and cardinality info
- Debug time-series issues and data gaps

### Log Investigation

**Grafana Loki Integration** (`tumf/grafana-loki-mcp`):
- Execute LogQL queries for log searching
- Filter logs by labels (service, environment, level)
- Extract structured fields from logs
- Aggregate log metrics

**Example LogQL Query**:
```
{service="api"} |= "error" | json | status_code >= 500
```

**Logfire Integration** (`pydantic/logfire-mcp`):
- Access OpenTelemetry traces and spans
- Query distributed traces by trace ID
- Analyze span durations and dependencies
- Review structured log events with trace context

### System Metrics Monitoring

**mcp-monitor** (`seekrays/mcp-monitor`):
Exposes real-time system metrics through MCP:
- **CPU**: Usage percentage, load averages, core count
- **Memory**: Total, used, free, swap utilization
- **Disk**: Usage per partition, I/O statistics
- **Network**: Bytes sent/received, packet counts, interface status
- **Processes**: Running processes, resource consumption per process
- **Host**: Uptime, OS information, kernel version

**Network Diagnostics** (`inventer-dev/mcp-internet-speed-test`):
- Download/upload bandwidth measurement
- Latency and jitter analysis
- CDN server detection and geographic mapping
- Connection quality scoring

### Infrastructure Monitoring

**Metoro Kubernetes Integration** (`metoro-io/metoro-mcp-server`):
- Query Kubernetes cluster metrics
- Access pod and container performance data
- Review deployment and service health
- Analyze resource utilization across namespaces

**Sources:** [README.md:465-479]()

## Unified Observability with Grafana

The Grafana MCP server (`grafana/mcp-grafana`) provides comprehensive access to Grafana's observability features:

```mermaid
graph TB
    subgraph "AI Model Queries"
        SearchDB["Search Dashboards<br/>Find relevant visualizations"]
        QueryDS["Query Data Sources<br/>Execute metric queries"]
        GetIncidents["Get Incidents<br/>Active alerts and issues"]
        GetAnnotations["Get Annotations<br/>Deployment markers"]
    end
    
    subgraph "MCP Server Tools"
        ToolSearchDB["Tool: search_dashboards"]
        ToolQueryDS["Tool: query_datasource"]
        ToolGetInc["Tool: get_incidents"]
        ToolGetAnn["Tool: get_annotations"]
    end
    
    subgraph "Grafana API Endpoints"
        APISearch["/api/search"]
        APIQuery["/api/ds/query"]
        APIAlerts["/api/alerting/alerts"]
        APIAnnotations["/api/annotations"]
    end
    
    subgraph "Data Sources"
        Prometheus["Prometheus<br/>Metrics"]
        Loki["Loki<br/>Logs"]
        Tempo["Tempo<br/>Traces"]
        CloudWatch["CloudWatch<br/>AWS metrics"]
    end
    
    SearchDB --> ToolSearchDB --> APISearch
    QueryDS --> ToolQueryDS --> APIQuery
    GetIncidents --> ToolGetInc --> APIAlerts
    GetAnnotations --> ToolGetAnn --> APIAnnotations
    
    APIQuery --> Prometheus
    APIQuery --> Loki
    APIQuery --> Tempo
    APIQuery --> CloudWatch
    
    style ToolSearchDB fill:#f9f9f9
    style ToolQueryDS fill:#f9f9f9
    style APIQuery fill:#f9f9f9
```

**Key Grafana Server Capabilities:**

1. **Dashboard Discovery**: Search dashboards by name, tags, or folder
2. **Multi-Source Queries**: Query any configured data source (Prometheus, Loki, etc.)
3. **Incident Investigation**: Access active alerts, alert history, and incident timelines
4. **Deployment Correlation**: Retrieve annotations to correlate metrics with deployments
5. **Flexible Authentication**: Support for API keys, service accounts, OAuth

**Sources:** [README.md:472-473]()

## OpenTelemetry Integration

**Logfire MCP Server** (`pydantic/logfire-mcp`) provides native OpenTelemetry support:

```mermaid
graph LR
    subgraph "Application Instrumentation"
        AppCode["Application Code"]
        OTelSDK["OpenTelemetry SDK"]
    end
    
    subgraph "Logfire Platform"
        Collector["OTel Collector"]
        TraceStore["Trace Storage"]
        MetricStore["Metric Storage"]
        LogStore["Log Storage"]
    end
    
    subgraph "MCP Server Access"
        MCPLogfire["pydantic/logfire-mcp"]
        QueryTraces["Query Traces"]
        QueryMetrics["Query Metrics"]
        QueryLogs["Query Logs"]
    end
    
    subgraph "AI Analysis"
        AIModel["AI Model"]
        TraceAnalysis["Trace Analysis<br/>Latency patterns<br/>Dependency graphs"]
        MetricAnalysis["Metric Analysis<br/>Performance trends<br/>Error rates"]
        LogAnalysis["Log Analysis<br/>Error correlation<br/>Context enrichment"]
    end
    
    AppCode --> OTelSDK
    OTelSDK -->|OTLP| Collector
    Collector --> TraceStore
    Collector --> MetricStore
    Collector --> LogStore
    
    TraceStore --> MCPLogfire
    MetricStore --> MCPLogfire
    LogStore --> MCPLogfire
    
    MCPLogfire --> QueryTraces --> AIModel
    MCPLogfire --> QueryMetrics --> AIModel
    MCPLogfire --> QueryLogs --> AIModel
    
    AIModel --> TraceAnalysis
    AIModel --> MetricAnalysis
    AIModel --> LogAnalysis
    
    style MCPLogfire fill:#f9f9f9
    style AIModel fill:#f9f9f9
```

**OpenTelemetry Data Access:**
- **Traces**: Distributed traces with span details, service dependencies, latency breakdowns
- **Metrics**: Counter, gauge, histogram metrics with dimensional labels
- **Logs**: Structured logs with trace correlation and span context

**Sources:** [README.md:474-475]()

## Common Use Cases

### 1. Production Incident Investigation

**Scenario**: Application experiencing increased error rates

**AI-Driven Investigation Flow**:
```mermaid
graph TB
    Start["Incident Alert<br/>Error rate spike detected"]
    
    QueryErrors["Query Sentry<br/>Get recent errors in prod"]
    AnalyzeStack["Analyze Stack Traces<br/>Identify common patterns"]
    CheckMetrics["Query Prometheus<br/>Check service metrics"]
    ReviewLogs["Query Loki<br/>Search error logs"]
    CorrelateDeployment["Check Grafana Annotations<br/>Recent deployments?"]
    
    Hypothesis["Generate Hypothesis<br/>Root cause identified"]
    Recommendation["Provide Recommendations<br/>Rollback, hotfix, or config change"]
    
    Start --> QueryErrors
    QueryErrors --> AnalyzeStack
    AnalyzeStack --> CheckMetrics
    CheckMetrics --> ReviewLogs
    ReviewLogs --> CorrelateDeployment
    CorrelateDeployment --> Hypothesis
    Hypothesis --> Recommendation
    
    style Start fill:#f9f9f9
    style Hypothesis fill:#f9f9f9
    style Recommendation fill:#f9f9f9
```

### 2. Performance Optimization

**Scenario**: Identifying slow API endpoints

**AI Analysis Pattern**:
1. Query Grafana for response time percentiles (p50, p95, p99)
2. Analyze Logfire traces to identify slow spans
3. Correlate with resource metrics (CPU, memory) from mcp-monitor
4. Identify database query bottlenecks from Prometheus metrics
5. Generate optimization recommendations

### 3. System Health Monitoring

**Scenario**: Proactive monitoring of system resources

**Real-Time Metrics Access**:
- Query `mcp-monitor` for current CPU/memory utilization
- Check disk space across all partitions
- Monitor network throughput and latency
- Review process-level resource consumption
- Alert on threshold violations

### 4. Network Diagnostics

**Scenario**: Troubleshooting connectivity issues

**Network Analysis Flow**:
1. Execute speed test via `internet-speed-test` server
2. Measure bandwidth (download/upload)
3. Analyze latency and jitter
4. Identify CDN server location and routing
5. Compare against baseline metrics
6. Diagnose network degradation or ISP issues

**Sources:** [README.md:465-479]()

## Code Quality Monitoring

The `lucidity-mcp` server (`hyperb1iss/lucidity-mcp`) provides specialized code quality analysis:

**Analysis Dimensions**:
1. **Code Complexity**: Cyclomatic complexity, nesting depth
2. **Security Vulnerabilities**: Common security antipatterns
3. **Performance Issues**: Inefficient algorithms, resource leaks
4. **Maintainability**: Code smells, duplication
5. **Documentation**: Missing docstrings, unclear naming
6. **Testing**: Test coverage gaps, missing assertions
7. **Error Handling**: Missing try-catch blocks, unhandled exceptions
8. **Dependency Management**: Outdated packages, security advisories
9. **Best Practices**: Language-specific conventions
10. **Architecture**: Coupling, cohesion, design patterns

**Integration Pattern**: AI models submit code snippets for analysis and receive structured feedback across all 10 dimensions.

**Sources:** [README.md:476-477]()

## Security Considerations

### Authentication & Authorization

All monitoring MCP servers require secure credential management:

1. **API Key Storage**: Environment variables or secure vaults
2. **OAuth Flow**: For platforms supporting OAuth (Grafana Cloud, Sentry)
3. **Service Account Tokens**: Dedicated bot accounts with minimal permissions
4. **Credential Rotation**: Regular key updates and revocation

### Data Access Controls

Monitoring servers expose sensitive operational data:

1. **Read-Only Access**: Most servers provide read-only access by default
2. **Scoped Permissions**: Limit access to specific projects or environments
3. **Data Filtering**: Sanitize sensitive information in logs and traces
4. **Audit Logging**: Track all MCP queries for compliance

### Rate Limiting

API quota management to prevent abuse:

1. **Request Throttling**: Respect platform API rate limits
2. **Exponential Backoff**: Retry logic for failed requests
3. **Query Optimization**: Efficient queries to minimize API calls
4. **Caching**: Cache frequently accessed data (dashboards, metadata)

**Sources:** [README.md:465-479]()

## Deployment Patterns

### Local Monitoring (stdio Transport)

```mermaid
graph LR
    subgraph "Local Environment"
        Claude["Claude Desktop"]
        MCPMonitor["mcp-monitor<br/>Go binary"]
        GrafanaLoki["grafana-loki-mcp<br/>Python"]
    end
    
    subgraph "Local Services"
        SystemMetrics["System Metrics<br/>CPU, RAM, Disk"]
        GrafanaAPI["Grafana API<br/>localhost:3000"]
    end
    
    Claude -->|stdio| MCPMonitor
    Claude -->|stdio| GrafanaLoki
    
    MCPMonitor --> SystemMetrics
    GrafanaLoki --> GrafanaAPI
    
    style MCPMonitor fill:#f9f9f9
    style GrafanaLoki fill:#f9f9f9
```

**Local Deployment Use Cases**:
- Development environment monitoring
- Personal system resource tracking
- Local Grafana instance queries
- Localhost service debugging

### Cloud Monitoring (SSE/HTTP Transport)

```mermaid
graph TB
    subgraph "AI Clients"
        ClaudeDesktop["Claude Desktop"]
        WebClient["Web Client"]
    end
    
    subgraph "MCP Gateway"
        Gateway["MCP SSE Gateway"]
    end
    
    subgraph "Cloud MCP Servers"
        Sentry["server-sentry<br/>Python"]
        Prometheus["prometheus-mcp<br/>Python"]
        Logfire["logfire-mcp<br/>Python"]
    end
    
    subgraph "Cloud Platforms"
        SentryIO["Sentry.io"]
        PrometheusCloud["Prometheus Cloud"]
        LogfireAPI["Logfire API"]
    end
    
    ClaudeDesktop -->|HTTPS| Gateway
    WebClient -->|HTTPS| Gateway
    
    Gateway -->|SSE| Sentry
    Gateway -->|SSE| Prometheus
    Gateway -->|SSE| Logfire
    
    Sentry --> SentryIO
    Prometheus --> PrometheusCloud
    Logfire --> LogfireAPI
    
    style Gateway fill:#f9f9f9
    style Sentry fill:#f9f9f9
```

**Cloud Deployment Benefits**:
- Centralized monitoring for distributed teams
- Production environment access
- Multi-tenant support
- Scalable query processing

**Sources:** [README.md:465-479]()

## Monitoring Server Comparison

| Feature | Sentry | Grafana | Logfire | mcp-monitor | VictoriaMetrics |
|---------|--------|---------|---------|-------------|-----------------|
| **Primary Focus** | Error tracking | Unified observability | Traces & metrics | System metrics | Time-series DB |
| **Data Types** | Errors, transactions | Metrics, logs, traces | OTEL spans, logs | CPU, RAM, disk | Metrics, logs |
| **Query Language** | Filter API | PromQL, LogQL | Custom API | Native getters | MetricsQL |
| **Transport** | Cloud | Local/Cloud | Cloud | Local | Local |
| **Language** | Python | Python | Python | Go | Go |
| **Use Case** | Debugging crashes | Dashboard investigations | Trace analysis | Resource monitoring | Metric queries |
| **Authentication** | API token | API key/OAuth | API key | None (local) | API auth |

**Sources:** [README.md:465-479]()

## Future Extensions

Potential enhancements to monitoring MCP servers:

1. **Automated Alerting**: Configure alert rules via MCP tools
2. **Dashboard Creation**: Generate Grafana dashboards from AI descriptions
3. **Anomaly Detection**: ML-based anomaly detection in metric streams
4. **Synthetic Monitoring**: Trigger synthetic tests and monitor results
5. **Cost Analysis**: Track cloud monitoring costs and optimize queries
6. **Compliance Reporting**: Generate SOC2/HIPAA compliance reports from logs
7. **Multi-Platform Correlation**: Unified querying across multiple platforms
8. **Predictive Analytics**: Forecast resource utilization and capacity planning

**Sources:** [README.md:465-479]()

---

