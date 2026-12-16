<!-- source: DeepWiki mcp.deepwiki.com · repo upstash/context7 · page 15 Usage Guide · fetched 2026-11-13 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tips.mdx](docs/tips.mdx)

</details>



This page presents high-level best practices and usage patterns for leveraging Context7 effectively in your AI-assisted coding workflows. It introduces core concepts of prompt-based invocation, interactions with the MCP client, and privacy considerations, linking to detailed child pages for specific topics.

For installation instructions and client setup, see [Installation and Setup](#3). For tool-level details, refer to [MCP Tools Reference](#4). For API integration, visit [Public API Reference](#5).

---

## Overview

Context7 integrates up-to-date, version-specific library documentation directly into AI coding assistants via the Model Context Protocol (MCP) or CLI. It empowers tools like Cursor, Claude Code, and VS Code Copilot Chat to fetch fresh docs from source repositories, avoiding outdated training data or hallucinated APIs [docs/overview.mdx:7-19]().

Usage is mainly via two modes:

- **Explicit invocation**: Add the keyword `use context7` to a natural language prompt, triggering Context7’s tools in the MCP client [docs/overview.mdx:21-30]().
- **Automatic invocation**: Configure client rules (like `CLAUDE.md` or Cursor rules) to detect code-related queries and auto-invoke Context7 without extra user input [packages/cli/src/setup/templates.ts:6-16]().

Behind the scenes, Context7 operates a two-phase workflow:
1. **Library resolution** — convert library references into canonical Context7 library IDs (e.g., `/vercel/next.js`) [packages/cli/src/commands/docs.ts:52-115]().
2. **Documentation retrieval** — fetch relevant code and info snippets for the resolved library [packages/cli/src/commands/docs.ts:117-216]().

**Sources:** [docs/overview.mdx:7-30](), [packages/cli/src/setup/templates.ts:6-16](), [packages/cli/src/commands/docs.ts:52-216]()

---

## Basic Usage Workflow

### Interaction Flow Overview

```mermaid
graph TB
    User["Developer writes prompt"]
    Keyword["Add 'use context7' or auto-invoke rule"]
    AI["AI assistant (Cursor, Claude Code, etc)"]
    MCP["MCP Client / CLI"]
    Resolve["resolve-library-id (Tool/Command)"]
    QueryDocs["query-docs (Tool/Command)"]
    Response["AI generates response with docs"]
    
    User --> Keyword
    Keyword --> AI
    AI --> MCP
    
    MCP --> Resolve
    Resolve --> QueryDocs
    QueryDocs --> AI
    AI --> Response
    Response --> User
```

This sequence illustrates how Context7 augments AI coding tools with fresh documentation, starting from user prompt to final code or info-rich response.

**Sources:** [docs/overview.mdx:33-35](), [skills/find-docs/SKILL.md:37-47](), [rules/context7-mcp.md:5-10]()

---

### Prompt Patterns

Context7 supports various prompt design patterns to optimize documentation retrieval:

| Pattern | Example Prompt | Description |
|-----------------|-----------------------|-------------|
| **Basic keyword** | `Create JWT middleware. use context7` | General case; triggers resolution and query [docs/overview.mdx:21-25](). |
| **Explicit library** | `use library /vercel/next.js to configure middleware` | Directly specify ID; bypasses `resolve-library-id` [skills/find-docs/SKILL.md:49-50](). |
| **Version-specific** | `How do I set up Next.js 14 middleware? use context7` | Resolves to versioned IDs like `/vercel/next.js/v14.3.0` [rules/context7-cli.md:14](). |
| **Multi-concept** | Complex prompts involving distinct topics | AI should split into separate `query-docs` calls [rules/context7-mcp.md:9](). |

**Sources:** [docs/overview.mdx:21-25](), [skills/find-docs/SKILL.md:49-50](), [rules/context7-cli.md:14](), [rules/context7-mcp.md:9]()

---

## Two-Phase Tool Invocation Workflow

The core Context7 workflow consists of two distinct steps performed by the AI agent.

### Phase 1: Library Resolution

This step transforms ambiguous names into a canonical library ID.

```mermaid
sequenceDiagram
    participant User
    participant LLM as AI Assistant
    participant ResolveTool as resolve-library-id / 'ctx7 library'
    participant API as Context7 API (/v2/libs/search)
    
    User->>LLM: "Create Next.js middleware use context7"
    
    LLM->>ResolveTool: libraryName="Next.js", query="middleware"
    ResolveTool->>API: Search libraries
    API-->>ResolveTool: Results (ID: /vercel/next.js, score: 95)
    ResolveTool-->>LLM: libraryId resolved
```

- **Logic**: Agents pick the best match based on name similarity, description relevance, snippet count, and reputation [skills/find-docs/SKILL.md:79-87]().
- **Source Code**: Handled by `resolveCommand` in the CLI [packages/cli/src/commands/docs.ts:52-115]().

### Phase 2: Documentation Retrieval

This step fetches relevant documentation and code snippets for the resolved library.

```mermaid
sequenceDiagram
    participant LLM as AI Assistant
    participant QueryTool as query-docs / 'ctx7 docs'
    participant API as Context7 API (/v2/context)
    
    LLM->>QueryTool: libraryId="/vercel/next.js", query="JWT middleware"
    QueryTool->>API: Fetch context
    API-->>QueryTool: { codeSnippets: [...], infoSnippets: [...] }
    QueryTool-->>LLM: Docs injected into AI context
```

- **Logic**: Queries should be specific. If the question spans multiple concepts (e.g., "auth and caching"), the agent should make separate calls [rules/context7-mcp.md:9]().
- **Source Code**: Handled by `queryCommand` in the CLI [packages/cli/src/commands/docs.ts:117-216]().

**Sources:** [skills/find-docs/SKILL.md:53-130](), [rules/context7-mcp.md:7-10](), [packages/cli/src/commands/docs.ts:52-216]()

---

## Best Practices

| Practice | Implementation | Benefit |
|-----------|-------------|---------|
| **Specific Queries** | Use full questions, not single words like "auth" | Higher relevance in RAG ranking [skills/find-docs/SKILL.md:120-128](). |
| **Concept Isolation** | Split multi-topic questions into separate tool calls | Prevents shallow results from diluted ranking [rules/context7-mcp.md:9](). |
| **Official Naming** | Use "Next.js" instead of "nextjs" | Improves library resolution accuracy [rules/context7-cli.md:7-8](). |
| **Version Tags** | Mention version numbers in the prompt | Triggers version-specific doc retrieval [skills/find-docs/SKILL.md:92-104](). |
| **Authentication** | Use `ctx7 login` or `CONTEXT7_API_KEY` | Avoids quota errors and unlocks private docs [skills/find-docs/SKILL.md:132-142](). |

**Sources:** [skills/find-docs/SKILL.md:92-142](), [rules/context7-mcp.md:9](), [rules/context7-cli.md:7-8]()

---

## Privacy and Data Flow

Context7 employs a privacy-conscious architecture. While the LLM processes your local source code, the Context7 tools only send sanitized library names and specific queries to the backend.

```mermaid
graph LR
    subgraph "Local Environment (User Machine)"
        Code["Sensitive Source Code"]
        Prompt["User Prompt"]
        Agent["AI Agent / IDE"]
    end
    
    subgraph "Tool Layer (MCP/CLI)"
        Sanitize["Sanitized Query & Lib Name"]
    end
    
    subgraph "Context7 Cloud"
        Backend["Context7 Index / API"]
        Docs["Public/Private Docs"]
    end
    
    Prompt --> Agent
    Code --> Agent
    Agent --> Sanitize
    Sanitize -- "GET /v2/context" --> Backend
    Backend -- "Snippets" --> Agent
    Agent -- "Final Answer" --> Prompt
```

- **Isolation**: Raw source code files are not indexed when documentation is present [docs/adding-libraries.mdx:35]().
- **Control**: Users can exclude specific folders via `context7.json` [docs/adding-libraries.mdx:22]().

**Sources:** [docs/adding-libraries.mdx:22-35](), [packages/cli/src/setup/templates.ts:29-30]()

---

## Child Pages

For detailed guidance on specific usage topics, see:

- [Auto-Invoke Rules](#15.1) — Configuring rules in Cursor, Claude Code `CLAUDE.md`, and `AGENTS.md` for automatic Context7 invocation. For details, see [Auto-Invoke Rules](#15.1).
- [Library Identification](#15.2) — Using `use context7` vs `use library /owner/repo` for explicit vs implicit library resolution. For details, see [Library Identification](#15.2).
- [Documentation Retrieval Workflow](#15.3) — Two-phase workflow explanation and when to skip `resolve-library-id` by providing library ID directly. For details, see [Documentation Retrieval Workflow](#15.3).
- [Version Specification](#15.4) — Requesting version-specific documentation in prompts and using version tags. For details, see [Version Specification](#15.4).

**Sources:** [docs/tips.mdx:6-38]()

---

