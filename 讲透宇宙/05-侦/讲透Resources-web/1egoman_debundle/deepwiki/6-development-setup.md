<!-- source: DeepWiki mcp.deepwiki.com · repo 1egoman/debundle · page 6 Development Setup · fetched 2026-11-16 -->

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.nvmrc](.nvmrc)
- [.travis.yml](.travis.yml)
- [package.json](package.json)
- [yarn.lock](yarn.lock)

</details>



This document provides comprehensive instructions for setting up a development environment for the debundle tool. It covers the installation process, development workflow, testing infrastructure, and integration with continuous integration systems. For information about using the tool as an end user, see [Getting Started](#1.1). For details about the overall system architecture, see [Architecture](#2).

## Prerequisites and Environment

The debundle project requires specific Node.js version constraints and development dependencies to function correctly.

### Node.js Version Requirements

The project is locked to Node.js version 6, as specified in the version constraint files:

```mermaid
graph LR
    A[".nvmrc"] --> B["Node v6"]
    C["package.json engines"] --> B
    D[".travis.yml"] --> B
    B --> E["Development Environment"]
```

**Node.js Version Constraint Sources:**
- [.nvmrc:1]() - Specifies `v6` for Node Version Manager
- [package.json:42-44]() - Defines `"engines": {"node": ">=6"}` 
- [.travis.yml:2-3]() - CI configuration uses `node_js: v6`

### Development Dependencies Overview

The project uses a comprehensive set of development and runtime dependencies for AST manipulation, testing, and code coverage:

```mermaid
graph TD
    subgraph "Core Dependencies"
        acorn["acorn: AST Parsing"]
        escodegen["escodegen: Code Generation"]
        recast["recast: AST Transformation"]
    end
    
    subgraph "Development Tools"
        mocha["mocha: Test Runner"]
        nyc["nyc: Code Coverage"]
        mockfs["mock-fs: File System Mocking"]
    end
    
    subgraph "CLI and Utilities"
        inquirer["inquirer: Interactive Prompts"]
        minimist["minimist: Argument Parsing"]
        mkdirp["mkdirp: Directory Creation"]
    end
    
    acorn --> escodegen
    recast --> acorn
    mocha --> nyc
    mockfs --> mocha
```

Sources: [package.json:22-38](), [package.json:34-38]()

## Initial Setup Process

### Repository Setup

1. **Clone and Install Dependencies**
   ```bash
   git clone <repository-url>
   cd debundle
   ```

2. **Node Version Management**
   If using nvm (Node Version Manager):
   ```bash
   nvm use  # Reads from .nvmrc automatically
   ```

3. **Dependency Installation**
   The project uses both npm and yarn configurations:
   ```bash
   npm install
   # OR
   yarn install  # Uses yarn.lock for consistent versions
   ```

### Development Scripts Configuration

The project provides several npm scripts for development workflows:

```mermaid
graph LR
    subgraph "Package Scripts"
        test["npm test"]
        coverage["npm run coverage"]
        coverageopen["npm run coverageopen"]
    end
    
    subgraph "Test Infrastructure"
        mocha_cmd["mocha src/*.spec.js src/**/*.spec.js"]
        nyc_cmd["nyc --exclude **/*.spec.js npm test"]
        coverage_report["nyc report --reporter=html"]
    end
    
    test --> mocha_cmd
    coverage --> nyc_cmd
    coverage --> coverage_report
    coverageopen --> coverage_report
```

**Script Definitions:**
- [package.json:7]() - `"test": "mocha src/*.spec.js src/**/*.spec.js"`
- [package.json:8]() - Coverage generation with exclusions
- [package.json:9]() - Opens HTML coverage report

Sources: [package.json:6-10]()

## Development Workflow

### Project Structure for Development

The development environment is organized around the main source directory and test infrastructure:

```mermaid
graph TD
    subgraph "Source Code"
        src_index["src/index.js: CLI Entry Point"]
        src_modules["src/*.js: Core Modules"]
        src_specs["src/*.spec.js: Unit Tests"]
    end
    
    subgraph "Test Infrastructure"
        test_bundles["test_bundles/: Example Bundles"]
        run_test["test_bundles/run_test.sh"]
        test_helpers["testHelpers.js"]
    end
    
    subgraph "Build Artifacts"
        dist["dist/: Output Directory"]
        coverage_dir["coverage/: Coverage Reports"]
        nyc_output[".nyc_output/: Coverage Data"]
    end
    
    src_index --> test_bundles
    src_specs --> test_helpers
    run_test --> src_index
```

**Key Development Files:**
- [package.json:5]() - Main entry point: `"main": "src/index.js"`
- [package.json:39-41]() - CLI binary: `"bin": {"debundle": "src/index.js"}`
- [.gitignore:4]() - Output directory: `dist/`
- [.gitignore:7-8]() - Coverage directories: `/.nyc_output`, `/coverage`

Sources: [package.json:5](), [package.json:39-41](), [.gitignore:1-8]()

### Code Coverage Setup

The project uses NYC (Istanbul) for comprehensive code coverage analysis:

```mermaid
graph LR
    subgraph "Coverage Configuration"
        exclude_specs["--exclude **/*.spec.js"]
        html_reporter["--reporter=html"]
        coverage_dir["coverage/index.html"]
    end
    
    subgraph "Coverage Workflow"
        run_tests["Run Tests with Coverage"]
        generate_report["Generate HTML Report"]
        open_browser["Open Coverage in Browser"]
    end
    
    exclude_specs --> run_tests
    html_reporter --> generate_report
    generate_report --> coverage_dir
    coverage_dir --> open_browser
```

**Coverage Commands:**
- [package.json:8]() - `"coverage": "./node_modules/.bin/nyc --exclude \"**/*.spec.js\" npm test && ./node_modules/.bin/nyc report --reporter=html"`
- [package.json:9]() - `"coverageopen": "open coverage/index.html"`

Sources: [package.json:8-9]()

## Testing Infrastructure

### Test Execution Framework

The project uses Mocha as the primary test runner with a comprehensive test discovery pattern:

```mermaid
graph TD
    subgraph "Test Discovery"
        pattern1["src/*.spec.js"]
        pattern2["src/**/*.spec.js"]
    end
    
    subgraph "Test Dependencies"
        mocha_runner["mocha: Test Runner"]
        mock_fs["mock-fs: File System Mocking"]
        test_helpers["testHelpers.js"]
    end
    
    subgraph "Test Execution"
        unit_tests["Unit Tests"]
        integration_tests["Integration Tests"]
        bundle_tests["Bundle Processing Tests"]
    end
    
    pattern1 --> mocha_runner
    pattern2 --> mocha_runner
    mock_fs --> unit_tests
    test_helpers --> integration_tests
    mocha_runner --> bundle_tests
```

**Test Configuration:**
- [package.json:34-38]() - Development dependencies including `mocha` and `mock-fs`
- [package.json:7]() - Test execution pattern matches all `.spec.js` files

### Test Bundle Integration

The project includes comprehensive test bundles for validation:

```mermaid
graph LR
    subgraph "Test Bundle System"
        test_bundles_dir["test_bundles/*/"]
        run_test_script["test_bundles/run_test.sh"]
        spotify_bundle["test_bundles/spotify/"]
    end
    
    subgraph "CI Integration"
        travis_config[".travis.yml"]
        test_loop["for bundle in $(ls -d test_bundles/*/); do"]
        debundle_execution["./test_bundles/run_test.sh $bundle"]
    end
    
    test_bundles_dir --> run_test_script
    travis_config --> test_loop
    test_loop --> debundle_execution
    spotify_bundle --> run_test_script
```

**Test Bundle Configuration:**
- [.travis.yml:7]() - `for bundle in $(ls -d test_bundles/*/); do ./test_bundles/run_test.sh $bundle; done`
- [.gitignore:5]() - Excludes `test_bundles/spotify/` from version control

Sources: [.travis.yml:5-7](), [.gitignore:5]()

## Continuous Integration Setup

### Travis CI Configuration

The project uses Travis CI for automated testing and validation:

```mermaid
graph TD
    subgraph "CI Pipeline"
        node_setup["language: node_js, node_js: v6"]
        coverage_step["npm run coverage"]
        bundle_tests["Test All Bundles"]
    end
    
    subgraph "Test Execution"
        coverage_run["Code Coverage Analysis"]
        bundle_iteration["Iterate Through test_bundles/"]
        individual_test["Run test_bundles/run_test.sh"]
    end
    
    node_setup --> coverage_step
    coverage_step --> coverage_run
    coverage_step --> bundle_tests
    bundle_tests --> bundle_iteration
    bundle_iteration --> individual_test
```

**CI Configuration Details:**
- [.travis.yml:1-3]() - Node.js v6 environment specification
- [.travis.yml:5-6]() - Runs coverage analysis before bundle tests
- [.travis.yml:7]() - Iterates through all test bundle directories

Sources: [.travis.yml:1-7]()

## Development Tools and Utilities

### File System and Output Management

The development environment includes specific configurations for managing build artifacts and temporary files:

```mermaid
graph LR
    subgraph "Ignored Files"
        node_modules["node_modules/"]
        editor_files[".*.sw*, .DS_Store"]
        build_output["dist/, coverage/"]
        ide_config["/.idea"]
    end
    
    subgraph "Development Artifacts"
        nyc_output["/.nyc_output"]
        test_spotify["test_bundles/spotify/"]
        swap_files[".*.sw*"]
    end
    
    subgraph "Output Directories"
        dist_dir["dist/: Debundled Output"]
        coverage_html["coverage/: HTML Reports"]
    end
    
    build_output --> dist_dir
    build_output --> coverage_html
    nyc_output --> coverage_html
```

**File Management Configuration:**
- [.gitignore:1]() - `node_modules/` exclusion
- [.gitignore:4]() - `dist/` build output directory
- [.gitignore:7-8]() - Coverage analysis directories

### Package Management

The project supports both npm and Yarn package managers with lockfile management:

- **NPM**: Standard `package.json` dependency management
- **Yarn**: [yarn.lock:1-2033]() provides deterministic dependency resolution
- **Version Constraints**: [package.json:42-44]() enforces Node.js >= 6 requirement

Sources: [.gitignore:1-8](), [package.json:42-44](), [yarn.lock:1-3]()