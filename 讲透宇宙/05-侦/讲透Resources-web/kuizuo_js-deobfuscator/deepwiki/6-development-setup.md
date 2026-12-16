<!-- source: DeepWiki mcp.deepwiki.com · repo kuizuo/js-deobfuscator · page 6 Development Setup · fetched 2026-11-16 -->

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This document provides comprehensive guidance for developers who want to contribute to or extend the js-deobfuscator project. It covers environment configuration, workspace management, development workflows, and deployment processes.

For information about using the finished tools, see [User Guides](#3). For details about the codebase architecture, see [Architecture](#2).

## Prerequisites and Environment

The js-deobfuscator project requires specific tools and versions for development:

| Tool | Version | Purpose |
|------|---------|---------|
| Node.js | LTS (18+) | JavaScript runtime |
| pnpm | Latest | Package manager and workspace orchestration |
| Git | Latest | Version control |

The project uses pnpm workspaces to manage the monorepo structure defined in [package.json:17-21](). The workspace configuration includes three main areas: the website application, example test cases, and core packages.

**Environment Setup Process:**
```mermaid
graph TD
    A["Clone Repository"] --> B["Install pnpm globally"]
    B --> C["Run 'pnpm install'"]
    C --> D["Workspace dependencies resolved"]
    D --> E["Development ready"]
    
    C --> F["packages/deob built"]
    C --> G["website dependencies installed"]
    C --> H["example workspace linked"]
```

**Sources:** [package.json:17-21](), [pnpm-lock.yaml:7-44]()

## Workspace Structure and Dependencies

The monorepo uses pnpm workspaces to coordinate multiple packages with interdependencies:

```mermaid
graph TB
    subgraph "Root Workspace"
        Root["package.json<br/>Root configuration"]
    end
    
    subgraph "Core Packages"
        Deob["packages/deob<br/>Main library"]
        Utils["packages/utils<br/>Utilities"]
        ConfigTS["packages/config-typescript<br/>TS configuration"]
    end
    
    subgraph "Applications"
        Website["website/<br/>Nuxt.js web app"]
        Example["example/<br/>Test cases"]
    end
    
    subgraph "Development Dependencies"
        ESLint["@antfu/eslint-config"]
        Vitest["vitest"]
        Bumpp["bumpp"]
        TSX["tsx"]
    end
    
    Root --> Deob
    Root --> Website
    Root --> Example
    
    Website --> Deob
    Example --> Deob
    
    Root --> ESLint
    Root --> Vitest
    Root --> Bumpp
    Root --> TSX
    
    Deob --> Utils
    Deob --> ConfigTS
```

The workspace dependencies are managed through the `workspace:*` protocol in [pnpm-lock.yaml:18-19]() and [pnpm-lock.yaml:42-43](), ensuring that local packages are linked rather than downloaded from npm.

**Sources:** [package.json:17-21](), [pnpm-lock.yaml:9-44](), [pnpm-lock.yaml:113-115]()

## Development Workflow Commands

The root [package.json:6-16]() defines essential development commands:

| Command | Purpose | Implementation |
|---------|---------|----------------|
| `pnpm website:dev` | Start development server | Runs Nuxt.js in dev mode |
| `pnpm website:build` | Build production website | Compiles for deployment |
| `pnpm lint` | Code quality checks | ESLint with @antfu/eslint-config |
| `pnpm test` | Run test suite | Vitest test runner |
| `pnpm release` | Version bump and release | bumpp release tool |

**Development Server Architecture:**
```mermaid
graph LR
    Dev["pnpm website:dev"] --> Nuxt["Nuxt.js Dev Server"]
    Nuxt --> HMR["Hot Module Reload"]
    Nuxt --> Monaco["Monaco Editor"]
    Nuxt --> Worker["Web Worker"]
    
    Worker --> DeobLib["deob workspace:*"]
    DeobLib --> Babel["@babel/parser<br/>@babel/traverse<br/>@babel/generator"]
    
    Dev --> Watch["File Watcher"]
    Watch --> Rebuild["Auto Rebuild"]
```

**Sources:** [package.json:6-16](), [pnpm-lock.yaml:111-174]()

## Code Quality and Testing Infrastructure

The project enforces code quality through automated tooling configured in the root workspace:

**Linting Configuration:**
- Uses `@antfu/eslint-config` from [package.json:23]()
- Covers JavaScript, TypeScript, Vue, and Markdown files per [package.json:12]()
- Includes plugins for Vue, TypeScript, and Vitest from [pnpm-lock.yaml:189-237]()

**Testing Setup:**
- Vitest as the test runner from [package.json:31]()
- Supports ES modules with TypeScript
- Configured for monorepo structure

**Quality Assurance Pipeline:**
```mermaid
graph TD
    Code["Source Code Changes"] --> Lint["ESLint Analysis"]
    Code --> Test["Vitest Execution"]
    
    Lint --> Rules["@antfu/eslint-config rules"]
    Rules --> JS["JavaScript files"]
    Rules --> TS["TypeScript files"]
    Rules --> Vue["Vue components"]
    Rules --> MD["Markdown docs"]
    
    Test --> Unit["Unit Tests"]
    Test --> Integration["Integration Tests"]
    
    Lint --> Pass{"Quality Check"}
    Test --> Pass
    Pass -->|Success| CI["CI Pipeline"]
    Pass -->|Failure| Fix["Fix Issues"]
```

**Sources:** [package.json:12](), [package.json:23](), [package.json:31](), [pnpm-lock.yaml:189-237]()

## Continuous Integration Pipeline

The GitHub Actions workflows automate testing and release processes:

**CI Workflow ([.github/workflows/ci.yml]()):**
- Runs on push to main and pull requests
- Matrix testing across Ubuntu and Windows
- Uses Node.js LTS with @antfu/ni for command normalization

**Release Workflow ([.github/workflows/release.yml]()):**
- Triggered by version tags (v*)
- Automatically generates changelogs with changelogithub
- Requires write permissions for repository contents

```mermaid
graph TD
    subgraph "CI Pipeline"
        Push["git push / PR"] --> Checkout["actions/checkout@v4"]
        Checkout --> NodeSetup["actions/setup-node@v4"]
        NodeSetup --> InstallNi["npm i -g @antfu/ni"]
        InstallNi --> Install["nci (pnpm install)"]
        Install --> Lint["nr lint"]
        Install --> Build["nr website:build"]
    end
    
    subgraph "Release Pipeline"
        Tag["git tag v*"] --> ReleaseCheckout["actions/checkout@v4"]
        ReleaseCheckout --> ReleaseNode["actions/setup-node@v4"]
        ReleaseNode --> Changelog["npx changelogithub"]
    end
    
    subgraph "Matrix Strategy"
        Build --> Ubuntu["ubuntu-latest"]
        Build --> Windows["windows-latest"]
        Build --> Node18["Node.js 18"]
    end
```

**Sources:** [.github/workflows/ci.yml:10-53](), [.github/workflows/release.yml:12-27]()

## Local Development Environment

**Initial Setup Steps:**
1. Clone the repository
2. Install pnpm globally: `npm install -g pnpm`
3. Install dependencies: `pnpm install`
4. Start development server: `pnpm website:dev`

**Workspace Linking:**
The pnpm workspace automatically links local packages. The `deob` package is available to both `website` and `example` workspaces through the `workspace:*` dependency specification, as seen in [pnpm-lock.yaml:18]() and [pnpm-lock.yaml:113]().

**Development Server Access:**
- Website runs on localhost with hot module reload
- Monaco editor provides code editing interface
- Web worker handles deobfuscation processing
- AST visualization updates in real-time

**Sources:** [package.json:6-11](), [pnpm-lock.yaml:17-19](), [pnpm-lock.yaml:113-115]()

---

