<!-- source: DeepWiki mcp.deepwiki.com · repo langchain-ai/langchain · page 3 langchain v1: Agents and Middleware · fetched 2026-11-19 -->

# langchain v1: Agents and Middleware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/langchain_v1/langchain/agents/__init__.py](libs/langchain_v1/langchain/agents/__init__.py)
- [libs/langchain_v1/langchain/agents/factory.py](libs/langchain_v1/langchain/agents/factory.py)
- [libs/langchain_v1/langchain/agents/middleware/__init__.py](libs/langchain_v1/langchain/agents/middleware/__init__.py)
- [libs/langchain_v1/langchain/agents/middleware/context_editing.py](libs/langchain_v1/langchain/agents/middleware/context_editing.py)
- [libs/langchain_v1/langchain/agents/middleware/todo.py](libs/langchain_v1/langchain/agents/middleware/todo.py)
- [libs/langchain_v1/langchain/agents/middleware/tool_selection.py](libs/langchain_v1/langchain/agents/middleware/tool_selection.py)
- [libs/langchain_v1/langchain/agents/middleware/types.py](libs/langchain_v1/langchain/agents/middleware/types.py)
- [libs/langchain_v1/langchain/agents/structured_output.py](libs/langchain_v1/langchain/agents/structured_output.py)
- [libs/langchain_v1/tests/unit_tests/agents/model.py](libs/langchain_v1/tests/unit_tests/agents/model.py)
- [libs/langchain_v1/tests/unit_tests/agents/test_react_agent.py](libs/langchain_v1/tests/unit_tests/agents/test_react_agent.py)
- [libs/langchain_v1/tests/unit_tests/agents/test_response_format.py](libs/langchain_v1/tests/unit_tests/agents/test_response_format.py)

</details>



Purpose and Scope: This page provides an overview of the `langchain_v1` package (`libs/langchain_v1/`), which introduces a modern, LangGraph-backed agent execution engine. It covers the `create_agent` factory, the composable middleware framework, structured output handling, and unified model/embedding initialization.

As a parent page, this document offers a high-level architectural view. For deep technical details, implementation specifics, and advanced configurations, refer to the following child pages:
- [Agent Factory and Structured Output](#3.1)
- [Middleware Framework](#3.2)
- [Tool Node and Model/Embedding Initialization](#3.3)

---

## Architecture Overview

The `langchain_v1` package bridges high-level agent orchestrations with robust state graph execution primitives. The core entry point is `create_agent`, which compiles a state graph containing model request handling, middleware interceptors, and tool execution nodes [libs/langchain_v1/langchain/agents/factory.py:1-72]().

Title: "AgentExecutionGraphArchitecture"
```mermaid
graph TD
    NL["UserInput"] --> AGF["create_agent"]
    AGF --> SG["StateGraph"]
    SG --> MC["ModelCallAndWrapModelCall"]
    SG --> TN["ToolNode"]
    MC --> LLM["BaseChatModel"]
    TN --> BT["BaseTool"]
```
Sources: [libs/langchain_v1/langchain/agents/factory.py:30-36](), [libs/langchain_v1/langchain/agents/middleware/types.py:20-30]()

---

## 3.1. Agent Factory and Structured Output

The `create_agent` factory function is the primary interface for creating agents with middleware support [libs/langchain_v1/langchain/agents/factory.py:1-72](). It compiles a `StateGraph` that manages the interaction between the chat model and multiple tools, maintaining conversation state and handling runtime context like checkpointers and stores.

Structured output support is a key feature [libs/langchain_v1/langchain/agents/structured_output.py:29-104](). By specifying a `response_format`, users can enforce strong validation and structured parsing of model outputs into target schemas such as Pydantic models, dataclasses, TypedDicts, or JSON schemas. Under the hood, the factory adapts the model and tools to either use provider-native structured output or a tool-calling strategy where structured output is handled as tool calls validated against the provided schema.

For an in-depth guide on graph construction, agent state schema, response formats, runtime injection, and direct return modes, see the child page: [Agent Factory and Structured Output](#3.1).

Sources: [libs/langchain_v1/langchain/agents/factory.py:1-72](), [libs/langchain_v1/langchain/agents/structured_output.py:29-104]()

---

## 3.2. Middleware Framework

The `langchain_v1` middleware system allows modular extension and interception of agent behavior at both the model call and tool call stages [libs/langchain_v1/langchain/agents/middleware/types.py:43-66](). Middleware components subclass `AgentMiddleware` and register hooks using decorators such as `wrap_model_call` and `wrap_tool_call`. These hooks intercept calls, allowing transformations, augmentations, retries, error handling, and more.

Title: "MiddlewareCallStackComposition"
```mermaid
graph LR
    MR["ModelRequest"] --> OMW["OuterMiddlewareWrapModelCall"]
    OMW --> IMW["InnerMiddlewareWrapModelCall"]
    IMW --> LLMCall["BaseChatModelCall"]
    LLMCall --> MRsp["ModelResponse"]
```
Sources: [libs/langchain_v1/langchain/agents/middleware/types.py:43-66](), [libs/langchain_v1/langchain/agents/middleware/__init__.py:1-100](), [libs/langchain_v1/langchain/agents/middleware/todo.py:1-144]()

Several middleware implementations provide sophisticated capabilities, including context summarization (`SummarizationMiddleware`), task planning (`TodoListMiddleware`), dynamic tool selection (`LLMToolSelectorMiddleware`), model fallbacks (`ModelFallbackMiddleware`), and PII redaction (`PIIMiddleware`).

For detailed documentation on middleware types, hook configurations, specializations, composition patterns, and contextual state management, see [Middleware Framework](#3.2).

Sources: [libs/langchain_v1/langchain/agents/middleware/types.py:43-66](), [libs/langchain_v1/langchain/agents/middleware/__init__.py:1-100]()

---

## 3.3. Tool Node and Model/Embedding Initialization

Within the compiled agent execution graph, tools are represented as `ToolNode` instances [libs/langchain_v1/langchain/agents/factory.py:30-36](). These nodes handle execution semantics including argument injection, async dispatch, tool call lifecycle management, and error transformation into structured `ToolMessage` objects.

Title: "ToolExecutionSemantics"
```mermaid
graph LR
    TN["ToolNode"] --> BT["BaseTool"]
    BT --> TR["ToolExecutionResult"]
    TR --> TM["ToolMessage"]
```
Sources: [libs/langchain_v1/langchain/agents/factory.py:30-36](), [libs/langchain_v1/langchain/agents/middleware/todo.py:1-23]()

In parallel, `langchain_v1` unifies model and embedding initialization via functions like `init_chat_model` [libs/langchain_v1/langchain/agents/factory.py:71-72]() and core initialization patterns. These factory utilities abstract over underlying providers and configurations, harmonizing model instantiation across platforms.

For comprehensive implementation details on tool node semantics and unified initialization utilities, see [Tool Node and Model/Embedding Initialization](#3.3).

Sources: [libs/langchain_v1/langchain/agents/factory.py:71-72]()

---

### Summary Table of Main Concepts

| Component                 | Role and Description                                                                                  | Code References                                |
|---------------------------|-----------------------------------------------------------------------------------------------------|-----------------------------------------------|
| `create_agent`            | Factory to create agents; builds StateGraph with integrated middleware and tool nodes.               | `libs/langchain_v1/langchain/agents/factory.py` |
| `StateGraph`              | Graph execution engine managing states, transitions, and runnable components like models/tools.      | `libs/langchain_v1/langchain/agents/factory.py` |
| `AgentMiddleware`         | Base class and hook decorators for intercepting model and tool calls; composable middleware layers. | `libs/langchain_v1/langchain/agents/middleware/types.py` |
| `ToolNode`                | Node representing tool execution including argument injection and error handling.                    | `libs/langchain_v1/langchain/agents/factory.py` |
| `init_chat_model`         | Unified factory function initializing chat models with provider configuration abstractions.          | `libs/langchain_v1/langchain/chat_models/__init__.py` |
| Structured Output Support | Enables validation and parsing of model outputs into schemas (Pydantic, dataclasses, TypedDicts).   | `libs/langchain_v1/langchain/agents/structured_output.py` |

Sources: [libs/langchain_v1/langchain/agents/factory.py:1-72](), [libs/langchain_v1/langchain/agents/middleware/types.py:43-66]()

---

## Bridging Natural Language Space to Code Entities

Title: "NaturalLanguageToCodeEntityMapping"
```mermaid
graph TD
    NLU["UserInputIntent"] --> AgentFactory["create_agent"]
    AgentFactory --> GraphExec["StateGraphExecution"]
    GraphExec --> MiddlewareWrap["MiddlewareHooks"]
    MiddlewareWrap --> ModelCallHandler["WrapModelCallAndModelRequest"]
    MiddlewareWrap --> ToolCallHandler["WrapToolCallAndToolCallRequest"]
    ModelCallHandler --> ChatModel["BaseChatModel"]
    ToolCallHandler --> ToolNodeExec["ToolNodeExecution"]
    ToolNodeExec --> BaseTool["BaseTool"]
    BaseTool --> ToolAction["ToolInvocationAndResponse"]
```
Sources: [libs/langchain_v1/langchain/agents/factory.py:1-72](), [libs/langchain_v1/langchain/agents/middleware/types.py:43-66]()

Title: "MiddlewareInterfaceAndDecoratorRouting"
```mermaid
graph LR
    AgentMiddlewareInterface["AgentMiddleware"] --> WrapModelCallHook["WrapModelCallDecorator"]
    AgentMiddlewareInterface --> WrapToolCallHook["WrapToolCallDecorator"]
    WrapModelCallHook --> MiddlewareComposition["MiddlewareCompositionLogic"]
    MiddlewareComposition --> ModelCallExecution["ModelCallExecution"]
    WrapToolCallHook --> ToolCallExecution["ToolCallExecution"]
    MiddlewareComposition --> TracePolicy["TracePolicySupport"]
```
Sources: [libs/langchain_v1/langchain/agents/middleware/types.py:43-66](), [libs/langchain_v1/langchain/agents/middleware/_trace_policy.py:1-50]()

---

# Summary

`langchain_v1` represents a modern, extensible approach to building agents powered by state graph execution and middleware. The unified `create_agent` factory simplifies agent setup while enabling rich structured output parsing and flexible runtime injection. The middleware system provides powerful interception points for runtime behaviors, safety, editing, and tool orchestration.

For detailed guidance on each feature, consult the child pages linked above:
- [Agent Factory and Structured Output](#3.1)
- [Middleware Framework](#3.2)
- [Tool Node and Model/Embedding Initialization](#3.3)

Sources: [libs/langchain_v1/langchain/agents/factory.py:1-72](), [libs/langchain_v1/langchain/agents/middleware/types.py:43-66]()

---

