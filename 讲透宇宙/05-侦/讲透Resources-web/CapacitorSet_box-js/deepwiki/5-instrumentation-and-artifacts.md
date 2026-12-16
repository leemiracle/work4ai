<!-- source: DeepWiki mcp.deepwiki.com · repo CapacitorSet/box-js · page 5 Instrumentation and Artifacts · fetched 2026-11-16 -->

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

