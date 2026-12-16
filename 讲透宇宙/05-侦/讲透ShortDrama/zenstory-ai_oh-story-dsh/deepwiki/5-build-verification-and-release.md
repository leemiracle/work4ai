<!-- source: DeepWiki mcp.deepwiki.com · repo zenstory-ai/oh-story-dsh · page 5 Build, Verification and Release · fetched 2026-11-12 -->

# Build, Verification and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/VALIDATION.md
- eslint.config.js
- package.json
- packages/dsh-plugin/tsconfig.build.json
- packages/dsh-plugin/tsconfig.json

</details>



This page provides a high-level overview of the build, verification, and release pipeline for the `@oh-story/dsh` plugin. It covers the TypeScript build process, linting, a tiered testing strategy, continuous integration (CI) workflows, and the final packaging and publishing steps. Each section below offers a brief introduction and links to dedicated child pages for in-depth technical details.

## Build and Linting

The codebase uses TypeScript for type safety and ESLint for code quality. The build process primarily focuses on compiling TypeScript files and ensuring code adheres to defined standards.

The `pnpm build` command orchestrates the build for all packages in the monorepo, while `pnpm build:dsh-plugin` specifically targets the `@oh-story/dsh` plugin [package.json:14-14](). TypeScript compilation for the plugin generates declaration files in `lib/types` [packages/dsh-plugin/tsconfig.build.json:4-9](). Linting is performed using `eslint . --max-warnings=0` [package.json:17-17], configured to ignore generated output, node modules, and vendored knowledge assets [eslint.config.js:8-18]().

Sources:
* [package.json:14-17]()
* [packages/dsh-plugin/tsconfig.build.json:4-9]()
* [eslint.config.js:8-18]()

## Verification Tiers and Test Suites

The project employs a comprehensive, tiered testing strategy to ensure correctness, reliability, and portability across different environments. This approach ranges from deterministic quality gates to real-world provider observations.

The primary entry point for developers is `pnpm test:contract` [package.json:20-20], which focuses on Cordis Context contracts [docs/VALIDATION.md:10-10](). The full quality gate, `pnpm verify` [package.json:36-36], includes ESLint, TypeScript checks, asset hash verification, DSH boundary audits, unit/component tests, and Host/Browser builds [docs/VALIDATION.md:9-9](). For details on each tier and the specific test suites, see [Verification Tiers and Test Suites](#5.1).

Sources:
* [package.json:20-20]()
* [package.json:36-36]()
* [docs/VALIDATION.md:9-10]()

## CI Workflows

Continuous Integration (CI) workflows are implemented using GitHub Actions to automate the verification process. These workflows ensure code quality, test portability, and validate integration with the DeepSeek Harness (DSH) environment.

The CI pipeline includes a deterministic quality gate for every pull request, a portability matrix to test behavior on macOS and Windows, and integration tests with a packaged DSH Web instance [docs/VALIDATION.md:9-12](). A separate, credential-gated workflow performs compatibility observations with real DeepSeek providers, which is intentionally excluded from pull request CI due to its non-deterministic nature [docs/VALIDATION.md:13-16](). For a detailed breakdown of each workflow and its outcomes, see [CI Workflows](#5.2).

Sources:
* [docs/VALIDATION.md:9-16]()

## Packaging and Release Pipeline

The packaging and release pipeline automates the process of creating a distributable package, ensuring version consistency, generating checksums, and publishing to npm and GitHub Releases.

The `pnpm pack:release` command [package.json:39-39] is responsible for creating the npm tarball for the `@oh-story/dsh` plugin, placing it in the `release` directory. This process is preceded by `pnpm verify:release` [package.json:38-38], which includes all deterministic checks and packaged DSH integration tests [docs/VALIDATION.md:14-14](). The release process also involves generating SHA256SUMs, creating GitHub Release assets, and publishing to npm with provenance. For a comprehensive guide to the packaging steps, versioning, and licensing, see [Packaging and Release Pipeline](#5.3).

Sources:
* [package.json:38-39]()
* [docs/VALIDATION.md:14-14]()

### Release Pipeline Overview

```mermaid
graph TD
    A[Developer Push/PR] --> B{GitHub Actions CI};

    subgraph Quality Gate
        B --> C[pnpm lint];
        B --> D[pnpm typecheck];
        B --> E[pnpm assets:check];
        B --> F[pnpm dsh:boundary];
        B --> G[pnpm test:unit];
        B --> H[pnpm build];
        C & D & E & F & G & H --> I[pnpm verify];
    end

    subgraph Portability Matrix
        I --> J[pnpm verify:portable];
    end

    subgraph Packaged DSH Integration
        J --> K[pnpm test:dsh];
    end

    subgraph Release Candidate
        K --> L[pnpm verify:release];
    end

    subgraph Real Provider Observation
        L -- Manual Trigger / Credential-gated --> M[pnpm test:dsh:real];
        M -- Outcome States --> N[Observation Report];
    end

    L --> O[pnpm pack:release];
    O --> P[Tag/Version Consistency Check];
    P --> Q[Generate SHA256SUMS];
    Q --> R[GitHub Release Assets];
    R --> S[npm publish with provenance];

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style B fill:#ace,stroke:#333,stroke-width:2px;
    style I fill:#ace,stroke:#333,stroke-width:2px;
    style J fill:#ace,stroke:#333,stroke-width:2px;
    style K fill:#ace,stroke:#333,stroke-width:2px;
    style L fill:#ace,stroke:#333,stroke-width:2px;
    style M fill:#ace,stroke:#333,stroke-width:2px;
    style O fill:#ace,stroke:#333,stroke-width:2px;
    style S fill:#ace,stroke:#333,stroke-width:2px;
```
Title: "Build, Verification, and Release Pipeline"
Sources:
* [package.json:17-39]()
* [docs/VALIDATION.md:9-16]()

### Verification Tiers

```mermaid
graph TD
    A[pnpm verify] --> B["ESLint"];
    A --> C["TypeScript"];
    A --> D["Pinned Asset Hashes/Catalogs"];
    A --> E["DSH Boundary Audit"];
    A --> F["Unit/Component Tests"];
    A --> G["Host/Browser Build"];

    H[pnpm test:contract] --> I["Cordis Context Contracts"];

    J[pnpm verify:portable] --> K["Type, Asset, Unit, Build Behavior (macOS/Windows)"];

    L[pnpm test:dsh] --> M["Build Correctness"];
    L --> N["npm Tarball"];
    L --> O["Profile Installation"];
    L --> P["Official DSH Web Startup"];
    L --> Q["Session APIs"];
    L --> R["Skill Catalog"];
    L --> S["Workspace Routes"];
    L --> T["Role Execution"];
    L --> U["Chrome UI"];

    V[pnpm test:dsh:real] --> W["Paid Provider Compatibility Observation"];
    V --> X["DeepSeek Model"];
    V --> Y["Durable Agent Completion"];
    V --> Z["Oh Story Role Calls"];
    V --> AA["Fiction Review"];
    V --> BB["Short-Drama Review"];
    V --> CC["Read-Only Project Digest"];
    V --> DD["Credential Redaction"];

    E -- "check-dsh-boundary.ts" --> E_CODE["scripts/check-dsh-boundary.ts"];
    D -- "check-upstream-parity.ts" --> D_CODE["scripts/check-upstream-parity.ts"];
    D -- "check-drama-parity.ts" --> D_CODE_2["scripts/check-drama-parity.ts"];
    D -- "check-novel-to-game-parity.ts" --> D_CODE_3["scripts/check-novel-to-game-parity.ts"];
    D -- "check-video-recap-parity.ts" --> D_CODE_4["scripts/check-video-recap-parity.ts"];
    U -- "native-dsh-smoke.ts" --> U_CODE["scripts/native-dsh-smoke.ts"];
    DD -- "native-dsh-real.ts" --> DD_CODE["scripts/native-dsh-real.ts"];

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style H fill:#ace,stroke:#333,stroke-width:2px;
    style J fill:#ace,stroke:#333,stroke-width:2px;
    style L fill:#ace,stroke:#333,stroke-width:2px;
    style V fill:#ace,stroke:#333,stroke-width:2px;
```
Title: "Verification Tiers and Associated Commands"
Sources:
* [docs/VALIDATION.md:7-15]()
* [package.json:30-34]()
* [package.json:21-23]()

---

