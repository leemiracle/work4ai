<!-- source: DeepWiki mcp.deepwiki.com · repo oramasearch/orama · page 7 Developer Guide · fetched 2026-11-19 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [packages/orama/package.json](packages/orama/package.json)
- [packages/plugin-astro/package.json](packages/plugin-astro/package.json)
- [packages/plugin-data-persistence/package.json](packages/plugin-data-persistence/package.json)
- [packages/plugin-docusaurus/package.json](packages/plugin-docusaurus/package.json)
- [packages/plugin-match-highlight/package.json](packages/plugin-match-highlight/package.json)
- [packages/plugin-nextra/package.json](packages/plugin-nextra/package.json)
- [packages/plugin-parsedoc/package.json](packages/plugin-parsedoc/package.json)
- [packages/stemmers/package.json](packages/stemmers/package.json)
- [packages/stopwords/package.json](packages/stopwords/package.json)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)

</details>



## Purpose and Scope

This Developer Guide serves as a comprehensive resource for developers who want to work with, extend, or contribute to the Orama search engine. It covers essential information about setting up your development environment, understanding the codebase structure, and following best practices when contributing to the project. For specific details about the Orama documentation system itself, see [Documentation System](#7.1).

## Development Environment Setup

### Prerequisites

To work with the Orama codebase, you'll need the following installed on your system:

- Node.js (version 16 or higher)
- pnpm (preferred package manager)
- Git

### Getting Started

1. Clone the repository:
   ```bash
   git clone https://github.com/oramasearch/orama.git
   cd orama
   ```

2. Install dependencies:
   ```bash
   pnpm install
   ```

3. Build all packages:
   ```bash
   pnpm build
   ```

Sources: `.gitignore:1-18`

## Repository Structure

Orama is organized as a monorepo using pnpm workspaces. Understanding this structure is essential for effective development.

```mermaid
graph TD
    subgraph "Repository Structure"
        Root["Root Directory"]
        Packages["packages/*"]
        Tests["tests"]
        Docs["docs"]
        Scripts["scripts"]
    end

    subgraph "Package Categories"
        Core["@orama/orama<br>Core Engine"]
        Plugins["Plugin Packages<br>@orama/plugin-*"]
        Stemmers["@orama/stemmers"]
        Stopwords["@orama/stopwords"]
        Cloud["@oramacloud/*<br>Cloud Packages"]
        UI["UI Components<br>@orama/react-components"]
    end

    Root --> Packages
    Root --> Tests
    Root --> Docs
    Root --> Scripts

    Packages --> Core
    Packages --> Plugins
    Packages --> Stemmers
    Packages --> Stopwords
    Packages --> Cloud
    Packages --> UI
```

Sources: `.gitignore:1-18`

### Key Directories

| Directory | Purpose |
|-----------|---------|
| `packages/orama` | Core search engine implementation |
| `packages/plugin-*` | Various plugins extending Orama's functionality |
| `packages/stemmers` | Language-specific stemmers for text processing |
| `packages/stopwords` | Stop word collections for different languages |
| `docs` | Documentation website source |
| `tests` | Test suites for core functionality and integration tests |
| `scripts` | Utility scripts for building, testing, and other operations |

## Development Workflow

### Building the Project

Orama uses Turbo for efficient builds and task running. Common build commands include:

```bash
# Build all packages
pnpm build

# Build a specific package
pnpm --filter @orama/orama build

# Development mode with watching
pnpm dev
```

Sources: `.gitignore:13`

### Testing

The codebase employs comprehensive testing to ensure quality:

```bash
# Run all tests
pnpm test

# Run tests for a specific package
pnpm --filter @orama/orama test

# Run tests with coverage
pnpm test:coverage
```

Test coverage reports can be found in the `coverage/` directory after running the coverage command.

Sources: `.gitignore:3`

## Code Quality Tools

### ESLint for Code Linting

Orama uses ESLint to enforce code quality and consistency. The linting configuration ignores specific file types and directories as shown in the `.eslintignore` file.

```bash
# Run linting across all packages
pnpm lint

# Fix automatically fixable issues
pnpm lint:fix
```

Sources: `.eslintignore:1-23`

### Continuous Integration

Orama employs GitHub Actions for continuous integration, running tests and linting on pull requests to ensure code quality before merging.

## Contributing to Orama

### Contribution Process

The recommended workflow for contributions is:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests and linting
5. Submit a pull request

## Architecture Overview for Developers

Understanding Orama's architecture is crucial for effective development. The following diagram illustrates the main components of the system from a developer's perspective:

```mermaid
flowchart TD
    subgraph "Developer Interaction Points"
        SchemaAPI["create()<br>Schema Definition"]
        DocOps["insert()<br>update()<br>remove()"]
        SearchAPI["search()<br>searchByVector()<br>hybridSearch()"]
        PluginAPI["registerPlugin()<br>beforeInsert()<br>afterSearch()"]
    end

    subgraph "Core Implementation"
        IndexSystem["Index System"]
        DocumentStore["DocumentStore"]
        Tokenizer["TokenizerManager"]
        Sorter["SorterManager"]
        PluginManager["PluginManager"]
    end

    subgraph "Data Structures"
        RadixTree["RadixTree"]
        AVLTree["AVLTree"]
        VectorIndex["VectorIndex"]
        FlatTree["FlatTree"]
    end

    SchemaAPI --> IndexSystem
    DocOps --> DocumentStore
    DocOps --> IndexSystem
    SearchAPI --> IndexSystem
    SearchAPI --> DocumentStore
    SearchAPI --> Sorter
    PluginAPI --> PluginManager

    IndexSystem --> RadixTree
    IndexSystem --> AVLTree
    IndexSystem --> VectorIndex
    IndexSystem --> FlatTree
    
    PluginManager -.-> SchemaAPI
    PluginManager -.-> DocOps
    PluginManager -.-> SearchAPI
```

Sources: Architecture diagrams from prompt

### Plugin Development Workflow

When developing plugins for Orama, it's important to understand the plugin lifecycle and hook system:

```mermaid
sequenceDiagram
    participant Developer
    participant PluginManager
    participant OramaInstance
    participant CoreComponents

    Developer->>PluginManager: registerPlugin(myPlugin)
    PluginManager->>OramaInstance: Attach plugin hooks
    
    Note over OramaInstance,CoreComponents: During document operations
    OramaInstance->>PluginManager: beforeInsert(doc)
    PluginManager->>Developer: plugin.beforeInsert(doc)
    Developer-->>PluginManager: Modified document
    PluginManager-->>OramaInstance: Return modified document
    OramaInstance->>CoreComponents: Process document
    OramaInstance->>PluginManager: afterInsert(doc, id)
    PluginManager->>Developer: plugin.afterInsert(doc, id)
    
    Note over OramaInstance,CoreComponents: During search operations
    OramaInstance->>PluginManager: beforeSearch(params)
    PluginManager->>Developer: plugin.beforeSearch(params)
    Developer-->>PluginManager: Modified search params
    PluginManager-->>OramaInstance: Return modified params
    OramaInstance->>CoreComponents: Execute search
    OramaInstance->>PluginManager: afterSearch(results)
    PluginManager->>Developer: plugin.afterSearch(results)
    Developer-->>PluginManager: Modified results
    PluginManager-->>OramaInstance: Return modified results
```

Sources: Architecture diagrams from prompt

## Performance Considerations

### Benchmarking

Orama provides benchmarking tools to test performance:

```bash
pnpm benchmark
```

The benchmark results are stored in the `benchmark/` directory.

Sources: `.gitignore:18`

### Memory Usage Optimization

When working with large datasets, consider the following optimization techniques:

1. Use appropriate schema types for your data
2. Configure tokenization and stemming options for your specific use case
3. For large indexes, use the data persistence plugin to save and load indexes efficiently

## Debugging Tips

### Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| High memory consumption | Review schema structure, consider chunking large documents |
| Slow indexing | Use batch inserts instead of individual inserts |
| Unexpected search results | Check tokenizer and stemmer configuration |
| Plugin not working | Verify hook registration and plugin ordering |

### Development Tools

For debugging, you can use:

- Node.js inspector
- Chrome DevTools for Node.js
- The `.dev` directory (which is gitignored) for temporary development files

Sources: `.gitignore:11`

## Documentation Development

When adding new features, it's important to update the documentation accordingly. The Orama documentation is built using Docusaurus, and the source files are located in the `docs` directory.

To run the documentation site locally:

```bash
cd docs
pnpm start
```

Sources: `.gitignore:1`, `.gitignore:9`

## Distribution and Packaging

Orama packages are distributed through npm. When preparing a package for distribution:

1. Ensure all tests pass
2. Update the package version according to semantic versioning
3. Build the package with `pnpm build`
4. The compiled output will be available in the `dist/` or `lib/` directories

Sources: `.gitignore:4-5`

## Conclusion

This Developer Guide provides the essential information you need to contribute to or extend Orama effectively. As the project evolves, refer to the official documentation and this guide for the most up-to-date information.

For further details on specific components of the system, refer to the other wiki pages, especially the [Core Search Engine](#2) and [Plugin System](#3) pages.

---

