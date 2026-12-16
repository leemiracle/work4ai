<!-- source: DeepWiki mcp.deepwiki.com · repo federicodotta/Brida · page 4 Frida Agent Scripts · fetched 2026-11-16 -->

# Frida Agent Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [res/brida.js](res/brida.js)
- [res/package.json](res/package.json)
- [res/tsconfig.json](res/tsconfig.json)

</details>



This page describes the JavaScript Frida agent layer of Brida: the source files under `res/`, how they are organized, how they are compiled, and how they expose functionality to the rest of the system through `rpc.exports`. The agent runs inside the target mobile process after being injected by the Python Pyro server.

For the Python layer that loads and executes this agent, see [Python Pyro Server](#3). For the built-in Android hooks exposed by the agent, see [Android Hooks](#4.1). For the built-in iOS hooks, see [iOS Hooks](#4.2). For the utility/enumeration functions, see [Utility Functions](#4.3).

---

## Role in the Overall Architecture

The Frida agent is the innermost layer of Brida. It executes inside the target process, intercepts calls, and responds to RPC calls originating from the Burp Suite extension via the Pyro bridge. The output of the agent (return values from `rpc.exports` calls) travels back through the same chain to influence HTTP traffic.

**Agent data flow diagram**

```mermaid
flowchart LR
  BurpExtender["BurpExtender.java\n(Java layer)"]
  Pyro["bridaServicePyro.py\n(Pyro bridge)"]
  Agent["brida.js\n(Frida agent)"]
  Android["androidDefaultHooks.js"]
  iOS["iosDefaultHooks.js"]
  Utils["bridaFunctions.js"]
  Target["Target Process"]

  BurpExtender -->|"executePyroCall()"| Pyro
  Pyro -->|"exports_sync()"| Agent
  Agent --> Android
  Agent --> iOS
  Agent --> Utils
  Agent -->|"Intercept / hook"| Target
  Target -->|"Return value"| Agent
  Agent -->|"RPC result"| Pyro
  Pyro -->|"result string"| BurpExtender
```

Sources: [res/brida.js:1-76](), [res/package.json:1-30]()

---

## Source File Structure

The agent is composed of four JavaScript files, all located in the `res/` directory.

| File | Role |
|---|---|
| `brida.js` | Entry point. Imports all modules and assembles `rpc.exports`. Also contains auxiliary helper functions. |
| `androidDefaultHooks.js` | Prebuilt Android hooks (SSL pinning bypass, root detection bypass, keystore tracing, etc.) |
| `iosDefaultHooks.js` | Prebuilt iOS hooks (SSL pinning bypass, jailbreak bypass, keychain dumping, etc.) |
| `bridaFunctions.js` | Generic utility functions (class/module enumeration, method search, tracing, platform detection) |

Sources: [res/brida.js:1-49]()

---

## `brida.js` — Entry Point

`brida.js` is the file specified as `"main"` in `package.json` and is the root passed to `frida-compile`. It performs three responsibilities:

1. **Imports** all symbols from the three subordinate modules.
2. **Assembles** `rpc.exports`, making every imported function (and any user-defined functions) callable via Frida's RPC mechanism.
3. **Provides** auxiliary conversion helper functions for use within user-written hooks.

### Import Block

[res/brida.js:1-49]()

The top of the file imports `Java` from `frida-java-bridge` and `ObjC` from `frida-objc-bridge` for use within user hooks, then uses `require()` to destructure all exported symbols from each of the three module files.

```
androidDefaultHooks.js  →  androidpinningwithca1, androidpinningwithoutca1,
                            androidrooting1, androidfingerprintbypass1,
                            androidfingerprintbypass2hook,
                            androidfingerprintbypass2function, tracekeystore,
                            listaliasesstatic, listaliasesruntime,
                            dumpcryptostuff, okhttphostnameverifier

iosDefaultHooks.js      →  ios10pinning, ios11pinning, ios12pinning,
                            ios13pinning, iosbypasstouchid, iosjailbreak,
                            iosdumpkeychain, iosdataprotectionkeys,
                            iosdumpcurrentencryptedapp, dumpcryptostuffios,
                            demangle

bridaFunctions.js       →  getallclasses, getallmodules, getmoduleimports,
                            getmoduleexports, getclassmethods, findobjcmethods,
                            findjavamethods, findimports, findexports,
                            detachall, trace, changereturnvalue, getplatform
```

Sources: [res/brida.js:4-49]()

### `rpc.exports` Object

[res/brida.js:54-76]()

The `rpc.exports` object is the single interface Frida exposes to the Python layer. Every key in this object becomes callable via `exports_sync()` in `bridaServicePyro.py`. The object is assembled by spreading all imported symbols directly as properties, plus one placeholder `exportedfunction` to show where user-defined functions go.

**`rpc.exports` symbol map**

```mermaid
flowchart TD
  rpcexports["rpc.exports"]

  rpcexports --> android_group["Android hooks"]
  android_group --> androidpinningwithca1["androidpinningwithca1"]
  android_group --> androidpinningwithoutca1["androidpinningwithoutca1"]
  android_group --> androidrooting1["androidrooting1"]
  android_group --> androidfingerprintbypass1["androidfingerprintbypass1"]
  android_group --> androidfingerprintbypass2hook["androidfingerprintbypass2hook"]
  android_group --> androidfingerprintbypass2function["androidfingerprintbypass2function"]
  android_group --> tracekeystore["tracekeystore"]
  android_group --> listaliasesstatic["listaliasesstatic"]
  android_group --> listaliasesruntime["listaliasesruntime"]
  android_group --> dumpcryptostuff["dumpcryptostuff"]
  android_group --> okhttphostnameverifier["okhttphostnameverifier"]

  rpcexports --> ios_group["iOS hooks"]
  ios_group --> ios10pinning["ios10pinning"]
  ios_group --> ios11pinning["ios11pinning"]
  ios_group --> ios12pinning["ios12pinning"]
  ios_group --> ios13pinning["ios13pinning"]
  ios_group --> iosbypasstouchid["iosbypasstouchid"]
  ios_group --> iosjailbreak["iosjailbreak"]
  ios_group --> iosdumpkeychain["iosdumpkeychain"]
  ios_group --> iosdataprotectionkeys["iosdataprotectionkeys"]
  ios_group --> iosdumpcurrentencryptedapp["iosdumpcurrentencryptedapp"]
  ios_group --> dumpcryptostuffios["dumpcryptostuffios"]
  ios_group --> demangle["demangle"]

  rpcexports --> util_group["Utility functions"]
  util_group --> getallclasses["getallclasses"]
  util_group --> getallmodules["getallmodules"]
  util_group --> getmoduleimports["getmoduleimports"]
  util_group --> getmoduleexports["getmoduleexports"]
  util_group --> getclassmethods["getclassmethods"]
  util_group --> findobjcmethods["findobjcmethods"]
  util_group --> findjavamethods["findjavamethods"]
  util_group --> findimports["findimports"]
  util_group --> findexports["findexports"]
  util_group --> detachall["detachall"]
  util_group --> trace["trace"]
  util_group --> changereturnvalue["changereturnvalue"]
  util_group --> getplatform["getplatform"]

  rpcexports --> user_group["User-defined"]
  user_group --> exportedfunction["exportedfunction (placeholder)"]
```

Sources: [res/brida.js:54-76]()

---

## Naming Constraint: No Uppercase in Export Names

[res/brida.js:66]()

There is a critical constraint on names placed in `rpc.exports`:

> **Do not use uppercase characters in exported function names.**

The reason is documented in a comment at line 66: Pyro4 (used in `bridaServicePyro.py`) automatically converts all remote method names to lowercase when routing calls. Any uppercase letter in an export name will cause the call to silently fail or never be routed correctly. All built-in function names in `androidDefaultHooks.js`, `iosDefaultHooks.js`, and `bridaFunctions.js` already comply with this constraint.

Sources: [res/brida.js:66-72]()

---

## Auxiliary Helper Functions

[res/brida.js:89-175]()

`brida.js` includes a set of pure JavaScript helper functions at module scope. These are **not** exported via `rpc.exports`; they are available for use inside user-written hook code and the `exportedfunction` placeholder. They are marked as optional and can be removed if not needed.

| Function | Signature | Purpose |
|---|---|---|
| `hexToBytes` | `(hex: string) → number[]` | Hex string → byte array |
| `stringToHex` | `(str: string) → string` | ASCII string → hex string |
| `hexToString` | `(hexStr: string) → string` | Hex string → ASCII string |
| `bytesToHex` | `(bytes: number[]) → string` | Byte array → hex string |
| `base64ArrayBuffer` | `(arrayBuffer: ArrayBuffer) → string` | Native `ArrayBuffer` → Base64 string |

The `base64ArrayBuffer` function [res/brida.js:125-175]() implements Base64 encoding by processing input bytes in 3-byte chunks, handling 1- and 2-byte remainders with standard `=` and `==` padding.

Sources: [res/brida.js:89-175]()

---

## Build Pipeline (`frida-compile`)

The agent source files use ES module `import` syntax and `require()` calls, which are not directly loadable by the Frida runtime. They must first be compiled into a single self-contained bundle by `frida-compile`.

### `package.json` Scripts

[res/package.json:6-9]()

| Script | Command | Effect |
|---|---|---|
| `build` | `frida-compile brida.js -o bridaGeneratedCompiledOutput.js` | Bundles all modules into a single output file |
| `build:watch` | `frida-compile brida.js -o bridaGeneratedCompiledOutput.js -w` | Same as `build`, re-runs on any source file change |
| `build:compress` | `frida-compile brida.js -o bridaGeneratedCompiledOutput.js -c` | Bundles and minifies the output |

The output file `bridaGeneratedCompiledOutput.js` is what the Python Pyro server (`bridaServicePyro.py`) reads and injects into the target process via `session.create_script()`.

### Dependencies

[res/package.json:22-28]()

| Dependency | Type | Purpose |
|---|---|---|
| `frida-compile` | devDependency | Bundles multi-file Frida agent source |
| `frida-java-bridge` | devDependency | Provides the `Java` global for Android hooks |
| `frida-objc-bridge` | devDependency | Provides the `ObjC` global for iOS hooks |

Node.js >= 12.0.0 is required.

### TypeScript Configuration

[res/tsconfig.json:1-35]()

A `tsconfig.json` is provided alongside the JS source. It configures the TypeScript compiler to accept plain `.js` files (`"allowJs": true`) with ES2020 as both the target and library, CommonJS module resolution, and no type emission (`"noEmit": true`). This supports IDE tooling and type checking without requiring the source to be written in TypeScript.

Sources: [res/package.json:1-30](), [res/tsconfig.json:1-35]()

---

## Extending `brida.js` with Custom Functions

The intended extension pattern is:

1. Add your hook logic inside the `rpc.exports` object in `brida.js`, following the `exportedfunction` placeholder [res/brida.js:67-72]().
2. Place free-standing Frida hooks (not exposed via RPC) after the closing brace of `rpc.exports`, in the section marked "Put here your Frida hooks!" [res/brida.js:78-85]().
3. Wrap Android-only code with `if(Java.available)` and iOS-only code with `if(ObjC.available)`.
4. Re-run `npm run build` to regenerate `bridaGeneratedCompiledOutput.js`.
5. Use the **Reload** action in the Burp extension to hot-reload the updated script into the target process without restarting.

Custom plugin functions defined in `rpc.exports` are directly callable by name from the Burp custom plugin engine (see [Custom Plugin Engine](#2.2)) via the `callFrida` method, subject to the lowercase naming constraint described above.

Sources: [res/brida.js:51-85]()

---

