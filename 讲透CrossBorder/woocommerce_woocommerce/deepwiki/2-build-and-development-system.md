<!-- source: DeepWiki mcp.deepwiki.com · repo woocommerce/woocommerce · page 2 Build and Development System · fetched 2026-11-17 -->

# Build and Development System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [plugins/woocommerce/tests/e2e-pw/tests/onboarding/nox-onboarding.spec.ts](plugins/woocommerce/tests/e2e-pw/tests/onboarding/nox-onboarding.spec.ts)
- [plugins/woocommerce/tests/php/src/Blocks/AssetsController.php](plugins/woocommerce/tests/php/src/Blocks/AssetsController.php)
- [plugins/woocommerce/tests/php/src/Internal/AbilitiesApi/AbilitiesApiIntegrationTest.php](plugins/woocommerce/tests/php/src/Internal/AbilitiesApi/AbilitiesApiIntegrationTest.php)
- [plugins/woocommerce/woocommerce.php](plugins/woocommerce/woocommerce.php)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)

</details>



The WooCommerce monorepo uses a comprehensive build and development system that orchestrates package management, asset compilation, and development workflows across multiple JavaScript packages and PHP plugins. This page documents the build infrastructure, toolchain, and development processes.

For detailed information about specific subsystems, see:
- [Package Management and Workspaces](#2.1) — pnpm workspaces, `.syncpackrc`, and dependency management.
- [Build Pipeline and Toolchain](#2.2) — Webpack, wireit caching, and Babel transpilation.
- [Development Scripts and Commands](#2.3) — Reference guide for common `pnpm` scripts.
- [Code Quality and Linting](#2.4) — PHPCS, PHPStan, ESLint, and Husky hooks.
- [Git Configuration and Line Endings](#2.5) — `.gitattributes` and repository hygiene.

## Overview

The build system is designed around a monorepo structure managed by pnpm workspaces, with a multi-stage compilation pipeline. The system requires Node.js `^24.15.0` and uses pnpm `10.33.0` as the package manager [package.json:6-9]().

**Build System Architecture**

```mermaid
flowchart TD
    Dev["Developer"] --> pnpmInstall["pnpm install"]
    
    pnpmInstall --> Workspaces["pnpm Workspaces"]
    Workspaces --> PkgJS["packages/js/*"]
    Workspaces --> Plugins["plugins/*"]
    
    Dev --> BuildCmd["pnpm build"]
    BuildCmd --> WireitOrch["wireit Task Orchestrator"]
    
    WireitOrch --> TSC["TypeScript Compiler"]
    WireitOrch --> Webpack["webpack 5.97.x"]
    WireitOrch --> Babel["@babel/core 7.25.7"]
    
    TSC --> BuildTypes["build-types/"]
    Webpack --> BuildCJS["build/ (CommonJS)"]
    Webpack --> BuildESM["build-module/ (ESM)"]
    Babel --> Transpiled["Transpiled JS"]
    
    subgraph "Output Formats"
        BuildTypes
        BuildCJS
        BuildESM
    end
    
    BuildTypes --> Consumers["Package Consumers"]
    BuildCJS --> Consumers
    BuildESM --> Consumers
```

The build system produces three primary output formats:
- `build/`: CommonJS modules for Node.js consumption [.gitignore:41]().
- `build-module/`: ES modules for modern bundlers [.gitignore:42]().
- `build-types/`: TypeScript type definitions [.gitignore:45]().

Sources: [package.json:1-80](), [.gitignore:41-47]()

## Core Technologies

The build system is built on the following core technologies:

| Technology | Version | Purpose |
|------------|---------|---------|
| pnpm | 10.33.0 | Package manager and workspace orchestrator [package.json:6]() |
| Node.js | ^24.15.0 | JavaScript runtime requirement [package.json:8]() |
| TypeScript | 5.7.x | Type checking and definition generation [package.json:72]() |
| webpack | 5.97.x | Module bundler [package.json:73]() |
| @babel/core | 7.25.7 | JavaScript transpiler [package.json:76]() |
| syncpack | ^10.9.3 | Dependency version synchronization [package.json:71]() |
| husky | ^9.0.11 | Git hooks management [package.json:58]() |

**Dependency Management**
The root `package.json` defines pnpm overrides to enforce consistent versions, such as `@types/react: 18.3.x` and `sass: 1.69.5` [package.json:82-91](). It also includes `patchedDependencies` for upstream WordPress packages [package.json:92-94]().

Sources: [package.json:6-95](), [pnpm-lock.yaml:7-169]()

## Root-Level Build Commands

The root `package.json` defines monorepo-wide build and maintenance commands that operate across all workspaces.

**Primary Build Commands**

| Script | Command | Purpose |
|--------|---------|---------|
| `build` | `pnpm -r --workspace-concurrency=Infinity --stream '/^build:project:.*$/'` | Executes all project build scripts with unlimited concurrency [package.json:21]() |
| `test` | `pnpm -r test` | Runs test scripts in all packages [package.json:22]() |
| `lint` | `pnpm -r lint` | Runs linting in all packages [package.json:23]() |
| `wc:build` | `pnpm --filter='@woocommerce/plugin-woocommerce' build` | Targeted build for the core WooCommerce plugin [package.json:32]() |

**Maintenance Commands**

| Script | Command | Purpose |
|--------|---------|---------|
| `clean` | `rimraf -g '**/node_modules' ...` | Removes all `node_modules` and PHP `vendor` directories [package.json:25]() |
| `clean:build` | `rimraf -g 'packages/js/*/build' ...` | Removes build artifacts and cleans assets [package.json:26]() |
| `sync-dependencies` | `pnpm exec syncpack -- fix-mismatches` | Synchronizes dependency versions across workspaces [package.json:30]() |

Sources: [package.json:20-42]()

## Development Toolchain

The development toolchain includes linting, formatting, and code quality enforcement for both JavaScript and PHP code.

**PHP Code Quality**
PHP-specific tooling is managed through Composer within the WooCommerce plugin:
- **PHP_CodeSniffer**: Enforces WordPress Coding Standards via `composer run-script phpcs` [plugins/woocommerce/composer.json:136-138]().
- **PHPStan**: Performs static analysis at level 8 (configured in `phpstan.neon`) [plugins/woocommerce/composer.json:163-168]().
- **PHPUnit**: Executes the PHP test suite [plugins/woocommerce/composer.json:133-135]().

**JavaScript Toolchain**
- **ESLint**: Linting for JS/TS using `@woocommerce/eslint-plugin` [package.json:48]().
- **Prettier**: Code formatting using `@wordpress/prettier-config` [package.json:51]().
- **Husky**: Initializes git hooks via the `postinstall` script [package.json:28]().

**Toolchain Mapping**

```mermaid
graph LR
    subgraph "Natural Language Space"
        Linter["'Check code style'"]
        StaticAnalysis["'Find bugs without running'"]
        TestRunner["'Run unit tests'"]
    end

    subgraph "Code Entity Space"
        Linter --> phpcs["phpcs [plugins/woocommerce/composer.json:136]"]
        Linter --> eslint["eslint [plugins/woocommerce/package.json:47]"]
        StaticAnalysis --> phpstan["phpstan [plugins/woocommerce/composer.json:163]"]
        TestRunner --> phpunit["phpunit [plugins/woocommerce/composer.json:133]"]
        TestRunner --> jest["jest [package.json:59]"]
    end
```

Sources: [plugins/woocommerce/composer.json:133-168](), [package.json:44-74](), [plugins/woocommerce/package.json:41-55]()

## Asset Compilation Process

The asset compilation process handles different file types through specialized pipelines, primarily orchestrated by Webpack and Wireit.

**JavaScript/TypeScript Pipeline**
The system uses Babel for transpilation with `@babel/preset-env` and `@wordpress/babel-preset-default` [package.json:45, 77]().

**SCSS/CSS Processing**
SASS files are processed using `sass-loader` (v10.5.x) and `sass` (v1.69.5) [package.json:69-70]().

**Wireit Integration**
The build system uses `wireit` for intelligent caching. For example, the WooCommerce Admin library uses wireit to manage its bundle and type generation [plugins/woocommerce/client/admin/package.json:15-18]().

**Asset Build Flow**

```mermaid
flowchart LR
    subgraph "Source Space"
        TS["src/*.ts"]
        SCSS["src/*.scss"]
    end

    subgraph "Processing Space"
        TS --> Babel["Babel [package.json:76]"]
        SCSS --> SASS["SASS [package.json:69]"]
        Babel --> Webpack["Webpack [package.json:73]"]
    end

    subgraph "Output Space"
        Webpack --> build["build/ [.gitignore:41]"]
        SASS --> buildstyle["build-style/ [.gitignore:43]"]
    end
```

Sources: [package.json:45-80](), [.gitignore:41-47](), [plugins/woocommerce/client/admin/package.json:15-18]()

---

