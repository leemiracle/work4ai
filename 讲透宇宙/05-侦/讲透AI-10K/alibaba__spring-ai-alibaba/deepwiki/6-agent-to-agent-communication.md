<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/spring-ai-alibaba · page 6 Agent-to-Agent Communication · fetched 2026-11-19 -->

# Agent-to-Agent Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [examples/deepresearch/src/main/java/com/alibaba/cloud/ai/examples/deepresearch/DeepResearchAgent.java](examples/deepresearch/src/main/java/com/alibaba/cloud/ai/examples/deepresearch/DeepResearchAgent.java)
- [examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/advanced/ContextEngineeringExample.java](examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/advanced/ContextEngineeringExample.java)
- [examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/advanced/RAGExample.java](examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/advanced/RAGExample.java)
- [examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/advanced/a2a/A2AAgentConfig.java](examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/advanced/a2a/A2AAgentConfig.java)
- [examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/advanced/a2a/A2AExample.java](examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/advanced/a2a/A2AExample.java)
- [examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/advanced/a2a/README.md](examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/advanced/a2a/README.md)
- [examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/tutorials/mcp/RemoteMcpToolsApplication.java](examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/tutorials/mcp/RemoteMcpToolsApplication.java)
- [examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/tutorials/mcp/RemoteMcpToolsExample.java](examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/tutorials/mcp/RemoteMcpToolsExample.java)
- [examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/tutorials/mcp/RemoteMcpToolsExampleController.java](examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/tutorials/mcp/RemoteMcpToolsExampleController.java)
- [examples/documentation/src/main/resources/application.yml](examples/documentation/src/main/resources/application.yml)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/a2a/A2aNodeActionWithConfig.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/a2a/A2aNodeActionWithConfig.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/a2a/A2aRemoteAgent.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/a2a/A2aRemoteAgent.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/Interceptor.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/Interceptor.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/InterceptorChain.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/InterceptorChain.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/ModelInterceptor.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/ModelInterceptor.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/ModelResponse.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/ModelResponse.java)
- [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/a2a/A2aNodeActionWithConfigTests.java](spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/a2a/A2aNodeActionWithConfigTests.java)
- [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/a2a/A2aRemoteAgentTests.java](spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/a2a/A2aRemoteAgentTests.java)
- [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/a2a/Issue3608ReproductionTest.java](spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/a2a/Issue3608ReproductionTest.java)
- [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/node/AgentToolNodeParallelCancellationTest.java](spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/node/AgentToolNodeParallelCancellationTest.java)

</details>



## Overview

Agent-to-Agent (A2A) communication enables distributed multi-agent architectures in Spring AI Alibaba, where agents can discover and invoke each other across process and network boundaries. This is a key component of the Integration Layer, provided by the `spring-ai-alibaba-starter-a2a-nacos` module.

The A2A protocol is an HTTP-based standard that defines:
- **Agent metadata format** (`AgentCard` from `io.a2a.spec` package) [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/a2a/A2aRemoteAgent.java:27-28]()
- **Communication endpoints** (`/.well-known/agent.json` for discovery, `/a2a/message` for invocation) [examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/advanced/a2a/README.md:16-16]()
- **JSON-RPC message format** for request/response [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/a2a/A2aNodeActionWithConfig.java:447-502]()
- **Server-Sent Events (SSE)** for streaming responses [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/a2a/A2aNodeActionWithConfig.java:207-308]()

Additionally, Spring AI Alibaba integrates the **Model Context Protocol (MCP)**, allowing agents to dynamically fetch and use tools from remote MCP servers.

Sources: [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/a2a/A2aRemoteAgent.java:27-57](), [examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/advanced/a2a/README.md:1-23](), [examples/documentation/src/main/resources/application.yml:13-53]()

## System Architecture

The A2A system enables agents to communicate across network boundaries. Local `ReactAgent` instances can be exposed as A2A servers, while remote agents are accessed through `A2aRemoteAgent` proxy instances. MCP integration further extends this by allowing agents to call external tools via standardized MCP clients.

**A2A and MCP Communication Architecture**

```mermaid
graph TB
    subgraph "Local_Application_A"
        ReactAgentA["ReactAgent<br/>(data_analysis_agent)"]
        A2AServer["A2A_Server<br/>/.well-known/agent.json<br/>/a2a/message"]
    end
    
    subgraph "Service_Registry_Nacos"
        Nacos["Nacos_Registry<br/>AgentCard_Storage<br/>MCP_Server_Discovery"]
    end
    
    subgraph "Local_Application_B"
        A2aRemoteAgent["A2aRemoteAgent<br/>Proxy"]
        McpClient["McpClient<br/>(MCP_SDK)"]
        AgentCardProvider["AgentCardProvider"]
    end

    subgraph "Remote_Services"
        McpServer["Remote_MCP_Server<br/>(Tools: 12306, Amap)"]
    end
    
    ReactAgentA --> A2AServer
    A2AServer -->|"Register AgentCard"| Nacos
    AgentCardProvider -->|"Query AgentCard"| Nacos
    A2aRemoteAgent -->|"A2A Protocol"| A2AServer
    McpClient -->|"MCP Protocol (SSE/HTTP)"| McpServer
    McpClient -.->|"Discover Endpoint"| Nacos
```

Sources: [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/a2a/A2aRemoteAgent.java:34-111](), [examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/tutorials/mcp/RemoteMcpToolsExample.java:105-117](), [examples/documentation/src/main/resources/application.yml:14-53]()

## A2A Protocol Architecture

The A2A protocol defines how agents describe themselves and how they are invoked.

- **AgentCard**: A metadata structure containing the agent's name, description, capabilities (like streaming support), and provider info. [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/a2a/A2aRemoteAgent.java:173-176]()
- **JSON-RPC over HTTP**: Requests are sent as POST payloads to `/a2a/message`. [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/a2a/A2aNodeActionWithConfig.java:107-108]()
- **Service Registry**: Nacos is used to store and discover these `AgentCard` records via properties like `spring.ai.alibaba.a2a.nacos.server-addr`. [examples/documentation/src/main/resources/application.yml:13-23]()

For details, see [A2A Protocol Architecture](#6.1).

## A2aRemoteAgent Implementation

`A2aRemoteAgent` is the client-side proxy. It implements the `BaseAgent` interface and can be used in any multi-agent flow (Sequential, Parallel, etc.).

- **A2aNodeActionWithConfig**: The internal node action that handles the JSON-RPC request/response logic, supporting both sync and streaming modes. [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/a2a/A2aNodeActionWithConfig.java:60-95]()
- **Builder Pattern**: Configured via `A2aRemoteAgent.builder()`, allowing customization of `instruction`, `streaming`, and `shareState`. [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/a2a/A2aRemoteAgent.java:113-206]()
- **SubGraph Integration**: Can be converted to a node using `.asNode()`, implementing the `SubGraphNode` interface. [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/a2a/A2aRemoteAgent.java:88-97]()

For details, see [A2aRemoteAgent Implementation](#6.2).

## Service Discovery with Nacos

Service discovery allows agents to find each other dynamically without hardcoded URLs.

- **Nacos Registry**: When `spring.ai.alibaba.a2a.nacos.registry.enabled` is true, local agents are registered to Nacos. [examples/documentation/src/main/resources/application.yml:22-23]()
- **AgentCardProvider**: Used by the client to query Nacos for a specific agent's `AgentCard`. [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/a2a/A2aRemoteAgent.java:178-181]()
- **AgentLoader**: Automatically exposes local `ReactAgent` beans as A2A endpoints based on metadata defined in `server.card`. [examples/documentation/src/main/resources/application.yml:26-34]()

For details, see [Service Discovery with Nacos](#6.3).

## A2A Streaming Communication

A2A supports real-time streaming of agent responses using Server-Sent Events (SSE).

- **AsyncGenerator**: Used to manage the asynchronous stream of `NodeOutput` from the remote server. [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/a2a/A2aNodeActionWithConfig.java:24-25]()
- **Streaming JSON-RPC**: The protocol supports a streaming mode where chunks of the response are sent as they are generated. [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/a2a/A2aNodeActionWithConfig.java:100-104]()
- **Backpressure**: Managed via Project Reactor's `Flux` integration within `toFlux` method. [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/a2a/A2aNodeActionWithConfig.java:138-144]()

For details, see [A2A Streaming Communication](#6.4).

## Model Context Protocol (MCP) Integration

The Model Context Protocol (MCP) allows agents to connect to external tool providers (MCP Servers) using a standardized client.

- **McpClient SDK**: Integration with `io.modelcontextprotocol` for SSE and Streamable HTTP transports. [examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/tutorials/mcp/RemoteMcpToolsExample.java:30-36]()
- **Tool Conversion**: Remote MCP tools (defined in `McpSchema.Tool`) are converted to Spring AI `ToolCallback` instances. [examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/tutorials/mcp/RemoteMcpToolsExample.java:115-116]()
- **Spring Boot Starter**: The `mcp-client` configuration in `application.yml` enables auto-discovery of remote tools like `amap-maps` or `12306-mcp`. [examples/documentation/src/main/resources/application.yml:36-53]()

For details, see [Model Context Protocol Integration](#6.5).

## Component Mapping: Natural Language to Code

**Bridging Concepts to Code Entities**

```mermaid
graph TB
    subgraph "A2A_Space"
        RemoteProxy["A2aRemoteAgent<br/>(A2aRemoteAgent.java:34)"]
        RPC_Handler["A2aNodeActionWithConfig<br/>(A2aNodeActionWithConfig.java:60)"]
        Discovery["AgentCardProvider<br/>(A2aRemoteAgent.java:131)"]
    end
    
    subgraph "MCP_Space"
        McpClient_Code["McpClient / McpSyncClient<br/>(RemoteMcpToolsExample.java:30-31)"]
        McpTransport["HttpClientSseClientTransport<br/>(RemoteMcpToolsExample.java:32)"]
        ToolMapper["fetchMcpTools()<br/>(RemoteMcpToolsExample.java:135)"]
    end

    subgraph "Registry_Space"
        RegistryProps["spring.ai.alibaba.a2a.nacos.registry<br/>(application.yml:22)"]
        DiscoveryProps["spring.ai.alibaba.a2a.nacos.discovery<br/>(application.yml:20)"]
    end

    RemoteProxy --> RPC_Handler
    Discovery --> RegistryProps
    McpClient_Code --> McpTransport
    ToolMapper --> McpClient_Code
```

**Code Reference Table:**

| Component | Code Entity | File Path |
|-----------|-------------|-----------|
| A2A Proxy | `A2aRemoteAgent` | [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/a2a/A2aRemoteAgent.java:34-34]() |
| A2A Node Logic | `A2aNodeActionWithConfig` | [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/a2a/A2aNodeActionWithConfig.java:60-60]() |
| MCP Sync Client | `McpSyncClient` | [examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/tutorials/mcp/RemoteMcpToolsExample.java:31-31]() |
| MCP Tool Fetching | `fetchMcpTools()` | [examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/tutorials/mcp/RemoteMcpToolsExample.java:135-135]() |
| A2A Builder | `A2aRemoteAgent.Builder` | [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/a2a/A2aRemoteAgent.java:113-113]() |

Sources: [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/a2a/A2aRemoteAgent.java:1-235](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/a2a/A2aNodeActionWithConfig.java:1-127](), [examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/tutorials/mcp/RemoteMcpToolsExample.java:1-151](), [examples/documentation/src/main/resources/application.yml:1-60]()

---

