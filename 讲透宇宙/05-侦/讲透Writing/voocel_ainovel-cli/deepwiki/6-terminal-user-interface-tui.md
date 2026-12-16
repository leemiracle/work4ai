<!-- source: DeepWiki mcp.deepwiki.com · repo voocel/ainovel-cli · page 6 Terminal User Interface (TUI) · fetched 2026-11-12 -->

# Terminal User Interface (TUI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- internal/entry/tui/app.go
- internal/entry/tui/model.go
- internal/entry/tui/model_update.go
- internal/entry/tui/panels.go
- internal/entry/tui/panels_activity.go
- internal/entry/tui/panels_sidebar.go
- internal/entry/tui/theme.go
- internal/host/events.go
- internal/host/observer.go
- internal/host/observer_test.go
- internal/host/observer_tools.go

</details>



The Terminal User Interface (TUI) serves as the primary interactive layer of `ainovel-cli`, built using the **Bubble Tea** framework. It implements a Model-View-Update (MVU) architecture to bridge user input to the [Host Runtime](#2.1) while providing a real-time, four-pane visualization of the creative process.

### Architecture Overview

The TUI is encapsulated in the `tui.Model` struct, which manages the application state, including the runtime connection, viewports for different panels, and input buffers. It acts as a consumer of `host.Event` and `host.UISnapshot` data provided by the [Host Runtime](#2.1).

```mermaid
graph TD
    subgraph "TUI Layer (internal/entry/tui)"
        Model["Model (tui.Model)"]
        Update["Update Loop (Update)"]
        View["View Engine (View)"]
        Panels["Panels (panels.go)"]
    end

    subgraph "Host Layer (internal/host)"
        Host["Host (host.go)"]
        Observer["Observer (observer.go)"]
        Snapshot["UISnapshot (events.go)"]
    end

    Model -- "tea.Cmd (e.g. abortRuntime)" --> Host
    Observer -- "Event / Stream" --> Model
    Host -- "tickSnapshot" --> Snapshot
    Snapshot -- "tea.Msg" --> Update
    Update -- "State Mutation" --> Model
    Model -- "Render" --> Panels
    Panels -- "tea.View" --> View
```
**Sources:** [internal/entry/tui/model.go:53-107](), [internal/entry/tui/model_update.go:20-45](), [internal/host/observer.go:108-123](), [internal/host/events.go:50-121]()

---

### Application Modes

The TUI operates in three distinct lifecycle modes, governed by the `appMode` type, which dictate the layout and available interactions:

| Mode | Identifier | Description |
|:---|:---|:---|
| **New** | `modeNew` | The "Welcome Screen." Displays features and examples while waiting for initial novel requirements. |
| **Running** | `modeRunning` | The main workbench. Active when the Host is executing agents or paused for user intervention. |
| **Done** | `modeDone` | Reached after completion. The input box shifts to a `donePlaceholder` for exports or re-opening. |

**Sources:** [internal/entry/tui/model.go:38-42](), [internal/entry/tui/model_update.go:113-132](), [internal/entry/tui/panels.go:144-247](), [internal/entry/tui/model_update.go:124-124]()

---

### The Four-Pane Layout

When in `modeRunning`, the interface is divided into four functional quadrants using **Bubble Tea Viewports**:

1.  **Events (`viewport`):** A chronological log of `Category` types like `DISPATCH`, `TOOL`, and `SYSTEM`. It uses a "调度树" (dispatch tree) visual style where sub-agent tools are indented.
2.  **Stream (`streamVP`):** Real-time streaming output. It accumulates `streamRounds` and uses a `streamDirty` flag to optimize 60fps rendering of LLM "thinking" and "drafting" phases.
3.  **State (`stateVP`):** The left sidebar. Displays `UISnapshot` data including word counts, current `Flow` (e.g., `polishing`, `writing`), and per-agent token usage/cache hit rates.
4.  **Detail (`detailVP`):** The right sidebar. Provides context-sensitive information like the `OutlineSnapshot` or character lists.

For details on pane synchronization and the adaptive grid, see **[TUI Layout and Rendering](#6.1)**.

**Sources:** [internal/entry/tui/model.go:72-75](), [internal/entry/tui/panels_sidebar.go:14-107](), [internal/entry/tui/panels_activity.go:17-26](), [internal/entry/tui/model.go:230-237]()

---

### Input and Interaction

The TUI bridges user input to the runtime through several mechanisms:

*   **Command Palette:** Activated by the `/` prefix. It supports tab-completion for commands like `/model`, `/diag`, and `/export`.
*   **Direct Steer:** In `modeRunning`, text input is treated as user intervention. The `handleEnterKey` logic sends this to the Host to influence the LLM's next `Instruction`.
*   **Input History:** Navigation of previous inputs using `KeyUp`/`KeyDown` (when not in multi-line mode).
*   **Mouse Reporting Toggle:** Toggled via `Ctrl+R`. When `mouseOff` is true, mouse reporting is disabled (`tea.DisableMouse`) to allow native terminal text selection.

For details on command implementations and bracketed paste defense, see **[TUI Input and Commands](#6.2)**.

**Sources:** [internal/entry/tui/model_update.go:134-170](), [internal/entry/tui/model_update.go:203-220](), [internal/entry/tui/model_update.go:234-251]()

---

### TUI-Host Event Mapping

The TUI does not calculate logic; it projects the Host's internal state via an `observer`.

```mermaid
graph LR
    subgraph "Host Observer Logic"
        DS["dispatchStart()"]
        TS["handleToolUpdate()"]
        SS["streamClear()"]
    end

    subgraph "TUI Model Event"
        E_DISP["Category: DISPATCH"]
        E_TOOL["Category: TOOL"]
        E_STR["streamRounds++"]
    end

    DS --> E_DISP
    TS -- "ProgressToolStart" --> E_TOOL
    SS -- "LLM Call End" --> E_STR
```
**Sources:** [internal/host/observer.go:134-152](), [internal/host/observer_tools.go:14-60](), [internal/host/observer.go:167-172]()

---

### Co-Creation Logic

A specialized sub-system handles "Co-Creation" (starting a book via dialogue). The TUI manages `cocreateState` and processes `CoCreateReply` objects, which contain `Suggestions` that users can select via number keys.

For details on the XML protocol (reply/draft/suggestions tags), see **[Co-Creation Mode](#6.3)**.

**Sources:** [internal/entry/tui/model.go:55-55](), [internal/host/events.go:189-195](), [internal/entry/tui/model_update.go:70-71]()

---

### Visual Theme

The TUI utilizes the **Lipgloss** library with `AdaptiveColor` to support both light and dark terminal backgrounds.

| Style Variable | Visual Purpose |
|:---|:---|
| `colorAccent` | Titles and `DISPATCH` events. |
| `colorAccent2` | Architect agent identification and `USER` inputs. |
| `colorTool` | Writer agent identification and `TOOL` events. |
| `bodyTextColor` | Neutral content; defaults to `NoColor` on dark backgrounds for readability. |

**Sources:** [internal/entry/tui/theme.go:22-41](), [internal/entry/tui/theme.go:72-84](), [internal/entry/tui/panels_activity.go:198-209]()

---

