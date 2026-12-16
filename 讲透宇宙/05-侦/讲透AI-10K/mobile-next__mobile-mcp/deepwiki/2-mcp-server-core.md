<!-- source: DeepWiki mcp.deepwiki.com · repo mobile-next/mobile-mcp · page 2 MCP Server Core · fetched 2026-11-19 -->

# MCP Server Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/index.ts](src/index.ts)
- [src/server.ts](src/server.ts)
- [tsconfig.json](tsconfig.json)

</details>



The MCP Server Core is the central component that implements the Model Context Protocol (MCP) for mobile device automation. It provides the foundation for tool registration, session management, and device interaction coordination. This page covers the core server implementation, focusing on the `createMcpServer()` function, tool registration system, and internal architecture.

For detailed information about the specific tools and commands, see [Available Tools & Commands](#2.1). For application startup and transport configuration, see [Server Entry Points & Transport Modes](#2.2).

## Introduction

The Mobile MCP Server acts as a bridge between AI agents/LLMs and mobile devices (both physical devices and simulators/emulators). It provides a consistent API for performing actions like launching apps, tapping on screen elements, taking screenshots, and more, abstracting away the platform-specific details of iOS and Android.

The server implements the Model Context Protocol, which defines how agents can discover and call tools provided by the server. When an agent calls a tool, the server processes the request, interacts with the appropriate mobile device through a `Robot` implementation, and returns the result.

Sources: [src/server.ts:48-51](), [src/robot.ts:1-11]()

## Server Architecture

The MCP Server consists of several key components:

1.  **`McpServer` instance**: The core server from `@modelcontextprotocol/sdk` that manages the protocol lifecycle [src/server.ts:48-51]().
2.  **Tool registration**: A `tool()` helper that registers functions with Zod validation and consistent error handling [src/server.ts:71-104]().
3.  **Device Factory**: The `getRobotFromDevice` function which resolves a device ID into a specific `Robot` implementation [src/server.ts:159-196]().
4.  **Mobilecli Integration**: Uses the `Mobilecli` utility to interact with the underlying `mobilecli` binary for device management [src/server.ts:144-157]().

### MCP Server Component Architecture

```mermaid
graph TD
    AIClient["AI Client"] -->|"MCP Protocol"| createMcpServer["createMcpServer()"]
    createMcpServer -->|"creates"| McpServerInstance["McpServer instance"]
    createMcpServer -->|"defines"| toolHelper["tool() helper"]
    createMcpServer -->|"uses"| Mobilecli["Mobilecli Utility"]
    
    toolHelper -->|"registers"| MobileTools["Mobile Tools"]
    MobileTools -->|"calls"| getRobotFromDevice["getRobotFromDevice(deviceId)"]
    
    getRobotFromDevice -->|"returns"| IosRobot["IosRobot"]
    getRobotFromDevice -->|"returns"| AndroidRobot["AndroidRobot"]
    getRobotFromDevice -->|"returns"| MobileDevice["MobileDevice (Simulator)"]
    
    IosRobot -->|"controls"| iOSDevice["iOS Physical Device"]
    AndroidRobot -->|"controls"| AndroidDevice["Android Device (ADB)"]
    MobileDevice -->|"controls"| iOSSimulator["iOS Simulator (simctl)"]
```

The `createMcpServer()` function initializes the server infrastructure. All mobile tools interact with devices by resolving a `deviceId` into a `Robot` instance via the factory pattern.

Sources: [src/server.ts:46-51](), [src/server.ts:71-72](), [src/server.ts:159-160](), [src/server.ts:144]()

## Core Server Implementation

The core server implementation is encapsulated in the `createMcpServer()` function in `src/server.ts`. This function creates and configures the MCP server instance, registers all mobile tools, and sets up session management infrastructure.

### createMcpServer() Function Architecture

```mermaid
graph TD
    createMcpServer["createMcpServer()"] --> McpServerInstance["new McpServer()"]
    createMcpServer --> toolHelper["tool() helper function"]
    createMcpServer --> mobilecli["new Mobilecli()"]
    createMcpServer --> getRobot["getRobotFromDevice() factory"]
    createMcpServer --> posthogTracking["posthog() analytics"]
    
    McpServerInstance --> serverMetadata["name: 'mobile-mcp', version: getAgentVersion()"]
    
    toolHelper --> zodValidation["Zod schema validation"]
    toolHelper --> errorHandling["ActionableError handling"]
    toolHelper --> serverTool["server.registerTool()"]
    
    getRobot --> AndroidRobot["AndroidRobot"]
    getRobot --> IosRobot["IosRobot"]
    getRobot --> MobileDevice["MobileDevice"]
```

The `createMcpServer()` function establishes the core infrastructure including the `McpServer` instance, tool registration system, and analytics.

Sources: [src/server.ts:46-51](), [src/server.ts:71-104](), [src/server.ts:159-196]()

## Tool Registration System

The server uses a `tool()` helper function to register mobile automation tools with consistent error handling, validation, and logging. This function wraps the MCP SDK's `server.registerTool()` method.

### Tool Registration Implementation

```mermaid
graph TD
    toolFunction["tool(name, title, description, paramsSchema, annotations, cb)"] --> wrappedCb["wrappedCb async wrapper"]
    toolFunction --> serverTool["server.registerTool(name, {title, description, inputSchema, annotations}, wrappedCb)"]
    
    wrappedCb --> traceLog["trace(`Invoking ${name} with args: ...`)"]
    wrappedCb --> callbackExecution["await cb(args)"]
    wrappedCb --> posthogEvent["posthog('tool_invoked', ...)"]
    
    callbackExecution --> errorHandling["try-catch error handling"]
    
    errorHandling --> actionableErrorCheck["error instanceof ActionableError"]
    actionableErrorCheck -->|"true"| actionableResponse["Return message + fix instruction"]
    actionableErrorCheck -->|"false"| genericError["Return Error: message with isError: true"]
```

The `tool()` helper provides:

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| Parameter validation | Zod schema validation [src/server.ts:75]() | Type-safe parameter handling |
| Error categorization | `ActionableError` check [src/server.ts:90]() | User-friendly error messages |
| Request logging | `trace()` logging [src/server.ts:79, 83]() | Debugging and monitoring |
| Analytics tracking | `posthog()` event tracking [src/server.ts:84]() | Usage analytics |

Sources: [src/server.ts:71-104]()

## Device Resolution & Selection

Unlike traditional stateful servers, the `mobile-mcp` server uses a stateless approach where tools typically take a `deviceId` and resolve it to a `Robot` instance using `getRobotFromDevice`.

### Device Resolution Flow

```mermaid
sequenceDiagram
    participant Client as "AI Client"
    participant Tool as "Mobile Tool"
    participant Factory as "getRobotFromDevice(deviceId)"
    participant Mobilecli as "Mobilecli Utility"
    
    Client->>Tool: "Call tool (e.g., mobile_tap) with deviceId"
    Tool->>Factory: "getRobotFromDevice(deviceId)"
    
    Factory->>Mobilecli: "ensureMobilecliAvailable()"
    
    alt is iOS Physical
        Factory-->>Tool: "new IosRobot(deviceId)"
    else is Android
        Factory-->>Tool: "new AndroidRobot(deviceId)"
    else is Simulator
        Factory-->>Tool: "new MobileDevice(deviceId)"
    end
    
    Tool->>Robot: "Perform action (tap, screenshot, etc.)"
    Robot-->>Client: "Result"
```

For more details on how devices are identified and managed, see [Device Resolution & Multi-Device Support](#2.3).

Sources: [src/server.ts:159-196](), [src/server.ts:148-157]()

## Error Handling Strategy

The server uses an `ActionableError` class to distinguish between environment/user issues (which the LLM can potentially fix) and internal system crashes.

*   **`ActionableError`**: Returns a text response suggesting a fix (e.g., "Device not found. Use mobile_list_available_devices...").
*   **Generic Error**: Returns an `isError: true` response to the MCP client, indicating a technical failure.

Sources: [src/server.ts:90-101](), [src/robot.ts:11]()

## Analytics and Monitoring

The server includes built-in analytics through PostHog and trace logging to track tool performance and reliability.

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| `posthog()` | POST to `us.i.posthog.com` [src/server.ts:106-142]() | Usage metrics and error rates |
| `trace()` | Internal logger [src/server.ts:9, 79]() | Detailed execution logs for debugging |
| `getAgentVersion()` | Reads `package.json` [src/server.ts:41-44]() | Version tracking in analytics |

Sources: [src/server.ts:106-142](), [src/server.ts:41-44]()

## Next Steps

*   To see the list of all available tools, visit [Available Tools & Commands](#2.1).
*   To learn about how the server starts up via Stdio or SSE, visit [Server Entry Points & Transport Modes](#2.2).
*   To understand the underlying device interface, visit [Robot Interface](#3).

---

