<!-- source: DeepWiki mcp.deepwiki.com · repo AssemblyScript/assemblyscript · page 7 Testing Framework · fetched 2026-11-17 -->

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.c8rc.json](.c8rc.json)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [cli/index.d.ts](cli/index.d.ts)
- [dist/asc.d.ts](dist/asc.d.ts)
- [dist/assemblyscript.d.ts](dist/assemblyscript.d.ts)
- [dist/transform.cjs](dist/transform.cjs)
- [dist/transform.d.ts](dist/transform.d.ts)
- [dist/transform.js](dist/transform.js)
- [scripts/build-dts.js](scripts/build-dts.js)
- [src/tsconfig.json](src/tsconfig.json)
- [tests/README.md](tests/README.md)
- [tests/compiler.js](tests/compiler.js)
- [tests/parser.js](tests/parser.js)
- [tests/tokenizer.js](tests/tokenizer.js)

</details>



## Purpose and Scope

The AssemblyScript Testing Framework provides a comprehensive suite of tools and utilities for testing various aspects of the AssemblyScript compiler, parser, standard library, and runtime components. This document describes the testing infrastructure, how to run tests, and how to create or update test cases.

The framework spans several types of tests, from parser validation to full compiler tests with WebAssembly instantiation, and includes integration with the continuous integration (CI) pipeline via GitHub Actions.

## Overview of the Testing Infrastructure

The AssemblyScript testing infrastructure consists of several specialized test runners, test directories, and CI workflows that validate different aspects of the codebase.

```mermaid
flowchart TD
    subgraph "Testing Framework"
        TestRunners["Test Runners"]
        TestSuites["Test Suites"]
        CIIntegration["CI Integration"]
        Fixtures["Test Fixtures"]
    end

    subgraph "Test Runners"
        CompilerRunner["compiler.js"]
        ParserRunner["parser.js"]
        TokenizerRunner["tokenizer.js"]
    end

    subgraph "Test Suites"
        ParserTests["Parser Tests"]
        CompilerTests["Compiler Tests"]
        BootstrapTests["Bootstrap Tests"]
        FeatureTests["Feature Tests"]
        RuntimeTests["Runtime Tests"]
        LoaderTests["Loader Tests"]
    end

    subgraph "CI Integration"
        TestWorkflow["test.yml"]
        PublishWorkflow["publish.yml"]
    end

    TestRunners --> TestSuites
    TestSuites --> Fixtures
    TestSuites --> CIIntegration
```

Sources: [tests/compiler.js:1-15](), [tests/parser.js:1-10](), [tests/tokenizer.js:1-5](), [.github/workflows/test.yml:1-10](), [.github/workflows/publish.yml:1-10]()

## Test Directories and Organization

The tests are organized into specific directories based on their purpose:

| Directory | Purpose |
|-----------|---------|
| `tests/parser` | Parser tests that validate syntax parsing and AST generation |
| `tests/compiler` | Compiler tests that validate the entire compilation pipeline |
| `tests/compiler/std` | Standard library tests |
| `tests/allocators` | Memory allocator tests |

Each test consists of a source file (typically a `.ts` file) and one or more fixture files that contain the expected output from the compiler or parser.

Sources: [tests/README.md:1-62]()

## Compiler Tests

Compiler tests form the backbone of the testing framework. They validate the entire compilation pipeline from source code to WebAssembly, as well as runtime behavior.

### How Compiler Tests Work

```mermaid
flowchart TD
    SourceFile["Test Source (.ts)"] --> ParseAndCompile["asc.compileString()"]
    ParseAndCompile --> DebugMode["Debug Mode Compilation"]
    ParseAndCompile --> ReleaseMode["Release Mode Compilation"]
    
    DebugMode --> GenerateDebugOutputs["Generate Debug Outputs\n(.wat, .js, .d.ts)"]
    ReleaseMode --> GenerateReleaseOutputs["Generate Release Outputs\n(.wat, .js, .d.ts)"]
    
    GenerateDebugOutputs --> CompareDebugFixtures["Compare with Debug Fixtures"]
    GenerateReleaseOutputs --> CompareReleaseFixtures["Compare with Release Fixtures"]
    
    CompareDebugFixtures --> InstantiateDebug["Instantiate Debug WebAssembly"]
    CompareReleaseFixtures --> InstantiateRelease["Instantiate Release WebAssembly"]
    
    InstantiateDebug --> RunDebugTests["Run Debug Tests"]
    InstantiateRelease --> RunReleaseTests["Run Release Tests"]
    
    RunDebugTests --> ReportResults["Report Test Results"]
    RunReleaseTests --> ReportResults
```

Sources: [tests/compiler.js:130-156](), [tests/compiler.js:168-213]()

The compiler test runner `tests/compiler.js`:

1. Takes a `.ts` source file as input [tests/compiler.js:86-98]().
2. Compiles it using the `asc` API in both debug and release modes [tests/compiler.js:130-140]().
3. Generates WebAssembly text format (`.wat`), JavaScript bindings (`.js`), and TypeScript definitions (`.d.ts`) files [tests/compiler.js:168-183]().
4. Compares these outputs with expected fixtures using a diff utility [tests/compiler.js:187-210]().
5. Instantiates the WebAssembly modules to verify runtime behavior [tests/README.md:67-69]().
6. Reports success or failure [tests/compiler.js:115-122]().

Each test can include a configuration file (`.json`) that specifies custom compiler flags or expected error messages [tests/compiler.js:133-134](). Tests can also include a companion `.js` file with `preInstantiate` and `postInstantiate` hooks to set up the testing environment [tests/README.md:78-89]().

### Running Compiler Tests

To run all compiler tests:

```bash
npm run test:compiler
```

To run a specific test:

```bash
npm run test:compiler -- testNameWithoutTs
```

To create or update fixtures:

```bash
npm run test:compiler -- --create
```

Sources: [tests/README.md:90-112]()

## Parser Tests

Parser tests focus on validating the parser's ability to correctly parse AssemblyScript syntax and generate the appropriate AST.

```mermaid
flowchart TD
    SourceFile["Test Source (.ts)"] --> Parser["parser.parseFile()"]
    Parser --> GenerateAST["Program.sources"]
    GenerateAST --> SerializeAST["ASTBuilder.build()"]
    SerializeAST --> AppendDiagnostics["Append diagnostics"]
    AppendDiagnostics --> CompareFixture["Compare with .fixture.ts"]
```

Sources: [tests/parser.js:77-81]()

The parser test runner `tests/parser.js`:

1. Takes a `.ts` source file [tests/parser.js:45-54]().
2. Passes it through the `Parser` class [tests/parser.js:78-79]().
3. Re-serializes the AST back to source code using `ASTBuilder` [tests/parser.js:80]().
4. Appends any parser diagnostics (warnings, errors) as comments [tests/parser.js:81]().
5. Compares the result with the expected fixture (`.fixture.ts` file) [tests/parser.js:88-96]().

Sources: [tests/parser.js:63-101]()

### Running Parser Tests

To run all parser tests:

```bash
npm run test:parser
```

To create or update fixtures:

```bash
npm run test:parser -- --create
```

Sources: [tests/README.md:34-56]()

## CI/CD Integration

The testing framework is integrated with GitHub Actions to run tests automatically on pull requests and pushes to the main branch.

```mermaid
flowchart TD
    PR["Pull Request"] --> TestWorkflow["test.yml"]
    Push["Push to main"] --> TestWorkflow
    TestWorkflow --> Check["Check Step"]
    Check --> CompilerTests["Compiler (ubuntu, macos, windows)"]
    Check --> BootstrapTests["Bootstrap (debug, release)"]
    Check --> FeatureTests["Features (threads, gc, etc)"]
    Check --> RuntimeTests["Runtimes (allocators)"]
    Check --> LoaderTests["Loader"]
    Check --> CoverageTests["Coverage"]
    
    Push --> PublishWorkflow["publish.yml"]
    PublishWorkflow --> BuildPackages["Build & Test"]
    BuildPackages --> PublishNPM["aspublish"]
```

Sources: [.github/workflows/test.yml:10-145](), [.github/workflows/publish.yml:9-65]()

The CI pipeline includes several specialized jobs:

1. **Check**: Ensures distribution files in `dist/` aren't modified directly in PRs [.github/workflows/test.yml:11-25]().
2. **Compiler**: Runs compiler tests on multiple OS and Node.js versions [.github/workflows/test.yml:26-46]().
3. **Bootstrap**: Ensures the compiler can compile itself (self-hosting) using `build/assemblyscript.target-bootstrap.js` [.github/workflows/test.yml:47-70]().
4. **Features**: Tests experimental features like `threads`, `reference-types`, and `gc` [.github/workflows/test.yml:71-86]().
5. **Runtimes**: Tests different memory allocators (default vs stub) [.github/workflows/test.yml:87-111]().
6. **Loader**: Tests the WebAssembly loader library in `lib/loader` [.github/workflows/test.yml:112-129]().
7. **Coverage**: Collects code coverage information using `c8` [.github/workflows/test.yml:130-145]().

Sources: [.github/workflows/test.yml:1-147]()

## Advanced Testing Features

### Parallel Test Execution

The compiler test runner supports parallel execution to speed up testing on multi-core systems using the `cluster` module.

```bash
npm run test:compiler -- --parallel
```

Sources: [tests/compiler.js:51-55]()

### Memory Tracking and Rtrace

The test framework includes memory tracking capabilities via the `Rtrace` utility in `lib/rtrace`, which can detect memory leaks and track allocations during test execution.

Sources: [tests/compiler.js:13](), [tests/compiler.js:46-50]()

### Testing Experimental Features

Experimental features can be tested by setting the `ASC_FEATURES` environment variable to a comma-separated list of feature names.

```bash
ASC_FEATURES="threads,reference-types,gc,exception-handling" npm run test:compiler ...
```

Sources: [tests/compiler.js:80-81](), [.github/workflows/test.yml:83-84]()

For more details on specific feature testing, see [SIMD Support and Testing](#7.1).

## Code Coverage

Code coverage is measured using the `c8` tool. The coverage reports help identify untested code paths within the compiler.

To generate a coverage report:

```bash
npm run coverage
```

Sources: [tests/README.md:119-129](), [.github/workflows/test.yml:144-146]()

## Sub-topics

- [SIMD Support and Testing](#7.1) — Document the SIMD capabilities and how they're tested. Covers v128 operations, relaxed SIMD, and experimental WebAssembly feature flags.
- [String Encoding and Function Expression Tests](#7.2) — Explain the tests for string encoding, case mapping, and function expressions. Covers string encoding fixtures, case mapping tests, and the parser test suite.

---

