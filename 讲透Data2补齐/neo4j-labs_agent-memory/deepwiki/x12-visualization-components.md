<!-- source: DeepWiki mcp.deepwiki.com · repo neo4j-labs/agent-memory · extra page Visualization Components · fetched 2026-11-22 -->

# Visualization Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/lennys-memory/backend/src/api/routes/memory.py](examples/lennys-memory/backend/src/api/routes/memory.py)
- [examples/lennys-memory/backend/src/api/schemas.py](examples/lennys-memory/backend/src/api/schemas.py)
- [examples/lennys-memory/frontend/src/components/chat/cards/BaseCard.tsx](examples/lennys-memory/frontend/src/components/chat/cards/BaseCard.tsx)
- [examples/lennys-memory/frontend/src/components/chat/cards/DataCard.tsx](examples/lennys-memory/frontend/src/components/chat/cards/DataCard.tsx)
- [examples/lennys-memory/frontend/src/components/chat/cards/EntityCard.tsx](examples/lennys-memory/frontend/src/components/chat/cards/EntityCard.tsx)
- [examples/lennys-memory/frontend/src/components/chat/cards/GraphCard.tsx](examples/lennys-memory/frontend/src/components/chat/cards/GraphCard.tsx)
- [examples/lennys-memory/frontend/src/components/chat/cards/MemoryGraphCard.tsx](examples/lennys-memory/frontend/src/components/chat/cards/MemoryGraphCard.tsx)
- [examples/lennys-memory/frontend/src/components/chat/cards/ToolResultCard.tsx](examples/lennys-memory/frontend/src/components/chat/cards/ToolResultCard.tsx)
- [examples/lennys-memory/frontend/src/components/chat/cards/toolCardRegistry.ts](examples/lennys-memory/frontend/src/components/chat/cards/toolCardRegistry.ts)
- [examples/lennys-memory/frontend/src/components/chat/cards/types.ts](examples/lennys-memory/frontend/src/components/chat/cards/types.ts)
- [examples/lennys-memory/frontend/src/components/layout/Footer.tsx](examples/lennys-memory/frontend/src/components/layout/Footer.tsx)
- [examples/lennys-memory/frontend/src/components/memory/MemoryGraphView.tsx](examples/lennys-memory/frontend/src/components/memory/MemoryGraphView.tsx)
- [examples/lennys-memory/frontend/src/components/ui/switch.tsx](examples/lennys-memory/frontend/src/components/ui/switch.tsx)
- [examples/lennys-memory/frontend/src/components/ui/tooltip.tsx](examples/lennys-memory/frontend/src/components/ui/tooltip.tsx)
- [examples/lennys-memory/frontend/src/lib/api.ts](examples/lennys-memory/frontend/src/lib/api.ts)
- [examples/lennys-memory/frontend/src/lib/types.ts](examples/lennys-memory/frontend/src/lib/types.ts)

</details>



## Purpose and Scope

This page documents the frontend visualization components that render tool call results in the Lenny's Memory demo application. When the agent invokes tools during conversation, results are displayed as interactive cards with specialized visualizations (maps, graphs, tables, knowledge panels). The system uses a registry pattern to automatically select appropriate card types based on tool names and result structure.

For information about the chat interface and message flow, see [Chat Interface](4.3.1). For backend API routes that produce the tool results, see [API Routes and SSE Streaming](4.2.2).

---

## Architecture Overview

### Card Selection and Rendering Flow

```mermaid
graph TB
    subgraph "Natural Language Space"
    UserQuery["User Query: 'Where is Airbnb based?'"]
    AgentThought["Agent Thought: 'I need to find Airbnb location'"]
    end

    subgraph "Code Entity Space"
    ToolCall["ToolCall Object [types.ts]"]
    ToolResultCard["ToolResultCard Component [ToolResultCard.tsx]"]
    Registry["getCardTypeForTool() [toolCardRegistry.ts]"]
    Extractors["Data Extractors [toolCardRegistry.ts]"]
    
    MapCard["MapCard [MapCard.tsx]"]
    GraphCard["GraphCard [GraphCard.tsx]"]
    EntityCard["EntityCard [EntityCard.tsx]"]
    DataCard["DataCard [DataCard.tsx]"]
    StatsCard["StatsCard [StatsCard.tsx]"]
    MemoryGraphCard["MemoryGraphCard [MemoryGraphCard.tsx]"]
    RawJsonCard["RawJsonCard [RawJsonCard.tsx]"]
    end

    UserQuery --> AgentThought
    AgentThought --> ToolCall
    ToolCall --> ToolResultCard
    ToolResultCard --> Registry
    Registry --> Extractors
    
    Extractors --> MapCard
    Extractors --> GraphCard
    Extractors --> EntityCard
    Extractors --> DataCard
    Extractors --> StatsCard
    Extractors --> MemoryGraphCard
    Extractors --> RawJsonCard
```

**Flow**: The `ToolResultCard` component receives tool call data from the SSE stream, parses JSON if necessary, determines card type via registry lookup, extracts structured data using type-specific extractors, and renders the appropriate card component with expand/collapse support.

Sources: [examples/lennys-memory/frontend/src/components/chat/cards/ToolResultCard.tsx:37-199](), [examples/lennys-memory/frontend/src/lib/types.ts:5-12]()

---

## Card Type Registry System

### Tool Name to Card Type Mapping

The `getCardTypeForTool` function in `toolCardRegistry.ts` implements a rule-based classifier that maps tool names to card types:

```mermaid
graph TD
    ToolName["Tool Name String"]
    CheckLocation{{"name.includes('location', '_near', '_path', '_clusters')"}}
    CheckEntity{{"name.includes('entity_context', 'get_entity')"}}
    CheckRelated{{"name.includes('related_entities')"}}
    CheckMemoryGraph{{"name.includes('memory_graph_search')"}}
    CheckStats{{"name.includes('get_stats', 'top_entities', 'memory_stats')"}}
    CheckSearch{{"name.includes('search', 'list', 'preferences', 'similar')"}}
    
    HasLocationData{{"hasLocationData() [toolCardRegistry.ts]"}}
    HasEntityData{{"hasEntityData() [toolCardRegistry.ts]"}}
    
    MapCard["CardType: 'map'"]
    GraphCard["CardType: 'graph'"]
    EntityCard["CardType: 'entity'"]
    MemoryGraphCard["CardType: 'memory_graph'"]
    StatsCard["CardType: 'stats'"]
    DataCard["CardType: 'data'"]
    RawCard["CardType: 'raw'"]
    
    ToolName --> CheckLocation
    CheckLocation -->|Yes| HasLocationData
    HasLocationData -->|Yes| MapCard
    HasLocationData -->|No| CheckEntity
    
    CheckLocation -->|No| CheckEntity
    CheckEntity -->|Yes| HasEntityData
    HasEntityData -->|Yes| EntityCard
    HasEntityData -->|No| CheckRelated
    
    CheckEntity -->|No| CheckRelated
    CheckRelated -->|Yes| GraphCard
    CheckRelated -->|No| CheckMemoryGraph
    
    CheckMemoryGraph -->|Yes| MemoryGraphCard
    CheckMemoryGraph -->|No| CheckStats
    
    CheckStats -->|Yes| StatsCard
    CheckStats -->|No| CheckSearch
    
    CheckSearch -->|Yes| DataCard
    CheckSearch -->|No| RawCard
```

**CardType Enum**: `"map" | "graph" | "data" | "stats" | "entity" | "memory_graph" | "raw"`

Sources: [examples/lennys-memory/frontend/src/components/chat/cards/toolCardRegistry.ts:22-80](), [examples/lennys-memory/frontend/src/components/chat/cards/types.ts:11-18]()

---

## Data Extraction Pipeline

### Extractor Functions by Card Type

| Extractor Function | Input | Output | Purpose |
|-------------------|-------|--------|---------|
| `extractLocations()` | Tool result (array/path/clusters) | `LocationData[]` | Parse coordinates, names, descriptions |
| `extractPathNodes()` | Tool result with `nodes` array | `PathNode[]` | Extract path sequence for map lines |
| `extractGraphData()` | Tool result (entities/relations) | `{nodes[], relationships[]}` | Build graph visualization data |
| `extractStats()` | Tool result object | `StatItem[]` | Map numeric metrics to display format |
| `extractTableData()` | Array of objects | `{columns[], rows[], title}` | Auto-detect or map columns for table |
| `extractEntityData()` | Entity context object | `{entity, mentions[], relatedEntities[]}` | Parse knowledge panel structure |
| `extractMemoryGraphData()` | Memory graph result | `MemoryGraphSearchResult` | Combine nodes/rels/summary |

Sources: [examples/lennys-memory/frontend/src/components/chat/cards/toolCardRegistry.ts:152-250](), [examples/lennys-memory/frontend/src/components/chat/cards/ToolResultCard.tsx:68-187]()

---

## Card Components

### 1. MapCard - Geographic Visualization

**Purpose**: Render location entities on an interactive map with path visualization.

**Key Features**:
- **Path Mode**: Visualizes shortest graph paths between locations using `Polyline` overlays.
- **Location Extraction**: Handles direct arrays, path results with `{nodes: [...]}` structure, and cluster results with `{clusters: [...]}`.

Sources: [examples/lennys-memory/frontend/src/components/chat/cards/toolCardRegistry.ts:152-231](), [examples/lennys-memory/frontend/src/components/chat/cards/types.ts:62-73]()

---

### 2. GraphCard - Relationship Visualization

**Purpose**: Visualize entity relationships using Neo4j NVL (Network Visualization Library) with D3 force-directed layout.

**Component**: `GraphCard` with `InteractiveNvlWrapper` from `@neo4j-nvl/react`.

**Node Type Colors** (from `graphNodeColors` constant):

| Entity Type | Color Hex | Palette |
|------------|-----------|---------|
| PERSON | #DA7194 | Pink |
| ORGANIZATION | #F79767 | Orange |
| LOCATION | #68BDF6 | Blue |
| TOPIC/CONCEPT | #A4DD00 | Green |
| EVENT/EPISODE | #C990C0 | Purple |
| OBJECT | #57C7E3 | Cyan |
| Default | #8B5CF6 | Purple |

**Focus Node**: Nodes matching `focusNodeId` are rendered larger and marked as selected.

Sources: [examples/lennys-memory/frontend/src/components/chat/cards/GraphCard.tsx:31-139](), [examples/lennys-memory/frontend/src/components/chat/cards/toolCardRegistry.ts:252-335]()

---

### 3. EntityCard - Knowledge Panel

**Purpose**: Display enriched entity information in a Wikipedia-style knowledge panel with image, description, and podcast mentions.

**Structure**:
- **Compact View**: 100px image, 3-line description, top 3 related entities.
- **Expanded View**: Full description, all related entities, and up to 10 podcast mentions.

Sources: [examples/lennys-memory/frontend/src/components/chat/cards/EntityCard.tsx:104-237](), [examples/lennys-memory/frontend/src/components/chat/cards/types.ts:210-217]()

---

### 4. DataCard - Table Visualization

**Purpose**: Display search results, entity lists, and structured data in a responsive table format.

**Column Auto-Detection**: `extractTableData()` provides tool-specific column mappings for tools like `search_podcast`, `list_episode`, and `preferences`.

Sources: [examples/lennys-memory/frontend/src/components/chat/cards/DataCard.tsx:61-199](), [examples/lennys-memory/frontend/src/components/chat/cards/toolCardRegistry.ts:430-527]()

---

### 5. StatsCard - Metrics Display

**Purpose**: Render numeric statistics as a grid of colored stat cards. It extracts items like `total_episodes`, `total_entities`, or top entity mention counts.

Sources: [examples/lennys-memory/frontend/src/components/chat/cards/toolCardRegistry.ts:337-428]()

---

### 6. MemoryGraphCard - Combined Visualization

**Purpose**: Display memory graph search results that combine vector similarity search with graph traversal, showing `Message` nodes connected to `Entity` nodes via `MENTIONS` or `EXTRACTED_FROM` relationships.

Sources: [examples/lennys-memory/frontend/src/components/chat/cards/toolCardRegistry.ts:632-727]()

---

### 7. RawJsonCard - Fallback Display

**Purpose**: Display tool results as formatted JSON when no specialized card type matches or data extraction fails.

Sources: [examples/lennys-memory/frontend/src/components/chat/cards/ToolResultCard.tsx:189-198]()

---

## Expand/Collapse System

### BaseCard Component Pattern

All card components extend `BaseCard` which provides consistent header actions and status badges.

```mermaid
graph LR
    subgraph "UI Component Space"
    BaseCard["BaseCard [BaseCard.tsx]"]
    CardHeader["Card.Header [Chakra UI]"]
    ExpandButton["IconButton [LuExpand/LuMinimize2]"]
    Dialog["DialogRoot [Chakra UI]"]
    end

    subgraph "Data Flow"
    ToolStatus["toolCall.status ('success', 'error', 'pending')"]
    Duration["toolCall.duration_ms"]
    end

    ToolStatus --> CardHeader
    Duration --> CardHeader
    BaseCard --> ExpandButton
    ExpandButton -->|onClick| Dialog
```

**BaseCardProps Interface**:
```typescript
interface BaseCardProps {
  toolCall: ToolCall;
  isExpanded?: boolean;
  onExpand?: () => void;
  onCollapse?: () => void;
  compactHeight?: number;
}
```

Sources: [examples/lennys-memory/frontend/src/components/chat/cards/BaseCard.tsx:38-131](), [examples/lennys-memory/frontend/src/components/chat/cards/types.ts:23-34]()

---

## Integration with Backend

### SSE Event Types for Tool Visualization

The frontend consumes Server-Sent Events (SSE) that trigger tool visualization updates.

| Event Type | Interface | Description |
|------------|-----------|-------------|
| `tool_call` | `SSEToolCallEvent` | Triggers creation of a pending ToolCall card. |
| `tool_result` | `SSEToolResultEvent` | Updates card with result data and duration. |

Sources: [examples/lennys-memory/frontend/src/lib/types.ts:74-87](), [examples/lennys-memory/frontend/src/components/chat/cards/ToolResultCard.tsx:41-51]()

---

