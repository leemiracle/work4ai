<!-- source: DeepWiki mcp.deepwiki.com · repo ai/nanoid · page 4 Development and Contribution · fetched 2026-11-19 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer.json](.devcontainer.json)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This page provides guidelines for developers who want to contribute to the `nanoid` library. It covers the development environment setup, testing approaches, project structure, and contribution workflow.

Nanoid maintains a strict focus on minimal bundle size and 100% test coverage. For API details and implementation specifics, refer to [API Reference](#2) and [Implementation Details](#3).

## Setting Up the Development Environment

To start developing with nanoid, you'll need to set up your local environment. The project uses `pnpm` for dependency management and requires a modern Node.js environment.

### Prerequisites

- **Node.js**: Versions `^22`, `^24`, or `>=26` are supported [package.json:109-111]().
- **pnpm**: The project uses `pnpm-lock.yaml` for deterministic builds [pnpm-lock.yaml:1]().

### Development Commands

| Command | Description |
|---------|-------------|
| `pnpm test` | Runs all test suites (lint, versions, size, coverage) [package.json:51](). |
| `pnpm test:lint` | Runs `oxlint` for fast static analysis [package.json:47](). |
| `pnpm test:coverage` | Runs `better-node-test` with a 100% coverage requirement [package.json:46](). |
| `pnpm test:size` | Validates bundle size against limits using `size-limit` [package.json:48](). |
| `pnpm test:versions` | Ensures version consistency across files [package.json:49](). |
| `pnpm start` | Launches a Vite-powered demo for browser testing [package.json:45](). |

Sources: [package.json:43-52](), [package.json:109-111]()

## Project Structure

Nanoid uses a flat structure for core modules to facilitate easy imports and tree-shaking.

### System Mapping: Code Entities to Files

```mermaid
graph TD
    subgraph "Entry Points"
        main["index.js<br>(Node.js Secure)"]
        browser["index.browser.js<br>(Browser/RN Secure)"]
        nonSecure["non-secure/index.js<br>(Non-secure variant)"]
    end
    
    subgraph "Tooling & CLI"
        cli["bin/nanoid.js<br>(CLI entry)"]
        checkVer["test/check-versions.js<br>(Pre-commit check)"]
    end

    subgraph "Definitions"
        dts["index.d.ts<br>(Core Types)"]
        nsDts["non-secure/index.d.ts<br>(Non-secure Types)"]
    end

    main --> cli
    browser -.-> main
```

Sources: [package.json:20-42]()

## Testing and Benchmarks

The project follows a "zero-regression" policy regarding performance and size.

### Testing Strategy
Nanoid uses `better-node-test` (bnt) for unit testing [package.json:29-31](). A key requirement for any contribution is maintaining **100% code coverage**, excluding the test files themselves [package.json:46]().

For detailed information on the testing suites and how to interpret benchmark results, see **[Testing and Benchmarks](#4.1)**.

### Size Constraints
Every PR is checked against strict size limits to prevent bloat. For example, the core `nanoid` export is limited to **118 bytes** [package.json:84]().

| Export | Path | Limit |
|--------|------|-------|
| `nanoid` | `index.js` | 118 B |
| `customAlphabet` | `index.js` | 207 B |
| `non-secure nanoid` | `non-secure/index.js` | 93 B |

Sources: [package.json:80-108](), [package.json:46]()

## Release Process

The release workflow is highly automated, ensuring that versions are consistent across the npm package and the JSR registry.

### Contribution Workflow

```mermaid
flowchart TD
    subgraph "Local Development"
        dev["Modify Code"]
        lint["pnpm test:lint"]
        unit["pnpm test:coverage"]
        size["pnpm test:size"]
    end

    subgraph "Pre-Commit Hooks"
        hook["check-versions.js"]
    end

    subgraph "CI/CD Pipeline"
        gh["GitHub Actions"]
        npm["Publish to npm"]
        jsr["Publish to JSR"]
    end

    dev --> lint --> unit --> size
    size --> hook
    hook --> |"git commit"| gh
    gh --> npm
    gh --> jsr
```

### Version Consistency
A pre-commit hook runs `test/check-versions.js` to ensure that the version in `package.json` matches other metadata files [package.json:77-79]().

For details on how the CI/CD pipeline handles npm provenance and JSR publishing, see **[Release Process](#4.2)**.

Sources: [package.json:77-79](), [package.json:49](), [package.json:3-3]()

## Tooling Configuration

- **Linting**: The project uses `oxlint` for high-performance linting [package.json:63]().
- **Formatting**: Configuration is inherited from `@logux/oxc-configs` [package.json:54]().
- **Environment**: A `.devcontainer.json` is provided for a standardized VS Code development environment [ .devcontainer.json:1-3]().
- **Git Hooks**: Managed via `simple-git-hooks` [package.json:67]().

Sources: [package.json:53-76](), [.devcontainer.json:1-3]()

---

