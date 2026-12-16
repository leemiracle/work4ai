<!-- source: DeepWiki mcp.deepwiki.com · repo apache/flink · page 8 REST API and Web Interface · fetched 2026-11-19 -->

# REST API and Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/_custom.scss](docs/assets/_custom.scss)
- [docs/layouts/shortcodes/generated/rest_v1_dispatcher.html](docs/layouts/shortcodes/generated/rest_v1_dispatcher.html)
- [docs/layouts/shortcodes/generated/rest_v1_sql_gateway.html](docs/layouts/shortcodes/generated/rest_v1_sql_gateway.html)
- [docs/layouts/shortcodes/generated/rest_v2_sql_gateway.html](docs/layouts/shortcodes/generated/rest_v2_sql_gateway.html)
- [docs/layouts/shortcodes/generated/rest_v3_sql_gateway.html](docs/layouts/shortcodes/generated/rest_v3_sql_gateway.html)
- [docs/static/generated/rest_v1_dispatcher.yml](docs/static/generated/rest_v1_dispatcher.yml)
- [docs/static/generated/rest_v1_sql_gateway.yml](docs/static/generated/rest_v1_sql_gateway.yml)
- [docs/static/generated/rest_v2_sql_gateway.yml](docs/static/generated/rest_v2_sql_gateway.yml)
- [docs/static/generated/rest_v3_sql_gateway.yml](docs/static/generated/rest_v3_sql_gateway.yml)
- [docs/static/generated/rest_v4_sql_gateway.yml](docs/static/generated/rest_v4_sql_gateway.yml)
- [flink-runtime-web/README.md](flink-runtime-web/README.md)
- [flink-runtime-web/pom.xml](flink-runtime-web/pom.xml)
- [flink-runtime-web/src/main/resources/META-INF/NOTICE](flink-runtime-web/src/main/resources/META-INF/NOTICE)
- [flink-runtime-web/src/test/java/org/apache/flink/runtime/rest/compatibility/RuntimeRestAPIStabilityTest.java](flink-runtime-web/src/test/java/org/apache/flink/runtime/rest/compatibility/RuntimeRestAPIStabilityTest.java)
- [flink-runtime-web/src/test/resources/rest_api_v1.snapshot](flink-runtime-web/src/test/resources/rest_api_v1.snapshot)
- [flink-runtime-web/web-dashboard/.eslintrc.js](flink-runtime-web/web-dashboard/.eslintrc.js)
- [flink-runtime-web/web-dashboard/.prettierignore](flink-runtime-web/web-dashboard/.prettierignore)
- [flink-runtime-web/web-dashboard/.stylelintignore](flink-runtime-web/web-dashboard/.stylelintignore)
- [flink-runtime-web/web-dashboard/.stylelintrc.js](flink-runtime-web/web-dashboard/.stylelintrc.js)
- [flink-runtime-web/web-dashboard/angular.json](flink-runtime-web/web-dashboard/angular.json)
- [flink-runtime-web/web-dashboard/dev/generate_notice.sh](flink-runtime-web/web-dashboard/dev/generate_notice.sh)
- [flink-runtime-web/web-dashboard/dev/notice-template](flink-runtime-web/web-dashboard/dev/notice-template)
- [flink-runtime-web/web-dashboard/package-lock.json](flink-runtime-web/web-dashboard/package-lock.json)
- [flink-runtime-web/web-dashboard/package.json](flink-runtime-web/web-dashboard/package.json)
- [flink-runtime-web/web-dashboard/src/app/app.component.html](flink-runtime-web/web-dashboard/src/app/app.component.html)
- [flink-runtime-web/web-dashboard/src/app/app.component.ts](flink-runtime-web/web-dashboard/src/app/app.component.ts)
- [flink-runtime-web/web-dashboard/src/app/app.interceptor.ts](flink-runtime-web/web-dashboard/src/app/app.interceptor.ts)
- [flink-runtime-web/web-dashboard/src/app/interfaces/overview.ts](flink-runtime-web/web-dashboard/src/app/interfaces/overview.ts)
- [flink-runtime-web/web-dashboard/src/app/pages/job-manager/configuration/job-manager-configuration.component.ts](flink-runtime-web/web-dashboard/src/app/pages/job-manager/configuration/job-manager-configuration.component.ts)
- [flink-runtime-web/web-dashboard/src/app/pages/job/job.component.ts](flink-runtime-web/web-dashboard/src/app/pages/job/job.component.ts)
- [flink-runtime-web/web-dashboard/src/app/pages/job/modules/completed-job/cluster-config.guard.ts](flink-runtime-web/web-dashboard/src/app/pages/job/modules/completed-job/cluster-config.guard.ts)
- [flink-runtime-web/web-dashboard/src/app/pages/job/overview/drawer/job-overview-drawer.component.ts](flink-runtime-web/web-dashboard/src/app/pages/job/overview/drawer/job-overview-drawer.component.ts)
- [flink-runtime-web/web-dashboard/src/app/pages/overview/overview.component.html](flink-runtime-web/web-dashboard/src/app/pages/overview/overview.component.html)
- [flink-runtime-web/web-dashboard/src/app/pages/overview/overview.component.ts](flink-runtime-web/web-dashboard/src/app/pages/overview/overview.component.ts)
- [flink-runtime-web/web-dashboard/src/app/pages/overview/statistic/overview-statistic.component.html](flink-runtime-web/web-dashboard/src/app/pages/overview/statistic/overview-statistic.component.html)
- [flink-runtime-web/web-dashboard/src/app/pages/overview/statistic/overview-statistic.component.less](flink-runtime-web/web-dashboard/src/app/pages/overview/statistic/overview-statistic.component.less)
- [flink-runtime-web/web-dashboard/src/app/pages/overview/statistic/overview-statistic.component.ts](flink-runtime-web/web-dashboard/src/app/pages/overview/statistic/overview-statistic.component.ts)
- [flink-runtime-web/web-dashboard/src/app/pages/submit/submit.component.ts](flink-runtime-web/web-dashboard/src/app/pages/submit/submit.component.ts)
- [flink-runtime-web/web-dashboard/src/app/services/status.service.ts](flink-runtime-web/web-dashboard/src/app/services/status.service.ts)
- [flink-runtime-web/web-dashboard/src/main.ts](flink-runtime-web/web-dashboard/src/main.ts)
- [flink-runtime-web/web-dashboard/tsconfig.json](flink-runtime-web/web-dashboard/tsconfig.json)
- [flink-runtime/src/main/java/org/apache/flink/runtime/rest/handler/cluster/JobManagerEnvironmentHandler.java](flink-runtime/src/main/java/org/apache/flink/runtime/rest/handler/cluster/JobManagerEnvironmentHandler.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/rest/handler/job/JobManagerJobEnvironmentHandler.java](flink-runtime/src/main/java/org/apache/flink/runtime/rest/handler/job/JobManagerJobEnvironmentHandler.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/rest/handler/job/rescales/JobRescalesHistoryHandler.java](flink-runtime/src/main/java/org/apache/flink/runtime/rest/handler/job/rescales/JobRescalesHistoryHandler.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/rest/handler/job/rescales/JobRescalesOverviewHandler.java](flink-runtime/src/main/java/org/apache/flink/runtime/rest/handler/job/rescales/JobRescalesOverviewHandler.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/rest/handler/job/rescales/JobRescalesSummaryHandler.java](flink-runtime/src/main/java/org/apache/flink/runtime/rest/handler/job/rescales/JobRescalesSummaryHandler.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/rest/handler/job/rescales/RescalesUnavailableException.java](flink-runtime/src/main/java/org/apache/flink/runtime/rest/handler/job/rescales/RescalesUnavailableException.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/rest/messages/EnvironmentInfo.java](flink-runtime/src/main/java/org/apache/flink/runtime/rest/messages/EnvironmentInfo.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/rest/messages/JobManagerEnvironmentHeaders.java](flink-runtime/src/main/java/org/apache/flink/runtime/rest/messages/JobManagerEnvironmentHeaders.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/rest/messages/job/JobManagerJobEnvironmentHeaders.java](flink-runtime/src/main/java/org/apache/flink/runtime/rest/messages/job/JobManagerJobEnvironmentHeaders.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/rest/messages/job/rescales/JobRescalesSummary.java](flink-runtime/src/main/java/org/apache/flink/runtime/rest/messages/job/rescales/JobRescalesSummary.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/rest/messages/job/rescales/JobRescalesSummaryHeaders.java](flink-runtime/src/main/java/org/apache/flink/runtime/rest/messages/job/rescales/JobRescalesSummaryHeaders.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/webmonitor/WebMonitorEndpoint.java](flink-runtime/src/main/java/org/apache/flink/runtime/webmonitor/WebMonitorEndpoint.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/rest/compatibility/Compatibility.java](flink-runtime/src/test/java/org/apache/flink/runtime/rest/compatibility/Compatibility.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/rest/compatibility/CompatibilityCheckResult.java](flink-runtime/src/test/java/org/apache/flink/runtime/rest/compatibility/CompatibilityCheckResult.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/rest/compatibility/CompatibilityRoutine.java](flink-runtime/src/test/java/org/apache/flink/runtime/rest/compatibility/CompatibilityRoutine.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/rest/compatibility/CompatibilityRoutines.java](flink-runtime/src/test/java/org/apache/flink/runtime/rest/compatibility/CompatibilityRoutines.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/rest/compatibility/RestAPIStabilityTestUtils.java](flink-runtime/src/test/java/org/apache/flink/runtime/rest/compatibility/RestAPIStabilityTestUtils.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/rest/handler/job/rescales/JobRescalesSummaryHandlerTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/rest/handler/job/rescales/JobRescalesSummaryHandlerTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/rest/messages/EnvironmentInfoTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/rest/messages/EnvironmentInfoTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/rest/util/DocumentingDispatcherRestEndpoint.java](flink-runtime/src/test/java/org/apache/flink/runtime/rest/util/DocumentingDispatcherRestEndpoint.java)
- [flink-table/flink-sql-gateway/src/main/java/org/apache/flink/table/gateway/rest/handler/materializedtable/RefreshMaterializedTableHandler.java](flink-table/flink-sql-gateway/src/main/java/org/apache/flink/table/gateway/rest/handler/materializedtable/RefreshMaterializedTableHandler.java)
- [flink-table/flink-sql-gateway/src/main/java/org/apache/flink/table/gateway/rest/header/materializedtable/RefreshMaterializedTableHeaders.java](flink-table/flink-sql-gateway/src/main/java/org/apache/flink/table/gateway/rest/header/materializedtable/RefreshMaterializedTableHeaders.java)
- [flink-table/flink-sql-gateway/src/main/java/org/apache/flink/table/gateway/rest/header/operation/AbstractOperationHeaders.java](flink-table/flink-sql-gateway/src/main/java/org/apache/flink/table/gateway/rest/header/operation/AbstractOperationHeaders.java)
- [flink-table/flink-sql-gateway/src/main/java/org/apache/flink/table/gateway/rest/header/statement/ExecuteStatementHeaders.java](flink-table/flink-sql-gateway/src/main/java/org/apache/flink/table/gateway/rest/header/statement/ExecuteStatementHeaders.java)
- [flink-table/flink-sql-gateway/src/main/java/org/apache/flink/table/gateway/rest/message/materializedtable/MaterializedTableIdentifierPathParameter.java](flink-table/flink-sql-gateway/src/main/java/org/apache/flink/table/gateway/rest/message/materializedtable/MaterializedTableIdentifierPathParameter.java)
- [flink-table/flink-sql-gateway/src/main/java/org/apache/flink/table/gateway/rest/message/materializedtable/RefreshMaterializedTableParameters.java](flink-table/flink-sql-gateway/src/main/java/org/apache/flink/table/gateway/rest/message/materializedtable/RefreshMaterializedTableParameters.java)
- [flink-table/flink-sql-gateway/src/main/java/org/apache/flink/table/gateway/rest/message/materializedtable/RefreshMaterializedTableRequestBody.java](flink-table/flink-sql-gateway/src/main/java/org/apache/flink/table/gateway/rest/message/materializedtable/RefreshMaterializedTableRequestBody.java)
- [flink-table/flink-sql-gateway/src/main/java/org/apache/flink/table/gateway/rest/message/materializedtable/RefreshMaterializedTableResponseBody.java](flink-table/flink-sql-gateway/src/main/java/org/apache/flink/table/gateway/rest/message/materializedtable/RefreshMaterializedTableResponseBody.java)
- [flink-table/flink-sql-gateway/src/main/java/org/apache/flink/table/gateway/rest/message/statement/ExecuteStatementRequestBody.java](flink-table/flink-sql-gateway/src/main/java/org/apache/flink/table/gateway/rest/message/statement/ExecuteStatementRequestBody.java)
- [flink-table/flink-sql-gateway/src/main/java/org/apache/flink/table/gateway/rest/message/statement/ExecuteStatementResponseBody.java](flink-table/flink-sql-gateway/src/main/java/org/apache/flink/table/gateway/rest/message/statement/ExecuteStatementResponseBody.java)
- [flink-table/flink-sql-gateway/src/main/java/org/apache/flink/table/gateway/rest/message/statement/FetchResultsTokenPathParameter.java](flink-table/flink-sql-gateway/src/main/java/org/apache/flink/table/gateway/rest/message/statement/FetchResultsTokenPathParameter.java)
- [flink-table/flink-sql-gateway/src/test/java/org/apache/flink/table/gateway/rest/compatibility/SqlGatewayRestAPIStabilityTest.java](flink-table/flink-sql-gateway/src/test/java/org/apache/flink/table/gateway/rest/compatibility/SqlGatewayRestAPIStabilityTest.java)
- [flink-table/flink-sql-gateway/src/test/resources/sql_gateway_rest_api_v1.snapshot](flink-table/flink-sql-gateway/src/test/resources/sql_gateway_rest_api_v1.snapshot)

</details>



This document covers Flink's REST API and web interface systems, including the JobManager REST API, SQL Gateway REST API, and the web UI frontend. These interfaces provide external access to cluster management, job monitoring, and SQL execution capabilities. For information about the underlying job execution system, see [Job Execution System](#3). For details about metrics collection, see [Metrics and Monitoring](#9).

## Architecture Overview

Flink's REST API system consists of multiple REST endpoints serving different purposes, all built on a common foundation. The system provides both programmatic access through REST APIs and a web-based user interface.

### REST API System Architecture

```mermaid
graph TB
    subgraph "ClientLayer"
        WebUI["Web UI Frontend"]
        RESTClients["REST API Clients"]
        FlinkCLI["Flink CLI"]
    end
    
    subgraph "RESTEndpoints"
        WebMonitorEndpoint["WebMonitorEndpoint"]
        SqlGatewayRestEndpoint["SqlGatewayRestEndpoint"]
        RestServerEndpoint["RestServerEndpoint"]
    end
    
    subgraph "HandlerLayer"
        JobHandlers["Job Handlers<br/>JobDetailsHandler<br/>JobCancellationHandler"]
        ClusterHandlers["Cluster Handlers<br/>ClusterConfigHandler<br/>ShutdownHandler"]
        JarHandlers["Jar Handlers<br/>JarUploadHandler<br/>JarRunHandler"]
        SqlHandlers["SQL Handlers<br/>ExecuteStatementHandler<br/>FetchResultsHandler"]
    end
    
    subgraph "CoreServices"
        Dispatcher["Dispatcher"]
        JobManager["JobManager"]
        ResourceManager["ResourceManager"]
        SqlGateway["SQL Gateway"]
    end
    
    WebUI --> WebMonitorEndpoint
    RESTClients --> WebMonitorEndpoint
    RESTClients --> SqlGatewayRestEndpoint
    FlinkCLI --> WebMonitorEndpoint
    
    WebMonitorEndpoint --> RestServerEndpoint
    SqlGatewayRestEndpoint --> RestServerEndpoint
    
    WebMonitorEndpoint --> JobHandlers
    WebMonitorEndpoint --> ClusterHandlers
    WebMonitorEndpoint --> JarHandlers
    SqlGatewayRestEndpoint --> SqlHandlers
    
    JobHandlers --> Dispatcher
    ClusterHandlers --> JobManager
    JarHandlers --> Dispatcher
    SqlHandlers --> SqlGateway
    
    Dispatcher --> JobManager
    JobManager --> ResourceManager
```

Sources: [flink-runtime/src/main/java/org/apache/flink/runtime/webmonitor/WebMonitorEndpoint.java:37-106](), [docs/static/generated/rest_v1_dispatcher.yml:1-10]()

### Request Processing Flow

```mermaid
graph LR
    HTTPRequest["HTTP Request"]
    RestServerEndpoint["RestServerEndpoint"]
    MessageHeaders["MessageHeaders"]
    RestHandler["AbstractRestHandler"]
    Gateway["Gateway"]
    Response["HTTP Response"]
    
    HTTPRequest --> RestServerEndpoint
    RestServerEndpoint --> MessageHeaders
    MessageHeaders --> RestHandler
    RestHandler --> Gateway
    Gateway --> RestHandler
    RestHandler --> Response
```

Sources: [flink-runtime/src/main/java/org/apache/flink/runtime/rest/RestServerEndpoint.java:34-34](), [flink-runtime/src/main/java/org/apache/flink/runtime/rest/handler/AbstractRestHandler.java:35-35]()

## Core REST API Endpoints

The main Flink REST API is served by `WebMonitorEndpoint` and provides comprehensive cluster and job management capabilities. For details, see [JobManager REST API](#8.1).

### Cluster and Application Management

The API manages both the cluster state and application-specific metadata.

| Endpoint | Method | Purpose |
|----------|---------|---------|
| `/cluster` | DELETE | Shuts down the cluster [docs/static/generated/rest_v1_dispatcher.yml:92-98]() |
| `/config` | GET | Returns the configuration of the WebUI [docs/static/generated/rest_v1_dispatcher.yml:99-109]() |
| `/applications/overview` | GET | Returns an overview over all applications [docs/static/generated/rest_v1_dispatcher.yml:11-21]() |
| `/applications/{applicationid}` | GET | Returns details of a specific application [docs/static/generated/rest_v1_dispatcher.yml:22-39]() |
| `/jars/upload` | POST | Uploads a jar to the cluster [docs/static/generated/rest_v1_dispatcher.yml:171-190]() |

Sources: [docs/static/generated/rest_v1_dispatcher.yml:11-190]()

## SQL Gateway REST API

The SQL Gateway provides a separate REST API for SQL-based interactions with Flink. It supports multiple API versions (v1, v2, v3) to maintain backward compatibility and introduce new features like Materialized Table management. For details, see [SQL Gateway REST API](#8.2).

### Statement Execution Pattern

SQL statement execution follows an asynchronous lifecycle involving session handles and operation handles.

| Endpoint | Method | Purpose |
|----------|---------|---------|
| `/sessions` | POST | Opens a new SQL session [docs/static/generated/rest_v1_sql_gateway.yml:34-51]() |
| `/sessions/{session_handle}/statements` | POST | Execute a SQL statement [docs/static/generated/rest_v1_sql_gateway.yml:205-208]() |
| `/sessions/{session_handle}/operations/{operation_handle}/status` | GET | Get the status of an operation [docs/static/generated/rest_v1_sql_gateway.yml:181-204]() |
| `/sessions/{session_handle}/operations/{operation_handle}/result/{token}` | GET | Fetch results of an operation [docs/static/generated/rest_v1_sql_gateway.yml:150-180]() |
| `/sessions/{session_handle}/materialized-tables/{identifier}/refresh` | POST | Refresh a materialized table (v3+) [docs/static/generated/rest_v3_sql_gateway.yml:146-174]() |

Sources: [docs/static/generated/rest_v1_sql_gateway.yml:34-208](), [docs/static/generated/rest_v3_sql_gateway.yml:146-174]()

## Web UI Frontend

The Flink Web Dashboard is a modern single-page application built with Angular and Ant Design (`ng-zorro-antd`). It communicates with the `WebMonitorEndpoint` to visualize cluster health, job progress, and execution graphs.

### Technology Stack
- **Framework**: Angular ^20.1.3 [flink-runtime-web/web-dashboard/package.json:15-22]()
- **UI Components**: ng-zorro-antd ^20.1.0 [flink-runtime-web/web-dashboard/package.json:30-30]()
- **Visualization**: D3.js and AntV G2 [flink-runtime-web/web-dashboard/package.json:23-25]()
- **Editor**: Monaco Editor [flink-runtime-web/web-dashboard/package.json:29-29]()

### Frontend Communication
The frontend uses an `AppInterceptor` to handle global HTTP concerns, such as credential inclusion and automatic redirection on 3xx status codes [flink-runtime-web/web-dashboard/src/app/app.interceptor.ts:50-60](). It also provides unified error notification via `NzNotificationService`, ignoring specific non-critical errors like missing checkpoint configurations [flink-runtime-web/web-dashboard/src/app/app.interceptor.ts:43-70]().

Sources: [flink-runtime-web/web-dashboard/package.json:14-34](), [flink-runtime-web/web-dashboard/src/app/app.interceptor.ts:35-75]()

## OpenAPI Documentation Generation

Flink utilizes an automated system to ensure the REST API documentation stays in sync with the implementation. For details, see [OpenAPI Documentation Generation](#8.3).

### Generation Workflow

```mermaid
graph TB
    subgraph "CodeSpace"
        Headers["MessageHeaders Implementations"]
        RestEndpoint["DocumentingRestEndpoint"]
    end
    
    subgraph "GeneratorSpace"
        SpecGen["OpenApiSpecGenerator"]
        ModelContext["ModelConverterContext"]
    end
    
    subgraph "ArtifactSpace"
        YAML["OpenAPI YAML (rest_v1_dispatcher.yml)"]
        HTML["HTML Fragments"]
    end
    
    Headers --> SpecGen
    RestEndpoint --> SpecGen
    SpecGen --> ModelContext
    ModelContext --> YAML
    YAML --> HTML
```

The system ensures stability by comparing the generated API against stored snapshots like `rest_api_v1.snapshot` [flink-runtime-web/src/test/resources/rest_api_v1.snapshot:1-151](). This prevents accidental breaking changes to the external interface.

Sources: [flink-runtime-web/src/test/resources/rest_api_v1.snapshot:1-151](), [docs/layouts/shortcodes/generated/rest_v1_dispatcher.html:1-70]()

---

