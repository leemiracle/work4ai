<!-- source: DeepWiki mcp.deepwiki.com · repo sensepost/objection · page 8 Heap Exploration · fetched 2026-11-16 -->

# Heap Exploration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/android/heap.ts](agent/src/android/heap.ts)
- [agent/src/android/lib/interfaces.ts](agent/src/android/lib/interfaces.ts)
- [agent/src/generic/custom.ts](agent/src/generic/custom.ts)
- [agent/src/ios/heap.ts](agent/src/ios/heap.ts)
- [objection/commands/android/heap.py](objection/commands/android/heap.py)
- [objection/commands/custom.py](objection/commands/custom.py)
- [objection/commands/ios/heap.py](objection/commands/ios/heap.py)
- [tests/commands/android/test_heap.py](tests/commands/android/test_heap.py)

</details>



## Purpose and Scope

This document provides a high-level overview of objection's heap exploration capabilities, enabling security researchers to examine and manipulate live objects within the memory heap of mobile applications. Heap exploration bridges the gap between static application analysis and runtime object state inspection across both iOS and Android runtimes.

For deep technical details, implementation specifics, and command flags, see the child pages:
- [iOS Heap Operations](#8.1)
- [Android Heap Operations](#8.2)

Sources: [objection/commands/ios/heap.py](), [objection/commands/android/heap.py]()

## Overview

Heap exploration in objection is driven by a client-server RPC pattern where Python CLI modules dispatch commands to the injected TypeScript Frida agent. The agent interacts directly with the respective native runtime bridge (`frida-objc-bridge` or `frida-java-bridge`) to query live heap objects, read properties or fields, list methods, execute invocations, and evaluate inline JavaScript.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        CLIUser["User Request"]
        SearchInst["Instance Search"]
        InspectProp["Property Inspection"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        PyIOSHeap["objection/commands/ios/heap.py"]
        PyAndroidHeap["objection/commands/android/heap.py"]
        TsIOSHeap["agent/src/ios/heap.ts"]
        TsAndroidHeap["agent/src/android/heap.ts"]
    end

    CLIUser --> PyIOSHeap
    CLIUser --> PyAndroidHeap
    PyIOSHeap --> TsIOSHeap
    PyAndroidHeap --> TsAndroidHeap
    SearchInst --> PyIOSHeap
    InspectProp --> PyAndroidHeap
```
*Figure 8.1: Mapping heap exploration commands from natural language user intents to underlying Python and TypeScript code entities.*

Sources: [objection/commands/ios/heap.py:56-213](), [objection/commands/android/heap.py:34-167](), [agent/src/ios/heap.ts:1-96](), [agent/src/android/heap.ts:1-148]()

## Platform-Specific Heap Exploration Overview

Because iOS and Android utilize fundamentally different virtual machines and runtime object models, objection provides distinct platform handlers for heap exploration:

- **iOS Heap Handling**: Operates on Objective-C memory pointers (e.g., `0x600001130660`), instance variables (`ivars`), selector-based method dispatch, and exposes pointers as `ptr` during script evaluation. For details, see [iOS Heap Operations](#8.1).
- **Android Heap Handling**: Operates on Java integer hashcode handles mapping to `frida-java-bridge` object wrappers, Java reflection fields, declared methods, and exposes references as `clazz` during script evaluation. For details, see [Android Heap Operations](#8.2).

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Platform Abstraction Space"]
        IOSBridge["iOS Objective-C Bridge"]
        AndroidBridge["Android Java Bridge"]
    end

    subgraph CodeEntitySpace["Agent Implementation Space"]
        ObjCHeap["agent/src/ios/heap.ts"]
        JavaHeap["agent/src/android/heap.ts"]
        LibObjC["agent/src/ios/lib/libobjc.js"]
        LibJava["agent/src/android/lib/libjava.js"]
    end

    IOSBridge --> ObjCHeap
    AndroidBridge --> JavaHeap
    ObjCHeap --> LibObjC
    JavaHeap --> LibJava
```
*Figure 8.2: Platform-specific runtime bridging separating Objective-C and Java heap interactions within the agent codebase.*

Sources: [agent/src/ios/heap.ts:1-96](), [agent/src/android/heap.ts:1-148](), [agent/src/ios/lib/libobjc.js](), [agent/src/android/lib/libjava.js]()

## Summary

Heap exploration provides runtime visibility into application state without source code access. By leveraging Frida's runtime instrumentation bridges, objection standardizes instance searching, property inspection, method listing, and code execution across mobile platforms. Continue to [iOS Heap Operations](#8.1) or [Android Heap Operations](#8.2) for command syntax and low-level workflows.

Sources: [objection/commands/ios/heap.py](), [objection/commands/android/heap.py]()

---

