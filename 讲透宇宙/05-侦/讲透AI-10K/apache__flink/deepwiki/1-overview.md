<!-- source: DeepWiki mcp.deepwiki.com · repo apache/flink · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NOTICE](NOTICE)
- [docs/content.zh/docs/concepts/flink-architecture.md](docs/content.zh/docs/concepts/flink-architecture.md)
- [docs/content.zh/docs/concepts/glossary.md](docs/content.zh/docs/concepts/glossary.md)
- [docs/content.zh/docs/concepts/overview.md](docs/content.zh/docs/concepts/overview.md)
- [docs/content.zh/docs/deployment/advanced/historyserver.md](docs/content.zh/docs/deployment/advanced/historyserver.md)
- [docs/content.zh/docs/deployment/config.md](docs/content.zh/docs/deployment/config.md)
- [docs/content.zh/docs/deployment/finegrained_resource.md](docs/content.zh/docs/deployment/finegrained_resource.md)
- [docs/content.zh/docs/deployment/ha/overview.md](docs/content.zh/docs/deployment/ha/overview.md)
- [docs/content.zh/docs/deployment/overview.md](docs/content.zh/docs/deployment/overview.md)
- [docs/content.zh/docs/deployment/speculative_execution.md](docs/content.zh/docs/deployment/speculative_execution.md)
- [docs/content.zh/docs/dev/configuration/advanced.md](docs/content.zh/docs/dev/configuration/advanced.md)
- [docs/content.zh/docs/dev/configuration/gradle.md](docs/content.zh/docs/dev/configuration/gradle.md)
- [docs/content.zh/docs/dev/configuration/maven.md](docs/content.zh/docs/dev/configuration/maven.md)
- [docs/content.zh/docs/dev/configuration/overview.md](docs/content.zh/docs/dev/configuration/overview.md)
- [docs/content.zh/docs/dev/datastream/overview.md](docs/content.zh/docs/dev/datastream/overview.md)
- [docs/content.zh/docs/dev/datastream/user_defined_functions.md](docs/content.zh/docs/dev/datastream/user_defined_functions.md)
- [docs/content.zh/docs/internals/application_lifecycle.md](docs/content.zh/docs/internals/application_lifecycle.md)
- [docs/content.zh/docs/learn-flink/datastream_api.md](docs/content.zh/docs/learn-flink/datastream_api.md)
- [docs/content.zh/docs/ops/metrics.md](docs/content.zh/docs/ops/metrics.md)
- [docs/content.zh/docs/ops/state/large_state_tuning.md](docs/content.zh/docs/ops/state/large_state_tuning.md)
- [docs/content.zh/docs/ops/state/state_backends.md](docs/content.zh/docs/ops/state/state_backends.md)
- [docs/content/docs/concepts/flink-architecture.md](docs/content/docs/concepts/flink-architecture.md)
- [docs/content/docs/concepts/glossary.md](docs/content/docs/concepts/glossary.md)
- [docs/content/docs/concepts/overview.md](docs/content/docs/concepts/overview.md)
- [docs/content/docs/deployment/advanced/historyserver.md](docs/content/docs/deployment/advanced/historyserver.md)
- [docs/content/docs/deployment/config.md](docs/content/docs/deployment/config.md)
- [docs/content/docs/deployment/finegrained_resource.md](docs/content/docs/deployment/finegrained_resource.md)
- [docs/content/docs/deployment/ha/overview.md](docs/content/docs/deployment/ha/overview.md)
- [docs/content/docs/deployment/overview.md](docs/content/docs/deployment/overview.md)
- [docs/content/docs/deployment/speculative_execution.md](docs/content/docs/deployment/speculative_execution.md)
- [docs/content/docs/dev/configuration/advanced.md](docs/content/docs/dev/configuration/advanced.md)
- [docs/content/docs/dev/configuration/connector.md](docs/content/docs/dev/configuration/connector.md)
- [docs/content/docs/dev/configuration/gradle.md](docs/content/docs/dev/configuration/gradle.md)
- [docs/content/docs/dev/configuration/maven.md](docs/content/docs/dev/configuration/maven.md)
- [docs/content/docs/dev/configuration/overview.md](docs/content/docs/dev/configuration/overview.md)
- [docs/content/docs/dev/configuration/testing.md](docs/content/docs/dev/configuration/testing.md)
- [docs/content/docs/dev/datastream/overview.md](docs/content/docs/dev/datastream/overview.md)
- [docs/content/docs/dev/datastream/user_defined_functions.md](docs/content/docs/dev/datastream/user_defined_functions.md)
- [docs/content/docs/learn-flink/datastream_api.md](docs/content/docs/learn-flink/datastream_api.md)
- [docs/content/docs/ops/metrics.md](docs/content/docs/ops/metrics.md)
- [docs/content/docs/ops/state/large_state_tuning.md](docs/content/docs/ops/state/large_state_tuning.md)
- [docs/content/docs/ops/state/state_backends.md](docs/content/docs/ops/state/state_backends.md)
- [docs/layouts/shortcodes/artifact_gradle.html](docs/layouts/shortcodes/artifact_gradle.html)
- [docs/layouts/shortcodes/artifact_tabs.html](docs/layouts/shortcodes/artifact_tabs.html)
- [docs/layouts/shortcodes/generated/forst_configurable_configuration.html](docs/layouts/shortcodes/generated/forst_configurable_configuration.html)
- [docs/layouts/shortcodes/generated/forst_native_metric_configuration.html](docs/layouts/shortcodes/generated/forst_native_metric_configuration.html)
- [docs/layouts/shortcodes/generated/fs_state_changelog_configuration.html](docs/layouts/shortcodes/generated/fs_state_changelog_configuration.html)
- [docs/layouts/shortcodes/generated/state_changelog_section.html](docs/layouts/shortcodes/generated/state_changelog_section.html)
- [docs/layouts/shortcodes/gh_link.html](docs/layouts/shortcodes/gh_link.html)
- [docs/static/fig/concepts/levels_of_abstraction.svg](docs/static/fig/concepts/levels_of_abstraction.svg)
- [docs/static/fig/dynamic_slot_alloc.png](docs/static/fig/dynamic_slot_alloc.png)
- [docs/static/fig/resource_alloc.png](docs/static/fig/resource_alloc.png)
- [flink-annotations/src/main/java/org/apache/flink/annotation/docs/Documentation.java](flink-annotations/src/main/java/org/apache/flink/annotation/docs/Documentation.java)
- [flink-connectors/flink-hadoop-compatibility/pom.xml](flink-connectors/flink-hadoop-compatibility/pom.xml)
- [flink-core-api/pom.xml](flink-core-api/pom.xml)
- [flink-core-api/src/main/java/org/apache/flink/api/common/functions/Function.java](flink-core-api/src/main/java/org/apache/flink/api/common/functions/Function.java)
- [flink-core/pom.xml](flink-core/pom.xml)
- [flink-docs/pom.xml](flink-docs/pom.xml)
- [flink-docs/src/main/java/org/apache/flink/docs/configuration/ConfigOptionsDocGenerator.java](flink-docs/src/main/java/org/apache/flink/docs/configuration/ConfigOptionsDocGenerator.java)
- [flink-docs/src/main/java/org/apache/flink/docs/util/ConfigurationOptionLocator.java](flink-docs/src/main/java/org/apache/flink/docs/util/ConfigurationOptionLocator.java)
- [flink-end-to-end-tests/flink-end-to-end-tests-scala/pom.xml](flink-end-to-end-tests/flink-end-to-end-tests-scala/pom.xml)
- [flink-end-to-end-tests/test-scripts/test_streaming_examples.sh](flink-end-to-end-tests/test-scripts/test_streaming_examples.sh)
- [flink-examples/flink-examples-streaming/pom.xml](flink-examples/flink-examples-streaming/pom.xml)
- [flink-examples/flink-examples-streaming/src/main/java/org/apache/flink/streaming/examples/async/AsyncIOExample.java](flink-examples/flink-examples-streaming/src/main/java/org/apache/flink/streaming/examples/async/AsyncIOExample.java)
- [flink-examples/flink-examples-streaming/src/main/java/org/apache/flink/streaming/examples/gpu/MatrixVectorMul.java](flink-examples/flink-examples-streaming/src/main/java/org/apache/flink/streaming/examples/gpu/MatrixVectorMul.java)
- [flink-examples/flink-examples-streaming/src/main/java/org/apache/flink/streaming/examples/join/WindowJoin.java](flink-examples/flink-examples-streaming/src/main/java/org/apache/flink/streaming/examples/join/WindowJoin.java)
- [flink-examples/flink-examples-streaming/src/main/java/org/apache/flink/streaming/examples/sideoutput/SideOutputExample.java](flink-examples/flink-examples-streaming/src/main/java/org/apache/flink/streaming/examples/sideoutput/SideOutputExample.java)
- [flink-examples/flink-examples-streaming/src/main/java/org/apache/flink/streaming/examples/socket/SocketWindowWordCount.java](flink-examples/flink-examples-streaming/src/main/java/org/apache/flink/streaming/examples/socket/SocketWindowWordCount.java)
- [flink-examples/flink-examples-streaming/src/main/java/org/apache/flink/streaming/examples/statemachine/StateMachineExample.java](flink-examples/flink-examples-streaming/src/main/java/org/apache/flink/streaming/examples/statemachine/StateMachineExample.java)
- [flink-examples/flink-examples-streaming/src/main/java/org/apache/flink/streaming/examples/statemachine/kafka/EventDeSerializationSchema.java](flink-examples/flink-examples-streaming/src/main/java/org/apache/flink/streaming/examples/statemachine/kafka/EventDeSerializationSchema.java)
- [flink-examples/flink-examples-streaming/src/main/java/org/apache/flink/streaming/examples/statemachine/kafka/KafkaStandaloneGenerator.java](flink-examples/flink-examples-streaming/src/main/java/org/apache/flink/streaming/examples/statemachine/kafka/KafkaStandaloneGenerator.java)
- [flink-examples/flink-examples-streaming/src/main/java/org/apache/flink/streaming/examples/windowing/GroupedProcessingTimeWindowExample.java](flink-examples/flink-examples-streaming/src/main/java/org/apache/flink/streaming/examples/windowing/GroupedProcessingTimeWindowExample.java)
- [flink-examples/flink-examples-streaming/src/main/java/org/apache/flink/streaming/examples/windowing/SessionWindowing.java](flink-examples/flink-examples-streaming/src/main/java/org/apache/flink/streaming/examples/windowing/SessionWindowing.java)
- [flink-examples/flink-examples-streaming/src/main/java/org/apache/flink/streaming/examples/windowing/TopSpeedWindowing.java](flink-examples/flink-examples-streaming/src/main/java/org/apache/flink/streaming/examples/windowing/TopSpeedWindowing.java)
- [flink-examples/flink-examples-streaming/src/main/java/org/apache/flink/streaming/examples/windowing/WindowWordCount.java](flink-examples/flink-examples-streaming/src/main/java/org/apache/flink/streaming/examples/windowing/WindowWordCount.java)
- [flink-examples/flink-examples-streaming/src/main/java/org/apache/flink/streaming/examples/wordcount/WordCount.java](flink-examples/flink-examples-streaming/src/main/java/org/apache/flink/streaming/examples/wordcount/WordCount.java)
- [flink-examples/flink-examples-streaming/src/main/java/org/apache/flink/streaming/examples/wordcount/util/CLI.java](flink-examples/flink-examples-streaming/src/main/java/org/apache/flink/streaming/examples/wordcount/util/CLI.java)
- [flink-examples/flink-examples-streaming/src/test/java/org/apache/flink/streaming/test/StreamingExamplesITCase.java](flink-examples/flink-examples-streaming/src/test/java/org/apache/flink/streaming/test/StreamingExamplesITCase.java)
- [flink-examples/flink-examples-streaming/src/test/java/org/apache/flink/streaming/test/socket/SocketWindowWordCountITCase.java](flink-examples/flink-examples-streaming/src/test/java/org/apache/flink/streaming/test/socket/SocketWindowWordCountITCase.java)
- [flink-examples/flink-examples-table/pom.xml](flink-examples/flink-examples-table/pom.xml)
- [flink-examples/flink-examples-table/src/main/java/org/apache/flink/table/examples/java/connectors/ChangelogSocketExample.java](flink-examples/flink-examples-table/src/main/java/org/apache/flink/table/examples/java/connectors/ChangelogSocketExample.java)
- [flink-runtime/pom.xml](flink-runtime/pom.xml)
- [flink-runtime/src/main/java/org/apache/flink/runtime/executiongraph/IOMetrics.java](flink-runtime/src/main/java/org/apache/flink/runtime/executiongraph/IOMetrics.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/metrics/MetricNames.java](flink-runtime/src/main/java/org/apache/flink/runtime/metrics/MetricNames.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/metrics/groups/TaskIOMetricGroup.java](flink-runtime/src/main/java/org/apache/flink/runtime/metrics/groups/TaskIOMetricGroup.java)
- [flink-runtime/src/main/java/org/apache/flink/streaming/api/operators/StreamGroupedReduceAsyncStateOperator.java](flink-runtime/src/main/java/org/apache/flink/streaming/api/operators/StreamGroupedReduceAsyncStateOperator.java)
- [flink-runtime/src/main/java/org/apache/flink/streaming/api/transformations/ReduceTransformation.java](flink-runtime/src/main/java/org/apache/flink/streaming/api/transformations/ReduceTransformation.java)
- [flink-runtime/src/main/java/org/apache/flink/streaming/runtime/translators/ReduceTransformationTranslator.java](flink-runtime/src/main/java/org/apache/flink/streaming/runtime/translators/ReduceTransformationTranslator.java)
- [flink-runtime/src/main/resources/META-INF/NOTICE](flink-runtime/src/main/resources/META-INF/NOTICE)
- [flink-runtime/src/test/java/org/apache/flink/runtime/metrics/groups/TaskIOMetricGroupTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/metrics/groups/TaskIOMetricGroupTest.java)
- [flink-runtime/src/test/java/org/apache/flink/streaming/api/AggregationFunctionTest.java](flink-runtime/src/test/java/org/apache/flink/streaming/api/AggregationFunctionTest.java)
- [flink-runtime/src/test/java/org/apache/flink/streaming/api/TypeFillTest.java](flink-runtime/src/test/java/org/apache/flink/streaming/api/TypeFillTest.java)
- [flink-runtime/src/test/java/org/apache/flink/streaming/api/operators/StreamGroupedReduceAsyncStateOperatorTest.java](flink-runtime/src/test/java/org/apache/flink/streaming/api/operators/StreamGroupedReduceAsyncStateOperatorTest.java)
- [flink-runtime/src/test/java/org/apache/flink/streaming/util/MockContext.java](flink-runtime/src/test/java/org/apache/flink/streaming/util/MockContext.java)
- [flink-runtime/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker](flink-runtime/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker)
- [flink-streaming-java/pom.xml](flink-streaming-java/pom.xml)
- [flink-tests/pom.xml](flink-tests/pom.xml)
- [tools/releasing/NOTICE-binary_PREAMBLE.txt](tools/releasing/NOTICE-binary_PREAMBLE.txt)

</details>



Apache Flink is a distributed stream processing framework designed for stateful computations over unbounded and bounded data streams. This wiki documents the internal architecture, systems, and development practices of the Flink codebase.

This overview introduces the key components and their relationships within the codebase. For detailed explanations of specific subsystems, refer to: [Architecture Overview](#1.1), [Key Components](#1.2), [Build System and Development](#2), [Job Execution System](#3), [Streaming Processing](#4), [Table API and SQL](#5), [State Management and Fault Tolerance](#6), [Python API (PyFlink)](#7), [REST API and Web Interface](#8), [Metrics and Monitoring](#9), and [Testing and Quality Assurance](#11).

## High-Level Architecture

Apache Flink is organized into modular subsystems, each responsible for a specific aspect of distributed stream processing. The architecture separates user-facing APIs, job representation, runtime execution, state management, resource management, and operational infrastructure.

**High-Level System Architecture and Code Entities**

```mermaid
graph TD
    subgraph "User_APIs"
        DataStreamAPI["DataStream API"]
        TableAPI["Table API & SQL"]
        PyFlinkAPI["PyFlink"]
    end

    subgraph "Job_Execution_Core"
        Task["Task"]
        StreamTask["StreamTask"]
        OneInputStreamTask["OneInputStreamTask"] 
        MultipleInputStreamTask["MultipleInputStreamTask"]
        SourceStreamTask["SourceStreamTask"]
    end

    subgraph "Runtime_Infrastructure"
        TaskManager["TaskManager"]
        TaskActions["TaskActions"]
        TaskInvokable["TaskInvokable"]
        Environment["Environment"]
    end

    subgraph "State_and_Checkpointing"
        TaskStateManager["TaskStateManager"]
        CheckpointResponder["CheckpointResponder"]
        StateBackend["StateBackend"]
    end

    subgraph "Build_and_Development"
        MavenBuild["Maven Build System"]
        PythonBuild["Python Build (setup.py)"]
        CIWorkflows["CI Pipelines"]
    end

    DataStreamAPI --> StreamTask
    TableAPI --> StreamTask
    PyFlinkAPI --> Task

    StreamTask --> OneInputStreamTask
    StreamTask --> MultipleInputStreamTask
    StreamTask --> SourceStreamTask

    Task --> TaskInvokable
    Task --> Environment
    Task --> TaskStateManager
    Task --> CheckpointResponder

    TaskManager --> Task
    TaskActions --> Task

    MavenBuild --> DataStreamAPI
    MavenBuild --> TableAPI
    PythonBuild --> PyFlinkAPI
    CIWorkflows --> MavenBuild
    CIWorkflows --> PythonBuild
```

Sources: [docs/content/docs/deployment/overview.md:35-46](), [flink-runtime/pom.xml:60-85](), [flink-core/pom.xml:31-32]()

## Repository Module Structure

The Flink repository is a Maven multi-module project. Each module implements a specific subsystem or API. The following diagram shows the main modules and their relationships, using their Maven artifact names.

**Maven Module Structure and Dependencies**

```mermaid
graph TD
    subgraph "Core_Foundation"
        flink-annotations["flink-annotations"]
        flink-core-api["flink-core-api"] 
        flink-core["flink-core"]
        flink-runtime["flink-runtime"]
    end

    subgraph "Streaming_APIs"
        flink-streaming-java["flink-streaming-java"]
        flink-datastream["flink-datastream"]
        flink-datastream-api["flink-datastream-api"]
    end

    subgraph "High_Level_APIs"
        flink-table["flink-table"]
        flink-python["flink-python"]
    end

    subgraph "Infrastructure"
        flink-filesystems["flink-filesystems"]
        flink-rpc["flink-rpc"]
        flink-runtime-web["flink-runtime-web"]
        flink-state-backends["flink-state-backends"]
        flink-metrics["flink-metrics"]
    end

    subgraph "Deployment"
        flink-clients["flink-clients"]
        flink-yarn["flink-yarn"]
        flink-kubernetes["flink-kubernetes"]
    end

    flink-core --> flink-core-api [flink-core/pom.xml:63-67]()
    flink-runtime --> flink-core [flink-runtime/pom.xml:68-72]()
    flink-runtime --> flink-rpc-core [flink-runtime/pom.xml:74-78]()
    flink-streaming-java --> flink-runtime [flink-streaming-java/pom.xml]()
    flink-examples-streaming --> flink-streaming-java [flink-examples/flink-examples-streaming/pom.xml:49-53]()
    flink-examples-streaming --> flink-statebackend-rocksdb [flink-examples/flink-examples-streaming/pom.xml:99-103]()
```

Sources: [flink-runtime/pom.xml:31-32](), [flink-core/pom.xml:31-32](), [flink-examples/flink-examples-streaming/pom.xml:31-32]()

## Job Execution and Deployment

Flink jobs are submitted by a **Flink Client** to a **JobManager**, which coordinates resource allocation and task distribution. The actual work is performed by **TaskManagers**. Flink supports multiple deployment modes, including **Application Mode** and **Session Mode**, across various resource providers like YARN, Kubernetes, and Standalone clusters.

For details on the execution flow from submission to TaskManager execution, see [Architecture Overview](#1.1) and [Job Execution System](#3).

Sources: [docs/content/docs/deployment/overview.md:56-96](), [docs/content.zh/docs/deployment/overview.md:56-96]()

## State Management and Fault Tolerance

Flink's state management is based on pluggable state backends that persist state during checkpoints to ensure fault tolerance. Key backends include:
*   **HashMapStateBackend**: Stores state as objects on the Java heap.
*   **EmbeddedRocksDBStateBackend**: Stores state in a local RocksDB database, supporting incremental checkpoints.
*   **ForStStateBackend**: An experimental backend designed for disaggregated state management using remote file systems.

For details, see [State Management and Fault Tolerance](#6).

Sources: [docs/content/docs/ops/state/state_backends.md:42-49](), [docs/content/docs/ops/state/state_backends.md:103-112]()

## Metrics and Monitoring

Flink provides a robust metrics system to gather and expose internal and user-defined metrics. Developers can access the `MetricGroup` through the `RuntimeContext` to register various metric types:
*   `Counter`: For counting events (e.g., `numRecordsIn`).
*   `Gauge`: For providing instantaneous values.
*   `Histogram`: For measuring value distributions.
*   `Meter`: For measuring average throughput.

For details, see [Metrics and Monitoring](#9).

Sources: [docs/content/docs/ops/metrics.md:33-42](), [flink-runtime/src/main/java/org/apache/flink/runtime/metrics/MetricNames.java:27-40]()

## Multi-Language API Support (PyFlink)

Flink provides a Python API (`PyFlink`) that allows users to write Flink applications in Python. This is achieved via a bridge to the JVM, supporting both the DataStream and Table APIs.

For details, see [Python API (PyFlink)](#7).

Sources: [docs/content/docs/ops/metrics.md:70-86](), [docs/content/docs/ops/state/state_backends.md:139-145]()

## Build, Testing, and Quality Assurance

The codebase is built using Maven. The build infrastructure includes a wide range of testing utilities and architectural tests (ArchUnit) to maintain code quality.

For details, see [Build System and Development](#2) and [Testing and Quality Assurance](#11).

Sources: [flink-core/pom.xml:75-81](), [flink-runtime/pom.xml:194-201]()

---

