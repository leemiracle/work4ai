<!-- source: DeepWiki mcp.deepwiki.com · repo milvus-io/milvus · page 3 Configuration System · fetched 2026-11-19 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/milvus.yaml](configs/milvus.yaml)
- [internal/core/src/common/type_c.h](internal/core/src/common/type_c.h)
- [internal/core/src/segcore/SegcoreConfig.h](internal/core/src/segcore/SegcoreConfig.h)
- [internal/core/src/segcore/segcore_init_c.cpp](internal/core/src/segcore/segcore_init_c.cpp)
- [internal/core/src/segcore/segcore_init_c.h](internal/core/src/segcore/segcore_init_c.h)
- [internal/core/src/storage/Types.h](internal/core/src/storage/Types.h)
- [internal/core/src/storage/TypesTest.cpp](internal/core/src/storage/TypesTest.cpp)
- [internal/core/src/storage/storage_c.cpp](internal/core/src/storage/storage_c.cpp)
- [internal/core/src/storage/storage_c.h](internal/core/src/storage/storage_c.h)
- [internal/datanode/index/init_segcore.go](internal/datanode/index/init_segcore.go)
- [internal/querynodev2/server.go](internal/querynodev2/server.go)
- [internal/streamingnode/server/wal/interceptors/shard/shard_interceptor_version_gate_test.go](internal/streamingnode/server/wal/interceptors/shard/shard_interceptor_version_gate_test.go)
- [internal/util/initcore/init_core.go](internal/util/initcore/init_core.go)
- [internal/util/initcore/init_core_test.go](internal/util/initcore/init_core_test.go)
- [internal/util/initcore/query_node.go](internal/util/initcore/query_node.go)
- [pkg/config/config.go](pkg/config/config.go)
- [pkg/config/config_test.go](pkg/config/config_test.go)
- [pkg/config/env_source.go](pkg/config/env_source.go)
- [pkg/config/etcd_source.go](pkg/config/etcd_source.go)
- [pkg/config/etcd_source_test.go](pkg/config/etcd_source_test.go)
- [pkg/config/file_source.go](pkg/config/file_source.go)
- [pkg/config/file_source_test.go](pkg/config/file_source_test.go)
- [pkg/config/manager.go](pkg/config/manager.go)
- [pkg/config/manager_test.go](pkg/config/manager_test.go)
- [pkg/config/refresher.go](pkg/config/refresher.go)
- [pkg/config/source.go](pkg/config/source.go)
- [pkg/streaming/walimpls/impls/wp/builder.go](pkg/streaming/walimpls/impls/wp/builder.go)
- [pkg/streaming/walimpls/impls/wp/builder_test.go](pkg/streaming/walimpls/impls/wp/builder_test.go)
- [pkg/streaming/walimpls/impls/wp/message_id.go](pkg/streaming/walimpls/impls/wp/message_id.go)
- [pkg/streaming/walimpls/impls/wp/opener.go](pkg/streaming/walimpls/impls/wp/opener.go)
- [pkg/streaming/walimpls/impls/wp/wal.go](pkg/streaming/walimpls/impls/wp/wal.go)
- [pkg/streaming/walimpls/impls/wp/wp_test.go](pkg/streaming/walimpls/impls/wp/wp_test.go)
- [pkg/util/paramtable/base_table.go](pkg/util/paramtable/base_table.go)
- [pkg/util/paramtable/base_table_test.go](pkg/util/paramtable/base_table_test.go)
- [pkg/util/paramtable/component_param.go](pkg/util/paramtable/component_param.go)
- [pkg/util/paramtable/component_param_test.go](pkg/util/paramtable/component_param_test.go)
- [pkg/util/paramtable/param_item.go](pkg/util/paramtable/param_item.go)
- [pkg/util/paramtable/service_param.go](pkg/util/paramtable/service_param.go)
- [pkg/util/paramtable/service_param_test.go](pkg/util/paramtable/service_param_test.go)

</details>



## Purpose and Scope

The Configuration System provides a unified, multi-layered framework for managing runtime parameters, service discovery endpoints, component behaviors, and infrastructure dependencies across Milvus. It abstracts configuration loading from various sources (YAML files, environment variables, and Etcd), provides type-safe parameter access via specialized structures, and supports dynamic runtime updates without requiring service restarts.

This page serves as a high-level overview of the configuration architecture and parameter hierarchy. The detailed technical implementation, loading pipelines, service-specific settings, component options, and runtime updating mechanisms are covered in the respective child pages:
- [Configuration Loading and Management](#3.1)
- [Service Parameters](#3.2)
- [Component Parameters](#3.3)
- [Runtime Configuration Updates](#3.4)

---

## Configuration Architecture Overview

The configuration management system is structured around foundational loaders (`BaseTable`), aggregation managers (`config.Manager`), parameter abstractions (`ParamItem`), and top-level composite structures (`ServiceParam` and `ComponentParam`). 

Title: Configuration Loading Architecture (`BaseTable` and `config.Manager`)
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        YAML["YAMLConfigFile"]
        ENV["EnvironmentVariables"]
        ETCD["EtcdDynamicStore"]
    end
    
    subgraph "CodeEntitySpace"
        BT["pkg/util/paramtable/base_table.go:BaseTable"]
        MGR["pkg/config/manager.go:Manager"]
        FILE_SRC["pkg/config/file_source.go:FileSource"]
        ENV_SRC["pkg/config/env_source.go:EnvSource"]
    end
    
    YAML --> FILE_SRC
    ENV --> ENV_SRC
    ETCD --> MGR
    FILE_SRC --> MGR
    ENV_SRC --> MGR
    BT -->|contains| MGR
```
Sources:
- [pkg/util/paramtable/base_table.go:75-86]()
- [pkg/config/manager.go:30-50]()

---

## 3.1. Configuration Loading and Management

Configuration loading is orchestrated by `BaseTable`, which initializes `config.Manager` to aggregate settings from multiple sources in a strict priority hierarchy: environment variables take precedence over dynamic Etcd configurations, which override default settings parsed from `milvus.yaml` files. Individual parameters are wrapped in `ParamItem` or `CompositeParamItem` instances providing type conversion helpers (`GetAsInt`, `GetAsBool`, `GetAsDuration`, etc.).

For detailed explanations of loading flows, source precedence, and `BaseTable` initialization, see [Configuration Loading and Management](#3.1).

Sources:
- [pkg/util/paramtable/base_table.go:120-174]()
- [pkg/util/paramtable/component_param.go:208-340]()

---

## 3.2. Service Parameters

`ServiceParam` encapsulates configuration properties for core infrastructure services that Milvus relies on for persistence, metadata, and message transport. This includes connection settings and security profiles for Etcd, TiKV, local and remote object storage (MinIO/S3), and message queues (Pulsar, Kafka, RocksMQ, and Woodpecker).

Title: Parameter Hierarchy and Infrastructure Structures
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        INFRA["InfrastructureDependencies"]
        COMPONENTS["MilvusComponents"]
        WATCHERS["DynamicParameterWatchers"]
    end
    
    subgraph "CodeEntitySpace"
        SP["pkg/util/paramtable/service_param.go:ServiceParam"]
        CP["pkg/util/paramtable/component_param.go:ComponentParam"]
        ITEM["pkg/util/paramtable/param_item.go:ParamItem"]
        MGR_WATCH["pkg/config/manager.go:Watch"]
    end
    
    INFRA --> SP
    COMPONENTS --> CP
    SP --> ITEM
    CP --> ITEM
    WATCHERS --> MGR_WATCH
```
Sources:
- [pkg/util/paramtable/service_param.go:93-105]()
- [pkg/util/paramtable/component_param.go:88-140]()

For complete details on infrastructure backend parameters and profile setups, see [Service Parameters](#3.2).

Sources:
- [pkg/util/paramtable/service_param.go:93-119]()
- [configs/milvus.yaml:17-183]()

---

## 3.3. Component Parameters

`ComponentParam` extends `ServiceParam` to manage configurations specific to Milvus functional roles and subsystems, including RootCoord, Proxy, QueryNode, DataCoord, DataNode, StreamingCoord, Knowhere vector indexing, HTTP servers, logging, RBAC, and gRPC client/server transport parameters.

For a comprehensive breakdown of component-specific settings and limits, see [Component Parameters](#3.3).

Sources:
- [pkg/util/paramtable/component_param.go:88-140]()
- [configs/milvus.yaml:289-595]()

---

## 3.4. Runtime Configuration Updates

Milvus supports dynamic configuration updates for parameters marked as refreshable (`refreshable:"true"`). Through `config.Manager` watch mechanisms and callback registrations, components such as QueryNode can listen to parameter modification events at runtime and propagate changes to underlying execution engines (e.g., updating segcore thread pools, chunk rows, or rate limiters) without requiring service restarts.

For details on watcher implementation, callback handling, and live parameter reloading, see [Runtime Configuration Updates](#3.4).

Sources:
- [internal/querynodev2/server.go:191-196]()
- [pkg/util/paramtable/component_param.go:208-340]()

---

