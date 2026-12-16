<!-- source: DeepWiki mcp.deepwiki.com · repo rivet-dev/agentos · page 5 Host Tools & Toolkits · fetched 2026-11-16 -->

# Host Tools & Toolkits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [justfile](justfile)
- [packages/agentos/src/actor.ts](packages/agentos/src/actor.ts)
- [packages/agentos/src/index.ts](packages/agentos/src/index.ts)
- [packages/agentos/src/inspector-tabs/lib/source.ts](packages/agentos/src/inspector-tabs/lib/source.ts)
- [packages/agentos/src/inspector-tabs/lib/types.ts](packages/agentos/src/inspector-tabs/lib/types.ts)
- [packages/agentos/src/inspector-tabs/main.tsx](packages/agentos/src/inspector-tabs/main.tsx)
- [packages/agentos/src/inspector-tabs/styles.css](packages/agentos/src/inspector-tabs/styles.css)
- [packages/agentos/src/inspector-tabs/tabs/processes.tsx](packages/agentos/src/inspector-tabs/tabs/processes.tsx)
- [packages/agentos/src/inspector-tabs/vm-status-badges.tsx](packages/agentos/src/inspector-tabs/vm-status-badges.tsx)
- [packages/agentos/src/types.ts](packages/agentos/src/types.ts)
- [packages/agentos/tests/actor.test.ts](packages/agentos/tests/actor.test.ts)
- [packages/core/src/agent-os.ts](packages/core/src/agent-os.ts)
- [packages/core/src/runtime-compat.ts](packages/core/src/runtime-compat.ts)
- [packages/core/src/runtime.ts](packages/core/src/runtime.ts)
- [packages/core/src/sidecar/rpc-client.ts](packages/core/src/sidecar/rpc-client.ts)
- [website/src/content/docs/docs/architecture/agent-sdk-snapshots.mdx](website/src/content/docs/docs/architecture/agent-sdk-snapshots.mdx)
- [website/src/content/docs/docs/architecture/agent-sessions.mdx](website/src/content/docs/docs/architecture/agent-sessions.mdx)
- [website/src/content/docs/docs/architecture/filesystem.mdx](website/src/content/docs/docs/architecture/filesystem.mdx)
- [website/src/content/docs/docs/bindings.mdx](website/src/content/docs/docs/bindings.mdx)
- [website/src/content/docs/docs/workflows.mdx](website/src/content/docs/docs/workflows.mdx)

</details>



Host Tools allow the agentOS VM to expose host-side JavaScript/TypeScript functions to the guest environment as executable CLI commands. This mechanism enables agents to perform high-privileged or complex operations (like database queries, API calls, or specialized calculations) that are executed safely on the host while appearing as standard POSIX tools inside the sandbox.

### Conceptual Overview

The system bridges the gap between the host's "Code Space" and the guest's "Command Space" using three primary abstractions:
1.  **`HostTool`**: An individual function with a Zod-validated input schema and an execution handler [packages/core/src/bindings.ts:5-15]().
2.  **`ToolKit`**: A logical grouping of `HostTool`s, identified by a unique name [packages/core/src/bindings.ts:17-22]().
3.  **Tool Shims**: Automatically generated executable scripts placed in the guest's `/usr/local/bin` that proxy calls back to the host via the sidecar [packages/core/src/agent-os.ts:2421-2450]().

#### Data Flow: Natural Language to Tool Execution

The following diagram illustrates how an agent's intent (Natural Language) translates into a validated function call on the host.

**Tool Execution Lifecycle**
```mermaid
graph TD
    subgraph "Guest VM (Userland)"
        [AgentIntent] -- "Executes" --> [Shim]
        [Shim] -- "POST /call" --> [ToolsPort]
    end

    subgraph "Sidecar / Host Boundary"
        [ToolsPort] -- "JSON-RPC Frame" --> [HandleHostCallback]
        [HandleHostCallback] -- "Validates Schema" --> [ZodValidation]
    end

    subgraph "Host Runtime (TypeScript Core)"
        [ZodValidation] -- "Success" --> [HostTool_execute]
        [HostTool_execute] -- "Return Value" --> [JsonResponse]
    end

    [JsonResponse] -- "Stdout" --> [Shim]
    [Shim] -- "Process Exit" --> [AgentIntent]

    style [Shim] stroke-dasharray: 5 5
    [Shim] [("/usr/local/bin/agentos-math")]
    [HandleHostCallback] ["AgentOs.handleHostCallback()"]
    [ZodValidation] ["zodToJsonSchema()"]
    [ToolsPort] ["AGENTOS_TOOLS_PORT"]
```
Sources: [packages/core/src/agent-os.ts:2421-2450](), [packages/core/src/bindings-zod.ts:1-10](), [packages/core/src/agent-os.ts:3486-3500]()

---

### Defining Toolkits and Tools

Toolkits are defined using the `toolKit` and `hostTool` factory functions. Every tool must define an `inputSchema` using **Zod**, which agentOS uses to automatically generate JSON schemas for the agent and to validate inputs before they reach the host's `execute` function [packages/core/src/bindings.ts:5-22]().

| Entity | Role | Key Properties |
| :--- | :--- | :--- |
| `HostTool` | Atomic operation | `inputSchema`, `execute`, `description` |
| `ToolKit` | Namespace | `name`, `tools` (Record of HostTools) |
| `AgentOs` | Host Orchestrator | `toolKits` array in `CreateVmConfig` |

**Example Definition**
```typescript
const mathToolKit = toolKit({
    name: "math",
    tools: {
        add: hostTool({
            description: "Add two numbers",
            inputSchema: z.object({ a: z.number(), b: z.number() }),
            execute: ({ a, b }) => ({ sum: a + b }),
        }),
    },
});
```
Sources: [packages/core/src/bindings.ts:5-22](), [packages/core/src/bindings-zod.ts:1-10]()

---

### Implementation & Data Flow

When a VM is created with toolkits, agentOS performs several bootstrap steps:
1.  **Validation**: It ensures no toolkit name conflicts exist and validates Zod bindings [packages/core/src/bindings.ts:24-40]().
2.  **Shim Generation**: For every toolkit (e.g., `math`), a binary named `agentos-<name>` (e.g., `agentos-math`) is written to the guest filesystem, typically under `/usr/local/bin` [packages/core/src/agent-os.ts:2421-2440]().
3.  **Port Allocation**: The host starts an internal RPC server, and the port is injected into the guest environment as `AGENTOS_TOOLS_PORT` [packages/core/src/agent-os.ts:2445-2455]().

#### Internal RPC Routing
When a tool shim is executed in the guest, it sends a `host_callback` frame to the sidecar. The host handles this in `handleHostCallback` [packages/core/src/agent-os.ts:3486-3500]().

**Host Callback Class Relationships**
```mermaid
classDiagram
    class AgentOs {
        -Map _toolKits
        +handleHostCallback(frame)
        -invokeHostTool(kit, tool, input)
    }
    class ToolKit {
        +string name
        +Record tools
    }
    class HostTool {
        +ZodSchema inputSchema
        +Function execute
    }
    class BindingPermissions {
        +string mode
        +string[] patterns
    }

    AgentOs "1" *-- "n" ToolKit : registers
    ToolKit "1" *-- "n" HostTool : contains
    AgentOs ..> BindingPermissions : checks before execute
```
Sources: [packages/core/src/agent-os.ts:21-22](), [packages/core/src/bindings.ts:1-40](), [packages/core/src/runtime-compat.ts:206-209]()

---

### Security & Permissions

Host tools are protected by the `binding` permission (formerly `tool.invoke`). By default, even if a toolkit is registered, an agent cannot call it unless explicitly permitted in the `Permissions` object [packages/core/src/runtime-compat.ts:194-201]().

#### Permission Patterns
Permissions use a colon-delimited string format: `toolkitName:toolName`.
*   `math:add`: Permits only the `add` tool in the `math` toolkit.
*   `math:*`: Permits all tools in the `math` toolkit.
*   `*`: Permits all tools in all registered toolkits.

**Enforcement Logic:**
The `invokeHostTool` function checks the `binding` permission policy before dispatching to the tool's `execute` handler. If denied, the shim receives a permission error on stderr and exits with a non-zero code [packages/core/src/agent-os.ts:3486-3510]().

#### Adversarial Protection
agentOS protects against "forged" RPC frames. Even if an untrusted guest bypasses the CLI shim and emits a raw `host_callback` frame directly to the sidecar, the host's `handleHostCallback` routing still enforces the `binding` policy [packages/core/src/agent-os.ts:3486-3500]().

Sources: [packages/core/src/runtime-compat.ts:194-209](), [packages/core/src/agent-os.ts:3486-3510]()

---

### Tool Shims and AGENTOS_TOOLS_PORT

The tool shims are lightweight wrappers. When run, they:
1.  Collect CLI arguments.
2.  Package them into a JSON payload.
3.  Send a `POST` request to `http://127.0.0.1:$AGENTOS_TOOLS_PORT/call`.

The `AGENTOS_TOOLS_PORT` is a dynamic port assigned at VM startup. Inside the VM, any language (Python, Node, Bash) can interact with host tools by speaking to this local HTTP/RPC server [packages/core/src/agent-os.ts:2445-2455]().

**Shim Execution Sequence**
1.  **Guest**: `agentos-math add --a 1 --b 2`
2.  **Shim**: Translates flags to `{ "a": 1, "b": 2 }`.
3.  **Transport**: Sends JSON-RPC to host via `AGENTOS_TOOLS_PORT`.
4.  **Host**: Validates `math:add` permission via `BindingPermissions`.
5.  **Host**: Runs `execute({a: 1, b: 2})`.
6.  **Guest**: Receives `{ "ok": true, "result": { "sum": 3 } }` on stdout.

Sources: [packages/core/src/agent-os.ts:2421-2455](), [packages/core/src/runtime-compat.ts:206-209](), [packages/core/src/agent-os.ts:3486-3510]()

---

