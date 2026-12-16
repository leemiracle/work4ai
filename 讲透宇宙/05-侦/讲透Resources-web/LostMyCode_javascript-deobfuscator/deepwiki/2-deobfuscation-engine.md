<!-- source: DeepWiki mcp.deepwiki.com · repo LostMyCode/javascript-deobfuscator · page 2 Deobfuscation Engine · fetched 2026-11-16 -->

# Deobfuscation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Analyzer.js](src/Analyzer.js)
- [src/worker.js](src/worker.js)
- [src/xDecoder.js](src/xDecoder.js)

</details>



## Purpose and Scope
The Deobfuscation Engine is the core analysis and transformation pipeline of `javascript-deobfuscator`. It is responsible for identifying obfuscation patterns, orchestrating decoding routines, and executing string reconstruction safely within a background context. For detailed implementation guides, refer to the child pages: [Obfuscation Type Detection (Analyzer.js)](#2.1), [xDecoder Pipeline](#2.2), and [Web Worker Layer](#2.3).

Sources: `src/Analyzer.js`, `src/xDecoder.js`, `src/worker.js`

---

## 2.1. Obfuscation Type Detection (`Analyzer.js`)

The engine begins by inspecting the target function and obfuscated code via `Analyzer.checkType` defined in `src/Analyzer.js` [src/Analyzer.js:4-31](). It applies regular expression checks to differentiate between obfuscation structures (Types 0 through 3). 

For details on specific regex signatures, validation checks, and return values, see [Obfuscation Type Detection (Analyzer.js)](#2.1).

```mermaid
graph TD
    A["Analyzer.checkType"] --> B{"code.match()"}
    B -->|Array Pattern| C["Type 0"]
    B -->|Single Arg Pattern| D["Type 1"]
    B -->|Multi Arg Pattern| E["Type 2"]
    B -->|Experimental Pattern| F["Type 3"]

    sub:Analyzer["src/Analyzer.js"]
    style sub:Analyzer fill:none,stroke:none
```
Sources: [src/Analyzer.js:4-31]()

---

## 2.2. xDecoder Pipeline (`xDecoder.js`)

Once the obfuscation type is established, `Decoder.decode` in `src/xDecoder.js` orchestrates the transformation pipeline [src/xDecoder.js:6-25](). The pipeline standardizes constants, tracks aliased or random target variables, sanitizes code headers via `greatEscape`, and formats properties [src/xDecoder.js:7-13, 27-63, 76-112]().

```mermaid
graph TD
    A["Decoder.decode"] --> B["Decoder.replaceConstant"]
    B --> C["Decoder.findRealVar"]
    C --> D["Decoder.replaceAllRandomVariable"]
    D --> E{"Switch type"}
    E -->|Type 0| F["Decoder.decodeType0"]
    E -->|Type 1| G["Decoder.decodeType1"]
    E -->|Type 2| H["Decoder.decodeType2_AfterPatch"]
    E -->|Type 3| I["Decoder.decodeExperimentType"]

    sub:Decoder["src/xDecoder.js"]
    style sub:Decoder fill:none,stroke:none
```
Sources: [src/xDecoder.js:6-25](), [src/xDecoder.js:27-112]()

### 2.2.1. Type-Specific Decoders

Depending on the detected pattern, the engine delegates decoding to specialized methods such as `Decoder.decodeType0`, `Decoder.decodeType1`, `Decoder.decodeType2_AfterPatch`, or `Decoder.decodeExperimentType` [src/xDecoder.js:15-24](). These methods safely evaluate helper structures in memory, invoke string decoding routines, and replace obfuscated lookups with plain values using `Decoder.escapeVal` and `Decoder.replaceFormat` [src/xDecoder.js:27-40, 68-70, 130-181]().

For a full breakdown of type-specific behaviors and `eval` sandboxing, see [xDecoder Pipeline](#2.2).

Sources: [src/xDecoder.js:15-24](), [src/xDecoder.js:27-40](), [src/xDecoder.js:68-70](), [src/xDecoder.js:130-181]()

---

## 2.3. Web Worker Layer (`worker.js`)

To prevent blocking the main UI thread during heavy decoding and evaluation tasks, the deobfuscation core runs inside a Web Worker configured in `src/worker.js` [src/worker.js:3-14](). The worker listens for incoming messages via `self.onmessage`, invokes `xDecoder().decode(...)`, and dispatches the resulting code or error payload back via `self.postMessage` [src/worker.js:3-14]().

For details on the message contract, error handling, and `worker-loader` integration, see [Web Worker Layer](#2.3).

Sources: [src/worker.js:3-14]()

---

