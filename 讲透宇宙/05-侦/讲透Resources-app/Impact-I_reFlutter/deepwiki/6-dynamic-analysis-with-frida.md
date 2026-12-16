<!-- source: DeepWiki mcp.deepwiki.com · repo Impact-I/reFlutter · page 6 Dynamic Analysis with Frida · fetched 2026-11-16 -->

# Dynamic Analysis with Frida

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [frida.js](frida.js)
- [resources/README.md](resources/README.md)
- [scripts/README.md](scripts/README.md)

</details>



This document explains how to use Frida, a dynamic instrumentation toolkit, with reFlutter for runtime analysis of Flutter applications. Frida enables you to inspect and modify application behavior at runtime, complementing the static analysis capabilities provided by reFlutter's patching system. For information about the patching process itself, see [Patching Flutter Applications](#2.1).

## Understanding Frida Integration in reFlutter

When a Flutter application is patched with reFlutter, it generates a `dump.dart` file containing class definitions, functions, and crucially, code offsets. These offsets allow Frida to hook into specific functions at runtime to monitor their behavior, inspect arguments, and even modify return values.

### System Mapping: From Code to Dynamic Analysis

The following diagram bridges the "Natural Language Space" of analysis tasks to the "Code Entity Space" of the reFlutter/Frida integration.

**Frida Integration Flow**
```mermaid
flowchart LR
    subgraph "Natural Language Space"
    Task1["Hook Dart Function"]
    Task2["Inspect Arguments"]
    Task3["Trace Execution"]
    end

    subgraph "Code Entity Space"
    DumpFile["dump.dart"]
    FridaScript["frida.js"]
    HookFunc["hookFunc()"]
    DumpArgs["dumpArgs()"]
    BaseSym["_kDartIsolateSnapshotInstructions"]
    end

    Task1 -->|"Uses offset from"| DumpFile
    DumpFile -->|"Input to"| FridaScript
    FridaScript -->|"Calls"| HookFunc
    HookFunc -->|"Uses"| BaseSym
    Task2 -->|"Implemented by"| DumpArgs
    Task3 -->|"Invokes"| FridaScript
```

Sources: [README.md:7-14](), [README.md:109-122](), [frida.js:3-52]()

## The dump.dart File and Code Offsets

The `dump.dart` file is the key link between reFlutter's static patching and Frida's dynamic analysis. It contains offset information that allows Frida to locate functions in memory.

### Structure of dump.dart

The `dump.dart` output provides the relative location of Dart functions:

```dart
Library:'package:anyapp/navigation/DeepLinkImpl.dart' Class: Navigation extends Object {
  Function 'Navigation.': constructor. (dynamic, dynamic, dynamic, dynamic) => NavigationInteractor {
    Code Offset: _kDartIsolateSnapshotInstructions + 0x0000000000009270
  }
}
```

Each function entry contains the library path, class name, function signature, and the code offset relative to the symbol `_kDartIsolateSnapshotInstructions`.

### Finding the Base Address

To use the code offsets with Frida, you must determine the absolute memory address of the `_kDartIsolateSnapshotInstructions` symbol. On Android, this is found within `libapp.so`.

```bash
readelf -Ws libapp.so
```

The `Value` field for this symbol provides the base address to which the `dump.dart` offset is added.

Sources: [README.md:89-95](), [README.md:122-128](), [frida.js:4-26]()

## Using the Included Frida Script

reFlutter includes a `frida.js` script template designed to work with the data produced during the patching process.

### High-Level Script Logic

The script identifies the base address of the Flutter application module (`libapp.so` on Android or `App` on iOS) and attaches an interceptor to the calculated offset.

**Address Resolution Logic**
```mermaid
flowchart TD
    Start["hookFunc()"] --> GetBase["Module.findBaseAddress('libapp.so')"]
    GetBase -->|"Success"| Calc["address.add(dumpOffset)"]
    GetBase -->|"Failure"| TryName["Process.findModuleByName('libapp.so')"]
    TryName -->|"Found"| Calc
    Calc --> Attach["Interceptor.attach(codeOffset, ...)"]
    Attach --> OnEnter["onEnter: dumpArgs()"]
    Attach --> OnLeave["onLeave: log retval"]
```

For detailed instructions on configuring `dumpOffset` and executing the script, see [Using the Frida Script](#6.1).

Sources: [frida.js:3-52](), [README.md:116-120]()

## Creating Custom Frida Scripts

While the provided script serves as a robust helper, complex reverse engineering often requires custom logic. Users can extend the `frida.js` template to implement:

- **Argument Manipulation**: Changing values before they reach the Dart function.
- **Return Value Forging**: Forcing specific results (e.g., bypassing boolean checks).
- **Conditional Hooking**: Only logging data when specific criteria are met.

For a guide on calculating absolute addresses and extending the template for Android and iOS, see [Creating Custom Frida Scripts](#6.2).

Sources: [frida.js:31-51](), [README.md:130-136]()

## Practical Workflow for Dynamic Analysis

1.  **Patch**: Use `reflutter <app>` to generate a patched binary.
2.  **Run**: Execute the app to trigger the creation of `dump.dart` on the device.
3.  **Extract**: Pull `dump.dart` via `adb` (Android) or view Xcode logs (iOS).
4.  **Locate**: Find the target function offset in `dump.dart`.
5.  **Identify**: Find the symbol value of `_kDartIsolateSnapshotInstructions` using `readelf`.
6.  **Execute**: Run `frida -U -f <package> -l frida.js` with the updated `dumpOffset`.

Sources: [README.md:32-42](), [README.md:80-84](), [README.md:97-105](), [frida.js:1-4]()

---

