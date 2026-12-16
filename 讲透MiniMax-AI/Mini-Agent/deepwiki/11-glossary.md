<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/Mini-Agent · page 11 Glossary · fetched 2026-12-14 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mini_agent/agent.py](mini_agent/agent.py)
- [mini_agent/config/config-example.yaml](mini_agent/config/config-example.yaml)
- [mini_agent/llm/anthropic_client.py](mini_agent/llm/anthropic_client.py)
- [mini_agent/tools/mcp_loader.py](mini_agent/tools/mcp_loader.py)
- [mini_agent/tools/skill_loader.py](mini_agent/tools/skill_loader.py)
- [tests/test_markdown_links.py](tests/test_markdown_links.py)
- [tests/test_mcp.py](tests/test_mcp.py)
- [tests/test_skill_loader.py](tests/test_skill_loader.py)

</details>



This glossary defines technical terms, domain concepts, and codebase-specific jargon used within the Mini Agent project. It serves as a reference for onboarding engineers to understand the mapping between high-level agentic concepts and their concrete implementations.

## Core Concepts

### Agent Execution Loop
The iterative process where the agent perceives the current state (message history), reasons about the next action, executes tools, and processes results until a task is completed or a limit is reached [mini_agent/agent.py:45-56]().

### Interleaved Thinking
A capability of the MiniMax M2.5 model where reasoning ("thinking") is produced alongside or before tool calls and final responses. The codebase captures this in the `thinking` field of the `Message` object [mini_agent/schema.py:38-55]() and handles it specifically in the Anthropic client [mini_agent/llm/anthropic_client.py:134-158]().

### Context Management & Summarization
The mechanism for handling LLM context limits. When the estimated token count (calculated via `tiktoken`) exceeds a threshold, the agent performs an internal "Execution Summary" [mini_agent/agent.py:180-192](). This replaces intermediate tool-call chains with a concise summary while preserving user intent and the current system state [mini_agent/agent.py:228-255]().

### Progressive Disclosure
A design pattern used in the **Claude Skills** system. Instead of loading all skill documentation into the system prompt at once, the agent is first given a "Metadata Prompt" containing only skill names and descriptions [mini_agent/tools/skill_loader.py:168-186](). The full skill content is disclosed only when the agent explicitly requests to read the skill's documentation or files [mini_agent/tools/skill_loader.py:119-132]().

---

## Technical Terms & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **ACP** | Agent Communication Protocol. A server implementation for integrating the agent with external editors like Zed or VS Code. | `mini_agent/acp/server.py` |
| **MCP** | Model Context Protocol. A standard for connecting LLMs to external data sources and tools via various transports (STDIO, SSE, HTTP). | [mini_agent/tools/mcp_loader.py:122-140]() |
| **Session Note** | A persistent memory tool that allows the agent to write and read "notes" that persist across different execution turns. | `mini_agent/tools/note_tool.py` |
| **Tool Schema** | The JSON-schema representation of a tool's parameters, required for the LLM to understand how to call it. | [mini_agent/tools/base.py:27-45]() |
| **Thinking Block** | A specific content type in the Anthropic protocol (and MiniMax M2.5) used for chain-of-thought reasoning. | [mini_agent/llm/anthropic_client.py:138-140]() |
| **Workspace** | The root directory where the agent is allowed to perform file operations and execute bash commands. | [mini_agent/agent.py:68-71]() |

---

## Domain Entity Mapping

The following diagram bridges the gap between natural language concepts used in documentation and the actual class entities in the code.

**System Architecture Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent"]
        B["Brain (LLM)"]
        C["Memory"]
        D["Capabilities"]
    end

    subgraph "Code Entity Space"
        A1["class Agent"]
        B1["class LLMClient"]
        B2["class AnthropicClient"]
        C1["class Message (History)"]
        C2["class SessionNoteTool"]
        D1["class Tool"]
        D2["class Skill"]
    end

    A --- A1
    B --- B1
    B1 --- B2
    C --- C1
    C --- C2
    D --- D1
    D --- D2
```
Sources: [mini_agent/agent.py:45-56](), [mini_agent/llm/base.py:15-30](), [mini_agent/schema.py:38-55](), [mini_agent/tools/base.py:48-60](), [mini_agent/tools/skill_loader.py:16-25]()

---

## Tooling & Integration Logic

The tool system is bifurcated into native Python tools, MCP-hosted tools, and Markdown-defined "Skills".

**Tool Execution Flow**
```mermaid
sequenceDiagram
    participant AG as "Agent (agent.py)"
    participant LC as "LLMClient (anthropic_client.py)"
    participant TM as "Tool Map (dict[str, Tool])"
    participant MCP as "MCPServerConnection (mcp_loader.py)"

    AG->>LC: "generate(messages, tools)"
    LC-->>AG: "LLMResponse (with ToolCall)"
    AG->>TM: "Lookup tool by name"
    alt "Is Native Tool"
        AG->>TM: "execute(**kwargs)"
    else "Is MCP Tool"
        AG->>MCP: "session.call_tool(name, arguments)"
    end
    TM-->>AG: "ToolResult"
    AG->>AG: "Append ToolResult to messages"
```
Sources: [mini_agent/agent.py:330-365](), [mini_agent/llm/anthropic_client.py:202-225](), [mini_agent/tools/mcp_loader.py:89-110](), [mini_agent/tools/base.py:62-75]()

---

## Abbreviations

*   **API Base**: The endpoint URL for the LLM provider (e.g., `https://api.minimax.io`) [mini_agent/config/config-example.yaml:20]().
*   **SSE**: Server-Sent Events. One of the transport types supported by the MCP loader for remote tool servers [mini_agent/tools/mcp_loader.py:18-19]().
*   **STDIO**: Standard Input/Output. The default local transport for MCP servers where the agent spawns a child process [mini_agent/tools/mcp_loader.py:180-181]().
*   **YAML Frontmatter**: The configuration block at the top of `SKILL.md` files used to define skill metadata like `name` and `allowed-tools` [mini_agent/tools/skill_loader.py:73-85]().

---
Sources:
- [mini_agent/agent.py:45-255]()
- [mini_agent/llm/anthropic_client.py:134-225]()
- [mini_agent/schema.py:38-55]()
- [mini_agent/tools/base.py:27-75]()
- [mini_agent/tools/mcp_loader.py:18-192]()
- [mini_agent/tools/skill_loader.py:16-190]()
- [mini_agent/config/config-example.yaml:20-25]()