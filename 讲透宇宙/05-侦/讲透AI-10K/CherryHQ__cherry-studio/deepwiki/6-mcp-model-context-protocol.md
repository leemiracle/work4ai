<!-- source: DeepWiki mcp.deepwiki.com · repo CherryHQ/cherry-studio · page 6 MCP (Model Context Protocol) · fetched 2026-11-19 -->

# MCP (Model Context Protocol)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/ai/mcp/McpCatalogService.ts](src/main/ai/mcp/McpCatalogService.ts)
- [src/main/ai/mcp/McpRuntimeService.ts](src/main/ai/mcp/McpRuntimeService.ts)
- [src/main/ai/mcp/__tests__/McpCatalogService.test.ts](src/main/ai/mcp/__tests__/McpCatalogService.test.ts)
- [src/main/ai/mcp/__tests__/McpRuntimeService.test.ts](src/main/ai/mcp/__tests__/McpRuntimeService.test.ts)
- [src/main/ai/mcp/oauth/__tests__/callback.test.ts](src/main/ai/mcp/oauth/__tests__/callback.test.ts)
- [src/main/ai/mcp/oauth/callback.ts](src/main/ai/mcp/oauth/callback.ts)
- [src/main/ai/mcp/oauth/provider.ts](src/main/ai/mcp/oauth/provider.ts)
- [src/main/ipc/handlers/__tests__/codeCli.test.ts](src/main/ipc/handlers/__tests__/codeCli.test.ts)
- [src/main/ipc/handlers/codeCli.ts](src/main/ipc/handlers/codeCli.ts)
- [src/main/services/codeCli/CodeCliService.ts](src/main/services/codeCli/CodeCliService.ts)
- [src/main/services/codeCli/__tests__/CodeCliService.test.ts](src/main/services/codeCli/__tests__/CodeCliService.test.ts)
- [src/main/services/codeCli/__tests__/codeCliService.helpers.test.ts](src/main/services/codeCli/__tests__/codeCliService.helpers.test.ts)
- [src/main/utils/__tests__/image.test.ts](src/main/utils/__tests__/image.test.ts)
- [src/main/utils/image.ts](src/main/utils/image.ts)
- [src/renderer/pages/code/cliConfig/__tests__/resolvers.test.ts](src/renderer/pages/code/cliConfig/__tests__/resolvers.test.ts)
- [src/renderer/pages/code/cliConfig/resolvers.ts](src/renderer/pages/code/cliConfig/resolvers.ts)
- [src/shared/types/codeCli.ts](src/shared/types/codeCli.ts)

</details>



## Purpose and Scope

This document provides a high-level overview of Cherry Studio's implementation of the Model Context Protocol (MCP). MCP is a standardized protocol that enables AI assistants to securely extend their capabilities by interacting with external tools, prompts, and resources through MCP servers. This protocol facilitates integration with local scripts, databases, and code execution environments, enhancing assistant functionality in a modular and scalable way.

Cherry Studio acts as an MCP client host, managing connections to multiple MCP servers of varying transport types and capabilities. Core services handle server lifecycle, tool discovery and execution, caching, and built-in MCP server implementations.

For deep technical details, architecture, server lifecycle, tool execution, and built-in servers, see the following child pages:
- [MCP Architecture](#6.1)
- [MCP Server Management](#6.2)
- [MCP Tools and Execution](#6.3)
- [MCP Prompts, Resources and Built-in Servers](#6.4)

Sources:  
[src/main/ai/mcp/McpRuntimeService.ts:1-47](),  
[src/main/services/codeCli/CodeCliService.ts:79-82]()

---

## Overview

### MCP Role in Cherry Studio

Cherry Studio integrates MCP to connect AI assistants with external capabilities through MCP servers. The `McpRuntimeService` manages these server connections and client lifecycles, abstracting the underlying transport protocols and ensuring robust communication with the servers.

The system supports various transport mechanisms including:

- Stdio (local processes)
- SSE (Server-Sent Events)
- Streamable HTTP
- InMemory (for testing and built-in servers)

The runtime service manages communication, authentication (including OAuth flows), and request dispatch to tools exposed by MCP servers.

Discovered tools from MCP servers are cataloged and normalized by `McpCatalogService`. Tool schemas are validated and made available for assistant tool selection and usage during sessions.

Separately, managed Command Line Interface (CLI) tools such as Claude Code and developer utilities are integrated through the `CodeCliService`. This service manages installation, synchronization, and configuration of these CLI tools as MCP server clients, seamlessly bridging them into the MCP ecosystem.

### Bridging Natural Language to Code Entities

The MCP integration represents a bridge from the user’s natural language workspace into structured code entities and external tools. The following diagram captures the key components linking user interface elements, runtime services, tool catalogs, server management, and MCP transport layers:

```mermaid
graph TB
  subgraph "Natural Language Space"
    UserUI["Settings UI & Assistant Sessions"]
  end

  subgraph "Code Entity Space"
    Runtime["McpRuntimeService"]
    Catalog["McpCatalogService"]
    Servers["McpServerService"]
    CliTools["CodeCliService"]
  end

  subgraph "MCP Transport Layer"
    Stdio["StdioClientTransport"]
    SSE["SSEClientTransport"]
    HTTP["StreamableHTTPClientTransport"]
    InMemory["InMemoryMcpServer"]
  end

  UserUI --> Catalog
  UserUI --> CliTools
  Runtime --> Catalog
  Catalog --> Servers
  Runtime --> Stdio
  Runtime --> SSE
  Runtime --> HTTP
  Runtime --> InMemory
```

This illustrates how the high-level natural language interface and assistant sessions interact with MCP runtime and tool catalogs, which in turn communicate with MCP servers via various transport mechanisms. CLI tools are integrated as special MCP server clients managed by the CLI service.

Sources:  
[src/main/ai/mcp/McpRuntimeService.ts:1-47](),  
[src/main/services/codeCli/CodeCliService.ts:79-82]()

---

## Core Subsystems and Child Pages

### 6.1 MCP Architecture

This segment covers the MCP protocol internals, transport implementations, client lifecycle management, and the MCP bridge server architecture.

- MCP transports support Stdio, SSE, Streamable HTTP, and in-memory communication to accommodate diverse server runtimes.
- The `McpRuntimeService` maintains client instances, connection state, authentication, and tool execution.
- The MCP bridge acts as a multiplexer between multiple clients and internal systems, handling cancellations, progress, and error recovery.

For a deep dive into protocol details, connection management, and transport layers, see:  
[MCP Architecture](#6.1)

Sources:  
[src/main/ai/mcp/McpRuntimeService.ts:60-132](),  
[src/main/ai/mcp/__tests__/McpRuntimeService.test.ts:59-132]()

---

### 6.2 MCP Server Management

This area manages the lifecycle and configuration of MCP servers including initialization, stopping, and restarting servers.

- The `McpServerService` manages server CRUD and maintains server metadata.
- `McpCatalogService` handles catalog refresh for tools, prompts, and resources, managing caching and consistency.
- Server configuration UI enables user management of commands, environment, and transport settings.
- Synchronization with MCP providers and distribution of DXT (dynamic executable tools) servers are handled here, enabling cloud sync and updates.

For server lifecycle workflows, caching policies, and configuration UI, see:  
[MCP Server Management](#6.2)

Sources:  
[src/main/ai/mcp/McpRuntimeService.ts:15-20](),  
[src/main/ai/mcp/McpCatalogService.ts:78-81]()

---

### 6.3 MCP Tools and Execution

This component governs discovery and execution of MCP tools with detailed focus on:

- Tool discovery from MCP servers and unique tool wire ID mapping (`buildMcpToolWireId`).
- Tool input/output schema validation using Zod.
- Standardized request options, timeout policies, and cancellation support.
- Progress event streaming as the tool executes, allowing responsive UI feedback.
- Permission and approval systems controlling which tools can be invoked given context rules and source policies (`isMcpToolDisabledBySource`).

Below is a diagram linking tool naming, ID mapping, and validation bridging natural language tool references to protocol wire IDs and validation schemas:

```mermaid
graph LR
  subgraph "Natural Language Space"
    ServerID["Server ID"]
    ToolName["User Tool Name"]
  end

  subgraph "Code Entity Space"
    WireIDMapper["buildMcpToolWireId(serverId, toolName)"]
    PayloadValidator["McpCallToolPayloadSchema"]
  end

  subgraph "Protocol Wire Space"
    WireID["mcp__{serverId}__{toolName}"]
  end

  ServerID & ToolName --> WireIDMapper
  WireIDMapper --> WireID
  WireID --> PayloadValidator
```

For full detail on request lifecycle, progress, and execution semantics, see:  
[MCP Tools and Execution](#6.3)

Sources:  
[src/main/ai/mcp/McpRuntimeService.ts:96-103](),  
[src/main/ai/mcp/McpCatalogService.ts:15-16]()

---

### 6.4 MCP Prompts, Resources and Built-in Servers

Cherry Studio supports MCP prompt and resource APIs which enable:

- Listing and fetch of prompts and resources provided by MCP servers.
- Built-in MCP servers implemented in-process for common tasks:
  - Filesystem access for file-based tools.
  - Memory server for agent/global state.
  - Web browser automation.
  - Knowledge lookup and search.

An internal caching strategy helps reduce redundant remote fetches, and the built-in servers act as foundational MCP capabilities linked seamlessly to the MCP architecture.

For APIs, built-in server implementations, and cache policies, see:  
[MCP Prompts, Resources and Built-in Servers](#6.4)

Sources:  
[src/main/ai/mcp/McpRuntimeService.ts:1-30]()

---

# Summary

MCP integration in Cherry Studio is a comprehensive, modular system bridging LLM assistants with external and local capabilities. It encompasses transport support, server lifecycle management, tool discovery and execution, and built-in resource/ prompt servers—all under a consistent protocol and runtime handled primarily by `McpRuntimeService`, `McpCatalogService`, and the `CodeCliService`.

Refer to the child pages for detailed technical and implementation specifics on each major MCP subsystem.

---

