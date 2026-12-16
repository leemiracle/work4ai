<!-- source: DeepWiki mcp.deepwiki.com · repo backnotprop/plannotator · page 6 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/renovate.json](.github/renovate.json)
- [.github/workflows/dast.yml](.github/workflows/dast.yml)
- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [.github/workflows/inbox-claude-code.yml](.github/workflows/inbox-claude-code.yml)
- [.github/workflows/inbox-e2e.yml](.github/workflows/inbox-e2e.yml)
- [.github/workflows/inbox-pi.yml](.github/workflows/inbox-pi.yml)
- [.github/workflows/relay.yml](.github/workflows/relay.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/security.yml](.github/workflows/security.yml)
- [docs/agent-guides/project-and-development.md](docs/agent-guides/project-and-development.md)
- [scripts/ci-e2e-shard.test.ts](scripts/ci-e2e-shard.test.ts)
- [scripts/ci-e2e-shard.ts](scripts/ci-e2e-shard.ts)
- [tests/e2e/inbox-reply-draft-files.spec.ts](tests/e2e/inbox-reply-draft-files.spec.ts)
- [tests/e2e/shard-times.json](tests/e2e/shard-times.json)

</details>



This section covers everything needed to work on the Plannotator source code: building the monorepo from scratch, running tests, executing the CI/CD release pipeline, adhering to project conventions, and maintaining security postures. As a parent page, this section provides a high-level overview of development workflows and links to specialized child pages for deep dives. For end-user installation and runtime configuration, see [Getting Started](#2) and [Operations](#8).

---

## Repository at a Glance

Plannotator is a [Bun](https://bun.sh) workspaces monorepo. The root `package.json` and agent guides define the workspace layout across applications and shared packages [docs/agent-guides/project-and-development.md:7-65]().

**Monorepo Layout**

| Path | npm Package Name | Role |
|---|---|---|
| `apps/hook` | `@plannotator/hooks` | Claude Code hook binary, plan/review SPA, and Inbox window [docs/agent-guides/project-and-development.md:12-18]() |
| `apps/opencode-plugin` | `@plannotator/opencode` | OpenCode plugin (published to npm) [docs/agent-guides/project-and-development.md:19-25]() |
| `apps/pi-extension` | `@plannotator/pi-extension` | Pi coding agent extension [docs/agent-guides/project-and-development.md:18]() |
| `apps/dsh-plugin` | `@plannotator/dsh` | DeepSeek Harness plugin [docs/agent-guides/project-and-development.md:33-41]() |
| `packages/server` | `@plannotator/server` | Shared Bun HTTP server implementations and API endpoints [docs/agent-guides/project-and-development.md:9-10]() |
| `packages/ui` | *(private)* | Shared React UI components and seam patterns [docs/agent-guides/project-and-development.md:5-6]() |
| `packages/editor` | `@plannotator/editor` | Plan editor React application [docs/agent-guides/project-and-development.md:9-10]() |
| `packages/review-editor` | `@plannotator/review-editor` | Code review React application [docs/agent-guides/project-and-development.md:9-10]() |
| `packages/shared` | `@plannotator/shared` | Cross-runtime types, configuration, and utility logic [docs/agent-guides/project-and-development.md:9-10]() |

Sources: [docs/agent-guides/project-and-development.md:7-65]()

---

## Workspace Dependency Graph

The diagram below maps workspace identifiers to their package names and shows how shared packages and servers feed application entry points.

```mermaid
graph TD
  subgraph "Packages"
    shared["packages/shared\n@plannotator/shared"]
    ui["packages/ui\n(UI Components)"]
    editor["packages/editor\n@plannotator/editor"]
    review_editor["packages/review-editor\n@plannotator/review-editor"]
    server["packages/server\n@plannotator/server"]
  end

  subgraph "Applications"
    hook["apps/hook\n@plannotator/hooks"]
    opencode["apps/opencode-plugin\n@plannotator/opencode"]
    pi["apps/pi-extension\n@plannotator/pi-extension"]
    dsh["apps/dsh-plugin\n@plannotator/dsh"]
  end

  shared --> server
  server --> opencode
  server --> pi
  server --> dsh
  ui --> editor
  ui --> review_editor
  editor --> hook
  review_editor --> hook
  review_editor --> pi
  shared --> editor
  shared --> review_editor
```

Sources: [docs/agent-guides/project-and-development.md:7-65]()

---

## Sub-Topics in the Development Guide

### 6.1. Building from Source
Working locally requires cloning the repository, installing dependencies via `bun install`, executing application-specific build scripts, and vendoring assets where necessary (such as `apps/pi-extension/vendor.sh`) [.github/workflows/release.yml:76-81](). Developers can spin up local dev servers or run apps without a backend using static test harnesses.
- For details, see [Building from Source](#6.1).

### 6.2. Testing
Plannotator employs a comprehensive testing strategy comprising Bun unit tests, `happy-dom` component tests, and parallelized Playwright E2E test suites managed via sharding (`scripts/ci-e2e-shard.ts`) [.github/workflows/inbox-e2e.yml:26-27](). Test helpers, fixtures, agent CLI stubs, and specialized connector proofs (such as Pi and Claude Code mod proofs) ensure robust parity [.github/workflows/inbox-pi.yml:5-10]().
- For details, see [Testing](#6.2).

### 6.3. Release Process
CI/CD workflows defined in `.github/workflows/release.yml` govern tagged releases [.github/workflows/release.yml:1-6](). This pipeline handles cross-platform binary compilation via Bun (`bun build --compile`), runtime trust gates, npm package publication, checksum generation, and SLSA provenance attestations [.github/workflows/release.yml:136-158]().
- For details, see [Release Process](#6.3).

### 6.4. Contributing and Project Conventions
Contributors follow internal specifications and guidelines maintained in `docs/agent-guides/` and the `adr/` directory (covering design decisions, specs, and research). Monorepo automation utilizes `.agents/skills`, and code changes flow cleanly through standardized contribution workflows [docs/agent-guides/project-and-development.md:1-65]().
- For details, see [Contributing and Project Conventions](#6.4).

### 6.5. Security Practices
Security is enforced through automated scanning tools including Gitleaks, Semgrep, Trivy, and Grype [.github/workflows/security.yml:1-35](). Dynamic Application Security Testing (DAST) workflows via ZAP, loopback binding restrictions, origin/host guards, iframe sandboxing, and attachment sniffing protect users against runtime vulnerabilities [.github/workflows/dast.yml:1-22]().
- For details, see [Security Practices](#6.5).

Sources: [.github/workflows/release.yml:1-158](), [.github/workflows/inbox-e2e.yml:1-27](), [.github/workflows/inbox-pi.yml:1-10](), [.github/workflows/security.yml:1-35](), [.github/workflows/dast.yml:1-22](), [docs/agent-guides/project-and-development.md:1-65]()

---

