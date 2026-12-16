<!-- source: DeepWiki mcp.deepwiki.com · repo LostMyCode/javascript-deobfuscator · extra page Type-Specific Decoders · fetched 2026-11-16 -->

# Type-Specific Decoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/worker.js](src/worker.js)
- [src/xDecoder.js](src/xDecoder.js)

</details>



The purpose of this section is to document the implementation details of type-specific decoding strategies (`decodeType0`, `decodeType1`, `decodeType2`, `decodeType2_AfterPatch`, and `decodeExperimentType`) within `src/xDecoder.js`, as well as how JavaScript's `eval()` function is utilized to execute obfuscated code fragments, extract array data, and invoke runtime decryption routines.

Sources: [src/xDecoder.js:1-181]()

---

## 1. Dispatch and Routing (`Decoder.decode`)

The decoding pipeline begins when `Decoder.decode(type, targetName, code)` is invoked [src/xDecoder.js:6](). The method performs constant replacement [src/xDecoder.js:7](), resolves any real variable names mapped to the target [src/xDecoder.js:10](), strips random wrapper variables if present [src/xDecoder.js:12](), and finally switches on the obfuscation `type` to delegate execution to the appropriate specialized decoder [src/xDecoder.js:15-25]().

```mermaid
graph TD
    sub5["Code Entity Space"]
    sub5 --> A["Decoder.decode"]
    A --> B["Decoder.replaceConstant"]
    B --> C["Decoder.findRealVar"]
    C --> D["Decoder.replaceAllRandomVariable"]
    D --> E{"Switch type"}
    E -->|0| F["Decoder.decodeType0"]
    E -->|1| G["Decoder.decodeType1"]
    E -->|2| H["Decoder.decodeType2_AfterPatch or Decoder.decodeType2"]
    E -->|3| I["Decoder.decodeExperimentType"]
```
Sources: [src/xDecoder.js:6-25]()

---

## 2. Type 0 Decoder (`decodeType0`)

`Decoder.decodeType0` handles obfuscation patterns where strings are stored inside a global or scoped array (e.g., `_0xf13b[274]`) rather than wrapped in a direct function call [src/xDecoder.js:130]().

### Implementation Behavior
1. Initializes the target array identifier to `null` via `eval()` [src/xDecoder.js:131]().
2. Executes the sanitized code (`Decoder.greatEscape(code)`) using `eval()` to populate the string array in memory [src/xDecoder.js:134]().
3. Accesses the resulting array reference via `eval(targetName)` [src/xDecoder.js:139]().
4. Uses a regular expression `targetName[([0-9]+)]` to iteratively match array lookups in the source code [src/xDecoder.js:140-146]().
5. Replaces each lookup index with the corresponding escaped string value fetched from `stringArray[m[1]]` [src/xDecoder.js:147-149]().
6. Finalizes the code transformation by calling `Decoder.replaceFormat(code)` [src/xDecoder.js:153]().

```mermaid
graph TD
    sub6["Code Entity Space"]
    sub6 --> J["Decoder.decodeType0"]
    J --> K["eval var targetName = null"]
    K --> L["eval Decoder.greatEscape code"]
    L --> M["eval targetName array"]
    M --> N["Match targetName index regex"]
    N --> O["Decoder.escapeVal stringArray index"]
    O --> P["Decoder.replaceFormat"]
```
Sources: [src/xDecoder.js:130-154]()

---

## 3. Type 1 Decoder (`decodeType1`)

`Decoder.decodeType1` processes single-argument lookup functions (e.g., `_0xabc('0x00')` or `_0xabc(0x00)`) [src/xDecoder.js:156]().

### Implementation Behavior
1. Defines `var ${targetName} = null` via `eval()` [src/xDecoder.js:158]().
2. Evaluates the code using `Decoder.greatEscape(code)` to load the decoder function into scope [src/xDecoder.js:160]().
3. Retrieves the active decoding function reference via `eval(targetName)` [src/xDecoder.js:165]().
4. Matches function calls matching the argument pattern using regular expressions [src/xDecoder.js:166-171]().
5. Invokes the extracted `decode(m[1])` function dynamically, escapes the return value with `Decoder.escapeVal()`, and substitutes the invocation in the code string [src/xDecoder.js:172-174]().
6. Cleans up property accessors using `Decoder.replaceFormat(code)` [src/xDecoder.js:178]().

Sources: [src/xDecoder.js:156-179]()

---

## 4. Type 2 and Type 2 After-Patch Decoders

Type 2 decoders handle multi-argument decryption schemes, commonly associated with RC4-based string decryption routines that require an index and a decryption key (e.g., `_0x2d33d8(0x193, 'Vdh&')`) [src/xDecoder.js:181]().

### Routing Logic
* If a `realTargetName` is resolved, `Decoder.decode` routes to `Decoder.decodeType2_AfterPatch(realTargetName, code)` [src/xDecoder.js:21]().
* Otherwise, it falls back to `Decoder.decodeType2(targetName, code)` [src/xDecoder.js:21]().
* `Decoder.getPattern_AfterPatch(type, targetName, replaceName)` supplies the appropriate regex matching rules for types 1 and 2 when dealing with post-patched variable mappings [src/xDecoder.js:114-128]().

Sources: [src/xDecoder.js:20-21, 114-128, 181]()

---

## 5. Experiment Type Decoder (`decodeExperimentType`)

`Decoder.decodeExperimentType` is invoked when `type` is set to `3` [src/xDecoder.js:22-23](). It serves as an experimental or alternative decoding routine for newer or non-standard obfuscator configurations.

Sources: [src/xDecoder.js:22-23]()

---

## 6. The Role of `eval` in Type-Specific Decoders

Dynamic evaluation via `eval()` is central to the operation of `decodeType0`, `decodeType1`, and Type 2 decoders. Because obfuscated scripts construct their string arrays and decryption functions at runtime through self-contained IIFEs (Immediately Invoked Function Expressions), the deobfuscator must instantiate these constructs in a live execution context to query them.

```mermaid
graph TD
    sub7["Code Entity Space"]
    sub7 --> Q["Obfuscated Code String"]
    Q --> R["Decoder.greatEscape"]
    R --> S["eval Execution Context"]
    S --> T["String Array / Decode Function Extraction"]
    T --> U["Dynamic Invocation eval targetName arg"]
    U --> V["Static Replacement in Code Source"]
```
Sources: [src/xDecoder.js:130-179]()

---

