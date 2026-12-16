<!-- source: DeepWiki mcp.deepwiki.com · repo garrytan/gstack · page 6 Reference · fetched 2026-11-19 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BROWSER.md](BROWSER.md)
- [browse/src/browser-manager.ts](browse/src/browser-manager.ts)
- [browse/src/cli.ts](browse/src/cli.ts)
- [browse/src/meta-commands.ts](browse/src/meta-commands.ts)
- [browse/src/read-commands.ts](browse/src/read-commands.ts)
- [browse/src/server.ts](browse/src/server.ts)
- [browse/src/write-commands.ts](browse/src/write-commands.ts)
- [browse/test/commands.test.ts](browse/test/commands.test.ts)
- [browse/test/server-factory.test.ts](browse/test/server-factory.test.ts)

</details>



This page provides a high-level technical reference for the gstack system and its browse subsystem, serving as a gateway to detailed and comprehensive documentation. It introduces the core reference topics, linking to child pages that offer exhaustive coverage of commands, environment variables, configuration, and integrations.

gstack’s design centers around a modular stack of skills powered by specialized cognitive modes for Claude Code and other AI hosts. The reference ecosystem includes the persistent Chromium daemon (browse server), CLI utilities, multi-host skill overlays, state and security mechanisms, and telemetry pipelines.

---

## Technical Overview and System Component Map

At a high level, gstack’s core browse subsystem consists of three main layers:

- **CLI Layer:** Implements the `browse` command-line interface which interacts with the persistent Chromium daemon, managing lifecycle, health checks, and command dispatch.
- **Server Layer:** A Bun HTTP server routing commands to registered read/write/meta handlers by token-validated HTTP calls, managing browser state, logs, and security.
- **Browser Layer:** The `BrowserManager` class that orchestrates Playwright Chromium contexts, tabs, user sessions, and captures diagnostic buffers (console, network, dialogs).

The following diagram illustrates key system components and their code entity relationships, mapping from external entry points into internal command pipelines and browser control:

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["CLI: browse command<br/>browse/dist/browse"]
        SkillFile["SKILL.md.tmpl<br/>(Template source for skills)"]
    end
    
    subgraph "CLI Implementation (browse/src/cli.ts)"
        ResolveServer["resolveServerScript()"]
        StartServer["startServer()"]
        IsServerHealthy["isServerHealthy()"]
        ReadState["readState()"]
    end
    
    subgraph "Server Implementation (browse/src/server.ts)"
        BunServe["Bun.serve()"]
        CommandRouter["Command routing via handleFetchRequest()"]
        SanitizeSurrogates["sanitizeLoneSurrogates()"]
        TokenRegistry["token-registry.ts functions"]
    end
    
    subgraph "Commands Handling"
        ReadCommands["handleReadCommand()<br/>read-commands.ts"]
        WriteCommands["handleWriteCommand()<br/>write-commands.ts"]
        MetaCommands["handleMetaCommand()<br/>meta-commands.ts"]
        SnapshotCmd["handleSnapshot()<br/>snapshot.ts"]
    end
    
    subgraph "Browser Control (browse/src/browser-manager.ts)"
        BrowserManager["BrowserManager class"]
        Launch["launch()"]
        TabSession["TabSession class"]
    end
    
    subgraph "Observability (browse/src/buffers.ts)"
        ConsoleBuffer["consoleBuffer"]
        NetworkBuffer["networkBuffer"]
        DialogBuffer["dialogBuffer"]
    end
    
    subgraph "State & Logs"
        StateFile["<project>/.gstack/browse.json (config.stateFile)"]
        AuditLog["browse-audit.jsonl (audit log)"]
        StateDir[".gstack directory"]
    end
    
    CLI --> ResolveServer
    CLI --> StartServer
    CLI --> IsServerHealthy

    StartServer --> StateFile
    ReadState --> StateFile

    CLI --> BunServe
    BunServe --> CommandRouter

    CommandRouter --> ReadCommands
    CommandRouter --> WriteCommands
    CommandRouter --> MetaCommands
    CommandRouter --> SnapshotCmd

    ReadCommands --> BrowserManager
    WriteCommands --> BrowserManager
    MetaCommands --> BrowserManager
    SnapshotCmd --> BrowserManager

    BrowserManager --> Launch
    BrowserManager --> TabSession

    Launch --> ConsoleBuffer
    Launch --> NetworkBuffer
    Launch --> DialogBuffer

    CommandRouter --> AuditLog
    CommandRouter --> SanitizeSurrogates
    CommandRouter --> TokenRegistry

    SkillFile -.-> GenDocs["gen:skill-docs (scripts/gen-skill-docs.ts)"]
```

This architecture ensures strong separation of concerns, robust session management, and extensive observability for commands interacting with the Chromium daemon.

**Sources:**  
[browse/src/server.ts:1-150]()  
[browse/src/cli.ts:1-180]()  
[browse/src/browser-manager.ts:1-160]()  
[browse/src/commands.ts:1-51]()

---

## Command Routing and Category Mapping

The full suite of browse commands is centrally registered and described in `commands.ts` as sets of `READ_COMMANDS`, `WRITE_COMMANDS`, and `META_COMMANDS`. The server dispatches commands in HTTP handlers by referencing these sets and routing to category-specific handler functions:

| Category       | Handler Function       | Commands Group  | Implementation File               |
|----------------|-----------------------|-----------------|---------------------------------|
| **Read**       | `handleReadCommand()`  | `READ_COMMANDS` | browse/src/read-commands.ts      |
| **Write**      | `handleWriteCommand()` | `WRITE_COMMANDS`| browse/src/write-commands.ts     |
| **Meta**       | `handleMetaCommand()`  | `META_COMMANDS` | browse/src/meta-commands.ts      |
| **Snapshot**   | `handleSnapshot()`     | `snapshot`      | browse/src/snapshot.ts           |

### Command Types by Role

- **Read commands:** Extract page content and states non-destructively (e.g., `text`, `html`, `console`, `network`, `cookies`, `performance`).
- **Write commands:** Produce browser side-effects or navigations (e.g., `goto`, `click`, `fill`, `scroll`).
- **Meta commands:** Manage tabs, server lifecycle, screenshots, diffs, chaining, and domain-specific skill invocations.

The commands metadata (`COMMAND_DESCRIPTIONS`) enables help-text generation, aliasing, and consistent CLI usage.

**Sources:**  
[browse/src/commands.ts:13-51]()  
[browse/src/server.ts:17-22]()  
[browse/src/read-commands.ts:1-105]()  
[browse/src/write-commands.ts:132-137]()  
[browse/src/meta-commands.ts:1-50]()

---

## Snapshot System Integration

The snapshot subsystem provides a critical bridge between natural language references and code entities by assigning stable `@ref` identifiers to page elements. These references map accessibility tree nodes (via Playwright's accessibility snapshot) to in-browser locators usable in commands for precise targeting.

### Snapshot Flow

```mermaid
graph TD
    subgraph Snapshot generation (browse/src/snapshot.ts)
        HandleSnapshot["handleSnapshot()"]
        AccessibilitySnapshot["page.accessibility.snapshot()"]
        TreeProcessing["Process accessibility tree"]
        AssignRefs["Assign sequential @ref IDs"]
        StoreRefs["Store ref map in TabSession"]
    end

    subgraph Runtime resolution (browse/src/tab-session.ts)
        RefCommand["Command using @ref (e.g., click @e1)"]
        ResolveRef["TabSession.resolveRef()"]
        RefMapLookup["Lookup RefEntry in ref map"]
        Locator["Playwright Locator instance"]
    end

    StoreRefs --> RefMapLookup
    AccessibilitySnapshot --> TreeProcessing --> AssignRefs --> StoreRefs
    RefCommand --> ResolveRef --> Locator
```

This mechanism enables safe, scriptable referencing of page elements by stable identifiers (`@eN` for element, `@cN` for components), facilitating robust interaction scripting and evidence capture.

**Sources:**  
[browse/src/snapshot.ts:31-60]()  
[browse/src/browser-manager.ts:23-60]()

---

## Security, State, and Lifecycle Management

The gstack browse server enforces important security invariants and manages browser lifecycle:

| Feature / Concept      | Description / Implementation Details                                          |
|-----------------------|------------------------------------------------------------------------------|
| **Unicode surrogate sanitization** | Sanitizes out lone UTF-16 surrogates in page content to prevent JSON parse errors and LLM API issues. Implemented in `sanitize.ts`, wrapped in command responses. [browse/src/server.ts:79-94]() |
| **Token-based auth**   | Endpoint access is restricted by bearer tokens managed in `token-registry.ts`, supporting scoped tokens, root tokens and temporary keys. [browse/src/token-registry.ts:30-110]() |
| **Audit log**          | Persistent forensic logging of commands and browser events, configured via server startup options. [browse/src/server.ts:95-110]()  |
| **Idle shutdown**      | The server auto-shuts down after inactivity based on the configured `BROWSE_IDLE_TIMEOUT` (default 30 min). [browse/src/server.ts:8]() |
| **Path security**      | File read/write commands are restricted via whitelist directories and validations in `path-security.ts` to prevent unauthorized access. [browse/src/meta-commands.ts:130-151]() |
| **Chromium sandbox control** | The browser sandbox is disabled on Windows or root/CI/container Linux to maintain compatibility, controlled in `browser-manager.ts`. [browse/src/browser-manager.ts:80-100]() |

These layers ensure safe operation inside heterogeneous environments with precise lifecycle and crash management, including exit on Chromium disconnection and automatic restart by the CLI.

**Sources:**  
[browse/src/server.ts:79-110]()  
[browse/src/token-registry.ts:30-110]()  
[browse/src/meta-commands.ts:130-151]()  
[browse/src/browser-manager.ts:80-100]()

---

## Skill Template and Documentation Pipeline

gstack’s skills are authored in `.tmpl` templates that produce consistent skill markdown (`SKILL.md`) files for multiple AI hosts. This templating system guarantees skill instructions stay in sync across hosts like Claude, Codex, OpenClaw, and others.

```mermaid
graph TD
    TmplSource["SKILL.md.tmpl (template source)"]
    GenDocs["Skill generation script (scripts/gen-skill-docs.ts)"]
    CmdRegistry["Command Registry (browse/src/commands.ts)"]
    HostConfigs["Host configuration (hosts/ directory)"]
    TemplateResolvers["Template resolvers (scripts/resolvers/)"]
    GeneratedSkill["Generated SKILL.md"]
    Agents["Consumption by AI hosts (Claude, Codex, OpenClaw, etc)"]

    TmplSource --> GenDocs
    GenDocs --> CmdRegistry
    GenDocs --> HostConfigs
    GenDocs --> TemplateResolvers
    TemplateResolvers --> GeneratedSkill
    GeneratedSkill --> Agents
```

This pipeline centrally coordinates command descriptions, host-specific overlays, and preamble resolutions to consistently deploy skill logic to overlapping AI environments.

**Sources:**  
[browse/SKILL.md.tmpl:1-25]()  
[browse/src/commands.ts:90-120]()  
[scripts/gen-skill-docs.ts:1-50]()

---

## Navigating to Child Pages

This parent "Reference" page covers the system-level organization and maps concepts to code artifacts. For complete details on each topic, consult the dedicated child pages below:

- See **[Command Reference](#6.1)** for an exhaustive list and documentation of every browse command, its syntax, flags, and usage patterns.

- Consult **[Environment Variables](#6.2)** for the definitive catalog of environment variables configuring gstack and the browse subsystem, including port overrides, root and binary paths, and API keys.

- Review **[Multi-Workspace Configuration](#6.3)** to understand workspace isolation, port derivation, integration with CONDUCTOR_PORT, and how multiple sessions coexist safely with project-scoped state.

- Explore **[Telemetry & Analytics](#6.4)** for the complete telemetry pipeline: local logging, Supabase backend integration, community participation mode, and how the analytics dashboard correlates usage data.

- Check **[CLI Utilities Reference](#6.5)** for detailed documentation on all `bin/` utilities supporting configuration, reviews, analytics, versioning, and more.

- Read **[Multi-Host Support](#6.6)** to learn how gstack generates and manages skills for varied AI hosts, supports model overlays, and implements path and tool rewrites.

- See **[gbrain Integration](#6.7)** for the gbrain semantic search and memory layer, domain skill integration, artifact ingestion, trust policy enforcement, and the CLAUDE.md guidance block.

- Lastly, **[Document & Diagram Tooling](#6.8)** details the rendering architectures and skills that generate PDFs, diagrams, and orchestrate document releases.

---

By integrating these foundational concepts, command implementations, and security controls, gstack achieves a carefully layered system that supports complex browser automation, AI cognition, and workspace management with robust tooling and observability.

**Sources:**

- [browse/src/server.ts:1-128]()  
- [browse/src/cli.ts:1-179]()  
- [browse/src/browser-manager.ts:1-142]()  
- [browse/src/commands.ts:1-51]()  
- [browse/src/read-commands.ts:1-175]()  
- [browse/src/write-commands.ts:1-140]()  
- [browse/src/meta-commands.ts:1-160]()  
- [browse/src/snapshot.ts:1-65]()  
- [browse/src/tab-session.ts:1-60]()  
- [browse/SKILL.md.tmpl:1-25]()  
- [scripts/gen-skill-docs.ts:1-50]()

---

