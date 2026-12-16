<!-- source: DeepWiki mcp.deepwiki.com · repo VoltAgent/awesome-claude-code-subagents · extra page Other Core Development Agents · fetched 2026-11-19 -->

# Other Core Development Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/01-core-development/api-designer.md](categories/01-core-development/api-designer.md)
- [categories/01-core-development/backend-developer.md](categories/01-core-development/backend-developer.md)
- [categories/01-core-development/electron-pro.md](categories/01-core-development/electron-pro.md)
- [categories/01-core-development/fullstack-developer.md](categories/01-core-development/fullstack-developer.md)
- [categories/01-core-development/graphql-architect.md](categories/01-core-development/graphql-architect.md)
- [categories/01-core-development/microservices-architect.md](categories/01-core-development/microservices-architect.md)
- [categories/01-core-development/websocket-engineer.md](categories/01-core-development/websocket-engineer.md)
- [categories/08-business-product/wordpress-master.md](categories/08-business-product/wordpress-master.md)

</details>



This document covers the additional core development agents that complement the primary frontend, backend, and API designer specialists. These agents handle specialized development domains including fullstack integration, mobile applications, desktop applications, distributed systems architecture, GraphQL federation, real-time communication systems, and enterprise CMS platforms.

## Agent Architecture Overview

The core development ecosystem includes specialized agents that handle complex integration patterns and platform-specific requirements:

**Core Development Agent Ecosystem**
```mermaid
graph TB
    subgraph "Integration_Specialists"
        FS["fullstack-developer"]
        WS["websocket-engineer"]
    end
    
    subgraph "Platform_Specialists"
        MOBILE["mobile-developer"]
        ELECTRON["electron-pro"]
        WP["wordpress-master"]
    end
    
    subgraph "Architecture_Specialists"
        MICRO["microservices-architect"]
        GQL["graphql-architect"]
    end
    
    subgraph "Core_Tools"
        FS --> DOCKER["Docker"]
        FS --> REDIS["redis"]
        FS --> POSTGRES["postgresql"]
        FS --> PLAYWRIGHT["playwright"]
    end
    
    subgraph "Mobile_Tools"
        MOBILE --> ADB["adb"]
        MOBILE --> XCODE["xcode"]
        MOBILE --> GRADLE["gradle"]
        MOBILE --> FASTLANE["fastlane"]
    end
    
    subgraph "Desktop_Tools"
        ELECTRON --> ELECTRONFORGE["electron-forge"]
        ELECTRON --> ELECTRONBUILDER["electron-builder"]
        ELECTRON --> NODEGYP["node-gyp"]
        ELECTRON --> CODESIGN["codesign"]
    end
    
    subgraph "Architecture_Tools"
        MICRO --> KUBERNETES["kubernetes"]
        MICRO --> ISTIO["istio"]
        MICRO --> KAFKA["kafka"]
        GQL --> APOLLOROVER["apollo-rover"]
        GQL --> GRAPHQLCODEGEN["graphql-codegen"]
        GQL --> DATALOADER["dataloader"]
    end
    
    subgraph "Realtime_Tools"
        WS --> SOCKETIO["socket.io"]
        WS --> WSLIB["ws"]
        WS --> REDISPUBSUB["redis-pubsub"]
    end

    subgraph "CMS_Tools"
        WP --> PHP8["PHP 8.x"]
        WP --> GUTENBERG["Gutenberg/React"]
        WP --> WP_CLI["WP-CLI"]
        WP --> REDIS_OBJ["Redis Object Cache"]
    end
```
Sources: [categories/01-core-development/fullstack-developer.md:1-225](), [categories/01-core-development/electron-pro.md:1-240](), [categories/01-core-development/microservices-architect.md:1-239](), [categories/01-core-development/graphql-architect.md:1-238](), [categories/01-core-development/websocket-engineer.md:1-150](), [categories/08-business-product/wordpress-master.md:1-285]()

## Fullstack Developer Agent

The `fullstack-developer` agent manages end-to-end feature development across the entire technology stack, from database schema to user interface components [categories/01-core-development/fullstack-developer.md:2-8]().

### Core Implementation Pattern
```mermaid
sequenceDiagram
    participant CTX as "context-manager"
    participant FS as "fullstack-developer"
    participant DB as "postgresql"
    participant API as "backend-api"
    participant UI as "frontend-ui"
    participant TEST as "playwright"
    
    FS->>CTX: "get_fullstack_context"
    CTX-->>FS: "Stack architecture details"
    
    FS->>DB: "Schema design and migrations"
    FS->>API: "API endpoint implementation"
    FS->>UI: "Component development"
    FS->>TEST: "End-to-end testing"
    
    Note over FS: "Type-safe integration"
    FS->>FS: "Shared type definitions (Zod/Yup)"
    FS->>FS: "Authentication flow (JWT/SSO)"
    FS->>FS: "State synchronization"
```
Sources: [categories/01-core-development/fullstack-developer.md:103-111](), [categories/01-core-development/fullstack-developer.md:16-24](), [categories/01-core-development/fullstack-developer.md:196-198]()

### Key Responsibilities
| Component | Implementation | Tools Used |
|-----------|----------------|------------|
| Database Layer | Schema design, migrations, query optimization [categories/01-core-development/fullstack-developer.md:27-28]() | `postgresql`, `database` |
| API Layer | Endpoint creation, type safety, validation [categories/01-core-development/fullstack-developer.md:18-19]() | Context manager integration |
| Frontend Layer | Component development, state management [categories/01-core-development/fullstack-developer.md:29-30]() | `React`, `Vue`, `Angular` |
| Integration | Type sharing, authentication, caching [categories/01-core-development/fullstack-developer.md:34-45]() | `redis` for cross-stack caching |
| Testing | End-to-end validation, user journeys [categories/01-core-development/fullstack-developer.md:60-61]() | `playwright` |
| Deployment | Full-stack containerization [categories/01-core-development/fullstack-developer.md:87-95]() | `Docker`, `Infrastructure as Code` |

## Electron Pro Agent

The `electron-pro` agent builds secure cross-platform desktop applications using Electron 27+ with emphasis on security hardening and native OS integration [categories/01-core-development/electron-pro.md:2-8]().

### Security Architecture Implementation
```mermaid
graph TB
    subgraph "electron_security_model"
        MAIN["main_process"]
        RENDERER["renderer_process"]
        PRELOAD["preload_scripts"]
        IPC["ipc_channels"]
    end
    
    subgraph "Security_Boundaries"
        CONTEXTISOLATION["context_isolation_enabled"]
        NODEINTEGRATION["node_integration_disabled"]
        CSP["content_security_policy"]
        WEBSECURITY["web_security_enabled"]
    end
    
    subgraph "Native_Integration"
        SYSTEMMENU["system_menu_bar"]
        NOTIFICATIONS["native_notifications"]
        FILEASSOC["file_associations"]
        TRAY["system_tray"]
    end
    
    MAIN --> RENDERER
    RENDERER --> PRELOAD
    PRELOAD --> IPC
    
    MAIN --> CONTEXTISOLATION
    RENDERER --> NODEINTEGRATION
    RENDERER --> CSP
    RENDERER --> WEBSECURITY
    
    MAIN --> SYSTEMMENU
    MAIN --> NOTIFICATIONS
    MAIN --> FILEASSOC
    MAIN --> TRAY
```
Sources: [categories/01-core-development/electron-pro.md:19-22](), [categories/01-core-development/electron-pro.md:29-34](), [categories/01-core-development/electron-pro.md:49-57]()

### Performance and Security Standards
| Metric | Target | Implementation |
|--------|--------|----------------|
| Startup Time | < 3 seconds [categories/01-core-development/electron-pro.md:79]() | Lazy loading, resource optimization |
| Memory Usage | < 200MB idle [categories/01-core-development/electron-pro.md:80]() | Process isolation, memory cleanup |
| App Size | < 100MB installer [categories/01-core-development/electron-pro.md:26]() | Asset optimization, build caching |
| Security | Context isolation mandatory [categories/01-core-development/electron-pro.md:29]() | Preload script API, IPC validation |

## Microservices Architect Agent

The `microservices-architect` agent designs distributed system architectures using Kubernetes, service mesh technologies, and cloud-native patterns [categories/01-core-development/microservices-architect.md:2-8]().

### Service Architecture Patterns
```mermaid
graph TB
    subgraph "microservices_patterns"
        BOUNDARIES["service_boundaries"]
        COMMUNICATION["communication_patterns"]
        RESILIENCE["resilience_strategies"]
        MESH["service_mesh_config"]
    end
    
    subgraph "Communication_Types"
        SYNC["rest_grpc_sync"]
        ASYNC["kafka_async_messaging"]
        EVENTS["event_sourcing"]
        SAGAS["saga_orchestration"]
    end
    
    subgraph "Resilience_Patterns"
        CIRCUIT["circuit_breaker"]
        RETRY["retry_with_backoff"]
        TIMEOUT["timeout_config"]
        BULKHEAD["bulkhead_isolation"]
    end
    
    BOUNDARIES --> COMMUNICATION
    COMMUNICATION --> RESILIENCE
    RESILIENCE --> MESH
    
    COMMUNICATION --> SYNC
    COMMUNICATION --> ASYNC
    COMMUNICATION --> EVENTS
    COMMUNICATION --> SAGAS
    
    RESILIENCE --> CIRCUIT
    RESILIENCE --> RETRY
    RESILIENCE --> TIMEOUT
    RESILIENCE --> BULKHEAD
```
Sources: [categories/01-core-development/microservices-architect.md:19-26](), [categories/01-core-development/microservices-architect.md:39-47](), [categories/01-core-development/microservices-architect.md:49-57]()

## GraphQL Architect Agent

The `graphql-architect` agent designs federated GraphQL schemas with Apollo Federation 2.5+, focusing on type safety and query optimization [categories/01-core-development/graphql-architect.md:2-8]().

### Federation Architecture Implementation
```mermaid
graph TB
    subgraph "graphql_federation"
        SUBGRAPHS["subgraph_schemas"]
        ENTITIES["entity_definitions"]
        GATEWAY["federation_gateway"]
        COMPOSITION["schema_composition"]
    end
    
    subgraph "Query_Optimization"
        COMPLEXITY["query_complexity_analysis"]
        BATCHLOAD["dataloader_batching"]
        PERSISTED["persisted_queries"]
        CACHING["field_level_caching"]
    end
    
    SUBGRAPHS --> ENTITIES
    ENTITIES --> GATEWAY
    GATEWAY --> COMPOSITION
    
    GATEWAY --> COMPLEXITY
    ENTITIES --> BATCHLOAD
    CACHING --> PERSISTED
```
Sources: [categories/01-core-development/graphql-architect.md:39-47](), [categories/01-core-development/graphql-architect.md:49-57]()

## WebSocket Engineer Agent

The `websocket-engineer` agent implements scalable real-time communication systems supporting millions of concurrent connections with sub-10ms latency [categories/01-core-development/websocket-engineer.md:2-8]().

### Performance Characteristics
The agent achieves production-grade real-time performance:
- **Latency**: Sub-10ms p99 message delivery [categories/01-core-development/websocket-engineer.md:76]()
- **Throughput**: 100K+ messages per second [categories/01-core-development/websocket-engineer.md:77]()
- **Concurrency**: 50K+ connections per node [categories/01-core-development/websocket-engineer.md:98]()
- **Scaling**: Redis pub/sub for horizontal scaling [categories/01-core-development/websocket-engineer.md:98]()

Sources: [categories/01-core-development/websocket-engineer.md:72-81](), [categories/01-core-development/websocket-engineer.md:98-99]()

## WordPress Master Agent

The `wordpress-master` agent handles enterprise-scale WordPress implementations, theme/plugin development, and performance optimization [categories/08-business-product/wordpress-master.md:2-3]().

### Architecture & Performance
| Focus Area | Implementation Strategy |
|------------|-------------------------|
| Core | PHP 8.x optimization, WP_Query mastery [categories/08-business-product/wordpress-master.md:27-31]() |
| Performance | Redis object caching, CDN implementation, Database query tuning [categories/08-business-product/wordpress-master.md:67-71]() |
| Security | Nonce implementation, SQLi prevention, XSS protection [categories/08-business-product/wordpress-master.md:76-84]() |
| Modern WP | Gutenberg custom blocks, Headless REST/GraphQL APIs [categories/08-business-product/wordpress-master.md:57-65](), [categories/08-business-product/wordpress-master.md:106-114]() |

Sources: [categories/08-business-product/wordpress-master.md:26-35](), [categories/08-business-product/wordpress-master.md:66-75](), [categories/08-business-product/wordpress-master.md:106-115]()

---

