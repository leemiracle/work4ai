<!-- source: DeepWiki mcp.deepwiki.com · repo mobile-next/mobile-mcp · page 9 Development & Contribution · fetched 2026-11-19 -->

# Development & Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [eslint.config.mjs](eslint.config.mjs)
- [package.json](package.json)
- [server.json](server.json)

</details>



This document provides a comprehensive guide for developers who want to contribute to the `mobile-mcp` project. It covers the development environment setup, project structure, development workflow, testing strategy, and contribution process.

For detailed information about specific subsystems:
- Testing framework details: see [Testing Framework](#9.1)
- CI/CD pipeline configuration: see [CI/CD Pipeline](#9.2)  
- Package publishing process: see [Package Distribution](#9.3)
- Bug reporting and contribution guidelines: see [Contributing Guidelines](#9.4)

## Development Environment Setup

### Prerequisites

Before contributing, ensure you have the following tools installed:

| Tool | Version | Purpose |
|------|---------|---------|
| Node.js | v18+ (v22 recommended) | Runtime environment [package.json:11]() |
| npm | Latest | Package management |
| TypeScript | 5.8.2 | Language compiler [package.json:58]() |
| Java | 17 | Required for Android tools in CI [build.yml:27]() |
| Android Platform Tools | Latest | Android device interaction (ADB) |
| Xcode Tools | Latest | iOS simulator support (macOS only) |

### Initial Setup

```bash
# Clone the repository
git clone https://github.com/mobile-next/mobile-mcp.git
cd mobile-mcp

# Install dependencies
npm install

# Build the project (compiles TS to lib/)
npm run build

# Run linting
npm run lint
```

**Sources**: [package.json:11-22](), [.github/workflows/build.yml:23-37]()

## Project Structure Overview

The `mobile-mcp` codebase is organized into a modular structure where core logic resides in the `src/` directory (compiled to `lib/` for distribution).

```mermaid
graph TB
    subgraph "Entry Points"
        IndexTS["index.ts<br/>Binary entry point"]
    end
    
    subgraph "Core Server Layer"
        ServerTS["server.ts<br/>MCPServer implementation"]
    end
    
    subgraph "Robot Interface Layer"
        RobotTS["robot.ts<br/>Robot interface"]
        AndroidTS["android.ts<br/>AndroidRobot"]
        IosSimTS["iphonesimulator.ts<br/>SimulatorRobot"]
        IosTS["ios.ts<br/>IosRobot"]
    end
    
    subgraph "Platform Integration"
        WDATS["wda.ts<br/>WebDriverAgent client"]
        SimctlTS["simctl.ts<br/>Simctl wrapper"]
        AndroidDevTS["android-device-manager.ts<br/>ADB wrapper"]
    end
    
    subgraph "Utilities"
        ImageTS["image.ts<br/>ImageTransformer"]
        ErrorsTS["errors.ts<br/>ActionableError"]
    end
    
    IndexTS --> ServerTS
    ServerTS --> RobotTS
    ServerTS --> AndroidTS
    ServerTS --> IosSimTS
    ServerTS --> IosTS
    
    AndroidTS --> AndroidDevTS
    IosSimTS --> SimctlTS
    IosSimTS --> WDATS
    IosTS --> WDATS
    
    ServerTS --> ErrorsTS
```

### Key Files and Their Roles

| File Path | Primary Responsibility | Key Entities |
|-----------|------------------------|-------------|
| `package.json` | Project metadata and scripts | `mcp-server-mobile` bin [package.json:62]() |
| `server.json` | MCP Registry configuration | `registryType: npm` [server.json:12]() |
| `eslint.config.mjs` | Linting rules | `baseRules` [eslint.config.mjs:12]() |
| `.github/workflows/build.yml` | CI/CD automation | `jobs: build` [build.yml:17]() |

**Sources**: [package.json:1-72](), [server.json:1-21](), [eslint.config.mjs:1-162]()

## Development Workflow

### Coding Standards

The project enforces strict linting using ESLint with TypeScript and Stylistic plugins. Key rules include:
- **Indentation**: Tabs [eslint.config.mjs:134]()
- **Quotes**: Double quotes [eslint.config.mjs:23]()
- **Semicolons**: Enforced [eslint.config.mjs:33]()
- **No Var**: Use `let` or `const` [eslint.config.mjs:60]()

### Development Commands

```bash
# Build TypeScript to lib/
npm run build

# Fix linting issues automatically
npm run fixlint

# Run tests with coverage (nyc)
npm run test

# Clean build artifacts
npm run clean
```

**Sources**: [package.json:14-22](), [eslint.config.mjs:12-146]()

## Testing Strategy

The project uses **Mocha** as the test runner and **ts-node** for executing TypeScript tests directly. Code coverage is tracked via **nyc**.

```mermaid
graph LR
    TestRunner["nyc mocha"] --> TSNode["ts-node/register"]
    TSNode --> TestFiles["test/*.ts"]
    TestFiles --> LibCode["src/*.ts"]
    LibCode --> Coverage["Coverage Report"]
```

**Test Execution**:
- Tests are located in the `test/` directory [package.json:18]().
- Execution requires `ts-node` to handle `.ts` files at runtime [package.json:57]().

For detailed testing patterns, see [Testing Framework](#9.1).

**Sources**: [package.json:18](), [package.json:45-57]()

## Build and Release Process

The project uses an automated CI/CD pipeline managed through GitHub Actions.

### CI/CD Pipeline

The `Build` workflow triggers on pushes to `main` and version tags [build.yml:7-11]().

1. **Audit & Lint**: Runs `npm audit` and `npm run lint` [build.yml:38-42]().
2. **Build**: Compiles the project [build.yml:52]().
3. **Publish (NPM)**: When a tag is pushed, it publishes to `@mobilenext/mobile-mcp` [build.yml:60]().
4. **Publish (MCP Registry)**: Updates `server.json` and uses `mcp-publisher` to register the server [build.yml:67-71]().

### Distribution Channels

| Channel | Identifier | Purpose |
|---------|------------|---------|
| **npm** | `@mobilenext/mobile-mcp` | Main package distribution [package.json:2]() |
| **MCP Registry** | `io.github.mobile-next/mobile-mcp` | Discovery for MCP clients [server.json:3]() |

For detailed CI/CD and publishing information, see [CI/CD Pipeline](#9.2) and [Package Distribution](#9.3).

**Sources**: [.github/workflows/build.yml:1-73](), [server.json:1-21]()

## Contributing Guidelines

### Reporting Issues

Bugs and feature requests should be reported on the GitHub Issues page: https://github.com/mobile-next/mobile-mcp/issues [package.json:69]().

### Pull Request Process

1. **Branch**: Create a feature branch from `main`.
2. **Develop**: Ensure code follows linting rules in `eslint.config.mjs`.
3. **Test**: Add Mocha tests in `test/` and ensure `npm test` passes.
4. **Submit**: Open a PR to `main`. CI will automatically run linting and build checks [build.yml:12-14]().

For full details on the contribution workflow, see [Contributing Guidelines](#9.4).

**Sources**: [.github/workflows/build.yml:12-14](), [package.json:6-9]()

---

