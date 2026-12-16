<!-- source: DeepWiki mcp.deepwiki.com · repo upstash/context7 · page 7 AI SDK Tools · fetched 2026-11-13 -->

# AI SDK Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/tools-ai-sdk/src/agents/context7.ts](packages/tools-ai-sdk/src/agents/context7.ts)
- [packages/tools-ai-sdk/src/index.ts](packages/tools-ai-sdk/src/index.ts)
- [packages/tools-ai-sdk/src/prompts/index.ts](packages/tools-ai-sdk/src/prompts/index.ts)
- [packages/tools-ai-sdk/src/tools/index.ts](packages/tools-ai-sdk/src/tools/index.ts)
- [packages/tools-ai-sdk/src/tools/types.ts](packages/tools-ai-sdk/src/tools/types.ts)

</details>



The `@upstash/context7-tools-ai-sdk` package provides Vercel AI SDK-compatible tools for integrating Context7 documentation retrieval into AI agent workflows. This package wraps the Context7 SDK into tool definitions that can be used with AI SDK's `generateText`, `streamText`, and agent orchestration features.

For direct SDK usage without AI SDK integration, see [TypeScript SDK](#6). For MCP protocol integration, see [MCP Tools Reference](#4).

---

## Architecture Overview

The following diagram illustrates how the AI SDK tools bridge the gap between a natural language prompt and the specific code entities in the Context7 ecosystem.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserPrompt["User Prompt:<br/>'How to use React hooks?'"]
        AISDKModel["AI SDK Model<br/>generateText/streamText"]
    end
    
    subgraph "CodeEntitySpace_Tools"
        resolveLibraryIdTool["resolveLibraryId tool<br/>[packages/tools-ai-sdk/src/tools/resolve-library-id.ts]"]
        queryDocsTool["queryDocs tool<br/>[packages/tools-ai-sdk/src/tools/query-docs.ts]"]
        Context7Agent["class Context7Agent<br/>[packages/tools-ai-sdk/src/agents/context7.ts]"]
    end
    
    subgraph "CodeEntitySpace_SDK"
        Context7Class["class Context7<br/>[packages/sdk/src/client.ts]"]
        SearchMethod["searchLibrary()"]
        GetContextMethod["getContext()"]
    end
    
    UserPrompt --> AISDKModel
    AISDKModel -->|"calls"| resolveLibraryIdTool
    AISDKModel -->|"calls"| queryDocsTool
    AISDKModel -->|"orchestrated by"| Context7Agent
    
    resolveLibraryIdTool -->|"uses"| SearchMethod
    queryDocsTool -->|"uses"| GetContextMethod
    
    SearchMethod -->|"API Request"| SearchAPI["GET /v2/libs/search"]
    GetContextMethod -->|"API Request"| ContextAPI["GET /v2/context"]
```

**Sources:** [packages/tools-ai-sdk/src/index.ts:1-21](), [packages/tools-ai-sdk/src/agents/context7.ts:38-64]()

---

## Installation and Setup

### Package Installation

Install the AI SDK tools package along with its required peer dependencies. The package is built to work with the Vercel AI SDK (Core and Providers).

```bash
npm install @upstash/context7-tools-ai-sdk ai zod
```

**Prerequisites:**
- **API Key:** Requires a Context7 API key, typically provided via the `CONTEXT7_API_KEY` environment variable. The `Context7ToolsConfig` interface defines the `apiKey` property [packages/tools-ai-sdk/src/tools/types.ts:4-9]().
- **Peer Dependencies:** `ai` (>= 6.0.0) and `zod` (>= 4.0.0).

For detailed setup instructions, see [Installation and Setup](#7.1).

**Sources:** [packages/tools-ai-sdk/src/tools/types.ts:4-9]()

---

## Tools Reference

The package exports two core tools. These tools are designed to be used in a two-phase workflow: first resolving a library name to a unique ID, then querying that ID for specific documentation content.

### Tool Mapping to Code Entities

```mermaid
graph LR
    subgraph "AISDKToolCall"
        TC1["toolName: 'resolveLibraryId'"]
        TC2["toolName: 'queryDocs'"]
    end

    subgraph "InternalExecution"
        RLI["resolveLibraryId()<br/>[packages/tools-ai-sdk/src/tools/resolve-library-id.ts]"]
        QD["queryDocs()<br/>[packages/tools-ai-sdk/src/tools/query-docs.ts]"]
    end

    subgraph "Context7SDKInteraction"
        SDK_S["searchLibrary(query, libraryName)"]
        SDK_C["getContext(query, libraryId, { type: 'txt' })"]
    end

    TC1 --> RLI
    TC2 --> QD
    RLI --> SDK_S
    QD --> SDK_C
```

**Core Tools:**
- `resolveLibraryId`: Converts a package/product name into a Context7-compatible ID (e.g., `/reactjs/react.dev`) [packages/tools-ai-sdk/src/tools/index.ts:1]().
- `queryDocs`: Retrieves up-to-date documentation and code examples using a library ID and a specific query [packages/tools-ai-sdk/src/tools/index.ts:2]().

For a full parameter reference and response formats, see [Tools Reference](#7.2).

**Sources:** [packages/tools-ai-sdk/src/index.ts:5](), [packages/tools-ai-sdk/src/tools/index.ts:1-2]()

---

## Context7 Agent

The `Context7Agent` class is a pre-configured implementation of the `ToolLoopAgent`. It orchestrates the library resolution and documentation retrieval process automatically using an internal system prompt.

### Implementation Details
- **Class:** `Context7Agent` extends `ToolLoopAgent` [packages/tools-ai-sdk/src/agents/context7.ts:38]().
- **Default Prompt:** Uses `AGENT_PROMPT`, which enforces a strict workflow: resolve first, then query [packages/tools-ai-sdk/src/agents/context7.ts:55](), [packages/tools-ai-sdk/src/prompts/index.ts:3]().
- **Default Stop Condition:** Typically stops after 5 steps (`stepCountIs(5)`) to prevent infinite loops while allowing multi-step research [packages/tools-ai-sdk/src/agents/context7.ts:42]().

For details on the agent workflow and custom instructions, see [Context7 Agent](#7.3).

**Sources:** [packages/tools-ai-sdk/src/agents/context7.ts:1-64](), [packages/tools-ai-sdk/src/prompts/index.ts:3]()

---

## Usage Examples

Context7 tools can be integrated directly into Vercel AI SDK functions or used via the specialized agent.

### Example: Basic Tool Integration
```typescript
import { generateText, stepCountIs } from "ai";
import { resolveLibraryId, queryDocs } from "@upstash/context7-tools-ai-sdk";

const { text } = await generateText({
  model: openai("gpt-4o"),
  prompt: "How do I use React Server Components?",
  tools: {
    resolveLibraryId: resolveLibraryId(),
    queryDocs: queryDocs(),
  },
  stopWhen: stepCountIs(5),
});
```

### Example: Pre-built Agent
```typescript
import { Context7Agent } from "@upstash/context7-tools-ai-sdk";
import { anthropic } from "@ai-sdk/anthropic";

const agent = new Context7Agent({
  model: anthropic("claude-3-5-sonnet-latest"),
});

const { text } = await agent.generate({
  prompt: 'How do I use React Server Components?',
});
```

For more examples including streaming and custom configurations, see [Usage Examples](#7.4).

**Sources:** [packages/tools-ai-sdk/src/agents/context7.ts:23-36]()

---

