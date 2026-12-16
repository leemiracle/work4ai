<!-- source: DeepWiki mcp.deepwiki.com · repo TheHive-Project/Cortex · page 11 Advanced Topics · fetched 2026-11-19 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/org/thp/cortex/controllers/AuthenticationCtrl.scala](app/org/thp/cortex/controllers/AuthenticationCtrl.scala)
- [app/org/thp/cortex/models/Worker.scala](app/org/thp/cortex/models/Worker.scala)
- [app/org/thp/cortex/services/AccessLogFilter.scala](app/org/thp/cortex/services/AccessLogFilter.scala)
- [app/org/thp/cortex/services/CustomWSAPI.scala](app/org/thp/cortex/services/CustomWSAPI.scala)
- [app/org/thp/cortex/services/DockerJobRunnerSrv.scala](app/org/thp/cortex/services/DockerJobRunnerSrv.scala)
- [app/org/thp/cortex/services/JobRunnerSrv.scala](app/org/thp/cortex/services/JobRunnerSrv.scala)
- [app/org/thp/cortex/services/WorkerSrv.scala](app/org/thp/cortex/services/WorkerSrv.scala)
- [app/org/thp/cortex/services/mappers/GroupUserMapper.scala](app/org/thp/cortex/services/mappers/GroupUserMapper.scala)
- [app/org/thp/cortex/services/mappers/MultiUserMapperSrv.scala](app/org/thp/cortex/services/mappers/MultiUserMapperSrv.scala)
- [app/org/thp/cortex/services/mappers/SimpleUserMapper.scala](app/org/thp/cortex/services/mappers/SimpleUserMapper.scala)
- [app/org/thp/cortex/services/mappers/UserMapper.scala](app/org/thp/cortex/services/mappers/UserMapper.scala)
- [app/org/thp/cortex/util/docker/DockerClient.scala](app/org/thp/cortex/util/docker/DockerClient.scala)
- [app/org/thp/cortex/util/docker/DockerLogsStringBuilder.scala](app/org/thp/cortex/util/docker/DockerLogsStringBuilder.scala)
- [conf/application.sample](conf/application.sample)
- [conf/reference.conf](conf/reference.conf)

</details>



This page covers advanced configuration, operational tuning, and customization capabilities of Cortex. Topics include database schema management, Elasticsearch optimization, network security configuration, audit streaming, and performance tuning. For basic setup and configuration, see [Getting Started](#2). For worker management and job execution details, see [Worker Management](#6) and [Job Execution System](#5).

## Database Migration System

Cortex uses Elasticsearch as its primary data store and implements a migration framework to handle schema evolution across versions. The system manages index creation, mapping updates, and data transformations automatically during application startup.

### Migration Framework Architecture

```mermaid
graph TB
    AppStart["Application Startup"]
    DBIndex["DBIndex Service"]
    CheckStatus["Check Index Status"]
    MigrationCheck{"Migration<br/>Required?"}
    ApplyMigration["Apply Migration"]
    CreateIndex["Create Index"]
    UpdateMapping["Update Mapping"]
    DataTransform["Transform Data"]
    Ready["System Ready"]
    
    AppStart --> DBIndex
    DBIndex --> CheckStatus
    CheckStatus --> MigrationCheck
    MigrationCheck -->|"Yes"| ApplyMigration
    MigrationCheck -->|"No"| Ready
    ApplyMigration --> CreateIndex
    ApplyMigration --> UpdateMapping
    ApplyMigration --> DataTransform
    CreateIndex --> Ready
    UpdateMapping --> Ready
    DataTransform --> Ready
```

**Sources:** [app/org/thp/cortex/controllers/AuthenticationCtrl.scala:31-32]()

### Index Structure

The system maintains several specialized indices in Elasticsearch:

| Index Type | Configuration Key | Purpose |
|------------|------------------|---------|
| Main Index | `search.index` | Stores all primary entities (jobs, workers, users, organizations) |
| DBList | `dblist.name` | Maintains database list metadata |
| Audit Trail | `audit.name` | Records all system operations for auditing |

The main index name defaults to `cortex` and should remain consistent across all Cortex instances in a deployment.

**Sources:** [conf/reference.conf:38-56](), [conf/reference.conf:92-94]()

### Migration Best Practices

- **Backup before upgrade**: Always backup Elasticsearch data before version upgrades
- **Test migrations**: Run migrations on a test instance first to identify potential issues
- **Monitor index status**: The system exposes index health through `DBIndex.getIndexStatus`
- **Avoid concurrent migrations**: Only one Cortex instance should perform migrations; others should wait

**Sources:** [app/org/thp/cortex/controllers/AuthenticationCtrl.scala:31-32]()

## Elasticsearch Configuration

Elasticsearch configuration is critical for Cortex performance and reliability. The system supports Elasticsearch 6.x and 7.x with comprehensive tuning options.

### Core Configuration Parameters

```mermaid
graph LR
    subgraph "Elasticsearch Connection"
        URI["search.uri<br/>Cluster Endpoint(s)"]
        Auth["search.user<br/>search.password"]
        SSL["search.keyStore<br/>search.trustStore"]
    end
    
    subgraph "Index Management"
        IndexName["search.index<br/>Index Name"]
        Shards["search.nbshards<br/>Shard Count"]
        Replicas["search.nbreplicas<br/>Replica Count"]
    end
    
    subgraph "Query Settings"
        KeepAlive["search.keepalive<br/>Scroll Duration"]
        PageSize["search.pagesize<br/>Results Per Page"]
        Settings["search.settings<br/>Custom Mappings"]
    end
```

**Sources:** [conf/application.sample:11-49](), [conf/reference.conf:37-56]()

### Cluster Configuration

For high-availability deployments, configure multiple Elasticsearch nodes:

```
search {
  uri = "http://es-node1:9200,http://es-node2:9200,http://es-node3:9200"
  nbshards = 5
  nbreplicas = 2
}
```

**Connection string format**: Join multiple endpoints with commas. The client will distribute requests across all nodes and handle failover automatically.

**Sources:** [conf/application.sample:16-17]()

### Shard and Replica Strategy

| Configuration | Default | Recommendation |
|--------------|---------|----------------|
| `nbshards` | 5 | 3-5 for small deployments, 10-20 for large |
| `nbreplicas` | 1 | 1 for single-node, 2+ for production clusters |

**Sharding considerations**:
- More shards improve write throughput but increase overhead
- Over-sharding small indices wastes resources
- Consider data volume and query patterns

**Replication considerations**:
- Replicas provide fault tolerance and read scalability
- Each replica doubles storage requirements
- Set replicas to 0 for development environments

**Sources:** [conf/application.sample:24-27](), [conf/reference.conf:47-50]()

### Advanced Mapping Settings

Custom Elasticsearch settings can be configured to handle specific data patterns:

```
search {
  settings {
    mapping.nested_fields.limit = 100
  }
}
```

The `nested_fields.limit` setting controls the maximum number of nested JSON fields in reports. Increase this if workers produce complex nested artifacts.

**Sources:** [conf/application.sample:29-32](), [conf/reference.conf:52-55]()

### Elasticsearch Authentication and SSL

For secured Elasticsearch clusters:

```
search {
  user = "cortex_user"
  password = "secure_password"
  
  keyStore {
    path = "/path/to/keystore.jks"
    type = "JKS"
    password = "keystore-password"
  }
  
  trustStore {
    path = "/path/to/truststore.jks"
    type = "JKS"
    password = "truststore-password"
  }
}
```

**Keystore types**: Both JKS (Java KeyStore) and PKCS12 formats are supported.

**Sources:** [conf/application.sample:34-48]()

### Scroll Configuration

Elasticsearch scroll API is used for paginated queries:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `keepalive` | 1 minute | How long scroll context remains active |
| `pagesize` | 50 | Number of results per page |

Increase `keepalive` for long-running exports. Increase `pagesize` for bulk operations but be mindful of memory usage.

**Sources:** [conf/application.sample:20-23](), [conf/reference.conf:43-46]()

## Proxy & SSL Configuration

Cortex supports comprehensive proxy and SSL/TLS configuration for outbound connections to worker catalogs, external APIs, and authentication providers.

### Proxy Configuration Architecture

```mermaid
graph TB
    subgraph "Cortex Instance"
        WorkerSrv["WorkerSrv"]
        CustomWSAPI["CustomWSAPI"]
        CatalogFetch["Catalog HTTP Fetch"]
        WorkerExec["Worker Execution"]
    end
    
    subgraph "Proxy Layer"
        ProxyConfig["play.ws.proxy<br/>Configuration"]
        ProxyServer["HTTP/HTTPS Proxy"]
    end
    
    subgraph "External Resources"
        Catalog["Worker Catalogs<br/>download.thehive-project.org"]
        APIs["External APIs<br/>VirusTotal, Shodan, etc"]
    end
    
    WorkerSrv --> CustomWSAPI
    CustomWSAPI --> ProxyConfig
    ProxyConfig --> ProxyServer
    ProxyServer --> Catalog
    
    WorkerExec --> ProxyServer
    ProxyServer --> APIs
```

**Sources:** [app/org/thp/cortex/services/CustomWSAPI.scala:21-33](), [app/org/thp/cortex/services/WorkerSrv.scala:36]()

### Global Proxy Configuration

Configure proxy for catalog downloads and SSO authentication:

```
play.ws.proxy {
  host = "proxy.example.com"
  port = 3128
  protocol = "http"
  user = "proxy_user"
  password = "proxy_password"
  nonProxyHosts = ["localhost", "127.0.0.1", "*.internal.domain"]
}
```

The `CustomWSAPI` class automatically applies proxy settings to all HTTP requests made by Cortex.

**Sources:** [conf/application.sample:216-220](), [app/org/thp/cortex/services/CustomWSAPI.scala:21-33]()

### Worker-Level Proxy Configuration

Individual workers can override proxy settings through their configuration:

```json
{
  "proxy_http": "http://worker-proxy:8080",
  "proxy_https": "https://worker-proxy:8443"
}
```

These settings are merged into the worker's input JSON during job execution, allowing analyzers to use different proxies based on their requirements.

**Sources:** [app/org/thp/cortex/services/JobRunnerSrv.scala:130-135]()

### Custom CA Certificates

#### Global SSL Configuration

For system-wide trust of custom certificate authorities:

```
ws.ssl {
  trustManager {
    stores = [
      { type = "PEM", path = "/etc/cortex/ca-certificates.crt" }
      { type = "JKS", path = "/etc/cortex/truststore.jks" }
    ]
  }
}
```

The deprecated `play.cert` parameter is still supported but should be replaced with the above configuration.

**Sources:** [app/org/thp/cortex/services/CustomWSAPI.scala:37-71]()

#### Worker-Level CA Certificates

Workers can specify custom CA certificates that will be available during job execution:

```json
{
  "cacerts": "-----BEGIN CERTIFICATE-----\nMIID...\n-----END CERTIFICATE-----"
}
```

The `JobRunnerSrv` writes this certificate to `/job/input/cacerts` and sets the `REQUESTS_CA_BUNDLE` environment variable for Python workers.

**Sources:** [app/org/thp/cortex/services/JobRunnerSrv.scala:142-145](), [app/org/thp/cortex/util/docker/DockerClient.scala:49-50]()

### SSL/TLS for Docker Registry

When using private Docker registries with custom certificates:

```
docker {
  tlsVerify = true
  certPath = "/home/cortex/.docker"
  registry {
    url = "https://registry.internal.com"
    user = "registry_user"
    password = "registry_password"
  }
}
```

The `certPath` should contain `ca.pem`, `cert.pem`, and `key.pem` files for mutual TLS authentication.

**Sources:** [conf/application.sample:224-232](), [app/org/thp/cortex/util/docker/DockerClient.scala:204-214]()

## Event Streaming & Auditing

Cortex provides real-time event streaming and comprehensive audit logging for monitoring system activity and maintaining compliance records.

### Event Stream Architecture

```mermaid
graph TB
    subgraph "Event Sources"
        JobCreation["Job Creation"]
        JobUpdate["Job Status Change"]
        WorkerChange["Worker Enable/Disable"]
        UserAction["User Management"]
        OrgChange["Organization Changes"]
    end
    
    subgraph "Stream Service"
        StreamFilter["StreamFilter"]
        LongPolling["Long-Polling Handler"]
        StreamCache["Stream Cache"]
    end
    
    subgraph "Audit Storage"
        AuditIndex["Elasticsearch<br/>audit index"]
    end
    
    subgraph "Clients"
        WebUI["Web UI<br/>Real-time Updates"]
        APIClient["API Clients<br/>Event Consumers"]
    end
    
    JobCreation --> StreamFilter
    JobUpdate --> StreamFilter
    WorkerChange --> StreamFilter
    UserAction --> StreamFilter
    OrgChange --> StreamFilter
    
    StreamFilter --> LongPolling
    LongPolling --> StreamCache
    
    StreamFilter --> AuditIndex
    
    StreamCache --> WebUI
    StreamCache --> APIClient
```

**Sources:** [conf/reference.conf:81-89]()

### Stream Configuration

Long-polling configuration controls how real-time updates are delivered:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `stream.longpolling.refresh` | 1 minute | Maximum wait time for new events |
| `stream.longpolling.cache` | 15 minutes | Stream session lifetime without requests |
| `stream.longpolling.nextItemMaxWait` | 500ms | Wait time for next event in batch |
| `stream.longpolling.globalMaxWait` | 1 second | Maximum total wait for batch |

**Tuning recommendations**:
- Increase `refresh` for low-activity environments to reduce polling overhead
- Decrease `nextItemMaxWait` for more responsive updates in high-activity environments
- Adjust `cache` based on client reconnection patterns

**Sources:** [conf/reference.conf:82-89]()

### Audit Trail

All system operations are recorded in the audit index:

```
audit.name = "audit"
```

The audit trail captures:
- User authentication events
- Job creation and status changes
- Worker configuration modifications
- Organization and user management operations
- API access patterns

**Audit index structure**: The audit index uses the name specified in `audit.name` and stores timestamped event records with full context including user, action, and affected entities.

**Sources:** [conf/reference.conf:94]()

### Access Logging

The `AccessLogFilter` provides HTTP-level request logging:

```mermaid
graph LR
    Request["HTTP Request"] --> Filter["AccessLogFilter"]
    Filter --> Handler["Request Handler"]
    Handler --> Response["HTTP Response"]
    Response --> Log["Logger.info<br/>Method, URI, Time, Status"]
```

Each log entry includes:
- Client IP address (`remoteAddress`)
- HTTP method and URI
- Request processing time in milliseconds
- Response status code
- Response body size in bytes

The request time is also added to response headers as `Request-Time`.

**Sources:** [app/org/thp/cortex/services/AccessLogFilter.scala:10-32]()

## Scalability & Performance

Cortex supports horizontal scaling and extensive performance tuning to handle high job volumes and concurrent analysis requests.

### Executor Configuration

Dedicated thread pools handle analyzer and responder execution:

```mermaid
graph TB
    subgraph "Job Submission"
        JobRequest["Job Request"]
    end
    
    subgraph "Executor Selection"
        WorkerType{"Worker Type?"}
    end
    
    subgraph "Analyzer Executor"
        AnalyzerPool["Fork-Join Pool"]
        AnalyzerMin["parallelism-min: 2"]
        AnalyzerFactor["parallelism-factor: 2.0"]
        AnalyzerMax["parallelism-max: 4"]
    end
    
    subgraph "Responder Executor"
        ResponderPool["Fork-Join Pool"]
        ResponderMin["parallelism-min: 2"]
        ResponderFactor["parallelism-factor: 2.0"]
        ResponderMax["parallelism-max: 4"]
    end
    
    JobRequest --> WorkerType
    WorkerType -->|"Analyzer"| AnalyzerPool
    WorkerType -->|"Responder"| ResponderPool
    
    AnalyzerPool --> AnalyzerMin
    AnalyzerPool --> AnalyzerFactor
    AnalyzerPool --> AnalyzerMax
    
    ResponderPool --> ResponderMin
    ResponderPool --> ResponderFactor
    ResponderPool --> ResponderMax
```

**Configuration parameters**:

```
analyzer {
  fork-join-executor {
    parallelism-min = 2
    parallelism-factor = 2.0
    parallelism-max = 4
  }
}

responder {
  fork-join-executor {
    parallelism-min = 2
    parallelism-factor = 2.0
    parallelism-max = 4
  }
}
```

**Sizing guidance**:
- `parallelism-min`: Minimum threads, even on low-CPU systems
- `parallelism-factor`: Multiplier for available CPU cores (threads = cores × factor)
- `parallelism-max`: Upper limit to prevent resource exhaustion

For high-throughput deployments, increase `parallelism-max` to 8-16 based on available CPU cores and memory.

**Sources:** [conf/application.sample:185-214](), [conf/reference.conf:98-125](), [app/org/thp/cortex/services/JobRunnerSrv.scala:40-42]()

### Job Caching System

```mermaid
graph TB
    JobSubmit["Job Submitted"]
    CacheCheck{"Cache Hit?"}
    CacheTag["Calculate Cache Tag<br/>MD5(workerName + version + dataType + data + params)"]
    QueryCache["Query Elasticsearch<br/>by cacheTag"]
    ReturnCached["Return Cached Report<br/>Set fromCache=true"]
    ExecuteJob["Execute Job"]
    StoreResult["Store Result<br/>with cacheTag"]
    
    JobSubmit --> CacheTag
    CacheTag --> QueryCache
    QueryCache --> CacheCheck
    CacheCheck -->|"Yes"| ReturnCached
    CacheCheck -->|"No"| ExecuteJob
    ExecuteJob --> StoreResult
```

**Cache configuration**:

```
cache {
  job = 10 minutes
  user = 5 minutes
  organization = 5 minutes
}
```

**Cache tag calculation**: The system computes an MD5 hash of the job's essential parameters (worker ID, data type, data, and parameters) to identify similar jobs. Results are returned from cache if found within the `cache.job` window.

**Per-worker cache override**: Individual workers can specify custom cache durations through the `jobCache` attribute, overriding the global setting.

**Sources:** [conf/application.sample:51-55](), [conf/reference.conf:6-10](), [app/org/thp/cortex/models/Worker.scala:44]()

### Rate Limiting

Workers support rate limiting to prevent API quota exhaustion:

| Field | Type | Purpose |
|-------|------|---------|
| `rate` | Number | Maximum requests allowed |
| `rateUnit` | Enum | Time unit (Second, Minute, Hour, Day, Month) |

**Example configuration**:
```json
{
  "rate": 100,
  "rateUnit": "Hour"
}
```

This limits the worker to 100 job executions per hour. The `RateUnit` enumeration defines multipliers for time conversion.

**Sources:** [app/org/thp/cortex/models/Worker.scala:13-21](), [app/org/thp/cortex/models/Worker.scala:42-43]()

### Docker Image Management

Automated Docker image updates ensure workers use the latest versions:

```
worker.updateDockerImage = true
```

When enabled, the system automatically updates worker `dockerImage` fields when catalog definitions change. This occurs during:
- Application startup after catalog scan
- Manual catalog rescan operations

**Disable for custom images**: Set to `false` if using locally-built or customized worker images to prevent automatic overrides.

**Sources:** [conf/reference.conf:96](), [app/org/thp/cortex/services/WorkerSrv.scala:47](), [app/org/thp/cortex/services/WorkerSrv.scala:223-227](), [app/org/thp/cortex/services/WorkerSrv.scala:301-319]()

### Job Runner Selection

The system prioritizes execution environments in order:

```
job.runners = [kubernetes, docker, process]
```

**Runner selection logic**:
1. If Kubernetes runner is enabled and worker has `dockerImage`, use Kubernetes
2. Else if Docker runner is available and worker has `dockerImage`, use Docker
3. Else if Process runner is enabled and worker has `command`, use Process
4. Else fail with "Worker cannot be run"

**Performance considerations**:
- **Kubernetes**: Best for large-scale deployments with auto-scaling
- **Docker**: Isolated execution with moderate overhead
- **Process**: Lowest latency but less isolation

**Sources:** [conf/reference.conf:14](), [app/org/thp/cortex/services/JobRunnerSrv.scala:46-66](), [app/org/thp/cortex/services/JobRunnerSrv.scala:232-264]()

### Job Timeout Configuration

Global and per-worker timeout settings prevent hung jobs:

```
job.timeout = 30 minutes
```

Workers can override with the `jobTimeout` attribute (specified in minutes). The timeout applies to all runner types and triggers container/process termination when exceeded.

**Sources:** [conf/reference.conf:13](), [app/org/thp/cortex/models/Worker.scala:45](), [app/org/thp/cortex/services/DockerJobRunnerSrv.scala:58-69]()

### Horizontal Scaling Considerations

For multi-instance deployments:

**Requirements**:
- Shared Elasticsearch cluster accessible by all instances
- Shared file system for `job.directory` (NFS, GlusterFS, etc.) when using Process runner
- Load balancer for HTTP traffic distribution
- Consistent `play.http.secret.key` across all instances

**Job folder management**:
```
job {
  directory = "/shared/cortex-jobs"
  dockerDirectory = "/shared/cortex-jobs"
  keepJobFolder = false
}
```

The `dockerDirectory` setting maps the shared file system path to the Docker host path when these differ (e.g., when using NFS mounts).

**Caching behavior**: Job caching works across instances since cache state is stored in Elasticsearch. Multiple instances can simultaneously serve cached results for the same job.

**Sources:** [conf/application.sample:9](), [conf/reference.conf:12-18](), [app/org/thp/cortex/services/JobRunnerSrv.scala:43-44]()

### Performance Monitoring

Key metrics to monitor:

| Metric | Location | Significance |
|--------|----------|--------------|
| Job queue depth | Elasticsearch `job` documents with `status=Waiting` | Indicates backlog |
| Average job duration | Job `startDate` to `endDate` | Worker performance baseline |
| Cache hit rate | Jobs with `fromCache=true` | Efficiency of deduplication |
| Executor queue length | JVM thread pool metrics | Thread pool saturation |
| Request time | `Request-Time` response header | End-to-end latency |

**Sources:** [app/org/thp/cortex/services/AccessLogFilter.scala:29]()

---

