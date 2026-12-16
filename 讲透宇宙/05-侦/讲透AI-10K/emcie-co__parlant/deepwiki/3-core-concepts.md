<!-- source: DeepWiki mcp.deepwiki.com · repo emcie-co/parlant · page 3 Core Concepts · fetched 2026-11-19 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/demo.gif](docs/demo.gif)
- [docs/parlant-testing.gif](docs/parlant-testing.gif)
- [src/parlant/api/journeys.py](src/parlant/api/journeys.py)
- [src/parlant/core/agents.py](src/parlant/core/agents.py)
- [src/parlant/core/app_modules/journeys.py](src/parlant/core/app_modules/journeys.py)
- [src/parlant/core/context_variables.py](src/parlant/core/context_variables.py)
- [src/parlant/core/customers.py](src/parlant/core/customers.py)
- [src/parlant/core/engines/alpha/relational_resolver.py](src/parlant/core/engines/alpha/relational_resolver.py)
- [src/parlant/core/guideline_tool_associations.py](src/parlant/core/guideline_tool_associations.py)
- [src/parlant/core/guidelines.py](src/parlant/core/guidelines.py)
- [src/parlant/core/journey_guideline_projection.py](src/parlant/core/journey_guideline_projection.py)
- [src/parlant/core/journeys.py](src/parlant/core/journeys.py)
- [src/parlant/core/tags.py](src/parlant/core/tags.py)
- [src/parlant/sdk.py](src/parlant/sdk.py)
- [tests/api/test_journeys.py](tests/api/test_journeys.py)
- [tests/core/stable/engines/alpha/test_relational_resolver.py](tests/core/stable/engines/alpha/test_relational_resolver.py)
- [tests/sdk/test_guidelines.py](tests/sdk/test_guidelines.py)
- [tests/sdk/test_journeys.py](tests/sdk/test_journeys.py)
- [tests/sdk/test_tools.py](tests/sdk/test_tools.py)

</details>



This page documents the fundamental entities and abstractions in the Parlant system. Understanding these concepts is essential for configuring agents, defining behavior, and integrating tools. For information about how these entities are persisted and migrated, see [Data Storage & Persistence](#4.4). For details on how agents process messages using these concepts, see [Request Flow & Processing Pipeline](#4.1).

## Entity Overview

Parlant's architecture centers on several core entity types that work together to define agent behavior and manage conversations. These entities are defined as dataclasses and TypedDicts in the `parlant.core` package and managed through store interfaces.

### Core Entity Relationships (Code-Level View)

```mermaid
graph TB
    Agent["@dataclass Agent<br/>src/parlant/core/agents.py:74"]
    Guideline["@dataclass Guideline<br/>src/parlant/core/guidelines.py:55"]
    Journey["@dataclass Journey<br/>src/parlant/core/journeys.py:88"]
    JourneyNode["@dataclass JourneyNode<br/>src/parlant/core/journeys.py:60"]
    JourneyEdge["@dataclass JourneyEdge<br/>src/parlant/core/journeys.py:75"]
    Session["@dataclass Session<br/>src/parlant/core/sessions.py:240"]
    Customer["@dataclass Customer<br/>src/parlant/core/customers.py:36"]
    Tool["@dataclass Tool<br/>src/parlant/core/tools.py"]
    ContextVariable["@dataclass ContextVariable<br/>src/parlant/core/context_variables.py"]
    Term["@dataclass Term<br/>src/parlant/core/glossary.py"]
    Tag["@dataclass Tag<br/>src/parlant/core/tags.py:37"]
    Relationship["@dataclass Relationship<br/>src/parlant/core/relationships.py"]
    Event["@dataclass Event<br/>src/parlant/core/sessions.py:113"]
    CannedResponse["@dataclass CannedResponse<br/>src/parlant/core/canned_responses.py"]
    
    Agent -->|"AgentStore.list_agents()"| Guideline
    Agent -->|"JourneyStore.list_journeys()"| Journey
    Agent -->|"ContextVariableStore"| ContextVariable
    Agent -->|"GlossaryStore"| Term
    Agent -->|"SessionStore.list_sessions()"| Session
    Agent -->|"CannedResponseStore"| CannedResponse
    
    Journey -->|"root_id: JourneyNodeId"| JourneyNode
    Journey -->|"triggers: Sequence[GuidelineId]"| Guideline
    JourneyNode -->|"JourneyStore.list_edges()"| JourneyEdge
    JourneyEdge -->|"condition: Optional[str]"| Guideline
    JourneyNode -->|"tools: Sequence[ToolId]"| Tool
    
    Guideline -->|"GuidelineToolAssociationStore"| Tool
    Guideline -->|"RelationshipStore"| Relationship
    
    Session -->|"customer_id: CustomerId"| Customer
    Session -->|"agent_id: AgentId"| Agent
    Session -->|"SessionStore.list_events()"| Event
    
    ContextVariable -->|"tool_id: ToolId"| Tool
    
    Tag -->|"tags: Sequence[TagId]"| Agent
    Tag -->|"tags: Sequence[TagId]"| Guideline
    Tag -->|"tags: Sequence[TagId]"| Journey
    Tag -->|"tags: Sequence[TagId]"| Customer
```

**Sources:** [src/parlant/core/agents.py:74-83](), [src/parlant/core/guidelines.py:55-66](), [src/parlant/core/journeys.py:60-101](), [src/parlant/core/sessions.py:113-125](), [src/parlant/core/sessions.py:240-251](), [src/parlant/core/customers.py:36-42](), [src/parlant/core/tags.py:37-41](), [src/parlant/core/relationships.py]()

### Entity Storage and Access Pattern

```mermaid
graph LR
    AgentStore["ABC AgentStore<br/>src/parlant/core/agents.py:86"]
    GuidelineStore["ABC GuidelineStore<br/>src/parlant/core/guidelines.py:95"]
    JourneyStore["ABC JourneyStore<br/>src/parlant/core/journeys.py:119"]
    SessionStore["ABC SessionStore<br/>src/parlant/core/sessions.py:282"]
    
    AgentDocStore["AgentDocumentStore<br/>src/parlant/core/agents.py:158"]
    GuidelineDocStore["GuidelineDocumentStore<br/>src/parlant/core/guidelines.py:266"]
    JourneyVecStore["JourneyVectorStore<br/>src/parlant/core/journeys.py:565"]
    SessionDocStore["SessionDocumentStore<br/>src/parlant/core/sessions.py:678"]
    
    DocDB["DocumentDatabase<br/>JSONFileDocumentDatabase"]
    VecDB["VectorDatabase<br/>ChromaDatabase"]
    
    AgentStore -->|"implements"| AgentDocStore
    GuidelineStore -->|"implements"| GuidelineDocStore
    JourneyStore -->|"implements"| JourneyVecStore
    SessionStore -->|"implements"| SessionDocStore
    
    AgentDocStore -->|"uses"| DocDB
    GuidelineDocStore -->|"uses"| DocDB
    SessionDocStore -->|"uses"| DocDB
    JourneyVecStore -->|"uses"| DocDB
    JourneyVecStore -->|"uses"| VecDB
```

**Sources:** [src/parlant/core/agents.py:86-137](), [src/parlant/core/guidelines.py:95-188](), [src/parlant/core/journeys.py:119-331](), [src/parlant/core/sessions.py:282-397](), [src/parlant/adapters/db/json_file.py](), [src/parlant/adapters/vector_db/chroma.py]()

## Agents

An `Agent` is the primary entity that orchestrates conversations. Each agent has configuration that controls its behavior and response generation strategy.

### Agent Properties

| Property | Type | Description |
|----------|------|-------------|
| `id` | `AgentId` | Unique identifier |
| `name` | `str` | Human-readable name |
| `description` | `Optional[str]` | Agent's role and purpose |
| `creation_utc` | `datetime` | Creation timestamp |
| `max_engine_iterations` | `int` | Max preparation cycles per message |
| `composition_mode` | `CompositionMode` | Response generation strategy |
| `tags` | `Sequence[TagId]` | Tag associations |

### Composition Modes

Agents support multiple response generation strategies defined by the `CompositionMode` enum [src/parlant/core/agents.py:48-53]():

- **`FLUID`** - Pure LLM-based generation without templates.
- **`CANNED_FLUID`** - Template selection with LLM-generated field values.
- **`CANNED_COMPOSITED`** - Multiple templates composed into single response.
- **`CANNED_STRICT`** - Template-only responses without LLM generation.

The composition mode can be set at the agent level or overridden per guideline or journey node.

### Agent Store Interface

```mermaid
graph LR
    AgentStore["AgentStore<br/>(Abstract)"]
    AgentDocumentStore["AgentDocumentStore<br/>(Implementation)"]
    DocumentDB["DocumentDatabase"]
    AgentDoc["_AgentDocument<br/>(TypedDict)"]
    Agent["Agent<br/>(dataclass)"]
    
    AgentStore -->|"implemented by"| AgentDocumentStore
    AgentDocumentStore -->|"uses"| DocumentDB
    AgentDocumentStore -->|"serializes to"| AgentDoc
    AgentDocumentStore -->|"deserializes to"| Agent
    
    AgentDoc -->|"stored in"| DocumentDB
```

**Sources:** [src/parlant/core/agents.py:73-124](), [src/parlant/core/agents.py:144-256]()

## Guidelines

A `Guideline` defines a behavioral rule for the agent using a condition-action pattern. Guidelines are the primary mechanism for controlling agent behavior.

### Guideline Structure

```mermaid
graph TB
    Guideline["Guideline"]
    GuidelineContent["GuidelineContent"]
    Condition["condition: str"]
    Action["action: Optional[str]"]
    Description["description: Optional[str]"]
    Metadata["metadata: Mapping"]
    Criticality["criticality: Criticality"]
    
    Guideline -->|"contains"| GuidelineContent
    Guideline -->|"has"| Metadata
    Guideline -->|"has"| Criticality
    
    GuidelineContent -->|"has"| Condition
    GuidelineContent -->|"has"| Action
    GuidelineContent -->|"has"| Description
    
    Criticality -->|"LOW"| LowCrit["Low priority"]
    Criticality -->|"MEDIUM"| MedCrit["Default priority"]
    Criticality -->|"HIGH"| HighCrit["High priority"]
    Criticality -->|"CRITICAL"| CritCrit["Must be followed"]
```

### Guideline Types

Guidelines can be **observational** (condition only) or **actionable** (condition + action):

| Type | Condition | Action | Purpose |
|------|-----------|--------|---------|
| **Observational** | Present | `None` | Track state without taking action |
| **Actionable** | Present | Present | Trigger specific behavior |

**Example Observational Guideline:**
- Condition: "Customer expresses frustration"
- Action: None
- Purpose: Track emotional state for later use.

**Example Actionable Guideline:**
- Condition: "Customer asks for a refund"
- Action: "Check order status and process refund if eligible"
- Purpose: Execute specific workflow.

### Guideline Properties

| Property | Type | Description |
|----------|------|-------------|
| `id` | `GuidelineId` | Unique identifier |
| `creation_utc` | `datetime` | Creation timestamp |
| `content` | `GuidelineContent` | Condition/action/description |
| `enabled` | `bool` | Whether guideline is active |
| `tags` | `Sequence[TagId]` | Tag associations |
| `metadata` | `Mapping[str, JSONSerializable]` | System-managed properties |
| `criticality` | `Criticality` | Priority level (LOW/MEDIUM/HIGH/CRITICAL) |
| `composition_mode` | `Optional[CompositionMode]` | Override agent's mode |

The `metadata` field stores system-generated properties like `continuous` (whether guideline applies repeatedly) and `customer_dependent_action_data` (whether action depends on customer input).

**Sources:** [src/parlant/core/guidelines.py:47-80](), [src/parlant/core/common.py]() (for Criticality enum)

## Journeys

A `Journey` represents a state machine that guides conversations through structured paths (SOPs). Journeys consist of nodes (states) connected by edges (transitions).

### Journey Architecture

```mermaid
graph TB
    Journey["Journey"]
    JourneyNode["JourneyNode"]
    JourneyEdge["JourneyEdge"]
    Trigger["Trigger<br/>(GuidelineId)"]
    Action["Action<br/>(Optional[str])"]
    Tool["Tool<br/>(ToolId)"]
    
    Journey -->|"has root"| JourneyNode
    Journey -->|"activated by"| Trigger
    JourneyNode -->|"has"| Action
    JourneyNode -->|"associates with"| Tool
    JourneyEdge -->|"connects"| JourneyNode
    JourneyEdge -->|"has optional"| Condition["condition: str"]
    
    JourneyNode -->|"source"| JourneyEdge
    JourneyEdge -->|"target"| JourneyNode
```

### Journey Properties

| Property | Type | Description |
|----------|------|-------------|
| `id` | `JourneyId` | Unique identifier |
| `creation_utc` | `datetime` | Creation timestamp |
| `description` | `str` | Journey purpose |
| `triggers` | `Sequence[GuidelineId]` | Activation signal guidelines [src/parlant/core/journeys.py:92]() |
| `title` | `str` | Human-readable name |
| `root_id` | `JourneyNodeId` | Starting node |
| `tags` | `Sequence[TagId]` | Tag associations |
| `priority` | `int` | Relational priority weight |

Note: `conditions` were renamed to `triggers` in recent versions to better reflect their role as activation signals [CHANGELOG.md:18-18]().

### Journey Nodes

A `JourneyNode` represents a state in the conversation flow [src/parlant/core/journeys.py:60-68]():

| Property | Type | Description |
|----------|------|-------------|
| `id` | `JourneyNodeId` | Unique identifier |
| `action` | `Optional[str]` | What agent should do in this state |
| `tools` | `Sequence[ToolId]` | Associated tools to call |
| `composition_mode` | `Optional[CompositionMode]` | Override for this node |

### Journey Edges

A `JourneyEdge` represents a transition between nodes [src/parlant/core/journeys.py:75-81]():

| Property | Type | Description |
|----------|------|-------------|
| `source` | `JourneyNodeId` | Source node |
| `target` | `JourneyNodeId` | Target node |
| `condition` | `Optional[str]` | Natural language transition signal |

**Sources:** [src/parlant/core/journeys.py:59-99](), [src/parlant/core/journeys.py:117-298]()

## Sessions

A `Session` represents a conversation between an agent and a customer. Sessions contain a sequence of events that capture the interaction history.

### Session Properties

| Property | Type | Description |
|----------|------|-------------|
| `id` | `SessionId` | Unique identifier |
| `customer_id` | `CustomerId` | Associated customer |
| `customer_data` | `Mapping[str, str]` | Customer metadata snapshot |

### Events

Events are the atomic units of session history stored sequentially in the session. The `Event` dataclass [src/parlant/core/sessions.py:113-138]():

| Property | Type | Description |
|----------|------|-------------|
| `id` | `EventId` | Unique identifier |
| `offset` | `int` | Sequential position in session (0-indexed) |
| `kind` | `EventKind` | Event type (MESSAGE, STATUS, TOOL, CUSTOM) |
| `source` | `EventSource` | CUSTOMER, AI_AGENT, HUMAN_AGENT, or SYSTEM |
| `data` | `JSONSerializable` | Payload varies by kind |

### Event Types and Data Structures

```mermaid
graph TB
    EventKind["enum EventKind<br/>src/parlant/core/sessions.py:96"]
    EventSource["enum EventSource<br/>src/parlant/core/sessions.py:74"]
    
    EventKind -->|"MESSAGE"| MessageData["TypedDict MessageEventData<br/>message: str<br/>participant: Participant<br/>flagged: bool"]
    EventKind -->|"STATUS"| StatusData["TypedDict StatusEventData<br/>status: SessionStatus<br/>data: JSONSerializable"]
    EventKind -->|"TOOL"| ToolData["TypedDict ToolEventData<br/>tool_calls: list[ToolCall]"]
    
    ToolData -->|"contains"| ToolCall["TypedDict ToolCall<br/>tool_id: str<br/>arguments: Mapping<br/>result: ToolResult"]
```

**Sources:** [src/parlant/core/sessions.py:74-138]()

## Tools

Tools are external functions that agents can invoke during conversations. Tools integrate with various service types.

### Tool Structure

```mermaid
graph TB
    Tool["Tool"]
    ToolId["ToolId"]
    ServiceName["service_name: str"]
    ToolName["tool_name: str"]
    Params["parameters: Sequence"]
    
    Tool -->|"identified by"| ToolId
    ToolId -->|"composite of"| ServiceName
    ToolId -->|"composite of"| ToolName
    
    Tool -->|"has"| Params
    Params -->|"each parameter"| ParamDesc["ToolParameterDescriptor"]
```

### Service Integration

Tools are provided by services registered in the `ServiceRegistry`:
- **PluginServer**: Uses the `@tool` decorator for Python-based logic.
- **OpenAPIClient**: Integrates with external REST APIs.
- **MCPToolServer**: Uses the Model Context Protocol.
- **LocalToolService**: For in-process tool implementations.

**Sources:** [src/parlant/core/services/tools/service_registry.py](), [src/parlant/sdk.py]()

## Context Variables

A `ContextVariable` dynamically updates agent context by calling a tool at specified intervals or based on freshness rules.

| Property | Type | Description |
|----------|------|-------------|
| `tool_id` | `ToolId` | Tool that provides the value |
| `freshness_rules` | `FreshnessRules` | Controls max staleness and update frequency |

**Sources:** [src/parlant/core/context_variables.py]()

## Relationships

Relationships connect entities (Guidelines, Journeys, Tags, Tools) to express behavioral logic like priority and dependency.

### Relationship Types [src/parlant/core/relationships.py]()

| Kind | Meaning |
|------|---------|
| `PRIORITY` | Source takes precedence over target. |
| `DEPENDENCY` | Source requires target to be matched/active. |
| `ENTAILMENT` | Source matching automatically activates target. |
| `DISAMBIGUATION` | Source helps choose between multiple targets. |
| `REEVALUATION` | Source is re-checked after target (usually a tool) finishes. |

The **Relational Resolver** [src/parlant/core/engines/alpha/relational_resolver.py:15-34]() processes these relationships in a loop until a stable set of active guidelines is reached.

**Sources:** [src/parlant/core/relationships.py:47-53](), [src/parlant/core/engines/alpha/relational_resolver.py:112-130]()

## Tags

Tags provide a flexible categorization mechanism. Parlant uses internal tag conventions for system associations [src/parlant/core/tags.py:42-77]():

- `Tag.for_agent_id(agent_id)` -> `"agent:{agent_id}"`
- `Tag.for_journey_id(journey_id)` -> `"journey:{journey_id}"`
- `Tag.for_journey_node_id(node_id)` -> `"journey_node:{node_id}"`

These tags allow relationships to target groups of entities (e.g., a guideline prioritizing over all guidelines in a specific journey).

**Sources:** [src/parlant/core/tags.py:37-77]()

## SDK Abstractions

The SDK provides high-level abstractions over these core entities, accessible through the `Server` class.

### SDK Entity Mapping

| Core Entity | SDK Class | Creation Method |
|-------------|-----------|-----------------|
| Agent | `p.Agent` | `server.create_agent()` |
| Guideline | `p.Guideline` | `agent.create_guideline()` |
| Journey | `p.Journey` | `agent.create_journey()` |
| Customer | `p.Customer` | `server.create_customer()` |

The SDK layer [src/parlant/sdk.py]() wraps the internal `Application` facade, providing a developer-friendly interface for declarative behavior specification.

**Sources:** [src/parlant/sdk.py:88-150](), [src/parlant/core/application.py]()

---

