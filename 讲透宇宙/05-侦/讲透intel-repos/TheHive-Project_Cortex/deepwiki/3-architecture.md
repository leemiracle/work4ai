<!-- source: DeepWiki mcp.deepwiki.com · repo TheHive-Project/Cortex · page 3 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [build.sbt](build.sbt)
- [project/Common.scala](project/Common.scala)
- [project/Dependencies.scala](project/Dependencies.scala)
- [project/DockerSettings.scala](project/DockerSettings.scala)
- [project/FrontEnd.scala](project/FrontEnd.scala)
- [project/PackageSettings.scala](project/PackageSettings.scala)
- [project/build.properties](project/build.properties)
- [project/plugins.sbt](project/plugins.sbt)
- [version.sbt](version.sbt)
- [www/package.json](www/package.json)

</details>



This page provides a comprehensive overview of Cortex's system architecture, including its three-tier structure, major components, technology stack, and deployment models. It describes how the frontend, backend, and data layers interact, and how the system is built and packaged for distribution.

For detailed information about individual system components, see [System Components](#3.1). For backend service internals, see [Backend Services](#3.2). For frontend application structure, see [Frontend Application](#3.3). For data models and persistence, see [Data Models & Persistence](#3.4).

---

## High-Level Architecture

Cortex follows a **three-tier architecture** with clear separation between presentation, business logic, and data storage layers. The system supports multiple execution environments for worker processes and provides comprehensive multi-tenancy isolation.

```mermaid
graph TB
    subgraph "Presentation Layer"
        WebUI["Angular.js Web Application<br/>www/"]
        API["REST API<br/>Play Framework Routes"]
    end
    
    subgraph "Business Logic Layer"
        CoreServices["Core Services"]
        JobSrv["JobSrv<br/>app/org/thp/cortex/services/JobSrv.scala"]
        WorkerSrv["WorkerSrv<br/>app/org/thp/cortex/services/WorkerSrv.scala"]
        UserSrv["UserSrv<br/>app/org/thp/cortex/services/UserSrv.scala"]
        OrgSrv["OrganizationSrv<br/>app/org/thp/cortex/services/OrganizationSrv.scala"]
        
        ExecutionLayer["Execution Layer"]
        JobRunner["JobRunner"]
        ProcessRunner["ProcessJobRunner"]
        DockerRunner["DockerJobRunner"]
        K8sRunner["KubernetesJobRunner"]
    end
    
    subgraph "Data Layer"
        ES["Elasticsearch<br/>v6/v7 Support"]
        FileSystem["File System<br/>Job Directory"]
        Cache["In-Memory Cache<br/>Play Cache API"]
    end
    
    subgraph "External Systems"
        TheHive["TheHive Platform"]
        MISP["MISP Platform"]
        Clients["API Clients"]
    end
    
    WebUI --> API
    API --> CoreServices
    CoreServices --> JobSrv
    CoreServices --> WorkerSrv
    CoreServices --> UserSrv
    CoreServices --> OrgSrv
    
    JobSrv --> ExecutionLayer
    ExecutionLayer --> JobRunner
    JobRunner --> ProcessRunner
    JobRunner --> DockerRunner
    JobRunner --> K8sRunner
    
    JobSrv --> ES
    WorkerSrv --> ES
    UserSrv --> ES
    OrgSrv --> ES
    
    JobSrv --> FileSystem
    JobRunner --> FileSystem
    JobSrv --> Cache
    
    TheHive --> API
    MISP --> API
    Clients --> API
```

**Sources:** [build.sbt:12-83](), [www/package.json:1-82](), [project/Dependencies.scala:1-29]()

---

## Technology Stack

### Backend Stack

| Component | Technology | Version | Purpose |
|-----------|-----------|---------|---------|
| **Language** | Scala | 2.13.15 | Core backend implementation |
| **Framework** | Play Framework | 2.9.5 | Web application framework |
| **Dependency Injection** | Google Guice | 6.0.0 | IoC container |
| **Data Access** | elastic4s | 7.17.4 | Elasticsearch client library |
| **Container Runtime** | Docker Java Client | 3.4.0 | Docker container management |
| **Orchestration** | Fabric8 Kubernetes Client | 6.13.5 | Kubernetes pod management |
| **Actor System** | Akka | (Play bundled) | Concurrency and clustering |

**Sources:** [project/Dependencies.scala:1-29](), [build.sbt:55-69](), [project/plugins.sbt:6]()

### Frontend Stack

| Component | Technology | Version | Purpose |
|-----------|-----------|---------|---------|
| **Framework** | Angular.js | 1.7.8 | Single-page application framework |
| **Router** | UI-Router | 1.0.22 | Client-side routing |
| **UI Components** | Angular UI Bootstrap | 2.5.6 | Bootstrap-based components |
| **Build Tool** | Webpack | 3.5.0 | Module bundler |
| **Styles** | Bootstrap SASS | 3.4.1 | Responsive UI framework |
| **Transpiler** | Babel | 6.x | ES2015+ to ES5 compilation |

**Sources:** [www/package.json:18-45](), [www/package.json:49-80]()

### Data Layer

| Component | Technology | Version | Purpose |
|-----------|-----------|---------|---------|
| **Primary Store** | Elasticsearch | 6.x / 7.x | Document database for all entities |
| **File Storage** | File System | N/A | Job inputs/outputs and attachments |
| **Cache** | Play EhCache | (Play bundled) | Result caching and session storage |

**Sources:** [build.sbt:55-69](), [project/Dependencies.scala:11]()

---

## Build System Architecture

Cortex uses a **multi-project SBT build** with separate compilation for backend, frontend, and Docker images.

```mermaid
graph LR
    subgraph "SBT Projects"
        Root["cortex<br/>Main Project"]
        E4P["elastic4play<br/>Data Access Layer"]
        WithDeps["cortexWithDeps<br/>Docker Extended"]
    end
    
    subgraph "Build Tasks"
        ScalaCompile["Scala Compilation<br/>2.13.15"]
        FrontendBuild["npm run build<br/>Webpack"]
        UniversalPkg["Universal Package<br/>ZIP Archive"]
    end
    
    subgraph "Package Outputs"
        DebPkg["Debian Package<br/>.deb"]
        RpmPkg["RPM Package<br/>.rpm"]
        DockerBase["Docker Image<br/>cortex:version"]
        DockerDeps["Docker Image<br/>cortex:version-withdeps"]
    end
    
    Root --> ScalaCompile
    Root --> FrontendBuild
    E4P --> ScalaCompile
    
    ScalaCompile --> UniversalPkg
    FrontendBuild --> UniversalPkg
    
    UniversalPkg --> DebPkg
    UniversalPkg --> RpmPkg
    UniversalPkg --> DockerBase
    UniversalPkg --> DockerDeps
    
    Root -.dependsOn.-> E4P
    WithDeps -.dependsOn.-> Root
```

### Project Structure

The build defines three main SBT projects:

1. **`elastic4play`** - Data access layer providing Elasticsearch abstraction
   - Location: [elastic4play/]()
   - Independent library for database operations
   - Provides base traits for entities and services

2. **`cortex`** - Main application project
   - Location: Root directory
   - Depends on: `elastic4play`
   - Includes: Backend services, REST API, frontend assets
   - Produces: Universal ZIP, Debian/RPM packages, base Docker image

3. **`cortexWithDeps`** - Extended Docker image with analysis tools
   - Location: [target/docker-withdeps/]()
   - Depends on: `cortex`
   - Adds: Python 2/3, Manalyze, FLOSS, Cortex-Analyzers dependencies
   - Produces: Docker image with `-withdeps` suffix

**Sources:** [build.sbt:12-83](), [build.sbt:57-70](), [build.sbt:73-82]()

### Frontend Build Integration

The frontend build is integrated into the main SBT build through a custom `FrontEnd` plugin:

```mermaid
graph TB
    SBTTask["SBT Package Task"]
    FrontendTask["frontendFiles Task<br/>project/FrontEnd.scala"]
    NpmInstall["npm install --legacy-peer-deps"]
    NpmBuild["npm run build"]
    WebpackBuild["Webpack 3.5.0<br/>www/webpack.config.js"]
    DistFiles["www/dist/**"]
    MappingsAdd["Assets/packageBin/mappings"]
    
    SBTTask --> FrontendTask
    FrontendTask --> NpmInstall
    NpmInstall --> NpmBuild
    NpmBuild --> WebpackBuild
    WebpackBuild --> DistFiles
    DistFiles --> MappingsAdd
    MappingsAdd --> SBTTask
```

The `FrontEnd` AutoPlugin executes the following steps:

1. **NPM Install**: Installs Node.js dependencies with legacy peer dependencies flag
2. **Webpack Build**: Bundles JavaScript/CSS assets into production-ready files
3. **File Mapping**: Adds built assets to `www/` directory in the package

**Sources:** [project/FrontEnd.scala:7-28](), [build.sbt:46]()

---

## Package Architecture

Cortex produces multiple package formats from a single build:

### Debian Package (.deb)

- **Target OS**: Debian, Ubuntu
- **Service Manager**: systemd
- **Install Location**: `/opt/cortex`
- **Config Location**: `/etc/cortex/`
- **Log Location**: `/var/log/cortex/`
- **System User**: `cortex:cortex`
- **Maintainer Scripts**: [package/debian/]()
- **Service File**: [package/cortex.service]()

**Sources:** [project/PackageSettings.scala:59-69](), [project/PackageSettings.scala:101-114]()

### RPM Package (.rpm)

- **Target OS**: RHEL, CentOS, Fedora
- **Service Manager**: systemd
- **Install Location**: `/opt/cortex`
- **Version Format**: `X.Y.Z-BUILD` (e.g., `3.2.1-1`)
- **Signature**: GPG-signed with TheHive Project key
- **Maintainer Scripts**: [package/rpm/]()

**Sources:** [project/PackageSettings.scala:17-57]()

### Docker Images

Two Docker image variants are produced:

#### 1. Base Image (`cortex:version`)

- **Base Layer**: `ghcr.io/strangebee/cortex-baselayer:rolling`
- **Java Runtime**: Amazon Corretto 11
- **Size**: Minimal (~200-300MB)
- **User**: `cortex` (UID 1001, GID 1001)
- **Exposed Port**: 9001
- **Entrypoint**: [package/docker/entrypoint]()

```mermaid
graph TB
    BaseLayer["ghcr.io/strangebee/cortex-baselayer:rolling"]
    JavaRuntime["Amazon Corretto 11<br/>/usr/lib/jvm/java-11-amazon-corretto"]
    CortexUser["cortex:cortex<br/>UID 1001, GID 1001"]
    AppFiles["Cortex Application<br/>/opt/cortex/"]
    ConfigFiles["Configuration<br/>/etc/cortex/"]
    Volume["Docker Volume<br/>/var/lib/docker"]
    
    BaseLayer --> JavaRuntime
    JavaRuntime --> CortexUser
    CortexUser --> AppFiles
    AppFiles --> ConfigFiles
    ConfigFiles --> Volume
```

**Sources:** [project/DockerSettings.scala:22-56]()

#### 2. Extended Image (`cortex:version-withdeps`)

- **Extends**: Base image
- **Additional Tools**: 
  - Python 2.7 and 3.x
  - Manalyze (PE file analyzer)
  - FLOSS 1.7.0 (obfuscated string extractor)
  - wkhtmltopdf, libfuzzy, exiftool
  - All Cortex-Analyzers Python dependencies
- **Size**: Large (~1-2GB)
- **Purpose**: Self-contained analyzer execution without external dependencies

**Sources:** [project/DockerSettings.scala:58-112](), [build.sbt:73-82]()

---

## Deployment Models

Cortex supports four primary deployment models:

### 1. Bare Metal Installation

```mermaid
graph TB
    Package["Debian/RPM Package"]
    SystemD["systemd Service<br/>cortex.service"]
    CortexProc["Cortex Process<br/>Java Application"]
    LocalES["Elasticsearch<br/>localhost:9200"]
    JobDir["Job Directory<br/>/opt/cortex/jobs"]
    LocalWorkers["Local Worker Processes<br/>Python/Shell Scripts"]
    
    Package --> SystemD
    SystemD --> CortexProc
    CortexProc --> LocalES
    CortexProc --> JobDir
    CortexProc --> LocalWorkers
```

- **Installation**: Via APT/YUM package manager
- **Configuration**: [/etc/cortex/application.conf]()
- **Service Management**: systemd
- **Execution**: Local process runner for workers
- **Suitable For**: Production deployments, traditional infrastructure

**Sources:** [project/PackageSettings.scala:71-115]()

### 2. Docker Standalone

```mermaid
graph TB
    DockerHost["Docker Host"]
    CortexContainer["Cortex Container<br/>Port 9001"]
    ESContainer["Elasticsearch Container<br/>Port 9200"]
    DockerVolume["Docker Volume<br/>cortex_data"]
    DockerSocket["Docker Socket<br/>/var/run/docker.sock"]
    WorkerContainers["Worker Containers<br/>Dynamic Creation"]
    
    DockerHost --> CortexContainer
    DockerHost --> ESContainer
    CortexContainer --> DockerVolume
    CortexContainer --> DockerSocket
    DockerSocket --> WorkerContainers
    CortexContainer --> ESContainer
```

- **Image**: `thehiveproject/cortex` or `thehiveproject/cortex:version-withdeps`
- **Networking**: Bridge or host networking
- **Volumes**: Persistent storage for job data
- **Docker-in-Docker**: Mount host Docker socket for worker execution
- **Suitable For**: Development, single-server deployments

**Sources:** [project/DockerSettings.scala:22-56]()

### 3. Kubernetes Deployment

```mermaid
graph TB
    K8sCluster["Kubernetes Cluster"]
    CortexPod["Cortex Pod<br/>Deployment"]
    ESService["Elasticsearch Service"]
    PVC["PersistentVolumeClaim<br/>cortex-jobs"]
    K8sAPI["Kubernetes API"]
    WorkerJobs["Worker Jobs<br/>Dynamic Creation"]
    WorkerPVC["Shared PVC Mount<br/>Job Data Exchange"]
    
    K8sCluster --> CortexPod
    K8sCluster --> ESService
    K8sCluster --> PVC
    CortexPod --> K8sAPI
    CortexPod --> ESService
    CortexPod --> PVC
    K8sAPI --> WorkerJobs
    WorkerJobs --> WorkerPVC
    PVC --> WorkerPVC
```

- **Orchestration**: Kubernetes Jobs for worker execution
- **Storage**: PersistentVolumeClaim for shared job data
- **Client**: Fabric8 Kubernetes client library
- **Scalability**: Horizontal scaling with multiple Cortex pods
- **Suitable For**: Cloud-native deployments, high availability

**Sources:** [project/Dependencies.scala:25](), CHANGELOG reference to DL-1231

### 4. Hybrid Execution

Cortex can mix execution environments based on worker configuration:

- **Local Processes**: For lightweight analyzers with `command` defined
- **Docker Containers**: For analyzers with `dockerImage` defined
- **Kubernetes Jobs**: For cluster deployments when K8s is available

The execution environment is selected at runtime based on:
1. Availability of Kubernetes API
2. Availability of Docker daemon
3. Worker definition (command vs. dockerImage)
4. System configuration

**Sources:** Overview diagrams showing runner selection logic

---

## Request Flow Architecture

A typical analysis request flows through the system as follows:

```mermaid
sequenceDiagram
    participant Client as "Client<br/>(TheHive/API)"
    participant API as "REST API<br/>JobCtrl"
    participant Auth as "AuthSrv"
    participant JobSrv as "JobSrv"
    participant Cache as "Cache Layer"
    participant WorkerSrv as "WorkerSrv"
    participant Runner as "JobRunner"
    participant ES as "Elasticsearch"
    
    Client->>API: POST /api/analyzer/analyzerName/run
    API->>Auth: Authenticate (API Key/Session)
    Auth-->>API: User + Organization
    API->>JobSrv: createJob(observable, analyzer, org)
    JobSrv->>Cache: Check for similar job (MD5 hash)
    alt Cache Hit
        Cache-->>JobSrv: Cached Report
        JobSrv-->>API: Return cached result
    else Cache Miss
        JobSrv->>WorkerSrv: Get worker configuration
        WorkerSrv->>ES: Query worker definition
        WorkerSrv-->>JobSrv: Worker config + rate limits
        JobSrv->>ES: Create Job document (status=Waiting)
        JobSrv->>Runner: Execute job
        Runner->>Runner: Select runner (K8s/Docker/Process)
        Runner->>ES: Update Job (status=InProgress)
        Runner-->>Runner: Execute worker
        Runner->>ES: Create Report + Artifacts
        Runner->>ES: Update Job (status=Success)
        Runner->>Cache: Store result for cache period
    end
    API-->>Client: Job ID + Status
```

**Sources:** Overview diagram showing job execution pipeline

---

## Module System

Cortex uses **Google Guice** for dependency injection with a hierarchical module structure:

```mermaid
graph TB
    AppModule["CortexModule<br/>Main Application Module"]
    GlobalModule["Global Module<br/>Play Configuration"]
    AuthModule["AuthenticationModule<br/>Multi-Provider Auth"]
    ServiceModule["ServiceModule<br/>Core Services"]
    
    ServiceProviders["Service Providers"]
    JobSrvProvider["JobSrv"]
    WorkerSrvProvider["WorkerSrv"]
    UserSrvProvider["UserSrv"]
    OrgSrvProvider["OrganizationSrv"]
    
    AuthProviders["Auth Providers"]
    LocalAuth["LocalAuthProvider"]
    LDAPAuth["LDAPAuthProvider"]
    ADAuth["ADAuthProvider"]
    OAuth2Auth["OAuth2Provider"]
    
    GlobalModule --> AppModule
    AppModule --> AuthModule
    AppModule --> ServiceModule
    
    ServiceModule --> ServiceProviders
    ServiceProviders --> JobSrvProvider
    ServiceProviders --> WorkerSrvProvider
    ServiceProviders --> UserSrvProvider
    ServiceProviders --> OrgSrvProvider
    
    AuthModule --> AuthProviders
    AuthProviders --> LocalAuth
    AuthProviders --> LDAPAuth
    AuthProviders --> ADAuth
    AuthProviders --> OAuth2Auth
```

The module system enables:
- **Late Binding**: Services are instantiated on first use
- **Configuration-Based**: Authentication providers selected via `application.conf`
- **Testability**: Mock implementations can be injected for testing
- **Extensibility**: New modules can be added without modifying core code

**Sources:** [project/Dependencies.scala:19](), [build.sbt:28]()

---

## Version Management

Cortex uses **semantic versioning with build numbers**:

- **Format**: `MAJOR.MINOR.PATCH+BUILD`
- **Example**: `3.2.1+1`
- **Current Version**: Defined in [version.sbt:1]()

### Version Handling by Package Type

| Package Type | Version Format | Example |
|--------------|----------------|---------|
| **Universal** | `X.Y.Z+B` | `3.2.1+1` |
| **Debian** | `X.Y.Z+B` | `3.2.1+1` |
| **RPM** | `X.Y.Z-B` | `3.2.1-1` |
| **Docker** | `X.Y.Z` or `X.Y.Z-withdeps` | `3.2.1`, `3.2.1-withdeps` |
| **Snapshot** | `X.Y.Z-SNAPSHOT+B` | `3.2.1-SNAPSHOT+1` |

**Sources:** [version.sbt:1](), [project/Common.scala:38-47](), [project/PackageSettings.scala:18-30]()

---

## Configuration Architecture

Cortex configuration follows the **Typesafe Config** (HOCON) format with layered precedence:

1. **System Properties**: `-Dconfig.key=value`
2. **Environment Variables**: Converted from system properties
3. **application.conf**: Primary configuration file
4. **reference.conf**: Default values in JARs

Configuration is stored at:
- **Development**: [conf/application.conf]()
- **Package Install**: `/etc/cortex/application.conf`
- **Docker**: Mounted volume or environment variables

**Sources:** [project/PackageSettings.scala:100-114]()

---

This architecture enables Cortex to:
- **Scale horizontally** with multiple backend instances
- **Isolate tenants** through organization-based resource separation
- **Support multiple execution environments** (Process/Docker/Kubernetes)
- **Integrate with external platforms** (TheHive, MISP)
- **Deploy flexibly** across bare metal, containers, and cloud platforms

For implementation details of specific components, refer to the child pages: [System Components](#3.1), [Backend Services](#3.2), [Frontend Application](#3.3), [Data Models & Persistence](#3.4), and [Dependency Injection & Module System](#3.5).

---

