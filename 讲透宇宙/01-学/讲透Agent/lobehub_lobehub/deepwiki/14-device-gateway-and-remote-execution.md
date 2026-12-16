<!-- source: DeepWiki mcp.deepwiki.com · repo lobehub/lobehub · page 14 Device Gateway and Remote Execution · fetched 2026-11-13 -->

# Device Gateway and Remote Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/cli/src/tools/__tests__/heteroTask.test.ts](apps/cli/src/tools/__tests__/heteroTask.test.ts)
- [apps/cli/src/tools/checkPlatformCapability.ts](apps/cli/src/tools/checkPlatformCapability.ts)
- [apps/cli/src/tools/getAgentProfile.ts](apps/cli/src/tools/getAgentProfile.ts)
- [apps/cli/src/tools/heteroTask.ts](apps/cli/src/tools/heteroTask.ts)
- [apps/cli/src/utils/BatchIngester.test.ts](apps/cli/src/utils/BatchIngester.test.ts)
- [apps/cli/src/utils/BatchIngester.ts](apps/cli/src/utils/BatchIngester.ts)
- [apps/cli/src/utils/CoalescingBatchIngester.test.ts](apps/cli/src/utils/CoalescingBatchIngester.test.ts)
- [apps/cli/src/utils/CoalescingBatchIngester.ts](apps/cli/src/utils/CoalescingBatchIngester.ts)
- [apps/desktop/src/main/controllers/GatewayConnectionCtr.ts](apps/desktop/src/main/controllers/GatewayConnectionCtr.ts)
- [apps/desktop/src/main/controllers/GitCtr.ts](apps/desktop/src/main/controllers/GitCtr.ts)
- [apps/desktop/src/main/controllers/WorkspaceCtr.ts](apps/desktop/src/main/controllers/WorkspaceCtr.ts)
- [apps/desktop/src/main/controllers/__tests__/GatewayConnectionCtr.test.ts](apps/desktop/src/main/controllers/__tests__/GatewayConnectionCtr.test.ts)
- [apps/desktop/src/main/controllers/__tests__/WorkspaceCtr.test.ts](apps/desktop/src/main/controllers/__tests__/WorkspaceCtr.test.ts)
- [apps/desktop/src/main/services/gatewayConnectionSrv.ts](apps/desktop/src/main/services/gatewayConnectionSrv.ts)
- [apps/server/src/services/aiAgent/__tests__/execAgent.heteroFiles.test.ts](apps/server/src/services/aiAgent/__tests__/execAgent.heteroFiles.test.ts)
- [apps/server/src/services/aiAgent/index.ts](apps/server/src/services/aiAgent/index.ts)
- [apps/server/src/services/deviceGateway/index.ts](apps/server/src/services/deviceGateway/index.ts)
- [apps/server/src/services/heterogeneousAgent/HeterogeneousPersistenceHandler/index.publishData.test.ts](apps/server/src/services/heterogeneousAgent/HeterogeneousPersistenceHandler/index.publishData.test.ts)
- [apps/server/src/services/heterogeneousAgent/HeterogeneousPersistenceHandler/types.ts](apps/server/src/services/heterogeneousAgent/HeterogeneousPersistenceHandler/types.ts)
- [apps/server/src/services/heterogeneousAgent/__tests__/index.test.ts](apps/server/src/services/heterogeneousAgent/__tests__/index.test.ts)
- [apps/server/src/services/heterogeneousAgent/__tests__/ingestStepIdentity.test.ts](apps/server/src/services/heterogeneousAgent/__tests__/ingestStepIdentity.test.ts)
- [apps/server/src/services/heterogeneousAgent/index.ts](apps/server/src/services/heterogeneousAgent/index.ts)
- [packages/agent-gateway-client/src/client.test.ts](packages/agent-gateway-client/src/client.test.ts)
- [packages/agent-gateway-client/src/client.ts](packages/agent-gateway-client/src/client.ts)
- [packages/agent-gateway-client/src/index.ts](packages/agent-gateway-client/src/index.ts)
- [packages/agent-gateway-client/src/mux/GatewayMuxClient.test.ts](packages/agent-gateway-client/src/mux/GatewayMuxClient.test.ts)
- [packages/agent-gateway-client/src/mux/GatewayMuxClient.ts](packages/agent-gateway-client/src/mux/GatewayMuxClient.ts)
- [packages/agent-gateway-client/src/mux/createOperationClient.test.ts](packages/agent-gateway-client/src/mux/createOperationClient.test.ts)
- [packages/agent-gateway-client/src/mux/createOperationClient.ts](packages/agent-gateway-client/src/mux/createOperationClient.ts)
- [packages/agent-gateway-client/src/mux/types.ts](packages/agent-gateway-client/src/mux/types.ts)
- [packages/agent-gateway-client/src/types.ts](packages/agent-gateway-client/src/types.ts)
- [packages/device-control/src/__tests__/dispatch.test.ts](packages/device-control/src/__tests__/dispatch.test.ts)
- [packages/device-control/src/dispatch.ts](packages/device-control/src/dispatch.ts)
- [packages/device-control/src/index.ts](packages/device-control/src/index.ts)
- [packages/device-control/src/types.ts](packages/device-control/src/types.ts)
- [packages/device-control/src/workspace.ts](packages/device-control/src/workspace.ts)
- [packages/device-gateway-client/src/client.test.ts](packages/device-gateway-client/src/client.test.ts)
- [packages/device-gateway-client/src/client.ts](packages/device-gateway-client/src/client.ts)
- [packages/device-gateway-client/src/deviceTransportError.test.ts](packages/device-gateway-client/src/deviceTransportError.test.ts)
- [packages/device-gateway-client/src/deviceTransportError.ts](packages/device-gateway-client/src/deviceTransportError.ts)
- [packages/device-gateway-client/src/http.test.ts](packages/device-gateway-client/src/http.test.ts)
- [packages/device-gateway-client/src/http.ts](packages/device-gateway-client/src/http.ts)
- [packages/device-gateway-client/src/index.ts](packages/device-gateway-client/src/index.ts)
- [packages/device-gateway-client/src/tunnel.test.ts](packages/device-gateway-client/src/tunnel.test.ts)
- [packages/device-gateway-client/src/tunnel.ts](packages/device-gateway-client/src/tunnel.ts)
- [packages/device-gateway-client/src/types.ts](packages/device-gateway-client/src/types.ts)
- [packages/device-gateway-client/src/wsTunnel.test.ts](packages/device-gateway-client/src/wsTunnel.test.ts)
- [packages/device-gateway-client/src/wsTunnel.ts](packages/device-gateway-client/src/wsTunnel.ts)
- [packages/electron-client-ipc/src/types/git.ts](packages/electron-client-ipc/src/types/git.ts)
- [packages/local-file-shell/src/git/__tests__/info.test.ts](packages/local-file-shell/src/git/__tests__/info.test.ts)
- [packages/local-file-shell/src/git/__tests__/upstream.test.ts](packages/local-file-shell/src/git/__tests__/upstream.test.ts)
- [packages/local-file-shell/src/git/index.ts](packages/local-file-shell/src/git/index.ts)
- [packages/local-file-shell/src/git/info.ts](packages/local-file-shell/src/git/info.ts)
- [packages/local-file-shell/src/git/types.ts](packages/local-file-shell/src/git/types.ts)
- [packages/local-file-shell/src/git/upstream.ts](packages/local-file-shell/src/git/upstream.ts)
- [packages/local-file-shell/src/git/worktrees.ts](packages/local-file-shell/src/git/worktrees.ts)
- [packages/types/src/agentExecution/index.ts](packages/types/src/agentExecution/index.ts)
- [packages/types/src/device.ts](packages/types/src/device.ts)
- [src/services/aiAgent.ts](src/services/aiAgent.ts)
- [src/services/electron/git.ts](src/services/electron/git.ts)
- [src/services/git.ts](src/services/git.ts)
- [src/services/llmRelay/channelSubscription.test.ts](src/services/llmRelay/channelSubscription.test.ts)
- [src/services/llmRelay/channelSubscription.ts](src/services/llmRelay/channelSubscription.ts)
- [src/services/llmRelay/executor.test.ts](src/services/llmRelay/executor.test.ts)
- [src/services/llmRelay/executor.ts](src/services/llmRelay/executor.ts)
- [src/services/llmRelay/index.test.ts](src/services/llmRelay/index.test.ts)
- [src/services/llmRelay/index.ts](src/services/llmRelay/index.ts)
- [src/services/llmRelay/oneShot.test.ts](src/services/llmRelay/oneShot.test.ts)
- [src/services/llmRelay/oneShot.ts](src/services/llmRelay/oneShot.ts)
- [src/store/chat/slices/agentRun/actions/__tests__/conversationLifecycle.test.ts](src/store/chat/slices/agentRun/actions/__tests__/conversationLifecycle.test.ts)
- [src/store/chat/slices/agentRun/actions/__tests__/gateway.mux.test.ts](src/store/chat/slices/agentRun/actions/__tests__/gateway.mux.test.ts)
- [src/store/chat/slices/agentRun/actions/__tests__/gateway.test.ts](src/store/chat/slices/agentRun/actions/__tests__/gateway.test.ts)
- [src/store/chat/slices/agentRun/actions/lifecycle/snapshotWorkingDirGit.ts](src/store/chat/slices/agentRun/actions/lifecycle/snapshotWorkingDirGit.ts)
- [src/store/chat/slices/agentRun/actions/transports/gateway/gateway.ts](src/store/chat/slices/agentRun/actions/transports/gateway/gateway.ts)
- [src/store/chat/slices/agentRun/actions/transports/gateway/gatewayEventHandler.streaming.test.ts](src/store/chat/slices/agentRun/actions/transports/gateway/gatewayEventHandler.streaming.test.ts)
- [src/store/chat/slices/agentRun/actions/transports/gateway/gatewayEventHandler.test.ts](src/store/chat/slices/agentRun/actions/transports/gateway/gatewayEventHandler.test.ts)
- [src/store/chat/slices/agentRun/actions/transports/gateway/gatewayEventHandler.ts](src/store/chat/slices/agentRun/actions/transports/gateway/gatewayEventHandler.ts)
- [src/store/chat/slices/agentRun/actions/transports/gateway/muxRegistry.ts](src/store/chat/slices/agentRun/actions/transports/gateway/muxRegistry.ts)
- [src/store/chat/utils/topicWorkingDirGit.ts](src/store/chat/utils/topicWorkingDirGit.ts)
- [src/store/device/gitHooks.ts](src/store/device/gitHooks.ts)

</details>



The Device Gateway system in LobeHub enables agents to execute tasks on remote, enrolled devices, extending the capabilities of the AI beyond the cloud environment. This system facilitates seamless interaction between the LobeHub platform and various device types, including desktop applications and command-line interface (CLI) tools. It encompasses the connection protocol, device registration, and mechanisms by which agents dispatch work to remote hardware.

The core concept is to allow LobeHub agents to leverage the local resources and capabilities of a user's machines. This enables scenarios such as accessing local files, running shell commands, and interacting with local applications or services, all within a secure and managed environment.

---

## Device Gateway Architecture Overview

The device gateway system comprises several key components:

- **Device Gateway Service**: A cloud-hosted service acting as a central hub for device connections, managing message routing between the cloud and devices.

- **Device Clients**: The applications running on user devices, such as the LobeHub Desktop app or the `lh connect` CLI, which establish and maintain WebSocket connections to the Device Gateway.

- **Agent Runtime**: Orchestrates agent execution workflows, dispatching tasks to remote devices when applicable.

- **Tool Call Handlers**: Device-side implementations that execute specific commands or operations requested by the agent, such as file system operations or shell commands.

This architecture enables flexible extension of AI agent capabilities by tapping into device-local resources and computation.

```mermaid
graph TD
    subgraph "LobeHub Cloud"
        AgentRuntime[AgentRuntime]
        GatewayService[DeviceGatewayService]
        GatewayHttpClient[DeviceGatewayHttpClient]
        AgentRuntime --> GatewayService
        GatewayService -- WebSocket --> GatewayClient[DeviceGatewayClient]
        GatewayService -- HTTP/S --> GatewayHttpClient
    end

    subgraph "User Device (Desktop / CLI)"
        DeviceGatewayClient[DeviceGatewayClient]
        ToolCallHandlers[Tool Call Handlers]
        AgentRunHandler[AgentRunHandler]
        MCPCallHandler[MCP Call Handler]
        DeviceGatewayClient --> ToolCallHandlers
        DeviceGatewayClient --> AgentRunHandler
        DeviceGatewayClient --> MCPCallHandler
    end

    subgraph "LobeHub Frontend"
        AgentExecutionUI[AgentExecutionUI]
        AgentExecutionUI --> AgentRuntime
        AgentExecutionUI --> GatewayHttpClient
    end
```

**Title: High-Level Device Gateway Architecture**

Sources:  
- [apps/desktop/src/main/controllers/GatewayConnectionCtr.ts:135-148]()  
- [packages/device-gateway-client/src/http.ts:104-113]()  
- [apps/server/src/services/deviceGateway/index.ts:48-52]()

---

## Gateway Connection and WebSocket Protocol

Device connections to the LobeHub cloud gateway rely on persistent WebSocket communications. These allow real-time task dispatch and results streaming between the cloud and devices.

- The `GatewayConnectionCtr` class in the desktop main process manages IPC for the connection and delegates to the `GatewayConnectionService`, which handles connecting, disconnecting, authentication, and message lifecycle [apps/desktop/src/main/controllers/GatewayConnectionCtr.ts:135-148]().
- The `GatewayClient` component in the `device-gateway-client` package implements the low-level WebSocket client protocol, including authentication messages, heartbeat messages to keep connections alive, and tunneling messages such as tool calls and agent run requests.
- Authentication uses JWT or service tokens, with automatic token refresh and reconnect behavior to maintain a stable connection.
- Tool call requests, agent run requests, system info requests, and RPC messages are delivered over this protocol with specific typed messages, enabling flexible command and control.

For details, see the child page [Gateway Connection and WebSocket Protocol](#14.1).

```mermaid
graph TD
    subgraph "Desktop Main Process"
        GatewayCtr[GatewayConnectionCtr]
        GatewaySvc[GatewayConnectionService]
        GatewayCtr --> GatewaySvc
    end

    subgraph "Device Gateway Client"
        GatewayClient[GatewayClient (device-gateway-client)]
        GatewaySvc -- "Manages WS connection" --> GatewayClient
    end

    subgraph "LobeHub CLI"
        CLIConnect["lh connect CLI"]
        CLIConnect --> CLIClient[GatewayClient]
    end

    subgraph "LobeHub Cloud"
        DeviceGatewayService[Device Gateway Service]
        DeviceGatewayService <-- WebSocket --> GatewayClient
        DeviceGatewayService <-- WebSocket --> CLIClient
    end

    GatewaySvc -- "Handles Tool Calls" --> LocalFileCtr[LocalFileCtr]
    GatewaySvc -- "Handles Tool Calls" --> ShellCommandCtr[ShellCommandCtr]
    GatewaySvc -- "Handles MCP Calls" --> McpCtr[McpCtr]
    GatewaySvc -- "Handles Agent Runs" --> HeterogeneousAgentCtr[HeterogeneousAgentCtr]
```

**Title: Gateway Connection Flow**

Sources:  
- [apps/desktop/src/main/controllers/GatewayConnectionCtr.ts:135-148]()  
- [packages/device-gateway-client/src/http.ts:104-113]()

---

## Device Registration and Management

Before remote execution on a device can occur, the device must be securely registered ("enrolled") with the LobeHub platform:

- **Device Enrollment** occurs primarily via the `lh connect` CLI command, which establishes a secure WebSocket connection and authenticates the device.
- The device identity is deterministically derived or generated and is used to uniquely identify physical devices via the `device-identity` package [apps/desktop/src/main/controllers/__tests__/GatewayConnectionCtr.test.ts:6-6]().
- On the server side, the `DeviceGatewayService` manages device registration, listing, and revocation, interacting with database models and managing workspace-scoped device pools [apps/server/src/services/deviceGateway/index.ts:48-52]().
- The LobeHub UI displays registered devices to users via the device listing and revocation interface, and also provides device selection controls for targeting remote agent execution.
- Devices may be personal or shared within a workspace; permissions and visibility reflect these scopes.

For details, see the child page [Device Registration and Management](#14.2).

```mermaid
graph TD
    subgraph "User Device"
        CLIConnect[CLI: `lh connect`]
        DeviceIdentity[Device Identity Package]
        GatewayClient[GatewayClient (device-gateway-client)]
        CLIConnect --> DeviceIdentity
        DeviceIdentity --> GatewayClient
        GatewayClient --> DeviceGatewayService
    end

    subgraph "LobeHub Cloud"
        DeviceGatewayService[DeviceGatewayService]
        DeviceDB[devices table]
        DeviceGatewayService --> DeviceDB
        DeviceRouter[deviceRouter]
        DeviceRouter --> DeviceGatewayService
    end

    subgraph "LobeHub Frontend"
        DeviceListUI[Device Listing and Revocation UI]
        AgentExecutionUI[Agent Execution Target Selection UI]
        DeviceListUI --> DeviceRouter
        AgentExecutionUI --> DeviceRouter
    end
```

**Title: Device Registration and Management Flow**

Sources:  
- [apps/desktop/src/main/controllers/__tests__/GatewayConnectionCtr.test.ts:6-6]()  
- [apps/server/src/services/deviceGateway/index.ts:48-52]()

---

## Remote Agent Execution

Once devices are connected and registered, LobeHub agents can dispatch different types of work to them:

- **Tool Calls**: Agent-initiated requests to invoke specific tools (e.g., `local_file_system`, `shell_command`) on the device. These are routed by the `GatewayConnectionCtr` and related services to device-side handlers like `LocalFileCtr` or `ShellCommandCtr` [apps/desktop/src/main/controllers/GatewayConnectionCtr.ts:42-49]().
- **MCP Plugin Calls**: Support for tunneling Model Context Protocol (MCP) calls through the gateway to a device's local MCP client. Managed by `McpCtr` to allow execution of stdio or HTTP-based MCP plugins on the device [apps/desktop/src/main/controllers/GatewayConnectionCtr.ts:47-47]().
- **Heterogeneous Agent Runs**: Execution of complex localized agent workflows through processes spawned on the device (e.g., via `lh hetero exec`). The `HeterogeneousAgentCtr` oversees spawning, communication, and lifecycle management of these heterogeneous agents [apps/desktop/src/main/controllers/GatewayConnectionCtr.ts:44-44]().
- **AUV (Autonomous Universal Vision) Commands**: The `AuvService` handles requests for computer vision tasks, such as `click` or `type`, by interacting with the `computer-use` package [apps/desktop/src/main/controllers/GatewayConnectionCtr.ts:32-32](). These commands are dispatched via the device gateway to the desktop application for execution.

Communication for all these executions utilizes the WebSocket protocol managed by the `device-gateway-client`, with structured messages for requests and responses ensuring synchronized agent workflows.

```mermaid
graph TD
    subgraph "LobeHub Cloud"
        AgentRuntime[AgentRuntime]
        DeviceGatewayService[DeviceGatewayService]
        AgentRuntime --> DeviceGatewayService
        DeviceGatewayService -- "ToolCallRequestMessage" --> GatewayClient[DeviceGatewayClient]
        DeviceGatewayService -- "AgentRunRequestMessage" --> GatewayClient
        DeviceGatewayService -- "RpcRequestMessage" --> GatewayClient
    end

    subgraph "User Device (Desktop App)"
        GatewayClient --> GatewayConnectionService
        GatewayConnectionService --> LocalFileCtr
        GatewayConnectionService --> ShellCommandCtr
        GatewayConnectionService --> McpCtr
        GatewayConnectionService --> HeterogeneousAgentCtr
        GatewayConnectionService --> AuvService[AuvService]
        
        LocalFileCtr --> LocalFileSystem["Local Filesystem"]
        ShellCommandCtr --> LocalShell["Local Shell"]
        McpCtr --> LocalMCPPlugin["Local MCP Plugin"]
        HeterogeneousAgentCtr --> HeteroAgentProcess["Heterogeneous Agent Process (`lh hetero exec`)"]
        AuvService --> ComputerUse["@lobechat/device-control/computer-use"]

        LocalFileCtr -- "ToolCallResponseMessage" --> GatewayClient
        ShellCommandCtr -- "ToolCallResponseMessage" --> GatewayClient
        McpCtr -- "ToolCallResponseMessage" --> GatewayClient
        HeterogeneousAgentCtr -- "AgentRunAck" --> GatewayClient
        HeterogeneousAgentCtr -- "Stream Events" --> GatewayClient
        AuvService -- "ToolCallResponseMessage" --> GatewayClient
    end
```

**Title: Remote Agent Execution Flow**

Sources:  
- [apps/desktop/src/main/controllers/GatewayConnectionCtr.ts:32-49]()  
- [apps/server/src/services/deviceGateway/index.ts:48-52]()

---

# Summary

The Device Gateway and Remote Execution system in LobeHub enables fluid, secure, and extensible remote agent computation by securely registering user devices, maintaining persistent WebSocket connections via the gateway, and dispatching diverse tasks from the cloud to the user’s hardware. It bridges natural language agent intents with concrete device-side execution capabilities, allowing the AI to operate effectively across hybrid local/cloud environments.

For detailed implementation and API documentation, consult the child pages:

- [Gateway Connection and WebSocket Protocol](#14.1)  
- [Device Registration and Management](#14.2)

---

# References

- `GatewayConnectionCtr` manages the desktop IPC interface and delegates connection tasks [apps/desktop/src/main/controllers/GatewayConnectionCtr.ts:135-148]()
- `DeviceGateway` handles device presence reads and routes device RPCs [apps/server/src/services/deviceGateway/index.ts:48-52]()
- `GatewayHttpClient` handles HTTP calls from the cloud to the gateway [packages/device-gateway-client/src/http.ts:104-113]()

---

This page provides a high-level overview; please refer to the child pages for deep technical details on connection protocols, device lifecycle, and remote execution internals.

---

