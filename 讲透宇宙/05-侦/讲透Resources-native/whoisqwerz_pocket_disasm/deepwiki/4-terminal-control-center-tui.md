<!-- source: DeepWiki mcp.deepwiki.com · repo whoisqwerz/pocket_disasm · page 4 Terminal Control Center (TUI) · fetched 2026-11-16 -->

# Terminal Control Center (TUI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pocket_disasm/ui.py](pocket_disasm/ui.py)

</details>



The Terminal Control Center (TUI) provides an interactive Textual-based dashboard and control interface for managing Pocket Disasm daemons, viewing live logs, managing session capacity, and configuring coding agent integrations. It bridges underlying system processes and user interactions through a rich terminal environment. 

For detailed information, refer to the child pages:
- [App Structure & Workflows](#4.1) — Widgets, bindings, actions, and status polling workers.
- [ASCII Art Rendering & Console Setup](#4.2) — HTML parsing, half-block art rendering, and asset management.
- [Coding Agent Integrations](#4.3) — MCP endpoint configuration for external coding assistants.

```mermaid
graph TD
    sub5["TerminalControlCenter"] --> sub6["PocketDisasmApp"]
    sub5 --> sub7["ColoredAsciiParser"]
    sub5 --> sub8["render_halfblock_art"]
    sub6 --> sub9["WidgetsAndWorkers"]
    sub7 --> sub10["parse_colored_ascii_html"]
```
Sources: [pocket_disasm/ui.py:41-84](), [pocket_disasm/ui.py:164-184]()

---

## 4.1. App Structure & Workflows

The control center application is driven by Textual widgets, keybindings, and reactive states. It executes periodic status polling workers to query daemon health, active session counts, and port configurations, while allowing users to execute lifecycle commands like starting, stopping, restarting, and reconfiguring the backend daemon.

For complete implementation details, see [App Structure & Workflows](#4.1).

Sources: [pocket_disasm/ui.py:1-30]()

---

## 4.2. ASCII Art Rendering & Console Setup

The UI module features advanced text rendering utilities to display rich IDA Pro wordmarks and graphics inside terminal constraints. HTML-formatted color art is parsed using `ColoredAsciiParser` to map inline CSS `rgb()` definitions into `rich.text.Text` spans, and downsampled via `render_halfblock_art()` for compact display.

```mermaid
graph TD
    HTMLInput["HTMLInput"] --> CapParser["ColoredAsciiParser"]
    CapParser --> TextOutput["rich.text.Text"]
    TextOutput --> CropFunc["crop_text"]
    CropFunc --> HalfBlock["render_halfblock_art"]
```
Sources: [pocket_disasm/ui.py:41-184]()

---

## 4.3. Coding Agent Integrations

Pocket Disasm automatically detects and configures coding agents such as Codex, Claude Code, Cursor, VS Code, and Windsurf. The integration subsystem writes unified MCP endpoint configurations, tracks target states in `integrations.json`, and applies port rewrites so that coding assistants can seamlessly communicate with the multiplexed MCP router.

For complete details, see [Coding Agent Integrations](#4.3).

Sources: [pocket_disasm/ui.py:27]()

---

