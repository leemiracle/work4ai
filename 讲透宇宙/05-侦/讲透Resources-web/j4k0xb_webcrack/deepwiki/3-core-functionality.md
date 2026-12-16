<!-- source: DeepWiki mcp.deepwiki.com · repo j4k0xb/webcrack · page 3 Core Functionality · fetched 2026-11-16 -->

# Core Functionality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/concepts/unminify.md](apps/docs/src/concepts/unminify.md)
- [packages/webcrack/src/deobfuscate/index.ts](packages/webcrack/src/deobfuscate/index.ts)
- [packages/webcrack/src/deobfuscate/string-array.ts](packages/webcrack/src/deobfuscate/string-array.ts)
- [packages/webcrack/src/deobfuscate/test/samples/obfuscator.io-string-array-undefined.js.snap](packages/webcrack/src/deobfuscate/test/samples/obfuscator.io-string-array-undefined.js.snap)
- [packages/webcrack/src/unminify/test/sequence.test.ts](packages/webcrack/src/unminify/test/sequence.test.ts)
- [packages/webcrack/src/unminify/transforms/sequence.ts](packages/webcrack/src/unminify/transforms/sequence.ts)
- [packages/webcrack/src/unpack/test/samples/webpack-jsonp-chunk.js.snap](packages/webcrack/src/unpack/test/samples/webpack-jsonp-chunk.js.snap)

</details>



This page documents the major functional capabilities of webcrack. Each transformation category targets specific aspects of obfuscated, minified, or transpiled JavaScript code. These features work in sequence through a processing pipeline to restore code readability and structure.

Sources: [packages/webcrack/src/deobfuscate/index.ts:25-79](), [apps/docs/src/concepts/unminify.md:1-279]()

## 3.1. Deobfuscation

The `deobfuscate` stage reverses patterns primarily from `obfuscator.io`. It identifies the string array, any rotator functions that shift the array, and decoder functions that retrieve and decrypt strings using sandboxed execution environments (`isolated-vm` in Node.js or `eval`/iframes in browsers).

For details, see [Deobfuscation](#3.1).

**Deobfuscation Components**

```mermaid
graph TB
    subgraph "Deobfuscation Pipeline"
        deobfuscate["deobfuscate.run()"] --> findStringArray["findStringArray()"]
        deobfuscate --> findArrayRotator["findArrayRotator()"]
        deobfuscate --> findDecoders["findDecoders()"]
        
        findDecoders --> Decoder["class Decoder"]
        Decoder --> collectCalls["collectCalls()"]
        
        deobfuscate --> VMDecoder["new VMDecoder()"]
        VMDecoder --> Sandbox["Sandbox (Node/Browser)"]
        
        Sandbox --> isolatedvm["isolated-vm (Node)"]
        Sandbox --> eval["eval/iframe (Browser)"]
    end
```

Sources: [packages/webcrack/src/deobfuscate/index.ts:25-79](), [packages/webcrack/src/deobfuscate/string-array.ts:21-113]()

## 3.2. Unminification

The `unminify` stage applies over 20 transforms to restore code readability. Unlike simple formatters, webcrack converts minified syntax—such as comma sequence expressions (`sequence.ts`), boolean shorthands, and ternary expressions—back into standard control flow statements and readable structures.

For details, see [Unminification](#3.2).

Sources: [apps/docs/src/concepts/unminify.md:1-279](), [packages/webcrack/src/unminify/transforms/sequence.ts:5-75]()

## 3.3. Transpilation

The `transpile` stage converts transpiled modern JavaScript syntax back to its original higher-level constructs, handling features like default parameters, optional chaining, nullish coalescing, logical assignments, and template literals.

For details, see [Transpilation](#3.3).

Sources: [apps/docs/src/concepts/unminify.md:1-279]()

## 3.4. JSX Transformation

The `jsx` and `jsxNew` transforms convert React function calls back into JSX syntax, supporting both legacy runtimes like `React.createElement` and modern automatic runtimes like `_jsx` and `_jsxs`.

For details, see [JSX Transformation](#3.4).

Sources: [packages/webcrack/src/deobfuscate/index.ts:25-28]()

## 3.5. Variable Mangling

The `mangle` transform renames identifiers to improve readability or compress code, incorporating name inference logic (`inferName`) and object assignment merging.

For details, see [Variable Mangling](#3.5).

Sources: [packages/webcrack/src/deobfuscate/string-array.ts:68-69]()

## 3.6. AST Utilities

Webcrack relies on a robust set of AST manipulation utilities. These handle tasks like fast renaming (`renameFast`), scope management, code generation, and node matching via `@codemod/matchers`.

For details, see [AST Utilities](#3.6).

Sources: [packages/webcrack/src/deobfuscate/string-array.ts:4-11]()

## 3.7. Bundle Unpacking

The `unpack` stage extracts individual modules from webpack and browserify bundles, handling module path mapping and organizing output directory structures into cohesive bundle artifacts.

For details, see [Bundle Unpacking](#3.7).

Sources: [packages/webcrack/src/unpack/test/samples/webpack-jsonp-chunk.js.snap:1-18]()

---

