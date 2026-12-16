<!-- source: DeepWiki mcp.deepwiki.com · repo vuestorefront/vue-storefront · page 4 Build and Development System · fetched 2026-11-17 -->

# Build and Development System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/package.json](docs/package.json)
- [package.json](package.json)
- [yarn.lock](yarn.lock)

</details>



This document explains the build and development infrastructure for Vue Storefront (Alokai). It covers how the codebase is built, tested, and published, including the monorepo structure, build tools, testing framework, and versioning system.

For information about the overall architecture, see [Architecture](#2) and for monorepo package organization details, see [Monorepo Structure](#3).

## Overview

Alokai uses a modern build system centered around Yarn Workspaces for package management and Turborepo for optimized builds. The system is designed to efficiently handle a monorepo structure with multiple packages while maintaining consistent development practices across the codebase.

```mermaid
flowchart TD
    subgraph "Build System Components"
        YarnWS["Yarn Workspaces"]
        Turbo["Turborepo"]
        CS["Changesets"]
        Jest["Jest"]
        ESLint["ESLint"]
        APIExt["API Extractor"]
    end

    subgraph "Core Functions"
        Build["build"]
        Test["test"]
        Lint["lint"]
        Publish["publish"]
        Docs["documentation"]
    end

    YarnWS --> |"manages dependencies"| Build
    Turbo --> |"orchestrates"| Build
    Turbo --> |"orchestrates"| Test
    Turbo --> |"orchestrates"| Lint
    CS --> |"handles"| Publish
    Jest --> |"runs"| Test
    ESLint --> |"performs"| Lint
    APIExt --> |"generates"| Docs
```

Sources: [package.json:4-16](), [docs/package.json:5-17]()

## Monorepo Package Management

Alokai is structured as a monorepo using Yarn Workspaces, which allows for:

1. Sharing dependencies across packages
2. Simplifying cross-package development
3. Running commands across all packages
4. Optimizing node_modules storage

All packages are located in the `packages` directory, as defined in the root `package.json`.

```mermaid
flowchart TD
    Root["Root package.json"] --> YarnWS["Yarn Workspaces"]
    YarnWS --> Packages["packages/*"]
    
    Packages --> SDK["sdk"]
    Packages --> Middleware["middleware"]
    Packages --> Multistore["multistore"]
    Packages --> Core["core"]
    Packages --> Others["Other packages"]
    
    Root --> |"defines scripts"| Scripts
    
    subgraph "Scripts"
        Build["build"]
        Test["test"]
        Lint["lint"]
        CI["ci"]
    end
```

Sources: [package.json:39-43]()

### Node and Package Requirements

The project requires Node.js version 18 or higher and uses Yarn as the package manager.

```
Node.js >= 18
Yarn 1.x (1.22.22)
```

Sources: [package.json:50-53]()

## Build System with Turborepo

Turborepo is used to optimize and parallelize build processes across packages in the monorepo.

### Build Scripts and Process

The main build process is initiated by running `yarn build` which invokes Turborepo to build all packages in the correct dependency order.

```mermaid
flowchart TD
    YarnBuild["yarn build"] --> Turbo["turbo run build"]
    
    Turbo --> |"determines build order"| DependencyGraph
    DependencyGraph --> |"builds in parallel"| Packages
    
    subgraph "DependencyGraph"
        Core["core"]
        SDK["sdk depends on core"]
        Middleware["middleware depends on core"]
        Multistore["multistore depends on middleware"]
    end
    
    subgraph "Packages"
        BuildCore["Build core"]
        BuildSDK["Build sdk"]
        BuildMiddleware["Build middleware"]
        BuildMultistore["Build multistore"]
    end
    
    Core --> BuildCore
    SDK --> BuildSDK
    Middleware --> BuildMiddleware
    Multistore --> BuildMultistore
```

Sources: [package.json:6]()

### Using Turbo

Turborepo caches build outputs to speed up subsequent builds. The `turbo.json` file (not shown in the provided files but inferred from the scripts) configures the build pipeline and specifies which packages depend on others, ensuring correct build order.

Key scripts managed by Turbo include:

- `build`: Compiles all packages
- `test`: Runs tests across packages
- `lint`: Runs linting across packages
- `ci`: Runs the full CI pipeline (build, test, lint)

Sources: [package.json:6-11]()

## Testing Framework

Alokai uses Jest for testing, with configuration provided by the `@vue-storefront/jest-config` package.

### Test Types

The testing framework is organized into different test types:

- **Unit tests**: `yarn test:unit` - Tests individual functions and components
- **Integration tests**: `yarn test:integration` - Tests interactions between packages
- **End-to-end tests**: Not explicitly defined in the provided scripts but may exist in individual packages

The main `test` script runs all the test types.

```mermaid
flowchart LR
    YarnTest["yarn test"] --> Turbo["turbo run test"]
    
    Turbo --> UnitTests["Unit Tests"]
    Turbo --> IntegrationTests["Integration Tests"]
    
    subgraph "Testing Tools"
        Jest["Jest"]
        TSJest["ts-jest"]
    end
    
    Jest -.-> UnitTests
    Jest -.-> IntegrationTests
    TSJest -.-> UnitTests
    TSJest -.-> IntegrationTests
```

Sources: [package.json:7-9](), [package.json:29-34]()

## Versioning and Publishing

Alokai uses Changesets for versioning and publishing packages.

### Changesets Workflow

The workflow for releasing new versions of packages follows these steps:

1. Developers create changeset files describing changes
2. The changesets are versioned during the release process
3. Packages are published with the appropriate version bumps

```mermaid
flowchart TD
    CreateChangeset["Create Changeset"] --> Version["yarn changesets:version"]
    Version --> UpdateDocs["Update Documentation"]
    UpdateDocs --> Publish["yarn changesets:publish"]
    
    subgraph "Changesets Process"
        CreateChangeset
        Version
        UpdateDocs
        Publish
    end
    
    subgraph "Documentation Update"
        APIExtract["API Extraction"]
        AddChangelogs["Add Changelogs"]
    end
    
    UpdateDocs --> APIExtract
    UpdateDocs --> AddChangelogs
```

Sources: [package.json:12-15](), [docs/package.json:10-17]()

### Version Command

The `changesets:version` command:
1. Updates package versions based on changesets
2. Installs dependencies with the updated versions
3. Prepares documentation

```
yarn changeset version && YARN_ENABLE_IMMUTABLE_INSTALLS=false yarn install && yarn prepare:docs
```

Sources: [package.json:12]()

### Publish Command

The `changesets:publish` command:
1. Builds all packages
2. Publishes packages to the npm registry

```
yarn build && yarn changeset publish
```

Sources: [package.json:13]()

## Documentation Generation

The documentation system uses Microsoft's API Extractor and API Documenter to generate API documentation.

### API Documentation Workflow

```mermaid
flowchart TD
    PrepDocs["yarn prepare:docs"] --> ApiExtract["yarn api-extract"]
    ApiExtract --> ExtractMiddleware["Extract Middleware API"]
    ApiExtract --> ExtractMultistore["Extract Multistore API"]
    ApiExtract --> ExtractSDK["Extract SDK API"]
    
    ExtractMiddleware --> AddChangelogs["yarn add-changelogs"]
    ExtractMultistore --> AddChangelogs
    ExtractSDK --> AddChangelogs
    
    subgraph "API Extraction Tools"
        ApiExtractor["Microsoft API Extractor"]
        ApiDocumenter["Microsoft API Documenter"]
    end
    
    ApiExtractor -.-> ExtractMiddleware
    ApiExtractor -.-> ExtractMultistore
    ApiExtractor -.-> ExtractSDK
    ApiDocumenter -.-> AddChangelogs
```

Sources: [package.json:14-15](), [docs/package.json:10-17](), [docs/package.json:20-21]()

The documentation generation process includes:

1. Extracting API information from TypeScript source files
2. Generating API documentation
3. Copying changelogs to documentation directories

## Linting and Code Style

Alokai uses ESLint for linting and enforcing code style guidelines.

### ESLint Configuration

The project uses the following ESLint-related packages:

- `@vue-storefront/eslint-config-integrations`: ESLint configuration for integration packages
- ESLint configurations specified in resolutions

```mermaid
flowchart TD
    YarnLint["yarn lint"] --> Turbo["turbo run lint"]
    Turbo --> |"executes linting"| Packages
    
    subgraph "Linting Configuration"
        ESLintConfig["ESLint Configuration"]
        Prettier["Prettier"]
        Husky["Husky Git Hooks"]
        LintStaged["Lint-Staged"]
    end
    
    ESLintConfig -.-> Packages
    Prettier -.-> Packages
    Husky -.-> |"pre-commit"| LintStaged
    LintStaged -.-> |"runs on staged files"| ESLintConfig
```

Sources: [package.json:10](), [package.json:23-24](), [package.json:44-48](), [package.json:28-30]()

### Code Style Guidelines

The project enforces code style using:

- ESLint for code quality rules
- Prettier for formatting
- Husky for Git hooks
- Lint-staged for running linters on staged files

Configuration for these tools is specified in the root package.json resolutions.

Sources: [package.json:44-48](), [package.json:28-30]()

## Continuous Integration

The CI pipeline is configured to run a series of checks on the codebase.

### CI Pipeline

The `ci` script runs the full pipeline:

```
yarn ci
```

This executes:
1. `turbo run build` - Build all packages
2. `turbo run test:unit` - Run unit tests
3. `turbo run test:integration` - Run integration tests
4. `turbo run lint` - Run linting

```mermaid
flowchart TD
    YarnCI["yarn ci"] --> Turbo["turbo run ci"]
    
    Turbo --> Build["build"]
    Turbo --> TestUnit["test:unit"]
    Turbo --> TestIntegration["test:integration"]
    Turbo --> Lint["lint"]
    
    subgraph "CI Steps"
        Build
        TestUnit
        TestIntegration
        Lint
    end
```

Sources: [package.json:11]()

## Development Workflow

A typical development workflow in the Alokai system includes:

1. **Setup**: Clone the repository and run `yarn install` to install dependencies
2. **Development**: Make changes to the codebase
3. **Testing**: Run `yarn test` to ensure changes don't break existing functionality
4. **Linting**: Run `yarn lint` to ensure code quality
5. **Building**: Run `yarn build` to verify that the changes can be built
6. **Creating a changeset**: Document changes using Changesets
7. **Committing**: Commit changes and push to GitHub

The Husky pre-commit hooks ensure that linting and tests pass before commits are made.

Sources: [package.json:5](), [package.json:28]()

## Summary

The Alokai build and development system is designed to efficiently handle a complex monorepo structure with multiple packages. It uses Yarn Workspaces for package management, Turborepo for optimized builds, Jest for testing, Changesets for versioning and publishing, and ESLint for linting and code style.

This infrastructure enables a streamlined development process that ensures code quality, documentation, and proper versioning across the entire codebase.

---

