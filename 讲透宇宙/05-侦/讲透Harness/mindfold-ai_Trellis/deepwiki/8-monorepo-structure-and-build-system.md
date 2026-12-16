<!-- source: DeepWiki mcp.deepwiki.com · repo mindfold-ai/Trellis · page 8 Monorepo Structure and Build System · fetched 2026-11-13 -->

# Monorepo Structure and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.trellis/tasks/archive/2026-03/03-04-init-download-ux/prd.md](.trellis/tasks/archive/2026-03/03-04-init-download-ux/prd.md)
- [.trellis/tasks/archive/2026-03/03-04-init-download-ux/task.json](.trellis/tasks/archive/2026-03/03-04-init-download-ux/task.json)
- [.trellis/tasks/archive/2026-03/03-04-update-skip-spec/task.json](.trellis/tasks/archive/2026-03/03-04-update-skip-spec/task.json)
- [package.json](package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/scripts/check-docs-changelog.js](packages/cli/scripts/check-docs-changelog.js)
- [packages/cli/scripts/check-manifest-continuity.js](packages/cli/scripts/check-manifest-continuity.js)
- [packages/cli/scripts/create-manifest.js](packages/cli/scripts/create-manifest.js)
- [packages/cli/src/configurators/qoder.ts](packages/cli/src/configurators/qoder.ts)
- [packages/cli/src/migrations/manifests/0.3.7.json](packages/cli/src/migrations/manifests/0.3.7.json)
- [packages/cli/src/migrations/manifests/0.5.0-beta.10.json](packages/cli/src/migrations/manifests/0.5.0-beta.10.json)
- [packages/cli/src/migrations/manifests/0.5.0-beta.5.json](packages/cli/src/migrations/manifests/0.5.0-beta.5.json)
- [packages/cli/src/migrations/manifests/0.5.0-beta.9.json](packages/cli/src/migrations/manifests/0.5.0-beta.9.json)
- [packages/cli/src/templates/claude/agents/trellis-research.md](packages/cli/src/templates/claude/agents/trellis-research.md)
- [packages/cli/src/templates/codebuddy/agents/trellis-research.md](packages/cli/src/templates/codebuddy/agents/trellis-research.md)
- [packages/core/package.json](packages/core/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



The Trellis codebase is organized as a **pnpm monorepo** designed to support a high-velocity release cycle for the TypeScript CLI while maintaining a large suite of Python-based automation scripts. The build system bridges these two worlds, ensuring that Python templates and Markdown specifications are correctly bundled into the final NPM distribution.

### High-Level Repository Layout

The repository employs a workspace-based structure centered around two main packages:

- **`packages/cli/`**: The primary TypeScript package providing the `@mindfoldhq/trellis` CLI. It contains the command logic, templates, scripts for build and release, and supports installation as an NPM package with bin executables `trellis` and `tl` [packages/cli/package.json:2-11]().

- **`packages/core/`**: The core SDK package (`@mindfoldhq/trellis-core`) implemented primarily in TypeScript. It contains submodules for channel, memory, task management, and testing utilities utilized by the CLI and downstream services [packages/core/package.json:2-35]().

Supporting these are various build and utility scripts under `packages/cli/scripts/` such as `copy-templates.js` (synchronizes platform templates), `create-manifest.js` (migration manifest creation), `check-manifest-continuity.js` (ensures migration manifest integrity), and `check-docs-changelog.js` (validates release changelog readiness) [packages/cli/package.json:18,32,38]().

At the repository root, the `package.json` orchestrates workspace-wide tasks using pnpm filters such as `build`, `test`, `lint`, and multi-package release commands [package.json:3-13]().

---

### System Architecture Diagram

This diagram visualizes the main code entities and how they flow through the build and release system into the final CLI deliverable:

```mermaid
---
title: "Build and Distribution Pipeline Flow"
---
graph TD
    subgraph "SourceSpace [packages/cli/src/]"
        TS["TypeScript Source (*.ts)"]
        PY["Python Templates (*.py)"]
        MD["Spec Templates (*.md)"]
        MAN_SRC["Migration Manifest JSON"]
    end

    subgraph "BuildPipeline"
        TSC["tsc (TypeScript Compiler)"]
        CT["copy-templates.js (Template Sync)"]
        CM["create-manifest.js (Manifest Creation)"]
    end

    subgraph "DistributionSpace [packages/cli/dist/]"
        JS["Compiled JavaScript"]
        BPY["Bundled Python Scripts"]
        BMD["Bundled Markdown Specs"]
        MAN_DIST["Migration Manifests JSON"]
    end

    TS --> TSC --> JS
    PY --> CT --> BPY
    MD --> CT --> BMD
    MAN_SRC --> CM --> MAN_DIST

    JS & BPY & BMD & MAN_DIST --> BIN

    BIN["bin/trellis.js (Entrypoint CLI)"]
```

Sources: [packages/cli/package.json:16-18](), [packages/cli/package.json:38](), [packages/cli/package.json:8-11](), [packages/cli/scripts/create-manifest.js:45-46]()

---

### Build Pipeline and Scripts

The build lifecycle centers around pnpm scripts defined in `packages/cli/package.json`. The main build command orchestrates cleaning the `dist/` directory, compiling TypeScript files using `tsc`, and synchronizing templates via `copy-templates.js` [packages/cli/package.json:16-18]().

Additionally, `create-manifest.js` generates migration manifests that document versioned schema changes, enabling safe upgrade paths for users. This script supports interactive CLI prompts or JSON input and ensures manifests are not overwritten for versions already published on NPM [packages/cli/scripts/create-manifest.js:1-186]().

For granular details on the build commands, scripts, and template handling, see [Build Pipeline and Scripts](#8.1).

Sources: [packages/cli/package.json:16-18](), [packages/cli/scripts/create-manifest.js:1-186]()

---

### Migration Manifest and Release Pipeline

Migration manifests are stored as versioned JSON files in `src/migrations/manifests/`. They describe breaking changes, recommended migrations, and controlled file rename/deletion steps. The `create-manifest.js` script is the entrypoint for authoring these manifests and enforces guards against overwriting manifests for any version already published on NPM [packages/cli/src/migrations/manifests/0.5.0-beta.10.json:1-9](), [packages/cli/scripts/create-manifest.js:71-92]().

To protect release integrity, the release pipeline includes:

- **Manifest Continuity Check**: Before publishing, `check-manifest-continuity.js` confirms that all published versions have corresponding local migration manifests, preventing silent upgrade failures for end-users [packages/cli/scripts/check-manifest-continuity.js:1-136]().

- **Docs Changelog Validation**: The `check-docs-changelog.js` script ensures the documentation site contains the appropriate changelog files for the target release version before allowing beta, RC, or stable promotions [packages/cli/scripts/check-docs-changelog.js:1-93]().

The release workflow is codified in npm scripts in `packages/cli/package.json`, supporting patch, minor, major, beta, rc, and promote flows [packages/cli/package.json:32-37](). The root `package.json` provides convenience pnpm commands which filter into the CLI package release commands [package.json:14-19]().

---

**Release Workflow Mapping: Natural Language to Code**

```mermaid
---
title: "Release Workflow and Guard Entities"
---
graph LR
    subgraph "CodeEntities"
        PKG_CLI["packages/cli/package.json"]
        MANIFESTS["src/migrations/manifests/*.json"]
        SCRIPT_CREATE["scripts/create-manifest.js"]
        SCRIPT_CHECK_DOCS["scripts/check-docs-changelog.js"]
        SCRIPT_CHECK_MANIFEST["scripts/check-manifest-continuity.js"]
    end

    subgraph "ReleaseGuards"
        GUARD_PUB["guardAgainstPublishedManifest()"]
        GUARD_NPM["versionOnNpm()"]
        PRE_FLIGHT["release-preflight.js"]
    end

    subgraph "ReleaseActions"
        RELEASE_BETA["pnpm release:beta"]
        RELEASE_RC["pnpm release:rc"]
        RELEASE_PROMOTE["pnpm release:promote"]
        RELEASE_PATCH["pnpm release"]
    end

    RELEASE_BETA & RELEASE_RC & RELEASE_PROMOTE --> SCRIPT_CREATE
    SCRIPT_CREATE --> GUARD_PUB
    GUARD_PUB --> GUARD_NPM
    GUARD_NPM --> PKG_CLI
    PRE_FLIGHT --> GUARD_NPM

    MANIFESTS -.-> PKG_CLI
    PKG_CLI -.-> GIT_TAG["Git Tag vX.Y.Z"]

    RELEASE_BETA --> SCRIPT_CHECK_DOCS
    RELEASE_RC --> SCRIPT_CHECK_DOCS
    RELEASE_PROMOTE --> SCRIPT_CHECK_DOCS
    RELEASE_BETA --> SCRIPT_CHECK_MANIFEST
    RELEASE_RC --> SCRIPT_CHECK_MANIFEST
    RELEASE_PROMOTE --> SCRIPT_CHECK_MANIFEST
```

Sources: [packages/cli/package.json:32-37](), [packages/cli/scripts/create-manifest.js:54-92](), [package.json:20-21](), [packages/cli/scripts/check-docs-changelog.js:1-93](), [packages/cli/scripts/check-manifest-continuity.js:1-136]()

For complete details, see [Release and Versioning](#8.2).

---

### CI/CD Configuration

Continuous Integration for Trellis is implemented using GitHub Actions. The CI system orchestrates:

- **Validation**: Runs on every pull request, invoking workspace-wide linting (`pnpm lint`), TypeScript type checking (`pnpm typecheck`), and test suites (`vitest`) [package.json:4-13](). Python linting is also executed using `basedpyright`, ensuring consistent style and syntax for Python components [packages/cli/package.json:29]().

- **Build Verification**: Confirms `pnpm build` produces expected output for both `@mindfoldhq/trellis-core` and the CLI before running tests, ensuring code correctness in all workspace packages [package.json:6-13](), [packages/cli/package.json:16-18]().

- **Pre-commit Hooks**: Managed by `husky` and `lint-staged` ensure code quality and that submodules remain synchronized pre-commit [package.json:23-26]().

The Node.js version requirement (`>=18.17.0`) is enforced via `engines` in package manifests for consistent runtime environments [packages/core/package.json:71-73](), [packages/cli/package.json:77-79]().

Sources: [package.json:1-13](), [packages/cli/package.json:15-38](), [packages/cli/package.json:29](), [package.json:23-26]()

---

### Monorepo Package Dependencies Relation

```mermaid
---
title: "Monorepo Workspace Dependencies"
---
graph TD
    CLI["@mindfoldhq/trellis packages/cli"]
    CORE["@mindfoldhq/trellis-core packages/core"]

    CLI -->|workspace| CORE
```

Sources: [packages/cli/package.json:55-56](), [package.json:3-13]()

---

This page provides a high-level overview of the monorepo layout, build tools, manifest system, release workflow, and CI configuration. For deep dives into the build scripts and release procedures, refer to these child pages:

- [Build Pipeline and Scripts](#8.1)  
- [Release and Versioning](#8.2)

---

# Summary

- The Trellis monorepo uses pnpm workspaces with main packages in `packages/core` and `packages/cli`.
- The CLI package bundles TypeScript source, Python templates, and Markdown specs through a multi-step build pipeline into a distributable NPM package with CLI executables.
- Migration manifests safeguard upgrade paths and are tightly integrated into the release scripts, with continuity checks guarding published releases.
- The release procedure includes pre-flight checks ensuring changelog docs presence and manifest integrity.
- CI uses GitHub Actions to rigorously validate code quality, test passing, and reproducible builds across the monorepo.

Sources:  
[packages/cli/package.json](), [packages/core/package.json](), [package.json](), [packages/cli/scripts/create-manifest.js](), [packages/cli/scripts/check-manifest-continuity.js](), [packages/cli/scripts/check-docs-changelog.js]()

---

