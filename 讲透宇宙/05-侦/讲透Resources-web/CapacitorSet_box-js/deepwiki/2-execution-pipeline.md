<!-- source: DeepWiki mcp.deepwiki.com · repo CapacitorSet/box-js · page 2 Execution Pipeline · fetched 2026-11-16 -->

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

