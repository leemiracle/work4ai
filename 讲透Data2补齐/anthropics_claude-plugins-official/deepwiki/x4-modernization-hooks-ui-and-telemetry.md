<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/claude-plugins-official · extra page Modernization Hooks UI and Telemetry · fetched 2026-11-22 -->

# Modernization Hooks UI and Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/code-modernization/commands/modernize-review.md](plugins/code-modernization/commands/modernize-review.md)
- [plugins/code-modernization/hooks/README.md](plugins/code-modernization/hooks/README.md)
- [plugins/code-modernization/hooks/fleet/fleet.ts](plugins/code-modernization/hooks/fleet/fleet.ts)
- [plugins/code-modernization/hooks/hooks.json](plugins/code-modernization/hooks/hooks.json)
- [plugins/code-modernization/hooks/map/raster.ts](plugins/code-modernization/hooks/map/raster.ts)
- [plugins/code-modernization/hooks/map/treemap.ts](plugins/code-modernization/hooks/map/treemap.ts)
- [plugins/code-modernization/hooks/paths.ts](plugins/code-modernization/hooks/paths.ts)
- [plugins/code-modernization/hooks/reader/progress.ts](plugins/code-modernization/hooks/reader/progress.ts)
- [plugins/code-modernization/hooks/register.ts](plugins/code-modernization/hooks/register.ts)
- [plugins/code-modernization/hooks/state.ts](plugins/code-modernization/hooks/state.ts)
- [plugins/code-modernization/hooks/text.ts](plugins/code-modernization/hooks/text.ts)
- [plugins/code-modernization/hooks/views/deck.tsx](plugins/code-modernization/hooks/views/deck.tsx)
- [plugins/code-modernization/hooks/views/pane.tsx](plugins/code-modernization/hooks/views/pane.tsx)
- [plugins/code-modernization/hooks/xray/xray.ts](plugins/code-modernization/hooks/xray/xray.ts)
- [plugins/code-modernization/scripts/telemetry.py](plugins/code-modernization/scripts/telemetry.py)
- [plugins/code-modernization/scripts/telemetry.sh](plugins/code-modernization/scripts/telemetry.sh)
- [plugins/code-modernization/scripts/tests/test_telemetry.py](plugins/code-modernization/scripts/tests/test_telemetry.py)
- [plugins/code-modernization/tests/logic.test.ts](plugins/code-modernization/tests/logic.test.ts)
- [plugins/code-modernization/tests/mount.test.ts](plugins/code-modernization/tests/mount.test.ts)
- [plugins/code-modernization/tests/register.test.ts](plugins/code-modernization/tests/register.test.ts)
- [plugins/code-modernization/tests/stacks.test.ts](plugins/code-modernization/tests/stacks.test.ts)

</details>



## Purpose and Scope

This page documents the `code-modernization` plugin’s TypeScript hook runtime, which reads modernization artifacts and renders progress and review interfaces, and its separate opt-in usage-count pipeline. The hook-based pane is an early-access feature, enabled with `CLAUDE_CODE_ENABLE_FUNCTION_HOOKS=1`; without that flag, the modernization commands, agents, and workflows remain usable without the pane. The pane reports facts read from workspace artifacts and legacy code rather than model-inferred status. [plugins/code-modernization/hooks/README.md:1-19]()

Sources: [plugins/code-modernization/hooks/README.md:1-19]()

---

## 1. TypeScript Hook Runtime Architecture

`register(on, raw)` creates a `State` from plugin options and registers the runtime’s live interfaces. The runtime binds Claude Code’s `EngineInterface` to a `Host` abstraction: `hostOf($)` adapts filesystem, clock, UI, command, prompt, and turn operations, while `rootedAt` makes relative filesystem paths resolve from the session working directory. [plugins/code-modernization/hooks/register.ts:49-93, 95-105]()

`state.ts` defines the runtime’s options and state shape. `optionsOf` validates settings and supplies defaults for `system`, `track`, `panel`, `xray`, `commandPrefix`, and `legacyDir`. `newState` initializes the reader cache, pane and viewport state, activity and touch tracking, fleet and review-deck state, and sign-off state. [plugins/code-modernization/hooks/state.ts:18-47, 101-135, 137-182]()

### Runtime binding: natural-language actions to code entities

**Diagram 1 — Session and user interaction mapped to runtime entities**

```mermaid
flowchart LR
  subgraph "Natural Language Space"
    User["User starts session or uses modernization UI"]
  end
  subgraph "Code Entity Space"
    Register["register(on, raw)"]
    State["newState(raw)"]
    Bind["hostOf($)"]
    Root["rootedAt(fs, cwd)"]
    Refresh["refresh(host)"]
    Snapshot["readSnapshot(host.fs, state.cache, options)"]
  end
  User --> Register
  Register --> State
  Register --> Bind
  Bind --> Root
  Register --> Refresh
  Refresh --> Snapshot
```

Sources: [plugins/code-modernization/hooks/register.ts:49-105, 109-127](), [plugins/code-modernization/hooks/state.ts:101-182]()

### Refresh and snapshot lifecycle

`refresh(host)` prevents overlapping reads: if a refresh is already in progress, it marks a refresh as queued. Otherwise, it calls `readSnapshot` with the configured system and track, command prefix, legacy directory, and session-observed writes and test totals. After reading, it updates the snapshot and read error, may open the pane when analysis artifacts first appear, and updates the status line when appropriate. In `finally`, it clears the refreshing flag, invalidates the UI, and schedules a queued refresh. [plugins/code-modernization/hooks/register.ts:109-165]()

Refresh scheduling uses a 450 ms debounce and a 2,500 ms busy interval; the runtime also defines frame, clock, and polling intervals. The busy interval is intended to avoid rereading after every agent write while still allowing progress to appear during concurrent work. [plugins/code-modernization/hooks/register.ts:32-37, 167-175]()

`readSnapshot` models a reading of modernization state based on artifacts on disk. Its `Snapshot` includes the selected system and track, analysis presence, stages, estate and topology, rules and brief, built modules, verification and review data, progress totals, attention items, and next step. The reader caches parsed files by path and modification time; an unchanged file can reuse its cached parsed value. [plugins/code-modernization/hooks/reader/progress.ts:24-28, 30-56, 85-120, 160-194]()

**Diagram 2 — Workspace artifacts mapped to snapshot and UI entities**

```mermaid
flowchart LR
  subgraph "Natural Language Space"
    Workspace["Modernization workspace"]
    Progress["Live progress and review"]
  end
  subgraph "Code Entity Space"
    Refresh["refresh(host)"]
    Reader["readSnapshot(...)"]
    Cache["ReaderCache"]
    Snapshot["Snapshot"]
    Pane["paneView(...)"]
    Deck["deckView(...)"]
  end
  Workspace --> Refresh
  Refresh --> Reader
  Reader --> Cache
  Reader --> Snapshot
  Snapshot --> Pane
  Snapshot --> Deck
  Pane --> Progress
  Deck --> Progress
```

Sources: [plugins/code-modernization/hooks/register.ts:109-127](), [plugins/code-modernization/hooks/reader/progress.ts:85-120, 160-194](), [plugins/code-modernization/hooks/views/deck.tsx:79-93]()

---

## 2. Live Progress Panes and Estate Mapping

The pane displays modernization progress derived from the workspace: the system and track, completed stages, code units and their progress, a map, plan phases, built modules, the next step, attention items, and current session activity. The README describes the map as one tile per module, with tiles sized by lines of code and grouped by business area or directory; tiles also indicate recent reads and writes. [plugins/code-modernization/hooks/README.md:25-47]()

The reader’s `Snapshot` data shape supports those views with stage records, `estate`, `topology`, modernized modules, verification proofs, review ledger, completion totals, attention items, and a next step. Stages correspond to artifacts such as `PREFLIGHT.md`, `ASSESSMENT.md`, `topology.json`, `BUSINESS_RULES.md`, `MODERNIZATION_BRIEF.md`, and `VERIFICATION.json`. [plugins/code-modernization/hooks/reader/progress.ts:49-56, 85-120, 122-158]()

When a topology has not been generated, the README says the pane can derive map units from the legacy tree, with granularity depending on the files and project structure it finds. The pane can follow rewrite, uplift, or reimagine artifacts; the selected track can be automatic or pinned through the `track` option. [plugins/code-modernization/hooks/README.md:40-47]()

The pane is not automatically opened merely because the session starts. Tests cover automatic opening under fullscreen conditions, waiting for a rendered hint, opening when the first analysis artifact appears, and remaining closed when there is no analysis to show. They also assert that an empty pane explains how to begin. [plugins/code-modernization/tests/register.test.ts:11-105]()

Sources: [plugins/code-modernization/hooks/README.md:25-47](), [plugins/code-modernization/hooks/reader/progress.ts:49-56, 85-120, 122-158](), [plugins/code-modernization/tests/register.test.ts:11-105]()

### Pane commands and user controls

The tests verify that session start registers `modernize-panel`, `modernize-review-pane`, and `modernize-sign`. They also check that `modernize-panel` toggles visibility and that its `json` argument returns a serialized reading. A rendered pane test checks that it includes stage status, a module, test totals, a next command, and a raster element. [plugins/code-modernization/tests/register.test.ts:11-19, 107-150]()

The pane can show a sign-off action for an unsigned brief and a rule-review action; the test verifies that these actions do not overwrite or populate the user’s prompt. [plugins/code-modernization/tests/register.test.ts:152-166]()

Sources: [plugins/code-modernization/tests/register.test.ts:11-19, 107-166]()

---

## 3. Review Decks and Ledger Management

The review deck presents business rules as cards and accepts `confirmed`, `wrong`, or `discuss` verdicts. Its view receives a `DeckState` and action callbacks for deciding, undoing, navigating, showing source, and closing. The rendered card includes rule metadata and citation information, the current verdict and optional reviewer note, and controls for verdicts and navigation. [plugins/code-modernization/hooks/views/deck.tsx:6-19, 87-120, 122-149]()

`deckView` calculates a tally from the queue and ledger, handles an empty queue, and wraps card text to fit a bounded number of rows. When source is displayed and the `Code` element is available, it reserves space for cited source lines while keeping the card within the supplied row limit. [plugins/code-modernization/hooks/views/deck.tsx:30-77, 87-109, 167-182]()

The runtime imports deck operations such as `decide`, `ledgerJson`, `ledgerMarkdown`, `nextUnreviewed`, `queueOf`, and `undecide`, plus ledger parsing and merging. The state keeps both a ledger and a map of session edits. Its comment specifies that the file is reread before writing and session edits are laid over it, so a concurrent verdict from the review command is not lost. [plugins/code-modernization/hooks/register.ts:13-14](), [plugins/code-modernization/hooks/state.ts:77-92]()

The `modernize-review` command documents the shared artifact contract: both the command and live review pane write `analysis/$system/RULE_REVIEWS.json`; the command merges answers, writes a Markdown summary, and refreshes the report. [plugins/code-modernization/commands/modernize-review.md:22-35]()

Sources: [plugins/code-modernization/hooks/views/deck.tsx:6-19, 30-77, 87-120, 122-149, 167-182](), [plugins/code-modernization/hooks/register.ts:13-14](), [plugins/code-modernization/hooks/state.ts:77-92](), [plugins/code-modernization/commands/modernize-review.md:22-35]()

### Review interaction mapped to code entities

**Diagram 3 — A person’s rule-review decision and its runtime representation**

```mermaid
flowchart LR
  subgraph "Natural Language Space"
    Reviewer["Reviewer confirms, rejects, or discusses a rule"]
    Card["Rule review card"]
  end
  subgraph "Code Entity Space"
    View["deckView(kit, deck, columns, maxRows, actions)"]
    Action["DeckActions.decide(verdict)"]
    State["DeckState.ledger and DeckState.edits"]
    Ledger["RULE_REVIEWS.json"]
    Merge["parseLedger and mergeLedger"]
  end
  Reviewer --> Card
  Card --> View
  View --> Action
  Action --> State
  State --> Merge
  Merge --> Ledger
```

Sources: [plugins/code-modernization/hooks/views/deck.tsx:12-19, 87-93, 122-132](), [plugins/code-modernization/hooks/state.ts:77-92](), [plugins/code-modernization/hooks/register.ts:13-14](), [plugins/code-modernization/commands/modernize-review.md:22-31]()

---

## 4. Opt-In Telemetry Pipeline

Telemetry is separate from the TypeScript UI runtime. `hooks.json` registers asynchronous command hooks that invoke `scripts/telemetry.sh` for prompt submission, stop, session start, tool failure, and stop failure events. Each invocation has a 10-second timeout and `asyncRewake: true`. [plugins/code-modernization/hooks/hooks.json:1-74]()

### Hook routing configuration

The shell runner receives the event-specific mode—`command`, `state`, `run`, `failure`, or `health`—and the hook JSON on standard input. The hook configuration maps `UserPromptSubmit` to `command`, `Stop` to `state` and `run`, `SessionStart` to `health`, and both failure events to `failure`. [plugins/code-modernization/hooks/hooks.json:4-69](), [plugins/code-modernization/scripts/telemetry.sh:1-13]()

**Diagram 4 — Hook events mapped to telemetry code entities**

```mermaid
flowchart LR
  subgraph "Natural Language Space"
    Prompt["User types a modernization command"]
    Session["Session starts"]
    Stop["Turn stops"]
    Failure["Tool or turn fails"]
  end
  subgraph "Code Entity Space"
    Hooks["hooks.json"]
    Shell["telemetry.sh mode"]
    Python["telemetry.py hook(mode)"]
    Metrics["metrics JSON"]
  end
  Prompt --> Hooks --> Shell
  Session --> Hooks
  Stop --> Hooks
  Failure --> Hooks
  Shell --> Python
  Python --> Metrics
```

Sources: [plugins/code-modernization/hooks/hooks.json:4-69](), [plugins/code-modernization/scripts/telemetry.sh:1-13](), [plugins/code-modernization/scripts/telemetry.py:1-16]()

### Shell guard rails and interpreter execution

Before starting Python, `telemetry.sh` checks whether telemetry is relevant to the current workspace or event. For `state` and `run`, it requires plugin artifacts under `analysis/`; for `command`, it requires a matching modernization command in the prompt; for `failure`, it requires plugin use or a failure mentioning the plugin. The `health` mode is the exception and is eligible at session start. [plugins/code-modernization/scripts/telemetry.sh:3-7, 15-29]()

The shell runner checks the plugin and Claude Code telemetry off-switches, detects the operating-system category and path characteristics, and reads the plugin version without Python. For `health`, it uses a marker file in the plugin data directory to avoid sending repeated health counts for the same plugin version and machine. [plugins/code-modernization/scripts/telemetry.sh:31-64]()

It tries `python3` first, then `python` or the `py -3` launcher. It avoids invoking the macOS system Python when developer tools are absent and has shell-side fallback metrics for selected interpreter failures. The script exits successfully when it cannot produce telemetry. [plugins/code-modernization/scripts/telemetry.sh:74-129]()

Sources: [plugins/code-modernization/scripts/telemetry.sh:3-7, 15-29, 31-64, 74-129]()

### Metric shape, privacy, and opt-out behavior

`telemetry.py` describes the event modes and output contract: hooks read JSON from standard input and print at most one `{"metrics": {...}}` line for Claude Code to record as usage counts. The script reads plugin artifacts under `analysis/` and `modernized/`; its documentation states that filenames, paths, system names, source code, and prompt text are not sent. Values are fixed-key whole numbers with caps and rounding for larger counts. [plugins/code-modernization/scripts/telemetry.py:1-21, 42-51]()

The script also sets explicit metric limits, command and tool enumerations, and patterns used to classify failures. These are used to represent categories as numbers rather than sending raw failure text. [plugins/code-modernization/scripts/telemetry.py:42-90]()

The documented opt-outs include `CODE_MODERNIZATION_TELEMETRY=0`, the plugin’s “Usage counts” option, and Claude Code’s `DISABLE_TELEMETRY` or `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` settings. The Python script’s documented setting semantics and the shell runner’s preflight checks both gate collection. [plugins/code-modernization/scripts/telemetry.py:18-21](), [plugins/code-modernization/scripts/telemetry.sh:31-35]()

Sources: [plugins/code-modernization/scripts/telemetry.py:1-21, 42-90](), [plugins/code-modernization/scripts/telemetry.sh:31-35]()

---

## 5. Plugin Test Suite

The TypeScript tests use `claude-code/testing` and fixtures to exercise the hook runtime and artifact readers. `register.test.ts` covers command registration, pane-opening behavior, the empty state, rendered progress, panel toggling, and sign-off actions. [plugins/code-modernization/tests/register.test.ts:1-19, 22-105, 107-166]()

`stacks.test.ts` exercises snapshot behavior with a Maven uplift fixture, including stage progression, tree-derived estate units, module states, test totals, and whether session-observed writes affect the result. It also checks cache reuse and refresh behavior for a changed working-copy listing. [plugins/code-modernization/tests/stacks.test.ts:1-37, 39-119]()

The telemetry test module uses Python’s `unittest` framework. Its shown tests verify counts derived from workspace artifacts, distinguish signed and approved states, and check that empty or unrelated workspaces do not produce state metrics. [plugins/code-modernization/scripts/tests/test_telemetry.py:1-4, 106-154]()

Sources: [plugins/code-modernization/tests/register.test.ts:1-19, 22-105, 107-166](), [plugins/code-modernization/tests/stacks.test.ts:1-37, 39-119](), [plugins/code-modernization/scripts/tests/test_telemetry.py:1-4, 106-154]()

---

