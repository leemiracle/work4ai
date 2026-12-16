<!-- source: DeepWiki mcp.deepwiki.com · repo zhu1090093659/dsh-web · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pr-review-routes.json](.github/pr-review-routes.json)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/auto-assign-pr-reviewers.yml](.github/workflows/auto-assign-pr-reviewers.yml)
- [.github/workflows/contributors.yml](.github/workflows/contributors.yml)
- [.github/workflows/pr-contribution-rules.yml](.github/workflows/pr-contribution-rules.yml)
- [.github/workflows/reject-docs-pr.yml](.github/workflows/reject-docs-pr.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [ISSUE_TRIAGE.md](ISSUE_TRIAGE.md)
- [PR_TRIAGE.md](PR_TRIAGE.md)
- [README.en.md](README.en.md)
- [README.md](README.md)
- [docs/archive/dev-flow-changeover-2026-08-20.md](docs/archive/dev-flow-changeover-2026-08-20.md)
- [docs/development.md](docs/development.md)
- [docs/dsh-web-banner.png](docs/dsh-web-banner.png)
- [docs/dsh-web-banner.zh.jpg](docs/dsh-web-banner.zh.jpg)
- [docs/dsh-web-social.jpg](docs/dsh-web-social.jpg)
- [docs/plugins.md](docs/plugins.md)
- [docs/publish-prep.md](docs/publish-prep.md)
- [package.json](package.json)
- [packages/dsh-community-plugins/package.json](packages/dsh-community-plugins/package.json)
- [packages/dsh-git-graph/package.json](packages/dsh-git-graph/package.json)
- [packages/dsh-liangshen/package.json](packages/dsh-liangshen/package.json)
- [packages/dsh-pet/package.json](packages/dsh-pet/package.json)
- [packages/dsh-plugin-manager/package.json](packages/dsh-plugin-manager/package.json)
- [packages/dsh-remote-web-ui/package.json](packages/dsh-remote-web-ui/package.json)
- [packages/dsh-skill-explorer/package.json](packages/dsh-skill-explorer/package.json)
- [packages/dsh-ssh/package.json](packages/dsh-ssh/package.json)
- [packages/dsh-task-board/package.json](packages/dsh-task-board/package.json)
- [packages/dsh-tool-describe-image/package.json](packages/dsh-tool-describe-image/package.json)
- [packages/dsh-web-all/README.i18n.yaml](packages/dsh-web-all/README.i18n.yaml)
- [packages/dsh-web-all/README.md](packages/dsh-web-all/README.md)
- [packages/dsh-web-all/README.zh.md](packages/dsh-web-all/README.zh.md)
- [packages/dsh-web-all/aggregate.yml](packages/dsh-web-all/aggregate.yml)
- [packages/dsh-web-all/cordis.patch.yml](packages/dsh-web-all/cordis.patch.yml)
- [packages/dsh-web-all/package.json](packages/dsh-web-all/package.json)
- [packages/skins/skin-center/package.json](packages/skins/skin-center/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/aggregate.mjs](scripts/aggregate.mjs)
- [scripts/aggregate.test.mjs](scripts/aggregate.test.mjs)
- [scripts/banner/banner.html](scripts/banner/banner.html)
- [scripts/banner/shoot.mjs](scripts/banner/shoot.mjs)
- [scripts/export-official-facade](scripts/export-official-facade)
- [scripts/pr-review.mjs](scripts/pr-review.mjs)
- [scripts/pr-review.test.mjs](scripts/pr-review.test.mjs)
- [scripts/update-contributors.mjs](scripts/update-contributors.mjs)

</details>



`dsh-web` is a monorepo collection of plugins, themes, marketplace infrastructure, and a desktop wrapper for the DeepSeek Harness (DSH) Web GUI [README.md:1-5](). It provides an extensible extension architecture where every major feature—such as task automation, mobile remote control, SSH operations, and visual skins—is implemented as an independent Cordis plugin or asset package mounted through profile configuration without modifying DSH source code [README.md:42-46]().

The top-level package aggregates all individual feature plugins into a unified installation target (`@linxin666/dsh-web-all`) [package.json:15-17]() and coordinates compilation, manifest patching, shared runtime code propagation, and market distribution [AGENTS.md:7-14]().

Title: High-Level Monorepo Architecture
```mermaid
graph TD
    Root["root:package.json"] --> Aggregate["dsh-web-all:@linxin666/dsh-web-all"]
    Aggregate --> Patch["cordis.patch.yml:dsh.bundle.patch"]
    Patch --> FeaturePlugins["packages/:feature-plugins"]
    FeaturePlugins --> SkinCenter["packages/skins/skin-center:@linxin666/dsh-client-ui-skin-center"]
    FeaturePlugins --> SharedRuntime["shared/:runtime-core"]
```
Sources: [package.json:6-10](), [packages/skins/skin-center/package.json:1-30](), [AGENTS.md:7-14]()

Title: Plugin Mounting and Execution Pipeline
```mermaid
graph LR
    Manifest["aggregate.yml:aggregate.mjs"] --> PatchFile["cordis.patch.yml"]
    PatchFile --> HostEngine["dsh.bundle:CordisEngine"]
    HostEngine --> ClientInject["client.inject:package.json"]
```
Sources: [package.json:6-10](), [packages/dsh-web-all/package.json:1-30]()

---

## 1.1. Getting Started & Installation

For details on installing the aggregate package into a DSH profile, setting up the pnpm workspace, executing link-profile/e2e-mount scripts, and running development commands, see [Getting Started & Installation](#1.1).

Sources: [README.md:42-45](), [package.json:18-45](), [pnpm-workspace.yaml:1-12]()

---

## 1.2. Plugin Architecture & Cordis Conventions

For details on how a DSH plugin is structured (host half vs. client half), `apply(ctx)` initialization, SDK injections, `cordis.patch.yml` mounting rules, and `package.json` export contracts, see [Plugin Architecture & Cordis Conventions](#1.2).

Sources: [AGENTS.md:1-12](), [packages/dsh-task-board/package.json:1-42](), [packages/skins/skin-center/package.json:1-30]()

---

## 1.3. Shared Runtime Code

For details on the `shared/` directory, settings cards, settings forms, sidebar entry core, panel mount core, git runner, web platform definitions, and `sync-shared.mjs` code propagation, see [Shared Runtime Code](#1.3).

Sources: [AGENTS.md:11-12](), [package.json:40-41]()

---

