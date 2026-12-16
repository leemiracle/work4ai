<!-- source: DeepWiki mcp.deepwiki.com · repo scrapy/scrapy · page 10 Command Line Interface · fetched 2026-11-19 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapy/cmdline.py](scrapy/cmdline.py)
- [scrapy/commands/__init__.py](scrapy/commands/__init__.py)
- [scrapy/commands/crawl.py](scrapy/commands/crawl.py)
- [scrapy/commands/genspider.py](scrapy/commands/genspider.py)
- [scrapy/commands/list.py](scrapy/commands/list.py)
- [scrapy/commands/runspider.py](scrapy/commands/runspider.py)
- [scrapy/commands/settings.py](scrapy/commands/settings.py)
- [scrapy/commands/startproject.py](scrapy/commands/startproject.py)
- [tests/test_commands.py](tests/test_commands.py)

</details>





## Purpose and Scope

This page provides a high-level overview of Scrapy's command-line interface (CLI), which serves as the primary entry point for managing projects, executing spiders, debugging, and interacting with the Scrapy framework [scrapy/cmdline.py:169-216](). 

As a parent page, this document outlines the core command structure, dispatch mechanism [scrapy/cmdline.py:169-216](), and tooling. Detailed documentation for specific subcommands, the interactive debugging shell, and project generation features is delegated to the child pages:
- For comprehensive subcommand documentation, see [Command Reference](#10.1).
- For interactive debugging and selector testing, see [Scrapy Shell](#10.2).
- For project structure generation and templates, see [Project Generation](#10.3).

Sources: [scrapy/cmdline.py:169-216]()

---

## Command Dispatch and Architecture

The `scrapy` command-line tool is driven by the `execute` function in [scrapy/cmdline.py:169-216](), which initializes settings, detects project context via `inside_project()` [scrapy/cmdline.py:183-184](), discovers available commands [scrapy/cmdline.py:76-84](), and delegates execution to `ScrapyCommand` subclasses [scrapy/commands/__init__.py:46-178](). Global options like logging level, settings overrides (`-s`), and profiling are parsed uniformly across commands [scrapy/commands/__init__.py:103-140]().

**Diagram: CLI Dispatch Architecture**
```mermaid
flowchart TD
    A["User Input: scrapy <command> [args]"] --> B["execute() [scrapy/cmdline.py:169-216]()"]
    B --> C["get_project_settings() [scrapy/cmdline.py:174-174]()"]
    C --> D["_get_commands_dict() [scrapy/cmdline.py:76-84]()"]
    D --> E["ScrapyArgumentParser [scrapy/cmdline.py:28-37]()"]
    E --> F{"cmd.requires_crawler_process [scrapy/commands/__init__.py:50-50]()"}
    F -- "Yes" --> G["CrawlerProcess / AsyncCrawlerProcess [scrapy/cmdline.py:206-213]()"]
    F -- "No" --> H["Direct Execution"]
    G --> I["cmd.run(args, opts) [scrapy/commands/__init__.py:177-178]()"]
    H --> I
```

Sources: [scrapy/cmdline.py:28-84](), [scrapy/cmdline.py:169-216](), [scrapy/commands/__init__.py:46-178](), [scrapy/commands/__init__.py:103-140]()

---

## 10.1. Command Reference

Scrapy provides a rich set of built-in commands for crawling, running single scripts, fetching URLs, generating spiders, inspecting settings, and managing project lifecycles. Commands are divided into project-independent utilities (such as `version` and `genspider` [scrapy/commands/genspider.py:46-171]()) and project-only commands (such as `crawl` [scrapy/commands/crawl.py:12-28]() and `list` [scrapy/commands/list.py:12-23]()).

For complete usage documentation, argument flags, and syntax details for commands including `crawl`, `runspider`, `fetch`, `genspider`, `startproject`, `list`, `settings`, `version`, `bench`, `parse`, `check`, and `edit`, see [Command Reference](#10.1).

Sources: [scrapy/commands/genspider.py:46-171](), [scrapy/commands/list.py:12-23](), [scrapy/commands/crawl.py:12-28]()

---

## 10.2. Scrapy Shell

The Scrapy shell is an interactive Python console designed for testing extraction rules, debugging selectors, and inspecting HTTP responses without running a full spider. It integrates with engines and downloader handlers to fetch pages on the fly and provides helpers like `inspect_response()` for live debugging inside spider callbacks.

For details on interactive debugging, console backends (IPython, BPython, standard Python), and selector evaluation, see [Scrapy Shell](#10.2).

Sources: [scrapy/cmdline.py:1-242]()

---

## 10.3. Project Generation

Scrapy facilitates rapid project setup using the `startproject` [scrapy/commands/startproject.py:35-141]() and `genspider` [scrapy/commands/genspider.py:46-171]() commands. These utilities copy directory structures, render configuration templates (`scrapy.cfg`, `settings.py`, `items.py`) [scrapy/commands/startproject.py:19-25](), and generate spider classes from pre-defined templates [scrapy/commands/genspider.py:53-54](). Shell completion helpers are also available in `extras/` to improve CLI ergonomics.

For details on project directory layouts, template rendering, and custom spider generation templates, see [Project Generation](#10.3).

Sources: [scrapy/commands/genspider.py:46-171](), [scrapy/commands/startproject.py:19-141]()

---

