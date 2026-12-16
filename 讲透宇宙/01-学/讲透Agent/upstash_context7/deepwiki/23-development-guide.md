<!-- source: DeepWiki mcp.deepwiki.com · repo upstash/context7 · page 23 Development Guide · fetched 2026-11-13 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/canary-release.yml](.github/workflows/canary-release.yml)
- [.github/workflows/ecr-deploy.yml](.github/workflows/ecr-deploy.yml)
- [.github/workflows/mcp-registry.yml](.github/workflows/mcp-registry.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [LICENSE](LICENSE)
- [eslint.config.js](eslint.config.js)
- [gemini-extension.json](gemini-extension.json)
- [packages/mcp/Dockerfile](packages/mcp/Dockerfile)
- [packages/tools-ai-sdk/src/index.test.ts](packages/tools-ai-sdk/src/index.test.ts)
- [prettier.config.mjs](prettier.config.mjs)
- [public/cover.png](public/cover.png)
- [server.json](server.json)
- [tsconfig.json](tsconfig.json)

</details>



This guide is for developers contributing to the Context7 codebase or building Context7 from source. It covers repository structure, build processes, testing, code quality standards, release procedures, and CI/CD pipelines.

For information about using Context7 as an end-user, see [Installation and Setup](#3). For API integration details, see [Public API Reference](#5) and [TypeScript SDK](#6).

## Purpose and Scope

This development guide addresses:

- Setting up a local development environment
- Understanding the monorepo package structure
- Building packages from source using pnpm
- Running tests and maintaining code quality
- Creating releases with changesets
- Publishing to npm, MCP Registry, and other distribution channels
- Understanding automated CI/CD workflows

---

## Repository Structure

Context7 is organized as a **pnpm monorepo** with multiple packages under the `packages/` directory, managed centrally with shared configuration files at the root level.

### Monorepo Layout

```mermaid
graph TB
    Root["@upstash/context7<br/>(root package.json)"]

    subgraph "packages/"
        MCP["packages/mcp/<br/>@upstash/context7-mcp"]
        CLI["packages/cli/<br/>@upstash/context7-cli"]
        SDK["packages/sdk/<br/>@upstash/context7-sdk"]
        AITools["packages/tools-ai-sdk/<br/>@upstash/context7-tools-ai-sdk"]
        Pi["packages/pi/<br/>@upstash/context7-pi"]
    end

    subgraph "Shared Config"
        TSConfig["tsconfig.json<br/>TypeScript base config"]
        ESLint["eslint.config.js<br/>Linting rules"]
        Prettier["prettier.config.mjs<br/>Formatting config"]
        Changesets[".changeset/<br/>Version management"]
        GHActions[".github/workflows/<br/>CI/CD workflows"]
    end

    Root --> MCP
    Root --> CLI
    Root --> SDK
    Root --> AITools
    Root --> Pi

    Root -.uses.-> TSConfig
    Root -.uses.-> ESLint
    Root -.uses.-> Prettier
    Root -.uses.-> Changesets
    Root -.uses.-> GHActions
```

The root directory contains configuration files that govern TypeScript compilation, linting, formatting, versioning, and CI workflows. Each package serves a distinct role, from MCP server implementation (`mcp`), CLI tools (`cli`), SDK clients (`sdk`), AI SDK tools integration (`tools-ai-sdk`), to the Pi coding agent extension (`pi`).

For in-depth details, see [Repository Structure](#23.1).

**Sources:** [package.json:6-8](), [.github/workflows/release.yml:1-51](), [pnpm-lock.yaml:49-215]()

### Package Dependencies Overview

| Package | Depends On | Role/Responsibility |
| :------------------------------- | :-------------------------- | :------------------------------------------ |
| `@upstash/context7-sdk` | None | Core API client for Context7 |
| `@upstash/context7-mcp` | `context7-sdk` | MCP protocol server implementation |
| `@upstash/context7-cli` | `context7-sdk` | Command-line interface and skill management |
| `@upstash/context7-tools-ai-sdk` | `context7-sdk` (workspace) | Vercel AI SDK tools for AI agent integration |
| `@upstash/context7-pi` | `context7-sdk` | Pi coding agent extension and tools |

This dependency graph ensures modularity and code reuse, with the SDK package forming the foundational API layer.

**Sources:** [pnpm-lock.yaml:194-196](), [packages/sdk/package.json:2-4]()

---

## Building from Source

### Initial Setup

To set up the development environment locally, follow these steps:

```bash
# Clone the repository
git clone https://github.com/upstash/context7.git
cd context7

# Install all dependencies using pnpm
pnpm install --frozen-lockfile

# Build all packages
pnpm build
```

The build process triggers TypeScript compilation and bundles all packages using `tsup` as configured in their individual build scripts.

### Build Script Relationships

The root-level `package.json` defines convenient scripts, orchestrating build operations across packages:

```mermaid
graph LR
    BuildAll["pnpm build"]
    BuildSDK["pnpm build:sdk"]
    BuildMCP["pnpm build:mcp"]
    BuildAITSdk["pnpm build:ai-sdk"]

    BuildAll -->|"Runs all build tasks"| BuildSDK
    BuildAll --> BuildMCP
    BuildAll --> BuildAITSdk

    BuildSDK -->|"filters @upstash/context7-sdk"| SDKPkg["packages/sdk/"]
    BuildMCP -->|"filters @upstash/context7-mcp"| MCPPkg["packages/mcp/"]
    BuildAITSdk -->|"filters @upstash/context7-tools-ai-sdk"| AITSPkg["packages/tools-ai-sdk/"]
```

Each `build:*` script targets a specific package using pnpm’s `--filter` flag.

For step-by-step build instructions, see [Building from Source](#23.2).

**Sources:** [package.json:9-13](), [packages/sdk/package.json:6](), [.github/workflows/release.yml:38-39]()

---

## Testing

### Test Strategy

Testing is primarily organized within each package directory, supporting unit and integration tests. The CI pipeline runs these tests on every pull request.

```mermaid
graph TB
    TestAll["pnpm test"]

    TestAll --> SDKTests["SDK Tests<br/>packages/sdk/"]
    TestAll --> AIToolsTests["AI SDK Tools Tests<br/>packages/tools-ai-sdk/"]
```

Running `pnpm test` executes tests recursively for all packages. Individual package tests can be run using filters like `pnpm test:sdk`. For example, the `@upstash/context7-tools-ai-sdk` package includes tests for `resolveLibraryId` and `queryDocs` tools, as well as the `Context7Agent` class [packages/tools-ai-sdk/src/index.test.ts:20-144]().

For usage and details, see [Testing](#23.3).

**Sources:** [package.json:15-17](), [.github/workflows/test.yml:67-73](), [packages/tools-ai-sdk/src/index.test.ts:1-165]()

---

## Code Quality Standards

### Tooling & Enforcement

Context7 enforces strict code quality through tooling including:

- **TypeScript strict mode:** Enforced via `tsc --noEmit` in package scripts. The base `tsconfig.json` sets `"strict": true` [tsconfig.json:7-7]().
- **ESLint:** Configured with rules to enforce coding standards. The configuration is defined in `eslint.config.js`.
- **Prettier:** For consistent code formatting across the repository. The configuration is defined in `prettier.config.mjs` [prettier.config.mjs:1-11]().

| Command | Purpose | Declared In |
| :---------------- | :-------------------------------- | :------------------- |
| `pnpm typecheck` | Run TypeScript compiler checks | root package.json |
| `pnpm lint` | Run ESLint with autofix options | root package.json |
| `pnpm format` | Format code using Prettier | root package.json |

For more information, see [Code Quality Standards](#23.4).

**Sources:** [package.json:14-22](), [packages/sdk/package.json:9-13](), [tsconfig.json:7-7](), [prettier.config.mjs:1-11]()

---

## Release Process

Context7 uses **Changesets**, a standardized tool for versioning and changelog management in monorepos.

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Changeset as Changesets CLI
    participant GH as GitHub Actions
    participant NPM as npm Registry

    Dev->>Changeset: pnpm changeset (create changeset file)
    Changeset->>GH: Push changes to master
    GH->>GH: release.yml triggered (pnpm release)
    GH->>NPM: changeset publish
```

The workflow:
- Developers create changeset files describing package changes.
- On push to `master`, GitHub Actions triggers the release workflow [.github/workflows/release.yml:3-6]().
- `pnpm release` builds the project and publishes via `changesets/action@v1` [.github/workflows/release.yml:46-48]().

For an in-depth walkthrough, see [Release Process](#23.5).

**Sources:** [package.json:23-24](), [.github/workflows/release.yml:3-6](), [.github/workflows/release.yml:46-48]()

---

## CI/CD Pipelines

### Workflow Overview

Context7 employs multiple GitHub Actions workflows to automate testing, release, and publishing processes.

- **release.yml:** Runs on pushes to `master`, handling versioning and npm publishing [.github/workflows/release.yml:1-51](). It also triggers `publish-mcpb` and `publish-mcp-registry` jobs [.github/workflows/release.yml:55-118]().
- **test.yml:** Runs on pull requests, executing linting, formatting, typechecking, and tests [.github/workflows/test.yml:1-73]().
- **mcp-registry.yml:** Publishes the server metadata (`server.json`) to the Model Context Protocol registry [.github/workflows/mcp-registry.yml:1-85]().
- **ecr-deploy.yml:** Builds and pushes Docker images to Amazon ECR [.github/workflows/ecr-deploy.yml:1-63](). This workflow is triggered manually via `workflow_dispatch` [.github/workflows/ecr-deploy.yml:4-9]().
- **canary-release.yml:** Publishes snapshot/canary versions for testing [.github/workflows/canary-release.yml:1-46]().

For details, see [CI/CD Pipelines](#23.6).

**Sources:** [.github/workflows/release.yml:1-51](), [.github/workflows/test.yml:1-73](), [.github/workflows/mcp-registry.yml:1-85](), [.github/workflows/ecr-deploy.yml:1-63](), [.github/workflows/canary-release.yml:1-46]()

---

## Distribution Formats

Context7 is distributed in several formats:

| Format | Description |
| :------------------- | :------------------------------------------------------------------------------------------ |
| **npm packages** | Libraries like `@upstash/context7-sdk` and `@upstash/context7-tools-ai-sdk`. |
| **Docker Images** | Containerized MCP server images built from `packages/mcp/Dockerfile` [packages/mcp/Dockerfile:1-30](). These are pushed to ECR via `ecr-deploy.yml` [.github/workflows/ecr-deploy.yml:41-51](). |
| **MCP Registry** | Metadata for MCP client discovery, published via `mcp-publisher` using `server.json` [server.json:1-50](). This is handled by the `mcp-registry.yml` workflow [.github/workflows/mcp-registry.yml:65-85](). |
| **MCPB Bundles** | `.mcpb` bundles are created for the `@upstash/context7-mcp` package and uploaded to GitHub Releases [.github/workflows/release.yml:79-107](). |
| **Gemini Extension** | A `gemini-extension.json` file defines how Context7 can be integrated as an extension for Gemini [gemini-extension.json:1-18](). |

For comprehensive explanations, see [Distribution Formats](#23.7).

**Sources:** [.github/workflows/ecr-deploy.yml:41](), [.github/workflows/mcp-registry.yml:53-54](), [packages/mcp/Dockerfile:1-30](), [server.json:1-50](), [.github/workflows/release.yml:79-107](), [gemini-extension.json:1-18]()

---

## Documentation Site

The Context7 documentation site provides user guides and API references. It integrates with the repository's release cycle to ensure documentation matches the current package versions.

For setup and management of the docs site, see [Documentation Site](#23.8).

---

## Contributing and Issue Templates

The project provides GitHub issue templates to streamline bug reports, feature requests, and documentation improvements. A security policy is also in place to guide responsible disclosure.

For details on how to contribute and the expectations for issue submissions, see [Contributing and Issue Templates](#23.9).

**Sources:** [LICENSE:1-20]()

---

## Telemetry and Tracking

The MCP server and CLI tools may include telemetry and usage tracking to help improve the product. This typically involves OpenTelemetry metrics for the MCP server and usage tracking for CLI commands.

For details on the implementation and data collected, see [Telemetry and Tracking](#23.10).

---

# Bridging Natural Language Concepts to Code Entities in Development

## Diagram 1: System Components to Package Mapping

```mermaid
graph LR
    subgraph "Logic & Protocol"
        "resolveLibraryId"["resolveLibraryId (Tool)"]
        "queryDocs"["queryDocs (Tool)"]
        "Context7Agent"["Context7Agent (Class)"]
    end

    subgraph "Code Packages"
        SDK["@upstash/context7-sdk"]
        MCP["@upstash/context7-mcp"]
        AITools["@upstash/context7-tools-ai-sdk"]
    end

    "resolveLibraryId" --> AITools
    "queryDocs" --> AITools
    "Context7Agent" --> AITools
    AITools --> SDK
    MCP --> SDK
```

This diagram maps the high-level tools used by AI agents to the internal package hierarchy. The `resolveLibraryId` and `queryDocs` tools, along with the `Context7Agent` class, are implemented within the `@upstash/context7-tools-ai-sdk` package [packages/tools-ai-sdk/src/index.test.ts:6-12]().

**Sources:** [pnpm-lock.yaml:186-215](), [packages/sdk/CHANGELOG.md:13-25](), [packages/tools-ai-sdk/src/index.test.ts:6-12]()

## Diagram 2: Release and Deployment Pipeline

```mermaid
flowchart TD
    Commit["Git Push to master"]
    ReleaseWorkflow["release.yml"]
    BuildStep["pnpm build"]
    PublishNPM["changeset publish"]
    PublishMCPB["Upload context7.mcpb to GitHub Release"]
    PublishMCPRegistry["Publish server.json to MCP Registry"]
    ECRWorkflow["ecr-deploy.yml (manual trigger)"]
    DockerBuild["Docker Build (packages/mcp/Dockerfile)"]
    ECRPush["Push to AWS ECR"]
    CanaryRelease["canary-release.yml (manual trigger)"]
    PublishSnapshot["pnpm release:snapshot"]

    Commit --> ReleaseWorkflow
    ReleaseWorkflow --> BuildStep
    BuildStep --> PublishNPM
    ReleaseWorkflow --> PublishMCPB
    ReleaseWorkflow --> PublishMCPRegistry

    ECRWorkflow --> DockerBuild
    DockerBuild --> ECRPush

    CanaryRelease --> PublishSnapshot

    subgraph "GitHub Actions Workflows"
        ReleaseWorkflow
        ECRWorkflow
        CanaryRelease
    end
```

This flow shows how code commits transition through build steps to reach various distribution registries. The `release.yml` workflow handles npm package publishing, MCPB bundle creation, and MCP Registry updates [.github/workflows/release.yml:46-118](). The `ecr-deploy.yml` workflow is manually triggered to build and push Docker images [.github/workflows/ecr-deploy.yml:4-9](), and `canary-release.yml` is also manually triggered for snapshot releases [.github/workflows/canary-release.yml:4-9]().

**Sources:** [.github/workflows/release.yml:38-45](), [.github/workflows/ecr-deploy.yml:36-45](), [.github/workflows/release.yml:46-118](), [.github/workflows/ecr-deploy.yml:4-9](), [.github/workflows/canary-release.yml:4-9]()

---

For detailed technical descriptions and step-by-step instructions covering each area, please navigate to the corresponding child pages:

- [Repository Structure](#23.1)
- [Building from Source](#23.2)
- [Testing](#23.3)
- [Code Quality Standards](#23.4)
- [Release Process](#23.5)
- [CI/CD Pipelines](#23.6)
- [Distribution Formats](#23.7)
- [Documentation Site](#23.8)
- [Contributing and Issue Templates](#23.9)
- [Telemetry and Tracking](#23.10)

**Sources:**
- [package.json:1-61]()
- [.github/workflows/release.yml:1-51]()
- [.github/workflows/test.yml:1-73]()
- [.github/workflows/mcp-registry.yml:1-55]()
- [.github/workflows/ecr-deploy.yml:1-58]()
- [packages/sdk/package.json:1-56]()

---

