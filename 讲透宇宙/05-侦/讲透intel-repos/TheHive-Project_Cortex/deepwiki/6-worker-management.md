<!-- source: DeepWiki mcp.deepwiki.com · repo TheHive-Project/Cortex · page 6 Worker Management · fetched 2026-11-19 -->

# Worker Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/org/thp/cortex/models/Worker.scala](app/org/thp/cortex/models/Worker.scala)
- [app/org/thp/cortex/services/DockerJobRunnerSrv.scala](app/org/thp/cortex/services/DockerJobRunnerSrv.scala)
- [app/org/thp/cortex/services/JobRunnerSrv.scala](app/org/thp/cortex/services/JobRunnerSrv.scala)
- [app/org/thp/cortex/services/K8sJobRunnerSrv.scala](app/org/thp/cortex/services/K8sJobRunnerSrv.scala)
- [app/org/thp/cortex/services/WorkerSrv.scala](app/org/thp/cortex/services/WorkerSrv.scala)
- [app/org/thp/cortex/util/FunctionalCondition.scala](app/org/thp/cortex/util/FunctionalCondition.scala)
- [conf/reference.conf](conf/reference.conf)
- [docker/cortex/.env](docker/cortex/.env)
- [docker/cortex/docker-compose.yml](docker/cortex/docker-compose.yml)
- [package/docker/entrypoint](package/docker/entrypoint)
- [www/src/app/pages/analyzers/analyzers.service.js](www/src/app/pages/analyzers/analyzers.service.js)

</details>



This document provides a comprehensive guide to managing workers (analyzers and responders) in Cortex. It covers the worker lifecycle from discovery through configuration to execution, including catalog management, organizational enablement, rate limiting, and caching strategies.

For information about job execution and runner selection, see [Job Execution System](#5). For details on creating custom workers, see [Creating Custom Workers](#6.4). For API endpoints, see [Analyzer & Responder API](#8.2).

## Purpose and Scope

Worker management encompasses the processes and systems that allow Cortex to discover, configure, and control analyzers and responders. Workers are the executable components that perform analysis on observables or execute response actions. This page focuses on:

- Worker discovery from catalogs and local directories
- The distinction between worker definitions (templates) and worker instances (organization-specific)
- Configuration hierarchy and parameter management
- Rate limiting and job caching mechanisms
- The service layer responsible for worker lifecycle management

## Worker Architecture Overview

The worker management system follows a template-instance pattern where immutable **worker definitions** serve as templates, and mutable **worker instances** are created per organization with organization-specific configurations.

```mermaid
graph TB
    subgraph "Discovery Layer"
        CatalogURLs["Catalog URLs<br/>(analyzer.urls, responder.urls)"]
        LocalPaths["Local Paths<br/>(filesystem directories)"]
        Scanner["WorkerSrv.scan()<br/>Periodic Rescan"]
    end
    
    subgraph "Definition Layer"
        WorkerDefMap["workerMap: Map[String, WorkerDefinition]<br/>In-memory cache"]
        AnalyzerDefs["Analyzer Definitions<br/>(WorkerType.analyzer)"]
        ResponderDefs["Responder Definitions<br/>(WorkerType.responder)"]
    end
    
    subgraph "Instance Layer"
        OrgWorkers["Worker Instances<br/>(per Organization)"]
        WorkerModel["WorkerModel<br/>Elasticsearch storage"]
        WorkerEntity["Worker entity<br/>(configuration, rate, cache)"]
    end
    
    subgraph "Configuration Hierarchy"
        BaseConfig["baseConfiguration<br/>(in WorkerDefinition)"]
        GlobalConfig["Global Config<br/>(BaseConfig.global)"]
        OrgConfig["Organization Config<br/>(worker.configuration)"]
        MergedConfig["Merged Configuration<br/>(used at execution)"]
    end
    
    CatalogURLs --> Scanner
    LocalPaths --> Scanner
    Scanner --> WorkerDefMap
    
    WorkerDefMap --> AnalyzerDefs
    WorkerDefMap --> ResponderDefs
    
    AnalyzerDefs --> OrgWorkers
    ResponderDefs --> OrgWorkers
    
    OrgWorkers --> WorkerModel
    WorkerModel --> WorkerEntity
    
    BaseConfig --> MergedConfig
    GlobalConfig --> MergedConfig
    OrgConfig --> MergedConfig
    
    WorkerEntity --> MergedConfig
```

**Diagram 1: Worker Management Architecture**

Sources: [app/org/thp/cortex/services/WorkerSrv.scala:1-321](), [app/org/thp/cortex/models/Worker.scala:1-69]()

## Worker Definition vs Worker Instance

### WorkerDefinition

`WorkerDefinition` is an immutable template loaded from catalog JSON files. It contains:

| Property | Type | Description |
|----------|------|-------------|
| `id` | String | Unique identifier (name_version_type) |
| `name` | String | Worker name |
| `version` | String | Worker version |
| `tpe` | WorkerType | analyzer or responder |
| `dataTypeList` | Seq[String] | Supported observable types |
| `command` | Option[Path] | Path to executable for process runner |
| `dockerImage` | Option[String] | Docker image name for Docker/K8s runners |
| `baseConfiguration` | Option[String] | Reference to base config |
| `configurationItems` | Seq[ConfigItem] | Configuration schema |

Worker definitions are stored in the in-memory `workerMap` maintained by `WorkerSrv`:

```
private var workerMap = Map.empty[String, WorkerDefinition]
```

Sources: [app/org/thp/cortex/services/WorkerSrv.scala:45-46]()

### Worker (Instance)

`Worker` is a mutable entity stored in Elasticsearch, representing an organization-specific instance of a worker definition:

| Property | Type | Description |
|----------|------|-------------|
| `_id` | String | MD5 hash of org_name_type |
| `workerDefinitionId` | String | Reference to WorkerDefinition |
| `organization` | String | Organization ID (parent) |
| `configuration` | String | JSON configuration (merged with base) |
| `rate` | Option[Int] | Rate limit value |
| `rateUnit` | Option[RateUnit] | Second/Minute/Hour/Day/Month |
| `jobCache` | Option[Int] | Cache duration in minutes |
| `jobTimeout` | Option[Int] | Timeout in minutes |
| `dockerImage` | Option[String] | Overridable Docker image |

The worker ID is computed during creation to ensure uniqueness per organization:

Sources: [app/org/thp/cortex/models/Worker.scala:54-62](), [app/org/thp/cortex/services/WorkerSrv.scala:232-275]()

## Discovery and Scanning

Workers are discovered through catalog URLs or local filesystem paths configured in `application.conf`:

```
analyzer.urls = ["https://download.thehive-project.org/analyzers.json"]
responder.urls = ["https://download.thehive-project.org/responders.json"]
```

```mermaid
graph TB
    subgraph "Configuration Sources"
        AnalyzerURLs["analyzer.urls config<br/>(Seq[String])"]
        ResponderURLs["responder.urls config<br/>(Seq[String])"]
    end
    
    subgraph "WorkerSrv.scan()"
        ReadURLs["readUrl()<br/>HTTP/HTTPS/FILE protocols"]
        ReadFile["readFile()<br/>Parse JSON + validate paths"]
        ReadDir["readDirectory()<br/>Scan for *.json files"]
    end
    
    subgraph "Validation"
        RunnerCheck{"Runner Available?"}
        ProcessCheck["processRunnerIsEnable"]
        DockerCheck["dockerRunnerIsEnable"]
        K8sCheck["k8sRunnerIsEnable"]
    end
    
    subgraph "Storage"
        UpdateMap["workerMapLock.synchronized<br/>workerMap = wmap"]
        LogWorkers["Log worker list"]
        UpdateImages["updateWorkerDockerImage()<br/>(if enabled)"]
    end
    
    AnalyzerURLs --> ReadURLs
    ResponderURLs --> ReadURLs
    
    ReadURLs --> ReadFile
    ReadURLs --> ReadDir
    
    ReadFile --> RunnerCheck
    ReadDir --> RunnerCheck
    
    RunnerCheck --> ProcessCheck
    RunnerCheck --> DockerCheck
    RunnerCheck --> K8sCheck
    
    ProcessCheck --> UpdateMap
    DockerCheck --> UpdateMap
    K8sCheck --> UpdateMap
    
    UpdateMap --> LogWorkers
    LogWorkers --> UpdateImages
```

**Diagram 2: Worker Discovery and Scanning Process**

### Scanning Logic

The `scan()` method processes each URL/path:

1. **HTTP/HTTPS URLs**: Fetches JSON catalog via `CustomWSAPI`
2. **File URLs**: Parses single JSON file
3. **Directory Paths**: Scans for directories containing `*.json` files

Worker definitions are filtered based on runner availability:

- Workers with `command` require `processRunnerIsEnable`
- Workers with `dockerImage` require `dockerRunnerIsEnable` or `k8sRunnerIsEnable`
- Workers without execution method are discarded with warning

Sources: [app/org/thp/cortex/services/WorkerSrv.scala:148-230](), [conf/reference.conf:98-125]()

### Path Resolution

For file-based workers (those with `command`), paths are resolved relative to the catalog's parent directory:

```scala
val basePath = path.getParent.getParent
command = w.command.map(cmd => basePath.resolve(cmd))
if command.isEmpty || command.exists(_.normalize().startsWith(basePath))
```

This ensures workers cannot reference files outside their designated directory, providing security isolation.

Sources: [app/org/thp/cortex/services/WorkerSrv.scala:164-173]()

## Worker Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Discovered: scan() finds definition
    Discovered --> InMemory: Added to workerMap
    InMemory --> Enabled: Admin enables for org
    Enabled --> Configured: Admin configures parameters
    Configured --> Ready: Configuration validated
    Ready --> Executing: Job submitted
    Executing --> Ready: Job completes
    Ready --> Disabled: Admin disables
    Disabled --> Enabled: Admin re-enables
    Ready --> Obsolete: Definition removed from catalog
    Obsolete --> [*]: Worker deleted
    
    note right of InMemory
        WorkerDefinition
        (immutable)
    end note
    
    note right of Enabled
        Worker instance
        (per organization)
    end note
```

**Diagram 3: Worker Lifecycle State Machine**

### Creating Worker Instances

When an admin enables a worker for their organization, `WorkerSrv.create()` performs:

1. **Configuration Validation**: Validates configuration against `configurationItems` schema
2. **Configuration Merging**: Combines base, global (TLP/PAP), and provided configs
3. **Field Population**: Copies immutable fields from `WorkerDefinition`
4. **ID Generation**: Creates MD5 hash-based ID from org_name_type
5. **Persistence**: Stores Worker entity in Elasticsearch

Sources: [app/org/thp/cortex/services/WorkerSrv.scala:232-275]()

### Obsolete Worker Detection

Workers whose definitions no longer exist in catalogs become obsolete:

```scala
def obsoleteWorkersForOrganization(organizationId: String): Future[Seq[Worker]] = {
  find(withParent("organization", organizationId), Some("all"), Nil)
    ._1
    .filterNot(worker => workerMap.contains(worker.workerDefinitionId()))
    .runWith(Sink.seq)
}
```

This allows administrators to identify and remove workers that are no longer maintained.

Sources: [app/org/thp/cortex/services/WorkerSrv.scala:140-146]()

## Configuration Management

### Configuration Hierarchy

Worker configuration is resolved through a three-tier hierarchy:

```mermaid
graph LR
    subgraph "Tier 1: Base"
        BaseDef["WorkerDefinition.baseConfiguration<br/>(defined in catalog)"]
    end
    
    subgraph "Tier 2: Global"
        GlobalConfig["BaseConfig.global<br/>(analyzer/responder global)"]
        TLPConfig["BaseConfig.tlp<br/>(Traffic Light Protocol)"]
        PAPConfig["BaseConfig.pap<br/>(Permissible Actions Protocol)"]
    end
    
    subgraph "Tier 3: Organization"
        OrgConfig["Worker.configuration<br/>(organization-specific)"]
    end
    
    subgraph "Execution"
        MergedConfig["Merged Configuration<br/>(deepMerge)"]
        ProxyHTTP["proxy_http override"]
        ProxyHTTPS["proxy_https override"]
        CACerts["cacerts file"]
    end
    
    BaseDef --> MergedConfig
    GlobalConfig --> MergedConfig
    TLPConfig --> MergedConfig
    PAPConfig --> MergedConfig
    OrgConfig --> MergedConfig
    
    MergedConfig --> ProxyHTTP
    MergedConfig --> ProxyHTTPS
    MergedConfig --> CACerts
```

**Diagram 4: Configuration Resolution Hierarchy**

### Configuration Merging at Execution

When preparing a job, `JobRunnerSrv.prepareJobFolder()` merges configurations:

```scala
val config = workerSrv
  .getDefinition(worker.workerDefinitionId())
  .fold(_ => JsObject.empty, _.configuration)
  .deepMerge(worker.config)
  .deepMerge(proxy_http)
  .deepMerge(proxy_https)
```

The merged configuration is written to `input.json` for the worker to consume.

Sources: [app/org/thp/cortex/services/JobRunnerSrv.scala:136-153]()

### Configuration Validation

During worker creation/update, configurations are validated against the schema defined in `configurationItems`:

```scala
val configOrErrors = configItems
  .validatedBy(_.read(rawConfig))
  .map(JsObject.apply)

val unknownConfigItems = (rawConfig.value.keySet.toSet -- configItems.map(_.name))
  .foldLeft[Unit Or Every[AttributeError]](Good(())) {
    case (Good(_), ci) => Bad(One(UnknownAttributeError("worker.config", JsString(ci))))
    case (Bad(e), ci)  => Bad(UnknownAttributeError("worker.config", JsString(ci)) +: e)
  }
```

This ensures only valid configuration parameters are stored and prevents typos or invalid settings.

Sources: [app/org/thp/cortex/services/WorkerSrv.scala:240-248]()

## Rate Limiting and Caching

### Rate Limiting

Rate limiting controls how frequently a worker can be executed to prevent API quota exhaustion. It is configured per worker instance:

| Field | Type | Description |
|-------|------|-------------|
| `rate` | Option[Int] | Number of executions allowed |
| `rateUnit` | Option[RateUnit] | Time unit (Second/Minute/Hour/Day/Month) |

**RateUnit Enumeration**:

```scala
object RateUnit extends Enumeration {
  val Second = Value(1)
  val Minute = Value(60)
  val Hour   = Value(60 * 60)
  val Day    = Value(60 * 60 * 24)
  val Month  = Value(60 * 60 * 24 * 30)
}
```

Rate limits are enforced before job execution. When exceeded, the job fails with a rate limit error.

Sources: [app/org/thp/cortex/models/Worker.scala:13-21](), [app/org/thp/cortex/models/Worker.scala:42-43]()

### Job Caching

Job caching prevents duplicate execution of similar jobs within a configurable time window:

```
jobCache: Option[Int]  // Duration in minutes
```

A **cache tag** is computed from the job's parameters:

```
cacheTag = MD5(workerId + dataType + data + tlp + parameters)
```

When a new job is submitted:

1. System searches for jobs with matching `cacheTag` within `jobCache` period
2. If found, returns cached report immediately (`fromCache = true`)
3. If not found, executes job normally and caches result

The default cache duration is configured globally:

```
cache.job = 10 minutes
```

Sources: [conf/reference.conf:6-10](), [app/org/thp/cortex/models/Worker.scala:44]()

## Worker Types: Analyzer vs Responder

Cortex supports two worker types, distinguished by the `WorkerType` enumeration:

```scala
object WorkerType extends Enumeration {
  val analyzer, responder = Value
}
```

### Analyzers

Analyzers examine observables and produce reports with artifacts. They are configured via:

```
analyzer.urls = []

analyzer.fork-join-executor {
  parallelism-min = 2
  parallelism-factor = 2.0
  parallelism-max = 4
}
```

Analyzers operate on specific data types (ip, domain, file, hash, url, etc.) and return structured analysis results.

Sources: [conf/reference.conf:98-110]()

### Responders

Responders execute actions (block IP, send email, create ticket) based on analysis results. They are configured via:

```
responder.urls = []

responder.fork-join-executor {
  parallelism-min = 2
  parallelism-factor = 2.0
  parallelism-max = 4
}
```

Responders receive JSON data as input rather than raw observables.

Sources: [conf/reference.conf:113-125]()

### Execution Context Separation

Each worker type has a dedicated execution context (thread pool):

```scala
private lazy val analyzerExecutionContext: ExecutionContext  = akkaSystem.dispatchers.lookup("analyzer")
private lazy val responderExecutionContext: ExecutionContext = akkaSystem.dispatchers.lookup("responder")
```

This prevents resource starvation when one type is heavily utilized.

Sources: [app/org/thp/cortex/services/JobRunnerSrv.scala:41-42](), [app/org/thp/cortex/services/JobRunnerSrv.scala:219-225]()

## Service Layer API

The `WorkerSrv` service provides the following key operations:

### Discovery Operations

| Method | Description |
|--------|-------------|
| `rescan()` | Rescans all configured URLs/paths for worker definitions |
| `scan(workerUrls)` | Scans specific URLs for worker definitions |
| `getDefinition(workerId)` | Retrieves WorkerDefinition from in-memory cache |
| `listAnalyzerDefinitions` | Lists all analyzer definitions |
| `listResponderDefinitions` | Lists all responder definitions |

### Instance Operations

| Method | Description |
|--------|-------------|
| `create(org, def, fields)` | Creates worker instance for organization |
| `get(workerId)` | Retrieves worker instance by ID |
| `getForUser(userId, workerId)` | Retrieves worker for user's organization |
| `getForOrganization(orgId, workerId)` | Retrieves worker for specific organization |
| `update(worker, fields)` | Updates worker configuration |
| `delete(worker)` | Deletes worker instance |

### Query Operations

| Method | Description |
|--------|-------------|
| `findAnalyzersForUser(userId, query, range, sort)` | Finds analyzers for user's organization |
| `findRespondersForUser(userId, query, range, sort)` | Finds responders for user's organization |
| `obsoleteWorkersForOrganization(orgId)` | Finds obsolete workers (definition removed) |

Sources: [app/org/thp/cortex/services/WorkerSrv.scala:51-320]()

## Docker Image Management

Worker Docker images can be automatically updated when definitions change:

```
worker.updateDockerImage = true
```

When enabled, `updateWorkerDockerImage()` scans all workers with Docker images and updates them to match the latest definition:

```scala
def updateWorkerDockerImage(implicit authContext: AuthContext): Future[Done] = {
  find(contains("dockerImage"), None, Nil)
    ._1
    .mapAsync(3) { worker =>
      val done = for {
        workerDefinition <- workerMap.get(worker.workerDefinitionId())
        newDockerImage   <- workerDefinition.dockerImage
        oldDockerImage   <- worker.dockerImage()
        if oldDockerImage != newDockerImage
      } yield update(worker, Fields.empty.set("dockerImage", newDockerImage)).map(_ => ())
      done.getOrElse(Future.successful(()))
    }
    .run()
}
```

This ensures organizations automatically receive updated Docker images without manual intervention.

Sources: [conf/reference.conf:96](), [app/org/thp/cortex/services/WorkerSrv.scala:301-319]()

## Frontend Integration

The Angular.js frontend interacts with workers through `AnalyzerService`:

### Key Frontend Operations

```javascript
// Fetch worker definitions
definitions(force)  // GET /api/analyzerdefinition

// Rescan catalogs
scan()  // POST /api/analyzerdefinition/scan

// List enabled workers
list()  // GET /api/analyzer?range=all&sort=+name

// Get/update configuration
getConfiguration(name)  // GET /api/analyzerconfig/{name}
saveConfiguration(name, values)  // PATCH /api/analyzerconfig/{name}

// Run analyzer
run(id, artifact)  // POST /api/analyzer/{id}/run
```

The frontend computes available runners based on definition properties:

```javascript
def.runners = [];
if (def.command && def.command !== null) {
  def.runners.push('Process');
}
if (def.dockerImage && def.dockerImage !== null) {
  def.runners.push('Docker');
  def.runners.push('Kubernetes');
}
```

Sources: [www/src/app/pages/analyzers/analyzers.service.js:1-237]()

## Docker Deployment Configuration

The Docker entrypoint supports worker URL configuration via environment variables:

```bash
--analyzer-url <url>   # Analyzer catalog URL or path
--responder-url <url>  # Responder catalog URL or path
```

Multiple URLs can be provided:

```bash
ANALYZER_URLS=()
IFS=',' read -r -a ANALYZER_URLS <<< "${analyzer_urls:-$analyzer_url}"

DEFAULT_ANALYZER_URL="https://download.thehive-project.org/analyzers.json"
test ${#ANALYZER_URLS} = 0 && ANALYZER_URLS+=("$DEFAULT_ANALYZER_URL")
echo "analyzer.urls=[$(join_urls "${ANALYZER_URLS[@]}")]" >> "$CONFIG_FILE"
```

Default URLs point to TheHive Project's official catalogs.

Sources: [package/docker/entrypoint:12-129]()

## Summary

Worker management in Cortex is a multi-layered system that:

1. **Discovers** worker definitions from remote catalogs and local paths
2. **Instantiates** workers per organization with custom configurations
3. **Validates** configurations against schemas defined in worker definitions
4. **Controls** execution through rate limiting and job caching
5. **Maintains** separation between analyzers and responders
6. **Updates** Docker images automatically when definitions change

The system is designed for multi-tenancy, allowing each organization to enable and configure workers independently while sharing the same underlying worker definitions.

---

