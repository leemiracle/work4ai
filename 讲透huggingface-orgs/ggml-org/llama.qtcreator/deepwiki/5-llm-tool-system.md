<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/llama.qtcreator · page 5 LLM Tool System · fetched 2026-11-18 -->

# LLM Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [tools/factory.h](tools/factory.h)
- [tools/tool.cpp](tools/tool.cpp)
- [tools/tool.h](tools/tool.h)

</details>



The LLM Tool System provides an agentic framework that allows the Assistant to interact directly with the host environment and the Qt Creator IDE. By leveraging a structured registry of specialized tools, the system enables the LLM to perform complex tasks such as reading/writing code, executing builds, and searching the filesystem.

## Architecture Overview

The tool system is built on a decoupled architecture where tools are defined as independent entities and registered into a central factory. This allows `ChatManager` to dynamically instantiate and execute tools based on the LLM's function-calling responses.

### Tool Execution Flow

When the LLM decides to use a tool, it emits a structured JSON response. `ChatManager` parses this request and orchestrates the execution through the following components:

1.  **`Tool` Base Class**: Defines the interface for all executable actions, including metadata for the LLM (JSON schema) and execution logic.
2.  **`ToolFactory`**: A singleton registry that maps tool names (e.g., `"edit_file"`) to their concrete implementations.
3.  **`ChatManager`**: Handles the lifecycle of a tool call, from instantiation via the factory to updating the conversation state with the tool's output.

### System Interaction Diagram

The following diagram illustrates how the "Natural Language Space" (LLM Generation) transitions into "Code Entity Space" (Tool Execution) within the plugin.

```mermaid
sequenceDiagram
    participant LLM as "LLM (llama.cpp server)"
    participant CM as "LlamaCpp::ChatManager"
    participant TF as "LlamaCpp::ToolFactory"
    participant T as "LlamaCpp::Tool Implementation"

    LLM->>CM: SSE Stream (tool_call: "read_file")
    CM->>TF: create("read_file")
    TF-->>CM: std::unique_ptr<Tool>
    CM->>T: run(arguments, callback)
    Note over T: Interacts with Qt Creator APIs<br/>(Core::DocumentManager, etc.)
    T-->>CM: callback(output, success)
    CM->>LLM: Send "role: tool" message with output
```
**Sources:** [llamachatmanager.cpp:1-100](), [tools/factory.h:10-45](), [tools/tool.h:9-39]()

---

## Core Components

### The Tool Base Class
Every tool in the system inherits from the `Tool` abstract base class. This class ensures that the tool provides both the technical requirements for the LLM and the UI requirements for the Chat view.

| Method | Purpose |
| :--- | :--- |
| `name()` | Returns the identifier used in JSON schemas (e.g., `list_dir`). |
| `toolDefinition()` | Returns the JSON schema describing the tool's parameters to the LLM. |
| `oneLineSummary()` | Provides a human-readable string for the `<summary>` tag in the chat UI. |
| `detailsMarkdown()` | Formats the tool's output (e.g., diffs or tables) for the chat display. |
| `run()` | The asynchronous execution logic of the tool. |

**Sources:** [tools/tool.h:9-39](), [tools/tool.cpp:5-13]()

### ToolFactory Registry
The `ToolFactory` manages the availability of tools. Concrete tool implementations register themselves using a creator lambda, typically within their own `.cpp` file to maintain modularity.

```mermaid
classDiagram
    class ToolFactory {
        +instance() ToolFactory$
        +registerCreator(name, lambda)
        +create(name) std::unique_ptr~Tool~
        +creatorsList() QStringList
    }
    class Tool {
        <<interface>>
        +name()*
        +run()*
    }
    ToolFactory "1" o-- "n" Tool : creates
```
**Sources:** [tools/factory.h:10-45]()

---

## Tool Categories

The system divides tools into two primary categories based on their interaction level with the host environment and the IDE.

### Filesystem and Code Tools
These tools provide the LLM with "eyes and hands" on the local filesystem. They allow the assistant to explore the codebase and apply modifications. Key tools include:
*   `readfile_tool`: Retrieves content from specific files.
*   `editfile_tool`: Performs sophisticated file manipulations (insert, replace, delete) and generates diffs.
*   `regexsearch_tool`: Allows the LLM to find patterns across the entire project.

For details on implementation and JSON schemas, see **[Filesystem and Code Tools](#5.1)**.

### Project and IDE Tools
These tools integrate with the Qt Creator `ProjectExplorer` and `Core` systems to understand the project structure and execution state. Key tools include:
*   `list_project_tool`: Enumerates all files currently tracked by the IDE project.
*   `build_project_tool` / `run_project_tool`: Triggers the IDE's build/run pipelines and captures output.
*   `list_issues_tool`: Pulls current compiler errors and warnings into the chat context.

For details on IDE integration points, see **[Project and IDE Tools](#5.2)**.

---

## Summary of Available Tools

The following table lists the tools defined in the codebase and their corresponding source locations.

| Tool Name | Class / File | Description |
| :--- | :--- | :--- |
| `read_file` | `tools/readfile_tool.h` | Read file contents |
| `edit_file` | `tools/editfile_tool.h` | Create/Edit files with diffs |
| `list_dir` | `tools/listdir_tool.h` | List directory contents |
| `regex_search` | `tools/regexsearch_tool.h` | Search codebase via regex |
| `build_project`| `tools/build_project_tool.h` | Trigger Qt Creator build |
| `run_project`  | `tools/run_project_tool.h` | Run project and capture output |
| `ask_user`     | `tools/askuser_tool.h` | Prompt user for clarification |

**Sources:** [CMakeLists.txt:87-100](), [tools/factory.h:35-39]()

---

