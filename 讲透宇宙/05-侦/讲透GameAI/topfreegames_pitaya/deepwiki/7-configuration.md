<!-- source: DeepWiki mcp.deepwiki.com · repo topfreegames/pitaya · page 7 Configuration · fetched 2026-11-12 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/configuration.rst
- go.mod
- go.sum
- go.work.sum
- pkg/builder.go
- pkg/cluster/nats_rpc_client.go
- pkg/cluster/nats_rpc_common.go
- pkg/cluster/nats_rpc_server.go
- pkg/config/config.go
- pkg/config/viper_config.go

</details>



This document describes Pitaya's comprehensive configuration system, including how configuration is structured, loaded, and used throughout the framework. Pitaya uses a hierarchical configuration approach with support for multiple sources including configuration files, environment variables, and programmatic defaults.

For information about building and setting up development environments, see [Building and Testing](#8). For details about cluster deployment patterns, see [Cluster Mode](#4).

## Configuration Architecture Overview

Pitaya's configuration system is built around Viper and provides a structured approach to managing application settings across different deployment environments.

```mermaid
graph TB
    subgraph "Configuration Sources"
        ENVVARS["Environment Variables<br/>PITAYA_*"]
        CONFIGFILES["Configuration Files<br/>.yaml, .json, .toml"]
        DEFAULTS["Programmatic Defaults<br/>NewDefaultPitayaConfig()"]
    end
    
    subgraph "Configuration Processing"
        VIPER["Viper Instance<br/>pkg/config/viper_config.go"]
        CONFIG["Config Wrapper<br/>config.Config"]
        UNMARSHAL["UnmarshalKey()<br/>Structure Mapping"]
    end
    
    subgraph "Configuration Structures"
        PITAYACONFIG["PitayaConfig<br/>Main Configuration"]
        CLUSTERCONFIG["ClusterConfig<br/>Distributed Settings"]
        METRICSCONFIG["MetricsConfig<br/>Observability Settings"]
        WORKERCONFIG["WorkerConfig<br/>Background Jobs"]
    end
    
    subgraph "Application Components"
        BUILDER["Builder<br/>pkg/builder.go"]
        RPCSERVER["NatsRPCServer<br/>pkg/cluster/nats_rpc_server.go"]
        RPCCLIENT["NatsRPCClient<br/>pkg/cluster/nats_rpc_client.go"]
        SERVICEDISCOVERY["EtcdServiceDiscovery<br/>Service Registration"]
    end
    
    ENVVARS --> VIPER
    CONFIGFILES --> VIPER
    DEFAULTS --> VIPER
    
    VIPER --> CONFIG
    CONFIG --> UNMARSHAL
    UNMARSHAL --> PITAYACONFIG
    
    PITAYACONFIG --> CLUSTERCONFIG
    PITAYACONFIG --> METRICSCONFIG
    PITAYACONFIG --> WORKERCONFIG
    
    PITAYACONFIG --> BUILDER
    CLUSTERCONFIG --> RPCSERVER
    CLUSTERCONFIG --> RPCCLIENT
    CLUSTERCONFIG --> SERVICEDISCOVERY
    
    style PITAYACONFIG fill:#f9f9f9
    style VIPER fill:#e1f5fe
    style BUILDER fill:#f3e5f5
```

**Sources:** [pkg/config/viper_config.go:32-51](), [pkg/config/config.go:11-62](), [pkg/builder.go:55-72]()

## Configuration Flow and Processing

This diagram shows how configuration values flow from sources through processing to application components, with specific focus on the key processing functions and data transformations.

```mermaid
graph TD
    subgraph "Initialization Phase"
        NEWCONFIG["NewConfig()<br/>viper_config.go:38"]
        FILLDEFAULTS["fillDefaultValues()<br/>viper_config.go:53"]
        ENVREPLACER["SetEnvKeyReplacer()<br/>. → _"]
        AUTOENV["AutomaticEnv()<br/>Environment Detection"]
    end
    
    subgraph "Configuration Loading"
        GETKEY["Get(key)<br/>Viper Value Retrieval"]
        UNMARSHALKEY["UnmarshalKey()<br/>viper_config.go:161"]
        DECODE["decode()<br/>mapstructure Processing"]
        STRUCTMAPPING["Struct Field Mapping<br/>mapstructure tags"]
    end
    
    subgraph "Application Configuration"
        NEWPITAYACONFIG["NewPitayaConfig()<br/>config.go:169"]
        BUILDERCONFIG["Builder.Config<br/>PitayaConfig Instance"]
        COMPONENTCONFIGS["Component Configurations<br/>NatsRPCServerConfig, etc."]
    end
    
    subgraph "Runtime Usage"
        NATSSERVER["NatsRPCServer.configure()<br/>nats_rpc_server.go:99"]
        NATSCLIENT["NatsRPCClient.configure()<br/>nats_rpc_client.go:85"]
        SERVICEDISCOVERY["EtcdServiceDiscovery.Init()<br/>Configuration Application"]
    end
    
    NEWCONFIG --> FILLDEFAULTS
    NEWCONFIG --> ENVREPLACER
    NEWCONFIG --> AUTOENV
    
    FILLDEFAULTS --> GETKEY
    GETKEY --> UNMARSHALKEY
    UNMARSHALKEY --> DECODE
    DECODE --> STRUCTMAPPING
    
    STRUCTMAPPING --> NEWPITAYACONFIG
    NEWPITAYACONFIG --> BUILDERCONFIG
    BUILDERCONFIG --> COMPONENTCONFIGS
    
    COMPONENTCONFIGS --> NATSSERVER
    COMPONENTCONFIGS --> NATSCLIENT
    COMPONENTCONFIGS --> SERVICEDISCOVERY
    
    style UNMARSHALKEY fill:#fff3e0
    style NEWPITAYACONFIG fill:#e8f5e8
    style COMPONENTCONFIGS fill:#f3e5f5
```

**Sources:** [pkg/config/viper_config.go:160-191](), [pkg/config/config.go:169-175](), [pkg/cluster/nats_rpc_server.go:99-130]()

## Configuration Categories

Pitaya's configuration is organized into several major categories, each handling different aspects of the framework's functionality.

### Core Application Settings

| Configuration Path | Default Value | Type | Description |
|-------------------|---------------|------|-------------|
| `pitaya.serializertype` | 1 | uint16 | Message serialization format |
| `pitaya.heartbeat.interval` | 30s | time.Duration | Client connection keepalive interval |
| `pitaya.handler.messages.compression` | true | bool | Enable message compression |
| `pitaya.session.unique` | true | bool | Enforce unique client sessions |

**Sources:** [pkg/config/config.go:65-82](), [docs/configuration.rst:246-282]()

### Cluster and RPC Configuration

The cluster configuration manages distributed communication between Pitaya servers using NATS and gRPC protocols.

```mermaid
graph LR
    subgraph "RPC Configuration Structure"
        CLUSTERCONFIG["ClusterConfig"]
        RPCCONFIG["RPC"]
        CLIENTCONFIG["Client"]
        SERVERCONFIG["Server"]
        
        NATSCLNTCONFIG["NatsRPCClientConfig<br/>Connection: nats://localhost:4222<br/>RequestTimeout: 5s<br/>MaxReconnectionRetries: 15"]
        NATSSRVCONFIG["NatsRPCServerConfig<br/>Services: 30<br/>Buffer.Messages: 75<br/>Buffer.Push: 100"]
        
        GRPCCLNTCONFIG["GRPCClientConfig<br/>DialTimeout: 5s<br/>LazyConnection: false<br/>RequestTimeout: 5s"]
        GRPCSRVCONFIG["GRPCServerConfig<br/>Port: 3434"]
    end
    
    CLUSTERCONFIG --> RPCCONFIG
    RPCCONFIG --> CLIENTCONFIG
    RPCCONFIG --> SERVERCONFIG
    
    CLIENTCONFIG --> NATSCLNTCONFIG
    CLIENTCONFIG --> GRPCCLNTCONFIG
    SERVERCONFIG --> NATSSRVCONFIG
    SERVERCONFIG --> GRPCSRVCONFIG
    
    style NATSCLNTCONFIG fill:#e3f2fd
    style NATSSRVCONFIG fill:#e8f5e8
```

**Sources:** [pkg/config/config.go:177-274](), [docs/configuration.rst:83-245]()

### Service Discovery Configuration

Service discovery uses etcd for cluster coordination and server registration.

| Configuration Path | Default Value | Type | Description |
|-------------------|---------------|------|-------------|
| `pitaya.cluster.sd.etcd.endpoints` | localhost:2379 | []string | Etcd server endpoints |
| `pitaya.cluster.sd.etcd.prefix` | pitaya/ | string | Key prefix for server registration |
| `pitaya.cluster.sd.etcd.heartbeat.ttl` | 60s | time.Duration | Server registration TTL |
| `pitaya.cluster.sd.etcd.syncservers.interval` | 120s | time.Duration | Server list sync interval |

**Sources:** [pkg/config/config.go:288-324](), [docs/configuration.rst:7-82]()

### Metrics and Observability

Pitaya supports multiple metrics backends including Prometheus and StatsD.

| Configuration Path | Default Value | Type | Description |
|-------------------|---------------|------|-------------|
| `pitaya.metrics.prometheus.enabled` | false | bool | Enable Prometheus metrics |
| `pitaya.metrics.prometheus.port` | 9090 | int | Prometheus metrics port |
| `pitaya.metrics.statsd.enabled` | false | bool | Enable StatsD metrics |
| `pitaya.metrics.statsd.host` | localhost:9125 | string | StatsD server address |

**Sources:** [pkg/config/config.go:337-393](), [docs/configuration.rst:283-395]()

## Environment Variable Mapping

Pitaya automatically maps environment variables to configuration keys using a dot-to-underscore conversion.

```mermaid
graph LR
    subgraph "Environment Variable Examples"
        ENV1["PITAYA_CLUSTER_RPC_CLIENT_NATS_CONNECT"]
        ENV2["PITAYA_METRICS_PROMETHEUS_ENABLED"]
        ENV3["PITAYA_CLUSTER_SD_ETCD_ENDPOINTS"]
        ENV4["PITAYA_HEARTBEAT_INTERVAL"]
    end
    
    subgraph "Configuration Keys"
        KEY1["pitaya.cluster.rpc.client.nats.connect"]
        KEY2["pitaya.metrics.prometheus.enabled"]
        KEY3["pitaya.cluster.sd.etcd.endpoints"]
        KEY4["pitaya.heartbeat.interval"]
    end
    
    subgraph "Processing"
        REPLACER["EnvKeyReplacer<br/>. → _<br/>viper_config.go:46"]
        AUTOENV["AutomaticEnv()<br/>viper_config.go:47"]
    end
    
    ENV1 --> REPLACER
    ENV2 --> REPLACER
    ENV3 --> REPLACER
    ENV4 --> REPLACER
    
    REPLACER --> AUTOENV
    
    AUTOENV --> KEY1
    AUTOENV --> KEY2
    AUTOENV --> KEY3
    AUTOENV --> KEY4
    
    style REPLACER fill:#fff8e1
    style AUTOENV fill:#f3e5f5
```

**Sources:** [pkg/config/viper_config.go:46-47](), [pkg/config/viper_config.go:146-158]()

## Configuration in Application Lifecycle

Configuration flows through the application lifecycle from initialization to runtime component configuration.

### Builder Integration

The `Builder` struct receives configuration and applies it to create properly configured components:

```mermaid
graph TD
    subgraph "Builder Configuration Flow"
        PITAYACONFIG["PitayaConfig<br/>builder.Config"]
        SERVERCONFIG["Server Configuration<br/>cluster.NewServer()"]
        RPCCOMPONENTS["RPC Components"]
        SERVICEDISCOVERY["Service Discovery"]
        METRICS["Metrics Reporters"]
        WORKER["Worker Instance"]
    end
    
    subgraph "Component Creation"
        NATSRPCSERVER["cluster.NewNatsRPCServer()<br/>config.Cluster.RPC.Server.Nats"]
        NATSRPCCLIENT["cluster.NewNatsRPCClient()<br/>config.Cluster.RPC.Client.Nats"]
        ETCDSD["cluster.NewEtcdServiceDiscovery()<br/>config.Cluster.SD.Etcd"]
        PROMETHEUS["CreatePrometheusReporter()<br/>config.Metrics"]
        WORKERNEW["worker.NewWorker()<br/>config.Worker"]
    end
    
    PITAYACONFIG --> SERVERCONFIG
    PITAYACONFIG --> RPCCOMPONENTS
    PITAYACONFIG --> SERVICEDISCOVERY
    PITAYACONFIG --> METRICS
    PITAYACONFIG --> WORKER
    
    RPCCOMPONENTS --> NATSRPCSERVER
    RPCCOMPONENTS --> NATSRPCCLIENT
    SERVICEDISCOVERY --> ETCDSD
    METRICS --> PROMETHEUS
    WORKER --> WORKERNEW
    
    style PITAYACONFIG fill:#e1f5fe
    style NATSRPCSERVER fill:#e8f5e8
    style NATSRPCCLIENT fill:#e8f5e8
```

**Sources:** [pkg/builder.go:115-137](), [pkg/builder.go:149-170]()

### Runtime Configuration Application

Components apply their specific configuration during initialization:

| Component | Configuration Method | Key Settings Applied |
|-----------|---------------------|---------------------|
| `NatsRPCServer` | `configure()` | Connection string, buffer sizes, timeout values |
| `NatsRPCClient` | `configure()` | Connection string, request timeout, retry settings |
| `EtcdServiceDiscovery` | Constructor | Endpoints, prefix, heartbeat settings |
| `Worker` | `NewWorker()` | Concurrency, Redis settings, retry configuration |

**Sources:** [pkg/cluster/nats_rpc_server.go:99-130](), [pkg/cluster/nats_rpc_client.go:85-102]()

---

