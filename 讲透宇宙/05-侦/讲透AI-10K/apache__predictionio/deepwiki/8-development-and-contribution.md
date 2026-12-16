<!-- source: DeepWiki mcp.deepwiki.com · repo apache/predictionio · page 8 Development and Contribution · fetched 2026-11-19 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [LICENSE.txt](LICENSE.txt)
- [NOTICE.txt](NOTICE.txt)
- [bin/install.sh](bin/install.sh)
- [build.sbt](build.sbt)
- [conf/pio-env.sh.template](conf/pio-env.sh.template)
- [conf/pio-vendors.sh](conf/pio-vendors.sh)
- [core/build.sbt](core/build.sbt)
- [data/build.sbt](data/build.sbt)
- [docs/manual/data/versions.yml](docs/manual/data/versions.yml)
- [docs/manual/source/install/index.html.md.erb](docs/manual/source/install/index.html.md.erb)
- [docs/manual/source/install/install-sourcecode.html.md.erb](docs/manual/source/install/install-sourcecode.html.md.erb)
- [docs/manual/source/system/deploy-cloudformation.html.md.erb](docs/manual/source/system/deploy-cloudformation.html.md.erb)
- [make-distribution.sh](make-distribution.sh)
- [project/assembly.sbt](project/assembly.sbt)
- [project/build.properties](project/build.properties)
- [project/plugins.sbt](project/plugins.sbt)
- [storage/elasticsearch/build.sbt](storage/elasticsearch/build.sbt)
- [tests/Dockerfile](tests/Dockerfile)
- [tests/after_script.travis.sh](tests/after_script.travis.sh)
- [tests/before_script.travis.sh](tests/before_script.travis.sh)
- [tests/build_docker.sh](tests/build_docker.sh)
- [tests/check_libraries.sh](tests/check_libraries.sh)
- [tests/docker-compose.yml](tests/docker-compose.yml)
- [tests/docker-files/env-conf/hbase-site.xml](tests/docker-files/env-conf/hbase-site.xml)
- [tests/docker-files/env-conf/pio-env.sh](tests/docker-files/env-conf/pio-env.sh)
- [tests/docker-files/init.sh](tests/docker-files/init.sh)
- [tests/run_docker.sh](tests/run_docker.sh)
- [tests/script.travis.sh](tests/script.travis.sh)
- [tests/unit.sh](tests/unit.sh)
- [tools/build.sbt](tools/build.sbt)
- [tools/src/main/scala/org/apache/predictionio/tools/commands/AccessKey.scala](tools/src/main/scala/org/apache/predictionio/tools/commands/AccessKey.scala)
- [tools/src/main/scala/org/apache/predictionio/tools/commands/Management.scala](tools/src/main/scala/org/apache/predictionio/tools/commands/Management.scala)
- [tools/src/main/scala/org/apache/predictionio/tools/commands/Template.scala](tools/src/main/scala/org/apache/predictionio/tools/commands/Template.scala)

</details>



This page provides comprehensive information for developers who want to understand PredictionIO's architecture or contribute to the project. It covers the build system, project structure, development workflow, testing framework, and contribution guidelines for Apache PredictionIO.

For information on using PredictionIO in your applications, see [Getting Started](#3) and [Engine Templates](#4).

## Project Structure

Apache PredictionIO is organized into several modules, each responsible for specific functionality. Understanding this structure is essential for effective development and contribution.

```mermaid
flowchart TD
    subgraph "Core Components"
        common["common"] --> data["data"]
        data --> core["core"]
        core --> e2["e2"]
        e2 --> tools["tools"]
    end

    subgraph "Storage Implementations"
        storage["storage"]
        storage --> elastic["elasticsearch"]
        storage --> hbase["hbase"]
        storage --> hdfs["hdfs"]
        storage --> jdbc["jdbc"]
        storage --> localfs["localfs"]
        storage --> s3["s3"]
    end

    subgraph "Build & Distribution"
        sbt["SBT Build"] --> assembly["assembly"]
    end

    core --> storage
    tools --> assembly
```

Sources: [build.sbt:112-172]()

### Module Descriptions

| Module | Description | Key Files |
|--------|-------------|-----------|
| common | Base utilities and common code | common/build.sbt |
| data | Data storage abstractions and APIs | data/build.sbt |
| core | Core engine components and DASE architecture | core/build.sbt |
| e2 | Evaluation framework | e2/build.sbt |
| tools | Command-line tools and utilities | tools/build.sbt |
| storage | Storage layer abstraction and implementations | storage/* |
| assembly | Packaging for distribution | assembly/build.sbt |

The project follows a modular architecture where each module has well-defined responsibilities and dependencies. This separation of concerns facilitates easier maintenance and contribution.

Sources: [build.sbt:112-172](), [core/build.sbt](), [data/build.sbt]()

## Build System

PredictionIO uses SBT (Scala Build Tool) as its primary build system. This section details how to set up and use the build system.

### Requirements

To build PredictionIO from source, you need:

- JDK 8
- Scala 2.11+
- SBT 1.2.8+

PredictionIO has the following dependencies that must be compatible:

```mermaid
graph TD
    subgraph "PredictionIO Dependencies"
        PIO["Apache PredictionIO"]
        Scala["Scala 2.11.x"]
        Spark["Apache Spark 2.x"]
        Hadoop["Apache Hadoop 2.6/2.7"]
        ES["Elasticsearch 5.x/6.x"]
        HBase["Apache HBase 1.2.x"]
        SBT["SBT 1.2.8"]
    end
    
    PIO --> Scala
    PIO --> Spark
    PIO --> Hadoop
    PIO --> ES
    PIO --> HBase
    PIO --> SBT
```

Sources: [build.sbt:19-76](), [conf/pio-vendors.sh:19-42]()

### Building from Source

To build PredictionIO from source:

1. Clone the repository
2. Run `make-distribution.sh` with desired configuration

```bash
./make-distribution.sh -Dscala.version=2.11.12 -Dspark.version=2.4.0 -Delasticsearch.version=6.8.1
```

The build script performs the following steps:

```mermaid
flowchart TD
    clean["Clean Project"] --> compileLocal["Compile & Publish Locally"]
    compileLocal --> assembleJARs["Assemble JARs"]
    assembleJARs --> packageUniversal["Package Universal Distribution"]
    packageUniversal --> createTarball["Create Distribution Tarball"]
```

Sources: [make-distribution.sh:18-123]()

### Build Configurations

PredictionIO supports various configuration parameters to customize the build:

| Parameter | Description | Default |
|-----------|-------------|---------|
| scala.version | Scala version | 2.11.12 |
| spark.version | Apache Spark version | 2.1.3 |
| hadoop.version | Apache Hadoop version | 2.7.7 |
| elasticsearch.version | Elasticsearch version | 6.8.1 |
| hbase.version | Apache HBase version | 1.2.6 |

These parameters can be passed to the build script or set in the environment.

Sources: [build.sbt:38-69](), [make-distribution.sh:32-46]()

## Development Workflow

This section describes the recommended development workflow for contributing to PredictionIO.

### Setting Up Development Environment

1. Fork the GitHub repository at https://github.com/apache/predictionio
2. Clone your fork locally
3. Set up the required dependencies (Java, Scala, SBT)
4. Configure storage backends for testing

```mermaid
flowchart LR
    fork["Fork Repository"] --> clone["Clone Locally"]
    clone --> setupDeps["Setup Dependencies"]
    setupDeps --> configStorage["Configure Storage"]
    configStorage --> develop["Start Development"]
```

Sources: [.travis.yml:26-98]()

### Making Changes

The development cycle typically follows these steps:

1. Create a feature branch
2. Make code changes
3. Add/update tests
4. Run tests locally
5. Submit a pull request

### Running Local Tests

To run tests locally:

```bash
sbt/sbt test
```

For individual modules:

```bash
sbt/sbt "project core" test
```

To run with specific configurations:

```bash
sbt/sbt -Dspark.version=2.4.0 test
```

Sources: [.travis.yml:101-117](), [core/build.sbt:38](), [data/build.sbt:35]()

## Testing Framework

PredictionIO has a comprehensive testing framework that ensures code quality and prevents regressions.

### Unit Tests

Unit tests check individual components in isolation. They are implemented using:

- ScalaTest
- Specs2
- ScalaMock

Key test files are located in the `src/test` directory of each module.

Sources: [core/build.sbt:22-35](), [data/build.sbt:22-33]()

### Integration Tests

Integration tests verify that different components work together correctly. The testing infrastructure uses Docker to create reproducible test environments.

```mermaid
flowchart TD
    subgraph "Testing Infrastructure"
        docker["Docker"]
        compose["Docker Compose"]
        testRunner["Test Runner"]
    end
    
    subgraph "Test Services"
        elasticsearch["Elasticsearch"]
        hbase["HBase"]
        postgres["PostgreSQL"]
        localstack["LocalStack (S3)"]
    end
    
    docker --> compose
    compose --> elasticsearch
    compose --> hbase
    compose --> postgres
    compose --> localstack
    compose --> testRunner
    testRunner --> runTests["Run Tests"]
```

Sources: [tests/docker-compose.yml:16-46](), [tests/Dockerfile:18-70]()

### Docker-based Testing

The Docker testing environment supports various storage backend configurations:

1. Elasticsearch + PostgreSQL
2. Elasticsearch + HBase
3. PostgreSQL only
4. HBase only

To run tests using Docker:

```bash
./tests/run_docker.sh PGSQL PGSQL PGSQL "python3 /PredictionIO/tests/pio_tests/tests.py"
```

Where the arguments define the metadata, event data, and model data storage backends.

Sources: [tests/run_docker.sh:19-55](), [tests/script.travis.sh:19-27]()

## Contribution Guidelines

This section outlines the process for contributing to PredictionIO.

### Code Style

- Follow Scala style guidelines
- Use the provided scalastyle configuration
- Keep code clean and well-documented

The project uses SBT scalastyle plugin to check code style:

```bash
sbt/sbt scalastyle
```

Sources: [project/plugins.sbt:9](), [tests/unit.sh:31-36]()

### Pull Request Process

```mermaid
flowchart LR
    fork["Fork Repository"] --> branch["Create Branch"]
    branch --> change["Make Changes"]
    change --> test["Run Tests"]
    test --> pr["Create Pull Request"]
    pr --> review["Code Review"]
    review --> merge["Merge"]
```

1. Create a topic branch for your changes
2. Ensure all tests pass
3. Ensure code adheres to style guidelines
4. Submit a pull request to the main repository
5. Address reviewer feedback

### License Requirements

All contributions must adhere to the Apache License 2.0:

1. Include the Apache License header in all new files
2. Run license checks before submitting changes
3. Ensure third-party dependencies have compatible licenses

The project uses automated license checking:

```bash
./tests/check_libraries.sh
```

This tool verifies that all dependencies are properly documented in LICENSE.txt.

Sources: [LICENSE.txt:1-384](), [tests/check_libraries.sh:1-90]()

## Continuous Integration

PredictionIO uses Travis CI for continuous integration. The CI system runs tests on different configurations:

```mermaid
flowchart TD
    subgraph "CI Pipeline"
        pr["Pull Request"] --> travisCI["Travis CI"]
        travisCI --> unitTests["Unit Tests"]
        travisCI --> integrationTests["Integration Tests"]
        travisCI --> licenseChecks["License Checks"]
    end
    
    subgraph "Test Matrices"
        scalaVersions["Scala Versions"]
        sparkVersions["Spark Versions"]
        hadoopVersions["Hadoop Versions"]
        storageConfigs["Storage Configs"]
    end
    
    unitTests --> pass["Pass/Fail"]
    integrationTests --> pass
    licenseChecks --> pass
    
    scalaVersions --> integrationTests
    sparkVersions --> integrationTests
    hadoopVersions --> integrationTests
    storageConfigs --> integrationTests
```

Travis CI tests various combinations of:
- Scala versions
- Spark versions
- Hadoop versions
- Storage backend configurations

This ensures the project works across supported environments.

Sources: [.travis.yml:46-99](), [.travis.yml:101-117]()

## Build Distribution Packages

PredictionIO can be packaged in different formats for distribution:

```mermaid
flowchart TD
    build["./make-distribution.sh"] --> tar["Tarball (.tar.gz)"]
    build --> rpm["RPM Package"] 
    build --> deb["Debian Package"]
    
    tar --> release["Release Distribution"]
    rpm --> release
    deb --> release
```

To build specific package formats:

```bash
# Build tarball only (default)
./make-distribution.sh

# Build RPM package
./make-distribution.sh --with-rpm

# Build Debian package
./make-distribution.sh --with-deb
```

The distribution packages include all necessary components for running PredictionIO.

Sources: [make-distribution.sh:28-79](), [make-distribution.sh:80-123]()

## Documentation

Documentation is an important part of the contribution process. PredictionIO includes:

1. API documentation (ScalaDoc/JavaDoc)
2. User guides and tutorials
3. Wiki pages
4. README files

The project uses SBT to generate API documentation:

```bash
sbt/sbt pioUnidoc
```

This command generates unified documentation for all modules.

Sources: [build.sbt:241-253]()

---

