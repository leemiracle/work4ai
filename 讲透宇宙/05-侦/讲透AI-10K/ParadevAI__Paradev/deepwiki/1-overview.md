<!-- source: DeepWiki mcp.deepwiki.com · repo ParadevAI/Paradev · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/cdp-verification/SKILL.md](.agents/skills/cdp-verification/SKILL.md)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/cla.yml](.github/workflows/cla.yml)
- [CLA.md](CLA.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [README.md](README.md)
- [TODO.md](TODO.md)
- [apps/api/package.json](apps/api/package.json)
- [apps/desktop/package.json](apps/desktop/package.json)
- [apps/desktop/src/pierre-diffs-finalize-render-patch.test.ts](apps/desktop/src/pierre-diffs-finalize-render-patch.test.ts)
- [apps/desktop/src/renderer/routes/_authenticated/settings/agents/components/V2AgentsSettings/components/AgentIconPicker/agent-icon-options.ts](apps/desktop/src/renderer/routes/_authenticated/settings/agents/components/V2AgentsSettings/components/AgentIconPicker/agent-icon-options.ts)
- [apps/desktop/src/webgl-atlas-patch.test.ts](apps/desktop/src/webgl-atlas-patch.test.ts)
- [apps/desktop/src/xterm-ligatures-patch.test.ts](apps/desktop/src/xterm-ligatures-patch.test.ts)
- [apps/desktop/src/xterm-render-debouncer-patch.test.ts](apps/desktop/src/xterm-render-debouncer-patch.test.ts)
- [apps/docs/content/docs/agent-integration.mdx](apps/docs/content/docs/agent-integration.mdx)
- [apps/docs/content/docs/automations.mdx](apps/docs/content/docs/automations.mdx)
- [apps/docs/content/docs/bring-your-own-cloud.mdx](apps/docs/content/docs/bring-your-own-cloud.mdx)
- [apps/docs/content/docs/cloud-workspaces.mdx](apps/docs/content/docs/cloud-workspaces.mdx)
- [apps/docs/content/docs/customization.mdx](apps/docs/content/docs/customization.mdx)
- [apps/docs/content/docs/diff-viewer.mdx](apps/docs/content/docs/diff-viewer.mdx)
- [apps/docs/content/docs/editor.mdx](apps/docs/content/docs/editor.mdx)
- [apps/docs/content/docs/faq.mdx](apps/docs/content/docs/faq.mdx)
- [apps/docs/content/docs/install.mdx](apps/docs/content/docs/install.mdx)
- [apps/docs/content/docs/keyboard-shortcuts.mdx](apps/docs/content/docs/keyboard-shortcuts.mdx)
- [apps/docs/content/docs/meta.json](apps/docs/content/docs/meta.json)
- [apps/docs/content/docs/migrate-from-conductor-cloud.mdx](apps/docs/content/docs/migrate-from-conductor-cloud.mdx)
- [apps/docs/content/docs/migrate-from-conductor.mdx](apps/docs/content/docs/migrate-from-conductor.mdx)
- [apps/docs/content/docs/pages.mdx](apps/docs/content/docs/pages.mdx)
- [apps/docs/content/docs/pull-requests.mdx](apps/docs/content/docs/pull-requests.mdx)
- [apps/docs/content/docs/remote-access.mdx](apps/docs/content/docs/remote-access.mdx)
- [apps/docs/content/docs/setup-teardown-scripts.mdx](apps/docs/content/docs/setup-teardown-scripts.mdx)
- [apps/docs/content/docs/tasks.mdx](apps/docs/content/docs/tasks.mdx)
- [apps/docs/content/docs/terminal-integration.mdx](apps/docs/content/docs/terminal-integration.mdx)
- [apps/docs/content/docs/use-with-ide.mdx](apps/docs/content/docs/use-with-ide.mdx)
- [apps/docs/content/docs/use-with-slack.mdx](apps/docs/content/docs/use-with-slack.mdx)
- [apps/docs/content/docs/workspaces.mdx](apps/docs/content/docs/workspaces.mdx)
- [apps/docs/package.json](apps/docs/package.json)
- [apps/docs/public/images/create-task.png](apps/docs/public/images/create-task.png)
- [apps/docs/public/images/pages-agent-feedback.png](apps/docs/public/images/pages-agent-feedback.png)
- [apps/docs/public/images/pages-design-review.png](apps/docs/public/images/pages-design-review.png)
- [apps/docs/public/images/pr-checks.png](apps/docs/public/images/pr-checks.png)
- [apps/docs/public/images/pr-code-view.png](apps/docs/public/images/pr-code-view.png)
- [apps/docs/public/images/pull-requests-view.png](apps/docs/public/images/pull-requests-view.png)
- [apps/docs/public/images/task-list.png](apps/docs/public/images/task-list.png)
- [apps/marketing/content/blog/paradev-is-now-mit.mdx](apps/marketing/content/blog/paradev-is-now-mit.mdx)
- [apps/marketing/package.json](apps/marketing/package.json)
- [apps/marketing/public/app-icons/hermes.svg](apps/marketing/public/app-icons/hermes.svg)
- [apps/mobile/package.json](apps/mobile/package.json)
- [apps/relay/package.json](apps/relay/package.json)
- [apps/web/package.json](apps/web/package.json)
- [bun.lock](bun.lock)
- [docker-compose.yml](docker-compose.yml)
- [docs/agent-tooling.md](docs/agent-tooling.md)
- [package.json](package.json)
- [packages/chat/package.json](packages/chat/package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/src/commands/browser/open/command.ts](packages/cli/src/commands/browser/open/command.ts)
- [packages/email/package.json](packages/email/package.json)
- [packages/host-service/package.json](packages/host-service/package.json)
- [packages/host-service/src/runtime/browser-bridge/browser-bridge-client.ts](packages/host-service/src/runtime/browser-bridge/browser-bridge-client.ts)
- [packages/host-service/src/trpc/router/browser/browser.ts](packages/host-service/src/trpc/router/browser/browser.ts)
- [packages/shared/src/agent-command.test.ts](packages/shared/src/agent-command.test.ts)
- [packages/shared/src/agent-command.ts](packages/shared/src/agent-command.ts)
- [packages/shared/src/builtin-terminal-agents.ts](packages/shared/src/builtin-terminal-agents.ts)
- [packages/ui/package.json](packages/ui/package.json)
- [packages/ui/src/assets/icons/preset-icons/hermes-white.svg](packages/ui/src/assets/icons/preset-icons/hermes-white.svg)
- [packages/ui/src/assets/icons/preset-icons/hermes.svg](packages/ui/src/assets/icons/preset-icons/hermes.svg)
- [packages/ui/src/assets/icons/preset-icons/index.ts](packages/ui/src/assets/icons/preset-icons/index.ts)
- [patches/@pierre%2Fdiffs@1.6.2.patch](patches/@pierre%2Fdiffs@1.6.2.patch)
- [patches/README.md](patches/README.md)
- [plans/local-redis-srh-for-relay.md](plans/local-redis-srh-for-relay.md)

</details>



## Purpose and Scope

Paradev (formerly known as Superset) is a high-performance Electron desktop application coupled with cloud services designed to run parallel AI coding agents (such as Claude Code, Codex, and OpenCode) within isolated Git worktrees [README.md:5-19]. Rather than acting as a coding agent itself or proxying model calls, Paradev provides the multi-tasking workspace harness around the agent CLI, managing terminal sessions, file changes, pull requests, and dev server previews in parallel [README.md:19-31].

This parent page introduces the repository structure, architecture, and core modules of Paradev. For detailed technical specifications, consult the respective child pages.

---

## High-Level Architecture Map

Paradev’s codebase is structured as a monorepo containing the Electron desktop client, host background services, cloud APIs, marketing/documentation apps, mobile client, and shared UI libraries. 

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Workspace Request"]
        Agent["CLI Agent Session"]
    end

    subgraph "Code Entity Space"
        Desktop["@superset/desktop (apps/desktop)"]
        HostService["@superset/host-service (packages/host-service)"]
        PtyDaemon["@superset/pty-daemon (packages/pty-daemon)"]
        CloudApi["@superset/api (apps/api)"]
        Mobile["@superset/mobile (apps/mobile)"]
    end

    User -->|Triggers Workspace| Desktop
    Desktop -->|Spawns Local Daemon| HostService
    HostService -->|Manages Shell/PTY| PtyDaemon
    HostService -->|Executes CLI Agent| Agent
    Desktop -->|Syncs State| CloudApi
    Mobile -->|Remote Access| CloudApi
```
*Sources: [package.json:69-73](), [README.md:19-29]()*, [apps/desktop/package.json:2-6](), [packages/host-service/package.json:2-3]()

---

## Child Pages & Core Sub-Topics

### 1.1. Monorepo Layout & Tooling
The Paradev repository uses a Turbo and Bun workspace structure [README.md:5] located under `apps/`, `packages/`, and `tooling/` [package.json:69-73]. It uses Biome for linting/formatting [package.json:8-10, 38-41], patched external dependencies (`patchedDependencies`) [package.json:103-122], and shared TypeScript configurations.

For details, see [Monorepo Layout & Tooling](#1.1).

### 1.2. Getting Started & Development Workflow
Local setup utilizes `bun` and `turbo`, environment files, and `docker-compose.yml` services. It covers initialization scripts (`scripts/`), `.paradev` local configuration setup-teardown behaviors, and contributor conventions (`AGENTS.md`, `CONTRIBUTING.md`) [README.md:57-60].

For details, see [Getting Started & Development Workflow](#1.2).

### 1.3. Documentation, Marketing & Plugins Content
The documentation (`apps/docs`) and marketing site (`apps/marketing`) manage content via MDX and internationalization packages [apps/docs/content/docs/meta.json:3-84, apps/marketing/package.json:12-42]. The `plugins/` directory hosts marketplace modules, schema definitions, and agent skill integration hooks (`.agents`, `.claude`) [apps/docs/content/docs/meta.json:52-56].

For details, see [Documentation, Marketing & Plugins Content](#1.3).

---

