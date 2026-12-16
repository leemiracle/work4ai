<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/logfire-js · page 8 Development and Contributing · fetched 2026-11-25 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [examples/browser/package.json](examples/browser/package.json)
- [examples/nextjs-bun/package.json](examples/nextjs-bun/package.json)
- [examples/nextjs/package.json](examples/nextjs/package.json)
- [examples/node/index.ts](examples/node/index.ts)
- [package.json](package.json)
- [packages/logfire-browser/src/index.test.ts](packages/logfire-browser/src/index.test.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/create-npm-token.sh](scripts/create-npm-token.sh)
- [tsconfig.base.json](tsconfig.base.json)

</details>



This document provides a comprehensive guide for developers who want to contribute to the Logfire JavaScript SDK monorepo. It covers the development workflow, tooling setup (based on Vite+), CI/CD pipeline, and best practices for making contributions.

For detailed information about specific aspects of development:
- Repository organization and package structure: see [Monorepo Structure](#8.1)
- Build system, toolchain, and release process: see [Build and Release Process](#8.2)
- Test setup, running tests, and testing patterns: see [Testing](#8.3)

## Getting Started

### Prerequisites

The repository requires specific development tools and runtimes:

| Tool | Version | Purpose |
|------|---------|---------|
| Node.js | >=24.14.1 <25 | Primary runtime environment [package.json:25-34]() |
| pnpm | 11.5.2 | Package manager [package.json:35]() |
| Vite+ (`vp`) | 0.2.1 | Unified toolchain entrypoint [package.json:21-23]() |

The SDK uses `pnpm` catalogs to manage shared dependencies like OpenTelemetry and TypeScript across the monorepo [pnpm-workspace.yaml:30-62]().

### Initial Setup

Clone the repository and install dependencies using the Vite+ wrapper:

```bash
git clone https://github.com/pydantic/logfire-js
cd logfire-js
vp install
```

The `vp install` command (aliased in [CLAUDE.md:31]()) ensures a consistent environment by installing dependencies for all packages defined in [pnpm-workspace.yaml:1-3]().

## Development Workflow

### Key Scripts and Commands

The root [package.json:6-17]() and [CLAUDE.md:26-83]() define the standard development lifecycle:

| Command | Script | Purpose |
|---------|--------|---------|
| `pnpm run build` | `vp run --filter "./packages/*" build` | Build all SDK packages |
| `pnpm run dev` | `vp run --filter "./packages/*" --parallel dev` | Start watch mode for all packages |
| `pnpm run test` | `vp run --filter "./packages/*" test` | Run Vitest suites across packages |
| `pnpm run check` | `pnpm run build && vp check && ...` | Comprehensive pre-flight check |
| `pnpm run format` | `vp fmt . --write` | Format code using `oxfmt` |
| `pnpm run changeset-add`| `pnpm changeset add` | Create a versioning changeset |

### Local CI Checks

Before pushing changes, it is recommended to run the full check suite:

```bash
pnpm run check
```

This script [package.json:15]() builds the project, runs static analysis via `vp check`, performs TypeScript type checking, and executes all tests.

## CI/CD Pipeline

### Workflow Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        PUSH["Push to main<br/>.github/workflows/main.yml:3-5"]
        PR["Pull Request<br/>.github/workflows/main.yml:6"]
    end
    
    subgraph "Build Job (CI)"
        CHECKOUT["Checkout Code<br/>actions/checkout@v4"]
        VP_SETUP["Setup Vite+ & Node 24<br/>voidzero-dev/setup-vp@v1"]
        INSTALL["vp install<br/>.github/workflows/main.yml:24"]
        BUILD["vp build<br/>.github/workflows/main.yml:27"]
        STATIC["vp check<br/>.github/workflows/main.yml:30"]
        TYPECHECK["vp typecheck<br/>.github/workflows/main.yml:33"]
        TEST["vp test<br/>.github/workflows/main.yml:36"]
    end
    
    subgraph "Release Job"
        REL_VP["Setup Vite+"]
        CHANGESETS["changesets/action@v1<br/>publish: pnpm run release<br/>.github/workflows/main.yml:68"]
        NPM_PUBLISH["pnpm publish -r<br/>package.json:16"]
        GH_RELEASE["Create GitHub Releases<br/>.github/workflows/main.yml:73-89"]
    end
    
    PUSH --> CHECKOUT
    PR --> CHECKOUT
    CHECKOUT --> VP_SETUP
    VP_SETUP --> INSTALL
    INSTALL --> BUILD
    BUILD --> STATIC
    STATIC --> TYPECHECK
    TYPECHECK --> TEST
    
    TEST -->|"success &&<br/>ref == main"| REL_VP
    REL_VP --> CHANGESETS
    CHANGESETS --> NPM_PUBLISH
    NPM_PUBLISH --> GH_RELEASE
```

**Sources:** [.github/workflows/main.yml:1-90](), [package.json:6-18]()

The GitHub Actions workflow implements a strict pipeline. The `release` job only triggers on the `main` branch after a successful build [.github/workflows/main.yml:41](). It uses a granular NPM token created for the `@pydantic` scope [scripts/create-npm-token.sh:24]().

## Version Management with Changesets

The monorepo uses Changesets for automated versioning and changelog generation [package.json:20]().

1. **Add Changeset**: Run `pnpm run changeset-add` [package.json:17]().
2. **Commit**: Include the generated `.changeset/*.md` file in your PR.
3. **Automated PR**: Upon merging to `main`, a "Version Packages" PR is automatically created by the `changesets/action` [.github/workflows/main.yml:66]().
4. **Publish**: Merging the version PR triggers the `release` script which publishes all packages to NPM [package.json:16]().

## Tooling Integration

### Unified Toolchain (Vite+)

The project has migrated to Vite+ (`vp`) to unify the developer experience [CLAUDE.md:23](). 

- **Static Analysis**: `vp check` replaces multiple disparate linting tools [CLAUDE.md:55]().
- **Formatting**: `vp fmt` provides extremely fast formatting [package.json:13]().
- **Testing**: `vp run <pkg>#test` targets Vitest within specific packages [CLAUDE.md:61-69]().

### Code Entity Mapping

```mermaid
graph LR
    subgraph "Natural Language Space"
        CORE["Core API"]
        NODE_SDK["Node.js SDK"]
        CF_SDK["Cloudflare SDK"]
        BROWSER_SDK["Browser SDK"]
    end

    subgraph "Code Entity Space"
        CORE_PKG["packages/logfire-api"]
        NODE_PKG["packages/logfire-node"]
        CF_PKG["packages/logfire-cf-workers"]
        BROWSER_PKG["packages/logfire-browser"]
        
        CORE_ENTRY["logfire/index.ts"]
        NODE_ENTRY["logfire-node/src/index.ts"]
        
        CORE_PKG --- CORE_ENTRY
        NODE_PKG --- NODE_ENTRY
    end

    CORE --> CORE_PKG
    NODE_SDK --> NODE_PKG
    CF_SDK --> CF_PKG
    BROWSER_SDK --> BROWSER_PKG
```

**Sources:** [CLAUDE.md:9-17](), [pnpm-workspace.yaml:1-3]()

## Contributing Guidelines

### Development Conventions
- **Runtime Safety**: Browser code must avoid Node-only APIs; Cloudflare code must respect `workerd` constraints [CLAUDE.md:120-121]().
- **Dependency Management**: Use the `catalog:` protocol in `package.json` to reference shared versions defined in the workspace root [pnpm-workspace.yaml:30-62]().
- **Testing**: Tests live alongside source files as `*.test.ts` and use Vitest [CLAUDE.md:104-105](). See [packages/logfire-browser/src/index.test.ts]() for a comprehensive example of mocking OpenTelemetry providers.

**Sources:** [package.json:1-36](), [.github/workflows/main.yml:1-90](), [CLAUDE.md:1-141](), [pnpm-workspace.yaml:1-82]()

---

