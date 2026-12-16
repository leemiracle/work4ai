<!-- source: DeepWiki mcp.deepwiki.com · repo LostMyCode/javascript-deobfuscator · page 5 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Analyzer.js](src/Analyzer.js)
- [src/components/Main.vue](src/components/Main.vue)
- [src/worker.js](src/worker.js)
- [src/xDecoder.js](src/xDecoder.js)

</details>



## Purpose and Scope
This page defines key architectural terms, configuration parameters, analysis modes, and utility functions used across the `javascript-deobfuscator` codebase. It serves as a technical reference linking natural language descriptions to specific code entities and implementation files.

Sources: [src/components/Main.vue:1-166](), [src/Analyzer.js:1-34](), [src/xDecoder.js:1-181]()

---

## Core Concepts & Obfuscation Types

### Target Function Name (`targetName`)
The primary entry point or helper function identifier injected by obfuscators (such as Obfuscator.io) to decode strings or properties at runtime. Users input this value in the UI (`targetName`), which is then passed to `Analyzer.checkType` and the `xDecoder` pipeline.
* **Code Reference:** `src/components/Main.vue:8-16`, `src/Analyzer.js:4`

### Type 0 (`type: 0`)
An obfuscation pattern where strings are stored in a large array and indexed directly via numeric lookups (e.g., `_0xf13b[274]`). Handled by `Decoder.decodeType0`.
* **Code Reference:** `src/Analyzer.js:10-12`, `src/xDecoder.js:130-154`

### Type 1 (`type: 1`)
An obfuscation pattern utilizing a single-argument decoding function call (e.g., `_0xabc('0x00')` or `_0xabc(0x00)`). Handled by `Decoder.decodeType1`.
* **Code Reference:** `src/Analyzer.js:14-16`, `src/xDecoder.js:156-179`

### Type 2 (`type: 2`)
An obfuscation pattern utilizing a two-argument decoding function call, typically involving an index and an RC4 decryption key (e.g., `_0xabc('0x05', 'cFMi')`). Handled by `Decoder.decodeType2` or `Decoder.decodeType2_AfterPatch`.
* **Code Reference:** `src/Analyzer.js:18-21`, `src/xDecoder.js:181`

### Type 3 (`type: 3`)
An experimental obfuscation pattern matched via broader regular expressions, undergoing preliminary string unescaping and evaluation. Handled by `Decoder.decodeExperimentType`.
* **Code Reference:** `src/Analyzer.js:23-26`, `src/xDecoder.js:22-23`

Sources: [src/Analyzer.js:4-31](), [src/xDecoder.js:15-24]()

---

## Diagram: Concept to Code Entity Mapping

The following diagram bridges high-level analysis concepts to their concrete implementations in the codebase.

```mermaid
graph TD
    A["TargetFunctionName"] --> B["Main.vue targetName"]
    A --> C["Analyzer.checkType"]
    C --> D["Type0_Array_Access"]
    C --> E["Type1_SingleArg_Call"]
    C --> F["Type2_TwoArg_RC4"]
    C --> G["Type3_Experimental"]
    D --> H["Decoder.decodeType0"]
    E --> I["Decoder.decodeType1"]
    F --> J["Decoder.decodeType2"]
    G --> K["Decoder.decodeExperimentType"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
```
Sources: [src/components/Main.vue:8-16](), [src/Analyzer.js:4-31](), [src/xDecoder.js:15-24]()

---

## Decoder Pipeline & Utility Functions

### Real Target Name (`realTargetName`)
When obfuscated code assigns the base decoding function to a random alias variable (e.g., `var _0x3e8cb6 = _0x405d;`), `Decoder.findRealVar` resolves the underlying real function name so that subsequent regex replacements target the root decoder.
* **Code Reference:** `src/xDecoder.js:10-13`, `src/xDecoder.js:76-82`

### The Great Escape (`greatEscape`)
A sanitization utility (`Decoder.greatEscape`) that strips strict-mode declarations (`"use strict";` at index 0) and module exports (`export default ...`) to prevent runtime exceptions when evaluating obfuscated code snippets inside `eval()`.
* **Code Reference:** `src/xDecoder.js:51-63`

### Replace Format (`replaceFormat`)
A transformation function (`Decoder.replaceFormat`) that normalizes bracket notation property access (such as `aaa["bbb"]` or `get["blabla"]`) into standard dot notation (`aaa.bbb` or `get blabla`) for readability.
* **Code Reference:** `src/xDecoder.js:27-40`

### Escape Value (`escapeVal`)
A helper function (`Decoder.escapeVal`) that escapes single quotes (`\x27`), dollar signs (`\x24`), and newlines (`\n`) within decoded string values to maintain valid syntax upon string replacement.
* **Code Reference:** `src/xDecoder.js:68-70`

### RC4 Decoder (`decodeType2` / `decodeType2_AfterPatch`)
The decoding logic responsible for executing RC4-encrypted string lookup functions that require a secondary key argument.
* **Code Reference:** `src/xDecoder.js:181`

Sources: [src/xDecoder.js:10-82](), [src/xDecoder.js:181]()

---

## Diagram: Decoder Pipeline Data Flow

The following diagram illustrates how raw obfuscated code flows through normalization, variable resolution, and type-specific decoding stages.

```mermaid
graph TD
    Input["ObfuscatedCodeAndTarget"] --> A["Decoder.decode"]
    A --> B["Decoder.replaceConstant"]
    B --> C["Decoder.findRealVar"]
    C --> D["Decoder.replaceAllRandomVariable"]
    D --> E["Decoder.greatEscape"]
    E --> F{"SwitchType"}
    F -->|Type 0| G["Decoder.decodeType0"]
    F -->|Type 1| H["Decoder.decodeType1"]
    F -->|Type 2| I["Decoder.decodeType2_AfterPatch"]
    F -->|Type 3| J["Decoder.decodeExperimentType"]
    G --> K["Decoder.replaceFormat"]
    H --> K
    I --> K
    J --> K
    K --> Output["DeobfuscatedResult"]

    style Input fill:none,stroke:#000,stroke-width:2px
    style Output fill:none,stroke:#000,stroke-width:2px
```
Sources: [src/xDecoder.js:6-25](), [src/xDecoder.js:27-112]()

---

## Tooling & External Libraries

### Worker Loader (`worker-loader`)
A Webpack loader (`worker-loader!../worker`) used in `Main.vue` to bundle `src/worker.js` into a separate Web Worker thread, allowing CPU-intensive deobfuscation algorithms to run asynchronously without blocking the Vue SPA UI thread.
* **Code Reference:** `src/components/Main.vue:73`, `src/worker.js:1-14`

### JS Beautify (`js_beautify`)
An external formatting library loaded globally (`window.js_beautify`) used to format the final deobfuscated output and unescape strings during Type 3 analysis.
* **Code Reference:** `src/components/Main.vue:111-113`, `src/components/Main.vue:153`

Sources: [src/components/Main.vue:73-153](), [src/worker.js:1-14]()