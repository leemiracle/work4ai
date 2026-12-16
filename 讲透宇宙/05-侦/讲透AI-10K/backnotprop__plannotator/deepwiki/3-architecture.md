<!-- source: DeepWiki mcp.deepwiki.com · repo backnotprop/plannotator · page 3 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/plugin/marketplace.json](.github/plugin/marketplace.json)
- [apps/copilot/plugin.json](apps/copilot/plugin.json)
- [apps/dsh-plugin/package.json](apps/dsh-plugin/package.json)
- [apps/hook/.claude-plugin/plugin.json](apps/hook/.claude-plugin/plugin.json)
- [apps/opencode-plugin/package.json](apps/opencode-plugin/package.json)
- [apps/pi-extension/package.json](apps/pi-extension/package.json)
- [apps/pi-extension/server/reference.ts](apps/pi-extension/server/reference.ts)
- [apps/pi-extension/server/serverAnnotate.ts](apps/pi-extension/server/serverAnnotate.ts)
- [apps/pi-extension/server/serverPlan.ts](apps/pi-extension/server/serverPlan.ts)
- [apps/pi-extension/server/serverReview.ts](apps/pi-extension/server/serverReview.ts)
- [apps/pi-extension/vendor.sh](apps/pi-extension/vendor.sh)
- [openpackage.yml](openpackage.yml)
- [package.json](package.json)
- [packages/review-editor/App.tsx](packages/review-editor/App.tsx)
- [packages/server/annotate.ts](packages/server/annotate.ts)
- [packages/server/index.ts](packages/server/index.ts)
- [packages/server/package.json](packages/server/package.json)
- [packages/server/reference-handlers.ts](packages/server/reference-handlers.ts)
- [packages/server/review.ts](packages/server/review.ts)
- [packages/shared/package.json](packages/shared/package.json)

</details>



Plannotator uses a layered architecture designed for local-first execution, privacy, and seamless integration with AI coding agents. The system bridges the gap between the agent's internal plan state and the developer's mental model through an interactive visual interface.

## Three-Layer Design

The system is organized into distinct layers that handle integration, communication, and user interaction:

1.  **Agent Integration Layer**: Specialized plugins for Claude Code, OpenCode, Pi, Gemini CLI, Copilot CLI, Droid, Amp, and Kiro CLI. These components register tools (like `submit_plan`) or hooks (like `ExitPlanMode`, `BeforeTool`, `preToolUse`, or `PermissionRequest`) to intercept agent actions.
2.  **Ephemeral Server Layer**: Local Bun-based HTTP servers spawned on-demand. These servers host plan/review data, serve the UI, and wait for a user decision before returning structured feedback to the agent.
3.  **Browser SPA Layer**: Single-file React applications (`index.html`) that provide visual annotation and review interfaces.

Sources: [package.json:1-34](), [apps/opencode-plugin/package.json:34-40](), [packages/server/package.json:8-45]()

## System Components

### High-Level Architecture

The following diagram illustrates how Plannotator sits between the AI Agent and the Developer, using a server-driven review lifecycle.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Agent["AI Agent (Claude/OpenCode/Pi/Gemini/Droid/Amp/Kiro)"]
        PlanMD["Plan Markdown"]
    end

    subgraph "Code Entity Space"
        Plugin["Integration Plugin<br/>@plannotator/opencode<br/>@plannotator/pi-extension<br/>@plannotator/hooks"]
        Server["DecisionServer<br/>startPlannotatorServer()<br/>startAnnotateServer()<br/>startReviewServer()"]
        SPA["Browser SPA<br/>packages/editor/App.tsx<br/>packages/review-editor/App.tsx"]
    end

    Agent -->|"Generates"| PlanMD
    Agent -->|"Triggers"| Plugin
    Plugin -->|"Spawns"| Server
    Server -->|"Serves"| SPA
    SPA -->|"GET /api/plan"| Server
    
    Developer["Developer"] -->|"Annotates"| SPA
    SPA -->|"POST /api/approve"| Server
    Server -->|"Resolves Promise"| Plugin
    Plugin -->|"Returns Feedback"| Agent
```

**Description**: This diagram bridges natural language plans with code entities. Functions like `startPlannotatorServer` in `packages/server/index.ts` and `startReviewServer` in `packages/server/review.ts` manage state and lifecycle, while `ReviewApp.tsx` and `App.tsx` render the visual UI.

Sources: [packages/server/package.json:8-27](), [packages/server/index.ts:1-15](), [packages/review-editor/App.tsx:9-16]()

### Detailed System Overview
For a deep dive into the high-level architectural narrative, local-first design philosophy, the blocking review model vs. the asynchronous Inbox model, and optional sharing infrastructure, see **[System Overview](#3.1)**.

## Monorepo Structure

Plannotator is built as a Bun workspaces monorepo containing multiple apps and shared packages.

| Workspace | Purpose | Key Entities |
|:---|:---|:---|
| `apps/hook` | Claude Code integration | `plannotator` binary, `ExitPlanMode` hook |
| `apps/opencode-plugin` | OpenCode integration | `submit_plan` tool, `PlannotatorPlugin` |
| `apps/pi-extension` | Pi Agent integration | `pi-extension`, tool gating logic |
| `apps/copilot` | Copilot CLI integration | `preToolUse` hook, `plugin.json` |
| `packages/ui` | Shared React components | `Viewer`, `AnnotationPanel`, `DecisionControl` |
| `packages/server` | Shared Bun server logic | `Bun.serve`, API routes, port selection |
| `packages/editor` | Main SPA Application | `App.tsx`, state management |
| `packages/review-editor`| Code Review SPA | `ReviewApp`, `DiffViewer`, `FileTree` |

For a complete map of workspace definitions, npm package names, and dependency graphs, see **[Monorepo Structure](#3.2)**.

Sources: [package.json:19-22](), [apps/opencode-plugin/package.json:2-30](), [packages/server/package.json:1-45]()

## Integration and Communication

### Agent Integration Model
Integrations follow a common pattern involving tool/hook registration, a `waitForDecision` promise, exit codes, and result files. For details, see **[Agent Integration Model](#3.3)**.

Sources: [packages/server/index.ts:90-125](), [packages/review-editor/App.tsx:18-28]()

### Server Architecture
The local HTTP servers (`plan`, `review`, `annotate`, and `inbox`) manage their own lifecycle, dynamic port selection with self-preemption, and static asset serving. For details, see **[Server Architecture](#3.4)**.

Sources: [packages/server/package.json:8-45](), [packages/server/index.ts:1-25](), [packages/server/review.ts:1-25]()

```mermaid
graph LR
    subgraph "Integration Interface"
        SubmitPlan["submit_plan<br/>apps/opencode-plugin"]
        ClaudeHook["ExitPlanMode Hook<br/>apps/hook"]
        CopilotHook["preToolUse Hook<br/>apps/copilot"]
        PiExtension["exit_plan_mode Tool<br/>apps/pi-extension"]
    end

    subgraph "Server Implementation"
        BaseServer["startPlannotatorServer<br/>packages/server/index.ts"]
        ReviewServer["startReviewServer<br/>packages/server/review.ts"]
        AnnotateServer["startAnnotateServer<br/>packages/server/annotate.ts"]
    end

    SubmitPlan --> BaseServer
    ClaudeHook --> BaseServer
    CopilotHook --> BaseServer
    PiExtension --> BaseServer
    
    BaseServer -->|"Serves"| SPA["index.html<br/>(Bundled SPA)"]
```

**Description**: This diagram displays the flow from various agent integration points into the core server implementations (`packages/server/index.ts`, `packages/server/review.ts`, `packages/server/annotate.ts`) which serve the frontend bundles.

Sources: [packages/server/package.json:8-18](), [packages/server/index.ts:1-15](), [packages/server/review.ts:1-20]()

### Version Control Integration
Plannotator generates diffs and interacts with version control using adapters for Git, Jujutsu (jj), GitButler, and Perforce (p4). For details, see **[Version Control Integration](#3.5)**.

Sources: [packages/server/review.ts:30-65](), [packages/server/package.json:16-19]()

---

