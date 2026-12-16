<!-- source: DeepWiki mcp.deepwiki.com · repo openclaw/openclaw · page 9 Development · fetched 2026-11-17 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/control-ui-e2e/references/interaction-performance.md](.agents/skills/control-ui-e2e/references/interaction-performance.md)
- [.agents/skills/solid/SKILL.md](.agents/skills/solid/SKILL.md)
- [.agents/skills/solid/references/idioms.md](.agents/skills/solid/references/idioms.md)
- [.agents/skills/solid/references/lessons.md](.agents/skills/solid/references/lessons.md)
- [.agents/skills/solid/references/performance.md](.agents/skills/solid/references/performance.md)
- [.agents/skills/solid/references/refactor-checklist.md](.agents/skills/solid/references/refactor-checklist.md)
- [.agents/skills/telegram-e2e-userbot/scripts/user-proof-ownership.test.py](.agents/skills/telegram-e2e-userbot/scripts/user-proof-ownership.test.py)
- [config/control-ui-flush-baseline.txt](config/control-ui-flush-baseline.txt)
- [config/test-lines-allocations/control-ui-blink-checkpoint.txt](config/test-lines-allocations/control-ui-blink-checkpoint.txt)
- [docs/plugins/sdk-migration/removed-surfaces.md](docs/plugins/sdk-migration/removed-surfaces.md)
- [docs/plugins/sdk-subpaths.md](docs/plugins/sdk-subpaths.md)
- [docs/plugins/sdk-testing.md](docs/plugins/sdk-testing.md)
- [extensions/acpx/package.json](extensions/acpx/package.json)
- [extensions/canvas/package.json](extensions/canvas/package.json)
- [extensions/clawrouter/package.json](extensions/clawrouter/package.json)
- [extensions/codex/package.json](extensions/codex/package.json)
- [extensions/cua-computer/package.json](extensions/cua-computer/package.json)
- [extensions/file-transfer/package.json](extensions/file-transfer/package.json)
- [extensions/llama-cpp/package.json](extensions/llama-cpp/package.json)
- [extensions/matrix/package.json](extensions/matrix/package.json)
- [extensions/memory-core/package.json](extensions/memory-core/package.json)
- [extensions/migrate-claude/package.json](extensions/migrate-claude/package.json)
- [extensions/nostr/package.json](extensions/nostr/package.json)
- [extensions/openshell/package.json](extensions/openshell/package.json)
- [extensions/qa-lab/package.json](extensions/qa-lab/package.json)
- [extensions/signal/package.json](extensions/signal/package.json)
- [extensions/tsconfig.package-boundary.paths.json](extensions/tsconfig.package-boundary.paths.json)
- [extensions/whatsapp/package.json](extensions/whatsapp/package.json)
- [extensions/workboard/package.json](extensions/workboard/package.json)
- [extensions/x/package.json](extensions/x/package.json)
- [extensions/xai/tsconfig.json](extensions/xai/tsconfig.json)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/README.md](scripts/README.md)
- [scripts/bench-control-ui-chat-actions.md](scripts/bench-control-ui-chat-actions.md)
- [scripts/bench-control-ui-engines.ts](scripts/bench-control-ui-engines.ts)
- [scripts/bench-control-ui-reconnect.ts](scripts/bench-control-ui-reconnect.ts)
- [scripts/check-changed.mts](scripts/check-changed.mts)
- [scripts/check-control-ui-controllers.mts](scripts/check-control-ui-controllers.mts)
- [scripts/control-ui-solid-inventory.mts](scripts/control-ui-solid-inventory.mts)
- [scripts/lib/control-ui-chat-message-scenarios.ts](scripts/lib/control-ui-chat-message-scenarios.ts)
- [scripts/lib/control-ui-chat-panel-scenarios.ts](scripts/lib/control-ui-chat-panel-scenarios.ts)
- [scripts/lib/control-ui-cold-load-trace.ts](scripts/lib/control-ui-cold-load-trace.ts)
- [scripts/lib/control-ui-engine-action-timing.ts](scripts/lib/control-ui-engine-action-timing.ts)
- [scripts/lib/control-ui-engine-boot-scenarios.ts](scripts/lib/control-ui-engine-boot-scenarios.ts)
- [scripts/lib/control-ui-engine-streaming-scenarios.ts](scripts/lib/control-ui-engine-streaming-scenarios.ts)
- [scripts/lib/control-ui-interaction-trace.ts](scripts/lib/control-ui-interaction-trace.ts)
- [scripts/lib/control-ui-streaming-fixture.ts](scripts/lib/control-ui-streaming-fixture.ts)
- [scripts/lib/control-ui-streaming-reply.ts](scripts/lib/control-ui-streaming-reply.ts)
- [scripts/lib/control-ui-streaming-statistics.ts](scripts/lib/control-ui-streaming-statistics.ts)
- [scripts/lib/plugin-sdk-entries.mts](scripts/lib/plugin-sdk-entries.mts)
- [scripts/lib/plugin-sdk-entrypoints.json](scripts/lib/plugin-sdk-entrypoints.json)
- [scripts/lib/plugin-sdk-private-local-only-subpaths.json](scripts/lib/plugin-sdk-private-local-only-subpaths.json)
- [scripts/run-lint.mts](scripts/run-lint.mts)
- [src/infra/package-dist-inventory.ts](src/infra/package-dist-inventory.ts)
- [src/infra/package-local-overrides-capture.ts](src/infra/package-local-overrides-capture.ts)
- [test/scripts/check-changed-delegation.test.ts](test/scripts/check-changed-delegation.test.ts)
- [test/scripts/check-control-ui-controllers.test.ts](test/scripts/check-control-ui-controllers.test.ts)
- [test/scripts/ci-changed-lint.test.ts](test/scripts/ci-changed-lint.test.ts)
- [test/scripts/control-ui-cold-load-trace.test.ts](test/scripts/control-ui-cold-load-trace.test.ts)
- [test/scripts/control-ui-interaction-trace.test.ts](test/scripts/control-ui-interaction-trace.test.ts)
- [ui/package.json](ui/package.json)
- [ui/src/components/agent-emoji-picker.tsx](ui/src/components/agent-emoji-picker.tsx)
- [ui/src/components/markdown-clipboard.browser.test.tsx](ui/src/components/markdown-clipboard.browser.test.tsx)
- [ui/src/components/solid/menu-navigation.browser.test.tsx](ui/src/components/solid/menu-navigation.browser.test.tsx)
- [ui/src/components/solid/popover.tsx](ui/src/components/solid/popover.tsx)
- [ui/src/e2e/managed-image-actions.e2e.test.ts](ui/src/e2e/managed-image-actions.e2e.test.ts)
- [ui/src/lib/reactive/overlay-anchor.ts](ui/src/lib/reactive/overlay-anchor.ts)
- [ui/src/pages/activity/session-activity-media.css](ui/src/pages/activity/session-activity-media.css)
- [ui/src/pages/chat/components/chat-composer-slash-menu-options.tsx](ui/src/pages/chat/components/chat-composer-slash-menu-options.tsx)
- [ui/src/pages/chat/components/chat-image-actions.tsx](ui/src/pages/chat/components/chat-image-actions.tsx)
- [ui/src/pages/chat/components/chat-message-attachment-status-solid.tsx](ui/src/pages/chat/components/chat-message-attachment-status-solid.tsx)
- [ui/src/pages/chat/components/chat-message.test.tsx](ui/src/pages/chat/components/chat-message.test.tsx)
- [ui/src/pages/chat/components/chat-position-rail-view.tsx](ui/src/pages/chat/components/chat-position-rail-view.tsx)
- [ui/src/pages/chat/components/youtube-video-card.css](ui/src/pages/chat/components/youtube-video-card.css)
- [ui/src/pages/cron/route-model.ts](ui/src/pages/cron/route-model.ts)
- [ui/src/pages/meetings/meeting-summary.tsx](ui/src/pages/meetings/meeting-summary.tsx)
- [ui/src/pages/meetings/meetings-download.test.ts](ui/src/pages/meetings/meetings-download.test.ts)
- [ui/src/pages/meetings/meetings-page.tsx](ui/src/pages/meetings/meetings-page.tsx)
- [ui/src/pages/meetings/meetings-summary.test.ts](ui/src/pages/meetings/meetings-summary.test.ts)
- [ui/src/pages/meetings/view-types.ts](ui/src/pages/meetings/view-types.ts)
- [ui/src/pages/meetings/view.browser.test.tsx](ui/src/pages/meetings/view.browser.test.tsx)
- [ui/src/pages/meetings/view.tsx](ui/src/pages/meetings/view.tsx)
- [ui/src/styles/chat/message-layout.css](ui/src/styles/chat/message-layout.css)
- [ui/src/styles/shimmer.browser.test.ts](ui/src/styles/shimmer.browser.test.ts)

</details>



## Purpose and Scope

This page serves as the parent overview for contributing to OpenClaw, understanding repository organization, running local development workflows, and managing installation and documentation tooling. OpenClaw is engineered as a multi-platform TypeScript monorepo [pnpm-workspace.yaml:1-6]() designed with strict architectural boundaries to maintain plugin isolation, secure execution, and reliable cross-platform deployments [AGENTS.md:12-15]().

As a parent page, this section provides high-level architectural summaries and workflow descriptions. For exhaustive technical details, implementation specifics, and step-by-step guides, refer to the child pages:
- **[Contributing](#9.1)** — Contribution guidelines from `CONTRIBUTING.md` and `AGENTS.md`, maintainer skills, git hooks, and review automation [.agents/skills/solid/SKILL.md:1-10]().
- **[Project Structure](#9.2)** — Repository layout across `apps/`, `extensions/`, `packages/`, `src/`, `ui/`, and monorepo workspace configuration [pnpm-workspace.yaml:1-6]().
- **[Development Workflow](#9.3)** — Local dev setup, gateway execution modes, CLI entrypoints, hot reload, mock Control UI dev server, Solid 2 UI conventions, and debugging [scripts/README.md:28-45]().
- **[Install, Update & Docs Tooling](#9.4)** — Platform installers (`install.sh`, `install.ps1`), update runners, managed service handoffs, and translation pipelines.

Sources: [pnpm-workspace.yaml:1-6](), [AGENTS.md:12-15](), [.agents/skills/solid/SKILL.md:1-10](), [scripts/README.md:28-45]()

---

## Contributing

OpenClaw welcomes community and maintainer contributions adhering to the governance and engineering rules codified in `CONTRIBUTING.md` and `AGENTS.md` [AGENTS.md:1-10](). Contributions are governed by several strict core tenets:

- **One Owner per Responsibility:** Architectural components, configuration schemas, and state producers have singular code owners to prevent competing logic [AGENTS.md:12-12]().
- **Small Core, Capable Plugins:** Core additions must justify their ongoing context window cost. Optional integrations reside in extensions rather than core runtime [AGENTS.md:13-13]().
- **Stable Conversation Context:** Prompt structures and transcript parsing maintain deterministic boundaries, preventing unnecessary token wastage [AGENTS.md:14-14]().
- **Repair Doctrine:** Bug fixes require deep root-cause inspection and reproduction proofs before patches are authored [AGENTS.md:30-31]().

For detailed contribution workflows, PR limits, label taxonomies, review automation instructions, and merge locks, see [Contributing](#9.1).

Sources: [AGENTS.md:1-31]()

---

## Project Structure

The repository is organized as a pnpm workspace monorepo [pnpm-workspace.yaml:1-6](), separating core runtime logic, client applications, messaging extensions, and quality assurance harnesses.

Key top-level directories include:
- `src/`: Core TypeScript source files for the Gateway, agent execution engine, and session protocols.
- `extensions/`: Internal plugin modules for channel integrations and model providers.
- `apps/`: Platform-specific native client apps (iOS, macOS, Android, Linux).
- `packages/`: Shared foundational packages including protocol definitions and SDKs [pnpm-workspace.yaml:4-4]().
- `ui/`: Browser-based Control UI components and web chat surface [pnpm-workspace.yaml:3-3]().
- `qa/` & `scripts/`: Scenario test suites, build orchestration helpers, and validation utilities [scripts/README.md:12-16]().

For a thorough breakdown of workspace layouts, build targets, package scripts, and file exclusions, see [Project Structure](#9.2).

Sources: [pnpm-workspace.yaml:1-6](), [scripts/README.md:12-16]()

---

## Development Workflow

Local development relies on optimized script entrypoints defined in `package.json` and managed via `pnpm` [pnpm-workspace.yaml:1-6](). Developers can execute test suites, spin up local gateway instances, and run automated verification passes locally [scripts/README.md:28-45]().

### Bridging Natural Language Commands to Code Entities

```mermaid
title "Testing and Development Lifecycle Mapping"
graph TD
  subgraph "Natural_Language_Space"
    NL_TEST["Run test suite"]
    NL_QA["Execute QA scenario suite"]
    NL_SCOPE["Detect changed CI scope"]
    NL_PROOF_VIDEO["Render proof video"]
  end

  subgraph "Code_Entity_Space"
    VITEST_RUNNER["scripts/run-vitest.mjs"]
    QA_SUITE_LOGIC["extensions/qa-lab/src/suite.ts"]
    SCOPE_DETECTOR["scripts/changed-lanes.mjs"]
    PROOF_VIDEO_RENDER["scripts/render-proof-video.mts"]
  end

  NL_TEST --> VITEST_RUNNER
  NL_QA --> QA_SUITE_LOGIC
  NL_SCOPE --> SCOPE_DETECTOR
  NL_PROOF_VIDEO --> PROOF_VIDEO_RENDER
```
Sources: [scripts/README.md:28-45](), [scripts/changed-lanes.mjs]()

### Build & Workspace Resolution Flow

```mermaid
title "Workspace Hydration and Package Resolution"
graph TD
  subgraph "Natural_Language_Space"
    NL_INSTALL["Hydrate workspace dependencies"]
    NL_LOCK["Generate npm package locks"]
    NL_GIT_HOOKS["Prepare Git hooks"]
  end

  subgraph "Code_Entity_Space"
    PNPM_WORKSPACE["pnpm-workspace.yaml"]
    ROOT_PKG["package.json"]
    LOCK_GENERATOR["scripts/generate-npm-package-lock.mts"]
    GIT_HOOKS_PREP["scripts/prepare-git-hooks.mjs"]
  end

  NL_INSTALL --> PNPM_WORKSPACE
  PNPM_WORKSPACE --> ROOT_PKG
  NL_LOCK --> LOCK_GENERATOR
  NL_GIT_HOOKS --> GIT_HOOKS_PREP
```
Sources: [pnpm-workspace.yaml:1-6](), [package.json]()

For complete guides on local setup, gateway debugging, hot reloading, Solid 2 UI conventions, and test execution flags, see [Development Workflow](#9.3).

Sources: [scripts/README.md:28-45](), [pnpm-workspace.yaml:1-6](), [package.json]()

---

## Install, Update & Docs Tooling

OpenClaw provides robust deployment and administrative tooling to support operators across Linux, macOS, and Windows:
- **Installers:** Shell and PowerShell scripts (`install.sh`, `install.ps1`, `install-cli.sh`) bootstrap the Gateway runtime and CLI tools cleanly.
- **Update CLI:** Automated package checks, migration runners, and backup snapshots ensure seamless zero-downtime upgrades.
- **Documentation Pipeline:** Internationalization (i18n) translation memory and publication workflows maintain synchronized multi-language documentation sets [scripts/README.md:34-36]().

For operational command references, update troubleshooting, triage/rollback steps, and translation pipeline guides, see [Install, Update & Docs Tooling](#9.4).

Sources: [scripts/README.md:34-36]()

---

## Child Pages

- **[Contributing](#9.1)** — Contribution guidelines from `CONTRIBUTING.md` and `AGENTS.md`, maintainer skills, PR workflows, and automated code review [.agents/skills/solid/SKILL.md:1-10]().
- **[Project Structure](#9.2)** — Repository layout, directory responsibilities, and pnpm workspace management [pnpm-workspace.yaml:1-6]().
- **[Development Workflow](#9.3)** — Local setup, gateway dev mode, CLI entrypoints, hot reload, Solid 2 UI conventions, and debugging [scripts/README.md:28-45]().
- **[Install, Update & Docs Tooling](#9.4)** — Install scripts, update workflows, triage/rollback, and docs translation pipelines.

Sources: [.agents/skills/solid/SKILL.md:1-10](), [pnpm-workspace.yaml:1-6](), [scripts/README.md:28-45]()

---

