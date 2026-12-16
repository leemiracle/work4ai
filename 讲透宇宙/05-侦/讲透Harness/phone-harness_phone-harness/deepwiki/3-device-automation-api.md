<!-- source: DeepWiki mcp.deepwiki.com · repo phone-harness/phone-harness · page 3 Device Automation API · fetched 2026-11-13 -->

# Device Automation API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [src/phone_harness/helpers.py](src/phone_harness/helpers.py)

</details>



The Device Automation API provides a unified helper interface that AI agents and scripts call to interact with any target device, abstracting away the underlying platform differences [SKILL.md:10-20](). Whether the target is a personal iPhone running inside macOS iPhone Mirroring, an Android phone connected over ADB, or a cloud-hosted virtual device, the same high-level helper functions govern observation, input, gestures, waits, and file operations [SKILL.md:3-30]().

At the core of this architecture is a flat helper module that wraps a transport abstraction layer [src/phone_harness/helpers.py:1-20](). Rather than forcing agents to handle platform-specific protocols or coordinate conversions, `phone-harness` exposes consistent Python functions that dispatch primitive operations (`ops`) to the active backend [src/phone_harness/helpers.py:39-46]().

Title: Natural Language Space to Code Entity Space for Device Control
```mermaid
graph TD
    NLSpace["NaturalLanguage: 'Tap Settings'"] --> HelperLayer["src/phone_harness/helpers.py: tap_text()"]
    HelperLayer --> TransportLayer["src/phone_harness/transport.py: send()"]
    TransportLayer --> BackendLayer["src/phone_harness/mirror.py & android.py"]
```
Sources: [SKILL.md:3-45](), [src/phone_harness/helpers.py:39-46]()

## Architectural Overview and Transport Abstraction

The automation API decouples agent-facing helpers from device backends via `transport.connect()`, which instantiates the appropriate platform driver based on environment variables, CLI flags, or connected hardware [SKILL.md:92-96](), [src/phone_harness/helpers.py:35-36](). The backend contract defines a standard set of capabilities (`ops`) such as screen capture, text recognition, tapping, swiping, and shell command execution [SKILL.md:39-71](). If a particular device cannot support an operation, the transport raises an `Unsupported` exception, allowing agents to gracefully handle missing capabilities [src/phone_harness/helpers.py:25-44]().

Title: Transport and Backend Abstraction Architecture
```mermaid
graph TD
    API["src/phone_harness/helpers.py"] --> Connect["src/phone_harness/transport.py: connect()"]
    Connect --> AndroidBackend["src/phone_harness/android.py"]
    Connect --> MirrorBackend["src/phone_harness/mirror.py"]
    Connect --> CloudBackend["src/phone_harness/remote.py"]
    AndroidBackend --> ADB["adb"]
    MirrorBackend --> CG["CGEvents/Vision"]
    CloudBackend --> HTTPS["HTTPS /ops"]
```
Sources: [src/phone_harness/helpers.py:35-36](), [src/phone_harness/transport.py:1-50]()

## Child Pages

For detailed technical specifications and reference documentation, refer to the following child pages:

- **3.1 [helpers.py Reference](#3.1)** — Detailed catalog of helper functions covering observation, input, gestures, waits, and scroll collectors [SKILL.md:37-71]().
- **3.2 [Transport Layer and Backend Contract](#3.2)** — Technical design of `transport.connect()`, operation dispatch mechanics, the `Unsupported` capability model, and backend contract tests [src/phone_harness/helpers.py:24-56]().
- **3.3 [Screen Reading: OCR and Accessibility Trees](#3.3)** — Implementation of `ocr.py`, Vision OCR pipelines, accessibility tree parsing vs. pixel sources, confidence scoring, and coordinate mapping [SKILL.md:40]().
- **3.4 [File Transfer](#3.4)** — File push and pull flows across diverse backends managed by `transfer.py` and its corresponding test suite [SKILL.md:50]().

Sources: [SKILL.md:37-71](), [src/phone_harness/helpers.py:1-56]()

---

