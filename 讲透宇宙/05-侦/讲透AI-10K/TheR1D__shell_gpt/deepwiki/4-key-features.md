<!-- source: DeepWiki mcp.deepwiki.com · repo TheR1D/shell_gpt · page 4 Key Features · fetched 2026-11-19 -->

# Key Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page is a parent page introducing the main user-facing features of Shell GPT (`sgpt`). It provides a high-level overview of each feature and links to its respective child page for deep technical details. For information about the overall architecture, see [Architecture Overview](#2).

Shell GPT offers several powerful features that leverage large language models to enhance productivity in the terminal. These features work seamlessly together while providing distinct capabilities.

## Feature Overview

The following diagram illustrates the key features of Shell GPT and how they relate to each other:

```mermaid
graph TD
    User(("User")) -->|"Interacts with"| CLI["app.main()"]
    CLI -->|"Routes to"| Features["Feature Handler System"]
    
    Features -->|"--shell option"| ShellCmd["Shell Command Generation"]
    Features -->|"--code option"| CodeGen["Code Generation"]
    Features -->|"--chat option"| ChatSess["Chat Sessions"]
    Features -->|"--repl option"| REPL["REPL Mode"]
    Features -->|"--functions option"| FuncCall["Function Calling"]
    Features -->|"--role option"| Roles["System Roles"]
    
    ShellCmd -->|"Executes via"| run_command["utils.run_command()"]
    CodeGen -->|"Prints via"| TextPrinter["TextPrinter"]
    ChatSess -->|"Stores in"| ChatSession["ChatSession (JSON)"]
    REPL -->|"Uses"| ReplHandler["ReplHandler"]
    FuncCall -->|"Loads via"| Function["Function Loader"]
    Roles -->|"Managed by"| SystemRole["SystemRole"]
    
    classDef feature fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class ShellCmd,CodeGen,ChatSess,REPL,FuncCall,Roles feature;
```

Sources: [README.md:2-5](), [sgpt/app.py:27-261]()

## Shell Command Generation

Shell GPT can generate shell commands based on natural language descriptions. This feature is accessed using the `--shell` or `-s` option [sgpt/app.py:53-59]().

### Key Aspects:

- **OS and Shell Awareness**: Shell GPT detects the user's operating system and shell type to generate appropriate commands.
- **Interactive Mode**: By default, it presents an interactive `[E]xecute, [D]escribe, [A]bort` prompt [sgpt/app.py:245-251]().
- **No-Interaction Mode**: Using `--no-interaction` allows the command to be printed directly to stdout for piping [README.md:100-103]().

For details, see [Shell Command Generation](#4.1).

Sources: [README.md:55-103](), [sgpt/app.py:53-64](), [sgpt/app.py:240-261]()

## Shell Integration

This feature allows you to use `sgpt` completions directly in your terminal buffer via hotkeys, currently supporting Bash and Zsh [README.md:106-111]().

### Key Aspects:

- **Hotkey Access**: Uses `Ctrl+L` by default to trigger a prompt based on the current command line buffer.
- **Integration Script**: The `install_shell_integration` function adds necessary shell scripts to `.bashrc` or `.zshrc` [sgpt/utils.py:95]().
- **Immediate Editing**: Suggested commands are placed directly into the shell's `READLINE_LINE` or `BUFFER` for review before execution.

For details, see [Shell Integration](#4.2).

Sources: [README.md:106-112](), [sgpt/app.py:146-151](), [sgpt/utils.py:95]()

## Code Generation

By using the `--code` or `-c` parameter, you can request pure code output without any conversational text [sgpt/app.py:72-78]().

### Key Aspects:

- **Clean Output**: Uses `TextPrinter` instead of `MarkdownPrinter` to ensure the output is ready for redirection to files [sgpt/app.py:236-238]().
- **Piping Support**: Accepts code via stdin to perform tasks like adding comments or refactoring [README.md:143-145]().

For details, see [Code Generation](#4.3).

Sources: [README.md:114-164](), [sgpt/app.py:72-78](), [sgpt/app.py:233-239]()

## Chat Sessions

Chat sessions allow users to maintain conversation context across multiple separate invocations of the `sgpt` command using the `--chat` option [sgpt/app.py:98-102]().

### Key Aspects:

- **Persistent History**: Conversations are stored as JSON files in the `CHAT_CACHE_PATH` [sgpt/handlers/chat_handler.py:15-20]().
- **Role Consistency**: Validates that the role (e.g., `--shell`) remains consistent throughout the session [sgpt/handlers/chat_handler.py:56-61]().
- **Management**: Users can list existing sessions with `--list-chats` or view history with `--show-chat` [sgpt/app.py:108-120]().

For details, see [Chat Sessions](#4.4).

Sources: [README.md:167-229](), [sgpt/app.py:98-120](), [sgpt/handlers/chat_handler.py:38-78]()

## REPL Mode

The REPL (Read-Eval-Print Loop) provides an interactive, continuous session within a single process, accessed via the `--repl` option [sgpt/app.py:103-107]().

### Key Aspects:

- **Interactive Loop**: Uses `prompt_toolkit` to provide a rich input experience including arrow-key history [sgpt/app.py:10-12]().
- **Multiline Input**: Supports triple-quote (`"""`) syntax for entering complex, multiline prompts [README.md:244-249]().
- **Shell REPL**: When combined with `--shell`, it allows a cycle of generating and executing commands interactively [README.md:255-265]().

For details, see [REPL Mode](#4.5).

Sources: [README.md:231-285](), [sgpt/app.py:103-107](), [sgpt/handlers/repl_handler.py:15-66]()

## Function Calling

Function calling allows the LLM to execute local Python tools. This is enabled by default via the `OPENAI_USE_FUNCTIONS` config [sgpt/app.py:79-83]().

### Function Execution Flow

```mermaid
sequenceDiagram
    participant CLI["app.main()"]
    participant Handler["DefaultHandler"]
    participant LLM["LLM API"]
    participant Function["sgpt.function.Function"]

    CLI->>Handler: handle(functions=schemas)
    Handler->>LLM: Prompt + Tool Definitions
    LLM-->>Handler: tool_calls (JSON)
    Handler->>Function: execute(name, arguments)
    Function-->>Handler: execution_result
    Handler->>LLM: Send result back
    LLM-->>Handler: Final text response
    Handler-->>CLI: return response
```

### Key Aspects:

- **Dynamic Discovery**: Functions are loaded from the `OPENAI_FUNCTIONS_PATH` [sgpt/function.py:46-52]().
- **Built-in Tools**: Includes default functions like `execute_shell` and `apple_script` [sgpt/llm_functions/init_functions.py:10-15]().

Sources: [README.md:287-345](), [sgpt/app.py:79-83](), [sgpt/function.py:11-30]()

## Roles System

The role system defines the persona and instructions for the LLM. It is managed by the `SystemRole` class [sgpt/role.py:13-18]().

### Key Aspects:

- **Built-in Roles**: Provides `SHELL`, `DESCRIBE_SHELL`, `CODE`, and `DEFAULT` [sgpt/role.py:80-112]().
- **Customization**: Users can create new roles using `--create-role` which are stored as JSON files [sgpt/role.py:39-56]().
- **Variable Injection**: Automatically injects runtime context like `shell` and `os` into the role templates [sgpt/role.py:100-110]().

Sources: [README.md:347-369](), [sgpt/app.py:121-145](), [sgpt/role.py:13-112]()

## Configuration and Caching

- **Config**: Managed by the `Cfg` class, reading from `~/.config/shell_gpt/.sgptrc` [sgpt/config.py:12-25]().
- **Caching**: The `@Cache` decorator on `Handler.get_completion` stores responses to minimize API costs [sgpt/cache.py:12-20]().

Sources: [sgpt/config.py:9-62](), [sgpt/cache.py:12-46]()

---

