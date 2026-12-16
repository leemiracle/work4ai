<!-- source: DeepWiki mcp.deepwiki.com · repo github/copilot-cli · page 3 User Guide · fetched 2026-11-19 -->

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [changelog.md](changelog.md)

</details>



This page provides a high-level guide to GitHub Copilot CLI workflows and features. The CLI brings AI-powered coding assistance into the terminal: users can describe tasks in natural language, work with an agent that understands their code and GitHub context, and choose whether to approve proposed actions [README.md:5-5](), [README.md:14-20]().

For installation and initial setup, see [Installation & Prerequisites](#2.1) and [Authentication & First Launch](#2.2). For configuration and extensibility, see [Configuration & Extensibility](#5). For internal design, see [Architecture & Technical Details](#6).

Sources: [README.md:5-20]()

## Core Workflow Overview

A typical workflow is to launch `copilot` in a folder containing code, describe a task, and collaborate with the agent as it helps build, debug, understand, or refactor the code. The CLI supports natural-language interaction, slash commands, model selection, and GitHub integration. Proposed actions are subject to user approval [README.md:14-20](), [README.md:99-103](), [README.md:118-123]().

For an introduction to interactive prompts and session basics, see [Interactive Session Basics](#3.1). For the full command reference, see [Slash Commands Reference](#3.2).

Sources: [README.md:14-20](), [README.md:99-103](), [README.md:118-123]()

### System Flow: Natural Language to CLI Features

This diagram links user-facing tasks to the named CLI entry points described in the available documentation.

```mermaid
flowchart LR
    User["Natural language request"]
    Workspace["Code-containing folder"]
    Copilot["copilot"]
    Model["/model"]
    GitHub["GitHub repositories issues and pull requests"]
    User --> Copilot
    Workspace --> Copilot
    Copilot --> Model
    Copilot --> GitHub
```

Sources: [README.md:14-20](), [README.md:99-103](), [README.md:118-123]()

## Session Lifecycle and State Management

Sessions provide the setting for interactive work with the CLI. The available overview describes launching `copilot` in a code-containing folder and using natural language to work with the agent; it does not specify session storage or lifecycle details [README.md:118-120]().

For creating, resuming, exporting, and managing session history, see [Session Management & History](#3.3).

Sources: [README.md:118-120]()

### Session Entry Points

```mermaid
flowchart LR
    Folder["Code-containing folder"]
    Launch["copilot"]
    Prompt["Natural language prompt"]
    Session["Interactive coding session"]
    Folder --> Launch --> Session
    Prompt --> Session
```

Sources: [README.md:99-103](), [README.md:118-120]()

## Input Methods and Context Building

Natural-language prompts are the primary described way to ask the CLI for help with coding tasks. Slash commands provide additional controls: the documented examples include `/login` for authentication and `/model` for choosing a model [README.md:107-107](), [README.md:118-123]().

For input handling, timelines, and basic interaction patterns, see [Interactive Session Basics](#3.1). For command details, see [Slash Commands Reference](#3.2). For context windows and token management, see [Context & Token Management](#3.7).

Sources: [README.md:107-107](), [README.md:118-123]()

### From User Request to CLI Entry Point

```mermaid
flowchart LR
    Intent["Ask to build debug or understand code"]
    Prompt["Natural language prompt"]
    CLI["copilot"]
    Login["/login"]
    Model["/model"]
    Intent --> Prompt --> CLI
    CLI --> Login
    CLI --> Model
```

Sources: [README.md:5-5](), [README.md:99-107](), [README.md:118-123]()

## Model Selection and Usage

The README identifies Claude Sonnet 4.5 as the default model and `/model` as the command for choosing among available models, including Claude Sonnet 4 and GPT-5 [README.md:122-123](). Each prompt reduces the user’s monthly premium-request quota by one [README.md:154-154]().

For model options, reasoning effort, and provider configuration, see [Model Selection & Usage](#3.4).

Sources: [README.md:122-123](), [README.md:154-154]()

## Tool Execution and Permissions

The CLI is designed to preview actions and require explicit approval before they are executed [README.md:20-21](). This approval workflow is part of the CLI’s broader agentic capabilities for building, editing, debugging, and refactoring code [README.md:18-20]().

For execution details, permission controls, and approval options, see [Tool Execution & Permissions](#3.5). For sandboxing and command isolation, see [Sandboxing & Command Isolation](#3.10).

Sources: [README.md:18-21]()

## Agent Modes and Subagents

The README describes agentic assistance for complex tasks and identifies Autopilot as an experimental mode that encourages the agent to continue working until a task is complete. It can be enabled with `--experimental` or `/experimental`; once enabled, the setting persists in configuration [README.md:141-148](), [README.md:150-153]().

For available modes and subagent delegation, see [Agent Modes & Subagents](#3.6). For background delegation workflows, see [Async Task Delegation](#3.8).

Sources: [README.md:141-153]()

## Context and Token Management

The available overview identifies a monthly premium-request cost for prompts: each prompt reduces the monthly quota by one [README.md:154-154](). Details of context windows, token tracking, compaction, and memory are covered separately.

For those details, see [Context & Token Management](#3.7).

Sources: [README.md:154-154]()

## Async Task Delegation

The CLI’s documented agentic capabilities include planning and executing complex tasks. The available overview does not describe background task controls or queue behavior [README.md:18-18]().

For asynchronous delegation and task queue workflows, see [Async Task Delegation](#3.8).

Sources: [README.md:18-18]()

## UI Modes and Accessibility

The CLI runs in the terminal and supports Linux, macOS, and Windows; Windows requires PowerShell v6 or higher [README.md:26-35](). The available overview does not detail accessibility settings or terminal interaction modes.

For terminal UI modes, accessibility, and keyboard and mouse interactions, see [UI Modes & Accessibility](#3.9).

Sources: [README.md:26-35]()

## Sandboxing and Command Isolation

The README describes user approval as a core control over proposed actions [README.md:20-21](). It does not detail sandbox flags, filesystem rules, network proxying, or escalation behavior.

For sandbox configuration and command isolation, see [Sandboxing & Command Isolation](#3.10).

Sources: [README.md:20-21]()

---

