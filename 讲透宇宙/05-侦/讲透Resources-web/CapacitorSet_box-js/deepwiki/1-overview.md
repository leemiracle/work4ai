<!-- source: DeepWiki mcp.deepwiki.com · repo CapacitorSet/box-js · page 1 Overview · fetched 2026-11-16 -->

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

