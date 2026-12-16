<!-- source: DeepWiki mcp.deepwiki.com · repo Panniantong/Agent-Reach · page 2 CLI Reference · fetched 2026-11-22 -->

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent_reach/cli.py](agent_reach/cli.py)
- [agent_reach/runtime/cli.py](agent_reach/runtime/cli.py)
- [tests/test_unified_entry.py](tests/test_unified_entry.py)

</details>



The `agent-reach` command-line interface provides a single unified entry point for AI agents and human operators. All agent-facing and management commands are routed through `agent_reach/cli.py` to `agent_reach/runtime/cli.py`, which enforces a strict single-JSON-object output contract, consistent exit codes, and automated update notices.

For details on configuration storage, see [Configure Command](#2.5). For guided setup workflows, refer to the channel lifecycle and diagnostic guides.

---

## Architecture and Command Surface

The CLI bootstrap occurs in `agent_reach/cli.py`, which configures console UTF-8 support on Windows [agent_reach/cli.py:8-23](), manages loguru verbosity flags [agent_reach/cli.py:26-32](), and delegates execution to `agent_reach/runtime/cli.py` [agent_reach/cli.py:34-43]().

```mermaid
flowchart TD
    cli["agent-reach\nagent_reach/cli.py"] --> runtime["Unified Entry\nagent_reach/runtime/cli.py"]
    runtime --> agents["Agent Commands\nchannels, <channel> <action>, read"]
    runtime --> mgmt["Management Commands\nsetup, add, remove, login, browser, doctor, configure"]
    agents --> json["Single JSON Envelope\n{schema_version, ok, channel, action, items, error, meta}"]
    mgmt --> json
```
Sources: [agent_reach/cli.py:5-47](), [agent_reach/runtime/cli.py:3-114]()

---

## Output Contract, Text Modes, and Exit Codes

To ensure AI assistants never parse unpredictable prose, `agent-reach` guarantees that every command emits exactly one JSON object to `stdout` [agent_reach/runtime/cli.py:7-13](). Diagnostic logs and interactive upstream prompts (such as QR codes or login windows) are directed to `stderr` [agent_reach/runtime/cli.py:9-10]().

- **Exit Codes**: `0` indicates success (`ok: true`), while `1` indicates failure (`ok: false`) [agent_reach/runtime/cli.py:7-8](). Even when errors occur (such as `BAD_INPUT` or `NEED_SETUP`), a valid JSON envelope containing error metadata is emitted.
- **Human Modes (`--text`)**: Commands like `setup`, `doctor`, and `check` support a `--text` flag for human operators, rendering formatted capability tables and status summaries instead of raw JSON [agent_reach/runtime/cli.py:54-62]().
- **Update Notices**: When a newer release is detected, emitted JSON objects automatically include a `meta.update` dictionary containing version details and release notes [agent_reach/runtime/cli.py:12-13]().

Sources: [agent_reach/runtime/cli.py:7-114](), [tests/test_unified_entry.py:153-190]()

---

## Command Summary and Child Pages

The `agent-reach` command surface is divided into agent-facing execution commands and administrative management commands. 

| Category | Subcommands | Description | Details Link |
|----------|-------------|-------------|--------------|
| **Agent Execution** | `channels`, `<channel> <action>`, `read <url>` | Structured data retrieval and URL parsing across backends | [Agent Commands: channels, read, and actions](#2.1) |
| **Channel Lifecycle** | `setup`, `add`, `remove`, `update`, `uninstall` | Installation management, dependency closure, and version sync | [Channel Lifecycle: setup, add, remove, update, uninstall](#2.2) |
| **Auth & Browser** | `login`, `logout`, `browser` | Shared headless browser daemon, profiles, and cookie sessions | [Login, Logout, and Browser Commands](#2.3) |
| **Diagnostics** | `doctor`, `check` | Offline tool status checking and live platform probing | [Diagnostics and Monitoring](#2.4) |
| **Configuration** | `configure` | Persistent storage of API keys, tokens, and proxy settings | [Configure Command](#2.5) |

Sources: [agent_reach/runtime/cli.py:40-66]()

---

