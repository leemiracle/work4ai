<!-- source: DeepWiki mcp.deepwiki.com · repo getzep/zep · page 3 Client SDKs · fetched 2026-11-18 -->

# Client SDKs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/zep-logo-icon-gradient-rgb.svg](assets/zep-logo-icon-gradient-rgb.svg)

</details>



## Purpose and Scope

This page documents the client Software Development Kits (SDKs) that provide programmatic access to Zep Cloud services. The SDKs abstract the underlying HTTP API calls and provide idiomatic interfaces for Python, TypeScript/JavaScript, and Go developers.

For information about how these SDKs are used within specific AI framework integrations, see [AI Framework Integrations](#4). For details about the Zep Cloud platform architecture, see [Core Platform](#2).

## Overview

Zep provides three official client SDKs that enable applications to interact with Zep Cloud's memory services. These SDKs implement client libraries for the Thread API (conversation history), Graph API (knowledge graphs), and User API (identity management). All SDKs are distributed as standalone packages separate from this repository.

Sources: [README.md:41-48]()

## Available SDKs

### SDK Packages

| SDK | Package Name | Installation Command | Language Version |
|-----|-------------|---------------------|-----------------|
| Python | `zep-cloud` | `pip install zep-cloud` | Python 3.10+ |
| TypeScript/JavaScript | `@getzep/zep-cloud` | `npm install @getzep/zep-cloud` | Node.js / Browser |
| Go | `github.com/getzep/zep-go/v2` | `go get github.com/getzep/zep-go/v2` | Go 1.19+ |

Each SDK provides equivalent functionality with language-specific idioms and patterns.

Sources: [README.md:41-48]()

## SDK Architecture

```mermaid
graph TB
    subgraph "Client Applications"
        APP1["Python Application"]
        APP2["TypeScript/JS Application"]
        APP3["Go Application"]
    end
    
    subgraph "Zep Cloud SDKs"
        PY["zep-cloud<br/>(Python SDK)"]
        TS["@getzep/zep-cloud<br/>(TypeScript SDK)"]
        GO["github.com/getzep/zep-go/v2<br/>(Go SDK)"]
    end
    
    subgraph "HTTP API Layer"
        HTTP["HTTPS/REST API"]
    end
    
    subgraph "Zep Cloud Services"
        THREAD["Thread Service<br/>Conversation Storage"]
        GRAPH["Graph Service<br/>Knowledge Graph"]
        USER["User Service<br/>Identity Management"]
        GRAPHITI["Graphiti<br/>Temporal KG Engine"]
    end
    
    APP1 --> PY
    APP2 --> TS
    APP3 --> GO
    
    PY --> HTTP
    TS --> HTTP
    GO --> HTTP
    
    HTTP --> THREAD
    HTTP --> GRAPH
    HTTP --> USER
    
    THREAD --> GRAPHITI
    GRAPH --> GRAPHITI
    
    style PY fill:#e1f5ff
    style TS fill:#e1f5ff
    style GO fill:#e1f5ff
    style GRAPHITI fill:#f0e1ff
```

**SDK Architecture Diagram**: This diagram shows how client SDKs provide language-specific interfaces to Zep Cloud services through a unified HTTP API layer, which connects to the Thread, Graph, and User services backed by the Graphiti temporal knowledge graph.

Sources: [README.md:41-48]()

## Core API Categories

The SDKs provide access to three primary API categories:

### Thread API

The Thread API manages conversation history and message storage. Threads represent sequential conversations or dialog sessions with users.

**Key Operations:**
- Create and manage conversation threads
- Add messages to threads
- Retrieve conversation history
- Search across thread messages

### Graph API

The Graph API manages the temporal knowledge graph, including entities, relationships, and episodes.

**Key Operations:**
- Create and query knowledge graphs
- Add facts and relationships
- Search graph data by relevance
- Manage custom ontologies
- Query temporal state changes

### User API

The User API manages user identities, metadata, and user-specific configurations.

**Key Operations:**
- Create and update user profiles
- Store user metadata
- Associate threads and graphs with users
- Retrieve user-specific data

Sources: [README.md:23-33]()

## SDK Usage Flow

```mermaid
graph LR
    subgraph "Application Layer"
        APP["Client Application"]
        CONFIG["API Key Configuration"]
    end
    
    subgraph "SDK Client"
        CLIENT["Zep Client Instance"]
        THREAD_CLIENT["Thread Client"]
        GRAPH_CLIENT["Graph Client"]
        USER_CLIENT["User Client"]
    end
    
    subgraph "Data Operations"
        ADD_MSG["Add Message"]
        QUERY["Query Knowledge"]
        GET_CONTEXT["Get Context"]
    end
    
    subgraph "Zep Cloud"
        API["Zep Cloud API"]
        STORAGE["Data Storage"]
        KG["Knowledge Graph<br/>Processing"]
    end
    
    APP --> CONFIG
    CONFIG --> CLIENT
    CLIENT --> THREAD_CLIENT
    CLIENT --> GRAPH_CLIENT
    CLIENT --> USER_CLIENT
    
    THREAD_CLIENT --> ADD_MSG
    GRAPH_CLIENT --> QUERY
    THREAD_CLIENT --> GET_CONTEXT
    GRAPH_CLIENT --> GET_CONTEXT
    
    ADD_MSG --> API
    QUERY --> API
    GET_CONTEXT --> API
    
    API --> STORAGE
    API --> KG
    KG --> STORAGE
```

**SDK Usage Flow Diagram**: This diagram illustrates a typical SDK usage pattern where an application initializes a client with API credentials, uses specialized client instances for different services, performs data operations, and interacts with Zep Cloud's storage and knowledge graph processing.

Sources: [README.md:27-33]()

## SDK Client Structure

While the actual SDK source code is maintained in separate repositories, the general client structure follows this pattern:

```mermaid
graph TB
    subgraph "SDK Client Classes"
        ZEP["ZepClient"]
        THREAD["ThreadClient"]
        GRAPH["GraphClient"]
        USER["UserClient"]
        SESSION["SessionClient"]
    end
    
    subgraph "Data Models"
        MSG["Message"]
        THREAD_DATA["Thread"]
        GRAPH_DATA["Graph"]
        USER_DATA["User"]
        FACT["Fact"]
        ENTITY["Entity"]
        EPISODE["Episode"]
    end
    
    subgraph "Configuration"
        AUTH["Authentication"]
        ENV["Environment Config"]
        RETRY["Retry Policy"]
    end
    
    AUTH --> ZEP
    ENV --> ZEP
    RETRY --> ZEP
    
    ZEP --> THREAD
    ZEP --> GRAPH
    ZEP --> USER
    ZEP --> SESSION
    
    THREAD --> MSG
    THREAD --> THREAD_DATA
    GRAPH --> GRAPH_DATA
    GRAPH --> FACT
    GRAPH --> ENTITY
    GRAPH --> EPISODE
    USER --> USER_DATA
```

**SDK Client Structure Diagram**: This diagram shows the typical organization of SDK client classes, where a main `ZepClient` provides access to specialized clients (`ThreadClient`, `GraphClient`, `UserClient`) that operate on domain-specific data models, with configuration managed through authentication, environment settings, and retry policies.

Sources: [README.md:41-48]()

## Installation and Setup

### Python SDK

```bash
pip install zep-cloud
```

The Python SDK is the primary SDK used throughout the integration packages in this repository.

**Minimum Requirements:**
- Python 3.10 or higher
- API key from Zep Cloud account

### TypeScript/JavaScript SDK

```bash
npm install @getzep/zep-cloud
```

The TypeScript/JavaScript SDK supports both Node.js server applications and browser-based clients.

**Minimum Requirements:**
- Node.js 16+ (for server-side)
- Modern browser with ES6 support (for client-side)
- API key from Zep Cloud account

### Go SDK

```bash
go get github.com/getzep/zep-go/v2
```

The Go SDK provides idiomatic Go interfaces for Zep Cloud services.

**Minimum Requirements:**
- Go 1.19 or higher
- API key from Zep Cloud account

Sources: [README.md:41-48]()

## Usage in Integration Packages

The Python SDK (`zep-cloud`) is extensively used by the integration packages in this repository:

### AutoGen Integration

The `zep-autogen` package uses the Python SDK to implement `ZepUserMemory` and `ZepGraphMemory` classes that conform to AutoGen's memory interface. See [AutoGen Integration](#4.1) for details.

### CrewAI Integration

The `zep-crewai` package uses the Python SDK to implement `ZepUserStorage` and `ZepGraphStorage` classes that conform to CrewAI's storage interface. See [CrewAI Integration](#4.2) for details.

### LiveKit Integration

The `zep-livekit` package uses the Python SDK to implement voice agent memory capabilities with `ZepUserAgent` and `ZepGraphAgent`. See [LiveKit Voice Agents](#4.3) for details.

### Example Applications

The example applications in this repository demonstrate direct usage of the Python SDK for various use cases. See [Examples and Quickstarts](#5) for details.

Sources: [README.md:59-69](), [README.md:109-110]()

## Integration Architecture

```mermaid
graph TB
    subgraph "Integration Packages"
        AUTOGEN["zep-autogen<br/>ZepUserMemory<br/>ZepGraphMemory"]
        CREWAI["zep-crewai<br/>ZepUserStorage<br/>ZepGraphStorage"]
        LIVEKIT["zep-livekit<br/>ZepUserAgent<br/>ZepGraphAgent"]
    end
    
    subgraph "Python SDK"
        ZEP_SDK["zep-cloud"]
        SDK_THREAD["Thread API Client"]
        SDK_GRAPH["Graph API Client"]
        SDK_USER["User API Client"]
    end
    
    subgraph "Examples"
        SIMPLE["simple.py"]
        ADVANCED["advanced.py"]
        STREAMLIT["Agent Memory Demo"]
    end
    
    AUTOGEN --> ZEP_SDK
    CREWAI --> ZEP_SDK
    LIVEKIT --> ZEP_SDK
    SIMPLE --> ZEP_SDK
    ADVANCED --> ZEP_SDK
    STREAMLIT --> ZEP_SDK
    
    ZEP_SDK --> SDK_THREAD
    ZEP_SDK --> SDK_GRAPH
    ZEP_SDK --> SDK_USER
    
    SDK_THREAD --> API["Zep Cloud API"]
    SDK_GRAPH --> API
    SDK_USER --> API
```

**Integration Architecture Diagram**: This diagram shows how integration packages and example applications depend on the `zep-cloud` Python SDK, which provides unified access to Thread, Graph, and User API clients that communicate with Zep Cloud services.

Sources: [README.md:59-69](), [README.md:109-110]()

## Authentication and Configuration

All SDKs require authentication using an API key obtained from a Zep Cloud account:

### Obtaining API Keys

1. Sign up for Zep Cloud at [www.getzep.com](https://www.getzep.com/)
2. Navigate to the API Keys section in the dashboard
3. Generate a new API key
4. Store the API key securely (environment variables recommended)

### Configuration Patterns

While specific implementation varies by SDK, the general pattern involves:

1. **Environment Variables**: Store API key in `ZEP_API_KEY` environment variable
2. **Direct Configuration**: Pass API key during client initialization
3. **Configuration Files**: Load from application configuration (less common)

Sources: [README.md:37-40]()

## SDK Documentation

For comprehensive SDK documentation, including:
- API reference
- Method signatures
- Data models
- Error handling
- Rate limiting
- Best practices

Visit the official documentation at [help.getzep.com](https://help.getzep.com).

For community support and questions, join the Discord community at [discord.gg/W8Kw6bsgXQ](https://discord.gg/W8Kw6bsgXQ).

Sources: [README.md:49-54]()

## Relationship to Development Workflow

The SDKs are distributed as versioned packages separate from this repository. When developing integration packages:

1. Integration packages declare SDK dependencies in their `pyproject.toml` files
2. The UV workspace manages SDK versions across all integration packages
3. CI/CD workflows test against specified SDK versions
4. SDK updates may require integration package updates

For details on the development workflow, see [Integration Package Development](#7.2) and [CI/CD Workflows](#7.3).

Sources: [README.md:72-102](), [README.md:120-129]()

---

