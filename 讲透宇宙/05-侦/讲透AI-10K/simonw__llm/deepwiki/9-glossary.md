<!-- source: DeepWiki mcp.deepwiki.com · repo simonw/llm · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/changelog.md](docs/changelog.md)
- [docs/fragments.md](docs/fragments.md)
- [docs/logging.md](docs/logging.md)
- [llm/migrations.py](llm/migrations.py)
- [llm/models.py](llm/models.py)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This page provides a comprehensive technical glossary of codebase-specific terms, core abstractions, data structures, and architectural components within the LLM repository. Each entry defines the conceptual role of the term and points directly to its implementation files, classes, or functions.

---

## Core Abstractions and Data Structures

### Fragment
A reusable piece of text (such as documentation, code files, or remote URLs) that can be referenced multiple times across prompts without duplicating storage in the database [docs/fragments.md:1-5](). Fragments are identified by their content hash and can be loaded via CLI options or plugins [docs/fragments.md:10-17]().
- **Sources:** [docs/fragments.md:1-17]()

### Attachment
An auxiliary binary or text payload (such as an image, audio file, or PDF) included with a prompt for multi-modal model processing [llm/models.py:66-74](). Defined by the `Attachment` dataclass, it computes cryptographic content hashes for identification and resolves MIME types dynamically [llm/models.py:75-103]().
- **Sources:** [llm/models.py:66-141]()

### Part
A structured component of a message or response, representing distinct granular content units such as text, reasoning traces, tool calls, tool results, or attachments. Implemented as subclasses in the parts subsystem [llm/models.py:37-38]().
- **Sources:** [llm/models.py:37-38]()

### Message
A structured conversational turn containing a specific role (user, assistant, system, or tool) and one or more `Part` items, enabling rich serialization and history round-tripping [llm/models.py:37-38]().
- **Sources:** [llm/models.py:37-38]()

### Thread
A logical sequence of related messages or turns representing an ongoing multi-turn conversation session stored in the SQLite logging database.
- **Sources:** [docs/logging.md:157-171]()

### Turn
A single interaction cycle within a conversation or thread, comprising a user prompt (with optional system prompt, fragments, and attachments) and the corresponding model response.
- **Sources:** [docs/logging.md:44-47]()

### KeyModel
A base class for models that require authentication via API keys, managing key resolution from environment variables, configuration files (`keys.json`), or explicit CLI flags [pyproject.toml:1-44]().
- **Sources:** [pyproject.toml:1-44]()

### Alias
A user-defined shortcut or mapping pointing to a specific model identifier (managed via `aliases.json`) or a stored text fragment [docs/fragments.md:130-148]().
- **Sources:** [docs/fragments.md:130-148]()

---

## Storage and Serialization

### Content-Addressed Store
A storage architecture where records (such as messages and fragments) are indexed and retrieved using cryptographic hashes of their content rather than sequential auto-incrementing integer IDs.
- **Sources:** [docs/fragments.md:1-15]()

### BLAKE2b Hash
A cryptographic hash function used across hashing contracts for content-addressing and integrity verification.
- **Sources:** [llm/models.py:6-7]()

### LogStore
The core Python class (`LogStore`) located in `llm/logs.py` responsible for managing the SQLite logging database (`logs.db`), handling thread/turn/message persistence, and executing full-text search (FTS5) queries.
- **Sources:** [docs/logging.md:1-15]()

### condense-json
A Python package dependency (`condense-json>=1.1`) used for compact, deterministic JSON serialization and formatting [pyproject.toml:30-30]().
- **Sources:** [pyproject.toml:30-30]()

### user_dir
A utility function (`user_dir`) that resolves the operating system-specific user data directory (e.g., `~/Library/Application Support/io.datasette.llm/` on macOS) where configuration files, databases, and templates are stored [docs/logging.md:6-15]()
- **Sources:** [docs/logging.md:6-15]()

### cog
A documentation generation tool (`cogapp`) used in development and CI workflows to dynamically execute embedded Python code blocks within Markdown documentation files [pyproject.toml:53-53]()
- **Sources:** [pyproject.toml:53-53]()

---

## Tool Execution and Control Flow

### Toolbox
A logical grouping or container of multiple executable tools registered for function calling during model prompt execution.
- **Sources:** [llm/models.py:145-189]()

### ServerSideTool
A base class (`ServerSideTool`) representing a tool executed entirely within a provider's remote infrastructure rather than locally on the client machine [llm/models.py:191-208](). The framework validates and transports specifications while the provider handles execution [llm/models.py:191-198]().
- **Sources:** [llm/models.py:191-208]()

### ToolCall / ToolResult
Structured representations of a model requesting the execution of a specific tool function (`ToolCall`) and the subsequent output returned back to the model (`ToolResult`).
- **Sources:** [docs/changelog.md:57-57]()

### PauseChain
An internal control-flow exception or state pause triggered when a model execution chain halts to request user approval before executing a local tool call.
- **Sources:** [docs/changelog.md:1-66]()

### CancelToolCall
A control signal or exception used to abort a pending tool call execution chain due to policy restrictions, user cancellation, or validation failure.
- **Sources:** [docs/changelog.md:1-66]()

### StreamEvent
A granular event emitted during asynchronous or synchronous streaming response generation, encapsulating incremental text deltas, reasoning chunks, tool call updates, or provider metadata [llm/models.py:37-38]().
- **Sources:** [llm/models.py:37-38]()

### ChainResponse
A specialized response wrapper managing multi-step prompt executions, tool-call chaining loops, and downstream event propagation.
- **Sources:** [docs/changelog.md:1-66]()

---

## Configuration, Schema, and Extensibility

### Schema DSL
A concise domain-specific language (DSL) supported by CLI options like `--schema` that allows users to quickly define JSON schemas and structured output structures without writing verbose raw JSON.
- **Sources:** [docs/changelog.md:45-45]()

### Collection
A logical grouping of embedded vectors within the embedding subsystem (`embeddings.db`), supporting vector similarity search and batch processing operations via `llm embed` [pyproject.toml:1-44]().
- **Sources:** [pyproject.toml:1-44]()

### hookspec
A specification definition using `pluggy` that declares available plugin hooks, allowing external packages to extend LLM's model loaders, commands, tools, and template engines [pyproject.toml:37-37]().
- **Sources:** [pyproject.toml:37-37]()

### Responses API
OpenAI's advanced completion and reasoning API endpoint interface integrated into the default OpenAI plugin and configured via endpoint flags [docs/changelog.md:62-62]().
- **Sources:** [docs/changelog.md:62-62]()

---

## Architectural Mapping: Natural Language to Code Entities

To bridge conceptual terms to the underlying codebase implementation, the following diagrams map high-level system components and concepts directly to their defining classes, modules, and functions.

Diagram: ConceptToCodeMapping1
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NLFrag["Fragment"]
        NLAttach["Attachment"]
        NLTool["Server-Side Tool"]
        NLLog["Log Store"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CodeFrag["utils.Fragment"]
        CodeAttach["models.Attachment"]
        CodeTool["models.ServerSideTool"]
        CodeLog["logs.LogStore"]
    end

    NLFrag --> CodeFrag
    NLAttach --> CodeAttach
    NLTool --> CodeTool
    NLLog --> CodeLog

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
Sources: [llm/models.py:66-103](), [llm/models.py:191-208]()

Diagram: ConceptToCodeMapping2
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NLModel["Key Model"]
        NLPlugin["Plugin Hookspec"]
        NLConfig["User Directory"]
        NLEmbed["Collection"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CodeModel["models.KeyModel"]
        CodePlugin["pluggy.hookspec"]
        CodeConfig["utils.user_dir"]
        CodeCollection["embeddings.Collection"]
    end

    NLModel --> CodeModel
    NLPlugin --> CodePlugin
    NLConfig --> CodeConfig
    NLEmbed --> CodeCollection

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
Sources: [pyproject.toml:1-44](), [pyproject.toml:37-37]()