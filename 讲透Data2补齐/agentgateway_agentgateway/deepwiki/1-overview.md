<!-- source: DeepWiki mcp.deepwiki.com · repo agentgateway/agentgateway · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [README.md](README.md)
- [crates/agentgateway/src/app.rs](crates/agentgateway/src/app.rs)
- [crates/agentgateway/src/config.rs](crates/agentgateway/src/config.rs)
- [crates/agentgateway/src/config_store.rs](crates/agentgateway/src/config_store.rs)
- [crates/agentgateway/src/lib.rs](crates/agentgateway/src/lib.rs)
- [crates/agentgateway/src/mcp/upstream/openapi/mod.rs](crates/agentgateway/src/mcp/upstream/openapi/mod.rs)
- [crates/agentgateway/src/mcp/upstream/openapi/tests.rs](crates/agentgateway/src/mcp/upstream/openapi/tests.rs)
- [crates/agentgateway/src/state_manager.rs](crates/agentgateway/src/state_manager.rs)
- [crates/agentgateway/src/ui.rs](crates/agentgateway/src/ui.rs)
- [img/UI-homepage.png](img/UI-homepage.png)
- [img/architecture.svg](img/architecture.svg)
- [img/lf-stacked-color.png](img/lf-stacked-color.png)

</details>



This page introduces the agentgateway project, its purpose as a data plane for Agentic AI connectivity, its system architecture, and high-level capabilities. For installation and execution instructions, see [Getting Started](#1.1). For detailed architectural specifications, see [Architecture Overview](#1.2). For foundational configuration concepts, see [Key Concepts](#1.3).

Sources: [README.md:26-32]()

## What is Agentgateway

**Agentgateway** is an open-source, high-performance data plane written in Rust that provides native connectivity, security, and governance for agentic AI systems [README.md:26-32](). It acts as a unified gateway supporting:

- **LLM Gateway**: Routes traffic to major large language model providers such as OpenAI, Anthropic, Gemini, and AWS Bedrock through a unified OpenAI-compatible API with features including budget and spend controls, prompt enrichment, load balancing, and failover [README.md:52-53]().
- **MCP Gateway**: Connects LLMs to external tools and data sources using the Model Context Protocol (MCP), supporting tool federation, multiple transports (stdio, HTTP, SSE, Streamable HTTP), OpenAPI integration, and OAuth-based authentication [README.md:55-56]().
- **A2A Gateway**: Enables secure agent-to-agent communication leveraging the Agent-to-Agent (A2A) protocol, which includes capability discovery, modality negotiation, and task collaboration across agents [README.md:58-59]().
- **Inference Routing**: Provides intelligent routing to self-hosted inference models managed through Kubernetes Inference Gateway extensions, with routing decisions based on GPU utilization, key-value cache availability, LoRA adapters, and queue depth metrics [README.md:61-62]().

Sources: [README.md:26-68]()

## System Architecture

The diagram below maps major system concepts to specific code entities in the Rust codebase, illustrating how client requests flow through the core proxy runtime and how configuration state is managed.

```mermaid
%% Diagram: Agentgateway System Architecture and Code Entities
graph TB
    subgraph "External Clients"
        HttpClient["HttpClient"]
        LLMClient["LLMClient"]
        MCPClient["MCPClient"]
    end
    
    subgraph core ["Data Plane Runtime - crates/agentgateway/src"]
        AppStruct["app::run"]
        GatewayStruct["proxy::Gateway"]
        StateMgr["state_manager::StateManager"]
    end
    
    subgraph store ["State Management - crates/agentgateway/src/store"]
        BindStore["Stores"]
    end
    
    HttpClient --> GatewayStruct
    LLMClient --> GatewayStruct
    MCPClient --> GatewayStruct
    
    AppStruct --> GatewayStruct
    GatewayStruct --> BindStore
    StateMgr --> BindStore
```

This architecture facilitates modular handling of different protocols and load balancing strategies, with state managed by specialized stores synchronized with local or dynamic configurations (`state_manager::StateManager`) [crates/agentgateway/src/app.rs:14-215](), [crates/agentgateway/src/state_manager.rs:15-122]().

Sources: [crates/agentgateway/src/app.rs:14-215](), [crates/agentgateway/src/state_manager.rs:15-122]()

## Core Components

### 1. Application Lifecycle and Gateway

- **`App` (`app::run`)**: Controls startup and shutdown sequences, initializes data plane worker pools, readiness probes, signal handling, telemetry, and metrics collection [crates/agentgateway/src/app.rs:14-215]().
- **`StateManager` (`state_manager::StateManager`)**: Loads and handles dynamic configuration updates from xDS streaming sources or local files, coordinating resource subscriptions and configuration reloads [crates/agentgateway/src/state_manager.rs:15-122]().

Sources: [crates/agentgateway/src/app.rs:14-215](), [crates/agentgateway/src/state_manager.rs:15-122]()

### 2. Configuration Model

Agentgateway supports flexible configuration modes, including static configuration structures (`RawConfig`) and dynamic Kubernetes resource configurations through xDS. The diagram below depicts the hierarchy from configuration inputs to runtime stores:

```mermaid
%% Diagram: Configuration and State Hierarchy
graph TD
    subgraph "Configuration Inputs - crates/agentgateway/src"
        RawConfig["RawConfig"]
        XDSConfig["XDSConfig"]
        RawConfig --> XDSConfig
    end

    subgraph "Runtime Stores - crates/agentgateway/src/store"
        Stores["Stores"]
    end

    subgraph "Local Execution - crates/agentgateway/src/state_manager.rs"
        LocalClient["LocalClient"]
        ResourceManager["ResourceManager"]
        LocalClient --> ResourceManager
    end

    XDSConfig -.-> Stores
    ResourceManager -.-> Stores
```

- **`RawConfig` and `XDSConfig`** parse and hold static and dynamic configuration inputs [crates/agentgateway/src/lib.rs:155-192]().
- **`Stores`** maintain in-memory representations of binds, listeners, routes, backends, and policies for fast runtime lookup [crates/agentgateway/src/state_manager.rs:33-81]().

Sources: [crates/agentgateway/src/lib.rs:155-192](), [crates/agentgateway/src/state_manager.rs:33-81]()

## Configuration and Deployment

Agentgateway supports multiple deployment modes with flexible configuration sources:

| Deployment Mode | Configuration Source | Target Environment |
|-----------------|----------------------|--------------------|
| **Standalone**  | Local YAML/JSON config files | Local machines, virtual machines, bare metal servers [README.md:80]() |
| **Kubernetes**  | Gateway API via Kubernetes CRDs and controller | Kubernetes clusters with integrated controller [README.md:81]() |
| **xDS Dynamic** | gRPC ADS streaming from control plane | Cloud-native environments, service meshes |

Sources: [README.md:71-82]()

## Summary of Capabilities

- **AI-Native Connectivity**: Implements MCP, A2A, and OpenAI-compatible LLM gateway protocols to support diverse agent communication needs [README.md:32-60]().
- **Unified Security and Governance**: Centralizes policy enforcement using CEL with support for JWT, API key, OAuth, and OIDC authentication, complemented by granular RBAC [README.md:68]().
- **Extensive Observability**: Integrated OpenTelemetry metrics collection, structured logging with CEL filtering, distributed tracing, and comprehensive administrative control APIs [README.md:68]().

For detailed instructions and technical specifications, explore the child pages:
- [Getting Started](#1.1) — Quick start guide covering installation, basic configuration, and first request.
- [Architecture Overview](#1.2) — In-depth system architecture including data and control planes.
- [Key Concepts](#1.3) — Conceptual explanation of Binds, Listeners, Routes, Backends, Policies, and xDS.

Sources: [README.md:32-75]()

---

