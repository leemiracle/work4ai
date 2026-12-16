<!-- source: DeepWiki mcp.deepwiki.com · repo PBug90/w3gjs · page 7 Development and Contribution · fetched 2026-11-16 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/testandbuild.yml](.github/workflows/testandbuild.yml)
- [.github/workflows/typedoc.yml](.github/workflows/typedoc.yml)
- [.gitignore](.gitignore)
- [.prettierignore](.prettierignore)
- [eslint.config.mjs](eslint.config.mjs)
- [package-lock.json](package-lock.json)
- [tsconfig.json](tsconfig.json)

</details>



This document provides a comprehensive guide for developers who want to contribute to the w3gjs project. It covers the development environment setup, workflow processes, code standards, and CI/CD pipeline configuration. For information about the system architecture and parser components, see [System Architecture](#2).

## Development Environment Setup

### Prerequisites

To contribute to w3gjs, you need the following prerequisites:

- Node.js >= 18.x
- npm (usually comes with Node.js)
- Git

### Getting Started

1. Clone the repository:
   ```bash
   git clone https://github.com/PBug90/w3gjs.git
   cd w3gjs
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Run tests to verify your setup:
   ```bash
   npm test
   ```

Sources: [package-lock.json:30-32](), [.github/workflows/testandbuild.yml:7-9]()

## Development Workflow

### Standard Development Process

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Create Feature Branch"]
    C --> D["Make Code Changes"]
    D --> E["Run Linting"]
    E --> F["Run Tests"]
    F --> G{"Tests Pass?"}
    G -->|"No"| D
    G -->|"Yes"| H["Build Project"]
    H --> I["Create Pull Request"]
    I --> J["CI Pipeline Runs"]
    J --> K["Code Review"]
    K --> L["Merge to Master"]
```

### Development Commands

| Command | Description |
|---------|-------------|
| `npm run lint` | Run ESLint to check code quality |
| `npm test` | Run Jest tests |
| `npm run test:coverage` | Run tests with coverage report |
| `npm run build` | Build the project for distribution |

Sources: [.github/workflows/testandbuild.yml:15-22](), [.github/workflows/publish.yml:15-18]()

## Project Structure

The project follows a structured organization pattern for TypeScript projects:

```mermaid
graph TD
    subgraph "Project Structure"
        Root["Root Directory"] --- SrcDir["src/"]
        Root --- TestDir["test/"]
        Root --- DistDir["dist/"]
        Root --- ConfigFiles["Configuration Files"]
        
        SrcDir --- ParsersDir["Parser Components"]
        SrcDir --- ModelsDir["Data Models"]
        SrcDir --- UtilsDir["Utilities"]
        
        TestDir --- UnitTests["Unit Tests"]
        TestDir --- Fixtures["Test Fixtures"]
        
        DistDir --- LibDir["dist/lib/"]
        DistDir --- TypesDir["dist/types/"]
        
        ConfigFiles --- TSConfig["tsconfig.json"]
        ConfigFiles --- ESLintConfig["eslint.config.mjs"]
        ConfigFiles --- PackageJSON["package.json"]
    end
```

### Key Directories

- `src/`: Source TypeScript files
- `test/`: Unit tests and test fixtures
- `dist/`: Compiled output (generated during build)
  - `dist/lib/`: JavaScript output files
  - `dist/types/`: TypeScript declaration files

Sources: [tsconfig.json:14-15](), [tsconfig.json:22](), [.gitignore:1-12]()

## Code Standards and Formatting

### TypeScript Configuration

The project uses TypeScript with the following key configurations:

- Module resolution: node16
- Target: ES2022
- Strict type checking enabled
- Declaration files generation
- Source maps for debugging

### Linting and Formatting

Code quality is maintained through ESLint and Prettier:

- ESLint enforces TypeScript best practices
- Prettier ensures consistent code formatting
- Console logging is restricted (`console.log` is not allowed)
- Unused variables are flagged as errors

```mermaid
graph LR
    subgraph "Code Quality Tools"
        Dev["Developer"] -- "Writes Code" --> Code["TypeScript Code"]
        Code -- "Validated By" --> ESLint["ESLint"]
        Code -- "Formatted By" --> Prettier["Prettier"]
        ESLint -- "Rules In" --> ESLintConfig["eslint.config.mjs"]
        Prettier -- "Config In" --> PrettierConfig["package.json"]
        
        ESLint --> TSRules["TypeScript Rules"]
        ESLint --> StyleRules["Style Rules"]
        
        TSRules -- "Enforces" --> TypeSafety["Type Safety"]
        StyleRules -- "Enforces" --> CodeStyle["Code Consistency"]
    end
```

Sources: [tsconfig.json:2-20](), [eslint.config.mjs:18-57](), [.prettierignore:1-4]()

## CI/CD Pipeline

The project uses GitHub Actions for continuous integration and deployment, running on every push and pull request.

### Test and Build Workflow

```mermaid
flowchart TD
    subgraph "Test and Build Workflow"
        Push["Code Push/PR"] --> Checkout["Checkout Code"]
        Checkout --> Setup["Setup Node.js Environment"]
        Setup --> Install["Install Dependencies"]
        Install --> Lint["Run Linting"]
        Lint --> Test["Run Tests with Coverage"]
        Test --> Build["Build Project"]
    end
```

The test and build workflow:
- Runs on multiple Node.js versions (18.x, 19.x, 20.x, 21.x, 22.x)
- Ensures code quality through linting
- Verifies test coverage
- Confirms the project builds successfully

### Publishing Workflow

```mermaid
flowchart TD
    subgraph "Publishing Workflow"
        PushMaster["Push to Master"] --> Checkout["Checkout Code"]
        Checkout --> Setup["Setup Node.js"]
        Setup --> Install["Install Dependencies"]
        Install --> Lint["Run Linting"]
        Lint --> Test["Run Tests"]
        Test --> Build["Build Project"]
        Build --> Publish["Publish to npm"]
    end
```

The publishing workflow:
- Triggers automatically on pushes to the master branch
- Publishes the package to npm after successful tests and build
- Requires an NPM token stored in GitHub secrets

### Documentation Generation

```mermaid
flowchart TD
    subgraph "Documentation Workflow"
        PushMaster["Push to Master"] --> Checkout["Checkout Code"]
        Checkout --> Setup["Setup Node.js"]
        Setup --> InstallTypedoc["Install TypeDoc"]
        InstallTypedoc --> Install["Install Dependencies"]
        Install --> Generate["Generate Documentation"]
        Generate --> Deploy["Deploy to GitHub Pages"]
    end
```

The documentation workflow:
- Generates API documentation using TypeDoc
- Publishes documentation to GitHub Pages
- Makes documentation available at the project's GitHub Pages URL

Sources: [.github/workflows/testandbuild.yml:1-25](), [.github/workflows/publish.yml:1-22](), [.github/workflows/typedoc.yml:1-22]()

## Contributing Guidelines

### Pull Request Process

1. Fork the repository and create a feature branch
2. Make your changes with appropriate tests
3. Ensure all tests pass and linting is clean
4. Submit a pull request with a clear description of changes
5. Address any feedback from code reviews

### Code Requirements

- All new code must have associated tests
- Maintain or improve test coverage
- Follow the established coding style
- Update documentation for new features or changes
- Ensure compatibility with all supported Node.js versions

### Common Development Tasks

| Task | Description | Command |
|------|-------------|---------|
| Adding a new parser component | Create a new parser for a specific replay data type | Add file to `src/` and corresponding test in `test/` |
| Modifying an existing parser | Update parsing logic for existing components | Update parser implementation and corresponding tests |
| Updating game data mappings | Add or modify game entity mappings | Update mapping files and add tests for new entities |
| Fixing bugs | Address reported issues | Add regression test and fix the issue |

## Debugging and Testing

### Running Specific Tests

```bash
npm test -- -t "test name pattern"
```

### Debugging

- Use source maps for debugging
- Add breakpoints in your IDE
- Examine test fixtures for example replay data

### Test Coverage

The project aims to maintain high test coverage, which is verified in the CI pipeline. Coverage reports are generated with:

```bash
npm run test:coverage
```

Sources: [.github/workflows/testandbuild.yml:17]()

## Project Configuration Details

### TypeScript Configuration

The TypeScript configuration in `tsconfig.json` specifies:

- ES2022 as the target runtime
- Node.js module system
- Strict type checking
- Declaration file generation
- Source map generation for debugging

### ESLint Rules

Key ESLint rules include:

- No console logs (except warnings and errors)
- No unused variables
- TypeScript best practices
- Code formatting via Prettier integration

### Dependencies

The project has minimal runtime dependencies:
- `protobufjs`: Used for protocol buffer parsing

Development dependencies include:
- TypeScript toolchain
- Jest testing framework
- ESLint and Prettier for code quality
- CI/CD tooling

Sources: [tsconfig.json:2-20](), [eslint.config.mjs:42-54](), [package-lock.json:11-32]()

## Version Management

The project follows semantic versioning:
- Major version: Breaking changes
- Minor version: New features, no breaking changes
- Patch version: Bug fixes, no new features or breaking changes

When contributing, consider which type of version change your contribution will require.

## Community Resources

- GitHub Issues: For bug reports and feature requests
- Pull Requests: For code contributions
- Documentation: Generated API docs on GitHub Pages

By following these guidelines, you can effectively contribute to the w3gjs project while maintaining its quality and consistency.

---

