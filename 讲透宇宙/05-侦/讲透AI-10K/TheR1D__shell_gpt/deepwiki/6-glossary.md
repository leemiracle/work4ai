<!-- source: DeepWiki mcp.deepwiki.com · repo TheR1D/shell_gpt · page 6 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sgpt/config.py](sgpt/config.py)
- [sgpt/handlers/handler.py](sgpt/handlers/handler.py)

</details>



This page provides definitions and technical context for codebase-specific terms, jargon, and architectural entities used within ShellGPT. It serves as a comprehensive reference for onboarding engineers to understand the implementation details, system boundaries, and data flow of the codebase.

## Core System Terms

### sgpt
The primary entry point and CLI command for ShellGPT. It is configured as an application script entry point in packaging metadata, pointing to the main command group and execution logic [pyproject.toml:53-54]().

### cfg
A singleton dictionary instance of the `Config` class (`Config`), initialized with default values from `DEFAULT_CONFIG` and overridden by local user configurations. It handles reading and writing persistent settings in the user configuration directory [sgpt/config.py:49-50, 97]().

### Handler
The base abstract class responsible for managing interactions with LLM backends (such as OpenAI or LiteLLM). It abstracts client communication, delegates streaming text and rich formatting to `Printer` instances, and controls function-calling recursion loops [sgpt/handlers/handler.py:36-60]().

### DefaultHandler
A concrete implementation of `Handler` utilized for one-off completions that do not require conversation history or stateful session persistence [sgpt/handlers/handler.py:36-60]().

### ChatHandler
An extension of `Handler` that manages stateful conversations across multiple CLI invocations. It wraps completion handling with decorators that serialize and rehydrate message exchanges from disk [sgpt/handlers/chat_handler.py:98-110]().

### ReplHandler
A specialized `ChatHandler` that runs an interactive, continuous Read-Eval-Print Loop (REPL). It supports multiline input via `prompt_toolkit` and specialized command handling for execution flows [sgpt/handlers/repl_handler.py:13-24]().

### ChatSession
A decorator class that intercepts `get_completion` calls to load, update, and persist conversation histories as JSON documents inside the `CHAT_CACHE_PATH` directory [sgpt/handlers/chat_handler.py:19-45]().

### Cache
A decorator class utilized by `Handler` to compute an MD5 hash of input arguments and parameters, caching responses on disk under `CACHE_PATH` to prevent redundant API requests [sgpt/cache.py:7-29]().

Sources: [pyproject.toml:53-54](), [sgpt/config.py:49-97](), [sgpt/handlers/handler.py:36-60](), [sgpt/handlers/chat_handler.py:19-110](), [sgpt/cache.py:7-29]()

## Configuration and Storage Paths

| Term | Description | Default Path / Value |
| :--- | :--- | :--- |
| `CHAT_CACHE_PATH` | Directory where active and historical chat session JSON files are persisted. | `/tmp/chat_cache` [sgpt/config.py:14-20]() |
| `ROLE_STORAGE_PATH` | Directory where custom and default system roles are stored as serialized JSON files. | `~/.config/shell_gpt/roles` [sgpt/config.py:12-28]() |
| `OPENAI_FUNCTIONS_PATH` | Directory inspected at runtime to dynamically discover Python function modules. | `~/.config/shell_gpt/functions` [sgpt/config.py:13-32]() |
| `USE_LITELLM` | Configuration flag toggling between the native OpenAI client and the LiteLLM proxy client. | `false` [sgpt/config.py:37]() |
| `APPLY MARKDOWN` | Sentinel token string embedded in system role definitions that triggers live rich Markdown rendering. | N/A [sgpt/handlers/handler.py:46]() |

Sources: [sgpt/config.py:12-37](), [sgpt/handlers/handler.py:46]()

## Role System

### SystemRole
A class that encapsulates system-level prompts, template variables (such as `{os}` and `{shell}`), and manages role persistence or retrieval from `ROLE_STORAGE_PATH` [sgpt/role.py:47-61]().

### DefaultRoles
An enumeration defining the four primary operational modes/identities of ShellGPT: `DEFAULT`, `SHELL`, `DESCRIBE_SHELL`, and `CODE` [sgpt/role.py:169-174]().

### ROLE_TEMPLATE
A string template structure (`You are {name}\n{role}`) used to construct the system prompt payload sent to the LLM backend [sgpt/role.py:44]().

Sources: [sgpt/role.py:44-174]()

## Function Calling System

### Function
A wrapper entity around dynamically loaded Python extension modules found in `OPENAI_FUNCTIONS_PATH`. Every loaded function must implement a standard interface containing `execute()` and `openai_schema()` [sgpt/function.py:11-29]().

### FunctionCall
A formatted sentinel output string (`> @FunctionCall`) emitted during stream processing when the LLM triggers a tool call, indicating that execution is handing off to a local function [sgpt/handlers/handler.py:91]().

### execute()
A mandatory class or module-level method implemented by function plugins containing the execution code logic triggered by tool calls [sgpt/function.py:42-45]().

### openai_schema()
A mandatory function method that returns a JSON schema dictionary describing the function signature and parameters conforming to OpenAI specifications [sgpt/function.py:46-49]().

Sources: [sgpt/function.py:11-49](), [sgpt/handlers/handler.py:91]()

## Interface and Utilities

### REPL
Read-Eval-Print Loop mode enabled via `--repl`. It provides an interactive prompt session utilizing `prompt_toolkit` to handle multiline inputs and stateful message buffers [pyproject.toml:32](), [sgpt/handlers/repl_handler.py:46-52]().

### MarkdownPrinter / TextPrinter
Output rendering classes inheriting from `Printer`. `MarkdownPrinter` leverages `rich.live` to stream formatted Markdown, while `TextPrinter` writes plain colored text output directly to the stream [sgpt/printer.py:30-66]().

### option_callback
A helper decorator used to construct Typer/Click command callbacks that execute configuration actions or diagnostics and immediately terminate execution [sgpt/utils.py:56-63]().

### __sgpt__eof__
A custom sentinel string token used when piping standard input streams to recognize the exact termination boundary of the input buffer [sgpt/app.py] (implied by stdin handling logic).

### temp (chat_id)
A special reserved identifier string (`temp`). When passed as a chat identifier, `ChatHandler` bypasses persistent file writing, treating the session as ephemeral [sgpt/handlers/chat_handler.py:106-108]().

Sources: [pyproject.toml:32](), [sgpt/handlers/repl_handler.py:46-52](), [sgpt/printer.py:30-66](), [sgpt/utils.py:56-63](), [sgpt/handlers/chat_handler.py:106-108]()

## Data Flow Diagrams

### From Natural Language to Code Entities
This architecture diagram maps user-space command options and prompts to the corresponding internal Python classes and module functions.

```mermaid
graph TD
    UserIntent["User Input Prompt"] --> App["sgpt/app.py: main()"]
    App --> RoleLookup["DefaultRoles.check_get()"]
    RoleLookup --> SysRole["SystemRole sgpt/role.py"]
    
    App --> HandlerSelection{"Handler Logic"}
    HandlerSelection -- "--chat" --> CH["ChatHandler sgpt/handlers/chat_handler.py"]
    HandlerSelection -- "--repl" --> RH["ReplHandler sgpt/handlers/repl_handler.py"]
    HandlerSelection -- "Default" --> DH["DefaultHandler sgpt/handlers/default_handler.py"]
    
    CH --> CS["ChatSession.__call__() Decorator"]
    CS --> GetComp["Handler.get_completion()"]
    GetComp --> LLM["openai.chat.completions.create"]
```
Sources: [sgpt/role.py:176-183](), [sgpt/handlers/chat_handler.py:98-110](), [sgpt/handlers/repl_handler.py:13-15](), [sgpt/handlers/handler.py:98-125]()

### Execution and Tool Call Flow
This diagram illustrates the event loop when the LLM requests a tool call, executing the corresponding dynamic function and recursive completion step.

```mermaid
graph TD
    subgraph "Stream Processing"
        Chunk["LLM Chunk Stream"] --> FinishReason{"finish_reason == tool_calls"}
        FinishReason -- "Yes" --> HFC["Handler.handle_function_call()"]
        FinishReason -- "No" --> Printer["Printer.__call__()"]
    end

    subgraph "Function Execution"
        HFC --> GetFunc["sgpt/function.py: get_function(name)"]
        GetFunc --> Exec["Function.execute(**args)"]
        Exec --> Result["Return Result String"]
        Result --> Recursion["Handler.get_completion(caching=False)"]
    end
```
Sources: [sgpt/handlers/handler.py:59-95](), [sgpt/handlers/handler.py:150-162](), [sgpt/function.py:59-63]()

## Technical Dependencies

*   **hatchling**: The modern build backend used for packaging, dependency management, and distribution layout [pyproject.toml:1-3]().
*   **sigstore**: Cryptographic signing utility integrated into CI/CD release workflows to sign distribution artifacts securely.
*   **distro**: Cross-platform library used to detect Linux distribution details for environment-aware system prompt injection [sgpt/role.py:11, 120]().
*   **prompt_toolkit**: Library powering advanced line-editing, history tracking, and multiline interaction loops in REPL mode [pyproject.toml:32]().

Sources: [pyproject.toml:1-3, 32](), [sgpt/role.py:11, 120]()