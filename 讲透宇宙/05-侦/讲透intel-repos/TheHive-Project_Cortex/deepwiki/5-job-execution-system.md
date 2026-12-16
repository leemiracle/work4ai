<!-- source: DeepWiki mcp.deepwiki.com · repo TheHive-Project/Cortex · page 5 Job Execution System · fetched 2026-11-19 -->

# Job Execution System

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



The Job Execution System is the core component of Cortex that orchestrates the execution of analyzers and responders against observables. This system handles the complete lifecycle from job creation, through cache checking and rate limiting, to runner selection, execution, and result extraction. The system supports three execution environments (Process, Docker, Kubernetes) with automatic fallback logic and comprehensive error handling.

For information about creating jobs via the API, see [Job Management API](#8.1). For worker configuration and management, see [Worker Management](#6). For understanding observables and data types, see [Observables & Data Types](#4.1).

---

## System Architecture

The job execution system is composed of several key services working together to manage the complete job lifecycle:

```mermaid
graph TB
    subgraph "Job Creation Layer"
        JobCtrl["JobCtrl<br/>(HTTP Controller)"]
        JobSrv["JobSrv<br/>(Job Service)"]
    end
    
    subgraph "Job Validation & Optimization"
        CacheCheck["findSimilarJob()<br/>Cache Lookup"]
        RateLimit["isUnderRateLimit()<br/>Rate Limiter"]
    end
    
    subgraph "Execution Orchestration"
        JobRunnerSrv["JobRunnerSrv<br/>(Execution Coordinator)"]
        PrepareFolder["prepareJobFolder()<br/>Environment Setup"]
    end
    
    subgraph "Runner Selection"
        RunnerSelect{"Runner Selection<br/>Logic"}
        K8sRunner["K8sJobRunnerSrv"]
        DockerRunner["DockerJobRunnerSrv"]
        ProcessRunner["ProcessJobRunnerSrv"]
    end
    
    subgraph "Result Processing"
        ExtractReport["extractReport()<br/>Parse output.json"]
        CreateReport["Create Report<br/>ReportModel"]
        CreateArtifacts["Create Artifacts<br/>ArtifactModel"]
    end
    
    subgraph "Data Store"
        ES[("Elasticsearch<br/>Job/Report/Artifact")]
        FileSystem[("Job Directory<br/>input/output folders")]
    end
    
    JobCtrl -->|"createAnalyzerJob()<br/>createResponderJob()"| JobSrv
    JobSrv -->|"create()"| CacheCheck
    CacheCheck -->|"Cache Miss"| RateLimit
    CacheCheck -->|"Cache Hit"| Return["Return Cached Job"]
    RateLimit -->|"Under Limit"| JobSrv
    RateLimit -->|"Exceeded"| Error["RateLimitExceeded"]
    JobSrv -->|"createSrv[Job]"| ES
    JobSrv -->|"run(worker, job)"| JobRunnerSrv
    JobRunnerSrv --> PrepareFolder
    PrepareFolder --> FileSystem
    PrepareFolder --> RunnerSelect
    RunnerSelect -->|"Has dockerImage<br/>& K8s available"| K8sRunner
    RunnerSelect -->|"Has dockerImage<br/>& Docker available"| DockerRunner
    RunnerSelect -->|"Has command"| ProcessRunner
    K8sRunner --> FileSystem
    DockerRunner --> FileSystem
    ProcessRunner --> FileSystem
    K8sRunner --> ExtractReport
    DockerRunner --> ExtractReport
    ProcessRunner --> ExtractReport
    ExtractReport --> CreateReport
    CreateReport --> ES
    CreateReport --> CreateArtifacts
    CreateArtifacts --> ES
```

**Sources:** [app/org/thp/cortex/services/JobSrv.scala:1-391](), [app/org/thp/cortex/services/JobRunnerSrv.scala:1-307](), [app/org/thp/cortex/controllers/JobCtrl.scala:1-186]()

---

## Job Entity Model

The `Job` entity represents a single execution of a worker (analyzer or responder) against an observable. Jobs progress through distinct states and maintain comprehensive metadata about the execution.

### Job Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `workerDefinitionId` | String | Immutable reference to the worker definition |
| `workerId` | String | Specific worker instance ID |
| `workerName` | String | Human-readable worker name |
| `organization` | String | Organization owning this job |
| `status` | JobStatus | Current state: Waiting, InProgress, Success, Failure, Deleted |
| `startDate` | Date (optional) | When execution began |
| `endDate` | Date (optional) | When execution completed |
| `dataType` | String | Observable type (ip, domain, file, hash, etc.) |
| `data` | String (optional) | String-based observable data |
| `attachment` | Attachment (optional) | File-based observable data |
| `tlp` | Long | Traffic Light Protocol level (0-3) |
| `pap` | Long | Permissible Actions Protocol level (0-3) |
| `message` | String (optional) | User-provided message |
| `parameters` | JsObject | Worker-specific parameters |
| `cacheTag` | String (optional) | MD5 hash for cache lookup |
| `fromCache` | Boolean (optional) | Indicates if result was cached |
| `errorMessage` | String (optional) | Failure reason if status is Failure |
| `input` | String (optional) | Copy of input data sent to worker |

**Sources:** [app/org/thp/cortex/models/Job.scala:1-68]()

### Job Status Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Waiting: Job Created
    Waiting --> InProgress: Runner Starts Execution
    InProgress --> Success: Worker Returns Success
    InProgress --> Failure: Worker Returns Failure/Timeout/Error
    Success --> [*]
    Failure --> [*]
    Waiting --> Deleted: User Deletes Job
    InProgress --> Deleted: User Deletes Job
    Success --> Deleted: User Deletes Job
    Failure --> Deleted: User Deletes Job
    Deleted --> [*]
    
    note right of Waiting: Job is queued<br/>Cached job may be returned instead
    note right of InProgress: syncStartJob() updates status<br/>Job folder prepared<br/>Runner executing
    note right of Success: Report and Artifacts created<br/>Result cached for reuse
    note right of Failure: errorMessage populated<br/>No report created
```

**Sources:** [app/org/thp/cortex/models/Job.scala:11-15](), [app/org/thp/cortex/services/JobRunnerSrv.scala:285-306]()

---

## Job Creation and Validation Flow

Job creation involves multiple validation and optimization steps before execution begins. The `JobSrv.create()` method coordinates these steps.

### Creation Entry Points

Jobs can be created through two controller methods:

1. **`JobCtrl.createAnalyzerJob(workerId)`** - For analyzer jobs with string or file observables [app/org/thp/cortex/controllers/JobCtrl.scala:82-88]()
2. **`JobCtrl.createResponderJob(workerId)`** - For responder jobs with JSON data [app/org/thp/cortex/controllers/JobCtrl.scala:69-80]()

Both methods invoke `JobSrv.create(workerId, fields)` which performs worker lookup and delegates to the main creation logic.

### Cache Checking Mechanism

Before creating a new job, the system checks if a similar job was recently executed using `findSimilarJob()`:

```mermaid
graph TB
    Start["findSimilarJob()"] --> ComputeTag["Compute cacheTag<br/>MD5(workerId|dataType|tlp|data|parameters)"]
    ComputeTag --> CheckForce{"force=true<br/>or cache=0<br/>or responder?"}
    CheckForce -->|"Yes"| BypassCache["Return Left(cacheTag)<br/>Skip cache lookup"]
    CheckForce -->|"No"| QueryES["Query Elasticsearch<br/>cacheTag match<br/>status != Failure/Deleted<br/>startDate within cache period"]
    QueryES --> FindJob{"Job Found?"}
    FindJob -->|"Yes"| ReturnCached["Return Right(job)<br/>Set fromCache=true"]
    FindJob -->|"No"| BypassCache
    
    style ComputeTag fill:#f9f9f9
    style ReturnCached fill:#f9f9f9
```

**Key Implementation Details:**

- **Cache Tag Calculation:** [app/org/thp/cortex/services/JobSrv.scala:356-359]()
  ```
  cacheTag = MD5("${workerId}|${dataType}|${tlp}|${data/attachmentId}|${parameters}")
  ```

- **Cache Duration:** Determined by `worker.jobCache()` (worker-specific) or global `cache.job` configuration (default 10 minutes) [conf/reference.conf:6-10](), [app/org/thp/cortex/services/JobSrv.scala:360]()

- **Cache Bypass Conditions:** [app/org/thp/cortex/services/JobSrv.scala:361-363]()
  - `force` parameter is true
  - Cache duration is 0
  - Worker type is responder (responders always execute)

- **Query Logic:** [app/org/thp/cortex/services/JobSrv.scala:371-374]()
  - Match on `cacheTag`
  - Exclude jobs with status `Failure` or `Deleted`
  - Only include jobs where `startDate >= (now - cacheDuration)`

**Sources:** [app/org/thp/cortex/services/JobSrv.scala:348-380]()

### Rate Limiting

After cache checking, the system verifies that the worker is under its rate limit using `isUnderRateLimit()`:

```mermaid
graph TB
    Start["isUnderRateLimit(worker)"] --> HasRate{"worker.rate<br/>defined?"}
    HasRate -->|"No"| AllowUnlimited["Return true<br/>No rate limit"]
    HasRate -->|"Yes"| GetUnit["Get worker.rateUnit<br/>(Second/Minute/Hour/Day/Month)"]
    GetUnit --> Query["Query Job Stats<br/>createdAt >= (now - rateUnit)<br/>workerId = worker.id"]
    Query --> Count["Get job count<br/>within time window"]
    Count --> Compare{"count < rate?"}
    Compare -->|"Yes"| Allow["Return true<br/>Under limit"]
    Compare -->|"No"| Deny["Return false<br/>Rate limit exceeded"]
    
    style Allow fill:#f9f9f9
    style Deny fill:#f9f9f9
```

**Implementation Details:**

- **Rate Check Query:** [app/org/thp/cortex/services/JobSrv.scala:338-345]()
  - Counts jobs created within the time window specified by `rateUnit`
  - Time window calculated as: `now - (rateUnit.id * 1000)` milliseconds
  - `rateUnit.id` represents seconds (e.g., RateUnit.Minute = 60)

- **Rate Limit Exception:** If limit is exceeded, `RateLimitExceeded(worker)` exception is thrown [app/org/thp/cortex/services/JobSrv.scala:327]()

**Sources:** [app/org/thp/cortex/services/JobSrv.scala:333-346](), [app/org/thp/cortex/models/Worker.scala:13-21]()

### Job Creation Steps

Once validation passes, the job is created and immediately queued for execution:

1. **Create Job Entity:** [app/org/thp/cortex/services/JobSrv.scala:297-316]()
   - Build `Fields` with job attributes
   - Set `status` to `JobStatus.Waiting`
   - Store `cacheTag` for future lookups
   - Store data as either `data` field (string) or `attachment` field (file)

2. **Persist to Elasticsearch:** [app/org/thp/cortex/services/JobSrv.scala:317]()
   - `createSrv[JobModel, Job](jobModel, fieldWithData)`

3. **Trigger Execution:** [app/org/thp/cortex/services/JobSrv.scala:318-324]()
   - Call `jobRunnerSrv.run(worker, job)` asynchronously
   - Log completion or failure

**Sources:** [app/org/thp/cortex/services/JobSrv.scala:280-331]()

---

## Job Execution Orchestration

The `JobRunnerSrv` service orchestrates job execution across different runner types. It handles environment preparation, runner selection, execution monitoring, and result extraction.

### Execution Context Selection

Jobs execute in dedicated thread pools based on worker type:

- **Analyzer Jobs:** Execute in `analyzer` dispatcher [app/org/thp/cortex/services/JobRunnerSrv.scala:41]()
- **Responder Jobs:** Execute in `responder` dispatcher [app/org/thp/cortex/services/JobRunnerSrv.scala:42]()

Dispatcher configurations in `reference.conf`:
```
analyzer.fork-join-executor {
  parallelism-min = 2
  parallelism-factor = 2.0
  parallelism-max = 4
}
responder.fork-join-executor {
  parallelism-min = 2
  parallelism-factor = 2.0
  parallelism-max = 4
}
```

**Sources:** [app/org/thp/cortex/services/JobRunnerSrv.scala:219-225](), [conf/reference.conf:98-125]()

### Job Folder Preparation

Before execution, `prepareJobFolder()` creates a temporary directory structure for the job:

```mermaid
graph TB
    Start["prepareJobFolder(worker, job)"] --> CreateTemp["Create temp directory<br/>jobDirectory/cortex-job-{jobId}-*"]
    CreateTemp --> CreateDirs["Create subdirectories<br/>input/ and output/"]
    CreateDirs --> HasAttachment{"job.attachment<br/>exists?"}
    HasAttachment -->|"Yes"| SaveFile["Download attachment to<br/>input/attachment*<br/>via attachmentSrv.source()"]
    HasAttachment -->|"No"| BuildArtifact["Build artifact JSON<br/>with job.data"]
    SaveFile --> BuildFileArtifact["Build artifact JSON<br/>file, filename, contentType"]
    BuildFileArtifact --> MergeConfig
    BuildArtifact --> MergeConfig["Merge configurations<br/>workerDefinition.config<br/>+ worker.config<br/>+ proxy settings"]
    MergeConfig --> HandleCACerts{"worker.config.cacerts<br/>defined?"}
    HandleCACerts -->|"Yes"| WriteCACerts["Write to<br/>input/cacerts"]
    HandleCACerts -->|"No"| BuildInput
    WriteCACerts --> BuildInput["Build input.json<br/>data/file + dataType + tlp + pap<br/>+ message + parameters + config"]
    BuildInput --> WriteInput["Write to<br/>input/input.json"]
    WriteInput --> Return["Return jobFolder path"]
    
    style CreateTemp fill:#f9f9f9
    style WriteInput fill:#f9f9f9
```

**Folder Structure:**
```
{jobDirectory}/cortex-job-{jobId}-{random}/
  ├── input/
  │   ├── input.json          # Worker input specification
  │   ├── cacerts             # Optional custom CA certificates
  │   └── attachment*         # Optional file attachment
  └── output/
      └── output.json         # Worker output (created by worker)
```

**Input JSON Structure:**

The `input.json` file contains all data needed for worker execution:

```json
{
  "data": "observable_data",              // For string observables (analyzers)
  "data": { ... },                        // For JSON observables (responders)
  "file": "attachment12345",              // For file observables
  "filename": "malware.exe",              // Original filename
  "contentType": "application/x-dosexec", // MIME type
  "dataType": "file",                     // Observable type
  "tlp": 2,                               // Traffic Light Protocol
  "pap": 2,                               // Permissible Actions Protocol
  "message": "User message",              // Optional message
  "parameters": { ... },                  // Worker-specific parameters
  "config": {                             // Merged configuration
    "key": "api_key",
    "proxy": {
      "http": "http://proxy:8080",
      "https": "https://proxy:8080"
    }
  }
}
```

**Sources:** [app/org/thp/cortex/services/JobRunnerSrv.scala:93-165]()

### Job Status Update to InProgress

Before runner execution begins, the job status is synchronously updated to `InProgress`:

```scala
syncStartJob(job) // Blocking call
  updates:
    status = JobStatus.InProgress
    startDate = new Date()
  with: ModifyConfig(retryOnConflict = 0, seqNoAndPrimaryTerm)
```

This ensures that:
- Only one worker instance processes the job (via optimistic locking)
- Job appears as "running" in the UI immediately
- Start time is accurately recorded

**Sources:** [app/org/thp/cortex/services/JobRunnerSrv.scala:229](), [app/org/thp/cortex/services/JobRunnerSrv.scala:285-293]()

---

## Runner Selection and Execution

The `JobRunnerSrv.run()` method implements a fallback chain to select the appropriate runner based on worker configuration and system availability.

### Runner Selection Logic

```mermaid
graph TB
    Start["run(worker, job)"] --> PrepFolder["prepareJobFolder()"]
    PrepFolder --> IterRunners["Iterate configured runners<br/>(default: kubernetes, docker, process)"]
    
    IterRunners --> TryK8s{"Runner = 'kubernetes'<br/>& K8s available?"}
    TryK8s -->|"Yes"| CheckK8sImage{"worker.dockerImage<br/>defined?"}
    CheckK8sImage -->|"Yes"| ExecK8s["k8sJobRunnerSrv.run()<br/>Execute in Kubernetes"]
    CheckK8sImage -->|"No"| LogK8sSkip["Log: can't run with k8s<br/>(no image)"]
    TryK8s -->|"No"| TryDocker
    
    TryDocker{"Runner = 'docker'<br/>& Docker available?"}
    TryDocker -->|"Yes"| CheckDockerImage{"worker.dockerImage<br/>defined?"}
    CheckDockerImage -->|"Yes"| ExecDocker["dockerJobRunnerSrv.run()<br/>Execute in Docker"]
    CheckDockerImage -->|"No"| LogDockerSkip["Log: can't run with docker<br/>(no image)"]
    TryDocker -->|"No"| TryProcess
    
    TryProcess{"Runner = 'process'?"}
    TryProcess -->|"Yes"| CheckCommand{"worker.command<br/>defined?"}
    CheckCommand -->|"Yes"| ExecProcess["processJobRunnerSrv.run()<br/>Execute as process"]
    CheckCommand -->|"No"| LogProcessSkip["Log: can't run with process<br/>(no command)"]
    TryProcess -->|"No"| LogUnknown["Log: Unknown runner"]
    
    LogK8sSkip --> TryDocker
    LogDockerSkip --> TryProcess
    LogProcessSkip --> NextRunner
    LogUnknown --> NextRunner
    
    NextRunner{"More runners<br/>to try?"}
    NextRunner -->|"Yes"| IterRunners
    NextRunner -->|"No"| ThrowError["Throw BadRequestError<br/>'Worker cannot be run'"]
    
    ExecK8s --> Success["Execution succeeded"]
    ExecDocker --> Success
    ExecProcess --> Success
    
    Success --> ExtractReport["extractReport()"]
    ThrowError --> EndJobFailure["endJob(Failure)"]
    ExtractReport --> EndJobStatus["endJob(Success/Failure)"]
    
    style ExecK8s fill:#f9f9f9
    style ExecDocker fill:#f9f9f9
    style ExecProcess fill:#f9f9f9
```

**Runner Priority and Configuration:**

The runner order is configurable via `job.runners` in `reference.conf`:
```
job.runners = [kubernetes, docker, process]
```

Each runner is only included if it's available:
- **Kubernetes:** `k8sJobRunnerSrv.isAvailable` checks for configured cluster
- **Docker:** `dockerJobRunnerSrv.isAvailable` checks for Docker daemon
- **Process:** Always available if cortexutils is installed

**Sources:** [app/org/thp/cortex/services/JobRunnerSrv.scala:218-281](), [app/org/thp/cortex/services/JobRunnerSrv.scala:46-66](), [conf/reference.conf:12-18]()

### Execution Environments

Each runner type implements a common pattern:

1. **Kubernetes Runner:** Creates Kubernetes Job with PVC mount [See section 5.5](#5.5)
2. **Docker Runner:** Creates Docker container with volume mount [See section 5.4](#5.4)  
3. **Process Runner:** Executes local command with job folder [See section 5.3](#5.3)

All runners must ensure:
- Job folder `input/` is readable by worker
- Job folder `output/` is writable by worker
- Execution respects `worker.jobTimeout()` if configured
- `output/output.json` is created with results

**Sources:** [app/org/thp/cortex/services/JobRunnerSrv.scala:232-263]()

---

## Report Extraction and Artifact Creation

After successful runner execution, `extractReport()` parses the worker's output and creates database entities.

### Output JSON Format

Workers must create `output/output.json` with the following structure:

**Success Case:**
```json
{
  "success": true,
  "summary": {
    "taxonomies": [
      {
        "level": "info",
        "namespace": "VirusTotal",
        "predicate": "Score",
        "value": "2/68"
      }
    ]
  },
  "full": {
    "results": [ ... ],
    "raw": { ... }
  },
  "artifacts": [
    {
      "dataType": "ip",
      "data": "1.2.3.4",
      "message": "C2 Server",
      "tags": ["c2", "malicious"],
      "tlp": 2
    },
    {
      "dataType": "file",
      "file": "extracted_binary",
      "filename": "payload.exe",
      "contentType": "application/x-dosexec",
      "tags": ["extracted"],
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
```

**Failure Case:**
```json
{
  "success": false,
  "errorMessage": "API key invalid or quota exceeded"
}
```

**Sources:** [app/org/thp/cortex/services/JobRunnerSrv.scala:167-216]()

### Report Extraction Flow

```mermaid
graph TB
    Start["extractReport(jobFolder, job)"] --> CheckFile{"output/output.json<br/>exists?"}
    CheckFile -->|"No"| FailNoOutput["endJob(Failure, 'no output')"]
    CheckFile -->|"Yes"| ReadFile["Read and parse JSON"]
    ReadFile --> CheckSuccess{"success = true?"}
    
    CheckSuccess -->|"No"| GetError["Extract errorMessage"]
    GetError --> FailWithError["endJob(Failure, errorMessage)"]
    
    CheckSuccess -->|"Yes"| ExtractData["Extract:<br/>- full (JsObject)<br/>- summary (JsObject)<br/>- artifacts (Seq[JsObject])<br/>- operations (Seq[JsObject])"]
    ExtractData --> CreateReport["Create Report entity<br/>Fields(full, summary, operations)"]
    CreateReport --> IterArtifacts["Iterate artifacts"]
    
    IterArtifacts --> CheckType{"artifact.dataType<br/>= 'file'?"}
    CheckType -->|"Yes"| CheckPath["Check artifact.file path<br/>exists in output/ folder<br/>and is within bounds"]
    CheckPath -->|"Valid"| SaveAttachment["Save file as attachment<br/>FileInputValue"]
    CheckPath -->|"Invalid"| SkipArtifact["Skip artifact"]
    CheckType -->|"No"| BuildFields["Build Fields from artifact"]
    
    SaveAttachment --> CreateFileArtifact["Create Artifact entity<br/>with attachment"]
    BuildFields --> CreateDataArtifact["Create Artifact entity<br/>with data"]
    CreateFileArtifact --> NextArtifact
    CreateDataArtifact --> NextArtifact
    SkipArtifact --> NextArtifact
    
    NextArtifact{"More artifacts?"}
    NextArtifact -->|"Yes"| IterArtifacts
    NextArtifact -->|"No"| Success["endJob(Success)"]
    
    Success --> UpdateJob["Update Job:<br/>status = Success<br/>endDate = now"]
    FailNoOutput --> UpdateJob
    FailWithError --> UpdateJob
    
    style CreateReport fill:#f9f9f9
    style CreateFileArtifact fill:#f9f9f9
    style CreateDataArtifact fill:#f9f9f9
```

**Key Implementation Details:**

1. **Report Creation:** [app/org/thp/cortex/services/JobRunnerSrv.scala:182-187]()
   - `full` field stores complete worker output as JSON string
   - `summary` field stores taxonomies and key findings
   - `operations` field stores TheHive actions to perform

2. **File Artifact Handling:** [app/org/thp/cortex/services/JobRunnerSrv.scala:194-202]()
   - File must exist at `output/{artifact.file}`
   - Path must be within `output/` folder (security check)
   - File is saved as attachment via `FileInputValue`

3. **Data Artifact Handling:** [app/org/thp/cortex/services/JobRunnerSrv.scala:203]()
   - All other artifact types stored with `data` field
   - Inherits `dataType`, `message`, `tags`, `tlp` from artifact object

4. **Error Handling:** [app/org/thp/cortex/services/JobRunnerSrv.scala:208-215]()
   - Report creation failure: Job marked as Failure with error message
   - Missing output file: Job marked as Failure with "no output"
   - Worker returns `success: false`: Job marked as Failure with `errorMessage`

**Sources:** [app/org/thp/cortex/services/JobRunnerSrv.scala:167-216]()

---

## Job Status Finalization

The `endJob()` method finalizes job execution by updating status and metadata:

```mermaid
graph LR
    Start["endJob(job, status, errorMessage, input)"] --> BuildFields["Build Fields:<br/>- status<br/>- endDate = now<br/>- errorMessage (if any)<br/>- input (if captured)"]
    BuildFields --> Update["updateSrv(job, fields)"]
    Update --> Persist["Persist to Elasticsearch"]
    Persist --> Return["Return updated Job"]
    
    style BuildFields fill:#f9f9f9
    style Persist fill:#f9f9f9
```

**Status Transitions:**

| Scenario | Final Status | Additional Fields |
|----------|-------------|-------------------|
| Worker output contains `"success": true` | `Success` | `endDate` |
| Worker output contains `"success": false` | `Failure` | `endDate`, `errorMessage` |
| No `output.json` created | `Failure` | `endDate`, `errorMessage: "no output"` |
| Report creation fails | `Failure` | `endDate`, `errorMessage: "Report creation failure: {error}"` |
| Runner execution throws exception | `Failure` | `endDate`, `errorMessage: "{exception.message}"`, `input: "{captured input}"` |
| Timeout exceeded | `Failure` | `endDate`, `errorMessage: "{timeout info}"` |

**Sources:** [app/org/thp/cortex/services/JobRunnerSrv.scala:295-306]()

---

## Job Folder Cleanup

After job completion (success or failure), the temporary job folder is cleaned up:

**Cleanup Conditions:**

1. **Always Cleanup** (default):
   - `job.keepJobFolder` configuration is false (default)
   - `job.parameters.keepJobFolder` is not true

2. **Never Cleanup** (debug mode):
   - Global `job.keepJobFolder = true` in configuration
   - Or `keepJobFolder: true` in job parameters

**Cleanup Implementation:**

The `deleteVisitor` walks the directory tree and deletes all files and subdirectories:

```scala
Files.walkFileTree(directory, deleteVisitor)
```

**Sources:** [app/org/thp/cortex/services/JobRunnerSrv.scala:72-91](), [app/org/thp/cortex/services/JobRunnerSrv.scala:160-164](), [app/org/thp/cortex/services/JobRunnerSrv.scala:276-280](), [conf/reference.conf:17]()

---

## Job Resumption on Startup

When Cortex starts, `JobSrv` automatically resumes jobs that were in `Waiting` status when the service stopped:

```mermaid
graph TB
    Start["runPreviousJobs()<br/>on JobSrv initialization"] --> Query["Query Elasticsearch<br/>status = Waiting"]
    Query --> IterJobs["Iterate all waiting jobs"]
    IterJobs --> GetWorker["workerSrv.get(job.workerId)"]
    GetWorker --> RunJob["jobRunnerSrv.run(worker, job)"]
    RunJob --> LogComplete["Log job completion"]
    LogComplete --> NextJob{"More jobs?"}
    NextJob -->|"Yes"| IterJobs
    NextJob -->|"No"| Complete["Initialization complete"]
    
    style Query fill:#f9f9f9
    style RunJob fill:#f9f9f9
```

**Implementation Notes:**

- Runs in `userSrv.inInitAuthContext` (system authentication context)
- Each job is executed asynchronously
- Failures are logged but don't prevent other jobs from running
- Jobs in `InProgress` status are NOT resumed (assumed orphaned/failed)

**Sources:** [app/org/thp/cortex/services/JobSrv.scala:75-93]()

---

## Timeout Handling

Job timeouts prevent workers from running indefinitely. Timeout handling differs by runner type:

### Global Timeout Configuration

```
job.timeout = 30 minutes  # Default timeout
```

Workers can override with `worker.jobTimeout` (in minutes).

### Timeout Implementation by Runner

**Docker Runner:**
```mermaid
graph LR
    Start["dockerJobRunnerSrv.run()"] --> Schedule["Schedule timeout<br/>system.scheduler.scheduleOnce(timeout)"]
    Schedule --> Execute["dockerClient.execute(container)"]
    Execute --> Racing{"Which completes<br/>first?"}
    Racing -->|"Execution"| Cancel["Cancel scheduled timeout"]
    Racing -->|"Timeout"| Stop["dockerClient.clean(container)<br/>Stop and remove container"]
    Cancel --> Return["Return success"]
    Stop --> Return
```

**Sources:** [app/org/thp/cortex/services/DockerJobRunnerSrv.scala:64-71]()

**Process Runner:**
```
Process is started with timeout parameter
If timeout exceeded, process is forcibly terminated
```

**Sources:** [app/org/thp/cortex/services/ProcessJobRunnerSrv.scala]() (specific implementation in ProcessJobRunnerSrv)

**Kubernetes Runner:**
```
Kubernetes Job is created with activeDeadlineSeconds
K8s automatically terminates pod when deadline exceeded
```

**Sources:** [app/org/thp/cortex/services/K8sJobRunnerSrv.scala]() (specific implementation in K8sJobRunnerSrv)

---

## Complete Job Execution Code Flow

This diagram maps the complete execution flow to specific code locations:

```mermaid
graph TB
    API["POST /api/analyzer/:id/run<br/>JobCtrl.createAnalyzerJob()"] --> CreateMethod["JobSrv.create(workerId, fields)<br/>[JobSrv.scala:213-278]"]
    CreateMethod --> GetWorker["workerSrv.getForUser()<br/>[JobSrv.scala:214]"]
    GetWorker --> ParseFields["Parse Fields object<br/>Extract dataType, data/attachment,<br/>tlp, pap, message, parameters<br/>[JobSrv.scala:246-265]"]
    
    ParseFields --> FindSimilar["findSimilarJob()<br/>[JobSrv.scala:348-380]"]
    FindSimilar --> CacheDec{"Cache hit?"}
    CacheDec -->|"Yes"| ReturnCached["Return cached Job<br/>fromCache=true"]
    CacheDec -->|"No"| RateCheck["isUnderRateLimit()<br/>[JobSrv.scala:333-346]"]
    
    RateCheck --> RateDec{"Under limit?"}
    RateDec -->|"No"| ThrowRate["Throw RateLimitExceeded"]
    RateDec -->|"Yes"| CreateJob["createSrv[JobModel, Job]<br/>status=Waiting<br/>[JobSrv.scala:317]"]
    
    CreateJob --> TriggerRun["jobRunnerSrv.run(worker, job)<br/>.andThen callback<br/>[JobSrv.scala:319-324]"]
    
    TriggerRun --> RunMethod["JobRunnerSrv.run()<br/>[JobRunnerSrv.scala:218-281]"]
    RunMethod --> SyncStart["syncStartJob()<br/>Update status=InProgress<br/>[JobRunnerSrv.scala:229,285-293]"]
    SyncStart --> PrepFolder["prepareJobFolder()<br/>Create temp dir, write input.json<br/>[JobRunnerSrv.scala:230,93-165]"]
    
    PrepFolder --> SelectRunner["Iterate job.runners<br/>Try K8s → Docker → Process<br/>[JobRunnerSrv.scala:232-263]"]
    SelectRunner --> RunnerExec["Selected runner.run()<br/>K8s/Docker/Process"]
    
    RunnerExec --> Extract["extractReport()<br/>[JobRunnerSrv.scala:270,167-216]"]
    Extract --> ParseOutput["Parse output/output.json<br/>[JobRunnerSrv.scala:168-174]"]
    ParseOutput --> SuccessDec{"success=true?"}
    
    SuccessDec -->|"No"| EndFail["endJob(Failure, errorMessage)<br/>[JobRunnerSrv.scala:213]"]
    SuccessDec -->|"Yes"| CreateReport["createSrv[ReportModel, Report]<br/>[JobRunnerSrv.scala:187]"]
    CreateReport --> CreateArtifacts["createSrv[ArtifactModel, Artifact]<br/>for each artifact<br/>[JobRunnerSrv.scala:189-206]"]
    CreateArtifacts --> EndSuccess["endJob(Success)<br/>[JobRunnerSrv.scala:210]"]
    
    EndSuccess --> UpdateStatus["updateSrv(job, fields)<br/>status=Success, endDate=now<br/>[JobRunnerSrv.scala:305]"]
    EndFail --> UpdateStatus
    
    UpdateStatus --> Cleanup["Delete job folder<br/>if not keepJobFolder<br/>[JobRunnerSrv.scala:278-280]"]
    
    style CreateJob fill:#f9f9f9
    style RunnerExec fill:#f9f9f9
    style CreateReport fill:#f9f9f9
    style UpdateStatus fill:#f9f9f9
```

**Sources:** [app/org/thp/cortex/services/JobSrv.scala:213-331](), [app/org/thp/cortex/services/JobRunnerSrv.scala:218-281](), [app/org/thp/cortex/controllers/JobCtrl.scala:82-88]()

---

## Key Service Dependencies

The job execution system relies on several injected services:

| Service | Purpose | Used In |
|---------|---------|---------|
| `CreateSrv` | Creates entities (Job, Report, Artifact) | JobSrv, JobRunnerSrv |
| `UpdateSrv` | Updates entities (Job status transitions) | JobRunnerSrv |
| `DeleteSrv` | Deletes jobs | JobSrv |
| `FindSrv` | Queries Elasticsearch | JobSrv (cache, rate limiting) |
| `AttachmentSrv` | Manages file attachments | JobSrv, JobRunnerSrv |
| `WorkerSrv` | Worker lookup and validation | JobSrv, JobRunnerSrv |
| `UserSrv` | User/org context and permissions | JobSrv |
| `ProcessJobRunnerSrv` | Process-based execution | JobRunnerSrv |
| `DockerJobRunnerSrv` | Docker-based execution | JobRunnerSrv |
| `K8sJobRunnerSrv` | Kubernetes-based execution | JobRunnerSrv |

**Sources:** [app/org/thp/cortex/services/JobSrv.scala:26-40](), [app/org/thp/cortex/services/JobRunnerSrv.scala:24-38]()

---

## Configuration Reference

Key configuration options for the job execution system:

| Configuration Key | Default | Description |
|------------------|---------|-------------|
| `cache.job` | `10 minutes` | Global job cache duration |
| `job.timeout` | `30 minutes` | Default job timeout |
| `job.runners` | `[kubernetes, docker, process]` | Runner priority order |
| `job.directory` | `${java.io.tmpdir}` | Base directory for job folders |
| `job.dockerDirectory` | `${job.directory}` | Directory path as seen by Docker |
| `job.keepJobFolder` | `false` | Never cleanup job folders (debug) |
| `analyzer.fork-join-executor.*` | Various | Analyzer execution thread pool |
| `responder.fork-join-executor.*` | Various | Responder execution thread pool |
| `docker.autoUpdate` | `true` | Automatically pull Docker images |
| `docker.pullImageTimeout` | `10 minutes` | Docker image pull timeout |
| `worker.updateDockerImage` | `true` | Auto-update worker Docker images on rescan |

**Sources:** [conf/reference.conf:6-18](), [conf/reference.conf:98-127]()

---

