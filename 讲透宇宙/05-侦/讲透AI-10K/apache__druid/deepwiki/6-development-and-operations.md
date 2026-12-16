<!-- source: DeepWiki mcp.deepwiki.com · repo apache/druid · page 6 Development and Operations · fetched 2026-11-19 -->

# Development and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/feature.md](.github/ISSUE_TEMPLATE/feature.md)
- [.github/ISSUE_TEMPLATE/other.md](.github/ISSUE_TEMPLATE/other.md)
- [.github/ISSUE_TEMPLATE/problem_report.md](.github/ISSUE_TEMPLATE/problem_report.md)
- [.github/ISSUE_TEMPLATE/proposal.md](.github/ISSUE_TEMPLATE/proposal.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/scripts/analyze_dependencies_script.sh](.github/scripts/analyze_dependencies_script.sh)
- [.github/scripts/create-jacoco-coverage-report.sh](.github/scripts/create-jacoco-coverage-report.sh)
- [.github/scripts/license_checks_script.sh](.github/scripts/license_checks_script.sh)
- [.github/scripts/openrewrite.sh](.github/scripts/openrewrite.sh)
- [.github/scripts/packaging-check.sh](.github/scripts/packaging-check.sh)
- [.github/scripts/static-checks-maven.sh](.github/scripts/static-checks-maven.sh)
- [.github/scripts/strict-compilation.sh](.github/scripts/strict-compilation.sh)
- [.github/scripts/test_balancing_calc](.github/scripts/test_balancing_calc)
- [.github/scripts/validate-dist](.github/scripts/validate-dist)
- [.github/scripts/web-checks.sh](.github/scripts/web-checks.sh)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/cron-job-its.yml](.github/workflows/cron-job-its.yml)
- [.github/workflows/static-checks.yml](.github/workflows/static-checks.yml)
- [.github/workflows/unit-and-integration-tests-unified.yml](.github/workflows/unit-and-integration-tests-unified.yml)
- [.github/workflows/worker.yml](.github/workflows/worker.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [dev/code-review/code-coverage.md](dev/code-review/code-coverage.md)
- [dev/code-review/concurrency.md](dev/code-review/concurrency.md)
- [dev/committer-instructions.md](dev/committer-instructions.md)
- [dev/druid_intellij_formatting.xml](dev/druid_intellij_formatting.xml)
- [dev/eclipse.importorder](dev/eclipse.importorder)
- [dev/eclipse_formatting.xml](dev/eclipse_formatting.xml)
- [dev/intellij-images/code_coverage_1.png](dev/intellij-images/code_coverage_1.png)
- [dev/intellij-images/code_coverage_2.png](dev/intellij-images/code_coverage_2.png)
- [dev/intellij-sdk-config.jpg](dev/intellij-sdk-config.jpg)
- [dev/intellij-setup.md](dev/intellij-setup.md)
- [dev/license.md](dev/license.md)
- [dev/style-conventions.md](dev/style-conventions.md)
- [dev/teamcity-images/inspections_change_apply.png](dev/teamcity-images/inspections_change_apply.png)
- [dev/teamcity-images/structural_search_dialog.png](dev/teamcity-images/structural_search_dialog.png)
- [dev/teamcity-images/structural_search_find.png](dev/teamcity-images/structural_search_find.png)
- [dev/teamcity-images/structural_search_inspection.png](dev/teamcity-images/structural_search_inspection.png)
- [dev/teamcity.md](dev/teamcity.md)
- [dev/validate-junit5-usage](dev/validate-junit5-usage)
- [distribution/src/assembly/source-assembly.xml](distribution/src/assembly/source-assembly.xml)
- [docs/api-reference/tasks-api.md](docs/api-reference/tasks-api.md)
- [docs/development/build.md](docs/development/build.md)
- [docs/development/docs-contribute.md](docs/development/docs-contribute.md)
- [docs/development/extensions-contrib/moving-average-query.md](docs/development/extensions-contrib/moving-average-query.md)
- [extensions-contrib/README.md](extensions-contrib/README.md)
- [extensions-contrib/moving-average-query/README.md](extensions-contrib/moving-average-query/README.md)
- [extensions-core/s3-extensions/src/main/java/com/fasterxml/jackson/databind/PropertyNamingStrategies.java](extensions-core/s3-extensions/src/main/java/com/fasterxml/jackson/databind/PropertyNamingStrategies.java)
- [licenses/bin/reactive-streams.MIT0](licenses/bin/reactive-streams.MIT0)
- [licenses/src/CC-BY-SA.txt](licenses/src/CC-BY-SA.txt)
- [licenses/src/porter-stemmer.BSD3](licenses/src/porter-stemmer.BSD3)
- [processing/src/test/java/org/apache/druid/sql/calcite/util/DruidModuleCollection.java](processing/src/test/java/org/apache/druid/sql/calcite/util/DruidModuleCollection.java)
- [server/src/main/java/org/apache/druid/server/NoopQuerySegmentWalker.java](server/src/main/java/org/apache/druid/server/NoopQuerySegmentWalker.java)
- [services/src/test/java/org/apache/druid/testing/embedded/RuntimeInfoModule.java](services/src/test/java/org/apache/druid/testing/embedded/RuntimeInfoModule.java)
- [sql/src/test/java/org/apache/druid/quidem/DruidQuidemTestBase.java](sql/src/test/java/org/apache/druid/quidem/DruidQuidemTestBase.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/util/FakeIndexTaskUtil.java](sql/src/test/java/org/apache/druid/sql/calcite/util/FakeIndexTaskUtil.java)
- [sql/src/test/quidem/sampledataset/rollup-index.json](sql/src/test/quidem/sampledataset/rollup-index.json)
- [website/README.md](website/README.md)
- [website/docusaurus.config.js](website/docusaurus.config.js)
- [website/package-lock.json](website/package-lock.json)
- [website/package.json](website/package.json)
- [website/script/notify-spellcheck-issues](website/script/notify-spellcheck-issues)
- [website/static/css/custom.css](website/static/css/custom.css)

</details>



This document covers the development workflows, build system, testing infrastructure, release procedures, and operational configuration for Apache Druid contributors and operators. It describes the Maven-based build system, the CI/CD pipeline architecture, the Apache Software Foundation release process, and configuration management patterns used across the project.

For information about the core architecture and service components, see [Core Architecture](#1.1). For details about specific ingestion or query systems, see [Data Ingestion](#3) and [Query System](#4).

---

## Build System Overview

Druid uses Maven for its build system, organized as a multi-module project. The build system handles compilation, dependency management, extension loading, license compliance verification, and artifact generation.

### Maven Project Structure

```mermaid
graph TB
    root["druid (parent POM)"]
    
    root --> processing["processing<br/>Core segment handling"]
    root --> server["server<br/>Service infrastructure"]
    root --> indexing_service["indexing-service<br/>Task management"]
    root --> msq["multi-stage-query<br/>MSQ engine"]
    root --> sql["sql<br/>SQL layer"]
    root --> services["services<br/>Executable services"]
    root --> distribution["distribution<br/>Release packaging"]
    root --> web_console["web-console<br/>UI application"]
    
    root --> ext_core["extensions-core/*<br/>Core extensions"]
    root --> ext_contrib["extensions-contrib/*<br/>Community extensions"]
    
    ext_core --> s3_ext["s3-extensions"]
    ext_core --> kafka_ext["kafka-indexing-service"]
    
    services --> lib_deps["All module dependencies"]
    distribution --> services
```

**Sources:** [README.md:43-45](), [dev/intellij-setup.md:66-70]()

### Key Maven Profiles

The build process is controlled by several key Maven profiles:

| Profile | Purpose |
|---------------|---------|
| `-Pdist` | Distribution profile: Generates binary tarballs and pulls in core extensions to `distribution/target/extensions`. |
| `-Pskip-static-checks` | Skips checkstyle and other static analysis to speed up local builds. |
| `-Dweb.console.skip=true` | Skips building the React-based Web Console to save time when focusing on backend changes. |

**Sources:** [dev/intellij-setup.md:66-70](), [.github/workflows/cron-job-its.yml:49-49]()

### License Compliance System

Druid maintains strict license compliance. Contributors must update `licenses.yaml` when adding or updating dependencies to assist in generating `LICENSE` and `NOTICE` files for ASF releases.

**Sources:** [CONTRIBUTING.md:40-42](), [NOTICE:1-5]()

For more details on the build process, see [Build System](#6.1).

---

## Testing Infrastructure

Druid employs a comprehensive testing strategy including unit tests, integration tests (ITs), and static checks via GitHub Actions.

### CI/CD Pipeline

The project uses GitHub Actions for continuous integration. The `unit-and-integration-tests-unified.yml` workflow orchestrates the primary test suites.

| Workflow | Role | File Path |
| :--- | :--- | :--- |
| Static Checks | Runs Checkstyle, packaging checks, and web-console checks. | [.github/workflows/static-checks.yml:16-70]() |
| Unit Tests | Executes Java tests using a matrix of patterns (e.g., `C*`, `N*`). | [.github/workflows/ci.yml:22-36]() |
| Cron Job ITs | Daily security vulnerability scans and long-running integration tests. | [.github/workflows/cron-job-its.yml:16-31]() |

**Sources:** [README.md:26-33](), [.github/workflows/unit-and-integration-tests-unified.yml:16-60]()

### Test Environments

Integration tests often rely on Docker-based services. The CI environment pre-pulls images for Kafka, Postgres, Minio, and others.

**Sources:** [.github/workflows/worker.yml:89-103]()

### Code Coverage

Druid enforces code coverage using JaCoCo. PRs are monitored for coverage regressions via the `reporting-jacoco-coverage-failures` job.

**Sources:** [README.md:20-20](), [dev/intellij-setup.md:38-43](), [.github/workflows/ci.yml:43-52]()

For more details on the testing frameworks, see [Testing Infrastructure](#6.2).

---

## Release Process

As an Apache Software Foundation project, Druid follows a formal release process. Contributors are required to provide release notes for any user-impacting changes, identifying impact on UI, API, configuration, or performance.

**Sources:** [CONTRIBUTING.md:143-168](), [.github/pull_request_template.md:40-47]()

For detailed procedures, see [Release Process](#6.3).

---

## Configuration and Metrics

Druid services are configured through runtime properties and environment variables. The system provides operational visibility via SQL-based system tables (e.g., `sys.segments`, `sys.tasks`) accessible through the Web Console.

**Sources:** [README.md:68-72](), [dev/intellij-setup.md:77-77]()

For detailed configuration parameters, see [Configuration and Metrics](#6.4).

---

## Security

Druid's security framework covers authentication, authorization, and TLS. Development environments can be configured with specific security extensions, such as `openldap` for testing authentication flows.

**Sources:** [.github/workflows/worker.yml:101-101](), [dev/intellij-setup.md:53-56]()

For security configuration details, see [Security](#6.5).

---

## Extensions

Druid's functionality is extended through a plugin architecture. Core extensions are maintained within the main repository under `extensions-core/`, while community plugins reside in `extensions-contrib/`.

**Sources:** [dev/intellij-setup.md:68-69](), [extensions-contrib/README.md:1-5]()

For the full list of extensions and development guides, see [Extensions](#6.6).

---

## Development Environment Setup

Contributors typically use IntelliJ IDEA for development, utilizing provided formatting and checkstyle configurations.

### Debugging Workflow

```mermaid
graph LR
    subgraph "IntelliJ IDEA [Remote Configuration]"
        debug_cfg["Debugger UI"]
    end
    
    subgraph "Druid Process [JVM]"
        jdwp["-agentlib:jdwp=transport=dt_socket"]
        service["org.apache.druid.cli.Main"]
    end
    
    debug_cfg -->|Connects to PORT| jdwp
    jdwp --> service
```

**Key Setup Steps:**
1. **SDK**: Configure the project SDK as `1.8` (alias) to match the project's metadata.
2. **Formatting**: Import `dev/druid_intellij_formatting.xml`.
3. **Remote Debugging**: Enable JDWP in the target Druid process (e.g., `address=5005`) and attach using an IntelliJ "Remote JVM Debug" configuration.
4. **Peon Debugging**: To debug workers, set `druid.indexer.runner.javaOptsArray` to include JDWP settings.

**Sources:** [dev/intellij-setup.md:26-32](), [dev/intellij-setup.md:72-85](), [dev/intellij-setup.md:95-95]()

### Git Workflow

Druid uses a standard GitHub fork-and-pull-request model.

1. Fork `apache/druid` and clone locally.
2. Create a feature branch from `upstream/master`.
3. Before submitting, squash related commits and rebase.
4. Use the `pull_request_template.md` to describe changes, design decisions, and release notes.

**Sources:** [CONTRIBUTING.md:46-115](), [.github/pull_request_template.md:1-72]()

---

