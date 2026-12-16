<!-- source: DeepWiki mcp.deepwiki.com · repo vuestorefront/vue-storefront · page 3 Monorepo Structure · fetched 2026-11-17 -->

# Monorepo Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/3.middleware/3.api/middleware.api.json](docs/content/3.middleware/3.api/middleware.api.json)
- [docs/content/3.middleware/3.api/multistore.api.json](docs/content/3.middleware/3.api/multistore.api.json)
- [docs/content/3.middleware/3.api/multistore.md](docs/content/3.middleware/3.api/multistore.md)
- [docs/content/3.middleware/4.reference/change-log.md](docs/content/3.middleware/4.reference/change-log.md)
- [docs/content/3.middleware/4.reference/multistore/change-log.md](docs/content/3.middleware/4.reference/multistore/change-log.md)
- [docs/content/4.sdk/4.api/sdk.api.json](docs/content/4.sdk/4.api/sdk.api.json)
- [docs/content/4.sdk/5.reference/sdk-change-log.md](docs/content/4.sdk/5.reference/sdk-change-log.md)
- [docs/package.json](docs/package.json)
- [package.json](package.json)
- [packages/middleware/CHANGELOG.md](packages/middleware/CHANGELOG.md)
- [packages/middleware/package.json](packages/middleware/package.json)
- [packages/multistore/.eslintignore](packages/multistore/.eslintignore)
- [packages/multistore/CHANGELOG.md](packages/multistore/CHANGELOG.md)
- [packages/multistore/LICENSE.md](packages/multistore/LICENSE.md)
- [packages/multistore/package.json](packages/multistore/package.json)
- [packages/sdk/CHANGELOG.md](packages/sdk/CHANGELOG.md)
- [packages/sdk/package.json](packages/sdk/package.json)
- [yarn.lock](yarn.lock)

</details>



This document explains the architecture and organization of the Vue Storefront (Alokai) monorepo, including its build system, package management, and inter-package relationships. It provides a technical overview of how the codebase is structured and how the different components work together.

For information about individual architectural components, see [Architecture](#2).

## Overview

Vue Storefront (Alokai) uses a monorepo approach to manage its codebase, which brings several advantages:

- Centralized dependency management
- Consistent tooling across packages
- Simplified versioning and release process
- Easier cross-package changes and refactoring
- Shared configuration and build scripts

The monorepo is built using Yarn Workspaces for package management, Turbo for build orchestration, and Changesets for versioning and publishing.

```mermaid
graph TD
    subgraph "Monorepo Structure"
        Root["Root Package"]
        Workspaces["Yarn Workspaces"]
        Turbo["Turbo Build System"]
        Changesets["Changesets Versioning"]
        
        Root --> Workspaces
        Root --> Turbo
        Root --> Changesets
    end
    
    subgraph "Packages"
        Middleware["@vue-storefront/middleware"]
        SDK["@vue-storefront/sdk"]
        Multistore["@vue-storefront/multistore"]
        OtherPackages["Other Packages..."]
    end
    
    Workspaces --> Middleware
    Workspaces --> SDK
    Workspaces --> Multistore
    Workspaces --> OtherPackages
    
    subgraph "Documentation"
        APIExtractor["API Extractor"]
        Changelogs["Changelogs"]
        Docs["Documentation Site"]
        
        APIExtractor --> Docs
        Changelogs --> Docs
    end
```

Sources: [package.json:1-54](https://github.com/vuestorefront/vue-storefront/blob/main/package.json)

## Package Management with Yarn Workspaces

The monorepo uses Yarn Workspaces to manage multiple packages within a single repository. All packages are located in the `packages/` directory.

```mermaid
graph TD
    subgraph "Root"
        RootPackage["package.json"]
        Workspaces["workspaces: packages/*"]
    end
    
    subgraph "Packages Directory"
        Middleware["middleware/"]
        SDK["sdk/"]
        Multistore["multistore/"]
        OtherPackages["..."]
    end
    
    Workspaces --> Middleware
    Workspaces --> SDK
    Workspaces --> Multistore
    Workspaces --> OtherPackages
    
    subgraph "Package Structure"
        PackageJson["package.json"]
        SourceCode["src/"]
        Tests["__tests__/"]
        BuildOutput["lib/"]
        Config["Configuration files"]
    end
    
    Middleware --> PackageJson
    Middleware --> SourceCode
    Middleware --> Tests
    Middleware --> BuildOutput
    Middleware --> Config
```

### Key Packages

1. **Middleware (`@vue-storefront/middleware`)**
   - The server-side component that acts as a bridge between frontend applications and backend services
   - Version: 5.3.2
   - Provides API routing, error handling, and integration management

2. **SDK (`@vue-storefront/sdk`)**
   - The client-side SDK for communicating with the middleware
   - Version: 3.4.1
   - Provides a standardized way for frontend applications to interact with backend services

3. **Multistore (`@vue-storefront/multistore`)**
   - An extension for the middleware enabling multi-store configurations
   - Version: 4.1.2
   - Allows for store-specific configurations and routing

### Package Interdependencies

```mermaid
graph TD
    subgraph "Dependencies"
        SDK["@vue-storefront/sdk"] --> Logger["@vue-storefront/logger"]
        SDK -.-> |"dev dependency"| Middleware["@vue-storefront/middleware"]
        
        Middleware --> Logger
        Middleware --> Express["express"]
        Middleware --> Other1["Other dependencies..."]
        
        Multistore["@vue-storefront/multistore"] --> Middleware
        Multistore --> Express
    end
```

Sources: [packages/middleware/package.json:1-46](https://github.com/vuestorefront/vue-storefront/blob/main/packages/middleware/package.json), [packages/sdk/package.json:1-40](https://github.com/vuestorefront/vue-storefront/blob/main/packages/sdk/package.json), [packages/multistore/package.json:1-29](https://github.com/vuestorefront/vue-storefront/blob/main/packages/multistore/package.json)

## Build System with Turbo

The monorepo uses Turbo to manage the build process across all packages. Turbo enables fast, incremental builds by caching build outputs and running tasks in parallel.

```mermaid
graph TD
    subgraph "Turbo Build System"
        Root["yarn build (root)"] --> Turbo["turbo run build"]
        Turbo --> ParallelBuilds["Parallel package builds"]
        
        ParallelBuilds --> MiddlewareBuild["middleware build"]
        ParallelBuilds --> SDKBuild["sdk build"]
        ParallelBuilds --> MultistoreBuild["multistore build"]
        ParallelBuilds --> OtherBuilds["other packages build"]
        
        subgraph "Build Process (per package)"
            CleanLib["rimraf lib"] --> RollupBuild["rollup -c"]
            RollupBuild --> OutputLib["Generate lib/"]
            OutputLib --> ESModule["index.es.js"]
            OutputLib --> CommonJS["index.cjs.js"]
            OutputLib --> TypeDefs["index.d.ts"]
        end
    end
    
    subgraph "Other Pipelines"
        TestPipeline["yarn test"]
        LintPipeline["yarn lint"]
        CIPipeline["yarn ci"]
    end
```

### Key Build Commands

- `yarn build` - Builds all packages in parallel
- `yarn test` - Runs tests for all packages
- `yarn lint` - Runs linting for all packages
- `yarn ci` - Runs build, tests, and linting for continuous integration

Each package defines its own build configuration using Rollup, typically outputting:
- CommonJS format (`lib/index.cjs.js`)
- ES Module format (`lib/index.es.js`)
- TypeScript definitions (`lib/index.d.ts`)

Sources: [package.json:4-15](https://github.com/vuestorefront/vue-storefront/blob/main/package.json), [packages/middleware/package.json:12-14](https://github.com/vuestorefront/vue-storefront/blob/main/packages/middleware/package.json), [packages/sdk/package.json:11-13](https://github.com/vuestorefront/vue-storefront/blob/main/packages/sdk/package.json)

## Versioning and Publishing with Changesets

Changesets is used to manage versioning and publishing of packages. It provides a way to:
- Document changes for each package
- Calculate version bumps based on changes
- Update changelogs automatically
- Publish packages to npm

```mermaid
graph TD
    subgraph "Changesets Workflow"
        CreateChangeset["Developer creates changeset file"] --> CommitChangeset["Commit changeset"]
        CommitChangeset --> MergePR["Merge PR with changeset"]
        MergePR --> VersionCommand["yarn changesets:version"]
        VersionCommand --> UpdateVersions["Update package versions"]
        UpdateVersions --> GenerateChangelogs["Generate CHANGELOG.md updates"]
        GenerateChangelogs --> PublishCommand["yarn changesets:publish"]
        PublishCommand --> BuildPackages["Build all packages"]
        BuildPackages --> PublishNPM["Publish to npm registry"]
    end
```

### Changesets Commands

- `yarn changesets:version` - Updates package versions and changelogs based on changeset files
- `yarn changesets:publish` - Builds and publishes packages to npm

The changelogs generated by changesets are also automatically copied to the documentation site.

Sources: [package.json:12-13](https://github.com/vuestorefront/vue-storefront/blob/main/package.json)

## Documentation System

The documentation system uses API Extractor to generate API documentation from TypeScript source code and automatically integrates changelogs from each package.

```mermaid
graph TD
    subgraph "Documentation Generation"
        PrepareDocsCommand["yarn prepare:docs"] --> APIExtractCommand["yarn api-extract"]
        APIExtractCommand --> ExtractMiddleware["middleware-ref"]
        APIExtractCommand --> ExtractMultistore["multistore-ref"]
        APIExtractCommand --> ExtractSDK["sdk-ref"]
        
        PrepareDocsCommand --> AddChangelogsCommand["yarn add-changelogs"]
        AddChangelogsCommand --> CopyMiddlewareChangelog["Copy middleware CHANGELOG.md"]
        AddChangelogsCommand --> CopyMultistoreChangelog["Copy multistore CHANGELOG.md"]
        AddChangelogsCommand --> CopySDKChangelog["Copy sdk CHANGELOG.md"]
        
        ExtractMiddleware --> APIJsonFiles["API JSON files"]
        ExtractMultistore --> APIJsonFiles
        ExtractSDK --> APIJsonFiles
        
        CopyMiddlewareChangelog --> ContentFiles["Documentation content files"]
        CopyMultistoreChangelog --> ContentFiles
        CopySDKChangelog --> ContentFiles
        
        APIJsonFiles --> NuxtSite["Nuxt.js documentation site"]
        ContentFiles --> NuxtSite
    end
```

### Documentation Process

1. API Extractor extracts API information from TypeScript source files
2. Changelogs are copied from package CHANGELOG.md files
3. Documentation is built using Nuxt.js

Sources: [package.json:14](https://github.com/vuestorefront/vue-storefront/blob/main/package.json), [docs/package.json:10-17](https://github.com/vuestorefront/vue-storefront/blob/main/docs/package.json)

## File Structure

The monorepo follows a consistent file structure pattern:

```
vue-storefront/
├── docs/                 # Documentation site
├── packages/             # All packages in the monorepo
│   ├── middleware/       # Server middleware package
│   │   ├── src/          # Source code
│   │   ├── lib/          # Build output (generated)
│   │   ├── package.json  # Package metadata
│   │   └── CHANGELOG.md  # Package changelog
│   ├── sdk/              # Client SDK package
│   │   ├── src/
│   │   ├── lib/
│   │   ├── package.json
│   │   └── CHANGELOG.md
│   ├── multistore/       # Multistore extension package
│   │   ├── src/
│   │   ├── lib/
│   │   ├── package.json
│   │   └── CHANGELOG.md
│   └── ...               # Other packages
├── package.json          # Root package.json
└── yarn.lock             # Yarn lock file
```

Each package typically includes:
- Source code in the `src/` directory
- Build output in the `lib/` directory
- Package metadata in `package.json`
- Changelog in `CHANGELOG.md`
- Configuration files for building, testing, and linting

## Package Versions and Compatibility

The Vue Storefront (Alokai) monorepo maintains different version numbers for each package, following semantic versioning. Current versions:

| Package | Version | Dependencies |
|---------|---------|-------------|
| @vue-storefront/middleware | 5.3.2 | @vue-storefront/logger, express, etc. |
| @vue-storefront/sdk | 3.4.1 | @vue-storefront/logger |
| @vue-storefront/multistore | 4.1.2 | @vue-storefront/middleware |

Packages maintain compatibility with specific versions of other packages. For example, the multistore package depends on middleware version ^5.1.0.

Sources: [packages/middleware/package.json:3](https://github.com/vuestorefront/vue-storefront/blob/main/packages/middleware/package.json), [packages/sdk/package.json:4](https://github.com/vuestorefront/vue-storefront/blob/main/packages/sdk/package.json), [packages/multistore/package.json:3](https://github.com/vuestorefront/vue-storefront/blob/main/packages/multistore/package.json)

## Development Workflow

```mermaid
graph LR
    subgraph "Developer Workflow"
        Clone["Clone repository"] --> InstallDeps["yarn install"]
        InstallDeps --> DevMode["yarn dev (in package)"]
        DevMode --> MakeChanges["Make changes"]
        MakeChanges --> Test["yarn test (in package)"]
        Test --> CreateChangeset["Create changeset"]
        CreateChangeset --> CommitChanges["Commit changes"]
        CommitChanges --> PullRequest["Create pull request"]
    end
    
    subgraph "Maintainer Workflow"
        ReviewPR["Review pull request"] --> MergePR["Merge pull request"]
        MergePR --> VersionBump["yarn changesets:version"]
        VersionBump --> Publish["yarn changesets:publish"]
    end
```

When developing in the monorepo:
1. Each package can be developed independently using its own dev mode
2. Changes that affect multiple packages can be coordinated through the monorepo structure
3. Changesets track changes across packages for versioning
4. Turbo ensures efficient builds even for large changes

Sources: [package.json:4-15](https://github.com/vuestorefront/vue-storefront/blob/main/package.json), [packages/middleware/package.json:11-20](https://github.com/vuestorefront/vue-storefront/blob/main/packages/middleware/package.json), [packages/sdk/package.json:11-20](https://github.com/vuestorefront/vue-storefront/blob/main/packages/sdk/package.json)

## Conclusion

The Vue Storefront (Alokai) monorepo provides a structured, efficient way to manage multiple related packages. By using modern tools like Yarn Workspaces, Turbo, and Changesets, it streamlines development, testing, and release processes while maintaining consistency across the codebase.

The monorepo structure makes it easier to implement cross-cutting changes, ensures compatibility between packages, and provides a unified development experience. It also simplifies documentation generation and changelog management, ensuring that users have access to up-to-date information about each package.

Sources: [package.json:1-54](https://github.com/vuestorefront/vue-storefront/blob/main/package.json)

---

