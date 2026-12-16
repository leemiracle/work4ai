<!-- source: DeepWiki mcp.deepwiki.com · repo CapacitorSet/box-js · page 7 Glossary · fetched 2026-11-16 -->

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