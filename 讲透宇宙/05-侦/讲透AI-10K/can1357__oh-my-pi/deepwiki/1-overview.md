<!-- source: DeepWiki mcp.deepwiki.com · repo can1357/oh-my-pi · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.config/nextest.toml](.config/nextest.toml)
- [AGENTS.md](AGENTS.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [bun.lock](bun.lock)
- [crates/pi-natives/src/syntaxes/Markdown.sublime-syntax](crates/pi-natives/src/syntaxes/Markdown.sublime-syntax)
- [docs/environment-variables.md](docs/environment-variables.md)
- [docs/provider-quirks.md](docs/provider-quirks.md)
- [docs/providers.md](docs/providers.md)
- [packages/agent/package.json](packages/agent/package.json)
- [packages/ai/package.json](packages/ai/package.json)
- [packages/catalog/src/compat/auth-ids.ts](packages/catalog/src/compat/auth-ids.ts)
- [packages/catalog/src/compat/provider-ids.ts](packages/catalog/src/compat/provider-ids.ts)
- [packages/catalog/src/compat/rules/auth/_order.kdl](packages/catalog/src/compat/rules/auth/_order.kdl)
- [packages/coding-agent/README.md](packages/coding-agent/README.md)
- [packages/coding-agent/package.json](packages/coding-agent/package.json)
- [packages/coding-agent/src/cli/help-extra.ts](packages/coding-agent/src/cli/help-extra.ts)
- [packages/natives/package.json](packages/natives/package.json)
- [packages/stats/package.json](packages/stats/package.json)
- [packages/tui/package.json](packages/tui/package.json)
- [packages/utils/package.json](packages/utils/package.json)
- [scripts/run-rs-task.test.ts](scripts/run-rs-task.test.ts)
- [scripts/run-rs-task.ts](scripts/run-rs-task.ts)

</details>



## Purpose and scope

oh-my-pi (`omp`) is a coding-agent CLI designed for working with software projects through natural-language requests and integrated development tools [README.md:5-6](), [packages/coding-agent/package.json:1-4](). This page introduces the oh-my-pi coding agent, its purpose as an AI-powered terminal assistant, its high-level architecture, and its key capabilities. It serves as a parent overview and links to child pages for installation, setup, repository structure, and detailed technical specs.

Sources: [README.md:5-6](), [packages/coding-agent/package.json:1-4]()

## What is oh-my-pi

The `omp` command acts as the entry point for `@oh-my-pi/pi-coding-agent` [packages/coding-agent/package.json:27-29](). The project provides an AI-powered coding assistant with IDE capabilities wired directly into the terminal workflow [README.md:5-6](). Its core responsibilities span interactive and programmatic coding tools, session management, and cross-platform native execution [packages/coding-agent/package.json:1-4]().

The codebase is organized as a monorepo combining a TypeScript/Bun package ecosystem with Rust crates and N-API native bindings [packages/coding-agent/package.json:1-4](), [packages/agent/package.json:1-5](), [packages/ai/package.json:1-4](), [packages/tui/package.json:1-5](), [packages/natives/package.json:1-4](), [Cargo.toml:1-25]().

Sources: [packages/coding-agent/package.json:1-4](), [packages/agent/package.json:1-5](), [packages/ai/package.json:1-4](), [packages/tui/package.json:1-5](), [packages/natives/package.json:1-4](), [Cargo.toml:1-25]()

## High-level architecture

The architecture bridges user intent from the CLI through agent loops, model clients, terminal user interfaces, and high-performance Rust native crates [bun.lock:77-109](), [packages/agent/package.json:37-44](), [packages/ai/package.json:155-160]().

### Figure 1: Package boundaries from CLI to native layer

```mermaid
flowchart TD
    omp["omp"]
    codingAgent["@oh-my-pi/pi-coding-agent"]
    agentCore["@oh-my-pi/pi-agent-core"]
    piAI["@oh-my-pi/pi-ai"]
    piTui["@oh-my-pi/pi-tui"]
    piNatives["@oh-my-pi/pi-natives"]
    rustCrates["crates/pi-natives"]
    omp --> codingAgent
    codingAgent --> agentCore
    codingAgent --> piAI
    codingAgent --> piTui
    codingAgent --> piNatives
    piNatives --> rustCrates
```

Sources: [packages/coding-agent/package.json:27-29](), [bun.lock:77-109](), [packages/agent/package.json:37-44](), [packages/tui/package.json:40-48](), [packages/natives/package.json:1-4](), [Cargo.toml:6-25]()

### Natural-language intent and code entities

User requests enter via the `omp` binary, getting dispatched through agent orchestrators in `pi-agent-core`, model inference layers in `pi-ai`, and native execution utilities in `pi-natives` [packages/coding-agent/package.json:1-4](), [packages/ai/package.json:1-4](), [packages/natives/package.json:1-4]().

#### Figure 2: Natural-language requests mapped to package entities

```mermaid
flowchart LR
    request["Natural-language request"]
    omp["omp"]
    codingAgent["@oh-my-pi/pi-coding-agent"]
    agentCore["@oh-my-pi/pi-agent-core"]
    piAI["@oh-my-pi/pi-ai"]
    tools["read / bash / edit / write"]
    piNatives["@oh-my-pi/pi-natives"]
    rust["crates/pi-shell / crates/pi-edit / crates/pi-natives"]
    request --> omp --> codingAgent --> agentCore
    agentCore --> piAI
    codingAgent --> tools
    tools --> piNatives --> rust
```

Sources: [packages/coding-agent/package.json:1-4](), [packages/agent/package.json:1-5](), [packages/ai/package.json:1-4](), [packages/natives/package.json:1-4](), [Cargo.toml:6-18]()

#### Figure 3: User-facing capabilities and their code entities

```mermaid
flowchart TD
    developer["Developer intent"]
    cli["omp"]
    session["Session management"]
    models["Unified LLM API"]
    terminal["Differential terminal UI"]
    native["Native Rust bindings"]
    editing["Code editing and execution"]
    developer --> cli
    cli --> session
    session --> models
    cli --> terminal
    session --> editing
    editing --> native
```

Sources: [packages/coding-agent/package.json:1-4](), [packages/ai/package.json:1-4](), [packages/tui/package.json:1-5](), [packages/natives/package.json:1-4]()

## Key capabilities

oh-my-pi combines multi-provider LLM support, advanced coding tools, persistent sessions, and a differential TUI [README.md:29-31](), [README.md:139-153](), [packages/ai/package.json:1-4](), [packages/agent/package.json:1-5](), [packages/tui/package.json:3-5](), [packages/natives/package.json:1-4]().

| Area | Role at a glance |
|---|---|
| Agent and sessions | The coding-agent CLI manages sessions and state; `pi-agent-core` supplies transport abstraction and event handling [packages/coding-agent/package.json:1-4](), [packages/agent/package.json:3-5](). |
| AI integration | `pi-ai` offers a unified LLM API supporting dynamic model discovery and provider configurations [packages/ai/package.json:1-4](). |
| Terminal interface | `pi-tui` provides a reactive terminal UI library featuring differential rendering [packages/tui/package.json:3-5](). |
| Native operations | `pi-natives` supplies Rust bindings for text processing, grep, shell operations, and PTY management [packages/natives/package.json:1-4](). |

Sources: [packages/coding-agent/package.json:1-4](), [packages/agent/package.json:3-5](), [packages/ai/package.json:1-4](), [packages/tui/package.json:3-5](), [packages/natives/package.json:1-4](), [README.md:139-153]()

## Where to go next

- For installation instructions, initial setup, authentication configuration, and basic usage patterns, see [Getting Started](#1.1).
- For a comprehensive map of the monorepo structure across `packages/`, `crates/`, `python/`, and related directories, see [Repository Layout](#1.2).

Sources: [packages/coding-agent/package.json:1-4](), [Cargo.toml:1-25]()

---

