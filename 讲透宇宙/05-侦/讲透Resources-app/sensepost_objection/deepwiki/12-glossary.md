<!-- source: DeepWiki mcp.deepwiki.com · repo sensepost/objection · page 12 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/android/keystore.ts](agent/src/android/keystore.ts)
- [agent/src/android/pinning.ts](agent/src/android/pinning.ts)
- [agent/src/android/root.ts](agent/src/android/root.ts)
- [agent/src/generic/memory.ts](agent/src/generic/memory.ts)
- [agent/src/index.ts](agent/src/index.ts)
- [agent/src/ios/filesystem.ts](agent/src/ios/filesystem.ts)
- [agent/src/ios/keychain.ts](agent/src/ios/keychain.ts)
- [agent/src/ios/lib/libobjc.ts](agent/src/ios/lib/libobjc.ts)
- [agent/src/ios/pinning.ts](agent/src/ios/pinning.ts)
- [agent/src/lib/jobs.ts](agent/src/lib/jobs.ts)
- [agent/src/rpc/android.ts](agent/src/rpc/android.ts)
- [agent/src/rpc/ios.ts](agent/src/rpc/ios.ts)
- [agent/src/rpc/memory.ts](agent/src/rpc/memory.ts)
- [objection/commands/memory.py](objection/commands/memory.py)
- [objection/commands/mobile_packages.py](objection/commands/mobile_packages.py)
- [objection/console/cli.py](objection/console/cli.py)
- [objection/console/commands.py](objection/console/commands.py)
- [objection/state/connection.py](objection/state/connection.py)
- [objection/utils/agent.py](objection/utils/agent.py)
- [objection/utils/patchers/android.py](objection/utils/patchers/android.py)
- [tests/commands/test_memory.py](tests/commands/test_memory.py)
- [tests/console/test_cli.py](tests/console/test_cli.py)

</details>


This page defines key terms, jargon, abbreviations, and domain-specific concepts used within the Objection codebase. Understanding these terms is crucial for any engineer onboarding to the project. Each definition includes relevant code pointers to help locate the implementation details.

## Frida
Frida is a dynamic instrumentation toolkit that allows developers to inject snippets of JavaScript or their own library into native apps on various platforms (Windows, macOS, Linux, iOS, Android, QNX, watchOS, tvOS, etc.). Objection heavily relies on Frida for its runtime mobile exploration capabilities.

Sources:
- [objection/console/cli.py:6-6]()
- [objection/utils/agent.py:10-10]()
- [objection/utils/agent.py:113-113]()

## Frida Gadget
A Frida Gadget is a self-contained Frida agent that can be injected into an application without requiring a running Frida server on the device. It's typically a shared library (`.so` for Android, `.dylib` for iOS) that, when loaded by the application, initializes the Frida runtime and connects back to a Frida client (like Objection). This is essential for patching applications to run on non-rooted/non-jailbroken devices.

Sources:
- [objection/commands/mobile_packages.py:8-8]()
- [objection/utils/patchers/android.py:19-19]()
- [objection/utils/patchers/android.py:95-95]()
- [objection/commands/mobile_packages.py:148-149]()

## Agent
In the context of Objection, the Agent refers to the TypeScript code that runs within the target mobile application, powered by Frida. This agent exposes various RPC (Remote Procedure Call) methods that the Python CLI interacts with to perform exploration tasks. The `Agent` class in Python manages the lifecycle of this injected agent.

Sources:
- [objection/utils/agent.py:112-113]()
- [objection/utils/agent.py:20-20]()
- [agent/src/index.ts:9-17]()

## RPC Exports
`rpc.exports` is a Frida mechanism used by the agent to expose functions that can be called remotely from the Frida client (Objection's Python CLI). The `agent/src/index.ts` file aggregates all the RPC methods from various modules (android, ios, env, memory, jobs, other) and makes them available via `rpc.exports`.

Sources:
- [agent/src/index.ts:9-17]()
- [agent/src/rpc/android.ts:27-96]()
- [agent/src/rpc/ios.ts:30-108]()
- [agent/src/rpc/memory.ts]()

## Job
A `Job` represents a background task or long-running operation initiated by the Objection CLI and executed by the Frida agent. Examples include continuous monitoring of certain events (e.g., clipboard, crypto operations). The `job_manager_state` handles the lifecycle of these jobs.

Sources:
- [objection/utils/agent.py:15-15]()
- [agent/src/lib/jobs.ts]()

## REPL
REPL stands for Read-Eval-Print Loop. In Objection, it refers to the interactive command-line interface where users type commands, and Objection executes them and prints the results. The `Repl` class handles this interactive session, including command parsing, execution, and tab completion.

Sources:
- [objection/console/cli.py:11-11]()
- [objection/console/cli.py:163-163]()

## StateConnection
`StateConnection` is a singleton class that manages the connection parameters and the active Frida `Agent` instance. It stores information like the target application name, device type (USB, network, local), host, port, and the `frida.core.Agent` object.

Sources:
- [objection/state/connection.py]()
- [objection/console/cli.py:16-16]()
- [objection/console/cli.py:23-32]()

## DeviceState
`DeviceState` is a singleton class that holds information about the connected mobile device, such as its platform (iOS or Android) and OS version. This state is crucial for Objection to adapt its commands and agent-side logic to the specific device environment.

Sources:
- [objection/utils/agent.py:14-14]()

## AgentConfig
`AgentConfig` is a dataclass that encapsulates the configuration parameters required to initialize and run a Frida `Agent` instance. This includes the target application name, connection details (host, port, device type, device ID), and behavior flags (spawn, foremost, pause, debugger, uid).

Sources:
- [objection/utils/agent.py:20-32]()
- [objection/utils/agent.py:137-138]()

## apktool
`apktool` is a third-party tool used by Objection to decode Android APKs into their constituent resources and Smali code, and then rebuild them after modifications. It's a critical component of the Android APK patching pipeline.

Sources:
- [objection/utils/patchers/android.py:196-196]()
- [objection/utils/patchers/android.py:200-200]()

## aapt/aapt2
`aapt` (Android Asset Packaging Tool) and `aapt2` are command-line tools used by Android for packaging resources. Objection uses `aapt` (or `aapt2` if specified) during the Android APK patching process to inspect and manipulate APK contents, particularly for injecting the `network_security_config.xml` file.

Sources:
- [objection/utils/patchers/android.py:186-186]()
- [objection/utils/patchers/android.py:210-210]()
- [objection/commands/mobile_packages.py:102-102]()

## apksigner
`apksigner` is a command-line tool used to sign Android APKs. After an APK is modified and rebuilt by Objection, it needs to be re-signed to be installable on an Android device. Objection uses `apksigner` for this purpose.

Sources:
- [objection/utils/patchers/android.py:193-193]()
- [objection/utils/patchers/android.py:197-197]()
- [objection/commands/mobile_packages.py:13-13]()

## zipalign
`zipalign` is an archive alignment tool that optimizes Android application (APK) files. It ensures that all uncompressed data starts at a particular alignment relative to the start of the file, which allows direct memory mapping of files and reduces RAM consumption. Objection uses `zipalign` after rebuilding and before signing an APK.

Sources:
- [objection/utils/patchers/android.py:199-199]()
- [objection/utils/patchers/android.py:201-201]()

## insert_dylib
`insert_dylib` is a tool used to inject a dynamic library (like the Frida Gadget) into an existing Mach-O binary on iOS. Objection uses this tool during the iOS IPA patching process to ensure the Frida Gadget is loaded when the application starts.

## applesign
`applesign` is a tool (or a conceptual step) used to re-sign iOS applications (IPAs) after they have been modified. Similar to `apksigner` for Android, iOS applications need to be properly signed with a valid developer certificate and provisioning profile to run on an iOS device.

## codesign
`codesign` is a macOS command-line tool used to sign code. In the context of iOS IPA patching, Objection uses `codesign` to sign the injected Frida Gadget dylib and the main application executable after modifications, ensuring their integrity and allowing them to run on iOS devices.

## Smali Patcher
A Smali Patcher refers to the process within Objection's Android APK patching where modifications are made directly to the Smali code (Dalvik bytecode in human-readable assembly-like syntax). This is used to inject calls to `System.loadLibrary` for the Frida Gadget and other runtime modifications.

## SSL Pinning
SSL Pinning is a security mechanism where an application "pins" (associates) a specific server's public key or certificate with its own code. This prevents man-in-the-middle attacks by ensuring that the application only trusts connections to servers presenting that specific pinned certificate, even if other certificates are trusted by the operating system. Objection provides various techniques to bypass SSL pinning on both Android and iOS.

Sources:
- [agent/src/ios/pinning.ts:10-45]()
- [agent/src/android/pinning.ts]()
- [agent/src/rpc/ios.ts:87-87]()
- [agent/src/rpc/android.ts:84-84]()

## Root/Jailbreak Detection
Root/Jailbreak Detection refers to mechanisms implemented by mobile applications to determine if they are running on a compromised device (rooted Android or jailbroken iOS). These checks often involve looking for specific files, processes, or system properties. Objection provides methods to bypass these detection mechanisms.

Sources:
- [agent/src/android/root.ts:1-214]()
- [agent/src/ios/jailbreak.ts]()
- [agent/src/rpc/android.ts:89-90]()
- [agent/src/rpc/ios.ts:73-74]()

## Keychain
The Keychain (iOS) is a secure storage system for sensitive user information like passwords, cryptographic keys, and certificates. Objection provides functionality to enumerate, list, add, update, and remove items from the iOS Keychain.

Sources:
- [agent/src/ios/keychain.ts:1-159]()
- [agent/src/rpc/ios.ts:97-104]()

## KeyStore
The KeyStore (Android) is a secure container for cryptographic keys and certificates. Objection allows listing, detailing, clearing, and watching operations on the Android KeyStore.

Sources:
- [agent/src/android/keystore.ts]()
- [agent/src/rpc/android.ts:78-81]()

## Interceptor
`Interceptor` is a Frida API that allows hooking and modifying native functions. It can be used to intercept calls to functions, inspect their arguments, modify return values, and execute custom code before or after the original function call.

Sources:
- [agent/src/ios/pinning.ts:62-62]()
- [agent/src/ios/pinning.ts:91-91]()
- [agent/src/ios/pinning.ts:115-115]()

## ObjC Bridge
The `ObjC` bridge (part of Frida's `frida-objc-bridge`) provides a JavaScript interface to interact with Objective-C runtime on iOS. It allows enumerating classes, methods, creating instances, and calling methods on Objective-C objects from the Frida agent.

Sources:
- [agent/src/ios/lib/libobjc.ts]()
- [agent/src/ios/keychain.ts:20-21]()
- [agent/src/ios/keychain.ts:75-75]()

## frida-java-bridge
The `frida-java-bridge` is a Frida component that provides a JavaScript interface to interact with the Java runtime on Android. It allows enumerating classes, methods, creating instances, and calling methods on Java objects from the Frida agent.

Sources:
- [agent/src/android/lib/libjava.js]()
- [agent/src/android/root.ts:5-6]()

## frida-compile
`frida-compile` is a tool used to compile TypeScript/JavaScript code into a single JavaScript file suitable for injection as a Frida agent. Objection uses `frida-compile` to build its agent-side code.

## Plugin
Objection's plugin system allows users to extend its functionality by loading custom Python modules. These plugins can define new commands, inject custom Frida scripts, and register HTTP API endpoints.

Sources:
- [objection/console/cli.py:151-161]()
- [objection/console/commands.py:49-56]()

## Hook Manager
The Hook Manager refers to the internal mechanisms and utilities within Objection (both Python CLI and Frida agent) that facilitate the creation, management, and application of hooks to methods and functions in the target application. This includes generating boilerplate code for hooking.

## BLOCK_SIZE
`BLOCK_SIZE` is a constant used in Objection's memory dumping operations, specifically in `objection/commands/memory.py`. It defines the size of chunks in bytes that memory regions are read in to avoid excessive memory usage or API call limits when dumping large areas of memory.

Sources:
- [objection/commands/memory.py:12-12]()
- [objection/commands/memory.py:90-90]()
- [objection/commands/memory.py:143-143]()
- [objection/commands/memory.py:194-194]()

## CommonCrypto
`CommonCrypto` is a low-level cryptographic framework provided by Apple on iOS. Objection's iOS crypto monitoring hooks into various `CommonCrypto` functions (e.g., `CCCryptorCreate`, `CCCryptorUpdate`, `CCCryptorFinal`) to observe and analyze cryptographic operations.

## LAContext
`LAContext` is an Objective-C class in iOS used for local authentication, typically for Touch ID or Face ID. Objection provides a bypass for biometric authentication by hooking into `LAContext` methods.

## NSFileManager
`NSFileManager` is an Objective-C class in iOS used for managing files and directories. Objection's iOS filesystem operations and jailbreak detection bypasses often involve hooking or interacting with `NSFileManager` methods, such as `fileExistsAtPath`.

Sources:
- [agent/src/ios/filesystem.ts]()

## PatternType
`PatternType` is an internal enumeration or concept used to distinguish between different types of patterns when searching memory or hooking methods, such as hex patterns, string patterns, or regular expressions.

## Command Processing Flow

```mermaid
graph TD
    A[User Input] --> B{CLI Entry Point: cli()};
    B --> C{Parse Options: --network, --host, --name, etc.};
    C --> D[Set StateConnection Parameters];
    D --> E{Command: start, api, etc.};

    subgraph "start Command"
        E -- start --> F[get_agent()];
        F --> G[Agent Initialization: AgentConfig];
        G --> H[Agent.run(): Device Discovery, Process Attach/Spawn];
        H --> I[state_connection.set_agent(agent)];
        I --> J{Load Plugins: plugin_manager.load_plugin()};
        J --> K[REPL Initialization: Repl()];
        K --> L{Execute Startup Scripts/Commands};
        L --> M[Interactive REPL Session];
    end

    subgraph "api Command"
        E -- api --> F_api[get_agent()];
        F_api --> G_api[Agent Initialization: AgentConfig];
        G_api --> H_api[Agent.run(): Device Discovery, Process Attach/Spawn];
        H_api --> I_api[state_connection.set_agent(agent)];
        I_api --> J_api[api_state.start(): Flask API Server];
    end

    subgraph "Agent Lifecycle (Python)"
        G --> G1[AgentConfig];
        G1 --> G2[Agent.__init__];
        G2 --> G3[Agent.set_device()];
        G3 --> G4[Agent.set_target_pid()];
        G4 --> G5[Agent.attach_script(agent.js)];
        G5 --> G6[Frida Session & Script Objects];
        G6 --> G7[RPC Calls to Agent];
    end

    subgraph "Frida Agent (TypeScript)"
        G7 --> H1[agent/src/index.ts];
        H1 --> H2[rpc.exports = {...android, ...ios, ...env, ...jobs, ...memory, ...other}];
        H2 --> H3[Specific RPC Handlers: android.ts, ios.ts, memory.ts, etc.];
        H3 --> H4[Frida APIs: Interceptor, Java, ObjC, Memory, Process];
    end

    M --> N[User Command in REPL];
    N --> O{COMMANDS Dictionary Lookup};
    O --> P[Execute Python Command Handler];
    P --> Q[state_connection.get_api()];
    Q --> G7;
    H4 --> R[Return Results to Python];
    R --> P;
    P --> M;

    style A fill:#bbf,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#bbf,stroke:#333,stroke-width:2px
    style G fill:#bbf,stroke:#333,stroke-width:2px
    style H fill:#bbf,stroke:#333,stroke-width:2px
    style I fill:#bbf,stroke:#333,stroke-width:2px
    style J fill:#bbf,stroke:#333,stroke-width:2px
    style K fill:#bbf,stroke:#333,stroke-width:2px
    style L fill:#bbf,stroke:#333,stroke-width:2px
    style M fill:#bbf,stroke:#333,stroke-width:2px
    style N fill:#bbf,stroke:#333,stroke-width:2px
    style O fill:#bbf,stroke:#333,stroke-width:2px
    style P fill:#bbf,stroke:#333,stroke-width:2px
    style Q fill:#bbf,stroke:#333,stroke-width:2px
    style R fill:#bbf,stroke:#333,stroke-width:2px
    style F_api fill:#bbf,stroke:#333,stroke-width:2px
    style G_api fill:#bbf,stroke:#333,stroke-width:2px
    style H_api fill:#bbf,stroke:#333,stroke-width:2px
    style I_api fill:#bbf,stroke:#333,stroke-width:2px
    style J_api fill:#bbf,stroke:#333,stroke-width:2px
    style G1 fill:#bbf,stroke:#333,stroke-width:2px
    style G2 fill:#bbf,stroke:#333,stroke-width:2px
    style G3 fill:#bbf,stroke:#333,stroke-width:2px
    style G4 fill:#bbf,stroke:#333,stroke-width:2px
    style G5 fill:#bbf,stroke:#333,stroke-width:2px
    style G6 fill:#bbf,stroke:#333,stroke-width:2px
    style G7 fill:#bbf,stroke:#333,stroke-width:2px
    style H1 fill:#bbf,stroke:#333,stroke-width:2px
    style H2 fill:#bbf,stroke:#333,stroke-width:2px
    style H3 fill:#bbf,stroke:#333,stroke-width:2px
    style H4 fill:#bbf,stroke:#333,stroke-width:2px
```
**Diagram: Objection Command Processing Flow**

This diagram illustrates the high-level flow of how user input is processed by Objection, from the initial CLI invocation to the execution of commands and interaction with the Frida agent.

Sources:
- [objection/console/cli.py:43-114]()
- [objection/console/cli.py:148-163]()
- [objection/console/cli.py:123-127]()
- [objection/utils/agent.py:112-206]()
- [agent/src/index.ts:9-17]()
- [objection/console/commands.py:47-47]()
- [objection/state/connection.py]()

## Android Root Detection Bypass Implementation

```mermaid
graph TD
    A[Application Calls Root Detection Method] --> B{Hooked Method: java.io.File.exists()};
    B --> C{Check if filename is in commonPaths};
    C -- Yes --> D{Return 'false' (bypassed)};
    C -- No --> E[Call Original Method];

    B_exec{Hooked Method: Runtime.exec()};
    A --> B_exec;
    B_exec --> F{Check if command ends with 'su'};
    F -- Yes --> G{Throw IOException (bypassed)};
    F -- No --> H[Call Original Method];

    B_contains{Hooked Method: String.contains()};
    A --> B_contains;
    B_contains --> I{Check if string is 'test-keys'};
    I -- Yes --> J{Return 'false' (bypassed)};
    I -- No --> K[Call Original Method];

    B_rootbeer{Hooked Method: com.scottyab.rootbeer.RootBeer.isRooted()};
    A --> B_rootbeer;
    B_rootbeer --> L{Return 'false' (bypassed)};

    B_rootbeer_binary{Hooked Method: com.scottyab.rootbeer.RootBeer.checkForBinary()};
    A --> B_rootbeer_binary;
    B_rootbeer_binary --> M{Return 'false' (bypassed)};

    B_rootbeer_props{Hooked Method: com.scottyab.rootbeer.RootBeer.checkForDangerousProps()};
    A --> B_rootbeer_props;
    B_rootbeer_props --> N{Return 'false' (bypassed)};

    subgraph "Frida Agent (agent/src/android/root.ts)"
        B; C; D; E; B_exec; F; G; H; B_contains; I; J; K; B_rootbeer; L; B_rootbeer_binary; M; B_rootbeer_props; N;
    end

    style A fill:#bbf,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style B_exec fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#bbf,stroke:#333,stroke-width:2px
    style G fill:#bbf,stroke:#333,stroke-width:2px
    style H fill:#bbf,stroke:#333,stroke-width:2px
    style B_contains fill:#bbf,stroke:#333,stroke-width:2px
    style I fill:#bbf,stroke:#333,stroke-width:2px
    style J fill:#bbf,stroke:#333,stroke-width:2px
    style K fill:#bbf,stroke:#333,stroke-width:2px
    style B_rootbeer fill:#bbf,stroke:#333,stroke-width:2px
    style L fill:#bbf,stroke:#333,stroke-width:2px
    style B_rootbeer_binary fill:#bbf,stroke:#333,stroke-width:2px
    style M fill:#bbf,stroke:#333,stroke-width:2px
    style B_rootbeer_props fill:#bbf,stroke:#333,stroke-width:2px
    style N fill:#bbf,stroke:#333,stroke-width:2px
```
**Diagram: Android Root Detection Bypass Implementation**

This diagram illustrates the various hooks implemented in the Frida agent to bypass common Android root detection mechanisms. Each hook intercepts a specific Java method call and modifies its behavior to simulate a non-rooted environment.

Sources:
- [agent/src/android/root.ts:30-50]() (testKeysCheck)
- [agent/src/android/root.ts:52-75]() (execSuCheck)
- [agent/src/android/root.ts:77-104]() (fileExistsCheck)
- [agent/src/android/root.ts:108-141]() (rootBeerIsRooted)
- [agent/src/android/root.ts:143-174]() (rootBeerCheckForBinary)
- [agent/src/android/root.ts:176-207]() (rootBeerCheckForDangerousProps)