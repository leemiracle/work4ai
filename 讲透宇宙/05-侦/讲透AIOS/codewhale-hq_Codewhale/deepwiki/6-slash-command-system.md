<!-- source: DeepWiki mcp.deepwiki.com · repo codewhale-hq/Codewhale · page 6 Slash Command System · fetched 2026-11-16 -->

# Slash Command System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/command-contract/src/facets.rs](crates/command-contract/src/facets.rs)
- [crates/command-contract/src/handler.rs](crates/command-contract/src/handler.rs)
- [crates/command-contract/src/lib.rs](crates/command-contract/src/lib.rs)
- [crates/command-contract/src/tests.rs](crates/command-contract/src/tests.rs)
- [crates/tui/src/commands/contract.rs](crates/tui/src/commands/contract.rs)
- [crates/tui/src/commands/groups/session/control_test_support.rs](crates/tui/src/commands/groups/session/control_test_support.rs)
- [crates/tui/src/commands/groups/session/mod.rs](crates/tui/src/commands/groups/session/mod.rs)
- [crates/tui/src/commands/groups/session/relay.rs](crates/tui/src/commands/groups/session/relay.rs)
- [crates/tui/src/commands/groups/session/remote_control.rs](crates/tui/src/commands/groups/session/remote_control.rs)
- [crates/tui/src/commands/groups/session/remote_env.rs](crates/tui/src/commands/groups/session/remote_env.rs)
- [crates/tui/src/commands/groups/session/rename.rs](crates/tui/src/commands/groups/session/rename.rs)
- [crates/tui/src/commands/groups/session/resume.rs](crates/tui/src/commands/groups/session/resume.rs)
- [crates/tui/src/commands/groups/session/session.rs](crates/tui/src/commands/groups/session/session.rs)
- [crates/tui/src/commands/groups/session/title.rs](crates/tui/src/commands/groups/session/title.rs)
- [crates/tui/src/commands/mod.rs](crates/tui/src/commands/mod.rs)
- [crates/tui/src/remote_control.rs](crates/tui/src/remote_control.rs)
- [crates/tui/src/tui/ui/dispatch.rs](crates/tui/src/tui/ui/dispatch.rs)

</details>



The Codewhale slash command system provides a modular, contract-based command framework inspired by Codex-rs [crates/tui/src/commands/mod.rs:1-7]. Commands are categorized into logical groups (`core`, `config`, `session`, `memory`, `skills`, `plugins`, `utility`), managed through a central registry [crates/tui/src/commands/mod.rs:116-128](), and decoupled from concrete TUI state via least-authority capability facets [crates/command-contract/src/handler.rs:18-22].

This page serves as a high-level parent overview of the slash command framework architecture. 

- For details on command contracts, registration macros, capability bitmasks, facets, host adapters, and the migration manifest, see [Command Contract and Facets](#6.1).
- For a comprehensive catalog of core, config, session, memory, skills, plugins, and utility command groups and their behavior, see [Command Groups Reference](#6.2).

---

## Architecture Overview

Commands enter the system through user input in the TUI composer or headless entrypoints, where they are parsed and dispatched against a global `CommandRegistry` [crates/tui/src/commands/mod.rs:116-128]. Rather than binding handlers directly to concrete terminal types like `App`, contextual handlers receive a restricted bundle of independent capability facets (`CommandContexts`) [crates/tui/src/commands/contract.rs:11-22].

```mermaid
graph TD
    User([UserSlashInput]) --> TUI[TUIComposerOrRunner]
    TUI --> Registry[CommandRegistry]
    Registry --> Dispatch{CommandDispatch}
    Dispatch -->|Pure| PureHandler[PureFunctionHandler]
    Dispatch -->|Contextual| Envelope[CommandContexts]
    Envelope --> Facets[CommandCapabilityFacets]
    Facets --> HostAdapter[TUIHostProxyAdapter]
    HostAdapter --> AppState[ConcreteAppOrHostState]

    sub5["Sources: crates/tui/src/commands/mod.rs, crates/tui/src/commands/contract.rs"]
    style User fill:none,stroke:#000
    style Registry fill:none,stroke:#000
    style Envelope fill:none,stroke:#000
    style AppState fill:none,stroke:#000
```

Sources: [crates/tui/src/commands/mod.rs:1-128](), [crates/tui/src/commands/contract.rs:11-22]()

---

## Capability-Based Least Authority

To enforce security and maintain clear boundaries during the ongoing migration from legacy concrete handlers to portable command contracts, handlers explicitly declare their resource requirements using a bitmask [crates/command-contract/src/handler.rs:18-25]. The dispatcher uses these declarations to populate only the requested facet slots [crates/command-contract/src/handler.rs:18-22].

```mermaid
graph LR
    Command[CommandRegistration] --> Mask[CommandCapabilitiesBitmask]
    Mask -->|BitwiseUnion| Dispatcher[CommandDispatcher]
    Dispatcher -->|Populates| Slots[CommandContextsSlots]
    Slots -->|Example| SessionCtrl[CommandSessionControlContext]
    Slots -->|Example| Workspace[CommandWorkspaceContext]

    sub5["Sources: crates/command-contract/src/handler.rs"]
    style Command fill:none,stroke:#000
    style Mask fill:none,stroke:#000
    style Dispatcher fill:none,stroke:#000
    style Slots fill:none,stroke:#000
```

Sources: [crates/command-contract/src/handler.rs:18-125]()

---

## Command Groups Overview

Commands are partitioned into distinct functional groups. Each group encapsulates a specific operational domain within the terminal agent:

| Command Group | Scope & Purpose | Child Reference |
| :--- | :--- | :--- |
| **Core** | Fundamental session startup, constitution management, fleet bindings, and core diagnostics [crates/tui/src/commands/mod.rs:68-88]. | [Command Groups Reference](#6.2) |
| **Config** | Configuration settings, permissions, status observations, profiles, and secrets storage [crates/command-contract/src/handler.rs:89-103]. | [Command Groups Reference](#6.2) |
| **Session** | Session lifecycle (`/new`, `/save`, `/load`, `/fork`), compaction, renaming (`/rename`), remote control (`/rc`), and relay (`/relay`) [crates/tui/src/commands/groups/session/mod.rs:80-111]. | [Command Groups Reference](#6.2) |
| **Memory** | Note discovery, memory search, retrieval, and indexing operations. | [Command Groups Reference](#6.2) |
| **Skills** | Skill discovery, frontmatter evaluation, activation, and skill cache management. | [Command Groups Reference](#6.2) |
| **Plugins** | Plugin manifests, marketplace inspection, MCP server bindings, and extension tool registration. | [Command Groups Reference](#6.2) |
| **Utility** | Miscellaneous helpers, formatters, and quick-access diagnostic commands. | [Command Groups Reference](#6.2) |

Sources: [crates/tui/src/commands/mod.rs:68-88](), [crates/command-contract/src/handler.rs:89-103](), [crates/tui/src/commands/groups/session/mod.rs:80-111]()

---

