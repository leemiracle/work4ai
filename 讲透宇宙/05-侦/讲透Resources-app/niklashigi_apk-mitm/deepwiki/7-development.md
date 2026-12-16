<!-- source: DeepWiki mcp.deepwiki.com · repo niklashigi/apk-mitm · page 7 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [package.json](package.json)
- [tsconfig.json](tsconfig.json)

</details>



This document provides comprehensive information for developers interested in contributing to the APK-MITM project. It covers the development environment setup, build process, testing approach, and troubleshooting common issues. For information about the system architecture, see [Architecture](#2).

## Development Environment Setup

Before you begin contributing to APK-MITM, you'll need to set up your development environment with the following prerequisites:

- **Node.js**: Version 14 or higher (as specified in package.json)
- **Yarn**: For package management
- **Git**: For version control
- **Java**: Required for running Apktool and UberApkSigner

### Setting Up Your Local Environment

1. Clone the repository:
   ```bash
   git clone https://github.com/shroudedcode/apk-mitm.git
   cd apk-mitm
   ```

2. Install dependencies:
   ```bash
   yarn install
   ```

3. Build the project:
   ```bash
   yarn build
   ```

Sources: [package.json:28-30](), [.github/workflows/ci.yml:34-42]()

## Development Workflow

The diagram below illustrates the typical development workflow for APK-MITM:

```mermaid
flowchart TD
    CloneRepo["Clone Repository"] --> InstallDeps["Install Dependencies (yarn)"]
    InstallDeps --> BuildProject["Build Project (tsc)"]
    BuildProject --> MakeChanges["Make Code Changes"]
    MakeChanges --> WatchMode["Run Watch Mode (tsc --watch)"]
    WatchMode --> TestChanges["Test Changes"]
    TestChanges --> FormatCode["Format Code (prettier)"]
    FormatCode --> CommitChanges["Commit Changes"]
    CommitChanges --> CreatePR["Create Pull Request"]
    
    subgraph "LocalDevelopment"
        WatchMode
        TestChanges
        FormatCode
    end
```

### Development Commands

APK-MITM provides several npm scripts to help with development:

| Command | Description |
|---------|-------------|
| `yarn build` | Builds the TypeScript code to JavaScript using tsc |
| `yarn watch` | Watches for changes and rebuilds automatically |
| `yarn format` | Formats code using Prettier |
| `yarn lint` | Checks code formatting with Prettier |
| `yarn test` | Runs the test suite (currently just checks TypeScript compilation) |

Sources: [package.json:16-22]()

## 7.1 Building the Project

APK-MITM is written in TypeScript and compiled to JavaScript. The build process is managed by the TypeScript compiler (tsc) as defined in the project's configuration.

```mermaid
flowchart LR
    TSSource["TypeScript Source (src/)"] --> TSCompiler["TypeScript Compiler (tsc)"]
    TSCompiler --> JSOutput["JavaScript Output (dist/)"]
    TSConfig["tsconfig.json"] --> TSCompiler
    
    subgraph "SourceFiles"
        TSSource
    end
    
    subgraph "BuildConfiguration"
        TSConfig
    end
    
    subgraph "OutputFiles"
        JSOutput
    end
```

### Build Configuration

The TypeScript configuration in `tsconfig.json` specifies:
- ES2018 as the target JavaScript version
- CommonJS module format
- Output directory as "dist"
- Strict type checking enabled

To build the project:

```bash
yarn build
```

For development, you can use watch mode to automatically recompile when files change:

```bash
yarn watch
```

Sources: [package.json:17-19](), [tsconfig.json:1-11]()

## 7.2 Testing and CI/CD

APK-MITM uses GitHub Actions for continuous integration and testing across multiple platforms.

```mermaid
flowchart TD
    GitHubPush["Push to GitHub"] --> GitHubActions["GitHub Actions CI"]
    
    GitHubActions --> LintJob["Lint Job: prettier --check"]
    GitHubActions --> TestJobs["Test Jobs: E2E Tests"]
    
    TestJobs --> LinuxEnv["Linux Environment"]
    TestJobs --> MacOSEnv["macOS Environment"]
    TestJobs --> WindowsEnv["Windows Environment"]
    
    LinuxEnv --> Node14Linux["Node.js 14 on Linux"]
    LinuxEnv --> Node16Linux["Node.js 16 on Linux"]
    MacOSEnv --> Node14MacOS["Node.js 14 on macOS"]
    MacOSEnv --> Node16MacOS["Node.js 16 on macOS"]
    WindowsEnv --> Node14Windows["Node.js 14 on Windows"]
    WindowsEnv --> Node16Windows["Node.js 16 on Windows"]
    
    subgraph "TestProcess"
        BuildPackage["yarn build"] --> DownloadExampleAPK["Download Example APK"]
        DownloadExampleAPK --> PatchExampleAPK["node bin/apk-mitm example.apk"]
    end
    
    Node14Linux --> BuildPackage
    Node16Linux --> BuildPackage
    Node14MacOS --> BuildPackage
    Node16MacOS --> BuildPackage
    Node14Windows --> BuildPackage
    Node16Windows --> BuildPackage
```

### CI/CD Pipeline

The CI pipeline runs on every push and pull request and consists of two main jobs:

1. **Lint Job**: Checks code formatting using Prettier
2. **E2E Test Job**: Runs on three operating systems (Linux, macOS, Windows) and two Node.js versions (14, 16), performing:
   - Building the package
   - Downloading an example APK (Telegram FOSS)
   - Patching the example APK using the built package

This approach ensures that APK-MITM works correctly across different environments.

Sources: [.github/workflows/ci.yml:1-50]()

## Code Structure

The codebase is organized as follows:

```mermaid
graph TD
    SrcDir["src/ TypeScript source"] --> DistDir["dist/ Compiled JavaScript"]
    BinDir["bin/ CLI executable"] --> DistDir
    
    subgraph "DevelopmentFiles"
        SrcDir
        PackageJSON["package.json"]
        TSConfig["tsconfig.json"]
        GithubWorkflows[".github/workflows/ci.yml"]
    end
    
    subgraph "BuildOutput"
        DistDir
    end
    
    subgraph "Distribution"
        BinDir
        DistDir
    end
```

The codebase follows this structure:
- `src/`: Contains the TypeScript source code
- `bin/`: Contains the CLI executable script
- `dist/`: Contains the compiled JavaScript (generated during build)

The `package.json` file specifies that only the `bin` and `dist` directories are included in the published package:

```json
"files": [
  "bin",
  "dist"
]
```

Sources: [package.json:24-27](), [tsconfig.json:3-5]()

## 7.3 Troubleshooting

This section covers common issues you might encounter during development and their solutions.

### Common Build Issues

| Issue | Solution |
|-------|----------|
| TypeScript compilation errors | Ensure Node.js ≥14, try deleting `node_modules` and running `yarn install` again |
| Missing dependencies | Run `yarn install` to ensure all dependencies are installed |
| Watch mode not detecting changes | Restart the watch process with `yarn watch` |

### Testing Issues

| Issue | Solution |
|-------|----------|
| Java errors when running tests | Ensure Java is installed and available in your PATH |
| Permission issues | Check file permissions in your project directory |
| APK patching failures | Make sure you have sufficient disk space and permissions |

### Platform-Specific Issues

| Platform | Common Issues | Solutions |
|----------|---------------|-----------|
| Windows | Path length limitations | Use a shorter path for your project |
| macOS | Permission issues | Ensure appropriate permissions for the project directory |
| Linux | Java version compatibility | Ensure a compatible Java version is installed |

Sources: [.github/workflows/ci.yml:19-32](), [package.json:28-30]()

## Contributing Guidelines

When contributing to APK-MITM, please follow these guidelines:

1. **Code Style**: The project uses Prettier for code formatting. Run `yarn format` before committing.

2. **Pull Requests**: Ensure your PR passes the CI checks. Include a clear description of your changes.

3. **Testing**: Make sure your changes work across different platforms (Windows, macOS, Linux).

4. **Dependencies**: Be cautious when adding new dependencies. Prefer lightweight, well-maintained packages.

Sources: [package.json:20-21](), [.github/workflows/ci.yml:4-17]()

---

