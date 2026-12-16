<!-- source: DeepWiki mcp.deepwiki.com · repo ifrost/afterwriting-labs · extra page Unit Testing · fetched 2026-11-12 -->

# Unit Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- test/coverage.html
- test/integration-runner.html
- test/runner.html
- test/template/integration.test.template
- test/template/runner.template
- tools/test-runner.js

</details>



This document provides an overview of the unit testing approach in the afterwriting-labs project. It explains how unit tests are structured, how to run them, and the tools used. For information about integration testing, see [Integration Testing](#5.2.2), and for acceptance testing, see [Acceptance Testing](#5.2.3).

## Testing Framework

The afterwriting-labs project uses a comprehensive unit testing approach built around several key frameworks:

- **Mocha** - The core testing framework that provides the test structure and runner
- **Chai** - The assertion library used for test validations
- **Sinon** - Used for creating test doubles (mocks, stubs, and spies)
- **RequireJS** - Handles module loading for tests

The project implements a BDD (Behavior-Driven Development) testing style with Mocha, using `describe` and `it` blocks to organize tests in a readable, hierarchical structure.

```mermaid
graph TD
    subgraph "Testing Framework Stack"
        Mocha["Mocha - Test Runner"] --> Chai["Chai - Assertions"]
        Mocha --> Sinon["Sinon - Mocks & Stubs"]
        Mocha --> RequireJS["RequireJS - Module Loading"]
    end
    subgraph "Test Execution Environment"
        Browser["Browser Runner"] --> Mocha
        Puppeteer["Headless (Puppeteer)"] --> Browser
    end
```

Sources: [test/runner.html:10-26](), [test/integration-runner.html:9-26](), [test/coverage.html:9-26]()

## Test Runners

The project includes three different HTML-based test runners, each generated from a common template:

| Runner | File | Purpose |
|--------|------|---------|
| Unit Tests | test/runner.html | Runs standard unit tests |
| Integration Tests | test/integration-runner.html | Runs integration tests |
| Coverage | test/coverage.html | Runs tests with code coverage |

Each runner loads the necessary testing libraries and sets up the appropriate test environment before loading and executing the test specs.

```mermaid
graph TD
    subgraph "Test Runner Generation"
        Template["runner.template"] --> Generator["Grunt Build Task"]
        Generator --> UnitRunner["runner.html"]
        Generator --> IntegrationRunner["integration-runner.html"]
        Generator --> CoverageRunner["coverage.html"]
    end
    subgraph "Test Execution"
        UnitRunner --> TestExecution["Test Execution"]
        IntegrationRunner --> TestExecution
        CoverageRunner --> TestExecution
        TestExecution --> Results["Test Results"]
        CoverageRunner --> CoverageReport["Coverage Report"]
    end
```

Sources: [test/runner.html:1-44](), [test/template/runner.template:1-44](), [test/coverage.html:1-44]()

## Test Organization

Unit tests in the project are organized in a directory structure that mirrors the application structure, making it easy to locate tests for specific components:

```
test/
├── unit/
│   ├── plugin/
│   │   ├── changelog/
│   │   │   └── controller/
│   │   │       └── init-changelog-controller.test.js
│   │   └── io/
│   │       └── controller/
│   │           └── open-controller-test.js
│   └── utils/
│       ├── converter/
│       │   └── finaldraftTest.js
│       ├── fnTest.js
│       ├── helperTest.js
│       ├── print-profile-util.test.js
│       └── textstatsTest.js
```

The test files follow one of these naming conventions:
- `*.test.js` - Most modern tests use this convention
- `*Test.js` - Some older tests use this convention

Sources: [test/runner.html:37]()

## Running Unit Tests

### Browser-Based Testing

Unit tests can be run directly in a browser by opening the `test/runner.html` file. This is useful for development and debugging, as it provides an interactive interface for viewing test results.

### Headless Testing

For automated testing, the project includes a headless test runner using Puppeteer. This allows tests to be run from the command line without launching a visible browser window.

```
node tools/test-runner.js [PAGE=url] [DEBUG=true|false]
```

The test runner:
1. Launches a headless Chrome browser using Puppeteer
2. Loads the specified test page (defaults to acceptance tests)
3. Captures test results from Mocha's JSON reporter
4. Extracts and saves code coverage data if available
5. Returns an appropriate exit code based on test success or failure

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Runner as "test-runner.js"
    participant Puppeteer as "Puppeteer"
    participant Browser as "Headless Browser"
    participant Mocha as "Mocha Tests"
    
    Dev->>Runner: Execute runner
    Runner->>Puppeteer: Launch headless browser
    Puppeteer->>Browser: Load test page
    Browser->>Mocha: Initialize and run tests
    Mocha-->>Browser: Return test results (JSON)
    Browser-->>Runner: Forward test results
    Runner-->>Dev: Display results & exit code
    
    Note over Runner,Browser: Optionally saves coverage data
```

Sources: [tools/test-runner.js:1-80]()

## Writing Unit Tests

Unit tests in the project follow the BDD style with Mocha. A typical test structure looks like:

```javascript
define(['chai', 'path/to/module/being/tested'], function(chai, moduleToTest) {
    var expect = chai.expect;
    
    describe('Module name or feature', function() {
        
        beforeEach(function() {
            // Setup code that runs before each test
        });
        
        afterEach(function() {
            // Teardown code that runs after each test
        });
        
        it('should do something specific', function() {
            // Test code
            expect(moduleToTest.someFunction()).to.equal(expectedValue);
        });
        
        // More test cases...
    });
});
```

Key aspects of test files:
1. Tests use RequireJS's `define` to load dependencies
2. Chai's `expect` style assertions are commonly used
3. Tests are organized in nested `describe` blocks
4. Test setup and teardown use `beforeEach` and `afterEach` hooks

Sources: [test/runner.html:15-19]()

## Code Coverage

The project includes support for code coverage reporting through a specialized test runner (`test/coverage.html`). When tests are run with this runner, coverage data is collected and can be saved to a JSON file for further processing.

The headless test runner automatically extracts and saves coverage data when it's available:

```javascript
var coverage = await page.evaluate(() => {
    return window.__coverage__;
});

if (coverage) {
    fs.writeFileSync('coverage.json', JSON.stringify(coverage));
}
```

This coverage data can then be processed by tools like Istanbul to generate human-readable reports showing which parts of the code are covered by tests.

Sources: [tools/test-runner.js:50-56](), [test/coverage.html:15-16]()

## Test Configuration Options

The test runners can be configured through URL parameters:

- `reporter`: Specifies the Mocha reporter to use (default is the HTML reporter in browser)
- `dev=true`: Enables development mode for certain tests

When running tests headlessly, additional options are available:
- `PAGE`: The URL of the test page to run
- `DEBUG`: When set to `true`, runs tests in a visible browser window

Sources: [tools/test-runner.js:12-13](), [test/runner.html:16-19]()

---

