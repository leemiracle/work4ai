<!-- source: DeepWiki mcp.deepwiki.com · repo apache/kafka · page 8 Operations and Development · fetched 2026-11-19 -->

# Operations and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [LICENSE-binary](LICENSE-binary)
- [NOTICE](NOTICE)
- [NOTICE-binary](NOTICE-binary)
- [Vagrantfile](Vagrantfile)
- [bin/kafka-run-class.sh](bin/kafka-run-class.sh)
- [bin/windows/kafka-run-class.bat](bin/windows/kafka-run-class.bat)
- [build.gradle](build.gradle)
- [checkstyle/.scalafmt.conf](checkstyle/.scalafmt.conf)
- [checkstyle/import-control-core.xml](checkstyle/import-control-core.xml)
- [checkstyle/import-control.xml](checkstyle/import-control.xml)
- [checkstyle/suppressions.xml](checkstyle/suppressions.xml)
- [committer-tools/kafka-merge-pr.py](committer-tools/kafka-merge-pr.py)
- [config/tools-log4j2.yaml](config/tools-log4j2.yaml)
- [docker/native/native_command.sh](docker/native/native_command.sh)
- [gradle.properties](gradle.properties)
- [gradle/dependencies.gradle](gradle/dependencies.gradle)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [streams/quickstart/java/pom.xml](streams/quickstart/java/pom.xml)
- [streams/quickstart/java/src/main/resources/archetype-resources/pom.xml](streams/quickstart/java/src/main/resources/archetype-resources/pom.xml)
- [streams/quickstart/pom.xml](streams/quickstart/pom.xml)
- [streams/src/main/java/org/apache/kafka/streams/state/internals/RocksDBGenericOptionsToDbOptionsColumnFamilyOptionsAdapter.java](streams/src/main/java/org/apache/kafka/streams/state/internals/RocksDBGenericOptionsToDbOptionsColumnFamilyOptionsAdapter.java)
- [streams/src/test/java/org/apache/kafka/streams/state/internals/BlockBasedTableConfigWithAccessibleCacheTest.java](streams/src/test/java/org/apache/kafka/streams/state/internals/BlockBasedTableConfigWithAccessibleCacheTest.java)
- [streams/src/test/java/org/apache/kafka/streams/state/internals/RocksDBGenericOptionsToDbOptionsColumnFamilyOptionsAdapterTest.java](streams/src/test/java/org/apache/kafka/streams/state/internals/RocksDBGenericOptionsToDbOptionsColumnFamilyOptionsAdapterTest.java)
- [tests/README.md](tests/README.md)
- [tests/docker/Dockerfile](tests/docker/Dockerfile)
- [tests/docker/ducker-ak](tests/docker/ducker-ak)
- [tests/docker/requirements.txt](tests/docker/requirements.txt)
- [tests/docker/run_tests.sh](tests/docker/run_tests.sh)
- [tests/kafkatest/__init__.py](tests/kafkatest/__init__.py)
- [tests/kafkatest/services/security/templates/jaas.conf](tests/kafkatest/services/security/templates/jaas.conf)
- [tests/kafkatest/version.py](tests/kafkatest/version.py)
- [tests/setup.cfg](tests/setup.cfg)
- [tests/setup.py](tests/setup.py)
- [tests/unit/setup.cfg](tests/unit/setup.cfg)
- [vagrant/README.md](vagrant/README.md)
- [vagrant/base.sh](vagrant/base.sh)
- [wrapper.gradle](wrapper.gradle)

</details>



This page provides information for operators and developers working with or contributing to Apache Kafka. It covers the build system, testing infrastructure, code quality tools, configuration management, and upgrade procedures.

For information about deploying and configuring Kafka in production, see [Broker Architecture](#2). For details on client library development, see [Client Libraries](#5). For stream processing application development, see [Kafka Streams](#6).

---

## Purpose and Scope

This section documents:
- **Build System**: Gradle build configuration, module structure, and dependency management [build.gradle:1-50](), [gradle/dependencies.gradle:1-50]().
- **Testing Infrastructure**: Unit tests, integration tests, system tests, and Docker-based testing [tests/docker/Dockerfile:1-43](), [vagrant/base.sh:119-135]().
- **Code Quality**: Checkstyle, SpotBugs, test coverage, and coding standards [checkstyle/import-control.xml:1-30](), [checkstyle/suppressions.xml:1-40]().
- **Configuration Management**: Static and dynamic broker configuration, validation, and reconfiguration [gradle.properties:1-23]().
- **Upgrade Procedures**: Version compatibility and migration strategies [tests/kafkatest/version.py:65-125]().

**Sources:** [build.gradle:1-50](), [gradle/dependencies.gradle:1-50](), [checkstyle/import-control.xml:1-30](), [checkstyle/suppressions.xml:1-40](), [tests/docker/Dockerfile:1-43](), [tests/kafkatest/version.py:65-125](), [gradle.properties:1-23](), [vagrant/base.sh:119-135]()

---

## Build System Architecture

### Gradle Build Structure

Apache Kafka uses Gradle as its build system, with a multi-module project structure defined in [build.gradle:1-140]() and project properties specified in [gradle.properties:1-23](). Centralized dependency management is handled in [gradle/dependencies.gradle:1-165](), and the Gradle wrapper ensures consistent builds across environments [gradle/wrapper/gradle-wrapper.properties:1-10]().

**Build System Overview**

```mermaid
graph TB
    subgraph "Root Build Configuration"
        BuildGradle["build.gradle<br/>Main Build Script"]
        DepsGradle["dependencies.gradle<br/>Version Management"]
        WrapperProps["gradle-wrapper.properties<br/>Gradle Distribution"]
        GradleProps["gradle.properties<br/>Project Properties"]
    end
    
    subgraph "Core Modules"
        Clients[":clients<br/>Java Clients"]
        Core[":core<br/>Scala Broker"]
        Server[":server<br/>Broker Components"]
        Metadata[":metadata<br/>Metadata Management"]
        Raft[":raft<br/>KRaft Consensus"]
    end
    
    subgraph "Coordination Modules"
        GroupCoord[":group-coordinator<br/>Group Management"]
        TransCoord[":transaction-coordinator<br/>Transaction Management"]
    end
    
    subgraph "Additional Modules"
        Streams[":streams<br/>Stream Processing"]
        Connect[":connect<br/>Connect Framework"]
        Tools[":tools<br/>CLI Tools"]
        Storage[":storage<br/>Log Storage"]
    end
    
    BuildGradle --> DepsGradle
    BuildGradle --> Clients
    BuildGradle --> Core
    BuildGradle --> Server
    BuildGradle --> Metadata
    BuildGradle --> Raft
    BuildGradle --> GroupCoord
    BuildGradle --> TransCoord
    BuildGradle --> Streams
    BuildGradle --> Connect
    BuildGradle --> Tools
    BuildGradle --> Storage
    
    DepsGradle --> Clients
    DepsGradle --> Core
    DepsGradle --> Server
```

**Sources:** [build.gradle:1-140](), [gradle/dependencies.gradle:1-165](), [gradle/wrapper/gradle-wrapper.properties:1-10](), [gradle.properties:1-23]()

### Key Build Properties

The build system is configured through properties defined in [build.gradle:52-115]() and [gradle.properties:1-23](). These properties control compiler behavior, test execution, and JVM arguments.

| Property | Purpose | Default Value |
|----------|---------|---------------|
| `minClientJavaVersion` | Minimum Java version for clients [build.gradle:53]() | 11 |
| `minNonClientJavaVersion` | Minimum Java version for broker [build.gradle:54]() | 17 |
| `maxParallelForks` | Test parallelism [build.gradle:80]() | `Runtime.availableProcessors()` |
| `maxScalacThreads` | Scala compiler threads [build.gradle:81]() | `min(CPUs, 8)` |
| `userIgnoreFailures` | Continue on test failures [build.gradle:83]() | false |
| `userMaxTestRetries` | Test retry attempts [build.gradle:85]() | 0 |
| `scalaVersion` | Scala version [gradle.properties:18]() | 2.13.18 |

**Sources:** [build.gradle:52-115](), [gradle.properties:1-23]()

### Dependency Management

Dependencies are managed centrally in [gradle/dependencies.gradle:51-143](). Version definitions are stored in a `versions` map, and library definitions in a `libs` map to ensure consistency across all subprojects.

**Sources:** [gradle/dependencies.gradle:51-143]()

---

## Testing Infrastructure

### Test Execution and CI

Kafka utilizes JUnit 5 for unit and integration tests [gradle/dependencies.gradle:85](). The CI pipeline validates PRs and executes release tarball builds [build.gradle:32-45]().

**Key Test Libraries:**
- **JUnit 5**: [gradle/dependencies.gradle:85]()
- **Mockito**: [gradle/dependencies.gradle:119]()
- **Testcontainers**: [gradle/dependencies.gradle:133]()

**Sources:** [build.gradle:32-45](), [gradle/dependencies.gradle:85-133]()

### System Tests and Versioning

System tests verify compatibility across a wide range of Kafka versions defined in [tests/kafkatest/version.py:135-188](). Docker images for testing are built using the `Dockerfile` in [tests/docker/Dockerfile:1-43](), which supports both standard JVM and GraalVM native images [tests/docker/Dockerfile:24-42](). Vagrant and shell provisioning scripts set up multi-version clusters and tool dependencies [vagrant/base.sh:137-184]().

**System Test Versioning**

```mermaid
graph LR
    subgraph "Natural Language Space"
        DevBranch["Development Branch"]
        LatestStable["Latest Stable Release"]
        OldRelease["Legacy Version"]
    end
    
    subgraph "Code Entity Space"
        KafkaVersionClass["KafkaVersion(LooseVersion)"]
        DEV_BRANCH["DEV_BRANCH ('dev')"]
        DEV_VERSION["DEV_VERSION ('4.5.0-SNAPSHOT')"]
        V_4_2_0["V_4_2_0 ('4.2.0')"]
        GetVersionFunc["get_version(node)"]
    end
    
    DevBranch -.-> DEV_BRANCH
    LatestStable -.-> DEV_VERSION
    OldRelease -.-> V_4_2_0
    
    KafkaVersionClass --> DEV_BRANCH
    KafkaVersionClass --> DEV_VERSION
    GetVersionFunc --> DEV_BRANCH
```

**Sources:** [tests/kafkatest/version.py:21-136](), [tests/docker/Dockerfile:16-43](), [vagrant/base.sh:137-184]()

---

## Code Quality Tools

### Static Analysis

Kafka enforces code quality through Checkstyle, SpotBugs, and Spotless [build.gradle:32-45](). These tools are integrated into the Gradle lifecycle and run during code checks.

**Checkstyle and Import Control:**
Checkstyle uses `import-control.xml` to enforce architectural layering. For example, client code is strictly disallowed from importing server-side `kafka.*` packages to maintain clean separation [checkstyle/import-control.xml:39](). Broker-specific rules are defined in [checkstyle/import-control-core.xml:21-46]().

```mermaid
graph TD
    subgraph "Checkstyle Configuration"
        ImportControl["import-control.xml<br/>Global Layering Rules"]
        ImportControlCore["import-control-core.xml<br/>Broker-Specific Rules"]
        Suppressions["suppressions.xml<br/>Rule Exceptions"]
    end
    
    subgraph "Gradle Tasks"
        CheckstyleTask["./gradlew checkstyleMain"]
        SpotlessTask["./gradlew spotlessCheck"]
        CheckTask["./gradlew check"]
    end
    
    CheckTask --> CheckstyleTask
    CheckTask --> SpotlessTask
    CheckstyleTask --> ImportControl
    CheckstyleTask --> Suppressions
```

**Sources:** [checkstyle/import-control.xml:21-57](), [checkstyle/import-control-core.xml:21-46](), [checkstyle/suppressions.xml:27-125]()

### Suppression Examples
The `suppressions.xml` file allows bypassing complexity or method length checks for specific classes where high complexity is inherent, such as generated code or central managers like `SharePartitionManager` [checkstyle/suppressions.xml:39-44]().

**Sources:** [checkstyle/suppressions.xml:27-80]()

---

## Operations and Upgrades

### Metadata and Versioning

For operators, managing `MetadataVersion` is critical for cluster compatibility. The system tracks command support and feature availability via the `KafkaVersion` class [tests/kafkatest/version.py:21-63]().

| Feature | Supported Since |
|---------|-----------------|
| Bootstrap Server in Topic Command | 2.3.0 [tests/kafkatest/version.py:65-66]() |
| TLS to ZooKeeper | 2.5.0 [tests/kafkatest/version.py:71-73]() |
| Feature Command | 3.8.0 [tests/kafkatest/version.py:97-98]() |
| Command Config (`--command-config`) | 4.2.0 [tests/kafkatest/version.py:100-105]() |

**Sources:** [tests/kafkatest/version.py:65-120]()

### Upgrade Procedures
The `LATEST_STABLE_METADATA_VERSION` is currently `4.4-IV2` [tests/kafkatest/version.py:140](). Upgrades often require environment preparation, such as updating the Zookeeper client to version 3.5.7 for JDK 17 compatibility on older versions [vagrant/base.sh:186-201]().

**Sources:** [tests/kafkatest/version.py:135-140](), [vagrant/base.sh:186-201]()

---

## Child Pages

For detailed information on specific operational and development topics, see the following child pages:

*   [Build System and Project Structure](#8.1) — Details on Gradle tasks, module dependencies, and Java/Scala compiler settings.
*   [Testing and Code Quality](#8.2) — Deep dive into JUnit 5 configurations, Ducktape system tests, and static analysis tools.
*   [Configuration Management](#8.3) — How `ConfigDef` works and how to manage dynamic broker reconfigurations.
*   [Upgrade Procedures](#8.4) — Detailed guides for rolling upgrades and `MetadataVersion` management.
*   [Command-Line Tools](#8.5) — Manual for `kafka-topics.sh`, `kafka-configs.sh`, and other administrative utilities.
*   [Docker and Container Deployment](#8.6) — Information on the official Docker images and `KafkaDockerWrapper`.

---

