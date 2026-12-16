<!-- source: DeepWiki mcp.deepwiki.com · repo phone-harness/phone-harness · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SKILL.md](SKILL.md)
- [agent-workspace/agent_helpers.py](agent-workspace/agent_helpers.py)
- [phone-harness](phone-harness)
- [src/phone_harness/__init__.py](src/phone_harness/__init__.py)

</details>



`phone-harness` is a Python-based automation framework that allows coding agents (such as Claude Code or Codex) and direct scripts to control physical and cloud-hosted mobile devices [README.md:26-28](). It provides a unified helper API that abstracts away the underlying differences between platforms—enabling consistent interaction via screen observation, text finding, tapping, typing, scrolling, and shell execution [SKILL.md:10-14]().

Sources: [SKILL.md:10-14](), [README.md:26-28]()

---

## 1. Supported Device Modes

The harness supports four distinct device operating modes, selected automatically via environment settings or explicit configuration [SKILL.md:24-30]():

| Mode | Target Platform | Connection / Mechanics | Requirements |
| :--- | :--- | :--- | :--- |
| **Personal iPhone** | iOS 18+ | macOS iPhone Mirroring window | macOS 15+, paired iPhone, Accessibility + Screen Recording permissions [SKILL.md:26]() |
| **Android on the Desk** | Android | Direct `adb` transport (USB or Wi-Fi) | macOS, Linux, or Windows with `adb` and USB debugging enabled [SKILL.md:27]() |
| **Cloud iPhone** | iOS (Remote) | HTTPS REST API ops protocol | `phone-harness.com` account and signed-in session [SKILL.md:28]() |
| **Cloud Android** | Android (Remote) | `adb` over outbound TCP + Cloud session API | Cloud device session plus local `adb` client [SKILL.md:29]() |

For setup procedures, platform prerequisites, and permission diagnostics, see [Getting Started & Installation](#1.1). For settings management and agent workspace persistence, see [Configuration and Agent Workspace](#1.2).

Sources: [SKILL.md:24-30]()

---

## 2. High-Level Architecture

The system bridges natural language agent commands or CLI script executions to concrete device driver implementations. The entry point dispatches Python snippets through the core helper interfaces, which route commands to specific backend transports depending on the active device configuration.

```mermaid
graph TD
    CLI["phone-harness CLI"] -->|Invokes Python Module| Run["phone_harness.run"]
    Run -->|Imports Core API| Helpers["phone_harness.helpers"]
    Helpers -->|Evaluates Config| Config["phone_harness.config"]
    Helpers -->|Dispatches Ops| Transport["phone_harness.transport"]
    Transport --> Mirror["mirror.py (Personal iPhone Backend)"]
    Transport --> Android["android.py (Android adb Backend)"]
    Transport --> Remote["remote.py (Cloud Remote Backend)"]
```
*Figure 1: High-level architectural data flow from CLI invocation down to platform backends.*

Sources: [phone-harness:4](), [SKILL.md:10-14]()

---

## 3. Child Pages & Navigation

This parent page provides a high-level summary of `phone-harness`. Detailed technical specifications and implementation guides are organized into the following child pages:

- **[Getting Started & Installation](#1.1)** — Detailed installation instructions via `uv` or `pip`, platform prerequisites, OS-level permission guides, diagnostic ladder (`doctor`), and self-update routines.
- **[Configuration and Agent Workspace](#1.2)** — Environment variable configuration (`PHONE_HARNESS_*`), settings managed in `config.py`, configuration directories, and local agent workspace persistence (`~/.phone-harness/agent-workspace`).

Sources: [SKILL.md:34](), [README.md:70-74]()

---

