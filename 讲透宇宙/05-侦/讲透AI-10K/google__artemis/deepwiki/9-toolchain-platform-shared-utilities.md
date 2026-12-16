<!-- source: DeepWiki mcp.deepwiki.com · repo google/artemis · page 9 Toolchain, Platform & Shared Utilities · fetched 2026-11-19 -->

# Toolchain, Platform & Shared Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artemis/utils/file.py](artemis/utils/file.py)
- [artemis/utils/shell_utils.py](artemis/utils/shell_utils.py)
- [tests/unit/mcp/test_mcp_stdio_lifecycle.py](tests/unit/mcp/test_mcp_stdio_lifecycle.py)

</details>



This page provides an overview of the cross-cutting infrastructure within Artemis, focusing on how it handles external dependencies, abstracts operating system differences, and provides common utility functions. This infrastructure ensures that Artemis can run consistently across various environments (Windows, macOS, Linux) and efficiently manage its operational needs.

This is a PARENT page. For detailed information on specific components, please refer to the child pages:
- [Toolchain Resolution & Platform Abstraction](#9.1) — Covers `ToolchainResolver`, `ToolDescriptor`, how ADB, scrcpy, and FFmpeg are discovered at runtime, `shell_utils` process handling, and the per-OS platform modules.
- [Shared Utility Modules](#9.2) — Reference for `artemis/utils`: notes, conversations, decorators, file, time, app_launch_utils, visualization, and other helpers used across agents and runtime.

## Toolchain Resolution & Platform Abstraction

Artemis relies on external tools like ADB, scrcpy, and FFmpeg. The **Toolchain Resolution** system is responsible for locating these binaries on the host system, abstracting away OS-specific installation paths and environment variables. This works in conjunction with the **Platform Abstraction Layer (PAL)**, which provides a unified interface for interacting with the underlying operating system, handling differences in file paths, process management, and other OS-specific behaviors.

For details, see [Toolchain Resolution & Platform Abstraction](#9.1).

### Process Handling and `subprocess.DEVNULL`

A critical aspect of toolchain and platform interaction is robust process management. Artemis ensures that subprocesses, especially those interacting with external tools or running as servers, do not inadvertently inherit or block the standard input (stdin) of the parent process. This is primarily achieved by explicitly setting `stdin=subprocess.DEVNULL` when launching subprocesses. This prevents issues like stdin hijacking, where a child process might consume input intended for the parent, leading to deadlocks or unexpected behavior.

For example, the `_run_awake_adb_command` function, used by the `ScreenAwakeLease` to keep devices awake, explicitly sets `stdin=subprocess.DEVNULL` to isolate its ADB commands from the main application's input stream [tests/unit/mcp/test_mcp_stdio_lifecycle.py:160-170](). Similarly, the `run_shell_command_on_host` utility in `artemis/utils/shell_utils.py` also uses `stdin=subprocess.DEVNULL` for general shell command execution [artemis/utils/shell_utils.py:18-35](). This practice is also applied to detached processes launched by `env_utils.get_detached_process_kwargs` [tests/unit/mcp/test_mcp_stdio_lifecycle.py:187-190]().

Title: "Subprocess Input Isolation"
```mermaid
graph TD
    A["Artemis Main Process"] --> B["Subprocess.run()"]
    B -- "stdin=subprocess.DEVNULL" --> C["External Tool (e.g., ADB, scrcpy)"]
    C -- "Prevents stdin hijacking" --> D["Isolated Execution"]
```
Sources: [tests/unit/mcp/test_mcp_stdio_lifecycle.py:160-170](), [tests/unit/mcp/test_mcp_stdio_lifecycle.py:173-184](), [tests/unit/mcp/test_mcp_stdio_lifecycle.py:187-190](), [artemis/utils/shell_utils.py:18-35]()

## Shared Utility Modules

The `artemis/utils` directory contains a collection of shared helper modules and functions that are used across various parts of the Artemis codebase. These utilities provide common functionalities such as file operations, time management, logging, and other general-purpose helpers, promoting code reuse and consistency.

For details, see [Shared Utility Modules](#9.2).

### File Utilities

The `artemis/utils/file.py` module provides helpers for file-related operations. A notable utility is `strip_json_comments`, which removes single-line (`//`) and multi-line (`/* */`) comments from JSON strings [artemis/utils/file.py:21-23](). This is particularly useful for parsing configuration files that might use JSONC (JSON with Comments) format, allowing for more human-readable configuration without breaking standard JSON parsers. The `load_jsonc` function leverages this to load JSONC files directly [artemis/utils/file.py:26-27]().

Title: "JSONC Parsing Flow"
```mermaid
graph TD
    A["JSONC File Content"] --> B["strip_json_comments(text)"]
    B -- "Removes // and /* */ comments" --> C["Clean JSON String"]
    C --> D["json.loads(json_string)"]
    D -- "Parses into Python dict" --> E["Configuration Object"]
```
Sources: [artemis/utils/file.py:21-23](), [artemis/utils/file.py:26-27]()

---

