<!-- source: DeepWiki mcp.deepwiki.com · repo mem0ai/mem0 · page 10 Usage Patterns and Cookbooks · fetched 2026-11-18 -->

# Usage Patterns and Cookbooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cookbooks/companions/nodejs-companion.mdx](docs/cookbooks/companions/nodejs-companion.mdx)
- [docs/cookbooks/essentials/building-ai-companion.mdx](docs/cookbooks/essentials/building-ai-companion.mdx)
- [docs/cookbooks/essentials/entity-partitioning-playbook.mdx](docs/cookbooks/essentials/entity-partitioning-playbook.mdx)
- [docs/cookbooks/essentials/exporting-memories.mdx](docs/cookbooks/essentials/exporting-memories.mdx)
- [docs/cookbooks/essentials/tagging-and-organizing-memories.mdx](docs/cookbooks/essentials/tagging-and-organizing-memories.mdx)
- [docs/cookbooks/frameworks/eliza-os-character.mdx](docs/cookbooks/frameworks/eliza-os-character.mdx)
- [docs/cookbooks/frameworks/llamaindex-multiagent.mdx](docs/cookbooks/frameworks/llamaindex-multiagent.mdx)
- [docs/cookbooks/integrations/mastra-agent.mdx](docs/cookbooks/integrations/mastra-agent.mdx)
- [docs/cookbooks/integrations/openai-tool-calls.mdx](docs/cookbooks/integrations/openai-tool-calls.mdx)
- [docs/cookbooks/operations/content-writing.mdx](docs/cookbooks/operations/content-writing.mdx)
- [docs/cookbooks/operations/team-task-agent.mdx](docs/cookbooks/operations/team-task-agent.mdx)
- [docs/cookbooks/overview.mdx](docs/cookbooks/overview.mdx)
- [docs/open-source/features/metadata-filtering.mdx](docs/open-source/features/metadata-filtering.mdx)
- [docs/platform/features/entity-scoped-memory.mdx](docs/platform/features/entity-scoped-memory.mdx)
- [docs/platform/features/v2-memory-filters.mdx](docs/platform/features/v2-memory-filters.mdx)

</details>



This page serves as a high-level parent guide to common usage patterns, cookbook implementations, and best practices across the Mem0 ecosystem [docs/llms.txt:1-3](). Mem0 provides a persistent memory layer for LLM-based applications, enabling stateful interactions that survive across sessions [docs/llms.txt:1-3](). 

As a parent page, this document provides a high-level overview. For deep technical details, code walkthroughs, and step-by-step tutorials, please refer to the respective child pages.

---

## 10.1. Basic Usage

The basic usage patterns cover foundational initialization, addition of memories, and basic CRUD (Create, Read, Update, Delete) operations using both Python and Node/TypeScript SDKs [docs/llms.txt:43-156](). Developers can choose between the self-hosted OSS `Memory` class [docs/llms.txt:107-126]() and the managed Platform `MemoryClient` [docs/llms.txt:48-69](). For details, see [Basic Usage](#10.1).

### Natural Language Space to Code Entity Space: Basic CRUD

```mermaid
graph TD
    NL1[""Natural Language Space: Add Memory""] --> SDK1[""SDK Interface: MemoryClient / Memory""]
    SDK1 --> FN1[""Code Symbol: add()""]
    FN1 --> VS1[""Code Entity: VectorStoreBase / SQLiteManager""]

    style NL1 fill:none,stroke:#333,stroke-width:2px
    style SDK1 fill:none,stroke:#333,stroke-width:2px
    style FN1 fill:none,stroke:#333,stroke-width:2px
    style VS1 fill:none,stroke:#333,stroke-width:2px
```
Sources: [docs/llms.txt:43-126](), [docs/cookbooks/essentials/building-ai-companion.mdx:66-87]()

For simple scripts or quick prototyping, adding a conversation or preference requires only a few core method calls.

Sources: [docs/llms.txt:43-156]()

---

## 10.2. Advanced Patterns

Advanced usage patterns address multi-tenant scoping, entity partitioning (`user_id`, `agent_id`, `app_id`, `run_id`), categorization, and memory export workflows [docs/cookbooks/overview.mdx:47-50](). For details, see [Advanced Patterns](#10.2).

### Search-Before-Generate Pattern

A core pattern in stateful AI architectures is the **Search-Before-Generate** loop [docs/cookbooks/essentials/building-ai-companion.mdx:66-79](). Before passing a user prompt to an LLM, applications query Mem0 to retrieve relevant long-term context, injecting it into the prompt to personalize responses [docs/cookbooks/essentials/building-ai-companion.mdx:66-87]().

```mermaid
graph TD
    NL2[""Natural Language Space: User Query""] --> SRV[""Memory Retrieval: search()""]
    SRV --> CTX[""Context Assembly: getMemoryString()""]
    CTX --> GEN[""LLM Generation: chat.completions.create()""]
    GEN --> STR[""Store Interaction: add()""]

    style NL2 fill:none,stroke:#333,stroke-width:2px
    style SRV fill:none,stroke:#333,stroke-width:2px
    style CTX fill:none,stroke:#333,stroke-width:2px
    style GEN fill:none,stroke:#333,stroke-width:2px
    style STR fill:none,stroke:#333,stroke-width:2px
```
Sources: [docs/cookbooks/essentials/building-ai-companion.mdx:66-87](), [docs/cookbooks/integrations/openai-tool-calls.mdx:160-187]()

Advanced patterns ensure proper isolation in multi-agent systems and structured compliance exports.

Sources: [docs/cookbooks/overview.mdx:47-50](), [docs/cookbooks/essentials/building-ai-companion.mdx:66-87]()

---

## 10.3. Domain-Specific Cookbooks

Mem0 provides dedicated cookbooks for vertical use cases, demonstrating how memory integrates with frameworks like LlamaIndex, LangGraph, and Google ADK, or tools like Tavily search and OpenAI tool calls [docs/cookbooks/overview.mdx:28-63](). For details, see [Domain-Specific Cookbooks](#10.3).

### Natural Language Space to Code Entity Space: Domain Workflows

```mermaid
graph TD
    NL3[""Natural Language Space: Patient History & Allergies""] --> ADK[""Google ADK Integration: healthcare-google-adk""]
    ADK --> CE3[""Code Entity: MemoryClient.add() / search()""]
    
    NL4[""Natural Language Space: Writing Style Preferences""] --> CW[""Content Creation Workflow: content-writing""]
    CW --> CE4[""Code Entity: Memory.from_config() / add()""]

    style NL3 fill:none,stroke:#333,stroke-width:2px
    style ADK fill:none,stroke:#333,stroke-width:2px
    style CE3 fill:none,stroke:#333,stroke-width:2px
    style NL4 fill:none,stroke:#333,stroke-width:2px
    style CW fill:none,stroke:#333,stroke-width:2px
    style CE4 fill:none,stroke:#333,stroke-width:2px
```
Sources: [docs/cookbooks/overview.mdx:56-62](), [docs/cookbooks/operations/content-writing.mdx:70-96]()

Complete recipes cover AI companions, support inboxes, email automation, and healthcare agents.

Sources: [docs/cookbooks/overview.mdx:28-63](), [docs/cookbooks/operations/content-writing.mdx:70-96]()

---

## 10.4. Example Applications

The `examples/` directory in the repository contains end-to-end applications demonstrating Mem0 in real-world environments, including Next.js assistants, Vercel AI SDK chat integrations, multimodal demos, and Chrome extensions [docs/llms.txt:1-3](). For details, see [Example Applications](#10.4).

Sources: [docs/llms.txt:1-3]()

---

