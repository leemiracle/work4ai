<!-- source: DeepWiki mcp.deepwiki.com · repo topfreegames/pitaya · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/API.md
- docs/examples.md
- docs/features.md
- docs/index.rst
- docs/overview.md
- go.mod
- go.sum
- go.work.sum

</details>



This document provides a high-level introduction to Pitaya, explaining its purpose, core architecture, and key components. For detailed information about specific features, see [Key Features](#1.1). For configuration details, see [Configuration](#7). For hands-on examples, see [Example Applications](#9).

## What is Pitaya

Pitaya is a distributed game server framework written in Go, designed for building scalable multiplayer games and real-time server applications. It provides a modular architecture that abstracts the complexity of distributed systems, session management, and client-server communication.

The framework is inspired by [starx](https://github.com/lonnng/starx) and [pomelo](https://github.com/NetEase/pomelo) and built on top of [nano](https://github.com/lonnng/nano)'s networking library. Pitaya enables developers to focus on game logic rather than infrastructure concerns like service discovery, load balancing, and inter-server communication.

**Sources:** [docs/overview.md:1-6](), [go.mod:1-3]()

## Core Architecture

Pitaya follows a distributed microservices architecture where different server types handle specific responsibilities. The framework operates in two primary modes: standalone for simple applications and cluster mode for distributed deployments.

```mermaid
graph TB
    subgraph "Client Layer"
        WEB["Web Clients"]
        MOBILE["Mobile Clients"]
        DESKTOP["Desktop Games"]
    end
    
    subgraph "Pitaya Application Layer"
        FRONTEND1["Frontend Server"]
        FRONTEND2["Frontend Server"]
        BACKEND1["Backend Server (Room)"]
        BACKEND2["Backend Server (Game)"]
        BACKEND3["Worker Server"]
    end
    
    subgraph "Communication Infrastructure"
        NATS["NATS Message Bus"]
        GRPC["gRPC Services"]
        WS["WebSocket Acceptors"]
        TCP["TCP Acceptors"]
    end
    
    subgraph "Service Coordination"
        ETCD["etcd Service Discovery"]
        SESSIONS["Session Manager"]
        GROUPS["Group Manager"]
    end
    
    subgraph "Observability"
        PROMETHEUS["Prometheus Metrics"]
        JAEGER["OpenTelemetry Tracing"]
        LOGGING["Structured Logging"]
    end
    
    WEB --> WS
    MOBILE --> WS
    DESKTOP --> TCP
    
    WS --> FRONTEND1
    TCP --> FRONTEND2
    
    FRONTEND1 --> NATS
    FRONTEND2 --> NATS
    BACKEND1 --> NATS
    BACKEND2 --> NATS
    BACKEND3 --> NATS
    
    FRONTEND1 --> GRPC
    BACKEND1 --> GRPC
    BACKEND2 --> GRPC
    
    FRONTEND1 --> ETCD
    FRONTEND2 --> ETCD
    BACKEND1 --> ETCD
    BACKEND2 --> ETCD
    BACKEND3 --> ETCD
    
    FRONTEND1 --> SESSIONS
    FRONTEND2 --> SESSIONS
    FRONTEND1 --> GROUPS
    
    FRONTEND1 --> PROMETHEUS
    BACKEND1 --> PROMETHEUS
    FRONTEND1 --> JAEGER
    BACKEND1 --> JAEGER
```

The architecture separates concerns between frontend servers that handle client connections and backend servers that process business logic. All communication flows through established messaging protocols with comprehensive observability.

**Sources:** [docs/features.md:8-15](), [go.mod:17-36]()

## Operational Modes

Pitaya supports two distinct operational modes depending on application complexity and scaling requirements.

### Standalone Mode

A single-server deployment where all functionality runs in one process. This mode is suitable for simple applications, development, or testing scenarios where distributed features are not required.

```mermaid
graph LR
    CLIENT["Game Client"] --> WS["WebSocket/TCP Acceptor"]
    WS --> HANDLER["Message Handlers"]
    HANDLER --> LOGIC["Game Logic"]
    LOGIC --> SESSION["Session Storage"]
    LOGIC --> RESPONSE["Response"]
    RESPONSE --> CLIENT
```

**Sources:** [docs/features.md:149-152]()

### Cluster Mode

A distributed deployment supporting multiple server instances with service discovery, inter-server communication, and load balancing. This mode enables horizontal scaling and separation of concerns across different server types.

```mermaid
graph TB
    subgraph "Cluster Deployment"
        subgraph "Frontend Tier"
            FE1["connector-01"]
            FE2["connector-02"]
        end
        
        subgraph "Backend Tier"
            BE1["room-01"]
            BE2["room-02"] 
            BE3["game-01"]
            BE4["worker-01"]
        end
        
        subgraph "Infrastructure"
            NATS_CLUSTER["NATS Cluster"]
            ETCD_CLUSTER["etcd Cluster"]
        end
    end
    
    FE1 -.->|"RPC Calls"| BE1
    FE1 -.->|"RPC Calls"| BE3
    FE2 -.->|"RPC Calls"| BE2
    FE2 -.->|"RPC Calls"| BE4
    
    BE1 -.->|"Inter-Service RPC"| BE3
    BE2 -.->|"Inter-Service RPC"| BE4
    
    FE1 --> NATS_CLUSTER
    FE2 --> NATS_CLUSTER
    BE1 --> NATS_CLUSTER
    BE2 --> NATS_CLUSTER
    BE3 --> NATS_CLUSTER
    BE4 --> NATS_CLUSTER
    
    FE1 --> ETCD_CLUSTER
    FE2 --> ETCD_CLUSTER
    BE1 --> ETCD_CLUSTER
    BE2 --> ETCD_CLUSTER
    BE3 --> ETCD_CLUSTER
    BE4 --> ETCD_CLUSTER
```

**Sources:** [docs/features.md:153-156]()

## Key Components

Pitaya's modular design consists of several core components that work together to provide a complete distributed gaming platform.

```mermaid
graph TB
    subgraph "Application Components"
        HANDLERS["Handlers\n(Client Request Processing)"]
        REMOTES["Remotes\n(RPC Method Definitions)"]
        COMPONENTS["Components\n(Business Logic Modules)"]
    end
    
    subgraph "Session Management"
        SESSION_MGR["Session Manager"]
        BINDING["ID Binding"]
        DATA_STORAGE["Session Data Storage"]
    end
    
    subgraph "Communication Layer"
        ACCEPTORS["Acceptors\n(WebSocket, TCP)"]
        RPC_CLIENT["RPC Client"]
        RPC_SERVER["RPC Server"]
        MESSAGE_ROUTER["Message Router"]
    end
    
    subgraph "Service Infrastructure"
        SERVICE_DISCOVERY["Service Discovery\n(etcd)"]
        GROUP_MGR["Group Manager\n(Broadcasting)"]
        WORKER_SYS["Worker System\n(Background Jobs)"]
    end
    
    subgraph "Middleware & Extensions"
        PIPELINES["Request Pipelines\n(Before/After Hooks)"]
        MODULES["Custom Modules"]
        SERIALIZERS["Message Serializers\n(JSON, Protobuf)"]
    end
    
    HANDLERS --> SESSION_MGR
    HANDLERS --> MESSAGE_ROUTER
    REMOTES --> RPC_SERVER
    COMPONENTS --> HANDLERS
    COMPONENTS --> REMOTES
    
    ACCEPTORS --> MESSAGE_ROUTER
    MESSAGE_ROUTER --> RPC_CLIENT
    RPC_CLIENT --> SERVICE_DISCOVERY
    
    SESSION_MGR --> BINDING
    SESSION_MGR --> DATA_STORAGE
    SESSION_MGR --> GROUP_MGR
    
    MESSAGE_ROUTER --> PIPELINES
    PIPELINES --> SERIALIZERS
    
    WORKER_SYS --> RPC_CLIENT
    MODULES --> SESSION_MGR
```

### Component Descriptions

| Component | Purpose | Code Reference |
|-----------|---------|----------------|
| **Handlers** | Process incoming client requests and return responses | `component.Base` |
| **Remotes** | Define RPC methods callable by other servers | `RegisterRemote()` |
| **Sessions** | Manage client connection state and user data | `session.Session` |
| **Acceptors** | Handle incoming network connections (WebSocket/TCP) | `acceptor.Acceptor` |
| **Service Discovery** | Register and discover available servers in cluster | `etcd` client |
| **Groups** | Manage user collections for broadcasting | `groups.Group` |
| **Pipelines** | Execute middleware before/after request processing | Request/Response hooks |

**Sources:** [docs/API.md:4-46](), [docs/features.md:52-79](), [docs/features.md:167-190]()

## Technology Stack

Pitaya integrates with a comprehensive technology ecosystem to provide enterprise-grade distributed gaming infrastructure.

### Core Dependencies

| Technology | Purpose | Configuration |
|------------|---------|---------------|
| **NATS** | Inter-service messaging and RPC communication | [go.mod:17-19]() |
| **etcd** | Service discovery and configuration management | [go.mod:26-29]() |
| **gRPC** | Alternative RPC protocol for high-performance communication | [go.mod:36]() |
| **Gorilla WebSocket** | WebSocket protocol implementation | [go.mod:12]() |
| **Prometheus** | Metrics collection and monitoring | [go.mod:20]() |
| **OpenTelemetry** | Distributed tracing and observability | [go.mod:30-34]() |

### Optional Integrations

| Technology | Purpose | Usage |
|------------|---------|-------|
| **Redis** | Session storage and caching | Worker job queues |
| **Jaeger** | Trace collection and visualization | Distributed request tracing |
| **Protocol Buffers** | Efficient message serialization | RPC message format |
| **DataDog** | Alternative metrics reporting | Custom metric collection |

**Sources:** [go.mod:5-38](), [docs/features.md:80-83](), [docs/features.md:157-166]()

---

