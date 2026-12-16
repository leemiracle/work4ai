<!-- source: DeepWiki mcp.deepwiki.com · repo ParadevAI/Paradev · page 7 Infrastructure, CI/CD & Observability · fetched 2026-11-19 -->

# Infrastructure, CI/CD & Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.env.local.example](.env.local.example)
- [.github/prompts/triage-issue.md](.github/prompts/triage-issue.md)
- [.github/templates/preview-comment.md](.github/templates/preview-comment.md)
- [.github/workflows/build-desktop.yml](.github/workflows/build-desktop.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/cleanup-preview.yml](.github/workflows/cleanup-preview.yml)
- [.github/workflows/deploy-preview.yml](.github/workflows/deploy-preview.yml)
- [.github/workflows/deploy-production.yml](.github/workflows/deploy-production.yml)
- [.github/workflows/release-desktop-canary.yml](.github/workflows/release-desktop-canary.yml)
- [.github/workflows/release-desktop.yml](.github/workflows/release-desktop.yml)
- [.github/workflows/triage-issue.yml](.github/workflows/triage-issue.yml)
- [apps/api/src/env.ts](apps/api/src/env.ts)
- [apps/api/src/proxy.ts](apps/api/src/proxy.ts)
- [apps/desktop/.gitignore](apps/desktop/.gitignore)
- [apps/desktop/electron-builder.ts](apps/desktop/electron-builder.ts)
- [apps/desktop/runtime-dependencies.ts](apps/desktop/runtime-dependencies.ts)
- [apps/desktop/scripts/check-runtime-dependencies.ts](apps/desktop/scripts/check-runtime-dependencies.ts)
- [apps/desktop/scripts/copy-native-modules.ts](apps/desktop/scripts/copy-native-modules.ts)
- [apps/desktop/scripts/generate-file-icons.ts](apps/desktop/scripts/generate-file-icons.ts)
- [apps/desktop/scripts/validate-native-runtime.ts](apps/desktop/scripts/validate-native-runtime.ts)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/RightSidebar/FilesView/components/RenameInput/RenameInput.tsx](apps/desktop/src/renderer/screens/main/components/WorkspaceView/RightSidebar/FilesView/components/RenameInput/RenameInput.tsx)
- [packages/trpc/package.json](packages/trpc/package.json)
- [packages/trpc/src/env.ts](packages/trpc/src/env.ts)

</details>



## Purpose and Scope

This page provides a high-level overview of the CI/CD pipelines, release automation, deployment targets, environment management, and observability stacks powering Paradev. Paradev employs GitHub Actions for continuous integration, Neon for Postgres database branching in previews, Vercel for cloud backend deployments, and custom packaging scripts for Electron desktop and CLI distributions. 

For full technical details, see the child pages:
- [Deployment Pipelines](#7.1) — covers `.github/workflows/deploy-production.yml` [.github/workflows/deploy-production.yml:1-60]() and `.github/workflows/deploy-preview.yml` [.github/workflows/deploy-preview.yml:21-51](), Neon preview branches, migration lock/retry logic, and Vercel deployments.
- [Release Pipelines for Desktop & CLI](#7.2) — covers `.github/workflows/build-desktop.yml` [.github/workflows/build-desktop.yml:1-35](), `.github/workflows/release-desktop.yml` [.github/workflows/release-desktop.yml:1-34](), code signing keychains, and native bundling [apps/desktop/electron-builder.ts:1-75]().
- [Telemetry, Analytics & Testing](#7.3) — covers environment validation schemas [apps/api/src/env.ts:1-35](), Sentry error tracking, PostHog telemetry, and CI test suites [.github/workflows/ci.yml:137-180]().

---

## 7.1 Deployment Pipelines

Production and preview deployments are fully automated via GitHub Actions workflows. When pull requests are opened, `deploy-preview.yml` provisions isolated Neon database branches and deploys preview aliases to Vercel. Production deployments triggered on pushes to `main` via `deploy-production.yml` execute database migrations with strict timeout and deadlock retry logic before rolling out backend updates to Vercel.

```mermaid
graph TD
    PR["Pull Request Event"] --> PreviewWF["github/workflows/deploy-preview.yml"]
    PreviewWF --> NeonBranch["neondatabase/create-branch-action"]
    PreviewWF --> VercelPreview["Vercel Preview Deploys"]
    
    Push["Push to main"] --> ProdWF["github/workflows/deploy-production.yml"]
    ProdWF --> DBQuery["packages/db Migration & Lock Check"]
    DBQuery --> VercelApi["Deploy API to Vercel"]
```
*Sources: [.github/workflows/deploy-production.yml:12-60](), [.github/workflows/deploy-preview.yml:21-94]()*

For deep technical documentation, see [Deployment Pipelines](#7.1).

---

## 7.2 Release Pipelines for Desktop & CLI

Desktop application packaging and publishing are handled through reusable GitHub Actions workflows (`build-desktop.yml` and `release-desktop.yml`). These pipelines compile TypeScript across multiple architectures, materialize symlinked Bun modules for `electron-builder`, configure macOS signing keychains, and generate auto-update manifests (`latest-mac.yml`, `latest-linux.yml`).

```mermaid
graph TD
    Tag["Tag desktop-v*.*.*"] --> ReleaseWF[".github/workflows/release-desktop.yml"]
    ReleaseWF --> BuildWF[".github/workflows/build-desktop.yml"]
    BuildWF --> CopyMod["apps/desktop/scripts/copy-native-modules.ts"]
    CopyMod --> Builder["apps/desktop/electron-builder.ts"]
    Builder --> Artifacts["Release Artifacts (.dmg, .zip, .AppImage)"]
```
*Sources: [.github/workflows/build-desktop.yml:1-35](), [.github/workflows/release-desktop.yml:1-34](), [apps/desktop/electron-builder.ts:73-90](), [apps/desktop/scripts/copy-native-modules.ts:16-35]()*

For deep technical documentation, see [Release Pipelines for Desktop & CLI](#7.2).

---

## 7.3 Telemetry, Analytics & Testing

Paradev enforces rigorous validation across all runtime configuration values using `@t3-oss/env-nextjs` and `@t3-oss/env-core` schemas (`apps/api/src/env.ts` and `packages/trpc/src/env.ts`). Observability integrates Sentry error reporting and PostHog analytics across cloud services and desktop wrappers, while CI workflows (`.github/workflows/ci.yml`) execute linting, typechecking, and integration test suites.

```mermaid
graph TD
    EnvLoad["Runtime Startup"] --> ApiEnv["apps/api/src/env.ts"]
    EnvLoad --> TrpcEnv["packages/trpc/src/env.ts"]
    ApiEnv --> Validate["Zod Schema Verification"]
    TrpcEnv --> Validate
    Validate --> Telemetry["Sentry & PostHog Telemetry"]
```
*Sources: [apps/api/src/env.ts:1-15](), [packages/trpc/src/env.ts:1-15](), [.github/workflows/ci.yml:1-25]()*

For deep technical documentation, see [Telemetry, Analytics & Testing](#7.3).

---

