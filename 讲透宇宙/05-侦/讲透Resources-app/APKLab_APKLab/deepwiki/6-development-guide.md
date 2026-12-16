<!-- source: DeepWiki mcp.deepwiki.com · repo APKLab/APKLab · page 6 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintrc.json](.eslintrc.json)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/settings.json](.vscode/settings.json)
- [README.md](README.md)
- [tsconfig.json](tsconfig.json)

</details>



This guide provides comprehensive instructions for developers who want to contribute to the APKLab extension for VS Code. It covers setting up your development environment, understanding the build system, working with the testing framework, and navigating the CI/CD pipeline.

## Setting Up Development Environment

To get started with APKLab development, you'll need to set up your local environment properly.

### Prerequisites

- Node.js (LTS version recommended)
- Git
- VS Code
- JDK 8+ (for testing APK operations)

### Recommended VS Code Extensions

APKLab development benefits from several VS Code extensions:

```mermaid
flowchart TD
    Dev["Developer Environment"]
    Dev --> Extensions["VS Code Extensions"]
    Extensions --> ESLint["dbaeumer.vscode-eslint"]
    Extensions --> Prettier["esbenp.prettier-vscode"]
    Extensions --> EditorConfig["EditorConfig.EditorConfig"]
    Extensions --> TSL["amodio.tsl-problem-matcher\n(Required for watch task)"]
```

Sources: [.vscode/extensions.json:1-9]()

### Getting Started

1. Clone the repository:
   ```bash
   git clone https://github.com/APKLab/APKLab.git
   cd APKLab
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Open the project in VS Code:
   ```bash
   code .
   ```

## Project Structure

The APKLab extension follows a standard VS Code extension structure with TypeScript as the primary language.

```mermaid
flowchart TD
    Root["APKLab Repository"]
    Root --> Src["src/ (TypeScript source files)"]
    Root --> Out["out/ (Compiled JS output)"]
    Root --> Tests["test/ (Test files)"]
    Root --> VSCode[".vscode/ (VS Code settings)"]
    Root --> Assets["assets/ (Images and resources)"]
    Root --> BuildConfig["webpack.config.js, tsconfig.json\n(Build configuration)"]
    Root --> ExtConfig["package.json\n(Extension metadata, dependencies,\ncommands, configurations)"]
```

Sources: [tsconfig.json:1-14]()

## Build System

APKLab uses TypeScript and is compiled to JavaScript. The build system is configured through `tsconfig.json` and `webpack.config.js`.

### TypeScript Configuration

The TypeScript compiler is configured with the following settings:

| Setting | Value | Purpose |
|---------|-------|---------|
| module | commonjs | Module system used |
| target | ES2020 | ECMAScript target version |
| sourceMap | true | Enables source maps for debugging |
| strict | true | Enables strict type checking |
| outDir | out | Output directory for compiled JS |
| rootDir | src | Source directory for TypeScript files |

Sources: [tsconfig.json:1-14]()

### Build Commands

The main build commands are defined in `package.json`:

- `npm run compile`: Compiles the TypeScript code
- `npm run watch`: Watches for code changes and recompiles automatically
- `npm run lint`: Runs ESLint to check code quality
- `npm run test`: Runs the test suite

## Coding Standards

APKLab follows strict coding standards to maintain code quality and consistency.

### ESLint Configuration

The project uses ESLint with TypeScript support to enforce coding standards:

```mermaid
flowchart LR
    ESLint["ESLint Configuration"]
    ESLint --> Parser["@typescript-eslint/parser"]
    ESLint --> Plugins["Plugins"]
    Plugins --> TSPlugin["@typescript-eslint"]
    Plugins --> ImportPlugin["import"]
    ESLint --> Rules["Rules"]
    Rules --> TSRules["TypeScript-specific rules"]
    Rules --> ImportRules["Import organization rules"]
    Rules --> CommonRules["Common coding standards"]
```

Sources: [.eslintrc.json:1-48]()

Key linting rules include:
- Proper import ordering and organization
- No default exports
- Explicit module boundary types
- No dynamic requires

### Code Formatting

The project uses Prettier for consistent code formatting. VS Code settings are configured to format code on save for various file types:

| File Type | Formatter |
|-----------|-----------|
| TypeScript | esbenp.prettier-vscode |
| JavaScript | esbenp.prettier-vscode |
| JSON | esbenp.prettier-vscode |
| YAML | esbenp.prettier-vscode |
| Markdown | esbenp.prettier-vscode |

Sources: [.vscode/settings.json:11-36]()

## Testing Framework

APKLab includes a comprehensive testing framework to ensure code quality and prevent regression bugs.

### Test Structure

```mermaid
flowchart TD
    Tests["Testing Framework"]
    Tests --> UnitTests["Unit Tests"]
    Tests --> IntegrationTests["Integration Tests"]
    IntegrationTests --> ToolTests["External Tool Integration Tests"]
    ToolTests --> ApktoolTest["Test APK Decoding"]
    ToolTests --> JadxTest["Test APK Decompiling"]
    ToolTests --> QuarkTest["Test Quark Analysis"]
    ToolTests --> RebuildTest["Test APK Rebuilding"]
    ToolTests --> PatchTest["Test MITM Patching"]
```

Sources: Based on the architecture diagrams provided

### Running Tests

To run the tests locally:

```bash
npm run test
```

## CI/CD Pipeline

APKLab uses GitHub Actions for continuous integration and deployment.

### CI Workflow

```mermaid
flowchart TD
    Push["Push or Pull Request"]
    Push --> BuildTest["Build and Test Job"]
    BuildTest --> Matrix["Matrix Strategy"]
    Matrix --> Lint["Run Linting"]
    Matrix --> LinuxBuild["Linux Build & Test"]
    Matrix --> MacBuild["macOS Build & Test"]
    Matrix --> WindowsBuild["Windows Build & Test"]
    
    Push --> TagCheck{"Is Tagged Release?"}
    TagCheck -->|"Yes"| Release["Release Job"]
    Release --> Package["Package Extension"]
    Package --> PublishVSX["Publish to Open VSX"]
    Package --> PublishMarketplace["Publish to VS Marketplace"]
    
    TagCheck -->|"No"| Skip["Skip Release Process"]
```

### Extension Publishing Process

The release process is automated through GitHub Actions when a new tag is pushed to the repository. The extension is packaged and published to both the VS Code Marketplace and the Open VSX Registry.

## Contributing to APKLab

### Contribution Workflow

```mermaid
flowchart LR
    Start["Start Contributing"]
    Start --> Issue["Create/Find Issue"]
    Issue --> Fork["Fork Repository"]
    Fork --> Branch["Create Feature Branch"]
    Branch --> Develop["Implement Changes"]
    Develop --> Test["Run Tests"]
    Test --> PR["Create Pull Request"]
    PR --> Review["Code Review"]
    Review --> Merge["Merge to Main Branch"]
```

### Pull Request Guidelines

1. Create an issue first to discuss the proposed changes
2. Fork the repository and create a feature branch
3. Make your changes following the coding standards
4. Write or update tests as necessary
5. Ensure all tests pass
6. Create a pull request with a clear description of the changes

Sources: [README.md:155-156]()

## Debugging the Extension

During development, you can launch a new VS Code instance with the extension loaded for debugging.

1. Press F5 in VS Code to start debugging
2. A new VS Code window will open with the extension loaded
3. You can set breakpoints in your code and debug as usual

## Updating External Tool Dependencies

When updating the integration with external tools like Apktool, Jadx, or uber-apk-signer, ensure that you update both the code that interfaces with these tools and the update configuration.

Sources: System Architecture diagrams provided

## Additional Resources

For more information about specific components of the extension, refer to the following wiki pages:

- Command System - See [Command System](#3.1)
- Tool Update and Management - See [Tool Update and Management](#3.2)
- User Interface - See [User Interface](#3.3)
- External Tool Integration - See [External Tool Integration](#4)

## Troubleshooting Development Issues

### Common Issues

1. **TypeScript Compilation Errors**: Ensure your Node.js version is compatible with the project requirements.

2. **Missing Dependencies**: If you encounter errors about missing dependencies, try deleting the `node_modules` directory and running `npm install` again.

3. **Test Failures**: Make sure you have the required external tools (JDK, etc.) installed for integration tests.

---

