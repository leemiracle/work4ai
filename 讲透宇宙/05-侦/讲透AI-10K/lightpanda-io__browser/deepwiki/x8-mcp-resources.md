<!-- source: DeepWiki mcp.deepwiki.com · repo lightpanda-io/browser · extra page MCP Resources · fetched 2026-11-19 -->

# MCP Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcp/Server.zig](src/mcp/Server.zig)
- [src/mcp/protocol.zig](src/mcp/protocol.zig)
- [src/mcp/resources.zig](src/mcp/resources.zig)
- [src/mcp/router.zig](src/mcp/router.zig)

</details>



## Purpose and Scope

MCP Resources provide URI-addressable access to the content of the currently loaded page in different serialization formats. They enable MCP clients to request page data efficiently, in formats like HTML or Markdown, to support AI model interaction and automation workflows.

This page details how the MCP server defines these resources, handles list and read requests, performs streaming serialization of page content, and integrates with the browser session. For related MCP tools handling navigation and evaluation, see [5.2.2 MCP Tools]. For the entire MCP architecture, see [5.2.1 MCP Architecture].

---

## Resource Definitions

The MCP server statically defines a list of resources representing different views of the current page content:

| URI                  | Name            | MIME Type      | Description                                |
|----------------------|-----------------|----------------|--------------------------------------------|
| `mcp://page/html`     | Page HTML       | `text/html`    | Serialized HTML DOM of the current page    |
| `mcp://page/markdown` | Page Markdown   | `text/markdown`| Token-efficient markdown representation    |
| `mcp://skill/pandascript` | PandaScript skill | `text/markdown`| Script text describing the skill           |

These resources are declared in the constant `resource_list` as an array of `protocol.Resource` structs. Each entry specifies its URI, name, optional description, and optional MIME type.

```mermaid
graph TB
    ResourceList["resource_list<br/>[protocol.Resource]"]
    
    HtmlResource["mcp://page/html<br/>text/html"]
    MarkdownResource["mcp://page/markdown<br/>text/markdown"]
    PandaScriptResource["mcp://skill/pandascript<br/>text/markdown"]
    
    ResourceList --> HtmlResource
    ResourceList --> MarkdownResource
    ResourceList --> PandaScriptResource
    
    HtmlResource --> DumpRoot["lp.dump.root() - HTML serialization"]
    MarkdownResource --> MarkdownDump["lp.markdown.dump() - Markdown serialization"]
    PandaScriptResource --> SkillText["lp.skill.text()"]
```

**Sources:** [src/mcp/resources.zig:9-28]()

---

## Request Handling Flow

The MCP protocol exposes two relevant RPC methods for resources:

- `resources/list`: Returns the full list of available resource URIs.
- `resources/read`: Accepts a resource URI and returns the requested content.

The MCP router dispatches incoming requests to these handlers, which interact with the current browser session to extract page content.

```mermaid
sequenceDiagram
    participant Client
    participant Router as MCP Router
    participant ResourcesModule as resources.zig
    participant Server as MCP Server
    participant Session as Browser Session
    participant Page as Current Page
    
    Client->>Router: "resources/list" request
    Router->>ResourcesModule: handleList()
    ResourcesModule->>Server: sendResult(resource_list)
    Server->>Client: JSON resource list
    
    Client->>Router: "resources/read" with {uri}
    Router->>ResourcesModule: handleRead(params)
    ResourcesModule->>ResourcesModule: parse and validate URI
    ResourcesModule->>Session: retrieve currentPage()
    alt Page is loaded
        ResourcesModule->>Server: sendResult(page content)
    else Page not loaded
        ResourcesModule->>Server: sendError(FrameNotLoaded)
    end
    Server->>Client: JSON content or error
```

**Sources:** [src/mcp/resources.zig:24-132](), [src/mcp/router.zig:16-107]()

---

## handleList Implementation

`handleList` is a simple resource listing handler that returns the statically defined `resource_list`. It uses the `server.sendResult` method to serialize and send the list.

```mermaid
graph LR
    Request["Request (resources/list)"]
    HandleList["handleList(server, req)"]
    Response["sendResult(resource_list)"]
    
    Request --> HandleList
    HandleList --> Response
```

**Sources:** [src/mcp/resources.zig:30-33]()

---

## handleRead Implementation

`handleRead` processes requests to read a specific resource URI. It involves multiple steps:

1. **Parameter parsing:** The URI is parsed from the JSON request parameters.
2. **URI validation:** The URI string is matched against a compile-time map `resource_map` of valid resource URIs.
3. **Session page retrieval:** The current page frame is obtained from the active session.
4. **Error handling:** If no page is loaded, a `FrameNotLoaded` error is returned.
5. **Content serialization:** Based on the resource URI, a streaming serialization context (`StreamingText`) is created using the appropriate format: HTML or Markdown.
6. **Result sending:** A structured `ResourceStreamingResult` containing the streamable content is sent back to the client.

```mermaid
graph TB
    Request["Request with params.uri"]
    Parse["Parse ReadParams(JSON)"]
    Validate["Validate URI in resource_map"]
    CheckPage{"Page loaded?"}
    
    ErrorInvalidParams["sendError(InvalidParams)"]
    ErrorInvalidRequest["sendError(InvalidRequest)"]
    ErrorPageNotLoaded["sendError(FrameNotLoaded)"]
    ErrorInternalError["sendError(InternalError)"]

    BuildResult["Build ResourceStreamingResult struct"]
    SendResult["sendResult(ResourceStreamingResult)"]

    Request --> Parse
    Parse -->|Success| Validate
    Parse -->|Fail| ErrorInvalidParams
    
    Validate -->|Not found| ErrorInvalidRequest
    Validate -->|Found| CheckPage
    
    CheckPage -->|No| ErrorPageNotLoaded
    CheckPage -->|Yes| BuildResult
    BuildResult --> SendResult
    SendResult -->|Fail| ErrorInternalError
```

**Sources:** [src/mcp/resources.zig:83-132]()

---

## URI Validation Mapping

The MCP server uses a compile-time string map (`resource_map`) that maps resource URI strings to an enum of allowed URIs for validation and dispatch:

```mermaid
graph LR
    ResourceMap["resource_map<br/>StaticStringMap<ResourceUri enum>"]
    
    UriHtml["'mcp://page/html'"]
    UriMarkdown["'mcp://page/markdown'"]
    UriPandaScript["'mcp://skill/pandascript'"]
    
    EnumHtml["ResourceUri.@'mcp://page/html'"]
    EnumMarkdown["ResourceUri.@'mcp://page/markdown'"]
    EnumPandaScript["ResourceUri.@'mcp://skill/pandascript'"]
    
    ResourceMap --> UriHtml
    ResourceMap --> UriMarkdown
    ResourceMap --> UriPandaScript
    UriHtml --> EnumHtml
    UriMarkdown --> EnumMarkdown
    UriPandaScript --> EnumPandaScript
```

**Sources:** [src/mcp/resources.zig:71-81]()

---

## Streaming Serialization

### Motivation

To handle potentially very large page contents efficiently, the MCP resource server does not create an in-memory string of the full serialized content. Instead, it performs streaming JSON serialization directly to the output writer.

### ResourceStreamingResult Structure

The response format for resource read requests is wrapped in:

- An array `contents` with entries containing:
  - `uri`
  - `mimeType`
  - `text`: a special streamable text object with a custom JSON stringification.

```mermaid
graph TB
    ResourceStreamingResult["ResourceStreamingResult struct"]
    ContentsArray["contents: []"]
    ContentItem["{ uri, mimeType, text }"]
    StreamingText["text: StreamingText"]

    ResourceStreamingResult --> ContentsArray
    ContentsArray --> ContentItem
    ContentItem --> StreamingText
```

---

### StreamingText Serialization Process

The `StreamingText` struct holds a reference to the current page frame (`*lp.Frame`) and the output format (`html` or `markdown`). Its custom `jsonStringify` method serializes the page content on the fly:

```mermaid
graph TB
    StreamingText["StreamingText.jsonStringify()"]
    BeginRaw["jw.beginWriteRaw()"]
    WriteQuoteOpen["jw.writer.writeByte('\"')"]
    EscapingWriterInit["JsonEscapingWriter.init(jw.writer)"]
    FormatCheck{"format?"}
    DumpRoot["lp.dump.root() (HTML serialization)"]
    MarkdownDump["lp.markdown.dump()"]
    WriteQuoteClose["jw.writer.writeByte('\"')"]
    EndRaw["jw.endWriteRaw()"]

    StreamingText --> BeginRaw --> WriteQuoteOpen --> EscapingWriterInit --> FormatCheck
    FormatCheck -->|html| DumpRoot
    FormatCheck -->|markdown| MarkdownDump
    DumpRoot --> WriteQuoteClose --> EndRaw
    MarkdownDump --> WriteQuoteClose --> EndRaw
```

Steps:

1. Start raw JSON writing mode to emit a JSON string literal manually.
2. Write a leading quote.
3. Construct an escaping writer that wraps the output to properly escape JSON characters (`"`, `\`, control chars).
4. Invoke the appropriate page dump method to serialize either raw HTML or Markdown representation directly to the escaping writer.
5. Write the closing quote.
6. End raw writing mode.

This streaming ensures low memory usage lifting the entire page as a single string and enables clients to start consuming content immediately.

**Sources:** [src/mcp/resources.zig:40-67]()

---

### JsonEscapingWriter

The `JsonEscapingWriter` wraps a standard output writer and overrides its `write` method to escape characters per JSON string syntax. It uses the standard library's `std.json.Stringify.encodeJsonStringChars()` for the escaping logic.

```mermaid
graph LR
    InnerWriter["*std.io.Writer"]
    JsonEscapingWriter["JsonEscapingWriter"]
    DrainMethod["drain() vtable method"]
    EscapeUtil["std.json.Stringify.encodeJsonStringChars()"]
    
    InnerWriter --> JsonEscapingWriter
    JsonEscapingWriter --> DrainMethod
    DrainMethod --> EscapeUtil
    EscapeUtil --> InnerWriter
```

This mechanism guarantees that streamed page content is correctly represented inside a JSON string.

**Sources:** [src/mcp/protocol.zig:178-210]()

---

## Format-Specific Serialization

### HTML Format

For the resource URI `mcp://page/html`, the MCP server calls the browser's HTML dumper:

- The `lp.dump.root()` function serializes the DOM tree starting from `frame.document`.
- The output goes to the escaping writer in streaming mode.

```mermaid
graph LR
    Frame["*lp.Frame"]
    Document["frame.document"]
    DumpRoot["lp.dump.root()"]
    Writer["JsonEscapingWriter.writer"]

    Frame --> Document --> DumpRoot
    Writer --> DumpRoot
```

The result is a fully serialized HTML document representing the current page.

**Sources:** [src/mcp/resources.zig:49-53]()

---

### Markdown Format

For the resource URI `mcp://page/markdown`, the server invokes:

- `lp.markdown.dump()`, which produces a Markdown representation optimized for token efficiency and AI consumption.
- The input is the page document node.
- The output is streamed to the escaping writer.

```mermaid
graph LR
    Frame["*lp.Frame"]
    DocumentNode["frame.document.asNode()"]
    MarkdownDump["lp.markdown.dump()"]
    Writer["JsonEscapingWriter.writer"]

    Frame --> DocumentNode --> MarkdownDump
    Writer --> MarkdownDump
```

**Sources:** [src/mcp/resources.zig:54-61](), [src/browser/markdown.zig:143-164]() (external reference)

---

## Error Handling

The MCP server handles several error conditions in `handleRead`:

| Error Condition                 | MCP Error Code | Description                          |
|--------------------------------|----------------|------------------------------------|
| Missing or malformed params     | InvalidParams  | Parameters missing or invalid JSON |
| Resource URI not found in map   | InvalidRequest | Unknown resource URI                |
| No page currently loaded        | FrameNotLoaded | Page frame is `null`                |
| Serialization failure (internal)| InternalError  | Dumping or writing failed          |

These errors are sent back as MCP JSON-RPC errors with the appropriate code.

**Sources:** [src/mcp/resources.zig:84-111](), [src/mcp/protocol.zig:45-60]()

---

## Integration with Browser Session

The resources operate tightly with the MCP's active browser session:

- The server keeps a pointer to the active `lp.ToolSession` representing the page context.
- The current page is accessed via `server.active_session.session.currentFrame()`.
- If no page is loaded currently, resource read requests return a `FrameNotLoaded` error.

```mermaid
graph TB
    Server["Server.zig MCP.Server"]
    ActiveSession["server.active_session (lp.ToolSession)"]
    CurrentFrame["active_session.session.currentFrame()"]
    Page["*lp.Frame or null"]

    Server --> ActiveSession --> CurrentFrame --> Page
    Page -->|null| Error["sendError(FrameNotLoaded)"]
    Page -->|valid| Serialize["StreamingText.jsonStringify"]
```

This live connection ensures resource responses are always consistent with the current browsing state.

**Sources:** [src/mcp/resources.zig:107-109](), [src/mcp/Server.zig:39-44]()

---

## Response Structure

The final response returned by `handleRead` uses the `ResourceStreamingResult` format, serialized as JSON with streaming content embedded:

```mermaid
graph TB
    Response["MCP JSON-RPC Response"]
    Result["ResourceStreamingResult"]
    Contents["contents array"]
    Item["{ uri, mimeType, text }"]

    Response --> Result
    Result --> Contents
    Contents --> Item

    Item --> Uri["uri: string"]
    Item --> MimeType["mimeType: string"]
    Item --> Text["text: StreamingText"]
```

This conforms to the MCP specification's expectation for resource content delivery.

**Sources:** [src/mcp/resources.zig:40-48](), [src/mcp/Server.zig:116-122]()

---

## Message Routing Integration

The MCP router maps the methods `"resources/list"` and `"resources/read"` to the resource handlers:

```mermaid
graph LR
    MethodMap["router.zig method_map"]
    
    ListMethod["'resources/list'"]
    ReadMethod["'resources/read'"]
    
    EnumList["Method.resources/list"]
    EnumRead["Method.resources/read"]
    
    HandleListCall["resources.handleList()"]
    HandleReadCall["resources.handleRead()"]
    
    MethodMap --> ListMethod --> EnumList --> HandleListCall
    MethodMap --> ReadMethod --> EnumRead --> HandleReadCall
```

Routing is done in `router.handleMessage()`, which decodes incoming JSON requests and dispatches them accordingly.

**Sources:** [src/mcp/router.zig:62-106]()

---

## Memory Management and Efficiency

- **Arena allocator:** Requests share a per-request arena allocator for temporary allocations (e.g., parsing parameters), provided by the router to resource handlers.
- **Streaming output:** The large page content is streamed directly into the MCP response via `JsonEscapingWriter` without allocation of intermediate buffers.
- **Isolate locking:** The MCP server enters the page's V8 isolate context during resource read requests to ensure safe JS integration when dumping the DOM.
- **Mutex logic:** While not explicitly shown here, streaming output avoids concurrency issues by serializing MCP responses on the transport side.

This design prioritizes low-latency, low-memory resource access suitable for AI workloads querying page content.

**Sources:** [src/mcp/router.zig:16-46](), [src/mcp/Server.zig:107-114](), [src/mcp/resources.zig:122-132]()

---

# Summary

The MCP Resources subsystem exposes key URIs that allow clients to fetch the current loaded page content in high-fidelity HTML or efficient Markdown forms via the MCP protocol. It uses a compile-time known resource list, validates URIs, streams JSON serialization with escaping, and integrates closely with the live browser session to provide accurate and up-to-date page snapshots.

---

# References

- `src/mcp/resources.zig` (lines 1-133): Resource definitions, list/read handlers, streaming serialization
- `src/mcp/router.zig` (lines 1-107): MCP router dispatch to resources
- `src/mcp/protocol.zig` (lines 1-223): MCP JSON-RPC types, error codes, and escaping writer
- `src/mcp/Server.zig` (lines 30-130): MCP server session and transport integration, isolate management

---

