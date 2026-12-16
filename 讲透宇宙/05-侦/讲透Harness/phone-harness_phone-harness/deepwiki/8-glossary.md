<!-- source: DeepWiki mcp.deepwiki.com · repo phone-harness/phone-harness · page 8 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [SKILL.md](SKILL.md)
- [src/phone_harness/android.py](src/phone_harness/android.py)
- [src/phone_harness/cloud.py](src/phone_harness/cloud.py)
- [tests/test_android.py](tests/test_android.py)
- [tests/test_android_screen_bounds.py](tests/test_android_screen_bounds.py)

</details>



This page provides technical definitions and implementation pointers for core domain terms, backend protocols, architectural concepts, and key exceptions used across the `phone-harness` codebase.

---

## Core Domain Terms & Code Mapping

### iPhone Mirroring
Apple's native macOS feature that mirrors a physical iPhone screen into a desktop window. In `phone-harness`, the local personal iPhone backend leverages macOS iPhone Mirroring by discovering its window and injecting low-level HID CGEvents for inputs, while capturing screen contents via accessibility/window capture.
* **Code Pointers**: Defined in `SKILL.md` [SKILL.md:80-80]() and managed via background window handling logic.
* **Sources**: [SKILL.md:75-81]()

### adb (Android Debug Bridge)
The primary command-line tool and communication protocol used by the Android backend to interact with physical or emulated Android devices over USB or Wi-Fi. It handles command execution (`shell`), screen capturing (`screencap`), accessibility dumping (`uiautomator`), and input event dispatching.
* **Code Pointers**: Binary path resolution (`_adb_bin`) and execution routines are implemented in `src/phone_harness/android.py` [src/phone_harness/android.py:59-60]() and [src/phone_harness/android.py:99-104]().
* **Sources**: [src/phone_harness/android.py:59-104]()

### uiautomator
Android's native UI testing and accessibility framework. The Android backend invokes `uiautomator dump` over adb to extract the hierarchical XML representation of on-screen elements, enabling exact-match text location without relying solely on optical character recognition (OCR).
* **Code Pointers**: Tree parsing and query extraction are handled in `src/phone_harness/android.py` [src/phone_harness/android.py:41-41]() and [src/phone_harness/android.py:107-111]().
* **Sources**: [src/phone_harness/android.py:41-111]()

### Control Link / Control URL
An HTTPS-based communication channel assigned to cloud-hosted devices (such as remote cloud iPhones) that lack a direct adb shell. The control link exposes an `/ops` protocol over HTTPS through which remote commands are dispatched.
* **Code Pointers**: Cloud session handling and link resolution logic are documented in `src/phone_harness/cloud.py` [src/phone_harness/cloud.py:1-10]() and processed in `remote.py`.
* **Sources**: [src/phone_harness/cloud.py:1-10]()

### Session State (`cloud.json` & `auth.json`)
Persistent files stored in local configuration directories (`~/.phone-harness/`) that maintain the active cloud session pin, assigned profile IDs, and OAuth credentials. `auth.json` stores access tokens and refresh tokens with restricted permissions (`0600`), while `cloud.json` tracks attached cloud sessions.
* **Code Pointers**: State and authentication storage helpers are implemented in `src/phone_harness/cloud.py` [src/phone_harness/cloud.py:11-17](), [src/phone_harness/cloud.py:94-100](), and [src/phone_harness/cloud.py:142-146]().
* **Sources**: [src/phone_harness/cloud.py:11-17](), [src/phone_harness/cloud.py:94-100](), [src/phone_harness/cloud.py:142-146]()

### Agent Workspace
A dedicated persistent directory (`~/.phone-harness/agent-workspace`) where external coding agents store custom user helpers, scripts, and state across runs.
* **Code Pointers**: Referenced in the main README and initialization instructions at `README.md` [README.md:89-90]() and `SKILL.md` [SKILL.md:5-5]().
* **Sources**: [README.md:78-90](), [SKILL.md:1-5]()

### Ops Protocol (`/ops`)
The structured HTTP operation vocabulary used by remote cloud backends. Instead of local shell commands or direct adb pipes, the harness posts JSON operation payloads to the cloud host's `/ops` route.
* **Code Pointers**: Described in `src/phone_harness/cloud.py` [src/phone_harness/cloud.py:1-10]() and implemented in `remote.py`.
* **Sources**: [src/phone_harness/cloud.py:1-10]()

### TreeUnavailable
A specific runtime exception raised by the Android backend when `uiautomator` fails to generate an accessibility tree (e.g., during high-frequency screen animation or system bus lockups), triggering a fallback to Vision OCR or pixel-based analysis.
* **Code Pointers**: Defined and tested in `tests/test_android.py` [tests/test_android.py:10-10]() and `tests/test_android.py` [tests/test_android.py:100-106]().
* **Sources**: [tests/test_android.py:1-12](), [tests/test_android.py:100-106]()

---

## Architectural Mapping Diagrams

### Diagram 1: Natural Language Concepts to Transport Code Entities
This diagram bridges high-level user terms and phone categories to their concrete backend implementation classes and routing functions within the Python codebase.

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        NL_Personal["Personal iPhone"]
        NL_DeskAndroid["Android on Desk"]
        NL_CloudiPhone["Cloud iPhone"]
        NL_CloudAndroid["Cloud Android"]
    end

    subgraph CodeSpace["Code Entity Space"]
        C_Mirror["MirrorBackend (mirror.py)"]
        C_Android["Android (android.py)"]
        C_Remote["RemoteBackend (remote.py)"]
        C_CloudStart["cloud._load_state() / cloud.py"]
    end

    NL_Personal -->|"Drives via CGEvents"| C_Mirror
    NL_DeskAndroid -->|"Drives via adb CLI"| C_Android
    NL_CloudiPhone -->|"Drives via /ops HTTPS"| C_Remote
    NL_CloudAndroid -->|"Drives via adb:host:port"| C_Android
    NL_CloudiPhone -.->|"Manages Session State"| C_CloudStart
    NL_CloudAndroid -.->|"Manages Session State"| C_CloudStart
```
*Sources:* [SKILL.md:75-81](), [src/phone_harness/cloud.py:1-10](), [src/phone_harness/android.py:1-29]()

### Diagram 2: Screen Reading & Exception Flow Code Space
This diagram maps screen-reading fallback strategies and exception handling from natural language visibility concepts down to concrete methods and exceptions in `android.py`.

```mermaid
graph TD
    subgraph NaturalLanguage["Screen Reading Concepts"]
        NL_Tree["Accessibility Tree"]
        NL_OCR["Vision OCR Fallback"]
        NL_Fail["Tree Busy / Lockup"]
    end

    subgraph CodeSpace["Code Entity Space"]
        C_Dump["Android._screen_text()"]
        C_Vision["_pixel_text()"]
        C_Exception["TreeUnavailable"]
        C_Test["tests/test_android.py"]
    end

    NL_Tree -->|"Requests XML Hierarchy"| C_Dump
    NL_Fail -->|"Raises Exception"| C_Exception
    C_Exception -->|"Triggers Fallback"| C_Vision
    C_Dump -.->|"Tested in"| C_Test
    C_Exception -.->|"Asserted in"| C_Test
```
*Sources:* [src/phone_harness/android.py:41-56](), [tests/test_android.py:87-107]()