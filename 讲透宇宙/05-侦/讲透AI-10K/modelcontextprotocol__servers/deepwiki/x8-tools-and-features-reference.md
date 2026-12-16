<!-- source: DeepWiki mcp.deepwiki.com · repo modelcontextprotocol/servers · extra page Tools and Features Reference · fetched 2026-11-19 -->

# Tools and Features Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/everything/prompts/args.ts](src/everything/prompts/args.ts)
- [src/everything/prompts/completions.ts](src/everything/prompts/completions.ts)
- [src/everything/prompts/simple.ts](src/everything/prompts/simple.ts)
- [src/everything/resources/files.ts](src/everything/resources/files.ts)
- [src/everything/resources/session.ts](src/everything/resources/session.ts)
- [src/everything/resources/templates.ts](src/everything/resources/templates.ts)
- [src/everything/tools/echo.ts](src/everything/tools/echo.ts)
- [src/everything/tools/get-annotated-message.ts](src/everything/tools/get-annotated-message.ts)
- [src/everything/tools/get-env.ts](src/everything/tools/get-env.ts)
- [src/everything/tools/get-resource-links.ts](src/everything/tools/get-resource-links.ts)
- [src/everything/tools/get-resource-reference.ts](src/everything/tools/get-resource-reference.ts)
- [src/everything/tools/get-structured-content.ts](src/everything/tools/get-structured-content.ts)
- [src/everything/tools/get-sum.ts](src/everything/tools/get-sum.ts)
- [src/everything/tools/get-tiny-image.ts](src/everything/tools/get-tiny-image.ts)
- [src/everything/tools/gzip-file-as-resource.ts](src/everything/tools/gzip-file-as-resource.ts)
- [src/everything/tools/toggle-simulated-logging.ts](src/everything/tools/toggle-simulated-logging.ts)
- [src/everything/tools/toggle-subscriber-updates.ts](src/everything/tools/toggle-subscriber-updates.ts)

</details>



## Purpose and Scope

This page provides a comprehensive reference for all tools, prompts, and resources exposed by the Everything Server. It documents the registration patterns, input schemas, and behavior of each feature. For architectural patterns and server organization, see [Architecture and Design Patterns](2.1.1). For details on Tasks, Sampling, and Elicitation implementations, see [Advanced Features](2.1.4).

## Tools Overview

The Everything Server exposes a variety of tools demonstrating the breadth of MCP capabilities. These range from simple utility functions to complex, multi-step operations involving resource registration and client callbacks.

### Tool Registration Architecture

```mermaid
graph TB
    ServerFactory["McpServer<br/>sdk/server/mcp.js"]
    RegisterTools["registerTools(server)<br/>tools/index.ts"]
    ConditionalRegistration["registerConditionalTools(server)<br/>tools/index.ts"]
    
    subgraph "Standard Registration"
        Echo["registerEchoTool<br/>src/everything/tools/echo.ts"]
        GetSum["registerGetSumTool<br/>src/everything/tools/get-sum.ts"]
        GetEnv["registerGetEnvTool<br/>src/everything/tools/get-env.ts"]
        GetImage["registerGetTinyImageTool<br/>src/everything/tools/get-tiny-image.ts"]
        GetAnnotated["registerGetAnnotatedMessageTool<br/>src/everything/tools/get-annotated-message.ts"]
        GetStructured["registerGetStructuredContentTool<br/>src/everything/tools/get-structured-content.ts"]
        GetResourceLinks["registerGetResourceLinksTool<br/>src/everything/tools/get-resource-links.ts"]
        GetResourceRef["registerGetResourceReferenceTool<br/>src/everything/tools/get-resource-reference.ts"]
        GzipFile["registerGZipFileAsResourceTool<br/>src/everything/tools/gzip-file-as-resource.ts"]
        LongRunning["registerTriggerLongRunningOperationTool<br/>src/everything/tools/trigger-long-running-operation.ts"]
        ToggleLogging["registerToggleSimulatedLoggingTool<br/>src/everything/tools/toggle-simulated-logging.ts"]
        ToggleUpdates["registerToggleSubscriberUpdatesTool<br/>src/everything/tools/toggle-subscriber-updates.ts"]
    end
    
    subgraph "Conditional Registration<br/>(Capability Gated)"
        GetRoots["registerGetRootsListTool<br/>src/everything/tools/get-roots-list.ts"]
        TriggerSampling["registerTriggerSamplingRequestTool<br/>src/everything/tools/trigger-sampling-request.ts"]
        TriggerElicit["registerTriggerElicitationRequestTool<br/>src/everything/tools/trigger-elicitation-request.ts"]
        TriggerUrlElicit["registerTriggerUrlElicitationTool<br/>src/everything/tools/trigger-url-elicitation.ts"]
        SimulateResearch["registerSimulateResearchQueryTool<br/>src/everything/tools/simulate-research-query.ts"]
        SamplingAsync["registerTriggerSamplingRequestAsyncTool<br/>src/everything/tools/trigger-sampling-request-async.ts"]
        ElicitAsync["registerTriggerElicitationRequestAsyncTool<br/>src/everything/tools/trigger-elicitation-request-async.ts"]
    end
    
    RegisterTools --> Echo
    RegisterTools --> GetSum
    RegisterTools --> GetEnv
    RegisterTools --> GetImage
    RegisterTools --> GetAnnotated
    RegisterTools --> GetStructured
    RegisterTools --> GetResourceLinks
    RegisterTools --> GetResourceRef
    RegisterTools --> GzipFile
    RegisterTools --> LongRunning
    RegisterTools --> ToggleLogging
    RegisterTools --> ToggleUpdates
    
    ConditionalRegistration --> GetRoots
    ConditionalRegistration --> TriggerSampling
    ConditionalRegistration --> TriggerElicit
    ConditionalRegistration --> TriggerUrlElicit
    ConditionalRegistration --> SimulateResearch
    ConditionalRegistration --> SamplingAsync
    ConditionalRegistration --> ElicitAsync
```

Sources: [src/everything/tools/index.ts:26-55]()

## Complete Tools Reference

| Tool Name | Input Schema | Purpose | File Location |
|-----------|-------------|---------|---------------|
| `echo` | `message: string` | Basic echo demonstration with Zod validation | [src/everything/tools/echo.ts:11-22]() |
| `get-sum` | `a: number, b: number` | Calculates sum of two numbers | [src/everything/tools/get-sum.ts:12-23]() |
| `get-env` | None | Returns all process environment variables as JSON | [src/everything/tools/get-env.ts:5-17]() |
| `get-tiny-image` | None | Returns tiny PNG MCP logo as `image` content | [src/everything/tools/get-tiny-image.ts:9-20]() |
| `get-annotated-message` | `messageType: "error"\|"success"\|"debug", includeImage?: boolean` | Demonstrates annotated content with priority/audience | [src/everything/tools/get-annotated-message.ts:18-30]() |
| `get-structured-content` | `location: "New York"\|"Chicago"\|"Los Angeles"` | Demonstrates `structuredContent` with `outputSchema` | [src/everything/tools/get-structured-content.ts:23-36]() |
| `get-resource-links` | `count: number (1-10)` | Returns multiple `resource_link` items | [src/everything/tools/get-resource-links.ts:22-34]() |
| `get-resource-reference` | `resourceType: "Text"\|"Blob", resourceId: number` | Returns concrete `resource` content block | [src/everything/tools/get-resource-reference.ts:26-37]() |
| `gzip-file-as-resource` | `name: string, data: string (URL), outputType?: "resourceLink"\|"resource"` | Fetches, compresses, registers as session resource | [src/everything/tools/gzip-file-as-resource.ts:44-56]() |
| `toggle-simulated-logging` | None | Starts/stops random-level logging for session | [src/everything/tools/toggle-simulated-logging.ts:9-20]() |
| `toggle-subscriber-updates` | None | Starts/stops resource update notifications | [src/everything/tools/toggle-subscriber-updates.ts:9-20]() |
| `trigger-url-elicitation` | `errorPath: boolean, elicitationId: string` | Tests URL-mode elicitation and error handling | [src/everything/tools/trigger-url-elicitation.ts:13-21]() |
| `simulate-research-query` | `topic: string, ambiguous: boolean` | Demonstrates experimental Tasks API (SEP-1686) | [src/everything/tools/simulate-research-query.ts:13-21]() |

### Basic Demonstration Tools

**`echo`** - Validates input using `EchoSchema` [src/everything/tools/echo.ts:6-8]() and returns the message prefixed with "Echo: ". The tool is registered by `registerEchoTool` [src/everything/tools/echo.ts:33-40]().
Sources: [src/everything/tools/echo.ts:6-8](), [src/everything/tools/echo.ts:33-40]()

**`get-sum`** - Validates two numeric inputs `a` and `b` using `GetSumSchema` [src/everything/tools/get-sum.ts:6-9]() and returns their mathematical sum. The tool is registered by `registerGetSumTool` [src/everything/tools/get-sum.ts:38-51]().
Sources: [src/everything/tools/get-sum.ts:6-9](), [src/everything/tools/get-sum.ts:38-51]()

**`get-env`** - Retrieves `process.env` and returns it as a stringified JSON block. The tool is registered by `registerGetEnvTool` [src/everything/tools/get-env.ts:28-39]().
Sources: [src/everything/tools/get-env.ts:28-39]()

**`get-tiny-image`** - Returns a small PNG MCP logo as an `image` content block. The image data is stored in `MCP_TINY_IMAGE` [src/everything/tools/get-tiny-image.ts:5-6](). The tool is registered by `registerGetTinyImageTool` [src/everything/tools/get-tiny-image.ts:33-52]().
Sources: [src/everything/tools/get-tiny-image.ts:5-6](), [src/everything/tools/get-tiny-image.ts:33-52]()

### Content and Annotation Tools

**`get-annotated-message`** - Uses the `annotations` field in `ContentBlock` to provide metadata. For example, `error` types receive a priority of `1.0` and an audience of `["user", "assistant"]`. The tool is registered by `registerGetAnnotatedMessageTool` [src/everything/tools/get-annotated-message.ts:44-95]().
Sources: [src/everything/tools/get-annotated-message.ts:44-95]()

**`get-structured-content`** - Returns weather data for a selected city. It provides both a `content` array (for backward compatibility) and a `structuredContent` object that follows the `GetStructuredContentOutputSchema` [src/everything/tools/get-structured-content.ts:16-20](). The tool is registered by `registerGetStructuredContentTool` [src/everything/tools/get-structured-content.ts:52-92]().
Sources: [src/everything/tools/get-structured-content.ts:16-20](), [src/everything/tools/get-structured-content.ts:52-92]()

### Resource Interaction Tools

**`get-resource-reference`** - Fetches a specific resource by ID and type using templates from `src/everything/resources/templates.ts`, then returns a content block of type `resource`. The `resourceType` can be `RESOURCE_TYPE_TEXT` or `RESOURCE_TYPE_BLOB` [src/everything/resources/templates.ts:10-11](). The tool is registered by `registerGetResourceReferenceTool` [src/everything/tools/get-resource-reference.ts:55-104]().
Sources: [src/everything/tools/get-resource-reference.ts:10-11](), [src/everything/tools/get-resource-reference.ts:55-104]()

**`get-resource-links`** - Dynamically generates `resource_link` content blocks. It alternates between text and blob resource URIs based on whether the resource ID is even or odd, using `textResourceUri` [src/everything/resources/templates.ts:118-119]() and `blobResourceUri` [src/everything/resources/templates.ts:126-127](). The tool is registered by `registerGetResourceLinksTool` [src/everything/tools/get-resource-links.ts:47-86]().
Sources: [src/everything/resources/templates.ts:118-119](), [src/everything/resources/templates.ts:126-127](), [src/everything/tools/get-resource-links.ts:47-86]()

**`gzip-file-as-resource`** - A complex tool that fetches data from a URL, compresses it using Node.js `zlib.gzipSync` [src/everything/tools/gzip-file-as-resource.ts:92](), and then uses `registerSessionResource` [src/everything/tools/gzip-file-as-resource.ts:101-106]() to make the result available for the remainder of the session. It supports returning either a `resourceLink` or a full `resource` object. The tool is registered by `registerGZipFileAsResourceTool` [src/everything/tools/gzip-file-as-resource.ts:73-126]().
Sources: [src/everything/tools/gzip-file-as-resource.ts:92](), [src/everything/tools/gzip-file-as-resource.ts:101-106](), [src/everything/tools/gzip-file-as-resource.ts:73-126]()

## Conditional Tool Registration

The Everything Server registers specialized tools conditionally, typically based on client capabilities established during initialization.

```mermaid
graph LR
    subgraph "Capability Check"
        CapRoots["roots"]
        CapSampling["sampling"]
        CapElicitation["elicitation"]
        CapTasks["experimental tasks"]
    end

    subgraph "Registered Tool"
        ToolRoots["get-roots-list"]
        ToolSampling["trigger-sampling-request"]
        ToolElicitation["trigger-elicitation-request"]
        ToolResearch["simulate-research-query"]
        ToolAsyncSampling["trigger-sampling-request-async"]
    end

    CapRoots --> ToolRoots
    CapSampling --> ToolSampling
    CapElicitation --> ToolElicitation
    CapTasks --> ToolResearch
    CapTasks --> ToolAsyncSampling
```

This logic is implemented in `registerConditionalTools`, which handles tools for roots, sampling, elicitation, and experimental task-based research.
Sources: [src/everything/tools/index.ts:45-55]()

### Bidirectional Task Tools
The server supports tools that trigger tasks executed by the *client*.
- **`trigger-sampling-request-async`**: Sends a sampling request to the client with task metadata. The server then polls the client's `tasks/get` endpoint until completion.
- **`trigger-elicitation-request-async`**: Sends an elicitation request that the client handles as a background task, allowing for long-running user input collection.

Sources: [src/everything/tools/trigger-sampling-request-async.ts:40-51](), [src/everything/tools/trigger-elicitation-request-async.ts:40-55]()

## Prompts Reference

The Everything Server exposes several prompts to demonstrate interaction patterns:

| Prompt Name | Arguments | Purpose | File Location |
|-------------|-----------|---------|---------------|
| `simple-prompt` | None | Basic static prompt | [src/everything/prompts/simple.ts]() |
| `args-prompt` | `city, state` | Prompt with required and optional arguments | [src/everything/prompts/args.ts]() |
| `completable-prompt` | `department, name` | Demonstrates argument autocompletion | [src/everything/prompts/completions.ts]() |
| `resource-prompt` | `resourceType, resourceId` | Embeds dynamic resources in messages | [src/everything/prompts/resource.ts]() |

## Resources Architecture

The Everything Server provides a mix of static, dynamic, and session-scoped resources.

### Resource Templates

Dynamic resources are defined in `src/everything/resources/templates.ts`, which provides helpers for generating text and binary resources.

- **`textResource`**: Generates a plaintext resource object [src/everything/resources/templates.ts:86-92]().
- **`blobResource`**: Generates a binary blob resource object [src/everything/resources/templates.ts:101-111]().

These resources are registered with the server using `server.registerResource` [src/everything/resources/templates.ts:168-190]() and `server.registerResource` [src/everything/resources/templates.ts:192-206]().
Sources: [src/everything/resources/templates.ts:86-92](), [src/everything/resources/templates.ts:101-111](), [src/everything/resources/templates.ts:168-190](), [src/everything/resources/templates.ts:192-206]()

### Session-Scoped Resources

Session resources are ephemeral and registered during tool execution (e.g., by `gzip-file-as-resource`).

- **Registration**: `registerSessionResource` (from `src/everything/resources/session.ts`) adds the resource to the server and returns a `resourceLink`.
- **URI Pattern**: Generated via `getSessionResourceURI(name)` [src/everything/resources/session.ts:6-8]().
- **Storage**: Managed per-session to ensure isolation.

Sources: [src/everything/resources/session.ts:6-8](), [src/everything/tools/gzip-file-as-resource.ts:94-106]()

## Resource Subscriptions and Notifications

The server supports resource tracking and simulated updates to demonstrate the subscription model.

```mermaid
graph TD
    Client["Client Session"]
    SubMap["Subscription State"]
    UpdateSim["Simulation Loop<br/>resources/subscriptions.ts"]
    Notify["notifications/resources/updated"]

    Client -- "Call Tool" --> ToggleTool["toggle-subscriber-updates"]
    ToggleTool -- "sessionId" --> UpdateSim
    UpdateSim -- "If active" --> Notify
    Notify -- "Push" --> Client
```

- **`toggle-subscriber-updates`**: This tool enables a 5-second pace loop that sends `notifications/resources/updated` for any resources the client is currently subscribed to via `beginSimulatedResourceUpdates` [src/everything/tools/toggle-subscriber-updates.ts:53](). The tool is registered by `registerToggleSubscriberUpdatesTool` [src/everything/tools/toggle-subscriber-updates.ts:40-63]().
Sources: [src/everything/tools/toggle-subscriber-updates.ts:53](), [src/everything/tools/toggle-subscriber-updates.ts:40-63]()

- **`toggle-simulated-logging`**: Similarly, this tool toggles a loop that sends random-leveled logs to the client using `beginSimulatedLogging` [src/everything/tools/toggle-simulated-logging.ts:50](). The tool is registered by `registerToggleSimulatedLoggingTool` [src/everything/tools/toggle-simulated-logging.ts:37-60]().
Sources: [src/everything/tools/toggle-simulated-logging.ts:50](), [src/everything/tools/toggle-simulated-logging.ts:37-60]()

---

