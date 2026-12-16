<!-- source: DeepWiki mcp.deepwiki.com · repo federicodotta/Brida · page 1 Overview · fetched 2026-11-16 -->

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

