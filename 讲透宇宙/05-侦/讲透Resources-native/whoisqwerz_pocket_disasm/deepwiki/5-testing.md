<!-- source: DeepWiki mcp.deepwiki.com · repo whoisqwerz/pocket_disasm · page 5 Testing · fetched 2026-11-16 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_ui.py](tests/test_ui.py)

</details>



This page provides an overview of the unit test suite layout, test drivers, and verification patterns used across `pocket_disasm`. The testing infrastructure is divided into asynchronous Textual pilot tests and asset verifications for the terminal interface, alongside core module tests covering the MCP router, supervisors, backends, transport layers, daemon lifecycle, and agent integrations.

For detailed breakdowns of specific test suites, refer to the child pages:
- [TUI & Installer Tests](#5.1) — Covers Textual `run_test` pilots, HTML-colored asset parsing, and installation script assertions.
- [Core Module Tests](#5.2) — Covers router sessions, multi-session supervisors, backend process spawning, HTTP transport, diagnostics, configuration, and agent integration writers.

---

## Test Suite Architecture

The test suite leverages Python's built-in `unittest` and `unittest.IsolatedAsyncioTestCase` frameworks. Textual applications are driven programmatically via asynchronous test pilots (`run_test`), allowing simulated user navigation, keyboard input, and state inspection without manual intervention [tests/test_ui.py:54-93]().

```mermaid
graph TD
    TestRunner["unittest Suite"] --> UiTestModule["tests/test_ui.py"]
    TestRunner --> CoreTestModules["Core Modules (Router, Supervisor, Backend, Daemon)"]
    
    UiTestModule --> UiTestClass["UiTests & TuiTests"]
    UiTestClass --> App["pocket_disasm.ui:PocketDisasmApp"]
    UiTestClass --> Pilot["textual.pilot:Pilot"]
    
    CoreTestModules --> MockStrategies["Mocking Strategies & Isolated Workers"]

    sub51["TUI & Installer Tests (#5.1)"] -.-> UiTestModule
    sub52["Core Module Tests (#5.2)"] -.-> CoreTestModules

    style TestRunner fill:#none
    style UiTestModule fill:#none
    style CoreTestModules fill:#none
```
*Figure 5.1: High-level test suite layout bridging test runner classes to application modules.*

**Sources:**
- `tests/test_ui.py:1-147`

---

## 5.1 TUI & Installer Tests

The terminal user interface (TUI) tests validate that `PocketDisasmApp` properly mounts action menus, processes keyboard commands, updates logs, handles agent integration selections, and reacts to configuration prompts [tests/test_ui.py:54-147](). Additionally, asset verification tests ensure that bundled ASCII art assets (`ida_colored.html`, `ida_compact.html`) are correctly packaged and parsed into Rich text structures [tests/test_ui.py:44-52](). 

For full details on Textual `run_test` pilots, key-press simulations, and static script assertions for installation scripts, see [TUI & Installer Tests](#5.1).

**Sources:**
- `tests/test_ui.py:44-147`

---

## 5.2 Core Module Tests

Core module tests verify the foundational components that drive background execution. These include the `UnifiedMcpRouter`, `MultiSessionSupervisor`, `BackendProcess`, JSON-RPC 2.0 HTTP transport framing, daemon state machines, configuration persistence, and agent integration file generation [tests/test_ui.py:1-147](). Mocking strategies are heavily utilized to simulate process lifetimes and subprocess IO without requiring real IDA Pro installations during continuous integration runs.

For deep technical details on mock implementations, transport protocols, and backend process tests, see [Core Module Tests](#5.2).

**Sources:**
- `tests/test_ui.py:1-147`

---

