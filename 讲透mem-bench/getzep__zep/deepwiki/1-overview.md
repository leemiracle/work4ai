<!-- source: DeepWiki mcp.deepwiki.com · repo getzep/zep · page 1 Overview · fetched 2026-11-18 -->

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

