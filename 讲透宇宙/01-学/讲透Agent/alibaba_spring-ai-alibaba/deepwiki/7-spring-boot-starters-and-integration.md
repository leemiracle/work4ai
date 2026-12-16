<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/spring-ai-alibaba · page 7 Spring Boot Starters and Integration · fetched 2026-11-13 -->

# Spring Boot Starters and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spring-ai-alibaba-agent-framework/README.md](spring-ai-alibaba-agent-framework/README.md)
- [spring-ai-alibaba-graph-core/README.md](spring-ai-alibaba-graph-core/README.md)
- [spring-ai-alibaba-graph-core/pom.xml](spring-ai-alibaba-graph-core/pom.xml)
- [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/GraphLifecycleListener.java](spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/GraphLifecycleListener.java)
- [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/action/InterruptableAction.java](spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/action/InterruptableAction.java)
- [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/observation/GraphObservationLifecycleListener.java](spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/observation/GraphObservationLifecycleListener.java)
- [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/observation/metric/SpringAiAlibabaObservationMetricAttributes.java](spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/observation/metric/SpringAiAlibabaObservationMetricAttributes.java)
- [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/serializer/plain_text/jackson/GenericMapDeserializer.java](spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/serializer/plain_text/jackson/GenericMapDeserializer.java)
- [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/serializer/plain_text/jackson/JacksonDeserializer.java](spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/serializer/plain_text/jackson/JacksonDeserializer.java)
- [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/serializer/plain_text/jackson/JacksonStateSerializer.java](spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/serializer/plain_text/jackson/JacksonStateSerializer.java)
- [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/serializer/plain_text/jackson/SpringAIJacksonStateSerializer.java](spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/serializer/plain_text/jackson/SpringAIJacksonStateSerializer.java)
- [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/serializer/plain_text/jackson/ZhiPuAIAssistantMessageHandler.java](spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/serializer/plain_text/jackson/ZhiPuAIAssistantMessageHandler.java)
- [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/serializer/std/SpringAIStateSerializer.java](spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/serializer/std/SpringAIStateSerializer.java)
- [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/serializer/std/ZhiPuAIAssistantMessageSerializer.java](spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/serializer/std/ZhiPuAIAssistantMessageSerializer.java)
- [spring-ai-alibaba-graph-core/src/test/java/com/alibaba/cloud/ai/graph/DurationAndChatResponseSerializationTest.java](spring-ai-alibaba-graph-core/src/test/java/com/alibaba/cloud/ai/graph/DurationAndChatResponseSerializationTest.java)
- [spring-ai-alibaba-graph-core/src/test/java/com/alibaba/cloud/ai/graph/EdgeCaseSerializationTest.java](spring-ai-alibaba-graph-core/src/test/java/com/alibaba/cloud/ai/graph/EdgeCaseSerializationTest.java)
- [spring-ai-alibaba-graph-core/src/test/java/com/alibaba/cloud/ai/graph/GraphResponseSerializationRoundTripTest.java](spring-ai-alibaba-graph-core/src/test/java/com/alibaba/cloud/ai/graph/GraphResponseSerializationRoundTripTest.java)
- [spring-ai-alibaba-graph-core/src/test/java/com/alibaba/cloud/ai/graph/InnerClassSerializationTest.java](spring-ai-alibaba-graph-core/src/test/java/com/alibaba/cloud/ai/graph/InnerClassSerializationTest.java)
- [spring-ai-alibaba-graph-core/src/test/java/com/alibaba/cloud/ai/graph/NormalizationSideEffectsTest.java](spring-ai-alibaba-graph-core/src/test/java/com/alibaba/cloud/ai/graph/NormalizationSideEffectsTest.java)
- [spring-ai-alibaba-graph-core/src/test/java/com/alibaba/cloud/ai/graph/checkpoint/savers/PostgresSaverTest.java](spring-ai-alibaba-graph-core/src/test/java/com/alibaba/cloud/ai/graph/checkpoint/savers/PostgresSaverTest.java)
- [spring-ai-alibaba-graph-core/src/test/java/com/alibaba/cloud/ai/graph/plain_text/JacksonContainerTypeRecognitionTest.java](spring-ai-alibaba-graph-core/src/test/java/com/alibaba/cloud/ai/graph/plain_text/JacksonContainerTypeRecognitionTest.java)
- [spring-boot-starters/spring-ai-alibaba-starter-config-nacos/pom.xml](spring-boot-starters/spring-ai-alibaba-starter-config-nacos/pom.xml)
- [spring-boot-starters/spring-ai-alibaba-starter-config-nacos/src/main/java/com/alibaba/cloud/ai/agent/nacos/NacosContextHolder.java](spring-boot-starters/spring-ai-alibaba-starter-config-nacos/src/main/java/com/alibaba/cloud/ai/agent/nacos/NacosContextHolder.java)
- [spring-boot-starters/spring-ai-alibaba-starter-config-nacos/src/main/java/com/alibaba/cloud/ai/agent/nacos/NacosOptions.java](spring-boot-starters/spring-ai-alibaba-starter-config-nacos/src/main/java/com/alibaba/cloud/ai/agent/nacos/NacosOptions.java)
- [spring-boot-starters/spring-ai-alibaba-starter-config-nacos/src/main/java/com/alibaba/cloud/ai/agent/nacos/ObservationConfiguration.java](spring-boot-starters/spring-ai-alibaba-starter-config-nacos/src/main/java/com/alibaba/cloud/ai/agent/nacos/ObservationConfiguration.java)
- [spring-boot-starters/spring-ai-alibaba-starter-config-nacos/src/main/java/com/alibaba/cloud/ai/agent/nacos/vo/AgentVO.java](spring-boot-starters/spring-ai-alibaba-starter-config-nacos/src/main/java/com/alibaba/cloud/ai/agent/nacos/vo/AgentVO.java)
- [spring-boot-starters/spring-ai-alibaba-starter-config-nacos/src/main/java/com/alibaba/cloud/ai/agent/nacos/vo/McpServersVO.java](spring-boot-starters/spring-ai-alibaba-starter-config-nacos/src/main/java/com/alibaba/cloud/ai/agent/nacos/vo/McpServersVO.java)
- [spring-boot-starters/spring-ai-alibaba-starter-graph-observation/pom.xml](spring-boot-starters/spring-ai-alibaba-starter-graph-observation/pom.xml)
- [spring-boot-starters/spring-ai-alibaba-starter-graph-observation/src/main/java/com/alibaba/cloud/ai/autoconfigure/graph/GraphObservationAutoConfiguration.java](spring-boot-starters/spring-ai-alibaba-starter-graph-observation/src/main/java/com/alibaba/cloud/ai/autoconfigure/graph/GraphObservationAutoConfiguration.java)
- [spring-boot-starters/spring-ai-alibaba-starter-graph-observation/src/main/java/com/alibaba/cloud/ai/autoconfigure/graph/GraphObservationProperties.java](spring-boot-starters/spring-ai-alibaba-starter-graph-observation/src/main/java/com/alibaba/cloud/ai/autoconfigure/graph/GraphObservationProperties.java)
- [spring-boot-starters/spring-ai-alibaba-starter-graph-observation/src/main/java/com/alibaba/cloud/ai/graph/observation/SpringAiAlibabaChatModelObservationConvention.java](spring-boot-starters/spring-ai-alibaba-starter-graph-observation/src/main/java/com/alibaba/cloud/ai/graph/observation/SpringAiAlibabaChatModelObservationConvention.java)
- [spring-boot-starters/spring-ai-alibaba-starter-graph-observation/src/main/resources/META-INF/spring-configuration-metadata.json](spring-boot-starters/spring-ai-alibaba-starter-graph-observation/src/main/resources/META-INF/spring-configuration-metadata.json)
- [spring-boot-starters/spring-ai-alibaba-starter-graph-observation/src/main/resources/META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports](spring-boot-starters/spring-ai-alibaba-starter-graph-observation/src/main/resources/META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports)
- [spring-boot-starters/spring-ai-alibaba-starter-graph-observation/src/test/java/com/alibaba/cloud/ai/autoconfigure/graph/GraphObservationAutoConfigurationTest.java](spring-boot-starters/spring-ai-alibaba-starter-graph-observation/src/test/java/com/alibaba/cloud/ai/autoconfigure/graph/GraphObservationAutoConfigurationTest.java)

</details>



This page provides a high-level overview of the Spring Boot starter modules available in the Spring AI Alibaba framework. These starters automate the configuration of core components, including multi-agent orchestration, Nacos-based dynamic configuration, observability, and specialized node types.

The framework is designed to be modular, allowing developers to include only the necessary components for their specific AI application requirements.

## Overview of Starters

Spring AI Alibaba provides several specialized starters that extend the base `spring-ai-alibaba-starter-dashscope` or `spring-ai-alibaba-agent-framework` capabilities.

### Code-to-Starter Mapping
The following diagram illustrates how high-level starter modules relate to the underlying core engine and external services.

**Starter to Core Mapping**
```mermaid
graph TD
    subgraph "Spring Boot Application Space"
        APP["@SpringBootApplication"]
    end

    subgraph "Starter Layer"
        S_BUILTIN["spring-ai-alibaba-starter-builtin-nodes"]
        S_NACOS["spring-ai-alibaba-starter-config-nacos"]
        S_OBS["spring-ai-alibaba-starter-graph-observation"]
        S_AGENTSCOPE["spring-ai-alibaba-starter-agentscope"]
    end

    subgraph "Code Entity Space"
        GRAPH_CORE["spring-ai-alibaba-graph-core"]
        AGENT_FW["spring-ai-alibaba-agent-framework"]
        NACOS_SDK["nacos-client"]
    end

    APP --> S_BUILTIN
    APP --> S_NACOS
    APP --> S_OBS

    S_BUILTIN --> AGENT_FW
    S_NACOS --> NACOS_SDK
    S_OBS --> GRAPH_CORE
    S_AGENTSCOPE --> AGENT_FW
```
Sources: [spring-boot-starters/spring-ai-alibaba-starter-config-nacos/pom.xml:111-125](), [spring-boot-starters/spring-ai-alibaba-starter-graph-observation/pom.xml:57-61]()

---

## 7.1 Spring Boot Starters
The project provides a suite of starters to simplify dependency management and auto-configuration.

| Starter Artifact ID | Purpose | Key Dependencies |
|:---|:---|:---|
| `spring-ai-alibaba-starter-config-nacos` | Dynamic configuration of agents, prompts, and models via Nacos. | `nacos-client`, `spring-ai-alibaba-agent-framework` |
| `spring-ai-alibaba-starter-graph-observation` | Enables Micrometer-based tracing and metrics for Graph workflows. | `micrometer-observation`, `spring-ai-alibaba-graph-core` |
| `spring-ai-alibaba-starter-builtin-nodes` | Provides pre-configured nodes like `LlmNode`, `ToolNode`, and `HttpNode`. | `spring-ai-alibaba-agent-framework` |
| `spring-ai-alibaba-starter-agentscope` | Integrates the AgentScope runtime for advanced multi-agent coordination. | `agentscope-runtime` |
| `spring-ai-alibaba-starter-a2a-nacos` | Facilitates Agent-to-Agent communication using Nacos for discovery. | `nacos-discovery` |

For details, see [Spring Boot Starters](#7.1).

---

## 7.2 Builtin Nodes Starter
The `spring-ai-alibaba-starter-builtin-nodes` module provides a library of ready-to-use nodes that can be injected as Spring beans into your `StateGraph`.

*   **LlmNode**: Standard node for LLM interactions.
*   **ToolNode**: Encapsulates tool execution logic.
*   **HumanNode**: Implements the `InterruptableAction` interface for human-in-the-loop approvals.
*   **KnowledgeRetrievalNode**: Simplifies RAG (Retrieval-Augmented Generation) steps.

For details, see [Builtin Nodes Starter](#7.2).
Sources: [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/action/InterruptableAction.java:36-39]()

---

## 7.3 AgentScope Starter
This starter integrates the **AgentScope** runtime into the Spring ecosystem. It allows Spring-managed agents to participate in AgentScope's message-based coordination and handoff patterns. It provides the necessary configuration properties to bridge the two frameworks.

For details, see [AgentScope Starter](#7.3).

---

## 7.4 Nacos Dynamic Configuration
The `spring-ai-alibaba-starter-config-nacos` module enables externalized, dynamic management of AI components. It uses `NacosOptions` to bind properties and supports real-time updates for:

*   **AgentVO**: Agent metadata and workflow definitions.
*   **PromptVO**: Prompt templates that can be updated without restarting the application.
*   **ModelVO**: Dynamic switching of model endpoints or configurations.

**Configuration Entity Relationship**
```mermaid
classDiagram
    class NacosOptions {
        +String serverAddr
        +String namespace
        +String group
    }
    class AgentVO {
        +String agentId
        +String description
        +Map config
    }
    class McpServersVO {
        +List servers
    }
    NacosOptions --> AgentVO : manages
    NacosOptions --> McpServersVO : manages
```
Sources: [spring-boot-starters/spring-ai-alibaba-starter-config-nacos/src/main/java/com/alibaba/cloud/ai/agent/nacos/NacosOptions.java:23-45](), [spring-boot-starters/spring-ai-alibaba-starter-config-nacos/src/main/java/com/alibaba/cloud/ai/agent/nacos/vo/AgentVO.java:20-35]()

For details, see [Nacos Dynamic Configuration](#7.4).

---

## 7.5 Observation and Monitoring
The `spring-ai-alibaba-starter-graph-observation` module provides auto-configuration for the `GraphObservationLifecycleListener`. It integrates with `ObservationRegistry` to provide visibility into graph execution, node transitions, and edge evaluations.

Key features include:
*   **Context Propagation**: Automatically enables `Hooks.enableAutomaticContextPropagation()` for Reactor to ensure observations are maintained across async tool calls.
*   **Observation Handlers**: Registers `GraphObservationHandler`, `GraphNodeObservationHandler`, and `GraphEdgeObservationHandler` when a `MeterRegistry` is present.
*   **Convention Support**: Includes `SpringAiAlibabaChatModelObservationConvention` for standardized AI metrics.

For details, see [Observation and Monitoring](#7.5).
Sources: [spring-boot-starters/spring-ai-alibaba-starter-graph-observation/src/main/java/com/alibaba/cloud/ai/autoconfigure/graph/GraphObservationAutoConfiguration.java:57-85](), [spring-boot-starters/spring-ai-alibaba-starter-graph-observation/src/main/java/com/alibaba/cloud/ai/autoconfigure/graph/GraphObservationAutoConfiguration.java:132-173]()

---

