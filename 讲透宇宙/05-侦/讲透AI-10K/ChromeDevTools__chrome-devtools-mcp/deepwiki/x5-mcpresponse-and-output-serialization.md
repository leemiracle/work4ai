<!-- source: DeepWiki mcp.deepwiki.com · repo ChromeDevTools/chrome-devtools-mcp · extra page McpResponse and Output Serialization · fetched 2026-11-19 -->

# McpResponse and Output Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/McpContext.ts](src/McpContext.ts)
- [src/McpResponse.ts](src/McpResponse.ts)
- [src/SlimMcpResponse.ts](src/SlimMcpResponse.ts)
- [src/tools/ToolDefinition.ts](src/tools/ToolDefinition.ts)
- [src/utils/pagination.ts](src/utils/pagination.ts)
- [tests/McpContext.test.ts](tests/McpContext.test.ts)
- [tests/McpResponse.test.ts](tests/McpResponse.test.ts)
- [tests/tools/console.test.js.snapshot](tests/tools/console.test.js.snapshot)
- [tests/tools/console.test.ts](tests/tools/console.test.ts)
- [tests/utils.ts](tests/utils.ts)

</details>



## Purpose and Scope
This page details the implementation of `McpResponse` and its subclass `SlimMcpResponse`, which orchestrate deferred data gathering, response serialization, pagination, and experimental compact encodings (`toon` and `gcf`) for the Chrome DevTools MCP server. 

For information on the underlying data collection systems, see [Data Collection System (3.6)](). For information on formatters used by the response system, see [Domain Formatters (3.7.3)]().

**Sources:** [src/McpResponse.ts:88-161](), [src/SlimMcpResponse.ts:11-25]()

---

## Architectural Overview: `McpResponse` and `SlimMcpResponse`

`McpResponse` implements a two-phase builder pattern. In the configuration phase, tool handlers invoke setter methods (such as `setIncludePages()`, `includeSnapshot()`, or `setIncludeNetworkRequests()`) to declare what domain data is required. In the execution phase, the `handle(context)` method lazily evaluates these requirements, queries the `McpContext` and associated collectors, and builds parallel representations: an array of MCP content items (`TextContent` or `ImageContent`) and a machine-readable `structuredContent` object.

`SlimMcpResponse` overrides `handle()` to bypass rich formatting and structured builders, returning a lightweight text payload constructed strictly from accumulated response lines [`src/SlimMcpResponse.ts:11-25]()`.

### Deferred Data Gathering Data Flow
Title: "Deferred Data Gathering in McpResponse.handle()"
```mermaid
graph TB
    subgraph "Code Entity Space"
        ToolHandler["Tool Handler"]
        McpResp["McpResponse.handle()"]
        Context["McpContext"]
        Paginate["paginate()"]
        Encoders["getToonEncode / getGcfEncode"]
    end

    ToolHandler -->|"Configure flags & IDs"| McpResp
    McpResp -->|"Lazy Evaluation"| Context
    Context -->|"Fetch pages, snapshots, logs"| McpResp
    McpResp -->|"Apply pagination options"| Paginate
    McpResp -->|"Format payload (default/toon/gcf)"| Encoders
    Encoders -->|"Return {content, structuredContent}"| ToolHandler
```

**Sources:** [src/McpResponse.ts:382-515](), [src/SlimMcpResponse.ts:11-25](), [src/utils/pagination.ts:22-62]()

---

## Text vs. StructuredContent Output

`McpResponse` translates domain objects into two distinct channels required by the Model Context Protocol:
1. **`content`**: An array of content nodes (primarily `TextContent` with Markdown formatting or `ImageContent` for screenshots) designed for consumption by LLM context windows [`src/McpResponse.ts:543-666]()`.
2. **`structuredContent`**: A serializable JSON object containing raw records, pagination metadata, and structured maps (e.g., accessibility nodes, console messages, or network entries) [`src/McpResponse.ts:681-800]()`.

`SlimMcpResponse` optimizes this process by collapsing both channels into a single plain-text string joined by newlines [`src/SlimMcpResponse.ts:16-23]()`.

**Sources:** [src/McpResponse.ts:543-800](), [src/SlimMcpResponse.ts:11-25]()

---

## Pagination Utilities

To prevent large context payloads when inspecting extensive domain data (such as network request logs or console message histories), response serialization delegates slicing and index validation to the `paginate()` utility function [`src/utils/pagination.ts:22-62]()`.

The pagination configuration accepts `PaginationOptions` (containing `pageIdx` and `pageSize`) and produces a `PaginationResult<Item>` structure:

```typescript
export interface PaginationResult<Item> {
  items: readonly Item[];
  currentPage: number;
  totalPages: number;
  hasNextPage: boolean;
  hasPreviousPage: boolean;
  startIndex: number;
  endIndex: number;
  invalidPage: boolean;
}
```
If no pagination parameters are supplied, `paginate()` returns the entire dataset with `totalPages: 1` and boundary indices set to cover all items [`src/utils/pagination.ts:28-39]()`.

**Sources:** [src/utils/pagination.ts:22-62]()

---

## Experimental Compact Encodings (`toon` and `gcf`)

`McpResponse` supports alternate data serialization formats defined by the `DataFormat` type (`'default' | 'toon' | 'gcf'`) [`src/McpResponse.ts:77]()`. 

When requested, the response serializes structured payloads using experimental compact encodings via `getToonEncode` and `getGcfEncode` imported from the third-party integration layer [`src/McpResponse.ts:44]()`. These encodings reduce token overhead for LLMs by stripping redundant keys and applying dense formatting rules to hierarchical diagnostics.

**Sources:** [src/McpResponse.ts:44](), [src/McpResponse.ts:77]()

---

