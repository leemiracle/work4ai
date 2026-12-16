<!-- source: DeepWiki mcp.deepwiki.com · repo withastro/flue · extra page Build System (@flue/vite internals) · fetched 2026-11-16 -->

# Build System (@flue/vite internals)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/assistant/package.json](examples/assistant/package.json)
- [examples/cloudflare/package.json](examples/cloudflare/package.json)
- [packages/vite/src/agent-scan.ts](packages/vite/src/agent-scan.ts)
- [packages/vite/src/markdown-import-plugin.ts](packages/vite/src/markdown-import-plugin.ts)

</details>



This page details the build pipeline inside `@flue/vite`, covering plugin lifecycle hooks, the `'use agent'` scan and identity stamping mechanics, virtual modules, generated Node.js and Cloudflare entries, wrangler configuration merging, the providers module generator, and the markdown/skill import plugin.

---

## 1. Overview & Scope

The Flue build system is powered by the `@flue/vite` package, which exports the core `flue()` Vite plugin [packages/vite/package.json:2-2](). It transforms a project of plain TypeScript agent functions marked with the `'use agent'` directive [packages/vite/src/agent-scan.ts:12-32]() into deployable artifacts for two primary execution targets: **Node.js** (via `vite dev` and `vite build`) and **Cloudflare Workers** (via `flue()` integrated with `@cloudflare/vite-plugin`) [packages/vite/CHANGELOG.md:41-43]().

Sources: `[packages/vite/package.json:2-2](), [packages/vite/src/agent-scan.ts:12-32]()`

---

## 2. The `flue()` Plugin Lifecycle & Architecture

The `flue()` Vite plugin coordinates agent discovery, virtual module routing, identity transformations, and target-specific bootstrapping. It hooks into standard Vite lifecycle events—such as `config`, `configResolved`, `resolveId`, `load`, and `transform`—to construct the application graph without modifying the user's source files on disk.

Title: fluePluginLifecycleAndDataFlow
```mermaid
graph TD
    subgraph "Initialization Phase"
        CONFIG["config()"] --> RESOLVED["configResolved(resolvedConfig)"]
        RESOLVED --> SCAN["scanAgents(root, agents)"]
    end

    subgraph "Module Resolution & Loading"
        ID["resolveId(id)"] --> LOAD["load(id)"]
        LOAD --> V_AGENTS["virtual:flue/agents"]
        LOAD --> V_SERVER["virtual:flue/server"]
        LOAD --> V_WORKER["virtual:flue/worker"]
        LOAD --> V_PROVIDERS["virtual:flue/providers"]
    end

    subgraph "Transformation Phase"
        TRANS["transform(code, id)"] --> DIRECTIVE{"Has 'use agent'?"}
        DIRECTIVE -- "Yes" --> STAMP["transformUseAgent()"]
    end

    subgraph "Code Entities Space"
        fluePlugin["flue() in packages/vite/src/flue-plugin.ts"]
        scanAgentsFn["scanAgents() in packages/vite/src/agent-scan.ts"]
        agentDirective["AGENT_DIRECTIVE in packages/vite/src/agent-scan.ts"]
        identityTransform["transformUseAgent() in packages/vite/src/use-agent-transform.ts"]
    end

    CONFIG -.-> fluePlugin
    SCAN -.-> scanAgentsFn
    DIRECTIVE -.-> agentDirective
    STAMP -.-> identityTransform
```

Sources: `[packages/vite/src/agent-scan.ts:12-70](), [packages/vite/src/markdown-import-plugin.ts:53-165]()`

---

## 3. 'use agent' Scan and Identity Stamping Transform

Flue discovers agents by scanning source directories for modules containing the `'use agent'` directive [packages/vite/src/agent-scan.ts:12-32](). 

### Scanning Mechanics
1. **Directory Crawl**: `scanAgents()` performs a glob-based crawl over the project source root, omitting exclusions like `node_modules`, `dist`, and `.wrangler` directories [packages/vite/src/agent-scan.ts:57-68]().
2. **AST Parsing**: Vite's built-in AST parser (`parseAstAsync`) evaluates the ECMAScript directive prologue, ensuring strict compliance with module syntax rather than relying on brittle regex matching [packages/vite/src/agent-scan.ts:12-17]() [packages/vite/src/markdown-import-plugin.ts:26-30]().
3. **Identity Derivation**: Every exported capitalized function in a marked module is treated as an agent [packages/vite/src/agent-scan.ts:12-16](). The function name serves as the durable storage identity unless an `agentName` static override is explicitly assigned (`MyAgent.agentName = 'custom-name'`) [packages/vite/src/agent-scan.ts:19-23]().
4. **Error Handling**: The scanner validates against duplicate agent identities (`DuplicateAgentIdentityError`) and case/dash collisions on generated durable identifiers (`AgentIdentifierCollisionError`) [packages/vite/src/agent-scan.ts:101-153]().

Title: agentDiscoveryAndIdentityMapping
```mermaid
graph LR
    subgraph "Source Space"
        SRC["Source Files (.ts/.js)"] --> AST["parseAstAsync()"]
    end

    subgraph "Scan & Validation"
        AST --> DIR{"'use agent' Prologue?"}
        DIR -- "Yes" --> CAP["Exported Capitalized Function"]
        CAP --> ID["Derive Identity or agentName"]
        ID --> VAL["DuplicateAgentIdentityError Check"]
    end

    subgraph "Code Entities Space"
        scanAgentsFn["scanAgents() in packages/vite/src/agent-scan.ts"]
        duplicateErr["DuplicateAgentIdentityError in packages/vite/src/agent-scan.ts"]
        collisionErr["AgentIdentifierCollisionError in packages/vite/src/agent-scan.ts"]
    end

    VAL -.-> scanAgentsFn
    VAL -.-> duplicateErr
    VAL -.-> collisionErr
```

Sources: `[packages/vite/src/agent-scan.ts:12-162]()`

---

## 4. Virtual Modules and Markdown Import Plugin

The build system exposes several virtual modules to link compiled agents and routing configurations, alongside a dedicated markdown processing plugin.

### Virtual Modules Registry
* `virtual:flue/agents`: Exports the consolidated mapping of all scanned agent modules.
* `virtual:flue/server`: Bootstraps the Node.js server environment and mounts user routes.
* `virtual:flue/worker`: Generates the Cloudflare Worker entry point containing durable object bindings.
* `virtual:flue/providers`: A tree-shakable module resolving registered LLM providers.

### Markdown Import Plugin (`markdownImportPlugin`)
The built-in markdown import plugin intercepts `.md` specifiers during module transformation [packages/vite/src/markdown-import-plugin.ts:53-136](). When an agent imports a `SKILL.md` file, the plugin packages the target directory into a structured `PackagedSkillDirectory` payload, while ordinary markdown files load as plain text modules [packages/vite/src/markdown-import-plugin.ts:112-125]().

Sources: `[packages/vite/src/markdown-import-plugin.ts:53-165]()`

---

## 5. Cloudflare Target Internals & `flueWorkerConfig()`

When configured for Cloudflare targets, `@flue/vite` interoperates with `@cloudflare/vite-plugin` [examples/cloudflare/package.json:18-23]().

### Generated Durable Objects
For every scanned agent, the build pipeline generates a dedicated Durable Object class named `Flue<PascalName>Agent`. These classes extend the runtime base implementation and utilize Durable Object SQLite storage.

### `flueWorkerConfig()`
This helper function merges the user's `wrangler.jsonc` file with Flue's required configurations in memory. It automatically provisions `durable_objects` bindings for each discovered agent and registers required migration steps.

Sources: `[examples/cloudflare/package.json:18-23]()`

---

## 6. Node Server Bootstrap & Monorepo Dependency Resolver

For the Node.js target, `vite build` generates `dist/server.mjs`.

### Bootstrap Workflow
1. Automatically loads environment variables via `.env` integration.
2. Imports the user's `app.ts` definition as the routing map.
3. Initializes the persistence adapter specified in `db.ts` (note that `db.ts` is explicitly disallowed and rejected at build time on Cloudflare targets).
4. Launches a Hono-powered HTTP server listening on `process.env.PORT` or port `3000` by default.

### Monorepo Resolver
Within pnpm workspaces and multi-package monorepos, the build system resolves internal workspace dependencies (such as `@flue/runtime`) to ensure build-time static scanning aligns cleanly with runtime execution [examples/cloudflare/package.json:13-13]().

Sources: `[examples/cloudflare/package.json:13-13]()`

---

## 7. `vite.config.ts` Patterns

Projects define their build configuration by invoking the `flue()` plugin inside `vite.config.ts`. 

### Node.js Target Pattern
```typescript
import { defineConfig } from 'vite';
import { flue } from '@flue/vite';

export default defineConfig({
  plugins: [flue()],
});
```

### Cloudflare Target Pattern
```typescript
import { defineConfig } from 'vite';
import { flue, flueWorkerConfig } from '@flue/vite';
import { cloudflare } from '@cloudflare/vite-plugin';

export default defineConfig({
  plugins: [
    flue(),
    cloudflare(flueWorkerConfig())
  ],
});
```

Sources: `[examples/cloudflare/package.json:18-23]()`

---

