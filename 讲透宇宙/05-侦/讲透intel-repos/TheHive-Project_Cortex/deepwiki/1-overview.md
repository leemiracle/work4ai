<!-- source: DeepWiki mcp.deepwiki.com · repo TheHive-Project/Cortex · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [code_of_conduct.md](code_of_conduct.md)
- [images/Architecture.png](images/Architecture.png)
- [images/cortex-logo.png](images/cortex-logo.png)
- [version.sbt](version.sbt)
- [www/package.json](www/package.json)

</details>



## Purpose and Scope

This document provides a high-level introduction to Cortex, an observable analysis engine designed for security operations. It covers what Cortex is, the problem it solves, its core architecture, and how it fits into the broader security ecosystem. For detailed information about specific subsystems, refer to the following pages:

- For key features and capabilities, see [Key Features](#1.1)
- For integration details with TheHive and MISP, see [Integration Ecosystem](#1.2)
- For installation instructions, see [Getting Started](#2)
- For detailed architecture information, see [Architecture](#3)

## What is Cortex?

**Cortex** is an open-source observable analysis engine that enables security teams to analyze observables at scale by querying a single tool instead of multiple disparate services. Observables include IP addresses, email addresses, URLs, domain names, files, and hashes—artifacts commonly encountered during security investigations, threat intelligence analysis, and incident response.

The platform addresses a fundamental challenge faced by Security Operations Centers (SOCs), Computer Security Incident Response Teams (CSIRTs), and security researchers: how to efficiently analyze large volumes of observables without manually interfacing with dozens of different tools and services.

**Core Problem Statement**: Security analysts traditionally need to copy observables between multiple tools and services (VirusTotal, Shodan, MaxMind, etc.), track results manually, and parse different output formats. Cortex eliminates this friction by providing a unified interface and API for observable analysis.

Sources: [README.md:1-10]()

## System Architecture Overview

Cortex implements a three-tier architecture with clear separation of concerns between presentation, business logic, and data persistence.

```mermaid
graph TB
    subgraph "Presentation Layer"
        UI["Angular.js Web UI<br/>www/"]
        API["REST API<br/>app/org/thp/cortex/controllers/"]
    end
    
    subgraph "Business Logic Layer"
        JobSrv["JobSrv<br/>app/org/thp/cortex/services/JobSrv.scala"]
        WorkerSrv["WorkerSrv<br/>app/org/thp/cortex/services/WorkerSrv.scala"]
        UserSrv["UserSrv<br/>app/org/thp/cortex/services/UserSrv.scala"]
        OrgSrv["OrganizationSrv<br/>app/org/thp/cortex/services/OrganizationSrv.scala"]
        AuthSrv["AuthenticationSrv<br/>app/org/thp/cortex/services/AuthenticationSrv.scala"]
    end
    
    subgraph "Execution Layer"
        JobRunner["JobRunnerSrv<br/>app/org/thp/cortex/services/JobRunnerSrv.scala"]
        ProcessRunner["ProcessJobRunnerSrv"]
        DockerRunner["DockerJobRunnerSrv"]
        K8sRunner["KubernetesJobRunnerSrv"]
    end
    
    subgraph "Data Layer"
        ES[("Elasticsearch 6/7<br/>Index: cortex_*")]
        JobDir["Job Directory<br/>File System"]
    end
    
    UI --> API
    API --> JobSrv
    API --> WorkerSrv
    API --> UserSrv
    API --> OrgSrv
    API --> AuthSrv
    
    JobSrv --> JobRunner
    WorkerSrv --> ES
    JobRunner --> ProcessRunner
    JobRunner --> DockerRunner
    JobRunner --> K8sRunner
    
    ProcessRunner --> JobDir
    DockerRunner --> JobDir
    K8sRunner --> JobDir
    
    JobSrv --> ES
    UserSrv --> ES
    OrgSrv --> ES
```

**Key Architectural Characteristics**:

| Characteristic | Implementation | Benefit |
|---|---|---|
| **Stateless API** | REST API with no server-side session state | Horizontal scalability, load balancing |
| **Plugin Architecture** | Worker catalog system with JSON definitions | Extensibility without core changes |
| **Multi-Execution** | Process, Docker, and Kubernetes runners | Flexibility in deployment and isolation |
| **Data Isolation** | Organization-based partitioning in Elasticsearch | Multi-tenancy support |
| **Caching Layer** | MD5-based job cache with configurable TTL | Reduced API costs, faster responses |

Sources: [README.md:24-27](), [CHANGELOG.md:3-12]()

## Technology Stack

```mermaid
graph LR
    subgraph "Backend"
        Scala["Scala 2.13.15"]
        Play["Play Framework 2.8"]
        Guice["Guice DI"]
    end
    
    subgraph "Frontend"
        Angular["Angular.js 1.7.8"]
        Bootstrap["Bootstrap 3.4.1"]
        Webpack["Webpack 3.5.0"]
    end
    
    subgraph "Data Storage"
        ES6["Elasticsearch 6.x"]
        ES7["Elasticsearch 7.x"]
        FS["File System Storage"]
    end
    
    subgraph "Execution Environments"
        Java["Java 11<br/>Amazon Corretto"]
        Python["Python 2/3<br/>cortexutils"]
        Docker["Docker Engine"]
        K8s["Kubernetes"]
    end
    
    Scala --> Play
    Play --> Guice
    Angular --> Webpack
    
    Play --> ES6
    Play --> ES7
    Play --> FS
    
    Play --> Java
    Java --> Python
    Java --> Docker
    Java --> K8s
```

**Core Technologies**:

- **Backend**: Scala 2.13.15 with Play Framework 2.8, providing a reactive, non-blocking architecture
- **Frontend**: Angular.js 1.7.8 with Bootstrap 3.4.1 for responsive UI
- **Data Store**: Elasticsearch 6.x and 7.x for document storage and search
- **Build System**: SBT (Scala Build Tool) for compilation and packaging
- **Dependency Injection**: Google Guice for modular component wiring
- **Worker Runtime**: Python 2/3 with cortexutils library for analyzer execution

Sources: [version.sbt:1](), [www/package.json:1-44](), [CHANGELOG.md:109]()

## Integration Ecosystem

Cortex is designed to integrate seamlessly with other security platforms, functioning as both a standalone service and as a component in a larger security architecture.

```mermaid
graph TB
    subgraph "External Security Platforms"
        TheHive["TheHive<br/>Incident Response Platform"]
        MISP["MISP<br/>Threat Intelligence Platform"]
        Custom["Custom Applications<br/>via REST API"]
    end
    
    subgraph "Cortex Core"
        API["REST API<br/>Port 9001"]
        JobEngine["Job Execution Engine"]
        WorkerCatalog["Worker Catalog<br/>download.thehive-project.org"]
    end
    
    subgraph "Analysis Workers"
        Analyzers["Analyzers<br/>39+ Public Workers<br/>VirusTotal, Shodan, etc."]
        Responders["Responders<br/>Automated Actions<br/>Block IP, Send Email, etc."]
    end
    
    TheHive -->|"Bulk Analysis"| API
    MISP <-->|"Bidirectional"| API
    Custom -->|"API Key Auth"| API
    
    API --> JobEngine
    JobEngine --> Analyzers
    JobEngine --> Responders
    
    WorkerCatalog -.->|"Worker Definitions"| JobEngine
```

**Integration Points**:

1. **TheHive Integration**: Primary consumer, enabling analysts to run analysis directly from case observables in bulk mode. TheHive provides report template rendering for Cortex outputs.

2. **MISP Integration**: Bidirectional integration allowing:
   - Cortex to invoke MISP modules as workers
   - MISP to invoke Cortex analyzers for attribute enrichment

3. **API Integration**: RESTful API with API key authentication enables custom integrations with SIEM platforms, automation frameworks, and security orchestration tools.

Sources: [README.md:12-18](), [CHANGELOG.md:1-12]()

## Deployment Models

Cortex supports multiple deployment strategies to accommodate different operational requirements and infrastructure constraints.

| Deployment Model | Use Case | Key Components |
|---|---|---|
| **Docker Container** | Quick start, development, small deployments | Single container with embedded dependencies |
| **Docker with Dependencies** | Production Docker deployments | `cortex:version-withdeps` image with analysis tools pre-installed |
| **Kubernetes** | Cloud-native, auto-scaling deployments | Helm charts, StatefulSets for Elasticsearch |
| **Debian/Ubuntu Package** | Traditional Linux deployments | `.deb` package with systemd service |
| **RPM Package** | RHEL/CentOS deployments | `.rpm` package with systemd service |

**Execution Environment Options**:

- **Process Execution**: Workers run as local processes using `cortexutils` Python library
- **Docker Execution**: Workers run in isolated Docker containers with volume mounts
- **Kubernetes Execution**: Workers run as Kubernetes Jobs with Persistent Volume Claims (PVCs)

The choice of execution environment affects isolation, resource management, and scalability characteristics. Kubernetes support was added in version 3.2.0, enabling cloud-native deployments with auto-scaling and better resource utilization.

Sources: [CHANGELOG.md:5](), [README.md:20-21]()

## Version and Release Information

**Current Version**: 3.2.1+1

**License**: [AGPL-3.0-or-later](https://github.com/TheHive-Project/Cortex/blob/master/LICENSE) (Affero General Public License)

**Recent Major Features** (from 3.2.0):
- Kubernetes support for worker execution
- API endpoint for setting user API keys
- Docker registry authentication support
- Automatic Docker image updates on catalog refresh
- Library updates and modernization

**Project Maintainer**: [TheHive Project](https://thehive-project.org)

**Repository**: https://github.com/TheHive-Project/Cortex

**Release Channels**:
- Stable releases via GitHub releases
- Docker images at `thehiveproject/cortex` and `thehiveproject/cortex:version-withdeps`
- Debian/RPM packages via TheHive Project repositories

The project follows semantic versioning with build numbers (major.minor.patch+build). The AGPL license ensures that Cortex remains free and open source, with modifications and network-based services required to share source code.

Sources: [version.sbt:1](), [README.md:36-37](), [CHANGELOG.md:1-12](), [www/package.json:2-6]()

## Worker Ecosystem

Cortex's extensibility is built on a **worker catalog system** that allows dynamic discovery and configuration of analysis capabilities.

```mermaid
graph LR
    subgraph "Worker Discovery"
        CatalogURL["Catalog URLs<br/>download.thehive-project.org"]
        LocalPath["Local Path<br/>file:///path/to/workers"]
        JSONDef["JSON Worker Definitions<br/>name, version, dataTypeList"]
    end
    
    subgraph "Worker Types"
        Analyzer["Analyzers<br/>Observe and Report"]
        Responder["Responders<br/>Take Action"]
    end
    
    subgraph "Organization Configuration"
        OrgWorker["Worker Instance<br/>per Organization"]
        Config["Configuration<br/>API Keys, Settings"]
        RateLimit["Rate Limiting<br/>Respect API Quotas"]
    end
    
    CatalogURL --> JSONDef
    LocalPath --> JSONDef
    
    JSONDef --> Analyzer
    JSONDef --> Responder
    
    Analyzer --> OrgWorker
    Responder --> OrgWorker
    
    OrgWorker --> Config
    OrgWorker --> RateLimit
```

**Worker Characteristics**:

- **Analyzers**: Query external services or perform local analysis to produce reports with observables, taxonomies, and artifacts (e.g., VirusTotal_GetReport, MaxMind_GeoIP)
- **Responders**: Execute actions based on analysis results (e.g., block an IP, send notifications, create tickets)
- **Data Types**: Workers declare supported observable types (ip, domain, file, hash, url, mail, etc.)
- **Flavors**: Multiple variants of the same worker for different use cases (e.g., VirusTotal scan vs. report retrieval)

As of the documentation, there are **39+ publicly available analyzers** covering threat intelligence platforms, malware analysis services, reputation services, and specialized security tools.

Sources: [README.md:29-31](), [CHANGELOG.md:110]()

## Multi-Tenancy and Organization Model

Cortex implements organization-based multi-tenancy, enabling a single instance to serve multiple independent teams or customers with complete data isolation.

**Key Isolation Characteristics**:

- Each organization has separate users, workers, jobs, and configurations
- Organizations cannot access each other's data or jobs
- A special `cortex` organization exists for superAdmin users only
- API keys are scoped to a single organization
- Worker configurations are per-organization (different API keys, rate limits, etc.)

**Role Hierarchy**:
1. **superAdmin**: System-wide administration, manage all organizations
2. **orgAdmin**: Organization administration, manage users and workers within org
3. **analyze**: Create and execute analysis jobs
4. **read**: View jobs and reports (read-only)

This model enables managed service providers to offer Cortex as a service, or large enterprises to provide isolated environments for different business units while maintaining a single deployment.

Sources: [README.md:5-10](), [CHANGELOG.md:315-318]()

## Next Steps

For detailed information about Cortex's capabilities and usage:
- **Key Features**: See [Key Features](#1.1) for detailed capability overview
- **Integration Guide**: See [Integration Ecosystem](#1.2) for TheHive and MISP integration details
- **Getting Started**: See [Getting Started](#2) for installation and initial configuration
- **Architecture Deep Dive**: See [Architecture](#3) for detailed system design
- **API Documentation**: See [API Reference](#8) for programmatic access details

---

*Cortex is maintained by TheHive Project and is available under the AGPL-3.0-or-later license. For support, visit the [GitHub repository](https://github.com/TheHive-Project/Cortex) or the [community forum](https://groups.google.com/a/thehive-project.org/d/forum/users).*

---

