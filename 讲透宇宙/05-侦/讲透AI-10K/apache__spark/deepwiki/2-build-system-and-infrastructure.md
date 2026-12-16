<!-- source: DeepWiki mcp.deepwiki.com · repo apache/spark · page 2 Build System and Infrastructure · fetched 2026-11-19 -->

# Build System and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/benchmark.yml](.github/workflows/benchmark.yml)
- [.github/workflows/branch35_scheduler.yml](.github/workflows/branch35_scheduler.yml)
- [.github/workflows/build_and_test.yml](.github/workflows/build_and_test.yml)
- [.github/workflows/build_infra_images_cache.yml](.github/workflows/build_infra_images_cache.yml)
- [.github/workflows/build_python_3.9.yml](.github/workflows/build_python_3.9.yml)
- [.github/workflows/build_python_connect.yml](.github/workflows/build_python_connect.yml)
- [.github/workflows/build_python_connect40.yml](.github/workflows/build_python_connect40.yml)
- [.github/workflows/build_scala213.yml](.github/workflows/build_scala213.yml)
- [.github/workflows/build_sparkr_window.yml](.github/workflows/build_sparkr_window.yml)
- [.github/workflows/maven_test.yml](.github/workflows/maven_test.yml)
- [.github/workflows/notify_test_workflow.yml](.github/workflows/notify_test_workflow.yml)
- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [.github/workflows/publish_snapshot.yml](.github/workflows/publish_snapshot.yml)
- [.github/workflows/python_hosted_runner_test.yml](.github/workflows/python_hosted_runner_test.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/test_report.yml](.github/workflows/test_report.yml)
- [.github/workflows/update_build_status.yml](.github/workflows/update_build_status.yml)
- [LICENSE-binary](LICENSE-binary)
- [NOTICE-binary](NOTICE-binary)
- [R/DOCUMENTATION.md](R/DOCUMENTATION.md)
- [R/create-docs.sh](R/create-docs.sh)
- [R/create-rd.sh](R/create-rd.sh)
- [R/pkg/README.md](R/pkg/README.md)
- [README.md](README.md)
- [assembly/pom.xml](assembly/pom.xml)
- [connector/kafka-0-10-assembly/pom.xml](connector/kafka-0-10-assembly/pom.xml)
- [connector/kafka-0-10-sql/pom.xml](connector/kafka-0-10-sql/pom.xml)
- [connector/kafka-0-10-token-provider/pom.xml](connector/kafka-0-10-token-provider/pom.xml)
- [connector/kafka-0-10/pom.xml](connector/kafka-0-10/pom.xml)
- [connector/kinesis-asl-assembly/pom.xml](connector/kinesis-asl-assembly/pom.xml)
- [connector/kinesis-asl/pom.xml](connector/kinesis-asl/pom.xml)
- [connector/kinesis-asl/src/test/scala/org/apache/spark/streaming/kinesis/KPLBasedKinesisTestUtils.scala](connector/kinesis-asl/src/test/scala/org/apache/spark/streaming/kinesis/KPLBasedKinesisTestUtils.scala)
- [connector/kinesis-asl/src/test/scala/org/apache/spark/streaming/kinesis/KinesisTestUtils.scala](connector/kinesis-asl/src/test/scala/org/apache/spark/streaming/kinesis/KinesisTestUtils.scala)
- [core/pom.xml](core/pom.xml)
- [core/src/test/scala/org/apache/spark/api/python/WriteInputFormatTestDataGenerator.scala](core/src/test/scala/org/apache/spark/api/python/WriteInputFormatTestDataGenerator.scala)
- [dev/.scalafmt.conf](dev/.scalafmt.conf)
- [dev/create-release/do-release-docker.sh](dev/create-release/do-release-docker.sh)
- [dev/create-release/release-util.sh](dev/create-release/release-util.sh)
- [dev/create-release/spark-rm/Dockerfile](dev/create-release/spark-rm/Dockerfile)
- [dev/create-release/spark-rm/Dockerfile.base](dev/create-release/spark-rm/Dockerfile.base)
- [dev/deps/spark-deps-hadoop-3-hive-2.3](dev/deps/spark-deps-hadoop-3-hive-2.3)
- [dev/requirements.txt](dev/requirements.txt)
- [dev/scalastyle](dev/scalastyle)
- [dev/spark-test-image-util/docs/build-docs](dev/spark-test-image-util/docs/build-docs)
- [dev/spark-test-image-util/docs/run-in-container](dev/spark-test-image-util/docs/run-in-container)
- [dev/spark-test-image/connect-gen-protos/Dockerfile](dev/spark-test-image/connect-gen-protos/Dockerfile)
- [dev/spark-test-image/docs/Dockerfile](dev/spark-test-image/docs/Dockerfile)
- [dev/spark-test-image/lint/Dockerfile](dev/spark-test-image/lint/Dockerfile)
- [dev/spark-test-image/python-311/Dockerfile](dev/spark-test-image/python-311/Dockerfile)
- [dev/spark-test-image/python-312-classic-only/Dockerfile](dev/spark-test-image/python-312-classic-only/Dockerfile)
- [dev/spark-test-image/python-312-pandas-3/Dockerfile](dev/spark-test-image/python-312-pandas-3/Dockerfile)
- [dev/spark-test-image/python-312/Dockerfile](dev/spark-test-image/python-312/Dockerfile)
- [dev/spark-test-image/python-313/Dockerfile](dev/spark-test-image/python-313/Dockerfile)
- [dev/spark-test-image/python-314-nogil/Dockerfile](dev/spark-test-image/python-314-nogil/Dockerfile)
- [dev/spark-test-image/python-314/Dockerfile](dev/spark-test-image/python-314/Dockerfile)
- [dev/spark-test-image/python-minimum/Dockerfile](dev/spark-test-image/python-minimum/Dockerfile)
- [dev/spark-test-image/sparkr/Dockerfile](dev/spark-test-image/sparkr/Dockerfile)
- [docs/.bundle/config](docs/.bundle/config)
- [docs/Gemfile](docs/Gemfile)
- [docs/Gemfile.lock](docs/Gemfile.lock)
- [docs/README.md](docs/README.md)
- [docs/_plugins/build-error-docs.py](docs/_plugins/build-error-docs.py)
- [docs/_plugins/build_api_docs.rb](docs/_plugins/build_api_docs.rb)
- [hadoop-cloud/pom.xml](hadoop-cloud/pom.xml)
- [launcher/pom.xml](launcher/pom.xml)
- [launcher/src/main/java/org/apache/spark/launcher/SparkAppHandle.java](launcher/src/main/java/org/apache/spark/launcher/SparkAppHandle.java)
- [pom.xml](pom.xml)
- [project/SparkBuild.scala](project/SparkBuild.scala)
- [project/plugins.sbt](project/plugins.sbt)
- [pyproject.toml](pyproject.toml)
- [python/README.md](python/README.md)
- [python/docs/source/development/contributing.rst](python/docs/source/development/contributing.rst)
- [python/docs/source/getting_started/install.rst](python/docs/source/getting_started/install.rst)
- [python/docs/source/migration_guide/pyspark_upgrade.rst](python/docs/source/migration_guide/pyspark_upgrade.rst)
- [python/docs/source/tutorial/pandas_on_spark/typehints.rst](python/docs/source/tutorial/pandas_on_spark/typehints.rst)
- [python/packaging/classic/setup.py](python/packaging/classic/setup.py)
- [python/packaging/client/setup.py](python/packaging/client/setup.py)
- [python/packaging/connect/setup.py](python/packaging/connect/setup.py)
- [python/pyspark/errors/error_classes.py](python/pyspark/errors/error_classes.py)
- [python/pyspark/errors/exceptions/__init__.py](python/pyspark/errors/exceptions/__init__.py)
- [python/pyspark/errors_doc_gen.py](python/pyspark/errors_doc_gen.py)
- [python/pyspark/sql/pandas/utils.py](python/pyspark/sql/pandas/utils.py)
- [python/pyspark/sql/tests/streaming/KAFKA_TESTING.md](python/pyspark/sql/tests/streaming/KAFKA_TESTING.md)
- [python/run-tests](python/run-tests)
- [repl/pom.xml](repl/pom.xml)
- [resource-managers/kubernetes/core/pom.xml](resource-managers/kubernetes/core/pom.xml)
- [resource-managers/kubernetes/core/volcano/src/main/scala/org/apache/spark/deploy/k8s/features/VolcanoFeatureStep.scala](resource-managers/kubernetes/core/volcano/src/main/scala/org/apache/spark/deploy/k8s/features/VolcanoFeatureStep.scala)
- [resource-managers/kubernetes/core/volcano/src/test/scala/org/apache/spark/deploy/k8s/features/VolcanoFeatureStepSuite.scala](resource-managers/kubernetes/core/volcano/src/test/scala/org/apache/spark/deploy/k8s/features/VolcanoFeatureStepSuite.scala)
- [resource-managers/kubernetes/integration-tests/pom.xml](resource-managers/kubernetes/integration-tests/pom.xml)
- [resource-managers/kubernetes/integration-tests/volcano/src/test/scala/org/apache/spark/deploy/k8s/integrationtest/VolcanoSuite.scala](resource-managers/kubernetes/integration-tests/volcano/src/test/scala/org/apache/spark/deploy/k8s/integrationtest/VolcanoSuite.scala)
- [resource-managers/kubernetes/integration-tests/volcano/src/test/scala/org/apache/spark/deploy/k8s/integrationtest/VolcanoTestsSuite.scala](resource-managers/kubernetes/integration-tests/volcano/src/test/scala/org/apache/spark/deploy/k8s/integrationtest/VolcanoTestsSuite.scala)
- [resource-managers/yarn/pom.xml](resource-managers/yarn/pom.xml)
- [sql/connect/README.md](sql/connect/README.md)
- [sql/connect/common/src/main/protobuf/README.md](sql/connect/common/src/main/protobuf/README.md)
- [sql/connect/common/src/main/scala/org/apache/spark/sql/connect/common/Abbreviator.scala](sql/connect/common/src/main/scala/org/apache/spark/sql/connect/common/Abbreviator.scala)
- [sql/connect/common/src/main/scala/org/apache/spark/sql/connect/common/ProtoUtils.scala](sql/connect/common/src/main/scala/org/apache/spark/sql/connect/common/ProtoUtils.scala)
- [sql/connect/server/src/test/scala/org/apache/spark/sql/connect/messages/AbbreviateSuite.scala](sql/connect/server/src/test/scala/org/apache/spark/sql/connect/messages/AbbreviateSuite.scala)
- [sql/core/benchmarks/StateStoreBasicOperationsBenchmark-jdk21-results.txt](sql/core/benchmarks/StateStoreBasicOperationsBenchmark-jdk21-results.txt)
- [sql/core/benchmarks/StateStoreBasicOperationsBenchmark-jdk25-results.txt](sql/core/benchmarks/StateStoreBasicOperationsBenchmark-jdk25-results.txt)
- [sql/core/benchmarks/StateStoreBasicOperationsBenchmark-results.txt](sql/core/benchmarks/StateStoreBasicOperationsBenchmark-results.txt)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/benchmark/StateStoreBasicOperationsBenchmark.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/benchmark/StateStoreBasicOperationsBenchmark.scala)
- [sql/hive-thriftserver/pom.xml](sql/hive-thriftserver/pom.xml)
- [sql/hive-thriftserver/src/main/java/org/apache/hive/service/auth/KerberosSaslHelper.java](sql/hive-thriftserver/src/main/java/org/apache/hive/service/auth/KerberosSaslHelper.java)
- [sql/hive-thriftserver/src/main/java/org/apache/hive/service/auth/PlainSaslHelper.java](sql/hive-thriftserver/src/main/java/org/apache/hive/service/auth/PlainSaslHelper.java)
- [sql/hive-thriftserver/src/main/java/org/apache/hive/service/auth/TSetIpAddressProcessor.java](sql/hive-thriftserver/src/main/java/org/apache/hive/service/auth/TSetIpAddressProcessor.java)
- [sql/hive-thriftserver/src/main/java/org/apache/hive/service/cli/OperationType.java](sql/hive-thriftserver/src/main/java/org/apache/hive/service/cli/OperationType.java)
- [sql/hive-thriftserver/src/main/java/org/apache/hive/service/cli/thrift/ThriftCLIService.java](sql/hive-thriftserver/src/main/java/org/apache/hive/service/cli/thrift/ThriftCLIService.java)
- [sql/hive/pom.xml](sql/hive/pom.xml)
- [streaming/pom.xml](streaming/pom.xml)

</details>



## Purpose and Scope

This document describes the build system, continuous integration infrastructure, and distribution mechanisms for Apache Spark. It covers the Maven/SBT hybrid build system, GitHub Actions CI/CD pipelines, Docker-based test infrastructure, and Python package distribution via PyPI.

For information about specific module structures and dependencies, see [Module Structure and Maven/SBT Build](#2.1). For CI/CD pipeline details, see [CI/CD Pipeline and Docker Infrastructure](#2.2). For Python package distribution, see [Python Package Distribution](#2.3). For code quality tools, see [Code Quality and Development Tools](#2.4). For test execution orchestration, see [Testing Framework and Module System](#2.5).

---

## Build System Architecture

Apache Spark uses a dual build system supporting both Maven and SBT. Maven serves as the canonical build definition via `pom.xml` files, while SBT provides faster incremental compilation through `project/SparkBuild.scala`. The `sbt-pom-reader` plugin bridges the two systems by reading Maven POMs into SBT.

### Build System Components

```mermaid
graph TB
    subgraph "Maven Build System"
        RootPOM["pom.xml<br/>spark-parent_2.13"]
        MavenProfiles["Maven Profiles<br/>hadoop3, hive2.3, kubernetes, yarn"]
        MavenPlugins["Maven Plugins<br/>scala-maven-plugin, maven-compiler-plugin"]
        DependencyMgmt["dependencyManagement<br/>Version centralization"]
    end
    
    subgraph "SBT Build System"
        SparkBuild["project/SparkBuild.scala<br/>Main build definition"]
        PluginsSbt["project/plugins.sbt<br/>SBT plugins"]
        PomReader["sbt-pom-reader<br/>Maven POM parser"]
        BuildProperties["project/build.properties<br/>SBT version"]
    end
    
    subgraph "Build Configuration"
        JavaVersion["java.version=17<br/>java.minimum.version=17.0.11"]
        HadoopVersion["hadoop.version=3.5.0"]
        ProtobufVersion["protobuf.version=4.33.5"]
    end
    
    subgraph "Module Structure"
        CoreModules["Core Modules<br/>core, catalyst, sql, streaming"]
        CommonModules["Common Modules<br/>common/utils, common/network-common"]
        ConnectorModules["Connector Modules<br/>kafka-0-10, avro, protobuf"]
        ResourceModules["Resource Managers<br/>yarn, kubernetes"]
    end
    
    RootPOM --> MavenProfiles
    RootPOM --> DependencyMgmt
    MavenProfiles --> MavenPlugins
    
    SparkBuild --> PomReader
    PomReader --> RootPOM
    PluginsSbt --> PomReader
    BuildProperties --> SparkBuild
    
    JavaVersion --> RootPOM
    HadoopVersion --> RootPOM
    ProtobufVersion --> RootPOM
    
    MavenPlugins --> CoreModules
    MavenPlugins --> CommonModules
    MavenPlugins --> ConnectorModules
    MavenPlugins --> ResourceModules
    
    SparkBuild --> CoreModules
```

**Sources:** [pom.xml:1-119](), [project/SparkBuild.scala:1-100](), [project/plugins.sbt:1-51]()

### Version Management and Properties

The root `pom.xml` defines all dependency versions and build configuration through Maven properties. Critical version constraints include:

| Property | Version | Purpose |
|----------|---------|---------|
| `java.version` | 17 | Java source/target version [pom.xml:124]() |
| `java.minimum.version` | 17.0.11 | Minimum Java runtime [pom.xml:125]() |
| `hadoop.version` | 3.5.0 | Hadoop client version [pom.xml:134]() |
| `protobuf.version` | 4.33.5 | Protocol Buffers version [pom.xml:136]() |
| `hive.version` | 2.3.10 | Hive dependency version [pom.xml:143]() |
| `parquet.version` | 1.17.1 | Parquet file format [pom.xml:148]() |
| `jetty.version` | 12.1.11 | Jetty web server [pom.xml:151]() |

**Sources:** [pom.xml:121-171]()

### Maven Profile System

Maven profiles enable conditional compilation of optional components. Profiles like `hadoop3` and `hive2.3` are standard for modern deployments.

```mermaid
graph LR
    subgraph "Core Profiles"
        SBT["sbt<br/>Default profile"]
        Hadoop3["hadoop3<br/>Hadoop 3.x support"]
        Hive23["hive2.3<br/>Hive metastore"]
    end
    
    subgraph "Resource Manager Profiles"
        Kubernetes["kubernetes<br/>K8s resource manager"]
        YARN["yarn<br/>YARN resource manager"]
    end
    
    subgraph "Optional Components"
        HadoopCloud["hadoop-cloud<br/>Cloud storage connectors"]
        Ganglia["spark-ganglia-lgpl<br/>Monitoring"]
        Kinesis["kinesis-asl<br/>AWS Kinesis"]
    end
    
    SBT --> Hadoop3
    Hadoop3 --> Hive23
    
    Hive23 --> Kubernetes
    Hive23 --> YARN
    
    Hadoop3 --> HadoopCloud
    SBT --> Ganglia
    SBT --> Kinesis
```

**Sources:** [project/SparkBuild.scala:140-161](), [.github/workflows/maven_test.yml:123-123]()

### SBT Build Integration

The `SparkBuild.scala` file orchestrates SBT compilation and integrates with Maven through `sbt-pom-reader`. It defines project references using `ProjectRef` for modules like `core`, `sql`, and `streaming`.

- **Java version enforcement**: The `checkJavaVersion` task validates that the current JVM feature and update version meet the `java.minimum.version` defined in the effective POM [project/SparkBuild.scala:109-136]().
- **Protobuf version alignment**: The `protoVersion` in SBT is manually kept in sync with the Maven property [project/SparkBuild.scala:99-100]().

**Sources:** [project/SparkBuild.scala:47-100](), [project/SparkBuild.scala:109-136]()

---

## CI/CD Pipeline Architecture

The GitHub Actions-based CI/CD system orchestrates build, test, and deployment workflows. The primary workflow `build_and_test.yml` executes on pull requests and scheduled runs.

### Workflow Structure

The CI pipeline starts with a `precondition` job that checks for changes and generates the test matrix.

```mermaid
graph TB
    subgraph "Precondition Job"
        CheckChanges["Check changes<br/>is-changed.py"]
        GenerateMatrix["Generate test matrix<br/>sparktestsupport.modules"]
        RequiredJobs["required output<br/>JSON build matrix"]
    end
    
    subgraph "Infra Image Job"
        BuildPush["Build and push image<br/>build_infra_images_cache.yml"]
        ImageCache["Image cache<br/>ghcr.io/apache/spark/*-cache"]
    end
    
    subgraph "Build Job"
        JavaSetup["Install Java<br/>actions/setup-java@v5"]
        MavenBuild["Build Spark with Maven<br/>./build/mvn install"]
        RunTests["./dev/run-tests<br/>Module execution"]
    end
    
    CheckChanges --> GenerateMatrix
    GenerateMatrix --> RequiredJobs
    
    RequiredJobs --> BuildPush
    BuildPush --> ImageCache
    
    RequiredJobs --> JavaSetup
    JavaSetup --> MavenBuild
    MavenBuild --> RunTests
```

**Sources:** [.github/workflows/build_and_test.yml:61-160](), [.github/workflows/maven_test.yml:115-123]()

### Change Detection and Test Matrix

The `precondition` job uses `dev/is-changed.py` to detect modified modules. It leverages `sparktestsupport.modules.py` to resolve dependencies between components.

- **Module Detection**: The script identifies changes in `pyspark`, `sql`, `core`, and other modules to determine which tests are required [.github/workflows/build_and_test.yml:101-147]().
- **Static UI Optimization**: If only static resources (JS/CSS/HTML) are changed, certain heavy tests like PySpark and SparkR are skipped [.github/workflows/build_and_test.yml:118-140]().

**Sources:** [.github/workflows/build_and_test.yml:98-158]()

---

## Docker Infrastructure

Docker images provide reproducible test environments. The `dev/spark-test-image/` directory contains Dockerfiles for various environments including docs, linting, and multiple Python versions.

### Base Infra Image Contents

The infrastructure maintains several specialized images:

| Image Type | Context Path | Purpose |
|----------|------------|---------|
| **Documentation** | `dev/spark-test-image/docs/` | Building Spark documentation [build_infra_images_cache.yml:77]() |
| **Linter** | `dev/spark-test-image/lint/` | Code quality and linting checks [build_infra_images_cache.yml:93]() |
| **PySpark (3.12)** | `dev/spark-test-image/python-312/` | Standard PySpark testing environment [build_infra_images_cache.yml:41]() |
| **SparkR** | `dev/spark-test-image/sparkr/` | SparkR testing environment [build_infra_images_cache.yml:109]() |

**Sources:** [.github/workflows/build_infra_images_cache.yml:35-48]()

### Python Dependency Sets

Specific Python packages are required for core functionality and Spark Connect as defined in `dev/requirements.txt`:

- **PySpark Dependencies**: `pyarrow>=18.0.0`, `pandas>=2.2.0`, `numpy>=1.23.2` [dev/requirements.txt:5-7]().
- **Spark Connect Dependencies**: `grpcio>=1.76.0`, `grpcio-status>=1.76.0`, `protobuf==6.33.5` [dev/requirements.txt:62-65]().

**Sources:** [dev/requirements.txt:1-80]()

---

## Python Package Distribution

Spark distributes Python packages through PyPI, with specific logic in `setup.py` files to handle the assembly jars and dependency mapping.

### PySpark Packaging

The `python/packaging/classic/setup.py` script creates the standard `pyspark` package. It includes logic to bundle Spark assembly jars from `assembly/target/scala-*/jars/` or the `jars/` directory in a release distribution [python/packaging/classic/setup.py:84-90]().

**Version Constraints**:
- `pandas >= 2.2.0` [python/packaging/classic/setup.py:161]()
- `pyarrow >= 18.0.0` [python/packaging/classic/setup.py:163]()
- `grpcio >= 1.76.0` [python/packaging/classic/setup.py:164]()

**Sources:** [python/packaging/classic/setup.py:83-168]()

---

## Code Quality and Testing

Spark maintains high code quality through linting and a modular testing framework.

### Quality Tools

- **Scalastyle/Checkstyle**: Integrated via SBT plugins [project/plugins.sbt:18,28]().
- **Mima**: Checks binary compatibility with previous releases [project/plugins.sbt:30]().
- **Linters**: Uses `ruff==0.14.8` and `mypy==1.19.1` for Python code [dev/requirements.txt:34-35]().

**Sources:** [project/plugins.sbt:18-30](), [dev/requirements.txt:33-41]()

### Testing Orchestration

The `run-tests.py` script is the entry point for executing tests across different modules. It uses the module organization defined in `sparktestsupport/modules.py` to identify dependencies and execution targets.

```mermaid
graph LR
    subgraph "Module Definition (modules.py)"
        Core["core<br/>sbt: core/test"]
        Sql["sql<br/>sbt: sql/test"]
        PySpark["pyspark-core<br/>python: pyspark.tests"]
    end
    
    subgraph "Execution"
        RunTests["run-tests.py"]
        SBT["sbt test"]
        PyTest["python -m unittest"]
    end
    
    RunTests --> Core
    Core --> SBT
    PySpark --> PyTest
```

**Sources:** [.github/workflows/build_and_test.yml:102-106](), [dev/requirements.txt:16-26]()

---

## Release Management

The release process is automated via Docker-based release managers to ensure consistency across environments.

### Release Manager Environment

The `dev/create-release/spark-rm/Dockerfile` defines the environment for the Apache release process. It utilizes Java 17 and Python 3.11 [dev/create-release/spark-rm/Dockerfile:26-36]().

**Release Components**:
- **Python Packages**: Installs `twine==3.4.1` for PyPI distribution [dev/create-release/spark-rm/Dockerfile:43]().
- **Documentation**: Installs `sphinx==8.2.3` and `mkdocs` for building the official site [dev/create-release/spark-rm/Dockerfile:59]().
- **Connect Support**: Bundles `grpcio==1.76.0` and `protobuf==6.33.5` [dev/create-release/spark-rm/Dockerfile:46-47]().

**Sources:** [dev/create-release/spark-rm/Dockerfile:25-64]()

---

