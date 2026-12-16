<!-- source: DeepWiki mcp.deepwiki.com · repo symgraph/GhidrAssistMCP · page 4 MCP Resources & Prompts · fetched 2026-11-16 -->

# MCP Resources & Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java](src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java)
- [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java](src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java)

</details>



This section provides an overview of the two non-tool primitives in the Model Context Protocol (MCP) supported by GhidrAssistMCP: **Resources** and **Prompts**. While Tools allow an AI to perform actions or mutate the program, Resources provide a way to expose static or structured data, and Prompts offer pre-configured analysis workflows that inject relevant program context into the LLM's conversation.

## Overview of Non-Tool Primitives

GhidrAssistMCP implements the MCP specification's support for data retrieval and templated interaction through the `McpResource` and `McpPrompt` interfaces. These are managed by the `GhidrAssistMCPBackend` [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:81-82]().

### Resource vs. Prompt vs. Tool

| Feature | MCP Tool | MCP Resource | MCP Prompt |
| :--- | :--- | :--- | :--- |
| **Purpose** | Execute actions/queries | Provide static/computed data | Pre-built LLM workflows |
| **Interaction** | Function call with arguments | URI-based lookup | Template selection |
| **State** | Can be destructive/mutating | Read-only | Context-injecting |
| **Addressing** | Tool Name (e.g., `get_code`) | URI (e.g., `ghidra://program/...`) | Prompt Name |

## MCP Resources

Resources in GhidrAssistMCP follow a standardized URI scheme to allow LLMs to "read" specific parts of a Ghidra program as if they were files or web pages. The primary URI scheme used is `ghidra://program/{name}/{resource_type}`.

The `McpResourceRegistry` handles the registration and resolution of these URIs [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:90-91](). Built-in resources include high-level metadata such as:
*   **Program Info**: General binary metadata.
*   **Function Lists**: A manifest of all functions in the program.
*   **Imports/Exports**: External dependencies and public symbols.
*   **Strings & Segments**: Memory layout and embedded string data.

For technical details on URI pattern matching and the `McpResource` interface, see **[MCP Resources](#4.1)**.

## MCP Prompts

Prompts are reusable templates that help the AI assistant perform complex reverse engineering tasks. Instead of the user manually copying and pasting code, a Prompt automatically gathers the necessary context (like the current function's decompiler output or cross-references) and formats it into a structured request for the LLM.

The `McpPromptRegistry` manages these templates [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:94-95](). Standard workflows include:
*   **Analyze Function**: General purpose analysis of logic.
*   **Identify Vulnerability**: Security-focused audit of a function.
*   **Trace Data Flow**: Tracking how data moves through the binary.

For details on how prompts receive program context and the list of available templates, see **[MCP Prompts](#4.2)**.

## System Interaction Diagram

The following diagram illustrates how the `GhidrAssistMCPBackend` bridges the gap between the Natural Language Space (MCP Client) and the Code Entity Space (Ghidra Program) using Resources and Prompts.

### Context Resolution Architecture
```mermaid
graph TD
    subgraph "Natural Language Space (MCP Client)"
        A["LLM / AI Assistant"]
        B["Resource URI (ghidra://...)"]
        C["Prompt Selection"]
    end

    subgraph "GhidrAssistMCP System"
        D["GhidrAssistMCPServer"]
        E["GhidrAssistMCPBackend"]
        F["McpResourceRegistry"]
        G["McpPromptRegistry"]
    end

    subgraph "Code Entity Space (Ghidra)"
        H["Program (Listing/Decompiler)"]
        I["Function (Address/Name)"]
        J["Symbol Table"]
    end

    A -->|GET Resource| B
    B --> D
    D --> E
    E --> F
    F -->|Resolve URI| H

    A -->|USE Prompt| C
    C --> D
    D --> E
    E --> G
    G -->|Inject Context| I
    G -->|Query Symbols| J
```
**Sources:** [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:81-95](), [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java:120-125]()

## Registration Logic

Both primitives are registered during the initialization of the `GhidrAssistMCPBackend`. The server then exposes these capabilities to the client during the MCP `initialize` handshake.

### Component Mapping
```mermaid
classDiagram
    class GhidrAssistMCPBackend {
        -McpResourceRegistry resourceRegistry
        -McpPromptRegistry promptRegistry
        +registerBuiltinResources()
        +registerBuiltinPrompts()
    }
    class McpResource {
        <<interface>>
        +getUriPattern()
        +readContent(Program, Map)
    }
    class McpPrompt {
        <<interface>>
        +getName()
        +generatePrompt(Program, Map)
    }
    GhidrAssistMCPBackend *-- McpResource : manages
    GhidrAssistMCPBackend *-- McpPrompt : manages
```
**Sources:** [src/main/java/ghidrassistmcp/GhidrAssistMCPBackend.java:81-96](), [src/main/java/ghidrassistmcp/GhidrAssistMCPServer.java:120-125]()

### Related Pages
*   **[MCP Resources](#4.1)**: Deep dive into the resource system, MIME types, and URI templates.
*   **[MCP Prompts](#4.2)**: Detailed catalog of analysis workflows and context injection strategies.

---

