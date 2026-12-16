<!-- source: DeepWiki mcp.deepwiki.com · repo user1342/Awesome-Android-Reverse-Engineering · extra page Dynamic Analysis Tools · fetched 2026-11-16 -->

# Dynamic Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/cover.png](assets/cover.png)

</details>



## Purpose and Scope

This page documents the **Dynamic Analysis Tools** sub-category of the curated list. These tools operate on a running Android system or application — attaching to processes, intercepting traffic, or probing system state at runtime. This is distinct from static analysis (examining artifacts without execution); for static analysis tools, see [2.2.1](#2.2.1). For decompilers, which produce human-readable representations from binary artifacts without executing them, see [2.2.3](#2.2.3).

The dynamic analysis tools in this list are organized into three groups as they appear in [README.md:89-107]():

- **Base tools** — general-purpose dynamic analysis utilities
- **Networking** — traffic capture, proxying, and TLS interception
- **Dynamic Instrumentation** — runtime hooking, tracing, and memory inspection

---

## Tool Taxonomy

**Diagram: Dynamic Analysis Tool Categories**

```mermaid
graph TD
    DA["Dynamic Analysis Tools\n(README.md lines 89-107)"]

    DA --> BASE["Base Tools"]
    DA --> NET["Networking"]
    DA --> INSTR["Dynamic Instrumentation"]

    BASE --> Drozer["Drozer"]
    BASE --> jtrace["jtrace"]
    BASE --> sesearch["sesearch"]
    BASE --> AutoDroid["AutoDroid"]

    NET --> BurpSuite["☆ Burp Suite"]
    NET --> Wireshark["Wireshark"]
    NET --> SSLsplit["SSLsplit"]
    NET --> MITMProxy["MITMProxy"]
    NET --> apkmitm["apk-mitm"]

    INSTR --> Frida["☆ Frida"]
    INSTR --> Xposed["Xposed Framework"]
    INSTR --> Objection["☆ Objection"]
    INSTR --> RMS["RMS Runtime Mobile Security"]
    INSTR --> FriDump["☆ FriDump"]
    INSTR --> jnitrace["jnitrace"]
    INSTR --> BinderTrace["☆ Binder Trace"]
```

Sources: [README.md:89-107]()

---

## Base Dynamic Analysis Tools

These tools provide foundational dynamic analysis capabilities that do not fall exclusively into the networking or instrumentation categories.

| Tool | License | Primary Function | Input / Target |
|------|---------|-----------------|----------------|
| `Drozer` | Open source | Android security testing framework with dynamic analysis features | Running Android device or emulator |
| `jtrace` | Freeware | System call tracer for Android, analogous to `strace` | Running Android processes |
| `sesearch` | Open source (Linux) | Command-line query tool for SELinux policies | SELinux policy files on device |
| `AutoDroid` | Open source | Mass APK gathering and automated analysis | APK files / Google Play |

Sources: [README.md:90-93]()

### Tool Notes

- **`Drozer`** ([README.md:90]()) — Maintained by WithSecure Labs. Operates via an agent installed on the device, allowing testers to interact with IPC interfaces, exported components, and content providers dynamically.
- **`jtrace`** ([README.md:91]()) — Part of the `newandroidbook.com` tool suite. Especially useful for tracing native-level system calls where standard `strace` may not integrate cleanly with Android's runtime environment.
- **`sesearch`** ([README.md:92]()) — A standard Linux tool applicable to Android security work when auditing SELinux policy enforcement on rooted devices.
- **`AutoDroid`** ([README.md:93]()) — Automates the process of gathering and running analysis on APKs at scale. Useful in workflows that feed into other dynamic or static tools.

---

## Networking

These tools intercept, inspect, and manipulate network traffic produced by Android applications.

**Diagram: Networking Tool Positioning by Role**

```mermaid
flowchart LR
    App["Android App\n(target process)"]

    App -->|"HTTPS/TLS"| SSL["SSLsplit\napk-mitm\n(TLS interception / cert patching)"]
    SSL -->|"decrypted HTTP"| Proxy["☆ Burp Suite\nMITMProxy\n(proxy / inspection)"]
    App -->|"raw packets"| Capture["Wireshark\n(packet capture)"]
    Proxy -->|"upstream"| Internet["Remote Server"]
```

Sources: [README.md:94-99]()

| Tool | Type | Key Capability |
|------|------|---------------|
| `Burp Suite` ☆ | Commercial | Full HTTP/S proxy with intercept, replay, scanner |
| `Wireshark` | Open source | Low-level packet capture and protocol dissection |
| `SSLsplit` | Open source | Transparent SSL/TLS man-in-the-middle proxy |
| `MITMProxy` | Open source | Python-based HTTP/S proxy with scripting support |
| `apk-mitm` | Open source | Patches APK to disable certificate pinning for HTTPS inspection |

Sources: [README.md:95-99]()

### Tool Notes

- **`Burp Suite`** ([README.md:95]()) — The ☆ marker in the list indicates this is considered a particularly great and up-to-date resource. Acts as an intercepting proxy; Android must be configured to route traffic through it and trust its CA certificate.
- **`apk-mitm`** ([README.md:99]()) — Automates patching of an APK's `network_security_config.xml` and manifest to allow user-installed CA certificates, removing the need to manually decompile and repackage the APK to perform HTTPS inspection.
- **`SSLsplit`** ([README.md:97]()) — Operates at the transport layer; suitable for non-HTTP protocols using TLS.
- **`MITMProxy`** ([README.md:98]()) — Supports scripting interception logic in Python, making it useful for automated traffic manipulation.

---

## Dynamic Instrumentation

These tools attach to or modify the behavior of a running Android process without requiring source code access.

**Diagram: Frida Ecosystem and Tool Relationships**

```mermaid
graph TD
    Frida["☆ Frida\n(core engine: frida-server on device,\nfrida-tools on host)"]

    Frida --> Objection["☆ Objection\n(sensepost/objection)\nBuilt on Frida;\nruntime security bypass CLI"]
    Frida --> RMS["RMS Runtime Mobile Security\n(m0bilesecurity/RMS-Runtime-Mobile-Security)\nFrida web UI"]
    Frida --> FriDump["☆ FriDump\n(Nightbringer21/fridump)\nMemory dump via Frida API"]
    Frida --> jnitrace["jnitrace\n(chame1eon/jnitrace)\nJNI API call tracer"]

    Xposed["Xposed Framework\n(runtime hook via ART)"] --> Hooking["App behavior modification\nat runtime"]

    BinderTrace["☆ Binder Trace\n(foundryzero/binder-trace)\nIndependent: intercepts\nBinder IPC messages"]
```

Sources: [README.md:100-107]()

| Tool | ☆ | Depends On | Primary Function |
|------|---|-----------|-----------------|
| `Frida` | ☆ | `frida-server` (device) | Runtime code injection and hooking via JavaScript API |
| `Xposed Framework` | — | Rooted device + ART | Module-based hooking of app and framework methods |
| `Objection` | ☆ | Frida | CLI tool for bypassing SSL pinning, root detection, and app security controls |
| `RMS Runtime Mobile Security` | — | Frida | Web-based GUI frontend for Frida scripts |
| `FriDump` | ☆ | Frida | Dumps memory regions of a running process to disk |
| `jnitrace` | — | Frida | Traces calls to JNI functions (`FindClass`, `GetMethodID`, native bridges) |
| `Binder Trace` | ☆ | Independent | Intercepts and parses Android Binder IPC messages |

Sources: [README.md:100-107]()

### Tool Notes

- **`Frida`** ([README.md:101]()) — The foundation for several other tools in this sub-category. Requires `frida-server` running on the Android device (typically root access needed) and `frida` Python package or CLI on the host.
- **`Objection`** ([README.md:103]()) — Abstracts common reverse engineering tasks into a single CLI. Common operations include bypassing SSL certificate pinning, dumping class information, and listing loaded modules.
- **`FriDump`** ([README.md:105]()) — Iterates through memory maps of a running process via Frida and writes readable segments to files. Useful for recovering decrypted data or packed code from memory.
- **`jnitrace`** ([README.md:106]()) — Specifically targets the JNI boundary, tracing calls between Dalvik/ART bytecode and native `.so` libraries. Useful when analyzing apps with significant native components.
- **`Binder Trace`** ([README.md:107]()) — Targets Android's Binder IPC mechanism. Intercepts and decodes messages between system services and applications, which is useful for understanding inter-process behavior without modifying the app itself.
- **`Xposed Framework`** ([README.md:102]()) — Hooks at the ART (Android Runtime) level by modifying method dispatch. Requires a rooted device with the Xposed framework installed.

---

## Summary: Tool Selection by Analysis Goal

**Diagram: Goal-to-Tool Mapping**

```mermaid
flowchart TD
    Goal["Analysis Goal"]

    Goal --> G1["Intercept HTTPS traffic"]
    Goal --> G2["Trace system calls"]
    Goal --> G3["Hook app methods at runtime"]
    Goal --> G4["Inspect Binder IPC"]
    Goal --> G5["Dump process memory"]
    Goal --> G6["Trace JNI calls"]
    Goal --> G7["Bypass security controls"]
    Goal --> G8["Probe Android components\n(Activities, Content Providers)"]

    G1 --> T1["Burp Suite + apk-mitm\nor MITMProxy + SSLsplit"]
    G2 --> T2["jtrace"]
    G3 --> T3["Frida or Xposed Framework"]
    G4 --> T4["Binder Trace"]
    G5 --> T5["FriDump (via Frida)"]
    G6 --> T6["jnitrace (via Frida)"]
    G7 --> T7["Objection (via Frida)"]
    G8 --> T8["Drozer"]
```

Sources: [README.md:89-107]()

---

## Relationship to Other Tool Categories

- Tools in the **Malware Analysis** category (see [2.2.4](#2.2.4)) such as `Cuckoo Droid` combine dynamic execution with automated reporting.
- **`MobSF`** (listed under Static Analysis, [2.2.1](#2.2.1)) also supports dynamic analysis, making it a cross-category tool.
- Anti-reversing countermeasures such as those listed in [2.5](#2.5) (e.g., `libhooker`, which detects Frida and Xposed) directly oppose the dynamic instrumentation tools documented here.

Sources: [README.md:73](), [README.md:89-107](), [README.md:169]()

---

