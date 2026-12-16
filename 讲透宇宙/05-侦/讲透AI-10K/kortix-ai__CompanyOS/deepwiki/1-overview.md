<!-- source: DeepWiki mcp.deepwiki.com · repo kortix-ai/CompanyOS · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/contributing/SKILL.md](.agents/skills/contributing/SKILL.md)
- [.agents/skills/contributing/references/preview-environments.md](.agents/skills/contributing/references/preview-environments.md)
- [.agents/skills/create-pr/SKILL.md](.agents/skills/create-pr/SKILL.md)
- [.agents/skills/learnings/MEMORY.md](.agents/skills/learnings/MEMORY.md)
- [.agents/skills/learnings/entries/2026-09-29T003009Z-verify-a-secret-guard-by-its-output-not-by-its-tool-s-exit-c.md](.agents/skills/learnings/entries/2026-09-29T003009Z-verify-a-secret-guard-by-its-output-not-by-its-tool-s-exit-c.md)
- [.agents/skills/learnings/entries/2026-11-04T004757Z-pin-the-trivy-installer-independently-from-the-binary-versio.md](.agents/skills/learnings/entries/2026-11-04T004757Z-pin-the-trivy-installer-independently-from-the-binary-versio.md)
- [.agents/skills/learnings/entries/2026-11-08T115114Z-read-an-install-trivy-sh-unable-to-find-failure-as-runner-eg.md](.agents/skills/learnings/entries/2026-11-08T115114Z-read-an-install-trivy-sh-unable-to-find-failure-as-runner-eg.md)
- [.agents/skills/testing/SKILL.md](.agents/skills/testing/SKILL.md)
- [.deepsec/package.json](.deepsec/package.json)
- [.deepsec/pnpm-lock.yaml](.deepsec/pnpm-lock.yaml)
- [.githooks/pre-commit](.githooks/pre-commit)
- [.githooks/pre-push](.githooks/pre-push)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/secrets-guard.yml](.github/workflows/secrets-guard.yml)
- [.github/workflows/tests-release.yml](.github/workflows/tests-release.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.gitignore](.gitignore)
- [.gitleaks.toml](.gitleaks.toml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [VERSION](VERSION)
- [apps/api/package.json](apps/api/package.json)
- [apps/kortix-sandbox-agent-server/bun.lock](apps/kortix-sandbox-agent-server/bun.lock)
- [apps/kortix-sandbox-agent-server/package.json](apps/kortix-sandbox-agent-server/package.json)
- [apps/kortix-sandbox-agent-server/scripts/lockfile.test.mjs](apps/kortix-sandbox-agent-server/scripts/lockfile.test.mjs)
- [apps/llm-gateway/package.json](apps/llm-gateway/package.json)
- [apps/web/.gitignore](apps/web/.gitignore)
- [apps/web/package.json](apps/web/package.json)
- [apps/white-label/lumen/package.json](apps/white-label/lumen/package.json)
- [apps/white-label/lumen/src/app/app/settings/account/page.tsx](apps/white-label/lumen/src/app/app/settings/account/page.tsx)
- [infra/scripts/install-trivy.sh](infra/scripts/install-trivy.sh)
- [package.json](package.json)
- [packages/agent-tunnel/package.json](packages/agent-tunnel/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/check-blocked-terms.sh](scripts/check-blocked-terms.sh)
- [scripts/check-blocked-terms.test.mjs](scripts/check-blocked-terms.test.mjs)
- [scripts/check-env-encrypted.sh](scripts/check-env-encrypted.sh)
- [tests/README.md](tests/README.md)
- [tests/e2e/helpers/inbox.ts](tests/e2e/helpers/inbox.ts)
- [tests/src/core/local-runner.ts](tests/src/core/local-runner.ts)
- [tests/unit/install-trivy.test.ts](tests/unit/install-trivy.test.ts)
- [tests/unit/local-runner.test.ts](tests/unit/local-runner.test.ts)
- [tests/unit/sandbox-workflow.test.ts](tests/unit/sandbox-workflow.test.ts)

</details>



## Purpose and scope

Kortix CompanyOS is an open-source, cloud-native agent harness platform. It provides the infrastructure around custom agents built on pi: agents run in sessions on their own cloud computers, can be started by people or events, and retain state between turns. This page introduces the system and repository at a high level; the linked child pages cover implementation details. [README.md:8-22]()

Sources: `README.md`

## CompanyOS at a glance

People interact with **My Kortix** and other entry points, while events can start agents without a person at the keyboard. Work is carried out by agent sessions, each with its own cloud computer; persistent state and reviewable changes connect that work back to the company’s repositories and tools. [README.md:14-22] [README.md:45-56] [README.md:59-76]()

**Diagram: From company work to repository concepts**

```mermaid
flowchart LR
    People["People and teammates"] --> MyKortix["My Kortix"]
    Events["Schedules, webhooks, and tool events"] --> Triggers["Triggers"]
    MyKortix --> Sessions["Agent sessions"]
    Triggers --> Sessions
    Sessions --> Pi["Custom pi agents"]
    Sessions --> Computer["Own cloud computer"]
    Sessions --> State["Repo, Drive, /workspace, session record"]
    State --> Changes["Change request"]
    Changes --> Review["Person approves"]
```

Sources: `README.md`

In codebase terms, the root package identifies the repository as `kortix`, and its scripts expose development and test entry points. The web application is registered as `Kortix-Computer-Frontend`; the API package is `kortix-api` and declares workspace dependencies on packages including `@kortix/db`, `@kortix/api-contract`, and `@kortix/llm-gateway`. [package.json:1-4] [package.json:7-22] [apps/web/package.json:1-10] [apps/api/package.json:1-4] [apps/api/package.json:24-42]()

**Diagram: Product names mapped to repository entities**

```mermaid
flowchart LR
    CompanyOS["Kortix CompanyOS"] --> Root["package.json: kortix"]
    WebSurface["Web application"] --> WebPackage["apps/web/package.json: Kortix-Computer-Frontend"]
    APIService["API service"] --> ApiPackage["apps/api/package.json: kortix-api"]
    DataLayer["Shared data package"] --> DbPackage["@kortix/db"]
    Contracts["API contract package"] --> ContractPackage["@kortix/api-contract"]
    ModelGateway["LLM gateway package"] --> GatewayPackage["@kortix/llm-gateway"]
    ApiPackage --> DbPackage
    ApiPackage --> ContractPackage
    ApiPackage --> GatewayPackage
```

Sources: `package.json`, `apps/web/package.json`, `apps/api/package.json`

## Repository map

The repository is organized as a multi-package codebase: root scripts coordinate development, builds, tests, and database migrations, while applications and reusable packages have their own package definitions. The root package also pins the package manager and defines dependency overrides and patches in the lockfile. [package.json:4-45] [package.json:67-75] [pnpm-lock.yaml:7-13] [pnpm-lock.yaml:109-130]()

| Area | Role in the system | Details |
|---|---|---|
| `apps/*` | Product and service applications, including the API and web app. [apps/api/package.json:1-4] [apps/web/package.json:1-4]() | See [Repository Layout & Workspace Tooling](#1.1). |
| `packages/*` | Shared packages consumed by applications, such as `@kortix/db`, `@kortix/api-contract`, and `@kortix/llm-gateway`. [apps/api/package.json:34-42]() | See [Repository Layout & Workspace Tooling](#1.1). |
| Root scripts | Common commands for local development, app development, tests, and migrations. [package.json:4-45]() | See [Repository Layout & Workspace Tooling](#1.1) and [Getting Started & Local Development](#1.2). |
| `kortix.yaml` and workspace concepts | Manifest and product concepts described in the child-page scope. | See [Core Concepts: Workspace, Session, Manifest](#1.3). |

Sources: `package.json`, `apps/api/package.json`, `apps/web/package.json`, `pnpm-lock.yaml`

## How to navigate this wiki

This parent page is an orientation, not a service-by-service reference. Start with the repository guide to understand the workspace and its tooling, use the local-development guide to run the stack, and read the core-concepts guide for the product’s manifest, workspaces, and sessions.

| Child page | Use it for |
|---|---|
| [Repository Layout & Workspace Tooling](#1.1) | pnpm workspace, applications and packages, root scripts, versioning, and patches. |
| [Getting Started & Local Development](#1.2) | `dev-local.sh`, local services, worktrees, and environment configuration. |
| [Core Concepts: Workspace, Session, Manifest](#1.3) | `kortix.yaml`, workspaces and projects, sessions, change requests, skills, and connectors. |

The root package provides `pnpm test`, `pnpm check`, and `pnpm dev` entry points; the package scripts identify the principal application packages and their own development commands. [package.json:7-22] [package.json:34-45]()

Sources: `package.json`, `apps/api/package.json`, `apps/web/package.json`

---

