<!-- source: DeepWiki mcp.deepwiki.com · repo desplega-ai/agent-swarm · page 14 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/swarm-local-e2e/SKILL.md](.claude/skills/swarm-local-e2e/SKILL.md)
- [.dependency-cruiser.cjs](.dependency-cruiser.cjs)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docker-and-deploy.yml](.github/workflows/docker-and-deploy.yml)
- [.github/workflows/merge-gate.yml](.github/workflows/merge-gate.yml)
- [.gitignore](.gitignore)
- [.wts-setup.ts](.wts-setup.ts)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LOCAL_TESTING.md](LOCAL_TESTING.md)
- [bunfig.toml](bunfig.toml)
- [ecosystem.config.cjs](ecosystem.config.cjs)
- [konsistent.json](konsistent.json)
- [runbooks/ci.md](runbooks/ci.md)
- [runbooks/release.md](runbooks/release.md)
- [scripts/prepare-release.ts](scripts/prepare-release.ts)
- [slack-manifest.json](slack-manifest.json)
- [src/tests/fetch-resolved-env.test.ts](src/tests/fetch-resolved-env.test.ts)
- [src/tests/preload.ts](src/tests/preload.ts)
- [src/tests/workflow-wait-event.test.ts](src/tests/workflow-wait-event.test.ts)
- [ui/CLAUDE.md](ui/CLAUDE.md)

</details>



This guide provides essential information for developers working on the `agent-swarm` codebase. It covers the technology stack, project structure, development workflow, and patterns for extending the system. 

## Technology Stack and Tooling

The codebase uses modern JavaScript tooling with type safety and fast iteration cycles.

### Runtime Environment
The project requires **Bun** as the primary runtime. Bun provides fast execution, built-in TypeScript support, and a high-performance test runner. All scripts use `bun` as the execution environment.

**Sources:** [package.json:75-76](), [CONTRIBUTING.md:21]()

### Language and Type System
The project uses **TypeScript 5+** with strict mode enabled. The configuration enforces strict checking and uses project references for the UI workspace.

**Sources:** [tsconfig.json:23-29](), [runbooks/ci.md:40]()

### Code Quality Tools
**Biome** is used for both linting and formatting. Structural linting is performed via **Konsistent**.

```bash
bun run lint        # Check for issues
bun run lint:fix    # Auto-fix issues
bun run lint:structure # Structural consistency check
```

**Sources:** [package.json:49-51](), [.github/workflows/merge-gate.yml:127-131]()

---

## Project Structure and Entry Points

### Directory Organization

```mermaid
graph TB
    root["agent-swarm/"]
    
    src["src/<br/>(Core Logic)"]
    ui["ui/<br/>(Dashboard)"]
    evals["evals/<br/>(Evals Framework)"]
    scripts["scripts/<br/>(Dev Utils)"]
    plugin["plugin/<br/>(Skills & Commands)"]
    
    src_be["src/be/<br/>(DB & Backend)"]
    src_http["src/http/<br/>(API Layer)"]
    src_tools["src/tools/<br/>(MCP Tools)"]
    src_workflows["src/workflows/<br/>(DAG Engine)"]
    
    root --> src
    root --> ui
    root --> evals
    root --> scripts
    root --> plugin
    
    src --> src_be
    src --> src_http
    src --> src_tools
    src --> src_workflows
```
**Sources:** [CONTRIBUTING.md:232-258](), [ui/CLAUDE.md:26-41]()

### Entry Points and Execution Modes

| Entry Point | File | Purpose |
|-------------|------|---------|
| **HTTP API** | `src/http.ts` | Main REST/MCP server entry. |
| **CLI** | `src/cli.tsx` | Main agent runner entry (lead/worker/claude modes). |
| **MCP STDIO**| `src/server.ts`| Local MCP tool server via standard I/O. |
| **Hook** | `src/hooks/hook.ts` | Claude CLI lifecycle hook handler. |

**Sources:** [CONTRIBUTING.md:43-78](), [package.json:24-46]()

---

## Development Workflow

### Local Development
The project supports hot-reloading for the API and interactive debugging via the MCP Inspector.

```bash
bun run dev:http      # API with hot reload
bun run worker        # Start a worker agent
bun run lead          # Start a lead agent
bun run inspector:http # Debug tools interactively
```

**Sources:** [CONTRIBUTING.md:43-63]()

### Worktree Management
The project includes a `.wts-setup.ts` script to automate worktree creation. It handles `.env` cloning, unique port allocation, and subdomain setup for **Portless** development.

**Sources:** [.wts-setup.ts:1-177]()

### Release Process
Releases are automated via GitHub Actions. Developers bump the version in `package.json` and run `prepare-release` to sync artifacts.

```bash
npm version patch --no-git-tag-version
bun run prepare-release
# Commit and PR to main
```

**Sources:** [runbooks/release.md:1-20](), [scripts/prepare-release.ts:1-50]()

---

## Code Invariants and Boundaries

The codebase enforces strict architectural boundaries to ensure stability and security.

### Database Boundary
Worker-side code (agents) must **not** import directly from `src/be/db.ts` or `bun:sqlite`. They must interact with the system via the HTTP API. This is enforced by `scripts/check-db-boundary.sh`.

**Sources:** [.github/workflows/merge-gate.yml:151-157](), [runbooks/ci.md:72]()

### Entity Mapping (Code to Logic)

The following diagram bridges the conceptual agent lifecycle with the specific code entities that implement them.

```mermaid
graph LR
    subgraph "Logic Space"
        Task["Task Assignment"]
        Exec["Execution"]
        Comm["Communication"]
    end

    subgraph "Code Entity Space"
        ST["src/tools/send-task.ts"]
        PT["src/tools/poll-task.ts"]
        WR["src/commands/worker.ts"]
        LR["src/commands/lead.ts"]
        DB["src/be/db.ts"]
    end

    Task -- "assigned via" --> ST
    Task -- "stored in" --> DB
    Exec -- "polled by" --> PT
    Exec -- "run by" --> WR
    Comm -- "coordinated by" --> LR
```
**Sources:** [CONTRIBUTING.md:236-251](), [src/be/db.ts:1-50]()

---

## Child Pages

For detailed instructions on specific development areas, see the following pages:

- **[Local Development Setup](#14.1)**: Detailed guide on Bun, SQLite, environment variables, and the `onboard` wizard.
- **[Testing](#14.2)**: How to write and run tests using `src/tests/preload.ts` and Bun's test runner.
- **[Docker Deployment](#14.3)**: Configuration for `Dockerfile`, `Dockerfile.worker`, and deployment targets.
- **[Evals Framework](#14.4)**: Using the `evals/` workspace to benchmark agent performance in E2B sandboxes.

---

