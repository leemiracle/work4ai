<!-- source: DeepWiki mcp.deepwiki.com · repo TheHive-Project/Cortex · page 4 Core Concepts · fetched 2026-11-19 -->

# Core Concepts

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

This page introduces the fundamental concepts and building blocks of Cortex. Understanding these core concepts is essential for using, configuring, and extending Cortex. This page provides a high-level overview of each concept and explains how they relate to one another.

For detailed information on specific concepts, refer to the child pages:
- Observable data types and processing: [4.1](#4.1)
- Worker types and configuration: [4.2](#4.2)
- Job execution flow: [4.3](#4.3)
- Report structure and artifacts: [4.4](#4.4)
- Multi-tenancy implementation: [4.5](#4.5)
- Access control model: [4.6](#4.6)

For architectural details about the services that implement these concepts, see [3.2](#3.2).

---

## Core Entity Model

The following diagram shows the primary entities in Cortex and their relationships, mapping conceptual names to actual code entities.

```mermaid
erDiagram
    Organization ||--o{ User : "contains"
    Organization ||--o{ Worker : "has instances"
    Organization ||--o{ Job : "owns"
    
    User ||--o{ Job : "creates"
    User {
        string id
        string login
        string organization
        enum roles
        string apiKey
    }
    
    Worker ||--o{ Job : "executes"
    Worker {
        string workerDefinitionId
        string name
        enum type
        array dataTypeList
        json configuration
        int rate
        enum rateUnit
        int jobCache
    }
    
    WorkerDefinition ||--o{ Worker : "template_for"
    WorkerDefinition {
        string id
        string name
        enum type
        array dataTypeList
        string command
        string dockerImage
        json baseConfiguration
    }
    
    Job ||--o| Report : "produces"
    Job {
        string workerId
        enum status
        string dataType
        string data
        string attachment
        int tlp
        int pap
        json parameters
        string cacheTag
    }
    
    Report ||--o{ Artifact : "extracts"
    Report {
        string summary
        string full
        string operations
    }
    
    Artifact {
        string dataType
        string data
        string attachment
        array tags
        int tlp
    }
    
    Organization {
        string id
        string name
        enum status
    }
```

**Sources:** [app/org/thp/cortex/models/Job.scala:1-68](), [app/org/thp/cortex/models/Worker.scala:1-69](), [app/org/thp/cortex/services/JobSrv.scala:1-391]()

---

## Observables

**Observables** are pieces of data that require analysis or action. They are the primary input to Cortex and represent indicators that may be associated with security incidents or threat intelligence.

### Data Types

Each observable has a `dataType` field that determines which workers can process it. Common data types include:

| Data Type | Description | Example |
|-----------|-------------|---------|
| `ip` | IPv4 or IPv6 address | `192.168.1.1` |
| `domain` | DNS domain name | `example.com` |
| `url` | Web address | `https://example.com/path` |
| `fqdn` | Fully qualified domain name | `mail.example.com` |
| `mail` | Email address | `user@example.com` |
| `hash` | File hash (MD5, SHA1, SHA256) | `5d41402abc4b2a76...` |
| `file` | File attachment | Binary file content |
| `filename` | File name | `malware.exe` |
| `registry` | Windows registry key | `HKEY_LOCAL_MACHINE\...` |
| `regexp` | Regular expression pattern | `.*\.exe$` |
| `other` | Custom data type | Any string data |

### Observable Representation

In the job creation API, observables are provided as either:
- **String data**: Stored in `Job.data` field [app/org/thp/cortex/models/Job.scala:27]()
- **File attachment**: Stored in `Job.attachment` field [app/org/thp/cortex/models/Job.scala:28]()

**Sources:** [app/org/thp/cortex/models/Job.scala:17-39](), [app/org/thp/cortex/services/JobSrv.scala:184-278]()

---

## Workers

**Workers** are the analysis and response engines in Cortex. They process observables and produce results. There are two types of workers, distinguished by the `WorkerType` enum [app/org/thp/cortex/models/Worker.scala:23-26]():

### Worker Types

```mermaid
graph TB
    subgraph "WorkerType Enum"
        WT["WorkerType<br/>(scala enum)"]
        WT --> Analyzer["analyzer"]
        WT --> Responder["responder"]
    end
    
    subgraph "Analyzer Behavior"
        Analyzer --> AnalyzeAction["Analyzes observables<br/>Returns report with findings"]
        Analyzer --> AnalyzeCache["Results cached by default"]
        Analyzer --> AnalyzeData["Accepts: string or file data"]
    end
    
    subgraph "Responder Behavior"
        Responder --> RespondAction["Takes action on observables<br/>Executes response operations"]
        Responder --> RespondCache["No caching (always runs)"]
        Responder --> RespondData["Accepts: JSON object data"]
    end
```

### Worker Definition vs Worker Instance

Cortex distinguishes between:

- **WorkerDefinition**: Immutable template discovered from catalogs [app/org/thp/cortex/services/WorkerSrv.scala:45]()
  - Contains `command` for process-based execution
  - Contains `dockerImage` for container-based execution
  - Defines supported `dataTypeList`
  - Provides `baseConfiguration` template

- **Worker**: Organization-specific instance [app/org/thp/cortex/models/Worker.scala:65-68]()
  - Created by enabling a WorkerDefinition for an organization
  - Contains organization-specific `configuration`
  - Includes rate limiting (`rate`, `rateUnit`) [app/org/thp/cortex/models/Worker.scala:42-43]()
  - Includes cache settings (`jobCache`) [app/org/thp/cortex/models/Worker.scala:44]()

**Sources:** [app/org/thp/cortex/models/Worker.scala:23-69](), [app/org/thp/cortex/services/WorkerSrv.scala:51-67]()

---

## Jobs

**Jobs** represent the execution of a worker on a specific observable. They are the central entity in Cortex's operation, managed by `JobSrv` [app/org/thp/cortex/services/JobSrv.scala:26-391]().

### Job Lifecycle States

```mermaid
stateDiagram-v2
    [*] --> Waiting: Job created
    Waiting --> InProgress: Runner starts execution
    InProgress --> Success: Worker returns success=true
    InProgress --> Failure: Worker returns success=false or error
    Success --> [*]
    Failure --> [*]
    Waiting --> Deleted: Admin deletes job
    InProgress --> Deleted: Admin deletes job
    Success --> Deleted: Admin deletes job
    Failure --> Deleted: Admin deletes job
    
    note right of Waiting
        JobStatus.Waiting
        Job queued for execution
    end note
    
    note right of InProgress
        JobStatus.InProgress
        Worker is running
    end note
    
    note right of Success
        JobStatus.Success
        Report created
    end note
    
    note right of Failure
        JobStatus.Failure
        errorMessage set
    end note
```

### Job Model Fields

The `Job` class [app/org/thp/cortex/models/Job.scala:49-67]() contains:

| Field | Type | Description |
|-------|------|-------------|
| `workerId` | String | Reference to Worker instance |
| `workerDefinitionId` | String | Reference to WorkerDefinition template |
| `status` | JobStatus enum | Current execution state |
| `dataType` | String | Type of observable being analyzed |
| `data` | Optional String | Observable content (for string types) |
| `attachment` | Optional Attachment | Observable content (for files) |
| `tlp` | Long | Traffic Light Protocol level (0-4) |
| `pap` | Long | Permissible Actions Protocol level (0-4) |
| `parameters` | JSON Object | Worker-specific parameters |
| `cacheTag` | String | MD5 hash for cache lookup |
| `startDate` | Optional Date | When execution began |
| `endDate` | Optional Date | When execution completed |
| `errorMessage` | Optional String | Failure reason |

### Job Creation Flow

```mermaid
sequenceDiagram
    participant User
    participant JobCtrl as "JobCtrl<br/>(Controller)"
    participant JobSrv as "JobSrv<br/>(Service)"
    participant WorkerSrv
    participant JobRunnerSrv
    
    User->>JobCtrl: POST /api/analyzer/:id/run
    JobCtrl->>JobSrv: create(workerId, fields)
    JobSrv->>WorkerSrv: getForUser(userId, workerId)
    WorkerSrv-->>JobSrv: Worker instance
    
    JobSrv->>JobSrv: findSimilarJob()
    alt Cache hit
        JobSrv-->>User: Cached job (fromCache=true)
    else Cache miss
        JobSrv->>JobSrv: isUnderRateLimit()
        alt Rate limit exceeded
            JobSrv-->>User: RateLimitExceeded error
        else Under limit
            JobSrv->>JobSrv: createSrv[Job](fields)
            JobSrv->>JobRunnerSrv: run(worker, job)
            JobSrv-->>User: Job (status=Waiting)
            Note over JobRunnerSrv: Async execution begins
        end
    end
```

**Sources:** [app/org/thp/cortex/models/Job.scala:1-68](), [app/org/thp/cortex/services/JobSrv.scala:213-331](), [app/org/thp/cortex/controllers/JobCtrl.scala:82-88]()

---

## Reports and Artifacts

### Reports

When a job completes successfully, it produces a **Report** [app/org/thp/cortex/services/JobRunnerSrv.scala:167-216](). Reports have a structured format:

| Field | Description |
|-------|-------------|
| `success` | Boolean indicating if analysis succeeded |
| `summary` | JSON object with key findings (displayed in UI) |
| `full` | JSON object with complete analysis details |
| `operations` | Array of operations performed by responders |
| `artifacts` | Array of extracted observables |

### Artifacts

**Artifacts** are new observables extracted from a job's analysis. For example:
- An IP address extracted from a URL analysis
- A domain extracted from a malware file analysis
- A hash extracted from a PCAP file

Each artifact has:
- `dataType`: Type of the extracted observable
- `data` or `attachment`: The observable content
- `tags`: Classification tags
- `tlp`: Traffic Light Protocol level
- `message`: Description of the artifact

Artifacts enable chaining analyses: artifacts from one job can be submitted as new observables for further analysis.

**Sources:** [app/org/thp/cortex/services/JobRunnerSrv.scala:167-216](), [conf/routes:36]()

---

## Organizations and Multi-Tenancy

### Organization Model

Cortex implements multi-tenancy through **Organizations**. Every user, worker, and job belongs to exactly one organization, providing complete resource isolation.

```mermaid
graph TB
    subgraph "Special Organization"
        CortexOrg["Organization: 'cortex'<br/>(Reserved for superAdmin)"]
    end
    
    subgraph "Organization 1"
        Org1["Organization: 'company-a'"]
        Org1 --> Users1["Users:<br/>alice@company-a<br/>bob@company-a"]
        Org1 --> Workers1["Workers:<br/>VirusTotal_1_0<br/>AbuseIPDB_1_0"]
        Org1 --> Jobs1["Jobs:<br/>job-001<br/>job-002"]
        Org1 --> Config1["Worker Configs:<br/>API keys<br/>Rate limits"]
    end
    
    subgraph "Organization 2"
        Org2["Organization: 'company-b'"]
        Org2 --> Users2["Users:<br/>charlie@company-b"]
        Org2 --> Workers2["Workers:<br/>VirusTotal_1_0<br/>Shodan_1_0"]
        Org2 --> Jobs2["Jobs:<br/>job-003"]
        Org2 --> Config2["Worker Configs:<br/>Different API keys<br/>Different limits"]
    end
    
    CortexOrg -.->|"superAdmin manages all"| Org1
    CortexOrg -.->|"superAdmin manages all"| Org2
```

### Resource Isolation

Organizations provide isolation at every level:

1. **Users**: Scoped to organization via `User.organization` field
2. **Workers**: Created per-organization with `Worker.parentId = organizationId`
3. **Jobs**: Filtered by organization via `Job.organization` field [app/org/thp/cortex/services/JobSrv.scala:158-166]()
4. **API Access**: User can only access resources in their organization

### Special "cortex" Organization

The organization named `"cortex"` is reserved for `superAdmin` users only. Users in this organization can:
- Manage all other organizations
- Access system-wide settings
- View all jobs and workers across organizations

**Sources:** [app/org/thp/cortex/services/JobSrv.scala:95-100](), [app/org/thp/cortex/services/JobSrv.scala:153-166](), [app/org/thp/cortex/services/WorkerSrv.scala:71-82]()

---

## Users, Roles, and Permissions

### Role Hierarchy

Cortex implements role-based access control (RBAC) with four roles defined in the `Roles` object:

```mermaid
graph TB
    SuperAdmin["superAdmin<br/>(Highest privilege)"]
    OrgAdmin["orgAdmin"]
    Analyze["analyze"]
    Read["read<br/>(Lowest privilege)"]
    
    SuperAdmin --> SuperAdminPerms["- Manage all organizations<br/>- Create/delete organizations<br/>- Manage all users<br/>- Scan worker catalogs"]
    
    OrgAdmin --> OrgAdminPerms["- Manage org users<br/>- Enable/disable workers<br/>- Configure workers<br/>- Delete jobs"]
    
    Analyze --> AnalyzePerms["- Create jobs<br/>- Run analyzers/responders<br/>- Delete own jobs"]
    
    Read --> ReadPerms["- View jobs<br/>- View reports<br/>- View workers"]
    
    SuperAdmin -.->|"Includes all permissions of"| OrgAdmin
    OrgAdmin -.->|"Includes all permissions of"| Analyze
    Analyze -.->|"Includes all permissions of"| Read
```

### Permission Enforcement

Controllers use the `Authenticated` helper to enforce role requirements [app/org/thp/cortex/controllers/JobCtrl.scala:39-67]():

| Route | Required Role | Example |
|-------|---------------|---------|
| `GET /api/job` | `read` | `authenticated(Roles.read)` |
| `POST /api/analyzer/:id/run` | `analyze` | `authenticated(Roles.analyze)` |
| `POST /api/organization/analyzer/:id` | `orgAdmin` | `authenticated(Roles.orgAdmin)` |
| `POST /api/analyzerdefinition/scan` | `orgAdmin`, `superAdmin` | `authenticated(Roles.orgAdmin, Roles.superAdmin)` |

### User Authentication

Users authenticate via one of five methods (see [7.1](#7.1) for details):
- Local (username/password)
- LDAP
- Active Directory
- OAuth2/SSO
- API Key

After authentication, the user's `roles` array determines their permissions.

**Sources:** [app/org/thp/cortex/controllers/JobCtrl.scala:39-88](), [app/org/thp/cortex/controllers/AnalyzerCtrl.scala:29-89](), [conf/routes:1-114]()

---

## Concept Interactions

The following diagram shows how these concepts interact during a typical analysis workflow:

```mermaid
sequenceDiagram
    participant U as "User<br/>(alice@company-a)"
    participant O as "Organization<br/>(company-a)"
    participant W as "Worker<br/>(VirusTotal_1_0)"
    participant J as "Job"
    participant R as "Report"
    participant A as "Artifact"
    
    Note over U,O: User belongs to Organization
    U->>O: Request to analyze IP 1.2.3.4
    O->>W: Find Worker for dataType=ip
    W-->>O: VirusTotal supports ip
    
    O->>J: Create Job(worker=VirusTotal, data=1.2.3.4)
    Note over J: status=Waiting
    J->>J: Check cache (cacheTag lookup)
    alt Cache miss
        J->>J: Check rate limit
        J->>W: Execute worker
        Note over J: status=InProgress
        W-->>J: output.json
        J->>R: Create Report
        Note over J: status=Success
        R->>A: Extract Artifacts
        Note over A: New observables: domains, urls
    end
    
    J-->>U: Job result with Report
    U->>A: View extracted Artifacts
    U->>O: Submit Artifacts for new analysis
```

**Sources:** [app/org/thp/cortex/services/JobSrv.scala:280-331](), [app/org/thp/cortex/services/JobRunnerSrv.scala:218-281]()

---

## Code Entity Reference

The following table maps core concepts to their primary code entities:

| Concept | Primary Class | Model Class | Service Class | Controller | Route Prefix |
|---------|---------------|-------------|---------------|------------|--------------|
| Job | `Job` | `JobModel` | `JobSrv` | `JobCtrl` | `/api/job` |
| Analyzer | `Worker` | `WorkerModel` | `WorkerSrv` | `AnalyzerCtrl` | `/api/analyzer` |
| Responder | `Worker` | `WorkerModel` | `WorkerSrv` | `ResponderCtrl` | `/api/responder` |
| Report | `Report` | `ReportModel` | `JobSrv` | `JobCtrl` | `/api/job/:id/report` |
| Artifact | `Artifact` | `ArtifactModel` | `JobSrv` | `JobCtrl` | `/api/job/:id/artifacts` |
| Organization | `Organization` | `OrganizationModel` | `OrganizationSrv` | `OrganizationCtrl` | `/api/organization` |
| User | `User` | `UserModel` | `UserSrv` | `UserCtrl` | `/api/user` |

**Sources:** [app/org/thp/cortex/models/Job.scala:42-47](), [app/org/thp/cortex/models/Worker.scala:50-63](), [app/org/thp/cortex/services/JobSrv.scala:26-40](), [app/org/thp/cortex/services/WorkerSrv.scala:25-39](), [conf/routes:1-114]()

---

