<!-- source: DeepWiki mcp.deepwiki.com · repo electron/asar · page 6 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [tsconfig.json](tsconfig.json)
- [yarn.lock](yarn.lock)

</details>



This guide provides detailed instructions for developers who want to contribute to the @electron/asar library. It covers setting up your development environment, building from source, running tests, and understanding the contribution workflow. For specific details about the development environment setup, see [Development Environment](#6.1), for testing details see [Testing Framework](#6.2), and for CI/CD information see [CI/CD Pipeline](#6.3).

## Getting Started

The ASAR project is a TypeScript-based library that helps create, extract, and manipulate ASAR archive files for Electron applications. To contribute effectively, you'll need to set up a proper development environment.

### Prerequisites

- Node.js >= 10.12.0
- Yarn package manager
- Git

Sources: [package.json:14-16]()

## Development Environment Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/electron/asar.git
   cd asar
   ```

2. Install dependencies:
   ```bash
   yarn install
   ```

3. Build the project:
   ```bash
   yarn build
   ```

### Project Structure

```mermaid
graph TD
    subgraph "Project Structure"
        S["Source Code"] --> SRC["src/"]
        S --> LIB["lib/"]
        S --> BIN["bin/"]
        
        SRC --> TS["TypeScript Files<br/>.ts"]
        LIB --> JS["Compiled JavaScript<br/>.js"]
        BIN --> ENTRY["Entry Point<br/>asar.js"]
        
        TEST["test/"] --> TEST_FILES["Test Files<br/>.js"]
    end
```

Sources: [package.json:5-13](), [tsconfig.json:1-28]()

## Building the Project

The ASAR project uses TypeScript, which is compiled to JavaScript. The build process is handled by the TypeScript compiler with the configuration defined in `tsconfig.json`.

### Build Commands

- `yarn build`: Builds the project using TypeScript
- `yarn prepare`: Also builds the project (runs during npm install)

### TypeScript Configuration

The TypeScript configuration is set up with the following key settings:

| Setting | Value | Purpose |
|---------|-------|---------|
| Module | CommonJS | For Node.js compatibility |
| Target | ES2017 | JavaScript version to compile to |
| Output Directory | lib/ | Destination for compiled files |
| Source Maps | Enabled | For debugging |
| Declaration | Enabled | Generates TypeScript definition files |
| Strict Mode | Enabled | For type safety |

Sources: [tsconfig.json:2-23](), [package.json:29-39]()

## Code Structure and Dependencies

### Core Dependencies

ASAR relies on several key libraries to function properly:

| Dependency | Version | Purpose |
|------------|---------|---------|
| commander | ^5.0.0 | Command-line interface parsing |
| glob | ^7.1.6 | File pattern matching |
| minimatch | ^3.0.4 | Matching file paths against patterns |

### Development Dependencies

These libraries help with development, testing, and building:

| Dev Dependency | Purpose |
|----------------|---------|
| typescript | Compiles TypeScript to JavaScript |
| mocha | Test framework |
| electron-mocha | Electron-specific test runner |
| chai | Assertion library for tests |
| prettier | Code formatting |

Sources: [package.json:41-58]()

## Source Code Architecture

The ASAR codebase is organized into several core components that work together to provide the archive functionality:

```mermaid
graph TD
    subgraph "Source Code Architecture"
        CLI["Command Line Interface<br/>bin/asar.js"] --> API["API Layer<br/>lib/asar.js"]
        API --> Core["Core Implementation<br/>src/asar.ts"]
        
        Core --> FS["Filesystem<br/>src/filesystem.ts"]
        Core --> CR["Crawler<br/>src/crawlfs.ts"]
        Core --> DISK["Disk Operations<br/>src/disk.ts"]
        Core --> INT["Integrity<br/>src/integrity.ts"]
        
        FS --> WFS["Wrapped FS<br/>src/wrapped-fs.ts"]
        CR --> WFS
        DISK --> WFS
    end
```

Sources: [package.json:5-8]()

## Testing

ASAR uses a comprehensive testing approach with both Mocha for standard tests and Electron-Mocha for Electron-specific tests.

### Running Tests

- `yarn test`: Runs linting and all tests
- `yarn mocha`: Runs just the tests
- `yarn mocha:watch`: Runs tests in watch mode for development
- `yarn mocha:update`: Updates test snapshots

### Test Structure

Tests in the ASAR project verify both the programmatic API and the command-line interface:

```mermaid
flowchart TD
    subgraph "Testing Framework"
        TestRunner["Test Runner<br/>Mocha/Electron-Mocha"]
        
        subgraph "API Tests"
            API_Create["Create Archive Tests"]
            API_Extract["Extract Tests"]
            API_List["List Tests"]
            API_Integrity["Integrity Tests"]
        end
        
        subgraph "CLI Tests"
            CLI_Pack["pack Command Tests"]
            CLI_Extract["extract Command Tests"]
            CLI_ExtractFile["extract-file Command Tests"]
            CLI_List["list Command Tests"]
        end
        
        TestRunner --> API_Tests["API Tests"]
        TestRunner --> CLI_Tests["CLI Tests"]
        
        API_Tests --> API_Create
        API_Tests --> API_Extract
        API_Tests --> API_List
        API_Tests --> API_Integrity
        
        CLI_Tests --> CLI_Pack
        CLI_Tests --> CLI_Extract
        CLI_Tests --> CLI_ExtractFile
        CLI_Tests --> CLI_List
    end
```

Sources: [package.json:31-34]()

## Contribution Workflow

When contributing to the ASAR project, follow these steps to ensure a smooth process:

### 1. Code Style and Formatting

The project uses Prettier for code formatting:

- `yarn prettier:check`: Checks code formatting
- `yarn prettier:write`: Automatically fixes formatting issues

### 2. Development Cycle

```mermaid
flowchart LR
    subgraph "Development Cycle"
        A["Fork Repository"] --> B["Create Branch"]
        B --> C["Make Changes"]
        C --> D["Run Tests"]
        D --> E["Format Code"]
        E --> F["Submit PR"]
        F --> G["Code Review"]
        G --> H["Merge"]
    end
```

Sources: [package.json:35-38]()

## CI/CD Pipeline

The ASAR project uses GitHub Actions for continuous integration and deployment.

### Test Workflow

Tests run automatically on:
- Pull requests
- Pushes to the main branch
- Weekly scheduled runs

The test matrix includes multiple Node.js versions and operating systems to ensure cross-platform compatibility.

### Release Workflow

When changes are merged to the main branch, the release workflow:
1. Runs all tests
2. Updates the version number
3. Publishes the package to npm

```mermaid
flowchart TD
    subgraph "CI/CD Pipeline"
        PR["Pull Request"] --> Tests["Run Tests"]
        Push["Push to main"] --> Tests
        Schedule["Weekly Schedule"] --> Tests
        
        Tests --> Success["Tests Pass"]
        Success --> Release["Release Workflow"]
        
        Release --> Publish["Publish to npm"]
    end
```

Sources: [package.json:18-28]()

## Debugging Tips

When developing features or fixing bugs in ASAR, these debugging approaches can be helpful:

1. **Source Maps**: The project generates source maps for easier debugging
2. **Manual Testing**: Test your changes with actual ASAR archives
3. **Logging**: Add temporary console logs for troubleshooting
4. **Incremental Building**: TypeScript is configured for incremental builds

Sources: [tsconfig.json:8]()

## Common Development Tasks

Here are some common tasks you might need to perform during development:

### Adding a New Feature

1. Determine whether the feature belongs in the CLI, the API, or both
2. Implement the core functionality in the appropriate TypeScript file
3. If it's a CLI feature, add it to the command handler in `bin/asar.js`
4. If it's an API feature, expose it through `lib/asar.js`
5. Add tests to verify the feature works correctly
6. Update documentation to reflect the new functionality

### Fixing a Bug

1. Write a failing test that demonstrates the bug
2. Fix the implementation to make the test pass
3. Ensure all other tests continue to pass
4. Submit a pull request with the fix

Sources: [package.json:29-39]()

By following this development guide, you should be able to contribute effectively to the ASAR project. If you have any questions or need further clarification, feel free to open an issue on the GitHub repository.

---

