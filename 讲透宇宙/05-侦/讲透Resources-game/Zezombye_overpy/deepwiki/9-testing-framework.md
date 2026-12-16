<!-- source: DeepWiki mcp.deepwiki.com · repo Zezombye/overpy · page 9 Testing Framework · fetched 2026-11-16 -->

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runTests.mjs](runTests.mjs)
- [src/tests/decompiler/customGameSettings.txt](src/tests/decompiler/customGameSettings.txt)
- [src/tests/decompiler/results/customGameSettings.opy](src/tests/decompiler/results/customGameSettings.opy)
- [src/tests/results/comments.txt](src/tests/results/comments.txt)

</details>



This document describes the testing framework used in OverPy to verify the correctness of the compiler and decompiler components. The framework provides automated testing capabilities to ensure that code compilation and decompilation processes produce expected outputs.

## Overview

The OverPy testing framework is designed to validate two primary functionalities:

1. **Compilation Testing**: Verifies that OverPy code is correctly compiled into Overwatch Workshop code
2. **Decompilation Testing**: Ensures Workshop code is accurately decompiled back into OverPy code

The framework follows a simple but effective pattern: it processes input files through the compiler or decompiler and compares the output against expected results stored in the repository.

```mermaid
flowchart TD
    subgraph "Testing Framework"
        direction LR
        runner["runTests.mjs"]
        compileTests["Compilation Tests"]
        decompileTests["Decompilation Tests"]
        
        runner --> compileTests
        runner --> decompileTests
        
        compileTests --> compareCompile["Compare Results"]
        decompileTests --> compareDecompile["Compare Results"]
    end
    
    subgraph "Core Components"
        compiler["compile()"]
        decompiler["decompileAllRules()"]
    end
    
    compileTests --> compiler
    compiler --> compareCompile
    decompileTests --> decompiler
    decompiler --> compareDecompile
```

Sources: [runTests.mjs:1-204]()

## Test Structure

The testing framework is organized into distinct directories for different test types:

| Test Type | Input Directory | Expected Output Directory |
|-----------|----------------|--------------------------|
| Compilation | `./src/tests/` | `./src/tests/results/` |
| Decompilation | `./src/tests/decompiler/` | `./src/tests/decompiler/results/` |

```mermaid
flowchart LR
    subgraph "Test Files Organization"
        direction TB
        tests["src/tests/"]
        resultsDir["src/tests/results/"]
        decompilerDir["src/tests/decompiler/"]
        decompilerResultsDir["src/tests/decompiler/results/"]
        
        tests --> resultsDir
        decompilerDir --> decompilerResultsDir
    end
    
    subgraph "File Types"
        opyFile[".opy files"]
        txtFile[".txt files"]
        resultOpy[".opy expected results"]
        resultTxt[".txt expected results"]
    end
    
    tests --> opyFile
    opyFile --> compile["Compile"]
    compile --> resultTxt
    resultTxt --> resultsDir
    
    decompilerDir --> txtFile
    txtFile --> decompile["Decompile"]
    decompile --> resultOpy
    resultOpy --> decompilerResultsDir
```

Sources: [runTests.mjs:61-62](), [runTests.mjs:155-156]()

## Test Runner

The test execution is handled by `runTests.mjs`, which:

1. Loads and executes all tests
2. Compares results against expected outputs
3. Displays detailed diffs for failed tests
4. Provides options to update expected results

```mermaid
flowchart TD
    start["Start runTests.mjs"]
    loadCompile["Load Compilation Tests"]
    runCompile["Run Compiler on Each Test"]
    compareCompile["Compare with Expected Results"]
    diffCompile{"Differences Found?"}
    updateCompile["Update Expected Results"]
    loadDecompile["Load Decompilation Tests"]
    runDecompile["Run Decompiler on Each Test"]
    compareDecompile["Compare with Expected Results"]
    diffDecompile{"Differences Found?"}
    updateDecompile["Update Expected Results"]
    end["End: All Tests Passed"]
    
    start --> loadCompile
    loadCompile --> runCompile
    runCompile --> compareCompile
    compareCompile --> diffCompile
    diffCompile -- "Yes" --> updateCompile
    diffCompile -- "No" --> loadDecompile
    updateCompile --> loadDecompile
    
    loadDecompile --> runDecompile
    runDecompile --> compareDecompile
    compareDecompile --> diffDecompile
    diffDecompile -- "Yes" --> updateDecompile
    diffDecompile -- "No" --> end
    updateDecompile --> end
```

Sources: [runTests.mjs:114-153](), [runTests.mjs:162-201]()

## Compilation Tests

Compilation tests verify that OverPy code (`.opy` files) is correctly transformed into Overwatch Workshop code. The test runner:

1. Loads each `.opy` file from the test directory
2. Compiles it using the `compile()` function from the OverPy compiler
3. Compares the output with the expected result stored in the results directory

If no expected result file exists, the test runner automatically creates one with the current output.

Sources: [runTests.mjs:114-152]()

## Decompilation Tests

Decompilation tests ensure that Workshop code (`.txt` files) is accurately converted back to OverPy code. The test runner:

1. Loads each `.txt` file from the decompiler test directory
2. Decompiles it using the `decompileAllRules()` function
3. Compares the output with the expected OverPy code in the decompiler results directory

As with compilation tests, if no expected result exists, one is created automatically.

Example test files include:
- Input: `src/tests/decompiler/customGameSettings.txt`
- Expected output: `src/tests/decompiler/results/customGameSettings.opy`

Sources: [runTests.mjs:162-200](), [src/tests/decompiler/customGameSettings.txt:1-66](), [src/tests/decompiler/results/customGameSettings.opy:1-47]()

## Diff Visualization

When test failures occur, the framework provides detailed difference visualization to help identify issues. The diff system:

1. Uses a custom implementation based on the `diff` package
2. Shows line numbers for context
3. Highlights added and removed content
4. Includes contextual unchanged lines around differences
5. Elides large unchanged sections for readability

```mermaid
flowchart TD
    diff["CustomDiff.diff()"]
    filterLines["Filter Differences"]
    displayContext["Add Context Lines"]
    formatOutput["Format Output:
    - Added lines in green
    - Removed lines in red
    - Context lines in grey"]
    
    diff --> filterLines
    filterLines --> displayContext
    displayContext --> formatOutput
```

Sources: [runTests.mjs:15-43](), [runTests.mjs:68-112]()

## Running Tests

To execute the test suite:

1. Ensure all dependencies are installed
2. Run the test script: `node runTests.mjs`
3. The script will:
   - Execute all compilation tests
   - Execute all decompilation tests
   - Report any differences found
   - Prompt for action when differences are detected

When differences are found, the framework presents two options:
- Continue and update the expected result (by answering "y")
- Exit with an error (by answering "n")

Sources: [runTests.mjs:145-151](), [runTests.mjs:192-198]()

## Adding New Tests

To add new tests to the framework:

1. **For Compilation Tests:**
   - Add a new `.opy` file to the `src/tests/` directory
   - Run the test framework, which will generate an expected result file

2. **For Decompilation Tests:**
   - Add a new `.txt` file with Workshop code to `src/tests/decompiler/`
   - Run the test framework to generate the expected OverPy output

The first time a test is run, the framework automatically creates the expected result file. On subsequent runs, it will compare against this file.

Sources: [runTests.mjs:129-133](), [runTests.mjs:177-181]()

## Implementation Details

The test runner is implemented as a Node.js script that imports the OverPy compiler and decompiler modules. It uses:

- The `fs` module for file operations
- The `diff` package for comparing outputs
- A custom diff implementation for better visual output
- The `readline` interface for user interaction

The core testing functions are imported from the compiled OverPy standalone module:
- `compile()`: Converts OverPy code to Workshop code
- `decompileAllRules()`: Converts Workshop code to OverPy code

Sources: [runTests.mjs:1-14]()

## Testing Custom Game Settings

The testing framework includes specialized tests for Custom Game Settings, which verify that:

1. Settings are correctly represented in the OverPy syntax
2. Settings are properly preserved during decompilation
3. The hierarchical structure of settings is maintained

Example test file formats:
- Workshop format (input): Custom game settings with hierarchical organization for lobby, modes, and hero settings
- OverPy format (expected output): The equivalent settings in OverPy syntax

Sources: [src/tests/decompiler/customGameSettings.txt:1-66](), [src/tests/decompiler/results/customGameSettings.opy:1-47]()

## Comment Preservation Testing

The framework also tests comment preservation during compilation. These tests ensure that:

1. Comments are properly maintained in the compiled output
2. Comment positioning is preserved relative to code elements
3. Multi-line comments are handled correctly

Sources: [src/tests/results/comments.txt:1-28]()

---

