<!-- source: DeepWiki mcp.deepwiki.com · repo code-yeongyu/oh-my-openagent · page 8 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/codex-qa/references/docker-qa.md](.agents/skills/codex-qa/references/docker-qa.md)
- [.agents/skills/opencode-qa/references/docker-qa.md](.agents/skills/opencode-qa/references/docker-qa.md)
- [.claude/settings.json](.claude/settings.json)
- [.codex/setup.sh](.codex/setup.sh)
- [.cursor/environment.json](.cursor/environment.json)
- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/README.md](.devcontainer/README.md)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/qa-entrypoint.sh](.devcontainer/qa-entrypoint.sh)
- [.devcontainer/qa.Dockerfile](.devcontainer/qa.Dockerfile)
- [.env.example](.env.example)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [ROADMAP.md](ROADMAP.md)
- [assets/AGENTS.md](assets/AGENTS.md)
- [bin/AGENTS.md](bin/AGENTS.md)
- [packages/AGENTS.md](packages/AGENTS.md)
- [packages/omo-codex/AGENTS.md](packages/omo-codex/AGENTS.md)
- [packages/omo-codex/plugin/scripts/auto-update-plan.mjs](packages/omo-codex/plugin/scripts/auto-update-plan.mjs)
- [packages/omo-codex/plugin/scripts/auto-update-release-notes.mjs](packages/omo-codex/plugin/scripts/auto-update-release-notes.mjs)
- [packages/omo-codex/plugin/scripts/auto-update.mjs](packages/omo-codex/plugin/scripts/auto-update.mjs)
- [packages/omo-codex/plugin/scripts/migrate-codex-config.mjs](packages/omo-codex/plugin/scripts/migrate-codex-config.mjs)
- [packages/omo-codex/plugin/scripts/migrate-codex-config/multi-agent-mode-guard.mjs](packages/omo-codex/plugin/scripts/migrate-codex-config/multi-agent-mode-guard.mjs)
- [packages/omo-codex/plugin/scripts/migrate-codex-config/multi-agent-v2-guard.mjs](packages/omo-codex/plugin/scripts/migrate-codex-config/multi-agent-v2-guard.mjs)
- [packages/omo-codex/plugin/scripts/migrate-codex-config/subagent-limit-guard.mjs](packages/omo-codex/plugin/scripts/migrate-codex-config/subagent-limit-guard.mjs)
- [packages/omo-codex/plugin/scripts/migrate-codex-config/toml-section-editor.mjs](packages/omo-codex/plugin/scripts/migrate-codex-config/toml-section-editor.mjs)
- [packages/omo-codex/plugin/scripts/spawn-command.mjs](packages/omo-codex/plugin/scripts/spawn-command.mjs)
- [packages/omo-codex/plugin/test/auto-update-restart-notice.test.mjs](packages/omo-codex/plugin/test/auto-update-restart-notice.test.mjs)
- [packages/omo-codex/plugin/test/auto-update.test.mjs](packages/omo-codex/plugin/test/auto-update.test.mjs)
- [packages/omo-codex/plugin/test/migrate-codex-config.test.mjs](packages/omo-codex/plugin/test/migrate-codex-config.test.mjs)
- [packages/omo-codex/plugin/test/multi-agent-v2-regression.test.mjs](packages/omo-codex/plugin/test/multi-agent-v2-regression.test.mjs)
- [packages/omo-codex/plugin/test/subagent-limit-migration.test.mjs](packages/omo-codex/plugin/test/subagent-limit-migration.test.mjs)
- [packages/omo-codex/plugin/test/windows-console-hide.test.mjs](packages/omo-codex/plugin/test/windows-console-hide.test.mjs)
- [packages/omo-codex/scripts/install-config.test.mjs](packages/omo-codex/scripts/install-config.test.mjs)
- [packages/omo-codex/scripts/install-generated-bundle.test.mjs](packages/omo-codex/scripts/install-generated-bundle.test.mjs)
- [packages/omo-codex/src/install/codex-config-toml.test.ts](packages/omo-codex/src/install/codex-config-toml.test.ts)
- [packages/omo-codex/src/install/codex-multi-agent-mode-config.ts](packages/omo-codex/src/install/codex-multi-agent-mode-config.ts)
- [packages/omo-codex/src/install/codex-multi-agent-v2-config.test.ts](packages/omo-codex/src/install/codex-multi-agent-v2-config.test.ts)
- [packages/omo-codex/src/install/codex-multi-agent-v2-config.ts](packages/omo-codex/src/install/codex-multi-agent-v2-config.ts)
- [packages/omo-codex/src/install/codex-multi-agent-v2-regression.test.ts](packages/omo-codex/src/install/codex-multi-agent-v2-regression.test.ts)
- [packages/omo-codex/src/install/codex-subagent-limit-config.test.ts](packages/omo-codex/src/install/codex-subagent-limit-config.test.ts)
- [packages/omo-codex/src/install/install-codex-project-local-cleanup.test.ts](packages/omo-codex/src/install/install-codex-project-local-cleanup.test.ts)
- [packages/omo-native/test/payload.test.ts](packages/omo-native/test/payload.test.ts)
- [packages/omo-senpi/plugin/scripts/stage-agent-toolkit.mjs](packages/omo-senpi/plugin/scripts/stage-agent-toolkit.mjs)
- [packages/omo-senpi/plugin/scripts/stage-agent-toolkit.test.mjs](packages/omo-senpi/plugin/scripts/stage-agent-toolkit.test.mjs)
- [script/agent-cleanup-hook.test.ts](script/agent-cleanup-hook.test.ts)
- [script/agent-env.test.ts](script/agent-env.test.ts)
- [script/agent-harness-wiring.test.ts](script/agent-harness-wiring.test.ts)
- [script/agent-setup-offline.test.ts](script/agent-setup-offline.test.ts)
- [script/agent/cleanup-hook.sh](script/agent/cleanup-hook.sh)
- [script/agent/cleanup.sh](script/agent/cleanup.sh)
- [script/agent/docker-dev.sh](script/agent/docker-dev.sh)
- [script/agent/qa-docker.sh](script/agent/qa-docker.sh)
- [script/agent/qa-sandbox.sh](script/agent/qa-sandbox.sh)
- [script/agent/setup.sh](script/agent/setup.sh)
- [script/agents-md-dev-env.test.ts](script/agents-md-dev-env.test.ts)
- [script/build-omo-native.test.ts](script/build-omo-native.test.ts)
- [script/build-omo-native.ts](script/build-omo-native.ts)
- [script/build-omo-schema-document.ts](script/build-omo-schema-document.ts)
- [script/build-omo-schema.test.ts](script/build-omo-schema.test.ts)
- [script/core-package-paths.ts](script/core-package-paths.ts)
- [script/json-schema-defaulted-optional.test.ts](script/json-schema-defaulted-optional.test.ts)
- [script/json-schema-defaulted-optional.ts](script/json-schema-defaulted-optional.ts)
- [script/verify-omo-ai-payload.mjs](script/verify-omo-ai-payload.mjs)
- [script/verify-omo-ai-payload.test.ts](script/verify-omo-ai-payload.test.ts)
- [scripts/AGENTS.md](scripts/AGENTS.md)
- [tests/AGENTS.md](tests/AGENTS.md)
- [tests/omo-schema-unique-ids.test.ts](tests/omo-schema-unique-ids.test.ts)
- [tests/schema-defaulted-fields-optional.test.ts](tests/schema-defaulted-fields-optional.test.ts)

</details>



This page summarizes the development workflow, monorepo conventions, and contribution expectations for `oh-my-openagent`. It connects the shared package layer to harness-specific adapters and points to child pages for detailed setup, build, test, and contribution procedures. [packages/AGENTS.md:5-17]()

For details, see:
- [Project Structure](#8.1) — Monorepo layout, package roles, harness boundaries, repository guidance files, and development environments.
- [Building and Publishing](#8.2) — Build pipeline, publishing workflows, marketplace synchronization, changelog, and development binaries.
- [Testing](#8.3) — Test organization, CI gates, harness QA, sandboxing, and evidence requirements.
- [Contributing](#8.4) — Contribution workflow, CLA tracking, review expectations, and development setup.
- [Marketing Website](#8.5) — `packages/web`, its deployment and design system, and related CI workflows.
- [Telemetry and Privacy](#8.6) — Telemetry components, consent and opt-out handling, and privacy QA.

Sources: [packages/AGENTS.md:5-17](), [CONTRIBUTING.md:1-3]()

---

## Development Environment Setup

The workspace uses Bun as its package manager; Node 24 is also required for specified vendored projects and the Codex plugin build. The shared environment setup script installs dependencies, initializes frontend provenance submodules, and builds when needed. Development environment wiring delegates to this shared setup across supported environments. [CONTRIBUTING.md:61-85](), [CONTRIBUTING.md:123-143]()

Harness-specific QA should use isolated environments rather than real user data. The root guidance requires QA evidence for changes connected to OpenCode, Codex, or Senpi; detailed isolation and evidence procedures belong in [Testing](#8.3) and [Contributing](#8.4). [AGENTS.md:7-44]()

Sources: [CONTRIBUTING.md:61-85](), [CONTRIBUTING.md:123-143](), [AGENTS.md:7-44]()

---

## Project Structure and Architectural Layers

The repository contains sibling packages grouped by role, including core libraries, MCP servers, harness adapters, platform launchers, shared skills, and the web package. `omo-opencode` is the build entry for the main npm distribution; `omo-codex` and `omo-senpi` provide other harness surfaces. Check package-level guidance before assuming a package’s build, publication, or local-install behavior. [packages/AGENTS.md:5-18]()

For layout details, package boundaries, repository guidance files, and environment scopes, see [Project Structure](#8.1). [packages/AGENTS.md:5-18]()

Sources: [packages/AGENTS.md:5-18]()

---

## Factory-Based Architecture and Natural Language Mapping

This section gives two high-level mappings between repository concepts contributors encounter and the package names that implement related responsibilities. These are navigation aids, not a claim that every document or configuration is processed by every listed package. [packages/AGENTS.md:34-50]()

### Agent Factory and Orchestration

The repository includes packages for agent guidance discovery, skill loading, model resolution, and delegation. Follow these package names when tracing shared behavior across harness adapters. [packages/AGENTS.md:38-50]()

**Agent and skill concepts mapped to package entities**

```mermaid
graph LR
    subgraph "Natural Language Space"
        AGENTS["AGENTS.md guidance"]
        SKILL["SKILL.md skills"]
        MODEL["Model selection"]
        DELEGATE["Task delegation"]
    end
    subgraph "Code Entity Space"
        AGENTCORE["agents-md-core"]
        SKILLSCORE["skills-loader-core"]
        MODELCORE["model-core"]
        DELEGATECORE["delegate-core"]
    end
    AGENTS --> AGENTCORE
    SKILL --> SKILLSCORE
    MODEL --> MODELCORE
    DELEGATE --> DELEGATECORE
```

Sources: [packages/AGENTS.md:38-50]()

### Configuration and Rules Factory

The package map identifies `omo-config-core` as a core package and `rules-engine` as the rule discovery and matching engine. These names provide starting points for tracing configuration and rule-related work; consult [Project Structure](#8.1) for package boundaries and the relevant child documentation for implementation details. [packages/AGENTS.md:15-16](), [packages/AGENTS.md:34-46]()

**Configuration and rules concepts mapped to package entities**

```mermaid
graph TD
    subgraph "Natural Language Space"
        CONFIG["Configuration"]
        RULES["Rules and matching"]
    end
    subgraph "Code Entity Space"
        CONFIGCORE["omo-config-core"]
        RULESENGINE["rules-engine"]
    end
    CONFIG --> CONFIGCORE
    RULES --> RULESENGINE
```

Sources: [packages/AGENTS.md:15-16](), [packages/AGENTS.md:34-46]()

---

## Build, Testing, and Quality Assurance

Build and validation responsibilities span the root workspace and package-specific pipelines. For example, the Native payload staging script ensures required prebuilt inputs exist before building the plugin payload, and its integration test checks staged artifacts and rejects missing required files. [script/build-omo-native.ts:82-123](), [packages/omo-native/test/payload.test.ts:62-99]()

QA is separate from typechecking or unit tests when a change affects a live harness surface. Root guidance requires driving the relevant harness and recording reviewer-readable evidence under `.omo/evidence/`; it also states that evidence files must remain local and must not be committed. For the procedures and scope of individual gates, see [Building and Publishing](#8.2) and [Testing](#8.3). [AGENTS.md:7-44]()

Sources: [script/build-omo-native.ts:82-123](), [packages/omo-native/test/payload.test.ts:62-99](), [AGENTS.md:7-44]()

---

## Contributing and Governance

The contribution guide covers repository setup, development workflow, making changes, QA discipline, and the pull request process. Root development instructions add a mandatory change-execution protocol and require harness QA evidence for changes connected to OpenCode, Codex, or Senpi. [CONTRIBUTING.md:1-28](), [AGENTS.md:7-13](), [AGENTS.md:36-48]()

Use [Contributing](#8.4) for the complete contribution and review process, including CLA tracking. Use [Testing](#8.3) for test selection, harness-specific QA, and evidence requirements. [CONTRIBUTING.md:24-28](), [AGENTS.md:7-44]()

Sources: [CONTRIBUTING.md:1-28](), [AGENTS.md:7-13](), [AGENTS.md:36-48]()

---

