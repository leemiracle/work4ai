<!-- source: DeepWiki mcp.deepwiki.com · repo kestra-io/kestra · page 4 Build and Deployment · fetched 2026-11-13 -->

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/ee-compile-check/action.yml](.github/actions/ee-compile-check/action.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/e2e-scheduling.yml](.github/workflows/e2e-scheduling.yml)
- [.github/workflows/ee-compile-check-manual.yml](.github/workflows/ee-compile-check-manual.yml)
- [.github/workflows/global-create-new-release-branch.yml](.github/workflows/global-create-new-release-branch.yml)
- [.github/workflows/global-start-release.yml](.github/workflows/global-start-release.yml)
- [.github/workflows/main-build.yml](.github/workflows/main-build.yml)
- [.github/workflows/pre-release.yml](.github/workflows/pre-release.yml)
- [.github/workflows/pull-request.yml](.github/workflows/pull-request.yml)
- [.github/workflows/release-docker.yml](.github/workflows/release-docker.yml)
- [.github/workflows/vulnerabilities-check.yml](.github/workflows/vulnerabilities-check.yml)
- [AGENTS.md](AGENTS.md)
- [build.gradle](build.gradle)
- [cli/build.gradle](cli/build.gradle)
- [codecov.yml](codecov.yml)
- [core/build.gradle](core/build.gradle)
- [gradle.properties](gradle.properties)
- [gradle/jar/selfrun.bat](gradle/jar/selfrun.bat)
- [gradle/jar/selfrun.sh](gradle/jar/selfrun.sh)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)
- [jdbc-h2/build.gradle](jdbc-h2/build.gradle)
- [jdbc-mysql/build.gradle](jdbc-mysql/build.gradle)
- [jdbc-postgres/build.gradle](jdbc-postgres/build.gradle)
- [jdbc/build.gradle](jdbc/build.gradle)
- [platform/build.gradle](platform/build.gradle)
- [repository-memory/build.gradle](repository-memory/build.gradle)
- [runner-memory/build.gradle](runner-memory/build.gradle)
- [settings.gradle](settings.gradle)
- [storage-local/build.gradle](storage-local/build.gradle)
- [webserver/build.gradle](webserver/build.gradle)
- [webserver/src/main/java/io/kestra/webserver/Application.java](webserver/src/main/java/io/kestra/webserver/Application.java)

</details>



## Purpose and Scope

This page documents the build system, CI/CD pipeline, testing infrastructure, and development environment setup for Kestra. It covers the Gradle-based multi-module build configuration, GitHub Actions workflows for continuous integration and deployment, artifact generation, and local development setup.

For information about the module structure and dependencies, see [Module Structure](#1.2). For details on the execution engine and runtime components, see [Execution Orchestration](#2.1).

---

## Gradle Build System

Kestra uses a sophisticated Gradle multi-module build system with a platform BOM (Bill of Materials) pattern to enforce consistent dependency versions across all modules.

### Platform BOM Architecture

```mermaid
graph TB
    subgraph "Version Management"
        Platform["platform/build.gradle<br/>BOM - Dependency Versions"]
    end
    
    subgraph "Core Modules"
        Model["model"]
        Processor["processor"]
        Script["script"]
        Core["core"]
    end
    
    subgraph "Storage & Persistence"
        JDBC["jdbc"]
        JDBCH2["jdbc-h2"]
        JDBCMySQL["jdbc-mysql"]
        JDBCPostgres["jdbc-postgres"]
        StorageLocal["storage-local"]
        RepoMemory["repository-memory"]
    end
    
    subgraph "Runtime"
        Executor["executor"]
        Scheduler["scheduler"]
        Worker["worker"]
        WebServer["webserver"]
        CLI["cli"]
    end
    
    subgraph "Frontend"
        UI["ui<br/>Vue.js + Vite"]
    end
    
    Platform -. "enforces versions" .-> Core
    Platform -. "enforces versions" .-> JDBC
    Platform -. "enforces versions" .-> WebServer
    Platform -. "enforces versions" .-> CLI
    
    Core --> Model
    Core --> Processor
    
    JDBCH2 --> JDBC
    JDBCMySQL --> JDBC
    JDBCPostgres --> JDBC
    
    JDBC --> Core
    JDBC --> Executor
    JDBC --> Scheduler
    
    WebServer --> Core
    WebServer --> Worker
    WebServer --> JDBC
    
    CLI --> Core
    CLI --> JDBC
    CLI --> WebServer
    CLI --> Executor
    CLI --> Scheduler
    CLI --> Worker
```

**Platform BOM Pattern**

The `platform` module acts as a centralized dependency version authority using Gradle's `java-platform` plugin [platform/build.gradle:1-11]().

Key version declarations include:
- **Micronaut Platform**: `4.10.17` [platform/build.gradle:35-35]()
- **Jackson**: `2.22.1` [platform/build.gradle:24-24]()
- **Cloud SDKs**: Google Cloud `26.86.0`, Azure `1.3.8`, AWS `2.51.3` [platform/build.gradle:37-39]()
- **Database Drivers**: H2 `2.4.240`, MySQL `26.7.0`, PostgreSQL `42.7.13` [platform/build.gradle:117-119]()

**Module Dependencies**

All non-platform modules enforce the platform BOM using `enforcedPlatform(project(":platform"))` [build.gradle:107-110](). The `cli` module acts as the main entry point, aggregating all server components [cli/build.gradle:64-70]().

For details, see [Gradle Build System](#4.1).

Sources: [platform/build.gradle:1-120](), [build.gradle:70-169](), [cli/build.gradle:64-70]()

---

## CI/CD Pipeline

Kestra uses GitHub Actions for continuous integration and deployment with multiple specialized workflows.

### Workflow Architecture

```mermaid
graph TB
    subgraph "Triggers"
        PR["Pull Request"]
        Push["Push to develop/releases/*"]
        Tag["Tag v*"]
        Schedule["Scheduled"]
    end
    
    subgraph "Validation Workflows"
        BackendTests["Backend Tests"]
        FrontendTests["Frontend Tests"]
        EECheck["EE Compile Check<br/>(via Webhook)"]
    end
    
    subgraph "Publishing"
        DockerPublish["Docker Hub Publish<br/>kestra/kestra:develop"]
        MavenPublish["Maven Central Publish"]
    end
    
    subgraph "Security Scanning"
        OWASP["OWASP Dependency Check"]
        Trivy["Trivy Docker Scan"]
        CodeQL["CodeQL Analysis"]
    end
    
    PR --> BackendTests
    PR --> FrontendTests
    PR --> EECheck
    
    Push --> DockerPublish
    Push --> MavenPublish
    
    Schedule --> OWASP
    Schedule --> Trivy
    Schedule --> CodeQL
```

### Key Automation Components

- **Main Build**: Handles publishing of artifacts to Maven Central and images to Docker Hub when pushing to `develop` [ .github/workflows/main-build.yml:90-117]().
- **PR Validation**: Triggers backend and frontend tests, and includes a synchronous Enterprise Edition (EE) compile gate via a Kestra webhook [ .github/workflows/pull-request.yml:43-55]().
- **Security**: The build system includes daily scheduled OWASP dependency checking [ .github/workflows/vulnerabilities-check.yml:39-43]() and Trivy image scanning for both `develop` and `latest` tags [ .github/workflows/vulnerabilities-check.yml:75-84]().
- **Release Management**: Uses `net.researchgate.release` for automated versioning and tagging [build.gradle:28-28]().

For details, see [CI/CD Pipeline](#4.2).

Sources: [ .github/workflows/main-build.yml:1-185](), [ .github/workflows/pull-request.yml:1-160](), [ .github/workflows/vulnerabilities-check.yml:1-127](), [build.gradle:28-31]()

---

## Testing Infrastructure

Kestra implements a comprehensive testing strategy including unit, integration, and performance benchmarks.

### Test Organization

- **Unit and Integration**: Managed via Gradle subprojects. Parallel execution and caching are enabled globally [gradle.properties:4-5]().
- **Aggregation**: Uses `jacoco-report-aggregation` for unified coverage metrics [build.gradle:25-25]().
- **Benchmarking**: Includes a dedicated `jmh-benchmarks` module for performance testing [settings.gradle:40-40]().

### Backend Testing Environment

The backend tests utilize a shared `:tests` module [core/build.gradle:79-79]() and employ `testcontainers` for database and infrastructure mocking [core/build.gradle:93-94](). Tests are configured with high memory limits, such as `5g` max heap size in the webserver module [webserver/build.gradle:86-88]().

For details, see [Testing Infrastructure](#4.3).

Sources: [gradle.properties:1-7](), [build.gradle:23-25](), [core/build.gradle:77-98](), [webserver/build.gradle:86-88]()

---

## Development Environment

Kestra provides a standardized development environment to ensure consistency across the engineering team.

### Local Execution

Developers can run Kestra locally using Gradle tasks defined in the CLI module:
- **Local Mode**: `gradlew :cli:runLocal` runs Kestra with local configurations and H2 [cli/build.gradle:5-12]().
- **Standalone Mode**: `gradlew :cli:runStandalone` allows specifying a plugin directory via `-PstandalonePlugins` [cli/build.gradle:20-27]().
- **IDE Entry Point**: The main entry point for the application is `io.kestra.cli.Kestra` [build.gradle:50-54]().

### Toolchain

The project enforces **Java 25** across all modules [build.gradle:56-60](). The build uses Gradle 9.7.0 [gradle/wrapper/gradle-wrapper.properties:3-3]().

For details, see [Development Environment](#4.4).

Sources: [cli/build.gradle:5-27](), [build.gradle:50-60](), [gradle/wrapper/gradle-wrapper.properties:1-9]()

---

## Kubernetes Helm Chart

Kestra provides an official Helm chart located in `charts/kestra`. This chart supports various deployment modes, from a simple standalone installation for testing to a highly available distributed architecture for production.

For details, see [Kubernetes Helm Chart](#4.5).

---

## Summary

The Kestra build and deployment system is built on:

1. **Gradle Platform BOM**: Centralized dependency version management [platform/build.gradle:1-120]().
2. **Multi-Module Architecture**: Clear separation of concerns defined in `settings.gradle` [settings.gradle:1-40]().
3. **CI/CD**: Robust automation for validation, security scanning (Trivy, OWASP), and publishing [ .github/workflows/main-build.yml:1-185]().
4. **Toolchain**: Java 25 requirement enforced globally via Gradle toolchains [build.gradle:82-86]().

Sources: [platform/build.gradle:1-120](), [build.gradle:1-170](), [settings.gradle:1-40](), [core/build.gradle:1-98](), [webserver/build.gradle:1-88](), [gradle.properties:1-7](), [ .github/workflows/main-build.yml:1-185]()

---

