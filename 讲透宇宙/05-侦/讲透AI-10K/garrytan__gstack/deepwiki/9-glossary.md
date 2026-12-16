<!-- source: DeepWiki mcp.deepwiki.com · repo garrytan/gstack · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [BROWSER.md](BROWSER.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SKILL.md](SKILL.md)
- [VERSION](VERSION)
- [browse/SKILL.md](browse/SKILL.md)
- [browse/src/browser-manager.ts](browse/src/browser-manager.ts)
- [browse/src/cli.ts](browse/src/cli.ts)
- [browse/src/meta-commands.ts](browse/src/meta-commands.ts)
- [browse/src/read-commands.ts](browse/src/read-commands.ts)
- [browse/src/server.ts](browse/src/server.ts)
- [browse/src/write-commands.ts](browse/src/write-commands.ts)
- [browse/test/commands.test.ts](browse/test/commands.test.ts)
- [browse/test/server-factory.test.ts](browse/test/server-factory.test.ts)
- [docs/skills.md](docs/skills.md)
- [package.json](package.json)
- [setup](setup)
- [setup-browser-cookies/SKILL.md](setup-browser-cookies/SKILL.md)
- [ship/SKILL.md](ship/SKILL.md)
- [ship/SKILL.md.tmpl](ship/SKILL.md.tmpl)

</details>



This glossary defines the technical terms, codebase-specific jargon, abbreviations, and domain concepts used throughout the `gstack` project. It serves as a detailed reference for engineers and contributors to understand key abstractions, components, workflows, and implementation details, with pointers to relevant source files and line ranges.

---

## Core Concepts

### Skill
A **Skill** is a self-contained cognitive mode or persona for an AI host (e.g., Claude Code, Codex CLI). Each skill corresponds to a `SKILL.md` Markdown file describing its system prompt, triggers, allowed tools, and workflow instructions. Skills enable specialized workflows like browsing, code review, shipping, or planning.

- Skills are generated from `.tmpl` templates using the `scripts/gen-skill-docs.ts` pipeline, which applies host-specific and template resolvers to render final skill documents [scripts/gen-skill-docs.ts:2-85]().

- Tools allowed inside skills include CLI commands such as `Bash`, `Read`, `Write`, `Edit`, and interaction tools like `AskUserQuestion`.

- Example core skills: `/browse` (web automation, QA), `/review` (code review), `/ship` (release workflow) [ship/SKILL.md:5-15](), [browse/SKILL.md:5-15]().

Sources: [scripts/gen-skill-docs.ts:2-85](), [ship/SKILL.md:5-15](), [browse/SKILL.md:5-15](), [SKILL.md:2-25]()

### gstack Router
The top-level skill named `gstack` acts as a router that dispatches user requests to appropriate sub-skills based on intent, such as planning, review, QA, or security [SKILL.md:2-25](). This router skill reads session context during the preamble and adapts routing behavior accordingly.

Sources: [SKILL.md:2-25]()

### Aside
**Aside** is a macOS-based browser integration used by gstack to render local HTML or run browser skills in a real, user-visible browser instance with authenticated sessions. Aside is preferred on macOS 15+ for UI-related skills, with a fallback to the bundled headless Chromium engine if Aside is unavailable [lib/aside-render.ts:1-40]().

Sources: [lib/aside-render.ts:1-40]()

### Browse Daemon
The **Browse Daemon** is a persistent background process managing a Chromium browser instance through Playwright. It exposes an HTTP server built on Bun that listens for browse CLI commands, dispatches them to the browser, and manages state including console/network/dialog logs [browse/src/server.ts:1-70]().

- Automatically shuts down after a configured idle timeout (`BROWSE_IDLE_TIMEOUT`).

- Uses circular buffers for in-memory logs and asynchronously flushes them to disk.

- Supports port management, auth tokens, and session persistence [browse/src/server.ts:8-43]().

Sources: [browse/src/server.ts:1-100]()

### BrowserManager
`BrowserManager` is the core TypeScript class managing Playwright’s Chromium lifecycle. It handles launching the browser (headed or headless), managing page tabs, guarding tasks like navigation and interaction, dialog handling, stealth patching, reference maps for DOM elements, and profile isolation [browse/src/browser-manager.ts:1-60](), [browse/src/server.ts:16]().

Sources: [browse/src/browser-manager.ts:1-60](), [browse/src/server.ts:16]()

### Snapshot/Ref (@eN/@cN)
A **Snapshot** is an accessibility-tree-based DOM state capture. It assigns stable references to DOM elements and containers using tags like `@e1`, `@e2` for elements, and `@c1` for containers. These references map back to Playwright `Locator` objects inside `BrowserManager` [browse/src/snapshot.ts:30-50]().

- This scheme allows skill prompts to refer to page elements semantically rather than raw selectors.

Sources: [browse/src/snapshot.ts:30-50]()

### AskUserQuestion (AUQ)
`AskUserQuestion` is a dedicated interaction tool allowing the agent to pause for user input, clarification, or confirmation to resolve workflow branches or gate progress.

- It has multiple variants (`mcp__*__AskUserQuestion`) depending on host integration.

- Recent fixes address a defer semantics bug on Claude Code v2.1.89+, ensuring question cards render and interaction fidelity is maintained [ship/SKILL.md:14](), [CHANGELOG.md:16-23]().

Sources: [ship/SKILL.md:14](), [CHANGELOG.md:16-23]()

### Plan Mode
A mode in Claude Code detected by the presence of `CLAUDE_PLAN_FILE` environment variable, indicating the agent is drafting a plan rather than executing changes immediately.

- Plan mode restricts side effects but allows operations that inform planning (e.g., browsing, reading files).

- When invoking skills during plan mode, skill workflows take full precedence, with `AskUserQuestion` resolving end-of-turn decisions [ship/SKILL.md:130-150]().

Sources: [ship/SKILL.md:130-150]()

### Carved Skills
Large complex skills (like `/ship`) are split into a slim skeleton skill file plus multiple auxiliary section files under a `sections/` directory, enhancing maintainability and testability [test/gen-skill-docs.test.ts:11-23]().

Sources: [test/gen-skill-docs.test.ts:11-23]()

### Catalog Trim
A skill generation mode applied at build time that truncates frontmatter descriptions to a single sentence and moves extension fields like triggers and voice aliases to the skill body, reducing verbosity in catalog outputs [scripts/gen-skill-docs.ts:110-130]().

Sources: [scripts/gen-skill-docs.ts:110-130]()

### gbrain
A semantic search and memory engine for gstack that stores and indexes project context, brand guidelines, prior plans, and codebase artifacts. It can be configured as:

- **Local PGLite**: An embedded local store more efficient for small projects.

- **MCP Remote Server**: A separate MCP server providing brain services via a thin client on the local machine.

- gbrain supports artifact sync, domain skills, trust policies, and transcript ingestion for persistent knowledge [scripts/gen-skill-docs.ts:40-57](), [CHANGELOG.md:40-41]().

Sources: [scripts/gen-skill-docs.ts:40-57](), [CHANGELOG.md:40-41]()

### PGLite
The lightweight local brain database implementation used by `gbrain` in embedded mode. It stores indexed code and artifacts for quick semantic search on the user machine without a remote server.

Sources: [scripts/gen-skill-docs.ts:44-57]()

### MCP (Memory Communication Protocol)
Protocol used for communication between the local gstack client and remote brain or skill services. MCP enables thin client mode for gbrain and messaging for skill invocations.

Sources: [scripts/gen-skill-docs.ts:40-57]()

### Brain Trust Policy
A policy system governing which artifacts, memories, and sync operations are trusted by the `gbrain` brain layer. It controls trust levels for external inputs and ensures the integrity of project knowledge.

Sources: [scripts/gen-skill-docs.ts:44-57]()

### Dual Voices
A cognitive pattern in planning skills such as `/plan-ceo-review` where the agent generates feedback under two personas—the "Claude" voice (product-focussed) and the "Codex" voice (engineering-focussed)—to synthesize comprehensive reviews [scripts/gen-skill-docs.ts:21-22]().

Sources: [scripts/gen-skill-docs.ts:21-22]()

### Review Army
A dispatch mechanism in the `/review` skill that sends multiple "specialist" sub-agents (review army members) focused on distinct domain checks (SQL injection, perf anti-patterns, migrations, etc.) to analyze a code diff rigorously [test/helpers/touchfiles.ts:43]().

Sources: [test/helpers/touchfiles.ts:43]()

### Continuous Checkpoint Mode
A mode, used particularly in `/ship`, where gstack periodically auto-saves git checkpoints during lengthy operations to avoid losing progress [ship/SKILL.md:120-130]().

Sources: [ship/SKILL.md:120-130]()

### Evidence Ledger
A persistent log of code review or QA evidence captured during runs of skills such as `/review` and `/ship`. It records final results, blockers, remarks, and timestamps for audit and reproducibility [ship/SKILL.md:100-110]().

Sources: [ship/SKILL.md:100-110]()

### Iron Law of Verification
A principle in gstack stating that a review or verification pass is valid only if the code under review remains unchanged during the pass. If fixes are made mid-pass, the review must restart [CHANGELOG.md:4-22]().

Sources: [CHANGELOG.md:4-22]()

### Slop Scan
A static analysis tool using `slop-scan` for identifying redundant, low-quality, or anti-pattern code. Its reports support operational self-improvement and refactor prioritization [CLAUDE.md:20-27]().

Sources: [CLAUDE.md:20-27]()

### Touchfiles
File dependency maps used by test runners to selectively execute only tests affected by code changes, improving CI throughput and developer feedback loop [test/helpers/touchfiles.ts:1-12]().

Sources: [test/helpers/touchfiles.ts:1-12]()

### Preamble
A standardized bash script run by every skill as a preamble to set runtime context, detect session kind, handle telemetry gates, setup onboarding, detect repo modes, and perform proactive config reading. It outputs status lines that drive skill workflows [ship/SKILL.md:33-145]().

Sources: [ship/SKILL.md:33-145](), [review/SKILL.md:33-145]()

### Host Config
Typed configuration objects representing the AI host environment (Claude, Codex, Factory, etc.), used to customize skill prompt generation and behavior via resolvers [hosts/index.ts:10-40]().

Sources: [hosts/index.ts:10-40]()

### Template Resolver
Functions in the `.tmpl` generation pipeline that rewrite or augment parts of skill templates during generation. They implement features like onboarding, brain context inject, plan mode gating, voice/adaptation, and carving large skills [scripts/resolvers/index.ts:10-60]().

Sources: [scripts/resolvers/index.ts:1-60]()

### One-Way Door
A classification for destructive or irreversible actions (e.g., resetting secrets) that demand explicit human confirmation due to their risk [CHANGELOG.md:33-38]().

Sources: [CHANGELOG.md:33-38]()

### Tripwire
Test cases constructed to verify safety guardrails by deliberately triggering edge behavior expected to fail, confirming guard implementation correctness [CHANGELOG.md:5-12]().

Sources: [CHANGELOG.md:5-12]()

### Conductor
A workspace and session manager layer that provides environment variable shims, port derivation, multi-workspace support, and restricts skill operations accordingly. It disables native `AskUserQuestion` calls for planning workflow orchestration, preferring prose briefs [CLAUDE.md:30-33](), [browse/src/server.ts:60-70]().

Sources: [CLAUDE.md:30-33](), [browse/src/server.ts:60-70]()

### Egress Receipt
A cryptographically hash-chained log at `~/.gstack/security/egress.jsonl` that records all data leaving the system for auditing compliance and security [lib/egress-receipt.ts:10-50]().

Sources: [lib/egress-receipt.ts:10-50]()

### CSO (Comprehensive Security Orchestration)
The subsystem responsible for vulnerability scanning, verification, admission, witness logging, and repair bundles in gstack. It integrates container and host security tools to enforce policies automatically [lib/cso/, cso/SKILL.md](). CSO manages native launchers, replay modes, and admission gates.

Sources: [lib/cso/], [cso/SKILL.md]()

### Repair Bundle
A special artifact created by CSO containing evidence, logs, patches, and diagnostics to fix or reproduce reported vulnerabilities. It supports triage and forensic workflows.

Sources: [lib/cso/], [cso/SKILL.md]()

### REMOTE_SLUG
An environment variable naming the current project uniquely in remote or containerized sessions. It disables workspace-local state and enables scoped tunnel commands for remote browse and pairing sessions [ship/SKILL.md:101-110](), [browse/src/server.ts:30-40]().

Sources: [ship/SKILL.md:101-110](), [browse/src/server.ts:30-40]()

### Dream Cycle
A background gbrain process that analyses the codebase to build call-graphs and summaries, supporting declarative project knowledge and situational reasoning [CHANGELOG.md:50-55]().

Sources: [CHANGELOG.md:50-55]()

### Proactive Suggestions
A system where gstack proactively proposes beneficial skills based on user context or detected needs, subject to configuration via preamble flags (`PROACTIVE`), gating explicit user consent before invoking sub-skills [ship/SKILL.md:60-70]().

Sources: [ship/SKILL.md:60-70]()

---

## Technical Diagrams

### From Natural Language Intent to Skill Invocation

```mermaid
flowchart LR
    UserInput["User Input (voice/text intent)"] -->|Skill router| GstackRouter["gstack (skill router)"]
    GstackRouter -->|Routes to| BrowseSkill["/browse Skill (browse/SKILL.md)"]
    GstackRouter -->|Routes to| ReviewSkill["/review Skill (review/SKILL.md)"]
    GstackRouter -->|Routes to| ShipSkill["/ship Skill (ship/SKILL.md)"]
    GstackRouter -->|Routes to| PlanSkill["Plan Skills (plan-ceo-review, plan-eng-review)"]
    GstackRouter -->|Routes to| CsoSkill["/cso Skill (security)"]

    %% Reference skill source files
    BrowseSkill ---|See| browse/SKILL.md
    ReviewSkill ---|See| review/SKILL.md
    ShipSkill ---|See| ship/SKILL.md
```

Sources: [SKILL.md:2-25](), [browse/SKILL.md:1-66](), [ship/SKILL.md:1-150]()

### Browser Command Execution Flow

```mermaid
flowchart LR
    User["User or Skill emits Browse CLI command"] --> CLI["browse CLI (`browse/dist/browse`)"]
    CLI --> Server["Browse Daemon HTTP Server (browse/src/server.ts)"]

    subgraph ServerLogic [Daemon internals]
        Server --> ReadHandler["Read Commands Handler (browse/src/read-commands.ts)"]
        Server --> WriteHandler["Write Commands Handler (browse/src/write-commands.ts)"]
        Server --> MetaHandler["Meta Commands Handler (browse/src/meta-commands.ts)"]
    end

    ReadHandler --> Playwright["Playwright API / BrowserManager"]
    WriteHandler --> Playwright
    MetaHandler --> BrowserManager["BrowserManager Class (browse/src/browser-manager.ts)"]

    BrowserManager --> Chromium["Chromium Instance (Playwright controlled)"]
```

Sources: [browse/src/server.ts:16-50](), [browse/src/read-commands.ts:1-40](), [browse/src/write-commands.ts:1-40](), [browse/src/meta-commands.ts:1-45](), [browse/src/browser-manager.ts:1-60]()

---

## Summary Table of Terms

| Term                  | Definition                                                                                     | Code Pointer                              |
|-----------------------|------------------------------------------------------------------------------------------------|------------------------------------------|
| Skill                 | Specialized AI cognitive mode with prompts, tools, triggers                                    | [scripts/gen-skill-docs.ts:2-85]()      |
| gstack router         | Top-level skill routing requests to specialized sub-skills                                    | [SKILL.md:2-25]()                        |
| Aside                 | macOS browser integration for UI skills                                                      | [lib/aside-render.ts:1-40]()             |
| Browse daemon         | Persistent Chromium daemon + Bun HTTP server                                                   | [browse/src/server.ts:1-100]()           |
| BrowserManager        | Manages Playwright browser lifecycle, tabs, refs, dialogs                                     | [browse/src/browser-manager.ts:1-60]()  |
| Snapshot/Ref (@eN/@cN) | Accessibility tree-based DOM element reference scheme                                        | [browse/src/snapshot.ts:30-50]()         |
| AskUserQuestion (AUQ) | Agent-human interaction tool for questions                                                    | [ship/SKILL.md:14](), [CHANGELOG.md:16-23]() |
| Plan Mode             | Conscious decision state to draft plans rather than immediate action                          | [ship/SKILL.md:130-150]()                 |
| Carved Skills         | Large skills split into skeleton plus section files                                           | [test/gen-skill-docs.test.ts:11-23]()    |
| Catalog Trim          | Shortened skill prompt generation mode                                                       | [scripts/gen-skill-docs.ts:110-130]()    |
| gbrain                | Project semantic search and memory engine                                                    | [scripts/gen-skill-docs.ts:40-57]()      |
| PGLite                | Embedded local brain database                                                                | [scripts/gen-skill-docs.ts:40-57]()      |
| MCP                   | Memory Communication Protocol for remote gbrain                                              | [scripts/gen-skill-docs.ts:40-57]()      |
| Brain Trust Policy    | Trust rules for artifacts in gbrain                                                          | [scripts/gen-skill-docs.ts:44-57]()      |
| Dual Voices           | Two-perspective cognitive syntheses in planning skills                                       | [scripts/gen-skill-docs.ts:21-22]()      |
| Review Army           | Specialist sub-agent dispatch system in /review skill                                        | [test/helpers/touchfiles.ts:43]()     |
| Continuous Checkpoint Mode | Auto git checkpoints during lengthy workflows                                            | [ship/SKILL.md:120-130]()                 |
| Evidence Ledger       | Audit log of review or QA evidence                                                           | [ship/SKILL.md:100-110]()                 |
| Iron Law of Verification | Review validity depends on unchanged code during the pass                                  | [CHANGELOG.md:4-22]()                    |
| Slop Scan             | Static code quality scan via slop-scan                                                      | [CLAUDE.md:20-27]()                      |
| Touchfiles            | File dependency maps used for diff-aware testing                                             | [test/helpers/touchfiles.ts:1-12]()      |
| Preamble              | Standard bash bootstrap for skills execution                                                 | [ship/SKILL.md:33-145]()                  |
| Host Config           | Typed AI host environment configs                                                           | [hosts/index.ts:10-40]()                  |
| Template Resolver     | Transform functions for skill prompt generation                                             | [scripts/resolvers/index.ts:1-60]()      |
| One-Way Door          | Destructive operation classification requiring confirmation                                 | [CHANGELOG.md:33-38]()                   |
| Tripwire              | Test case to verify guardrail failures                                                      | [CHANGELOG.md:5-12]()                    |
| Conductor             | Multi-workspace session and port manager                                                   | [CLAUDE.md:30-33](), [browse/src/server.ts:60-70]() |
| Egress Receipt        | Cryptographically hashed egress audit log                                                  | [lib/egress-receipt.ts:10-50]()           |
| CSO                   | Comprehensive Security Orchestration subsystem                                             | [lib/cso/], [cso/SKILL.md]()              |
| Repair Bundle         | CSO artifact for vulnerability repair                                                    | [lib/cso/], [cso/SKILL.md]()              |
| REMOTE_SLUG           | Environment variable identifying remote project scope                                     | [ship/SKILL.md:101-110](), [browse/src/server.ts:30-40]() |
| Dream Cycle           | Background gbrain process to build call-graphs and project summary                         | [CHANGELOG.md:50-55]()                   |
| Proactive Suggestions | Config-driven proactive skill invocation suggestions                                     | [ship/SKILL.md:60-70]()                    |

---

# References and Further Reading

- Skill Template System and Generation: `scripts/gen-skill-docs.ts`, `scripts/resolvers/`, `hosts/`
- Browse Daemon and BrowserManager: `browse/src/server.ts`, `browse/src/browser-manager.ts`
- Skills including `/ship`: `ship/SKILL.md`
- CSO Security Subsystem: `lib/cso/`, `cso/`
- Brain Layer: `scripts/gen-skill-docs.ts`, `CHANGELOG.md`
- Testing infrastructure: `test/helpers/touchfiles.ts`, `test/gen-skill-docs.test.ts`

This glossary page is final and has no child pages.

---

Sources:  
[SKILL.md:2-25](), [ship/SKILL.md:1-150](), [browse/SKILL.md:1-66](), [scripts/gen-skill-docs.ts:2-130](), [browse/src/server.ts:1-100](), [browse/src/browser-manager.ts:1-60](), [browse/src/snapshot.ts:30-50](), [test/gen-skill-docs.test.ts:11-23](), [scripts/resolvers/index.ts:1-60](), [CHANGELOG.md:4-38, 50-55](), [test/helpers/touchfiles.ts:1-43](), [lib/egress-receipt.ts:10-50](), [lib/cso/](), [cso/SKILL.md](), [CLAUDE.md:20-33](), [ship/SKILL.md:60-70,101-110]()