<!-- source: DeepWiki mcp.deepwiki.com · repo oraios/serena · page 5 Project System · fetched 2026-11-22 -->

# Project System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/serena/agent.py](src/serena/agent.py)
- [src/serena/cli.py](src/serena/cli.py)
- [src/serena/config/serena_config.py](src/serena/config/serena_config.py)
- [src/serena/ls_manager.py](src/serena/ls_manager.py)
- [src/serena/project.py](src/serena/project.py)
- [src/serena/resources/project.template.yml](src/serena/resources/project.template.yml)
- [src/serena/resources/serena_config.template.yml](src/serena/resources/serena_config.template.yml)
- [test/serena/config/test_serena_config.py](test/serena/config/test_serena_config.py)
- [test/serena/repl/__init__.py](test/serena/repl/__init__.py)
- [test/serena/repl/api/__init__.py](test/serena/repl/api/__init__.py)
- [test/serena/repl/api/test_cfg_api.py](test/serena/repl/api/test_cfg_api.py)
- [test/serena/repl/api/test_edit_api.py](test/serena/repl/api/test_edit_api.py)
- [test/serena/repl/api/test_fs_api.py](test/serena/repl/api/test_fs_api.py)
- [test/serena/repl/api/test_jetbrains_api.py](test/serena/repl/api/test_jetbrains_api.py)
- [test/serena/repl/api/test_mem_api.py](test/serena/repl/api/test_mem_api.py)
- [test/serena/repl/api/test_shell_api.py](test/serena/repl/api/test_shell_api.py)
- [test/serena/repl/test_repl.py](test/serena/repl/test_repl.py)
- [test/serena/test_ls_file_sync.py](test/serena/test_ls_file_sync.py)
- [test/serena/test_project.py](test/serena/test_project.py)

</details>



This page provides a high-level overview of how Serena manages software projects through the `Project` class (`[src/serena/project.py:62-80]()`). The project system coordinates configuration loading via `ProjectConfig` (`[src/serena/config/serena_config.py:234-237]()`), language backend orchestration via `LanguageServerManager` (`[src/serena/ls_manager.py:76-80]()`), persistent storage via `MemoryManager` (`[src/serena/project.py:86-90]()`), file scanning and ignore pattern resolution (`[src/serena/project.py:115-137]()`), and cross-project queries (`[src/serena/cli.py:1-45]()`). It serves as the core runtime context for all agent operations.

## Project Architecture

The project system bridges high-level agent instructions to concrete file system entities, configurations, and language server backends. The following diagram illustrates how user-facing concepts map directly to underlying code classes and files.

**Diagram: Natural Language Space to Code Entity Space for Projects**
```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NLProj["Active Project Context"]
        NLConfig["Project Settings & Ignores"]
        NLMem["Persistent Memories"]
        NLLS["Language Server Integration"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        P["Project [src/serena/project.py:62-80]"]
        PC["ProjectConfig [src/serena/config/serena_config.py:234-237]"]
        MM["MemoryManager [src/serena/project.py:86-90]"]
        LSM["LanguageServerManager [src/serena/ls_manager.py:76-80]"]
        SC["SerenaConfig [src/serena/config/serena_config.py]"]
    end

    NLProj -->|"instantiates"| P
    NLConfig -->|"parses into"| PC
    NLMem -->|"managed by"| MM
    NLLS -->|"orchestrated by"| LSM

    P -->|"owns"| PC
    P -->|"owns"| MM
    P -->|"manages"| LSM
    P -->|"references"| SC
```
Sources: [`src/serena/project.py:62-90](), [`src/serena/config/serena_config.py:234-237](), [`src/serena/ls_manager.py:76-80]()

---

## Project Lifecycle

A project goes through discovery, loading, and runtime activation before the agent can interact with it. Project roots are discovered by searching upward from the current working directory for `.serena/project.yml` or `.git` boundaries using `find_project_root` (`[src/serena/cli.py:71-108]()`). Once identified, `Project.load()` initializes the configuration and directories (`[src/serena/project.py:62-80]()`), while the `SerenaAgent` triggers runtime activation, launching the appropriate language servers via `LanguageServerManager` (`[src/serena/ls_manager.py:105-158]()`).

For details on project loading, trust checks, shutdown procedures, and activation messages, see [Project Lifecycle](#5.1).

Sources: [`src/serena/cli.py:71-108](), [`src/serena/project.py:62-80](), [`src/serena/ls_manager.py:105-158]()

---

## Memory Management

Serena maintains persistent project documentation and LLM context through `MemoryManager` (`[src/serena/project.py:86-90]()`). Memories are stored as Markdown files inside the project's `.serena/memories/` directory (`[src/serena/project.py:86-90]()`), allowing the agent to read, write, and reference documentation across sessions using `mem:<name>` syntax (`[test/serena/repl/api/test_mem_api.py:46-65]()`).

For details on persistent named memories, reference analysis, maintenance prompts, and dashboard integration, see [Memory Management](#5.2).

Sources: [`src/serena/project.py:86-90](), [`test/serena/repl/api/test_mem_api.py:46-65]()

---

## File Operations and Ignore Patterns

File scanning and path validation are handled by combining global configuration rules, project configurations, and nested `.gitignore` files parsed via `GitignoreParser` (`[src/serena/project.py:23-23]()`). To ensure prompt project activation, ignore specs are gathered asynchronously in a background thread `_gather_ignorespec` (`[src/serena/project.py:115-137]()`).

For details on directory scanning, path confinement, atomic writes, and language composition detection, see [File Operations and Ignore Patterns](#5.3).

Sources: [`src/serena/project.py:23-23](), [`src/serena/project.py:115-137]()

---

## Cross-Project Querying

Serena enables agents working within one active repository to query symbols and definitions from other registered or remote projects. This is accomplished via the `ProjectServer` Flask service (`[src/serena/cli.py:1-45]()`) and `QueryProjectTool`, allowing seamless code inspection across separate codebases.

For details on the `ProjectServer` service, `ProjectServerClient`, and REPL external project integration, see [Cross-Project Querying](#5.4).

Sources: [`src/serena/cli.py:1-45]()

---

