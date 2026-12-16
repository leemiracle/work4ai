<!-- source: DeepWiki mcp.deepwiki.com · repo gchq/CyberChef · page 5 Testing Architecture · fetched 2026-11-16 -->

# Testing Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Gruntfile.js](Gruntfile.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/core/config/Categories.json](src/core/config/Categories.json)
- [src/core/config/scripts/newMinorVersion.mjs](src/core/config/scripts/newMinorVersion.mjs)
- [src/core/lib/Base85.mjs](src/core/lib/Base85.mjs)
- [src/core/lib/Braille.mjs](src/core/lib/Braille.mjs)
- [src/core/operations/FromBase85.mjs](src/core/operations/FromBase85.mjs)
- [src/core/operations/FromBraille.mjs](src/core/operations/FromBraille.mjs)
- [src/core/operations/GetTime.mjs](src/core/operations/GetTime.mjs)
- [src/core/operations/RandomizeColourPalette.mjs](src/core/operations/RandomizeColourPalette.mjs)
- [src/core/operations/ToBase85.mjs](src/core/operations/ToBase85.mjs)
- [src/core/operations/ToBraille.mjs](src/core/operations/ToBraille.mjs)
- [tests/lib/TestRegister.mjs](tests/lib/TestRegister.mjs)
- [tests/lib/utils.mjs](tests/lib/utils.mjs)
- [tests/node/sampleData/pic.jpg](tests/node/sampleData/pic.jpg)
- [tests/node/tests/operations.mjs](tests/node/tests/operations.mjs)
- [tests/operations/index.mjs](tests/operations/index.mjs)
- [webpack.config.js](webpack.config.js)

</details>



This document covers CyberChef's comprehensive testing system, which validates functionality across multiple environments including Node.js API, browser-based operations, and core data processing components. The testing architecture ensures both individual operations and integrated workflows function correctly across different execution contexts.

For information about the specific operations being tested, see [Operations System](#4). For details about the Node.js API being validated, see [Node.js API](#2.4).

## Overview

CyberChef employs a multi-layered testing strategy that validates functionality across three primary domains:

| Testing Domain | Purpose | Test Runner | Target Environment |
|---|---|---|---|
| **Node API Tests** | Validate server-side operation execution and API functionality | Custom test runner | Node.js runtime |
| **Operation Tests** | Unit testing of individual operations and core components | Custom test runner | Node.js runtime |
| **Browser Tests** | End-to-end testing of web interface and user interactions | Nightwatch.js | Chrome browser |

The testing system is triggered via various NPM scripts defined in `package.json`, such as `npm test` for core logic and `npm run testui` for browser automation [package.json:200-203]().

## Test Architecture Overview

The following diagram illustrates how the various test runners interact with the core codebase and the registration system.

```mermaid
graph TB
    subgraph "Test Execution Layer"
        NodeRunner["tests/operations/index.mjs<br/>Operation Test Runner"]
        NodeAPIRunner["tests/node/index.mjs<br/>Node API Test Runner"]
        BrowserRunner["Gruntfile.js<br/>testui task"]
        TestRegister["tests/lib/TestRegister.mjs<br/>Test Registration System"]
    end
    
    subgraph "Node API Testing"
        NodeAPITests["tests/node/tests/operations.mjs<br/>API Functionality Tests"]
    end
    
    subgraph "Operation Testing"
        OpTests["tests/operations/tests/*.mjs<br/>Operation Unit Tests"]
    end
    
    subgraph "Browser Testing"
        NightwatchTests["tests/browser/*.js<br/>E2E UI Tests"]
    end
    
    subgraph "Target Systems"
        NodeAPI["src/node/index.mjs<br/>Node API Entry Point"]
        CoreChef["src/core/Chef.mjs<br/>Core Processing Engine"]
        Operations["src/core/operations/*<br/>Individual Operations"]
    end
    
    NodeRunner --> TestRegister
    NodeAPIRunner --> TestRegister
    TestRegister --> NodeAPITests
    TestRegister --> OpTests
    
    BrowserRunner --> NightwatchTests
    
    NodeAPITests --> NodeAPI
    OpTests --> Operations
    NodeAPI --> CoreChef
    CoreChef --> Operations
```

**Sources:** [tests/operations/index.mjs:1-215](), [tests/lib/TestRegister.mjs:1-206](), [package.json:200-203](), [Gruntfile.js:47-53]()

## Node API Testing Framework

The Node API testing system validates server-side functionality by exercising the `chef` object and its exported operation wrappers. These tests ensure that arguments (like `toggleString` or numeric inputs) are handled correctly when passed from a Node environment [tests/node/tests/operations.mjs:8-12]().

For details, see [Node API Testing](#5.1).

### API Test Registration
Tests are registered using `TestRegister.addApiTests()`, which accepts an array of test cases defined using a custom assertion handler [tests/node/tests/operations.mjs:42-44]().

**Sources:** [tests/node/tests/operations.mjs:1-42](), [tests/lib/TestRegister.mjs:42-48]()

## Operation Testing Framework

The operation testing framework provides unit and integration tests for the hundreds of operations available in CyberChef. It uses a centralized `TestRegister` to manage a massive suite of test files, covering everything from `AES Key Wrap` to `Z85` encoding [tests/operations/index.mjs:18-200]().

For details, see [Operation Testing](#5.2).

### Test Infrastructure Components

The `TestRegister` class is the heart of the non-browser testing system. It manages two main types of tests:
1.  **Operation Tests**: Executed via `Chef.bake()`, validating that specific inputs produce expected outputs through the core engine [tests/lib/TestRegister.mjs:73-78]().
2.  **API Tests**: Executed directly as functions to validate the Node.js wrapper logic [tests/lib/TestRegister.mjs:166-167]().

It includes a progress reporting system using `cli-progress` to provide feedback during long test runs [tests/lib/TestRegister.mjs:182-202]().

**Sources:** [tests/lib/TestRegister.mjs:23-178](), [tests/operations/index.mjs:17-215]()

## Browser Testing with Nightwatch.js

The browser testing framework uses Nightwatch.js to perform end-to-end (E2E) testing of the web interface. This ensures that UI components like CodeMirror, the recipe builder, and the input/output panes function correctly in a real browser environment [package.json:82, 202-203]().

For details, see [Browser Testing](#5.3).

### UI Test Execution
Browser tests are typically run via Grunt tasks which spin up a local server before executing the Nightwatch suite [Gruntfile.js:47-49]().

**Sources:** [package.json:202-203](), [Gruntfile.js:47-49]()

## Build System Integration

The testing architecture is tightly coupled with the Grunt-based build system. Grunt tasks are used to generate configuration files required for testing and to manage the execution of different test suites [Gruntfile.js:41-54]().

| Grunt Task | Purpose |
|---|---|
| `configTests` | Prepares configuration files for Node and Operation tests [Gruntfile.js:41-45]() |
| `testui` | Runs UI tests using `connect` and `browserTests` [Gruntfile.js:47-49]() |
| `testnodeconsumer` | Validates that the build works when imported as CJS or ESM [Gruntfile.js:51-53]() |

**Sources:** [Gruntfile.js:41-53](), [package.json:198-204]()

---

