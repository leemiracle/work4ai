<!-- source: DeepWiki mcp.deepwiki.com · repo citrolabs/ego-lite · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/release.yml](.github/release.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/assets/banner.png](docs/assets/banner.png)
- [docs/assets/ego-vs-agent-benchmark.png](docs/assets/ego-vs-agent-benchmark.png)

</details>



`ego-lite` is a Chromium-based browser designed for seamless parallel collaboration between human users and AI agents. While traditional automation frameworks (like Puppeteer or Playwright) drive isolated, "headless" instances that lack user context, `ego-lite` allows agents to work in dedicated **Spaces** that inherit the user's real-world logins, cookies, and extensions [README.md:20-22]().

The repository provides the **Node.js helper runtime** and the **agent skill package** that facilitate this interaction via the `ego-browser` CLI tool.

### Project Vision

The project exists to solve "login friction" and "tab fighting" between humans and agents. By providing a shared browser with isolated workspaces, agents can perform complex, multi-step tasks in the background while the user continues their own browsing in the foreground [README.md:79-85]().

**Key Concepts:**
*   **Code-based Automation:** Agents write and execute JavaScript snippets (heredocs) directly against the browser runtime, rather than issuing sequential CLI commands. This reduces token usage and latency [README.md:81]().
*   **Spaces:** Isolated parallel workspaces. Each agent or task gets its own Space, preventing collision with user tabs [README.md:82-83]().
*   **Chrome Data Migration:** On first launch, the browser can migrate existing Chrome profiles, allowing agents to inherit authenticated sessions [README.md:63]().

For a deeper dive into the philosophy, see **[Project Vision and Key Concepts](#1.1)**.

### System Architecture

The `ego-lite` system operates on a stateless-execution model. Every time an agent calls the `ego-browser` CLI, a fresh Node.js process is spawned to execute the provided script [CONTRIBUTING.md:30-32]().

#### High-Level Data Flow
The following diagram illustrates how an agent's natural language request translates into browser actions through the codebase.

**Natural Language to Code Execution Flow**
```mermaid
graph TD
    subgraph "Agent Interaction"
        A["'follow @ego_agent on x.com'"] -- "Agent generates JS heredoc" --> B["ego-browser nodejs <<'JS'"]
    end

    subgraph "Code Entity Space (package/ego-browser)"
        B -- "stdin" --> C["run.ts: runMain()"]
        C -- "wraps & injects" --> D["helpers.ts: helperContext()"]
        D -- "translates to CDP" --> E["browser-runtime.ts: sendCDPMessage"]
        E -- "JSON-RPC over globalThis.ego" --> F["ego-browser (Binary)"]
    end

    subgraph "Browser State"
        F -- "manages" --> G["Task Spaces"]
        F -- "drives" --> H["Chrome Tabs"]
    end
```
**Sources:** [CONTRIBUTING.md:141-173](), [AGENTS.md:9-15](), [README.md:70-73]()

### Repository Layout

The repository is organized as a monorepo with two primary pillars:
1.  **`package/ego-browser/`**: The core TypeScript runtime that handles CDP communication, element resolution, and the CLI entry point [CONTRIBUTING.md:40-65]().
2.  **`skills/ego-browser/`**: The agent-facing documentation, installation scripts, and "Learnings" (site-specific knowledge packs) [CONTRIBUTING.md:66-68]().

**Component Relationship**
```mermaid
graph LR
    subgraph "package/ego-browser (The Engine)"
        Runtime["browser-runtime.ts"]
        Resolver["element-resolver.ts"]
        Drivers["driver/ (nav, pointer, keyboard, etc)"]
    end

    subgraph "skills/ego-browser (The Brains)"
        SKILL["SKILL.md (Agent Runbook)"]
        Learnings["learnings/ (Site Skill Packs)"]
    end

    SKILL -- "instructs agent to call" --> Drivers
    Learnings -- "validated by" --> Runtime
    Runtime -- "uses" --> Resolver
```
**Sources:** [AGENTS.md:31-36](), [CONTRIBUTING.md:36-75]()

For details on the stack (Node 22, ESM, esbuild), see **[Repository Layout and Tech Stack](#1.2)**.

### Navigating the Wiki

This wiki is structured to guide you from high-level concepts down to specific implementation details of the driver layer and the learning system.

*   **Core Architecture (Section 2):** Understand the execution lifecycle and how `run.ts` maintains a "stateless" frontend for a stateful browser backend.
*   **Driver Layer (Section 3):** Deep dive into how the runtime interacts with the DOM, resolves elements via the `RefMap` in `element-resolver.ts`, and simulates human input.
*   **Site Learnings (Section 4):** Learn how the `learning/` subsystem extends the agent's capabilities for specific domains like GitHub or Google.
*   **Agent Skills (Section 5):** Documentation on the `SKILL.md` file which serves as the "prompt engineering" interface for the agent.
*   **CI/CD & Build (Section 6):** Information on the `build.mjs` pipeline and automated testing suites using Node's built-in test runner.
*   **HTTP Utilities & Environment (Section 7):** Details on `http.ts` and environment variable configuration via `env.ts`.

---
**Sources:**
* [README.md:1-105]()
* [AGENTS.md:1-60]()
* [CONTRIBUTING.md:1-180]()
* [.github/workflows/ci.yml:1-30]()

---

