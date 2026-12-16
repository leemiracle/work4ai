<!-- source: DeepWiki mcp.deepwiki.com · repo simonw/llm · page 2 Command Line Interface · fetched 2026-11-19 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/help.md](docs/help.md)
- [llm/cli.py](llm/cli.py)

</details>



The Command Line Interface (CLI) serves as the primary user interface for the LLM system, providing comprehensive access to language model capabilities through terminal commands. Built using the `click` framework [docs/help.md:6-7](), the CLI handles everything from single prompt execution and multi-turn chat to plugin installation and configuration management.

This is a parent page providing a high-level architectural overview of the CLI command structure and execution flow. For detailed usage, refer to the child pages:
- For fundamental prompt execution, options, and streaming, see [Basic Usage and Commands](#2.1).
- For multi-turn interactive chat sessions, see [Interactive Chat Interface](#2.2).
- For API keys, models, and configuration settings, see [Configuration Management](#2.3).
- For a complete reference of all commands, flags, and options, see [Complete Command Reference](#2.4).

## CLI Command Hierarchy and Architecture

The CLI is organized around a root command group defined by the `cli()` function [llm/cli.py:306-338](). It utilizes Click's `DefaultGroup` class [llm/cli.py:26]() to designate `prompt` as the default command [docs/help.md:71](), allowing users to type `llm "text"` as a shorthand for `llm prompt "text"`.

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        RootCommand["Root Command (llm)"]
        PromptAlias["Default Prompt Command"]
        ChatCommand["Chat Sessions"]
        ConfigCommands["Configuration Commands"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CliFunc["cli() function<br/>llm/cli.py"]
        DefaultGroupCls["DefaultGroup<br/>llm/cli.py"]
        PromptCmd["prompt command handler"]
        ChatLoop["_run_chat()<br/>llm/cli.py"]
        ConfigHandlers["keys, models, aliases handlers"]
    end

    RootCommand --> CliFunc
    CliFunc --> DefaultGroupCls
    DefaultGroupCls --> PromptAlias
    DefaultGroupCls --> ChatCommand
    DefaultGroupCls --> ConfigCommands

    PromptAlias --> PromptCmd
    ChatCommand --> ChatLoop
    ConfigCommands --> ConfigHandlers
```

Sources: [llm/cli.py:26](), [llm/cli.py:306-338](), [docs/help.md:71]()

## Sub-Topics and Child Pages

### Basic Usage and Commands

The primary interaction mode of the CLI is executing a single prompt against a model. The command resolves models, processes optional system prompts, parses stdin or arguments, and streams responses to the terminal. Options like `--system`, `--option`, and `--no-stream` allow fine-grained control over generation behavior.

For fundamental CLI usage, piping input, model selection, streaming, and execution options, see [Basic Usage and Commands](#2.1).

Sources: [llm/cli.py:340-505](), [docs/help.md:95-170]()

### Interactive Chat Interface

For multi-turn conversations, the `llm chat` command maintains an ongoing dialogue with a language model, persisting conversation history and supporting interactive terminal commands such as `!multi`, `!edit`, and `!fragment`. Conversations can also be resumed using session identifiers (`-c`/`--cid`).

For documentation on multi-turn conversations and interactive prompt controls, see [Interactive Chat Interface](#2.2).

Sources: [llm/cli.py:151-223](), [docs/help.md:73]()

### Configuration Management

The CLI provides dedicated command groups to manage persistent state in the user directory. This includes storing API keys via `llm keys`, listing and configuring available models via `llm models`, managing model aliases, and toggling conversation logging on or off.

For details on API key storage, model defaults, aliases, and logging controls, see [Configuration Management](#2.3).

Sources: [llm/cli.py:1273-1347](), [docs/help.md:72-89]()

### Complete Command Reference

The LLM CLI encompasses a broad ecosystem of subcommands extending beyond basic prompts and chat. These include utilities for embedding text (`embed`, `embed-multi`, `similar`), managing prompt templates (`templates`), structured output schemas (`schemas`), tools (`tools`), fragments (`fragments`), and third-party integrations (`openai`, `plugins`).

For a comprehensive reference detailing all commands, flags, and arguments, see [Complete Command Reference](#2.4).

Sources: [docs/help.md:40-90]()

---

