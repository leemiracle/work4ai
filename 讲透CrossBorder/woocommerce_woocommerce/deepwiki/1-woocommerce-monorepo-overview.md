<!-- source: DeepWiki mcp.deepwiki.com · repo woocommerce/woocommerce · page 1 WooCommerce Monorepo Overview · fetched 2026-11-17 -->

# WooCommerce Monorepo Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ai/skills/woocommerce-git-commit/SKILL.md](.ai/skills/woocommerce-git-commit/SKILL.md)
- [.ai/skills/woocommerce-git-draft-pr/SKILL.md](.ai/skills/woocommerce-git-draft-pr/SKILL.md)
- [.ai/skills/woocommerce-local-env/SKILL.md](.ai/skills/woocommerce-local-env/SKILL.md)
- [.ai/skills/woocommerce-performance/cache-priming.md](.ai/skills/woocommerce-performance/cache-priming.md)
- [.codecov.yml](.codecov.yml)
- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/automate-team-review-assignment-config.yml](.github/automate-team-review-assignment-config.yml)
- [.github/project-community-pr-assigner.yml](.github/project-community-pr-assigner.yml)
- [.github/project-pr-labeler.yml](.github/project-pr-labeler.yml)
- [.github/workflows/build-live-branch.yml](.github/workflows/build-live-branch.yml)
- [.github/workflows/pr-build-live-branch.yml](.github/workflows/pr-build-live-branch.yml)
- [.github/workflows/pr-project-label.yml](.github/workflows/pr-project-label.yml)
- [.github/workflows/scripts/generate-playground-blueprint.js](.github/workflows/scripts/generate-playground-blueprint.js)
- [.gitignore](.gitignore)
- [.pnpmfile.cjs](.pnpmfile.cjs)
- [.syncpackrc](.syncpackrc)
- [AGENTS.md](AGENTS.md)
- [CODEOWNERS](CODEOWNERS)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [README.md](README.md)
- [changelog.txt](changelog.txt)
- [docs/contribution/contributing/deciding-pr-high-impact.md](docs/contribution/contributing/deciding-pr-high-impact.md)
- [docs/contribution/contributing/minification-of-SCSS-and-JS.md](docs/contribution/contributing/minification-of-SCSS-and-JS.md)
- [docs/contribution/contributing/naming-conventions.md](docs/contribution/contributing/naming-conventions.md)
- [docs/contribution/testing/README.md](docs/contribution/testing/README.md)
- [docs/contribution/testing/core-critical-flows.md](docs/contribution/testing/core-critical-flows.md)
- [docs/extensions/core-concepts/wc-get-products.md](docs/extensions/core-concepts/wc-get-products.md)
- [package.json](package.json)
- [packages/php/email-editor/changelog.md](packages/php/email-editor/changelog.md)
- [packages/php/email-editor/composer.json](packages/php/email-editor/composer.json)
- [packages/php/email-editor/composer.lock](packages/php/email-editor/composer.lock)
- [packages/php/email-editor/email-editor.php](packages/php/email-editor/email-editor.php)
- [packages/php/email-editor/src/Engine/Templates/class-templates-registry.php](packages/php/email-editor/src/Engine/Templates/class-templates-registry.php)
- [plugins/woocommerce/.distignore](plugins/woocommerce/.distignore)
- [plugins/woocommerce/.gitignore](plugins/woocommerce/.gitignore)
- [plugins/woocommerce/README.md](plugins/woocommerce/README.md)
- [plugins/woocommerce/bin/build-zip.sh](plugins/woocommerce/bin/build-zip.sh)
- [plugins/woocommerce/bin/composer/mozart/composer.lock](plugins/woocommerce/bin/composer/mozart/composer.lock)
- [plugins/woocommerce/bin/composer/phpcs/composer.lock](plugins/woocommerce/bin/composer/phpcs/composer.lock)
- [plugins/woocommerce/bin/composer/phpunit/composer.lock](plugins/woocommerce/bin/composer/phpunit/composer.lock)
- [plugins/woocommerce/bin/composer/wp/composer.lock](plugins/woocommerce/bin/composer/wp/composer.lock)
- [plugins/woocommerce/client/admin/.eslintignore](plugins/woocommerce/client/admin/.eslintignore)
- [plugins/woocommerce/client/admin/package.json](plugins/woocommerce/client/admin/package.json)
- [plugins/woocommerce/client/admin/webpack.config.js](plugins/woocommerce/client/admin/webpack.config.js)
- [plugins/woocommerce/client/blocks/package.json](plugins/woocommerce/client/blocks/package.json)
- [plugins/woocommerce/client/blocks/tests/integration/helpers/integration-test-editor.tsx](plugins/woocommerce/client/blocks/tests/integration/helpers/integration-test-editor.tsx)
- [plugins/woocommerce/client/blocks/tests/js/config/global-mocks.js](plugins/woocommerce/client/blocks/tests/js/config/global-mocks.js)
- [plugins/woocommerce/client/blocks/tests/js/jest.config.js](plugins/woocommerce/client/blocks/tests/js/jest.config.js)
- [plugins/woocommerce/client/blocks/tests/utils/lock-unlock.ts](plugins/woocommerce/client/blocks/tests/utils/lock-unlock.ts)
- [plugins/woocommerce/client/blocks/tsconfig.base.json](plugins/woocommerce/client/blocks/tsconfig.base.json)
- [plugins/woocommerce/client/blocks/tsconfig.json](plugins/woocommerce/client/blocks/tsconfig.json)
- [plugins/woocommerce/client/blocks/webpack.config.js](plugins/woocommerce/client/blocks/webpack.config.js)
- [plugins/woocommerce/composer.json](plugins/woocommerce/composer.json)
- [plugins/woocommerce/composer.lock](plugins/woocommerce/composer.lock)
- [plugins/woocommerce/includes/class-woocommerce.php](plugins/woocommerce/includes/class-woocommerce.php)
- [plugins/woocommerce/package.json](plugins/woocommerce/package.json)
- [plugins/woocommerce/readme.txt](plugins/woocommerce/readme.txt)
- [plugins/woocommerce/src/Blocks/AssetsController.php](plugins/woocommerce/src/Blocks/AssetsController.php)
- [plugins/woocommerce/src/Container.php](plugins/woocommerce/src/Container.php)
- [plugins/woocommerce/src/Internal/RestApi/Routes/V4/Orders/CollectionQuery.php](plugins/woocommerce/src/Internal/RestApi/Routes/V4/Orders/CollectionQuery.php)
- [plugins/woocommerce/src/Internal/RestApi/Routes/V4/Orders/Controller.php](plugins/woocommerce/src/Internal/RestApi/Routes/V4/Orders/Controller.php)
- [plugins/woocommerce/src/Internal/RestApi/Routes/V4/Orders/Schema/OrderFeeSchema.php](plugins/woocommerce/src/Internal/RestApi/Routes/V4/Orders/Schema/OrderFeeSchema.php)
- [plugins/woocommerce/src/Internal/RestApi/Routes/V4/Orders/Schema/OrderItemSchema.php](plugins/woocommerce/src/Internal/RestApi/Routes/V4/Orders/Schema/OrderItemSchema.php)
- [plugins/woocommerce/src/Internal/RestApi/Routes/V4/Orders/Schema/OrderSchema.php](plugins/woocommerce/src/Internal/RestApi/Routes/V4/Orders/Schema/OrderSchema.php)
- [plugins/woocommerce/src/Internal/RestApi/Routes/V4/Orders/Schema/OrderShippingSchema.php](plugins/woocommerce/src/Internal/RestApi/Routes/V4/Orders/Schema/OrderShippingSchema.php)
- [plugins/woocommerce/src/Internal/RestApi/Routes/V4/Refunds/Controller.php](plugins/woocommerce/src/Internal/RestApi/Routes/V4/Refunds/Controller.php)
- [plugins/woocommerce/src/Internal/RestApi/Routes/V4/Refunds/DataUtils.php](plugins/woocommerce/src/Internal/RestApi/Routes/V4/Refunds/DataUtils.php)
- [plugins/woocommerce/src/Internal/RestApi/Routes/V4/Refunds/Schema/RefundSchema.php](plugins/woocommerce/src/Internal/RestApi/Routes/V4/Refunds/Schema/RefundSchema.php)
- [plugins/woocommerce/tests/e2e-pw/tests/onboarding/nox-onboarding.spec.ts](plugins/woocommerce/tests/e2e-pw/tests/onboarding/nox-onboarding.spec.ts)
- [plugins/woocommerce/tests/php/includes/rest-api/Controllers/Version4/Orders/class-wc-rest-orders-v4-can-be-refunded-test.php](plugins/woocommerce/tests/php/includes/rest-api/Controllers/Version4/Orders/class-wc-rest-orders-v4-can-be-refunded-test.php)
- [plugins/woocommerce/tests/php/includes/rest-api/Controllers/Version4/Orders/class-wc-rest-orders-v4-controller-tests.php](plugins/woocommerce/tests/php/includes/rest-api/Controllers/Version4/Orders/class-wc-rest-orders-v4-controller-tests.php)
- [plugins/woocommerce/tests/php/includes/rest-api/Controllers/Version4/Refunds/class-wc-rest-refunds-v4-controller-tests.php](plugins/woocommerce/tests/php/includes/rest-api/Controllers/Version4/Refunds/class-wc-rest-refunds-v4-controller-tests.php)
- [plugins/woocommerce/tests/php/src/Blocks/AssetsController.php](plugins/woocommerce/tests/php/src/Blocks/AssetsController.php)
- [plugins/woocommerce/tests/php/src/Internal/AbilitiesApi/AbilitiesApiIntegrationTest.php](plugins/woocommerce/tests/php/src/Internal/AbilitiesApi/AbilitiesApiIntegrationTest.php)
- [plugins/woocommerce/tests/php/src/Internal/RestApi/Routes/V4/Refunds/DataUtilsTest.php](plugins/woocommerce/tests/php/src/Internal/RestApi/Routes/V4/Refunds/DataUtilsTest.php)
- [plugins/woocommerce/woocommerce.php](plugins/woocommerce/woocommerce.php)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)

</details>



This document provides a high-level introduction to the WooCommerce monorepo structure, its purpose as a unified development environment, and the major systems that comprise the WooCommerce ecosystem. It covers the repository organization, package management approach, core architectural patterns, and how the various systems interact.

For detailed information about specific subsystems:
- Repository directory layout and workspace organization: see [Repository Structure](#1.1)
- Build pipeline and compilation process: see [Build and Development System](#2)
- Core plugin architecture and initialization: see [WooCommerce Core Plugin](#3)
- High-Performance Order Storage system: see [Data Storage and HPOS](#4)
- REST API implementation: see [REST API and External Interfaces](#5)
- JavaScript packages and admin UI: see [Frontend and Admin Components](#6)
- Testing infrastructure: see [Testing Framework](#7)
- CI/CD pipeline: see [CI/CD Pipeline](#8)

## Purpose

The WooCommerce monorepo serves as a unified codebase containing the WooCommerce core plugin, JavaScript packages, PHP packages, development tools, and related plugins. It enables coordinated development across multiple interdependent packages while maintaining consistent versioning, testing, and release processes.

The monorepo is located at `https://github.com/woocommerce/woocommerce` and uses pnpm workspaces to manage dependencies between packages.

**Sources:** [package.json:1-14](), [README.md:1-8]()

## Monorepo Structure

The repository is organized into three primary workspace categories managed by pnpm:

| Workspace Pattern | Purpose | Examples |
|------------------|---------|----------|
| `packages/js/*` | JavaScript/TypeScript packages for admin UI | `@woocommerce/components`, `@woocommerce/data`, `@woocommerce/product-editor` |
| `packages/php/*` | PHP packages for backend functionality | `blueprint`, `email-editor`, `monorepo-plugin` |
| `plugins/*` | WordPress plugins | `woocommerce` (core plugin), block libraries |
| `tools/*` | Development utilities | `monorepo-utils`, `cherry-pick` |

### Monorepo Configuration

```mermaid
graph TB
    subgraph "Root Configuration"
        A["package.json<br/>packageManager: pnpm@10.33.0"]
        B["pnpm-workspace.yaml<br/>(defines workspaces)"]
        C[".gitignore<br/>(build artifacts)"]
    end
    
    subgraph "JavaScript Workspaces"
        D["packages/js/*"]
        E["@woocommerce/components"]
        F["@woocommerce/data"]
        G["@woocommerce/product-editor"]
    end
    
    subgraph "PHP Workspaces"
        H["packages/php/*"]
        I["blueprint"]
        J["email-editor"]
    end
    
    subgraph "Plugin Workspaces"
        K["plugins/*"]
        L["plugins/woocommerce"]
    end
    
    subgraph "Tool Workspaces"
        M["tools/*"]
        N["monorepo-utils"]
        O["cherry-pick"]
    end
    
    A --> D
    A --> H
    A --> K
    A --> M
    
    D --> E
    D --> F
    D --> G
    
    H --> I
    H --> J
    
    K --> L
    
    M --> N
    M --> O
```

**Sources:** [package.json:1-82](), [README.md:33-42](), [.gitignore:1-143]()

## Core WooCommerce Plugin Architecture

The core WooCommerce plugin is located at `plugins/woocommerce/` and serves as the central integration point for all systems. The plugin initialization follows a specific sequence:

### Plugin Initialization Sequence

```mermaid
graph TB
    A["woocommerce.php:1-68<br/>Plugin Entry Point"]
    B["WC_PLUGIN_FILE constant<br/>Line 20"]
    C["Autoloader::init()<br/>Line 27"]
    D["Packages::init()<br/>Line 30"]
    E["Container instantiation<br/>Line 38"]
    F["WooCommerce::instance()<br/>Line 47"]
    G["class-woocommerce.php:52<br/>class WooCommerce"]
    
    H["session<br/>Line 83"]
    I["product_factory<br/>Line 106"]
    J["cart<br/>Line 127"]
    K["customer<br/>Line 134"]
    
    L["Container services<br/>Lines 11-44"]
    M["CustomOrdersTableController"]
    N["FeaturesController"]
    O["BatchProcessingController"]
    P["ProductCacheController"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    
    G --> H
    G --> I
    G --> J
    G --> K
    
    G --> L
    L --> M
    L --> N
    L --> O
    L --> P
```

**Sources:** [plugins/woocommerce/woocommerce.php:1-68](), [plugins/woocommerce/includes/class-woocommerce.php:11-155]()

### Dependency Injection Container

The WooCommerce container (`$GLOBALS['wc_container']`) is instantiated early in the plugin lifecycle and provides dependency injection for internal classes. The `wc_get_container()` function provides global access:

```mermaid
graph LR
    A["wc_get_container()<br/>woocommerce.php:57"]
    B["$GLOBALS['wc_container']<br/>Container instance"]
    
    C["CustomOrdersTableController<br/>class-woocommerce.php:18"]
    D["FeaturesController<br/>class-woocommerce.php:20"]
    E["BatchProcessingController<br/>class-woocommerce.php:13"]
    F["ProductCacheController<br/>class-woocommerce.php:14"]
    G["AbilitiesRegistry<br/>class-woocommerce.php:22"]
    H["MCPAdapterProvider<br/>class-woocommerce.php:21"]
    
    A --> B
    B --> C
    B --> D
    B --> E
    B --> F
    B --> G
    B --> H
```

The container is used by code in `includes/` to get instances of classes in `src/`. Controllers and services register themselves on instantiation by hooking into WordPress actions and filters.

**Sources:** [plugins/woocommerce/woocommerce.php:38-59](), [plugins/woocommerce/includes/class-woocommerce.php:11-44]()

## Package Management

The monorepo uses pnpm workspaces with version `10.33.0` as the package manager. This provides:

1. **Workspace Protocol**: Packages can depend on each other using `workspace:*` in their `package.json`
2. **Shared Lock File**: Single `pnpm-lock.yaml` for the entire repository
3. **Efficient Storage**: Packages are symlinked from a central store
4. **Parallel Execution**: Build scripts can run concurrently across workspaces

### Key Build Scripts

| Script | Purpose | Execution Pattern |
|--------|---------|-------------------|
| `build` | Build all projects in workspaces | `pnpm -r --workspace-concurrency=Infinity --stream '/^build:project:.*$/'` |
| `test` | Run all tests recursively | `pnpm -r test` |
| `lint` | Lint all packages recursively | `pnpm -r lint` |
| `clean` | Remove node_modules and vendor dirs | `rimraf -g '**/node_modules' 'packages/*/*/vendor' 'plugins/*/vendor'` |
| `sync-dependencies` | Align dependency versions | `pnpm exec syncpack -- fix-mismatches` |

**Sources:** [package.json:1-82](), [pnpm-lock.yaml:1-176]()

## Major System Components

### Core Systems Overview

```mermaid
graph TB
    subgraph "Core Plugin Layer"
        A["WooCommerce class<br/>class-woocommerce.php:52"]
        B["wc_get_container()<br/>Container access"]
    end
    
    subgraph "Data Storage Layer"
        C["CustomOrdersTableController<br/>HPOS orchestration"]
        D["LookupDataStore<br/>Product attributes"]
        E["DataRegenerator<br/>Attribute sync"]
    end
    
    subgraph "Feature Management"
        G["FeaturesController<br/>Feature flags"]
    end
    
    subgraph "API Layer"
        I["REST API<br/>External access"]
        J["MCPAdapterProvider<br/>MCP integration"]
        K["AbilitiesRegistry<br/>Permissions"]
    end
    
    subgraph "Admin UI Layer"
        L["Marketplace<br/>Extension suggestions"]
        M["ComingSoonRequestHandler<br/>Store visibility"]
    end
    
    A --> B
    B --> C
    B --> G
    B --> K
    
    C --> D
    C --> E
    
    I --> K
    I --> J
    
    A --> L
    A --> M
```

**Sources:** [plugins/woocommerce/includes/class-woocommerce.php:11-44](), [plugins/woocommerce/woocommerce.php:38-62]()

## Version Information

| Component | Version | Requirement |
|-----------|---------|-------------|
| WooCommerce Core | 11.0.0-dev | - |
| Node.js | ^24.15.0 | Required |
| pnpm | 10.33.0 | Required |
| PHP | >=7.4 | Minimum |
| WordPress | >=6.9 | Minimum |
| TypeScript | 5.7.x | Development |

**Sources:** [plugins/woocommerce/woocommerce.php:6](), [package.json:6-9](), [plugins/woocommerce/readme.txt:4-7]()

## Testing Strategy

The monorepo includes comprehensive testing infrastructure:

- **PHP Unit Tests**: PHPUnit with `phpunit.xml` configuration, executed via `pnpm test:unit`.
- **E2E Tests**: Playwright based end-to-end tests, executed via `pnpm test:e2e`.
- **API Tests**: Specialized API tests, executed via `pnpm test:api`.
- **Performance Tests**: k6 based performance metrics, executed via `pnpm test:perf`.

**Sources:** [plugins/woocommerce/package.json:58-95](), [plugins/woocommerce/composer.json:133-135]()

## Composer Configuration

The core plugin uses Composer for PHP dependency management. It integrates internal monorepo packages and external Jetpack libraries.

### Key Dependencies

| Package | Purpose |
|---------|---------|
| `woocommerce/action-scheduler` | Background job processing |
| `automattic/jetpack-autoloader` | Optimized class autoloading |
| `woocommerce/blueprint` | Site setup and migration patterns |
| `wordpress/abilities-api` | Feature-based permission checks |
| `wordpress/mcp-adapter` | Model Context Protocol for AI tools |

The autoloader configuration uses PSR-4 namespaces:
- `Automattic\WooCommerce\` → `src/`
- `Automattic\WooCommerce\Vendor\` → `lib/packages/`

**Sources:** [plugins/woocommerce/composer.json:45-61](), [plugins/woocommerce/composer.json:101-104]()

## Development Workflow

### Local Development Setup

1. Clone the repository.
2. Ensure Node.js (via NVM) and pnpm are installed.
3. Install dependencies: `pnpm install -frozen-lockfile`.
4. Build the monorepo: `pnpm build`.
5. Start the development environment for WooCommerce core: `pnpm wc:env`.

For detailed setup instructions, see [Getting Started](#1.2).

**Sources:** [README.md:9-31](), [package.json:20-42]()

---

