<!-- source: DeepWiki mcp.deepwiki.com · repo projectnessie/nessie · page 6 Developer Guide · fetched 2026-11-28 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/ci-incr-build-cache-prepare/action.yml](.github/actions/ci-incr-build-cache-prepare/action.yml)
- [.github/actions/ci-incr-build-cache-save/action.yml](.github/actions/ci-incr-build-cache-save/action.yml)
- [.github/actions/dev-tool-java/action.yml](.github/actions/dev-tool-java/action.yml)
- [.github/actions/free-disk-space/action.yml](.github/actions/free-disk-space/action.yml)
- [.github/actions/patch-git/action.yml](.github/actions/patch-git/action.yml)
- [.github/docker-sync/regsync.sha512](.github/docker-sync/regsync.sha512)
- [.github/docker-sync/regsync.yml](.github/docker-sync/regsync.yml)
- [.github/renovate.json5](.github/renovate.json5)
- [.github/workflows/bump-version.yml](.github/workflows/bump-version.yml)
- [.github/workflows/ci-mac.yml](.github/workflows/ci-mac.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/container-sync.yml](.github/workflows/container-sync.yml)
- [.github/workflows/release-create.yml](.github/workflows/release-create.yml)
- [.github/workflows/release-publish.yml](.github/workflows/release-publish.yml)
- [.github/workflows/snapshot-publish.yml](.github/workflows/snapshot-publish.yml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [bom/build.gradle.kts](bom/build.gradle.kts)
- [build-logic/src/main/kotlin/nessie-conventions-root.gradle.kts](build-logic/src/main/kotlin/nessie-conventions-root.gradle.kts)
- [build-logic/src/main/kotlin/nessie-testing.gradle.kts](build-logic/src/main/kotlin/nessie-testing.gradle.kts)
- [build-tools-integration-tests/build.gradle](build-tools-integration-tests/build.gradle)
- [build-tools-integration-tests/pom.xml](build-tools-integration-tests/pom.xml)
- [build-tools-integration-tests/src/test/java/org/projectnessie/buildtools/TestClassesAvailability.java](build-tools-integration-tests/src/test/java/org/projectnessie/buildtools/TestClassesAvailability.java)
- [build-tools-integration-tests/src/test/java/org/projectnessie/buildtools/TestPublishedPoms.java](build-tools-integration-tests/src/test/java/org/projectnessie/buildtools/TestPublishedPoms.java)
- [compatibility/common/src/main/java/org/projectnessie/tools/compatibility/internal/AbstractMultiVersionExtension.java](compatibility/common/src/main/java/org/projectnessie/tools/compatibility/internal/AbstractMultiVersionExtension.java)
- [compatibility/common/src/main/java/org/projectnessie/tools/compatibility/internal/DependencyResolver.java](compatibility/common/src/main/java/org/projectnessie/tools/compatibility/internal/DependencyResolver.java)
- [gradle/baselibs.versions.toml](gradle/baselibs.versions.toml)
- [gradle/gradlew-include.sh](gradle/gradlew-include.sh)
- [gradle/libs.versions.toml](gradle/libs.versions.toml)
- [gradle/projects.main.properties](gradle/projects.main.properties)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [nessie-iceberg/settings.gradle.kts](nessie-iceberg/settings.gradle.kts)
- [servers/quarkus-common/build.gradle.kts](servers/quarkus-common/build.gradle.kts)
- [servers/quarkus-common/src/main/java/org/projectnessie/quarkus/providers/storage/MongoDB2BackendBuilder.java](servers/quarkus-common/src/main/java/org/projectnessie/quarkus/providers/storage/MongoDB2BackendBuilder.java)
- [servers/quarkus-common/src/main/java/org/projectnessie/quarkus/providers/storage/MongoDBBackendBuilder.java](servers/quarkus-common/src/main/java/org/projectnessie/quarkus/providers/storage/MongoDBBackendBuilder.java)
- [servers/quarkus-secrets/build.gradle.kts](servers/quarkus-secrets/build.gradle.kts)
- [servers/quarkus-server/build.gradle.kts](servers/quarkus-server/build.gradle.kts)
- [servers/quarkus-tests/build.gradle.kts](servers/quarkus-tests/build.gradle.kts)
- [settings.gradle.kts](settings.gradle.kts)
- [site/README.md](site/README.md)
- [site/docs/img/branches.png](site/docs/img/branches.png)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/JUnitCompat.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/JUnitCompat.java)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvDelegatingJupiterConfiguration.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvDelegatingJupiterConfiguration.java)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvDisplayNameGenerator.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvDisplayNameGenerator.java)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvExtensionRegistry.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvExtensionRegistry.java)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvJupiterConfiguration.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvJupiterConfiguration.java)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvTestEngine.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvTestEngine.java)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvTestExtension.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvTestExtension.java)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvTestFilter.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvTestFilter.java)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/ThreadPerTestClassExecutionExecutorService.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/ThreadPerTestClassExecutionExecutorService.java)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/ThreadPerTestClassExecutionTestEngine.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/ThreadPerTestClassExecutionTestEngine.java)
- [testing/multi-env-test-engine/src/test/java/org/projectnessie/tools/compatibility/engine/TestMultiEnvTestEngine.java](testing/multi-env-test-engine/src/test/java/org/projectnessie/tools/compatibility/engine/TestMultiEnvTestEngine.java)
- [tools/dockerbuild/README.md](tools/dockerbuild/README.md)
- [tools/dockerbuild/build-push-images.sh](tools/dockerbuild/build-push-images.sh)
- [tools/server-admin/build.gradle.kts](tools/server-admin/build.gradle.kts)
- [tools/server-admin/src/main/resources/application.properties](tools/server-admin/src/main/resources/application.properties)

</details>



The Developer Guide provides comprehensive information for developers interested in contributing to Project Nessie. This guide covers the project structure, development environment setup, building and testing procedures, and the release process. For user-facing documentation and deployment information, see the [Deployment Guide](#3).

## Project Structure

Nessie uses a modular architecture with clear separation of concerns. The codebase is organized into several key directories, each containing related components.

```mermaid
graph TD
    Root["Project Root"]
    Root --> API["api/"]
    Root --> Servers["servers/"]
    Root --> Versioned["versioned/"]
    Root --> Testing["testing/"]
    Root --> Tools["tools/"]
    Root --> GC["gc/"]
    Root --> CLI["cli/"]
    Root --> Events["events/"]
    Root --> Catalog["catalog/"]
    Root --> Integrations["integrations/"]
    
    API --> Model["model/: Data models"]
    API --> Client["client/: Java client"]
    
    Servers --> QuarkusServer["quarkus-server/: Main server implementation"]
    Servers --> Rest["rest-services/: REST API implementation"]
    Servers --> Services["services/: Core business logic"]
    
    Versioned --> SPI["spi/: Storage provider interface"]
    Versioned --> Storage["storage/: Storage backend implementations"]
    Versioned --> Tests["tests/: Versioning tests"]
    
    Storage --> JDBC["jdbc/, jdbc2/: JDBC storage"]
    Storage --> MongoDB["mongodb/, mongodb2/: MongoDB storage"]
    Storage --> DynamoDB["dynamodb/, dynamodb2/: DynamoDB storage"]
    Storage --> RocksDB["rocksdb/: RocksDB storage"]
    Storage --> InMemory["inmemory/: In-memory storage"]
    Storage --> Cassandra["cassandra/, cassandra2/: Cassandra storage"]
    Storage --> BigTable["bigtable/: BigTable storage"]
    
    Tools --> ServerAdmin["server-admin/: Admin tool"]
    Tools --> DocGenerator["doc-generator/: API doc generator"]
    Tools --> Immutables["immutables/: Immutable objects"]
    
    CLI --> CLIMain["cli/: Command-line interface"]
    CLI --> Grammar["grammar/: Command grammar"]
    
    GC --> GCBase["gc-base/: Garbage collection framework"]
    GC --> GCTool["gc-tool/: GC CLI tool"]
    GC --> Iceberg["gc-iceberg/: Iceberg GC integration"]
```

Sources: [gradle/projects.main.properties:1-123](), [settings.gradle.kts:1-234]()

## Development Environment Setup

### Prerequisites

Before you start developing for Nessie, ensure you have the following prerequisites installed:

1. **Java Development Kit (JDK):**
   - Java 21 is required for building
   - Java 11 is also needed for some Spark-related tests

2. **Git:**
   - Latest version recommended

3. **Gradle:**
   - The project uses Gradle Wrapper, so no separate installation is required

### IDE Setup

#### IntelliJ IDEA

For IntelliJ IDEA, simply import the project as a Gradle project. The Gradle wrapper will handle the rest.

#### Eclipse

For Eclipse, import as a Gradle project.

```mermaid
flowchart LR
    Clone["Clone Repository"] --> SetupJDK["Setup JDK 21"]
    SetupJDK --> GradleImport["Import as Gradle Project"]
    GradleImport --> BuildProject["Build Project"]
    BuildProject --> DevCycle["Start Development Cycle"]
```

Sources: [CONTRIBUTING.md:32-41](), [settings.gradle.kts:21-24]()

## Building and Testing

### Common Gradle Tasks

Nessie uses Gradle as its build system. Here are the common Gradle tasks you'll use during development:

| Task | Description | Command |
|------|-------------|---------|
| Build | Compile the entire project | `./gradlew build` |
| Quick Compile | Compile without checks | `./gradlew jar testClasses` |
| Code Checks | Run style and license checks | `./gradlew codeChecks` |
| Fix Code Style | Automatically fix code style issues | `./gradlew spotlessApply` (or `sAp`) |
| Run Tests | Execute unit tests | `./gradlew test` |
| Run Integration Tests | Execute integration tests | `./gradlew intTest` |
| Local Maven Publish | Publish to local Maven repo | `./gradlew publishToLocalMaven` |

You can abbreviate Gradle task names. For example, `./gradlew spotlessApply` can be shortened to `./gradlew sAp`.

Sources: [CONTRIBUTING.md:41-59](), [.github/workflows/ci.yml:62-96]()

### Project Structure

The Nessie build system uses a multi-module Gradle setup. The main project consists of several subprojects defined in `gradle/projects.main.properties`.

For Spark/Iceberg integration, there's a separate set of projects in `integrations/` that handle different Spark and Scala versions.

Sources: [gradle/projects.main.properties:1-123](), [settings.gradle.kts:147-224]()

### Running Tests

Nessie has several types of tests:

1. **Unit Tests** - Fast tests that don't require external resources
2. **Integration Tests** - Tests that require external resources (databases, etc.)
3. **NesQuEIT Tests** - Nessie-Quarkus-ExtensionsIntegration tests for Spark/Iceberg

```mermaid
flowchart LR
    Developer["Developer"] -- "Code Changes" --> LocalBuild["Local Build"]
    LocalBuild -- "Unit Tests" --> UnitValidation["Unit Test Validation"]
    UnitValidation -- "Success" --> IntTests["Integration Tests"]
    IntTests -- "Success" --> CreatePR["Create Pull Request"]
    CreatePR --> CIBuild["CI Build"]
    CIBuild -- "All Tests" --> Merge["Merge to main"]
```

#### Test Parallelism

Tests are run in parallel to speed up execution. You can control the level of parallelism:

- For integration tests: `-DnessieIntTestParallelism=<number>`
- For unit tests: `-DnessieTestParallelism=<number>`

Sources: [build-logic/src/main/kotlin/nessie-testing.gradle.kts:29-51](), [.github/workflows/ci.yml:113-487]()

### Special Test Considerations

#### Platform Limitations

- Some integration tests may not run on Windows or macOS due to testcontainers limitations
- Linux is the primary development platform
- Docker is required for running integration tests

#### Testcontainers on macOS

```bash
# Install podman using Homebrew
brew install podman
# Initialize and start the podman machine
podman machine init
podman machine start
# Symlink and export environment variables
ln -s /usr/local/bin/podman /usr/local/bin/docker
export DOCKER_HOST="unix://${HOME}/.local/share/containers/podman/machine/podman-machine-default/podman.sock"
```

Sources: [CONTRIBUTING.md:143-176](), [servers/quarkus-server/build.gradle.kts:305-313]()

## Workflow and Contribution Process

### Development Workflow

```mermaid
flowchart LR
    subgraph "Development Process"
        Clone["Clone Repository"]
        Setup["Setup Environment"]
        Branch["Create Branch"]
        Code["Make Changes"]
        Test["Run Tests"]
        Style["Fix Style Issues"]
        PR["Create Pull Request"]
        Review["Address Reviews"]
        Merge["PR Merged"]
    end
    
    Clone --> Setup
    Setup --> Branch
    Branch --> Code
    Code --> Test
    Test --> Style
    Style --> PR
    PR --> Review
    Review --> Merge
```

### Code Style and Formatting

Nessie enforces coding standards for all languages:

- **Java**: Google Style
- **Kotlin**: ktfmt with Google Style
- **Scala**: scalafmt
- **Python**: pep8/black

Style checking is automated through Spotless and other tools. Run `./gradlew spotlessApply` to automatically fix style issues.

Sources: [CONTRIBUTING.md:213-220](), [.github/workflows/ci.yml:91-94]()

### Pull Request Process

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests and style checks
5. Create a pull request
6. Address review comments
7. PR will be merged once approved

For larger changes, create an issue first and discuss the approach with the community.

Sources: [CONTRIBUTING.md:126-133](), [.github/workflows/ci.yml:1-55]()

## Release Process

Nessie uses an automated release process managed through GitHub Actions. The release process involves two main workflows:

1. **Release Creation** - Creates a Git tag for a release
2. **Release Publishing** - Publishes artifacts to Maven Central, Docker images, etc.

### Release Creation Workflow

```mermaid
flowchart TD
    TriggerRelease["Trigger Release Workflow"] --> BumpVersion["Bump to Release Version"]
    BumpVersion --> UpdateDocs["Update Documentation"]
    UpdateDocs --> CreateCommit["Create Release Commit"]
    CreateCommit --> TagRelease["Create Release Tag"]
    TagRelease --> BumpNext["Bump to Next SNAPSHOT Version"]
    BumpNext --> PushChanges["Push Changes"]
    PushChanges --> PublishWorkflow["Trigger Publish Workflow"]
```

The release creation workflow:
1. Bumps the version to a release version
2. Updates documentation files
3. Creates a Git tag
4. Bumps to the next SNAPSHOT version
5. Pushes changes to trigger the publish workflow

Sources: [.github/workflows/release-create.yml:46-244]()

### Release Publishing Workflow

```mermaid
flowchart TD
    TriggeredByTag["Triggered by Tag Push"] --> PrepareRelease["Prepare Artifacts"]
    
    PrepareRelease --> MavenPublish["Publish to Maven Central"]
    PrepareRelease --> OpenAPIPublish["Publish OpenAPI Spec"]
    PrepareRelease --> DockerPublish["Publish Docker Images"]
    PrepareRelease --> HelmPublish["Publish Helm Chart"]
    
    MavenPublish --> CreateGHRelease["Create GitHub Release"]
    OpenAPIPublish --> CreateGHRelease
    DockerPublish --> CreateGHRelease
    HelmPublish --> CreateGHRelease
```

The release publishing workflow:
1. Publishes artifacts to Maven Central
2. Publishes OpenAPI specification
3. Builds and publishes Docker images
4. Publishes Helm chart
5. Creates a GitHub release with release notes

Sources: [.github/workflows/release-publish.yml:38-425]()

### Versioning Strategy

Nessie follows semantic versioning (MAJOR.MINOR.PATCH). The version is stored in `version.txt` at the root of the project.

Sources: [.github/workflows/release-create.yml:73-94](), [.github/workflows/bump-version.yml:77-83]()

## Docker Image Building

Nessie provides Docker images for several components:

1. Nessie Server
2. Nessie GC Tool
3. Nessie Server Admin Tool
4. Nessie CLI

### Building Docker Images Locally

You can build Docker images locally using the provided scripts:

```bash
./tools/dockerbuild/build-push-images.sh \
  --local \
  --gradle-project :nessie-quarkus \
  --project-dir servers/quarkus-server \
  nessie-local
```

For publishing images to registries:

```bash
./tools/dockerbuild/build-push-images.sh \
  --gradle-project :nessie-quarkus \
  --project-dir servers/quarkus-server \
  ghcr.io/projectnessie/nessie
```

The script builds multi-platform images (amd64 and arm64) by default when not in local mode.

Sources: [tools/dockerbuild/build-push-images.sh:25-175](), [.github/workflows/release-publish.yml:157-229]()

## Advanced Topics

### Custom Test Environments

Nessie uses a custom JUnit test engine for running tests in multiple environments:

```mermaid
flowchart TD
    MultiEnvEngine["MultiEnvTestEngine"] --> TestDiscovery["Test Discovery"]
    TestDiscovery --> EnvSetup["Environment Setup"]
    EnvSetup --> Execution["Test Execution"]
    Execution --> EnvCleanup["Environment Cleanup"]
```

The `MultiEnvTestEngine` allows running the same tests across multiple storage backends and configurations.

Sources: [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvTestEngine.java]()

### Build System Structure

The Nessie build system uses Gradle with a custom build-logic module that defines common configurations:

```mermaid
flowchart TD
    Settings["settings.gradle.kts"] --> BuildLogic["build-logic/"]
    BuildLogic --> Conventions["Conventions Plugins"]
    Conventions --> Projects["Project Modules"]
    
    subgraph "Conventions"
        Base["nessie-common-base"]
        Java["nessie-conventions-java"]
        Testing["nessie-testing"]
        Quarkus["nessie-conventions-quarkus"]
    end
    
    subgraph "Key Modules"
        API["API Modules"]
        Server["Server Modules"]
        Storage["Storage Modules"]
        Tools["Tool Modules"]
    end
```

Sources: [settings.gradle.kts:20-21](), [build-logic/src/main/kotlin/nessie-conventions-root.gradle.kts:27-41]()

### Multi-Environment Testing

Nessie supports running tests across multiple storage backends:

- In-memory
- RocksDB
- JDBC (PostgreSQL, H2)
- MongoDB
- DynamoDB
- Cassandra
- BigTable

This is managed through a test extension system that configures different environments for each test run.

Sources: [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvTestEngine.java](), [servers/quarkus-tests/build.gradle.kts:25-36]()

## Troubleshooting

### Common Build Issues

| Issue | Solution |
|-------|----------|
| Build failing with "Java 21 required" | Install JDK 21 and set JAVA_HOME |
| Integration tests failing | Ensure Docker is running and you have sufficient disk space |
| Style check failures | Run `./gradlew spotlessApply` to fix automatically |
| Native image build failing | Increase heap size with `-DquarkusNativeImageXmx=8g` |
| Spark tests failing | Ensure JDK 11 is installed and accessible |

### Useful Environment Variables

| Variable | Purpose | Example |
|----------|---------|---------|
| `ORG_GRADLE_PROJECT_testHeapSize` | Set test heap size | `export ORG_GRADLE_PROJECT_testHeapSize=4g` |
| `ORG_GRADLE_PROJECT_testJvmArgs` | Set JVM args for tests | `export ORG_GRADLE_PROJECT_testJvmArgs="-Xmx8g"` |
| `withMavenLocal` | Use local Maven repo | `-DwithMavenLocal=true` |
| `nessie.intTestParallelism` | Control integration test parallelism | `-Dnessie.intTestParallelism=2` |

Sources: [CONTRIBUTING.md:91-101](), [build-logic/src/main/kotlin/nessie-testing.gradle.kts:29-51]()

---

