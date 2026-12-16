<!-- source: DeepWiki mcp.deepwiki.com · repo rivet-dev/agentos · page 12 AgentOS Apps & Framework Integrations · fetched 2026-11-16 -->

# AgentOS Apps & Framework Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/apps-hello-world/src/deploy.ts](examples/apps-hello-world/src/deploy.ts)
- [examples/flue/package.json](examples/flue/package.json)
- [examples/vercel-eve/README.md](examples/vercel-eve/README.md)
- [examples/vercel-eve/agent/agent.ts](examples/vercel-eve/agent/agent.ts)
- [examples/vercel-eve/agent/sandbox.ts](examples/vercel-eve/agent/sandbox.ts)
- [examples/vercel-eve/tsconfig.json](examples/vercel-eve/tsconfig.json)
- [examples/vercel-eve/world.ts](examples/vercel-eve/world.ts)
- [packages/agentos-apps/README.md](packages/agentos-apps/README.md)
- [packages/eve/README.md](packages/eve/README.md)
- [packages/flue/package.json](packages/flue/package.json)
- [packages/runtime-core/src/frame-stream.ts](packages/runtime-core/src/frame-stream.ts)
- [packages/runtime-core/tests/frame-stream.test.ts](packages/runtime-core/tests/frame-stream.test.ts)
- [website/public/docs/docs/apps.md](website/public/docs/docs/apps.md)
- [website/public/docs/docs/frameworks/flue.md](website/public/docs/docs/frameworks/flue.md)
- [website/public/docs/docs/frameworks/vercel-eve.md](website/public/docs/docs/frameworks/vercel-eve.md)
- [website/src/content/docs/docs/apps.mdx](website/src/content/docs/docs/apps.mdx)
- [website/src/content/docs/docs/frameworks/flue.mdx](website/src/content/docs/docs/frameworks/flue.mdx)
- [website/src/content/docs/docs/frameworks/vercel-eve.mdx](website/src/content/docs/docs/frameworks/vercel-eve.mdx)

</details>



This section provides an overview of the high-level application hosting and framework integration layers of AgentOS. While the core AgentOS library provides the fundamental VM and actor abstractions, these packages provide the "glue" necessary to run web applications inside VMs or connect AgentOS to external agent orchestration frameworks like Vercel Eve and Flue.

## AgentOS Apps (HTTP App Hosting)

The `@rivet-dev/agentos-apps` package enables hosting full HTTP applications inside AgentOS virtual machines. It transforms a standard AgentOS VM into a scalable web server by managing routing, replica scaling, and content-addressed deployment storage.

The system utilizes an actor triad architecture:
1.  **App Actor**: The central coordinator for a specific application.
2.  **Scaler Actor**: Manages the lifecycle and distribution of traffic across replicas.
3.  **Replica Actor**: The individual VM instances running the guest application code.

Deployments are handled via `.aospkg` files, which are content-addressed bundles containing the application code and environment specifications. The `appsRouter` handles incoming HTTP traffic and tunnels it into the appropriate VM via the virtual networking layer.

For technical details on setup, deployment, and the scaling architecture, see **[AgentOS Apps (HTTP App Hosting)](#12.1)**.

### Application Architecture Diagram

The following diagram illustrates how the `agentos-apps` components map to the underlying actor system.

"AgentOS Apps Entity Map"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["HTTP Request"]
        B["Deployment Package"]
        C["Autoscaling Logic"]
    end

    subgraph "Code Entity Space"
        D["appsRouter"]
        E[".aospkg"]
        F["setupApps()"]
        G["deployApp()"]
        
        subgraph "Actor Triad"
            H["App Actor"]
            I["Scaler Actor"]
            J["Replica Actor"]
        end
    end

    A --> D
    B --> E
    E --> G
    F --> H
    H --> I
    I --> J
    D -- "routes to" --> J
```

## Framework Integrations

AgentOS provides specialized adapters to act as the sandboxing backend for third-party agent frameworks. These integrations ensure that agents created with other libraries can leverage the durable, isolated, and stateful environments provided by AgentOS.

### Vercel Eve
AgentOS integrates with [Vercel Eve](https://eve.vercel.app/) by providing a sandbox backend that maps Eve sessions to durable Rivet Actors. 
- **`agentOSBackend`**: Connects an Eve agent to a managed AgentOS actor, providing a persistent `/workspace` filesystem [packages/eve/README.md:34-41]().
- **`agentOSCoreBackend`**: A standalone version for creating unmanaged `AgentOs` instances directly without Rivet orchestration [packages/eve/README.md:65-86]().
- **Rivet World**: Used in conjunction with `@rivet-dev/vercel-world` to allow Eve workflows to resume state across restarts [website/src/content/docs/docs/frameworks/vercel-eve.mdx:138-142]().

### Flue
For the [Flue](https://github.com/rivet-dev/flue) framework, AgentOS serves as the execution sandbox through the `@rivet-dev/agentos-flue` package.
- **`agentOSSandbox()`**: This function maps Flue's internal sandbox API to an AgentOS VM, allowing Flue agents to execute shell commands and file operations within a persistent container [website/src/content/docs/docs/frameworks/flue.mdx:114-122]().

### Gigacode Experiment
The Gigacode experiment explores using AgentOS actors to back an OpenCode TUI (Terminal User Interface), providing a developer-centric interface for interacting with agents hosted in AgentOS VMs.

For implementation examples and configuration guides, see **[Framework Integrations (Eve, Flue, Gigacode)](#12.2)**.

### Framework Integration Entity Map

"Framework Integration Code Mapping"
```mermaid
graph LR
    subgraph "Framework Layer"
        Eve["Vercel Eve"]
        Flue["Flue Runtime"]
    end

    subgraph "Adapter Layer"
        AB["agentOSBackend()"]
        ACB["agentOSCoreBackend()"]
        AS["agentOSSandbox()"]
    end

    subgraph "Kernel Layer"
        VM["AgentOs VM"]
        Reg["Registry"]
        Act["Rivet Actor"]
    end

    Eve -- "defines sandbox" --> AB
    Eve -- "standalone" --> ACB
    Flue -- "connects to" --> AS

    AB -- "manages" --> Act
    AS -- "uses" --> Reg
    ACB -- "instantiates" --> VM
    Act -- "hosts" --> VM
```

Sources:
- [website/src/content/docs/docs/frameworks/vercel-eve.mdx:1-163]()
- [website/src/content/docs/docs/frameworks/flue.mdx:1-123]()
- [packages/eve/README.md:1-94]()
- [examples/vercel-eve/agent/sandbox.ts:1-8]()
- [examples/flue/package.json:1-25]()

---

