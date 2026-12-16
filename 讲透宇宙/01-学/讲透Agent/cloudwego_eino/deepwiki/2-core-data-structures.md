<!-- source: DeepWiki mcp.deepwiki.com · repo cloudwego/eino · page 2 Core Data Structures · fetched 2026-11-13 -->

# Core Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/model/callback_extra.go](components/model/callback_extra.go)
- [schema/message.go](schema/message.go)
- [schema/message_test.go](schema/message_test.go)

</details>





## Purpose and Scope

This document provides a high-level overview of the fundamental data types and schemas that flow through the Eino system. These core structures form the foundation for conversational AI interactions, templating, tool invocations, stream processing, and advanced agentic protocols.

The core data structures are primarily defined in the `schema` package and are categorized into several functional areas:
- **Message Schema**: Conversational data, roles, multimodal inputs/outputs, and tool calls. For details, see [Message Schema](#2.1).
- **Message Formatting and Templating**: Rendering templates with variables using multiple template engines. For details, see [Message Formatting and Templating](#2.2).
- **Tool Schema and Parameters**: Defining tool interfaces and parameters compatible with OpenAPI and JSON Schema. For details, see [Tool Schema and Parameters](#2.3).
- **Stream Processing**: Stream readers and chunk concatenation functions for automatic stream handling. For details, see [Stream Processing](#2.4).
- **AgenticMessage Protocol**: Advanced message schemas supporting reasoning blocks, multi-tool workflows, and model-specific extensions. For details, see [AgenticMessage Protocol](#2.5).

Sources: [schema/message.go:1-120](), [schema/agentic_message.go:1-83](), [schema/tool.go:1-143]()

---

## Core Data Categories Overview

Eino organizes its data structures into distinct categories to support modular LLM application development:

| Category | Key Structures | Primary File | Purpose |
|----------|---------------|--------------|---------|
| **Message System** | `Message`, `RoleType`, `ToolCall` | [schema/message.go:92-145]() | Represents standard conversational exchanges and tool interactions. |
| **Agentic Protocol** | `AgenticMessage`, `ContentBlock`, `AgenticRoleType` | [schema/agentic_message.go:63-100]() | Advanced protocol for reasoning, MCP tools, and multimodal agent workflows. |
| **Message Formatting**| `MessagesTemplate`, `FormatType` | [schema/message.go:96-106]() | Defines how messages are rendered using engines like GoTemplate or Jinja2. |
| **Tool Definitions** | `ToolInfo`, `ParamsOneOf`, `ParameterInfo` | [schema/tool.go:128-143]() | Defines tool interfaces, parameters, and validation schemas. |
| **Stream Processing** | `StreamReader[T]`, `ConcatMessages` | [schema/message.go:40-48]() | Handling of streaming chunks and their reconstruction into complete objects. |

Sources: [schema/message.go:40-145](), [schema/agentic_message.go:38-100](), [schema/tool.go:31-143]()

---

## Message System Architecture

The Message system is the central data structure for all conversational interactions. It supports both standard LLM interactions and the structured `AgenticMessage` protocol.

### Diagram: Message System Code-to-Concept Mapping

```mermaid
graph TB
    subgraph "Code Entity Space: schema/message.go & agentic_message.go"
        Message["struct Message"]
        AgenticMessage["struct AgenticMessage"]
        RoleType["type RoleType string"]
        AgenticRoleType["type AgenticRoleType string"]
        ContentBlock["struct ContentBlock"]
        ToolCall["struct ToolCall"]
        
        Message --> RoleType
        Message --> ToolCall
        AgenticMessage --> AgenticRoleType
        AgenticMessage --> ContentBlock
    end
    
    subgraph "Natural Language Space"
        UserRole["User role"]
        AssistantRole["Assistant role"]
        ToolResult["Tool execution result"]
        Reasoning["Model internal reasoning"]
        MCP["MCP Tool Protocol"]
    end
    
    RoleType -.-> UserRole
    AgenticRoleType -.-> AssistantRole
    ToolCall -.-> ToolResult
    ContentBlock -.-> Reasoning
    ContentBlock -.-> MCP
```

For detailed specifications on the `Message` struct, roles, multimodal inputs, and tool calls, see [Message Schema](#2.1). For advanced agentic workflows involving reasoning and content blocks, see [AgenticMessage Protocol](#2.5).

Sources: [schema/message.go:108-120](), [schema/agentic_message.go:38-83]()

---

## Tool System Architecture

The Tool system defines how external functions are described and validated. It includes support for standard tool calling, parameter schemas, and tool choice configuration.

### Diagram: Tool Schema to OpenAPI Mapping

```mermaid
graph TB
    subgraph "Code Entity Space: schema/tool.go"
        ToolInfo["struct ToolInfo"]
        ParamsOneOf["struct ParamsOneOf"]
        ParameterInfo["struct ParameterInfo"]
        ToJSONSchema["func ToJSONSchema()"]
        DataType["type DataType string"]
        ToolChoice["type ToolChoice string"]
        
        ToolInfo --> ParamsOneOf
        ParamsOneOf --> ParameterInfo
        ParamsOneOf --> ToJSONSchema
        ParameterInfo --> DataType
    end
    
    subgraph "Natural Language Space"
        ToolDesc["Tool description and identity"]
        ArgSchema["Argument definitions"]
        OpenAPI["OpenAPI / JSON Schema output"]
        JsonTypes["Data type enumeration"]
        ForcedChoice["Forced tool calling rules"]
    end
    
    ToolInfo -.-> ToolDesc
    ParameterInfo -.-> ArgSchema
    ToJSONSchema -.-> OpenAPI
    DataType -.-> JsonTypes
    ToolChoice -.-> ForcedChoice
```

For complete documentation on parameter definitions, `ToolInfo`, and OpenAPI conversion, see [Tool Schema and Parameters](#2.3).

Sources: [schema/tool.go:31-65](), [schema/tool.go:121-143]()

---

## Stream Processing and Concatenation

Eino provides robust stream processing capabilities via `StreamReader[T]` and an automatic chunk concatenation mechanism. The framework registers concatenation functions for messages, message arrays, agentic messages, and tool results during package initialization [schema/message.go:40-48]().

For detailed mechanics on stream readers, concatenation algorithms, and stream handling throughout the framework, see [Stream Processing](#2.4).

Sources: [schema/message.go:40-48](), [schema/message_test.go:60-126]()

---

## Message Formatting and Templating

Eino decouples prompt definition from variable injection using the `MessagesTemplate` and `AgenticMessagesTemplate` interfaces. It supports multiple templating engines via `FormatType`, including `FString`, `GoTemplate`, and `Jinja2` [schema/message.go:96-106](). Templates also support dynamic message list placeholders.

For details on rendering templates with variables, see [Message Formatting and Templating](#2.2).

Sources: [schema/message.go:96-106](), [schema/message_test.go:30-58]()

---

