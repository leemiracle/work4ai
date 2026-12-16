<!-- source: DeepWiki mcp.deepwiki.com · repo mindedsecurity/JStillery · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)
- [src/jstiller.js](src/jstiller.js)

</details>



JStillery is an advanced AST-based JavaScript deobfuscator that uses partial evaluation to resolve obfuscated code, evaluate expressions, and simplify complex control structures [README.md:1-3](). Forked from `esdeobfuscate` and developed by Minded Security, JStillery parses JavaScript into an Abstract Syntax Tree (AST) using Esprima, normalizes and reduces nodes via partial evaluation within a simulated browser environment, and generates clean JavaScript code via Escodegen [src/jstiller.js:1-38](), [package.json:11-13]().

### Repository Layout

The codebase is organized into distinct directories separating the core reduction engine, server infrastructure, frontend interfaces, bundling scripts, and test suites:

* `src/`: Houses the core deobfuscation engine (`jstiller.js`), native browser property mappings, and helper libraries [src/jstiller.js:1-38]().
* `server/`: Contains the Express-based REST server configuration and routing [README.md:31-43]().
* `html/`: Holds the frontend static assets, CodeMirror integrations, and step panel interface components [README.md:53-56](), [package.json:22]().
* `standalone/`: Contains browserify entry points to expose the deobfuscator globally in browser environments [package.json:22]().
* `tests/`: Contains the Mocha test runner and regression fixtures checking deobfuscated outputs against expected baselines [package.json:20]().

### Main Interfaces

JStillery provides three primary delivery surfaces for users and automated pipelines:
1. **Command Line Interface (CLI)**: Executable via `./jstillery_cli.js` for local file processing or piped standard input [README.md:20-29]().
2. **REST Server**: An Express backend exposing an HTTP API endpoint (`/deobfuscate`) for remote deobfuscation tasks [README.md:47-52]().
3. **Web UI & Browser Bundle**: A client-side graphical interface backed by a Browserify bundle (`jstiller.browser.js`) and a hosted REPL [README.md:8-10](), [package.json:22]().

### System Architecture and Entry Points

```mermaid
graph TD
    CLI["jstillery_cli.js"] --> Engine["src/jstiller.js"]
    ServerREST["server/server.js"] --> Engine
    WebUI["html/index.html"] --> BrowserBundle["standalone/browserify.js"]
    BrowserBundle --> Engine
    Engine --> EsprimaParser["esprima"]
    Engine --> EscodegenGen["escodegen"]
    Engine --> NodeVM["vm"]
```
*Sources: [README.md:20-56](), [src/jstiller.js:30-33](), [package.json:20-24]() *

### High-Level Processing Pipeline

```mermaid
graph LR
    SourceCode["Raw Obfuscated Code"] --> EsprimaParse["esprima.parse"]
    EsprimaParse --> Normalization["custom_esmangle_pipeline.js"]
    Normalization --> DeobfuscationEngine["src/jstiller.js"]
    DeobfuscationEngine --> EscodegenGen["escodegen.generate"]
    EscodegenGen --> CleanCode["Deobfuscated Output"]
```
*Sources: [src/jstiller.js:30-38](), [package.json:11-13]()*

---

## Child Pages

For detailed instructions on installation, running scripts, and hosting configurations, see [Getting Started](#1.1).

For a thorough walkthrough of the parsing, normalization, partial evaluation, and code generation sequence, see [Pipeline Architecture](#1.2).

---

