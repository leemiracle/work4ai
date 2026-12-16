<!-- source: DeepWiki mcp.deepwiki.com · repo 1egoman/debundle · page 5 Testing and Examples · fetched 2026-11-16 -->

# Testing and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [test_bundles/run_test.sh](test_bundles/run_test.sh)
- [test_bundles/webpack/package.json](test_bundles/webpack/package.json)
- [test_bundles/webpack/src/foo.js](test_bundles/webpack/src/foo.js)
- [test_bundles/webpack/src/index.js](test_bundles/webpack/src/index.js)

</details>



This document covers the test infrastructure and example bundles used to validate the debundling process. The testing system includes both unit tests and integration tests that verify the tool's ability to successfully debundle different types of JavaScript bundles.

For information about specific bundle format processing, see [Bundle Format Support](#3). For development setup and contribution guidelines, see [Development Setup](#6).

## Test Infrastructure Overview

The debundle tool uses a multi-layered testing approach that combines continuous integration, shell-based integration tests, and example bundles to ensure reliability across different bundling scenarios.

### CI/CD Pipeline

The testing pipeline is configured through Travis CI and executes both coverage analysis and integration tests across all test bundles.

```mermaid
flowchart TD
    A[".travis.yml"] --> B["Node.js v6 Environment"]
    B --> C["npm run coverage"]
    B --> D["Integration Test Loop"]
    
    D --> E["for bundle in test_bundles/*/"]
    E --> F["./test_bundles/run_test.sh $bundle"]
    
    F --> G["Test Bundle Execution"]
    G --> H["Exit Code Validation"]
    
    C --> I["Coverage Report"]
    H --> J["CI Results"]
    I --> J
```

**CI Pipeline Configuration**

The continuous integration setup executes two primary test phases:

| Phase | Command | Purpose |
|-------|---------|---------|
| Coverage Analysis | `npm run coverage` | Generate code coverage metrics |
| Integration Tests | `for bundle in $(ls -d test_bundles/*/); do ./test_bundles/run_test.sh $bundle; done` | Validate debundling across all test cases |

Sources: [.travis.yml:1-8]()

### Test Execution Framework

The test execution is handled by a shell script that standardizes the testing process across different bundle types.

```mermaid
flowchart LR
    A["run_test.sh"] --> B["Extract Bundle Path"]
    B --> C["Define Test Variables"]
    
    C --> D["TEST_BUNDLE_FILE"]
    C --> E["TEST_BUNDLE_OUTPUT"] 
    C --> F["TEST_BUNDLE_KNOWN"]
    C --> G["TEST_BUNDLE_CONFIG"]
    
    D --> H["Remove Previous Output"]
    H --> I["Execute Debundle Command"]
    I --> J["Return Exit Code"]
    
    K["Disabled: diff -r comparison"] -.-> J
```

**Test Script Variables**

The test execution script defines several key variables for each test run:

| Variable | Value | Purpose |
|----------|-------|---------|
| `TEST_BUNDLE_FILE` | `$1/bundle.js` | Input bundle file path |
| `TEST_BUNDLE_OUTPUT` | `dist/` | Output directory for debundled files |
| `TEST_BUNDLE_KNOWN` | `$1/src/` | Expected source directory structure |
| `TEST_BUNDLE_CONFIG` | `$1/debundle.config.json` | Bundle-specific configuration |

Sources: [test_bundles/run_test.sh:1-28]()

## Test Bundle Structure

The test bundles are organized in a standardized directory structure that supports different bundling tools and scenarios.

### Webpack Test Bundle

The webpack test bundle demonstrates debundling of a complex bundle with multiple dependencies and module types.

```mermaid
graph TD
    A["test_bundles/webpack/"] --> B["package.json"]
    A --> C["src/"]
    A --> D["bundle.js"]
    A --> E["debundle.config.json"]
    
    C --> F["index.js"]
    C --> G["foo.js"]
    
    B --> H["Dependencies"]
    H --> I["@blueprintjs/core"]
    H --> J["lodash"] 
    H --> K["number"]
    H --> L["react-dom"]
    H --> M["uuid"]
    
    F --> N["require('number')"]
    F --> O["require('uuid')"]
    F --> P["require('./foo')"]
    
    G --> Q["require('uuid')"]
```

**Package Dependencies**

The webpack test bundle includes a diverse set of dependencies to test various module resolution scenarios:

| Dependency | Type | Purpose |
|------------|------|---------|
| `@blueprintjs/core` | Scoped package | Test scoped npm module handling |
| `lodash` | Utility library | Test large utility library debundling |
| `number` | Simple module | Test basic npm module resolution |
| `react-dom` | React ecosystem | Test React-specific bundling patterns |
| `uuid` | Utility module | Test module reuse across files |

Sources: [test_bundles/webpack/package.json:1-24]()

### Source File Dependencies

The test source files demonstrate different require patterns and dependency relationships.

**Main Entry Point (`index.js`)**
- Requires external module `number`
- Requires external module `uuid` 
- Requires local module `./foo`
- Contains commented reference to `@blueprintjs/core`

**Secondary Module (`foo.js`)**
- Requires external module `uuid` (shared dependency)
- Contains commented reference to `lodash`

Sources: [test_bundles/webpack/src/index.js:1-8](), [test_bundles/webpack/src/foo.js:1-3]()

## Test Bundle Execution Flow

The integration testing process follows a standardized workflow that can be executed both locally and in CI environments.

```mermaid
sequenceDiagram
    participant CI as "CI Environment"
    participant Script as "run_test.sh"
    participant Tool as "debundle CLI"
    participant FS as "File System"
    
    CI->>Script: Execute with bundle path
    Script->>FS: rm -rf dist/
    Script->>Tool: ./src/index.js -i bundle.js -o dist/ -c config.json
    Tool->>FS: Parse bundle.js
    Tool->>FS: Write debundled files to dist/
    Tool->>Script: Return exit code
    Script->>CI: Return test result
    
    Note over Script,FS: Disabled: diff -r src/ dist/
```

**Command Execution Pattern**

Each test bundle is processed using a standardized command pattern:

```bash
./src/index.js -i $TEST_BUNDLE_FILE -o $TEST_BUNDLE_OUTPUT -c $TEST_BUNDLE_CONFIG
```

Where:
- `-i` specifies the input bundle file
- `-o` specifies the output directory  
- `-c` specifies the configuration file

Sources: [test_bundles/run_test.sh:10-14]()

## Test Coverage and Validation

The testing framework includes both automated coverage analysis and manual validation capabilities.

### Coverage Analysis

The coverage analysis is integrated into the CI pipeline through the `npm run coverage` command, providing metrics on code execution during testing.

### Output Validation (Disabled)

The test script includes commented validation logic that would compare the debundled output against known good source files:

```bash
# diff -r $TEST_BUNDLE_KNOWN $TEST_BUNDLE_OUTPUT
```

This validation approach would perform a recursive directory comparison between the expected source structure and the actual debundled output, but is currently disabled in the test suite.

Sources: [test_bundles/run_test.sh:16-27]()

## Local Test Execution

Developers can execute individual test cases locally using the same script used by CI:

```bash
./test_bundles/run_test.sh test_bundles/webpack/
```

This approach allows for rapid iteration and debugging of specific bundle scenarios without running the full test suite.

Sources: [.travis.yml:7](), [test_bundles/run_test.sh:1-28]()

---

