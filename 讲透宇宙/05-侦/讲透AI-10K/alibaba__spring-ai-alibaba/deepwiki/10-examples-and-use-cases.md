<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/spring-ai-alibaba · page 10 Examples and Use Cases · fetched 2026-11-19 -->

# Examples and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/secret-check.yml](.github/workflows/secret-check.yml)
- [README.md](README.md)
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



This document describes the example applications provided in the Spring AI Alibaba repository. These examples demonstrate practical usage patterns, framework capabilities, and best practices for building agent-based applications. Each example is a self-contained Spring Boot application that showcases different aspects of the framework, from basic chatbot implementations to complex multi-agent workflows.

For detailed information about specific framework features used in these examples, refer to [Agent Framework](#4) for ReactAgent basics, [Multi-Agent Orchestration](#5) for composition patterns, and [Agent-to-Agent Communication](#6) for distributed agent systems.

---

## Example Applications Overview

The repository provides several categories of examples designed to guide developers from basic integration to complex orchestration.

| Example Category | Location | Primary Focus | Key Technologies |
|-----------------|----------|---------------|------------------|
| Chatbot | `examples/chatbot/` | Basic ReactAgent usage with custom tools | `ReactAgent`, `PythonTool`, Studio UI |
| DeepResearch | `examples/deepresearch/` | Multi-step research workflows | `SequentialAgent`, MCP tools |
| Documentation | `examples/documentation/` | Framework tutorials and API demonstrations | All agent types, hooks, interceptors |
| Multi-Agent Patterns | `examples/multiagent-patterns/` | Orchestration design patterns | `SupervisorAgent`, `ParallelAgent`, `RoutingAgent` |

### Example Dependencies Structure

The following diagram maps the relationship between example projects and the core framework modules.

```mermaid
graph TB
    subgraph "Example_Applications_Space"
        Chatbot["chatbot<br/>ChatbotApplication"]
        DeepResearch["deepresearch<br/>DeepResearchApplication"]
        Documentation["documentation<br/>AgentsExample<br/>MultiAgentExample"]
    end
    
    subgraph "Code_Entity_Space"
        AgentFramework["spring-ai-alibaba-agent-framework<br/>ReactAgent, FlowAgents"]
        GraphCore["spring-ai-alibaba-graph-core<br/>StateGraph, CompiledGraph"]
        Studio["spring-ai-alibaba-studio<br/>Chat UI"]
        DashScopeStarter["spring-ai-alibaba-starter-dashscope<br/>DashScopeChatModel"]
    end
    
    subgraph "Optional_Integration_Space"
        A2AStarter["spring-ai-alibaba-starter-a2a-nacos<br/>A2aRemoteAgent"]
        MCPClient["spring-ai-starter-mcp-client<br/>McpSyncClient"]
        GraalVM["org.graalvm.polyglot<br/>Python execution"]
    end
    
    Chatbot --> AgentFramework
    Chatbot --> Studio
    Chatbot --> DashScopeStarter
    Chatbot --> GraalVM
    
    DeepResearch --> AgentFramework
    DeepResearch --> Studio
    DeepResearch --> DashScopeStarter
    DeepResearch --> MCPClient
    
    Documentation --> AgentFramework
    Documentation --> Studio
    Documentation --> DashScopeStarter
    Documentation --> A2AStarter
    Documentation --> MCPClient
    
    AgentFramework --> GraphCore
```

**Sources:** [examples/chatbot/pom.xml:68-99](), [examples/deepresearch/pom.xml:63-93](), [examples/documentation/pom.xml:65-122](), [pom.xml:50-63]()

---

## 10.1 Chatbot Example

The chatbot example demonstrates fundamental `ReactAgent` usage with custom tool integration and the embedded Studio UI. It serves as the primary "Quick Start" project for the framework.

### Architecture

The following diagram bridges the natural language interaction to the underlying code entities.

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        User["User Input: 'Run python script to calculate PI'"]
    end

    subgraph "Code_Entity_Space"
        Browser["Web Browser<br/>/chatui/index.html"]
        ChatBotAgent["ChatBotAgent<br/>ReactAgent instance"]
        PythonTool["PythonTool<br/>FunctionToolCallback"]
        StudioUI["Embedded Studio UI<br/>spring-ai-alibaba-studio"]
    end
    
    subgraph "System_Runtime_Space"
        DashScope["DashScope API<br/>DashScopeChatModel"]
        GraalVMEngine["GraalVM Engine<br/>org.graalvm.polyglot"]
    end
    
    User --> Browser
    Browser -->|"Chat requests"| StudioUI
    StudioUI -->|"Invokes via REST"| ChatBotAgent
    ChatBotAgent -->|"LLM calls"| DashScope
    ChatBotAgent -->|"Tool execution"| PythonTool
    PythonTool -->|"eval(python code)"| GraalVMEngine
```

**Sources:** [examples/chatbot/pom.xml:86-100](), [README.md:62-92](), [spring-ai-alibaba-studio/README.md:27-41]()

### Key Components

*   **`ChatbotApplication`**: Configures the Spring Boot environment and initializes the `ReactAgent` bean.
*   **PythonTool**: A custom tool implementation using GraalVM Polyglot to execute code safely within the agent's workflow.
*   **Studio UI**: Provides a visual interface accessible at `/chatui/index.html` for interacting with the agent.

For details, see [Chatbot Example](#10.1).

---

## 10.2 Multimodal and Voice Agent Examples

These examples showcase the framework's ability to handle non-text inputs and outputs using DashScope's advanced models.

*   **Multimodal**: Demonstrates `ReactAgent` with image understanding capabilities using `DashScopeChatModel` and multimodal input messages.
*   **Voice Agent**: A WebSocket-based real-time agent that performs speech-to-text (STT) and text-to-speech (TTS) synthesis within a unified workflow.

**Sources:** [README.md:37-40](), [pom.xml:104-105]()

For details, see [Multimodal and Voice Agent Examples](#10.2).

---

## 10.3 Documentation Examples

The `examples/documentation` module contains code snippets used throughout the official website. It covers a wide range of features from basic setup to advanced state management.

### Key Examples

*   **`AgentsExample`**: Demonstrates `ReactAgent` configuration, including `DashScopeChatOptions` [examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/tutorials/AgentsExample.java:94-108]() and custom template rendering with `SaaStTemplateRenderer` [examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/tutorials/AgentsExample.java:205-208]().
*   **`MultiAgentExample`**: Showcases `SequentialAgent`, `ParallelAgent`, and `LlmRoutingAgent` patterns [examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/advanced/MultiAgentExample.java:49-53]().
*   **RAG & Context Engineering**: Examples of document retrieval and hook-based context manipulation.

For details, see [Documentation Examples](#10.3).

---

## 10.4 Multi-Agent Pattern Examples

This category focuses on high-level orchestration patterns implemented using the `FlowAgent` API:
- **Sequential**: Linear task handoff between specialized agents.
- **Parallel**: Concurrent task execution with results merged via `MergeStrategy`.
- **Supervisor**: A central agent coordinating worker agents.
- **Routing**: Dynamic selection of the next agent based on LLM reasoning.

**Sources:** [examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/advanced/MultiAgentExample.java:120-125](), [examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/advanced/MultiAgentExample.java:224-230]()

For details, see [Multi-Agent Pattern Examples](#10.4).

---

## 10.5 OpenManus Community Example

OpenManus demonstrates advanced autonomous agent capabilities:
- **Planning & Execution**: Using `PlanCreator` and `PlanExecutor` for complex task decomposition.
- **Browser Automation**: Integration with `BrowserUseTool` for real-time web research.
- **Dynamic Tool Selection**: Loading tools based on the generated plan.

For details, see [OpenManus Community Example](#10.5).

---

## 10.6 Advanced Patterns and Best Practices

This section synthesizes techniques from across all examples to solve common production challenges:
- **Human-in-the-Loop**: Using `InterruptableAction` to pause workflows for user input.
- **Context Management**: Using `MessagesModelHook` to prune conversation history.
- **Resilience**: Implementing `ModelInterceptor` for automatic retries and fallback logic.

For details, see [Advanced Patterns and Best Practices](#10.6).

---

