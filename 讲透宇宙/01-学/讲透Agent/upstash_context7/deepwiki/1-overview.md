<!-- source: DeepWiki mcp.deepwiki.com · repo upstash/context7 · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/adding-libraries.mdx](docs/adding-libraries.mdx)
- [docs/clients/pi.mdx](docs/clients/pi.mdx)
- [docs/contact.mdx](docs/contact.mdx)
- [docs/installation.mdx](docs/installation.mdx)
- [docs/overview.mdx](docs/overview.mdx)
- [docs/plans-pricing.mdx](docs/plans-pricing.mdx)
- [docs/resources/all-clients.mdx](docs/resources/all-clients.mdx)
- [docs/resources/troubleshooting.mdx](docs/resources/troubleshooting.mdx)
- [i18n/README.ko.md](i18n/README.ko.md)
- [package.json](package.json)
- [packages/mcp/README.md](packages/mcp/README.md)
- [packages/mcp/src/lib/auth/auth-prompt.ts](packages/mcp/src/lib/auth/auth-prompt.ts)

</details>



## Purpose and Scope

This document provides a technical overview of Context7, an MCP (Model Context Protocol) platform that delivers up-to-date, version-specific documentation to AI coding assistants. This page covers the core problem Context7 solves, its high-level architecture, and how it integrates into developer workflows.

Context7 ensures that LLMs have access to the latest library documentation, preventing common issues like outdated code generation and API hallucinations. It functions as a bridge between the "Natural Language Space" of developer prompts and the "Code Entity Space" of specific library versions and documentation snippets.

For detailed information about specific components, see:
* [Features and Capabilities](#1.1) — Detail the core capabilities including MCP tools, multi-client support, version-specific docs, and skill management.
* [Supported MCP Clients](#1.2) — Comprehensive list of 30+ supported clients across code editors, AI agents, and CLI tools.
* [How It Works](#1.3) — Explain the two-phase workflow (resolve-library-id, query-docs) and privacy-first architecture.

## What is Context7?

Context7 is a documentation delivery system that provides AI coding assistants with current, version-specific documentation and code examples for software libraries. The system operates primarily as an MCP server, making library documentation accessible to 30+ AI coding assistants including Cursor, Claude Code, VS Code Copilot, and Windsurf [README.md:39-43](), [docs/resources/all-clients.mdx:6-7]().

The platform consists of several key components:

- **MCP Server**: Implemented in `@upstash/context7-mcp`, it exposes documentation retrieval tools via the Model Context Protocol [package.json:12-12](), [packages/mcp/README.md:126-126]().
- **Public API**: REST endpoints at `https://mcp.context7.com/mcp` for remote access and `https://mcp.context7.com/mcp/oauth` for authenticated connections [README.md:59-59](), [docs/resources/all-clients.mdx:20-29]().
- **Documentation Store**: Indexed, searchable library documentation with LLM-powered ranking.
- **Client SDKs**: TypeScript packages for direct integration such as `@upstash/context7-sdk` and `@upstash/context7-tools-ai-sdk` [package.json:11-13]().
- **CLI Tools**: The `ctx7` command-line interface for managing AI coding skills and performing manual lookups [README.md:101-105](), [README.md:127-127]().
- **Pi Coding Agent Extension**: Official extension `@upstash/context7-pi` for native tool registration in the Pi agent [docs/clients/pi.mdx:128]().

**Sources:** [README.md:5-43](), [package.json:1-17](), [docs/resources/all-clients.mdx:6-29](), [packages/mcp/README.md:126-126](), [docs/clients/pi.mdx:128]()

## Problems Solved

### Outdated Training Data
LLMs rely on training data with fixed cutoffs. Context7 pulls up-to-date, version-specific documentation straight from the source [README.md:11-21](), [docs/overview.mdx:17-19]().

### API Hallucination
Without current docs, LLMs invent non-existent APIs. Context7 fetches real code examples and documentation into the LLM's context [README.md:33-37](), [docs/overview.mdx:37-37]().

### Generic Version Handling
Context7 allows users to specify versions directly in prompts (e.g., "Next.js 14 middleware"), and the system automatically matches the appropriate documentation version [README.md:75-83]().

**Sources:** [README.md:11-37](), [README.md:75-83](), [docs/overview.mdx:17-37]()

## High-Level Architecture

The following diagram illustrates how Context7 bridges the gap between a developer's natural language intent and the specific code entities stored in the Context7 backend.

### System Data Flow: Intent to Code Entity

```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        Prompt["'How do I use Supabase auth?'"]
        Trigger["'use context7' / 'use library /supabase/supabase'"]
    end

    subgraph "Context7 MCP Server (@upstash/context7-mcp)"
        ResolveTool["resolve-library-id"]
        QueryTool["query-docs"]
    end

    subgraph "Code Entity Space (Backend Assets)"
        LibID["Library ID: /supabase/supabase"]
        DocSnippet["Auth API Reference Snippets"]
        CodeExample["Email/Password Sign-up Code"]
    end

    Prompt --> Trigger
    Trigger --> ResolveTool
    ResolveTool -->|"Search Match"| LibID
    LibID --> QueryTool
    QueryTool -->|"Retrieve"| DocSnippet
    QueryTool -->|"Retrieve"| CodeExample
    DocSnippet -->|"Inject to LLM"| Prompt
```

**Sources:** [README.md:23-35](), [README.md:65-73](), [README.md:106-114]()

### Monorepo Structure and Components

Context7 is organized as a monorepo using `pnpm` workspaces [package.json:6-8]().

```mermaid
graph LR
    subgraph "Monorepo: @upstash/context7"
        CLI["packages/cli<br/>(ctx7 command)"]
        MCP["packages/mcp<br/>(@upstash/context7-mcp)"]
        SDK["packages/sdk<br/>(@upstash/context7-sdk)"]
        AISDK["packages/tools-ai-sdk<br/>(@upstash/context7-tools-ai-sdk)"]
        PI["packages/pi<br/>(@upstash/context7-pi)"]
    end

    subgraph "External Integrations"
        Cursor["Cursor IDE"]
        Claude["Claude Code"]
        Vercel["Vercel AI SDK"]
        PiAgent["Pi Coding Agent"]
    end

    CLI -->|"Setup/Skills"| Cursor
    CLI -->|"Setup/Skills"| Claude
    MCP -->|"stdio/HTTP"| Cursor
    MCP -->|"stdio/HTTP"| Claude
    SDK --> AISDK
    AISDK --> Vercel
    PI --> PiAgent
```

**Sources:** [package.json:6-17](), [README.md:39-43](), [README.md:51-56](), [README.md:126-127](), [docs/clients/pi.mdx:128]()

## Core Capabilities

Context7 provides two primary methods for AI agents to interact with documentation:

1.  **Library Resolution**: Converting a human-readable name (e.g., "Supabase") into a unique system identifier (`/supabase/supabase`) via the `resolve-library-id` tool [README.md:108-110]().
2.  **Documentation Retrieval**: Fetching specific, relevant snippets of text and code based on a technical query via the `query-docs` tool [README.md:111-114]().

For a deep dive into these tools and how they are implemented, see [Features and Capabilities](#1.1) and [How It Works](#1.3).

## Integration and Deployment

Context7 can be deployed in two modes:
*   **Remote**: Connecting to `https://mcp.context7.com/mcp` using an API key or OAuth [README.md:59-59](), [docs/resources/all-clients.mdx:20-29]().
*   **Local**: Running the server locally via `npx ctx7 setup` or direct execution of `@upstash/context7-mcp` using `npx`, `bunx`, or `deno` [README.md:51-53](), [docs/resources/all-clients.mdx:42-43](), [docs/resources/troubleshooting.mdx:39-61](). The `ctx7 setup` command can also target specific clients like Cursor, Claude, or OpenCode [README.md:55-56](), [packages/mcp/src/lib/auth/auth-prompt.ts:22-24]().

The system supports a wide array of clients, including specialized setup for Cursor, Claude Code, VS Code, and Pi. For a full list of supported environments, see [Supported MCP Clients](#1.2).

**Sources:** [README.md:44-59](), [docs/resources/all-clients.mdx:6-29](), [packages/mcp/README.md:50-140](), [docs/resources/troubleshooting.mdx:39-61](), [packages/mcp/src/lib/auth/auth-prompt.ts:22-24]()

---

