<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/spring-ai-alibaba · extra page Built-in Interceptors · fetched 2026-11-19 -->

# Built-in Interceptors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/AgentHook.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/AgentHook.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/Hook.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/Hook.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/ModelHook.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/ModelHook.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/shelltool/ShellToolAgentHook.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/shelltool/ShellToolAgentHook.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/skills/SkillsAgentHook.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/skills/SkillsAgentHook.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/modelretry/ModelRetryInterceptor.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/modelretry/ModelRetryInterceptor.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/skills/SkillsInterceptor.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/skills/SkillsInterceptor.java)
- [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/AgentSkillsTest.java](spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/AgentSkillsTest.java)
- [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/interceptors/ModelRetryInterceptorTest.java](spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/interceptors/ModelRetryInterceptorTest.java)
- [spring-ai-alibaba-agent-framework/src/test/resources/skills/grouped-tools-test/SKILL.md](spring-ai-alibaba-agent-framework/src/test/resources/skills/grouped-tools-test/SKILL.md)
- [spring-ai-alibaba-agent-framework/src/test/resources/skills/pdf-extractor/SKILL.md](spring-ai-alibaba-agent-framework/src/test/resources/skills/pdf-extractor/SKILL.md)
- [spring-ai-alibaba-agent-framework/src/test/resources/skills/pdf-extractor/scripts/extract_pdf.py](spring-ai-alibaba-agent-framework/src/test/resources/skills/pdf-extractor/scripts/extract_pdf.py)

</details>



This page documents the built-in interceptor implementations provided by the Spring AI Alibaba framework. These interceptors provide ready-to-use logic for common AI agent requirements such as reliability, context engineering, and dynamic capability discovery.

## Overview

The Spring AI Alibaba framework provides an interceptor chain architecture for wrapping LLM calls and tool executions. Built-in interceptors implement the `ModelInterceptor` or `ToolInterceptor` interfaces to provide cross-cutting concerns like:

1.  **Reliability**: Handling network flakiness and transient model errors.
2.  **Context Engineering**: Dynamically modifying prompts and available tools based on the conversation state.
3.  **Capability Discovery**: Implementing progressive disclosure of agent "Skills".

## ModelRetryInterceptor

The `ModelRetryInterceptor` handles retryable exceptions during model calls, such as network timeouts, I/O errors, or specific failure messages returned by the LLM provider [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/modelretry/ModelRetryInterceptor.java:31-42]().

### Implementation Details
The interceptor wraps the `ModelCallHandler` and uses a loop to attempt the call multiple times. It supports exponential backoff to avoid overwhelming the provider during outages.

*   **Retryable Exceptions**: By default, it retries on I/O errors, connection timeouts, and handshake failures [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/modelretry/ModelRetryInterceptor.java:153-162]().
*   **Message-based Retry**: It can also detect exceptions captured within the message text. If `AgentLlmNode` catches an exception, it may return an `AssistantMessage` starting with "Exception:", which this interceptor parses to trigger a retry [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/modelretry/ModelRetryInterceptor.java:80-85]().
*   **Backoff Logic**: It calculates delay using `currentDelay * backoffMultiplier`, capped by `maxDelay` [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/modelretry/ModelRetryInterceptor.java:98-142]().

### Configuration Parameters
| Parameter | Default | Description |
| :--- | :--- | :--- |
| `maxAttempts` | 3 | Maximum number of attempts including the first call [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/modelretry/ModelRetryInterceptor.java:170]() |
| `initialDelay` | 1000ms | Initial delay before the first retry [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/modelretry/ModelRetryInterceptor.java:171]() |
| `maxDelay` | 30000ms | Maximum delay cap for exponential backoff [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/modelretry/ModelRetryInterceptor.java:172]() |
| `backoffMultiplier` | 2.0 | Multiplier applied to the delay after each failure [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/modelretry/ModelRetryInterceptor.java:173]() |

**Sources:** [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/modelretry/ModelRetryInterceptor.java:43-148](), [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/interceptors/ModelRetryInterceptorTest.java:33-149]()

## SkillsInterceptor

The `SkillsInterceptor` implements a "progressive disclosure" pattern for agent capabilities. Instead of overloading the system prompt with every available tool, it injects a lightweight list of "Skills" and dynamically provides tools only when the LLM expresses intent to use a specific skill.

### Data Flow and Progressive Disclosure

```mermaid
graph TD
    Request["ModelRequest"]
    Registry["SkillRegistry (listAll)"]
    
    Sub1["1. Extract read_skill calls"]
    Sub2["2. Fetch grouped tools"]
    Sub3["3. Enhance System Message"]
    
    Request --> Sub1
    Registry --> Sub1
    
    Sub1 -->|"skill_name"| Sub2
    Sub2 -->|"dynamicToolCallbacks"| Sub3
    
    Sub3 --> ModifiedRequest["Modified ModelRequest<br/>(with Skill Prompt + Tools)"]
    
    ModifiedRequest --> ModelCall["ModelCallHandler.call()"]
```

### Key Functions
1.  **System Prompt Enhancement**: It uses `SkillPromptConstants.buildSkillsPrompt` to inject a skill list (name, description, path) into the system message [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/skills/SkillsInterceptor.java:141-142]().
2.  **Dynamic Tool Injection**: It scans previous `AssistantMessage` instances for `read_skill` tool calls. If found, it maps the requested skill name to a set of `groupedTools` and adds them to the `ModelRequest`'s `dynamicToolCallbacks` [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/skills/SkillsInterceptor.java:125-139]().

**Sources:** [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/skills/SkillsInterceptor.java:47-154](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/skills/SkillsAgentHook.java:127-133]()

## Skills Integration via Hooks

While interceptors can be registered manually, the `SkillsAgentHook` provides a high-level abstraction that automatically configures the `SkillsInterceptor` and necessary tools.

### Skill Entity Mapping

```mermaid
classDiagram
    class SkillsAgentHook {
        +SkillRegistry skillRegistry
        +Map groupedTools
        +beforeAgent(state, config)
        +getModelInterceptors()
        +getTools()
    }
    class SkillsInterceptor {
        +SkillRegistry skillRegistry
        +interceptModel(request, handler)
    }
    class ReadSkillTool {
        +READ_SKILL : String
        +createReadSkillToolCallback()
    }
    class SkillRegistry {
        <<interface>>
        +listAll()
        +get(name)
        +reload()
    }

    SkillsAgentHook --> SkillsInterceptor : "creates via getModelInterceptors()"
    SkillsAgentHook --> SkillRegistry : "manages"
    SkillsAgentHook --> ReadSkillTool : "provides tool via getTools()"
    SkillsInterceptor ..> SkillRegistry : "queries for prompt building"
```

### SkillsAgentHook Lifecycle
1.  **Initialization**: Wraps a `SkillRegistry` (e.g., `FileSystemSkillRegistry` or `ClasspathSkillRegistry`) [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/skills/SkillsAgentHook.java:85-96]().
2.  **Pre-Agent Execution**: Optionally reloads skills from the registry in `beforeAgent` if `autoReload` is enabled [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/skills/SkillsAgentHook.java:103-114]().
3.  **Interceptor Provision**: Returns an instance of `SkillsInterceptor` via `getModelInterceptors()` [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/skills/SkillsAgentHook.java:127-133]().
4.  **Tool Provision**: Provides the `read_skill` tool which allows the LLM to read the full `SKILL.md` content of a specific skill [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/skills/SkillsAgentHook.java:136-138]().

**Sources:** [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/skills/SkillsAgentHook.java:38-154](), [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/AgentSkillsTest.java:95-165]()

## ShellToolAgentHook

The `ShellToolAgentHook` is a specialized hook for managing the lifecycle of a `ShellTool2` session, ensuring the shell environment is initialized and cleaned up correctly around agent execution [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/shelltool/ShellToolAgentHook.java:41-44]().

### Features
*   **Session Management**: Calls `ShellSessionManager.initialize(config)` before the agent starts and `ShellSessionManager.cleanup(config)` after it finishes [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/shelltool/ShellToolAgentHook.java:78-117]().
*   **Tool Injection**: Implements `ToolInjection` to extract a `ShellTool2` instance from a `ToolCallback` using reflection, allowing it to manage the session of tools provided externally [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/shelltool/ShellToolAgentHook.java:125-179]().

**Sources:** [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/shelltool/ShellToolAgentHook.java:46-210]()

## Interceptor Collection and Execution

Interceptors are integrated into the `ReactAgent` graph via specialized nodes.

### Chain Execution Flow

```mermaid
sequenceDiagram
    participant Node as AgentLlmNode
    participant Chain as InterceptorChain
    participant Int1 as ModelRetryInterceptor
    participant Int2 as SkillsInterceptor
    participant Handler as BaseModelCallHandler

    Node->>Chain: chainModelInterceptors(interceptors, baseHandler)
    Chain-->>Node: wrappedHandler
    Node->>Int1: interceptModel(request, next)
    Int1->>Int2: interceptModel(request, next)
    Int2->>Handler: call(modifiedRequest)
    Handler-->>Int2: ModelResponse
    Int2-->>Int1: ModelResponse (Enhanced Prompt)
    Int1-->>Node: ModelResponse (Retried if I/O Error)
```

**Sources:** [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/Hook.java:89-118](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/AgentHook.java:25-37]()

## Code Entity Reference

| Class | Type | Primary Responsibility |
| :--- | :--- | :--- |
| `ModelRetryInterceptor` | `ModelInterceptor` | Exponential backoff and retry logic for LLM calls [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/modelretry/ModelRetryInterceptor.java:43]() |
| `SkillsInterceptor` | `ModelInterceptor` | Dynamic prompt enhancement and tool injection [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/skills/SkillsInterceptor.java:94]() |
| `SkillsAgentHook` | `AgentHook` | Orchestrates SkillRegistry, Interceptors, and Tools [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/skills/SkillsAgentHook.java:76]() |
| `ShellToolAgentHook` | `AgentHook` | Manages ShellSession lifecycle for terminal tools [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/shelltool/ShellToolAgentHook.java:46]() |

**Sources:** [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/modelretry/ModelRetryInterceptor.java:1-148](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/skills/SkillsInterceptor.java:1-154](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/skills/SkillsAgentHook.java:1-154]()

---

