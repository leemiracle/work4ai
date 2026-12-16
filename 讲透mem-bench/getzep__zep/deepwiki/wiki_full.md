# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/zep-logo-icon-gradient-rgb.svg](assets/zep-logo-icon-gradient-rgb.svg)

</details>



## Purpose and Scope

This document provides a high-level introduction to the Zep repository at https://github.com/getzep/zep. It explains what Zep is, describes the repository structure, and maps the major components to their locations in the codebase. 

This page covers the overall architecture and organization. For detailed information about specific components:
- Core platform concepts: see [Core Platform](#2)
- SDK usage: see [Client SDKs](#3)
- Specific integrations: see [AI Framework Integrations](#4)
- Development and contribution: see [Development Guide](#7)

**Sources:** [README.md:1-155]()

---

## What is Zep?

Zep is a memory platform for AI agents that learns from user interactions and business data. It provides AI assistants with personalized, accurate, and up-to-date information by building and maintaining a temporal knowledge graph.

### Core Concept

The fundamental workflow with Zep involves three steps:

1. **Ingest**: Add chat messages or data artifacts during user interactions or agent events
2. **Process**: Zep intelligently integrates information into the user's Knowledge Graph, updating existing context as needed
3. **Retrieve**: Query relevant facts for subsequent interactions or events

The temporal Knowledge Graph maintains contextual information about facts, enabling reasoning about state changes and providing data provenance insights. Each fact includes `valid_at` and `invalid_at` dates, allowing agents to track changes in user preferences, traits, or environment over time.

### Zep Cloud Service

Zep is offered as a managed cloud service at [www.getzep.com](https://www.getzep.com/), providing low latency, scalability, and high availability. The cloud service includes additional features such as dialog classification and structured data extraction.

**Sources:** [README.md:23-34](), [README.md:37-40]()

---

## Repository Contents

This repository serves as the central hub for Zep's open-source components, integrations, examples, and development tools. It is organized as a Python UV workspace containing multiple packages and projects.

### What's Included

| Component Type | Description | Location |
|----------------|-------------|----------|
| **AI Framework Integrations** | Production-ready packages for AutoGen, CrewAI, and LiveKit | `integration/autogen/`, `integration/crewai/`, `integration/livekit/` |
| **Example Applications** | Quickstarts and demonstration projects | `examples/python/`, `examples/quickstart_dashboard/` |
| **Evaluation Tools** | Harness for testing memory retrieval quality | `zep-eval-harness/` |
| **CI/CD Workflows** | Automated testing and release pipelines | `.github/workflows/` |
| **Documentation** | Contributing guidelines and development docs | `CONTRIBUTING.md`, `INTEGRATION_DEVELOPMENT.md` |
| **Legacy Code** | Deprecated Community Edition (no longer supported) | `legacy/` |

**Note**: Zep Community Edition has been deprecated and moved to the `legacy/` folder. Current development focuses on Zep Cloud and the integrations/examples in this repository.

**Sources:** [README.md:55-69](), [README.md:148-154]()

---

## Core Architecture

The following diagram illustrates the major components in this repository and how they relate to Zep Cloud:

```mermaid
graph TB
    subgraph ZepCloud["Zep Cloud Platform"]
        GraphitiCore["Graphiti Framework<br/>(github.com/getzep/graphiti)"]
        ThreadAPI["Thread API"]
        GraphAPI["Graph API"]
        UserAPI["User API"]
    end
    
    subgraph SDKs["Client SDKs (External Repos)"]
        PythonSDK["zep-cloud<br/>(pip install)"]
        TSSDK["@getzep/zep-cloud<br/>(npm install)"]
        GoSDK["github.com/getzep/zep-go/v2<br/>(go get)"]
    end
    
    subgraph IntegrationPackages["Integration Packages (This Repo)"]
        AutoGenPkg["integration/autogen/<br/>zep-autogen package"]
        CrewAIPkg["integration/crewai/<br/>zep-crewai package"]
        LiveKitPkg["integration/livekit/<br/>zep-livekit package"]
    end
    
    subgraph Examples["Examples & Tools (This Repo)"]
        PyExamples["examples/python/<br/>simple.py, advanced.py"]
        QuickstartDash["examples/quickstart_dashboard/<br/>Real estate demo"]
        EvalHarness["zep-eval-harness/<br/>Quality testing"]
    end
    
    subgraph CICD["CI/CD (This Repo)"]
        TestWorkflow[".github/workflows/<br/>test-integrations.yml"]
        ReleaseWorkflow[".github/workflows/<br/>release-integrations.yml"]
    end
    
    GraphitiCore --> ThreadAPI
    GraphitiCore --> GraphAPI
    
    ThreadAPI --> PythonSDK
    GraphAPI --> PythonSDK
    UserAPI --> PythonSDK
    
    ThreadAPI --> TSSDK
    GraphAPI --> TSSDK
    UserAPI --> TSSDK
    
    ThreadAPI --> GoSDK
    GraphAPI --> GoSDK
    UserAPI --> GoSDK
    
    PythonSDK --> AutoGenPkg
    PythonSDK --> CrewAIPkg
    PythonSDK --> LiveKitPkg
    PythonSDK --> PyExamples
    PythonSDK --> QuickstartDash
    PythonSDK --> EvalHarness
    
    TestWorkflow --> AutoGenPkg
    TestWorkflow --> CrewAIPkg
    TestWorkflow --> LiveKitPkg
    
    ReleaseWorkflow --> AutoGenPkg
    ReleaseWorkflow --> CrewAIPkg
    ReleaseWorkflow --> LiveKitPkg
```

**Diagram: Repository Architecture and Zep Cloud Integration**

This diagram shows how components in this repository interact with the Zep Cloud platform:

- **Zep Cloud Platform**: The managed service powered by the Graphiti temporal knowledge graph framework (maintained in a separate repository)
- **Client SDKs**: Official language-specific SDKs (also in separate repositories) that provide programmatic access to Zep's APIs
- **Integration Packages**: Framework-specific packages in this repository that implement native interfaces (e.g., AutoGen's `Memory` interface)
- **Examples & Tools**: Demonstration applications and quality assurance tools in this repository
- **CI/CD**: Automated workflows that test and publish integration packages to PyPI

**Sources:** [README.md:42-47](), [README.md:104-118](), [README.md:139-145]()

---

## Memory Architecture Patterns

Zep supports multiple memory patterns for different use cases:

```mermaid
graph LR
    subgraph UserMemory["User-Specific Memory"]
        UserThreads["User Threads<br/>Conversation history"]
        UserGraphs["User Graphs<br/>Personal knowledge"]
    end
    
    subgraph SharedMemory["Shared Memory"]
        GenericGraphs["Generic Graphs<br/>Organizational knowledge"]
        CustomOntology["Custom Ontologies<br/>Domain schemas"]
    end
    
    subgraph TemporalKG["Temporal Knowledge Graph"]
        Entities["Entities/Nodes<br/>with attributes"]
        Facts["Facts/Edges<br/>with valid_at/invalid_at"]
        Episodes["Episodes<br/>Event sequences"]
    end
    
    UserThreads --> TemporalKG
    UserGraphs --> TemporalKG
    GenericGraphs --> TemporalKG
    CustomOntology --> TemporalKG
    
    TemporalKG --> Entities
    TemporalKG --> Facts
    TemporalKG --> Episodes
```

**Diagram: Memory Architecture Patterns**

| Memory Type | Description | Use Case | API |
|-------------|-------------|----------|-----|
| **User Threads** | Conversation history for specific users | Chat applications, support agents | Thread API |
| **User Graphs** | Personal knowledge graphs per user | Personalized AI assistants | Graph API |
| **Generic Graphs** | Shared organizational knowledge | Team-wide AI agents, knowledge bases | Graph API |
| **Custom Ontologies** | Domain-specific schemas | Specialized applications (real estate, healthcare) | Graph API |

All memory patterns feed into Zep's Temporal Knowledge Graph, which maintains entities, facts with temporal validity, and episodic sequences.

**Sources:** [README.md:25-33](), [README.md:139-145]()

---

## Integration Packages Structure

The repository contains three production-ready integration packages, each following a standard structure:

```mermaid
graph TB
    subgraph AutoGen["integration/autogen/"]
        AutoGenSrc["src/zep_autogen/<br/>ZepUserMemory<br/>ZepGraphMemory"]
        AutoGenTests["tests/<br/>test_*.py"]
        AutoGenPyproject["pyproject.toml"]
    end
    
    subgraph CrewAI["integration/crewai/"]
        CrewAISrc["src/zep_crewai/<br/>ZepUserStorage<br/>ZepGraphStorage"]
        CrewAITools["src/zep_crewai/tools/<br/>create_search_tool()<br/>create_add_data_tool()"]
        CrewAITests["tests/<br/>test_*.py"]
        CrewAIPyproject["pyproject.toml"]
    end
    
    subgraph LiveKit["integration/livekit/"]
        LiveKitSrc["src/zep_livekit/<br/>ZepUserAgent<br/>ZepGraphAgent"]
        LiveKitTests["tests/<br/>test_*.py"]
        LiveKitPyproject["pyproject.toml"]
    end
    
    subgraph PyPI["PyPI Distribution"]
        PyPIAutoGen["zep-autogen"]
        PyPICrewAI["zep-crewai"]
        PyPILiveKit["zep-livekit"]
    end
    
    AutoGenSrc --> PyPIAutoGen
    CrewAISrc --> PyPICrewAI
    CrewAITools --> PyPICrewAI
    LiveKitSrc --> PyPILiveKit
```

**Diagram: Integration Package Structure and Distribution**

Each integration package:
- Resides in `integration/{framework}/` directory
- Contains `src/{package_name}/` for source code
- Includes `tests/` for pytest-based testing
- Has `pyproject.toml` for UV package configuration
- Gets published to PyPI as `zep-{framework}`

The packages implement framework-native interfaces to provide seamless integration with AutoGen, CrewAI, and LiveKit.

**Sources:** [README.md:104-128]()

---

## Development Infrastructure

### UV Workspace

The repository uses [UV](https://github.com/astral-sh/uv) for Python package management with workspace features, enabling coordinated development of multiple packages:

| Command | Purpose |
|---------|---------|
| `uv sync` | Install all workspace dependencies |
| `uv add <package>` | Add dependency to root package |
| `uv add --project integration/autogen <package>` | Add dependency to specific integration |
| `uv run --project integration/autogen pytest` | Run tests for specific integration |
| `uv build` | Build all packages in workspace |

**Prerequisites**: Python 3.13+ and UV package manager

**Sources:** [README.md:70-117]()

### CI/CD Workflows

Two GitHub Actions workflows automate quality assurance and releases:

```mermaid
graph TD
    Developer["Developer<br/>Fork & Branch"]
    PR["Pull Request<br/>to main branch"]
    TestWorkflow[".github/workflows/<br/>test-integrations.yml"]
    
    MainBranch["main branch<br/>merged PR"]
    ReleaseTag["GitHub Release<br/>Tag: zep-{pkg}-v{ver}"]
    ReleaseWorkflow[".github/workflows/<br/>release-integrations.yml"]
    
    PyPI["PyPI<br/>Published package"]
    
    Developer --> PR
    PR --> TestWorkflow
    TestWorkflow -->|Tests Pass| MainBranch
    
    MainBranch --> ReleaseTag
    ReleaseTag --> ReleaseWorkflow
    ReleaseWorkflow -->|Tests Pass| PyPI
```

**Diagram: CI/CD Pipeline**

- **test-integrations.yml**: Runs on pull requests, detects changed packages, executes linting (ruff), type checking (mypy), and tests (pytest) across Python 3.10-3.13
- **release-integrations.yml**: Triggered by GitHub release tags matching `zep-{package}-v{version}`, rebuilds and publishes to PyPI using trusted publishing

**Sources:** [README.md:70-117]()

---

## Graphiti: The Underlying Framework

Zep is powered by [Graphiti](https://github.com/getzep/graphiti), an open-source temporal knowledge graph framework developed by the Zep team. Graphiti is maintained in a separate repository.

### Key Features

- **Autonomous Knowledge Graph Construction**: Automatically builds graph structure from unstructured data
- **Temporal Reasoning**: Each fact includes `valid_at` and `invalid_at` dates for tracking state changes
- **Relationship Evolution**: Maintains historical context as relationships change
- **Data Provenance**: Tracks the origin and validity periods of information

This framework enables Zep to track changes in user preferences, traits, and environmental context over time, providing agents with both current and historical understanding.

**Sources:** [README.md:139-145]()

---

## Example Applications

The repository includes several example projects demonstrating Zep integration patterns:

| Example | Location | Purpose |
|---------|----------|---------|
| **Basic Python Examples** | `examples/python/simple.py`<br/>`examples/python/advanced.py` | Simple client usage, message handling, custom ontologies |
| **Agent Memory Demo** | `examples/agent_memory_full_example/` | Streamlit application with side-by-side comparison |
| **Real Estate Quickstart** | `examples/quickstart_dashboard/` | Domain-specific implementation with custom ontology |

These examples provide starting points for different integration patterns and use cases.

**Sources:** [README.md:55-69]()

---

## Legacy Code

The **Zep Community Edition** (self-hosted version) has been deprecated and is no longer supported. The code has been moved to the `legacy/` folder for historical reference only.

Current development focuses on:
- Zep Cloud managed service
- Integration packages for AI frameworks
- Example applications and tools

For more information about this change, see the announcement: [Announcing a New Direction for Zep's Open Source Strategy](https://blog.getzep.com/announcing-a-new-direction-for-zeps-open-source-strategy/)

**Sources:** [README.md:148-154]()

---

## Getting Help

### Resources

| Resource | URL | Purpose |
|----------|-----|---------|
| **Zep Cloud Signup** | [www.getzep.com](https://www.getzep.com/) | Create account and get API key |
| **Documentation** | [help.getzep.com](https://help.getzep.com) | Comprehensive guides and tutorials |
| **Discord Community** | [discord.gg/W8Kw6bsgXQ](https://discord.gg/W8Kw6bsgXQ) | Community support and discussions |
| **Contributing Guide** | [CONTRIBUTING.md]() | Guidelines for code contributions |
| **Graphiti Framework** | [github.com/getzep/graphiti](https://github.com/getzep/graphiti) | Underlying knowledge graph framework |

### SDK Installation

```bash
# Python
pip install zep-cloud

# TypeScript/JavaScript
npm install @getzep/zep-cloud

# Go
go get github.com/getzep/zep-go/v2
```

**Sources:** [README.md:49-53](), [README.md:42-47]()

---

## How to Use This Wiki

This overview provides the foundational context for understanding the Zep repository. Navigate to specific sections for detailed information:

- **[Core Platform](#2)**: Deep dive into Zep Cloud architecture and the Graphiti framework
- **[Client SDKs](#3)**: Documentation for Python, TypeScript, and Go SDKs
- **[AI Framework Integrations](#4)**: Implementation details for AutoGen, CrewAI, and LiveKit
- **[Examples and Quickstarts](#5)**: Walkthrough of example applications
- **[Development Tools](#6)**: Evaluation harness and testing frameworks
- **[Development Guide](#7)**: Contributing guidelines, package development, and CI/CD
- **[Project Structure](#8)**: Detailed repository organization

Each section includes code references, diagrams, and practical examples to help you understand and work with Zep effectively.

**Sources:** [README.md:1-155]()

---

# Page: Core Platform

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

# Page: Temporal Knowledge Graph

# Temporal Knowledge Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/zep-logo-icon-gradient-rgb.svg](assets/zep-logo-icon-gradient-rgb.svg)

</details>



## Overview

Zep's memory system is powered by [Graphiti](https://github.com/getzep/graphiti), a temporal knowledge graph framework that maintains facts with explicit validity periods. Unlike traditional knowledge graphs where facts are treated as permanently true, Graphiti tracks `valid_at` and `invalid_at` timestamps for each edge, enabling reasoning about state changes, user preference evolution, and contextual accuracy over time.

This page documents the core concepts of temporal knowledge graphs, how Graphiti implements temporal reasoning, and how the temporal knowledge graph integrates with Zep Cloud's memory APIs. For information about memory storage patterns (user graphs, shared graphs, conversation threads), see page 2.2. For integration code examples, see page 4.

**Key Capabilities:**

| Capability | Description | Benefit |
|------------|-------------|---------|
| Temporal Validity | Facts include `valid_at` and `invalid_at` timestamps | Track when information becomes true or outdated |
| State Change Reasoning | Detects and records transitions between states | Understand user preference evolution |
| Data Provenance | Maintains source context for facts | Trust and credibility assessment |
| Autonomous Construction | Builds knowledge graph from unstructured data | No manual schema maintenance required |

Sources: [README.md:25-33](), [README.md:139-145]()

## Temporal Knowledge Graph Fundamentals

### Core Architecture

Graphiti implements a property graph model with temporal validity tracking. The graph consists of three primary components:

**Graph Data Model**
```mermaid
graph TB
    subgraph "Node Layer - Entities"
        EntityNode["Entity Node"]
        EntityAttrs["Attributes:<br/>• uuid<br/>• name<br/>• entity_type<br/>• summary<br/>• created_at"]
    end
    
    subgraph "Edge Layer - Facts"
        FactEdge["Fact Edge (Relationship)"]
        FactAttrs["Temporal Attributes:<br/>• uuid<br/>• fact (text)<br/>• fact_type<br/>• valid_at (timestamp)<br/>• invalid_at (timestamp)<br/>• expired_at<br/>• episodes (list)"]
    end
    
    subgraph "Episode Layer - Context"
        EpisodeNode["Episode Node"]
        EpisodeAttrs["Attributes:<br/>• uuid<br/>• name<br/>• episode_type<br/>• content<br/>• source<br/>• source_description<br/>• created_at"]
    end
    
    EntityNode --> FactAttrs
    FactEdge --> FactAttrs
    FactEdge --> EpisodeNode
    EpisodeNode --> EpisodeAttrs
```

Sources: [README.md:143-144]()

### Temporal Validity System

Each fact (edge) in the graph includes temporal metadata that defines its validity period:

| Attribute | Type | Purpose | Example Value |
|-----------|------|---------|---------------|
| `valid_at` | timestamp | When fact becomes true | `2024-01-15T10:30:00Z` |
| `invalid_at` | timestamp (nullable) | When fact becomes false | `2024-03-20T14:00:00Z` |
| `expired_at` | timestamp (nullable) | Soft deletion marker | `null` (active) or timestamp |
| `episodes` | list[uuid] | Source episode references | `["ep-123", "ep-456"]` |

**Fact Lifecycle States:**

1. **Active Fact**: `valid_at` is set, `invalid_at` is `null` - fact is currently true
2. **Historical Fact**: Both `valid_at` and `invalid_at` are set - fact was true in the past
3. **Expired Fact**: `expired_at` is set - fact is soft-deleted but retained for audit

This temporal model enables queries like:
- "What did the user prefer at time T?"
- "When did this relationship change?"
- "What facts were valid during conversation X?"

Sources: [README.md:143-145]()

## Graphiti Framework Architecture

Graphiti is an open-source temporal knowledge graph framework developed by Zep. The framework is maintained in a separate repository at [github.com/getzep/graphiti](https://github.com/getzep/graphiti) and powers Zep Cloud's memory services.

### Framework Components

**Graphiti Processing Pipeline**
```mermaid
flowchart LR
    subgraph "Input Processing"
        Messages["Messages / Data"]
        Episodes["Episode Creation"]
        Extraction["LLM-based<br/>Entity & Fact<br/>Extraction"]
    end
    
    subgraph "Graph Operations"
        EntityResolution["Entity Resolution<br/>(Deduplication)"]
        FactValidation["Fact Validation<br/>& Conflict Detection"]
        GraphUpdate["Graph Update<br/>Nodes & Edges"]
    end
    
    subgraph "Temporal Management"
        ValidityAssignment["Assign valid_at"]
        InvalidationLogic["Invalidation Logic<br/>Set invalid_at<br/>for superseded facts"]
        ProvenanceTracking["Episode Linking<br/>Provenance Trail"]
    end
    
    subgraph "Storage Layer"
        NeoGraph["Neo4j Graph<br/>Database"]
        VectorStore["Vector Embeddings<br/>(Entity Search)"]
    end
    
    Messages --> Episodes
    Episodes --> Extraction
    Extraction --> EntityResolution
    EntityResolution --> FactValidation
    FactValidation --> GraphUpdate
    GraphUpdate --> ValidityAssignment
    ValidityAssignment --> InvalidationLogic
    InvalidationLogic --> ProvenanceTracking
    ProvenanceTracking --> NeoGraph
    EntityResolution --> VectorStore
```

Sources: [README.md:139-145]()

### Autonomous Graph Construction

Graphiti builds knowledge graphs autonomously from unstructured input:

**Process Flow:**

1. **Episode Creation**: Each conversation turn or data artifact becomes an Episode node
2. **LLM Extraction**: Language models extract entities and facts from episode content
3. **Entity Resolution**: New entities are matched against existing entities via semantic similarity
4. **Fact Validation**: New facts are checked against existing facts for conflicts
5. **Temporal Assignment**: Facts receive `valid_at` timestamps; conflicting facts receive `invalid_at` timestamps
6. **Provenance Linking**: Episodes are linked to facts they produced

| Processing Stage | Technology | Purpose |
|------------------|------------|---------|
| Entity Extraction | LLM + Prompting | Identify people, concepts, objects |
| Entity Matching | Vector Similarity | Deduplicate entities across episodes |
| Fact Extraction | LLM + Structured Output | Extract relationships and properties |
| Conflict Detection | Graph Traversal + LLM | Identify superseded facts |
| Graph Storage | Neo4j | Persist temporal graph structure |

Sources: [README.md:139-145]()

## State Change Reasoning and Fact Invalidation

### Conflict Detection and Resolution

When new information contradicts existing facts, Graphiti's conflict detection system identifies which facts should be invalidated:

**Conflict Resolution Process**
```mermaid
flowchart TD
    NewFact["New Fact Extracted<br/>from Episode"]
    QueryGraph["Query Graph for<br/>Similar Facts"]
    ConflictCheck{"Conflicting<br/>Facts Found?"}
    
    subgraph "Conflict Analysis"
        LLMJudge["LLM-based Judgment:<br/>Is this a contradiction<br/>or complementary info?"]
        EvidenceEval["Evaluate Evidence:<br/>• Source credibility<br/>• Recency<br/>• Specificity"]
    end
    
    subgraph "Graph Updates"
        InvalidateOld["Set invalid_at<br/>on old facts"]
        CreateNew["Create new fact<br/>with valid_at"]
        LinkEpisodes["Link both facts<br/>to episode chain"]
    end
    
    KeepBoth["Keep both facts<br/>as complementary"]
    
    NewFact --> QueryGraph
    QueryGraph --> ConflictCheck
    ConflictCheck -->|"Yes"| LLMJudge
    ConflictCheck -->|"No"| CreateNew
    LLMJudge --> EvidenceEval
    EvidenceEval -->|"Contradiction"| InvalidateOld
    EvidenceEval -->|"Complementary"| KeepBoth
    InvalidateOld --> CreateNew
    CreateNew --> LinkEpisodes
    KeepBoth --> LinkEpisodes
```

Sources: [README.md:143-145]()

### State Change Examples

**Example 1: Preference Change**

Initial state:
```
Entity: User (uuid: user-123)
Fact Edge: "prefers coffee" 
  valid_at: 2024-01-01T00:00:00Z
  invalid_at: null
  episodes: ["ep-001"]
```

After new information ("I switched to tea"):
```
Fact Edge: "prefers coffee"
  valid_at: 2024-01-01T00:00:00Z
  invalid_at: 2024-02-15T10:30:00Z  # Updated
  episodes: ["ep-001", "ep-042"]     # Episode added

Fact Edge: "prefers tea"
  valid_at: 2024-02-15T10:30:00Z     # New fact
  invalid_at: null
  episodes: ["ep-042"]
```

**Example 2: Relationship Status**

State transitions tracked over time:
```
Fact: "John" -- "is dating" --> "Sarah"
  valid_at: 2024-01-01, invalid_at: 2024-06-01

Fact: "John" -- "is engaged to" --> "Sarah"
  valid_at: 2024-06-01, invalid_at: 2024-12-01

Fact: "John" -- "is married to" --> "Sarah"
  valid_at: 2024-12-01, invalid_at: null
```

This temporal representation enables queries like:
- "What was John's relationship status in March 2024?" → "dating Sarah"
- "When did John get engaged?" → "2024-06-01"
- "Show the evolution of John's relationships" → Timeline view

Sources: [README.md:143-145]()

## Data Provenance and Episode Tracking

### Episode-Based Provenance

Each fact in the temporal knowledge graph maintains links to the episodes (conversation turns, data events) that produced or modified it. This creates an audit trail for fact validity.

**Provenance Data Structure**
```mermaid
graph TB
    subgraph "Episode Chain"
        Ep1["Episode 1<br/>source: 'conversation'<br/>created_at: T1"]
        Ep2["Episode 2<br/>source: 'conversation'<br/>created_at: T2"]
        Ep3["Episode 3<br/>source: 'data_import'<br/>created_at: T3"]
    end
    
    subgraph "Entity"
        Entity["Entity: John<br/>type: Person"]
    end
    
    subgraph "Facts Over Time"
        Fact1["Fact: 'lives in Boston'<br/>valid_at: T1<br/>invalid_at: T2<br/>episodes: [Ep1, Ep2]"]
        Fact2["Fact: 'lives in NYC'<br/>valid_at: T2<br/>invalid_at: null<br/>episodes: [Ep2]"]
    end
    
    Ep1 -->|"produces"| Fact1
    Ep2 -->|"invalidates"| Fact1
    Ep2 -->|"produces"| Fact2
    Entity --> Fact1
    Entity --> Fact2
```

Sources: [README.md:33]()

### Provenance Attributes

| Attribute | Stored In | Purpose | Example |
|-----------|-----------|---------|---------|
| `episodes` | Fact (edge) | List of episode UUIDs that created/modified fact | `["ep-123", "ep-456"]` |
| `source` | Episode (node) | Origin type of episode | `"conversation"`, `"document"`, `"api"` |
| `source_description` | Episode (node) | Detailed source info | `"User chat on 2024-02-15"` |
| `created_at` | Episode (node) | Episode creation timestamp | `2024-02-15T14:30:00Z` |
| `valid_at` | Fact (edge) | When fact became valid (usually episode creation time) | `2024-02-15T14:30:00Z` |

This provenance system enables:
- **Credibility assessment**: Facts from official documents vs casual conversation
- **Conflict resolution**: More recent episodes override older ones
- **Audit trails**: "Why does the system think X is true?" → "Because of Episode Y"
- **Historical queries**: "What did we know at time T based on episodes up to T?"

Sources: [README.md:33]()

## Integration with Zep Cloud APIs

### Graph API Endpoints

Zep Cloud exposes the temporal knowledge graph through REST APIs that AI framework integrations use:

**API Integration Architecture**
```mermaid
graph TB
    subgraph "AI Framework Integrations"
        ZepUserMemory["ZepUserMemory<br/>(AutoGen)"]
        ZepGraphMemory["ZepGraphMemory<br/>(AutoGen)"]
        ZepUserStorage["ZepUserStorage<br/>(CrewAI)"]
        ZepGraphStorage["ZepGraphStorage<br/>(CrewAI)"]
        ZepUserAgent["ZepUserAgent<br/>(LiveKit)"]
    end
    
    subgraph "Zep Cloud API Endpoints"
        AddMessages["/api/v2/users/{user_id}/graph/messages<br/>POST: Add conversation data"]
        SearchGraph["/api/v2/users/{user_id}/graph/search<br/>POST: Hybrid search"]
        AddData["/api/v2/graphs/{graph_id}/data<br/>POST: Add structured data"]
        AddEpisodes["/api/v2/graphs/{graph_id}/episodes<br/>POST: Add episodes"]
    end
    
    subgraph "Graphiti Engine (Zep Cloud)"
        GraphitiProcessor["Graphiti Processing<br/>Entity extraction<br/>Fact extraction<br/>Temporal reasoning"]
        Neo4jStore["Neo4j Database<br/>Temporal graph storage"]
    end
    
    ZepUserMemory --> AddMessages
    ZepUserMemory --> SearchGraph
    ZepGraphMemory --> AddData
    ZepGraphMemory --> AddEpisodes
    ZepUserStorage --> AddMessages
    ZepUserStorage --> SearchGraph
    ZepGraphStorage --> AddData
    ZepUserAgent --> AddMessages
    
    AddMessages --> GraphitiProcessor
    SearchGraph --> Neo4jStore
    AddData --> GraphitiProcessor
    AddEpisodes --> GraphitiProcessor
    GraphitiProcessor --> Neo4jStore
```

Sources: [README.md:29-33]()

### Graph Search and Retrieval

The temporal knowledge graph supports hybrid search that combines:

1. **Entity Search**: Vector similarity search on entity embeddings
2. **Fact Retrieval**: Traversal of edges (facts) connected to matched entities
3. **Temporal Filtering**: Only return facts valid at query time or within time range
4. **Reranking**: Score facts by relevance, recency, and provenance quality

**Search Result Structure:**

```
{
  "entities": [
    {
      "uuid": "entity-123",
      "name": "John Smith",
      "entity_type": "person",
      "summary": "User's colleague from Boston office"
    }
  ],
  "facts": [
    {
      "uuid": "fact-456",
      "fact": "John prefers async communication",
      "valid_at": "2024-02-15T10:00:00Z",
      "invalid_at": null,
      "episodes": ["ep-789"]
    }
  ],
  "episodes": [
    {
      "uuid": "ep-789",
      "content": "John mentioned he prefers email over Slack",
      "created_at": "2024-02-15T10:00:00Z"
    }
  ]
}
```

The search API returns entities, their associated facts (filtered by temporal validity), and the episodes that provide context. Integrations use this to populate agent context windows.

Sources: [README.md:29-33]()

## State Change Reasoning

One of the most powerful capabilities of the temporal knowledge graph is its ability to reason about state changes over time. This enables AI agents to understand how users, relationships, and contexts evolve, providing more accurate and relevant responses.

### State Change Detection Mechanisms

The temporal reasoning engine employs several mechanisms to detect and process state changes:

| Mechanism | Description | Application |
|-----------|-------------|-------------|
| Fact Invalidation | Detecting when existing facts become outdated | Preference changes, status updates |
| Transition Analysis | Identifying patterns in state changes | Mood transitions, goal evolution |
| Contradiction Resolution | Handling conflicting information | Updated vs historical data |
| Temporal Context | Understanding time-based relevance | Seasonal behavior, work patterns |

### Reasoning Applications

**State Change Reasoning Process**
```mermaid
flowchart TD
    NewInformation["New Information<br/>Interaction or data"]
    StateAnalysis["State Analysis<br/>Compare with existing facts"]
    ChangeDetection["Change Detection<br/>Identify transitions"]
    
    subgraph "Change Processing"
        FactInvalidation["Fact Invalidation<br/>Mark outdated facts"]
        NewFactCreation["New Fact Creation<br/>Record current state"]
        TransitionRecord["Transition Record<br/>Document change episode"]
    end
    
    subgraph "Reasoning Updates"
        ContextUpdate["Context Update<br/>Refresh user model"]
        PatternRecognition["Pattern Recognition<br/>Identify trends"]
        PredictiveInsights["Predictive Insights<br/>Anticipate changes"]
    end
    
    ValidationCheck{"Validation Check<br/>Confidence threshold"}
    
    NewInformation --> StateAnalysis
    StateAnalysis --> ChangeDetection
    ChangeDetection --> ValidationCheck
    
    ValidationCheck -->|"High confidence"| FactInvalidation
    ValidationCheck -->|"Low confidence"| ContextUpdate
    
    FactInvalidation --> NewFactCreation
    NewFactCreation --> TransitionRecord
    TransitionRecord --> ContextUpdate
    
    ContextUpdate --> PatternRecognition
    PatternRecognition --> PredictiveInsights
```

Sources: [README.md:33](), [README.md:143-144]()

The temporal knowledge graph's state change reasoning capabilities enable Zep to provide more sophisticated and contextually aware memory for AI agents, allowing them to adapt their responses based on how users and situations evolve over time.

---

# Page: Memory Systems

# Memory Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/zep-logo-icon-gradient-rgb.svg](assets/zep-logo-icon-gradient-rgb.svg)
- [integrations/python/zep_crewai/examples/crewai_graph.py](integrations/python/zep_crewai/examples/crewai_graph.py)
- [integrations/python/zep_crewai/examples/crewai_user.py](integrations/python/zep_crewai/examples/crewai_user.py)
- [integrations/python/zep_crewai/pyproject.toml](integrations/python/zep_crewai/pyproject.toml)
- [integrations/python/zep_crewai/src/zep_crewai/graph_storage.py](integrations/python/zep_crewai/src/zep_crewai/graph_storage.py)
- [integrations/python/zep_crewai/src/zep_crewai/memory.py](integrations/python/zep_crewai/src/zep_crewai/memory.py)
- [integrations/python/zep_crewai/src/zep_crewai/user_storage.py](integrations/python/zep_crewai/src/zep_crewai/user_storage.py)
- [integrations/python/zep_crewai/tests/test_graph_storage.py](integrations/python/zep_crewai/tests/test_graph_storage.py)
- [integrations/python/zep_crewai/tests/test_user_storage.py](integrations/python/zep_crewai/tests/test_user_storage.py)

</details>



This document explains Zep's memory architecture, including the different memory patterns and how they work together to provide personalized, contextual AI agent experiences. For details about the temporal knowledge graph foundation, see [Temporal Knowledge Graph](2.1).

## Overview

Zep provides three distinct memory patterns that serve different purposes in AI agent applications:

1. **User Threads** - Conversation history stored as sequential messages for a specific user session
2. **User Graphs** - Personal knowledge graphs containing facts, preferences, and context specific to an individual user
3. **Shared Graphs** - Organizational knowledge graphs containing facts and relationships that are shared across users

All three patterns are built on top of Zep's temporal knowledge graph powered by the Graphiti framework, which enables reasoning about state changes and maintains temporal validity for facts.

**Memory Patterns Architecture**
```mermaid
graph TB
    subgraph "Memory Pattern Types"
        subgraph UserSpecific["User-Specific Memory"]
            UserThreads["User Threads<br/>thread.add_messages()<br/>thread.get_user_context()"]
            UserGraphs["User Graphs<br/>graph.add(user_id=...)<br/>graph.search(user_id=...)"]
        end
        
        subgraph SharedKnowledge["Shared Knowledge"]
            SharedGraphs["Shared Graphs<br/>graph.add(graph_id=...)<br/>graph.search(graph_id=...)"]
        end
    end
    
    subgraph APIs["Zep Cloud APIs"]
        ThreadAPI["Thread API"]
        GraphAPI["Graph API"]
        UserAPI["User API"]
    end
    
    subgraph Foundation["Temporal Knowledge Graph Foundation"]
        Graphiti["Graphiti Framework"]
        Entities["Entities (Nodes)"]
        Facts["Facts (Edges with valid_at/invalid_at)"]
        Episodes["Episodes"]
    end
    
    UserThreads --> ThreadAPI
    UserGraphs --> GraphAPI
    SharedGraphs --> GraphAPI
    
    ThreadAPI --> Graphiti
    GraphAPI --> Graphiti
    UserAPI --> Graphiti
    
    Graphiti --> Entities
    Graphiti --> Facts
    Graphiti --> Episodes
```

Sources: [README.md:25-33](), [integrations/python/zep_crewai/src/zep_crewai/user_storage.py:1-209](), [integrations/python/zep_crewai/src/zep_crewai/graph_storage.py:1-148]()

## User Threads (Conversation History)

User threads store sequential conversation messages for a specific user session. Each thread is identified by a `thread_id` and associated with a `user_id`, maintaining the chronological flow of interactions.

### Thread API Operations

The Thread API provides methods for managing conversation history:

| Method | Purpose | Parameters |
|--------|---------|------------|
| `thread.create()` | Create a new conversation thread | `user_id`, `thread_id` |
| `thread.add_messages()` | Add messages to a thread | `thread_id`, `messages` |
| `thread.get_user_context()` | Retrieve conversation context | `thread_id`, `mode` |

**Thread Message Structure**
```mermaid
graph LR
    subgraph MessageObject["Message Object"]
        Role["role<br/>(user, assistant, system)"]
        Content["content<br/>(message text)"]
        Name["name<br/>(optional identifier)"]
        Metadata["metadata<br/>(optional key-value pairs)"]
    end
    
    subgraph ThreadStorage["Thread Storage"]
        MessageSeq["Sequential Message List"]
        ThreadMeta["Thread Metadata"]
        UserLink["User Association"]
    end
    
    MessageObject --> MessageSeq
    ThreadMeta --> UserLink
```

### Message Storage

Messages are stored through the `thread.add_messages()` method. The integration implementations handle message creation:

```python
# Example from ZepUserStorage.save() method
message = Message(
    role=role,          # "user" or "assistant"
    name=name,          # Optional sender name
    content=content_str # Message text
)
self._client.thread.add_messages(
    thread_id=self._thread_id,
    messages=[message]
)
```

Sources: [integrations/python/zep_crewai/src/zep_crewai/user_storage.py:92-103](), [integrations/python/zep_crewai/examples/crewai_user.py:64-68]()

### Context Retrieval Modes

Threads support two context retrieval modes via `thread.get_user_context()`:

| Mode | Description | Use Case |
|------|-------------|----------|
| `summary` | Condensed conversation summary with key points | Efficient context for LLM prompts |
| `basic` | Raw message history without summarization | Full conversation replay |

**Context Retrieval Flow**
```mermaid
sequenceDiagram
    participant Agent as "AI Agent"
    participant Storage as "ZepUserStorage"
    participant ThreadAPI as "client.thread"
    participant Context as "User Context"
    
    Agent->>Storage: "get_context()"
    Storage->>ThreadAPI: "get_user_context(thread_id, mode)"
    ThreadAPI->>Context: "Retrieve and compose context"
    Context-->>ThreadAPI: "context string"
    ThreadAPI-->>Storage: "UserContext object"
    Storage-->>Agent: "context.context"
```

Sources: [integrations/python/zep_crewai/src/zep_crewai/user_storage.py:172-194](), [integrations/python/zep_crewai/tests/test_user_storage.py:262-312]()

### Integration with Temporal Knowledge Graph

While threads store messages sequentially, Zep's Graphiti framework processes these messages to extract facts and entities for the temporal knowledge graph. This happens automatically in the background, enriching the user's knowledge graph with information from conversations.

Sources: [README.md:139-145]()

## User Graphs (Personal Knowledge)

User graphs store personal knowledge, preferences, and facts specific to an individual user. Unlike threads which store sequential messages, user graphs extract and organize structured knowledge using the temporal knowledge graph.

### Graph API with User ID

User graphs are accessed via the Graph API using a `user_id` parameter:

| Method | Purpose | Parameters |
|--------|---------|------------|
| `graph.add()` | Add data to user's graph | `user_id`, `data`, `type` |
| `graph.search()` | Search user's graph | `user_id`, `query`, `scope`, `limit` |

**User Graph Data Flow**
```mermaid
sequenceDiagram
    participant Agent as "AI Agent"
    participant Storage as "ZepUserStorage"
    participant GraphAPI as "client.graph"
    participant Graphiti as "Graphiti Framework"
    participant UserGraph as "User's Knowledge Graph"
    
    Agent->>Storage: "save(data, metadata={type: 'text'})"
    Storage->>GraphAPI: "add(user_id=..., data=..., type='text')"
    GraphAPI->>Graphiti: "Process and extract facts"
    Graphiti->>UserGraph: "Create entities and relationships"
    UserGraph-->>Graphiti: "Updated graph"
    
    Agent->>Storage: "search(query)"
    Storage->>GraphAPI: "search(user_id=..., query=..., scope='edges')"
    GraphAPI->>UserGraph: "Query temporal knowledge graph"
    UserGraph-->>GraphAPI: "Relevant edges, nodes, episodes"
    GraphAPI-->>Storage: "GraphSearchResults"
    Storage-->>Agent: "Composed context"
```

### Data Types Supported

The `graph.add()` method accepts three data types:

| Type | Description | Example Use Case |
|------|-------------|------------------|
| `text` | Unstructured text data | "User prefers morning meetings" |
| `json` | Structured JSON data | `{"preference": "dark_mode", "timezone": "PST"}` |
| `message` | Message format data | Deprecated, use threads instead |

Sources: [integrations/python/zep_crewai/src/zep_crewai/user_storage.py:109-123](), [integrations/python/zep_crewai/examples/crewai_user.py:112-141]()

### Search Scopes

Graph searches can target different components of the knowledge graph:

| Scope | Returns | Description |
|-------|---------|-------------|
| `edges` | Facts (relationships) | Temporal facts with `valid_at`/`invalid_at` dates |
| `nodes` | Entities | Named entities with attributes |
| `episodes` | Event sequences | Records of when facts were learned |

**Parallel Search Pattern**
```mermaid
graph TD
    SearchQuery["search(query, user_id)"]
    
    subgraph ParallelSearches["Concurrent Graph Searches"]
        EdgeSearch["graph.search(scope='edges')<br/>Facts/Relationships"]
        NodeSearch["graph.search(scope='nodes')<br/>Entities"]
        EpisodeSearch["graph.search(scope='episodes')<br/>Events"]
    end
    
    ComposeContext["compose_context_string()<br/>Combine results into text"]
    
    SearchQuery --> EdgeSearch
    SearchQuery --> NodeSearch
    SearchQuery --> EpisodeSearch
    
    EdgeSearch --> ComposeContext
    NodeSearch --> ComposeContext
    EpisodeSearch --> ComposeContext
```

Sources: [integrations/python/zep_crewai/src/zep_crewai/user_storage.py:125-170]()

### Search Filters

User graph searches support optional filters to narrow results:

```python
search_filters = SearchFilters(
    node_labels=["Preference", "Project"]
)
storage = ZepUserStorage(
    client=zep_client,
    user_id=user_id,
    thread_id=thread_id,
    search_filters=search_filters
)
```

Filters can specify node labels, edge types, or other graph properties to retrieve only relevant portions of the knowledge graph.

Sources: [integrations/python/zep_crewai/tests/test_user_storage.py:334-367]()

## Shared Graphs (Organizational Knowledge)

Shared graphs store organizational or domain knowledge that is not specific to any individual user. Multiple users and agents can access and contribute to the same shared graph, making it ideal for collaborative knowledge bases.

### Graph API with Graph ID

Shared graphs are accessed via the Graph API using a `graph_id` parameter:

| Method | Purpose | Parameters |
|--------|---------|------------|
| `graph.create()` | Create a new shared graph | `graph_id` |
| `graph.add()` | Add data to shared graph | `graph_id`, `data`, `type` |
| `graph.search()` | Search shared graph | `graph_id`, `query`, `scope`, `limit` |
| `graph.set_ontology()` | Define custom schema | `graph_ids`, `entities`, `edges` |

**Shared Graph Operations**
```mermaid
sequenceDiagram
    participant Admin as "Administrator"
    participant Agent1 as "AI Agent 1"
    participant Agent2 as "AI Agent 2"
    participant GraphAPI as "client.graph"
    participant SharedGraph as "Shared Knowledge Graph"
    
    Admin->>GraphAPI: "create(graph_id='tech_knowledge')"
    Admin->>GraphAPI: "set_ontology(entities={...})"
    GraphAPI->>SharedGraph: "Initialize with schema"
    
    Agent1->>GraphAPI: "add(graph_id=..., data='Python info')"
    GraphAPI->>SharedGraph: "Extract and store facts"
    
    Agent2->>GraphAPI: "search(graph_id=..., query='Python')"
    SharedGraph-->>GraphAPI: "Relevant facts"
    GraphAPI-->>Agent2: "Search results"
    
    Agent2->>GraphAPI: "add(graph_id=..., data='React info')"
    GraphAPI->>SharedGraph: "Extract and store facts"
```

### Custom Ontologies

Shared graphs support custom ontologies that define the schema for entities and relationships. Ontologies are defined using Pydantic models:

```python
from zep_cloud.external_clients.ontology import EntityModel, EntityText
from pydantic import Field

class TechnologyEntity(EntityModel):
    category: EntityText = Field(
        description="technology category"
    )
    use_case: EntityText = Field(
        description="primary use cases"
    )

class CompanyEntity(EntityModel):
    industry: EntityText = Field(
        description="company industry"
    )
    tech_stack: EntityText = Field(
        description="technologies used"
    )

# Apply ontology to graph
zep_client.graph.set_ontology(
    graph_ids=[graph_id],
    entities={
        "Technology": TechnologyEntity,
        "Company": CompanyEntity,
    },
    edges={},
)
```

Sources: [integrations/python/zep_crewai/examples/crewai_graph.py:23-75]()

### Multi-User Collaboration

Shared graphs enable multiple agents and users to build collective knowledge:

**Collaborative Knowledge Building**
```mermaid
graph LR
    subgraph Users["Multiple Users"]
        User1["User 1"]
        User2["User 2"]
        User3["User 3"]
    end
    
    subgraph Agents["AI Agents"]
        Agent1["Agent 1"]
        Agent2["Agent 2"]
    end
    
    subgraph SharedGraph["Shared Knowledge Graph"]
        TechFacts["Technology Facts"]
        CompanyFacts["Company Facts"]
        Relationships["Cross-entity Relationships"]
    end
    
    User1 --> Agent1
    User2 --> Agent1
    User3 --> Agent2
    
    Agent1 --> TechFacts
    Agent1 --> CompanyFacts
    Agent2 --> TechFacts
    Agent2 --> CompanyFacts
    
    TechFacts --> Relationships
    CompanyFacts --> Relationships
```

### Use Cases

Shared graphs are ideal for:
- **Organizational Knowledge**: Company policies, procedures, and best practices
- **Domain Expertise**: Industry-specific knowledge accessible to all agents
- **Team Collaboration**: Shared context for multi-agent systems working together
- **Reference Data**: Product catalogs, documentation, or standard information

Sources: [integrations/python/zep_crewai/src/zep_crewai/graph_storage.py:1-148](), [integrations/python/zep_crewai/examples/crewai_graph.py:85-143]()

## Context Retrieval

Context retrieval combines information from multiple memory sources to provide comprehensive context to AI agents. The retrieval process varies depending on which memory patterns are being used.

### ZepUserStorage Context Retrieval

`ZepUserStorage` combines thread context and user graph searches:

**Combined Context Retrieval Flow**
```mermaid
sequenceDiagram
    participant Agent as "AI Agent"
    participant UserStorage as "ZepUserStorage"
    participant ThreadAPI as "client.thread"
    participant GraphAPI as "client.graph"
    
    Agent->>UserStorage: "search(query) or get_context()"
    
    par Parallel Retrieval
        UserStorage->>ThreadAPI: "get_user_context(thread_id, mode)"
        UserStorage->>GraphAPI: "search(user_id, query, scope='edges')"
        UserStorage->>GraphAPI: "search(user_id, query, scope='nodes')"
        UserStorage->>GraphAPI: "search(user_id, query, scope='episodes')"
    end
    
    ThreadAPI-->>UserStorage: "Thread context (summary or basic)"
    GraphAPI-->>UserStorage: "Graph search results"
    
    UserStorage->>UserStorage: "compose_context_string(edges, nodes, episodes)"
    UserStorage-->>Agent: "Combined context"
```

### ZepGraphStorage Context Retrieval

`ZepGraphStorage` retrieves context from shared graphs only:

```python
# From ZepGraphStorage.search()
context = search_graph_and_compose_context(
    client=self._client,
    query=query,
    graph_id=self._graph_id,  # Shared graph
    facts_limit=self._facts_limit,
    entity_limit=self._entity_limit,
    episodes_limit=limit,
    search_filters=self._search_filters,
)
```

Sources: [integrations/python/zep_crewai/src/zep_crewai/user_storage.py:125-170](), [integrations/python/zep_crewai/src/zep_crewai/graph_storage.py:98-138]()

### Context Composition Utility

Both storage implementations use the `search_graph_and_compose_context()` utility function to perform parallel graph searches and compose results:

**Parallel Search and Composition**
```mermaid
graph TD
    SearchFunc["search_graph_and_compose_context()"]
    
    subgraph Parallel["ThreadPoolExecutor (max_workers=3)"]
        Future1["Future: search(scope='edges')"]
        Future2["Future: search(scope='nodes')"]
        Future3["Future: search(scope='episodes')"]
    end
    
    subgraph Results["Search Results"]
        Edges["edges: List[EntityEdge]"]
        Nodes["nodes: List[EntityNode]"]
        Episodes["episodes: List[Episode]"]
    end
    
    ComposeStr["compose_context_string()<br/>Format results as text"]
    FinalContext["Composed Context String"]
    
    SearchFunc --> Future1
    SearchFunc --> Future2
    SearchFunc --> Future3
    
    Future1 --> Edges
    Future2 --> Nodes
    Future3 --> Episodes
    
    Edges --> ComposeStr
    Nodes --> ComposeStr
    Episodes --> ComposeStr
    
    ComposeStr --> FinalContext
```

### Context Composition Format

The `compose_context_string()` function formats search results into sections:

| Section | Content | Example |
|---------|---------|---------|
| Facts | Edges (relationships) | "User prefers Python (valid_at: 2024-01-01)" |
| Entities | Nodes (entities) | "Python: A programming language" |
| Episodes | Event sequences | "Conversation about Python at 2024-01-01" |

**Example Composed Context:**
```
Facts:
- User prefers Python (valid_at: 2024-01-01, invalid_at: None)
- Python used for AI/ML (valid_at: 2024-01-15, invalid_at: None)

Entities:
- Python: Programming language for AI
- Machine Learning: Subfield of AI

Episodes:
- Discussion about programming languages on 2024-01-01
```

Sources: [integrations/python/zep_crewai/src/zep_crewai/utils.py]()

### Limits and Filters

Context retrieval can be controlled with limits and filters:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `facts_limit` | Maximum facts (edges) to retrieve | 20 |
| `entity_limit` | Maximum entities (nodes) to retrieve | 5 |
| `episodes_limit` | Maximum episodes to retrieve | 10 |
| `search_filters` | Filter by node labels, edge types, etc. | None |

```python
# Example with custom limits and filters
storage = ZepUserStorage(
    client=zep_client,
    user_id=user_id,
    thread_id=thread_id,
    search_filters=SearchFilters(node_labels=["Preference"]),
    facts_limit=15,
    entity_limit=10,
    mode="summary"
)
```

Sources: [integrations/python/zep_crewai/src/zep_crewai/user_storage.py:26-66]()

## Memory Integration Patterns

Zep's memory patterns integrate with AI frameworks through storage implementations that conform to each framework's memory interface. The key distinction is between user-specific memory (threads + user graphs) and shared memory (shared graphs).

### CrewAI Integration

CrewAI uses `Storage` interface implementations wrapped in `ExternalMemory`:

**CrewAI Memory Integration Pattern**
```mermaid
graph TB
    subgraph CrewSetup["CrewAI Setup"]
        Crew["Crew(agents, tasks)"]
        ExtMem["ExternalMemory(storage)"]
    end
    
    subgraph StorageImpl["Storage Implementations"]
        UserStorage["ZepUserStorage<br/>(user_id, thread_id)"]
        GraphStorage["ZepGraphStorage<br/>(graph_id)"]
    end
    
    subgraph MemoryAPIs["Memory Pattern APIs"]
        ThreadAPI["Thread API<br/>thread.add_messages()<br/>thread.get_user_context()"]
        UserGraphAPI["Graph API (User)<br/>graph.add(user_id=...)<br/>graph.search(user_id=...)"]
        SharedGraphAPI["Graph API (Shared)<br/>graph.add(graph_id=...)<br/>graph.search(graph_id=...)"]
    end
    
    ExtMem --> UserStorage
    ExtMem --> GraphStorage
    Crew --> ExtMem
    
    UserStorage --> ThreadAPI
    UserStorage --> UserGraphAPI
    GraphStorage --> SharedGraphAPI
```

**Example: User-Specific Memory**
```python
from zep_crewai import ZepUserStorage
from crewai.memory.external.external_memory import ExternalMemory

# User threads + user graphs
user_storage = ZepUserStorage(
    client=zep_client,
    user_id="alice_123",
    thread_id="project_planning_456"
)
external_memory = ExternalMemory(storage=user_storage)

crew = Crew(
    agents=[agent1, agent2],
    tasks=[task1, task2],
    external_memory=external_memory
)
```

**Example: Shared Knowledge**
```python
from zep_crewai import ZepGraphStorage

# Shared organizational graph
graph_storage = ZepGraphStorage(
    client=zep_client,
    graph_id="tech_knowledge"
)
external_memory = ExternalMemory(storage=graph_storage)

crew = Crew(
    agents=[agent1, agent2],
    tasks=[task1, task2],
    external_memory=external_memory
)
```

Sources: [integrations/python/zep_crewai/examples/crewai_user.py:71-77](), [integrations/python/zep_crewai/examples/crewai_graph.py:78-83]()

### Storage Interface Methods

Both `ZepUserStorage` and `ZepGraphStorage` implement the CrewAI `Storage` interface:

| Method | User Storage Behavior | Graph Storage Behavior |
|--------|----------------------|------------------------|
| `save()` | Routes to thread (messages) or user graph (data) | Adds to shared graph |
| `search()` | Searches user graph and retrieves thread context | Searches shared graph |
| `get_context()` | Returns thread context (summary/basic mode) | Not applicable |
| `reset()` | No-op (persistent storage) | No-op (persistent storage) |

**Routing Logic in save()**
```mermaid
graph TD
    SaveCall["save(value, metadata)"]
    CheckType["Check metadata['type']"]
    
    MessageType["type == 'message'"]
    TextJsonType["type == 'text' or 'json'"]
    
    AddMessage["thread.add_messages()<br/>(ZepUserStorage only)"]
    AddGraph["graph.add()<br/>(both storage types)"]
    
    SaveCall --> CheckType
    CheckType --> MessageType
    CheckType --> TextJsonType
    
    MessageType --> AddMessage
    TextJsonType --> AddGraph
```

Sources: [integrations/python/zep_crewai/src/zep_crewai/user_storage.py:70-123](), [integrations/python/zep_crewai/src/zep_crewai/graph_storage.py:61-96]()

### AutoGen and LiveKit Integration

Other frameworks follow similar patterns with framework-specific class names:

| Framework | User Memory Class | Shared Memory Class |
|-----------|-------------------|---------------------|
| AutoGen | `ZepUserMemory` | `ZepGraphMemory` |
| LiveKit | `ZepUserAgent` | `ZepGraphAgent` |

These implementations provide the same underlying functionality but conform to each framework's specific memory interface and agent architecture.

Sources: [README.md:109-110]()

### Combining Memory Patterns

Applications can use multiple memory patterns simultaneously:

**Multi-Pattern Memory Usage**
```mermaid
graph LR
    subgraph Agent["AI Agent System"]
        A1["Agent 1"]
        A2["Agent 2"]
    end
    
    subgraph UserContext["User-Specific (Alice)"]
        UT["User Threads<br/>Alice's conversations"]
        UG["User Graphs<br/>Alice's preferences"]
    end
    
    subgraph SharedContext["Shared Knowledge"]
        SG["Shared Graphs<br/>Company knowledge"]
    end
    
    A1 --> UT
    A1 --> UG
    A1 --> SG
    
    A2 --> UT
    A2 --> UG
    A2 --> SG
```

This allows agents to maintain personalized context while accessing shared organizational knowledge.

Sources: [integrations/python/zep_crewai/examples/crewai_user.py:1-236](), [integrations/python/zep_crewai/examples/crewai_graph.py:1-226]()

## Storage System Administration

### Data Persistence

Both PostgreSQL and Neo4j use Docker volumes for data persistence:

```
volumes:
  neo4j_data:
  zep-db:
```

This ensures that data persists across container restarts and updates.

Sources: [docker-compose.ce.yaml:87-89]()

### Backup and Restore

For production deployments, it's recommended to implement backup strategies for both PostgreSQL and Neo4j databases. This can be achieved using standard database backup tools:

- For PostgreSQL: pg_dump
- For Neo4j: neo4j-admin dump

## Telemetry

Zep includes an optional telemetry system that reports anonymous usage statistics. This can be disabled in the configuration:

```yaml
telemetry:
  disabled: false
```

Sources: [src/lib/telemetry/telemetry_ce.go:23-46](), [README.md:171-179]()

## Networking

The storage systems are connected through an internal Docker network named `zep-network`:

```
networks:
  zep-network:
    driver: bridge
```

This network allows secure communication between the Zep server, PostgreSQL, Graphiti, and Neo4j while also exposing selected ports to the host system for external access.

Sources: [docker-compose.ce.yaml:90-92]()

---

# Page: Client SDKs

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

# Page: AI Framework Integrations

# AI Framework Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/zep-logo-icon-gradient-rgb.svg](assets/zep-logo-icon-gradient-rgb.svg)

</details>



## Purpose and Scope

This page provides an overview of how Zep integrates with popular AI agent frameworks, enabling them to leverage Zep's temporal knowledge graph for persistent memory. Zep offers dedicated integration packages for frameworks like Microsoft AutoGen, CrewAI, and LiveKit, as well as example code for LangChain and LlamaIndex.

For detailed implementation guides for specific frameworks, see:
- **AutoGen**: [AutoGen Integration](#4.1)
- **CrewAI**: [CrewAI Integration](#4.2)  
- **LiveKit Voice Agents**: [LiveKit Voice Agents](#4.3)
- **Example Applications**: [Examples and Quickstarts](#5)

## Integration Architecture

Zep uses an integration layer approach where each AI framework receives a dedicated adapter that implements the framework's native interfaces while communicating with Zep Cloud's APIs.

### High-Level Integration Pattern

```mermaid
graph TB
    subgraph "AI Frameworks"
        AF1["Microsoft AutoGen<br/>Multi-Agent Framework"]
        AF2["CrewAI<br/>Role-Based Agents"]
        AF3["LiveKit<br/>Real-Time Voice"]
        AF4["LangChain<br/>LLM Chains"]
        AF5["LlamaIndex<br/>Data Framework"]
    end
    
    subgraph "Zep Integration Packages"
        PKG1["zep-autogen<br/>PyPI Package"]
        PKG2["zep-crewai<br/>PyPI Package"]
        PKG3["zep-livekit<br/>PyPI Package"]
        EX1["Example Code<br/>Python Scripts"]
        EX2["Example Code<br/>Python Scripts"]
    end
    
    subgraph "Zep Cloud APIs"
        API1["Thread API<br/>Conversation Storage"]
        API2["Graph API<br/>Knowledge Graph"]
        API3["User API<br/>Identity Management"]
    end
    
    subgraph "Zep Platform"
        ZCP["Zep Cloud<br/>Graphiti Temporal KG"]
    end
    
    AF1 --> PKG1
    AF2 --> PKG2
    AF3 --> PKG3
    AF4 --> EX1
    AF5 --> EX2
    
    PKG1 --> API1
    PKG1 --> API2
    PKG1 --> API3
    
    PKG2 --> API1
    PKG2 --> API2
    PKG2 --> API3
    
    PKG3 --> API1
    PKG3 --> API2
    PKG3 --> API3
    
    EX1 --> API1
    EX1 --> API2
    
    EX2 --> API1
    EX2 --> API2
    
    API1 --> ZCP
    API2 --> ZCP
    API3 --> ZCP
```

**Sources**: [README.md:1-155](), Diagram 3 from architecture overview

## Available Integrations

The table below summarizes the available Zep integrations, their distribution method, and key features:

| Framework | Package Name | Type | Key Classes | Primary Use Case |
|-----------|-------------|------|-------------|------------------|
| **Microsoft AutoGen** | `zep-autogen` | PyPI Package | `ZepUserMemory`, `ZepGraphMemory` | Multi-agent conversations with persistent memory |
| **CrewAI** | `zep-crewai` | PyPI Package | `ZepUserStorage`, `ZepGraphStorage` | Role-based agent crews with shared knowledge |
| **LiveKit** | `zep-livekit` | PyPI Package | `ZepUserAgent`, `ZepGraphAgent` | Real-time voice agents with conversation memory |
| **LangChain** | N/A | Example Code | Direct SDK usage | Custom chains with memory integration |
| **LlamaIndex** | N/A | Example Code | Direct SDK usage | Data indexing with knowledge graph storage |

**Sources**: [README.md:59-69](), [README.md:104-128](), Diagram 3 from architecture overview

### Formal Integration Packages

Zep maintains three formal integration packages published to PyPI:

1. **`zep-autogen`**: Implements AutoGen's `Memory` interface, providing `ZepUserMemory` for user-specific conversations and `ZepGraphMemory` for shared organizational knowledge.

2. **`zep-crewai`**: Implements CrewAI's `Storage` interface with `ZepUserStorage` and `ZepGraphStorage` classes, plus tools like `create_search_tool()` and `create_add_data_tool()` for agent workflows.

3. **`zep-livekit`**: Provides real-time voice agent implementations with `ZepUserAgent` and `ZepGraphAgent`, integrating OpenAI's speech-to-text and text-to-speech services.

**Sources**: [README.md:44-48](), [README.md:104-128]()

### Example-Based Integrations

For LangChain and LlamaIndex, Zep provides example code demonstrating direct SDK usage rather than formal adapter packages. These examples show how to use the Zep Python SDK directly with these frameworks.

**Sources**: [README.md:59-69]()

## Integration Classes and API Mapping

Each integration package provides classes that map framework-specific concepts to Zep's memory APIs:

```mermaid
graph LR
    subgraph "AutoGen Integration"
        AM1["ZepUserMemory"]
        AM2["ZepGraphMemory"]
    end
    
    subgraph "CrewAI Integration"
        CM1["ZepUserStorage"]
        CM2["ZepGraphStorage"]
        CT1["create_search_tool"]
        CT2["create_add_data_tool"]
    end
    
    subgraph "LiveKit Integration"
        LM1["ZepUserAgent"]
        LM2["ZepGraphAgent"]
    end
    
    subgraph "Zep Cloud Services"
        SVC1["Thread Service<br/>Conversation History"]
        SVC2["Graph Service<br/>Knowledge Graph"]
        SVC3["User Service<br/>Identity"]
    end
    
    AM1 --> SVC1
    AM1 --> SVC3
    AM2 --> SVC2
    AM2 --> SVC3
    
    CM1 --> SVC1
    CM1 --> SVC3
    CM2 --> SVC2
    CM2 --> SVC3
    CT1 --> SVC2
    CT2 --> SVC2
    
    LM1 --> SVC1
    LM1 --> SVC3
    LM2 --> SVC2
    LM2 --> SVC3
```

**Sources**: Diagram 2 and Diagram 3 from architecture overview

### Memory Type Patterns

Zep integrations follow consistent naming patterns based on memory scope:

| Class Suffix | Memory Scope | Zep API | Description |
|--------------|--------------|---------|-------------|
| `*UserMemory` / `*UserStorage` / `*UserAgent` | User-specific | Thread API + User API | Stores conversation history and personal knowledge in user-scoped threads |
| `*GraphMemory` / `*GraphStorage` / `*GraphAgent` | Shared organizational | Graph API + User API | Stores shared knowledge accessible across users |

**Sources**: Diagram 2 from architecture overview

## Common Integration Patterns

### Thread API Usage

All integrations use the **Thread API** for storing and retrieving conversation history. Each user session typically maps to a unique thread identified by a `session_id`:

- **User threads** store chronological message history
- **Messages** are added to threads during agent interactions
- **Retrieval** pulls relevant historical context for subsequent interactions

**Sources**: Diagram 3 from architecture overview

### Graph API Usage

The **Graph API** enables integrations to work with Zep's temporal knowledge graph:

- **User graphs** maintain personal knowledge about individual users
- **Shared graphs** store organizational knowledge accessible to multiple users
- **Custom ontologies** define domain-specific entity types and relationships
- **Episodes** group related facts with temporal validity

**Sources**: Diagram 2 from architecture overview, [README.md:25-33]()

### User API Usage

The **User API** manages identity and associates memory with specific users:

- **User IDs** link threads and graphs to individuals
- **Metadata** stores user-specific attributes
- **Isolation** ensures proper memory scoping

**Sources**: Diagram 3 from architecture overview

## Installation and Distribution

### Installing Integration Packages

Integration packages are distributed via PyPI and can be installed using standard Python package managers:

```bash
# AutoGen integration
pip install zep-autogen

# CrewAI integration
pip install zep-crewai

# LiveKit integration
pip install zep-livekit
```

All packages require the Zep Python SDK as a dependency, which is automatically installed:

```bash
pip install zep-cloud
```

**Sources**: [README.md:44-48]()

### Workspace Development

For contributors working on integration packages, the repository uses UV workspace management:

```bash
# Sync all workspace packages
uv sync

# Add dependency to specific integration
uv add --project integration/autogen <package>

# Run tests for integration
uv run --project integration/autogen pytest
```

**Sources**: [README.md:70-128]()

## Repository Structure

Integration packages are organized in the repository under the `integration/` directory:

| Directory | Package | Purpose |
|-----------|---------|---------|
| `integration/autogen/` | `zep-autogen` | AutoGen framework integration |
| `integration/crewai/` | `zep-crewai` | CrewAI framework integration |
| `integration/livekit/` | `zep-livekit` | LiveKit voice agent integration |

Each integration follows a standard structure:

```
integration/{framework}/
├── src/zep_{framework}/     # Package source code
├── tests/                   # Test files
└── pyproject.toml          # Package configuration
```

**Sources**: [README.md:104-128]()

## Related Documentation

- **Core Platform**: See [Core Platform](#2) for information about Zep Cloud and the Graphiti temporal knowledge graph
- **Client SDKs**: See [Client SDKs](#3) for documentation on the Python, TypeScript, and Go SDKs
- **Development Guide**: See [Integration Package Development](#7.2) for creating new integrations
- **CI/CD**: See [CI/CD Workflows](#7.3) for automated testing and release processes

**Sources**: [README.md:1-155]()

---

# Page: AutoGen Integration

# AutoGen Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integrations/python/zep_autogen/README.md](integrations/python/zep_autogen/README.md)
- [integrations/python/zep_autogen/examples/autogen_basic.py](integrations/python/zep_autogen/examples/autogen_basic.py)
- [integrations/python/zep_autogen/pyproject.toml](integrations/python/zep_autogen/pyproject.toml)
- [integrations/python/zep_autogen/src/zep_autogen/__init__.py](integrations/python/zep_autogen/src/zep_autogen/__init__.py)
- [integrations/python/zep_autogen/src/zep_autogen/memory.py](integrations/python/zep_autogen/src/zep_autogen/memory.py)
- [integrations/python/zep_autogen/tests/test_basic.py](integrations/python/zep_autogen/tests/test_basic.py)

</details>



This document covers the Zep AutoGen integration, which provides persistent memory capabilities and knowledge graph tools for Microsoft AutoGen agents. The integration includes two memory implementations and pre-built tools that enable agents to store and retrieve conversation context, facts, and structured knowledge.

For information about other AI framework integrations, see [CrewAI Integration](#3.1) and [LiveKit Integration](#3.3). For general memory system concepts, see [Memory Systems](#2.2).

## Architecture Overview

The AutoGen integration provides two primary capabilities through specialized classes that implement AutoGen's standard interfaces:

### AutoGen Integration Architecture

```mermaid
graph TB
    subgraph "AutoGen Framework"
        AgentChat[AssistantAgent]
        Memory[Memory Interface]
        Tools[FunctionTool Interface]
    end
    
    subgraph "Zep AutoGen Package"
        ZepUserMemory["ZepUserMemory<br/>memory.py"]
        ZepGraphMemory["ZepGraphMemory<br/>graph_memory.py"]
        CreateSearchTool["create_search_graph_tool<br/>tools.py"]
        CreateAddTool["create_add_graph_data_tool<br/>tools.py"]
    end
    
    subgraph "Core Functions"
        SearchMemory["search_memory()<br/>tools.py:17"]
        AddGraphData["add_graph_data()<br/>tools.py:114"]
    end
    
    subgraph "Zep Cloud Platform"
        ThreadAPI["Thread API<br/>Conversation History"]
        GraphAPI["Graph API<br/>Knowledge Storage"]
        UserAPI["User API<br/>User Management"]
    end
    
    AgentChat --> Memory
    AgentChat --> Tools
    Memory --> ZepUserMemory
    Memory --> ZepGraphMemory
    Tools --> CreateSearchTool
    Tools --> CreateAddTool
    
    CreateSearchTool --> SearchMemory
    CreateAddTool --> AddGraphData
    
    ZepUserMemory --> ThreadAPI
    ZepUserMemory --> GraphAPI
    ZepGraphMemory --> GraphAPI
    SearchMemory --> GraphAPI
    AddGraphData --> GraphAPI
```

Sources: [integrations/python/zep_autogen/src/zep_autogen/__init__.py:1-24](), [integrations/python/zep_autogen/src/zep_autogen/memory.py:25-36](), [integrations/python/zep_autogen/src/zep_autogen/graph_memory.py:26-36](), [integrations/python/zep_autogen/src/zep_autogen/tools.py:175-213]()

## Memory System

The integration provides two memory implementations that integrate with AutoGen's `Memory` interface:

### Memory Implementation Architecture

```mermaid
graph LR
    subgraph "AutoGen Memory Interface"
        MemoryInterface[Memory Interface]
        MemoryContent[MemoryContent]
        MemoryQueryResult[MemoryQueryResult]
        UpdateContextResult[UpdateContextResult]
    end
    
    subgraph "ZepUserMemory Implementation"
        ZUM_add["add()<br/>memory.py:69"]
        ZUM_query["query()<br/>memory.py:139"]
        ZUM_update["update_context()<br/>memory.py:226"]
        ZUM_thread_id["_thread_id"]
        ZUM_user_id["_user_id"]
    end
    
    subgraph "ZepGraphMemory Implementation"
        ZGM_add["add()<br/>graph_memory.py:72"]
        ZGM_query["query()<br/>graph_memory.py:176"]
        ZGM_update["update_context()<br/>graph_memory.py:273"]
        ZGM_graph_id["_graph_id"]
        ZGM_search_filters["_search_filters"]
    end
    
    subgraph "Storage Routing"
        MetadataType["metadata.type"]
        MessageStorage["Thread Messages"]
        DataStorage["Graph Data"]
    end
    
    MemoryInterface --> ZUM_add
    MemoryInterface --> ZUM_query
    MemoryInterface --> ZUM_update
    MemoryInterface --> ZGM_add
    MemoryInterface --> ZGM_query
    MemoryInterface --> ZGM_update
    
    ZUM_add --> MetadataType
    ZGM_add --> MetadataType
    MetadataType -->|"type='message'"| MessageStorage
    MetadataType -->|"type='data'"| DataStorage
```

Sources: [integrations/python/zep_autogen/src/zep_autogen/memory.py:25-313](), [integrations/python/zep_autogen/src/zep_autogen/graph_memory.py:26-325]()

### ZepUserMemory

The `ZepUserMemory` class implements thread-based conversational memory with automatic context injection:

| Method | Purpose | Storage Target |
|--------|---------|----------------|
| `add()` | Store memory content | Thread messages or user graph |
| `query()` | Search user's graph | User graph search |
| `update_context()` | Inject context into conversation | Thread context + recent messages |
| `clear()` | Delete thread | Thread deletion |

The class routes storage based on `metadata.type`:
- `type="message"`: Stored in thread using `client.thread.add_messages()`
- `type="data"`: Stored in user graph using `client.graph.add(user_id=...)`

Sources: [integrations/python/zep_autogen/src/zep_autogen/memory.py:37-63](), [integrations/python/zep_autogen/src/zep_autogen/memory.py:96-137]()

### ZepGraphMemory

The `ZepGraphMemory` class implements graph-based knowledge storage with intelligent context retrieval:

| Property | Type | Purpose |
|----------|------|---------|
| `_graph_id` | str | Target graph identifier |
| `_search_filters` | SearchFilters | Optional search constraints |
| `_facts_limit` | int | Maximum facts to retrieve (default: 20) |
| `_entity_limit` | int | Maximum entities to retrieve (default: 5) |

The class provides automatic context injection by:
1. Retrieving recent episodes from the graph [integrations/python/zep_autogen/src/zep_autogen/graph_memory.py:222-232]()
2. Performing parallel searches for edges and nodes [integrations/python/zep_autogen/src/zep_autogen/graph_memory.py:234-253]()
3. Composing context using `compose_context_string()` [integrations/python/zep_autogen/src/zep_autogen/graph_memory.py:266]()

Sources: [integrations/python/zep_autogen/src/zep_autogen/graph_memory.py:38-70](), [integrations/python/zep_autogen/src/zep_autogen/graph_memory.py:221-271]()

## Tool System

The integration provides AutoGen-compatible tools for graph operations:

### Tool Creation and Binding

```mermaid
graph TD
    subgraph "Tool Factory Functions"
        CreateSearch["create_search_graph_tool()<br/>tools.py:175"]
        CreateAdd["create_add_graph_data_tool()<br/>tools.py:216"]
    end
    
    subgraph "Parameter Binding"
        GraphID["graph_id parameter"]
        UserID["user_id parameter"]
        Validation["Parameter Validation<br/>tools.py:192-198"]
    end
    
    subgraph "Bound Tool Functions"
        BoundSearch["bound_search_memory()<br/>tools.py:200"]
        BoundAdd["bound_add_memory_data()<br/>tools.py:241"]
    end
    
    subgraph "Core Operations"
        SearchOp["search_memory()<br/>tools.py:17"]
        AddOp["add_graph_data()<br/>tools.py:114"]
    end
    
    subgraph "AutoGen Integration"
        FunctionTool["FunctionTool"]
        AgentTools["agent.tools"]
    end
    
    CreateSearch --> Validation
    CreateAdd --> Validation
    Validation --> BoundSearch
    Validation --> BoundAdd
    BoundSearch --> SearchOp
    BoundAdd --> AddOp
    BoundSearch --> FunctionTool
    BoundAdd --> FunctionTool
    FunctionTool --> AgentTools
    
    GraphID --> Validation
    UserID --> Validation
```

Sources: [integrations/python/zep_autogen/src/zep_autogen/tools.py:175-250]()

### Tool Functions

#### search_memory()

Searches Zep storage with flexible targeting:

| Parameter | Type | Description |
|-----------|------|-------------|
| `query` | str | Search query string |
| `graph_id` | str \| None | Graph ID for shared knowledge |
| `user_id` | str \| None | User ID for personal knowledge |
| `limit` | int | Maximum results (default: 10) |
| `scope` | str \| None | Search scope: 'edges', 'nodes', 'episodes' |

Returns structured results with metadata for edges, nodes, and episodes [integrations/python/zep_autogen/src/zep_autogen/tools.py:67-104]().

#### add_graph_data()

Adds data to Zep storage with type specification:

| Parameter | Type | Description |
|-----------|------|-------------|
| `data` | str | Content to store |
| `graph_id` | str \| None | Target graph |
| `user_id` | str \| None | Target user |
| `data_type` | str | Data type: 'text', 'json', 'message' |

Sources: [integrations/python/zep_autogen/src/zep_autogen/tools.py:114-172]()

## Integration Patterns

### Memory Integration Pattern

```python
# Basic setup from examples/autogen_basic.py:39
memory = ZepUserMemory(
    client=zep_client, 
    thread_id=thread_id, 
    user_id=user_id
)

agent = AssistantAgent(
    name="MemoryAwareAssistant",
    model_client=model_client,
    memory=[memory]  # AutoGen memory interface
)
```

### Tool Integration Pattern

```python
# Tool creation from examples/autogen_tools_full.py:32-33
search_tool = create_search_graph_tool(zep_client, user_id=user_id)
add_tool = create_add_graph_data_tool(zep_client, user_id=user_id)

agent = AssistantAgent(
    name="KnowledgeAssistant",
    model_client=model_client,
    tools=[search_tool, add_tool],
    reflect_on_tool_use=True  # Required for natural responses
)
```

Sources: [integrations/python/zep_autogen/examples/autogen_basic.py:39-46](), [integrations/python/zep_autogen/examples/autogen_tools_full.py:32-43]()

## Configuration

### Package Dependencies

The integration requires specific AutoGen and Zep packages:

| Package | Version | Purpose |
|---------|---------|---------|
| `autogen-agentchat` | >=0.6.1 | Core agent framework |
| `autogen-ext[azure,openai]` | >=0.6.1 | Model client extensions |
| `zep-cloud` | >=3.3.0 | Zep Cloud SDK |

Sources: [integrations/python/zep_autogen/pyproject.toml:7-15]()

### Environment Variables

Required environment configuration:

```bash
export ZEP_API_KEY="your-zep-api-key"
```

Sources: [integrations/python/zep_autogen/README.md:101-102]()

### Memory Configuration Options

#### ZepUserMemory Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `client` | AsyncZep | Required | Zep client instance |
| `user_id` | str | Required | User identifier |
| `thread_id` | str \| None | None | Thread identifier (auto-generated if None) |
| `thread_context_mode` | Literal["basic", "summary"] | "summary" | Context retrieval mode |

#### ZepGraphMemory Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `client` | AsyncZep | Required | Zep client instance |
| `graph_id` | str | Required | Graph identifier |
| `search_filters` | SearchFilters \| None | None | Search constraints |
| `facts_limit` | int | 20 | Maximum facts to retrieve |
| `entity_limit` | int | 5 | Maximum entities to retrieve |

Sources: [integrations/python/zep_autogen/src/zep_autogen/memory.py:37-64](), [integrations/python/zep_autogen/src/zep_autogen/graph_memory.py:38-70]()

## Examples

The integration includes several example implementations:

| Example | Purpose | Key Features |
|---------|---------|--------------|
| `autogen_basic.py` | Basic memory usage | Thread creation, message storage, context injection |
| `autogen_graph.py` | Graph memory with ontology | Entity definitions, structured knowledge storage |
| `autogen_tools_search.py` | Search-only tools | Knowledge base querying |
| `autogen_tools_full.py` | Complete tool integration | Search and add operations |

### Graph Memory with Ontology

The graph memory example demonstrates structured entity definition:

```python
# Entity models from examples/autogen_graph.py:16-48
class ProgrammingLanguage(EntityModel):
    paradigm: EntityText = Field(description="programming paradigm")
    use_case: EntityText = Field(description="primary use cases")

# Ontology setup
await zep_client.graph.set_ontology(
    entities={"ProgrammingLanguage": ProgrammingLanguage}
)
```

Sources: [integrations/python/zep_autogen/examples/autogen_basic.py:1-98](), [integrations/python/zep_autogen/examples/autogen_graph.py:16-48](), [integrations/python/zep_autogen/examples/autogen_tools_search.py:1-91](), [integrations/python/zep_autogen/examples/autogen_tools_full.py:1-96]()

---

# Page: CrewAI Integration

# CrewAI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integrations/python/zep_crewai/README.md](integrations/python/zep_crewai/README.md)
- [integrations/python/zep_crewai/examples/crewai_graph.py](integrations/python/zep_crewai/examples/crewai_graph.py)
- [integrations/python/zep_crewai/examples/crewai_tools.py](integrations/python/zep_crewai/examples/crewai_tools.py)
- [integrations/python/zep_crewai/examples/crewai_user.py](integrations/python/zep_crewai/examples/crewai_user.py)
- [integrations/python/zep_crewai/examples/test_context_mock.py](integrations/python/zep_crewai/examples/test_context_mock.py)
- [integrations/python/zep_crewai/pyproject.toml](integrations/python/zep_crewai/pyproject.toml)
- [integrations/python/zep_crewai/src/zep_crewai/__init__.py](integrations/python/zep_crewai/src/zep_crewai/__init__.py)
- [integrations/python/zep_crewai/src/zep_crewai/graph_storage.py](integrations/python/zep_crewai/src/zep_crewai/graph_storage.py)
- [integrations/python/zep_crewai/src/zep_crewai/memory.py](integrations/python/zep_crewai/src/zep_crewai/memory.py)
- [integrations/python/zep_crewai/src/zep_crewai/tools.py](integrations/python/zep_crewai/src/zep_crewai/tools.py)
- [integrations/python/zep_crewai/src/zep_crewai/user_storage.py](integrations/python/zep_crewai/src/zep_crewai/user_storage.py)
- [integrations/python/zep_crewai/src/zep_crewai/utils.py](integrations/python/zep_crewai/src/zep_crewai/utils.py)
- [integrations/python/zep_crewai/tests/test_graph_storage.py](integrations/python/zep_crewai/tests/test_graph_storage.py)
- [integrations/python/zep_crewai/tests/test_user_storage.py](integrations/python/zep_crewai/tests/test_user_storage.py)

</details>



This document covers Zep's integration package for CrewAI, which enables CrewAI agents to leverage Zep's memory platform for persistent storage, knowledge graphs, and intelligent tool usage. The integration provides two storage implementations (`ZepUserStorage` and `ZepGraphStorage`) and specialized tools that allow agents to search and add data to Zep's temporal knowledge graphs.

For information about Zep's core memory systems and temporal knowledge graph architecture, see [System Architecture](#2). For details about other AI framework integrations, see [AutoGen Integration](#3.2) and [LiveKit Integration](#3.3).

## Integration Architecture

The CrewAI integration operates through CrewAI's `ExternalMemory` system, providing specialized storage implementations and tools that connect to Zep Cloud via the `zep-cloud` Python SDK.

### Component Overview

```mermaid
graph TB
    subgraph "CrewAI Framework"
        Agent["Agent"]
        Crew["Crew"]
        ExternalMemory["ExternalMemory"]
        BaseTool["BaseTool"]
    end
    
    subgraph "Zep CrewAI Integration"
        ZepUserStorage["ZepUserStorage"]
        ZepGraphStorage["ZepGraphStorage"]
        ZepSearchTool["ZepSearchTool"]
        ZepAddDataTool["ZepAddDataTool"]
    end
    
    subgraph "Zep Cloud API"
        ZepClient["Zep(client)"]
        ThreadAPI["client.thread"]
        GraphAPI["client.graph"]
        UserAPI["client.user"]
    end
    
    subgraph "Storage Routing"
        MessageType["metadata.type='message'"]
        JsonType["metadata.type='json'"]
        TextType["metadata.type='text'"]
    end
    
    Agent --> BaseTool
    Agent --> ExternalMemory
    Crew --> ExternalMemory
    
    ExternalMemory --> ZepUserStorage
    ExternalMemory --> ZepGraphStorage
    
    BaseTool --> ZepSearchTool
    BaseTool --> ZepAddDataTool
    
    ZepUserStorage --> ZepClient
    ZepGraphStorage --> ZepClient
    ZepSearchTool --> ZepClient
    ZepAddDataTool --> ZepClient
    
    ZepClient --> ThreadAPI
    ZepClient --> GraphAPI
    ZepClient --> UserAPI
    
    MessageType --> ThreadAPI
    JsonType --> GraphAPI
    TextType --> GraphAPI
```

Sources: [integrations/python/zep_crewai/src/zep_crewai/user_storage.py:1-209](), [integrations/python/zep_crewai/src/zep_crewai/graph_storage.py:1-148](), [integrations/python/zep_crewai/src/zep_crewai/tools.py:1-319]()

## Storage Implementations

The integration provides two storage classes that implement CrewAI's `Storage` interface, each optimized for different use cases.

### ZepUserStorage

`ZepUserStorage` manages user-specific memories and conversations, routing data between thread storage and user graphs based on content type.

```mermaid
graph TB
    subgraph "ZepUserStorage Class"
        ZUS_init["__init__(client, user_id, thread_id, mode)"]
        ZUS_save["save(value, metadata)"]
        ZUS_search["search(query, limit)"]
        ZUS_get_context["get_context()"]
    end
    
    subgraph "Storage Routing Logic"
        MetadataCheck{"metadata.type"}
        MessageRoute["type='message'"]
        DataRoute["type='json'|'text'"]
    end
    
    subgraph "Zep APIs"
        ThreadMessages["client.thread.add_messages()"]
        ThreadContext["client.thread.get_user_context()"]
        UserGraph["client.graph.add(user_id=...)"]
        GraphSearch["client.graph.search(user_id=...)"]
    end
    
    ZUS_save --> MetadataCheck
    MetadataCheck --> MessageRoute
    MetadataCheck --> DataRoute
    
    MessageRoute --> ThreadMessages
    DataRoute --> UserGraph
    
    ZUS_search --> GraphSearch
    ZUS_get_context --> ThreadContext
```

Key properties and methods:
- `user_id`: Required user identifier for Zep user storage
- `thread_id`: Required thread identifier for conversation context  
- `mode`: Context retrieval mode (`"summary"` or `"basic"`)
- `search_filters`: Optional filters for graph search operations
- `facts_limit`/`entity_limit`: Control context composition limits

Sources: [integrations/python/zep_crewai/src/zep_crewai/user_storage.py:18-209](), [integrations/python/zep_crewai/tests/test_user_storage.py:12-381]()

### ZepGraphStorage

`ZepGraphStorage` manages generic knowledge graphs for shared organizational knowledge, storing all data in graph format.

```mermaid
graph TB
    subgraph "ZepGraphStorage Class"
        ZGS_init["__init__(client, graph_id, search_filters)"]
        ZGS_save["save(value, metadata)"]
        ZGS_search["search(query, limit)"]
    end
    
    subgraph "Graph Operations"
        GraphAdd["client.graph.add(graph_id=...)"]
        GraphSearchEdges["client.graph.search(scope='edges')"]
        GraphSearchNodes["client.graph.search(scope='nodes')"]
        GraphSearchEpisodes["client.graph.search(scope='episodes')"]
    end
    
    subgraph "Context Composition"
        ParallelSearch["ThreadPoolExecutor(max_workers=3)"]
        ComposeContext["compose_context_string()"]
    end
    
    ZGS_save --> GraphAdd
    ZGS_search --> ParallelSearch
    
    ParallelSearch --> GraphSearchEdges
    ParallelSearch --> GraphSearchNodes
    ParallelSearch --> GraphSearchEpisodes
    
    GraphSearchEdges --> ComposeContext
    GraphSearchNodes --> ComposeContext
    GraphSearchEpisodes --> ComposeContext
```

Key properties:
- `graph_id`: Required identifier for the knowledge graph
- `search_filters`: Optional `SearchFilters` for constraining search scope
- `facts_limit`/`entity_limit`: Limits for context composition

Sources: [integrations/python/zep_crewai/src/zep_crewai/graph_storage.py:18-148](), [integrations/python/zep_crewai/tests/test_graph_storage.py:12-239]()

## Tool Integration

The integration provides two specialized tools that agents can use to interact with Zep storage directly.

### Search and Add Data Tools

| Tool Class | Purpose | Key Methods | Binding |
|------------|---------|-------------|---------|
| `ZepSearchTool` | Search Zep memory storage | `_run(query, limit, scope)` | Bound to `graph_id` or `user_id` |
| `ZepAddDataTool` | Add data to Zep storage | `_run(data, data_type)` | Bound to `graph_id` or `user_id` |

```mermaid
graph TB
    subgraph "Tool Creation Functions"
        CreateSearchTool["create_search_tool(client, graph_id=None, user_id=None)"]
        CreateAddTool["create_add_data_tool(client, graph_id=None, user_id=None)"]
    end
    
    subgraph "Tool Classes"
        ZepSearchTool_class["ZepSearchTool"]
        ZepAddDataTool_class["ZepAddDataTool"]
    end
    
    subgraph "Input Schemas"
        SearchMemoryInput["SearchMemoryInput"]
        AddGraphDataInput["AddGraphDataInput"]
    end
    
    subgraph "Agent Integration"
        AgentTools["Agent(tools=[search_tool, add_tool])"]
    end
    
    CreateSearchTool --> ZepSearchTool_class
    CreateAddTool --> ZepAddDataTool_class
    
    ZepSearchTool_class --> SearchMemoryInput
    ZepAddDataTool_class --> AddGraphDataInput
    
    ZepSearchTool_class --> AgentTools
    ZepAddDataTool_class --> AgentTools
```

Sources: [integrations/python/zep_crewai/src/zep_crewai/tools.py:281-319](), [integrations/python/zep_crewai/examples/crewai_tools.py:54-96]()

## Data Flow and Routing

The integration implements intelligent data routing based on `metadata.type` to determine the appropriate storage destination.

### Storage Routing Logic

```mermaid
flowchart TD
    SaveCall["save(value, metadata)"]
    TypeCheck{"metadata.type"}
    
    MessageType["type='message'"]
    JsonType["type='json'"]
    TextType["type='text'"]
    DefaultText["Default: 'text'"]
    
    ThreadStorage["Thread Storage"]
    GraphStorage["Graph Storage"]
    
    ThreadAdd["client.thread.add_messages()"]
    GraphAdd["client.graph.add()"]
    
    SaveCall --> TypeCheck
    TypeCheck --> MessageType
    TypeCheck --> JsonType
    TypeCheck --> TextType
    TypeCheck --> DefaultText
    
    MessageType --> ThreadStorage
    JsonType --> GraphStorage
    TextType --> GraphStorage
    DefaultText --> GraphStorage
    
    ThreadStorage --> ThreadAdd
    GraphStorage --> GraphAdd
```

### Search and Context Retrieval

Both storage implementations use parallel search strategies but with different targets:

| Storage Type | Search Target | Context Method | Parallel Scopes |
|--------------|---------------|----------------|-----------------|
| `ZepUserStorage` | User graph + Thread context | `search_graph_and_compose_context()` | edges, nodes, episodes |
| `ZepGraphStorage` | Named graph | `search_graph_and_compose_context()` | edges, nodes, episodes |

Sources: [integrations/python/zep_crewai/src/zep_crewai/user_storage.py:70-124](), [integrations/python/zep_crewai/src/zep_crewai/graph_storage.py:61-97](), [integrations/python/zep_crewai/src/zep_crewai/utils.py:13-139]()

## Usage Patterns

### Basic Setup with ExternalMemory

```python
# From examples/crewai_user.py
from zep_cloud.client import Zep
from zep_crewai import ZepUserStorage
from crewai.memory.external.external_memory import ExternalMemory

zep_client = Zep(api_key=api_key)
user_storage = ZepUserStorage(
    client=zep_client,
    user_id="alice_123",
    thread_id="project_456",
    mode="summary"
)
external_memory = ExternalMemory(storage=user_storage)
```

### Tool-Equipped Agents

```python
# From examples/crewai_tools.py
from zep_crewai import create_search_tool, create_add_data_tool

user_search_tool = create_search_tool(zep_client, user_id=user_id)
graph_add_tool = create_add_data_tool(zep_client, graph_id=graph_id)

agent = Agent(
    role="Knowledge Assistant",
    tools=[user_search_tool, graph_add_tool],
    llm="gpt-4o-mini"
)
```

Sources: [integrations/python/zep_crewai/examples/crewai_user.py:71-77](), [integrations/python/zep_crewai/examples/crewai_tools.py:54-75]()

## Configuration Options

### Storage Parameters

| Parameter | ZepUserStorage | ZepGraphStorage | Description |
|-----------|----------------|-----------------|-------------|
| `client` | Required | Required | `Zep` client instance |
| `user_id` | Required | N/A | User identifier for user-specific storage |
| `thread_id` | Required | N/A | Thread identifier for conversation context |
| `graph_id` | N/A | Required | Graph identifier for shared knowledge |
| `search_filters` | Optional | Optional | `SearchFilters` for constraining searches |
| `facts_limit` | Optional (20) | Optional (20) | Max facts for context composition |
| `entity_limit` | Optional (5) | Optional (5) | Max entities for context composition |
| `mode` | Optional (`"summary"`) | N/A | Thread context mode (`"summary"` or `"basic"`) |

### Tool Parameters

Tools are bound at creation time using factory functions:

```python
# Graph-bound tools
search_tool = create_search_tool(client, graph_id="knowledge_base")
add_tool = create_add_data_tool(client, graph_id="knowledge_base")

# User-bound tools  
search_tool = create_search_tool(client, user_id="user_123")
add_tool = create_add_data_tool(client, user_id="user_123")
```

Sources: [integrations/python/zep_crewai/src/zep_crewai/user_storage.py:26-49](), [integrations/python/zep_crewai/src/zep_crewai/graph_storage.py:26-44](), [integrations/python/zep_crewai/README.md:286-313]()

## Integration with CrewAI Memory System

The integration leverages CrewAI's `ExternalMemory` class to provide seamless memory access to agents and crews.

### Memory Access Flow

```mermaid
sequenceDiagram
    participant Agent
    participant ExternalMemory
    participant ZepStorage
    participant ZepClient
    participant ZepCloud
    
    Agent->>ExternalMemory: Task execution triggers memory access
    ExternalMemory->>ZepStorage: search(query, limit)
    ZepStorage->>ZepClient: graph.search() parallel calls
    ZepClient->>ZepCloud: API requests (edges, nodes, episodes)
    ZepCloud-->>ZepClient: Search results
    ZepClient-->>ZepStorage: Combined results
    ZepStorage->>ZepStorage: compose_context_string()
    ZepStorage-->>ExternalMemory: Formatted context
    ExternalMemory-->>Agent: Context injected into prompt
```

Sources: [integrations/python/zep_crewai/src/zep_crewai/utils.py:54-139](), [integrations/python/zep_crewai/examples/test_context_mock.py:15-110]()

---

# Page: LiveKit Voice Agents

# LiveKit Voice Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [integrations/python/zep_livekit/examples/full-example/.env.example](integrations/python/zep_livekit/examples/full-example/.env.example)
- [integrations/python/zep_livekit/examples/full-example/README.md](integrations/python/zep_livekit/examples/full-example/README.md)
- [integrations/python/zep_livekit/examples/full-example/conversations.json](integrations/python/zep_livekit/examples/full-example/conversations.json)
- [integrations/python/zep_livekit/examples/full-example/populate_memory.py](integrations/python/zep_livekit/examples/full-example/populate_memory.py)
- [integrations/python/zep_livekit/examples/full-example/requirements.txt](integrations/python/zep_livekit/examples/full-example/requirements.txt)
- [integrations/python/zep_livekit/examples/full-example/user_data.json](integrations/python/zep_livekit/examples/full-example/user_data.json)
- [integrations/python/zep_livekit/examples/full-example/zep_graph_voice_agent.py](integrations/python/zep_livekit/examples/full-example/zep_graph_voice_agent.py)
- [integrations/python/zep_livekit/examples/full-example/zep_voice_agent.py](integrations/python/zep_livekit/examples/full-example/zep_voice_agent.py)

</details>



## Purpose and Scope

The `zep-livekit` integration package provides memory-enabled voice agents for LiveKit's real-time communication platform. This integration enables voice agents to maintain persistent conversation history and knowledge across sessions through Zep's memory APIs.

This document covers the LiveKit voice agent implementations (`ZepUserAgent` and `ZepGraphAgent`), their configuration, and usage patterns. For information about other AI framework integrations, see AutoGen Integration ([#4.1](#4.1)) and CrewAI Integration ([#4.2](#4.2)). For general memory concepts, see Memory Systems ([#2.2](#2.2)).

---

## Architecture Overview

The LiveKit integration connects three primary systems: LiveKit's agent framework, OpenAI's language models and speech services, and Zep's memory services. The integration provides two agent implementations that handle memory operations during voice conversations.

### System Components

```mermaid
graph TB
    subgraph "LiveKit Agent Framework"
        JOB["agents.JobContext"]
        SESSION["agents.AgentSession"]
        ROOM["LiveKit Room"]
    end
    
    subgraph "Speech Processing"
        STT["openai.STT()"]
        TTS["openai.TTS()"]
        VAD["silero.VAD"]
        LLM["openai.LLM()"]
    end
    
    subgraph "Zep Integration Agents"
        UAGENT["ZepUserAgent"]
        GAGENT["ZepGraphAgent"]
    end
    
    subgraph "Zep Cloud APIs"
        ZCLIENT["AsyncZep client"]
        UAPI["User API"]
        TAPI["Thread API"]
        GAPI["Graph API"]
    end
    
    JOB -->|"ctx.connect()"| ROOM
    JOB -->|"creates"| SESSION
    SESSION -->|"stt"| STT
    SESSION -->|"tts"| TTS
    SESSION -->|"vad"| VAD
    SESSION -->|"llm"| LLM
    SESSION -->|"agent"| UAGENT
    SESSION -->|"agent"| GAGENT
    
    UAGENT -->|"uses"| ZCLIENT
    GAGENT -->|"uses"| ZCLIENT
    ZCLIENT -->|"manages users"| UAPI
    ZCLIENT -->|"stores conversations"| TAPI
    ZCLIENT -->|"maintains knowledge"| GAPI
    
    STT -->|"transcribes"| UAGENT
    UAGENT -->|"generates"| LLM
    LLM -->|"speaks"| TTS
    TTS -->|"plays in"| ROOM
```

**Sources:** [integrations/python/zep_livekit/examples/full-example/zep_voice_agent.py:20-66](), [integrations/python/zep_livekit/examples/full-example/zep_graph_voice_agent.py:35-94]()

---

## Agent Implementations

The integration provides two agent classes that implement different memory strategies for voice interactions.

### ZepUserAgent

`ZepUserAgent` maintains user-specific conversation threads and personal knowledge graphs. Each conversation session creates a new thread associated with a specific user.

| Configuration Parameter | Type | Purpose |
|------------------------|------|---------|
| `zep_client` | `AsyncZep` | Zep Cloud client instance |
| `user_id` | `str` | Unique identifier for the user |
| `thread_id` | `str` | Unique identifier for the conversation thread |
| `user_message_name` | `str` | Display name for user messages |
| `assistant_message_name` | `str` | Display name for assistant messages |
| `instructions` | `str` | System prompt for the agent |

**Initialization Pattern:**

```mermaid
sequenceDiagram
    participant EP as "entrypoint()"
    participant ZC as "AsyncZep client"
    participant UA as "User API"
    participant TA as "Thread API"
    participant AG as "ZepUserAgent"
    
    EP->>ZC: "Initialize with API key"
    EP->>UA: "user.get(user_id) or user.add()"
    EP->>TA: "thread.create(thread_id, user_id)"
    EP->>AG: "ZepUserAgent(...)"
    AG->>ZC: "Stores zep_client reference"
    Note over AG: "Agent ready for session"
```

**Sources:** [integrations/python/zep_livekit/examples/full-example/zep_voice_agent.py:54-62](), [integrations/python/zep_livekit/examples/full-example/zep_voice_agent.py:23-41]()

### ZepGraphAgent

`ZepGraphAgent` uses shared knowledge graphs with custom ontologies. This agent supports more sophisticated memory retrieval with entity and relationship filtering.

| Configuration Parameter | Type | Purpose |
|------------------------|------|---------|
| `zep_client` | `AsyncZep` | Zep Cloud client instance |
| `graph_id` | `str` | Unique identifier for the graph |
| `user_name` | `str` | Display name for the user |
| `facts_limit` | `int` | Maximum facts to retrieve (default: 10) |
| `entity_limit` | `int` | Maximum entities to retrieve (default: 5) |
| `episode_limit` | `int` | Maximum episodes to retrieve (default: 5) |
| `search_filters` | `SearchFilters` | Node/edge label filters for search |
| `reranker` | `str` | Reranking strategy (e.g., "rrf") |
| `instructions` | `str` | System prompt for the agent |

**Custom Ontology Definition:**

```mermaid
classDiagram
    class EntityModel {
        +EntityText field
    }
    class EdgeModel {
        +EntityText field
    }
    class Restaurant {
        +EntityText cuisine_type
        +EntityText dietary_accommodation
    }
    class RestaurantVisit {
        +EntityText restaurant_name
    }
    
    EntityModel <|-- Restaurant
    EdgeModel <|-- RestaurantVisit
    
    note for Restaurant "Custom entity type\nfor domain knowledge"
    note for RestaurantVisit "Custom edge type\nfor relationships"
```

**Sources:** [integrations/python/zep_livekit/examples/full-example/zep_graph_voice_agent.py:14-26](), [integrations/python/zep_livekit/examples/full-example/zep_graph_voice_agent.py:80-91]()

---

## Session Setup

Both agent types follow a standardized session setup pattern through LiveKit's agent framework.

### Core Setup Workflow

```mermaid
graph LR
    subgraph "Initialization"
        ENV["Load environment<br/>.env file"]
        CLIENT["AsyncZep client<br/>with API key"]
    end
    
    subgraph "Identity Setup"
        USER["Create/Get User<br/>user.get() or user.add()"]
        THREAD["Create Thread<br/>thread.create()"]
        GRAPH["Create/Get Graph<br/>graph.get() or graph.create()"]
    end
    
    subgraph "LiveKit Connection"
        CONNECT["ctx.connect()<br/>Join room"]
        SESSION["AgentSession<br/>STT, LLM, TTS, VAD"]
    end
    
    subgraph "Agent Creation"
        ZAGENT["ZepUserAgent or<br/>ZepGraphAgent"]
        START["session.start(agent, room)"]
    end
    
    ENV --> CLIENT
    CLIENT --> USER
    CLIENT --> GRAPH
    USER --> THREAD
    THREAD --> CONNECT
    GRAPH --> CONNECT
    CONNECT --> SESSION
    SESSION --> ZAGENT
    ZAGENT --> START
```

**Sources:** [integrations/python/zep_livekit/examples/full-example/zep_voice_agent.py:20-66](), [integrations/python/zep_livekit/examples/full-example/zep_graph_voice_agent.py:35-94]()

### AgentSession Configuration

The `agents.AgentSession` combines speech processing and language model components:

```mermaid
graph TB
    subgraph "AgentSession Components"
        AS["agents.AgentSession"]
        STT_C["stt: openai.STT()"]
        LLM_C["llm: openai.LLM(model)"]
        TTS_C["tts: openai.TTS(voice)"]
        VAD_C["vad: silero.VAD.load()"]
    end
    
    AS --> STT_C
    AS --> LLM_C
    AS --> TTS_C
    AS --> VAD_C
    
    STT_C -.->|"Transcribes audio<br/>to text"| PROC
    VAD_C -.->|"Detects when<br/>user speaking"| PROC
    LLM_C -.->|"Generates responses<br/>with memory context"| PROC
    TTS_C -.->|"Synthesizes speech<br/>from text"| PROC
    
    PROC["Processing Pipeline"]
```

**Common Configuration:**
- **STT:** `openai.STT()` - OpenAI speech-to-text for transcription
- **LLM:** `openai.LLM(model="gpt-5-nano-2025-08-07")` - Language model for response generation
- **TTS:** `openai.TTS(voice="alloy")` - OpenAI text-to-speech with specific voice
- **VAD:** `silero.VAD.load()` - Voice activity detection for turn-taking

**Sources:** [integrations/python/zep_livekit/examples/full-example/zep_voice_agent.py:47-52](), [integrations/python/zep_livekit/examples/full-example/zep_graph_voice_agent.py:67-72]()

---

## Memory Operation Patterns

### ZepUserAgent Memory Flow

```mermaid
sequenceDiagram
    participant U as "User (Voice)"
    participant STT as "openai.STT"
    participant ZUA as "ZepUserAgent"
    participant LLM as "openai.LLM"
    participant TH as "Thread API"
    participant GR as "Graph API"
    participant TTS as "openai.TTS"
    
    U->>STT: "Speaks"
    STT->>ZUA: "Transcribed text"
    ZUA->>TH: "Retrieve thread context"
    TH->>ZUA: "Previous messages + facts"
    ZUA->>GR: "Retrieve user graph context"
    GR->>ZUA: "Personal knowledge"
    ZUA->>LLM: "Prompt with context"
    LLM->>ZUA: "Generated response"
    ZUA->>TH: "Store user & assistant messages"
    ZUA->>GR: "Update knowledge graph"
    ZUA->>TTS: "Response text"
    TTS->>U: "Speaks response"
```

Each turn in the conversation results in:
1. Context retrieval from thread and user graph
2. Response generation with memory-augmented context
3. Storage of both user and assistant messages
4. Automatic knowledge graph updates

**Sources:** [integrations/python/zep_livekit/examples/full-example/zep_voice_agent.py:54-65]()

### ZepGraphAgent Memory Flow with Filtering

```mermaid
sequenceDiagram
    participant U as "User (Voice)"
    participant STT as "openai.STT"
    participant ZGA as "ZepGraphAgent"
    participant GR as "Graph API"
    participant LLM as "openai.LLM"
    participant TTS as "openai.TTS"
    
    U->>STT: "Speaks"
    STT->>ZGA: "Transcribed text"
    Note over ZGA: "Apply SearchFilters:<br/>node_labels, edge_labels"
    ZGA->>GR: "Search with filters"
    GR->>ZGA: "Facts, entities, episodes"
    Note over ZGA: "Respects limits:<br/>facts_limit, entity_limit,<br/>episode_limit"
    ZGA->>LLM: "Prompt with filtered context"
    LLM->>ZGA: "Generated response"
    ZGA->>GR: "Add conversation to graph"
    ZGA->>TTS: "Response text"
    TTS->>U: "Speaks response"
```

The `search_filters` parameter controls which knowledge is retrieved:

| Filter Component | Purpose | Example |
|-----------------|---------|---------|
| `node_labels` | Entity types to include | `["Restaurant"]` |
| `edge_labels` | Relationship types to include | `["RESTAURANT_VISIT"]` |
| `reranker` | Re-ranking strategy | `"rrf"` (reciprocal rank fusion) |

**Sources:** [integrations/python/zep_livekit/examples/full-example/zep_graph_voice_agent.py:74-91]()

---

## Environment Configuration

### Required Environment Variables

Both agent types require the following environment variables:

```mermaid
graph TB
    subgraph "API Keys"
        OAI["OPENAI_API_KEY<br/>OpenAI API access"]
        ZEP["ZEP_API_KEY<br/>Zep Cloud access"]
    end
    
    subgraph "LiveKit Configuration"
        URL["LIVEKIT_URL<br/>wss://project.livekit.cloud"]
        KEY["LIVEKIT_API_KEY<br/>API key"]
        SEC["LIVEKIT_API_SECRET<br/>API secret"]
    end
    
    subgraph "Agent Application"
        APP["zep_voice_agent.py or<br/>zep_graph_voice_agent.py"]
    end
    
    OAI --> APP
    ZEP --> APP
    URL --> APP
    KEY --> APP
    SEC --> APP
```

### Configuration File

The `.env` file should contain:

```
OPENAI_API_KEY=sk-...
ZEP_API_KEY=z_...
LIVEKIT_URL=wss://your-project.livekit.cloud
LIVEKIT_API_KEY=API...
LIVEKIT_API_SECRET=secret...
```

Validation occurs at startup:

```mermaid
graph LR
    START["Application Start"]
    CHECK["Validate env vars"]
    MISSING{"All vars<br/>present?"}
    ERROR["Print error & exit(1)"]
    RUN["Run agent"]
    
    START --> CHECK
    CHECK --> MISSING
    MISSING -->|"No"| ERROR
    MISSING -->|"Yes"| RUN
```

**Sources:** [integrations/python/zep_livekit/examples/full-example/zep_voice_agent.py:69-74](), [integrations/python/zep_livekit/examples/full-example/.env.example:1-6]()

---

## Memory Pre-population

The integration includes a utility for pre-populating user memory before voice interactions.

### populate_memory.py Workflow

```mermaid
graph TB
    START["populate_memory.py"]
    
    subgraph "Load Data"
        UD["user_data.json<br/>User profile info"]
        CONV["conversations.json<br/>Historical conversations"]
    end
    
    subgraph "Initialize Zep"
        CLIENT["Zep(api_key)"]
        GET["user.get(user_id)"]
        EXISTS{"User<br/>exists?"}
        ERROR["Throw error:<br/>User must exist first"]
    end
    
    subgraph "Populate Graph"
        LOOP1["For each user_data field"]
        ADD1["graph.add(user_id, data, type='json')"]
    end
    
    subgraph "Populate Threads"
        LOOP2["For each conversation"]
        THREAD["thread.create(thread_id, user_id)"]
        MSGS["Convert to Message objects"]
        ADD2["thread.add_messages(thread_id, messages)"]
    end
    
    START --> UD
    START --> CONV
    UD --> CLIENT
    CONV --> CLIENT
    CLIENT --> GET
    GET --> EXISTS
    EXISTS -->|"No"| ERROR
    EXISTS -->|"Yes"| LOOP1
    LOOP1 --> ADD1
    ADD1 --> LOOP2
    LOOP2 --> THREAD
    THREAD --> MSGS
    MSGS --> ADD2
```

### Data Structure Requirements

**user_data.json structure:**
```json
{
  "user": { "name": "...", "preferred_name": "...", ... },
  "user_health_info": { "daily_step_goal": 10000, ... },
  "user_device_settings": { "dark_mode": true, ... }
}
```

Each top-level key becomes a separate graph entry, added with `type="json"`.

**conversations.json structure:**
```json
[
  {
    "messages": [
      { "role": "user", "content": "..." },
      { "role": "assistant", "content": "..." }
    ]
  }
]
```

Each conversation creates a new thread with all messages added in sequence.

**Sources:** [integrations/python/zep_livekit/examples/full-example/populate_memory.py:20-77](), [integrations/python/zep_livekit/examples/full-example/user_data.json:1-24](), [integrations/python/zep_livekit/examples/full-example/conversations.json:1-194]()

---

## Complete Example Usage

### ZepUserAgent Example

The complete agent lifecycle with thread-based memory:

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant APP as "zep_voice_agent.py"
    participant ZC as "Zep Cloud"
    participant LK as "LiveKit Room"
    participant USER as "End User"
    
    DEV->>APP: "python zep_voice_agent.py dev"
    APP->>ZC: "Initialize AsyncZep client"
    APP->>ZC: "user.get() or user.add()"
    APP->>ZC: "thread.create(thread_id, user_id)"
    APP->>LK: "ctx.connect()"
    APP->>APP: "Create AgentSession with STT/LLM/TTS/VAD"
    APP->>APP: "Create ZepUserAgent"
    APP->>LK: "session.start(agent, room)"
    Note over APP,LK: "Agent ready and listening"
    
    USER->>LK: "Joins room at agents-playground.livekit.io"
    USER->>LK: "Speaks to agent"
    LK->>APP: "Audio stream"
    APP->>APP: "STT transcribes"
    APP->>ZC: "Retrieve context from thread & graph"
    APP->>APP: "LLM generates response"
    APP->>ZC: "Store messages"
    APP->>LK: "TTS speaks response"
    LK->>USER: "Audio playback"
```

**Key Constants:**
- `USER_ID = "John-1234"` - Persistent user identifier
- `THREAD_ID = f"conversation-{uuid.uuid4().hex[:8]}"` - Unique per session
- `USER_FIRST_NAME = "John"` - For message attribution

**Sources:** [integrations/python/zep_livekit/examples/full-example/zep_voice_agent.py:1-81]()

### ZepGraphAgent Example with Custom Ontology

The complete agent lifecycle with graph-based memory and custom schema:

```mermaid
graph TB
    subgraph "Define Ontology"
        REST["Restaurant(EntityModel)<br/>cuisine_type, dietary_accommodation"]
        VISIT["RestaurantVisit(EdgeModel)<br/>restaurant_name"]
    end
    
    subgraph "Initialize Graph"
        CREATE["graph.create(graph_id)"]
        ONTO["graph.set_ontology(entities, edges)"]
    end
    
    subgraph "Configure Search"
        FILTERS["SearchFilters<br/>node_labels=['Restaurant']<br/>edge_labels=['RESTAURANT_VISIT']"]
    end
    
    subgraph "Create Agent"
        GAGENT["ZepGraphAgent<br/>with search_filters<br/>facts_limit=10<br/>entity_limit=5<br/>episode_limit=5"]
    end
    
    REST --> ONTO
    VISIT --> ONTO
    CREATE --> ONTO
    ONTO --> FILTERS
    FILTERS --> GAGENT
```

**Custom Entity Definition Pattern:**

```python
class Restaurant(EntityModel):
    cuisine_type: EntityText = Field(description="...", default=None)
    dietary_accommodation: EntityText = Field(description="...", default=None)

class RestaurantVisit(EdgeModel):
    restaurant_name: EntityText = Field(description="...", default=None)
```

The ontology is set before agent creation at [integrations/python/zep_livekit/examples/full-example/zep_graph_voice_agent.py:51-61]().

**Sources:** [integrations/python/zep_livekit/examples/full-example/zep_graph_voice_agent.py:1-110]()

---

## Installation and Deployment

### Package Dependencies

The integration requires the following packages:

| Package | Purpose |
|---------|---------|
| `zep-livekit` | Zep integration classes |
| `livekit-agents[openai,silero]>=1.0.0` | LiveKit framework with STT/TTS/VAD |
| `python-dotenv` | Environment variable management |

**Sources:** [integrations/python/zep_livekit/examples/full-example/requirements.txt:1-3]()

### Deployment Pattern

```mermaid
graph LR
    DEV["Development<br/>Local testing"]
    AGENT["Agent application<br/>zep_voice_agent.py"]
    LKCLI["agents.cli.run_app()"]
    WORKER["LiveKit Worker"]
    CLOUD["LiveKit Cloud"]
    
    DEV -->|"python ... dev"| AGENT
    AGENT --> LKCLI
    LKCLI --> WORKER
    WORKER -->|"Connects to"| CLOUD
    CLOUD -->|"Serves to"| END["End users at<br/>agents-playground.livekit.io"]
```

The agent runs as a LiveKit worker that connects to the LiveKit cloud service. End users connect to the voice agent through LiveKit's playground interface or custom client applications.

**CLI Command:**
```bash
python zep_voice_agent.py dev
```

The `agents.cli.run_app()` function at [integrations/python/zep_livekit/examples/full-example/zep_voice_agent.py:77-81]() starts the worker with the specified `entrypoint_fnc`.

**Sources:** [integrations/python/zep_livekit/examples/full-example/README.md:36-43](), [integrations/python/zep_livekit/examples/full-example/zep_voice_agent.py:77-81]()

---

## Agent Comparison Matrix

| Feature | ZepUserAgent | ZepGraphAgent |
|---------|-------------|--------------|
| **Memory Type** | User threads + user graph | Shared graphs |
| **Thread Management** | Requires explicit thread creation | No threads (graph-only) |
| **Identity** | `user_id` + `thread_id` | `graph_id` + `user_name` |
| **Custom Ontology** | Not applicable | Supported via `set_ontology()` |
| **Search Filtering** | Not configurable | `SearchFilters` with node/edge labels |
| **Retrieval Limits** | Default settings | Configurable `facts_limit`, `entity_limit`, `episode_limit` |
| **Use Case** | Personal assistant with conversation history | Domain-specific knowledge queries |
| **Message Attribution** | `user_message_name`, `assistant_message_name` | `user_name` only |
| **Reranking** | Default | Configurable (e.g., "rrf") |

**Selection Guidance:**
- Use `ZepUserAgent` for personalized assistants that maintain conversation history per user
- Use `ZepGraphAgent` for knowledge-based agents that query shared organizational or domain knowledge

**Sources:** [integrations/python/zep_livekit/examples/full-example/zep_voice_agent.py:54-62](), [integrations/python/zep_livekit/examples/full-example/zep_graph_voice_agent.py:80-91]()

---

# Page: Examples and Quickstarts

# Examples and Quickstarts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [examples/python/advanced.py](examples/python/advanced.py)
- [examples/python/requirements.txt](examples/python/requirements.txt)
- [examples/python/simple.py](examples/python/simple.py)

</details>



## Purpose and Scope

This page introduces the example applications and quickstart guides available in the Zep repository. These examples demonstrate practical integration patterns for using Zep's memory capabilities in AI applications. For detailed documentation on specific AI framework integrations, see [AI Framework Integrations](#4). For information about the Zep Cloud APIs used in these examples, see [Core Platform](#2).

The examples progress from basic API usage to advanced domain-specific implementations, covering:
- Basic client initialization and message handling
- Custom ontology definition for domain-specific knowledge graphs
- Multi-threaded conversation management
- Entity and relationship modeling

## Overview of Example Applications

The repository contains three primary categories of examples:

| Example Type | Location | Complexity | Key Features |
|-------------|----------|------------|--------------|
| Basic Python Example | `examples/python/simple.py` | Beginner | Client initialization, user creation, message threading |
| Advanced Python Example | `examples/python/advanced.py` | Intermediate | Custom ontology, entity/edge models, multi-session conversations |
| Agent Memory Demo | See [#5.2](#5.2) | Intermediate | Streamlit UI, side-by-side comparison, memory pre-population |
| Real Estate Quickstart | See [#5.3](#5.3) | Advanced | Domain-specific schema, property relationships, neighborhood modeling |

Sources: [examples/python/simple.py](), [examples/python/advanced.py]()

## Example Architecture Pattern

```mermaid
graph TB
    subgraph "Example Applications"
        SIMPLE["simple.py<br/>Basic Usage"]
        ADVANCED["advanced.py<br/>Custom Ontology"]
        AGENT["Agent Memory Example<br/>Streamlit UI"]
        REALESTATE["Real Estate Dashboard<br/>Domain Model"]
    end
    
    subgraph "Zep Python SDK"
        CLIENT["Zep client<br/>zep_cloud.client.Zep"]
        USER_API["client.user<br/>User Management"]
        THREAD_API["client.thread<br/>Thread Operations"]
        GRAPH_API["client.graph<br/>Ontology & Knowledge"]
    end
    
    subgraph "Data Models"
        MESSAGE["Message<br/>zep_cloud.types.Message"]
        ENTITY_MODEL["EntityModel<br/>Custom Entity Classes"]
        EDGE_MODEL["EdgeModel<br/>Custom Edge Classes"]
        ONTOLOGY["Ontology Schema<br/>entities + edges"]
    end
    
    subgraph "Zep Cloud Platform"
        USERS["User Service"]
        THREADS["Thread Service"]
        GRAPH_SVC["Graph Service"]
        TKG["Temporal Knowledge Graph"]
    end
    
    SIMPLE --> CLIENT
    ADVANCED --> CLIENT
    AGENT --> CLIENT
    REALESTATE --> CLIENT
    
    CLIENT --> USER_API
    CLIENT --> THREAD_API
    CLIENT --> GRAPH_API
    
    SIMPLE --> MESSAGE
    ADVANCED --> MESSAGE
    ADVANCED --> ENTITY_MODEL
    ADVANCED --> EDGE_MODEL
    ADVANCED --> ONTOLOGY
    
    USER_API --> USERS
    THREAD_API --> THREADS
    GRAPH_API --> GRAPH_SVC
    
    THREADS --> TKG
    GRAPH_SVC --> TKG
    USERS --> TKG
```

**Analysis**: All examples instantiate a `Zep` client from the Python SDK, which provides access to three primary APIs: `client.user` for identity management, `client.thread` for conversation storage, and `client.graph` for knowledge graph operations. Basic examples use the default ontology and simple `Message` objects. Advanced examples define custom `EntityModel` and `EdgeModel` classes to create domain-specific ontologies. All data flows into the Temporal Knowledge Graph backend in Zep Cloud.

Sources: [examples/python/simple.py:1-8](), [examples/python/advanced.py:1-12]()

## Example Data Flow

```mermaid
sequenceDiagram
    participant Example as "Example Script"
    participant SDK as "Zep SDK"
    participant UserAPI as "client.user"
    participant ThreadAPI as "client.thread"
    participant GraphAPI as "client.graph"
    participant Cloud as "Zep Cloud"
    
    Example->>SDK: "Zep(api_key=...)"
    SDK-->>Example: "client instance"
    
    opt Advanced Examples Only
        Example->>GraphAPI: "set_ontology(entities, edges)"
        GraphAPI->>Cloud: "Define custom schema"
    end
    
    Example->>UserAPI: "add(user_id, first_name, ...)"
    UserAPI->>Cloud: "Create user record"
    
    loop For Each Thread
        Example->>ThreadAPI: "create(thread_id, user_id)"
        ThreadAPI->>Cloud: "Initialize thread"
        
        loop For Each Message
            Example->>ThreadAPI: "add_messages(thread_id, [Message(...)])"
            ThreadAPI->>Cloud: "Store message"
            Cloud->>Cloud: "Extract entities & facts"
            Cloud->>Cloud: "Update knowledge graph"
        end
    end
    
    Cloud-->>Example: "Memory available for retrieval"
```

**Analysis**: The typical example flow begins with client initialization using an API key. Advanced examples optionally define custom ontologies via `client.graph.set_ontology()`. Next, a user is created with `client.user.add()`. Then, for each conversation thread, the example creates a thread with `client.thread.create()` and adds messages using `client.thread.add_messages()`. Zep Cloud automatically processes each message, extracting entities and relationships to build the temporal knowledge graph.

Sources: [examples/python/simple.py:8-28](), [examples/python/advanced.py:113-147]()

## Running the Examples

### Prerequisites

All examples require:

1. **API Key**: A valid Zep Cloud API key
2. **Environment Configuration**: Create a `.env` file with your API key
3. **Dependencies**: Install required packages

The environment configuration follows this pattern:

```
ZEP_API_KEY=your_zep_api_key_here
```

Sources: [.env.example:1-3]()

### Installation

The Python examples use a common set of dependencies managed through a requirements file:

| Dependency Category | Key Packages | Purpose |
|---------------------|-------------|---------|
| Core SDK | `zep-cloud==3.0.5` | Zep Cloud client library |
| Environment | `python-dotenv==1.1.1` | Configuration management |
| HTTP Client | `httpx==0.28.1`, `httpcore==1.0.9` | Underlying transport |
| Data Validation | `pydantic==2.11.7` | Schema validation |
| AI Frameworks | `langchain`, `openai`, `anthropic` | Optional integrations |

The requirements file includes both core dependencies and optional packages for extended examples.

Sources: [examples/python/requirements.txt:1-16]()

### Execution Pattern

All Python examples follow this execution pattern:

1. **Load Environment**: `load_dotenv(dotenv_path=find_dotenv())`
2. **Initialize Client**: `client = Zep(api_key=os.environ.get("ZEP_API_KEY"))`
3. **Configure Ontology** (optional): `client.graph.set_ontology()` or `client.graph.set_entity_types()`
4. **Create User**: `client.user.add(user_id=..., first_name=..., ...)`
5. **Process Threads**: Loop through conversation threads
6. **Add Messages**: `client.thread.add_messages(thread_id=..., messages=[Message(...)])`

Sources: [examples/python/simple.py:11-28](), [examples/python/advanced.py:11-163]()

## Basic vs. Advanced Examples

```mermaid
graph LR
    subgraph "simple.py - Basic Pattern"
        S_INIT["Client Init<br/>line 8"]
        S_EMPTY["Empty Ontology<br/>lines 17-19"]
        S_USER["User Creation<br/>lines 21-28"]
        S_THREAD["Simple Threads<br/>lines 30-43"]
        S_MSG["Basic Messages<br/>lines 54-55"]
    end
    
    subgraph "advanced.py - Advanced Pattern"
        A_INIT["Client Init<br/>line 12"]
        A_ENTITIES["Custom Entities<br/>Person, Destination<br/>lines 16-65"]
        A_EDGES["Custom Edges<br/>Visits, StaysAt<br/>lines 67-111"]
        A_ONTO["Set Ontology<br/>lines 113-147"]
        A_USER["User Creation<br/>lines 158-163"]
        A_THREAD["Complex Threads<br/>4 Sessions<br/>lines 165-250"]
        A_MSG["Rich Messages<br/>lines 261-262"]
    end
    
    S_INIT --> S_EMPTY
    S_EMPTY --> S_USER
    S_USER --> S_THREAD
    S_THREAD --> S_MSG
    
    A_INIT --> A_ENTITIES
    A_ENTITIES --> A_EDGES
    A_EDGES --> A_ONTO
    A_ONTO --> A_USER
    A_USER --> A_THREAD
    A_THREAD --> A_MSG
```

**Analysis**: The basic example (`simple.py`) uses an empty ontology via `client.graph.set_entity_types(entities={})` and demonstrates simple shoe shopping conversations. The advanced example (`advanced.py`) defines five custom entity types (`Person`, `Destination`, `Accommodation`, `Experience`, `TravelService`) and five edge types (`Visits`, `StaysAt`, `Participates`, `Books`, `Recommends`), then demonstrates complex travel planning scenarios across four conversation sessions with multiple participants.

Sources: [examples/python/simple.py:17-43](), [examples/python/advanced.py:16-147]()

## Custom Ontology Pattern

The advanced example demonstrates how to define domain-specific schemas:

```mermaid
graph TD
    subgraph "Entity Models - EntityModel Subclasses"
        PERSON["Person<br/>lines 16-24<br/>person_name, age<br/>relationship_to_user"]
        DEST["Destination<br/>lines 26-34<br/>destination_name<br/>country, best_season"]
        ACCOM["Accommodation<br/>lines 36-44<br/>accommodation_name<br/>star_rating, nightly_rate"]
        EXP["Experience<br/>lines 46-54<br/>experience_name<br/>duration, price_per_person"]
        SERVICE["TravelService<br/>lines 56-64<br/>service_name<br/>service_type, rating"]
    end
    
    subgraph "Edge Models - EdgeModel Subclasses"
        VISITS["Visits<br/>lines 67-74<br/>visit_purpose<br/>visit_frequency"]
        STAYS["StaysAt<br/>lines 76-83<br/>check_in_date<br/>check_out_date"]
        PART["Participates<br/>lines 85-92<br/>participation_date<br/>group_size"]
        BOOKS["Books<br/>lines 94-101<br/>booking_date<br/>confirmation_code"]
        REC["Recommends<br/>lines 103-110<br/>recommendation_reason<br/>confidence_level"]
    end
    
    subgraph "Ontology Registration"
        ONTO_CALL["client.graph.set_ontology()<br/>lines 113-147"]
        ENT_DICT["entities dict<br/>lines 114-120"]
        EDGE_DICT["edges dict<br/>lines 121-146"]
        SOURCE_TARGET["EntityEdgeSourceTarget<br/>Defines valid connections"]
    end
    
    PERSON --> ENT_DICT
    DEST --> ENT_DICT
    ACCOM --> ENT_DICT
    EXP --> ENT_DICT
    SERVICE --> ENT_DICT
    
    VISITS --> EDGE_DICT
    STAYS --> EDGE_DICT
    PART --> EDGE_DICT
    BOOKS --> EDGE_DICT
    REC --> EDGE_DICT
    
    ENT_DICT --> ONTO_CALL
    EDGE_DICT --> ONTO_CALL
    SOURCE_TARGET --> EDGE_DICT
```

**Analysis**: Custom entities inherit from `EntityModel` and define attributes using Pydantic `Field` descriptors with types like `EntityText` and `EntityInt`. Custom edges inherit from `EdgeModel` and define relationship attributes. The `client.graph.set_ontology()` call at line 113 registers both entities and edges, with each edge definition including valid source-target pairs via `EntityEdgeSourceTarget` objects.

Sources: [examples/python/advanced.py:16-147]()

## Message Threading Pattern

Both examples demonstrate multi-threaded conversation management:

```mermaid
graph TB
    subgraph "simple.py - 2 Threads"
        T1["Thread 1<br/>Adidas preference<br/>lines 31-35"]
        T2["Thread 2<br/>Switch to Puma<br/>lines 36-42"]
    end
    
    subgraph "advanced.py - 4 Threads"
        AT1["Thread 1: Italy Trip<br/>With wife Maria<br/>Spicy food preference<br/>lines 167-186"]
        AT2["Thread 2: Thailand<br/>With friend Jake<br/>Diving & culture<br/>lines 188-209"]
        AT3["Thread 3: Singapore<br/>With colleague Amanda<br/>Business travel<br/>lines 211-226"]
        AT4["Thread 4: Mexico<br/>Family reunion<br/>Changed food preference<br/>lines 228-249"]
    end
    
    subgraph "Thread Creation Loop"
        LOOP["for thread in threads<br/>lines 45-55 (simple)<br/>lines 252-262 (advanced)"]
        UUID["uuid.uuid4().hex[:4]<br/>Generate thread ID"]
        CREATE["client.thread.create()<br/>thread_id, user_id"]
        ADD["client.thread.add_messages()<br/>Message objects"]
    end
    
    T1 --> LOOP
    T2 --> LOOP
    AT1 --> LOOP
    AT2 --> LOOP
    AT3 --> LOOP
    AT4 --> LOOP
    
    LOOP --> UUID
    UUID --> CREATE
    CREATE --> ADD
```

**Analysis**: The basic example contains 2 conversation threads showing preference changes (Adidas → Puma). The advanced example contains 4 detailed conversation sessions: (1) Italy culinary tour with spouse and spicy food preference, (2) Thailand adventure with friend combining diving and culture, (3) Singapore business trip with colleague, (4) Mexico family reunion showing a changed food preference (no longer likes spicy). Each thread is created with a unique ID and populated with `Message` objects containing role, name, and content.

Sources: [examples/python/simple.py:30-55](), [examples/python/advanced.py:165-262]()

## Entity Field Types

The advanced example demonstrates Pydantic field types for entity attributes:

| Field Type | Python Import | Example Usage | Purpose |
|-----------|---------------|---------------|---------|
| `EntityText` | `from zep_cloud.external_clients.ontology` | `person_name: EntityText = Field(description=...)` | Text/string attributes |
| `EntityInt` | `from zep_cloud.external_clients.ontology` | `age: EntityInt = Field(description=...)` | Integer attributes |
| `Field` | `from pydantic` | `Field(description="...", default=None)` | Attribute metadata |

All entity and edge attributes use the Pydantic `Field` descriptor to provide descriptions that guide Zep's knowledge extraction process. The `default=None` pattern allows flexible entity creation without requiring all attributes.

Sources: [examples/python/advanced.py:6-24]()

## Key Learning Progression

The examples are designed to teach Zep integration in progressive stages:

1. **simple.py**: Learn client initialization, user creation, basic threading, and message handling with default ontology
2. **advanced.py**: Learn custom ontology definition, complex entity/edge modeling, and multi-session conversation patterns
3. **Agent Memory Example** (see [#5.2](#5.2)): Learn interactive UI development, memory visualization, and pre-population
4. **Real Estate Quickstart** (see [#5.3](#5.3)): Learn domain-specific schema design, relationship modeling, and practical application

Each example builds on concepts from the previous one, demonstrating progressively more sophisticated Zep usage patterns.

Sources: [examples/python/simple.py](), [examples/python/advanced.py]()

---

# Page: Basic Python Examples

# Basic Python Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [examples/python/advanced.py](examples/python/advanced.py)
- [examples/python/requirements.txt](examples/python/requirements.txt)
- [examples/python/simple.py](examples/python/simple.py)

</details>



## Purpose and Scope

This page documents the basic Python examples located in the `examples/python/` directory, which demonstrate fundamental Zep Cloud client usage patterns. These examples show how to initialize the Zep client, manage users and conversation threads, and define custom ontologies for knowledge graph construction.

The examples covered here include:
- **simple.py**: Basic client initialization, user creation, and message handling
- **advanced.py**: Custom ontology definition with entity and edge types

For integration with specific AI frameworks (AutoGen, CrewAI, LiveKit), see [AI Framework Integrations](#4). For more complex application examples, see [Agent Memory Full Example](#5.2) and [Real Estate Quickstart Dashboard](#5.3).

**Sources:** [examples/python/simple.py](), [examples/python/advanced.py]()

---

## Prerequisites and Setup

### Environment Configuration

Both examples require a Zep Cloud API key stored in a `.env` file. The repository provides a template:

| File | Purpose |
|------|---------|
| `.env.example` | Template showing required environment variable format |
| `.env` | Local file (gitignored) containing actual API key |

The `.env` file must contain:
```
ZEP_API_KEY=your_zep_api_key_here
```

**Sources:** [.env.example:1-3]()

### Dependencies

The examples require the following core dependencies:

| Package | Purpose |
|---------|---------|
| `zep-cloud` | Zep Cloud Python SDK |
| `python-dotenv` | Load environment variables from `.env` file |
| `pydantic` | Data validation for custom entity/edge models |
| `httpx` | HTTP client used by Zep SDK |

The complete dependency list is specified in [examples/python/requirements.txt:1-116](). Installation:

```bash
pip install -r examples/python/requirements.txt
```

**Sources:** [examples/python/requirements.txt:1-16]()

---

## Simple Example Overview

The `simple.py` example demonstrates the minimal code required to interact with Zep Cloud, focusing on basic conversation threading and memory storage.

### Client Initialization Pattern

```mermaid
graph LR
    subgraph "Environment"
        ENV[".env file"]
        DOTENV["load_dotenv()"]
        OS_ENV["os.environ"]
    end
    
    subgraph "Zep Client Initialization"
        ZEP_CLIENT["Zep(api_key=...)"]
        CLIENT_INSTANCE["client object"]
    end
    
    subgraph "API Namespaces"
        USER_API["client.user"]
        THREAD_API["client.thread"]
        GRAPH_API["client.graph"]
    end
    
    ENV --> DOTENV
    DOTENV --> OS_ENV
    OS_ENV --> ZEP_CLIENT
    ZEP_CLIENT --> CLIENT_INSTANCE
    CLIENT_INSTANCE --> USER_API
    CLIENT_INSTANCE --> THREAD_API
    CLIENT_INSTANCE --> GRAPH_API
```

**Diagram: Client Initialization Flow from Environment to API Namespaces**

The initialization pattern in [examples/python/simple.py:7-8]() follows this sequence:
1. `load_dotenv()` reads the `.env` file
2. `os.environ.get("ZEP_API_KEY")` retrieves the API key
3. `Zep(api_key=...)` creates the client instance
4. The client provides namespaced APIs: `user`, `thread`, `graph`

**Sources:** [examples/python/simple.py:1-8]()

### User and Thread Management

```mermaid
graph TD
    subgraph "User Creation"
        USER_DATA["User Metadata<br/>first_name, last_name, email"]
        USER_ID["Generated user_id"]
        ADD_USER["client.user.add()"]
    end
    
    subgraph "Thread Creation"
        THREAD_ID["Generated thread_id"]
        CREATE_THREAD["client.thread.create()"]
        LINK["Links thread to user_id"]
    end
    
    subgraph "Message Addition"
        MSG_LIST["List of Message objects"]
        MSG_DICT["Dict with name, role, content"]
        ADD_MSG["client.thread.add_messages()"]
    end
    
    USER_DATA --> ADD_USER
    USER_ID --> ADD_USER
    ADD_USER --> CREATE_THREAD
    THREAD_ID --> CREATE_THREAD
    USER_ID --> LINK
    LINK --> CREATE_THREAD
    CREATE_THREAD --> ADD_MSG
    MSG_DICT --> MSG_LIST
    MSG_LIST --> ADD_MSG
```

**Diagram: User and Thread Management Flow**

The example creates a user at [examples/python/simple.py:23-28]() and then iterates through conversation threads:

| Step | Code Reference | Purpose |
|------|----------------|---------|
| 1. Generate user ID | [simple.py:21-22]() | Creates unique user identifier with UUID |
| 2. Add user | [simple.py:23-28]() | Registers user with metadata |
| 3. Set entity types | [simple.py:17-19]() | Configures ontology (empty in simple example) |
| 4. Generate thread ID | [simple.py:46-47]() | Creates unique thread identifier |
| 5. Create thread | [simple.py:49-52]() | Associates thread with user |
| 6. Add messages | [simple.py:54-55]() | Stores conversation messages |

**Sources:** [examples/python/simple.py:17-55]()

### Message Structure

The `Message` type requires three fields:

| Field | Type | Example | Description |
|-------|------|---------|-------------|
| `name` | string | `"John Doe"` | Speaker identifier (user or assistant name) |
| `role` | string | `"user"` or `"assistant"` | Message role type |
| `content` | string | `"Help me find some new running shoes."` | Message text content |

Messages are defined as dictionaries and converted to `Message` objects at [examples/python/simple.py:54-55]().

**Sources:** [examples/python/simple.py:30-43](), [examples/python/simple.py:54-55]()

### Conversation Flow Example

The simple example demonstrates state tracking across two threads:

**Thread 1** (lines 31-35): User expresses preference for Adidas shoes
**Thread 2** (lines 36-42): User's preference changes from Adidas to Puma

This pattern shows how Zep's temporal knowledge graph tracks changing preferences over time, with the assistant adapting to the user's evolving state.

**Sources:** [examples/python/simple.py:30-43]()

---

## Advanced Example Overview

The `advanced.py` example demonstrates custom ontology definition for domain-specific knowledge graphs. It implements a travel planning assistant with rich entity and relationship types.

### Custom Ontology Architecture

```mermaid
graph TB
    subgraph "Entity Models (EntityModel)"
        PERSON["Person<br/>person_name, age, relationship_to_user"]
        DEST["Destination<br/>destination_name, country, destination_type"]
        ACCOM["Accommodation<br/>accommodation_name, accommodation_type, star_rating"]
        EXP["Experience<br/>experience_name, experience_type, duration"]
        SERVICE["TravelService<br/>service_name, service_type, service_class"]
    end
    
    subgraph "Edge Models (EdgeModel)"
        VISITS["Visits<br/>visit_purpose, visit_frequency, travel_dates"]
        STAYS["StaysAt<br/>check_in_date, check_out_date, room_type"]
        PARTIC["Participates<br/>participation_date, group_size, booking_method"]
        BOOKS["Books<br/>booking_date, service_date, confirmation_code"]
        RECOM["Recommends<br/>recommendation_reason, confidence_level"]
    end
    
    subgraph "Ontology Configuration"
        SET_ONT["client.graph.set_ontology()"]
        ENTITIES_DICT["entities dict"]
        EDGES_DICT["edges dict"]
    end
    
    PERSON --> ENTITIES_DICT
    DEST --> ENTITIES_DICT
    ACCOM --> ENTITIES_DICT
    EXP --> ENTITIES_DICT
    SERVICE --> ENTITIES_DICT
    
    VISITS --> EDGES_DICT
    STAYS --> EDGES_DICT
    PARTIC --> EDGES_DICT
    BOOKS --> EDGES_DICT
    RECOM --> EDGES_DICT
    
    ENTITIES_DICT --> SET_ONT
    EDGES_DICT --> SET_ONT
```

**Diagram: Custom Ontology Structure for Travel Planning Domain**

**Sources:** [examples/python/advanced.py:15-147]()

### Entity Type Definitions

Entity types extend `EntityModel` from `zep_cloud.external_clients.ontology`. Each entity type defines typed attributes using Pydantic `Field` descriptors.

#### Example: Person Entity

The `Person` entity type is defined at [examples/python/advanced.py:16-24]():

| Attribute | Type | Description |
|-----------|------|-------------|
| `person_name` | `EntityText` | Name of the person |
| `age` | `EntityInt` | Age of the person |
| `relationship_to_user` | `EntityText` | Relationship type (spouse, friend, family, colleague) |
| `travel_preferences` | `EntityText` | Travel preferences and interests |
| `special_needs` | `EntityText` | Special requirements for travel |

All fields use `default=None` to make them optional and include `description` for LLM extraction guidance.

**Sources:** [examples/python/advanced.py:16-24]()

#### Complete Entity Type Catalog

| Entity Type | Key Attributes | Lines |
|-------------|----------------|-------|
| `Person` | person_name, age, relationship_to_user | [16-24]() |
| `Destination` | destination_name, country, destination_type | [26-34]() |
| `Accommodation` | accommodation_name, accommodation_type, star_rating | [36-44]() |
| `Experience` | experience_name, experience_type, duration | [46-54]() |
| `TravelService` | service_name, service_type, service_class | [56-64]() |

**Sources:** [examples/python/advanced.py:16-64]()

### Edge Type Definitions

Edge types extend `EdgeModel` and represent relationships between entities. Each edge includes attributes describing the relationship.

```mermaid
graph LR
    subgraph "Edge Type Structure"
        EDGE_MODEL["EdgeModel subclass"]
        EDGE_ATTRS["Typed attributes<br/>EntityText, EntityInt"]
        EDGE_SOURCE["EntityEdgeSourceTarget<br/>defines valid connections"]
    end
    
    subgraph "Example: Visits Edge"
        VISITS_MODEL["Visits(EdgeModel)"]
        VISITS_ATTRS["visit_purpose<br/>visit_frequency<br/>travel_dates<br/>satisfaction_level"]
        VISITS_SOURCE["User -> Destination"]
    end
    
    subgraph "Set in Ontology"
        EDGE_TUPLE["Tuple(EdgeModel, [SourceTargets])"]
        EDGES_DICT["edges dict parameter"]
    end
    
    EDGE_MODEL --> VISITS_MODEL
    EDGE_ATTRS --> VISITS_ATTRS
    EDGE_SOURCE --> VISITS_SOURCE
    
    VISITS_MODEL --> EDGE_TUPLE
    VISITS_ATTRS --> EDGE_TUPLE
    VISITS_SOURCE --> EDGE_TUPLE
    EDGE_TUPLE --> EDGES_DICT
```

**Diagram: Edge Type Definition Pattern**

**Sources:** [examples/python/advanced.py:67-110]()

#### Edge Types Catalog

| Edge Type | Connects | Key Attributes | Lines |
|-----------|----------|----------------|-------|
| `Visits` | User → Destination | visit_purpose, visit_frequency, travel_dates | [67-74]() |
| `StaysAt` | User → Accommodation | check_in_date, check_out_date, room_type | [76-83]() |
| `Participates` | User/Person → Experience | participation_date, group_size, booking_method | [85-92]() |
| `Books` | User → TravelService | booking_date, service_date, confirmation_code | [94-101]() |
| `Recommends` | User → Multiple | recommendation_reason, confidence_level | [103-110]() |

**Sources:** [examples/python/advanced.py:67-110]()

### Ontology Registration

The ontology is registered with Zep at [examples/python/advanced.py:113-147]() using `client.graph.set_ontology()`:

```python
client.graph.set_ontology(
    entities={...},  # Maps string names to EntityModel classes
    edges={...}      # Maps string names to (EdgeModel, [SourceTargets]) tuples
)
```

#### Entity Registration Structure

```python
entities={
    "Person": Person,
    "Destination": Destination,
    ...
}
```

#### Edge Registration Structure

```python
edges={
    "VISITS": (
        Visits,  # Edge model class
        [EntityEdgeSourceTarget(source="User", target="Destination")]
    ),
    ...
}
```

The `EntityEdgeSourceTarget` objects define valid source-target pairs for each edge type. Multiple source-target pairs can be specified as a list.

**Sources:** [examples/python/advanced.py:113-147]()

### Multi-Thread Conversation Example

The advanced example includes four conversation threads demonstrating temporal knowledge tracking:

| Thread | Scenario | Key Entities | Lines |
|--------|----------|--------------|-------|
| 1 | Italian Food Tour | User, wife Maria, destinations Italy/Rome/Florence/Palermo | [167-186]() |
| 2 | Thailand Adventure | User, friend Jake, destinations Bangkok/Koh Tao | [188-209]() |
| 3 | Singapore Business | User, colleague Amanda, destination Singapore | [211-226]() |
| 4 | Mexico Family Reunion | User, sister Carmen, father Roberto, nephew Luis | [228-249]() |

#### Temporal State Changes

The threads demonstrate temporal knowledge tracking:

**Thread 1** (line 168): User states "I love spicy food and bold flavors!"
**Thread 4** (line 237): User states "I used to love spicy food but I actually don't enjoy spicy cuisine anymore."

This shows how Zep's temporal knowledge graph tracks changing preferences with validity dates, maintaining historical context while adapting to current state.

**Sources:** [examples/python/advanced.py:165-249]()

---

## Key API Methods Reference

### Client Initialization

| Method | Parameters | Returns | Purpose |
|--------|-----------|---------|---------|
| `Zep()` | `api_key: str` | `Zep` client | Initialize Zep Cloud client |
| `load_dotenv()` | `dotenv_path: Path` | `bool` | Load environment variables |

**Sources:** [examples/python/simple.py:1-8](), [examples/python/advanced.py:1-12]()

### User Management

| Method | Parameters | Returns | Purpose |
|--------|-----------|---------|---------|
| `client.user.add()` | `user_id: str, first_name: str, last_name: str, email: str` | User object | Create or update user |

**Sources:** [examples/python/simple.py:23-28](), [examples/python/advanced.py:158-163]()

### Ontology Configuration

| Method | Parameters | Returns | Purpose |
|--------|-----------|---------|---------|
| `client.graph.set_entity_types()` | `entities: dict` | None | Set entity types (simple approach) |
| `client.graph.set_ontology()` | `entities: dict, edges: dict` | None | Set complete ontology with edges |

**Sources:** [examples/python/simple.py:17-19](), [examples/python/advanced.py:113-147]()

### Thread Management

| Method | Parameters | Returns | Purpose |
|--------|-----------|---------|---------|
| `client.thread.create()` | `thread_id: str, user_id: str` | Thread object | Create conversation thread |
| `client.thread.add_messages()` | `thread_id: str, messages: List[Message]` | None | Add messages to thread |

**Sources:** [examples/python/simple.py:49-55](), [examples/python/advanced.py:256-262]()

---

## Running the Examples

### Simple Example Execution

```bash
cd examples/python
python simple.py
```

This example:
1. Creates a user with ID format `default-graph-simple-{uuid}`
2. Creates two conversation threads
3. Adds shoe preference messages demonstrating state changes
4. Sends data to Zep Cloud for knowledge graph construction

**Expected Behavior:** No console output; data is sent to Zep Cloud for processing. The knowledge graph will track the user's changing shoe brand preferences (Adidas → Puma).

**Sources:** [examples/python/simple.py:1-56]()

### Advanced Example Execution

```bash
cd examples/python
python advanced.py
```

This example:
1. Defines custom travel domain ontology
2. Creates a user with ID format `default-graph-advanced-{uuid}`
3. Creates four conversation threads with complex travel scenarios
4. Demonstrates temporal knowledge tracking (spicy food preference change)

**Expected Behavior:** No console output; comprehensive travel planning data is sent to Zep Cloud. The knowledge graph will construct a rich temporal graph with:
- 5 custom entity types (Person, Destination, Accommodation, Experience, TravelService)
- 5 custom edge types (Visits, StaysAt, Participates, Books, Recommends)
- Multiple relationships across 4 travel scenarios
- Temporal state tracking showing preference evolution

**Sources:** [examples/python/advanced.py:1-262]()

### Verification

After running the examples, you can verify the results by:
1. Logging into Zep Cloud dashboard
2. Navigating to the Users section
3. Finding the created user by ID
4. Viewing the constructed knowledge graph showing entities and relationships

The temporal knowledge graph will show how facts evolve over time, with `valid_at` and `invalid_at` dates marking when information was accurate.

**Sources:** Documentation references from [Core Platform](#2) and [Temporal Knowledge Graph](#2.1)

---

# Page: Agent Memory Full Example

# Agent Memory Full Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/python/agent-memory-full-example/.env.example](examples/python/agent-memory-full-example/.env.example)
- [examples/python/agent-memory-full-example/README.md](examples/python/agent-memory-full-example/README.md)
- [examples/python/agent-memory-full-example/agents.py](examples/python/agent-memory-full-example/agents.py)
- [examples/python/agent-memory-full-example/assets/zep-logo.png](examples/python/agent-memory-full-example/assets/zep-logo.png)
- [examples/python/agent-memory-full-example/pre-populate-memories/conversations.json](examples/python/agent-memory-full-example/pre-populate-memories/conversations.json)
- [examples/python/agent-memory-full-example/pre-populate-memories/populate-memories.py](examples/python/agent-memory-full-example/pre-populate-memories/populate-memories.py)
- [examples/python/agent-memory-full-example/pre-populate-memories/user_data.json](examples/python/agent-memory-full-example/pre-populate-memories/user_data.json)
- [examples/python/agent-memory-full-example/requirements.txt](examples/python/agent-memory-full-example/requirements.txt)
- [examples/python/agent-memory-full-example/ui.py](examples/python/agent-memory-full-example/ui.py)

</details>



## Purpose and Scope

This document describes the complete, production-ready Streamlit application that demonstrates Zep's memory capabilities in an AI agent context. The example provides a full-featured chat interface with side-by-side comparison of agent responses with and without Zep memory, user and thread management, latency tracking, and memory pre-population utilities.

For basic Python SDK examples showing simple message handling, see [Basic Python Examples](#5.1). For domain-specific examples with custom ontologies, see [Real Estate Quickstart Dashboard](#5.3).

**Sources:** [examples/python/agent-memory-full-example/README.md:1-84]()

---

## Architecture Overview

The application follows a layered architecture separating UI concerns from agent logic, with Zep integration points clearly defined in the agent layer.

```mermaid
graph TB
    subgraph "User Interface Layer"
        UI["ui.py<br/>Streamlit Application"]
        SIDEBAR["Sidebar<br/>User/Thread Selection"]
        CHAT["Chat Display<br/>Message Rendering"]
        INPUT["Chat Input<br/>User Prompts"]
    end
    
    subgraph "Agent Layer"
        AGENT["ChatAgent<br/>agents.py:19-151"]
        GRAPH_AGENT["ChatAgent_GraphSearch<br/>agents.py:156-318"]
        RECV["on_receive_message()<br/>Main Message Handler"]
    end
    
    subgraph "Zep Cloud Services"
        THREAD_API["Thread API<br/>add_messages, get_user_context"]
        USER_API["User API<br/>add, list_ordered, get_threads"]
        GRAPH_API["Graph API<br/>search, add"]
    end
    
    subgraph "OpenAI Services"
        LLM["GPT Models<br/>gpt-4o-mini"]
        STREAM["Streaming Responses<br/>AsyncOpenAI"]
    end
    
    subgraph "Pre-population System"
        POPULATE["populate-memories.py"]
        CONV_DATA["conversations.json<br/>Sample Threads"]
        USER_DATA["user_data.json<br/>Structured Facts"]
    end
    
    UI --> SIDEBAR
    UI --> CHAT
    UI --> INPUT
    
    INPUT --> RECV
    AGENT --> RECV
    GRAPH_AGENT --> RECV
    
    RECV --> THREAD_API
    RECV --> LLM
    RECV --> STREAM
    
    GRAPH_AGENT --> GRAPH_API
    
    UI --> USER_API
    UI --> THREAD_API
    
    POPULATE --> CONV_DATA
    POPULATE --> USER_DATA
    POPULATE --> THREAD_API
    POPULATE --> GRAPH_API
```

**Sources:** [examples/python/agent-memory-full-example/ui.py:1-943](), [examples/python/agent-memory-full-example/agents.py:1-318](), [examples/python/agent-memory-full-example/pre-populate-memories/populate-memories.py:1-115]()

---

## Application Components

### UI Layer (ui.py)

The Streamlit UI manages user sessions, thread state, and message display. It maintains no Zep client state - fresh `AsyncZep` clients are created per operation.

| Component | Function | Key Session State |
|-----------|----------|-------------------|
| User Management | `load_users_from_zep()`, `create_new_user()` | `st.session_state.users`, `current_user_id` |
| Thread Management | `load_threads_from_zep()`, `create_zep_thread()` | `st.session_state.threads`, `current_thread_id` |
| Message Display | `display_messages_by_mode()` | `display_mode`, `no_zep_responses` |
| Agent Instance | Single `ChatAgent` instance | `st.session_state.agent` |
| Response Generation | `on_receive_message()` async handler | `generating_responses`, `pending_prompt` |

**Sources:** [examples/python/agent-memory-full-example/ui.py:26-128](), [examples/python/agent-memory-full-example/ui.py:194-239]()

### Agent Layer (agents.py)

Two agent implementations demonstrate different Zep integration patterns:

**ChatAgent (Basic Context Retrieval)**

Uses `thread.get_user_context()` with `mode="basic"` for automatic context assembly from thread history and user graph.

```mermaid
graph LR
    MSG["User Message"] --> ADD["add_messages()<br/>agents.py:69-77"]
    ADD --> GET["get_user_context()<br/>agents.py:81-85"]
    GET --> CONTEXT["Context Block"]
    CONTEXT --> PROMPT["System Prompt Construction"]
    PROMPT --> LLM["OpenAI Streaming"]
    LLM --> STORE["add_messages()<br/>agents.py:132-140"]
```

**ChatAgent_GraphSearch (Custom Context)**

Uses `graph.search()` with `scope="edges"` to build custom context blocks from graph facts.

```mermaid
graph LR
    MSG["User Message"] --> ADD["add_messages()<br/>agents.py:243-251"]
    ADD --> SEARCH["graph.search()<br/>scope=edges<br/>agents.py:190-195"]
    SEARCH --> EDGES["EntityEdge List"]
    EDGES --> FORMAT["format_fact()<br/>agents.py:201-204"]
    FORMAT --> CUSTOM["Custom Context Block"]
    CUSTOM --> LLM["OpenAI Streaming"]
    LLM --> STORE["add_messages()<br/>agents.py:297-306"]
```

**Sources:** [examples/python/agent-memory-full-example/agents.py:19-151](), [examples/python/agent-memory-full-example/agents.py:156-318]()

### Pre-population System

The `populate-memories.py` script demonstrates bulk memory initialization for testing and demos.

| Operation | Method | Data Source |
|-----------|--------|-------------|
| User Creation | `user.add()` | Hard-coded constants |
| Conversation Threads | `thread.add_messages_batch()` | `conversations.json` (12 threads) |
| Structured Facts | `graph.add(type="json")` | `user_data.json` (10 JSON objects) |

**Sources:** [examples/python/agent-memory-full-example/pre-populate-memories/populate-memories.py:41-99]()

---

## Key Features

### Side-by-Side Comparison

The application generates two responses for each user message: one with Zep memory, one without. This allows direct comparison of response quality and relevance.

```mermaid
graph TB
    USER["User Prompt"] --> FORK["Response Fork"]
    
    subgraph "With Zep Path"
        FORK --> ZEP_ADD["Add to Zep Thread"]
        ZEP_ADD --> ZEP_CTX["Retrieve Context"]
        ZEP_CTX --> ZEP_LLM["OpenAI + Context"]
        ZEP_LLM --> ZEP_STORE["Store Response"]
        ZEP_STORE --> ZEP_RESP["Zep Response"]
    end
    
    subgraph "Without Zep Path"
        FORK --> NO_CTX["No Context"]
        NO_CTX --> NO_LLM["OpenAI Only"]
        NO_LLM --> NO_RESP["No-Zep Response"]
    end
    
    ZEP_RESP --> DISPLAY["Side-by-Side Display"]
    NO_RESP --> DISPLAY
```

Implementation: [examples/python/agent-memory-full-example/ui.py:924-1025]() handles the dual response generation, calling `on_receive_message()` twice with different `use_zep` parameters.

**Sources:** [examples/python/agent-memory-full-example/ui.py:924-1025]()

### Display Modes

Three display modes control what responses are shown:

| Mode | Key | Behavior |
|------|-----|----------|
| Both Responses | `"both"` | Side-by-side columns with comparison styling |
| With Zep | `"zep_only"` | Single column, minimal styling, shows context |
| Without Zep | `"no_zep_only"` | Single column, minimal styling, no context |

The `display_messages_by_mode()` function at [examples/python/agent-memory-full-example/ui.py:563-639]() renders messages according to the selected mode. Styling differs based on `show_comparison_styling` parameter:

- **Comparison mode** (`True`): Border, colored background (green/red), checkmark/X emoji
- **Single mode** (`False`): No border, white background, no emoji

**Sources:** [examples/python/agent-memory-full-example/ui.py:206-208](), [examples/python/agent-memory-full-example/ui.py:563-639](), [examples/python/agent-memory-full-example/ui.py:399-509]()

### User and Thread Management

The UI maintains a complete user and thread hierarchy with persistence to Zep:

```mermaid
graph TB
    LOAD_USERS["load_users_from_zep()<br/>ui.py:31-50"]
    CREATE_USER["create_new_user()<br/>ui.py:52-81"]
    SELECT_USER["User Selector<br/>ui.py:812-846"]
    
    LOAD_THREADS["load_threads_from_zep()<br/>ui.py:129-191"]
    CREATE_THREAD["create_zep_thread()<br/>ui.py:83-108"]
    THREAD_LIST["Thread List Sidebar<br/>ui.py:873-895"]
    
    LOAD_USERS --> SELECT_USER
    CREATE_USER --> SELECT_USER
    SELECT_USER --> LOAD_THREADS
    LOAD_THREADS --> THREAD_LIST
    CREATE_THREAD --> THREAD_LIST
```

Key session state variables:
- `st.session_state.users` - List of Zep user objects
- `st.session_state.current_user_id` - Active user ID
- `st.session_state.threads` - Dict of thread objects for current user
- `st.session_state.current_thread_id` - Active thread ID or `"pending"`

**Sources:** [examples/python/agent-memory-full-example/ui.py:31-108](), [examples/python/agent-memory-full-example/ui.py:129-191](), [examples/python/agent-memory-full-example/ui.py:194-239]()

### Latency Tracking

The application tracks three latency metrics per response:

| Metric | Measurement | Display Location |
|--------|-------------|------------------|
| `zep_retrieval_ms` | `get_user_context()` or `graph.search()` duration | Green badge with tooltip |
| `zep_llm_ms` | Time to first token (with context) | Gray text |
| `no_zep_llm_ms` | Time to first token (without context) | Gray text |

Timing implementation in agent:

```mermaid
graph LR
    START["zep_start = perf_counter()"] --> CALL["await get_user_context()"]
    CALL --> END["zep_end = perf_counter()"]
    END --> CALC["zep_retrieval_ms = (end - start) * 1000"]
    
    LLM_START["llm_start = perf_counter()"] --> STREAM["await create(...stream=True)"]
    STREAM --> FIRST["first chunk received"]
    FIRST --> LLM_END["llm_end = perf_counter()"]
    LLM_END --> LLM_CALC["llm_first_token_ms = (end - start) * 1000"]
```

**Sources:** [examples/python/agent-memory-full-example/agents.py:79-87](), [examples/python/agent-memory-full-example/agents.py:107-122](), [examples/python/agent-memory-full-example/ui.py:356-364]()

---

## Implementation Details

### ChatAgent Class

The `ChatAgent` class at [examples/python/agent-memory-full-example/agents.py:19-151]() encapsulates all AI interaction logic:

**Constructor Parameters:**
- `zep_client: AsyncZep` - Zep client for thread operations
- `model: str` - OpenAI model identifier (default: `"gpt-4o-mini-2024-07-18"`)

**Key Method: on_receive_message()**

Signature:
```python
async def on_receive_message(
    current_user_message: str,
    message_history: List[Dict[str, str]],
    thread_id: str,
    user_full_name: str,
    user_id: str,
    use_zep: bool = True
) -> AsyncGenerator[Tuple[str, dict], None]
```

Yields:
1. First yield: `(context_block, {})` - Context for UI display
2. Subsequent yields: `(token, {})` - Streamed response tokens
3. Final yield: `("", timing_data)` - Latency metrics

**Sources:** [examples/python/agent-memory-full-example/agents.py:19-151]()

### Zep Integration Points

The agent has two distinct Zep integration points marked in comments:

**Step 1/2: Message Storage and Context Retrieval** ([agents.py:65-89]())

```mermaid
graph TB
    CREATE_MSG["Message(role=user, content=..., name=...)"]
    CREATE_MSG --> ADD["thread.add_messages(messages=[msg])"]
    ADD --> GET["thread.get_user_context(mode=basic)"]
    GET --> EXTRACT["context_block = results.context"]
    EXTRACT --> TIME["Track zep_retrieval_ms"]
```

**Step 2/2: Response Storage** ([agents.py:128-142]())

```mermaid
graph TB
    RESP["full_response = accumulated tokens"]
    RESP --> CREATE["Message(role=assistant, content=response)"]
    CREATE --> STORE["thread.add_messages(messages=[msg])"]
```

**Sources:** [examples/python/agent-memory-full-example/agents.py:65-89](), [examples/python/agent-memory-full-example/agents.py:128-142]()

### Context Retrieval Patterns

The example demonstrates two approaches to context retrieval:

**Pattern 1: Automatic Context Assembly** (`ChatAgent`)

Uses the high-level `thread.get_user_context()` method which automatically assembles context from:
- Thread conversation history
- User graph facts
- Session summaries
- Entity relationships

```python
results = await self.zep_client.thread.get_user_context(
    thread_id=thread_id,
    mode="basic"
)
context_block = results.context
```

**Pattern 2: Custom Graph Search** (`ChatAgent_GraphSearch`)

Uses lower-level `graph.search()` for custom context construction:

```python
search_results = await self.zep_client.graph.search(
    user_id=user_id,
    query=user_message,
    scope="edges",
    limit=4
)
edges: List[EntityEdge] = search_results.edges or []
```

Each `EntityEdge` contains:
- `fact: str` - The relationship/fact text
- `valid_at: str` - Start of validity period
- `invalid_at: str` - End of validity period (or `None` for current)

The custom context builder at [agents.py:201-212]() formats these into a structured context block with temporal information.

**Sources:** [examples/python/agent-memory-full-example/agents.py:79-85](), [examples/python/agent-memory-full-example/agents.py:178-213]()

### Message Flow

Complete flow from user input to stored response:

```mermaid
sequenceDiagram
    participant User
    participant UI as ui.py
    participant Agent as ChatAgent
    participant Zep as Zep Cloud
    participant OpenAI as OpenAI API

    User->>UI: Enter message in chat_input
    UI->>UI: Set pending_prompt, generating_responses=True
    UI->>UI: Rerun to process prompt
    
    Note over UI: Generate Zep Response
    UI->>Agent: on_receive_message(use_zep=True)
    Agent->>Zep: thread.add_messages([user_msg])
    Agent->>Zep: thread.get_user_context()
    Zep-->>Agent: context_block
    Agent-->>UI: Yield (context_block, {})
    
    Agent->>OpenAI: create(stream=True, messages+context)
    loop Stream tokens
        OpenAI-->>Agent: token chunk
        Agent-->>UI: Yield (token, {})
        UI->>UI: Accumulate and display
    end
    
    Agent->>Zep: thread.add_messages([assistant_msg])
    Agent-->>UI: Yield ("", timing_data)
    
    Note over UI: Generate No-Zep Response
    UI->>Agent: on_receive_message(use_zep=False)
    Agent->>OpenAI: create(stream=True, messages only)
    loop Stream tokens
        OpenAI-->>Agent: token chunk
        Agent-->>UI: Yield (token, {})
        UI->>UI: Accumulate and display
    end
    Agent-->>UI: Yield ("", timing_data)
    
    UI->>UI: Set generating_responses=False
    UI->>User: Display both responses
```

**Sources:** [examples/python/agent-memory-full-example/ui.py:918-1025](), [examples/python/agent-memory-full-example/agents.py:42-150]()

---

## Setup and Usage

### Installation

Requirements are specified in [examples/python/agent-memory-full-example/requirements.txt:1-53]():

| Package | Version | Purpose |
|---------|---------|---------|
| `streamlit` | 1.50.0 | Web UI framework |
| `openai` | 1.109.1 | LLM API client |
| `zep-cloud` | 3.4.3 | Zep SDK |
| `nest_asyncio` | 1.6.0 | Async event loop compatibility |
| `python-dotenv` | 1.1.1 | Environment variable loading |

Installation commands:
```bash
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
```

**Sources:** [examples/python/agent-memory-full-example/README.md:6-21](), [examples/python/agent-memory-full-example/requirements.txt:1-53]()

### Environment Configuration

Required API keys in `.env` file:

| Variable | Purpose | Acquisition |
|----------|---------|-------------|
| `ZEP_API_KEY` | Zep Cloud authentication | https://app.getzep.com |
| `OPENAI_API_KEY` | OpenAI API access | https://platform.openai.com |

Template: [examples/python/agent-memory-full-example/.env.example:1-2]()

Loading mechanism: [examples/python/agent-memory-full-example/ui.py:10]() and [examples/python/agent-memory-full-example/ui.py:17]()

**Sources:** [examples/python/agent-memory-full-example/README.md:23-40](), [examples/python/agent-memory-full-example/.env.example:1-2]()

### Running the Application

Start command:
```bash
streamlit run ui.py
```

The application will open at `http://localhost:8501` with:
- User selector dropdown (with "New User" option)
- Thread list sidebar (sorted newest first)
- Chat interface with display mode toggle
- Message history loaded from Zep

**Sources:** [examples/python/agent-memory-full-example/README.md:42-48]()

### Pre-populating Memories

The pre-population script creates a test user with rich conversation history and structured data:

**User Configuration** ([populate-memories.py:9-12]())
```python
USER_ID = "John-12345"
USER_EMAIL = "john@example.com"
USER_FIRST_NAME = "John"
USER_LAST_NAME = "Doe"
```

**Execution:**
```bash
cd pre-populate-memories
python populate-memories.py
```

**Data Loaded:**

| Data Type | Source File | Count | Method |
|-----------|-------------|-------|--------|
| Conversation Threads | `conversations.json` | 12 threads | `thread.add_messages_batch()` |
| Structured Facts | `user_data.json` | 10 JSON objects | `graph.add(type="json")` |

**Structured Data Examples** ([user_data.json:1-79]())
- User preferences (smoothie order, music genres)
- Favorite restaurants (Canlis, Bangkok Street)
- Contacts (Sarah, Mom with time zones)
- Recurring meetings (team standup)
- Business metrics (Q4 revenue, funding round)

The script creates thread IDs with format `conversation-{uuid[:8]}` and logs success/failure for each operation.

**Sources:** [examples/python/agent-memory-full-example/README.md:60-74](), [examples/python/agent-memory-full-example/pre-populate-memories/populate-memories.py:41-99](), [examples/python/agent-memory-full-example/pre-populate-memories/user_data.json:1-79](), [examples/python/agent-memory-full-example/pre-populate-memories/conversations.json:1-310]()

---

## Code Entity Mapping

### Core Classes and Functions

| Entity | Location | Purpose |
|--------|----------|---------|
| `ChatAgent` | [agents.py:19-151]() | Main agent with automatic context retrieval |
| `ChatAgent_GraphSearch` | [agents.py:156-318]() | Agent with custom graph-based context |
| `on_receive_message()` | [agents.py:42-150](), [agents.py:216-316]() | Async message handler and response generator |
| `load_users_from_zep()` | [ui.py:31-50]() | Fetch all users from Zep |
| `create_new_user()` | [ui.py:52-81]() | Create new user in Zep |
| `create_zep_thread()` | [ui.py:83-108]() | Create new thread for user |
| `load_threads_from_zep()` | [ui.py:129-191]() | Load user's threads and messages |
| `display_messages_by_mode()` | [ui.py:563-639]() | Render messages based on display mode |
| `render_zep_response_box()` | [ui.py:399-465]() | Render Zep response with context |
| `render_no_zep_response_box()` | [ui.py:467-509]() | Render non-Zep response |

### Session State Variables

| Variable | Type | Purpose |
|----------|------|---------|
| `zep_api_key` | `str` | Zep API key from environment |
| `users` | `list` | All users from Zep |
| `current_user_id` | `str` | Active user ID |
| `threads` | `dict` | Thread objects for current user |
| `current_thread_id` | `str` | Active thread ID or "pending" |
| `agent` | `ChatAgent` | Single agent instance with Zep client |
| `no_zep_responses` | `dict` | Thread-to-responses mapping for non-Zep path |
| `latency_metrics` | `dict` | Thread-to-metrics mapping |
| `display_mode` | `str` | Current display mode ("both", "zep_only", "no_zep_only") |
| `generating_responses` | `bool` | Flag for dual response generation in progress |
| `pending_prompt` | `str` | User message waiting to be processed |

### Zep SDK Usage

| Operation | SDK Method | Location |
|-----------|------------|----------|
| List users | `zep_client.user.list_ordered()` | [ui.py:43]() |
| Create user | `zep_client.user.add()` | [ui.py:71-76]() |
| Create thread | `zep_client.thread.create()` | [ui.py:101-104]() |
| Get user threads | `zep_client.user.get_threads()` | [ui.py:146]() |
| Get thread messages | `zep_client.thread.get()` | [ui.py:154]() |
| Add messages | `zep_client.thread.add_messages()` | [agents.py:74-77]() |
| Get user context | `zep_client.thread.get_user_context()` | [agents.py:81-84]() |
| Graph search | `zep_client.graph.search()` | [agents.py:190-195]() |
| Add graph data | `zep_client.graph.add()` | [populate-memories.py:55-59]() |
| Batch add messages | `zep_client.thread.add_messages_batch()` | [populate-memories.py:91-94]() |

**Sources:** [examples/python/agent-memory-full-example/ui.py:31-191](), [examples/python/agent-memory-full-example/agents.py:42-195](), [examples/python/agent-memory-full-example/pre-populate-memories/populate-memories.py:41-99]()

---

# Page: Real Estate Quickstart Dashboard

# Real Estate Quickstart Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/python/zep-quickstart-dashboard/agents.py](examples/python/zep-quickstart-dashboard/agents.py)
- [examples/python/zep-quickstart-dashboard/data/conversations.json](examples/python/zep-quickstart-dashboard/data/conversations.json)
- [examples/python/zep-quickstart-dashboard/data/user.json](examples/python/zep-quickstart-dashboard/data/user.json)
- [examples/python/zep-quickstart-dashboard/data/user_data.json](examples/python/zep-quickstart-dashboard/data/user_data.json)
- [examples/python/zep-quickstart-dashboard/ontology.py](examples/python/zep-quickstart-dashboard/ontology.py)
- [examples/python/zep-quickstart-dashboard/zep_ingest.py](examples/python/zep-quickstart-dashboard/zep_ingest.py)

</details>



## Purpose and Scope

This document describes the Real Estate Quickstart Dashboard, a domain-specific demonstration application that shows how to build an AI assistant using Zep's custom ontology feature. The quickstart implements a real estate agent assistant with specialized entity types (Property, Neighborhood, School) and relationship models tailored to the home-buying process.

This example demonstrates custom ontology definition, structured data ingestion, and context-aware chat interactions. For basic Python usage without custom ontologies, see [Basic Python Examples](#5.1). For a more complex multi-agent example with UI, see [Agent Memory Full Example](#5.2).

**Sources:** [examples/python/zep-quickstart-dashboard/ontology.py:1-291](), [examples/python/zep-quickstart-dashboard/zep_ingest.py:1-206]()

## Application Overview

The Real Estate Quickstart Dashboard consists of three main components:

1. **Custom Ontology Definition** - Domain-specific entity and edge types for real estate
2. **Data Ingestion Script** - Populates Zep with user profiles, search history, and conversations
3. **Chat Agent** - AI assistant that uses Zep memory for personalized recommendations

The application models a home-buying journey where a user (Jane Doe) searches for properties, attends showings, and eventually makes an offer. The custom ontology captures domain-specific knowledge like property attributes, neighborhood preferences, and family requirements.

**Sources:** [examples/python/zep-quickstart-dashboard/ontology.py:1-10](), [examples/python/zep-quickstart-dashboard/zep_ingest.py:1-14](), [examples/python/zep-quickstart-dashboard/agents.py:1-7]()

## Architecture Diagram

```mermaid
graph TB
    subgraph "Data Layer"
        USER_JSON["data/user.json<br/>User Profile"]
        USER_DATA_JSON["data/user_data.json<br/>Search History"]
        CONV_JSON["data/conversations.json<br/>Past Conversations"]
    end
    
    subgraph "Ontology Definition"
        ONTOLOGY["ontology.py"]
        ENTITIES["Entity Types:<br/>Property, Neighborhood,<br/>School, Amenity,<br/>FamilyMember, Room,<br/>Showing, FinancingDetail"]
        EDGES["Edge Types:<br/>InterestedInProperty,<br/>ViewedProperty,<br/>RejectedProperty,<br/>MadeOffer,<br/>HasRequirement,<br/>PrefersNeighborhood,<br/>NeedsAmenity,<br/>HasBudgetConstraint"]
        ONTOLOGY --> ENTITIES
        ONTOLOGY --> EDGES
    end
    
    subgraph "Ingestion Script"
        INGEST["zep_ingest.py"]
        CREATE_USER["create_user()"]
        SET_ONTOLOGY["set_custom_ontology()"]
        INGEST_DATA["ingest_user_data()"]
        INGEST_CONV["ingest_conversations()"]
        INGEST --> CREATE_USER
        INGEST --> SET_ONTOLOGY
        INGEST --> INGEST_DATA
        INGEST --> INGEST_CONV
    end
    
    subgraph "Chat Interface"
        AGENTS["agents.py"]
        CHAT_AGENT["ChatAgent"]
        ON_RECEIVE["on_receive_message()"]
        AGENTS --> CHAT_AGENT
        CHAT_AGENT --> ON_RECEIVE
    end
    
    subgraph "Zep Cloud"
        USER_API["User API"]
        THREAD_API["Thread API"]
        GRAPH_API["Graph API"]
        TKG["Temporal Knowledge Graph"]
    end
    
    USER_JSON --> CREATE_USER
    USER_DATA_JSON --> INGEST_DATA
    CONV_JSON --> INGEST_CONV
    
    ONTOLOGY --> SET_ONTOLOGY
    
    CREATE_USER --> USER_API
    SET_ONTOLOGY --> GRAPH_API
    INGEST_DATA --> GRAPH_API
    INGEST_CONV --> THREAD_API
    
    USER_API --> TKG
    THREAD_API --> TKG
    GRAPH_API --> TKG
    
    ON_RECEIVE --> THREAD_API
    ON_RECEIVE --> GRAPH_API
    TKG --> ON_RECEIVE
```

**Sources:** [examples/python/zep-quickstart-dashboard/ontology.py:1-291](), [examples/python/zep-quickstart-dashboard/zep_ingest.py:15-206](), [examples/python/zep-quickstart-dashboard/agents.py:42-174]()

## Custom Ontology Definition

The ontology is defined in [examples/python/zep-quickstart-dashboard/ontology.py:1-291]() using Zep's `EntityModel` and `EdgeModel` base classes. The ontology contains 8 entity types and 8 edge types that model the real estate domain.

### Entity Types

| Entity Class | Description | Key Attributes | Lines |
|--------------|-------------|----------------|-------|
| `Property` | Real estate listing (house, condo, townhouse) | `address`, `price`, `bedrooms`, `bathrooms` | [17-38]() |
| `Neighborhood` | Geographic area or school district | `area_name`, `desirability` | [40-53]() |
| `School` | Educational institution near property | `school_name`, `school_type`, `rating` | [55-72]() |
| `Amenity` | Property feature (hardwood floors, garage, etc.) | `feature_name`, `importance` | [74-87]() |
| `FamilyMember` | Household member influencing decisions | `relationship`, `age`, `relevance` | [89-106]() |
| `Room` | Specific room with requirements | `room_type`, `desired_features` | [108-121]() |
| `Showing` | Scheduled property tour appointment | `property_address`, `showing_time`, `status` | [123-140]() |
| `FinancingDetail` | Mortgage and financial information | `financing_type`, `amount`, `details` | [142-159]() |

### Edge Types

| Edge Class | Description | Source→Target | Key Attributes | Lines |
|------------|-------------|---------------|----------------|-------|
| `InterestedInProperty` | User expressed interest in listing | User→Property | `property_address`, `interest_level` | [165-178]() |
| `ViewedProperty` | User physically toured property | User→Property | `property_address`, `viewing_date` | [180-193]() |
| `RejectedProperty` | User decided against property | User→Property | `property_address`, `rejection_reason` | [195-208]() |
| `MadeOffer` | User made purchase offer | User→Property | `property_address`, `offer_amount` | [210-223]() |
| `HasRequirement` | User needs specific criteria | User→Any | `requirement_type`, `requirement_details`, `priority` | [225-242]() |
| `PrefersNeighborhood` | User wants specific location | User→Neighborhood | `neighborhood_name`, `reason` | [244-257]() |
| `NeedsAmenity` | User wants specific feature | User→Amenity | `amenity_name`, `necessity_level` | [259-272]() |
| `HasBudgetConstraint` | User's financial limitations | User→Any | `min_price`, `max_price`, `flexibility` | [274-291]() |

All entity attributes use `EntityText`, `EntityInt`, `EntityFloat`, or `EntityBoolean` types from `zep_cloud.external_clients.ontology` [ontology.py:9]() with Pydantic `Field` descriptors that guide the LLM during knowledge extraction.

**Sources:** [examples/python/zep-quickstart-dashboard/ontology.py:9-291]()

## Data Ingestion Workflow

The [examples/python/zep-quickstart-dashboard/zep_ingest.py:1-206]() script performs a four-step ingestion process:

### Step 1: User Creation

The `create_user()` function [zep_ingest.py:15-51]() loads configuration from [data/user.json:1-6]() and creates a Zep user with `disable_default_ontology=True` to use only the custom real estate ontology:

```python
user = zep_client.user.add(
    user_id=user_id,
    email=user_email,
    first_name=user_first_name,
    last_name=user_last_name,
    disable_default_ontology=True,
)
```

The function raises a `ValueError` if the user already exists [zep_ingest.py:26-33](), preventing duplicate data.

**Sources:** [examples/python/zep-quickstart-dashboard/zep_ingest.py:15-51](), [examples/python/zep-quickstart-dashboard/data/user.json:1-6]()

### Step 2: Ontology Registration

The `set_custom_ontology()` function [zep_ingest.py:53-109]() registers the custom entity and edge types for the user:

```python
zep_client.graph.set_ontology(
    user_ids=[user_id],
    entities={
        "Property": Property,
        "Neighborhood": Neighborhood,
        "School": School,
        "Amenity": Amenity,
        "FamilyMember": FamilyMember,
        "Room": Room,
        "Showing": Showing,
        "FinancingDetail": FinancingDetail,
    },
    edges={
        "INTERESTED_IN_PROPERTY": (
            InterestedInProperty,
            [EntityEdgeSourceTarget(source="User", target="Property")]
        ),
        # ... additional edge definitions
    }
)
```

Each edge definition includes an `EntityEdgeSourceTarget` specification that constrains which entity types can be connected [zep_ingest.py:72-103]().

**Sources:** [examples/python/zep-quickstart-dashboard/zep_ingest.py:53-109]()

### Step 3: User Data Ingestion

The `ingest_user_data()` function [zep_ingest.py:111-139]() loads search history from [data/user_data.json:1-177]() and ingests each item into the user's knowledge graph:

- Loads 11 house search records containing search queries, filters, timestamps, and results viewed
- Augments each record with `user_id` and `user_full_name` [zep_ingest.py:121-125]()
- Calls `zep_client.graph.add(user_id=user_id, data=json.dumps(item), type="json")` [zep_ingest.py:128-132]()

The JSON data structure captures rich search context:

| Field | Example Value | Purpose |
|-------|---------------|---------|
| `search_query` | "4 bedroom family homes westside" | Natural language search intent |
| `filters.bedrooms` | 4 | Structured filter criteria |
| `filters.price_min` | 200000 | Budget constraints |
| `filters.location` | "Westside" | Geographic preference |
| `timestamp` | "2025-10-01T14:23:00Z" | Temporal information |
| `results_viewed` | 12 | Engagement metric |

**Sources:** [examples/python/zep-quickstart-dashboard/zep_ingest.py:111-139](), [examples/python/zep-quickstart-dashboard/data/user_data.json:1-177]()

### Step 4: Conversation Ingestion

The `ingest_conversations()` function [zep_ingest.py:141-180]() loads 5 conversation threads from [data/conversations.json:1-77]() representing the user's home-buying journey:

1. **Initial Requirements** - User discusses family needs (2 kids), budget ($200k-$400k), bedrooms (3-4), location (Westside), backyard requirement
2. **Property Interest** - User expresses interest in Maple Street property, schedules showing, inquires about parking and similar properties
3. **Feedback After Viewing** - User rejects Maple Street (cramped, only 2 bathrooms) and Oak Drive (outdated kitchen), refines requirements (move-in ready, 2.5+ bathrooms, hardwood floors, home office)
4. **Showing Request** - User interested in Birch Lane property, asks about school district (Riverside), backyard size, central AC, garage
5. **Offer Submission** - User loves Birch Lane, makes $375k offer (listed at $365k), discusses contingencies and 45-day close

Each conversation is ingested as a separate thread [zep_ingest.py:154-158]() with messages converted to Zep `Message` objects [zep_ingest.py:162-168]().

**Sources:** [examples/python/zep-quickstart-dashboard/zep_ingest.py:141-180](), [examples/python/zep-quickstart-dashboard/data/conversations.json:1-77]()

## Ingestion Data Flow

```mermaid
graph TD
    USER_JSON["user.json"]
    USER_DATA_JSON["user_data.json<br/>11 search records"]
    CONV_JSON["conversations.json<br/>5 conversation threads"]
    
    CREATE["create_user()<br/>zep_client.user.add()"]
    ONTOLOGY_SET["set_custom_ontology()<br/>zep_client.graph.set_ontology()"]
    DATA_INGEST["ingest_user_data()<br/>zep_client.graph.add()"]
    CONV_INGEST["ingest_conversations()<br/>zep_client.thread.create()<br/>zep_client.thread.add_messages()"]
    
    USER_API["Zep User Service"]
    GRAPH_API["Zep Graph Service"]
    THREAD_API["Zep Thread Service"]
    
    KG_PROC["Knowledge Graph Processing"]
    EXTRACTION["Entity/Edge Extraction<br/>using custom ontology"]
    
    USER_JSON --> CREATE
    CREATE --> USER_API
    
    USER_API --> ONTOLOGY_SET
    ONTOLOGY_SET --> GRAPH_API
    
    USER_DATA_JSON --> DATA_INGEST
    DATA_INGEST --> GRAPH_API
    
    CONV_JSON --> CONV_INGEST
    CONV_INGEST --> THREAD_API
    
    GRAPH_API --> KG_PROC
    THREAD_API --> KG_PROC
    KG_PROC --> EXTRACTION
```

**Sources:** [examples/python/zep-quickstart-dashboard/zep_ingest.py:15-206](), [examples/python/zep-quickstart-dashboard/data/user.json:1-6](), [examples/python/zep-quickstart-dashboard/data/user_data.json:1-177](), [examples/python/zep-quickstart-dashboard/data/conversations.json:1-77]()

## Chat Agent Implementation

The `ChatAgent` class in [examples/python/zep-quickstart-dashboard/agents.py:42-174]() provides streaming chat functionality with optional Zep memory integration.

### ChatAgent Class Structure

| Component | Type | Description | Lines |
|-----------|------|-------------|-------|
| `__init__` | Method | Initializes OpenAI and Zep clients, sets model | [52-62]() |
| `on_receive_message` | Async Method | Main handler for incoming messages | [65-173]() |
| `zep_client` | Attribute | AsyncZep client for thread/graph operations | [62]() |
| `openai_client` | Attribute | AsyncOpenAI client for chat completions | [60]() |
| `model` | Attribute | OpenAI model identifier (default: "gpt-4o-mini-2024-07-18") | [52]() |

### Message Processing Flow

The `on_receive_message()` method implements a two-phase Zep integration pattern marked by comments [agents.py:88-111]() and [agents.py:151-165]():

**Phase 1: Context Retrieval** (if `use_zep=True`)
1. Add user message to Zep thread using `Message(name=user_full_name, content=current_user_message, role="user")` [agents.py:92-99]()
2. Retrieve context with timing: `results = await self.zep_client.thread.get_user_context(thread_id=thread_id)` [agents.py:103-106]()
3. Extract context block and calculate retrieval latency [agents.py:107-109]()

**Phase 2: Response Storage** (if `use_zep=True`)
1. Stream response from OpenAI and accumulate full text [agents.py:130-149]()
2. Add assistant message to Zep thread: `Message(name="AI Assistant", content=full_response, role="assistant")` [agents.py:155-162]()

**Sources:** [examples/python/zep-quickstart-dashboard/agents.py:42-174]()

### Streaming Response Protocol

The method yields three types of outputs:

| Yield Type | Format | When | Purpose | Lines |
|------------|--------|------|---------|-------|
| Context Block | `(context_block, {})` | First yield | UI displays retrieved context | [115]() |
| Token Chunks | `(token, {})` | During streaming | UI displays incremental response | [149]() |
| Timing Metadata | `("", {"zep_retrieval_ms": X, "llm_first_token_ms": Y})` | Final yield | UI displays performance metrics | [168-173]() |

The first token latency is tracked separately to measure Time-To-First-Token (TTFT) [agents.py:130-145]().

**Sources:** [examples/python/zep-quickstart-dashboard/agents.py:65-173]()

### System Prompt Construction

The system prompt combines instructions with retrieved context [agents.py:117-122]():

```
You are a helpful assistant. 
Keep responses under 100 words. 
Use the context provided to personalize your recommendations and assistance.

{context_block}
```

The context block contains relevant facts extracted from the user's knowledge graph, such as:
- Previous property viewings and rejections
- Stated requirements (bedrooms, bathrooms, amenities)
- Budget constraints and financing details
- Family members and their needs
- Neighborhood preferences

**Sources:** [examples/python/zep-quickstart-dashboard/agents.py:117-127]()

## Agent Discovery Mechanism

The [examples/python/zep-quickstart-dashboard/agents.py:20-39]() module includes a `get_all_agent_classes()` function that uses Python introspection to dynamically discover agent implementations:

```python
def get_all_agent_classes():
    current_module = inspect.getmodule(inspect.currentframe())
    agent_classes = []
    for name, obj in inspect.getmembers(current_module, inspect.isclass):
        if obj.__module__ == current_module.__name__:
            if hasattr(obj, 'on_receive_message'):
                agent_classes.append(obj)
    return agent_classes
```

This pattern allows a UI layer to enumerate available agents without hardcoding class names, supporting extensibility for additional agent implementations.

**Sources:** [examples/python/zep-quickstart-dashboard/agents.py:20-39]()

## Usage Workflow

The complete workflow for using the Real Estate Quickstart Dashboard:

```mermaid
graph TD
    START["Start"]
    ENV["Set environment variables<br/>ZEP_API_KEY<br/>OPENAI_API_KEY"]
    RUN_INGEST["Run: python zep_ingest.py"]
    
    CREATE["create_user()<br/>Creates Jane-XXXXXX user"]
    SET_ONT["set_custom_ontology()<br/>Registers 8 entities + 8 edges"]
    INGEST_DATA["ingest_user_data()<br/>Adds 11 search records to graph"]
    INGEST_CONV["ingest_conversations()<br/>Creates 5 threads with messages"]
    
    WAIT["Wait for Zep processing<br/>Entity/edge extraction"]
    
    RUN_AGENT["Initialize ChatAgent<br/>with zep_client"]
    CHAT["Call on_receive_message()<br/>with thread_id, user_id"]
    
    RETRIEVE["get_user_context()<br/>Retrieves relevant facts"]
    LLM["OpenAI chat completion<br/>with context + history"]
    STORE["add_messages()<br/>Stores assistant response"]
    
    END["End"]
    
    START --> ENV
    ENV --> RUN_INGEST
    RUN_INGEST --> CREATE
    CREATE --> SET_ONT
    SET_ONT --> INGEST_DATA
    INGEST_DATA --> INGEST_CONV
    INGEST_CONV --> WAIT
    
    WAIT --> RUN_AGENT
    RUN_AGENT --> CHAT
    CHAT --> RETRIEVE
    RETRIEVE --> LLM
    LLM --> STORE
    STORE --> END
```

**Sources:** [examples/python/zep-quickstart-dashboard/zep_ingest.py:182-206](), [examples/python/zep-quickstart-dashboard/agents.py:52-173]()

## Key Implementation Patterns

### Custom Ontology with disable_default_ontology

The quickstart demonstrates a pure custom ontology approach by setting `disable_default_ontology=True` when creating the user [zep_ingest.py:46]():

```python
user = zep_client.user.add(
    user_id=user_id,
    disable_default_ontology=True,  # Only use custom entities/edges
)
```

This ensures Zep extracts only domain-specific entities (Property, Neighborhood, etc.) rather than generic entities (Person, Organization, etc.), improving extraction precision for specialized domains.

### JSON Data Augmentation

The ingestion script augments each JSON record with user metadata before adding to the graph [zep_ingest.py:121-125]():

```python
for key, data_dict in item.items():
    data_dict["user_id"] = user_id
    data_dict["user_full_name"] = user_full_name
```

This pattern ensures the knowledge graph can associate extracted facts with the correct user even when processing multiple users.

### Conditional Zep Integration

The `ChatAgent.on_receive_message()` method accepts a `use_zep` parameter [agents.py:76](), allowing the same agent code to function with or without Zep memory:

- When `use_zep=True`: Stores messages in threads, retrieves context, tracks retrieval latency
- When `use_zep=False`: Pure OpenAI chat without memory storage or context augmentation

This pattern enables A/B comparison of memory-augmented vs. baseline performance.

**Sources:** [examples/python/zep-quickstart-dashboard/zep_ingest.py:15-51](), [examples/python/zep-quickstart-dashboard/zep_ingest.py:111-139](), [examples/python/zep-quickstart-dashboard/agents.py:65-173]()

## File Structure Summary

| File | Lines | Purpose |
|------|-------|---------|
| `ontology.py` | 291 | Defines 8 entity types and 8 edge types for real estate domain using `EntityModel` and `EdgeModel` |
| `zep_ingest.py` | 206 | Creates user, sets ontology, ingests search history and conversations into Zep |
| `agents.py` | 175 | Implements `ChatAgent` with streaming responses and Zep memory integration |
| `data/user.json` | 6 | User profile configuration (name, email) |
| `data/user_data.json` | 177 | 11 house search records with queries, filters, timestamps |
| `data/conversations.json` | 77 | 5 conversation threads representing home-buying journey |

**Sources:** [examples/python/zep-quickstart-dashboard/ontology.py:1-291](), [examples/python/zep-quickstart-dashboard/zep_ingest.py:1-206](), [examples/python/zep-quickstart-dashboard/agents.py:1-175](), [examples/python/zep-quickstart-dashboard/data/user.json:1-6](), [examples/python/zep-quickstart-dashboard/data/user_data.json:1-177](), [examples/python/zep-quickstart-dashboard/data/conversations.json:1-77]()

---

# Page: Development Tools

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [zep-eval-harness/README.md](zep-eval-harness/README.md)
- [zep-eval-harness/zep_evaluate.py](zep-eval-harness/zep_evaluate.py)
- [zep-eval-harness/zep_ingest.py](zep-eval-harness/zep_ingest.py)

</details>



This document covers the testing and evaluation tools available in the Zep repository for validating memory retrieval quality and developing integrations. The primary tool is the **Zep Eval Harness**, which provides an end-to-end framework for testing Zep's memory retrieval and question-answering capabilities.

For information about building new integration packages, see [Integration Package Development](#7.2). For the CI/CD testing workflows used to validate integrations, see [CI/CD Workflows](#7.3).

## Evaluation Harness Overview

The Zep Eval Harness is a standalone evaluation framework located in the `zep-eval-harness/` directory. It enables developers to systematically test how well Zep's temporal knowledge graph retrieves relevant context and supports accurate question answering. The harness uses a two-metric approach:

| Metric | Type | Purpose |
|--------|------|---------|
| **Context Completeness** | Primary | Evaluates whether Zep's graph search retrieved sufficient information to answer questions |
| **Answer Accuracy** | Secondary | Evaluates whether the AI generated correct answers using the retrieved context |

This separation allows developers to diagnose whether issues stem from retrieval (Zep's responsibility) or generation (the LLM's responsibility).

**Sources:** [zep-eval-harness/README.md:1-68]()

## Evaluation Pipeline Architecture

The harness consists of two main scripts that form a complete evaluation workflow:

```mermaid
graph TB
    subgraph "Data Preparation"
        USERS["data/users.json<br/>User definitions"]
        CONV["data/conversations/<br/>{user_id}_{conv_id}.json"]
        TELEM["data/telemetry/<br/>{user_id}_{type}.json"]
        TESTS["data/test_cases/<br/>{user_id}_tests.json"]
    end
    
    subgraph "zep_ingest.py"
        LOAD_USERS["load_user_definitions()"]
        CREATE_USER["create_user()"]
        LOAD_CONV["load_conversations_for_user()"]
        LOAD_TELEM["load_telemetry_for_user()"]
        ADD_CONV["add_conversations_to_zep()"]
        ADD_TELEM["add_telemetry_to_zep()"]
        MANIFEST["write_run_manifest()"]
    end
    
    subgraph "Zep Cloud Processing"
        ZEP_THREADS["Thread API<br/>Message storage"]
        ZEP_GRAPH["Graph API<br/>Episode processing"]
        ZEP_KG["Graphiti Knowledge Graph<br/>Entity/fact extraction"]
    end
    
    subgraph "zep_evaluate.py"
        LOAD_MAN["load_run_manifest()"]
        LOAD_TESTS["load_all_test_cases()"]
        SEARCH["perform_graph_search()"]
        CONSTRUCT["construct_context_block()"]
        EVAL_CTX["evaluate_context_completeness()"]
        GEN_RESP["generate_ai_response()"]
        GRADE["grade_ai_response()"]
        SAVE["save_results()"]
    end
    
    subgraph "Run Output"
        RUN_DIR["runs/{number}_{timestamp}/<br/>manifest.json<br/>evaluation_results_{timestamp}.json"]
    end
    
    USERS --> LOAD_USERS
    LOAD_USERS --> CREATE_USER
    CONV --> LOAD_CONV
    TELEM --> LOAD_TELEM
    LOAD_CONV --> ADD_CONV
    LOAD_TELEM --> ADD_TELEM
    CREATE_USER --> ADD_CONV
    CREATE_USER --> ADD_TELEM
    ADD_CONV --> ZEP_THREADS
    ADD_TELEM --> ZEP_GRAPH
    ZEP_THREADS --> ZEP_KG
    ZEP_GRAPH --> ZEP_KG
    CREATE_USER --> MANIFEST
    ADD_CONV --> MANIFEST
    ADD_TELEM --> MANIFEST
    MANIFEST --> RUN_DIR
    
    RUN_DIR --> LOAD_MAN
    TESTS --> LOAD_TESTS
    LOAD_MAN --> SEARCH
    LOAD_TESTS --> SEARCH
    SEARCH --> CONSTRUCT
    CONSTRUCT --> EVAL_CTX
    CONSTRUCT --> GEN_RESP
    EVAL_CTX --> SAVE
    GEN_RESP --> GRADE
    GRADE --> SAVE
    SAVE --> RUN_DIR
```

**Sources:** [zep-eval-harness/README.md:44-68](), [zep-eval-harness/zep_ingest.py:1-449](), [zep-eval-harness/zep_evaluate.py:1-1129]()

## Ingestion Script (zep_ingest.py)

The `zep_ingest.py` script populates Zep with test data and creates a run manifest for tracking.

### Core Functions

| Function | Purpose | File Reference |
|----------|---------|----------------|
| `load_user_definitions()` | Loads user profiles from `data/users.json` | [zep-eval-harness/zep_ingest.py:24-38]() |
| `create_user()` | Creates Zep user with randomized ID suffix for idempotency | [zep-eval-harness/zep_ingest.py:41-88]() |
| `load_conversations_for_user()` | Loads conversation files matching pattern `{user_id}_*.json` | [zep-eval-harness/zep_ingest.py:90-109]() |
| `load_telemetry_for_user()` | Loads telemetry files matching pattern `{user_id}_*.json` | [zep-eval-harness/zep_ingest.py:112-130]() |
| `add_conversations_to_zep()` | Adds messages to threads using `thread.add_messages()` API | [zep-eval-harness/zep_ingest.py:133-196]() |
| `add_telemetry_to_zep()` | Adds JSON data to graph using `graph.add_batch()` API | [zep-eval-harness/zep_ingest.py:199-243]() |
| `write_run_manifest()` | Creates run directory and manifest file | [zep-eval-harness/zep_ingest.py:274-309]() |

### Run Tracking System

Each ingestion creates a numbered run with a timestamped directory:

```mermaid
graph LR
    subgraph "Run Directory Structure"
        RUNS["runs/"]
        RUN1["1_20251103T092345/"]
        RUN2["2_20251103T143012/"]
        MAN1["manifest.json"]
        EVAL1["evaluation_results_20251103T093012.json"]
        MAN2["manifest.json"]
        EVAL2["evaluation_results_20251103T144523.json"]
    end
    
    RUNS --> RUN1
    RUNS --> RUN2
    RUN1 --> MAN1
    RUN1 --> EVAL1
    RUN2 --> MAN2
    RUN2 --> EVAL2
```

The manifest tracks:
- Run number and timestamp
- Created user IDs with random suffixes (for idempotency)
- Thread IDs for each conversation
- Statistics (conversation count, telemetry file count)
- Ontology configuration (default vs. custom)

**Sources:** [zep-eval-harness/README.md:65-109](), [zep-eval-harness/zep_ingest.py:246-309]()

### Command-Line Usage

```bash
# Use default Zep ontology
uv run zep_ingest.py

# Use custom ontology (disables default)
uv run zep_ingest.py --custom-ontology
```

The `--custom-ontology` flag calls the `set_custom_ontology()` function from `ontology.py` if available [zep-eval-harness/zep_ingest.py:14-21]().

**Sources:** [zep-eval-harness/README.md:25-32](), [zep-eval-harness/zep_ingest.py:312-448]()

## Evaluation Script (zep_evaluate.py)

The `zep_evaluate.py` script executes the complete evaluation pipeline: search, context evaluation, response generation, and answer grading.

### Pipeline Execution Flow

```mermaid
graph TB
    subgraph "process_single_query()"
        START["Start query processing"]
        
        subgraph "Step 1: Search"
            SEARCH["perform_graph_search()<br/>nodes + edges search"]
            CONSTRUCT["construct_context_block()<br/>Format FACTS and ENTITIES"]
        end
        
        subgraph "Step 2 & 3: Parallel Execution"
            EVAL["evaluate_context_completeness()<br/>PRIMARY METRIC<br/>LLM Judge: gpt-4.1"]
            GEN["generate_ai_response()<br/>Response Generation<br/>Model: gpt-5-mini"]
        end
        
        subgraph "Step 4: Grading"
            GRADE["grade_ai_response()<br/>SECONDARY METRIC<br/>LLM Judge: gpt-4.1"]
        end
        
        RESULT["Return evaluation result<br/>with all metrics + timing"]
    end
    
    START --> SEARCH
    SEARCH --> CONSTRUCT
    CONSTRUCT --> EVAL
    CONSTRUCT --> GEN
    EVAL --> RESULT
    GEN --> GRADE
    GRADE --> RESULT
```

**Sources:** [zep-eval-harness/zep_evaluate.py:575-676]()

### Key Evaluation Functions

| Function | Purpose | Configuration |
|----------|---------|---------------|
| `perform_graph_search()` | Searches nodes and edges in parallel using `zep_client.graph.search()` | `FACTS_LIMIT=20`, `ENTITIES_LIMIT=10`, `EPISODES_LIMIT=0`, `reranker="cross_encoder"` |
| `construct_context_block()` | Formats search results into structured context with FACTS and ENTITIES sections | Includes temporal validity ranges and attributes |
| `evaluate_context_completeness()` | LLM judge evaluates if context has sufficient information (COMPLETE/PARTIAL/INSUFFICIENT) | Uses `gpt-4.1` with structured output via Pydantic `CompletenessGrade` model |
| `generate_ai_response()` | Generates answer using retrieved context | Uses `gpt-5-mini` with reasoning effort="medium" |
| `grade_ai_response()` | LLM judge evaluates if answer matches golden answer | Uses `gpt-4.1` with structured output via Pydantic `Grade` model |

**Sources:** [zep-eval-harness/zep_evaluate.py:21-29](), [zep-eval-harness/zep_evaluate.py:161-216](), [zep-eval-harness/zep_evaluate.py:218-336](), [zep-eval-harness/zep_evaluate.py:481-572](), [zep-eval-harness/zep_evaluate.py:343-394](), [zep-eval-harness/zep_evaluate.py:401-474]()

### Search Configuration

The search parameters are defined as module-level constants:

```python
# From zep_evaluate.py:21-24
FACTS_LIMIT = 20      # Number of facts (edges) to return
ENTITIES_LIMIT = 10   # Number of entities (nodes) to return
EPISODES_LIMIT = 0    # Number of episodes to return (disabled by default)
```

The `perform_graph_search()` function executes parallel searches across scopes [zep-eval-harness/zep_evaluate.py:161-216]():

```mermaid
graph LR
    QUERY["Query string"]
    
    subgraph "Parallel Graph Search"
        NODES["nodes_task<br/>scope='nodes'<br/>limit=ENTITIES_LIMIT"]
        EDGES["edges_task<br/>scope='edges'<br/>limit=FACTS_LIMIT"]
        EPISODES["episodes_task<br/>scope='episodes'<br/>limit=EPISODES_LIMIT<br/>(optional)"]
    end
    
    RESULT["Combined search results<br/>{nodes, edges, episodes}"]
    
    QUERY --> NODES
    QUERY --> EDGES
    QUERY --> EPISODES
    NODES --> RESULT
    EDGES --> RESULT
    EPISODES --> RESULT
```

**Sources:** [zep-eval-harness/zep_evaluate.py:21-24](), [zep-eval-harness/zep_evaluate.py:161-216]()

### Context Block Construction

The `construct_context_block()` function formats search results into a structured template [zep-eval-harness/zep_evaluate.py:218-336]():

```
# These are the most relevant facts
# Facts ending in "present" are currently valid
# Facts with a past end date are NO LONGER VALID.
<FACTS>
{fact} (Date range: {valid_at} - {invalid_at})
  Labels: {labels}
  Attributes:
    {attribute_name}: {attribute_value}

</FACTS>

# These are the most relevant entities (people, locations, organizations, items, and more).
<ENTITIES>
Name: {name}
Labels: {labels}
Attributes:
  {attribute_name}: {attribute_value}
Summary: {summary}

</ENTITIES>
```

This format emphasizes temporal validity and structured attributes, which are core features of Graphiti's temporal knowledge graph.

**Sources:** [zep-eval-harness/zep_evaluate.py:218-336]()

### Pydantic Models for Structured Evaluation

The evaluation script uses Pydantic models for structured LLM outputs [zep-eval-harness/zep_evaluate.py:31-59]():

```python
class Grade(BaseModel):
    """For grading AI-generated answers"""
    correct: bool
    reasoning: str

class CompletenessGrade(BaseModel):
    """For evaluating context completeness"""
    completeness: str  # "COMPLETE", "PARTIAL", or "INSUFFICIENT"
    reasoning: str
    missing_elements: List[str]
    present_elements: List[str]
```

These models are used with OpenAI's structured output API via `responses.parse()` [zep-eval-harness/zep_evaluate.py:460-473]().

**Sources:** [zep-eval-harness/zep_evaluate.py:31-59](), [zep-eval-harness/zep_evaluate.py:460-473](), [zep-eval-harness/zep_evaluate.py:552-571]()

### Batch Processing

The evaluation script processes test cases in batches to avoid overwhelming APIs [zep-eval-harness/zep_evaluate.py:683-748]():

```python
batch_size = 15  # Process 15 queries concurrently

for i in range(0, len(test_cases), batch_size):
    batch = test_cases[i : i + batch_size]
    tasks = [process_single_query(...) for test_case in batch]
    batch_results = await asyncio.gather(*tasks)
```

**Sources:** [zep-eval-harness/zep_evaluate.py:683-748]()

### Command-Line Usage

```bash
# Evaluate the latest run
uv run zep_evaluate.py

# Evaluate a specific run number
uv run zep_evaluate.py 1
```

**Sources:** [zep-eval-harness/README.md:34-41](), [zep-eval-harness/zep_evaluate.py:1061-1128]()

## Evaluation Metrics and Output

### Metric Definitions

The harness tracks two independent metrics:

**Primary Metric: Context Completeness**

Evaluates whether Zep's graph search retrieved sufficient information to answer the question:
- `COMPLETE`: All necessary information present in context
- `PARTIAL`: Some relevant information, but incomplete
- `INSUFFICIENT`: Missing critical information

This metric directly assesses Zep's retrieval quality, independent of the AI's answer generation [zep-eval-harness/README.md:235-243]().

**Secondary Metric: Answer Accuracy**

Evaluates whether the AI's generated answer matches the golden answer:
- `CORRECT`: Answer conveys the same key information
- `WRONG`: Answer is missing critical information or incorrect

**Sources:** [zep-eval-harness/README.md:235-251]()

### Result Structure

Results are saved to `runs/{run_number}/evaluation_results_{timestamp}.json` [zep-eval-harness/zep_evaluate.py:927-965]():

```json
{
  "evaluation_timestamp": "20251106T213303",
  "run_number": 1,
  "search_configuration": {
    "facts_limit": 20,
    "entities_limit": 10,
    "episodes_limit": 0
  },
  "model_configuration": {
    "response_model": "gpt-5-mini",
    "judge_model": "gpt-4.1"
  },
  "aggregate_scores": {
    "total_tests": 40,
    "completeness": {
      "complete": 35,
      "complete_rate": 87.5,
      "partial": 3,
      "insufficient": 2
    },
    "accuracy": {
      "correct": 32,
      "accuracy_rate": 80.0
    },
    "timing": {
      "total_median_ms": 1895,
      "search_median_ms": 245,
      "completeness_median_ms": 850,
      "grading_median_ms": 380
    },
    "correlation": {
      "complete_and_correct": 30,
      "complete_but_wrong": 5,
      "accuracy_when_complete": 85.7
    }
  },
  "user_scores": { /* per-user breakdown */ },
  "detailed_results": { /* full test case results */ }
}
```

**Sources:** [zep-eval-harness/README.md:253-309](), [zep-eval-harness/zep_evaluate.py:927-965]()

### Statistics Calculation

The `calculate_aggregate_statistics()` function computes comprehensive metrics [zep-eval-harness/zep_evaluate.py:755-925]():

```mermaid
graph TB
    RESULTS["Raw evaluation results<br/>per user, per test case"]
    
    subgraph "Per-User Statistics"
        USER_COMP["Completeness rates<br/>complete/partial/insufficient"]
        USER_ACC["Accuracy rates<br/>correct/incorrect"]
    end
    
    subgraph "Aggregate Statistics"
        AGG_COMP["Overall completeness<br/>across all users"]
        AGG_ACC["Overall accuracy<br/>across all users"]
        TIMING["Timing statistics<br/>median + stdev"]
        TOKENS["Token usage<br/>median + total"]
        CORR["Correlation analysis<br/>completeness vs accuracy"]
    end
    
    OUTPUT["aggregate_scores<br/>+ user_scores"]
    
    RESULTS --> USER_COMP
    RESULTS --> USER_ACC
    RESULTS --> AGG_COMP
    RESULTS --> AGG_ACC
    RESULTS --> TIMING
    RESULTS --> TOKENS
    RESULTS --> CORR
    
    USER_COMP --> OUTPUT
    USER_ACC --> OUTPUT
    AGG_COMP --> OUTPUT
    AGG_ACC --> OUTPUT
    TIMING --> OUTPUT
    TOKENS --> OUTPUT
    CORR --> OUTPUT
```

**Sources:** [zep-eval-harness/zep_evaluate.py:755-925]()

## Data Structure and Conventions

The harness uses file naming conventions for automatic data discovery:

### File Organization

| Directory | File Pattern | Purpose |
|-----------|--------------|---------|
| `data/users.json` | Single file | User profile definitions with metadata |
| `data/conversations/` | `{user_id}_{conversation_id}.json` | Conversation messages with timestamps |
| `data/telemetry/` | `{user_id}_{data_type}.json` | Structured JSON data for graph ingestion |
| `data/test_cases/` | `{user_id}_tests.json` | Test questions with golden answers |

**Sources:** [zep-eval-harness/README.md:113-193]()

### Conversation File Structure

```json
{
  "conversation_id": "conv_001",
  "user_id": "zep_eval_test_user_001",
  "messages": [
    {
      "role": "user",
      "content": "message content",
      "timestamp": "2024-03-15T10:30:00Z"
    }
  ]
}
```

Messages are ingested via the Thread API using `zep_client.thread.add_messages()` [zep-eval-harness/zep_ingest.py:162-190]().

**Sources:** [zep-eval-harness/README.md:138-154](), [zep-eval-harness/zep_ingest.py:133-196]()

### Test Case Structure

```json
{
  "user_id": "zep_eval_test_user_001",
  "test_cases": [
    {
      "id": "test_001_dog_name",
      "category": "basic_facts",
      "query": "What is my dog's name?",
      "golden_answer": "Your dog's name is Max.",
      "requires_telemetry": false
    }
  ]
}
```

**Sources:** [zep-eval-harness/README.md:163-180]()

## Multi-User Support

The harness automatically handles multiple users through:

1. **Separate user creation** with unique IDs and random suffixes [zep-eval-harness/zep_ingest.py:41-88]()
2. **User ID mapping** in manifest from base IDs to Zep IDs [zep-eval-harness/zep_ingest.py:397-407]()
3. **Independent evaluation** for each user's test cases [zep-eval-harness/zep_evaluate.py:704-747]()
4. **Per-user statistics** in evaluation results [zep-eval-harness/zep_evaluate.py:763-803]()

The evaluation script uses the manifest's user mapping to resolve base user IDs to actual Zep user IDs [zep-eval-harness/zep_evaluate.py:698-710]():

```python
# Map base user IDs to actual Zep user IDs
user_mapping = {}
for user_data in manifest["users"]:
    base_id = user_data["base_user_id"]
    zep_id = user_data["zep_user_id"]
    user_mapping[base_id] = zep_id
```

**Sources:** [zep-eval-harness/README.md:182-193](), [zep-eval-harness/zep_evaluate.py:698-710]()

## Custom Ontology Support

The harness supports testing with custom ontologies by disabling Zep's default ontology [zep-eval-harness/zep_ingest.py:14-21](), [zep-eval-harness/zep_ingest.py:41-86]():

```python
# Import custom ontology definitions
from ontology import set_custom_ontology, ENTITY_TYPES, EDGE_TYPES

# Create user with custom ontology
user = await zep_client.user.add(
    user_id=user_id,
    disable_default_ontology=True  # Suppress default ontology
)

# Apply custom ontology to the user
await set_custom_ontology(zep_client, user_ids=[user_id])
```

The manifest tracks ontology configuration [zep-eval-harness/zep_ingest.py:293-301]():

```json
{
  "ontology": {
    "type": "custom",
    "default_ontology_disabled": true,
    "custom_entity_types": ["Person", "Location", "Organization", "Event", "Item"],
    "custom_edge_types": ["LIVES_IN", "WORKS_FOR", "ATTENDED", "OWNS"]
  }
}
```

**Sources:** [zep-eval-harness/README.md:223-233](), [zep-eval-harness/zep_ingest.py:14-21](), [zep-eval-harness/zep_ingest.py:41-86](), [zep-eval-harness/zep_ingest.py:293-301]()

## Best Practices for Test Design

The harness documentation provides guidance for creating effective test cases [zep-eval-harness/README.md:333-360]():

### 1. Ensure Answer Availability

The answer to each test question must be present in the ingested data (conversations or telemetry). Tests become unfair when expecting answers about information never provided.

### 2. Write Clear Golden Answers

Golden answers should be specific and concise, focusing on key information:

**Good:** `"Your dog's name is Max."`

**Poor:** `"You mentioned that you adopted a golden retriever puppy named Max from the shelter last Tuesday, and he's 3 months old"` (too verbose)

### 3. Write Unambiguous Questions

Clear, specific questions produce more consistent evaluation results:

**Ambiguous:** `"What did I request?"` (multiple requests might exist)

**Better:** `"What is my dog's name?"`, `"When is my vet appointment?"`

### 4. Consider Context and Scope

Ensure test questions clearly specify necessary context like timeframes, locations, or specific instances when multiple similar topics exist in conversation history.

**Sources:** [zep-eval-harness/README.md:333-360]()

## Integration with Zep Platform

The evaluation harness interacts with Zep Cloud through three primary API surfaces:

```mermaid
graph TB
    subgraph "Zep Eval Harness"
        INGEST["zep_ingest.py"]
        EVALUATE["zep_evaluate.py"]
    end
    
    subgraph "Zep Cloud APIs"
        USER_API["User API<br/>user.add()"]
        THREAD_API["Thread API<br/>thread.create()<br/>thread.add_messages()"]
        GRAPH_API["Graph API<br/>graph.add_batch()<br/>graph.search()"]
    end
    
    subgraph "Zep Cloud Backend"
        GRAPHITI["Graphiti Processor<br/>Entity extraction<br/>Fact generation<br/>Temporal reasoning"]
        KG["Knowledge Graph<br/>Neo4j storage"]
    end
    
    INGEST --> USER_API
    INGEST --> THREAD_API
    INGEST --> GRAPH_API
    
    EVALUATE --> GRAPH_API
    
    USER_API --> GRAPHITI
    THREAD_API --> GRAPHITI
    GRAPH_API --> GRAPHITI
    
    GRAPHITI --> KG
    KG --> GRAPH_API
```

The harness validates the complete pipeline from data ingestion through knowledge graph construction to retrieval, providing insights into:
- How well Graphiti extracts entities and facts from conversations
- How effectively temporal reasoning maintains fact validity
- How accurately the reranker retrieves relevant context
- How context quality impacts answer generation

**Sources:** [zep-eval-harness/zep_ingest.py:133-243](), [zep-eval-harness/zep_evaluate.py:161-216]()

---

# Page: Evaluation Harness

# Evaluation Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [zep-eval-harness/.env.example](zep-eval-harness/.env.example)
- [zep-eval-harness/.gitignore](zep-eval-harness/.gitignore)
- [zep-eval-harness/README.md](zep-eval-harness/README.md)
- [zep-eval-harness/data/conversations/zep_eval_test_user_001_conv_001.json](zep-eval-harness/data/conversations/zep_eval_test_user_001_conv_001.json)
- [zep-eval-harness/data/conversations/zep_eval_test_user_001_conv_002.json](zep-eval-harness/data/conversations/zep_eval_test_user_001_conv_002.json)
- [zep-eval-harness/data/test_cases/zep_eval_test_user_001_tests.json](zep-eval-harness/data/test_cases/zep_eval_test_user_001_tests.json)
- [zep-eval-harness/pyproject.toml](zep-eval-harness/pyproject.toml)
- [zep-eval-harness/zep_evaluate.py](zep-eval-harness/zep_evaluate.py)
- [zep-eval-harness/zep_ingest.py](zep-eval-harness/zep_ingest.py)

</details>



## Purpose and Scope

The Evaluation Harness is an end-to-end testing framework for measuring Zep's memory retrieval quality and AI response accuracy in conversational scenarios. It consists of two Python scripts that ingest test data into Zep Cloud and then evaluate the system's ability to retrieve relevant context and generate correct answers.

The harness is located in the `zep-eval-harness/` directory and operates independently of the AI framework integrations. For examples of how AI frameworks use Zep in production, see [AI Framework Integrations](#4).

Sources: [zep-eval-harness/README.md:1-43]()

## Architecture Overview

The evaluation harness follows a two-phase architecture: ingestion and evaluation. Data flows from JSON test files through Zep Cloud's knowledge graph and back out as evaluated results.

### System Flow Diagram

```mermaid
graph TB
    subgraph "Phase 1: Ingestion (zep_ingest.py)"
        users["data/users.json"]
        conversations["data/conversations/*.json"]
        telemetry["data/telemetry/*.json"]
        
        ingest["zep_ingest.py"]
        users --> ingest
        conversations --> ingest
        telemetry --> ingest
        
        ingest --> create_user["create_user()"]
        ingest --> add_conversations["add_conversations_to_zep()"]
        ingest --> add_telemetry["add_telemetry_to_zep()"]
    end
    
    subgraph "Zep Cloud"
        user_service["User Service"]
        thread_service["Thread Service"]
        graph_service["Graph Service"]
        kg["Knowledge Graph Processing"]
        
        create_user --> user_service
        add_conversations --> thread_service
        add_telemetry --> graph_service
        
        thread_service --> kg
        graph_service --> kg
    end
    
    subgraph "Phase 2: Evaluation (zep_evaluate.py)"
        test_cases["data/test_cases/*_tests.json"]
        manifest["runs/{number}_{timestamp}/manifest.json"]
        
        evaluate["zep_evaluate.py"]
        test_cases --> evaluate
        manifest --> evaluate
        
        evaluate --> search["perform_graph_search()"]
        search --> kg
        kg --> search
        
        evaluate --> completeness["evaluate_context_completeness()"]
        evaluate --> generate["generate_ai_response()"]
        evaluate --> grade["grade_ai_response()"]
    end
    
    subgraph "OpenAI"
        response_model["gpt-5-mini"]
        judge_model["gpt-4.1"]
        
        generate --> response_model
        completeness --> judge_model
        grade --> judge_model
    end
    
    results["runs/{number}_{timestamp}/evaluation_results_{timestamp}.json"]
    evaluate --> results
```

Sources: [zep-eval-harness/README.md:45-56](), [zep-eval-harness/zep_ingest.py:1-449](), [zep-eval-harness/zep_evaluate.py:1-1017]()

## Ingestion Pipeline

The ingestion pipeline loads test data into Zep Cloud using `zep_ingest.py`. It creates users, adds conversation threads, and optionally ingests telemetry data.

### Core Ingestion Functions

```mermaid
graph LR
    main["main()"]
    
    main --> load_user_definitions["load_user_definitions()"]
    load_user_definitions --> users_json["data/users.json"]
    
    main --> create_user["create_user()"]
    create_user --> set_custom_ontology["set_custom_ontology()"]
    create_user --> zep_user_add["zep_client.user.add()"]
    
    main --> load_conversations_for_user["load_conversations_for_user()"]
    load_conversations_for_user --> conv_files["data/conversations/{user_id}_*.json"]
    
    main --> load_telemetry_for_user["load_telemetry_for_user()"]
    load_telemetry_for_user --> telem_files["data/telemetry/{user_id}_*.json"]
    
    main --> add_conversations_to_zep["add_conversations_to_zep()"]
    add_conversations_to_zep --> thread_create["zep_client.thread.create()"]
    add_conversations_to_zep --> add_messages["zep_client.thread.add_messages()"]
    
    main --> add_telemetry_to_zep["add_telemetry_to_zep()"]
    add_telemetry_to_zep --> graph_add_batch["zep_client.graph.add_batch()"]
    
    main --> write_run_manifest["write_run_manifest()"]
    write_run_manifest --> manifest_file["runs/{number}_{timestamp}/manifest.json"]
```

Sources: [zep-eval-harness/zep_ingest.py:312-431]()

### User Creation with Idempotency

The `create_user()` function adds a random suffix to each user ID to enable repeated ingestion runs without conflicts. This allows testing the same data multiple times with different configurations.

```python
# User ID transformation in create_user()
base_user_id = "zep_eval_test_user_001"
random_suffix = uuid.uuid4().hex[:8]  # 8-character random suffix
user_id = f"{base_user_id}_{random_suffix}"  # "zep_eval_test_user_001_a7390b47"
```

| Parameter | Purpose |
|-----------|---------|
| `user_definition` | User data from `data/users.json` |
| `disable_default_ontology` | When True, suppresses Zep's default ontology and applies custom ontology |
| Returns | Tuple of `(actual_user_id, base_user_id, random_suffix)` |

Sources: [zep-eval-harness/zep_ingest.py:41-88](), [zep-eval-harness/README.md:86-109]()

### Conversation Ingestion

Conversations are added as separate threads using batch processing. The `add_conversations_to_zep()` function processes messages in batches of 30 to avoid API rate limits.

```mermaid
graph TD
    add_conv["add_conversations_to_zep()"]
    
    add_conv --> iterate["For each conversation"]
    iterate --> create["thread.create(thread_id=conv_id_suffix)"]
    
    create --> convert["Convert to Message objects"]
    convert --> batch_loop["For each batch of 30 messages"]
    
    batch_loop --> add_batch["thread.add_messages(thread_id, messages)"]
    add_batch --> batch_loop
```

The function does not wait for graph processing to complete, allowing the ingestion script to finish quickly. Graph processing happens asynchronously on the Zep Cloud side.

Sources: [zep-eval-harness/zep_ingest.py:133-197](), [zep-eval-harness/README.md:318-319]()

### Telemetry Ingestion

Telemetry data (structured JSON data beyond conversations) is ingested using `graph.add_batch()`. This is suitable for static data like user preferences, activity logs, or business data.

```mermaid
graph LR
    add_telem["add_telemetry_to_zep()"]
    
    add_telem --> prep["Convert to EpisodeData objects"]
    prep --> batch["Batch in groups of 20"]
    batch --> add["graph.add_batch(episodes, user_id)"]
```

Sources: [zep-eval-harness/zep_ingest.py:199-244](), [zep-eval-harness/README.md:157-161]()

### Run Manifest

Each ingestion creates a numbered run directory with a manifest tracking all created resources. The manifest enables the evaluation script to locate the correct user IDs and thread IDs.

**Manifest Structure:**

```json
{
  "run_number": 1,
  "timestamp": "2025-11-03T09:23:45.123456",
  "ontology": {
    "type": "default_zep",
    "default_ontology_disabled": false
  },
  "users": [
    {
      "base_user_id": "zep_eval_test_user_001",
      "zep_user_id": "zep_eval_test_user_001_a7390b47",
      "first_name": "John",
      "last_name": "Doe",
      "thread_ids": ["conv_001_a7390b47"],
      "num_conversations": 1,
      "num_telemetry_files": 0
    }
  ]
}
```

Sources: [zep-eval-harness/zep_ingest.py:246-310](), [zep-eval-harness/README.md:66-109]()

## Evaluation Pipeline

The evaluation pipeline runs test cases against the ingested data using `zep_evaluate.py`. It measures both context retrieval quality (primary metric) and answer accuracy (secondary metric).

### Evaluation Pipeline Flow

```mermaid
graph TB
    main["evaluate_all_questions()"]
    
    main --> load_manifest["load_run_manifest()"]
    load_manifest --> manifest["runs/{number}_{timestamp}/manifest.json"]
    
    main --> load_tests["load_all_test_cases()"]
    load_tests --> test_files["data/test_cases/*_tests.json"]
    
    main --> process["process_single_query()"]
    
    subgraph "Query Processing Pipeline"
        process --> step1["1. perform_graph_search()"]
        step1 --> construct["construct_context_block()"]
        
        construct --> parallel["Parallel Execution"]
        
        parallel --> step2["2. evaluate_context_completeness()"]
        parallel --> step3["3. generate_ai_response()"]
        
        step3 --> step4["4. grade_ai_response()"]
    end
    
    process --> aggregate["calculate_aggregate_statistics()"]
    aggregate --> save["save_results()"]
    save --> results["evaluation_results_{timestamp}.json"]
```

Sources: [zep-eval-harness/zep_evaluate.py:683-748](), [zep-eval-harness/README.md:58-64]()

### Graph Search

The `perform_graph_search()` function queries Zep's knowledge graph across nodes (entities) and edges (facts). It uses the cross-encoder reranker by default for maximum accuracy.

**Search Configuration:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `FACTS_LIMIT` | 20 | Number of facts (edges) to return |
| `ENTITIES_LIMIT` | 10 | Number of entities (nodes) to return |
| `EPISODES_LIMIT` | 0 | Number of episodes to return (disabled by default) |

```mermaid
graph LR
    search["perform_graph_search()"]
    
    search --> nodes_task["graph.search(scope='nodes')"]
    search --> edges_task["graph.search(scope='edges')"]
    search --> episodes_task["graph.search(scope='episodes')"]
    
    nodes_task --> gather["asyncio.gather()"]
    edges_task --> gather
    episodes_task --> gather
    
    gather --> result["Returns {episodes, nodes, edges}"]
```

Sources: [zep-eval-harness/zep_evaluate.py:161-216](), [zep-eval-harness/zep_evaluate.py:21-24]()

### Context Block Construction

The `construct_context_block()` function formats graph search results into a structured context string for LLM consumption. It includes temporal validity information, entity labels, and attributes.

**Context Block Structure:**

```
FACTS and ENTITIES represent relevant context to the current conversation.

# These are the most relevant facts
# Facts ending in "present" are currently valid
# Facts with a past end date are NO LONGER VALID.
<FACTS>
{fact text} (Date range: {valid_at} - {invalid_at})
  Labels: {labels}
  Attributes:
    {attr_name}: {attr_value}

</FACTS>

# These are the most relevant entities (people, locations, organizations, items, and more).
<ENTITIES>
Name: {node.name}
Labels: {filtered_labels}
Attributes:
  {attr_name}: {attr_value}
Summary: {node.summary}

</ENTITIES>
```

Sources: [zep-eval-harness/zep_evaluate.py:218-336](), [zep-eval-harness/README.md:211-213]()

### Pydantic Models for LLM Output

The evaluation pipeline uses Pydantic models to enforce structured output from OpenAI's API.

```mermaid
graph TD
    subgraph "CompletenessGrade Model"
        cg_class["CompletenessGrade"]
        cg_completeness["completeness: str"]
        cg_reasoning["reasoning: str"]
        cg_missing["missing_elements: List[str]"]
        cg_present["present_elements: List[str]"]
        
        cg_class --> cg_completeness
        cg_class --> cg_reasoning
        cg_class --> cg_missing
        cg_class --> cg_present
    end
    
    subgraph "Grade Model"
        g_class["Grade"]
        g_correct["correct: bool"]
        g_reasoning["reasoning: str"]
        
        g_class --> g_correct
        g_class --> g_reasoning
    end
```

Sources: [zep-eval-harness/zep_evaluate.py:36-59]()

### Context Completeness Evaluation (Primary Metric)

The `evaluate_context_completeness()` function assesses whether the retrieved context contains sufficient information to answer the question, independent of whether the AI generates a correct answer.

**Completeness Grades:**

| Grade | Meaning |
|-------|---------|
| `COMPLETE` | All necessary information present in context |
| `PARTIAL` | Some relevant information, but incomplete |
| `INSUFFICIENT` | Missing critical information |

This function uses the judge model (`gpt-4.1`) to evaluate the context, comparing it against what the golden answer requires.

Sources: [zep-eval-harness/zep_evaluate.py:481-572](), [zep-eval-harness/README.md:236-243]()

### Response Generation

The `generate_ai_response()` function uses the retrieved context to generate an answer to the user's question. It uses the response model (`gpt-5-mini`) with medium reasoning effort if available.

```mermaid
graph LR
    generate["generate_ai_response()"]
    
    generate --> system["System prompt with context"]
    system --> create["responses.create(model=gpt-5-mini)"]
    create --> extract["extract_assistant_answer()"]
    
    extract --> result["Returns (answer, prompt_tokens)"]
```

Sources: [zep-eval-harness/zep_evaluate.py:352-394](), [zep-eval-harness/zep_evaluate.py:26-28]()

### Answer Grading (Secondary Metric)

The `grade_ai_response()` function evaluates whether the AI's generated answer matches the golden answer using an LLM judge. This is the secondary metric because it depends on both retrieval quality and generation quality.

**Grading Criteria:**
- Answer must contain ALL essential information from golden answer
- Exact wording not required, but critical details must be present
- Specific names/locations cannot be replaced with generic terms
- Conversational filler is acceptable if key information is preserved

Sources: [zep-eval-harness/zep_evaluate.py:401-474](), [zep-eval-harness/README.md:244-248]()

### Query Processing Pipeline

The `process_single_query()` function orchestrates the complete evaluation pipeline for a single test case, executing context evaluation and response generation in parallel for efficiency.

```mermaid
sequenceDiagram
    participant process_single_query
    participant perform_graph_search
    participant evaluate_context_completeness
    participant generate_ai_response
    participant grade_ai_response
    
    process_single_query->>perform_graph_search: Search query
    perform_graph_search-->>process_single_query: context
    
    par Parallel Execution
        process_single_query->>evaluate_context_completeness: Evaluate context
        process_single_query->>generate_ai_response: Generate answer
    end
    
    evaluate_context_completeness-->>process_single_query: completeness_grade
    generate_ai_response-->>process_single_query: ai_answer
    
    process_single_query->>grade_ai_response: Grade answer
    grade_ai_response-->>process_single_query: answer_grade
    
    process_single_query-->>process_single_query: Return results
```

Sources: [zep-eval-harness/zep_evaluate.py:579-676]()

## Data Structure

The evaluation harness uses a convention-based file structure to discover and load test data automatically.

### File Organization

```
zep-eval-harness/
├── data/
│   ├── users.json                              # User definitions
│   ├── conversations/                          # Conversation history
│   │   ├── {user_id}_{conversation_id}.json
│   │   └── ...
│   ├── telemetry/                              # Optional structured data
│   │   ├── {user_id}_{data_type}.json
│   │   └── ...
│   └── test_cases/                             # Test questions and answers
│       ├── {user_id}_tests.json
│       └── ...
└── runs/                                       # Ingestion run outputs
    └── {number}_{timestamp}/
        ├── manifest.json
        └── evaluation_results_{timestamp}.json
```

Sources: [zep-eval-harness/README.md:113-195]()

### Users Schema

The `data/users.json` file defines user profiles with metadata.

```json
[
  {
    "user_id": "zep_eval_test_user_001",
    "first_name": "John",
    "last_name": "Doe",
    "email": "john.doe@example.com",
    "metadata": {
      "occupation": "Software Engineer",
      "company": "TechCorp Solutions",
      "date_of_birth": "1985-06-15"
    }
  }
]
```

Sources: [zep-eval-harness/README.md:117-136]()

### Conversation Schema

Conversation files in `data/conversations/` follow the pattern `{user_id}_{conversation_id}.json`.

```json
{
  "conversation_id": "conv_001",
  "user_id": "zep_eval_test_user_001",
  "messages": [
    {
      "role": "user",
      "content": "message content",
      "timestamp": "2024-03-15T10:30:00Z"
    },
    {
      "role": "assistant",
      "content": "response content",
      "timestamp": "2024-03-15T10:30:15Z"
    }
  ]
}
```

Sources: [zep-eval-harness/README.md:139-154](), [zep-eval-harness/data/conversations/zep_eval_test_user_001_conv_001.json:1-42]()

### Test Cases Schema

Test case files in `data/test_cases/` follow the pattern `{user_id}_tests.json`.

```json
{
  "user_id": "zep_eval_test_user_001",
  "test_cases": [
    {
      "id": "test_001_dog_name",
      "category": "basic_facts",
      "query": "What is my dog's name?",
      "golden_answer": "Your dog's name is Max.",
      "requires_telemetry": false
    }
  ]
}
```

Sources: [zep-eval-harness/README.md:163-180](), [zep-eval-harness/data/test_cases/zep_eval_test_user_001_tests.json:1-34]()

### Telemetry Schema

Telemetry files in `data/telemetry/` follow the pattern `{user_id}_{data_type}.json` and can contain any structured JSON data with a `user_id` field.

Sources: [zep-eval-harness/README.md:157-162]()

## Run Management

The evaluation harness uses numbered runs to track ingestion and evaluation history. Each run is stored in a timestamped directory.

### Run Directory Structure

```
runs/
├── 1_20251103T092345/
│   ├── manifest.json
│   └── evaluation_results_20251103T093012.json
├── 2_20251103T143012/
│   ├── manifest.json
│   └── evaluation_results_20251103T144523.json
```

Sources: [zep-eval-harness/README.md:74-84]()

### Run Number Generation

The `get_next_run_number()` function scans the `runs/` directory to determine the next sequential run number.

```mermaid
graph TD
    get_next["get_next_run_number()"]
    
    get_next --> glob["glob.glob('runs/*')"]
    glob --> filter["Filter directories only"]
    filter --> extract["Extract run numbers from directory names"]
    extract --> max["max(run_numbers) + 1"]
    
    max --> return["Return next run number"]
```

Sources: [zep-eval-harness/zep_ingest.py:246-272]()

### Loading Run Manifests

The `load_run_manifest()` function retrieves manifest data for evaluation. If no run number is specified, it loads the latest run.

```mermaid
graph TD
    load["load_run_manifest(run_number?)"]
    
    load --> check{"run_number provided?"}
    check -->|No| latest["get_latest_run()"]
    check -->|Yes| pattern["glob(runs/{number}_*)"]
    
    latest --> dir["Find latest run directory"]
    pattern --> dir
    
    dir --> read["Read manifest.json"]
    read --> return["Return (manifest, run_dir)"]
```

Sources: [zep-eval-harness/zep_evaluate.py:66-127]()

## Metrics and Output

The evaluation harness tracks multiple metrics and generates comprehensive results files.

### Primary Metric: Context Completeness

Context completeness measures Zep's retrieval quality independent of AI generation. It assesses whether the retrieved context contains sufficient information to answer the question.

**Distribution Tracking:**

```json
{
  "completeness": {
    "complete": 35,
    "partial": 3,
    "insufficient": 2,
    "complete_rate": 87.5,
    "partial_rate": 7.5,
    "insufficient_rate": 5.0
  }
}
```

Sources: [zep-eval-harness/README.md:236-243]()

### Secondary Metric: Answer Accuracy

Answer accuracy measures whether the AI generates correct answers given the retrieved context. This depends on both retrieval and generation quality.

```json
{
  "accuracy": {
    "correct": 32,
    "incorrect": 8,
    "accuracy_rate": 80.0
  }
}
```

Sources: [zep-eval-harness/README.md:244-248]()

### Correlation Analysis

The `calculate_aggregate_statistics()` function analyzes how context completeness correlates with answer accuracy, helping identify whether issues stem from retrieval or generation.

```json
{
  "correlation": {
    "complete_and_correct": 30,
    "complete_but_wrong": 5,
    "complete_total": 35,
    "accuracy_when_complete": 85.7
  }
}
```

If `accuracy_when_complete` is significantly lower than `complete_rate`, generation (not retrieval) is the bottleneck.

Sources: [zep-eval-harness/zep_evaluate.py:755-925](), [zep-eval-harness/README.md:249-250]()

### Performance Metrics

The harness tracks timing for each pipeline stage to identify performance bottlenecks.

| Metric | Description |
|--------|-------------|
| `search_duration_ms` | Time for graph search |
| `completeness_duration_ms` | Time for context evaluation |
| `response_duration_ms` | Time for answer generation |
| `grading_duration_ms` | Time for answer grading |
| `total_duration_ms` | End-to-end pipeline time |

The output includes median and standard deviation for all timing metrics across all test cases.

Sources: [zep-eval-harness/zep_evaluate.py:835-858]()

### Token Usage

Token consumption is tracked for response generation to monitor API costs.

```json
{
  "tokens": {
    "prompt_median": 850,
    "prompt_stdev": 120,
    "total_prompt": 34000
  }
}
```

Sources: [zep-eval-harness/zep_evaluate.py:860-869]()

### Output File Structure

The `save_results()` function generates a comprehensive JSON file with aggregate statistics, per-user breakdowns, and detailed results for each test case.

```json
{
  "evaluation_timestamp": "20251106T213303",
  "run_number": 1,
  "search_configuration": {
    "facts_limit": 20,
    "entities_limit": 10,
    "episodes_limit": 0
  },
  "model_configuration": {
    "response_model": "gpt-5-mini",
    "judge_model": "gpt-4.1"
  },
  "aggregate_scores": { /* ... */ },
  "user_scores": { /* ... */ },
  "detailed_results": { /* ... */ }
}
```

Sources: [zep-eval-harness/zep_evaluate.py:927-965](), [zep-eval-harness/README.md:254-309]()

## Configuration

The evaluation harness exposes several configuration constants for tuning search parameters and model selection.

### Search Configuration

Configuration constants at the top of `zep_evaluate.py`:

```python
# Search configuration
FACTS_LIMIT = 20  # Number of facts (edges) to return
ENTITIES_LIMIT = 10  # Number of entities (nodes) to return
EPISODES_LIMIT = 0  # Number of episodes to return (when enabled)
```

Sources: [zep-eval-harness/zep_evaluate.py:21-24](), [zep-eval-harness/README.md:197-208]()

### Model Configuration

```python
# LLM Model configuration
LLM_RESPONSE_MODEL = "gpt-5-mini"  # Model used for generating responses
LLM_JUDGE_MODEL = "gpt-4.1"  # Model used for grading responses
```

The response model should be optimized for quality and speed, while the judge model prioritizes accuracy for fair evaluation.

Sources: [zep-eval-harness/zep_evaluate.py:26-28]()

### Reranker Options

The `perform_graph_search()` function uses `cross_encoder` by default, but supports other rerankers:

| Reranker | Characteristics |
|----------|-----------------|
| `cross_encoder` | Best accuracy, slower (default) |
| `rrf` | Reciprocal Rank Fusion, balanced |
| `mmr` | Maximal Marginal Relevance, diversity-focused |

To change rerankers, modify the `reranker` parameter in [zep-eval-harness/zep_evaluate.py:185]() and [zep-eval-harness/zep_evaluate.py:193]().

Sources: [zep-eval-harness/README.md:197-209]()

### Custom Ontology Support

The ingestion script supports custom ontologies via the `--custom-ontology` flag. When enabled, it disables Zep's default ontology and applies custom entity and edge types defined in `ontology.py`.

```bash
uv run zep_ingest.py --custom-ontology
```

The `set_custom_ontology()` function must be implemented in `ontology.py` with `ENTITY_TYPES` and `EDGE_TYPES` lists.

Sources: [zep-eval-harness/zep_ingest.py:14-22](), [zep-eval-harness/zep_ingest.py:76-86](), [zep-eval-harness/README.md:224-232]()

### Environment Variables

Required environment variables in `.env`:

```bash
# Zep Cloud API Key
ZEP_API_KEY=your_zep_api_key_here

# OpenAI API Key
OPENAI_API_KEY=your_openai_api_key_here
```

Sources: [zep-eval-harness/.env.example:1-8]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This document provides comprehensive guidance for developers contributing to Zep integrations and working with the core platform. It covers the development environment setup, CI/CD pipeline architecture, testing strategies, and release processes for the modular integration packages.

For general project structure information, see [Project Structure](#6). For specific integration documentation, see [AI Framework Integrations](#3). For contributing workflow basics, see [Contributing](#5.1).

## Development Environment Overview

Zep uses a modular development approach with separate integration packages for different AI frameworks. The codebase is organized as a UV workspace with independent packages that can be developed, tested, and released separately.

### Development Workflow Architecture

```mermaid
flowchart TD
    subgraph "Local Development"
        Fork["Fork Repository"]
        Clone["Clone Fork Locally"]
        Branch["Create Feature Branch"]
        Code["Implement Changes"]
        LocalTest["Run Local Tests"]
    end
    
    subgraph "Package Structure"
        Workspace["UV Workspace Root"]
        IntegrationDir["integrations/python/"]
        ZepAutogen["zep_autogen/"]
        ZepCrewai["zep_crewai/"]
        ZepLivekit["zep_livekit/"]
        
        Workspace --> IntegrationDir
        IntegrationDir --> ZepAutogen
        IntegrationDir --> ZepCrewai
        IntegrationDir --> ZepLivekit
    end
    
    subgraph "Testing Pipeline"
        PathsFilter["dorny/paths-filter"]
        DetectChanges["detect-changes job"]
        TestMatrix["Matrix: python 3.10-3.13"]
        TestIntegration["test-integration action"]
    end
    
    subgraph "Release Pipeline"
        ReleasePublished["Release Published Event"]
        WorkflowDispatch["workflow_dispatch"]
        DetectPackage["detect-package job"]
        BuildJob["build job"]
        PublishJob["publish job"]
    end
    
    Fork --> Clone
    Clone --> Branch
    Branch --> Code
    Code --> LocalTest
    LocalTest --> PathsFilter
    
    PathsFilter --> DetectChanges
    DetectChanges --> TestMatrix
    TestMatrix --> TestIntegration
    
    ReleasePublished --> DetectPackage
    WorkflowDispatch --> DetectPackage
    DetectPackage --> BuildJob
    BuildJob --> PublishJob
```

Sources: [.github/workflows/test-integrations.yml:1-44](), [.github/workflows/release-integrations.yml:1-106](), [integrations/README.md:22-38]()

## Package Development Structure

Each integration package follows a standardized structure that enables consistent development and automated processing. The structure is designed to support independent development while maintaining integration consistency.

### Package Organization Pattern

```mermaid
graph TD
    subgraph "Package Root: integrations/python/zep_{framework}/"
        SrcDir["src/zep_{framework}/"]
        TestsDir["tests/"]
        ExamplesDir["examples/"]
        PyProject["pyproject.toml"]
        ReadMe["README.md"]
        ChangeLog["CHANGELOG.md"]
    end
    
    subgraph "Source Structure"
        InitPy["__init__.py"]
        MemoryPy["memory.py"]
        ExceptionsPy["exceptions.py"]
        ToolsPy["tools.py"]
        
        SrcDir --> InitPy
        SrcDir --> MemoryPy
        SrcDir --> ExceptionsPy
        SrcDir --> ToolsPy
    end
    
    subgraph "Development Commands"
        UvSync["uv sync --extra dev"]
        UvRunPytest["uv run pytest"]
        UvBuild["uv build"]
        UvRunRuff["uv run ruff check ."]
        UvRunMypy["uv run mypy src/"]
    end
    
    PyProject -.->|configures| UvSync
    TestsDir -.->|target| UvRunPytest
    SrcDir -.->|target| UvRunRuff
    SrcDir -.->|target| UvRunMypy
```

Sources: [integrations/README.md:24-38](), [integrations/README.md:44-58](), [.github/actions/test-integration/action.yml:25-45]()

## CI/CD Pipeline Architecture

The CI/CD system automatically detects changes to integration packages and runs comprehensive testing across multiple Python versions. The pipeline uses path-based filtering to optimize build times and supports both automatic and manual release workflows.

### Test Integration Pipeline

```mermaid
flowchart LR
    subgraph "Trigger Events"
        PullRequest["pull_request"]
        PushMain["push to main"]
        PathFilter["paths: integrations/python/**"]
    end
    
    subgraph "Change Detection"
        DornyPathsFilter["dorny/paths-filter@v3"]
        FilterConfig["filters:\n- autogen: zep_autogen/**\n- crewai: zep_crewai/**"]
        OutputChanges["outputs.packages"]
    end
    
    subgraph "Test Matrix Execution"
        MatrixPackage["matrix.package"]
        MatrixPython["matrix.python-version:\n3.10, 3.11, 3.12, 3.13"]
        TestAction["test-integration action"]
    end
    
    subgraph "Test Action Steps"
        SetupUv["astral-sh/setup-uv@v3"]
        UvPythonInstall["uv python install"]
        UvSync["uv sync --extra dev"]
        RuffCheck["uv run ruff check ."]
        RuffFormat["uv run ruff format --check ."]
        MypyCheck["uv run mypy src/"]
        PytestRun["uv run pytest tests/"]
        CovReport["--cov-report=xml"]
        CodecovUpload["codecov/codecov-action@v4"]
    end
    
    PullRequest --> PathFilter
    PushMain --> PathFilter
    PathFilter --> DornyPathsFilter
    DornyPathsFilter --> FilterConfig
    FilterConfig --> OutputChanges
    OutputChanges --> MatrixPackage
    MatrixPackage --> MatrixPython
    MatrixPython --> TestAction
    TestAction --> SetupUv
    SetupUv --> UvPythonInstall
    UvPythonInstall --> UvSync
    UvSync --> RuffCheck
    RuffCheck --> RuffFormat
    RuffFormat --> MypyCheck
    MypyCheck --> PytestRun
    PytestRun --> CovReport
    CovReport --> CodecovUpload
```

Sources: [.github/workflows/test-integrations.yml:1-44](), [.github/actions/test-integration/action.yml:1-53]()

### Release Pipeline Architecture

The release system supports both automated releases triggered by GitHub release tags and manual releases via workflow dispatch. The pipeline includes package detection, comprehensive testing, building, and publishing to PyPI.

```mermaid
flowchart TD
    subgraph "Release Triggers"
        ReleaseEvent["release: types [published]"]
        WorkflowDispatch["workflow_dispatch:\npackage: [autogen, crewai, livekit]"]
        TagPattern["Tag Pattern: zep-{package}-v*"]
    end
    
    subgraph "Package Detection Logic"
        DetectJob["detect-package job"]
        ExtractTag["BASH_REMATCH[1] from tag"]
        InputPackage["github.event.inputs.package"]
        OutputPackage["outputs.package"]
    end
    
    subgraph "Test Job"
        TestJob["test job"]
        PythonMatrix["strategy.matrix:\npython-version: [3.10-3.13]"]
        TestIntegrationCall["uses: test-integration action"]
        PackageExists["Check: zep_{package} directory"]
    end
    
    subgraph "Build Job"
        BuildJob["build job"]
        SetupUv["astral-sh/setup-uv@v3"]
        UvBuild["uv build"]
        UploadArtifacts["upload-artifact@v4:\nname: {package}-dist"]
        WorkingDir["working-directory:\nintegrations/python/zep_{package}"]
    end
    
    subgraph "Publish Job"
        PublishJob["publish job"]
        Environment["environment: release"]
        IdTokenWrite["permissions: id-token: write"]
        DownloadArtifacts["download-artifact@v4"]
        PyPIPublish["pypa/gh-action-pypi-publish@release/v1"]
        TrustedPublishing["Trusted Publishing to PyPI"]
    end
    
    ReleaseEvent --> TagPattern
    WorkflowDispatch --> InputPackage
    TagPattern --> ExtractTag
    ExtractTag --> DetectJob
    InputPackage --> DetectJob
    DetectJob --> OutputPackage
    OutputPackage --> TestJob
    TestJob --> PackageExists
    PackageExists --> TestIntegrationCall
    TestIntegrationCall --> BuildJob
    BuildJob --> WorkingDir
    WorkingDir --> UvBuild
    UvBuild --> UploadArtifacts
    UploadArtifacts --> PublishJob
    PublishJob --> IdTokenWrite
    IdTokenWrite --> DownloadArtifacts
    DownloadArtifacts --> PyPIPublish
    PyPIPublish --> TrustedPublishing
```

Sources: [.github/workflows/release-integrations.yml:3-106]()

## Testing Strategy

The testing framework implements a multi-layered approach with linting, type checking, unit testing, and coverage reporting. Tests run across Python versions 3.10 through 3.13 to ensure compatibility.

### Testing Components

| Test Type | Tool | Command | Purpose |
|-----------|------|---------|---------|
| Code Formatting | `ruff` | `uv run ruff check .` | Style consistency |
| Format Validation | `ruff` | `uv run ruff format --check .` | Format compliance |
| Type Checking | `mypy` | `uv run mypy src/` | Static type validation |
| Unit Testing | `pytest` | `uv run pytest tests/ -v` | Functional correctness |
| Coverage | `pytest-cov` | `--cov=zep_{package} --cov-report=xml` | Test completeness |
| Coverage Upload | `codecov` | `codecov/codecov-action@v4` | Coverage tracking |

### Development Testing Workflow

For local development, developers can run the complete test suite using the same commands executed in CI:

```bash
# Navigate to package directory
cd integrations/python/zep_autogen

# Install development dependencies
uv sync --extra dev

# Run complete test suite
uv run ruff check .
uv run ruff format --check .
uv run mypy src/
uv run pytest tests/ -v --cov=zep_autogen --cov-report=xml
```

Sources: [.github/actions/test-integration/action.yml:30-45](), [integrations/README.md:44-58]()

## Package Release Process

The release system uses semantic versioning with package-specific tags and supports both automated and manual release workflows. Each package is released independently to PyPI using trusted publishing.

### Release Workflow States

```mermaid
stateDiagram-v2
    [*] --> Development
    Development --> TagCreated : Create release tag
    Development --> ManualTrigger : workflow_dispatch
    
    TagCreated --> PackageDetection : Extract from zep-{package}-v*
    ManualTrigger --> PackageDetection : Use input parameter
    
    PackageDetection --> TestExecution : Matrix across Python versions
    TestExecution --> TestPassed : All tests pass
    TestExecution --> TestFailed : Any test fails
    TestFailed --> [*]
    
    TestPassed --> BuildPackage : uv build
    BuildPackage --> UploadArtifacts : Store dist/
    UploadArtifacts --> PublishPyPI : Trusted publishing
    PublishPyPI --> [*]
    
    state TestExecution {
        [*] --> LintCheck
        LintCheck --> TypeCheck
        TypeCheck --> UnitTests
        UnitTests --> CoverageReport
        CoverageReport --> [*]
    }
```

### Release Tag Format

The release system expects tags following the pattern `zep-{package}-v{version}`, where:
- `{package}` corresponds to the integration name (`autogen`, `crewai`, `livekit`)  
- `{version}` follows semantic versioning (e.g., `1.0.0`, `1.2.3-beta1`)

Examples:
- `zep-autogen-v1.0.0` - AutoGen integration version 1.0.0
- `zep-crewai-v0.2.1` - CrewAI integration version 0.2.1
- `zep-livekit-v1.1.0-alpha` - LiveKit integration pre-release

Sources: [.github/workflows/release-integrations.yml:29-37](), [.github/workflows/release-integrations.yml:87-106]()

## Development Best Practices

### Code Quality Standards

All packages must maintain consistent code quality through automated tooling:

- **Linting**: Use `ruff` for code style enforcement
- **Formatting**: Maintain consistent formatting with `ruff format`
- **Type Safety**: Include type hints and validate with `mypy`
- **Testing**: Maintain high test coverage with comprehensive unit tests
- **Documentation**: Include README, examples, and inline documentation

### Package Independence

Each integration package operates independently with its own:
- Dependency management via `pyproject.toml`
- Testing configuration and test suite
- Release versioning and changelog
- Documentation and examples
- CI/CD pipeline execution

### Development Commands Reference

| Task | Command | Context |
|------|---------|---------|
| Install dev deps | `uv sync --extra dev` | Package root |
| Run tests | `uv run pytest` | Package root |
| Check linting | `uv run ruff check .` | Package root |
| Format code | `uv run ruff format .` | Package root |
| Type check | `uv run mypy src/` | Package root |
| Build package | `uv build` | Package root |
| Install locally | `uv pip install -e .` | Package root |

Sources: [integrations/README.md:44-58](), [.github/actions/test-integration/action.yml:25-45]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This document provides guidelines and instructions for contributing to the Zep project, including development environment setup, repository workflow, and submission processes. This covers the contributor workflow and development practices. For detailed information about the automated CI/CD pipeline for integration packages, see [Integration Package CI/CD](#5.2).

## Purpose and Scope

This guide covers the essential steps for contributing to Zep, from initial setup through pull request submission. It explains the repository structure, development workflow, and testing requirements for contributors working on Zep's core platform and AI framework integrations.

## Development Environment Setup

Zep uses a UV workspace structure to manage multiple integration packages. The repository is organized with separate packages for different AI framework integrations.

### Prerequisites

Before contributing, ensure you have the required development tools:

- Git for version control
- Python 3.10-3.13 (as defined in the test matrix)
- UV for Python package management and workspace handling

### Initial Repository Setup

Follow the standard fork-and-clone workflow to set up your development environment:

```mermaid
graph TB
    UpstreamRepo["Upstream Repository<br/>github.com/getzep/zep"]
    ForkRepo["Forked Repository<br/>github.com/&lt;username&gt;/zep"]
    LocalClone["Local Clone<br/>Local development environment"]
    FeatureBranch["Feature Branch<br/>feature/your-feature-name"]
    
    UpstreamRepo -->|"Fork"| ForkRepo
    ForkRepo -->|"git clone"| LocalClone
    LocalClone -->|"git checkout -b"| FeatureBranch
    
    LocalClone -.->|"git remote add upstream"| UpstreamRepo
```

**Repository Setup Workflow**

The basic setup process involves forking the repository, cloning your fork locally, and configuring upstream synchronization as outlined in [CONTRIBUTING.md:7-17]().

Sources: [CONTRIBUTING.md:7-17]()

## Repository Structure and Package Organization

Zep's codebase is organized as a UV workspace containing multiple integration packages. Each AI framework integration is maintained as a separate package with its own structure:

```mermaid
graph TB
    subgraph "UV Workspace Root"
        WorkspaceConfig["pyproject.toml<br/>Workspace configuration"]
        ContribGuide["CONTRIBUTING.md<br/>Contributor guidelines"]
    end
    
    subgraph "Integration Packages"
        subgraph "CrewAI Package"
            CrewAISrc["integrations/python/zep-crewai/<br/>src/zep_crewai/"]
            CrewAITests["integrations/python/zep-crewai/<br/>tests/"]
            CrewAIProject["integrations/python/zep-crewai/<br/>pyproject.toml"]
        end
        
        subgraph "AutoGen Package"
            AutoGenSrc["integrations/python/zep-autogen/<br/>src/zep_autogen/"]
            AutoGenTests["integrations/python/zep-autogen/<br/>tests/"]
            AutoGenProject["integrations/python/zep-autogen/<br/>pyproject.toml"]
        end
        
        subgraph "LiveKit Package"
            LiveKitSrc["integrations/python/zep-livekit/<br/>src/zep_livekit/"]
            LiveKitTests["integrations/python/zep-livekit/<br/>tests/"]
            LiveKitProject["integrations/python/zep-livekit/<br/>pyproject.toml"]
        end
    end
    
    WorkspaceConfig -.->|"manages"| CrewAIProject
    WorkspaceConfig -.->|"manages"| AutoGenProject  
    WorkspaceConfig -.->|"manages"| LiveKitProject
```

**Package Structure Organization**

Each integration package follows a consistent structure with source code in `src/zep_{framework}/`, test files in `tests/`, example implementations, and individual `pyproject.toml` configuration files.

Sources: Based on architectural diagrams showing integration package structure

## Contribution Workflow

The contribution process follows a standard GitHub workflow with automated testing and validation:

```mermaid
graph LR
    subgraph "Development Phase"
        FeatureBranch["Feature Branch<br/>feature/your-feature-name"]
        LocalDev["Local Development<br/>Code changes & testing"]
        CommitChanges["Commit Changes<br/>git commit -m 'message'"]
    end
    
    subgraph "Submission Phase" 
        PushFork["Push to Fork<br/>git push origin branch"]
        OpenPR["Open Pull Request<br/>GitHub UI"]
        AutomatedChecks["Automated Checks<br/>CI/CD pipeline"]
    end
    
    subgraph "Review Phase"
        CodeReview["Code Review<br/>Maintainer feedback"]
        UpdatesBranch["Updates in Branch<br/>Address feedback"]
        MergePR["Merge PR<br/>Integration complete"]
    end
    
    FeatureBranch --> LocalDev
    LocalDev --> CommitChanges
    CommitChanges --> PushFork
    PushFork --> OpenPR
    OpenPR --> AutomatedChecks
    AutomatedChecks --> CodeReview
    CodeReview --> UpdatesBranch
    UpdatesBranch --> CodeReview
    CodeReview --> MergePR
    
    UpdatesBranch -.->|"git push"| AutomatedChecks
```

**Pull Request Workflow**

### Branch Creation and Development

Create feature branches using descriptive names that indicate the scope of changes as specified in [CONTRIBUTING.md:19-23](). Use meaningful commit messages that clearly describe the changes made [CONTRIBUTING.md:27-32]().

### Pull Request Submission

Navigate to the upstream repository and open a pull request with a descriptive message explaining the changes [CONTRIBUTING.md:40](). The automated CI/CD pipeline will run checks on your submission.

### Review and Feedback Process

Maintainers review pull requests and provide feedback [CONTRIBUTING.md:44](). Make any requested changes in your feature branch and push updates - the pull request will update automatically [CONTRIBUTING.md:44]().

Sources: [CONTRIBUTING.md:19-44]()

## Testing and Validation

The project uses automated testing with multiple Python versions and comprehensive validation tools:

| Tool | Purpose | Python Versions |
|------|---------|-----------------|
| `ruff` | Code linting and formatting | 3.10-3.13 |
| `mypy` | Static type checking | 3.10-3.13 |
| `pytest` | Unit and integration testing | 3.10-3.13 |

### Change Detection and Testing

The CI/CD system uses `dorny/paths-filter` to detect changes in specific integration packages and runs targeted tests only for modified components. This ensures efficient testing while maintaining code quality across all integration packages.

### Integration Package Testing

Each integration package (`zep-crewai`, `zep-autogen`, `zep-livekit`) has its own test suite that validates:

- Memory implementation functionality
- Tool integration behavior
- Agent interaction patterns
- SDK compatibility

Sources: Based on architectural diagrams showing CI/CD testing matrix and integration packages

## Best Practices

### Code Quality Standards

- Follow the existing code style and formatting conventions
- Ensure all tests pass before submitting pull requests
- Add appropriate documentation for new features
- Include examples when adding new integration capabilities

### Communication Guidelines

Maintain respectful and constructive communication throughout the contribution process [CONTRIBUTING.md:48](). Ask questions when uncertain about implementation details or project requirements [CONTRIBUTING.md:49]().

### Issue Reporting

For bugs, feature requests, or general suggestions, open an issue in the GitHub repository [CONTRIBUTING.md:54]().

Sources: [CONTRIBUTING.md:48-54]()

---

# Page: Integration Package Development

# Integration Package Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/README.md](.github/workflows/README.md)
- [integrations/python/CLAUDE.md](integrations/python/CLAUDE.md)
- [integrations/python/zep_autogen/CHANGELOG.md](integrations/python/zep_autogen/CHANGELOG.md)
- [integrations/python/zep_autogen/Makefile](integrations/python/zep_autogen/Makefile)
- [pyproject.toml](pyproject.toml)

</details>



This document provides a comprehensive guide for building new Zep integration packages that connect AI frameworks (AutoGen, CrewAI, etc.) to Zep's memory services. It covers project structure, interface implementation patterns, testing requirements, and release workflows.

For information about contributing code changes to existing integrations, see [Contributing](#7.1). For details on the automated CI/CD workflows that test and publish packages, see [CI/CD Workflows](#7.3).

---

## Purpose and Scope

Integration packages enable AI frameworks to persist and retrieve memory through Zep Cloud. Each package implements the framework's native memory interface while translating operations to Zep's Thread API (conversation storage) and Graph API (knowledge storage). This document serves as a reference for building new integration packages following established patterns.

Sources: [integrations/python/CLAUDE.md:1-4]()

---

## Package Structure

### Standard Directory Layout

Each integration package follows a consistent structure within the `integrations/python/` directory:

```mermaid
graph TD
    ROOT["integrations/python/{framework}/"]
    
    SRC["src/zep_{framework}/"]
    INIT["__init__.py<br/>Package entry point"]
    MEMORY["memory.py<br/>Core integration class"]
    EXCEPT["exceptions.py<br/>Framework-specific errors"]
    
    TESTS["tests/"]
    TEST_BASIC["test_basic.py<br/>Test suite"]
    
    EXAMPLES["examples/"]
    EXAMPLE_FILE["{framework}_basic.py<br/>Working example"]
    
    CONFIG["pyproject.toml<br/>Package configuration"]
    README["README.md<br/>Documentation"]
    CHANGELOG["CHANGELOG.md<br/>Version history"]
    MAKEFILE["Makefile<br/>Development commands"]
    
    ROOT --> SRC
    ROOT --> TESTS
    ROOT --> EXAMPLES
    ROOT --> CONFIG
    ROOT --> README
    ROOT --> CHANGELOG
    ROOT --> MAKEFILE
    
    SRC --> INIT
    SRC --> MEMORY
    SRC --> EXCEPT
    
    TESTS --> TEST_BASIC
    EXAMPLES --> EXAMPLE_FILE
```

**Key Components:**

| Component | Purpose | Required |
|-----------|---------|----------|
| `src/zep_{framework}/__init__.py` | Package entry point, version export | Yes |
| `src/zep_{framework}/memory.py` | Core memory class implementing framework interface | Yes |
| `src/zep_{framework}/exceptions.py` | Framework-specific error types | Optional |
| `tests/test_basic.py` | Comprehensive test suite | Yes |
| `examples/{framework}_basic.py` | Working usage example | Yes |
| `pyproject.toml` | Package metadata and dependencies | Yes |
| `README.md` | Installation and usage documentation | Yes |
| `CHANGELOG.md` | Version history following Keep a Changelog format | Yes |
| `Makefile` | Development workflow commands | Yes |

Sources: [integrations/python/CLAUDE.md:5-23](), [.github/workflows/README.md:44-58]()

---

## Memory Interface Implementation

### Framework-Specific Interface

Each integration must implement the framework's native memory interface precisely. The implementation serves as a bridge between the framework's API and Zep's services.

```mermaid
graph LR
    subgraph "Framework Side"
        AGENT["AI Agent"]
        IFACE["Framework Memory Interface<br/>(e.g., autogen_core.memory.Memory)"]
    end
    
    subgraph "Integration Package"
        IMPL["ZepMemory Class<br/>Implements framework interface"]
        ROUTER["Storage Router<br/>Message vs Data routing"]
    end
    
    subgraph "Zep Side"
        THREAD["Thread API<br/>thread.add_messages()"]
        GRAPH["Graph API<br/>graph.add()"]
        CONTEXT["Context Retrieval<br/>thread.get_user_context()"]
    end
    
    AGENT --> IFACE
    IFACE --> IMPL
    IMPL --> ROUTER
    ROUTER -->|"Messages"| THREAD
    ROUTER -->|"Data/Facts"| GRAPH
    IMPL --> CONTEXT
```

**AutoGen Example:**

The `ZepMemory` class in `zep-autogen` implements `autogen_core.memory.Memory`:

```python
from autogen_core.memory import Memory, MemoryContent, MemoryQueryResult
from autogen_core import CancellationToken

class ZepMemory(Memory):
    async def add(self, content: MemoryContent, cancellation_token: CancellationToken | None = None) -> None:
        # Implementation
    
    async def query(self, query: str | MemoryContent, cancellation_token: CancellationToken | None = None, **kwargs) -> MemoryQueryResult:
        # Implementation
```

**Key Principles:**

1. **Exact Signature Matching**: Match the framework's interface signatures exactly, including parameter names, types, and defaults
2. **Type Hints**: Use comprehensive type annotations for all parameters and return values
3. **Error Handling**: Wrap Zep API errors in framework-appropriate exceptions
4. **Async Support**: Properly handle async operations and cancellation tokens

Sources: [integrations/python/CLAUDE.md:25-49]()

---

## Zep Integration Patterns

### Storage Strategy

The integration must route content to appropriate Zep services based on content type:

```mermaid
graph TD
    INPUT["MemoryContent<br/>from Framework"]
    
    CHECK_META{"Check metadata.type"}
    
    MESSAGE_PATH["Store as Thread Message"]
    DATA_PATH["Store as Graph Data"]
    
    THREAD_ADD["thread.add_messages()<br/>conversation history"]
    GRAPH_ADD["graph.add()<br/>structured facts"]
    
    INPUT --> CHECK_META
    CHECK_META -->|"type='message'"| MESSAGE_PATH
    CHECK_META -->|"type='data'"| DATA_PATH
    CHECK_META -->|"no type<br/>(default)"| DATA_PATH
    
    MESSAGE_PATH --> THREAD_ADD
    DATA_PATH --> GRAPH_ADD
```

**Implementation Pattern:**

```python
# Extract content type from metadata
metadata_copy = content.metadata.copy() if content.metadata else {}
content_type = metadata_copy.get("type", "data")

if content_type == "message":
    # Store in thread for conversation history
    await self._client.thread.add_messages(
        thread_id=self._thread_id,
        messages=[{"role": role, "content": text}]
    )
elif content_type == "data":
    # Store in graph for structured knowledge
    await self._client.graph.add(
        user_id=self._user_id,
        data=text
    )
```

Sources: [integrations/python/CLAUDE.md:50-77]()

### Context Retrieval

Query operations retrieve relevant context from both Thread and Graph APIs:

```mermaid
graph LR
    QUERY["Framework Query<br/>string or MemoryContent"]
    
    THREAD_CONTEXT["thread.get_user_context()<br/>conversation summaries"]
    GRAPH_SEARCH["graph.search()<br/>knowledge facts"]
    
    COMBINE["Combine Results"]
    RESULT["MemoryQueryResult<br/>formatted for framework"]
    
    QUERY --> THREAD_CONTEXT
    QUERY --> GRAPH_SEARCH
    THREAD_CONTEXT --> COMBINE
    GRAPH_SEARCH --> COMBINE
    COMBINE --> RESULT
```

**MIME Type Mapping:**

Different content types require appropriate data type conversion:

| Framework MIME Type | Zep Data Type |
|---------------------|---------------|
| `MemoryMimeType.TEXT` | `"text"` |
| `MemoryMimeType.MARKDOWN` | `"text"` |
| `MemoryMimeType.JSON` | `"json"` |

Sources: [integrations/python/CLAUDE.md:50-77]()

---

## Package Configuration

### pyproject.toml Structure

The `pyproject.toml` file defines package metadata, dependencies, and tooling configuration:

```mermaid
graph TD
    TOML["pyproject.toml"]
    
    PROJECT["[project]<br/>Metadata & Dependencies"]
    OPTIONAL["[project.optional-dependencies]<br/>dev dependencies"]
    
    MYPY["[tool.mypy]<br/>Type checking config"]
    RUFF["[tool.ruff]<br/>Linting config"]
    PYTEST["[tool.pytest]<br/>Test config"]
    
    TOML --> PROJECT
    TOML --> OPTIONAL
    TOML --> MYPY
    TOML --> RUFF
    TOML --> PYTEST
```

**Essential Configuration:**

```toml
[project]
name = "zep-{framework}"
version = "0.1.0"
description = "{Framework} integration for Zep"
requires-python = ">=3.10"
dependencies = [
    "zep-cloud>=3.0.0rc1",
    "{framework-specific-deps}",
    "typing-extensions>=4.0.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=7.0.0",
    "pytest-cov",
    "pytest-asyncio", 
    "ruff>=0.1.0",
    "mypy>=1.0.0",
]

[tool.mypy]
python_version = "3.10"
strict = true
warn_return_any = true
warn_unused_configs = true

[tool.ruff]
target-version = "py310"
line-length = 100
```

**Version Strategy:**

| Dependency Type | Strategy | Rationale |
|----------------|----------|-----------|
| Python | `>=3.10` | Broad compatibility with modern frameworks |
| Zep Cloud | `>=3.0.0rc1` | Pin to specific version for API stability |
| Framework | Framework's minimum | Match framework requirements |
| Dev Tools | Recent stable | Latest features for development |

Sources: [integrations/python/CLAUDE.md:78-109](), [integrations/python/zep_autogen/Makefile:1-72]()

---

## Testing Strategy

### Test Categories

Integration packages require three levels of testing:

```mermaid
graph TD
    subgraph "1. Structure Tests"
        IMPORT["Import Validation<br/>test_import_success()"]
        VERSION["Version Check<br/>test_version_attribute()"]
        STRUCTURE["Package Structure<br/>test_public_api()"]
    end
    
    subgraph "2. Mock Client Tests"
        INIT["Initialization<br/>test_memory_init()"]
        ADD["Add Operations<br/>test_add_with_mock()"]
        QUERY["Query Operations<br/>test_query_with_mock()"]
        ERROR["Error Handling<br/>test_error_cases()"]
    end
    
    subgraph "3. Integration Tests"
        REAL_CLIENT["Real Zep Client<br/>test_real_workflow()"]
        E2E["End-to-End<br/>test_e2e_scenario()"]
    end
    
    IMPORT --> INIT
    VERSION --> INIT
    STRUCTURE --> INIT
    
    INIT --> REAL_CLIENT
    ADD --> REAL_CLIENT
    QUERY --> REAL_CLIENT
    ERROR --> REAL_CLIENT
    
    REAL_CLIENT --> E2E
```

**1. Basic Import/Structure Tests:**

These tests verify package integrity without external dependencies:

- Package imports successfully
- Version attribute is accessible
- Public API is properly exposed
- No import-time side effects

**2. Mock Client Tests:**

Core functionality testing using mocked Zep client:

```python
@pytest.mark.asyncio
async def test_memory_method_with_mock(self):
    # Create mock Zep client
    mock_client = MagicMock(spec=AsyncZep)
    mock_client.thread = MagicMock()
    mock_client.thread.add_messages = AsyncMock()
    
    # Initialize memory with mock
    memory = ZepMemory(client=mock_client, user_id="test", thread_id="test")
    
    # Test method
    await memory.add(test_content)
    
    # Verify interactions
    mock_client.thread.add_messages.assert_called_once()
```

**3. Integration Tests (Optional):**

Real Zep API testing requiring API key:

```python
@pytest.mark.skipif(not os.getenv("ZEP_API_KEY"), reason="Requires Zep API key")
async def test_real_workflow():
    client = AsyncZep(api_key=os.getenv("ZEP_API_KEY"))
    memory = ZepMemory(client=client, user_id="test", thread_id="test")
    # Test with real API
```

**Coverage Requirements:**

- Overall coverage: >90%
- Critical paths: 100%
- Error handling: All branches covered

Sources: [integrations/python/CLAUDE.md:111-147]()

---

## Development Workflow

### Makefile Commands

Each integration includes a `Makefile` providing standardized development commands:

```mermaid
graph LR
    subgraph "Development Commands"
        INSTALL["make install<br/>Install dependencies"]
        FORMAT["make format<br/>ruff format"]
        LINT["make lint<br/>ruff check"]
        TYPE["make type-check<br/>mypy"]
        TEST["make test<br/>pytest"]
    end
    
    subgraph "Composite Workflows"
        PRE_COMMIT["make pre-commit<br/>lint-fix + format + checks"]
        CI["make ci<br/>Strict validation"]
        ALL["make all<br/>format + lint + type-check + test"]
    end
    
    INSTALL --> FORMAT
    FORMAT --> LINT
    LINT --> TYPE
    TYPE --> TEST
    
    TEST --> PRE_COMMIT
    TEST --> CI
    TEST --> ALL
```

**Command Reference:**

| Command | Purpose | Use Case |
|---------|---------|----------|
| `make install` | Install package and dev dependencies | Initial setup |
| `make format` | Auto-format code with ruff | Before commits |
| `make lint` | Check code style | PR validation |
| `make lint-fix` | Auto-fix linting issues | Development |
| `make type-check` | Run mypy type checking | Catch type errors |
| `make test` | Run pytest test suite | Verify functionality |
| `make test-cov` | Tests with coverage report | Coverage analysis |
| `make all` | Full workflow: format→lint→type→test | Pre-commit validation |
| `make pre-commit` | Auto-fix + all checks | Development workflow |
| `make ci` | Strict checks without auto-fix | CI/CD simulation |
| `make clean` | Remove build artifacts | Reset environment |
| `make build` | Build package distribution | Release preparation |

**Development Process:**

1. **Setup**: `make install` - Install dependencies using `uv sync --extra dev`
2. **Code**: Implement memory interface in `src/zep_{framework}/memory.py`
3. **Test**: `make test` - Verify functionality with pytest
4. **Check**: `make pre-commit` - Ensure code quality with auto-fixes
5. **Verify**: `make ci` - Final strict validation before PR

Sources: [integrations/python/zep_autogen/Makefile:1-72](), [integrations/python/CLAUDE.md:144-162]()

---

## Common Pitfalls and Solutions

### Interface Compliance

**Problem**: MyPy errors about interface signature mismatches

**Solution**: Inspect the framework's exact interface definition:

```python
import inspect
print(inspect.signature(FrameworkMemory.method))
```

Ensure parameter names, types, order, and defaults match exactly. Use `|` for union types and `None` defaults where the interface specifies optional parameters.

### Type Safety

**Problem**: Runtime type errors with framework enum types

**Solution**: Use type guards and safe conversions with fallbacks:

```python
if isinstance(content.mime_type, MemoryMimeType):
    data_type = mime_to_data_type.get(content.mime_type, "text")
else:
    data_type = "text"  # Safe fallback for unknown types
```

### Async Client Management

**Problem**: Client lifecycle management causing resource leaks

**Solution**: Do not close externally-provided clients:

```python
async def close(self) -> None:
    # The client was provided externally, caller manages its lifecycle
    pass
```

The integration receives the Zep client as a parameter and should not assume ownership of its lifecycle.

### Null Safety

**Problem**: Optional `thread_id` causing runtime errors when None

**Solution**: Guard all operations against None values:

```python
if not self._thread_id:
    return MemoryQueryResult(results=[])  # Return empty result
    
await self._client.thread.add_messages(thread_id=self._thread_id, ...)
```

Always check optional identifiers before making API calls.

Sources: [integrations/python/CLAUDE.md:163-200]()

---

## Documentation Requirements

### README.md Structure

Every integration package must include a comprehensive README:

```mermaid
graph TD
    README["README.md"]
    
    INSTALL["Installation Instructions<br/>pip install command"]
    QUICK["Quick Start Example<br/>Basic usage code"]
    CONFIG["Configuration Options<br/>API keys, parameters"]
    FEATURES["Features List<br/>Capabilities overview"]
    EXAMPLES["Usage Examples<br/>Common patterns"]
    TROUBLE["Troubleshooting<br/>Common issues"]
    LINKS["Links<br/>Full docs, repo, support"]
    
    README --> INSTALL
    README --> QUICK
    README --> CONFIG
    README --> FEATURES
    README --> EXAMPLES
    README --> TROUBLE
    README --> LINKS
```

**Required Sections:**

1. **Installation**: `pip install zep-{framework}` with any additional dependencies
2. **Quick Start**: Minimal working example showing basic usage
3. **Configuration**: API key setup, environment variables, initialization parameters
4. **Features**: List of supported capabilities (memory types, operations, etc.)
5. **Examples**: Common usage patterns with code snippets
6. **Troubleshooting**: Common issues and their solutions
7. **Links**: Documentation, repository, support channels

### Code Documentation

All public APIs must include comprehensive docstrings:

```python
async def add(self, content: MemoryContent, cancellation_token: CancellationToken | None = None) -> None:
    """
    Add content to Zep memory.
    
    Routes content to Thread API (for messages) or Graph API (for data/facts)
    based on the content's metadata.type field.
    
    Args:
        content: Memory content to store. Use metadata.type="message" for
                conversation messages, or "data" for structured facts.
        cancellation_token: Optional token for cancelling the operation.
        
    Raises:
        ZepMemoryError: If storage operation fails.
        
    Example:
        >>> memory = ZepMemory(client, user_id="user123", thread_id="thread456")
        >>> await memory.add(MemoryContent(text="...", metadata={"type": "message"}))
    """
```

**Documentation Standards:**

- Docstring format: Google style with Args/Returns/Raises sections
- Include usage examples in docstrings
- Document error conditions and exceptions
- Explain non-obvious behavior or design decisions
- Use type hints for all parameters and return values

Sources: [integrations/python/CLAUDE.md:228-242]()

---

## Release Process

### Version Management and Publishing

```mermaid
graph TD
    DEV["Development Complete"]
    VERSION["Update pyproject.toml version"]
    CHANGELOG["Update CHANGELOG.md"]
    
    TEST_LOCAL["Run make ci locally"]
    
    COMMIT["Commit version changes"]
    PUSH["Push to main branch"]
    
    RELEASE["Create GitHub Release"]
    TAG["Tag: zep-{framework}-v{version}"]
    
    WORKFLOW["release-integrations.yml triggered"]
    
    TEST_CI["Run full test suite"]
    BUILD["Build package with uv"]
    PUBLISH["Publish to PyPI<br/>Trusted Publishing"]
    
    USERS["Users: pip install zep-{framework}"]
    
    DEV --> VERSION
    VERSION --> CHANGELOG
    CHANGELOG --> TEST_LOCAL
    TEST_LOCAL --> COMMIT
    COMMIT --> PUSH
    PUSH --> RELEASE
    RELEASE --> TAG
    TAG --> WORKFLOW
    WORKFLOW --> TEST_CI
    TEST_CI -->|"Pass"| BUILD
    BUILD --> PUBLISH
    PUBLISH --> USERS
```

**Step-by-Step Process:**

1. **Version Bump**: Update `version` field in `pyproject.toml`
   ```toml
   [project]
   version = "0.2.0"  # Increment according to semver
   ```

2. **Update Changelog**: Document changes in `CHANGELOG.md` following Keep a Changelog format
   ```markdown
   ## [0.2.0] - 2024-02-15
   
   ### Added
   - New feature X
   
   ### Fixed
   - Bug Y
   ```

3. **Local Validation**: Run `make ci` to verify all checks pass locally

4. **Commit and Push**: Commit version changes to main branch
   ```bash
   git add pyproject.toml CHANGELOG.md
   git commit -m "Bump version to 0.2.0"
   git push origin main
   ```

5. **Create GitHub Release**: Create a new release with tag format `zep-{package}-v{version}`
   - Tag example: `zep-autogen-v0.2.0`
   - Title: "zep-autogen v0.2.0"
   - Description: Copy from CHANGELOG.md

6. **Automated Publishing**: GitHub Actions automatically:
   - Runs full test suite across Python 3.10-3.13
   - Builds the package
   - Publishes to PyPI using trusted publishing
   - Fails the release if any step fails

**Tag Format Requirements:**

The tag must follow the exact pattern `zep-{package}-v{version}` for the workflow to extract the package name correctly. Examples:

- ✅ `zep-autogen-v0.1.0`
- ✅ `zep-crewai-v1.2.3`
- ❌ `autogen-v0.1.0` (missing `zep-` prefix)
- ❌ `zep-autogen-0.1.0` (missing `v` before version)

**Manual Release Alternative:**

If needed, packages can be released manually via GitHub Actions:

1. Navigate to Actions tab → "Release Integration Packages"
2. Click "Run workflow"
3. Select package from dropdown
4. Package is tested and published if successful

Sources: [integrations/python/CLAUDE.md:243-249](), [.github/workflows/README.md:60-86]()

---

## Adding New Integration Packages

### Setup Checklist

When creating a new integration package, follow this workflow:

```mermaid
graph TD
    START["New Integration"]
    
    STRUCTURE["Create Package Structure<br/>integrations/python/{framework}/"]
    FILES["Create Required Files<br/>__init__.py, memory.py, tests/, etc."]
    
    IMPL["Implement Framework Interface<br/>Match exact signatures"]
    ZEP["Integrate with Zep APIs<br/>Thread + Graph routing"]
    
    TEST["Create Test Suite<br/>Mock + integration tests"]
    DOCS["Write Documentation<br/>README, docstrings"]
    
    WORKFLOW["Update Workflow Filters<br/>test-integrations.yml"]
    PYPI["Configure PyPI Trusted Publishing<br/>Add GitHub publisher"]
    
    RELEASE["Create Initial Release<br/>Tag: zep-{framework}-v0.1.0"]
    
    START --> STRUCTURE
    STRUCTURE --> FILES
    FILES --> IMPL
    IMPL --> ZEP
    ZEP --> TEST
    TEST --> DOCS
    DOCS --> WORKFLOW
    WORKFLOW --> PYPI
    PYPI --> RELEASE
```

**Detailed Steps:**

1. **Create Package Structure**
   ```bash
   mkdir -p integrations/python/{framework}/src/zep_{framework}
   mkdir -p integrations/python/{framework}/tests
   mkdir -p integrations/python/{framework}/examples
   ```

2. **Create Required Files**
   - Copy template from existing integration (e.g., `zep_autogen`)
   - Update package name throughout all files
   - Customize for framework-specific requirements

3. **Implement Framework Interface**
   - Import framework's memory interface
   - Create class inheriting from interface
   - Implement all required methods with exact signatures
   - Add comprehensive type hints

4. **Integrate with Zep APIs**
   - Initialize AsyncZep client in `__init__`
   - Route messages to Thread API via `thread.add_messages()`
   - Route data/facts to Graph API via `graph.add()`
   - Retrieve context using `thread.get_user_context()` and `graph.search()`

5. **Create Test Suite**
   - Basic import/structure tests
   - Mock client tests for all operations
   - Optional integration tests with real API
   - Target >90% coverage

6. **Write Documentation**
   - Complete README.md with installation and examples
   - Comprehensive docstrings for all public methods
   - CHANGELOG.md with initial version entry
   - Working example in `examples/` directory

7. **Update Workflow Filters**
   
   Edit `.github/workflows/test-integrations.yml` to add path filter:
   ```yaml
   paths:
     - 'integrations/python/zep_autogen/**'
     - 'integrations/python/zep_crewai/**'
     - 'integrations/python/{new_framework}/**'  # Add this line
   ```

8. **Configure PyPI Trusted Publishing**
   
   For each package:
   - Go to PyPI project settings (create project if needed)
   - Add GitHub publisher:
     - Owner: `getzep`
     - Repository: `zep`
     - Workflow: `release-integrations.yml`
     - Environment: `pypi`
   
   In GitHub repository:
   - Create `pypi` environment in Settings → Environments
   - Add protection rules (recommended for production)

9. **Create Initial Release**
   ```bash
   git tag zep-{framework}-v0.1.0
   git push origin zep-{framework}-v0.1.0
   ```
   
   Create GitHub Release with the tag, triggering automatic PyPI publishing.

**Verification:**

After setup, verify the integration works:

1. Workflow runs successfully on PRs affecting the package
2. Package can be built locally: `cd integrations/python/{framework} && uv build`
3. Tests pass locally: `make ci`
4. Release workflow successfully publishes to PyPI

Sources: [.github/workflows/README.md:75-86](), [integrations/python/CLAUDE.md:282-295]()

---

## Quality Standards

Every integration package must meet these standards before release:

| Category | Requirement | Verification |
|----------|-------------|--------------|
| **Linting** | Pass ruff checks with zero errors | `make lint` |
| **Type Checking** | Pass mypy with strict mode | `make type-check` |
| **Test Coverage** | >90% coverage, 100% on critical paths | `make test-cov` |
| **Examples** | Working example demonstrating key features | Manual testing |
| **Naming** | Follow `zep_{framework}` package naming | Directory structure |
| **Error Handling** | Graceful handling of all error conditions | Test suite |
| **Async Support** | Proper async/await usage throughout | Type checking + testing |
| **API Documentation** | Docstrings for all public classes/methods | Code review |
| **User Documentation** | Complete README with installation and usage | Manual review |
| **Version History** | CHANGELOG.md with all changes documented | File inspection |

**Pre-Release Checklist:**

- [ ] All `make ci` checks pass locally
- [ ] Code coverage >90% with `make test-cov`
- [ ] Example application runs successfully
- [ ] README.md complete with installation and usage
- [ ] CHANGELOG.md updated for new version
- [ ] Version bumped in `pyproject.toml`
- [ ] PyPI trusted publishing configured
- [ ] Workflow filters updated in `.github/workflows/`
- [ ] Manual testing with real Zep API (if possible)
- [ ] Documentation reviewed for accuracy

**Continuous Quality:**

Integration packages should maintain quality over time:

- Run `make ci` before every commit
- Review test coverage reports regularly
- Update examples when API changes
- Keep dependencies up to date
- Monitor user feedback and issues

Sources: [integrations/python/CLAUDE.md:267-277]()

---

## Quick Reference

### Commands Summary

```bash
# Setup new integration
mkdir -p integrations/python/{framework}
cd integrations/python/{framework}
make install

# Development workflow
make format          # Auto-format code
make lint            # Check code style
make type-check      # Verify types
make test            # Run tests
make pre-commit      # Full development validation
make ci              # CI-style strict checks

# Release
git tag zep-{framework}-v{version}
git push origin zep-{framework}-v{version}
```

### File Path Reference

| Component | Path |
|-----------|------|
| Package source | `integrations/python/{framework}/src/zep_{framework}/` |
| Tests | `integrations/python/{framework}/tests/` |
| Examples | `integrations/python/{framework}/examples/` |
| Configuration | `integrations/python/{framework}/pyproject.toml` |
| Development guide | `integrations/python/CLAUDE.md` |
| Workflow README | `.github/workflows/README.md` |
| Test workflow | `.github/workflows/test-integrations.yml` |
| Release workflow | `.github/workflows/release-integrations.yml` |

### Class/Method Reference

**Core Classes:**

- `ZepMemory` / `Zep{Framework}Memory`: Main integration class implementing framework interface
- `AsyncZep`: Zep Cloud client from `zep-cloud` package

**Key Methods:**

- `memory.add()`: Store content in Zep (routes to Thread or Graph API)
- `memory.query()`: Retrieve relevant context from Zep
- `thread.add_messages()`: Store conversation messages
- `thread.get_user_context()`: Retrieve conversation context
- `graph.add()`: Store structured knowledge
- `graph.search()`: Query knowledge graph

Sources: [integrations/python/CLAUDE.md:282-295]()

---

# Page: CI/CD Workflows

# CI/CD Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/test-integration/action.yml](.github/actions/test-integration/action.yml)
- [.github/workflows/release-integrations.yml](.github/workflows/release-integrations.yml)
- [.github/workflows/test-integrations.yml](.github/workflows/test-integrations.yml)
- [integrations/README.md](integrations/README.md)

</details>



This document describes the automated testing and release workflows for Zep integration packages. These workflows ensure code quality through continuous integration testing and automate the publishing process to PyPI.

For information about developing integration packages, see [Integration Package Development](#7.2). For the overall contribution process, see [Contributing](#7.1).

---

## Overview

The Zep repository uses GitHub Actions to automate two key processes:

1. **Testing** - Validates code quality on pull requests and main branch commits
2. **Release** - Builds and publishes packages to PyPI when GitHub releases are created

All workflows operate on the integration packages located in `integrations/python/zep_{package}/`.

---

## Workflow Architecture

```mermaid
graph TB
    subgraph "Testing Pipeline"
        PR["Pull Request<br/>or Push to main"]
        TW["test-integrations.yml"]
        DF["detect-changes job<br/>paths-filter@v3"]
        TA["test-integration action"]
        
        PR --> TW
        TW --> DF
        DF -->|"Changed packages"| TA
    end
    
    subgraph "Release Pipeline"
        REL["GitHub Release<br/>Tag: zep-{pkg}-v{ver}"]
        WD["workflow_dispatch<br/>(Manual trigger)"]
        RW["release-integrations.yml"]
        DP["detect-package job"]
        TEST["test job"]
        BUILD["build job"]
        PUB["publish job"]
        
        REL --> RW
        WD --> RW
        RW --> DP
        DP --> TEST
        TEST --> BUILD
        BUILD --> PUB
    end
    
    subgraph "Reusable Components"
        ACTION["test-integration action<br/>Lint, Type Check, Test"]
    end
    
    TA -.->|"Calls"| ACTION
    TEST -.->|"Calls"| ACTION
    
    PUB -->|"Trusted Publishing"| PYPI["PyPI Repository"]
```

**Sources:** [.github/workflows/test-integrations.yml:1-44](), [.github/workflows/release-integrations.yml:1-106](), [.github/actions/test-integration/action.yml:1-53]()

---

## Test Integration Workflow

The `test-integrations.yml` workflow validates integration packages on every pull request and push to main.

### Trigger Conditions

```yaml
on:
  pull_request:
    paths:
      - 'integrations/python/**'
  push:
    branches: [main]
    paths:
      - 'integrations/python/**'
```

The workflow only runs when files in `integrations/python/**` are modified.

**Sources:** [.github/workflows/test-integrations.yml:3-10]()

### Jobs

#### detect-changes Job

Uses `dorny/paths-filter@v3` to identify which integration packages have changed:

| Package | Path Filter |
|---------|-------------|
| `autogen` | `integrations/python/zep_autogen/**` |
| `crewai` | `integrations/python/zep_crewai/**` |

The job outputs a JSON array of changed packages (e.g., `["autogen", "crewai"]`).

**Sources:** [.github/workflows/test-integrations.yml:13-26]()

#### test Job

Runs in a matrix across:
- **Packages**: All detected changed packages
- **Python versions**: 3.10, 3.11, 3.12, 3.13

Each matrix combination invokes the reusable `test-integration` action.

**Sources:** [.github/workflows/test-integrations.yml:28-44]()

### Test Execution Flow

```mermaid
graph LR
    subgraph "detect-changes"
        PC["paths-filter"]
        OUT["Output: packages array"]
        PC --> OUT
    end
    
    subgraph "test matrix"
        MAT["Matrix Strategy<br/>package x python-version"]
        ACT["test-integration action"]
        MAT --> ACT
    end
    
    OUT -->|"fromJSON()"| MAT
    
    subgraph "test-integration action"
        UV["Install uv"]
        PY["Install Python"]
        DEP["uv sync --extra dev"]
        LINT["ruff check & format"]
        TYPE["mypy src/"]
        TEST["pytest tests/"]
        COV["Upload coverage.xml"]
        
        UV --> PY --> DEP
        DEP --> LINT --> TYPE --> TEST --> COV
    end
    
    ACT -.-> UV
```

**Sources:** [.github/workflows/test-integrations.yml:13-44](), [.github/actions/test-integration/action.yml:1-53]()

---

## Release Integration Workflow

The `release-integrations.yml` workflow automates package building and publishing to PyPI.

### Trigger Mechanisms

| Trigger Type | Condition | Example |
|--------------|-----------|---------|
| `release` | GitHub release published with tag `zep-{package}-v{version}` | `zep-autogen-v0.1.0` |
| `workflow_dispatch` | Manual trigger with package selection | User selects `autogen` from dropdown |

**Sources:** [.github/workflows/release-integrations.yml:3-15]()

### Tag Format Convention

Release tags must follow the pattern: `zep-{package}-v{version}`

Example tags:
- `zep-autogen-v0.1.0`
- `zep-crewai-v1.2.3`
- `zep-livekit-v2.0.0-beta.1`

The workflow extracts the package name using regex: `^zep-([^-]+)-v.*$`

**Sources:** [.github/workflows/release-integrations.yml:29-36]()

### Jobs

#### detect-package Job

Determines which package to release:

```bash
# From release tag
TAG="zep-autogen-v0.1.0"
# Extracts: "autogen"

# From workflow_dispatch
# Uses input parameter directly
```

**Sources:** [.github/workflows/release-integrations.yml:18-38]()

#### test Job

Runs the same comprehensive testing as the test workflow:
- Matrix across Python 3.10-3.13
- Invokes `test-integration` action
- Must pass before building

**Sources:** [.github/workflows/release-integrations.yml:40-61]()

#### build Job

Creates distributable artifacts:

1. Installs `uv` package manager
2. Sets up Python 3.11
3. Runs `uv build` in package directory
4. Uploads artifacts to GitHub Actions

The build produces both `.tar.gz` (source distribution) and `.whl` (wheel) files.

**Sources:** [.github/workflows/release-integrations.yml:63-85]()

#### publish Job

Publishes to PyPI using trusted publishing:

```yaml
environment: 
  name: release
  url: https://pypi.org/p/zep-${{ needs.detect-package.outputs.package }}
permissions:
  id-token: write  # Required for trusted publishing
```

Uses `pypa/gh-action-pypi-publish@release/v1` with OpenID Connect (OIDC) authentication instead of API tokens.

**Sources:** [.github/workflows/release-integrations.yml:87-106]()

### Release Pipeline Flow

```mermaid
graph TB
    START["GitHub Release Created<br/>Tag: zep-autogen-v0.1.0"]
    
    subgraph "detect-package"
        REGEX["Extract package from tag<br/>^zep-([^-]+)-v.*$"]
        PKG["Output: package='autogen'"]
        REGEX --> PKG
    end
    
    subgraph "test (matrix: 3.10-3.13)"
        CHECK["Check package exists<br/>integrations/python/zep_autogen"]
        TEST_ACT["test-integration action"]
        CHECK --> TEST_ACT
    end
    
    subgraph "build"
        UV_INST["Install uv"]
        PY_SETUP["Set up Python 3.11"]
        BUILD_CMD["uv build"]
        UPLOAD["Upload artifacts"]
        UV_INST --> PY_SETUP --> BUILD_CMD --> UPLOAD
    end
    
    subgraph "publish"
        DOWNLOAD["Download artifacts"]
        PUBLISH["pypa/gh-action-pypi-publish"]
        PYPI["PyPI: zep-autogen"]
        DOWNLOAD --> PUBLISH --> PYPI
    end
    
    START --> REGEX
    PKG --> CHECK
    TEST_ACT --> UV_INST
    UPLOAD --> DOWNLOAD
```

**Sources:** [.github/workflows/release-integrations.yml:1-106]()

---

## Test Integration Action

The reusable action at `.github/actions/test-integration/action.yml` encapsulates the testing logic used by both workflows.

### Inputs

| Input | Required | Default | Description |
|-------|----------|---------|-------------|
| `package` | Yes | - | Package name (e.g., `autogen`, `crewai`) |
| `python-version` | Yes | `3.11` | Python version to test with |

**Sources:** [.github/actions/test-integration/action.yml:4-11]()

### Steps

#### 1. Environment Setup

```bash
# Install uv package manager
# Install specified Python version
uv python install ${{ inputs.python-version }}
```

#### 2. Dependency Installation

```bash
cd integrations/python/zep_${{ inputs.package }}
uv sync --extra dev
```

Installs the package and all development dependencies defined in `pyproject.toml`.

#### 3. Linting

```bash
uv run ruff check .
uv run ruff format --check .
```

Validates code style and formatting using `ruff`.

#### 4. Type Checking

```bash
uv run mypy src/
```

Performs static type analysis on the source code.

#### 5. Testing

```bash
uv run pytest tests/ -v --cov=zep_${{ inputs.package }} --cov-report=xml
```

Runs the test suite with coverage reporting.

#### 6. Coverage Upload

```bash
# Only for Python 3.11
codecov/codecov-action@v4
```

Uploads `coverage.xml` to Codecov with package-specific flags.

**Sources:** [.github/actions/test-integration/action.yml:13-53]()

### Code Entity Mapping

```mermaid
graph TB
    subgraph "Action Input"
        PKG["package='autogen'"]
        PY["python-version='3.11'"]
    end
    
    subgraph "Working Directory"
        WD["integrations/python/zep_autogen/"]
    end
    
    subgraph "Commands Executed"
        CMD1["uv sync --extra dev"]
        CMD2["uv run ruff check ."]
        CMD3["uv run ruff format --check ."]
        CMD4["uv run mypy src/"]
        CMD5["uv run pytest tests/ -v<br/>--cov=zep_autogen<br/>--cov-report=xml"]
    end
    
    subgraph "Artifacts"
        COV["coverage.xml"]
        CODECOV["Codecov upload<br/>flags: autogen"]
    end
    
    PKG --> WD
    PY --> WD
    WD --> CMD1 --> CMD2 --> CMD3 --> CMD4 --> CMD5
    CMD5 --> COV --> CODECOV
```

**Sources:** [.github/actions/test-integration/action.yml:16-53]()

---

## Package Detection Logic

### Path-Based Detection (Test Workflow)

The test workflow uses path filters to map changes to packages:

```yaml
filters: |
  autogen:
    - 'integrations/python/zep_autogen/**'
  crewai:
    - 'integrations/python/zep_crewai/**'
```

When any file in `zep_autogen/` changes, the `autogen` package is added to the test matrix.

**Sources:** [.github/workflows/test-integrations.yml:22-26]()

### Tag-Based Detection (Release Workflow)

The release workflow extracts the package name from the release tag:

| Tag | Regex Match | Extracted Package |
|-----|-------------|-------------------|
| `zep-autogen-v0.1.0` | `^zep-([^-]+)-v.*$` | `autogen` |
| `zep-crewai-v1.2.3` | `^zep-([^-]+)-v.*$` | `crewai` |
| `zep-livekit-v2.0.0` | `^zep-([^-]+)-v.*$` | `livekit` |

The bash variable `${BASH_REMATCH[1]}` captures the package name from the first capture group.

**Sources:** [.github/workflows/release-integrations.yml:29-36]()

---

## Trusted Publishing

The release workflow uses PyPI's trusted publishing mechanism instead of API tokens.

### Configuration

```yaml
permissions:
  id-token: write  # Required for OIDC token generation

environment: 
  name: release
  url: https://pypi.org/p/zep-${{ needs.detect-package.outputs.package }}
```

### How It Works

```mermaid
graph LR
    GHA["GitHub Actions<br/>publish job"]
    OIDC["OIDC Token<br/>GitHub generates"]
    PYPI["PyPI API<br/>Verifies token"]
    PUBLISH["Package Published"]
    
    GHA -->|"Request token"| OIDC
    OIDC -->|"JWT with repo/workflow info"| PYPI
    PYPI -->|"Validate against trusted publisher config"| PUBLISH
```

This approach:
- Eliminates manual token management
- Provides automatic token rotation
- Restricts publishing to specific workflows and repositories
- Requires one-time setup in PyPI project settings

**Sources:** [.github/workflows/release-integrations.yml:90-104]()

---

## Matrix Testing Strategy

Both workflows test across multiple Python versions to ensure compatibility:

```yaml
strategy:
  matrix:
    python-version: ["3.10", "3.11", "3.12", "3.13"]
```

### Matrix Expansion

For a single package, this creates 4 jobs:

| Job | Python Version | Package |
|-----|---------------|---------|
| `test (3.10, autogen)` | 3.10 | autogen |
| `test (3.11, autogen)` | 3.11 | autogen |
| `test (3.12, autogen)` | 3.12 | autogen |
| `test (3.13, autogen)` | 3.13 | autogen |

For multiple packages, the matrix multiplies:
- 2 packages × 4 Python versions = 8 jobs

**Sources:** [.github/workflows/test-integrations.yml:32-35](), [.github/workflows/release-integrations.yml:43-45]()

---

## Workflow Dependencies

### Test Workflow

```mermaid
graph LR
    DC["detect-changes"]
    T1["test<br/>(3.10)"]
    T2["test<br/>(3.11)"]
    T3["test<br/>(3.12)"]
    T4["test<br/>(3.13)"]
    
    DC -->|"needs"| T1
    DC -->|"needs"| T2
    DC -->|"needs"| T3
    DC -->|"needs"| T4
```

**Sources:** [.github/workflows/test-integrations.yml:13-44]()

### Release Workflow

```mermaid
graph LR
    DP["detect-package"]
    T["test<br/>(matrix: 3.10-3.13)"]
    B["build"]
    P["publish"]
    
    DP -->|"needs"| T
    T -->|"needs"| B
    T -->|"needs"| P
    B -->|"needs"| P
```

Jobs run sequentially with multiple dependencies ensuring all prerequisites are met before publishing.

**Sources:** [.github/workflows/release-integrations.yml:18-106]()

---

## Adding New Packages to CI/CD

To add a new integration package to the CI/CD pipeline:

### 1. Update Test Workflow

Add path filter in `test-integrations.yml`:

```yaml
filters: |
  newpackage:
    - 'integrations/python/zep_newpackage/**'
```

**Location:** [.github/workflows/test-integrations.yml:22-26]()

### 2. Update Release Workflow

Add package option to manual trigger dropdown:

```yaml
options:
  - autogen
  - crewai
  - livekit
  - newpackage  # Add here
```

**Location:** [.github/workflows/release-integrations.yml:11-15]()

### 3. Package Structure

Ensure the package follows the expected structure:

```
integrations/python/zep_newpackage/
├── src/
│   └── zep_newpackage/
├── tests/
└── pyproject.toml
```

The workflows will automatically discover and test the new package.

**Sources:** [integrations/README.md:22-38]()

---

## Environment Variables and Secrets

### GitHub Secrets

No manual secrets are required. The workflows use:

- **GitHub Token**: Automatically provided as `github.token`
- **OIDC Token**: Generated automatically via `id-token: write` permission

### PyPI Configuration

Trusted publishing must be configured in PyPI project settings with:

- **Owner**: getzep
- **Repository name**: zep
- **Workflow name**: release-integrations.yml
- **Environment name**: release

**Sources:** [.github/workflows/release-integrations.yml:90-94]()

---

## Coverage Reporting

Coverage reports are uploaded to Codecov with package-specific flags:

```yaml
flags: ${{ inputs.package }}
name: ${{ inputs.package }}-coverage
```

This allows tracking coverage trends per package independently.

Coverage is only uploaded for Python 3.11 to avoid duplicate reports.

**Sources:** [.github/actions/test-integration/action.yml:47-53]()

---

## Summary

| Workflow | Trigger | Purpose | Outputs |
|----------|---------|---------|---------|
| `test-integrations.yml` | PR, push to main | Validate code quality | Test results, coverage |
| `release-integrations.yml` | GitHub release, manual | Build and publish packages | PyPI packages |
| `test-integration` action | Called by workflows | Run linting, type checking, tests | Test results, coverage |

The CI/CD system ensures:
- Automated quality checks on every change
- Multi-version Python compatibility testing
- Secure, token-free publishing to PyPI
- Independent versioning and release of integration packages

**Sources:** [.github/workflows/test-integrations.yml:1-44](), [.github/workflows/release-integrations.yml:1-106](), [.github/actions/test-integration/action.yml:1-53]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/README.md](.github/workflows/README.md)
- [README.md](README.md)
- [assets/zep-logo-icon-gradient-rgb.svg](assets/zep-logo-icon-gradient-rgb.svg)
- [integrations/python/CLAUDE.md](integrations/python/CLAUDE.md)
- [integrations/python/zep_autogen/CHANGELOG.md](integrations/python/zep_autogen/CHANGELOG.md)
- [integrations/python/zep_autogen/Makefile](integrations/python/zep_autogen/Makefile)
- [pyproject.toml](pyproject.toml)

</details>



This document explains the physical organization of the Zep repository, including the UV workspace structure, integration packages, examples, and development tools. For information about contributing to the repository, see [Contributing](#7.1). For details on developing new integration packages, see [Integration Package Development](#7.2).

---

## Repository Organization

The Zep repository is organized as a UV workspace with multiple packages and components. The workspace structure enables shared dependency management, consistent development tooling, and streamlined CI/CD workflows.

```mermaid
graph TD
    ROOT["Repository Root<br/>(UV Workspace)"]
    
    PYPROJECT["pyproject.toml<br/>(workspace config)"]
    INTEGRATIONS["integrations/<br/>(integration packages)"]
    EXAMPLES["examples/<br/>(sample applications)"]
    LEGACY["legacy/<br/>(deprecated code)"]
    GITHUB[".github/<br/>(CI/CD workflows)"]
    ASSETS["assets/<br/>(logos, images)"]
    
    ROOT --> PYPROJECT
    ROOT --> INTEGRATIONS
    ROOT --> EXAMPLES
    ROOT --> LEGACY
    ROOT --> GITHUB
    ROOT --> ASSETS
    
    INTEGRATIONS --> PYTHON["python/<br/>(Python integrations)"]
    
    PYTHON --> AUTOGEN["zep_autogen/<br/>(AutoGen package)"]
    PYTHON --> CREWAI["zep_crewai/<br/>(CrewAI package)"]
    PYTHON --> LIVEKIT["zep_livekit/<br/>(LiveKit package)"]
    PYTHON --> CLAUDE["CLAUDE.md<br/>(integration guide)"]
    
    GITHUB --> WORKFLOWS["workflows/<br/>(GitHub Actions)"]
    WORKFLOWS --> TEST_WF["test-integrations.yml"]
    WORKFLOWS --> RELEASE_WF["release-integrations.yml"]
```

Sources: [README.md:61-68](), [README.md:104-128](), [.github/workflows/README.md:1-86]()

### Top-Level Directory Structure

| Directory/File | Purpose |
|---------------|---------|
| `pyproject.toml` | Workspace root configuration for UV |
| `integrations/` | Framework integration packages (AutoGen, CrewAI, LiveKit) |
| `examples/` | Sample applications and quickstart projects |
| `legacy/` | Deprecated Community Edition code |
| `.github/` | CI/CD workflows and GitHub configuration |
| `assets/` | Brand assets, logos, and images |
| `README.md` | Repository overview and getting started guide |
| `CONTRIBUTING.md` | Contribution guidelines and development workflow |

Sources: [README.md:61-68](), [README.md:104-110]()

---

## UV Workspace Configuration

The repository uses UV (Universal Virtualenv) for package management with workspace features. This enables managing multiple packages with shared dependencies in a single virtual environment.

```mermaid
graph LR
    subgraph "UV Workspace"
        ROOT_PROJ["pyproject.toml<br/>(root)"]
        VENV[".venv/<br/>(shared virtualenv)"]
        
        subgraph "Workspace Members"
            ZEP_MAIN["zep<br/>(main package)"]
            AUTOGEN_PKG["integrations/python/zep_autogen<br/>(autogen integration)"]
            CREWAI_PKG["integrations/python/zep_crewai<br/>(crewai integration)"]
            LIVEKIT_PKG["integrations/python/zep_livekit<br/>(livekit integration)"]
        end
    end
    
    ROOT_PROJ --> VENV
    VENV --> ZEP_MAIN
    VENV --> AUTOGEN_PKG
    VENV --> CREWAI_PKG
    VENV --> LIVEKIT_PKG
```

Sources: [README.md:70-103]()

### Workspace Commands

The UV workspace provides centralized dependency management across all packages:

| Command | Purpose |
|---------|---------|
| `uv sync` | Install/update all workspace dependencies |
| `uv add <package>` | Add dependency to main package |
| `uv add --project integrations/python/zep_autogen <package>` | Add dependency to specific integration |
| `uv run --project integrations/python/zep_autogen pytest` | Run tests for specific package |
| `uv build` | Build all workspace packages |

Sources: [README.md:111-117]()

### Root Configuration

The workspace root configuration is minimal, defining only workspace membership:

[pyproject.toml:1-7]()

The root `pyproject.toml` contains:
- Package name: `zep`
- Python version requirement: `>=3.12`
- Empty dependencies list (dependencies defined in individual packages)

Sources: [pyproject.toml:1-7]()

---

## Integration Package Structure

Each integration package follows a standardized structure to ensure consistency across frameworks. All Python integrations are located in `integrations/python/{framework}/`.

```mermaid
graph TD
    PKG_ROOT["integrations/python/zep_{framework}/"]
    
    SRC["src/<br/>(source code)"]
    TESTS["tests/<br/>(test suite)"]
    EXAMPLES["examples/<br/>(usage examples)"]
    CONFIG["pyproject.toml<br/>(package config)"]
    README["README.md<br/>(documentation)"]
    CHANGELOG["CHANGELOG.md<br/>(version history)"]
    MAKEFILE["Makefile<br/>(dev commands)"]
    
    PKG_ROOT --> SRC
    PKG_ROOT --> TESTS
    PKG_ROOT --> EXAMPLES
    PKG_ROOT --> CONFIG
    PKG_ROOT --> README
    PKG_ROOT --> CHANGELOG
    PKG_ROOT --> MAKEFILE
    
    SRC --> INIT["__init__.py<br/>(version export)"]
    SRC --> MEMORY["memory.py<br/>(core integration)"]
    SRC --> EXCEPTIONS["exceptions.py<br/>(error handling)"]
    
    TESTS --> TEST_BASIC["test_basic.py<br/>(unit tests)"]
    TESTS --> TEST_INT["test_integration.py<br/>(integration tests)"]
```

Sources: [integrations/python/CLAUDE.md:7-23](), [.github/workflows/README.md:46-58]()

### Standard Package Components

Each integration package must include:

#### Source Code (`src/zep_{framework}/`)
- `__init__.py` - Package entry point with version export
- `memory.py` - Core memory integration class implementing framework interface
- `exceptions.py` - Framework-specific exception classes

Sources: [integrations/python/CLAUDE.md:11-14]()

#### Tests (`tests/`)
- Import and structure validation tests
- Mock client tests for method verification
- Integration tests (optional, requires API key)

Sources: [integrations/python/CLAUDE.md:115-129]()

#### Configuration (`pyproject.toml`)
Standard sections include:
- `[project]` - Package metadata, dependencies
- `[project.optional-dependencies]` - Development dependencies
- `[tool.mypy]` - Type checking configuration
- `[tool.ruff]` - Linting configuration
- `[tool.pytest.ini_options]` - Test runner configuration

Sources: [integrations/python/CLAUDE.md:80-109]()

#### Development Tools

**Makefile** - Standardized development commands:

| Target | Purpose |
|--------|---------|
| `make install` | Install package and dependencies |
| `make format` | Format code with ruff |
| `make lint` | Run linting checks |
| `make type-check` | Run mypy type checking |
| `make test` | Run test suite |
| `make test-cov` | Run tests with coverage report |
| `make all` | Run format, lint, type-check, and test |
| `make pre-commit` | Development checks with auto-fixes |
| `make ci` | Strict CI-style checks |
| `make build` | Build package distribution |
| `make clean` | Remove build artifacts |

Sources: [integrations/python/zep_autogen/Makefile:1-72]()

#### Documentation
- `README.md` - Installation, usage, configuration, troubleshooting
- `CHANGELOG.md` - Version history following Keep a Changelog format

Sources: [integrations/python/zep_autogen/CHANGELOG.md:1-29]()

---

## Package Dependencies and Patterns

### Core Integration Dependencies

All integration packages share common dependencies:

```mermaid
graph TD
    INTEGRATION["zep_{framework}<br/>(integration package)"]
    
    ZEP_CLOUD["zep-cloud>=3.0.0rc1<br/>(Zep Cloud SDK)"]
    FRAMEWORK["framework-specific-deps<br/>(e.g., autogen-core)"]
    TYPING["typing-extensions>=4.0.0<br/>(type hints)"]
    
    DEV_PYTEST["pytest>=7.0.0<br/>(testing)"]
    DEV_COV["pytest-cov<br/>(coverage)"]
    DEV_ASYNC["pytest-asyncio<br/>(async tests)"]
    DEV_RUFF["ruff>=0.1.0<br/>(linting)"]
    DEV_MYPY["mypy>=1.0.0<br/>(type checking)"]
    
    INTEGRATION --> ZEP_CLOUD
    INTEGRATION --> FRAMEWORK
    INTEGRATION --> TYPING
    
    INTEGRATION -.->|dev dependencies| DEV_PYTEST
    INTEGRATION -.->|dev dependencies| DEV_COV
    INTEGRATION -.->|dev dependencies| DEV_ASYNC
    INTEGRATION -.->|dev dependencies| DEV_RUFF
    INTEGRATION -.->|dev dependencies| DEV_MYPY
```

Sources: [integrations/python/CLAUDE.md:82-100]()

### Python Version Support

Integrations target Python 3.10+ for broad compatibility:
- **Requires**: `>=3.10` (minimum supported version)
- **Tested**: Python 3.10, 3.11, 3.12, 3.13 in CI/CD
- **MyPy target**: `python_version = "3.10"`
- **Ruff target**: `target-version = "py310"`

Sources: [integrations/python/CLAUDE.md:86-109](), [.github/workflows/README.md:11]()

---

## CI/CD Workflow Structure

The `.github/workflows/` directory contains automated testing and release workflows.

```mermaid
graph TD
    WF_DIR[".github/workflows/"]
    
    TEST_WF["test-integrations.yml<br/>(PR testing)"]
    RELEASE_WF["release-integrations.yml<br/>(package releases)"]
    README_WF["README.md<br/>(workflow docs)"]
    
    WF_DIR --> TEST_WF
    WF_DIR --> RELEASE_WF
    WF_DIR --> README_WF
    
    subgraph "test-integrations.yml"
        DETECT["Path filter detection<br/>(changed packages)"]
        MATRIX["Test matrix<br/>(Python 3.10-3.13)"]
        ACTION["test-integration action<br/>(lint, type-check, test)"]
        CODECOV["Upload to Codecov"]
    end
    
    subgraph "release-integrations.yml"
        TAG["GitHub release tag<br/>(zep-{pkg}-v{ver})"]
        BUILD["Build package"]
        VERIFY["Run test suite"]
        PUBLISH["Publish to PyPI<br/>(trusted publishing)"]
    end
    
    TEST_WF --> DETECT
    DETECT --> MATRIX
    MATRIX --> ACTION
    ACTION --> CODECOV
    
    RELEASE_WF --> TAG
    TAG --> VERIFY
    VERIFY --> BUILD
    BUILD --> PUBLISH
```

Sources: [.github/workflows/README.md:1-86]()

### Workflow Triggers

**test-integrations.yml:**
- Pull requests with changes in `integrations/python/**`
- Push to `main` branch with changes in `integrations/python/**`

**release-integrations.yml:**
- GitHub releases with tags matching `zep-{package}-v{version}` pattern
- Manual workflow dispatch with package selection

Sources: [.github/workflows/README.md:14-27]()

### Path-Based Change Detection

The workflows automatically detect which packages have changed to run targeted tests:

```mermaid
graph LR
    PR["Pull Request"]
    FILTER["Path Filter"]
    
    AUTOGEN_PATH["integrations/python/zep_autogen/**"]
    CREWAI_PATH["integrations/python/zep_crewai/**"]
    LIVEKIT_PATH["integrations/python/zep_livekit/**"]
    
    TEST_AUTOGEN["Test zep_autogen"]
    TEST_CREWAI["Test zep_crewai"]
    TEST_LIVEKIT["Test zep_livekit"]
    
    PR --> FILTER
    FILTER --> AUTOGEN_PATH
    FILTER --> CREWAI_PATH
    FILTER --> LIVEKIT_PATH
    
    AUTOGEN_PATH --> TEST_AUTOGEN
    CREWAI_PATH --> TEST_CREWAI
    LIVEKIT_PATH --> TEST_LIVEKIT
```

Sources: [.github/workflows/README.md:8-12]()

---

## Examples and Quickstarts

The `examples/` directory contains sample applications demonstrating Zep integration patterns. Examples are organized by complexity and use case.

```mermaid
graph TD
    EXAMPLES["examples/"]
    
    PYTHON["python/<br/>(Python examples)"]
    QUICKSTART["quickstarts/<br/>(starter projects)"]
    DEMOS["demos/<br/>(full applications)"]
    
    EXAMPLES --> PYTHON
    EXAMPLES --> QUICKSTART
    EXAMPLES --> DEMOS
    
    PYTHON --> SIMPLE["simple.py<br/>(basic client usage)"]
    PYTHON --> ADVANCED["advanced.py<br/>(custom ontology)"]
    
    DEMOS --> AGENT_MEM["agent-memory-example/<br/>(Streamlit comparison)"]
    
    QUICKSTART --> REAL_ESTATE["real-estate-dashboard/<br/>(domain-specific)"]
```

Sources: [README.md:59](), [README.md:63-68]()

### Example Categories

| Category | Purpose | Files |
|----------|---------|-------|
| Basic Python | Simple Zep client usage, message handling | `examples/python/simple.py`, `advanced.py` |
| Agent Memory | Side-by-side comparison with/without memory | `examples/demos/agent-memory-example/` |
| Quickstarts | Domain-specific implementations | `examples/quickstarts/real-estate-dashboard/` |

For detailed information about specific examples, see [Examples and Quickstarts](#5).

Sources: [README.md:63-68]()

---

## Legacy Code Structure

The deprecated Community Edition code has been moved to the `legacy/` directory. This code is no longer maintained and exists only for historical reference.

```mermaid
graph TD
    LEGACY["legacy/<br/>(deprecated)"]
    
    GO_MOD["go.mod<br/>(Go module)"]
    GO_SRC["pkg/<br/>(Go source code)"]
    CE_DOCS["docs/<br/>(old documentation)"]
    
    LEGACY --> GO_MOD
    LEGACY --> GO_SRC
    LEGACY --> CE_DOCS
    
    NOTE["⚠️ Not supported<br/>Use Zep Cloud instead"]
    
    LEGACY -.-> NOTE
```

Sources: [README.md:148-154]()

The Community Edition was written in Go and provided self-hosted memory capabilities. With the transition to Zep Cloud and Graphiti, this code is no longer supported. Users should migrate to:
- **Zep Cloud** for production deployments
- **Graphiti** for open-source knowledge graph functionality

Sources: [README.md:148-154]()

---

## Package Naming Conventions

### Integration Packages

Integration packages follow consistent naming patterns:

| Pattern | Example | Purpose |
|---------|---------|---------|
| Package name | `zep-autogen` | PyPI distribution name |
| Module name | `zep_autogen` | Python import name |
| Directory | `integrations/python/zep_autogen/` | Repository location |
| Release tag | `zep-autogen-v0.1.0` | GitHub release version |

Sources: [integrations/python/CLAUDE.md:83](), [.github/workflows/README.md:26]()

### File Naming Standards

Within each package:
- Source files: lowercase with underscores (e.g., `memory.py`, `exceptions.py`)
- Test files: prefix with `test_` (e.g., `test_basic.py`, `test_integration.py`)
- Examples: descriptive names (e.g., `autogen_basic.py`, `graph_memory_example.py`)

Sources: [integrations/python/CLAUDE.md:9-22]()

---

## Development Workspace Flow

The following diagram shows how developers interact with the workspace structure during development:

```mermaid
graph TD
    DEV["Developer"]
    
    CLONE["git clone repository"]
    SYNC["uv sync<br/>(install deps)"]
    ACTIVATE["source .venv/bin/activate<br/>(activate env)"]
    
    WORK_MAIN["Work on main package"]
    WORK_INT["Work on integration<br/>(integrations/python/zep_autogen/)"]
    
    RUN_MAIN["uv run pytest"]
    RUN_INT["uv run --project integrations/python/zep_autogen pytest"]
    
    MAKE_CMD["make pre-commit<br/>(lint, test, type-check)"]
    
    COMMIT["git commit"]
    PR["Create pull request"]
    
    CI["GitHub Actions<br/>(test-integrations.yml)"]
    
    DEV --> CLONE
    CLONE --> SYNC
    SYNC --> ACTIVATE
    ACTIVATE --> WORK_MAIN
    ACTIVATE --> WORK_INT
    
    WORK_MAIN --> RUN_MAIN
    WORK_INT --> RUN_INT
    WORK_INT --> MAKE_CMD
    
    MAKE_CMD --> COMMIT
    COMMIT --> PR
    PR --> CI
```

Sources: [README.md:70-117](), [integrations/python/zep_autogen/Makefile:1-72]()

### Project-Specific Commands

When working on a specific integration package, use the `--project` flag:

```bash
# Add dependency to specific integration
uv add --project integrations/python/zep_autogen <package>

# Run tests for specific integration
uv run --project integrations/python/zep_autogen pytest

# Work in integration directory
cd integrations/python/zep_autogen
make pre-commit  # Run all development checks
```

Sources: [README.md:111-117]()

---

## Asset Organization

The `assets/` directory contains brand assets and images used throughout the repository and documentation.

```mermaid
graph LR
    ASSETS["assets/"]
    
    LOGO_SVG["zep-logo-icon-gradient-rgb.svg<br/>(brand logo)"]
    
    ASSETS --> LOGO_SVG
```

Sources: [assets/zep-logo-icon-gradient-rgb.svg:1-29]()

The logo is referenced in documentation and README files:
- Format: SVG (scalable vector graphics)
- Colors: Gradient from `#4226a8` (blue) to `#d3479b` (pink)
- Usage: Repository header, documentation branding

Sources: [assets/zep-logo-icon-gradient-rgb.svg:13-16](), [README.md:1-5]()