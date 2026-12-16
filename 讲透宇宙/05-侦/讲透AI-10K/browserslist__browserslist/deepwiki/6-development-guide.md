<!-- source: DeepWiki mcp.deepwiki.com · repo browserslist/browserslist · page 6 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [.npmignore](.npmignore)
- [LICENSE](LICENSE)
- [eslint.config.mjs](eslint.config.mjs)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This guide provides information for developers who want to contribute to the Browserslist project. It covers the development environment setup, coding standards, testing procedures, and release process. For information about using Browserslist in your projects, see [API Reference](#5) or [CLI Commands and Options](#4.1).

## Development Environment Setup

### Prerequisites

To contribute to Browserslist, you need:

- Node.js (multiple versions are tested, from Node.js 8 to the latest)
- pnpm (preferred package manager for the project)
- Git

### Repository Setup

1. Fork the Browserslist repository on GitHub
2. Clone your fork locally
3. Install dependencies:

```bash
pnpm install
```

Sources: [.github/workflows/test.yml:25-26]()

## Code Structure

Browserslist follows a simple and modular architecture to maintain compatibility with older Node.js versions.

```mermaid
flowchart TD
    A["browserslist()"] --> B["Query Processing"]
    A --> C["Configuration"]
    A --> D["Browser Data"]
    
    B --> B1["Query Parser"]
    B --> B2["Version Mapping"]
    
    C --> C1[".browserslistrc"]
    C --> C2["package.json"]
    C --> C3["BROWSERSLIST Env Var"]
    
    D --> D1["caniuse-lite"]
    D --> D2["node-releases"]
    D --> D3["electron-to-chromium"]
```

Sources: [browserslist.js](), [node.js]()

### Project Structure

```mermaid
flowchart LR
    A["browserslist.js"] -->|"Core API"| B["Main Export"]
    C["node.js"] -->|"Node.js Environment"| B
    D["cli.js"] -->|"Command Line Interface"| B
    E["error.js"] -->|"Error Handling"| B
    F["parse.js"] -->|"Query Parsing"| A
```

Sources: [browserslist.js](), [node.js](), [cli.js](), [error.js](), [parse.js]()

## Coding Standards

Browserslist maintains compatibility with older Node.js versions (back to Node.js 8), which influences coding style and standards.

### JavaScript Compatibility

The project avoids modern JavaScript features to ensure compatibility with older environments:

- ES5 syntax is enforced via ESLint
- No ES modules (except in test files)
- No arrow functions in production code
- No destructuring, template literals, etc.

### ESLint Configuration

Browserslist uses a custom ESLint configuration that enforces ES5 compatibility:

```mermaid
flowchart TD
    A["eslint.config.mjs"] --> B["@logux/eslint-config"]
    A --> C["eslint-plugin-es5"]
    
    B -->|"Base Rules"| D["Modern JavaScript Standards"]
    C -->|"ES5 Restrictions"| E["ES5 Compatibility"]
    
    F["Production Code"] -->|"Follows"| E
    G["Test Code"] -->|"Can Use"| D
```

Sources: [eslint.config.mjs:1-18]()

Key ESLint rules:
- ES5 compatibility for production code
- Modern JavaScript allowed in tests
- Relaxed rules for CLI (supports Node.js 12.5.0+)

Sources: [eslint.config.mjs:20-31](), [eslint.config.mjs:33-44](), [eslint.config.mjs:46-59]()

## Testing

Browserslist uses a comprehensive testing approach to ensure compatibility across multiple Node.js versions.

### Running Tests

```bash
# Run all tests
pnpm test

# Run only unit tests
pnpm unit
```

### Test Suite Structure

```mermaid
flowchart TD
    A["Test Suite"] --> B["Unit Tests"]
    A --> C["Integration Tests"]
    
    B --> B1["Browser Selection Tests"]
    B --> B2["Configuration Tests"]
    B --> B3["Query Parsing Tests"]
    
    C --> C1["CLI Tests"]
    C --> C2["Node.js API Tests"]
    
    D["uvu"] -->|"Test Runner"| A
    E["nanospy"] -->|"Test Mocks"| A
```

Sources: [.github/workflows/test.yml:28](), [.github/workflows/test.yml:53]()

### CI/CD Pipeline

Browserslist tests against multiple Node.js versions to ensure compatibility:

```mermaid
flowchart TD
    A["GitHub Actions"] --> B["Node.js Latest (23)"]
    A --> C["Node.js Recent Versions"]
    A --> D["Node.js Legacy Versions"]
    
    C --> C1["Node.js 22"]
    C --> C2["Node.js 20"]
    C --> C3["Node.js 18"]
    
    D --> D1["Node.js 16"]
    D --> D2["Node.js 14"]
    D --> D3["Node.js 12"]
    D --> D4["Node.js 10"]
    D --> D5["Node.js 8"]
    
    B -->|"Full Test Suite"| E["pnpm test"]
    C -->|"Quick Tests"| F["pnpm unit"]
    D -->|"Quick Tests"| F
```

Sources: [.github/workflows/test.yml:10-28](), [.github/workflows/test.yml:29-53](), [.github/workflows/test.yml:54-81]()

The CI testing matrix ensures Browserslist works across:
- Latest Node.js with full test suite
- Recent Node.js versions (18, 20, 22) with unit tests
- Legacy Node.js versions (8, 10, 12, 14, 16) with unit tests

## Code Coverage

The project uses `c8` for code coverage reports:

```bash
pnpm test
```

Coverage reports are saved to the `coverage/` directory, which is excluded from Git and npm.

Sources: [.gitignore:3-4](), [.npmignore:2](), [pnpm-lock.yaml:473-482]()

## Release Process

Browserslist follows a structured release process with automated GitHub releases.

### Versioning

The project follows Semantic Versioning:
- MAJOR version for incompatible API changes
- MINOR version for new features in a backward-compatible manner
- PATCH version for backward-compatible bug fixes

### Release Workflow

```mermaid
flowchart TD
    A["Update CHANGELOG.md"] --> B["Bump Version in package.json"]
    B --> C["Commit Changes"]
    C --> D["Create Git Tag"]
    D --> E["Push Tag to GitHub"]
    E --> F["GitHub Actions"]
    
    F --> G["Extract Changelog"]
    G --> H["Create GitHub Release"]
```

Sources: [.github/workflows/release.yml:1-44]()

The release process is automated through GitHub Actions:
1. Create and push a tag to trigger the release workflow
2. The workflow extracts the relevant section from `CHANGELOG.md`
3. A GitHub release is created with the extracted notes

The release content is extracted from the `CHANGELOG.md` file, matching the section that corresponds to the tag name.

Sources: [.github/workflows/release.yml:16-36](), [.github/workflows/release.yml:37-44]()

## Package Publishing

When publishing to npm, certain files are excluded using `.npmignore`:

| Excluded Directories/Files | Reason |
|---------------------------|--------|
| test/                     | Test files not needed in production |
| coverage/                 | Coverage reports |
| img/                      | Documentation images |
| tsconfig.json             | TypeScript configuration |
| grammar.w3c-ebnf          | Grammar definition file |

Sources: [.npmignore:1-7]()

## Size Limits

Browserslist uses `size-limit` to ensure the package remains small:

```bash
pnpm size-limit
```

This helps maintain performance and minimizes the impact on projects that depend on Browserslist.

Sources: [pnpm-lock.yaml:30-32](), [pnpm-lock.yaml:54-56]()

## License

Browserslist is licensed under the MIT License, which allows for maximum flexibility for contributors and users.

```
The MIT License (MIT)

Copyright 2014 Andrey Sitnik <andrey@sitnik.ru> and other contributors
```

For the complete license text, see the [LICENSE](LICENSE) file.

Sources: [LICENSE:1-21]()

## Contribution Guidelines

When contributing to Browserslist:

1. Follow the established coding standards (ES5 compatibility)
2. Add tests for new features or bug fixes
3. Update documentation as needed
4. Keep changes focused and minimal
5. Update the CHANGELOG.md for significant changes

For larger changes, open an issue first to discuss the proposed changes with maintainers.

---

