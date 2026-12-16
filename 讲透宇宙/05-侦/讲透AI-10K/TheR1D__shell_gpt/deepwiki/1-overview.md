<!-- source: DeepWiki mcp.deepwiki.com · repo TheR1D/shell_gpt · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sgpt/__version__.py](sgpt/__version__.py)

</details>



This page covers what ShellGPT (`sgpt`) is, what problems it solves, supported platforms, shells, LLM backends, and its major features. ShellGPT is a command-line productivity tool powered by Large Language Models (LLMs) designed to reduce context-switching by answering queries, generating shell commands, writing code, and managing chat sessions directly from the terminal [README.md:1-2](). 

Current version: `1.5.1` [sgpt/__version__.py:1]()

**Supported platforms:** Linux, macOS, Windows [README.md:2]()  
**Supported shells:** Bash, Zsh, PowerShell, CMD, Fish, etc [README.md:2]()  
**Python requirement:** >=3.10 [pyproject.toml:11]()

Sources: [README.md:1-2](), [sgpt/__version__.py:1](), [pyproject.toml:11]()

---

## Installation and Getting Started

ShellGPT can be installed via `pip` or run inside container environments. On first run, `sgpt` prompts for an API key and configures the environment [README.md:6-10](). 

For detailed instructions on installation via `pip` or Docker, first-run API key prompts, basic usage examples, environment requirements, and the `sgpt` entry point script, see [Installation and Getting Started](#1.1).

Sources: [README.md:6-10](), [pyproject.toml:53-54]()

---

## Configuration Reference

User settings and runtime defaults are managed through configuration files and environment variables [README.md:10](). 

For a complete user-facing reference of all `.sgptrc` keys and environment variables (such as `DEFAULT_MODEL`, `API_BASE_URL`, `CACHE_PATH`, `CHAT_CACHE_LENGTH`, `USE_LITELLM`, and `MARKDOWN_LIVE_VERTICAL_OVERFLOW`) along with precedence rules, see [Configuration Reference](#1.2).

Sources: [README.md:10](), [pyproject.toml:36-38]()

---

## LLM Backend Support

| Backend | How to enable | Notes |
|---|---|---|
| OpenAI API (default) | Set `OPENAI_API_KEY` | Uses `gpt-4o` by default [README.md:10]() |
| Ollama / OpenAI-compatible | Set `API_BASE_URL` + `USE_LITELLM=true` | Requires `litellm` optional dependency [README.md:13-15]() |
| Azure OpenAI | Configure `API_BASE_URL` | See Azure integration documentation |

Install with LiteLLM support (required for Ollama and other local models):

```shell
pip install shell-gpt[litellm]
```

The `USE_LITELLM` configuration flag determines which client library is used at runtime. Requests are routed through the `Handler` base class which manages client initialization and execution.

Sources: [README.md:10-15](), [pyproject.toml:36-38]()

---

## Major Features

The table below maps each user-facing feature to the CLI flag(s) that activate it and the internal module that implements it.

| Feature | CLI Flag(s) | Key Module(s) |
|---|---|---|
| General Q&A / text generation | *(no flag, just a prompt)* | `DefaultHandler` |
| Shell command generation | `--shell` / `-s` | `DefaultHandler`, `role.py` (SHELL role) |
| Shell command description | `--describe-shell` / `-d` | `DefaultHandler`, `role.py` (DESCRIBE_SHELL role) |
| Code generation | `--code` / `-c` | `DefaultHandler`, `role.py` (CODE role) |
| Persistent chat sessions | `--chat <id>` | `ChatHandler`, `ChatSession` |
| Interactive REPL loop | `--repl <id>` | `ReplHandler` |
| LLM function calling | `--functions` | `sgpt/function.py` |
| Custom system roles | `--role`, `--create-role` | `sgpt/role.py` |
| Response caching | `--cache` (default) | `sgpt/cache.py` |
| Shell hotkey integration | `--install-integration` | `sgpt/utils.py`, `sgpt/integration.py` |

Sources: [README.md:55-432](), [pyproject.toml:53-54]()

---

## Feature Summaries

### Shell Command Generation
`--shell` activates the `SHELL` system role. `sgpt` is aware of your OS and `$SHELL`, ensuring generated commands are platform-specific [README.md:63-68](). After generation, the tool presents an interactive prompt using `typer.confirm` to allow execution [README.md:58-61](). `--no-interaction` suppresses this prompt for piping [README.md:100-103]().

### Code Generation
`--code` activates the `CODE` role and uses `TextPrinter` instead of `MarkdownPrinter` so output can be redirected cleanly to a file without markdown formatting artifacts [README.md:113-132]().

### Chat Sessions
`--chat <id>` persists conversation state across separate `sgpt` invocations. Sessions are stored as JSON files under `CHAT_CACHE_PATH` [README.md:166-170](). The special id `temp` creates a disposable session.

### REPL Mode
`--repl <id>` starts an interactive loop using `prompt_toolkit`. It supports multiline input via triple-quotes (`"""`) and preserves context throughout the session [README.md:261-265]().

### Function Calling
`sgpt` can expose Python functions to the LLM. Custom functions are placed in `~/.config/shell_gpt/functions/`. The model decides when to call these based on the `openai_schema` provided by the function module [README.md:396-405]().

Sources: [README.md:55-405]()

---

## High-Level Feature Flow

**Diagram: CLI flags to handler classes and output**

```mermaid
flowchart TD
    prompt["User Prompt (stdin or args)"]
    prompt --> modecheck{"Mode flag?"}

    modecheck -->|"--shell"| shell["SHELL role role.py"]
    modecheck -->|"--describe-shell"| desc["DESCRIBE_SHELL role role.py"]
    modecheck -->|"--code"| code["CODE role role.py"]
    modecheck -->|"none"| default["DEFAULT role role.py"]

    shell & desc & code & default --> sessioncheck{"Session flag?"}

    sessioncheck -->|"--chat id"| chat["ChatHandler chat_handler.py"]
    sessioncheck -->|"--repl id"| repl["ReplHandler repl_handler.py"]
    sessioncheck -->|"none"| dh["DefaultHandler default_handler.py"]

    chat & dh & repl --> hbase["Handler Base Class handler.py"]
    hbase --> llm["LLM API OpenAI or LiteLLM"]

    llm --> cache["Cache Decorator cache.py"]
    cache --> printer["MarkdownPrinter TextPrinter printer.py"]
    printer --> terminal["Terminal Output"]
```

Sources: [README.md:55-260](), [sgpt/handlers/handler.py:1-50]()

---

## Package Structure

**Diagram: `sgpt` package modules and classes**

```mermaid
graph TD
    cli["sgpt/__init__.py"]
    app["sgpt/app.py Typer CLI"]
    config["sgpt/config.py Config Class"]
    role["sgpt/role.py SystemRole"]
    cache["sgpt/cache.py Cache Decorator"]
    func["sgpt/function.py Function Loader"]
    printer["sgpt/printer.py Printers"]
    utils["sgpt/utils.py Run Command"]
    version["sgpt/__version__.py"]

    hbase["sgpt/handlers/handler.py Handler"]
    hdefault["sgpt/handlers/default_handler.py"]
    hchat["sgpt/handlers/chat_handler.py"]
    hrepl["sgpt/handlers/repl_handler.py"]

    cli --> app
    app --> config
    app --> role
    app --> hdefault
    app --> hchat
    app --> hrepl
    app --> utils
    app --> func

    hbase --> cache
    hbase --> printer
    
    hdefault --> hbase
    hchat --> hbase
    hrepl --> hchat
    
    role --> config
    utils --> version
```

Sources: [pyproject.toml:53-54](), [sgpt/__version__.py:1](), [README.md:1-2]()

---

## Runtime Configuration

`~/.config/shell_gpt/.sgptrc` controls runtime defaults. Key options include `OPENAI_API_KEY`, `DEFAULT_MODEL` (default: `gpt-4o`), and `USE_LITELLM` (default: `false`).

| Key | Default | Purpose |
|---|---|---|
| `API_BASE_URL` | `default` | LLM server base URL [README.md:364]() |
| `CHAT_CACHE_PATH` | `/tmp/shell_gpt/chat_cache` | Chat history storage [README.md:367]() |
| `CACHE_PATH` | `/tmp/shell_gpt/cache` | Response cache storage [README.md:368]() |
| `DEFAULT_COLOR` | `magenta` | Output color for shell/code [README.md:372]() |

Sources: [README.md:359-394]()

---

