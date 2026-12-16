<!-- source: DeepWiki mcp.deepwiki.com · repo TheHive-Project/Cortex · page 8 API Reference · fetched 2026-11-19 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/org/thp/cortex/controllers/AnalyzerCtrl.scala](app/org/thp/cortex/controllers/AnalyzerCtrl.scala)
- [app/org/thp/cortex/controllers/JobCtrl.scala](app/org/thp/cortex/controllers/JobCtrl.scala)
- [app/org/thp/cortex/models/Job.scala](app/org/thp/cortex/models/Job.scala)
- [app/org/thp/cortex/models/Worker.scala](app/org/thp/cortex/models/Worker.scala)
- [app/org/thp/cortex/services/DockerJobRunnerSrv.scala](app/org/thp/cortex/services/DockerJobRunnerSrv.scala)
- [app/org/thp/cortex/services/JobRunnerSrv.scala](app/org/thp/cortex/services/JobRunnerSrv.scala)
- [app/org/thp/cortex/services/JobSrv.scala](app/org/thp/cortex/services/JobSrv.scala)
- [app/org/thp/cortex/services/WorkerSrv.scala](app/org/thp/cortex/services/WorkerSrv.scala)
- [conf/reference.conf](conf/reference.conf)
- [conf/routes](conf/routes)

</details>



## Purpose and Scope

This document provides a comprehensive reference for the Cortex REST API, which enables programmatic interaction with the Cortex platform. The API allows external systems (such as TheHive, MISP, or custom integrations) to submit observables for analysis, manage workers (analyzers and responders), administer users and organizations, and retrieve job results.

This page covers the API structure, authentication mechanisms, common patterns, and an overview of endpoint categories. For detailed endpoint documentation by functional area, see the following pages:
- Job creation, execution, and result retrieval: [Job Management API](#8.1)
- Worker discovery, enablement, and configuration: [Analyzer & Responder API](#8.2)
- User management and authentication operations: [User & Authentication API](#8.3)
- Organization administration: [Organization Management API](#8.4)

For integration examples and client implementation guidance, see [Integration Guide](#12).

## API Overview

### Base Configuration

The Cortex API is exposed via a Play Framework application that listens on port 9001 by default (configurable via `http.port` in [conf/reference.conf:1]()). All API endpoints are prefixed with `/api/` unless otherwise noted (MISP integration endpoints at `/modules` and `/query` are exceptions).

**Sources:** [conf/reference.conf:1](), [conf/routes:1-114]()

### Response Format

API responses follow standard HTTP status codes and return JSON payloads. The Play Framework's `Renderer` service ([org.elastic4play.controllers.Renderer]()) handles response serialization, supporting:
- Single entity responses: `{ "id": "...", "field": "value", ... }`
- Collection responses with pagination: JSON array with `Content-Range` header
- Error responses: `{ "type": "...", "message": "..." }`

**Sources:** [app/org/thp/cortex/controllers/JobCtrl.scala:1-186](), [app/org/thp/cortex/controllers/AnalyzerCtrl.scala:1-91]()

### HTTP Methods

The API uses standard REST conventions:
- `GET`: Retrieve resources
- `POST`: Create resources or perform searches
- `PATCH`: Update existing resources
- `DELETE`: Remove resources

Search operations use `POST` with `_search` suffix (e.g., `/api/job/_search`) to accommodate complex query payloads.

**Sources:** [conf/routes:1-114]()

## Authentication and Authorization

### Authentication Methods

Cortex supports multiple authentication mechanisms, configured via `auth.provider` in [conf/reference.conf:58]():

1. **API Key Authentication**: Include `Authorization: Bearer <api-key>` header
2. **Session-based Authentication**: Login via `/api/login` to receive session cookie (`CORTEX_SESSION`)
3. **Basic Authentication**: Optional, enabled via `auth.method.basic` configuration
4. **SSO/OAuth2**: For federated authentication (see [OAuth2 & SSO Configuration](#7.2))

The `Authenticated` action in controllers ([org.elastic4play.controllers.Authenticated]()) validates credentials and extracts user context for authorization checks.

**Sources:** [conf/reference.conf:58-59](), [conf/routes:8-11]()

### Role-Based Access Control

API endpoints require specific roles, enforced by the `Authenticated` action:

| Role | Permissions | Typical Use |
|------|-------------|-------------|
| `read` | View jobs, workers, reports | Read-only API access |
| `analyze` | Submit jobs, view results | Run analyses/responders |
| `orgAdmin` | Manage organization resources | Configure workers, manage users |
| `superAdmin` | System-wide administration | Manage organizations |

Example from [app/org/thp/cortex/controllers/JobCtrl.scala:39]():
```scala
def list(...): Action[AnyContent] = authenticated(Roles.read).async { ... }
```

**Sources:** [app/org/thp/cortex/controllers/JobCtrl.scala:39-43](), [app/org/thp/cortex/controllers/AnalyzerCtrl.scala:29-36]()

## API Architecture

### Request Flow Diagram

```mermaid
graph LR
    Client["API Client"]
    Routes["Routes<br/>conf/routes"]
    Auth["Authenticated<br/>Action"]
    
    subgraph Controllers
        JobCtrl["JobCtrl"]
        AnalyzerCtrl["AnalyzerCtrl"]
        ResponderCtrl["ResponderCtrl"]
        UserCtrl["UserCtrl"]
        OrgCtrl["OrganizationCtrl"]
    end
    
    subgraph Services
        JobSrv["JobSrv"]
        WorkerSrv["WorkerSrv"]
        UserSrv["UserSrv"]
        OrgSrv["OrganizationSrv"]
        JobRunnerSrv["JobRunnerSrv"]
    end
    
    subgraph Data_Layer
        ES["Elasticsearch<br/>FindSrv/CreateSrv/UpdateSrv"]
        JobDir["Job Directory<br/>File System"]
    end
    
    Client -->|"HTTP Request"| Routes
    Routes --> Auth
    Auth --> JobCtrl
    Auth --> AnalyzerCtrl
    Auth --> ResponderCtrl
    Auth --> UserCtrl
    Auth --> OrgCtrl
    
    JobCtrl --> JobSrv
    AnalyzerCtrl --> WorkerSrv
    ResponderCtrl --> WorkerSrv
    UserCtrl --> UserSrv
    OrgCtrl --> OrgSrv
    
    JobSrv --> ES
    JobSrv --> JobRunnerSrv
    WorkerSrv --> ES
    UserSrv --> ES
    OrgSrv --> ES
    
    JobRunnerSrv --> JobDir
```

**Sources:** [conf/routes:1-114](), [app/org/thp/cortex/controllers/JobCtrl.scala:26-37](), [app/org/thp/cortex/services/JobSrv.scala:26-40]()

### Controller-to-Service Mapping

The Cortex API follows a three-layer architecture where controllers handle HTTP concerns, services implement business logic, and model classes define data structures:

```mermaid
graph TB
    subgraph API_Routes["API Routes (conf/routes)"]
        JobRoutes["Job Routes<br/>/api/job/*"]
        AnalyzerRoutes["Analyzer Routes<br/>/api/analyzer/*"]
        ResponderRoutes["Responder Routes<br/>/api/responder/*"]
        UserRoutes["User Routes<br/>/api/user/*"]
        OrgRoutes["Organization Routes<br/>/api/organization/*"]
    end
    
    subgraph Controllers["Controllers Layer"]
        JobCtrlClass["JobCtrl<br/>org.thp.cortex.controllers"]
        AnalyzerCtrlClass["AnalyzerCtrl<br/>org.thp.cortex.controllers"]
        ResponderCtrlClass["ResponderCtrl<br/>org.thp.cortex.controllers"]
        UserCtrlClass["UserCtrl<br/>org.thp.cortex.controllers"]
        OrgCtrlClass["OrganizationCtrl<br/>org.thp.cortex.controllers"]
    end
    
    subgraph Services["Service Layer"]
        JobSrvClass["JobSrv<br/>org.thp.cortex.services"]
        WorkerSrvClass["WorkerSrv<br/>org.thp.cortex.services"]
        UserSrvClass["UserSrv<br/>org.thp.cortex.services"]
        OrgSrvClass["OrganizationSrv<br/>org.thp.cortex.services"]
        JobRunnerSrvClass["JobRunnerSrv<br/>org.thp.cortex.services"]
    end
    
    subgraph Models["Model Layer"]
        JobModel["JobModel<br/>org.thp.cortex.models"]
        WorkerModel["WorkerModel<br/>org.thp.cortex.models"]
        UserModel["UserModel<br/>org.thp.cortex.models"]
        OrgModel["OrganizationModel<br/>org.thp.cortex.models"]
        ReportModel["ReportModel<br/>org.thp.cortex.models"]
    end
    
    JobRoutes --> JobCtrlClass
    AnalyzerRoutes --> AnalyzerCtrlClass
    ResponderRoutes --> ResponderCtrlClass
    UserRoutes --> UserCtrlClass
    OrgRoutes --> OrgCtrlClass
    
    JobCtrlClass --> JobSrvClass
    AnalyzerCtrlClass --> WorkerSrvClass
    ResponderCtrlClass --> WorkerSrvClass
    UserCtrlClass --> UserSrvClass
    OrgCtrlClass --> OrgSrvClass
    
    JobSrvClass --> JobModel
    JobSrvClass --> ReportModel
    JobSrvClass --> JobRunnerSrvClass
    WorkerSrvClass --> WorkerModel
    UserSrvClass --> UserModel
    OrgSrvClass --> OrgModel
```

**Sources:** [conf/routes:1-114](), [app/org/thp/cortex/controllers/JobCtrl.scala:26-37](), [app/org/thp/cortex/services/JobSrv.scala:26-40](), [app/org/thp/cortex/models/Job.scala:42-47]()

## Common Request Patterns

### Pagination and Range

List endpoints support pagination via the `range` query parameter or request body field:
- Format: `start-end` (e.g., `0-9` for first 10 items)
- Special value: `all` returns all results
- Response includes `Content-Range` header: `items start-end/total`

Example from [app/org/thp/cortex/services/JobSrv.scala:102-120]():
```scala
def listForUser(
    userId: String,
    dataTypeFilter: Option[String],
    dataFilter: Option[String],
    analyzerFilter: Option[String],
    range: Option[String]
): (Source[Job, NotUsed], Future[Long])
```

**Sources:** [app/org/thp/cortex/services/JobSrv.scala:102-120](), [app/org/thp/cortex/controllers/JobCtrl.scala:39-43]()

### Search Queries

Search endpoints (suffixed with `_search`) accept complex query DSL in request body:

```json
{
  "query": {
    "and": [
      { "dataType": "ip" },
      { "status": { "_ne": "Deleted" } }
    ]
  },
  "range": "0-49",
  "sort": ["-createdAt"]
}
```

The Query DSL is parsed by `QueryDSL` service ([org.elastic4play.services.QueryDSL]()) and translated to Elasticsearch queries. Common operators:
- `~=`: equals
- `~!=`: not equals
- `~>`: greater than
- `~>=`: greater than or equal
- `like`: pattern matching
- `and`, `or`: logical operators

**Sources:** [app/org/thp/cortex/controllers/JobCtrl.scala:45-54](), [app/org/thp/cortex/services/JobSrv.scala:150-166]()

### Fields and Input Parsing

Controllers use `FieldsBodyParser` ([org.elastic4play.controllers.FieldsBodyParser]()) to parse request bodies, supporting:
- JSON objects
- Multipart form data (for file uploads)
- Mixed data types (strings, numbers, attachments)

The `Fields` abstraction ([org.elastic4play.controllers.Fields]()) provides type-safe field access:

```scala
val dataType = fields.getString("dataType")
val tlp = fields.getLong("tlp").getOrElse(2L)
val attachment = fields.get("attachment") // FileInputValue for files
```

**Sources:** [app/org/thp/cortex/services/JobSrv.scala:213-278](), [app/org/thp/cortex/controllers/JobCtrl.scala:69-88]()

## API Endpoint Categories

The Cortex API is organized into functional categories, each with dedicated endpoints:

### Job Management Endpoints

Endpoints for creating, monitoring, and retrieving analysis/responder execution results:

| Method | Path | Controller Method | Description |
|--------|------|-------------------|-------------|
| GET | `/api/job` | `JobCtrl.list` | List jobs with optional filters |
| POST | `/api/job/_search` | `JobCtrl.find` | Search jobs with query DSL |
| GET | `/api/job/:id` | `JobCtrl.get` | Get job details |
| GET | `/api/job/:id/report` | `JobCtrl.report` | Get job with full report |
| GET | `/api/job/:id/waitreport` | `JobCtrl.waitReport` | Wait for job completion |
| POST | `/api/job/status` | `JobCtrl.getJobStatus` | Bulk status check |
| GET | `/api/job/:id/artifacts` | `JobCtrl.listArtifacts` | List report artifacts |
| DELETE | `/api/job/:id` | `JobCtrl.delete` | Delete job |
| POST | `/api/analyzer/:id/run` | `JobCtrl.createAnalyzerJob` | Run analyzer |
| POST | `/api/responder/:id/run` | `JobCtrl.createResponderJob` | Run responder |

**Sources:** [conf/routes:21-70](), [app/org/thp/cortex/controllers/JobCtrl.scala:1-186]()

### Worker Management Endpoints

Endpoints for discovering, enabling, and configuring analyzers and responders:

| Method | Path | Controller Method | Description |
|--------|------|-------------------|-------------|
| GET | `/api/analyzer` | `AnalyzerCtrl.find` | List analyzers |
| POST | `/api/analyzer/_search` | `AnalyzerCtrl.find` | Search analyzers |
| GET | `/api/analyzer/:id` | `AnalyzerCtrl.get` | Get analyzer details |
| GET | `/api/analyzer/type/:dataType` | `AnalyzerCtrl.listForType` | List by data type |
| GET | `/api/analyzerdefinition` | `AnalyzerCtrl.listDefinitions` | List available definitions |
| POST | `/api/analyzerdefinition/scan` | `AnalyzerCtrl.scan` | Rescan catalogs |
| POST | `/api/organization/analyzer/:id` | `AnalyzerCtrl.create` | Enable analyzer |
| PATCH | `/api/analyzer/:id` | `AnalyzerCtrl.update` | Update configuration |
| DELETE | `/api/analyzer/:id` | `AnalyzerCtrl.delete` | Disable analyzer |

Responder endpoints follow identical patterns with `/api/responder` prefix.

**Sources:** [conf/routes:17-52](), [app/org/thp/cortex/controllers/AnalyzerCtrl.scala:1-91]()

### User and Authentication Endpoints

Endpoints for user management, authentication, and API key operations (see [User & Authentication API](#8.3) for details).

**Sources:** [conf/routes:87-103]()

### Organization Management Endpoints

Endpoints for multi-tenancy administration (see [Organization Management API](#8.4) for details).

**Sources:** [conf/routes:105-111]()

## Job Execution Flow

### Job Creation and Processing

The following diagram illustrates the API flow when submitting a job through the API:

```mermaid
sequenceDiagram
    participant Client
    participant JobCtrl
    participant JobSrv
    participant WorkerSrv
    participant JobRunnerSrv
    participant ES as Elasticsearch
    participant Runner as Process/Docker/K8s
    
    Client->>JobCtrl: POST /api/analyzer/:id/run
    JobCtrl->>JobSrv: create(workerId, fields)
    JobSrv->>WorkerSrv: getForUser(userId, workerId)
    WorkerSrv->>ES: find worker
    WorkerSrv-->>JobSrv: Worker
    
    JobSrv->>JobSrv: findSimilarJob (cache check)
    JobSrv->>JobSrv: isUnderRateLimit
    JobSrv->>ES: createSrv (Job)
    JobSrv->>JobRunnerSrv: run(worker, job)
    
    JobRunnerSrv->>JobRunnerSrv: prepareJobFolder
    JobRunnerSrv->>Runner: execute (docker/process/k8s)
    Runner-->>JobRunnerSrv: output.json
    JobRunnerSrv->>ES: createSrv (Report + Artifacts)
    JobRunnerSrv->>ES: updateSrv (Job status=Success)
    
    JobRunnerSrv-->>JobSrv: Job
    JobSrv-->>JobCtrl: Job
    JobCtrl-->>Client: 200 OK { job JSON }
```

**Sources:** [app/org/thp/cortex/controllers/JobCtrl.scala:82-88](), [app/org/thp/cortex/services/JobSrv.scala:213-331](), [app/org/thp/cortex/services/JobRunnerSrv.scala:218-281]()

### Job Status Polling

For long-running jobs, clients can either:
1. **Poll**: Repeatedly call `GET /api/job/:id` to check status
2. **Wait**: Use `GET /api/job/:id/waitreport?atMost=5minutes` for server-side waiting

The `waitReport` endpoint ([app/org/thp/cortex/controllers/JobCtrl.scala:145-161]()) registers with the `AuditActor` to receive job completion notifications:

```scala
def waitReport(jobId: String, atMost: String): Action[AnyContent] = authenticated(Roles.read).async { implicit request =>
  jobSrv.getForUser(request.userId, jobId).flatMap {
    case job if job.status() == JobStatus.InProgress || job.status() == JobStatus.Waiting =>
      val duration = Duration(atMost).asInstanceOf[FiniteDuration]
      implicit val timeout: Timeout = Timeout(duration + 1.second)
      (auditActor ? Register(jobId, duration))
        .mapTo[JobEnded]
        .map(_ => ())
        .withTimeout(duration, ())
        .flatMap(_ => getJobWithReport(request.userId, jobId))
    case job =>
      getJobWithReport(request.userId, job)
  }
  .map(Ok(_))
}
```

**Sources:** [app/org/thp/cortex/controllers/JobCtrl.scala:145-161](), [conf/routes:29]()

## Worker Configuration via API

### Enabling a Worker

To enable an analyzer or responder for an organization:

1. **List available definitions**: `GET /api/analyzerdefinition` returns worker definitions from catalogs
2. **Enable for organization**: `POST /api/organization/analyzer/:definitionId` with configuration
3. **Verify enabled**: `GET /api/analyzer/:workerId` shows enabled worker instance

The creation process ([app/org/thp/cortex/services/WorkerSrv.scala:232-275]()) validates configuration against worker's `ConfigurationItem` definitions:

```scala
def create(organization: Organization, workerDefinition: WorkerDefinition, workerFields: Fields)(
    implicit authContext: AuthContext
): Future[Worker] = {
  val rawConfig = workerFields.getValue("configuration").fold(JsObject.empty)(_.as[JsObject])
  val configItems = workerDefinition.configurationItems ++ 
    BaseConfig.global(workerDefinition.tpe, config).items ++ 
    BaseConfig.tlp.items ++ 
    BaseConfig.pap.items
  // Validate configuration against items
  // Create worker instance in organization
}
```

**Sources:** [conf/routes:44-45](), [app/org/thp/cortex/controllers/AnalyzerCtrl.scala:59-65](), [app/org/thp/cortex/services/WorkerSrv.scala:232-275]()

### Updating Worker Configuration

Organization administrators can update worker configuration:

```
PATCH /api/analyzer/:id
{
  "configuration": {
    "proxy_http": "http://proxy:8080",
    "api_key": "secret",
    "check_tlp": true,
    "max_tlp": 2
  }
}
```

The update process ([app/org/thp/cortex/services/WorkerSrv.scala:289-294]()) merges new configuration with existing settings and validates against worker definition constraints.

**Sources:** [conf/routes:39](), [app/org/thp/cortex/controllers/AnalyzerCtrl.scala:84-89](), [app/org/thp/cortex/services/WorkerSrv.scala:289-294]()

## Report and Artifact Retrieval

### Report Structure

Job reports contain three components, retrieved via `GET /api/job/:id/report`:

```json
{
  "id": "job-id",
  "status": "Success",
  "report": {
    "success": true,
    "summary": {
      "taxonomies": [
        {
          "namespace": "VirusTotal",
          "predicate": "Score",
          "level": "suspicious",
          "value": "3/65"
        }
      ]
    },
    "full": {
      "detailed_results": "..."
    },
    "artifacts": [
      {
        "dataType": "hash",
        "data": "abc123...",
        "tags": ["malware"],
        "tlp": 2
      }
    ],
    "operations": [
      {
        "type": "AddTagToCase",
        "tag": "malware"
      }
    ]
  }
}
```

The report retrieval logic ([app/org/thp/cortex/controllers/JobCtrl.scala:90-143]()) assembles data from multiple sources:
- Job entity from Elasticsearch
- Report entity (linked via parent relationship)
- Artifact entities (children of report)

**Sources:** [app/org/thp/cortex/controllers/JobCtrl.scala:90-143](), [app/org/thp/cortex/services/JobSrv.scala:382-391](), [conf/routes:68]()

### Artifact Querying

Artifacts (observables extracted from analysis) can be queried separately:

```
POST /api/job/:id/artifacts
{
  "query": { "dataType": "ip" },
  "range": "0-99",
  "sort": ["-createdAt"]
}
```

The `findArtifacts` service method ([app/org/thp/cortex/services/JobSrv.scala:122-148]()) filters artifacts by job ownership and query criteria, supporting pagination and sorting.

**Sources:** [conf/routes:36](), [app/org/thp/cortex/controllers/JobCtrl.scala:178-184](), [app/org/thp/cortex/services/JobSrv.scala:122-148]()

## Error Handling

### Standard Error Responses

API errors follow a consistent structure, handled by the custom `ErrorHandler` ([conf/reference.conf:3]()):

| HTTP Status | Error Type | Description |
|-------------|------------|-------------|
| 400 | `BadRequestError` | Invalid input data |
| 401 | `AuthenticationError` | Missing or invalid credentials |
| 403 | `AuthorizationError` | Insufficient permissions |
| 404 | `NotFoundError` | Resource not found |
| 409 | `ConflictError` | Resource conflict (e.g., duplicate) |
| 429 | `RateLimitExceeded` | Worker rate limit exceeded |
| 500 | `InternalError` | Server error |

Example error response:
```json
{
  "type": "AuthorizationError",
  "message": "User lacks 'orgAdmin' role"
}
```

**Sources:** [conf/reference.conf:3](), [app/org/thp/cortex/services/JobSrv.scala:327-330]()

### Rate Limiting Errors

When a worker's rate limit is exceeded, job creation fails with `RateLimitExceeded`:

```scala
private def isUnderRateLimit(worker: Worker): Future[Boolean] =
  (for {
    rate <- worker.rate()
    rateUnit <- worker.rateUnit()
  } yield {
    // Count jobs in time window
    stats(and("createdAt" ~>= (now - rateUnit.id.toLong * 1000), "workerId" ~= worker.id), Seq(selectCount))
      .map { s =>
        val count = (s \ "count").as[Long]
        count < rate
      }
  }).getOrElse(Future.successful(true))
```

**Sources:** [app/org/thp/cortex/services/JobSrv.scala:333-346]()

## External Integration Endpoints

### TheHive Integration

TheHive uses specific API endpoints for bulk analysis operations:

| Endpoint | Purpose |
|----------|---------|
| `GET /api/status` | Health check |
| `GET /api/alert` | Retrieve system alerts |
| `GET /api/analyzer/type/:dataType` | Find analyzers for observable type |
| `POST /api/analyzer/:id/run` | Submit observable for analysis |
| `GET /api/job/:id/waitreport` | Wait for analysis completion |

**Sources:** [conf/routes:15-29]()

### MISP Integration

MISP uses a different API contract at the root level:

| Endpoint | Purpose |
|----------|---------|
| `GET /modules` | List MISP-compatible modules |
| `POST /query` | Submit MISP attribute for enrichment |

The `MispCtrl` controller ([org.thp.cortex.controllers.MispCtrl]()) translates between MISP's format and Cortex's internal job representation.

**Sources:** [conf/routes:32-33]()

## API Versioning and Compatibility

### Legacy API Support

The API maintains backward compatibility with Cortex 1.x through legacy field formats. The `legacyCreate` method ([app/org/thp/cortex/services/JobSrv.scala:184-211]()) handles both old and new request formats:

**Cortex 1.x format:**
```json
{
  "data": "127.0.0.1",
  "attributes": {
    "dataType": "ip",
    "tlp": 2
  }
}
```

**Cortex 2.x+ format:**
```json
{
  "data": "127.0.0.1",
  "dataType": "ip",
  "tlp": 2,
  "message": "optional message",
  "parameters": {
    "key": "value"
  }
}
```

The service automatically detects format based on presence of `attributes` field.

**Sources:** [app/org/thp/cortex/services/JobSrv.scala:184-278]()

## Performance Considerations

### Caching Strategy

Job results are cached by default ([conf/reference.conf:6-10]()):
- Cache duration: configurable per worker (`jobCache` field) or global (`cache.job` = 10 minutes)
- Cache key: MD5 hash of `workerId|dataType|tlp|data|parameters`
- Cache lookup: [app/org/thp/cortex/services/JobSrv.scala:348-380]()

Clients can bypass cache with `force=true` parameter.

**Sources:** [conf/reference.conf:6-10](), [app/org/thp/cortex/services/JobSrv.scala:348-380]()

### Pagination Best Practices

For large result sets:
1. Use `range` parameter instead of `all`
2. Implement client-side pagination with appropriate page size (default: 50, configurable via `search.pagesize`)
3. Use `sort` parameter to ensure consistent ordering across pages

**Sources:** [conf/reference.conf:43-46](), [app/org/thp/cortex/services/JobSrv.scala:150-166]()

### Async Job Execution

Job execution is asynchronous:
1. `POST /api/analyzer/:id/run` returns immediately with job ID and `Waiting` status
2. Job execution occurs in background thread pool ([conf/reference.conf:102-109]())
3. Client polls or waits for completion using `/api/job/:id` or `/api/job/:id/waitreport`

The execution flow is orchestrated by `JobRunnerSrv` ([app/org/thp/cortex/services/JobRunnerSrv.scala:218-281]()).

**Sources:** [app/org/thp/cortex/controllers/JobCtrl.scala:82-88](), [app/org/thp/cortex/services/JobSrv.scala:317-325](), [conf/reference.conf:102-109]()

---

