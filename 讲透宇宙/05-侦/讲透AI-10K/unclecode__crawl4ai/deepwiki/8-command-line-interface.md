<!-- source: DeepWiki mcp.deepwiki.com · repo unclecode/crawl4ai · page 8 Command Line Interface · fetched 2026-11-19 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/async_logger.py](crawl4ai/async_logger.py)
- [crawl4ai/cli.py](crawl4ai/cli.py)
- [crawl4ai/content_filter_strategy.py](crawl4ai/content_filter_strategy.py)
- [docs/examples/llm_markdown_generator.py](docs/examples/llm_markdown_generator.py)
- [docs/md_v2/core/fit-markdown.md](docs/md_v2/core/fit-markdown.md)
- [docs/md_v2/core/markdown-generation.md](docs/md_v2/core/markdown-generation.md)
- [docs/md_v2/core/simple-crawling.md](docs/md_v2/core/simple-crawling.md)
- [tests/test_async_logger_stderr.py](tests/test_async_logger_stderr.py)
- [tests/test_issue_1213_bm25_dedup.py](tests/test_issue_1213_bm25_dedup.py)
- [tests/test_issue_1370_1818_1762_1509.py](tests/test_issue_1370_1818_1762_1509.py)

</details>



This document covers the `crwl` command-line tool, which provides a terminal-based interface to Crawl4AI's web crawling capabilities. The CLI offers quick access to crawling, profile management, browser control, and advanced features without writing Python code.

For programmatic usage via Python SDK, see [AsyncWebCrawler](#2.1). For production API deployment, see [Docker Deployment](#9).

---

## Overview

The CLI is one of three deployment modes for Crawl4AI:

1.  **Python SDK** - Direct library integration in Python applications.
2.  **CLI Tool (`crwl`)** - Command-line interface for interactive use and scripting.
3.  **Docker API** - REST API for microservices and remote access.

The `crwl` command wraps the underlying `AsyncWebCrawler` class [crawl4ai/cli.py:18](), providing a simplified interface for common crawling tasks while exposing most of the SDK's functionality through configuration files and command-line options.

### CLI System Architecture

```mermaid
graph TB
    User["User Terminal"]
    CLI["crwl Command<br/>(crawl4ai/cli.py)"]
    
    subgraph "Command Groups"
        Crawl["crawl<br/>Main crawling"]
        Profiles["profiles<br/>Interactive manager"]
        Browser["browser<br/>Lifecycle control"]
        CDP["cdp<br/>DevTools Protocol"]
    end
    
    subgraph "Core Entities"
        AsyncWebCrawler["AsyncWebCrawler<br/>(crawl4ai/web_crawler.py)"]
        BrowserProfiler["BrowserProfiler<br/>(crawl4ai/browser_profiler.py)"]
        Configs["BrowserConfig & CrawlerRunConfig<br/>(crawl4ai/async_configs.py)"]
    end
    
    subgraph "Configuration Logic"
        GlobalYML["~/.crawl4ai/global.yml"]
        ParseKV["parse_key_values()"]
        LoadFile["load_config_file()"]
    end
    
    User --> CLI
    CLI --> Crawl
    CLI --> Profiles
    CLI --> Browser
    CLI --> CDP
    
    Crawl --> Configs
    Configs --> AsyncWebCrawler
    Profiles --> BrowserProfiler
    Browser --> BrowserProfiler
    CDP --> BrowserProfiler
    
    GlobalYML --> ParseKV
    LoadFile --> ParseKV
    ParseKV --> Configs
```

**Sources**: [crawl4ai/cli.py:1-40](), [crawl4ai/cli.py:622-625]()

---

## Installation and Entry Point

The CLI is registered as a console script named `crwl`. It is built using the `click` library [crawl4ai/cli.py:1]().

**Entry Point**:
- Main function: `cli()` [crawl4ai/cli.py:622-625]()
- Command Group: `@click.group()` defines the primary `crwl` command.

**Verification**:
```bash
crwl --help
```

**Sources**: [crawl4ai/cli.py:622-625]()

---

## Basic Crawling Command

The `crawl` command is the primary interface for web content extraction. For details, see [Basic CLI Usage](#8.1).

### Command Structure
```bash
crwl crawl <URL> [OPTIONS]
```

**Title: Configuration Merging for `arun`**
```mermaid
graph LR
    subgraph "Input Sources"
        G["Global Config<br/>(global.yml)"]
        F["File Config<br/>(-B, -C)"]
        A["CLI Args<br/>(-b, -c)"]
    end

    subgraph "Processing (crawl4ai/cli.py)"
        P["parse_key_values()"]
        L["load_config_file()"]
    end

    subgraph "Execution"
        BC["BrowserConfig"]
        CC["CrawlerRunConfig"]
        Run["AsyncWebCrawler.arun()"]
    end

    G --> P
    F --> L
    A --> P
    P --> BC
    P --> CC
    L --> BC
    L --> CC
    BC --> Run
    CC --> Run
```

### Key Options
- `-o, --output`: Choose between `json`, `markdown`, `markdown-fit`, or `all`. [crawl4ai/cli.py:1143-1181]()
- `-b, --browser`: Direct key=value pairs for `BrowserConfig`. [crawl4ai/cli.py:108-133]()
- `-c, --crawler`: Direct key=value pairs for `CrawlerRunConfig`. [crawl4ai/cli.py:108-133]()
- `-j, --llm-extraction`: Quick LLM-based structured data extraction. [crawl4ai/cli.py:1085-1124]()

**Sources**: [crawl4ai/cli.py:1004-1186](), [crawl4ai/cli.py:108-133]()

---

## Profile Management

Browser profiles enable persistent identity for authenticated crawling. The CLI provides an interactive manager for these profiles. For details, see [Profile Management](#8.2).

**Command**: `crwl profiles`

This command invokes `manage_profiles()`, which uses the `BrowserProfiler` class to:
- List existing profiles with disk usage metrics. [crawl4ai/cli.py:407-440]()
- Create new profiles via an interactive browser session. [crawl4ai/cli.py:442-463]()
- Delete profiles and their associated data. [crawl4ai/cli.py:465-497]()
- Shrink profiles to remove non-essential data while keeping auth cookies using `BrowserProfiler.shrink_profile`. [crawl4ai/browser_profiler.py:83-131]()

**Sources**: [crawl4ai/cli.py:574-618](), [crawl4ai/browser_profiler.py:134-145](), [crawl4ai/browser_profiler.py:83-131]()

---

## Browser Control

The `browser` command group manages builtin browser instances, allowing them to run as persistent background processes. For details, see [Browser Control](#8.3).

**Subcommands**:
- `start`: Launches a browser with CDP enabled. [crawl4ai/cli.py:672-732]()
- `status`: Checks if the builtin browser is currently running. [crawl4ai/cli.py:640-670]()
- `stop`: Terminates the background browser process. [crawl4ai/cli.py:734-774]()
- `view`: Opens a visible window connected to the running instance. [crawl4ai/cli.py:776-844]()

These commands interact with `BrowserProfiler` methods like `launch_builtin_browser` and `get_builtin_browser_status`.

**Sources**: [crawl4ai/cli.py:628-638](), [crawl4ai/browser_profiler.py:134-145]()

---

## CDP and Configuration

Advanced users can utilize the `cdp` command for direct browser interaction and fine-tune global settings. For details, see [CDP and Configuration](#8.4).

### CDP Mode
The `crwl cdp` command launches a standalone browser instance with the Chrome DevTools Protocol (CDP) enabled. It displays the WebSocket URL required for remote connection.
- Implementation: `cdp_cmd()` [crawl4ai/cli.py:929-1001]()
- Key Parameter: `--port` (default 9222) [crawl4ai/cli.py:935]()

### Global Configuration
The CLI reads from `~/.crawl4ai/global.yml` to set default LLM providers and API tokens.
- `get_global_config()`: Reads the YAML configuration. [crawl4ai/cli.py:45-55]()
- `save_global_config()`: Persists changes to the global file using `encoding="utf-8"`. [crawl4ai/cli.py:56-60](), [tests/test_issue_1370_1818_1762_1509.py:28-42]()

**Sources**: [crawl4ai/cli.py:929-1001](), [crawl4ai/cli.py:45-60]()

---

## Summary Table of Commands

| Command | Function in `crawl4ai/cli.py` | Description |
| :--- | :--- | :--- |
| `crwl crawl` | `crawl_cmd` | Executes a crawl for a specific URL. |
| `crwl profiles` | `manage_profiles` | Interactive profile manager (CRUD). |
| `crwl browser start` | `browser_start_cmd` | Starts a persistent background browser. |
| `crwl cdp` | `cdp_cmd` | Launches a standalone CDP-enabled browser. |
| `crwl cloud` | `cloud_cmd` | (Imported) Manages cloud-related deployment tasks. |

**Sources**: [crawl4ai/cli.py:622-1186](), [crawl4ai/cli.py:37]()

---

