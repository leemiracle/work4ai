<!-- source: DeepWiki mcp.deepwiki.com · repo paazmaya/shuji · page 5 Configuration & Dependencies · fetched 2026-11-16 -->

# Configuration & Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eslint.config.js](eslint.config.js)
- [npm-shrinkwrap.json](npm-shrinkwrap.json)
- [package.json](package.json)
- [renovate.json](renovate.json)

</details>



This document covers the project configuration, dependency management, code quality settings, and automated dependency update processes for the shuji codebase. For information about the development workflow and testing setup, see [Development](#6). For details about the continuous integration pipeline, see [Continuous Integration](#6.2).

## Package Configuration

The project is configured as an ES module Node.js package through [package.json:1-54](). The core configuration defines shuji as a command-line tool with both CLI and programmatic interfaces.

### Package Metadata and Structure

```mermaid
graph TB
    subgraph "Package Definition"
        PKG["package.json"]
        SHRINK["npm-shrinkwrap.json"]
    end
    
    subgraph "Project Identity"
        NAME["name: shuji"]
        VERSION["version: 0.8.0"]
        DESC["description: Reverse engineering JavaScript and CSS sources from sourcemaps"]
        TYPE["type: module"]
    end
    
    subgraph "Entry Points"
        MAIN["main: index.js"]
        BIN["bin: bin/shuji.js"]
        FILES["files: [bin, lib, npm-shrinkwrap.json, LICENSE, README.md, index.js]"]
    end
    
    subgraph "Runtime Requirements"
        ENGINE["engines: node >=22.11.0"]
        LICENSE["license: MIT"]
    end
    
    PKG --> NAME
    PKG --> VERSION
    PKG --> DESC
    PKG --> TYPE
    PKG --> MAIN
    PKG --> BIN
    PKG --> FILES
    PKG --> ENGINE
    PKG --> LICENSE
    
    SHRINK --> PKG
```

**Package Configuration Overview**

| Configuration | Value | Purpose |
|---------------|--------|---------|
| `name` | `"shuji"` | Package identifier for npm |
| `type` | `"module"` | Enables ES module syntax |
| `main` | `"index.js"` | Programmatic API entry point |
| `bin.shuji` | `"bin/shuji.js"` | CLI executable |
| `engines.node` | `">=22.11.0"` | Minimum Node.js version requirement |

Sources: [package.json:1-54]()

### Build and Development Scripts

The project defines three primary npm scripts for development and quality assurance:

```mermaid
graph LR
    subgraph "NPM Scripts"
        LINT["npm run lint"]
        TEST["npm run test"]
        COV["npm run coverage"]
    end
    
    subgraph "Underlying Commands"
        ESLINT["eslint *.js bin lib"]
        C8_TEST["c8 --exclude tests --exclude tmp tape tests/*_test.js tests/lib/*_test.js && rm -rf tmp"]
        C8_COV["c8 --exclude tests --exclude tmp report --reporter=text-lcov > coverage.lcov"]
    end
    
    LINT --> ESLINT
    TEST --> C8_TEST
    COV --> C8_COV
    
    subgraph "Output Artifacts"
        LINT_REPORT["Code Quality Report"]
        TEST_REPORT["Test Results"]
        COVERAGE_FILE["coverage.lcov"]
    end
    
    ESLINT --> LINT_REPORT
    C8_TEST --> TEST_REPORT
    C8_COV --> COVERAGE_FILE
```

**Script Configuration**

| Script | Command | Purpose |
|--------|---------|---------|
| `lint` | `eslint *.js bin lib` | Code quality analysis |
| `test` | `c8 --exclude tests --exclude tmp tape tests/*_test.js tests/lib/*_test.js && rm -rf tmp` | Test execution with coverage |
| `coverage` | `c8 --exclude tests --exclude tmp report --reporter=text-lcov > coverage.lcov` | Coverage report generation |

Sources: [package.json:10-14]()

## Dependency Management

The project uses a two-tier dependency management approach with runtime dependencies and development dependencies, locked through npm shrinkwrap for deterministic builds.

### Runtime Dependencies

```mermaid
graph TB
    subgraph "Runtime Dependencies"
        SHUJI["shuji Application"]
        FS_EXTRA["fs-extra@11.3.0"]
        OPTIONATOR["optionator@0.9.4"]
        SOURCE_MAP["source-map@0.7.4"]
    end
    
    subgraph "Core Functionality"
        FILE_OPS["Enhanced File System Operations"]
        CLI_PARSING["Command Line Argument Parsing"]
        SOURCEMAP_PROC["Sourcemap Processing"]
    end
    
    SHUJI --> FS_EXTRA
    SHUJI --> OPTIONATOR
    SHUJI --> SOURCE_MAP
    
    FS_EXTRA --> FILE_OPS
    OPTIONATOR --> CLI_PARSING
    SOURCE_MAP --> SOURCEMAP_PROC
```

**Production Dependencies**

| Package | Version | Purpose |
|---------|---------|---------|
| `fs-extra` | `11.3.0` | Enhanced file system operations with promise support |
| `optionator` | `0.9.4` | Command-line option parsing and validation |
| `source-map` | `0.7.4` | Sourcemap parsing and manipulation |

Sources: [package.json:41-45]()

### Development Dependencies

The development environment includes tools for code quality, testing, and build processes:

```mermaid
graph TB
    subgraph "Development Tools"
        DEV_DEPS["Development Dependencies"]
        
        subgraph "Linting & Quality"
            BABEL_PARSER["@babel/eslint-parser@7.27.5"]
            ESLINT["eslint@9.29.0"]
            ESLINT_CONFIG["eslint-config-paazmaya@9.0.1"]
            ESLINT_PLUGIN["eslint-plugin-n@17.20.0"]
        end
        
        subgraph "Testing & Coverage"
            C8["c8@10.1.3"]
            TAPE["tape@5.9.0"]
        end
    end
    
    subgraph "Quality Gates"
        CODE_ANALYSIS["Code Analysis"]
        TEST_EXECUTION["Test Execution"]
        COVERAGE_REPORTING["Coverage Reporting"]
    end
    
    DEV_DEPS --> BABEL_PARSER
    DEV_DEPS --> ESLINT
    DEV_DEPS --> ESLINT_CONFIG
    DEV_DEPS --> ESLINT_PLUGIN
    DEV_DEPS --> C8
    DEV_DEPS --> TAPE
    
    ESLINT --> CODE_ANALYSIS
    TAPE --> TEST_EXECUTION
    C8 --> COVERAGE_REPORTING
```

**Development Dependencies Overview**

| Category | Package | Version | Purpose |
|----------|---------|---------|---------|
| Linting | `eslint` | `9.29.0` | JavaScript linting engine |
| Linting | `eslint-config-paazmaya` | `9.0.1` | ESLint configuration preset |
| Linting | `eslint-plugin-n` | `17.20.0` | Node.js specific ESLint rules |
| Parsing | `@babel/eslint-parser` | `7.27.5` | Babel-based ESLint parser |
| Testing | `tape` | `5.9.0` | Minimal testing framework |
| Coverage | `c8` | `10.1.3` | Code coverage tool using V8 |

Sources: [package.json:46-53]()

### Dependency Locking

The project uses `npm-shrinkwrap.json` to ensure deterministic dependency resolution across different environments:

```mermaid
graph LR
    subgraph "Dependency Lock Management"
        PACKAGE_JSON["package.json"]
        SHRINKWRAP["npm-shrinkwrap.json"]
        NODE_MODULES["node_modules/"]
    end
    
    subgraph "Lock File Contents"
        VERSION_LOCK["version: 0.8.0"]
        LOCKFILE_VERSION["lockfileVersion: 2"]
        DEPENDENCIES["Complete dependency tree with exact versions"]
    end
    
    PACKAGE_JSON --> SHRINKWRAP
    SHRINKWRAP --> NODE_MODULES
    SHRINKWRAP --> VERSION_LOCK
    SHRINKWRAP --> LOCKFILE_VERSION
    SHRINKWRAP --> DEPENDENCIES
    
    subgraph "Benefits"
        DETERMINISTIC["Deterministic builds"]
        SECURITY["Security through exact versions"]
        REPRODUCIBLE["Reproducible installations"]
    end
    
    NODE_MODULES --> DETERMINISTIC
    NODE_MODULES --> SECURITY  
    NODE_MODULES --> REPRODUCIBLE
```

The shrinkwrap file contains 2,985 lines of dependency specifications, ensuring that every transitive dependency is locked to a specific version.

Sources: [npm-shrinkwrap.json:1-30](), [package.json:24-30]()

## Code Quality Configuration

The project implements comprehensive code quality controls through ESLint configuration with custom rules and plugins.

### ESLint Configuration

```mermaid
graph TB
    subgraph "ESLint Configuration"
        CONFIG["eslint.config.js"]
        BASE_CONFIG["eslint-config-paazmaya"]
        NODE_PLUGIN["eslint-plugin-n"]
    end
    
    subgraph "Configuration Layers"
        PAAZMAYA["Paazmaya Base Rules"]
        NODE_RULES["Node.js Specific Rules"]
        CUSTOM_OVERRIDES["Custom Rule Overrides"]
    end
    
    subgraph "Rule Overrides"
        NO_CONSOLE["no-console: 0"]
        NO_PROCESS_EXIT["no-process-exit: 0"]
    end
    
    CONFIG --> BASE_CONFIG
    CONFIG --> NODE_PLUGIN
    
    BASE_CONFIG --> PAAZMAYA
    NODE_PLUGIN --> NODE_RULES
    CONFIG --> CUSTOM_OVERRIDES
    
    CUSTOM_OVERRIDES --> NO_CONSOLE
    CUSTOM_OVERRIDES --> NO_PROCESS_EXIT
```

**ESLint Setup**

The configuration extends `eslint-config-paazmaya` and includes Node.js-specific linting rules with selective overrides for CLI-appropriate patterns:

- **Base Configuration**: `eslint-config-paazmaya` provides comprehensive JavaScript linting rules
- **Node.js Plugin**: `eslint-plugin-n` adds Node.js-specific best practices
- **Console Usage**: `no-console: 0` allows console output (appropriate for CLI tools)  
- **Process Exit**: `no-process-exit: 0` permits `process.exit()` calls (necessary for CLI applications)

Sources: [eslint.config.js:1-16]()

## Automated Dependency Updates

The project uses Renovate for automated dependency management and security updates.

### Renovate Configuration

```mermaid
graph TB
    subgraph "Renovate Configuration"
        RENOVATE_JSON["renovate.json"]
        SCHEMA["JSON Schema Validation"]
        BASE_CONFIG["config:recommended"]
    end
    
    subgraph "Update Policies"
        AUTOMERGE["automerge: true"]
        MAJOR_POLICY["major.automerge: false"]
        LABELS["labels: [dependencies]"]
        COMMIT_SIGNING["commitBody: Signed-off-by"]
    end
    
    subgraph "Update Behavior"
        MINOR_PATCH["Minor & Patch Updates"]
        MAJOR_UPDATES["Major Version Updates"]
        AUTO_MINOR["Automatic merge"]
        MANUAL_MAJOR["Manual review required"]
    end
    
    RENOVATE_JSON --> SCHEMA
    RENOVATE_JSON --> BASE_CONFIG
    RENOVATE_JSON --> AUTOMERGE
    RENOVATE_JSON --> MAJOR_POLICY
    RENOVATE_JSON --> LABELS
    RENOVATE_JSON --> COMMIT_SIGNING
    
    AUTOMERGE --> MINOR_PATCH
    MAJOR_POLICY --> MAJOR_UPDATES
    MINOR_PATCH --> AUTO_MINOR
    MAJOR_UPDATES --> MANUAL_MAJOR
```

**Renovate Policy Configuration**

| Setting | Value | Purpose |
|---------|-------|---------|
| `extends` | `["config:recommended"]` | Uses Renovate's recommended baseline |
| `automerge` | `true` | Automatically merges minor/patch updates |
| `major.automerge` | `false` | Requires manual review for major versions |
| `labels` | `["dependencies"]` | Tags PRs for easy identification |
| `commitBody` | `"Signed-off-by: {{{gitAuthor}}}"` | Ensures commit signing |

This configuration provides automated security and feature updates while maintaining stability by requiring human review for potentially breaking changes.

Sources: [renovate.json:1-14]()

## Node.js Runtime Requirements

The project specifies strict Node.js version requirements to ensure compatibility with modern JavaScript features:

```mermaid
graph LR
    subgraph "Runtime Requirements"
        NODE_VERSION["node >=22.11.0"]
        ES_MODULES["type: module"]
        MODERN_JS["Modern JavaScript Support"]
    end
    
    subgraph "Feature Dependencies"
        TOP_LEVEL_AWAIT["Top-level await"]
        NATIVE_ESM["Native ES modules"]
        MODERN_APIs["Latest Node.js APIs"]
    end
    
    NODE_VERSION --> ES_MODULES
    ES_MODULES --> MODERN_JS
    
    MODERN_JS --> TOP_LEVEL_AWAIT
    MODERN_JS --> NATIVE_ESM  
    MODERN_JS --> MODERN_APIs
    
    subgraph "Compatibility"
        NO_BABEL["No transpilation needed"]
        NATIVE_PERFORMANCE["Native performance"]
        CURRENT_STANDARDS["Current ECMAScript standards"]
    end
    
    MODERN_JS --> NO_BABEL
    MODERN_JS --> NATIVE_PERFORMANCE
    MODERN_JS --> CURRENT_STANDARDS
```

The minimum Node.js version of 22.11.0 ensures access to the latest JavaScript features and Node.js APIs without requiring transpilation or polyfills.

Sources: [package.json:37-39]()

---

