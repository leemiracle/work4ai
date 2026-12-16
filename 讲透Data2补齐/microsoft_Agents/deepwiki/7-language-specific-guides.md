<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/Agents · page 7 Language-Specific Guides · fetched 2026-11-22 -->

# Language-Specific Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/README.md](samples/README.md)

</details>



This page serves as a parent guide for developing agents using the Microsoft 365 Agents SDK across different programming languages. It outlines the multi-language architecture and links to detailed child pages for Node.js, .NET, and Python implementations.

For general agent building concepts, see [Building Agents](#2). For platform-specific deployment information, see [Deployment and Hosting](#4).

## Child Pages

For specific language details, configuration schemas, and package layouts, refer to the following child pages:
- [Node.js Development](#7.1) — Node package structure, TypeScript config, Express hosting, build and bundling scripts
- [.NET Development](#7.2) — .NET project layout, NuGet packages, AspNetCore hosting, Samples.sln organization
- [Python Development](#7.3) — Python package structure, requirements, aiohttp hosting, async patterns

## Multi-Language Architecture Overview

The Microsoft 365 Agents SDK provides consistent core functionality across three primary programming languages, allowing developers to build agents using idiomatic hosting frameworks, configuration mechanisms, and package management systems.

### Language Implementation Comparison

```mermaid
graph TB
    subgraph "Node.js Implementation"
        NodeSDK["@microsoft/agents-hosting-express"]
        NodeFramework["Express.js Framework"]
        NodeConfig[".env Configuration"]
        NodePkg["npm Package Manager"]
    end
    
    subgraph ".NET Implementation"
        DotNetSDK["Microsoft.Agents.Hosting.AspNetCore"]
        DotNetFramework["ASP.NET Core Framework"]
        DotNetConfig["appsettings.json Configuration"]
        DotNetPkg["NuGet Package Manager"]
    end
    
    subgraph "Python Implementation"
        PythonSDK["microsoft-agents-sdk"]
        PythonFramework["aiohttp Framework"]
        PythonConfig[".env Configuration"]
        PythonPkg["pip Package Manager"]
    end
    
    subgraph "Common Core Concepts"
        AgentApp["AgentApplication Class"]
        MessageHandling["Message Handler Registration"]
        StateManagement["Turn State Management"]
        AuthHandlers["Authentication Handlers"]
    end
    
    NodeSDK --> AgentApp
    DotNetSDK --> AgentApp
    PythonSDK --> AgentApp
    
    AgentApp --> MessageHandling
    AgentApp --> StateManagement
    AgentApp --> AuthHandlers
```

Sources: [samples/nodejs/README.md:1-15](), [samples/dotnet/README.md:1-12](), [samples/python/auto-signin/README.md:1-104]()

## Summary of Language Guides

### Node.js Development
Node.js agents leverage Express hosting packages like `@microsoft/agents-hosting-express` alongside TypeScript and environment configurations (`.env`). For a deep dive into package structure, build scripts, and Express integration, see [Node.js Development](#7.1).

### .NET Development
.NET agents utilize ASP.NET Core via `Microsoft.Agents.Hosting.AspNetCore`, relying on standard `appsettings.json` hierarchical configurations and solution structures (`Samples.sln`). For details on project layout and NuGet packages, see [.NET Development](#7.2).

### Python Development
Python agents use asynchronous hosting patterns via `aiohttp` and `microsoft-agents-sdk` libraries, configured using environment-based settings. For full specifications on requirements, async handlers, and package structure, see [Python Development](#7.3).

Sources: [samples/README.md:5-9]()

---

