<!-- source: DeepWiki mcp.deepwiki.com · repo apache/flink · page 2 Build System and Development · fetched 2026-11-19 -->

# Build System and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/job_init/action.yml](.github/actions/job_init/action.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/community-review.sh](.github/workflows/community-review.sh)
- [.github/workflows/community-review.yml](.github/workflows/community-review.yml)
- [.github/workflows/docs-legacy.yml](.github/workflows/docs-legacy.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.github/workflows/template.flink-ci.yml](.github/workflows/template.flink-ci.yml)
- [.github/workflows/template.pre-compile-checks.yml](.github/workflows/template.pre-compile-checks.yml)
- [.gitignore](.gitignore)
- [.idea/icon.png](.idea/icon.png)
- [.mvn/wrapper/maven-wrapper.properties](.mvn/wrapper/maven-wrapper.properties)
- [README.md](README.md)
- [azure-pipelines.yml](azure-pipelines.yml)
- [docs/layouts/shortcodes/generated/rocksdb_configurable_configuration.html](docs/layouts/shortcodes/generated/rocksdb_configurable_configuration.html)
- [flink-connectors/pom.xml](flink-connectors/pom.xml)
- [flink-dist-scala/pom.xml](flink-dist-scala/pom.xml)
- [flink-dist-scala/src/main/resources/META-INF/NOTICE](flink-dist-scala/src/main/resources/META-INF/NOTICE)
- [flink-dist-scala/src/main/resources/META-INF/licenses/LICENSE.scala](flink-dist-scala/src/main/resources/META-INF/licenses/LICENSE.scala)
- [flink-dist/src/main/resources/META-INF/NOTICE](flink-dist/src/main/resources/META-INF/NOTICE)
- [flink-end-to-end-tests/run-nightly-tests.sh](flink-end-to-end-tests/run-nightly-tests.sh)
- [flink-end-to-end-tests/test-scripts/common.sh](flink-end-to-end-tests/test-scripts/common.sh)
- [flink-end-to-end-tests/test-scripts/common_docker.sh](flink-end-to-end-tests/test-scripts/common_docker.sh)
- [flink-end-to-end-tests/test-scripts/kafka-common.sh](flink-end-to-end-tests/test-scripts/kafka-common.sh)
- [flink-end-to-end-tests/test-scripts/test-runner-common.sh](flink-end-to-end-tests/test-scripts/test-runner-common.sh)
- [flink-end-to-end-tests/test-scripts/test_confluent_schema_registry.sh](flink-end-to-end-tests/test-scripts/test_confluent_schema_registry.sh)
- [flink-end-to-end-tests/test-scripts/test_kubernetes_pyflink_application.sh](flink-end-to-end-tests/test-scripts/test_kubernetes_pyflink_application.sh)
- [flink-end-to-end-tests/test-scripts/test_pyflink.sh](flink-end-to-end-tests/test-scripts/test_pyflink.sh)
- [flink-end-to-end-tests/test-scripts/test_pyflink_yarn.sh](flink-end-to-end-tests/test-scripts/test_pyflink_yarn.sh)
- [flink-end-to-end-tests/test-scripts/test_tpcds.sh](flink-end-to-end-tests/test-scripts/test_tpcds.sh)
- [flink-examples/flink-examples-build-helper/flink-examples-streaming-state-machine/src/main/resources/META-INF/NOTICE](flink-examples/flink-examples-build-helper/flink-examples-streaming-state-machine/src/main/resources/META-INF/NOTICE)
- [flink-filesystems/flink-azure-fs-hadoop/src/main/resources/META-INF/NOTICE](flink-filesystems/flink-azure-fs-hadoop/src/main/resources/META-INF/NOTICE)
- [flink-filesystems/flink-fs-hadoop-shaded/src/main/resources/META-INF/NOTICE](flink-filesystems/flink-fs-hadoop-shaded/src/main/resources/META-INF/NOTICE)
- [flink-filesystems/flink-gs-fs-hadoop/src/main/resources/META-INF/NOTICE](flink-filesystems/flink-gs-fs-hadoop/src/main/resources/META-INF/NOTICE)
- [flink-filesystems/flink-s3-fs-hadoop/src/main/resources/META-INF/NOTICE](flink-filesystems/flink-s3-fs-hadoop/src/main/resources/META-INF/NOTICE)
- [flink-filesystems/flink-s3-fs-presto/src/main/resources/META-INF/NOTICE](flink-filesystems/flink-s3-fs-presto/src/main/resources/META-INF/NOTICE)
- [flink-formats/flink-avro-confluent-registry/pom.xml](flink-formats/flink-avro-confluent-registry/pom.xml)
- [flink-formats/flink-sql-avro-confluent-registry/src/main/resources/META-INF/NOTICE](flink-formats/flink-sql-avro-confluent-registry/src/main/resources/META-INF/NOTICE)
- [flink-formats/flink-sql-avro/src/main/resources/META-INF/NOTICE](flink-formats/flink-sql-avro/src/main/resources/META-INF/NOTICE)
- [flink-kubernetes/src/main/resources/META-INF/NOTICE](flink-kubernetes/src/main/resources/META-INF/NOTICE)
- [flink-python/README.md](flink-python/README.md)
- [flink-python/apache-flink-libraries/setup.py](flink-python/apache-flink-libraries/setup.py)
- [flink-python/dev/build-wheels.sh](flink-python/dev/build-wheels.sh)
- [flink-python/dev/lint-python.sh](flink-python/dev/lint-python.sh)
- [flink-python/pom.xml](flink-python/pom.xml)
- [flink-python/pyflink/gen_protos.py](flink-python/pyflink/gen_protos.py)
- [flink-python/pyproject.toml](flink-python/pyproject.toml)
- [flink-python/setup.py](flink-python/setup.py)
- [flink-python/src/main/resources/META-INF/NOTICE](flink-python/src/main/resources/META-INF/NOTICE)
- [flink-python/tox.ini](flink-python/tox.ini)
- [flink-state-backends/flink-statebackend-forst/pom.xml](flink-state-backends/flink-statebackend-forst/pom.xml)
- [flink-state-backends/flink-statebackend-forst/src/test/resources/log4j2-test.properties](flink-state-backends/flink-statebackend-forst/src/test/resources/log4j2-test.properties)
- [flink-state-backends/flink-statebackend-rocksdb/pom.xml](flink-state-backends/flink-statebackend-rocksdb/pom.xml)
- [flink-state-backends/flink-statebackend-rocksdb/src/main/java/org/apache/flink/contrib/streaming/state/EmbeddedRocksDBStateBackend.java](flink-state-backends/flink-statebackend-rocksdb/src/main/java/org/apache/flink/contrib/streaming/state/EmbeddedRocksDBStateBackend.java)
- [flink-state-backends/flink-statebackend-rocksdb/src/main/java/org/apache/flink/contrib/streaming/state/RocksDBConfigurableOptions.java](flink-state-backends/flink-statebackend-rocksdb/src/main/java/org/apache/flink/contrib/streaming/state/RocksDBConfigurableOptions.java)
- [flink-state-backends/pom.xml](flink-state-backends/pom.xml)
- [flink-table/flink-table-planner-loader-bundle/src/main/resources/META-INF/NOTICE](flink-table/flink-table-planner-loader-bundle/src/main/resources/META-INF/NOTICE)
- [flink-test-utils-parent/flink-test-utils-junit/src/main/java/org/apache/flink/util/DockerImageVersions.java](flink-test-utils-parent/flink-test-utils-junit/src/main/java/org/apache/flink/util/DockerImageVersions.java)
- [mvnw](mvnw)
- [mvnw.cmd](mvnw.cmd)
- [pom.xml](pom.xml)
- [tools/azure-pipelines/build-apache-repo.yml](tools/azure-pipelines/build-apache-repo.yml)
- [tools/azure-pipelines/build-nightly-dist.yml](tools/azure-pipelines/build-nightly-dist.yml)
- [tools/azure-pipelines/build-python-wheels.yml](tools/azure-pipelines/build-python-wheels.yml)
- [tools/azure-pipelines/cache_docker_images.sh](tools/azure-pipelines/cache_docker_images.sh)
- [tools/azure-pipelines/e2e-template.yml](tools/azure-pipelines/e2e-template.yml)
- [tools/azure-pipelines/jobs-template.yml](tools/azure-pipelines/jobs-template.yml)
- [tools/ci/alibaba-mirror-settings.xml](tools/ci/alibaba-mirror-settings.xml)
- [tools/ci/compile.sh](tools/ci/compile.sh)
- [tools/ci/compile_ci.sh](tools/ci/compile_ci.sh)
- [tools/ci/flink-ci-tools/src/main/java/org/apache/flink/tools/ci/optional/ShadeOptionalChecker.java](tools/ci/flink-ci-tools/src/main/java/org/apache/flink/tools/ci/optional/ShadeOptionalChecker.java)
- [tools/ci/flink-ci-tools/src/main/java/org/apache/flink/tools/ci/utils/shared/DependencyTree.java](tools/ci/flink-ci-tools/src/main/java/org/apache/flink/tools/ci/utils/shared/DependencyTree.java)
- [tools/ci/flink-ci-tools/src/test/java/org/apache/flink/tools/ci/optional/ShadeOptionalCheckerTest.java](tools/ci/flink-ci-tools/src/test/java/org/apache/flink/tools/ci/optional/ShadeOptionalCheckerTest.java)
- [tools/ci/flink-ci-tools/src/test/java/org/apache/flink/tools/ci/utils/shared/DependencyTreeTest.java](tools/ci/flink-ci-tools/src/test/java/org/apache/flink/tools/ci/utils/shared/DependencyTreeTest.java)
- [tools/ci/google-mirror-settings.xml](tools/ci/google-mirror-settings.xml)
- [tools/ci/license_check.sh](tools/ci/license_check.sh)
- [tools/ci/maven-utils.sh](tools/ci/maven-utils.sh)
- [tools/ci/shade.sh](tools/ci/shade.sh)
- [tools/ci/stage.sh](tools/ci/stage.sh)
- [tools/ci/test_controller.sh](tools/ci/test_controller.sh)
- [tools/ci/ubuntu-mirror-list.txt](tools/ci/ubuntu-mirror-list.txt)
- [tools/ci/verify_bundled_optional.sh](tools/ci/verify_bundled_optional.sh)
- [tools/ci/verify_scala_suffixes.sh](tools/ci/verify_scala_suffixes.sh)
- [tools/releasing/create_binary_release.sh](tools/releasing/create_binary_release.sh)

</details>



This document describes Flink's build infrastructure, development workflow, and continuous integration system. It covers the Maven-based multi-module build, PyFlink packaging, dependency management strategies, and the CI/CD pipeline used to validate changes. For information about deploying built artifacts, see [Deployment](#10). For testing approaches beyond the build system, see [Testing and Quality Assurance](#11).

## Maven Multi-Module Build

Apache Flink uses Maven as its primary build tool, organized as a multi-module project with over 40 modules. The root POM defines global properties, dependency versions, and build profiles that apply across all modules.

### Build Configuration

The root `pom.xml` establishes the foundational build configuration:

- **Java Versions**: Source level 11, target level 17 (configurable via profiles) [pom.xml:134-135]()
- **Scala Version**: 2.12.20 (binary 2.12) with support for cross-compilation [pom.xml:144-145]()
- **Project Version**: 2.4-SNAPSHOT [pom.xml:31-31]()
- **Parent**: `org.apache:apache:35` [pom.xml:21-25]()

Key build properties control memory allocation and parallelism:

| Property | Default Value | Purpose |
|----------|---------------|---------|
| `flink.XmxMax` | 3072m | Maximum heap for build JVM |
| `flink.XmxITCase` | 1536m | Heap per integration test fork |
| `flink.XmxUnitTest` | 768m | Heap per unit test fork |
| `flink.forkCountITCase` | 2 | Parallel forks for integration tests |
| `flink.forkCountUnitTest` | 4 | Parallel forks for unit tests |

Sources: [pom.xml:112-128]()

### Module Structure

The build is organized into functional module groups. The following diagram shows the top-level module organization:

```mermaid
graph TB
    root["flink-parent<br/>org.apache.flink:flink-parent"]
    
    subgraph "Core Modules"
        annotations["flink-annotations"]
        core["flink-core"]
        core_api["flink-core-api"]
        runtime["flink-runtime"]
        runtime_web["flink-runtime-web"]
        streaming["flink-streaming-java"]
        clients["flink-clients"]
    end
    
    subgraph "Python Integration"
        python["flink-python<br/>JAR + Python Package"]
    end
    
    subgraph "Table Ecosystem"
        table["flink-table<br/>Multi-module"]
    end
    
    subgraph "State Backends"
        state["flink-state-backends"]
        rocksdb["flink-statebackend-rocksdb"]
        forst["flink-statebackend-forst"]
    end
    
    subgraph "Deployment"
        kubernetes["flink-kubernetes"]
        yarn["flink-yarn"]
        container["flink-container"]
    end
    
    subgraph "Distribution"
        dist["flink-dist"]
        dist_scala["flink-dist-scala"]
    end
    
    subgraph "Testing"
        tests["flink-tests"]
        e2e["flink-end-to-end-tests"]
        test_utils["flink-test-utils-parent"]
    end
    
    subgraph "Connectors & Formats"
        connectors["flink-connectors"]
        formats["flink-formats"]
        filesystems["flink-filesystems"]
    end
    
    root --> annotations
    root --> core
    root --> core_api
    root --> runtime
    root --> runtime_web
    root --> streaming
    root --> clients
    root --> python
    root --> table
    root --> state
    root --> kubernetes
    root --> yarn
    root --> container
    root --> dist
    root --> dist_scala
    root --> tests
    root --> e2e
    root --> test_utils
    root --> connectors
    root --> formats
    root --> filesystems
    
    state --> rocksdb
    state --> forst
```

Sources: [pom.xml:71-110](), [flink-state-backends/pom.xml:34-40]()

### Dependency Management

Flink employs a centralized dependency management strategy in the root POM using `<dependencyManagement>` to enforce consistent versions across all modules. Key dependency categories include:

**Shaded Dependencies** - Flink maintains shaded versions of common libraries to avoid classpath conflicts:

- `flink-shaded-jackson`: 2.20.1 [pom.xml:131-131]()
- `flink-shaded-version`: 21.0 [pom.xml:130-130]()

**Framework Dependencies**:

- Jackson BOM: 2.21.3 [pom.xml:154-154]()
- Apache Beam: 2.54.0 [pom.xml:164-164]()
- Apache Avro: 1.11.5 [pom.xml:151-151]()
- Scala: 2.12.20 [pom.xml:144-144]()

**Testing Dependencies**:

- JUnit 5: 5.11.4 [pom.xml:158-158]()
- Mockito: 5.19.0 [pom.xml:160-160]()
- AssertJ: 3.27.7 [pom.xml:162-162]()
- Testcontainers: 1.21.4 [pom.xml:167-167]()

Sources: [pom.xml:130-170]()

### Build Profiles

Maven profiles enable conditional build behavior for different environments and requirements:

| Profile | Activation | Purpose |
|---------|-----------|---------|
| `scala-2.12` | Default | Build with Scala 2.12 [pom.xml:145]() |
| `java11-target` | Manual | Target Java 11 bytecode [pom.xml:1003]() |
| `java17-target` | Manual | Target Java 17 bytecode [pom.xml:1017]() |
| `java21-target` | Manual | Target Java 21 bytecode [pom.xml:1031]() |
| `enable-adaptive-scheduler` | Manual | Run tests with adaptive scheduler enabled [tools/azure-pipelines/build-apache-repo.yml:162]() |

Sources: [pom.xml:952-1133](), [tools/azure-pipelines/build-apache-repo.yml:106-162]()

## PyFlink Build Process

PyFlink is a Python API for Flink that bridges Python user code with the Flink Java runtime via Py4J. The build process involves both Maven (for Java components) and Python packaging tools (for the Python package).

### Dual Build System

PyFlink uses two intertwined build systems:

**Maven Build** (`flink-python/pom.xml`):
- Compiles Java components (Py4J gateway, Beam integration) [flink-python/pom.xml:53-124]()
- Shades dependencies (py4j, protobuf, arrow, beam) [flink-python/pom.xml:712-770]()

**Python Build** (`flink-python/setup.py`):
- Creates Python wheel packages [flink-python/setup.py:28-28]()
- Compiles Cython extensions for performance [flink-python/setup.py:106-136]()

```mermaid
graph TB
    maven_build["Maven Build<br/>flink-python/pom.xml"]
    python_build["Python Build<br/>setup.py"]
    
    subgraph "Maven Outputs"
        shaded_jar["flink-python-{version}.jar<br/>Shaded Dependencies"]
    end
    
    subgraph "Python Inputs from Maven"
        flink_dist["Flink Distribution<br/>from flink-dist/target/"]
    end
    
    subgraph "Python Package Contents"
        pyflink_code["pyflink/*.py<br/>Python API"]
        cython_ext["Cython Extensions<br/>*.pyx -> *.so"]
    end
    
    subgraph "Python Outputs"
        wheel["apache-flink-{version}-*.whl"]
    end
    
    maven_build --> shaded_jar
    maven_build --> flink_dist
    python_build --> pyflink_code
    python_build --> cython_ext
    flink_dist --> wheel
```

Sources: [flink-python/pom.xml:32-35](), [flink-python/setup.py:101-136]()

### Cython Extensions

PyFlink uses Cython to optimize performance-critical code paths. Compiling native code is disabled on Windows [flink-python/setup.py:102-103](). On other platforms, the following modules are compiled:

- `pyflink.fn_execution.coder_impl_fast` [flink-python/setup.py:109-111]()
- `pyflink.fn_execution.table.aggregate_fast` [flink-python/setup.py:113-115]()
- `pyflink.fn_execution.table.window_aggregate_fast` [flink-python/setup.py:117-119]()
- `pyflink.fn_execution.stream_fast` [flink-python/setup.py:121-123]()

Sources: [flink-python/setup.py:101-136]()

## CI/CD Pipeline

Flink uses GitHub Actions and Azure Pipelines for continuous integration.

### Pipeline Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        pr["Pull Request"]
        schedule["Nightly Schedule"]
    end
    
    subgraph "GitHub Actions"
        docs_build["Documentation Build<br/>.github/workflows/docs.yml"]
        test_template["Test Workflow Template<br/>.github/workflows/template.flink-ci.yml"]
    end
    
    subgraph "Azure Pipelines"
        ci_stage["CI Stage<br/>build-apache-repo.yml"]
        cron_build["Cron Build Stage"]
    end
    
    pr --> ci_stage
    schedule --> cron_build
    schedule --> docs_build
    ci_stage --> test_template
```

Sources: [tools/azure-pipelines/build-apache-repo.yml:24-35](), [.github/workflows/docs.yml:17-21](), [.github/workflows/template.flink-ci.yml:16-21]()

### Nightly Builds

Nightly builds (Cron) run multiple configurations:

- **Snapshot Deployment**: JDK 11 [tools/azure-pipelines/build-apache-repo.yml:103-110]()
- **Hadoop 3.2.3 Tests**: JDK 17 [tools/azure-pipelines/build-apache-repo.yml:122-132]()
- **JDK 21 Tests**: [tools/azure-pipelines/build-apache-repo.yml:144-154]()
- **Adaptive Scheduler**: [tools/azure-pipelines/build-apache-repo.yml:155-165]()

Sources: [tools/azure-pipelines/build-apache-repo.yml:98-179]()

## Documentation Build

Documentation is built using Hugo for user-facing docs and Javadoc for API documentation.

### Documentation Workflow

The build runs daily for active branches (master, release-2.3, etc.) [.github/workflows/docs.yml:18-35]().

| Branch | Alias |
|--------|-------|
| `master` | `release-2.3` |
| `release-2.2` | `stable` |
| `release-1.20` | `lts` |

Sources: [.github/workflows/docs.yml:47-53]()

For details on build configuration, see [Maven Build Configuration](#2.1).
For CI details, see [CI/CD Pipeline](#2.2).
For Python details, see [PyFlink Development](#2.3).
For documentation details, see [Documentation System](#2.4).

---

