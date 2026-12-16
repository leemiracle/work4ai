<!-- source: DeepWiki mcp.deepwiki.com · repo strands-agents/harness-sdk · page 7 Vended Tools & Plugins · fetched 2026-11-13 -->

# Vended Tools & Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strands-py/src/strands/vended_tools/__init__.py](strands-py/src/strands/vended_tools/__init__.py)
- [strands-py/src/strands/vended_tools/mcp_router/__init__.py](strands-py/src/strands/vended_tools/mcp_router/__init__.py)
- [strands-py/src/strands/vended_tools/mcp_router/mcp_router.py](strands-py/src/strands/vended_tools/mcp_router/mcp_router.py)
- [strands-py/src/strands/vended_tools/mcp_router/types.py](strands-py/src/strands/vended_tools/mcp_router/types.py)
- [strands-py/tests/strands/vended_tools/test_mcp_router.py](strands-py/tests/strands/vended_tools/test_mcp_router.py)
- [strands-ts/src/vended-tools/handoff-to-user/README.md](strands-ts/src/vended-tools/handoff-to-user/README.md)
- [strands-ts/src/vended-tools/handoff-to-user/__tests__/handoff-to-user.test.ts](strands-ts/src/vended-tools/handoff-to-user/__tests__/handoff-to-user.test.ts)
- [strands-ts/src/vended-tools/handoff-to-user/handoff-to-user.ts](strands-ts/src/vended-tools/handoff-to-user/handoff-to-user.ts)
- [strands-ts/src/vended-tools/handoff-to-user/index.ts](strands-ts/src/vended-tools/handoff-to-user/index.ts)
- [strands-ts/src/vended-tools/handoff-to-user/types.ts](strands-ts/src/vended-tools/handoff-to-user/types.ts)
- [strands-ts/src/vended-tools/index.ts](strands-ts/src/vended-tools/index.ts)

</details>



The Strands Agents SDK bundles a collection of pre-built tools and plugins that enable common agent functionalities out-of-the-box (`strands-py`, `strands-ts`). These vended components reduce development overhead by providing tried and tested implementations for interacting with the system environment, executing shell commands, fetching web pages, routing MCP requests, and extending agent behavior through plugins.

This page provides a high-level overview of the vended tools and plugins included in the SDK and points to dedicated child pages for in-depth documentation on each.

- For detailed configuration, sandbox constraints, and tool APIs, see [Vended Tools (shell, bash, file-editor, notebook, web-fetch, handoff-to-user)](#7.1).
- For plugin interfaces, registries, and built-in plugins like `context-offloader`, `goal`, and `skills`, see [Vended Plugins (context-offloader, goal, skills, context-injector)](#7.2).

---

## 1. Vended Tools Overview

Vended tools expose functional capabilities allowing agents to interact directly with their external environment. These include file system manipulation, shell and bash command execution, HTTP requests, bounded sleeping, interactive note-taking, user handoffs, and runtime MCP routing.

```
+---------------------------------------------------------------------------------+
|                                 Vended Tools                                    |
+---------------------+-------------------+-------------------+-------------------+
| System & Execution  | File & Data       | Network & Web     | Flow & Control    |
| - shell / bash      | - file-editor     | - http-request    | - sleep           |
|                     | - notebook        | - web-fetch       | - handoff-to-user |
|                     |                   | - mcp_router      |                   |
+---------------------+-------------------+-------------------+-------------------+
```

They are accessible in TypeScript from `@strands-agents/sdk/vended-tools` and in Python under the `strands.vended_tools` module [strands-py/src/strands/vended_tools/__init__.py:1-36](), [strands-ts/src/vended-tools/index.ts:1-30](). Specialized sandbox-aware variants route execution through isolated containers or remote shells to ensure security.

For details, see [Vended Tools (shell, bash, file-editor, notebook, web-fetch, handoff-to-user)](#7.1).

Sources:
- [strands-py/src/strands/vended_tools/__init__.py:1-50]()
- [strands-ts/src/vended-tools/index.ts:1-30]()

---

## 2. Vended Plugins Overview

Plugins in the Strands SDK extend the agent's functionality by hooking into various lifecycle events, allowing behavior augmentation in response to model calls, tool executions, and state transitions.

Key built-in plugins include:
- **Context-Offloader**: Manages large tool outputs by offloading oversized results to external storage backends (in-memory, file, S3) and replacing them with concise previews and references.
- **Goal**: Implements autonomous goal-oriented iteration by validating agent responses against natural language objectives using an LLM judge.
- **Skills**: Facilitates the composition of specialized skill sets as modular plugin bundles loaded from the filesystem or remote URLs.
- **Context-Injector**: Dynamically injects supplementary context into conversation turns.

For comprehensive architecture, lifecycle integration patterns, and plugin interfaces, see [Vended Plugins (context-offloader, goal, skills, context-injector)](#7.2).

Sources:
- [strands-py/src/strands/vended_plugins/context_offloader/plugin.py:1-100]()

---

## 3. Vended Entity Mapping Diagrams

The following diagrams bridge natural language agent requirements to concrete code entities represented by vended tools and plugins in the SDK.

### Natural Language to Code Entities: Tools & Plugins

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Run a shell command or script"]
        NL2["Edit files on disk"]
        NL3["Pause agent and ask human user"]
        NL4["Track and evaluate agent objectives"]
    end

    subgraph "Code Entity Space (SDK)"
        direction LR
        Tool_Shell["shell (Tool / strands-py/src/strands/vended_tools/shell.py)"]
        Tool_FileEditor["file_editor (Tool / strands-py/src/strands/vended_tools/file_editor.py)"]
        Tool_Handoff["handoff_to_user (Tool / strands-ts/src/vended-tools/handoff-to-user/handoff-to-user.ts)"]
        Plugin_GoalLoop["GoalLoop Plugin (Plugin / strands-py/src/strands/vended_plugins/goal/)"]
    end

    NL1 --> Tool_Shell
    NL2 --> Tool_FileEditor
    NL3 --> Tool_Handoff
    NL4 --> Plugin_GoalLoop
```
Sources:
- [strands-py/src/strands/vended_tools/__init__.py:42-48]()
- [strands-ts/src/vended-tools/handoff-to-user/handoff-to-user.ts:38-52]()

### Agent Tool Execution with Sandbox Isolation

```mermaid
flowchart LR
    AgentLoop["Agent Execution Loop"]
    Tool_Shell["shell Tool"]
    Tool_FileEditor["file_editor Tool"]

    Sandbox["Sandbox Interface"]
    DockerContainer["Docker Container"]
    RemoteSSH["Remote SSH Host"]

    AgentLoop --> Tool_Shell
    AgentLoop --> Tool_FileEditor

    Tool_Shell --> Sandbox
    Tool_FileEditor --> Sandbox

    Sandbox --> DockerContainer
    Sandbox --> RemoteSSH
```
Sources:
- [strands-py/src/strands/vended_tools/__init__.py:3-6]()

---

## Navigation to Child Pages

- For an in-depth guide and API documentation on built-in tools, see **[Vended Tools (shell, bash, file-editor, notebook, web-fetch, handoff-to-user)](#7.1)**.
- For comprehensive details on built-in plugins, see **[Vended Plugins (context-offloader, goal, skills, context-injector)](#7.2)**.

---

