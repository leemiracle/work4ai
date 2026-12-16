<!-- source: DeepWiki mcp.deepwiki.com · repo federicodotta/Brida · page 6 Demo Applications · fetched 2026-11-16 -->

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

