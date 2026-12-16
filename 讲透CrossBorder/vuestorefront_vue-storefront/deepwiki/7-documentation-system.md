<!-- source: DeepWiki mcp.deepwiki.com · repo vuestorefront/vue-storefront · page 7 Documentation System · fetched 2026-11-17 -->

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/package.json](docs/package.json)
- [package.json](package.json)
- [yarn.lock](yarn.lock)

</details>



This document describes the automated documentation generation system used in Vue Storefront (Alokai). It explains how API reference documentation is extracted from TypeScript code and how changelogs are integrated into the documentation site. For information about writing documentation content manually, see [Content Management System](#7.3).

## Overview

The Vue Storefront documentation system automates the creation of technical API reference documentation directly from TypeScript source code and ensures that changelogs are consistently incorporated into the documentation. This approach guarantees that API documentation remains accurate and up-to-date with the codebase.

The documentation system consists of two main components:
1. **API Extraction** - Using Microsoft's API Extractor to generate detailed API documentation
2. **Changelog Management** - Automatically incorporating package changelogs into the documentation site

### Documentation System Architecture

```mermaid
flowchart TD
    subgraph "Documentation Pipeline"
        TS["TypeScript Source Files"]
        Build["Build Process"]
        API_Extract["API Extractor"]
        API_Model["API Model (.api.json)"]
        API_Doc["API Documenter"]
        Ref_Docs["API Reference Documentation"]
        Changelogs["Package CHANGELOGs"]
        Copy_CL["Copy Changelogs Scripts"]
        CL_Docs["Changelog Documentation"]
        Nuxt["Nuxt Documentation Site"]
    end

    TS --> Build
    Build --> API_Extract
    API_Extract --> API_Model
    API_Model --> API_Doc
    API_Doc --> Ref_Docs
    Changelogs --> Copy_CL
    Copy_CL --> CL_Docs
    Ref_Docs --> Nuxt
    CL_Docs --> Nuxt
```

Sources: [package.json:12-15](), [docs/package.json:10-17]()

## API Extraction Process

The API extraction process uses Microsoft's API Extractor and API Documenter tools to generate comprehensive API reference documentation from TypeScript source code.

### API Extraction Workflow

```mermaid
sequenceDiagram
    participant TS as TypeScript Files
    participant Build as Build Process
    participant Extractor as API Extractor
    participant Model as API Model
    participant Documenter as API Documenter
    participant Docs as Documentation Site
    
    TS->>Build: TypeScript compilation
    Build->>Build: Generate .d.ts files
    Build->>Extractor: Run API Extractor
    Extractor->>Model: Generate .api.json
    Note over Model: API model describes types, functions, classes
    Model->>Documenter: Process API model
    Documenter->>Docs: Generate markdown documentation
    Note over Docs: API reference docs incorporated into documentation site
```

Sources: [docs/package.json:10-13]()

### Components and Tools

The API extraction process involves several key components:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| API Extractor | Analyzes TypeScript declarations and generates API model | Configured by api-extractor.json in each package |
| API Documenter | Generates markdown documentation from API model | Used to create reference documentation pages |
| Nuxt Documentation Site | Displays the generated documentation | Uses the sf-docs-base dependency for styling and layout |

Sources: [docs/package.json:10-13](), [docs/package.json:20-21](), [docs/package.json:27-28]()

### Extraction Command Execution

The API extraction process is initiated by running the `api-extract` script, which executes API Extractor for each core package:

```mermaid
flowchart LR
    API_Extract["api-extract script"]
    Middleware["middleware-ref script"]
    Multistore["multistore-ref script"]
    SDK["sdk-ref script"]
    
    API_Extract --> Middleware
    API_Extract --> Multistore
    API_Extract --> SDK
    
    Middleware --> MiddlewareJSON["middleware.api.json"]
    Multistore --> MultistoreJSON["multistore.api.json"]
    SDK --> SDKJSON["sdk.api.json"]
```

Sources: [docs/package.json:10-13]()

## Changelog Management

The documentation system automatically incorporates changelogs from each package into the documentation site, ensuring that users have access to up-to-date information about changes in each release.

### Changelog Integration Process

```mermaid
flowchart TD
    subgraph "Changelog Automation"
        Changes["Code Changes"]
        Changesets["Changesets"]
        Package_CL["Package CHANGELOG.md"]
        Copy_Scripts["Changelog Copy Scripts"]
        Docs_CL["Documentation Changelogs"]
    end
    
    Changes --> Changesets
    Changesets --> Package_CL
    Package_CL --> Copy_Scripts
    Copy_Scripts --> Docs_CL
```

Sources: [package.json:12-15](), [docs/package.json:14-17]()

### Changelog Location Mapping

The changelogs are copied from their source packages to specific locations in the documentation site:

| Source Package | Destination in Documentation |
|----------------|------------------------------|
| packages/middleware/CHANGELOG.md | content/3.middleware/4.reference/change-log.md |
| packages/multistore/CHANGELOG.md | content/3.middleware/4.reference/multistore/change-log.md |
| packages/sdk/CHANGELOG.md | content/4.sdk/5.reference/sdk-change-log.md |

Sources: [docs/package.json:14-17]()

## Documentation Build Pipeline

The documentation system is integrated into the project's build pipeline to ensure that documentation is always up-to-date with the codebase.

### Documentation Build Flow

```mermaid
flowchart TD
    subgraph "Build Process"
        Project_Build["Project Build"]
        Doc_Prepare["prepare:docs"]
        API_Extract["api-extract"]
        Add_CL["add-changelogs"]
        Doc_Build["Documentation Build"]
        Doc_Deploy["Documentation Deployment"]
    end
    
    Project_Build --> Doc_Prepare
    Doc_Prepare --> API_Extract
    Doc_Prepare --> Add_CL
    API_Extract --> Doc_Build
    Add_CL --> Doc_Build
    Doc_Build --> Doc_Deploy
```

Sources: [package.json:12-15](), [docs/package.json:6-9]()

### Integration with Version Control and CI/CD

The documentation generation is integrated with the repository's version control and CI/CD processes:

```mermaid
flowchart LR
    Changesets["Changesets:Version"]
    Install["Package Install"]
    Prepare_Docs["Prepare Docs"]
    Publish["Changesets:Publish"]
    Build["Project Build"]
    
    Changesets --> Install
    Install --> Prepare_Docs
    Prepare_Docs --> Publish
    Build --> Publish
```

Sources: [package.json:12-15]()

## Configuration Files

The API Extractor process is configured using specific configuration files for each package. These configuration files define how the API information should be extracted and documented.

### API Extractor Configuration

The API Extractor tool is configured per-package using `api-extractor.json` files. These files define:

- Which declarations should be included in the public API documentation
- The output format and location for the API model file
- The reporting level for various messages

The project uses a shared configuration package, `@vue-storefront/api-extractor-config`, which provides base configuration settings that can be extended by individual packages.

Sources: [package.json:22]()

## Usage Examples

### Generating Documentation Locally

To generate the API reference documentation locally:

1. Build the project: `yarn build`
2. Run the API extraction: `yarn prepare:docs`

This will extract API information from the TypeScript source code and generate reference documentation for the middleware, multistore, and SDK packages.

Sources: [package.json:12-15](), [docs/package.json:10-17]()

## Best Practices

When working with the Vue Storefront documentation system, follow these best practices:

1. **JSDoc Comments**: Use comprehensive JSDoc comments in your TypeScript code to ensure that API documentation is informative and complete.

2. **Changesets**: When making changes that should be documented in changelogs, create a changeset using the Changesets CLI.

3. **API Surface**: Be mindful of which APIs are exposed publicly, as these will appear in the generated documentation.

4. **Documentation Testing**: After generating documentation, review it to ensure that all APIs are correctly documented and that the information is clear and accurate.

## Troubleshooting

Common issues with the documentation system and their solutions:

| Issue | Solution |
|-------|----------|
| Missing API documentation | Ensure that the TypeScript source files have proper JSDoc comments and that the APIs are properly exported |
| Failed API extraction | Check that the project has been built correctly before running API extraction |
| Outdated changelogs | Run the `changesets:version` script to update changelogs before generating documentation |
| API extraction warnings | Review the warnings to determine if they indicate actual issues with the API design or documentation |

Sources: [package.json:12-15](), [docs/package.json:10-17]()

---

