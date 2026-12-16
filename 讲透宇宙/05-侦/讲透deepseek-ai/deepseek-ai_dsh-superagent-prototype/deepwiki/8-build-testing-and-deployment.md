<!-- source: DeepWiki mcp.deepwiki.com · repo deepseek-ai/dsh-superagent-prototype · page 8 Build, Testing, and Deployment · fetched 2026-11-19 -->

# Build, Testing, and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)

</details>



## Purpose and Scope

This page provides a high-level overview of the build tooling, test suite architecture, and operational deployment flows for `dsh-superagent`. The orchestration engine relies on a standardized build pipeline using `tsdown`, comprehensive test fixtures covering integration and contract domains, and robust operational scripts for lifecycle management inside DeepSeek Harness (DSH). 

For detailed implementation and configuration instructions, refer to the child pages:
- [Build and Tooling](#8.1) — covers `package.json` scripts, bundler/compiler configurations, patch files, and licensing.
- [Test Suite and Fixtures](#8.2) — covers test layout, mock fixtures, and contract verifications for prompts, docs, and styles.
- [Deployment and Operations](#8.3) — covers service scripts, deployment modules, health monitors, and upgrade flows.

---

## 8.1 Build and Tooling

The build system compiles TypeScript sources into a distributable bundle compatible with DeepSeek Harness plugin architectures. Package management and task execution are driven by `pnpm` [package.json:57](), utilizing `tsdown` for bundling library and client entry points [package.json:48](). Machine configuration and plugin wiring are controlled via profile patch files such as `cordis.patch.yml` [package.json:32]().

```mermaid
graph TD
    Pkg["package.json"] -->|pnpm build| Builder["tsdown"]
    Builder --> Artifacts["lib/index.js"]
    Artifacts --> Bundle["cordis.patch.yml"]
    
    classDef default stroke:#000,fill:#fff;
```
*Sources: [package.json:31-33](), [package.json:47-48](), [package.json:57]*

For complete details on bundler configurations, dependency requirements, and compiler targets, see [Build and Tooling](#8.1).

---

## 8.2 Test Suite and Fixtures

Testing validation combines unit tests, integration suites, and contract assertions executed via `vitest` [package.json:50](). The test environment relies on modular fixtures covering host states, panel integrations, git environments, deployment state machines, and asynchronous concurrency runners to ensure deterministic evaluation loops.

For complete details on test layouts, fixture definitions, and prompt contract validations, see [Test Suite and Fixtures](#8.2).

---

## 8.3 Deployment and Operations

Operational management revolves around the service control script `scripts/dsh-superagent` and dedicated DSH profiles. The deployment workflow enforces strict isolation guidelines, prerequisite checks (`gh`, `lark-cli`, `tmux`), and state directory configurations to maintain robust background execution.

```mermaid
graph TD
    Script["scripts/dsh-superagent"] -->|start| Harness["dsh"]
    Harness --> App["src/app"]
    App --> Health["status"]
    
    classDef default stroke:#000,fill:#fff;
```
*Sources: [package.json:1-125]*

For complete details on installation procedures, service start/stop commands, health monitoring, and migration steps, see [Deployment and Operations](#8.3).

---

