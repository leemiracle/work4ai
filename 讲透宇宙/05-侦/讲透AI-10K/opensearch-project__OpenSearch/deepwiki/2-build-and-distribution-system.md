<!-- source: DeepWiki mcp.deepwiki.com · repo opensearch-project/OpenSearch · page 2 Build and Distribution System · fetched 2026-11-19 -->

# Build and Distribution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/bwcVersions](.ci/bwcVersions)
- [.github/ISSUE_TEMPLATE/bug_template.yml](.github/ISSUE_TEMPLATE/bug_template.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/benchmark-configs.json](.github/benchmark-configs.json)
- [.github/workflows/add-performance-comment.yml](.github/workflows/add-performance-comment.yml)
- [.github/workflows/assemble.yml](.github/workflows/assemble.yml)
- [.github/workflows/auto-release.yml](.github/workflows/auto-release.yml)
- [.github/workflows/benchmark-pull-request.yml](.github/workflows/benchmark-pull-request.yml)
- [.github/workflows/create-documentation-issue.yml](.github/workflows/create-documentation-issue.yml)
- [.github/workflows/dependabot_pr.yml](.github/workflows/dependabot_pr.yml)
- [.github/workflows/gradle-check.yml](.github/workflows/gradle-check.yml)
- [.github/workflows/links.yml](.github/workflows/links.yml)
- [.github/workflows/lucene-snapshots.yml](.github/workflows/lucene-snapshots.yml)
- [.github/workflows/poc-checklist.yml](.github/workflows/poc-checklist.yml)
- [.github/workflows/publish-maven-snapshots.yml](.github/workflows/publish-maven-snapshots.yml)
- [.github/workflows/triage.yml](.github/workflows/triage.yml)
- [.github/workflows/version.yml](.github/workflows/version.yml)
- [.github/workflows/wrapper.yml](.github/workflows/wrapper.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [PERFORMANCE_BENCHMARKS.md](PERFORMANCE_BENCHMARKS.md)
- [README.md](README.md)
- [build.gradle](build.gradle)
- [buildSrc/build.gradle](buildSrc/build.gradle)
- [buildSrc/src/integTest/groovy/org/opensearch/gradle/OpenSearchTestBasePluginFuncTest.groovy](buildSrc/src/integTest/groovy/org/opensearch/gradle/OpenSearchTestBasePluginFuncTest.groovy)
- [buildSrc/src/main/groovy/org/opensearch/gradle/test/TestWithDependenciesPlugin.groovy](buildSrc/src/main/groovy/org/opensearch/gradle/test/TestWithDependenciesPlugin.groovy)
- [buildSrc/src/main/java/org/opensearch/gradle/Architecture.java](buildSrc/src/main/java/org/opensearch/gradle/Architecture.java)
- [buildSrc/src/main/java/org/opensearch/gradle/Jdk.java](buildSrc/src/main/java/org/opensearch/gradle/Jdk.java)
- [buildSrc/src/main/java/org/opensearch/gradle/JdkDownloadPlugin.java](buildSrc/src/main/java/org/opensearch/gradle/JdkDownloadPlugin.java)
- [buildSrc/src/main/java/org/opensearch/gradle/LoggedExec.java](buildSrc/src/main/java/org/opensearch/gradle/LoggedExec.java)
- [buildSrc/src/main/java/org/opensearch/gradle/RepositoriesSetupPlugin.java](buildSrc/src/main/java/org/opensearch/gradle/RepositoriesSetupPlugin.java)
- [buildSrc/src/main/java/org/opensearch/gradle/precommit/ThirdPartyAuditPrecommitPlugin.java](buildSrc/src/main/java/org/opensearch/gradle/precommit/ThirdPartyAuditPrecommitPlugin.java)
- [buildSrc/src/main/java/org/opensearch/gradle/precommit/ThirdPartyAuditTask.java](buildSrc/src/main/java/org/opensearch/gradle/precommit/ThirdPartyAuditTask.java)
- [buildSrc/src/main/java/org/opensearch/gradle/test/DistroTestPlugin.java](buildSrc/src/main/java/org/opensearch/gradle/test/DistroTestPlugin.java)
- [buildSrc/src/test/java/org/opensearch/gradle/ArchitectureTests.java](buildSrc/src/test/java/org/opensearch/gradle/ArchitectureTests.java)
- [buildSrc/src/test/java/org/opensearch/gradle/JdkDownloadPluginDependencyNotationTests.java](buildSrc/src/test/java/org/opensearch/gradle/JdkDownloadPluginDependencyNotationTests.java)
- [buildSrc/src/test/java/org/opensearch/gradle/JdkDownloadPluginSetupRepositoryTests.java](buildSrc/src/test/java/org/opensearch/gradle/JdkDownloadPluginSetupRepositoryTests.java)
- [buildSrc/src/test/java/org/opensearch/gradle/JdkDownloadPluginTests.java](buildSrc/src/test/java/org/opensearch/gradle/JdkDownloadPluginTests.java)
- [buildSrc/src/test/java/org/opensearch/gradle/plugin/OptionalDependenciesPluginTests.java](buildSrc/src/test/java/org/opensearch/gradle/plugin/OptionalDependenciesPluginTests.java)
- [buildSrc/src/test/resources/plugin/optional-dependencies.gradle](buildSrc/src/test/resources/plugin/optional-dependencies.gradle)
- [buildSrc/src/testKit/opensearch.build/build.gradle](buildSrc/src/testKit/opensearch.build/build.gradle)
- [buildSrc/src/testKit/testingConventions/build.gradle](buildSrc/src/testKit/testingConventions/build.gradle)
- [buildSrc/src/testKit/thirdPartyAudit/build.gradle](buildSrc/src/testKit/thirdPartyAudit/build.gradle)
- [buildSrc/src/testKit/thirdPartyAudit/sample_jars/build.gradle](buildSrc/src/testKit/thirdPartyAudit/sample_jars/build.gradle)
- [buildSrc/version.properties](buildSrc/version.properties)
- [distribution/archives/build.gradle](distribution/archives/build.gradle)
- [distribution/build.gradle](distribution/build.gradle)
- [distribution/docker/build.gradle](distribution/docker/build.gradle)
- [distribution/docker/docker-build-context/build.gradle](distribution/docker/docker-build-context/build.gradle)
- [distribution/docker/src/docker/Dockerfile](distribution/docker/src/docker/Dockerfile)
- [doc-tools/build.gradle](doc-tools/build.gradle)
- [gradle.properties](gradle.properties)
- [gradle/code-coverage.gradle](gradle/code-coverage.gradle)
- [gradle/libs.versions.toml](gradle/libs.versions.toml)
- [gradle/runtime-jdk-provision.gradle](gradle/runtime-jdk-provision.gradle)
- [libs/build.gradle](libs/build.gradle)
- [libs/core/src/main/java/org/opensearch/Version.java](libs/core/src/main/java/org/opensearch/Version.java)
- [plugins/ingest-attachment/build.gradle](plugins/ingest-attachment/build.gradle)
- [plugins/repository-azure/build.gradle](plugins/repository-azure/build.gradle)
- [plugins/repository-gcs/build.gradle](plugins/repository-gcs/build.gradle)
- [plugins/repository-hdfs/build.gradle](plugins/repository-hdfs/build.gradle)
- [plugins/repository-hdfs/licenses/commons-configuration2-2.15.0.jar.sha1](plugins/repository-hdfs/licenses/commons-configuration2-2.15.0.jar.sha1)
- [plugins/repository-hdfs/src/test/resources/org/opensearch/bootstrap/test.policy](plugins/repository-hdfs/src/test/resources/org/opensearch/bootstrap/test.policy)
- [plugins/transport-reactor-netty4/build.gradle](plugins/transport-reactor-netty4/build.gradle)
- [server/build.gradle](server/build.gradle)
- [server/src/main/java/org/opensearch/bootstrap/SystemCallFilter.java](server/src/main/java/org/opensearch/bootstrap/SystemCallFilter.java)
- [settings.gradle](settings.gradle)
- [test/fixtures/azure-fixture/build.gradle](test/fixtures/azure-fixture/build.gradle)
- [test/fixtures/gcs-fixture/build.gradle](test/fixtures/gcs-fixture/build.gradle)
- [test/fixtures/hdfs-fixture/build.gradle](test/fixtures/hdfs-fixture/build.gradle)
- [test/fixtures/hdfs-fixture/src/main/java/hdfs/MiniHDFS.java](test/fixtures/hdfs-fixture/src/main/java/hdfs/MiniHDFS.java)
- [test/fixtures/krb5kdc-fixture/build.gradle](test/fixtures/krb5kdc-fixture/build.gradle)
- [test/fixtures/krb5kdc-fixture/docker-compose.yml](test/fixtures/krb5kdc-fixture/docker-compose.yml)
- [test/fixtures/krb5kdc-fixture/src/main/resources/env.properties](test/fixtures/krb5kdc-fixture/src/main/resources/env.properties)
- [test/fixtures/minio-fixture/build.gradle](test/fixtures/minio-fixture/build.gradle)
- [test/fixtures/s3-fixture/build.gradle](test/fixtures/s3-fixture/build.gradle)

</details>



This document describes the Gradle-based build and distribution system for OpenSearch, including the multi-project structure, build plugins, CI/CD infrastructure, distribution packaging, and version management. For detailed information about specific testing frameworks and test cluster management, see [Testing Framework and Test Clusters](#2.5). For information about version numbering and BWC testing, see [Version Management and Backward Compatibility Testing](#2.4).

## Overview

OpenSearch uses a sophisticated Gradle-based build system that manages compilation, testing, packaging, and distribution across multiple platforms and architectures. The build system is organized as a multi-project Gradle build with custom plugins defined in `buildSrc/` that provide specialized functionality for building OpenSearch distributions, managing dependencies, and orchestrating tests.

The build infrastructure supports:
- Multi-platform distributions (Linux, Darwin, Windows, FreeBSD) [distribution/archives/build.gradle:103-235]().
- Multi-architecture builds (x64, arm64, s390x, ppc64le, riscv64) [distribution/docker/build.gradle:53]().
- Multiple packaging formats (tar, zip, deb, rpm, Docker) [build.gradle:55-62]().
- Backward compatibility testing across versions [.ci/bwcVersions:1-63]().
- Automated CI/CD workflows using GitHub Actions and Jenkins [.github/workflows/gradle-check.yml:1-152]().

**Sources:** [build.gradle:54-62](), [buildSrc/build.gradle:34-45](), [settings.gradle:25-135]()

## Gradle Multi-Project Structure

The OpenSearch build is organized as a Gradle multi-project build with projects declared in [settings.gradle:25-135](). The root project coordinates all subprojects, which include core libraries, modules, plugins, and distribution assembly logic.

Title: OpenSearch Gradle Multi-Project Structure
```mermaid
graph TB
    Root["Root Project (build.gradle)"]
    BuildTools["build-tools"]
    Server["server"]
    Libs["libs/*"]
    Modules["modules/*"]
    Plugins["plugins/*"]
    Distribution["distribution/*"]
    TestFramework["test:framework"]
    
    Root --> BuildTools
    Root --> Server
    Root --> Libs
    Root --> Modules
    Root --> Plugins
    Root --> Distribution
    Root --> TestFramework
    
    Libs --> OpenSearchCommon["opensearch-common"]
    Libs --> OpenSearchCore["opensearch-core"]
    
    Distribution --> Archives["archives/*"]
    Distribution --> Docker["docker"]
    Distribution --> Packages["packages/*"]
    
    Archives --> LinuxTar["linux-tar"]
    Archives --> DarwinTar["darwin-tar"]
    Archives --> WindowsZip["windows-zip"]
```
**Sources:** [settings.gradle:25-135](), [build.gradle:86-90]()

Projects are automatically discovered and included via the `addSubProjects()` function in [settings.gradle:100-114](), which recursively scans directories for `build.gradle` files.

### Root Build Configuration

The root [build.gradle]() defines common configuration applied to all projects:

| Configuration Aspect | Location | Description |
|---------------------|----------|-------------|
| Group and Version | [build.gradle:86-90]() | Sets `group = 'org.opensearch'` and version from `VersionProperties` |
| Maven Publishing | [build.gradle:106-142]() | Configures publishing to local test repo and AWS S3 snapshots |
| FIPS Configuration | [build.gradle:81-83]() | Applies FIPS security configuration to all projects |
| License Setup | [build.gradle:101-124]() | Appends Apache 2.0 license and developer info to generated POMs |

For details on the Gradle setup and module organization, see [Gradle Multi-Project Structure and Build Configuration](#2.1).

**Sources:** [build.gradle:81-142](), [build.gradle:150-159]()

### BuildSrc Custom Plugins

The `buildSrc/` directory contains custom Gradle plugins and build logic. It uses a `version.properties` file to propagate the current OpenSearch version and dependency versions to the rest of the build [buildSrc/build.gradle:53-71]().

Title: BuildSrc Version and Dependency Management
```mermaid
graph LR
    subgraph "buildSrc Logic"
        VPL["VersionPropertiesLoader.java"]
        VSrc["buildSrc/version.properties"]
        LVT["gradle/libs.versions.toml"]
    end
    
    subgraph "Build Consumers"
        BuildG["root build.gradle"]
        PluginG["plugin build.gradle"]
    end
    
    VPL --> VSrc
    VSrc -- "version = props.getProperty('opensearch')" --> BuildG
    LVT -- "api '...:${versions.netty}'" --> PluginG
```
**Sources:** [buildSrc/build.gradle:60-67](), [buildSrc/version.properties:2](), [gradle/libs.versions.toml:1-43]()

The `buildSrc/` project itself requires Java 21 minimum [buildSrc/build.gradle:77-79](). Key dependencies include Nebula publishing, shadow plugin, and docker-compose [buildSrc/build.gradle:128-138]().

**Sources:** [buildSrc/build.gradle:34-177]()

## CI/CD Infrastructure

OpenSearch uses a hybrid CI/CD approach with GitHub Actions for orchestration and Jenkins for heavy-duty build and test execution.

Title: CI/CD Workflow Architecture
```mermaid
graph TB
    subgraph "GitHub Actions Workflows"
        GC_YML[".github/workflows/gradle-check.yml"]
        AS_YML[".github/workflows/assemble.yml"]
        V_YML[".github/workflows/version.yml"]
    end
    
    subgraph "Jenkins Execution"
        GC_SH[".ci/jenkins/scripts/gradle-check.sh"]
    end
    
    Trigger["Pull Request / Push"] --> GC_YML
    GC_YML -- "bash .ci/jenkins/scripts/gradle-check.sh" --> GC_SH
    GC_SH -- "reports result" --> GC_YML
    GC_YML -- "Upload Coverage" --> CodeCov["CodeCov Action"]
```
**Sources:** [.github/workflows/gradle-check.yml:1-146](), [.github/workflows/gradle-check.yml:124]()

The primary CI workflow is `gradle-check.yml`, which triggers on pull requests and pushes to main branches [.github/workflows/gradle-check.yml:2-9](). It invokes Jenkins via `gradle-check.sh` and reports results back to GitHub via comments and status checks [.github/workflows/gradle-check.yml:141-152]().

For details on CI/CD pipelines, see [CI/CD Workflows and Testing Infrastructure](#2.2).

## Distribution Assembly and Packaging

OpenSearch produces multiple distribution formats for different platforms and use cases. The distribution assembly is coordinated by the `distribution` project.

- **Archive Distributions:** Defined in [distribution/archives/build.gradle:103-235](). Variants include Linux (tar), Darwin (tar), and Windows (zip).
- **Docker Distributions:** Built with multi-architecture support and custom Dockerfiles [distribution/docker/build.gradle:53](), [distribution/docker/src/docker/Dockerfile]().
- **Cloud Repository Plugins:** Specific plugins like Azure [plugins/repository-azure/build.gradle:41-44](), GCS [plugins/repository-gcs/build.gradle:52-55](), and HDFS [plugins/repository-hdfs/build.gradle:45-48]() are bundled into distributions.

For details on how these are built, see [Distribution Assembly and Packaging](#2.3).

**Sources:** [distribution/archives/build.gradle:103-235](), [distribution/docker/build.gradle:53]()

## Version Management

OpenSearch version management integrates with BWC (Backward Compatibility) testing and supports snapshot builds.

- **Version Properties:** Centralized in `buildSrc/version.properties` [buildSrc/version.properties:2]() and `gradle/libs.versions.toml` [gradle/libs.versions.toml:2]().
- **BWC Versions:** Tracked in [.ci/bwcVersions:1-63]() and used to verify compatibility during the build process.
- **Version Class:** The core `Version` class [libs/core/src/main/java/org/opensearch/Version.java:59]() contains the source of truth for released and unreleased versions [libs/core/src/main/java/org/opensearch/Version.java:115-143]().

For details on versioning and BWC, see [Version Management and Backward Compatibility Testing](#2.4).

**Sources:** [libs/core/src/main/java/org/opensearch/Version.java:59-143](), [.ci/bwcVersions:1-63]()

## Testing Infrastructure

OpenSearch employs multiple testing strategies coordinated through the build system.

- **Test Fixtures:** Gradle-based test fixtures provide external service dependencies, such as the HDFS fixture [test/fixtures/hdfs-fixture/build.gradle:39-98]() or the Azure fixture [plugins/repository-azure/build.gradle:88]().
- **Integration Tests:** REST-based integration tests are configured via plugins like `opensearch.yaml-rest-test` [plugins/repository-azure/build.gradle:38]() and `opensearch.rest-test` [plugins/repository-hdfs/build.gradle:43]().
- **Dependency Auditing:** The `thirdPartyAudit` task ensures that all third-party dependencies comply with licensing and security requirements [plugins/repository-azure/107-150](), [plugins/repository-gcs/146-170]().

For details on the testing framework, see [Testing Framework and Test Clusters](#2.5).

**Sources:** [test/fixtures/hdfs-fixture/build.gradle:39-98](), [plugins/repository-hdfs/build.gradle:140-184](), [plugins/repository-gcs/build.gradle:146-170]()

---

