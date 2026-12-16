<!-- source: DeepWiki mcp.deepwiki.com · repo ben-sb/javascript-deobfuscator · page 6 Build and Development · fetched 2026-11-16 -->

# Build and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [package.json](package.json)
- [tsconfig.json](tsconfig.json)

</details>



This document provides comprehensive guidance on building the JavaScript Deobfuscator from source and setting up a development environment for contributing to the project. For information about using the deobfuscator as a library or CLI tool, see [Installation & Usage](#1.1).

## Development Environment Setup

To begin working with the JavaScript Deobfuscator codebase, you'll need to set up a proper development environment.

### Prerequisites

- **Node.js** (v14 or later recommended)
- **npm** (v6 or later recommended)
- **Git**

### Setting Up Local Development Environment

1. Clone the repository:
   ```bash
   git clone https://github.com/ben-sb/javascript-deobfuscator.git
   cd javascript-deobfuscator
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Run the TypeScript compiler in watch mode (optional for development):
   ```bash
   npx tsc --watch
   ```

```mermaid
flowchart LR
    Clone["Clone Repository"] --> Install["Install Dependencies"]
    Install --> Develop["Make Code Changes"]
    Develop --> Build["Build Project"]
    Build --> Test["Test Changes"]
    Test --> Format["Format Code"]
    Format --> Commit["Commit & Push"]
```

Sources: [package.json:1-33]()

## Project Structure

The JavaScript Deobfuscator project follows a straightforward structure organized around the TypeScript/JavaScript ecosystem.

```mermaid
graph TD
    Root["Project Root"] --> Src["src/"]
    Root --> NodeModules["node_modules/"]
    Root --> Dist["dist/"]
    Root --> Config["Configuration Files"]
    
    Src --> IndexTs["index.ts<br>(Main API)"]
    Src --> CliTs["cli.ts<br>(CLI Interface)"]
    Src --> Core["deobfuscator.ts<br>(Core Logic)"]
    Src --> Modifications["modifications/<br>(Transformation Classes)"]
    Src --> Utils["utils/<br>(Helper Functions)"]
    
    Config --> Package["package.json"]
    Config --> TSConfig["tsconfig.json"]
    Config --> GitIgnore[".gitignore"]
    
    Dist --> IndexJs["index.js"]
    Dist --> CliJs["cli.js"]
    Dist --> TypeDefs["index.d.ts"]
```

### Key Directories

- **src/**: Source TypeScript files
  - **modifications/**: Contains all the transformation classes that inherit from the base `Modification` class
  - **utils/**: Helper functions and utilities
- **dist/**: Compiled JavaScript output (generated during build)
- **node_modules/**: External dependencies

### Configuration Files

- **package.json**: Defines project metadata, dependencies, and scripts
- **tsconfig.json**: TypeScript compiler configuration
- **.gitignore**: Specifies intentionally untracked files

Sources: [package.json:1-33](), [tsconfig.json:1-74](), [.gitignore:1-122]()

## Build Process

The project uses TypeScript for type safety and modern JavaScript features. The build process transpiles TypeScript code to JavaScript.

### Build Commands

| Command | Description |
|---------|-------------|
| `npm run prepare` | Compiles TypeScript code (runs automatically during installation) |
| `npm start` | Compiles TypeScript and runs the CLI |
| `npm run pretty` | Formats code using Prettier |

### Build Pipeline

```mermaid
graph TD
    Source["src/**/*.ts Files"] --> TSC["TypeScript Compiler (tsc)"]
    TSC --> CompiledJS["JavaScript Files"]
    TSC --> TypeDefs["Type Definitions (.d.ts)"]
    CompiledJS --> CLI["dist/cli.js<br>(Command Line Interface)"]
    CompiledJS --> API["dist/index.js<br>(Programmatic API)"]
    TypeDefs --> NPM["NPM Package<br>(js-deobfuscator)"]
    CLI --> NPM
    API --> NPM
```

The TypeScript compiler reads the configuration from `tsconfig.json` and outputs compiled JavaScript to the `dist/` directory.

Sources: [package.json:8-12](), [tsconfig.json:1-74]()

## TypeScript Configuration

The project uses TypeScript for strong typing and modern JavaScript features. The `tsconfig.json` file configures the TypeScript compiler with the following key settings:

- **Target**: ES2019 JavaScript
- **Module System**: CommonJS (for Node.js compatibility)
- **Output Directory**: ./dist
- **Declaration Files**: Enabled (generates .d.ts files)
- **Strict Type Checking**: Enabled

For the full configuration, see [tsconfig.json:1-74]().

Sources: [tsconfig.json:1-74]()

## Dependencies

The JavaScript Deobfuscator relies on several key dependencies:

### Runtime Dependencies

| Dependency | Purpose |
|------------|---------|
| commander | Powers the command-line interface |
| shift-parser | Parses JavaScript code into AST |
| shift-ast | Abstract Syntax Tree definitions |
| shift-codegen | Generates JavaScript code from AST |
| shift-validator | Validates AST structure |
| estraverse | Helps with AST traversal |
| uuid | Generates unique identifiers |

### Development Dependencies

| Dependency | Purpose |
|------------|---------|
| typescript | TypeScript compiler |
| @types/* | Type definitions for libraries |
| ts-loader | TypeScript loader for webpack |
| webpack | Module bundler |
| prettier | Code formatter |

Sources: [package.json:15-32]()

## Development Workflow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Local as "Local Repository"
    participant Remote as "GitHub Repository"
    
    Dev->>Local: 1. Clone repository
    Dev->>Local: 2. Install dependencies (npm install)
    Dev->>Local: 3. Make code changes
    Dev->>Local: 4. Build project (npm run prepare)
    Dev->>Local: 5. Format code (npm run pretty)
    Dev->>Local: 6. Commit changes
    Dev->>Remote: 7. Push changes / Create PR
```

### Making Changes

1. Create a feature branch
2. Implement your changes
3. Build the project using `npm run prepare`
4. Format your code with `npm run pretty`
5. Test your changes thoroughly
6. Commit your changes with a descriptive message
7. Push your branch and create a pull request

### Code Style Guidelines

The project uses Prettier for consistent code formatting. Before submitting changes, run:

```bash
npm run pretty
```

This ensures all code follows the project's formatting standards.

Sources: [package.json:8-12]()

## Release Process

Building for release follows these steps:

1. Ensure all tests pass
2. Update version number in `package.json`
3. Run the build process: `npm run prepare`
4. Publish to npm: `npm publish`

The `prepare` script ensures TypeScript is compiled before publishing.

Sources: [package.json:2-12]()

## Troubleshooting Common Build Issues

### Missing Dependencies
If you encounter errors about missing dependencies, ensure you've run `npm install` properly.

### TypeScript Compilation Errors
Make sure your TypeScript version matches the one specified in `package.json`. TypeScript compilation errors usually indicate type incompatibilities that must be fixed.

### Distribution Directory Missing
The `dist/` directory is excluded from version control (see `.gitignore`) and is generated during the build process. If missing, run `npm run prepare`.

Sources: [.gitignore:86-86](), [package.json:10-10]()

## Webpack Integration

While the primary build process uses TypeScript's compiler directly, webpack configuration is included for more advanced bundling scenarios. This can be helpful when creating browser-compatible bundles or optimizing output.

Sources: [package.json:29-31]()