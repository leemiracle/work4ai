<!-- source: DeepWiki mcp.deepwiki.com · repo vxcontrol/pentagi · page 7 AI Agent System · fetched 2026-11-19 -->

# AI Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/pkg/providers/providers_test.go](backend/pkg/providers/providers_test.go)
- [backend/pkg/server/services/assistants.go](backend/pkg/server/services/assistants.go)
- [backend/pkg/server/services/flows.go](backend/pkg/server/services/flows.go)
- [backend/pkg/templates/prompts/enricher.tmpl](backend/pkg/templates/prompts/enricher.tmpl)
- [backend/pkg/templates/prompts/memorist.tmpl](backend/pkg/templates/prompts/memorist.tmpl)
- [backend/pkg/templates/prompts/pentester.tmpl](backend/pkg/templates/prompts/pentester.tmpl)
- [backend/pkg/templates/templates_test.go](backend/pkg/templates/templates_test.go)
- [backend/pkg/tools/args.go](backend/pkg/tools/args.go)
- [backend/pkg/tools/args_test.go](backend/pkg/tools/args_test.go)
- [backend/pkg/tools/browser.go](backend/pkg/tools/browser.go)
- [backend/pkg/tools/browser_test.go](backend/pkg/tools/browser_test.go)
- [backend/pkg/tools/graphiti_search.go](backend/pkg/tools/graphiti_search.go)
- [backend/pkg/tools/graphiti_search_test.go](backend/pkg/tools/graphiti_search_test.go)

</details>



This document provides a comprehensive overview of the PentAGI AI agent system, detailing the specialized agent roles, their coordination patterns, and the underlying execution architecture that enables autonomous penetration testing.

For deep technical details, see the following child pages:
- [Agent Architecture & Hierarchy](#7.1) — Detail the agent type hierarchy, Primary Agent delegation, specialized agent roles, and inter-agent communication.
- [Agent Execution & Tool Calling](#7.2) — Explain agent execution flow, tool call generation, barrier functions, reflector pattern, execution monitor, and error handling.
- [Agent Roles & Specializations](#7.3) — Document each agent type (Coder, Pentester, Installer, Memorist, Enricher, Searcher, etc.), their specific tools and prompt templates.

## Overview & Orchestration Architecture

The PentAGI AI agent system implements a multi-agent orchestration framework where specialized agents collaborate to perform complex security tasks. The system is managed by backend controllers and service layers such as `AssistantService` (`[backend/pkg/server/services/assistants.go:51-70]()`), which interface with assistant providers to initialize agent behaviors and maintain state via message chains.

The primary coordination pattern relies on a hierarchical delegation model where a `PrimaryAgent` delegates specific technical sub-objectives to specialized workers, utilizing dual-channel communication policies separating natural language engagement logs from strict English technical wire protocols.

### Natural Language to Code Entity Mapping

The following diagram bridges natural language specifications (prompt templates) to the underlying Go code entities and tool execution structures:

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        PL["pentester.tmpl<br/>Prompt Specification"]
        EN["enricher.tmpl<br/>Prompt Specification"]
        MM["memorist.tmpl<br/>Prompt Specification"]
    end

    subgraph "CodeEntitySpace"
        GS["graphitiSearchTool<br/>[backend/pkg/tools/graphiti_search.go:117-123]"]
        BR["browser<br/>[backend/pkg/tools/browser.go:71-79]"]
        FA["FileAction<br/>[backend/pkg/tools/args.go:33-39]"]
        AS["AssistantService<br/>[backend/pkg/server/services/assistants.go:51-70]"]
    end

    PL -->|"Delegates & Searches"| GS
    PL -->|"Inspects Target"| BR
    PL -->|"Modifies Artifacts"| FA
    AS -->|"Manages Lifecycle"| PL
```

Sources: [backend/pkg/templates/prompts/pentester.tmpl:1-33](), [backend/pkg/tools/graphiti_search.go:117-123](), [backend/pkg/tools/browser.go:71-79](), [backend/pkg/tools/args.go:33-39](), [backend/pkg/server/services/assistants.go:51-70]()

For comprehensive details on agent hierarchies and structural delegation, see [Agent Architecture & Hierarchy](#7.1).

Sources: [backend/pkg/server/services/assistants.go:51-70](), [backend/pkg/templates/prompts/pentester.tmpl:1-33]()

## Agent Execution & Tool Calling

Agents execute tasks through iterative tool-calling loops where actions are parsed, validated, and executed against containerized environments or knowledge stores. The argument processing layer (e.g., `FileAction`, `Browser`, and `SubtaskOperation` in `[backend/pkg/tools/args.go:33-84]()`) handles lenient deserialization to recover from common LLM formatting slips.

Communication operates across dual channels: an engagement log channel written in the configured engagement language (`{{.Lang}}`) for human review, and a technical channel strictly formatted in English for tool arguments, search queries, and runtime payloads (`[backend/pkg/templates/prompts/pentester.tmpl:16-33]()`, `[backend/pkg/templates/prompts/enricher.tmpl:7-19]()`).

For deep dives into execution flows, barrier functions, and error recovery, see [Agent Execution & Tool Calling](#7.2).

Sources: [backend/pkg/tools/args.go:33-84](), [backend/pkg/templates/prompts/pentester.tmpl:16-33](), [backend/pkg/templates/prompts/enricher.tmpl:7-19]()

## Specialized Agent Roles & Prompts

PentAGI features multiple specialized agent configurations, each driven by dedicated prompt templates and tailored toolsets. Key specializations include:

- **Pentester**: Advanced security research and execution (`[backend/pkg/templates/prompts/pentester.tmpl:1-14]`).
- **Memorist**: Long-term archival and retrieval (`[backend/pkg/templates/prompts/memorist.tmpl:1-4]`).
- **Enricher**: Supplementary context gathering (`[backend/pkg/templates/prompts/enricher.tmpl:1-4]`).

### Specialist Roles Architecture

```mermaid
graph TB
    subgraph "SpecialistCoordination"
        PA["PrimaryAgent"]
        PT["Pentester Specialist<br/>[backend/pkg/templates/prompts/pentester.tmpl]"]
        EN["Enricher Specialist<br/>[backend/pkg/templates/prompts/enricher.tmpl]"]
        ME["Memorist Specialist<br/>[backend/pkg/templates/prompts/memorist.tmpl]"]
    end

    PA -->|"Assigns Task"| PT
    PT -->|"Requests Context"| EN
    PT -->|"Queries History"| ME
```

For detailed documentation on each specialist role, available toolsets, and complete prompt schemas, see [Agent Roles & Specializations](#7.3).

Sources: [backend/pkg/templates/prompts/pentester.tmpl:1-14](), [backend/pkg/templates/prompts/enricher.tmpl:1-4](), [backend/pkg/templates/prompts/memorist.tmpl:1-4]()

## Memory and Knowledge Management

Agents maintain persistent operational knowledge through a dual-memory system combining temporal knowledge graphs (Graphiti) and vector databases. The `graphitiSearchTool` (`[backend/pkg/tools/graphiti_search.go:117-123]`) allows agents to execute diverse search types (`recent_context`, `successful_tools`, `episode_context`, `entity_relationships`) to retrieve past findings and avoid redundant work.

```mermaid
graph TB
    subgraph "KnowledgeAccess"
        AGT["Agent Execution Loop"]
        GST["graphitiSearchTool<br/>[backend/pkg/tools/graphiti_search.go:117-123]"]
        GCLI["GraphitiSearcher Interface<br/>[backend/pkg/tools/graphiti_search.go:34-43]"]
    end

    subgraph "BackendStorage"
        GDB["Temporal Knowledge Graph (Graphiti)"]
        VDB["Vector Store (pgvector)"]
    end

    AGT -->|"Invokes Search"| GST
    GST -->|"Calls Method"| GCLI
    GCLI -->|"Queries"| GDB
    GST -->|"Fallback Search"| VDB
```

Sources: [backend/pkg/tools/graphiti_search.go:34-43](), [backend/pkg/tools/graphiti_search.go:117-123]()

---

