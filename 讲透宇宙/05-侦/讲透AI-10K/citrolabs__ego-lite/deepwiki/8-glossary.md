<!-- source: DeepWiki mcp.deepwiki.com · repo citrolabs/ego-lite · page 8 Glossary · fetched 2026-11-19 -->

# Glossary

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
- [package/ego-browser/src/browser-runtime.test.mjs](package/ego-browser/src/browser-runtime.test.mjs)
- [package/ego-browser/src/ego-errors.test.mjs](package/ego-browser/src/ego-errors.test.mjs)
- [package/ego-browser/src/ego-errors.ts](package/ego-browser/src/ego-errors.ts)
- [package/ego-browser/src/helpers.ts](package/ego-browser/src/helpers.ts)
- [skills/ego-browser/SKILL.md](skills/ego-browser/SKILL.md)

</details>



This glossary defines the core technical terms, domain concepts, and code entities used in the `ego-lite` project. It serves as a reference for onboarding engineers to understand the specialized vocabulary used in the codebase and documentation.

## Core Concepts

### Task Space
A **Task Space** is an isolated browsing context provided by the ego-browser. Unlike standard browser profiles, Task Spaces share the user's primary login state (cookies, sessions) but maintain independent tab sets and window states [skills/ego-browser/SKILL.md:61-63](). This allows an agent to work in a "background" workspace without interfering with the user's active tabs [README.md:20-23]().

### Space Control Protocol
A coordination mechanism ensuring that only one actor (the AI agent or the human user) interacts with a Task Space at a time [skills/ego-browser/SKILL.md:75-76]().
*   **Handoff**: The agent relinquishes control to the user (e.g., for solving a CAPTCHA) using `handOffTaskSpace` [skills/ego-browser/SKILL.md:36-36]().
*   **Takeover**: The agent regains control after user intervention using `takeOverTaskSpace` [skills/ego-browser/SKILL.md:36-36]().
*   **Hard Stop**: A state where the user has taken control, resulting in an `EGO_TASK_SPACE_USER_IN_CONTROL` error. The agent must not retry until explicitly asked to continue [package/ego-browser/src/ego-errors.ts:57-64]().

### Heredoc Execution
The primary interface for agents to interact with the browser. Agents emit a Bash "heredoc" containing JavaScript, which is piped into the `ego-browser` CLI. Each heredoc runs in a fresh Node.js process where all helper functions are pre-injected into the global scope [skills/ego-browser/SKILL.md:15-15]().

### Site Learning (Skill)
A domain-specific knowledge pack. It contains `notes` (markdown files with site-specific tips) and `tools` (reusable JavaScript functions for specific site actions). These are discovered and loaded via the `learning` module [package/ego-browser/src/helpers.ts:19-25]().

**Sources:** [README.md:20-23](), [skills/ego-browser/SKILL.md:15-79](), [package/ego-browser/src/ego-errors.ts:57-64](), [package/ego-browser/src/helpers.ts:19-25]()

---

## Technical Terms & Code Entities

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **`globalThis.ego`** | The bridge object exposed by the Chromium runtime to the Node.js process, providing CDP transport and task space management. | [package/ego-browser/src/helpers.ts:108-109]() |
| **`RefMap`** | A data structure mapping short numeric IDs (e.g., `@1`) to backend browser nodes, roles, and names. | [AGENTS.md:17-17]() |
| **`backendNodeId`** | A unique identifier for a DOM node used by the Chrome DevTools Protocol (CDP) that persists across some DOM mutations. | [AGENTS.md:17-17]() |
| **`snapshotText`** | A high-level helper that generates a semantic, text-based representation of the page for LLM consumption. | [skills/ego-browser/SKILL.md:38-38]() |
| **`cliLog`** | The canonical output function used inside agent scripts to return data to the terminal. | [skills/ego-browser/SKILL.md:48-48]() |
| **`browserFetch`** | An HTTP request helper that executes *inside* the browser page context, inheriting the user's cookies and auth headers. | [package/ego-browser/src/helpers.ts:101-101]() |
| **`serverFetch`** | An HTTP request helper that executes from the Node.js process, bypassing browser-side cookies. | [package/ego-browser/src/helpers.ts:101-101]() |
| **`EgoErrorCode`** | Stable error codes emitted by native bindings (e.g., `EGO_TASK_SPACE_NOT_FOUND`) used for programmatic branching. | [package/ego-browser/src/ego-errors.ts:21-37]() |
| **`drainEvents`** | Consumes and returns the async event queue produced by the page (navigation, network, etc.). | [skills/ego-browser/SKILL.md:53-53]() |

**Sources:** [package/ego-browser/src/helpers.ts:101-109](), [AGENTS.md:17-17](), [skills/ego-browser/SKILL.md:38-53](), [package/ego-browser/src/ego-errors.ts:21-37]()

---

## System Architecture Diagrams

### From Natural Language to Code Execution
This diagram illustrates how an agent's intent (Natural Language) is transformed into browser actions through specific code entities.

"Agent Script to Browser Action Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Click the Login button'"]
    end

    subgraph "Code Entity Space (Node.js Runtime)"
        B["Heredoc Stdin"] --> C["runMain() in run.ts"]
        C --> D["click() helper in helpers.ts"]
        D --> E["pointer.click() in driver/pointer.ts"]
        E --> F["browserCdp() in browser-runtime.ts"]
    end

    subgraph "Browser Space (Chromium)"
        F --> G["globalThis.ego.sendCDPMessage"]
        G --> H["Input.dispatchMouseEvent"]
    end

    A -.->|Transpiled by Agent| B
```
**Sources:** [package/ego-browser/src/helpers.ts:30-30](), [package/ego-browser/src/browser-runtime.test.mjs:32-47](), [CONTRIBUTING.md:141-173]()

### Element Resolution & The RefMap
This diagram shows how the system resolves a semantic reference (like `@5`) back to a physical element in the browser.

"Semantic Ref to Physical Node Resolution"
```mermaid
graph LR
    subgraph "Agent Context"
        Ref["'@5'"]
    end

    subgraph "RefMap Logic"
        Ref --> Parse["parseRef() in element-resolver.ts"]
        Parse --> Lookup["RefMap lookup in ref-state.ts"]
    end

    subgraph "Resolution Strategy"
        Lookup -->|Backend ID| StrategyA["DOM.getBoxModel via backendNodeId"]
        Lookup -->|Stale Fallback| StrategyB["AX Tree Search via Role/Name"]
    end

    subgraph "CDP Transport"
        StrategyA --> Transport["browserCdp() in browser-runtime.ts"]
        StrategyB --> Transport
    end

    Transport --> Result["Physical X,Y Coordinates"]
```
**Sources:** [AGENTS.md:16-17](), [CONTRIBUTING.md:46-46](), [package/ego-browser/src/browser-runtime.test.mjs:13-15]()

---

## Error Handling Contracts

The system distinguishes between **routable obstacles** and **hard stops**. The `resolveEgoError` function ensures that agents receive consistent messaging regardless of the underlying binding error shape [package/ego-browser/src/ego-errors.ts:93-112]().

| Code | Type | Meaning | Agent Action |
| :--- | :--- | :--- | :--- |
| `EGO_TASK_SPACE_USER_IN_CONTROL` | Hard Stop | User clicked a tab or took control. | Pause; wait for `takeOverTaskSpace()`. |
| `EGO_TASK_SPACE_INACTIVE` | Hard Stop | User ended the task space. | Pause; wait for `claimTaskSpace()`. |
| `EGO_OPERATION_FAILED` | Obstacle | Generic CDP or DOM failure. | Retry or report error. |
| `EGO_INVALID_ARGUMENT` | Obstacle | Script passed bad data to a helper. | Fix script and retry. |
| `EGO_SNAPSHOT_FAILED` | Obstacle | Kernel-level snapshot failure. | Retry or check page state. |

**Sources:** [package/ego-browser/src/ego-errors.ts:48-65](), [package/ego-browser/src/ego-errors.ts:123-128](), [package/ego-browser/src/ego-errors.ts:21-37]()