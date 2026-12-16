<!-- source: DeepWiki mcp.deepwiki.com · repo seemoo-lab/apple-continuity-tools · page 5 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [continuity_messages/README.md](continuity_messages/README.md)
- [continuity_messages/packet_breakpoints.txt](continuity_messages/packet_breakpoints.txt)
- [keychain_access/README.md](keychain_access/README.md)
- [keychain_access/frida_scripts/hook_SecItemCopyMatching.js](keychain_access/frida_scripts/hook_SecItemCopyMatching.js)
- [process_recon/process_recon.py](process_recon/process_recon.py)

</details>



This page provides definitions of codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the Apple Continuity Reverse Engineering Toolkit. It is designed to assist onboarding engineers in understanding the underlying architecture, system dependencies, and implementation details.

Sources: [README.md:1-60]()

## Core Subsystems and Daemons

### `process_recon`
A reconnaissance tool that scans macOS unified logs to identify processes, subsystems, and log categories associated with specific Apple Continuity keywords [README.md:43] [process_recon/process_recon.py:28-51]. 
- **Code Reference**: [process_recon/process_recon.py:1-100]()

Sources: [README.md:43](), [process_recon/process_recon.py:1-100]()

### `keychain_access`
An instrumentation tool that hooks into `SecItemCopyMatching` via Frida to intercept, log, and export keychain queries and results from target processes [README.md:44] [keychain_access/README.md:1-4] [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:161-208].
- **Code Reference**: [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:1-208]()

Sources: [README.md:44](), [keychain_access/README.md:1-4](), [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:1-208]()

### `continuity_messages`
An LLDB-based debugging subsystem that attaches to `rapportd` to capture and print ingress and egress Continuity messages (such as Handoff and Universal Clipboard payloads) [README.md:45] [continuity_messages/README.md:1-4] [continuity_messages/packet_breakpoints.txt:1-18].
- **Code Reference**: [continuity_messages/packet_breakpoints.txt:1-18]()

Sources: [README.md:45](), [continuity_messages/README.md:1-4](), [continuity_messages/packet_breakpoints.txt:1-18]()

### `rapportd`
The Apple system daemon responsible for managing Continuity features, including Handoff and Universal Clipboard, utilizing end-to-end encryption keys stored in the keychain [continuity_messages/README.md:3-4] [keychain_access/README.md:23].
- **Code Reference**: [continuity_messages/packet_breakpoints.txt:1-1()](#), [keychain_access/README.md:21-30]()

Sources: [continuity_messages/README.md:3-4](), [keychain_access/README.md:21-30](), [continuity_messages/packet_breakpoints.txt:1-1]()

---

## Security Framework and Instrumentation APIs

### `SecItemCopyMatching`
A macOS Security Framework function universally utilized by system and third-party applications to query items (passwords, keys, certificates) from the keychain [keychain_access/README.md:4]. The `keychain_access` toolkit intercepts this export via Frida `Interceptor.attach` [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:161-208].
- **Code Reference**: [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:161-208]()

Sources: [keychain_access/README.md:4](), [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:161-208]()

### OPACK
Apple's internal binary serialization format used to encode complex dictionaries and objects. The instrumentation script invokes `OPACKDecodeData` from the `CoreUtils` module to parse serialized binary blobs found within keychain data attributes (`v_Data`) [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:30-49].
- **Code Reference**: [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:30-49]()

Sources: [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:30-49]()

### Unified Logging System (`log stream`)
The native macOS logging facility queried by `process_recon.py` via `subprocess.Popen` with JSON formatting and predicate filtering (`CONTAINS[c]`) [process_recon/process_recon.py:28-53].
- **Code Reference**: [process_recon/process_recon.py:28-53]()

Sources: [process_recon/process_recon.py:28-53]()

---

## Security Restrictions and Debugging Runtimes

### SIP (System Integrity Protection)
A macOS security subsystem that restricts root access to protected parts of the OS. Certain tools in this toolkit require SIP to be partially or fully disabled (e.g., via `csrutil disable` or `csrutil enable --without debugging`) to attach debuggers or monitor system daemons [README.md:19-29].
- **Code Reference**: [README.md:19-29]()

Sources: [README.md:19-29]()

### Frida
A dynamic instrumentation toolkit used in `keychain_access` to inject JavaScript (`hook_SecItemCopyMatching.js`) into target native processes [keychain_access/README.md:1-4] [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:1-209].
- **Code Reference**: [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:1-208]()

Sources: [keychain_access/README.md:1-4](), [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:1-208]()

### LLDB (Low-Level Debugger)
The debugger invoked via `continuity_messages.sh` using command-file execution (`lldb -S packet_breakpoints.txt`) to intercept `rapportd` method calls and inspect register arguments (`$arg1` through `$arg6`) [continuity_messages/README.md:8-11] [continuity_messages/packet_breakpoints.txt:1-18].
- **Code Reference**: [continuity_messages/packet_breakpoints.txt:1-18]()

Sources: [continuity_messages/README.md:8-11](), [continuity_messages/packet_breakpoints.txt:1-18]()

---

## Build System and Tooling

### Makefile Pipeline
The top-level and test makefiles orchestrate virtual environment creation (`make venv`), dependency compilation via `pip-tools`, automatic code formatting (`black`, `isort`, `prettier`), and test binary compilation [Makefile:1-36].
- **Code Reference**: [Makefile:1-35]()

Sources: [Makefile:1-35]()

---

## Architecture Mapping: Natural Language Space to Code Entity Space

To assist onboarding engineers in bridging high-level domain concepts to concrete codebase entities, the following diagrams map natural language service terms to their corresponding functions, scripts, and processes.

Diagram: Keychain Monitoring Architecture Mapping
```mermaid
graph TD
    A["KeychainMonitoringConcept"] --> B["keychain_access.py"]
    B --> C["frida_scripts/hook_SecItemCopyMatching.js"]
    C --> D["SecItemCopyMatching"]
    C --> E["decodeOPACKFromNSData"]
    C --> F["keychainItemToJson"]
    
    subgraph "Natural Language Space"
    A
    end
    
    subgraph "Code Entity Space"
    B
    C
    D
    E
    F
    end
```
Sources: [keychain_access/README.md:1-19](), [keychain_access/frida_scripts/hook_SecItemCopyMatching.js:30-208]()

Diagram: Continuity Messaging & Reconnaissance Architecture Mapping
```mermaid
graph TD
    A["LogReconnaissanceConcept"] --> B["process_recon.py"]
    B --> C["construct_predicate"]
    B --> D["gather_logs"]
    
    E["ContinuityMessagingConcept"] --> F["continuity_messages.sh"]
    F --> G["packet_breakpoints.txt"]
    G --> H["_receivedHeader:encryptedObjectData:ctx:"]
    G --> I["_sendEncryptedResponse:error:xid:requestID:"]

    subgraph "Natural Language Space"
    A
    E
    end
    
    subgraph "Code Entity Space"
    B
    C
    D
    F
    G
    H
    I
    end
```
Sources: [process_recon/process_recon.py:28-53](), [continuity_messages/README.md:8-11](), [continuity_messages/packet_breakpoints.txt:1-12]()