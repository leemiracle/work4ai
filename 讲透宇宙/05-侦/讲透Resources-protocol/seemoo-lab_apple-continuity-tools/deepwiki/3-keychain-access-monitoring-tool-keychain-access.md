<!-- source: DeepWiki mcp.deepwiki.com · repo seemoo-lab/apple-continuity-tools · page 3 Keychain Access Monitoring Tool (keychain_access) · fetched 2026-11-16 -->

# Keychain Access Monitoring Tool (keychain_access)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [keychain_access/README.md](keychain_access/README.md)
- [keychain_access/keychain_access.py](keychain_access/keychain_access.py)

</details>



The `keychain_access` subsystem is designed to monitor target processes on macOS and export any accessed keychain items to a JSON file [keychain_access/README.md:1-3](). By intercepting queries made to the underlying security APIs, this tool enables reverse engineers to discover cryptographic keys, certificates, and authentication materials employed by both system daemons (such as `rapportd` handling Handoff and Universal Clipboard) and third-party applications [keychain_access/README.md:4-5, 21-23]().

```mermaid
title "Keychain Access Subsystem Architecture"
graph TD
    KeychainAccess["Keychain Access Subsystem"] --> HostScript["keychain_access.py"]
    KeychainAccess --> FridaScript["hook_SecItemCopyMatching.js"]
    KeychainAccess --> TestInfra["tests/test.sh & hackme"]
    
    HostScript -->|calls| FridaAttach["frida.attach"]
    HostScript -->|reads| ScriptFile["frida_scripts/hook_SecItemCopyMatching.js"]
    FridaScript -->|hooks| SecItem["SecItemCopyMatching"]
    TestInfra -->|queries| TargetKeychain["org.owlink.findme"]
```
Sources: [keychain_access/README.md:1-36](), [keychain_access/keychain_access.py:28-43]()

---

## 3.1. keychain_access.py — Host Script and CLI

The Python host script [`keychain_access/keychain_access.py`](../keychain_access/keychain_access.py) manages the Frida instrumentation lifecycle, providing a command-line interface via `argparse` to target processes by name or Process ID (PID) [keychain_access/README.md:10-19](), [keychain_access/keychain_access.py:21-33](). It attaches to the target process, injects the JavaScript hooking script, aggregates incoming query data via the `on_message` callback function, and serializes the captured structures into JSON upon user termination [keychain_access/keychain_access.py:10-48]().

For detailed documentation on the CLI arguments, Frida session management, message handling mechanics, and output serialization, see [keychain_access.py — Host Script and CLI](#3.1).

Sources: [keychain_access/README.md:10-19](), [keychain_access/keychain_access.py:1-53]()

---

## 3.2. Frida Instrumentation Script — hook_SecItemCopyMatching.js

The JavaScript instrumentation component interacts directly with the macOS process memory and the Objective-C runtime to intercept calls to `SecItemCopyMatching` [keychain_access/README.md:4](). It leverages Frida's `Interceptor.attach` capability to inspect arguments on entry and results on exit, parsing complex keychain attribute dictionaries (including `v_Data`, `agrp`, `pdmn`, `acct`, and `svce`), decoding OPACK data via CoreUtils, and mapping accessibility and class constants (`genp`, `inet`, `cert`, `keys`, `idnt`) into readable JSON representations.

For a deep dive into the Frida hooks, `onEnter`/`onLeave` callback logic, OPACK deserialization routines, and attribute mapping tables, see [Frida Instrumentation Script — hook_SecItemCopyMatching.js](#3.2).

Sources: [keychain_access/README.md:4]()

---

## 3.3. Keychain Access Testing Infrastructure

To ensure correctness and prevent regressions, the subsystem includes a dedicated testing suite located in the `tests` directory [keychain_access/README.md:34-36](). This infrastructure consists of an integration script (`tests/test.sh`), test binaries written in Objective-C and Swift (`hackme.m`, `hackme.swift`) that query a specific keychain label (`org.owlink.findme`), a validation helper (`test_keychain_item.py`), and a dedicated `tests/Makefile` [keychain_access/README.md:34-50]().

For details regarding test environment provisioning, binary compilation, automated extraction assertions, and cleanup procedures, see [Keychain Access Testing Infrastructure](#3.3).

Sources: [keychain_access/README.md:34-50]()

---

```mermaid
title "Keychain Access Interception and Data Flow Pipeline"
graph LR
    TargetProcess["Target Process"] -->|invokes| SecItemCopyMatching["SecItemCopyMatching"]
    SecItemCopyMatching -->|intercepted by| InterceptorAttach["Interceptor.attach"]
    InterceptorAttach -->|send message| OnMessage["on_message()"]
    OnMessage -->|appends payload| KeychainItemsList["keychainItems"]
    KeychainItemsList -->|Ctrl+D dump| JsonOutput["keychain_access.json"]
```
Sources: [keychain_access/README.md:3-4](), [keychain_access/keychain_access.py:10-48]()

---

