<!-- source: DeepWiki mcp.deepwiki.com · repo GaloisInc/grease · page 5 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [doc/dev/ghidra-script-dev.md](doc/dev/ghidra-script-dev.md)
- [ghidra_scripts/grease.py](ghidra_scripts/grease.py)
- [grease-cli/src/Grease/Profiler/EmbeddedData.hs](grease-cli/src/Grease/Profiler/EmbeddedData.hs)
- [grease-cli/tests/Main.hs](grease-cli/tests/Main.hs)
- [grease-cli/tests/llvm/branch-fresh-bytes.llvm.cbl](grease-cli/tests/llvm/branch-fresh-bytes.llvm.cbl)
- [grease-cli/tests/refine/neg/libpng-cve-2018-13785/test.c](grease-cli/tests/refine/neg/libpng-cve-2018-13785/test.c)
- [grease-cli/tests/refine/pos/user_override/shouldnt_loop.aux.cbl](grease-cli/tests/refine/pos/user_override/shouldnt_loop.aux.cbl)
- [grease-cli/tests/refine/pos/user_override/test.c](grease-cli/tests/refine/pos/user_override/test.c)
- [grease-cli/tests/test.lua](grease-cli/tests/test.lua)
- [scripts/lint/stale-todo.py](scripts/lint/stale-todo.py)
- [scripts/lint/whitespace.py](scripts/lint/whitespace.py)

</details>



This page provides a comprehensive guide for developers who want to contribute to GREASE. It covers the development environment, testing infrastructure, coding conventions, and key architectural patterns that contributors need to understand.

For specific setup instructions, see [Development Environment Setup](#5.1). For detailed information about the testing system, see [Testing Infrastructure](#5.2). For coding standards and Haskell idioms, see [Code Style and Haskell Idioms](#5.3).

## Development Workflow Overview

GREASE follows a structured development workflow with comprehensive automated testing and code quality checks. The development process emphasizes correctness, maintainability, and cross-architecture compatibility.

```mermaid
flowchart TD
    DEV["Developer"] --> BRANCH["Create Feature Branch"]
    BRANCH --> CODE["Write Code"]
    CODE --> LOCAL_TEST["Run Local Tests"]
    LOCAL_TEST --> COMMIT["Commit Changes"]
    COMMIT --> PR["Create Pull Request"]
    
    PR --> CI_CHECKS["CI Pipeline"]
    
    subgraph CI_CHECKS ["Continuous Integration"]
        LINT["Lint Checks"]
        FORMAT["Format Checks"]
        BUILD["Build Tests"]
        UNIT_TESTS["Unit Tests"]
        INTEGRATION["Integration Tests"]
    end
    
    subgraph LINT ["Linting Pipeline"]
        FOURMOLU["fourmolu (Haskell)"]
        HLINT["hlint"]
        RUFF_PYTHON["ruff (Python)"]
        SCALA_LINT["Scala Lint"]
        WHITESPACE["Whitespace Check"]
        TYPOS["Spell Check"]
        STALE_TODO["Stale TODO Check"]
    end
    
    CI_CHECKS --> REVIEW["Code Review"]
    REVIEW --> MERGE["Merge to Main"]
    
    LOCAL_TEST -->|"Failures"| CODE
    CI_CHECKS -->|"Failures"| CODE
    REVIEW -->|"Changes Requested"| CODE
```

**Development Workflow Architecture**

Sources: [.github/workflows/lint.yml:1-83](), [grease-cli/tests/Main.hs:250-265]()

## Test Infrastructure Architecture

GREASE uses a sophisticated multi-layered testing system that supports multiple architectures and input formats. The test system is designed around the `Oughta` framework for specification-based testing.

```mermaid
graph TB
    subgraph "Test Discovery"
        MAIN["Main.hs"]
        DISCOVER["discoverTests"]
        FILE_TEST["fileTest"]
    end
    
    subgraph "Test Categories"
        ARM_TESTS["arm/"]
        LLVM_TESTS["llvm/"]
        LLVM_BC_TESTS["llvm-bc/"]
        PPC32_TESTS["ppc32/"]
        PROP_TESTS["prop/"]
        REFINE_TESTS["refine/"]
        SANITY_TESTS["sanity/"]
        UX_TESTS["ux/"]
        X86_TESTS["x86/"]
    end
    
    subgraph "Test Types by Extension"
        ELF_TEST["oughtaBin (.elf)"]
        BC_TEST["oughtaBc (.bc)"]
        SEXP_TEST["oughtaSexp (.cbl)"]
    end
    
    subgraph "Test Execution"
        LUA_PRELUDE["test.lua prelude"]
        GREASE_GO["go() function"]
        CAPTURE_LOGS["withCapturedLogs"]
        SIMULATION["simulateFile"]
    end
    
    subgraph "Architecture Support"
        ARMV7["Armv7"]
        PPC32_ARCH["PPC32"] 
        X64_ARCH["X64"]
        ARCH_PARSE["parseArch"]
    end
    
    MAIN --> DISCOVER
    DISCOVER --> FILE_TEST
    
    FILE_TEST --> ELF_TEST
    FILE_TEST --> BC_TEST
    FILE_TEST --> SEXP_TEST
    
    ELF_TEST --> ARCH_PARSE
    ARCH_PARSE --> ARMV7
    ARCH_PARSE --> PPC32_ARCH
    ARCH_PARSE --> X64_ARCH
    
    BC_TEST --> LUA_PRELUDE
    SEXP_TEST --> LUA_PRELUDE
    ELF_TEST --> LUA_PRELUDE
    
    LUA_PRELUDE --> GREASE_GO
    GREASE_GO --> CAPTURE_LOGS
    CAPTURE_LOGS --> SIMULATION
    
    DISCOVER --> ARM_TESTS
    DISCOVER --> LLVM_TESTS
    DISCOVER --> LLVM_BC_TESTS
    DISCOVER --> PPC32_TESTS
    DISCOVER --> PROP_TESTS
    DISCOVER --> REFINE_TESTS
    DISCOVER --> SANITY_TESTS
    DISCOVER --> UX_TESTS
    DISCOVER --> X86_TESTS
```

**Test Infrastructure Components**

Sources: [grease-cli/tests/Main.hs:232-265](), [grease-cli/tests/Main.hs:46-68](), [grease-cli/tests/Main.hs:173-231]()

## Test File Patterns and Conventions

GREASE tests follow specific naming and annotation conventions to support multi-architecture testing and specification-driven validation.

### Architecture-Specific Test Annotations

Test files use embedded comments to specify architecture-specific behaviors and expected outcomes:

| Pattern | Purpose | Example |
|---------|---------|---------|
| `// arm: <lua_code>` | ARM-specific test expectation | `// arm: could_not_infer()` |
| `// x64: <lua_code>` | x86-64 specific expectation | `// x64: ok()` |
| `// ppc32: <lua_code>` | PowerPC 32-bit expectation | `// ppc32: must_fail()` |
| `// all: <lua_code>` | Cross-architecture expectation | `// all: flags {"--symbol", "test"}` |
| `;; <lua_code>` | S-expression test directive | `;; go(prog)` |
| `/// <lua_code>` | LLVM bitcode test directive | `/// check "Expected output"` |

### Test Specification Language

The Lua test prelude provides a domain-specific language for specifying expected GREASE behaviors:

```lua
function ok() check 'All goals passed' end
function could_not_infer() check 'Possible bug(s)' end  
function must_fail() check 'Likely bug: unavoidable error' end
function req_failed() check 'One or more assertions failed' end
function uninit_stack() check 'Likely bug: uninitialized stack read' end
```

Sources: [grease-cli/tests/test.lua:1-17](), [grease-cli/tests/Main.hs:188-192]()

## Code Quality and Linting Pipeline

GREASE maintains high code quality through a comprehensive linting pipeline that checks multiple languages and aspects of the codebase.

```mermaid
flowchart LR
    subgraph "Haskell Quality"
        FOURMOLU["fourmolu<br/>Code Formatting"]
        HLINT["hlint<br/>Static Analysis"]
    end
    
    subgraph "Python Quality"  
        RUFF_CHECK["ruff check<br/>Linting"]
        RUFF_FORMAT["ruff format<br/>Formatting"]
    end
    
    subgraph "Scala Quality"
        SPOTLESS["spotlessCheck<br/>Ghidra Plugin"]
    end
    
    subgraph "General Quality"
        WHITESPACE["whitespace.py<br/>Trailing Whitespace"]
        TYPOS["typos<br/>Spell Check"]
        STALE_TODO["stale-todo.py<br/>Issue Tracking"]
    end
    
    subgraph "Target Files"
        HASKELL_SRC["grease*/**/*.hs"]
        PYTHON_SCRIPTS["scripts/lint/<br/>ghidra_scripts"]
        SCALA_PLUGIN["ghidra-plugin"]
        DOCS["doc/**/*.md"]
    end
    
    FOURMOLU --> HASKELL_SRC
    HLINT --> HASKELL_SRC
    RUFF_CHECK --> PYTHON_SCRIPTS
    RUFF_FORMAT --> PYTHON_SCRIPTS
    SPOTLESS --> SCALA_PLUGIN
    WHITESPACE --> HASKELL_SRC
    WHITESPACE --> DOCS
    TYPOS --> DOCS
    STALE_TODO --> HASKELL_SRC
```

**Code Quality Pipeline**

Sources: [.github/workflows/lint.yml:23-82](), [scripts/lint/whitespace.py:1-36](), [scripts/lint/stale-todo.py:1-56]()

## Ghidra Integration Development

GREASE includes a sophisticated Ghidra plugin that requires special development considerations for Python scripting within the Ghidra environment.

### Development Environment for Ghidra Scripts

The Ghidra script development supports type checking and autocomplete through Python stubs:

```python
# Type checking setup for Ghidra environment
try:
    import typing
except ImportError:
    # Handle Jython environment where typing may not be available
    class FakeObj:
        TYPE_CHECKING = False
    typing = FakeObj()

if typing.TYPE_CHECKING:
    from ghidra.ghidra_builtins import *  # type: ignore
```

### Ghidra Script Architecture

The GREASE Ghidra plugin follows a structured architecture for binary analysis integration:

```mermaid
graph TB
    subgraph "User Interface"
        FUNCTION_SELECT["userSelectedFunctions()"]
        CONFIG_DIALOG["Configuration Dialogs"]
        PROGRESS_DISPLAY["Progress Display"]
    end
    
    subgraph "GREASE Integration"
        EXECUTE_GREASE["executeGrease()"]
        RUN_GREASE["runGrease()"] 
        GREASE_BIN["GREASE Binary"]
    end
    
    subgraph "Address Translation"
        GHIDRA_TO_GREASE["ghidraAddressToGreaseOffset()"]
        GREASE_TO_GHIDRA["greaseOffsetToGhidraAddress()"]
        PARSE_LOCATION["parseGreaseLocation()"]
    end
    
    subgraph "Result Processing"
        PARSE_RESULTS["parseGreaseResults()"]
        RESULT_CLASSES["GreaseResult Classes"]
        RENDER_GHIDRA["renderInGhidra()"]
    end
    
    subgraph "Ghidra Integration"
        BOOKMARKS["addBookmark()"]
        COMMENTS["addPlateComment()<br/>addPreComment()"]
        COLORS["setBackgroundColor()"]
    end
    
    FUNCTION_SELECT --> RUN_GREASE
    CONFIG_DIALOG --> EXECUTE_GREASE
    RUN_GREASE --> GHIDRA_TO_GREASE
    RUN_GREASE --> EXECUTE_GREASE
    EXECUTE_GREASE --> GREASE_BIN
    
    GREASE_BIN --> PARSE_RESULTS
    PARSE_RESULTS --> GREASE_TO_GHIDRA
    GREASE_TO_GHIDRA --> PARSE_LOCATION
    
    PARSE_RESULTS --> RESULT_CLASSES
    RESULT_CLASSES --> RENDER_GHIDRA
    RENDER_GHIDRA --> BOOKMARKS
    RENDER_GHIDRA --> COMMENTS  
    RENDER_GHIDRA --> COLORS
```

**Ghidra Integration Architecture**

Sources: [ghidra_scripts/grease.py:805-917](), [ghidra_scripts/grease.py:112-155](), [ghidra_scripts/grease.py:583-614]()

## Development File Organization

Understanding GREASE's file organization is crucial for effective development. The codebase follows a modular structure with clear separation of concerns.

### Template Haskell and Embedded Resources

GREASE uses Template Haskell to embed static resources at compile time, particularly for the profiler UI:

```haskell
-- Embedded profiler data files
profilerDataFiles :: [(FilePath, ByteString)]
profilerDataFiles =
  let cssFiles = map (first ("css" </>)) ($(makeRelativeToProject (profilerDir </> "css") >>= embedDir))
      jsFiles = map (first ("js" </>)) ($(makeRelativeToProject (profilerDir </> "js") >>= embedDir))
      -- ...
```

This pattern allows GREASE to bundle web assets for the profiler interface directly into the binary, avoiding runtime file dependencies.

### Test Auxiliary Files

Tests often require auxiliary files for overrides and configuration:

| File Pattern | Purpose | Example |
|--------------|---------|---------|
| `*.aux.cbl` | S-expression overrides | `shouldnt_loop.aux.cbl` |
| `*.aux.yaml` | YAML configuration | Override configurations |
| `extra/` | Supporting test data | Binary files, inputs |

Sources: [grease-cli/src/Grease/Profiler/EmbeddedData.hs:19-26](), [grease-cli/tests/refine/pos/user_override/shouldnt_loop.aux.cbl:1-6](), [grease-cli/tests/Main.hs:238-240]()

## Common Development Patterns

### Test-Driven Development

GREASE development follows test-driven patterns where new features are accompanied by comprehensive tests across supported architectures:

1. **Multi-Architecture Testing**: Each feature must work across ARM, x86-64, and PowerPC architectures
2. **Specification-Based Testing**: Tests specify expected behaviors using Lua predicates
3. **Regression Testing**: Bug fixes include reproduction test cases
4. **Override Testing**: Function override mechanisms are thoroughly tested

### Error Handling and Diagnostics

GREASE emphasizes comprehensive error reporting and diagnostics:

```haskell
-- Diagnostic capture pattern
withCapturedLogs :: (GreaseLogAction -> IO ()) -> IO Text.Text
withCapturedLogs withLogAction = do
  logRef <- IORef.newIORef []
  withLogAction (capture logRef)
  logs <- List.reverse <$> IORef.readIORef logRef
  let logTxt = Text.unlines (map (Text.pack . show . PP.pretty) logs)
  pure logTxt
```

### Integration Testing

Complex integration tests verify end-to-end functionality:

- **Binary Analysis**: Real-world binaries with known vulnerabilities
- **Override Systems**: Custom function models and their interactions  
- **Refinement Loops**: Iterative precondition discovery
- **Architecture-Specific Semantics**: Platform-dependent behaviors

Sources: [grease-cli/tests/Main.hs:77-86](), [grease-cli/tests/refine/neg/libpng-cve-2018-13785/test.c:1-201](), [grease-cli/tests/refine/pos/user_override/test.c:1-15]()

---

