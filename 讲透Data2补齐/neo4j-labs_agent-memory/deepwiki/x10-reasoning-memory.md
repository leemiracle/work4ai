<!-- source: DeepWiki mcp.deepwiki.com · repo neo4j-labs/agent-memory · extra page Reasoning Memory · fetched 2026-11-22 -->

# Reasoning Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/audit-trail/main.py](examples/audit-trail/main.py)
- [src/neo4j_agent_memory/extraction/factory.py](src/neo4j_agent_memory/extraction/factory.py)
- [src/neo4j_agent_memory/memory/buffered.py](src/neo4j_agent_memory/memory/buffered.py)
- [src/neo4j_agent_memory/memory/consolidation.py](src/neo4j_agent_memory/memory/consolidation.py)
- [src/neo4j_agent_memory/memory/eval.py](src/neo4j_agent_memory/memory/eval.py)
- [src/neo4j_agent_memory/memory/reasoning.py](src/neo4j_agent_memory/memory/reasoning.py)
- [src/neo4j_agent_memory/memory/users.py](src/neo4j_agent_memory/memory/users.py)
- [tests/integration/test_touched_edges.py](tests/integration/test_touched_edges.py)

</details>



Reasoning Memory captures an agent's decision-making process by recording reasoning traces, steps, and tool calls with performance metrics. This enables agents to learn from past interactions, identify successful problem-solving patterns, and provide an audit trail of how specific entities were "touched" during execution.

For information about conversation history and message storage, see [Short-Term Memory](#3.1.1). For entity and fact storage, see [Long-Term Memory](#3.1.2).

## Core Concepts

Reasoning Memory implements a hierarchical structure that mirrors the agent's cognitive process, linking high-level tasks to specific tool invocations and the entities they affect.

### Reasoning Hierarchy and Code Entity Mapping

The following diagram maps the conceptual reasoning flow to the specific Pydantic models and Neo4j labels used in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["Agent Task<br/>'Find healthcare clients'"]
        Thought["Internal Reasoning<br/>'Search for Anthem'"]
    end

    subgraph "Code Entity Space (ReasoningMemory)"
        RT["ReasoningTrace Class<br/>Label: :ReasoningTrace"]
        RS["ReasoningStep Class<br/>Label: :ReasoningStep"]
        TC["ToolCall Class<br/>Label: :ToolCall"]
        ENT["EntityRef Class<br/>Label: :Entity"]
    end

    Task -->|"Recorded by"| RT
    Thought -->|"Stored in"| RS
    RT -->|"HAS_STEP"| RS
    RS -->|"USES_TOOL"| TC
    TC -->|"TOUCHED (via HookContext)"| ENT
    RS -->|"TOUCHED"| ENT
```
**Sources:** [src/neo4j_agent_memory/memory/reasoning.py:73-107](), [examples/audit-trail/main.py:78-107](), [src/neo4j_agent_memory/schema/models.py:1-50]()

### Data Models

| Class Name | Node Label | Purpose | Key Attributes |
| :--- | :--- | :--- | :--- |
| `ReasoningTrace` | `:ReasoningTrace` | Top-level container for a task execution. | `task`, `success`, `outcome`, `error_kind`, `task_embedding`. |
| `ReasoningStep` | `:ReasoningStep` | A single iteration of the think-act-observe cycle. | `thought`, `action`, `observation`, `step_number`. |
| `ToolCall` | `:ToolCall` | Details of a specific tool invocation. | `tool_name`, `arguments`, `result`, `duration_ms`, `status`. |
| `TraceOutcome` | N/A (Structured Data) | Encapsulates the final result of a trace. | `success`, `summary`, `error_kind`, `metrics`. |

**Sources:** [src/neo4j_agent_memory/memory/reasoning.py:62-107](), [src/neo4j_agent_memory/schema/models.py:31-32]()

## Tool Call Tracking and Audit Trails

A key feature of the reasoning memory (introduced in v0.3) is the ability to track which entities were "touched" during a reasoning step. This creates a 1-hop audit trail between agent logic and the knowledge graph.

### The :TOUCHED Relationship

When a tool is called, the system can record relationships between the `ReasoningStep` and the `Entity` nodes it interacted with. This is handled via the `record_tool_call` method and its `touched_entities` parameter.

```python
await client.reasoning.record_tool_call(
    step.id,
    tool_name="recommend_team",
    arguments={"client_name": "Anthem"},
    touched_entities=[
        EntityRef(name="Anthem", type="Client"),
    ],
)
```
**Sources:** [examples/audit-trail/main.py:85-94](), [tests/integration/test_touched_edges.py:29-38]()

### Automated Inference with Hooks

The `ReasoningMemory` class supports observer hooks that fire after a tool call is persisted. This allows developers to implement domain-specific logic to infer which entities were touched based on the tool's result.

1.  **Register Hook**: Use the `@client.reasoning.on_tool_call_recorded` decorator.
2.  **Add Edges**: Use the `HookContext.add_touched_edge()` helper.

```mermaid
sequenceDiagram
    participant A as Agent Code
    participant R as ReasoningMemory
    participant H as ToolCallHook
    participant DB as Neo4j

    A->>R: record_tool_call(step_id, tool, result)
    R->>DB: CREATE (:ToolCall)
    R->>H: Trigger hook(tool_call, ctx)
    Note over H: infer_touched(result)
    H->>R: ctx.add_touched_edge(EntityRef)
    R->>DB: MERGE (step)-[:TOUCHED]->(entity)
```
**Sources:** [src/neo4j_agent_memory/memory/reasoning.py:20-24](), [examples/audit-trail/main.py:59-67](), [tests/integration/test_touched_edges.py:78-82]()

## Learning from Past Interactions

Agents use reasoning memory to perform few-shot learning by retrieving successful traces of similar tasks.

### Semantic Task Retrieval
The `ReasoningTrace` stores a `task_embedding` generated from the task description [src/neo4j_agent_memory/memory/reasoning.py:101](). The `get_similar_traces` method performs a vector similarity search to find relevant past experiences.

### Structured Outcomes
The `TraceOutcome` model allows agents to categorize failures using the `error_kind` field (e.g., "timeout", "rate_limit"). This field is indexed in Neo4j, allowing the system to analyze failure patterns across many traces [tests/integration/test_touched_edges.py:130-146]().

## Implementation Details

### Performance and Buffering
For high-throughput environments, reasoning memory writes can be offloaded to a background drainer using `write_mode="buffered"`. This prevents database latency from blocking the agent's response path.

- **Class**: `BufferedWriter` [src/neo4j_agent_memory/memory/buffered.py:70]()
- **Usage**: `client.buffered.submit(query, params)` [src/neo4j_agent_memory/memory/buffered.py:111]()

### Consolidation and Hygiene
Reasoning traces can become long and fragmented. The `ConsolidationMemory` provides primitives to maintain memory health:
- `summarize_long_traces`: Identifies traces with many steps (default >20) that need LLM-generated summaries [src/neo4j_agent_memory/memory/consolidation.py:143-162]().

### Evaluation
The `EvalMemory` class includes an `audit` dimension that verifies "audit completeness." It checks if the `(:Entity)<-[:TOUCHED]-(:ReasoningStep)` paths in the graph cover the expected steps for a given entity [src/neo4j_agent_memory/memory/eval.py:109-140]().

**Sources:** [src/neo4j_agent_memory/memory/buffered.py:1-27](), [src/neo4j_agent_memory/memory/consolidation.py:1-23](), [src/neo4j_agent_memory/memory/eval.py:46-51]()

---

