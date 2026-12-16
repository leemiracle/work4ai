# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/main/java/burp/BurpExtender.java](src/main/java/burp/BurpExtender.java)

</details>



This page introduces Brida: what problem it solves, the core bridging concept, a summary of its capabilities, and an orientation to its major components. For architectural detail, see [System Architecture](#1.1). For installation steps, see [Installation and Build](#1.2).

---

## Purpose

Brida is a Burp Suite extension that lets pentesters invoke a target mobile application's own native functions during HTTP interception. The motivating problem is straightforward: when a mobile app encrypts, signs, or obfuscates its HTTP traffic using keys or algorithms that are device-bound or otherwise non-extractable, a tester cannot simply replay or modify intercepted messages without also re-implementing the application's cryptographic logic. Brida eliminates that re-implementation step by letting the target app perform its own encoding, decoding, signing, or verification on demand, driven by Burp Suite.

This is accomplished by connecting Burp Suite (via a Java extension) to a Frida instrumentation session (via a Python RPC bridge), so that functions exported from a Frida agent running inside the target process are callable directly from Burp Suite's request/response pipeline.

---

## Core Concept

The central idea is that any function exported from a Frida script (`rpc.exports`) can be called as a named operation from within Burp Suite. The Burp extension sends a parameter value (e.g., a raw HTTP body), Frida executes the target app's own code against it, and the return value flows back into Burp Suite where it can replace part of the request or response.

**Component roles:**

| Layer | Technology | Primary file(s) | Role |
|---|---|---|---|
| Burp Extension | Java | `src/main/java/burp/BurpExtender.java` | GUI, plugin engine, RPC calls |
| Pyro Bridge | Python | `bridaServicePyro.py` | Pyro4 RPC server, Frida device/process management |
| Frida Agent | JavaScript | `brida.js`, `androidDefaultHooks.js`, `iosDefaultHooks.js`, `bridaFunctions.js` | Hooks, `rpc.exports`, binary inspection |

**Data flow overview:**

```mermaid
flowchart LR
    A["Burp Suite\n(Java Extension)"] -->|"Pyro4 RPC\ncallexportfunction(name, args)"| B["bridaServicePyro.py\n(Python Pyro4 Daemon)"]
    B -->|"exports_sync(name, args)\nFrida IPC"| C["Frida Agent\n(JS in target process)"]
    C -->|"return value"| B
    B -->|"result"| A
```

Sources: [README.md:1-40](), [src/main/java/burp/BurpExtender.java:383-391]()

---

## Capabilities Summary

Brida groups its capabilities into two broad categories:

### 1. One-Click Security Hooks

Pre-built Frida hooks for common mobile assessment tasks are exposed as buttons in the **Hooks and Functions** tab. These are registered at startup by `initializeDefaultHooks()` in `BurpExtender` [src/main/java/burp/BurpExtender.java:330-362]().

**Android hooks include:**
- SSL pinning bypass (with/without CA certificate, OkHttp)
- Root detection bypass
- Fingerprint bypass (two variants)
- KeyStore tracing
- Cipher/crypto tracing

**iOS hooks include:**
- SSL pinning bypass (iOS 10–13)
- Jailbreak detection bypass
- Touch ID bypass
- CommonCrypto tracing
- Keychain dump, Data Protection key enumeration, FairPlay decryption
- Swift name demangling

### 2. Custom Plugin Engine

The plugin engine lets users graphically create Burp Suite plugins that invoke Frida-exported functions on HTTP traffic, without writing Java or Python code. Four plugin types are supported:

| Plugin Type | Burp Interface | Class | Trigger |
|---|---|---|---|
| `IHttpListener` | `IHttpListener` / `IProxyListener` | `BridaHttpListenerPlugin` | Every request or response |
| `IMessageEditorTab` | `IMessageEditorTabFactory` | `BridaMessageEditorPlugin` | Message editor tab open/edit |
| `IContextMenu` | `IContextMenuFactory` | `BridaContextMenuPlugin` | Right-click context menu |
| `JButton` | N/A | `BridaButtonPlugin` | Button click in Brida panel |

Plugins can be exported to CSV and re-imported, enabling sharing across teams.

### 3. Binary Analysis and Trapping

The **Analysis** tab presents a JTree view of the target binary's classes, methods, imports, and exports, loaded from Frida at runtime. From this view, users can:
- Add **inspection hooks** (print arguments and return value on each call)
- Add **tamper hooks** (change the return value dynamically)

Active traps are displayed in a `TrapTableModel`-backed `JTable`.

### 4. External Integration

For scenarios exceeding the built-in plugin engine's capabilities, the **Stub Generation** feature produces Java or Python code that external Burp extensions can paste in to call Frida functions via Brida's Pyro bridge (using Pyrolite from Java, or Pyro4 from Python). See [External Integration Examples](#5) for detail.

Sources: [README.md:22-39](), [src/main/java/burp/BurpExtender.java:330-362]()

---

## Major Components

**Component map linking capabilities to code entities:**

```mermaid
flowchart TB
    subgraph Java["Java Extension (burp package)"]
        BE["BurpExtender\n(registerExtenderCallbacks,\nexecutePyroCall)"]
        CP["CustomPlugin\n(abstract base)"]
        BHLP["BridaHttpListenerPlugin"]
        BMEP["BridaMessageEditorPlugin"]
        BCMP["BridaContextMenuPlugin"]
        BBP["BridaButtonPlugin"]
        DH["DefaultHook\n(data class)"]
        TTM["TrapTableModel"]
        CPTM["CustomPluginsTableModel"]
    end
    subgraph Python["Python Bridge"]
        BSP["bridaServicePyro.py\n(BridaServicePyro class)"]
    end
    subgraph JS["Frida Agent (JavaScript)"]
        BJ["brida.js\n(rpc.exports aggregator)"]
        ADH["androidDefaultHooks.js"]
        IDH["iosDefaultHooks.js"]
        BF["bridaFunctions.js"]
    end

    BE -->|"spawns process"| BSP
    BE -->|"PyroProxy RPC"| BSP
    BSP -->|"frida.attach / frida.spawn"| BJ
    BJ --> ADH
    BJ --> IDH
    BJ --> BF
    BE --> CP
    CP --> BHLP
    CP --> BMEP
    CP --> BCMP
    CP --> BBP
    BE --> DH
    DH --> BBP
    DH --> TTM
    BBP --> CPTM
```

Sources: [src/main/java/burp/BurpExtender.java:116-204]()

---

## Repository Structure

```
Brida/
├── src/main/java/burp/
│   ├── BurpExtender.java          # Main extension class, GUI, lifecycle
│   ├── CustomPlugin.java          # Abstract plugin base + enumerations
│   ├── BridaHttpListenerPlugin.java
│   ├── BridaMessageEditorPlugin.java
│   ├── BridaContextMenuPlugin.java
│   ├── BridaButtonPlugin.java
│   ├── DefaultHook.java
│   ├── TrapTableItem.java
│   ├── TrapTableModel.java
│   └── CustomPluginsTableModel.java
├── src/main/resources/res/
│   └── bridaServicePyro.py        # Bundled Python Pyro4 server
├── FridaScripts/
│   ├── brida.js                   # rpc.exports aggregator
│   ├── androidDefaultHooks.js
│   ├── iosDefaultHooks.js
│   ├── bridaFunctions.js
│   └── package.json               # frida-compile build definition
├── examples/                      # External integration examples
└── Demo/                          # Android and iOS demo apps
```

Sources: [src/main/java/burp/BurpExtender.java:1-115](), [README.md:41-92]()

---

## Platform Support

Brida targets mobile platforms as its primary use case but inherits Frida's full platform support:

| Platform | Connection mode | Notes |
|---|---|---|
| Android (rooted) | USB / Remote | frida-server on device |
| iOS (jailbroken) | USB / Remote | frida-server on device |
| Android / iOS (unrooted) | USB / Remote | frida-gadget patched into APK/IPA |
| Windows / macOS / Linux | Local | frida-server or local process |
| Remote host | Host (`host:port`) | Frida remote device manager |
| Specific device ID | Device | Multiple connected devices |

The device selection is configured in the Brida **Configuration** tab via radio buttons (`remoteRadioButton`, `usbRadioButton`, `localRadioButton`, `hostRadioButton`, `deviceRadioButton`) [src/main/java/burp/BurpExtender.java:143-148]() and passed to `bridaServicePyro.py` at session start.

Sources: [README.md:13](), [src/main/java/burp/BurpExtender.java:643-677]()

---

## Authors and Credits

- **Federico Dotta** and **Piergiovanni Cipolloni** — original authors (HN Security)
- **Maurizio Agazzini** — contributor
- Frida script contributions from Marco Ivaldi, Luca Baggio, and numerous open-source Frida projects (listed in [README.md:117-138]())

Sources: [README.md:110-138](), [src/main/java/burp/BurpExtender.java:383-388]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [pom.xml](pom.xml)
- [res/brida.js](res/brida.js)
- [res/bridaServicePyro.py](res/bridaServicePyro.py)

</details>



This page describes the three-layer architecture of Brida, the communication protocols between layers, and the end-to-end data flow from HTTP interception in Burp Suite to function execution in a Frida-instrumented process and back. For installation steps and build configuration, see [Installation and Build](#1.2). For details on individual Java subsystems, see [Burp Suite Extension](#2).

---

## Overview

Brida is structured as three distinct runtime layers that execute in separate processes and communicate over well-defined interfaces:

| Layer | Runtime | Primary File(s) | Role |
|---|---|---|---|
| **Java Burp Extension** | JVM inside Burp Suite | `src/…/BurpExtender.java` | UI, HTTP interception, plugin engine |
| **Python Pyro Server** | CPython subprocess | `res/bridaServicePyro.py` | Frida session management, RPC relay |
| **JavaScript Frida Agent** | Frida V8/QuickJS runtime | `res/brida.js` et al. | Instrumentation, exported functions |

The Java layer never communicates directly with Frida. All Frida interactions are relayed through the Python process, which owns the `frida` Python package and the Frida session.

Sources: [README.md:13-13](), [res/bridaServicePyro.py:1-144](), [res/brida.js:1-76](), [pom.xml:96-108]()

---

## Layer 1 — Java Burp Extension

The Java layer is a standard Burp Suite extension. Its entry point is `BurpExtender`, which implements `IBurpExtender`. It is responsible for:

- Registering the GUI tab and all Burp callbacks (`IHttpListener`, `IProxyListener`, `IMessageEditorTabFactory`, `IContextMenuFactory`)
- Spawning and killing the Python Pyro server subprocess
- Initiating Frida session lifecycle commands (spawn, attach, detach, reload) by calling into the Python layer
- Executing all custom plugin logic and routing results back to Burp HTTP messages
- Providing `executePyroCall` — the single static method through which all Java-to-Python RPC calls are made

The Java layer depends on two libraries to speak the Pyro4 wire protocol from Java:

- `net.razorvine:pyrolite` — Java Pyro4 client implementation
- `net.razorvine:serpent` — Serializer for Pyro4 data exchange

Sources: [pom.xml:96-108](), [README.md:41-60]()

---

## Layer 2 — Python Pyro Server

The Python layer runs as a child process started by `BurpExtender`. It hosts a single Pyro4 daemon that exposes the `BridaServicePyro` class as a remotely callable object.

**Startup sequence:**

1. `BurpExtender` spawns the Python interpreter with `bridaServicePyro.py`, passing `host` and `port` as command-line arguments.
2. The script creates a `Pyro4.Daemon` bound to that host and port.
3. `BridaServicePyro` is registered under the fixed object ID `BridaServicePyro`.
4. The daemon prints `"Ready."` to stdout, which the Java side reads to confirm readiness.
5. `daemon.requestLoop()` blocks and serves RPC calls indefinitely.

**Key methods exposed via Pyro4:**

| Method | Purpose |
|---|---|
| `attach_application` | Attach Frida to a running process by PID or name |
| `spawn_application` | Spawn an application and attach Frida to it |
| `resume_application` | Resume a spawned (paused) process |
| `reload_script` | Re-read and reload the Frida JS script from disk |
| `disconnect_application` | Kill the target process |
| `detach_application` | Detach Frida without killing the process |
| `callexportfunction` | Call a named function from `rpc.exports` in the loaded script |
| `shutdown` | Shut down the Pyro4 daemon (one-way call) |

The `callexportfunction` method uses `self.script.exports_sync` to synchronously call Frida exported functions:

```
method_to_call = getattr(self.script.exports_sync, methodName)
return_value = method_to_call(*s)
```

The `Unbuffered` wrapper class is applied to `sys.stdout` and `sys.stderr` to prevent Python's output buffering from stalling the Java process that reads its stdout.

**Device selection** inside both `attach_application` and `spawn_application` is controlled by a `device` string argument:

| `device` value | Frida API used |
|---|---|
| `"local"` | `frida.get_local_device()` |
| `"usb"` | `frida.get_usb_device()` |
| `"remote"` | `frida.get_remote_device()` |
| `"device"` | `frida.get_device(host_port_device_id)` |
| _(anything else)_ | `frida.get_device_manager().add_remote_device(host_port_device_id)` |

Sources: [res/bridaServicePyro.py:1-144]()

---

## Layer 3 — JavaScript Frida Agent

The Frida agent runs inside the target mobile process. It is a JavaScript file loaded via the Frida scripting API. The primary file is `res/brida.js`, which aggregates three modules:

| Import source | Contents |
|---|---|
| `./androidDefaultHooks.js` | Android SSL pinning bypass, root detection bypass, KeyStore/Cipher tracing |
| `./iosDefaultHooks.js` | iOS SSL pinning bypass, Touch ID bypass, jailbreak detection bypass, Keychain dump, etc. |
| `./bridaFunctions.js` | Class/module enumeration, method search, generic tracing, return value modification |

All exported functions are declared in `rpc.exports`:

```js
rpc.exports = {
    androidpinningwithca1, ..., ios10pinning, ...,
    getallclasses, ..., trace, changereturnvalue, getplatform,
    exportedfunction: function() { /* user-defined */ }
}
```

> **Important constraint:** Pyro4 internally converts all method names to lowercase. Therefore, **no uppercase characters may appear in any `rpc.exports` key**. This is documented as a comment at [res/brida.js:66-66]().

Sources: [res/brida.js:1-76]()

---

## Inter-Layer Communication

**Component topology diagram:**

```mermaid
graph TD
    A["Burp Suite Process (JVM)"]
    B["BurpExtender (Java)"]
    C["executePyroCall (static method)"]
    D["Pyrolite client (net.razorvine:pyrolite)"]
    E["Python subprocess"]
    F["Pyro4.Daemon"]
    G["BridaServicePyro (Python object)"]
    H["frida Python package"]
    I["Frida session + Script"]
    J["rpc.exports (brida.js)"]

    A --> B
    B --> C
    C --> D
    D -->|"Pyro4 wire protocol (TCP)"| F
    F --> G
    G --> H
    H --> I
    I --> J
```

**Protocol stack:**

| Connection | Protocol | Transport |
|---|---|---|
| Java → Python | Pyro4 RPC (Pyrolite on Java side, Pyro4 on Python side) | TCP (localhost by default) |
| Python → Frida agent | Frida `exports_sync` / `script.exports` | In-process IPC (managed by `frida` library) |
| Frida agent → target process | Frida instrumentation (V8/QuickJS injection) | In-process |

Sources: [pom.xml:96-108](), [res/bridaServicePyro.py:114-124](), [res/brida.js:54-76]()

---

## End-to-End Data Flow

The following sequence diagram shows what happens when a custom plugin intercepts an HTTP request, calls a Frida function to transform data, and returns the modified request.

**Sequence: HTTP request intercepted → Frida function called → modified request returned**

```mermaid
sequenceDiagram
    participant Burp as "Burp Suite (IHttpListener)"
    participant Plugin as "BridaHttpListenerPlugin (Java)"
    participant BurpExt as "BurpExtender.executePyroCall"
    participant Pyrolite as "Pyrolite RPC client"
    participant PyroSrv as "BridaServicePyro.callexportfunction"
    participant FridaLib as "frida.script.exports_sync"
    participant Agent as "rpc.exports (brida.js)"

    Burp->>Plugin: "processHttpMessage()"
    Plugin->>Plugin: "extractParameter()"
    Plugin->>BurpExt: "callFrida(functionName, args)"
    BurpExt->>Pyrolite: "proxy.callexportfunction(name, args)"
    Pyrolite->>PyroSrv: "Pyro4 TCP call"
    PyroSrv->>FridaLib: "exports_sync.<methodName>(*args)"
    FridaLib->>Agent: "JavaScript function execution"
    Agent-->>FridaLib: "return value"
    FridaLib-->>PyroSrv: "Python return"
    PyroSrv-->>Pyrolite: "Pyro4 TCP response"
    Pyrolite-->>BurpExt: "Java return value"
    BurpExt-->>Plugin: "transformed bytes"
    Plugin->>Burp: "setRequest() / setResponse()"
```

Sources: [res/bridaServicePyro.py:114-124](), [res/brida.js:54-76](), [README.md:33-38]()

---

## Frida Session Lifecycle

The Python layer manages the entire Frida session lifecycle. The Java extension triggers transitions by calling Pyro4 methods.

**State diagram:**

```mermaid
stateDiagram-v2
    [*] --> "No Session"
    "No Session" --> "Spawned": "spawn_application()"
    "Spawned" --> "Attached + Paused": "session.attach(pid)"
    "Attached + Paused" --> "Running": "resume_application()"
    "No Session" --> "Running": "attach_application()"
    "Running" --> "Running": "reload_script()"
    "Running" --> "No Session": "detach_application()"
    "Running" --> "No Session": "disconnect_application()"
```

Sources: [res/bridaServicePyro.py:27-112]()

---

## Component-to-File Mapping

This table maps the major named components of the architecture to their source files.

| Component | File | Key Symbol |
|---|---|---|
| Burp extension entry point | `src/…/BurpExtender.java` | `BurpExtender` |
| Pyro RPC call dispatcher (Java) | `src/…/BurpExtender.java` | `executePyroCall` |
| Python Pyro server | `res/bridaServicePyro.py` | `BridaServicePyro` |
| Frida agent root | `res/brida.js` | `rpc.exports` |
| Android hook library | `res/androidDefaultHooks.js` | module exports |
| iOS hook library | `res/iosDefaultHooks.js` | module exports |
| Utility/analysis functions | `res/bridaFunctions.js` | `getallclasses`, `trace`, etc. |
| HTTP listener plugin | `src/…/BridaHttpListenerPlugin.java` | `BridaHttpListenerPlugin` |
| Message editor tab plugin | `src/…/BridaMessageEditorPlugin.java` | `BridaMessageEditorPlugin` |
| Context menu plugin | `src/…/BridaContextMenuPlugin.java` | `BridaContextMenuPlugin` |
| Button plugin | `src/…/BridaButtonPlugin.java` | `BridaButtonPlugin` |

Sources: [res/bridaServicePyro.py:1-10](), [res/brida.js:1-50](), [pom.xml:1-117]()

---

# Page: Installation and Build

# Installation and Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [build.gradle](build.gradle)
- [libs/rsyntaxtextarea-2.6.1.edited.jar](libs/rsyntaxtextarea-2.6.1.edited.jar)
- [pom.xml](pom.xml)
- [res/package.json](res/package.json)
- [res/tsconfig.json](res/tsconfig.json)

</details>



This page documents all prerequisites, build procedures, and loading steps needed to get Brida running. It covers the Java extension JAR build (Gradle and Maven), the Frida JavaScript agent compilation pipeline, and how to connect all runtime components.

For background on what each component does at runtime, see [System Architecture](#1.1). For documentation on the Python Pyro bridge that Brida starts as a subprocess, see [Python Pyro Server](#3). For the Frida JavaScript agent scripts themselves, see [Frida Agent Scripts](#4).

---

## Version Compatibility

Brida 0.6 introduced a split in supported Frida versions due to breaking changes in the Frida 17 JavaScript API.

| Brida Version | Frida Version | frida-compile Required |
|---|---|---|
| `>= 0.6` (current) | `>= 17` | No (bundled in npm workflow) |
| `<= 0.6pre` | `< 17` | Yes (`frida-compile@10.2.5`) |

---

## Prerequisites

All three runtime layers must be present for Brida to function. The diagram below maps each layer to the specific software it requires.

**Runtime layer to prerequisite mapping:**

```mermaid
graph TD
  A["Burp Suite Extension (BridaXX.jar)"] -->|"loads into"| B["Burp Suite (Community or Pro)"]
  A -->|"spawns subprocess"| C["bridaServicePyro.py"]
  C -->|"requires"| D["Python: frida package"]
  C -->|"requires"| E["Python: pyro4 package"]
  C -->|"connects to"| F["frida-server on device"]
  G["Frida JS Agent (bridaGeneratedCompiledOutput.js)"] -->|"loaded by"| C
  G -->|"compiled by"| H["Node.js + npm + frida-compile"]
  F -->|"runs on"| I["Jailbroken iOS or Rooted Android device"]
```

Sources: [README.md:41-77]()

### Required Software

| Component | Package / Tool | Notes |
|---|---|---|
| Burp Suite | Community or Pro | Any recent version |
| Python | `frida` | `pip install frida frida-tools pyro4` |
| Python | `pyro4` | Same install command |
| Node.js | `node`, `npm` | Must be on system `PATH`; macOS PATH issues are common — see README note |
| frida-server | N/A | Must run on the target device (iOS jailbroken, Android rooted), or use `frida-gadget` in the app |

> **macOS PATH note:** Burp Suite on macOS may not inherit the shell `PATH`. If `node` or `npm` cannot be found at extension load time, consult the workaround referenced in [README.md:48]().

### Legacy Requirement (frida < 17 only)

For Brida `<= 0.6pre`, `frida-compile` version `10.2.5` must be installed explicitly:

```
npm install frida-compile@10.2.5
```

This is not needed for current versions of Brida.

Sources: [README.md:41-77](), [res/package.json:1-30]()

---

## Installing the Pre-built JAR

There are two ways to install without building from source.

### From GitHub Releases

1. Download `BridaXX.jar` from the Releases page.
2. In Burp Suite: **Extender → Extensions → Add → Select JAR file**.

### From BApp Store

1. In Burp Suite: **Extender → BApp Store → search "Brida" → Install**.

> BApp Store releases lag behind GitHub. For the latest version, prefer the GitHub release.

Sources: [README.md:53-61]()

---

## Building from Source

Brida's Java extension can be built with either Gradle or Maven. Both produce a fat JAR that bundles all dependencies.

**Build pipeline overview:**

```mermaid
flowchart LR
  subgraph "Gradle Build"
    G1["build.gradle"] -->|"jar task"| G2["rsyntaxtextarea-2.6.1.edited.jar\n(libs/ folder)"]
    G1 -->|"mavenCentral()"| G3["burp-extender-api\ncommons-lang3\ncommons-codec\njson\npyrolite\nserpent"]
    G2 --> G4["BridaXX.jar (fat jar)"]
    G3 --> G4
    G1 -->|"bundles res/"| G5["res/brida.js, package.json, etc"]
    G5 --> G4
  end
  subgraph "Maven Build"
    M1["pom.xml"] -->|"mvn install (manual step)"| M2["rsyntaxtextarea 2.6.1.edited\n(local Maven repo)"]
    M1 -->|"maven-assembly-plugin"| M3["jar-with-dependencies"]
    M2 --> M3
  end
```

Sources: [build.gradle:1-33](), [pom.xml:1-117]()

### Building with Gradle (Recommended)

The `jar` task in [build.gradle:24-33]() collects all runtime dependencies, includes the local `libs/rsyntaxtextarea-2.6.1.edited.jar`, and copies the contents of the `res/` directory into the JAR under the `res/` path:

```
./gradlew jar
```

The output JAR is placed in `build/libs/`. No manual dependency installation is needed because `rsyntaxtextarea` is already compiled in `libs/`.

**Gradle dependencies declared in [build.gradle:12-20]():**

| Artifact | Version |
|---|---|
| `burp-extender-api` | latest (`+`) |
| `commons-lang3` | `3.7` |
| `commons-codec` | `1.14` |
| `json` | `20171018` |
| `pyrolite` | `4.30` |
| `serpent` | `1.23` |
| `rsyntaxtextarea-2.6.1.edited.jar` | local file in `libs/` |

Sources: [build.gradle:1-33]()

### Building with Maven

Maven requires the modified `RSyntaxTextArea` to be installed into the local Maven repository before the build can succeed. This is a one-time step:

```
mvn install:install-file \
  -Dfile=path/to/rsyntaxtextarea-2.6.1.edited.jar \
  -DgroupId=com.fifesoft \
  -DartifactId=rsyntaxtextarea \
  -Dversion=2.6.1.edited \
  -Dpackaging=jar
```

After that, build with:

```
mvn package
```

The `maven-assembly-plugin` is configured in [pom.xml:21-53]() to run the `jar-with-dependencies` descriptor during the `package` phase. The output is `target/Brida-<version>-jar-with-dependencies.jar`.

**Maven dependency declarations in [pom.xml:67-116]():**

| `groupId` | `artifactId` | `version` |
|---|---|---|
| `net.portswigger.burp.extender` | `burp-extender-api` | `1.7.22` |
| `org.apache.commons` | `commons-lang3` | `3.7` |
| `commons-codec` | `commons-codec` | `1.14` |
| `org.json` | `json` | `20171018` |
| `net.razorvine` | `pyrolite` | `4.30` |
| `net.razorvine` | `serpent` | `1.23` |
| `com.fifesoft` | `rsyntaxtextarea` | `2.6.1.edited` (local) |

The `RSyntaxTextArea` fork is maintained separately from the upstream project. Its source is referenced in the README and must be obtained separately before a Maven build.

Sources: [pom.xml:1-117](), [README.md:79-90]()

---

## Compiling the Frida JavaScript Agent

The Frida agent is written in JavaScript spread across multiple files and must be compiled into a single output file (`bridaGeneratedCompiledOutput.js`) using `frida-compile`. This step is only needed if you are modifying the agent scripts.

**JS agent build pipeline:**

```mermaid
flowchart LR
  A["res/brida.js\n(entry point)"] --> B["frida-compile"]
  C["res/androidDefaultHooks.js"] --> B
  D["res/iosDefaultHooks.js"] --> B
  E["res/bridaFunctions.js"] --> B
  F["node_modules/frida-java-bridge"] --> B
  G["node_modules/frida-objc-bridge"] --> B
  B --> H["res/bridaGeneratedCompiledOutput.js"]
```

Sources: [res/package.json:1-30]()

### npm Scripts

The `package.json` at [res/package.json:6-9]() defines three build variants:

| Script | Command | Effect |
|---|---|---|
| `npm run build` | `frida-compile brida.js -o bridaGeneratedCompiledOutput.js` | Single compile pass |
| `npm run build:watch` | `frida-compile brida.js -o bridaGeneratedCompiledOutput.js -w` | Watch mode, recompiles on change |
| `npm run build:compress` | `frida-compile brida.js -o bridaGeneratedCompiledOutput.js -c` | Compressed output |

Run these from inside the `res/` directory after installing dependencies:

```
cd res
npm install
npm run build
```

The compiled output `bridaGeneratedCompiledOutput.js` is what Brida loads into Frida at runtime via the Python bridge. The path to the directory containing this file is configured in the Burp Suite extension GUI.

### Dev Dependencies

Declared in [res/package.json:22-26]():

| Package | Role |
|---|---|
| `frida-compile` | Bundles modular JS into a single Frida-compatible script |
| `frida-java-bridge` | Android Java runtime interop |
| `frida-objc-bridge` | iOS Objective-C runtime interop |

Node.js `>= 12.0.0` is required ([res/package.json:27-29]()).

The `res/tsconfig.json` configures the TypeScript checker used by `frida-compile` for type-aware compilation even though the agent scripts are plain JavaScript ([res/tsconfig.json:1-35]()).

Sources: [res/package.json:1-30](), [res/tsconfig.json:1-35]()

---

## Loading the Extension into Burp Suite

Once the JAR exists (either downloaded or built), load it as follows:

1. Open Burp Suite.
2. Navigate to **Extender → Extensions**.
3. Click **Add**.
4. Set **Extension type** to `Java`.
5. Select the JAR file (`BridaXX.jar` or the Gradle/Maven output).
6. Click **Next**; the Brida tab should appear in the Burp Suite UI.

After loading, the extension UI requires configuration before use:

| Field | Value |
|---|---|
| **Python path** | Full path to the Python interpreter that has `frida` and `pyro4` installed |
| **Frida JS folder** | Directory containing `bridaGeneratedCompiledOutput.js` (the compiled agent) |
| **Application ID** | Bundle ID (iOS) or package name (Android) of the target application |

The Burp extension manages the lifecycle of `bridaServicePyro.py` — starting and killing it as a subprocess — using the Python path configured in the UI. For details on that subprocess, see [Python Pyro Server](#3).

Sources: [README.md:53-60]()

---

# Page: Burp Suite Extension

# Burp Suite Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/burp/BurpExtender.java](src/main/java/burp/BurpExtender.java)
- [src/main/java/burp/CustomPlugin.java](src/main/java/burp/CustomPlugin.java)

</details>



This page covers the Java layer of Brida: the Burp Suite extension that lives in the `burp` package under `src/main/java/burp/`. It describes the package layout, the principal classes, the GUI structure, and the relationships between subsystems. Detail on individual subsystems is covered in the child pages listed below.

For information on the Python Pyro bridge that this extension starts and communicates with, see [Python Pyro Server](#3). For the Frida agent scripts that the bridge loads into a target process, see [Frida Agent Scripts](#4).

---

## Package Overview

All Java source files are placed in the `burp` package, which is the conventional namespace for Burp Suite extensions. The package contains:

| Class / File | Role |
|---|---|
| `BurpExtender` | Main entry point; implements `IBurpExtender` |
| `CustomPlugin` | Abstract base class for all plugin types |
| `BridaHttpListenerPlugin` | `IHttpListener` / `IProxyListener` plugin |
| `BridaMessageEditorPlugin` | `IMessageEditorTabFactory` plugin |
| `BridaContextMenuPlugin` | `IContextMenuFactory` plugin |
| `BridaButtonPlugin` | `JButton`-based plugin in the hooks panel |
| `DefaultHook` | Data class representing a predefined or tree-derived hook |
| `TrapTableItem` | Row model for the graphical hooks trap table |
| `TrapTableModel` | `AbstractTableModel` backing the trap table |
| `CustomPluginsTableModel` | `AbstractTableModel` backing the custom plugins table |

Sources: [src/main/java/burp/BurpExtender.java:116-116](), [src/main/java/burp/CustomPlugin.java:28-28]()

---

## Class Hierarchy

**Class relationship diagram**

```mermaid
classDiagram
    class BurpExtender {
        +registerExtenderCallbacks()
        +actionPerformed()
        +initializeDefaultHooks()
        +executePyroCall()
        +addButtonToHooksAndFunctions()
    }
    class CustomPlugin {
        <<abstract>>
        +enable()
        +disable()
        +exportPlugin()
        +callFrida()
        +isPluginEnabled()
        +getParametersCustomPlugin()
    }
    class BridaHttpListenerPlugin {
        +processHttpMessage()
        +executeBridaFunction()
    }
    class BridaMessageEditorPlugin {
        +setMessage()
        +getMessage()
    }
    class BridaContextMenuPlugin {
        +createMenuItems()
        +executeAction()
    }
    class BridaButtonPlugin {
        +enable()
        +disable()
    }
    class DefaultHook {
        +name
        +fridaExportName
        +isInterceptorHook
        +parameters
        +isEnabled
    }
    class TrapTableItem {
        +getDefaultHook()
    }

    BurpExtender --> CustomPlugin : manages list of
    CustomPlugin <|-- BridaHttpListenerPlugin
    CustomPlugin <|-- BridaMessageEditorPlugin
    CustomPlugin <|-- BridaContextMenuPlugin
    CustomPlugin <|-- BridaButtonPlugin
    BurpExtender --> DefaultHook : creates via initializeDefaultHooks
    TrapTableItem --> DefaultHook : wraps
```

Sources: [src/main/java/burp/BurpExtender.java:116-116](), [src/main/java/burp/CustomPlugin.java:28-93]()

---

## Plugin Type System

`CustomPlugin` defines the enumeration `CustomPluginType` that identifies which Burp API surface a plugin implementation wraps:

| Enum Value | Concrete Class | Burp API |
|---|---|---|
| `IHTTPLISTENER` | `BridaHttpListenerPlugin` | `IHttpListener`, `IProxyListener` |
| `IMESSAGEEDITORTAB` | `BridaMessageEditorPlugin` | `IMessageEditorTabFactory` |
| `ICONTEXTMENU` | `BridaContextMenuPlugin` | `IContextMenuFactory` |
| `JBUTTON` | `BridaButtonPlugin` | Swing `JButton` in the hooks panel |

Each plugin is instantiated from the Custom Plugins UI form in `BurpExtender` and stored in the list managed by `CustomPluginsTableModel`.

Sources: [src/main/java/burp/CustomPlugin.java:88-93]()

---

## Shared Enumeration Types

These enumerations are defined as inner `enum` types inside `CustomPlugin` and are shared across all four plugin subtypes.

**`CustomPluginExecuteOnValues`** — when a plugin fires:

| Value | Meaning |
|---|---|
| `ALL` | Every request and response |
| `REQUESTS` | Requests only |
| `RESPONSES` | Responses only |
| `CONTEXT` | Context-menu invocation |
| `BUTTON` | Button click invocation |

**`CustomPluginExecuteValues`** — secondary filter condition:

| Value | Meaning |
|---|---|
| `ALWAYS` | Unconditionally |
| `PLAINTEXT` | When message contains a specific substring |
| `REGEX` | When message matches a regex |

**`CustomPluginParameterValues`** — how to extract the Frida function's input:

| Value | Description |
|---|---|
| `NONE` | No parameters |
| `COMPLETE` | Full request/response bytes |
| `HEADERS` | Headers section only |
| `BODY` | Body section only |
| `CONTEXT` | Highlighted selection (context menu only) |
| `REGEX` | Capture group(s) from a regex |
| `FIXED` | Literal value(s), `#,#`-separated |
| `POPUP` | Prompt the user with a dialog |

**`CustomPluginFunctionOutputValues`** — what to do with the Frida return value:

| Value | Description |
|---|---|
| `BRIDA` | Print to Brida console |
| `POPUP` | Show in a popup dialog |
| `CONTEXT` | Replace highlighted selection |
| `REGEX` | Replace regex match in message |
| `MESSAGE_EDITOR` | Display in a named message editor tab |
| `HEADERS` | Replace message headers |
| `BODY` | Replace message body |
| `COMPLETE_RECALCULATE` | Replace entire message, recalculate `Content-Length` |
| `COMPLETE_NOT_RECALCULATE` | Replace entire message, leave `Content-Length` as-is |

Sources: [src/main/java/burp/CustomPlugin.java:95-213]()

---

## GUI Layout

`BurpExtender` builds the entire UI in `registerExtenderCallbacks` on the Swing EDT via `SwingUtilities.invokeLater`. The top-level structure is a horizontal `JSplitPane`: the left side holds a vertical `JSplitPane` (tabs above, Brida console below); the right side holds the control button panel.

**GUI layout diagram**

```mermaid
graph TD
    mainPanel["mainPanel (JPanel)"]
    splitPane["splitPane (JSplitPane HORIZONTAL)"]
    consoleTabbedSplitPane["consoleTabbedSplitPane (JSplitPane VERTICAL)"]
    tabbedPanel["tabbedPanel (JTabbedPane)"]
    console["pluginConsoleTextArea (JEditorPane)"]
    rightSplitPane["rightSplitPane (JPanel, GridBagLayout)"]

    mainPanel --> splitPane
    splitPane --> consoleTabbedSplitPane
    splitPane --> rightSplitPane
    consoleTabbedSplitPane --> tabbedPanel
    consoleTabbedSplitPane --> console

    tabbedPanel --> t1["Tab: Configurations"]
    tabbedPanel --> t2["Tab: JS Editor"]
    tabbedPanel --> t3["Tab: Hooks and functions (JTabbedPane: Android / iOS / Other)"]
    tabbedPanel --> t4["Tab: Graphical analysis (JTree + search bar)"]
    tabbedPanel --> t5["Tab: Graphical hooks (trapTable JTable)"]
    tabbedPanel --> t6["Tab: Custom plugins (form + customPluginsTable JTable)"]
    tabbedPanel --> t7["Tab: Generate stubs (ITextEditor)"]
    tabbedPanel --> t8["Tab: Debug export (executeMethod panel)"]

    rightSplitPane --> b1["Server / App status labels"]
    rightSplitPane --> b2["Start/Kill server buttons"]
    rightSplitPane --> b3["Spawn/Attach/Kill/Detach buttons"]
    rightSplitPane --> b4["Reload JS / Compile buttons"]
    rightSplitPane --> b5["Tab-contextual buttons (show/hide by tab)"]
```

The right-hand buttons are conditionally shown or hidden by `showHideButtons(int selectedTabIndex)` when the active tab changes.

Sources: [src/main/java/burp/BurpExtender.java:434-1586]()

---

## Pyro Communication Path

`BurpExtender.executePyroCall` is the single static method through which every component in the extension talks to the Python Pyro server. Plugin classes call it indirectly through `CustomPlugin.callFrida`, which constructs a `PyroProxy` per call and then delegates to `executePyroCall`.

**Communication flow diagram**

```mermaid
sequenceDiagram
    participant Plugin as "CustomPlugin subclass"
    participant CF as "callFrida() [CustomPlugin]"
    participant EP as "executePyroCall() [BurpExtender]"
    participant PP as "PyroProxy (Pyrolite)"
    participant Pyro as "BridaServicePyro (Python)"
    participant Frida as "Frida Agent (JS)"

    Plugin->>CF: parameters (List<byte[]>)
    CF->>EP: pp, "callexportfunction", [exportName, args]
    EP->>PP: call("callexportfunction", ...)
    PP->>Pyro: Pyro4 RPC over TCP
    Pyro->>Frida: exports_sync.exportName(args)
    Frida-->>Pyro: return value (string)
    Pyro-->>PP: serialized result
    PP-->>EP: Object
    EP-->>CF: String result
    CF-->>Plugin: decoded/encoded byte[]
```

Sources: [src/main/java/burp/CustomPlugin.java:263-302]()

---

## Transformation Pipeline

The `Transformation` inner class (defined inside `BurpExtender`) represents a single encoding or decoding step. Lists of `Transformation` instances are chained as pipelines. Three pipeline fields exist on each plugin:

- `customPluginParameterEncoding` — applied to parameters before they are sent to Frida
- `customPluginOutputDecoding` — applied to the raw string returned by Frida
- `customPluginOutputEncoding` — applied to the decoded output before inserting it back into the message

The static helper methods `encodeCustomPluginValue` and `decodeCustomPluginOutput` in `CustomPlugin` iterate over these lists and apply each step in order.

Sources: [src/main/java/burp/CustomPlugin.java:446-472]()

---

## Default Hooks

`BurpExtender.initializeDefaultHooks` [src/main/java/burp/BurpExtender.java:330-362]() populates the Hooks and functions tab with pre-built `DefaultHook` instances organized into three sub-tabs:

| Sub-tab | Hooks |
|---|---|
| **Android** | SSL pinning bypass (CA + no-CA), OkHttp hostname verifier, root detection, keystore tracing, crypto tracing, fingerprint bypass 1 & 2 |
| **iOS** | SSL pinning bypass (iOS 10–13), jailbreak bypass, TouchID bypass, crypto tracing |
| **Other** | (extensible via tree-based analysis) |

Each `DefaultHook` is passed to `addButtonToHooksAndFunctions`, which creates a `BridaButtonPlugin` entry and adds a `JButton` to the appropriate platform panel.

For detail on `DefaultHook` fields and construction, see [DefaultHook Data Class](#2.4). For detail on `BridaButtonPlugin`, see [Button Plugin](#2.2.4).

---

## Subsystem Map

The diagram below maps each subsystem name used in this wiki to the concrete Java class and source file that implements it.

**Subsystem-to-class mapping**

```mermaid
graph LR
    subgraph "src/main/java/burp/"
        BE["BurpExtender.java\nBurpExtender"]
        CP["CustomPlugin.java\nCustomPlugin (abstract)"]
        HL["BridaHttpListenerPlugin.java\nBridaHttpListenerPlugin"]
        ME["BridaMessageEditorPlugin.java\nBridaMessageEditorPlugin"]
        CM["BridaContextMenuPlugin.java\nBridaContextMenuPlugin"]
        BP["BridaButtonPlugin.java\nBridaButtonPlugin"]
        DH["DefaultHook.java\nDefaultHook"]
        TTI["TrapTableItem.java\nTrapTableItem"]
        TTM["TrapTableModel.java\nTrapTableModel"]
        CPTM["CustomPluginsTableModel\n(inner class of BurpExtender)"]
    end

    BE -- "manages" --> CP
    CP -- "extended by" --> HL
    CP -- "extended by" --> ME
    CP -- "extended by" --> CM
    CP -- "extended by" --> BP
    BE -- "creates" --> DH
    DH -- "wrapped by" --> TTI
    TTI -- "displayed in" --> TTM
    CP -- "displayed in" --> CPTM
```

Sources: [src/main/java/burp/BurpExtender.java:116-116](), [src/main/java/burp/CustomPlugin.java:28-93]()

---

## Child Pages

| Page | Topic |
|---|---|
| [BurpExtender Main Class](#2.1) | `registerExtenderCallbacks`, Pyro lifecycle, Frida session control, `actionPerformed`, settings persistence, `executePyroCall` |
| [Custom Plugin Engine](#2.2) | `CustomPlugin` abstract class, all enumerations, `Transformation` pipeline, `callFrida`, `exportPlugin` |
| [HTTP Listener Plugin](#2.2.1) | `BridaHttpListenerPlugin`, tool flag filtering, parameter extraction, all output modes |
| [Message Editor Tab Plugin](#2.2.2) | `BridaMessageEditorPlugin`, `setMessage`/`getMessage` paths, output location modes |
| [Context Menu Plugin](#2.2.3) | `BridaContextMenuPlugin`, `createMenuItems`, `executeAction`, CONTEXT selection, POPUP output |
| [Button Plugin](#2.2.4) | `BridaButtonPlugin`, `DefaultHook` construction paths, `CustomPluginsTableModel` |
| [Graphical Analysis and Trap Table](#2.3) | Tree-based binary analysis UI, `TreePopup`, `TrapTableItem`, `TrapTableModel` |
| [DefaultHook Data Class](#2.4) | `DefaultHook` fields, `initializeDefaultHooks`, predefined Android/iOS entries |

---

# Page: BurpExtender Main Class

# BurpExtender Main Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/burp/BridaThread.java](src/main/java/burp/BridaThread.java)
- [src/main/java/burp/BurpExtender.java](src/main/java/burp/BurpExtender.java)

</details>



`BurpExtender` is the root class of the Java Burp Suite extension layer. It serves as the single point of registration with Burp, owns the entire extension UI, manages the Python Pyro server subprocess, controls the Frida session lifecycle, and dispatches all GUI events to the appropriate subsystems.

This page covers the internals of `BurpExtender.java` only. For the custom plugin subsystem built on top of it, see [Custom Plugin Engine](#2.2). For the Python bridge it communicates with, see [Python Pyro Server](#3).

---

## Class Declaration

[src/main/java/burp/BurpExtender.java:116-116]()

```
public class BurpExtender implements IBurpExtender, ITab, ActionListener, MouseListener, IExtensionStateListener
```

| Interface | Role |
|---|---|
| `IBurpExtender` | Entry point; Burp calls `registerExtenderCallbacks` |
| `ITab` | Registers a top-level tab in Burp's UI |
| `ActionListener` | Handles all button clicks via a central `actionPerformed` dispatcher |
| `MouseListener` | Handles right-click and tree-click events in the analysis view |
| `IExtensionStateListener` | Allows cleanup on extension unload |

Platform constants used throughout the codebase:

| Constant | Value | Meaning |
|---|---|---|
| `PLATFORM_ANDROID` | `0` | Android target |
| `PLATFORM_IOS` | `1` | iOS target |
| `PLATFORM_GENERIC` | `2` | Other / generic |

Sources: [src/main/java/burp/BurpExtender.java:116-121]()

---

## Entry Point: `registerExtenderCallbacks`

`registerExtenderCallbacks` is called once by Burp when the extension loads.

**Initialization sequence (summary):**

**Initialization flow diagram**

```mermaid
flowchart TD
    A["registerExtenderCallbacks(IBurpExtenderCallbacks)"] --> B["Store callbacks and helpers"]
    B --> C["Register IExtensionStateListener"]
    C --> D["Initialize stdout / stderr PrintWriters"]
    D --> E["Set state flags\nserverStarted=false\napplicationSpawned=false"]
    E --> F["Copy bridaServicePyro.py\nfrom JAR resources to java.io.tmpdir"]
    F --> G["SwingUtilities.invokeLater()\nbuild GUI on EDT"]
    G --> H["callbacks.addSuiteTab(BurpExtender.this)"]
```

The Python server script is extracted from the JAR's resource path (`res/bridaServicePyro.py`) and written to the OS temporary directory so it can be executed as an external process at runtime.

[src/main/java/burp/BurpExtender.java:364-1588]()

### State Flags

Three boolean fields track the global state of the extension:

| Field | Default | Meaning |
|---|---|---|
| `serverStarted` | `false` | Pyro server subprocess is running |
| `applicationSpawned` | `false` | Frida is attached to the target application |
| `customPluginEnabled` | `false` | At least one custom plugin is active |

Sources: [src/main/java/burp/BurpExtender.java:167-169]()

---

## GUI Structure

The UI is constructed inside a `SwingUtilities.invokeLater` call. The top-level layout is a horizontal `JSplitPane` with a weighted 90/10 split: the left holds a vertically split pane (tabs on top, console on bottom), and the right holds a column of action buttons.

**GUI layout diagram**

```mermaid
graph TD
    mainPanel["mainPanel (BoxLayout Y)"] --> splitPane["JSplitPane HORIZONTAL (90/10)"]
    splitPane --> left["consoleTabbedSplitPane\nJSplitPane VERTICAL (70/30)"]
    splitPane --> right["rightSplitPane\nGridBagLayout (buttons)"]

    left --> tabbedPanel["JTabbedPane"]
    left --> console["pluginConsoleTextArea\nJEditorPane (HTML)"]

    tabbedPanel --> t1["Configurations\nconfigurationConfPanel"]
    tabbedPanel --> t2["JS Editor\njsEditorTextArea (TextEditorPane)"]
    tabbedPanel --> t3["Hooks and functions\ntabbedPanelHooks"]
    tabbedPanel --> t4["Graphical analysis\ntreeSearchPanel"]
    tabbedPanel --> t5["Graphical hooks\ntrapTableScrollPane"]
    tabbedPanel --> t6["Custom plugins\ncustomPluginsplitPane"]
    tabbedPanel --> t7["Generate stubs\nstubTextEditor"]
    tabbedPanel --> t8["Debug export\nexecuteMethodPanel"]

    t3 --> h1["Android\nandroidHooksPanel"]
    t3 --> h2["iOS\niOSHooksPanel"]
    t3 --> h3["Other\ngenericHooksPanel"]
```

Sources: [src/main/java/burp/BurpExtender.java:434-1586]()

### Configuration Tab Fields

The **Configurations** tab contains all settings needed to connect Burp to Frida via Pyro. Each field is pre-populated from persisted settings (see [Settings Persistence](#settings-persistence)).

| UI Field / Widget | Setting key | Default value |
|---|---|---|
| `useVirtualEnvCheckBox` | `useVirtualEnvCheckBox` | `false` |
| `pythonPathVenv` | `pythonPath` | `/usr/bin/python` (Linux) or `C:\python27\python` (Windows) |
| `pyroHost` | `pyroHost` | `localhost` |
| `pyroPort` | `pyroPort` | `9999` |
| `fridaPath` | `fridaPath` | `/opt/burp/brida/` (Linux) or `C:\burp\brida\` (Windows) |
| `applicationId` | `applicationId` | `org.test.application` |
| `hostPortDevice` | `hostPortDevice` | *(empty)* |
| Device radio buttons | `device` | `remote` |

The device mode radio buttons map to these stored values:

| Radio button label | Stored value |
|---|---|
| Frida Remote | `remote` |
| Frida USB | `usb` |
| Frida Local | `local` |
| Frida Host | `host` |
| Frida Device | `device` |

Sources: [src/main/java/burp/BurpExtender.java:510-688]()

### Right-Side Button Panel

The right panel contains buttons visible at all times. Their visibility relative to the active tab is controlled by `showHideButtons(int tabIndex)`, which is invoked whenever the tab selection changes.

**Button-to-action mapping diagram**

```mermaid
flowchart LR
    subgraph "Server lifecycle"
        startServer["startServer"]
        killServer["killServer"]
    end
    subgraph "Frida session"
        spawnApplication["spawnApplication"]
        compileSpawnApplication["compileSpawnApplication"]
        attachApplication["attachApplication"]
        compileAttachApplication["compileAttachApplication"]
        killApplication["killApplication"]
        detachApplication["detachApplication"]
        reloadScript["reloadScript"]
        compileReloadScript["compileReloadScript"]
        detachAll["detachAll"]
    end
    subgraph "Tab: Configurations"
        saveSettingsToFile["saveSettingsToFile"]
        loadSettingsFromFile["loadSettingsFromFile"]
    end
    subgraph "Tab: JS Editor"
        loadJsFile["loadJsFile"]
        saveJsFile["saveJsFile"]
    end
    subgraph "Tab: Debug export"
        executeMethod["executeMethod"]
    end
    subgraph "Tab: Generate stubs"
        generateJavaStub["generateJavaStub"]
        generatePythonStub["generatePythonStub"]
    end
    subgraph "Tab: Graphical analysis"
        loadTree["loadTree"]
    end
    subgraph "Tab: Graphical hooks"
        removeAllGraphicalHooks["removeAllGraphicalHooks"]
    end
    subgraph "Tab: Custom plugins"
        enablePlugin["enablePlugin"]
        exportPlugins["exportPlugins"]
        importPlugins["importPlugins"]
    end
```

Sources: [src/main/java/burp/BurpExtender.java:1431-1571]()

---

## Pyro Server Process Lifecycle

The Pyro server is the Python bridge (`bridaServicePyro.py`) that Brida runs as a subprocess. It is started and stopped via the right-panel buttons.

**Server lifecycle diagram**

```mermaid
sequenceDiagram
    participant UI as "User (UI)"
    participant BE as "BurpExtender"
    participant OS as "OS Process"
    participant BT as "BridaThread"

    UI->>BE: "Start server" button (startServer)
    BE->>OS: ProcessBuilder / Runtime.exec\nwith python path and bridaServicePyro.py
    OS-->>BE: pyroServerProcess handle
    BE->>BT: stdoutThread.start()
    BE->>BT: stderrThread.start()
    BT-->>BE: reads "Ready." from stdout
    BE->>BE: setServerRunning() -> serverStarted=true\nupdate status labels green

    UI->>BE: "Kill server" button (killServer)
    BE->>OS: pyroServerProcess.destroy()
    BE->>BT: stdoutThread.stop()
    BE->>BT: stderrThread.stop()
    BE->>BE: serverStarted=false\nupdate status labels red
```

`BridaThread` is a helper `Runnable` that continuously reads lines from the process's stdout or stderr and forwards them to the console. The special line `"Ready."` signals successful Pyro daemon startup and triggers `setServerRunning()`.

Sources: [src/main/java/burp/BurpExtender.java:191-193](), [src/main/java/burp/BridaThread.java:1-69]()

---

## Frida Session Control

Once the server is running, Brida can attach to or spawn a target application. Both paths optionally compile the Frida JS script first.

**Session control diagram**

```mermaid
sequenceDiagram
    participant UI as "User (UI)"
    participant BE as "BurpExtender"
    participant Pyro as "pyroBridaService (PyroProxy)"
    participant Py as "bridaServicePyro.py"

    UI->>BE: spawnApplication / attachApplication
    BE->>Pyro: executePyroCall(pyroBridaService, "spawnapp" or "attachapp", args[])
    Pyro->>Py: RPC call
    Py-->>BE: result / exception
    BE->>BE: applicationSpawned=true\nupdate applicationStatus green

    Note over BE: On spawn/attach, enabled\ndefaultHooks are re-applied

    UI->>BE: reloadScript
    BE->>Pyro: executePyroCall(pyroBridaService, "reloadscript", args[])
    Pyro->>Py: RPC call

    UI->>BE: detachApplication
    BE->>Pyro: executePyroCall(pyroBridaService, "detachapp", args[])
    BE->>BE: applicationSpawned=false\nupdate applicationStatus red

    UI->>BE: killApplication
    BE->>Pyro: executePyroCall(pyroBridaService, "killapp", args[])
    BE->>BE: applicationSpawned=false
```

The `"compile"` variants (`compileSpawnApplication`, `compileAttachApplication`, `compileReloadScript`) call `frida-compile` on the JS folder before delegating to the same Pyro calls.

Sources: [src/main/java/burp/BurpExtender.java:1431-1471]()

---

## `initializeDefaultHooks`

`initializeDefaultHooks()` is called once during `registerExtenderCallbacks`. It calls `addButtonToHooksAndFunctions` for each predefined hook or function, which creates a `DefaultHook` instance and a corresponding `JButton` in one of the three platform panels.

[src/main/java/burp/BurpExtender.java:330-362]()

**Default hook registration**

| Platform | Category | Name / Frida export name |
|---|---|---|
| Android | Hook | `androidpinningwithca1` |
| Android | Hook | `androidpinningwithoutca1` |
| Android | Hook | `okhttphostnameverifier` |
| Android | Hook | `androidrooting1` |
| Android | Hook | `tracekeystore` |
| Android | Hook | `dumpcryptostuff` |
| Android | Hook | `androidfingerprintbypass1` |
| Android | Hook | `androidfingerprintbypass2hook` |
| Android | Function | `androidfingerprintbypass2function` |
| Android | Function | `listaliasesstatic` |
| Android | Function | `listaliasesruntime` |
| iOS | Hook | `ios10pinning` |
| iOS | Hook | `ios11pinning` |
| iOS | Hook | `ios12pinning` |
| iOS | Hook | `ios13pinning` |
| iOS | Hook | `iosjailbreak` |
| iOS | Hook | `iosbypasstouchid` |
| iOS | Hook | `dumpcryptostuffios` |
| iOS | Function | `iosdumpkeychain` |
| iOS | Function | `iosdataprotectionkeys` |
| iOS | Function | `iosdumpcurrentencryptedapp` |
| iOS | Function | `demangle` |

Each `DefaultHook` carries: name, platform, Frida export name, `isInterceptorHook`, parameters, parameters encoding, and `popupParameters`. For more on `DefaultHook` structure, see [DefaultHook Data Class](#2.4).

Sources: [src/main/java/burp/BurpExtender.java:330-362]()

---

## `actionPerformed` Event Dispatcher

`BurpExtender` implements `ActionListener` directly, acting as a single dispatcher for all button action commands. Each button is wired with `addActionListener(BurpExtender.this)` and a distinct action command string.

**actionPerformed dispatch diagram**

```mermaid
flowchart TD
    AE["actionPerformed(ActionEvent e)"] --> SW{"e.getActionCommand()"}

    SW -->|"startServer"| SS["Start pyroServerProcess\nLaunch BridaThread readers"]
    SW -->|"killServer"| KS["pyroServerProcess.destroy()\nStop BridaThreads"]
    SW -->|"spawnApplication"| SPA["executePyroCall spawnapp\nRe-apply enabled hooks"]
    SW -->|"compileSpawnApplication"| CSPA["frida-compile then spawnapp"]
    SW -->|"attachApplication"| AA["executePyroCall attachapp"]
    SW -->|"compileAttachApplication"| CAA["frida-compile then attachapp"]
    SW -->|"killApplication"| KA["executePyroCall killapp"]
    SW -->|"detachApplication"| DA["executePyroCall detachapp"]
    SW -->|"reloadScript"| RS["executePyroCall reloadscript"]
    SW -->|"compileReloadScript"| CRS["frida-compile then reloadscript"]
    SW -->|"detachAll"| DAH["executePyroCall detachall"]
    SW -->|"clearConsole"| CC["Clear pluginConsoleTextArea"]
    SW -->|"executeMethod"| EM["executePyroCall callexportfunction\nwith executeMethodName and args"]
    SW -->|"loadTree"| LT["executePyroCall getallclasses etc.\nPopulate JTree"]
    SW -->|"enablePlugin"| EP["Build CustomPlugin from form\nRegister with Burp\nAdd to customPluginsTable"]
    SW -->|"exportPlugins"| EXP["Serialize plugins to CSV"]
    SW -->|"importPlugins"| IMP["Deserialize plugins from CSV\nRe-register each"]
    SW -->|"saveSettingsToFile"| SSTF["Write settings JSON to file"]
    SW -->|"loadSettingsFromFile"| LSFF["Read settings JSON from file\nPopulate UI fields"]
    SW -->|"generateJavaStub"| GJS["Build Java stub in stubTextEditor"]
    SW -->|"generatePythonStub"| GPS["Build Python stub in stubTextEditor"]
    SW -->|"loadJsFile"| LJF["JFileChooser -> load into jsEditorTextArea"]
    SW -->|"saveJsFile"| SJF["Save jsEditorTextArea to file"]
    SW -->|"searchAnalysis"| SA["Filter JTree nodes by findTextField"]
    SW -->|"removeAllGraphicalHooks"| RAGH["Clear treeHooks\nClear TrapTableModel"]
```

Sources: [src/main/java/burp/BurpExtender.java:1431-1526]()

---

## Settings Persistence

Burp's own `IBurpExtenderCallbacks.saveExtensionSetting` / `loadExtensionSetting` API is used to persist all configuration between sessions. Settings are read back at widget construction time and restored immediately into the UI fields.

**Settings keys diagram**

```mermaid
graph LR
    subgraph "callbacks.saveExtensionSetting / loadExtensionSetting"
        K1["useVirtualEnvCheckBox"]
        K2["pythonPath"]
        K3["pyroHost"]
        K4["pyroPort"]
        K5["fridaPath"]
        K6["applicationId"]
        K7["hostPortDevice"]
        K8["device"]
        K9["executeMethodName"]
        K10["executeMethodSizeArguments"]
        K11["executeMethodArgument{i}"]
    end

    K1 --> useVirtualEnvCheckBox["useVirtualEnvCheckBox (JCheckBox)"]
    K2 --> pythonPathVenv["pythonPathVenv (JTextField)"]
    K3 --> pyroHost["pyroHost (JTextField)"]
    K4 --> pyroPort["pyroPort (JTextField)"]
    K5 --> fridaPath["fridaPath (JTextField)"]
    K6 --> applicationId["applicationId (JTextField)"]
    K7 --> hostPortDevice["hostPortDevice (JTextField)"]
    K8 --> radioButtons["remoteRadioButton / usbRadioButton / localRadioButton / hostRadioButton / deviceRadioButton"]
    K9 --> executeMethodName["executeMethodName (JTextField)"]
    K10 --> executeMethodInsertedArgumentList["executeMethodInsertedArgumentList size"]
    K11 --> executeMethodInsertedArgumentList2["executeMethodInsertedArgumentList elements"]
```

The `saveSettingsToFile` and `loadSettingsFromFile` actions provide an additional layer: they serialize all settings to/from a JSON file on disk, enabling portability across Burp installations.

Sources: [src/main/java/burp/BurpExtender.java:515-789]()

---

## `executePyroCall`: Pyro RPC Communication

`executePyroCall` is the central static method through which all Java code in the extension communicates with the Python Pyro server. It is called both from `BurpExtender` and from every `CustomPlugin` subclass.

**Pyro call flow diagram**

```mermaid
sequenceDiagram
    participant Caller as "Caller (BurpExtender\nor CustomPlugin)"
    participant EPY as "executePyroCall(PyroProxy, method, Object[])"
    participant EXE as "ExecutorService (timeout wrapper)"
    participant PP as "pyroBridaService (PyroProxy)"
    participant PY as "bridaServicePyro.py (Pyro4 daemon)"

    Caller->>EPY: method name + args
    EPY->>EXE: submit callable
    EXE->>PP: proxy.call(method, args)
    PP->>PY: Pyro4 serialized RPC over TCP
    PY-->>PP: serialized return value
    PP-->>EXE: deserialized Object
    EXE-->>EPY: result (or TimeoutException)
    EPY-->>Caller: result String
```

The method wraps the Pyro call in an `ExecutorService` with a fixed timeout so that a stalled Python process cannot block the Burp UI thread indefinitely. On timeout, `TimeoutException` is caught and surfaced as an error message.

`pyroBridaService` is the `PyroProxy` instance reconnected each time the server starts; it wraps the Pyro object registered under the name `BridaServicePyro` on the configured host/port.

Sources: [src/main/java/burp/BurpExtender.java:130-131]()

---

## `BridaThread`: Async Process Output Reader

`BridaThread` implements `Runnable` and is used to read the stdout and stderr of `pyroServerProcess` without blocking the EDT.

[src/main/java/burp/BridaThread.java:1-69]()

| Method | Behaviour |
|---|---|
| `start()` | Spawns a new `Thread(this)` and calls `worker.start()` |
| `stop()` | Sets `running` (`AtomicBoolean`) to `false`, causing the read loop to exit |
| `run()` | Calls `bufferedReader.readLine()` in a loop; handles the special `"Ready."` line by calling `extender.setServerRunning()`; all other lines are forwarded to `extender.printJSMessage()` (stdout) or `extender.printException()` (stderr) |

Two instances are created per server start: `stdoutThread` and `stderrThread`.

Sources: [src/main/java/burp/BurpExtender.java:191-193](), [src/main/java/burp/BridaThread.java:1-69]()

---

## Trap Table and Tree Hook Integration

Within `registerExtenderCallbacks`, the **Graphical hooks** tab hosts a `JTable` backed by `TrapTableModel`. Mouse clicks on columns 7 (enable/disable) and 8 (remove) are handled inline via a `MouseAdapter`.

- **Enable while attached**: calls `executePyroCall(pyroBridaService, "callexportfunction", ...)` immediately to activate the hook in the running session.
- **Disable while attached**: not permitted; a warning dialog is shown.
- **Remove while attached**: not permitted; a warning dialog is shown.
- All mutations are guarded by `applicationSpawned` and require explicit user confirmation dialogs.

The `treeHooks` list (`ArrayList<DefaultHook>`) is the authoritative in-memory registry for all hooks added from the graphical analysis tree. For full details on the tree and trap table subsystem, see [Graphical Analysis and Trap Table](#2.3).

Sources: [src/main/java/burp/BurpExtender.java:813-896]()

---

## Inline Custom Plugin Table

The **Custom plugins** tab contains a `JSplitPane` with the plugin configuration form on top and a `JTable` (backed by `CustomPluginsTableModel`) on the bottom. Mouse clicks in the table handle:

| Column index | Action |
|---|---|
| 4 | Enable / disable the plugin (`currentPlugin.enable()` or `currentPlugin.disable()`) |
| 5 | Open debug frame (`currentPlugin.enableDebugToExternalFrame()`, not available for `JBUTTON` type) |
| 6 | Edit (disables plugin first, repopulates the form via `editCustomPlugin`, removes from table) |
| 7 | Remove (disables plugin first if needed, removes from table) |

For the full plugin lifecycle and type details, see [Custom Plugin Engine](#2.2).

Sources: [src/main/java/burp/BurpExtender.java:1279-1372]()

---

## `JTableButtonRenderer`

An inner class that implements `TableCellRenderer`. It renders `Component` values (e.g. `JButton`) directly, and for `String` values in column 0, applies green text for `"Enabled"` and red text for any other value. Used for both `trapTable` and `customPluginsTable`.

[src/main/java/burp/BurpExtender.java:303-327]()

---

# Page: Custom Plugin Engine

# Custom Plugin Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/burp/BridaButtonPlugin.java](src/main/java/burp/BridaButtonPlugin.java)
- [src/main/java/burp/BurpExtender.java](src/main/java/burp/BurpExtender.java)
- [src/main/java/burp/CustomPlugin.java](src/main/java/burp/CustomPlugin.java)
- [src/main/java/burp/CustomPluginsTableModel.java](src/main/java/burp/CustomPluginsTableModel.java)

</details>



This page documents the abstract plugin infrastructure in Brida: the `CustomPlugin` base class, all enumeration types that configure plugin behavior, the `Transformation` pipeline used to encode and decode data before and after Frida calls, the `callFrida` method that issues Pyro RPC calls, the serialization contract via `exportPlugin`, and the `CustomPluginsTableModel` that renders active plugins in the UI.

For details on specific plugin type implementations, see:
- HTTP traffic interception plugins → [HTTP Listener Plugin](#2.2.1)
- Message editor tab plugins → [Message Editor Tab Plugin](#2.2.2)
- Right-click context menu plugins → [Context Menu Plugin](#2.2.3)
- Button-triggered plugins → [Button Plugin](#2.2.4)

For the Pyro server that receives `callexportfunction` RPC calls, see [Python Pyro Server](#3).

---

## Overview

All user-defined plugins in Brida share a single abstract base class, `CustomPlugin` ([src/main/java/burp/CustomPlugin.java:28-657]()). Each plugin encapsulates:

- **Which Frida export to call** (`customPluginExportedFunctionName`)
- **When to trigger** (on requests, responses, context selection, or button press)
- **What to pass as arguments** (full message, body, headers, regex capture groups, fixed strings, or popup input)
- **How to encode the argument** before sending and how to decode the return value after receiving
- **Where to place the output** (console, body replacement, header replacement, popup, etc.)

Concrete subtypes each implement the `enable()`, `disable()`, and `exportPlugin()` abstract methods and add type-specific Burp API registration logic.

**Plugin lifecycle diagram:**

```mermaid
stateDiagram-v2
    [*] --> "Disabled": "Plugin created"
    "Disabled" --> "Enabled": "enable() called"
    "Enabled" --> "Disabled": "disable() called"
    "Enabled" --> "Disabled": "REMOVE button clicked"
    "Enabled" --> "Serialized": "exportPlugin() called"
    "Serialized" --> "Disabled": "Imported from CSV"
```

Sources: [src/main/java/burp/CustomPlugin.java:84-86](), [src/main/java/burp/BridaButtonPlugin.java:66-80]()

---

## Class Hierarchy

**Class and interface relationships:**

```mermaid
classDiagram
    class CustomPlugin {
        <<abstract>>
        -BurpExtender mainPlugin
        -String customPluginName
        -String customPluginExportedFunctionName
        -CustomPluginExecuteOnValues customPluginExecuteOn
        -CustomPluginExecuteValues customPluginExecute
        -CustomPluginParameterValues customPluginParameter
        -CustomPluginFunctionOutputValues customPluginFunctionOutput
        -List~Transformation~ customPluginParameterEncoding
        -List~Transformation~ customPluginOutputEncoding
        -List~Transformation~ customPluginOutputDecoding
        +enable() void
        +disable() void
        +exportPlugin() String
        +callFrida(List~byte[]~) byte[]
        +isPluginEnabled(byte[], boolean) boolean
        +getParametersCustomPlugin(byte[], boolean) List~byte[]~
        +encodeCustomPluginValue(byte[], List, BurpExtender) byte[]
        +decodeCustomPluginOutput(String, List, BurpExtender) byte[]
    }
    class BridaHttpListenerPlugin {
        +enable()
        +disable()
        +exportPlugin()
    }
    class BridaMessageEditorPlugin {
        +enable()
        +disable()
        +exportPlugin()
    }
    class BridaContextMenuPlugin {
        +enable()
        +disable()
        +exportPlugin()
    }
    class BridaButtonPlugin {
        -DefaultHook hookOrFunction
        -JPanel buttonPanel
        +enable()
        +disable()
        +exportPlugin()
    }
    CustomPlugin <|-- BridaHttpListenerPlugin
    CustomPlugin <|-- BridaMessageEditorPlugin
    CustomPlugin <|-- BridaContextMenuPlugin
    CustomPlugin <|-- BridaButtonPlugin
```

Sources: [src/main/java/burp/CustomPlugin.java:28-93](), [src/main/java/burp/BridaButtonPlugin.java:9-92]()

---

## Enumeration Types

### `CustomPluginType`

Maps each plugin subtype to an integer ordinal used during serialization.

[src/main/java/burp/CustomPlugin.java:88-93]()

| Ordinal | Enum Value | Concrete Class |
|---------|------------|----------------|
| 0 | `IHTTPLISTENER` | `BridaHttpListenerPlugin` |
| 1 | `IMESSAGEEDITORTAB` | `BridaMessageEditorPlugin` |
| 2 | `ICONTEXTMENU` | `BridaContextMenuPlugin` |
| 3 | `JBUTTON` | `BridaButtonPlugin` |

---

### `CustomPluginExecuteOnValues`

Controls which HTTP traffic a plugin fires on. Used in `isPluginEnabled`.

[src/main/java/burp/CustomPlugin.java:95-101]()

| Value | Meaning |
|-------|---------|
| `ALL` | Both requests and responses |
| `REQUESTS` | Requests only |
| `RESPONSES` | Responses only |
| `CONTEXT` | Context menu invocation |
| `BUTTON` | Button click only |

---

### `CustomPluginExecuteValues`

Secondary filter applied after `CustomPluginExecuteOnValues`. Determines whether the plugin activates on every matching message or only when a string/pattern is present.

[src/main/java/burp/CustomPlugin.java:102-106]()

| Value | Behavior |
|-------|----------|
| `ALWAYS` | Fires unconditionally |
| `PLAINTEXT` | Fires only if `customPluginExecuteString` is a literal substring of the message |
| `REGEX` | Fires only if `customPluginExecuteString` matches as a regex |

Logic implemented in `isPluginEnabled` at [src/main/java/burp/CustomPlugin.java:214-247]().

---

### `CustomPluginParameterValues`

Determines what data is extracted from the HTTP message and passed as arguments to the Frida export.

[src/main/java/burp/CustomPlugin.java:107-133]()

| Value | Display Name | Description |
|-------|-------------|-------------|
| `NONE` | `"none"` | No parameters sent |
| `COMPLETE` | `"complete request/response"` | Full raw message |
| `HEADERS` | `"headers"` | Message headers only |
| `BODY` | `"body"` | Message body only |
| `CONTEXT` | `"highlighted value in request/response"` | User-selected text (context menu) |
| `REGEX` | `"regex (with parenthesis)"` | All regex capture groups |
| `FIXED` | `"fixed (#,# as separator)"` | Static values separated by `#,#` |
| `POPUP` | `"ask to user with popup (#,# as separator)"` | Runtime `JOptionPane` input |

The applicable subset for each plugin type is constrained by static `EnumSet` fields:

| Field | Used By |
|-------|---------|
| `functionParametersIHttpListener` | `BridaHttpListenerPlugin` — excludes CONTEXT and POPUP |
| `functionParametersIMessageEditorTab` | `BridaMessageEditorPlugin` — excludes CONTEXT |
| `functionParametersIContextMenu` | `BridaContextMenuPlugin` — all values |
| `functionParametersJButton` | `BridaButtonPlugin` — only NONE, FIXED, POPUP |

Sources: [src/main/java/burp/CustomPlugin.java:135-162]()

---

### `CustomPluginFunctionOutputValues`

Specifies where the return value from Frida is placed after decoding and re-encoding.

[src/main/java/burp/CustomPlugin.java:164-191]()

| Value | Display Name | Applies To |
|-------|-------------|------------|
| `BRIDA` | `"print in Brida console"` | All types |
| `POPUP` | `"print in popup"` | IContextMenu only |
| `CONTEXT` | `"replace highlighted value in request/response"` | IContextMenu only |
| `REGEX` | `"replace in request/response with regex (with parenthesys)"` | IHttpListener, IContextMenu |
| `MESSAGE_EDITOR` | `"Print in Message Editor tab named"` | IMessageEditorTab only |
| `HEADERS` | `"Replace request/response headers"` | IHttpListener, IContextMenu |
| `BODY` | `"Replace request/response body"` | IHttpListener, IContextMenu |
| `COMPLETE_RECALCULATE` | `"Replace complete request/response (length updated)"` | IHttpListener, IContextMenu |
| `COMPLETE_NOT_RECALCULATE` | `"Replace complete request/response (length NOT updated)"` | IHttpListener, IContextMenu |

Applicable subsets per type:

| Field | Plugin Type |
|-------|------------|
| `functionOutputValuesIHttpListener` | IHttpListener — excludes POPUP, CONTEXT, MESSAGE_EDITOR |
| `functionOutputValuesIMessageEditorTab` | IMessageEditorTab — only MESSAGE_EDITOR |
| `functionOutputValuesIContextMenu` | IContextMenu — all except MESSAGE_EDITOR |
| `functionOutputValuesJButton` | JButton — only BRIDA |

Sources: [src/main/java/burp/CustomPlugin.java:193-212]()

---

## Transformation Pipeline

The `Transformation` class is an inner class of `BurpExtender`. Each `Transformation` exposes two methods: `encode(byte[]) → byte[]` and `decode(byte[]) → byte[]`. Instances are stored in `List<BurpExtender.Transformation>` fields.

Each `CustomPlugin` instance carries three transformation chains:

| Chain Field | Applied When | Direction |
|-------------|-------------|-----------|
| `customPluginParameterEncoding` | Before passing parameter to Frida | encode |
| `customPluginOutputDecoding` | After receiving Frida return value | decode |
| `customPluginOutputEncoding` | After decoding, before placing output | encode |

`BridaMessageEditorPlugin` carries three additional chains for its editor content flow (see [Message Editor Tab Plugin](#2.2.2)).

**Transformation chain data flow:**

```mermaid
flowchart LR
    subgraph "Parameter Path"
        A["Raw HTTP bytes"] --> B["encodeCustomPluginValue\n(customPluginParameterEncoding)"]
        B --> C["List~byte[]~ parameters"]
    end
    subgraph "Frida Call"
        C --> D["callFrida()"]
        D --> E["executePyroCall\ncallexportfunction"]
        E --> F["String ret"]
    end
    subgraph "Output Path"
        F --> G["decodeCustomPluginOutput\n(customPluginOutputDecoding)"]
        G --> H["encodeCustomPluginValue\n(customPluginOutputEncoding)"]
        H --> I["byte[] result"]
    end
```

Sources: [src/main/java/burp/CustomPlugin.java:446-472](), [src/main/java/burp/CustomPlugin.java:263-302]()

Static helper methods handle the actual chain traversal:

- `encodeCustomPluginValue(byte[] parameter, List<BurpExtender.Transformation> encodingTransformations, BurpExtender mainPlugin)` — iterates the list calling `t.encode(output)` on each step. [src/main/java/burp/CustomPlugin.java:446-456]()
- `decodeCustomPluginOutput(String toDecode, List<BurpExtender.Transformation> decodingTransformations, BurpExtender mainPlugin)` — converts the string to bytes then iterates calling `t.decode(output)` on each step. Returns an empty `byte[0]` if the input is null. [src/main/java/burp/CustomPlugin.java:458-472]()

---

## `callFrida` Method

`callFrida(List<byte[]> parameters)` is the central method all plugin types use to invoke a Frida export function via Pyro RPC. [src/main/java/burp/CustomPlugin.java:263-302]()

**Execution sequence:**

```mermaid
sequenceDiagram
    participant "Plugin" as plugin
    participant "callFrida" as cf
    participant "PyroProxy" as pp
    participant "BridaServicePyro" as pyro
    participant "FridaAgent" as frida

    plugin->>cf: "callFrida(parameters)"
    cf->>cf: "check serverStarted && applicationSpawned"
    cf->>cf: "convertParametersForFrida(parameters)"
    cf->>pp: "new PyroProxy(PYRO:BridaServicePyro@host:port)"
    cf->>pp: "executePyroCall(pp, callexportfunction, [name, params])"
    pp->>pyro: "callexportfunction(name, params)"
    pyro->>frida: "exports_sync[name](...params)"
    frida-->>pyro: "String ret"
    pyro-->>pp: "String ret"
    pp-->>cf: "String ret"
    cf->>cf: "decodeCustomPluginOutput(ret, outputDecoding)"
    cf->>cf: "encodeCustomPluginValue(decoded, outputEncoding)"
    cf-->>plugin: "byte[] result"
```

Key implementation details:
- A fresh `PyroProxy` is created per call; the connection is closed afterward via `pp.close()`.
- Parameters are converted from `List<byte[]>` to `String[]` using ISO-8859-1 encoding via `convertParametersForFrida`. [src/main/java/burp/CustomPlugin.java:249-261]()
- The Pyro object ID is always `BridaServicePyro` at the host and port configured in the UI.
- If `ret` is `null` (function returned nothing or an error occurred), `callFrida` returns `null` rather than propagating an exception.

Sources: [src/main/java/burp/CustomPlugin.java:263-302]()

---

## `isPluginEnabled` and `getParametersCustomPlugin`

### `isPluginEnabled`

Called by listener/context-menu subclasses before invoking `callFrida`. It performs a two-level check:

1. **Infrastructure check**: `mainPlugin.serverStarted && mainPlugin.applicationSpawned` must both be true.
2. **Traffic filter**: `customPluginExecuteOn` must match the message direction (request vs. response).
3. **Content filter**: `customPluginExecute` condition (ALWAYS / PLAINTEXT substring / REGEX match) must be satisfied.

[src/main/java/burp/CustomPlugin.java:214-247]()

### `getParametersCustomPlugin`

Builds the `List<byte[]>` to pass to `callFrida` based on `customPluginParameter`. [src/main/java/burp/CustomPlugin.java:360-435]()

Each extracted value is immediately passed through `encodeCustomPluginValue(..., customPluginParameterEncoding, ...)` before being appended to the list.

| `CustomPluginParameterValues` | Source |
|-------------------------------|--------|
| `NONE` | Empty list |
| `COMPLETE` | Entire `requestResponseBytes` |
| `BODY` | `Arrays.copyOfRange` from `getBodyOffset()` to end |
| `HEADERS` | `Arrays.copyOfRange` from 0 to `getBodyOffset() - 4` |
| `REGEX` | All capture groups from `customPluginParameterString` |
| `FIXED` | `customPluginParameterString.split("#,#")` |
| `POPUP` | `JOptionPane.showInputDialog(...)` result, split on `#,#` |

---

## `exportPlugin` Serialization Format

Each concrete subclass implements `exportPlugin()` returning a semicolon-delimited `String`. This string is written to a CSV file for import/export of plugin configurations.

The format for `BridaButtonPlugin` is representative of the general structure:

[src/main/java/burp/BridaButtonPlugin.java:40-63]()

| Position | Content | Encoding |
|----------|---------|----------|
| 0 | `CustomPluginType.ordinal()` | Integer |
| 1 | OS platform integer | Integer |
| 2 | `isInterceptorHook` | Boolean string |
| 3 | Plugin name | Base64 |
| 4 | Frida export function name | Base64 |
| 5 | `CustomPluginExecuteOn.ordinal()` | Integer |
| 6 | Execute-on context name | Base64 |
| 7 | `CustomPluginParameter.ordinal()` | Integer |
| 8 | Parameter string | Base64 |
| 9 | Parameter encoding list | `List.toString()` |
| 10 | `CustomPluginFunctionOutput.ordinal()` | Integer |
| 11 | Function output string | Base64 |
| 12 | Output encoding list | `List.toString()` |
| 13 | Output decoding list | `List.toString()` |

Plugin names and string fields are Base64-encoded to safely carry arbitrary characters across the CSV delimiter.

---

## `CustomPluginsTableModel`

`CustomPluginsTableModel` ([src/main/java/burp/CustomPluginsTableModel.java:9-122]()) extends `AbstractTableModel` and drives the plugin management table in the Brida UI. It holds a `List<CustomPlugin>` and exposes 8 columns:

| Column | Header | Type | Content |
|--------|--------|------|---------|
| 0 | Status | `String` | `"Enabled"` or `"Disabled"` |
| 1 | Plugin name | `String` | `customPluginName` |
| 2 | Plugin type | `String` | `"IHttpListener"`, `"IMessageEditorTab"`, etc. |
| 3 | Frida export name | `String` | `customPluginExportedFunctionName` |
| 4 | Enable/Disable | `JButton` | `"ENABLE"` or `"DISABLE"` |
| 5 | Debug | `JButton` | `"OPEN DEBUG WINDOW"` (null for `JBUTTON` type) |
| 6 | Edit | `JButton` | `"EDIT"` |
| 7 | Remove | `JButton` | `"REMOVE"` |

Column classes 0–3 return `String.class`; columns 4–7 return `JButton.class`, rendered by the `JTableButtonRenderer` inner class in `BurpExtender`.

The debug window feature calls `enableDebugToExternalFrame()` on the plugin, which opens a `JFrame` containing a scrollable `JTextArea`. Subsequent `printToExternalDebugFrame(String)` calls append messages there. Debug windows are suppressed for `JBUTTON` type plugins. [src/main/java/burp/CustomPlugin.java:313-358]()

Sources: [src/main/java/burp/CustomPluginsTableModel.java:1-122](), [src/main/java/burp/CustomPlugin.java:304-358]()

---

# Page: HTTP Listener Plugin

# HTTP Listener Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/burp/BridaHttpListenerPlugin.java](src/main/java/burp/BridaHttpListenerPlugin.java)
- [src/main/java/burp/CustomPlugin.java](src/main/java/burp/CustomPlugin.java)

</details>



This page documents `BridaHttpListenerPlugin`, the plugin type that intercepts live HTTP traffic as it flows through Burp Suite tools, invokes a Frida exported function via Pyro RPC, and modifies the message in place. For a description of the abstract base class and shared infrastructure (`CustomPlugin`, enumerations, transformation pipeline, `callFrida`), see [Custom Plugin Engine](#2.2). For the message editor tab variant, see [Message Editor Tab Plugin](#2.2.2). For the context menu variant, see [Context Menu Plugin](#2.2.3).

---

## Class Overview

`BridaHttpListenerPlugin` lives in [src/main/java/burp/BridaHttpListenerPlugin.java]() and extends `CustomPlugin` while implementing both Burp's `IHttpListener` and `IProxyListener` interfaces. This dual-interface design is required because Burp routes proxy traffic and non-proxy tool traffic through separate callback chains.

**Class-level fields beyond what `CustomPlugin` holds:**

| Field | Type | Purpose |
|---|---|---|
| `customPluginTools` | `ArrayList<Integer>` | Tool flags this plugin should fire on (e.g. `TOOL_PROXY`, `TOOL_REPEATER`) |
| `processOnlyInScope` | `boolean` | When `true`, skips messages whose URL is not in Burp's active scope |

The `type` is fixed to `CustomPluginType.IHTTPLISTENER` in the constructor [src/main/java/burp/BridaHttpListenerPlugin.java:33]().

---

## Listener Registration

### Diagram: Listener Registration Logic

```mermaid
flowchart TD
    E["enable()"]
    D["disable()"]

    E --> C1{"customPluginTools\ncontains TOOL_PROXY\nAND size == 1?"}
    C1 -->|"Yes"| R1["registerProxyListener(this)"]
    C1 -->|"No"| C2{"customPluginTools\ndoes NOT contain\nTOOL_PROXY?"}
    C2 -->|"Yes"| R2["registerHttpListener(this)"]
    C2 -->|"No"| R3["registerProxyListener(this)\n+\nregisterHttpListener(this)"]

    D --> C4{"same tool\nconditions"}
    C4 -->|"Proxy only"| U1["removeProxyListener(this)"]
    C4 -->|"No proxy"| U2["removeHttpListener(this)"]
    C4 -->|"Both"| U3["removeProxyListener(this)\n+\nremoveHttpListener(this)"]
```

Sources: [src/main/java/burp/BridaHttpListenerPlugin.java:73-102]()

`IHttpListener.processHttpMessage` is **never** called for proxy traffic; Burp delivers proxy messages exclusively through `IProxyListener.processProxyMessage`. For a plugin that needs to intercept both proxy and other tools, both listeners must be registered.

---

## Message Processing Entry Points

Two callback methods gate traffic before delegating to `executeBridaFunction`.

### `processHttpMessage` (non-proxy tools)

[src/main/java/burp/BridaHttpListenerPlugin.java:106-121]()

Checks performed before calling `executeBridaFunction`:

1. **Scope check** — if `processOnlyInScope`, evaluates `callbacks.isInScope(url)`.
2. **Tool flag check** — `customPluginTools.contains(toolFlag)`.
3. **Plugin-enabled check** — delegates to `isPluginEnabled(requestResponseBytes, messageIsRequest)` on the base class, which verifies that the Pyro server is started, the application is spawned, and the `customPluginExecuteOn` / `customPluginExecute` conditions match.
4. **Proxy exclusion** — explicitly requires `toolFlag != IBurpExtenderCallbacks.TOOL_PROXY`, preventing double-processing when both listeners are registered.

### `processProxyMessage` (proxy tool)

[src/main/java/burp/BridaHttpListenerPlugin.java:142-158]()

Checks performed:

1. **Scope check** — same as above.
2. **Tool flag check** — `customPluginTools.contains(IBurpExtenderCallbacks.TOOL_PROXY)`.
3. **Plugin-enabled check** — same base-class call.

There is no proxy exclusion guard here; the proxy path is only reached by the `IProxyListener` callback.

---

## `executeBridaFunction` Orchestration

[src/main/java/burp/BridaHttpListenerPlugin.java:160-296]()

This is the central method that coordinates parameter extraction, the Frida call, and output handling.

### Diagram: executeBridaFunction Flow

```mermaid
sequenceDiagram
    participant Caller as "processHttpMessage /\nprocessProxyMessage"
    participant EBF as "executeBridaFunction()"
    participant GPC as "getParametersCustomPlugin()"
    participant CF as "callFrida()"
    participant OH as "Output Handler"
    participant MI as "IHttpRequestResponse\nmessageInfo"

    Caller->>EBF: "messageInfo, messageIsRequest"
    EBF->>EBF: "extract requestResponseBytes"
    EBF->>EBF: "printToExternalDebugFrame (original message)"
    EBF->>GPC: "requestResponseBytes, messageIsRequest"
    GPC-->>EBF: "List<byte[]> parameters"
    EBF->>EBF: "printToExternalDebugFrame (parameters)"
    EBF->>CF: "parameters"
    CF-->>EBF: "byte[] ret"
    EBF->>EBF: "printToExternalDebugFrame (returned value)"
    EBF->>OH: "dispatch on customPluginFunctionOutput"
    OH-->>MI: "setRequest() or setResponse()"
```

Sources: [src/main/java/burp/BridaHttpListenerPlugin.java:160-296]()

---

## Parameter Extraction

Parameter extraction is handled by `getParametersCustomPlugin` in the `CustomPlugin` base class. The valid parameter modes for `IHttpListener` are defined in `CustomPlugin.functionParametersIHttpListener` [src/main/java/burp/CustomPlugin.java:135-141]():

| `CustomPluginParameterValues` | Behavior |
|---|---|
| `NONE` | Empty parameter list; function is called with no arguments |
| `COMPLETE` | Entire request or response bytes, after encoding |
| `HEADERS` | Bytes from start of message up to (but not including) the double CRLF body separator |
| `BODY` | Bytes from body offset to end of message |
| `REGEX` | Each capture group in `customPluginParameterString` becomes one parameter |
| `FIXED` | Parameters from `customPluginParameterString` split on the literal delimiter `#,#` |

> Note: `POPUP` and `CONTEXT` are **not** available for `IHttpListener` plugins. `POPUP` would block the HTTP thread; `CONTEXT` requires a user selection which is unavailable during passive interception.

Each extracted value is passed through the `customPluginParameterEncoding` transformation chain before being sent to Frida. See [Custom Plugin Engine](#2.2) for transformation chain details.

---

## Output Handling Modes

After `callFrida` returns `byte[] ret` (already decoded and re-encoded per the output transformation chains), the `executeBridaFunction` method dispatches on `customPluginFunctionOutput`.

The valid output modes for `IHttpListener` are defined in `CustomPlugin.functionOutputValuesIHttpListener` [src/main/java/burp/CustomPlugin.java:193-199]():

### Diagram: Output Mode Dispatch

```mermaid
flowchart TD
    RET["byte[] ret from callFrida()"]
    RET --> SW{"customPluginFunctionOutput"}

    SW -->|"BRIDA"| B["printSuccessMessage()\nto Brida console"]
    SW -->|"HEADERS"| H["replaceOutputHeaders()\n→ setRequest / setResponse"]
    SW -->|"BODY"| BD["replaceOutputBody()\n→ setRequest / setResponse"]
    SW -->|"COMPLETE_RECALCULATE"| CR["recalculateMessageBodyLength(ret)\n→ setRequest / setResponse"]
    SW -->|"COMPLETE_NOT_RECALCULATE"| CN["ret used as-is\n→ setRequest / setResponse"]
    SW -->|"REGEX"| RX{"Pattern matches\ncapture group 1\nin original message?"}
    RX -->|"Yes"| RXY["StringBuilder.replace()\n→ rebuild with buildHttpMessage()\n→ setRequest / setResponse"]
    RX -->|"No"| RXN["printException + fallback\nto Brida console"]
```

Sources: [src/main/java/burp/BridaHttpListenerPlugin.java:190-291]()

### Mode Details

| Mode | What Frida returns | How it is applied |
|---|---|---|
| `BRIDA` | Any string | Printed to Brida's stdout/log panel; message is not modified |
| `HEADERS` | Header block as `\r\n`-delimited string | `replaceOutputHeaders()` splits on `\r\n`, keeps original body, rebuilds via `buildHttpMessage()` |
| `BODY` | New body bytes | `replaceOutputBody()` keeps original headers, replaces body, rebuilds via `buildHttpMessage()` |
| `COMPLETE_RECALCULATE` | Entire raw message | `recalculateMessageBodyLength()` re-parses headers/body and rebuilds with correct `Content-Length` |
| `COMPLETE_NOT_RECALCULATE` | Entire raw message | Used verbatim; `Content-Length` is the caller's responsibility |
| `REGEX` | Replacement string for capture group 1 | Regex in `customPluginFunctionOutputString` locates group 1 in the original message; `StringBuilder.replace()` substitutes it; `buildHttpMessage()` corrects `Content-Length` |

For `REGEX`, if the pattern does not match, the output falls back to printing to the Brida console [src/main/java/burp/BridaHttpListenerPlugin.java:282-289]().

For `HEADERS` and `BODY`, helper methods are defined in `CustomPlugin` at [src/main/java/burp/CustomPlugin.java:499-532]().

---

## Plugin Serialization (`exportPlugin`)

[src/main/java/burp/BridaHttpListenerPlugin.java:38-71]()

`exportPlugin()` produces a semicolon-delimited string for persistence (import/export CSV). The format is:

```
<type ordinal>;<tool flags CSV>;<processOnlyInScope>;<name b64>;<function b64>;<executeOn ordinal>;<executeOnContext b64>;<execute ordinal>;<executeString b64>;<parameter ordinal>;<parameterString b64>;<parameterEncoding>;<output ordinal>;<outputString b64>;<outputEncoding>;<outputDecoding>
```

- `type ordinal` is always `0` (`CustomPluginType.IHTTPLISTENER.ordinal()`).
- `tool flags CSV` is the comma-joined integers from `customPluginTools`.
- String fields are Base64-encoded to safely handle special characters.
- Encoding/decoding lists use `List.toString()` directly.

---

## Preconditions for Execution

`isPluginEnabled` (inherited from `CustomPlugin` [src/main/java/burp/CustomPlugin.java:214-247]()) enforces:

1. `mainPlugin.serverStarted` — Pyro server process is running.
2. `mainPlugin.applicationSpawned` — Frida is attached to the target application.
3. `customPluginExecuteOn` matches the message direction (`ALL`, `REQUESTS`, or `RESPONSES`).
4. `customPluginExecute` condition is satisfied:
   - `ALWAYS` — unconditional
   - `PLAINTEXT` — message bytes contain `customPluginExecuteString` as a substring
   - `REGEX` — `customPluginExecuteString` matches the message bytes

If any precondition fails, `processHttpMessage` / `processProxyMessage` silently skip without modifying the message.

---

## Debug Window

`BridaHttpListenerPlugin` inherits the `enableDebugToExternalFrame()` / `printToExternalDebugFrame()` mechanism from `CustomPlugin` [src/main/java/burp/CustomPlugin.java:304-358](). When enabled, a floating `JFrame` with a scrollable `JTextArea` receives step-by-step trace output at each stage of `executeBridaFunction`: original message, extracted parameters, returned value, and modified message.

---

# Page: Message Editor Tab Plugin

# Message Editor Tab Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/burp/BridaMessageEditorPlugin.java](src/main/java/burp/BridaMessageEditorPlugin.java)
- [src/main/java/burp/CustomPlugin.java](src/main/java/burp/CustomPlugin.java)

</details>



## Purpose and Scope

This page documents `BridaMessageEditorPlugin`, which adds a custom tab to Burp Suite's message editor. The tab displays the output of a Frida function applied to the current HTTP message (the **view path**), and optionally allows the user to edit that output and have a second Frida function transform it back, updating the original message (the **edit path**).

For background on the `CustomPlugin` base class, transformation chains, and the `callFrida` mechanism, see [Custom Plugin Engine](#2.2). For the HTTP Listener variant of a custom plugin, see [HTTP Listener Plugin](#2.2.1).

---

## Class Structure

`BridaMessageEditorPlugin` is defined in [src/main/java/burp/BridaMessageEditorPlugin.java]() and has two nested levels:

| Class | Interface(s) | Role |
|---|---|---|
| `BridaMessageEditorPlugin` | `IMessageEditorTabFactory`, `CustomPlugin` | Factory registered with Burp; holds all configuration |
| `BridaMessageEditorPlugin.BridaMessageEditorPluginInner` | `IMessageEditorTab` | One instance per open message editor; owns the `ITextEditor` component |

The factory/tab split follows the standard Burp extension model: Burp calls `createNewInstance()` on the factory each time a new message editor opens, and calls `setMessage`/`getMessage` on the returned `IMessageEditorTab` instance.

**Class diagram: BridaMessageEditorPlugin structure**

```mermaid
classDiagram
    class CustomPlugin {
        +callFrida(parameters)
        +getParametersCustomPlugin(content, isRequest)
        +encodeCustomPluginValue(value, transformations)
        +decodeCustomPluginOutput(value, transformations)
        +isPluginEnabled(content, isRequest)
        +exportPlugin()
    }
    class IMessageEditorTabFactory {
        <<interface>>
        +createNewInstance(controller, editable) IMessageEditorTab
    }
    class BridaMessageEditorPlugin {
        -tabCaption: String
        -customPluginEditedContentLocation: BridaMessageEditorPluginOutputLocation
        -customPluginEditedContentLocationString: String
        -customPluginEditedContentEncodingFridaInput: List~Transformation~
        -customPluginEditedContentFridaFunctionName: String
        -customPluginEditedContentFridaOutputDecoding: List~Transformation~
        -customPluginEditedContentOutputEncoding: List~Transformation~
        +enable()
        +disable()
        +exportPlugin(): String
        +createNewInstance(controller, editable): IMessageEditorTab
    }
    class BridaMessageEditorPluginInner {
        -controller: IMessageEditorController
        -txtInput: ITextEditor
        -currentMessage: byte[]
        -isRequest: boolean
        +getTabCaption(): String
        +getUiComponent(): Component
        +isEnabled(content, isRequest): boolean
        +isModified(): boolean
        +setMessage(content, isRequest)
        +getMessage(): byte[]
        +getSelectedData(): byte[]
    }
    CustomPlugin <|-- BridaMessageEditorPlugin
    IMessageEditorTabFactory <|.. BridaMessageEditorPlugin
    BridaMessageEditorPlugin +-- BridaMessageEditorPluginInner
```

Sources: [src/main/java/burp/BridaMessageEditorPlugin.java:14-85](), [src/main/java/burp/CustomPlugin.java:28-82]()

---

## Configuration Fields

`BridaMessageEditorPlugin` carries two distinct groups of configuration, reflecting its two operational paths.

### View path fields (inherited from `CustomPlugin`)

These are set via the `CustomPlugin` constructor and control how the tab content is generated when a message is first displayed:

| Field | Type | Purpose |
|---|---|---|
| `customPluginExportedFunctionName` | `String` | Frida function called to produce the displayed value |
| `customPluginParameter` | `CustomPluginParameterValues` | How to extract parameters from the HTTP message |
| `customPluginParameterEncoding` | `List<Transformation>` | Transformations applied to parameters before Frida call |
| `customPluginOutputDecoding` | `List<Transformation>` | Decode Frida's return value |
| `customPluginOutputEncoding` | `List<Transformation>` | Re-encode before displaying in the text editor |
| `customPluginFunctionOutputString` | `String` | Used as the tab caption (`tabCaption`) |

### Edit path fields (specific to `BridaMessageEditorPlugin`)

These control what happens when the user modifies the tab content and Burp requests the updated message:

| Field | Type | Purpose |
|---|---|---|
| `customPluginEditedContentEncodingFridaInput` | `List<Transformation>` | Encode the edited text before sending to Frida |
| `customPluginEditedContentFridaFunctionName` | `String` | Frida function that converts the edited value back |
| `customPluginEditedContentFridaOutputDecoding` | `List<Transformation>` | Decode Frida's response |
| `customPluginEditedContentOutputEncoding` | `List<Transformation>` | Re-encode before writing back to the HTTP message |
| `customPluginEditedContentLocation` | `BridaMessageEditorPluginOutputLocation` | Where to write the result in the HTTP message |
| `customPluginEditedContentLocationString` | `String` | Regex pattern, used only when location is `REGEX` |

Sources: [src/main/java/burp/BridaMessageEditorPlugin.java:14-85]()

---

## Lifecycle: Enable and Disable

`enable()` and `disable()` register and unregister the factory with Burp's callback system:

```
enable()  → callbacks.registerMessageEditorTabFactory(this)
disable() → callbacks.removeMessageEditorTabFactory(this)
```

Once registered, Burp calls `createNewInstance()` to produce a `BridaMessageEditorPluginInner` for every message editor that opens. The inner instance is stateful — it holds `currentMessage` and a reference to the `ITextEditor` component.

Sources: [src/main/java/burp/BridaMessageEditorPlugin.java:117-130]()

---

## View Path: `setMessage`

`setMessage` is called by Burp whenever a message is loaded into the editor. This path determines what is displayed in the tab.

**Sequence diagram: setMessage (view path)**

```mermaid
sequenceDiagram
    participant Burp as "Burp Suite"
    participant Inner as "BridaMessageEditorPluginInner"
    participant Base as "CustomPlugin"
    participant Pyro as "BridaServicePyro (Python)"
    participant Frida as "Frida Agent"

    Burp->>Inner: "setMessage(content, isRequest)"
    alt "content is null"
        Inner->>Inner: "txtInput.setText(null)"
    else "content not null"
        Inner->>Base: "getParametersCustomPlugin(content, isRequest)"
        Base-->>Inner: "parameters : List<byte[]>"
        Inner->>Base: "callFrida(parameters)"
        Base->>Pyro: "executePyroCall(callexportfunction, customPluginExportedFunctionName, params)"
        Pyro->>Frida: "exports_sync[customPluginExportedFunctionName](params)"
        Frida-->>Pyro: "raw string result"
        Pyro-->>Base: "ret : String"
        Base->>Base: "decodeCustomPluginOutput(ret, customPluginOutputDecoding)"
        Base->>Base: "encodeCustomPluginValue(decoded, customPluginOutputEncoding)"
        Base-->>Inner: "encoded : byte[]"
        Inner->>Inner: "txtInput.setText(encoded)"
        Inner->>Inner: "currentMessage = content"
    end
```

The text displayed in the tab is the Frida return value after applying the `customPluginOutputDecoding` and `customPluginOutputEncoding` transformation chains. The original message bytes are saved as `currentMessage` for use in the edit path.

Sources: [src/main/java/burp/BridaMessageEditorPlugin.java:174-210](), [src/main/java/burp/CustomPlugin.java:263-302]()

---

## Edit Path: `getMessage`

`getMessage` is called by Burp when it needs the message content (e.g. when forwarding or repeating). If the user has modified the text in the tab, this path encodes those edits and calls a second Frida function to reconstruct the HTTP message.

**Sequence diagram: getMessage (edit path)**

```mermaid
sequenceDiagram
    participant Burp as "Burp Suite"
    participant Inner as "BridaMessageEditorPluginInner"
    participant Pyro as "BridaServicePyro (Python)"
    participant Frida as "Frida Agent"

    Burp->>Inner: "getMessage()"
    alt "location is NONE"
        Inner-->>Burp: "currentMessage (unchanged)"
    else "txtInput.isTextModified() == false"
        Inner-->>Burp: "currentMessage (unchanged)"
    else "text was modified"
        Inner->>Inner: "editedContent = txtInput.getText()"
        Inner->>Inner: "encodeCustomPluginValue(editedContent, customPluginEditedContentEncodingFridaInput)"
        Inner->>Pyro: "executePyroCall(callexportfunction, customPluginEditedContentFridaFunctionName, params)"
        Pyro->>Frida: "exports_sync[customPluginEditedContentFridaFunctionName](params)"
        Frida-->>Pyro: "raw string result"
        Pyro-->>Inner: "ret : String"
        Inner->>Inner: "decodeCustomPluginOutput(ret, customPluginEditedContentFridaOutputDecoding)"
        Inner->>Inner: "encodeCustomPluginValue(decoded, customPluginEditedContentOutputEncoding)"
        Inner->>Inner: "route output by customPluginEditedContentLocation"
        Inner-->>Burp: "modified message bytes"
    end
```

If neither Pyro nor the application is running at the time `getMessage` is called, the method logs an error and returns `currentMessage` unchanged ([src/main/java/burp/BridaMessageEditorPlugin.java:364-367]()).

Sources: [src/main/java/burp/BridaMessageEditorPlugin.java:213-373]()

---

## Output Location Modes

The `BridaMessageEditorPluginOutputLocation` enum ([src/main/java/burp/BridaMessageEditorPlugin.java:24-49]()) controls how the final encoded bytes are written back into the HTTP message when `getMessage` is called.

| Enum Value | Display Name | Behavior |
|---|---|---|
| `NONE` | Discard (view only mode) | Returns `currentMessage` immediately; no Frida call is made |
| `CONSOLE` | Print in Brida console and return original request/response | Prints result to Brida console; returns `currentMessage` |
| `COMPLETE_RECALCULATE` | Replace complete request/response (length updated) | Replaces the entire message; `Content-Length` is recalculated via `recalculateMessageBodyLength()` |
| `COMPLETE_NOT_RECALCULATE` | Replace complete request/response (length NOT updated) | Replaces the entire message as-is; no `Content-Length` adjustment |
| `BODY` | Replace request/response body | Replaces body bytes, preserves headers; uses `replaceOutputBody()` |
| `HEADERS` | Replace request/response headers | Replaces headers, preserves body; uses `replaceOutputHeaders()` |
| `REGEX` | Regex (with parenthesys) | Substitutes the first capture group match in `currentMessage` using `customPluginEditedContentLocationString`; falls back to console on no match |

The helper methods `recalculateMessageBodyLength`, `replaceOutputBody`, and `replaceOutputHeaders` are all defined in `CustomPlugin` ([src/main/java/burp/CustomPlugin.java:474-532]()) and use `IExtensionHelpers.buildHttpMessage` internally.

Sources: [src/main/java/burp/BridaMessageEditorPlugin.java:213-373](), [src/main/java/burp/CustomPlugin.java:474-532]()

---

## The Two Frida Calls in Context

A `BridaMessageEditorPlugin` can invoke **two separate Frida functions**, each with its own transformation chain:

**Diagram: Two Frida function call sites**

```mermaid
flowchart TD
    setMsg["setMessage(content, isRequest)"]
    getMsg["getMessage()"]

    viewParams["getParametersCustomPlugin()\ncustomPluginParameter / customPluginParameterEncoding"]
    callFrida["callFrida()\ncustomPluginExportedFunctionName\ncustomPluginOutputDecoding / customPluginOutputEncoding"]
    display["txtInput.setText(result)"]

    editEncode["encodeCustomPluginValue(editedContent)\ncustomPluginEditedContentEncodingFridaInput"]
    editCall["executePyroCall(callexportfunction)\ncustomPluginEditedContentFridaFunctionName"]
    editDecode["decodeCustomPluginOutput()\ncustomPluginEditedContentFridaOutputDecoding"]
    editEncode2["encodeCustomPluginValue()\ncustomPluginEditedContentOutputEncoding"]
    route["route by customPluginEditedContentLocation"]

    setMsg --> viewParams --> callFrida --> display
    getMsg --> editEncode --> editCall --> editDecode --> editEncode2 --> route
```

The two calls are entirely independent: different function names, different parameter extraction strategies, and different transformation chains. A typical use case is: the view function **decrypts** a ciphertext from the message body (so the analyst can read plaintext), and the edit function **re-encrypts** whatever the analyst typed back before forwarding.

Sources: [src/main/java/burp/BridaMessageEditorPlugin.java:174-373](), [src/main/java/burp/CustomPlugin.java:263-302]()

---

## `isEnabled` Check

`BridaMessageEditorPluginInner.isEnabled()` ([src/main/java/burp/BridaMessageEditorPlugin.java:156-161]()) delegates directly to `isPluginEnabled(content, isRequest)` from `CustomPlugin`. This method checks:

1. That `mainPlugin.serverStarted` and `mainPlugin.applicationSpawned` are both true.
2. That the message direction (`isRequest`) matches `customPluginExecuteOn` (`ALL`, `REQUESTS`, or `RESPONSES`).
3. That the message content satisfies `customPluginExecute` (`ALWAYS`, `PLAINTEXT` substring match, or `REGEX` pattern match).

If all three conditions pass, the tab is shown; otherwise it is hidden from the editor.

Sources: [src/main/java/burp/CustomPlugin.java:214-247]()

---

## Serialization: `exportPlugin`

`exportPlugin()` ([src/main/java/burp/BridaMessageEditorPlugin.java:88-115]()) produces a semicolon-delimited string for import/export. Fields are serialized in this order:

1. `getType().ordinal()` — always `1` (`IMESSAGEEDITORTAB`)
2. `customPluginEditedContentLocation.ordinal()`
3. `customPluginEditedContentLocationString` — Base64 encoded
4. `customPluginEditedContentEncodingFridaInput.toString()`
5. `customPluginEditedContentFridaOutputDecoding.toString()`
6. `customPluginEditedContentFridaFunctionName` — Base64 encoded
7. `customPluginEditedContentOutputEncoding.toString()`
8. `customPluginName` — Base64 encoded
9. `customPluginExportedFunctionName` — Base64 encoded
10. `customPluginExecuteOn.ordinal()`
11. `customPluginExecuteOnContextName` — Base64 encoded
12. `customPluginExecute.ordinal()`
13. `customPluginExecuteString` — Base64 encoded
14. `customPluginParameter.ordinal()`
15. `customPluginParameterString` — Base64 encoded
16. `customPluginParameterEncoding.toString()`
17. `customPluginFunctionOutput.ordinal()`
18. `customPluginFunctionOutputString` — Base64 encoded (also used as `tabCaption`)
19. `customPluginOutputEncoding.toString()`
20. `customPluginOutputDecoding.toString()`

Sources: [src/main/java/burp/BridaMessageEditorPlugin.java:88-115]()

---

## Debug Support

`BridaMessageEditorPluginInner` emits debug messages via `printToExternalDebugFrame()` at every significant step of both the view and edit paths. Debug output includes:

- The original request/response bytes
- The parameters sent to Frida (after encoding)
- The Frida return value (after decoding/encoding)
- The final modified message and which output mode was applied

The debug frame itself is a `JTextArea` inside a `JFrame`, opened by calling `enableDebugToExternalFrame()` on the outer `BridaMessageEditorPlugin` instance. This is inherited from `CustomPlugin` ([src/main/java/burp/CustomPlugin.java:313-358]()).

Sources: [src/main/java/burp/BridaMessageEditorPlugin.java:186-203](), [src/main/java/burp/BridaMessageEditorPlugin.java:232-264](), [src/main/java/burp/CustomPlugin.java:304-358]()

---

# Page: Context Menu Plugin

# Context Menu Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/burp/BridaContextMenuPlugin.java](src/main/java/burp/BridaContextMenuPlugin.java)
- [src/main/java/burp/CustomPlugin.java](src/main/java/burp/CustomPlugin.java)

</details>



This page documents `BridaContextMenuPlugin`, which adds a Frida-backed entry to Burp Suite's right-click context menu. When the user right-clicks on a request or response in any message editor or viewer panel, the plugin calls a configured Frida exported function and routes its output back into the message or a popup. For background on the base class and the full transformation pipeline, see the Custom Plugin Engine page ([2.2](#2.2)). For the analogous HTTP listener and message-editor-tab plugin types, see [2.2.1](#2.2.1) and [2.2.2](#2.2.2).

---

## Class Structure

`BridaContextMenuPlugin` in [src/main/java/burp/BridaContextMenuPlugin.java]() extends `CustomPlugin` and implements the Burp API interface `IContextMenuFactory`.

```
BridaContextMenuPlugin
  extends CustomPlugin
  implements IContextMenuFactory
```

The constructor passes `null` for both `customPluginExecute` and `customPluginExecuteString` — unlike `BridaHttpListenerPlugin`, a context menu plugin has no "when to execute" condition because execution is always user-initiated.

The constructor sets its type to `CustomPlugin.CustomPluginType.ICONTEXTMENU` [src/main/java/burp/BridaContextMenuPlugin.java:35]().

**Constructor parameters:**

| Parameter | Type | Purpose |
|---|---|---|
| `customPluginName` | `String` | Display name for the plugin entry |
| `customPluginExportedFunctionName` | `String` | Frida export to call |
| `customPluginExecuteOn` | `CustomPluginExecuteOnValues` | Request, response, or both |
| `customPluginExecuteOnContextName` | `String` | Label shown on the menu item |
| `customPluginParameter` | `CustomPluginParameterValues` | How to extract the Frida input |
| `customPluginParameterString` | `String` | Auxiliary string (regex pattern or fixed values) |
| `customPluginParameterEncoding` | `List<Transformation>` | Encoding chain applied to input |
| `customPluginFunctionOutput` | `CustomPluginFunctionOutputValues` | Where to send Frida's return value |
| `customPluginFunctionOutputString` | `String` | Auxiliary string (regex for output placement) |
| `customPluginOutputEncoding` | `List<Transformation>` | Encoding chain applied to output |
| `customPluginOutputDecoding` | `List<Transformation>` | Decoding chain applied to Frida return value |

Sources: [src/main/java/burp/BridaContextMenuPlugin.java:23-37]()

---

## Lifecycle: enable and disable

| Method | Burp API call | Side effect |
|---|---|---|
| `enable()` | `callbacks.registerContextMenuFactory(this)` | Sets `isOnOff(true)` |
| `disable()` | `callbacks.removeContextMenuFactory(this)` | Sets `isOnOff(false)` |

[src/main/java/burp/BridaContextMenuPlugin.java:62-72]()

The plugin is inactive until `enable()` is explicitly called. Once registered, Burp calls `createMenuItems` on every right-click event.

Sources: [src/main/java/burp/BridaContextMenuPlugin.java:62-72]()

---

## Menu Construction: `createMenuItems`

**Lifecycle of a right-click event:**

```mermaid
flowchart TD
    RC["Right-click in Burp UI"]
    CC["createMenuItems(invocation)"]
    CK{"invocationContext in\n[EDITOR_REQUEST, EDITOR_RESPONSE,\n VIEWER_REQUEST, VIEWER_RESPONSE]?"}
    STORE["Store invocation as currentInvocation"]
    BUILD["Build JMenuItem(customPluginExecuteOnContextName)"]
    ATTACH["Attach ActionListener -> executeAction()"]
    RETURN_MENU["Return List<JMenuItem>"]
    RETURN_NULL["Return null (no menu entry)"]

    RC --> CC
    CC --> CK
    CK -- "Yes" --> STORE
    STORE --> BUILD
    BUILD --> ATTACH
    ATTACH --> RETURN_MENU
    CK -- "No" --> RETURN_NULL
```

The accepted invocation contexts are [src/main/java/burp/BridaContextMenuPlugin.java:77-80]():
- `IContextMenuInvocation.CONTEXT_MESSAGE_EDITOR_REQUEST`
- `IContextMenuInvocation.CONTEXT_MESSAGE_EDITOR_RESPONSE`
- `IContextMenuInvocation.CONTEXT_MESSAGE_VIEWER_REQUEST`
- `IContextMenuInvocation.CONTEXT_MESSAGE_VIEWER_RESPONSE`

The menu item label is always `getCustomPluginExecuteOnContextName()`, which is the human-readable name configured when the plugin was created.

The `currentInvocation` field [src/main/java/burp/BridaContextMenuPlugin.java:21]() holds a reference to the active `IContextMenuInvocation`, which `executeAction` reads later.

Sources: [src/main/java/burp/BridaContextMenuPlugin.java:75-103]()

---

## Action Execution: `executeAction`

`executeAction` is the central method. It is called when the user clicks the menu item.

**Overall flow:**

```mermaid
flowchart TD
    START["executeAction()"]
    GUARD{"serverStarted &&\napplicationSpawned?"}
    ERR["printException: not callable"]
    CTX["getSelectedMessages() + getInvocationContext()"]
    REQRESP{"EDITOR_REQUEST or\nVIEWER_REQUEST?"}
    GETREQ["selectedRequestOrResponse = getRequest()"]
    GETRESP["selectedRequestOrResponse = getResponse()"]
    PARAM{"customPluginParameter\n== CONTEXT?"}
    BOUNDS["getSelectionBounds() -> copy byte range"]
    ENCODE["encodeCustomPluginValue(selectedPortion, ...)"]
    GETPARAMS["getParametersCustomPlugin(selectedRequestOrResponse, isRequest)"]
    CALL["callFrida(parameters) -> ret"]
    OUTPUT["Handle output mode (see Output Modes)"]

    START --> GUARD
    GUARD -- "No" --> ERR
    GUARD -- "Yes" --> CTX
    CTX --> REQRESP
    REQRESP -- "Yes" --> GETREQ
    REQRESP -- "No" --> GETRESP
    GETREQ --> PARAM
    GETRESP --> PARAM
    PARAM -- "CONTEXT" --> BOUNDS
    BOUNDS --> ENCODE
    ENCODE --> CALL
    PARAM -- "Other" --> GETPARAMS
    GETPARAMS --> CALL
    CALL --> OUTPUT
```

Sources: [src/main/java/burp/BridaContextMenuPlugin.java:105-332]()

### Parameter Mode: `CONTEXT`

When `customPluginParameter == CustomPluginParameterValues.CONTEXT`, the highlighted text in the Burp editor is the Frida input [src/main/java/burp/BridaContextMenuPlugin.java:126-132]():

1. `getSelectionBounds()` returns `int[]{start, end}`.
2. `Arrays.copyOfRange(selectedRequestOrResponse, start, end)` extracts the bytes.
3. The parameter encoding chain is applied via `encodeCustomPluginValue`.

This is unique to the context menu plugin type; the `functionParametersIContextMenu` enum set in `CustomPlugin` explicitly includes `CONTEXT` while the HTTP listener set does not [src/main/java/burp/CustomPlugin.java:150-158]().

### Other Parameter Modes

All other parameter extraction delegates to `getParametersCustomPlugin` inherited from `CustomPlugin`. Supported modes for context menu plugins:

| `CustomPluginParameterValues` | Input source |
|---|---|
| `NONE` | No parameters sent to Frida |
| `COMPLETE` | Entire request or response bytes |
| `HEADERS` | Bytes up to (but not including) the body |
| `BODY` | Bytes from body offset to end |
| `CONTEXT` | Bytes highlighted by user in the editor |
| `REGEX` | Captured groups from a regex applied to the message |
| `FIXED` | Literal strings from `customPluginParameterString`, split on `#,#` |
| `POPUP` | User-entered string in a JOptionPane dialog, split on `#,#` |

Sources: [src/main/java/burp/CustomPlugin.java:150-158](), [src/main/java/burp/BridaContextMenuPlugin.java:126-137]()

---

## Output Modes

After `callFrida` returns `ret`, the output is routed based on `customPluginFunctionOutput`. The supported values for context menu plugins are declared in `CustomPlugin.functionOutputValuesIContextMenu` [src/main/java/burp/CustomPlugin.java:202-210]().

```mermaid
flowchart TD
    RET["ret = callFrida(parameters)"]
    OUT{"customPluginFunctionOutput"}
    BRIDA["printSuccessMessage to Brida console"]
    POPUP["JOptionPane.showMessageDialog\n(JTextArea in JScrollPane)"]
    HEADERS["replaceOutputHeaders() -> setRequest/setResponse"]
    BODY["replaceOutputBody() -> setRequest/setResponse"]
    COMPLETER["recalculateMessageBodyLength(ret) -> setRequest/setResponse"]
    COMPLETEN["setRequest/setResponse(ret) directly"]
    REGEX_CK{"invocationContext is\nEDITOR_*?"}
    REGEX_MATCH["Pattern.compile(outputString).matcher -> replace group 1"]
    REGEX_NOMATCH["Fallback to Brida console"]
    REGEX_VIEWER["Fallback to Brida console (non-editable)"]
    CONTEXT_CK{"invocationContext is\nEDITOR_*?"}
    CONTEXT_EDIT["getSelectionBounds -> splice ret\ninto pre + ret + post bytes"]
    CONTEXT_VIEWER["Fallback to JOptionPane popup"]

    RET --> OUT
    OUT -- "BRIDA" --> BRIDA
    OUT -- "POPUP" --> POPUP
    OUT -- "HEADERS" --> HEADERS
    OUT -- "BODY" --> BODY
    OUT -- "COMPLETE_RECALCULATE" --> COMPLETER
    OUT -- "COMPLETE_NOT_RECALCULATE" --> COMPLETEN
    OUT -- "REGEX" --> REGEX_CK
    REGEX_CK -- "Yes (editable)" --> REGEX_MATCH
    REGEX_CK -- "No (viewer)" --> REGEX_VIEWER
    REGEX_MATCH -- "no match" --> REGEX_NOMATCH
    OUT -- "CONTEXT" --> CONTEXT_CK
    CONTEXT_CK -- "Yes (editable)" --> CONTEXT_EDIT
    CONTEXT_CK -- "No (viewer)" --> CONTEXT_VIEWER
```

Sources: [src/main/java/burp/BridaContextMenuPlugin.java:159-323]()

### Output Mode Details

| Output mode | Editable context required | Behavior |
|---|---|---|
| `BRIDA` | No | Calls `printSuccessMessage` in Brida's output tab |
| `POPUP` | No | Opens a `JOptionPane` containing a scrollable `JTextArea` with `ret` |
| `HEADERS` | No | Calls `replaceOutputHeaders(selectedRequestOrResponse, isRequest, new String(ret))`, updates the item |
| `BODY` | No | Calls `replaceOutputBody(selectedRequestOrResponse, isRequest, ret)`, updates the item |
| `COMPLETE_RECALCULATE` | No | Calls `recalculateMessageBodyLength(ret, isRequest)` to fix `Content-Length`, then sets the message |
| `COMPLETE_NOT_RECALCULATE` | No | Sets the full message to `ret` without recalculating `Content-Length` |
| `REGEX` | Yes (`EDITOR_*`) | Compiles `customPluginFunctionOutputString` as a regex; replaces capture group 1 with `ret`; falls back to Brida console on non-editable or no match |
| `CONTEXT` | Yes (`EDITOR_*`) | Reads selection bounds; replaces the highlighted byte range with `ret`; falls back to `JOptionPane` popup on non-editable |

**`CONTEXT` output splice logic** [src/main/java/burp/BridaContextMenuPlugin.java:282-323]():
```
pre  = bytes[0 .. selectionStart]
post = bytes[selectionEnd .. end]
newMessage = pre + ret + post
```
This is handled with `Arrays.copyOfRange` and `ArrayUtils.addAll` from Apache Commons Lang.

Sources: [src/main/java/burp/BridaContextMenuPlugin.java:159-323](), [src/main/java/burp/CustomPlugin.java:202-210]()

---

## Serialization: `exportPlugin`

`exportPlugin` produces a semicolon-delimited string for persisting the plugin configuration to disk [src/main/java/burp/BridaContextMenuPlugin.java:40-60]():

| Position | Field | Encoding |
|---|---|---|
| 0 | `type.ordinal()` | Plain integer (`2` for `ICONTEXTMENU`) |
| 1 | `customPluginName` | Base64 |
| 2 | `customPluginExportedFunctionName` | Base64 |
| 3 | `customPluginExecuteOn.ordinal()` | Plain integer |
| 4 | `customPluginExecuteOnContextName` | Base64 |
| 5 | `customPluginParameter.ordinal()` | Plain integer |
| 6 | `customPluginParameterString` | Base64 |
| 7 | `customPluginParameterEncoding.toString()` | List toString |
| 8 | `customPluginFunctionOutput.ordinal()` | Plain integer |
| 9 | `customPluginFunctionOutputString` | Base64 |
| 10 | `customPluginOutputEncoding.toString()` | List toString |
| 11 | `customPluginOutputDecoding.toString()` | List toString |

This format is the counterpart to the CSV import logic in `BurpExtender`. The `customPluginExecute` and `customPluginExecuteString` fields present on HTTP listener plugins are absent here (no positions 6 and 7 equivalent), because context menu plugins do not define execution conditions.

Sources: [src/main/java/burp/BridaContextMenuPlugin.java:40-60]()

---

## Relationship to CustomPlugin Base Class

```mermaid
classDiagram
    class CustomPlugin {
        +callFrida(parameters) byte[]
        +getParametersCustomPlugin(bytes, isRequest) List~byte[]~
        +encodeCustomPluginValue(bytes, transformations) byte[]
        +decodeCustomPluginOutput(string, transformations) byte[]
        +recalculateMessageBodyLength(bytes, isRequest) byte[]
        +replaceOutputHeaders(bytes, isRequest, headers) byte[]
        +replaceOutputBody(bytes, isRequest, body) byte[]
        +enable() abstract
        +disable() abstract
        +exportPlugin() abstract
    }
    class BridaContextMenuPlugin {
        +currentInvocation IContextMenuInvocation
        +createMenuItems(invocation) List~JMenuItem~
        +executeAction()
        +enable()
        +disable()
        +exportPlugin() String
    }
    class IContextMenuFactory {
        <<interface>>
        +createMenuItems(invocation) List~JMenuItem~
    }
    CustomPlugin <|-- BridaContextMenuPlugin
    IContextMenuFactory <|.. BridaContextMenuPlugin
```

`BridaContextMenuPlugin` contributes only the menu construction and action dispatch. All Frida communication, parameter extraction, transformation chains, and message mutation utilities are inherited from `CustomPlugin`.

Sources: [src/main/java/burp/BridaContextMenuPlugin.java:19-37](), [src/main/java/burp/CustomPlugin.java:28-82]()

---

# Page: Button Plugin

# Button Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/burp/BridaButtonPlugin.java](src/main/java/burp/BridaButtonPlugin.java)
- [src/main/java/burp/CustomPlugin.java](src/main/java/burp/CustomPlugin.java)
- [src/main/java/burp/CustomPluginsTableModel.java](src/main/java/burp/CustomPluginsTableModel.java)

</details>



This page documents `BridaButtonPlugin`, which is the `CustomPluginType.JBUTTON` variant of the custom plugin system. A button plugin adds a clickable `JButton` to the Brida hooks and functions panel, allowing a Frida-exported function to be invoked on demand rather than automatically on HTTP traffic. This page also covers `CustomPluginsTableModel`, which renders all active plugins (of any type) in the plugin management `JTable`.

For background on the abstract base class, enumerations, and the general plugin pipeline, see the Custom Plugin Engine page ([2.2](#2.2)). For the `DefaultHook` data class that button plugins wrap, see [2.4](#2.4).

---

## Class Overview

`BridaButtonPlugin` ([src/main/java/burp/BridaButtonPlugin.java:9-92]()) extends `CustomPlugin` and holds two instance-level references:

| Field | Type | Purpose |
|---|---|---|
| `buttonPanel` | `JPanel` | The panel added to the hooks/functions UI; returned by `addButtonToHooksAndFunctions` |
| `hookOrFunction` | `DefaultHook` | Encapsulates all metadata needed to render and execute the button |

The plugin type is fixed at `CustomPlugin.CustomPluginType.JBUTTON` and is set unconditionally in the constructor ([src/main/java/burp/BridaButtonPlugin.java:35]()).

---

## Supported Parameter and Output Modes

Button plugins do not operate on HTTP messages, so their parameter and output options are a strict subset of what other plugin types support.

**Allowed parameter modes** (`functionParametersJButton`, [src/main/java/burp/CustomPlugin.java:159-162]()):

| `CustomPluginParameterValues` | Meaning |
|---|---|
| `NONE` | No parameters passed to the Frida function |
| `FIXED` | Parameters embedded in plugin definition, split by `#,#` |
| `POPUP` | User is prompted for parameters at click time |

**Allowed output modes** (`functionOutputValuesJButton`, [src/main/java/burp/CustomPlugin.java:211-212]()):

| `CustomPluginFunctionOutputValues` | Meaning |
|---|---|
| `BRIDA` | Return value is printed to the Brida console |

Because a button plugin does not operate on a live HTTP message, all output modes that reference request/response content (`HEADERS`, `BODY`, `COMPLETE_RECALCULATE`, `CONTEXT`, etc.) are unavailable.

Sources: [src/main/java/burp/CustomPlugin.java:159-162](), [src/main/java/burp/CustomPlugin.java:211-212]()

---

## DefaultHook Construction Paths

The constructor builds a `DefaultHook` through one of three branches depending on the combination of `isInterceptorHook` and `customPluginParameter` ([src/main/java/burp/BridaButtonPlugin.java:27-34]()):

**Construction path diagram:**

```mermaid
flowchart TD
    C["BridaButtonPlugin constructor"]
    C --> Q1{"isInterceptorHook?"}
    Q1 -- "true" --> A["new DefaultHook(name, platform, exportName,\n isInterceptorHook=true,\n params=empty list,\n encoding=null,\n popupParameters=false)"]
    Q1 -- "false" --> Q2{"customPluginParameter\n== POPUP?"}
    Q2 -- "true" --> B["new DefaultHook(name, platform, exportName,\n isInterceptorHook=false,\n params=empty list,\n encoding=customPluginParameterEncoding,\n popupParameters=true)"]
    Q2 -- "false" --> C2["new DefaultHook(name, platform, exportName,\n isInterceptorHook=false,\n params=getParametersCustomPlugin(null,false),\n encoding=customPluginParameterEncoding,\n popupParameters=false)"]
```

**Path details:**

| Condition | `popupParameters` | `parameters` | Notes |
|---|---|---|---|
| `isInterceptorHook == true` | `false` | Empty `ArrayList` | Interceptor hooks cannot accept parameters; encoding is `null` |
| `isInterceptorHook == false` AND `POPUP` | `true` | Empty `ArrayList` | Prompt shown at click time by `DefaultHook` |
| `isInterceptorHook == false` AND not `POPUP` | `false` | Result of `getParametersCustomPlugin(null, false)` | Resolves `FIXED` or `NONE` immediately at construction |

The `getParametersCustomPlugin(null, false)` call ([src/main/java/burp/CustomPlugin.java:360-435]()) safely handles `NONE` (returns empty list) and `FIXED` (splits `customPluginParameterString` by `#,#`). Passing `null` as the request/response byte array is safe because neither `NONE` nor `FIXED` inspect message content.

Sources: [src/main/java/burp/BridaButtonPlugin.java:27-34](), [src/main/java/burp/CustomPlugin.java:360-435]()

---

## Enable and Disable Lifecycle

**Lifecycle diagram:**

```mermaid
stateDiagram-v2
    [*] --> Disabled: "constructor (isEnabled=false)"
    Disabled --> Enabled: "enable() calls addButtonToHooksAndFunctions(hookOrFunction)"
    Enabled --> Disabled: "disable() -> removeButtonFromHooksAndFunctions() returns true"
    Enabled --> Enabled: "disable() -> removeButtonFromHooksAndFunctions() returns false\n(application running; interceptor hook cannot be removed)"
```

### `enable()`

[src/main/java/burp/BridaButtonPlugin.java:66-70]()

1. Calls `getMainPlugin().addButtonToHooksAndFunctions(hookOrFunction)`, which renders a `JButton` in the Brida UI and returns the enclosing `JPanel`.
2. Stores the returned panel in `buttonPanel`.
3. Calls `setOnOff(true)`.

### `disable()`

[src/main/java/burp/BridaButtonPlugin.java:73-79]()

1. Only proceeds if `isOn()` is `true`.
2. Calls `getMainPlugin().removeButtonFromHooksAndFunctions(buttonPanel, hookOrFunction)`.
3. **Conditional failure:** For interceptor hooks, removal may be refused if the Frida application is currently running. In that case the method returns `false` and `setOnOff(false)` is **not** called — the plugin remains in the `Enabled` state.
4. If removal succeeds, calls `setOnOff(false)`.

This asymmetry is intentional: an active interceptor hook cannot safely be removed while the agent is attached.

Sources: [src/main/java/burp/BridaButtonPlugin.java:66-79]()

---

## Plugin Serialization (`exportPlugin`)

`exportPlugin()` ([src/main/java/burp/BridaButtonPlugin.java:40-63]()) serializes the plugin to a semicolon-delimited string. String fields are Base64-encoded to avoid delimiter collisions.

**Field order in the exported string:**

| Position | Value | Encoding |
|---|---|---|
| 0 | `getType().ordinal()` (= `3` for `JBUTTON`) | Plain integer |
| 1 | `hookOrFunction.getOs()` | Plain integer |
| 2 | `hookOrFunction.isInterceptorHook()` | `true`/`false` string |
| 3 | `getCustomPluginName()` | Base64 |
| 4 | `getCustomPluginExportedFunctionName()` | Base64 |
| 5 | `getCustomPluginExecuteOn().ordinal()` | Plain integer |
| 6 | `getCustomPluginExecuteOnContextName()` | Base64 |
| 7 | `getCustomPluginParameter().ordinal()` | Plain integer |
| 8 | `getCustomPluginParameterString()` | Base64 |
| 9 | `getCustomPluginParameterEncoding().toString()` | List `toString()` |
| 10 | `getCustomPluginFunctionOutput().ordinal()` | Plain integer |
| 11 | `getCustomPluginFunctionOutputString()` | Base64 |
| 12 | `getCustomPluginOutputEncoding().toString()` | List `toString()` |
| 13 | `getCustomPluginOutputDecoding().toString()` | List `toString()` |

Sources: [src/main/java/burp/BridaButtonPlugin.java:40-63]()

---

## CustomPluginsTableModel

`CustomPluginsTableModel` ([src/main/java/burp/CustomPluginsTableModel.java:9-122]()) extends `AbstractTableModel` and backs the `JTable` that displays all registered plugins in the Brida UI, regardless of type. It holds a `List<CustomPlugin>` and maps each row to a `CustomPlugin` entry.

### Column Schema

[src/main/java/burp/CustomPluginsTableModel.java:34-112]()

| Column index | Name | Type | Value |
|---|---|---|---|
| 0 | Status | `String` | `"Enabled"` or `"Disabled"` via `isOn()` |
| 1 | Plugin name | `String` | `getCustomPluginName()` |
| 2 | Plugin type | `String` | `convertPluginType(getType())` — e.g. `"JButton"` |
| 3 | Frida export name | `String` | `getCustomPluginExportedFunctionName()` |
| 4 | Enable/Disable | `JButton` | Label toggles between `"ENABLE"` and `"DISABLE"` |
| 5 | Debug | `JButton` or `null` | `null` when `type == JBUTTON`; `"OPEN DEBUG WINDOW"` otherwise |
| 6 | Edit | `JButton` | `"EDIT"` |
| 7 | Remove | `JButton` | `"REMOVE"` |

The `Debug` column returns `null` for `JBUTTON` plugins ([src/main/java/burp/CustomPluginsTableModel.java:59-63]()), consistent with `CustomPlugin.enableDebugToExternalFrame()` which explicitly rejects debug windows for this type ([src/main/java/burp/CustomPlugin.java:315-349]()).

Column classes for indices 0–3 are `String.class`; indices 4–7 are `JButton.class` ([src/main/java/burp/CustomPluginsTableModel.java:115-119]()).

**Table model class relationships:**

```mermaid
classDiagram
    class CustomPluginsTableModel {
        +List~CustomPlugin~ customPlugins
        +getColumnCount() int
        +getRowCount() int
        +getValueAt(row, col) Object
        +getColumnName(col) String
        +getColumnClass(col) Class
        +convertPluginType(type) String
    }
    class AbstractTableModel {
        <<abstract>>
    }
    class CustomPlugin {
        <<abstract>>
        +isOn() boolean
        +getCustomPluginName() String
        +getType() CustomPluginType
        +getCustomPluginExportedFunctionName() String
    }
    class BridaButtonPlugin {
        -JPanel buttonPanel
        -DefaultHook hookOrFunction
        +enable()
        +disable()
        +exportPlugin() String
    }
    AbstractTableModel <|-- CustomPluginsTableModel
    CustomPluginsTableModel "1" o-- "many" CustomPlugin
    CustomPlugin <|-- BridaButtonPlugin
```

Sources: [src/main/java/burp/CustomPluginsTableModel.java:9-122](), [src/main/java/burp/CustomPlugin.java:315-349]()

---

## End-to-End Flow

**Diagram: button click to Frida call**

```mermaid
sequenceDiagram
    participant U as "User (Burp UI)"
    participant BP as "BridaButtonPlugin"
    participant DH as "DefaultHook"
    participant ME as "BurpExtender"
    participant PP as "PyroProxy (Pyro4)"
    participant FR as "Frida Agent"

    U->>ME: "clicks JButton in hooks panel"
    ME->>DH: "reads isInterceptorHook, popupParameters, parameters"
    alt "popupParameters == true"
        ME->>U: "JOptionPane.showInputDialog"
        U-->>ME: "user input string"
    end
    ME->>PP: "callexportfunction(exportName, params[])"
    PP->>FR: "rpc.exports[exportName](params)"
    FR-->>PP: "return value (String)"
    PP-->>ME: "ret (String)"
    ME->>BP: "decodeCustomPluginOutput + encodeCustomPluginValue"
    ME->>ME: "print to Brida console (BRIDA output mode)"
```

Sources: [src/main/java/burp/BridaButtonPlugin.java:66-70](), [src/main/java/burp/CustomPlugin.java:263-301]()

---

# Page: Graphical Analysis and Trap Table

# Graphical Analysis and Trap Table

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/burp/BurpExtender.java](src/main/java/burp/BurpExtender.java)
- [src/main/java/burp/DefaultHook.java](src/main/java/burp/DefaultHook.java)
- [src/main/java/burp/TrapTableItem.java](src/main/java/burp/TrapTableItem.java)
- [src/main/java/burp/TrapTableModel.java](src/main/java/burp/TrapTableModel.java)
- [src/main/java/burp/TreePopup.java](src/main/java/burp/TreePopup.java)

</details>



This page covers the binary analysis tree view, the `TreePopup` right-click context menu, and the trap table subsystem (`TrapTableItem`, `TrapTableModel`) that together let you inspect and modify live method behavior at runtime. These components appear in Brida's **Analysis** tab and work by sending Frida RPC calls to enumerate binary structure and install method hooks.

For the data class shared between the trap table and the hooks panel, see [DefaultHook Data Class](#2.4). For the default pre-built hooks exposed as buttons (Android SSL pinning bypass, iOS jailbreak bypass, etc.), see [Button Plugin](#2.2.4).

---

## Overview

The analysis subsystem has two coupled parts:

1. **Tree view** — a `JTree` whose nodes are populated by querying the Frida agent for classes, methods, module imports, and module exports of the attached process.
2. **Trap table** — a `JTable` backed by `TrapTableModel` that lists every method trap currently active, with per-row enable/disable and remove controls.

**Component relationship diagram**

```mermaid
flowchart TD
  BurpExtender["BurpExtender\n(registerExtenderCallbacks)"]
  Tree["JTree tree\n(DefaultMutableTreeNode root = Binary)"]
  TreePopup["TreePopup\n(JPopupMenu)"]
  TrapTable["JTable trapTable"]
  TrapTableModel["TrapTableModel\n(AbstractTableModel)"]
  TrapTableItem["TrapTableItem\n(row data)"]
  DefaultHook["DefaultHook\n(hook state + Frida export name)"]
  treeHooks["treeHooks\n(ArrayList<DefaultHook>)"]

  BurpExtender --> Tree
  BurpExtender --> TrapTable
  Tree -->|"right-click"| TreePopup
  TreePopup -->|"actionPerformed"| BurpExtender
  BurpExtender -->|"adds row"| TrapTableModel
  TrapTableModel --> TrapTableItem
  TrapTableItem --> DefaultHook
  DefaultHook --> treeHooks
  TrapTable -->|"uses model"| TrapTableModel
```

Sources: [src/main/java/burp/BurpExtender.java:196-199](), [src/main/java/burp/BurpExtender.java:279](), [src/main/java/burp/TrapTableModel.java:1-127](), [src/main/java/burp/TrapTableItem.java:1-83](), [src/main/java/burp/TreePopup.java:1-60]()

---

## Tree View Construction

The tree panel is built inside `BurpExtender.registerExtenderCallbacks` on the Swing event dispatch thread. The root node is a `DefaultMutableTreeNode` labelled `"Binary"`, and the `JTree` instance is stored in the field `tree`.

```
tree = new JTree(top);        // top = DefaultMutableTreeNode("Binary")
tree.addMouseListener(BurpExtender.this);
```

A search bar is placed below the scroll pane containing the tree:

| UI element | Action command | Purpose |
|---|---|---|
| `JTextField findTextField` | — | Filter text input |
| `JButton "Search"` | `searchAnalysis` | Searches tree nodes matching the text |
| `JButton loadTreeButton` | `loadTree` | Calls Frida to populate the tree |
| `JButton removeAllGraphicalHooksButton` | — | Removes all active tree-originated hooks |

Sources: [src/main/java/burp/BurpExtender.java:700-734](), [src/main/java/burp/BurpExtender.java:180-181]()

### Loading Tree Data from Frida

When `loadTreeButton` is clicked (`actionCommand = "loadTree"`), `BurpExtender.actionPerformed` calls Frida agent utility functions (documented in [Utility Functions](#4.3)) to enumerate:

- All Java/ObjC **classes** — via `getallclasses`
- All loaded **modules** — via `getallmodules`
- Per-module **imports** — via `getmoduleimports`
- Per-module **exports** — via `getmoduleexports`
- Class **methods** — via `getclassmethods` / `findobjcmethods` / `findjavamethods`

The responses are inserted as child `DefaultMutableTreeNode` instances and the model is refreshed via `DefaultTreeModel`.

The `treeHooks` field [src/main/java/burp/BurpExtender.java:279]() (`ArrayList<DefaultHook>`) tracks `DefaultHook` objects created from tree-selected items; it is initialized to an empty list at startup.

---

## TreePopup Context Menu

`TreePopup` is a `JPopupMenu` shown when the user right-clicks a tree node. It is instantiated by the `MouseListener` registered on `tree`.

**Class: `TreePopup`** — [src/main/java/burp/TreePopup.java:1-60]()

The constructor takes a `BurpExtender` reference and registers it as the `ActionListener` for every item.

### Menu Items

```mermaid
flowchart LR
  TreePopup["TreePopup"]
  Inspect["JMenuItem: Inspect!\nactionCommand = trap"]
  InspectBacktrace["JMenuItem: Inspect with backtrace!\nactionCommand = trapBacktrace"]
  ChangeReturn["JMenu: Change return value"]
  Ptr["JMenuItem: ptr\nactionCommand = changeReturnValuePtr"]
  Str["JMenuItem: String\nactionCommand = changeReturnValueString\n(Android / iOS only)"]
  Int["JMenuItem: int\nactionCommand = changeReturnValueInt"]
  Bool["JMenuItem: boolean\nactionCommand = changeReturnValueBoolean"]
  Demangle["JMenuItem: Demangle Swift name\nactionCommand = demangle\n(iOS only)"]

  TreePopup --> Inspect
  TreePopup --> InspectBacktrace
  TreePopup --> ChangeReturn
  ChangeReturn --> Ptr
  ChangeReturn --> Str
  ChangeReturn --> Int
  ChangeReturn --> Bool
  TreePopup --> Demangle
```

Sources: [src/main/java/burp/TreePopup.java:13-56]()

### Platform Conditions

Two menu items are conditionally present based on the `platform` field queried via `ex.getPlatform()`:

| Menu item | Condition |
|---|---|
| `"String"` return value type | `PLATFORM_ANDROID` or `PLATFORM_IOS` |
| `"Demangle Swift name"` | `PLATFORM_IOS` only |

The platform constants are defined in `BurpExtender` as `PLATFORM_ANDROID = 0`, `PLATFORM_IOS = 1`, `PLATFORM_GENERIC = 2` [src/main/java/burp/BurpExtender.java:118-120]().

### Action Dispatch

All `TreePopup` actions route back to `BurpExtender.actionPerformed`. Upon selecting "Inspect!" or "Inspect with backtrace!", the currently selected tree node is read, a new `TrapTableItem` is constructed with an associated `DefaultHook`, and the row is added to `TrapTableModel`. "Change return value" actions set the `returnValueType` and `newReturnValue` fields on the relevant `TrapTableItem`. "Demangle Swift name" dispatches a Frida call to the `demangle` export.

---

## TrapTableItem — Row Data Model

**File:** [src/main/java/burp/TrapTableItem.java:1-83]()

Each active method trap is represented by a single `TrapTableItem` instance. It carries all metadata needed for the trap table row and for the underlying `DefaultHook` that controls the Frida intercept state.

| Field | Type | Description |
|---|---|---|
| `hook` | `String` | Category label — e.g. the module or class name |
| `type` | `String` | Node type — e.g. `"import"`, `"export"`, `"method"` |
| `name` | `String` | Specific method or class being trapped |
| `backtrace` | `boolean` | Whether a call-stack backtrace is captured on each hit |
| `returnValueType` | `String` | Type of the return value being overridden (`"ptr"`, `"int"`, `"boolean"`, `"String"`) |
| `newReturnValue` | `String` | The replacement value to return, or empty if none |
| `defaultHook` | `DefaultHook` | Holds `isEnabled` state and the Frida export name used to install/remove the hook |

The `defaultHook` association means `TrapTableItem` reuses the same enable/disable lifecycle as `DefaultHook`-based button hooks. `defaultHook.isEnabled()` drives the status column text and the enable/disable button label.

---

## TrapTableModel — Table Model

**File:** [src/main/java/burp/TrapTableModel.java:1-127]()

`TrapTableModel` extends `AbstractTableModel` and manages a `List<TrapTableItem> trappedMethods`.

### Column Schema

| Index | `getColumnName` | `getColumnClass` | `getValueAt` source |
|---|---|---|---|
| 0 | `"Status"` | `String.class` | `"Enabled"` or `"Disabled"` from `defaultHook.isEnabled()` |
| 1 | `"Category"` | `String.class` | `item.getHook()` |
| 2 | `"Type"` | `String.class` | `item.getType()` |
| 3 | `"Method/Class"` | `String.class` | `item.getName()` |
| 4 | `"Backtrace"` | `Boolean.class` | `item.hasBacktrace()` |
| 5 | `"Return value type"` | `String.class` | `item.getReturnValueType()` |
| 6 | `"New return value"` | `String.class` | `item.getNewReturnValue()` |
| 7 | `"Enable/Disable"` | `JButton.class` | `new JButton("ENABLE")` or `new JButton("DISABLE")` |
| 8 | `"Remove"` | `JButton.class` | `new JButton("REMOVE")` |

Sources: [src/main/java/burp/TrapTableModel.java:35-124]()

### Trap Table Row Lifecycle

```mermaid
sequenceDiagram
  participant User
  participant Tree as "JTree tree"
  participant Popup as "TreePopup"
  participant BE as "BurpExtender.actionPerformed"
  participant Model as "TrapTableModel"
  participant Frida as "Frida Agent (via Pyro)"

  User->>Tree: right-click node
  Tree->>Popup: show at cursor
  User->>Popup: select Inspect!
  Popup->>BE: actionPerformed(trap)
  BE->>BE: "create DefaultHook + TrapTableItem"
  BE->>Model: "trappedMethods.add(item)"
  BE->>Frida: "executePyroCall (hook installation)"
  User->>Model: "click DISABLE button (col 7)"
  Model->>BE: "mouseClicked on trapTable"
  BE->>Frida: "executePyroCall (disable hook)"
  BE->>Model: "item.defaultHook.setEnabled(false)"
  BE->>Model: fireTableDataChanged
  User->>Model: "click REMOVE button (col 8)"
  BE->>Frida: "executePyroCall (remove hook)"
  BE->>Model: "trappedMethods.remove(item)"
  BE->>Model: fireTableDataChanged
```

Sources: [src/main/java/burp/TrapTableModel.java:1-127](), [src/main/java/burp/TrapTableItem.java:1-83]()

---

## JTableButtonRenderer — Cell Renderer

**Inner class:** `BurpExtender.JTableButtonRenderer` [src/main/java/burp/BurpExtender.java:303-327]()

This `TableCellRenderer` handles two rendering cases for `trapTable`:

- If the cell value is a `Component` (i.e., a `JButton` in columns 7 and 8), it returns the component directly so it renders as a live button.
- If the cell value is a `String` (columns 0–6), it uses the `defaultRenderer` and then applies foreground color: column 0 gets green for `"Enabled"` and red for `"Disabled"`, all other string columns get black.

This renderer is installed on `trapTable` when the trap table panel is constructed.

---

## Data Flow Summary

```mermaid
flowchart LR
  FridaAgent["Frida Agent\n(bridaFunctions.js)"]
  PyroServer["Python Pyro Server\n(bridaServicePyro.py)"]
  executePyroCall["BurpExtender.executePyroCall()"]
  TreeModel["DefaultTreeModel\n(populates JTree)"]
  MouseListener["MouseAdapter\non tree"]
  TreePopupNode["TreePopup\n(right-click menu)"]
  ActionPerformed["BurpExtender.actionPerformed()"]
  NewTTI["new TrapTableItem(hook, type, name,\nbacktrace, returnValueType,\nnewReturnValue, defaultHook)"]
  TTM["TrapTableModel.trappedMethods"]
  treeHooksArr["treeHooks ArrayList<DefaultHook>"]

  FridaAgent -->|"RPC response (class/method list)"| PyroServer
  PyroServer -->|"return value"| executePyroCall
  executePyroCall -->|"populate nodes"| TreeModel
  TreeModel --> MouseListener
  MouseListener --> TreePopupNode
  TreePopupNode --> ActionPerformed
  ActionPerformed --> NewTTI
  NewTTI --> TTM
  NewTTI -->|"defaultHook reference"| treeHooksArr
  ActionPerformed -->|"hook install / enable / disable"| executePyroCall
```

Sources: [src/main/java/burp/BurpExtender.java:279](), [src/main/java/burp/BurpExtender.java:700-734](), [src/main/java/burp/TreePopup.java:1-60](), [src/main/java/burp/TrapTableItem.java:1-83](), [src/main/java/burp/TrapTableModel.java:1-127]()

---

# Page: DefaultHook Data Class

# DefaultHook Data Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/burp/BurpExtender.java](src/main/java/burp/BurpExtender.java)
- [src/main/java/burp/DefaultHook.java](src/main/java/burp/DefaultHook.java)

</details>



This page documents the `DefaultHook` class: its fields, construction patterns, and how predefined instances are registered in `BurpExtender.initializeDefaultHooks()`. For information on how `DefaultHook` instances are rendered in the graphical analysis trap table, see [Graphical Analysis and Trap Table](#2.3). For the button-based plugin that wraps `DefaultHook` instances in the hooks-and-functions panel, see [Button Plugin](#2.2.4).

---

## Purpose

`DefaultHook` is a plain data class (value object) that represents a single Frida hook or callable export. It is used in two distinct contexts:

1. **Predefined hooks/functions panel** — instances are created by `BurpExtender.initializeDefaultHooks()` and turned into `JButton` entries in the Android, iOS, or Other tab.
2. **Graphical hooks (trap table)** — instances created from tree-based analysis are wrapped in `TrapTableItem` and displayed in the trap table.

Sources: [src/main/java/burp/DefaultHook.java:1-76]()

---

## Class Definition

**File:** [src/main/java/burp/DefaultHook.java:1-76]()

### Fields

| Field | Type | Description |
|---|---|---|
| `name` | `String` | Human-readable label shown in the UI button or trap table |
| `os` | `int` | Platform constant: `PLATFORM_ANDROID` (0), `PLATFORM_IOS` (1), `PLATFORM_GENERIC` (2) |
| `fridaExportName` | `String` | Name of the Frida `rpc.exports` function to invoke |
| `isInterceptorHook` | `boolean` | `true` = passive interceptor hook; `false` = callable one-shot function |
| `isEnabled` | `boolean` | Runtime enabled state; **always initialized to `false`** in constructor |
| `parameters` | `List<byte[]>` | Fixed argument list passed to the Frida export at call time |
| `parametersEncoding` | `List<BurpExtender.Transformation>` | Encoding chain applied to parameters before sending; `null` for no encoding |
| `popupParameters` | `boolean` | `true` = show an input popup to collect parameters at runtime |

Sources: [src/main/java/burp/DefaultHook.java:6-24]()

### Constructor Signature

```
DefaultHook(String name, int os, String fridaExportName,
            boolean isInterceptorHook, List<byte[]> parameters,
            List<BurpExtender.Transformation> parametersEncoding,
            boolean popupParameters)
```

`isEnabled` is not a constructor argument; it is always set to `false` and toggled later via `setEnabled(boolean)`.

Sources: [src/main/java/burp/DefaultHook.java:16-25]()

---

## Construction Patterns

Three patterns appear in `BurpExtender.initializeDefaultHooks()`:

**Pattern 1 — Interceptor hook, no parameters**

Used for passive hooks that intercept calls (SSL pinning bypass, root detection bypass, etc.). `isInterceptorHook=true`, `parametersEncoding=null`, `popupParameters=false`.

**Pattern 2 — Callable function, no parameters**

Used for one-shot Frida functions that require no user input (dump keychain, list aliases, etc.). `isInterceptorHook=false`, `parametersEncoding=null`, `popupParameters=false`.

**Pattern 3 — Callable function with popup parameters**

Used when the Frida function needs runtime input (e.g., `demangle`). `isInterceptorHook=false`, `parametersEncoding=new ArrayList<>()` (non-null), `popupParameters=true`.

The following diagram maps each pattern to the constructor arguments:

**DefaultHook Construction Patterns**

```mermaid
flowchart TD
    A["DefaultHook constructor"] --> B{"isInterceptorHook?"}
    B -->|"true"| C["Interceptor hook\nparametersEncoding=null\npopupParameters=false"]
    B -->|"false"| D{"popupParameters?"}
    D -->|"false"| E["Callable function\nFixed or empty parameters\nparametersEncoding=null"]
    D -->|"true"| F["Callable function\nRuntime popup input\nparametersEncoding=new ArrayList"]
```

Sources: [src/main/java/burp/BurpExtender.java:330-362]()

---

## Predefined Hooks: `initializeDefaultHooks()`

`BurpExtender.initializeDefaultHooks()` ([src/main/java/burp/BurpExtender.java:330-362]()) creates and registers all built-in hooks and functions. Each instance is passed to `addButtonToHooksAndFunctions()`, which routes it to the `androidHooksPanel`, `iOSHooksPanel`, or `genericHooksPanel` based on `os`.

### Android Hooks (`PLATFORM_ANDROID`, `isInterceptorHook=true`)

| `name` (display label) | `fridaExportName` |
|---|---|
| SSL Pinning bypass with CA certificate | `androidpinningwithca1` |
| SSL Pinning bypass without CA certificate | `androidpinningwithoutca1` |
| OkHttp Hostname Verifier bypass | `okhttphostnameverifier` |
| Rooting check bypass | `androidrooting1` |
| Hook keystore stuff | `tracekeystore` |
| Hook crypto stuff | `dumpcryptostuff` |
| Bypass fingerprint 1 | `androidfingerprintbypass1` |
| Bypass fingerprint 2 (hook) | `androidfingerprintbypass2hook` |

### Android Functions (`PLATFORM_ANDROID`, `isInterceptorHook=false`)

| `name` (display label) | `fridaExportName` |
|---|---|
| Bypass fingerprint 2 (function) | `androidfingerprintbypass2function` |
| Dump all aliases in keystore (static) | `listaliasesstatic` |
| Dump all aliases in keystore (runtime) | `listaliasesruntime` |

### iOS Hooks (`PLATFORM_IOS`, `isInterceptorHook=true`)

| `name` (display label) | `fridaExportName` |
|---|---|
| SSL Pinning bypass (iOS 10) | `ios10pinning` |
| SSL Pinning bypass (iOS 11) | `ios11pinning` |
| SSL Pinning bypass (iOS 12) | `ios12pinning` |
| SSL Pinning bypass (iOS 13) | `ios13pinning` |
| Jailbreaking check bypass | `iosjailbreak` |
| Bypass TouchID | `iosbypasstouchid` |
| Dump crypto stuff | `dumpcryptostuffios` |

### iOS Functions (`PLATFORM_IOS`, `isInterceptorHook=false`)

| `name` (display label) | `fridaExportName` | `popupParameters` |
|---|---|---|
| Dump keychain | `iosdumpkeychain` | `false` |
| List files with Data Protection keys | `iosdataprotectionkeys` | `false` |
| Dump and decrypt current encrypted app | `iosdumpcurrentencryptedapp` | `false` |
| Demangle Swift name | `demangle` | `true` |

Sources: [src/main/java/burp/BurpExtender.java:330-362]()

---

## Lifecycle and State

**isEnabled** is the only mutable field used at runtime. The state machine is straightforward:

**DefaultHook.isEnabled State Transitions**

```mermaid
stateDiagram-v2
    [*] --> Disabled : "constructor (isEnabled=false)"
    Disabled --> Enabled : "setEnabled(true)\ncalled from button click\nor TrapTable enable action"
    Enabled --> Disabled : "setEnabled(false)\ncalled when app not running\nor from TrapTable disable action"
```

When the application is running (`applicationSpawned=true`), disabling a single hook via the trap table is blocked with a warning dialog. Enabling a hook while the application is running immediately calls `executePyroCall` with `fridaExportName` and `parameters`.

Sources: [src/main/java/burp/BurpExtender.java:844-863]()

---

## Relationships to Other Components

The diagram below shows the full chain from `DefaultHook` construction to Frida invocation, using exact class and method names from the codebase.

**DefaultHook Usage in the Extension**

```mermaid
flowchart LR
    subgraph "BurpExtender"
        IH["initializeDefaultHooks()"]
        ABTF["addButtonToHooksAndFunctions()"]
        EP["executePyroCall()"]
    end

    subgraph "UI Panels"
        AP["androidHooksPanel"]
        IP["iOSHooksPanel"]
        GP["genericHooksPanel"]
        TT["trapTable (TrapTableModel)"]
    end

    subgraph "Data"
        DH["DefaultHook\n(name, os, fridaExportName,\nisInterceptorHook, isEnabled,\nparameters, parametersEncoding,\npopupParameters)"]
        TTI["TrapTableItem\n.getDefaultHook()"]
    end

    subgraph "Plugin"
        BBP["BridaButtonPlugin\n(JButton wrapper)"]
    end

    IH -->|"new DefaultHook(...)"| DH
    DH --> ABTF
    ABTF -->|"os=ANDROID"| AP
    ABTF -->|"os=IOS"| IP
    ABTF -->|"os=GENERIC"| GP
    AP --> BBP
    IP --> BBP
    GP --> BBP
    DH --> TTI
    TTI --> TT
    BBP -->|"button click: setEnabled(true)"| DH
    TT -->|"enable/disable/remove"| DH
    DH -->|"fridaExportName + parameters"| EP
```

Sources: [src/main/java/burp/DefaultHook.java:1-76](), [src/main/java/burp/BurpExtender.java:330-362](), [src/main/java/burp/BurpExtender.java:833-896]()

---

## Accessor Summary

All fields are accessed through conventional getters and setters:

| Method | Returns |
|---|---|
| `getName()` / `setName(String)` | `String` |
| `getOs()` / `setOs(int)` | `int` |
| `getFridaExportName()` / `setFridaExportName(String)` | `String` |
| `isInterceptorHook()` / `setInterceptorHook(boolean)` | `boolean` |
| `isEnabled()` / `setEnabled(boolean)` | `boolean` |
| `getParameters()` / `setParameters(List<byte[]>)` | `List<byte[]>` |
| `getParametersEncoding()` / `setParametersEncoding(List<Transformation>)` | `List<BurpExtender.Transformation>` |
| `isPopupParameters()` / `setPopupParameters(boolean)` | `boolean` |

Sources: [src/main/java/burp/DefaultHook.java:26-74]()

---

# Page: Python Pyro Server

# Python Pyro Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [res/bridaServicePyro.py](res/bridaServicePyro.py)

</details>



This page documents `res/bridaServicePyro.py`, the Python bridge process that sits between the Burp Suite Java extension and the Frida instrumentation runtime. It exposes a [Pyro4](https://pyro4.readthedocs.io/) RPC interface that the Java layer calls to control Frida sessions and invoke Frida script exports.

For the Java side that spawns this process and calls into it, see [BurpExtender Main Class](#2.1). For the Frida script exports that `callexportfunction` invokes, see [Frida Agent Scripts](#4).

---

## Role in the Overall Architecture

The Python server is the middle layer in Brida's three-layer architecture. It is started as a subprocess by the Java extension, listens on a configurable host/port for Pyro4 RPC calls, and translates those calls into Frida API operations.

**Architecture diagram: Python Pyro Server in context**

```mermaid
flowchart LR
    A["BurpExtender.java\n(Java)"] -->|"Pyro4 RPC"| B["BridaServicePyro\n(Python / bridaServicePyro.py)"]
    B -->|"frida Python API"| C["Frida Runtime\n(device / frida-server)"]
    C -->|"script exports_sync"| D["brida.js\n(Frida Agent)"]
    D -->|"return value"| B
    B -->|"return value"| A
```

Sources: [res/bridaServicePyro.py:1-144]()

---

## Startup and Daemon Registration

The script is launched directly from the command line by the Java extension, passing `host` and `port` as positional arguments.

[res/bridaServicePyro.py:132-144]()

The startup sequence is:

1. Replace `sys.stdout` and `sys.stderr` with `Unbuffered` wrappers (see below).
2. Read `host` from `sys.argv[1]` and `port` from `sys.argv[2]`.
3. Instantiate a `Pyro4.Daemon` bound to that host and port.
4. Instantiate `BridaServicePyro(daemon)` and register it with the daemon under the fixed object ID `BridaServicePyro`.
5. Print `"Ready."` to stdout — the Java side reads this string to know the server is accepting connections.
6. Enter `daemon.requestLoop()`, blocking until `shutdown()` is called.

**Startup sequence diagram**

```mermaid
sequenceDiagram
    participant Java as "BurpExtender.java"
    participant Py as "bridaServicePyro.py"
    participant Pyro as "Pyro4.Daemon"

    Java->>Py: "spawn subprocess(host, port)"
    Py->>Py: "sys.stdout = Unbuffered(sys.stdout)"
    Py->>Pyro: "Pyro4.Daemon(host, port)"
    Py->>Pyro: "daemon.register(bs, objectId='BridaServicePyro')"
    Py->>Java: "print('Ready.')"
    Py->>Pyro: "daemon.requestLoop()"
```

Sources: [res/bridaServicePyro.py:132-144]()

---

## `Unbuffered` Class

| Attribute | Detail |
|---|---|
| **File** | `res/bridaServicePyro.py` |
| **Lines** | [res/bridaServicePyro.py:10-20]() |
| **Purpose** | Wraps a stream so every `write` and `writelines` call is immediately followed by `flush()` |

Python's default stdout buffering causes the Java `ProcessBuilder`-based reader to block indefinitely waiting for output that never arrives. `Unbuffered` eliminates this by flushing on every write. It delegates all other attribute access to the underlying stream via `__getattr__`.

Applied at module level to both `sys.stdout` and `sys.stderr`:

[res/bridaServicePyro.py:132-133]()

---

## `BridaServicePyro` Class

Decorated with `@Pyro4.expose`, making all its public methods callable over the Pyro4 RPC connection.

[res/bridaServicePyro.py:22-129]()

The constructor stores a reference to the `Pyro4.Daemon` instance so the `shutdown()` method can stop the event loop.

### Method Summary

| Method | Signature | Purpose |
|---|---|---|
| `attach_application` | `(pid, frida_script, device, host_port_device_id)` | Attaches Frida to a running process |
| `spawn_application` | `(application_id, frida_script, device, host_port_device_id)` | Spawns and attaches to a new process |
| `resume_application` | `()` | Resumes a spawned (suspended) process |
| `reload_script` | `()` | Reloads the Frida script into the current session |
| `disconnect_application` | `()` | Kills the target process |
| `detach_application` | `()` | Detaches the Frida session without killing |
| `callexportfunction` | `(methodName, args)` | Calls a named export from the loaded Frida script |
| `shutdown` | `()` | Stops the Pyro4 daemon (one-way) |

---

## Device Selection

Both `attach_application` and `spawn_application` use the same five-branch device selection logic, driven by the `device` string parameter.

[res/bridaServicePyro.py:36-45]() (attach), [res/bridaServicePyro.py:62-71]() (spawn)

| `device` value | Frida API call | Description |
|---|---|---|
| `"local"` | `frida.get_local_device()` | Local device (e.g., same machine) |
| `"usb"` | `frida.get_usb_device()` | First USB-connected device |
| `"remote"` | `frida.get_remote_device()` | Default remote device |
| `"device"` | `frida.get_device(host_port_device_id)` | Specific device by ID |
| *(any other)* | `frida.get_device_manager().add_remote_device(host_port_device_id)` | Adds and uses a remote device by host:port |

---

## `attach_application`

[res/bridaServicePyro.py:27-55]()

1. If `pid` is numeric (checked with `.isnumeric()`), converts it to `int`; otherwise keeps it as a string (process name).
2. Selects the Frida device (see table above).
3. Calls `self.device.attach(self.pid)` to get a session.
4. Reads the script file from `frida_script` path using UTF-8 encoding via `codecs.open`.
5. Creates and loads the script into the session.

**attach flow diagram**

```mermaid
flowchart TD
    A["attach_application(pid, frida_script, device, host_port_device_id)"] --> B{"pid.isnumeric()?"}
    B -->|"yes"| C["self.pid = int(pid)"]
    B -->|"no"| D["self.pid = pid (string)"]
    C --> E["device selection"]
    D --> E
    E --> F["self.device.attach(self.pid)"]
    F --> G["codecs.open(frida_script, 'r', 'utf-8')"]
    G --> H["session.create_script(source)"]
    H --> I["script.load()"]
```

Sources: [res/bridaServicePyro.py:27-55]()

---

## `spawn_application`

[res/bridaServicePyro.py:57-86]()

The spawn flow differs from attach in that it calls `self.device.spawn([self.application_id])` to start the process, receiving a PID, then immediately attaches. The process is left **suspended** after spawn; a subsequent call to `resume_application` is required to start execution.

**spawn vs attach comparison**

```mermaid
flowchart LR
    subgraph "spawn_application"
        S1["device selection"] --> S2["device.spawn([application_id])"]
        S2 --> S3["device.attach(pid)"]
        S3 --> S4["script.load()"]
        S4 --> S5["(process suspended — await resume_application)"]
    end
    subgraph "attach_application"
        A1["device selection"] --> A2["device.attach(pid)"]
        A2 --> A3["script.load()"]
    end
```

Sources: [res/bridaServicePyro.py:27-86]()

---

## `resume_application`

[res/bridaServicePyro.py:88-92]()

Calls `self.device.resume(self.pid)`. Only meaningful after `spawn_application`, which leaves the process suspended. Called from the Java side after the Frida script has been loaded and hooks are in place.

---

## `reload_script`

[res/bridaServicePyro.py:94-102]()

Re-reads the script file from the stored `self.frida_script` path and calls `session.create_script(source)` followed by `script.load()` on the existing session. This replaces `self.script` with the new script object, allowing live updates to the Frida agent without restarting the session.

---

## `disconnect_application` and `detach_application`

| Method | Frida call | Effect |
|---|---|---|
| `disconnect_application` | `self.device.kill(self.pid)` | Terminates the target process |
| `detach_application` | `self.session.detach()` | Removes Frida instrumentation; process continues running |

Sources: [res/bridaServicePyro.py:104-112]()

---

## `callexportfunction`

[res/bridaServicePyro.py:114-124]()

This is the primary runtime RPC method. It invokes a named export from the loaded Frida script synchronously.

```
method_to_call = getattr(self.script.exports_sync, methodName)
```

`exports_sync` is the Frida Python API's synchronous view of the script's `rpc.exports` object. Any name registered in the JavaScript agent under `rpc.exports` becomes callable here.

**Argument handling:** The Java side passes a `List` object via Pyro4. To avoid serialization issues at the Python–Java boundary, the method explicitly iterates the argument list and builds a new native Python list `s` before unpacking it with `*s` in the call.

[res/bridaServicePyro.py:118-123]()

**callexportfunction data flow**

```mermaid
sequenceDiagram
    participant Java as "BurpExtender.executePyroCall()"
    participant Pyro as "BridaServicePyro.callexportfunction()"
    participant FridaSync as "script.exports_sync"
    participant JS as "rpc.exports (brida.js)"

    Java->>Pyro: "callexportfunction(methodName, args)"
    Pyro->>Pyro: "build list s from args"
    Pyro->>FridaSync: "getattr(exports_sync, methodName)(*s)"
    FridaSync->>JS: "RPC call over Frida channel"
    JS-->>FridaSync: "return value"
    FridaSync-->>Pyro: "return_value"
    Pyro-->>Java: "return_value"
```

Sources: [res/bridaServicePyro.py:114-124]()

---

## `shutdown`

[res/bridaServicePyro.py:126-129]()

Decorated with `@Pyro4.oneway`, meaning the Java caller does not wait for a response. Internally it calls `self.daemon.shutdown()`, which causes `daemon.requestLoop()` to return and the process to exit.

The `@Pyro4.oneway` decoration is necessary because once the daemon shuts down, there is no channel left to send a response over; a normal call would hang.

---

## State Held by `BridaServicePyro`

The instance accumulates state across multiple RPC calls:

| Instance variable | Set by | Used by |
|---|---|---|
| `self.daemon` | `__init__` | `shutdown` |
| `self.frida_script` | `attach_application`, `spawn_application` | `reload_script` |
| `self.pid` | `attach_application`, `spawn_application` | `resume_application`, `disconnect_application` |
| `self.device` | `attach_application`, `spawn_application` | `resume_application`, `disconnect_application` |
| `self.session` | `attach_application`, `spawn_application` | `reload_script`, `detach_application` |
| `self.script` | `attach_application`, `spawn_application`, `reload_script` | `callexportfunction` |
| `self.application_id` | `spawn_application` | (stored for reference) |

Sources: [res/bridaServicePyro.py:22-129]()

---

# Page: Frida Agent Scripts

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

# Page: Android Hooks

# Android Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [res/androidDefaultHooks.js](res/androidDefaultHooks.js)
- [res/brida.js](res/brida.js)
- [res/bridaFunctions.js](res/bridaFunctions.js)

</details>



This page documents `res/androidDefaultHooks.js`, which provides the pre-built Android security bypass and tracing hooks bundled with Brida. These functions are exported through `rpc.exports` in `res/brida.js` and can be invoked via the Burp extension's button plugin system or directly as custom plugin functions.

For the broader context of how `rpc.exports` works and how these functions are called from the Java side, see [Frida Agent Scripts](#4). For how button plugins invoke these hooks by name, see [Button Plugin](#2.2.4).

---

## Module Exports

[res/androidDefaultHooks.js:3-8]()

All public functions are declared in the `module.exports` object at the top of the file and re-exported from `res/brida.js`:

| Exported name | Category |
|---|---|
| `androidpinningwithca1` | SSL Pinning Bypass |
| `androidpinningwithoutca1` | SSL Pinning Bypass |
| `okhttphostnameverifier` | SSL Pinning Bypass |
| `androidrooting1` | Root Detection Bypass |
| `androidfingerprintbypass1` | Fingerprint Bypass |
| `androidfingerprintbypass2hook` | Fingerprint Bypass |
| `androidfingerprintbypass2function` | Fingerprint Bypass |
| `tracekeystore` | KeyStore Tracing |
| `listaliasesstatic` | KeyStore Tracing |
| `listaliasesruntime` | KeyStore Tracing |
| `dumpcryptostuff` | Cipher Tracing |

> **Naming constraint:** All export names are lowercase. Pyro4 lowercases all attribute names during RPC dispatch; names with uppercase letters would fail to resolve. See [Frida Agent Scripts](#4) for details.

**Sources:** [res/androidDefaultHooks.js:3-8](), [res/brida.js:5-17](), [res/brida.js:54-58]()

---

## SSL Pinning Bypasses

**Exported functions overview diagram:**

```mermaid
flowchart TD
    A["androidpinningwithca1"] --> B["SSLContext.init() overload"]
    A --> C["FileInputStream /data/local/tmp/cert-der.crt"]
    A --> D["KeyStore + TrustManagerFactory"]
    A --> E["auxiliary_android_pinning_hooks()"]

    F["androidpinningwithoutca1"] --> G["Java.registerClass com.sensepost.test.TrustManager"]
    F --> H["SSLContext.init() overload"]
    F --> E

    I["okhttphostnameverifier"] --> J["Java.registerClass org.dummyPackage.MyHostnameVerifier"]
    I --> K["OkHttpClient.hostnameVerifier overload"]
```

Sources: [res/androidDefaultHooks.js:10-138]()

### `androidpinningwithca1`

[res/androidDefaultHooks.js:41-97]()

This hook replaces the app's `TrustManager` with one backed by a custom CA certificate on the device filesystem. Steps:

1. Reads `/data/local/tmp/cert-der.crt` via `java.io.FileInputStream` and `java.io.BufferedInputStream`.
2. Creates a `java.security.KeyStore` and installs the certificate under the alias `"ca"`.
3. Builds a `javax.net.ssl.TrustManagerFactory` initialized from that `KeyStore`.
4. Hooks `javax.net.ssl.SSLContext.init(KeyManager[], TrustManager[], SecureRandom)` so that every invocation substitutes the app's `TrustManager` array with the one from the custom `TrustManagerFactory`.
5. Calls `auxiliary_android_pinning_hooks()` to install additional platform-specific hooks.

**Use case:** Apps on Android 7+ that bundle their own CA list or use network security config. The Burp proxy CA must be placed at `/data/local/tmp/cert-der.crt` on the device.

---

### `androidpinningwithoutca1`

[res/androidDefaultHooks.js:99-138]()

This hook registers a permissive `TrustManager` class at runtime without requiring a CA file. Steps:

1. Registers `com.sensepost.test.TrustManager` via `Java.registerClass`. Its `checkClientTrusted`, `checkServerTrusted`, and `getAcceptedIssuers` methods are no-ops.
2. Hooks `javax.net.ssl.SSLContext.init()` to replace the `TrustManager[]` argument with an instance of this class.
3. Calls `auxiliary_android_pinning_hooks()`.

**Use case:** Apps targeting Android < 7 or apps that do not use network security config.

---

### `okhttphostnameverifier`

[res/androidDefaultHooks.js:10-39]()

Bypasses OkHttp3's hostname verification independently of the TrustManager chain:

1. Registers `org.dummyPackage.MyHostnameVerifier` via `Java.registerClass`, implementing `javax.net.ssl.HostnameVerifier`. Its `verify` method always returns `true`.
2. Hooks `okhttp3.OkHttpClient.hostnameVerifier()` (no-arg overload) to return a new instance of the custom verifier.

This does not affect the certificate trust chain — it only skips hostname matching.

---

## Root Detection Bypass

### `androidrooting1`

[res/androidDefaultHooks.js:140-483]()

A comprehensive multi-vector root bypass. All hooks are installed inside a single `Java.perform` call.

**Root data constants used by the hooks:**

| Constant | Type | Purpose |
|---|---|---|
| `RootPackages` | `string[]` | Known root-related APK package names (e.g. `com.topjohnwu.magisk`) |
| `RootBinaries` | `string[]` | Known root binary names (e.g. `su`, `busybox`, `magisk`) |
| `RootProperties` | `object` | Hardened values for security-sensitive system properties |

**Hooks installed:**

```mermaid
flowchart LR
    subgraph "Java Layer"
        PM["ApplicationPackageManager\n.getPackageInfo()"]
        FE["java.io.File\n.exists()"]
        RE1["Runtime.exec(String)"]
        RE2["Runtime.exec(String[])"]
        RE3["Runtime.exec(String,String[])"]
        RE4["Runtime.exec(String[],String[])"]
        RE5["Runtime.exec(String[],String[],File)"]
        RE6["Runtime.exec(String,String[],File)"]
        SC["java.lang.String\n.contains()"]
        SP["SystemProperties\n.get(String)"]
        BR["BufferedReader\n.readLine()"]
        PB["ProcessBuilder\n.start()"]
    end
    subgraph "Native Layer (libc.so)"
        FO["fopen"]
        SY["system"]
    end

    PM -->|"substitute root pkg name"| A1["fake package name"]
    FE -->|"return false for RootBinaries"| A2["false"]
    RE1 & RE2 & RE3 & RE4 & RE5 & RE6 -->|"redirect getprop/mount/su/sh/id"| A3["grep or fake cmd"]
    SC -->|"block test-keys detection"| A4["false"]
    SP -->|"return hardened values"| A5["RootProperties[name]"]
    FO -->|"rewrite path to /notexists"| A6["/notexists"]
    SY -->|"rewrite command string"| A7["grep or fake cmd"]
    BR -->|"replace test-keys in build.prop"| A8["release-keys"]
    PB -->|"replace suspicious commands"| A9["grep or fake cmd"]
```

**Sources:** [res/androidDefaultHooks.js:143-163](), [res/androidDefaultHooks.js:215-433]()

#### Key implementation details

- **`PackageManager.getPackageInfo`** [res/androidDefaultHooks.js:215-222](): Checks `pname` against `RootPackages`; replaces with `"set.package.name.to.a.fake.one.so.we.can.bypass.it"` if found.
- **`File.exists`** [res/androidDefaultHooks.js:224-233](): Checks the filename portion against `RootBinaries` and returns `false`.
- **`Runtime.exec` (6 overloads)** [res/androidDefaultHooks.js:235-337](): Scans command strings for `getprop`, `mount`, `build.prop`, `id`, `sh`; redirects to `"grep"`. Intercepts `su` and redirects to a deliberately non-existent command string.
- **`String.contains`** [res/androidDefaultHooks.js:339-345](): Returns `false` when the argument is `"test-keys"`.
- **`SystemProperties.get(String)`** [res/androidDefaultHooks.js:347-355](): Returns values from `RootProperties` for keys `ro.build.selinux`, `ro.debuggable`, `service.adb.root`, `ro.secure`.
- **Native `fopen`** [res/androidDefaultHooks.js:357-373](): Uses `Interceptor.attach` on `libc.so!fopen`. In `onEnter`, reads the path argument via `ptr(args[0]).readCString()`, extracts the filename, and overwrites the pointer with `"/notexists"` if it matches a root binary.
- **Native `system`** [res/androidDefaultHooks.js:375-394](): Uses `Interceptor.attach` on `libc.so!system`. Overwrites the command string pointer for matching commands.
- **`BufferedReader.readLine`** [res/androidDefaultHooks.js:396-408](): Replaces `ro.build.tags=test-keys` with `ro.build.tags=release-keys` in any line read.
- **`ProcessBuilder.start`** [res/androidDefaultHooks.js:410-433](): Inspects the command list from `this.command()`; calls `this.command(["grep"])` before `start()` if suspicious commands are found.

---

## Fingerprint Bypasses

Two bypass strategies are provided. Both originate from FSecureLABS' android-keystore-audit scripts.

### Strategy 1: Direct bypass (`androidfingerprintbypass1`)

[res/androidDefaultHooks.js:487-633]()

Immediately calls `onAuthenticationSucceeded` with a fabricated `AuthenticationResult` when `authenticate()` is intercepted. No user fingerprint scan occurs.

**Hooks installed:**

| Hook target | API level | Notes |
|---|---|---|
| `BiometricPrompt.authenticate(CancellationSignal, Executor, Callback)` | 28+ | Wrapped in try/catch |
| `BiometricPrompt.authenticate(CryptoObject, CancellationSignal, Executor, Callback)` | 28+ | Wrapped in try/catch |
| `FingerprintManagerCompat.authenticate(...)` | compat | Tries `android.support.v4` then `androidx.core` |
| `FingerprintManager.authenticate(...)` | pre-28 | Tries `android.hardware` then `androidx.core` |

The helper `getAuthResult()` [res/androidDefaultHooks.js:512-525]() attempts three constructor signatures for `AuthenticationResult` to handle API differences.

`hookFingerprintManagerCompat_authenticate` [res/androidDefaultHooks.js:556-590]() intercepts the `authenticate` call and overrides `onAuthenticationFailed` on the callback object to call `onAuthenticationSucceeded` instead.

---

### Strategy 2: Exception-handling bypass

This two-phase approach is designed for apps that use `CryptoObject`-backed authentication where the key is locked to biometric enrollment. It intercepts `Cipher` operations and absorbs `IllegalBlockSizeException`.

**Phase 1 — `androidfingerprintbypass2hook`** [res/androidDefaultHooks.js:638-1102]()

```mermaid
sequenceDiagram
    participant App
    participant Hook as "androidfingerprintbypass2hook"
    participant globalThis

    App->>Hook: "authenticate() called"
    Hook->>globalThis: "authenticationResultInst = Java.retain(...)"
    Hook->>globalThis: "callbackG = Java.retain(callback)"
    Note over Hook: "Cipher.doFinal / Cipher.update hooks<br/>catch IllegalBlockSizeException<br/>and return passthrough values"
```

- Stores `authenticationResultInst` and `callbackG` in `globalThis` via `Java.retain()` to prevent GC.
- Hooks all 7 `Cipher.doFinal` overloads [res/androidDefaultHooks.js:821-984]() and 5 `Cipher.update` overloads [res/androidDefaultHooks.js:986-1099]().
- Each `doFinal`/`update` hook wraps the original call in a try/catch; if `javax.crypto.IllegalBlockSizeException` is thrown, returns a fallback value (input array, `1`, or `null` depending on signature) instead of re-throwing.

**Phase 2 — `androidfingerprintbypass2function`** [res/androidDefaultHooks.js:1106-1142]()

Called manually (e.g. from a Brida button plugin) after the fingerprint prompt has appeared:

1. Registers `com.MWR.Runner` via `Java.registerClass`, implementing `java.lang.Runnable`.
2. `run()` calls `globalThis.callbackG.onAuthenticationSucceeded(globalThis.authenticationResultInst)`.
3. Posts the `Runner` to the main looper using `android.os.Handler(Looper.getMainLooper())`.

This ensures the callback is invoked on the UI thread, which is required by `BiometricPrompt`.

---

## KeyStore Tracing

### `tracekeystore`

[res/androidDefaultHooks.js:1146-1339]()

Installs hooks on the entire `java.security.KeyStore` API surface. All hooks log arguments and the keystore type to the console.

**Hooks installed by `tracekeystore`:**

| Hook function | Target method |
|---|---|
| `hookKeystoreConstructor` | `KeyStore.$init(KeyStoreSpi, Provider, String)` |
| `hookKeystoreGetInstance` | `KeyStore.getInstance(String)` |
| `hookKeystoreGetInstance_Provider` | `KeyStore.getInstance(String, String)` |
| `hookKeystoreGetInstance_Provider2` | `KeyStore.getInstance(String, Provider)` |
| `hookKeystoreLoad` | `KeyStore.load(LoadStoreParameter)` |
| `hookKeystoreLoadStream` | `KeyStore.load(InputStream, char[])` |
| `hookKeystoreStore` | `KeyStore.store(LoadStoreParameter)` |
| `hookKeystoreStoreStream` | `KeyStore.store(OutputStream, char[])` |
| `hookKeystoreGetKey` | `KeyStore.getKey(String, char[])` |
| `hookKeystoreSetEntry` | `KeyStore.setEntry(String, Entry, ProtectionParameter)` |
| `hookKeystoreSetKeyEntry` | `KeyStore.setKeyEntry(String, Key, char[], Certificate[])` |
| `hookKeystoreSetKeyEntry2` | `KeyStore.setKeyEntry(String, byte[], Certificate[])` |
| `hookKeystoreGetCertificateChain` | `KeyStore.getCertificateChain(String)` |
| `hookKeystoreGetEntry` | `KeyStore.getEntry(String, ProtectionParameter)` |

The three `getInstance` hooks additionally push each created `KeyStore` instance into `globalThis.keystoreList` using `Java.retain()` [res/androidDefaultHooks.js:1194](), [res/androidDefaultHooks.js:1205](), [res/androidDefaultHooks.js:1216]().

---

### `listaliasesstatic`

[res/androidDefaultHooks.js:1344-1351]()

Iterates over predefined keystore type strings and enumerates aliases in each. The types checked are: `AndroidKeyStore`, `AndroidCAStore`, `BKS`, `BouncyCastle`, `PKCS12`. Returns `"[done]"`.

---

### `listaliasesruntime`

[res/androidDefaultHooks.js:1357-1365]()

Iterates over `globalThis.keystoreList` (populated by `tracekeystore`'s `getInstance` hooks) and dumps aliases from each collected `KeyStore` instance. Returns `"[done]"`.

> `tracekeystore` must have been called before `listaliasesruntime` is called; otherwise `keystoreList` will be empty.

---

## Cipher Tracing

### `dumpcryptostuff`

[res/androidDefaultHooks.js:1371-]()

Hooks the full `javax.crypto.Cipher` API. All hooks log operation parameters to the console and collect `Cipher` instances in a local `cipherList` array.

**Cipher hooks installed:**

| Hook function | Target overload |
|---|---|
| `hookCipherGetInstance` | `Cipher.getInstance(String)` |
| `hookCipherGetInstance2` | `Cipher.getInstance(String, Provider)` |
| `hookCipherGetInstance3` | `Cipher.getInstance(String, String)` |
| `hookCipherInit` | `Cipher.init(int, Certificate)` |
| `hookCipherInit2` | `Cipher.init(int, Key)` |
| `hookCipherInit3` | `Cipher.init(int, Key, AlgorithmParameters)` |
| `hookCipherInit4` | `Cipher.init(int, Key, AlgorithmParameterSpec)` |
| `hookCipherInit5` | `Cipher.init(int, Certificate, SecureRandom)` |
| `hookCipherInit6` | `Cipher.init(int, Key, SecureRandom)` |
| `hookCipherInit7` | `Cipher.init(int, Key, AlgorithmParameterSpec, SecureRandom)` |
| `hookCipherInit8` | `Cipher.init(int, Key, AlgorithmParameters, SecureRandom)` |
| `hookDoFinal` (×7) | All `Cipher.doFinal(...)` overloads |
| `hookUpdate` (×5) | All `Cipher.update(...)` overloads |

The `init` hooks use a local `decodeMode()` helper to convert the mode integer (`ENCRYPT_MODE=1`, `DECRYPT_MODE=2`, etc.) into a human-readable string for log output.

**Sources:** [res/androidDefaultHooks.js:1371-1401]()

---

## Hook Coverage Summary

```mermaid
flowchart LR
    subgraph "res/androidDefaultHooks.js"
        subgraph "SSL Pinning"
            wca["androidpinningwithca1"]
            woca["androidpinningwithoutca1"]
            okhttp["okhttphostnameverifier"]
        end
        subgraph "Root Detection"
            root["androidrooting1"]
        end
        subgraph "Fingerprint"
            fp1["androidfingerprintbypass1"]
            fp2h["androidfingerprintbypass2hook"]
            fp2f["androidfingerprintbypass2function"]
        end
        subgraph "KeyStore"
            tks["tracekeystore"]
            las["listaliasesstatic"]
            lar["listaliasesruntime"]
        end
        subgraph "Cipher"
            dcs["dumpcryptostuff"]
        end
    end

    wca --> SC1["SSLContext.init"]
    woca --> SC1
    okhttp --> OK["OkHttpClient.hostnameVerifier"]
    root --> PM["ApplicationPackageManager.getPackageInfo"]
    root --> NF["libc.so fopen / system"]
    root --> RTE["Runtime.exec (6 overloads)"]
    root --> PB["ProcessBuilder.start"]
    fp1 --> BPT["BiometricPrompt.authenticate"]
    fp1 --> FMC["FingerprintManagerCompat.authenticate"]
    fp2h --> BPT
    fp2h --> CDF["Cipher.doFinal / update"]
    fp2f --> LOOPER["android.os.Handler (main looper)"]
    tks --> KSI["KeyStore.getInstance / load / store / ..."]
    dcs --> CI["Cipher.getInstance / init / doFinal / update"]
```

**Sources:** [res/androidDefaultHooks.js:1-1365](), [res/brida.js:54-58]()

---

# Page: iOS Hooks

# iOS Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [res/brida.js](res/brida.js)
- [res/iosDefaultHooks.js](res/iosDefaultHooks.js)

</details>



This page documents all functions defined in `res/iosDefaultHooks.js` and exported through `res/brida.js` via `rpc.exports`. These hooks cover SSL/TLS pinning bypass, biometric bypass, jailbreak detection bypass, data inspection (Keychain, Data Protection, FairPlay decryption), CommonCrypto tracing, and Swift symbol demangling. For context on how these functions are invoked from Burp Suite, see the Custom Plugin Engine ([2.2]()) and the Python Pyro bridge ([3]()). For the Android counterpart, see Android Hooks ([4.1]()).

---

## Export Overview

All functions are exported from the module at `res/iosDefaultHooks.js` and re-exported from `res/brida.js` as `rpc.exports` entries, making them callable via Pyro RPC.

[res/iosDefaultHooks.js:3-7]()
[res/brida.js:59-61]()

| Exported Name | Category | Target |
|---|---|---|
| `ios10pinning` | SSL Pinning Bypass | `tls_helper_create_peer_trust` |
| `ios11pinning` | SSL Pinning Bypass | `nw_tls_create_peer_trust` |
| `ios12pinning` | SSL Pinning Bypass | `SSL_CTX_set_custom_verify` (libboringssl) |
| `ios13pinning` | SSL Pinning Bypass | `SSL_set_custom_verify` (libboringssl) |
| `iosbypasstouchid` | Biometric Bypass | `LAContext -evaluatePolicy:localizedReason:reply:` |
| `iosjailbreak` | Jailbreak Detection Bypass | `open`, `stat`, `stat64`, `getenv`, `_dyld_get_image_name`, `fork`, `UIApplication`, `NSFileManager` |
| `iosdumpkeychain` | Data Inspection | `SecItemCopyMatching` (Security framework) |
| `iosdataprotectionkeys` | Data Inspection | `NSFileManager` / `NSFileProtectionKey` |
| `iosdumpcurrentencryptedapp` | Binary Decryption | Mach-O `LC_ENCRYPTION_INFO` / `LC_ENCRYPTION_INFO_64` |
| `dumpcryptostuffios` | Crypto Tracing | `CCCrypt`, `CCCryptorCreate`, `CCCryptorUpdate`, `CCCryptorFinal`, `CC_SHA1_*` (libSystem.B.dylib) |
| `demangle` | Symbol Utilities | `swift_demangle` (libswiftCore.dylib) |

---

## SSL Pinning Bypass

Four functions target different iOS versions and TLS stack implementations.

**Export map diagram:**

```mermaid
flowchart TD
    ios10pinning["ios10pinning()"]
    ios11pinning["ios11pinning()"]
    ios12pinning["ios12pinning()"]
    ios13pinning["ios13pinning()"]

    ios10pinning --> A["Interceptor.replace(tls_helper_create_peer_trust)\nreturns errSecSuccess(0)"]
    ios11pinning --> B["Interceptor.replace(nw_tls_create_peer_trust)\nreturns errSecSuccess(0)"]
    ios12pinning --> C1["Interceptor.replace(SSL_CTX_set_custom_verify)\ninjects ssl_verify_result_t callback"]
    ios12pinning --> C2["Interceptor.replace(SSL_get_psk_identity)\nreturns notarealPSKidentity"]
    ios13pinning --> D0["Process.getModuleByName(libboringssl.dylib).ensureInitialized()"]
    ios13pinning --> D1["Interceptor.replace(SSL_set_custom_verify)\ninjects ssl_verify_result_t callback"]
    ios13pinning --> D2["Interceptor.replace(SSL_get_psk_identity)\nreturns notarealPSKidentity"]
```

Sources: [res/iosDefaultHooks.js:64-194]()

### `ios10pinning`

[res/iosDefaultHooks.js:64-78]()

Targets `tls_helper_create_peer_trust`, resolved via `Module.findGlobalExportByName`. Uses `Interceptor.replace` with a `NativeCallback` that unconditionally returns `errSecSuccess` (0). Applicable to iOS 10-era apps that rely on the system TLS helper.

### `ios11pinning`

[res/iosDefaultHooks.js:80-95]()

Same mechanism as `ios10pinning` but resolves `nw_tls_create_peer_trust` instead, targeting the Network framework introduced in iOS 11.

### `ios12pinning`

[res/iosDefaultHooks.js:97-142]()

Targets `libboringssl.dylib`, which backs apps using the Chromium/BoringSSL TLS stack (common in apps using gRPC or Cronet). Two replacements are installed:

1. `SSL_CTX_set_custom_verify` — The replacement calls through to the real function but substitutes the app-supplied verification callback with `ssl_verify_result_t`, a `NativeCallback` that always returns `SSL_VERIFY_NONE` (0).
2. `SSL_get_psk_identity` — Returns a hardcoded string `"notarealPSKidentity"` to prevent PSK-based authentication from blocking the handshake.

### `ios13pinning`

[res/iosDefaultHooks.js:144-194]()

Identical in logic to `ios12pinning` but replaces `SSL_set_custom_verify` (the per-connection variant) rather than `SSL_CTX_set_custom_verify` (the per-context variant). Includes a guard that calls `ensureInitialized("libboringssl.dylib")` first, with a fallback to `Module.load("libboringssl.dylib")` if the module is not yet loaded.

---

## Touch ID Bypass — `iosbypasstouchid`

[res/iosDefaultHooks.js:196-211]()

Hooks `LAContext - evaluatePolicy:localizedReason:reply:` using `ObjC.classes.LAContext` and `Interceptor.attach`. In `onEnter`, the reply block's implementation is replaced. The replacement invokes the original callback with a hardcoded success value (`1`) and a `null` error, so the application proceeds as if biometric authentication succeeded.

```mermaid
sequenceDiagram
    participant App
    participant LAContext
    participant "iosbypasstouchid Hook"
    App->>LAContext: "-evaluatePolicy:localizedReason:reply:"
    "iosbypasstouchid Hook"->>"iosbypasstouchid Hook": "replaces block.implementation"
    LAContext->>"iosbypasstouchid Hook": "reply block invoked"
    "iosbypasstouchid Hook"->>App: "appCallback(1, null) — success"
```

Sources: [res/iosDefaultHooks.js:196-211]()

---

## Jailbreak Detection Bypass — `iosjailbreak`

[res/iosDefaultHooks.js:213-548]()

Installs interceptors on multiple native and Objective-C APIs that apps commonly query to detect jailbreak state. All interceptors are guarded by an `ObjC.available` check.

### Path List

A large static `paths` array containing over 100 known jailbreak indicator filesystem paths is defined at the top of the function. Paths cover indicators from tools including Cydia, Sileo, Electra, unc0ver, checkra1n, palera1n, and others.

[res/iosDefaultHooks.js:215-374]()

### Intercepted APIs

| API | Interception Point | Action |
|---|---|---|
| `open` (global export) | `onEnter` | If path is in `paths`, rewrites `args[0]` to `/QZQZ` + suffix |
| `stat` (global export) | `onEnter` | Same path rewriting as `open` |
| `stat64` (global export) | `onEnter` | Same path rewriting as `stat` |
| `getenv` (global export) | `onEnter` / `onLeave` | If key is `DYLD_INSERT_LIBRARIES`, replaces return value with `ptr(0)` |
| `_dyld_get_image_name` | `onLeave` | If image name contains `MobileSubstrate`, replaces return with `ptr(0x00)` |
| `fork` | `onLeave` | Replaces return value with `ptr(-1)` |
| `UIApplication -_canOpenURL:publicURLsOnly:` | `onEnter` / `onLeave` | If URL matches `cydia://`, replaces with `invalid://` and overrides return to `0` |
| `NSFileManager -fileExistsAtPath:` | `onEnter` / `onLeave` | If path is in `paths`, overrides return to `ptr('0x00')` |

Each interceptor logs the detected check, the path or key, a timestamp, and an accurate backtrace using `Thread.backtrace(this.context, Backtracer.ACCURATE)`.

Sources: [res/iosDefaultHooks.js:378-547]()

---

## Keychain Dump — `iosdumpkeychain`

[res/iosDefaultHooks.js:550-801]()

Queries all Keychain item classes by calling `SecItemCopyMatching` directly as a `NativeFunction`, requesting all attributes and data. Results are printed to the Frida console.

### Queried Keychain Classes

| Constant | Value |
|---|---|
| `kSecClassKey` | `keys` |
| `kSecClassIdentity` | `idnt` |
| `kSecClassCertificate` | `cert` |
| `kSecClassGenericPassword` | `genp` |
| `kSecClassInternetPassword` | `inet` |

### Query Construction

[res/iosDefaultHooks.js:725-786]()

- `SecItemCopyMatching`, `SecItemDelete`, and `SecAccessControlGetConstraints` are resolved from the `Security` framework using `Process.getModuleByName('Security').findExportByName(...)`.
- An `NSMutableDictionary` query is built with `kSecReturnAttributes`, `kSecReturnData`, `kSecReturnRef` all set to `true`, and `kSecMatchLimit` set to `kSecMatchLimitAll`.
- For each class, the query is executed and the results iterated. Each item's attributes are decoded and pushed into a result array.
- Access control constraints are decoded by `decodeAcl`, which calls `SecAccessControlGetConstraints` and interprets the constraint dictionary keys (`dacl`, `osgn`, `od`, `prp`, `cpo`, `cup`, `pkofn`, `cbio`).

Sources: [res/iosDefaultHooks.js:640-800]()

---

## Data Protection Key Enumeration — `iosdataprotectionkeys`

[res/iosDefaultHooks.js:803-876]()

Enumerates all files under the application's home directory and retrieves the `NSFileProtectionKey` attribute for each non-directory entry.

**Call flow:**

```mermaid
flowchart LR
    A["iosdataprotectionkeys()"]
    B["listHomeDirectoryContents()"]
    C["NSProcessInfo.processInfo().environment().objectForKey_(HOME)"]
    D["NSFileManager.enumeratorAtPath_(homePath)"]
    E["fileExistsAtPath_isDirectory_()"]
    F["getDataProtectionKeyForPath(path)"]
    G["NSFileManager.attributesOfItemAtPath_error_()"]
    H["NSFileProtectionKey from attributeDict"]

    A --> B
    B --> C
    B --> D
    A --> E
    E --> F
    F --> G
    G --> H
```

Results are printed as a list of `path` / `fileProtectionKey` pairs.

Sources: [res/iosDefaultHooks.js:803-876]()

---

## FairPlay Binary Decryption — `iosdumpcurrentencryptedapp`

[res/iosDefaultHooks.js:878-1200]()

Reads the in-memory (already decrypted) image of the running application, writes it to a writable cache directory, then patches the on-disk copy to zero out the `cryptid` field in the `LC_ENCRYPTION_INFO` or `LC_ENCRYPTION_INFO_64` load command.

### Key Steps

1. Enumerate loaded modules via `Process.enumerateModules()`, keeping only those whose path contains `.app` — captured in `getAllAppModules`.
2. Locate a writable output directory by probing `NSSearchPathForDirectoriesInDomains` indices starting at 1.
3. Copy the encrypted on-disk binary to the output path using `open`, `read`, `write`.
4. Parse the Mach-O header to detect 32- vs 64-bit (`MH_MAGIC`, `MH_MAGIC_64`, etc.) and locate the `LC_ENCRYPTION_INFO`/`LC_ENCRYPTION_INFO_64` load command.
5. Write the in-memory (plaintext) bytes back over the encrypted region at `crypt_off` for `crypt_size` bytes.
6. Zero out the `cryptid` field at `offset_cryptoff` so tools recognize the binary as unencrypted.

| Constant | Value |
|---|---|
| `MH_MAGIC` | `0xfeedface` |
| `MH_MAGIC_64` | `0xfeedfacf` |
| `LC_ENCRYPTION_INFO` | `0x21` |
| `LC_ENCRYPTION_INFO_64` | `0x2C` |

Sources: [res/iosDefaultHooks.js:878-1199]()

---

## CommonCrypto Tracing — `dumpcryptostuffios`

[res/iosDefaultHooks.js:1203-1461]()

Attaches to five CommonCrypto functions in `libSystem.B.dylib` and logs all inputs and outputs as Base64-encoded strings.

### Hooked Functions

| Function | What is Logged |
|---|---|
| `CCCrypt` | `CCOperation`, `CCAlgorithm`, `CCOptions`, Key (Base64), IV (Base64), Data-in (Base64), Data-out (Base64) |
| `CCCryptorCreate` | `CCOperation`, `CCAlgorithm`, `CCOptions`, Key (Base64), IV (Base64) |
| `CCCryptorUpdate` | Data-in (Base64), Data-out (Base64) |
| `CCCryptorFinal` | Data-out (Base64) |
| `CC_SHA1_Init` | Context address |
| `CC_SHA1_Update` | Context address, Data (Base64) |
| `CC_SHA1_Final` | Context address, Hash (20 bytes, Base64) |

A private `base64ArrayBuffer` helper converts raw `ArrayBuffer` values to Base64 strings for output.

[res/iosDefaultHooks.js:1409-1459]()

```mermaid
flowchart TD
    D["dumpcryptostuffios()"]
    D --> E1["Interceptor.attach CCCrypt\nonEnter: log key, IV, dataIn\nonLeave: log dataOut"]
    D --> E2["Interceptor.attach CCCryptorCreate\nonEnter: log key, IV"]
    D --> E3["Interceptor.attach CCCryptorUpdate\nonEnter: log dataIn\nonLeave: log dataOut"]
    D --> E4["Interceptor.attach CCCryptorFinal\nonLeave: log dataOut"]
    D --> E5["Interceptor.attach CC_SHA1_Init\nCC_SHA1_Update\nCC_SHA1_Final"]
```

Sources: [res/iosDefaultHooks.js:1203-1461]()

---

## Swift Symbol Demangling — `demangle`

[res/iosDefaultHooks.js:9-62]()

Takes a mangled Swift symbol name as a string argument and returns the human-readable demangled form.

**Mechanism:**

1. Checks `ObjC.available`.
2. Resolves `libswiftCore.dylib` via `Process.findModuleByName`. If absent, returns an error string.
3. Resolves `swift_demangle` from `libswiftCore.dylib` as a `NativeFunction` with signature `(pointer, size_t, pointer, pointer, int32) -> pointer`.
4. Resolves `free` from `libsystem_malloc.dylib`.
5. Allocates a UTF-8 C string from the input, calls `_swift_demangle`, reads the result string, then calls `_free` on the returned pointer.
6. Returns the demangled string, or `"Requested resource cannot be demangled"` / `"Cant' demangle. Swift native function not found."` on failure.

This function is registered in the Brida UI as a tree popup action for iOS targets; see the Graphical Analysis and Trap Table page ([2.3]()).

Sources: [res/iosDefaultHooks.js:9-62]()

---

## Module Integration

All functions are imported by `res/brida.js` and placed directly into `rpc.exports`, which is what the Python Pyro server calls via `exports_sync`. No wrapper or adapter layer is involved — the function names must be all-lowercase because Pyro lowercases all method names during dispatch.

[res/brida.js:19-32]()
[res/brida.js:54-65]()

```mermaid
flowchart LR
    BurpExtender["BurpExtender\n(Java)"]
    Pyro["BridaServicePyro\n(Python)"]
    Agent["brida.js\n(Frida Agent)"]
    iOS["iosDefaultHooks.js"]

    BurpExtender -- "Pyro RPC call" --> Pyro
    Pyro -- "exports_sync.functionName()" --> Agent
    Agent -- "require('./iosDefaultHooks.js')" --> iOS
```

Sources: [res/brida.js:19-32](), [res/brida.js:54-65]()

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [res/androidDefaultHooks.js](res/androidDefaultHooks.js)
- [res/brida.js](res/brida.js)
- [res/bridaFunctions.js](res/bridaFunctions.js)

</details>



This page documents `res/bridaFunctions.js`, the cross-platform utility layer of the Frida agent. It provides enumeration, search, tracing, and return-value modification functions that are consumed by the Brida graphical analysis UI and by custom plugins. All functions in this file are exported through `rpc.exports` in `res/brida.js` and are therefore callable via the Python Pyro server.

For platform-specific hooks (SSL pinning, jailbreak bypass, root detection, etc.) see [Android Hooks (4.1)](#4.1) and [iOS Hooks (4.2)](#4.2). For how the Python layer calls these exports, see [Python Pyro Server (3)](#3). For how the Java UI triggers these calls see [Graphical Analysis and Trap Table (2.3)](#2.3).

---

## Module Layout

**Exported surface** — all symbols listed in the `module.exports` declaration at the top of the file are re-exported by `brida.js` into `rpc.exports`.

[res/bridaFunctions.js:4-8]()

[res/brida.js:36-49]()

The diagram below shows how the exported names flow from `bridaFunctions.js` into the RPC surface.

**Diagram: Export Chain from bridaFunctions.js to rpc.exports**

```mermaid
flowchart LR
    BF["bridaFunctions.js\nmodule.exports"]
    BRIDA["brida.js\nrpc.exports"]
    PYRO["bridaServicePyro.py\nexports_sync.call"]
    JAVA["BurpExtender.java\nexecutePyroCall"]

    BF -->|"require(./bridaFunctions.js)"| BRIDA
    BRIDA -->|"Frida RPC"| PYRO
    PYRO -->|"Pyro4 RPC"| JAVA
```

Sources: [res/bridaFunctions.js:1-8](), [res/brida.js:36-49](), [res/brida.js:54-65]()

---

## Enumeration Functions

These functions enumerate classes, modules, imports, and exports from the target process. They are used to populate the tree views in Brida's graphical analysis panel.

### `getallclasses`

[res/bridaFunctions.js:10-30]()

Detects the available runtime and dispatches accordingly:

- **ObjC** — iterates `ObjC.classes` and collects all class names.
- **Java** — calls `Java.enumerateLoadedClasses` inside a `Java.perform` block.

Returns a flat `string[]` of class names.

### `getallmodules`

[res/bridaFunctions.js:32-41]()

Calls `Process.enumerateModules()` and returns a `{ name → base_address }` dictionary.

### `getmoduleimports`

[res/bridaFunctions.js:43-64]()

Accepts a module name string. Iterates all loaded modules via `Process.enumerateModules()`, stops at the matching name, then calls `item.enumerateImports()`.

Returns `{ "type: name" → address }`.

### `getmoduleexports`

[res/bridaFunctions.js:66-87]()

Same shape as `getmoduleimports` but calls `item.enumerateExports()`.

Returns `{ "type: name" → address }`.

**Summary table — enumeration functions**

| Function | Frida API Used | Return Type |
|---|---|---|
| `getallclasses` | `ObjC.classes` / `Java.enumerateLoadedClasses` | `string[]` |
| `getallmodules` | `Process.enumerateModules` | `{ name: address }` |
| `getmoduleimports(importname)` | `Module.enumerateImports` | `{ "type: name": address }` |
| `getmoduleexports(exportname)` | `Module.enumerateExports` | `{ "type: name": address }` |

Sources: [res/bridaFunctions.js:10-87]()

---

## Method and Symbol Search Functions

These functions search for methods or symbols matching a substring across the whole process.

### `getclassmethods`

[res/bridaFunctions.js:89-103]()

- **ObjC** — uses `ApiResolver("objc")` with pattern `*[classname *]`.
- **Java** — delegates to the internal helper `getJavaMethodArgumentTypes(classname)`.

Returns `{ method_name_or_signature → address }`.

### `findobjcmethods`

[res/bridaFunctions.js:130-144]()

Uses `ApiResolver("objc")`. Runs two queries — one matching the search string in the class name position, one in the method name position — and merges the results.

Patterns used:
- `*[*<searchstring>* *]`
- `*[* *<searchstring>*]`

Returns `{ method_name → address }`.

### `findjavamethods`

[res/bridaFunctions.js:105-126]()

Uses `Java.enumerateMethods` (Frida's fast class-and-method scanner). Runs two queries:
- `*<searchstring>*!*/s` — class name contains the string
- `*!*<searchstring>*/s` — method name contains the string

Results are assembled as `{ "ClassName!methodSignature" → null }` (address not available from this API).

### `findimports`

[res/bridaFunctions.js:146-160]()

Uses `ApiResolver("module")` with:
- `imports:*<searchstring>*!*` — module name contains string
- `imports:*!*<searchstring>*` — symbol name contains string

Returns `{ name → address }`.

### `findexports`

[res/bridaFunctions.js:162-176]()

Identical shape to `findimports` but with `exports:` prefix patterns.

**Summary table — search functions**

| Function | Platform | Resolver / API | Pattern Shape |
|---|---|---|---|
| `getclassmethods(classname)` | ObjC / Java | `ApiResolver("objc")` or `getJavaMethodArgumentTypes` | `*[classname *]` |
| `findobjcmethods(searchstring)` | ObjC | `ApiResolver("objc")` | class or method substring |
| `findjavamethods(searchstring)` | Java | `Java.enumerateMethods` | class or method substring |
| `findimports(searchstring)` | native | `ApiResolver("module")` | `imports:*x*!*` / `imports:*!*x*` |
| `findexports(searchstring)` | native | `ApiResolver("module")` | `exports:*x*!*` / `exports:*!*x*` |

Sources: [res/bridaFunctions.js:89-176]()

---

## `trace` — Generic Tracing

[res/bridaFunctions.js:183-227]()

`trace(pattern, type, backtrace)` is the single entry point for all method tracing. It dispatches to one of three internal functions based on the `type` argument.

**Diagram: trace() dispatch logic**

```mermaid
flowchart TD
    T["trace(pattern, type, backtrace)"]
    E["type == 'export'\nApiResolver('module')\npattern = 'exports:' + pattern"]
    O["type.startsWith('objc')\nApiResolver('objc')"]
    OC["type == 'objc_class'\npattern = '*[pattern *]'"]
    OM["type == 'objc_method'\nraw pattern"]
    J["type.startsWith('java')"]
    JC["type == 'java_class'\ngetJavaMethodArgumentTypes(pattern)"]
    JM["type == 'java_method' (default)\ntraceJavaMethod(pattern)"]
    TM["traceModule(addr, name, backtrace)"]
    TO["traceObjC(addr, name, backtrace)"]
    TJ["traceJavaMethod(method, backtrace)"]

    T --> E --> TM
    T --> O --> OC --> TO
    O --> OM --> TO
    T --> J --> JC --> TJ
    J --> JM --> TJ
```

Sources: [res/bridaFunctions.js:183-227]()

### `type` values

| `type` value | Target | Resolver |
|---|---|---|
| `"export"` | Single native export | `ApiResolver("module")` |
| `"objc_class"` | All methods on one ObjC class | `ApiResolver("objc")` |
| `"objc_method"` | A specific ObjC method pattern | `ApiResolver("objc")` |
| `"java_class"` | All methods on one Java class | `getJavaMethodArgumentTypes` |
| `"java_method"` | One specific Java method signature | `traceJavaMethod` |

### Backtrace Support

When `backtrace === "true"`:

- **ObjC / native** (`traceObjC`, `traceModule`): calls `Thread.backtrace(this.context, Backtracer.ACCURATE)` and maps each frame through `DebugSymbol.fromAddress`. [res/bridaFunctions.js:460-463](), [res/bridaFunctions.js:521-524]()
- **Java** (`traceJavaMethod`): uses `Java.use("java.lang.Thread").currentThread().getStackTrace()` inside a nested `Java.perform`. [res/bridaFunctions.js:496-506]()

---

## `changereturnvalue` — Return Value Modification

[res/bridaFunctions.js:229-239]()

`changereturnvalue(pattern, type, typeret, newret)` dispatches to a platform-specific implementation:

```
if ObjC.available  → changeReturnValueIOS
if Java.available  → changeReturnValueAndroid (inside Java.perform)
else               → changeReturnValueGeneric
```

### `typeret` values

| `typeret` | Behaviour |
|---|---|
| `"String"` | Wraps `newret` in an `NSString` (iOS), `java.lang.String` (Android), or passes raw (generic) |
| `"Ptr"` | Wraps with `ptr(newret)` |
| `"Boolean"` | Converts `"true"`/`"false"` string to integer `1`/`0` (or Java `boolean`) |
| anything else | Passes `newret` verbatim to `retval.replace()` |

**Diagram: changereturnvalue() dispatch**

```mermaid
flowchart TD
    CR["changereturnvalue(pattern, type, typeret, newret)"]
    IOS["changeReturnValueIOS\nInterceptor.attach\nObjC.classes.NSString / ptr / bool"]
    AND["changeReturnValueAndroid\nJava.use + overload.implementation\nor Interceptor.attach for exports"]
    GEN["changeReturnValueGeneric\nInterceptor.attach\nptr / bool / raw"]

    CR -->|"ObjC.available"| IOS
    CR -->|"Java.available"| AND
    CR -->|"else"| GEN
```

### Android-specific path (`changeReturnValueAndroid`)

[res/bridaFunctions.js:378-442]()

When `type === "java_method"`, it:
1. Parses the method signature with `parseJavaMethod` to extract `targetClass` and `targetMethod`.
2. Extracts argument types with `getJavaMethodArguments`.
3. Uses `hook[targetMethod].overload.apply(...)` to attach a custom implementation that calls the original and replaces its return value.

For non-Java-method types it falls back to `ApiResolver("module")` + `Interceptor.attach`.

Sources: [res/bridaFunctions.js:229-442]()

---

## `getplatform`

[res/bridaFunctions.js:241-253]()

Returns an integer indicating the current runtime:

| Return value | Meaning |
|---|---|
| `0` | Android (`Java.available`) |
| `1` | iOS (`ObjC.available`) |
| `2` | Generic / other |

This is called by the Java layer at startup to conditionally display Android-only or iOS-only menu items in the Trap Table context menu.

Sources: [res/bridaFunctions.js:241-253]()

---

## `detachall`

[res/bridaFunctions.js:178-180]()

Calls `Interceptor.detachAll()`. Removes all active `Interceptor.attach` hooks installed by `trace` or `changereturnvalue`. Does not affect Java method overrides (those have no equivalent single teardown call in Frida's Java bridge).

Sources: [res/bridaFunctions.js:178-180]()

---

## Internal Helpers

These functions are not exported but are used heavily by the exported API.

**Diagram: Internal helper relationships**

```mermaid
flowchart LR
    TJM["traceJavaMethod(pattern, backtrace)"]
    CRVA["changeReturnValueAndroid(...)"]
    GCM["getclassmethods (java path)"]
    TC["trace (java_class path)"]

    PJM["parseJavaMethod(method)\n→ 'pkg.Class.method'"]
    GJMA["getJavaMethodArguments(method)\n→ ['type1','type2',...]"]
    GJMAT["getJavaMethodArgumentTypes(classname)\n→ {signature: 0}"]

    TJM --> PJM
    TJM --> GJMA
    CRVA --> PJM
    CRVA --> GJMA
    GCM --> GJMAT
    TC --> GJMAT
    GJMAT --> PJM
```

Sources: [res/bridaFunctions.js:261-580]()

### `parseJavaMethod`

[res/bridaFunctions.js:565-569]()

- Input: `"public boolean a.b.ClassName.methodName(java.lang.String)"`
- Output: `"a.b.ClassName.methodName"`

Strips modifier keywords and argument list, leaving only the fully-qualified class+method name.

### `getJavaMethodArguments`

[res/bridaFunctions.js:573-580]()

- Input: `"public boolean a.b.ClassName.methodName(java.lang.String,int)"`
- Output: `["java.lang.String", "int"]`

Extracts the content inside parentheses and splits on commas. Returns `[]` for no-arg methods.

### `getJavaMethodArgumentTypes`

[res/bridaFunctions.js:261-300]()

Uses `Java.use(classname).class.getDeclaredMethods()` to list methods, then accesses the Frida `overloads` array on each method. For each overload, reads `cmo.argumentTypes[i].className` (bytecode form, e.g. `[B` for `byte[]`) and `cmo.returnType.className`.

Returns `{ "returnType fully.qualified.Class.method(arg1,arg2)" → 0 }`.

> **Note:** The bytecode-format argument types are required because Frida's `.overload()` call needs them in that exact form (e.g. `[B` rather than `byte[]`).

### `traceObjC`, `traceJavaMethod`, `traceModule`

[res/bridaFunctions.js:444-536]()

All three print `"*** Tracing <name>"`, attach via `Interceptor.attach` or method override, log entry/exit with arguments, optionally print a backtrace, and log the return value.

- `traceObjC` — uses `printArg` to attempt `ObjC.Object(arg)` coercion for readable output.
- `traceJavaMethod` — uses `arguments[j]` for args, `this[targetMethod].apply(this, arguments)` to call the original.
- `traceModule` — minimal; logs raw `retval` unless on ObjC where `printArg` is used.

### `uniqBy`

[res/bridaFunctions.js:553-558]()

Deduplicates an array using a key function. Used to remove duplicate matches returned by `ApiResolver.enumerateMatches`.

---

## Auxiliary Conversion Helpers in `brida.js`

The main `brida.js` file also contains four standalone helper functions that are **not** exported via `rpc.exports` but are available for use inside the agent script itself:

[res/brida.js:92-175]()

| Function | Direction |
|---|---|
| `hexToBytes(hex)` | hex string → byte array |
| `bytesToHex(bytes)` | byte array → hex string |
| `stringToHex(str)` | ASCII string → hex string |
| `hexToString(hexStr)` | hex string → ASCII string |
| `base64ArrayBuffer(arrayBuffer)` | `ArrayBuffer` → Base64 string |

These are utility functions for transforming data inside custom Frida hooks before returning values to Brida.

Sources: [res/brida.js:89-175]()

---

# Page: Demo Applications

# Demo Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Demo/Android/README.md](Demo/Android/README.md)
- [Demo/iOS/README.md](Demo/iOS/README.md)

</details>



This page describes the two bundled demo setups included in the `Demo/` directory: an Android demo and an iOS demo. Each provides a self-contained backend server, a mobile application, pre-compiled Frida JS files, and importable Brida plugin configurations. Together they illustrate the full Brida workflow in a realistic assessment scenario.

This page provides orientation and comparison. For full setup and plugin details, see the child pages:
- [Android Demo](#6.1)
- [iOS Demo](#6.2)

For background on how Brida plugins work internally, see [Custom Plugin Engine](#2.2). For the Frida agent scripts used by the demos, see [Frida Agent Scripts](#4).

---

## Overview

The two demos were developed for conference presentations and share a common structure: a mobile app that implements **TLS-level protection** and **custom encryption** on its HTTP traffic, paired with a backend that expects that encrypted traffic. Brida plugins bridge the gap, enabling tools like Intruder and Scanner to operate on plaintext while Brida transparently handles cryptographic transformations.

| Property | Android Demo | iOS Demo |
|---|---|---|
| Presented at | Hack In Paris 2021 | HITB Amsterdam 2018, Hack In Paris 2021 |
| Application ID | `com.dombroks.android_flask` | `org.hitb.BridaDemo` |
| Backend type | Flask (Python) | Spring Boot (Java) |
| Backend storage | None (stateless) | MySQL database |
| Frida JS folder | `DemoAndroidFridaJS/` | `DemoIOSFridaJS/` |
| Plugin CSV | `exportedPluginsDemoAndroid.csv` | `exportedPluginsDemoIOS.csv` |
| TLS pinning | Yes — bypassed via Brida hooks | No explicit pinning |
| Hostname validation | Yes — bypassed via Brida hooks | No |

Sources: [Demo/Android/README.md:1-10](), [Demo/iOS/README.md:1-10]()

---

## Demo Structure

**Demo directory layout:**

```
Demo/
├── Android/
│   ├── README.md
│   ├── DemoAndroidFridaJS/        ← Frida JS with mydecrypt/myencrypt exports
│   ├── exportedPluginsDemoAndroid.csv
│   └── certs/                     ← TLS certs for Flask server
└── iOS/
    ├── README.md
    ├── DemoIOSFridaJS/            ← Frida JS with iOS crypto exports
    ├── exportedPluginsDemoIOS.csv
    ├── dbBackendBridaDemo.db      ← MySQL dump for Spring Boot backend
    └── OldCompiledPlugins/        ← Pre-0.4 external Java plugin approach
```

Sources: [Demo/Android/README.md:1-58](), [Demo/iOS/README.md:1-47]()

---

## Shared Demonstration Pattern

Both demos illustrate the same core Brida capability: **intercepting encrypted HTTP traffic and giving Burp Suite tools access to the plaintext form**, without modifying the mobile application.

**Brida transparent encryption flow (both demos):**

```mermaid
sequenceDiagram
    participant "BurpTool" as "Burp Suite Tool\n(Intruder/Scanner/Repeater)"
    participant "IHttpListener" as "BridaHttpListenerPlugin\n(EncryptRequest)"
    participant "FridaAgent" as "Frida Agent\n(DemoFridaJS)"
    participant "Backend" as "Demo Backend\n(Flask / Spring Boot)"

    "BurpTool"->>"+IHttpListener": "HTTP request with plaintext body"
    "IHttpListener"->>"+FridaAgent": "callexportfunction(myencrypt, body)"
    "FridaAgent"-->"-IHttpListener": "encrypted body"
    "IHttpListener"->>"-Backend": "HTTP request with encrypted body"
    "Backend"-->>"IHttpListener": "HTTP response with encrypted body"
    "IHttpListener"->>"FridaAgent": "callexportfunction(mydecrypt, body)"
    "FridaAgent"-->>"IHttpListener": "decrypted body"
    "IHttpListener"->>"BurpTool": "HTTP response with plaintext body"
```

Sources: [Demo/Android/README.md:49-51](), [Demo/iOS/README.md:40-44]()

---

## Plugin Types Provided

Both demos supply a consistent set of plugin types, each demonstrating a different `CustomPluginType`. The table below maps them to the plugin classes described in the Custom Plugin Engine:

| Plugin Name Pattern | Plugin Type | Brida Class | Behavior |
|---|---|---|---|
| `Decrypt_context` / `Search_DecryptContext` | Context Menu | `BridaContextMenuPlugin` | Decrypt highlighted selection; replace in place or show popup |
| `Encrypt_context` / `Search_EncryptContext` | Context Menu | `BridaContextMenuPlugin` | Encrypt highlighted selection; replace or popup |
| `Decrypt_messageEditorTab` / `Search_MessageEditorTab*` | Message Editor Tab | `BridaMessageEditorPlugin` | Show decrypted body in tab; re-encrypt on edit |
| `EncryptRequest_IHttpListener` / `Search_TrasparentEncryption` | HTTP Listener | `BridaHttpListenerPlugin` | Auto-encrypt outgoing request bodies for selected tools |
| `DecryptResponse_IHttpListener` / `Search_TrasparentDecryption` | HTTP Listener | `BridaHttpListenerPlugin` | Auto-decrypt incoming response bodies for selected tools |
| `Decrypt_button` | Button | `BridaButtonPlugin` | Manual decrypt via button in Hooks and Functions tab |
| `Encrypt_button` | Button | `BridaButtonPlugin` | Manual encrypt via button in Hooks and Functions tab |

Sources: [Demo/Android/README.md:44-52](), [Demo/iOS/README.md:35-43]()

---

## Frida Export Naming Convention

Each demo's Frida JS folder exposes named exports that are called by the plugins via the Python Pyro bridge. The export names used in the Android demo (`mydecrypt`, `myencrypt`) and the iOS demo follow the naming constraint documented in [Frida Agent Scripts](#4): **all export names must be lowercase**, because Pyro4 converts all method names to lowercase before dispatch.

```mermaid
flowchart LR
    P["Plugin CSV\nexportedPluginsDemoAndroid.csv"] -->|"references export name"| E["rpc.exports entry\n(e.g. mydecrypt)"]
    E -->|"loaded from"| JS["DemoAndroidFridaJS/\nbrida.js"]
    JS -->|"injected by"| F["bridaServicePyro.py\n(callexportfunction)"]
    F -->|"called via Pyro RPC"| B["BurpExtender\n(executePyroCall)"]
```

Sources: [Demo/Android/README.md:37-41](), [Demo/iOS/README.md:27-32]()

---

## TLS and Hostname Bypass (Android Only)

The Android demo app implements both **TLS certificate pinning** and **hostname validation**. The iOS demo does not require pinning bypass steps. This makes the Android demo additionally useful for demonstrating the built-in Android SSL bypass hooks.

The bypass is enabled through the **Hooks and functions** tab in Brida, not through the imported plugin CSV. At least one of the built-in Android pinning bypass hooks must be enabled before spawning or attaching to the app. These hooks correspond to the functions documented in [Android Hooks](#4.1).

| Bypass | Where to enable | Hook source |
|---|---|---|
| TLS certificate pinning | Hooks and functions → Android | `androidDefaultHooks.js` |
| Hostname validation | Included in `DemoAndroidFridaJS/` | Demo-specific JS or Hooks tab |

Sources: [Demo/Android/README.md:7](), [Demo/Android/README.md:38-40]()

---

## Legacy Plugin Approach (iOS Only)

The `Demo/iOS/OldCompiledPlugins/` directory contains compiled Java extensions that acted as Brida plugins before version 0.4 introduced the graphical Custom Plugins engine. These required writing Java code against the Pyrolite library to call Frida functions on intercepted traffic.

From Brida 0.4 onward, the same functionality is achievable through the plugin CSV import without writing any code. The old plugins are preserved as a reference for complex scenarios where programmatic control is still needed. This approach is described in [External Integration Examples](#5).

Sources: [Demo/iOS/README.md:45-47]()

---

# Page: Android Demo

# Android Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Demo/Android/DemoAndroidBridaJS/androidDefaultHooks.js](Demo/Android/DemoAndroidBridaJS/androidDefaultHooks.js)
- [Demo/Android/DemoAndroidBridaJS/brida.js](Demo/Android/DemoAndroidBridaJS/brida.js)
- [Demo/Android/DemoAndroidBridaJS/bridaFunctions.js](Demo/Android/DemoAndroidBridaJS/bridaFunctions.js)
- [Demo/Android/DemoAndroidBridaJS/iosDefaultHooks.js](Demo/Android/DemoAndroidBridaJS/iosDefaultHooks.js)
- [Demo/Android/HIP2021_demo.apk](Demo/Android/HIP2021_demo.apk)
- [Demo/Android/README.md](Demo/Android/README.md)
- [Demo/Android/certs/9e487db2.0](Demo/Android/certs/9e487db2.0)
- [Demo/Android/exportedPluginsDemoAndroid.csv](Demo/Android/exportedPluginsDemoAndroid.csv)
- [Demo/Android/server.py](Demo/Android/server.py)

</details>



This page documents the Android demo application bundled with Brida, originally presented at **Hack In Paris 2021**. It covers the Flask backend, the Android APK, Brida configuration, the seven supplied plugins, and the custom Frida functions that power the encryption/decryption workflow.

For general information on how Brida plugins work, see the Custom Plugin Engine ([2.2](#2.2)). For the iOS equivalent of this demo, see [6.2](#6.2).

---

## Overview

The demo illustrates a realistic assessment scenario where an Android application uses:

- **TLS certificate pinning** — two bypass strategies are available as built-in Brida hooks.
- **Custom hostname validation** — bypassed by a hook embedded directly in the demo `brida.js`.
- **AES-CBC encrypted HTTP bodies** — the Brida plugins allow Burp Suite tools (Intruder, Scanner) to operate on plaintext while encryption is handled transparently by Frida.

The relevant assets are organized as follows:

| Path | Contents |
|---|---|
| `Demo/Android/server.py` | Flask backend (AES-CBC encrypt/decrypt of HTTP bodies) |
| `Demo/Android/certs/` | CA certificate and server TLS certificate/key |
| `Demo/Android/DemoAndroidBridaJS/` | Frida JS folder: `brida.js`, `androidDefaultHooks.js`, `iosDefaultHooks.js`, `bridaFunctions.js` |
| `Demo/Android/exportedPluginsDemoAndroid.csv` | Seven pre-built Brida plugin definitions |

---

## Flask Backend

The backend is a single-file Flask application at [Demo/Android/server.py:1-32]().

**Encryption scheme:**

| Parameter | Value |
|---|---|
| Algorithm | AES-CBC |
| Key | `1234567890123456` (16 bytes) |
| IV | `jvHJ1XFt0IXBrxxx` (16 bytes) |
| Encoding | Base64 URL-safe |

The single route `POST /` decrypts the incoming body, checks for the string `getSecret`, and responds with one of two AES-CBC-encrypted, Base64-encoded payloads [Demo/Android/server.py:17-29]().

### Starting the server

Install dependencies first. Note the order: `pycrypto` must be installed before `pycryptodome` to avoid runtime exceptions.

```
pip install flask
pip install pycrypto
pip install pycryptodome
```

Start with TLS using the supplied certificate:

```
export FLASK_APP=server
export FLASK_ENV=development
flask run --cert=certs/server-cert.pem --key=certs/server-key.pem -h <IP> -p <PORT>
```

The certificate chain files in `Demo/Android/certs/` are:

| File | Purpose |
|---|---|
| `ca-cert.pem` | Self-signed CA certificate (PEM) |
| `9e487db2.0` | DER form of the CA, named for Android's hash-based system trust store |
| `server-cert.pem` | Server leaf certificate |
| `server-key.pem` | Server private key |

Sources: [Demo/Android/README.md:9-25](), [Demo/Android/server.py:1-32]()

---

## Android APK

- **Application ID:** `com.dombroks.android_flask`
- The app performs TLS pinning and hostname validation against `demo.hnsecfakedomain.it`.
- The backend URL is configurable at runtime from within the app UI.

Install, run, and set the backend URL. Without bypassing pinning and hostname validation the app cannot communicate with the backend. Brida handles both bypasses (see below).

> **Optional bypass-free setup:** A manual procedure exists for installing the custom CA into the Android system trust store and adding `demo.hnsecfakedomain.it` to `/etc/hosts`. This is documented in `Demo/Android/README.md` but is **not** required when using Brida.

Sources: [Demo/Android/README.md:27-33](), [Demo/Android/README.md:54-109]()

---

## Brida Configuration

**Data flow through the demo:**

```mermaid
sequenceDiagram
    participant "Burp Suite" as burp
    participant "Brida (Java Extension)" as brida
    participant "bridaServicePyro.py" as pyro
    participant "brida.js (Frida Agent)" as agent
    participant "com.dombroks.android_flask.mioCripto" as cripto
    participant "Flask server.py" as flask

    burp->>brida: "Intercept HTTP request (encrypted body)"
    brida->>pyro: "Pyro RPC call: mydecrypt(body)"
    pyro->>agent: "exports_sync.mydecrypt(body)"
    agent->>cripto: "mioCripto.decrypt(message)"
    cripto-->>agent: "plaintext"
    agent-->>pyro: "plaintext"
    pyro-->>brida: "plaintext"
    brida-->>burp: "Display/modify plaintext"
    burp->>brida: "Send modified plaintext"
    brida->>pyro: "Pyro RPC call: myencrypt(plaintext)"
    pyro->>agent: "exports_sync.myencrypt(plaintext)"
    agent->>cripto: "mioCripto.encrypt(message)"
    cripto-->>agent: "ciphertext"
    agent-->>pyro: "ciphertext"
    pyro-->>brida: "ciphertext"
    brida-->>flask: "Forward encrypted HTTP request"
```

Sources: [Demo/Android/DemoAndroidBridaJS/brida.js:52-70]()

### Step-by-step Setup

1. **Configure Brida** — set application ID to `com.dombroks.android_flask` (see general Brida setup docs).
2. **Select the Frida JS folder** — click "Select folder" under "Frida JS files folder" and choose `DemoAndroidFridaJS`.
3. **Enable a TLS pinning bypass** — in the "Hooks and functions" → "Android" section, enable exactly **one** of:
   - `androidpinningwithca1` — installs a custom CA from `/data/local/tmp/cert-der.crt` and overrides `SSLContext.init`.
   - `androidpinningwithoutca1` — registers a permissive custom `TrustManager` without needing a CA file.
4. **Import plugins** — in the "Custom plugins" tab, click "Import plugins" and select `exportedPluginsDemoAndroid.csv`.
5. **Enable the desired plugins** using the "Enable" button in the same tab.
6. **Spawn or attach** the application.

Sources: [Demo/Android/README.md:36-41]()

---

## Hostname Validation Bypass

This bypass is embedded directly in the demo `brida.js` rather than being a separate exported function. It runs at attach/spawn time unconditionally.

The code registers a custom `org.dummyPackage.MyHostnameVerifier` class that always returns `true`, then replaces the `OkHttpClient.hostnameVerifier()` method to return an instance of it [Demo/Android/DemoAndroidBridaJS/brida.js:76-103]().

```mermaid
flowchart TD
    A["Java.perform()"] --> B["Java.registerClass\n(org.dummyPackage.MyHostnameVerifier)"]
    B --> C["verify() always returns true"]
    A --> D["okhttp3.OkHttpClient\n.hostnameVerifier.implementation"]
    D --> E["Returns MyHostnameVerifier.$new()"]
```

Sources: [Demo/Android/DemoAndroidBridaJS/brida.js:76-103]()

---

## Custom Frida Exports: `mydecrypt` and `myencrypt`

These two functions are defined in `rpc.exports` inside the demo `brida.js` [Demo/Android/DemoAndroidBridaJS/brida.js:52-70](). All seven plugins route through one or both of them.

**Important:** Pyro4 lowercases all RPC method names. Export names must therefore be entirely lowercase. Both `mydecrypt` and `myencrypt` conform to this requirement.

### `mydecrypt`

```
mydecrypt(message) → plaintext string
```

- Uses `Java.use("com.dombroks.android_flask.mioCripto")` to call the app's own static `decrypt` method.
- Input: a Base64-URL-safe ciphertext string (as transmitted in the HTTP body).
- Output: a plaintext string.

[Demo/Android/DemoAndroidBridaJS/brida.js:52-60]()

### `myencrypt`

```
myencrypt(message) → ciphertext string
```

- Uses `Java.use("com.dombroks.android_flask.mioCripto")` to call the app's own static `encrypt` method.
- Input: a plaintext string.
- Output: a Base64-URL-safe ciphertext string ready to be sent to the server.

[Demo/Android/DemoAndroidBridaJS/brida.js:62-70]()

**Relationship between custom exports and the app class:**

```mermaid
flowchart LR
    subgraph "brida.js rpc.exports"
        MD["mydecrypt(message)"]
        ME["myencrypt(message)"]
    end
    subgraph "Android App"
        MC["com.dombroks.android_flask.mioCripto"]
        DEC["mioCripto.decrypt(message)"]
        ENC["mioCripto.encrypt(message)"]
    end
    subgraph "Flask Backend"
        SV["server.py AES-CBC route"]
    end

    MD --> DEC
    ME --> ENC
    MC --> DEC
    MC --> ENC
    ME -->|"encrypted body"| SV
    SV -->|"encrypted response"| MD
```

Sources: [Demo/Android/DemoAndroidBridaJS/brida.js:52-70](), [Demo/Android/server.py:17-29]()

---

## Supplied Plugins

The `exportedPluginsDemoAndroid.csv` file [Demo/Android/exportedPluginsDemoAndroid.csv:1-8]() defines seven plugins. Each is a serialized `CustomPlugin` instance (see [2.2](#2.2)). The table below describes each plugin's type, name, and behavior.

| # | Plugin Name | Plugin Type | Frida Function(s) | Behavior |
|---|---|---|---|---|
| 1 | `Decrypt_context` | Context Menu | `mydecrypt` | Adds a right-click menu entry that decrypts the highlighted selection; replaces in-place if editable, shows a popup otherwise |
| 2 | `Encrypt_context` | Context Menu | `myencrypt` | Adds a right-click menu entry that encrypts the highlighted selection; same replacement/popup logic |
| 3 | `Decrypt_messageEditorTab` | Message Editor Tab | `mydecrypt` / `myencrypt` | Adds a "BridaDecrypted" tab showing the decrypted body; edits to the tab re-encrypt and replace the original body |
| 4 | `EncryptRequests_IHttpListener` | HTTP Listener | `myencrypt` | Transparently encrypts request bodies for Scanner and Intruder; allows sending plaintext to those tools |
| 5 | `DecryptResponses_IHttpListener` | HTTP Listener | `mydecrypt` | Transparently decrypts response bodies for Scanner and Intruder; complements plugin 4 |
| 6 | `Decrypt_button` | Button | `mydecrypt` | Adds a button to the "Hooks and functions" → "Android" panel that decrypts a supplied input on demand |
| 7 | `Encrypt_button` | Button | `myencrypt` | Adds a button to the same panel that encrypts a supplied input on demand |

Plugin type mappings to Brida classes:

| Plugin Type | Brida Class |
|---|---|
| Context Menu | `BridaContextMenuPlugin` |
| Message Editor Tab | `BridaMessageEditorPlugin` |
| HTTP Listener | `BridaHttpListenerPlugin` |
| Button | `BridaButtonPlugin` |

For details on each plugin class, see [2.2.1](#2.2.1), [2.2.2](#2.2.2), [2.2.3](#2.2.3), and [2.2.4](#2.2.4).

Sources: [Demo/Android/README.md:44-52](), [Demo/Android/exportedPluginsDemoAndroid.csv:1-8]()

---

## Plugin Interaction Diagram

The following diagram shows how Burp Suite tools interact with the demo plugins and the Frida agent during a Scanner/Intruder assessment workflow.

```mermaid
flowchart TD
    subgraph "Burp Suite Tools"
        INT["Intruder / Scanner"]
        REP["Repeater / Proxy"]
    end

    subgraph "Brida Custom Plugins"
        P4["EncryptRequests_IHttpListener\n(BridaHttpListenerPlugin)"]
        P5["DecryptResponses_IHttpListener\n(BridaHttpListenerPlugin)"]
        P3["Decrypt_messageEditorTab\n(BridaMessageEditorPlugin)"]
        P1["Decrypt_context\n(BridaContextMenuPlugin)"]
        P2["Encrypt_context\n(BridaContextMenuPlugin)"]
    end

    subgraph "Frida Agent (brida.js rpc.exports)"
        ME["myencrypt"]
        MD["mydecrypt"]
    end

    subgraph "Android App"
        MC["com.dombroks.android_flask.mioCripto"]
    end

    INT -->|"plaintext request body"| P4
    P4 -->|"calls"| ME
    ME -->|"Java.use mioCripto.encrypt"| MC
    MC -->|"ciphertext"| ME
    ME -->|"encrypted body"| INT

    INT -->|"encrypted response body"| P5
    P5 -->|"calls"| MD
    MD -->|"Java.use mioCripto.decrypt"| MC
    MC -->|"plaintext"| MD
    MD -->|"decrypted body visible in tool"| INT

    REP -->|"request/response"| P3
    P3 -->|"calls on setMessage"| MD
    REP -->|"highlighted text"| P1
    P1 -->|"calls"| MD
    REP -->|"highlighted text"| P2
    P2 -->|"calls"| ME
```

Sources: [Demo/Android/README.md:44-52](), [Demo/Android/DemoAndroidBridaJS/brida.js:39-70]()

---

## Frida JS Folder Structure

The `DemoAndroidFridaJS` folder contains local copies of all Brida agent JS modules. This allows the demo to be self-contained.

```mermaid
flowchart TD
    BR["brida.js\n(entry point, rpc.exports)"]
    AND["androidDefaultHooks.js\n(androidpinningwithca1, androidpinningwithoutca1,\nandroidrooting1, androidfingerprintbypass1, ...)"]
    IOS["iosDefaultHooks.js\n(ios10pinning, ios11pinning, ios12pinning,\nios13pinning, iosbypasstouchid, ...)"]
    FN["bridaFunctions.js\n(getallclasses, getallmodules, trace,\nchangereturnvalue, getplatform, ...)"]
    CUSTOM["Custom exports in brida.js\n(mydecrypt, myencrypt)"]
    HOOK["Inline hook in brida.js\n(OkHttpClient.hostnameVerifier bypass)"]

    BR --> AND
    BR --> IOS
    BR --> FN
    BR --> CUSTOM
    BR --> HOOK
```

Sources: [Demo/Android/DemoAndroidBridaJS/brida.js:1-35]()

---

# Page: iOS Demo

# iOS Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Demo/iOS/DemoIOSBridaJS/brida.js](Demo/iOS/DemoIOSBridaJS/brida.js)
- [Demo/iOS/OldCompiledPlugins/Sources/BridaDemoSearchPlugin/src/main/java/burp/BurpExtender.java](Demo/iOS/OldCompiledPlugins/Sources/BridaDemoSearchPlugin/src/main/java/burp/BurpExtender.java)
- [Demo/iOS/README.md](Demo/iOS/README.md)
- [Demo/iOS/exportedPluginsDemoIOS.csv](Demo/iOS/exportedPluginsDemoIOS.csv)

</details>



This page walks through the iOS demonstration setup included in `Demo/iOS/`, which was used at Hack In The Box 2018 Amsterdam and Hack In Paris 2021. It covers infrastructure setup, iOS app configuration, Brida plugin configuration, the custom Frida export functions, and the legacy `OldCompiledPlugins` approach. For a parallel walkthrough of the Android demo, see [Android Demo](#6.1). For background on the Brida plugin system and plugin types, see [Custom Plugin Engine](#2.2).

---

## System Components

The iOS demo involves four cooperating components:

| Component | Role |
|---|---|
| MySQL / MariaDB | Persists user and search data for the backend |
| Spring Boot JAR (`BridaTestAppBackend-0.0.1-SNAPSHOT.jar`) | HTTP backend that the iOS app communicates with |
| iOS Demo App (`org.hitb.BridaDemo`) | Client that encrypts request bodies and decrypts response bodies |
| Brida + Frida agent (`DemoIOSFridaJS/brida.js`) | Intercepts traffic and provides `encrypt`/`decrypt` via Frida RPC |

**Component interaction diagram**

```mermaid
flowchart TD
    IOS["iOS App\n(org.hitb.BridaDemo)"] -->|"HTTPS (encrypted body)"| BURP["Burp Suite\n+ Brida Extension"]
    BURP -->|"Pyro RPC callexportfunction"| PYRO["bridaServicePyro.py\n(Pyro4 daemon)"]
    PYRO -->|"exports_sync.encrypt / decrypt"| FRIDA["Frida Agent\n(DemoIOSFridaJS/brida.js)"]
    FRIDA -->|"ObjC.classes.Encryption"| IOSPROC["iOS Process\n(app binary)"]
    BURP -->|"forwarded request"| BACKEND["Spring Boot Backend\n(:8081)"]
    BACKEND --> MYSQL["MySQL / MariaDB\n(dbBackendBridaDemo.db)"]
```

Sources: [Demo/iOS/README.md:1-10](), [Demo/iOS/DemoIOSBridaJS/brida.js:52-84]()

---

## Infrastructure Setup

### 1. Database

Import the bundled schema and seed data into MySQL (tested with root and empty password):

```
mysql -u root -p < dbBackendBridaDemo.db
```

> **Warning:** The backend connects as `root` with an empty password. Run this only on a firewalled machine or VM.

### 2. Spring Boot Backend

Start the backend JAR on port 8081. Java 8 is required; newer JVM versions may not work:

```
java -jar BridaTestAppBackend-0.0.1-SNAPSHOT.jar --server.port=8081
```

### 3. iOS App

Install one of the two provided IPA variants on the device. On a non-jailbroken device the app must be resigned before installation. After launch, open the **Settings** tab within the app, enter the server IP and port (`8081`), and tap **Save settings**.

Sources: [Demo/iOS/README.md:11-26]()

---

## Brida Configuration

Once the app and backend are running, configure Brida:

| Setting | Value |
|---|---|
| Application ID | `org.hitb.BridaDemo` |
| Frida JS files folder | `DemoIOSFridaJS/` (select via **Select folder** button) |
| Plugin import file | `exportedPluginsDemoIOS.csv` (import via **Import plugins** in **Custom plugins** tab) |

After import, enable individual plugins using the **Enable** button in the **Custom plugins** tab, then **Spawn** or **Attach** the application.

Sources: [Demo/iOS/README.md:27-32]()

---

## Custom Frida Export Functions

The file [Demo/iOS/DemoIOSBridaJS/brida.js:52-84]() adds three demo-specific exports to `rpc.exports` on top of the standard Brida hooks.

**Frida RPC export mapping**

```mermaid
flowchart LR
    subgraph "rpc.exports (brida.js)"
        E["encrypt(content)"]
        D["decrypt(content)"]
        EP["encryptpassword(password)"]
    end
    subgraph "ObjC Runtime"
        EC["ObjC.classes.Encryption\n.encryptRequest_()"]
        DC["ObjC.classes.Encryption\n.decryptResponse_()"]
        LC["ObjC.classes.LoginUtil\n.encryptPassword_()"]
    end
    E -->|"encodeURIComponent(result)"| EC
    D -->|"decodeURIComponent(content)"| DC
    EP -->|"encodeURIComponent(result)"| LC
```

| Export name | ObjC class invoked | Input transform | Output transform |
|---|---|---|---|
| `encrypt` | `Encryption.encryptRequest_()` | raw string | `encodeURIComponent()` |
| `decrypt` | `Encryption.decryptResponse_()` | `decodeURIComponent()` | raw string |
| `encryptpassword` | `LoginUtil.encryptPassword_()` | raw string | `encodeURIComponent()` |

- `encrypt` and `decrypt` are used by the **Search** tab plugins.
- `encryptpassword` supports the **Login** tab; no pre-built plugin is shipped for login, but one can be created following the same pattern as the Search plugins.

All three functions guard execution with `if (ObjC.available)`.

Sources: [Demo/iOS/DemoIOSBridaJS/brida.js:52-84]()

---

## Supplied Plugins

Six plugins are serialized in [Demo/iOS/exportedPluginsDemoIOS.csv:1-6](). They target the encrypted `content` body parameter used by the **Search** tab.

```mermaid
flowchart TD
    subgraph "Context Menu Plugins"
        SDC["Search_DecryptContext\n(type 2 - ContextMenu)\ncalls: decrypt"]
        SEC["Search_EncryptContext\n(type 2 - ContextMenu)\ncalls: encrypt"]
    end
    subgraph "HTTP Listener Plugins"
        STE["Search_TransparentEncryption\n(type 0 - HttpListener)\ntools: Scanner, Repeater, Intruder\ncalls: encrypt on REQUEST"]
        STD["Search_TransparentDecryption\n(type 0 - HttpListener)\ntools: Scanner, Repeater, Intruder\ncalls: decrypt on RESPONSE"]
    end
    subgraph "Message Editor Tab Plugins"
        METR["Search_MessageEditorTabRequests\n(type 1 - MessageEditorTab)\nsetMessage: decrypt\ngetMessage: encrypt"]
        METE["Search_MessageEditorTabResponses\n(type 1 - MessageEditorTab)\nsetMessage: decrypt"]
    end
```

### Plugin Descriptions

| Plugin name | Type | Frida calls | Behaviour |
|---|---|---|---|
| `Search_DecryptContext` | Context Menu | `decrypt` | Right-click a highlighted value; replaces it with its decrypted form, or shows a popup if the pane is non-editable |
| `Search_EncryptContext` | Context Menu | `encrypt` | Right-click a highlighted value; replaces it with its encrypted form, or shows a popup |
| `Search_TransparentEncryption` | HTTP Listener (request path) | `encrypt` | Transparently encrypts the `content` body parameter on outgoing requests from Scanner, Repeater, and Intruder — allows sending plaintext payloads that Brida encrypts before transmission |
| `Search_TransparentDecryption` | HTTP Listener (response path) | `decrypt` | Transparently decrypts the `content` body parameter on incoming responses from Scanner, Repeater, and Intruder — readable plaintext appears in tool output |
| `Search_MessageEditorTabRequests` | Message Editor Tab | `decrypt` (view), `encrypt` (edit) | Adds a tab to HTTP request editor showing decrypted body; edits are re-encrypted and replace the original body |
| `Search_MessageEditorTabResponses` | Message Editor Tab | `decrypt` (view) | Adds a tab to HTTP response editor showing decrypted body |

> The `Search_TransparentEncryption` and `Search_TransparentDecryption` plugins are designed to work together: send a decrypted request body to Intruder/Scanner/Repeater, let Brida handle encryption on the way out and decryption on the way in, so results remain readable.

Sources: [Demo/iOS/README.md:34-44](), [Demo/iOS/exportedPluginsDemoIOS.csv:1-6]()

---

## OldCompiledPlugins — Legacy External Plugin Approach

The `OldCompiledPlugins/` directory contains source code and compiled JARs that demonstrate how Brida plugins were written **before** the graphical Custom Plugins engine was introduced in Brida 0.4.

The key file is [Demo/iOS/OldCompiledPlugins/Sources/BridaDemoSearchPlugin/src/main/java/burp/BurpExtender.java:1-149]().

**Legacy plugin data flow**

```mermaid
sequenceDiagram
    participant BP as "BurpExtender\n(BridaDemoSearchPlugin)"
    participant PY as "PyroProxy\n(localhost:9999)"
    participant BS as "BridaServicePyro\n(bridaServicePyro.py)"
    participant FA as "rpc.exports.encrypt/decrypt\n(brida.js)"

    BP->>BP: "processHttpMessage() — tool is SCANNER, REPEATER, or INTRUDER"
    alt "Request path"
        BP->>BP: "extract content parameter value"
        BP->>PY: "pp.call(callexportfunction, encrypt, [value])"
        PY->>BS: "Pyro RPC"
        BS->>FA: "exports_sync.encrypt(value)"
        FA-->>BS: "encrypted string"
        BS-->>PY: "return"
        PY-->>BP: "ret"
        BP->>BP: "helpers.updateParameter(request, newTestParameter)"
    else "Response path"
        BP->>PY: "pp.call(callexportfunction, decrypt, [bodyString])"
        PY->>BS: "Pyro RPC"
        BS->>FA: "exports_sync.decrypt(bodyString)"
        FA-->>BS: "plaintext string"
        BS-->>PY: "return"
        PY-->>BP: "ret"
        BP->>BP: "messageInfo.setResponse(newResponse)"
    end
```

### Key differences from the modern plugin engine

| Aspect | OldCompiledPlugins approach | Modern Custom Plugin (v0.4+) |
|---|---|---|
| Creation | Manually coded Java (`BurpExtender.java`) | Graphical UI in Brida's **Custom plugins** tab |
| Deployment | Loaded as a second Burp extension JAR | Configured and stored within Brida |
| Pyro connection | Constructed manually via `PyroProxy` and `PyroURI` | Handled internally by `BridaHttpListenerPlugin` |
| Tool filtering | Coded with `toolFlag == IBurpExtenderCallbacks.TOOL_*` | Selected via checkboxes in the plugin editor |
| Portability | Compiled JAR + source code | Exported as CSV (`exportedPluginsDemoIOS.csv`) |

The external Java approach remains supported for complex scenarios requiring custom behaviour not expressible through the graphical engine. For details on the modern plugin types, see [HTTP Listener Plugin](#2.2.1), [Message Editor Tab Plugin](#2.2.2), and [Context Menu Plugin](#2.2.3).

Sources: [Demo/iOS/README.md:45-48](), [Demo/iOS/OldCompiledPlugins/Sources/BridaDemoSearchPlugin/src/main/java/burp/BurpExtender.java:37-148]()