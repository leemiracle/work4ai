<!-- source: DeepWiki mcp.deepwiki.com · repo musistudio/claude-code-router · page 7 Agent Configuration · fetched 2026-11-19 -->

# Agent Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/en/configuration/profiles.md](docs/src/content/docs/en/configuration/profiles.md)
- [docs/src/content/docs/en/guides.md](docs/src/content/docs/en/guides.md)
- [docs/src/content/docs/en/guides/agent-profile.md](docs/src/content/docs/en/guides/agent-profile.md)
- [docs/src/content/docs/en/guides/provider.md](docs/src/content/docs/en/guides/provider.md)
- [docs/src/content/docs/zh/guides.md](docs/src/content/docs/zh/guides.md)
- [docs/src/content/docs/zh/guides/agent-profile.md](docs/src/content/docs/zh/guides/agent-profile.md)
- [docs/src/content/docs/zh/guides/provider.md](docs/src/content/docs/zh/guides/provider.md)
- [packages/core/src/profiles/launch-core.ts](packages/core/src/profiles/launch-core.ts)
- [packages/core/test/unit/profiles/profile-launch-core.test.mjs](packages/core/test/unit/profiles/profile-launch-core.test.mjs)
- [packages/ui/src/pages/home/components/profiles.tsx](packages/ui/src/pages/home/components/profiles.tsx)
- [packages/ui/src/pages/home/shared/profiles.ts](packages/ui/src/pages/home/shared/profiles.ts)
- [packages/ui/test/component/profiles.test.tsx](packages/ui/test/component/profiles.test.tsx)

</details>



Agent Configuration in Claude Code Router (CCR) provides a unified system for managing AI agent profiles. It allows users to define how tools like **Claude Code**, **Codex**, **OpenCode**, **Grok CLI**, **Kimi CLI**, **ZCode**, and **WorkBuddy** connect to LLM providers through the CCR gateway, managing environment variables, configuration files, and launch parameters [packages/core/src/contracts/app.ts:38-60]().

> For deep technical details, check the child pages:
> - [Agent Profiles and Launch Service](#7.1) — ProfileConfig schema, applyProfileConfig, effect scopes, entry modes, and launch-core/launch-service.
> - [Claude Code Integration](#7.2) — CLAUDE_CONFIG_DIR isolation, settings.json managed blocks, and ToolHub MCP injection.
> - [Codex and ZCode Integration](#7.3) — Codex/ZCode profiles, .codex/config.toml managed blocks, and multi-agent bridges.
> - [Claude App Gateway](#7.4) — Claude Desktop App integration, gateway model routes, and CDP injection.
> - [Other Agents: OpenCode, Grok, Kimi, Pi, Kilo](#7.5) — Profile configuration for remaining supported agents.

## Profile Architecture and Scopes

The system centers around the `ProfileConfig` entity, which defines the agent type, target model, entry mode (`cli`, `app`, or `auto`), and effect scope (`ccr` vs `system`) [packages/core/src/contracts/app.ts:38-60](). Profiles are managed via UI components like `ProfileView` [packages/ui/src/pages/home/components/profiles.tsx:53-79]() and validated using helper utilities in `packages/ui/src/pages/home/shared/profiles.ts` [packages/ui/src/pages/home/shared/profiles.ts:75-117]().

### Natural Language to Code Entity Mapping
```mermaid
flowchart TD
    subgraph "Natural Language Space (User Intent)"
        INTENT_CLAUDE[""Use Claude Code with DeepSeek""]
        INTENT_APP[""Open Claude Desktop via CCR""]
        INTENT_ZCODE[""Launch ZCode Profile""]
    end

    subgraph "Code Entity Space (CCR Internals)"
        PC[""ProfileConfig (contracts/app.ts)""]
        EPS[""enforceSingleEnabledGlobalProfilePerAgent (contracts/app.ts)""]
        CCDE[""CLAUDE_CODE_DEFAULT_ENV (contracts/app.ts)""]
        CM[""CodexProfileConfigFormat (contracts/app.ts)""]
    end

    INTENT_CLAUDE --> PC
    INTENT_APP --> CCDE
    INTENT_ZCODE --> CM

    PC --> EPS
    EPS -- "agent: 'claude-code'" --> CCDE
    EPS -- "agent: 'codex'" --> CM
```
Sources: [packages/core/src/contracts/app.ts:7-17](), [packages/core/src/contracts/app.ts:38-60](), [packages/ui/src/pages/home/shared/profiles.ts:13-16]()

For details on profile schemas, validation rules, effect scopes, and single-enabled-global-profile enforcement, see [Agent Profiles and Launch Service](#7.1).

## Multi-Instance and Launch Mechanics

CCR supports running multiple isolated instances of agents through directory isolation and dedicated wrapper scripts [packages/core/src/profiles/launch-core.ts:104-133](). Every `ProfileConfig` has a unique `id` used to separate configuration paths. The `buildProfileLaunchPlan` function constructs the execution plan, environment variables, and CLI arguments for each agent surface [packages/core/src/profiles/launch-core.ts:104-133]().

### Agent Launch Flow
```mermaid
flowchart LR
    subgraph "CCR Desktop / CLI"
        UI[""ProfileView (profiles.tsx)""]
        CLI[""ccr launch command""]
    end

    subgraph "Configuration Management"
        PLAN[""buildProfileLaunchPlan (launch-core.ts)""]
        ISOLATION[""ccrManagedProfileDir (launch-core.ts)""]
    end

    subgraph "Operating System"
        WRAPPER[""Launch Wrapper Script""]
        AGENT_PROC[""Agent Process (Claude/Codex/ZCode)""]
    end

    UI -- "Play Button (App)" --> PLAN
    CLI -- "Terminal Icon (CLI)" --> PLAN
    PLAN --> ISOLATION
    ISOLATION --> WRAPPER
    WRAPPER --> AGENT_PROC
```
Sources: [packages/core/src/profiles/launch-core.ts:104-133](), [packages/ui/src/pages/home/components/profiles.tsx:53-79]()

For details on launch services, process detection, and surface routing, see [Agent Profiles and Launch Service](#7.1).

## Supported Agent Integrations

CCR organizes integrations across major coding agents into distinct modules under core and UI packages:

- **Claude Code**: Configures `CLAUDE_CONFIG_DIR`, settings blocks, model overrides (`ANTHROPIC_MODEL`), and ToolHub MCP injection. For details, see [Claude Code Integration](#7.2).
- **Codex & ZCode**: Manages `.codex/config.toml` managed blocks, model catalogs, cli-middleware-runtime, and ZCode desktop integration. For details, see [Codex and ZCode Integration](#7.3).
- **Claude App Gateway**: Handles `syncClaudeAppGatewayConfig`, gateway model routes, encoded route IDs, 1M context variants, and CDP injection. For details, see [Claude App Gateway](#7.4).
- **Other Agents (OpenCode, Grok, Kimi, Pi, Kilo)**: Provides session affinity, opencode-go configurations, CLI wrappers, and models.json generation. For details, see [Other Agents: OpenCode, Grok, Kimi, Pi, Kilo](#7.5).

Sources: [packages/core/src/profiles/launch-core.ts:111-132](), [packages/ui/src/pages/home/shared/profiles.ts:1-8]()

---

