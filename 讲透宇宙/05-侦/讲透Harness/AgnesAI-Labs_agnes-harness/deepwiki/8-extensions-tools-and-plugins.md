<!-- source: DeepWiki mcp.deepwiki.com · repo AgnesAI-Labs/agnes-harness · page 8 Extensions, Tools and Plugins · fetched 2026-11-13 -->

# Extensions, Tools and Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/base/extensions/tools-core/src/tools/shell.ts](packages/base/extensions/tools-core/src/tools/shell.ts)
- [packages/base/extensions/tools-core/test/shell.test.ts](packages/base/extensions/tools-core/test/shell.test.ts)
- [packages/base/fixtures/tool-schemas/HASH](packages/base/fixtures/tool-schemas/HASH)
- [packages/base/src/ecosystem.ts](packages/base/src/ecosystem.ts)
- [packages/base/testkit/tool-context.ts](packages/base/testkit/tool-context.ts)
- [packages/channels/src/runner/ref-store.ts](packages/channels/src/runner/ref-store.ts)
- [packages/channels/test/boundary.test.ts](packages/channels/test/boundary.test.ts)
- [packages/channels/test/ref-store.test.ts](packages/channels/test/ref-store.test.ts)
- [packages/core/src/step/tools.ts](packages/core/src/step/tools.ts)
- [packages/core/test/tools-phase.test.ts](packages/core/test/tools-phase.test.ts)
- [packages/daemon/test/worker-skill-context.e2e.test.ts](packages/daemon/test/worker-skill-context.e2e.test.ts)
- [packages/extension-api/docs/CHANGELOG.md](packages/extension-api/docs/CHANGELOG.md)
- [packages/extension-api/src/tool.ts](packages/extension-api/src/tool.ts)
- [packages/extension-api/test/tool.test-d.ts](packages/extension-api/test/tool.test-d.ts)

</details>



This page covers the extension API, built-in core tools, skills, Model Context Protocol (MCP) integration, package management, and resource control runtime in Agnes Harness (AGH). 

As a PARENT page, this section provides a high-level architectural overview of how extensions, tools, and plugins are defined, bounded, sandboxed, and executed. For deep technical details, refer to the individual child pages linked below.

---

## 8.1. Extension API and Seams

The extension subsystem provides a controlled API surface for authoring tools, registering hooks, and interacting with core engine seams. Extensions are isolated via structural contracts defined in `packages/extension-api/`. 

Tools are declared using `defineTool`, which binds parameter schemas (via TypeBox), metadata policies (`ToolMeta`), and asynchronous execution handlers (`execute`). The runtime hands tools a restricted execution context (`ToolContext`) containing safe filesystem operations, sandboxed execution (`ctx.exec`), and platform views, avoiding direct access to raw host node modules.

For details, see [Extension API and Seams](#8.1).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Define Custom Tool"] --> B["Register Seam Hook"]
    end
    subgraph "Code Entity Space"
        C["defineTool() in packages/extension-api/src/tool.ts:1-177"] --> D["ToolContext in packages/extension-api/src/tool.ts:176-177"]
        D --> E["Shell Execution in packages/base/extensions/tools-core/src/tools/shell.ts:15-30"]
    end
    A --> C
    B --> D
```
*Figure 1: Bridging natural language extension concepts to code entities.*

Sources: `packages/extension-api/src/tool.ts:1-177`, `packages/base/extensions/tools-core/src/tools/shell.ts:15-30`

---

## 8.2. Built-in Tools (tools-core / tools-search)

Core tools (`tools-core`, `tools-search`, `tools-web`) provide standard capabilities such as shell execution (`shellTool`), file reading, writing, editing, and codebase searching (`grep`). 

Built-in tools enforce strict output limits via output guards (`OUTPUT_LIMITS`, `guardedResult`) to prevent large terminal outputs or file contents from bloating model context windows. Schema hashes (e.g., `EXPECTED_SKILL_TOOL_SCHEMA_HASH`) ensure protocol parity and prevent silent tool definition drift.

For details, see [Built-in Tools (tools-core / tools-search)](#8.2).

Sources: `packages/base/extensions/tools-core/src/tools/shell.ts:1-103`, `packages/base/fixtures/tool-schemas/HASH:1-2`, `packages/daemon/test/worker-skill-context.e2e.test.ts:21-41`

---

## 8.3. Skills and MCP Integration

Skills (`skillsExtension`) and Model Context Protocol (MCP) servers allow dynamic discovery and loading of specialized instructions and capabilities into agent sessions. 

The resource control worker (`@agnes/resource-control-worker`) scans workspace directories (e.g., `.agh/skills/`) for `SKILL.md` definitions, validates capability hashes, and registers MCP supervisors. When a skill is loaded, its instructions and associated tools become available to the agent runtime loop.

For details, see [Skills and MCP Integration](#8.3).

```mermaid
graph TD
    subgraph "Natural Language Space"
        W["Workspace Skill Directory"] --> D["Discover Skills and MCP Rows"]
    end
    subgraph "Code Entity Space"
        W --> S["scanSkills() in packages/daemon/test/worker-skill-context.e2e.test.ts:70"]
        D --> B["bootstrapWorkerResources() in packages/daemon/test/worker-skill-context.e2e.test.ts:96"]
    end
    W --> S
    D --> B
```
*Figure 2: Worker skill discovery and resource bootstrap mapping.*

Sources: `packages/daemon/test/worker-skill-context.e2e.test.ts:55-108`, `packages/base/src/ecosystem.ts:18`

---

## 8.4. Package Manager and Resource Control

The package management and resource control architecture tracks desired vs. actual states for skills, extensions, and MCP servers via resource snapshots. 

Resource snapshots (`AGNES_RESOURCE_SNAPSHOT`) store trust states, revisions, and capability hashes. Isolation boundaries prevent untrusted packages from bypassing host security restrictions, while storage layers (such as SQLite worktree persistence in `@agnes/base`) manage child session environments and resource leases.

For details, see [Package Manager and Resource Control](#8.4).

Sources: `packages/daemon/test/worker-skill-context.e2e.test.ts:63-93`, `packages/base/src/ecosystem.ts:107-160`

---

## 8.5. Example Plugins and Skins

The repository includes example plugins, UI skin packages, client panels, and demonstration apps (such as the `mars-world` demo) under `examples/` and extension directories. 

These packages validate the plugin runtime, DSH (Dynamic Slot Hosting) UI extensions, hot services, and skin styling mechanisms, demonstrating how external code can integrate cleanly with the Agnes workbench shell.

For details, see [Example Plugins and Skins](#8.5).

Sources: `packages/base/src/ecosystem.ts:1-25`

---

