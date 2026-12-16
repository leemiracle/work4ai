<!-- source: DeepWiki mcp.deepwiki.com · repo CapacitorSet/box-js · page 3 Emulation Layer · fetched 2026-11-16 -->

# Emulation Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [emulator/FileSystemObject.js](emulator/FileSystemObject.js)
- [emulator/WMI.js](emulator/WMI.js)
- [emulator/WScriptShell.js](emulator/WScriptShell.js)

</details>



The emulation layer (`emulator/`) provides stubbed implementations of Windows COM/ActiveX automation objects, scripting hosts, and system APIs required by malicious JScript and VBScript samples. Because malware frequently probes the host environment for security products, sandbox artifacts, or specific OS versions, `box-js` simulates a realistic Windows environment using custom JavaScript classes combined with JavaScript `Proxy` objects (`lib.proxify`) to handle arbitrary or undocumented property accesses gracefully.

For details on individual emulation domains, refer to the child pages:
- [WScript Host Emulation](#3.1)
- [File System, Streams and Fake Files](#3.2)
- [WMI and System Reconnaissance](#3.3)
- [Network and Document Objects](#3.4)
- [JScript Collections and Helpers](#3.5)

```mermaid
title "System Component Mapping to Code Entities"
graph TD
  WSH["Windows Script Host Shell"] --> WScriptShell["emulator/WScriptShell.js"]
  FSO["File System Object"] --> FileSystemObject["emulator/FileSystemObject.js"]
  WMI["Windows Management Instrumentation"] --> WMIJs["emulator/WMI.js"]
  Streams["Text & Binary Streams"] --> TextStream["emulator/TextStream.js"]

  subgraph "Natural Language Space"
    WSH
    FSO
    WMI
    Streams
  end

  subgraph "Code Entity Space"
    WScriptShell
    FileSystemObject
    WMIJs
    TextStream
  end
```
Sources: `emulator/WScriptShell.js:1-7`, `emulator/FileSystemObject.js:1-6`, `emulator/WMI.js:1-11`

---

## 3.1 WScript Host Emulation

The WScript host environment is emulated primarily through `WScriptShell`, which manages environment variables, simulated registry hives, process execution (`run`, `exec`), shortcut generation, and UI popups. It also provides wrapper objects for network identification (`WScriptNetwork`) and script control engines (`ScriptControl`).

For complete implementation details, see [WScript Host Emulation](#3.1).

Sources: `emulator/WScriptShell.js:5-124`

---

## 3.2 File System, Streams and Fake Files

File system interaction is modeled through `FileSystemObject` (`FSO`), `Folder`, `File`, and `Drive` classes. File input/output relies on `TextStream` and binary stream interfaces like `ADODBStream`, allowing samples to read, write, and manipulate local files inside the sandbox. These components interface with fake file definitions to simulate realistic filesystem trees.

For complete implementation details, see [File System, Streams and Fake Files](#3.2).

Sources: `emulator/FileSystemObject.js:6-120`

---

## 3.3 WMI and System Reconnaissance

Windows Management Instrumentation (WMI) is handled by `WMI.js`, which intercepts `GetObject("winmgmts:")` calls and parses WQL queries. It evaluates queries against mock relational tables representing system hardware, operating system parameters, and running processes loaded from static configuration assets such as `processes.json`.

For complete implementation details, see [WMI and System Reconnaissance](#3.3).

Sources: `emulator/WMI.js:1-11`

---

## 3.4 Network and Document Objects

Malware frequently leverages HTTP clients or automation applications to download payloads or interact with installed software. The emulation layer stubs `XMLHTTP` and `WinHttpRequest` components, alongside automation clients like `InternetExplorerApplication`, `ShellApplication`, and document processors.

For complete implementation details, see [Network and Document Objects](#3.4).

Sources: `emulator/WScriptShell.js:104-124`

---

## 3.5 JScript Collections and Helpers

Various native COM collections and helper utilities frequently utilized in legacy Windows scripting—such as `Dictionary`, `Enumerator`, `ArrayList`, `BinaryFormatter`, and database connection shims (`ADODBRecordSet`/`Connection`)—are implemented as native JavaScript shims to prevent runtime reference errors during sample execution.

For complete implementation details, see [JScript Collections and Helpers](#3.5).

Sources: `emulator/FileSystemObject.js:1-10`

---

```mermaid
title "ActiveX Object Invocation and Proxification Flow"
graph TD
  Init["Script calls new ActiveXObject"] --> Factory["ActiveXObject Factory Lookup"]
  Factory --> Resolve["Match CLSID or ProgID"]
  Resolve --> Proxify["lib.proxify() wraps Emulated Class"]
  Proxify --> Runtime["Emulated Methods executed e.g. WScriptShell.run()"]

  subgraph "Execution Pipeline"
    Init
    Factory
    Resolve
    Proxify
    Runtime
  end
```
Sources: `emulator/WScriptShell.js:104-107`, `emulator/FileSystemObject.js:121-138`

---

