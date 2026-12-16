<!-- source: DeepWiki mcp.deepwiki.com · repo zaidmukaddam/scira · page 6 Content Rendering System · fetched 2026-11-19 -->

# Content Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/pricing/_component/pricing-table.tsx](app/pricing/_component/pricing-table.tsx)
- [components/markdown.tsx](components/markdown.tsx)
- [components/message-parts/index.tsx](components/message-parts/index.tsx)
- [components/message.tsx](components/message.tsx)
- [components/messages.tsx](components/messages.tsx)
- [components/settings-dialog.tsx](components/settings-dialog.tsx)
- [lib/db/queries.ts](lib/db/queries.ts)
- [lib/db/schema.ts](lib/db/schema.ts)

</details>



## Purpose and Scope

The Content Rendering System is responsible for displaying chat messages and their associated content in the Scira interface. This includes text rendering with markdown support, LaTeX equations, interactive tool results, charts, maps, and specialized visualizations. The system handles both simple text messages and complex multi-part responses containing tool invocations, data visualizations, and Model Context Protocol (MCP) application outputs.

For information about how messages are created and streamed from the backend, see [Search API & Stream Processing](#5.1). For details on the chat interface container that manages message state, see [ChatInterface Component](#4.1).

---

## Message Display Architecture

### Component Hierarchy

The message rendering system follows a hierarchical structure with clear separation of concerns:

```mermaid
graph TB
    Messages["Messages Component<br/>(components/messages.tsx)"]
    Message["Message Component<br/>(components/message.tsx)"]
    MessagePartRenderer["MessagePartRenderer<br/>(components/message-parts/index.tsx)"]
    MarkdownRenderer["MarkdownRenderer<br/>(components/markdown.tsx)"]
    ToolComponents["Tool Result Components"]
    
    Messages -->|"Renders list of"| Message
    Message -->|"Delegates parts to"| MessagePartRenderer
    MessagePartRenderer -->|"Text parts"| MarkdownRenderer
    MessagePartRenderer -->|"Tool invocations"| ToolComponents
    
    Message -->|"Edit mode"| MessageEditor["MessageEditor"]
    Message -->|"Errors"| EnhancedErrorDisplay["EnhancedErrorDisplay"]
    
    ToolComponents --> MapComponent["MapComponent"]
    ToolComponents --> StockChart["InteractiveStockChart"]
    ToolComponents --> WeatherChart["WeatherChart"]
    ToolComponents --> AppBridge["AppBridge (MCP)"]
```

**Sources:** [components/messages.tsx:1-42](), [components/message.tsx:1-45](), [components/message-parts/index.tsx:1-125]()

### Message List Management

The `Messages` component filters and manages the display of chat messages, maintaining state for reasoning sections and handling visibility transitions.

| Responsibility | Implementation |
|----------------|----------------|
| Message filtering | Keeps user and assistant messages, filters out empty responses [components/messages.tsx:74-110]() |
| Visibility tracking | Maintains `reasoningVisibilityMap` for expandable sections [components/messages.tsx:68-69]() |
| Active tool detection | Tracks `hasActiveToolInvocations` for loading states [components/messages.tsx:113-125]() |
| Error handling | Detects missing assistant responses and displays retry UI [components/messages.tsx:130-156]() |

For details, see [Message Display Components](#6.1).

---

## Markdown Processing Pipeline

### Content Preprocessing

The `MarkdownRenderer` uses a sophisticated preprocessing pipeline to protect special content (code, LaTeX, tables) before markdown parsing to prevent syntax collisions.

```mermaid
graph TB
    Input["Raw Markdown Content"]
    
    Input --> ProtectCode["1. Protect Code Blocks<br/>(components/markdown.tsx:301-357)"]
    ProtectCode --> ProtectTables["2. Protect Tables<br/>(components/markdown.tsx:359-420)"]
    ProtectTables --> ProtectLatex["3. Extract LaTeX<br/>(components/markdown.tsx:422-550)"]
    ProtectLatex --> ProcessCitations["4. Process Citations<br/>(components/markdown.tsx:552-893)"]
    ProcessCitations --> MarkdownParsing["5. Markdown Parsing<br/>(marked-react)"]
    MarkdownParsing --> Output["Rendered Output"]
```

**Sources:** [components/markdown.tsx:294-950]()

### Key Features
- **LaTeX Support**: Detects block and inline LaTeX while avoiding false positives like currency amounts [components/markdown.tsx:426-502]().
- **Citation Grouping**: Identifies consecutive links and groups them into a single citation UI element [components/markdown.tsx:775-827]().
- **Lazy Rendering**: Large code blocks (>5000 chars) are lazy-loaded via `LazyCodeBlock` to maintain UI responsiveness [components/markdown.tsx:244-273]().

For details, see [Markdown Processing Pipeline](#6.2).

---

## Message Part Dispatching

### MessagePartRenderer Component

The `MessagePartRenderer` acts as a dispatcher, routing different part types (text, reasoning, tool-invocation, tool-result) to appropriate rendering logic.

```mermaid
graph LR
    Part["ChatMessage Part"]
    Renderer["MessagePartRenderer"]
    
    Part --> Renderer
    Renderer -->|"type: 'text'"| MarkdownRenderer
    Renderer -->|"type: 'reasoning'"| ReasoningPartView
    Renderer -->|"type: 'tool-invocation'"| ToolUI["Tool UI (Search, Maps, etc.)"]
    Renderer -->|"type: 'dynamic-tool'"| AppBridge["AppBridge (MCP iframe)"]
```

**Sources:** [components/message-parts/index.tsx:166-235](), [components/message-parts/index.tsx:738-1800]()

### Specialized Tool Rendering
- **Search Results**: Custom views for Web, Academic, X (Twitter), and Reddit results [components/message-parts/index.tsx:738-860]().
- **Financial Data**: Interactive charts for stocks and cryptocurrency prices [components/message-parts/index.tsx:1102-1184]().
- **MCP Integration**: The `AppBridge` provides a sandboxed iframe environment for Model Context Protocol applications [components/message-parts/index.tsx:195-200]().

For details, see [Message Parts & Tool Results](#6.3).

---

## Interactive Visualizations

Scira includes a rich library of interactive components that are dynamically loaded to optimize performance.

| Category | Components | Features |
|----------|------------|----------|
| **Geospatial** | `MapComponent`, `NearbySearchMapView` | Leaflet-based interactive maps, markers [components/message-parts/index.tsx:92-96](). |
| **Financial** | `InteractiveStockChart`, `CryptoChart` | Recharts-based price history with tooltips [components/message-parts/index.tsx:97-103](). |
| **Media** | `YouTubeSearchResults`, `TMDBResult` | Video embeds and rich movie/TV metadata [components/message-parts/index.tsx:107-108](). |
| **Execution** | `CodeInterpreterView`, `ExtremeSearch` | Code execution outputs and deep research summaries [components/message-parts/index.tsx:1648-1710](). |

For details, see [Interactive Visualizations](#6.4).

---

## Error & Action Handling

The system includes a robust error display and message action framework.

- **EnhancedErrorDisplay**: Provides context-aware error messages (Auth, Upgrade, Rate Limit) with specific recovery actions like "Sign In" or "Upgrade" [components/message.tsx:48-272]().
- **Message Actions**: Hover actions for copying, sharing, branching (creating a new chat from a message), and exporting to PDF/Markdown [components/message.tsx:700-791]().
- **Retry Logic**: `handleRetry` manages stopping active streams and deleting trailing messages before regenerating [components/messages.tsx:159-185]().

**Sources:** [components/message.tsx:48-272](), [components/messages.tsx:159-185]()

---

