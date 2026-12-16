<!-- source: DeepWiki mcp.deepwiki.com · repo apache/flink · page 7 Python API (PyFlink) · fetched 2026-11-19 -->

# Python API (PyFlink)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content.zh/docs/dev/table/concepts/determinism.md](docs/content.zh/docs/dev/table/concepts/determinism.md)
- [docs/content.zh/docs/dev/table/concepts/overview.md](docs/content.zh/docs/dev/table/concepts/overview.md)
- [docs/content.zh/docs/dev/table/sql/queries/hints.md](docs/content.zh/docs/dev/table/sql/queries/hints.md)
- [docs/content/docs/dev/table/concepts/determinism.md](docs/content/docs/dev/table/concepts/determinism.md)
- [docs/content/docs/dev/table/concepts/overview.md](docs/content/docs/dev/table/concepts/overview.md)
- [docs/content/docs/dev/table/sql/queries/hints.md](docs/content/docs/dev/table/sql/queries/hints.md)
- [docs/static/fig/hint/hint_query_block_union.png](docs/static/fig/hint/hint_query_block_union.png)
- [docs/static/fig/hint/hint_query_block_view.png](docs/static/fig/hint/hint_query_block_view.png)
- [docs/static/fig/hint/hint_query_block_where.png](docs/static/fig/hint/hint_query_block_where.png)
- [docs/static/fig/table-streaming/explicit-derived-stateful-op.png](docs/static/fig/table-streaming/explicit-derived-stateful-op.png)
- [docs/static/fig/table-streaming/implicit-derived-stateful-op.png](docs/static/fig/table-streaming/implicit-derived-stateful-op.png)
- [flink-end-to-end-tests/test-scripts/kafka-common.sh](flink-end-to-end-tests/test-scripts/kafka-common.sh)
- [flink-end-to-end-tests/test-scripts/test_confluent_schema_registry.sh](flink-end-to-end-tests/test-scripts/test_confluent_schema_registry.sh)
- [flink-end-to-end-tests/test-scripts/test_kubernetes_pyflink_application.sh](flink-end-to-end-tests/test-scripts/test_kubernetes_pyflink_application.sh)
- [flink-end-to-end-tests/test-scripts/test_pyflink.sh](flink-end-to-end-tests/test-scripts/test_pyflink.sh)
- [flink-end-to-end-tests/test-scripts/test_pyflink_yarn.sh](flink-end-to-end-tests/test-scripts/test_pyflink_yarn.sh)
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
- [flink-python/docs/reference/pyflink.datastream/connectors.rst](flink-python/docs/reference/pyflink.datastream/connectors.rst)
- [flink-python/pom.xml](flink-python/pom.xml)
- [flink-python/pyflink/common/configuration.py](flink-python/pyflink/common/configuration.py)
- [flink-python/pyflink/common/tests/test_configuration.py](flink-python/pyflink/common/tests/test_configuration.py)
- [flink-python/pyflink/datastream/connectors/__init__.py](flink-python/pyflink/datastream/connectors/__init__.py)
- [flink-python/pyflink/datastream/connectors/base.py](flink-python/pyflink/datastream/connectors/base.py)
- [flink-python/pyflink/datastream/connectors/dynamic_kafka.py](flink-python/pyflink/datastream/connectors/dynamic_kafka.py)
- [flink-python/pyflink/datastream/connectors/jdbc.py](flink-python/pyflink/datastream/connectors/jdbc.py)
- [flink-python/pyflink/datastream/connectors/kafka.py](flink-python/pyflink/datastream/connectors/kafka.py)
- [flink-python/pyflink/datastream/connectors/number_seq.py](flink-python/pyflink/datastream/connectors/number_seq.py)
- [flink-python/pyflink/datastream/connectors/pulsar.py](flink-python/pyflink/datastream/connectors/pulsar.py)
- [flink-python/pyflink/datastream/connectors/rabbitmq.py](flink-python/pyflink/datastream/connectors/rabbitmq.py)
- [flink-python/pyflink/datastream/connectors/tests/test_cassandra.py](flink-python/pyflink/datastream/connectors/tests/test_cassandra.py)
- [flink-python/pyflink/datastream/connectors/tests/test_dynamic_kafka.py](flink-python/pyflink/datastream/connectors/tests/test_dynamic_kafka.py)
- [flink-python/pyflink/datastream/connectors/tests/test_elasticsearch.py](flink-python/pyflink/datastream/connectors/tests/test_elasticsearch.py)
- [flink-python/pyflink/datastream/connectors/tests/test_jdbc.py](flink-python/pyflink/datastream/connectors/tests/test_jdbc.py)
- [flink-python/pyflink/datastream/connectors/tests/test_kafka.py](flink-python/pyflink/datastream/connectors/tests/test_kafka.py)
- [flink-python/pyflink/datastream/connectors/tests/test_kinesis.py](flink-python/pyflink/datastream/connectors/tests/test_kinesis.py)
- [flink-python/pyflink/datastream/connectors/tests/test_pulsar.py](flink-python/pyflink/datastream/connectors/tests/test_pulsar.py)
- [flink-python/pyflink/datastream/connectors/tests/test_rabbitmq.py](flink-python/pyflink/datastream/connectors/tests/test_rabbitmq.py)
- [flink-python/pyflink/datastream/connectors/tests/test_seq_source.py](flink-python/pyflink/datastream/connectors/tests/test_seq_source.py)
- [flink-python/pyflink/datastream/formats/tests/__init__.py](flink-python/pyflink/datastream/formats/tests/__init__.py)
- [flink-python/pyflink/examples/datastream/connectors/kafka_avro_format.py](flink-python/pyflink/examples/datastream/connectors/kafka_avro_format.py)
- [flink-python/pyflink/examples/datastream/connectors/kafka_bytearray_format.py](flink-python/pyflink/examples/datastream/connectors/kafka_bytearray_format.py)
- [flink-python/pyflink/examples/datastream/connectors/kafka_csv_format.py](flink-python/pyflink/examples/datastream/connectors/kafka_csv_format.py)
- [flink-python/pyflink/examples/datastream/connectors/kafka_json_format.py](flink-python/pyflink/examples/datastream/connectors/kafka_json_format.py)
- [flink-python/pyflink/examples/datastream/connectors/pulsar.py](flink-python/pyflink/examples/datastream/connectors/pulsar.py)
- [flink-python/pyflink/fn_execution/datastream/embedded/runtime_context.py](flink-python/pyflink/fn_execution/datastream/embedded/runtime_context.py)
- [flink-python/pyflink/fn_execution/datastream/process/operations.py](flink-python/pyflink/fn_execution/datastream/process/operations.py)
- [flink-python/pyflink/fn_execution/datastream/process/runtime_context.py](flink-python/pyflink/fn_execution/datastream/process/runtime_context.py)
- [flink-python/pyflink/gen_protos.py](flink-python/pyflink/gen_protos.py)
- [flink-python/pyflink/java_gateway.py](flink-python/pyflink/java_gateway.py)
- [flink-python/pyflink/pyflink_gateway_server.py](flink-python/pyflink/pyflink_gateway_server.py)
- [flink-python/pyproject.toml](flink-python/pyproject.toml)
- [flink-python/setup.py](flink-python/setup.py)
- [flink-python/src/main/java/org/apache/flink/python/util/PythonConnectorUtils.java](flink-python/src/main/java/org/apache/flink/python/util/PythonConnectorUtils.java)
- [flink-python/src/main/resources/META-INF/NOTICE](flink-python/src/main/resources/META-INF/NOTICE)
- [flink-python/tox.ini](flink-python/tox.ini)
- [flink-test-utils-parent/flink-test-utils-junit/src/main/java/org/apache/flink/util/DockerImageVersions.java](flink-test-utils-parent/flink-test-utils-junit/src/main/java/org/apache/flink/util/DockerImageVersions.java)
- [pom.xml](pom.xml)
- [tools/azure-pipelines/cache_docker_images.sh](tools/azure-pipelines/cache_docker_images.sh)
- [tools/releasing/create_binary_release.sh](tools/releasing/create_binary_release.sh)

</details>



PyFlink is the Python API for Apache Flink, enabling Python developers to write streaming and batch processing applications using Flink's distributed processing capabilities. PyFlink provides Python bindings for both the DataStream API and Table API, allowing users to leverage Flink's powerful features while writing Python code.

This document provides an overview of PyFlink's architecture, core components, and integration points. For detailed information about the Py4J bridge and packaging, see [PyFlink Architecture and Bridge](#7.1). For specifics on using the DataStream and Table APIs in Python, see [DataStream and Table API in Python](#7.2).

## Overview

PyFlink is distributed as the `apache-flink` Python package and supports Python 3.9 and later. It enables Python users to:

- Write Flink jobs using familiar Python syntax
- Access Flink's DataStream API for low-level stream processing
- Use the Table API for SQL-like relational operations
- Define user-defined functions (UDFs) in Python
- Leverage Python's data science ecosystem (pandas, NumPy, PyArrow)

The implementation consists of three main layers:
1. **Python API Layer**: Python classes and functions that provide the public API.
2. **Bridge Layer**: Py4J gateway that enables communication between Python and the JVM.
3. **Execution Layer**: Runtime components for executing Python functions in Flink jobs.

Sources: [flink-python/setup.py:31-34](), [flink-python/README.md:1-50]()

## Architecture Overview

```mermaid
graph TB
    subgraph "Python Process"
        PythonAPI["Python API<br/>pyflink.table<br/>pyflink.datastream"]
        Expressions["Expression API<br/>pyflink.table.expression"]
        PyGateway["Py4J Gateway Client"]
        UDFExecution["UDF Execution<br/>pyflink.fn_execution"]
    end
    
    subgraph "JVM Process"
        GatewayServer["Py4J Gateway Server<br/>py4j.GatewayServer"]
        JavaAPI["Java Table/DataStream API"]
        BeamRunner["Beam Runner<br/>beam-runners-java-fn-execution"]
        TaskExecutor["Task Execution<br/>StreamTask"]
    end
    
    subgraph "Data Exchange"
        Arrow["Arrow Serialization<br/>arrow-vector:19.0.0"]
        Beam["Beam SDK<br/>beam-sdks-java-fn-execution"]
        Pickle["Pickle Serialization<br/>cloudpickle"]
    end
    
    PythonAPI --> Expressions
    PythonAPI --> PyGateway
    PyGateway --> |"RPC Calls"| GatewayServer
    GatewayServer --> JavaAPI
    
    JavaAPI --> BeamRunner
    BeamRunner --> TaskExecutor
    
    UDFExecution --> Arrow
    UDFExecution --> Pickle
    Arrow --> Beam
    Beam --> BeamRunner
    
    TaskExecutor --> |"Data Flow"| Beam
```

**PyFlink Execution Architecture**

The architecture separates API definition from execution:

- **Python API Layer**: Provides Pythonic interfaces that mirror Java/Scala APIs.
- **Py4J Bridge**: Facilitates method calls from Python to Java objects using `py4j` version `0.10.9.7`.
- **Apache Beam Integration**: Handles Python function execution in distributed environments via `beam-runners-java-fn-execution`.
- **Arrow Format**: Provides efficient columnar data exchange between Python and JVM using `arrow-vector` version `19.0.0`.
- **Serialization**: Uses `cloudpickle` for Python objects and Arrow for tabular data.

Sources: [flink-python/pom.xml:108-146](), [flink-python/setup.py:102-170](), [pom.xml:163](), [flink-python/src/main/resources/META-INF/NOTICE:15-32]()

## Package Structure

PyFlink is organized into several key modules:

| Module | Purpose |
|--------|---------|
| `pyflink.table` | Table API and SQL functionality |
| `pyflink.datastream` | DataStream API for stream processing |
| `pyflink.common` | Common types and configurations |
| `pyflink.fn_execution` | Runtime for executing Python UDFs |
| `pyflink.datastream.connectors` | Source and sink connectors (Kafka, Pulsar, etc.) |
| `pyflink.metrics` | Metrics collection and reporting |

Sources: [flink-python/setup.py:279-305](), [flink-python/pyflink/datastream/connectors/kafka.py:1-50](), [flink-python/pyflink/datastream/connectors/pulsar.py:1-50]()

## Core Dependencies

```mermaid
graph LR
    PyFlink["apache-flink<br/>Python Package"]
    
    subgraph "Java Integration"
        Py4J["py4j==0.10.9.7"]
        Beam["apache-beam<br/>>=2.54.0,<=2.61.0"]
    end
    
    subgraph "Data Processing"
        Pandas["pandas>=1.3.0,<2.3"]
        PyArrow["pyarrow>=5.0.0,<21.0.0"]
        NumPy["numpy>=1.22.4,<2.3.0"]
    end
    
    subgraph "Serialization"
        Avro["avro>=1.12.0"]
        FastAvro["fastavro>=1.1.0"]
        CloudPickle["cloudpickle~=2.2.0"]
        Protobuf["protobuf~=4.25"]
    end
    
    subgraph "Python Runtime"
        Pemja["pemja>=0.5.7,<0.5.8<br/>(non-Windows)"]
    end
    
    PyFlink --> Py4J
    PyFlink --> Beam
    PyFlink --> Pandas
    PyFlink --> PyArrow
    PyFlink --> NumPy
    PyFlink --> Avro
    PyFlink --> FastAvro
    PyFlink --> CloudPickle
    PyFlink --> Protobuf
    PyFlink --> Pemja
```

**PyFlink Dependency Graph**

Key dependencies serve specific purposes:

- **py4j (0.10.9.7)**: Enables Python-to-Java method invocations via RPC.
- **apache-beam (2.54.0 - 2.61.0)**: Provides portable execution framework for Python UDFs.
- **pandas/pyarrow/numpy**: Support for vectorized operations and data science workflows.
- **avro/fastavro**: Schema-based serialization for data exchange.
- **cloudpickle (2.2.0)**: Serializes Python functions and closures.
- **pemja (0.5.7)**: Embedded Python interpreter for improved performance (Linux/macOS only).

Sources: [pom.xml:163-164](), [flink-python/pyproject.toml:26](), [flink-python/pyproject.toml:35-50](), [flink-python/pom.xml:135-138]()

## Expression System

PyFlink provides a comprehensive expression API that mirrors Flink's SQL and Table API expressions. The `Expression` class serves as the foundation for building complex data transformations.

```mermaid
graph TB
    subgraph "Python Expression API"
        Expression["Expression<br/>pyflink.table.expression"]
        Operators["Arithmetic/Logical<br/>Operators"]
        StringOps["String Functions"]
        MathOps["Math Functions"]
        AggOps["Aggregate Functions"]
    end
    
    subgraph "Expression Builders"
        ExprModule["pyflink.table.expressions"]
        col["col(name)"]
        lit["lit(value)"]
        Functions["Built-in Functions"]
    end
    
    subgraph "Java Layer"
        JavaExpr["Java Expression<br/>org.apache.flink.table.expressions"]
        BuiltInFuncs["BuiltInFunctionDefinitions"]
    end
    
    Expression --> Operators
    Expression --> StringOps
    Expression --> MathOps
    Expression --> AggOps
    
    ExprModule --> col
    ExprModule --> lit
    ExprModule --> Functions
    
    col --> Expression
    lit --> Expression
    Functions --> Expression
    
    Expression --> |"Py4J Bridge"| JavaExpr
    JavaExpr --> BuiltInFuncs
```

**Expression API Architecture**

The expression system provides:

- **Fluent API**: Method chaining for building complex expressions.
- **Operator Overloading**: Python operators map to Flink operations.
- **SQL Equivalence**: Expressions can be used interchangeably with SQL strings.

Sources: [flink-python/pyflink/table/expression.py:1-100](), [flink-python/pyflink/table/expressions.py:1-100]()

## Build and Packaging

PyFlink uses a dual build system combining Maven (for Java components) and Python setuptools:

1. **Maven Phase**: Compiles Java components in the `flink-python` module and bundles dependencies like Beam and Arrow.
2. **Cython Compilation**: Optimizes performance-critical modules like `coder_impl_fast.pyx` and `aggregate_fast.pyx` during the wheel build process (Linux/macOS only).
3. **Python Packaging**: `setup.py` creates a wheel containing Python code, compiled extensions, and bundled JARs.

Sources: [flink-python/pom.xml:32-46](), [flink-python/setup.py:102-136](), [flink-python/pyproject.toml:81-89]()

## Testing Infrastructure

PyFlink includes comprehensive testing support managed via `tox` and `pytest`:

- **pytest**: Primary test framework for unit and integration tests.
- **tox**: Orchestrates testing across multiple Python versions (3.9, 3.10, 3.11, 3.12).
- **lint-python.sh**: Utility script that uses `uv` for package management and runs `flake8`, `mypy`, and `sphinx` checks.

Sources: [flink-python/pyproject.toml:51-82](), [flink-python/dev/lint-python.sh:176-208](), [flink-python/tox.ini:1-50]()

## Performance Optimizations

PyFlink employs several strategies to optimize performance:

| Optimization | Technology | Purpose |
|--------------|------------|---------|
| **Cython Extensions** | `.pyx` files | Fast coders and aggregation operations (e.g., `coder_impl_fast.pyx`) |
| **Arrow Serialization** | Apache Arrow | Efficient data exchange with zero-copy reads |
| **Embedded Python** | PemJa (0.5.7) | In-process Python execution to reduce IPC overhead |
| **Vectorized UDFs** | Pandas/PyArrow | Batch processing of records instead of row-by-row |

Sources: [flink-python/setup.py:102-136](), [flink-python/pyproject.toml:41-48](), [flink-python/pom.xml:135-138]()

## Integration with Flink Ecosystem

PyFlink integrates with the broader Flink ecosystem, including:
- **Connectors**: Support for Kafka, Pulsar, and FileSystem.
- **Formats**: Support for Avro (Confluent Registry), JSON, and CSV.
- **Deployment**: Integration with Kubernetes and YARN for distributed execution.

Sources: [flink-python/pyflink/datastream/connectors/kafka.py:1-50](), [flink-python/pyflink/datastream/connectors/pulsar.py:1-50](), [flink-python/pom.xml:91-106](), [flink-end-to-end-tests/test-scripts/test_kubernetes_pyflink_application.sh:1-50]()

---

