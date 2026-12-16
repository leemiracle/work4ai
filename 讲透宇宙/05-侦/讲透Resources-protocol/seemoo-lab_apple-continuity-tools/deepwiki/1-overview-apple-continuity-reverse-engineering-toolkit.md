<!-- source: DeepWiki mcp.deepwiki.com · repo seemoo-lab/apple-continuity-tools · page 1 Overview — Apple Continuity Reverse Engineering Toolkit · fetched 2026-11-16 -->

# Overview — Apple Continuity Reverse Engineering Toolkit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



The Apple Continuity Reverse Engineering Toolkit is a collection of utilities designed to analyze and reverse-engineer Apple's wireless ecosystem protocols and services, including AirDrop, Wi-Fi Password Sharing, Handoff, and Offline Finding [README.md:1-3](). The toolkit assists security researchers in auditing daemon communications, tracking process behaviors, and intercepting sensitive runtime data on macOS.

Sources: [README.md:1-3]()

## Architecture and Runtime Environment

The toolkit employs a dual Python and Node.js runtime environment to handle diverse tasks ranging from log parsing and process automation to dynamic instrumentation via Frida [README.md:7-10](). Environment provisioning is orchestrated via a `Makefile` target pipeline that sets up a Python virtual environment and installs required package dependencies [README.md:9-15]().

```mermaid
graph TD
    User["User"] -->|RunCmd| MakeVenv["Makefile:make venv"]
    MakeVenv --> PyEnv["Python Virtual Environment (venv/)"]
    User -->|RunCmd| MakeInstall["Makefile:make install"]
    MakeInstall --> PyDeps["Python Dependencies (pip)"]
    MakeInstall --> NodeDeps["Node.js Dependencies (npm)"]
    PyEnv --> Runtime["Dual Python/Node Runtime"]
    PyDeps --> Runtime
    NodeDeps --> Runtime

    subgraph "Code Entity Space"
        MakeVenv
        MakeInstall
        PyEnv
        PyDeps
        NodeDeps
    end
```
*Figure 1: Runtime environment setup bridging Makefile targets to Python and Node.js dependencies.*

Sources: [README.md:7-17]()

## Core Toolkit Subsystems

The toolkit comprises three primary analysis tools, each targeting a distinct layer of the macOS operating system and Apple Continuity stack [README.md:41-46](). 

1. **`process_recon`**: Scans macOS unified system logs to identify active processes, subsystems, and categories involved in specific Apple Continuity services [README.md:41-43]().
2. **`keychain_access`**: Monitors target processes for keychain queries by injecting a Frida script (`hook_SecItemCopyMatching.js`) that hooks `SecItemCopyMatching` and extracts queried credentials [README.md:41,44]().
3. **`continuity_messages`**: Intercepts and records inter-device messages processed by the `rapportd` daemon for services like Handoff and Universal Clipboard using an LLDB debugging script (`continuity_messages.sh` with `packet_breakpoints.txt`) [README.md:41,45]().

```mermaid
graph TD
    Toolkit["Apple Continuity Toolkit"] --> PR["process_recon Tool"]
    Toolkit --> KA["keychain_access Tool"]
    Toolkit --> CM["continuity_messages Tool"]

    PR -->|Executes| PRScript["process_recon.py"]
    KA -->|Executes| KAScript["keychain_access.py"]
    KA -->|Injects| JSHook["frida_scripts/hook_SecItemCopyMatching.js"]
    CM -->|Executes| CMScript["continuity_messages.sh"]
    CM -->|Configures| LldbCfg["packet_breakpoints.txt"]

    subgraph "Code Entity Space"
        PRScript
        KAScript
        JSHook
        CMScript
        LldbCfg
    end
```
*Figure 2: Subsystem mapping from toolkit features to concrete script entrypoints and instrumentation files.*

Sources: [README.md:41-46]()

## System Integrity Protection (SIP) Requirements

Because several tools inspect privileged system daemons or use dynamic instrumentation on system processes, users must partially or fully disable macOS System Integrity Protection (SIP) [README.md:19-21](). Disabling SIP requires booting into macOS Recovery Mode (`⌘+R`) and executing configuration commands via the terminal [README.md:22-29](). 

- Full or partial SIP deactivation is required depending on the tool (e.g., debugging features for `continuity_messages`, or broader exemptions for system-level `keychain_access`) [README.md:21-29,41-46]().
- Standard unprivileged execution is sufficient only for log-scanning utilities like `process_recon` [README.md:41-43]().

Sources: [README.md:19-35](), [README.md:41-46]()

## Child Pages

For detailed instructions and internal architecture documentation, consult the following child pages:
- [Getting Started — Environment Setup and Prerequisites](#1.1) — Detailed setup guide covering virtual environment creation (`make venv`), dependency installation (`make install`), Node.js setup, and Recovery Mode SIP configurations (`csrutil`) [README.md:7-35]().
- [Build System and Development Tooling](#1.2) — Covers `Makefile` targets, pip-tools dependency management, and code formatting tools [README.md:7-15]().

Sources: [README.md:7-35]()

---

