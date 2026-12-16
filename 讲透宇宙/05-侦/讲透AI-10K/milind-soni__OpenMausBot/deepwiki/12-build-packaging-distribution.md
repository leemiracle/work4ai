<!-- source: DeepWiki mcp.deepwiki.com · repo milind-soni/OpenMausBot · page 12 Build, Packaging & Distribution · fetched 2026-11-19 -->

# Build, Packaging & Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [apps/docs/package.json](apps/docs/package.json)
- [build/icon.ico](build/icon.ico)
- [build/linux-after-install.sh](build/linux-after-install.sh)
- [build/linux-after-remove.sh](build/linux-after-remove.sh)
- [cloudflare/control-plane/migrations/0011_better_auth_account_issuer.sql](cloudflare/control-plane/migrations/0011_better_auth_account_issuer.sql)
- [cloudflare/control-plane/package.json](cloudflare/control-plane/package.json)
- [cloudflare/control-plane/src/auth.ts](cloudflare/control-plane/src/auth.ts)
- [cloudflare/control-plane/src/otp-rate-limit.ts](cloudflare/control-plane/src/otp-rate-limit.ts)
- [docs/computer-use-integration.md](docs/computer-use-integration.md)
- [docs/linux-desktop.md](docs/linux-desktop.md)
- [electron-builder.yml](electron-builder.yml)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/linux-after-install.test.mjs](scripts/linux-after-install.test.mjs)
- [scripts/testing/file-size-ratchet.test.ts](scripts/testing/file-size-ratchet.test.ts)
- [third_party/puppeteer/LICENSE](third_party/puppeteer/LICENSE)
- [third_party/puppeteer/README.md](third_party/puppeteer/README.md)

</details>



This page provides a high-level overview of the production pipeline for OpenMausBot, covering TypeScript, Swift, and Vite compilation, native staging across macOS, Windows, and Linux, and release distribution channels. 

For comprehensive details on specific sub-topics, follow the child page links below:
- [Native Staging & electron-builder](#12.1) — prepare-cua(.win).mjs, prepare-cloudflared, prepare-browser, after-pack/mac-thin hooks, electron-builder.yml targets, ASAR/extraResources, Linux package verification.
- [CI/CD & Release Workflows](#12.2) — .github/workflows ci.yml scoping and shard weights, release.yml, package-win/linux, npm-package.yml, docker.yml; smoke scripts and docs/releasing.md.
- [Auto-Update System](#12.3) — electron/updater.mjs, updater-coordinator, vendored electron-updater, UpdateBanner/UpdateIndicator, blockmap/mac feed regeneration, AppImage patching, update errors, updates consent.
- [Documentation Site (apps/docs)](#12.4) — Next.js/Fumadocs site in apps/docs: content structure (getting-started, providers, computers, features, self-hosting, mobile, changelog), build and deploy.

---

## 1. Pipeline Overview & Staging Architecture

The build process is orchestrated through tasks defined in `package.json` [package.json:23-84](). It compiles the frontend React SPA via Vite, compiles the Node.js harness server using `esbuild` [scripts/bundle-server.mjs:66-83](), and builds native binaries (such as the Swift speech helper [electron/build-speech-helper.mjs]() and cloudflared connectors [scripts/prepare-cloudflared.mjs:1-63]()) before assembling them via `electron-builder` [electron-builder.yml:1-168]().

Title: Pipeline Staging and Bundling Architecture
```mermaid
graph TD
    subgraph "Build Pipeline Tasks"
      PKG["package.json"] -->|pnpm build| VITE["vite build"]
      PKG -->|pnpm build:server| BND["scripts/bundle-server.mjs"]
      PKG -->|pnpm build:cloudflared| CLF["scripts/prepare-cloudflared.mjs"]
      PKG -->|pnpm build:cua| CUA["scripts/prepare-cua.mjs"]
    end
    subgraph "Packaging Engine"
      CUA --> EB["electron-builder.yml"]
      CLF --> EB
      BND --> EB
      EB -->|afterPack| AFT["scripts/after-pack.mjs"]
    end
```
*Sources:* [package.json:23-84](), [scripts/bundle-server.mjs:66-83](), [electron-builder.yml:27-33](), [scripts/prepare-cloudflared.mjs:1-63]()

For complete details on native tool staging, ASAR resource mapping, and permission hooks, see [Native Staging & electron-builder](#12.1).

---

## 2. CI/CD & Release Workflows

Automated verification and packaging are driven by GitHub Actions workflows. The CI pipeline validates type safety, runs unit and integration tests, and verifies packaging scripts on clean runners [CONTRIBUTING.md:25-40](). Release workflows assemble platform-specific bundles (`.dmg`, `.zip`, `.exe`, `.AppImage`, and `.deb`) and execute verification scripts to ensure SBOM and permission compliance [build/linux-after-install.sh:1-38]().

Title: CI/CD Pipeline and Execution Flows
```mermaid
graph TD
    subgraph "Workflows"
      W1[".github/workflows/ci.yml"] --> S1["pnpm typecheck"]
      W1 --> S2["pnpm test"]
      W2[".github/workflows/release.yml"] --> S3["pnpm package:mac"]
      W2 --> S4["pnpm package:win"]
      W3[".github/workflows/docker.yml"] --> S5["build-server"]
    end
```
*Sources:* [package.json:41-43](), [CONTRIBUTING.md:25-40]()

For complete details on workflow definitions, smoke tests, and release documentation, see [CI/CD & Release Workflows](#12.2).

---

## 3. Auto-Update System

OpenMausBot utilizes `electron-updater` alongside custom companion scripts to handle seamless in-app background updates. Because notarization and code signing can modify binary signatures, post-build feed regeneration ensures checksum consistency across platforms. Differential update blockmaps are managed to optimize bandwidth.

*Sources:* [electron-builder.yml:9-20]()

For details on the updater coordinator, blockmap generation, and AppImage patching, see [Auto-Update System](#12.3).

---

## 4. Documentation Site (`apps/docs`)

The project documentation site is built as a self-contained Next.js application leveraging Fumadocs (`apps/docs`). It houses guides for getting-started, providers, computers, features, self-hosting, mobile companions, and the release changelog.

*Sources:* [package.json:30-32](), [pnpm-lock.yaml:127-184]()

For details on the content structure, build pipeline, and preview deployment, see [Documentation Site (apps/docs)](#12.4).

---

