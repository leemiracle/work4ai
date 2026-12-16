<!-- source: DeepWiki mcp.deepwiki.com · repo neo4j-labs/agent-memory · extra page Agent System and Tools · fetched 2026-11-22 -->

# Agent System and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/lennys-memory/backend/src/agent/agent.py](examples/lennys-memory/backend/src/agent/agent.py)
- [examples/lennys-memory/backend/src/agent/tools.py](examples/lennys-memory/backend/src/agent/tools.py)
- [examples/lennys-memory/backend/tests/test_tools.py](examples/lennys-memory/backend/tests/test_tools.py)
- [src/neo4j_agent_memory/graph/queries.py](src/neo4j_agent_memory/graph/queries.py)

</details>



This document describes the PydanticAI-based agent system that powers the Lenny's Memory demo application. It covers the agent's architecture, its 19 specialized tools organized into 6 categories, the dynamic system prompt that includes memory context, and the multi-step reasoning strategy that enables robust query handling.

For backend API routes that expose agent functionality, see [4.2.2](). For data ingestion that populates the knowledge the agent queries, see [4.2.3](). For the core memory library APIs that tools interact with, see [3.2]().

## Agent Architecture Overview

The agent system is built using [PydanticAI](https://ai.pydantic.dev/) with OpenAI's GPT-4o model. The architecture consists of three main components: the `Agent` instance, the `AgentDeps` dependency injection container, and 19 registered tool functions that access the `MemoryClient`.

Title: Agent Initialization and Data Flow
```mermaid
graph TB
    subgraph "Agent Initialization"
        GetAgent["get_podcast_agent()"]
        AgentInstance["Agent<AgentDeps, str>"]
        SystemPrompt["SYSTEM_PROMPT constant"]
        MemoryDecorator["@agent.system_prompt<br/>add_memory_context()"]
    end
    
    subgraph "Dependency Container"
        AgentDeps["AgentDeps"]
        MemClient["MemoryClient instance"]
        SessionID["session_id: str"]
        CurrentQuery["current_query: str"]
        MemEnabled["memory_enabled: bool"]
    end
    
    subgraph "Tool Registration"
        ToolDecorators["@agent.tool decorators"]
        Tool1["tool_search_podcast()"]
        Tool2["tool_search_entities()"]
        Tool3["tool_find_related_entities()"]
        ToolN["... 16 more tools"]
    end
    
    subgraph "Tool Implementation"
        ToolFuncs["tools.py functions"]
        SearchPodcast["search_podcast_content()"]
        SearchEntities["search_entities()"]
        GetContext["get_entity_context()"]
    end
    
    subgraph "Memory Access"
        STM["ShortTermMemory"]
        LTM["LongTermMemory"]
        RM["ReasoningMemory"]
    end
    
    GetAgent --> AgentInstance
    AgentInstance --> SystemPrompt
    AgentInstance --> MemoryDecorator
    AgentInstance --> ToolDecorators
    
    ToolDecorators --> Tool1
    ToolDecorators --> Tool2
    ToolDecorators --> Tool3
    ToolDecorators --> ToolN
    
    AgentDeps --> MemClient
    AgentDeps --> SessionID
    AgentDeps --> CurrentQuery
    AgentDeps --> MemEnabled
    
    Tool1 --> SearchPodcast
    Tool2 --> SearchEntities
    Tool3 --> GetContext
    
    SearchPodcast --> STM
    SearchEntities --> LTM
    GetContext --> LTM
    
    MemoryDecorator --> MemClient
```

**Agent Initialization Flow**

The `get_podcast_agent()` function creates a cached `Agent` instance with type parameters `Agent[AgentDeps, str]`, indicating it uses `AgentDeps` for dependency injection and returns `str` responses. The function:

1. Loads OpenAI API key from `MemorySettings` into environment [examples/lennys-memory/backend/src/agent/agent.py:276-280]()
2. Instantiates `Agent("openai:gpt-4o", deps_type=AgentDeps, system_prompt=SYSTEM_PROMPT)` [examples/lennys-memory/backend/src/agent/agent.py:281-285]()
3. Registers a dynamic system prompt decorator via `@agent.system_prompt` [examples/lennys-memory/backend/src/agent/agent.py:291-291]()
4. Registers 19 tool functions via `@agent.tool` decorators [examples/lennys-memory/backend/src/agent/agent.py:348-432]()

The `@lru_cache` decorator ensures the agent is instantiated only once per application lifecycle [examples/lennys-memory/backend/src/agent/agent.py:276-276]().

Sources: [examples/lennys-memory/backend/src/agent/agent.py:276-432](), [examples/lennys-memory/backend/src/agent/dependencies.py:10-25]()

## Agent Dependencies Container

The `AgentDeps` class provides dependency injection for tool functions, granting access to the `MemoryClient` and conversation context.

Title: Agent Dependency Mapping
```mermaid
classDiagram
    class AgentDeps {
        +MemoryClient client
        +str session_id
        +str current_query
        +bool memory_enabled
        +async get_context(query) str
    }
    
    class RunContext {
        +AgentDeps deps
    }
    
    class ToolFunction {
        +async tool_search_podcast(ctx, query, limit)
        +async tool_search_entities(ctx, query, type, limit)
    }
    
    RunContext --> AgentDeps : contains
    ToolFunction --> RunContext : receives as ctx parameter
    AgentDeps --> MemoryClient : references
```

**AgentDeps Properties**

| Property | Type | Purpose |
|----------|------|---------|
| `client` | `MemoryClient \| None` | Singleton memory client instance for database access [examples/lennys-memory/backend/src/agent/dependencies.py:12-12]() |
| `session_id` | `str` | Current conversation session ID for context retrieval [examples/lennys-memory/backend/src/agent/dependencies.py:13-13]() |
| `current_query` | `str` | User's current query for similar trace lookup [examples/lennys-memory/backend/src/agent/dependencies.py:14-14]() |
| `memory_enabled` | `bool` | Flag to enable/disable memory context injection [examples/lennys-memory/backend/src/agent/dependencies.py:15-15]() |

The `get_context(query: str)` method provides a convenience wrapper that formats memory context by calling `client.get_context()` [examples/lennys-memory/backend/src/agent/dependencies.py:17-25]().

Sources: [examples/lennys-memory/backend/src/agent/dependencies.py:10-25]()

## Tool Organization and Categories

The agent exposes 19 tools organized into 6 functional categories. Each tool is registered via `@agent.tool` decorator and delegates to an implementation function in `tools.py`.

Title: Tool Categorization and Logic Mapping
```mermaid
graph LR
    subgraph "Podcast Search Tools"
        T1["tool_search_podcast"]
        T2["tool_search_by_speaker"]
        T3["tool_search_episode"]
        T4["tool_list_episodes"]
        T5["tool_list_speakers"]
        T6["tool_get_stats"]
    end
    
    subgraph "Entity Query Tools"
        T7["tool_search_entities"]
        T8["tool_get_entity_context"]
        T9["tool_find_related_entities"]
        T10["tool_get_top_entities"]
    end
    
    subgraph "Location Tools"
        T11["tool_search_locations"]
        T12["tool_find_locations_near"]
        T13["tool_get_episode_locations"]
        T14["tool_find_location_path"]
        T15["tool_get_location_clusters"]
        T16["tool_calculate_distances"]
    end
    
    subgraph "Reasoning Memory Tools"
        T17["tool_find_similar_queries"]
        T18["tool_learn_from_similar_task"]
        T19["tool_get_tool_patterns"]
    end
```

**Tool Registration Pattern**

Each tool follows this registration pattern:

```python
@agent.tool
async def tool_search_podcast(
    ctx: RunContext[AgentDeps],
    query: str,
    limit: int = 10,
) -> str:
    """Search podcast transcripts using semantic/vector search."""
    result = await search_podcast_content(ctx, query, limit)
    return json.dumps(result, default=str)
```
[examples/lennys-memory/backend/src/agent/agent.py:348-356]()

The decorator makes the function available to the LLM, which receives the docstring as the tool's description. All tools return JSON-encoded strings for structured data transfer.

Sources: [examples/lennys-memory/backend/src/agent/agent.py:348-432](), [examples/lennys-memory/backend/src/agent/tools.py:1-435]()

## Podcast Search Tools

These tools enable semantic search and browsing of the 299 podcast episodes loaded into memory.

**Tool Implementations and Memory Access**

| Tool | Implementation Function | Primary Memory API / Query |
|------|------------------------|-------------------|
| `tool_search_podcast` | `search_podcast_content()` | `ShortTermMemory.search_messages()` [examples/lennys-memory/backend/src/agent/tools.py:84-89]() |
| `tool_search_by_speaker` | `search_by_speaker()` | `ShortTermMemory.search_messages()` + Cypher [examples/lennys-memory/backend/src/agent/tools.py:160-272]() |
| `tool_search_episode` | `search_by_episode()` | `ShortTermMemory.search_messages()` + `get_conversation()` [examples/lennys-memory/backend/src/agent/tools.py:275-323]() |
| `tool_list_episodes` | `get_episode_list()` | Direct Cypher query [examples/lennys-memory/backend/src/agent/tools.py:326-360]() |
| `tool_list_speakers` | `get_speaker_list()` | Direct Cypher query [examples/lennys-memory/backend/src/agent/tools.py:363-411]() |
| `tool_get_stats` | `get_memory_stats()` | `MemoryClient.get_stats()` [examples/lennys-memory/backend/src/agent/tools.py:414-435]() |

**Podcast Session Filtering Pattern**

All podcast search tools filter results to podcast content only (excluding user chat messages) using the metadata filter pattern:

```python
messages = await ctx.deps.client.short_term.search_messages(
    query=query,
    limit=limit,
    threshold=0.5,
    metadata_filters={"source": "lenny_podcast"},  # Filter to podcast only
)
```
[examples/lennys-memory/backend/src/agent/tools.py:84-89]()

For tools using direct Cypher, the filter pattern `session_id STARTS WITH 'lenny-podcast-'` is used [examples/lennys-memory/backend/src/agent/tools.py:213-220]().

**Context Window Support**

The `search_podcast_content()` function supports a `context_messages` parameter (0-3) to include surrounding messages [examples/lennys-memory/backend/src/agent/tools.py:62-62](). It uses the `_get_message_context()` helper to traverse `NEXT_MESSAGE` relationships [examples/lennys-memory/backend/src/agent/tools.py:118-158]().

Sources: [examples/lennys-memory/backend/src/agent/tools.py:58-435](), [src/neo4j_agent_memory/graph/queries.py:7-164]()

## Entity Query Tools

These tools provide access to the long-term memory knowledge graph.

Title: Entity Search and Context Logic
```mermaid
graph TB
    subgraph "Entity Tool Flow"
        SearchEnt["tool_search_entities(query, type, limit)"]
        GetContext["tool_get_entity_context(entity_name)"]
        FindRelated["tool_find_related_entities(entity_name, limit)"]
    end
    
    subgraph "Implementation Layer"
        SearchImpl["search_entities()"]
        ContextImpl["get_entity_context()"]
        RelatedImpl["find_related_entities()"]
    end
    
    subgraph "Data Access Patterns"
        VectorSearch["Vector similarity<br/>entity_embedding_idx"]
        EntityLookup["get_entity_by_name()"]
        CypherCoOccur["Cypher: co-occurrence<br/>via MENTIONS"]
    end
    
    SearchEnt --> SearchImpl
    GetContext --> ContextImpl
    FindRelated --> RelatedImpl
    
    SearchImpl --> VectorSearch
    ContextImpl --> EntityLookup
    RelatedImpl --> CypherCoOccur
```

**Entity Context with Fuzzy Matching**

The `get_entity_context()` function demonstrates a multi-stage entity resolution strategy [examples/lennys-memory/backend/src/agent/tools.py:576-712]():

1. **Exact name match**: `get_entity_by_name(entity_name)` [examples/lennys-memory/backend/src/agent/tools.py:593-593]()
2. **Vector search fallback**: `search_entities(entity_name, limit=5, threshold=0.5)` [examples/lennys-memory/backend/src/agent/tools.py:614-614]()
3. **Case-insensitive Cypher search**: `WHERE toLower(e.name) CONTAINS toLower($name)` [examples/lennys-memory/backend/src/agent/tools.py:633-633]()

Sources: [examples/lennys-memory/backend/src/agent/tools.py:443-789](), [src/neo4j_agent_memory/graph/queries.py:211-385]()

## Reasoning Memory Tools

These tools enable learning from past successful interactions and tool usage patterns.

**Similar Query Lookup**

The `find_similar_past_queries()` function finds past reasoning traces with similar tasks using vector similarity on task embeddings:

```python
traces = await ctx.deps.client.reasoning.get_similar_traces(
    task=current_query,
    limit=limit,
    success_only=True,
)
```
[examples/lennys-memory/backend/src/agent/tools.py:1245-1249]()

**Few-Shot Learning from Similar Tasks**

The `learn_from_similar_task()` function retrieves full reasoning traces including all steps, thoughts, actions, and observations [examples/lennys-memory/backend/src/agent/tools.py:1255-1310]().

Sources: [examples/lennys-memory/backend/src/agent/tools.py:1220-1366](), [src/neo4j_agent_memory/graph/queries.py:440-515]()

## Dynamic System Prompt

The agent uses a multi-part system prompt that combines a static base prompt with dynamic memory context injected at runtime.

Title: Dynamic Prompt Construction
```mermaid
graph TB
    subgraph "Static Base Prompt"
        BasePrompt["SYSTEM_PROMPT constant<br/>3-layer memory explanation<br/>Tool selection guide"]
    end
    
    subgraph "Dynamic Context Injection"
        Decorator["@agent.system_prompt<br/>add_memory_context()"]
        GetMemoryContext["ctx.deps.get_context()"]
        GetPreferences["client.long_term.search_preferences()"]
        GetSimilarTraces["client.reasoning.get_similar_traces()"]
    end
    
    subgraph "Final Prompt"
        Combined["Base + Dynamic Context<br/>Sent to OpenAI GPT-4o"]
    end
    
    BasePrompt --> Combined
    Decorator --> GetMemoryContext
    Decorator --> GetPreferences
    Decorator --> GetSimilarTraces
    
    GetMemoryContext --> Combined
    GetPreferences --> Combined
    GetSimilarTraces --> Combined
```

**Dynamic Context Decorator**

The `add_memory_context()` function is registered via `@agent.system_prompt` decorator to inject runtime context before each agent invocation [examples/lennys-memory/backend/src/agent/agent.py:291-346](). It injects:
1. **Conversation Memory**: Recent messages and entities [examples/lennys-memory/backend/src/agent/agent.py:304-306]()
2. **User Preferences**: Stored user preferences [examples/lennys-memory/backend/src/agent/agent.py:309-313]()
3. **Relevant Past Interactions**: Similar successful reasoning traces [examples/lennys-memory/backend/src/agent/agent.py:316-322]()

Sources: [examples/lennys-memory/backend/src/agent/agent.py:50-346]()

## Multi-Step Reasoning Strategy

The system prompt embeds a comprehensive retry and multi-tool strategy that guides the agent to be persistent and thorough.

**Retry Pattern Hierarchy**

The prompt defines a 5-step retry pattern when tools return no results [examples/lennys-memory/backend/src/agent/agent.py:82-88]():
1. **Try broader search terms**: "company culture" → "culture"
2. **Try different tools**: `tool_search_by_speaker` → `tool_search_podcast`
3. **Verify entity exists**: Use `tool_search_entities`
4. **Search episode directly**: Use `tool_search_episode` with guest name only
5. **Use semantic search**: Rephrase queries for vector-based tools

**Mandatory Requirements**

The prompt enforces strict rules:
- **NEVER** give up after a single tool call returns no results [examples/lennys-memory/backend/src/agent/agent.py:80-80]()
- **MUST** try at least 2-3 different approaches before concluding no information exists [examples/lennys-memory/backend/src/agent/agent.py:99-99]()

Sources: [examples/lennys-memory/backend/src/agent/agent.py:78-218]()

---

