<!-- source: DeepWiki mcp.deepwiki.com · repo withastro/flue · page 4 Sandbox System · fetched 2026-11-16 -->

# Sandbox System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/content/docs/ecosystem/sandboxes/boxd.md](apps/docs/src/content/docs/ecosystem/sandboxes/boxd.md)
- [apps/docs/src/content/docs/ecosystem/sandboxes/daytona.md](apps/docs/src/content/docs/ecosystem/sandboxes/daytona.md)
- [apps/docs/src/content/docs/ecosystem/sandboxes/exedev.md](apps/docs/src/content/docs/ecosystem/sandboxes/exedev.md)
- [apps/docs/src/content/docs/ecosystem/sandboxes/islo.md](apps/docs/src/content/docs/ecosystem/sandboxes/islo.md)
- [apps/docs/src/content/docs/ecosystem/sandboxes/mirage.md](apps/docs/src/content/docs/ecosystem/sandboxes/mirage.md)
- [apps/docs/src/content/docs/ecosystem/sandboxes/modal.md](apps/docs/src/content/docs/ecosystem/sandboxes/modal.md)
- [apps/docs/src/content/docs/ecosystem/sandboxes/vercel.md](apps/docs/src/content/docs/ecosystem/sandboxes/vercel.md)
- [apps/docs/src/content/docs/guide/sandboxes.md](apps/docs/src/content/docs/guide/sandboxes.md)
- [apps/docs/src/content/docs/guide/subagents.md](apps/docs/src/content/docs/guide/subagents.md)
- [biome.jsonc](biome.jsonc)
- [packages/runtime/src/agent.ts](packages/runtime/src/agent.ts)
- [packages/runtime/src/cloudflare/cf-sandbox.ts](packages/runtime/src/cloudflare/cf-sandbox.ts)
- [packages/runtime/src/context.ts](packages/runtime/src/context.ts)
- [packages/runtime/src/node/local-env.ts](packages/runtime/src/node/local-env.ts)
- [packages/runtime/src/node/local.ts](packages/runtime/src/node/local.ts)
- [packages/runtime/src/result.ts](packages/runtime/src/result.ts)
- [packages/runtime/src/sandbox.ts](packages/runtime/src/sandbox.ts)
- [turbo.jsonc](turbo.jsonc)

</details>



Flue provides a unified sandbox abstraction that allows agents to execute code and manage files across diverse environments—ranging from lightweight in-memory simulations to full-featured remote containers [packages/runtime/src/sandbox.ts:1-3](). This system centers around the `SandboxFactory` interface and the `SessionEnv` (or `Sandbox`) interface, supplying a standardized contract for the agent harness to interact with underlying execution targets [packages/runtime/src/sandbox.ts:10-13]().

For deep technical details, implementation specifics, and configuration guides, refer to the child pages:
- [Default & Local Sandboxes](#4.1) — The in-memory sandbox, `local()` factory, `bash()` wrapping, standard tool factories, file mutation locking, and result tools.
- [Cloudflare Shell Sandbox](#4.2) — `cloudflareSandbox()`, Workspace wrapping, R2 hydration, DO SQLite session store, Worker Loader bindings, and cf-sandbox adapters.
- [Container Sandboxes & Connectors](#4.3) — Container sandbox interfaces, cwd scoping, the connector spec, blueprint sandbox connectors (Daytona, E2B, Modal, Vercel, etc.), and durable tools.

Sources: [packages/runtime/src/sandbox.ts:1-13]()

## Core Interfaces: SandboxFactory & SessionEnv

The sandbox subsystem relies on two primary abstractions defined in the runtime package:
1. **`SandboxFactory`**: A factory object responsible for instantiating the environment. It defines creation methods like `createSandbox({ id })` or `createSessionEnv({ id })`, receiving the agent instance identifier so remote providers can scope storage per session [apps/docs/src/content/docs/guide/sandboxes.md:108-111]().
2. **`SessionEnv` (or `Sandbox`)**: The runtime environment interface supplying command execution (`exec`) and filesystem operations (`readFile`, `writeFile`, `stat`, `readdir`, `exists`, `mkdir`, `rm`, `cwd`, `resolvePath`) [packages/runtime/src/sandbox.ts:10-13]().

### Diagram: Sandbox Architecture & Abstraction Layers

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq[""User Request: Run code safely""]
        AgentGoal[""Agent Intent: Inspect & modify workspace""]
    end

    subgraph "Code Entity Space"
        Hook["useSandbox()"]
        Factory["SandboxFactory"]
        Env["SessionEnv / Sandbox"]
    end

    subgraph "Concrete Implementations"
        Virtual["bash() / just-bash"]
        Local["local() Host FS"]
        Cloudflare["cloudflareSandbox()"]
        Container["SandboxApi (Daytona / E2B)"]
    end

    UserReq -.-> Hook
    AgentGoal -.-> Env
    Hook --> Factory
    Factory -->|createSandbox| Env
    Env --> Virtual
    Env --> Local
    Env --> Cloudflare
    Env --> Container
```
Sources: [packages/runtime/src/sandbox.ts:10-13](), [apps/docs/src/content/docs/guide/sandboxes.md:97-111]()

## Wiring Sandboxes via useSandbox()

Agents declare their execution environment by invoking the `useSandbox()` hook within the agent function body [apps/docs/src/content/docs/guide/sandboxes.md:97-104](). The factory supplied to `useSandbox()` is lazy: constructing the factory wrapper is inexpensive, while the actual environment initialization occurs once via `createSandbox()` during session startup [apps/docs/src/content/docs/guide/sandboxes.md:108-111]().

Sources: [apps/docs/src/content/docs/guide/sandboxes.md:97-111]()

## Sandbox Modes Overview

Flue's sandbox system supports three primary deployment targets and execution tiers:

1. **Default & Local Sandboxes**: Includes the ephemeral in-memory virtual sandbox (`bash()` wrapping `just-bash`) and the host-bound local execution environment (`local()`) for Node.js targets [apps/docs/src/content/docs/guide/sandboxes.md:25-45](). For details, see [Default & Local Sandboxes](#4.1).
2. **Cloudflare Shell Sandbox**: Tailored for Cloudflare Workers via `cloudflareSandbox()` from `@flue/runtime/cloudflare`, integrating `@cloudflare/shell` Workspaces, bucket hydration, and Durable Object storage [packages/runtime/src/cloudflare/cf-sandbox.ts:1-65](). For details, see [Cloudflare Shell Sandbox](#4.2).
3. **Container Sandboxes & Connectors**: Full Linux environments managed through the `SandboxApi` interface and connected via providers like Daytona, E2B, Modal, and others [apps/ecosystem/sandboxes/daytona.md:7-46](). For details, see [Container Sandboxes & Connectors](#4.3).

Sources: [packages/runtime/src/cloudflare/cf-sandbox.ts:1-65](), [apps/docs/src/content/docs/guide/sandboxes.md:25-45](), [apps/ecosystem/sandboxes/daytona.md:7-46]()

## Tooling & File Mutation Safety

Attaching a sandbox automatically equips the agent with standard file and shell tools (`read`, `write`, `edit`, `bash`, `grep`, `glob`) [apps/docs/src/content/docs/guide/sandboxes.md:13-14](). To handle parallel tool executions safely, Flue implements per-file mutation locking via `fileMutationLocks` [packages/runtime/src/agent.ts:136](). This mechanism serializes `write` and `edit` operations targeting the same resolved path, preventing silent data loss and race conditions [packages/runtime/src/agent.ts:118-125]().

### Diagram: Tool Execution & File Mutation Safety

```mermaid
sequenceDiagram
    participant Model as "LLM (Model Space)"
    participant Tool as "AgentTool (Code Entity)"
    participant Lock as "fileMutationLocks"
    participant Sandbox as "SessionEnv"

    Model->>Tool: Execute "write" tool
    Tool->>Lock: withFileMutationLock(env, path)
    Lock-->>Tool: Acquire execution turn
    Tool->>Sandbox: writeFile(path, content)
    Sandbox->>Sandbox: writeFileCreatingParents()
    Sandbox-->>Tool: Success
    Tool->>Lock: Release lock
    Tool-->>Model: Return success result
```
Sources: [packages/runtime/src/agent.ts:118-165](), [packages/runtime/src/sandbox.ts:150-166](), [apps/docs/src/content/docs/guide/sandboxes.md:13-14]()

---

