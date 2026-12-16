<!-- source: DeepWiki mcp.deepwiki.com · repo sensepost/objection · page 4 Android Exploration · fetched 2026-11-16 -->

# Android Exploration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/android/keystore.ts](agent/src/android/keystore.ts)
- [agent/src/android/pinning.ts](agent/src/android/pinning.ts)
- [agent/src/android/root.ts](agent/src/android/root.ts)
- [agent/src/rpc/android.ts](agent/src/rpc/android.ts)
- [objection/console/commands.py](objection/console/commands.py)

</details>



This document provides a high-level overview of the Android-specific exploration capabilities provided by objection. Objection enables runtime inspection, security mechanism bypassing, and manipulation of Android applications through Frida-powered instrumentation. 

For detailed technical guides on specific subsystems, refer to the child pages linked throughout this document.

## Android Exploration Architecture

Android exploration commands issued via the CLI interface are routed through the Python command layer and dispatched across the RPC bridge to the Frida agent residing inside the target Android application. The agent delegates these requests to specialized TypeScript modules under `agent/src/android/`.

```mermaid
graph TD
    CLI["CLI Command Group\nobjection/console/commands.py"] -->|"invokes"| PythonCmd["Python Android Commands\nobjection/commands/android/"]
    PythonCmd -->|"RPC call"| RpcAndroid["android object\nagent/src/rpc/android.ts"]
    
    subgraph "Host Environment"
        CLI
        PythonCmd
    end
    
    subgraph "Target Android Application"
        RpcAndroid --> Hooking["hooking.ts"]
        RpcAndroid --> Root["root.ts"]
        RpcAndroid --> Pinning["pinning.ts"]
        RpcAndroid --> Intent["intent.ts"]
        RpcAndroid --> UI["userinterface.ts"]
        RpcAndroid --> Keystore["keystore.ts"]
    end
```
Sources: [objection/console/commands.py:12-22](), [agent/src/rpc/android.ts:27-96]()

---

## 4.1. Android Hooking

Objection provides robust class and method discovery, dynamic code inspection, and runtime method interception. Users can list loaded classes, inspect class loaders, watch method executions with argument and return value dumping, and override return values to alter application logic.

For complete details on enumeration, method watching flags (`--dump-args`, `--dump-backtrace`, `--dump-return`), lazy pattern matching, and return value overriding, see [Android Hooking](#4.1).

Sources: [objection/commands/android/hooking.py:1-420](), [agent/src/android/hooking.ts:1-583]()

---

## 4.2. Android Root Detection Bypass

Root detection mechanisms attempt to prevent applications from running on rooted devices by checking for binary files (such as `su`), executing shell commands, inspecting build properties (`test-keys`), or utilizing third-party libraries like RootBeer. Objection can simulate or completely bypass these checks by intercepting calls to `java.io.File.exists()`, `java.lang.Runtime.exec()`, and library-specific APIs.

For details on bypassing RootBeer, JailMonkey, and standard filesystem/runtime checks, see [Android Root Detection Bypass](#4.2).

Sources: [agent/src/android/root.ts:1-469]()

---

## 4.3. Android SSL Pinning Bypass

To inspect encrypted HTTPS traffic flowing through proxy tools, objection bypasses certificate pinning implementations. The Frida agent targets multiple layers of certificate validation, including custom `TrustManager` implementations initialized via `SSLContext.init()`, OkHttp3 `CertificatePinner`, Conscrypt `TrustManagerImpl`, and platform-specific Cordova/Appcelerator frameworks.

For information on custom trust manager injection, OkHttp3 hooks, and quiet mode operations, see [Android SSL Pinning Bypass](#4.3).

Sources: [agent/src/android/pinning.ts:1-392]()

---

## 4.4. Android Intents

Android intents facilitate communication between application components (activities, services, and broadcast receivers). Objection provides utilities to construct, analyze, and dispatch intents dynamically at runtime. This allows security engineers to invoke exported activities or background services directly from the console.

For details on intent analysis, starting activities, and dispatch helpers, see [Android Intents](#4.4).

Sources: [agent/src/android/intent.ts](), [agent/src/rpc/android.ts:72-76]()

---

## 4.5. Android UI Interaction

UI interaction features enable testers to capture screenshots and override security flags such as `FLAG_SECURE`, which normally prevents screen captures and recent-task thumbnail previews. 

For implementation details on taking screenshots and modifying window flags via `userinterface.ts`, see [Android UI Interaction](#4.5).

Sources: [agent/src/android/userinterface.ts](), [agent/src/rpc/android.ts:93-96]()

---

## 4.6. Android Keystore and Utilities

Objection includes comprehensive utilities for inspecting cryptographic keys stored in the Android KeyStore (`java.security.KeyStore`), monitoring clipboard changes, executing shell commands, configuring upstream proxies, and performing deoptimization.

For details on KeyStore enumeration, clipboard monitoring, shell execution, proxy configuration, and code generation utilities, see [Android Keystore and Utilities](#4.6).

Sources: [agent/src/android/keystore.ts:1-252](), [agent/src/rpc/android.ts:27-96]()

---

