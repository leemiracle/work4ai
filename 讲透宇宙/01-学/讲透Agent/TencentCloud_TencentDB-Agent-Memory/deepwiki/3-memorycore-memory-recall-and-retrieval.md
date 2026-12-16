<!-- source: DeepWiki mcp.deepwiki.com · repo TencentCloud/TencentDB-Agent-Memory · page 3 MemoryCore: Memory Recall and Retrieval · fetched 2026-11-13 -->

# MemoryCore: Memory Recall and Retrieval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MemoryCore/openclaw-plugin/src/hooks/recall.ts](MemoryCore/openclaw-plugin/src/hooks/recall.ts)

</details>



The Memory Recall and Retrieval system is responsible for closing the loop in the memory lifecycle. It ensures that relevant historical information, structured personas, and scene-based navigation are surfaced and injected into the LLM context at the right moment. This process transforms stored data back into "active" knowledge that the agent can use to maintain continuity across conversations.

The system employs a dual-path approach:
1.  **Passive Auto-Recall**: Automatically retrieves relevant L1 memories, L2 scene maps, and L3 personas before the prompt is built.
2.  **Active Tool-Based Retrieval**: Provides LLM-callable tools (`tdai_memory_search`, `tdai_conversation_search`) for deep-dive queries when auto-recall is insufficient.

### System Architecture: From Storage to Context

The following diagram illustrates how different code entities bridge the gap between stored memory artifacts and the final LLM prompt.

**Memory Retrieval Flow**
```mermaid
graph TD
  subgraph "Natural Language Space"
    UserQuery["User Input Text"]
    SystemPrompt["System Prompt"]
    PersonaMD["persona.md"]
    SceneNav["Scene Navigation"]
    Guide["MEMORY_TOOLS_GUIDE"]
  end

  subgraph "Code Entity Space (Retrieval Logic)"
    PerformRecall["performRecall (recall.ts)"]
    SearchAtomic["searchAtomic (MemoryClient)"]
    ReadCore["readCore (MemoryClient)"]
    ListScenarios["listScenarios (MemoryClient)"]
    L1Search["handleMemorySearch (memory-search.ts)"]
  end

  subgraph "Code Entity Space (Formatting)"
    FormatResult["formatRecallResult (format.ts)"]
  end

  UserQuery --> PerformRecall
  PerformRecall --> SearchAtomic
  PerformRecall --> ReadCore
  PerformRecall --> ListScenarios
  
  SearchAtomic -- "l1Items" --> FormatResult
  ReadCore -- "personaContent" --> FormatResult
  ListScenarios -- "sceneEntries" --> FormatResult

  FormatResult -- "prependContext" --> UserQuery
  FormatResult -- "appendSystemContext" --> SystemPrompt
```
**Sources:** [MemoryCore/openclaw-plugin/src/hooks/recall.ts:29-55]()

---

## [Auto-Recall Hook](#3.1)

The `performRecall` function serves as the primary lifecycle hook triggered during the prompt building phase [MemoryCore/openclaw-plugin/src/hooks/recall.ts:29-33](). It aggregates information from three layers of the memory pyramid using parallel requests to minimize latency [MemoryCore/openclaw-plugin/src/hooks/recall.ts:37-41]():

*   **L1 (Structured Memories)**: Performs a search for atomic memory items based on the user's current query [MemoryCore/openclaw-plugin/src/hooks/recall.ts:38-38]().
*   **L2 (Scene Navigation)**: Lists available scenarios (scenes), allowing the LLM to see a "table of contents" of past context blocks [MemoryCore/openclaw-plugin/src/hooks/recall.ts:40-40]().
*   **L3 (Persona)**: Reads the core persona content to provide a stable behavioral baseline for the agent [MemoryCore/openclaw-plugin/src/hooks/recall.ts:39-39]().

The results are processed by `formatRecallResult` to generate context strings that are either prepended to the user message or appended to the system prompt [MemoryCore/openclaw-plugin/src/hooks/recall.ts:54-54]().

For details, see [Auto-Recall Hook](#3.1).

**Sources:** [MemoryCore/openclaw-plugin/src/hooks/recall.ts:29-55]()

---

## [Search Strategies and Storage Backends](#3.2)

Retrieval is powered by the `MemoryClient` which abstracts the underlying storage complexity [MemoryCore/openclaw-plugin/src/hooks/recall.ts:5-5](). The system supports various search parameters including query strings, result limits, and memory type filtering.

| Strategy Component | Description | Implementation |
| :--- | :--- | :--- |
| **Atomic Search** | Search for structured L1 memory items. | `client.searchAtomic` [MemoryCore/openclaw-plugin/src/hooks/recall.ts:38-38]() |
| **Type Filtering** | Ability to narrow search to specific memory categories. | `type` parameter in search |
| **Scoring** | Relevance ranking of returned memories. | `item.score` formatting |

For details, see [Search Strategies and Storage Backends](#3.2).

**Sources:** [MemoryCore/openclaw-plugin/src/hooks/recall.ts:38-38]()

---

## [Agent-Callable Memory Tools](#3.3)

When automatically recalled context is insufficient, the agent can use specialized tools to perform targeted lookups. The `handleMemorySearch` function implements the logic for the `tdai_memory_search` tool.

**Search Tool Interaction Map**
```mermaid
graph LR
  Agent["LLM Agent"]
  MemTool["tdai_memory_search"]
  MemClient["MemoryClient (v3 SDK)"]
  L1Store[("L1 Store: Atomic Memories")]

  Agent -- "handleMemorySearch" --> MemTool
  MemTool -- "searchAtomic" --> MemClient
  MemClient -- "Query" --> L1Store
```
**Sources:** [MemoryCore/openclaw-plugin/src/hooks/recall.ts:5-5]()

*   **`tdai_memory_search`**: Optimized for finding specific facts or historical event nodes stored in the L1 layer. It returns formatted text blocks containing the memory content, type, and relevance score.
*   **Error Handling**: The tool includes robust error handling to inform the agent if a search fails or returns no results, preventing the agent from hallucinating based on empty data.

For details, see [Agent-Callable Memory Tools](#3.3).

**Sources:** [MemoryCore/openclaw-plugin/src/hooks/recall.ts:5-5]()

---

