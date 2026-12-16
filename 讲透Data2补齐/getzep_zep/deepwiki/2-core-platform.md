<!-- source: DeepWiki mcp.deepwiki.com · repo getzep/zep · page 2 Core Platform · fetched 2026-11-22 -->

# Core Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/zep-logo-icon-gradient-rgb.svg](assets/zep-logo-icon-gradient-rgb.svg)

</details>



## Purpose and Scope

This document describes the fundamental architecture of the Zep platform, including the Zep Cloud service, core APIs, and the underlying Graphiti temporal knowledge graph framework. It covers the platform's architecture, data flow, and how components interact to provide memory capabilities for AI agents.

For detailed information about the temporal knowledge graph and its reasoning capabilities, see [Temporal Knowledge Graph](#2.1). For specific memory patterns and usage, see [Memory Systems](#2.2). For SDK implementation details, see [Client SDKs](#3).

---

## Zep Cloud Platform Overview

Zep Cloud is a managed memory platform for AI agents that learns from user interactions and business data. It maintains a temporal knowledge graph to provide AI assistants with personalized, accurate, and up-to-date information through continuous learning.

**Key Characteristics:**
- **Managed Service**: Low latency, scalability, and high availability
- **Temporal Knowledge Graph**: Built on the Graphiti framework
- **Intelligent Integration**: Automatically updates context as new information arrives
- **Data Provenance**: Maintains contextual information about facts and state changes
- **Multi-tenant**: Supports user-specific and shared organizational knowledge

**Sources:** [README.md:23-33](), [README.md:36-40]()

---

## Core Architecture

The Zep platform consists of multiple architectural layers that work together to provide memory capabilities:

### Platform Architecture Diagram

```mermaid
graph TB
    subgraph "Client Layer"
        PY["Python SDK<br/>pip install zep-cloud"]
        TS["TypeScript SDK<br/>npm install @getzep/zep-cloud"]
        GO["Go SDK<br/>go get github.com/getzep/zep-go/v2"]
    end
    
    subgraph "API Layer"
        ThreadAPI["Thread API<br/>Conversation Storage"]
        GraphAPI["Graph API<br/>Knowledge Graph Operations"]
        UserAPI["User API<br/>Identity & Context Management"]
    end
    
    subgraph "Processing Layer"
        Integration["Knowledge Graph Integration<br/>Message Processing"]
        Classification["Dialog Classification<br/>Structured Data Extraction"]
        Reasoning["Temporal Reasoning<br/>State Change Detection"]
    end
    
    subgraph "Storage Layer"
        KG["Temporal Knowledge Graph<br/>Graphiti Framework"]
        Facts["Facts with Temporal Validity<br/>valid_at / invalid_at"]
        Episodes["Episodes<br/>Event Sequences"]
        Entities["Entities<br/>Nodes with Attributes"]
    end
    
    PY --> ThreadAPI
    PY --> GraphAPI
    PY --> UserAPI
    
    TS --> ThreadAPI
    TS --> GraphAPI
    TS --> UserAPI
    
    GO --> ThreadAPI
    GO --> GraphAPI
    GO --> UserAPI
    
    ThreadAPI --> Integration
    GraphAPI --> Integration
    UserAPI --> Integration
    
    Integration --> Classification
    Integration --> Reasoning
    
    Classification --> KG
    Reasoning --> KG
    
    KG --> Facts
    KG --> Episodes
    KG --> Entities
```

**Sources:** [README.md:42-47](), [README.md:139-145]()

---

## Core APIs

Zep Cloud exposes three primary APIs for interacting with the platform. Each API serves a distinct purpose in the memory management workflow.

| API | Purpose | Key Operations | Data Model |
|-----|---------|----------------|------------|
| **Thread API** | Manages conversation history and message sequences | Add messages, retrieve history, search conversations | Messages organized in threads |
| **Graph API** | Operates on the temporal knowledge graph | Add data, search knowledge, query relationships | Entities, facts, episodes with temporal validity |
| **User API** | Manages user identity and retrieves context | Create users, get user context, manage sessions | User profiles with metadata |

### API Interaction Patterns

```mermaid
graph LR
    subgraph "Add Data Flow"
        Client1["Client Application"]
        AddMsg["Thread API<br/>Add Message"]
        AddData["Graph API<br/>Add Data"]
        Process["Integration Processing"]
        Store["Knowledge Graph Storage"]
        
        Client1 --> AddMsg
        Client1 --> AddData
        AddMsg --> Process
        AddData --> Process
        Process --> Store
    end
    
    subgraph "Retrieve Data Flow"
        Client2["Client Application"]
        GetContext["User API<br/>Get Context"]
        SearchGraph["Graph API<br/>Search"]
        SearchThread["Thread API<br/>Search"]
        KGQuery["Knowledge Graph Query"]
        Response["Context Response"]
        
        Client2 --> GetContext
        Client2 --> SearchGraph
        Client2 --> SearchThread
        GetContext --> KGQuery
        SearchGraph --> KGQuery
        SearchThread --> KGQuery
        KGQuery --> Response
        Response --> Client2
    end
```

**Sources:** [README.md:27-32]()

---

## Temporal Knowledge Graph Foundation

The Zep platform is powered by [Graphiti](https://github.com/getzep/graphiti), an open-source temporal knowledge graph framework designed to handle changing relationships and maintain historical context.

### Key Features

**Temporal Validity:**
- Each fact includes `valid_at` and `invalid_at` timestamp fields
- Enables tracking of state changes over time
- Supports reasoning about historical context and current state

**Autonomous Graph Building:**
- Automatically constructs knowledge graphs from unstructured data
- Reasons about state changes during integration
- Updates existing entities and facts as new information arrives

**Data Provenance:**
- Maintains contextual information about where facts originated
- Tracks the evolution of knowledge over time
- Links facts to source episodes and events

For detailed information about temporal reasoning, fact validity windows, and state change detection, see [Temporal Knowledge Graph](#2.1).

**Sources:** [README.md:139-145]()

---

## Workflow: How Data Flows Through the Platform

The Zep platform follows a three-stage workflow for memory management:

### Stage 1: Data Ingestion

```mermaid
graph TD
    Start["User Interaction or<br/>Agent Event"]
    
    subgraph "Add to Zep"
        Chat["Chat Messages<br/>Thread API"]
        Artifact["Data Artifacts<br/>Graph API"]
        Metadata["User Metadata<br/>User API"]
    end
    
    Validate["Message Validation"]
    Queue["Processing Queue"]
    
    Start --> Chat
    Start --> Artifact
    Start --> Metadata
    
    Chat --> Validate
    Artifact --> Validate
    Metadata --> Validate
    
    Validate --> Queue
```

**Description:** Applications add chat messages via the Thread API or structured data via the Graph API during each user interaction. The User API manages identity and session metadata.

### Stage 2: Integration and Processing

```mermaid
graph TD
    Queue["Processing Queue"]
    
    subgraph "Knowledge Integration"
        Extract["Entity & Fact<br/>Extraction"]
        Classify["Dialog Classification"]
        Resolve["Entity Resolution"]
        Temporal["Temporal Reasoning<br/>State Change Detection"]
    end
    
    subgraph "Graph Operations"
        Update["Update Existing<br/>Entities/Facts"]
        Create["Create New<br/>Entities/Facts"]
        Invalidate["Invalidate Old Facts<br/>Set invalid_at"]
    end
    
    Queue --> Extract
    Extract --> Classify
    Classify --> Resolve
    Resolve --> Temporal
    
    Temporal --> Update
    Temporal --> Create
    Temporal --> Invalidate
```

**Description:** Zep intelligently integrates new information into the user's knowledge graph. It extracts entities and facts, classifies dialog intent, resolves entities to existing nodes, and reasons about state changes. Existing facts may be updated or invalidated, and new facts are created with appropriate temporal validity.

### Stage 3: Context Retrieval

```mermaid
graph TD
    Request["Client Request<br/>Get Context or Search"]
    
    subgraph "Query Processing"
        Parse["Parse Query Intent"]
        Search["Graph Search<br/>Vector + Semantic"]
        Filter["Temporal Filtering<br/>valid_at constraints"]
        Rank["Relevance Ranking"]
    end
    
    subgraph "Context Assembly"
        Facts["Retrieve Relevant Facts"]
        History["Include Conversation History"]
        Summary["Generate Summaries"]
    end
    
    Response["Context Response"]
    
    Request --> Parse
    Parse --> Search
    Search --> Filter
    Filter --> Rank
    
    Rank --> Facts
    Facts --> History
    History --> Summary
    
    Summary --> Response
```

**Description:** For subsequent interactions, clients retrieve relevant facts from Zep. The platform searches the knowledge graph using vector and semantic search, filters by temporal validity, ranks results by relevance, and assembles a comprehensive context including facts, conversation history, and summaries.

**Sources:** [README.md:27-33]()

---

## Platform Workflow Summary

| Stage | Input | Processing | Output | APIs Used |
|-------|-------|------------|--------|-----------|
| **1. Ingestion** | Chat messages, data artifacts, user metadata | Validation, queuing | Messages stored in threads | Thread API, Graph API, User API |
| **2. Integration** | Raw messages and data | Entity extraction, classification, temporal reasoning, graph update | Updated knowledge graph with temporal facts | Internal processing |
| **3. Retrieval** | Search queries, context requests | Graph search, temporal filtering, relevance ranking | Personalized context with relevant facts | User API, Graph API, Thread API |

---

## Client SDKs

Zep provides comprehensive SDKs for multiple programming languages, each implementing the same core API surface:

| Language | Package | Installation | Repository |
|----------|---------|--------------|------------|
| **Python** | `zep-cloud` | `pip install zep-cloud` | PyPI |
| **TypeScript/JavaScript** | `@getzep/zep-cloud` | `npm install @getzep/zep-cloud` | npm |
| **Go** | `github.com/getzep/zep-go/v2` | `go get github.com/getzep/zep-go/v2` | GitHub |

All SDKs provide access to the Thread API, Graph API, and User API with language-idiomatic interfaces. For detailed SDK documentation and usage examples, see [Client SDKs](#3).

**Sources:** [README.md:42-47]()

---

## Development Setup

The Zep repository uses [UV](https://github.com/astral-sh/uv) for Python package management with workspace features.

### Prerequisites

- Python 3.13+
- UV package manager

### Workspace Structure

The repository is configured as a UV workspace containing multiple packages:

| Component | Location | Purpose |
|-----------|----------|---------|
| Main package | Root directory | Core Zep functionality |
| Integration packages | `integration/*/` | Framework-specific integrations |
| Examples | `examples/` | Sample applications and quickstarts |
| Legacy code | `legacy/` | Deprecated Community Edition |

### Common Commands

```bash
# Sync the workspace
uv sync

# Activate virtual environment (Unix/macOS)
source .venv/bin/activate

# Add dependency to main package
uv add <package>

# Add dependency to specific integration
uv add --project integration/autogen <package>

# Run tests for specific integration
uv run --project integration/autogen pytest

# Build packages
uv build
```

**Sources:** [README.md:70-128]()

---

## Platform Configuration

The Zep Cloud platform requires minimal configuration for client applications:

1. **API Key**: Obtained from the Zep Cloud dashboard at [www.getzep.com](https://www.getzep.com/)
2. **SDK Installation**: Install the appropriate SDK for your language
3. **Client Initialization**: Initialize the client with your API key

All complex configuration (model selection, processing pipelines, graph optimization) is managed by the Zep Cloud service.

**Sources:** [README.md:36-40](), [README.md:49-53]()

---

