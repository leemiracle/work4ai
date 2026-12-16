<!-- source: DeepWiki mcp.deepwiki.com · repo ningbainb/deepseek-harness-desktop · extra page Profiles, Runtime Baseline & Integrity · fetched 2026-11-13 -->

# Profiles, Runtime Baseline & Integrity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/dsh-desktop/package.json](apps/dsh-desktop/package.json)
- [apps/dsh-desktop/runtime-support/community-plugin-quality.json](apps/dsh-desktop/runtime-support/community-plugin-quality.json)
- [apps/dsh-desktop/runtime-support/known-good.json](apps/dsh-desktop/runtime-support/known-good.json)
- [apps/dsh-desktop/runtime-support/supported-runtimes.json](apps/dsh-desktop/runtime-support/supported-runtimes.json)
- [apps/dsh-desktop/scripts/direct-start-matrix-runner.mjs](apps/dsh-desktop/scripts/direct-start-matrix-runner.mjs)
- [apps/dsh-desktop/scripts/verify-packaged-orphaned-managed-link.mjs](apps/dsh-desktop/scripts/verify-packaged-orphaned-managed-link.mjs)
- [apps/dsh-desktop/scripts/verify-profile-migration.mjs](apps/dsh-desktop/scripts/verify-profile-migration.mjs)
- [apps/dsh-desktop/src/extensions/plugin-compatibility.mjs](apps/dsh-desktop/src/extensions/plugin-compatibility.mjs)
- [apps/dsh-desktop/src/pnpm-lock-graph.mjs](apps/dsh-desktop/src/pnpm-lock-graph.mjs)
- [apps/dsh-desktop/src/profile.mjs](apps/dsh-desktop/src/profile.mjs)
- [apps/dsh-desktop/src/runtime-baseline.mjs](apps/dsh-desktop/src/runtime-baseline.mjs)
- [apps/dsh-desktop/src/runtime-graph-validator.mjs](apps/dsh-desktop/src/runtime-graph-validator.mjs)
- [apps/dsh-desktop/src/runtime-integrity-audit.mjs](apps/dsh-desktop/src/runtime-integrity-audit.mjs)
- [apps/dsh-desktop/src/runtime-package-policy.mjs](apps/dsh-desktop/src/runtime-package-policy.mjs)
- [apps/dsh-desktop/test/fixtures/direct-start/3.4.0/home.json](apps/dsh-desktop/test/fixtures/direct-start/3.4.0/home.json)
- [apps/dsh-desktop/test/fixtures/direct-start/README.md](apps/dsh-desktop/test/fixtures/direct-start/README.md)
- [apps/dsh-desktop/test/fixtures/direct-start/provenance.json](apps/dsh-desktop/test/fixtures/direct-start/provenance.json)
- [apps/dsh-desktop/test/packaged-direct-start-matrix.test.mjs](apps/dsh-desktop/test/packaged-direct-start-matrix.test.mjs)
- [apps/dsh-desktop/test/plugin-compatibility.test.mjs](apps/dsh-desktop/test/plugin-compatibility.test.mjs)
- [apps/dsh-desktop/test/pnpm-lock-graph.test.mjs](apps/dsh-desktop/test/pnpm-lock-graph.test.mjs)
- [apps/dsh-desktop/test/profile.test.mjs](apps/dsh-desktop/test/profile.test.mjs)
- [apps/dsh-desktop/test/runtime-baseline.test.mjs](apps/dsh-desktop/test/runtime-baseline.test.mjs)
- [apps/dsh-desktop/test/runtime-graph-validator.test.mjs](apps/dsh-desktop/test/runtime-graph-validator.test.mjs)
- [apps/dsh-desktop/test/runtime-integrity-audit.test.mjs](apps/dsh-desktop/test/runtime-integrity-audit.test.mjs)
- [apps/dsh-desktop/test/runtime-package-policy.test.mjs](apps/dsh-desktop/test/runtime-package-policy.test.mjs)
- [docs/archive/desktop-5.0.0-candidate-17-support-evidence.md](docs/archive/desktop-5.0.0-candidate-17-support-evidence.md)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/dsh-import-boundary.baseline.json](scripts/dsh-import-boundary.baseline.json)
- [scripts/public-schema-validation.test.mjs](scripts/public-schema-validation.test.mjs)
- [scripts/runtime-support.test.mjs](scripts/runtime-support.test.mjs)

</details>



This page details the mechanisms for managing desktop profiles, ensuring the integrity of the DeepSeek Harness (DSH) runtime, and validating the runtime graph. It covers profile composition and migration, the concept of supported runtimes and known-good evidence, the runtime graph validator, and integrity audits.

## Desktop Profile Composition and Migration

The desktop application maintains a user profile that dictates the loaded plugins and their configurations. This profile is a critical component for user experience and application stability. The core logic for profile management resides in `apps/dsh-desktop/src/profile.mjs`().

### Profile Structure

A DSH desktop profile is primarily defined by:
*   `package.json`: This file, located in the profile directory (e.g., `dsh-home/profiles/desktop`), lists the dependencies (plugins) that the runtime should load. It also contains a `dsh.profile.bundles` field specifying the Cordis bundles to activate [apps/dsh-desktop/test/profile.test.mjs:84-95]().
*   `cordis.patch.yml`: This YAML file contains Cordis patches that modify the runtime's behavior or plugin configuration. There can be a `cordis.patch.yml` in the profile directory and another in the `dsh-home` directory [apps/dsh-desktop/test/profile.test.mjs:70-71]().
*   `node_modules`: This directory contains the actual installed packages for the plugins.
*   `pnpm-lock.yaml`: If present, this lockfile ensures deterministic dependency resolution for the profile.

### Built-in and Managed Bundles

The desktop application ships with a set of built-in bundles and manages others. These are defined as constants in `apps/dsh-desktop/src/profile.mjs`():
*   `BUILTIN_BUNDLES`: Essential bundles for the desktop application [apps/dsh-desktop/src/profile.mjs:23-39]().
*   `AGENT_TEAM_PROFILE_BUNDLE` and `AGENT_TEAM_RUNTIME_PACKAGES`: Bundles related to the experimental agent team feature [apps/dsh-desktop/src/profile.mjs:41-46]().
*   `CONTROL_CENTER_RUNTIME_PACKAGES`: Bundles for control center functionalities [apps/dsh-desktop/src/profile.mjs:51-60]().
*   `AGGREGATED_BUNDLES`: Packages that are part of the `@linxin666/dsh-web-ui-all` aggregate. Older desktop profiles might have listed these as top-level bundles, leading to duplicate patch IDs [apps/dsh-desktop/src/profile.mjs:67-89]().
*   `LEGACY_SKIN_PACKAGES`: Older skin packages that are now consolidated into the Skin Center v2 [apps/dsh-desktop/src/profile.mjs:94-105]().
*   `RETIRED_MANAGED_PACKAGES`: Packages that are no longer directly managed by the desktop profile, either because they are now part of an aggregate or replaced by native features [apps/dsh-desktop/src/profile.mjs:131-138]().
*   `CODEX_PROVIDER_CONFLICTS`: Packages that conflict with the native `llm-pi-ai` adapter [apps/dsh-desktop/src/profile.mjs:143-148]().

### Profile Migration

The desktop application handles migration of older profiles to newer versions. This involves:
1.  **Removing retired packages**: The `assertRetiredPackagesAreGone` function in `apps/dsh-desktop/scripts/verify-profile-migration.mjs`() verifies that retired packages and bundles are no longer present in the profile's `package.json`.
2.  **Handling aggregated bundles**: Duplicate entries for `AGGREGATED_BUNDLES` are removed to prevent Cordis from registering their patch IDs twice [apps/dsh-desktop/src/profile.mjs:67-89]().
3.  **Migrating legacy skins**: Older skin packages are removed, as Skin Center v2 now serves their assets from its own directory [apps/dsh-desktop/src/profile.mjs:91-105]().
4.  **Resolving provider conflicts**: Packages that conflict with built-in providers (like `CODEX_PROVIDER_CONFLICTS`) are retired from the profile [apps/dsh-desktop/src/profile.mjs:143-148]().

The `verify-profile-migration.mjs` script [apps/dsh-desktop/scripts/verify-profile-migration.mjs]() is an E2E test that simulates profile migration scenarios, ensuring that legacy configurations are correctly updated. For example, it tests how an invalid legacy skin falls back [apps/dsh-desktop/scripts/verify-profile-migration.mjs:161-169]().

### Profile Management Flow

```mermaid
graph TD
    A[Desktop Application Startup] --> B{Profile Exists?};
    B -- No --> C[Create Default Profile];
    B -- Yes --> D[Load Existing Profile];
    D --> E{Profile Version Compatible?};
    E -- No --> F[Migrate Profile];
    E -- Yes --> G[Apply Cordis Patches];
    C --> G;
    F --> G;
    G --> H[Load Bundles];
    H --> I[Runtime Ready];

    subgraph Profile Management
        C[Create Default Profile]
        F[Migrate Profile]
        G[Apply Cordis Patches]
        H[Load Bundles]
    end

    subgraph Profile Artifacts
        P1[package.json]
        P2[cordis.patch.yml]
        P3[node_modules]
        P4[pnpm-lock.yaml]
    end

    style P1 fill:#ace,stroke:#333,stroke-width:2px
    style P2 fill:#ace,stroke:#333,stroke-width:2px
    style P3 fill:#ace,stroke:#333,stroke-width:2px
    style P4 fill:#ace,stroke:#333,stroke-width:2px

    P1 --- D;
    P2 --- D;
    P3 --- D;
    P4 --- D;
```
Sources:
- `apps/dsh-desktop/src/profile.mjs`
- `apps/dsh-desktop/test/profile.test.mjs`
- `apps/dsh-desktop/scripts/verify-profile-migration.mjs`

## Supported Runtimes and Known-Good Evidence

The desktop application relies on a specific version of the DSH runtime. To ensure stability and compatibility, the application maintains a "runtime baseline" and "known-good evidence."

### Runtime Baseline

The runtime baseline is a snapshot of the expected and verified state of the DSH runtime and its dependencies. This information is stored in `apps/dsh-desktop/runtime-support/known-good.json`().
Key elements of the `known-good.json` file include:
*   `schemaVersion`: Version of the schema.
*   `derived`: Indicates if the file is generated.
*   `supportStatus`: Overall support status (e.g., "supported").
*   `authority`: References to the source files used to generate this evidence, such as `desktopManifest`, `rootManifest`, `lockfile`, `runtimePackageManifest`, and `clientSlotScan` [apps/dsh-desktop/runtime-support/known-good.json:5-11]().
*   `desktop`: Desktop application version and Node.js engine requirements [apps/dsh-desktop/runtime-support/known-good.json:12-17]().
*   `runtime`: Details about the DSH runtime package, including its name, version, integrity hash, and critical files [apps/dsh-desktop/runtime-support/known-good.json:18-38]().
*   `lockfile`: Path and SHA256 hash of the `pnpm-lock.yaml` [apps/dsh-desktop/runtime-support/known-good.json:39-42]().
*   `provider`: Information about the runtime provider, its ID, support status, and capabilities [apps/dsh-desktop/runtime-support/known-good.json:43-89]().
*   `compatPatches`: Details about compatibility patches applied, including the registry path, SHA256 hash, and patch IDs [apps/dsh-desktop/runtime-support/known-good.json:90-104]().
*   `clientSlots`: Client slots identified by the `audit-dsh-coupling.mjs` script [apps/dsh-desktop/runtime-support/known-good.json:105-122]().
*   `packagedRuntimeIdentity`: Information about the packaged runtime's location and execution mode [apps/dsh-desktop/runtime-support/known-good.json:123-133]().

The `createRuntimeBaseline` function in `apps/dsh-desktop/src/runtime-baseline.mjs`() is responsible for generating this baseline.

### Supported Runtimes

The `apps/dsh-desktop/runtime-support/supported-runtimes.json`() file lists the officially supported runtime configurations. This file is also derived and includes:
*   `schemaVersion`, `derived`, `authority`.
*   `entries`: An array of supported runtime configurations. Each entry specifies:
    *   `status`: "supported".
    *   `upstreamVersion`: The version of the upstream DSH runtime.
    *   `providerId`: The ID of the runtime provider.
    *   `desktopRange`: The compatible desktop version range.
    *   `capabilities`: A list of capabilities provided by this runtime, along with their status (e.g., "available", "unsupported") [apps/dsh-desktop/runtime-support/supported-runtimes.json:16-57]().
    *   `verifiedAt`: Date of verification.
    *   `matrixArtifact`: Reference to the `known-good.json` file.
    *   `knownIssues`: Any known issues with this configuration.
    *   `evidence`: Detailed evidence, including package integrity, lockfile hash, supported slots, compatibility patches, and packaged runtime identity [apps/dsh-desktop/runtime-support/supported-runtimes.json:61-116]().

The `scripts/generate-runtime-support.mjs` script is used to generate and check this file [package.json:23-24]().

### Community Plugin Quality Report

The `apps/dsh-desktop/runtime-support/community-plugin-quality.json`() file provides a report on the quality and compatibility of community plugins. It includes:
*   `schemaVersion`, `derived`, `source`.
*   `verifiedAt`, `desktopVersion`, `upstreamVersion`.
*   `entries`: An array of community plugins, each with details like:
    *   `packageName`, `version`, `manifestPath`, `license`.
    *   `compatibility`: Desktop and runtime compatibility ranges, required capabilities, and UI surfaces [apps/dsh-desktop/runtime-support/community-plugin-quality.json:18-38]().
    *   `installScripts`, `build`, `testCombination`, `ci`, `smoke`.
    *   `desktopVerified`: Whether the plugin has been verified by the desktop team.
    *   `requirementsSatisfied`: A breakdown of satisfied requirements (e.g., license, exact version, compatibility declared) [apps/dsh-desktop/runtime-support/community-plugin-quality.json:69-76]().

This report is generated and checked by the `scripts/generate-community-plugin-quality-report.mjs` script [package.json:28-29]().

```mermaid
graph TD
    A[Desktop Application] --> B[Runtime Baseline (known-good.json)];
    B --> C[Supported Runtimes (supported-runtimes.json)];
    C --> D[Community Plugin Quality (community-plugin-quality.json)];

    subgraph Generation & Verification
        G1[scripts/generate-runtime-support.mjs] --> C;
        G2[scripts/generate-community-plugin-quality-report.mjs] --> D;
        G3[apps/dsh-desktop/src/runtime-baseline.mjs::createRuntimeBaseline] --> B;
    end

    subgraph Data Sources
        DS1[apps/dsh-desktop/package.json]
        DS2[pnpm-lock.yaml]
        DS3[apps/dsh-desktop/node_modules/@deepseek-ai/dsh/package.json]
        DS4[scripts/audit-dsh-coupling.mjs]
        DS5[apps/dsh-desktop/runtime-support/supported-runtimes.source.json]
        DS6[apps/dsh-desktop/runtime-support/community-plugin-quality.source.json]
    end

    DS1 --> G3;
    DS2 --> G3;
    DS3 --> G3;
    DS4 --> G3;
    DS5 --> G1;
    DS6 --> G2;

    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
- `apps/dsh-desktop/runtime-support/known-good.json`
- `apps/dsh-desktop/runtime-support/supported-runtimes.json`
- `apps/dsh-desktop/runtime-support/community-plugin-quality.json`
- `apps/dsh-desktop/src/runtime-baseline.mjs`
- `package.json`

## Runtime Graph Validator and Integrity Audits

The desktop application employs a robust system to validate the integrity of the DSH runtime and its dependency graph. This is crucial to prevent tampering and ensure that the expected runtime environment is loaded.

### Runtime Graph Validation

The `validateProtectedRuntimeGraph` function in `apps/dsh-desktop/src/runtime-graph-validator.mjs`() is the core component for validating the runtime's dependency graph. It performs several checks:
1.  **Baseline Comparison**: It compares the installed runtime packages against the established runtime baseline (`known-good.json`).
2.  **Version Conflicts**: It rejects any protected package with a version different from the baseline [apps/dsh-desktop/src/runtime-graph-validator.mjs:108-113]().
3.  **Source Conflicts**: For singleton protected packages, it verifies that their real path matches the expected path in the baseline [apps/dsh-desktop/src/runtime-graph-validator.mjs:115-120]().
4.  **Missing or Replaced Packages**: It detects if a protected package is missing from the profile's `package.json` or if it has been replaced by an unapproved version [apps/dsh-desktop/src/runtime-graph-validator.mjs:70-86]().
5.  **Invalid Package Identity**: It rejects packages with invalid names or versions [apps/dsh-desktop/src/runtime-graph-validator.mjs:101-105]().
6.  **Transitive Version Conflicts**: It checks for protected transitive dependencies in the `pnpm-lock.yaml` that have conflicting versions [apps/dsh-desktop/src/runtime-graph-validator.mjs:100-108]().
7.  **Virtual Store Integrity**: It inspects the `.pnpm` virtual store for any undeclared or conflicting protected packages [apps/dsh-desktop/src/runtime-graph-validator.mjs:144-182]().

The `createRuntimePackagePolicy` function in `apps/dsh-desktop/src/runtime-package-policy.mjs`() defines which packages are considered "protected" and whether they are singletons.

### Lockless Community Graph Inspection

For older desktop profiles that might not have a `pnpm-lock.yaml`, the `inspectLocklessCommunityGraph` function [apps/dsh-desktop/src/runtime-graph-validator.mjs:78-142]() audits the physical `node_modules` tree. This ensures that even in the absence of a lockfile, protected packages still match the immutable application baseline by version and, for singletons, by real path.

### Integrity Audits

The overall integrity of the system is audited through various scripts:
*   `runtime-deps:check`: Checks runtime dependencies [package.json:19]().
*   `runtime-graph:check`: Checks the runtime graph [package.json:20]().
*   `dsh-imports:check`: Checks DSH import boundaries [package.json:22]().
*   `dsh-audit:check`: Audits DSH coupling [package.json:23]().
*   `runtime-support:check`: Checks the supported runtimes [package.json:24]().
*   `runtime-support-matrix:check`: Checks the runtime support matrix [package.json:26]().
*   `community-plugin-quality:check`: Checks community plugin quality [package.json:29]().

These checks are often part of the `verify` script [package.json:32](), which runs a comprehensive suite of integrity and compatibility checks.

### Data Flow for Runtime Graph Validation

```mermaid
graph TD
    A[Desktop Application Startup] --> B[Load Profile];
    B --> C[Read package.json];
    B --> D[Read pnpm-lock.yaml];
    C --> E[Identify Managed & Community Packages];
    D --> F[Parse Lockfile Graph];
    E --> G[Create Runtime Package Policy];
    F --> H[Create Runtime Baseline];
    G --> I[Validate Protected Runtime Graph];
    H --> I;
    I -- Valid --> J[Runtime Starts];
    I -- Invalid --> K[Error: Integrity Violation];

    subgraph Validation Components
        G[apps/dsh-desktop/src/runtime-package-policy.mjs::createRuntimePackagePolicy]
        H[apps/dsh-desktop/src/runtime-baseline.mjs::createRuntimeBaseline]
        I[apps/dsh-desktop/src/runtime-graph-validator.mjs::validateProtectedRuntimeGraph]
        F[apps/dsh-desktop/src/pnpm-lock-graph.mjs::PnpmLockGraph]
    end

    subgraph Data Sources
        DS1[Profile package.json]
        DS2[Profile pnpm-lock.yaml]
        DS3[apps/dsh-desktop/runtime-support/known-good.json]
    end

    DS1 --> C;
    DS2 --> D;
    DS3 --> H;
```
Sources:
- `apps/dsh-desktop/src/runtime-graph-validator.mjs`
- `apps/dsh-desktop/test/runtime-graph-validator.test.mjs`
- `apps/dsh-desktop/src/runtime-package-policy.mjs`
- `apps/dsh-desktop/src/runtime-baseline.mjs`
- `package.json`
- `apps/dsh-desktop/runtime-support/known-good.json`

---

