<!-- source: DeepWiki mcp.deepwiki.com · repo nim-lang/Nim · page 4 Build System and Tools · fetched 2026-11-17 -->

# Build System and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/docgen.nim](compiler/docgen.nim)
- [compiler/prefixmatches.nim](compiler/prefixmatches.nim)
- [config/nimdoc.tex.cfg](config/nimdoc.tex.cfg)
- [doc/keywords.txt](doc/keywords.txt)
- [doc/nimdoc.css](doc/nimdoc.css)
- [koch.nim](koch.nim)
- [lib/js/jsre.nim](lib/js/jsre.nim)
- [lib/packages/docutils/highlite.nim](lib/packages/docutils/highlite.nim)
- [lib/packages/docutils/rst.nim](lib/packages/docutils/rst.nim)
- [lib/packages/docutils/rstast.nim](lib/packages/docutils/rstast.nim)
- [lib/packages/docutils/rstgen.nim](lib/packages/docutils/rstgen.nim)
- [lib/std/jsfetch.nim](lib/std/jsfetch.nim)
- [lib/std/jsformdata.nim](lib/std/jsformdata.nim)
- [lib/std/jsheaders.nim](lib/std/jsheaders.nim)
- [lib/std/sha1.nim](lib/std/sha1.nim)
- [nimdoc/testproject/expected/nimdoc.out.css](nimdoc/testproject/expected/nimdoc.out.css)
- [tests/compiler/tint128.nim](tests/compiler/tint128.nim)
- [tests/compiler/tnimblecmd.nim](tests/compiler/tnimblecmd.nim)
- [tests/compiler/tpathutils.nim](tests/compiler/tpathutils.nim)
- [tests/stdlib/thighlite.nim](tests/stdlib/thighlite.nim)
- [tests/stdlib/trst.nim](tests/stdlib/trst.nim)
- [tests/stdlib/trstgen.nim](tests/stdlib/trstgen.nim)
- [tools/dochack/dochack.nim](tools/dochack/dochack.nim)
- [tools/dochack/fuzzysearch.nim](tools/dochack/fuzzysearch.nim)
- [tools/kochdocs.nim](tools/kochdocs.nim)

</details>



This page documents Nim's build system and development infrastructure. The build system centers on Koch, a maintenance program that orchestrates compiler bootstrapping, tool building, documentation generation, and testing. This infrastructure enables both Nim's own development and provides tools for application developers.

## Koch Build System

Koch (`koch.nim`) is the central orchestration tool for Nim's build system. It provides a command-based interface for bootstrapping the compiler, building tools, generating documentation, running tests, and creating distribution packages.

### Core Commands

| Command | Description |
|---------|-------------|
| `boot [options]` | Bootstraps the compiler with given command line options |
| `distrohelper [bindir]` | Helper for distribution packagers |
| `tools` | Builds Nim-related tools (Nimble, Atlas, etc.) |
| `toolsNoExternal` | Builds internal tools only (no network required) |
| `nimble` | Builds the Nimble package manager |
| `atlas` | Builds the Atlas dependency resolver |
| `checksums` | Installs the checksums dependency |
| `docs [options]` | Generates the full documentation |
| `csource -d:danger` | Builds the C sources for installation |
| `zip` / `xz` / `nsis` | Builds installation packages |
| `tests [options]` | Runs the test suite |
| `runCI` | Runs continuous integration workflow |

Sources: [koch.nim:56-111]()

### Compiler Bootstrap Process

The `boot` command performs a multi-stage bootstrap to build the compiler from source. The process is designed to verify reproducibility and correctness:

**Bootstrap Stages:**

```mermaid
graph LR
    Start["findStartNim"]
    Nim0["Initial Nim Compiler"]
    Nim1["nim1.exe"]
    Nim2["nim2.exe"]
    Nim3["nim3.exe"]
    Verify["Verify nim2 == nim3"]
    Final["bin/nim"]
    
    Start -->|"Find existing nim or build from C sources"| Nim0
    Nim0 -->|"Stage 1"| Nim1
    Nim1 -->|"Stage 2"| Nim2
    Nim2 -->|"Stage 3"| Nim3
    Nim3 --> Verify
    Verify -->|"Success"| Final
```

**Stage 1:** The initial compiler (found via `findStartNim`) builds `nim1.exe` from `compiler/nim.nim`. This uses `--skipUserCfg --skipParentCfg -d:nimKochBootstrap` to prevent configuration issues.

**Stage 2:** `nim1.exe` builds `nim2.exe` with the same source. This produces a fully functional compiler.

**Stage 3:** `nim2.exe` builds `nim3.exe`. If `nim2.exe` and `nim3.exe` are identical (byte-for-byte), the bootstrap is successful, proving the compiler can rebuild itself reproducibly.

The `--skipIntegrityCheck` flag reduces this to two iterations for faster development builds.

Sources: [koch.nim:316-402]()

### External Dependencies Management

Koch manages external tool dependencies with version control. Each tool can be built from either stable commit hashes or bleeding-edge HEAD:

```mermaid
graph TD
    KochTools["koch tools"]
    Latest{{"--latest flag?"}}
    
    Nimble["bundleNimbleExe"]
    Atlas["bundleAtlasExe"]
    Checksums["bundleChecksums"]
    
    StableCommits["Stable Commits"]
    HeadCommits["HEAD Commits"]
    
    NimbleCommit["NimbleStableCommit"]
    AtlasCommit["AtlasStableCommit"]
    ChecksumsCommit["ChecksumsStableCommit"]
    
    KochTools --> Latest
    Latest -->|"No"| StableCommits
    Latest -->|"Yes"| HeadCommits
    
    StableCommits --> Nimble
    StableCommits --> Atlas
    StableCommits --> Checksums
    
    Nimble --> NimbleCommit
    Atlas --> AtlasCommit
    Checksums --> ChecksumsCommit
```

**Stable Commits** (default):
- `NimbleStableCommit`: Pinned version for reproducible builds
- `AtlasStableCommit`: Pinned version for Atlas
- `ChecksumsStableCommit`: Pinned version for checksums library
- `SatStableCommit`: Pinned version for SAT solver (used by Atlas)

**Tool Building Process:**
1. Clone repository at specified commit via `cloneDependency` from `tools/deps.nim`
2. Update git submodules if needed via `updateSubmodules`
3. Compile with `--noNimblePath` to avoid interference from installed packages
4. Output executable to `bin/` directory

Sources: [koch.nim:12-22](), [koch.nim:163-195](), [tools/deps.nim]()

### CI Workflow

The `runCI` command orchestrates the complete continuous integration workflow:

```mermaid
graph TD
    RunCI["runCI command"]
    Boot["Boot compiler with ORC"]
    BuildTools["Build development tools"]
    InstallDeps["Install package dependencies"]
    Tests["Run test suite"]
    
    TestCategories["Test Categories"]
    Stdlib["stdlib tests"]
    Async["async tests"]
    ARC["arc/orc tests"]
    Destructor["destructor tests"]
    Nimble["nimble-packages tests"]
    
    RunCI --> Boot
    Boot --> BuildTools
    BuildTools --> InstallDeps
    InstallDeps --> Tests
    Tests --> TestCategories
    
    TestCategories --> Stdlib
    TestCategories --> Async
    TestCategories --> ARC
    TestCategories --> Destructor
    TestCategories --> Nimble
```

**CI Steps:**
1. Bootstrap compiler with `-d:release -d:nimStrictMode --lib:lib` using ORC memory management
2. Build development tools (Nimble, Atlas, Testament)
3. Install required packages (e.g., `smtp` for testing)
4. Run comprehensive test suite using Testament with batching for parallelization
5. Test compiler with `-d:nimHasLibFFI` to verify FFI support
6. Run specialized tests (nimdoc, rst2html, nimpretty, nimsuggest)
7. Verify bootstrap with refc memory management for compatibility

Sources: [koch.nim:590-652]()

### Distribution Building

Koch provides commands to create distribution packages:

**`csource` command:** Generates C source files from the Nim compiler using the `niminst` tool, enabling bootstrapping on systems without an existing Nim compiler.

**`zip` / `xz` commands:** Create compressed archives containing:
- Compiled Nim compiler
- Development tools (Nimble, Atlas, Nimsuggest, Nimpretty)
- Standard library
- Documentation
- C sources for bootstrapping

**`nsis` command:** Generates Windows installers using NSIS (Nullsoft Scriptable Install System).

These commands ensure the packages are clean (via `ensureCleanGit`) and bundle all necessary components with stable versions of external tools.

Sources: [koch.nim:153-157](), [koch.nim:221-289]()

## Testing Infrastructure

Testament is Nim's test runner, responsible for executing the compiler and standard library test suites. It is built by Koch and invoked via the `tests` command or directly as an executable.

### Test Execution

Testament can be invoked in several ways:

```mermaid
graph LR
    Koch["koch tests"]
    Direct["testament/testament.exe"]
    
    Pattern["pattern <glob>"]
    Category["category <name>"]
    All["all"]
    Single["<filename>"]
    
    Koch --> Testament
    Direct --> Testament
    
    Testament["Testament Test Runner"]
    
    Testament --> Pattern
    Testament --> Category
    Testament --> All
    Testament --> Single
```

**Common invocation patterns:**
- `koch tests all` - Run all tests
- `koch tests cat async` - Run tests in async category
- `testament pattern "tests/stdlib/t*.nim"` - Run tests matching pattern
- `testament tests/stdlib/tos.nim` - Run single test

Sources: [koch.nim:495-503]()

### Test Categories

Tests are organized into category directories under `tests/`:

```mermaid
graph TD
    TestsDir["tests/"]
    
    Stdlib["stdlib/"]
    Async["async/"]
    ARC["arc/"]
    Destructor["destructor/"]
    GC["gc/"]
    JS["js/"]
    Threads["threads/"]
    Manyloc["manyloc/"]
    NimblePackages["nimble-packages/"]
    
    TestsDir --> Stdlib
    TestsDir --> Async
    TestsDir --> ARC
    TestsDir --> Destructor
    TestsDir --> GC
    TestsDir --> JS
    TestsDir --> Threads
    TestsDir --> Manyloc
    TestsDir --> NimblePackages
```

**Key Categories:**
- `stdlib/` - Standard library tests
- `async/` - Asynchronous I/O tests
- `arc/` - ARC/ORC memory management tests
- `destructor/` - Destructor injection tests
- `gc/` - Garbage collector tests
- `js/` - JavaScript backend tests
- `threads/` - Threading and concurrency tests
- `manyloc/` - Large codebase tests
- `nimble-packages/` - Tests for important Nimble packages

Sources: [koch.nim:608-629]()

### Test Specifications

Each test file contains a specification block that defines expected behavior:

```nim
discard """
  action: run          # run/compile/reject
  output: "expected"   # expected stdout
  exitcode: 0          # expected exit code
  matrix: "--mm:refc; --mm:orc"  # test with different options
  targets: "c cpp js"  # compilation targets
"""
```

**Test Actions:**
- `run` - Compile and execute, verify output
- `compile` - Compile only, verify successful compilation
- `reject` - Verify compilation fails with expected error

**Output Verification:**
- Exact match against `output` field
- Substring match with `outputsub`
- Pattern match with regular expressions

Sources: [testament/specs.nim]()

### Test Execution Flow

**Test Process:**

```mermaid
graph TD
    TestFile["Test File"]
    ParseSpec["parseSpec"]
    PrepareTest["prepareTestCmd"]
    RunCompiler["Execute Nim Compiler"]
    RunExecutable["Execute Generated Binary"]
    CompareOutput["compareOutputs"]
    RecordResult["Record Pass/Fail"]
    
    TestFile --> ParseSpec
    ParseSpec --> PrepareTest
    PrepareTest --> RunCompiler
    RunCompiler -->|"action: run"| RunExecutable
    RunCompiler -->|"action: compile"| CompareOutput
    RunExecutable --> CompareOutput
    CompareOutput --> RecordResult
```

**Batching:** Testament supports test batching via `--batch:N` to run N tests in parallel, significantly speeding up test execution in CI.

**Special Testing Features:**
- Remote networking can be enabled via `NIM_TESTAMENT_REMOTE_NETWORKING=1`
- Tests can be filtered by category, pattern, or explicit file list
- HTML reports can be generated for test results
- Valgrind integration for memory testing

Sources: [koch.nim:495-503](), [koch.nim:608-629]()

## Documentation Generator

Nim's documentation system processes Nim source files and reStructuredText/Markdown documents into HTML or LaTeX output. The system is invoked via `koch docs` and consists of several integrated components.

### Architecture

**Documentation Generation Pipeline:**

```mermaid
graph TD
    KochDocs["koch docs"]
    
    BuildJS["buildJS"]
    DocHackJS["dochack.js"]
    
    BuildDoc["buildDoc"]
    BuildDocPackages["buildDocPackages"]
    BuildDocSamples["buildDocSamples"]
    
    NimDoc["nim doc"]
    NimMd2Html["nim md2html"]
    NimBuildIndex["nim buildIndex"]
    
    DocGen["compiler/docgen.nim"]
    RstParse["rst.rstParse"]
    RstGen["rstgen.renderRstToOut"]
    Highlite["highlite.nim"]
    
    HTMLFiles["HTML Files"]
    IdxFiles[".idx Files"]
    TheIndex["theindex.html"]
    
    KochDocs --> BuildJS
    BuildJS --> DocHackJS
    
    KochDocs --> BuildDoc
    KochDocs --> BuildDocPackages
    KochDocs --> BuildDocSamples
    
    BuildDoc --> NimDoc
    BuildDoc --> NimMd2Html
    NimDoc --> DocGen
    NimMd2Html --> DocGen
    
    DocGen --> RstParse
    RstParse --> RstGen
    DocGen --> Highlite
    
    RstGen --> HTMLFiles
    DocGen --> IdxFiles
    
    BuildDoc --> NimBuildIndex
    IdxFiles --> NimBuildIndex
    NimBuildIndex --> TheIndex
```

Sources: [tools/kochdocs.nim:349-390]()

### Core Components

**`compiler/docgen.nim`:** The main documentation generator that orchestrates the documentation process. Key responsibilities:

- Extracts doc comments from Nim AST nodes via `genComment` and `genRecComment`
- Processes `runnableExamples` blocks by extracting code and preparing it for execution
- Generates HTML anchors and cross-references
- Maintains a symbol table (`seenSymbols`) to avoid duplicate entries
- Creates `.idx` index files for search functionality
- Handles module imports and cross-module references

**`packages/docutils/rst.nim`:** RST and Markdown parser that converts markup text into an AST:

- Supports both reStructuredText and Markdown syntax (configurable via `RstParseOptions`)
- Parses directives (e.g., `.. code-block::`, `.. image::`)
- Handles inline markup (emphasis, code literals, hyperlinks)
- Processes footnotes, citations, and references
- Builds table of contents from headings

**`packages/docutils/rstgen.nim`:** Renders RST AST to HTML or LaTeX:

- Traverses RST AST and generates output via `renderRstToOut`
- Applies syntax highlighting to code blocks
- Generates HTML table of contents
- Creates hyperlinks and anchors
- Uses configuration templates from `config/nimdoc.cfg` or `config/nimdoc.tex.cfg`

**`packages/docutils/highlite.nim`:** Syntax highlighter supporting multiple languages:

- Nim, C, C++, C#, Java
- YAML, Python
- Shell/Command-line (`langCmd`, `langConsole`)
- Tokenizes code and assigns CSS classes for styling

Sources: [compiler/docgen.nim:1-40](), [lib/packages/docutils/rst.nim:10-53](), [lib/packages/docutils/rstgen.nim:10-50](), [lib/packages/docutils/highlite.nim:10-58]()

### Documentation Build Process

**Two-Phase Generation:**

```mermaid
graph TD
    Phase1["Phase 1: Index Generation"]
    Phase2["Phase 2: Full HTML Generation"]
    
    BuildDocIndex["buildDoc --index:only"]
    BuildPackagesIndex["buildDocPackages --index:only"]
    BuildIndex["nim buildIndex"]
    
    BuildDocFull["buildDoc (no index flag)"]
    BuildPackagesFull["buildDocPackages (no index flag)"]
    
    IdxFiles[".idx files"]
    TheIndex["theindex.html"]
    HTMLFiles["HTML documentation"]
    
    Phase1 --> BuildDocIndex
    Phase1 --> BuildPackagesIndex
    BuildDocIndex --> IdxFiles
    BuildPackagesIndex --> IdxFiles
    IdxFiles --> BuildIndex
    BuildIndex --> TheIndex
    
    Phase2 --> BuildDocFull
    Phase2 --> BuildPackagesFull
    BuildDocFull --> HTMLFiles
    BuildPackagesFull --> HTMLFiles
```

**Phase 1 (Index Generation):**
1. Process all `.nim`, `.rst`, `.md` files with `--index:only` flag
2. Extract symbols, headings, and anchors into `.idx` files
3. Run `nim buildIndex` to merge all `.idx` files into `theindex.html`

**Phase 2 (HTML Generation):**
1. Process all files again without `--index:only`
2. Generate complete HTML with cross-references using index data
3. Copy support files (CSS, JavaScript)

This two-phase approach enables cross-references between documents.

Sources: [tools/kochdocs.nim:349-390]()

### Configuration and Customization

**HTML Configuration (`config/nimdoc.cfg`):**
- Defines HTML templates for document structure
- Sets up CSS classes for styling
- Configures code block formatting
- Defines section and item layouts

**LaTeX Configuration (`config/nimdoc.tex.cfg`):**
- Defines LaTeX document structure
- Sets up formatting commands
- Configures code listing environments

**Client-Side Enhancements (`tools/dochack/dochack.nim`):**
- Theme switching (light/dark mode)
- Interactive table of contents
- Fuzzy search functionality
- Pragma expansion (showing hidden code)

The generated `dochack.js` is included in HTML documentation to provide these interactive features.

Sources: [config/nimdoc.cfg](), [config/nimdoc.tex.cfg:1-84](), [tools/dochack/dochack.nim:1-50]()

### Special Directives

**`runnableExamples`:** Code examples that are compiled and executed during documentation generation to verify correctness:

```nim
runnableExamples:
  doAssert 1 + 1 == 2
```

These examples are extracted by `prepareExample`, compiled into test files, and executed. Failures cause documentation build to fail.

**`importdoc`:** Imports documentation index from another module, enabling cross-references to external `.nim` files.

Sources: [compiler/docgen.nim:619-689]()

## Package Management - Nimble

Nimble is Nim's package manager, built by Koch and used for installing, managing, and publishing packages.

### Key Features

- Package installation and removal
- Dependency resolution
- Package search
- Package building and testing
- Package publishing

### Nimble Packages

The `testament/important_packages.nim` file lists packages that are regularly tested as part of Nim's CI process, including:

- asyncftpclient
- nimcrypto
- karax
- nimpy
- regex
- websocket
- Many others

Nimble packages are tested using Testament as part of Nim's CI process to ensure compatibility with new Nim versions.

Sources: [koch.nim:158-167](), [testament/important_packages.nim:36-186]()

## IDE Support - Nimsuggest

Nimsuggest provides IDE integration tools for Nim, including:

- Code completion
- Definition lookup
- Documentation display
- Error checking
- Type information

This tool enables rich editor support for Nim in various editors and IDEs through plugins.

Sources: [koch.nim:182-186]()

## Code Formatter - Nimpretty

Nimpretty is a tool for automatically formatting Nim code according to style guidelines. It helps maintain consistent code style across projects.

Sources: [koch.nim:197-199]()

## Development Toolchain Integration

The following diagram illustrates the complete integration of Nim's development tools:

```mermaid
graph TD
    Koch["Koch (Maintenance Program)"]
    
    Boot["Bootstrapping"]
    Docs["Documentation Generation"]
    Tests["Test Suite"]
    Tools["Development Tools"]
    
    Nimble["Nimble (Package Manager)"]
    Nimsuggest["Nimsuggest (IDE Support)"]
    Nimpretty["Nimpretty (Code Formatter)"]
    Atlas["Atlas Tool"]
    
    Testament["Testament (Testing Framework)"]
    
    DocGen["Documentation Generator (docgen.nim)"]
    RstGen["RST/MD Generation (rstgen.nim)"]
    
    Koch --> Boot
    Koch --> Docs
    Koch --> Tests
    Koch --> Tools
    
    Tools --> Nimble
    Tools --> Nimsuggest
    Tools --> Nimpretty
    Tools --> Atlas
    
    Tests --> Testament
    
    Docs --> DocGen
    DocGen --> RstGen
```

Sources: [koch.nim](), [testament/testament.nim](), [compiler/docgen.nim](), [lib/packages/docutils/rstgen.nim](), [lib/packages/docutils/rst.nim]()

## Development Workflow

The typical development workflow with Nim tools involves:

1. Use Koch to bootstrap the compiler (`./koch boot`)
2. Build development tools (`./koch tools`)
3. Write Nim code with editor support via Nimsuggest
4. Format code with Nimpretty
5. Manage dependencies with Nimble
6. Write tests and run them with Testament
7. Generate documentation with docgen via Koch

This integrated toolchain provides a complete environment for Nim development, from code writing to testing and documentation.

Sources: [koch.nim:700-781]()

---

