<!-- source: DeepWiki mcp.deepwiki.com · repo jackwener/OpenCLI · page 4 AI Agents and Skills · fetched 2026-11-13 -->

# AI Agents and Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/design/browser-agent-runtime.md](docs/design/browser-agent-runtime.md)
- [docs/design/mercury-fix-mvp.md](docs/design/mercury-fix-mvp.md)
- [extension/manifest.json](extension/manifest.json)
- [extension/package-lock.json](extension/package-lock.json)
- [extension/package.json](extension/package.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [skills/opencli-adapter-author/SKILL.md](skills/opencli-adapter-author/SKILL.md)
- [skills/opencli-adapter-author/references/adapter-template.md](skills/opencli-adapter-author/references/adapter-template.md)
- [skills/opencli-adapter-author/references/api-discovery.md](skills/opencli-adapter-author/references/api-discovery.md)
- [skills/opencli-adapter-author/references/coverage-matrix.md](skills/opencli-adapter-author/references/coverage-matrix.md)
- [skills/opencli-adapter-author/references/deep-recon.md](skills/opencli-adapter-author/references/deep-recon.md)
- [skills/opencli-adapter-author/references/site-memory.md](skills/opencli-adapter-author/references/site-memory.md)
- [skills/opencli-adapter-author/references/site-memory/gmail.md](skills/opencli-adapter-author/references/site-memory/gmail.md)
- [skills/opencli-adapter-author/references/site-recon.md](skills/opencli-adapter-author/references/site-recon.md)
- [skills/opencli-adapter-author/references/strategy-selection.md](skills/opencli-adapter-author/references/strategy-selection.md)
- [skills/opencli-adapter-author/references/success-rate-pitfalls.md](skills/opencli-adapter-author/references/success-rate-pitfalls.md)
- [skills/opencli-adapter-author/references/typed-errors.md](skills/opencli-adapter-author/references/typed-errors.md)
- [skills/opencli-autofix/SKILL.md](skills/opencli-autofix/SKILL.md)
- [skills/opencli-browser/SKILL.md](skills/opencli-browser/SKILL.md)
- [src/browser/base-page.test.ts](src/browser/base-page.test.ts)
- [src/browser/base-page.ts](src/browser/base-page.ts)
- [src/browser/network-cache.ts](src/browser/network-cache.ts)
- [src/browser/network-request.test.ts](src/browser/network-request.test.ts)
- [src/browser/network-request.ts](src/browser/network-request.ts)
- [src/cli.test.ts](src/cli.test.ts)
- [src/cli.ts](src/cli.ts)
- [src/help.test.ts](src/help.test.ts)
- [src/help.ts](src/help.ts)

</details>



## Purpose and Scope

This page outlines how OpenCLI serves AI agents through installable skills, a standardized JSON command contract, and a generic browser primitive surface. This architecture replaces the former exploration and synthesis pipeline with a direct, evidence-driven interaction model. 

For detailed reference material, see the following child pages:
- [Browser Primitive Command Reference](#4.1) — Detailed usage of `opencli browser` primitives, routing, and flags.
- [Agent Skills Catalog](#4.2) — Bundled skills in `skills/` for browser operation, adapter authoring, and self-repair.
- [Site Recon and Memory](#4.3) — Modern site recon flows using static analysis, network capture, and persistent site knowledge.

---

## Agent Command Contract and Integration

OpenCLI is designed from the ground up to be consumed by autonomous AI agents and automated pipelines. Every command adheres to a strict JSON contract: successful executions return `{ "ok": true, "data": ... }`, while failures return `{ "ok": false, "error": { "code", "message", "hint", ... } }` accompanied by a non-zero exit code [CHANGELOG.md:10-10]().

To interact with OpenCLI, agents rely on bundled skill definitions exposed via `opencli skills list` and `opencli skills read` [src/cli.ts:62-97](), packaged directly inside the npm distribution [package.json:35-35]().

### Natural Language Space to Code Entity Space: Agent Execution Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        AgentGoal["Agent Task Request"]
        SkillGuide["Skill Instructions (SKILL.md)"]
        CLICommand["CLI Command Invocation"]
    end

    subgraph "Code Entity Space"
        MainScript["src/main.ts"]
        CreateProgram["createProgram() [src/cli.ts:48]"]
        BrowserCmds["registerBrowserCommands() [src/commands/browser.ts]"]
        JsonOutput["emitResult() / emitFailure() [src/command-output.ts]"]
    end

    AgentGoal --> SkillGuide
    SkillGuide --> CLICommand
    CLICommand --> MainScript
    MainScript --> CreateProgram
    CreateProgram --> BrowserCmds
    BrowserCmds --> JsonOutput
```

*Sources:* [src/cli.ts:48-97](), [src/command-output.ts](), [skills/opencli-browser/SKILL.md:1-31]()

---

## The Generic `opencli browser` Primitive Surface

Instead of requiring pre-written site adapters for every target, OpenCLI provides a comprehensive generic browser automation surface under `opencli browser`. This surface allows agents to drive Chrome instances directly via the Browser Bridge extension and local daemon.

Key capabilities include:
- **Navigation & Inspection**: `opencli browser open`, `state --diagnostics`, `get`, `find`, and `extract`.
- **Interaction**: `opencli browser click`, `type`, `fill`, `select`, `keys`, `scroll`, and `wait`.
- **Advanced Control**: Tab lease routing (`--session`, `--tab`), frame traversal (`--frame`), network inspection (`network --static`), and direct native Chrome API calls (`chrome describe/call`).

For details, see [Browser Primitive Command Reference](#4.1).

---

## Agent Skills Catalog

OpenCLI bundles version-bound agent skills in the `skills/` directory [CHANGELOG.md:38-38](). These directories provide instructions and references for specific agent workflows:
- **`opencli-browser`**: Ad-hoc Chrome driving using an observe-act-observe loop [skills/opencli-browser/SKILL.md:1-51]().
- **`opencli-adapter-author`**: Structured workflow covering recon, discovery, authentication, decoding, and verification [skills/opencli-adapter-author/SKILL.md:1-40]().
- **`opencli-autofix`**: Self-repair protocols for repairing broken adapters or selectors [CHANGELOG.md:5-5]().
- **`opencli-usage` & `smart-search`**: General usage guidelines and capability lookups.

For details, see [Agent Skills Catalog](#4.2).

---

## Site Recon and Persistent Memory

The legacy exploration, cascade, synthesis, and code-generation pipeline has been replaced by a streamlined recon model. Agents use `opencli browser network --static` [CHANGELOG.md:20-20]() and `opencli browser state --diagnostics` to inspect page layout and compile endpoint evidence. Persistent site knowledge is stored locally under `~/.opencli/sites/<site>/`.

### Natural Language Space to Code Entity Space: Recon & Memory Subsystem

```mermaid
graph TD
    subgraph "Natural Language Space"
        ReconGoal["Analyze Target Site"]
        StaticAnalysis["Static AST Endpoint Discovery"]
        PersistentKnowledge["Saved Site Notes & Fixtures"]
    end

    subgraph "Code Entity Space"
        NetworkStatic["opencli browser network --static [src/commands/browser.ts]"]
        NetworkCache["networkCache / networkRequestsJs [src/browser/network-cache.ts]"]
        BasePageEval["BasePage.evaluate() [src/browser/base-page.ts]"]
        SiteDir["~/.opencli/sites/<site>/"]
    end

    ReconGoal --> NetworkStatic
    NetworkStatic --> NetworkCache
    NetworkCache --> BasePageEval
    BasePageEval --> SiteDir
    PersistentKnowledge --> SiteDir
```

*Sources:* [src/browser/base-page.ts:167-185](), [src/browser/network-cache.ts](), [skills/opencli-adapter-author/SKILL.md:20-30]()

For details, see [Site Recon and Memory](#4.3).

---

