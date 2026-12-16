<!-- source: DeepWiki mcp.deepwiki.com · repo stablyai/orca · page 9 Build, Packaging & Release · fetched 2026-11-19 -->

# Build, Packaging & Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/prepare-dependency-audit/action.yml](.github/actions/prepare-dependency-audit/action.yml)
- [.github/workflows/adhoc-mac-build.yml](.github/workflows/adhoc-mac-build.yml)
- [.github/workflows/daily-mac-build.yml](.github/workflows/daily-mac-build.yml)
- [.github/workflows/dependency-security.yml](.github/workflows/dependency-security.yml)
- [.github/workflows/dev-channel-win-build.yml](.github/workflows/dev-channel-win-build.yml)
- [.github/workflows/dev-channel-win-publish.yml](.github/workflows/dev-channel-win-publish.yml)
- [.github/workflows/hourly-mac-build.yml](.github/workflows/hourly-mac-build.yml)
- [.github/workflows/node-server-tests.yml](.github/workflows/node-server-tests.yml)
- [.github/workflows/release-cut.yml](.github/workflows/release-cut.yml)
- [.github/workflows/release-mac-build.yml](.github/workflows/release-mac-build.yml)
- [.github/workflows/ssh-hostile-hosts.yml](.github/workflows/ssh-hostile-hosts.yml)
- [.github/workflows/ssh-windows-hosts.yml](.github/workflows/ssh-windows-hosts.yml)
- [.github/workflows/wsl-orcad-e2e-frozen-runner-retry.yml](.github/workflows/wsl-orcad-e2e-frozen-runner-retry.yml)
- [.github/workflows/wsl-orcad-e2e.yml](.github/workflows/wsl-orcad-e2e.yml)
- [config/build-plugins/cli-main-entry-names.ts](config/build-plugins/cli-main-entry-names.ts)
- [config/build-plugins/rollup-warning-filter.ts](config/build-plugins/rollup-warning-filter.ts)
- [config/cargo-deny.toml](config/cargo-deny.toml)
- [config/dependency-security.md](config/dependency-security.md)
- [config/electron-builder.config.cjs](config/electron-builder.config.cjs)
- [config/scripts/development/launch/run-electron-vite-dev.mjs](config/scripts/development/launch/run-electron-vite-dev.mjs)
- [config/scripts/plugin-authoring/content-validation/validate-plugin-files.mjs](config/scripts/plugin-authoring/content-validation/validate-plugin-files.mjs)
- [config/scripts/release/publication/create-draft-release.mjs](config/scripts/release/publication/create-draft-release.mjs)
- [config/scripts/release/publication/create-draft-release.test.mjs](config/scripts/release/publication/create-draft-release.test.mjs)
- [config/scripts/web-build/execution/run-vite-web-build.mjs](config/scripts/web-build/execution/run-vite-web-build.mjs)
- [docs/reference/plugin-authoring.md](docs/reference/plugin-authoring.md)
- [docs/reference/plugin-listing-policy.md](docs/reference/plugin-listing-policy.md)
- [electron.vite.config.ts](electron.vite.config.ts)
- [skill-guides/orca-cli/references/plugins.md](skill-guides/orca-cli/references/plugins.md)
- [skill-guides/orca-plugin-authoring.md](skill-guides/orca-plugin-authoring.md)
- [skill-guides/orca-plugin-authoring/references/cli.md](skill-guides/orca-plugin-authoring/references/cli.md)
- [skill-guides/orca-plugin-authoring/references/recipes.md](skill-guides/orca-plugin-authoring/references/recipes.md)
- [skill-guides/orca-plugin-authoring/references/workflow.md](skill-guides/orca-plugin-authoring/references/workflow.md)
- [src/cli/plugins/authoring/plugin-folder-validation.ts](src/cli/plugins/authoring/plugin-folder-validation.ts)
- [src/cli/specs/plugin-view.ts](src/cli/specs/plugin-view.ts)
- [src/cli/specs/plugin.ts](src/cli/specs/plugin.ts)
- [src/main/claude/__fixtures__/claude-agent-sdk-scripted-cli.mjs](src/main/claude/__fixtures__/claude-agent-sdk-scripted-cli.mjs)
- [src/main/plugins/artifacts/plugin-contained-artifact.ts](src/main/plugins/artifacts/plugin-contained-artifact.ts)
- [src/main/plugins/artifacts/plugin-host-call-validation.test.ts](src/main/plugins/artifacts/plugin-host-call-validation.test.ts)
- [src/main/plugins/artifacts/plugin-host-call-validation.ts](src/main/plugins/artifacts/plugin-host-call-validation.ts)
- [src/main/plugins/panels/plugin-panel-bridge.ts](src/main/plugins/panels/plugin-panel-bridge.ts)
- [vite.web.config.ts](vite.web.config.ts)

</details>



This page provides a high-level overview of how Orca's source code is built, packaged, and released as production-ready applications. It focuses on packaging configurations using `electron-builder` [config/electron-builder.config.cjs:1-5](), platform-specific build/signing/notarization requirements, native dependency management [config/scripts/rebuild-native-deps.mjs:1-10](), and GitHub Actions pipelines for continuous integration and release control [`.github/workflows/release-cut.yml:1-10]()]. 

As a parent page, this section summarizes high-level concerns. For detailed technical implementation, workflows, and subsystem assets, refer to the child pages:
- For CI pipelines, test sharding, and E2E suites, see [CI/CD & Testing](#9.1).
- For AI agent skills, repo guidelines, and lint ratchets, see [Agent Skills & AI Coding Guidelines](#9.2).
- For telemetry events, crash reporting, and operational reliability gates, see [Diagnostics, Telemetry & Reliability Gates](#9.3).
- For the Next.js documentation site and release assets, see [Documentation Site & Assets](#9.4).

---

## Packaging Configuration

Orca uses `electron-builder` to produce distributable applications for Windows, macOS, and Linux. The main packaging configuration resides in `config/electron-builder.config.cjs`, defining platform-specific resource inclusions, exclusions, native binary handling, and post-package verification [config/electron-builder.config.cjs:1-154]().

### Diagram: Packaging Architecture (Code Entity Space)
```mermaid
graph TD
    Config["electron-builder.config.cjs \n \"config/electron-builder.config.cjs\""] --> AsarPack["ASAR Archive \"app.asar\" \n \"config/electron-builder.config.cjs\""]
    Config --> ExtraRes["extraResources \n \"config/electron-builder.config.cjs\""]
    ExtraRes --> Relay["out/relay \n \"config/electron-builder.config.cjs\""]
    ExtraRes --> Skills["resources/skills \n \"config/electron-builder.config.cjs\""]
    ExtraRes --> Plugins["resources/plugins/launch \n \"config/electron-builder.config.cjs\""]
    Config --> Rebuild["electronBuilderNativeRebuild \n \"config/electron-builder.config.cjs\""]
```
Sources: [config/electron-builder.config.cjs:1-154]()

- **ASAR Packaging:** Most runtime code is compressed inside `app.asar`. Critical runtime binaries, CLI tools (`out/cli/**`), and process hosts are left unpacked as `extraResources` for direct execution [config/electron-builder.config.cjs:108-154]().
- **Source Exclusion:** Development trees (`src/`, `config/`, `mobile/`, `native/`) and tests are pruned from packaged builds to optimize download sizes [config/scripts/electron-builder-config.test.mjs:25-44]().

Sources: [config/electron-builder.config.cjs:1-154](), [config/scripts/electron-builder-config.test.mjs:25-44]()

---

## macOS Hardened Runtime & Notarization

macOS builds leverage Apple's Hardened Runtime and automated notarization via environment flags (`ORCA_MAC_RELEASE`, `ORCA_MAC_HOURLY`, `ORCA_MAC_ADHOC`) [config/electron-builder.config.cjs:65-80](). Helper executables such as notification status handlers are signed with specialized entitlements and placed under `Contents/MacOS` [config/scripts/electron-builder-config.test.mjs:122-128]().

Sources: [config/electron-builder.config.cjs:65-80](), [config/scripts/electron-builder-config.test.mjs:122-128]()

---

## Release Pipeline & Channels

Release orchestration is managed through GitHub Actions (`.github/workflows/release-cut.yml`, `.github/workflows/hourly-mac-build.yml`, `.github/workflows/daily-mac-build.yml`), automating version bumping, artifact matrices, code signing, and publishing [`.github/workflows/release-cut.yml:1-50](), [.github/workflows/hourly-mac-build.yml:1-35](), [.github/workflows/daily-mac-build.yml:1-35]()].

### Diagram: Release Orchestration Flow (Code Entity Space)
```mermaid
graph TD
    WorkflowDispatch["release-cut.yml \n \".github/workflows/release-cut.yml\""] --> ResolveRef["resolveRefSha() \n \".github/workflows/release-cut.yml\""]
    ResolveRef --> DraftRel["createDraftRelease() \n \"config/scripts/create-draft-release.mjs\""]
    DraftRel --> BuildMatrix["build matrix (win32, darwin, linux) \n \"config/electron-builder.config.cjs\""]
    BuildMatrix --> SignPath["SignPath Windows Signing \n \"config/electron-builder.config.cjs\""]
    BuildMatrix --> Notarize["macOS Notarization \n \"config/electron-builder.config.cjs\""]
```
Sources: [`.github/workflows/release-cut.yml:1-50](), [config/electron-builder.config.cjs:1-154](), [config/scripts/create-draft-release.mjs:1-50]()

Sources: [`.github/workflows/release-cut.yml:1-50](), [.github/workflows/hourly-mac-build.yml:1-35](), [.github/workflows/daily-mac-build.yml:1-35]()

---

## Native Dependency Management

Native modules like `node-pty` and `@vscode/windows-process-tree` require strict ABI compatibility with the Electron runtime. Rebuilding and validation scripts ensure binary compatibility across platforms [config/scripts/rebuild-native-deps.mjs:1-10]().

- **Rebuild Script:** `config/scripts/rebuild-native-deps.mjs` handles module compilation against the target Electron version [config/scripts/rebuild-native-deps.mjs:1-169]().
- **Pruning:** `config/packaged-runtime-node-modules.cjs` strips out-of-architecture binaries prior to packaging [config/packaged-runtime-node-modules.cjs:199-203]().

Sources: [config/scripts/rebuild-native-deps.mjs:1-169](), [config/packaged-runtime-node-modules.cjs:199-203]()

---

## Child Pages & Detailed Scoping

For detailed technical guides and deep dives into specific subsystems, refer to the child pages:
- **[CI/CD & Testing](#9.1)** — Detailed breakdowns of GitHub Actions workflow files, PR validation matrices, E2E sharding, and test execution harnesses.
- **[Agent Skills & AI Coding Guidelines](#9.2)** — Documentation on `skills/`, repo rules (`AGENTS.md`/`CLAUDE.md`), and validation scripts.
- **[Diagnostics, Telemetry & Reliability Gates](#9.3)** — Telemetry collection, crash reporting schemas, and operational ratchets.
- **[Documentation Site & Assets](#9.4)** — Next.js docs site (`docs/`), reference materials, and asset generation pipelines.

---

