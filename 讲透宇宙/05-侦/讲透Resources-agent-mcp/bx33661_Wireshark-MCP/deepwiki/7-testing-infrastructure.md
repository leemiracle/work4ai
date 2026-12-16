<!-- source: DeepWiki mcp.deepwiki.com · repo bx33661/Wireshark-MCP · page 7 Testing Infrastructure · fetched 2026-11-16 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [pyproject.toml](pyproject.toml)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_files.py](tests/test_files.py)
- [tests/test_installer.py](tests/test_installer.py)
- [tests/test_release_metadata.py](tests/test_release_metadata.py)

</details>



The Wireshark MCP test suite is designed to ensure the reliability of packet analysis tools and the integrity of the MCP server implementation across multiple platforms (macOS, Linux, Windows). It utilizes `pytest` with `pytest-asyncio` to handle the asynchronous nature of `tshark` command execution and MCP transport.

### Core Testing Strategy

The infrastructure relies on a **Mocking Pattern** to validate command construction without requiring a live Wireshark installation for every unit test. This is achieved through the `MockTSharkClient` [tests/conftest.py:13-83](), which inherits from the production `TSharkClient` but intercepts system calls to return predictable success envelopes.

#### Technical Stack
| Component | Implementation | Citation |
|:---|:---|:---|
| **Test Runner** | `pytest` | [pyproject.toml:40]() |
| **Async Support** | `pytest-asyncio` (auto mode) | [pyproject.toml:91-93]() |
| **Linting** | `ruff` | [pyproject.toml:58-72]() |
| **Type Checking** | `mypy` (strict mode) | [pyproject.toml:81-83]() |
| **Coverage** | `pytest-cov` (50% threshold) | [pyproject.toml:95-101]() |

### Test Infrastructure Overview
The following diagram illustrates how the testing entities relate to the production codebase.

**Testing Entity Mapping**
```mermaid
graph TD
    subgraph "Code Entity Space"
        TSC["TSharkClient (tshark/client.py)"]
        MTSC["MockTSharkClient (tests/conftest.py)"]
        TR["ToolRegistry (server.py)"]
        INST["Installer (installer.py)"]
    end

    subgraph "Test Suite Space"
        UT["Unit Tests (tests/test_*.py)"]
        IT["Integration Tests (tests/test_server.py)"]
        DOCT["Doctor Tests (tests/test_installer.py)"]
    end

    MTSC -- "Inherits & Overrides" --> TSC
    UT -- "Uses Mock" --> MTSC
    IT -- "Validates" --> TR
    DOCT -- "Verifies" --> INST
```
Sources: [tests/conftest.py:10-13](), [tests/test_installer.py:28-58](), [CONTRIBUTING.md:48-63]()

### Mocking and Command Validation

To verify that complex tools (like `wireshark_detect_beaconing` or `wireshark_editcap_trim`) generate the correct CLI flags, tests inspect the `_commands` list in `MockTSharkClient` [tests/conftest.py:39-40]().

Specialized helper methods in the mock client allow for granular assertions:
*   `fields_requested()`: Extracts all `-e` tokens to ensure correct field names are passed to tshark [tests/conftest.py:41-51]().
*   `filters_applied()`: Extracts all `-Y` display filters [tests/conftest.py:53-58]().

**Command Validation Flow**
```mermaid
sequenceDiagram
    participant T as Test Case
    participant M as MockTSharkClient
    participant A as Tool Logic

    T->>A: Call Tool (e.g., editcap_trim)
    A->>M: _run_command(["editcap", "-A", ...])
    M->>M: Record command in self._commands
    M-->>A: Return JSON Success Envelope
    A-->>T: Return Result
    T->>M: Assert "-A" in self._last_cmd
```
Sources: [tests/conftest.py:71-83](), [tests/test_files.py:33-43]()

### Test Categories

The suite is divided into several functional categories to ensure full coverage of the MCP surface:

1.  **Tool Logic Tests**: Validates the translation of tool parameters into `tshark`, `editcap`, `mergecap`, `capinfos`, and `text2pcap` commands [tests/test_files.py:7-80]().
2.  **Installer & Environment Tests**: Verifies Python environment detection, virtual environment forwarding, and MCP configuration generation for various clients [tests/test_installer.py:28-112]().
3.  **Metadata & Policy Tests**: Ensures version consistency between `pyproject.toml` and the package, and validates that `SECURITY.md` targets the correct major version [tests/test_release_metadata.py:18-29]().
4.  **Client Integration Tests**: Uses `sandboxed_client` fixtures to test path validation and security boundaries [tests/conftest.py:114-117]().

For a detailed breakdown of specific test modules, see [Unit and Integration Tests](#7.1).

### CI/CD and Quality Gates

All PRs must pass a standardized quality pipeline defined in `CONTRIBUTING.md` [CONTRIBUTING.md:24-40]():
*   **Linting**: `ruff check` ensures adherence to style rules.
*   **Formatting**: `ruff format` enforces consistent indentation and line lengths.
*   **Type Safety**: `mypy` validates strict type hints across the `wireshark_mcp` package.
*   **Coverage**: The project maintains a minimum 50% coverage requirement [pyproject.toml:99]().

For details on the automation workflows, see [CI/CD and Release Pipeline](#7.2).

Sources: [pyproject.toml:95-101](), [CONTRIBUTING.md:24-40](), [tests/test_installer.py:1-25]()

---

