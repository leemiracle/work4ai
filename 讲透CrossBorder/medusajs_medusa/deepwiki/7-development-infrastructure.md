<!-- source: DeepWiki mcp.deepwiki.com · repo medusajs/medusa · page 7 Development Infrastructure · fetched 2026-11-17 -->

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/cache-deps/action.yml](.github/actions/cache-deps/action.yml)
- [.github/actions/setup-server/action.yml](.github/actions/setup-server/action.yml)
- [.github/workflows/action.yml](.github/workflows/action.yml)
- [.github/workflows/oas-test.yml](.github/workflows/oas-test.yml)
- [define_jest_config.js](define_jest_config.js)
- [integration-tests/http/jest.config.js](integration-tests/http/jest.config.js)
- [integration-tests/http/package.json](integration-tests/http/package.json)
- [integration-tests/jest.config.js](integration-tests/jest.config.js)
- [integration-tests/modules/jest.config.js](integration-tests/modules/jest.config.js)
- [integration-tests/modules/package.json](integration-tests/modules/package.json)
- [integration-tests/package.json](integration-tests/package.json)
- [integration-tests/setup-env.js](integration-tests/setup-env.js)
- [integration-tests/setup.js](integration-tests/setup.js)
- [package.json](package.json)
- [packages/admin/admin-bundler/package.json](packages/admin/admin-bundler/package.json)
- [packages/admin/admin-vite-plugin/package.json](packages/admin/admin-vite-plugin/package.json)
- [packages/admin/dashboard/package.json](packages/admin/dashboard/package.json)
- [packages/cli/create-medusa-app/package.json](packages/cli/create-medusa-app/package.json)
- [packages/cli/medusa-cli/package.json](packages/cli/medusa-cli/package.json)
- [packages/core/core-flows/package.json](packages/core/core-flows/package.json)
- [packages/core/framework/package.json](packages/core/framework/package.json)
- [packages/core/js-sdk/package.json](packages/core/js-sdk/package.json)
- [packages/core/modules-sdk/package.json](packages/core/modules-sdk/package.json)
- [packages/core/orchestration/package.json](packages/core/orchestration/package.json)
- [packages/core/types/package.json](packages/core/types/package.json)
- [packages/core/utils/package.json](packages/core/utils/package.json)
- [packages/core/workflows-sdk/package.json](packages/core/workflows-sdk/package.json)
- [packages/deps/package.json](packages/deps/package.json)
- [packages/medusa-test-utils/package.json](packages/medusa-test-utils/package.json)
- [packages/medusa/CHANGELOG.md](packages/medusa/CHANGELOG.md)
- [packages/medusa/package.json](packages/medusa/package.json)
- [packages/plugins/draft-order/package.json](packages/plugins/draft-order/package.json)
- [packages/plugins/loyalty/package.json](packages/plugins/loyalty/package.json)
- [turbo.json](turbo.json)
- [yarn.lock](yarn.lock)

</details>



This page documents the development infrastructure, tooling, and workflows for the Medusa monorepo. It covers the monorepo structure, build system, testing infrastructure, linting configuration, and development workflows. For information about specific CLI commands for Medusa applications, see [CLI Tools and Commands](#7.3). For details on the build output and deployment artifacts, see [Build Process and Deployment Preparation](#7.4).

---

## Monorepo Architecture

The Medusa codebase is organized as a monorepo managed by **Yarn Workspaces** (v3.2.1) with **Turborepo** for build orchestration. The repository contains over 100 packages spanning the core framework, modules, plugins, admin dashboard, design system, CLI tools, and documentation.

### Workspace Organization

```mermaid
graph TB
    Root["Root Workspace<br/>package.json"]
    
    subgraph "Core Packages"
        Framework["@medusajs/framework<br/>packages/core/framework/"]
        Types["@medusajs/types<br/>packages/core/types/"]
        Utils["@medusajs/utils<br/>packages/core/utils/"]
        WorkflowsSDK["@medusajs/workflows-sdk<br/>packages/core/workflows-sdk/"]
        Orchestration["@medusajs/orchestration<br/>packages/core/orchestration/"]
        CoreFlows["@medusajs/core-flows<br/>packages/core/core-flows/"]
    end
    
    subgraph "Modules"
        ModulesDir["packages/modules/*<br/>Product, Cart, Order, etc."]
        ProvidersDir["packages/modules/providers/*<br/>Payment, File, Auth, etc."]
    end
    
    subgraph "Admin Packages"
        Dashboard["@medusajs/dashboard<br/>packages/admin/dashboard/"]
        AdminBundler["@medusajs/admin-bundler<br/>packages/admin/admin-bundler/"]
        AdminVitePlugin["@medusajs/admin-vite-plugin<br/>packages/admin/admin-vite-plugin/"]
        AdminSDK["@medusajs/admin-sdk<br/>packages/admin/admin-sdk/"]
    end
    
    subgraph "Design System"
        UI["@medusajs/ui<br/>packages/design-system/ui/"]
        Icons["@medusajs/icons<br/>packages/design-system/icons/"]
        UIPreset["@medusajs/ui-preset<br/>packages/design-system/ui-preset/"]
    end
    
    subgraph "CLI Tools"
        CLI["@medusajs/cli<br/>packages/cli/medusa-cli/"]
        CreateMedusaApp["create-medusa-app<br/>packages/cli/create-medusa-app/"]
        OAS["medusa-oas-cli<br/>packages/cli/oas/medusa-oas-cli/"]
    end
    
    subgraph "Plugins"
        Plugins["packages/plugins/*<br/>draft-order, etc."]
    end
    
    subgraph "Integration Tests"
        IntegrationTests["integration-tests/**/*"]
    end
    
    Root --> Framework & Types & Utils & WorkflowsSDK & Orchestration & CoreFlows
    Root --> ModulesDir & ProvidersDir
    Root --> Dashboard & AdminBundler & AdminVitePlugin & AdminSDK
    Root --> UI & Icons & UIPreset
    Root --> CLI & CreateMedusaApp & OAS
    Root --> Plugins
    Root --> IntegrationTests
```

**Sources:** [package.json:4-21]()

### Workspace Configuration

The root [package.json:4-21]() defines workspace patterns using glob syntax:

| Pattern | Contains | Examples |
|---------|----------|----------|
| `packages/core/*` | Core framework packages | framework, types, utils, workflows-sdk, orchestration |
| `packages/modules/*` | Domain modules | product, cart, order, customer, payment, pricing |
| `packages/modules/providers/*` | Infrastructure providers | payment-stripe, file-s3, auth-github, notification-sendgrid |
| `packages/admin/*` | Admin dashboard packages | dashboard, admin-bundler, admin-vite-plugin, admin-sdk |
| `packages/design-system/*` | UI components | ui, icons, ui-preset, toolbox |
| `packages/cli/*` | CLI tools | medusa-cli, create-medusa-app |
| `packages/plugins/*` | Extension plugins | draft-order |
| `integration-tests/**/*` | Integration test suites | integration-tests-api, integration-tests-http |

**Sources:** [package.json:4-21]()

---

## Build System

### Turborepo Configuration

The build pipeline is orchestrated by Turborepo, allowing for topological execution and artifact caching.

- **`build` task**: Builds packages in topological order, ensuring dependencies are ready before dependents [package.json:136]().
- **Outputs**: Caches all build artifacts while excluding source files and node_modules to maintain cache purity.
- **Global dependencies**: Changes to the build configuration trigger cache invalidation across the monorepo.

**Sources:** [package.json:136]()

### Build Tooling by Package Type

Different package types use specialized tools optimized for their runtime environments:

| Tool | Usage | Output Format | Example Package |
|------|-------|---------------|-----------------|
| `tsc` | Core TypeScript packages | CommonJS (`dist/*.js`) | [@medusajs/framework:74]() |
| `tsup` | Bundled packages with dependencies | CJS + ESM | [@medusajs/dashboard:9]() |
| `rollup` | UI libraries with complex exports | CJS + ESM + UMD | [@medusajs/ui:package.json]() |
| `vite` | Admin dashboard development | ESM | [@medusajs/dashboard:8]() |

**Sources:** [packages/core/framework/package.json:74](), [packages/admin/dashboard/package.json:8-9]()

### Root-Level Build Scripts

Key scripts from [package.json:136-158]():

- **`yarn build`**: Orchestrates a full monorepo build using Turbo [package.json:136]().
- **`yarn test`**: Runs unit tests across the workspace with Turbo orchestration [package.json:139]().
- **`yarn test:chunk`**: Utility for splitting tests into chunks for parallel CI execution [package.json:140]().
- **`yarn release`**: Handles the final publication of packages to the npm registry via Changesets [package.json:156]().

**Sources:** [package.json:136-158]()

---

## Testing Infrastructure

### Test Runner Distribution

Medusa utilizes two primary test runners based on the package context:

**Jest (29.7.0):**
- Used for backend core packages and integration suites [package.json:91]().
- Integrated with `@swc/jest` for high-performance TypeScript transpilation [package.json:33]().
- Enforces patterns like `--bail` and `--forceExit` for stability in CI [packages/medusa/package.json:51]().

**Vitest (4.1.10):**
- Used for modern frontend packages and dashboard components [package.json:126]().
- Provides native ESM support and faster HMR during component development [packages/admin/dashboard/package.json:8]() (via Vite).

**Sources:** [package.json:33,91,126](), [packages/medusa/package.json:51](), [packages/admin/dashboard/package.json:8]()

### Integration Test Structure

Integration tests are separated into distinct workspaces to manage dependency complexity and execution time:

- **`integration-tests-api`**: Tests end-to-end API flows [integration-tests/api/package.json:2]().
- **`integration-tests-http`**: Validates the HTTP layer and middleware [package.json:145]().
- **`integration-tests-modules`**: Focuses on module-to-module interactions [package.json:146]().

**Sources:** [integration-tests/api/package.json:2](), [package.json:145-146]()

### Test Utilities

The `@medusajs/test-utils` package provides a shared foundation for all integration tests, including:
- **Database management**: Utilities for dynamic PostgreSQL database creation and cleanup.
- **Port allocation**: Uses `get-port` to avoid conflicts during parallel execution [packages/medusa-test-utils/package.json:38]().
- **Mocking**: Provides consistent patterns for mocking external services and providers.

**Sources:** [packages/medusa-test-utils/package.json:1-55]()

---

## Linting and Code Quality

### ESLint Configuration

The monorepo enforces a unified code style via a root ESLint configuration.

**Key Constraints:**
- **TypeScript Async Rules**: Enforces strict handling of Promises, requiring explicit `await` or floating promise markers.
- **Style Enforcement**: Uses the Google style guide as a base with Prettier integration.
- **Path Aliases**: Enforces correct resolution of internal workspace references.

**Sources:** [package.json:137-139]()

### Project References

The ESLint configuration explicitly maps to over 80 individual `tsconfig.json` files. This ensures that the linter respects the specific compiler options of each package (e.g., React settings for the dashboard vs. Node.js settings for the core framework).

**Sources:** [packages/medusa/package.json:72]()

---

## Development Workflows

### AI-Assisted Workflows

Medusa utilizes AI agents for repository maintenance and code quality. The `.claude/skills/` directory contains specialized skills for:
- **PR Review**: Automated analysis of pull requests against project guidelines [.claude/skills/reviewing-prs/SKILL.md]().
- **Issue Triage**: Automated labeling and verification of bug reports [.claude/skills/triaging-issues/SKILL.md]().

These agents are integrated into GitHub Actions to provide immediate feedback to contributors [.github/workflows/review-prs.yml]().

**Sources:** [.claude/skills/reviewing-prs/SKILL.md](), [.claude/skills/triaging-issues/SKILL.md](), [.github/workflows/review-prs.yml]()

### CI/CD Pipeline

The "Medusa Pipeline" automates testing and artifact generation for every pull request [.github/workflows/action.yml:1-10]().

1.  **Setup**: Installs dependencies and performs an initial build [.github/workflows/action.yml:11-57]().
2.  **Unit Tests**: Executes sharded unit tests across multiple runners to reduce total execution time [.github/workflows/action.yml:149-184]().
3.  **Integration Tests**: Runs sharded API, HTTP, and Module integration tests, utilizing Redis and PostgreSQL services [.github/workflows/action.yml:200-310]().
4.  **Artifacts**: Build artifacts are uploaded for use in downstream deployment jobs.

**Sources:** [.github/workflows/action.yml:1-310]()

### Release Management

Medusa uses **Changesets** to manage versioning and changelog generation.
- **Version Update**: `yarn version` triggers the `changeset version` command, which consumes pending changesets and updates `package.json` files [package.json:158]().
- **Publishing**: `yarn release` publishes the updated packages to npm [package.json:156]().
- **Snapshot Releases**: Allows developers to publish temporary versions for testing (`yarn release:next`) [package.json:154]().

**Sources:** [package.json:153-158]()

---

