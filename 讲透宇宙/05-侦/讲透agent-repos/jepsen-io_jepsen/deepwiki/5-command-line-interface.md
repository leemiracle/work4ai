<!-- source: DeepWiki mcp.deepwiki.com · repo jepsen-io/jepsen · page 5 Command-Line Interface · fetched 2026-11-19 -->

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jepsen/src/jepsen/cli.clj](jepsen/src/jepsen/cli.clj)
- [jepsen/src/jepsen/store/FileOffsetOutputStream.java](jepsen/src/jepsen/store/FileOffsetOutputStream.java)
- [jepsen/src/jepsen/store/format.clj](jepsen/src/jepsen/store/format.clj)
- [jepsen/src/jepsen/store/fressian.clj](jepsen/src/jepsen/store/fressian.clj)
- [jepsen/test/jepsen/cli_test.clj](jepsen/test/jepsen/cli_test.clj)
- [jepsen/test/jepsen/store/format_test.clj](jepsen/test/jepsen/store/format_test.clj)

</details>



## Purpose and Scope

This document describes Jepsen's command-line interface (CLI), which provides the primary method for running tests, analyzing results, and managing the web interface. The CLI is implemented in `jepsen.cli` and provides a flexible subcommand system for test orchestration.

For information about the core test execution lifecycle after CLI invocation, see [Core Test Execution](#2). For details about the web interface functionality, see the web server documentation.

---

## Overview

The Jepsen CLI uses a subcommand-based architecture where each command (e.g., `test`, `analyze`, `serve`) has its own option specification and execution logic. The system is built on `clojure.tools.cli` and provides consistent option parsing, validation, and error handling across all commands.

**Exit Codes:**
- `0`: All tests passed
- `1`: Some test failed
- `2`: Some test had `:unknown` validity
- `254`: Invalid command-line arguments
- `255`: Internal Jepsen error

Sources: [jepsen/src/jepsen/cli.clj:164-173]()

---

## CLI Architecture

### Subcommand Execution Flow

```mermaid
graph TB
    User["User Invocation<br/>lein run -- COMMAND args"]
    Main["jepsen.cli/-main"]
    RunFn["jepsen.cli/run!"]
    
    subgraph "Command Dispatch"
        Parse["Parse Subcommand"]
        Validate["Validate Command Exists"]
        HelpCheck["Check for --help"]
    end
    
    subgraph "Option Processing"
        CliParse["tools.cli/parse-opts<br/>Parse Arguments"]
        OptFn["opt-fn<br/>Transform Options"]
        ValidateOpts["Validate Options"]
    end
    
    subgraph "Command Execution"
        RunCmd["Execute :run Function"]
        TestFn["test-fn<br/>Construct Test"]
        JepsenRun["jepsen.core/run!<br/>Execute Test"]
    end
    
    Exit["System/exit<br/>With Status Code"]
    
    User --> Main
    Main --> RunFn
    RunFn --> Parse
    Parse --> Validate
    Validate --> HelpCheck
    HelpCheck --> CliParse
    CliParse --> OptFn
    OptFn --> ValidateOpts
    ValidateOpts --> RunCmd
    RunCmd --> TestFn
    TestFn --> JepsenRun
    JepsenRun --> Exit
```

Sources: [jepsen/src/jepsen/cli.clj:293-370]()

---

## Core Functions

### `run!` - Main CLI Dispatcher

The `run!` function is the central dispatcher that processes subcommands and their arguments.

**Function Signature:**
```clojure
(run! subcommands [command & arguments])
```

**Parameters:**
- `subcommands`: Map of command names to subcommand specifications
- Command-line arguments vector

**Subcommand Specification:**
Each subcommand is defined as a map with:
- `:opt-spec` - Vector of option specifications for `tools.cli`
- `:opt-fn` - Function to transform parsed options (default: `identity`)
- `:usage` - Usage string for help text
- `:run` - Function executed with parsed options

**Execution Flow:**
1. Validates command exists in subcommands map
2. Parses arguments using `:opt-spec`
3. Applies `:opt-fn` transformation
4. Checks for help flag
5. Validates parsed options
6. Executes `:run` function
7. Exits with appropriate status code

Sources: [jepsen/src/jepsen/cli.clj:293-370]()

---

## Built-in Commands

### Command Hierarchy

```mermaid
graph TB
    CLI["jepsen.cli/run!"]
    
    Serve["serve<br/>jepsen.cli/serve-cmd"]
    Test["test<br/>jepsen.cli/single-test-cmd"]
    Analyze["analyze<br/>jepsen.cli/single-test-cmd"]
    TestAll["test-all<br/>jepsen.cli/test-all-cmd"]
    
    CLI --> Serve
    CLI --> Test
    CLI --> Analyze
    CLI --> TestAll
    
    ServeWeb["web/serve!<br/>Start Web Server"]
    RunTest["jepsen.core/run!<br/>Execute Test"]
    LoadTest["store/test<br/>Load from Disk"]
    AnalyzeTest["jepsen/analyze!<br/>Run Checkers"]
    RunSuite["test-all-run-tests!<br/>Execute Multiple Tests"]
    
    Serve --> ServeWeb
    Test --> RunTest
    Analyze --> LoadTest
    LoadTest --> AnalyzeTest
    TestAll --> RunSuite
    
    RunSuite --> RunTest
```

Sources: [jepsen/src/jepsen/cli.clj:372-565]()

### `serve` Command

Starts the Jepsen web interface for browsing test results.

**Options:**
| Short | Long | Description | Default |
|-------|------|-------------|---------|
| `-b` | `--host HOST` | Hostname to bind to | `0.0.0.0` |
| `-p` | `--port NUMBER` | Port number | `8080` |
| `-h` | `--help` | Print help message | - |

**Example:**
```bash
lein run -- serve --port 8080 --host 0.0.0.0
```

Sources: [jepsen/src/jepsen/cli.clj:372-389]()

### `test` Command

Executes a single Jepsen test with specified configuration.

**Key Features:**
- Runs test(s) multiple times if `--test-count` is specified
- Exits with status code based on test validity
- Automatically saves test results to disk

**Example:**
```bash
lein run -- test --nodes n1,n2,n3 --time-limit 60 --concurrency 10
```

Sources: [jepsen/src/jepsen/cli.clj:391-477]()

### `analyze` Command

Re-analyzes a previously-run test without re-executing it.

**Options:**
| Short | Long | Description | Default |
|-------|------|-------------|---------|
| `-t` | `--test INDEX_OR_PATH` | Test index (-1 = most recent) or file path | `-1` |

**Process:**
1. Loads test from disk using `store/test`
2. Extracts original CLI arguments from stored test
3. Re-parses arguments to reconstruct test map
4. Merges stored test data with freshly-constructed test
5. Runs `jepsen/analyze!` with updated test

**Example:**
```bash
lein run -- analyze --test -1
lein run -- analyze --test /path/to/test.jepsen
```

Sources: [jepsen/src/jepsen/cli.clj:438-477]()

### `test-all` Command

Executes a suite of tests and summarizes results.

**Process Flow:**

```mermaid
sequenceDiagram
    participant User
    participant CLI as test-all-cmd
    participant TestsFn as :tests-fn
    participant RunTests as test-all-run-tests!
    participant Core as jepsen.core/run!
    participant Summary as test-all-print-summary!
    participant Exit as test-all-exit!
    
    User->>CLI: Execute test-all
    CLI->>TestsFn: Generate test sequence
    TestsFn->>RunTests: tests collection
    
    loop Each Test
        RunTests->>Core: Execute test
        Core->>RunTests: Return result
        RunTests->>RunTests: Record outcome
    end
    
    RunTests->>Summary: Group by outcome
    Summary->>Summary: Print results by category
    Summary->>Exit: Pass results map
    
    Exit->>User: System/exit with code
```

**Exit Code Logic:**
- `255`: Any test crashed
- `2`: Any test had unknown validity
- `1`: Any test failed
- `0`: All tests passed

Sources: [jepsen/src/jepsen/cli.clj:479-565]()

---

## Standard Test Options

### `test-opt-spec` - Common Test Options

The `test-opt-spec` vector defines standard options available across test commands:

**Node Configuration:**

| Option | Description | Default |
|--------|-------------|---------|
| `-n, --node HOSTNAME` | Individual node (repeatable) | `["n1" "n2" "n3" "n4" "n5"]` |
| `--nodes NODE_LIST` | Comma-separated node list | - |
| `--nodes-file FILENAME` | File with nodes (one per line) | - |

**SSH Configuration:**

| Option | Description | Default |
|--------|-------------|---------|
| `--username USER` | SSH username | `"root"` |
| `--password PASS` | Password for sudo | `"root"` |
| `--strict-host-key-checking` | Check SSH host keys | `false` |
| `--no-ssh` | Disable SSH connections | `false` |
| `--ssh-private-key FILE` | Path to SSH identity file | - |

**Test Parameters:**

| Option | Description | Default |
|--------|-------------|---------|
| `--concurrency NUMBER` | Worker count (e.g., `3n` = 3 × nodes) | `"1n"` |
| `--time-limit SECONDS` | Test duration (excluding setup) | `60` |
| `--test-count NUMBER` | Number of test repetitions | `1` |
| `--leave-db-running` | Keep DB running after test | `false` |
| `--logging-json` | Use JSON structured logging | `false` |

Sources: [jepsen/src/jepsen/cli.clj:99-146]()

### Node Specification Merging

```mermaid
graph TB
    Input["CLI Arguments"]
    
    subgraph "Node Sources"
        NodeFlag["--node flags<br/>(repeatable)"]
        NodesOpt["--nodes list<br/>(comma-separated)"]
        NodesFile["--nodes-file<br/>(one per line)"]
    end
    
    subgraph "parse-nodes Processing"
        DefaultCheck{"Is --node<br/>still default?"}
        Override{"Are other<br/>options present?"}
        DropDefault["Drop default nodes"]
        KeepDefault["Keep default nodes"]
        ReadFile["Read nodes-file"]
        Concatenate["Concatenate all sources"]
    end
    
    Output["Final :nodes Vector"]
    
    Input --> NodeFlag
    Input --> NodesOpt
    Input --> NodesFile
    
    NodeFlag --> DefaultCheck
    NodesOpt --> Override
    NodesFile --> Override
    
    DefaultCheck -->|Yes| Override
    DefaultCheck -->|No| Concatenate
    
    Override -->|Yes| DropDefault
    Override -->|No| KeepDefault
    
    DropDefault --> ReadFile
    KeepDefault --> Concatenate
    ReadFile --> Concatenate
    NodeFlag --> Concatenate
    NodesOpt --> Concatenate
    
    Concatenate --> Output
```

**Implementation Details:**
- If `--node` is at default value AND other options provided → drop default
- Otherwise → merge all three sources
- Result stored in `:nodes` key
- Original `:node` and `:nodes-file` keys removed

Sources: [jepsen/src/jepsen/cli.clj:205-240]()

---

## Option Processing Pipeline

### `test-opt-fn` - Standard Transformation

The `test-opt-fn` applies several transformations to parsed options:

```mermaid
graph LR
    Input["Parsed Options<br/>from tools.cli"]
    
    SSH["rename-ssh-options<br/>Group SSH config"]
    Rename["rename-options<br/>Map key names"]
    Nodes["parse-nodes<br/>Merge node sources"]
    Concurrency["parse-concurrency<br/>Expand 'n' notation"]
    
    Output["Transformed Options<br/>Ready for test"]
    
    Input --> SSH
    SSH --> Rename
    Rename --> Nodes
    Nodes --> Concurrency
    Concurrency --> Output
```

Sources: [jepsen/src/jepsen/cli.clj:280-289]()

### SSH Options Restructuring

Transforms flat SSH options into nested map:

**Input:**
```clojure
{:no-ssh                   false
 :username                 "root"
 :password                 "root"
 :strict-host-key-checking false
 :ssh-private-key          "/path/to/key"}
```

**Output:**
```clojure
{:ssh {:dummy?                    false
       :username                  "root"
       :password                  "root"
       :strict-host-key-checking  false
       :private-key-path          "/path/to/key"}}
```

Sources: [jepsen/src/jepsen/cli.clj:258-277]()

### Concurrency Parsing

Supports two formats:
- **Absolute:** `"10"` → 10 workers
- **Per-node:** `"3n"` → 3 × node count workers

**Implementation:**
```clojure
; Pattern: (\d+)(n?)
; "5n" with 3 nodes → 15 workers
; "10" → 10 workers
```

Sources: [jepsen/src/jepsen/cli.clj:185-203]()

---

## Helper Functions and Utilities

### Option Specification Helpers

#### `repeated-opt`

Creates repeatable options that build vectors:

**Features:**
- Replaces default on first use (via `identical?` check)
- Supports special `"all"` keyword with parse-map
- Builds vector from multiple flag invocations

**Example:**
```clojure
(repeated-opt "-n" "--node HOST" "Node to test" default-nodes)
; First --node n1     → [:node ["n1"]]
; Then  --node n2     → [:node ["n1" "n2"]]
```

Sources: [jepsen/src/jepsen/cli.clj:27-50]()

#### `merge-opt-specs`

Merges two option specifications, with latter taking precedence:

```clojure
(merge-opt-specs base-opts custom-opts)
; Groups by long option name (second element)
; Takes first spec from each group
```

Sources: [jepsen/src/jepsen/cli.clj:52-59]()

#### `without-defaults-for`

Removes `:default` clauses from specific options:

**Use Case:** `test-all` command often needs to distinguish between:
- User explicitly set option to default value
- User didn't specify option at all

**Example:**
```clojure
(without-defaults-for [:workload :nemesis] opt-spec)
; Removes :default from --workload and --nemesis options
; Useful for test-all where absence has special meaning
```

Sources: [jepsen/src/jepsen/cli.clj:79-94]()

### Package/Tarball Options

#### `package-opt` and `tarball-opt`

Convenience functions for adding package URL options:

**Validation:**
- Must be `file://`, `http://`, or `https://` URL
- Must end in `.tar`, `.tgz`, or `.zip`

**Example:**
```clojure
(tarball-opt "http://example.com/db.tgz")
; Adds --tarball option with validation
```

Sources: [jepsen/src/jepsen/cli.clj:148-160]()

---

## Command Construction

### `single-test-cmd` - Test Command Builder

Creates both `test` and `analyze` commands from a specification:

**Input Specification:**
```clojure
{:opt-spec  [...]              ; Additional options to merge
 :opt-fn    (fn [opts] ...)    ; Extra option transformation
 :opt-fn*   (fn [opts] ...)    ; Replace test-opt-fn entirely
 :tarball   "http://..."       ; Add --tarball option
 :usage     "Usage: ..."       ; Custom usage string
 :test-fn   (fn [opts] test)}  ; Construct test from options
```

**Generated Commands:**

1. **`test` command:**
   - Parses options
   - Calls `:test-fn` to construct test
   - Executes with `jepsen.core/run!`
   - Repeats `:test-count` times
   - Exits based on validity

2. **`analyze` command:**
   - Loads test from disk
   - Re-parses original CLI args
   - Reconstructs test via `:test-fn`
   - Merges with stored test data
   - Runs `jepsen/analyze!`

Sources: [jepsen/src/jepsen/cli.clj:391-477]()

### `test-all-cmd` - Suite Command Builder

Creates a `test-all` command for running multiple tests:

**Input Specification:**
```clojure
{:opt-spec  [...]                ; Additional options
 :opt-fn    (fn [opts] ...)      ; Option transformation
 :opt-fn*   (fn [opts] ...)      ; Replace test-opt-fn
 :usage     "Usage: ..."         ; Custom usage string
 :tests-fn  (fn [opts] [tests])} ; Generate test sequence
```

**Process:**
1. Parses options
2. Calls `:tests-fn` to generate test sequence
3. Executes each test via `test-all-run-tests!`
4. Groups results by outcome (true/false/:unknown/:crashed)
5. Prints summary via `test-all-print-summary!`
6. Exits with appropriate code via `test-all-exit!`

Sources: [jepsen/src/jepsen/cli.clj:537-565]()

---

## Option Validation and Error Handling

### Error Handling Flow

```mermaid
graph TB
    Start["Parse Arguments"]
    
    HelpCheck{"--help<br/>flag?"}
    PrintHelp["Print Usage & Summary"]
    Exit0["Exit 0"]
    
    ErrorCheck{"Parse<br/>errors?"}
    PrintErrors["Print Error Messages"]
    Exit254["Exit 254"]
    
    Execute["Execute Command"]
    
    Success["Exit 0"]
    TestFailure["Exit 1 or 2"]
    
    Exception["Catch Throwable"]
    LogError["Log Exception"]
    Exit255["Exit 255"]
    
    Start --> HelpCheck
    HelpCheck -->|Yes| PrintHelp
    PrintHelp --> Exit0
    
    HelpCheck -->|No| ErrorCheck
    ErrorCheck -->|Yes| PrintErrors
    PrintErrors --> Exit254
    
    ErrorCheck -->|No| Execute
    Execute -->|Success| Success
    Execute -->|Test Result| TestFailure
    Execute -->|Exception| Exception
    
    Exception --> LogError
    LogError --> Exit255
```

Sources: [jepsen/src/jepsen/cli.clj:344-370]()

### Common Validation Functions

#### `validate-tarball`

Ensures a tarball URL is provided when required:

```clojure
(validate-tarball parsed)
; Checks :tarball in :options
; Adds error if missing
```

Sources: [jepsen/src/jepsen/cli.clj:178-183]()

#### `one-of`

Generates validation error messages for enum options:

```clojure
(one-of [:foo :bar :baz])
; → "Must be one of bar, baz, foo"
```

Sources: [jepsen/src/jepsen/cli.clj:20-25]()

---

## Integration with Test Execution

### Test Construction Pattern

```mermaid
sequenceDiagram
    participant User
    participant CLI as CLI Parser
    participant TestFn as :test-fn
    participant Core as jepsen.core
    participant Store as jepsen.store
    
    User->>CLI: lein run -- test [options]
    CLI->>CLI: Parse & transform options
    CLI->>TestFn: Call with options map
    TestFn->>TestFn: Construct test map
    TestFn->>Core: jepsen.core/run!
    
    Core->>Core: Prepare test
    Core->>Core: Execute test phases
    Core->>Store: Save test results
    Core->>CLI: Return test with :results
    
    CLI->>CLI: Check :valid? field
    CLI->>User: Exit with status code
```

**Test Map Construction:**
The `:test-fn` receives the transformed options map and must return a test map containing:
- `:name` - Test name
- `:db` - Database lifecycle implementation
- `:client` - Client implementation
- `:generator` - Operation generator
- `:checker` - Checker(s) for validation
- `:nemesis` - Fault injection (optional)
- `:nodes` - Node list (from CLI)
- `:concurrency` - Worker count (from CLI)
- `:time-limit` - Test duration (from CLI)
- `:ssh` - SSH configuration (from CLI)

Sources: [jepsen/src/jepsen/cli.clj:425-436]()

---

## Usage Examples

### Basic Test Execution

```bash
# Run single test with default settings
lein run -- test

# Run with custom nodes
lein run -- test --nodes n1,n2,n3,n4,n5

# Run with specific concurrency (10 workers per node)
lein run -- test --concurrency 10n

# Run for 5 minutes
lein run -- test --time-limit 300

# Run test 3 times
lein run -- test --test-count 3
```

### Node Configuration

```bash
# Use nodes file
lein run -- test --nodes-file /tmp/nodes.txt

# Mix node sources (file + individual flags)
lein run -- test --nodes-file base-nodes.txt --node extra1 --node extra2

# Override default nodes
lein run -- test --nodes n1,n2,n3
```

### SSH Configuration

```bash
# Custom SSH user and key
lein run -- test --username admin --ssh-private-key ~/.ssh/id_rsa

# Disable SSH (for Docker/local testing)
lein run -- test --no-ssh
```

### Analysis

```bash
# Analyze most recent test
lein run -- analyze

# Analyze specific test by index
lein run -- analyze --test -2

# Analyze specific test file
lein run -- analyze --test /path/to/store/test.jepsen
```

### Web Interface

```bash
# Start web server on default port
lein run -- serve

# Custom host and port
lein run -- serve --host 127.0.0.1 --port 9090
```

---

## Default Values Reference

| Option | Default | Notes |
|--------|---------|-------|
| `--node` | `["n1" "n2" "n3" "n4" "n5"]` | Overridden by --nodes or --nodes-file |
| `--username` | `"root"` | SSH username |
| `--password` | `"root"` | Sudo password |
| `--strict-host-key-checking` | `false` | Disable for test environments |
| `--no-ssh` | `false` | Set true for Docker tests |
| `--concurrency` | `"1n"` | 1 worker per node |
| `--time-limit` | `60` | Seconds |
| `--test-count` | `1` | Number of test runs |
| `--leave-db-running` | `false` | Cleanup by default |
| `--logging-json` | `false` | Plain text logging |
| `--host` (serve) | `"0.0.0.0"` | Bind to all interfaces |
| `--port` (serve) | `8080` | Web server port |
| `--test` (analyze) | `-1` | Most recent test |

Sources: [jepsen/src/jepsen/cli.clj:18, 99-146, 375-381, 439-444]()

---

