<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/spring-ai-alibaba · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/secret-check.yml](.github/workflows/secret-check.yml)
- [COMMITTERS.md](COMMITTERS.md)
- [GOVERNANCE.md](GOVERNANCE.md)
- [PMC_MEMBERS.md](PMC_MEMBERS.md)
- [README.md](README.md)
- [docs/imgs/governance.png](docs/imgs/governance.png)
- [docs/imgs/graphworkflow.png](docs/imgs/graphworkflow.png)
- [docs/imgs/saa-architecture.png](docs/imgs/saa-architecture.png)
- [docs/imgs/spring-ai-alibaba-ecosystem.png](docs/imgs/spring-ai-alibaba-ecosystem.png)
- [docs/imgs/wechat-account.jpg](docs/imgs/wechat-account.jpg)
- [examples/chatbot/pom.xml](examples/chatbot/pom.xml)
- [examples/deepresearch/pom.xml](examples/deepresearch/pom.xml)
- [examples/documentation/pom.xml](examples/documentation/pom.xml)
- [examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/advanced/MultiAgentExample.java](examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/advanced/MultiAgentExample.java)
- [examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/tutorials/AgentsExample.java](examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/tutorials/AgentsExample.java)
- [pom.xml](pom.xml)
- [spring-ai-alibaba-agent-framework/pom.xml](spring-ai-alibaba-agent-framework/pom.xml)
- [spring-ai-alibaba-bom/pom.xml](spring-ai-alibaba-bom/pom.xml)
- [spring-ai-alibaba-studio/README.md](spring-ai-alibaba-studio/README.md)
- [spring-ai-alibaba-studio/agent-chat-ui/README.md](spring-ai-alibaba-studio/agent-chat-ui/README.md)

</details>



Spring AI Alibaba is a production-ready framework for building stateful, multi-agent AI applications with graph-based workflow orchestration. It provides both high-level agent development APIs (`ReactAgent`, `FlowAgent` types) and low-level graph runtime capabilities (`StateGraph`, `CompiledGraph`) for constructing complex AI workflows integrated with Alibaba Cloud services.

This page provides an overview of the project purpose, architecture, and core capabilities. For architectural details, see [Architecture and Ecosystem](#1.1). For information about project structure, see [Project Structure and Module Organization](#1.2). For fundamental concepts and terminology, see [Core Concepts and Terminology](#1.3). To get started building your first agent, see [Getting Started](#1.4).

Sources: [README.md:1-166](), [pom.xml:17-63]()

## Project Purpose and Scope

Spring AI Alibaba addresses the challenge of building **long-running, stateful AI applications** that require:

- **Multi-agent coordination**: Orchestrating multiple AI agents with different capabilities (sequential, parallel, routing patterns).
- **Workflow orchestration**: Managing complex execution flows with conditional routing, parallel execution, and state persistence via `StateGraph`.
- **Production readiness**: Built-in context engineering, observability, human-in-the-loop support, and checkpoint-based resumption.
- **Integration flexibility**: Support for multiple LLM providers (DashScope, OpenAI, DeepSeek, ZhiPuAI), tool protocols (MCP), and agent communication patterns (A2A).

The framework consists of two primary layers: **Graph Core** (low-level workflow runtime) and **Agent Framework** (high-level agent development APIs), plus supporting modules for Spring Boot integration, visualization, and tooling.

Sources: [README.md:21-33](), [pom.xml:86-89]()

## System Architecture

The following diagram shows the core Maven modules and their relationships:

```mermaid
graph TB
    subgraph "Maven Modules"
        BOM["spring-ai-alibaba-bom<br/>Bill of Materials<br/>Version Management"]
        GraphCore["spring-ai-alibaba-graph-core<br/>Graph Runtime & Workflow Engine"]
        AgentFW["spring-ai-alibaba-agent-framework<br/>ReactAgent, FlowAgent APIs"]
        Studio["spring-ai-alibaba-studio<br/>Chat UI & Debugging"]
        Sandbox["spring-ai-alibaba-sandbox<br/>Code Execution Environment"]
        
        subgraph "Spring Boot Starters"
            StarterA2A["starter-a2a-nacos<br/>Agent Communication"]
            StarterConfig["starter-config-nacos<br/>Dynamic Configuration"]
            StarterObs["starter-graph-observation<br/>Observability"]
            StarterNodes["starter-builtin-nodes<br/>Graph Nodes"]
            StarterAgentScope["starter-agentscope<br/>AgentScope Integration"]
        end
    end
    
    subgraph "External Dependencies"
        SpringAI["spring-ai-bom<br/>v1.1.2"]
        SpringAIExt["spring-ai-alibaba-extensions-bom<br/>v1.1.2.2<br/>DashScopeChatModel, etc."]
        SpringBoot["spring-boot-dependencies<br/>v3.5.8"]
        DashScope["dashscope-sdk-java<br/>v2.15.1"]
        A2ASDK["a2a-java-sdk<br/>v0.2.5.Beta2"]
        MCPSDK["mcp-bom<br/>v0.14.0"]
        Nacos["nacos-client<br/>v3.1.0"]
    end
    
    AgentFW -->|depends on| GraphCore
    Studio -->|uses| AgentFW
    StarterA2A -->|provides| A2ASDK
    StarterConfig -->|provides| Nacos
    StarterObs -->|observes| GraphCore
    
    AgentFW -.->|imports| SpringAI
    AgentFW -.->|imports| SpringAIExt
    AgentFW -.->|uses| DashScope
    AgentFW -.->|integrates| MCPSDK
    
    BOM -.->|manages versions| AgentFW
    BOM -.->|manages versions| GraphCore
    BOM -.->|manages versions| Studio
    BOM -.->|manages versions| StarterA2A
    BOM -.->|manages versions| StarterConfig
```

**Module Hierarchy**:

| Module | Artifact ID | Description | Key Classes |
|--------|------------|-------------|-------------|
| **Graph Core** | `spring-ai-alibaba-graph-core` | Workflow runtime engine | `StateGraph`, `CompiledGraph`, `NodeExecutor`, `OverAllState` |
| **Agent Framework** | `spring-ai-alibaba-agent-framework` | High-level agent APIs | `ReactAgent`, `SequentialAgent`, `ParallelAgent`, `LlmRoutingAgent` |
| **Studio** | `spring-ai-alibaba-studio` | Chat UI (Next.js + backend) | `StudioApplication`, embedded at `/chatui/index.html` |
| **Sandbox** | `spring-ai-alibaba-sandbox` | Code execution environment | `SandboxAwareTool`, `RuntimeFunctionToolCallback` |
| **BOM** | `spring-ai-alibaba-bom` | Dependency management | Bill of Materials for version consistency |

Sources: [pom.xml:50-63](), [pom.xml:86-157](), [spring-ai-alibaba-bom/pom.xml:90-140](), [spring-ai-alibaba-agent-framework/pom.xml:47-52]()

## Core Agent Framework Architecture

The following diagram bridges the natural language concepts to actual code entities, specifically focusing on the `ReactAgent` and `Graph Core` relationship:

```mermaid
graph TB
    subgraph "Agent Layer (Code Space)"
        ReactAgent["ReactAgent.builder()<br/>com.alibaba.cloud.ai.graph.agent.ReactAgent"]
        AgentLlmNode["AgentLlmNode<br/>com.alibaba.cloud.ai.graph.agent.node.AgentLlmNode"]
        AgentToolNode["AgentToolNode<br/>com.alibaba.cloud.ai.graph.agent.node.AgentToolNode"]
        
        subgraph "Interceptors & Hooks"
            ModelInterceptor["ModelInterceptor"]
            ToolInterceptor["ToolInterceptor"]
            AgentHook["AgentHook"]
        end
    end
    
    subgraph "Graph Runtime (Code Space)"
        StateGraph["StateGraph<br/>com.alibaba.cloud.ai.graph.StateGraph"]
        CompiledGraph["CompiledGraph<br/>com.alibaba.cloud.ai.graph.CompiledGraph"]
        NodeExecutor["NodeExecutor<br/>com.alibaba.cloud.ai.graph.executor.NodeExecutor"]
        OverAllState["OverAllState<br/>com.alibaba.cloud.ai.graph.OverAllState"]
        GraphRunnerContext["GraphRunnerContext"]
    end
    
    ReactAgent -->|uses| StateGraph
    ReactAgent -->|contains| AgentLlmNode
    ReactAgent -->|contains| AgentToolNode
    
    StateGraph -->|compiles to| CompiledGraph
    CompiledGraph -->|executes via| NodeExecutor
    NodeExecutor -->|manages| OverAllState
    NodeExecutor -->|uses| GraphRunnerContext
    
    AgentLlmNode -->|calls| ModelInterceptor
    AgentToolNode -->|calls| ToolInterceptor
```

**Key Code Symbols**:

- **`ReactAgent.builder()`**: Entry point for creating ReAct (Reasoning + Acting) agents.
- **`StateGraph.addNode()` / `.addEdge()`**: Graph construction API.
- **`CompiledGraph.invoke()` / `.stream()`**: Execution methods for workflows.
- **`NodeExecutor.execute()`**: Polymorphic implementation for node execution logic.
- **`AgentLlmNode`**: Handles LLM interaction, prompt rendering, and message augmentation.
- **`AgentToolNode`**: Manages parallel or sequential tool execution.

Sources: [README.md:21-33](), [spring-ai-alibaba-agent-framework/pom.xml:47-52](), [examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/advanced/MultiAgentExample.java:101-124]()

## Core Capabilities

### Multi-Agent Orchestration Patterns

Spring AI Alibaba provides built-in `FlowAgent` types for common orchestration patterns:

- **Sequential Pattern**: `SequentialAgent` executes agents in a predefined order where output of one becomes input for the next [examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/advanced/MultiAgentExample.java:119-124]().
- **Parallel Pattern**: `ParallelAgent` runs multiple agents concurrently with configurable `MergeStrategy` [examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/advanced/MultiAgentExample.java:224-229]().
- **Routing Pattern**: `LlmRoutingAgent` uses an LLM to decide which sub-agent to invoke based on agent descriptions [examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/advanced/MultiAgentExample.java:26-28]().
- **Loop Pattern**: `LoopAgent` performs iterative execution until a specific condition is met.

Sources: [README.md:29-35](), [examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/advanced/MultiAgentExample.java:95-230]()

### Graph-Based Workflow Runtime

The **Graph Core** module (`spring-ai-alibaba-graph-core`) provides the foundational runtime with:

- **State Management**: `OverAllState` for sharing data across nodes with configurable merge strategies.
- **Checkpoint System**: Persistence for resumption via `CheckpointSaver` (Memory, Redis, Postgres, FileSystem).
- **Streaming Support**: Real-time execution monitoring using Reactor `Flux`.
- **Parallel Execution**: Support for parallel nodes and concurrency control.

Sources: [README.md:31-33](), [pom.xml:52]()

### Context Engineering and Hooks

Built-in hooks for production-ready context management are integrated into the `ReactAgent` lifecycle, including:

- **Human-in-the-loop**: Support for pausing workflows for human approval or input.
- **Context Compaction**: Managing long-running conversation history.
- **Model & Tool Limits**: Guardrails for call limits and retry logic.

Sources: [README.md:41-43]()

## Build and Version Information

**Current Version**: `1.1.2.2` [pom.xml:89]()

**Key Dependencies**:
- **Spring AI**: `1.1.2` [pom.xml:99]()
- **Spring Boot**: `3.5.8` [pom.xml:101]()
- **DashScope SDK**: `2.15.1` [pom.xml:105]()
- **A2A SDK**: `0.2.5.Beta2` [pom.xml:156]()
- **MCP SDK**: `0.14.0` [pom.xml:154]()

**Requirements**:
- Java 17+ [pom.xml:92]()
- Maven 3.x (wrapper provided)

Sources: [pom.xml:86-160]()

## Quick Start (Chatbot)

The framework includes a chatbot example in `examples/chatbot` [README.md:64-71]().

```bash
# Set your API Key
export AI_DASHSCOPE_API_KEY=your-api-key

# Run the chatbot example
./mvnw -pl examples/chatbot spring-boot:run
```
Access the chat UI at `http://localhost:8080/chatui/index.html` [README.md:88]().

Sources: [README.md:55-92]()

## Next Steps

- For detailed architecture explanation, see [Architecture and Ecosystem](#1.1).
- For module structure and dependencies, see [Project Structure and Module Organization](#1.2).
- For terminology definitions, see [Core Concepts and Terminology](#1.3).
- To build your first agent, see [Getting Started](#1.4).

---

