<!-- source: DeepWiki mcp.deepwiki.com · repo echo094/decode-js · page 5 Testing Framework · fetched 2026-11-16 -->

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/helper.js](test/helper.js)
- [vitest.config.js](vitest.config.js)

</details>



This document describes the testing framework in the decode-js repository for validating the JavaScript deobfuscation functionality. The primary focus is on testing Abstract Syntax Tree (AST) visitors that perform code transformations during the deobfuscation process.

## Overview

The decode-js project uses Vitest as its testing framework with a specialized helper utility for testing AST visitors. This approach ensures that each deobfuscation transformation produces the expected clean JavaScript output.

```mermaid
flowchart TD
    subgraph "Testing System Components"
        VitestConfig["vitest.config.js"]
        HelperJS["test/helper.js"]
        VisitorTests["Visitor Test Files (.test.js)"]
        InputFiles["Input Files (.js)"]
        ExpectedFiles["Expected Files (.fix.js)"]
    end
    
    subgraph "External Dependencies"
        BabelParser["@babel/parser"]
        BabelTraverse["@babel/traverse"]
        BabelGenerator["@babel/generator"]
        VitestFramework["Vitest Framework"]
    end
    
    subgraph "Under Test"
        Visitors["AST Visitors"]
    end
    
    VitestConfig --> VitestFramework
    VisitorTests --> HelperJS
    VisitorTests --> VitestFramework
    InputFiles --> HelperJS
    ExpectedFiles --> HelperJS
    HelperJS --> BabelParser
    HelperJS --> BabelTraverse
    HelperJS --> BabelGenerator
    BabelTraverse --> Visitors
    Visitors --> BabelTraverse
    HelperJS --> VitestFramework
```

Sources: [vitest.config.js](), [test/helper.js]()

## Vitest Configuration

The project uses Vitest for testing, configured in `vitest.config.js` with the following settings:

1. Path aliases for simplified imports in test files:
   - `#plugin` resolves to `./src/plugin`
   - `#visitor` resolves to `./src/visitor`
   
2. Code coverage configuration:
   - Enabled by default
   - Includes all files in the `src` directory
   
3. Test behavior settings:
   - Configured to pass even when no tests are found (`passWithNoTests: true`)

Sources: [vitest.config.js:4-18]()

## Testing Helper Utility

The core of the testing approach is a helper utility defined in `test/helper.js`. This function streamlines the process of testing AST visitors by providing a standardized way to apply visitors to code and verify the results.

```mermaid
sequenceDiagram
    participant TestFile as "Test File"
    participant Helper as "test/helper.js"
    participant FileSystem as "File System"
    participant BabelParser as "@babel/parser"
    participant BabelTraverse as "@babel/traverse"
    participant BabelGenerator as "@babel/generator"
    participant Visitor as "AST Visitor"
    
    TestFile->>Helper: Call helper(visitor, fix, inputPath)
    Helper->>FileSystem: Read source code from {input}.js
    FileSystem-->>Helper: Return source code
    Helper->>BabelParser: parse(sourceCode)
    BabelParser-->>Helper: Return AST
    Helper->>BabelTraverse: traverse(ast, visitor)
    BabelTraverse->>Visitor: Visit each node
    Visitor-->>BabelTraverse: Transform nodes if needed
    BabelTraverse-->>Helper: Return modified AST
    Helper->>BabelGenerator: generate(ast).code
    BabelGenerator-->>Helper: Return generated code
    
    alt fix is true
        Helper->>FileSystem: Read expected code from {input}.fix.js
        FileSystem-->>Helper: Return expected code
        Helper->>Helper: expect(generatedCode).toBe(expectedCode)
    else fix is false
        Helper->>Helper: expect(generatedCode).toBe(sourceCode)
    end
    
    Helper-->>TestFile: Test result
```

Sources: [test/helper.js:1-17]()

### Helper Function Details

The helper function in `test/helper.js` takes three parameters:

1. `visitor`: The AST visitor object to test
2. `fix`: Boolean flag indicating whether the visitor should transform the code
3. `input`: Path to the input file (without extension)

The function performs these steps:

1. Reads the source code from `{input}.js`
2. Parses the code into an AST using `@babel/parser`
3. Applies the visitor to the AST using `@babel/traverse`
4. Generates code from the potentially modified AST
5. Performs assertions based on the `fix` flag:
   - If `fix` is `true`: Compares the generated code with the expected output in `{input}.fix.js`
   - If `fix` is `false`: Verifies the code remains unchanged after applying the visitor

Sources: [test/helper.js:7-17]()

## Testing Approach

The testing approach for visitors revolves around two key scenarios:

1. **Transformation Tests** (`fix = true`):
   - Verify that a visitor correctly transforms specific code patterns
   - Compare the transformed code against a predefined expected output

2. **No-Change Tests** (`fix = false`):
   - Ensure visitors don't modify code that doesn't match their transformation criteria
   - Verify the code remains unchanged after applying the visitor

This dual approach ensures that each visitor:
- Correctly transforms the code patterns it's designed to handle
- Doesn't inadvertently modify code it shouldn't

## Test Input and Output Files

For each test case, there are typically two files:

| File Type | Path Format | Purpose |
|-----------|-------------|---------|
| Input file | `{input}.js` | Contains JavaScript code to be processed by the visitor |
| Expected output | `{input}.fix.js` | Contains the expected JavaScript code after transformation (only needed when `fix=true`) |

The `{input}` parameter passed to the helper function determines which files are used for the test.

## Code Coverage

The Vitest configuration enables code coverage tracking for the source code. Coverage reports identify areas of the codebase that may need additional testing and help ensure thorough test coverage of the deobfuscation functionality.

```mermaid
flowchart LR
    TestRun["Test Run"] --> CoverageTracker["Coverage Tracker"]
    CoverageTracker --> SourceCode["Source Code Analysis"]
    SourceCode --> CoverageReport["Coverage Report"]
    CoverageReport --> TestGaps["Identify Test Gaps"]
    TestGaps --> NewTests["Create New Tests"]
    NewTests --> TestRun
```

Sources: [vitest.config.js:10-15]()

## Running Tests

Tests can be run using the standard Vitest commands:

```
npm test                   # Run all tests
npm test -- --watch        # Run tests in watch mode
npm test -- --coverage     # Generate coverage report
```

The coverage report will include information about statement coverage, branch coverage, function coverage, and line coverage for all files in the `src` directory.

Sources: [vitest.config.js:10-15]()

## Expected Test File Structure

Based on the helper function implementation, the typical organization for visitor tests would follow this pattern:

```
decode-js/
├── src/
│   └── visitor/
│       └── someVisitor.js       # Visitor implementation
├── test/
│   ├── helper.js                # Testing helper
│   └── fixtures/
│       └── someVisitor/
│           ├── case1.js         # Input code
│           └── case1.fix.js     # Expected output
```

This structure allows for organized testing of each visitor with multiple test cases, each with its own input and expected output files.

---

