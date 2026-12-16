<!-- source: DeepWiki mcp.deepwiki.com · repo getzep/zep · page 4 AI Framework Integrations · fetched 2026-11-18 -->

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

