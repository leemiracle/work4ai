<!-- source: DeepWiki mcp.deepwiki.com · repo citrolabs/ego-lite · page 4 Site Learnings System · fetched 2026-11-19 -->

# Site Learnings System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package/ego-browser/src/learning/check-domain-learning.ts](package/ego-browser/src/learning/check-domain-learning.ts)
- [package/ego-browser/src/learning/index.test.mjs](package/ego-browser/src/learning/index.test.mjs)
- [package/ego-browser/src/learning/index.ts](package/ego-browser/src/learning/index.ts)

</details>



The Site Learnings System is a domain-aware knowledge layer that allows `ego-lite` to extend its core browser automation capabilities with site-specific "skills." By organizing knowledge into **Learning Packs**, the system provides agents with curated notes on site behavior, specialized DOM selectors, and custom tools (both Node-side and browser-side) tailored to specific domains like Google or X/Twitter.

## High-Level Architecture

The system operates by scanning a designated workspace for learning directories. When an agent navigates to a URL, the runtime identifies matching learning packs and injects their context into the execution environment.

### Site Learning Data Flow
This diagram illustrates how a URL triggers the loading of site-specific entities from the file system into the active agent context.

```mermaid
graph TD
    subgraph "Natural Language Space"
        URL["URL (e.g., google.com)"]
        Notes["Markdown Notes (Best Practices)"]
    end

    subgraph "Code Entity Space"
        DS["check-domain-learning.ts"]
        LM["LearningManifest (JSON)"]
        LRT["index.ts (Learning Runtime)"]
        BT["Browser Tools (.js)"]
        NT["Node Tools (.ts/.js)"]
        LC["LearnedContext Object"]
    end

    URL -->|urlHostname| DS
    DS -->|siteSkillsForUrl| LM
    LM -->|references| Notes
    LM -->|references| BT
    LM -->|references| NT
    LRT -->|loadLearnedContext| LC
    LC -->|includes| Notes
    LC -->|includes| NT
    LC -->|includes| BT
```
Sources: [package/ego-browser/src/learning/check-domain-learning.ts:42-65](), [package/ego-browser/src/learning/check-domain-learning.ts:106-132](), [package/ego-browser/src/learning/index.ts:46-118]()

### Tool Execution Flow
This diagram maps the transition from an agent's request to the execution of site-specific code.

```mermaid
graph LR
    subgraph "Code Entity Space"
        Agent["Agent Script"]
        RT["index.ts"]
        NT["Node Tool Function"]
        BT["Browser Tool Source"]
        Tab["Browser Tab (CDP)"]
    end

    Agent -->|runNodeSiteTool| RT
    RT -->|dynamic import| NT
    NT -->|returns| Agent

    Agent -->|runBrowserTool| RT
    RT -->|loadBrowserToolSource| BT
    BT -->|wrapBrowserTool| RT
    RT -->|evaluate| Tab
```
Sources: [package/ego-browser/src/learning/index.ts:145-176](), [package/ego-browser/src/learning/index.ts:178-196]()

## Core Components

### 1. Learning Packs
A Learning Pack is a directory containing a `manifest.json` and associated assets. These packs are stored in the `learnings/` subdirectory of the agent workspace [package/ego-browser/src/learning/check-domain-learning.ts:67-71]().
*   **Notes**: Markdown files in a `notes/` subdirectory providing domain-specific guidance and selector hints [package/ego-browser/src/learning/index.ts:120-129]().
*   **Tools**: Custom functions categorized as `nodeTools` (executed in the Node process) or `browserTools` (injected and executed in the browser tab) [package/ego-browser/src/learning/check-domain-learning.ts:28-29]().

### 2. Runtime Discovery and Loading
The system uses `siteSkillsForUrl` to find learning packs whose domain patterns match the current browser state [package/ego-browser/src/learning/check-domain-learning.ts:106-132](). The `loadLearnedContext` function aggregates these into a `LearnedContext` object containing all applicable notes and tool signatures, including their `returns` schema [package/ego-browser/src/learning/index.ts:46-118](), [package/ego-browser/src/learning/index.test.mjs:9-74]().

### 3. Tool Execution
Tools are dynamically loaded and executed based on their type:
*   **Node Tools**: Loaded via dynamic `import()` with a cache-busting timestamp and executed with access to the helper context `ctx` [package/ego-browser/src/learning/index.ts:160-175]().
*   **Browser Tools**: Read as source code strings, wrapped in an IIFE via `wrapBrowserTool` to pass arguments, and dispatched to the browser for evaluation [package/ego-browser/src/learning/index.ts:178-196]().

## System Integration

The Site Learnings System is integrated into the `ego-browser` execution loop, allowing agents to query what they "know" about a site before interacting with it.

| Feature | Description | Code Pointer |
| :--- | :--- | :--- |
| **Manifest Schema** | Defines domains, notes, and tool signatures (args/returns). | [package/ego-browser/src/learning/check-domain-learning.ts:23-30]() |
| **Domain Matching** | Supports exact matches and wildcard subdomains (e.g., `*.google.com`). | [package/ego-browser/src/learning/check-domain-learning.ts:202-211]() |
| **Validation** | Ensures manifests and tool paths follow the required schema and safety constraints. | [package/ego-browser/src/learning/index.ts:21-25]() |
| **Tool Signatures** | Provides agents with usage examples for both tool types. | [package/ego-browser/src/learning/index.ts:84-107]() |

## Sub-Pages

For detailed technical specifications and implementation details, refer to the following child pages:

### [Learning Pack Runtime: Discovery, Loading, and Validation](#4.1)
Covers the internal mechanics of `check-domain-learning.ts` and `index.ts`. Explains the `LearningManifest` schema, how domain matching is performed, the distinction between `nodeTools` and `browserTools`, and the validation logic used for CI/CD safety.

### [Bundled Site Learning Packs](#4.2)
Documents the reference implementations for Google and X/Twitter. Provides a guide on how to structure a new learning pack, including pattern matching for domains and organizing notes for maximum agent utility.

Sources: [package/ego-browser/src/learning/check-domain-learning.ts:1-227](), [package/ego-browser/src/learning/index.ts:1-216](), [package/ego-browser/src/learning/index.test.mjs:1-74]()

---

